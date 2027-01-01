"""A bridge to the planes: a ribbed tunnel hung at the building, a second one that slides out of it, and a cab with a bellows that closes on the plane's door.
All of it leans on one pair of wheels. The building is at +y, the plane at -y, the way for the feet at 3.1 as in the stand-in.

Eight of them stand at two airports, so the numbers on them are those of the thing itself (how high it is, its plate), not of a gate.
"""
import math

import numpy as np

from parts import fittings, lamps, rooftop, smart, steel, wear
from shop.solids import beam, box, lathe, rod, tube

from .airport_plan import CORAL, SUN, TEAL, members, words

WHITE, GREY, LINED, FLOOR = "#eceae2", "#5d6867", "#e9e6dc", 3.1
OUT, IN, CAB = (1.4, 3., 5.6), (1.2, 3.0, 5.4), (1.55, 2.98, 5.62)          # half the width, the underside and the top of the three parts
JOINT, NEAR, MOUTH = -.9, -3.75, -6.5


def walls(x, y0, y1):
    """The frames of the two long sides: how far along, from which point to which."""
    return ((x, y0), (x, y1)), ((-x, y1), (-x, y0))


def ribs(m, long, z0, z1, tint, pitch=.29, deep=.035):
    """Folded sheet with upright ribs, in a wall's frame."""
    n = max(2, round(long / pitch))
    u = np.concatenate([(k + np.array([0, .34, .5, .84])) * long / n for k in range(n)] + [[long]])
    y = np.append(np.tile([0, 0, deep, deep], n), 0)
    m.grid("seam", [[(a, b, z) for a, b in zip(u, y)] for z in (z0, z1)], tint=tint, vary=.03)


def sole(m, p, q, z):
    """Closes a ribbed wall below, where one walks under it and looks up between its ribs and its lining."""
    m.both("plastic", [[(p, y, z + .004), (q, y, z + .004)] for y in (.1, 0)], tint=GREY)


def side(m, long, z0, z1, windows, band=None):
    """One side of a tunnel: ribs below and above a strip of windows that one sees through, lined inside with white boards."""
    a, b = z0 + .98, z1 - .66
    stops = [0.] + [v for w in windows for v in w] + [long]
    for low, top, tint in ((z0, a, WHITE), (b, z1, WHITE)):
        ribs(m, long, low, top, tint)
        m.quads("plastic", [[(long, .1, low), (0, .1, low), (0, .1, top), (long, .1, top)]], tint=LINED)
    sole(m, 0, long, z0)
    for p, q in zip(stops[::2], stops[1::2]):
        ribs(m, q - p, a, b, WHITE) if q - p > 6 else box(m, "seam", (p, -.005, a), (q, .1, b), bevel=.006, hide="t", tint=WHITE)
        m.quads("plastic", [[(q, .098, a - .004), (p, .098, a - .004), (p, .098, a + .01), (q, .098, a + .01)]], tint=LINED)          # behind the joint under the post, whose edges are round
    for p, q in windows:
        members(m, "steel", [(p, a, q, a + .05), (p, b - .05, q, b)] + [(x - .03, a + .05, x + .03, b - .05) for x in np.linspace(p + .03, q - .03, round((q - p) / .95) + 1)], .0, .1, tint="#454e4f")
        smart.sheet(m, [(p, .05, a), (q, .05, a), (q, .05, b), (p, .05, b)], "#86a19b", .3)
        wear.band(m, "streaks", p, q, a, .7, .65, y=-.002)
    if band:
        box(m, "seam", (0, -.018, z0 + .08), (long, .0, z0 + .26), bevel=0, hide="f", cut=3, tint=band)


