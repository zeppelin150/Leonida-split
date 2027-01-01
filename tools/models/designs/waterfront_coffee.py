"""Café con Conch, twice: a window to drink coffee at, standing up.

01  Mirta and Chucho have had theirs for forty years: round corners, painted tiles, chrome kept bright, a mug on its hook for every regular, and a cup on the roof
    whose steam is a neon tube.
02  Their nephew's: a hut of planks on skids, swings where others have stools, and a paper cup on the roof that somebody must have knocked over.

The counter is 1.13 high with its front edge at y = 1.2, whoever serves stands at 0, -.2, and the people who wait come as near as y = 2.3, all as in kit_waterfront.py.
"""
import math

import numpy as np

from parts import fittings, household, lamps, rooftop, rooms, walls
from parts.doors import Door
from parts.wear import band, stain
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, rod, sweep, tube

from .waterfront import ENDS, inner_door, napkins, rounded_front, shaker, skirt, solid_words, stool, street, striped, words
from .waterfront_cups import cup, lever_machine, menu_boards, pastry_case, tins
from .waterfront_hut import hut

TOP, HEAD, ROOF = 1.13, 2.5, 2.66          # the counter; the underside of the roof; its top
DOOR = (.15, .05, .95, 2.1)          # in the back wall, counted from its left end as seen from behind


@model("cayo_coffee_stand_{:02d}", (1, 2), dirt=.8)
def coffee_stand(m, n):
    (ventanita, hut)[n - 1](m)


# 01 -----------------------------------------------------------------------------------------------------------

def ventanita(m):
    """Round corners, painted tiles, chrome."""
    green, butter = "#2f6f57", "#ecd9a0"
    plan = rounded_front(1.7, -1.3, .92, .5)
    _tiled_base(m, plan, green)
    _walls(m, butter, green)
    _round_roof(m, green)
    _counter(m)
    _on_it(m, green)
    _for_coffee(m, green)
    _steaming_cup(m, green)
    _inside(m, green)
    _behind(m)
    for x, tint in ((1.42, "#b23a2c"), (.98, "#b23a2c"), (-1.2, "#b23a2c")):
        stool(m, x, 1.63, .0, .76, tint)


def _tiled_base(m, plan, green):
    """A kerb of dark stone, cream tiles, a painted band, a green moulding, and chrome along the top as on a diner."""
    # the line starts at one side of the back door and ends at the other, so that the tiles don't run across it
    plan = [(DOOR[2] - 1.7, -1.3), *plan, (DOOR[0] - 1.7, -1.3)]
    kerb = [(DOOR[2] - 1.66, -1.3), *plan[1:-1], (DOOR[0] - 1.75, -1.3)]
    look = dict(closed=False)
    skirt(m, "stone", kerb, -.3, .12, out=.03, tint="#4c5a55", **look)
    sweep(m, "stone", [(.03, .12), (0, .135)], [(x, y, 0) for x, y in kerb], closed=False, smooth=True, ring_closed=False, tint="#5b6a64")
    skirt(m, "tiles", plan, .13, .62, tint="#efe4c6", **look)
    skirt(m, "azulejoband", plan, .62, .9, out=.004, **look)
    for z in (.615, .905):
        sweep(m, "gloss", [(0, z - .016), (.016, z - .012), (.016, z + .012), (0, z + .016)], [(x, y, 0) for x, y in kerb], closed=False, smooth=True, ring_closed=False, tint=green)
    skirt(m, "tiles", plan, .92, 1.06, tint="#efe4c6", **look)
    floor(m, "terrazzo", [(1.66, -1.27), (1.66, .5), (1.4, .86), (-1.4, .86), (-1.66, .5), (-1.66, -1.27)], .05)
    skirt(m, "smooth", [(x * .97, max(y * .96, -1.27)) for x, y in plan][::-1], .05, 1.07, tint="#cfc39c")


