"""Pools, and what belongs to them. pool() is sunk in the ground, for models whose ground is left open under them (--dug). Ground in the game is cut nowhere else, and a
sunk pool would lie under the lawn: there raised_pool() stands on it, its water a hand under an edge that is high enough to sit on, or level with a terrace.

Outlines run counter-clockwise; shop.outline has rounded, circle and oblong, and stadium is in here.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import arc, rounded
from shop.solids import box, lathe, rod, tube

from .fittings import bend, bolts, loop, spaced
from .lamps import glow

BED = .045  # a raised pool's floor lies this far over the ground, which runs on under it


def stadium(long=8., wide=3.6, x=0., y=0., steps=8):
    """The outline of a pool with round ends."""
    r, half = wide / 2, (long - wide) / 2
    return np.concatenate([arc(r, -90, 90, steps, x + half, y), arc(r, 90, 270, steps, x - half, y)])


def _mesh(outer, hole=None, gap=1.1, more=()):
    """Corners and triangles of a flat shape of any outline, with points spread over it and perhaps a hole in it; more are points it must have."""
    from mathutils.geometry import delaunay_2d_cdt
    outer, hole = np.asarray(outer, float), np.zeros((0, 2)) if hole is None else np.asarray(hole, float)
    (x0, y0), (x1, y1) = outer.min(0), outer.max(0)
    grid = np.stack(np.meshgrid(np.arange(x0 + gap / 2, x1, gap), np.arange(y0 + gap / 2, y1, gap)), -1).reshape(-1, 2)
    rings = [list(range(len(outer)))] + ([list(range(len(outer), len(outer) + len(hole)))] if len(hole) else [])
    p, _, t, _, _, source = delaunay_2d_cdt([tuple(q) for q in np.concatenate([outer, hole, grid, np.reshape(more, (-1, 2))])], [], rings, 0, 1e-5)
    return np.array(p), np.array([f for f, of in zip(t, source) if 0 in of and 1 not in of])


def surround(m, edge, x0=-7., y0=-5., x1=7., y1=5., z=0., stuff="paving", tint=None, gap=1.2):
    """A level floor from x0, y0 to x1, y1 with a pool in it: edge is what pool() gave back. 200 triangles."""
    p, t = _mesh([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], edge, gap)
    m.put(stuff, np.column_stack([p, np.full(len(p), z)]), t, np.repeat([(0, 0, 1.)], len(p), 0), p, tint=tint)


def _coping(m, p, out, rim, stuff, tint, plain):
    """Stones round a pool's edge, rounded over the water, each in its own shade with a joint between it and the next. plain runs them together."""
    nose = np.array([np.column_stack([p + out * far, np.full(len(p), z)]) for far, z in ((-.03, -.06), (-.05, -.045), (-.05, -.01), (-.035, .01), (rim, .016), (rim, -.06))])
    nxt = np.roll(nose, -1, 1)
    cut = (0 if plain else .006) / np.maximum(np.linalg.norm(nxt - nose, axis=-1), .1)[..., None]
    a, b = nose + (nxt - nose) * cut, nxt + (nose - nxt) * cut
    q = np.stack([a[:-1], a[1:], b[1:], b[:-1]], 2)                 # by side, by stone, by corner
    tone = light(tint) * m.dice.normal(1, 0 if plain else .07, (len(p), 1))
    m.quads(stuff, q.reshape(-1, 4, 3), tint=np.broadcast_to(tone[:, None], q.shape).reshape(-1, 3))
    if not plain:                                                   # mortar in the joints: on top, down the front, and outside, where a raised edge shows it
        joints = np.array([np.stack([nose[i], nose[j], nxt[j], nxt[i]], 1) for i, j in ((3, 4), (1, 3), (4, 5))])
        joints[2] -= np.append(out * .003, out[:, :1] * 0, 1)[:, None]
        m.quads("concrete", joints.reshape(-1, 4, 3) - (0, 0, .003), tint="#8f8678")


