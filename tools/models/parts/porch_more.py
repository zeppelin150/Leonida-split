"""More for porches and galleries: floors and ceilings of any outline, better rails, screened bays, what fills the corners under a beam, clustered columns,
and the ways up from the yard. The plain porch is in porch.py, light versions for whole streets are in arcades.py.

What stands between two posts runs from a to b like porch.rail, (x, y) or (x, y, z), with its face to the right of that way, as a wall has.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import Model, unit
from shop.outline import circle, lines, oblong, wound
from shop.solids import beam, box, lathe, plate, post, sweep, tube

from . import porch
from .mouldings import blocks

# floors and ceilings ------------------------------------------------------------------------------------------------


def _shape(outline):
    """An outline as corners, counter-clockwise; x0, y0, x1, y1 will do for a rectangle."""
    q = np.asarray(outline, float)
    if q.ndim == 1:
        x0, y0, x1, y1 = q
        q = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return wound(q)


def _between(q, a, b):
    """What lies between x = a and x = b of any outline, hollows and all, in four-cornered pieces, each counter-clockwise from its lower left."""
    r, out = np.roll(q, -1, 0), []
    stops = [a, *sorted({x for x in q[:, 0].tolist() if a + 1e-5 < x < b - 1e-5}), b]
    for u, v in zip(stops, stops[1:]):
        over = (np.minimum(q[:, 0], r[:, 0]) < (u + v) / 2) & (np.maximum(q[:, 0], r[:, 0]) > (u + v) / 2)
        p, way = q[over], (r - q)[over]
        y = lambda x: p[:, 1] + way[:, 1] * (x - p[:, 0]) / way[:, 0]
        order = np.argsort(y((u + v) / 2))
        left, right = y(u)[order], y(v)[order]
        out += [[(u, left[k]), (v, right[k]), (v, right[k + 1]), (u, left[k + 1])] for k in range(0, len(order) - 1, 2)]
    return out


def decking(m, outline, z=0., wide=.14, turn=0., tint=None, stuff="dock", soft=0., rim=.19, bare=(), flip=False, long=3.4, vary=.08, walked=(), reach=.4):
    """Floor boards over any outline, cut off at its edge, with dark gaps between them and a board round the rim. 10 to 30 triangles a square metre, with soft edges 50.

    outline is a list of (x, y), or x0, y0, x1, y1. The boards lie along y, or turned so many degrees. soft rounds their edges off by so much, .008 for fine narrow
    ones that one stands on. rim is how deep the board round the edge is, 0 for none; bare are the sides that lie against a wall and have none, counted from 0 as
    the outline gives them (of a rectangle 0 is the one at y0, 1 at x1, 2 at y1, 3 at x0).
    flip lays them overhead, to be seen from below: decking(m, outline, z, .1, tint="haint", stuff="paint", flip=True).
    walked is the way people take over a painted floor, [(x, y), ...], or the one spot where they stand: there their feet have had the paint off the boards, as far as
    reach to either side. 6 triangles a patch, about 80 from the steps to the door."""
    q, way, spin = _shape(outline), -1 if flip else 1, math.radians(turn)
    flat = q @ np.array([(math.cos(spin), -math.sin(spin)), (math.sin(spin), math.cos(spin))])
    x0, x1 = flat[:, 0].min(), flat[:, 0].max()
    n = max(1, round((x1 - x0) / wide))
    step = (x1 - x0) / n
    with m.at(0, 0, z, turn=turn):
        faces, tones = [], []
        for k in range(n):
            _board(m, flat, x0 + k * step + .003, x0 + (k + 1) * step - .003, soft, long, faces, tones, vary)
        f = np.concatenate(faces)[:, ::way]
        m.quads(stuff, f * (1, 1, way), f[..., 1::-1] + np.repeat(m.dice.uniform(0, 5, (len(f), 2)), 4, 0).reshape(-1, 4, 2), tint=np.repeat(light(tint) * np.array(tones)[:, None], 4, 0))
        for deep, face in ((.02, way), (.036, -way))[:1 if flip else 2]:       # the dark under the gaps, and what one sees from the other side
            sheet = np.array(_between(flat, x0, x1))[:, ::face]
            m.quads("dark", np.insert(sheet, 2, -deep * way, 2), sheet, tint="#8a8078")
        if len(walked):
            path = np.vstack([walked, np.atleast_2d(walked)[-1:]]).astype(float)[:, :2] @ np.array([(math.cos(spin), -math.sin(spin)), (math.sin(spin), math.cos(spin))])
            for k in range(n):
                _trodden(m, flat, path, x0 + k * step + .003, x0 + (k + 1) * step - .003, reach, soft)
    if rim and not flip:
        _rim(m, np.insert(q, 2, z, 1), rim, _sides(outline, q, bare), stuff, tint)


def _board(m, flat, a, b, soft, long, faces, tones, vary):
    """One row of boards, sawn off at the outline: a single one, or two and more where it is long, with a joint between them."""
    low, high = flat[:, 1].min(), flat[:, 1].max()
    joints = lines(low, high, long)[1:-1] + m.dice.uniform(-.3, .3, len(lines(low, high, long)) - 2) * long if high - low > long * 1.3 else ()
    across, lift = ([a, a + soft, b - soft, b] if soft else [a, b]), m.dice.normal(0, .0012)
    sinks = [-2 * soft, 0, 0, -2 * soft] if soft else [0, 0]
    for start, end in zip([low - 1, *joints], [*joints, high + 1]):
        tone = max(.3, 1 + m.dice.normal(0, vary))
        for u, v in zip(across, across[1:]):
            q = np.array(_between(flat, u, v)).reshape(-1, 4, 2)
            y = np.clip(q[..., 1], start + .002, end - .002)
            q = np.stack([q[..., 0], y, lift + np.interp(q[..., 0], across, sinks)], -1)[np.ptp(y, axis=1) > 1e-4]
            faces.append(q)
            tones += [tone] * len(q)


def _trodden(m, flat, path, a, b, reach, soft):
    """Bare wood on the board between x = a and b, in one stretch or several, wherever it comes near to the way people walk."""
    c = (a + b) / 2
    for (x0, p), (x1, q), (_, r), (_, s) in _between(flat, a, b):
        y = np.arange(max(p, q) + .02, min(r, s) - .02, .05)
        near = np.pad(_off(path, c, y) < reach * m.rnd(.4, 1.1), 1)
        for low, high in np.flatnonzero(np.diff(near.astype(int))).reshape(-1, 2):
            low, high = y[low], y[high - 1]
            parts = max(1, round((high - low) / 1.2))
            for k in range(parts):
                u, v = (low + (high - low) * (k + e) / parts for e in (m.rnd(0, .22), m.rnd(.78, 1)))
                if v - u > .09:
                    _bare(m, (x0 + x1) / 2, max(.002, (x1 - x0) / 2 - .003 - soft), u, v)


def _off(path, x, y):
    """How far the points x, y are from a path."""
    a, way, q = path[:-1], np.diff(path, axis=0), np.column_stack([np.full(len(y), x), y])[:, None]
    t = np.clip(((q - a) * way).sum(-1) / np.maximum((way * way).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(a + way * t[..., None] - q, axis=-1).min(1) if len(y) else np.zeros(0)


def _bare(m, x, half, u, v):
    """A stretch of a board along y whose paint has gone, its two ends ragged."""
    y, much = u + (v - u) * np.array([0, .25, .75, 1]), m.dice.uniform(.56, .84, (2, 2))
    net = np.stack([np.stack([np.full(4, x + s * half), y, np.full(4, .005)], -1) for s in (1, -1)])
    uv = np.stack([np.stack([y, np.full(4, w)], -1) for w in (0, 2 * half)]) + m.dice.uniform(0, 5, 2)
    m.grid("chips", net, uv=uv, fade=np.pad(much, ((0, 0), (1, 1)), constant_values=.4).ravel())


def _sides(outline, q, bare):
    """The same sides in the outline q, whose corners may have been put the other way round."""
    same, n = np.ndim(outline[0]) == 0 or np.allclose(q[0], outline[0]), len(q)
    return {k if same else (n - 2 - k) % n for k in bare}


def _rim(m, path, deep, bare, stuff, tint):
    """A board on edge round a floor, mitred at the corners, along every side that is not bare."""
    shape, n = [(0, -deep), (.028, -deep), (.028, -.007), (.021, 0), (0, 0)], len(path)
    if not bare:
        return sweep(m, stuff, shape, path, closed=True, tint=tint, vary=.05)
    for k in range(n):
        if k not in bare and (k - 1) % n in bare:                              # a run of sides starts here
            end = next(j for j in range(k, k + n) if (j + 1) % n in bare)
            sweep(m, stuff, shape, [path[j % n] for j in range(k, end + 2)], tint=tint, vary=.05)
    return None


def ceiling(m, outline, z=2.7, gap=.6, batten=.05, tint="haint", stuff="paint", trim=None, turn=0.):
    """Boards under a porch roof with battens over their joints, in the pale blue that is said to keep wasps and ghosts away. 7 triangles a square metre.
    outline is a list of (x, y), or x0, y0, x1, y1. The battens lie along y, or turned so many degrees, gap apart; trim is another paint for them.
    """
    q, spin = _shape(outline), math.radians(turn)
    flat = q @ np.array([(math.cos(spin), -math.sin(spin)), (math.sin(spin), math.cos(spin))])
    x0, x1 = flat[:, 0].min(), flat[:, 0].max()
    n = max(1, round((x1 - x0) / gap))
    with m.at(0, 0, z, turn=turn):
        m.quads("bare", [[(x, y + s, .001) for (x, y), s in zip(f, (.012, .012, -.012, -.012))] for f in _between(flat, x0 + .012, x1 - .012)], tint="#4a453f")          # its back, seen between the boards of a floor above
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
            f = np.array(_between(flat, a, b))[:, ::-1]
            m.quads(stuff, np.insert(f, 2, 0, 2), f[..., ::-1] + m.dice.uniform(0, 5, 2), tint=tint, vary=.04)
            for (u, p), (v, q), (_, r), (_, s) in _between(flat, a - batten / 2, a + batten / 2) if k else ():          # in strips, where a corner of the outline lies over it
                mid = (u + v) / 2
                beam(m, stuff, (mid, max(p, q), -.007), (mid, min(r, s), -.007), max(v - u, .001), .014, bevel=0, cut=3., hide="t", tint=trim or tint, vary=.05)


# rails --------------------------------------------------------------------------------------------------------------

FAT = np.array([(.8, 0), (.8, .1), (.46, .16), (1, .36), (.53, .7), (.78, .78), (.47, .84), (.83, .9), (.83, 1)])          # a fat baluster: how thick, how high


def _ends(a, b, z):
    """Both ends of a rail as x, y, z: z is for those who only gave x, y."""
    return [np.array([*p, z][:3], float) for p in (a, b)]


def balusters(m, a, b, high=.92, gap=.195, r=.036, tint="white", top=None, z=0., lost=(), plain=False):
    """A porch rail on fat turned balusters from a to b, under a moulded handrail. 500 triangles a metre, plain 330. gap is from one to the next, and lost are the
    numbers of those that have gone. porch.rail(style="turned") has slender ones, arcades.balusters stone ones."""
    (a, b), h = _ends(a, b, z), high - .215
    for lift, wide, t in ((high - .02, .105, .04), (high - .065, .062, .05), (.1, .07, .05)):
        beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), wide, t, bevel=.007, cut=3., tint=(top if lift > high - .03 else None) or tint, vary=.02)
    kit, shape = Model("baluster", 3), FAT[[0, 2, 3, 4, 5, 8]] if plain else FAT
    lathe(kit, "gloss", shape * (r, h + .004), seg=6, limit=70, upright=True, tint=tint)
    n = max(1, round(math.dist(a, b) / gap))
    m.place(kit, [a + (b - a) * (k + .5) / n + (0, 0, .123) for k in range(n) if k not in lost], vary=.03)


# What shows between the boards of an openwork rail, from the foot up: how high, and how far into the boards it is cut, both from 0 to 1.
FIGURES = dict(diamonds=[(0, 0), (1 / 6, .72), (1 / 3, 0), (.5, .72), (2 / 3, 0), (5 / 6, .72), (1, 0)], bottles=[(0, 0), (.13, 0), (.15, .68), (.47, .68), (.6, .22), (.85, .22), (.87, 0), (1, 0)],
               drops=[(0, 0), (.14, 0), (.19, .5), (.3, .74), (.42, .6), (.58, .3), (.8, 0), (1, 0)], lozenge=[(0, 0), (.16, 0), (.5, .76), (.84, 0), (1, 0)],
               spades=[(0, 0), (.16, 0), (.18, .34), (.28, .1), (.4, .74), (.5, .7), (.74, .12), (.8, 0), (1, 0)])


def openwork(m, a, b, figure="diamonds", high=.95, gap=.14, tint="white", top=None, z=0., thick=.022, feet=.8):
    """A rail of boards sawn so that figures stand open between them, under a moulded handrail: lozenge (270 triangles a metre), diamonds (380), bottles,
    drops (440), spades (500). Its lower rail is on small feet, one every so many metres, 0 for none."""
    (a, b), foot = _ends(a, b, z), .11 if feet else .06
    long = math.dist(a, b)
    for lift, w, t in ((high - .022, .125, .044), (high - .065, .08, .044), (high - .105, .05, .04), (foot + .035, .085, .07)):
        beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), w, t, bevel=.008, cut=3., tint=(top if w > .1 else None) or tint, vary=.02)
    n = max(1, round(long / gap))
    sunk = abs(b[2] - a[2]) / n / 2                                            # on a slope the boards have to reach further into the rails
    low, tall = foot + .066 - sunk, high - .121 - foot - .066 + 2 * sunk
    half = [((.495 - .5 * cut) * math.dist(a[:2], b[:2]) / n, up * tall) for up, cut in FIGURES[figure]]
    porch.cut_boards(m, [a + (b - a) * (k + .5) / n + (0, 0, low) for k in range(n)], unit(b - a), half, tint, thick)
    for t in np.linspace(.12 / long, 1 - .12 / long, max(2, round(long / feet) + 1)) if feet else ():
        p = a + (b - a) * t
        beam(m, "gloss", p, p + (0, 0, foot + .002), .07, .08, up=unit(b - a), bevel=0, end="none", tint=tint)


def lacerail(m, a, b, style="waves", high=.96, period=.37, tint="black", z=0., plain=False):
    """A rail of wrought iron from a to b. style waves: a bar bent to and fro with a small iron lily in every bend; hoops: round arches that pass through one
    another. 450 triangles a metre, plain 190: waves without lilies, hoops wider apart."""
    a, b = _ends(a, b, z)
    long = math.dist(a[:2], b[:2])
    period = period * 1.6 if plain and style == "hoops" else period
    n = max(1, round(long / period))
    with m.at(*a, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        m.turned = m.turned @ np.array([[1, 0, 0], [0, 1, 0], [(b[2] - a[2]) / long, 0, 1]])          # the bars stand upright on a slope too
        for lift, w, t in ((high, .044, .013), (.07, .034, .011)):
            beam(m, "iron", (0, 0, lift), (long, 0, lift), w, t, bevel=0, cut=3., tint=tint)
        for x in (.008, long - .008):
            beam(m, "iron", (x, 0, 0), (x, 0, high), .016, .022, up=(0, -1, 0), bevel=0, tint=tint)
        (_waves if style == "waves" else _hoops)(m, long, n, high, tint, plain)


LILY = [(.008, 0), (.011, .042), (.046, .04), (.068, .066), (.052, .102), (.02, .084), (.022, .13), (0, .2)]


def _waves(m, long, n, high, tint, plain):
    """Rows of Vs with round corners, and the flowers in them, upside down and right way up."""
    p, r, low, top, t = long / n, .048, .0755, high - .0065, np.radians(np.linspace(0, 90, 3))
    left = np.stack([r * np.sin(t) - p / 2, top - r + r * np.cos(t)], -1)
    foot = np.stack([-r * np.cos(2 * t), low + r - r * np.sin(2 * t)], -1)
    kit, flower = Model("wave", 4), Model("lily", 4)
    sweep(kit, "iron", oblong(.012, .022), [(x, 0, h) for x, h in (*left, *foot, *(left[::-1] * (-1, 1)))], up=(0, -1, 0), smooth=True, tint=tint)
    m.place(kit, [(p * (k + .5), 0, 0) for k in range(n)])
    if plain:
        return
    plate(flower, "iron", [(-x, h) for x, h in LILY[::-1]] + LILY[:-1], .008, y=-.004, limit=30, tint=tint)
    m.place(flower, [(p * k, 0, .078) for k in range(1, n)])
    with m.at(0, 0, high - .006, lean=180):
        m.place(flower, [(-p * (k + .5), 0, 0) for k in range(n)])


def _hoops(m, long, n, high, tint, plain):
    """Arches on tall legs, each of them as wide as two gaps, and a ring of iron low down where two legs cross a third."""
    p, low = long / n / 2, .0755
    t = np.linspace(0, math.pi, 5 if plain else 9)
    kit = Model("hoop", 4)
    bow = [(-p, 0, low), *[(-p * math.cos(s), 0, high - .0065 - p + p * math.sin(s)) for s in t], (p, 0, low)]
    sweep(kit, "iron", oblong(.011, .016), bow, up=(0, -1, 0), smooth=True, caps=False, tint=tint)
    m.place(kit, [(p * (k + 1), .0045 * (-1) ** k, 0) for k in range(2 * n - 1)])


# between the posts --------------------------------------------------------------------------------------------------

def screened(m, a, b, high=2.5, kick=.55, door=None, hinge=1, gap=.95, tint="white", z=0., ends=True):
    """A bay closed with insect mesh in a timber frame, boarded up to kick. 45 triangles a metre, a screen door 150 more.

    door is the paint of a screen door, which takes the last of its panels, or the first if hinge is -1. gap is how wide the panels are, and without ends the bay
    has no uprights at a and b, because posts stand there.
    """
    (a, b), look = _ends(a, b, z), dict(bevel=.004, cut=3., tint=tint)
    wide = math.dist(a[:2], b[:2])
    x = np.linspace(0, wide, max(1, round(wide / gap)) + 1)
    solid = x[-2] if door else wide                                           # up to here it is boarded at the foot
    with m.at(*a, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))), m.at(wide if hinge < 0 else 0, mirror=hinge < 0):
        beam(m, "gloss", (0, 0, high - .035), (wide, 0, high - .035), .06, .07, **look)
        for u in np.clip(x if ends else x[1:-1], .0245, wide - .0245):
            beam(m, "gloss", (u, 0, 0), (u, 0, high - .07), .045, .05, up=(0, 1, 0), end="none", **look)
        if solid:
            _kick(m, .004 * ends, solid - .004 * ends, kick, look)
            _mesh(m, 0, solid, kick, high - .07)
        if door:
            _mesh(m, solid, wide, 0, high - .07)
            _screen_door(m, solid + .04, wide - .04, min(2.05, high - .12), tint, door)


def _mesh(m, x0, x1, z0, z1):
    q = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    m.quads("screen", [[(x, .004, h) for x, h in q]], q, tint="charcoal", fade=.75)


def _kick(m, x0, x1, high, look):
    """Level boards and the rail on them, under the mesh."""
    if not high:
        return
    beam(m, "gloss", (x0, 0, high), (x1, 0, high), .062, .07, **look)
    n = max(1, round((high - .045) / .15))
    step = (high - .045) / n
    for k in range(n):
        beam(m, "paint", (x0, -.006, .012 + (k + .5) * step), (x1, -.006, .012 + (k + .5) * step), .024, step - .003, bevel=0, cut=3., tint=look["tint"], vary=.06)


def _screen_door(m, x0, x1, high, tint, paint):
    """The frame of a screen door and its push bar, worn by hands."""
    beam(m, "gloss", (x0 - .03, 0, high + .03), (x1 + .03, 0, high + .03), .058, .05, bevel=.003, tint=tint)
    for x in (x0 + .04, x1 - .04):
        beam(m, "gloss", (x, 0, .015), (x, 0, high), .08, .032, up=(0, 1, 0), bevel=.003, cut=3., tint=paint)
    for h, tall in ((.13, .23), (1., .1), (high - .05, .1)):
        beam(m, "gloss", (x0 + .07, 0, h), (x1 - .07, 0, h), .028, tall, bevel=0, tint=paint)
    beam(m, "brass", (x0 + .12, -.035, .93), (x0 + .12, -.035, 1.07), .016, .04, up=(0, 1, 0), bevel=.003, tint="gold")


def arch(m, a, b, z, drop=.34, style="flat", tint="white", thick=.045, reach=.7):
    """A board sawn to an arch between two posts, under the beam whose underside is z. 60 triangles, with drops 250 over 2 m.

    style: flat (curved only near the posts, for reach metres), round (one bow from post to post), pointed, or drops (a row of small round teeth along a flat bow).
    """
    (a, b), t = _ends(a, b, z), np.linspace(0, 1, 15)
    long = math.dist(a[:2], b[:2])
    if style == "flat":
        r, q = min(reach, long * .48), np.radians(np.linspace(0, 90, 7))
        bow = np.stack([r * (1 - np.cos(q)), -drop + (drop - .05) * np.sin(q)], -1)
        line = np.concatenate([bow, (bow * (-1, 1) + (long, 0))[::-1]])
    elif style == "drops":
        n = max(3, round(long / .2))
        t = np.linspace(0, 1, 6 * n + 1)
        line = np.stack([t * long, -drop + (drop - .1) * np.sin(np.pi * t) ** .6 - .045 * np.abs(np.sin(np.pi * n * t))], -1)
    else:
        rise = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)) if style == "round" else 1 - np.abs(2 * t - 1) ** 1.6
        line = np.stack([t * long, -drop + (drop - .05) * rise], -1)
    with m.at(*a[:2], z, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        plate(m, "gloss", [*line, (long, .01), (0, .01)], thick, y=-thick / 2, limit=40, tint=tint, vary=.02)


def sunburst(m, x, y, z, turn=0., r=.5, tint="white", rays="teal", half=False, thick=.04):
    """A quarter of a sun in the corner between a post and the beam over it: x, y, z is that corner, and turn the way it reaches, in degrees. 100 triangles, 200 for
    half a sun, which hangs under the middle of a beam or, drawn upside down with m.at(lean=180), stands in a gable."""
    n = 21 if half else 11
    a = np.radians(np.linspace(-180 if half else -90, 0, n))
    edge = r * np.where(np.arange(n) % 2, 1., .9)
    with m.at(x, y, z, turn=turn):
        plate(m, "gloss", [(0, 0), *np.stack([edge * np.cos(a), edge * np.sin(a)], -1)][int(half):], thick, y=-thick / 2, limit=20, tint=tint)
        for t in a[1::2]:
            way = np.array([math.cos(t), 0, math.sin(t)])
            beam(m, "gloss", way * r * .2, way * r * .88, .02, thick + .016, up=(0, -1, 0), bevel=0, taper=2.6, tint=rays or tint)


CORBEL = np.array([(0, 0), (0, -.64), (.045, -.66), (.085, -.62), (.085, -.54), (.11, -.45), (.18, -.37), (.28, -.315), (.38, -.28), (.46, -.235), (.5, -.16), (.49, -.07), (.46, 0)])


def corbel(m, x, y, z, turn=-90., size=1., tint="white", eyes=None, plain=False):
    """A big sawn scroll against a wall, its flat top at z under the eaves, .5 deep and .66 high times size. turn is the way it looks: -90 away from a wall's own
    frame. eyes is a paint for the round boss at each end. 110 triangles, 50 plain."""
    with m.at(x, y, z, turn=turn, size=size):
        plate(m, "gloss", CORBEL, .12, y=-.06, limit=45, tint=tint, vary=.03)
        for r, a, b, n in () if plain else ((.085, .395, -.15, 10), (.058, .045, -.606, 8)):
            plate(m, "gloss", circle(r, n, a, b), .15, y=-.075, limit=50, tint=eyes or tint)


def truss(m, wide, rise, x=0., y=0., z=0., style="king", tint="white", accent=None, drop=.08):
    """The open timbers under the end of a gable, wide from eave to eave and rising rise to the ridge, at y in a wall's own frame. 110 triangles.

    style king: a tie, a post and two struts; sun: rays over the tie (200); spindles: small turned ones between the tie and the roof (170 a metre). drop is how far
    below the line of the roof they end: as much as its rafters or its barge boards are deep.
    """
    k, tie, top = rise / (wide / 2), rise * .34, rise - drop                     # how steep, how high the tie lies, and the point they all look up to
    reach = (top - tie) / k
    with m.at(x, y, z):
        beam(m, "gloss", (-reach - .03, 0, tie), (reach + .03, 0, tie), .08, .11, bevel=.005, cut=3., tint=tint)
        TRUSSES[style](m, k, tie, top, reach, tint, accent or tint)


def _king(m, k, tie, top, reach, tint, accent):
    look = dict(up=(0, 1, 0), bevel=.005, cut=3.)
    beam(m, "gloss", (0, .012, tie - .2), (0, .012, top + .02), .11, .08, tint=accent, **look)
    for s in (-1, 1):
        beam(m, "gloss", (s * .05, 0, tie + .05), (s * reach * .58, 0, top - reach * .52 * k), .07, .065, tint=tint, **look)


def _sun(m, k, tie, top, reach, tint, accent):
    low = tie + .055
    for t in np.radians(np.linspace(0, 180, 12)[1:-1]):
        c, h = math.cos(t), math.sin(t)
        far = (top - low) / (h + abs(c) * k) + .02                             # where this ray meets the roof
        beam(m, "gloss", (c * .1, 0, low + h * .1), (c * far, 0, low + h * far), .03, .04, up=(0, -1, 0), bevel=0, taper=2.2, tint=tint, vary=.04)
    plate(m, "gloss", [(.17 * math.cos(t), low + .17 * math.sin(t)) for t in np.linspace(0, math.pi, 9)], .06, y=-.03, tint=accent)


def _spindled(m, k, tie, top, reach, tint, accent):
    n = max(2, round(2 * reach / .17))
    for u in (np.arange(n) + .5) * 2 * reach / n - reach:
        high = top - abs(u) * k - tie - .04
        if high > .08:
            porch.turned(m, u, 0, tie + .05, high, accent, .02, plain=True)


TRUSSES = dict(king=_king, sun=_sun, spindles=_spindled)


ROWS = {1: [(0, 0)], 2: [(-.5, 0), (.5, 0)], 3: [(-1, 0), (0, 0), (1, 0)], 4: [(-.5, .5), (.5, .5), (-.5, -.5)]}


def group(m, x, y, z, top, count=2, turn=0., foot=.98, wide=.25, tint="white", base=None, face=None, r=.066, plain=False):
    """Slender turned columns on one panelled pedestal, from a floor at z up to a beam at top: one, two or three in a row, or a corner of three (count=4). 550 triangles
    for two, 320 plain. tint is for the columns, base for the pedestal and the block on their heads, face for its cap and panels; foot is how high it is."""
    w, d, h = (wide, wide, top - z) if count == 4 else (wide * max(count, 1.2) / 2, wide * .56, top - z)
    with m.at(x, y, z, turn=turn):
        _pedestal(m, w, d, h, foot, base or tint, face or tint, 0 if plain else .008)
        for a, b in ROWS[count]:
            _slender(m, a * wide, b * wide, foot, h - .078, r, tint, 8 if plain else 11)


def _pedestal(m, w, d, h, foot, base, face, soft):
    """The panelled block under a group of columns, and the one on their heads."""
    box(m, "gloss", (-w, -d, .1), (w, d, foot - .06), bevel=soft, hide="t", tint=base)
    for out, a, b, paint in ((.03, 0, .12, base), (.035, foot - .06, foot, face), (0, h - .08, h, base)):
        box(m, "gloss", (-w - out, -d - out, a), (w + out, d + out, b), bevel=soft, tint=paint)
    for s, back in ((-1, "f"), (1, "k")):
        box(m, "gloss", (-w + .05, s * d - .012, .19), (w - .05, s * d + .012, foot - .13), bevel=0, hide=back, tint=face)


def _slender(m, x, y, z0, z1, r, tint, seg):
    """One turned column with a ring at its foot and one under its head."""
    h = z1 - z0
    lathe(m, "gloss", [(r * 1.4, 0), (r * 1.4, .035), (r * 1.08, .07), (r, .1), (r, h * .4), (r * .82, h - .17), (r * 1.12, h - .145), (r * .84, h - .12), (r * 1.25, h)],
          x, y, z0, seg, limit=46, upright=True, tint=tint, vary=.02)


# ways up ------------------------------------------------------------------------------------------------------------

STYLES = {True: "picket", False: None}


def stoop(m, x=0., y=0., rise=.86, turn=0., wide=1.3, deep=1., side=0, rails=None, tint=None, stuff="dock", posts="grey", rail_tint="white", low=-.3):
    """The landing at a back door and the steps down from it. 800 triangles, with rails 1,700. In a wall's own frame: x, y is the middle of the door's foot at the ground,
    rise how high its floor is, and it comes out towards -y. side sends the steps along the wall, 1 to the right and -1 to the left, where there is no room to come
    straight out. rails puts a rail on the open sides: a style of porch.rail, or True for pickets."""
    with m.at(x, y, 0, turn=turn):
        porch.deck(m, -wide / 2, -deep, wide / 2, -.01, rise, run="x", stuff=stuff, tint=tint, age=.8)
        down = dict(w=deep - .04, x=side * wide / 2, y=-deep / 2, turn=-90 * side) if side else dict(w=wide - .04, x=0, y=-deep, turn=180)
        porch.steps(m, rise=rise, stuff=stuff, tint=tint, rails=STYLES.get(rails, rails), rail_tint=rail_tint, **down)
        top, paint = (rise + .98, rail_tint) if rails else (rise - .17, posts)
        for s in (-1, 1):
            porch.column(m, s * (wide / 2 - .07), .08 - deep, low, top, "square", .09, tint=paint)
        if rails:
            _stoop_rails(m, wide / 2 - .07, .08 - deep, rise, side, rail_tint, STYLES.get(rails, rails))


def _stoop_rails(m, out, front, rise, side, tint, style):
    """Rails on the sides of a landing from which no steps go down."""
    for s in (-1, 1):
        porch.plate_cap(m, s * out, front, rise + .98, .09, tint)
        if s != side:
            porch.rail(m, (s * out, front + .045, rise), (s * out, -.03, rise), style, tint=tint)
    if side:
        porch.rail(m, (.045 - out, front, rise), (out - .045, front, rise), style, tint=tint)


def ramp(m, a, b, wide=1.2, rails=False, tint=None, stuff="dock", rail_tint="white"):
    """Boards from a floor's edge at a down to the ground at b, both (x, y, z) in the middle of its ends, for wheelchairs and hand trucks. 100 triangles a metre, with
    rails 380."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, flat = math.dist(a, b), math.dist(a[:2], b[:2])
    with m.at(*a, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))):
        way = np.array([flat, 0, b[2] - a[2]]) / long
        up = np.array([-way[2], 0, way[0]])
        n = max(1, round(long / .145))
        for t in (np.arange(n) + .5) * long / n:
            c = way * t - up * .018
            beam(m, stuff, c + (0, -wide / 2, 0), c + (0, wide / 2, 0), long / n - .006, .036, up=up, bevel=0, cut=3., tint=tint, vary=.08)
        for s in (-1, 1):
            side = np.array([0, s * (wide / 2 - .05), 0])
            beam(m, stuff, side - up * .11, side - up * .11 + way * (long - .1), .05, .15, up=up, bevel=0, cut=3., tint=tint, vary=.05)
            _ramp_posts(m, side, way, long, b[2] - a[2], rails, rail_tint if rails else tint, "gloss" if rails else stuff)


