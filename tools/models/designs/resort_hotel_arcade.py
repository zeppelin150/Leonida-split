"""In front of El Colonial: eighteen arches under a garden, and before the middle three of them a roof for carriages, as high as a carriage with feathers on its horses."""
import math

import numpy as np

from parts import arcades, crests, lamps, mouldings, tops
from parts.wear import band, stain
from shop.solids import box, floor, lathe, panel

from .resort_hotel_kit import ledge, square_floor
from .resort_hotel_plan import ARCADE_Y, BASE, DECK, HALF, INNER, MAIN, PORCH_X, PORCH_Y, REAR, ROSE, ROSY, TRIM, WALK, WING

DEEP, SPRING, FACE = .5, 2.75, DECK - .02


def ground(m):
    """The stone the house stands on, steps down to the drive, and the garden's floor."""
    edge = [(-HALF, REAR - 2), (HALF, REAR - 2), (HALF, WING), (-HALF, WING)]
    floor(m, "concrete", [(-HALF, REAR - 2), (HALF, REAR - 2), (HALF, REAR + .2), (-HALF, REAR + .2)], BASE, cut=3., tint="#c9bfae")
    square_floor(m, "stone", -INNER, ARCADE_Y - .2, INNER, WING, BASE, cut=3., tint="#d8ccb6")
    for s in (-1, 1):                                                   # a hand's breadth in front of the wings and beside them
        x0, x1 = sorted((s * INNER, s * HALF))
        square_floor(m, "stone", x0, WING - .3, x1, WING, BASE - .025, cut=3., tint="#d8ccb6")
    for a, b in zip(edge, edge[1:] + edge[:1]):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "stone", [(0, -1), (long, -1), (long, BASE), (0, BASE)], cut=3., tint="#cfc2aa")
    square_floor(m, "checker", -INNER, MAIN, INNER, ARCADE_Y, WALK + .006, cut=2.)
    with m.along((INNER, ARCADE_Y), (-INNER, ARCADE_Y)):
        panel(m, "stone", [(0, BASE), (2 * INNER, BASE), (2 * INNER, WALK + .006), (0, WALK + .006)], cut=3., tint="#d8ccb6")
    for k, (y, z) in enumerate(((WING + .0, BASE), (WING + .36, .45), (WING + .72, .3), (WING + 1.08, .15))):
        if k:
            box(m, "stone", (-PORCH_X - .6 - .3 * k, WING - .1, z - .15), (PORCH_X + .6 + .3 * k, y, z), bevel=.015, hide="b", cut=3., tint="#e0d6c2")
    box(m, "stone", (-PORCH_X + .4, ARCADE_Y - .1, BASE), (PORCH_X - .4, ARCADE_Y + .42, BASE + .15), bevel=.015, hide="b", cut=3., tint="#e0d6c2")
    square_floor(m, "terracotta", -INNER, MAIN, INNER, ARCADE_Y + .1, DECK, cut=2.5)


def arcade(m):
    with m.along((INNER, ARCADE_Y), (-INNER, ARCADE_Y)):
        openings = arcades.bays(2 * INNER, [1] * 18, .62, .5)
        arcades.arches(m, 2 * INNER, FACE, openings, SPRING, rise=1.38, deep=DEEP, tint=ROSE, inside=ROSY, band_=(.14, .05, "smooth", TRIM), age=.35, steps=10)
        for k, (a, b) in enumerate(arcades.between(2 * INNER, openings)):
            arcades.pier(m, a, b, WALK - .3, SPRING, DEEP, ROSE, TRIM, foot=.55)
        for k, (a, b) in enumerate(openings):
            if k % 2 == 0:
                lamps.spanish_lantern(m, (a + b) / 2, 3.2, DECK - .35, .5, 1.1, plain=True, lights=k in (2, 6, 10, 14))
        ledge(m, 0, 2 * INNER, DECK - .28, .3, .16, "cornice")
        band(m, "streaks", 0, 2 * INNER, DECK - .3, .55, .6)
    floor(m, "paint", [(-INNER, MAIN), (INNER, MAIN), (INNER, ARCADE_Y - DEEP + .02), (-INNER, ARCADE_Y - DEEP + .02)], DECK - .3, cut=2.5, flip=True, tint="#86a99c")
    for x in np.linspace(-INNER + .3, INNER - .3, 19):
        box(m, "smooth", (x - .12, MAIN, DECK - .46), (x + .12, ARCADE_Y - DEEP, DECK - .29), bevel=0, hide="tfk", cut=3., tint=TRIM)
    for s in (-1, 1):
        ends = ((INNER, ARCADE_Y - .05), (PORCH_X, ARCADE_Y - .05))
        path = ends if s > 0 else tuple((-x, y) for x, y in ends[::-1])
        arcades.balusters(m, path, DECK, .88, .45, 3.4, TRIM, .2)


