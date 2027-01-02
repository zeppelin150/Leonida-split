"""Flat shapes: outlines, mouldings, holes and cuts. Outlines run counter-clockwise, as lists of (x, y)."""
import math
import warnings

import numpy as np


def ring(*points):
    return np.asarray(points, float)


def oblong(w, h, x=0., y=0.):
    """A rectangle about x, y."""
    return ring((x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2))


def rounded(w, h, r, steps=3, x=0., y=0.):
    """A rectangle with round corners."""
    r = min(r, w / 2 - 1e-6, h / 2 - 1e-6)
    out = []
    for cx, cy, first in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90), (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        out += [(x + cx + r * math.cos(math.radians(first + 90 * k / steps)), y + cy + r * math.sin(math.radians(first + 90 * k / steps))) for k in range(steps + 1)]
    return np.array(out)


def circle(r, steps=16, x=0., y=0., first=0.):
    a = np.radians(first) + np.arange(steps) * 2 * np.pi / steps
    return np.stack([x + r * np.cos(a), y + r * np.sin(a)], -1)


def arc(r, a, b, steps=8, x=0., y=0.):
    """Points on part of a circle, from a to b degrees."""
    s = np.radians(np.linspace(a, b, steps + 1))
    return np.stack([x + r * np.cos(s), y + r * np.sin(s)], -1)


def arch(w, spring, crown, steps=12):
    """A doorway outline standing on 0: straight to spring, then a round or flat arch up to crown."""
    a = np.linspace(0, np.pi, steps + 1)
    top = np.stack([w / 2 * np.cos(a), spring + (crown - spring) * np.sin(a)], -1)
    return np.concatenate([[(-w / 2, 0), (w / 2, 0)], top])


def area(outline):
    x, y = np.asarray(outline, float).T
    return float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum() / 2)


def wound(outline):
    """The same outline, counter-clockwise."""
    loop = np.asarray(outline, float)
    return loop if area(loop) > 0 else loop[::-1]


def grow(outline, by):
    """The outline moved outwards by so many metres (inwards when negative), corners mitred."""
    p = np.asarray(outline, float)
    before, after = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    before /= np.maximum(np.linalg.norm(before, axis=1, keepdims=True), 1e-12)
    after /= np.maximum(np.linalg.norm(after, axis=1, keepdims=True), 1e-12)
    out = np.stack([before[:, 1] + after[:, 1], -before[:, 0] - after[:, 0]], -1)
    reach = np.maximum(1 + (before * after).sum(1, keepdims=True), .3)
    return p + out * by / reach


def cut_line(polygon, a, b, c):
    """What is left of a convex polygon where a * x + b * y <= c."""
    p = np.asarray(polygon, float)
    if not len(p):
        return p
    d = p[:, 0] * a + p[:, 1] * b - c
    out = []
    for k in range(len(p)):
        j = (k + 1) % len(p)
        if d[k] <= 1e-9:
            out.append(p[k])
        if (d[k] < -1e-9 and d[j] > 1e-9) or (d[k] > 1e-9 and d[j] < -1e-9):
            out.append(p[k] + (p[j] - p[k]) * d[k] / (d[k] - d[j]))
    return np.array(out) if len(out) > 2 else np.zeros((0, 2))


def clip(polygon, convex):
    """What two shapes share. Both convex, both counter-clockwise."""
    p, (x, y), (u, v) = np.asarray(polygon, float), np.asarray(convex, float).T, np.asarray(np.roll(convex, -1, 0), float).T
    if len(p) > 2 and (p[:, :1] * (v - y) + p[:, 1:] * (x - u) - ((v - y) * x + (x - u) * y) <= 1e-9).all():
        return p.copy()          # all of it inside, as most tiles of a wall are
    for (x0, y0), (x1, y1) in zip(convex, np.roll(convex, -1, 0)):
        polygon = cut_line(polygon, y1 - y0, x0 - x1, (y1 - y0) * x0 + (x0 - x1) * y0)
    return polygon


def bulging(outline):
    """Says so if an outline that has to be convex and counter-clockwise isn't: cutting it into squares would lose part of it."""
    q = np.asarray(outline, float)
    way = np.roll(q, -1, 0) - q
    way = way[np.linalg.norm(way, axis=1) > 1e-6]
    after = np.roll(way, -1, 0)
    turn, on = way[:, 0] * after[:, 1] - way[:, 1] * after[:, 0], (way * after).sum(1)
    if (turn < -1e-6).any() or ((np.abs(turn) <= 1e-6) & (on < 0)).any():
        print(f"    ! a wall of {len(q)} corners from {q.min(0).round(2)} to {q.max(0).round(2)} bends inwards, runs clockwise or doubles back; part of it will be missing")


