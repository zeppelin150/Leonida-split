"""The room seven metres under the Dry Storage Company. It was the cistern of the sponge firm, so its walls are white brick and its ceiling is a row of shallow vaults
between iron beams; now four tables of plants stand in it under lamps, and everything else is pipes.

One is always inside it, so its walls look inwards, and a plain box of concrete closes it from without. What grows is in owned_grow_plants.py, what people work with in
owned_grow_work.py, the lift in owned_lift.py.
"""
import math

import numpy as np

from parts import wear, yard_more
from parts.steel import grating
from shop.solids import box, floor

from . import owned_grow_plants, owned_grow_work, owned_rooms as own
from .owned_lift import lift

W, D, HIGH = 12., 9., 3.6                                      # the inner half width, half depth and the crown of the vaults
SPRING, BEAMS = 3.4, 12                                        # where the vaults start, and how many there are
FOIL = (("front", -4.6, 12.), ("right", -9., 9.), ("back", -5.2, 12.))          # where foil hangs: wall, from, to


def room(m):
    shell(m), vaults(m), foil(m)
    with m.at(0, 0, .012):          # a finger above the lowest level, where the picture maker lays its ground
        ground(m), owned_grow_plants.rows(m), owned_grow_work.work(m)
    lift(m, -9., -6., HIGH - .22)


def line(side):
    """The line of an inner wall, left to right as one faces it."""
    return dict(front=((-W, D), (W, D)), right=((W, D), (W, -D)), back=((W, -D), (-W, -D)), left=((-W, -D), (-W, D)))[side]


def shell(m):
    """White bricks that have sweated for a hundred years, green paint to the height of a hand, and the box round it all."""
    for side in ("front", "right", "back", "left"):
        a, b = line(side)
        long = math.dist(a, b)
        with m.along(a, b):
            m.grid("whitebrick", [[(x, 0, z) for x in np.linspace(0, long, 9)] for z in (0, 1.2, 2.4, HIGH)], tint="#dfe0d6")
            own.strips(m, [(0, long)], .006, 0, 1.0, "#6f8f86", "kt")
            wear.band(m, "streaks", 0, long, 3.35, 1.8, .6, -.001), wear.band(m, "splash", 0, long, 0, .9, .6, -.0065)
    a, b = W + .3, D + .3
    m.quads("concrete", [[(x0, y0, -.4), (x1, y1, -.4), (x1, y1, HIGH + .4), (x0, y0, HIGH + .4)] for x0, y0, x1, y1 in ((-a, -b, a, -b), (a, -b, a, b), (a, b, -a, b), (-a, b, -a, -b))], tint="#8d8a84")
    m.quads("concrete", [[(-a, -b, HIGH + .4), (a, -b, HIGH + .4), (a, b, HIGH + .4), (-a, b, HIGH + .4)], [(-a, b, -.4), (a, b, -.4), (a, -b, -.4), (-a, -b, -.4)]], tint="#8d8a84")


def vaults(m):
    """Shallow vaults of brick from beam to beam, the beams rusty where the lime has gone."""
    deep = 2 * D / BEAMS
    for k in range(BEAMS):
        y = -D + deep * k
        u = np.linspace(0, 1, 7)
        arch = [(y + deep * t, SPRING + (HIGH - SPRING) * math.sin(math.pi * (.12 + .76 * t)) ** .8) for t in u]
        m.grid("whitebrick", [[(x, v, z) for x in np.linspace(-W, W, 7)] for v, z in arch][::-1], uv=[[(x, v * 1.02) for x in np.linspace(-W, W, 7)] for v, _ in arch][::-1], tint="#cfcfc4")
        if k:
            box(m, "iron", (-W, y - .05, SPRING - .05), (W, y + .05, SPRING + .12), bevel=0, hide="lrt", cut=3, tint="#8a5a42"), box(m, "iron", (-W, y - .09, SPRING - .07), (W, y + .09, SPRING - .05), bevel=0, hide="lr", cut=3, tint="#8a5a42")