def _edge(outline, plain):
    """A pool's outline in even steps, and the way out of it at each corner."""
    p = np.asarray(rounded(8, 4, .5, 4) if outline is None else outline, float)
    p = np.array(spaced([*p, p[0]], 1.2 if plain else .42))[:-1]
    way = unit(np.roll(p, -1, 0) - p)
    right = np.stack([way[:, 1], -way[:, 0]], -1)
    return p, (right + np.roll(right, 1, 0)) / (1 + (right * np.roll(right, 1, 0)).sum(1))[:, None]


def _sides(m, p, foot, band, inside, line=-.36, paint=None):
    """What goes down from a pool's edge: a band of small tiles to the height of line, and under it what it is tiled with, in one paint or one for each corner."""
    brim, line, foot = (np.column_stack([p, np.broadcast_to(z, len(p))]) for z in (-.05, line, foot))
    if paint is not None:
        paint = np.stack([np.roll(paint, -1, 0), paint, paint, np.roll(paint, -1, 0)], 1).reshape(-1, 3)
    for stuff, a, b, tint in (("tiles", brim, line, band), (inside, line, foot, paint)):
        m.quads(stuff, np.stack([np.roll(b, -1, 0), b, a, np.roll(a, -1, 0)], 1), tint=tint)


def _stairs(m, p, out, spot, inside):
    """Three round steps down into a sunk pool, at the corner of its edge nearest to spot."""
    k = int(np.argmin(np.linalg.norm(p - spot, axis=1)))
    lathe(m, inside, [(1.25, -1.3), (1.25, -.8), (.85, -.8), (.85, -.55), (.45, -.55), (.45, -.3), (0, -.3)], *p[k], 0, 16, limit=30,
          first=math.degrees(math.atan2(*-out[k][::-1])) - 100, sweep=200)


def _wading(m, p, out, spot, foot, water, inside, tint):
    """Two round steps into a raised pool, cut off where its edge bends away from them. 100 triangles."""
    k = int(np.argmin(np.linalg.norm(p - spot, axis=1)))
    mid, a = p[k] - out[k] * .01, math.atan2(*-out[k][::-1]) + np.radians(np.linspace(-95, 95, 17))
    way, side, rim = np.stack([np.cos(a), np.sin(a)], -1), np.roll(p, -1, 0) - p, p - mid
    cross = way[:, None, 0] * side[None, :, 1] - way[:, None, 1] * side[None, :, 0] + 1e-9
    far, along = (rim[:, 0] * side[:, 1] - rim[:, 1] * side[:, 0]) / cross, (rim[:, 0] * way[:, None, 1] - rim[:, 1] * way[:, None, 0]) / cross
    free = np.where((far > 0) & (along > -.001) & (along < 1.001), far, 9.).min(1)           # how far it is to the edge that way
    for r, low, top in ((1.2, foot, water - .13), (.72, water - .13, water - .06)):
        ring = mid + way * np.minimum(r, free)[:, None]
        a, b = (np.column_stack([ring, np.full(17, z)]) for z in (low, top))
        m.quads(inside, np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), tint=tint)
        m.put(inside, [(*mid, top), *b], [(0, j, j + 1) for j in range(1, 17)], uv=[mid, *ring], tint=tint)


def pool(m, outline=None, depth=1.7, shallow=1.1, level=.14, rim=.34, coping="stone", tint="cream", band="royal", inside="pooltiles", wet="aqua", steps=None, plain=False):
    """A pool sunk in the ground at z = 0 for any outline, counter-clockwise: coping stones, a band of tiles at the waterline, tiled sides, a sloping floor and water.
    Only for ground that is left open under it (--dug); elsewhere take raised_pool().

    shallow is its depth at the left end, level how far down the water is. steps=(x, y) puts round steps at that spot of its side. plain is for large ones seen
    from afar. Returns the coping's outer edge, for surround(). 8 by 4 metres: 1,550 triangles, plain 650.
    """
    p, out = _edge(outline, plain)
    _coping(m, p, out, rim, coping, tint, plain)
    low, high = p[:, 0].min(), p[:, 0].max()
    sink = lambda q: -shallow - (depth - shallow) * np.clip((q[:, 0] - low) / (high - low) * 1.5 - .25, 0, 1)
    _sides(m, p, sink(p), band, inside)
    q, t = _mesh(p)
    up = np.repeat([(0, 0, 1.)], len(q), 0)
    m.put(inside, np.column_stack([q, sink(q)]), t, up, q), m.put("water", np.column_stack([q, np.full(len(q), -level)]), t, up, q, tint=wet, fade=.6)
    if steps:
        _stairs(m, p, out, steps, inside)
    return p + out * rim


