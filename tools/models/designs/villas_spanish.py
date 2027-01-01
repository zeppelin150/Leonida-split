"""The third villa of Islas del Sol: the house of a family that has painted tiles for four generations, with a tower, arches, an iron balcony and a stair full of tiles."""
import math

import numpy as np

from parts import fountains, furniture, gardens, roofs, tops
from parts.doors import Arch
from parts.mouldings import blocks
from parts.wear import stain
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, sweep

from .villas_gardens import climbing, planted, round_steps, trees
from .villas_ground import fig, pool_in, pool_lamps, retaining, rose
from .villas_masonry import OCHRE, arcade, barred, climbing_tiles, garden_wall, gatepost, iron, jar, lemon, pergola, quatrefoil, solid_stair, tiled
from .villas_shell import EDGE, FLOOR, HALF, LOT, SEA, UPPER, Glazed, arched, block, downpipe, front_door, gather, hipped, lantern, ledge, mottled, sides, style, wall, words
from .villas_things import bins, chair, chimney, cooler, drum, gas, meters, sunbed, table
from .villas_timber import laths

LIME, WOOD, BLUE, CLAY = "#f7f1e4", "#8a5f3f", "#2456a6", "#c9764c"
RIM, EAVES, WING = .28, 6.9, 6.3
DRY = ("button 2 twiggy 1 oleander 1", "agave yucca agave", "geranium straw tuft")          # what needs no water


@model("sol_villa_{:02d}", (3,), dirt=.6)
def tilemaker(m, n):
    """Every tile on it was fired down the road: the good ones on the risers of the stair, the seconds on the tower, and the ones with a fault stacked at the side."""
    retaining(m, "rubble", "#f0e0c6", coping="#e2c69a", age=.5, piers=7.4, pier="#efe0c4", weeps=3.2, rust=True)
    fig(m, LOT[2], LOT[3], [(12.5, -3, 4.6, 2.9, .75)]), fig(m, LOT[0], LOT[1], [(1., -3, 3., 2.6, .7)])
    roof = style("paletile", "#e2a684", LIME, "#8d6a4c", age=.45)
    _house(m), _tower(m, roof), _roofs(m, roof), _arcade(m, roof), _entrance(m), _wing(m, roof), _stair(m), _terrace(m), _front_garden(m), _works(m)
    mottled(m, "claytile", .34, 1.5, (1., .96, .9))
    gather(m, "azulejo", bare=("rubble", "#c9c2b6", 2.6), cement=("stone", None), azulejoband=("azulejo", None), pooltiles=("azulejo", None), varnish=("gloss", "#6e4b33"))


def _door(m, u):
    """Two leaves of old wood under a fan of glass."""
    front_door("#7a5236", "#7a5236", 5)(m, u)


# the house ---------------------------------------------------------------------------------------------------------------

def _house(m):
    """Two floors, thick walls with lime on them, few windows below and those behind bars."""
    low, high = arched(1.15, 2.35, LIME, OCHRE, .11, leaves=2, panes=(1, 4), wood=WOOD), Glazed(1., 1.35, panes=(1, 3), trim=OCHRE, sash=WOOD, shut=BLUE, wide=.1)
    shut, glass = Glazed(1., 1.5, panes=(1, 3), trim=OCHRE, sash=WOOD, shut=BLUE, wide=.1), Glazed(1.3, 2.3, panes=(1, 3), kick=.5, trim=OCHRE, sash=WOOD, wide=.1)
    wall(m, (8.2, 8.), (-5., 8.), [(8.2, FLOOR, Arch(1.75, 2.95, None, "stucco", LIME, .3, (.16, .04, "stucco", OCHRE), 12, _door)), (2., FLOOR, low), (4.95, FLOOR, low), (11.5, FLOOR, low)]
         + [(x, 5.05, high) for x in (2., 4.95, 11.5)] + [(8.2, UPPER, glass)], z1=EAVES, tint=LIME, age=.35)
    wall(m, (-8.2, 5.4), (-8.2, .2), [(1.3, 1., Glazed(.9, 1.4, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1, extra=barred())), (3.9, FLOOR, Glazed(.95, 2.1, leaves=1, panes=(1, 2), kick=1.2, trim=OCHRE, sash=BLUE, wide=.1)),
                                         (1.3, 4.5, shut), (3.9, 4.5, shut)], z1=EAVES, tint=LIME, age=.5, cut=.6)
    back = [(7.3, FLOOR, low), (10.1, FLOOR, low), (7.35, UPPER, glass), (10.1, UPPER, glass), (1.6, 4.7, shut), (4.1, 5.05, Glazed(.6, .9, leaves=1, panes=(2, 2), trim=OCHRE, sash=WOOD, wide=.09))]
    wall(m, (-8.2, .2), (3.2, .2), back, z1=EAVES, tint=LIME, age=.45)
    wall(m, (8.2, .2), (8.2, 8.), [(1.5, 4.5, shut), (4., 4.5, shut), (6.3, 4.5, shut), (4., 1., Glazed(1.1, 1.5, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1, extra=barred()))], z1=EAVES, tint=LIME, age=.4)
    for a, b in (((-8.2, 5.4), (-8.2, .2)), ((8.2, .2), (8.2, 8.)), ((-8.2, .2), (3.2, .2))):
        with m.along(a, b):
            plinth(m, math.dist(a, b), [x for x in ((3.9,) if a == (-8.2, 5.4) else (7.3, 10.1) if b == (3.2, .2) else ())])
    with m.along((8.2, .2), (8.2, 8.)):
        downpipe(m, 7.6, FLOOR, EAVES - .05, 0, "#b9794f", reach=.3)
    with m.along((-8.2, .2), (3.2, .2)):
        downpipe(m, .25, FLOOR, EAVES - .05, 0, "#b9794f", reach=.3)


