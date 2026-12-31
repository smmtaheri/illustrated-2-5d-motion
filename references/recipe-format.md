# Executable recipe and project files

All paths below assume the skill repository is the current directory and
`npm ci` has installed the root dependency. Keep projects in ignored `projects/`
or an external workspace. Use fresh compiled and delivery directories for each
revision. Do not commit project input or output to the skill repository.

## Minimal picture test

This is a three-second silent mechanical test, not an example finished film or a
quality benchmark. Save it as `projects/check/recipe.json`:

```json
{
  "title": "Moving token",
  "fps": 30,
  "width": 1080,
  "language": {"overall": "en"},
  "audio": {"mode": "silent"},
  "shots": [
    {
      "id": "move-token",
      "frames": 90,
      "view": "close_up",
      "layout": "token-path",
      "information": "The token moves across a fixed surface.",
      "action": {
        "actor": "token",
        "channel": "position",
        "description": "The token travels from left to right.",
        "active_frames": [0, 90]
      },
      "layers": [
        {"kind": "shape", "w": 540, "h": 960, "fill": "#E9EDF0",
         "material": {"tone": "mist", "depth": 0, "grain": 0, "lip": 0}},
        {"kind": "shape", "x": 70, "y": 545, "w": 400, "h": 24,
         "radius": 8, "fill": "#486278",
         "material": {"tone": "slate", "depth": 3, "grain": 0.18}},
        {"kind": "shape", "id": "token", "rx": 46, "ry": 46,
         "x": {"keys": [[0, 150], [3, 390]], "ease": "smooth"},
         "y": 490, "fill": "#D99C58",
         "material": {"tone": "amber", "depth": 5, "grain": 0.18}}
      ]
    }
  ]
}
```

```bash
python3 engine/scripts/compile_scenario.py \
  --recipe projects/check/recipe.json --out projects/check/compiled-v001
node engine/scripts/render_project.cjs \
  --plan projects/check/compiled-v001/plan.json \
  --out "$PWD/projects/check/probe-v001" \
  --probe --start 0 --seconds 3 --picture-only
```

`picture.mp4`, `storyboard.jpg` and `render-manifest.json` are produced in the
probe directory. The manifest describes what the engine consumed and rendered;
it does not establish perceptual approval.

Use a [creative profile](creative-profile.md) when reusing palette roles and settings.

## Coordinate and timing rules

- The native baseline uses 540 × 960 design coordinates. Recipe `width` controls
  encoded resolution; the compiler derives a portrait 9:16 height. Width must be
  divisible by 18. Set `fps` and each shot's positive integer `frames` explicitly
  when timing matters.
- Layers are ordered back to front. `shape` supports rectangles, ellipses,
  polygons and SVG paths; `image` consumes a declared image asset; `group` and
  `instance` keep related parts together. Filled props require a `material`; a
  guide line can use only `stroke`.
- Numeric tracks use increasing `[seconds, value]` pairs on the shot's clock.
  A track with `event` uses that named global event's clock instead. Define
  shot-local event positions in integer frames; share those events with motion
  and audio cues.
- `action.actor` must name a layer or instance that actually changes. Camera,
  title and text movement do not qualify as explanatory object action.
- `view`, `layout` and `information` describe the actual shot. They are planning
  metadata and do not automatically belong on screen.
- Text can use `title` or label layers. Keep exact audience copy separate from
  narration and production notes. Explicit language channels override `overall`;
  the fallback is English, not the conversation's language.

Use custom colors and project artwork to implement the selected palette and
identity. A neutral bundled board or house material is a starting point, not
proof of matching an arbitrary supplied reference. A project-specific closing
sequence is authored like other shots; there is no mandatory publisher ending.


## Layer and asset vocabulary

| Layer | Useful fields |
| --- | --- |
| `shape` | `w,h,left,top,radius`, or `rx,ry`, or `d`, or `points`; `fill,stroke,lineWidth`; optional `material` |
| `group` | `layers`; shared `x,y,scale,rotation,alpha`; optional clipping and compositing |
| `instance` | `object` naming reusable top-level `objects.<id>` layers; independent transform tracks |
| `image` | `asset` ID, `w,h`, optional `cover,left,top`; transform and opacity tracks |
| `label` / `pill` | `text,x,y`, font size, colors; use the renderer's shaped text |
| `arrow` / `volume` | Geometry plus independent path/shape tracks for the represented relation or region |
| Optional subject helpers | `gauge`, `thermometer`, `cloud`, `droplets` and others; inspect the helper's fields before choosing it |

