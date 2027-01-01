"""Bricks and stones laid one by one, for the places where a player stands close: walls, piers and steps of old brick, paths, flagstones, stepping stones, edgings and
rough stone walls. From farther off the stuffs oldbrick, brickfloor, paving and rubble show the same for next to nothing.

Old brick comes in a few near colours with a dark one here and there, and its corners are worn. paints= takes another kiln's: a list of paints, each in it as often
as it should turn up. paint= covers bricks and mortar alike, as on so many porch piers, and comes off a brick here and there.
"""
import math
from types import SimpleNamespace

import numpy as np

from shop.colour import tint as light
from shop.mesh import box_uv, unit
from shop.outline import bulging, clip, cut_line, grow, wound
from shop.solids import box, floor, panel

from .mouldings import legs

OLD = ("#866451", "#866451", "#866451", "#8f6d59", "#8f6d59", "#785746", "#785746", "#54463f", "#a18a78")
FLAGS = ("#a7a09b", "#b6ac9b", "#9b999c", "#beb4a4", "#a9a5a6")
CORAL = ("#b9ac95", "#b9ac95", "#a89c87", "#c8bda6", "#8f8674")
MORTAR = "#b0a593"


# pieces -------------------------------------------------------------------------------------------------------------

def kiln(m, paints, count, vary=.07):
    """A light value for each of so many bricks: one of the paints, a little lighter or darker, a little yellower or greyer."""
    paints = (paints,) if isinstance(paints, str) else paints
    tone = np.array([light(p) for p in paints])[m.dice.integers(len(paints), size=count)]
    return tone * np.maximum(.3, 1 + m.dice.normal(0, vary, (count, 1))) * (1 + m.dice.normal(0, vary * .6, (count, 1)) * (.3, .05, -.8))


def slabs(m, q, out=.012, soft=.005, tone=OLD, stuff="concrete", worn=.1, plain=False, under=False):
    """Flat pieces of any shape standing out of a wall, their edges sloping back by soft and a corner knocked off here and there: 10 triangles with four corners, plain 2.

    q holds their outlines in a wall's frame, convex, corners (x, z) counter-clockwise; out is one depth or one each; tone a list of paints or a light value for
    each. What looks down isn't drawn, unless under, one yes or no or one each. In a frame with tip=-90 they lie on the ground, with (x, y) for (x, z).
    """
    out, under = np.broadcast_to(np.asarray(out, float), len(q)), np.broadcast_to(under, len(q))
    tone = tone if isinstance(tone, np.ndarray) else kiln(m, tone, len(q))
    for n in sorted({len(p) for p in q}):
        mine = [k for k, p in enumerate(q) if len(p) == n]
        foot = np.array([q[k] for k in mine], float)
        by = np.minimum(soft * (m.dice.uniform(.6, 1.5, foot.shape[:2]) + m.dice.uniform(.5, 2.2, foot.shape[:2]) * (m.dice.random(foot.shape[:2]) < worn)), .7 * _room(foot))
        _piece(m, stuff, foot if plain else _drawn_in(foot, by), None if plain else foot, out[mine], tone[mine], under[mine])


def _room(p):
    """How far the sides of outlines (... x n x 2) can at least move in before nothing is left: the area by the way round."""
    run = np.roll(p, -1, -2) - p
    return (np.abs((p[..., 0] * run[..., 1] - p[..., 1] * run[..., 0]).sum(-1)) / 2 / np.linalg.norm(run, axis=-1).sum(-1))[..., None]


def _drawn_in(p, by):
    """The corners of many outlines (k x n x 2) moved inwards, each by its own amount."""
    before, after = unit(p - np.roll(p, 1, 1)), unit(np.roll(p, -1, 1) - p)
    out = np.stack([before[..., 1] + after[..., 1], -before[..., 0] - after[..., 0]], -1)
    return p - out * (by / np.maximum(1 + (before * after).sum(-1), .3))[..., None]


