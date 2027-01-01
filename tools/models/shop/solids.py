"""Solid shapes: timbers, blocks, mouldings, turned pieces, pipes, sawn plates and wall panels.

Every one takes the model first and the stuff second, and ends with the look: tint, vary, fade.
"""
import functools
import itertools

import numpy as np

from . import stuffs
from .mesh import box_uv, cross, net_cells, unit
from .outline import bulging, cells, circle, clip, creased, fill, lines, wound

UP = np.array([0., 0, 1])


def frame(a, b, up=None):
    """Which way a stick runs, its side and its top, so that side x top = way."""
    way = unit(np.subtract(b, a))
    up = np.asarray(UP if up is None else up, float)
    if abs(way @ unit(up)) > .98:
        up = np.array([0., 1, 0]) if abs(way[1]) < .9 else np.array([1., 0, 0])
    side = unit(cross(up, way))
    return way, side, cross(way, side)


def section(w, t, bevel=0., hide=""):
    """A stick's cross section: points, normals, distance round, gaps. hide: any of l r t b (left, right, top, bottom), and s for sharp lower edges."""
    a, b, c = w / 2, t / 2, min(bevel, w * .3, t * .3)
    d = 0. if "s" in hide else c
    p = np.array([(a, d - b), (a, b - c), (a - c, b), (c - a, b), (-a, b - c), (-a, d - b), (d - a, -b), (a - d, -b), (a, d - b)])
    n = np.array([(1, 0)] * 2 + [(0, 1)] * 2 + [(-1, 0)] * 2 + [(0, -1)] * 2 + [(1, 0)], float)
    gaps = {k for k, face in ((0, "r"), (2, "t"), (4, "l"), (6, "b")) if face in hide}
    gaps |= ({1, 3} if not c else set()) | ({5, 7} if not d else set())
    return p, n, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]), gaps


def extrude(m, stuff, shape, a, b, up=None, cut=1.2, end="flat", taper=1., bevel=.004, **look):
    """A cross section drawn out from a to b. shape comes from section() or creased(). end: flat, bevel, or none."""
    p, n, v, gaps = shape
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, side, top = frame(a, b, up)
    long = float(np.linalg.norm(b - a))
    along = lines(0, long, cut)
    if cut < .08 and len(along) > 30:
        print(f"    ! a stick of {long:.1f} m is cut into {len(along) - 1} pieces of {cut} m: after seg comes cut, not a second radius (that is taper=)")
    wide = 1 + (taper - 1) * along / max(long, 1e-9)
    slide = m.slide()
    if end == "bevel":
        along = np.concatenate([[0, bevel], along[1:-1], [long - bevel, long]])
        reach = np.abs(p).max(0)
        wide = np.concatenate([[1], wide, [taper]])
    pts = p[None] * wide[:, None, None]
    nrm = np.repeat((n[:, :1] * side + n[:, 1:] * top)[None], len(along), 0)
    if end == "bevel":
        for k, tip in ((0, -way), (-1, way)):
            pts[k] = p * np.maximum(1 - bevel / reach, .2) * wide[k]
            nrm[k] = tip
    out = a + along[:, None, None] * way + pts[..., :1] * side + pts[..., 1:] * top
    uv = np.stack(np.broadcast_arrays(along[:, None] + slide[0], v[None] + slide[1]), -1)
    m.grid(stuff, out, nrm, uv, drop=gaps, **look)
    if end != "none":
        _caps(m, stuff, p, pts, out, side, top, way, look)


def _caps(m, stuff, p, pts, out, side, top, way, look):
    keep, t = _closed(p.tobytes(), len(p))
    for k, tip in ((0, -way), (-1, way)):
        m.put(stuff, out[k][keep], t if k else t[:, ::-1], np.repeat(tip[None], len(keep), 0), pts[k][keep] + 3.1, **look)


@functools.lru_cache(4096)
def _closed(data, count):
    """The corners of a cross section that count, and the triangles that close it. Many sticks of a house share one."""
    p = np.frombuffer(data).reshape(count, 2)
    keep = [k for k in range(count - 1) if k == 0 or np.linalg.norm(p[k] - p[k - 1]) > 1e-7]
    return keep, fill(p[keep])[1]


def beam(m, stuff, a, b, w, t, up=None, bevel=.004, cut=1.2, end="flat", taper=1., hide="", **look):
    """A squared timber from a to b with softened edges. w is its width across, t its depth along up."""
    look.setdefault("vary", .05)
    extrude(m, stuff, section(w, t, bevel, hide), a, b, up, cut, end, taper, bevel or .004, **look)


