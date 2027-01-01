"""The sides of La Caracola that are not on the postcard: the low roof behind the tower, the kitchen's yard wall, the iron stair, and what stands about on the pavement."""
import numpy as np

from parts import arcades, fittings, furniture_light, gardens, lamps, props, resort, rooftop, signs_more, wheels
from parts.doors import Door
from parts.shopfront import Opening, grille, shutter
from parts.walls import slab
from parts.wear import stain
from parts.windows import Window
from parts.mouldings import blocks
from shop.solids import beam, box, floor, panel

from .lm_hotels_cara_plan import BACK, BLOCK, FRONT, LEFT, LOBBY, REAR, SHOP, STOREY, TERRACE, TRIM, WALK, WALL, WEST
from .lm_hotels_cara_yard import yard
from .lm_hotels_kit import wall

LIP = TERRACE + .55


def back(m):
    low(m)
    rear(m)
    stair(m)
    duct(m)
    pavement(m)


def low(m):
    """The roof of the ground floor behind and beside the tower, and its plain walls to the neighbours."""
    for x0, y0, x1, y1 in ((WEST + .2, REAR + .2, LOBBY, BACK), (WEST + .2, BACK, LEFT, SHOP)):
        floor(m, "tar", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], TERRACE, cut=2.5, tint="#b9b4a8")
    with m.along((WEST, FRONT), (WEST, REAR)):
        wall(m, FRONT - REAR, -.6, LIP, (), WALL, .6, 2., .02)
        box(m, "smooth", (-.05, -.05, LIP - .02), (FRONT - REAR + .05, .25, LIP + .1), bevel=.02, hide="", cut=3., tint=TRIM)
    with m.along((WEST + .2, REAR), (WEST + .2, FRONT)):
        panel(m, "stucco", slab(FRONT - REAR, LIP - TERRACE, TERRACE), cut=3., tint=WALL)
    with m.along((WEST + .004, SHOP), (WEST + .004, FRONT - .46)):           # the blind end of the arcade, a little way in behind the last pier
        panel(m, "stucco", slab(FRONT - SHOP - .46, TERRACE - WALK, WALK), cut=2., tint=WALL)
        signs_more.notice(m, "poster_crab", x=1.2, z=1.7)
    for x, y, t in ((-14, -9, 0), (-11.6, -9.2, 3), (-9.2, -8.8, 0)):
        with m.at(x, y, TERRACE, turn=t):
            rooftop.condenser(m, 1., 1., .9)
    with m.at(-3, -9.4, TERRACE):
        rooftop.packaged(m, 2.4, 1.4, 1.1, tint="#c9c6ba")
    with m.at(11.5, -10.4, TERRACE):
        rooftop.stack(m, "drum", 1.3, .22, 0, "tar")
    with m.at(3.5, -11.2, TERRACE):
        rooftop.skylight(m, 1.4, 2., 0, "tar", dome=True)
    rooftop.puddle(m, -17.5, -11, TERRACE + .002, 2.4, 1.4), rooftop.puddle(m, 7.4, -8.2, TERRACE + .002, 1.8, 1.)


