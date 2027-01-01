"""The crabber's home and the one with the tree: two of the four homes on posts. See neighbours.py."""
import numpy as np

from parts import beach, fittings, furniture_light, gardens, household, household_more, kitchen, lamps, marine_more, plants_more, porch, props, roofs, rooftop, signs, street, wear, wheels, windows
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.solids import beam, rod

from .neighbours import BACK, EDGE, FLOOR, FRONT, HALF, TOP, Look, around, boards, concrete_posts, drains, floor_frame, soffit, timber_posts, wall, way_up, yard

BUOY = ("orange", "#efe9d8")          # the colours this man's trap floats have been registered in


@model("cayo_ls_raised_home_{:02d}", (1,), dirt=1.)
def crabber(m, n):
    """Lapped boards under a blue hipped roof. He fishes for stone crab, and hangs out every float he owns along the edge of his porch."""
    look = Look("#ecd9a0", age=.55)
    shade = dict(shutters="bahama", shade="#2d5f86", pitch=.075, panes=(2, 1), plain=True)
    concrete_posts(m)
    floor_frame(m)
    drains(m, ((3.1, -4.6, .055), (2.95, -4.3, .03)))
    wall(m, (HALF, FRONT), (-HALF, FRONT), look, [(1.9, .0, Door(.95, 2.05, "glass", "#2d5f86")), (5.9, .85, Window(1.5, 1.2, "slider", panes=(1, 2), shutters="board", shade="#2d5f86"))])
    wall(m, (-HALF, FRONT), (-HALF, BACK), look, [(1.88, .9, Window(1., 1.2, **shade)), (5.05, .9, Window(1., 1.2, **shade)), (8.2, .9, Window(1., 1.2, plain=True, extra=windows.cooler))])
    wall(m, (-HALF, BACK), (HALF, BACK), look, [(1.7, .9, Window(1.3, 1.1, "slider", **dict(shade, panes=(1, 1)))), (4.1, 1.3, Window(.6, .7, "jalousie", plain=True)), (6.2, .9, Window(1., 1.2, **shade))], more=behind)
    wall(m, (HALF, BACK), (HALF, FRONT), look, [(2.1, .9, Window(1., 1.2, **shade)), (5.25, .9, Window(1., 1.2, **shade)), (8.4, .9, Window(1., 1.2, **shade))], more=meter_side)
    tin = roofs.Style("seam", tint="#4b86ab", under="white", gutter=None, age=.5, plain=True)
    with m.at(0, .05):
        slopes = roofs.hip(m, 2 * HALF, EDGE - BACK, TOP, 1.42, tin, over=.5)
    rooftop.stand(m, slopes[1], "vent", 1.5, 1.6, on="seam")
    rooftop.stand(m, slopes[1], "patch", -2.2, 1.9, on="seam", tint="#8fa3ab")
    rooftop.stand(m, slopes[3], "turbine", .6, 2.3, on="seam", plain=True)
    crab_porch(m)
    way_up(m, rails="picket")
    under_the_crabber(m)


def behind(m, long):
    """The air conditioner's outdoor half on brackets, above the water."""
    rooftop.split(m, 5., 3.62, drop=.3)
    wear.stain(m, "rustwide", 5., 3.6, .7, .35, .5, y=-.03)


def meter_side(m, long):
    fittings.meter(m, 6.9, 0, 4.9, top=TOP - .1, foot=3.3, plain=True, head=False)


