"""The fourth villa of Islas del Sol: number 21, a white box that hangs out over the street and the sea from a wall of dark stone, with glass, slabs and teak round it."""
import math

import numpy as np

from parts import furniture, gardens, hulls, rooftop  # noqa: F401  (hulls brings teak)
from parts.mouldings import blocks
from parts.walls import reveals
from parts.wear import stain
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, rod

from .villas_glass import INK, basin, battens, bollard, disc, downlights, fire_bowl, glass_wall, grained, jointed, laid_flat, low_window, slab
from .villas_gardens import floating, planted, trees
from .villas_ground import bed, boulder, fig, grow, pool_in, pool_lamps, retaining, trough, turf
from .villas_shell import EDGE, FLOOR, HALF, LOT, SEA, UPPER, block, gather, wall, words
from .villas_things import chair, cooler, drum, glass_rail, kitchen, meters, panels, round_chair, shower, sofa, stool, sunbed, table

WHITE, TEAK, FLAME, LEMON, PEBBLE = "#f6f4ee", "#fff1de", "#f06a1c", "#f4d33a", "#cfeaff"
RIM = .28
PALE = "#ebe6db"
GROUND, TOP = 3.4, 7.2                                           # the underside of the box and the deck on it


@model("sol_villa_{:02d}", (4,), dirt=.35)
def number21(m, n):
    """Somebody comes every morning to line up the loungers. Nobody has seen the owner."""
    retaining(m, "ashlar", "#a39d94", coping="#efece4", age=.35, weeps=3.3)
    fig(m, LOT[0], LOT[1], [(3.2, -3, 4.2, 2.8, .8)]), fig(m, LOT[2], LOT[3], [(16.4, -3, 5., 2.4, .7)])
    _spine(m), _box(m), _under_the_box(m), _pavilion(m), _upper(m), _roofs(m), _approach(m), _pool(m), _lounge(m), _wash(m), _service(m)
    gather(m, "glass", "atlas_halls", varnish=("teak", None), bare=("teak", "#a3aab2"), gravel=("stucco", "#8f8b82"), atlas_rooms=("gloss", "#d9d1bf"), leaves=("stucco", "#42592f"))


# the house --------------------------------------------------------------------------------------------------------------

def _spine(m):
    """The wall everything hangs on: dark stone from the street to the sea, taller than the roofs."""
    box(m, "ashlar", (1.6, -4., FLOOR), (2.2, 10.6, 8.5), bevel=.015, cut=1.5, hide="b", tint="#77726c")
    box(m, "stone", (1.54, -4.06, 8.5), (2.26, 10.66, 8.58), bevel=.01, cut=3., tint="#55524e")
    with m.along((2.2, 10.6), (1.6, 10.6)):
        words(m, "21", .3, 2.35, .42, "plain", WHITE, -.012)


def _box(m):
    """Sixteen metres of white box, open at both ends, four metres of it in the air over the steps and four over the terrace."""
    x0, x1, y0, y1 = 2.2, 9.4, -4.6, 11.3
    side, screen = (4.1, 5.25, 9.7, 6.15), (13.95, 3.95, 15.45, 6.7)
    wall(m, (x1, y0), (x1, y1), z0=GROUND, z1=TOP + .34, tint=WHITE, age=.25, gone=(side, screen))
    with m.along((x1, y0), (x1, y1)):
        low_window(m, 4.1, 5.25, 5.6, .9, 4, [("gallery", 4, 0)], (3.78, 6.84), INK, WHITE)
        m.quads("stucco", [[(x, -.003, GROUND + .02), (x + .014, -.003, GROUND + .02), (x + .014, -.003, TOP + .32), (x, -.003, TOP + .32)] for x in (1.35, 3.95, 9.85, 12.45)], tint="#8d8a84")
        reveals(m, [screen], .385, "stucco", WHITE), battens(m, 13.95, 15.45, 3.95, 6.7, .155, .05, .12, .08, TEAK, rails=False)
    for a, b, deep in (((x1, y1), (x0, y1), 2.05), ((x0, y0), (x1, y0), 1.9)):
        _mouth(m, a, b, deep)
    blocks(m, "stucco", [(x0, 10.5, GROUND), (x0, y0, GROUND)], [(x0, y1, TOP + .34), (x0, -3.9, TOP + .34)], "l", WHITE)
    for a, b, c in ((7.2, y1, x0), (y0, -.95, x0), (-.95, 7.2, 8.5)):
        floor(m, "teak", [(c, a), (x1, a), (x1, b), (c, b)], GROUND, cut=2., flip=True, tint=TEAK)
    downlights(m, [(5.6, 9.6, GROUND), (6.6, -3., GROUND)])


