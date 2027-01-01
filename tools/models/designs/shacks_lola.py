"""TIA LOLA: the one house in the row that was built to stay. Cobalt blue stucco, a red foot, tiles wherever there were any left over.

A stair goes up its side to the roof, where she hangs her washing and sits in the evening. The bell in the gable means the food is ready.
"""
import math

import numpy as np

from parts import cloth, fittings, furniture, gardens, plants, props, rooms, roofs, screens
from parts.doors import Door
from parts.screens import grille
from parts.walls import render
from parts.wear import band, patches
from parts.windows import Window
from shop.letters import flat, lay, moved, raised
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import DOOR, EDGE, FLOOR, FRONT, HALF, HATCH, LOW, MIDDLE, SILL, THING, boards, cut

LEFT, RIGHT, BACK, ROOF, TOP = 3.85, -3.28, -3.5, 3.02, 3.5           # the walls; the roof she walks on; the top of the wall round it
BLUE, RED, YELLOW, WHITE = "#34599c", "#a04731", "#eab03a", "#f3eddf"
MENU = (("ROPA VIEJA", "11"), ("PARGO FRITO", "14"), ("FRITURAS", "7"), ("TOSTONES", "4"), ("FLAN", "4"), ("CAFE", "2"))


def draw(m):
    patio(m)
    shell(m)
    front(m)
    gable(m)
    stair(m)
    rooftop(m)
    on_the_patio(m)
    behind(m)


def patio(m):
    """Her deck is a slab, with clay tiles on it and a white edge."""
    box(m, "stucco", (-HALF, -HALF, LOW), (HALF, EDGE, FLOOR - .07), bevel=0, hide="b", tint=RED)
    box(m, "stone", (-HALF - .03, -HALF - .03, FLOOR - .08), (HALF + .03, EDGE + .03, FLOOR - .004), bevel=.014, hide="b", tint=WHITE)
    floor(m, "saltillo", [(3.8, 3.8), (-3.8, 3.8), (-3.8, -3.8), (3.8, -3.8)], FLOOR, cut=2.)
    box(m, "stucco", (-1.5, EDGE, LOW), (.5, EDGE + .34, .16), bevel=.01, hide="bk", tint=RED)
    box(m, "stone", (-1.53, EDGE + .02, .15), (.53, EDGE + .38, .19), bevel=.012, tint=WHITE)
    ring = [(HALF, EDGE), (-HALF, EDGE), (-HALF, -HALF), (HALF, -HALF)]
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        with m.along(a, b):
            band(m, "splash", 0, 8, 0, .3, .9)
            gardens.weeds(m, 8, .35, plain=True)


# walls --------------------------------------------------------------------------------------------------------

def masonry(m, a, b, things_=(), age=.5, past=.05):
    """A wall of stucco: blue, a red foot with a white line over it, and a band where the roof is, which runs so far past the corners. Nothing is nailed to them."""
    wide = math.dist(a, b)
    holes = [cut(u, x, FLOOR + up) for x, up, u in things_]
    with m.along(a, b):
        render(m, [(0, FLOOR - .02), (wide, FLOOR - .02), (wide, ROOF), (0, ROOF)], holes, BLUE, age=age)
        doors = sorted((h[0] - .1, h[2] + .1) for h in holes if h[1] < FLOOR + .5)
        stops = [0, *(x for d in doors for x in d), wide]
        for x0, x1 in zip(stops[::2], stops[1::2]):
            a, b = x0 - .008 * (x0 == 0), x1 + .008 * (x1 == wide)                     # as far past the corner as it lies before the wall
            panel(m, "stucco", [(a, FLOOR - .02), (b, FLOOR - .02), (b, FLOOR + .86), (a, FLOOR + .86)], [], -.006, .8, tint=RED)
            panel(m, "stucco", [(a, FLOOR + .86), (b, FLOOR + .86), (b, FLOOR + .92), (a, FLOOR + .92)], [], -.008, 2., tint=WHITE)
            if x1 - x0 > .8:
                patches(m, "spall", x0, x1, FLOOR, FLOOR + .84, age * 1.1, y=-.006, low=.7, big=1.)
            band(m, "splash", x0, x1, FLOOR - .02, .4, .8, y=-.006)
        box(m, "stucco", (-past, -.05, ROOF - .05), (wide + past, .02, ROOF + .03), bevel=.01, hide="f", tint=WHITE)
        for x, up, u in things_:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)