def rear(m):
    """To the yard: a shutter for deliveries, a door for the staff, barred windows, bins and laundry."""
    long = LOBBY - WEST
    with m.along((WEST, REAR), (LOBBY, REAR)):
        units = [(5.2, 0, Opening(3.2, 2.9, shutter, drop=.72, tint="#8fa39a")), (11., .05, Door(1.1, 2.2, "flush", "#5d7f77", step=True, transom=0)),
                 (29., .05, Door(1.1, 2.2, "flush", "#5d7f77", step=True, transom=0))]
        units += [(x, 1.5, Window(1.3, 1.2, panes=(2, 1), trim=TRIM, case="band", wide=.09, room=r, plain=True)) for x, r in ((14.6, "kitchen"), (17.9, "kitchen"), (21.2, "kitchen"), (33.6, "workshop"))]
        with m.at(5.2, .2, 0):
            panel(m, "dark", slab(3.4, 3., 0) - (1.7, 0), cut=4., tint="#1a1a1a")
        wall(m, long, -.6, LIP, units, WALL, .7, 2.)
        box(m, "smooth", (.25, -.05, LIP - .02), (long + .05, .25, LIP + .1), bevel=.02, cut=3., tint=TRIM)
        for x in (14.6, 17.9, 21.2):
            with m.at(x, 0, 1.5):
                grille(m, 1.3, 1.2, "white", rings=False)
        with m.at(7.7, 0, 0):
            props.bins(m, .5, -.7, 0, light=True)
        props.prop(m, "bin_rusty", 31.1, -.5, 0, 30, light=True)
        lamps.bulkhead(m, 12.1, 0, 2.3), lamps.bulkhead(m, 29., 0, 2.75)
        fittings.meter(m, 24.3, 0, 1.5, top=4.6), fittings.meter(m, 25.1, 0, 1.5, top=4.6)
        rooftop.split(m, 26.6, 3.2)
        signs_more.painted(m, "STAFF ONLY. IF IN DOUBT, NOT YOU", 11., 3.35, .17, "block", "#6e4038", fit=(2.9, .17), left=1)
        for k in range(5):
            stain(m, "soot", 3 + 7 * k, LIP - .2, 2.2, 1.6, .45)
        hamper(m, 16.2, -.75), hamper(m, 17.5, -.8)
        yard(m, LIP, [(5.2, 3.2), (11., 1.1), (29., 1.1)])
    with m.along((LOBBY, REAR + .2), (WEST, REAR + .2)):
        panel(m, "stucco", slab(long, LIP - TERRACE, TERRACE), cut=3., tint=WALL)


def hamper(m, x, y):
    """A laundry cart heaped with sheets."""
    with m.at(x, y, 0, turn=m.rnd(-9, 9)):
        for s in (-.4, .4):
            for t in (-.22, .22):
                box(m, "rubber", (s - .03, t - .015, 0), (s + .03, t + .015, .08), bevel=0, tint="black")
        box(m, "canvas", (-.5, -.3, .1), (.5, .3, .78), bevel=.02, hide="t", tint="#4b7a86")
        box(m, "steel", (-.52, -.32, .76), (.52, .32, .8), bevel=.005, tint="silver")
        for k in range(4):
            a = m.rnd(.1, .2)
            box(m, "canvas", (-.45 + .23 * k, -.27, .7), (-.22 + .23 * k, .27, .84 + a), bevel=.07, hide="b", tint="white")


def stair(m):
    """The iron fire stair zigzagging down the back of the tower to the low roof."""
    with m.along(BLOCK[3], BLOCK[0]):
        for k in range(4):
            landing(m, TERRACE + (k + 1) * STOREY, 11.2, 15.3, 1.15, "#54625c", k)


def landing(m, z, x0, x1, out, paint, k):
    """One iron floor with its rail and braces, and the flight that goes down from it, left and right by turns."""
    box(m, "iron", (x0 - .9, -out, z - .06), (x1 + .9, -.02, z), bevel=0, hide="f", tint=paint)
    arcades.ironrail(m, (x0 - .9, -out), (x1 + .9, -out), z, .95, paint, gap=.3, bay=9)
    for x in (x0 - .9, x1 + .9):
        arcades.ironrail(m, (x, -out), (x, 0), z, .95, paint, gap=.3, bay=9)
    a, b = (x0, x1) if k % 2 else (x1, x0)
    flight(m, a, b, -out * .55, z - STOREY + .02, z, paint)
    for x in (x0 - .7, x1 + .7):
        beam(m, "iron", (x, -out + .05, z - .06), (x, 0, z - .95), .05, .05, bevel=0, tint=paint)
    stain(m, "rustrun", m.pick((x0 - .7, x1 + .7)), z - .1, .5, 1.6, .6)


