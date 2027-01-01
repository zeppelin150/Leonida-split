"""Strip 02, of 1984: pink stucco arches under a skirt of clay tiles, a clock tower that tells two times, glass blocks, neon."""
from types import SimpleNamespace

import numpy as np

from parts import gardens, props, roofs, signs, signs_more, street, trades, walls, wear
from parts.arcades import arches, bays, between, pier
from parts.doors import Arch
from parts.lamps import downlights, gas
from shop.order import model
from shop.solids import beam, box, floor, plate, rod

from .services_bits import ground_strip, stripe
from .services_strip import EDGE, HALF, SHOPS, WALK, WALL, along_back, along_front, back_wall, front_wall, fronts, on_the_roof, sides

ROOF, CEILING, DECK, LINE = 4.35, 3.38, 4.02, EDGE - .06          # the flat roof, the ceiling of the walk, where the tiles begin, the face of the arches
PINK, TEAL, SAND = "#e3a08c", "#2c8f8a", "#f0dcc0"
LOOK = SimpleNamespace(wall="#eccbb0", back="#dcae97", age=.4, ink="#2c6f6c", doors=("#2c8f8a", "#8b8f8d", "#2c8f8a", "#c9573f"),
                       names=("SUNSET REALTY", "CLOUD CASTLE", "CORAL DRUGS", "LAST CALL"))
SIGNS = (("SUNSET REALTY", "script", TEAL), ("CLOUD CASTLE", "marker", "#7a4fa0"), ("CORAL DRUGS", "heavy", "#c63f35"), ("LAST CALL", "heavy", "#1f4f8a"))


@model("cayo_strip_shops_{:02d}", (2,), dirt=.9)
def eighties(m, n):
    """Houses for sale, vapour and telephones, a pharmacy, liquor: everything a marriage needs, as they say here."""
    with along_front(m):
        front_wall(m, LOOK, ROOF)
        fronts(m, (dict(room="desks", trim="white", metal=True, riser=.45, base="panel", tint=TEAL, cards=("for_rent", "open")),
                   dict(room="shop", goods=("bottle", "packet", "jar"), trim="#3b2f55", metal=True, riser=.3, base="tiles", tint="#7a4fa0"),
                   dict(room="pharmacy", double=True, trim="white", metal=True, riser=.45, base="tiles", tint="white"),
                   dict(room="bar", goods=("bottle", "bottle", "carton"), trim="#26323c", metal=True, riser=.62, base="brick", tint="#a8664c")))
        windows(m)
    with along_back(m):
        back_wall(m, LOOK, ROOF, ("coolers", "boxes", "guarded", "breather"), turned=(1, 1, 1, 1))
    for side in sides(m):
        end_wall(m, side)
    roofs.flat(m, 2 * HALF, 2 * WALL, ROOF, .45, .2, LOOK.wall, SAND, "stucco", "membrane")
    on_the_roof(m, ROOF, ((-7.5, -2.6), (3.6, -2.4)), ((10., -3.4, "elbow"),))
    arcade(m)
    tiles(m)
    clock(m, 0., 6.72)
    walk(m)
    life(m)


def windows(m):
    """Neon in the windows, tubes on the drawing boards of 1984."""
    with m.at(SHOPS[3] - 1.7, -.01, 2.08):
        signs.neon(m, "COLD BEER", .2, "red", z=0, panel=None, lights=False)
    with m.at(SHOPS[1] + 1.75, -.01, 1.9):
        signs.neon(m, "VAPE", .24, "aqua", z=0, panel=None, lights=True)
    x = SHOPS[2] - 1.85          # a cross, as pharmacies have
    a, b = .09, .27
    cross = [(a, b), (a, a), (b, a), (b, -a), (a, -a), (a, -b), (-a, -b), (-a, -a), (-b, -a), (-b, a), (-a, a), (-a, b)]
    gas(m, [[(x + p, 2.05 + q) for p, q in cross]], "green", closed=True, lights=False)


# the arcade ------------------------------------------------------------------------------------------------------------------