def porch(m):
    """The roof for carriages: three arches to the street, one to each side, a lantern as high as a child, a balcony for kings on top."""
    x, y0, y1, d = PORCH_X, ARCADE_Y, PORCH_Y, .6
    with m.along((x, y1), (-x, y1)):
        openings = arcades.bays(2 * x, [1, 1.25, 1], .66, .8)
        vault(m, 2 * x, openings, d)
        for a, b in arcades.between(2 * x, openings):
            post(m, a, b, d)
        crest(m, x)
    for s in (-1, 1):
        with m.along(*(((x, y0), (x, y1)) if s > 0 else ((-x, y1), (-x, y0)))):
            long = y1 - y0
            near, far = (.35, .8) if s > 0 else (.8, .35)
            cut = d + .01                                               # the corner belongs to the side on the street
            with m.at(0 if s > 0 else cut, 0, 0):
                vault(m, long - cut, [(near - (s < 0) * cut, long - far - (s < 0) * cut)], d, 1.35)
            a = 0 if s > 0 else long - .35
            box(m, "stucco", (a, 0, 0), (a + .35, d, 2.85), bevel=0, hide="b", cut=2., tint=ROSY)
    square_floor(m, "terracotta", -x, y0, x, y1, DECK + .004, cut=2.5)
    floor(m, "paint", [(-x + .5, y0), (x - .5, y0), (x - .5, y1 - .5), (-x + .5, y1 - .5)], DECK - .34, cut=2., flip=True, tint="#86a99c")
    mouldings.moulding(m, [(x, y0), (x, y1), (-x, y1), (-x, y0)], "cornice", z=DECK - .3, h=.36, out=.3, stuff="smooth", tint=TRIM, joint=0, steps=1)
    arcades.balusters(m, [(x - .1, y0), (x - .1, y1 - .1), (-x + .1, y1 - .1), (-x + .1, y0)], DECK + .05, .9, .44, 2.3, TRIM, .22)
    lamps.spanish_lantern(m, 0, 15.6, DECK - .35, .3, 2.1, plain=True)
    for px in (-3.9, 3.9):
        lathe(m, "lamp", [(0, -.16), (.16, -.12), (.2, 0)], px, 15.6, DECK - .36, 10, limit=70, tint="#ffe0a6")
    for px, py in ((x - .1, y1 - .1), (-x + .1, y1 - .1)):
        tops.vase(m, px, py, DECK + .98, 1., TRIM, "smooth")


def vault(m, long, openings, d, rise=1.3):
    arcades.arches(m, long, DECK, openings, 2.85, rise=rise, deep=d, tint=ROSY, inside=ROSY, band_=(.2, .07, "smooth", TRIM), age=.3, steps=14)
    for a, b in openings:
        arcades.keystone(m, (a + b) / 2, 2.85 + rise, .3, .42, .12, TRIM)


def post(m, a, b, d):
    """A pier of the porch: a foot of coral stone scraped by eighty years of bumpers, a half column, a lamp."""
    arcades.pier(m, a, b, 0, 2.85, d, ROSY, TRIM, foot=.9)
    mid = (a + b) / 2
    stain(m, "drip", mid, .9, .6, .8, .6, -.04)
    lamps.globe(m, mid, 0, 2.35, .17, .34, lights=False)


def crest(m, x):
    """The arms of a family that came without any."""
    crests.arms(m, x, DECK + .3, -.34, 1.0)
