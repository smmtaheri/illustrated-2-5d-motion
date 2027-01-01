# Reusable assets by role

| Need | Existing building block | Check |
| --- | --- | --- |
| Editable silhouette or moving part | `shape` with matte material, layered `group` or `instance` | Readable contour, consistent lighting, pivot/contact, before and after |
| One or more instruments | `gauge`, `thermometer`, custom shape + pointer on a shared event | Unit and interval, correct response to the represented event |
| Section, range or flow | Clipped group, `volume`, event-driven path or [guide arrow](art-direction.md#design-explanatory-arrows) | Visible boundary, source and destination, text clearance |
| Map, graph or timed sequence | Shapes, exact data, labels and [chart helpers](weather.md#reading-maps-and-comparing-accumulations) | Data, palette, time window and labels agree |
| Character, setting or product insert | Caller illustration or native shapes | Compare with a role-matched reference in the actual frame |
| Height bands, repeated cloud forms and chart boundaries | [Section helpers](weather.md#sections-and-boundaries) | Shared scale, stable marks, an explicit direction on each path and the same clock for continuing movement |
| Weather components | [Optional weather example](weather.md) | Correct material cues and meaningful change for this subject |

See [recipe fields](recipe-format.md#layer-and-asset-vocabulary) and the [demo
sources](../examples/README.md) for executable shapes, contact and profiles.

First search the active project's asset register by role and status. Reuse an
existing version if its lighting, scale and range of motion fit. If a new
asset is needed, sketch its silhouette and material, separate any moving
parts, set anchors, and plot the starting pose, motion limits and result.
Sample the same editable source as a still and a short clip. Mark candidates
and observed checks accurately. Register provenance, usage rights,
ID/version, source path or hash and supported views. Record any reference's
approved role. Keep those project records and assets in the project workspace.
