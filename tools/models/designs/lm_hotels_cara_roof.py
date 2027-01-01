"""What is on top of La Caracola: a bar under green timbers that one sees from the street as lights and palm leaves, a small tower for the lift, and on the far side the machines."""
import numpy as np

from parts import barroom, furniture, furniture_light, gardens, lamps, rooftop, signs_more
from parts.arched import Arched
from parts.doors import Door
from parts.shopfront import counter
from parts.wear import stain
from shop.solids import beam, box, floor

from .lm_hotels_cara_plan import BACK, DECK, GATE, GREEN, LEFT, LOBBY, SHOP, STYLE, TRIM, WALL
from .lm_hotels_kit import girdle, hipped, wall

HOUSE = (4.2, 10.8, -2.6, 2.9)                                          # the lift's tower: left, right, back, front
EAVE = 24.7
PERGOLA = (-16.4, 1.2, 5.6, 9.1)


def roof(m):
    w = GATE - .02
    floor(m, "tar", [(LEFT + w, BACK + w), (LOBBY - w, BACK + w), (LOBBY - w, 3.4), (LEFT + w, 3.4)], DECK, cut=2.5, tint="#b9b4a8")
    floor(m, "terracotta", [(LEFT + w, 3.4), (LOBBY - w, 3.4), (LOBBY - w, SHOP - w), (LEFT + w, SHOP - w)], DECK, cut=2.)
    house(m)
    pergola(m)
    party(m)
    machines(m)


def house(m):
    """The lift comes up in a little tower of its own, with arched windows, a tiled hat, and the year."""
    x0, x1, y0, y1 = HOUSE
    small = lambda: Arched(.9, 1.7, "sash", panes=(2, 2), wall=("stucco", WALL), trim=TRIM, wide=.12, key=True, room="hotel", plain=True)
    door = Door(1.1, 2.2, "glass", GREEN, double=False, room="lobby", transom=.3, step=False)
    sides = (((x1, y0), (x1, y1), [(1.6, DECK + 1.1, small()), (3.9, DECK + 1.1, small())]),
             ((x1, y1), (x0, y1), [(1.5, DECK + 1.1, small()), (3.3, DECK, door), (5.1, DECK + 1.1, small())]),
             ((x0, y1), (x0, y0), [(1.6, DECK + 1.1, small()), (3.9, DECK + 1.1, small())]),
             ((x0, y0), (x1, y0), []))
    for a, b, units in sides:
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            wall(m, long, DECK, EAVE, units, WALL, .3, 2.)
            if len(units) == 3:
                signs_more.painted(m, "1926", 3.3, DECK + 2.9, .34, "roman", GREEN, left=.95)
    girdle(m, [(x1, y0), (x1, y1), (x0, y1), (x0, y0)], EAVE - .42, .32, .15, "cornice", TRIM, closed=True)
    hipped(m, x1 - x0, y1 - y0, EAVE, .42, STYLE, .5, (x0 + x1) / 2, (y0 + y1) / 2)


def pergola(m):
    """Green timbers on white posts along the front, and under them the counter."""
    x0, x1, y0, y1 = PERGOLA
    z = DECK + 2.75
    for x in np.linspace(x0, x1, 6):
        for y in (y0, y1):
            box(m, "gloss", (x - .08, y - .08, DECK), (x + .08, y + .08, z), bevel=.01, hide="b", tint=TRIM)
            box(m, "gloss", (x - .13, y - .13, DECK), (x + .13, y + .13, DECK + .22), bevel=.01, hide="b", tint=TRIM)
    for y in (y0, y1):
        beam(m, "gloss", (x0 - .5, y, z + .1), (x1 + .5, y, z + .1), .09, .2, bevel=.008, cut=5., tint=GREEN)
    for x in np.linspace(x0 - .35, x1 + .35, 26):
        beam(m, "gloss", (x, y0 - .55, z + .27), (x, y1 + .75, z + .27), .05, .15, bevel=0, cut=9., tint=GREEN, vary=.05)
    for k, (a, b) in enumerate(((x0 + 1., x0 + 5.5), (x1 - 6.2, x1 - 1.4))):         # two lengths of canvas pulled over it
        n = 9
        xs = np.linspace(a, b, n)
        for p, q in zip(xs, xs[1:]):
            sag = lambda v: z + .4 + .03 * np.sin(v * 9)
            m.quads("canvas", [[(p, y0 - .2, sag(p)), (q, y0 - .2, sag(q)), (q, y1 + .3, sag(q)), (p, y1 + .3, sag(p))]], tint="#efe6d0", vary=.02)


