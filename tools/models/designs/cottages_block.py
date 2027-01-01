"""The cottage of concrete blocks: a box with a flat roof, and a stair up the side to the floor that is still to come."""
import math

import numpy as np

from parts import fittings, furniture, gardens, porch, props, rooftop, screens, walls, wear, windows
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, panel, rod, tube

from .cottages import FLOOR, FRONT, LOW, cooler
from .cottages_frame import strew
from .cottages_green import growing
from .cottages_things import cat_flap, gas, meter, painted_board, starter, tap
from .cottages_yards import clothesline, sandheap

PEACH, DADO = "#f1c7a4", "#4fb0aa"
LIP = .02                    # how far the slab stands out over the wall by the stair: as much as its edge is rounded, or one could look in under it


@model("sol_clapboard_cottage_{:02d}", (6,), dirt=1.)
def blockhouse(m, n):
    """A builder's own house. It sells ice, and from the evening chair on its roof he can see over the whole street."""
    x0, x1, back, top = -3.5, 2.55, -3.1, 3.05                # the stair takes the rest of the lot
    bars = dict(case="band", trim="white", extra=windows.bars("white"))
    blockwall(m, (x1, FRONT), (x0, FRONT), [(1.05, .8, Window(1.3, 1.2, "slider", **bars)), (3.45, 0, Door(.95, 2.1, "panel", DADO, case="band")), (5.42, .8, Window(.8, 1.2, "jalousie", **bars))],
              screens_=(2.18, 4.07), high=top)
    blockwall(m, (x0, FRONT), (x0, back), [(1.5, .8, Window(1.1, 1.2, "jalousie", **bars)), (4.5, .8, Window(1.1, 1.2, "slider", case="band", extra=cooler))], high=top)
    blockwall(m, (x0, back), (x1, back), [(1.2, 1.1, Window(.6, .7, "jalousie", case="band")), (2.75, 0, Door(.85, 2., "flush", "white", case="band")), (4.7, .9, Window(1.2, 1., "slider", **bars))], high=top)
    blockwall(m, (x1, back), (x1, FRONT), high=top)
    box(m, "cement", (x0 - .28, back - .28, top), (x1 + LIP, FRONT + 1.38, top + .2), bevel=LIP, tint="#d9d4c8")
    with m.along((x1, FRONT + 1.38), (x0 - .28, FRONT + 1.38)):
        wear.band(m, "streaks", 0, x1 - x0 + .28, top + .2, .2, .9)
    stair(m, x1, top + .2)
    ice_porch(m, x0, x1, top)
    upstairs(m, x0, x1, back, top + .2)
    service(m, x0, x1, back, top)


def blockwall(m, a, b, things=(), screens_=(), high=3.05, dado=1.42):
    """Painted block from the ground to high, its lower part in a second colour that hides the splashes. screens_: where pierced blocks let air into the hall."""
    wide = math.dist(a, b)
    with m.along(a, b):
        slots = [(x, FLOOR, x + .6, FLOOR + 2.1) for x in screens_]
        holes = [u.hole(x, FLOOR + up) for x, up, u in things] + slots
        panel(m, "block", [(0, LOW), (wide, LOW), (wide, dado), (0, dado)], holes, 0, .7, tint=DADO), panel(m, "block", [(0, dado), (wide, dado), (wide, high), (0, high)], holes, 0, .7, tint=PEACH)
        wear.patches(m, "spall", 0, wide, 0, 1.3, .22, holes=holes, low=.5, big=1.), wear.patches(m, "chips", 0, wide, dado, high, .2, holes=holes)
        wear.band(m, "splash", 0, wide, 0, .6, .8, holes=holes), wear.band(m, "streaks", 0, wide, high, 1.1, .5, holes=holes)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        for x, z, u, v in slots:
            walls.reveals(m, [(x - .004, z - .004, u + .004, v + .004)], .2, "block", DADO), m.quads("dark", [[(x - .006, .2, z - .006), (u + .006, .2, z - .006), (u + .006, .2, v + .006), (x - .006, .2, v + .006)]], tint="black")
            screens.breeze(m, .6, 2.1, x, z, "leaves", .3, .1, .03, PEACH, back=False, plain=True)


