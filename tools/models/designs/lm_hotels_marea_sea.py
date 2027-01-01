"""Casa Marea to the sea: eleven arches under blue canvas, a long roof terrace on them, a garden floor between the wings with a pool on one side and a wedding on the other."""
import numpy as np

from parts import arcades, barroom, cloth, furniture, furniture_light, gardens, lamps, mouldings, plants, pools, resort, stone, tops
from parts.beach import swim_ring
from parts.porch_more import ceiling
from parts.wear import stain
from shop.solids import box, floor

from .lm_hotels_kit import dome, ledge
from .lm_hotels_marea_plan import ARCADE, DEEP, FIRST, GROUND, HALF, PATIO, SEA, SHORE, TRIM, WALL, corner

END = 21.38                                                             # where the arcade runs into the wings
SPRING, HIGH = 2.62, FIRST - .1
CANVAS = "#3d6ca8"
POOL = (-16.2, -11.2, -6.2, -7.)                                        # left, near the sea, right, near the house


def sea(m):
    arcade(m)
    roofed(m)
    patio(m)
    pool(m)
    wedding(m)
    lounge(m)


# the arcade ---------------------------------------------------------------------------------------------------------------------

def arcade(m):
    """Five arches, a wide one with a little gable, five arches."""
    long = 2 * END
    openings = arcades.bays(long, [1] * 5 + [1.25] + [1] * 5, pier=.74, end=.5)
    with m.along((-END, ARCADE), (END, ARCADE)):
        arcades.arches(m, long, HIGH, openings, SPRING, deep=DEEP, tint=WALL, inside=WALL, band_=(.16, .05, "smooth", TRIM), age=.3)
        for k, (a, b) in enumerate(arcades.between(long, openings)):
            arcades.pier(m, a, b, PATIO - .1, SPRING, DEEP, WALL, TRIM, age=.3)
        for k, (a, b) in enumerate(openings):
            x, r = (a + b) / 2, (b - a) / 2
            arcades.keystone(m, x, SPRING + r, .22, .34, tint=TRIM)
            if k not in (5, 9):
                with m.at(x, -.05, SPRING + r + .2):
                    dome(m, r + .16, 1.05, CANVAS, edge="#e9e4d4", rise=r + .1)
        ledge(m, 0, long, HIGH - .3, .3, .18, "shelf", TRIM)
        with m.at(long / 2, 0, 0):
            tops.gablewall(m, tops.scrolled(2.5, HIGH, 7.25), HIGH, WALL, TRIM, thick=DEEP, age=.3)
            mouldings.carved(m, "shell", 0, 6.25, 1.15, y=-.01, bulge=.1, tint=TRIM)


def roofed(m):
    """Under the arches a tiled floor and boards overhead; on top of them the terrace of the first floor, with its rail."""
    x = corner(-HALF)[0]
    ring = [(-END, ARCADE), (END, ARCADE), (x, SEA), (-x, SEA)]
    floor(m, "saltillo", [(-END, ARCADE - .2), (END, ARCADE - .2), (END, ARCADE), (x, SEA), (-x, SEA), (-END, ARCADE)], GROUND, cut=1.4)
    box(m, "stone", (-END, ARCADE - .28, PATIO - .2), (END, ARCADE - .2, GROUND), bevel=.02, hide="bf", cut=1.4, tint=TRIM)
    ceiling(m, ring, HIGH - .12, .62, tint="#cfe0dc")
    floor(m, "terracotta", ring, FIRST, cut=1.6)
    box(m, "smooth", (-END, ARCADE - .1, HIGH - .02), (END, ARCADE + .4, FIRST - .002), bevel=.015, hide="blr", cut=3., tint=TRIM)
    for s in (-1, 1):
        a, b = sorted((s * 2.62, s * (END - .1)))
        arcades.balusters(m, [(a, ARCADE + .2), (b, ARCADE + .2)], FIRST, .88, .42, 3.9, TRIM)
    for x in (-15.3, -7.7, 7.7, 15.3):
        lamps.onion_lantern(m, x, -2., HIGH - .14, .5, 1.35)
    for x in (-11.5, 0, 11.5):
        lamps.ceiling_fan(m, x, -2., HIGH - .14, drop=.5, r=.75, light=False, plain=True, wood="varnish", tint="#6b4a2e")
    for x, t in ((-9.4, "royal"), (9.2, None), (4.2, None)):
        furniture_light.round_table(m, x, -2.1 + 0, FIRST, .4, tint="white", things=2)
        for a in (20, 160, 265):
            furniture_light.chair(m, x + .8 * np.cos(np.radians(a)), -2.1 + .8 * np.sin(np.radians(a)), FIRST, a - 90 + 180, tint="white")
        if t:
            furniture.umbrella(m, x, -2.1, FIRST, 1.35, 2.5, "square", ("white", "white"), plain=True)
    for x in (-14.2, -5.1, 6.6, 13.6):
        with m.at(x, -.75, FIRST):
            gardens.potted(m, "geranium", "clay", plain=True)