def post(m, stuff, x, y, z0, z1, w, t=None, bevel=.008, end="flat", **look):
    """An upright timber: w along x, t along y."""
    beam(m, stuff, (x, y, z0), (x, y, z1), w, t or w, up=(0, 1, 0), bevel=bevel, end=end, **look)


def rod(m, stuff, a, b, r, seg=8, cut=5., end="flat", taper=1., **look):
    """A round bar."""
    extrude(m, stuff, creased(circle(r, seg), limit=100), a, b, None, cut, end, taper, min(r * .3, .01), **look)


def sweep(m, stuff, outline, path, up=UP, closed=False, smooth=False, limit=40., ring_closed=True, cut=1.2, caps=True, **look):
    """A moulding run along a path, with mitred corners. outline is (out to the right of the way, up).

    Walk counter-clockwise round something and the right hand points away from it. The ends of an open outline stay open, unless caps="all".
    """
    p, n, v, gaps = creased(np.asarray(outline, float) * (1, 1), ring_closed, limit)
    run, slide, legs = 0., m.slide(), list(_legs(distinct(path, closed), closed))
    lids = not closed and (caps == "all" or caps and ring_closed)
    for k, ((a, b, way, before, after), (start, stop)) in enumerate(zip(legs, _joined(p, legs, up, closed))):
        right = unit(cross(way, up))
        top = cross(right, way)
        long = float(np.linalg.norm(b - a))
        share = lines(0, 1, max(cut / max(long, 1e-6), 1e-3))[:, None, None]
        out = start * (1 - share) + stop * share
        uv = np.stack(np.broadcast_arrays(run + share[..., 0] * long + slide[0], v[None] + slide[1]), -1)
        rows = np.repeat((n[:, :1] * right + n[:, 1:] * top)[None], len(share), 0)
        if smooth:
            rows = _blend(rows, share, right, top, n, before, way, after, up)
        # the outline is counter-clockwise looking along the way, so the net is turned over
        m.grid(stuff, out[:, ::-1], rows[:, ::-1], uv[:, ::-1], drop={len(p) - 2 - g for g in gaps}, **look)
        run += long
        if lids:
            _lids(m, stuff, p, out, way, (k == 0, k == len(legs) - 1), look)


def distinct(path, closed=False):
    """A path without the points that only repeat the one before, from which there is no telling where it goes."""
    q = np.asarray(path, float)
    q = q[np.concatenate([[True], np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6])]
    return q[:-1] if closed and np.linalg.norm(q[0] - q[-1]) < 1e-6 else q


def _legs(q, closed):
    """Each leg of a path: its two ends, its way, and the ways of the legs before and after it."""
    ends = np.roll(q, -1, 0) if closed else q[1:]
    ways = unit(ends - q[:len(ends)])
    for k, way in enumerate(ways):
        before, after = (k - 1, (k + 1) % len(ways)) if closed else (max(k - 1, 0), min(k + 1, len(ways) - 1))
        yield q[k], ends[k], way, ways[before], ways[after]


def _joined(p, legs, up, closed):
    """Where each leg's outline begins and ends. Where a path turns and sinks at once the mitres of two neighbours miss each other by a few
    millimetres, so they meet half way."""
    ends = []
    for a, b, way, before, after in legs:
        right = unit(cross(way, up))
        off = p[:, :1] * right + p[:, 1:] * cross(right, way)
        ends.append([_mitre(a + off, off, way, before), _mitre(b + off, off, way, after)])
    for one, two in zip(ends, ends[1:] + ends[:1] * closed):
        if np.abs(one[1] - two[0]).max() > 1e-5:
            one[1] = two[0] = (one[1] + two[0]) / 2
    return ends


def _mitre(at, off, way, other):
    """An outline's corners slid along the way until they lie in the plane half way between two legs."""
    if other @ way >= .99999:
        return at
    half = unit(way + other)
    return at - way * ((off @ half)[:, None] / (way @ half))


def _lids(m, stuff, p, out, way, which, look):
    """The flat ends of an open moulding."""
    for wanted, end, tip in zip(which, (0, -1), (-way, way)):
        if wanted:
            _lid(m, stuff, p, out[end], tip, look)


def _blend(rows, share, right, top, n, before, way, after, up):
    """Normals that turn with the path, so a bend looks round. A corner sharper than that of a hexagon stays a corner."""
    before, after = (w if w @ way > .45 else way for w in (before, after))
    out = []
    for s in share[:, 0, 0]:
        way2 = unit((before + way) * (1 - s) + (way + after) * s)
        r = unit(cross(way2, up))
        out.append(n[:, :1] * r + n[:, 1:] * cross(r, way2))
    return np.array(out)


