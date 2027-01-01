"""The great room of Casa Salina: seats let into the floor before a fire in the stone, a table for eight under three lamps, the kitchen, and along the back a low shelf
with a record collection, a pool table, and the corner where the deck lies open.
"""

import numpy as np

from parts import cloth, furniture, games, gardens, lamps, rooms as glimpses, shells
from parts.mouldings import blocks
from parts.household_more import guitar
from shop.solids import box, lathe, rod, tube

from . import owned_rooms as own, owned_things as made
from .owned_modern_plan import BRONZE, CEIL, FLOOR, PARTING, PINK, PIT, SALT, SEA, SHELL, SPINE, TEAK, Y1

LINEN, CLAY = "#e4dac6", "#b9674c"
HIGH = CEIL - FLOOR


def rooms(m):
    sunken(m)
    with m.at(0, 0, FLOOR):
        linen(m), gallery(m), dining(m), entry(m), records(m), nook(m)
    kitchen(m), ceiling(m)


def ceiling(m):
    """Small lamps let into the teak; only three of them light anything, the others shine themselves."""
    for k, (x, y) in enumerate(((-9.2, -3.5), (-5.4, -3.5), (-1.4, -3.5), (-1.4, 1.), (-9.2, 1.), (-1.4, -7.5), (-7.3, -7.3), (3.4, -4.2), (5.5, -4.2))):
        lamps.downlights(m, ((x, y, CEIL),), .06, lights=k == 6)


def linen(m):
    """Long curtains gathered at the ends of the glass, and one in the middle that the wind has got hold of."""
    with m.along(*SHELL.line("front", True)):          # x = x + 10.25
        for x, side, blow in ((1.25, -1, 0), (8.95, 1, 0), (6.55, 1, .22), (11.75, -1, 0), (15.75, 1, 0)):
            with m.at(x, -.12, 0):
                cloth.drape(m, .62, 3.2, 1.9, 0, side, tint="#efe8d8", blow=blow)
        for a, b in ((.95, 9.3), (11.4, 16.1)):
            box(m, "steel", (a, -.14, 3.21), (b, -.1, 3.235), bevel=0, tint=BRONZE)


# art ----------------------------------------------------------------------------------------------------------

def salt_pans(m, w, h, cols=6, rows=4):
    """Salt pans from the air: crooked fields of pink, rust and sea green between white banks."""
    own.band(m, w, -h / 2, h / 2, "#efe9dc")
    xs = [np.linspace(-w / 2, w / 2, cols + 1) + np.array([0, *(m.rnd(-.065, .065) * w for _ in range(cols - 1)), 0]) for _ in (0, 1)]
    zs = [np.linspace(-h / 2, h / 2, rows + 1) + np.array([0, *(m.rnd(-.09, .09) * h for _ in range(rows - 1)), 0]) for _ in (0, 1)]
    at = lambda i, j: (xs[0][i] + (xs[1][i] - xs[0][i]) * j / rows, zs[0][j] + (zs[1][j] - zs[0][j]) * i / cols)
    for i in range(cols):
        for j in range(rows):
            p = np.array([at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)])
            p = p + (p.mean(0) - p) * (.045 * np.array([1, rows / cols]))
            paint = m.pick(("#dfa79a", "#ebc8ba", "#c98474", "#7fb3ae", "#b7d2ca", "#f3e4d5", "#a8655a", "#d9a08f", "#e8d3bd", "#8fa9a0"))
            own.flat(m, p, paint, -.0205)
            if m.chance(.35):          # a second depth of water in it
                q = p[[0, 1]] * .55 + p[[3, 2]] * .45
                own.flat(m, [p[0], p[1], q[1], q[0]], m.pick(("#b9776a", "#5f9a98", "#ecd2c4")), -.021)


def horizon(m, w, h):
    """Sea, sky and nothing else."""
    for k, paint in enumerate(("#d9e2dd", "#c6d6d2", "#e9d9c4", "#e6b79c")):
        own.band(m, w, h * (.5 - .16 * (k + 1)) - .02, h * (.5 - .16 * k), paint, -.0201 - .0003 * k)
    own.band(m, w, -h / 2, -.14 * h, SEA, -.0214), own.band(m, w, -h / 2, -.33 * h, "#2c6a73", -.0218, .01 * h, 1.5)
    own.disc(m, .2 * w, .02 * h, .06 * h, "#d9705a", -.0212)