def plinth(m, long, doors=(), high=.55, half=.72):
    """The ochre foot of a wall, in its frame, with gaps where doors are: lime soon shows what the rain throws up."""
    edges = [0, *(x + s * half for x in doors for s in (-1, 1)), long]
    blocks(m, "stucco", [(a, -.02, FLOOR) for a in edges[::2]], [(b, 0, FLOOR + high) for b in edges[1::2]], "klrt", OCHRE)


def _tower(m, roof):
    """A square tower with a room at the top that is open on all sides, for the evening wind."""
    x0, y0, x1, y1, up, top = -8.9, 5.4, -5., 9.3, 7.3, 9.25
    ring = block(x0, y0, x1, y1)
    low = arched(1.5, 2.2, LIME, OCHRE, .12, leaves=2, panes=(1, 3), wood=WOOD)
    tall = arched(1.15, 2.35, LIME, OCHRE, .11, leaves=2, panes=(1, 4), wood=WOOD)
    small = Glazed(.7, 1.2, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1, extra=barred())
    inner = sides(block(x0 + .012, y0 + .012, x1 - .012, y1 - .012))
    for k, (a, b) in enumerate(sides(ring)):
        things = {0: [(1.95, 1., low), (1.95, UPPER, tall)], 1: [(1.95, 1.3, small), (1.95, 4.4, small)]}.get(k, [])
        wall(m, a, b, things, z1=up, tint=LIME, age=.4)
        with m.along(a, b):
            tiled(m, 0, 6.66, 3.9, 7.1, edge=BLUE), tiled(m, 0, top - .36, 3.9, top - .1, edge=BLUE)
            plinth(m, 3.9)
            if k == 0:
                barred_arch(m, 1.95, 1., 1.5, 2.2)
        a, b = inner[k] if k % 2 else (a, b)                       # two sides set in by a finger, or the piers at the corners would lie in one another
        arcade(m, a, b, [(.5, 1.75), (2.15, 3.4)], top - up, .98, .36, LIME, OCHRE, up, 0, band=.1, steps=10, low=.002 + .004 * (k % 2))
        with m.along(a, b, up):
            blocks(m, "stucco", [(.5, .02, 0)], [(3.4, .3, .62)], "kft", LIME)
    ledge(m, ring, up - .16, .2, .1, OCHRE, "stucco")
    floor(m, "saltillo", list(ring)[::1], up + .02, cut=2.), floor(m, "stucco", ring, top - .04, cut=2., flip=True, tint="#d9c7a6")
    hipped(m, roof, x0, y0, x1, y1, top, 1.25, .42)
    mid = ((x0 + x1) / 2, (y0 + y1) / 2)
    lathe(m, "stone", [(.16, 0), (.1, .1), (.06, .16), (.14, .28), (.13, .38), (0, .46)], *mid, top + 1.22, 9, limit=50, tint=CLAY), lantern(m, *mid, 8.2, 1.2, hung=.6)
    with m.along((x1, y1), (x0, y1)):
        box(m, "stone", (1.1, -.6, UPPER - .12), (2.8, 0, UPPER), bevel=.02, hide="f", tint="#e6d3ae")
    for a, b in (((-6.1, 9.3), (-6.1, 9.86)), ((-6.1, 9.86), (-7.8, 9.86)), ((-7.8, 9.86), (-7.8, 9.3))):
        iron(m, a, b, UPPER, .95)


def barred_arch(m, x, z, w, h):
    """Bars before an arched window: as many as fit, each up to the curve, their feet in the sill."""
    r = w / 2 + .03
    box(m, "stucco", (x - r - .17, -.15, z - .1), (x + r + .17, .02, z + .006), bevel=.012, hide="f", tint=OCHRE)
    bars = [(x + u, z - .05, x + u, z + h - r + math.sqrt(max(0, r * r - u * u)) + .05) for u in np.linspace(-r, r, 12)]
    laths(m, bars, -.11, .016, .016, "black", "steel", back=False)
    laths(m, [(x - r - .04, z + v, x + r + .04, z + v) for v in (.05, .75, h - r)], -.116, .012, .035, "black", "steel", tips=True)


