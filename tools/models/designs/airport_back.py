"""The sides of the terminal that no traveller looks at: where the bags go out on belts, and the yard behind the kitchens."""
import numpy as np

from parts import fittings, household, lamps, rooftop, steel, steel_more, street, wear
from parts.resort import suitcase
from shop.solids import beam, box, rod

from .airport_apron import train
from .airport_plan import FLOOR, TEAL, WHITE, words
from .airport_wings import LONG, SPOTS, TOP, apron_wall


def bags(m):
    """Three roller doors, two of them open on a belt that comes out under a roof; trolleys, and bags that missed their plane."""
    doors = [(SPOTS[k] - 1.45, FLOOR, SPOTS[k] + 1.45, 3.1) for k in (1, 2, 3)]
    apron_wall(m, doors, 4)
    upstairs(m, SPOTS[4])
    for k, (a, _, b, top) in enumerate(doors):
        x = (a + b) / 2
        steel_more.roller(m, x, FLOOR, b - a, top - FLOOR, 0, open=(.62, .0, .7)[k], tint="#9aa39f", age=.7, plain=True)
        words(m, f"{k + 1}", "block", (.5, .5), a - .42, 2.4, TEAL, -.006, "paint")
        if k != 1:
            belt(m, x)
            store(m, a, b, top)
    a, b = doors[0][0] - .4, doors[2][2] + .4
    box(m, "gloss", (a, -2.0, 3.42), (b, 0, 3.52), bevel=.01, hide="f", cut=2.4, tint=WHITE)
    box(m, "gloss", (a, -2.06, 3.3), (b, -1.98, 3.58), bevel=.01, cut=3, tint=TEAL)
    for x in np.linspace(a + .3, b - .3, 5):
        beam(m, "steel", (x, 0, 4.1), (x, -1.9, 3.55), .04, .04, bevel=0, tint=WHITE)
    lamps.tube_light(m, (a + b) / 2, -1.0, 3.42, 1.5)
    for k in (0, 4):
        for s in (-1, 1):
            fittings.bollard(m, SPOTS[1 + k // 2] + s * 1.75, -.5, FLOOR, "pipe", .9, "#dca63a")
    steel_more.steel_door(m, SPOTS[5] - 1.95, FLOOR, .95, 2.1, y=-.08, tint=TEAL)
    suitcase(m, SPOTS[2] + .7, -.5, FLOOR, 20, tint="#8a3b32"), suitcase(m, SPOTS[2] + .1, -.42, FLOOR, -8, tint="#2f5d7c", h=.55)
    hazard(m, a, b)
    with m.at(6.3, -4.2, 0, turn=-2):
        train(m)
    for x in (.9, LONG - .9):
        lamps.floodlight(m, x, -.02, 7.2, .34, 42, heads=2, lights=x > 1)


def store(m, a, b, top):
    """The bare room one looks into under a door that is rolled up."""
    for q in ([(a, 3, FLOOR), (b, 3, FLOOR), (b, 3, top), (a, 3, top)], [(a, .0, FLOOR), (a, 3, FLOOR), (a, 3, top), (a, .0, top)], [(b, 3, FLOOR), (b, 0, FLOOR), (b, 0, top), (b, 3, top)],
              [(a, 0, top), (a, 3, top), (b, 3, top), (b, 0, top)], [(a, 0, FLOOR + .004), (b, 0, FLOOR + .004), (b, 3, FLOOR + .004), (a, 3, FLOOR + .004)]):
        m.quads("cement", [q], tint="#8f8a7d")
    for k, paint in enumerate(("#8a3b32", "#2f5d7c", "#54544f", "#c98a3c")):
        box(m, "plastic", (a + .3 + k * .55, 2.2, FLOOR), (a + .75 + k * .55, 2.6, FLOOR + .5 + .2 * (k % 2)), bevel=.03, tint=paint)


def upstairs(m, x):
    """A steel stair along the wall to the crew's room."""
    top, out = 4.43, 1.15
    steel_more.steel_door(m, x, top, 1., 2.12, tint=TEAL)
    steel.grating(m, x - .9, -out, x + .9, -.02, top, along="x", plain=True, tint="silver")
    for y in (-out, -.06):
        beam(m, "steel", (x - .9, y, top - .1), (x + .9, y, top - .1), .07, .18, bevel=0, tint="#55605f")
    for u in (-.85, .85):
        beam(m, "steel", (x + u, -out + .04, FLOOR), (x + u, -out + .04, top - .15), .09, .09, (0, 1, 0), 0, tint="#55605f")
    run = 4.75
    with m.at(x + .9 + run, -out / 2 - .02, FLOOR, turn=90):
        steel.stair(m, top - FLOOR, run, .95, tint="#55605f", plain=True)
    steel.guard(m, [(x + .9, -out, top), (x - .9, -out, top), (x - .9, -.05, top)], plain=True)
    lamps.bulkhead(m, x - .8, 0, top + 2.3, lights=False, plain=True)


def belt(m, x):
    """A belt on rollers, and what rides on it."""
    y0, y1 = .5, -1.9
    for s in (-1, 1):
        beam(m, "steel", (x + s * .48, y0, FLOOR + .55), (x + s * .48, y1, FLOOR + .42), .06, .2, bevel=.005, tint="#6c7674")
        for y in (-.4, -1.7):
            beam(m, "steel", (x + s * .48, y, FLOOR), (x + s * .48, y, FLOOR + .4), .06, .06, (0, 1, 0), 0, tint="#6c7674")
    m.quads("rubber", [[(x - .44, y1, FLOOR + .5), (x + .44, y1, FLOOR + .5), (x + .44, y0, FLOOR + .63), (x - .44, y0, FLOOR + .63)]], tint="#3a3b3c")
    rod(m, "rubber", (x - .44, y1, FLOOR + .45), (x + .44, y1, FLOOR + .45), .06, 8, tint="#3a3b3c")
    with m.at(x, -1.0, FLOOR + .56, tip=90, turn=8):
        suitcase(m, 0, 0, -.0, tint=m.pick(("#c98a3c", "#4f7d57", "#a4476a")))


def hazard(m, a, b):
    """Yellow lines on the ground where the carts pull up."""
    for x in np.arange(a, b, 1.5):
        with m.at(0, 0, FLOOR + .003):
            m.quads("paint", [[(x, -.95, 0), (x + .9, -.95, 0), (x + .9, -.83, 0), (x, -.83, 0)]], tint="#cfa53a")


def kitchens(m):
    """The cafeteria's back door, its bins, gas bottles in a cage, a duct up the wall gone black at the top, and the chair the cook smokes in."""
    apron_wall(m, [(SPOTS[1] - .55, FLOOR, SPOTS[1] + .55, 2.35), (SPOTS[4] - 1.3, FLOOR, SPOTS[4] + 1.3, 2.9)])
    steel_more.steel_door(m, SPOTS[1], FLOOR, 1.1, 2.23, tint="#7c8f8a")
    steel_more.roller(m, SPOTS[4], FLOOR, 2.6, 2.78, 0, open=0., tint="#a3a69e", plain=True)
    lamps.bulkhead(m, SPOTS[1], 0, 2.9, age=.7)
    for k, paint in enumerate(("#3b5a46", "#3b5a46", "#2f5b94")):
        street.wheelie_bin(m, SPOTS[0] + k * .72 - 1.2, -.45, FLOOR, 180 + m.rnd(-9, 9), paint, ajar=(4, 30, 4)[k])
    x = SPOTS[2] + 1.85
    box(m, "seam", (x - .3, -.62, 2.3), (x + .3, -.05, TOP + .9), bevel=.02, cut=1.2, tint="#a8aaa2")
    for z in (3.4, 5.2, 7.0):
        box(m, "steel", (x - .34, -.66, z), (x + .34, 0, z + .05), bevel=0, tint="#8b8e88")
    wear.stain(m, "soot", x, 4.9, .56, 2.4, .8, y=-.63)
    household.gas_bottles(m, SPOTS[3] - .2, -.4, FLOOR)
    household.plastic_crate(m, SPOTS[1] + 1.1, -.4, FLOOR)
    rooftop.split(m, SPOTS[5] - .4, 3.32, drop=.05)          # on the slab over the window
