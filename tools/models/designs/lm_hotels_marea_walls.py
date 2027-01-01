"""Casa Marea's walls: arches below, tall French windows over them, small windows in pairs of shutters under the eaves; quoins at the corners, and at the end of each wing a
pavilion that stands a little prouder and higher, with an open loggia at the top where the honeymoons go."""
import numpy as np

from parts import stone
from parts.arcades import ironrail
from parts.arched import Arched
from parts.doors import Door
from parts.fittings import downpipe
from parts.lamps import globe
from parts.rooftop import split
from parts.walls import slab
from parts.wear import band, stain
from parts.windows import Window
from shop.solids import box, floor, panel

from .lm_hotels_kit import canopy, girdle, guard, juliet, wall
from .lm_hotels_marea_plan import BEND, BLUE, CROWN, EAVE, FIRST, FRONT, GATE, GROUND, HALF, LONG, LOW, MID, OUT, PATIO, PAV, SECOND, SHADE, TRIM, TURN, WALL, WAY, WIDE, corner, mitre, spot

BASE = -.6
COPPER = "#6f9487"                                                       # rain pipes, green with age


def arched(room="hotel", w=1.5, h=2.75, kind="sash", **how):
    return Arched(w, h, kind, wall=("stucco", WALL), trim=TRIM, panes=(2, 2) if kind == "sash" else (1, 4), room=room, wide=.16, key=True, plain=True, **how)


def tall(**how):
    """A French window of the first floor."""
    return Window(1.16, 2.25, "casement", panes=(1, 3), trim=TRIM, case="band", wide=.13, room="hotel", plain=True, **how)


def small(shut=True):
    """A window under the eaves, its shutters blue-green once."""
    return Window(1., 1.5, panes=(2, 1), trim=TRIM, case="band", wide=.11, room="hotel", shutters="louvre" if shut else None, shade=SHADE, pitch=.075, plain=True)


def storeys(m, x0, x1, xs, below, shade=.85, rails=juliet, top=EAVE, low=BASE):
    """A stretch of wall three storeys high with a bay at each of xs. below lists what the ground floor has in each bay, (sill, unit) or nothing; rails is what keeps people
    from walking out of the French windows over it, one for all bays or one for each."""
    units = [(x, *u) for x, u in zip(xs, below) if u]
    doors = [(x, u.w) for x, z, u in units if z < GROUND + .1]
    wall(m, x1, low, top, units + upstairs(m, xs), WALL, .18, x0=x0)
    if low < 0:
        foot(m, x0, x1, doors)
    for x, rail in zip(xs, rails if isinstance(rails, tuple) else [rails] * len(xs)):
        dress(m, x, shade, rail)


def upstairs(m, xs):
    """The windows of the two upper floors."""
    return [(x, FIRST + .12, tall()) for x in xs] + [(x, SECOND + .95, small(m.chance(.8))) for x in xs]


def dress(m, x, shade, rails):
    """What hangs on the wall in one bay: a balcony, an awning, sometimes a cooler, and the marks under a sill."""
    if rails:
        with m.at(x, 0, FIRST + .12):
            rails(m, 1.5 if rails is juliet else 1.2)
    if m.chance(shade):
        with m.at(x, 0, FIRST + .12 + 2.46):
            canopy(m, 1.62, .8, .6, BLUE, "#efeadb" if rails is juliet else None)
    if m.chance(.16):
        with m.at(x + 1.05, 0, SECOND + .36):
            split(m, drop=.9)
    stain(m, "drip", x, SECOND + .9, 1.1, m.rnd(.5, 1.2), m.rnd(.25, .6))


def belts(m, path, top=EAVE, gaps=(), foot=True, crown=(.5, .34, .16)):
    """The base, the two string courses and the moulding under the eaves, in one piece round the corners of path. gaps are the doors, (how far along, how wide), where the
    base stops; crown says how far below the top the last one begins, how high it is and how far it stands out."""
    if foot:
        girdle(m, path, BASE, GROUND - BASE + .12, .09, "foot", LOW, gaps)
    girdle(m, path, FIRST - .34, .3, .13, "shelf", TRIM)
    girdle(m, path, SECOND - .02, .14, .07, "string", TRIM)
    if crown:
        girdle(m, path, top - crown[0], crown[1], crown[2], "cornice", TRIM)


