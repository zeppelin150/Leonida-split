"""Round the golf club: the terrace with its tables, the putting green laid out like a clock, hedges and royal palms; and behind, where nobody is shown, the kitchen and its yard."""
import math

import numpy as np

from parts import furniture, furniture_light, gardens, household, lamps, machines, planting, plants, plants_more, porch, roofs, rooftop, walls, wear
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, rod, sweep, tube

from .sol_golf import _mower as mower
from .sol_golf_club_rooms import club
from .sol_golf_ground import DARK, LIGHT
from .sol_golf_things import ball, flagstick, stonebench, washer

WHITE, GREEN, CREAM, LEMON, CORAL = "#f6f3ec", "#2c5a45", "#f0e6cf", "#fae6a6", "#ded2b8"
FLOOR = .35
CLOCK = (-17.3, 7.6, 2.75)                                                   # the putting green: its middle and how far it reaches
TABLES = ((4.9, 10.45, 1, 4), (8.6, 10.9, 1, 3), (12.2, 10.3, 0, 4), (-5.2, 10.5, 1, 4), (-9.3, 10.8, 1, 3))


def grounds(m):
    """Steps, tables, the clock, and what grows along the edge."""
    _steps(m), _terrace(m), _putting(m), _planting(m), _court(m)


def _steps(m):
    """Two broad steps of coral rock down to the drive, a pot on either side, and a mat of woven palm."""
    for k, y in enumerate((12.98, 12.68)):
        box(m, "coral", (.01 * k - 2.7, 12.3, -.35 + .01 * k), (2.7 - .01 * k, y, .115 + .117 * k), bevel=.02, hide="bk", tint="#e6dbc2", cut=2.)
    for s in (1, -1):
        box(m, "coral", (s * 3.05 - .33, 12.02, -.3), (s * 3.05 + .33, 12.7, .62), bevel=.03, hide="b", tint=CORAL)
        with m.at(s * 3.05, 12.36, .62):
            gardens.potted(m, "areca" if s > 0 else "areca", plain=True)
    household.door_mat(m, 0, 5.75, FLOOR + .032, 1.5, .8, "tan", "#2c5a45")


def _court(m):
    """Where the carts come up and turn: a ramp over the kerb, joints between the slabs, a painted arrow, and what drips out of them."""
    z = FLOOR - .01
    slope = [(15.5, 13.75, -.02), (17.45, 13.75, -.02), (17.45, 12.38, FLOOR + .002), (15.5, 12.38, FLOOR + .002)]
    m.quads("cement", [[slope[1], slope[0], slope[3], slope[2]]], tint="#cfc6b2")
    for (x, y, _), s in ((slope[0], -1), (slope[1], 1)):
        m.put("cement", [(x, y, -.3), (x, y, -.02), (x, 12.38, FLOOR + .002), (x, 12.38, -.3)], [[0, 1, 2], [0, 2, 3]] if s > 0 else [[2, 1, 0], [3, 2, 0]], tint="#b9b09c")
    m.quads("cement", [[(17.45, 13.75, -.3), (15.5, 13.75, -.3), (15.5, 13.75, -.02), (17.45, 13.75, -.02)]], tint="#b9b09c")
    joint = [(x - .012, 2.6, x + .012, 12.05) for x in (15.3, 17.7)] + [(13.8, y - .012, 20.1, y + .012) for y in (4.7, 7.1, 9.5)]
    m.quads("dark", [[(a, b, z + .004), (c, b, z + .004), (c, d, z + .004), (a, d, z + .004)] for a, b, c, d in joint], tint="#6f6455")
    arrow = [[(16.37, 8., z + .006), (16.53, 8., z + .006), (16.53, 9.3, z + .006), (16.37, 9.3, z + .006)], [(16.05, 8., z + .006), (16.45, 7.3, z + .006), (16.85, 8., z + .006), (16.45, 8., z + .006)]]
    m.quads("paint", arrow, tint="#e8dfc4")
    for kind, x, y, w, h in (("oil", 16.6, 6.2, 1.1, .8), ("mud", 17.1, 11.2, 1.9, 2.4), ("blot", 18.9, 4.4, 1.2, 1.), ("oil", 18.6, 9., .7, .9), ("mud", 15.2, 5.6, 1.1, 1.5), ("oil", 17.6, 1.1, 1.3, .9), ("oil", 18.2, -.7, .9, 1.2)):
        wear.stain(m, kind, x, y, w, h, m.rnd(.45, .7), y=z + .004 + .003 * (kind == "mud"), flat=True)
    for x in (15.95, 17.):                                                  # two tyre tracks that everybody follows
        m.quads("atlas_grime", [[(x - .13, 3., z + .012), (x + .13, 3., z + .012), (x + .13, 11.9, z + .012), (x - .13, 11.9, z + .012)]], [(.69, .6), (.69, .75), (.99, .75), (.99, .6)], fade=.35)