# the garden floor -------------------------------------------------------------------------------------------------------------------

def patio(m):
    """Pale slabs from wing to wing, a balustrade along the sea and steps in the middle of it."""
    far, near = 30.2, [(-END, ARCADE - .2), (-30.2, -10.6), (-30.2, SHORE), (30.2, SHORE), (30.2, -10.6), (END, ARCADE - .2)]
    x0, y0, x1, y1 = POOL
    floor(m, "paving", near, PATIO, holes=[(x0 - .3, y0 - .3, x1 + .3, y1 + .3)], cut=1.5, tint="#e6dcc6")
    box(m, "concrete", (-far, SHORE - .02, -.6), (far, SHORE + .3, PATIO - .004), bevel=.02, hide="b", cut=2., tint="#cdbf9c")
    for s in (-1, 1):
        box(m, "concrete", (min(s * far, s * (far - .3)), SHORE + .3, -.6), (max(s * far, s * (far - .3)), -10.4, PATIO - .004), bevel=.02, hide="bk", cut=2., tint="#cdbf9c")
        a, b = sorted((s * 2.1, s * (far - .2)))
        arcades.balusters(m, [(a, SHORE + .2), (b, SHORE + .2)], PATIO, .84, .42, 4.1, TRIM)
        arcades.balusters(m, [(s * (far - .2), SHORE + .2), (s * (far - .2), -11.1)], PATIO, .84, .42, 4.1, TRIM, ends=False)
        tops.vase(m, s * 2.1, SHORE + .2, PATIO + .88, .75, TRIM)
    with m.along((-5, SHORE), (5, SHORE)):
        stone.steps(m, 3.8, PATIO, .3, riser=.15, cheeks=None, x=5, z=-.008, tint="#d8cfb8")
    for _ in range(16):
        stain(m, m.pick(("blot", "moss", "oil", "mud")), m.rnd(-20, 20), m.rnd(SHORE + 1, ARCADE - .8), m.rnd(.8, 2.), m.rnd(.5, 1.1), m.rnd(.2, .45), PATIO + .001, flat=True)
    for x, t in ((-3.4, .0), (3.4, 0)):
        lamps.path_light(m, x, -9.2, PATIO, .85, tint="#3a3d40")