def _lid(m, stuff, p, out, tip, look):
    keep = [k for k in range(len(p)) if k == 0 or np.linalg.norm(p[k] - p[k - 1]) > 1e-7]
    keep = keep[:-1] if np.linalg.norm(p[keep[-1]] - p[0]) < 1e-7 else keep
    flat, t = fill(p[keep])
    a, b, c = (out[keep][t[0, k]] for k in range(3))
    if cross(b - a, c - a) @ tip < 0:
        t = t[:, ::-1]
    m.put(stuff, out[keep], t, np.repeat(tip[None], len(keep), 0), p[keep] + 3.1, **look)


def lathe(m, stuff, profile, x=0., y=0., z=0., seg=16, limit=35., first=0., sweep=360., upright=False, **look):
    """A turned piece: profile is (radius, height) from the bottom up. upright runs the picture's grain up it, as in turned wood and staves."""
    p, n, v, gaps = creased(profile, closed=False, limit=limit)
    a = np.radians(first + np.linspace(0, sweep, seg + 1))
    c, s = np.cos(a), np.sin(a)
    out = np.stack([x + p[:, :1] * c, y + p[:, :1] * s, np.repeat(z + p[:, 1:], seg + 1, 1)], -1)
    nrm = np.stack([n[:, :1] * c, n[:, :1] * s, np.repeat(n[:, 1:], seg + 1, 1)], -1)
    wide = float(np.abs(p[:, 0]).max())
    slide = m.slide()
    uv = np.stack(np.broadcast_arrays(a[None] * wide + slide[0], v[:, None] + slide[1]), -1)
    uv = uv[..., ::-1] if upright else uv
    keep = [k for k in range(len(p) - 1) if k not in gaps]
    i, j = np.meshgrid(keep, np.arange(seg), indexing="ij")
    q = (i * (seg + 1) + j).ravel()
    t = np.concatenate([np.stack([q, q + 1, q + seg + 2], -1), np.stack([q, q + seg + 2, q + seg + 1], -1)])
    m.put(stuff, out, _solid(out.reshape(-1, 3), t), nrm, uv, **look)


def _solid(p, t):
    """Triangles that have some size."""
    size = np.linalg.norm(cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1)
    return t[size > 1e-10]


def _ways(q):
    """Which way a line runs at each of its points. In a corner sharper than a right one that is halfway between its two pieces, or a tube with a long and a short
    piece there would turn inside out."""
    way, step = unit(np.gradient(q, axis=0)), unit(np.diff(q, axis=0))
    sharp = np.flatnonzero((step[1:] * step[:-1]).sum(1) < 0) + 1
    way[sharp] = unit(step[sharp - 1] + step[sharp])
    return way


def tube(m, stuff, points, r, seg=8, end="flat", **look):
    """A pipe or cable through points, bending smoothly. r may be one radius or one for each point."""
    q = distinct(points) if np.ndim(r) == 0 else np.asarray(points, float)
    way = _ways(q)
    side = [frame((0, 0, 0), way[0])[1]]
    for w in way[1:]:
        side.append(unit(side[-1] - w * (side[-1] @ w)))
    side = np.array(side)
    top = cross(way, side)
    a = np.linspace(0, 2 * np.pi, seg + 1)
    n = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * top[:, None]
    r = np.broadcast_to(np.asarray(r, float), len(q))[:, None, None]
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]) + m.rnd(0, 5)
    uv = np.stack(np.broadcast_arrays(run[:, None], a[None] * float(r.max())), -1)
    m.grid(stuff, q[:, None] + n * r, n, uv, **look)
    if end != "none":
        for k, tip in ((0, -way[0]), (-1, way[-1])):
            ring = (q[k] + n[k] * r[k])[:-1]
            t = np.array([(0, j, j + 1) for j in range(1, seg - 1)])
            m.put(stuff, ring, t if k else t[:, ::-1], np.repeat(tip[None], seg, 0), n[k][:-1, :2] * r[k], **look)


