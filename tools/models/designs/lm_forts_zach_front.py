"""The land side of Fort Zachary: a long blind wall with slits for muskets, the granite gate with its bridge over the moat, and behind it the soldiers' barracks that
look on the parade ground."""
import math

import numpy as np

from parts import gardens, lamps, plants, roofs, signs, wear
from parts.doors import Door
from parts.signs import lay, moved, writing
from parts.windows import Window
from shop.outline import circle
from shop.solids import beam, box, floor, post, rod

from .lm_forts_brick import Arch, face, mend, missing, net, opening, runs, scattered, voussoirs, wash
from .lm_forts_cells import GRANITE, loophole, plinth, reveal
from .lm_forts_ground import haze
from .lm_forts_zach_rooms import bucket
from .lm_forts_zach_plan import FLOOR, FRONT, K, LOW, ROOF, UPPER, slab, string

APRON = (-2.4, 2.4)
GATE = Arch(3.3, 2.45, 1.25, 14)
TOP, END, MID = 8.3, 6.4, 34.                                   # the breast wall's height, where the low corner ends and where the gate is along the wall
BAYS = [MID + s * (5.1 + 4.1 * j) for s in (-1, 1) for j in range(6)]
HIGH = [x for x in BAYS if x > 8]
SASH = "#e4dfd0"
WOOD = "#5c4a3c"


def draw(m):
    street_wall(m)
    gate(m)
    bridge(m)
    parade_wall(m)
    roof(m)
    corners(m)


def street_face(m, gone):
    """The brick itself: the low wall before the green corner, then the barracks with the gate."""
    face(m, K, [(0, -.6), (END, -.6), (END, LOW + 1), (0, LOW + 1)], holes=[q for q in gone if q[2] < END], cut=1.15)
    face(m, K, [(END, -.6), (68, -.6), (68, TOP), (END, TOP)], [(MID, FLOOR, GATE)], [q for q in gone if q[0] > END], cut=1.15)


def street_wall(m):
    """Two rows along the moat: slits in pairs below, sash windows with granite sills above."""
    slits = [(x + d - .08, 1.5, x + d + .08, 2.5) for x in BAYS for d in (-.6, .6)]
    gone = slits + [(x - .5, UPPER + .95, x + .5, UPPER + 2.5) for x in HIGH]
    with FRONT.outside(m):
        street_face(m, gone)
        for q in slits:
            loophole(m, *q)
        upper_windows(m)
        for x0, x1 in ((0, MID - 3.2), (MID + 3.2, 68)):
            plinth(m, x0, x1)
            wear.band(m, "splash", x0, x1, .5, 1.1, .8)
        string(m, END, MID - 3.3, UPPER - .5), string(m, MID + 3.3, 68, UPPER - .5), string(m, END, MID * 2, TOP - .48)
        banner(m, MID - 7.15, ("THE", "BIG", "GUNS"), "#27406b"), banner(m, MID + 7.15, ("SINCE", "1845"), "#8f3a33")
        quoins(m, 0, LOW + 1), quoins(m, 68, TOP)
        street_wear(m, [*gone, (MID - 3.6, 0, MID + 3.6, TOP)])


def upper_windows(m):
    """The sashes of the upper floor, each in its square hole between two stones, a rain mark under it."""
    u = Window(.95, 1.5, trim=SASH, room="dark", case="wood", wide=.06, hood=None, shutters=None, age=.8, plain=True)
    for x in HIGH:
        with m.at(x, .1, UPPER + .95):
            u.draw(m)
        reveal(m, x - .5, UPPER + .95, x + .5, UPPER + 2.5, .12)
        box(m, "stone", (x - .68, -.05, UPPER + .77), (x + .68, .12, UPPER + .95), .012, hide="f", tint=GRANITE, vary=.06)
        box(m, "stone", (x - .68, -.02, UPPER + 2.5), (x + .68, .12, UPPER + 2.78), .012, hide="f", tint=GRANITE, vary=.06)
        wear.stain(m, "drip", x + m.rnd(-.3, .3), UPPER + .78, .6, m.rnd(1., 1.9), .55)


