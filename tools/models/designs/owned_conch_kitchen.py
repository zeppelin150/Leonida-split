"""The back of the Conch House's ground floor: a kitchen in pale green with tiles behind it, and the corner by the back window where the deck is worked on."""
import math

import numpy as np

from parts import cloth, furniture_light, gardens, kitchen as cooking, lamps, rooms as glimpses, signs_more
from parts.household_more import fridge
from parts.mouldings import blocks
from shop.solids import box, rod, tube

from . import owned_rooms as own, owned_things as made
from .owned_conch_plan import CEIL, FLOOR, SHELL

SAGE, TOPS, TRIM, PINE = "#93a78f", "#e6e2d8", "#efebe0", "#d9a06a"
LEFT = SHELL.ins[1]          # in the back wall's frame as one sees it from the room, x = LEFT - the house's x


def kitchen(m):
    with m.along(*SHELL.line("back", True)):
        run(m)
    with m.at(0, 0, FLOOR):
        corner(m), island(m), nook(m)


def run(m):
    """Along the back wall, left to right as the cook sees it: cooker, sink under its window, the fridge round the corner."""
    a, b = LEFT + 1.52, 2 * LEFT
    with m.at(0, -.012, FLOOR):
        hole = (LEFT + 3.0, -.52, LEFT + 3.6, -.16)
        made.cupboards(m, LEFT + 2.45, b, tint=SAGE, drawers=(0,)), made.top(m, LEFT + 2.43, b, stuff="marble", tint=TOPS, hole=hole), made.sink(m, hole)
        made.cooker(m, LEFT + 1.98, .92, tint="#2c4741"), made.hood(m, LEFT + 1.98, 1.62, CEIL - FLOOR - .1, .92, .5, "#b0744c", "brass")
        tiles(m, a, LEFT + 2.62, .915, 1.95), tiles(m, LEFT + 2.62, LEFT + 3.98, .915, 1.06), tiles(m, LEFT + 3.98, b, .915, 1.5)
        cooking.pot(m, LEFT + 1.7, -.45, .96, 20, .11, .13, "#b8683f", 0., True), cooking.pot(m, LEFT + 2.27, -.2, .96, 0, .13, .16, "#a8b0ae", .2)
        above(m, LEFT + 4.1, b)
        counter_things(m)


def tiles(m, a, b, z0, z1):
    m.quads("azulejo", [[(a, -.004, z0), (b, -.004, z0), (b, -.004, z1), (a, -.004, z1)]])
    box(m, "gloss", (a, -.014, z1), (b, 0, z1 + .02), bevel=0, hide="f", tint="#3b6f86")


def above(m, a, b):
    """Two open shelves of plates and jars on iron brackets."""
    for z in (1.58, 1.95):
        box(m, "teak", (a, -.26, z), (b, 0, z + .03), bevel=.004, hide="f", tint=PINE)
        for x in (a + .1, (a + b) / 2, b - .1):
            box(m, "iron", (x - .008, -.2, z - .015), (x + .008, 0, z), bevel=0, tint="charcoal"), box(m, "iron", (x - .008, -.015, z - .16), (x + .008, 0, z), bevel=0, tint="charcoal")
    for x in np.arange(a + .14, b - .1, .3):
        for k in range(m.pick((1, 2, 2))):
            own.plate(m, x, -.13, 1.61 + .02 * k, .12, m.pick(("#e9e6dc", "#9fc0c4", "#e9e6dc")))
    glimpses.row(m, a + .05, b - .05, -.24, 1.98, ("jar", "cups", "jar", "bottle"), .24, 6, plain=True)


def counter_things(m):
    """Limes, a knife block, bread, herbs on the sill."""
    own.bowl(m, LEFT + 4.35, -.3, .915, .17, .08, "#3b6f86", ("#8fa84a", "#c7c24a", "#8fa84a"))
    box(m, "teak", (LEFT + 4.75, -.5, .915), (LEFT + 5.2, -.2, .937), bevel=.006, tint=PINE), glimpses.row(m, LEFT + 2.5, LEFT + 2.95, -.2, .915, ("bottle",), .27, 6, plain=True)
    with m.at(LEFT + 4.95, -.36, .937):
        cloth.cushion(m, 0, 0, 0, .3, .13, .1, tint="#b9793f", soft=.7, plain=True)
    for k, x in enumerate((-.42, -.2, .38)):
        with m.at(LEFT + 3.3 + x, .03, 1.13, size=.42):
            gardens.potted(m, ("aloe", "fern", "geranium")[k], "clay")


def corner(m):
    """The fridge against the left wall, strings of garlic and a stem of bananas, shelves of what was put up in jars."""
    with m.along(*SHELL.line("left", True)):          # x = y + 9.3
        fridge(m, 1.05, -.4, 0, 180, "#dfd6bf", notes=5, rust=.05)


