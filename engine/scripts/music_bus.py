#!/usr/bin/env python3
"""Build a separate music gain envelope from local narration RMS and cue clocks.

Standard library + FFmpeg only; no ASR, model, network, narration processing or
perceptual approval. The public skill carries the same portable helper.
"""
from __future__ import annotations

from array import array
from bisect import bisect_right
from copy import deepcopy
import hashlib
import math
from pathlib import Path
from statistics import median
import subprocess
import sys

DEFAULTS = {
    "gain_db": -19.0, "fade_in_seconds": .35, "fade_out_seconds": .55,
    "ducking": {"reduction_db": 7.0, "threshold_dbfs": -40.0,
                "attack_seconds": .04, "release_seconds": .28,
                "foreground_reduction_db": 3.0},
    "quiet_intervals": [],
}
BALANCE = {"target_gap_db": 16., "tolerance_db": 3., "max_boost_db": 10.,
           "max_cut_db": 36., "min_pause_seconds": .14, "sections": []}
RECOVERY = {"reduction_db": 3., "attack_seconds": .08, "release_seconds": .32}


def number(value, low, high, name):
    if type(value) not in (int, float) or not math.isfinite(value) or not low <= value <= high:
        raise ValueError(f"Music {name} must be a finite number in [{low}, {high}].")


def _validate_balance(options, duration):
    if not isinstance(options, dict) or set(options) - set(BALANCE):
        raise ValueError("Invalid audio.music.balance fields.")
    settings = deepcopy({**BALANCE, **options})
    for key, low, high in (("target_gap_db", 4, 36), ("tolerance_db", 0, 12),
                           ("max_boost_db", 0, 18), ("max_cut_db", 0, 60),
                           ("min_pause_seconds", .06, 1)):
        number(settings[key], low, high, "balance." + key)
    if not isinstance(settings["sections"], list):
        raise ValueError("Music balance.sections must be an array.")
    last = 0
    for s in settings["sections"]:
        if not isinstance(s, dict) or set(s) != {"start", "end", "target_gap_db"}:
            raise ValueError("Each music section needs start, end and target_gap_db.")
        number(s["start"], last, duration or 86400, "section start")
        number(s["end"], s["start"], duration or 86400, "section end")
        number(s["target_gap_db"], 4, 36, "section target_gap_db")
        if s["end"] <= s["start"]:
            raise ValueError("Music sections must have positive duration.")
        last = s["end"]
    return settings


def validate_music(config, duration=None):
    if not isinstance(config, dict):
        raise ValueError("audio.music must be an object, or omitted.")
    allowed = set(DEFAULTS) | {"sound", "asset_id", "balance"}
    for key in ("sound", "asset_id"):
        if key in config and (not isinstance(config[key], str) or not config[key]):
            raise ValueError(f"Music {key} must be a nonempty asset ID.")
    if set(config) - allowed:
        raise ValueError("Unknown audio.music fields: " + ", ".join(sorted(set(config) - allowed)))
    result = deepcopy(DEFAULTS)
    result.update({k: deepcopy(v) for k, v in config.items() if k != "ducking"})
    if "balance" in config:
        if "gain_db" in config:
            raise ValueError("Use either audio.music.balance or manual gain_db.")
        del result["gain_db"]
        result["balance"] = _validate_balance(config["balance"], duration)
        result["ducking"].update(RECOVERY)
    else:
        number(result["gain_db"], -60, 0, "gain_db")
    if not isinstance(config.get("ducking", {}), dict):
        raise ValueError("audio.music.ducking must be an object.")
    if set(config.get("ducking", {})) - set(DEFAULTS["ducking"]):
        raise ValueError("Unknown music ducking setting.")
    result["ducking"].update(config.get("ducking", {}))
    if not any(isinstance(result.get(k), str) and result[k] for k in ("sound", "asset_id")):
        raise ValueError("audio.music needs a declared WAV sound/asset_id.")
    for key, low, high in (("fade_in_seconds", 0, 10), ("fade_out_seconds", 0, 10)):
        number(result[key], low, high, key)
    for key, low, high in (("reduction_db", 0, 24), ("threshold_dbfs", -70, -15),
                          ("attack_seconds", .01, 1), ("release_seconds", .03, 3),
                          ("foreground_reduction_db", 0, 18)):
        number(result["ducking"][key], low, high, key)
    if not isinstance(result["quiet_intervals"], list):
        raise ValueError("Music quiet_intervals must be [start, end] pairs.")
    last = -1
    for interval in result["quiet_intervals"]:
        if not isinstance(interval, list) or len(interval) != 2:
            raise ValueError("Music quiet intervals need [start, end].")
        first, end = interval
        number(first, 0, duration or 86400, "quiet interval start")
        number(end, 0, duration or 86400, "quiet interval end")
        if not last <= first < end:
            raise ValueError("Music quiet intervals must be ordered and disjoint.")
        last = end
    if duration is not None and result["fade_in_seconds"] + result["fade_out_seconds"] > duration:
        raise ValueError("Music fades exceed the project duration.")
    return result


