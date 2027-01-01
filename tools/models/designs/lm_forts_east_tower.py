"""The tower of Fort East Martini: blind brick with slits in threes, a broken crown, and a vaulted way through its foot where the museum keeps its doll."""
import math

import numpy as np

from parts import household_more, lamps, plants_more, signs, wear
from shop.outline import grow
from shop.solids import beam, box, floor, lathe, post, rod, tube

from .lm_forts_brick import Arch, core, face, inside, lining, mend, missing, net, ragged, roots, runs, scattered, voussoirs
from .lm_forts_cells import GRANITE, loophole
from .lm_forts_east_plan import FLOOR, K, TOWER
from .lm_forts_ground import clumps, haze, rained

WAY = Arch(2.6, 1.75, 1.1, 12)
HALL = Arch(6.2, 2., 2.1, 16)
NICHE = (1.15, .6, .8, .5)                                        # sill, width, height, depth
SPRUNG = 9.55                                                     # where the breast wall on top begins
Y0, Y1, Y2, Y3 = 7.7, 2.7, -4.2, -9.3


def draw(m):
    for k in range(4):
        side(m, TOWER[k], TOWER[(k + 1) % 4], k)
    crown(m)
    for a, b in (((8.7, Y0), (-8.3, Y0)), ((-8.3, Y3), (8.7, Y3))):
        way_in(m, a, b, Y0 - Y1 if a[1] > 0 else Y2 - Y3)
    hall(m)
    doll(m)


def side(m, a, b, k):
    """One face: two rows of slits in threes between courses that stand out, salt at its foot, rain marks from the crown."""
    with m.along(a, b):
        long, door = math.dist(a, b), k in (0, 2)
        slits = threes(2.6, 1.15, (3.1, 13.9) if door else (3.1, 8.5, 13.9)) + threes(6.5, 1.3, (3.1, 8.5, 13.9))
        face(m, K, [(0, -.6), (long, -.6), (long, SPRUNG), (0, SPRUNG)], [(long / 2, FLOOR, WAY)] * door, slits, cut=1.2)
        for q in slits:
            loophole(m, *q)
        band(m, long, 5.15, 2)
        for j in range(3):
            box(m, K.stuff, (-.05 * (j + 1), -.05 * (j + 1), SPRUNG - .3 + .1 * j), (long - .018, .02, SPRUNG - .2 + .1 * j), 0, hide="f", tint="#a07f8a", cut=1.6)
        clear = slits + [(long / 2 - 2, 0, long / 2 + 2, 3.6)] * door + [(10.3, 5.2, 12.1, 7.7)] * (not door)
        runs(m, .3, long - .3, SPRUNG - .35, 9, clear, size=(1.4, 3.6), strength=.8)
        wear.band(m, "splash", 0, long, 0, .8, .8, holes=clear)
        haze(m, .2, long - .2, .05, 5., .27, clear=clear, drift=11), haze(m, .2, long - .2, 5.4, SPRUNG - .4, .17, clear=clear, drift=12)
        ties(m, (5.8, 11.2)[:1 + door], 5.62)
        if not door:
            walled_up(m, 11.2)
        scaffold(m, long, clear)
        mend(m, K, m.pick([5.2, 11.]) if door else 16., m.rnd(5.7, 7.2), 1.3, 18, "#c6b2ca")


def scaffold(m, long, clear):
    """The holes that the bricklayers' poles left, in rows, and the odd brick that has dropped out."""
    poles = [(x + m.rnd(-.1, .1), z) for z in (1.5, 4.3, 5.9, 8.6) for x in np.arange(1., long, 2.1)]
    missing(m, K, [p for p in poles if not inside(*p, clear, .35, .4)], w=.14)
    missing(m, K, scattered(m, .4, long - .4, .5, 9., 26, clear))