def _mouth(m, a, b, deep):
    """One end of the box: a thick white frame, a loggia behind it, then glass from floor to ceiling."""
    w, x0, x1, z0, z1 = 7.2, .38, 6.82, 3.78, 6.84
    with m.along(a, b):
        panel(m, "stucco", [(0, GROUND), (w, GROUND), (w, TOP + .34), (0, TOP + .34)], [(x0, z0, x1, z1)], 0, 1.2, tint=WHITE)
        street = b[0] < a[0]
        reveals(m, [(x0, z0, x1, z1)], deep, "stucco", WHITE, sides="r" if street else "lr")
        if street:                                               # the side with the teak screen: wall before and behind it, over it and under it
            strips = [(p, r, s, t) for p, r, s, t in ((0, .45, z0, z1), (1.95, deep, z0, z1), (.45, 1.95, 6.7, z1), (.45, 1.95, z0, 3.95)) if r > p]
            m.quads("stucco", [[(x0, p, s), (x0, r, s), (x0, r, t), (x0, p, t)] for p, r, s, t in strips], tint=WHITE)
        m.quads("teak", [[(x0, 0, z0), (x1, 0, z0), (x1, deep, z0), (x0, deep, z0)], [(x0, deep, z1), (x1, deep, z1), (x1, 0, z1), (x0, 0, z1)]], tint=TEAK)
        with m.at(0, deep):
            glass_wall(m, x0 - .006, x1 + .006, z0, z1, 4, [("gallery" if street else "suite", 4, 0)], y=.055, curtains=((0, .3), (3.7, 4)))          # his pictures to the street, his bed to the sea
    with m.along(a, b):
        glass_rail(m, [(x0, .14), (x1, .14)], z0, 1.02, gap=1.65)


def _under_the_box(m):
    """What the box stands on: a teak wall to the street, glass to the sea, white to the side with the kitchen door in it."""
    x0, x1, y0, y1 = 2.2, 8.5, -1.2, 7.4
    with m.along((x1, y1), (x0, y1)):
        battens(m, 0, 6.3, FLOOR, GROUND, .125, .045, .07, -.1, TEAK, back="#2b2a28")
    door, strip = (1.2, FLOOR, 2.15, 2.5), (3.9, 2.1, 7.4, 2.9)
    wall(m, (x1, y0), (x1, y1), z1=GROUND, tint=WHITE, age=.45, gone=(door, strip))
    with m.along((x1, y0), (x1, y1)):
        low_window(m, 3.9, 2.1, 3.5, .8, 3, [("dining", 3, .2)], (FLOOR, GROUND), INK, WHITE)
        reveals(m, [door], .14, "stucco", WHITE), blocks(m, "steel", [(1.2, .1, FLOOR)], [(2.15, .14, 2.5)], "k", "#4a4f55"), box(m, "steel", (2.02, .04, 1.2), (2.05, .1, 1.5), bevel=0, tint="silver")
        meters(m, 3.2)
    with m.along((x0, y0), (x1, y0)):
        glass_wall(m, 0, 6.27, FLOOR, GROUND, 4, [("dining", 4, 0)], jambs="r")