def shell(m):
    """Three walls, a window on each, and what grows over the corner by the door."""
    iron = grille(0, "plain", tint=WHITE)
    masonry(m, (LEFT, BACK), (LEFT, FRONT), [(1.7, .95, Window(.95, 1.05, "casement", (2, 2), trim=YELLOW, case="band", extra=iron))], past=-.02)
    masonry(m, (RIGHT, FRONT), (RIGHT, BACK), past=-.02)
    masonry(m, (RIGHT, BACK), (LEFT, BACK), [(1.6, 1.05, Window(.9, .7, "casement", (2, 1), trim=YELLOW, case="band", extra=iron)), (5.7, 0, Door(.86, 2., "panel", YELLOW, trim=WHITE))])
    with m.along((LEFT, BACK), (LEFT, FRONT)):
        plants.bougainvillea(m, wall=(4.6, FLOOR - .1, 2.7, ROOF + .4), colour="magenta", thick=.28)
    petals(m)


def petals(m):
    """What the bougainvillea has dropped: most at its foot, some blown over the tiles and under the stools, the rest in the sand beside the house."""
    for n, x, y, out, along_, z in ((90, LEFT, FRONT + .1, -.6, .7, FLOOR), (60, HALF + .1, FRONT - .2, .16, .8, 0)):
        at = np.stack([x + out * np.abs(m.dice.normal(0, 1, n)), y + along_ * (np.abs(m.dice.normal(0, 1, n)) if z else m.dice.normal(0, 1, n))], -1)
        things.scatter(m, at, ("#c2317f", "#d8488f", "#a82a72", "#c98aa8"), .05, .038, z)


def front(m):
    hx, dx = LEFT - MIDDLE, LEFT - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.shelf, -2.5, -1.35, dict(rows=(kitchen.plates, kitchen.tins, kitchen.plates), stuff="varnish")), (kitchen.fryer, -1.1, .3, dict(hood="#b9683a", high=1.5)), (_saint, .55, 1.15), (kitchen.doorway, 1.55, 2.3, dict(paint=(YELLOW, RED, "turquoise")))],
              wall=YELLOW, dado=BLUE, trim=WHITE, top=("azulejo", None), legs="none", lamps=(kitchen.pendants(-1.5, 0, 1.5, tint="turquoise", r=.14),), goods=(_counter,), high=1.5)
    masonry(m, (LEFT, FRONT), (RIGHT, FRONT), [(hx, SILL, u), (dx, 0, Door(1.08, 2.04, "panel", YELLOW, trim=WHITE))], .35)
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        m.quads("azulejoband", [[(hx - w / 2, -.014, FLOOR + .55), (hx + w / 2, -.014, FLOOR + .55), (hx + w / 2, -.014, FLOOR + .86), (hx - w / 2, -.014, FLOOR + .86)]],
                np.array([(0, 0), (w, 0), (w, .31), (0, .31)]))
        for x in np.linspace(hx - w / 2 + .2, hx + w / 2 - .2, 4):
            beam(m, "stucco", (x, -.03, FLOOR + .62), (x, -.46, FLOOR + .93), .13, .13, bevel=.02, tint=WHITE)
        _menu(m, 1.83, FLOOR + 1.42)
        for x in (.17, 1.83):
            things.lantern(m, x, FLOOR + 2.3)
    canopy(m, w)


def canopy(m, w):
    """Clay tiles over the hatch, on brackets."""
    with m.at(MIDDLE, FRONT + .43):
        roofs.shed(m, w + .3, .84, 2.66, 2.93, roofs.Style("claytile", trim="#6d3f22", under="#8a5a34", open_=True), over=.1, side=.04)
        a, b = -w / 2 - .29, -w / 2 - .18                                                          # a lath under the outermost tiles, which one sees from below
        m.quads("bare", [[(a, .5, 2.673), (b, .5, 2.673), (b, -.4, 2.962), (a, -.4, 2.962)]], tint="#8a5a34")
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        for x in np.linspace(-w / 2 - .02, w / 2 + .02, 4):
            at = LEFT - MIDDLE + x
            beam(m, "varnish", (at, -.02, 2.3), (at, -.02, 2.86), .1, .09, up=(0, -1, 0), bevel=.01, tint="#8a5a34")
            beam(m, "varnish", (at, 0, 2.71), (at, -.8, 2.62), .09, .1, bevel=.01, tint="#8a5a34")
            beam(m, "varnish", (at, -.03, 2.36), (at, -.6, 2.62), .07, .08, bevel=.008, end="none", tint="#8a5a34")