def flight(m, a, b, y, z0, z1, paint):
    """Two strings and sixteen treads."""
    n = 14
    for s in (-.36, .36):
        beam(m, "iron", (a, y + s, z0 + .08), (b, y + s, z1 - .05), .03, .2, bevel=0, cut=9., tint=paint)
        beam(m, "iron", (a, y + s, z0 + .95), (b, y + s, z1 + .9), .03, .03, bevel=0, cut=9., tint=paint)
    t = (np.arange(n) + .5) / n
    xs, zs = a + (b - a) * t, z0 + (z1 - z0) * t
    blocks(m, "iron", [(x - .13, y - .35, z - .012) for x, z in zip(xs, zs)], [(x + .13, y + .35, z + .012) for x, z in zip(xs, zs)], "tblr", paint)


def duct(m):
    """The kitchen's breath goes up the back in a square pipe with a strap at every floor."""
    with m.along(BLOCK[3], BLOCK[0]):
        x, top = 23.5, 22.9
        box(m, "tin", (x - .3, -.66, TERRACE), (x + .3, -.1, top), bevel=.01, hide="bt", cut=3., tint="#b9b8ae")
        for z in np.arange(TERRACE + 1.1, top, 1.6):
            box(m, "zinc", (x - .34, -.7, z), (x + .34, 0, z + .06), bevel=0, hide="f")
        box(m, "tin", (x - .42, -.8, top), (x + .42, .02, top + .16), bevel=.02, tint="#b9b8ae")
        stain(m, "oil", x, 9., 1.3, 3.4, .5)


def pavement(m):
    """Under the arcade: a bench, papers, plants, the bar's board, a bicycle that has been here longer than most guests."""
    z = WALK
    resort.luggage_cart(m, 13.1, 12.1, z, 115, cases=("teal", "#c9a46a", "coral"), carpet="#2c6350")
    for x, y in ((14.3, 11.0), (18.1, 6.9)):
        with m.at(x, y, z):
            gardens.potted(m, "areca", "glazed", tint="teal", plain=True)
    for x, y in ((9.3, 11.9), (1.2, 11.8), (-9.5, 12.), (18.7, 3.8), (18.6, -5.)):        # breakfast on the terrace
        furniture_light.round_table(m, x, y, TERRACE, .38, tint="white", things=2)
        for a in (10, 190):
            furniture_light.chair(m, x + .75 * np.cos(np.radians(a)), y + .75 * np.sin(np.radians(a)), TERRACE, a + 90, tint="#2c6350")
    for x, y in ((18.9, 11.1), (13., 12.6), (-5.2, 12.6), (-15.2, 12.6), (19.6, -1.)):
        with m.at(x, y, TERRACE, size=1.3):
            gardens.potted(m, "areca" if x > 18 else "geranium", "clay", plain=True)
    with m.at(0, 0, z):
        signs_more.sandwich(m, x=8.3, y=12.2, turn=190, lines=(("EL CARACOL", "butter"), ("TUERTO", "butter"), ("HAPPY HOUR", "coral"), ("4 TO WHENEVER", "chalk")))
        furniture_light.bench(m, 17.6, 2.9, 0, 1.6, -90, tint="#7a4a2a", stuff="varnish")
        for y in (-12.4, -8.3):
            furniture_light.round_table(m, 18.8, y, 0, .36, tint="white", things=2)
            for a in (80, 260):
                furniture_light.chair(m, 18.8 + .7 * np.cos(np.radians(a)), y + .7 * np.sin(np.radians(a)), 0, a + 90, tint="teal")
        wheels.bicycle(m, -8.5, 12.95, 0, 184, tint="coral", basket="wicker", rust=.5, flat=True, plain=True)
        wheels.bicycle(m, -10.9, 12.95, 0, 176, tint="teal", plain=True)
        furniture_light.bench(m, -11.4, 10.45, 0, 1.5, 0, tint="white")
        with m.at(-15.5, 11.2, 0):
            props.prop(m, "stepladder", 0, 0, 0, 25, light=True), props.prop(m, "bucket", .8, .3, 0, 0, light=True)