def stair(m, x, top, wide=.85, foot=2.7, going=.25):
    """Concrete steps along the side wall up to the roof, closed below, with a rail of welded pipe and what he sells painted on its flank."""
    n = round(top / .19)
    end, rise = foot - n * going, top / n
    for k in range(n):
        box(m, "cement", (x + LIP * (k == n - 1), foot - (k + 1) * going - .02, k * rise - .06), (x + wide + .03, foot - k * going, (k + 1) * rise), bevel=.008, hide="bl", tint="#d6d1c4")
    box(m, "cement", (x + LIP, end - .9, top - .16), (x + wide + .03, end - .02, top), bevel=.01, tint="#d6d1c4")
    out, long = x + wide, foot - end + .9
    with m.along((out, end - .9), (out, foot)):
        shape = [(0, LOW), (long, LOW), (long, 0), (.9, top - .1), (0, top - .1)]
        panel(m, "block", shape, (), 0, .8, tint=PEACH), wear.band(m, "splash", 0, long, 0, .6, .8), wear.patches(m, "spall", .1, 2.4, .1, 1.4, .3, low=.4, big=1.)
        letters.flat(m, "paint", [("red", letters.moved(letters.lay("HIELO", "heavy", fit=(2., .62)), 1.3, 1.72)), (DADO, letters.moved(letters.lay("Y CARNADA", "marker", fit=(2.3, .34)), 1.5, 1.14))], y=-.004)
    with m.along((x, end - .9), (x + wide, end - .9)):
        panel(m, "block", walls.slab(wide, top - .16 - LOW, LOW), (), 0, .8, tint=PEACH), wear.band(m, "splash", 0, wide, 0, .6, .8)
    line = [(out - .05, foot - .12, rise), (out - .05, end, top), (out - .05, end - .85, top)]
    tube(m, "steel", [np.add(p, (0, 0, .9)) for p in line], .022, 6, tint=DADO), tube(m, "steel", [np.add(p, (0, 0, .45)) for p in line], .016, 5, tint=DADO)
    for t in (0, .25, .5, .75, 1, 1.2):
        p = np.array(line[0]) + (np.subtract(line[1], line[0]) * t if t <= 1 else np.subtract(line[2], line[0]))
        rod(m, "steel", p - (0, 0, .05), p + (0, 0, .9), .02, 6, tint=DADO)


def ice_porch(m, x0, x1, top, edge=4.4):
    """A slab on square columns, closed in with pierced blocks. The box that the ice is sold from stands by the door."""
    for a, b, y in ((x0, -1.56, edge), (-.24, x1, edge), (-1.56, -.24, 3.66)):
        box(m, "cement", (a, FRONT, FLOOR - .16), (b, y, FLOOR), bevel=.01, tint="#d9d4c8")
        box(m, "block", (a + .03, FRONT, LOW), (b - .03, y - .04, FLOOR - .15), bevel=0, hide="tbk", tint=DADO)
    porch.steps(m, 1.3, .68, -.9, 3.66, FLOOR - .68, stuff="cement", solid=True)
    for x in (x1 - .17, -.07, -1.73, x0 + .17):
        porch.pier(m, x, edge - .17, FLOOR, 1.42, .32, "block", DADO, cap=False), porch.pier(m, x, edge - .17, 1.41, top, .3, "block", PEACH, cap=False)
    for a, b in ((x1 - .34, .09), (-1.89, x0 + .34)):
        with m.along((a, edge - .1), (b, edge - .1)):
            screens.breeze(m, a - b, .6, 0, FLOOR, "squares", .3, .12, 0, "white")
            box(m, "cement", (0, -.03, FLOOR + .6), (a - b, .15, FLOOR + .67), bevel=.008, tint="#d9d4c8")
    for x, plant in ((2., "geranium"), (.45, "periwinkle"), (-2.9, "geranium")):
        with m.at(x, edge - .16, FLOOR + .67):
            gardens.potted(m, plant, wide=.2, high=.17, plain=True)
    with m.along((x1, edge - .1), (x0, edge - .1)):
        painted_board(m, "HIELO", .8, .3, 1.35, FLOOR + .33, -.03, tint="cream", ink="red", font="marker", lean=-3)
    furniture.cool_box(m, .35, 3.45, FLOOR, w=.75, turn=0, tint="white", lid="royal")
    props.prop(m, "chair_plastic", 1.6, 3.55, FLOOR, 170, tint="white"), strew(m, ("bucket", -2.1, 3.4, 0), ("crate_plastic", -2.9, 3.45, 8))
    with m.along((x1, edge - .02), (x0, edge - .02)):
        fittings.house_number(m, 4.28, 0, 1.95, "70", .1, kind="tile")          # as wide as its column
    with m.along((x1, FRONT), (x0, FRONT)):
        fittings.tube_light(m, 2.9, -.1, 2.95, .9)
    fittings.string_lights(m, [(x1 - .2, edge - .36, top - .1), (-.1, edge - .36, top - .1), (x0 + .2, edge - .36, top - .1)], sag=.16, gap=.45, plain=True)
    with m.at(x0 - .32, 3.55):          # the other corner is where the stair begins
        gardens.potted(m, "areca", "barrel", wide=.5, high=.5, plain=True)