def raised_pool(m, outline=None, high=.5, terrace=None, rise=0., level=.05, rim=.34, coping="stone", tint="cream", band="royal", inside="pooltiles", wet="#5fd0d4",
                deep=("#c9f5ec", "#2f9fb8"), share=None, shaft=None, steps=None, wall="stucco", paint="white", ground="paving", floor=None, gap=1.2, plain=False):
    """A pool on ground that nobody has cut: its edge is high over it, its floor just above it and painted as if it went down. 8 by 4 metres: 1,800 triangles, plain 800.

    terrace=(x0, y0, x1, y1) lays a floor of ground, painted floor, round it, rise lower than its edge; the terrace's own sides are yours. Without one a wall stands
    round it, to sit on. deep are the paints of its bottom where it is shallow and where it is deep: from left to right, or as share(points) says with a number from
    0 to 1 for each. shaft=(x, y, radius) is a hole there so deep that one sees nothing; steps=(x, y) two steps into the water. Returns the coping's outer edge."""
    p, out = _edge(outline, plain)
    foot = BED - high
    with m.at(0, 0, high):
        _coping(m, p, out, rim, coping, tint, plain)
        _sides(m, p, foot, band, inside, max(-.36, foot * .7), _mixed(*deep, _far(p, p, share)))
        _painted(m, p, foot, -level, inside, wet, deep, share, shaft)
        if steps:
            _wading(m, p, out, steps, foot, -level, inside, deep[0])
    if terrace:
        surround(m, p + out * (rim - (.05 if rise else 0)), *terrace, high - rise, ground, floor, gap)
    if rise or not terrace:                                          # a little back under the stones
        _skirt(m, p + out * (rim - .03), high - rise - .01 if terrace else -.25, high - .05, wall, paint)
    return p + out * rim


def _far(q, p, share):
    """How deep a raised pool pretends to be at the places q, from 0 to 1; p is its edge."""
    return (q[:, 0] - p[:, 0].min()) / np.ptp(p[:, 0]) * 1.4 - .2 if share is None else share(q)


def _mixed(a, b, s):
    return light(a) + (light(b) - light(a)) * np.clip(s, 0, 1)[:, None]


def _painted(m, p, foot, level, inside, wet, deep, share, shaft):
    """The floor of a raised pool and the water over it, both painted so that one believes in a depth."""
    spokes = np.radians(np.arange(0, 360, 20))
    q, t = _mesh(p, gap=.8, more=[] if shaft is None else [(shaft[0] + shaft[2] * s * np.cos(u), shaft[1] + shaft[2] * s * np.sin(u)) for s in (.55, .85, 1.1, 1.5) for u in spokes])
    up = np.repeat([(0, 0, 1.)], len(q), 0)
    dark = np.zeros(len(q)) if shaft is None else np.clip(1.5 - np.hypot(*(q - shaft[:2]).T) / shaft[2], 0, 1) ** .7
    m.put(inside, np.column_stack([q, np.full(len(q), foot)]), t, up, q, tint=_mixed(*deep, _far(q, p, share)))
    m.put("water", np.column_stack([q, np.full(len(q), level)]), t, up, q, tint=_mixed(wet, "#082c4a", dark), fade=.6 + .37 * dark)


def _skirt(m, edge, low, top, stuff, tint):
    """The wall under a raised pool's stones."""
    a, b = (np.column_stack([edge, np.full(len(edge), z)]) for z in (low, top))
    m.quads(stuff, np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], 1), tint=tint)


