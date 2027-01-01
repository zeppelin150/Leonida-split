"""What stands, hangs and grows on Hacienda Tapia: fountain, urns, pots, lanterns, chimneys, cameras and bougainvillea.

Guests and guards have fixed places in the hall and the courtyard, so things keep to the walls, the corners and the blocks beside the steps.
"""
import numpy as np

from parts import fittings, gardens, mouldings, plants, rooftop, stone
from shop.solids import beam, box, lathe

from .hacienda_green import beds, bunch, climbers, clipped, pot
from .hacienda_party import party
from .hacienda_plan import BACK, BLUE, COURT, DEEP, EDGE, FACE, GOLD, HALF, HALL, HIGH, INNER, IRON, MID, PALE, PLASTER, RISE, SIDE, WALL, WING

FOUNTAIN = (0., -2.)


def dressing(m):
    entrance(m)
    set_out(m)
    court(m)
    party(m)
    lamps(m)
    roof(m)
    walls_(m)
    climbers(m)
    beds(m)


# the way in -------------------------------------------------------------------------------------------------------

def entrance(m):
    """Flowers in tall urns and agaves in pots beside the steps, clipped trees between the arches, small urns along the tiles."""
    for s in (-1, 1):
        x = s * (MID - .9)
        stone.urn(m, x, EDGE + 1.05, HALL, 1.5, "open", 1.15, handles=True, tint=PALE)
        with m.at(x, EDGE + 1.05, HALL + 2.5):
            plants.bush(m, "magenta", 1.15, .8, wild=1.)
        pot(m, x, EDGE + 2.4, HALL, .5, .62)
        with m.at(x, EDGE + 2.4, HALL + .58, turn=40 * s):
            gardens.spiky(m, "agave", 1.55)
        clipped(m, s * 3.1, FACE + .8, HALL)
        stone.urn(m, s * 3.1, FACE - 1.5, 8.42, .95, "lidded", .6, tint=PALE)
        pot(m, s * (MID - 1.), FACE - 1.15, HALL, .28, .5)
        with m.at(s * (MID - 1.), FACE - 1.15, HALL + .45, turn=65 if s > 0 else 235):          # turned so that no leaf grows through the front wall
            plants.areca(m, 1.9, 5)


def set_out(m):
    """What stands in the hall: marble tables with vases of flowers along its sides, and a round one each side of the way through."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            for y in (FACE - 1.9, INNER + 1.9):
                with m.at(MID - .33, y, HALL, turn=-90):
                    side_table(m)
            with m.at(3.1, (FACE + INNER) / 2, HALL):
                round_table(m)


def side_table(m, w=1.15, d=.42, h=.9):
    """A marble top on gilded scrolls, its back to the wall, and a tall vase on it."""
    for x in (-w / 2 + .16, w / 2 - .16):
        with m.at(x, d / 2 - .02, h - .04):
            mouldings.console(m, 0, 0, .13, h - .1, d - .1, leaf=True, stuff="brass", tint=GOLD)
    box(m, "brass", (-w / 2 + .06, -d / 2 + .05, h - .13), (w / 2 - .06, d / 2, h - .035), bevel=.01, hide="f", tint=GOLD)
    box(m, "marble", (-w / 2, -d / 2, h - .035), (w / 2, d / 2, h), bevel=.008, tint="white")
    with m.at(0, 0, h):
        vase(m, .62, ("whitehead", "pinkflower", "whitehead", "pinwheel"))


def round_table(m, r=.62, h=.82):
    """A round marble table on one turned foot, with a great bunch of flowers."""
    lathe(m, "marble", [(0, 0), (.34, 0), (.36, .04), (.3, .08), (.13, .14), (.09, .24), (.15, .4), (.1, .6), (.16, .74), (.3, .785), (.3, .79)], seg=20, limit=35, tint="white")
    lathe(m, "marble", [(.28, h - .03), (r - .02, h - .03), (r, h - .015), (r, h - .008), (r - .01, h), (0, h)], seg=28, limit=35, tint="white")
    with m.at(0, 0, h):
        vase(m, .55, ("whitehead", "pinkflower", "redhead"), 1.3)


def vase(m, high, flowers, full=1.):
    """A glazed blue jar with a gilded foot and rim, and a mixed bunch of flowers in it."""
    line = [(.3, .03), (.34, .1), (.47, .3), (.56, .5), (.55, .66), (.42, .8), (.27, .87), (.25, .93), (.31, .97)]
    lathe(m, "gloss", [(x * high * .5, z * high) for x, z in line], seg=18, limit=40, tint=BLUE)
    for foot in ([(0, 0), (.33, 0), (.34, .015), (.3, .035)], [(.3, .965), (.335, .975), (.335, 1), (.27, 1), (.22, .93)]):
        lathe(m, "gloss", [(x * high * .5, z * high) for x, z in foot], seg=18, limit=40, tint=GOLD)
    with m.at(0, 0, high * .94):
        bunch(m, .5 * full, .42 * full, flowers, int(34 * full))


# the courtyard ----------------------------------------------------------------------------------------------------

def court(m):
    """The fountain in the middle, palms in the corners and ferns beside the doors of the walk."""
    stone.fountain(m, *FOUNTAIN, COURT, 2.2, 3.3, 2, tint=PALE)
    for s in (-1, 1):
        for y, kind in ((-7.6, "areca"), (3.6, "fan")):
            pot(m, s * 10.5, y, COURT, .5, .72)
            with m.at(s * 10.5, y, COURT + .66):
                plants.areca(m, 2.4, 7) if kind == "areca" else plants.fanpalm(m, 1.7, 18, trunk=.3)
        for y in (-5.15, 2.65):
            pot(m, s * (SIDE - .42), y, COURT, .26, .44)
            with m.at(s * (SIDE - .42), y, COURT + .4):
                gardens.fern(m, .95, 20)
    for x in (-8.3, -1.65, 1.65, 8.3):
        pot(m, x, BACK + DEEP + .42, COURT, .26, .44)
        with m.at(x, BACK + DEEP + .42, COURT + .4):
            gardens.spiky(m, "ti", .8) if abs(x) > 2 else gardens.leafy(m, "monstera", .8, 9)
    for a, b in (((-SIDE, 9), (-SIDE, 0)), ((SIDE, 0), (SIDE, 9))):
        with m.along(a, b):
            stone.bench(m, 6.3 if a[0] < 0 else 2.7, -.38, COURT, 1.6, tint=PALE)


# lamps --------------------------------------------------------------------------------------------------------------

def lamps(m):
    """Iron lanterns: a big one on each tall wing, smaller ones along the walk and in the hall's corners."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            with m.along((HALF, EDGE), (MID, EDGE)):
                fittings.spanish_lantern(m, WING / 2, 0, 4.35, .3, 1.45, bracket=.55, tint=IRON)
            with m.along((MID, EDGE), (MID, FACE)):
                fittings.spanish_lantern(m, 2.5, 0, 3.9, .25, 1., bracket=.4, tint=IRON)
        for y in (-5.3, 2.5):
            fittings.spanish_lantern(m, s * 12.7, y, 3.72, .5, .75, tint=IRON)
    for x in (-9.3, -3.1, 3.1, 9.3):
        fittings.spanish_lantern(m, x, BACK + DEEP + 1.25, 3.72, .5, .75, tint=IRON)


