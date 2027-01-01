"""Mouldings, cornices, brackets, cut blocks and carving: what the stone parts are trimmed with.

Where a part takes a path, a number is a straight run of that length along x in a wall's own frame (outside is -y), its ends turned back into
the wall; two numbers are a run from one x to another; a list of points (x, y) is a line walked with the building on its left. back, where a part
has it, is how far a run goes on round the two corners of the building: .03 m if nothing is said, 0 for flat ends, which a thin wall needs.
"""
from types import SimpleNamespace

import numpy as np

from shop import stuffs
from shop.colour import shade, tint as light
from shop.mesh import Model, box_uv, unit
from shop.outline import fill, grow, lines
from shop.solids import plate, sweep

from .walls import aside
from .wear import CLEAR, STREAKS, band

stuffs.add("atlas_relief", "carving", 1., alpha="MASK", two=True)    # carving with nothing between, to lay on a stone

SHEET = 1024.
BANDS = dict(egg=(0, 64), bead=(76, 32), knot=(116, 64), leaf=(188, 96), vine=(292, 160))    # first row and height in pictures/carving.py
CELLS = dict(arms=(0, 464, 420, 560), shell=(424, 464, 280, 280), mask=(424, 744, 280, 280), acanthus=(708, 464, 200, 280), husk=(908, 464, 116, 280),
             rose=(706, 744, 158, 158), volute=(866, 744, 158, 158), swag=(706, 904, 318, 120))    # left, top, width, height


# mouldings ----------------------------------------------------------------------------------------------------

def _quarter(a, b, upright, steps):
    """A quarter round from a to b that sets off upright and arrives level, or the other way about."""
    t = np.radians(np.linspace(0, 90, steps + 1)[1:, None])
    return a + (b - a) * np.hstack([1 - np.cos(t), np.sin(t)] if upright else [np.sin(t), 1 - np.cos(t)])


def _twice(a, b, upright, steps):
    mid = (a + b) / 2
    return np.concatenate([_quarter(a, mid, upright, steps), _quarter(mid, b, not upright, steps)])


def _bead(a, b, steps):
    t = np.radians(np.linspace(-90, 90, 2 * steps + 1)[1:, None])
    return (a + b) / 2 + (b[1] - a[1]) / 2 * np.hstack([np.cos(t), np.sin(t)])


CURVES = dict(round=lambda a, b, n: _quarter(a, b, b[0] < a[0], n), hollow=lambda a, b, n: _quarter(a, b, b[0] > a[0], n),
              wave=lambda a, b, n: _twice(a, b, False, n), ogee=lambda a, b, n: _twice(a, b, True, n), bead=_bead)

# Recipes: corners (out, up) from the foot, each with the curve that leads to it. 1, 1 is as far out and as high as the moulding goes.
MOULDS = dict(
    band=[(0, 0), (.92, 0), (1, .1), (1, .74), (0, 1)],
    string=[(0, 0), (.34, 0), (.34, .16), (.8, .46, "round"), (1, .46), (1, .8), (.93, .87), (0, 1)],
    shelf=[(0, 0), (.16, 0), (.16, .1), (.4, .36, "ogee"), (.46, .36), (.46, .42), (.84, .42), (.84, .66), (.88, .66), (1, .88, "wave"), (1, .94), (0, 1)],
    cornice=[(0, 0), (.07, 0), (.07, .07), (.2, .2, "ogee"), (.24, .2), (.24, .4), (.36, .5, "round"), (.4, .5), (.4, .54), (.74, .54), (.74, .72), (.78, .72), (.78, .75),
             (.97, .93, "wave"), (1, .93), (1, .97), (0, 1.02), (-.01, .99)],
    sill=[(0, 0), (.6, 0), (.6, .2), (.94, .46, "round"), (1, .46), (1, .84), (.94, .9), (0, 1)],
    base=[(0, 0), (1, 0), (1, .5), (.86, .56), (.3, .92, "ogee"), (.3, 1), (0, 1)],
    cap=[(0, 0), (.2, 0), (.2, .14), (.62, .46, "wave"), (.7, .46), (.7, .54), (1, .54), (1, .88), (.93, .95), (0, 1)],
    foot=[(1, 0), (1, .8), (.86, .84), (.86, .88), (.25, .97, "hollow"), (.2, 1), (0, 1)],
    architrave=[(.3, 0), (.3, .3), (.5, .3), (.5, .6), (.66, .6), (.66, .82), (1, .95, "ogee"), (1, 1)],
    frame=[(0, 0), (0, .5), (-.05, .58), (-.34, .58), (-.34, .72), (-.7, .72), (-.7, .8), (-.84, 1, "ogee"), (-1, 1), (-1, 0)],          # round an opening: away from its edge, out
)