def _walls(m, butter, green):
    """The back with its door, half of either side, and the chrome posts that carry the front."""
    back = [(0, 1.05), (3.4, 1.05), (3.4, HEAD), (0, HEAD)]
    with m.along((-1.7, -1.3), (1.7, -1.3)):
        walls.render(m, back, [DOOR], tint=butter, age=.35)
        with m.at(.55, 0, .05):
            Door(.8, 2.05, "plank", green).draw(m)
        band(m, "streaks", 0, 3.4, HEAD, .5, .55, holes=[DOOR])
    for s in ENDS:
        a, b = ((1.7, -1.3), (1.7, -.45)) if s > 0 else ((-1.7, -.45), (-1.7, -1.3))
        with m.along(a, b):
            walls.render(m, [(0, 1.05), (.85, 1.05), (.85, HEAD), (0, HEAD)], tint=butter, age=.3)
            if s < 0:
                _regulars(m, green)
        with m.along(b, a):
            panel(m, "smooth", [(0, 1.05), (.85, 1.05), (.85, HEAD), (0, HEAD)], y=-.1, tint="#d9c894")
        box(m, "gloss", (s * 1.65 - .055, -.46, 1.05), (s * 1.65 + .055, -.4, HEAD), bevel=.008, hide="tb", tint=green)
        rod(m, "chrome", (s * 1.42, .68, TOP), (s * 1.42, .68, HEAD), .03, 10, end="none", tint="silver")
    with m.along((1.7, -1.2), (-1.7, -1.2)):
        panel(m, "smooth", [(0, .05), (3.4, .05), (3.4, HEAD), (0, HEAD)], tint="#dccb98")
    floor(m, "smooth", [(1.69, -1.29), (1.69, .9), (-1.69, .9), (-1.69, -1.29)], HEAD - .002, flip=True, tint="#e9e2cb")


def _regulars(m, green):
    """Outside on the blind half of the wall: a board of hooks, and on every hook the mug of somebody who comes each morning."""
    box(m, "gloss", (.06, -.022, 1.22), (.79, 0, 2.2), bevel=.006, hide="f", tint=green)
    words(m, "LOS DE SIEMPRE", "plain", (.6, .07), .425, 2.13, "#f0dfae", -.0235)
    for j in range(4):
        for k in range(4):
            x, z = .15 + k * .183, 1.98 - j * .215
            rod(m, "brass", (x, -.02, z), (x, -.05, z + .012), .004, 4, tint="gold")
            if (j, k) not in ((1, 2), (3, 0)):
                with m.at(x, -.075, z - .1, lean=m.rnd(-8, 8)):
                    paint = m.pick(("#c43d2e", "#f1ead8", "#e5b33b", "#3a78a8", "#e9e2cf", "#5d9c8c", "#e38a8a"))
                    lathe(m, "gloss", [(0, 0), (.034, .002), (.037, .01), (.037, .085), (.032, .083), (.032, .02), (0, .018)], seg=9, limit=50, tint=paint)
                    tube(m, "gloss", [(0, .036, .07), (0, .062, .07), (0, .062, .025), (0, .036, .02)], .005, 4, end="none", tint=paint)


def _round_roof(m, green):
    """A slab with the same round corners, two chrome lines along its edge, and the awning under it."""
    plan = [(1.98, -1.6), *rounded_front(1.98, -1.6, 1.2, .55)[1:-1], (-1.98, -1.6)]
    path = [(x, y, 0) for x, y in plan]
    edge = [(-.03, HEAD), (0, HEAD), (0, HEAD + .04), (.014, HEAD + .045), (.014, HEAD + .065), (0, HEAD + .07), (0, HEAD + .1), (.014, HEAD + .105), (.014, HEAD + .125), (0, HEAD + .13), (0, ROOF + .04), (-.06, ROOF + .04), (-.06, ROOF - .01)]
    sweep(m, "gloss", edge, path, closed=True, smooth=True, ring_closed=False, tint=green)
    floor(m, "membrane", plan, ROOF - .008, tint="#d7d3c5", cut=.6), floor(m, "smooth", plan, HEAD + .003, flip=True, tint="#e9e2cb")
    with m.at(-1.2, -1.0, ROOF - .008):
        rooftop.vent(m, .32, .05, on="tar")
    with m.at(-.2, -1.05, ROOF - .008):
        rooftop.stack(m, "mushroom", .42, .13, on="tar")
    with m.at(.3, -.4, ROOF - .007):
        rooftop.puddle(m, 0, 0, 0, 1.1, .6)
    striped(m, -1.9, 1.9, (1.17, 2.6), (2.16, 2.2), 11, (green, "#f0e9d6"), drop=.17)
    for x in (-1.88, 1.88):
        tube(m, "chrome", [(x, 1.18, 2.58), (x, 2.15, 2.19)], .012, 6, tint="silver"), rod(m, "chrome", (x, 2.15, 2.19), (x, 1.2, 2.16), .01, 6, tint="silver")
    rod(m, "chrome", (-1.9, 2.15, 2.19), (1.9, 2.15, 2.19), .012, 6, tint="silver")
    with street(m, 1.16), m.at(0, 0, ROOF + .03):
        solid_words(m, "Café con", "script", (1.35, .34), .05, .46, "#b23a2c", "#6d231b", .04)
        solid_words(m, "CONCH", "motel", (1.9, .28), .42, .15, "#f0dfae", green, .06)
        for z in (.06, .24):
            beam(m, "iron", (-.5, .012, z), (1.34, .012, z), .02, .02, bevel=0, tint="charcoal")
        for x in (-.4, .42, 1.24):
            beam(m, "iron", (x, .03, -.03), (x, .03, .25), .02, .02, bevel=0, tint="charcoal"), beam(m, "iron", (x, .03, .24), (x, .35, -.035), .015, .015, bevel=0, tint="charcoal")