def _ramp_posts(m, side, way, long, fall, rails, tint, stuff):
    """What one side of a ramp stands on, a post every 2.2 m, and the rail between them."""
    spots = [side + way * t for t in np.linspace(.045, long - .045, max(2, round(long / 2.2) + 1))]
    for p in spots:
        if rails or p[2] - fall > .25:                                         # near the ground the boards need nothing to stand on
            post(m, stuff, p[0], p[1], fall - .35, p[2] + 1. if rails else p[2] - .03, .09, bevel=.006, cut=3., tint=tint, vary=.03)
    for p, q in zip(spots, spots[1:]) if rails else ():
        porch.rail(m, p + way * .045, q - way * .045, tint=tint)


def stair(m, x, top, tint="white", tread=None, wide=.95, deep=1.3, going=.24, riser=.19, low=-.4, side=1, stuff="dock"):
    """The way up to a door on an upper floor, in the wall's own frame: a landing about x with its floor at top, held by two posts, and a flight going down from it along
    the wall, to the right, or to the left if side is -1. 1,200 triangles for 3 m."""
    with m.at(x, 0, 0, mirror=side < 0):
        porch.deck(m, -deep / 2, -wide, deep / 2, -.02, top, run="y", stuff=stuff, tint=tread, age=.5)
        for u in (.05 - deep / 2, deep / 2 - .05):
            post(m, "gloss", u, .05 - wide, low, top + .98, .108, .124, bevel=.006, cut=3., tint=tint)
            beam(m, "gloss", (u, .05 - wide, top - .75), (u, -.02, top - .2), .06, .07, up=(1, 0, 0), bevel=0, cut=3., tint=tint)
        porch.rail(m, (.05 - deep / 2, -.03, top), (.05 - deep / 2, .1 - wide, top), tint=tint)
        porch.rail(m, (.1 - deep / 2, .05 - wide, top), (deep / 2 - .1, .05 - wide, top), tint=tint)
        _flight(m, deep / 2, top, wide, going, riser, tint, tread, stuff)


