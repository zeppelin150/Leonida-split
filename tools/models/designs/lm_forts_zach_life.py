"""What stands in Fort Zachary today: guns on the roof and in the rooms, guns dug out of the sand and laid on timbers, the ticket hut, the flag, a shade tree, benches,
and the brides' and ghost walks' leavings."""
import math

import numpy as np

from parts import animals, furniture, furniture_light, gardens, hatches, lamps, military_more, plants_more, roofs, signs, signs_more, wear, wheels
from parts.props import prop
from parts.walls import siding
from shop.solids import beam, box, floor, post

from . import lm_forts_ground as ground
from . import lm_forts_zach_rooms as rooms
from .lm_forts_guns import balls, gun, rails
from .lm_forts_zach_plan import FLOOR, GREEN, GUNS, LEFT, LOW, RISING, ROOF, SEA, SIDES, SLANT, top

HUT = (7.6, 4.4)
POLE = (-3.5, -1.)
NAVY, RED = "#2b3a55", "#8f3a33"


def draw(m):
    parade(m)
    great_guns(m)
    small_guns(m)
    yard_guns(m)
    hut(m)
    military_more.flagpole(m, 8.6, "flag_sol", 1.5, x=POLE[0], y=POLE[1], z=.09)
    rooms.draw(m)
    resting(m)
    growing(m)
    lighting(m)


# the ground -----------------------------------------------------------------------------------------------------------------

WAYS = (([(0, 10.9), (0, 6), (.8, 1), (2.5, -4), (2.5, -11.6)], 2.6, (True, True)), ([(.5, 3.6), (-8, 3.3), (-16, 2.3), (-26.4, .4)], 1.8, (False, True)),
        ([(1.5, -1.6), (9, -1.2), (17, -3.2), (24.4, -5.9)], 2.1, (False, True)), ([(-20.6, 1.4), (-22.8, 5.6), (-23.4, 10.9)], 1.2, (False, True)))
BALD = ((-12.2, -4.9, 2.6, 2.), (12., -8., 2.3, 1.3), (17.8, 5., 1.7, 2.), (-16., 8.2, 2.7, 1.5), (9.4, 3.2, 1.6, 1.5))


def parade(m):
    """Thin grass over coral sand, flagstones along the rooms, the ways that people have trodden across it."""
    ground.turf(m, [tuple(s.ia) for s in SIDES], .05, [w[:2] for w in WAYS], [(x, y, (w + d) / 2) for x, y, w, d in BALD], dry=.55)
    for k, side in enumerate(SIDES):
        with side.yard(m):
            flags(m, side.inner, 1.5 if k else 2.3, FLOOR - .034 + .014 * (k % 2))
    for j, (points, wide, ends) in enumerate(WAYS):
        ground.path(m, points, wide, .06 + .007 * j, ends)
    for j, spot in enumerate(BALD):
        ground.bald(m, *spot, .059 + .0005 * j)
    spots = np.stack([m.dice.uniform(-23, 23, 60), m.dice.uniform(-10.5, 9.8, 60)], -1)
    ground.clumps(m, spots, .05, .16, ways=[w[:2] for w in WAYS])


def flags(m, long, wide, z):
    """A row of flagstones along the foot of one side."""
    n = max(3, round(long / 1.45))
    for j in range(n):
        a, b = long * j / n, long * (j + 1) / n
        box(m, "stone", (a + .006, -wide + m.rnd(-.05, .05), -.1), (b - .006, .02, z + m.rnd(0, .01)), .012, hide="fb", tint="#a59d92", vary=.12)


# the guns -------------------------------------------------------------------------------------------------------------------

def great_guns(m):
    """The big bottles on the roof to the sea, on rails let into stone, and the rails of those that went for scrap."""
    for side, places in ((SEA, ((.12, "bottle", 14), (.37, None, 0), (.63, "bottle", -18), (.88, None, 0))), (LEFT, ((.3, "slim", 10), (.72, None, 0))), (SLANT, ((.5, "bottle", 0),))):
        with side.outside(m, ROOF):
            for f, kind, turn in places:
                x, y = side.long * f, 2.15
                rails(m, x, y, 0, (1.15, 2.95), 18, 162)
                if kind:
                    gun(m, x, y + 1.15, .05, turn, kind, "barbette", 14)
                    balls(m, x + 2.9, 2.05, 0, 3)
                else:
                    gardens.tuft(m, "weed", [(x + m.rnd(-1.4, 1.4), y + m.rnd(.3, 2.6), 0) for _ in range(5)], .28, 2)
    with GREEN.outside(m, LOW):
        for f in (.28, .56):
            rails(m, GREEN.long * f, 2.5, .095, (1.1, 2.5), 15, 165)
        gun(m, GREEN.long * .28, 3.6, .1, -12, "slim", "barbette", 12)


