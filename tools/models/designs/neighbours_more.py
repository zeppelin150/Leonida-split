"""The beekeeper's home and the lifted trailer: the other two of the four homes on posts. See neighbours.py."""
import math

import numpy as np

from parts import animals, fittings, furniture_light, gardens, household, household_more, hulls_more, kitchen, lamps, marine_more, porch, porch_more, props, roofs, roofs_small, rooftop, screens, steel, steel_more, street, wear, wheels, windows
from parts.doors import Door
from parts.signs import lettered
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .neighbours import BACK, EDGE, FLOOR, FRONT, HALF, TOP, Look, boards, cast_stair, concrete_posts, drains, floor_frame, pipe_rail, sheet, timber_posts, wall, way_up, yard

HONEY, SEA = "#e0a92e", "#2f8f8a"


# the beekeeper ------------------------------------------------------------------------------------------------

@model("cayo_ls_raised_home_{:02d}", (3,), dirt=.9)
def beekeeper(m, n):
    """Painted block under a flat roof, and on the roof, where nobody is stung, fourteen hives in all the paints he had. He sells the honey out of a cupboard by the road."""
    look = Look("#eceae0", "#eceae0", "block", .45, corner=0)
    frame = dict(case="band", trim=HONEY, sash="white", wide=.09)
    awned = dict(frame, extra=awning)
    concrete_posts(m, tint="#e6e3d8")
    slab_floor(m)
    drains(m, ((3.05, -4.9, .055),))
    wall(m, (HALF, FRONT), (-HALF, FRONT), look, [(1.9, 0, Door(.95, 2.05, "louvre", SEA, trim=HONEY)), (5.9, .85, Window(1.5, 1.2, "casement", panes=(1, 3), **frame))], low=FLOOR)
    wall(m, (-HALF, FRONT), (-HALF, BACK), look, [(1.88, .9, Window(1., 1.2, "jalousie", **awned)), (5.05, .9, Window(1., 1.2, "jalousie", **awned)), (8.2, .9, Window(1., 1.2, "jalousie", **awned))], low=FLOOR)
    wall(m, (-HALF, BACK), (HALF, BACK), look, [(1.95, .9, Window(1.5, 1.2, "slider", **frame)), (5.85, .9, Window(1., 1.2, "jalousie", **awned))], low=FLOOR, more=up_to_the_bees)
    wall(m, (HALF, BACK), (HALF, FRONT), look, [(2.1, .9, Window(1., 1.2, "jalousie", **awned)), (5.25, .9, Window(1., 1.2, "slider", extra=windows.cooler, **frame)), (8.4, .9, Window(1., 1.2, "jalousie", **awned))], low=FLOOR,
         more=lambda m, long: fittings.meter(m, 6.9, 0, 4.9, top=TOP, foot=3.3, plain=True, head=False))
    flat_roof(m)
    hives(m)
    bee_porch(m)
    cast_stair(m, 3.25, EDGE, FLOOR, 1.1, tint=SEA, steel="#e6e3d8")
    yard(m, "concrete", -4.3, -6.3, 4.4, 7.2, "#c9c2b0", ragged=.12), honey_stall(m), store(m)


def awning(m, u):
    windows.awning(m, u.w + .34, .62, .36, HONEY, "cream", z=u.h + .2, valance=.13)


def slab_floor(m):
    """Cast in one piece on two beams, its edge painted, a run of rust where the iron has come through."""
    for x in (-3.6, 3.6):
        box(m, "concrete", (x - .2, BACK, 2.9), (x + .2, 5.95, 3.22), bevel=.015, cut=1.4, hide="t", tint="#e6e3d8")
    for y in (-5.6, -1.87, 1.87, 5.6):
        box(m, "concrete", (-3.4, y - .15, 2.96), (3.4, y + .15, 3.22), bevel=.015, cut=1.4, hide="tlr", tint="#e6e3d8")
    box(m, "concrete", (-3.98, -5.98, 3.2), (3.98, EDGE, FLOOR - .002), bevel=.012, cut=1.1, tint="#dedbcf")
    floor(m, "terrazzo", [(-3.86, FRONT - .05), (3.86, FRONT - .05), (3.86, EDGE - .1), (-3.86, EDGE - .1)], FLOOR + .004, tint="#d9cfb8")
    for a, b in (((3.98, EDGE), (-3.98, EDGE)), ((-3.98, EDGE), (-3.98, -5.98)), ((-3.98, -5.98), (3.98, -5.98)), ((3.98, -5.98), (3.98, EDGE))):
        with m.along(a, b):
            long = math.dist(a, b)
            wear.band(m, "streaks", 0, long, FLOOR - .02, .22, .8, y=-.002)
            wear.stain(m, "rustrun", m.rnd(1, long - 1), FLOOR - .05, .5, .2, .7, y=-.004, flat=True)