def _piece(m, stuff, top, foot, out, tone, under):
    """The flat faces of many pieces, all with the same number of corners, and the slopes round them. Each has its own bit of the picture."""
    k, n = top.shape[:2]
    slide = m.dice.uniform(0, 5, (k, 1, 2))
    at = lambda p, y: np.stack([p[..., 0], np.broadcast_to(y, p.shape[:2]), p[..., 1]], -1)
    front = at(top, -out[:, None])
    t = np.arange(k)[:, None, None] * n + np.array([(0, j, j + 1) for j in range(1, n - 1)])
    m.put(stuff, front, t, np.tile((0., -1, 0), (k * n, 1)), top + slide, tint=np.repeat(tone, n, 0))
    if foot is None:
        return
    back, run = at(foot, 0.), np.roll(foot, -1, 1) - foot
    seen = under[:, None] | (unit(run)[..., 0] < .7)
    _flats(m, stuff, np.stack([back, np.roll(back, -1, 1), np.roll(front, -1, 1), front], 2)[seen], np.repeat(tone, n, 0).reshape(k, n, 3)[seen], np.repeat(slide, n, 1)[seen])


def _aloft(m, z):
    """Whether pieces at these heights in the frame at hand lie higher than the eye of somebody in a car, which then sees them from below."""
    return m.turned[2, 2] * z + m.moved[2] > 1.1


def _flats(m, stuff, q, tone, slide):
    """Four-cornered faces, each with its own tone and bit of the picture."""
    q = np.asarray(q, float)
    n = np.repeat(unit(np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1])), 4, 0)
    m.quads(stuff, q, box_uv(q.reshape(-1, 3), n) + np.repeat(slide, 4, 0), n, tint=np.repeat(tone, 4, 0))


# walls --------------------------------------------------------------------------------------------------------------

def bricks(m, path=3., high=1., z=0., holes=(), closed=False, paints=OLD, paint=None, mortar=MORTAR, size=(.23, .082), joint=.013, out=.011, gone=0., bare=.07, plain=False):
    """Old bricks laid one by one in pale mortar, along a wall or round the corners of a pier. 440 triangles a square metre, plain 120.

    path: a length, in a wall's own frame, or points (x, y) with the outside on the right; closed goes all the way round. holes are (x0, z0, x1, z1), x measured along
    the path. size: one brick with its joints. gone: how many have fallen out, 0 to 1. bare: how many have lost the paint. Sides of .35, .46, .58 fit whole bricks. A wall
    that stands free is a path all round it, closed, .23 or more thick, with mouldings.coping on top.
    """
    _lay(m, path, closed, high, z, holes, _clay(paints, paint, mortar, plain, size=size, joint=joint, out=.0022 if plain else out, gone=gone, bare=bare))


def _clay(paints, paint, mortar, plain, **more):
    """All that the bricks of one wall have in common."""
    return SimpleNamespace(**{**dict(size=(.23, .082), joint=.013, out=.0022 if plain else .011, soft=.005, stuff="concrete", paints=paints, paint=paint, bare=.07, gone=0., mortar=paint or mortar,
                                     loose=.02, plain=plain), **more})


def rubble(m, path=3., high=.8, z=0., holes=(), closed=False, paints=CORAL, mortar="#8d8472", size=(.44, .23), joint=.02, out=.03, stuff="stone", plain=False):
    """Rough blocks of coral rock in courses, along a wall or round its corners: the side of a terrace, a garden wall, the foot of a house. 80 triangles a square metre,
    plain 20. Arguments as for bricks."""
    _lay(m, path, closed, high, z, holes, _clay(paints, None, mortar, plain, size=size, joint=joint, out=.003 if plain else out, soft=.013, stuff=stuff, loose=.2))


def _lay(m, path, closed, high, z, holes, w, bedded=True):
    """Courses on every side of a path, each with the corner bricks that reach round onto the next side. bedded draws the mortar behind them."""
    rows, run = max(1, round(high / w.size[1])), 0.
    edges = np.linspace(0, high, rows + 1)
    edges[1:-1] += m.dice.uniform(-.6, .6, rows - 1) * w.loose * w.size[1]
    sides = legs(path, closed) if np.ndim(path) > 1 else [((0., 0.), (float(path), 0.), 0, 0)]
    long = [math.dist(a, b) for a, b, *_ in sides]
    plan = min(([_shares(sides, long, k, w.size[0], alternate) for k in range(rows)] for alternate in (0, 1)), key=lambda p: _misfit(p, long, w.size[0]))
    for j, (a, b, before, after) in enumerate(sides):
        with m.along(a, b, z):
            here = _on(holes, run, long[j])
            if bedded:
                panel(m, "concrete", [(0, 0), (long[j], 0), (long[j], high), (0, high)], here, 0, 1.2, tint=w.mortar)
            _side(m, w, long[j], edges, [course[j] for course in plan], (before != 1, after != 1), here)
            if after == 1:
                _turned(m, w, sides, j, plan, edges)
        run += long[j]


