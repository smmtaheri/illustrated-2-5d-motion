# Optional weather example

## Cloud formation as a visible process

When a story explains cloud formation, use
[`cloud-formation-v1.1.json`](../engine/assets/weather/cloud-formation-v1.1.json)
as a role map, not a fixed storyboard. Choose one physically valid lift pathway
for the episode and state that it is an example. A surface source can establish
moisture; moving air transports it; terrain, convection or a front can lift it.
As the air rises and expands, show cooling. At saturation, show vapor
condensing on small airborne particles into liquid droplets or ice, as the
episode's conditions support. The cloud becomes visible as an aggregation of
many small particles, not as opaque steam.

Give each stage a different visual job: environmental context, an airflow or
cross-section, an uncluttered explanatory view, a close microphysical view, and
a return to the larger environment. A cut into a void can clarify pressure or
particle scale, but preserve palette, light and material. Use independently
moving flow strands, parcel/pressure response, nucleation particles and cloud
lobes where they help explain the cause. The lobe assembly should have staged
entries and overlap; inflating one outline alone is not enough. Keep instruments
without unsupported numeric readings, avoid implying that all cloud water is
liquid, and label a scientific diagram as symbolic only when viewers otherwise
could read its scale literally.

Use this before choosing assets or arranging shots; adapt to the current brief.


## Reading maps and comparing accumulations

Start with the quantity the chart displays. Have a viewer read the valid
time or the start and end of an accumulation, then the unit and the
legend. Pick one location and carry its anchor through the forecast layer,
legend callout and comparison. A change of viewing angle or layer should
preserve that anchor. If a location remains on screen while the data
changes, label the time and keep the range and units visible.

For a real chart, use an original export with enough source pixels for
the displayed crop. Carry over its time zone, units, attribution and
bin boundaries with the map. Show numbers next to the legend swatches
at phone size. A teaching map can simplify geography and use sample
values. Mark it as an example and use its own scale. For a wind map,
check whether a mark shows the direction of travel or a wind's named
source direction. For a pressure map, label contour values on the lines
and compare spacing only where the contour interval and map scale match.

The optional Canvas helpers in
[`chart_parts.cjs`](../engine/scripts/chart_parts.cjs) work with caller
data and palettes. They can be used in a custom scene alongside the
native recipe. They have no external media inputs of their own.

- `chartFrame({x, y, width, height, skewX, skewY})` places a normalized
  layer with `drawLayer(ctx, image)` and returns the same `project([u,v])`
  for locations and contours. Use the same transform for all layers
  of that view. It is an affine placement tool and does not compute
  a geographical projection.
- `binnedLegend(edges, colors, layout)` returns bins, labeled tick
  positions, and `binFor(value)`. Use `equal` for uniform visual
  swatches and `proportional` when the product scales visual widths
  by numeric range. Values outside the declared range return null.
- `windTravel(fromDegrees)` converts a meteorological source bearing
  to a unit motion vector for a north-up map. Scale the arrow using
  the data encoding of the current chart.
- `accumulation([{start, end, rate}, …], time)` integrates constant
  rates on a shared clock. Use it with `drawGauge(ctx, settings)` to
  render two levels that rise at different speeds and end at the same
  amount. Use the same floor, height, maximum and tick values for both
  gauges. The returned surface coordinate is available for drop contact
  and an equality line. Any gap between rate intervals adds zero.

Begin the comparison while both gauges are empty, give each change a
visible cause, and hold the final levels long enough to compare them.
The scripted intervals represent two possible patterns of precipitation.
An accumulation chart alone does not provide the time history inside
its window.

## Sections and boundaries

Use the optional Canvas module [section_parts.cjs](../engine/scripts/section_parts.cjs)
in a custom scene. Choose a clock value for a still. Pass elapsed seconds and
normalized progress from the same clock for moving layers. The example uses
illustrative coordinates. Supply the verified interval, units, labels, colors
and geometry for the actual subject.

```js
const {levelAxis, drawCloudField, frontPath} = require('./engine/scripts/section_parts.cjs');
const axis = levelAxis({top: 100, bottom: 500, max: 10, ticks: [0, 2, 5, 10]});
const boundary = frontPath([[40, 590], [240, 560], [490, 620]],
                           {kind: 'stationary', side: 1, spacing: 50, size: 12});

function plate(ctx, elapsed, palette) {
  const progress = elapsed / 2;
  const range = axis.drawBand(ctx, {left: 52, right: 500, low: 2, high: 5,
    fill: palette.tint, ink: palette.accent, progress});
  drawCloudField(ctx, {x: 66, y: range.top, width: 414, height: range.bottom-range.top,
    columns: 6, rows: 3, light: palette.cloud, shadow: palette.shade,
    seconds: elapsed, speed: 9});
  boundary.draw(ctx, {colors: palette, progress});
  return {marks: axis.marks, cursor: range.cursor};
}
```

- `levelAxis` maps values through `y(value)`. Use its `marks` for the label
  positions. `band(low, high, progress)` returns geometry alone. Distinguish
  a base interval from a full object extent. If the scale changes, compute
  the object anchors, ticks and highlight from the new axis together.
- `drawCloudField` clips at the supplied rectangle. Adjust row count, column
  count and shading to distinguish fields at a common scale. Keep `seed`
  and elapsed time continuous over a cut. Omit `shadow` for a lighter field.
  Speed is in scene units per second at full depth and may be negative.
- `frontPath` accepts `cold`, `warm`, `stationary` or `occluded`. Set the
  corresponding `cold`, `warm` and `occluded` colors on the palette.
  Stationary marks alternate sides. Occluded marks alternate shapes on one
  side. With canvas Y increasing downwards, `side: 1` puts the first mark
  below a left-to-right segment. Reversing the path also reverses its normal.
  Mark spacing follows path length. `progress` reveals the fixed path from
  its first point. For comparisons between observations, keep the same crop
  and show the recorded line for each time. Label a reveal as a reading aid
  if viewers could mistake it for physical travel.