def ties(m, xs, z):
    """Iron stars on the ends of the rods that hold the floor in: put in after a storm had moved the walls, and weeping rust since."""
    for x in xs:
        for turn in (45, 135):
            with m.at(x, 0, z):
                c, s = math.cos(math.radians(turn)) * .3, math.sin(math.radians(turn)) * .3
                beam(m, "rust", (-c, -.03 - .012 * (turn > 90), -s), (c, -.03 - .012 * (turn > 90), s), .09, .03, bevel=0, tint="#8d6a5c")
        rod(m, "rust", (x, .02, z), (x, -.085, z), .05, 6, tint="#a3745c")
        wear.stain(m, "drip", x, z - .1, .34, 1.1, .9, tint="#9a5a36")


def walled_up(m, x):
    """A door on the upper floor that led to a wooden bridge: walled up with other bricks, its sill and the two stones of the bridge left."""
    with m.at(x, 0, 5.35):
        a = Arch(1.35, 1.75, .3, 8)
        q = [(-a.w / 2, 0), (a.w / 2, 0), *a.bow()]
        face(m, K, q, y=-.004, tint="#8f84a6", cut=1.)
        for s in (-1, 1):
            m.quads("concrete", [[(s * a.w / 2 - .018, -.006, 0), (s * a.w / 2 + .018, -.006, 0), (s * a.w / 2 + .018, -.006, a.spring), (s * a.w / 2 - .018, -.006, a.spring)]], tint="#33231f")
            box(m, "stone", (s * .62 - .14, -.42, -.55), (s * .62 + .14, .05, -.27), .03, tint=GRANITE, vary=.08)
        voussoirs(m, K, a, 0, 0, 0, (.22,))
        box(m, "stone", (-.85, -.07, -.03), (.85, .05, .1), .015, hide="f", tint=GRANITE)
        wear.stain(m, "drip", .1, -.03, 1.3, 1.6, .6)


def threes(z, high, mids):
    """Slits in groups of three about each of mids, as holes."""
    return [(x + d - .11, z, x + d + .11, z + high) for x in mids for d in (-.72, 0, .72)]


def band(m, long, z, rows):
    for k in range(rows):
        box(m, K.stuff, (-.04 * (k + 1), -.04 * (k + 1), z + k * .1), (long + .002, .0, z + (k + 1) * .1), 0, hide="f", tint="#a5848f", cut=1.6)


def crown(m):
    """The breast wall on top, down to a stump in places, and the roof inside it with what the museum has up there."""
    out = np.array(grow(TOWER, .15))
    points = ([(0, 10.6), (5.4, 10.6), (5.9, 10.), (9.4, 9.95), (9.9, 10.6), (17.3, 10.6)], [(0, 10.6), (9, 10.6), (11, 10.3), (13, 10.6), (17.3, 10.6)],
              [(0, 10.6), (3, 10.5), (4.5, 9.8), (8, 9.75), (9.5, 10.5), (17.3, 10.6)], [(0, 10.6), (6.5, 10.6), (7, 10.1), (9, 10.05), (9.4, 10.6), (17.3, 10.6)])
    for k in range(4):
        with m.along(out[k], out[(k + 1) % 4]):
            line = [(x - .7 * (x > 17), z) for x, z in points[k]]
            ragged(m, K, line, .7, foot=SPRUNG, ends="lr", cut=1.3, ragged_=.5)
    with m.along(out[2], out[3]):
        core(m, [(3.6, 10.1), (6, 9.8), (9, 10.2)], .55, .2, y=.06)
    floor(m, "cement", grow(TOWER, -.5), SPRUNG, cut=2.6, tint="#a39a90")
    shed(m)
    with m.at(0, 0, SPRUNG + .002):
        rained(m, -6.5, 7, -7.5, 6., 14)
        clumps(m, [(-7.3, m.rnd(-8, 6)) for _ in range(5)] + [(m.rnd(-7, 7.6), 6.8) for _ in range(5)], 0, .24, 5, ("straw", "grass"))
    household_more.telescope(m, .5, 6.1, SPRUNG, 8, aim=4)
    with m.along(TOWER[0], TOWER[1]):                                                       # a strangler fig in the notch of the crown, over the front door
        roots(m, 7.3, 9.95, 7, 1.5, 5.45, .06, y=-.15)
        with m.at(7.3, .1, 9.9):
            plants_more.shrub(m, "wild", 1.7, 1.5)
    for x, y, w in ((-5.6, 4.6, 2.2), (4.8, 5.2, 1.8), (-5.8, -5.4, 2.)):
        for s in (-1, 1):
            box(m, "concrete", (x + (s - 1) * w / 4 + .01, y - .6, SPRUNG), (x + (s + 1) * w / 4 - .01, y + .6, SPRUNG + .78), .02, tint="#d6cfbd", vary=.05)