def _menu(m, x, z):
    """What there is, baked into a panel of tiles."""
    w, h = .54, 1.0
    with m.at(x, -.004, z):
        box(m, "tiles", (-w / 2, -.014, -h / 2), (w / 2, 0, h / 2), bevel=.003, hide="f", tint="white")
        edge = np.array([(-w / 2 + .012, -h / 2 + .012), (w / 2 - .012, -h / 2 + .012), (w / 2 - .012, h / 2 - .012), (-w / 2 + .012, h / 2 - .012)])
        flat(m, "gloss", [(BLUE, [[edge, edge[::-1] * (.9, .95)]])], -.0155)
        flat(m, "gloss", [(RED, moved(lay("Hoy hay", "script", fit=(.36, .13), fine=.03), 0, .38))], -.0155)
        things.written(m, MENU, .42, .29, .05, .115, "small", BLUE, RED, y=-.0155, stuff="gloss")


def _saint(m, x0, x1):
    """A shelf with a candle, a picture and paper flowers: nobody fries a thing before it is lit."""
    at = (x0 + x1) / 2
    box(m, "varnish", (x0 + .08, -.2, .55), (x1 - .08, -.005, .58), bevel=.004, hide="f")
    box(m, "gloss", (at - .16, -.05, .6), (at + .16, -.01, 1.02), bevel=.01, hide="f", tint="gold")
    m.quads("smooth", [[(at - .12, -.052, .64), (at + .12, -.052, .64), (at + .12, -.052, .98), (at - .12, -.052, .98)]], tint="#7fb4c9")
    lathe(m, "smooth", [(.07, .68), (.085, .78), (.03, .86), (.035, .9), (.022, .945), (0, .95)], at, -.05, 0, 7, limit=90, tint=RED)
    for x, paint in ((at - .17, RED), (at + .17, "white")):
        lathe(m, "smooth", [(.028, .58), (.028, .7), (0, .7)], x, -.11, 0, 7, limit=60, tint=paint), lathe(m, "lamp", [(0, .7), (.01, .715), (0, .745)], x, -.11, 0, 5, limit=100, tint="#ffb648")


def _counter(m):
    things.spread(m, [(-2., _pot), (-1.5, things.boat, dict(turn=10, tint=YELLOW)), (-1., things.sauces, dict(inks=("red", "#5f7a2a", "#e0a92c"))), (-.4, things.limes, dict(bowl="turquoise")), (.2, things.beer), (.34, things.beer, dict(tint="#23402a")),
                      (.95, things.bell), (1.45, things.napkins), (2., _pot)])


def _pot(m, x, y):
    with m.at(x, y, .002, size=.62):
        gardens.potted(m, "geranium", "glazed", tint="turquoise", plain=True)


# the gable ----------------------------------------------------------------------------------------------------

EDGE_OF_IT = ((2.62, 3.5), (2.6, 3.64), (2.48, 3.76), (2.28, 3.8), (2.05, 3.9), (1.9, 4.08), (1.68, 4.24), (1.3, 4.32), (.78, 4.34), (.66, 4.4), (.6, 4.74), (.46, 4.96), (.24, 5.08), (0, 5.12))