def _pavilion(m):
    """The ground floor: a room of glass between the stone and a white blade, under a slab that reaches out a stride and a half all round."""
    slit = (4.4, 1.5, 9.2, 2.3)
    wall(m, (-9., 9.2), (-9., -3.2), z1=GROUND, tint=WHITE, age=.35, gone=(slit,))
    with m.along((-9., 9.2), (-9., -3.2)):
        low_window(m, 4.4, 1.5, 4.8, .8, 4, [("living", 4, 0)], (FLOOR, GROUND), INK, WHITE)
    blocks(m, "stucco", [(-9., -3.2, FLOOR)], [(-8.7, 9.2, GROUND)], "rfk", WHITE)
    with m.along((1.6, 7.8), (-8.7, 7.8)):
        glass_wall(m, 0, .78, FLOOR, GROUND, 1, [("living", 1, .88)]), glass_wall(m, 2.42, 10.3, FLOOR, GROUND, 5, [("living", 4, 0), ("dining", 1, .38)], curtains=((0, .35), (4.65, 5)))
        _pivot(m, 1.6, 1.64, 3.1)
    with m.along((-8.7, -1.6), (1.6, -1.6)):
        glass_wall(m, 0, 10.3, FLOOR, GROUND, 6, [("-living", 2, .45), ("gallery", 4, 0)], curtains=((0, .3), (5.7, 6)))
    ring = block(-9.9, -3.4, 1.6, 9.6)
    slab(m, ring, UPPER, .3, WHITE, "teak", TEAK, "stone", "#d9d4ca")
    downlights(m, [(-.1, 8.7, GROUND), (-5., -2.5, GROUND)])
    glass_rail(m, [(1.58, 9.46), (-9.76, 9.46), (-9.76, -3.26), (1.58, -3.26)], UPPER, 1.02, gap=1.9)


def _pivot(m, x, w, h):
    """The front door: one tall leaf of teak boards that turns about a post, with a black bar to pull it by."""
    with m.at(x, 0, FLOOR):
        blocks(m, "steel", [(-w / 2, .02, 0), (w / 2 - .05, .02, 0), (-w / 2, .02, h - .05)], [(.05 - w / 2, .12, h), (w / 2, .12, h), (w / 2, .12, h)], "klrfb", INK)
        n = 9
        step = (w - .12) / n
        grained(m, "teak", [(.06 - w / 2 + k * step + .005, .04, .02) for k in range(n)], [(.06 - w / 2 + (k + 1) * step - .005, .09, h - .06) for k in range(n)], "klr", "#ffe2bd")
        m.quads("steel", [[(-w / 2, .085, 0), (w / 2, .085, 0), (w / 2, .085, h), (-w / 2, .085, h)]], tint="#17181a")
        beam(m, "steel", (w / 2 - .3, -.05, .5), (w / 2 - .3, -.05, 2.3), .035, .035, bevel=.004, cut=9., tint=INK), blocks(m, "steel", [(w / 2 - .31, -.05, z) for z in (.7, 2.1)], [(w / 2 - .29, .05, z + .03) for z in (.7, 2.1)], "lrtb", INK)


