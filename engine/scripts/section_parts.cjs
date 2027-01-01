'use strict';

// Standalone Canvas helpers for static plates and time-driven overlays.
// Geometry, data, palette, timing and text all come from the calling scene.
function fraction(value) {
  if (!Number.isFinite(value)) throw new TypeError('Expected finite progress');
  return Math.min(1, Math.max(0, value));
}

function levelAxis({top, bottom, min = 0, max, ticks = []}) {
  if (![top, bottom, min, max].every(Number.isFinite) || bottom <= top || max <= min ||
      !Array.isArray(ticks) || !ticks.every(Number.isFinite)) {
    throw new RangeError('Provide a nonempty vertical interval and numeric ticks');
  }
  const y = value => bottom - (bottom - top) * ((value - min) / (max - min));
  const marks = [...new Set(ticks)].filter(v => min <= v && v <= max).sort((a, b) => a - b)
    .map(value => ({value, y: y(value)}));

  function band(low, high, progress = 1) {
    if (!(Number.isFinite(low) && Number.isFinite(high) && min <= low && low < high && high <= max)) {
      throw new RangeError('Band must lie within the plotted interval');
    }
    const value = low + (high - low) * fraction(progress);
    return {top: y(high), bottom: y(low), cursor: y(value), value};
  }

  function drawBand(ctx, {left, right, low, high, fill, ink, progress = 1, lineWidth = 2}) {
    if (![left, right, lineWidth].every(Number.isFinite) || right <= left || lineWidth <= 0 ||
        !fill || !ink) throw new RangeError('Expected band bounds, fill and ink');
    const range = band(low, high, progress);
    ctx.save();
    try {
      ctx.fillStyle = fill;
      ctx.fillRect(left, range.top, right - left, range.bottom - range.top);
      ctx.strokeStyle = ink;
      ctx.lineWidth = lineWidth;
      ctx.beginPath();
      ctx.moveTo(left, range.bottom);
      ctx.lineTo(left, range.cursor);
      ctx.lineTo(right, range.cursor);
      ctx.stroke();
    } finally { ctx.restore(); }
    return range;
  }
  return {y, marks, band, drawBand};
}

// Measure once. Revealing a longer prefix never changes the marks already on screen.
function frontPath(points, {kind, side = 1, spacing = 32, size = 9}) {
  if (!['cold', 'warm', 'stationary', 'occluded'].includes(kind) || ![1, -1].includes(side) ||
      !Number.isFinite(spacing) || !Number.isFinite(size) || size <= 0 || spacing <= size * 2 ||
      !Array.isArray(points)) throw new RangeError('Check front type, orientation and symbol spacing');
  let length = 0;
  const edges = [];
  let last;
  for (const point of points) {
    if (!Array.isArray(point) || point.length !== 2 || !point.every(Number.isFinite)) {
      throw new TypeError('Expected finite [x,y] pairs');
    }
    const [x,y] = point;
    if (last) {
      const dx = x-last[0], dy = y-last[1], n = Math.hypot(dx,dy);
      if (n > 0) {
        edges.push({x:last[0], y:last[1], dx:dx/n, dy:dy/n, a:length, b:length+n});
        length += n;
      }
    }
    last = point;
  }
  if (!Number.isFinite(length) || !length || length / spacing > 10000) {
    throw new RangeError('Expected a visible path with reasonable symbol spacing');
  }
  const alternating = kind === 'stationary' || kind === 'occluded';
  const face = i => (kind === 'cold' || (alternating && i % 2 === 1)) ? 'cold' : 'warm';
  const ink = i => kind === 'occluded' ? 'occluded' : face(i);
  const position = (e, d) => [e.x+(d-e.a)*e.dx, e.y+(d-e.a)*e.dy];
  const symbols = [];
  let edgeIndex = 0;
  for (let i=0, d=spacing/2; d+size<=length; i++, d+=spacing) {
    while (edges[edgeIndex].b < d) edgeIndex++;
    const e = edges[edgeIndex];
    const [x,y] = position(e,d);
    symbols.push({x,y, distance:d, radians:Math.atan2(e.dy,e.dx), ink:ink(i),
      shape:face(i)==='cold' ? 'triangle' : 'semicircle',
      side:kind==='stationary' && i%2 ? -side : side});
  }

  function draw(ctx, {colors, progress=1, width=3}) {
    const stop = length*fraction(progress);
    if (!colors?.[ink(0)] || !colors[ink(1)] || !Number.isFinite(width) || width<=0) {
      throw new RangeError('Missing front colors or invalid width');
    }
    ctx.save();
    try {
      ctx.lineWidth = width;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'butt';
      let j=0;
      for (let i=0, a=0; a<stop; i++) {
        const b = kind === 'stationary' ? Math.min(stop,(i+1)*spacing) : stop;
        while (edges[j].b <= a && j+1 < edges.length) j++;
        ctx.strokeStyle=colors[ink(i)];
        ctx.beginPath();
        ctx.moveTo(...position(edges[j],a));
        while (edges[j].b < b) {
          ctx.lineTo(...position(edges[j], edges[j].b));
          j++;
        }
        ctx.lineTo(...position(edges[j],b));
        ctx.stroke();
        a=b;
      }
      for (const mark of symbols) {
        if (mark.distance+size > stop) break;
        ctx.save();
        ctx.translate(mark.x,mark.y);
        ctx.rotate(mark.radians);
        ctx.scale(1,mark.side);
        ctx.fillStyle=colors[mark.ink];
        ctx.beginPath();
        if (mark.shape==='triangle') {
          ctx.moveTo(-size,0);
          ctx.lineTo(0,size*1.22);
          ctx.lineTo(size,0);
        } else {
          ctx.arc(0,0,size,0,Math.PI);
        }
        ctx.closePath();
        ctx.fill();
        ctx.restore();
      }
    } finally { ctx.restore(); }
  }
  return {length, symbols, draw};
}