def gable(m):
    """The wall over the hatch goes up in curves to an arch with a bell in it."""
    mid, thick = LEFT - MIDDLE, .2
    half = np.array(EDGE_OF_IT)
    line = np.concatenate([half * (1, 1), half[-2::-1] * (-1, 1)]) + (mid, 0)
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        a = np.radians(np.linspace(0, 180, 9))
        arch = np.concatenate([[(mid - .27, 4.36), (mid + .27, 4.36)], np.stack([mid + .27 * np.cos(a), 4.64 + .27 * np.sin(a)], -1)])
        plate(m, "stucco", np.concatenate([[(mid - 2.62, ROOF), (mid + 2.62, ROOF)], line]), thick, [arch], tint=BLUE)
        tube(m, "stone", np.stack([line[:, 0], np.full(len(line), thick / 2), line[:, 1]], -1), .085, 6, tint=WHITE)
        rim = np.concatenate([arch[1:], arch[1:2]])
        tube(m, "stone", np.stack([rim[:, 0], np.full(len(rim), .01), rim[:, 1]], -1), .03, 5, end="none", tint=WHITE)
        words = lay("Tia Lola", "script", fit=(3.2, .78), fine=.018)
        flat(m, "paint", [(RED, moved(words, mid + .04, 3.69))], -.004)
        raised(m, "gloss", moved(words, mid, 3.73), .035, -.004, WHITE, edge=YELLOW, loose=.6)
        with m.at(mid, thick / 2, 4.84):
            beam(m, "varnish", (-.26, 0, 0), (.26, 0, 0), .07, .07, bevel=.01, tint="#8a5a34")
            lathe(m, "brass", [(.17, -.37), (.165, -.33), (.115, -.22), (.1, -.1), (.06, -.05), (0, -.04)], seg=14, limit=40, tint="gold")
            lathe(m, "iron", [(0, -.42), (.035, -.39), (0, -.35)], seg=7, limit=80, tint="charcoal")
            lathe(m, "iron", [(0, -.34), (.17, -.37)], seg=14, limit=80, tint="black")          # as wide as its mouth, or one sees the back of the brass
            tube(m, "rope", [(0, .0, -.4), (.02, .12, -.6), (.02, .2, -1.3)], .012, 4)
        for s, far in ((-1, 0), (1, LEFT - RIGHT)):                                    # the plain wall either side of it
            x0, x1 = sorted((mid + s * 2.55, far))
            box(m, "stucco", (x0, .003, ROOF), (x1, .18, TOP), bevel=0, hide="bf", tint=BLUE)
            m.quads("stucco", [[(x1, .18, ROOF), (x0, .18, ROOF), (x0, .18, TOP), (x1, .18, TOP)]], tint=BLUE)
            box(m, "stone", (x0 - .03 * (s < 0), -.03, TOP), (x1 + .03 * (s > 0), .21, TOP + .06), bevel=.015, tint=WHITE)


# up and on the roof -------------------------------------------------------------------------------------------