def _upper(m):
    """The bedroom over the living room, set back behind its own terrace, with teak screens that slide across the glass."""
    x0, x1, y0, y1, z = -7.6, 1.6, .8, 7., 6.7
    with m.along((x1, y1), (x0, y1)):
        glass_wall(m, 0, 9.17, UPPER, z, 6, [("suite", 4, 0), ("cigars", 2, .1)], curtains=((0, .3), (4.1, 4.9)), jambs="r")
        for a in (4.35, 7.55):
            battens(m, a, a + 1.5, UPPER + .03, z - .03, .125, .04, .05, -.1, TEAK)
    wall(m, (x0, y1), (x0, y0), z0=UPPER, z1=z, tint=WHITE, age=.3, gone=((1.2, 5., 5., 5.9),))
    with m.along((x0, y1), (x0, y0)):
        low_window(m, 1.2, 5., 3.8, .9, 3, [("suite", 3, .2)], (UPPER, z), INK, WHITE)
    with m.along((x0, y0), (x1, y0)):
        glass_wall(m, .03, 9.2, UPPER, z, 5, [("living", 2, 0), ("cigars", 3, 0)], curtains=((0, .25), (2.1, 3.3), (4.7, 5)), jambs="l")
    slab(m, block(-9.1, -.9, 1.6, 8.7), z + .3, .3, WHITE, "stucco", WHITE, "stucco", "#dad6cc")
    downlights(m, [(-3., 7.9, z)])
    for x in (-6.9, -5.8):
        sunbed(m, x, 8.2, 4, LEMON, up=20, z=UPPER + .01)
    sofa(m, -2.9, .0, 180, 2.1, "#ebe7dd", "teak", (FLAME,), UPPER + .01), trough(m, -9.1, -2.5, ("bismarck",), .45, .6, .6, .6, z=UPPER), trough(m, -3.4, 9.05, ("ti", "heart", "ti", "heart"), .5, 3.2, .42, .4, WHITE, UPPER), trough(m, -8.9, 8.6, ("agave",), 1., .55, .55, .5, z=UPPER)
    _table_tennis(m, -5.9, -1.35, UPPER + .006, 4), trough(m, -5.3, -2.9, ("yucca", "agave", "yucca", "agave", "yucca"), .8, 4.2, .42, .45, WHITE, UPPER)


def _roofs(m):
    """A room at the head of the stairs with a slab of its own, a deck on the box before it, sun panels and a strip of skylights."""
    x0, x1, y0, y1, top = 2.2, 5.4, .6, 4.9, 9.55
    for a, b in (((x1, y0), (x1, y1)), ((x0, y0), (x1, y0)), ((x0, y1), (x0, y0))):
        wall(m, a, b, z0=TOP, z1=top, tint=WHITE, age=.3)
    with m.along((x1, y1), (x0, y1)):
        glass_wall(m, .03, 3.17, TOP, top, 2, [("living", 2, .46)], storey=(TOP, TOP + 2.9), jambs="lr")
    slab(m, block(1.3, -.3, 6.5, 6.1), top + .28, .28, WHITE, "teak", TEAK, "stone", "#cfcac0")
    for lo, hi, hide in (((9.05, -4.6), (9.4, 11.3), "brfk"), ((2.2, 10.95), (9.05, 11.3), "blrf"), ((2.2, -4.6), (9.05, -4.25), "blrk"),
                         ((2.2, 10.6), (2.5, 10.95), "blf"), ((2.2, -4.25), (2.5, -3.98), "blk")):
        box(m, "stucco", (*lo, TOP), (*hi, TOP + .34), bevel=0, cut=2.5, hide=hide, tint=WHITE)
    floor(m, "teak", [(2.2, 4.9), (9.05, 4.9), (9.05, 10.95), (2.2, 10.95)], TOP + .02, cut=2., tint=TEAK), floor(m, "stucco", [(2.2, -4.25), (9.05, -4.25), (9.05, 4.9), (2.2, 4.9)], TOP + .01, cut=2., tint="#dad6cc")
    m.quads("teak", [[(2.2, 4.9, TOP), (9.05, 4.9, TOP), (9.05, 4.9, TOP + .02), (2.2, 4.9, TOP + .02)]], tint=TEAK)          # the edge of the boards
    _seams(m)
    glass_rail(m, [(9.22, 5.), (9.22, 11.12), (2.3, 11.12)], TOP + .34, .74, gap=1.7)
    furniture.umbrella(m, 6.5, 8.4, TOP + .02, 1.5, 2.5, "square", (FLAME, FLAME), plain=True)
    for x in (5.1, 7.9):
        sunbed(m, x, 8.9, 0, LEMON, z=TOP + .02, towel="white" if x > 7 else None)
    drum(m, 6.5, 9.4, z=TOP + .02), trough(m, 8.4, 5.6, ("bismarck",), .42, .6, .6, .6, z=TOP + .02), trough(m, 2.75, 10.4, ("agave",), 1.1, .6, .6, .55, z=TOP + .02)
    panels(m, [(2.2, -4.2, TOP), (9.05, -4.2, TOP), (9.05, .5, TOP), (2.2, .5, TOP)], 3.42, .3, 6, 2, tilt=8)
    for x, y in ((7.9, 1.9), (7.9, 3.1), (6.6, 1.9)):
        cooler(m, x, y, 90, z=TOP + .01)
    for y in (2.2, 4.2, 6.2):
        with m.at(-3.2, y, 7.01):
            rooftop.skylight(m, 1.9, 1.1, on="tar")
    with m.at(-7.6, .6, 7.01):
        rooftop.vent(m, .5, on="tar")


