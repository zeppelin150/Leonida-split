"""What goes on at the Cigar Baron's House: the basket that comes down from the balcony for the bread, the domino table in the shade, the well in the court."""
import math

import numpy as np

from parts import gardens, lamps, props, rooms
from parts.mouldings import blocks
from shop.outline import circle, oblong, rounded
from shop.solids import beam, box, floor, lathe, rod, sweep, tube

from .lm_houses2_cigar import HX, UPPER
from .lm_houses2_cigar_porch import RAIL
from .lm_houses2_things import crate, lettered

IRON, IVORY, VINYL = "#33403c", "#efe9d8", "#8c3a30"


# the basket ---------------------------------------------------------------------------------------------------------

def basket(m, y, low=1.12):
    """Let down on a cord from the balcony's rail for two loaves and the paper, and left hanging so that nobody has to come down for them. y: where along it."""
    x, rail, over = HX + 1.02, UPPER + RAIL, .34
    rod(m, "rope", (HX + .955, y, rail - .01), (x, y, UPPER - .02), .007, 4, end="none"), rod(m, "rope", (x, y, UPPER - .02), (x, y, low + over), .007, 4, end="none")
    for k in range(3):
        box(m, "rope", (HX + .85, y - .035 + k * .024, rail - .05), (HX + .97, y - .014 + k * .024, rail + .012), bevel=0, tint="sand")
    with m.at(x, y, low, turn=14):
        lathe(m, "wicker", [(.13, 0), (.165, .1), (.18, .2), (.19, .205), (.19, .222), (.168, .222), (.14, .06), (0, .05)], seg=12, limit=50)
        a = np.linspace(0, math.pi, 8)
        tube(m, "wicker", np.stack([.178 * np.cos(a), 0 * a, .21 + (over - .2) * np.sin(a)], -1), .009, 5, end="none")
        lathe(m, "paint", [(.168, .16), (.09, .185), (0, .17)], seg=9, tint="#cfd9de")                                                          # a cloth over what came yesterday
        for side, lean, long in ((-.05, -24, .48), (.05, 17, .44)):
            with m.at(side, .0, .07, lean=lean, tip=m.rnd(-7, 7)):
                lathe(m, "smooth", [(.03, 0), (.043, .05), (.045, long * .6), (.034, long - .05), (0, long)], seg=7, limit=70, tint="#c98f4e")
                lathe(m, "paint", [(.047, .1), (.05, long * .52)], seg=7, limit=70, tint="#efe6cf")


def balcony_pots(m, middle):
    """Geraniums in rings on the outside of the rail, and one pot beside the door."""
    for k, y in enumerate((-.72, .18, .74)):
        with m.at(HX + 1.06, middle + y, UPPER + RAIL - .27):
            lathe(m, "iron", [(.098, .1), (.106, .1), (.106, .12), (.098, .12)], seg=9, limit=40, tint="black"), lathe(m, "smooth", [(0, -.008), (.08, -.006), (.094, .014), (.08, .004), (0, .004)], seg=9, tint="#a8603f")
            gardens.potted(m, "geranium", "clay", .18, .17, plain=True)
    with m.at(HX + .34, middle + .93, UPPER):
        gardens.potted(m, "geranium", plain=True)


# the domino table -----------------------------------------------------------------------------------------------------