def _counter(m):
    """Terrazzo with a chrome nosing, as deep as an elbow."""
    plan = rounded_front(1.9, -.44, 1.2, .55)
    path = [(x, y, 0) for x, y in plan]
    sweep(m, "chrome", [(-.03, TOP - .08), (0, TOP - .075), (.006, TOP - .055), (.006, TOP - .025), (0, TOP - .005), (-.025, TOP)], path, smooth=True, ring_closed=False, tint="silver")
    inner = [(1.3, -.44), *[(x * .69, y - .62) for x, y in plan[1:-1]], (-1.3, -.44)]
    ring = [[(*p, TOP - .002) for p in plan], [(*p, TOP - .002) for p in inner]]
    m.grid("terrazzo", ring, uv=np.array(ring)[..., :2], tint="#f1e6d4")
    m.grid("smooth", [[(x, y, TOP - .075) for x, y in q] for q in (inner, plan)], tint="#8d8a7c")
    sweep(m, "varnish", [(0, TOP - .075), (0, TOP - .002)], [(x, y, 0) for x, y in inner[::-1]], smooth=True, ring_closed=False)


def _on_it(m, green):
    for s in ENDS:
        box(m, "varnish", (s * 1.6 - .29, -.445, TOP - .075), (s * 1.6 + .29, -.43, TOP - .004), bevel=0, hide="f")
    lever_machine(m, 1.0, .78, TOP, "#a33227")
    pastry_case(m, -.95, .82, TOP, .78)
    shaker(m, .38, 1.0, TOP), napkins(m, -.36, 1.0, TOP), shaker(m, -1.52, .85, TOP)


def _for_coffee(m, green):
    for x, y in ((.2, 1.02), (.05, .98), (-.15, .95)):
        cup(m, x, y, TOP, small=True, band_=green)
    lathe(m, "chrome", [(.1, 0), (.105, .006), (0, .008)], .1, .97, TOP, 14, limit=60, tint="silver")
    lathe(m, "smooth", [(.03, 0), (.04, .16)], .02, .72, TOP, 9, tint="#f1ead8"), lathe(m, "smooth", [(.03, .03), (.04, .2), (.036, .2), (0, .19)], .02, .72, TOP, 9, limit=60, tint="#f1ead8")
    lathe(m, "glass", [(.06, 0), (.07, .02), (.07, .15), (.05, .17), (.055, .185)], -.45, .78, TOP, 9, limit=60, tint="#dfe8e4", fade=.35)          # the jar for tips
    lathe(m, "smooth", [(.055, .01), (.05, .07), (0, .08)], -.45, .78, TOP, 7, limit=90, tint="#9fb08c")


def _steaming_cup(m, green):
    """On the roof: a cafecito as big as a barrel on its saucer, a spoon beside it, and three curls of steam that light up at dusk."""
    with m.at(1.12, .42, ROOF + .0, turn=-35):
        for a in (0, 120, 240):
            with m.at(turn=a):
                beam(m, "iron", (.3, 0, -.02), (.3, 0, .05), .05, .02, bevel=0, tint="charcoal")
        lathe(m, "gloss", [(0, .04), (.3, .04), (.46, .075), (.56, .11), (.575, .125), (.56, .13), (.45, .1), (.3, .075), (0, .07)], seg=26, limit=40, tint="#f3eddd")
        lathe(m, "gloss", [(.555, .1315), (.5, .1165)], seg=26, tint=green)
        bowl = [(.2, .075), (.215, .1), (.25, .14), (.34, .25), (.39, .38), (.405, .5), (.405, .52), (.385, .52), (.375, .47)]
        lathe(m, "gloss", bowl, seg=26, limit=42, tint="#f3eddd")
        lathe(m, "gloss", [(.3935, .395), (.403, .47)], seg=26, tint=green), lathe(m, "gloss", [(.3724, .33), (.3878, .37)], seg=26, tint="#b23a2c")
        lathe(m, "gloss", [(.38, .47), (.3, .474), (0, .476)], seg=20, limit=60, tint="#4a2716"), lathe(m, "gloss", [(.36, .476), (.24, .479), (.2, .478)], seg=20, limit=60, tint="#b07a3c")
        t = np.linspace(-2.2, 1.5, 12)
        tube(m, "gloss", np.stack([.36 + .2 * np.cos(t), 0 * t, .3 + .15 * np.sin(t)], -1), .032, 8, end="none", tint="#f3eddd")
        tube(m, "chrome", [(-.1, -.44, .135), (-.3, -.42, .14), (-.5, -.36, .19)], .014, 6, tint="silver")
    for x, y, high, s in ((1.0, .4, .3, 1), (1.14, .46, .42, -1), (1.28, .42, .3, 1)):
        u = np.linspace(0, 1, 11)
        line = np.stack([x + s * .045 * np.sin(u * 2.2 * math.pi), 0 * u + y, ROOF + .5 + high * u], -1)
        tube(m, "neon_white" if s < 0 else "led", line, .013, 6, tint=None if s < 0 else "#ffe9cf")