def trace(recipe, out=1., h=1., steps=2):
    """A moulding's outline in metres from one of MOULDS or a recipe like them. curves: round, hollow, wave, ogee, bead."""
    recipe = MOULDS[recipe] if isinstance(recipe, str) else recipe
    pts = [np.array(recipe[0][:2], float) * (out, h)]
    for corner in recipe[1:]:
        at = np.array(corner[:2], float) * (out, h)
        pts += [at] if len(corner) == 2 else list(CURVES[corner[2]](pts[-1], at, steps))
    return np.array(pts)


def legs(path, closed=False):
    """The straight stretches of a path: both ends, and at each whether the building turns an outside corner (1), an inside one (-1) or stops (0)."""
    p = np.asarray(path, float)
    if p.ndim < 2:
        a, b = (0., float(p)) if not p.ndim else p
        return [((a, 0.), (b, 0.), 1, 1)]
    q = np.concatenate([p, p[:1]])[:, :2] if closed else p[:, :2]
    way = unit(np.diff(q, axis=0))
    turn = lambda k: int(np.sign(np.round(way[k - 1][0] * way[k % len(way)][1] - way[k - 1][1] * way[k % len(way)][0], 3)))
    return [(q[k], q[k + 1], turn(k) if closed or k else 0, turn(k + 1) if closed or k < len(way) - 1 else 0) for k in range(len(way))]


def _spots(path, z):
    """A length, from and to, or a path, as points in space."""
    p = np.asarray(path, float)
    if p.ndim < 2:
        a, b = p if p.ndim else (0., float(p))
        p = np.array([(a, .03), (a, 0), (b, 0), (b, .03)])
    return np.column_stack([p[:, :2], z + (p[:, 2] if p.shape[1] > 2 else np.zeros(len(p)))])


def returned(path, back=None):
    """A run given as a length, or as from and to, as the line that goes on round both corners by so much. Other paths stay as they are."""
    p = np.asarray(path, float)
    if back is None or p.ndim > 1:
        return path
    a, b = p if p.ndim else (0., float(p))
    return [(a, back), (a, 0), (b, 0), (b, back)] if back else [(a, 0), (b, 0)]


def stones_of(m, path, z, closed, joint):
    """The path as points in space, cut into stones about joint long so that each can have its own tone."""
    p, out = _spots(path, z), []
    for a, b in zip(p, np.roll(p, -1, 0)[:None if closed else -1]):
        n = max(1, round(np.linalg.norm(b - a) / joint)) if joint else 1
        out += [a + (b - a) * (k + (m.rnd(-.15, .15) if k else 0)) / n for k in range(n)]
    return np.array(out if closed else out + [p[-1]])


def _pieces(line, closed):
    """A line taken apart where it runs straight on, which is where one stone ends and the next begins. None for a ring of a single stone."""
    if closed:
        line = np.concatenate([line, line[:1]])
    way, last = unit(np.diff(line, axis=0)), len(line) - 1
    cuts = [k for k in range(not closed, last) if way[k - 1] @ way[k] > .9999]
    if not closed:
        cuts = [0, *cuts, last]
    elif cuts:
        line, cuts = np.roll(line[:-1], -cuts[0], 0), [k - cuts[0] for k in cuts] + [last]
        line = np.concatenate([line, line[:1]])
    return [line[a:b + 1] for a, b in zip(cuts, cuts[1:])] or None


def run(m, stuff, outline, line, closed=False, ring_closed=False, tint="stone", vary=.035, gap=.007, **how):
    """Sweep an outline along a line of stones (see stones_of), with a thin dark joint, a little sunk, between each and the next."""
    how = dict(dict(limit=50, ring_closed=ring_closed, cut=1.8), **how)
    pieces = _pieces(line, closed)
    if not pieces:
        sweep(m, stuff, outline, line, closed=True, tint=tint, vary=vary, **how)
        return
    outline, dark = np.asarray(outline, float), shade(tint or "clean", .38)
    inner = _drawn_in(outline, ring_closed)
    for k, p in enumerate(pieces):
        way = unit(np.stack([p[1] - p[0], p[-2] - p[-1]])) * gap / 2
        first, last = closed or k, closed or k < len(pieces) - 1
        sweep(m, stuff, outline, [p[0] + way[0] * bool(first), *p[1:-1], p[-1] + way[1] * bool(last)], tint=tint, vary=vary, **how)
        if last:          # the joint reaches in behind both stones, so no daylight shows past it from the side
            sweep(m, stuff, inner, [p[-1] + 14 * way[1], p[-1] - 14 * way[1]], tint=dark, **dict(how, caps=False))