def _roofs(m, roof):
    """Clay tiles over the house, a little sunk here and there, with a chimney that has its own small roof."""
    hipped(m, roof, -8.2, .2, 8.2, 8., EAVES, 1.85, .42)
    chimney(m, 3.9, 5.6, 7.4, 9.5, .95, .62, LIME, "stucco", OCHRE, pots=0)
    for s in (-1, 1):
        for x in np.linspace(-.36, .36, 4):
            box(m, "stone", (3.9 + x - .05, 5.6 - .3 * s - .03, 9.5), (3.9 + x + .05, 5.6 - .3 * s + .03, 9.74), bevel=0, hide="b", tint=CLAY)
    box(m, "stone", (3.34, 5.2, 9.74), (4.46, 6., 9.82), bevel=.01, tint=CLAY)
    for x in (3.36, 4.44):                                       # two slabs leaning together keep the rain out of it
        beam(m, "stone", (x, 5.6, 9.84), (3.9, 5.6, 10.14), .62, .05, bevel=0, tint="#b9684a")
    for x, front in ((5.6, True), (1.4, True), (-1.5, True), (-4.2, False), (-.9, False), (1.9, False)):
        with m.at(x, 4.1 + (2.35 if front else -2.35), EAVES + .05 + 1.85 * (1 - 2.35 / 3.9), turn=0 if front else 180):
            _hood(m, -math.degrees(math.atan(1.85 / 3.9)))


def _hood(m, tip, r=.17, long=.3):
    """A clay hood that lets the loft breathe, its mouth down the slope. 40 triangles."""
    t = np.linspace(0, math.pi, 6)
    line = np.array([(-r, 0), *np.column_stack([-r * np.cos(t), .1 + r * np.sin(t)]), (r, 0)])
    with m.at(tip=tip):
        m.grid("claytile", np.array([[(x * s, y, z * up) for x, z in line] for y, s, up in ((-long, .7, .15), (long, 1, 1))]), tint="#f0b08c")
        m.grid("claytile", np.array([[(x * s, y, z * s) for x, z in line] for y, s in ((long, 1.), (long, .9), (long - .06, .9))]), tint="#c98a68")      # its lip and the inner side
        m.put("stucco", [(x, long - .05, z) for x, z in line], [(0, k, k + 1) for k in range(1, len(line) - 1)], tint="#2a1f18")


# the front ---------------------------------------------------------------------------------------------------------------

def _arcade(m, roof):
    """An arcade along the front under a low tiled roof; in its middle the entrance stands forward and carries the balcony."""
    look = dict(high=3.18, spring=1.72, tint=LIME)
    arcade(m, (8.2, 10.4), (1.9, 10.4), [(.45, 2.9), (3.35, 5.8)], **look)
    arcade(m, (-1.9, 10.4), (-5., 10.4), [(.38, 2.72)], **look)
    arcade(m, (8.188, 8.), (8.188, 10.388), [(.4, 1.95)], low=.006, **look)
    arcade(m, (1.9, 10.95), (-1.9, 10.95), [(.65, 3.15)], 3.38, 1.78, .45, LIME)
    for a, b in (((1.888, 8.), (1.888, 10.938)), ((-1.888, 10.938), (-1.888, 8.))):
        arcade(m, a, b, [(.5, 2.1)], 3.38, 1.78, .3, LIME, band=0, low=.006)
    low, high = 3.38, 4.33
    tops.slope(m, roof, [(8.62, 10.85, low), (1.9, 10.85, low), (1.9, 7.98, high), (8.62, 7.98, high)], .6, (0., .6))
    tops.slope(m, roof, [(-1.9, 10.85, low), (-5., 10.85, low), (-5., 7.98, high), (-1.9, 7.98, high)], .6)
    for a, b, c in (((1.9, 8., 3.6), (1.9, 8., 4.32), (1.9, 10.2, 3.6)), ((-1.9, 8., 3.6), (-1.9, 10.2, 3.6), (-1.9, 8., 4.32))):
        m.put("stucco", [a, b, c], [[0, 1, 2]], tint=LIME)
    m.quads("stucco", [[(8.19, 8., 3.4), (8.19, 10.45, 3.4), (8.19, 10.45, 3.47), (8.19, 8., 4.28)]], tint=LIME)
    tops.verge(m, (8.6, 10.83, low), (8.6, 8., high), "#e2a684"), tops.verge(m, (-4.98, 9.3, 3.9), (-4.98, 10.83, low), "#e2a684")
    beam(m, "stucco", (8.53, 10.8, low - .035), (8.53, 8., high - .035), .12, .07, bevel=0, cut=9., tint=LIME)
    box(m, "stucco", (8.19, 7.93, high - .12), (8.6, 7.99, high + .1), bevel=0, tint=LIME)
    for x in (1.9, -1.9):                                        # the tiles end in a bead of mortar beside the balcony
        beam(m, "stucco", (x, 10.8, low + .03), (x, 7.98, high + .03), .07, .11, bevel=0, cut=9., tint="#d9cbb0")
    beam(m, "stucco", (-4.97, 10.8, low + .02), (-4.97, 9.27, 3.92), .1, .12, bevel=0, cut=9., tint="#d9cbb0")          # and where they meet the tower
    wall(m, (-4.99, 10.39), (-4.99, 9.3), top=[(1.09, 3.9), (0, 3.52)], tint=LIME), wall(m, (-4.75, 9.3), (-4.75, 10.39), z1=3.3, tint=LIME)
    for x0, x1 in ((1.9, 8.2), (-5., -1.9)):
        floor(m, "stucco", [(x0, 8.), (x1, 8.), (x1, 10.4), (x0, 10.4)], 3.3, cut=3., flip=True, tint="#e9dcc0")
        for x in np.arange(x0 + .3, x1, .72):
            blocks(m, "varnish", [(x - .055, 8., 3.15)], [(x + .055, 9.98, 3.3)], "flrb", None)
    floor(m, "stucco", [(-1.9, 8.), (1.9, 8.), (1.9, 10.95), (-1.9, 10.95)], 3.42, cut=3., flip=True, tint="#e9dcc0"), floor(m, "saltillo", [(-1.9, 8.), (1.9, 8.), (1.9, 10.95), (-1.9, 10.95)], UPPER, cut=2.)
    line = [(1.9, 8.), (1.9, 10.95), (-1.9, 10.95), (-1.9, 8.)]
    sweep(m, "stucco", [(0, 0), (.1, .05), (.1, .15), (-.2, .15)], [(*p, UPPER - .14) for p in line], ring_closed=False, caps="", cut=3., limit=40, tint=OCHRE)
    for a, b in zip(line, line[1:]):
        iron(m, *(tuple(np.multiply(p, (.97, 1)) - (0, .06 * (p[1] > 10))) for p in (a, b)), UPPER, .98)


