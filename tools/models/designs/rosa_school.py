"""Escuela de La Cancha: two floors of classrooms behind open galleries, drawn in 1962 by an architect who liked waves. Nobody has had a lesson here since the blocks burned; the
families from there sleep between the desks.

The concrete stays where the stand-in has it, for people walk here: classrooms y -6 to 4, galleries to 6, floors at 0 and 3.5, nine columns, stairs at both ends.
What is ours is the roof, one shallow vault for each bay, the pierced screens, the colours, and the lives. Rooms and things are in rosa_school_rooms and rosa_school_life."""
import math

import numpy as np

from parts import doors, gardens, lamps, screens, signs, walls, wear
from parts.windows import Window
from shop.colour import tint as tint_of
from shop.order import model
from shop.solids import beam, box, floor, panel, plate, rod, tube

from . import rosa_school_life as life
from . import rosa_school_rooms as rooms
from .rosa_big_bits import limewash

HALF, BACK, FRONT, EDGE, UP, ROOF = 22., -6., 4., 6., 3.5, 7.0
COLUMNS = [-21.8 + 5.45 * k for k in range(9)]
ROOMS = [-16.333, -9.8, -3.267, 3.267, 9.8, 16.333]          # the middle of each classroom
MINT, DADO, CHALK, CREAM = "#bccfc3", "#6a9a94", "#e9e6da", "#efe3c4"
CRAYONS = ("#c9705a", "#d8b262", "#6a92a8", "#8ba573", "#bf8193", "#d2935f")          # one door each, so that the small ones find their room
OPEN = {(0, 4): "sleep", (0, 2): "cook", (1, 4): "lesson", (1, 1): "family"}          # floor and room, counted from the viewer's right


@model("sol_school_{:02d}", (1,), dirt=.9)
def school(m, n):
    front_wall(m), back_wall(m), ends(m)
    frame(m), vaults(m), rails(m)
    for s in (-1, 1):
        stair(m, s)
    for (level, k), kind in OPEN.items():
        rooms.room(m, ROOMS[k], level * UP, kind)
    life.ground(m), life.upstairs(m), life.ends(m), life.behind(m)


# walls --------------------------------------------------------------------------------------------------------

def openings(level, k):
    """A classroom's door and window along the front wall, which runs from x = 22 down to -22."""
    x, z = HALF - ROOMS[k], level * UP
    return (x + 1.5, z + .02, x + 2.5, z + 2.12), (x - 2., z + 1.1, x + .6, z + 2.3)


def front_wall(m):
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        holes = [h for level in (0, 1) for k in range(6) for h in openings(level, k)]
        walls.render(m, walls.slab(2 * HALF, ROOF + 1, -1), holes, MINT, "stucco", .5)
        for level in (0, 1):
            z, mine = level * UP, [h for k in range(6) for h in openings(level, k)]
            dado(m, z, [(h[0] - .1, h[2] + .1) for h in mine[::2]])
            wear.band(m, "splash", 0, 2 * HALF, z + .02, .4, .6, holes=mine)
            wear.patches(m, "chips", 0, 2 * HALF, z + .1, z + 2.9, .18, holes=mine, low=.4, big=.7)
            for k in range(6):
                door(m, level, k), window(m, level, k)


def dado(m, z, doorways):
    """The lower third in oil paint, and a chalk line where it ends."""
    for x0, x1 in wear.free(0, 2 * HALF, doorways):
        limewash(m, x0, x1, z + .02, z + 1.0, DADO, .93)
        plate(m, "wallpaint", [(x0, z + 1.02), (x1, z + 1.02), (x1, z + 1.06), (x0, z + 1.06)], .004, y=-.004, tint=CHALK)