def flat_roof(m):
    """A slab that reaches over the porch, a low kerb round it, and two pipes that spit the rain out at the back."""
    box(m, "concrete", (-4.25, -6.2, TOP), (4.25, 6.25, TOP + .215), bevel=.012, cut=1.2, hide="t", tint="#e6e3d8")
    with m.at(0, .025):
        roofs.flat(m, 8.5, 12.45, TOP + .2, .16, .16, HONEY, "#e6e3d8", "smooth", "coated")
    for x in (-3.78, .6, 3.78):
        rod(m, "steel", (x, 5.82, FLOOR), (x, 5.82, TOP), .055, 10, tint=SEA), box(m, "steel", (x - .11, 5.71, FLOOR), (x + .11, 5.93, FLOOR + .02), bevel=.003, tint=SEA)
    for x in (-2.6, 2.4):
        rod(m, "zinc", (x, -6.1, TOP + .25), (x, -6.55, TOP + .2), .045, 8)
    with m.at(3.1, 4.9, TOP + .2):
        rooftop.vent(m, on="tar")
    rooftop.puddle(m, 1.9, 3.2, TOP + .2, 1.5, .9)
    with m.at(-2.9, 4.3, TOP + .2):
        rooftop.aerial(m, 1.3, on="tar", guys=False)