def crab_porch(m):
    """Boards, a white rail, posts under a beam, and the floats."""
    boards(m, (-3.945, FRONT, 3.945, EDGE - .055), walked=((3.25, 5.7), (2., 4.6)))
    soffit(m, (-3.9, FRONT, 3.9, 5.95), TOP - .005, "haint")
    line = EDGE - .14
    for x in (-3.8, -.7, 2.58, 3.84):
        porch.column(m, x, line, FLOOR, TOP - .17, "chamfer", .12)
    beam(m, "gloss", (-HALF, line, TOP - .09), (HALF, line, TOP - .09), .11, .18, tint="white")
    for s in (-1, 1):
        beam(m, "gloss", (s * 3.84, FRONT, TOP - .09), (s * 3.84, line, TOP - .09), .1, .17, tint="white")
        porch.rail(m, (s * 3.84, FRONT + .03, FLOOR), (s * 3.84, line - .06, FLOOR))
    for a, b in ((-3.74, -.76), (-.64, 2.52)):
        porch.rail(m, (a, line, FLOOR), (b, line, FLOOR))
    for a, b in ((-3.75, -.75), (-.65, 2.5)):          # the floats, each hung a hand below the rail
        n = 11
        for k in range(n):
            x = a + (b - a) * (k + .5) / n
            household.trap_float(m, x, line + .13, FLOOR + .3 + m.rnd(-.05, .09), BUOY if k % 5 else ("#efe9d8", "red"), lean=180 + m.rnd(-12, 12), light=True)
            rod(m, "rope", (x, line + .1, FLOOR + .56), (x, line + .05, FLOOR + .95), .006, 4, end="none")
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        lamps.bulkhead(m, 1.12, 0, FLOOR + 1.95, cage=False, plain=True), fittings.house_number(m, 2.75, 0, FLOOR + 1.6, "418", .12, tint="navy", kind="bare")
        household_more.oars(m, 3.85, FLOOR + 1.9, 1.7)
    furniture_light.rocker(m, -2.3, 5.15, FLOOR, 10, "#c4553f"), furniture_light.rocker(m, -1.2, 5.1, FLOOR, -14, "#c4553f")
    household.coolbox(m, -3.35, 4.8, FLOOR, 82, "royal"), household.bottles(m, -1.75, 5.2, FLOOR, 2, .2, light=True)
    props.prop(m, "boots", 1.25, 4.62, FLOOR, 160, light=True), household.door_mat(m, 2., 4.72, FLOOR)
    with m.at(3.5, 4.75, FLOOR):
        gardens.potted(m, "aloe", plain=True)


def under_the_crabber(m):
    """The traps are ashore till October, piled under the back of the house. In front of them is where he mends them, and over them hangs the boat he fishes the
    flats in. What he sells stands on the post by the stair."""
    yard(m, "grit", -4.5, -6.5, 4.6, 8.9, "#ded3b8", step=1.1), oil(m)
    marine_more.traps(m, -2.35, -4.55, 0, across=2, along=2, up=3)
    marine_more.traps(m, -.65, -4.75, 0, across=1, along=2, up=2, loose=False)
    furniture_light.table(m, 1.7, -4.4, 0, 1.7, .75, .82, 0, "#9fb0a8", legs="grey")
    household.trap(m, 1.45, -4.4, .82, 12, light=True), marine_more.trap_float(m, 2.2, -4.3, .82, lie=True, tint="orange", band="#efe9d8"), household.pail(m, 2.9, -3.7, 0, 20, full="#b7a98a")
    for k, (x, y) in enumerate(((.55, -3.35), (.9, -3.3), (.7, -3.05))):
        marine_more.trap_float(m, x, y, 0, lie=True, tint=BUOY[k % 2], band=BUOY[1 - k % 2])
    for k in range(3):
        marine_more.fishbox(m, 3.0, -2.75, .29 * k, turn=90 + 5 * k, tint=("#5b86a8", "#5b86a8", "#c9c4b4")[k])
    with m.along((-.6, -5.4), (3.3, -5.4)):
        kitchen.jerrycan(m, 2.3, .25, 0, 20, "red"), props.prop(m, "gas", 3.1, .2, 0, light=True)
    street.wheelie_bin(m, -3.45, 3.6, 0, 90, "#3b5a46", number="418"), street.wheelie_bin(m, -3.45, 2.85, 0, 84, "#3f6a92")
    lamps.tube_light(m, .3, -3.6, 3.18, 1.2, plain=True)
    slung(m)
    with m.along((3.9, 5.82), (3.3, 5.82)):
        signs.planks(m, ("STONE CRAB", "WHEN I GOT IT"), 1.15, .21, -.02, 2.05, ("#c4553f", "#ecd9a0"), ("slab", "marker"), ("cream", "navy"))


