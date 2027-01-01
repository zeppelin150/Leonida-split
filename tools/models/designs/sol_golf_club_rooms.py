"""The trophy room of the golf club, which is really there behind its window: shelves of cups, boards of honour, the fish that was caught from the ninth tee, two sofas."""
import math

import numpy as np

from parts import barroom, furniture, furniture_light, lamps, rooms
from shop import letters
from shop.solids import beam, box, floor, lathe, rod, tube

GREEN, WOOD, GOLD, CREAM = "#9db59c", "#8a5a34", "#e3bd5a", "#f0e6cf"
WIDE, DEEP, HIGH = 5.5, 3.5, 3.05


def trophies(m, window):
    """Three walls, a floor, a ceiling, and what stands there; drawn as one sees it from the veranda, y going in."""
    with m.along((10.5, 5.), (-10.5, 5.)), m.at(10.5 - window[0], .13, .36):
        _shell(m)
        for s in (-1, 1):
            _shelves(m, s * 1.95, s)
        _honours(m, 0.)
        barroom.marlin(m, 0, 2.62, DEEP - .09, 1.9)
        furniture.rug(m, 0, 1.55, .004, 3.2, 1.9, 0, "kilim", "#8a3a30", "#e0cfa4")
        for s in (-1, 1):
            furniture_light.sofa(m, s * 1.75, 1.45, 0, 1.55, 90 * s, "#7a3f2a", "varnish", pillows=(GREEN,))
        furniture_light.table(m, 0, 1.45, 0, 1.0, .6, .45, 0, WOOD, "varnish")
        cup(m, 0, 1.45, .45, 1.9, "#dfe3e6")
        lamps.chandelier(m, 0, 1.5, HIGH, .55, 5, .3, "#8a6a30")
        rooms.lamp(m, -2.45, .55, 0., .5)


def _shell(m):
    """Green walls over brown panels."""
    w = WIDE / 2
    floor(m, "varnish", [(-w, 0), (w, 0), (w, DEEP), (-w, DEEP)], 0, cut=2., tint="#a5743f"), floor(m, "paint", [(-w, 0), (w, 0), (w, DEEP), (-w, DEEP)], HIGH, cut=2., flip=True, tint="#f3ecd8")
    sill, head, half = .31, 2.81, 2.25                                      # round the window, seen from in there
    m.quads("paint", [[(b, .01, lo), (a, .01, lo), (a, .01, hi), (b, .01, hi)] for a, b, lo, hi in ((-w, -half, 0, HIGH), (half, w, 0, HIGH), (-half, half, 0, sill), (-half, half, head, HIGH))], tint=GREEN)
    for a, b, long in (((-w, 0), (-w, DEEP), DEEP), ((-w, DEEP), (w, DEEP), WIDE), ((w, DEEP), (w, 0), DEEP)):
        with m.along(a, b):
            m.quads("paint", [[(0, 0, 1.), (long, 0, 1.), (long, 0, HIGH), (0, 0, HIGH)]], tint=GREEN)
            m.quads("varnish", [[(0, 0, 0), (long, 0, 0), (long, 0, 1.), (0, 0, 1.)]], tint=WOOD)
            box(m, "varnish", (0, -.035, .98), (long, 0, 1.04), bevel=.006, hide="f", tint="#a06c3e"), box(m, "gloss", (0, -.05, HIGH - .1), (long, 0, HIGH), bevel=.01, hide="f", tint=CREAM)
            for k in range(round(long / .6)):
                x = (k + .5) * long / round(long / .6)
                box(m, "varnish", (x - .2, -.012, .2), (x + .2, 0, .86), bevel=.01, hide="f", tint="#99663a")


def cup(m, x, y, z, size=1., metal="#e6c15c"):
    """A cup with two ears on a dark foot, .34 high times size. 130 triangles."""
    with m.at(x, y, z, turn=m.rnd(-25, 25), size=size):
        box(m, "varnish", (-.045, -.045, 0), (.045, .045, .05), bevel=.005, hide="b", tint="#3a2418")
        lathe(m, "brass", [(.032, .05), (.012, .09), (.016, .12), (.05, .17), (.062, .24), (.068, .3), (.055, .3), (.0, .2)], seg=9, limit=50, tint=metal)
        for s in (-1, 1):
            tube(m, "brass", [(s * .06, 0, .275), (s * .105, 0, .27), (s * .1, 0, .205), (s * .05, 0, .175)], .006, 4, tint=metal)


def _shelves(m, x, side):
    """An open case against the back wall with three rows of cups, a few bowls, and a ball on a stand."""
    y = DEEP - .36
    for z in (1.08, 1.52, 1.96, 2.4):
        box(m, "varnish", (x - .72, y, z - .03), (x + .72, DEEP, z), bevel=.005, hide="f", tint=WOOD)
    for s in (-1, 1):
        box(m, "varnish", (x + s * .74 - .02, y, 1.04), (x + s * .74 + .02, DEEP, 2.44), bevel=.005, hide="f", tint=WOOD)
    for k, z in enumerate((1.08, 1.52, 1.96)):
        for j in range(4):
            cup(m, x - .51 + .34 * j + m.rnd(-.03, .03), y + .17, z, (.95, 1.1, .8, 1.15)[(j + k + (side > 0)) % 4], ("#e6c15c", "#dfe3e6", "#c98a4a")[(j * 2 + k) % 3])


def _honours(m, x):
    """Two boards with gold lettering: the champions, whose names are too small to read from out here, and a shorter list."""
    for s, head in ((-1, "CAMPEONES"), (1, "HOLE IN ONE")):
        with m.at(x + s * .55, DEEP - .02, 1.72):
            box(m, "varnish", (-.48, -.04, -.56), (.48, 0, .56), bevel=.012, hide="f", tint="#4a2c1a")
            letters.flat(m, "gloss", [(GOLD, letters.moved(letters.lay(head, "slab", .085, fit=.8), z=.44))], y=-.043)
            for k in range(9 if s < 0 else 2):
                z, w = .28 - .09 * k, m.rnd(.2, .34)
                m.quads("gloss", [[(a, -.0425, z), (a + b, -.0425, z), (a + b, -.0425, z + .03), (a, -.0425, z + .03)] for a, b in ((-.4, .12), (-.2, w))], tint=GOLD)


def club(m, a, b, wood=False):
    """A golf club from its grip at a to its head at b, lying or leaning. 45 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / math.dist(a, b)
    rod(m, "gloss", a, a + way * .25, .013, 5, tint="#23262a"), rod(m, "chrome", a + way * .25, b, .006, 4, end="none", tint="silver")
    side = np.cross(way, (.2, .9, .1))
    side = side / np.linalg.norm(side)
    beam(m, "varnish" if wood else "chrome", b - side * .015, b + side * .1, .05, .035 if wood else .014, up=way, bevel=.006, tint="#7a4a2a" if wood else "silver")