def foot(m, x0, x1, doors):
    """Dirt splashed up the base between the doors: (middle, width) of each."""
    band(m, "splash", x0, x1, 0, .6, .6, y=-.092, holes=[(x - w / 2 - .18, -.1, x + w / 2 + .18, 1) for x, w in doors])


def rain(m, x, foot=.05, top=EAVE - .12):
    """A copper pipe from the eaves, and what it has done to the wall at its foot."""
    downpipe(m, x, 0, foot, top, .05, .62, COPPER, plain=True)
    box(m, "steel", (x - .1, -.2, SECOND + 2.7), (x + .1, -.005, SECOND + 2.95), bevel=0, hide="f", tint=COPPER)
    stain(m, "moss", x, foot + 1.4, .7, 1.5, .5, -.012), stain(m, "drip", x + .1, FIRST - .36, .5, 1.6, .5)


def evenly(x0, x1, n):
    return list(x0 + (np.arange(n) + .5) * (x1 - x0) / n)


# one half of the house -----------------------------------------------------------------------------------------------------------------

def half(m, left):
    """Everything from the middle of the front round one wing to the middle of the back, drawn for +x. left: it is the mirrored half."""
    bend, back, end = corner(HALF), corner(-HALF), LONG - PAV
    with m.along(bend, (GATE, bend[1])):
        long = bend[0] - GATE
        storeys(m, 0, long, evenly(.5, long, 4), [(GROUND + .62, arched()) for _ in range(4)])
        rain(m, .3), rain(m, long - .25)
    with m.along(spot(end, HALF), bend):
        long = float(end - mitre(HALF))
        storeys(m, 0, long, evenly(0, long - .3, 4), service(m, left), rails=guard, shade=.6)
        rain(m, .25)
    belts(m, [spot(end, HALF), bend, (GATE, FRONT)], gaps=[(evenly(0, long - .3, 4)[1], 1.86)] if left else ())
    if not left:                                                            # the middle to the sea is one wall, with the wide door in it
        with m.along((-back[0], back[1]), back):
            long = 2 * back[0]
            xs = evenly(0, back[0] - 1.9, 4) + [back[0]] + evenly(back[0] + 1.9, long, 4)
            low = [(GROUND, arched("lobby" if k == 4 else "living", 2.2 if k == 4 else 1.7, 3.3, "french")) for k in range(9)]
            storeys(m, 0, long, xs, low, rails=None, shade=0, low=GROUND - .1)
            belts(m, [(0, 0), (long, 0)], foot=False)
    with m.along(back, spot(end, -HALF)):
        long = float(end - mitre(-HALF))
        storeys(m, 0, long, evenly(0, long, 3), [(GROUND, arched("living", 1.6, 3., "french")), None, (GROUND + .62, arched("suite", 1.6, 2.6))], rails=(None, None, guard), shade=.5)
        rain(m, long - .25, PATIO + .03)
    belts(m, [back, spot(end, -HALF)], gaps=[(evenly(0, long, 3)[0], 1.96)])
    pavilion(m)


def service(m, left):
    """The ground floor of a wing to the street: rooms on one side, and on the other, where nobody is meant to look, the kitchens."""
    rooms = [(GROUND + .62, arched()) for _ in range(4)]
    if left:
        rooms[0] = (GROUND + .9, arched("kitchen", 1.5, 2.1))
        rooms[1] = (GROUND - .44, Door(1.5, 2.3, "panel", SHADE, True, transom=.35, step=True))
        rooms[2] = None
    return rooms


def pavilion(m):
    """The block at the end of a wing: two arches, three and two, and round its top floor a loggia one can see through to the doors behind."""
    a, b, c, d = spot(LONG - PAV, -WIDE), spot(LONG, -WIDE), spot(LONG, WIDE), spot(LONG - PAV, WIDE)
    for p, q, n, kind in ((a, b, 2, "french"), (b, c, 3, "french"), (c, d, 2, "sash")):
        long = float(np.hypot(*(q - p)))
        xs = evenly(.55, long - .55, n)
        with m.along(p, q):
            face(m, long, xs, kind)
            for x, s in ((0, 1), (long, -1)):
                if n == 2:
                    stone.quoins(m, x, GROUND + .01, CROWN - .56, side=s, plain=True, tint=TRIM)
    with m.along(d, a):
        wide = 2 * WIDE
        panel(m, "stucco", slab(wide, CROWN - BASE, BASE), cut=2.4, tint=WALL)
    inn = WIDE - HALF + .02
    steps = [(inn + x, 2.05) for x in evenly(.55, PAV - .55, 2)] + [(inn + PAV + x, 2.05) for x in evenly(.55, 2 * WIDE - .55, 3)]
    belts(m, [a + OUT * inn, a, b, c, d, d - OUT * inn], CROWN, steps, crown=None)
    girdle(m, [a, b, c, d], CROWN - .5, .34, .16, "cornice", TRIM, closed=True)
    gallery(m, a, b, c, d)