def _entrance(m):
    """Steps like half a dish with painted risers, the name of the house in tiles beside the arch, lanterns and the jars that nobody in the town could lift."""
    round_steps(m, nose_tint="#e8c79c", riser="azulejo")
    with m.along((8.2, 8.), (-5., 8.)):
        for x0, x1 in ((.05, 1.3), (2.72, 4.22), (5.7, 7.1), (9.25, 10.75), (12.25, 13.15)):
            tiled(m, x0, FLOOR, x1, FLOOR + 1.1, -.006, edge=BLUE)
        for x in (6.72, 9.68):
            lantern(m, x, -.02, 2.15, 1.25)
    with m.along((1.9, 10.95), (-1.9, 10.95)):
        box(m, "azulejo", (1.05, -.03, 3.02 + .24), (2.75, .01, 3.02 + .52), bevel=0, hide="f")
        box(m, "stucco", (1.02, -.045, 3.25), (2.78, 0, 3.55), bevel=.01, hide="f", tint=BLUE), words(m, "CASA COBALTO", 1.9, 3.4, .15, "roman", "#f7e7b8", -.052)
    lantern(m, 0, 9.6, 2.35, 1.35, hung=.75), lantern(m, 5.05, 9.3, 2.35, 1.1, hung=.7)
    for x, p in ((2.5, "geranium"), (-2.5, "geranium")):
        jar(m, x, 11.3, p, .36, .95, CLAY, 1.1, full=True)


def _front_garden(m):
    """Dry beds with what needs no water, a date palm at the corner as high as the house, lemon trees in pots under the arches."""
    for x0, y0, x1, y1 in ((-8.9, 8., HALF - RIM, EDGE - RIM), (RIM - HALF, .2, -8.2, EDGE - RIM), (8.2, .2, HALF - RIM, 8.)):
        floor(m, "saltillo", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FLOOR - (.004 if x0 == RIM - HALF else 0), cut=2., tint="#f3d3b4")
    look = dict(kerb="#e6c795", stuff="stucco", rise=.22, edge=.14)
    planted(m, RIM - HALF, 10.05, -3.2, EDGE - RIM, DRY, .85, standing=.5, **look), planted(m, 3.3, 10.95, HALF - RIM, EDGE - RIM, DRY, .7, "k", standing=.6, **look)
    trees(m, ("date", 8.8, 11.1, 5.6, 0))
    for x in (7.5, 3.4, -4.4):
        lemon(m, x, 9.75 if x > 0 else 9.5, fruit=5)
    with m.along((8.2, .2), (8.2, 8.)):
        climbing(m, [(7.45, -.1, FLOOR), (7.5, -.1, 2.2), (7.25, -.1, 3.6), (6.5, -.1, 4.1), (5.3, -.1, 3.95)], [(7.3, -.1, 3.5), (7.66, -.1, 4.6), (7.6, -.1, 6.2)], colour="orange", share=.45, thick=.34, each=34)
    with m.along((8.2, -2.9), (8.2, 8.)):
        _masterpiece(m, 2.95, 1.9)
        for x, z in ((2.5, 1.75), (2.6, 2.5), (2.45, 3.2), (6.05, 1.8), (6.2, 2.55), (6., 3.25), (.5, 2.1), (.55, 2.9)):
            _wall_pot(m, x, z + m.rnd(-.05, .05))