def arcade(m):
    """Four wide arches on stout piers, a teal line round each, a name painted over it, a ceiling with small lamps."""
    long, deep = 2 * HALF + .1, .42
    gaps = bays(long, (1, 1, 1, 1), .62, .5)
    with m.along((long / 2, LINE), (-long / 2, LINE)):
        arches(m, long, DECK, gaps, 2.32, .78, deep, Arch, PINK, "#f3dcc8", band_=(.11, .03, "gloss", TEAL), age=.35, steps=12)
        for a, b in between(long, gaps):
            pier(m, a, b, WALK, 2.32, deep, PINK, TEAL, .3, .1, age=.5)
        for (a, b), (name, font, ink) in zip(gaps, SIGNS):
            with m.at((a + b) / 2, 0, 3.655):
                box(m, "gloss", (-2.35, -.05, -.245), (2.35, 0, .245), .012, hide="f", tint=ink), box(m, "gloss", (-2.4, -.03, -.285), (2.4, 0, .285), .01, hide="f", tint=SAND)
                with m.at(0, -.05, 0):
                    signs.raised(m, name, .34, 0, 0, font, "#fff3d6", "#8a5a3a", fit=(4.3, .35), deep=.035, off=.004, rust=0, lights=False)
        stripe(m, 0, DECK - .1, long, DECK - .01, TEAL)
        wear.band(m, "streaks", 0, long, DECK - .1, .7, .55)
    for s, a, b in ((1, (long / 2, WALL), (long / 2, LINE - deep)), (-1, (-long / 2, LINE - deep), (-long / 2, WALL))):
        with m.along(a, b):
            w = LINE - deep - WALL
            arches(m, w, DECK, [(0., w)], 2.32, .6, .36, Arch, PINK, "#f3dcc8", band_=(.1, .03, "gloss", TEAL), age=.3, steps=10)
    floor(m, "smooth", [(-HALF + .3, WALL), (HALF - .3, WALL), (HALF - .3, LINE - deep), (-HALF + .3, LINE - deep)], CEILING, cut=1.6, flip=True, tint="#f6e6d6")
    downlights(m, [(x, 6.35, CEILING) for x in np.linspace(-10.9, 10.9, 8)], lights=False)
    downlights(m, [(x, 6.35, CEILING) for x in (-9.375, -3.125, 3.125, 9.375)], lights=True)


def tiles(m):
    """A skirt of clay tiles all along the street, which hides that the roof is flat, between two little gables of stucco with teal boards."""
    low, high, out, back = DECK, 4.98, LINE + .28, WALL + .1
    a, wall = HALF + .42, HALF + .05
    roofs.cover(m, "claytile", [(a - .02, out, low), (-a, out, low), (-a, back, high), (a, back, high)], "#c4b4a4", real=False)
    roofs.eaves(m, [(a, out, low), (-a, out, low)], .2, tint=TEAL, closed=False, plain=True)
    floor(m, "smooth", [(wall - .2, LINE - .1), (wall - .2, out - .02), (-wall + .2, out - .02), (-wall + .2, LINE - .1)], low - .17, flip=True, tint="#f6e6d6")
    for s in (-1, 1):
        m.quads("smooth", [[(s * (wall - .2), LINE - .1, low - .17), (s * a, LINE - .1, low - .17), (s * a, out, low - .17), (s * (wall - .2), out, low - .17)][::-s]], tint="#f6e6d6")
        m.quads("smooth", [[(s * (wall - .1), LINE - .1, low - .17), (s * a, LINE - .1, low - .17), (s * a, LINE - .1, low + .12), (s * (wall - .1), LINE - .1, low + .12)][::s]], tint="#f6e6d6")
        m.quads("smooth", [[(s * a, LINE - .1, low - .17), (s * a, out, low - .17), (s * a, out, low + .1), (s * a, LINE - .1, low + .12)][::s]], tint="#f6e6d6")
        rake = [(s * (wall - .1), out, low - .05), (s * a, out, low - .05), (s * a, back - .1, high - .01), (s * (wall - .1), back - .1, high - .01)]
        gable = [(s * (wall + .003), back - .15, low - .01), (s * (wall + .003), LINE + .02, low - .01), (s * (wall + .003), LINE + .02, low + .1), (s * (wall + .003), back - .15, high)]
        m.quads("smooth", [rake[::s]], tint="#f6e6d6"), m.quads("stucco", [gable[::s]], tint=PINK)
        beam(m, "gloss", (s * (a + .01), out + .03, low + .005), (s * (a + .01), back - .18, high + .075), .05, .34, cut=2., tint=TEAL)
    box(m, "stone", (-a, back - .18, high - .1), (a, back + .05, high + .13), .01, cut=2., tint=SAND)
    box(m, "stucco", (-wall, back - .15, ROOF - .5), (wall, back - .02, high - .08), 0, cut=2., hide="tb", tint=PINK)