// A field drifts under a fixed crop. Each row repeats off-screen, with a
// distinct speed and scale. The phase of each lobe is stable across cuts.
function drawCloudField(ctx, {x,y,width,height, rows,columns, light,shadow,
                              seconds=0, speed=0, seed=0}) {
  if (![x,y,width,height,seconds,speed,seed].every(Number.isFinite) ||
      !(width>0 && height>0) || !Number.isInteger(rows) || !Number.isInteger(columns) ||
      rows<1 || columns<1 || rows*columns>10000 || !light) {
    throw new RangeError('Supply bounds, light color, positive row and column counts and a finite clock');
  }
  const dx=width/columns, dy=height/rows;
  ctx.save();
  try {
    ctx.beginPath();
    ctx.rect(x,y,width,height);
    ctx.clip();
    for (let r=0; r<rows; r++) {
      const depth=.62+.38*(r+1)/rows;
      const offset=seconds*speed*depth + (r%2)*dx/2;
      for (let c=0; c<columns; c++) {
        const phase=seed+17*c+31*r;
        const u=(c+.5)*dx + offset + .1*dx*Math.sin(phase);
        const mid=x+((u%width)+width)%width;
        const base=y+dy*(r+.5+.14*Math.cos(phase));
        const radius=Math.min(.46*dx,.71*dy)*depth*(.9+.1*Math.sin(phase+2));
        for (const cx of [mid-width,mid,mid+width]) {
          if (cx+radius<x || cx-radius>x+width) continue;
          if (shadow) {
            ctx.fillStyle=shadow;
            ctx.beginPath();
            ctx.ellipse(cx,base+.14*radius,radius,.28*radius,0,0,2*Math.PI);
            ctx.fill();
          }
          ctx.fillStyle=light;
          ctx.beginPath();
          for (const [shift,rise,w,h] of [[-.5,0,.5,.23],[0,-.13,.53,.32],[.55,.01,.45,.21]]) {
            ctx.moveTo(cx+radius*(shift+w),base+rise*radius);
            ctx.ellipse(cx+shift*radius,base+rise*radius,w*radius,h*radius,0,0,2*Math.PI);
          }
          ctx.fill();
        }
      }
    }
  } finally { ctx.restore(); }
}
module.exports={levelAxis,frontPath,drawCloudField};