def _bulges(shape, face):
    """An outline without what lies in the wall at face, which some do for a while between two beads: a list of pieces."""
    shape = np.asarray(shape, float)
    flush = np.abs(shape[:, 0] - face) < 1e-4
    return [p for p in np.split(shape, np.flatnonzero(flush[1:] & flush[:-1]) + 1) if len(p) > 1]


def _behind(m, stuff, shape, line, closed, tint, face):
    """What one sees of a run from behind, where it goes on past its wall. 6 triangles a leg. Most of it lies 3 mm inside, clear of the wall's own plane, or it would flicker
    on any wall that looks the same way there; what reaches in behind the wall crosses that on a slant. One that stands on the ground has no underside."""
    foot = m.turned[2, 2] * line[0][2] + m.moved[2]
    for p in _bulges(shape, face):
        ends = [[(out, up), (face + .003, up + s * max(.003, face + .003 - out) * (out < face + .004))] for (out, up), s in ((p[-1], -1), (p[0], 1))]
        ends[0][1] = (face + .003, max(ends[0][1][1], p[0][1] + .006))          # a coping that goes far in over its wall: no lower than its own foot, or this would hang before the wall
        ends[1][1] = (face + .003, min(ends[1][1][1], ends[0][1][1] - .003))
        ends[1] = ends[1][int(foot + p[0][1] < .02):]
        with aside(m):
            sweep(m, stuff, ends[0] + ends[1][::-1], line, closed=closed, ring_closed=False, caps=False, cut=9, tint=tint, vary=0)


def _stop_ends(m, stuff, shape, line, tint, face):
    """The two flat ends of an open run, back to the wall at face, where not every outline begins or ends."""
    back = lambda p: [(face, p[1])] if p[0] > face + 1e-4 else []
    for flat, t in (fill(p) for p in _bulges([*back(shape[0]), *shape, *back(shape[-1])], face) if len(p) > 2):
        for end, way, s in ((line[0], line[1] - line[0], -1), (line[-1], line[-1] - line[-2], 1)):
            way = unit(way)
            m.put(stuff, end + flat[:, :1] * np.cross(way, (0, 0, 1.)) + flat[:, 1:] * (0, 0, 1.), t[:, ::-s], np.repeat(way[None] * s, len(flat), 0), flat, tint=tint)


def _drawn_in(outline, closed, by=.004):
    """An outline drawn in by a little all along, and without the corners that nobody would miss at the bottom of a joint."""
    way = unit(np.diff(np.concatenate([outline[-1:], outline, outline[:1]]), axis=0))
    if not closed:
        way[0], way[-1] = way[1], way[-2]
    n = np.stack([-way[:, 1], way[:, 0]], -1)
    both = n[:-1] + n[1:]
    p = outline + both * 2 * by / np.maximum((both ** 2).sum(1, keepdims=True), .6)
    if not closed:
        return _plainer(p, .6 * by)
    far = int(np.hypot(*(p - p[0]).T).argmax())
    return np.concatenate([_plainer(p[:far + 1], .6 * by)[:-1], _plainer(np.concatenate([p[far:], p[:1]]), .6 * by)[:-1]])


def _plainer(p, out, deep=.012):
    """A line with fewer corners: cut back by deep at most, and nowhere standing out by more than out."""
    if len(p) < 3:
        return p
    a, b = p[1:-1] - p[0], p[-1] - p[0]
    off = (a[:, 1] * b[0] - a[:, 0] * b[1]) / max(1e-9, np.hypot(*b))          # above 0 a corner lies inside the straight line from end to end, below 0 outside it
    bad = np.maximum(off / out, -off / deep)
    if bad.max() <= 1:
        return p[[0, -1]]
    k = int(bad.argmax()) + 1
    return np.concatenate([_plainer(p[:k + 1], out, deep)[:-1], _plainer(p[k:], out, deep)])