def oil(m, top=.042):
    """What two cars have left where they stand."""
    for k, (x, y) in enumerate(((-1.9, 1.9), (-1.7, .2), (1., .3), (1.2, 1.7))):
        wear.stain(m, "blot", x + m.rnd(-.2, .2), y, m.rnd(.5, .9), m.rnd(.4, .8), .75, y=top + .001 * k, flat=True)


def slung(m, y=-3.5, z=2.3, tint="#8fc0b4"):
    """A kayak with a seat he bolted in, hauled up under the floor on two straps and out of everybody's way."""
    beach.kayak(m, -.2, y, z, 90, 3.6, tint, "#e9e2cc")
    for x in (-1.2, .9):
        rows = [[(x + s * .025, y + a, b) for s in (-1, 1)] for a, b in ((-.46, 3.3), (-.4, z + .2), (-.2, z - .012), (.2, z - .012), (.4, z + .2), (.46, 3.3))]
        m.both("canvas", rows, tint="orange")


# the tree house -----------------------------------------------------------------------------------------------

HOLE = (-3.78, 4.55, -2.75, 5.55)          # where the tree comes up through the deck


@model("cayo_ls_raised_home_{:02d}", (2,), dirt=1.)
def round_the_tree(m, n):
    """Green board and batten under a low brown roof, and a deck along two sides with a gumbo-limbo growing up through it. She takes people out between the
    mangroves in kayaks, and would sooner have moved the house than the tree."""
    look, brown = Look("#8fa183", "#e6dfca", "batten", .5), dict(shutters="bahama", shade="#7a4a32", pitch=.085, plain=True, trim="#e6dfca")
    west, mid = -2.7, .6
    timber_posts(m, tint="#a39a8a", braces=(((3.6, -5.6), (3.6, -1.87)), ((3.6, -1.87), (3.6, 1.87)), ((-3.6, -5.6), (3.6, -5.6))))
    floor_frame(m, stuff="bare", tint="#e0d3bb", under="#d5c8b0", rim="#7a4a32", hole=HOLE, straps=False)
    drains(m, ((3.05, -4.9, .055), (2.9, -5.2, .03)), tint="charcoal")
    low = [dict(brown, panes=(1, 1))] * 2
    wall(m, (HALF, FRONT), (west, FRONT), look, [(1.9, 0, Door(.95, 2.05, "panel", "#c8702e", trim="#e6dfca")), (5.05, .85, Window(1.5, 1.2, "slider", trim="#e6dfca", plain=True))], rise=1.06)
    wall(m, (west, FRONT), (west, BACK), look, [(2.1, 0, Door(1.5, 2.05, "glass", "#e6dfca", double=True, trim="#e6dfca")), (5.2, .9, Window(1., 1.2, **low[0])), (8.3, .9, Window(1., 1.2, **low[1]))])
    wall(m, (west, BACK), (HALF, BACK), look, [(1.5, .9, Window(1., 1.2, **brown)), (4.6, .95, Window(1.6, 1.1, "slider", trim="#e6dfca", plain=True))], rise=1.06, more=gable_vent)
    wall(m, (HALF, BACK), (HALF, FRONT), look, [(2.1, .9, Window(1., 1.2, **brown)), (5.25, 1.2, Window(.7, .8, "jalousie", trim="#e6dfca")), (8.4, .9, Window(1., 1.2, **brown))], more=right_of_the_tree)
    tin = roofs.Style("crimp", tint="#8a6a58", trim="#e6dfca", under="#cfc8b4", age=.7, plain=True)
    with m.at(mid, (BACK + FRONT) / 2, turn=90):
        slopes = roofs.gable(m, FRONT - BACK, HALF - west, TOP, 1.06, tin, over=.5, rake=.62)          # the corners it gives are in this frame, so what stands on it is drawn in here too
        rooftop.stand(m, slopes[0], "vent", -3.4, 1.6, on="crimp", h=.5), rooftop.stand(m, slopes[1], "vent", -1.5, 1.2, on="crimp")
        rooftop.stand(m, slopes[1], rooftop.solar, .6, 1.75, on="crimp", cols=3, rows=1)
    tree_deck(m, west)
    way_up(m, rails="cross", tint="#a39a8a")
    under_the_tree_house(m)
    plants_more.trunk(m, [(-3.05, 4.8, -.3), (-3.12, 4.84, 0), (-3.2, 4.95, 1.2), (-3.3, 5.03, 3.29), (-3.3, 5.03, 3.55)], np.array([.3, .24, .18, .218, .15]), "#b87a58", 9, .05, stuff="bark")
    plants_more.tree(m, "gumbo", 4.8, 3.5, 4.3, 1.75, .15, x=-3.3, y=5.03, z=3.35, turn=70)
    plants_more.trunk(m, [(-3.3, 5.03, 4.3), (-3.55, 5.6, 4.9), (-3.8, 6.58, 5.63), (-3.8, 6.6, 5.95)], np.array([.1, .092, .09, .004]), "#b87a58", 7, .03, stuff="bark")
    plants_more.tree(m, "gumbo", 2.3, 2.5, 2.3, .5, .05, x=-3.8, y=6.6, z=5.7, turn=10, plain=True)