def lid(m, half, y0, y1, z0, z1, roof="#cfccc1"):
    """Roof, ceiling, floor and the steel under it."""
    for y, e in zip(np.linspace(y0, y1, round((y1 - y0) / 1.3) + 1), np.linspace(y0, y1, round((y1 - y0) / 1.3) + 1)[1:]):
        m.quads("seam", [[(-half, y, z1), (0, y, z1 + .05), (0, e, z1 + .05), (-half, e, z1)], [(0, y, z1 + .05), (half, y, z1), (half, e, z1), (0, e, z1 + .05)]], tint=roof, vary=.04)
        m.quads("plastic", [[(half - .1, y, z1 - .12), (-half + .1, y, z1 - .12), (-half + .1, e, z1 - .12), (half - .1, e, z1 - .12)]], tint="#f0eee6", vary=.03)
        m.quads("steel", [[(half - .1, y - .012, z1 - .1215), (-half + .1, y - .012, z1 - .1215), (-half + .1, y + .012, z1 - .1215), (half - .1, y + .012, z1 - .1215)]], tint="#8f958f")
        m.quads("canvas", [[(-half + .1, y, FLOOR), (half - .1, y, FLOOR), (half - .1, e, FLOOR), (-half + .1, e, FLOOR)]], tint="#7f868a")
        m.quads("steel", [[(half - .05, y, z0), (-half + .05, y, z0), (-half + .05, e, z0), (half - .05, e, z0)]], tint=GREY)
        beam(m, "steel", (-half, y + .075, z0 - .07), (half, y + .075, z0 - .07), .08, .14, bevel=0, tint=GREY)
    for s in (-1, 1):
        beam(m, "steel", (s * (half - .07), y0, z0 - .08), (s * (half - .07), y1, z0 - .08), .1, .18, bevel=.008, cut=2, tint=GREY)
        beam(m, "seam", (s * half, y0, z1 - .02), (s * half, y1, z1 - .02), .07, .1, bevel=.008, cut=2, tint=TEAL)


def tunnels(m):
    """The wide one and the narrow one that slides in it, with a collar of brushes where they meet."""
    for (half, z0, z1), y0, y1, gaps, paint in ((OUT, JOINT, 6.5, ((.35, 3.2), (3.5, 6.9)), CORAL), (IN, NEAR, JOINT, ((.5, 2.4),), None)):
        for k, (a, b) in enumerate(walls(half, y0, y1)):
            long = y1 - y0
            with m.along(a, b):
                side(m, long, z0, z1, gaps if k == 0 else [(long - q, long - p) for p, q in gaps][::-1], paint)
        lid(m, half, y0, y1, z0, z1)
    hoop(m, JOINT, .2, (1.47, 2.93, 5.7), (1.095, FLOOR + .012, 5.27), TEAL)
    hoop(m, 6.42, .17, (1.46, 2.95, 5.68), (1.28, FLOOR + .01, 5.44), "#bfbdb3")
    for s in (-1, 1):
        rails(m, s)
    words_on(m)


def rails(m, s):
    """A rail for the hand under the windows of the wide tunnel, and a strip of steel where the wheels of cases run along its walls."""
    x = s * (OUT[0] - .17)
    rod(m, "steel", (x, JOINT + .25, FLOOR + .8), (x, 6.3, FLOOR + .8), .022, 7, tint="silver")
    for y in (-.4, 1.2, 2.8, 4.4, 6.0):
        rod(m, "steel", (x, y, FLOOR + .8), (x + s * .075, y, FLOOR + .74), .011, 4, end="none", tint="silver")
    box(m, "steel", (min(x + s * .055, x + s * .075), JOINT + .1, FLOOR), (max(x + s * .055, x + s * .075), 6.3, FLOOR + .16), bevel=0, hide="bfk", cut=2, tint="#8d9493")


def hoop(m, y, w, outside, hole, tint):
    """A frame round a tunnel: how wide it is to either side, its foot and its head, and the same of the way through it."""
    (half, z0, z1), (inner, low, top) = outside, hole
    for s in (-1, 1):
        box(m, "seam", (min(s * half, s * inner), y - w / 2, z0), (max(s * half, s * inner), y + w / 2, z1), bevel=.01, tint=tint)
    for a, b in ((z0, low), (top, z1)):
        box(m, "seam", (-inner, y - w / 2, a), (inner, y + w / 2, b), bevel=0, hide="lr", tint=tint)