def _on(holes, start, long):
    """The openings of a whole path that lie on one side of it, measured from where that begins."""
    return [(max(0, h[0] - start), h[1], min(long, h[2] - start), h[3]) for h in holes if h[0] - start < long and h[2] > start]


def _turned(m, w, sides, j, plan, edges):
    """The corner at the end of side j."""
    (a, b, *_), (c, d, *_) = sides[j], sides[(j + 1) % len(sides)]
    turn = (math.atan2(d[1] - c[1], d[0] - c[0]) - math.atan2(b[1] - a[1], b[0] - a[0])) % math.tau
    reach = np.array([(course[j][1], course[(j + 1) % len(sides)][0]) for course in plan])
    _corner(m, w, math.dist(a, b), turn, np.column_stack([reach, edges[:-1], edges[1:]]) + np.array([-1, -1, 1, -1]) * w.joint / 2)


def _shares(sides, long, course, size, alternate):
    """How much of each side the bricks round its two corners take: a whole one on one side is half a one on the next, and the other way about a course higher."""
    out, n = [], len(sides)
    for j, (_, _, before, after) in enumerate(sides):
        first = size * (.5 if (course + alternate * j) % 2 == 0 else 1) * (before == 1)
        last = size * (1 if (course + alternate * ((j + 1) % n)) % 2 == 0 else .5) * (after == 1)
        if first + last and long[j] - first - last < .3 * size:
            first, last = (v * long[j] / (first + last) for v in (first, last))
        out.append((first, last))
    return out


def _misfit(plan, long, size):
    """How far the bricks between the corners are from being whole ones."""
    rest = [(far - a - b) / size for course in plan for far, (a, b) in zip(long, course)]
    return sum(abs(r - round(r)) for r in rest)


def _course(m, long, first, last, free, odd, size, loose):
    """From where to where the bricks of one course go, between what the corner bricks take. A side that just stops ends in half a brick in every other course."""
    halves = lambda rest: .25 < rest / size % 1 < .75
    lead = size / 2 if free[0] and (odd if free[1] else halves(long - first - last)) else 0.
    tail = size / 2 if free[1] and halves(long - first - last - lead) else 0.
    a, b = first + lead, long - last - tail
    n = max(1, round((b - a) / size)) if b - a > .03 else 0
    at = np.linspace(a, b, n + 1)
    at[1:-1] += m.dice.uniform(-1, 1, max(0, n - 1)) * loose * size
    return [(0, lead)] * bool(lead) + list(zip(at, at[1:])) + [(long - tail, long)] * bool(tail)


def _side(m, w, long, edges, shares, free, holes):
    """The bricks of one side between its corners, cut round its openings."""
    bits = [(p, r, edges[k], edges[k + 1]) for k, (first, last) in enumerate(shares) for p, r in _course(m, long, first, last, free, k % 2, w.size[0], w.loose)]
    for h in holes:
        bits = [piece for bit in bits for piece in _beside(bit, *h)]
    bits = np.array(bits).reshape(-1, 4)
    lost = m.dice.random(len(bits)) < w.gone
    _set(m, w, bits[~lost])
    if lost.any():                                                    # the dark where one is missing
        slabs(m, [[(a, c), (b, c), (b, d), (a, d)] for a, b, c, d in bits[lost] + np.array([1, -1, 1, -1]) * w.joint / 2], .0015, 0, ("#4d443d",), plain=True)


def _set(m, w, bits):
    """Bricks (from x to x, from height to height), none of them quite straight."""
    if not len(bits):
        return
    x0, x1, z0, z1 = (bits + np.array([1, -1, 1, -1]) * w.joint / 2).T
    tip = m.dice.normal(0, .0012 if w.loose < .1 else .002, (len(bits), 4))
    q = np.stack([np.stack([x, h + tip[:, k]], -1) for k, (x, h) in enumerate(((x0, z0), (x1, z0), (x1, z1), (x0, z1)))], 1)
    slabs(m, q, np.clip(m.dice.normal(w.out, w.out * .28, len(bits)), w.out * .4, w.out * 1.5), w.soft, _tones(m, w, len(bits)), w.stuff, .1, w.plain, _aloft(m, z0) & (w.out > .02))


def _beside(bit, x0, z0, x1, z1):
    """What an opening leaves of a brick (from x to x, from height to height)."""
    a, b, low, top = bit
    if b <= x0 or a >= x1 or top <= z0 or low >= z1:
        return [bit]
    left = [(a, x0, low, top), (x1, b, low, top), (max(a, x0), min(b, x1), low, z0), (max(a, x0), min(b, x1), z1, top)]
    return [p for p in left if p[1] - p[0] > .03 and p[3] - p[2] > .025]


