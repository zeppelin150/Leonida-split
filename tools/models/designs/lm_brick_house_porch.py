"""The porch of the Old Costume House: what it stands on, its arcades on fat square piers, the clustered columns and the grand steps in front, its floor and ceiling."""
import math

import numpy as np

from parts.arcades import bays, between
from parts.mouldings import carved, frieze, moulding, sunk
from parts.stone import steps
from parts.wear import band, stain
from shop.outline import creased, fill, grow
from shop.solids import beam, box, extrude, floor

from .lm_brick_plan import BB, BF, BX, CEILING, CLAY, CORNER, DEEP, FLOOR, GRANITE, LANDING, PB, PF, PIER, PLATE, PX, RAIL, SAND, SPRING, VF, VX
from .lm_brick_work import Round, block, bloom, face, gaps, prism, slab, up, wall

FOOT = [(.6, 0), (1, 0), (1, .3), (.35, .5), (.35, .72), (0, 1)]                     # where a pier draws in above the parapet
CAP = [(0, 0), (.45, 0), (.16, .17), (.28, .62), (.62, .74), (1, .84), (1, 1), (0, 1)]
OUTER = [(PX, PF), (VX, PF), (VX, VF), (-VX, VF), (-VX, PF), (-PX, PF), (-PX, PB), (PX, PB)]                     # all of it, seen from above
TREAD, RISER = .3, .17


def porch(m):
    foundations(m)
    fronts(m)
    corners(m)
    decks(m)
    clusters(m)
    grand_steps(m)


# the arcades -------------------------------------------------------------------------------------------------------

def fronts(m):
    """Four stretches of arcade: two beside the pavilion, one each side, and the long one at the back. In each (left end, right end, openings, those without a parapet)."""
    near = [(CORNER, 2.8), (3.58, 6.08), (6.86, 8.41)]                     # narrow, wide, narrow
    long = PX - VX
    deep = PF - PB
    arcade(m, (PX, PF), (VX, PF), near, (), .98, ends=(1, 0))
    arcade(m, (-VX, PF), (-PX, PF), [(long - b, long - a) for a, b in near[::-1]], (), .98, ends=(0, 1))
    five, ten = bays(deep, [1] * 5, PIER, CORNER), bays(2 * PX, [1] * 10, PIER, CORNER)
    arcade(m, (-PX, PF), (-PX, PB), five, (2,))
    arcade(m, (PX, PB), (PX, PF), five, (2,))
    arcade(m, (-PX, PB), (PX, PB), ten, (7,))


def arcade(m, a, b, openings, clear=(), rise=None, ends=(1, 1)):
    """A wall on arches from a to b, left to right from outside. clear names the bays one can walk through; ends says at which ends a corner pier stands apart."""
    long = math.dist(a, b)
    units = [((p + q) / 2, SPRING, Round(q - p, rise or (q - p) / 2, rise, ((.31, 0.),), (.07, .055, True), DEEP, 12, None, CLAY)) for p, q in openings]
    with m.along(a, b):
        wall(m, CLAY, slab(long, SPRING, PLATE + .04), units)
        for x, z, u in units:
            with m.at(x, 0, z):
                u.back(m, (x, z))
        x0, x1 = DEEP * ends[0], long - DEEP * ends[1]
        face(m, CLAY, slab(x1 - x0, SPRING, CEILING + .02, x0), [(x - u.w / 2, z, x + u.w / 2, z + u.h) for x, z, u in units], DEEP, flip=True)
        standing(m, between(long, openings), ends)
        for k, (p, q) in enumerate(openings):
            if k not in clear:
                parapet(m, p, q)
        moulding(m, [(0, 0), (long, 0)], "band", up(93.5), up(1.2), .035, joint=0, tint=CLAY.trim)
        band(m, "streaks", .02, long - .02, up(93.5), .8, .5)


