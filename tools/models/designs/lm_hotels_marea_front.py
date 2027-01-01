"""The middle of Casa Marea's front: a porch of three arches with a balcony on it, tall windows between flat columns, and over the roof a curled gable with the name, a shell and the
year. At the door stand the things a porter needs."""

from parts import arcades, fittings, furniture_light, gardens, lamps, mouldings, orders, planting, plants_more, resort, signs, signs_more, stone, tops
from parts.arched import Arched
from parts.porch_more import ceiling
from parts.walls import slab
from parts.wear import stain
from shop.solids import box, floor, panel

from .lm_hotels_kit import girdle, halo, pit, wall
from .lm_hotels_marea_plan import BLUE, DEEP, FACE, FIRST, FRONT, GATE, GROUND, HALF, LOW, PORCH, SECOND, TRIM, WALL, corner
from .lm_hotels_marea_walls import BASE, belts, evenly, tall

TOP, WING = 12.9, 5.6                                                   # where the gable begins, and half the width of the porch
LIME = "#e9ddc0"


def front(m):
    with m.along((GATE, FACE), (-GATE, FACE)):
        middle(m, 2 * GATE)
    doors = [(FACE - FRONT + x, 2.26) for x in evenly(.55, 2 * GATE - .55, 3)]
    belts(m, [(GATE, FRONT), (GATE, FACE), (-GATE, FACE), (-GATE, FRONT)], TOP, doors, crown=(.42, .42, .26))
    for a, b in (((GATE, FRONT), (GATE, FACE)), ((-GATE, FACE), (-GATE, FRONT))):
        with m.along(a, b):
            wall(m, FACE - FRONT, BASE, TOP, (), WALL, 0)
    floor(m, "smooth", [(-GATE, FRONT), (GATE, FRONT), (GATE, FACE - .3), (-GATE, FACE - .3)], TOP, cut=3., tint=LOW)
    with m.along((-GATE, FRONT), (GATE, FRONT)):
        panel(m, "stucco", slab(2 * GATE, 1.2, TOP - 1.2), cut=2., tint=WALL)
    porch(m)
    porter(m)
    walk(m)
    for s in (-1, 1):
        beds(m, s)


def middle(m, long):
    """Three bays between flat columns, the cornice and the gable on it."""
    xs = evenly(.55, long - .55, 3)
    doors = [(x, GROUND, Arched(1.9, 3.3, "door", wall=("stucco", WALL), trim=TRIM, wide=.17, room="lobby", style="glass", tint="#6b3f22", plain=k != 1, key=True)) for k, x in enumerate(xs)]
    units = doors + [(x, FIRST + .12, tall()) for x in xs] + [(x, SECOND + .8, Arched(1.3, 2.1, "sash", wall=("stucco", WALL), trim=TRIM, wide=.15, key=True, room="hotel", plain=True)) for x in xs]
    wall(m, long, BASE, TOP, units, WALL, .1)
    for x in (.34, long / 2 - 1.45, long / 2 + 1.45, long - .34):
        orders.pilaster(m, x, FIRST + .02, TOP - .5, .5, .12, panel=False, tint=TRIM, stuff="smooth")
    with m.at(long / 2, 0, 0):
        tops.gablewall(m, tops.scrolled(long / 2, TOP, 16.35), TOP, WALL, TRIM, thick=.42, age=.3)
        mouldings.carved(m, "shell", 0, 15.45, 1.25, y=-.012, bulge=.1, tint=TRIM)
        halo(m, "CASA MAREA", .62, 0, 14.28, "roman", (5.3, .62))
        signs.raised(m, "CASA MAREA", .62, 0, 14.28, "roman", BLUE, side="#1a3a6c", fit=(5.3, .62), deep=.05, off=.02, rust=.25)
        signs_more.painted(m, "HOTEL DESDE 1920", 0, 13.62, .2, "roman", "#5f4522", fit=(2.9, .22), left=.95)
        for s in (-1, 1):
            tops.vase(m, s * (long / 2 - .2), .2, TOP + .58, .85, TRIM)