def clock(m, x, y):
    """The tower over the middle pier: two arms of stucco, a drum of glass blocks that is lit after dark, and a clock that stopped at ten past five."""
    with m.at(x, y, 0):
        for s in (-1, 1):
            box(m, "stucco", (s * .86 - .2, -.5, DECK), (s * .86 + .2, .96, 5.75), .02, cut=1.5, tint=PINK)
            box(m, "gloss", (s * .86 - .24, -.54, 5.72), (s * .86 + .24, 1., 5.86), .01, tint=TEAL)
        box(m, "stucco", (-.7, -.4, DECK), (.7, .8, 6.02), .02, hide="b", tint=SAND)
        box(m, "gloss", (-.74, -.44, 6.0), (.74, .84, 6.12), .01, tint=TEAL)
        with m.along((.7, .8), (-.7, .8)):
            with m.at(.7, -.002, 5.3):
                face(m)
            for i, j in np.ndindex(5, 2):          # glass blocks with a lamp behind them
                box(m, "led", (.1 + .245 * i, -.03, 4.28 + .245 * j), (.325 + .245 * i, .0, 4.505 + .245 * j), .006, hide="f", tint="#9fd9d2")


def face(m):
    """Its dial, bars instead of figures, hands like darts."""
    rod(m, "gloss", (0, 0, 0), (0, -.05, 0), .5, 20, tint="#7a4fa0"), rod(m, "gloss", (0, -.05, 0), (0, -.06, 0), .45, 20, tint="white")
    for k in range(12):
        a = np.radians(30 * k)
        way = np.array([np.sin(a), 0, np.cos(a)])
        beam(m, "gloss", way * .32 + (0, -.063, 0), way * .41 + (0, -.063, 0), .045, .006, up=(0, -1, 0), bevel=0, tint=(TEAL, "#c63f35")[k % 3 == 0])
    for a, long in ((60, .33), (155, .22)):
        way = np.array([np.sin(np.radians(a)), 0, np.cos(np.radians(a))])
        beam(m, "gloss", way * -.05 + (0, -.07, 0), way * long + (0, -.07, 0), .035, .008, up=(0, -1, 0), bevel=0, tint="charcoal")


# sides, walk, life ------------------------------------------------------------------------------------------------------------

def end_wall(m, side):
    """A teal wainscot; at one end a sunset with a marlin in it, as big as the wall allows, at the other the word liquor, which one reads from the bridge."""
    walls.render(m, [(0, -.4), (2 * WALL, -.4), (2 * WALL, ROOF), (0, ROOF)], [], PINK, "stucco", .5)
    stripe(m, 0, .05, 2 * WALL, .85, TEAL), stripe(m, 0, .9, 2 * WALL, .98, SAND)
    wear.band(m, "streaks", 0, 2 * WALL, ROOF, 1.4, .7), wear.band(m, "splash", 0, 2 * WALL, .03, .7, .8, -.004)
    if side > 0:
        sunset(m, WALL - .6, 2.55)
        signs_more.mural(m, "marlin", WALL - .5, 2.75, 2.5, .95)
    else:
        signs_more.painted(m, "LIQUOR", WALL, 2.7, 1.2, "heavy", "#1f4f8a", fit=(6.2, 1.25), shadow="#e9b44c", left=.95, second="ice - bait - cold beer")
        props.hang(m, "powerbox_wide", 9.5, 1.5, light=True)
    gardens.weeds(m, 2 * WALL, .35, plain=True)