def hives(m):
    """Two rows, all looking out to sea, each on its blocks: boxes that were painted from whatever tins were left, a lid of tin, a stone on it."""
    paints = ("#e8c34a", "#7fb8b0", "#e59a86", "#f0ece0", "#9db7d6", "#b8cf8a", "#e8a04a")
    for k in range(14):
        x, y = -3.1 + 1.02 * (k % 7), -4.4 + 2.3 * (k // 7) + m.rnd(-.08, .08)
        with m.at(x, y, TOP + .2, turn=180 + m.rnd(-6, 6)):
            for s in (-1, 1):
                box(m, "cinder", (s * .17 - .07, -.2, 0), (s * .17 + .07, .2, .19), bevel=.004, hide="b")
            z = .19
            box(m, "paint", (-.22, -.27, z), (.22, .34, z + .05), bevel=.004, tint=m.pick(paints))          # the floor sticks out in front: there they land
            box(m, "dark", (-.14, .262, z + .05), (.14, .266, z + .075), bevel=0, tint="black")
            for j in range(m.pick((2, 2, 3))):
                box(m, "paint", (-.21, -.26, z + .052), (.21, .26, z + .29), bevel=.005, tint=m.pick(paints)), box(m, "dark", (-.05, .26, z + .2), (.05, .263, z + .23), bevel=0)
                z += .24
            box(m, "zinc", (-.24, -.29, z + .052), (.24, .29, z + .11), bevel=.005)
            if k % 3 == 0:
                gardens.stone(m, (.03, .02, z + .14), .09)


def bee_porch(m):
    """Everything on it flowers."""
    for a, b in (((-3.78, 5.82), (2.55, 5.82)), ((-3.78, 5.82), (-3.78, FRONT + .05)), ((3.78, 5.82), (3.78, FRONT + .05))):
        pipe_rail(m, (*a, FLOOR), (*b, FLOOR), SEA, gap=1.1, bars=3)
    for k, x in enumerate((-3.1, -1.9, -.7, .5, 1.7)):          # boxes hooked over the rail
        with m.at(x, 5.86, FLOOR + .82, turn=180):
            gardens.window_box(m, 1., m.pick(("geranium", "periwinkle")) if k % 2 else "geranium", HONEY, plain=True), m.both("paint", [[(-.501, 0, z), (.501, 0, z)] for z in (.002, -.172)], thick=.012, tint=HONEY)          # here one sees its back
    for x, y, plant in ((-3.35, 4.75, "hibiscus"), (1.1, 4.68, "aloe"), (3.45, 4.75, "croton")):
        with m.at(x, y, FLOOR):
            gardens.potted(m, plant, plain=True)
    furniture_light.chair(m, -2.5, 4.95, FLOOR, 12, SEA, "shell"), furniture_light.chair(m, -1.2, 4.95, FLOOR, -14, HONEY, "shell")
    household.door_mat(m, 2., 4.75, FLOOR + .004), props.prop(m, "wateringcan", -3.3, 5.4, FLOOR, 40, light=True)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        lamps.bulkhead(m, 1.1, 0, FLOOR + 1.95, cage=True, plain=True), fittings.house_number(m, 2.75, 0, FLOOR + 1.6, "91", .16, tint=SEA, kind="bare")
        suit(m, 4.0, FLOOR + 1.85)


def suit(m, x, z):
    """His veil and his white overall on a nail."""
    rows = [[(x + w * u, -.05 - .06 * (1 - u * u) - .015 * math.sin(6 * u), z - h) for u in np.linspace(-1, 1, 7)] for h, w in ((1.1, .17), (.7, .18), (.3, .2), (.08, .23), (0, .08))]
    m.both("canvas", rows, tint="#cdb98a")
    lathe(m, "wicker", [(.1, -.002), (.2, 0), (.1, .02), (.09, .1), (0, .12)], x, -.16, z + .03, 10, tint="#e8d9a8"), m.both("canvas", [[(x + r * math.cos(a), -.16 + r * math.sin(a), z + .03 + h) for a in np.linspace(0, 2 * math.pi, 11)] for r, h in ((.13, -.28), (.14, -.1), (.17, 0))], tint="#55564f")


def up_to_the_bees(m, long):
    """An iron ladder from the yard to the roof, and the gas."""
    with m.at(4.1, -.16, 0):
        steel.caged(m, TOP + .25, .46, .12, 2.4, .9, tint=SEA, plain=True, tie=3.2)
    wear.stain(m, "rustrun", 4.1, FLOOR + 1.2, .5, 1., .5)


def honey_stall(m):
    """A cupboard on legs between the front posts: take a jar, leave the money."""
    with m.at(-2.55, 5.1):
        for x in (-.72, .72):
            for y in (-.22, .22):
                box(m, "paint", (x - .04, y - .04, -.1), (x + .04, y + .04, 1.95), bevel=.004, tint="#eceae0")
        for z in (.55, .95, 1.35):
            box(m, "paint", (-.78, -.27, z), (.78, .27, z + .03), bevel=.004, tint="#eceae0")
        box(m, "paint", (-.78, -.28, .5), (.78, -.25, 1.95), bevel=.004, tint=SEA)
        with m.at(0, 0, 1.93, tip=-9):
            box(m, "seam", (-.95, -.42, 0), (.95, .5, .025), bevel=.003, tint=HONEY)
        for z, count in ((.58, 7), (.98, 9), (1.38, 8)):
            for k in range(count):
                jar(m, -.66 + 1.32 * k / 8 + m.rnd(-.02, .02), m.rnd(-.05, .14), z, .8 if z > 1.3 else 1.)
        box(m, "steel", (.42, .05, 1.38), (.62, .2, 1.52), bevel=.006, tint="#a53a30")
        with m.along((.9, .3), (-.9, .3)):
            sign(m)
    street.wheelie_bin(m, -3.45, 2.9, 0, 88, "#3b5a46", number="91")


def sign(m):
    with m.at(.9, -.02, 2.22):
        lettered(m, (("HONEY", "slab", "#4a3018", 0, .09, 1.2, .26), ("LEAVE 8 IN THE TIN", "marker", "#4a3018", 0, -.15, 1.2, .11)), 1.5, .54, tint=HONEY, thick=.035, back=True)


def jar(m, x, y, z, size=1.):
    """A jar of honey, some of it darker."""
    r, h = .04 * size, .11 * size
    lathe(m, "gloss", [(r, 0), (r, h), (r * .8, h * 1.1)], x, y, z, 7, tint=m.pick(("#c8801c", "#b0661a", "#e0a030"))), lathe(m, "gloss", [(r * .88, h * 1.05), (r * .88, h * 1.3), (0, h * 1.3)], x, y, z, 7, tint="#e9e4d4")


def store(m):
    """A store under the back of the house, block below and pierced block to the street: spare boxes, the smoker, the drum he spins the honey out in."""
    look = Look("#eceae0", kind="block", age=.7, corner=0, weeds=.5)
    x0, x1, y0, y1 = -3.35, .2, -5.35, -2.5
    for a, b, holes in (((x0, y1), (x0, y0), ()), ((x0, y0), (x1, y0), ()), ((x1, y0), (x1, y1), ((1.3, -.02, Door(.85, 2., "plank", SEA, trim="#eceae0", plain=True)),))):
        wall(m, a, b, look, holes, z=.04, low=-.5, high=2.99)
        with m.along(b, a):          # its inside, as one sees it through the pierced blocks
            sheet(m, "block", .097, 0, math.dist(a, b) - .097, 2.99, -.1, tint="#bdbab0")
    with m.along((x1, y1), (x0, y1)):
        sheet(m, "block", 0, -.5, 3.55, .9, tint="#eceae0"), sheet(m, "dark", 0, .9, 3.55, 2.95, .35, tint="#3a3a38"), box(m, "block", (0, -.004, 2.68), (3.55, .1, 2.99), bevel=0, hide="ft", tint="#eceae0")
        screens.breeze(m, 3.55, 1.78, 0, .9, "petals", .355, .1, tint="#eceae0", back=False, plain=True)
        m.quads("block", [[(a, .101, .88), (a + .105, .101, .88), (a + .105, .101, 2.99), (a, .101, 2.99)] for a in (0, 3.445)], tint="#bdbab0")          # how thick the side walls are
        m.quads("block", [[(a, .004, .9), (a + .012, .004, .9), (a + .012, .004, 2.69), (a, .004, 2.69)] for a in (0, 3.538)], tint="#eceae0")          # a joint at each end of the pierced blocks
        wear.band(m, "splash", 0, 3.55, 0, .6, .8), gardens.weeds(m, 3.5, .5, plain=True)
    furniture_light.table(m, 2.2, -4.6, 0, 1.5, .7, .84, 0, "#d9d6ca", legs="grey")
    lathe(m, "chrome", [(.26, 0), (.26, .62), (.27, .64), (0, .64)], 1.9, -4.6, .84, 14, tint="#c9cccb"), rod(m, "iron", (1.9, -4.6, 1.5), (1.9, -4.25, 1.56), .012, 6)
    for k in range(3):
        box(m, "paint", (2.45, -4.85, .84 + .2 * k), (2.9, -4.35, 1.03 + .2 * k), bevel=.005, tint=("#7fb8b0", "#e8c34a", "#f0ece0")[k])
    kitchen.jerrycan(m, 2.9, -3.6, 0, 20, "white"), household.pail(m, 2.5, -3.4, 0, 50, full=HONEY), props.prop(m, "gas", 1.1, -4.9, 0, light=True)
    lamps.bulb(m, 1.9, -4.2, 2.96, cord=.35, plain=True)


# the lifted trailer -------------------------------------------------------------------------------------------

LEFT, WEST = -.3, -3.9          # the trailer stands on the right half of its posts, a long screened porch on the left
CREAM, RUST = "#e4dcc6", "#a8502f"


@model("cayo_ls_raised_home_{:02d}", (4,), dirt=1.3)
def lifted_trailer(m, n):
    """After the third flood they had the trailer lifted onto posts, as it was: on its chassis, with its wheels and the bar it was towed by. There was room for a
    porch along its side, so they built one and have lived in that ever since."""
    timber_posts(m, wide=.3, tint="#8f8a80", braces=(((-3.6, -5.6), (-3.6, -1.87)), ((-3.6, 1.87), (-3.6, 5.6)), ((3.6, -5.6), (3.6, -1.87)), ((-3.6, -5.6), (3.6, -5.6))))
    floor_frame(m, x1=LEFT, stuff="bare", tint="#d8cbb2", under="#cfc3aa", rim="#8c8478", girders=(-3.6,), straps=False)
    chassis(m)
    porch_floor(m)
    with m.along((HALF, FRONT), (LEFT, FRONT)):
        tin_side(m, HALF - LEFT, [(1.9, 1.6, pane(1.1, 1.))][:0], (1.42, FLOOR - .02, 2.38, FLOOR + 2.05)), trailer_door(m)
    with m.along((HALF, BACK), (HALF, FRONT)):
        tin_side(m, FRONT - BACK, [(1.5, .95, pane(1.1, .8)), (4.3, 1.1, pane(.6, .6)), (6.6, .95, pane(1.1, .8, windows.cooler)), (9., .95, pane(1.1, .8))], more=meter_side)
    with m.along((LEFT, BACK), (HALF, BACK)):
        tin_side(m, HALF - LEFT, [(2.1, .9, pane(1.9, .95))], more=back_end)
    with m.along((LEFT, FRONT), (LEFT, BACK)):
        tin_side(m, FRONT - BACK, [(2., .95, pane(1.1, .8)), (8.3, .95, pane(1.1, .8))], (4.4, FLOOR - .02, 5.3, FLOOR + 2.02)), flush_door(m, 4.85)
    bowed_roof(m), porch_roof(m), screens_round(m)
    lived_in(m), front_deck(m), under_the_trailer(m)
    way_up(m, rails="plank", tint="#8c8478")


def pane(w, h, extra=None):
    return Window(w, h, "jalousie", trim="#b9bbb6", sash="#b9bbb6", case="wood", wide=.05, age=.8, extra=extra)


def tin_side(m, long, things, door=None, more=None):
    """Ribbed aluminium: cream, with a rust-red belt under the windows, as they were painted in 1971."""
    holes = [u.hole(x, FLOOR + z) for x, z, u in things] + [door] * (door is not None)
    for z0, z1, tint, y in ((3.18, FLOOR + .62, CREAM, 0), (FLOOR + .59, FLOOR + .86, RUST, -.003), (FLOOR + .84, TOP - .15, CREAM, 0)):          # the belt laps over the others: where they are dented one looks in behind it
        mine = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes if h[1] < z1 - .01 and h[3] > z0 + .01]
        steel_more.sheeting(m, 0, long, z0, z1, "rib", mine, y, tint=tint, stuff="seam", age=.55 * (z0 < FLOOR), dents=.3 * (tint == CREAM), screws=0, back=None, plain=tint == RUST)
    for x, z, u in things:
        with m.at(x, -.03, FLOOR + z):
            u.draw(m)
        wear.stain(m, "rustrun", x + m.rnd(-.4, .4), FLOOR + z - .05, .3, .6, .7, y=-.038)
    wear.band(m, "streaks", .05, long - .05, TOP - .2, 1., .85, y=-.034, holes=holes), side_rails(m, long, door)
    if more:
        more(m, long)