def _flight(m, x0, top, wide, going, riser, tint, tread, stuff):
    """Open treads between two strings, down to the right from x0, with a newel and a rail on the outer side."""
    n = math.ceil(top / riser - 1e-6)
    drop, y, end = top / n, .05 - wide, x0 + (n - 1) * going
    for k in range(1, n):
        at = (x0 + (k - .5) * going, top - k * drop - .018)
        beam(m, stuff, (at[0], -wide, at[1]), (at[0], -.03, at[1]), going + .025, .036, up=(0, 0, 1), bevel=0, cut=3., tint=tread, vary=.08)
    for s in (y, -.07):
        beam(m, "gloss", (x0 - .02, s, top - .2), (end + going * .4, s, drop * .4 - .2), .045, .25, up=(0, 0, 1), bevel=.004, cut=3., tint=tint)
    newel = end - going * .5
    post(m, "gloss", newel, y, -.1, drop + 1., .108, bevel=.006, cut=3., tint=tint), porch.plate_cap(m, newel, y, drop + 1., .1, tint)
    a, b = np.array([x0 - .05, y, top + .93]), np.array([newel, y, drop + .93])
    beam(m, "gloss", a, b, .085, .045, up=(0, 0, 1), bevel=.006, cut=3., tint=tint)
    for k in range(1, n - 1):
        u = x0 + (k - .5) * going
        beam(m, "gloss", (u, y, top - k * drop), (u, y, a[2] + (b[2] - a[2]) * (u - a[0]) / (b[0] - a[0])), .032, .032, up=(0, 1, 0), bevel=0, end="none", cut=3., tint=tint)