def street_wear(m, clear):
    """Whitewash, rain, lost bricks, and the places the masons mended."""
    haze(m, .1, 67.9, .52, 5.4, .36, clear=clear)
    wash(m, 1.5, 13, .55, 2.6, .34, clear=clear, tint="#c6b3a5"), wash(m, 39, 54, .55, 3.3, .45, clear=clear, tint="#c6b3a5")
    with m.at(56.4, -.06, .5):
        plants.climber(m, 2.3, 5.6, "ivy", .62, plain=True)
    runs(m, END, 68, TOP - .05, 24, clear, size=(1., 2.3), strength=.75)
    missing(m, K, scattered(m, .3, 67, .8, 7.8, 60, [*clear, (0, 4.5, END + .3, TOP)]))
    for x, z, w, n, paint in ((14.5, 4.9, 1.4, 12, "#e3c6c0"), (49.35, 5.2, 1.2, 16, "#c9acae"), (61.6, 3.6, 1.6, 9, "#e3c6c0")):
        mend(m, K, x, z, w, n, paint)


def quoins(m, x, high):
    """Long and short stones up a corner, a finger proud of both its walls."""
    s = 1 if x < 1 else -1
    for j in range(int((high - .6) / .42)):
        x0, x1 = sorted((x - s * .02, x + s * (.72 if j % 2 else .42)))
        box(m, "stone", (x0, -.035, .52 + .42 * j), (x1, .05, .52 + .42 * (j + 1) - .01), .012, hide="f", tint=GRANITE, vary=.08)


def gate(m):
    """Blocks of granite on both sides of the arch, a frieze with the fort's name and year, the vaulted way through with its two leaves folded back."""
    with FRONT.outside(m), m.at(MID, 0, 0):
        for s in (-1, 1):
            z = -.6
            for j in range(9):
                h, wide = .6, 3.25 if j % 2 else 2.95
                x0, x1 = sorted((s * 2.16, s * wide))
                box(m, "stone", (x0, -.34, z), (x1, .05, z + h - .012), .02, hide="f", tint=GRANITE, vary=.09)
                z += h
            box(m, "stone", (min(s * 1.66, s * 2.16), -.24, -.6), (max(s * 1.66, s * 2.16), .05, FLOOR + 1.2), .02, hide="f", tint="#a8a297", vary=.05)
        box(m, "stone", (-3.35, -.42, 4.8), (3.35, .05, 4.98), .02, hide="f", tint=GRANITE), box(m, "stone", (-3.2, -.32, 4.98), (3.2, .05, 5.72), .015, hide="f", tint="#bdb8ad", cut=3)
        box(m, "stone", (-3.45, -.5, 5.72), (3.45, .05, 5.92), .03, hide="f", tint=GRANITE)
        box(m, "stone", (-2.2, -.34, 5.92), (2.2, .05, 6.2), .03, hide="f", tint=GRANITE)
        with m.at(0, -.325, 5.35):
            signs.lettered(m, [("FORT ZACHARY", "carved", "#4b463f", 0, .02, 4.2, .42)], 4.9, .56, tint="#bdb8ad", thick=.012, stuff="stone", age=.3)
        opening(m, K, GATE, 0, FLOOR, 0, 6., (.23, .23), cut=1.5)
        floor(m, "stone", [(-1.65, 0), (1.65, 0), (1.65, 6.), (-1.65, 6.)], FLOOR, cut=1.5, tint="#a39c90")
        for s in (-1, 1):
            leaf(m, s)
            lamps.coach_lantern(m, s * 2.62, -.34, 2.9, .42, age=.5, plain=True)
        lamps.bulb(m, 0, 3.2, FLOOR + 3.66, .04, .25)
        wear.stain(m, "drip", -2.55, 4.8, .6, 1.8, .6, y=-.345), wear.stain(m, "drip", 2.56, 4.8, .5, 2.2, .6, y=-.345)


def banner(m, x, words, paint):
    """A cloth banner on two iron arms, a gun of two colours painted over its words, its foot stirred by the wind."""
    w, z1, high = .62, 7.45, 2.75
    for z in (z1, z1 - high):
        rod(m, "iron", (x - w - .08, -.14, z), (x + w + .08, -.14, z), .02, 6, tint="#2a2625")
        for s in (-1, 1):
            rod(m, "iron", (x + s * (w - .1), 0, z), (x + s * (w - .1), -.14, z), .02, 5, tint="#2a2625")
    rows = np.array([[(x + w * u, -.14 - .05 * math.sin(3.1 * f) * math.sin(4 * u + 5 * f) * f, z1 - high * f) for u in np.linspace(-1, 1, 6)] for f in np.linspace(0, 1, 8)])
    net(m, K, rows, (0, -1, 0), rows[..., (0, 2)], tint=paint, stuff="canvas")
    with m.at(x, -.2, z1 - high / 2):
        gun_ = [[np.array([(-.42, .55), (.3, .78), (.34, .68), (.3, .62), (-.34, .36), (-.46, .42)])], [circle(.16, 14) + (-.12, .38)]]
        writing.flat(m, "canvas", [("#e6dcc4", [gun_[0], gun_[1]])] + [("#e6dcc4", moved(lay(t, "slab", fit=(1.0, .3), fine=.03), 0, .02 - .38 * k)) for k, t in enumerate(words)], y=0)


