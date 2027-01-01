"""In front of the casino: a red carpet from the kerb to the revolving door, two fountains lit from below, the valet's desk, and the car one could win since the spring before last."""
import math

import numpy as np

from parts import cars, fountains, furniture, gardens, planting, plants_more, pools, resort, signs, signs_more, street
from parts.wear import stain
from shop.solids import box, lathe, rod

from .resort_casino_plan import GOLD, GROUND, RED, TEAL, TRIM
from .resort_kit import bulbs


def yard(m):
    with m.at(0, 0, GROUND):
        carpet(m)
        valet(m)
        for s in (-1, 1):
            fountain(m, s * 21.2)
            corner(m, s)
        prize(m, -29.6, 24.6)
        taxi(m)
    for _ in range(26):
        stain(m, m.pick(("blot", "mud", "oil")), m.rnd(-33, 33), m.rnd(19, 26), m.rnd(.8, 2.4), m.rnd(.5, 1.2), m.rnd(.2, .45), GROUND + .005, flat=True)


def carpet(m):
    box(m, "canvas", (-1.5, 18.9, 0), (1.5, 26.9, .016), bevel=0, hide="b", cut=1.2, tint="#a51c2a")
    for s in (-1, 1):
        box(m, "canvas", (s * 1.41 - .05, 18.9, .016), (s * 1.41 + .05, 26.9, .019), bevel=0, hide="b", cut=2., tint=GOLD)
        street.queue_rope(m, [(s * 1.95, y, 0) for y in (19.4, 21., 22.9, 24.6, 26.3)], tint="#c8323c")
        with m.at(s * 3.4, 18.95, 0):
            gardens.potted(m, "areca", "glazed", tint=TEAL, plain=True)


def valet(m):
    """A desk under an umbrella, the board with keys, a cart with somebody's whole life on it."""
    with m.at(5.4, 25.1, 0, turn=10):
        box(m, "varnish", (-.45, -.28, 0), (.45, .28, 1.05), bevel=.012, hide="b", tint="#8a5a34"), box(m, "brass", (-.52, -.34, 1.05), (.52, .32, 1.1), bevel=.01, tint=GOLD)
        with m.at(0, .285, .62, turn=180):
            signs.lettered(m, (("VALET", "motel", "#ffe9b8", 0, 0, .6, .18),), .74, .3, tint=RED, rim=GOLD, thick=.02)
        with m.at(0, -.29, .5):
            for k in range(15):
                rod(m, "chrome", (-.32 + .16 * (k % 5), -.03, .25 - .2 * (k // 5)), (-.32 + .16 * (k % 5), -.03, .17 - .2 * (k // 5)), .014, 4)
    furniture.umbrella(m, 6.5, 24.7, 0, 1.25, 2.45, "round", (RED, "#f4ead2"), plain=True)
    resort.luggage_cart(m, -4.7, 20.3, 0, 74, cases=("oxblood", "#c9a46a", TEAL))
    signs_more.sandwich(m, x=-3.6, y=25.6, turn=8, lines=(("TONIGHT", "butter"), ("LOOSEST SLOTS", "chalk"), ("ON THE ISLAND", "chalk"), ("(ONLY SLOTS)", "coral")))


def fountain(m, x):
    """A long basin with a row of jets, and a shell in the middle that spills."""
    with m.at(x, 25.1, 0):
        pools.raised_pool(m, pools.stadium(6.6, 2.1), high=.5, tint="#f3ead6", band="teal", wall="pooltiles", paint="#5fb5ad", wet="#58cdd0", plain=True)
        fountains.fountain(m, 0, 0, .05, .85, 2.3, 2, wall=.42, plain=True, tint="#efe4cc")
        for s in (-1, 1):
            for k in range(3):
                px = s * (1.25 + .62 * k)
                jet(m, px, 1.55 - .28 * k)
        for s in (-1, 1):
            pools.pool_lamps(m, [(s * 2.9, 0, -90 * s)], z=.34, lights=False)


def jet(m, x, high):
    """Water thrown up and falling back: a thin stem and a veil round it."""
    lathe(m, "glass", [(.035, .42), (.025, high * .7), (.05, high)], x, 0, 0, 6, limit=80, tint="#eef8fa", fade=.6)
    lathe(m, "glass", [(.2, .42), (.17, high * .55), (.1, high * .92), (.02, high + .05)], x, 0, 0, 8, limit=80, tint="#e2f3f6", fade=.28)
    lathe(m, "glass", [(.34, .455), (.0, .47)], x, 0, 0, 8, tint="#ffffff", fade=.55)
    lathe(m, "brass", [(.07, .3), (.07, .44), (.03, .48)], x, 0, 0, 6, tint=GOLD)


def corner(m, s):
    """Date palms in round beds at either end, and a lamp under each that throws light up into the leaves."""
    for x, h in ((15.9, 5.), (26.4 if s > 0 else 25.7, 5.6)):
        with m.at(s * x, 25.3, 0):
            lathe(m, "smooth", [(1., 0), (1., .42), (.9, .48), (.78, .46), (.76, .36)], seg=20, limit=50, tint=TRIM)
            lathe(m, "soil", [(.78, .38), (0, .42)], seg=12)
            with m.at(0, 0, .38):
                gardens.tuft(m, "periwinkle" if s > 0 else "arrow", [(.5 * math.cos(a), .5 * math.sin(a), 0) for a in np.linspace(0, 6, 9)], .4)
                plants_more.datepalm(m, h, leaves=24, plain=False, fruit=4)
                lathe(m, "lamp", [(.1, 0), (.09, .08), (0, .1)], .55, .45, 0, 8, limit=70, tint="#ffdca0")
    if s > 0:
        planting.thicket(m, [(29, 24), (34.4, 24), (34.4, 26.4), (29, 26.4)], "show", .95, standing=.35, rim="stone", plain=True)


def prize(m, x, y):
    """A gold convertible's poor cousin on a round stage: a coupe painted gold, its tyres long flat, the rope still up."""
    with m.at(x, y, 0):
        lathe(m, "gloss", [(2.45, 0), (2.45, .3), (2.35, .36), (0, .36)], seg=36, limit=50, tint=RED)
        lathe(m, "brass", [(2.43, .24), (2.5, .28), (2.43, .32)], seg=36, tint=GOLD)
        points = [(2.46 * math.cos(a), 2.46 * math.sin(a), .13) for a in np.linspace(0, math.tau, 49)[:-1]]
        bulbs(m, points, [(p[0], p[1], 0) for p in points], .05, ("#ffe6ad", "#ffb44a"))
        cars.car(m, 0, 0, .36, 118, "#d6a133", "coupe", .25, "flat", plate="WINNER")
        with m.at(1.6, 1.95, .36, turn=168):
            for sx in (-.45, .45):
                rod(m, "brass", (sx, .02, 0), (sx, .02, 1.), .02, 6, tint=GOLD)
            with m.at(0, 0, .95):
                signs.lettered(m, (("WIN THIS CAR", "motel", RED, 0, .09, 1.1, .2), ("since 2026", "script", "#5a482e", 0, -.11, .6, .12)), 1.2, .46, tint="cream", rim=GOLD, thick=.03, back=True)


def taxi(m):
    """A cab waiting under the gold, its driver gone in to try just once."""
    cars.car(m, 10.2, 24., 0, 90, "#e7c64a", "saloon", .35, sign="TAXI", plate="SOL 88")