def _seams(m):
    """Where the sheets of the roofs overlap, and the tide marks of old puddles."""
    lines = [(x, -.75, x + .035, 8.55, 7.01) for x in (-7.9, -6.4, -4.9, -1.4, .1)] + [(x, -4.2, x + .035, .55, TOP + .016) for x in (3.6, 7.4)] + [(5.45, y, 9., y + .035, TOP + .016) for y in (1.9, 3.4)]
    m.quads("stucco", [[(a, b, z), (c, b, z), (c, d, z), (a, d, z)] for a, b, c, d, z in lines], tint="#a9a59b")
    for x, y, z, w in ((-7., 6.2, 7.006, 1.7), (-.6, 1., 7.006, 1.3), (8., 2.8, TOP + .013, 1.5)):
        stain(m, "blot", x, y, w, w * .7, .4, z, flat=True)


# the street side -------------------------------------------------------------------------------------------------------

def _approach(m):
    """Broad slabs up to the door, a dark pond under the box so that light plays on its teak, and gravel with silver palms on the other side."""
    floating(m, 4.2, -.5, tint="#efece4")
    a, b = EDGE - RIM, 7.3
    jointed(m, RIM - HALF, b, HALF - RIM, a, holes=[(2.94, 8.14, 9.16, 11.21), (RIM - HALF + .04, 8.04, -2.94, a - .04)], tint=PALE)
    basin(m, 2.9, 8.1, 9.2, 11.25)
    for x, y, s in ((4., 9., .5), (4.7, 8.75, .3), (3.5, 10.6, .36)):
        boulder(m, x, y, s)
    for k in range(3):
        box(m, "stone", (5.7, 8.35 + k * .98, FLOOR - .2), (7.1, 9.15 + k * .98, FLOOR + .03), bevel=.012, hide="b", tint="#efece4")
    bed(m, RIM - HALF, 8., -2.9, a, .1, "stone", "#efece4", .1)
    floor(m, "gravel", [(.1 + RIM - HALF, 8.1), (-3., 8.1), (-3., a - .1), (.1 + RIM - HALF, a - .1)], FLOOR + .085, cut=2., tint=PEBBLE)
    grow(m, ("bismarck", -4.7, 10.1, .8), ("bismarck", -8.1, 9.9, 1.), ("agave", -6.3, 11., 1.1), ("agave", -5.9, 9., .8), ("agave", -3.5, 8.7, .7), ("agave", -9.1, 11.2, .8), ("snake", -6.9, 8.6, 1.), ("ti", -3.6, 11.2, .8), full=(2, 3, 4, 7))
    boulder(m, -5.6, 10.6, .42, FLOOR + .05)
    turf(m, "grass", -9.4, 8.3, -3.2, 11.5, 54, .34, FLOOR + .08)
    planted(m, -9.72, -1., -9.1, 7.4, ("glossy 3 schefflera 1", "", "fern arrow"), 1.35, "r", kerb=None, dense=1.2)
    trees(m, ("coconut", -6.6, 10.3, 8.3, 210), ("coconut", -8.6, 9.1, 7., 60), full=(0,))
    _ring(m, 8.15, 9.9)
    for x, wide in ((3.75, 1.3), (8.35, 1.3)):
        with m.at(x, 8.42, FLOOR - .12):
            gardens.reeds(m, wide, .5, 1.5)
    trough(m, 1.1, 8.3, ("snake", "snake"), 1.1, .62, .36, .62, WHITE, full=True)
    for x, y in ((-2.7, 11.3), (1.9, 11.3)):
        bollard(m, x, y)


