"""Pressed steel: the curved sheets that cars and trucks are made of, with their seams, lips, dents, rust and mud.

A sheet is a surface S(u, v) in space and two lists of places to cut it at. Everything about it comes from that: its normals, its turned-in edges, the
holes for windows, and the rust that lies on it. fights_cars.py puts whole bodies together out of these.
"""
import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import box_uv, unit

LIP, STEP = .016, .004          # how far an edge is turned in; how far apart normals are felt for
MUD, SOOT = "#8d7b5c", "#171513"


def curve(*points):
    """A smooth line through points (at, value) that never swings past them."""
    x, y = np.array(points, float).T
    gap = np.diff(x)
    slope = np.diff(y) / gap
    both = slope[:-1] * slope[1:]
    mid = np.where(both > 0, 2 * both / np.where(both > 0, slope[:-1] + slope[1:], 1), 0)
    way = np.concatenate([slope[:1], mid, slope[-1:]])

    def at(q):
        q = np.asarray(q, float)
        k = np.clip(np.searchsorted(x, q) - 1, 0, len(gap) - 1)
        t = np.clip((q - x[k]) / gap[k], 0, 1)
        return (y[k] * (1 + 2 * t) * (1 - t) ** 2 + way[k] * gap[k] * t * (1 - t) ** 2 + y[k + 1] * t * t * (3 - 2 * t) + way[k + 1] * gap[k] * t * t * (t - 1))
    return at


def bent(*points):
    """A line through points with a fold at each."""
    x, y = np.array(points, float).T
    return lambda q: np.interp(q, x, y)


def steps(a, b, gap, *extra):
    """Places from a to b no further apart than gap, with some that must be among them."""
    must = sorted({round(float(v), 5) for v in (a, b, *extra) if min(a, b) - 1e-6 <= v <= max(a, b) + 1e-6})
    out = [np.linspace(p, q, max(1, int(np.ceil((q - p) / gap - .05))) + 1)[:-1] for p, q in zip(must, must[1:])]
    return np.concatenate([*out, must[-1:]])


def rim_steps(n=5):
    """Shares of a half width from -1 to 1, close together at the edges, for lids that curl over."""
    return np.sin(np.linspace(-1, 1, 2 * n + 1) * np.pi / 2)


# what a sheet looks like -----------------------------------------------------------------------------------------

def coat(tint, low=None, split=0., mud=.5, sill=.35, bleach=.2, chalk=.55, seed=0., soot=0.):
    """Old paint as a function of places: bleached in patches, chalky where the sun lies on it, another colour below split, mud from sill upwards, soot where it burned."""
    top, under, earth, black = light(tint), light(low or tint), light(MUD), light(SOOT)

    def at(p):
        lumps, fine = noise(p, .9, seed + 3), noise(p, .22, seed + 5)
        rgb = np.where(p[:, 2:] < split, under, top) * (1 + bleach * (lumps - .5) * 2)[:, None]
        rgb = _over(rgb, light("#b9b5a8"), chalk * np.clip((p[:, 2] - .8) * 3, 0, 1) * np.clip(lumps * 1.9 - .75 + .5 * (fine - .5), 0, 1))
        rgb = _over(rgb, earth, mud * np.clip(1.25 - (p[:, 2] - sill) / (.16 + .5 * lumps), 0, 1) * (.45 + .8 * fine))
        return _over(rgb, black, soot * np.clip(.35 + 1.2 * lumps, 0, 1))
    return at


def _over(rgb, other, how):
    """Another paint over the first, as thick as how says for each place."""
    how = np.clip(how, 0, .95)[:, None]
    return rgb * (1 - how) + other * how


def eaten(much=.5, spots=(), low=.45, seed=0.):
    """How far rust has got at a place: along the sills first, and round spots (x, y, z, reach). To be handed to sheet as rust=."""
    def at(p):
        lumps = noise(p, .3, seed + 9) * .6 + noise(p, .11, seed + 2) * .4
        foot = np.clip(1 - (p[:, 2] - low) / .28, 0, 1)
        near = np.zeros(len(p))
        for x, y, z, reach in spots:
            near = np.maximum(near, np.clip(1.3 - np.linalg.norm(p - (x, y, z), axis=1) / reach, 0, 1))
        return .3 + much * (.16 + .4 * foot + .55 * near) * (.35 + 1.3 * lumps)
    return at


def rubbed(much=.5, lines=(), seed=0.):
    """How far paint is rubbed down to its primer: along lines (two ends and a reach), where hands, boots and loads go over an edge. For primer=."""
    def at(p):
        lumps, near = noise(p, .25, seed + 4), np.zeros(len(p))
        for a, b, reach in lines:
            a, way = np.array(a, float), np.subtract(b, a)
            t = np.clip((p - a) @ way / (way @ way), 0, 1)
            near = np.maximum(near, np.clip(1.2 - np.linalg.norm(p - a - t[:, None] * way, axis=1) / reach, 0, 1))
        return .36 + much * (.12 + .7 * near) * (.3 + 1.4 * lumps)
    return at