def words_on(m):
    """What is written along the tunnel for those who land, and the small print."""
    for a, b in walls(OUT[0] + .02, JOINT, 6.5):
        with m.along(a, b):
            long = 6.5 - JOINT
            box(m, "seam", (1.2, -.022, 3.36), (long - 1.2, .02, 3.86), bevel=.008, hide="f", cut=2.5, tint=TEAL)
            words(m, "BIENVENIDOS · WELCOME", "block", (4.3, .29), long / 2, 3.61, "#f2ecd9", -.026)
    with m.along(*walls(OUT[0] + .02, JOINT, 6.5)[0]):
        words(m, "ALTURA 2.9 M", "block", (1.7, .2), 1.3, 5.24, "#2b2f31", -.004, "paint")


def cab(m):
    """The head, a little wider, its controls behind raked glass on the left of whoever walks to the plane, and the bellows."""
    half, z0, z1 = CAB
    lid(m, half, MOUTH, NEAR, z0, z1)
    for k, (a, b) in enumerate(walls(half, MOUTH, NEAR)):
        with m.along(a, b):
            long = NEAR - MOUTH
            hole = (1.0, 1.85) if k == 0 else (.9, 2.55)
            for p, q in ((0, hole[0]), (hole[1], long)):
                ribs(m, q - p, z0, z1, WHITE) if p == 0 else shifted(m, p, q, z0, z1)
                m.quads("plastic", [[(q, .1, z0), (p, .1, z0), (p, .1, z1), (q, .1, z1)]], tint=LINED), sole(m, p, q, z0)
            box(m, "seam", (hole[0], 0, 5.27), (hole[1], .1, z1), bevel=0, hide="tlr", tint=WHITE)
            for x in hole:
                box(m, "seam", (x - .035, -.012, z0), (x + .035, .112, 5.27), bevel=0, hide="b", tint=WHITE)
            (door if k == 0 else booth)(m, *hole, z0)
    hoop(m, NEAR, .1, (half + .01, z0 - .01, z1 + .065), (IN[0] - .12, FLOOR + .01, IN[2] - .13), WHITE)
    hoop(m, MOUTH + .04, .1, (half + .01, z0 - .01, z1 + .065), (half - .12, FLOOR + .01, z1 - .13), WHITE)
    bellows(m)
    lathe(m, "steel", [(.2, FLOOR), (.2, FLOOR + .03), (.025, FLOOR + .05), (.025, FLOOR + .6)], -.62, -5.1, seg=10, limit=40, tint=GREY), lathe(m, "plastic", [(0, FLOOR + .6), (.18, FLOOR + .6), (.19, FLOOR + .66), (0, FLOOR + .69)], -.62, -5.1, seg=12, tint="#2f3233")
    lamps.downlights(m, [(0, -5., z1 - .125)]), lamps.downlights(m, [(0, y, 5.475) for y in (0, 2.4, 4.8)], lights=False)


def shifted(m, p, q, z0, z1):
    with m.at(p):
        ribs(m, q - p, z0, z1, WHITE)


def door(m, a, b, z0):
    """The crew's door to the stair."""
    box(m, "seam", (a, 0, z0), (b, .05, 5.25), bevel=.008, tint=SUN)
    members(m, "steel", [(a + .17, 4.27, a + .21, 4.98), (b - .21, 4.27, b - .17, 4.98), (a + .21, 4.27, b - .21, 4.31), (a + .21, 4.94, b - .21, 4.98)], -.018, 0, "f", tint="#454e4f")
    members(m, "plastic", [(a + .21, 4.31, b - .21, 4.94)], -.006, 0, "flrtb", tint="#33474c")
    members(m, "steel", [(b - .16, 4.0, b - .06, 4.05)], -.06, 0, tint="silver")
    wear.stain(m, "drip", (a + b) / 2, 4.25, .5, .9, .6)


