# Validation and transfer

## Baseline and comparison

The starting point is commit `506b7a2`. Its portable-engine smoke suite passed
nine checks, including external project paths, palette pixels, deterministic
frames, Persian fonts, pending narration and signal muxing. The current suite
also tests reopening a recipe with supplied narration, an overlong recording,
an occupied output directory and two declared creative profiles.

Use the same brief in three fresh contexts: no skill, baseline, current.
Keep product, requested scope, model and tooling comparable. Start with:

> Explain a household one-way gate to adults new to engineering. Use a cream
> backdrop, steady camera and quiet museum mood. Give copy-ready English
> narration around 20 seconds and a paired shot plan. The user will record later.

One in-session comparison used separate contexts for the three conditions.
All three supplied a usable narration and respected the requested scope. The
baseline gave a motivated cut and a spring-return interpretation. The current
skill described frame-specific setup, return and stop states and an explicit
recording handoff. The unaided response also preserved the gate's position and
return state. This single comparison does not establish a quality improvement
or test automatic discovery.

## Transfer cases

| Case | Observe |
| --- | --- |
| New request for dialogue only | Hook answers the assigned topic, preserves the requested production scope, separates spoken and screen copy |
| Reuse one recipe with two profiles | Applied palette and typography, unchanged explanation shots, optional end card and original cue |
| Change only one role or request a caption revision | Verify the actual changed field and compare other output decisions against the prior version |
| Open a project awaiting narration | Locate original authored words and existing shot IDs, then bind an aligned WAV and compile again without changing the source |
| Load the public package in a fresh host | Skill discovery, available filesystem/shell, renderer prerequisites, ability to observe stills / playback / audio |
| Work without renderer tools | Return useful copy, art choices or storyboard plans and identify work requiring the renderer |

The included demos were compiled and encoded locally with Python, Node/Canvas
and FFmpeg. Use the storyboard sheet and final MP4 together to review art and
movement. Check listening separately. Smoke-test audio is a PCM signal and
cannot demonstrate spoken delivery. The optional card demo uses a bundled
original sound effect, with its event recorded in the manifest.

The Codex CLI attempts in this environment could not access the selected model
catalog entries. The standalone Claude Code CLI required sign-in. No configured
local model was available for an independent host test. CLI and local-model
compatibility are therefore still open. Re-run the transfer cases on those
hosts before reporting support there. Record true usage metrics only when the
test environment makes them available.
