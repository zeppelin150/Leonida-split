"""What everybody photographs before Fort East Martini: the anchor, the ship's bell on its frame, a painted sailor boy twice as high as a man, chain from post to post."""
import math

import numpy as np

from parts import gardens, lamps, marine_more, military_more, plants, plants_more, signs, signs_more, wear
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, post, rod, tube

from .lm_forts_ground import turf
from .lm_forts_east_plan import BACK, FLOOR, FRONT, LEFT, TIMBER

Y = 17.4
NAVY, CHAIN = "#27406b", "#6b4a3c"


def draw(m):
    ground(m)
    posts(m)
    anchor(m)
    bell(m)
    wall(m)
    sailor(m)
    side_signs(m)
    military_more.flagpole(m, 8.8, "flag_hueso", 1.4, x=2.95, y=18.95, z=.06, stones=False)


def ground(m):
    """A thin strip of salty grass, the slab to the door, a bed of beach stones for the anchor."""
    turf(m, [(-19.6, Y), (19.9, Y), (19.9, 19.98), (-19.6, 19.98)], .03, [([(4.3, 19.2), (11, 18.9), (19.9, 19.1)], .5)], dry=.9)
    box(m, "concrete", (-1.5, Y, -.6), (1.9, 19.98, FLOOR - .02), .015, hide="b", tint="#cbc5b6", cut=1.3)
    for a, b, c, d in ((-12.9, 19.28, -4.2, 19.46), (-12.9, Y + .02, -12.72, 19.28), (-4.38, Y + .02, -4.2, 19.28)):
        box(m, "concrete", (a, b, -.3), (c, d, .3), .02, hide="b", tint="#b8b1a2", cut=1.4)
    floor(m, "gravel", [(-12.72, Y), (-4.38, Y), (-4.38, 19.28), (-12.72, 19.28)], .2, cut=1.2, tint="#d9ccb4")
    for _ in range(26):
        gardens.stone(m, (m.rnd(-12.5, -4.6), m.rnd(17.6, 19.1), .22), m.rnd(.05, .15), plain=True)
    gardens.tuft(m, "grass", [(x, m.rnd(17.5, 19.9), .03) for x in [*np.arange(2.3, 19.8, .55), *np.arange(-19.4, -13, .6)]], .2, 2)
    for x, w in ((10.4, 1.5), (13.2, 1.1), (18.6, 1.3)):
        plants_more.shrub(m, "seagrape" if w > 1.2 else "silver", w, w * .95, x=x, y=17.95, z=.03)
    with m.along((19.7, Y), (-19.3, Y)):
        gardens.weeds(m, 14, .45, plain=True)


def posts(m):
    """Square concrete posts and a ship's chain that hangs from one to the next."""
    for run in (np.arange(4.4, 19.9, 2.2), np.arange(-19.3, -12.9, 2.1)):
        for x in run:
            post(m, "concrete", x, 19.72, -.5, .92 + m.rnd(-.03, .03), .19, tint="#c9c1b0")
        for a, b in zip(run, run[1:]):
            if m.chance(.15):
                continue
            pts = [(a + (b - a) * t, 19.6, .72 - .38 * (1 - (2 * t - 1) ** 2)) for t in np.linspace(.03, .97, 9)]
            marine_more.chain(m, pts, .15, CHAIN)


def anchor(m):
    """A ship's anchor four metres long, lying on one arm and its stock among the stones, its chain run out beside it."""
    look = dict(tint="#4a3f3a")
    foot, ring = np.array([-5.6, 18.5, .42]), np.array([-9.1, 18.2, 2.55])
    way = (ring - foot) / np.linalg.norm(ring - foot)
    beam(m, "rust", foot, ring, .26, .2, bevel=.03, taper=.72, **look)
    side = np.array([.45, .12, .88])
    side = side - way * (side @ way)
    side /= np.linalg.norm(side)
    for s in (-1, 1):                                                                       # the arms, a fluke on each
        pts = [foot + way * (.52 * (t ** 2)) * 1.3 + side * s * 1.25 * t for t in np.linspace(0, 1, 6)]
        pts = [(p[0], p[1], max(p[2], .2)) for p in pts]
        tube(m, "rust", pts, [.15, .14, .12, .1, .08, .05], 8, **look)
        tip, before = np.array(pts[-1]), np.array(pts[-3])
        across = np.cross(way, side)
        m.both("rust", [[tip + across * .03, tip - across * .03], [before + across * .24, before - across * .24]], **look)
    across = np.cross(way, side)
    at = ring - way * .38
    beam(m, "rust", at - across * .2 - side * 1.45 + 0 * across, at + side * 1.45, .13, .13, bevel=.02, **look)
    for s in (-1, 1):
        q = at + side * 1.42 * s - across * (.2 if s < 0 else 0)
        rod(m, "rust", q - side * .09, q + side * .09, .12, 9, **look)
    t = np.linspace(0, 2 * math.pi, 15)
    tube(m, "rust", [ring + way * (.24 + .26 * math.cos(a)) + side * .26 * math.sin(a) for a in t], .05, 7, **look)
    end = ring + way * .48
    marine_more.chain(m, [tuple(end), (end[0] - .1, end[1] + .05, 1.5), (end[0] - .16, end[1] + .15, .34), (end[0] - .8, end[1] + .5, .3), (end[0] - 1.9, end[1] + .2, .3), (end[0] - 2.7, end[1] + .55, .3)], .2, CHAIN)
    wear.stain(m, "mud", -7.1, 18.4, 3.6, .9, .5, .215, tint="#8a5a3c", flat=True)