def pool_ladder(m, x=0., y=0., z=0., turn=0., w=.5, deep=.9, steps=3):
    """Two chrome rails bent over a pool's edge at y = 0 and down into the water on its +y side, with steps between them. 710 triangles. At a raised pool give deep=.4, steps=1."""
    with m.at(x, y, z, turn=turn):
        for s in (-w / 2, w / 2):
            tube(m, "chrome", bend([(s, -.45, 0), (s, -.45, .72), (s, .1, .72), (s, .1, -deep)], .26, 6), .021, 8, tint="silver")
            lathe(m, "chrome", [(.045, 0), (.04, .012), (.022, .02)], s, -.45, 0, 9, tint="silver")
        for c in np.linspace(-.25, .1 - deep, steps):
            box(m, "plastic", (-w / 2, .05, c - .014), (w / 2, .15, c + .014), bevel=.006, tint="white")


def diving_board(m, x=0., y=0., z=0., turn=0., long=2.6, high=.52, tint="white", grit="aqua"):
    """A diving board on a chrome stand, the pool's edge at y = 0 and the water on its +y side. 660 triangles."""
    with m.at(x, y, z, turn=turn):
        with m.at(0, -.9, high, tip=1.5):
            box(m, "plastic", (-.23, -.85, 0), (.23, long - .85, .045), bevel=.014, tint=tint), box(m, "concrete", (-.2, .3, .04), (.2, long - .88, .0485), bevel=0, hide="b", tint=grit)
            bolts(m, [(c, -.75, .045) for c in (-.14, .14)], (0, 0, 1), .014)
        for path, r in [([(-.26, -.28, 0), (-.26, -.42, high - .02), (.26, -.42, high - .02), (.26, -.28, 0)], .1), ([(-.26, -1.65, high - .03), (.26, -1.65, high - .03)], .1)] + \
                [([(s, -1.55, 0), (s, -1.55, high + .5), (s, -.5, high + .5), (s, -.5, 0)], .16) for s in (-.26, .26)]:
            tube(m, "chrome", bend(path, r, 4), .019, 7, tint="silver")


def pool_lamps(m, spots=((0., 0., 0.),), z=-.3, r=.07, lights=True):
    """Round lamps in a pool's side under water, 55 triangles each: spots are (x, y, which way they shine in degrees from +y). lights=False: they only glow."""
    stuff, tint = glow(lights, "#d8f4f0")
    for x, y, turn in spots:
        with m.at(x, y, z, turn=turn), m.at(tip=-90):
            lathe(m, "chrome", [(r * 1.3, 0), (r * 1.3, .018), (r, .024)], seg=11, limit=50, tint="silver"), lathe(m, stuff, [(r, .02), (0, .034)], seg=11, tint=tint)