def moulding(m, path=6., kind="string", z=0., h=.22, out=.1, closed=False, face=0., stuff="stone", tint="stone", steps=2, joint=1.3, smooth=False, vary=.035, ends=None, back=None,
             cut=1.8):
    """A moulding along a path: its foot at z, h high, standing out by out. kind: one of MOULDS or your own recipe. face moves it further out.
    joint is the length of its stones, 0 for none; cut is how often a long stone has corners for shade to lie on, and 9 is enough high up. It is closed behind, and where
    it stops unless ends=False. closed=True goes round a tower or a pier and leaves the middle open, so what it crowns needs a lid: at z + h, for the top of a cap or a
    cornice rises towards the wall, and a lid that lies lower shows it through."""
    path, shape = returned(path, back), trace(kind, out, h, steps) + (face, 0)
    line = stones_of(m, path, z, closed, 0 if smooth else joint)
    if not closed and ends is not False:
        _stop_ends(m, stuff, shape, line, tint, face)
    _behind(m, stuff, shape, stones_of(m, path, z, closed, 0), closed, tint, face)
    if smooth:
        sweep(m, stuff, shape, line, closed=closed, smooth=True, limit=50, ring_closed=False, tint=tint, vary=vary)
    else:
        run(m, stuff, shape, line, closed, tint=tint, vary=vary, cut=cut)


def walk(path, z=0., closed=False):
    """A path by the metre. long: its length; at(s): the points there; turn(s): which way it goes there, in degrees; part(a, b): the line between two
    distances; corners: the distances where it bends sharply."""
    p = np.asarray(path, float)
    p = np.array([(0, 0), (float(p), 0)]) if not p.ndim else np.array([(p[0], 0), (p[1], 0)]) if p.ndim == 1 else p
    p = np.column_stack([p[:, :2], z + (p[:, 2] if p.shape[1] > 2 else np.zeros(len(p)))])
    p = np.concatenate([p, p[:1]]) if closed else p
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    way = unit(np.diff(p, axis=0))
    at = lambda s: np.stack([np.interp(s, run, p[:, k]) for k in range(3)], -1)
    leg = lambda s: way[min(len(way) - 1, max(0, int(np.searchsorted(run, s + 1e-6)) - 1))]
    between = lambda a, b: p[(run > max(a, 0) + 1e-4) & (run < min(b, run[-1]) - 1e-4)]
    return SimpleNamespace(long=float(run[-1]), at=at, turn=lambda s: float(np.degrees(np.arctan2(leg(s)[1], leg(s)[0]))),
                           part=lambda a, b: np.concatenate([[at(a)], between(a, b), [at(b)]]),
                           corners=[run[k] for k in range(1, len(way)) if way[k - 1] @ way[k] < .92])


# small blocks and brackets --------------------------------------------------------------------------------------

def tones(m, tint, vary, count):
    """A light value for each of so many stones, no two quite alike: some lighter or darker, some yellower or greyer."""
    return light(tint) * np.maximum(.3, 1 + m.dice.normal(0, vary, (count, 1))) * (1 + m.dice.normal(0, vary, (count, 1)) * (.3, .05, -.8))


def stone_tone(m, tint, vary=.05):
    """The tint of one stone, a little different from the next, as sRGB to hand on."""
    from shop.colour import to_eye
    return to_eye(tones(m, tint, vary, 1)[0])


def lay(m, stuff, q, tone, upright=None):
    """Faces of many stones at once: q is stones x faces x 4 x 3, tone a light value for each stone. Each gets its own piece of the picture. upright: on which of them it
    is turned to run up."""
    count, faces = q.shape[:2]
    flat = q.reshape(-1, 4, 3)
    n = np.repeat(unit(np.cross(flat[:, 2] - flat[:, 0], flat[:, 3] - flat[:, 1])), 4, 0)
    uv = box_uv(flat.reshape(-1, 3), n) + np.repeat(m.dice.uniform(0, 5, (count, 2)), faces * 4, 0)
    if upright is not None:
        uv = np.where(np.repeat(upright, faces * 4)[:, None], uv[:, ::-1] * (1, -1), uv)
    m.quads(stuff, flat, uv, n, tint=np.repeat(tone, faces * 4, 0))


SIDES = dict(k=(0, 1, 5, 4), f=(3, 2, 6, 7), l=(2, 0, 4, 6), r=(1, 3, 7, 5), t=(4, 5, 7, 6), b=(2, 3, 1, 0))