def _tones(m, w, count):
    """Light values for so many bricks of one wall: the kiln's, or the paint, which has worn thin on a few and gone from some of those."""
    tone = kiln(m, w.paints, count)
    if w.paint:
        cover = np.where(m.dice.random(count) < w.bare, np.clip(m.dice.uniform(-.5, .75, count), 0, 1), 1)[:, None]
        tone = tone * (1 - cover) + kiln(m, w.paint, count, .035) * cover
    return tone


def _corner(m, w, long, turn, ends):
    """The bricks that reach round a corner, one each course, in the frame of the side before it. ends: how far along this side, along the next, from and to what height."""
    ea, eb, z0, z1 = ends.T
    soft, out, none, tone = 0 if w.plain else w.soft, w.out, 0 * ea, _tones(m, w, len(ea))
    c, s, over = math.cos(turn), math.sin(turn), out * math.tan(turn / 2)
    a = lambda x, y, h: np.stack([long + x + none, none - y, h], -1)
    b = lambda x, y, h: np.stack([long + x * c + y * s + none, x * s - y * c + none, h], -1)
    low, top = [[a(soft - ea, out, h), a(over - soft, out, h), b(soft - over, out, h), b(eb - soft, out, h)] for h in (z0 + soft, z1 - soft)]
    faces, slide = [[low[k], low[k + 1], top[k + 1], top[k]] for k in ((0, 2) if w.plain else (0, 1, 2))], m.dice.uniform(0, 5, (len(ea), 2))
    if soft:
        faces += [[a(-ea, 0, z0), low[0], top[0], a(-ea, 0, z1)], [low[3], b(eb, 0, z0), b(eb, 0, z1), top[3]], [top[0], top[1], a(none, 0, z1), a(-ea, 0, z1)], [top[2], top[3], b(eb, 0, z1), b(none, 0, z1)]]
        high, mid = _aloft(m, z0), a(none, 0, z0)
        below = np.stack([np.stack(f, 1) for f in ([a(-ea, 0, z0), mid, low[1], low[0]], [mid, b(eb, 0, z0), low[3], low[2]])], 1)[high]
        _flats(m, w.stuff, below.reshape(-1, 4, 3), np.repeat(tone[high], 2, 0), np.repeat(slide[high], 2, 0))
        tri = np.concatenate([np.stack([top[1], top[2], a(none, 0, z1)], 1), np.stack([low[2], low[1], mid], 1)[high]])
        n = np.repeat(unit(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])), 3, 0)
        m.put(w.stuff, tri, np.arange(3 * len(tri)), n, tri.reshape(-1, 3)[:, :2] + np.repeat(np.concatenate([slide, slide[high]]), 3, 0), tint=np.repeat(np.concatenate([tone, tone[high]]), 3, 0))
    q = np.stack([np.stack(f, 1) for f in faces], 1)
    _flats(m, w.stuff, q.reshape(-1, 4, 3), np.repeat(tone, len(faces), 0), np.repeat(slide, len(faces), 0))


def brickhead(m, u=1., wide=.215, x=0., z=2.1, out=.011, paints=OLD, paint=None, mortar=MORTAR, plain=False):
    """Bricks standing side by side over an opening in a brick wall, or round its arch. 140 triangles over a door, 300 round an arch a metre wide, plain 40 and 120.

    u: how wide a square opening is, and then x, z is the middle of its top; or an opening with a curve (arched.Arched, doors.Arch), and then this is drawn in the
    frame in which u is drawn. wide is how long the bricks are.
    """
    if hasattr(u, "line"):
        inner, outer = u.line(0.), u.line(wide)
    else:
        inner, outer = (np.array([(x + u / 2 + .1, h), (x - u / 2 - .1, h)]) for h in (z, z + wide))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((inner + outer) / 2, axis=0), axis=1))])
    n, g, bed = max(2, round(run[-1] / .082)), .0055, .0035 if plain else .017
    at = lambda line, t: np.stack([np.interp(t, run, line[:, 0]), np.interp(t, run, line[:, 1])], -1)
    edge = np.linspace(0, run[-1], n + 1)
    q = np.stack([at(inner, edge[:-1] + g), at(outer, edge[:-1] + g), at(outer, edge[1:] - g), at(inner, edge[1:] - g)], 1)
    _ring(m, inner, outer, bed, paint or mortar)
    with m.at(0, -bed, 0):
        slabs(m, q, .0022 if plain else np.clip(m.dice.normal(out, .002, n), out - .004, out + .004), .005, _tones(m, _clay(paints, paint, mortar, plain), n), plain=plain, under=True)


