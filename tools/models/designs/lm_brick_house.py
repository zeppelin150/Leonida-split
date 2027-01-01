"""The Old Costume House above and behind its porch: the walls of the block, the pavilion with its gable, and the gable at the back."""
import math

import numpy as np

from parts.mouldings import carved, frieze, moulding, sunk
from parts.wear import band, stain

from .lm_brick_house_hall import GATE, GATE_SPRING, doorway, front_notices, hall
from .lm_brick_plan import BB, BF, BX, CEILING, CLAY, DEEP, EAVE, FLOOR, HEAD, LEAN, OLIVE, PEAK, PLATE, SAND, SASH, SHOULDER, SILL, SPRING, STRING, VF, VX
from .lm_brick_work import Round, beads, block, bloom, checker, face, mend, sashes, slab, up, wall

PAIR, SINGLE, BIG = 1.5, .95, 1.75          # how wide the windows are: under the porch, upstairs, and in the pavilion
EGGS = [(0, 0), (.4, 0), (.4, .2), (.12, .26), (.3, .68), (1, .78), (1, 1), (0, 1)]          # the string at the foot of the gables
ROOMS = (("shade", (0, .36, 1, 1)), ("shade", (0, .36, 1, 1)), ("shade", (0, .36, 1, 1)), ("shade", (0, 0, 1, 1)), ("blind", (0, 0, 1, 1)))        # a museum keeps the sun out
SHOWN = tuple(("gallery", (a, 0, a + .31, 1)) for a in (0, .2, .47, .69)) + (("sheer", (0, 0, 1, 1)),)          # under the porch there is shade enough to show the pictures


def window(m, w, courses, pairs=1, ring=.23, step=.0, label=(.045, .035, True), lit=ROOMS, steps=8, **how):
    """A sash window under a brick arch: its jambs are so many courses high."""
    how |= shaded(m) if lit is not SHOWN else {}
    room, part = m.pick(lit)
    orders = ((ring, 0.), (step, .09)) if step else ((ring, 0.),)
    return Round(w, up(courses) + w / 2, None, orders, label, .27, steps, sashes(pairs, OLIVE, SASH, room, part, **how), CLAY)


def shaded(m):
    """A blind hangs from the bar under the round light, and not every one has been drawn right down."""
    dim = ("dark", (0, 0, 1, 1))
    return dict(above=dim, below=dim if m.chance(.4) else None)


def walls(m):
    ground_floor(m)
    hall(m)
    block_walls(m)
    pavilion(m)
    back_gable(m)


# the block ---------------------------------------------------------------------------------------------------------

def ground_floor(m):
    """The walls behind the porch: each with its windows and one doorway."""
    deep, wide, cut = BF - BB, 2 * BX, (2.7, BX - 4.35, BX + 4.35, 2 * BX - 2.7)
    porch_wall(m, (BX, BF), (-BX, BF), cut, True)
    porch_wall(m, (-BX, BF), (-BX, BB), (2.1, deep - 2.1))
    porch_wall(m, (-BX, BB), (BX, BB), (1.9, 5.3, 8.6, wide - 8.6, wide - 5.3, wide - 1.9))
    porch_wall(m, (BX, BB), (BX, BF), (2.1, deep - 2.1))


def entrance(front):
    """The public's door, which stands open, or one that is shut and painted brown."""
    wide, fill = (GATE, doorway(True)) if front else (1.5, doorway(False, "panel", "#5d2a20", "dark"))
    return Round(wide, GATE_SPRING + wide / 2, None, ((.3, 0.), (.1, .09)), (.06, .04), .3, 14, fill, CLAY)


def porch_wall(m, a, b, spots, front=False):
    """One wall, windows at spots, and in its middle a door: the public's in front, which stands open, and plain ones elsewhere."""
    long, gate = math.dist(a, b), entrance(front)
    things = [(x, FLOOR + up(9), window(m, PAIR, 25, 2, .28, .09, (.06, .04, not front), SHOWN, 12 if front else 8)) for x in spots]
    with m.along(a, b):
        wall(m, CLAY, slab(long, FLOOR, up(95)), things + [(long / 2, FLOOR, gate)])
        edges = sorted(v for x, z, u in things + [(long / 2, FLOOR, gate)] for v in (x - u.w / 2 - u.step, x + u.w / 2 + u.step))
        first, last = (0, long) if a[1] == b[1] else (.13, long - .13)          # front and back turn the corner, the sides come up to them
        for c, d in zip([first, *edges[1::2]], [*edges[::2], last]):
            string(m, c, d, SPRING - up(1.5), up(2), .05, False)
        for x, z, u in things:
            moulding(m, (x - u.w / 2 - .16, x + u.w / 2 + .16), "sill", z - .13, .13, .09, joint=0, tint=SAND)
            bloom(m, CLAY, x + m.rnd(-.2, .2), z - .13, u.w + .1, -m.rnd(.3, .45), m.rnd(.4, .75))
        if front:
            with m.at(long / 2):
                front_notices(m)