def standing(m, piers, ends):
    """The piers of an arcade and the leaves over them, where two arches meet."""
    for k, (p, q) in enumerate(piers):
        if ends[0] <= k < len(piers) - ends[1]:
            pier(m, [(p, 0), (q, 0), (q, DEEP), (p, DEEP)])
        if 0 < k < len(piers) - 1:
            carved(m, "acanthus", (p + q) / 2, SPRING + .13, .2, y=-.06, bulge=.05, tint=CLAY.trim)


def pier(m, ring):
    """A square pier: broad as high as the parapet, drawn in above it, and a cap with leaves under the arches."""
    ring, high = np.asarray(ring, float), up(5)
    prism(m, CLAY, grow(ring, .045), FLOOR, RAIL + .02)
    prism(m, CLAY, ring, RAIL, SPRING - high + .01)
    moulding(m, ring, FOOT, RAIL - .01, up(2), .06, True, joint=0, tint=CLAY.trim)
    moulding(m, ring, CAP, SPRING - high, high, .1, True, joint=0, tint=CLAY.trim)
    frieze(m, ring, "leaf", SPRING - high * .82, SPRING - high * .4, .034, True, tint=CLAY.trim)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        with m.along(a, b):
            band(m, "splash", 0, math.dist(a, b), FLOOR, .5, .35, -.045)


def corners(m):
    """The four corner piers stand in two walls at once, so they are drawn as one piece."""
    for sx, sy, y in ((1, 1, PF), (-1, 1, PF), (-1, -1, PB), (1, -1, PB)):
        angle = [(0, 0), (-CORNER, 0), (-CORNER, -DEEP), (-DEEP, -DEEP), (-DEEP, -CORNER), (0, -CORNER)]
        ring = [(sx * (PX + p), y + sy * q) for p, q in angle]
        pier(m, ring if sx * sy > 0 else ring[::-1])


def parapet(m, x0, x1, y=.09, thick=.27):
    """Between two piers: a panel of red clay with a vine on it, slots along the floor for the rain, and a broad cap of brown stone to lean on."""
    look, low = dict(tint=CLAY.trim), FLOOR + up(2)
    sunk(m, x0, low, x1, RAIL - .1, .06, .02, y, **look)
    inner = (x0 + .1, x1 - .1)
    frieze(m, [(inner[0], y + .016), (inner[1], y + .016)], "vine", low + .1, RAIL - .2, tint=CLAY.trim)
    face(m, CLAY, slab(x1 - x0, FLOOR, low, x0), y=y)
    count = max(2, round((x1 - x0) / .36))
    at = x0 + (np.arange(count) + .5) * (x1 - x0) / count
    m.quads("dark", [[(x + a, y - .004, FLOOR + b) for a, b in ((-.05, .02), (.05, .02), (.05, .1), (-.05, .1))] for x in at], tint=(.1, .08, .07))
    face(m, CLAY, slab(x1 - x0, FLOOR, RAIL - .08, x0), y=y + thick, flip=True)
    box(m, "stone", (x0, .02, RAIL - .1), (x1, .45, RAIL + .03), bevel=.02, hide="lr", tint=SAND)
    if m.chance(.5):
        stain(m, "drip", m.rnd(x0 + .3, x1 - .3), RAIL - .1, .4, .6, m.rnd(.3, .6), y)


# under it -----------------------------------------------------------------------------------------------------------

def foundations(m, top=.3):
    """A brick basement between two courses of pale stone."""
    low = up(-9)
    for a, b in zip(OUTER, OUTER[1:] + OUTER[:1]):
        with m.along(a, b):
            long = math.dist(a, b)
            vents = _vents(a, b, long)
            wall(m, CLAY, slab(long, low if a[1] == VF == b[1] else 0., FLOOR - .1), vents)
            band(m, "splash", 0, long, top, .6, .6, holes=gaps(vents)), band(m, "streaks", 0, long, FLOOR - up(3), .7, .4, holes=gaps(vents))
            salt(m, long, [x for x, *_ in vents])
    moulding(m, OUTER, [(1, 0), (1, .74), (.3, 1), (0, 1)], low, top - low, .11, True, joint=2.2, tint=GRANITE)
    moulding(m, OUTER, [(0, 0), (.45, 0), (.85, .3), (1, .3), (1, 1), (-1.1, 1)], FLOOR - up(3), up(3), .09, True, joint=2.2, tint=GRANITE)          # its top runs back under the parapets