def leaf(m, s):
    """One leaf of the gate against the side of the way in: planks, straps, a row of studs."""
    x, y0, y1 = s * 1.58, .6, 2.15
    for j in range(6):
        a = y0 + (y1 - y0) * j / 6
        box(m, "bare", (min(x, x - s * .07), a, FLOOR + .05), (max(x, x - s * .07), a + (y1 - y0) / 6 - .008, FLOOR + 2.42), .006, tint=WOOD, vary=.12)
    for z in (.45, 1.3, 2.15):
        box(m, "iron", (min(x - s * .07, x - s * .085), y0 + .02, FLOOR + z - .05), (max(x - s * .07, x - s * .085), y1 - .02, FLOOR + z + .05), .003, tint="#3a2f2a")
        for k in range(6):
            a = y0 + (y1 - y0) * (k + .5) / 6
            box(m, "iron", (x - s * .085 - .012, a - .02, FLOOR + z - .02), (x - s * .085 + .012, a + .02, FLOOR + z + .02), .004, tint="#3a2f2a")
    for z in (.4, 1.25):
        box(m, "bare", (min(x, s * 1.645), y0 + .1, FLOOR + z), (max(x, s * 1.645), y0 + .25, FLOOR + z + .12), 0, tint=WOOD)


def bridge(m):
    """A timber deck on two walls of stone, a rail of iron, and the slab that leads to it from the street."""
    x0, x1 = APRON
    for a, b in ((x0, x0 + .5), (x1 - .5, x1)):
        box(m, "stone", (a, 19.0, -.6), (b, 22.3, .07), .015, hide="bk", tint="#9b948a", cut=1.1)
    n = 15
    for j in range(n):
        y = 18.98 + 3.3 * j / n
        box(m, "dock", (x0 - .06 + m.rnd(-.02, .02), y, .075), (x1 + .06 + m.rnd(-.02, .02), y + 3.3 / n - .012, FLOOR + m.rnd(-.004, .006)), .005, tint="#b5a48f", vary=.14)
    box(m, "stone", (x0, 22.3, -.6), (x1, 23., .06), .02, hide="bk", tint="#a39c90", cut=1.2)
    for x in (x0 + .06, x1 - .06):
        for y in (19.5, 20.85, 22.2):
            post(m, "bare", x, y, .05, 1.16, .11, tint="#8a7a68")
        for z in (.55, 1.08):
            beam(m, "bare", (x, 19.45, z), (x, 22.27, z), .05, .09, bevel=.006, tint="#8a7a68")
    for s, high in ((-1, 1.9), (1, 1.05)):
        post(m, "paint", s * 2.95, 22.51, -.5, high, .1, tint="white")
    with m.at(-2.95, 22.55, 1.45, turn=180):
        signs.lettered(m, [("FORT ZACHARY", "slab", "navy", 0, .27, .8, .11), ("GUNS . GHOSTS . BEACH", "block", "#8f3a33", 0, .1, .78, .07), ("OPEN 8 TO SUNSET", "block", "navy", 0, -.06, .78, .08), ("TICKETS IN THE YARD", "block", "navy", 0, -.24, .78, .065)], .98, .74, rim="navy", age=.35, back=True)


