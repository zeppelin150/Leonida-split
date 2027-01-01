"""Outside at Casa Salina: a raised pool along the glass, sun beds and a fire bowl on the terrace, white boxes of green, and a second terrace on the roof."""
import math

import numpy as np

from parts import beach, cloth, fittings, furniture, furniture_light, gardens, lamps, planting, plants, plants_more, pools, porch, rooftop, signs, smart, street as road
from parts.household_more import sandals
from parts.modern import bars
from parts.mouldings import blocks
from shop.solids import box, lathe, rod

from . import owned_rooms as own
from .owned_modern_rooms import CLAY
from .owned_modern_plan import BRONZE, DECK, EDGE, EYE, FRONT, HALF, PINK, POOL, ROOF, SALT, SEA, SHELL, TEAK, TRAV, WHITE


def terrace(m):
    """Pale stone to the edge, the pool a hand's breadth above it, two steps down to the sand."""
    a, b, c, d = POOL
    pools.raised_pool(m, [(b, c), (b, d), (a, d), (a, c)], DECK + .28, (-HALF, FRONT, HALF, EDGE), .28, .07, .3, "travertine", TRAV, None, ground="travertine", floor=TRAV, wet="#6fd0cb", deep=("#e9fbf2", "#4fb3bd"))
    pools.pool_lamps(m, ((a + 2.2, c, 0), (b - 2.2, c, 0)), .38)
    for p, q in (((HALF, EDGE), (-HALF, EDGE)), ((-HALF, EDGE), (-HALF, FRONT)), ((HALF, FRONT), (HALF, EDGE))):
        with m.along(p, q):
            box(m, "travertine", (-.03, -.05, DECK - .07), (math.dist(p, q) + .03, 0, DECK + .002), bevel=.008, hide="f", tint=TRAV)
            m.grid("stucco", [[(x, -.0, z) for x in np.linspace(0, math.dist(p, q), 9)] for z in (-.5, 0, DECK - .07)], tint=WHITE)
    m.quads("travertine", [[(-HALF, FRONT + .002, .28), (HALF, FRONT + .002, .28), (HALF, FRONT + .002, DECK), (-HALF, FRONT + .002, DECK)]], tint=TRAV)          # the step up from the house's floor
    porch.steps(m, 2.8, DECK, 4.6, EDGE, 0, 0, stuff="travertine", tint=TRAV, going=.42, riser=.18, solid=True)
    seats(m), evening(m), foreground(m)


def seats(m):
    """Where one lies, and where one sits when the sun has gone."""
    with m.at(0, 0, DECK):
        for k, x in enumerate((3.0, 4.35)):
            furniture_light.sunbed(m, x, 7.9 - .0, 0, 6 * k - 3, SALT, TEAK, 34, (PINK, SEA)[k], SEA if k else None, stuff="teak")
        furniture_light.round_table(m, 3.68, 7.5, 0, .2, .42, SALT, "gloss", "charcoal", 2)
        furniture.umbrella(m, 2.2, 8.9, 0, 1.45, 2.5, "square", (SALT,), pole="#b9a284")
        fire_bowl(m, 8.3, 8.1)
        pouf(m, 8.0, 9.0, PINK), pouf(m, 7.2, 8.2, "#d9a441"), furniture_light.sofa(m, 9.9, 7.7, 0, 1.5, 90, SALT, "teak", TEAK, (SEA,))
        with m.at(9.9, 7.7, 0, turn=90):          # its cushions would come out through its back
            box(m, "teak", (-.8, -.56, .1), (.8, -.48, .74), bevel=.008, tint=TEAK)
        sandals(m, 1.2, 8.3, 0, 250, "coral"), cloth.dropped(m, 1.5, 6.6, .002, .8, 1.5, "plain", PINK, -12, .25, SALT, "ends")


