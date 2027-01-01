"""The banking hall of the Second National Bank as far as one sees into it from its door: a marble counter with brass wickets, and behind it the round steel door of the
vault, which has been opened by strangers four times."""
import math

import numpy as np

from parts.mouldings import blocks, moulding
from parts.gardens import potted
from parts.rooms import lamp, pendant
from parts.walls import reveals
from shop import letters
from shop.outline import arc, circle, grow, lines, oblong
from shop.solids import box, floor, lathe, panel, rod, tube

from .lm_brick_bank_plan import DOOR, GATE, HALF, LINTEL, STEP, WOOD

NEAR, BACK, HIGH, COUNTER = .32, 6.3, 3.3, 4.1          # where the hall starts and ends, going in; its height; where the counter stands
PLAN = [(-.92, NEAR), (-1.72, 1.2), (-1.72, BACK), (1.72, BACK), (1.72, 1.2), (.92, NEAR)]
DADO, WALL, BRASS = "#a8b3a2", "#d9cba6", "#c39a4a"


def lobby(m):
    with m.along(*DOOR), m.at(HALF, 0, STEP):
        shell(m), counter(m), vault(m), visitors(m)
        for y in (2.1, 5.2):
            pendant(m, 0, y, HIGH, .7, .24, "cream")
        queue(m)
        for x, y in ((-1.3, 1.5), (1.35, 3.5)):
            with m.at(x, y):
                potted(m, "areca" if x < 0 else "fern", "concrete", .42, .4, plain=True)


def shell(m):
    """Its chequered floor, its ceiling, and walls of green marble with cream over them."""
    floor(m, "checker", PLAN[::-1], .012, cut=1.2, tint="#d8d4c6"), floor(m, "smooth", PLAN[::-1], HIGH, cut=1.2, flip=True, tint="cream")
    with m.along(PLAN[-1], PLAN[0]):
        door = (.92 - GATE, -.1, .92 + GATE, LINTEL - STEP)
        panel(m, "smooth", [(0, 0), (1.84, 0), (1.84, HIGH), (0, HIGH)], [door], tint=WALL)
        reveals(m, [door], .0195, "smooth", WALL, "lrt")
    for k, (a, b) in enumerate(zip(PLAN, PLAN[1:])):
        with m.along(a, b):
            long = math.dist(a, b)
            for z0, z1, stuff, tint, y in ((0, 1.2, "marble", DADO, -.025), (1.2, HIGH, "smooth", WALL, 0.)):
                along = lines(y * (k == 0), long - y * (k == len(PLAN) - 2), 1.1)          # the marble stands out: beside the door it runs on to the wall there
                m.grid(stuff, [[(x, y, z) for x in along] for z in lines(z0, z1, 1.1)], tint=tint)
            for kind, z, high, out, stuff, tint in (("base", 0, .16, .03, "marble", "#5d6a5e"), ("shelf", 1.18, .06, .05, "marble", "#5d6a5e"), ("cornice", HIGH - .24, .24, .18, "smooth", "cream")):
                moulding(m, [(0, 0), (long, 0)], kind, z, high, out, joint=0, stuff=stuff, tint=tint)          # a bare length would turn back out through the wall


def counter(m, x0=-1.72, x1=1.0):
    """A marble front in panels with a shelf on it, and a brass screen with three wickets under little crests."""
    y = COUNTER
    box(m, "marble", (x0, y, 0), (x1, y + .5, 1.02), bevel=.01, hide="bt", tint="#7d8f82")
    box(m, "marble", (x0, y - .07, 1.02), (x1 + .05, y + .56, 1.08), bevel=.012, tint="#e0d9c8")
    count, z0, z1 = 3, 1.08, 1.82
    wide = (x1 - x0) / count
    for k in range(count):
        mid = x0 + wide * (k + .5)
        with m.at(mid, y):
            box(m, "marble", (-wide * .38, -.02, .2), (wide * .38, 0, .86), bevel=.012, hide="f", tint="#a8b3a2")
            wicket(m, wide, z0, z1)
    lamp(m, x1 - .2, y + .3, 1.08, .42, "bottle", .13, "lamp", 10)
    box(m, "varnish", (x1 + .1, y + .1, 0), (x1 + .62, y + .14, .95), bevel=.01, tint=WOOD)          # the gate to the back


def wicket(m, wide, z0, z1):
    """One teller's window: posts, bars, a brass arch, a crest with a point, and a tray."""
    half, y = wide / 2, .2
    xs = np.linspace(-half, half, 10)
    low = lambda x: z0 + .3 if abs(x) < .24 else z0
    blocks(m, "brass", [(x - .006, y - .006, low(x)) for x in xs], [(x + .006, y + .006, z1) for x in xs], "klrf", BRASS)          # one can go round behind it
    for z, h in ((z1, .05), (z0 + .28, .025), (z0, .03)):
        blocks(m, "brass", [(-half, y - .018, z)], [(half, y + .018, z + h)], "ktbf", BRASS)
    a = np.linspace(0, np.pi, 9)
    tube(m, "brass", [(.26 * math.cos(t), y, z1 + .05 + .22 * math.sin(t)) for t in a], .016, 5, tint=BRASS)
    lathe(m, "brass", [(.02, 0), (.035, .05), (.012, .1), (.022, .13), (0, .2)], 0, y, z1 + .26, 7, limit=60, tint=BRASS)
    for s in (-1, 1):
        rod(m, "brass", (s * half, y, z0), (s * half, y, z1 + .16), .016, 6, tint=BRASS)


