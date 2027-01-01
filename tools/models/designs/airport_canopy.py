"""The roof over the kerb: two long wings of white steel that rise from a gutter in the middle, on nine masts with arms, where the stand-in has its posts.
Under it all that people need who wait for a car, and the trolleys that nobody takes back.
"""
import math

import numpy as np

from parts import fittings, lamps, planting, plants_more, signs_more, street, wear, yard_more
from parts.furniture_light import bench
from parts.resort import suitcase
from shop.solids import beam, box, floor, lathe, rod

from .airport_plan import CORAL, SUN, TEAL, WHITE, words

MASTS = [-31 + 7.75 * k for k in range(9)]
HALF, OUT, LOW, HIGH, GROUND = 32., 2.5, 4.5, 4.98, .1
KERB, REAR, END = 6.8, -4.5, 44.
SKY = ("milky", "#e6f2ee")


def shelter(m):
    pavement(m)
    wings(m)
    for k, x in enumerate(MASTS):
        mast(m, x, k)
    signs(m)


def pavement(m):
    """Slabs of pale and of pink cement, a strip with studs for the blind along the road, and a kerb of stone that wheels have been up on."""
    xs = np.linspace(-END, END, 23)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        for c, d, tint in ((REAR, -1.4, "#d3cbbc"), (-1.4, 1.4, "#cfa08c"), (1.4, 5.9, "#d3cbbc"), (6.25, KERB - .16, "#c9c2b4")):
            floor(m, "paving", [(a + .006, c), (b - .006, c), (b - .006, d), (a + .006, d)], GROUND, cut=2.2, tint=tint, vary=.05)
        floor(m, "gloss", [(a, 5.9), (b, 5.9), (b, 6.25), (a, 6.25)], GROUND + .004, cut=4, tint=SUN, vary=.05)
        for u in np.arange(a + .25, b, 1.3):
            box(m, "gloss", (u - .05, 5.96, GROUND), (u + .05, 6.19, GROUND + .014), bevel=0, hide="b", tint="#c9973a")
    floor(m, "concrete", [(-END, REAR), (END, REAR), (END, KERB - .16), (-END, KERB - .16)], GROUND - .012, cut=8, tint="#77705f")          # what one sees in the joints
    yard_more.kerb(m, [(END, KERB - .02), (-END, KERB - .02)], .14, .16, stone=1.9, paint=("#d8d3c6", "#d8d3c6", "#cfa63c"))
    q = [(END, KERB - .1), (-END, KERB - .1), (-END, REAR), (END, REAR)]
    for a, b in zip(q[1:], q[2:] + q[:1]):
        with m.along(a, b):
            box(m, "concrete", (0, 0, -.5), (math.dist(a, b), .15, GROUND - .004), bevel=0, cut=4, hide="bf", tint="#b5ad9e")
    for _ in range(9):
        wear.stain(m, m.pick(("oil", "blot", "mud")), m.rnd(-30, 30), m.rnd(2, 5.5), m.rnd(.6, 1.6), m.rnd(.6, 1.2), .5, y=GROUND + .002, flat=True)


def section(y):
    """How high the roof's underside is, y out from the gutter."""
    return LOW + (HIGH - .16 - LOW) * abs(y) / OUT


def wings(m):
    """Sheet above, boards below with a skylight between every pair of masts, a broad edge with a line of coral."""
    xs = np.linspace(-HALF, HALF, 33)
    for s in (-1, 1):
        for k, (a, b) in enumerate(zip(xs, xs[1:])):
            sheet(m, s, a, b, SKY if k % 4 == 2 else ("seam", "#f7f5ee"))
        edges(m, s)
    for k, x in enumerate(MASTS[:-1]):
        y = 1.3 if k % 2 else -1.3
        lamps.downlights(m, [(aside(x + 3.4), y, section(y) - .004)], .21)
    lamps.downlights(m, [(aside(x + d), y, section(y) - .004) for x in MASTS[:-1] for d in (1.4, 5.4) for y in (-1.3, 1.3)], .11, lights=False)


def aside(x):
    """Where a lamp meant for x goes: out of the way of the skylights, which begin at -28 and come every eight metres."""
    u = (x + 28) % 8
    return x if u > 2.3 and u < 7.7 else x + 2.5 - u if 1 < u < 3 else x - (u + .5) % 8