def gallery(m):
    """Two large paintings on the long wall, and a stone with a light on it."""
    with m.along(*SHELL.line("left", True)):          # x = y + 9.25
        own.framed(m, 11.4, 1.75, 2.9, 1.7, salt_pans, "teak", TEAK, y=0, bar=.025, margin=0)
    with m.along(*SHELL.line("back", True)):          # x = 10.25 - x
        own.framed(m, 11.3, 1.7, 1.5, 1.9, lambda m, w, h: salt_pans(m, w, h, 3, 5), "teak", TEAK, y=0, margin=0)
    with m.at(-9.6, -6.6 + .9):
        box(m, "travertine", (-.22, -.22, 0), (.22, .22, .95), bevel=.006, tint="#e9e2d2")
        lathe(m, "stone", [(0, 0), (.07, 0), (.09, .05), (.2, .16), (.24, .3), (.18, .44), (.06, .5), (.1, .58), (.06, .68), (0, .7)], 0, 0, .95, 16, limit=60, tint=CLAY)


# the seats in the floor ---------------------------------------------------------------------------------------

def sunken(m):
    """Three sides of deep seats under linen cushions, a table of one slab, a rug, and the fire to look at."""
    a, b, c, d, low = PIT
    deep = .95
    with m.at(0, 0, low):
        for lo, hi in (((a, d - deep), (b - 1.5, d)), ((a, c), (b - 1.5, c + deep)), ((a, c + deep), (a + deep, d - deep))):
            box(m, "teak", (*lo, 0), (*hi, .2), bevel=.006, hide="b", tint=TEAK)
        seats(m, a, b - 1.5, c, d, deep)
        furniture.rug(m, -4.9, .5, 0, 3.4, 2.9, 0, "ragrug", None, fringe=None)
        box(m, "travertine", (-6.0, -.15, .2), (-4.1, 1.1, .34), bevel=.012, tint="#e9e0cf"), box(m, "iron", (-5.6, .15, 0), (-4.5, .8, .2), bevel=0, hide="tb", tint="#2a2724")
        with m.at(-5.05, .45, .34):
            own.bowl(m, .55, -.1, 0, .2, .08, "#2f6f74", ("#d9743c", "#d9a441", "#c7c24a")), glimpses.cups(m, -.1, .25, 0, .09, 8)
            for k, paint in enumerate(("#e0d8c2", "#b9674c", "#33506a")):
                with m.at(-.55, .1, .032 * k, turn=(4, -9, 12)[k]):
                    box(m, "smooth", (-.17, -.12, 0), (.17, .12, .03), bevel=0, tint=paint)
            own.vase(m, .1, -.35, 0, .2, .09, SALT, lambda m: gardens.tuft(m, "oats", ((0, 0, -.02), (.03, .02, 0)), .55, 3))
    woven_lamp(m, -5.05, .5, 1.75)
    own.standard_lamp(m, a - .35, d + .35, FLOOR, 1.7, "#e6d3ae", "iron"), own.standard_lamp(m, b - .6, c - .4, FLOOR, 1.6, "#e6d3ae", "iron", lights=False)
    with m.at(a - .6, c - .5, FLOOR):
        gardens.potted(m, "monstera", "glazed", 0.55, .5, tint=SALT)
    with m.at(-8.95, 3.75, FLOOR):
        gardens.potted(m, "areca", "glazed", .6, .55, tint=SEA)
    shelf(m)


def woven_lamp(m, x, y, z, r=.75):
    """A dome of rattan as wide as a table, low over the middle of the seats."""
    shape = [(r, 0), (r * .96, .1), (r * .78, .25), (r * .45, .36), (.07, .42), (.05, .47)]
    for p in (shape, [(s * .99, h - .004) for s, h in shape][::-1]):
        lathe(m, "wicker", p, x, y, z, 26, limit=60, tint="#dcc08c")
    lathe(m, "teak", [(r - .02, -.02), (r + .012, -.02), (r + .012, .015), (r - .02, .015), (r - .02, -.02)], x, y, z, 26, tint="#b08a66"), rod(m, "plastic", (x, y, z + .46), (x, y, CEIL), .006, 5, end="none", tint="black")
    lathe(m, "lamp", [(0, .1), (.07, .13), (.085, .2), (.05, .27), (0, .29)], x, y, z, 12, tint="#ffdfa6")


def shelf(m):
    """On the edge of the stone wall: what the reef has given back, and a guitar."""
    guitar(m, .72, -2.25, FLOOR, 115, 10)
    shells.conches(m, (.82, 3.9, FLOOR + .84), (.82, 3.3, FLOOR + .84), 2, .22)