An explicit solid `fill` supplies the matte base color; restrained highlights
and shadows are derived from it. `material.tone` supplies a default only when
no solid fill is given. `landscape.world.colors` accepts ordered gradient stops
such as `[[0,"#203045"],[1,"#AACCDD"]]` for a project sky override.

Matte controls include `tone` (`slate`, `sage`, `earth`, `amber`, `mist`, `ink`),
`depth`, `grain`, `lip`, `edgeWidth`, `light` and optional `tint`. SVG-path matte
shapes also declare `bounds:[x,y,w,h]` inside `material`. Choose a coherent family
for the project; adding more texture is not a quality test.

Import project artwork with `assets:[{id,path,kind}]`, resolving source paths
relative to the recipe. The illustrated profile requires an actual comparison
for imported image assets: `reference_review:{role,comparison,observation}`.
`comparison` is a local PNG/JPG side-by-side; the role comes from
`engine/assets/style/roles.json`. Compare the actual artwork instead of filling
in this record from a filename. The compiler binds its hashes to the copied
image and evidence. Audio imports use `kind:"audio"` and WAV files.

For your own image anchor, provide recipe
`style_anchor:{id,path,material_family}` with a readable local SVG/PNG/JPG/WebP.
This changes the anchor record and lineage; visual matching still requires
comparison. Exact fonts are selected by bundled filenames using
`typography:{regular,bold,licenses}`. Add a new font to the font registry and
include its license before selecting it; do not rely on a system font alias.

## Persistent on-screen credit

When the project calls for attribution throughout the video, import its mark
as an illustration with a transparent background and add a top-level
`watermark`. Its screen position stays independent of cameras and transitions.
The same configuration is used for storyboards, probes and the full encode.

```json
{
  "assets": [{"id": "screen-credit", "kind": "illustration", "path": "art/credit.png"}],
  "watermark": {
    "asset_id": "screen-credit",
    "anchor": "top-left",
    "width": 0.20,
    "opacity": 0.95,
    "inset_x": 0.07,
    "inset_top": 0.045,
    "inset_bottom": 0.17,
    "shot_anchors": {"map-result": "bottom-left"}
  }
}
```

Omit fields to use the shown defaults and omit the watermark entirely for a
project that has no persistent credit. The four corner anchors use fractions
of the encoded frame for insets. Set a shot override by the actual shot ID.
Check the mark at phone width over light and dark imagery. Keep it apart from
the platform controls, title, diagram and actor's action. Change corners on
a planned cut when that gives better clearance. Include a short readable
handle if the mark alone would be hard to identify. Persistent credit makes
removing a closing card insufficient to strip the credit. Reframing or image
edits can still remove it.

## Supplied narration

For copy preparation with a pending user recording, set
`audio.voice_delivery` to `"user"` and author `voice` for each shot, or
`beats.<id>.voice` for a shared multi-shot beat. Compilation writes clean copy,
directed copy and `voice-handoff.json` without generating speech. The exported
timing windows are targets; measure actual supplied audio before aligning them.

For requested TTS copy, return one ready-to-paste block in the project's known
format, with pronunciation marks and limited delivery tags when that setup uses
them. Follow a supplied successful example rather than defaulting to untagged
copy and requiring another prompt. Keep stage directions, timestamps and SFX out
of the spoken-copy block; delivery tags are intentional voice controls, not
screen labels. Preserve that exact tagged input and its checksum with the voice
revision. A tag-free semantic transcript may be derived for alignment, but must
not silently replace the submitted input. A successful example establishes this
project preference, not a provider/model ID or universal tag support.

Keep the original recording and exact submitted copy in the project. Align the
separate WAV to the film clock using the actual spoken phrases and pauses. Bind
the aligned PCM WAV when compiling to a fresh directory:

```bash
python3 engine/scripts/compile_scenario.py \
  --recipe projects/my-film/recipe.json --out projects/my-film/compiled-v002 \
  --narration projects/my-film/aligned-narration.wav
```

The option promotes a narrated or pending user-voice recipe to a ready
narration plan, including on repeated compiles with the same option. It copies
the WAV into the compiled project, checks its length against the film and
records the audio and compiled speech-script hashes. The editor supplies
alignment. Keep the original TTS input or recording instructions as a separate
source when they differ from the compiled speech script. The legacy narrated
recipe with a separately installed `narration.wav` still works. For a compile
intentionally waiting on the recording, omit the option.