def gable_vent(m, long):
    fittings.vent(m, long / 2, 0, TOP + .45, .6, .45, tint="#e6dfca")
    with m.at(3.05, 0, FLOOR - .1):
        rooftop.split(m, 0, 0, drop=.15)


def right_of_the_tree(m, long):
    fittings.meter(m, 6.9, 0, 4.9, top=TOP - .1, foot=3.3, plain=True, head=False)
    rod(m, "zinc", (4., -.06, 3.2), (4., -.06, 5.9), .05, 8)


def tree_deck(m, west):
    """Boards along two sides, cut to fit round the trunk, a rail of wire, and what one watches birds with."""
    for a, b, c, d in around((-3.945, FRONT, 3.945, EDGE - .055), HOLE):
        boards(m, (a, b, c, d), soft=0)
    boards(m, (-3.945, -5.945, west, FRONT), turn=90, walked=((-3.3, 2.4), (-3.3, -1.)))
    a, b, c, d = HOLE
    for p, q in (((a, b), (c, b)), ((c, b), (c, d)), ((c, d), (a, d)), ((a, d), (a, b))):          # a curb round the trunk, so that nothing falls through
        beam(m, "bare", (*p, FLOOR + .03), (*q, FLOOR + .03), .05, .1, bevel=.006, tint="#b5ab99")
    line, side = EDGE - .1, -3.87
    stops = [(2.6, line), (.5, line), (-1.6, line), (side, line), (side, 3.4), (side, 1.1), (side, -1.2), (side, -3.5), (side, -5.87), (west - .08, -5.87)]
    for p in (*stops, (3.87, line), (3.87, FRONT + .1)):
        porch.column(m, *p, FLOOR, FLOOR + 1.06, "square", .1, tint="#7a4a32")
    for p, q in (*zip(stops, stops[1:]), ((3.87, line), (3.87, FRONT + .1))):
        porch.rail(m, (*p, FLOOR), (*q, FLOOR), "cable", tint="#7a4a32")
    household_more.telescope(m, -3.3, -4.7, FLOOR, 120, "white", "#7a4a32"), furniture_light.chair(m, -3.2, -3.4, FLOOR, 85, "#c8702e", "folding")
    furniture_light.bench(m, -.95, 4.78, FLOOR, 1.6, 0, "#b98a5a", legs="#5f4531"), furniture_light.round_table(m, .25, 4.95, FLOOR, .3, .55, "#e6dfca", things=2)
    for x, y, plant in ((3.5, 4.75, "areca"), (1.15, 4.7, "geranium"), (-3.1, .2, "aloe"), (-3.15, -1.3, "croton")):
        with m.at(x, y, FLOOR):
            gardens.potted(m, plant, plain=True)
    with m.along((HALF, FRONT), (west, FRONT)):
        lamps.bulkhead(m, 1.1, 0, FLOOR + 1.95, cage=False, plain=True, tint="charcoal"), fittings.house_number(m, 2.8, 0, FLOOR + 1.6, "77", .16, tint="#e6dfca", kind="bare")
    household.wind_chime(m, 3.3, 4.75, TOP - .2, "bamboo"), household.door_mat(m, 2., 4.72, FLOOR), household_more.sandals(m, 1.35, 4.68, FLOOR, 170, n=2)
    lamps.bulb(m, west - .25, -.6, TOP - .15, cord=.25, plain=True)