def _ring(m, x, y, r=.82, steps=28):
    """What the owner paid more for than for the pool: a band of orange steel that turns over once on its way round, standing in the pond."""
    a = np.linspace(0, 2 * math.pi, steps + 1)
    net = []
    for u, v in ((-.17, -.035), (.17, -.035), (.17, .035), (-.17, .035), (-.17, -.035)):
        out, side = u * np.cos(a / 2) - v * np.sin(a / 2), u * np.sin(a / 2) + v * np.cos(a / 2)
        net.append(np.stack([(r + out) * np.sin(a), side, r - (r + out) * np.cos(a)], -1))
    with m.at(x, y, FLOOR + .06, turn=-38):
        for p, q in zip(net, net[1:]):
            m.quads("gloss", np.stack([p[:-1], q[:-1], q[1:], p[1:]], 1), tint=FLAME)
        box(m, "stone", (-.34, -.24, -.3), (.34, .24, .03), bevel=.01, hide="b", tint="#55524e")


# the side by the sea ---------------------------------------------------------------------------------------------------

def _pool(m):
    """A pool as long as the house with a corner to sit in, a hot one beside it, glass along the edge."""
    line = [(-7.6, -10.3), (4.3, -10.3), (4.3, -5.8), (1.3, -5.8), (1.3, -7.3), (-7.6, -7.3)]
    pool_in(m, line, RIM - HALF, SEA + RIM, HALF - RIM, -1.08, "stone", PALE, tint="#f6f2ea", band="#2f6f80", wet="#56b9c4", deep=("#3f8f9f", "#bfeae4"), steps=(4.3, -6.6))
    edge = .34                                                   # the stones round the pool have joints of their own
    jointed(m, RIM - HALF, SEA + RIM, HALF - RIM, -1.08, FLOOR + .002, [(-7.6 - edge, -10.3 - edge, 4.3 + edge, -7.3 + edge), (1.3 - edge, -7.4, 4.3 + edge, -5.8 + edge)], tint=PALE, bare=True)
    pool_lamps(m, [(-6., -7.32, 180), (0., -7.32, 180)])
    _spa(m, 5.1, -10.4, 7.4, -8.1)
    turf(m, "grass", -9.5, -11.3, -8.7, -5.4, 22, .34, FLOOR + .28), turf(m, "grass", 8.4, -11.3, 9.5, -7.8, 14, .34, FLOOR + .28)
    glass_rail(m, [(9.86, -4.9), (9.86, -11.86), (-9.86, -11.86), (-9.86, -3.6)], FLOOR, 1.08, gap=1.75)
    for x, towel in ((-6.9, "white"), (-5.75, None), (-3.35, None), (-2.2, "white")):
        sunbed(m, x, -5.5, 180, LEMON, towel=towel)
    furniture.umbrella(m, -4.55, -5.2, FLOOR, 1.5, 2.55, "square", (FLAME, FLAME), plain=True), drum(m, -4.55, -6.1)
    for x0, y0, x1, y1 in ((RIM - HALF, -11.5, -8.5, -5.2), (8.2, -11.5, HALF - RIM, -7.6)):
        bed(m, x0, y0, x1, y1, .42, "stucco", WHITE, .1)
    for x0, y0, x1, y1 in ((.1 + RIM - HALF, -11.4, -8.6, -5.3), (8.3, -11.4, HALF - RIM - .1, -7.7)):
        planted(m, x0, y0, x1, y1, "show", .75, kerb=None, z=FLOOR + .3, plain=False)
    grow(m, ("bismarck", -9.1, -10.6, .75), z=FLOOR + .3, full=(0,)), trees(m, ("coconut", -9.1, -7.2, 7.4, 290), ("coconut", 8.9, -10.1, 8., 220), ("coconut", 9., -8.3, 6.2, 150))