def _ring(m, inner, outer, y, tint):
    """The mortar behind a ring of bricks: it stands y out of the wall, clear of the wall's own bricks, and is closed at its edges and its two ends."""
    a, b, c, d = (np.insert(line, 1, -v, 1) for line, v in ((inner, 0.), (inner, y), (outer, y), (outer, 0.)))
    m.quads("concrete", [[p[i], q[i], q[i + 1], p[i + 1]] for p, q in ((a, b), (b, c), (c, d)) for i in range(len(a) - 1)] + [[a[0], d[0], c[0], b[0]], [a[-1], b[-1], c[-1], d[-1]]], tint=tint)


def brickpier(m, x=0., y=0., z=0., high=1., w=.46, cap="slab", tint="#b9b0a0", turn=0., plain=False, **look):
    """A pier of old bricks laid one by one, with a stone on top: under a porch post, beside a gate. 920 triangles a metre high, .35 wide 730, plain a quarter.

    cap: slab, pyramid or None, in the paint tint. w: .35, .46 and .58 fit whole bricks. Everything else as for bricks: paint="white" for a whitewashed one.
    """
    r, e = w / 2, w / 2 + .035
    with m.at(x, y, z, turn):
        bricks(m, [(r, -r), (r, r), (-r, r), (-r, -r)], high, closed=True, plain=plain, **look)
        if cap:
            box(m, "stone", (-e, -e, high), (e, e, high + .06), bevel=0 if plain else .009, hide="" if cap == "slab" else "t", tint=tint)
        else:
            m.quads("concrete", [[(-r, -r, high), (r, -r, high), (r, r, high), (-r, r, high)]], tint=look.get("paint") or MORTAR)
        if cap == "pyramid":
            foot = [(a, b, high + .06) for a, b in ((-e, -e), (e, -e), (e, e), (-e, e))]
            m.put("stone", [*foot, (0, 0, high + .06 + w * .3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint=tint)


# what one walks on --------------------------------------------------------------------------------------------------

def _ground(outline, turn=0.):
    """A convex outline, corners (x, y) or x0, y0, x1, y1, counter-clockwise, in a frame turned by so many degrees."""
    q = np.asarray(outline, float)
    if q.ndim == 1:
        q = np.array([(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])])
    bulging(wound(q))
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    return wound(q) @ np.array([(c, -s), (s, c)])


def _cut(q, ground):
    """What of some pieces lies inside a convex outline."""
    return [p for p in (_tidy(clip(wound(p), ground), .014) for p in q) if len(p) > 2 and np.ptp(p, 0).min() > .025]


def _tidy(p, least):
    """An outline without sides so short that they would turn over when it is drawn in."""
    keep = np.linalg.norm(p - np.roll(p, 1, 0), axis=1) > least if len(p) else []
    return p[keep] if np.sum(keep) > 2 else p[:0]


def _inset(p, by):
    """A convex outline with all its sides moved in by so much; those that vanish on the way are gone."""
    out = p
    for a, b in zip(p, np.roll(p, -1, 0)):
        x, y = unit(b - a)
        out = cut_line(out, y, -x, y * a[0] - x * a[1] - by)
    return _tidy(out, .03)


def _bedded(m, q, ground, z, turn, out, soft, tone, stuff, bed, plain, edge):
    """Pieces lying on a bed, their tops at z, and the bed's sides going down into the earth by edge."""
    out, far = (.003, .003) if plain else (out, out * np.clip(m.dice.normal(1, .13, len(q)), .6, 1.25))
    with m.at(0, 0, z, turn=turn):
        floor(m, "concrete", ground, -out, cut=2.5, tint=bed)
        if edge:
            m.quads("concrete", [[(*a, -edge), (*b, -edge), (*b, -out), (*a, -out)] for a, b in zip(ground, np.roll(ground, -1, 0))], tint=bed)
        with m.at(0, 0, -out, tip=-90):
            slabs(m, q, far, soft, tone, stuff, .12, plain, under=True)


def flags(m, outline=(-1.5, -1., 1.5, 1.), z=.03, deep=(.34, .62), long=(.4, 1.), joint=.016, turn=0., paints=FLAGS, stuff="stone", bed="#8d8679", edge=.1, plain=False):
    """Flagstones in rows, no two of a size, their worn tops at z: a terrace, the floor of a porch, a garden path. 30 triangles a square metre, plain 7.

    outline: x0, y0, x1, y1 or the corners (x, y) of a convex shape. The rows run along x, or turned so many degrees; deep and long are how deep they are and how
    long each stone is, from and to. edge: how far the sides of the bed go down, 0 for none.
    """
    ground = _ground(outline, turn)
    (x0, y0), (x1, y1) = ground.min(0), ground.max(0)
    q, y, g = [], y0, joint / 2
    while y < y1 - .01:
        row = _next(m, y1 - y, *deep)
        x = x0
        while x < x1 - .01:
            wide = _next(m, x1 - x, *long)
            q.append([(x + g, y + g), (x + wide - g, y + g), (x + wide - g, y + row - g), (x + g, y + row - g)])
            x += wide
        y += row
    _bedded(m, _cut(q, ground), ground, z, turn, .0125, .008, paints, stuff, bed, plain, edge)


def _next(m, left, least, most):
    """How wide the next piece is, without leaving a sliver at the end."""
    wide = m.rnd(least, most)
    return left if left - wide < least * .7 else wide


def crazy(m, outline=(-1.5, -1., 1.5, 1.), z=.03, size=.45, joint=.03, paints=FLAGS, stuff="stone", bed="#857c69", edge=.1, plain=False):
    """Broken flagstones of every shape fitted together, with wide joints: a garden path, a patio, the surround of a pool. 90 triangles a square metre, plain 20.

    outline: x0, y0, x1, y1 or the corners (x, y) of a convex shape. size: how wide a stone is on average.
    """
    ground = _ground(outline)
    low, high = ground.min(0) - size, ground.max(0) + size
    n = np.maximum(1, np.round((high - low) / size).astype(int))
    spot = low + (np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1) + .5 + m.dice.uniform(-.38, .38, (*n, 2))) * (high - low) / n
    q = _cut([_cell(spot, i, j, size) for i in range(n[0]) for j in range(n[1])], ground)
    q = [p for p in (_inset(p, min(joint * m.rnd(.35, .7), .5 * _room(p)[0])) for p in q if _room(p)[0] > .017) if len(p)]
    _bedded(m, q, ground, z, 0., .014, .007, paints, stuff, bed, plain, edge)


