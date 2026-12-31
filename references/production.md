# Compile, review and deliver

## Build with the local engine

Install the pinned Node dependency with `npm ci` from the skill folder.
Read [the recipe format](recipe-format.md) for a minimal executable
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

For frame-only inspection use `--storyboard-only`. In a preview use
`--hide-headings` to test dependence on titles or `--camera-locked` to isolate
object motion. The renderer reserves a fresh output directory and refuses an
existing destination. If an encode fails, keep that directory for diagnosis
and use a new version on retry.

## Synchronize text, action and sound

Keep spoken copy separate from screen copy and production notes. Render only
intended audience text. Use real font files with script coverage and proper
shaping. Measure emphasis lines below the complete glyphs, including descenders
and dots, throughout their animation; compare at intended viewing size.
Keep card text inset from borders and nearby captions clear of visible shadows
and other moving elements throughout the shot. Check actual shaped glyph bounds
after transforms at viewing size; see [typography](art-direction.md#treat-typography-as-artwork).
Time figures and labels to the narrated idea they explain. Hold each long enough
to read, and check both sides of the cut for early reveals and stray flashes.

Bind related motion and sharp SFX to one event clock. Carry object identity,
trajectory, state, attachment and contact through continuing views. Do not infer
anchors from an approximate face or object center. Keep independent mechanism
channels separate from whole-object/camera transforms.

For a series, use the project's [sound identity](creative-profile.md#sound-identity)
to choose what to repeat and what to change. Plan [scene sound](recipe-format.md#scene-sound-direction)
alongside the storyboard. Choose distinct ambience and
action cues for visible events such as wind, snow friction, rain, filling or
pouring when the scene calls for them. Design entrances, duration and exits on
the same clock as the action and leave meaningful quiet around the hook. Reuse
the project's sound family and balance it around speech; do not add a sound to
every cut. The bundled original procedural candidates and selection guidance
are in [scene sound effects](recipe-format.md#scene-sound-effects).
Record the selected cue, role, source and listening status with the project.

Use the voice source and delivery requested by this project, not a mandatory
provider. Preserve original recordings and keep provider/model/settings/date
when known; never invent missing metadata. Measure supplied speech and pauses,
then align scene changes, emphasis and cues. Do not truncate words to fit an
assumed duration. The [recipe reference](recipe-format.md) explains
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

When background music is requested or established by the project, record the
project strategy and the episode's choice. For a cue tailored to the episode,
plan its pulse and density around the actual narration and the moments that
carry the story. Record what you learned from references and how you reviewed
them. Read [background music and mixing](recipe-format.md#background-music-and-mixing)
for arranging, screening, and mixing a cue. A skill-only update does not produce
audio or establish listening acceptance.

Choose sound by its role in the story: pulse for motion, quiet around a
delicate comparison, ambience for space, or a cue for a decisive contact.
Effects may be naturalistic, or deliberately explanatory when the distinction
is clear. Try the cues under the actual speech and check transitions between
quiet passages and busier sections. At the close, check that the cue and last
word can both be heard.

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

To verify a reviewed handoff, use `check_project.py PLAN --mode final
--render-manifest RENDER_MANIFEST --require-approvals` after recording actual
observations. For transfer, name the active recipe and version, fixed shot IDs,
resolved inputs, rendered file and review status. Keep publishing authorization
and the rendering status distinct.
