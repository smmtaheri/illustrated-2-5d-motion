"""Plan an original score and place scenery and physical sounds on the shot clock."""
from copy import deepcopy
from math import ceil, isfinite


def _check(condition, detail):
    if not condition:
        raise ValueError(f"audio.direction: {detail}")


def _number(value, low, high, field):
    _check(type(value) in (float, int) and isfinite(value) and low <= value <= high,
           f"{field} must be a number in [{low}, {high}]")
    return value


def _fields(row, required, optional=()):
    _check(isinstance(row, dict), "expected an object")
    for field in required:
        _check(isinstance(row.get(field), str) and row[field].strip(), f"missing text for {field}")
    extra = set(row) - set(required) - set(optional)
    _check(not extra, f"unknown fields {sorted(extra)}")


def _rows(spec, key):
    rows = spec.get(key, [])
    _check(isinstance(rows, list) and all(isinstance(s, dict) for s in rows), f"invalid {key}")
    return rows


def _score(spec, starts, total, fps):
    _fields(spec, ("intent", "style", "instruments", "tempo", "peak_shot", "ending"),
            ("stages", "rests"))
    stages = _rows(spec, "stages")
    sections, rests, timeline = [], [], []
    for stage in stages:
        _fields(stage, ("shot", "feeling", "change", "density"), ("target_gap_db",))
    _check(stages and starts.get(stages[0]["shot"]) == 0, "start the first stage on shot one")
    _check(spec["peak_shot"] in starts, "unknown peak_shot")
    prompt = [
        "Original instrumental underscore. Keep the narration clear. No vocals or sound effects.",
        f'{spec["intent"]}. {spec["style"]}. {spec["instruments"]}. {spec["tempo"]}.',
    ]
    for i, stage in enumerate(stages):
        start = starts.get(stage["shot"])
        end = starts.get(stages[i+1].get("shot")) if i+1 < len(stages) else total
        _check(start is not None and end is not None and start < end, "unknown or unordered stage shot")
        times = dict(start=start/fps, end=end/fps)
        if "target_gap_db" in stage:
            gap = _number(stage["target_gap_db"], 4, 36, "target_gap_db")
            sections.append(dict(**times, target_gap_db=gap))
        timeline.append(dict(stage, **times, listening="pending", observed_change=None))
        prompt.append(f'{start/fps:.2f}–{end/fps:.2f}s | {stage["feeling"]} | {stage["density"]} | {stage["change"]}')
    quiet = []
    for rest in _rows(spec, "rests"):
        _fields(rest, ("shot", "reason"), ("offset_frames", "frames"))
        start = starts.get(rest["shot"])
        offset, length = rest.get("offset_frames", 0), rest.get("frames")
        _check(start is not None and type(offset) is int and type(length) is int and length > 0,
               "rest needs a shot, integer offset and positive frames")
        at = start + offset
        _check(0 <= at and at+length <= total and (not quiet or quiet[-1][1] <= at/fps),
               "rests must be ordered, in bounds and non-overlapping")
        quiet.append([at/fps, (at+length)/fps])
        rests.append(dict(rest, start=at/fps, end=(at+length)/fps))
        prompt.append(f'Music rests {at/fps:.2f}–{(at+length)/fps:.2f}s. {rest["reason"]}')
    peak = starts[spec["peak_shot"]]/fps
    _check(not any(a <= peak < b for a,b in quiet), "peak falls inside a rest")
    prompt.append(f'Peak at {peak:.2f}s. End at {total/fps:.2f}s. {spec["ending"]}')
    patch = {}
    if sections:
        patch["balance"] = {"sections": sections}
    if quiet:
        patch["quiet_intervals"] = quiet
    return dict(prompt="\n".join(prompt), stages=timeline, peak_seconds=peak, rests=rests,
                music_patch=patch, style=spec["style"], ending=spec["ending"])


def _attach_score(audio, patch):
    music = audio.get("music")
    if music is None:
        return
    _check(isinstance(music, dict), "music must be an object")
    if "balance" in patch:
        balance = music.setdefault("balance", {})
        _check(isinstance(balance, dict) and "gain_db" not in music and not balance.get("sections"),
               "stage targets conflict with manual gain or existing sections")
        balance.update(deepcopy(patch["balance"]))
    if "quiet_intervals" in patch:
        _check(not music.get("quiet_intervals"), "declare rests in only one place")
        music["quiet_intervals"] = deepcopy(patch["quiet_intervals"])