def _terrace(m):
    """Five tables under green and white umbrellas, one of them furled; a card somebody left, two glasses, the ball that broke the plate."""
    for x, y, up, n in TABLES:
        furniture_light.round_table(m, x, y, FLOOR, .45, .74, WHITE, "gloss", "black", 2)
        furniture.umbrella(m, x, y, FLOOR, 1.35, 2.55, "round", (GREEN, WHITE), up=bool(up), plain=True, foot=True, turn=m.rnd(0, 40))
        first = m.rnd(0, 360)
        for k in range(n):
            a = math.radians(first + 360 * k / 4 + m.rnd(-12, 12))
            furniture_light.chair(m, x + .82 * math.cos(a), y + .82 * math.sin(a), FLOOR, math.degrees(a) + 90 + m.rnd(-15, 15), WHITE, "slats", GREEN)
    for x, turn in ((6.4, 180), (9., 176), (-3.9, 184)):
        furniture_light.rocker(m, x, 6.1, FLOOR + .03, turn + 180, WHITE, GREEN)
    ball(m, 7.35, 9.5, FLOOR, "#f7f5ee"), ball(m, -3.1, 12.25, FLOOR)
    for x, y in ((14.25, 8.1), (14.1, 3.3)):
        _barrel(m, x, y)
    washer(m, 14.75, 11.5, FLOOR, 180)


def _barrel(m, x, y):
    """A half cask with a fan palm or a bush in it."""
    lathe(m, "dock", [(.27, 0), (.33, .2), (.34, .34), (.32, .5), (.29, .5), (.29, .44), (0, .44)], x, y, FLOOR, 12, limit=40, tint="#b08a5a")
    for z in (.1, .4):
        lathe(m, "iron", [(.318 + .02 * (z > .2), z - .02), (.322 + .02 * (z > .2), z + .02)], x, y, FLOOR, 12, limit=40, tint="#4a4038")
    with m.at(x, y, FLOOR + .42):
        plants.fanpalm(m, 1.15, 12, plain=True)


# the clock ------------------------------------------------------------------------------------------------------------------------

def _putting(m):
    """A round green with twelve holes along its rim, each with its number on a short pin, one in the middle with a proper flag; loser buys."""
    x, y, r = CLOCK
    with m.at(x, y, FLOOR):
        far = np.linspace(0, 1, 9)[1:]
        a = np.linspace(0, math.tau, 49)
        high = lambda q, t: .085 + .05 * (1 - q ** 2) * np.sin(t * 2 + 1) * q - .07 * (q > .99)
        for lo, hi in zip((.0, *far), far):
            p = np.array([[(r * q * math.cos(t), r * q * math.sin(t), high(q, t)) for t in a] for q in (hi, lo)])
            tone = LIGHT if int(round(lo * 8)) % 2 else DARK
            m.grid("mown", p if lo else p, None, None, tint=np.tile(tone, (2 * len(a), 1)) * m.dice.uniform(.95, 1.05, (2 * len(a), 1)))
        sweep(m, "coral", [(.19, -.02), (.16, .1), (.02, .09), (0, -.02)], [(r * c, r * s, 0) for c, s in circle(1., 36)], closed=True, ring_closed=False, caps=False, tint="#eee4cd")
        _hours(m, r, high)
        flagstick(m, Middle, "#b8412f", turn=200)
        for s, q, c in zip(m.dice.uniform(0, math.tau, 5), m.dice.uniform(.3, .8, 5), ("#f7f5ee", "#f7f5ee", "#e8d85a", "#f09a8a", "#f7f5ee")):
            ball(m, r * q * math.cos(s), r * q * math.sin(s), float(high(q, s)), c)
        club(m, (-1.0, 2.1, .11), (-.2, 2.35, .13))
    stonebench(m, x + 2.9, y + 3.9, FLOOR, 180)
    _loser(m, -14.35, 4.6)


