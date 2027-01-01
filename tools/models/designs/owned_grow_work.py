"""What people do down there: three tanks and the pump, ducts and fans, the steel table where the crop is cut and weighed, the switchboard, and the corner with a broken
sofa where somebody has to sit at night.
"""
import math

import numpy as np

from parts import cloth, gardens, household, household_more, kitchen, lamps, marine_more, market, rooms as glimpses, signs_more, trades, wheels
from parts.steel_tanks import valve
from shop.solids import box, lathe, rod, tube

from . import owned_rooms as own, owned_things as made
from .owned_store_goods import carton

BLUE, WHITE = "#2f6f9a", "#e6e8e2"


def work(m):
    tanks(m), ducts(m), fans(m), bench(m), switchboard(m), stores(m), night_corner(m), notices(m), harvest(m), nursery(m)


# water and air ------------------------------------------------------------------------------------------------

def tanks(m):
    """Three ribbed tanks, each with its mix, joined by white pipe; a pump on a block and valves with red wheels."""
    for k, y in enumerate((-7.6, -5.9, -4.2)):
        r = .64
        ribs = [(r - .05, 0)] + [(r - .03 * (j % 2), .1 + .14 * j) for j in range(10)] + [(r - .06, 1.5), (.2, 1.6), (.2, 1.66), (0, 1.67)]
        lathe(m, "plastic", ribs, 11.15, y, .1, 20, limit=50, tint=(BLUE, "#3f8f6a", BLUE)[k]), box(m, "ply", (10.5, y - .68, 0), (11.8, y + .68, .1), bevel=0, hide="b", tint="#b9a581")
        tube(m, "plastic", [(10.55, y, .3), (10.3, y, .3), (10.3, y, .22)], .03, 8, tint=WHITE), valve(m, (10.42, y, .3), (1, 0, 0), .03, (0, 0, 1), plain=True)
        with m.along((10.46, y + .3), (10.46, y - .3)):
            label(m, .3, 1.0, k)
    tube(m, "plastic", [(10.3, -8.0, .22), (10.3, -3.2, .22)], .035, 8, tint=WHITE)
    with m.at(10.25, -2.75):
        box(m, "concrete", (-.28, -.4, 0), (.28, .4, .12), bevel=.01, hide="b", tint="#9a978f"), rod(m, "gloss", (0, -.1, .3), (0, .32, .3), .13, 14, tint="#2f6f5f"), rod(m, "steel", (0, -.3, .3), (0, -.1, .3), .16, 14, tint="#8d9193")
        for k in range(6):
            box(m, "gloss", (-.14, -.05 + .05 * k, .17), (.14, -.03 + .05 * k, .44), bevel=0, tint="#2a5f52")
        tube(m, "plastic", [(0, -.25, .45), (0, -.25, .9), (0, -.25, 3.1), (-2.2, -.25, 3.1)], .03, 8, tint=WHITE)
    tube(m, "plastic", [(8.1, -8.72, .1), (-3.6, -8.72, .1)], .03, 8, tint=WHITE), tube(m, "plastic", [(10.3, -8., .22), (10.3, -8.5, .22), (9.9, -8.72, .1), (8.1, -8.72, .1)], .03, 8, tint=WHITE)
    for k, paint in enumerate(("#c9573f", "#e0b45a", "#3f7f9a", "#e6e8e2")):
        kitchen.jerrycan(m, 11.5, -2.9 + .42 * k, 0, 90, paint)
    household.pail(m, 10.75, -1.9, 0, 0, "#e6e8e2", "#3f5f52")


def label(m, x, z, k):
    """What is in a tank, in figures only."""
    m.quads("paint", [[(x - .14, 0, z), (x + .14, 0, z), (x + .14, 0, z + .2), (x - .14, 0, z + .2)]], tint="#f1ecdd")
    for j in range(k + 1):
        m.quads("paint", [[(x - .08 + .06 * j, -.002, z + .04), (x - .05 + .06 * j, -.002, z + .04), (x - .05 + .06 * j, -.002, z + .16), (x - .08 + .06 * j, -.002, z + .16)]], tint="#b3261e")