def seats(m, a, b, c, d, deep):
    """Mattresses on the timber, back cushions against the edge of the floor, a handful of pillows."""
    runs = [(a + deep, b, d - deep / 2, 0), (a + deep, b, c + deep / 2, 180)]
    for x0, x1, y, turn in runs:
        n = 3
        for k in range(n):
            x, w = x0 + (x1 - x0) * (k + .5) / n, (x1 - x0) / n - .01
            cloth.cushion(m, x, y, .215, w, deep - .03, .17, tint=LINEN, soft=.16, pinch=.0), cloth.cushion(m, x, y + (.3 if turn == 0 else -.3), .36, w - .05, .42, .18, tint=LINEN, soft=.3, pinch=.02, turn=turn, tip=72, plain=True)
    n, long = 4, (d - c) / 4
    for k in range(n):
        y = c + long * (k + .5)
        cloth.cushion(m, a + deep / 2, y, .215, deep - .03, long - .01, .17, tint=LINEN, soft=.16, pinch=0), cloth.cushion(m, a + .2, y, .36, long - .06, .42, .18, tint=LINEN, soft=.3, pinch=.02, turn=90, tip=72, plain=True)
    for x, y, tint, turn in ((a + .55, d - .6, PINK, -40), (a + 1.9, d - .5, SEA, 5), (b - .5, d - .5, "#d9a441", 14), (a + .6, c + .6, CLAY, 215), (b - 1.4, c + .5, SALT, 176)):
        cloth.cushion(m, x, y, .4, .48, .48, .15, tint=tint, turn=turn, tip=55, plain=True)
    cloth.towel(m, b - 1.1, d - .55, .42, 0, 1.0, .5, .5, .1, tint="#9fb9b4", second=SALT)


# the table and the door ---------------------------------------------------------------------------------------

def dining(m):
    """A slab of old mahogany on two steel legs, chairs of bent wood and cord, three lamps of blown glass."""
    x, y = 3.9, 1.5
    furniture.rug(m, x, y, 0, 3.6, 2.9, 90, "burlap", "#cdbb98", fringe=None)
    with m.at(x, y):
        for s in (-1, 1):
            box(m, "teak", (-.52 if s < 0 else .015, -1.25, .7), (-.015 if s < 0 else .5, 1.25, .76), bevel=.014, tint="#b08a66")
            box(m, "iron", (-.3, s * .85 - .02, 0), (.3, s * .85 + .02, .7), bevel=0, hide="b", tint="#2a2724")
        for s in (-1, 1):
            for k, v in enumerate((-.8, 0., .8)):
                corded(m, s * (.78 + .05 * (k == 1)), v + .04 * s, 90 * s + 4 * (k - 1))
        for k, v in enumerate((-.8, 0, .8)):
            glass_lamp(m, 0, v, 1.72 + .14 * (k == 1), ("#d9a07a", "#9fc4bd", "#e6cf9f")[k], k == 1)
        own.bowl(m, 0, -.35, .76, .22, .09, "#b08a66", None, "teak"), own.vase(m, .05, .4, .76, .34, .1, SEA, lambda m: gardens.leafy(m, "monstera", .35, 5, .22, .5))
        for s, v in ((-.28, -.85), (.28, -.8), (-.28, .85)):
            own.plate(m, s, v, .76, .14, "#d9d3c4")


def corded(m, x, y, turn):
    """A chair facing +y: round legs, a seat and a curved back wound with cord."""
    with m.at(x, y, 0, turn=turn):
        for a in (-.21, .21):
            rod(m, "teak", (a, .2, 0), (a * .95, .18, .45), .016, 7, tint="#b08a66"), rod(m, "teak", (a, -.22, 0), (a, -.24, .8), .016, 7, tint="#b08a66")
        box(m, "wicker", (-.22, -.22, .42), (.22, .2, .455), bevel=.01, tint="#d9c8a4")
        u = np.linspace(-1, 1, 9)
        m.both("wicker", [[(.23 * v, -.26 + .04 * v * v, z) for v in u] for z in (.58, .82)], tint="#d9c8a4"), tube(m, "teak", [(.235 * v, -.26 + .04 * v * v, .83) for v in u], .014, 6, tint="#b08a66")