def salt(m, long, vents):
    """What the damp has brought out of the basement: white patches that climb from the granite between the vents, and some that run down from the course above."""
    stops = [0, *vents, long]
    for a, b in zip(stops, stops[1:]):
        wide = b - a - (1.5 if 0 < a and b < long else .9)
        if wide > .6 and m.chance(.75):
            bloom(m, CLAY, (a + b) / 2, .3, wide * m.rnd(.7, 1), m.rnd(.5, 1.1), m.rnd(.45, .8))
        if b - a > 1.5 and m.chance(.5):
            bloom(m, CLAY, m.rnd(a + .7, b - .7), FLOOR - up(3), m.rnd(.8, 1.3), -m.rnd(.25, .42), m.rnd(.4, .7))


def _vents(a, b, long):
    """Low arched openings behind iron bars, one to three metres of wall, but none where steps stand before it."""
    count = 0 if a[1] == VF == b[1] or long < 3 else round(long / 3.1)
    spots = [long * (k + .5) / count for k in range(count)]
    if a[0] == b[0] and abs(a[0]) == PX:
        spots = [x for x in spots if abs(x - long / 2) > 1.9]
    return [(x, up(8), Round(1.05, up(7), .26, ((.2, 0.),), None, .22, 8, _bars, CLAY)) for x in spots]


def _bars(m, u):
    m.quads("dark", [[(-u.w / 2, u.deep, 0), (u.w / 2, u.deep, 0), (u.w / 2, u.deep, u.h), (-u.w / 2, u.deep, u.h)]], tint=(.12, .11, .1))
    for x in np.linspace(-u.w / 2, u.w / 2, 7)[1:-1]:
        beam(m, "iron", (x, .1, 0), (x, .1, u.h), .018, .018, bevel=0, end="none", tint="charcoal")
    beam(m, "iron", (-u.w / 2, .1, .22), (u.w / 2, .1, .22), .035, .012, up=(0, -1, 0), bevel=0, end="none", tint="charcoal")


# what one walks on, and what is overhead ------------------------------------------------------------------------------

def decks(m):
    """Red tiles with an edge of granite, and a boarded ceiling with a beam at every pier."""
    rooms = [(-PX + .1, PB + .1, PX - .1, BB), (-PX + .1, BB, -BX, PF - .1), (BX, BB, PX - .1, PF - .1), (-BX, BF, BX, PF - .1), (-VX, PF - .1, VX, VF)]
    for x0, y0, x1, y1 in rooms:
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        floor(m, "saltillo", q, FLOOR + .004, cut=1.6, tint="#d8b3a2")
        floor(m, "paint", q, CEILING, cut=2., flip=True, tint="#d9ccb0")
    m.quads("saltillo", [[(VX, VF, FLOOR - .03), (-VX, VF, FLOOR - .03), (-VX, VF, FLOOR + .004), (VX, VF, FLOOR + .004)]], tint="#c9a494")          # the edge over the steps
    look = dict(bevel=.0, cut=9., hide="t", tint="#c9b893")
    for x in np.linspace(-BX, BX, 9):
        beam(m, "paint", (x, PB + DEEP, CEILING - .08), (x, BB, CEILING - .08), .16, .16, **look)
        if abs(x) > VX:
            beam(m, "paint", (x, BF, CEILING - .08), (x, PF - DEEP, CEILING - .08), .16, .16, **look)
    for s in (-1, 1):
        for y in np.linspace(PB + CORNER, PF - CORNER, 6):
            beam(m, "paint", (s * (BX + .081), y, CEILING - .08), (s * (PX - DEEP), y, CEILING - .08), .16, .16, **look)


# the front -------------------------------------------------------------------------------------------------------------