def skimmer(m, a=(0., 0., .1), b=(0., .5, 2.6), tint="sky", net="white"):
    """The net on a long pole that fishes leaves out of a pool, from its net at a to its grip at b. 80 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, side = unit(b - a), unit(np.cross(b - a, (0, .01, 1.) if abs(unit(b - a)[2]) < .95 else (0, 1., 0)))
    rod(m, "steel", a + way * .3, b, .012, 5, tint="silver"), rod(m, "plastic", b - way * .28, b + way * .01, .016, 6, tint="black")
    frame = [a + way * .32, a + way * .28 + side * .17, a + side * .2, a - side * .2, a + way * .28 - side * .17]
    loop(m, "plastic", frame, .009, 4, tint)
    m.put("net", frame, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], uv=[(0, .5), (.17, .46), (.2, 0), (-.2, 0), (-.17, .46)], tint=net)


def compass_rose(m, x=0., y=0., z=0., r=1., paints=("white", "navy"), points=8, inner=.32, turn=0., ring=True, stuff="pooltiles"):
    """A star laid in a floor, of a pool or a hall: each ray half light and half dark and every other one shorter. 2 triangles a ray, the ring round it 48."""
    a, k = np.radians(turn + np.arange(points * 2) * 180 / points), np.arange(points * 2)
    far, n = r * np.where(k % 2, inner, np.where(k % 4, .66, 1.)), points * 2
    p = np.array([(x, y, z + .004), *np.column_stack([x + far * np.cos(a), y + far * np.sin(a), np.full(len(a), z + .004)])])
    for paint, tris in zip(paints, ([(0, 1 + (i - 1) % n, 1 + i) for i in range(0, n, 2)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(0, n, 2)])):
        m.put(stuff, p, tris, uv=p[:, :2], tint=paint)
    if ring:
        b = np.radians(np.linspace(0, 360, 25))
        near, out = (np.column_stack([x + r * s * np.cos(b), y + r * s * np.sin(b), np.full(25, z + .004)]) for s in (1.08, 1.2))
        m.quads(stuff, np.stack([near[:-1], out[:-1], out[1:], near[1:]], 1), tint=paints[1])


# lilies ---------------------------------------------------------------------------------------------------------

def _within(q, outline):
    """Whether a place lies inside an outline."""
    a = np.asarray(outline, float)
    b = np.roll(a, -1, 0)
    cross = (a[:, 1] > q[1]) != (b[:, 1] > q[1])
    at = a[cross, 0] + (q[1] - a[cross, 1]) * (b[cross, 0] - a[cross, 0]) / (b[cross, 1] - a[cross, 1])
    return (at > q[0]).sum() % 2 == 1


def lilies(m, outline, z=0., pads=20, flowers=5, size=.2, tints=("#4d7a38", "#5f8a3e", "#6f8f45", "#44693a"), petals=("#f3a9c4", "#f7c9d8", "#fbe6ea"), clear=.3):
    """Water lilies on a pond or a pool that nobody cleans: notched pads that lie apart, and flowers. outline is the water's edge, z its level; clear keeps them off the
    edge. 9 triangles a pad, 43 a flower."""
    edge, spots = np.asarray(outline, float), []
    lo, hi = edge.min(0) + clear, edge.max(0) - clear
    for _ in range(pads * 8):
        x, y, r = m.rnd(lo[0], hi[0]), m.rnd(lo[1], hi[1]), size * m.rnd(.65, 1.3)
        if len(spots) < pads and _within((x, y), edge) and all(math.hypot(x - a, y - b) > (r + c) * .9 for a, b, c in spots):
            spots.append((x, y, r))
    for k, (x, y, r) in enumerate(spots):
        t = np.radians(np.linspace(16, 344, 10) + m.rnd(0, 360))
        curl = .02 * (k % 3 == 0) * np.sin(3 * t) ** 2
        m.put("stucco", [(x, y, z + .008), *np.column_stack([x + r * np.cos(t), y + r * np.sin(t), z + .01 + curl])], [(0, i, i + 1) for i in range(1, 10)], tint=m.pick(tints))
    for x, y, r in spots[::max(1, len(spots) // max(1, flowers))][:flowers]:
        with m.at(x + r * .7, y, z + .01, turn=m.rnd(0, 360)):
            _bloom(m, m.pick(petals), size * .5)


def _bloom(m, tint, r):
    """Two rings of seven pointed petals round a yellow middle."""
    for turn, far, up in ((0, 1., .45), (26, .68, .95)):
        a = np.radians(turn + np.arange(7) * 51.4)
        at = lambda out, side, high: np.stack([r * out * np.cos(a + side), r * out * np.sin(a + side), np.full(7, r * high)], -1)
        foot, right, tip, left = at(.0, 0, .1), at(.6 * far, -.42, .2 + up * .45), at(far, 0, .1 + up), at(.6 * far, .42, .2 + up * .45)
        m.quads("canvas", np.stack([foot, right, tip, left], 1), tint=tint, vary=.05)
    lathe(m, "smooth", [(r * .2, r * .2), (r * .17, r * .42), (0, r * .46)], seg=5, tint="#e5b53a")