def small_guns(m):
    """Guns in some of the rooms, rails in all of those on the ground floor."""
    for side, count, filled in ((LEFT, 4, {1: "slim"}), (SLANT, 3, {0: "bottle", 2: "slim"}), (SEA, 8, {1: "bottle", 4: "bottle", 6: "slim"}), (RISING, 3, {1: "slim"})):
        with side.yard(m, FLOOR):
            for j, (x, _) in enumerate(side.mids(count)):
                with m.at(x, GUNS.deep - .75, 0, turn=180):
                    rails(m, 0, 0, .004, (1.75, 3.6), 62, 118, bed=False)
                    if j in filled:
                        gun(m, 0, 2.25, .03, m.pick([-5, 0, 5]), filled[j], "casemate", 12)


def yard_guns(m):
    """What divers and builders dug up: barrels side by side on timbers, and heaps of shot painted black every spring."""
    with m.at(-11.5, -4.6, .06, turn=8):
        for y in (-.85, .85):
            beam(m, "bare", (-3.4, y, .1), (3.4, y, .1), .22, .2, bevel=.012, tint="#9a8b7a")
        for j, (kind, turn) in enumerate((("bottle", 0), ("slim", 180), ("bottle", 180), ("slim", 0), ("slim", 180))):
            gun(m, -2.7 + j * 1.32, m.rnd(-.15, .15), 0, turn + m.rnd(-3, 3), kind, "lying", 12)
    for s in (-1, 1):
        gun(m, s * 4.7, 9.1, .05, 180 + s * 24, "slim", "casemate", 12), balls(m, s * 2.7, 10.3, .05, 4)
    with m.at(-11.3, -7.4, 0, turn=188):
        panel(m, "FOUND IN THE SAND", ("SIX GUNS OF THE SEA BATTERY", "BURIED 1898  DUG OUT 1968"))


def panel(m, head, lines, w=.9):
    """A slanting board for visitors on two posts."""
    for x in (-w / 2 + .1, w / 2 - .1):
        post(m, "paint", x, .05, 0, .82, .07, tint="#5c4a3c")
    with m.at(0, 0, .95, tip=-50):
        rows = [(head, "slab", "white", 0, .15, w - .14, .09)] + [(t, "block", "white", 0, .0 - .13 * j, w - .2, .05) for j, t in enumerate(lines)]
        signs.lettered(m, rows, w, .52, tint=NAVY, rim="white", age=.3, back=True)


# the hut, the museum, the seats -----------------------------------------------------------------------------------------------

def hut(m):
    """The ticket hut: pale boards, a tin roof, a hatch with a flap, what the day costs."""
    w, d, high = 2.9, 2.3, 2.5
    with m.at(*HUT, .05, turn=112):
        box(m, "stone", (-w / 2 - .1, -d / 2 - .1, -.2), (w / 2 + .1, d / 2 + .1, .12), .015, hide="b", tint="#a59d92")
        sides = [((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)), ((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2))]
        for k, (a, b) in enumerate(sides):
            with m.along(a, b, .12):
                long = math.dist(a, b)
                hole = [(.5, 1.0, long - .5, 2.05)] if k == 0 else []
                siding(m, [(0, 0), (long, 0), (long, high), (0, high)], hole, "#dfe6dc", age=.35, cut=1.5)
                if k == 0:
                    with m.at(long / 2, 0, 1.0):
                        hatches.hatch(m, long - 1.0, 1.05, deep=.7, counter=.35, flap=86, tint=NAVY, goods=("cups",), lamps=1, spare=.2, plain=True)
                for x in (.04, long - .04):
                    box(m, "paint", (x - .05, -.03, 0), (x + .05, .0, high), .004, hide="f", tint="white")
        roofs.hip(m, w, d, high + .12, .75, roofs.Style("seam", "#b9b4ac", "white"), over=.45)
        with m.along(*sides[0], .12), m.at(w / 2, -.03, 2.28):
            signs.lettered(m, [("TICKETS", "slab", "white", 0, 0, 1.2, .22)], 1.7, .32, tint=NAVY, rim="white", age=.3)
        with m.along(*sides[1], .12):
            signs.planks(m, ("GROWN UPS 6", "CHILDREN 3", "CATS FREE"), 1.25, .22, d / 2, 1.75, tints=("white", "yellow", "#9fc3c4"))
        with m.along(*sides[3], .12), m.at(d / 2, 0, 1.45):
            signs.lettered(m, [("FORT RULES", "slab", RED, 0, .3, .8, .12), ("DO NOT CLIMB THE GUNS", "block", NAVY, 0, .1, .8, .06), ("DO NOT FEED THE IGUANAS", "block", NAVY, 0, -.04, .8, .06), ("MIND YOUR HEAD UPSTAIRS", "block", NAVY, 0, -.18, .8, .06),
                               ("THE WALL SHEDS BRICKS", "block", NAVY, 0, -.32, .8, .06)], 1., .95, rim=NAVY, age=.45)
    with m.at(4.9, 5.6, .06, turn=100):
        signs_more.sandwich(m, lines=(("GHOST WALK", "butter"), ("TONIGHT AT 8", "chalk"), ("BRING A LAMP", "chalk")))