def ducts(m):
    """A fat duct along each side with seams every metre, mouths in it, a filter like a drum, and soft pipes over to the lamps."""
    for s in (-1, 1):
        duct(m, s)
    rod(m, "duct", (11.5, 7.2, 2.2), (11.5, 8.5, 2.2), .33, 18, tint="#8d9698"), rod(m, "steel", (11.5, 7.14, 2.2), (11.5, 7.2, 2.2), .35, 18, tint="silver"), rod(m, "steel", (11.5, 8.5, 2.2), (11.5, 8.56, 2.2), .35, 18, tint="silver")
    soft(m, [(11.5, 7.1, 2.2), (11.5, 6.7, 2.2), (11.5, 6.5, 2.5), (11.5, 6.5, 2.85)], .14)
    soft(m, [(11.3, 5.8, 3.05), (10.2, 5.7, 3.18), (9.2, 5.4, 3.16), (8.6, 5.2, 3.1), (8.1, 5.2, 2.75)], .1), soft(m, [(-11.3, 2.6, 3.05), (-10.2, 2.5, 3.18), (-6.8, 2.2, 3.16), (-4.1, 2., 3.1), (-3.6, 2., 2.7)], .1)


def duct(m, s):
    """The duct on the right (1) or the left (-1)."""
    x, z, r = 11.5 * s, 3.03, .25
    rod(m, "steel", (x, -8.5, z), (x, 8.5, z), r, 18, tint="#dfe4e5")
    for y in np.arange(-8., 8.6, 1.25):
        rod(m, "steel", (x, y - .02, z), (x, y + .02, z), r + .014, 18, tint="#b9c0c2"), box(m, "steel", (x - .01, y + .3, z + r - .02), (x + .01, y + .33, 3.45), bevel=0, hide="tb")
    near, far = sorted((x - s * .34, x - s * .2))
    for y in (-5.5, -1., 3.5, 7.):
        box(m, "steel", (near, y - .22, z - .12), (far, y + .22, z + .12), bevel=0, tint="#c9d0d2")
        for j in range(4):
            c, a = x - s * .345, z - .09 + .05 * j
            m.quads("dark", [[(c, y - .18 * s, a), (c, y - .18 * s, a + .03), (c, y + .18 * s, a + .03), (c, y + .18 * s, a)]])


def soft(m, points, r):
    """A soft foil pipe with its rings."""
    p = np.asarray(points, float)
    u, t = np.linspace(0, 1, 1 + 5 * (len(p) - 1)), np.linspace(0, 1, len(p))
    way = np.column_stack([np.interp(u, t, p[:, k]) for k in range(3)])
    way[1:-1] = (way[:-2] + way[1:-1] * 2 + way[2:]) / 4
    fine = np.column_stack([np.interp(np.linspace(0, 1, 2 * len(u)), u, way[:, k]) for k in range(3)])
    tube(m, "foil", fine, [r * (1 if k % 2 else .88) for k in range(len(fine))], 9, tint="#e6eaea")


def fans(m):
    """Fans on the walls that turn the leaves over."""
    for (a, b), x in ((((-12, 9), (12, 9)), 13.6), (((-12, 9), (12, 9)), 21.5), (((12, -9), (-12, -9)), 7.), (((12, -9), (-12, -9)), 14.3)):
        with m.along(a, b):
            fan(m, x, 2.35)


def fan(m, x, z):
    """A wall fan: a cage of wire, four blades, a motor on an arm."""
    with m.at(x, -.42, z, lean=0):
        rod(m, "gloss", (0, .0, 0), (0, .18, 0), .07, 12, tint="#3a3f42"), tube(m, "steel", [(0, .18, 0), (0, .3, .02), (0, .42, .08)], .018, 6, tint="#3a3f42")
        ring = np.linspace(0, 2 * math.pi, 21)
        for r, y in ((.3, -.05), (.2, -.085), (.1, -.1), (.3, .06)):
            tube(m, "steel", [(r * math.cos(a), y, r * math.sin(a)) for a in ring], .004, 3, tint="silver")
        for a in ring[:-1:2]:
            tube(m, "steel", [(.04 * math.cos(a), -.1, .04 * math.sin(a)), (.2 * math.cos(a), -.085, .2 * math.sin(a)), (.3 * math.cos(a), -.05, .3 * math.sin(a)), (.3 * math.cos(a), .06, .3 * math.sin(a))], .003, 3, tint="silver")
        for a in np.arange(4) * math.pi / 2 + .3:
            c, s, e, f = math.cos(a), math.sin(a), math.cos(a + .6), math.sin(a + .6)
            m.both("plastic", [[(.05 * c, -.02, .05 * s), (.26 * c, -.03, .26 * s)], [(.05 * e, .02, .05 * f), (.26 * e, .02, .26 * f)]], thick=.0003, tint="#3f7f9a")