def stair(m, steps=13):
    """Twelve steps and the roof. Every riser has other tiles."""
    y0, y1, x0, x1 = FRONT - .2, BACK + .75, -3.98, RIGHT
    run, rise = (y0 - y1) / (steps - 1), (ROOF - FLOOR) / steps
    for k in range(steps - 1):
        y, z, end = y0 - k * run, FLOOR + (k + 1) * rise, x0 - (.0015 if k > 3 else .006)          # as far as the wall beside them
        m.quads("azulejo", [[(x1, y, z - rise), (end, y, z - rise), (end, y, z - .035), (x1, y, z - .035)]], np.array([(0, 0), (.7, 0), (.7, .17), (0, .17)]) + (.13 * (k * 5 % 7), .17 * k))
        box(m, "stone", (x0 - .02, y - run - .002, z - .035), (x1, y + .03, z), bevel=.008, hide="r", tint=WHITE)
    box(m, "stone", (x0 - .02, BACK, ROOF - .05), (x1 + .2, y1 + .02, ROOF + .004), bevel=.01, tint=WHITE)                       # the landing
    m.quads("azulejo", [[(x1, y1, ROOF - rise), (x0, y1, ROOF - rise), (x0, y1, ROOF - .05), (x1, y1, ROOF - .05)]], np.array([(0, 0), (.7, 0), (.7, .16), (0, .16)]))
    m.quads("stucco", [[(x0, BACK, FLOOR), (x1, BACK, FLOOR), (x1, BACK, ROOF - .05), (x0, BACK, ROOF - .05)]], tint=BLUE)
    with m.along((x0, y0), (x0, BACK), FLOOR):
        far, high = y0 - y1, ROOF - FLOOR - .05
        panel(m, "stucco", [(.025 * run / rise, 0), (far, 0), (far, far * rise / run - .025)], cut=.8, tint=BLUE)          # up behind the corners under the steps
        panel(m, "stucco", [(far, 0), (y0 - BACK, 0), (y0 - BACK, high), (far, high)], cut=.8, tint=BLUE)
        for k in range(steps - 1):
            at = np.array([(run * k, max(0, k * rise - .035)), (run * (k + 1), (k + 1) * rise - .035), (run * k, (k + 1) * rise - .035)])
            m.put("stucco", np.insert(at, 1, -.0015 if k > 3 else -.006, 1), [(0, 1, 2)], np.repeat([[0, -1., 0]], 3, 0), at, tint=BLUE if k > 3 else RED)
        foot = (.86 + .035) * run / rise                                       # where the red foot of the house comes out on the steps
        panel(m, "stucco", [(.06, 0), (y0 - BACK, 0), (y0 - BACK, .86), (foot, .86)], (), -.006, .8, tint=RED)
        panel(m, "stucco", [(foot, .86), (y0 - BACK, .86), (y0 - BACK, .92), (foot + .09, .92)], (), -.008, 2., tint=WHITE)
        band(m, "splash", .2, y0 - BACK, 0, .5, .8, y=-.008)
        cats_door(m, 3.5)
    with m.along((x0, BACK), (x1, BACK), FLOOR):
        for a, b, out, tint in ((0, .86, .006, RED), (.86, .92, .008, WHITE)):
            panel(m, "stucco", [(0, a), (x1 - x0, a), (x1 - x0, b), (0, b)], (), -out, 2., tint=tint)
    top = lambda y: FLOOR + (y0 - y) / run * rise + .95
    for y in np.linspace(y0 - .1, y1 + .1, 4):
        rod(m, "iron", (x0 + .05, y, top(y) - .95), (x0 + .05, y, top(y)), .014, 5, tint="black")
    tube(m, "iron", [(x0 + .05, y0 + .05, top(y0) - .12), (x0 + .05, y0 - .1, top(y0 - .1)), (x0 + .05, y1 + .1, top(y1 + .1)), (x0 + .05, BACK + .07, ROOF + .95), (x0 + .09, BACK + .05, ROOF + .95), (x1 + .12, BACK + .05, ROOF + .95), (x1 + .12, BACK + .05, TOP - .08)], .018, 6, tint="black")
    rod(m, "iron", (x0 + .05, BACK + .06, ROOF), (x0 + .05, BACK + .06, ROOF + .95), .014, 5, tint="black")
    for k, kind in ((1, "geranium"), (4, "snake"), (7, "geranium"), (10, "geranium")):
        with m.at(x1 - .16, y0 - (k + .5) * run, FLOOR + (k + 1) * rise):
            gardens.potted(m, kind, "clay", wide=.24, plain=True)


def cats_door(m, x, w=.74, h=1.5):
    """An arched cupboard under the stair, for the brooms and for the cat, who has her own way in."""
    a = np.radians(np.linspace(0, 180, 9))
    arch = lambda r, top: np.stack([x + r * np.cos(a), top + r * np.sin(a)], -1)
    r = w / 2
    inner = np.concatenate([[(x - r, 0), (x + r, 0)], arch(r, h - r)])
    plate(m, "stone", np.concatenate([[(x - r - .09, 0), (x + r + .09, 0)], arch(r + .09, h - r)]), .05, [inner], y=-.05, tint=WHITE)
    boards(m, arch(r, h - r)[::-1], .01, [(x - .1, .05, x + .1, .3)], lambda at: YELLOW, wide=.15, age=.9, y=-.012)
    m.quads("dark", [[(x - .1, -.013, .05), (x + .1, -.013, .05), (x + .1, -.013, .3), (x - .1, -.013, .3)]], tint=(.03, .03, .03))
    for z in (.5, 1.1):
        beam(m, "paint", (x - r + .03, -.046, z), (x + r - .03, -.046, z), .1, .022, up=(0, -1, 0), bevel=.003, tint="#d99a24")
    lathe(m, "iron", [(.02, 0), (.02, .03), (0, .035)], x + r - .1, -.06, .78, 6, tint="black")
    flat(m, "wallpaint", [(RED, moved(lay("LA GATA", "hand", .075, fine=.035), x, .375))], -.0385)