def glass_lamp(m, x, y, z, tint, lights):
    """A bell of coloured glass on a cord."""
    shape = [(.16, 0), (.155, .07), (.1, .2), (.035, .27), (.02, .3)]
    for p in (shape, shape[::-1]):
        lathe(m, "glass", p, x, y, z, 16, tint=tint, fade=.72)
    rod(m, "plastic", (x, y, z + .29), (x, y, HIGH), .005, 5, end="none", tint="black")
    stuff, paint = lamps.glow(lights, "#ffdfa6")
    lathe(m, stuff, [(0, .05), (.04, .08), (.035, .15), (0, .18)], x, y, z, 9, tint=paint)


def entry(m):
    """A door of salt pink that turns on a pivot, higher than it needs to be, and a place for the keys."""
    with m.at(-.55, Y1 + .12, 0, turn=68):
        box(m, "gloss", (-.35, -.03, .01), (1.3, .03, 2.62), bevel=.006, tint=PINK), box(m, "brass", (1.1, .055, .5), (1.13, .075, 2.1), bevel=.004, tint="gold"), box(m, "brass", (1.1, -.075, .5), (1.13, -.055, 2.1), bevel=.004, tint="gold")
        for z in (.6, 2.):
            box(m, "brass", (1.108, -.06, z), (1.122, .06, z + .02), bevel=0, tint="gold")
    furniture.rug(m, -.1, 2.9, 0, 2.2, 1.1, 90, "burlap", "#cdbb98", fringe=None)
    with m.along((SPINE[0], Y1), (SPINE[0], SPINE[2])):
        box(m, "teak", (.35, -.36, .78), (1.75, -.03, .84), bevel=.008, tint="#b08a66"), own.bowl(m, .65, -.2, .84, .1, .04, SEA), own.vase(m, 1.4, -.2, .84, .36, .1, CLAY, lambda m: gardens.tuft(m, "oats", ((0, 0, -.02), (.03, .02, 0)), .6, 3))


# the kitchen --------------------------------------------------------------------------------------------------

def kitchen(m):
    """A wall of pale fronts with a slot of a window in it, and an island of green stone where everybody ends up."""
    left = SHELL.ins[1]          # in the back wall's frame x = left - the house's x
    a, b = left - 6.38, left - .7
    with m.along(*SHELL.line("back", True)), m.at(0, 0, FLOOR):
        hole = (left - 3.9, -.5, left - 3.2, -.16)
        tall(m, a, a + 1.25)
        made.cupboards(m, a + 1.25, b, tint=SALT, drawers=(1, 2, 7), knobs="brass", panels=False, width=.55), made.top(m, a + 1.25, b, stuff="marble", tint="#dfe3dc", hole=hole), made.sink(m, hole, tall=.34)
        m.quads("marble", [[(a + 1.25, -.005, .915), (left - 5.62, -.005, .915), (left - 5.62, -.005, 1.72), (a + 1.25, -.005, 1.72)], [(left - 5.6, -.005, .915), (b, -.005, .915), (b, -.005, 1.11), (left - 5.6, -.005, 1.11)], [(left - 1.58, -.005, 1.11), (b, -.005, 1.11), (b, -.005, 1.72), (left - 1.58, -.005, 1.72)]], tint="#dfe3dc")
        made.cupboards(m, a + 1.25, b, .36, 1.98, 2.72, "#c4ab8a", "teak", knobs="brass", panels=False, width=.7), m.quads("led", [[(a + 1.3, -.34, 1.962), (b - .05, -.34, 1.962), (b - .05, -.3, 1.962), (a + 1.3, -.3, 1.962)][::-1]], tint="#e6b36a")
        box(m, "teak", (a + 1.25, -.36, 1.965), (b, 0, 1.985), bevel=0, hide="f", tint="#c4ab8a")          # the wall cupboards have no underside of their own
        box(m, "gloss", (a + 1.95, -.52, .916), (a + 2.55, -.08, .922), bevel=0, tint="#1d1f20")
        glimpses.row(m, left - 2.6, left - 1.9, -.2, .915, ("bottle", "jar"), .28, 7), own.bowl(m, left - 2.0, -.34, .915, .15, .07, CLAY, "#8fa84a")
    island(m)


def tall(m, a, b):
    """Cupboards to the ceiling with the oven and the fridge in them."""
    made.cupboards(m, a, b, .62, .1, 2.72, SALT, knobs="brass", panels=False, width=.625)
    box(m, "gloss", (b - .6, -.655, .95), (b - .03, -.64, 1.55), bevel=.004, hide="f", tint="#1d1f20"), rod(m, "brass", (b - .55, -.69, 1.49), (b - .08, -.69, 1.49), .01, 6, tint="gold")