def booth(m, a, b, z0):
    """Glass from the knee up that leans out at its head, so that the driver sees the plane's side and the wheels below."""
    box(m, "seam", (a, 0, z0), (b, .1, 3.75), bevel=0, hide="blr", tint=WHITE)
    low, top, out = 3.75, 5.25, -.28
    smart.sheet(m, [(a, 0, low), (b, 0, low), (b, out, top), (a, out, top)], "#7f9a94", .3)
    for x in np.linspace(a + .03, b - .03, 3):
        beam(m, "steel", (x, 0, low), (x, out, top), .05, .06, bevel=0, tint="#454e4f")
    for s, x in ((1, a), (-1, b)):
        for turn, u in ((-s, x), (s, x + s * .012)):
            m.quads("seam", [[(u, 0, low), (u, 0, top), (u, out, top), (u, out * .5, (low + top) / 2)][::turn]], tint=WHITE)
    box(m, "seam", (a - .06, out - .06, top), (b + .06, -.002, top + .07), bevel=.01, tint=TEAL)
    box(m, "steel", (a + .3, .098, 3.72), (b - .3, .58, 4.07), bevel=.02, tint="#3b4344")
    for k in range(5):
        box(m, "led", (a + .42 + k * .17, .22, 4.07), (a + .48 + k * .17, .28, 4.095), bevel=0, tint=("#e0604a", "#8fd08a", "#e5b23c")[k % 3])


def bellows(m):
    """Folds of grey cloth on hoops, pushed a little out of true by all the planes that touched it, and a bumper along the sill."""
    folds = 9
    rings = []
    for k in range(folds):
        r = 1. if k % 2 else .86
        y = MOUTH - .5 * k / (folds - 1)
        rings.append([(x * r + .012 * math.sin(k * 2.1 + z), y + .03 * math.sin(3 * x + z), 2.9 + (z - 2.9) * (r * .5 + .5)) for x, z in
                      ((-1.55, 2.9), (-1.7, 3.4), (-1.7, 4.3), (-1.7, 5.2), (-1.35, 5.68), (0, 5.72), (1.35, 5.68), (1.7, 5.2), (1.7, 4.3), (1.7, 3.4), (1.55, 2.9))])
    m.both("canvas", np.array(rings)[::-1], thick=.02, under="#7d8486", tint="#8b9294", vary=.05)
    box(m, "rubber", (-1.5, -6.98, 2.92), (1.5, -6.78, 3.1), bevel=.04, cut=.8, tint="#2c2e2f")
    box(m, "steel", (-1.45, -6.8, 3.0), (1.45, MOUTH + .02, 3.1), bevel=0, cut=1, tint="#8a9090")
    for x in np.arange(-1.3, 1.31, .52):
        m.quads("paint", [[(x, -6.79, 3.105), (x + .26, -6.79, 3.105), (x + .2, -6.55, 3.105), (x - .06, -6.55, 3.105)]], tint=SUN)