def evening(m):
    """What stands about: lanterns along the pool, towels in a roll, an air bed adrift, a grill under the slab, boards against the wall."""
    a, b, c, d = POOL
    for x in (a + .6, a + 4.2, b - .5):
        lamps.hurricane(m, x, d + .17, DECK + .28, 20 * x, "#2f6f74", lights=False)
    beach.lilo(m, -4.9, 7.3, DECK + .225, 62, tints=(PINK, SALT)), pools.pool_ladder(m, a + 1.1, c, DECK + .28, 0, deep=.4, steps=1)
    with m.at(0, 0, DECK):
        cloth.rolled(m, 5.35, 7.2, .3, 4, 2, .06, .32, (SALT, SEA, PINK)), box(m, "teak", (5.05, 6.95, 0), (5.65, 7.45, .3), bevel=.008, hide="b", tint=TEAK)
        furniture.barbecue(m, 5.95, 5.1, 0, 180)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        for k, (x, tint, second) in enumerate(((18.95, SALT, SEA), (19.5, PINK, SALT))):
            with m.facing((x, -.16, DECK + 1.1), (1, 0, 0), (0, 0, 1)):
                beach.surfboard(m, 0, 0, 0, 4 * k - 2, 2.1, tint, second, ("line", "dipped")[k])


def foreground(m):
    """Low growth at the foot of the terrace on both sides of the steps, sea oats and stones."""
    for x0, x1 in ((-10.4, 2.9), (6.3, 10.4)):
        planting.thicket(m, [(x1, EDGE + .08), (x1, EDGE + 1.05), (x0, EDGE + 1.2), (x0, EDGE + .08)], "beach", .55, back=(3,), dense=.8, standing=1.6)
    for x, y, r in ((3.0, 10.35, .28), (6.35, 10.3, .33), (6.9, 10.45, .2), (-9.9, 10.5, .3)):
        gardens.stone(m, (x, y, .05), r, "coral", "bone")
    with m.at(11.2, 1.9):
        plants_more.bismarck(m, 1.5, .3, 11)
    with m.at(11.3, 3.4):
        gardens.spiky(m, "agave", 1.0)


def pouf(m, x, y, tint):
    """A round seat wound out of rope."""
    lathe(m, "wicker", [(0, 0), (.2, 0), (.27, .08), (.29, .2), (.26, .33), (.17, .4), (0, .41)], x, y, 0, 18, limit=60, tint=tint)


def fire_bowl(m, x, y):
    """A dish of concrete with lava stones and a small flame."""
    lathe(m, "concrete", [(0, 0), (.2, 0), (.3, .06), (.48, .3), (.5, .34), (.44, .34), (.34, .26), (0, .24)], x, y, 0, 22, tint="#8d877c")
    for k in range(9):
        a, r = k * 2.4, .1 + .2 * (k % 3) / 2
        gardens.stone(m, (x + r * math.cos(a), y + r * math.sin(a), .25), .055, "stone", "#4a4540", plain=True)
    for k in range(8):
        a, r = k * 2.4, .03 + .035 * (k % 4)
        own.flame(m, x + r * math.cos(a), y + r * math.sin(a), .27, .42 - 2. * r + m.rnd(-.05, .05), 40 * k)


def planter(m, x0, y0, x1, y1, z0, z1, mix, high, wall=.07):
    """A white box full of green."""
    for lo, hi in (((x0, y0), (x1, y0 + wall)), ((x0, y1 - wall), (x1, y1)), ((x0, y0 + wall), (x0 + wall, y1 - wall)), ((x1 - wall, y0 + wall), (x1, y1 - wall))):
        box(m, "stucco", (*lo, z0), (*hi, z1), bevel=.008, hide="b", tint=WHITE)
    with m.at(0, 0, z1 - .07):
        planting.thicket(m, [(x1 - wall, y0 + wall), (x1 - wall, y1 - wall), (x0 + wall, y1 - wall), (x0 + wall, y0 + wall)], mix, high, dense=.9)


def garden(m):
    """The palm that was there first, in its box under the hole; the name on the wall; green along the other end."""
    x, y, r = EYE
    planter(m, x - 1.0, FRONT + .25, x + 1.0, y + .85, DECK, DECK + .42, "shade", .55)
    plants_more.palm(m, 6.35, (.3, .2), 21, 1.6, .1, 5, 4, x, y - .05, DECK + .3, 200)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        signs.raised(m, "SALINA", .3, 1.45, 1.72, "slab", BRONZE, deep=.03, off=.02, rust=0.)
    planter(m, -10.35, 5.0, -9.5, 9.3, DECK, DECK + .45, "show", .8)
    for p, q in ((-1.35, 4.8), (.72, 4.85)):
        with m.at(p, q, DECK):
            gardens.potted(m, "snake", "glazed", .42, .5, tint=CLAY)
    sides(m)
    with m.along(*SHELL.line("back")):
        fittings.meter(m, 18.6, 0, 1.6, top=3.6), fittings.tap_and_hose(m, 7.8, 0, .8, age=.05)
        for s in (12.1, 18.0 - .9):
            rooftop.split(m, s, .3, drop=.2)