def parade_wall(m):
    """The face of the barracks: tall windows with stones over them, a door to each half, drainpipes, a bench by the wall."""
    with FRONT.yard(m):
        long = FRONT.inner
        mids = [x - END for x in BAYS]
        doors = (2, 8)
        spots = [(x, FLOOR + .7, 1.14, 2.0) for j, x in enumerate(mids) if j not in doors] + [(x, UPPER + .6, 1.14, 2.0) for x in mids] + [(mids[j], FLOOR, 1.25, 2.3) for j in doors]
        holes = [(x - w / 2, z, x + w / 2, z + h) for x, z, w, h in spots]
        face(m, K, [(0, -.1), (long, -.1), (long, 7.15), (0, 7.15)], [(long / 2, FLOOR, GATE)], holes, cut=1.15)
        with m.at(long / 2, 0, FLOOR):
            voussoirs(m, K, GATE)
        fill(m, spots)
        string(m, 0, long / 2 - 1.95, UPPER - .42), string(m, long / 2 + 1.95, long, UPPER - .42)
        clear = [*holes, (long / 2 - 2.2, 0, long / 2 + 2.2, 4.3)]
        runs(m, 0, long, 7.1, 16, clear, size=(.8, 1.8)), wear.band(m, "splash", 0, long, 0, .7, .8, holes=clear)
        wash(m, .5, long / 2 - 3, .1, 2.6, .3, clear=clear, tint="#c6b3a5"), missing(m, K, scattered(m, .3, long - .3, .4, 6.8, 46, clear))
        mend(m, K, mids[1] + 2.1, 1.1, 1.2, 14, "#d9b6b0")
        pipe(m, mids[3] + 2.25), pipe(m, mids[9] + 2.25)
        lived_in(m, [mids[j] for j in doors], ("MUSEUM", "STORES"))
        for x in (long / 2 - 2.7, long / 2 + 2.7):
            lamps.coach_lantern(m, x, 0, 2.7, .4, age=.5, plain=True)


def lived_in(m, doors, names):
    """What the two doors have about them: a name on the stone, a plant on each side, fire buckets on a rail, a hose reel's worth of old hooks."""
    for x, name in zip(doors, names):
        with m.at(x, -.035, FLOOR + 2.42):
            signs.lettered(m, [(name, "carved", "#4b463f", 0, 0, 1.1, .13)], 1.3, .2, tint="#bdb8ad", thick=.008, stuff="stone", age=.3)
        for s, plant in ((-1, "fern"), (1, "croton")):
            with m.at(x + s * .98, -.34, FLOOR):
                gardens.potted(m, plant, plain=True)
        beam(m, "bare", (x + 1.5, -.05, FLOOR + 1.34), (x + 2.75, -.05, FLOOR + 1.34), .05, .1, bevel=.005, tint=WOOD)
        for j in range(3):
            bucket(m, x + 1.75 + .38 * j, -.2, FLOOR + .98)


def fill(m, spots):
    """A sash or, in the tallest holes (x, foot, wide, high), a door, between a lintel and a sill of granite."""
    sash = Window(1.0, 1.95, trim=SASH, room="sheer", panes=(3, 2), case="wood", wide=.07, hood=None, age=.8, plain=True)
    door = Door(1.05, 2.15, "plank", "#4f6b63", knob="lever", step=False)
    for x, z, w, h in spots:
        with m.at(x, .13, z + .02):
            (sash if h < 2.2 else door).draw(m)
            for s in (-1, 1):          # a strip behind the joint of frame and brick
                m.quads("gloss", [[(s * u, .0195, v) for u, v in ((w / 2 + .01, -.02), (w / 2 - .03, -.02), (w / 2 - .03, h - .02), (w / 2 + .01, h - .02))][::-s]], tint=SASH)
        reveal(m, x - w / 2, z, x + w / 2, z + h, .15)
        box(m, "stone", (x - w / 2 - .14, -.03, z + h), (x + w / 2 + .14, .15, z + h + .24), .012, hide="f", tint=GRANITE, vary=.06)
        box(m, "stone", (x - w / 2 - .1, -.06, z - .13), (x + w / 2 + .1, .15, z + .001), .012, hide="f", tint=GRANITE, vary=.06)


def pipe(m, x):
    """A cast-iron rainwater pipe with a head like a bucket."""
    rod(m, "iron", (x, -.09, .25), (x, -.09, 6.6), .05, 7, tint="#4f6b63")
    box(m, "iron", (x - .16, -.2, 6.6), (x + .16, -.0, 6.95), .02, tint="#4f6b63")
    for z in (.6, 2.9, 5.2):
        box(m, "iron", (x - .09, -.15, z), (x + .09, 0, z + .06), .005, tint="#4f6b63")
    rod(m, "iron", (x, -.09, .27), (x, -.26, .12), .05, 7, tint="#4f6b63")