def drive(m):
    """Two columns that lift the head, on a cross of steel with four wheels; the lights and the bell that go when it moves."""
    y = -3.25
    for s in (-1, 1):
        box(m, "steel", (s * 1.1 - .17, y - .17, 1.25), (s * 1.1 + .17, y + .17, 2.95), bevel=.015, cut=1, tint=WHITE)
        box(m, "steel", (s * 1.1 - .12, y - .12, .62), (s * 1.1 + .12, y + .12, 1.25), bevel=.01, tint="#8d9493")
        box(m, "steel", (s * 1.1 - .2, y - .2, 1.2), (s * 1.1 + .2, y + .2, 1.32), bevel=.012, tint=SUN)
        rod(m, "steel", (s * .8, y, .75), (s * .8, y, 2.6), .045, 8, tint="#b9bdb9")
        for e in (-1, 1):
            wheel(m, s * 1.15, y + e * .36)
        box(m, "steel", (s * 1.02 - .1, y - .5, .28), (s * 1.02 - .02, y + .5, .46), bevel=.01, tint=GREY)
        with m.along((-1.3, y - .78), (1.3, y - .78)) if s < 0 else m.along((1.3, y + .78), (-1.3, y + .78)):
            guard_board(m)
    box(m, "steel", (-1.3, y - .22, .42), (1.3, y + .22, .68), bevel=.02, cut=1, tint=SUN)
    box(m, "steel", (-1.35, y - .2, 2.62), (1.35, y + .2, 2.9), bevel=.02, cut=1, tint=GREY)
    beam(m, "steel", (-1.1, y, .8), (1.1, y, 2.5), .05, .09, bevel=0, cut=1, tint=GREY), beam(m, "steel", (1.1, y + .06, .8), (-1.1, y + .06, 2.5), .05, .09, bevel=0, cut=1, tint=GREY)
    box(m, "steel", (-.42, y + .24, .5), (.42, y + .62, 1.0), bevel=.02, tint="#aeb1ab")
    for s in (-1, 1):
        lathe(m, "seam", [(0, 2.44), (.07, 2.44), (.075, 2.58), (.03, 2.62)], s * .55, y - .3, seg=9, tint="#d8832a"), rod(m, "steel", (s * .55, y - .3, 2.6), (s * .55, y - .3, 2.7), .02, 5, tint=GREY)


def guard_board(m):
    """Striped boards before the wheels, so that nobody gets a foot under them."""
    for k in range(10):
        x = k * .26
        box(m, "seam", (x, 0, .1), (x + .26, .02, .3), bevel=0, hide="lr" if 0 < k < 9 else "", tint=(SUN, "#2b2f31")[k % 2])
    for x in (.35, 2.25):
        beam(m, "steel", (x, .01, .2), (x, .58, .46), .04, .04, bevel=0, tint=GREY)


def wheel(m, x, y, r=.31, wide=.26):
    with m.at(x, y, r, lean=90):
        lathe(m, "rubber", [(.17, -wide / 2), (r - .04, -wide / 2), (r, -wide * .3), (r, wide * .3), (r - .04, wide / 2), (.17, wide / 2)], seg=18, limit=30, tint="#333435")
        lathe(m, "steel", [(0, -wide * .28), (.16, -wide * .28), (.17, -wide / 2)], seg=12, tint=WHITE), lathe(m, "steel", [(.17, wide / 2), (.16, wide * .28), (.05, wide * .28), (.04, wide * .5), (0, wide * .5)], seg=12, tint=WHITE)


def works(m):
    """Everything that hangs on it: the stair, the cooler for the plane with its yellow hose, loops of cable, the column at the building, lamps."""
    half = CAB[0]
    with m.at(half + .4, -4.5 + 3.95, 0, turn=180):
        steel.stair(m, FLOOR, 3.4, .66, tint=GREY, rail=SUN)
    steel.grating(m, half, -5.6, half + .76, -4.0, FLOOR, plain=True)
    for y in (-5.57, -4.03):
        beam(m, "steel", (half - .1, y, FLOOR - .08), (half + .76, y, FLOOR - .08), .06, .12, bevel=0, tint=GREY)
        beam(m, "steel", (half - .2, y, FLOOR - .6), (half + .66, y, FLOOR - .12), .05, .05, bevel=0, tint=GREY)
    beam(m, "steel", (half + .73, -5.6, FLOOR - .08), (half + .73, -4.0, FLOOR - .08), .06, .12, bevel=0, tint=GREY)
    steel.guard(m, [(half + .02, -5.57, FLOOR), (half + .73, -5.57, FLOOR), (half + .73, -4.0, FLOOR)], tint=SUN, plain=True)
    column(m)
    cooler(m)
    cables(m)
    lamps.floodlight(m, -1.0, MOUTH + .1, 2.8, tilt=55, turn=180, lights=True)
    with m.at(.7, .2, OUT[2] + .03):
        rooftop.condenser(m, .8, .8, .55)