def side_rails(m, long, door):
    """The rail along its foot, and a post at each corner."""
    for a, b in wear.free(0, long, [(door[0], door[2])] if door else []):
        box(m, "steel", (a - .02, -.045, 3.14), (b + .02, 0, 3.24), bevel=.008, cut=1.5, tint="#a9aca8")
    if door:          # under its sill too, or one looks up from the yard into the trailer
        box(m, "steel", (door[0] - .01, -.02, 3.14), (door[2] + .01, .01, FLOOR - .004), bevel=0, tint="#a9aca8")
    for x, out in ((0, .045), (long, .049)):
        box(m, "steel", (x - .04, -out, 3.16), (x + .04, .02, TOP - .12), bevel=.012, cut=1.2, tint="#b9bbb6")


def trailer_door(m):
    """The door to the stair, in an aluminium frame."""
    with m.at(1.9, -.02, FLOOR):
        Door(.95, 2.05, "panel", "#3f6f78", trim="#b9bbb6", case="wood", wide=.05).draw(m)
    lamps.bulkhead(m, 1.1, -.03, FLOOR + 1.95, cage=False, plain=True), fittings.house_number(m, 2.85, -.035, FLOOR + 1.6, "12", .17, "charcoal", "bare")


def flush_door(m, x):
    with m.at(x, -.02, FLOOR):
        Door(.85, 2., "louvre", CREAM, trim="#b9bbb6", case="wood", wide=.05, plain=True).draw(m)