def upper(m, long, groups, x0=0., tips=(-.14, -.14)):
    """A stretch of the block's wall over the porch roof, with its strings, sills and windows at groups. tips: how far the strings go past either end, or stop short."""
    things = [(x, SILL, window(m, SINGLE, 34)) for x in groups]
    low = LEAN - .2
    wall(m, CLAY, slab(long, low, EAVE + .1, x0), things)          # up between the rafters
    stops = [x0 - tips[0], *(v for x in groups for v in (x - SINGLE / 2, x + SINGLE / 2)), x0 + long + tips[1]]
    for a, b in zip(stops[::2], stops[1::2]):
        string(m, a, b, HEAD - up(1.5))
    band(m, "streaks", x0, x0 + long, SILL - up(3), .5, .6), band(m, "streaks", x0 + .02, x0 + long - .02, EAVE, .9, .5)


def string(m, a, b, z, h=up(3), out=.06, carve=True):
    """The string from which the arches spring: a fillet, a row of little leaves and a slab, returning into the windows, or round the corner, at both ends."""
    path = [(a, .08), (a, 0), (b, 0), (b, .08)]
    moulding(m, path, [(0, 0), (.5, 0), (.5, .2), (.15, .28), (.3, .7), (1, .78), (1, 1), (0, 1)], z, h, out, joint=0, tint=CLAY.trim)
    if carve and b - a > .2:
        frieze(m, [(a, 0), (b, 0)], "leaf", z + h * .24, z + h * .74, out * .3, tint=CLAY.trim)


def block_walls(m):
    deep, two = BF - BB, (1.98, 3.48)
    clear = VX + .145                                     # the gable's own sill reaches so far
    for line in ([(clear, BB), (BX, BB), (BX, BF), (VX, BF)], [(-VX, BF), (-BX, BF), (-BX, BB), (-clear, BB)]):
        moulding(m, line, "sill", SILL - up(3), up(3), .1, joint=0, tint=CLAY.trim)
    for a, b in (((BX, BF), (VX, BF)), ((-VX, BF), (-BX, BF)), ((-BX, BB), (-VX, BB)), ((VX, BB), (BX, BB))):
        mirrored, inner = [BX - VX - x for x in two[::-1]], .055 if a[1] == BF else -.215          # the gable's own strings reach over the joint
        with m.along(a, b):
            upper(m, BX - VX, two if a[0] * (1 if a[1] > 0 else -1) > VX else mirrored, tips=(0, inner) if abs(a[0]) == BX else (inner, 0))
    for a, b in (((-BX, BF), (-BX, BB)), ((BX, BB), (BX, BF))):
        with m.along(a, b):
            upper(m, deep, (1.25, 2.75, deep / 2, deep - 2.75, deep - 1.25))


# the pavilion -------------------------------------------------------------------------------------------------------

def pavilion(m):
    """Three great arches, a band of basket work, three tall windows, five small ones in the gable, five slots and a panel near its top."""
    mids = [VX + s * 4.35 for s in (-1, 0, 1)]
    with m.along((VX, VF), (-VX, VF)):
        great_arches(m, mids)
        checker(m, CLAY, .28, 2 * VX - .28, SPRING + up(4), SILL - up(6), [(x, SPRING, 1.5 + .56) for x in mids])
        storey(m, mids)
        gable(m, [VX + 1.62 * k for k in range(-2, 3)])
        for x in (1.3, 3.15, 5.5, 7.6, 10., 12.1):
            stain(m, "drip", x, SILL - up(3), m.rnd(.3, .6), m.rnd(.5, 1.1), m.rnd(.3, .55), -.03)
        for x in (1.1, mids[0] + 2.2, mids[1] + 2.15, 12.4):
            bloom(m, CLAY, x, STRING - up(3), m.rnd(1., 1.7), -m.rnd(.4, .7), m.rnd(.3, .45))
    for a, b in (((VX, BF), (VX, VF)), ((-VX, VF), (-VX, BF))):
        side(m, a, b)


