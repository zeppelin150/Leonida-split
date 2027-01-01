"""What grows round the Cigar Baron's House, and what its lodgers have screwed to its walls: meters, air conditioners, a stair up the back."""
import math

import numpy as np

from parts import fittings, gardens, planting, plants, props, rooftop
from parts.wear import stain
from shop.solids import beam, box, floor, lathe, rod

from . import lm_houses2_cigar_life as life
from .lm_houses2_cigar import BACK, FLOOR, FRONT, HX, UPPER
from .lm_houses2_cigar_porch import RAIL
from .lm_houses2_cigar_roof import EAVE, K, OVER, RUN, TOP
from .lm_houses2_cigar_shed import behind
from .lm_houses2_things import clipped, crate

EARTH, KERB = .03, 9.86                                   # how high the beds lie, and where the front ones end
SLOPE = math.degrees(math.atan(K))                        # of the roof


def garden(m):
    ground(m)
    front_beds(m)
    painter(m)
    sunny_side(m)
    shady_side(m)
    back(m)
    behind(m)
    on_the_roof(m)


def ground(m):
    """Beds to the street, pale sand in the sun, concrete in the shade and behind."""
    for s in (-1, 1):
        x0, x1 = sorted((s * 1.55, s * 10.9))
        floor(m, "soil", [(x0, FRONT - .1), (x1, FRONT - .1), (x1, KERB), (x0, KERB)], EARTH, cut=1.1, tint="#c9b8a0")
        box(m, "stone", (x0, KERB, -.1), (x1, KERB + .12, .13), bevel=.015, cut=1.6, hide="b", tint="#cfc6b4")
    floor(m, "sand", [(HX - .1, BACK - .9), (10.9, BACK - .9), (10.9, FRONT - .1), (HX - .1, FRONT - .1)], EARTH, cut=1.6, tint="#d9d3c6")
    floor(m, "cement", [(-10.9, BACK - .9), (-HX + .1, BACK - .9), (-HX + .1, FRONT - .1), (-10.9, FRONT - .1)], EARTH, cut=1.6, tint="#b9b3a7")
    floor(m, "cement", [(-HX + .1, BACK - .9), (HX - .1, BACK - .9), (HX - .1, BACK + .1), (-HX + .1, BACK + .1)], EARTH, cut=1.6, tint="#b9b3a7")


def _stand(m, spots):
    """Plants about the beds: where, and what to draw there."""
    for x, y, draw in spots:
        with m.at(x, y, EARTH, turn=m.rnd(0, 360)):
            draw()


def front_beds(m):
    """A hedge along the street, and behind it whatever has survived: a thatch palm by the steps, crotons, a hibiscus."""
    for s in (-1, 1):
        clipped(m, [(s * 4.75, 9.42), (s * 10.7, 9.42)], EARTH, .72, .52, "glossy", 24)
    _stand(m, [
        (-4.95, 8.35, lambda: plants.fanpalm(m, 1.75, 22, trunk=2.9)), (5.1, 8.2, lambda: plants.fanpalm(m, 1.25, 13)),
        (6.9, 7.75, lambda: plants.bush(m, "croton", 1.25, .95)), (8.5, 7.8, lambda: plants.bush(m, "hibiscus", 1.2, 1.25, plain=True)),
        (-5.75, 7.75, lambda: plants.bush(m, "croton", 1.1, .9, plain=True)), (-8.5, 7.8, lambda: plants.bush(m, "ixora", 1.3, .95, plain=True)),
        (2.1, 9.55, lambda: gardens.spiky(m, "agave", .75)), (-2.2, 9.55, lambda: gardens.spiky(m, "agave", .7, plain=True)),
        (3.4, 9.55, lambda: plants.bush(m, "periwinkle", .8, .36, plain=True)), (-3.5, 9.55, lambda: plants.bush(m, "periwinkle", .9, .34, plain=True)),
    ])


def painter(m):
    """His ladder against the boards he did yesterday, and his paint."""
    with m.along((HX, FRONT), (-HX, FRONT)), m.at(HX + 6.86, 0, EARTH):
        rooftop.ladder(m, 3.9, .42, "wood")
    with m.at(-7.55, 7.75, EARTH):
        props.pail(m, tint="white", full="#f0d074")