def island(m):
    with m.at(3.3, -5.6, FLOOR):
        box(m, "marble", (-1.5, -.5, .06), (1.5, .32, .9), bevel=0, hide="tb", tint="#4f7a6c"), box(m, "marble", (-1.55, -.55, .88), (1.55, .62, .94), bevel=.008, tint="#5f8a7a"), box(m, "dark", (-1.44, -.44, 0), (1.44, .26, .06), bevel=0, hide="tb")
        for x in (-1.05, -.35, .35, 1.05):
            stool(m, x, .78, m.rnd(-14, 14))
        own.bowl(m, -.7, .0, .94, .2, .09, SALT, ("#d9743c", "#c7c24a", "#d9a441")), box(m, "teak", (.3, -.3, .94), (.85, .05, .965), bevel=.006, tint=TEAK), own.vase(m, 1.15, .1, .94, .3, .09, SEA, lambda m: gardens.tuft(m, "fern", ((0, 0, 0), (.03, .02, 0)), .34, 3))
        glimpses.flask(m, .95, -.25, .94, .3)
        for s in (-.7, .7):
            glass_lamp(m, s, 0, 1.75, "#e6cf9f", s > 0)


def stool(m, x, y, turn):
    """A high seat of leather on one bronze rod bent twice."""
    with m.at(x, y, 0, turn=turn):
        cloth.cushion(m, 0, 0, .62, .4, .38, .08, tint=CLAY, soft=.2, pinch=0)
        for s in (-.17, .17):
            tube(m, "steel", [(s, .17, .62), (s * 1.1, .2, .02), (s * 1.1, -.2, .02), (s, -.17, .62)], .011, 6, tint=BRONZE)
        rod(m, "steel", (-.18, .19, .24), (.18, .19, .24), .01, 6, tint=BRONZE)


# along the back -----------------------------------------------------------------------------------------------

def records(m):
    """Four metres of low shelf under the window, full of records, and a pool table with a game on it."""
    with m.along(*SHELL.line("back", True)):          # x = 10.25 - x
        a, b = 13.1, 17.4
        for z in own.bookcase(m, a, b, .1, .78, .36, 2, "teak", TEAK):
            own.books(m, a + .06, b - m.rnd(.3, 1.4), -.03, z, .31)
        for s in np.linspace(a, b, 6)[1:-1]:
            box(m, "teak", (s - .012, -.36, .1), (s + .012, 0, .78), bevel=0, hide="f", tint=TEAK)
        own.records(m, a + 1.0, -.19, .802), own.sleeve(m, a + 1.6, -.06, .802, 0, paint=1), own.sleeve(m, a + 2.0, -.06, .802, 0, paint=2), own.vase(m, b - .5, -.18, .802, .34, .11, PINK, lambda m: gardens.leafy(m, "round", .4, 6, .2, .6))
    furniture.rug(m, -2.9, -6.1, 0, 4.1, 3.0, 90, "burlap", "#cdbb98", fringe=None)
    games.pool_table(m, -2.9, -6.1, 0, 90, tint=SEA, wood="#b08a66")
    with m.along((PARTING, -2.0), (PARTING, -5.)):
        own.framed(m, 1.5, 1.75, 2.1, 1.4, horizon, "teak", TEAK, y=0, margin=0)
    with m.at(-.55, -7.95):
        gardens.potted(m, "areca", "glazed", .6, .55, tint=CLAY)


def nook(m):
    """The deck bench in its corner behind a screen of teak slats."""
    with m.at(-8., -8.3):
        made.bench(m, 2.2, .8, wood="#b08a66"), made.stool(m, .2, 1.0, tint=CLAY)
    slats = np.arange(-9.2, -6.2, .13)
    blocks(m, "teak", [(-5.92, v, .02) for v in slats], [(-5.86, v + .05, 2.6) for v in slats], "klrf", "#c4ab8a", .08, grain=True)
    for z in (0, 2.6):
        box(m, "teak", (-5.94, -9.25, z), (-5.84, -6.2, z + .05), bevel=.004, tint="#b08a66")
    with m.along(*SHELL.line("left", True)):          # x = y + 9.25
        for z in own.bookcase(m, .3, 2.3, .8, 2.3, .28, 4, "teak", TEAK):
            own.books(m, .36, m.rnd(1.2, 2.2), -.03, z, .29)
