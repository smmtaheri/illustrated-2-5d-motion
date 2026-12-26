'use strict';

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

// Coordinates are normalized to the source map. The same transform places
// the layer, markers and contour vertices after a crop or tilt.
function chartFrame({ x, y, width, height, skewX = 0, skewY = 0 }) {
  if (![x, y, width, height, skewX, skewY].every(Number.isFinite) || width <= 0 ||
      height <= 0 || width * height <= skewX * skewY) {
    throw new RangeError('Chart frame needs a finite, nondegenerate transform.');
  }
  const project = ([u, v]) => [x + width * u + skewX * v, y + skewY * u + height * v];
  return {
    project,
    drawLayer(context, image) {
      context.save();
      try {
        context.transform(width, skewY, skewX, height, x, y);
        context.drawImage(image, 0, 0, 1, 1);
      } finally {
        context.restore();
      }
    },
  };
}

function binnedLegend(edges, colors, layout = 'equal') {
  if (!Array.isArray(edges) || !Array.isArray(colors) || edges.length < 2 ||
      colors.length !== edges.length - 1 ||
      edges.some((edge, i) => !Number.isFinite(edge) || (i > 0 && edge <= edges[i - 1])) ||
      !['equal', 'proportional'].includes(layout)) {
    throw new RangeError('Provide increasing numeric edges and one color per bin.');
  }
  const range = edges.at(-1) - edges[0];
  const positions = edges.map((edge, i) => layout === 'equal'
    ? i / colors.length : (edge - edges[0]) / range);
  const bins = colors.map((color, i) => ({
    from: edges[i], to: edges[i + 1], start: positions[i], end: positions[i + 1], color,
  }));
  function binFor(value) {
    if (!Number.isFinite(value) || value < edges[0] || value > edges.at(-1)) return null;
    const index = Math.min(edges.findLastIndex(edge => value >= edge), bins.length - 1);
    return bins[index];
  }
  return { bins, ticks: edges.map((value, i) => ({ value, offset: positions[i] })), binFor };
}

// Heading is the direction the wind comes FROM, measured clockwise from map north.
// Returns the direction of travel in screen coordinates for a north-up chart.
function windTravel(fromDegrees) {
  if (!Number.isFinite(fromDegrees)) throw new TypeError('Expected a finite wind bearing.');
  const radians = (fromDegrees + 180) * Math.PI / 180;
  return [Math.sin(radians), -Math.cos(radians)];
}

// One interval has { start, end, rate }. Units must be compatible, e.g. hours and
// mm/hour. Gaps contribute zero. Each scenario is measured from the same clock.
function accumulation(intervals, time) {
  if (!Number.isFinite(time)) throw new TypeError('Expected a finite time.');
  let previousEnd = -Infinity;
  let amount = 0;
  for (const { start, end, rate } of intervals) {
    if (![start, end, rate].every(Number.isFinite) || start < previousEnd || end <= start || rate < 0) {
      throw new RangeError('Rates require sorted, nonoverlapping intervals and nonnegative values.');
    }
    amount += rate * clamp(time - start, 0, end - start);
    previousEnd = end;
  }
  return amount;
}

// The caller defines the palette, unit label and scale. Give comparable gauges
// identical floor, height, tick values and max so that equal amounts align.
function drawGauge(context, { x, floor, width, height, max, amount, ticks = [],
  water = '#68c6ca', waterTop = '#aaf4ed', glass = '#0f2638', stroke = '#e6f4f4' }) {
  if (![x, floor, width, height, max, amount, ...ticks].every(Number.isFinite) ||
      width <= 0 || height <= 0 || max <= 0 || amount < 0 || amount > max ||
      ticks.some(tick => tick < 0 || tick > max)) {
    throw new RangeError('Gauge dimensions, amount and ticks must fit the declared scale.');
  }
  const radius = width / 2;
  const top = floor - height;
  const surface = floor - height * amount / max;
  const depth = Math.min(radius * .24, height * .08);
  const lip = (y, fill, line) => {
    context.beginPath();
    context.ellipse(x, y, radius, depth, 0, 0, 2 * Math.PI);
    if (fill) { context.fillStyle = fill; context.fill(); }
    if (line) { context.strokeStyle = line; context.stroke(); }
  };
  context.save();
  try {
    context.fillStyle = glass;
    context.fillRect(x - radius, top, width, height);
    lip(floor, glass, stroke);
    if (amount > 0) {
      context.fillStyle = water;
      context.fillRect(x - radius, surface, width, floor - surface);
      lip(floor, water);
      lip(surface, waterTop, stroke);
    }
    context.beginPath();
    context.moveTo(x - radius, top);
    context.lineTo(x - radius, floor);
    context.moveTo(x + radius, top);
    context.lineTo(x + radius, floor);
    for (const tick of ticks) {
      const y = floor - height * tick / max;
      context.moveTo(x - radius, y);
      context.lineTo(x - radius + width * .12, y);
    }
    context.strokeStyle = stroke;
    context.stroke();
    lip(top, null, stroke);
  } finally {
    context.restore();
  }
  return { surface, floor };
}

module.exports = { chartFrame, binnedLegend, windTravel, accumulation, drawGauge };
