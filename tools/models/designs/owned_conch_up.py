"""The upper floor of the Conch House: a bedroom across the whole front, its bed under a mosquito net; the landing, where daylight comes down through the lantern on
the roof onto a wall of books; a bathroom with a tub on feet; and the captain's study, with his telescope and somebody else's equipment in it.
"""
import math

import numpy as np

from parts import cloth, furniture, furniture_light, gardens, household, lamps, porch, porch_more, rooms as glimpses, signs_more
from parts.household_more import telescope
from parts.mouldings import blocks
from shop.solids import beam, box, lathe, panel, rod, tube

from . import owned_rooms as own, owned_things as made
from .owned_conch_plan import CEIL, CEIL2, LANTERN, RISE, SHELL, TOP, UP, WELL, WHITE

WALLS, TRIM, OAK, PINE, BLUE, MINT = "#e9e5d9", "#efebe0", "#dfae7c", "#cf9c6c", "#a9c0c2", "#b9cdbd"
X0, X1, Y0, Y1 = SHELL.ins
FORE, AFT, SPLIT = 1.1, -5.05, -1.55                           # the wall of the bedroom, the one behind the landing, and the one between bath and study
DOORS = dict(bed=(-1.0, 1.0, 2.35), bath=(-3.4, -2.4, 2.15), study=(1.2, 2.8, 2.3))          # from x to x, and how high


def rooms(m, openings):
    shell(m, openings), partitions(m), shaft(m), railing(m)
    with m.at(0, 0, UP):
        bedroom(m), landing(m), bath(m), study(m)


def shell(m, openings):
    """Floor, ceiling with the hole for the light, and the four walls, painted by rooms."""
    a, b, c, d = WELL
    for part in ((X0, Y0, a, Y1), (a, Y0, X1, b), (a, d, X1, Y1)):
        porch_more.decking(m, part, UP, .125, stuff="teak", tint=OAK, rim=0, vary=.09)
    cx, cy, r = LANTERN
    r -= .08
    for part in ((X0, Y0, X1, cy - r), (X0, cy + r, X1, Y1), (X0, cy - r, cx - r, cy + r), (cx + r, cy - r, X1, cy + r)):
        porch_more.ceiling(m, part, CEIL2, .4, .03, tint=WHITE)
    for side in ("front", "left", "back", "right"):
        wall(m, side, [v for v in openings[side] if v[1] > 3.])
    stairwell(m, openings)


def wall(m, side, things):
    a, b = SHELL.line(side, True)
    holes = SHELL.holes(side, things, True)
    with m.along(a, b):
        own.boarded(m, math.dist(a, b), UP, CEIL2, holes, WALLS, .24, trim=TRIM)
        for hole in holes:
            window = hole[1] > UP + .1
            own.casing(m, hole, TRIM, sill=window)
            if window and side == "front":
                own.curtains(m, hole, UP)


def stairwell(m, openings):
    """The strip of wall beside the stair between the two floors, which no floor covers."""
    a, b = SHELL.line("right", True)
    with m.along(a, b):
        s0, s1 = (SHELL.spot("right", y, True) for y in (WELL[3], WELL[1]))
        lo, hi = min(s0, s1), max(s0, s1)
        holes = SHELL.holes("right", [v for v in openings["right"] if 3. < v[1] < UP], True)
        panel(m, "paint", [(lo, CEIL - .01), (hi, CEIL - .01), (hi, UP + .01), (lo, UP + .01)], holes, y=-.03, cut=2, tint=WALLS)


def partitions(m):
    """Three walls of boards between the rooms, each with both its faces and the lining of its doorway."""
    partition(m, (X0, FORE), (X1, FORE), [DOORS["bed"]], WALLS, BLUE), partition(m, (X0, AFT), (X1, AFT), [DOORS["bath"], DOORS["study"]], MINT, WALLS)
    partition(m, (SPLIT, Y0), (SPLIT, AFT), [], MINT, WALLS)


