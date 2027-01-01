"""The garden of the Birdman's House: brick paths, a white picket fence, an old brick wall behind, one side kept and the other gone wild."""
import math

import numpy as np

from parts import fittings, plants, props
from parts.mouldings import blocks
from parts.wear import band, stain
from shop.outline import circle, oblong
from shop.solids import beam, box, floor, lathe, plate, post, tube

from . import lm_houses2_bird_beds as planted
from . import lm_houses2_bird_prints as printed
from . import lm_houses2_bird_things as things
from . import lm_houses2_birds as birds
from .lm_houses2_bird import BACK, FLOOR, FRONT, REAR, WALL, WHITE, X
from .lm_houses2_bird_roof import height
from .lm_houses2_things import crate, gate_post, lettered, picket_fence, standing_lantern

W, D, EARTH, PATH = 8., 7., .03, .07                  # half the lot each way; how high the soil and the bricks lie
PATHS = ((-.95, 6.02, 1.0, 6.94), (1.0, 6.02, 6.0, 6.8), (6.0, 4.95, 7.8, 6.8), (6.98, -5.35, 7.8, 4.95), (5.95, 1.55, 6.98, 2.5), (-3.3, -6.8, 7.8, -5.35))
BRICK = "#a2a6a4"                                         # a hundred and eighty years have taken the glare out of them
POST_LINE, BATH = 6.9, (6.38, 3.62)                   # where the fence stands, and the bath of the live ones


def garden(m):
    ground(m)
    fence(m)
    back_wall(m)
    planted.beds(m)
    company(m)
    yard(m)


# the ground -----------------------------------------------------------------------------------------------------

def ground(m):
    ring = oblong(2 * W, 2 * D)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        with m.along(a, b):
            long = math.dist(a, b)
            m.quads("cement", [[(x, 0, -.6), (x + long / 8, 0, -.6), (x + long / 8, 0, 0), (x, 0, 0)] for x in np.arange(8) * long / 8])
            box(m, "cement", (0, 0, .0), (long - .16, .16, .08), bevel=.012, hide="b")
    floor(m, "soil", oblong(2 * W - .3, 2 * D - .3), EARTH, cut=.9, tint="#c9b8a0")
    for x0, y0, x1, y1 in PATHS:
        floor(m, "brickfloor", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], PATH, cut=.9)
    edging(m, [(1.05, 5.98), (5.96, 5.98), (5.96, 4.98)]), edging(m, [(6.94, 4.9), (6.94, 2.55), (5.98, 2.55)]), edging(m, [(6.94, -1.2), (6.94, -5.3)])
    edging(m, [(-.99, 6.9), (-.99, 6.0)])
    for x, y, r in ((-6.45, -2.6, .25), (-6.6, -3.25, .22), (-6.55, -3.95, .25), (-6.68, -4.65, .22), (-6.45, -5.3, .24), (-5.98, -5.8, .22)):
        with m.at(x, y, .02, turn=m.rnd(0, 360)):
            with m.at(0, 0, .05, tip=-90):
                plate(m, "stone", circle(1, 8) * (r, r * m.rnd(.75, 1)) * m.dice.uniform(.88, 1.08, (8, 1)), .08, limit=50, back=False, tint="keystone")
    for spot in ((3.2, 6.4, .8), (6.3, 5.3, .9), (7.4, 2., 1.1), (7.4, -3.6, 1.), (2., -6.2, 1.3), (5.2, -6., 1.), (6.5, 1.9, .8)):
        stain(m, "moss", *spot[:2], spot[2], spot[2] * .8, .55, PATH + .004, flat=True)