def resting(m):
    """Where people sit down: picnic tables in the shade, benches by the barracks, a bicycle, a bin."""
    for x, y, turn in ((-17.5, 7.6, 12), (-14.4, 9.4, -20)):
        furniture.picnic_table(m, x, y, .06, turn=turn, tints=("#7b8f7c", "#8d7f6c"), plain=True)
    for x, turn in ((-8.6, 0), (11.4, -8)):
        with m.at(x, 10.7, 0, turn=turn):
            panel(m, "THE BARRACKS", ("BEDS FOR 800 MEN  ONE CISTERN", "FEVER TOOK MORE THAN THE WAR"))
    for x in (-21.5, 17.6, 9.5):
        furniture_light.bench(m, x, 12.4, FLOOR, 1.6, 180, "#4f6b57")
    wheels.bicycle(m, 20.9, 12.45, FLOOR, 0, "#c96f5a", lean=10., stand=False, rust=.5, plain=True)
    prop(m, "bin", 9.9, 6.3, .05, 20, light=True)
    animals.iguana(m, -8.9, -4.2, .98, 200), animals.iguana(m, 24., -9.6, 5.05, 70, "orange")


def growing(m):
    """One big old tree by the barracks, palms, and all the grass and weed that has found a crack."""
    plants_more.tree(m, "buttonwood", 7.2, 8., 5.5, clear=2.5, r=.38, x=-17., y=7.2, z=.05)
    plants_more.palm(m, 7.4, (.8, .5), x=18.5, y=6.5, z=.05, plain=True)
    for x, y, w in ((-25.05, 9.3, 1.4), (26.2, 11.8, 1.5), (19.9, -8.9, 1.2), (-22., -7.4, 1.1)):
        plants_more.shrub(m, m.pick(["seagrape", "silver", "wild"]), w, w * .9, x=x, y=y, z=.05)
    for side in (SEA, SLANT, LEFT, RISING, GREEN):
        with side.outside(m):
            for _ in range(3):
                x = m.rnd(2, side.long - 2)
                with m.at(x, -.06, top(side, x / side.long) + m.rnd(.2, .6)):
                    gardens.tuft(m, m.pick(["weed", "straw", "fern"]), ((0, 0, 0), (.3, 0, -.2)), .35, 3, wall=True)
        with side.yard(m, top(side, .5)):
            gardens.tuft(m, "straw", [(m.rnd(1, side.inner - 1), m.rnd(.3, 4.2), 0) for _ in range(12 if side in (SEA, LEFT, SLANT) else 1)], .24, 2)
    with GREEN.yard(m, LOW):
        gardens.tuft(m, "grass", [(m.rnd(1, 17), m.rnd(.3, 4.4), 0) for _ in range(26)], .3, 2)
        plants_more.shrub(m, "seagrape", 2., 1.5, x=12, y=3.2), plants_more.shrub(m, "silver", 1.5, 1.2, x=5.2, y=3.6)


def lighting(m):
    """A lamp in every third room and two floodlights on the flag."""
    for side, count, lit in ((LEFT, 4, (0, 3)), (SLANT, 3, (1,)), (SEA, 8, (0, 7)), (RISING, 3, (2,))):
        with side.yard(m, FLOOR):
            for j, (x, _) in enumerate(side.mids(count)):
                if j in lit:
                    lamps.bulb(m, x, 2.4, 3.05, .035, .35)