def sunset(m, x, z):
    """A half sun cut into bars, in the three paints that were left over."""
    for k, tint in enumerate(("#f2c14e", "#f2a04e", "#ee7f50", "#d9566a", "#a8487e")):
        z0, r = z - .95 + .42 * (4 - k), 1.55
        w0, w1 = (float(np.sqrt(max(r * r - (q - z + .95) ** 2, .02))) for q in (z0, z0 + .32))
        m.quads("wallpaint", [[(x - w0, -.004, z0), (x + w0, -.004, z0), (x + w1, -.004, z0 + .32), (x - w1, -.004, z0 + .32)]], tint=tint)


def walk(m):
    """Red quarry tiles between a kerb of concrete, and ramps of old chewing gum."""
    half = HALF + .1
    floor(m, "saltillo", [(-half, WALL), (half, WALL), (half, EDGE - .0), (-half, EDGE - .0)], WALK, cut=1.3)
    for (a, b) in (((half, EDGE), (-half, EDGE)), ((half, WALL), (half, EDGE)), ((-half, EDGE), (-half, WALL))):
        with m.along(a, b):
            long = float(np.hypot(a[0] - b[0], a[1] - b[1]))
            box(m, "concrete", (0 if long < 5 else -.1, -.1, -.35), (long if long < 5 else long + .1, 0, WALK + .004), .01, hide="b", cut=1.5, tint="#c9bda8")
    for _ in range(8):
        wear.stain(m, m.pick(("blot", "soot")), m.rnd(-11, 11), m.rnd(6, 6.9), m.rnd(.8, 1.8), m.rnd(.5, .9), m.rnd(.2, .5), WALK + .004, flat=True)
    with m.at(0, -WALL - .55, 0, turn=180):
        ground_strip(m, HALF, -.55, .5, .6, .03)


def life(m):
    """Ice, a boat for children that takes coins, papers, lottery, planters that somebody waters."""
    with along_front(m):
        trades.freezer(m, 18.75, -.42, WALK, 180, piece="ice_ad", tint="white")
        street.paper_box(m, 12.25, -.32, WALK, 180, "#c63f35", "THE KEYHOLE"), street.paper_box(m, 12.75, -.32, WALK, 180, "#1f4f8a", "AUTO ADS", None)
        signs_more.posted(m, 6.25, 1.5, .62, 1.3, 3)
        signs_more.notice(m, "no_parking", 18.75, 2.2, .3)
    ride(m, 1.15, 6.05)
    for x in (-10.9, 10.9):
        with m.at(x, 5.85, WALK):
            gardens.potted(m, "yucca", "glazed", .5, tint="teal", plain=True)
    with m.at(-6.25, 6.0, WALK, turn=180):
        gardens.potted(m, "croton", "glazed", .45, tint="teal", plain=True)
    with m.at(8.0, 7.0, WALK):
        signs_more.sandwich(m, "for_rent", "for_rent")


def ride(m, x, y):
    """A little motor boat on a spring that rocks for a coin: the only thing in the strip that has worked every day since 1984."""
    with m.at(x, y, WALK, turn=20):
        box(m, "gloss", (-.5, -.3, 0), (.5, .3, .3), .02, hide="b", tint="#7a4fa0"), box(m, "chrome", (-.1, .3, .08), (.1, .325, .24), .003, tint="silver")
        rod(m, "chrome", (0, 0, .28), (0, 0, .48), .06, 8, tint="silver")
        with m.at(0, 0, .45, lean=-5):
            for wide, tint, shape in ((.46, "#f6efe0", [(-.62, .08), (-.5, 0), (.35, 0), (.66, .2), (.78, .36), (-.66, .32)]), (.48, "#c63f35", [(-.67, .31), (.79, .35), (.8, .41), (-.68, .37)]), (.3, "#2c8f8a", [(.02, .38), (.62, .4), (.1, .5), (.02, .5)])):
                with m.at(0, -wide / 2, 0):
                    plate(m, "gloss", shape, wide, tint=tint)
            box(m, "gloss", (-.5, -.16, .36), (-.2, .16, .46), .02, tint="#f2a04e"), box(m, "gloss", (-.56, -.16, .44), (-.48, .16, .68), .02, tint="#f2a04e")
            rod(m, "chrome", (.0, 0, .46), (-.1, 0, .6), .09, 10, tint="silver"), rod(m, "gloss", (-.68, 0, .1), (-.68, 0, .5), .07, 7, tint="charcoal")
