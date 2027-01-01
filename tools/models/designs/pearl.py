"""The pearl divers' houses of Isla Rosa, each on posts over the place where the oysters are opened. This file holds the first two, pearl_more.py and
pearl_last.py the others; the floor below and above is in pearl_base.py, the walls in pearl_walls.py, the work in pearl_work.py.

    what stands out      shape                            paint                  below
 1  a gable of shells    gable to the sea, side deck      aqua, coral, white     two tables, a hoist at the back door
 2  a wheelhouse on top  low single slope                 oxblood, cream, green  a skiff slung under the floor
 3  a hull for a roof    a nave between two lean-tos      mustard, sky, grey     nets, a hammock
 4  other people's signs long slope to the back           red, yellow, teal      outboards on a stand, a workshop
 5  half of it is gone   a frame with half a roof         grey, one blue door    a hen house, firewood
 6  yellow air hoses     hipped, a closed bay in front    mustard, royal, rust   the back half boarded in, reel and compressor
 7  kites drying         two storeys at one end, a deck   pink, lime, violet     frames for kites, a stove
 8  thatch, all in order hipped thatch, whitewash         white, royal           a laid table, plants in tins
"""
import math

import numpy as np

from parts import arcades, cloth, fittings, furniture_light, household, hulls_more, marine, marine_more, porch, props, rooftop, roofs
from parts.animals import cat
from parts.doors import Door
from parts.fittings import hang
from parts.windows import Window
from shop.order import model
from shop import letters
from shop.solids import beam, box, lathe, rod, tube

from . import pearl_base as base
from . import pearl_shells as shells
from . import pearl_work as work
from .pearl_base import BACK, EDGE, FLOOR, FRONT, GROUND, UNDER
from .pearl_roofs import lean, put, tin
from .pearl_walls import Doorway, Hatch, wall



@model("sol_pearl_diver_house_{:02d}", (1,), dirt=1.1, ground=0.)
def nacar(m, n):
    """La Nacar. A widow sells what she makes of shells, and has shingled her own gable with the best of them, a fan round a pearl as big as a pumpkin."""
    x0, x1, high = -4.2, 2.5, 2.85
    mid, wide = (x0 + x1) / 2, x1 - x0
    base.stand(m, tint="#e9dcc8", mended=((3, 2),), square=((1, 1),), braces=(("back", 0), ("left", 0), ("right", 1)))
    base.platform(m)
    base.porch_floor(m, rim="white")
    base.porch_floor(m, x1 - .02, 4.3, -.25, FRONT - .02, "x", rim="white")
    base.stair(m, risers=("coral", "white", "aqua"), rails="white")
    gable = [(0, high), (wide / 2, high + 1.8), (wide, high)]
    wall(m, (x1, FRONT), (x0, FRONT), gable, [(None, None, None, None, "lap", "aqua")],
         [(1.55, .8, Window(1.15, 1.15, "casement", trim="white", shutters="board", shade="coral", plain=True)), (4.3, 0, Door(.92, 2.04, "panel", "coral", trim="white", plain=True)), (5.9, .95, Hatch(.55, .75, None, trim="white", cloth="butter"))], trim="white", age=.5)
    fan(m, x1, wide, high)
    wall(m, (x0, FRONT), (x0, BACK), [(0, high), (7.6, high)], [(None, 4.3, None, None, "lap", "aqua"), (4.3, None, None, None, "batten", "#8fb9ae")],
         [(1.6, .85, Hatch(.9, .9, "top", "coral", "white", "cream")), (5.6, .85, Hatch(.85, .9, "pair", "coral", "white"))], trim="white", age=.75)
    wall(m, (x0, BACK), (x1, BACK), gable, [(None, 4.7, None, None, "raw", None), (4.7, None, None, 2.1, "ply", "seafoam"), (4.7, None, 2.1, None, "raw", None)],
         [(2.3, 0, Door(1.1, 2., "plank", "coral", double=True, trim="white", plain=True)), (5.4, 1., Hatch(.6, .7, "left", "aqua"))], trim="white", age=.8)
    wall(m, (x1, -.25), (x1, FRONT), [(0, high), (3.25, high)], [(None, None, None, None, "lap", "aqua")], [(1.6, .0, Doorway(.85, 2., "butter", "white", "flowers"))], trim="white", ends=(0, 1))
    kitchen(m, x1, 4.2, -.25, high)
    with m.at(mid, (FRONT + BACK) / 2, turn=90):
        slopes = roofs.gable(m, FRONT - BACK, wide, FLOOR + high, 1.8, tin("#b9bcb4", trim="white", under="haint", mix=(("rust", None, .3), ("seam", "#8fb0a8", .22))), over=.4, rake=.3)
        put(m, slopes[0], [("patch", .3, .35), ("vent", .72, .55)])
        put(m, slopes[1], [("patch", .6, .6), ("black", .25, .3)])
    lean(m, x0, x1, FRONT + .02, EDGE - .1, 2.62, 2.16, tin("#c8c6ba", mix=(("seam", "coral", .2), ("rust", None, .2)), trim="white"), (-4.1, -2.82, -.1, 2.42), .3, "gloss", "white")
    base.rails(m, "cross", [((base.STAIR + .6, EDGE - .1), (4.18, EDGE - .1)), ((4.18, EDGE - .14), (4.18, -.2)), ((-4.18, FRONT + .03), (-4.18, EDGE - .14))], tint="white", top="coral")
    nacar_porch(m, x1)
    nacar_below(m)
    hoist(m, x0 + 2.3, high)