def speech_intervals(source, offset, duration, threshold_dbfs, gap):
    rate, frame = 8000, 160
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(source),
                          "-map", "0:a:0", "-ac", "1", "-ar", str(rate),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    samples = array("f")
    samples.frombytes(raw)
    if sys.byteorder != "little":
        samples.byteswap()
    threshold = 10 ** (threshold_dbfs / 20)
    intervals = []
    for index in range(0, len(samples), frame):
        block = samples[index:index + frame]
        rms = math.sqrt(sum(x*x for x in block) / len(block))
        if rms < threshold:
            continue
        start, end = offset + index/rate, min(duration, offset + (index+len(block))/rate)
        if end <= 0 or start >= duration:
            continue
        start = max(0, start)
        if intervals and start - intervals[-1][1] <= gap:
            intervals[-1][1] = end
        else:
            intervals.append([start, end])
    return intervals


def _ramp(t, first, start, end, last):
    if t <= first or t >= last:
        return 0.0
    if t < start:
        return (t-first) / max(1e-9, start-first)
    if t <= end:
        return 1.0
    return (last-t) / max(1e-9, last-end)


# K-weighting at 48 kHz. Keep channel energies separate until RMS to avoid
# treating stereo cancellation as a quiet bed. These are ratios, not LUFS.
_K_FILTER = (
    "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
    "biquad=b0=1.53512485958697:b1=-2.69169618940638:b2=1.19839281085285:"
    "a0=1:a1=-1.69065929318241:a2=.73248077421585,"
    "biquad=b0=1:b1=-2:b2=1:a0=1:a1=-1.99004745483398:a2=.99007225036621"
)


def _power(source, duration, offset=0, loop=False):
    """20 ms stereo power blocks on the same timeline as the untrimmed cue."""
    clock = (f"adelay={round(offset*1000)}:all=1" if offset >= 0 else
             f"atrim=start={-offset},asetpts=PTS-STARTPTS")
    filters = (f"{_K_FILTER},{clock},atrim=duration={duration},"
               "asetnsamples=n=960:p=1,astats=metadata=1:reset=1:"
               "measure_perchannel=none:measure_overall=RMS_level,"
               "ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=-")
    cmd = ["ffmpeg", "-nostdin", "-v", "error"]
    if loop:
        cmd.extend(["-stream_loop", "-1"])
    raw = subprocess.run(cmd + ["-i", str(source), "-map", "0:a:0", "-af", filters,
                               "-f", "null", "-"], capture_output=True, check=True, text=True)
    values = [10 ** (float(line.split("=")[1])/10) for line in raw.stdout.splitlines()
              if line.startswith("lavfi.astats.Overall.RMS_level=")]
    count = math.ceil(duration*50)
    return (values[:count] + [0.] * max(0, count-len(values)))


def _linear(points):
    times, values = zip(*points)
    def at(t):
        j = bisect_right(times, t)
        if j == 0 or j == len(times):
            return values[0 if j == 0 else -1]
        a = (t-times[j-1]) / (times[j]-times[j-1])
        return (1-a)*values[j-1] + a*values[j]
    return at