def upstairs(m, x0, x1, back, z):
    """The roof: columns begun and left, blocks waiting, the tank, the washing between two of the bars, and a chair that looks down the street."""
    for x in (x0 + .2, -.5, x1 - .2):
        for y in (FRONT - .1, back + .2):
            starter(m, x, y, z, m.rnd(.3, .5), m.rnd(.6, .95))
    for x, y, tall in ((1.4, -1.9, 3), (1.4, -2.35, 2), (.95, -1.9, 1)):
        for j in range(tall):
            box(m, "cinder", (x - .2, y - .1, z + .19 * j), (x + .2, y + .1, z + .19 * (j + 1) - .008), bevel=.006)
    with m.at(-2.35, -1.7, z, turn=8):
        rooftop.tank(m, "poly", r=.5, h=1., stand=.35, tint="#3b4347")
    clothesline(m, (-.5, back + .2, z + 1.05), (-.5, FRONT - .1, z + 1.05), (("shirt", "tee", "coral"), ("sheet", "flowers", None), ("trousers", "jeans", "navy"), ("towel", "plain", "yellow"), ("shirt", "aloha", "teal")), .16, (False, False))
    props.prop(m, "chair_plastic", -2.2, 2.1, z, 25, tint="coral"), strew(m, ("sack_cement", .6, -2.4, 15), ("bucket", .5, -1.6, 0), z=z)
    furniture.umbrella(m, -2.75, 1.75, z, r=1.05, high=2.05, tints=("butter", "coral"), lean=9, turn=20, plain=True)
    with m.at(1.9, 1.2, z):
        rooftop.dish(m, aim=-30, on="tar")
    wear_spots = ((1.1, .6, 1.4), (-2.4, .3, 1.6), (-1.4, -1.9, 1.1))
    for x, y, size in wear_spots:
        rooftop.puddle(m, x, y, z + .003, size, size * .6, wet=False)


def service(m, x0, x1, back, top):
    """Behind: the kitchen door on its concrete step, the pipe from the roof, the tap, the gas and the meter."""
    box(m, "cement", (-1.3, back - .95, LOW), (-.15, back, FLOOR), bevel=.01, tint="#d6d1c4")
    porch.steps(m, .9, .68, -1.3, back - .48, FLOOR - .68, turn=90, stuff="cement", solid=True)
    with m.along((x0, back), (x1, back)):
        tube(m, "plastic", [(.2, -.34, top + .1), (.2, -.07, top - .25), (.2, -.06, .3), (.2, -.25, .06)], .045, 7, tint="chalk")
        tap(m, 4.05, z=1.15, hose="royal"), cat_flap(m, 2.1, FLOOR + .05), gas(m, 5.35, n=2)
    with m.along((x0, FRONT), (x0, back)):
        meter(m, 3., 1.6, top=2.9)
    with m.along((x0, back), (x1, back)):
        box(m, "cement", (3.3, -.52, .55), (4.3, 0, .9), bevel=.012, hide="b", tint="#d6d1c4"), box(m, "dark", (3.4, -.44, .895), (3.95, -.1, .902), bevel=0, hide="b", tint="charcoal")
        for x in (3.36, 4.16):          # where the washing is done: a trough on two slabs
            box(m, "cement", (x, -.46, -.1), (x + .09, 0, .56), bevel=0, hide="bt", tint="#d6d1c4")
    growing(m, ("fanpalm", x0 + .55, back - .75, 1., 1.5))
    what_is_left(m, x0, x1, back)


def what_is_left(m, x0, x1, back):
    """What the next floor is to be made of: sand behind the stair, and along the shady side blocks and a bundle of steel, which have been there so long that
    something grows over them."""
    sandheap(m, x1 + .55, back - .5, 1.5, .48), strew(m, ("spade", x1 + .2, back - .45, 200), ("bucket", x1 - .35, back - .85, 0), z=0)
    for k, (y, tall) in enumerate(((1.35, 3), (.93, 3), (.51, 2), (-1.75, 1), (.07, 1))):
        for j in range(tall):
            with m.at(x0 - .24 - .02 * (j % 2), y + .02 * (-1) ** j, .19 * j - .02, turn=90 + 3 * (-1) ** (j + k)):
                box(m, "cinder", (-.2, -.1, 0), (.2, .1, .185), bevel=.006)
    for k in range(6):
        x = x0 - .16 - .035 * (k % 4)
        beam(m, "rust", (x, .55 + .06 * k, .19 + .026 * (k // 4)), (x - .02, -2.6 + .09 * (k * 5 % 7), .19 + .026 * (k // 4)), .022, .022, bevel=0)
    growing(m, ("wild", x0 - .34, -.7, 1.3, .75, .6))