If using separate takes, `engine/scripts/assemble_narration.py` accepts
`--plan`, `--takes` and `--out`. Its plan requires spoken `narration` on each beat;
the takes JSON maps beat IDs to `{ "file": "relative-take.wav" }`. This helper
needs NumPy in the active Python environment.
It rejects an over-budget take instead of truncating words. It does not replace
alignment of a continuous recording or listening to the final mix.

Imported SFX are WAV audio assets. Use a cue's shared visual `event` when it
should land sharply. Choose suitable levels and ambience for the project rather
than treating a technical loudness target as evidence that speech is clear.

## Scene sound effects

Before animating, note each intended sound against a visible event, its start,
end and visual cause. Keep narration, music, environmental bed and action cues
separate. A gust can accompany a visible change in wind; friction can begin as
an object touches snow; a liquid cue can follow filling or pouring. Use rain
only where the scene calls for it. Let fades and pauses serve the story and
avoid adding cues automatically to every cut. A marked impact shares the same
event clock as its visual action. Confirm the timings again against real voice.

Build a project-local cue list by source, surface and listener distance.
Record the file, version, origin, rights status, duration, usable onset,
loopability and audition notes. When a reference is inspiration-only, listen
for timing, perspective and density and create separate sounds from scratch.
Try a soft and a firm contact for alternating steps, or an indoor and outdoor
perspective on the same environment. Check consecutive cuts for unrelated
actions that share one generic effect. Keep intentional motifs consistent
and reserve any closing signature for its intended event. Check loop seams
across two repetitions and align the audible contact to the visual event.
Keep private recordings and generated takes in the project workspace.

The optional files under `engine/assets/audio/` include `air-bed-loop.wav`,
`distant-rain-loop.wav`, `wind-gust-v1.wav`, `snow-roll-v1.wav`,
`water-fill-v1.wav` and `water-pour-v1.wav`. The four versioned cues are
synthetic original candidates, generated locally by
`engine/scripts/synthesize_scene_sfx.py --out /path/to/new-folder`; their
technical measurements are in `engine/assets/audio/scene-sfx-v1.json`.
Choose only cues appropriate to the actual scene and register the file as an
audio asset before referencing it in a cue. This palette is optional and is
not a recording of the real phenomenon. An untested candidate needs listening
in the actual mix; peak and loudness checks cannot establish sound quality or
speech intelligibility. A project may substitute a properly sourced sound.

## Scene sound direction

Build a small style guide inside the project. For each authorized reference,
record the excerpt start and duration, the narrative job, audible pulse,
density, instrumentation, useful change and risk to intelligibility. A quiet
or ambiguous excerpt can stay unclassified. Review the last two productions
for repeated openings, pacing and foreground instruments. Decide what to
retain and what to change. Translate the choice into an independent brief.
Keep reference tracks, melodies, artist names and private paths out of prompts.

The compiler accepts optional `audio.direction`. This example is the value of
that field. It assumes shots `approach`, `contact` and `end`, with the
`touch` event declared on the contact shot and at least 16 frames in it.

```json
{
  "score": {
    "intent": "Let the listener anticipate when the parts meet",
    "style": "quiet mechanical play",
    "instruments": "muted strings and soft wood",
    "tempo": "steady at about 90 BPM",
    "peak_shot": "contact",
    "ending": "let the last chord decay before the closing words",
    "stages": [
      {"shot":"approach","feeling":"expectation","density":"sparse","change":"start with soft plucks","target_gap_db":17},
      {"shot":"contact","feeling":"surprise","density":"two layers","change":"add a short response","target_gap_db":15},
      {"shot":"end","feeling":"calm","density":"one layer","change":"remove the pulse","target_gap_db":18}
    ],
    "rests": [{"shot":"contact","offset_frames":6,"frames":10,"reason":"space for the contact sound"}]
  },
  "ambience": [
    {"shot":"approach","until":"end","sound":"air-bed-loop","gain_db":-22,"fade_seconds":0.2,
     "cause":"open space","perspective":"background"}
  ],
  "actions": [
    {"shot":"contact","event":"touch","sound":"soft-tick","sync":"sharp","gain_db":-12,
     "cause":"two surfaces meet","perspective":"near left","stereo_pan":-0.15}
  ]
}
```