def shed(m):
    """The little house over the stair: dark boards, a flat roof of tin, a shut door."""
    x0, y0, x1, y1, z = 1.5, -4.9, 5.1, -1.5, SPRUNG
    for a, b in (((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        with m.along(a, b, z):
            long = math.dist(a, b)
            n = round(long / .3)
            m.quads("bare", [[(long * j / n + .004, 0, 0), (long * (j + 1) / n - .004, 0, 0), (long * (j + 1) / n - .004, 0, 1.25), (long * j / n + .004, 0, 1.25)] for j in range(n)], tint="#6a554c", vary=.16)
            m.quads("dark", [[(0, .01, 0), (long, .01, 0), (long, .01, 1.25), (0, .01, 1.25)]])
    box(m, "zinc", (x0 - .15, y0 - .15, z + 1.25), (x1 + .15, y1 + .15, z + 1.33), .01, tint="#8d8a84")


# inside ---------------------------------------------------------------------------------------------------------------------

def way_in(m, a, b, deep):
    """A way in from the yard: granite at its mouth, a long barrel vault, three niches on each side that were slits for muskets."""
    half = WAY.w / 2
    with m.along(a, b, FLOOR), m.at(math.dist(a, b) / 2, 0, 0):
        voussoirs(m, K, WAY, 0, 0, 0, (.22, .22, .22))
        lining(m, K, WAY, 0, deep, jambs=False, lip=(.002, .002))
        for s, p, q in ((-1, (-half, 0), (-half, deep)), (1, (half, deep), (half, 0))):
            with m.along(p, q):
                niches(m, deep)
            for z in (.2, .9):
                rod(m, "chrome", (s * .92, .6, z + .1), (s * .92, deep - .1, z + .1), .022, 6, tint="#9a958c")
            for y in np.linspace(.65, deep - .15, 4):
                rod(m, "chrome", (s * .92, y, .05), (s * .92, y, 1.), .022, 6, tint="#9a958c")
            box(m, "stone", (s * 1.4975 - .2225, -.06, 0), (s * 1.4975 + .2225, .3, 1.1), .015, hide="f", tint=GRANITE, vary=.06)
        floor(m, "stone", [(-1.3, 0), (1.3, 0), (1.3, deep), (-1.3, deep)], 0, cut=1.6, tint="#8f857a")
        for j in range(round((deep - .5) / .19)):
            y = .45 + .19 * j
            box(m, "dock", (-1.0, y, .02), (1.0, y + .18, .07), 0, hide="b", tint="#8a7362", vary=.14)
        lamps.bulb(m, 0, deep * .5, WAY.h - .02, .05, .3)


def niches(m, deep):
    """One side of the way with its three niches, in its own frame."""
    sill, w, h, d = NICHE
    high = min(sill + h, WAY.spring - .02)
    holes = [(deep * f - w / 2, sill, deep * f + w / 2, high) for f in (.2, .5, .8)]
    face(m, K, [(0, 0), (deep, 0), (deep, WAY.spring), (0, WAY.spring)], holes=holes, cut=1.2)
    for q in holes:
        niche(m, *q, d)


def niche(m, a, b, c, d, deep):
    """A square hole in the side of the way, with a worn stone for its sill and an old beam over it."""
    for q, n in (([(a, 0), (a, deep)], 1), ([(c, 0), (c, deep)], -1)):
        net(m, K, [[(x, y, z) for x, y in q] for z in (b, d)], (n, 0, 0), [[(y, z) for _, y in q] for z in (b, d)])
    face(m, K, [(a, b), (c, b), (c, d), (a, d)], y=deep, tint="#7d605a")
    m.quads("bare", [[(a, 0, d), (a, deep, d), (c, deep, d), (c, 0, d)]], tint="#4a3c35")
    box(m, "stone", (a - .06, -.04, b - .1), (c + .06, deep + .015, b), .012, hide="f", tint="#8d857a")


def hall(m):
    """The room in the middle of the tower, one high vault from wall to wall."""
    long = Y1 - Y2
    with m.along((8.7, Y1), (-8.3, Y1), FLOOR), m.at(8.5, 0, 0):
        lining(m, K, HALL, 0, long, cut=1.3)
        half = [(-HALL.w / 2, 0), (HALL.w / 2, 0), *HALL.bow()]
        face(m, K, half, [(0, 0, WAY)], flip=True)
        with m.at(0, long, 0):
            face(m, K, half, [(0, 0, WAY)])
            voussoirs(m, K, WAY, 0, 0, 0, (.22, .22), True)
        with m.at(0, 0, 0, turn=180):
            voussoirs(m, K, WAY, 0, 0, 0, (.22, .22), True)
        floor(m, "brickfloor", [(-HALL.w / 2, 0), (HALL.w / 2, 0), (HALL.w / 2, long), (-HALL.w / 2, long)], 0, cut=1.7, tint="#a58a80")
        for s in (-1, 1):
            lamps.bulb(m, s * 1.9, long / 2, 3.45, .05, .7)
    for s in (-1, 1):                                                                       # what the walls of the room show: letters to the doll in frames, two old plans
        a, b = ((3.3, Y1), (3.3, Y2)) if s > 0 else ((-2.9, Y2), (-2.9, Y1))                # the frame whose outside is the inside of the room
        with m.along(a, b, FLOOR):
            for j in range(4):
                with m.at(1.1 + j * 1.5, -.01, 1.5):
                    sheet(m, j + 4 * (s > 0))


def sheet(m, j):
    """A frame with a letter in it, each in another hand."""
    words = (("DEAR SAILOR", "I AM SORRY", "I TOOK A PICTURE"), ("PLEASE", "GIVE MY LUCK", "BACK"), ("WE LAUGHED", "THE CAR BROKE", "SORRY"), ("NEVER", "AGAIN", "SORRY SIR"))[j % 4]
    signs.lettered(m, [(t, ("hand", "marker", "typed", "script")[(j + k) % 4] if k == 0 else ("hand", "typed")[j % 2], "#2f3440", 0, .14 - .14 * k, .42, .085) for k, t in enumerate(words)],
                   .56, .5, tint="#e9dfc6", rim="#3a2c25", age=.2)


def doll(m):
    """A sailor doll as big as a child of four, on a chair in a glass case, a sailor's eyes on everybody who comes in by the front."""
    with m.at(.2, -2.9, FLOOR, turn=180):
        box(m, "varnish", (-.62, -.5, 0), (.62, .5, .62), .02, hide="b", tint="#4a2f22")
        box(m, "varnish", (-.66, -.54, .62), (.66, .54, .68), .015, tint="#3d261c")
        for x in (-.6, .6):
            for y in (-.48, .48):
                post(m, "varnish", x, y, .68, 2.05, .045, bevel=0, tint="#3d261c")
        box(m, "varnish", (-.64, -.52, 2.05), (.64, .52, 2.13), .015, tint="#3d261c")
        pane = lambda a, b: m.quads("glass", [[(*a, .68), (*b, .68), (*b, 2.05), (*a, 2.05)]], tint="#dfeaea", fade=.07)
        pane((-.58, -.48), (.58, -.48)), pane((.6, -.46), (.6, .46)), pane((-.6, .46), (-.6, -.46)), pane((.58, .48), (-.58, .48))
        with m.at(0, .06, .68):
            figure(m)
        with m.at(0, -.545, .36):
            signs.lettered(m, [("THE LITTLE SAILOR", "slab", "#3d261c", 0, .07, .78, .1), ("ASK BEFORE YOU TAKE HIS PICTURE", "typed", "#3d261c", 0, -.07, .78, .06)], .9, .3, tint="#e5d5a8", rim="#3d261c", age=.15)
        lamps.bulb(m, 0, -.2, 2.03, .03, .03)
    for s in (-1, 1):                                                                       # brass posts with a rope before the case
        lathe(m, "brass", [(.14, 0), (.14, .03), (.03, .06), (.025, .88), (.05, .92), (0, .98)], .2 + s * .95, -1.75, FLOOR, 10)
    pts = [(.2 + .95 * t, -1.75, FLOOR + .88 - .22 * (1 - t * t)) for t in np.linspace(-1, 1, 9)]
    tube(m, "canvas", pts, .022, 6, tint="#7a2a2e")


def figure(m):
    """The doll himself: straw head under a white cap, white suit with a blue collar, a toy dog on his knee."""
    white, skin, blue = "#d9d2c0", "#b59472", "#33456b"
    for x in (-.2, .2):
        for y in (-.1, .24):
            post(m, "bare", x, y, 0, .3, .035, bevel=0, tint="#6a4f3c")
    box(m, "bare", (-.23, -.13, .3), (.23, .27, .33), .005, tint="#6a4f3c"), box(m, "bare", (-.22, .23, .33), (.22, .26, .85), .005, tint="#6a4f3c")
    for s in (-1, 1):
        beam(m, "canvas", (s * .08, .1, .39), (s * .1, -.16, .39), .1, .1, bevel=.02, tint=white), beam(m, "canvas", (s * .1, -.17, .4), (s * .1, -.2, .14), .085, .085, bevel=.02, tint=white)
        box(m, "gloss", (s * .1 - .045, -.3, .05), (s * .1 + .045, -.15, .13), .02, tint="#2a2320")
        beam(m, "canvas", (s * .17, .1, .72), (s * .25, -.0, .53), .08, .08, bevel=.02, tint=white), beam(m, "canvas", (s * .25, .01, .53), (s * .1, -.14, .48), .07, .07, bevel=.02, tint=white)
        lathe(m, "smooth", [(0, -.035), (.03, -.02), (.035, 0), (.03, .02), (0, .035)], s * .08, -.16, .485, 7, tint=skin)
    lathe(m, "canvas", [(.13, 0), (.15, .1), (.16, .25), (.13, .36), (.05, .4)], 0, .11, .36, 12, tint=white)
    m.quads("canvas", [[(-.15, -.035, .74), (0, -.06, .58), (0, -.055, .66), (-.08, -.02, .775)], [(0, -.06, .58), (.15, -.035, .74), (.08, -.02, .775), (0, -.055, .66)]], tint=blue)
    lathe(m, "smooth", [(0, -.15), (.07, -.13), (.115, -.06), (.125, .02), (.11, .09), (.06, .14), (0, .15)], 0, .1, .9, 14, limit=80, tint=skin)
    lathe(m, "canvas", [(.13, 0), (.14, .04), (.17, .07), (.15, .11), (0, .13)], 0, .1, .96, 14, tint="#e6e0d0"), lathe(m, "canvas", [(.134, .0), (.144, .04)], 0, .1, .958, 14, tint=blue)
    for s in (-1, 1):
        for r, y, stuff, tint in ((.026, -.006, "smooth", "#4e3a2e"), (.019, -.019, "gloss", "#e2dccb"), (.0125, -.0285, "gloss", "#0c0a0a")):       # hollows, glass balls, pupils
            lathe(m, stuff, [(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 7)], s * .045, y, .915, 10, limit=70, tint=tint)
    box(m, "smooth", (-.012, -.035, .868), (.012, -.01, .898), .006, tint="#a5825f"), box(m, "dark", (-.03, -.016, .838), (.03, -.0, .844), 0)
    with m.at(0, -.1, .46):                                                                  # the dog
        beam(m, "canvas", (-.09, 0, .05), (.07, 0, .06), .07, .08, bevel=.02, tint="#8a6a4a"), box(m, "canvas", (.05, -.05, .07), (.14, .04, .15), .02, tint="#8a6a4a")
        for s in (-1, 1):
            box(m, "canvas", (.07, s * .04 - .015, .14), (.1, s * .04 + .015, .19), .006, tint="#5d4532")