def blocks(m, stuff, lo, hi, faces="klrb", tint="stone", vary=.05, grain=False):
    """Many small plain blocks at once, from corners lo to corners hi (k x 3), with only the faces named (letters as for box). grain: they are of wood, and its grain runs
    up in those that are taller than wide."""
    both = np.stack([np.asarray(lo, float).reshape(-1, 3), np.asarray(hi, float).reshape(-1, 3)], 1)
    corner = np.stack([np.stack([both[:, k & 1, 0], both[:, k >> 1 & 1, 1], both[:, k >> 2, 2]], -1) for k in range(8)], 1)
    size = both[:, 1] - both[:, 0]
    lay(m, stuff, np.stack([corner[:, SIDES[f]] for f in faces], 1), tones(m, tint, vary, len(both)), size[:, 2] > size[:, :2].max(1) if grain else None)


def stones(m, q, out=.06, bevel=.012, y=0., stuff="stone", tint="stone", vary=.06):
    """Cut blocks standing out from a wall, chamfered all round. q holds their outlines, each four corners (x, z) counter-clockwise; out is one figure or one each.

    18 triangles a block, or 10 when the chamfer is as deep as the block and leaves V joints.
    """
    q = np.asarray(q, float).reshape(-1, 4, 2)
    out = np.broadcast_to(np.asarray(out, float), len(q))[:, None]
    at = lambda flat, far: np.stack([flat[..., 0], np.broadcast_to(y - far, flat.shape[:2]), flat[..., 1]], -1)
    front, rim, foot = at(np.array([grow(r, -bevel) for r in q]), out), at(q, out - bevel), at(q, 0 * out)
    ring = lambda a, b: [np.stack([a[:, k], a[:, (k + 1) % 4], b[:, (k + 1) % 4], b[:, k]], 1) for k in range(4)]
    lay(m, stuff, np.stack([front] + ring(rim, front) + (ring(foot, rim) if (out > bevel + 1e-3).any() else []), 1), tones(m, tint, vary, len(q)))