def evening(m):
    """Where the family sits once the last guest has gone: a white bench along the foot of the gable, what the bell means, and lamps across the washing."""
    mid = MIDDLE - RIGHT
    with m.along((RIGHT, FRONT - .2), (LEFT, FRONT - .2), ROOF):
        for a, b, text in ((-1.72, -.24, "CUANDO|SUENA"), (.3, 1.5, "SE|COME")):
            flat(m, "wallpaint", [(WHITE, moved(lay(text, "western", fit=(b - a, .5), lead=1.25, fine=.03), mid + (a + b) / 2, .98))], -.004, fade=.97)
        box(m, "stucco", (mid - 1.75, -.46, 0), (mid + 1.2, -.002, .38), bevel=.02, hide="bf", tint=WHITE)
        box(m, "stone", (mid - 1.79, -.5, .38), (mid + 1.24, -.002, .43), bevel=.014, hide="f", tint=WHITE)
        for x, paint in ((-1.35, RED), (-.78, YELLOW), (.05, "turquoise"), (.8, RED)):
            cloth.cushion(m, mid + x, -.27 + m.rnd(-.03, .03), .43, .5, .42, .11, tint=paint)
    with m.at(1.62, -.62, ROOF, turn=14):                                     # the table with the last coffee, and the radio
        rooms.table(m, 0, 0, .58, .58, .52, "paint", YELLOW)
        things.cup(m, .12, .1, WHITE, None, .07), things.cup(m, -.14, -.08, "turquoise", None, .07), props.prop(m, "radio", -.06, .14, .52, turn=160, light=True)
    hook = (MIDDLE, FRONT - .22, 4.28)
    things.party_lights(m, [(-2.95, -2.3, ROOF + 1.86), hook, (1.75, -2.3, ROOF + 1.86)], .3, ("#ffd59a", "#ff8a5c", "#ffd59a", "#7fd0c4"), .5)


def rooftop(m):
    floor(m, "tar", [(LEFT, FRONT), (RIGHT, FRONT), (RIGHT, BACK), (LEFT, BACK)], ROOF, cut=1.6, tint="#c9634a")
    low = TOP - .12
    for (x0, y0), (x1, y1) in (((LEFT - .18, BACK), (LEFT, FRONT - .18)), ((RIGHT, BACK), (LEFT - .18, BACK + .18)), ((RIGHT, BACK + .95), (RIGHT + .18, FRONT - .18))):
        box(m, "stucco", (x0, y0, ROOF), (x1, y1, low), bevel=0, hide="bt", tint=BLUE)
        box(m, "stone", (x0 - .03, y0 - .03, low), (x1 + .03, y1 + .03, low + .05), bevel=.014, tint=WHITE)
    cloth.washing(m, (-2.9, -2.3, ROOF + 1.72), (1.7, -2.3, ROOF + 1.72), .12, ("dress", "towel", "shirt", "sheet", "shorts", "case"), .95, posts=False)
    for x in (-2.95, 1.75):
        beam(m, "paint", (x, -2.3, ROOF), (x, -2.3, ROOF + 1.85), .08, .08, bevel=.008, tint="turquoise"), beam(m, "paint", (x, -2.62, ROOF + 1.72), (x, -1.98, ROOF + 1.72), .06, .07, bevel=.006, tint="turquoise")
    furniture.umbrella(m, 2.6, -.35, ROOF, .95, 2.0, tints=(RED, WHITE), plain=True)
    things.plastic_chair(m, 2.2, -1.15, ROOF, 25, "turquoise")
    for x, y, kind in ((3.45, -2.2, "croton"), (3.4, -2.9, "snake"), (.9, -3.05, "geranium")):
        with m.at(x, y, ROOF):
            gardens.potted(m, kind, "clay", plain=True)
    props.prop(m, "cat", 3.74, .2, low + .05, turn=75, light=True)
    evening(m)


# below --------------------------------------------------------------------------------------------------------