def _spa(m, x0, y0, x1, y1, high=.45):
    """A square hot tub that stands up out of the floor, in the same tiles as the pool."""
    w, z = .26, FLOOR + high
    for a, b, c, d, hide in ((x0, y0, x1, y0 + w, "b"), (x0, y1 - w, x1, y1, "b"), (x0, y0 + w, x0 + w, y1 - w, "bfk"), (x1 - w, y0 + w, x1, y1 - w, "bfk")):
        box(m, "pooltiles", (a, b, FLOOR), (c, d, z), bevel=0, hide=hide + "t", tint="#4f8a94"), blocks(m, "stone", [(a, b, z)], [(c, d, z + .05)], "klrft", "#f1ede4")
    ring = [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)]
    floor(m, "pooltiles", ring, FLOOR - .1, cut=2., tint="#8fd0cf"), floor(m, "water", ring, z - .1, cut=2., tint="aqua")


def _wash(m):
    """A shower at the sea end of the dark wall."""
    shower(m, 1.9, -4.08, 180, "#55524e", "stone", "#8d8880", wide=.56)


def _lounge(m):
    """Under the slab: sofas round a low table. Under the box: a long table and the kitchen. Between them the fire."""
    sofa(m, -6.6, -2.15, 180, 2.9, "#ebe7dd", "teak", (FLAME, LEMON)), sofa(m, -3.9, -3.1, 90, 1.5, "#ebe7dd", "teak", (FLAME,)), table(m, -6.3, -3.5, 1.2, .7, .34, "teak")
    table(m, 6.6, -2.9, 2.8, 1., stuff="teak")
    for x in (5.7, 6.6, 7.5):
        lathe(m, "gloss", [(.17, 0), (.16, .1), (.03, .17), (.03, .22), (0, .22)], x, -2.9, 1.95, 10, limit=40, tint=FLAME), disc(m, "lamp", x, -2.9, 1.95, .17, "#ffe2ae", down=True), rod(m, "steel", (x, -2.9, 2.1), (x, -2.9, GROUND), .008, 4, end="none", tint=INK)
        for s in (-1, 1):
            chair(m, x, -2.9 + .8 * s, 90 + 90 * s, WHITE, "#3a3d42"), _place(m, x, -2.9 + .3 * s, s)
    lathe(m, "gloss", [(.06, .742), (.16, .8), (.17, .82), (.12, .79), (0, .76)], 6.15, -2.9, FLOOR, 10, limit=50, tint=WHITE)
    for k in range(7):
        lathe(m, "gloss", [(0, 0), (.036, .035), (0, .075)], 6.15 + .07 * math.cos(k), -2.9 + .07 * math.sin(k), FLOOR + .78 + .02 * (k % 3), 5, limit=100, tint=LEMON)
    kitchen(m, 3.5, -2.9, -90, 2.6, "stone", "#55524e", "#efece4", "teak")
    for y in (-3.5, -2.9, -2.3):
        stool(m, 4.25, y, FLAME)
    for y, t, paint, stripe in ((-2.45, 3, LEMON, WHITE), (-3.25, -4, WHITE, FLAME)):
        with m.at(1., y, FLOOR, turn=-90 + t, tip=-7):
            _board(m, paint, stripe)
    fire_bowl(m, 7.2, -6.1)
    for x, y, t in ((6., -6.1, -90), (8.4, -6.1, 90), (7.2, -5., 180), (7.2, -7.2, 0)):
        round_chair(m, x, y, t, FLAME if x in (6., 8.4) else WHITE)