def clusters(m):
    """What the great arches stand on: bunches of short round columns on blocks of pale stone that come down through the steps, half a bunch at either end."""
    deep = DEEP + .12
    with m.along((VX, VF), (-VX, VF)):
        for s in (-1, 1):
            bunch(m, VX + s * 2.175, deep / 2, 1.12, deep - .04, 1.36, .2)
        for s in (-1, 1):
            x = VX + s * (VX - .42)
            block(m, CLAY, (x - .42, 0, FLOOR), (x + .42, deep, SPRING), "kfr" if s < 0 else "kfl")          # its outer side belongs to the wall round the corner
            bunch(m, x - s * .42, deep / 2, .5, deep - .04, .7, .25)


def bunch(m, x, y, wide, deep, foot, r=.17):
    top, low = SPRING, FLOOR + .74
    block = lambda grow_, z0, z1, taper=0.: frustum(m, "stone", (x - foot / 2 - grow_, y - .6 - grow_, z0), (x + foot / 2 + grow_, y + .52 + grow_, z1), taper, GRANITE)
    block(.05, FLOOR - .55, FLOOR + .34, .015), block(.03, FLOOR + .34, FLOOR + .56, .0), block(.03, FLOOR + .56, low, .04)
    for s in (-1, 1):
        stain(m, "drip", x + s * foot * .28, FLOOR + .33, .3, .5, m.rnd(.4, .7), y - .652)
    line = bulges(wide, deep, r)
    for grow_, z0, z1, seen in ((.05, low, low + .1, (0, 1)), (.025, low + .1, low + .16, (1,)), (0., low + .16, top - .4, ()), (.03, top - .4, top - .35, (0, 1))):          # seen: its foot, its top
        ring = grow(line, grow_) + (x, y)
        extrude(m, "stone", creased(ring, limit=38), (0, 0, z0), (0, 0, z1), up=(0, 1, 0), cut=.7, end="none", tint=CLAY.trim, vary=.02)
        for top_ in seen:
            lid(m, ring, (z0, z1)[top_], top_)
    square = [(x - wide / 2 - .05, y - deep / 2 - .08), (x + wide / 2 + .05, y - deep / 2 - .08), (x + wide / 2 + .05, y + deep / 2 + .08), (x - wide / 2 - .05, y + deep / 2 + .08)]
    moulding(m, square, [(-.6, 0), (.1, .08), (.16, .12), (.3, .62), (.62, .7), (.62, .78), (1, .84), (1, 1), (0, 1)], top - .36, .36, .1, True, joint=0, tint=CLAY.trim)
    frieze(m, square, "leaf", top - .31, top - .14, .034, True, tint=CLAY.trim)
    m.quads("stone", [[(*p, top) for p in square]], tint=CLAY.trim)          # closed on top, which one sees from the air


def lid(m, ring, z, up):
    """A level face over an outline of any shape, looking up or down."""
    flat, t = fill(ring)
    m.put("stone", np.insert(flat, 2, z, axis=1), t if up else t[:, ::-1], np.repeat([(0., 0, 1 if up else -1)], len(flat), 0), flat, tint=CLAY.trim)


def bulges(wide, deep, r, count=56):
    """The outline of round columns standing close about a block, as points round it."""
    n = max(1, round((wide - 2 * r) / (2.15 * r)) + 1)
    xs = np.linspace(r - wide / 2, wide / 2 - r, n) if n > 1 else [0.]
    spots = [(x, s * (deep / 2 - r * .6)) for x in xs for s in (-1, 1)] + [(s * (wide / 2 - r * .8), 0) for s in (-1, 1)]
    a = np.arange(count) * 2 * np.pi / count
    way = np.stack([np.cos(a), np.sin(a)], -1)
    far = np.full(count, min(wide, deep) * .3)
    for c in spots:
        along = way @ np.array(c)
        rest = r ** 2 - (np.dot(c, c) - along ** 2)
        far = np.maximum(far, np.where(rest > 0, along + np.sqrt(np.maximum(rest, 0)), 0))
    return way * far[:, None]