def dented(S, way, knocks):
    """The same surface knocked in: each knock is (x, y, z, reach, depth), and way is where it gives to."""
    way = np.asarray(way, float)

    def at(u, v):
        p = S(u, v)
        for x, y, z, reach, deep in knocks:
            far = ((p - (x, y, z)) ** 2).sum(-1) / reach ** 2
            p = p + way * (deep * np.exp(-far) * (1 - .35 * far))[..., None]
        return p
    return at


# the sheet itself ------------------------------------------------------------------------------------------------

def sheet(m, S, us, vs, out, lo=None, hi=None, holes=(), stuff="steel", tint="white", rust=None, primer=None, lip=LIP, inner=None, vary=0., fade=1.):
    """Draws S over us and vs, seen from out. lo and hi are v's limits as functions of u: wheel arches, bonnet lines. holes: (u0, v0, u1, v1), whose sides
    must be among us and vs. tint may be a coat. inner is the paint of its other side, for cabs one looks into. Gives back its points."""
    u, v = np.meshgrid(us, vs)
    v = np.clip(v, lo(us) if lo else -9e9, hi(us) if hi else 9e9)
    p = S(u, v)
    n, flip = _normals(S, u, v, out)
    t = _faces(p, u, v, holes, flip)
    flat, n = p.reshape(-1, 3), n.reshape(-1, 3)
    paint = tint(flat) if callable(tint) else tint
    slide = m.slide(3)
    uv = _across(flat + slide, n)
    m.put(stuff, flat, t, n, uv, tint=paint, vary=vary, fade=fade)
    edge = rims(flat, t)
    if lip and len(edge):
        a, b = edge.T
        q = np.stack([flat[b], flat[a], flat[a] - n[a] * lip, flat[b] - n[b] * lip], 1)
        m.quads(stuff, q, tint=_each(paint, np.stack([b, a, a, b], 1).ravel()))
    if inner:
        m.put("steel", flat - n * lip, t[:, ::-1], -n, uv, tint=inner)
    for stuff, how, over, off in (("wallpaint", primer, "#9b9d97", .0014), ("rustspots", rust, "#c2ab95", .0024)):
        if how:
            _worn(m, stuff, flat, n, t, how(flat), over, off)
    return p


def _each(paint, which):
    """One paint for every corner, or the same for all."""
    return paint[which] if isinstance(paint, np.ndarray) else paint


def _across(p, n):
    """Where a picture lies on a sheet: thrown on from the side that most of it looks to, so that it isn't torn where the sheet bends."""
    return box_uv(p, np.repeat(n.mean(0)[None], len(p), 0))


def _normals(S, u, v, out):
    """Felt for on either side of each place, and whether the net has to be turned over to look out."""
    n = unit(np.cross(S(u + STEP, v) - S(u - STEP, v), S(u, v + STEP) - S(u, v - STEP)))
    flip = (n.reshape(-1, 3) @ np.asarray(out, float)).sum() < 0
    return (-n if flip else n), flip


def _faces(p, u, v, holes, flip):
    """Two triangles for each cell of the net that is no hole and has any size."""
    rows, cols = u.shape
    a = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)).ravel()
    mid_u, mid_v = ((w[:-1, :-1] + w[1:, 1:] + w[:-1, 1:] + w[1:, :-1]).ravel() / 4 for w in (u, v))
    keep = np.ones(len(a), bool)
    for u0, v0, u1, v1 in holes:
        keep &= ~((mid_u > u0) & (mid_u < u1) & (mid_v > v0) & (mid_v < v1))
    a = a[keep]
    t = np.concatenate([np.stack([a, a + 1, a + cols + 1], -1), np.stack([a, a + cols + 1, a + cols], -1)])
    q = p.reshape(-1, 3)
    t = t[np.linalg.norm(np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), axis=1) > 1e-7]
    return t[:, ::-1] if flip else t


def rims(p, t):
    """The edges that only one triangle has, in the order that triangle runs: the outline of a sheet and of its holes."""
    _, same = np.unique(np.round(p, 5), axis=0, return_inverse=True)
    pairs = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    ends = same.reshape(-1)[pairs]
    pairs, ends = pairs[ends[:, 0] != ends[:, 1]], ends[ends[:, 0] != ends[:, 1]]
    _, first, count = np.unique(np.sort(ends, 1), axis=0, return_index=True, return_counts=True)
    return pairs[np.sort(first[count == 1])]


def _worn(m, stuff, p, n, t, fade, over, off):
    """Rust or bare primer a hair in front of a sheet, wherever there is enough of it to show."""
    t = t[fade[t].max(1) > .52]
    if len(t):
        used, back = np.unique(t, return_inverse=True)
        a = m.rnd(.3, 1.2)
        uv = _across(p + m.slide(3), n) @ np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        m.put(stuff, p[used] + n[used] * off, back.reshape(-1, 3), n[used], uv[used], tint=over, fade=np.clip(fade[used], 0, 1))


# things bent or welded out of flat plate --------------------------------------------------------------------------

def bead(m, points, r=.007):
    """A welding seam: a lumpy line of steel along points, which nobody ground down. 20 triangles for each piece of 5 cm."""
    from shop.solids import tube
    p = np.asarray(points, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, run[-1], max(3, int(run[-1] / .07)))
    line = np.stack([np.interp(at, run, p[:, k]) for k in range(3)], -1)
    tube(m, "iron", line, r * m.dice.uniform(.7, 1.35, len(line)), 4, tint="#4a4038")
