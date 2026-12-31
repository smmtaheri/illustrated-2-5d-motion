# Creative profiles

A user can describe a look in a sentence or provide reusable settings. Translate
the brief into concrete palette roles, material and lighting choices, typography,
framing and sound. State important inferences as choices the user can edit. E.g.
“an old engineering manual” can mean cream paper, ink outlines, sectional views
and a steady camera. Keep story facts, sources, script, layout and clock in the
film recipe. Keep the profile next to the recipe or in the caller's private
profile library.

Set recipe `creative_profile` to a relative JSON path or pass `--profile` with a
path relative to the recipe to preview a different profile. This is a sample profile:

```json
{
  "schema_version": 1,
  "name": "Workshop notebook",
  "preferences": {
    "voice": "Calm conversational explanation",
    "camera": "Steady comparison with a close view at the point of contact",
    "material": "Matte ink on cream paper"
  },
  "colors": {"background": "#EEE0C6", "ink": "#283746", "accent": "#AA4824"},
  "language": {"overall": "en"},
  "typography": {"regular": "Inter-Reel-Bold.ttf", "bold": "Inter-Reel-Bold.ttf", "licenses": ["LICENSE-Inter.txt"]},
  "audio": {"mode": "silent"},
  "ending": "none"
}
```

- **Authoring preferences** guide writing and staging. Put camera, timing, light,
  material, caption style and voice directions into the actual writing, recipe
  or delivery. The compiler records these preferences without interpreting prose.
- **Applied by the compiler**: language, registered typography, heading
  transition, audio mode, mix target, ambience gain and explicit color references
  in object layers or shot layers/title. Write e.g. `"fill": "$color.accent"`.
  Keep exact data and legend colors in the recipe when their meaning is tied to
  the source. Keep a second channel such as labels or shape for important data
  distinctions and check contrast at viewing size.
- **Ending**: mark the optional final shot with `"end_card": true`. Author its
  layers, assets, motion and cues in the recipe. A profile can select `none`,
  `card` (requires the shot), or `as-authored`. Time the cue and visible change
  together, leave a readable settle, and match the actual closing speech. If
  using the same subject without the ending, align the supplied WAV to that cut.
- **Precedence**: recipe fields win over profile defaults. Use recipe
  `color_overrides` for one-film exceptions. Colors in existing recipes remain
  explicit. Select actual music or ambience assets in the recipe with your
  usage rights and source recorded. A silent recipe rejects added audio cues.
- **Verification**: `applied-profile.json` reports the active shot IDs,
  substituted colors, language, declared typography and sound mode. Inspect the
  rendered text and frames before claiming a brand or style match. Profile paths
  and entries are kept with the compiled project.

## Sound identity

For a series, record the audible features viewers should recognize and the
choices that follow each story. For example, a workshop series might open with
the same close, conversational voice. A delicate repair could use bare room
tone and a soft click at contact. A fast assembly could carry an original
percussive score that pauses at the decisive step.

This optional fragment belongs inside a project's `preferences` object.

```json
{
  "sound_identity": {
    "keep": "Close narration with space around the first question",
    "vary": "Opening sound, pulse, instrument and place of the musical peak",
    "reserve": "One latch sound when the closing mark locks into place"
  }
}
```

These are authoring notes. Select the project's own assets and put times and
levels in [scene sound direction](recipe-format.md#scene-sound-direction).
Omit a closing cue when its action is absent. Leave silent projects silent.
When comparing past films, label each observation as a plan, an excerpt with
its time range, or playback of a specific mix. Check the first key phrase,
densest explanation, main action and ending on the next authorized playback.
Keep listening judgments open until that review.