def box(m, stuff, lo, hi, bevel=.006, cut=1.5, hide="", **look):
    """A block from corner to corner with softened edges. hide: any of l r f k t b (left, right, front +y, back -y, top, bottom). In the frame of a
    wall, where outside is -y, the side one sees is k. The grain of timber runs along the longer way of each side."""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float)
    c = min(bevel, float((hi - lo).min()) * .3)
    slide = m.slide(3)
    look.setdefault("vary", .03)
    tone = m._paint(1, look.pop("tint", None), look.pop("vary"), 1)[0, :3]
    grain = hi - lo if str(stuffs.look(stuff)["pic"]).startswith(stuffs.GRAIN) else None
    parts = [_face(lo, hi, c, FACES[h], cut, slide, grain) for h in "lrkfbt" if h not in hide] + (_edges(lo, hi, c, slide, hide) if c else [])
    if not parts:
        return
    p, n, uv, t = zip(*parts)
    first = np.cumsum([0, *map(len, p)])
    p = np.concatenate(p)
    m.put(stuff, p, np.concatenate([a + b for a, b in zip(t, first)]), np.concatenate(n), np.concatenate(uv), **look, tint=np.repeat(tone[None], len(p), 0))


FACES = {"l": (0, -1), "r": (0, 1), "k": (1, -1), "f": (1, 1), "b": (2, -1), "t": (2, 1)}


def _face(lo, hi, c, which, cut, slide, grain=None):
    """One side of a block, as corners, normals, places in the picture and triangles. grain: the block's three sizes, if its picture has to run along the longer."""
    axis, sign = which
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    s, t = (lines(lo[k] + c, hi[k] - c, cut) for k in (i, j))
    p = np.zeros((len(t), len(s), 3))
    p[..., axis] = hi[axis] if sign > 0 else lo[axis]
    p[..., i], p[..., j] = s[None], t[:, None]
    n = np.zeros((p.shape[0] * p.shape[1], 3))
    n[:, axis] = sign
    flat = (p[:, ::-1] if sign < 0 else p).reshape(-1, 3)
    uv = box_uv(flat + slide, n)
    if grain is not None and grain[1 if axis == 2 else 2] > grain[1 if axis == 0 else 0] * 1.001:
        uv = np.stack([uv[:, 1], -uv[:, 0]], -1)
    return flat, n, uv, net_cells(p)


def _edges(lo, hi, c, slide, hide):
    """The twelve softened edges and eight corners of a block."""
    at, ways, sides, tips, looks = _moulds()
    gone = [FACES[h] for h in hide]
    keep = [k for k, (one, two) in enumerate(sides) if not (one in gone and two in gone)]
    stops = np.stack([lo, lo + c, hi - c, hi], 1)
    q, w = stops[np.arange(3), at[keep]].reshape(-1, 3), ways[keep]
    first = np.arange(len(keep))[:, None] * 4
    t = np.concatenate([first + (0, 1, 2), first + (0, 2, 3)])
    ends = stops[np.arange(3), tips].reshape(-1, 3)
    return [(q, w.reshape(-1, 3), box_uv(q + slide, np.repeat(w[:, 0], 4, 0)), t),          # each edge as the face beside it
            (ends, looks.reshape(-1, 3), ends[:, :2], np.arange(24).reshape(-1, 3))]


@functools.cache
def _moulds():
    """Edges and corners of any block: for every point which of a side's four stops it lies at (the corner, a hair in, a hair before the other end, that
    end), and which way the block faces there. And for every edge the two faces that meet in it."""
    lo, hi, signs = np.zeros(3), np.full(3, 3.), (-1, 1)          # a block whose stops are 0, 1, 2 and 3
    runs = [(axis, *other, a, b) for axis, other in enumerate(((1, 2), (2, 0), (0, 1))) for a, b in itertools.product(signs, signs)]
    edges, tips = [_edge(*run, lo, hi, 1.) for run in runs], [_corner(np.array(s), lo, hi, 1.) for s in itertools.product(signs, repeat=3)]
    (q, w), (ends, looks) = (map(np.array, zip(*both)) for both in (edges, tips))
    return q.astype(int), w, [((i, a), (j, b)) for _, i, j, a, b in runs], ends.astype(int), looks


def _edge(axis, i, j, si, sj, lo, hi, c):
    """One softened edge along an axis: its four points, and which way the block faces at each."""
    q, w = np.zeros((4, 3)), np.zeros((4, 3))
    q[:, axis] = lo[axis] + c, hi[axis] - c, hi[axis] - c, lo[axis] + c
    q[:2, i], q[2:, i] = (hi[i], hi[i] - c) if si > 0 else (lo[i], lo[i] + c)
    q[:2, j], q[2:, j] = (hi[j] - c, hi[j]) if sj > 0 else (lo[j] + c, lo[j])
    w[:2, i], w[2:, j] = si, sj
    out = np.zeros(3)
    out[i], out[j] = si, sj
    return (q[::-1], w[::-1]) if cross(q[2] - q[0], q[3] - q[1]) @ out < 0 else (q, w)