# the work table -----------------------------------------------------------------------------------------------

def bench(m):
    """A table of steel where the crop is cut, weighed and put in jars, with a lamp low over it."""
    with m.at(-8.1, -1.05):
        box(m, "steel", (-1.5, -.55, .88), (1.5, .55, .92), bevel=.004, tint="#cfd4d5"), box(m, "steel", (-1.42, -.48, .22), (1.42, .48, .25), bevel=0, tint="#b9bfc0")
        for x in (-1.42, 1.42):
            for y in (-.48, .48):
                rod(m, "steel", (x, y, 0), (x, y, .88), .022, 7, end="none", tint="#b9bfc0")
        heap(m, -1.05, 0, .92), jars(m), scale(m, .15, -.05, .92), tools(m)
        for k in range(3):
            household.plastic_crate(m, -1. + .62 * k, 0, .25, 0, ("#e6e8e2", "#3f8f6a", "#e0b45a")[k])
        for x in (-.95, .95):
            tube(m, "rubber", [(x, 0, 2.1), (x * .9, 0, 3.4)], .005, 4, tint="black")
        box(m, "gloss", (-1.1, -.12, 2.03), (1.1, .12, 2.1), bevel=.01, tint="#3a3f42"), box(m, "lamp", (-1.02, -.07, 2.018), (1.02, .07, 2.029), bevel=0, hide="t", tint="#ffe3b0")
    made.stool(m, -7.5, -2.55, tint="#3f5f52"), made.stool(m, -9.3, -2.2, tint="#8c3a2f")


def heap(m, x, y, z):
    """What is left to cut, on a tray."""
    box(m, "plastic", (x - .36, y - .28, z), (x + .36, y + .28, z + .03), bevel=.004, tint="#2f5f86")
    for k in range(30):
        a, r = m.rnd(0, 6.28), .27 * math.sqrt(m.rnd(0, 1))
        lathe(m, "stucco", [(.006, -.05), (.026, -.02), (.02, .01), (.014, .04), (0, .055)], x + r * math.cos(a) * 1.15, y + r * math.sin(a) * .85, z + .05 + .09 * (1 - r / .27) * m.rnd(.3, 1), 5, limit=50, tint=m.pick(("#9dab66", "#8c9a58", "#aeb878")), vary=.1)