# the porch --------------------------------------------------------------------------------------------------------------------

def porch(m):
    """Three arches under a balcony, with a step down to the street all the way across."""
    long, deep = 2 * WING, DEEP
    openings = arcades.bays(long, [1, 1.2, 1], pier=.72, end=.66)
    spring, high = 3.05, FIRST - .12
    with m.along((WING, PORCH), (-WING, PORCH)):
        arcades.arches(m, long, high, openings, spring, rise=1.38, deep=deep, tint=WALL, inside=WALL, band_=(.16, .05, "smooth", TRIM), age=.3)
        for a, b in arcades.between(long, openings):
            arcades.pier(m, a, b, GROUND - .03, spring, deep, WALL, TRIM, age=.35)
        for a, b in openings:
            arcades.keystone(m, (a + b) / 2, spring + 1.38, .24, .36, tint=TRIM)
        for x in (long / 2 - 2.05, long / 2 + 2.05):
            lamps.coach_lantern(m, x, 0, 2.3, .42, plain=True)
        fittings.house_number(m, long / 2 + 2.05, 0, 1.72, "1500", .11, "#8a6a3c", "plate", "white")
        stone.steps(m, long, GROUND, .3, riser=.15, cheeks=None, x=WING, tint="#cfc6b0")
        box(m, "concrete", (0, .002, BASE), (long, .4, GROUND - .015), bevel=0, hide="b", tint=LOW)
    girdle(m, [(WING, FACE), (WING, PORCH), (-WING, PORCH), (-WING, FACE)], high - .28, .28, .16, "shelf", TRIM)
    for s in (-1, 1):
        cheek(m, s, high)
    inside = [(-WING + .02, FACE - .02), (WING - .02, FACE - .02), (WING - .02, PORCH - .02), (-WING + .02, PORCH - .02)]
    floor(m, "checker", inside[:2] + [(WING - .02, PORCH - .33), (.02 - WING, PORCH - .33)], GROUND, cut=1.5)
    ceiling(m, inside, high - .1, tint="haint")
    floor(m, "terracotta", [(-WING, FACE), (WING, FACE), (WING, PORCH), (-WING, PORCH)], FIRST - .02, cut=2.)
    box(m, "smooth", (-WING - .1, FACE + .01, high), (WING + .1, PORCH + .1, FIRST - .021), bevel=.02, cut=3., tint=TRIM)
    arcades.balusters(m, [(WING - .14, FACE), (WING - .14, PORCH - .14), (.14 - WING, PORCH - .14), (.14 - WING, FACE)], FIRST - .02, .86, .36, 3.7, TRIM)
    lamps.spanish_lantern(m, 0, (FACE + PORCH) / 2, high - .1, .9, 1.15)


def cheek(m, s, high):
    """One end of the porch, its little arch open to the wind, seen from both sides; and the strip of wall behind it where the porch is wider than the middle of the house."""
    with m.along(*(((WING, FACE), (WING, PORCH)) if s > 0 else ((-WING, PORCH), (-WING, FACE)))):
        long2 = PORCH - FACE
        x0, x1, x = (0, long2 - DEEP, .56) if s > 0 else (DEEP, long2, long2 - .56)
        wall(m, x1, BASE, high, [(x, GROUND + .8, Arched(.72, 1.9, "open", wall=("stucco", WALL), wide=.1, trim=TRIM, deep=.3, through=True, plain=True))], WALL, .2, x0=x0)
        e = x1 if s > 0 else x0 - .017                                     # up to the pier, whose corner is rounded off
        m.quads("stucco", [[(e, 0, BASE), (e + .017, 0, BASE), (e + .017, 0, 3.053), (e, 0, 3.053)]], tint=WALL)          # above that the arches close their own end
    x = s * (WING - .3)
    with m.along(*(((x, PORCH), (x, FACE)) if s > 0 else ((x, FACE), (x, PORCH)))):
        h = .56 if s < 0 else PORCH - FACE - .56
        panel(m, "stucco", slab(PORCH - FACE, high - GROUND, GROUND), [(h - .36, GROUND + .8, h + .36, GROUND + 2.7)], cut=2., tint=WALL)
    with m.along(*(((GATE, FACE), (WING, FACE)) if s > 0 else ((-WING, FACE), (-GATE, FACE)))):
        box(m, "stucco", (0, -.06, BASE), (WING - GATE, 0, FIRST - .02), bevel=0, hide="b", cut=2., tint=WALL)          # one sees its top from the terrace