def meter_side(m, long):
    fittings.meter(m, 5.5, -.03, 4.9, top=TOP - .2, foot=3.3, plain=True, head=False), fittings.vent(m, 3.4, -.03, FLOOR + .5, .4, .3, "louvre", "#a9aca8", .9)
    for x in (.35, long - .35):
        box(m, "plastic", (x - .07, -.06, TOP - .42), (x + .07, -.03, TOP - .34), bevel=.008, tint="#d9822e")


def back_end(m, long):
    """Two tail lights, and the plate that says it last left the road in 1988."""
    for x in (.3, long - .3):
        rod(m, "gloss", (x, -.04, FLOOR + .25), (x, -.075, FLOOR + .25), .07, 12, tint="#a5281f")
    with m.at(long / 2, -.045, FLOOR + .22):
        lettered(m, (("KL 88 731", "block", "#2f5f8a", 0, 0, .27, .09),), .32, .15, tint="#e9e4d4", thick=.008)


def chassis(m):
    """Two long girders with cross bars, an axle with four wheels hanging in the air, the drawbar over the edge at the back, brackets down to the posts."""
    for x in (.35, 3.25):
        beam(m, "rust", (x, BACK, 3.07), (x, FRONT, 3.07), .09, .24, bevel=.005, cut=2.)
    for k in range(9):
        y = BACK + .3 + k * 1.2
        beam(m, "rust", (LEFT + .05, y, 3.14), (HALF - .05, y, 3.14), .05, .09, bevel=0, cut=2., end="none")
        m.quads("rust", [[(x, y - s * .025, 3.095), (x, y + s * .025, 3.095), (x, y + s * .025, 3.185), (x, y - s * .025, 3.185)] for s, x in ((-1, LEFT + .05), (1, HALF - .05))])
    m.quads("iron", [[(LEFT - .04, BACK, 3.175), (LEFT - .04, FRONT, 3.175), (HALF, FRONT, 3.175), (HALF, BACK, 3.175)]], tint="#5a5650")
    for y in (-5.6, -1.87, 1.87):          # what it rests on
        beam(m, "dock", (LEFT - .5, y, 2.82), (HALF, y, 2.82), .26, .24, bevel=.01, cut=2., tint="#8f8a80")
    for y in (-3.55, -2.65):
        rod(m, "rust", (.1, y, 2.86), (3.5, y, 2.86), .045, 8)
        for x in (.2, 3.42):
            with m.at(x, y, 2.86, turn=90):
                with m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
                    lathe(m, "rubber", [(.17, -.1), (.31, -.1), (.35, -.05), (.35, .05), (.31, .1), (.17, .1), (.17, .07), (.14, .02), (.05, .04), (0, .05)], seg=16, tint="#34322f")
                    lathe(m, "rust", [(0, -.07), (.18, -.1)], seg=12)