def edging(m, points):
    """Bricks set on end along a path."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        count = round(long / .215)
        with m.along(a, b):
            x = (np.arange(count) + .5) * long / count
            lift = m.dice.normal(0, .008, count)
            blocks(m, "oldbrick", np.stack([x - .1, 0 * x - .05, 0 * x - .05], -1), np.stack([x + .1, 0 * x + .05, .105 + lift], -1), "klrft", None, .12)


# what closes it in ------------------------------------------------------------------------------------------------

def fence(m):
    picket_fence(m, [(W - .06, -2.), (W - .06, POST_LINE), (1.12, POST_LINE)])
    picket_fence(m, [(-1.12, POST_LINE), (.06 - W, POST_LINE), (.06 - W, -2.)])
    for x in (1.03, -1.03):
        gate_post(m, x, POST_LINE - .03, 1.3, .18, ball=False)
    standing_lantern(m, 1.03, POST_LINE - .03, 1.38, 1.1)
    for s in (-1, 1):
        gate_post(m, s * (W - .1), POST_LINE - .04, 1.16, .14)
    with m.at(-1.03, POST_LINE - .03, 1.36, turn=-18):
        birds.pelican(m, .95)
    for hinge, turn in ((.93, 78), (-.93, -66)):
        with m.at(hinge, POST_LINE - .05, 0, turn=turn):
            s = 1 if hinge < 0 else -1
            picket_fence(m, [(.0, 0), (.9, 0)] if s > 0 else [(-.9, 0), (0, 0)], posts=False)
            beam(m, "gloss", (s * .05, .04, .3), (s * .85, .04, .75), .03, .06, up=(0, 1, 0), tint=WHITE)
    for k, x in enumerate((2.72, 4.35, 5.95, -2.72, -4.35, -5.95)):
        high = (1.62, 1.95, 1.5, 1.85, 1.55, 2.05)[k]
        post(m, "gloss", x, POST_LINE - .14, -.3, high, .08, bevel=.006, tint=WHITE)
        with m.at(x, POST_LINE - .14, high + .02, turn=180 + m.rnd(-9, 9), lean=m.rnd(-2, 2)):
            things.bird_house(m, k)


def back_wall(m):
    """Small old bricks under a cap of cement, taller than the fence and a good deal older, with a gap in the middle for the dustmen."""
    m.still = True                                           # the bricks run on from piece to piece
    for way in (1, -1):
        points = [(way * (W - .14), -2.05), (way * (W - .14), .14 - D), (way * 1.1, .14 - D)]
        for k, (a, b) in enumerate(zip(points, points[1:])):
            lo, hi = np.minimum(a, b), np.maximum(a, b)
            box(m, "redbrick", (*(lo - .11 - .004 * k), -.6), (*(hi + .11 + .004 * k), 1.02), bevel=.01, hide="b", cut=.9, tint=BRICK)
            box(m, "redbrick", (*(lo - .135 - .004 * k), 1.02), (*(hi + .135 + .004 * k), 1.087 + .002 * k), bevel=.006, tint=BRICK)
            box(m, "cement", (*(lo - .15 - .004 * k), 1.087 + .002 * k), (*(hi + .15 + .004 * k), 1.15 + .004 * k), bevel=.018, hide="b", tint="#aaa496")
            _old(m, a if way < 0 else b, b if way < 0 else a, .11 + .004 * k)
        for x, y in points:
            box(m, "redbrick", (x - .2, y - .2, -.6), (x + .2, y + .2, 1.27), bevel=.012, hide="b", tint=BRICK)
            box(m, "cement", (x - .25, y - .25, 1.27), (x + .25, y + .25, 1.35), bevel=.02, tint="#b5afa0")
    m.still = False
    plants.bougainvillea(m, path=[(-7.3, -6.75, .9), (-6.9, -6.85, 1.22), (-6.2, -6.9, 1.24), (-5.6, -6.88, 1.2)], colour="white", thick=.34, hang=.9, green=.9, plain=True)
    plants.bougainvillea(m, path=[(7.65, -5.2, .9), (7.76, -4.8, 1.2), (7.78, -4.1, 1.24), (7.76, -3.5, 1.2)], colour="white", thick=.28, hang=.4, green=.95, foot=False, plain=True)


def _old(m, a, b, out):
    """Green at the foot, dark below the cap, and lime that the rain has washed out of the joints, on the face that looks out to the lane."""
    with m.along(a, b), m.at(0, -out, 0):
        long = math.dist(a, b)
        band(m, "splash", 0, long, .02, .5, .8, tint="#6d7a52"), band(m, "streaks", 0, long, 1.02, .4, .55)
        for x in np.arange(m.rnd(.4, 1.2), long - .3, 1.9):
            stain(m, m.pick(("moss", "drip")), x, m.rnd(.35, .95), m.rnd(.4, .9), m.rnd(.35, .7), .7, -.002, m.pick((None, "#dcd6c8")))


# who lives in it -----------------------------------------------------------------------------------------------------

def company(m):
    """The ones that are too big for the workbench, and the bath that the live ones use."""
    for x, y, high, turn, paint, bill, feet, how in ((1.62, 5.45, 1.55, -38, "#e39a92", "black", "#c9807a", dict(long=.13, bend=.9)), (-2.02, 5.05, 1.3, 30, "#e9e7dc", "yellow", "black", dict(long=.17, plume=True)),
                                                     (6.55, 3.1, .72, 60, "#eceae0", "#c9654a", "#c9654a", dict(long=.17, bend=.6)), (6.2, 4.2, .66, 150, "#eceae0", "#c9654a", "#c9654a", dict(long=.17, bend=.6))):
        with m.at(x, y, EARTH, turn=turn):
            birds.wader(m, high, paint, bill, feet, **how)
    lathe(m, "stone", [(.2, 0), (.2, .05), (.1, .1), (.075, .3), (.07, .55), (.12, .62), (.3, .7), (.37, .78), (.36, .8), (.3, .76), (0, .7)], *BATH, EARTH, 16, limit=50, tint="stone")
    floor(m, "water", circle(.32, 14, *BATH), EARTH + .775, tint="#8fb0a8", fade=.8)
    things.martin_house_at(m, -6.55, 5.55)
    with m.at(6.98, 6.0, .02, turn=12):
        things.aviary(m)
    things.boards(m)
    things.flag(m)
    things.at_home(m)
    ridge = (FRONT + BACK) / 2
    birds.roost(m, [(4.9, ridge, height(0) + .03, 10), (4.55, ridge, height(0) + .03, 30), (1.7, ridge, height(0) + .03, 190), (4.1, ridge, height(0) + .03, 80)])


# behind the house -----------------------------------------------------------------------------------------------

def yard(m):
    """The cistern that the roof drains into, the line where his prints dry, the bins, and the things one screws to a wall where visitors don't look."""
    with m.at(-4.85, -6.02, 0):
        lathe(m, "redbrick", [(.74, -.5), (.74, .92), (.8, .92), (.8, 1.0), (.62, 1.0), (0, .985)], seg=8, limit=30, first=22.5, tint=BRICK)
        for k in range(6):
            x = -.625 + k * .25
            half = math.sqrt(max(.68 ** 2 - x * x, .05))
            beam(m, "dock", (x, -half, 1.02), (x, half, 1.02), .24, .04, tint=None)
        tube(m, "iron", [(.2, 0, 1.04), (.2, 0, 1.5), (.2, 0, 1.56)], .045, 8, tint=DARKIRON)
        tube(m, "iron", [(.2, 0, 1.42), (.2, -.16, 1.44), (.2, -.3, 1.36)], .026, 7, tint=DARKIRON)
        tube(m, "iron", [(.2, .02, 1.56), (.2, .12, 1.66), (.2, .42, 1.34)], .014, 6, tint=DARKIRON)
        props.prop(m, "bucket", .2, -.27, 1.04, light=True)
    for x in (1.5, 5.6):
        post(m, "gloss", x, -6.45, -.3, 2.15, .08, tint=WHITE)
        beam(m, "gloss", (x, -6.85, 2.05), (x, -6.05, 2.05), .05, .07, tint=WHITE)
    printed.prints(m, (1.5, -6.62, 2.06), (5.6, -6.62, 2.06))
    for x, tone in ((-2.9, None), (-2.3, "#d9d9d4")):
        props.prop(m, "bin", x, -5.72, PATH + .005, turn=m.rnd(0, 360), light=True, tint=tone)
    crate(m, -1.7, -5.72, PATH + .005, 12)
    with m.along((-X, WALL), (-X, REAR)):
        fittings.meter(m, 5.5, 0, 1.75, 3.55)
    with m.along((X, REAR), (X, WALL)):
        fittings.tap_and_hose(m, .32, 0, .62, loops=3)
    with m.at(-3.35, -6.982, .52):
        lettered(m, oblong(.9, .48), [("NO CATS", "hand", "#a8332b", 0, .065, .72, .2), ("not one", "hand", "#3f3a34", 0, -.115, .36, .09)], "#e8e2cf", rim="#a8332b", thick=.022, age=.7)
    with m.along((-X, REAR), (X, REAR), FLOOR):
        printed.patterns(m, 3.12, 1.72, step=.55, names=("heron", "frigate"))


DARKIRON = "#2e3330"