def partition(m, a, b, gaps, paint, other, t=.06):
    """From a to b: paint is for the side on the right of that way, other for the left one."""
    a, b = np.array(a), np.array(b)
    long = math.dist(a, b)
    n = np.array([b[1] - a[1], a[0] - b[0]]) / long * t
    near = [(x0 - a[0], UP, x1 - a[0], UP + h) for x0, x1, h in gaps]
    far = [(long - c, low, long - v, high) for v, low, c, high in near]
    for p, q, holes, tint in ((a + n, b + n, near, paint), (b - n, a - n, far, other)):
        with m.along(tuple(p), tuple(q)):
            own.boarded(m, long, UP, CEIL2, holes, tint, .24, trim=TRIM)
            for hole in holes:
                own.casing(m, hole, TRIM, sill=False, deep=t + .001)


def shaft(m):
    """Boards up through the attic to the lantern, and the iron lamp that hangs in it on a long rod."""
    cx, cy, r = LANTERN
    r, top = r - .08, TOP + RISE - 1.1
    ring = [(cx - r, cy + r), (cx + r, cy + r), (cx + r, cy - r), (cx - r, cy - r)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        with m.along(a, b):
            own.boarded(m, 2 * r, CEIL2, top, (), WHITE, skirt=0, crown=0)
    for lo, hi in (((-r - .1, -r - .1), (r + .1, -r)), ((-r - .1, r), (r + .1, r + .1)), ((-r - .1, -r), (-r, r)), ((r, -r), (r + .1, r))):
        box(m, "gloss", (cx + lo[0], cy + lo[1], CEIL2 - .03), (cx + hi[0], cy + hi[1], CEIL2), bevel=.004, hide="t", tint=TRIM)
    lamps.chandelier(m, cx, cy, TOP + RISE - .2, 2.15, 6, .42, "#2b2c2c")
    for s in (-1, 1):
        beam(m, "teak", (cx - r, cy + .35 * s, TOP + RISE - .25), (cx + r, cy + .35 * s, TOP + RISE - .25), .06, .09, bevel=0, tint=OAK)
    beam(m, "teak", (cx, cy - .36, TOP + RISE - .22), (cx, cy + .36, TOP + RISE - .22), .07, .05, bevel=0, tint=OAK)


def railing(m):
    """Turned balusters round the top of the stair."""
    x0, y1, x1, y0 = WELL
    for a, b in (((x0 + .03, y0 + .02), (x0 + .03, y1 + .1)), ((x0 + .03, y0 + .02), (x1, y0 + .02))):
        long = math.dist(a, b)
        n = max(2, round(long / .17))
        for k in range(1, n):
            porch.turned(m, a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, UP, .9, TRIM, .019, plain=True)
        beam(m, "teak", (*a, UP + .92), (*b, UP + .92), .06, .05, bevel=.012, tint="#6d4630")
    box(m, "teak", (x0 - .025, y0 - .035, UP), (x0 + .085, y0 + .075, UP + 1.05), bevel=.01, tint="#6d4630")


# the bedroom --------------------------------------------------------------------------------------------------

def bedroom(m):
    """An iron-dark bed under white net, in the wind from the veranda doors."""
    furniture.rug(m, -2.4, 4.6, 0, 3.1, 2.3, 0, "kilim", "#7f9ea0", "#e6dcc4")
    furniture.bed(m, -2.4, 5.55, 0, 1.75, 180, "teak", "plain", "#e9e3d3")
    with m.at(-2.4, 4.72, .56):
        cloth.towel(m, 0, 0, -.02, 0, 1.95, .5, .42, .02, "quilt", "#4f8a8a")
    cloth.cushion(m, -2.75, 6.0, .68, .5, .5, .15, tint="#c65a3e", tip=-50, plain=True), cloth.cushion(m, -2.1, 6.0, .68, .5, .5, .15, "aloha", "#3f7f80", tip=-50, turn=6, plain=True)
    net(m, -2.4, 5.55, 1.15, 1.25, 2.55)
    for s in (-1, 1):
        x = -2.4 + 1.32 * s
        furniture_light.table(m, x, 6.3, 0, .42, .4, .55, 0, PINE, "teak"), glimpses.lamp(m, x, 6.35, .55, .5, "teal", .15, glow="lamp" if s > 0 else "led")
    own.bowl(m, -3.72, 6.16, .55, .06, .03, "#c65a3e")
    lamps.ceiling_fan(m, -1.0, 3.2, CEIL2 - UP, .36, .68, wood="teak", light=False)
    chest(m), dressing(m), reading(m)


def net(m, x, y, a, b, top):
    """Mosquito net from a hoop under the ceiling: gathered there, wide round the bed, open at its foot and tied to the posts."""
    lathe(m, "teak", [(.3, 0), (.315, .012), (.3, .024), (.285, .012), (.3, 0)], x, y, top, 20, tint=PINE), rod(m, "canvas", (x, y, top + .02), (x, y, CEIL2 - UP), .008, 5, tint="white")
    for s in (-1, 1):
        rod(m, "canvas", (x + .3 * s, y, top + .01), (x, y, top + .16), .005, 4, tint="white")
    u = np.radians(np.linspace(-242, 62, 73))          # the gap is at the foot of the bed
    ca, sa = np.cos(u), np.sin(u)
    square, rows = (np.abs(ca) ** 5 + np.abs(sa) ** 5) ** -.2, []
    for t in (0, .1, .25, .42, .6, .8, 1.):
        s = min(1, t / .42) ** .7                         # round at the hoop, square round the bed
        wave = 1 + .03 * np.sin(u * 17) * (.4 + t) + .02 * np.sin(u * 7 + 1)
        r = [(.3 + (wide - .3) * s) * (1 + (square - 1) * s) * wave for wide in (a, b)]
        rows.append(np.stack([x + r[0] * ca, y + r[1] * sa, np.full(len(u), top - (top - .06) * t)], -1))
    m.grid("milky", rows[::-1], tint="#f4f1e8", fade=.34)


def chest(m):
    """A sea chest at the foot, with a blanket; a chest of drawers on the left wall, a mirror over it."""
    with m.at(-2.4, 4.05):
        box(m, "teak", (-.55, -.24, .04), (.55, .24, .42), bevel=.01, tint="#6f4a32"), box(m, "teak", (-.57, -.26, .42), (.57, .26, .47), bevel=.014, tint="#7d5638")
        for x in (-.38, .38):
            box(m, "brass", (x - .02, -.265, .04), (x + .02, .265, .474), bevel=0, hide="b", tint="gold")
        household.folded(m, .2, 0, .474, 4, 2, .45, .3)
    with m.along(*SHELL.line("left", True)):          # x = y + 9.3
        with m.at(12.45, -.03):
            made.cupboards(m, -.62, .62, .48, .1, .95, "#3f6f74", drawers=(0, 1), width=.62), made.top(m, -.64, .64, .5, .95, "teak", PINE)
            box(m, "chrome", (-.36, -.02, 1.3), (.36, -.012, 2.1), bevel=0, tint="#dfe6e6")
            blocks(m, "teak", [(-.42, -.045, 1.24), (.36, -.045, 1.24), (-.36, -.045, 1.24), (-.36, -.045, 2.1)], [(-.36, 0, 2.16), (.42, 0, 2.16), (.36, 0, 1.3), (.36, 0, 2.16)], "klrtb", PINE, .02)
            own.vase(m, -.42, -.25, .985, .3, .09, "#c65a3e", fronds), glimpses.cups(m, .4, -.25, .985, .1, 8)


def fronds(m):
    gardens.tuft(m, "fern", ((.02, 0, .0), (-.03, .03, .02)), .3, 3)


def dressing(m):
    """A wardrobe of louvred doors on the right, a straw hat on its corner, a chair with yesterday's shirt."""
    with m.along(*SHELL.line("right", True)):          # x = 6.7 - y
        with m.at(3.35, -.03):
            made.cupboards(m, -.63, .63, .58, .08, 2.2, "#e2dccb", width=.63), made.top(m, -.66, .66, .62, 2.2, "gloss", "#e2dccb", thick=.06)
            for k in range(2):
                for z in np.arange(.35, 2.05, .07):
                    a = -.63 + .63 * k
                    box(m, "gloss", (a + .09, -.605, z), (a + .54, -.598, z + .045), bevel=0, hide="f", tint="#cfc8b4")
    furniture_light.chair(m, 3.9, 5.9, 0, 205, PINE, "slats", stuff="teak")
    cloth.towel(m, 3.99, 6.07, .86, 205, .42, .5, .35, .03, "aloha", "#c65a3e")


def reading(m):
    """Two cane chairs by the right window and a lamp."""
    own.round_rug(m, 2.6, 3.9, 0, .95, ("#4f8a8a", "#e0d6bd", "#c9a050", "#e0d6bd", "#4f8a8a"))
    furniture_light.chair(m, 2.3, 4.4, 0, -25, PINE, "garden", "#e9e3d3", "teak") , furniture_light.round_table(m, 3.0, 4.15, 0, .25, .5, PINE, "teak", "black", 1)
    own.standard_lamp(m, 1.75, 5.9, 0, 1.55, lights=False)
    with m.along((X1, FORE + .06), (X0, FORE + .06)):
        own.framed(m, 9.3, 1.55, 1.3, .8, own.harbour)          # seen from the bed
        own.framed(m, 3.6, 1.55, .45, .6, own.leafy, "gloss", "#2f2f2f"), own.framed(m, 3.0, 1.55, .45, .6, own.leafy, "gloss", "#2f2f2f")


# the landing --------------------------------------------------------------------------------------------------

def landing(m):
    """Where the light falls: books to the ceiling, one long bench, a fiddle-leaf tree that reaches for the lantern."""
    with m.along(*SHELL.line("left", True)):          # x = y + 9.3
        window = (9.3 - 3.3 - .47, 9.3 - 3.3 + .47)
        for a, b in ((4.4, window[0] - .16), (window[1] + .16, 10.2)):
            box(m, "gloss", (a - .0, -.33, 2.3), (b + .0, 0, 2.42), bevel=.01, hide="f", tint=TRIM)
            for z in own.bookcase(m, a, b, .1, 2.28, .3, 6, tint=TRIM):
                lo, hi = a + .04, b - .04
                cut = m.rnd(lo + .6 * (hi - lo), hi)
                own.books(m, lo, cut, -.05, z, .29)
    furniture.rug(m, -.1, -1.9, 0, 2.6, 3.4, 90, "kilim", "#a9503c", "#e0cfa6")
    furniture.sofa(m, -3.4, -2.1, 0, 2.0, 90, "#c9b48c", ("teal", "coral"))
    furniture_light.round_table(m, 0, -1.3, 0, .55, .72, PINE, "teak", "black", 0)
    own.vase(m, 0, -1.3, .73, .34, .13, "#3a6f86", branches), own.sleeve(m, .2, -1.05, .73, 200, -78, 2)
    with m.at(3.9, -4.35):
        gardens.potted(m, "areca", "glazed", tint="teal")
    with m.along((X1, AFT + .06), (X0, AFT + .06)):
        own.framed(m, 6.3, 1.6, 1.0, .74, own.harbour, "teak", PINE), signs_more.notice(m, "map", 1.75, 1.62, .8, "frame", y=-.02)


def branches(m):
    """Bare branches with red seeds."""
    for k in range(7):
        a = k * .9
        p, q = (0, 0, -.1), (.1 * math.cos(a), .1 * math.sin(a), .28)
        r = (.24 * math.cos(a + .3), .24 * math.sin(a + .3), .55 + .06 * (k % 3))
        rod(m, "dock", p, q, .005, 4, end="none"), rod(m, "dock", q, r, .004, 4, end="none")
        for t in (.4, .7, 1.):
            c = np.array(q) + (np.array(r) - q) * t
            lathe(m, "smooth", [(0, -.014), (.014, 0), (0, .014)], *c, 5, tint="#c2402e")


# the bathroom -------------------------------------------------------------------------------------------------

def bath(m):
    """Small white tiles on the floor, the tub before the window, brass pipes that one sees."""
    m.quads("tiles", [[(X0, Y0, .012), (SPLIT - .06, Y0, .012), (SPLIT - .06, AFT - .06, .012), (X0, AFT - .06, .012)]], tint="#e3e7e2")
    with m.at(-5.35, -7.2, 0, turn=90):
        tub(m)
    with m.along(*SHELL.line("back", True)):          # x = 6.3 - x
        with m.at(10.1, -.02):
            made.cupboards(m, -.5, .5, .5, .12, .82, "#3f6f74", width=.5), made.top(m, -.52, .52, .52, .82, "marble", "#e6e2d8", hole=(-.24, -.42, .24, -.14)), made.sink(m, (-.24, -.42, .24, -.14), .855, .14, tall=.24)
        with m.at(8.75, -.02):
            throne(m)
    with m.along((SPLIT - .06, AFT), (SPLIT - .06, Y0)):
        for z in (1.0, 1.35):
            rod(m, "brass", (1.2, -.09, z), (2.2, -.09, z), .012, 7, tint="gold")
        cloth.towel(m, 1.55, -.09, 1.35, 0, .5, .5, .42, tint="#e9e3d3", second="#4f8a8a"), cloth.towel(m, 1.95, -.09, 1.0, 0, .36, .34, .3, tint="#c65a3e", second="white")
    with m.at(-3.0, -5.6):
        cloth.dropped(m, .15, -.7, .02, .9, .6, "plain", "#4f8a8a", crumpled=.05, second="white", stripes="ends")
    lamps.bowl(m, -3.9, -7.2, CEIL2 - UP, .16, .14)
    with m.at(-5.85, -5.5):
        gardens.potted(m, "fern", "glazed", tint="white", plain=True)


def tub(m, long=1.65, w=.74):
    """A cast-iron tub on four brass feet, a mixer on two pipes at its end, its curtain ring left off."""
    u = np.linspace(0, 2 * math.pi, 29)
    egg = lambda a, b, z, lift=0.: [(a * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)), z + lift * max(0, -math.cos(t)) ** 2) for t in u]
    a, b = long / 2, w / 2
    outer = [egg(a * .62, b * .5, .16), egg(a * .78, b * .74, .2), egg(a * .92, b * .9, .36), egg(a * .97, b * .95, .56, .1), egg(a * 1.02, b * 1.04, .6, .1)]
    m.grid("gloss", outer, tint="#3f6f74")
    inner = [egg(a * 1.02, b * 1.04, .6, .1), egg(a * .99, b * .99, .615, .1), egg(a * .93, b * .9, .58, .1), egg(a * .85, b * .8, .3), egg(a * .6, b * .5, .22), egg(.01, .01, .21)]
    m.grid("gloss", inner, tint="#f0eee6")
    for x in (-.5, .5):
        for y in (-.2, .2):
            lathe(m, "brass", [(.03, 0), (.045, .03), (.025, .08), (.04, .2)], x, y, 0, 8, tint="gold")
    for y in (-.09, .09):
        rod(m, "brass", (a + .1, y, 0), (a + .1, y, .78), .012, 7, tint="gold"), rod(m, "brass", (a + .1, y, .78), (a - .06, y * .3, .8), .012, 7, tint="gold")
    lathe(m, "brass", [(.03, -.04), (.03, .03), (0, .035)], a - .07, 0, .8, 9, tint="gold")
    tube(m, "brass", [(a - .07, 0, .82), (a - .05, 0, 1.0), (a - .15, 0, 1.06), (a - .2, 0, .98)], .012, 7, tint="gold")
    box(m, "teak", (-.12, -b - .05, .625), (.06, b + .05, .65), bevel=.004, tint=PINE), own.bowl(m, -.03, .1, .65, .06, .03, "#c65a3e")