def porch_floor(m):
    """Boards under the porch and before the door."""
    boards(m, (-3.945, -5.945, LEFT - .03, FRONT))
    boards(m, (-3.945, FRONT, 3.945, EDGE - .055), walked=((2.9, 5.2), (2., 4.9)))
    beam(m, "dock", (3.6, FRONT - 2.5, 3.05), (3.6, 5.95, 3.05), .14, .24, bevel=.006, tint="#8f8a80")
    floor(m, "bare", [(LEFT, FRONT), (3.95, FRONT), (3.95, 5.95), (LEFT, 5.95)], 3.34, flip=True, cut=1.3, tint="#cfc3aa")
    for a, b in (((3.95, 5.95), (LEFT, 5.95)), ((3.95, FRONT), (3.95, 5.95))):
        with m.along(a, b):
            box(m, "paint", (0, -.03, 3.19), (math.dist(a, b), .09, FLOOR - .006), bevel=.004, cut=1.3, tint="#8c8478")


BOW = (HALF - LEFT) / 2 + .08


def bowed(x):
    """How high the trailer's roof is, x from its middle: bowed like the lid of a trunk."""
    return TOP - .12 + .42 * (1 - (x / BOW) ** 2)


def bowed_roof(m):
    """The trailer's roof, painted silver so often that the seams have gone, with tyres on it, a box to cool the air and an aerial."""
    xs, ys = np.linspace(BOW, -BOW, 9), np.linspace(BACK - .12, FRONT + .25, 9)
    with m.at((LEFT + HALF) / 2, 0):
        m.grid("seam", [[(x, y, bowed(x) + m.rnd(-.008, .008)) for x in xs[::-1]] for y in ys], tint="#c2c1b8")
        m.grid("seam", [[(x, y, bowed(x) - .012) for x in xs] for y in ys[::4]], tint="#8f8d86")
        for y in ys[1::2]:
            m.grid("seam", [[(x, y + d, bowed(x) + .016) for x in xs[::-1]] for d in (-.04, .04)], tint="#98968e")
        for s, end in ((-1, ys[0]), (1, ys[-1])):
            roof_end(m, s, xs, end), box(m, "steel", (s * BOW - .025, ys[0], TOP - .2), (s * BOW + .025, ys[-1], TOP - .1), bevel=.006, cut=1.5, tint="#a9aca8")
        on_the_trailer(m)