def _hours(m, r, high):
    """The twelve holes, twelve o'clock towards the shop and three on the right hand of whoever comes up from the drive."""
    for k in range(12):
        t = math.pi / 2 - k * math.tau / 12 + math.pi
        _hole(m, .84 * r * math.cos(t), .84 * r * math.sin(t), float(high(.84, t)), str(k or 12))


class Middle:
    """What flagstick asks of a green: where its cup is, and how high the turf lies there."""
    cup = 0., 0.
    on = staticmethod(lambda x, y: .085)


def _hole(m, x, y, z, number):
    """A cup in the turf and a hand-high flag of tin with its hour on both sides. 60 triangles and the figures."""
    lathe(m, "dark", [(.054, .004), (0, .002)], x, y, z, 9, tint="#1c1a16")
    rod(m, "gloss", (x, y, z), (x, y, z + .62), .008, 5, tint=WHITE)
    with m.at(x, y, z + .52, turn=180):
        box(m, "gloss", (0, -.006, -.095), (.26, .006, .095), bevel=0, tint=GREEN if int(number) % 3 else "#b8412f")
        p = letters.moved(letters.lay(number, "slab", .125, fine=.03), x=.13)
        letters.flat(m, "gloss", [(CREAM, p)], y=-.0075)


def _loser(m, x, y):
    """The rules, on a board on two legs."""
    with m.at(x, y, FLOOR, turn=180 - 60):
        for s in (-1, 1):
            beam(m, "gloss", (s * .4, 0, 0), (s * .4, 0, 1.25), .06, .05, tint=GREEN)
        box(m, "gloss", (-.5, -.03, .62), (.5, .0, 1.3), bevel=.008, tint=CREAM)
        letters.flat(m, "gloss", [(GREEN, letters.moved(letters.lay("EL RELOJ", "slab", .17, fit=.82), z=1.14))], y=-.0325)
        letters.flat(m, "gloss", [("#b8412f", letters.moved(letters.lay("once round|loser buys", "hand", .14, fit=.72), z=.84))], y=-.0325)


def _planting(m):
    """Clipped hedges along the terrace, a flowering one round the clock, and the palms the place is called after."""
    for a, b in (((13.6, 12.05), (3.75, 12.05)), ((-3.75, 12.05), (-13.6, 12.05))):
        with m.at(0, 0, FLOOR - .05):
            plants.hedge(m, a, b, .62, .45, "glossy", plain=False)
    with m.at(0, 0, FLOOR - .05):                                            # the court where carts turn, and the sea side of the clock
        plants.hedge(m, (20.35, 3.1), (20.35, 10.2), .7, .5, "glossy", plain=True)
        planting.thicket(m, [(-13.95, 3.1), (-13.95, 1.2), (-14.35, 1.2), (-14.35, 3.1)], "yard", .7, (1,), plain=True)
    for x, y, w, h in ((-20.3, 4., 1.1, 1.05), (-20.25, 11.5, 1.2, 1.3), (-20.1, 9.9, .9, .8), (-14.5, 11.7, 1., .9)):
        plants_more.shrub(m, "hibiscus", w, h, x=x, y=y, z=FLOOR - .03, plain=True)
    for x, y, h, lean in ((19.5, 11.5, 9.0, .2), (18.1, 11.9, 7.4, -.3), (-19.9, 12., 8.4, -.2), (-13.9, 11.6, 6.9, .2)):
        plants_more.royal(m, h, 13, 2.5, .19, lean, x, y, FLOOR - .1, m.rnd(0, 360))
        lathe(m, "soil", [(.48, 0), (.3, .05), (0, .07)], x, y, FLOOR - .003, 11, limit=100, tint="#8a7460")


# behind ---------------------------------------------------------------------------------------------------------------------------