def on_the_patio(m):
    for k, x in enumerate((-2.56, -1.28, 0, 1.28)):                            # stools cast in a bucket, tiled on top
        with m.at(x, 2.3, FLOOR):
            lathe(m, "stucco", [(.2, 0), (.2, .05), (.12, .12), (.12, .56), (.2, .63)], seg=12, limit=40, tint=(YELLOW, WHITE)[k % 2])
            lathe(m, "gloss", [(.2, .63), (.215, .64), (.215, .69), (.2, .7), (0, .7)], seg=12, limit=40, tint=(RED, "turquoise")[k % 2])
    with m.along((-.86, 3.66), (-3.96, 3.66)):
        screens.breezewall(m, 3.1, .78, "petals", .3, YELLOW, WHITE, 1.55, .1, pier_tint=WHITE, brick="stucco")
    with m.at(-2.75, 2.95, FLOOR, turn=6):
        rooms.table(m, 0, 0, .85, .85, .74, "paint", "turquoise")
        cloth.tablecloth(m, .87, .87, .745, .2, "gingham")
        for x, y, turn, paint in ((-.72, .05, 84, RED), (.74, -.08, -100, YELLOW), (.1, -.78, 176, "green")):
            rooms.chair(m, x, y, turn, "paint", paint)
        with m.at(z=.75):
            things.boat(m, .15, .1, 30, YELLOW), things.beer(m, -.1, -.15), things.cup(m, -.2, .15, "turquoise"), things.sauces(m, .18, -.18)
    for x, y, kind in ((3.45, 3.45, "croton"), (3.0, 3.6, "geranium"), (1.93, 1.5, "snake")):
        with m.at(x, y, FLOOR):
            gardens.potted(m, kind, "glazed" if kind == "croton" else "clay", tint="turquoise" if kind == "croton" else None, plain=True)


def behind(m):
    """The yard she keeps for herself: a stone sink under the window, gas, a mop, and the bins in a row."""
    with m.along((RIGHT, BACK), (LEFT, BACK)):
        box(m, "stucco", (.95, -.5, FLOOR), (2.3, -.008, FLOOR + .72), bevel=.012, hide="bf", tint=WHITE)
        for a, b in (((.9, -.55, FLOOR + .72), (2.35, -.47, FLOOR + .86)), ((.9, -.09, FLOOR + .72), (2.35, -.008, FLOOR + .86)), ((.9, -.47, FLOOR + .72), (1.0, -.09, FLOOR + .86)), ((1.6, -.47, FLOOR + .72), (2.35, -.09, FLOOR + .86))):
            box(m, "concrete", a, b, bevel=.006, hide="b", tint="white")
        m.quads("water", [[(1.0, -.47, FLOOR + .8), (1.6, -.47, FLOOR + .8), (1.6, -.09, FLOOR + .8), (1.0, -.09, FLOOR + .8)]])
        m.quads("azulejo", [[(.9, -.0095, FLOOR + .86), (2.35, -.0095, FLOOR + .86), (2.35, -.0095, FLOOR + 1.02), (.9, -.0095, FLOOR + 1.02)]], np.array([(0, 0), (1.45, 0), (1.45, .16), (0, .16)]))
        tube(m, "brass", [(1.3, 0, FLOOR + 1.1), (1.3, -.14, FLOOR + 1.12), (1.3, -.2, FLOOR + 1.05)], .014, 6, tint="gold")
        fittings.gas_bottles(m, 4.15, -.01, FLOOR, 2, tint="sky")
        rod(m, "varnish", (3.1, -.3, FLOOR), (3.05, -.03, FLOOR + 1.45), .012, 6, tint="tan"), lathe(m, "rope", [(.09, 0), (.1, .04), (.03, .16), (0, .17)], 3.1, -.3, FLOOR, 8, limit=90, tint="white")
        fittings.bulkhead(m, 6.45, 0, 2.5, cage=False)
    props.prop(m, "bucket", -.45, -3.75, FLOOR, turn=10, light=True)
    for x, tint in ((3.35, None), (3.75, None)):
        props.prop(m, "bin", x - .2, -3.75, FLOOR, turn=m.rnd(-8, 8), size=.9, light=True)
    with m.at(-3.0, -3.74, FLOOR):
        gardens.potted(m, "elephant", "bucket", plain=True)