def _board(m, tint, stripe, long=3.05, wide=.38):
    """A paddle board standing on its tail against a wall, its bottom and its fins to us, its nose bent back. 220 triangles."""
    t, across = np.linspace(0, 1, 13)[:, None], np.array([[-1, -.9, -.25, .25, .9, 1.]])
    half, bend = wide * np.sin(np.pi * (t * .97 + .03) ** .8) ** .45, .2 * t ** 4
    face = np.stack([half * across, bend - .1 * (1 - across ** 8), long * t + 0 * across], -1)
    for a, b, paint in ((0, 3, tint), (2, 4, stripe), (3, 6, tint)):
        m.grid("gloss", face[:, a:b], tint=paint)
    m.grid("gloss", np.stack([half * across[:, ::-1], bend + 0 * across, long * t + 0 * across], -1), tint=tint)
    for x in (-.14, 0, .14):
        blocks(m, "gloss", [(x - .006, -.2 + .05 * (x != 0), .24)], [(x + .006, -.09, .36)], "lrktb", "#1d1f22")


def _place(m, x, y, s):
    """A place laid at table: a plate, a folded napkin, a glass turned over, as it has been laid every evening for a year. 50 triangles."""
    disc(m, "gloss", x, y, FLOOR + .752, .13, WHITE, seg=12), disc(m, "gloss", x, y, FLOOR + .755, .085, "#d8d5cc", seg=10), lathe(m, "glass", [(.036, 0), (.03, .1), (0, .1)], x - .2, y - .1 * s, FLOOR + .745, 7, limit=60)
    m.quads("gloss", [[(x + .17, y - .09, FLOOR + .75), (x + .25, y - .09, FLOOR + .75), (x + .25, y + .09, FLOOR + .75), (x + .17, y + .09, FLOOR + .75)]], tint=FLAME)


def _table_tennis(m, x, y, z, turn=0.):
    """A table of steel for the sea air, white lines on orange, two bats and a ball where the last game stopped. 150 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-1.37, -.7625, .72), (1.37, .7625, .76), bevel=.006, tint=FLAME)
        laid_flat(m, "gloss", np.array([(-1.362, -.755, -1.325, .755), (1.325, -.755, 1.362, .755), (-1.325, -.755, 1.325, -.718), (-1.325, .718, 1.325, .755), (-1.325, -.01, 1.325, .01)]), .7635, tint=WHITE)
        box(m, "steel", (-.012, -.86, .76), (.012, .86, .9), bevel=0, hide="b", tint="#dfe3e2"), box(m, "gloss", (-.014, -.86, .895), (.014, .86, .91), bevel=0, tint=WHITE)
        for s in (-1, 1):
            box(m, "stucco", (s * .8 - .09, -.45, 0), (s * .8 + .09, .45, .72), bevel=.01, hide="bt", tint="#cfcbc2")
            disc(m, "gloss", s * .95, .3 * s, .7725, .078, "#a5281f" if s > 0 else "#1d1f22"), box(m, "teak", (s * .95 - .014, .3 * s + .07, .764), (s * .95 + .014, .3 * s + .17, .778), bevel=0, hide="b", tint=None)
        lathe(m, "gloss", [(0, 0), (.02, .02), (0, .04)], .5, -.2, .764, 6, limit=100, tint=WHITE)


def _service(m):
    """The way round to the terrace by the east wall, behind a screen of teak: the coolers are on the roof, for a path that one can't walk is none."""
    jointed(m, 8.5, -1.08, HALF - RIM, 7.3, tint=PALE), floor(m, "stone", [(RIM - HALF, -1.08), (-9., -1.08), (-9., 7.3), (RIM - HALF, 7.3)], FLOOR, cut=2., tint=PALE)
    planted(m, 8.5, 2.9, 8.84, 7.2, "shade", .6, "l", kerb=None)
    with m.along((9.72, 1.6), (9.72, 7.2)):
        battens(m, 0, 5.6, FLOOR, FLOOR + 1.5, .14, .045, .06, -.02, TEAK)