def under_the_tree_house(m):
    """Four kayaks in a rack, a shower made of a surfboard, a hammock where the breeze comes through, and the board that says what an hour costs."""
    yard(m, "grit", -4.9, -6.4, 4.4, 7.9, "#8d8268", ragged=.8, step=1.1), oil(m)
    gardens.litter(m, -4.9, 3.6, -1.9, 7.2, .6, plain=True)
    paints = (("#d8452f", "#e8892f"), ("#8fbf3f", "#d9d23f"), ("#2f8fb5", "#7fd0d0"), ("#e0b32f", "#d8682f"))
    for s in (-1.35, 1.35):
        for y in (-5.05, -4.35):
            beam(m, "bare", (s, y, -.3), (s, y, 2.35), .09, .09, bevel=0, cut=2.)
        for z in (.35, 1.05, 1.75):
            beam(m, "bare", (s - .07 * np.sign(s), -5.2, z), (s - .07 * np.sign(s), -3.95, z), .05, .09, bevel=0)
    for k, (one, two) in enumerate(paints[:3]):
        beach.kayak(m, .1 - .2 * (k % 2), -4.65, .4 + .7 * k, 90, 3.3, one, two)
    beach.kayak(m, 2.9, .1, 0, 3, 3.3, *paints[3])
    for k in range(3):
        beach.paddle(m, (1.7 + .25 * k, -5.3, .05), (1.75 + .25 * k, -5.5, 2.25), blade=paints[k][0], up=(0, 1, 0))
    beach.shower(m, 3.62, -5.95, 0, 180, "board", board=("#e9e2cc", "#2f8fb5", "stripe"))
    furniture_light.hammock(m, (-3.6, -5.5, 1.7), (-3.6, -1.97, 1.7), .55, 1.1, "#c8702e", "cream")
    for k in range(4):
        with m.along((-1.2, -5.46), (1.2, -5.46)):
            props.hang(m, "lifejacket", .5 + .5 * k, 2.55 - .01 * k, 0, light=True)
    wheels.bicycle(m, -3.45, -.5, 0, 88, "#2f8f8a", plain=True, basket="wicker")
    lamps.tube_light(m, .3, -3.4, 3.18, 1.2, plain=True)
    with m.along((3.85, 5.76), (3.3, 5.76)):
        signs.planks(m, ("KAYAKS", "MANGROVE TOUR 7 AM", "NO MOTOR NO NOISE"), 1.3, .2, .05, 2.35, ("#c8702e", "#e6dfca", "#8fa183"), ("slab", "marker", "hand"), ("cream", "navy", "cream"))