SHIP = ("aaaaaaaaaaa", "a1y2aa6aaaa", "ayyya5w6aaa", "a3y45www6aa", "aaa5wwwww6a", "aatttttttta", "bb7tttttt8b", "bwbbwbbbwbb")
HALVES = {"1": "/ay", "2": "\\ay", "3": "\\ya", "4": "/ya", "5": "/aw", "6": "\\aw", "7": "\\tb", "8": "/tb"}         # tiles in two paints: the way they are parted, the upper one, the lower one
PAINTS = dict(a=("#a9cdee", "#9cc3ea"), y=("#f3b93a", "#f0ae2c"), w=("#fbf7ea", "#f1ecdc"), t=("#c8532c", "#bb4a26"), b=("#1f4fa3", "#2a5fb8"))


def _masterpiece(m, x0, z0, side=.24):
    """The picture his grandfather painted to be let off his military service: a ship and the sun, in eighty-eight tiles under a little roof of its own. 250 triangles."""
    wide, high = side * len(SHIP[0]), side * len(SHIP)
    blocks(m, "stucco", [(x0 - .14, -.03, z0 - .14)], [(x0 + wide + .14, 0, z0 + high + .14)], "klrtb", OCHRE)
    for side_, a, b in ((0, (x0 - .1, z0 - .1), (x0 + wide + .1, z0)), (1, (x0 - .1, z0 + high), (x0 + wide + .1, z0 + high + .1)), (2, (x0 - .1, z0), (x0, z0 + high)), (3, (x0 + wide, z0), (x0 + wide + .1, z0 + high))):
        tiled(m, *a, *b, y=-.036, tint="#c9dcff")
    tiled(m, x0, z0, x0 + wide, z0 + high, y=-.034, stuff="stucco", tint="#cfc8b8")
    for row, line in enumerate(SHIP):
        for k, paint in enumerate(line):
            x, z, t = x0 + k * side, z0 + high - (row + 1) * side, side - .004
            a, b, c, d = (x + .004, -.04, z + .004), (x + t, -.04, z + .004), (x + t, -.04, z + t), (x + .004, -.04, z + t)
            way, up, down = HALVES.get(paint, "/" + paint * 2)
            for tri, which in zip(((a, c, d), (a, b, c)) if way == "/" else ((b, c, d), (a, b, d)), (up, down)):
                m.put("stone", tri, [(0, 1, 2)], tint=PAINTS[which][(k * 7 + row * 3) % 2])
    tiled(m, x0 + 6 * side - .02, z0 + 3 * side, x0 + 6 * side + .01, z0 + 7.2 * side, y=-.043, stuff="stone", tint="#6b3f24")
    box(m, "stone", (x0 - .24, -.2, z0 + high + .16), (x0 + wide + .24, 0, z0 + high + .21), bevel=0, tint=CLAY)


def _wall_pot(m, x, z):
    """A blue pot in an iron ring on the white wall, with geraniums: the women water them with a tin on a stick. 120 triangles."""
    with m.at(x, -.15, z):
        lathe(m, "gloss", [(0, 0), (.07, 0), (.11, .17), (.13, .17), (.13, .21), (.1, .21), (0, .18)], seg=8, limit=50, tint=BLUE)
        gardens.tuft(m, "geranium", [(0, 0, .17)], .36, 4)
    box(m, "steel", (x - .02, -.15, z + .15), (x + .02, 0, z + .165), bevel=0, tint="black")


# the side by the sea ------------------------------------------------------------------------------------------------------