def _inside(m, green):
    """The shelf behind them: tins, cups, a radio, the menu, and a lamp at each end."""
    with m.along((1.64, -1.2), (-1.64, -1.2)):
        box(m, "varnish", (.05, -.42, .9), (2.27, -.0, .94), bevel=.005, hide="f", cut=.8)
        box(m, "gloss", (.05, -.4, .05), (2.25, -.01, .9), bevel=0, hide="fbt", tint=green)
        for k in range(1, 4):
            box(m, "gloss", (.05 + k * .53 - .006, -.404, .1), (.05 + k * .53 + .006, -.399, .88), bevel=0, hide="f", tint="#21503f")
        for z in (1.5, 1.84, 2.16):
            box(m, "varnish", (.1, -.24, z), (1.02, 0, z + .025), bevel=.003, hide="f")
        tins(m, .12, 1.0, -.12, 1.525, ("#a33227", green, "gold")), rooms.row(m, .15, .98, -.12, 1.865, ("cups",), .2, plain=True)
        rooms.row(m, .14, 1.0, -.12, 2.185, ("bottle", "jar"), .24, plain=True)
        with m.at(0, 0, .05):
            inner_door(m, 2.8, .78, 2.03, green, "#efe4c6", "#b9503a")
        menu_boards(m, 1.63, 2.42, .96, .165, ("#f0e3bd", green), (green, "#f0e3bd"))
        box(m, "chrome", (.3, -.34, .94), (.52, -.1, 1.34), bevel=.02, tint="silver"), lathe(m, "glass", [(.1, 0), (.06, -.12), (.1, .0)], .41, -.22, 1.46, 8, tint="#c9b28a", fade=.5)
        lathe(m, "bare", [(.06, 1.35), (.095, 1.47), (0, 1.48)], .41, -.22, 0, 8, limit=60, tint="#5a3318")
        with m.at(1.95, -.22, .94):
            box(m, "varnish", (-.16, -.07, 0), (.16, .07, .2), bevel=.012), box(m, "canvas", (-.14, -.074, .02), (.03, -.07, .18), bevel=0, hide="f", tint="tan")
            lathe(m, "chrome", [(.03, 0), (.03, .01), (0, .012)], .09, .0, .0, 8, tint="gold")
            rod(m, "chrome", (.13, 0, .19), (.2, 0, .5), .003, 4, tint="silver")
    for x in (-.85, .85):
        lamps.globe(m, x, .25, HEAD - .2, .11, 0, .2)
    lamps.tube_light(m, 0, 1.0, HEAD, 1.6, plain=True, lights=False)


def _behind(m):
    """What the kiosk lives on: the meter, water, a gas bottle, the mop, and a crate for a seat in the slack hour."""
    with m.along((-1.7, -1.3), (1.7, -1.3)):
        fittings.meter(m, 2.95, 0, 1.62, top=2.45, age=.5, plain=True, head=False)
        fittings.tap_and_hose(m, 2.1, 0, .5, side=.35, hook=.95, plain=True)
        lamps.bulkhead(m, .55, 0, 2.32, cage=False, plain=True)
        household.broom(m, 1.3, -.05, 0, tint="red")
        words(m, "CAFÉ", "slab", (.92, .36), 2.05, 2.02, "#2f6f57", -.004, "wallpaint"), words(m, "colado a mano", "script", (.95, .17), 2.05, 1.7, "#a33227", -.004, "wallpaint")
        words(m, "VUELVO EN 5", "marker", (.42, .09), .55, 1.55, "#f0e3bd", -.03)
        for z in (.35, .75):
            stain(m, "mud", 1.9, z, .5, .3, .4)
    household.plastic_crate(m, -.1, -1.55, 0, 6, "#a33227")