def _cell(spot, i, j, size):
    """What lies nearer to one of these points than to any of those round it."""
    a, p = spot[i, j], np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)]) * size * 1.5 + spot[i, j]
    for b in spot[max(0, i - 2):i + 3, max(0, j - 2):j + 3].reshape(-1, 2):
        if (a != b).any():
            p = cut_line(p, *(b - a), (b - a) @ (a + b) / 2)
    return _tidy(p, .04)


def stepping(m, points=((0, 0), (0, 3)), size=.46, gap=.62, z=.03, paints=FLAGS, stuff="stone", round_=False):
    """Single stones to step on across a lawn, along a line of points (x, y), one every gap metres. 19 triangles each. round_: cast discs instead of broken slabs."""
    p = np.asarray(points, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at, sides, q = np.linspace(0, run[-1], max(2, round(run[-1] / gap) + 1)), 9 if round_ else 7, []
    for k, s in enumerate(at):
        here = np.array([np.interp(s, run, p[:, 0]), np.interp(s, run, p[:, 1])]) + (0 if round_ else m.dice.uniform(-.05, .05, 2))
        a = np.arange(sides) / sides * math.tau + m.rnd(0, 6) + (0 if round_ else m.dice.uniform(-.22, .22, sides))
        q.append(here + np.stack([np.cos(a), np.sin(a)], -1) * size / 2 * (1 if round_ else m.dice.uniform(.86, 1.14, (sides, 1))))
    with m.at(0, 0, -.03, tip=-90):
        slabs(m, q, m.dice.uniform(.7, 1.1, len(q)) * z + .03, .012, paints, stuff, 0, under=True)


def brickwalk(m, outline=(-.6, -1.5, .6, 1.5), z=.03, bond="herringbone", turn=0., border=True, paints=OLD, size=(.214, .107), joint=.008, bed="#8a7f6e", edge=.1, plain=False):
    """A path or a patio of old bricks laid flat on sand. 500 triangles a square metre, plain 100.

    bond: herringbone, running (rows along x) or basket; turn turns it by so many degrees. border lays a row of bricks along the edge. outline: x0, y0, x1, y1 or the
    corners (x, y) of a convex shape. The bricks keep their places when the outline changes, so two pieces laid side by side without a border meet.
    """
    ground = _ground(outline, turn)
    inner = grow(ground, -size[1]) if border else ground
    q = _cut(_laid(inner, bond, size, joint), inner) + (_border(ground, inner, size, joint) if border else [])
    _bedded(m, q, ground, z, turn, .009, .005, paints, "concrete", bed, plain, edge)


def _laid(ground, bond, size, joint):
    """The bricks of a pattern that touch an outline."""
    low, high, g = ground.min(0), ground.max(0), joint / 2
    return [[(x + g, y + g), (x + a - g, y + g), (x + a - g, y + b - g), (x + g, y + b - g)]
            for x, y, a, b in BONDS[bond](low, high, *size) if low[0] - a < x < high[0] and low[1] - b < y < high[1]]


def _border(ground, inner, size, joint):
    """Bricks end to end along the edge, those at the corners cut to a mitre."""
    out, g = [], joint / 2
    for a, b, c, d in zip(ground, np.roll(ground, -1, 0), np.roll(inner, -1, 0), inner):
        way, n = unit(b - a), max(1, round(math.dist(a, b) / size[0]))
        side, step = np.array([-way[1], way[0]]), math.dist(a, b) / n
        row = [[a + way * s + side * t for s, t in ((k * step + g, .003), ((k + 1) * step - g, .003), ((k + 1) * step - g, size[1] - g), (k * step + g, size[1] - g))] for k in range(n)]
        out += _cut(row, grow(np.array([a, b, c, d]), -g * .7))
    return out


def _cells(low, high, wide, deep):
    """Whole numbers (n, k) for all the squares, so wide and so deep, that touch a rectangle."""
    return [(n, k) for k in range(math.floor(low[1] / deep) - 1, math.ceil(high[1] / deep) + 2) for n in range(math.floor(low[0] / wide) - 1, math.ceil(high[0] / wide) + 2)]


BONDS = dict(                                                         # bricks as (x, y, how far along x, how far along y); in a herringbone each butts against the side of the next
    herringbone=lambda low, high, long, wide: [(n * wide, k * wide, long, wide) if (n - k) % 4 else (n * wide, (k - 1) * wide, wide, long) for n, k in _cells(low, high, wide, wide) if (n - k) % 2 == 0],
    running=lambda low, high, long, wide: [((n + .5 * (k % 2)) * long, k * wide, long, wide) for n, k in _cells(low, high, long, wide)],
    basket=lambda low, high, long, wide: [(n * long, k * long + h, long, wide) if (k + n) % 2 else (n * long + h, k * long, wide, long) for n, k in _cells(low, high, long, long) for h in (0, wide)])


# edges and steps ----------------------------------------------------------------------------------------------------

def edging(m, points=((-2, 0), (2, 0)), style="tooth", high=.09, paints=OLD, paint=None):
    """Old bricks along the edge of a flower bed or a path, standing high out of the ground along a line of points (x, y).

    style, with triangles a metre: tooth, leaning on one another like the teeth of a saw (110); upright, side by side on end (90); flat, end to end (45).
    """
    wide, step = dict(tooth=(.107, .09), upright=(.065, .113), flat=(.107, .222))[style]
    w = _clay(paints, paint, None, False)
    for a, b in zip(points, points[1:]):
        n = max(1, round(math.dist(a, b) / step))
        s, pace = np.arange(n) * math.dist(a, b) / n, math.dist(a, b) / n
        tip, lift = m.dice.normal(0, .004, n), high + m.dice.normal(0, .005, n)
        at = lambda x, h: np.stack([s + x, np.broadcast_to(h, n)], -1)
        line = [at(0, -.05), at(pace, -.05), at(pace, high - .045), at(pace * .5 + tip, lift), at(0, high - .045)] if style == "tooth" else \
            [at(.004, -.05), at(pace - .004, -.05), at(pace - .004 + tip, lift + tip), at(.004 + tip, lift)]
        seen = np.ones((n, len(line)), bool)
        seen[:, 0] = False
        if style == "tooth":                                          # they touch, so only the first and the last show a side
            seen[:-1, 1] = seen[1:, 4] = False
        with m.along(a, b):
            _prisms(m, np.stack(line, 1), -wide / 2 + m.dice.normal(0, 0 if style == "tooth" else .004, n), wide, _tones(m, w, n), seen)


def _prisms(m, line, y, deep, tone, seen, row=False):
    """Many bricks of one shape: its outline line (k x n x 2, in x and z, counter-clockwise), from y on so deep. seen (k x n): which sides of the outline to draw. row:
    they lie side by side, the last one in front, and only the two outermost show their flat sides."""
    k, n = line.shape[:2]
    slide = m.dice.uniform(0, 5, (k, 1, 2))
    near, far = (np.stack([line[..., 0], np.broadcast_to((y + by)[:, None], (k, n)), line[..., 1]], -1) for by in (0, deep))
    fan, first = np.array([(0, j, j + 1) for j in range(1, n - 1)]), np.arange(k)[:, None, None] * n
    for p, way, those in ((near, 1, slice(-1, None)), (far, -1, slice(0, 1))):
        m.put("concrete", p, (first + fan)[those if row else slice(None)][..., ::way], np.tile((0., -way, 0), (k * n, 1)), line + slide, tint=np.repeat(tone, n, 0))
    q = np.stack([np.roll(near, -1, 1), near, far, np.roll(far, -1, 1)], 2)
    _flats(m, "concrete", q[seen], np.repeat(tone, n, 0).reshape(k, n, 3)[seen], np.repeat(slide, n, 1)[seen])


def bricksteps(m, w=1.4, steps=3, x=0., y=0., z=0., turn=0., rise=.17, going=.3, landing=0., paints=OLD, paint=None, mortar=MORTAR, plain=False):
    """Steps of old brick in front of a door, each with a row of bricks on edge along its front. 1,370 triangles for three, plain 410.

    They stand against a wall at y and go down towards +y; the uppermost is steps x rise high, and landing deeper than the others.
    """
    look, r, back = _clay(paints, paint, mortar, plain), w / 2, .214
    with m.at(x, y, z, turn):
        for k in range(steps):
            low, top, far, near = k * rise, (k + 1) * rise, landing + (steps - k) * going, landing + (steps - k - 1) * going if k < steps - 1 else 0.
            box(m, "concrete", (-r, 0, low - .009 * bool(k)), (r, far, top - .009), bevel=0, hide="kb", tint=look.mortar)          # down to the step below, or one looks in between
            _lay(m, [(r, 0), (r, far), (-r, far), (-r, 0)], False, rise - .107, low, (), look, bedded=False)
            for a, b in (((r, 0), (r, far - back)), ((-r, far - back), (-r, 0))):              # bricks on edge along its two ends
                with m.along(a, b, low):
                    n = max(1, round((far - back) / .222))
                    _set(m, look, np.array([((far - back) * j / n, (far - back) * (j + 1) / n, rise - .107, rise - .004) for j in range(n)]))
            _nosing(m, look, w, far, top, back)
            _tread(m, look, np.array([(-r, near), (r, near), (r, far - back), (-r, far - back)]), top)


def _nosing(m, look, w, far, top, back):
    """The row of bricks on edge at the front of a step, their worn ends outwards."""
    n, soft = max(2, round(w / .078)), .007
    s = np.linspace(-w / 2 - .009, w / 2 + .009, n + 1)
    y, h = far + .009 + m.dice.normal(0, .0015, n), top + m.dice.normal(0, .0012, n)
    at = lambda a, b: np.stack([np.broadcast_to(a, n), np.broadcast_to(b, n)], -1)
    line = np.stack([at(far - back, top - .1), at(y, top - .1), at(y, h - soft), at(y - soft, h), at(far - back, h)], 1)
    line = line[:, (0, 1, 3, 4)] if look.plain else line
    seen = np.tile([0 < j < line.shape[1] - 1 for j in range(line.shape[1])], (n, 1))
    with m.at(0, 0, 0, turn=90):                                      # the outline runs out from the wall, the bricks lie side by side
        _prisms(m, line, -s[1:] + .005, w / n - .01, _tones(m, look, n), seen, look.plain)


def _tread(m, look, ground, top):
    """The bricks lying flat behind the nosing."""
    if np.ptp(ground[:, 1]) > .03:
        with m.at(0, 0, top - .009, tip=-90):
            q = _cut(_laid(ground, "running", (.222, np.ptp(ground[:, 1]) / max(1, round(np.ptp(ground[:, 1]) / .107))), .009), ground)
            slabs(m, q, .009, look.soft, _tones(m, look, len(q)), plain=look.plain, under=True)