def _wing(m, roof):
    """The wing that reaches towards the sea: a great arched window under the gable, a balcony, a sun of tiles, and a pergola to eat under."""
    x0, x1, y = 3.2, 8.2, -2.9
    great = arched(2.5, 2.75, LIME, OCHRE, .14, leaves=3, panes=(1, 3), kick=.0, wood=WOOD)
    glass = Glazed(1.5, 2.2, panes=(1, 3), kick=.4, trim=OCHRE, sash=WOOD, wide=.1, shut=BLUE)
    top = [(5., WING), (2.5, WING + 1.18), (0, WING)]
    wall(m, (x0, y), (x1, y), [(2.5, FLOOR, great), (2.5, UPPER - .1, glass)], tint=LIME, age=.45, top=top), ledge(m, [(x0, y), (x1, y)], WING - .065, .085, .05, OCHRE, "stucco", closed=False)
    wall(m, (x0, .2), (x0, y), [(1.5, FLOOR, arched(1.1, 2.3, LIME, OCHRE, .11, leaves=2, panes=(1, 4), wood=WOOD)), (1.5, 4.5, Glazed(.8, 1.3, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1))], z1=WING + .1, tint=LIME, age=.4)
    wall(m, (x1, y), (x1, .2), [(1.5, 1., Glazed(1., 1.5, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1, extra=barred())), (1.5, 4.4, Glazed(.9, 1.4, panes=(1, 3), trim=OCHRE, sash=WOOD, wide=.1, shut=BLUE))], z1=WING + .1, tint=LIME, age=.5)
    _wing_roof(m, roof)
    with m.along((x0, y), (x1, y)):
        plinth(m, 5., (2.5,), half=1.4)
        box(m, "stone", (1.35, -.75, UPPER - .24), (3.65, 0, UPPER - .1), bevel=.02, hide="f", tint="#e6d3ae")
        ring = circle(.36, 14, 2.5, WING + .48)
        m.put("azulejo", [(x, -.02, z) for x, z in ring], [(0, k, k + 1) for k in range(1, len(ring) - 1)])
        sweep(m, "stucco", [(0, 0), (.07, 0), (.07, .035), (0, .035)], [(x, 0, z) for x, z in ring], up=(0, -1, 0), closed=True, cut=9., tint=OCHRE)
    for a, b in (((4.58, y), (4.58, -3.6)), ((4.58, -3.6), (6.82, -3.6)), ((6.82, -3.6), (6.82, y))):
        iron(m, a, b, UPPER - .1, .95)
    pergola(m, 3.5, -5.35, 7.9, -3.15, high=2.35, piers=((0, 0), (1, 0)), tint=LIME, wood_tint=None)
    climbing(m, [(8.15, -5.4, FLOOR), (8.12, -5.5, 2.2), (7.5, -5.3, 2.85), (5.6, -5., 2.95), (3.7, -4.7, 2.9)], [(7.7, -5.3, 2.8), (7., -4., 2.95), (5.2, -3.5, 2.95)], share=.55, thick=.3, wall=False)
    table(m, 5.7, -4.35, 2.4, .95, stuff="varnish"), lantern(m, 5.7, -4.35, 2.1, 1.1, hung=.55)
    for x in (4.95, 5.7, 6.45):
        for s in (-1, 1):
            chair(m, x, -4.35 + .78 * s, 90 + 90 * s, BLUE, "#f0c04f", stuff="gloss")


def _wing_roof(m, roof, rise=1.18, over=.35):
    """Two slopes that run into the big roof. Each is laid in two parts: as far as the wall of the house with its eave, and from there, narrower, up under the big
    roof's tiles. In one part, its last tiles would stick out past the corner of the house."""
    k, e, y0, y1 = rise / 2.5, 2.5 + over, -2.9, .16
    low, top = WING + roof.thick - over * k, WING + roof.thick + rise
    with m.at(5.7):
        for s in (1, -1):
            x, z = s * 2.48, low + k * (e - 2.48)
            ring, rest = [(s * e, y0, low), (s * e, y1, low), (0, y1, top), (0, y0, top)], [(x, y1, z), (x, y1 + .02, z), (0, 2.4, top), (0, y1, top)]
            if s < 0:
                ring, rest = ([a[j] for j in (1, 0, 3, 2)] for a in (ring, rest))
            tops.slope(m, roof, ring, over, (0, .75) if s > 0 else (.75, 0)), roofs.cover(m, roof.finish, rest, roof.tint, age=roof.age)
            beam(m, "stone", (s * e, y0 + .03, low + .04), (0, y0 + .03, top + .04), .15, .05, bevel=0, cut=9., tint="#c0694a", vary=.06)          # a row of tiles laid flat along the edge
        with m.at(turn=-90):
            for s in (1, -1):
                roofs.barge(m, (-y0, s * e, low), (-y0, 0, top), roof, 1)
        tops.ridgetiles(m, (0, 1.9, top), (0, y0, top), roof.tint, stop="both")
    m.quads("stucco", [[(3.2, .2, WING - .1), (8.2, .2, WING - .1), (8.2, .2, EAVES), (3.2, .2, EAVES)]], tint=LIME)
    box(m, "stucco", (8.18, .1, WING - .32), (8.2 + over + .04, .19, WING + .3), bevel=.01, tint=LIME)