Use any subset of these three tracks. Score stages start on shot one and run
in order up to the next start or the film end. Inspect the time-coded prompt
in `plan.json` at `audio.direction.score.prompt` before commissioning music.
The brief generates no audio. Once a music WAV is selected, optional narrated
stage targets and rests populate the existing music balance and quiet intervals.
Leave targets out for manual gain. Avoid declaring sections or rests twice.
Recompile after timing edits, check the intended peak and listen through both
sides of each change. Record what actually changed and when in the review.
An expected change starts pending. Meter readings cannot verify orchestration.

Each ambience row spans from the start of its shot until the start of the
named shot, or the end if omitted. Use tested loops, in order without overlap,
and omit the global bed. A continuous loop crosses cuts with a short fade
at either end of its span. Each action plays once at its own shot event.
Sharp events take foreground priority. Choose soft sync for a supporting sound.
By default a shot cut ends the action. Give a soft action an explicit
`frames` length to let its tail carry across a cut within the film. Use
the available source length. This never repeats a one-shot effect.
Use an existing sound key or a declared WAV ID. Cause and perspective guide
the edit. Set gain and pan explicitly for the source and distance. Keep
unrelated existing cues, and enter each action only once.

## Background music and mixing

Record the project's music strategy in its style sheet. A project may reuse an
approved track family, commission a fresh cue for each episode, or leave scenes
without music. For music chosen per episode, use the action and narration to
choose pulse, rhythmic density, instrumentation and energy. Describe the hook,
the main reveal or comparison, the time the audience needs to read the result,
and the ending. Anchor a few meaningful musical changes to those events.
Leave breathing room near dense narration. A steady pulse, a sparse texture,
or intentional silence can each support a different subject.

For a reference marked inspiration-only, describe broad traits such as pulse,
density, texture, and dynamic movement. Keep its audio out of the mix and
out of generation inputs. If a batch of tracks is supplied for review, record
file coverage, observed traits, and an actionable use per track or group.
Distinguish direct listening from catalog descriptions and local signal
measurements. Record any missing source files or listening capability.

Prefer unobtrusive instrumental material under speech unless the brief requests
otherwise. Create original music with the established composition workflow. Use
Sound by default when available. Keep music separate from narration, ambience
and event SFX. When the intended cue cannot be brought into the project, record
the track actually used and review it with the edited voice. Base the music
brief on the bound edit clock. Note the entrance, changes in energy, and
resolution by story event, then time fades and prominent effects to the final
playback. When a generator supplies a private continuation file, keep it with
the source audio in the episode workspace. Keep a continuous
music envelope across cuts and check for abrupt level drops after export.
Place a sharp end-card effect on its visible state change and give the last
spoken word room when the timing allows.

For each selected track, record its asset ID/version, source, checksum and usage
rights in the project's existing asset records. Keep project music outside this
skill's tracked resources; do not copy a private or unlicensed track into the
public skill. If no track is selected, record music as pending or intentionally
absent rather than substituting an arbitrary bundled sound.

The compiler supports a distinct `audio.music` object. Declare the track as a
WAV in recipe `assets`, then select its ID with `sound`:

```json
"audio": {
  "mode": "narrated",
  "music": {
    "sound": "my-music-v001",
    "gain_db": -19,
    "fade_in_seconds": 0.35,
    "fade_out_seconds": 0.55,
    "ducking": {
      "reduction_db": 7,
      "threshold_dbfs": -40,
      "attack_seconds": 0.04,
      "release_seconds": 0.28,
      "foreground_reduction_db": 3
    },
    "quiet_intervals": []
  }
}
```

These are starting settings, not a universal mix. `audio.bed` remains a separate
constant-gain ambience bus. The selected music loops over the exact project
clock and fades within it. Quiet intervals are ordered absolute `[start, end]`
pairs for deliberate silence; the helper adds short ramps around them. Do not
use one asset as both music and ambience, add a second music cue, or layer music
onto a preserved reference master. Omit `music` when it is not selected.

For narrated films, replace the manual `gain_db` **and** the sample ducking
settings above with a relative level target. For example, a project may choose
the following music object for a stronger opening and softer exposition.