def throne(m):
    """The other thing a bathroom has, with its tank high on the wall and a chain."""
    lathe(m, "gloss", [(.11, 0), (.1, .05), (.08, .16), (.15, .3), (.19, .39), (.19, .41), (.15, .41), (.12, .33), (0, .28)], 0, -.34, 0, 16, tint="#f0eee6")
    lathe(m, "teak", [(.2, .412), (.2, .432), (.13, .432), (.13, .412)], 0, -.34, 0, 16, tint=PINE)
    box(m, "teak", (-.24, -.2, 1.75), (.24, 0, 2.08), bevel=.01, tint=PINE), rod(m, "brass", (0, -.1, .4), (0, -.1, 1.75), .016, 7, tint="gold")
    rod(m, "brass", (.2, -.12, 1.75), (.2, -.12, 1.15), .003, 4, tint="gold"), lathe(m, "teak", [(0, -.04), (.015, 0), (0, .04)], .2, -.12, 1.13, 7, tint=PINE)


# the study ----------------------------------------------------------------------------------------------------

def study(m):
    """The captain's desk, his telescope at the corner window, charts, and a rucksack packed for a night out."""
    with m.at(2.4, -8.55, 0):
        made.bench(m, 1.9, .8, .76, "#6d4630", "teak", "#c4701c", "#1f9a86", "#3b2a22", screens=False), made.screen(m, .35, -.2, .76, .56, .34, 180 + 8, "#c4701c")
    furniture_light.chair(m, 2.4, -7.55, 0, 180, "#31544f", "slats", "#c9a050")
    telescope(m, 5.35, -8.3, 0, -115, aim=14)
    furniture.rug(m, 2.5, -7.0, 0, 2.4, 1.7, 0, "ragrug")
    with m.along((SPLIT + .06, Y0), (SPLIT + .06, AFT)):
        for z in own.bookcase(m, 1.3, 3.0, .1, 1.9, .3, 5, "teak", PINE):
            own.books(m, 1.34, m.rnd(2.1, 2.9), -.05, z, .27)
        own.framed(m, .62, 1.55, .6, .6, own.bird, "teak", "#6d4630")
    with m.along(*SHELL.line("back", True)):          # x = 6.3 - x
        signs_more.notice(m, "tide_table", 5.05, 1.9, .5, "paper", y=-.016), signs_more.notice(m, "map", 3.55, 2.0, .55, "paper", y=-.016)
    bag(m, 4.6, -5.6), lamps.bowl(m, 2.4, -7.2, CEIL2 - UP, .17, .14)


def bag(m, x, y):
    """A bag, a pair of boots, a case that is locked."""
    cloth.cushion(m, x, y, 0, .62, .34, .36, tint="#3d4a40", turn=12, soft=.7, pinch=.02)
    for s in (-.1, .1):
        tube(m, "canvas", [(x - .2, y + s, .3), (x - .08, y + s, .44), (x + .08, y + s, .44), (x + .2, y + s, .3)], .012, 5, tint="#2b3330")
    box(m, "plastic", (x + .5, y - .2, 0), (x + .62, y + .3, .36), bevel=.012, tint="#2f3336"), box(m, "chrome", (x + .494, y - .02, .26), (x + .5, y + .12, .3), bevel=0, tint=made.STEEL)