def yard(m):
    """The kitchen built on behind, gas, bins, the rain tank under its pipe, two machines for cold air, and the cook's chair in the shade."""
    _kitchen(m)
    floor(m, "cement", [(-14, -12.95), (14, -12.95), (14, -9.2), (-14, -9.2)], .05, cut=2.5, tint="#c9c0ac")
    sweep(m, "cement", [(0, -.4), (0, .05)], [(-14, -12.95, 0), (14, -12.95, 0), (14, -9.2, 0), (-14, -9.2, 0)], closed=True, ring_closed=False, caps=False, cut=3., tint="#b9b09c")
    household.gas_bottles(m, 7.2, -9.0, FLOOR, 2, plain=True)
    machines.bin_store(m, 11.2, -12.2, .05, 0, 3, 1.25, LEMON, "stone", stuff="stucco")
    with m.at(-12.2, -10.6, .05):
        rooftop.tank(m, "wood", .95, 1.7, .9)
    roofs.downpipe(m, -13.6, -8.68, 3.4, 2.75, (0, -1))
    tube(m, "plastic", [(-13.6, -8.74, 2.98), (-13.5, -8.9, 2.92), (-12.66, -9.94, 2.86), (-12.56, -10.06, 2.6)], .05, 8, tint=WHITE)          # and from it into the tank
    for x in (-5.6, -7.0):
        with m.at(x, -9.9, .05):
            rooftop.condenser(m, on="cement")
    masonry_steps(m, 9.2), masonry_steps(m, -3.2)
    furniture_light.chair(m, -1.7, -9.95, .05, 200, "#4f93a8", "garden")
    household.plastic_crate(m, -2.5, -9.75, .05, 15, "#b8412f", bottles=8), household.plastic_crate(m, -2.48, -9.77, .3, 8, "#e2c23c", bottles=0), household.crate(m, 6.9, -10.1, .05, 30)
    mower(m, 10.3, -9.0, FLOOR, 200)
    for k, (x, what) in enumerate(((-3.95, "basil"), (-4.35, "geranium"), (-4.8, "basil"))):        # the cook's herbs, in what the kitchen empties
        with m.at(x, -8.5, FLOOR, turn=40 * k):
            gardens.potted(m, what if what in gardens.POTTED else "geranium", plain=True)
    household.broom(m, 6.3, -9.2, .35, 0, 8)
    with m.at(-9.4, -12.2, .05):
        gardens.tuft(m, "weed", [(0, 0, 0), (1.5, -.3, 0), (20., -.4, 0), (16.8, .1, 0)], .35, 3)


def masonry_steps(m, x):
    """Two treads down from the platform into the yard."""
    box(m, "coral", (x - .7, -9.55, -.3), (x + .7, -9.15, .2), bevel=.015, hide="bf", tint=CORAL)


def _kitchen(m):
    """A lean-to of the same boards, grey where the steam comes out, a flue and a cowl through its roof."""
    x0, x1, y0, y1, hi, lo = -.45, 5.95, -12.1, -8., 3.95, 2.9
    louvre = Window(1.5, .7, style="jalousie", trim=WHITE, room="kitchen", plain=True)
    door = Door(.95, 2.05, "screen", GREEN, step=False, room="kitchen")
    for a, b, end, start, things in (((x0, y1), (x0, y0), lo, hi, [(1.3, .35, door)]), ((x0, y0), (x1, y0), lo, lo, [(1.5, 1.45, louvre), (4.7, 1.45, louvre)]), ((x1, y0), (x1, y1), hi, lo, [(1.6, 1.4, louvre)])):
        with m.along(a, b):
            long = math.dist(a, b)
            walls.siding(m, [(0, -.3), (long, -.3), (long, end), (0, start)], [u.hole(x, .05 + up) for x, up, u in things], LEMON, .17, .022, age=.55, cut=2.)
            for x, up, u in things:
                with m.at(x, 0, .05 + up):
                    u.draw(m)
            for x, side, z in ((0, 1, start), (long, -1, end)):
                walls.corner(m, x, -.3, z, .12, .026 if side > 0 else .023, WHITE, side=side)
    q = [(x0 - .35, y0 - .4, lo + .02), (x1 + .35, y0 - .4, lo + .02), (x1 + .35, y1 - .02, hi + .12), (x0 - .35, y1 - .02, hi + .12)]
    roofs.Style("seam", "#9fb7a4", WHITE, plain=True).lay(m, q)
    roofs.fascia(m, q[0], q[1], .18, tint=WHITE)
    for s, (a, b) in ((1, (q[1], q[2])), (-1, (q[0], q[3]))):
        beam(m, "gloss", np.subtract(a, (0, 0, .08)), np.subtract(b, (0, 0, .08)), .03, .2, up=(0, 0, 1), tint=WHITE)
    lathe(m, "zinc", [(.17, -.4), (.17, 1.5), (.3, 1.52), (.3, 1.56), (.05, 1.78), (0, 1.79)], 4.9, -9.6, 3.55, 11, limit=40)
    porch.steps(m, 1.1, .295, x0 - .05, -9.3, .05, 90, solid=True, stuff="cement", plain=True)
    with m.along((x0, y1), (x0, y0)):
        lamps.bulkhead(m, 2.1, -.02, 2.35, .1, WHITE, plain=True)