# the roofs ----------------------------------------------------------------------------------------------------------

def roof(m):
    """Chimneys on the ridges, and what the guests don't see: cooling units on the flat roof and a dish at the back."""
    ridge, slope = WALL + .1 + RISE, float(np.degrees(np.arctan2(RISE, DEEP / 2)))
    for x, y, turn, off in ((-HALF + DEEP / 2, -5.2, 90, .55), (8.6, BACK + DEEP / 2, 0, .55), (HALF - DEEP / 2, 1.5, 90, .55)):
        with m.at(x, y, ridge - .35, turn=turn):
            rooftop.chimney(m, 1.05, .75, 1.35, 0, "claytile", "tiles", tint=PLASTER)
    for x in (-7.4, -6.2, 6.6):
        with m.at(x, 9.4, 7.86, turn=m.rnd(-3, 3)):
            rooftop.condenser(m, on="tar")
    with m.at(3.2, 8.3, 7.86):
        rooftop.vent(m, .5, on="tar")
    with m.at(-11.5, BACK + DEEP / 2 + 2.1, ridge - 2.1 * np.tan(np.radians(slope)) + .05, turn=0):
        rooftop.dish(m, .45, 20, 40, slope=slope, on="claytile")


# walls --------------------------------------------------------------------------------------------------------------

def walls_(m):
    """Rainwater pipes, cameras under the eaves, and the streaks that even a rich man's walls get."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            with m.along((HALF, BACK), (HALF, INNER)):
                for x in (6., 16., 26.2):
                    fittings.downpipe(m, x, 0, .9, 6.95, .05, .62, "#6d4c36")
            with m.along((HALF, INNER), (HALF, EDGE)):
                camera(m, .9, 4.6, 30)
            with m.along((HALF, EDGE), (MID, EDGE)):
                camera(m, 1.1, 8.1, -25), camera(m, WING - 1.1, 4.62, 25)
                mouldings.weep(m, (0, WING), 8.34, 1.1, .32), mouldings.weep(m, (0, WING), 4.88, 1., .3)
            with m.along((HALF, INNER), (HALF, EDGE)):
                mouldings.weep(m, (0, EDGE - INNER), 8.34, 1.1, .32), mouldings.weep(m, (0, EDGE - INNER), 4.88, 1., .3)
    for a, b in (((-HALF, INNER), (-HALF, BACK)), ((HALF, BACK), (HALF, INNER)), ((-HALF, BACK), (HALF, BACK))):
        mouldings.weep(m, [a, b], WALL - .34, 1.2, .4), mouldings.weep(m, [a, b], 3.88, 1., .35)


def camera(m, x, z, aim=0.):
    """A watching camera on an arm, its foot against the wall."""
    with m.at(x, 0, z):
        box(m, "gloss", (-.05, -.03, -.06), (.05, 0, .06), bevel=.008, hide="f", tint="clean")
        beam(m, "gloss", (0, -.02, 0), (0, -.2, -.02), .035, .035, tint="clean")
        with m.at(0, -.21, -.03, turn=aim, tip=18):
            box(m, "gloss", (-.05, -.26, -.05), (.05, .1, .05), bevel=.018, tint="clean")
            box(m, "gloss", (-.058, -.33, .05), (.058, .06, .062), bevel=.004, tint="clean")
            box(m, "gloss", (-.036, -.268, -.036), (.036, -.255, .036), bevel=.01, hide="f", tint="#0c0d10")