def span(convex, y):
    """Where a level line enters and leaves a convex outline: (left, right) or None."""
    p, q = np.asarray(convex, float), np.roll(convex, -1, 0)
    hit = [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) for a, b in zip(p, q) if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]]
    return (min(hit), max(hit)) if hit else None


def around(spots):
    """The tightest outline round a lot of points that is nowhere hollow, counter-clockwise: a belt over its pulleys."""
    spots = np.unique(spots, axis=0)
    left = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def half(some):
        out = []
        for p in some:
            while len(out) > 1 and left(out[-2], out[-1], p) <= 1e-9:
                out.pop()
            out.append(p)
        return out[:-1]
    return np.array(half(spots) + half(spots[::-1]))


def creased(outline, closed=True, limit=40.):
    """An outline ready for sweeping: points, their normals, distance run, and the gaps not to fill.

    Corners sharper than limit degrees keep a hard edge; the rest are smooth.
    """
    p = np.asarray(outline, float)
    q = np.concatenate([p, p[:1]]) if closed else p
    way = np.diff(q, axis=0)
    long = np.maximum(np.linalg.norm(way, axis=1), 1e-12)
    out = np.stack([way[:, 1], -way[:, 0]], -1) / long[:, None]
    run = np.concatenate([[0], np.cumsum(long)])
    pts, nrm, dist, gaps = [], [], [], set()
    for k in range(len(q)):
        a, b = _sides(out, k, closed)
        if a @ b >= math.cos(math.radians(limit)):
            pts.append(q[k]), nrm.append((a + b) / np.linalg.norm(a + b)), dist.append(run[k])
            continue
        if k:
            pts.append(q[k]), nrm.append(a), dist.append(run[k])
        if k < len(out):
            if k:
                gaps.add(len(pts) - 1)
            pts.append(q[k]), nrm.append(b), dist.append(run[k])
    return np.array(pts), np.array(nrm), np.array(dist), gaps


def _sides(out, k, closed):
    """Which way the outline faces just before its k-th point and just after it."""
    if closed:
        return out[k - 1], out[k % len(out)]
    return out[max(k - 1, 0)], out[min(k, len(out) - 1)]


def fill(outline, holes=()):
    """Triangles over a flat shape with holes: points and index triples, counter-clockwise."""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    loops = [np.asarray(outline, float)] + [np.asarray(h, float) for h in holes]
    pts = np.concatenate(loops)
    t = np.array(tessellate_polygon([[Vector((x, y, 0)) for x, y in loop] for loop in loops]), np.int64).reshape(-1, 3)
    a, b, c = (pts[t[:, k]] for k in range(3))
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t[size < 0] = t[size < 0][:, ::-1]
    want = abs(area(loops[0])) - sum(abs(area(h)) for h in loops[1:])
    if abs(np.abs(size).sum() / 2 - want) > .01 * abs(want):
        warnings.warn(f"a flat shape about {np.ptp(loops[0], 0).round(3).tolist()} m crosses itself, or a hole leaves it", stacklevel=3)
    return pts, t


def cells(xs, ys):
    """The rectangles between two lists of lines: k x 4 (x0, y0, x1, y1)."""
    xs, ys = np.unique(np.round(xs, 6)), np.unique(np.round(ys, 6))
    return np.array([(a, c, b, d) for c, d in zip(ys, ys[1:]) for a, b in zip(xs, xs[1:])])


def lines(a, b, gap, extra=()):
    """Cut positions from a to b no further apart than gap, with some that must be there."""
    a, b = float(a), float(b)
    stops, out = sorted({round(float(e) * 1e6) / 1e6 for e in (a, b, *(e for e in extra if a < e < b))}), []
    for p, q in zip(stops, stops[1:]):
        parts = max(1, math.ceil((q - p) / gap - 1e-6))
        step = (q - p) / parts
        out += [k * step + p for k in range(parts)]
    return np.array([*out, b])


def upright(flat, x):
    """Where a line up the slope enters and leaves a roof's plane, whose corners are given in its own frame."""
    return span(flat[:, ::-1], min(max(x, flat[:, 0].min() + 1e-4), flat[:, 0].max() - 1e-4)) or (0, 0)