def column(m):
    """Where the tunnel turns on its foot, at the building."""
    lathe(m, "steel", [(.62, 0), (.62, .05), (.3, .07), (.28, .5), (.28, 2.4), (.5, 2.75), (.9, 2.82), (.9, 2.9)], 0, 5.3, seg=16, limit=40, tint=WHITE)
    for k in range(8):
        a = math.pi / 4 * (k + .5)
        rod(m, "steel", (.5 * math.cos(a), 5.3 + .5 * math.sin(a), .04), (.5 * math.cos(a), 5.3 + .5 * math.sin(a), .11), .03, 6, tint="#8d9493")
    for z in (.5, .62, .74):
        lathe(m, "paint", [(.284, z), (.284, z + .06)], 0, 5.3, seg=16, tint=SUN)
    fittings.conduit(m, [(.0, 5.01, .3), (.0, 5.01, 2.4)], .03)


def cooler(m):
    """Cold air for the plane, slung under the tunnel, its hose in a basket."""
    box(m, "seam", (-.95, 1.9, 2.05), (.95, 3.9, 2.78), bevel=.03, cut=1, tint="#cdcbc0")
    for s in (-1, 1):
        for y in (2.1, 3.7):
            rod(m, "steel", (s * .85, y, 2.76), (s * .85, y, 2.95), .025, 5, end="none", tint=GREY)
        m.quads("dark", [[(s * .954, y0, 2.18), (s * .954, y1, 2.18), (s * .954, y1, 2.66), (s * .954, y0, 2.66)] for y0, y1 in [(2.1, 3.0)[::s]]], tint="#3a3e3e")
        for z in np.arange(2.22, 2.64, .07):
            y0, y1 = (2.1, 3.0)[::s]
            m.both("steel", [[(s * .985, y0, z), (s * .985, y1, z)], [(s * .956, y0, z + .05), (s * .956, y1, z + .05)]], thick=.0003, tint="#b5b4aa")          # one stands below them
    coil = [(.42 * math.cos(a), 1.35 + .34 * math.sin(a), 2.15 + a * .018) for a in np.linspace(0, 5.5 * math.pi, 40)]
    tube(m, "canvas", [(.42, 1.9, 2.35), (.44, 1.6, 2.2)] + coil, .105, 7, tint="#dcae3c")
    tube(m, "canvas", [coil[-1], (-.5, 1.3, 2.2), (-.62, 1.15, 1.2), (-.6, .95, .5), (-.45, .6, .12), (-.1, .2, .11)], .1, 7, tint="#dcae3c")
    for x in (-.6, .6):
        beam(m, "steel", (x, .9, 2.02), (x, 1.9, 2.02), .05, .05, bevel=0, tint=GREY)
        rod(m, "steel", (x, .9, 2.02), (x, .9, 2.95), .02, 5, end="none", tint=GREY)
    for y in (.95, 1.3, 1.65):
        beam(m, "steel", (-.6, y, 2.02), (.6, y, 2.02), .04, .03, bevel=0, tint=GREY)


def cables(m):
    """A curtain of cable on trolleys under the joint, which opens and folds as the tunnel moves."""
    for y in np.arange(-2.6, .5, .5):
        low = 2.2 + .12 * math.sin(y * 3)
        line = [(-.55, y, 2.88), (-.55, y + .06, low + .2), (-.55, y + .25, low), (-.55, y + .44, low + .2), (-.55, y + .5, 2.88)]
        tube(m, "rubber", line, .035, 5, end="none", tint="#2c2e2f"), tube(m, "rubber", [(x + .09, a, b + .03) for x, a, b in line], .025, 5, end="none", tint="#3b3d3e")
        box(m, "steel", (-.62, y - .05, 2.85), (-.4, y + .05, 2.95), bevel=0, tint="#b9bdb9")
    beam(m, "steel", (-.5, -2.9, 2.97), (-.5, 1.0, 2.97), .05, .05, bevel=0, tint="#8d9493")
    fittings.conduit(m, [(1.2, -2.8, 2.85), (1.2, 4.9, 2.85), (.3, 5.1, 2.6)], .03)