def vault(m):
    """A round door of steel in its frame, a wheel with five spokes on it, and bolts all round."""
    with m.facing((0, BACK - .03, 1.42), (1, 0, 0), (0, 0, 1)):
        lathe(m, "steel", [(1.18, 0), (1.18, .07), (1.06, .1), (1.04, .03)], seg=28, limit=50, tint="#8b9092")
        lathe(m, "steel", [(1.02, .02), (1.02, .16), (.96, .2), (.72, .2), (.7, .17), (.3, .17), (.28, .22), (0, .24)], seg=28, limit=40, tint="#b9bfc0")
        for k in range(12):
            a = k * math.pi / 6
            lathe(m, "brass", [(.045, .19), (.045, .225), (.02, .24), (0, .24)], .84 * math.cos(a), .84 * math.sin(a), 0, 7, tint=BRASS)
        a = np.linspace(0, 2 * np.pi, 19)
        tube(m, "brass", [(.3 * math.cos(t), .3 * math.sin(t), .36) for t in a], .02, 6, tint=BRASS)
        for k in range(5):
            t = k * 2 * math.pi / 5 + .2
            rod(m, "brass", (0, 0, .34), (.34 * math.cos(t), .34 * math.sin(t), .36), .013, 5, tint=BRASS)
        rod(m, "brass", (0, 0, .2), (0, 0, .38), .035, 8, tint=BRASS)


def visitors(m):
    """On one wall the bank shows its past visitors, one for every year on the mended holes behind it, and keeps a frame for the next. On the other it is modest."""
    with m.along(PLAN[3], PLAN[4]):
        with m.at(3.6, 0, 2.5):
            words(m, "PAST WITHDRAWALS", 2.1, .22)
        for k, year in enumerate(("1898", "1926", "1987", "2013", "")):
            with m.at(2.6 + .5 * k, 0, 2.03, lean=m.rnd(-1.5, 1.5)):
                portrait(m, year, k)
    with m.along(PLAN[1], PLAN[2]), m.at(1.5, 0, 2.02):
        words(m, "INTEREST:|SLIGHT", .95, .5)


def words(m, text, w, h):
    """Gold letters and a gold line on dark wood."""
    edge = oblong(w, h)
    box(m, "varnish", (-w / 2, -.03, -h / 2), (w / 2, -.002, h / 2), bevel=.01, hide="f", tint="#3f271a")
    letters.flat(m, "brass", [(BRASS, letters.lay(text, "slab", fit=(w - .2, h - .11))), (BRASS, [[grow(edge, -.025), grow(edge, -.033)[::-1]]])], -.032)


def portrait(m, year, k, w=.38, h=.5):
    """Somebody's shadow in a frame: shoulders, a head, the hat of his time, and his year. No year, nobody."""
    box(m, "varnish", (-w / 2, -.03, -h / 2), (w / 2, -.002, h / 2), bevel=.008, hide="f", tint=WOOD)
    bust = np.concatenate([[(-.13, -.15), (.13, -.15)], arc(.05, 0, 90, 3, .08, -.11), arc(.05, 90, 180, 3, -.08, -.11)])
    hats = (np.concatenate([[(-.1, .062), (.1, .062), (.1, .07), (.055, .072)], arc(.055, 0, 180, 6, 0, .08), [(-.055, .072), (-.1, .07)]]),
            np.array([(-.07, .05), (.075, .05), (.1, .062), (.05, .1), (-.03, .11), (-.07, .085)]), np.concatenate([arc(.088, -20, 200, 8, 0, .035)]),
            np.array([(-.062, .045), (.12, .045), (.12, .055), (.06, .065), (.045, .1), (-.045, .1), (-.062, .065)]))
    paint = [("bone", [[oblong(w - .05, h - .05)]])]
    if year:
        paint += [("charcoal", [[q]]) for q in (bust, circle(.056, 12, 0, 0) * (1, 1.25) + (0, .015), hats[k])] + [("bone", [[oblong(.09, .014, 0, .02)]])]
        paint += [("oxblood", letters.moved(letters.lay(year, "block", .045), 0, -.19))]
    letters.flat(m, "paint", paint, -.0335)


def queue(m, x=-.62, y0=1.7, y1=3.5):
    """Posts and a red rope that keep the customers in line."""
    spots = np.linspace(y0, y1, 3)
    for y in spots:
        lathe(m, "brass", [(.15, 0), (.15, .015), (.02, .04), (.018, .88), (.035, .9), (.03, .94), (0, .96)], x, y, 0, 9, limit=45, tint=BRASS)
    for a, b in zip(spots, spots[1:]):
        t = np.linspace(0, 1, 7)
        tube(m, "gloss", [(x, a + (b - a) * s, .86 - .2 * math.sin(math.pi * s)) for s in t], .016, 6, tint="#8c2a2c")