def _stair(m):
    """The stair of tiles up to a terrace over the back porch."""
    shed = arched(.95, 1.75, LIME, OCHRE, .1, leaves=1, panes=(1, 1), kick=1.1, wood=BLUE)
    solid_stair(m, (-7.5, -1.05), (-2.2, -1.05), FLOOR, UPPER, 1.25, LIME, things=[(3.95, 0, shed)])
    with m.along((-7.5, -1.05), (-2.2, -1.05), FLOOR):
        climbing_tiles(m, (.72, .02), (5.26, .02 + 4.54 * 3.4 / 5.3), edge=BLUE)
    arcade(m, (-2.2, -2.7), (3.2, -2.7), [(.4, 2.5), (2.95, 5.05)], 3.3, 1.72, .36, LIME, age=0)
    arcade(m, (-2.188, -1.05), (-2.188, -2.688), [(.3, 1.35)], 3.3, 1.72, .3, LIME, band=0, low=.006)
    shape = [(-2.2, -2.7), (3.2, -2.7), (3.2, .2), (-2.2, .2)]
    floor(m, "saltillo", shape, UPPER, cut=2.), floor(m, "stucco", [(-2.15, -2.65), (3.2, -2.65), (3.2, .2), (-2.15, .2)], 3.42, cut=2., flip=True, tint="#e9dcc0")
    sweep(m, "stucco", [(0, 0), (.1, .05), (.1, .15), (-.25, .15)], [(-2.2, -1.05, UPPER - .14), (-2.2, -2.7, UPPER - .14), (3.2, -2.7, UPPER - .14)], ring_closed=False, caps="", cut=3., limit=40, tint=OCHRE)
    for x, y in ((-2.05, -2.55), (.5, -2.55), (3., -2.55)):
        gatepost(m, x, y, 1.02, .3, UPPER, LIME, OCHRE, top=(lambda k: jar(k, 0, 0, "geranium", .16, .34, CLAY, .8, 0)) if x != .5 else None)
    for a, b in (((-2.05, -1.2), (-2.05, -2.4)), ((-1.9, -2.55), (.35, -2.55)), ((.65, -2.55), (2.85, -2.55))):
        iron(m, a, b, UPPER, .95)
    lantern(m, .5, -1.3, 2.3, 1.1, hung=.8)
    chair(m, 1.9, -1.4, 200, BLUE, "#f0c04f", UPPER), chair(m, .5, -1.5, 160, BLUE, "#f0c04f", UPPER), drum(m, 1.2, -1.6, .26, .5, "#e6d3ae", z=UPPER)


def _terrace(m):
    """The pool with a half round on every side and a band of painted tiles, a fountain on the west wall, white piers and iron along the edge."""
    pool_in(m, quatrefoil(8.6, 4.5, .95, -2., -8.15), RIM - HALF, SEA + RIM, HALF - RIM, .2, "saltillo", "#f3d3b4", .14, riser=None, riser_stuff="azulejo", tint="#ecd2a8", band=BLUE, wet="#3ec8d2", deep=("#c9f0f2", "#3a8fc0"), steps=(-6.3, -8.15))
    pool_lamps(m, [(-4.4, -6.87, 180), (.5, -6.87, 180)]), rose(m, -2., -8.15, 1.5, ("#f2d27a", BLUE), turn=0)
    for k, x in enumerate((-7.9, -6.85, -4.7, -3.65)):
        sunbed(m, x, -4.3, 180 + m.rnd(-4, 4), "#f0c04f" if k % 2 else "white", WOOD, BLUE if k == 1 else None, stuff="varnish", pillow=BLUE)
    furniture.umbrella(m, -5.8, -4.1, FLOOR, 1.45, 2.55, "round", ("#e9b23e", "#f7efdc"), plain=True), drum(m, -5.8, -3.3, tint="#e6d3ae")
    _terrace_walls(m), _shade(m)


def _shade(m):
    """What the family planted to sit under: a flame tree in the corner with a table for dominoes, beds along the walls, jars that were never sold."""
    trees(m, ("poinciana", 7.1, -9.3, 4.9, 40, 6.2))
    look = dict(kerb="#e6c795", stuff="stucco", rise=.22, edge=.14)
    planted(m, 8.6, -11.4, 9.84, -5.4, "yard", 1., "r", dense=.85, **look), planted(m, -9.6, -11.4, -6.4, -10.5, "shade", .9, "l", dense=.85, **look)
    table(m, 5.5, -9.9, .85, .85, turn=20), _dominoes(m, 5.5, -9.9, FLOOR + .745)
    for turn in (20, 110, 200, 290):
        a = math.radians(turn - 90)
        chair(m, 5.5 + .8 * math.cos(a), -9.9 + .8 * math.sin(a), turn + m.rnd(-14, 14), BLUE if turn % 180 == 20 else "#c8532c", stuff="gloss")
    jar(m, 3.2, -11., "agave", .34, .7, CLAY, .9), jar(m, -9.1, -1.2, "heart", .34, .8, CLAY, .8)
    jar(m, 9.2, -1.6, None, .36, 1.05, "#b9683f"), jar(m, 9.35, -2.5, None, .25, .7, "#d08a5e")


def _dominoes(m, x, y, z):
    """A game that was left when the food came: bones laid end to end round the table, and some that nobody has drawn yet. 50 triangles."""
    with m.at(x, y, z, turn=20):
        spots = [(-.3, -.05, 0), (-.18, -.05, 0), (-.06, -.05, 0), (.03, -.02, 90), (.03, .1, 90), (.12, .19, 0), (.24, .19, 0), (-.28, .28, 12), (-.2, .24, 70), (.28, -.26, -20), (.2, -.3, 35)]
        for u, v, turn in spots:
            with m.at(u, v, 0, turn=turn):
                blocks(m, "stone", [(-.055, -.028, 0)], [(.055, .028, .016)], "klrft", "#f4efe0"), blocks(m, "stone", [(-.004, -.026, .0165)], [(.004, .026, .0175)], "t", "#2a2522")