def sunny_side(m):
    """What hangs from the balcony, the lodgers' meters, and two boxes that hum all night, between the windows and not over them."""
    life.basket(m, .02), life.balcony_pots(m, .3)
    with m.along((HX, BACK), (HX, FRONT)):
        meters(m, 13.2)
        rooftop.split(m, 2.8, 3.74), rooftop.split(m, 5.4, 3.7)
        with m.at(5.35, 0, 7.05):
            rooftop.dish(m, aim=30, wall=True)
    _warm_wall(m)
    with m.along((HX, BACK + .2), (HX, FRONT - .3), EARTH):
        gardens.weeds(m, 15.2, .3, plain=True)


def _warm_wall(m):
    """What the lodgers have planted along it, each under his own window, and nobody cuts. The meters and the balcony stay free."""
    mix = ("croton 3 hibiscus 3 glossy 2 schefflera 1", "ti banana leafy", "periwinkle straw fern")
    with m.at(0, 0, EARTH):
        for y0, y1, out, high, tall in ((-8.6, -5.5, .78, 1.05, .6), (-4.5, -1.2, .66, .9, .3), (1.8, 3.35, .7, 1.1, .5), (4.95, 6.7, .74, .85, .4)):
            bed = [(HX + .05, y0), (HX + .05, y1), (HX + out, y1 - .12), (HX + out - .1, y0 + .1)]
            planting.thicket(m, bed, mix, high, back=(0,), standing=tall, rim="stones", plain=True)