def ground(m):
    """Grey paint on concrete, two gutters with their gratings, wet places, and rubber where people stand."""
    square = [(-W, -D), (W, -D), (W, D), (-W, D)]
    drains = [(x - .1, -8.4, x + .1, 8.4) for x in (-1.65, 6.15)]
    floor(m, "concrete", square, 0, drains, cut=1.5, tint="#a9aca2")
    for x0, y0, x1, y1 in drains:
        m.quads("dark", [[(x0, y0, -.08), (x1, y0, -.08), (x1, y1, -.08), (x0, y1, -.08)], [(x0, y0, -.08), (x0, y1, -.08), (x0, y1, 0), (x0, y0, 0)], [(x1, y1, -.08), (x1, y0, -.08), (x1, y0, 0), (x1, y1, 0)], [(x1, y0, -.08), (x0, y0, -.08), (x0, y0, 0), (x1, y0, 0)], [(x0, y1, -.08), (x1, y1, -.08), (x1, y1, 0), (x0, y1, 0)]])
        for y in np.arange(y0, y1 - .01, 2.1):
            grating(m, x0 + .003, y, x1 - .003, y + 2.097, -.004, "y", plain=True, frame=False)
    for x, y, s in ((2.3, -4.1, 1.3), (-5.2, 5.5, 1.1), (9.7, -3.2, 1.5), (-1.2, .8, 1.), (9.8, 5.2, .9)):
        yard_more.oil(m, x, y, .004, s, .45)
    for x, y, turn in ((2.25, 2.4, 0), (-8.1, -2.3, 90), (-5.6, -1.2, 0)):
        with m.at(x, y, 0, turn=turn):
            box(m, "rubber", (-.45, -.8, 0), (.45, .8, .014), bevel=.004, hide="b", tint="#3a3d3c")
    for a, b in (((-7.1, -8.6), (-7.1, -4.1)), ((-7.1, -4.1), (-11.4, -4.1))):
        yard_more.line(m, a, b, .1, .004, "#d9a521", .5, "#a9aca2")


def foil(m):
    """Foil on battens behind the plants, hung in breadths that overlap, taped, and never quite flat."""
    for side, lo, hi in FOIL:
        a, b = line(side)
        long = math.dist(a, b)
        first, last = {"front": (lo + W, hi + W), "right": (0, long), "back": (W - hi, W - lo)}[side]
        n = round((last - first) / 1.3)
        edges = np.linspace(first, last, n + 1)
        with m.along(a, b):
            for k, (p, q) in enumerate(zip(edges, edges[1:])):
                breadth(m, p, q + .03 * (k < n - 1), .04 + .006 * (k % 2))
            box(m, "bare", (first, -.06, 3.12), (last, 0, 3.17), bevel=0, hide="f", tint="#b9a581")


def breadth(m, x0, x1, off):
    """One breadth: its inner corners lie a little in front or behind and are painted lighter or darker, because what foil mirrors is mostly other foil."""
    nx, nz = 5, 9
    xs, zs = np.linspace(x0, x1, nx), np.linspace(.02, 3.13, nz)
    p = np.array([[(x, -off, z) for x in xs] for z in zs])
    p[1:-1, 1:-1, 1] += np.clip(m.dice.normal(0, .016, (nz - 2, nx - 2)), -.03, .03)
    p[1:-1, 1:-1, 0] += np.clip(m.dice.normal(0, .03, (nz - 2, nx - 2)), -.05, .05)
    p[1:-1, 1:-1, 2] += np.clip(m.dice.normal(0, .04, (nz - 2, nx - 2)), -.07, .07)
    grey = np.clip(m.dice.normal(.8, .14, (nz, nx, 1)), .45, 1.) * (.97, .99, 1.)
    m.grid("foil", p, tint=grey.reshape(-1, 3))
    for z in (1.1, 2.2):
        m.quads("plastic", [[(x1 - .06, -off - .033, z + .9 * s), (x1 + .0, -off - .033, z + .9 * s), (x1 + .0, -off - .033, z + .9 * s + .12), (x1 - .06, -off - .033, z + .9 * s + .12)] for s in (-.5, .3)], tint="#9aa3a6")
