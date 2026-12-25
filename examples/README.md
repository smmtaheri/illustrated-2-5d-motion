# Run the examples

These original source fixtures exercise an industrial cutaway, a fictional
timeline and a Persian data comparison. They use authored shapes, bundled
fonts and one original effect in the night example. “Fictional” and “hypothetical”
are visible in the relevant films. Keep generated files in your own workspace.

| Recipe | Technique | Public proof |
| --- | --- | --- |
| [gate.json](gate.json) | Same-scale forward and reverse sectional views | Read the gate's response and the token stopping at contact |
| gate.json with [night.json](night.json) | Same two explanatory shots with a different palette, typography, and optional sign-off | Check the settled graphic and original tick |
| [timeline.json](timeline.json) | Fictional departure and arrival, two narrative beats with continuous position | The last outgoing position matches the first incoming position |
| [readings-fa.json](readings-fa.json) | Persian labels and hypothetical measurements with separate data colors | Read the values and compare the bars against a shared baseline |

The gate storyboard shows the gate and token entering from initial rest in
`open`, the token stopping in `closed`, and the separately authored `end`
card if selected. Voice lines in these files are optional writing examples.
For a narrated variant, set the requested audio mode, use a measured take
and follow the [recording handoff](../references/recipe-format.md#supplied-narration).

From the skill folder after installing dependencies:

```bash
python3 engine/scripts/compile_scenario.py \
  --recipe examples/gate.json --out projects/demo/technical-plan
node engine/scripts/render_project.cjs \
  --plan projects/demo/technical-plan/plan.json \
  --out "$PWD/projects/demo/technical-v001" --final
```

Repeat with `--profile night.json` on the compiler to apply the second style to the same recipe.
Choose new plan and output directories for each variant. Keep your creative
profile and final recipe together when handing off. Compiled outputs provide a
sheet with matching shot IDs, frame inventory and `applied-profile.json`.

See [validation and transfer](../references/validation.md) for the starting
point, scope checks and limits of the observed tests.