def _calibrate(config, voice, offset, music, duration, speech, foreground):
    """Calibrate only at speech, holding through pauses and authored dips."""
    if not speech:
        raise ValueError("Music balance needs detectable narration. Check threshold_dbfs or use gain_db.")
    opt = config["balance"]
    v = _power(voice, duration, offset)
    m = _power(music, duration, loop=True)
    mask = bytearray(len(v))
    def mark(start, end, value):
        for i in range(max(0, math.floor(start*50)), min(len(v), math.ceil(end*50))):
            mask[i] = value
    for start, end in speech:
        mark(start, end, 1)
    mark(0, config["fade_in_seconds"], 0)
    mark(duration-config["fade_out_seconds"], duration, 0)
    for start, end in config["quiet_intervals"]:
        mark(start-.05, end+.05, 0)
    for start, end in foreground:
        mark(start-.04, end+.18, 0)

    sections = opt["sections"]
    centers = {i+.5 for i in range(math.ceil(duration)) if i+.5 < duration}
    centers.update((s["start"]+s["end"])/2 for s in sections)
    if not centers:
        centers.add(duration/2)
    anchors, windows, missing = [], [], []
    for t in sorted(centers):
        a, b = max(0, round((t-1.5)*50)), min(len(v), round((t+1.5)*50))
        indices = [i for i in range(a, b) if mask[i]]
        if len(indices) < min(10, b-a):
            continue
        vp, mp = sum(v[i] for i in indices), sum(m[i] for i in indices)
        if vp <= 0:
            continue
        if mp/len(indices) <= 10**(-65/10):
            missing.append(round(t, 3))
            continue
        target = next((s["target_gap_db"] for s in sections if s["start"] <= t < s["end"]),
                      opt["target_gap_db"])
        raw = 10*math.log10(vp/mp)
        gain = min(opt["max_boost_db"], max(-opt["max_cut_db"], raw-target))
        anchors.append([t, gain])
        windows.append((t, indices, vp, raw, target))
    if not anchors:
        raise ValueError("No measurable music under narration outside fades and intentional dips. Check sources or use gain_db.")
    # Limit gain changes in both directions. A single loud accent should not
    # trigger fast rides, and a quiet bar must not drive up the next entrance.
    for seq in (anchors, anchors[::-1]):
        for left, right in zip(seq, seq[1:]):
            right[1] = min(right[1], left[1] + 4.0*abs(right[0]-left[0]))
    return anchors, (windows, m, missing)


def _audit_balance(config, analysis, keys):
    # FFmpeg interpolates linear amplitude, even though gain keys are in dB.
    amp = _linear([(t, 10**(db/20)) for t, db in keys])
    windows, music, missing = analysis
    rows = []
    for t, indices, vp, raw, target in windows:
        mp = sum(music[i]*amp((i+.5)/50)**2 for i in indices)
        gap = 10*math.log10(vp/mp)
        status = "within_target"
        if abs(gap-target) > config["tolerance_db"]:
            status = "music_too_quiet" if gap > target else "music_too_loud"
        rows.append({"center_seconds": round(t, 3), "speech_seconds": len(indices)/50,
                     "raw_gap_db": round(raw, 2), "target_gap_db": target,
                     "estimated_gap_db": round(gap, 2), "status": status})
    return {"scope": "Estimated stereo K-weighted voice minus music in dB before mastering. "
                     "Up to 3 s of timeline per window, speech only, excluding fades, quiet and foreground dips.",
            "median_gap_db": round(median(row["estimated_gap_db"] for row in rows), 2),
            "outside_tolerance": sum(row["status"] != "within_target" for row in rows),
            "unmeasurable_music_centers_seconds": missing, "windows": rows}


