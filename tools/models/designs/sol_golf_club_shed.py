"""The open shed beside the golf club: bags on their rack, posts where carts are charged, a tub to scrub irons in. The carts themselves are the game's own and come and go."""
import math

import numpy as np

from parts import fittings, household, kitchen, lamps, porch_more, walls
from shop import letters
from shop.solids import beam, box, lathe, rod, sweep, tube

from .sol_golf_club_rooms import club

WHITE, GREEN, CREAM, LEMON = "#f6f3ec", "#2c5a45", "#f0e6cf", "#fae6a6"
X0, X1, Y0, Y1, TOP, FLOOR = 14.6, 20.2, -7.85, 2.35, 3.3, .35
BAGS = (("#2c5a45", "#f0e6cf"), ("#b8412f", "#f6f3ec"), ("#2f4f7a", "#d9a52f"), ("#d9c7a0", "#6b3f22"), ("#3a3f45", "#e2571f"), ("#4f93a8", "#f6f3ec"), ("#e0b43a", "#23262a"), ("#8a5a78", "#f0e6cf"))


def shed(m):
    """Nine posts and a beam under the hipped roof, boards to the wind, and the day's work standing about."""
    line = [(X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]
    for x, y in [(X1, y) for y in np.linspace(Y0, Y1, 4)] + [(X0, y) for y in np.linspace(Y0, Y1, 4)] + [((X0 + X1) / 2, Y0)]:
        box(m, "coral", (x - .15, y - .15, FLOOR - .01), (x + .15, y + .15, FLOOR + .3), bevel=.02, hide="b", tint="#eee4cd"), box(m, "gloss", (x - .075, y - .075, FLOOR + .3), (x + .075, y + .075, TOP - .25), bevel=.01, hide="tb", tint=WHITE, cut=3.)
    sweep(m, "gloss", [(-.08, TOP), (-.08, TOP - .26), (.08, TOP - .26), (.08, TOP)], [(*p, 0) for p in line], closed=True, ring_closed=False, caps=False, cut=3., tint=WHITE)
    porch_more.ceiling(m, (X0 - .3, Y0 - .3, X1 + .3, Y1 + .3), TOP, .7, .05, "#e9efe6", trim=WHITE)
    porch_more.arch(m, (X1, Y1), (X0, Y1), TOP - .26, .3, "flat", WHITE, reach=.7)
    for a, b in ((line[3], line[0]), (line[0], (X1, -4.45))):
        with m.along(a, b):
            long = math.dist(a, b)
            walls.siding(m, walls.slab(long, 2.0, FLOOR + .1), (), LEMON, .17, .02, age=.35, cut=2.5)
            m.quads("paint", [[(long, .03, FLOOR + .1), (0, .03, FLOOR + .1), (0, .03, FLOOR + 2.1), (long, .03, FLOOR + 2.1)]], tint=WHITE), box(m, "gloss", (0, -.05, FLOOR + 2.1), (long, .06, FLOOR + 2.16), bevel=.008, tint=WHITE)
    _rack(m), _bays(m), _wash(m), _name(m)
    lamps.tube_light(m, 17.4, -1., TOP - .02, 1.2, 90, plain=True), lamps.tube_light(m, 17.4, -5.5, TOP - .02, 1.2, 90, plain=True, lights=False)


def bag(m, x, y, z, turn=0., lean=0., paint=GREEN, band=CREAM, clubs=6):
    """A golf bag standing up, its pocket and its strap to the front, heads of clubs out of the top. 330 triangles."""
    with m.at(x, y, z, turn=turn, tip=lean):
        lathe(m, "canvas", [(0, 0), (.115, .0), (.12, .06), (.11, .12), (.11, .74), (.13, .78), (.135, .86), (.12, .87), (.1, .8), (0, .78)], seg=9, limit=40, tint=paint)
        lathe(m, "canvas", [(.1215, .05), (.1135, .12)], seg=9, limit=40, tint=band), lathe(m, "canvas", [(.132, .78), (.1375, .845)], seg=9, limit=40, tint=band)
        box(m, "canvas", (-.085, .09, .16), (.085, .165, .5), bevel=.02, hide="k", tint=band)
        tube(m, "canvas", [(.1, .02, .76), (.2, .05, .6), (.2, .05, .35), (.11, .02, .2)], .013, 4, tint=band)
        for k in range(clubs):
            a = k * 2.4 + m.rnd(0, 1)
            p = np.array([.065 * math.cos(a), .065 * math.sin(a), .7])
            club(m, p - (0, 0, .25), p + (.05 * math.cos(a), .05 * math.sin(a), m.rnd(.28, .42)), k % 3 == 0)


def _rack(m):
    """A rail along the boards with a place for each bag, numbered hooks over it."""
    with m.at(17.3, Y0 + .42, FLOOR):
        for z in (.1, .72):
            for y in (-.16, .2)[:1 + (z > .5)]:
                beam(m, "gloss", (-2.5, y, z), (2.5, y, z), .06, .05, tint=GREEN)
        for x in np.linspace(-2.5, 2.5, 9):
            beam(m, "gloss", (x, -.16, .72), (x, .2, .72), .05, .04, bevel=0, tint=GREEN)
        for x in (-2.5, 0, 2.5):
            beam(m, "gloss", (x, .2, 0), (x, .2, .72), .05, .05, tint=GREEN)
        for k, x in enumerate(np.linspace(-2.18, 2.18, 8)):
            if k != 5:
                bag(m, x, .03, 0, m.rnd(-20, 20), 0, *BAGS[k])
    bag(m, 15.35, -3.2, FLOOR, 200, 8, *BAGS[3]), bag(m, 14.95, 1.2, FLOOR, 60, 0, "#f0e6cf", "#b8412f")


def _bays(m):
    """Lines on the floor with a number in each place, and along the side a post for each with its cable on a hook."""
    for k in range(4):
        y = 1.9 - 1.75 * k
        m.quads("paint", [[(17., y - .03, FLOOR + .004), (19.9, y - .03, FLOOR + .004), (19.9, y + .03, FLOOR + .004), (17., y + .03, FLOOR + .004)]], tint="#e8dfc4")
        if k == 3:
            continue
        with m.at(17.3, y - .87, FLOOR + .004, turn=90):
            p = letters.lay("123"[k], "block", .5)
            with m.at(tip=-90):
                letters.flat(m, "paint", [("#e8dfc4", p)], y=-.001)
        with m.at(19.85, y - .87, FLOOR, turn=90):
            box(m, "gloss", (-.05, -.05, 0), (.05, .05, 1.), bevel=.008, hide="b", tint=WHITE), box(m, "gloss", (-.11, -.07, .88), (.11, .1, 1.2), bevel=.02, tint=GREEN)
            box(m, "led", (-.05, .1, 1.1), (-.02, .104, 1.13), bevel=0, hide="k", tint="#58d06a" if k else "#e2571f")
            for r in (.1, .13, .15):
                fittings.hoop(m, (0, .125, .8 - r), (0, 1, 0), r, .012, "rubber", 9, "black")


def _wash(m):
    """Where irons are scrubbed: a zinc tub on a bench, a brush, a tap with its hose, a crate of balls out of the lagoon."""
    with m.at(15.25, -5.6, FLOOR, turn=-90):
        for x in (-.55, .55):
            beam(m, "bare", (x, -.25, 0), (x, -.25, .6), .07, .07, tint="tan"), beam(m, "bare", (x, .25, 0), (x, .25, .6), .07, .07, tint="tan")
        for y in (-.2, 0, .2):
            beam(m, "bare", (-.75, y, .62), (.75, y, .62), .18, .04, vary=.06, tint="tan")
        kitchen.wash_tub(m, -.1, 0, .64, 10)
        for k in range(3):
            club(m, (.05 + .07 * k, .22 - .05 * k, 1.42), (-.2 + .08 * k, -.02, .78), k == 1)
        household.pail(m, .58, .02, .64, 30, "#d9822f")
    household.plastic_crate(m, 15.1, -7.1, FLOOR, 12, "#e2c23c")
    for k in range(14):
        lathe(m, "gloss", [(0, 0), (.022, .012), (.026, .03), (.016, .05), (0, .055)], 15.1 + m.rnd(-.19, .19), -7.1 + m.rnd(-.14, .14), FLOOR + .2 + m.rnd(0, .05), 6, limit=100, tint=m.pick(("#f7f5ee", "#f7f5ee", "#e8d85a")))
    household.broom(m, 16.1, -7.55, FLOOR, 0, 8)


def _name(m):
    """A board on two chains under the front beam."""
    with m.along((X1, Y1), (X0, Y1)), m.at(2.8, -.02, 2.62):
        box(m, "gloss", (-.95, -.02, -.17), (.95, .02, .17), bevel=.008, tint=GREEN)
        for s in (-1, 1):
            rod(m, "iron", (s * .75, 0, .17), (s * .75, 0, .44), .008, 4, tint="black")
        letters.flat(m, "gloss", [(CREAM, letters.lay("BAGS & CARTS", "slab", .18, fit=1.6))], y=-.0225)
        with m.at(turn=180):
            letters.flat(m, "gloss", [(CREAM, letters.lay("DEVUELVA LA LLAVE", "slab", .15, fit=1.7))], y=-.0225)