def direct(recipe, palette=None):
    """Expand authored decisions on a private copy, once, before normal cue validation."""
    audio = recipe.get("audio", {})
    if "direction" not in audio:
        return recipe
    recipe = deepcopy(recipe)
    audio = recipe["audio"]
    spec = audio.pop("direction")
    _fields(spec, (), ("score", "ambience", "actions"))
    _check(any(spec.values()) and "sound_plan" not in recipe and audio.get("mode") != "silent",
           "expected one direction on a non-silent recipe")
    _check(audio.get("music") is None or isinstance(audio["music"], dict), "music must be an object")
    fps = recipe.get("fps", 30)
    _check(type(fps) is int and fps > 0, "invalid fps")
    shots, starts, total = {}, {}, 0
    for shot in recipe["shots"]:
        key, length = shot["id"], shot["frames"]
        _check(key not in shots and type(length) is int and length > 0, "invalid shot clock")
        shots[key], starts[key] = shot, total
        total += length
    result = {"fps": fps, "frames": total, "ambience": [], "actions": [], "listening": "pending"}
    if "score" in spec:
        result["score"] = _score(spec["score"], starts, total, fps)
        _attach_score(audio, result["score"]["music_patch"])
    previous_end = 0
    for role in ("ambience", "actions"):
        ambient = role == "ambience"
        for row in _rows(spec, role):
            keys = ("shot", "sound", "cause", "perspective") + (() if ambient else ("event",))
            optional = ("until", "fade_seconds") if ambient else ("sync", "frames")
            _fields(row, keys, optional + ("gain_db", "stereo_pan"))
            key, sound = row["shot"], row["sound"]
            _check(key in shots, f"unknown shot {key}")
            shot = shots[key]
            info = (palette or {}).get(sound, {})
            if palette is not None:
                _check(sound in palette and bool(info.get("loopable")) == ambient,
                       f"{sound} is unavailable for {role}")
            _check(sound != (audio.get("music") or {}).get("sound"), "music cannot double as an effect")
            gain = _number(row.get("gain_db", info.get("suggested_gain_db", -18 if ambient else -9)),
                           -60, 0, "gain_db")
            pan = _number(row.get("stereo_pan", 0), -1, 1, "stereo_pan")
            cues = shot.setdefault("cues", [])
            cue = dict(sound=sound, meaning=row["cause"], gain_db=gain, stereo_pan=pan)
            record = dict(row, gain_db=gain, stereo_pan=pan, cue_id=f"{key}-cue-{len(cues)+1}")
            start = starts[key]
            if ambient:
                _check("until" not in row or isinstance(row["until"], str), "invalid ambience end")
                end = starts.get(row["until"]) if "until" in row else total
                _check(not audio.get("bed") and end is not None and previous_end <= start < end,
                       "use non-overlapping ordered scenes without a global bed")
                previous_end = end
                duration = (end-start)/fps
                fade = _number(row.get("fade_seconds", .25), .001, 10, "fade_seconds")
                fade = min(fade, duration/3)
                cue.update(frame=0, sync="soft", frames=shot["frames"])
                record.update(start=start/fps, end=end/fps, loop=True,
                              gain_keys=[[0,-60], [fade,gain], [duration-fade,gain], [duration,-60]])
            else:
                event = row["event"]
                local = shot.get("events", {}).get(event)
                _check(type(local) is int and 0 <= local < shot["frames"], f"invalid event {key}/{event}")
                _check(not any(c.get("event") == event and c["sound"] == sound for c in cues),
                       f"duplicate sound at {event}")
                sync = row.get("sync", info.get("sync", "sharp"))
                _check(sync in ("sharp", "soft"), "sync must be sharp or soft")
                cue.update(event=event, sync=sync, foreground=sync == "sharp")
                if "frames" in row:
                    _check(type(row["frames"]) is int and 0 < row["frames"] <= total-start-local,
                           "action frames outside the film")
                    if "duration_seconds" in info:
                        _check(row["frames"] <= ceil(info["duration_seconds"]*fps),
                               "action exceeds the source duration")
                    if row["frames"] > shot["frames"]-local:
                        _check(sync == "soft", "only a soft action tail may cross a cut")
                        record["cross_cut"] = True
                    cue["frames"] = row["frames"]
                record.update(start=(start+local)/fps, sync=sync)
            cues.append(cue)
            result[role].append(record)
    recipe["sound_plan"] = result
    return recipe


def apply_direction(plan, direction):
    """Resolve the compiler's cue IDs and give ambience a single clock across cuts."""
    if direction is None:
        return
    resolved = deepcopy(direction)
    cues = {c["id"]: c for c in plan["audio"]["cues"]}
    for kind in ("ambience", "actions"):
        for row in resolved[kind]:
            cue = cues.get(row["cue_id"])
            _check(cue and abs(cue["start"]-row["start"]) < 1e-6 and cue.get("shot_id") == row["shot"],
                   "compiled cue clock changed")
            row["asset_id"] = cue["asset_id"]
            if kind == "ambience":
                del cue["shot_id"]
                cue.update(kind="ambience", loop=True, end=row["end"], gain_keys=row["gain_keys"])
            else:
                if row.get("cross_cut"):
                    del cue["shot_id"]
                    cue["duration_seconds"] = row["frames"]/resolved["fps"]
                    cue["end"] = cue["start"] + cue["duration_seconds"]
                row["end"] = cue["end"]
    plan["audio"]["direction"] = resolved