def porter(m):
    """The porter's cart, his desk with the keys, the board with what is on today, and two palms in pots."""
    resort.luggage_cart(m, 3.9, FACE + .85, GROUND, 80, cases=("oxblood", "#c9a46a", BLUE))
    resort.suitcase(m, 2.75, PORCH + .08, GROUND, 20, tint="coral", out=.3)
    with m.at(-3.95, PORCH - .5, GROUND, turn=176):
        box(m, "varnish", (-.34, -.24, 0), (.34, .24, 1.02), bevel=.01, hide="b", tint="#8a5a34"), box(m, "varnish", (-.4, -.3, 1.02), (.4, .28, 1.07), bevel=.012, tint="#a8713c")
        with m.at(0, -.24, .62):
            signs.lettered(m, (("VALET", "roman", "gold", 0, 0, .4, .12),), .5, .22, tint=BLUE, thick=.015)
        box(m, "brass", (-.1, -.12, 1.07), (.1, .0, 1.1), bevel=.004, tint="gold")
    for s in (-1, 1):
        with m.at(s * (WING - .95), FACE + .42, GROUND):
            gardens.potted(m, "areca", "glazed", tint=BLUE, plain=True)
    signs_more.sandwich(m, x=6.9, y=13.6, turn=200, lines=(("TODAY", "butter"), ("WEDDING: GARDEN", "chalk"), ("WIND: ALSO GARDEN", "chalk"), ("BAR OPEN", "coral")))
    furniture_light.bench(m, -1.95, FACE + .3, GROUND, 1.3, 180, tint="#8a5a34", stuff="varnish")


def walk(m):
    """The pavement before the house: slabs as old as the porch, and a kerb."""
    for a, b in ((-18.6, -WING), (WING, 18.6)):
        box(m, "paving", (a, 12.02, -.3), (b, 13.9, .05), bevel=0, hide="b", cut=1.6, tint="#c08f78")
        box(m, "stone", (a, 13.9, -.3), (b, 14.05, .07), bevel=.015, hide="b", cut=1.6, tint="#cfc6b0")
    for x in (-15.5, -10.2, 9.5, 12.4, 16.8):
        stain(m, m.pick(("blot", "oil", "mud")), x, 13.1, 1.5, .8, .35, .051, flat=True)


def beds(m, s):
    """What grows along the front on one side: a bed against the wall, a low hedge at the pavement, a tall palm between them."""
    far = corner(HALF)[0]
    a, b = sorted((s * (WING + .5), s * (far - .4)))
    planting.thicket(m, [(b, FRONT + .12), (b, FRONT + 1.55), (a, FRONT + 1.55), (a, FRONT + .12)], "show" if s > 0 else "shade", 1.05, back=(3,), standing=.35, rim=None, plain=True)
    for x, h in ((8.2, 9.6), (15.6, 8.3)):
        pit(m, s * x, 12.58, .05)
        plants_more.royal(m, h + (.5 if s > 0 else 0), x=s * x, y=12.55, turn=40 * s, plain=True, leaves=18)
    for k in range(3):
        stain(m, "moss", s * (7 + 4 * k), 13.2, 1.4, .6, .4, .03, flat=True)
