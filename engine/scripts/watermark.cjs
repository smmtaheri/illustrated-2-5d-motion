'use strict';

const anchors = new Set(['top-left', 'top-right', 'bottom-left', 'bottom-right']);

function unit(value, fallback, min, max, label) {
  const result = value ?? fallback;
  if (!Number.isFinite(result) || result < min || result > max) {
    throw new Error(`Invalid watermark ${label}: expected ${min}–${max}`);
  }
  return result;
}

/** Compose a single credit over the completed frame in screen coordinates. */
function createWatermark(config, loadImage, shotIds) {
  if (config == null) return () => {};
  if (typeof config !== 'object' || Array.isArray(config) ||
      typeof config.asset_id !== 'string' || !config.asset_id) {
    throw new Error('A watermark needs an illustration asset_id.');
  }
  const defaultAnchor = config.anchor ?? 'top-left';
  const overrides = config.shot_anchors ?? {};
  if (!anchors.has(defaultAnchor) || typeof overrides !== 'object' || Array.isArray(overrides)) {
    throw new Error('Invalid watermark placement.');
  }
  const knownShots = new Set(shotIds);
  for (const [id, anchor] of Object.entries(overrides)) {
    if (!knownShots.has(id) || !anchors.has(anchor)) {
      throw new Error(`Invalid watermark placement for shot ${id}.`);
    }
  }
  const fraction = unit(config.width, .2, .04, .4, 'width');
  const opacity = unit(config.opacity, .95, .15, 1, 'opacity');
  const insetX = unit(config.inset_x, .07, .01, .25, 'inset_x');
  const insetTop = unit(config.inset_top, .045, .01, .25, 'inset_top');
  const insetBottom = unit(config.inset_bottom, .17, .01, .35, 'inset_bottom');
  const mark = loadImage(config.asset_id);
  if (!mark?.width || !mark?.height) throw new Error('Watermark artwork is empty.');

  return (canvas, shotId) => {
    const anchor = Object.hasOwn(overrides, shotId) ? overrides[shotId] : defaultAnchor;
    const width = Math.round(canvas.width * fraction);
    const height = Math.round(width * mark.height / mark.width);
    const dx = Math.round(canvas.width * insetX);
    const dy = Math.round(canvas.height * (anchor.startsWith('top') ? insetTop : insetBottom));
    if (height + 2 * dy > canvas.height || width + 2 * dx > canvas.width) {
      throw new Error('The watermark and insets do not fit the output frame.');
    }
    const x = anchor.endsWith('left') ? dx : canvas.width - dx - width;
    const y = anchor.startsWith('top') ? dy : canvas.height - dy - height;
    const ctx = canvas.getContext('2d');
    ctx.save();
    try {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalAlpha = opacity;
      ctx.globalCompositeOperation = 'source-over';
      ctx.filter = 'none';
      ctx.shadowColor = 'transparent';
      ctx.drawImage(mark, x, y, width, height);
    } finally {
      ctx.restore();
    }
  };
}

module.exports = { createWatermark };