def edges(m, s):
    """The steel along one side: two beams under it, the broad white edge and its line of coral, the slanting ends."""
    for y in (.85, 1.75):
        beam(m, "gloss", (-HALF + .1, s * y, section(y) - .05), (HALF - .1, s * y, section(y) - .05), .08, .1, bevel=0, cut=4, tint=WHITE)
    beam(m, "gloss", (-HALF, s * OUT, HIGH - .07), (HALF, s * OUT, HIGH - .07), .1, .3, bevel=.012, cut=3.9, tint=WHITE)
    beam(m, "gloss", (-HALF, s * (OUT + .055), HIGH - .17), (HALF, s * (OUT + .055), HIGH - .17), .02, .07, bevel=0, cut=3.9, tint=CORAL)
    for x in (-HALF, HALF):
        beam(m, "gloss", (x, 0, LOW + .07), (x, s * OUT, HIGH - .07), .1, .3, bevel=.012, cut=2, tint=WHITE)


def sheet(m, s, a, b, under):
    """One bay of the roof on the side s: the metal, what one sees of it from below, a seam."""
    (stuff, tint), far = under, s * OUT
    if under is SKY:
        return skylight(m, s, a, b)
    m.quads("seam", [[(a, 0, LOW + .12), (b, 0, LOW + .12), (b, far, HIGH), (a, far, HIGH)][::s]], tint="#dcdad0", vary=.05)
    m.quads(stuff, [[(b, 0, LOW), (a, 0, LOW), (a, far, section(OUT)), (b, far, section(OUT))][::s]], tint=tint, vary=.02)
    beam(m, "seam", (a, 0, LOW + .14), (a, far, HIGH + .02), .04, .06, bevel=0, cut=9, end="none", tint="#c9c7bc")


def skylight(m, s, a, b):
    """A bay that lets the day through: one sheet of ribbed fibreglass between two white boards, with bars across it."""
    low, high = lambda t: section(t * OUT), lambda t: LOW + .12 + (HIGH - LOW - .12) * t
    y0, y1 = .12, .94
    m.quads("milky", [[(a, s * y0 * OUT, high(y0) - .02), (b, s * y0 * OUT, high(y0) - .02), (b, s * y1 * OUT, high(y1) - .02), (a, s * y1 * OUT, high(y1) - .02)][::s]], tint=SKY[1], fade=.72)
    for p, q in ((0, y0), (y1, 1)):
        m.quads("seam", [[(a, s * p * OUT, high(p)), (b, s * p * OUT, high(p)), (b, s * q * OUT, high(q)), (a, s * q * OUT, high(q))][::s]], tint="#dcdad0")
        m.quads("seam", [[(b, s * p * OUT, low(p)), (a, s * p * OUT, low(p)), (a, s * q * OUT, low(q)), (b, s * q * OUT, low(q))][::s]], tint="#f7f5ee")
    for x in (a + .03, (a + b) / 2, b - .03):
        beam(m, "seam", (x, s * y0 * OUT, (low(y0) + high(y0)) / 2), (x, s * y1 * OUT, (low(y1) + high(y1)) / 2), .06 if x != (a + b) / 2 else .04, .17, bevel=0, cut=9, end="none", tint="#f7f5ee")
    for y in (y0, y1):
        beam(m, "seam", (a, s * y * OUT, (low(y) + high(y)) / 2), (b, s * y * OUT, (low(y) + high(y)) / 2), .05, high(y) - low(y) + .02, bevel=0, cut=9, end="none", tint="#f7f5ee")


def mast(m, x, k):
    """A white pipe on a foot of stone, with two arms that thin out towards the edge, and the pipe for the rain beside it."""
    lathe(m, "gloss", [(.2, GROUND + .3), (.145, GROUND + .34), (.13, 3.3), (.15, 3.36), (.15, 3.62), (.1, 3.66), (.1, LOW + .02)], x, 0, seg=14, limit=40, tint=WHITE)
    lathe(m, "stone", [(.36, GROUND), (.36, GROUND + .24), (.32, GROUND + .3), (.15, GROUND + .31)], x, 0, seg=14, limit=40, tint="#cfc6b4")
    for s in (-1, 1):
        beam(m, "gloss", (x, s * .08, 3.5), (x, s * 1.75, section(1.75) - .1), .084, .13, bevel=.01, tint=WHITE)
        beam(m, "gloss", (x, 0, LOW - .07), (x, s * 2.35, section(2.35) - .07), .09, .14, bevel=0, tint=WHITE)
    rod(m, "gloss", (x + .2, 0, GROUND), (x + .2, 0, LOW), .045, 8, end="none", tint=TEAL)
    for z in (1.2, 2.9):
        beam(m, "steel", (x + .1, 0, z), (x + .25, 0, z), .1, .04, bevel=0, tint=TEAL)
    box(m, "gloss", (x - .03, .14, 2.62), (x + .03, .78, 3.16), bevel=.008, tint=TEAL)
    for a, b in ((-1, 1), (1, -1)):
        with m.along((x + .03 * b, .46 + .32 * a), (x + .03 * b, .46 + .32 * b)):
            words(m, "ABCDEFGHI"[k], "block", (.4, .36), .32, 2.89, "#f2ecd9", -.005)