def on_the_trailer(m):
    """Tyres that keep the tin from drumming, a box to cool the air, an aerial."""
    for x, y, r in ((.7, -3.2, 30), (-.9, .8, 0), (.8, 2.9, 70)):
        with m.at(x, y, bowed(x) + .005, lean=math.degrees(math.atan(.84 * x / BOW ** 2))):
            rooftop.tyre(m, turn=r, plain=True)
    with m.at(.3, -1., bowed(.3) - .02):
        box(m, "paint", (-.4, -.45, 0), (.4, .45, .32), bevel=.05, tint="#cfcabb")
    with m.at(-.6, -4.6, bowed(-.6) - .02):
        rooftop.aerial(m, 1.25, on="seam", guys=False)


def roof_end(m, s, xs, y):
    """The arch of tin that closes one end of the roof, with a tube along its edge."""
    with m.at(0, y, turn=90 + 90 * s):
        tube(m, "steel", [(x, 0, bowed(x) - .01) for x in xs], .035, 6, tint="#a9aca8")
    with m.at(0, FRONT if s > 0 else BACK, turn=90 + 90 * s):
        plate(m, "seam", [(-BOW + .05, TOP - .2), (BOW - .05, TOP - .2)] + [(x * .97, bowed(x) - .012) for x in xs], .03, y=-.02, tint=CREAM)


def porch_roof(m):
    """Tin and milky sheets in turn, falling away from the trailer, and a small one of the same over the door."""
    with m.at(LEFT - .02, (BACK + FRONT) / 2, 0, turn=90):
        roofs_small.patio(m, FRONT - BACK - .05, 3.5, TOP - .25, TOP - .8, "corrugated", "#b7b3a6", "bare", posts=0, over=.3, gap=1.1, how=dict(mix=(("milky", None, .3),)), plain=True)
    with m.at(1.72, FRONT + .03, 0):
        roofs_small.patio(m, 4.0, 1.35, TOP - .22, TOP - .62, "corrugated", "#a98d78", "bare", posts=0, over=.2, gap=1., plain=True)
    for x in (LEFT + .1, 3.62):
        beam(m, "dock", (x, 5.72, FLOOR), (x, 5.72, TOP - .84), .1, .1, up=(0, 1, 0), tint="#8f8a80")


def screens_round(m):
    """Insect mesh between posts, boarded to the knee. One bay has been torn by the dog and mended with tape."""
    line = -3.84
    stops = [(LEFT - .04, FRONT - .05), (line, FRONT - .05), (line, 1.), (line, -2.4), (line, BACK + .06), (LEFT - .04, BACK + .06)]
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        porch_more.screened(m, (*a, FLOOR), (*b, FLOOR), high=2.1, kick=.6, door="#3f6f78" if k == 0 else None, tint="#c9c0aa", gap=1.15)
    for y, s in ((FRONT - .05, 1), (BACK + .06, -1)):          # the wedge between the screen and the falling roof
        with m.at(0, y, turn=90 + 90 * s):
            plate(m, "ply", [(-s * p, z) for p, z in ((line, FLOOR + 2.08), (LEFT - .04, FLOOR + 2.08), (LEFT - .04, TOP - .35), (line, TOP - .8))][::s], .02, y=-.01, tint="#c9c0aa")
    with m.along((line, -.2), (line, -1.6)):
        for a, b in (((.35, 1.0), (.75, 1.5)), ((.72, 1.02), (.38, 1.46))):
            beam(m, "gloss", (a[0], -.012, FLOOR + a[1]), (b[0], -.012, FLOOR + b[1]), .05, .003, up=(0, 1, 0), bevel=0, tint="#c9c9c4")