def meters(m, x):
    """One meter for each pair of rooms, on a board, with a pipe up to the eave and the cable from the street. 330 triangles."""
    with m.at(x, 0, 0):
        box(m, "gloss", (-.5, -.05, 1.15), (.5, 0, 1.95), bevel=.006, hide="f", tint="#8d948f")
        for k in range(6):
            a, b = -.32 + .32 * (k % 3), 1.74 - .36 * (k // 3)
            box(m, "gloss", (a - .1, -.11, b - .15), (a + .1, -.05, b + .12), bevel=0, hide="f", tint="silver")
            with m.at(a, -.11, b + .01, tip=90):
                lathe(m, "gloss", [(.082, 0), (.08, .05), (.05, .075), (0, .08)], seg=9, limit=60, tint="#b9c6c6")
        for a, z0, z1 in ((.38, 1.95, EAVE + .28), (-.38, .05, 1.15)):
            rod(m, "duct", (a, -.06, z0), (a, -.06, z1), .03, 7, end="flat", tint="silver")
        rod(m, "duct", (.38, -.06, EAVE - .62), (.38, -.3, EAVE - .36), .03, 7, end="none", tint="silver")
    fittings.cable(m, (x + .38, -.5, EAVE - .1), (x - .6, -1.3, EAVE + .05), .06, lines=1, n=5)


def shady_side(m):
    """A step to the side door, two bins that everybody uses and nobody takes out, and the domino table."""
    with m.along((-HX, FRONT), (-HX, BACK)):
        box(m, "cement", (4.1 - .7, -.62, -.05), (4.1 + .7, .02, FLOOR - .212), bevel=.02, hide="bf", tint="#b9b3a7"), box(m, "cement", (4.1 - .7, -.98, -.05), (4.1 + .7, -.6, FLOOR - .4), bevel=.02, hide="bf", tint="#b9b3a7")
        for x, tint in ((6.0, "#3d6a58"), (6.75, "#4a5960")):
            _bin(m, x, -.55, tint)
        rooftop.split(m, 13.2, 3.74)
        life.dominoes(m, 10.6, EARTH)
        gardens.weeds(m, 15.5, .5, plain=True)


def _bin(m, x, y, tint):
    """A wheeled bin. 120 triangles."""
    with m.at(x, y, EARTH, turn=m.rnd(-9, 9)):
        lathe(m, "plastic", [(.3, .04), (.39, .92), (.41, .92), (.41, .96), (.38, .96)], seg=4, first=45, limit=25, tint=tint)
        box(m, "plastic", (-.31, -.34, .96), (.31, .3, 1.02), bevel=.014, tint=tint)
        for s in (-1, 1):
            rod(m, "rubber", (s * .24, .27, .1), (s * .3, .27, .1), .1, 9, tint="black")


def back(m):
    """The lodgers' own way up, built by one of them: a landing, twenty-three treads and a rail. The cook sits beside his door, by the gas."""
    y0, y1, x1, x0, n = BACK - .1, BACK - .96, 4.85, -.32, 22
    box(m, "dock", (x1, y1, UPPER - .06), (x1 + 1.5, y0 + .1, UPPER - .01), bevel=.006, tint="#a3927a")
    run, rise = (x1 - x0) / n, (UPPER - EARTH) / (n + 1)
    for k in range(n):
        x, z = x1 - run * (k + 1), UPPER - .01 - rise * (k + 1)
        box(m, "dock", (x - .02, y1 + .03, z - .038), (x + run, y0 - .03, z), bevel=0, tint="#a3927a", vary=.08)
    for y in (y1 + .02, y0 - .02):
        beam(m, "dock", (x1 + .02, y, UPPER - .18), (x0 - .05, y, EARTH + .02), .04, .25, bevel=0, tint="#93826a")
    _stair_rail(m, x0, x1, y1, n, rise, run)
    with m.along((-HX, BACK), (HX, BACK)):
        with m.at(HX - 4.2, -.02, EARTH):
            fittings.gas_bottles(m, n=2, cage=False)
        box(m, "cement", (HX - 2.62 - .7, -.6, -.05), (HX - 2.62 + .7, .02, FLOOR - .15), bevel=.02, hide="bf", tint="#b9b3a7")
        fittings.bulb(m, HX - 2.62 + .85, -.2, 3.3, .045, .1)
        props.prop(m, "chair_plastic", HX - 1.35, -.55, EARTH, 12, light=True, tint="white"), props.broom(m, HX - 3.5, -.3, EARTH, tip=9)
        props.pail(m, HX - .7, -.62, EARTH, tint="#3f8f86")
        for x, y, z, tone in ((HX + 1.5, -.5, 0, "tan"), (HX + 2.15, -.48, 0, "#c9a87a"), (HX + 1.8, -.5, .4, "#b58d5c")):
            crate(m, x, y, EARTH + z, m.rnd(-9, 9), .6, .44, .39, tone)
        for x in (2.73, 16.47):
            stain(m, "drip", x, 7.45, .5, 1.5, .5, .022)


def _stair_rail(m, x0, x1, y, n, rise, run):
    """Posts at every fourth tread, and two rails that follow them down and round the landing."""
    look = dict(bevel=0, tint="#a3927a")
    for x in (x1 + .04, x1 + 1.46):
        beam(m, "dock", (x, y, -.1), (x, y, UPPER + RAIL + .08), .09, .09, **look)
    for k in range(4, n, 4):
        x, z = x1 - run * (k - .5), UPPER - rise * k
        beam(m, "dock", (x, y, z - .25), (x, y, z + .84), .06, .06, **look)
    foot = (x0 + .1, y, EARTH + rise + .9)
    beam(m, "dock", (x0 + .1, y, 0), foot, .09, .09, **look)
    for h in (RAIL, RAIL * .5):
        down = (0, 0, RAIL - h)
        beam(m, "dock", np.subtract((x1, y, UPPER + RAIL), down), np.subtract(foot, down), .05, .08, **look)
        beam(m, "dock", (x1, y, UPPER + h), (x1 + 1.5, y, UPPER + h), .05, .08, **look)
        beam(m, "dock", (x1 + 1.46, y, UPPER + h), (x1 + 1.46, y + .86, UPPER + h), .05, .08, **look)


def on_the_roof(m):
    """An aerial from when there was one channel, a vent, and a sheet somebody nailed on after the last storm."""
    with m.at(2.2, FRONT + OVER - RUN, TOP):
        rooftop.aerial(m, 1.7, on="seam", guys=False)
    with m.at(-5.2, 5.4, EAVE + (FRONT + OVER - 5.4) * K):
        rooftop.patch(m, "metal", 1.5, .9, SLOPE, tint="#c9cfcc")
    with m.at(HX - .9, -4.2, EAVE + (OVER + .9) * K, turn=-90):
        rooftop.vent(m, .4, slope=SLOPE)
    for turn, half, out in ((0, HX, FRONT), (180, HX, -BACK), (90, 8., HX), (-90, 8., HX)):
        with m.at(0, 0 if turn in (0, 180) else (FRONT + BACK) / 2, 0, turn=turn):
            _runs(m, half, out)


def _runs(m, half, out):
    """What comes down one slope: rust from the nails, and under the ventilators and along the ridge the black that grows on white tin."""
    spots = [(s * (half - m.rnd(2.55, 2.7)), 2.5, kind, m.rnd(.7, 1.)) for s in (-1, 1) for kind in ("drip", "rustrun")]
    spots += [(m.rnd(3.2 - half, half - 3.2), m.rnd(1.6, 2.8), m.pick(("drip", "drip", "rustrun")), m.rnd(.6, 1.2)) for _ in range(6)]
    for x, up, kind, wide in spots:
        with m.at(x, out + OVER - up, EAVE + up * K):
            rooftop.streak(m, SLOPE, "seam", kind, wide, m.rnd(.75, .95) * up, m.rnd(.7, .95))