def signs(m):
    """Boards on the edge towards the road, two that hang across the pavement, one for the taxis."""
    for x, text, paint in ((-15.5, "SALIDAS · DEPARTURES", TEAL), (15.5, "LLEGADAS · ARRIVALS", TEAL)):
        with m.along((x + 4, OUT + .12), (x - 4, OUT + .12)):
            box(m, "gloss", (0, -.1, 4.42), (8, 0, 5.16), bevel=.012, cut=2.5, tint=paint)
            words(m, text, "block", (7., .42), 4, 4.8, "#f2ecd9", -.105)
            wear.band(m, "streaks", .05, 7.95, 5.1, .5, .5, y=-.103)
    with m.along((-5., -OUT - .12), (5., -OUT - .12)):          # for those who come out of the terminal
        box(m, "gloss", (0, -.1, 4.42), (10, 0, 5.12), bevel=.012, cut=2.5, tint=CORAL)
        words(m, "BIENVENIDOS · WELCOME", "block", (7.6, .4), 5, 4.78, "#f6efdc", -.105)
        wear.band(m, "streaks", .05, 9.95, 5.06, .5, .5, y=-.103)
    for x, text, paint, ink in ((-25.4, "TAXI", SUN, "#23282a"), (-3.9, "RENT A CAR  >", TEAL, "#f2ecd9"), (25.2, "GUAGUAS · BUS", SUN, "#23282a")):
        for turn in (0, 180):
            with m.at(x, 1.3, 0, turn=turn), m.along((.06, -.95), (.06, .95)):
                box(m, "gloss", (0, 0, 3.1), (1.9, .06, 3.62), bevel=.008, tint=paint)
                words(m, text, "block", (1.6, .24), .95, 3.36, ink, -.005)
        for y in (.5, 2.1):
            rod(m, "steel", (x, y, 3.6), (x, y, section(y)), .015, 5, end="none", tint=WHITE)


def waiting(m):
    """The furniture stands in the line of the masts; the ways along both sides stay open."""
    with m.at(0, 0, GROUND):
        benches(m)
        for x in (-22.6, -7.2, 8.2, 22.8):
            bin_(m, x, .0)
        for x in (-30, -25, -15, -10, -5, 0, 5, 10, 15, 20, 25, 30):
            fittings.bollard(m, x, 5.6, 0, "pipe", .85, WHITE)
        carts(m)
        for x, y, turn, paint in ((-26.2, .95, 20, "#8a3b32"), (-25.7, .9, -12, "#2f5d7c"), (11.1, 1.0, 74, "#4f7d57"), (19.9, -1.1, 190, "#c98a3c")):
            suitcase(m, x, y, 0, turn, tint=paint)
        street.paper_box(m, -6.3, .1, 0, 0, tint=CORAL, title="EL CAYO", price="DOS MONEDAS"), street.paper_box(m, -5.7, .1, 0, 0, tint=TEAL, title="LA ISLA", price="GRATIS")
        street.name_board(m, ("A  TAXI", "C  HOTEL SHUTTLES", "E  RENT A CAR", "G  GUAGUAS", "I  PARKING"), "AEROPUERTO", -1.9, -.1, 0, 0, 1.3, 2.0, post=TEAL, tint="#efe9da", back="BUEN VIAJE")
        signs_more.sandwich(m, "chalk_specials", None, x=6.6, y=.5, turn=12, lines=(("PASEOS", "white"), ("AL ARRECIFE", "yellow"), ("$40", "white")))
    for s in (-1, 1):
        garden(m, s)


