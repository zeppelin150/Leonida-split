"""The bar under La Caracola: three arches without doors, and behind them a long counter, eight stools, a wall of bottles and a snail that lost an eye."""
import numpy as np

from parts import barroom, furniture_light, lamps, signs_more
from parts.shopfront import counter
from parts.walls import slab
from parts.wear import stain
from parts.mouldings import blocks
from shop.letters import lay, moved, strokes
from shop.solids import box, floor, lathe, panel, tube

from .lm_hotels_cara_plan import CEIL, LOBBY, NIB, SHOP, WALK, WALL
from .lm_hotels_cara_street import BARS, arch

X0, X1, DEEP = 6.5, 18.5, 6.2                                            # the room in the front wall's own measure
RED, DADO = "#8e3b2e", "#4a2a20"


def bar(m):
    with m.along((LOBBY - NIB, SHOP), (-20.6, SHOP)):
        shell(m)
        works(m)
        guests(m)
        with m.at(BARS[1], 0, 0):
            for line in strokes(moved(lay("EL CARACOL TUERTO", "tubescript", .26), 0, 3.7), .26, .03):
                tube(m, "led", np.insert(line, 1, -.045, 1), .009, 4, "none", tint="#8ff0e4")
            for s in (-1.4, -.5, .5, 1.4):
                box(m, "iron", (s - .01, -.045, 3.69), (s + .01, 0, 3.71), bevel=0, hide="f", tint="black")


def shell(m):
    """Floor, ceiling and four walls."""
    floor(m, "checker", [(X0, DEEP), (X0, .3), (X1, .3), (X1, DEEP)], WALK, cut=1.5)
    floor(m, "paint", [(X0, DEEP), (X0, .3), (X1, .3), (X1, DEEP)], CEIL - .1, cut=3., flip=True, tint="#d8c7a2")
    blocks(m, "varnish", [(x - .07, .34, CEIL - .3) for x in np.arange(X0 + 1, X1, 1.66)], [(x + .07, DEEP, CEIL - .1) for x in np.arange(X0 + 1, X1, 1.66)], "lrb", "#6b4a30")
    with m.at(0, .34, 0):
        panel(m, "stucco", slab(X1 - X0, CEIL - WALK, WALK) + (X0, 0), [arch().hole(x, WALK) for x in BARS], cut=2., flip=True, tint=WALL)
    for a, b in (((X0, .34), (X0, DEEP)), ((X0, DEEP), (X1, DEEP)), ((X1, DEEP), (X1, .34))):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            panel(m, "stucco", slab(long, CEIL - 1.2, 1.2), cut=2., tint=RED), panel(m, "tiles", slab(long, 1.2 - WALK, WALK), cut=2., tint=DADO)
            box(m, "varnish", (0, -.03, 1.18), (long, 0, 1.25), bevel=.008, hide="f", tint="#6b4a30")
            stain(m, "soot", long * .4, 3.4, 2.5, 1.2, .3)


def works(m):
    """The counter and everything behind it."""
    counter(m, ((8.6, 3.7), (16.4, 3.7)), front="panel", tint="#2f6a63", top="varnish", trim="#d9b45c")
    with m.at(0, DEEP, 0):
        barroom.back_bar(m, 8.8, 16.2, 1.15, 2.75, rows=3, tint="#6b4a30")
        box(m, "varnish", (8.6, -.5, WALK), (16.4, 0, 1.02), bevel=.01, hide="bf", cut=2., tint="#5a3a26")
        box(m, "steel", (8.55, -.54, 1.02), (16.45, 0, 1.06), bevel=.006, hide="f", tint="silver")
        signs_more.painted(m, "NO CREDIT, MUCHO GUSTO", 12.5, 3.13, .3, "slab", "#f0d9a0", fit=(5.2, .3), left=.95)
    barroom.taps(m, 12.5, 3.95, 1.21, 0, ("royal", "white", "yellow", "red"))
    barroom.drinks(m, [(9.5, 3.55), (11.1, 3.6), (14.3, 3.55), (15.6, 3.62)], 1.21)
    box(m, "smooth", (15.0, 3.85, 1.215), (15.4, 4.15, 1.5), bevel=.02, hide="b", tint="charcoal")


def guests(m):
    """Stools not quite in line, tables by the arches, a jukebox, a fish, fans and lamps."""
    for k in range(8):
        furniture_light.stool(m, 9.1 + k * 1. + m.rnd(-.12, .12), 3.05 + m.rnd(-.08, .08), WALK, .78, tint="oxblood", legs="silver")
    for x, y in ((7.6, 1.4), (10.55, 1.5), (14.45, 1.45), (17.5, 1.5)):
        furniture_light.round_table(m, x, y, WALK, .36, tint="#7a4a2a", top="varnish", things=3)
        for a in (20, 200):
            furniture_light.chair(m, x + .68 * np.cos(np.radians(a)), y + .68 * np.sin(np.radians(a)), WALK, a + 90 + m.rnd(-12, 12), tint="#7a4a2a", stuff="varnish")
    barroom.jukebox(m, X1 - .35, 3.4, WALK, 90)
    with m.along((X0, .34), (X0, DEEP)):
        barroom.marlin(m, 3., 2.5, 0)
    for x in (10.4, 14.6):
        lamps.ceiling_fan(m, x, 2., CEIL - .3, drop=.45, r=.7, light=False, plain=True, wood="varnish", tint="#6b4a2e")
    for k, x in enumerate((9.3, 11.4, 13.6, 15.7)):
        box(m, "rubber", (x - .006, 3.594, 2.5), (x + .006, 3.606, CEIL - .1), bevel=0, hide="tb", tint="black")
        lathe(m, "gloss", [(0, 2.49), (.045, 2.48), (.185, 2.33), (.19, 2.33), (.05, 2.5), (.03, 2.52)], x, 3.6, 0, 12, limit=50, tint="#d9992f")
        lathe(m, "led", [(0, 2.32), (.05, 2.36), (.03, 2.45)], x, 3.6, 0, 8, tint="#ffd9a0")