def sides(m):
    """Green that hides the foot of the house on the three sides away from the water, and a shower for sandy feet."""
    planting.thicket(m, [(-10.55, -9.3), (-10.55, 4.3), (-11.25, 4.3), (-11.25, -9.3)], "shade", .9, back=(0,), dense=.8)
    planting.thicket(m, [(-10.3, -9.55), (-10.3, -10.1), (-3.2, -10.1), (-3.2, -9.55)], "wild", .8, back=(2,), dense=.8)
    with m.at(-9.95, 7.1, DECK + .35, turn=90):
        plants.traveller(m, 3.2, 14)
    with m.at(9.9, 5.15, DECK):
        gardens.potted(m, "agave", "bowl", .6, tint=SALT)
    with m.at(1.35, 6.75, DECK):
        gardens.potted(m, "agave", "bowl", .7, tint=CLAY)
    yard(m)


def yard(m):
    """The wall away from the water, in its own frame (x = 10.5 - the house's): a shower for sandy feet, a screen of teak with the bins behind it, a climber at the
    window of the bedroom, and a path of square stones between them."""
    with m.along(*SHELL.line("back")):
        with m.at(9.65, 0):
            shower(m)
        bins(m)
        with m.at(.35, 0, 0):
            plants.climber(m, 4.2, 3.2, "magenta", .72, green=.35, foot=.3, plain=True)
        for k in range(12):
            box(m, "travertine", (1.2 + .98 * k, -1.5 + .05 * (k % 2), -.1), (1.98 + .98 * k, -.97 + .05 * (k % 2), .03), bevel=.008, hide="b", tint=TRAV, vary=.04)
    planting.thicket(m, [(10.3, -10.45), (10.3, -9.62), (6.0, -9.62), (6.0, -9.95)], "show", .7, back=(1,), dense=.9, standing=.5)


def shower(m):
    slats = np.arange(0, 1.3, .1)
    blocks(m, "teak", [(x, -.04, .05) for x in slats], [(x + .08, 0, 2.5) for x in slats], "klrt", "#c9bba6", .08, grain=True), box(m, "stone", (-.05, -.9, -.1), (1.35, 0, .05), bevel=.01, tint=TRAV)
    rod(m, "chrome", (.65, -.07, .9), (.65, -.07, 2.3), .014, 7), rod(m, "chrome", (.65, -.07, 2.3), (.65, -.34, 2.34), .012, 7), lathe(m, "chrome", [(0, 0), (.1, 0), (.1, .012), (0, .03)], .65, -.34, 2.3, 14)


def bins(m):
    """Two bins behind boards on three sides."""
    rows = np.arange(.08, 1.25, .11)
    blocks(m, "teak", [(5.15, -.95, z) for z in rows], [(7.05, -.92, z + .085) for z in rows], "fklrtb", "#c9bba6", .08, grain=True)
    for s in (5.15, 7.02):
        blocks(m, "teak", [(s, -.9, z) for z in rows], [(s + .03, -.02, z + .085) for z in rows], "fklrtb", "#c9bba6", .08, grain=True)
    road.wheelie_bin(m, 5.65, -.45, 0, 0, "#4a4f4c"), road.wheelie_bin(m, 6.45, -.45, 0, 3, "#2f6f74")