def long_and_short(m, u, wide, out, tint, stuff):
    """Blocks up both sides of an opening u and a flat arch over it, its middle stone standing forward."""
    w, count = u.w / 2, max(3, round(u.h / .42))
    z, q, far = np.linspace(0, u.h, count + 1), [], [out] * (2 * count)
    for k in range(count):
        for s in (-1, 1):
            a, b = sorted((s * w, s * (w + wide * (1.5 if k % 2 == 0 else 1.) + m.rnd(-.015, .015))))
            q.append([(a, z[k]), (b, z[k]), (b, z[k + 1]), (a, z[k + 1])])
    n = 2 * max(1, round(u.w / .55)) + 1
    low, high, top = np.linspace(-w, w, n + 1), np.linspace(-w - wide, w + wide, n + 1), u.h + wide * 1.4
    q += [[(low[k], u.h), (low[k + 1], u.h), (high[k + 1], top), (high[k], top)] for k in range(n)]
    far += [out * (1.7 if k == n // 2 else 1) for k in range(n)]
    stones(m, q, far, .012, stuff=stuff, tint=tint)


def dentils(m, path=6., z=3., h=.08, w=.07, gap=.05, out=.06, face=.1, closed=False, stuff="stone", tint="stone"):
    """Small square teeth in a row, standing out from face. They go under a cornice."""
    for k, (a, b, first, last) in enumerate(legs(path, closed)):
        far, long = face + out, float(np.linalg.norm(np.subtract(b, a)))
        x0, x1 = -first * far, long + last * far - w
        x = np.linspace(x0, x1, max(2, round((x1 - x0) / (w + gap)) + 1))[1 if first == 1 and (closed or k) else 0:]          # two rows share the tooth at a corner
        with m.along(a, b, z):
            blocks(m, stuff, np.stack([x, 0 * x - far, 0 * x], -1), np.stack([x + w, 0 * x - face + .005, 0 * x + h], -1), tint=tint)
            if np.ndim(path) < 2:          # the last one at either end stands out past the corner of the wall, so it has a back
                m.quads(stuff, [[(t + w, .005 - face, 0), (t, .005 - face, 0), (t, .005 - face, h), (t + w, .005 - face, h)] for t in (x[0], x[-1])], tint=tint)


SCROLL = np.array([(0, -1), (.12, -1), (.24, -.95), (.3, -.86), (.27, -.75), (.27, -.64), (.37, -.54), (.56, -.49), (.78, -.46), (.93, -.38), (1, -.25), (.97, -.13), (.9, -.08), (1.04, -.08), (1.04, 0), (0, 0)])
STUB = np.array([(0, -1), (.35, -.95), (.9, -.45), (1, -.1), (1, 0), (0, 0)])


def console(m, x=0., z=0., w=.14, h=.3, out=.24, y=0., leaf=False, plain=False, stuff="stone", tint="stone"):
    """A scrolled bracket on a wall, its flat top at z. leaf lays carving on its front and sides. 60 triangles, 80 with a leaf, 20 plain."""
    with m.at(x, y, z, turn=-90):
        plate(m, stuff, (STUB if plain else SCROLL) * (out, h), w, y=-w / 2, limit=50, tint=tint, vary=.04)
    if leaf:
        line = (SCROLL[2:11] * (out, h))[::-2]
        carved_strip(m, "acanthus", [(x, y - p - .006, z + q) for p, q in line[::-1]], w * .9, tint=tint)
        for s in (-1, 1):
            with m.along((x + s * (w / 2 + .004), y - out), (x + s * (w / 2 + .004), y)) if s > 0 else m.along((x - w / 2 - .004, y), (x - w / 2 - .004, y - out)):
                carved(m, "volute", out * (.26 if s > 0 else .74), z - h * .27, h * .4, tint=tint, flip=s < 0)


def consoles(m, path=6., z=3., gap=.5, closed=False, **how):
    """Brackets in a row along a path, one near every corner, in an inner one as far from it as they stand out; how goes on to console."""
    kit = Model("console", 5)
    console(kit, **how)
    w, out = how.get("w", .14), how.get("out", .24)
    for a, b, first, last in legs(path, closed):
        long = float(np.linalg.norm(np.subtract(b, a)))
        ends = [max(0, t) * (out - w) * .55 - w * .55 + min(0, t) * out for t in (first, last)]          # in an inner corner they leave one another room
        x = np.linspace(-ends[0], long + ends[1], max(2, round(long / gap) + 1))
        if len(x) == 2 and x[1] - x[0] < w * 1.1:                # a stretch too short for two takes one or none
            x, spare = [x.mean()] * (long > w), 2 - (long > w)
            for _ in range(spare):                               # and throws the others' chances all the same, for whatever is drawn after it
                m.dice.uniform(0, 7, 2), m.dice.normal()
        with m.along(a, b, z):
            m.place(kit, [(v, 0, 0) for v in x], vary=.05)


def course(m, path=6., z=3., h=.2, out=.09, kind="string", closed=False, stuff="stone", tint="stone", age=.4, back=None, **how):
    """A string course, a wall's moulded foot (kind="foot", z=0, h=.9) or any other ledge, with the dirt that washes off it or splashes up. 30 triangles a metre."""
    path = returned(path, back)
    moulding(m, path, kind, z, h, out, closed, stuff=stuff, tint=tint, **dict(dict(ends=True), **how))
    _grimed(m, path, kind, z, h, out, 0, closed, age)
    if age and z > .3:
        weep(m, path, z, min(1.1, z * .8), age * .8, 0, closed)
    elif age:
        for a, b, first, last in legs(path, closed):
            with m.along(a, b):
                ends, tall = (-first * out, float(np.linalg.norm(np.subtract(b, a))) + last * out), min(.5, h * .7)
                band(m, "splash", *ends, z, tall, age * 1.6, y=-out), band(m, "streaks", *ends, z + h * .8, h * .6, age, y=-out)


def _grimed(m, path, kind, z, h, out, face, closed, age):
    """Black drips down the upright edge of a ledge."""
    far, low, high = dict(cornice=(.74, .54, .72), string=(1, .46, .8), shelf=(.84, .42, .66), sill=(1, .46, .84), cap=(1, .54, .88)).get(kind, (0, 0, 0))
    for a, b, first, last in legs(path, closed) if far and age else ():
        with m.along(a, b):
            band(m, "streaks", -first * (face + far * out), float(np.linalg.norm(np.subtract(b, a))) + last * (face + far * out), z + high * h, (high - low) * h, age * 1.5, y=-face - far * out)


def cornice(m, path=6., z=3.5, h=.4, out=.4, under="dentils", closed=False, face=0., stuff="stone", tint="stone", age=.4, steps=2, back=None):
    """The ledge that crowns a wall, its foot at z. under: dentils, brackets or None. 65 triangles a metre bare, 140 with dentils, 195 with brackets. At the free corners
    of a building give it back=.4 or so, and it goes on along the sides, teeth and all."""
    path = returned(path, back)
    moulding(m, path, "cornice", z, h, out, closed, face, stuff, tint, steps, 1.5, ends=True)
    _grimed(m, path, "cornice", z, h, out, face, closed, age)
    if under == "dentils":
        w = max(.03, h * .17)
        dentils(m, path, z + h * .505 - w, w, w, w * .7, min(w, out * .14), face + out * .24, closed, stuff, tint)          # their tops in the moulding above
    elif under == "brackets":
        consoles(m, path, z + h * .54, h * 1.3, closed, w=h * .34, h=h * .5, out=out * .7, y=-face, stuff=stuff, tint=tint)
    if age and not face:
        weep(m, path, z, min(1.2, 3 * h), age * .8, 0, closed)


COPES = dict(saddle=[(-.5, 0), (.5, 0), (.5, .42), (.44, .55), (0, 1), (-.44, .55), (-.5, .42)], flat=[(-.5, 0), (.5, 0), (.5, .8), (.44, 1), (-.44, 1), (-.5, .8)],
             round=[(-.5, 0), (.5, 0), (.5, .3), (.42, .68), (.24, .92), (0, 1), (-.24, .92), (-.42, .68), (-.5, .3)])


def coping(m, path=6., z=1., wide=.38, h=.1, style="saddle", closed=False, stone=.95, stuff="stone", tint="stone"):
    """Coping stones along the middle of a wall's top, each a little out of line with the next. style: saddle, flat, round. 25 triangles a metre."""
    w = walk(path, z, closed)
    count = max(1, round(w.long / stone))
    cuts = np.linspace(0, w.long, count + 1)
    cuts[1:-1] += m.dice.uniform(-.12, .12, count - 1) * stone
    for c in w.corners:          # a corner belongs to the middle of a stone, never to a joint
        cuts = np.where(np.abs(cuts - c) < wide * .8, c + wide * .8, cuts)
    for a, b in zip(cuts, cuts[1:]):
        if b - a > .05:
            slip = np.array([m.dice.normal(0, .004), m.dice.normal(0, .003)])
            sweep(m, stuff, np.array(COPES[style]) * (wide, h) + slip, w.part(a + .003, b - .003), limit=50, tint=tint, vary=.07)


# carving --------------------------------------------------------------------------------------------------------

def ribbon(m, name, low, high, stuff="atlas_relief", tint="stone", vary=0., cut=1.2):
    """A carved band between two lines of points, left to right as seen from outside. name: egg, bead, knot, leaf, vine."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((low + high) / 2, axis=0), axis=1))])
    at = lines(0, run[-1], cut, run)
    net = np.array([[np.interp(at, run, side[:, k]) for k in range(3)] for side in (low, high)]).transpose(0, 2, 1)
    first, tall = BANDS[name]
    repeat = {"vine": 4, "bead": 32}.get(name, 16)
    count = max(1, round(run[-1] * tall / SHEET / np.linalg.norm(high - low, axis=1).mean() * repeat))
    u = at / run[-1] * count / repeat + m.pick(range(repeat)) / repeat
    m.grid(stuff, net, None, [[(a, 1 - (first + (0 if up else tall)) / SHEET) for a in u] for up in (0, 1)], tint=tint, vary=vary)


def frieze(m, path=6., name="vine", z0=3., z1=3.25, face=0., closed=False, **look):
    """A carved band along a path, from z0 up to z1, standing face in front of it."""
    for a, b, first, last in legs(path, closed):
        long = float(np.linalg.norm(np.subtract(b, a)))
        with m.along(a, b):
            ribbon(m, name, *[[(-first * face, -face, z), (long + last * face, -face, z)] for z in (z0, z1)], **look)


def _cell(name, flip=False):
    left, top, wide, tall = (v / SHEET for v in CELLS[name])
    u0, u1 = (left + wide, left) if flip else (left, left + wide)
    return u0, 1 - top - tall, u1, 1 - top


def carved(m, name="arms", x=0., z=0., w=.6, h=None, y=0., bulge=0., flip=False, stuff="atlas_relief", tint="stone"):
    """One carving on a wall, its middle at x, z. name: arms, shell, mask, acanthus, husk, rose, volute, swag. bulge swells its middle forward."""
    u0, v0, u1, v1 = _cell(name, flip)
    h = h or w * CELLS[name][3] / CELLS[name][2]
    s = np.linspace(0, 1, 6 if bulge else 2)
    a, b = np.meshgrid(s, s)
    net = np.stack([x + (a - .5) * w, y - bulge * (1 - (2 * a - 1) ** 2) * (1 - (2 * b - 1) ** 2) - .003, z + (b - .5) * h], -1)
    m.grid(stuff, net, None, np.stack([u0 + (u1 - u0) * a, v0 + (v1 - v0) * b], -1), tint=tint)


def carved_strip(m, name, line, w, side=(1, 0, 0), sag=0., stuff="atlas_relief", tint="stone"):
    """A carving bent along a line of points from its foot to its tip. w is its width, or one for each point; sag draws its edges back."""
    line, side = np.asarray(line, float), np.asarray(side, float)
    u0, v0, u1, v1 = _cell(name)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    back = np.cross(unit(np.gradient(line, axis=0)), side)
    w = np.broadcast_to(np.asarray(w, float), len(line))[:, None]
    net = np.stack([line - side * w / 2 - back * sag, line, line + side * w / 2 - back * sag], 1)
    m.grid(stuff, net, None, [[(u, v0 + (v1 - v0) * r / run[-1]) for u in (u0, (u0 + u1) / 2, u1)] for r in run], tint=tint)


# faces and dirt ---------------------------------------------------------------------------------------------------

def face(m, stuff, x0, z0, x1, z1, y=0., cut=.9, rim=.06, **look):
    """A flat face with corners near its edges and every cut metres, so that shade stays in the corners instead of spreading over all of it."""
    xs, zs = (lines(a, b, cut, (a + rim, b - rim) if b - a > 5 * rim else ()) for a, b in ((x0, x1), (z0, z1)))
    gx, gz = np.meshgrid(xs if x1 - x0 > 1. else [x0, x1], zs)
    m.grid(stuff, np.stack([gx, 0 * gx + y, gz], -1), np.broadcast_to([0., -1, 0], (*gx.shape, 3)), **look)


def sunk(m, x0, z0, x1, z1, edge=.07, deep=.018, y=0., stuff="stone", tint="stone"):
    """A face with a panel sunk in it, or raised when deep is negative. 22 triangles."""
    rings = [np.array([(x0 + i, y + d, z0 + i), (x1 - i, y + d, z0 + i), (x1 - i, y + d, z1 - i), (x0 + i, y + d, z1 - i)]) for i, d in ((0, 0), (edge, 0), (edge + abs(deep), deep))]
    m.quads(stuff, [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for a, b in zip(rings, rings[1:]) for k in range(4)], tint=tint)
    i = edge + abs(deep)
    face(m, stuff, x0 + i, z0 + i, x1 - i, z1 - i, y + deep, tint=tint)


def weep(m, path, z, h, strength=.4, face=0., closed=False, holes=()):
    """Streaks of dirt running down a wall from under a ledge that follows a path. holes (x0, z0, x1, z1) stay clean, x measured along the path from its start; an arch is a
    row of them, as vaults.Span(w, spring).boxes(x) gives it."""
    far = 0.
    for a, b, *_ in legs(path, closed):
        long = float(np.linalg.norm(np.subtract(b, a)))
        with m.along(a, b):
            band(m, "streaks", 0, long, z, h, strength, -face, [(x0 - far, z0, x1 - far, z1) for x0, z0, x1, z1 in holes])
        far += long


def seep(m, x0, x1, z, h, strength=.5, y=0., thin=(True, True), soft=.45):
    """Streaks running down a wall from z that thin out to nothing at their sides, or at the one that thin names, where a plain band would end in a hard edge.

    soft is how far in from a side that reaches, as a share of the width.
    """
    x, slide = x0 + (x1 - x0) * np.array([0, soft, 1 - soft, 1]), m.rnd()
    net = np.array([[(u, y - CLEAR, v) for u in x] for v in (z - h, z)])
    uv = np.array([[(slide + u / h / 4, v) for u in x] for v in (STREAKS[0] + .004, STREAKS[1] - .004)])
    m.grid("atlas_grime", net, None, uv, fade=np.tile([not thin[0], 1, 1, not thin[1]], 2) * strength)
