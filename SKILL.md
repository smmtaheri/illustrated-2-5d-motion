---
name: illustrated-2-5d-motion
description: Plan, create, and revise illustrated 2.5D motion videos with layered artwork, independent object animation, clear visual explanations, and synchronized narration. Use for storyboards, scene assets, local rendering, and style-consistent revisions across topics and brands.
---

# Illustrated 2.5D Motion

Create illustrated motion with a coherent material family, layered depth, readable
staging and purposeful action. Adapt the story and brand to the current project;
the skill does not prescribe a publisher, subject, language, character or CTA.
Paths below are relative to this skill folder.

## Start with the requested output

Respect requests limited to planning, copy, assets or skill edits. If asked to wait
for narration, prepare only the authorized material and stop before rendering.
For a production request, inspect the supplied brief, references, assets and real
audio first. Resolve duration, output format, narration/screen languages and brand
choices from the brief. Do not carry a previous project's dialogue or preferences
into another project.

Keep project inputs, working files and versioned deliverables outside the skill's
tracked resources. `projects/` is an ignored local option. Preserve supplied audio
and earlier approved outputs; record revisions rather than overwriting them.

Read [art direction](references/art-direction.md) before composing a new story.
For close explanatory views of particles, follow the [material and motion checks](references/art-direction.md#keep-close-particle-views-readable) and use the project's registered asset family.
Prepare a small project style sheet: reference roles, palette roles, exact fonts,
material/detail level, light, type emphasis, motion/transition rhythm and any brand
ending. Separate fixed identity choices from adjustable composition and
subject-specific artwork. Existing user-approved examples take precedence over
an internal score. Do not insert another publisher's logos or source footage.

## Design the visible mechanism

For each shot state the new visible fact, focal actor, independently changing
property, spatial relationship and visible consequence. Choose context, section,
close detail, comparison or result as useful; there is no universal shot count.
A crop or new heading on one static composition does not establish scene variety.
Camera motion supports object action; a zoom cannot substitute for it.
Use the [explanatory void checks](references/art-direction.md#design-an-explanatory-void)
when the brief calls for an isolated mechanism, instrument, or comparison.

For a field or population, establish the distributed action before following an
individual sample. Match subject, environment and instruments in material,
lighting, contour and detail level. Richness comes from useful depth planes,
occlusion, secondary response and changing states, not decorative texture alone.
Use characters and instruments only when they help tell this story.

Check [ground contact and readable scale](references/art-direction.md#maintain-continuity-and-readable-scale)
for mounted or grounded subjects. Review the established comparison before the
moving element enters, and play the opening cut and the last explanatory beat
at viewing size. Use the [shot timing checks](references/art-direction.md#finish-on-the-storys-clock).
For explanatory arrows, choose a consistent path and arrowhead and check their
moving clearance from text and targets; see [diagram arrows](references/art-direction.md#design-explanatory-arrows).

Look up suitable geometry and motion in the project's asset register. Adapt
parameters first. When a reusable form or behavior is missing, compare it with a
role-matched asset in the project's style, register its editable source and its
still and motion states, and reference that version from the scene. Keep the
story geometry, data and staging in the project. Use code/vector assets for exact
diagrams and type. Use image creation when bitmap illustration helps and the
required tool is available. Add a rendering framework only for a concrete
capability or demonstrated benefit.

For a cloud-formation story, use the role sequence in
[`engine/assets/weather/cloud-formation-v1.1.json`](engine/assets/weather/cloud-formation-v1.1.json)
and the project's native flow, volume, particle and cloud components. Treat its
lake-to-slope example as one pathway, not a rule for every cloud. Keep water
vapor visually symbolic and distinguish it from visible liquid droplets; show
the lift, cooling/saturation and droplet-formation stages as separate readable
actions. The cloud should gather from several independently moving lobes or
layers, not appear only as a single puff or a camera zoom. At the first readable
frame, the cloud must already read as a connected cloud, not separate bead-like
lobes. Keep the title-safe area clear of the sun and its halo. A return to a
previous environment should use a fresh viewpoint or an advanced state. Reuse the project's
palette and environment assets; add new artwork only when the registered parts
cannot perform the required role.

## Build with the local engine

Install the pinned Node dependency with `npm ci` from the skill folder.
Read [the recipe format](references/recipe-format.md) for a minimal executable
recipe, supported layer primitives and narration integration. Inspect the
relevant engine helper only when adding or adapting a capability. Domain-specific
components are optional building blocks, not required scene templates.

The native route uses Python, Node/Canvas and FFmpeg. Its baseline is portrait
9:16, authored in a 540 × 960 design space; do not promise other formats without
adapting and checking the renderer. The renderer uses one evaluator for the
storyboard, stills, short probes and complete video. Evaluate state from time and
seed random fields so out-of-order rendering is deterministic.

Compile an authored recipe to a fresh project directory:

```bash
python3 engine/scripts/compile_scenario.py \
  --recipe projects/my-film/recipe.json --out projects/my-film/compiled-v001
```

Validate the generated plan with:

```bash
python3 engine/scripts/check_project.py projects/my-film/compiled-v001/plan.json --mode final
```

Test the hardest changed interval when needed. A probe is at most five seconds
and three shots, retains the original timeline, and is not a compressed film:

```bash
node engine/scripts/render_project.cjs \
  --plan projects/my-film/compiled-v001/plan.json \
  --out "$PWD/projects/my-film/qa-v001" \
  --probe --start 0 --seconds 3 --picture-only
```

Use `--final` instead of probe flags for an authorized complete encode, choosing
a new output directory. Remove `--picture-only` when real narration and its
mix are ready. The renderer writes `picture.mp4` and, when audio is mixed,
`final.mp4`. A picture-only file is not a completed narrated deliverable.

## Synchronize text, action and sound

Keep spoken copy separate from screen copy and production notes. Render only
intended audience text. Use real font files with script coverage and proper
shaping. Measure emphasis lines below the complete glyphs, including descenders
and dots, throughout their animation; compare at intended viewing size.
Keep card text inset from borders and nearby captions clear of visible shadows
and other moving elements throughout the shot. Check actual shaped glyph bounds
after transforms at viewing size; see [typography](references/art-direction.md#treat-typography-as-artwork).
Time figures and labels to the narrated idea they explain. Hold each long enough
to read, and check both sides of the cut for early reveals and stray flashes.

Bind related motion and sharp SFX to one event clock. Carry object identity,
trajectory, state, attachment and contact through continuing views. Do not infer
anchors from an approximate face or object center. Keep independent mechanism
channels separate from whole-object/camera transforms.

Plan a small sound map alongside the storyboard. Choose distinct ambience and
action cues for visible events such as wind, snow friction, rain, filling or
pouring when the scene calls for them. Design entrances, duration and exits on
the same clock as the action and leave meaningful quiet around the hook. Reuse
the project's sound family and balance it around speech; do not add a sound to
every cut. The bundled original procedural candidates and selection guidance
are in [scene sound effects](references/recipe-format.md#scene-sound-effects).
Record the selected cue, role, source and listening status with the project.

Use the voice source and delivery requested by this project, not a mandatory
provider. Preserve original recordings and keep provider/model/settings/date
when known; never invent missing metadata. Measure supplied speech and pauses,
then align scene changes, emphasis and cues. Do not truncate words to fit an
assumed duration. The [recipe reference](references/recipe-format.md) explains
the supplied-recording handoff.
When asked for dialogue, provide copy-ready text in the current project's
established voice format on the first pass. For Persian, use pronunciation
diacritics and natural punctuation; retain delivery tags when requested or
established by a successful project example. Keep tags separate from screen
text, scene notes and SFX; do not impose one provider's syntax on other models.
Preserve user-confirmed pronunciation exceptions, including words that work
better without diacritics, within that project's voice/settings scope.
For a phrase that reads poorly, try the smallest relevant change to a mark,
spacing or pause. Record the wording and punctuation that work in the new take.
Preserve the exact submitted TTS input, including tags, for text/audio provenance.
An end card is optional and project-specific; time its arrival to the invitation
and finish after necessary speech/logo/click events, without an arbitrary tail.

When background music is requested or established by the project, record its
audio identity in the project style sheet: a default track, a small related set
of alternatives, selection reasons and any intentional quiet intervals. Reuse
that family across episodes; keep its actual tracks and brand choices in the
project. Keep narration, music, environmental ambience and event SFX separate.
Read [background music and mixing](references/recipe-format.md#background-music-and-mixing)
for the supported cue/envelope path. Preserve intelligible speech, unobtrusive
loops and the ending's clock. A skill-only update does not select a track,
generate audio or establish listening acceptance.

## Package publication materials

For a finished-video handoff, use these publication defaults unless the current
project explicitly requests a different format:

- **Cover:** extract a representative, readable frame from the actual final
  encoded video being delivered. Keep the in-film composition and text. Do not
  substitute a storyboard still, separate illustration, collage or redesigned
  poster. Avoid half-finished transitions, motion blur and incomplete text.
  Record the source video/version and selected timestamp or frame in the
  existing delivery notes; choose again if that video changes.
- **Caption:** one short, curiosity-provoking question, optionally followed by
  one brief intriguing sentence, plus a few topic-relevant hashtags. Keep the
  answer in the film; omit explanatory paragraphs, narration summaries and an
  automatic follow CTA. Honor the project's line format and hashtag cap,
  counting required brand tags toward the total. Check the actual copyable text.

Before handoff, check both the cover's source frame in this delivered video and
the caption's short format. A successful encode does not complete these checks.

## Review evidence and improve gradually

Inspect encoded output at its intended size and at normal speed. Check action
and transitions in playback; compare type/materials against actual reference
frames. Listen to the actual mix before claiming pronunciation, ambience balance
or hearing acceptance. Technical reports, dense stills and LUFS are useful
checks, not substitutes for watching or listening. Unobserved criteria remain
unreviewed; record the limitation without fabricating scores or requesting a
user review repeatedly just to close a technical checklist.

Record user feedback with version and timestamp, one improvement goal and the
observed result. Preserve a visually accepted detail level; fix comprehension,
readability or rhythm before adding polish. Numeric targets apply only when
explicitly requested, not as a universal 8.5 gate. Keep artistic, motion, audio,
style and technical judgments separate. Recheck affected evidence when the
recipe, media, assets or effective code changes. Report actual token usage only
when measured; text size and elapsed time are different metrics.