def music_cue(plan, base):
    """Return a music cue/report; never mutate narration, ambience or SFX cues."""
    audio = plan["audio"]
    if not audio.get("music"):
        return None, None
    if audio.get("narration", {}).get("preserve_reference_mix"):
        raise ValueError("Do not layer music onto a preserved reference master.")
    if any(c.get("kind") == "music" for c in audio.get("cues", [])):
        raise ValueError("audio.music would duplicate an existing music cue.")
    duration = float(plan["project"]["duration_seconds"])
    config = validate_music(audio["music"], duration)
    assets = {item["id"]: item for item in plan["assets"]}
    music_id = config.get("asset_id", config.get("sound"))
    if music_id not in assets or assets[music_id]["kind"] != "audio":
        raise ValueError("Music asset is not bound in plan.assets.")
    n = audio.get("narration", {})
    d = config["ducking"]
    balance = config.get("balance")
    if balance and not n.get("required"):
        raise ValueError("Music balance requires bound isolated narration.")
    music_path = Path(base) / assets[music_id]["path"]
    intervals, voice_hash = [], None
    if n.get("required"):
        source = (Path(base) / assets[n["asset_id"]]["path"]).resolve()
        offset = float(n.get("start", 0))
        gap = balance["min_pause_seconds"] if balance else d["release_seconds"]
        intervals = speech_intervals(source, offset, duration, d["threshold_dbfs"], gap)
        voice_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    events = {event["id"]: event["time"] for event in plan.get("events", [])}
    foreground = []
    for cue in audio.get("cues", []):
        if cue.get("foreground"):
            start = events[cue["event_id"]] + cue.get("offset", 0) if cue.get("event_id") else cue["start"]
            end = start + (cue["duration_seconds"] if "duration_seconds" in cue else cue["end"]-cue["start"])
            foreground.append([float(start), float(end)])
    breakpoints = {0., duration, config["fade_in_seconds"], duration-config["fade_out_seconds"]}
    if balance:
        anchors, analysis = _calibrate(config, source, offset, music_path, duration, intervals, foreground)
        speech_gain = _linear(anchors)
        breakpoints.update(t for t, _ in anchors)
    for pairs, attack, release in ((intervals, d["attack_seconds"], d["release_seconds"]),
                                  (foreground, .04, .18), (config["quiet_intervals"], .05, .05)):
        for start, end in pairs:
            breakpoints.update((max(0, start-attack), max(0, start), min(duration, end), min(duration, end+release)))
    # Include a fixed 20 ms clock to resolve intersecting envelopes. Simplify
    # collinear dB segments to keep the FFmpeg expression small and inspectable.
    breakpoints.update(round(i*.02, 6) for i in range(math.ceil(duration/.02)) if i*.02 < duration)
    keys = []
    for time in sorted({round(t, 6) for t in breakpoints if 0 <= t <= duration}):
        speech = max((_ramp(time, start-d["attack_seconds"], start, end, end+d["release_seconds"])
                      for start, end in intervals), default=0) * d["reduction_db"]
        sfx = max((_ramp(time, start-.04, start, end, end+.18)
                   for start, end in foreground), default=0) * d["foreground_reduction_db"]
        quiet = max((_ramp(time, start-.05, start, end, end+.05)
                     for start, end in config["quiet_intervals"]), default=0) * 90
        fade_in = 90 * max(0, 1-time/config["fade_in_seconds"]) if config["fade_in_seconds"] else 0
        fade_out = 90 * max(0, 1-(duration-time)/config["fade_out_seconds"]) if config["fade_out_seconds"] else 0
        if balance:
            # The target already includes speech attenuation. Recover only in
            # pauses, then reserve space for foreground events and authored dips.
            gain = min(balance["max_boost_db"], speech_gain(time) + d["reduction_db"] - speech)
            gain -= max(sfx, quiet, fade_in, fade_out)
        else:
            gain = config["gain_db"] - max(speech, sfx, quiet, fade_in, fade_out)
        db = round(max(-100, gain), 5)
        keys.append([round(time, 6), db])
        while len(keys) >= 3:
            (ta, a), (tb, b), (tc, c) = keys[-3:]
            predicted = a + (c-a)*(tb-ta)/(tc-ta)
            if abs(predicted-b) > .015:
                break
            keys.pop(-2)
    cue = {"id": "background-music", "kind": "music", "asset_id": music_id,
           "start": 0, "end": duration, "loop": True,
           "gain_db": speech_gain(0) if balance else config["gain_db"], "gain_keys": keys}
    report = {"method": "local 20ms RMS speech envelope; music bus only", "config": config,
              "speech_intervals": intervals, "foreground_intervals": foreground,
              "narration_sha256": voice_hash, "music_sha256": hashlib.sha256(music_path.read_bytes()).hexdigest(),
              "gain_keys": keys, "other_cues_modified": False, "narration_modified": False,
              "listening_performed": False, "perceptual_approval": False}
    if balance:
        report["method"] = "Local K-weighted relative level and 20 ms RMS pause recovery, music bus only"
        report["balance"] = _audit_balance(balance, analysis, keys)
    return cue, report