```json
{
  "sound": "my-music-v001",
  "balance": {
    "target_gap_db": 16,
    "tolerance_db": 3,
    "sections": [
      {"start": 0, "end": 3, "target_gap_db": 13},
      {"start": 8, "end": 16, "target_gap_db": 18}
    ]
  }
}
```

The gap is the voice level minus the music level in dB. A smaller value brings
the score forward. Use `"balance": {}` for the starting defaults or choose a
target for the project. Sections use ordered, non-overlapping absolute seconds
inside the film. The engine allows a pending voice handoff, then measures both
isolated tracks locally after binding. With no measurable overlap under speech
it requests a source check or manual gain. Omitting `balance` retains the manual
path. Omit the music object for an unscored film.

The relative mode estimates stereo K-weighted energy over active speech in
windows up to three seconds, sampled every second and at section centers.
Fades, authored quiet intervals and foreground dips are excluded. The base
gain moves at most 4 dB per second, with `max_boost_db` of 10 and `max_cut_db`
of 36 by default. Gaps up to `min_pause_seconds` (0.14) stay joined. Longer
pauses allow up to `ducking.reduction_db` (3) of recovery over
`release_seconds` (0.32), returning to the speech level over `attack_seconds`
(0.08) before the next line. Avoid a second ducking pass.

Review `music_bus.balance.windows` in the mix report for time-stamped deviations
and check `unmeasurable_music_centers_seconds` for missing or silent passages.
The estimated gap describes the score and voice before mastering. Check the
encoded mix separately for clarity, dynamics and final loudness.

In manual mode, `music_bus.py` decodes the actually bound narration locally with
FFmpeg. A 20 ms RMS envelope identifies active signal above `threshold_dbfs`,
joins short gaps, and lowers **only music** by `reduction_db`; foreground event
clocks can reduce music by `foreground_reduction_db` as well. Narration, SFX and
ambience retain their own levels and timing before the existing final loudness
normalization. This is deterministic level-based ducking, not speech recognition
or a perceptual clarity test. Supply an isolated voice track: background noise
or pre-mixed music above the threshold will also trigger attenuation.

The helper derives a cue-relative `gain_keys` envelope on the absolute film
clock before preview cropping, so probes and the full mix share the same timing.
Its gain values replace `gain_db`. `final.audio.json` records the actual source
hashes, intervals, settings and gain keys under `music_bus`; no listening is
claimed. Existing projects without `audio.music` keep their previous mix path.
Projects with a guarded post-compile adapter can import the same helper into the
disposable compiled project; do not patch archival source runtimes per episode.

The optional `engine/scripts/synthesize_music.py --out /path/to/new-loop.wav`
creates a deterministic original soft mallet/pad loop locally, without a model
or third-party samples. It is one candidate instrument family, not a mandatory
style or pre-approved brand track. Use only during authorized audio production;
keep the resulting media and its provenance in the project rather than tracking
it in the public skill. `python3 scripts/test_music_bus.py` exercises a bounded
signal/mux regression without a voice service, media upload or listening claim.

Mix locally with the existing FFmpeg route. Choose levels for the actual sources
rather than treating a fixed gain as a universal speech/music balance. Keep
loop boundaries unobtrusive, use quiet intervals when the hook depends on sound,
and finish music with the necessary speech/brand events without lengthening the
film for a musical resolution. Avoid adding a second music cue for a track
already represented by `audio.bed`, and preserve an intentionally supplied full
reference mix instead of layering another bed onto it.

For authorized production, check dialogue clarity, audible level jumps or loop
seams, topic/series fit and the ending by listening to the actual mix; also check
the project's loudness/peak targets. Record track/version, gain plan and remaining
unreviewed criteria in the existing delivery notes. Technical loudness checks do
not establish musical suitability. Do not render, audition, download music or
call a generation service merely to complete a skill-only edit.

## Full encode

After the authorized picture and real audio are ready, validate the current plan
and encode to a fresh delivery directory:

```bash
python3 engine/scripts/check_project.py projects/my-film/compiled-v001/plan.json --mode final
node engine/scripts/render_project.cjs \
  --plan projects/my-film/compiled-v001/plan.json \
  --out "$PWD/projects/my-film/delivery-v001" --final
```

The renderer writes `final.mp4` when it mixes declared audio; a silent or
picture-only project produces `picture.mp4`. Review encoded movement at 1× and
listen to the actual mix before claiming those checks. Review declarations and
technical validation are not an automatic subjective quality score.