def benches(m):
    """Back to back, but for two that somebody has dragged off."""
    for k, x in enumerate((-27.1, -19.4, -11.6, 3.9, 11.6, 19.4, 27.1)):
        for s in (-1, 1):
            if (k, s) not in ((2, -1), (5, 1)):
                bench(m, x + .2 * s, s * .38, 0, 2.2, 90 - 90 * s, TEAL if k % 3 else CORAL)


def bin_(m, x, y):
    """A drum with a hat, and a dish of sand on it for those who smoke their last one before the plane."""
    lathe(m, "gloss", [(.25, 0), (.27, .04), (.27, .78)], x, y, seg=12, tint=TEAL)
    lathe(m, "dark", [(.2, .78), (.2, .92)], x, y, seg=12, tint="#2b2e2e")
    lathe(m, "steel", [(.27, .78), (.2, .79)], x, y, seg=12, tint="silver"), lathe(m, "steel", [(.2, .92), (.28, .92), (.28, .97), (.22, .98), (.2, .95), (0, .95)], x, y, seg=12, tint="silver")


def carts(m):
    """A rack with eight trolleys pushed into each other, and two that stayed where the car was."""
    for k in range(8):
        cart(m, -14.2 + k * .27, -.55, 90)
    for y in (-.95, -.15):
        rod(m, "steel", (-14.9, y, .5), (-11.4, y, .5), .025, 6, tint=SUN)
        for x in (-14.9, -13.2, -11.4):
            rod(m, "steel", (x, y, 0), (x, y, .5), .025, 6, tint=SUN)
    cart(m, 14.3, 1.4, 160), cart(m, 21.9, -1.6, 35)


def cart(m, x, y, turn):
    """A trolley for cases, its front at +y: three wheels, a bed of pipe, a back with a basket, a bar to hold."""
    with m.at(x, y, 0, turn - 90 - 90):
        look = dict(tint="#b9bdb9", end="none")
        for s in (-1, 1):
            rod(m, "steel", (s * .27, -.4, .18), (s * .12, .5, .16), .014, 4, **look), rod(m, "steel", (s * .27, -.4, .14), (s * .27, -.48, 1.0), .014, 4, **look)
            caster(m, s * .27, -.41)
        caster(m, 0, .46)
        for y_at in (-.2, 0, .2, .42):
            rod(m, "steel", (-.24 + .15 * max(y_at, 0), y_at, .175), (.24 - .15 * max(y_at, 0), y_at, .175), .01, 4, **look)
        for z in (.45, .7):
            rod(m, "steel", (-.27, -.44, z), (.27, -.44, z), .01, 4, **look)
        rod(m, "rubber", (-.3, -.48, 1.0), (.3, -.48, 1.0), .02, 6, tint=CORAL)
        box(m, "gloss", (-.24, -.462, .72), (.24, -.445, .92), bevel=0, tint=SUN)


def caster(m, x, y, r=.062):
    """A small wheel in its fork."""
    rod(m, "rubber", (x - .018, y, r), (x + .018, y, r), r, 8, tint="#2c2e2f")
    rod(m, "steel", (x, y, r * 1.9), (x, y, .17), .012, 4, end="none", tint="#8d9493")


def garden(m, s):
    """Beyond the roof a bed with three palms in a low wall that one can sit on."""
    x0, x1 = (34.2, 42.6) if s > 0 else (-42.6, -34.2)
    for a, b, c, d in ((x0, -1.5, x1, -1.25), (x0, 1.25, x1, 1.5), (x0, -1.25, x0 + .25, 1.25), (x1 - .25, -1.25, x1, 1.25)):
        box(m, "stucco", (a, b, GROUND - .01), (c, d, .5), bevel=0, cut=2, hide="b", tint="#dda596")
        more = .03 if c - a > 1 else -.03          # the short ones end where the long ones begin
        box(m, "stone", (a - .03, b - more, .5), (c + .03, d + more, .57), bevel=.012, cut=2, tint="#ddd6c6")
    with m.at(0, 0, .42):
        planting.thicket(m, [(x0 + .25, -1.25), (x1 - .25, -1.25), (x1 - .25, 1.25), (x0 + .25, 1.25)], "show", .55, dense=.45, standing=.15, plain=True)
    for k in range(3):
        plants_more.royal(m, 4.6 + .8 * ((k * 2 + (s > 0)) % 3), 9, 1.9, .13, x=x0 + 1.5 + 2.7 * k, y=.2 - .4 * (k % 2), z=.42, turn=60 * k)