def rail(m, points, z, high=1.02):
    """Sheets of glass in a low shoe with a thin cap."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        n = max(1, round(long / 1.5))
        with m.along(a, b):
            bars(m, "steel", [(0, z, long, z + .09), (0, z + high, long, z + high + .03)], -.03, .03, "", back=True, tint=BRONZE)
            w = long / n
            smart.sheet(m, [[(k * w + .012, 0, z + .09), ((k + 1) * w - .012, 0, z + .09), ((k + 1) * w - .012, 0, z + high), (k * w + .012, 0, z + high)] for k in range(n)], fade=.3)


def boards(m):
    """Teak boards from the room on the roof to the edge over the pool."""
    x0, y0, x1, y1 = -9.9, -3.4, 2.0, 5.5
    n = round((y1 - y0) / .16)
    lo = [(x0, y0 + .16 * k, ROOF + .004) for k in range(n)]
    blocks(m, "teak", lo, [(x1, b + .152, c + .05) for _, b, c in lo], "tkf", "#c9bba6", .08, grain=True)
    for x in (x0, x1):
        box(m, "teak", (x - .02, y0, ROOF), (x + .02, y1, ROOF + .056), bevel=0, hide="b", tint="#b5a58e")


def roof_terrace(m):
    """A second terrace, with a table in the shade of a sail, a row of boxes with sea oats, and the machines behind a screen at the back."""
    boards(m), ballast(m)
    z = ROOF + .055
    rail(m, [(10.25, -8.2), (10.25, 6.65), (2.45, 6.65), (2.45, 5.75), (-10.75, 5.75), (-10.75, -9.55), (10.25, -9.55)], ROOF)
    with m.at(0, 0, z):
        furniture_light.table(m, -1.0, 2.3, 0, 2.2, .95, .74, 0, TEAK, "teak")
        for s in (-1, 1):
            for v in (-.65, .05, .7):
                furniture_light.chair(m, -1.0 + v, 2.3 + .78 * s, 0, 180 * (s > 0) + 4 * v, TEAK, "garden", SALT, "teak")
        for k, x in enumerate((-8.3, -6.9)):
            furniture_light.sunbed(m, x, 3.0, 0, 4 * k - 2, SALT, TEAK, 38, (SEA, "#d9a441")[k], stuff="teak")
        own.bowl(m, -1.0, 2.3, .74, .2, .08, SEA, "#8fa84a")
        for v in (-1.65, -.95, -.3):
            own.plate(m, v, 2.02, .74, .13, SALT), own.plate(m, v, 2.58, .74, .13, SALT)
        furniture.rug(m, -7.6, 2.9, 0, 3.0, 2.6, 0, "burlap", "#d8c8a8", fringe=None)
    lamps.string_lights(m, [(-3.3, -2.7, 6.3), (1.95, 4.8, 6.2), (-3.4, 4.9, 6.5)], .3, .45, lights=False)
    shade(m)
    planter(m, -4.9, 4.6, 1.2, 5.2, ROOF + .05, ROOF + .5, "beach", .5), planter(m, 2.8, -1.9, 3.5, 2.5, ROOF, ROOF + .45, "beach", .6)
    for x in (3.9, 5.7, 7.5):
        with m.at(x + .9, -4.6, ROOF):
            rooftop.solar(m, 1, 3, on="membrane")
    with m.at(5.6, -8.0, ROOF):
        machines(m)


def ballast(m):
    """Pale gravel on the flat of the roof, and a path of square stones from the stair to the boards."""
    z = ROOF + .02
    m.quads("grit", [[(3.6, -9.4, z), (10.15, -9.4, z), (10.15, 4.3, z), (3.6, 4.3, z)], [(-10.6, -9.4, z), (3.6, -9.4, z), (3.6, -9.05, z), (-10.6, -9.05, z)]], tint="#e6dccb")
    for k in range(9):
        box(m, "travertine", (9.15 - .78 * k, -3.2 + .05 * (k % 2), ROOF), (9.85 - .78 * k, -2.5 + .05 * (k % 2), ROOF + .05), bevel=.006, hide="b", tint=TRAV, vary=.04)
    for k in range(7):
        box(m, "travertine", (9.15, -8.9 + .8 * k, ROOF), (9.85, -8.2 + .8 * k, ROOF + .05), bevel=.006, hide="b", tint=TRAV, vary=.04)


def shade(m):
    """A sail stretched from the room on the roof to two posts."""
    a, b, c, d = (-3.2, -2.6, 6.55), (2.0, -1.2, 6.9), (1.9, 4.9, 6.35), (-3.4, 4.9, 6.8)
    for p in (b, c, d):
        rod(m, "steel", (p[0] * 1.02, p[1] * 1.01, ROOF), (p[0] * 1.02, p[1] * 1.01, p[2] + .1), .045, 10, tint=BRONZE)
    cloth.tarp(m, (d, c, b, a), .35, SALT, "plain", 8, 4.)


def machines(m):
    """Two machines for the cold air and a screen of slats before them."""
    for x in (-1., .4):
        with m.at(x, 0):
            rooftop.condenser(m, on="membrane")
    slats = np.arange(-2., 1.6, .12)
    blocks(m, "teak", [(s, .75, .05) for s in slats], [(s + .07, .79, 1.15) for s in slats], "klrtf", "#b5a58e", .08, grain=True)