def bell(m):
    """A bronze bell between two posts on a concrete block, green where the rain runs."""
    x, y = 5.7, 18.35
    box(m, "concrete", (x - .95, y - .5, -.3), (x + .95, y + .5, .28), .025, hide="b", tint="#bdb5a5")
    for s in (-1, 1):
        beam(m, "bare", (x + s * .72, y, .28), (x + s * .62, y, 1.62), .2, .2, bevel=.015, tint="#4a403a"), beam(m, "bare", (x + s * .68, y - .4, .3), (x + s * .66, y, .95), .1, .12, bevel=.01, tint="#4a403a")
    beam(m, "bare", (x - .88, y, 1.72), (x + .88, y, 1.72), .22, .2, bevel=.015, tint="#4a403a")
    lathe(m, "brass", [(.47, 0), (.5, .02), (.47, .1), (.38, .24), (.32, .45), (.29, .66), (.24, .8), (.12, .88), (0, .89)], x, y, .62, 24, limit=40, tint="#7c6a4c")
    for z, r in ((.2, .415), (.62, .31)):
        lathe(m, "brass", [(r - .02, -.02), (r, 0), (r - .02, .02)], x, y, .62 + z, 24, tint="#6c5d45")
    lathe(m, "dark", [(.44, .01), (.3, .3), (0, .5)][::-1], x, y, .62, 16)
    rod(m, "iron", (x, y, .52), (x, y, 1.1), .03, 7, tint="#2a2625"), lathe(m, "iron", [(0, -.07), (.07, 0), (0, .07)], x, y, .53, 9, tint="#2a2625")
    for s in (-1, 1):
        rod(m, "iron", (x + s * .08, y, 1.48), (x + s * .08, y, 1.64), .025, 6, tint="#2a2625")


# on the wall -----------------------------------------------------------------------------------------------------------------

def shield(w, h, top):
    """A board with a low round head between two shoulders."""
    a = np.linspace(0, math.pi, 11)
    return np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - .06), (w / 2 - .07, h / 2), *np.stack([.34 * w * np.cos(a), h / 2 + top * np.sin(a)], -1), (-w / 2 + .07, h / 2), (-w / 2, h / 2 - .06)])


def tower_mark(s):
    """The fort's tower as a small drawing: three teeth, a door."""
    return [[np.array([(-.5, -.5), (.5, -.5), (.42, .2), (.55, .2), (.55, .55), (.3, .55), (.3, .38), (.13, .38), (.13, .55), (-.13, .55), (-.13, .38), (-.3, .38), (-.3, .55), (-.55, .55), (-.55, .2), (-.42, .2)]) * s]]


def wall(m):
    """The white board, the black one about the doll, lanterns, a painted OPEN and the notices beside the door."""
    with FRONT.outside(m):
        door = FRONT.mids(7)[3][1]
        with m.at(door + 3.9, 0, 2.3):
            mark = [[loop + (0, .78) for loop in part] for part in tower_mark(.3)]
            signs.lettered(m, [("FORT EAST MARTINI", "western", NAVY, 0, .28, 1.95, .27), ("MUSEUM", "script", NAVY, 0, -.08, 1.3, .32), ("BUILT 1862 . DUG OUT 1950", "block", "#8f3a33", 0, -.36, 1.5, .09)], 2.2, 1.15, shield(2.2, 1.15, .42), tint="white", rim=NAVY, more=[("#8f3a33", mark)], age=.45)
        with m.at(door + 3.9, 0, 1.55):
            signs.lettered(m, [("OPEN DAILY", "block", NAVY, 0, 0, .9, .13)], 1.1, .22, tint="white", rim=NAVY, age=.4)
        with m.at(door + .1, 0, 3.05):
            face_ = [[circle(.33, 20) + (-1.05, 0)]]
            eyes = [[circle(.045, 9) + (-1.02 + d, .04)] for d in (-.12, .12)]
            white = [[circle(.085, 12) + (-1.05 + d, .05)] for d in (-.12, .12)]
            hair = [[np.array([(-1.05 + s * .36, .14), (-1.05 + s * .2, .14), (-1.05 + s * .27, -.02), (-1.05 + s * .34, -.16)][::-s])] for s in (-1, 1)]
            cap = [[np.array([(-1.4, .12), (-.7, .12), (-.74, .3), (-.9, .4), (-1.2, .4), (-1.36, .3)])]]
            mouth = [[np.array([(-1.13, -.16), (-.97, -.16), (-.97, -.14), (-1.13, -.14)])]]
            signs.lettered(m, [("THE DOLL", "slab", "white", .42, .17, 1.9, .32), ("LOOKS BACK", "heavy", "#e0559a", .42, -.2, 1.9, .3)], 3., 1., tint="#15151a", more=[("#c9ad8c", face_), ("#a8763f", hair), ("#e9e4d8", cap + white), ("#15151a", eyes + mouth)], age=.35)
        with m.at(door - 2.15, 0, 1.55):
            signs.lettered(m, [(c, "retro", ("#f2d34b", "white", "#6fb3b0", "white")[k], 0, .33 - .22 * k, .3, .18) for k, c in enumerate("OPEN")], .42, 1.02, tint="#b8302f", rim="#f2d34b", age=.25)
        signs_more.notice(m, "notice", door - 1.35, 1.9, .3)
        lamps.coach_lantern(m, door + 1.55, 0, 2.55, .62, age=.5), lamps.coach_lantern(m, door - 1.55, 0, 2.55, .62, age=.5, lights=True)
        wear.stain(m, "drip", door + 2.1, 2.5, .9, 1.2, .5)


