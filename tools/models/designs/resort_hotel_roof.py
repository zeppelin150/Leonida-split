"""The roofs of El Colonial, a lantern with arches on either wing, and the tower's hat."""

import numpy as np

from parts import arcades, rooftop, tops
from parts.orders import column
from parts.wear import stain
from shop.solids import box, lathe

from .resort_hotel_kit import ledge, rail, slopes, square_floor, wall
from .resort_hotel_plan import EAVE, HALF, INNER, MAIN, REAR, ROSY, TILE, TRIM, WING

MIDDLE, WIDE = (HALF + INNER) / 2, HALF - INNER
RISE, LOW_RISE, OVER = 4., 3.4, .8
LANTERN = 5.5                                                           # how far forward the lanterns stand


def roof(m):
    for s in (-1, 1):
        planes = slopes(m, s * MIDDLE, REAR, WING, WIDE, EAVE, RISE, OVER)
        with m.at(s * MIDDLE, 0, 0):
            tops.under_eaves(m, planes, RISE / (WIDE / 2), OVER, TRIM)
        lantern(m, s * MIDDLE, LANTERN)
    between(m)
    chimney_pots(m)


def between(m):
    """The long roof in the middle, whose ends run up against the wings' slopes."""
    half, mid = (MAIN - REAR) / 2, (MAIN + REAR) / 2
    k, high = LOW_RISE / half, EAVE + TILE.thick
    far = INNER + LOW_RISE / (RISE / (WIDE / 2)) + .2
    for turn in (0, 180):
        with m.at(0, mid, 0, turn=turn):                                # seen from its eave, left is +x
            e = half + OVER
            p = [(INNER + .1, e, high - k * OVER), (-INNER - .1, e, high - k * OVER), (-far, 0, high + LOW_RISE), (far, 0, high + LOW_RISE)]
            tops.slope(m, TILE, p, OVER)
            tops.tails(m, np.array(p[0]) - (.6, 0, 0), np.array(p[1]) + (.6, 0, 0), k, OVER, TRIM, gap=1.)
    for s in (-1, 1):
        tops.ridgetiles(m, (s * far, mid, high + LOW_RISE), (0, mid, high + LOW_RISE), TILE.tint, step=.7)


def lantern(m, x, y):
    """A small belvedere on a wing: arches on four sides, and its own hat of tiles. One could see the ships from it, and who was on them."""
    half, foot, sill, top = 2.05, EAVE + 1.4, EAVE + 4.1, EAVE + 7.6
    with m.at(x, y, 0):
        for turn in (0, 90, 180, 270):
            with m.at(0, 0, 0, turn=turn), m.along((half, half), (-half, half)):
                long = 2 * half
                wall(m, long, foot, sill, (), ROSY, .1, 3.)
                ledge(m, 0, long, sill - .16, .2, .1, ends=True)
                openings = arcades.bays(long, [1, 1], .3, .42)
                inset = .35 if turn % 180 else 0                        # two of the four stop short, so that the corners are drawn once
                with m.at(inset, 0, 0):
                    arcades.arches(m, long - 2 * inset, top, [(a - inset, b - inset) for a, b in openings], sill + 1.75, deep=.34, tint=ROSY, inside=ROSY, band_=(.1, .03, "smooth", TRIM), age=.1, steps=8)
                for a, b in ((inset, .42), (long - .42, long - inset)):
                    box(m, "stucco", (a, 0, sill - .02), (b, .34, sill + 1.752), bevel=0, hide="bt", tint=ROSY)
                column(m, long / 2, .17, sill + .04, sill + 1.78, "tuscan", .12, tint=TRIM, stuff="smooth", plain=True)
                rail(m, [(.42, .17), (long - .42, .17)], sill + .03, .72, .44, 9., .14, ends=False)
                ledge(m, 0, long, top - .3, .3, .2, "cornice", ends=True)
        square_floor(m, "terracotta", -half, -half, half, half, sill + .02)
        square_floor(m, "paint", -half + .1, -half + .1, half - .1, half - .1, top - .02, flip=True, tint="#6f9a8c")
        lathe(m, "led", [(0, -.5), (.16, -.4), (.2, -.2), (.1, 0)], 0, 0, top - .25, 8, limit=70, tint="#ffdf9e")
        planes = tops.hip(m, 2 * half, -half, half, top, 1.35, TILE, .5)
        tops.under_eaves(m, planes, 1.35 / half, .5, TRIM)
        tops.ball(m, 0, 0, top + 1.4, .24, "gold", "brass")


def chimney_pots(m):
    for x, y in ((-24, -9.5), (17.5, -9.), (27., -2.)):
        h = EAVE + LOW_RISE * (1 - abs(y + 6) / 11)
        box(m, "stucco", (x - .6, y - .4, h - .5), (x + .6, y + .4, h + 1.9), bevel=.02, hide="b", cut=2., tint=ROSY)
        box(m, "smooth", (x - .72, y - .52, h + 1.8), (x + .72, y + .52, h + 1.98), bevel=.03, tint=TRIM)
        for d in (-.28, .28):
            lathe(m, "terracotta", [(.16, 0), (.13, .3), (.16, .5), (.12, .52), (.1, .3)], x + d, y, h + 1.96, 9, limit=60)
        stain(m, "drip", x, h + 1.8, 1., 1.2, .6, y - .402)
    with m.at(12.2, -6, EAVE + LOW_RISE + .1):
        rooftop.aerial(m, 2.6, 0, "tar", guys=False)