def pool(m):
    """Ten metres of blue with loungers along it, umbrellas with one turned inside out by the wind, a ladder and a ring nobody came back for."""
    x0, y0, x1, y1 = POOL
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0):
        w, d = (x1 - x0) / 2, (y1 - y0) / 2
        pools.raised_pool(m, np.array([(-w, -d), (w, -d), (w, d), (-w, d)]), high=PATIO + .05, tint="#efe8d6", steps=(w, 0), band="royal", plain=True)
    pools.pool_ladder(m, x0 + 2., y1 + .02, PATIO + .05, 180, deep=.35, steps=1)
    swim_ring(m, x1 - 2.1, y0 + 1.2, PATIO + .0, 30, tints=("coral", "white"))
    for k in range(6):
        x = x0 + .6 + 1.72 * k
        furniture_light.sunbed(m, x, y1 + 1.35, PATIO, 180 + m.rnd(-5, 5), pad=CANVAS if k % 3 else "white", tint="#a8825a", up=(38, 30, 0, 38, 46, 30)[k], towel=("coral", None, None, "yellow", None, None)[k])
    for k in (0, 2, 4):
        furniture.umbrella(m, x0 + 1.46 + 1.72 * k, y1 + .72, PATIO, 1.2, 2.25, "round", (CANVAS, "white"), plain=True, lean=(0, 2, -3)[k // 2])
    resort.towel_rolls(m, x0 - 1.1, y1 + .6, PATIO + .74, 0, 9, tints=("white", "white", CANVAS))
    furniture_light.table(m, x0 - 1.1, y1 + .6, PATIO, .7, .5, .74, tint="white")


def wedding(m):
    """Saturday's wedding, rehearsed: an arch of flowers with the sea in it, a white runner, four rows of chairs, one of them on its back, and petals the wind took early."""
    x, y = 11.2, SHORE + 1.35
    for s in (-1, 1):
        box(m, "gloss", (x + s * 1.05 - .05, y - .05, PATIO), (x + s * 1.05 + .05, y + .05, PATIO + 2.35), bevel=.008, hide="b", tint="white")
        box(m, "gloss", (x + s * 1.05 - .05, y + .45, PATIO), (x + s * 1.05 + .05, y + .55, PATIO + 2.35), bevel=.008, hide="b", tint="white")
    for v in (y, y + .5):
        box(m, "gloss", (x - 1.25, v - .04, PATIO + 2.35), (x + 1.25, v + .04, PATIO + 2.45), bevel=.008, tint="white")
    with m.at(0, 0, 0):
        plants.bougainvillea(m, [(x - 1.1, y + .2, PATIO + .5), (x - 1.08, y + .2, PATIO + 1.7), (x - .7, y + .25, PATIO + 2.5), (x, y + .25, PATIO + 2.56), (x + .9, y + .25, PATIO + 2.5), (x + 1.1, y + .2, PATIO + 1.9)], colour="pink", thick=.2, hang=.35, green=.3, foot=False, plain=True)
    floor(m, "canvas", [(x - .55, y + .7), (x + .55, y + .7), (x + .55, y + 6.6), (x - .55, y + 6.6)], PATIO + .012, cut=1., tint="white")
    for row in range(4):
        for k in range(6):
            a = x + (k - 2.5) * .62 + (.62 if k > 2 else -.62)
            b = y + 2.2 + row * 1.02
            if (row, k) == (3, 5):
                with m.at(a + .3, b + .5, PATIO + .22, turn=40, tip=-90):
                    furniture_light.chair(m, 0, 0, -.2, 0, tint="white")
                    m.quads("gloss", [[(u - .017, v - .017, -.198), (u - .017, v + .017, -.198), (u + .017, v + .017, -.198), (u + .017, v - .017, -.198)]
                                      for u in (-.18, .18) for v in (-.2, .18)], tint="white")                         # it shows the ends of its legs
            else:
                furniture_light.chair(m, a + m.rnd(-.03, .03), b + m.rnd(-.03, .03), PATIO, 180 + m.rnd(-4, 4), tint="white")
    barroom.confetti(m, x - 1.5, y + .8, x + 2.6, y + 6., PATIO + .016, 70, ("pink", "white", "#e9c6c6"), .05)


def lounge(m):
    """Under the arches: cane chairs round low tables, tables laid for dinner, and the piano under its sheet until the season."""
    for x in (-18.1, -14.3, 14.1, 17.9):
        for s in (-1, 1):
            resort.wicker_chair(m, x + s * .85, -1.9, GROUND, 90 * s + 8 * s, pad=CANVAS, pillow="white")
        furniture_light.round_table(m, x, -1.9, GROUND, .32, .48, tint="#8a5a34", top="varnish", things=2)
    for x in (-10.6, -6.9, 6.9):
        with m.at(x, -2.1, GROUND):
            furniture_light.round_table(m, 0, 0, 0, .48, .74, tint="white")
            cloth.tablecloth(m, 1.05, 1.05, .755, .3, "plain", "white", round_=True)
        for a in (45, 135, 225, 315):
            furniture_light.chair(m, x + .86 * np.cos(np.radians(a)), -2.1 + .86 * np.sin(np.radians(a)), GROUND, a + 90, tint="#7a4a2a", stuff="varnish")
    piano(m, 12.4, SEA - .42)


def piano(m, x, y):
    """Against the wall between two doors: a sheet over an upright piano, short enough to show its feet, and the stool still out from the last song."""
    with m.at(x, y, GROUND, turn=3):
        cloth.tablecloth(m, 1.52, .62, 1.27, .98, "plain", "#dcd6c6")
        with m.at(0, -.42, 0):
            cloth.tablecloth(m, 1.46, .42, .8, .5, "plain", "#d6cfbd")
        for a in (-.68, .68):
            box(m, "varnish", (a - .05, -.6, 0), (a + .05, .28, .5), bevel=.01, hide="b", tint="#4a2c1c")
        box(m, "varnish", (-.66, -.14, .1), (.66, .22, .5), bevel=0, hide="tb", tint="#4a2c1c")
    furniture_light.stool(m, x + .1, y - 1.05, GROUND, .5, tint="oxblood", legs="#4a2c1c")