def dominoes(m, x, z, half=.37, top=.73):
    """Where four old men sit from three o'clock until dark, in the wall's frame at x, on ground at z: the back seat of a car against the wall, two chairs that don't match, a crate.
    The game lies as they left it, the score hangs over it on a slate, and on the crate beside it the radio is warming up for the baseball."""
    with m.at(x, -.88, z):
        for s in (-1, 1):
            for q in (-1, 1):
                beam(m, "varnish", (s * (half - .05), q * (half - .05), 0), (s * (half - .06), q * (half - .06), top - .03), .05, .05, bevel=0, end="none", tint="tan")
        box(m, "varnish", (-half, -half, top - .1), (half, half, top), bevel=.006, tint="tan")
        floor(m, "paint", [(-half + .05, -half + .05), (half - .05, -half + .05), (half - .05, half - .05), (-half + .05, half - .05)], top + .0015, tint="#456252")
        _game(m, top + .002)
        rooms.chair(m, -.66, .02, 82, tint="#3f7f86"), rooms.chair(m, .7, -.05, -97, tint="#b98a4a")
        crate(m, .05, -.36, 0, 8, .44, .3, .4, "#b58d5c", lid=True)
    _car_seat(m, x, z)
    with m.at(x + 1.34, -.34, z):
        crate(m, 0, 0, 0, 6, .46, .4, .5, "tan", lid=True), props.prop(m, "radio", 0, 0, .502, 168, light=True)
    chalk, strokes = "#e9e6da", [[oblong(.008, .07, a + .022 * k, b)] for a, b, n in ((-.19, .04, 4), (-.07, .035, 3), (.08, .04, 4), (.19, .04, 4), (.08, -.07, 2)) for k in range(n)]
    with m.at(x, -.004, z + 1.95):
        lettered(m, rounded(.58, .46, .02, 2), [("NOS", "hand", chalk, -.14, .145, .2, .09), ("ELLOS", "hand", chalk, .14, .145, .24, .09)], "#38453f", "#8a6a44", thick=.02, age=.1,
                 more=[(chalk, strokes)])
    lamps.gooseneck(m, x, 0, z + 2.68, .5, .17, "bottle", plain=True)


def _game(m, z):
    """A line that turns at a double, and the four hands still standing on edge, the faces turned away from the neighbours."""
    lo, hi, u = [], [], -.2
    for k in range(7):
        long, deep = (.05, .026) if k != 4 else (.026, .05)
        lo.append((u, -deep / 2, z)), hi.append((u + long - .002, deep / 2, z + .009))
        u += long
    for k in range(4):
        lo.append((u - .026, .016 + k * .05, z)), hi.append((u, .016 + k * .05 + .048, z + .009))
    for k, (s, n) in enumerate(((-1, 5), (1, 4), (-1, 3), (1, 5))):
        for j in range(n):
            a, b = (j - n / 2) * .028 + m.rnd(-.002, .002), s * .255
            corner, far = ((a, b - .006), (a + .025, b + .006)) if k < 2 else ((b - .006, a), (b + .006, a + .025))
            lo.append((*corner, z)), hi.append((*far, z + .049))
    blocks(m, "plastic", lo, hi, "kflrt", IVORY, .03)
    for a, b in ((-.27, .27), (.27, -.24)):                 # coffee, by now cold
        lathe(m, "gloss", [(.02, 0), (.029, .05), (.026, .05), (.024, .036), (0, .036)], a, b, z, 8, limit=50, tint="white")


def _car_seat(m, x, z):
    """The back seat of something long and American, on two blocks: cushion and back in pleats, with a worn white piping."""
    with m.at(x, 0, z):
        for s in (-1, 1):
            box(m, "cement", (s * .42 - .1, -.4, 0), (s * .42 + .1, -.1, .19), bevel=0, hide="b", tint="#aaa59a")
        for k in range(6):
            a = -.66 + .22 * k
            box(m, "gloss", (a + .002, -.47, .19), (a + .218, -.05, .41), bevel=.035, tint=VINYL, vary=.05)
        with m.at(0, -.13, .37, tip=-9):
            for k in range(6):
                a = -.66 + .22 * k
                box(m, "gloss", (a + .002, -.06, 0), (a + .218, .06, .46), bevel=.035, tint=VINYL, vary=.05)
            box(m, "gloss", (-.67, -.045, .44), (.67, .065, .475), bevel=.012, tint="#d9d2c0")
        box(m, "gloss", (-.67, -.48, .185), (.67, -.46, .215), bevel=.006, tint="#d9d2c0")


# the well ---------------------------------------------------------------------------------------------------------------