def door(m, level, k):
    hole, tint = openings(level, k)[0], CRAYONS[(k + 2 * level) % 6]
    with m.at((hole[0] + hole[2]) / 2, 0, hole[1]):
        kind, open_ = ("panel", "louvre")[(k + level) % 2], (level, k) in OPEN
        doors.Door(1., 2.1, kind, tint, trim=CHALK, hood="flat", wide=.09, deep=.12, step=False, ajar=98. if open_ else 0., through=open_, plain=level > 0 and not open_, age=.3).draw(m)
        with m.at(0, -.03, 2.42):          # a round number over the door
            signs.lettered(m, ((str(k + 1 + 6 * level), "block", CHALK, 0, 0, .2, .2),), shape=[(.17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(0, math.tau, 15)[:-1]], tint=tint, thick=.02)


def window(m, level, k):
    """Three frames of glass slats between concrete mullions, a few slats gone."""
    hole, open_ = openings(level, k)[1], (level, k) in OPEN
    for j in range(3):
        with m.at(hole[0] + 2.6 * (j + .5) / 3, 0, hole[1]):
            Window(2.6 / 3, 1.2, "jalousie", trim=CHALK, case="none", deep=.1, room="clinic" if (level, k) == (0, 5) else "poor", through=open_, plain=True, age=0).draw(m)
    for x in (hole[0] + .867, hole[0] + 1.733):
        box(m, "smooth", (x - .035, -.024, hole[1]), (x + .035, .12, hole[3]), bevel=0, hide="tb", tint=CHALK)
    box(m, "smooth", (hole[0] - .1, -.1, hole[1] - .08), (hole[2] + .1, 0, hole[1] + .006), bevel=.008, hide="f", tint=CHALK), box(m, "smooth", (hole[0] - .1, -.07, hole[3] - .006), (hole[2] + .1, 0, hole[3] + .1), bevel=.008, hide="f", tint=CHALK)
    for x in (hole[0] - .1, hole[2] - .006):
        box(m, "smooth", (x, -.07, hole[1]), (x + .106, 0, hole[3]), bevel=.008, hide="f", tint=CHALK)


def back_wall(m):
    """Twelve windows to a floor in an egg crate of thin concrete that keeps the sun off them."""
    spots = [HALF - 21.4 + 42.8 * (k + .5) / 12 for k in range(12)]
    with m.along((-HALF, BACK), (HALF, BACK)):
        holes = [(x - 1, level * UP + 1.1, x + 1, level * UP + 2.3) for level in (0, 1) for x in spots]
        walls.render(m, walls.slab(2 * HALF, ROOF + 1, -1), holes, MINT, "stucco", .7)
        limewash(m, 0, 2 * HALF, 0, 1.0, DADO, .9)
        for level in (0, 1):
            z = level * UP
            for k, x in enumerate(spots):
                seen = any(abs(x - HALF - ROOMS[q]) < 2.3 for (up, q) in OPEN if up == level)
                with m.at(x, 0, z + 1.1):
                    crate(m, seen, k)
                wear.stain(m, "drip", x + .9, z + .85, .5, .8, .6)
            for a, b in ((z + .92, z + 1.0), (z + 2.52, z + 2.62)):
                box(m, "concrete", (.6, -.55, a), (43.4, .02, b), bevel=.012, cut=3., hide="f", tint=CHALK)
            wear.band(m, "streaks", 0, 2 * HALF, z + .9, .6, .6), wear.band(m, "streaks", 0, 2 * HALF, z + 3.28, .7, .6)
        wear.band(m, "splash", 0, 2 * HALF, 0, .6, .8)
        gardens.weeds(m, 44, .5, plain=True)


def crate(m, seen, k):
    """A pair of windows and the fins beside them."""
    for s in (-.5, .5):
        with m.at(s):
            Window(1., 1.2, "jalousie", trim=CHALK, case="none", deep=.1, room=("poor", "unlit")[k % 5 == 3], through=seen, plain=True, age=0).draw(m)
    box(m, "smooth", (-.03, -.02, 0), (.03, .1, 1.2), bevel=0, hide="tb", tint=CHALK)
    for x1 in (-1.123, 1.003):
        box(m, "concrete", (x1, -.5, -.14), (x1 + .12, .02, 1.45), bevel=.01, hide="f", tint=CHALK)


def ends(m):
    """Blank walls, which is what one gives children to paint. Screens close the galleries beside them."""
    for s in (-1, 1):
        a, b = ((HALF, BACK), (HALF, FRONT)) if s > 0 else ((-HALF, FRONT), (-HALF, BACK))
        with m.along(a, b):
            walls.render(m, walls.slab(10, ROOF + 1, -1), (), CREAM, "stucco", .5)
            wear.band(m, "splash", 0, 10, 0, .5, .8), wear.band(m, "streaks", 0, 10, ROOF - .2, 1., .6)
        a, b = ((HALF, FRONT), (HALF, EDGE)) if s > 0 else ((-HALF, EDGE), (-HALF, FRONT))
        with m.along(a, b):
            for z in (0, UP):
                screens.breeze(m, 1.72, 3.18, 1. + .05 * s, z + .05, "round", .34, .1, y=.06, tint=CRAYONS[1], plain=True, worn=.3)


# the frame ----------------------------------------------------------------------------------------------------

def frame(m):
    """Columns that lean a little outwards as they rise, floors with a lip, beams across the galleries."""
    for x in COLUMNS:
        box(m, "form", (x - .15, EDGE - .35, -1.2), (x + .15, EDGE - .05, ROOF - .2), bevel=.025, tint=CHALK)
        for z in (UP, ROOF):
            haunch(m, x, z - .2)
        with m.along((x + .5, EDGE - .05), (x - .5, EDGE - .05)):
            wear.stain(m, "drip", .5, ROOF - .25, .28, 2.2, .6, -.004), wear.stain(m, "drip", .5, UP - .25, .26, 1.6, .5, -.004)
    for z, low, tint in ((UP, UP - .2, CHALK), (ROOF + .04, ROOF - .2, CHALK)):
        box(m, "concrete", (-HALF - .2, BACK - .2, low), (HALF + .2, EDGE, z), bevel=.03, cut=3., tint=tint)
        with m.along((HALF + .2, EDGE), (-HALF - .2, EDGE)):
            wear.band(m, "streaks", 0, 44.4, z - .02, .22, .8, -.002)
    floor(m, "terrazzo", [(-HALF, FRONT), (HALF, FRONT), (HALF, EDGE - .12), (-HALF, EDGE - .12)], UP + .006, cut=3., tint="#cdbfa9")
    box(m, "concrete", (-HALF - .1, FRONT - .1, -.9), (HALF + .1, EDGE + .1, .02), bevel=.03, cut=3.)
    floor(m, "terrazzo", [(-HALF, FRONT), (HALF, FRONT), (HALF, EDGE), (-HALF, EDGE)], .026, cut=3., tint="#cdbfa9")
    for x in (-14., -5.45, 5.45, 14.):
        lamps.tube_light(m, x, 5., UP - .2, lights=x in (-5.45, 5.45), plain=True), lamps.tube_light(m, x, 5., ROOF - .2, lights=abs(x) > 6, plain=True)


def haunch(m, x, z):
    """A tapering beam from the wall to a column's head."""
    for s in (-1, 1):
        q = [(x + s * .11, FRONT, z), (x + s * .11, FRONT, z - .42), (x + s * .11, EDGE - .3, z - .14), (x + s * .11, EDGE - .3, z)]
        m.quads("form", [q[::s]], tint=CHALK)
    m.quads("form", [[(x - .11, FRONT, z - .42), (x - .11, EDGE - .3, z - .14), (x + .11, EDGE - .3, z - .14), (x + .11, FRONT, z - .42)]], tint=CHALK)


def arch_of(x0, x1, rise=.72, steps=10, out=0.):
    """The line of one vault from x0 to x1: part of a circle."""
    half = (x1 - x0) / 2
    r = (half ** 2 + rise ** 2) / (2 * rise)
    a = np.linspace(-1, 1, steps + 1) * math.asin(half / r)
    return np.stack([(x0 + x1) / 2 + (r + out) * np.sin(a), (r + out) * np.cos(a) - r + rise], -1)


def vaults(m):
    """A shell a hand thick over every bay, and under its edges a field of colour."""
    near, far, z = EDGE + .32, BACK - .3, ROOF + .06
    for k, (a, b) in enumerate(zip(COLUMNS, COLUMNS[1:])):
        shell(m, arch_of(a, b, out=.1) + (0, z), arch_of(a, b) + (0, z), near, far)
        field(m, a, b, z, CRAYONS[(k * 2 + (k > 3)) % 6])
    for line, s in ((0, -1), (-1, 1)):          # the two outermost edges, which nothing else closes
        bay = COLUMNS[line], COLUMNS[line] - 5.45 * s
        foot, head = arch_of(min(bay), max(bay))[line] + (0, z), arch_of(min(bay), max(bay), out=.1)[line] + (0, z)
        lip = np.array([[(x, y, h) for y in np.linspace(near, far, 6)[::-s]] for x, h in ((foot[0], ROOF + .03), foot, head)])
        m.grid("smooth", lip, np.broadcast_to((s, 0, 0.), lip.shape), None, tint=CHALK)
        m.grid("smooth", lip[:2, ::-1], np.broadcast_to((-s, 0, 0.), lip[:2].shape), None, tint=CHALK)          # from the gallery one sees the back of its foot
    for x in COLUMNS[1:-1]:          # what runs down between two vaults leaves by a lip of concrete, front and back
        for y0, y1 in ((near, near + .28), (far - .28, far)):
            box(m, "concrete", (x - .13, y0, ROOF + .02), (x + .13, y1, ROOF + .16), bevel=.015, tint=CHALK)
    life.green_cross(m, lambda q: on_vault(q, z)), life.on_the_vaults(m, lambda q: on_vault(q, z))


def shell(m, top, low, near, far):
    """One vault from its upper and its lower line: the skin, both rims, and the underside where it stands out over the walls."""
    at = lambda line, y: np.array([(x, y, h) for x, h in line])
    net = np.array([at(top, y) for y in np.linspace(near, far, 6)])[::-1]
    edge = np.abs(np.linspace(-1, 1, net.shape[1])) ** 5          # leaves and dust stay where two vaults meet
    tone = tint_of("#dedbd0") * (1 - edge[None, :] * m.dice.uniform(.15, .6, (len(net), 1)) + m.dice.normal(0, .025, net.shape[:2]))[..., None]
    m.grid("membrane", net, None, net[..., :2], tint=tone.reshape(-1, 3))
    m.grid("smooth", np.array([at(low, near), at(top, near)])[:, ::-1], None, None, tint=CHALK), m.grid("smooth", np.array([at(low, far), at(top, far)]), None, None, tint=CHALK)
    for a, b in ((near, EDGE - .12), (BACK + .1, far)):
        m.grid("smooth", np.array([at(low, a), at(low, b)]), None, None, tint=CHALK)


def field(m, a, b, z, tone):
    """What closes a vault in front and behind, with three rounds to let the heat out towards the street."""
    for start, end in (((b, EDGE - .12), (a, EDGE - .12)), ((a, BACK + .1), (b, BACK + .1))):
        with m.along(start, end):
            panel(m, "smooth", (arch_of(0, b - a) + (0, z))[::-1], (), 0, 1.4, tint=tone)
            wear.band(m, "streaks", .9, b - a - .9, z + .3, .28, .7, -.004)
            for q in (-.9, 0, .9) if end[0] < start[0] else ():
                x = (b - a) / 2 + q
                rod(m, "concrete", (x, -.03, z + .32), (x, .01, z + .32), .17, 14, tint=CHALK), rod(m, "dark", (x, -.032, z + .32), (x, 0, z + .32), .12, 14, tint="#1c1a17")


def on_vault(q, z):
    """Where points painted on the plan of the roof lie on the shells."""
    k = np.clip(((q[:, 0] - COLUMNS[0]) // 5.45).astype(int), 0, 7)
    half, rise = 2.725, .72
    r = (half ** 2 + rise ** 2) / (2 * rise)
    x = q[:, 0] - (np.array(COLUMNS)[k] + half)
    h = np.sqrt((r + .1) ** 2 - x ** 2)
    return np.stack([q[:, 0], q[:, 1], z + h - r + rise + .012], -1), np.stack([x, 0 * x, h], -1) / (r + .1)


# rails and stairs ---------------------------------------------------------------------------------------------

def rails(m):
    """Along the upper gallery: pipe in some bays, pierced block in others, and in the middle a parapet with the school's name."""
    for k, (a, b) in enumerate(zip(COLUMNS, COLUMNS[1:])):
        a, b = max(a + .15, -20.3), min(b - .15, 20.3)
        with m.along((b, EDGE - .05), (a, EDGE - .05)):
            long = b - a
            if k in (3, 4):
                box(m, "smooth", (0, 0, UP - .02), (long, .12, UP + .98), bevel=.01, cut=2., tint=CHALK)
                wear.patches(m, "chips", 0, long, UP, UP + .9, .25, -.002, big=.7), wear.band(m, "streaks", 0, long, UP + .96, .5, .6, -.003)
            elif k in (1, 6):
                screens.breeze(m, long, .94, long / 2, UP + .02, "round", .31, .1, y=.01, tint=CRAYONS[2] if k == 1 else CRAYONS[0], plain=True, worn=.3)
                box(m, "concrete", (0, -.02, UP + .93), (long, .15, UP + 1.0), bevel=.012, cut=2., tint=CHALK)
            else:
                pipes(m, long)
    life.name(m)


def pipes(m, long):
    """Three lengths of pipe in posts of flat iron, the paint of the top one rubbed through."""
    for h, r, tint in ((.3, .018, DADO), (.62, .018, DADO), (.97, .026, "#d9654a")):
        rod(m, "gloss", (0, .06, UP + h), (long, .06, UP + h), r, 7, tint=tint)
    for x in np.linspace(.08, long - .08, 5):
        beam(m, "gloss", (x, .06, UP), (x, .06, UP + .96), .05, .014, up=(0, -1, 0), bevel=0, tint=DADO)
        wear.stain(m, "rustrun", x, UP, .2, .22, .8, -.003)


def stair(m, s):
    """Eighteen treads folded out of one ribbon of concrete on a single spine, as the architect wanted it, and the pipe rail he was made to add."""
    with m.at(s * (HALF - .85), EDGE, 0):
        going, rise = .29, UP / 18
        for k in range(20):
            z = UP - k * rise
            box(m, "concrete", (-.8, k * going, z - .1), (.8, (k + 1) * going + .03, z), bevel=.012, tint=CHALK)
            box(m, "concrete", (-.78, (k + 1) * going - .07, z - rise), (.78, (k + 1) * going, z - .06), bevel=0, hide="t", tint=CHALK)
            if k < 19:
                box(m, "smooth", (-.8, (k + 1) * going - .03, z), (.8, (k + 1) * going + .034, z + .004), bevel=0, tint=CRAYONS[k % 6])
        low = [(y, UP - .42 - y / going * rise) for y in (-.1, 18.6 * going)]
        beam(m, "form", (0, low[0][0], low[0][1]), (0, low[1][0], low[1][1]), .36, .46, bevel=.02, cut=1.5, tint=CHALK)
        plate_pier(m, 2.7)
        for side in (-1, 1):
            banister(m, side, going, rise)


def banister(m, side, going, rise):
    """Pipe on both sides, the upper one bent back at its foot."""
    line = [(side * .74, y, UP - y / going * rise) for y in (.1, 1.45, 2.9, 4.35, 5.1)]
    for h, r, tint in ((.95, .025, "#d9654a"), (.5, .016, DADO)):
        top = [(x, y, z + h) for x, y, z in line]
        tube(m, "gloss", [(side * .74, -.1, UP + h), *top] + ([(side * .74, 5.3, line[-1][2] + .5), (side * .74, 5.12, line[-1][2] + .4)] if h > .9 else []), r, 7, tint=tint)
    for x, y, z in line:
        rod(m, "gloss", (x, y, z - .05), (x, y, z + .95), .02, 6, end="none", tint=DADO)


def plate_pier(m, y):
    """What holds the flight up in the middle: a fin that is wider at its head."""
    z = UP - y / .29 * UP / 18 - .6
    for x, way in ((-.13, 1), (.13, -1)):
        q = [(x, y + .25, -.6), (x, y - .25, -.6), (x, y - .6, z + .3), (x, y + .6, z - .1)]
        m.quads("form", [q[::way]], tint=CHALK)
    for s in (-1, 1):
        m.quads("form", [[(-.13, y + s * .25, -.6), (.13, y + s * .25, -.6), (.13, y + s * .6, z + .1 - .2 * s), (-.13, y + s * .6, z + .1 - .2 * s)][::-s]], tint=CHALK)