def side_signs(m):
    """Blue boards between the windows on the side to the beach road, and the old advertisement painted on the bricks at the back."""
    with LEFT.outside(m):
        for x, word in ((9.25, "WRECKS"), (18.05, "CIGARS"), (26.85, "GHOSTS")):
            with m.at(x, 0, 1.75):
                signs.lettered(m, [(c, "block", "white", 0, 1.05 - 2.1 * (k + .5) / len(word), .5, min(.3, 1.8 / len(word))) for k, c in enumerate(word)], .8, 2.5, tint="#5b9fc0", rim="white", age=.4)
    with BACK.outside(m):
        signs_more.painted(m, "SEE THE DOLL", 30.6, 3.0, .66, "slab", "#d9d0bd", edge=None, left=.85, y=-.006), signs_more.painted(m, "THE DOOR IS IN FRONT", 30.9, .45, .36, "block", "#d9d0bd", edge=None, left=.85, y=-.006)
    with LEFT.outside(m), m.at(31.6, 0, 0):
        plants.climber(m, 2.2, 3.9, "ivy", cover=.6, plain=True)


BOY = [(0, 3.42), (.2, 3.4), (.31, 3.28), (.3, 3.1), (.27, 2.86), (.13, 2.72), (.3, 2.66), (.5, 2.5), (.74, 2.12), (1., 1.86), (1.08, 1.7), (.93, 1.6), (.68, 1.8), (.48, 2.06), (.43, 1.6), (.47, 1.3), (.42, .7), (.37, .2), (.52, .07), (.48, 0), (.1, 0), (.09, .5), (.05, 1.15)]


def sailor(m):
    """A sailor boy sawn from planks and painted long ago; the sun has taken most of it."""
    half = np.array(BOY)
    shape = np.concatenate([half[1:][::-1], half[:1], half[1:] * (-1, 1)])
    both = lambda pts: [[np.array(pts, float)], [(np.array(pts, float) * (-1, 1))[::-1]]]
    face_ = [[circle(.215, 22) * (1, 1.12) + (0, 2.96)]]
    collar = both([(.05, 2.68), (.3, 2.63), (.42, 2.5), (.2, 2.42), (.02, 2.2), (.02, 2.32)])
    cuffs = both([(.72, 2.06), (.8, 2.14), (.7, 1.9), (.63, 1.96)][::-1]) + both([(.06, .3), (.4, .3), (.39, .2), (.06, .2)][::-1])
    band = [[np.array([(-.3, 3.14), (.3, 3.14), (.305, 3.22), (-.305, 3.22)])]]
    eyes = [[circle(.035, 9) + (d, 3.0)] for d in (-.08, .08)] + [[np.array([(-.07, 2.83), (.07, 2.83), (.05, 2.81), (-.05, 2.81)][::-1])]]
    seams = [[np.array([(x - .006, a), (x + .006, a), (x + .006, b), (x - .006, b)])] for x, a, b in ((0, 1.2, 2.18), (.2, .35, 2.4), (-.2, .35, 2.4), (.36, 1.3, 2.4), (-.36, 1.3, 2.4))]
    belt = [[np.array([(-.43, 1.5), (.43, 1.5), (.43, 1.53), (-.43, 1.53)])]]
    with FRONT.outside(m), m.at(31.6, -.1, .2):
        signs.lettered(m, [], shape=shape, tint="#c9c0aa", thick=.05, stuff="paint", back=True,
                       more=[("#b08a68", face_), ("#4b6a94", collar), ("#4b6a94", cuffs), ("#3a5076", band), ("#2b2624", eyes), ("#8d8370", seams), ("#6f6858", belt)])
        for x, z, w, h in ((-.2, 2.6, .5, 1.3), (.25, 1.5, .4, 1.2), (-.3, 1.4, .3, .9), (.0, 3.1, .5, .7)):
            wear.stain(m, "drip", x, z, w, h, .6, y=-.056)
        for z in (1.2, 2.2):
            box(m, "bare", (-.3, 0, z), (.3, .1, z + .08), 0, hide="f", tint=TIMBER)