def party(m):
    """The counter, its stools, tables with umbrellas, palms in tubs, bulbs on a wire, and the only clock in town that is right at sunset."""
    x0, x1, y0, y1 = PERGOLA
    with m.at(0, 0, DECK):
        counter(m, ((-4.2, 7.1), (-11., 7.1)), front="bamboo", tint="#c9a673", top="varnish", rail=False)
        for k in range(6):
            furniture_light.stool(m, -10.3 + 1.1 * k, 7.85, 0, .76, tint="white")
        barroom.drinks(m, [(-5.3, 7.2), (-8.1, 7.25)], 1.21)
        for x, y, tints, up in ((3.4, 7.2, (GREEN, TRIM), True), (8.0, 7.6, (GREEN, TRIM), True), (12.6, 6.6, (GREEN, TRIM), True), (14.9, 3.2, (GREEN, TRIM), False)):
            furniture.umbrella(m, x, y, 0, 1.5, 2.7, "round", tints, up=up, plain=True)
            furniture_light.round_table(m, x + .02, y, .01, .42, tint="white", things=2)
            for a in (30, 150, 270):
                furniture_light.chair(m, x + .85 * np.cos(np.radians(a)), y + .85 * np.sin(np.radians(a)), 0, a + 90, tint="white")
        for x, y, h in ((15.9, 8.9, 2.9), (-16.6, 9.0, 2.6), (-.4, 9.0, 2.3), (15.9, 4.8, 2.2)):
            with m.at(x, y, 0, turn=40 * x, size=1.7):
                gardens.potted(m, "areca", "glazed", tint="teal", plain=True)
    z = DECK + 3.1
    for x in (5.6, 15.8):
        box(m, "gloss", (x - .04, 8.9, DECK), (x + .04, 8.98, z + .05), bevel=0, hide="b", tint=TRIM)
    lamps.string_lights(m, ((x0, y1 - .2, z - .45), (-6, y1 - .2, z - .45), (x1, y1 - .2, z - .3), (5.6, 8.94, z), (10.6, 8.94, z + .05), (15.8, 8.94, z)), .3, .6, plain=True, lights=False)
    lamps.string_lights(m, ((15.8, 8.94, z), (10.9, 3.0, DECK + 3.2)), .3, .6, plain=True, lights=False)
    with m.at(-7.6, 6., DECK + 2.45):
        lamps.globe(m, 0, 0, 0, .14, 0, .3)


def machines(m):
    """Cooling, the kitchen's chimney, the water, and what brings the wrestling from Havana."""
    for x, y, t in ((-15, -2.6, 0), (-12.6, -2.4, 4), (-15, .2, 0), (-12.4, .3, 90)):
        with m.at(x, y, DECK, turn=t):
            rooftop.condenser(m, 1., 1., .95)
    with m.at(-7.8, -1.9, DECK):
        rooftop.packaged(m, 2.3, 1.4, 1.2)
    with m.at(14.1, -1.8, DECK):
        rooftop.tank(m, "wood", 1.15, 1.9, 1.35)
    with m.at(-2.7, -2.7, DECK):
        rooftop.stack(m, "cowl", 1.5, .2, 0, "tar")
    with m.at(2.6, -.4, DECK):
        rooftop.vent(m, .5, .05, 0, "tar")
    with m.at(5.1, -1.7, EAVE + .55):
        rooftop.aerial(m, 2.3, 0, "tar", guys=False)
    with m.at(-9.8, 1.4, DECK):
        rooftop.hatch(m, ajar=0)
    rooftop.puddle(m, -4.6, .9, DECK + .002, 2., 1.1)
    for _ in range(7):
        stain(m, m.pick(("blot", "moss", "rustrun")), m.rnd(-16, 3), m.rnd(-3.6, 2.6), 1.4, .9, .35, DECK + .001, flat=True)