def great_arches(m, mids):
    """The wall on its three arches, from both sides, with a row of beads round each and a bunch of leaves where two of them meet."""
    arches = [(x, SPRING, Round(3., 1.5, None, ((.42, 0.), (.13, .11)), (.1, .07), DEEP + .12, 16, None, CLAY)) for x in mids]
    wall(m, CLAY, slab(2 * VX, SPRING, SILL - up(3)), arches)
    face(m, CLAY, slab(2 * VX - 2 * DEEP, SPRING, CEILING, DEEP), [(x - 1.5, z, x + 1.5, z + 1.5) for x, z, _ in arches], DEEP + .12, flip=True)
    for x, z, u in arches:
        with m.at(x, 0, z):
            u.back(m, (x, z))
            beads(m, u, .5)
    for x in (VX - 2.175, VX + 2.175):
        carved(m, "acanthus", x, SPRING + .16, .3, y=-.07, bulge=.07, tint=CLAY.trim)
    for x in (mids[0] - 1.985, mids[-1] + 1.985):                            # the outer hoods come down on the wall: a leaf carries each foot
        carved(m, "acanthus", x, SPRING - .12, .24, y=-.06, bulge=.06, tint=CLAY.trim)


def storey(m, mids, wide=2 * VX, x0=0.):
    """The storey with the tall windows, between its sill and the string at the gable's foot."""
    things = [(x, SILL, Round(BIG, up(34) + BIG / 2, None, ((.44, 0.), (.13, .1)), (.09, .06), .3, 12, sashes(2, OLIVE, SASH, "shade", (0, .36, 1, 1), **shaded(m)), CLAY)) for x in mids]
    wall(m, CLAY, slab(wide, SILL - up(3), STRING - up(3), x0), things)
    path = [(x0, .3), (x0, 0), (x0 + wide, 0), (x0 + wide, .3)]
    moulding(m, path, "sill", SILL - up(3), up(3), .14, joint=0, tint=SAND)
    band(m, "streaks", x0, x0 + wide, SILL - up(3), .55, .6), band(m, "streaks", x0, x0 + wide, STRING - up(3), .9, .55)
    edge, tip = BIG / 2 + .13, .075 if x0 else 0
    stops = [x0 - tip, *(v for x in mids for v in (x - edge, x + edge)), x0 + wide + tip]
    for a, b in zip(stops[::2], stops[1::2]):
        string(m, a, b, HEAD - up(1.5), up(3), .08)


def gable(m, mids, x0=0., slots=True):
    """A gable whose walls climb at 45 degrees, with small windows at mids."""
    wide, c = 2 * VX, x0 + VX
    things = [(x, up(203), window(m, .92, 17, ring=.27, label=(.07, .05, True), lit=ROOMS[:1], split=.48)) for x in mids]
    shape = [(x0, STRING - up(3)), (x0 + wide, STRING - up(3)), (x0 + wide, SHOULDER), (c, PEAK), (x0, SHOULDER)]
    cuts = [(c + .34 * k - .09, up(249), c + .34 * k + .09, up(270)) for k in range(-2, 3)] if slots else []
    wall(m, CLAY, shape, things, gone=cuts)
    moulding(m, [(x0, .3), (x0, 0), (x0 + wide, 0), (x0 + wide, .3)], EGGS, STRING - up(3), up(3), .1, joint=0, tint=CLAY.trim)
    frieze(m, [(x0, 0), (x0 + wide, 0)], "egg", STRING - up(2.3), STRING - up(.9), .028, tint=CLAY.trim)
    blossoms(m, mids)
    for a, z0, b, z1 in cuts:
        slot(m, a, z0, b, z1)
    moulding(m, (c - .95, c + .95), "sill", up(247), up(2), .06, joint=0, tint=CLAY.trim)
    inside = lambda x, z: abs(x - c) < PEAK - .45 - z and not (abs(x - c) < .95 and up(280) < z < up(294))
    checker(m, CLAY, c - 2.4, c + 2.4, up(273), up(303), keep=inside)
    plaque(m, c, up(281.5), 1.5, .76)


def blossoms(m, mids):
    """Husks between the small windows and a rose at either end, all of fired clay."""
    for a, b in zip(mids, mids[1:]):
        if b - a < 2:
            carved(m, "husk", (a + b) / 2, up(221), .12, y=-.055, tint=CLAY.trim)
    for s in (min(mids) - .81, max(mids) + .81):
        carved(m, "rose", s, up(221.5), .16, y=-.05, tint=CLAY.trim)