def well(m, x, y, z, r=.86, high=.66):
    """It stands in the middle of the court, where one sees it from the street through the hall: eight sides faced with painted tiles, a stone rim, a wheel
    in an iron arch. The water is for the flowers nowadays."""
    ring = lambda far: [(far * math.cos(math.radians(a)), far * math.sin(math.radians(a))) for a in np.arange(22.5, 360, 45)]
    with m.at(x, y, z):
        outer = ring(r)
        for k in range(8):
            a, b = outer[k], outer[(k + 1) % 8]
            long = math.dist(a, b)
            with m.along(a, b):
                m.quads("stucco", [[(0, 0, .1), (long, 0, .1), (long, 0, high), (0, 0, high)]], tint="#e6d8bd")
                box(m, "stone", (long / 2 - .315, -.012, .125), (long / 2 + .315, .02, .605), bevel=.004, hide="f", tint="#d8ccb4")
                m.quads("azulejo", [[(long / 2 - .3, -.0135, .14), (long / 2 + .3, -.0135, .14), (long / 2 + .3, -.0135, .59), (long / 2 - .3, -.0135, .59)]], [[(0, 0), (.6, 0), (.6, .45), (0, .45)]])
        for section, stuff, tint in (([(-.1, 0), (.07, 0), (.07, .09), (.05, .112), (-.1, .112)], "stone", "#cfc4b0"), ([(-.24, high), (.06, high), (.07, high + .02), (.07, high + .07), (.05, high + .09), (-.22, high + .09), (-.24, high + .07)], "stone", "#dbd0bb")):
            sweep(m, stuff, section, [(*p, 0) for p in outer], closed=True, limit=30, tint=tint)
        inner = ring(r - .2)
        m.quads("stucco", [[(*inner[(k + 1) % 8], .2), (*inner[k], .2), (*inner[k], high + .01), (*inner[(k + 1) % 8], high + .01)] for k in range(8)], tint="#8f917a")
        floor(m, "gloss", inner, .33, tint="#1f3b36")
        _wheel(m, high + .09)
        for a in (-.52, .58):
            with m.at(a, .5, high + .09):
                gardens.potted(m, "geranium", "clay", .2, .19, plain=True)


def _wheel(m, foot, wide=.77, spring=.75, rise=.66):
    """The arch with a scroll at each shoulder, the wheel under its crown, the cord and the bucket."""
    a = np.linspace(0, math.pi, 15)
    line = [(wide, 0, foot), (wide, 0, foot + spring * .6)] + [(wide * math.cos(t), 0, foot + spring + rise * math.sin(t)) for t in a] + [(-wide, 0, foot + spring * .6), (-wide, 0, foot)]
    tube(m, "iron", line, .019, 6, tint=IRON)
    crown = foot + spring + rise
    for s in (-1, 1):
        lathe(m, "iron", [(.05, 0), (.05, .012), (.024, .03)], s * wide, 0, foot, 8, limit=40, tint=IRON)
        t = np.linspace(0, 1.45 * math.pi, 9)
        curl = .15 * (1 - .62 * t / t[-1])
        tube(m, "iron", np.stack([s * (wide - .17 + curl * np.cos(t)), 0 * t, foot + spring * .86 + curl * np.sin(t)], -1), .009, 4, tint=IRON)
    lathe(m, "iron", [(.02, 0), (.034, .03), (.012, .065), (.022, .09), (0, .15)], 0, 0, crown + .012, 8, limit=60, tint=IRON)
    rod(m, "iron", (0, 0, crown), (0, 0, crown - .17), .012, 5, end="none", tint=IRON)
    with m.at(0, 0, crown - .2, tip=90):
        lathe(m, "iron", [(0, -.03), (.03, -.03), (.03, -.02), (.1, -.022), (.084, 0), (.1, .022), (.03, .02), (.03, .03), (0, .03)], seg=12, limit=40, tint="#5b4a3c")
    hung, rim = foot + .5, crown - .2
    rod(m, "rope", (-.088, 0, rim), (-.088, 0, hung), .008, 4, end="none"), rod(m, "rope", (.088, 0, rim), (wide - .02, 0, foot + .34), .008, 4, end="none")
    with m.at(-.088, 0, hung - .36, turn=35):
        lathe(m, "zinc", [(.09, 0), (.13, .22), (.138, .222), (.138, .235), (.122, .235), (.085, .05), (0, .05)], seg=11, limit=50)
        t = np.linspace(0, math.pi, 7)
        tube(m, "iron", np.stack([.131 * np.cos(t), 0 * t, .22 + .14 * np.sin(t)], -1), .006, 4, end="none", tint=IRON)


def palm_ring(m, x, y, z, draw, r=.8):
    """A ring of bricks on edge under a plastered cap round the palm that has grown out of the roof, for sitting on."""
    with m.at(x, y, z):
        lathe(m, "tanbrick", [(r, 0), (r, .26)], seg=14, limit=35, tint="#d9c2a8"), lathe(m, "stucco", [(r + .03, .26), (r + .035, .33), (r - .2, .335), (r - .21, .1)], seg=14, limit=35, tint="#e3d6bd")
        floor(m, "soil", circle(r - .19, 14), .2)
        draw()