def face(m, long, xs, kind):
    """One side of a pavilion."""
    doors = kind == "french"
    z, h, room = (GROUND, 3.1, "suite") if doors else (GROUND + .62, 2.7, "hotel")
    low = [(x, z, arched(room, 1.7, h, kind)) for x in xs]
    high = [(x, SECOND + .13, Arched(1.9, 3.05, "open", wall=("stucco", WALL), case="band", trim=TRIM, wide=.14, key=True, deep=.34, through=True, plain=True)) for x in xs]
    wall(m, long, BASE, CROWN, low + [(x, FIRST + .12, tall()) for x in xs] + high, WALL, .18)
    with m.at(0, .34, 0):
        panel(m, "stucco", slab(long, CROWN - SECOND - .63, SECOND + .13), [u.hole(x, z) for x, z, u in high], cut=2.4, flip=True, tint="#f0e4c6")
    foot(m, 0, long, [(x, 1.7) for x in xs] if doors else ())
    for x in xs:
        fitted(m, x, doors)


def fitted(m, x, steps):
    """One bay of a pavilion: balcony and awning, the iron rail of the loggia, and steps if the lowest opening is a door."""
    with m.at(x, 0, FIRST + .12):
        juliet(m, 1.7)
        with m.at(0, 0, 2.46):
            canopy(m, 1.7, .8, .6, BLUE, "#efeadb")
    with m.at(x, .17, SECOND + .13):
        ironrail(m, (-.95, 0), (.95, 0), 0, .95, "#2b2e33", gap=.15)
    for k in range(3) if steps else ():                                     # three steps, each a slab on the one below
        box(m, "stone", (x - 1.02, -.84 + .26 * k, .195 * k - .1 * (k == 0)), (x + 1.02, 0, .195 * (k + 1)), bevel=.015, hide="bf", tint=TRIM)


def gallery(m, a, b, c, d):
    """Behind the arches: a tiled floor, a boarded ceiling, and the walls of the rooms with a door to each side."""
    deep, z0, z1, t = 1.9, SECOND + .13, CROWN - .5, .345
    ring = [a + (WAY + OUT) * t, b + (-WAY + OUT) * t, c - (WAY + OUT) * t, d + (WAY - OUT) * t]
    floor(m, "terracotta", ring, z0, cut=3.), floor(m, "paint", ring, z1, cut=3., flip=True, tint="haint")
    p = [a + WAY * .34 + OUT * deep, b + (-WAY + OUT) * deep, c - (WAY + OUT) * deep, d + WAY * .34 - OUT * deep]
    for q, r, n in ((p[0], p[1], 2), (p[1], p[2], 3), (p[2], p[3], 2)):
        long = float(np.hypot(*(r - q)))
        with m.along(q, r):
            units = [(x, z0 + .03, Window(1.1, 2.3, "casement", panes=(1, 3), trim=SHADE, case="band", wide=.1, room="hotel", plain=True)) for x in evenly(.2, long - .2, n)]
            wall(m, long, z0, z1, units, "#f0e4c6", .1, 2.)
    with m.at(BEND, MID, 0, turn=-TURN):                                    # a boxed-in corner under the ceiling, where the wing's roof comes through
        for y0, y1 in ((-WIDE + .33, -WIDE + deep), (WIDE - deep, WIDE - .33)):
            box(m, "stucco", (LONG - PAV + .33, y0, 12.02), (LONG - PAV + .95, y1, z1 + .01), bevel=0, hide="tl", tint="#f0e4c6")
    for s, q in ((1, a), (-1, d)):                                          # the ends of the gallery, against the roof of the wing
        with m.along(*((q + WAY * .34 + OUT * s * deep, q + WAY * .34) if s > 0 else (q + WAY * .34, q + WAY * .34 - OUT * deep))):
            panel(m, "stucco", slab(deep, z1 - z0, z0), cut=3., flip=True, tint="#f0e4c6")
    with m.at(*spot(LONG - PAV / 2, WIDE - 1.1), z1):
        globe(m, 0, 0, 0, .12, 0, .25)