def slot(m, x0, z0, x1, z1, deep=.2):
    """A narrow opening in the brick for the air in the roof."""
    for a, b in (((x0, 0), (x0, deep)), ((x1, deep), (x1, 0))):
        q = np.array([[(*a, z), (*b, z)] for z in (z0, z1)])
        m.grid(CLAY.stuff, q, None, CLAY.uv([[(0, z), (deep, z)] for z in (z0, z1)]), tint=CLAY.tone(m, q))
    m.quads("stone", [[(x0, deep, z1), (x0, 0, z1), (x1, 0, z1), (x1, deep, z1)][::-1], [(x0, 0, z0), (x1, 0, z0), (x1, deep, z0), (x0, deep, z0)]], tint=CLAY.trim)
    m.quads("dark", [[(x0, deep, z0), (x1, deep, z0), (x1, deep, z1), (x0, deep, z1)]], tint=(.12, .1, .1))


def plaque(m, x, z, w, h):
    """A panel of fired clay with the arms of the customs: a shell between leaves."""
    with m.at(x - w / 2, -.05, z):
        sunk(m, 0, 0, w, h, .07, .03, tint=CLAY.trim)
        for k, wide in ((.5, .62), (.2, .34), (.8, .34)):
            carved(m, "shell" if k == .5 else "volute", w * k, h / 2, wide, y=.03, bulge=.05, flip=k > .5, tint=CLAY.trim)
    block(m, CLAY, (x - w / 2, -.05, z), (x + w / 2, 0, z + h), "lrtb", CLAY.trim, "stone")


def side(m, a, b):
    """A side of the pavilion: open to the porch below, blank where it stands out from it, and above the porch roof up to its own eave."""
    long, front = VF - BF, a[1] < b[1]
    at = (lambda y: y - BF) if front else (lambda y: VF - y)
    foot = at(6.4)
    with m.along(a, b):
        passage(m, at(4.75), long)
        face(m, CLAY, slab(long, PLATE, SHOULDER))
        rest = (foot, long) if front else (0, foot)
        for z, kind, out, paint, inner in ((SILL - up(3), "sill", .14, SAND, .1), (STRING - up(3), EGGS, .1, CLAY.trim, 0)):          # the block's own sill runs .1 into this wall
            moulding(m, [(inner, 0), (long - .3, 0)] if front else [(.3, 0), (long - inner, 0)], kind, z, up(3), out, joint=0, tint=paint)          # the front's come .3 round the corner
        string(m, *((0, long - .16) if front else (.16, long)), HEAD - up(1.5), up(3), .08, False)
        band(m, "streaks", .02, long - .02, SHOULDER, .8, .5), band(m, "splash", *rest, FLOOR, .7, .4)
        mend(m, CLAY, at(6.3), up(139) if front else up(171), 1.3, 13 if front else 9)


def passage(m, x, long, half=1.1):
    """The wall across the porch with the arch one walks through, seen from both sides."""
    way = Round(2 * half, half, None, ((.31, 0.),), (.07, .05), DEEP, 12, None, CLAY)
    gap = (x - half, FLOOR, x + half, SPRING)
    face(m, CLAY, slab(long, FLOOR, PLATE), [gap, *way.holes(x, SPRING)])
    face(m, CLAY, slab(long, FLOOR, CEILING), [gap, (x - half, SPRING, x + half, SPRING + half)], DEEP, flip=True)
    with m.at(x, 0, SPRING):
        way.draw(m, (x, SPRING)), way.back(m, (x, SPRING))
    block(m, CLAY, (x + half, 0, FLOOR), (x + half + .1, DEEP, SPRING), "l"), block(m, CLAY, (x - half - .1, 0, FLOOR), (x - half, DEEP, SPRING), "r")


# the back ----------------------------------------------------------------------------------------------------------

def back_gable(m):
    """In one plane with the block's back wall: three windows, one and two and one over them, slots and the same basket work in the point."""
    x0, c = BX - VX, BX
    with m.along((-BX, BB), (BX, BB)):
        face(m, CLAY, slab(2 * VX, LEAN - .2, SILL - up(3), x0))
        storey(m, [c - 3.5, c, c + 3.5], x0=x0)
        gable(m, [c - 3.2, c - .8, c + .8, c + 3.2], x0)
        for x in (c - 1.75, c + 1.75):
            stain(m, "drip", x, SILL - .2, .5, 1., .5)
        mend(m, CLAY, c + 4.9, up(181), 1.7, 15, "#d2a598")