def jars(m):
    """Big glass jars, filled, with wire over their lids."""
    for k in range(7):
        x, y = .62 + .19 * (k % 4), .32 - .22 * (k // 4)
        rod(m, "stucco", (x, y, .925), (x, y, 1.1), .066, 10, tint=m.pick(("#8c9a58", "#7f8c4e", "#a39a62"))), lathe(m, "glass", [(.07, 0), (.078, .02), (.078, .18), (.06, .21), (.06, .24)], x, y, .922, 12, tint="#cfe0dc", fade=.35), rod(m, "zinc", (x, y, 1.155), (x, y, 1.18), .064, 12)


def scale(m, x, y, z):
    box(m, "plastic", (x - .13, y - .15, z), (x + .13, y + .12, z + .05), bevel=.01, tint="#e6e8e2"), rod(m, "steel", (x, y, z + .05), (x, y, z + .07), .1, 16, tint="silver"), box(m, "led", (x - .06, y - .152, z + .015), (x + .06, y - .15, z + .04), bevel=0, hide="f", tint="#1f9a86")


def tools(m):
    """Scissors, gloves, a roll of bags, a cup, a radio that has seen things."""
    for k in range(2):
        with m.at(-.35 + .2 * k, -.35, .922, turn=30 - 70 * k):
            for s in (-1, 1):
                rod(m, "steel", (0, 0, .004), (.01 * s, .12, .004), .004, 4), tube(m, "plastic", [(0, 0, .005), (.03 * s, -.03, .005), (.025 * s, -.07, .005), (0, -.02, .005)], .004, 4, tint="#c9573f")
    cloth.dropped(m, -.45, .25, .925, .24, .16, "plain", "#3f7f9a", 30, .9, n=6), rod(m, "plastic", (-.1, .38, .98), (.28, .38, .98), .06, 12, tint="#dfe2da"), glimpses.cups(m, .45, -.38, .922, .09, 7)


# power, stores and the night watch ----------------------------------------------------------------------------

def switchboard(m):
    """Too much current for one wall: three grey boxes, a row of switches, fat cables, a clock that turns the sun on."""
    with m.along((-12, -9), (-12, 9)):          # x = y + 9
        for k, (x, w, h) in enumerate(((5.3, .7, 1.1), (6.15, .5, .8), (6.8, .5, .8))):
            box(m, "gloss", (x, -.2, 1.15), (x + w, 0, 1.15 + h), bevel=.008, hide="f", tint="#8d989a"), box(m, "gloss", (x + .03, -.212, 1.18), (x + w - .03, -.2, 1.12 + h), bevel=.004, hide="f", tint="#a3adaf"), box(m, "plastic", (x + w - .1, -.235, 1.4), (x + w - .07, -.21, 1.52), bevel=0, tint="#1d1e1f")
            for j in range(3):
                box(m, "led", (x + .08 + .07 * j, -.215, 1.05 + h), (x + .1 + .07 * j, -.212, 1.07 + h), bevel=0, hide="f", tint=("#b3261e", "#1f9a3c", "#c98a1c")[(j + k) % 3])
            for j in range(3):
                tube(m, "rubber", [(x + .12 + .12 * j, -.08, 1.15 + h), (x + .12 + .12 * j, -.08, 2.9), (x + .2 + .12 * j, -.1, 3.3)], .02, 7, tint="black")
        signs_more.notice(m, "danger", 5.65, 2.55, .32, "plate", rust=.5), rod(m, "gloss", (7.05, -.06, 2.35), (7.05, 0, 2.35), .15, 20, tint="#e6e8e2")
        m.quads("dark", [[(7.042, -.063, 2.34), (7.058, -.063, 2.34), (7.055, -.063, 2.45), (7.045, -.063, 2.45)], [(7.05, -.063, 2.342), (7.13, -.063, 2.3), (7.135, -.063, 2.31), (7.05, -.063, 2.358)]])


def stores(m):
    """Shelves of bottles and bags by the front wall, sacks of earth, pots in towers, a barrow."""
    with m.along((-12, 9), (12, 9)), m.at(0, -.02):          # x = x + 12
        for z in own.bookcase(m, 1.3, 3.5, .0, 1.9, .42, 5, "steel", "#8d989a"):
            glimpses.row(m, 1.36, 3.42, -.2, z + .002, m.pick((("bottle", "jar"), ("carton",), ("jar",), ("binder", "carton"))), .26, 6, plain=True)
        for k in range(9):
            with m.at(4.4 + .78 * (k % 3) + .2 * (k // 3 % 2), -.5, .2 * (k // 3)):
                cloth.cushion(m, 0, 0, 0, .74, .5, .22, "plain", ("#e6e0cc", "#3f6f5a", "#d9a95a")[k % 3 - 1], soft=.35, pinch=.02, turn=m.rnd(-5, 5))
    for k in range(4):
        for j in range(6):
            lathe(m, "rubber", [(.1, 0), (.13, .2), (.135, .2), (.135, .23), (.12, .23), (.1, .03)], -4.9 + .3 * (k % 2), 7.9 + .3 * (k // 2), .035 * j, 10, tint="#2f3133")
    wheels.wheelbarrow(m, 9.95, 7.9, 0, 140, "#3f6a5c", plain=True)
    with m.at(-10.7, 8.3):
        for k in range(3):
            carton(m, .1 * (k % 2), 0, .34 * k, .27, .22, .335, m.rnd(-6, 6), 1)


def night_corner(m):
    """A sofa with its springs gone, a crate, a heater, a blanket: somebody has to listen for the pump."""
    with m.at(-7.2, 5.4, 0, turn=180):
        couch(m)
    household.crate(m, -7.3, 4.05, 0, 4), lamps.hurricane(m, -7.5, 4.05, .345, 0, "red"), glimpses.cups(m, -7.1, 4.1, .345, .09, 7)
    cloth.dropped(m, -7.2, 4.3, .006, 2.2, 1.6, "ragrug", None, 3, .03)
    household_more.guitar(m, -6.0, 5.9, 0, 205, 12)


def couch(m):
    """Brown cloth, one cushion missing on the left, a plank under the right."""
    box(m, "teak", (-.95, -.38, .1), (.95, .4, .27), bevel=.01, hide="b", tint="#7a5a42")
    for s in (-1, 1):
        cloth.cushion(m, s * .87, 0, .2, .22, .8, .42, "plain", "#8a5a3c", soft=.3, pinch=0), cloth.cushion(m, s * .39, -.26, .47, .76, .6, .2, "plain", "#8a5a3c", soft=.3, pinch=.01, turn=180, tip=70)
        for y in (-.3, .32):
            box(m, "teak", (s * .85 - .03, y - .03, 0), (s * .85 + .03, y + .03, .1), bevel=0, hide="tb", tint="#5a4232")
    cloth.cushion(m, .39, .06, .26, .76, .7, .2, "plain", "#96663f", soft=.25, pinch=0, turn=2), cloth.cushion(m, -.39, .06, .26, .76, .7, .17, "burlap", "#b9a581", soft=.3, pinch=.02, turn=-3)
    cloth.cushion(m, -.6, .05, .44, .46, .4, .14, "plain", "#3f7f9a", tip=30, turn=190), cloth.towel(m, .5, .05, .47, 0, .7, .45, .3, .08, tint="#c9573f", second="#e6dcc0")


def harvest(m):
    """What is on its way: a trolley with young plants, totes, overalls on a rail, flat cartons, a hose, the mother of them all in her tub."""
    with m.at(-6., 1.6, 0, turn=8):
        box(m, "steel", (-.32, -.5, .3), (.32, .5, .33), bevel=0, tint="#b9bfc0"), box(m, "steel", (-.32, -.5, .82), (.32, .5, .85), bevel=0, tint="#b9bfc0")
        for x in (-.3, .3):
            for y in (-.48, .48):
                rod(m, "steel", (x, y, .08), (x, y, 1.0), .014, 6, tint="silver"), rod(m, "rubber", (x - .015, y, .05), (x + .015, y, .05), .05, 10)
        for x in (-.16, .16):
            for y in (-.36, -.12, .12, .36):
                market.seedling(m, x, y, .85, .42, .13, "#3b3d3f")
    for k, (x, y) in enumerate(((-9.9, 4.6), (-9.9, 5.35), (-9.95, 6.1))):
        marine_more.fishbox(m, x, y, 0, .65, .5, .32, 90 + 4 * k, ("#3f7f9a", "#e6e8e2", "#3f8f6a")[k])
    trades.clothes_rail(m, -6.25, -8.45, 0, 0, 1.3, "shirt", ("#e6e8e2", "#3f6f8a", "#e6e8e2", "#c9743c"))
    for k in range(7):
        with m.at(-5.0, -8.72 + .035 * k, 0, lean=0):
            box(m, "smooth", (-.3, 0, 0), (.45, .012, 1.1 - .03 * k), bevel=0, tint="#b08a5c", vary=.05)
    marine_more.coil(m, -5.9, 7.2, 0, .3, 4, 2, .016, "#3f8f5a")
    with m.at(-11.1, -2.9):
        gardens.potted(m, "areca", "barrel", .8)


def nursery(m):
    """Where the cuttings root: a rack of three shelves, each with its own strip of light and two trays of seedlings under clear lids, and a stool to sit by them."""
    with m.at(-8.3, 1.95):
        for x in (-.95, .95):
            for y in (-.28, .28):
                rod(m, "steel", (x, y, 0), (x, y, 1.9), .016, 6, tint="silver")
        for y in (-.28, .28):
            box(m, "steel", (-.95, y - .012, 1.87), (.95, y + .012, 1.9), bevel=0, tint="#b9bfc0")
        for k, z in enumerate((.3, .85, 1.4)):
            box(m, "steel", (-.97, -.3, z), (.97, .3, z + .025), bevel=0, tint="#b9bfc0")
            box(m, "steel", (-.9, -.05, z + .48), (.9, .05, z + .51), bevel=0, tint="#e6e9e6"), box(m, "led", (-.88, -.04, z + .472), (.88, .04, z + .479), bevel=0, hide="t", tint="#d9a8c9" if k else "#d9c39a")
            for x in (-.47, .47):
                box(m, "plastic", (x - .42, -.25, z + .025), (x + .42, .25, z + .08), bevel=0, hide="b", tint="#26282a")
                for j in range(8):
                    market.seedling(m, x - .32 + .21 * (j % 4), -.12 + .24 * (j // 4), z + .07, .16 + .04 * k, .035, "#3b3d3f")
    made.stool(m, -6.9, 2.5, tint="#3a5f6b"), household.pail(m, -9.55, 1.75, 0, 0, "#3f7f9a")


def notices(m):
    """What somebody wrote for the others, and somebody else for himself."""
    with m.along((-12, 9), (12, 9)):
        signs_more.posted(m, 6.3, 1.8, 1.7, 1.1, 4)
    with m.along((-12, -9), (-12, 9)):
        signs_more.notice(m, "danger", 10.8, 1.5, .3, "plate", rust=.3)