def fan(m, x1, wide, high):
    """The gable: rays of white and rosy nacre spreading from a pearl, a row of dark shells round them, and a band of shells along the foot of the wall."""
    mid, foot, peak, reach = wide / 2, FLOOR + 2.68, FLOOR + high + 1.72, 1.8 / (wide / 2)

    def inside(x, z):
        return (z < peak - np.abs(x - mid) * reach - .1) & (z > foot + .03)

    def paint(x, z):
        far, ray = math.hypot((x - mid) * .8, z - foot), math.degrees(math.atan2(z - foot, (x - mid) * .8)) / 180 * 9
        if peak - abs(x - mid) * reach - z < .3 or far < .42:
            return "#5d6b66"
        return ("#f6f1e8", "#dc8f82")[int(ray) % 2] if far < 1.75 else "#8fc3b8"
    with m.along((x1, FRONT), (x1 - wide, FRONT)):
        shells.scales(m, ((.1, foot, wide - .1, peak), inside), paint)
        with m.at(mid, -.05, foot + .02), m.at(tip=90):
            lathe(m, "plastic", [(.3, -.02), (.29, .07), (.24, .15), (.14, .2), (0, .215)], seg=18, limit=80, tint="#f4ebe4")
        beam(m, "gloss", (.05, -.045, foot - .02), (wide - .05, -.045, foot - .02), .07, .1, up=(0, 0, 1), bevel=.005, tint="white")
        lower = ((.1, FLOOR + .02, wide - .1, FLOOR + .5), lambda x, z: z < FLOOR + .47)
        shells.scales(m, lower, lambda x, z: m.pick(("#ece5d8", "#dfd3c8", "#a8cfc4", "#e6a79c")), [(3.72, 0, 4.88, 9)], .15, step=.13)


def kitchen(m, x0, x1, front, high):
    """The cook house against the side: a lean-to of boards, drums and a stove pipe."""
    long, style = front - BACK, tin(None, mix=(("rust", None, .5),))
    wall(m, (x1, front), (x0, front), [(0, 2.15), (x1 - x0, 2.6)], [(None, None, None, None, "up", "white")], [(.85, .95, Hatch(.7, .7, "top", "aqua"))], ends=(1, 0), age=.8)
    wall(m, (x1, BACK), (x1, front), [(0, 2.15), (long, 2.15)], [(None, 2.2, None, None, "drum", ("#7fb0a4", "#d6d0bf", "#3f6f9a")), (2.2, None, None, None, "up", "white")],
         [(3.2, 1., Hatch(.8, .7, "right", "coral"))], age=.8)
    wall(m, (x0, BACK), (x1, BACK), [(0, 2.6), (x1 - x0, 2.15)], [(None, None, None, None, "drum", ("#d6d0bf", "#a5452f", "#7fb0a4"))], ends=(0, 1))
    with m.at((x0 + x1) / 2 - .01, (front + BACK) / 2, turn=-90):
        p = roofs.shed(m, long, x1 - x0, FLOOR + 2.15, FLOOR + 2.6, style, over=.22, side=.2)[0]
        with roofs.laid(m, p), m.at(1.1, .9, 0):
            rooftop.stack(m, "elbow", .8, .1, 15, "corrugated", fall=1.)


