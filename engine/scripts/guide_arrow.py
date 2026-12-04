"""Editable curved diagram arrows and conservative local exclusion checks.

This helper does not infer text bounds, animate cameras or judge appearance.
Give it exclusion rectangles covering the rendered text and its entire motion.
"""
from math import cos, hypot, radians, sin


def _point(p):
    if len(p) != 2:
        raise ValueError("points must have two coordinates")
    return float(p[0]), float(p[1])


def _intersects_box(a, b, box, pad):
    """Liang-Barsky segment/expanded rectangle intersection, including edges."""
    x, y, w, h = map(float, box)
    if w < 0 or h < 0:
        raise ValueError("exclusion box width and height must be nonnegative")
    low_x, high_x = x - pad, x + w + pad
    low_y, high_y = y - pad, y + h + pad
    dx, dy = b[0] - a[0], b[1] - a[1]
    low, high = 0.0, 1.0
    for p, q in ((-dx, a[0] - low_x), (dx, high_x - a[0]),
                 (-dy, a[1] - low_y), (dy, high_y - a[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return False
            continue
        t = q / p
        if p < 0:
            low = max(low, t)
        else:
            high = min(high, t)
        if low > high:
            return False
    return True


def guide_arrow(ident, start, control1, control2, end, *, start_s=0,
                duration=0.5, color="#ffffff", width=3, head_length=10,
                head_angle=28, clearance=3, avoid=(), samples=48):
    """Return editable native shape layers for a cubic arrow.

    ``avoid`` is an iterable of ``(left, top, width, height)`` rectangles in the
    same local coordinates as the four control points. Raises ValueError when
    the sampled shaft or either head segment crosses an expanded rectangle.
    Check screen-space transforms, real type bounds and playback separately.
    """
    if not ident or duration <= 0 or start_s < 0 or width <= 0 or head_length <= 0:
        raise ValueError("id and positive geometry/duration are required")
    if clearance < 0 or not 0 < head_angle < 90 or samples < 4:
        raise ValueError("invalid clearance, head angle or sample count")
    p0, p1, p2, p3 = map(_point, (start, control1, control2, end))
    tangent = (p3[0] - p2[0], p3[1] - p2[1])
    length = hypot(*tangent)
    if length < 1e-9:
        raise ValueError("end tangent must have nonzero length")
    ux, uy = tangent[0] / length, tangent[1] / length
    angle = radians(head_angle)
    arms = []
    for sign in (-1, 1):
        vx = ux * cos(angle) - sign * uy * sin(angle)
        vy = uy * cos(angle) + sign * ux * sin(angle)
        arms.append((p3[0] - head_length * vx, p3[1] - head_length * vy))
    points = []
    for i in range(samples + 1):
        t = i / samples
        u = 1 - t
        points.append(tuple(u**3 * p0[j] + 3*u*u*t * p1[j] +
                            3*u*t*t * p2[j] + t**3 * p3[j] for j in (0, 1)))
    segments = list(zip(points, points[1:])) + [(arms[0], p3), (p3, arms[1])]
    pad = clearance + width / 2
    for index, box in enumerate(avoid):
        if len(box) != 4:
            raise ValueError("exclusion boxes must contain left, top, width, height")
        if any(_intersects_box(a, b, box, pad) for a, b in segments):
            raise ValueError(f"arrow intersects exclusion box {index}")
    finish = start_s + duration
    shaft_end = start_s + .85 * duration
    style = {"kind": "shape", "closed": False, "stroke": color, "lineWidth": width}
    shaft = {**style, "id": ident + "-shaft", "points": points,
             "reveal": {"keys": [[start_s, 0], [shaft_end, 1]], "ease": "smooth"}}
    head = {**style, "id": ident + "-head", "points": [arms[0], p3, arms[1]],
            "alpha": {"keys": [[start_s, 0], [shaft_end, 0],
                               [finish, 1]], "ease": "smooth"}}
    return [shaft, head]