def frustum(m, stuff, lo, hi, draw, tint):
    """A block whose sides lean in by so much towards its top."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    a = np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
    b = np.array([(x0 + draw, y0 + draw, z1), (x1 - draw, y0 + draw, z1), (x1 - draw, y1 - draw, z1), (x0 + draw, y1 - draw, z1)])
    m.quads(stuff, [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for k in range(4)] + [b], tint=tint, vary=.03)


def grand_steps(m):
    """Nine steps as wide as the pavilion between two sloping blocks, a landing, and two more to the pavement. At both ends of the house a narrower flight runs straight out."""
    half = VX - .5
    with m.at(0, VF):
        far = flight(m, half, LANDING, .46)
        for k, (reach, z) in enumerate(((far + .62, LANDING), (far + .95, LANDING / 2))):
            box(m, "stone", (-half - .5 - .1 * k, .6, -.6), (half + .5 + .1 * k, reach, z), bevel=.018, cut=1.5, hide="bk", tint=GRANITE)
    for s in (-1, 1):
        with m.at(s * PX, (PF + PB) / 2, 0, turn=-90 * s):
            threshold(m, -1.2, 1.2, -.05), flight(m, 1.2, 0, .3)


def threshold(m, x0, x1, out):
    """The edge of granite where a bay stands open: from under the tiles, which end .1 inside, to the steps, whose top begins at out."""
    m.quads("stone", [[(x, y, FLOOR + .0018) for x, y in ((x0, -.13), (x1, -.13), (x1, out), (x0, out))]], tint=GRANITE)
    m.quads("saltillo", [[(x1, -.1, FLOOR), (x0, -.1, FLOOR), (x0, -.1, FLOOR + .004), (x1, -.1, FLOOR + .004)]], tint="#c9a494")


def flight(m, half, foot, thick):
    """Steps of pale stone down from the porch's floor towards +y, between sloping cheeks. Gives back how far they reach."""
    rise = FLOOR - foot
    count = round(rise / RISER)
    steps(m, 2 * half, rise - .004, TREAD, cheeks=None, riser=RISER, z=foot, turn=180, tint=GRANITE)
    far = .05 + TREAD * (count - 1)
    for s in (-1, 1):
        x0, x1 = sorted((s * (half + .02), s * (half + .02 + thick)))
        with m.along(*(((x1, 0), (x1, far)) if s > 0 else ((x0, far), (x0, 0)))):
            for k in range(3):
                x = m.rnd(.3, .6) * far + k * .2
                stain(m, m.pick(("drip", "moss")), x if s > 0 else far - x, foot + m.rnd(.8, 1.1), .5, m.rnd(.5, .9), m.rnd(.3, .6), -.002)
        end = far + TREAD + .02                                          # past the lowest step, whose ends would be open
        cheek(m, x0, x1, [(-.02, -.05), (end, -.05), (end, foot + .42), (.5, FLOOR + .3), (-.02, FLOOR + .3)])
    return far


def cheek(m, x0, x1, line):
    """A sloping side wall of pale stone; line is its outline from the side, as (y, z), its top standing out over it."""
    p = np.array(line)
    for x, way in ((x0, -1), (x1, 1)):
        q = np.array([(x, y, z) for y, z in p])
        t = [(0, 1, 2), (0, 2, 3), (0, 3, 4)]
        m.put("stone", q, np.array(t)[:, ::way], np.repeat([(way, 0., 0)], 5, 0), p, tint=GRANITE)
    m.quads("stone", [[(x1, *p[1]), (x0, *p[1]), (x0, *p[2]), (x1, *p[2])]], tint=GRANITE)
    top = [(x0 / 2 + x1 / 2, *p[k]) for k in (4, 3, 2)]
    for a, b in zip(top, top[1:]):
        beam(m, "stone", a, b, x1 - x0 + .07, .11, bevel=.02, cut=1.4, tint=GRANITE, vary=.03)