def _corner(s, lo, hi, c):
    """The small triangle at one corner. s says which: -1 or 1 along each axis."""
    far = np.where(s > 0, hi, lo)
    near = far - s * c
    t, w = np.array([np.where(np.arange(3) == k, far, near) for k in range(3)]), np.diag(s.astype(float))
    return (t[::-1], w[::-1]) if cross(t[1] - t[0], t[2] - t[0]) @ s < 0 else (t, w)


def plate(m, stuff, outline, thick, holes=(), y=0., limit=40., edge=None, back=True, **look):
    """A flat piece sawn to an outline in x and z. Its face looks out (-y) from y; it is thick metres deep."""
    pts, t = fill(outline, holes)
    slide = m.slide()
    face = np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1)
    m.put(stuff, face, t, np.repeat([[0., -1, 0]], len(pts), 0), pts + slide, **look)
    if back:
        m.put(stuff, face + (0, thick, 0), t[:, ::-1], np.repeat([[0., 1, 0]], len(pts), 0), pts + slide, **look)
    for loop in [wound(outline)] + [wound(h)[::-1] for h in holes]:          # or its edge would look inwards
        p, n, v, gaps = creased(loop, limit=limit)
        q = np.stack([np.stack([p[:, 0], np.full(len(p), d), p[:, 1]], -1) for d in (y + thick, y)])
        w = np.repeat(np.stack([n[:, 0], np.zeros(len(n)), n[:, 1]], -1)[None], 2, 0)
        uv = np.stack(np.broadcast_arrays(v[None], np.array([[thick], [0]])), -1) + slide
        m.grid(edge or stuff, q, w, uv, drop=gaps, **look)


def panel(m, stuff, outline, holes=(), y=0., cut=.7, flip=False, upright=False, **look):
    """A wall's face in x and z looking out (-y), cut round square holes (x0, z0, x1, z1), with corners often enough for dirt.

    outline must be convex. flip makes it look in. upright runs the picture's grain up instead of across.
    """
    whole, part = [], []
    bulging(outline)
    for c, q in _tiles(np.asarray(outline, float), holes, cut):
        (whole if len(q) == 4 and abs(np.ptp(q[:, 0]) - (c[2] - c[0])) < 1e-6 and _square(q) else part).append(q)
    flat = np.array(_fans(part) + [q[list(k)] for q in whole for k in ((0, 1, 2), (0, 2, 3))]).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    t, out = back.reshape(-1, 3), np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1)
    uv = (pts[:, ::-1] if upright else pts) + m.slide()
    _level(m, stuff, out, t, (0., -1., 0), flip, uv, look)


def _tiles(shape, holes, cut):
    """A convex shape cut into squares no wider than cut, holes left out: each square, and what of it lies inside the shape."""
    (x0, y0), (x1, y1) = shape.min(0), shape.max(0)
    xs = lines(x0, x1, cut, list(shape[:, 0]) + [v for h in holes for v in (h[0], h[2])])
    ys = lines(y0, y1, cut, list(shape[:, 1]) + [v for h in holes for v in (h[1], h[3])])
    for c in cells(xs, ys):
        if not _inside(c, holes):
            yield c, clip(np.array([(c[0], c[1]), (c[2], c[1]), (c[2], c[3]), (c[0], c[3])]), shape)


def _fans(parts):
    return [q[[0, k, k + 1]] for q in parts if len(q) > 2 for k in range(1, len(q) - 1)]


def _level(m, stuff, p, t, way, flip, uv, look):
    """Flat triangles that look one way, or the other if flip."""
    m.put(stuff, p, _solid(p, t[:, ::-1] if flip else t), np.repeat([np.multiply(way, -1. if flip else 1.)], len(p), 0), uv, **look)


def _square(q):
    return all(abs(a - b) < 1e-6 for a, b in ((q[0, 1], q[1, 1]), (q[2, 1], q[3, 1]), (q[0, 0], q[3, 0]), (q[1, 0], q[2, 0])))


def _inside(cell, holes):
    x, z = (cell[0] + cell[2]) / 2, (cell[1] + cell[3]) / 2
    return any(h[0] < x < h[2] and h[1] < z < h[3] for h in holes)


def floor(m, stuff, outline, z=0., holes=(), cut=1.5, flip=False, **look):
    """A level surface over a convex outline in x and y, facing up. holes are (x0, y0, x1, y1)."""
    flat = np.array(_fans([q for _, q in _tiles(wound(outline), holes, cut)])).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    out = np.stack([pts[:, 0], pts[:, 1], np.full(len(pts), z)], -1)
    _level(m, stuff, out, back.reshape(-1, 3), (0., 0, 1.), flip, pts + m.slide(), look)
