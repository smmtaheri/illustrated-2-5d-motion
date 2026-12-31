#!/usr/bin/env python3
"""Exercise the portable engine with temporary, non-production fixtures."""
from __future__ import annotations

from array import array
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import wave


ROOT = Path(__file__).resolve().parents[1]
ENGINE = ROOT / "engine/scripts"


def run(args: list[str], expected: int = 0) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=90)
    if result.returncode != expected:
        raise RuntimeError(f"Command returned {result.returncode}: {args[0]}\n{result.stdout}\n{result.stderr}")
    return result


def main() -> int:
    source = (ROOT / "references/recipe-format.md").read_text()
    recipe = json.loads(re.search(r"```json\n(.*?)\n```", source, re.S)[1])
    recipe["width"] = 360
    checks = []
    with tempfile.TemporaryDirectory(prefix="illustrated-motion-smoke-") as temp:
        folder = Path(temp)  # Deliberately outside the installed skill directory.

        def compile_case(name: str, value: dict) -> Path:
            case = folder / name
            case.mkdir()
            spec = case / "recipe.json"
            spec.write_text(json.dumps(value, ensure_ascii=False))
            project = case / "compiled"
            run([sys.executable, str(ENGINE / "compile_scenario.py"), "--recipe", str(spec), "--out", str(project)])
            return project

        palette = copy.deepcopy(recipe)
        layers = palette["shots"][0]["layers"]
        layers[-1]["fill"] = "#1BB559"
        layers[-1]["material"].update(tone="slate", grain=0, lip=0)
        second = copy.deepcopy(layers[-1])
        second.update(id="second-color", x=390, y=380, fill="#9746BD")
        layers.append(second)
        project = compile_case("external-palette", palette)
        javascript = r'''
const root=process.argv[1],plan=process.argv[2];
const path=require('node:path'),crypto=require('node:crypto');
process.env.NODE_PATH=path.join(root,'node_modules');require('node:module').Module._initPaths();
(async()=>{
 const p=await require(path.join(root,'engine/scripts/scene_runtime.cjs')).createProject(plan);
 const hash=c=>crypto.createHash('sha256').update(c.toBuffer('image/png')).digest('hex');
 const sample=(x,y)=>Array.from(p.canvas.getContext('2d').getImageData(Math.round(x*p.width/540),Math.round(y*p.height/960),1,1).data);
 const first=hash(p.renderFrame(0)),green=sample(150,490),purple=sample(390,380);
 p.renderFrame(29);const repeated=hash(p.renderFrame(0));
 console.log(JSON.stringify({same:first===repeated,green,purple}));
})().catch(e=>{console.error(e);process.exit(1);});'''
        pixels = json.loads(run(["node", "-e", javascript, str(ROOT), str(project / "plan.json")]).stdout)
        assert pixels["same"], "Frame evaluation depends on render order"
        green, purple = pixels["green"], pixels["purple"]
        assert green[1] > green[0] + 40 and green[1] > green[2] + 20, pixels
        assert purple[0] > purple[1] + 20 and purple[2] > purple[1] + 40, pixels
        output = folder / "external-probe"
        run(["node", str(ENGINE / "render_project.cjs"), "--plan", str(project / "plan.json"),
             "--out", str(output), "--probe", "--seconds", "2", "--picture-only"])
        probe = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                               "stream=nb_frames,width,height", "-of", "json", str(output / "picture.mp4")]).stdout)
        assert probe["streams"][0]["nb_frames"] == "60", probe
        checks.extend(["external-project-dependencies", "declared-palette-pixels", "frame-order-independence", "two-second-encode"])

        persian = copy.deepcopy(recipe)
        persian["language"] = {"overall": "fa"}
        persian["typography"] = {"regular": "NotoSansArabic-Regular.ttf", "bold": "NotoSansArabic-Bold.ttf", "licenses": ["LICENSE-Noto.txt"]}
        # A pending voice can carry a music brief. Calibration waits for binding.
        score = folder / "test-tone.wav"
        with wave.open(str(score), "wb") as audio:
            audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(16000)
            audio.writeframes(array("h", (round(2200 * math.sin(2*math.pi*220*i/16000))
                                          for i in range(16000))).tobytes())
        persian.setdefault("assets", []).append({"id": "test-tone", "kind": "audio", "path": str(score)})
        persian["audio"] = {"voice_delivery": "user", "music": {"sound": "test-tone", "balance": {}}}
        persian["audio"]["direction"] = {
            "score": {"style": "light mechanism", "intent": "follow motion", "tempo": "steady",
                      "instruments": "muted plucks", "peak_shot": "move-token", "ending": "release",
                      "stages": [{"shot": "move-token", "feeling": "curious", "change": "one pulse",
                                  "density": "sparse", "target_gap_db": 16}]},
            "ambience": [{"sound": "air-bed-loop", "shot": "move-token", "cause": "air in the room",
                          "perspective": "background", "gain_db": -35}],
            "actions": [{"sound": "soft-tick", "shot": "move-token", "event": "midpoint",
                         "cause": "crossing the center", "perspective": "near"}],
        }
        persian["shots"][0]["events"] = {"midpoint": 45}
        persian["shots"][0]["voice"] = "این قِطعِه حَرَکَت می‌کُنَد."
        persian["shots"][0]["title"] = {"lines": [["حَرَکَتِ قِطعِه"]]}
        pending = compile_case("pending-recording", persian)
        handoff = json.loads((pending / "voice-handoff.json").read_text())
        assert handoff["beats"][0]["text"] == persian["shots"][0]["voice"]
        graph = (pending / "scenes.json").read_text()
        assert "حَرَکَتِ" not in graph, "Spoken diacritics leaked into display copy"
        rejected = run(["node", str(ENGINE / "render_project.cjs"), "--plan", str(pending / "plan.json"),
                        "--out", str(folder / "blocked"), "--probe", "--seconds", "2"], expected=1)
        assert "pending" in rejected.stderr and not (folder / "blocked").exists()
        run(["node", str(ENGINE / "render_project.cjs"), "--plan", str(pending / "plan.json"),
             "--out", str(folder / "persian-picture"), "--probe", "--seconds", "1", "--picture-only"])
        checks.extend(["persian-custom-font-render", "voice-handoff-preserves-spoken-text", "pending-audio-blocked-before-encode"])

        previous = {path.relative_to(output): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in output.rglob("*") if path.is_file()}
        duplicate = run(["node", str(ENGINE / "render_project.cjs"), "--plan", str(project / "plan.json"),
                         "--out", str(output), "--probe", "--seconds", "2", "--picture-only"], expected=1)
        assert "Output already exists" in duplicate.stderr
        assert previous == {path.relative_to(output): hashlib.sha256(path.read_bytes()).hexdigest()
                            for path in output.rglob("*") if path.is_file()}
        checks.append("existing-render-preserved")

        # Synthetic signal checks muxing, never interpretation of speech.
        rate = 16000
        samples = array("h", (round(1200 * math.sin(2 * math.pi * 440 * i / rate)) for i in range(3 * rate)))
        recording = folder / "aligned.wav"
        with wave.open(str(recording), "wb") as audio:
            audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(rate)
            audio.writeframes(samples.tobytes())
        ready_plans = []
        for version in ("ready-first", "ready-recompile"):
            ready = folder / version
            run([sys.executable, str(ENGINE / "compile_scenario.py"), "--recipe", str(pending.parent / "recipe.json"),
                 "--out", str(ready), "--narration", str(recording)])
            plan = json.loads((ready / "plan.json").read_text())
            assert plan["audio"]["mode"] == "narrated" and "pending_user_narration" not in plan["audio"]
            script = json.loads((ready / "voice-script.json").read_text())
            assert script["beats"][0]["text"] == persian["shots"][0]["voice"]
            binding = json.loads((ready / "narration-binding.json").read_text())
            assert binding["audio_sha256"] == hashlib.sha256(recording.read_bytes()).hexdigest()
            ready_plans.append(plan)
        assert ready_plans[0] == ready_plans[1]
        audio_plan = ready_plans[0]["audio"]
        assert audio_plan["direction"]["score"]["stages"][0]["listening"] == "pending"
        assert audio_plan["music"]["balance"]["sections"][0]["end"] == 3
        environment, tap = audio_plan["cues"]
        assert environment["loop"] and environment["gain_keys"][-1] == [3, -60]
        assert tap["foreground"] and tap["start"] == 1.5
        checks.append("scene-sound-direction")
        run(["node", str(ENGINE / "render_project.cjs"), "--plan", str(ready / "plan.json"),
             "--out", str(folder / "audio-probe"), "--probe", "--seconds", "1"])
        assert (folder / "audio-probe/final.mp4").is_file()
        report = json.loads((folder / "audio-probe/final.audio.json").read_text())
        assert report["music_bus"]["balance"]["outside_tolerance"] == 0
        checks.append("music-balanced-after-voice-binding")
        too_long = folder / "too-long.wav"
        with wave.open(str(too_long), "wb") as audio:
            audio.setnchannels(1); audio.setsampwidth(2); audio.setframerate(rate)
            audio.writeframes(samples.tobytes() * 2)
        failed = run([sys.executable, str(ENGINE / "compile_scenario.py"), "--recipe", str(pending.parent / "recipe.json"),
                      "--out", str(folder / "too-long"), "--narration", str(too_long)], expected=1)
        assert "Retiming" in failed.stderr and not (folder / "too-long").exists()
        checks.extend(["same-recipe-voice-binding-and-recompile", "supplied-audio-mux", "reject-overlong-narration"])

        for recipe_id, profile, has_ending, mode in (("gate", "technical.json", False, "silent"),
                                                   ("gate-night", "night.json", True, "sound_only")):
            plan_dir = folder / recipe_id
            run([sys.executable, str(ENGINE / "compile_scenario.py"), "--recipe", str(ROOT / "examples/gate.json"),
                 "--out", str(plan_dir), "--profile", profile])
            applied = json.loads((plan_dir / "applied-profile.json").read_text())
            assert bool(applied["included_end_card"]) == has_ending and applied["audio"]["mode"] == mode
            plans = json.loads((plan_dir / "scenes.json").read_text())
            assert plans["shots"]["open"]["layers"][0]["fill"] == applied["used_colors"]["background"]
            assert ("end" in plans["shots"]) == has_ending
        checks.append("profile-applies-palette-and-optional-ending")
    print(json.dumps({"status": "pass", "checks": checks,
                      "scope": "Temporary technical fixtures only. No production film, voice provider, external audio service or perceptual/listening claim."}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