def island(m):
    """A butcher's table in the middle with stools on the side of the dining room, pans over it."""
    with m.at(-4.0, -6.55):
        box(m, "teak", (-1.05, -.42, .84), (1.05, .42, .92), bevel=.012, tint="#e8b47c")
        for x, y in [(x, y) for x in (-.95, .95) for y in (-.32, .32)]:
            box(m, "gloss", (x - .045, y - .045, 0), (x + .045, y + .045, .84), bevel=.006, tint=SAGE)
        box(m, "gloss", (-.95, -.33, .2), (.95, .33, .23), bevel=.004, tint=SAGE), box(m, "gloss", (-.92, -.345, .68), (.92, .345, .84), bevel=0, hide="tb", tint=SAGE)
        cooking.basin(m, -.5, .0, .23, 0, .2, .12, "#d9a441", stuff="gloss"), cooking.pot(m, .25, 0, .23, 30, .18, .2, "#a8b0ae", 0., True)
        glimpses.crock(m, .7, .0, .23, .2)
        box(m, "teak", (.25, -.25, .92), (.75, .1, .945), bevel=.006, tint="#8f6a4a"), cooking.fish(m, [(.45, -.1, .95, 12)], "snapper")
        own.bowl(m, -.55, .05, .92, .19, .09, "#e9e6dc", ("#d9743c", "#d9a441", "#c7c24a")), made.hanging_pots(m, -.8, .8, 0, 2.05)
        for s in (-.8, .8):
            rod(m, "iron", (s, 0, 2.05), (s, 0, CEIL - FLOOR), .006, 5, end="none", tint="charcoal")
    for x in (-4.6, -3.95, -3.3):
        furniture_light.stool(m, x, -5.85 + .04 * (x + 4), 0, .66, 180, PINE, "charcoal", stuff="teak")
    with m.at(-4.0, -7.6):
        cloth.dropped(m, 0, 0, .004, .62, 1.6, "kilim", turn=90, crumpled=.03)
    with m.at(0, 0, CEIL - FLOOR):
        lamps.bowl(m, -4.0, -7.75, 0, .17, .16)


def nook(m):
    """The deck bench under the back window: what earns the money for all this. A pegboard, a chart with pins in it, aerials, a kettle that is never off."""
    with m.at(1.6, -8.5):
        made.bench(m), made.stool(m, .25, 1.0)
    with m.along(*SHELL.line("back", True)):
        x0 = LEFT - 2.7
        with m.at(0, -.014):
            box(m, "teak", (x0 - .05, -.02, 1.3), (x0 + 2.25, 0, 2.301), bevel=0, hide="f", tint="#a98d68"), tools(m, x0, 1.35)
            signs_more.notice(m, "map", x0 + 1.72, 1.82, .78, "paper", y=-.022)
        blocks(m, "gloss", [(x0 - .1, -.055, 1.26), (x0 - .1, -.055, 2.3)], [(x0 + 2.3, 0, 1.3), (x0 + 2.3, 0, 2.34)], "klrtb", TRIM, 0)
    with m.at(3.55, -9.0):
        rack(m)
    with m.along(*SHELL.line("right", True)):          # x = 6.7 - y
        for k, z in enumerate(own.bookcase(m, 12.25, 13.35, .05, 1.85, .42, 4, "teak", PINE)):
            stores(m, 12.3, 13.3, z, k)
        own.framed(m, 15.35, 1.55, .8, .6, own.harbour, "teak", PINE)
    cloth.dropped(m, 1.7, -7.1, .004, 2.3, 1.3, "ragrug", crumpled=.02)
    lamps.tube_light(m, 1.6, -8.3, CEIL - FLOOR - .02, 1.2)


def stores(m, x0, x1, z, k):
    """What a shelf of the workshop holds: boxes with labels, a helmet, a reel of cable."""
    x = x0
    while x < x1 - .3:
        w, h = m.rnd(.22, .34), m.rnd(.2, .34)
        box(m, "plastic", (x, -.38, z), (x + w, -.05, z + h), bevel=.012, hide="f", tint=m.pick(("#3f5f6a", "#8f8468", "#c4703c", "#4a5154")))
        m.quads("smooth", [[(x + .05, -.3815, z + .06), (x + w - .08, -.3815, z + .06), (x + w - .08, -.3815, z + .12), (x + .05, -.3815, z + .12)]], tint="#e9e6dc")
        x += w + m.rnd(.02, .1)


def tools(m, x, z):
    """Pliers, screwdrivers, a coil of cable, each on its own nail."""
    for k in range(7):
        a, paint = x + .08 + .11 * k, ("#c9452f", "#d9a62c", "#3f5f8a")[k % 3]
        rod(m, "plastic", (a, -.03, z + .78), (a, -.03, z + .67), .011, 6, tint=paint), rod(m, "chrome", (a, -.03, z + .67), (a, -.03, z + .55 - .02 * (k % 3)), .004, 4, tint=made.STEEL)
    for k in range(3):
        a = x + .14 + .2 * k
        for s in (-1, 1):
            rod(m, "plastic", (a + .012 * s, -.03, z + .32), (a + .035 * s, -.03, z + .2), .007, 5, tint=("#c9452f", "#3f5f8a", "#2c2d2e")[k]), rod(m, "chrome", (a - .01 * s, -.03, z + .32), (a + .002 * s, -.03, z + .4), .006, 4, tint=made.STEEL)
    for k, paint in enumerate(("#2c2d2e", "#c9452f", "#5fa0b0")):
        t = np.linspace(0, 2 * math.pi, 15)
        loop = [(x + .86 + .03 * k + .085 * math.cos(v), -.03 - .014 * k, z + .34 + .15 * math.sin(v)) for v in t]
        tube(m, "rubber", loop, .008, 5, tint=paint)


def rack(m):
    """A short rack of boxes with lights that blink, and two aerials on it."""
    box(m, "iron", (-.28, -.25, 0), (.28, .25, 1.0), bevel=.006, tint="#25292b")
    for k in range(6):
        z = .1 + .145 * k
        box(m, "plastic", (-.25, .25, z), (.25, .262, z + .125), bevel=.003, tint=("#3a4043", "#4a5154")[k % 2])
        spots = [(.2 - .03 * j, .2625, z + .05) for j in range(9) if m.chance(.75)]
        m.quads("led", [[(a + .006, b, c), (a - .006, b, c), (a - .006, b, c + .012), (a + .006, b, c + .012)] for a, b, c in spots], tint=("#1f9a86", "#c4701c")[k % 2])
    for s in (-.14, .14):
        rod(m, "rubber", (s, 0, 1.0), (s * 1.3, .02, 1.34), .008, 6, tint="black")