def roof(m):
    """A lean-to of old tin that drains to the yard, chimneys through it, brick at both ends."""
    x1, y0, y1 = 27.6, 12.62, 18.5
    low, high = 7.2, 8.02
    roofs.cover(m, "seam", [(-x1, y0, low), (x1, y0, low), (x1, y1, high), (-x1, y1, high)], tint="#b9b4ac")
    beam(m, "gloss", (-x1, y0 + .02, low - .08), (x1, y0 + .02, low - .08), .04, .16, bevel=0, tint=SASH)
    m.quads("paint", [[(-x1, 13.02, low - .1), (x1, 13.02, low - .1), (x1, y0 + .035, low - .15), (-x1, y0 + .035, low - .15)]], tint=SASH)
    for s in (-1, 1):                                                                       # the boards that close its eaves at both ends
        q = [(s * x1, y0 + .03, low - .15), (s * x1, 13.03, low - .1), (s * x1, 13.03, low + .05), (s * x1, y0 + .03, low)]
        m.quads("paint", [q if s > 0 else q[::-1]], tint=SASH)
    for a, b, foot in (((x1, 13.), (x1, 19.), LOW), ((-x1, 19.), (-x1, 13.), ROOF - .05)):
        with m.along(a, b):
            for rise in ([(0, foot), (5.5, foot), (5.5, 8.05), (0, 7.28)], [(5.5, foot), (6, foot), (6, TOP), (5.5, TOP)]):
                face(m, K, rise if a[1] < 15 else [(6 - u, z) for u, z in rise][::-1], cut=1.2)
    with m.along((-x1, 18.5), (x1, 18.5)):
        face(m, K, [(0, high - .1), (2 * x1, high - .1), (2 * x1, TOP), (0, TOP)], cut=3.)
    n = 29
    for j in range(n):
        a, b = x1 - 2 * x1 * j / n, x1 - 2 * x1 * (j + 1) / n
        slab(m, [(a - .004, 19.07), (b + .004, 19.07), (b + .004, 18.44), (a - .004, 18.44)], [TOP] * 4, .2, m.rnd(.84, 1.06))
    for x in (20.7, 7.2, -6.3, -19.8):
        chimney(m, x, 15.9)


def chimney(m, x, y):
    w, d, z0, z1 = .55, .36, 7.5, 8.78
    for a, b in (((w, d), (-w, d)), ((-w, d), (-w, -d)), ((-w, -d), (w, -d)), ((w, -d), (w, d))):
        with m.along((x + a[0], y + a[1]), (x + b[0], y + b[1])):
            long = math.dist(a, b)
            face(m, K, [(0, z0), (long, z0), (long, z1), (0, z1)])
    box(m, "stone", (x - w - .07, y - d - .07, z1), (x + w + .07, y + d + .07, z1 + .1), .015, tint=GRANITE)
    for s in (-.26, .26):
        rod(m, "terracotta", (x + s, y, z1 + .08), (x + s, y, z1 + .2), .1, 8)


def corners(m):
    """The roofs of the two corners beside the barracks, and the breast wall that goes on over them."""
    for s, z, stuff, paint in ((-1, ROOF, "cement", "#c3bbb2"), (1, LOW, "lawn", "#dde0cf")):
        a = [(s * 32.53, 17.5), (s * 27.6, 17.5), (s * 27.6, 12.97)]                                  # a little over the edge of the roof beside it
        floor(m, stuff, a if s > 0 else a[::-1], z + .004, tint=paint)
        ends = ((27.6, 17.5), (32.5, 17.5)) if s > 0 else ((-32.5, 17.5), (-27.6, 17.5))
        with m.along(*ends):
            face(m, K, [(0, z), (4.9, z), (4.9, z + 1), (0, z + 1)])
        if s < 0:                                                                                 # its end over the roof beside it, which is thicker than the wall there
            with m.along((-27.597, 17.5), (-27.597, 18.5)):
                face(m, K, [(0, 7.8), (1, 7.8), (1, z + 1), (0, z + 1)])
        inner = lambda x: max(17.44, 17.44 + (abs(x) - 32.44))
        xs = np.linspace(27.6 if s > 0 else 27.59, 34.07, 5)
        for p, q in zip(xs, xs[1:]):
            quad = [(s * (q - .004), 19.07), (s * (p + .004), 19.07), (s * (p + .004), inner(p)), (s * (q - .004), min(inner(q), 19.06))]
            slab(m, quad if s > 0 else quad[::-1], [z + 1] * 4, .2, m.rnd(.84, 1.06))