def nacar_porch(m, x1):
    """What she makes, hung along the porch to be seen from the boats; her chair, her plants, and the cat."""
    for k, x in enumerate((1.9, 1.55, 1.2, .45)):
        strand(m, x, EDGE - .2, FLOOR + 1.98, 6 + k % 3)
    props.prop(m, "rocker", 1.75, 3.6, FLOOR, turn=12, light=True)
    furniture_light.table(m, 3.35, 1.2, FLOOR, .62, 1.5, .72, tint="coral")
    shells.strewn(m, 3.1, .6, 3.6, 1.8, FLOOR + .725, 16, .13, .9)
    furniture_light.stool(m, 3.3, 2.35, FLOOR, .46, tint="white")
    for x, y, plant, paint in ((3.95, 4.3, "croton", "royal"), (3.5, 4.35, "geranium", "red"), (-1.35, 3.3, "aloe", "mustard")):
        work.jar(m, x, y, FLOOR, plant, paint)
    cat(m, 2.9, 3.9, FLOOR, 40, "curled", "ginger")
    base.door_mat(m, -1.8, 3.42)
    with m.along((x1, FRONT), (-4.2, FRONT)):
        fittings.bulkhead(m, 3.45, -.02, FLOOR + 1.95, cage=False, age=.5, plain=True)
        fittings.meter(m, 6.3, -.02, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    tube(m, "rubber", hang((-3.8, FRONT + .36, FLOOR + 2.33), (-3.9, EDGE + .3, FLOOR + 2.6), .1, 5), .008, 4, end="none", tint="black")


def strand(m, x, y, top, n):
    """Shells on a string, turning in the wind."""
    rod(m, "rope", (x, y, top), (x, y, top - .2 - n * .12), .004, 3, end="none", tint="chalk")
    at = np.array([(x, y, top - .18 - k * .12) for k in range(n)])
    way = np.stack([np.sin(np.arange(n) * 1.3), np.cos(np.arange(n) * 1.3), np.zeros(n)], -1)
    shells.oysters(m, at, way, .1, up=True, inside=1., rim=.2, both=True)


def nacar_below(m):
    """Two tables, one of them covered with tin; the shells she keeps in baskets by their colour, the rest on the heap."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "planks"), work.openers(m, ax, ay, 26, bowl="coral")
    work.table(m, bx, by, "zinc"), work.openers(m, bx, by, 24, bowl="aqua", turn=180, by="jars"), work.mat(m, .15, .95, 8, tint="#b9ab8c")
    shells.heap(m, 0., -3.1, GROUND, 1.8, 1.3, .5, 100, .18)
    for k, (x, y) in enumerate(((-3.6, -2.9), (-3.0, -3.1), (-2.45, -2.75), (3.6, -1.9), (3.1, -2.2))):
        shells.basket(m, x, y, GROUND, full=(.95, .7, .9)[k % 3], tint=("white", "#d9c7a6")[k % 2])
    work.scale(m, .2, -.72, drop=.5, tint="coral")
    work.hung_net(m, (-3.9, -4.5, UNDER), (-1.6, -4.5, UNDER), .9)
    props.prop(m, "crate_plastic", 3.75, 2., GROUND, turn=8, light=True), props.prop(m, "crate_plastic", 3.7, 2.02, GROUND + props.top("crate_plastic"), turn=-9, light=True)
    work.bulb(m, -2., .1), work.bulb(m, 2.3, .0, drop=.42, tint="red")
    shells.strewn(m, -3.9, -2., 3.9, 2.2, GROUND, 40, .13)
    props.prop(m, "stool_white", -3.3, -1.1, GROUND, turn=20, light=True), props.prop(m, "tub", 3.4, .9, GROUND, light=True)
    work.floats(m, -3.85, 1.9, UNDER, 4), work.floats(m, 3.7, -3.9, UNDER, 5, ("coral", "white", "aqua"))


def hoist(m, x, high):
    """The double door at the back, where baskets come up on a block and tackle and water goes up in cans; a ladder for people."""
    y, top = BACK, FLOOR + 2.55
    beam(m, "dock", (x, y + .1, top), (x, y - .85, top), .12, .14, bevel=.006, tint="silver")
    beam(m, "dock", (x, y, top - .6), (x, y - .6, top - .08), .07, .08, bevel=.004, tint="silver")
    marine.pulley(m, x, y - .72, top - .12)
    for dx in (-.05, .05):
        rod(m, "rope", (x + dx, y - .72, top - .2), (x + dx * .4, y - .72, 1.55), .011, 5, end="none")
    for a in range(0, 360, 120):
        rod(m, "rope", (x, y - .72, 1.56), (x + .24 * math.cos(math.radians(a)), y - .72 + .24 * math.sin(math.radians(a)), 1.2), .008, 4, end="none")
    shells.basket(m, x, y - .72, .86, n=18)
    with m.along((-4.2, BACK), (4.2, BACK)), m.at(3.35, -.02, 0):
        rooftop.ladder(m, FLOOR, kind="wood", over=.5)


@model("sol_pearl_diver_house_{:02d}", (2,), dirt=1.1, ground=0.)
def timonera(m, n):
    """La Timonera. The Dona Ines went on the reef; her wheelhouse came home on two skiffs and was hauled up on the roof. He sleeps in it."""
    high, back, step = 2.6, 2.02, .15
    base.stand(m, mended=((0, 0),), square=((2, 2), (1, 0)), braces=(("back", 1), ("left", 1), ("right", 0)))
    base.platform(m, x0=-3.2, run="y")
    base.porch_floor(m, rim="oxblood")
    base.stair(m, tint="silver", hand="rope")
    wall(m, (4.2, FRONT), (-4.2, FRONT), [(0, high), (8.4, high)], [(None, None, None, .98, "lap", "oxblood"), (None, None, .98, None, "lap", "cream")],
         [(2.1, .95, Window(1.3, 1.1, "slider", trim="bottle", plain=True)), (4.55, 0, Door(.95, 2.04, "glass", "bottle", trim="bottle", ajar=0, plain=True)), (6.9, 1., Hatch(.8, .85, "top", "bottle", "bottle", "mustard", what="plain"))], trim="bottle", age=.5, strips=False)
    side = [(0, high), (FRONT - step, high), (FRONT - BACK, back)]
    wall(m, (-4.2, FRONT), (-4.2, BACK), side, [(None, 4.7, None, .98, "lap", "oxblood"), (None, 4.7, .98, None, "lap", "cream"), (4.7, None, None, None, "tin", None)],
         [(1.9, 1., Hatch(.9, .8, "right", "bottle", "bottle"))], trim="bottle", age=.7)
    wall(m, (4.2, BACK), (4.2, FRONT), [(7.6 - x, z) for x, z in side[::-1]], [(None, 2.5, None, None, "raw", None), (2.5, None, None, .98, "lap", "oxblood"), (2.5, None, .98, None, "lap", "cream")],
         [(1.3, 1., Hatch(.8, .75, None, None, None, None, 4)), (5., 1., Hatch(.95, .8, "top", "bottle", "bottle", lift=70))], trim="bottle", age=.7)
    wall(m, (-4.2, BACK), (4.2, BACK), [(0, back), (8.4, back)], [(None, 2.6, None, None, "drum", ("#d6d0bf", "#3f6f9a", "#c9a23c")), (2.6, 5.4, None, None, "raw", None), (5.4, None, None, None, "ply", "cream")],
         [(4.05, 0, Door(.85, 1.85, "plank", "oxblood", plain=True)), (6.9, .95, Hatch(.8, .75, "pair", "bottle"))], age=.8)
    with m.at(0, (step + BACK) / 2, turn=180):
        p = roofs.shed(m, 8.4, step - BACK, FLOOR + back, FLOOR + high, tin(None, mix=(("rust", None, .35), ("seam", "#7d8f7c", .15)), trim="bottle", under="umber"), over=.25, side=.28)[0]
        put(m, p, [("block", .08, .2), ("block", .3, .12), ("block", .52, .22), ("rock", .7, .1), ("block", .93, .25), ("patch", .4, .55), ("plank", .6, .62)])
        with roofs.laid(m, p), m.at(7.3, 2.6, 0):
            rooftop.stack(m, "elbow", .7, .09, 8, "corrugated", fall=.8)
    bridge(m, high, step)
    timonera_porch(m)
    timonera_below(m)


def bridge(m, high, step):
    """The flat half of the roof: a deck with the wheelhouse on it, the boat's own name board, a mast with her lamp, and a ladder up from behind."""
    top = FLOOR + high + .16
    porch.deck(m, -4.35, step - .2, 4.35, FRONT + .25, top, "x", joists=False, wide=.19, age=.9)
    base.lid(m, "dark", [-4.2, 4.2], [4.2, -4.2], step - .19, FRONT, top - .048, arcades.JOINT)          # dark between its boards, from above and from below
    for a, b in (((4.35, 3.24), (-4.35, 3.24)), ((-4.34, 3.24), (-4.34, -.04)), ((-4.35, -.04), (4.35, -.04)), ((4.34, -.04), (4.34, 3.24))):
        beam(m, "gloss", (*a, top - .1), (*b, top - .1), .05, .16, bevel=.005, tint="bottle")
    with m.at(1.75, 1.55, top):
        marine.wheelhouse(m, wide=2.5, long=2., high=1.98, tint="white", edge="bottle", roofs="cream", back=True, panes=3)
        box(m, "gloss", (-.72, -1.09, .04), (-.08, -1.04, 1.62), bevel=.01, tint="bottle")
        rod(m, "brass", (-.16, -1.13, .84), (-.16, -1.13, .98), .012, 6)
        with m.at(0, -.55, 2.1):
            rod(m, "gloss", (0, 0, 0), (0, 0, .95), .035, 7, taper=.6, tint="cream")
            beam(m, "gloss", (-.45, 0, .7), (.45, 0, .7), .035, .035, tint="cream")
            lathe(m, "lamp", [(0, 0), (.05, .01), (.05, .1), (0, .11)], 0, 0, .95, seg=8)
            tube(m, "rubber", [(-.4, .01, .7), (-.4, .02, 1.), (-.38, .02, 1.25)], .006, 4, tint="white")
            tube(m, "iron", hang((0, 0, .9), (-5.7, 1.2, -.95), .1, 5), .005, 4, end="none")
    with m.at(0, 0, high + .16):
        base.rails(m, "rope", [((4.25, 3.1), (-4.25, 3.1)), ((-4.25, 3.1), (-4.25, .05)), ((4.25, .05), (4.25, 3.1))], tint="bottle", lines=(.5, .93))
    with m.along((4.2, 3.14), (-4.2, 3.14)), m.at(4.9, 0, top):
        beam(m, "gloss", (-1.3, -.03, .58), (1.3, -.03, .58), .36, .035, up=(0, -1, 0), tint="oxblood")
        letters.flat(m, "wallpaint", [("cream", letters.moved(letters.lay("DOÑA INÉS", "slab", .2, fine=.03), 0, .58))], -.0485)
    furniture_light.chair(m, -1.2, 1.3, top, 14, "bottle", "deck", "cream")
    furniture_light.stool(m, -.45, 1.5, top, .42, tint="oxblood"), props.prop(m, "radio", -.45, 1.5, top + .42, turn=150, light=True)
    work.jar(m, -3.9, 2.7, top, "aloe", "mustard")
    marine.ladder(m, (5., 1.75, -.1), (4.38, 1.75, top + .75), .42, .29, .024, "bare", "silver", (0, 1, 0))


def timonera_porch(m):
    """A sail for a porch roof; his bench and his boots."""
    for x in (-4.15, -1.4, 1.4, 4.15):
        beam(m, "bare", (x, EDGE - .12, FLOOR - .2), (x + m.rnd(-.03, .03), EDGE - .12, FLOOR + 2.2), .09, .09, up=(0, 1, 0), bevel=.006, cut=2., tint="silver", vary=.1)
    rod(m, "bare", (-4.3, EDGE - .12, FLOOR + 2.22), (4.3, EDGE - .12, FLOOR + 2.2), .04, 7, tint="silver")
    for a, b, paint in ((-4.2, -1.45, "cream"), (-1.4, 4.2, "oxblood")):
        cloth.tarp(m, ((b, FRONT + .06, FLOOR + 2.52), (b, EDGE - .1, FLOOR + 2.24), (a, EDGE - .1, FLOOR + 2.24), (a, FRONT + .06, FLOOR + 2.52)), .09, paint, "plain", 6, 9., cord="cream")
    base.rails(m, "boards", tints=("oxblood", "cream", None))
    furniture_light.bench(m, 2.1, 3.32, FLOOR, 1.5, 0, "bottle")
    props.prop(m, "boots", 1., 3.25, FLOOR, turn=15, light=True), props.prop(m, "chest", 3.6, 3.45, FLOOR + .008, turn=3, light=True)
    with m.along((4.2, FRONT), (-4.2, FRONT)):
        fittings.bulkhead(m, 5.35, -.02, FLOOR + 1.95, age=.5, plain=True)
        fittings.meter(m, 8., -.02, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    work.jar(m, -2.55, 3.35, FLOOR, "croton", "red")


def timonera_below(m):
    """His skiff hangs in slings under the back of the house, clear of the spring tides; the oysters are opened in front of it."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "hatch", "#8a5a48"), work.openers(m, ax, ay, 30, bowl="white", by="basin")
    work.table(m, bx, by, "planks", legs="drums"), work.openers(m, bx, by, 30, bowl="mustard", turn=180), work.rope_ladder(m, -.15, BACK - .06)
    with m.at(.2, -2.75, .78, turn=90):
        hulls_more.skiff(m, 5.6, 1.5, "bottle", "cream", "oxblood", strakes=3, thwarts=(.3, .68), ribs=3)
    for x in (-1.5, 1.9):
        for s in (-1, 1):
            tube(m, "rope", [(x, -2.75 + s * .9, UNDER + .3), (x, -2.75 + s * .78, 1.3), (x, -2.75 + s * .6, .84), (x, -2.75, .74)], .018, 5, end="none")
    shells.heap(m, 3.3, 1.5, GROUND, 1.4, 1.2, .4, 74, .18)
    work.scale(m, 3.72, .55, drop=.45, tint="bottle"), work.bulb(m, -2., .1, tint="mustard"), work.bulb(m, 2.2, .1, drop=.42)
    for x, y, z, turn in ((3.75, -3.2, 0, 8), (3.72, -3.95, 0, -5), (3.7, -3.5, .335, 20)):
        household.crate(m, x, y, GROUND + z, turn + 90, tint="silver" if z else "#d8c4a0")
    props.prop(m, "fuelcan", 2.95, -3.95, GROUND, light=True), props.prop(m, "toolbox", 3., -3.3, GROUND, turn=70, light=True)
    for x, y in ((-.15, 1.6), (.4, 1.75), (.1, 2.15)):
        shells.basket(m, x, y, GROUND, full=m.rnd(.6, .95))
    marine_more.oar(m, (-3.6, -4.2, UNDER + .06), (-3.4, -1.2, UNDER + .06)), marine_more.oar(m, (-3.4, -4.3, UNDER + .06), (-3.15, -1.3, UNDER + .06))
    shells.strewn(m, -3., -1.6, 3.9, 2.3, GROUND, 30, .13)
    for x, y, z in ((-4.1, 4.5, 1.5), (4.1, 4.5, 1.6), (1.37, -4.5, 1.5)):
        work.floats(m, x + .14, y + .1, z + .3, 4, ("orange", "yellow"), .1)