def lived_in(m):
    """The porch is the living room: a sofa, a table for cards, a fan, a string of lamps, the freezer."""
    furniture_light.sofa(m, -.85, -2.3, FLOOR, 1.9, 90, "#a8502f", "bare", pillows=("#e0b32f",))
    furniture_light.round_table(m, -2.5, .6, FLOOR, .42, .72, "#b98a5a", things=3)
    for x, y, t, c in ((-3.25, .6, 90, "#3f6f78"), (-2.5, 1.5, 180, "#c8702e"), (-1.8, .2, -70, "#e4dcc6")):
        furniture_light.chair(m, x, y, FLOOR, t, c, "folding")
    lamps.bulb(m, -2.4, -1., TOP - .55, cord=.3, plain=True)
    for k, plant in enumerate(("areca", "aloe")):
        with m.at(-3.3, -5.3 + .8 * k, FLOOR):
            gardens.potted(m, plant, plain=True)


def front_deck(m):
    """Before the door: a rail of planks, a doormat, two chairs where the evening sun comes in, a fishing rod."""
    line = EDGE - .1
    stops = [(2.6, line), (.9, line), (-.8, line), (-2.4, line), (-3.87, line), (-3.87, FRONT + .1)]
    for p in (*stops, (3.87, line), (3.87, FRONT + .1)):
        porch.column(m, *p, FLOOR, FLOOR + 1., "square", .1, tint="#8c8478")
    for p, q in (*zip(stops, stops[1:]), ((3.87, line), (3.87, FRONT + .1))):
        porch.rail(m, (*p, FLOOR), (*q, FLOOR), "plank", tint="#c9c0aa")
    furniture_light.chair(m, .1, 4.95, FLOOR, 14, "#c8702e", "adirondack"), furniture_light.chair(m, -1.5, 5.0, FLOOR, -12, "#3f6f78", "adirondack")
    props.prop(m, "crate_plastic", -.7, 4.95, FLOOR, 8, tint="#c9a23a", light=True), household.door_mat(m, 2., 4.75, FLOOR), props.prop(m, "boots", 1.2, 4.68, FLOOR, 190, light=True)
    with m.at(3.55, 4.75, FLOOR):
        gardens.potted(m, "croton", plain=True)


def under_the_trailer(m):
    """A skiff on her trailer, a washing machine that does its rounds in the open, a bench with his tools, a hen that belongs to nobody."""
    yard(m, "grit", -4.6, -6.5, 4.5, 9., "#a39478", ragged=.9, step=1.1)
    for k in range(5):          # planks across the worst of the mud, from the stair to the washing machine
        beam(m, "bare", (2.1 - 1.15 * k, 5.25 - .33 * k + m.rnd(-.05, .05), .052), (1.0 - 1.15 * k, 4.95 - .33 * k, .05), .24, .03, bevel=0, cut=9., tint="#a39a88", vary=.12)
    with m.at(.25, -3.75, 0, turn=90):
        wheels.trailer(m, long=5.4, wide=1.8, rust=.6)
        with m.at(0, -.1, .72):
            hulls_more.skiff(m, 5., 1.6, "#3f6f78", CREAM, RUST, ribs=5, thwarts=(.3, .6), strakes=3)
            marine_more.outboard(m, 0, -2.5, .62, tilt=50)
    household_more.washer(m, -3.35, 3.6, 0, 92, rust=.6), household.pail(m, -3.3, 2.75, 0, 20, full="#9fc4cf")
    furniture_light.table(m, 3.3, 3.3, 0, .65, 1.9, .9, 0, "#a39a8a", stuff="bare", legs="grey")
    props.prop(m, "toolbox", 3.3, 2.8, .9, 80, light=True), props.prop(m, "fuelcan", 3.35, 3.4, .9, 60, light=True), props.prop(m, "tyre", 3.3, 3.5, .015, 15, light=True)
    animals.hen(m, -2.9, 4.6, 0, 40, "pecking", "brown")
    lamps.tube_light(m, .3, -2.2, 2.68, 1.2, plain=True)
    street.wheelie_bin(m, 3.3, 5.05, 0, -90, "#4c5358", number="12")