def _terrace_walls(m):
    """White piers with jars on them and iron between, low walls up both sides, and in the west one a gable with a fountain."""
    spots = np.linspace(-9.75, 9.75, 7)
    for k, x in enumerate(spots):
        gatepost(m, x, -11.72, 1.08, .42, tint=LIME, top=(lambda q: jar(q, 0, 0, "aloe" if x < 0 else "geranium", .22, .5, CLAY, .8, 0)) if k % 2 == 0 else None)
    for a, b in zip(spots, spots[1:]):
        iron(m, (a + .21, -11.72), (b - .21, -11.72), FLOOR, 1.)
    garden_wall(m, (9.86, -11.5), (9.86, 7.4), tint=LIME)
    with m.along((9.86, -11.5), (9.86, 7.4)):
        blocks(m, "stucco", [(0, -.02, FLOOR)], [(18.9, 0, FLOOR + .3)], "klrt", OCHRE)
        for y, plant in ((6.9, "geranium"), (4.6, "aloe"), (1.8, "geranium"), (-.6, "geranium"), (-3.4, "aloe")):
            jar(m, y + 11.5, .11, plant, .19, .32, CLAY, .8, FLOOR + 1.02), stain(m, "drip", y + 11.5, FLOOR + .93, m.rnd(.3, .5), .62, .6, -.004)
        climbing(m, [(14., -.03, FLOOR), (13.9, -.05, 1.), (13.2, .1, 1.45), (11.9, .05, 1.4)], [(13.9, -.05, 1.), (14.9, .05, 1.42), (15.8, -.02, 1.25)], colour="orange", share=.3, thick=.24, each=26)
    garden_wall(m, (-9.64, -11.5), (-9.64, -8.6), tint=LIME)
    with m.along((-9.36, -8.8), (-9.36, -5.6)):
        top = [(3.2, 1.25), (2.9, 1.3), (2.5, 2.35), (1.6, 2.75), (.7, 2.35), (.3, 1.3), (0, 1.25)]
        plate(m, "stucco", [(0, FLOOR), (3.2, FLOOR), *top], .3, tint=LIME)
        sweep(m, "stucco", [(0, -.03), (.05, -.03), (.05, .07), (-.35, .07), (-.35, -.03), (-.3, -.03)], [(x, 0, z) for x, z in top[::-1]], ring_closed=False, caps="all", cut=3., limit=30, tint=OCHRE)
        fountains.wallfountain(m, 1.6, FLOOR, 1.15, 2.1, tint="#e6d3ae")
    garden_wall(m, (-9.64, -5.6), (-9.64, -.4), tint=LIME)
    with m.along((-9.86, -.4), (-9.86, -11.5)):                  # the side the neighbour sees
        blocks(m, "stucco", [(0, -.02, FLOOR), (8.2, -.02, FLOOR), (5.2, .18, FLOOR), (5.2, .15, 1.2)], [(5.2, 0, FLOOR + .3), (11.1, 0, FLOOR + .3), (8.2, .2, FLOOR + .3), (8.2, .2, 1.3)], "klrt", OCHRE)
        for x, wide in ((6., .5), (7.5, .35)):
            stain(m, "drip", x, 1.19, wide, .7, .6, .196)
        climbing(m, [(1.1, .1, 1.42), (2., -.04, 1.34), (2.9, -.05, 1.2), (3.3, -.06, .75)], [(2., -.04, 1.34), (2.1, -.07, .8)], colour="orange", share=.3, thick=.26, each=18)


def _works(m):
    """What the trade leaves behind the wing: stacks of tiles with a fault. And in a row by the kitchen door, out of the way, the cooler, the bins and the meter."""
    for x, y, h in ((9.2, -3.5, .62), (9.15, -4.6, .4)):
        box(m, "varnish", (x - .42, y - .42, FLOOR), (x + .42, y + .42, FLOOR + .12), bevel=0, hide="b", tint="bone")
        for a, b in ((-.2, -.2), (.2, -.2), (-.2, .2), (.2, .2)):
            high = h * m.rnd(.6, 1.1)
            box(m, "azulejo", (x + a - .18, y + b - .18, FLOOR + .12), (x + a + .18, y + b + .18, FLOOR + .12 + high), bevel=0, hide="bklrf"), blocks(m, "stone", [(x + a - .18, y + b - .18, FLOOR + .12)], [(x + a + .18, y + b + .18, FLOOR + .118 + high)], "klrf", CLAY)
    cooler(m, -8.7, 4.35), bins(m, -8.58, 2.35, 90, ("charcoal", "green")), gas(m, -8.45, 3.6, 1)
    with m.along((-8.2, 5.4), (-8.2, .2)):
        meters(m, 2.5)
