"""Measure clearance between rendered text and nearby screen-space rectangles.

The caller supplies actual glyph bounds and visible border/shadow/object bounds,
all as (left, top, width, height) in the same final screen coordinate system.
This helper does not shape text, estimate visible shadows, follow transforms or
select animation frames. Check those independently using the actual render.
"""

from math import hypot, isfinite


def _rect(value):
    if len(value) != 4:
        raise ValueError("expected (left, top, width, height)")
    x, y, w, h = map(float, value)
    if not all(isfinite(v) for v in (x, y, w, h)) or w <= 0 or h <= 0:
        raise ValueError("rectangle coordinates must be finite and size positive")
    return x, y, x + w, y + h


def _distance(a, b):
    # AABB separation, including diagonals; intersection or touching has zero gap.
    dx = max(b[0] - a[2], a[0] - b[2], 0.0)
    dy = max(b[1] - a[3], a[1] - b[3], 0.0)
    return hypot(dx, dy)


def check_text_clearance(glyph_bounds, card_bounds, *, mode, min_gap, obstacles=()):
    """Check a label inside a card or outside its visible footprint.

    For ``inside``, card_bounds is the *inner* border rectangle: its four edge
    gaps are checked. Do not include a shadow hidden underneath that card in
    obstacles. For ``outside``, card_bounds includes the visible card border;
    supply visible shadow bounds and other nearby elements as ``obstacles``.
    A gap is sufficient only when it is positive and at least ``min_gap``.
    """
    glyph, card = _rect(glyph_bounds), _rect(card_bounds)
    min_gap = float(min_gap)
    if not isfinite(min_gap) or min_gap < 0:
        raise ValueError("min_gap must be finite and nonnegative")
    if mode == "inside":
        edges = {"left": glyph[0] - card[0], "top": glyph[1] - card[1],
                 "right": card[2] - glyph[2], "bottom": card[3] - glyph[3]}
        gaps = {f"card_{key}": value for key, value in edges.items()}
    elif mode == "outside":
        gaps = {"card": _distance(glyph, card)}
    else:
        raise ValueError("mode must be 'inside' or 'outside'")
    for index, obstacle in enumerate(obstacles):
        gaps[f"obstacle_{index}"] = _distance(glyph, _rect(obstacle))
    return {"ok": all(gap > 0 and gap >= min_gap for gap in gaps.values()),
            "min_gap": min_gap, "gaps": gaps}
