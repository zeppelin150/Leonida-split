"""Tapia Trust's tower, 1989: rose and cream stone in bands, a window sixteen metres high under an arch, a split gable with a clock in it that stopped at
nine minutes past four.

Nobody has wound the clock because nobody knows whose job it is. The copper has run down the stone ever since the day it was put on. Round the back
somebody is emptying the third floor into a skip.
"""
import math

import numpy as np

from parts import fittings, gardens, modern, plants, rooftop, rooms, signs_more, steel, stone, walls, wear
from shop.outline import arch
from shop.solids import box, lathe, panel, plate, rod, sweep

from .banks_arches import COPPER, CREAM, GLASS, GOLD, NAVY, ROSE, arch_glass, arched, banded, oriel, square
from .banks_back import chute, coolers, garage, keypad, louvres, service, skip
from .banks_blind import condenser
from .banks_crate import monogram
from .banks_gable import CORNICE, RENDER, VERDIGRIS, X, Y0, Y1, crown
from .banks_glass import Skin, wall
from .banks_shell import apron, belt, cladding, downlight, flags, lifts, lobby, name, prism, reception, reveal, under
from .banks_street import cash, dome, front, intercom, planter, plates, swing

BX, BY0, BY1, BASE = 10.15, -9.05, 8.85, 5.9                               # the banded foot
FLOOR, HIGH, ATTIC = 6.3, 3.05, 21.95                                      # the floors over it, and the one with arches
SKIN = Skin(GLASS, "#40557f", "gloss", NAVY, .1, 0., .07, .08, .35)
GLASSY = (.72, .82, .88)
GRANITE = "#7d766c"


def rose(m):
    """The whole building."""
    apron(m, 11.2, 11.05, tint="#d6c6b0")
    _foot(m)
    _portico(m)
    _hall(m)
    _face(m)
    _flanks(m)
    _somebody(m)
    _rear(m)
    crown(m)
    _street(m)
    _yard(m)


# the body -----------------------------------------------------------------------------------------------------

def _stone(m, w, z0, z1, holes=()):
    cladding(m, w, z0, z1, holes, 1.3, HIGH / 4, "stone", CREAM, .04, .009, .5, .05, "#6b5a48", (1., 1.), (0, 0))


def _level(k):
    return FLOOR + HIGH * k


def _holes(spots, z=.85, w=1.3):
    """The openings for square windows at (x, floor)."""
    return [(x - w / 2, _level(k) + z, x + w / 2, _level(k) + z + w) for x, k in spots]


def _stripes(m, a, b):
    """A rose line at every floor of a wall from a to b."""
    modern.bars(m, "stone", [(a, _level(k) - .28, b, _level(k) + .02) for k in range(1, 5)], -.1, -.04, "lr", tint=ROSE, vary=.03)


def _plain(m, a, b):
    """A piece of rose wall between the arches of the top floor."""
    panel(m, "stone", [(a, ATTIC), (b, ATTIC), (b, CORNICE), (a, CORNICE)], y=-.04, tint=ROSE)


def _face(m):
    """The front: small square windows either side of one enormous one, arches over them all."""
    with m.along((X, Y1), (-X, Y1)):
        for shift, xs in ((0, (2.1, 4.3)), (2 * X - 6., (3.9, 1.7))):
            with m.at(shift):
                _shoulder(m, 6., [(x, k) for k in range(5) for x in xs])
        _great_arch(m, X)
        for x, bay in ((1.95, 2.4), (4.35, 2.4), (7.5, 2.3), (9.8, 2.3), (12.1, 2.3), (15.25, 2.4), (17.65, 2.4)):
            arched(m, x, ATTIC, bay, CORNICE - ATTIC, 1.3, .55, 1.3)
        for a, b in ((5.55, 6.35), (13.25, 14.05), (.0, .75), (18.85, 19.6)):
            _plain(m, a, b)
        wear.band(m, "streaks", .5, 2 * X - .5, CORNICE, 1.5, .4, -.045)
        for x in (4.9, 14.9):
            _pilaster(m, 5.95 if x < X else 2 * X - 5.95)
            wear.stain(m, "drip", 5.95 if x < X else 2 * X - 5.95, CORNICE, .78, CORNICE - ATTIC - .05, .8, -.045, tint=VERDIGRIS)


def _shoulder(m, w, spots):
    """A piece of stone wall w wide with its square windows at (x, floor)."""
    _stone(m, w, BASE, ATTIC, _holes(spots))
    _stripes(m, .8, 5.5)
    for x, k in spots:
        square(m, x, _level(k) + .85)


def _great_arch(m, x, half=2.7, spring=18.5):
    """Four floors of glass in navy bars under a round head, a ring of rose stone about it and a copper keystone."""
    hole, head = arch(2 * half, spring - BASE, spring - BASE + half, 20) + (x, BASE), spring + half
    plate(m, "stone", [(x - 3.8, BASE - .1), (x + 3.8, BASE - .1), (x + 3.8, ATTIC), (x - 3.8, ATTIC)], .4, [hole], y=-.036, back=False, tint=CREAM)
    plate(m, "stone", arch(2 * half + 1.1, spring - BASE, head - BASE + .55, 20) + (x, BASE), .14, [hole], y=-.18, back=False, tint=ROSE)
    box(m, "stone", (x - half, .1, BASE - .05), (x + half, .4, BASE + .1), 0, 2., "bk", tint=CREAM)
    with m.at(x - half, .32, 0):
        zs = np.linspace(BASE + .1, spring, 5)
        wall(m, 2 * half, 4, [(p, p + .62, q - .1, q) for p, q in zip(zs, zs[1:])], SKIN, "work", ends="lr", askew=(1, 2))
    with m.at(x, .32, spring):
        arch_glass(m, 2 * half, .001, "office")
        for t in np.radians((45, 90, 135)):
            _bar(m, (1.15 * math.cos(t), 1.15 * math.sin(t)), (half * math.cos(t), half * math.sin(t)))
        for r, steps in ((1.15, 13), (half, 21)):
            sweep(m, "gloss", [(-.06, 0), (.04, 0), (.04, .1), (-.06, .1)], [(r * math.cos(t), 0, r * math.sin(t)) for t in np.linspace(0, math.pi, steps)], up=(0, -1, 0), smooth=True, cut=9., tint=NAVY)
    plate(m, "steel", [(x - .32, head - .15), (x + .32, head - .15), (x + .5, head + .72), (x - .5, head + .72)], .3, y=-.34, back=False, tint=COPPER)
    wear.stain(m, "drip", x, head - .15, .7, 1.6, .7, .3, tint=VERDIGRIS)


def _bar(m, a, b, w=.07, y=-.1):
    """A glazing bar between two points of a wall's face."""
    a, b = np.array(a), np.array(b)
    n = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a) * w / 2
    plate(m, "gloss", [tuple(p) for p in (a - n, b - n, b + n, a + n)], .1, y=y, back=False, tint=NAVY)


def _pilaster(m, x):
    """A flat shaft of rose stone with a copper capital in three steps, as tall as five floors."""
    box(m, "stone", (x - .42, -.24, BASE), (x + .42, -.03, 20.9), .02, 1.5, "fb", tint=ROSE)
    for k, (wide, deep, paint) in enumerate(((.5, .32, COPPER), (.64, .42, COPPER), (.8, .54, CREAM))):
        box(m, "steel" if k < 2 else "stone", (x - wide, -deep, 20.9 + k * .35), (x + wide, -.03, 21.25 + k * .35), .015, 1.5, "f", tint=paint)
    for z in (6.5, 20.3):
        box(m, "brass", (x - .435, -.255, z), (x + .435, -.03, z + .1), 0, 2., "f", tint="gold")


def _flanks(m):
    """The two long sides: square windows either side of a copper bay, arches in the attic, a rose line at every floor."""
    xs, w = (2.2, 5.4, 8.6, 11.8, 15.), Y1 - Y0
    spots = [(x, k) for k in range(5) for x in xs if x != 8.6 or k == 0]
    for a, b in (((X, Y0), (X, Y1)), ((-X, Y1), (-X, Y0))):
        with m.along(a, b):
            _stone(m, w, BASE, ATTIC, _holes(spots))
            _stripes(m, .7, w - .7)
            for x, k in spots:
                square(m, x, _level(k) + .85)
            oriel(m, 8.6, [_level(k) for k in (1, 2, 3, 4)], SKIN)
            wear.stain(m, "drip", 8.9, _level(0) + .7, .9, .9, .6, -.048, tint="#4f9481")           # the green from its copper foot comes out again under the next sill
            for x in xs:
                arched(m, x, ATTIC, 3.2, CORNICE - ATTIC, 1.5, .5, 1.3)
            _plain(m, 0, .6)
            _plain(m, 16.6, w)
            wear.band(m, "streaks", .5, w - .5, CORNICE, 1.6, .45, -.045)
            wear.stain(m, "drip", 10.2, CORNICE, 1.2, 4.5, .7, -.05, tint=VERDIGRIS)


def _somebody(m, x=15., floor=1):
    """The one window with somebody in it: flowers on the sill, a cooler of its own and what that has dripped down the stone."""
    z = _level(floor) + .85
    with m.along((X, Y0), (X, Y1)):
        with m.at(x, -.17, z + .03):
            gardens.window_box(m, 1.3, "geranium", "royal", "ivy")
        with m.at(0, -.044):
            coolers(m, [(x - 1.6, z + .05, 1.6)])
        wear.stain(m, "drip", x - 1.6, z - .1, .9, 2.3, .75, -.048)


def _rear(m):
    """Behind, where the stone ran out: render, plain windows, a shaft of grilles. One window is out and a rubbish chute hangs from it."""
    spots, gone = [(x, k) for k in range(6) for x in (2.4, 5.4, 8.4, 14.2, 17.2)], (5.4, 3)
    with m.along((-X, Y0), (X, Y0)):
        panel(m, "stucco", walls.slab(2 * X, CORNICE - BASE, BASE), _holes(spots), cut=1.5, tint=RENDER)
        for x, k in spots:
            square(m, x, _level(k) + .85, sill=k % 2 == 0, out=0., kind="dark" if (x, k) == gone else m.pick(("blind", "dark", "office", "boxes", "papered")))
        for k in range(6):
            louvres(m, 10.6, _level(k) + .6, 12., _level(k) + 2.4, -.106, "#a59a86")
        wear.band(m, "streaks", .2, 2 * X - .2, CORNICE, 2.4, .55)
        for z in (9., 15.):
            wear.stain(m, "soot", 11.3, z, 2.6, 2.2, .4)
        fittings.conduit(m, ((9.5, 0., 25.), (9.5, 0., 6.2)), .06)
        for x in (.75, 18.85):
            fittings.conduit(m, ((x, 0., 25.2), (x, 0., 6.05)), .1)
        coolers(m, [(15.7, _level(1) + 1.1, 1.3), (15.7, _level(2) + 1.1, 2.95), (6.9, _level(4) + 1.2, 1.)])
        chute(m, 5.4, 1.5, _level(3) + .8)
        with m.at(15.7, 0, _level(4) + .75, size=.78):
            condenser(m, 0, 0, 6.)
        steel.caged(m, CORNICE - BASE - .1, x=13.05, z=BASE + .1, start=2.4, tint="#a59a86", cage=False, plain=True)
        for x, z, aim in ((3.9, _level(5) + 1.2, 30.), (6.9, _level(2) + 1.9, 12.)):
            with m.at(x, -.005, z):
                rooftop.dish(m, .5, aim, 34., wall=True, tint="#d8d2c4")
            wear.stain(m, "rustrun", x, z - .1, .3, 1.5, .7, -.006)


# the foot, the porch and the hall -----------------------------------------------------------------------------

def _foot(m):
    """Rose and cream by turns on three sides, on a kerb of grey granite."""
    belt(m, "stone", [(BX, BY1), (-BX, BY1), (-BX, BY0), (BX, BY0)], BASE - .1, BASE + .12, .16, .5, CREAM, closed=True, cut=1.8)
    _foot_front(m, 2 * BX, (BX - 2.9, .5, BX + 2.9, 4.1))
    xs, long = (2.95, 6.55, 10.15, 13.75), BY1 - BY0
    for a, b, ends in (((BX, BY0), (BX, BY1), (0, 1)), ((-BX, BY1), (-BX, BY0), (1, 0))):
        with m.along(a, b):
            banded(m, long, .5, BASE, [(x - .75, 1.7, x + .75, 3.5) for x in xs], ends=ends)
            box(m, "stone", (-.117 * ends[0], -.12, -.6), (long + .117 * ends[1], .02, .5), .01, 1.6, "fb", tint=GRANITE)
            wear.band(m, "splash", .1, long - .1, .525, .55, .5, -.085)
            for x in xs:
                square(m, x, 1.7, 1.5, 1.8, .24, out=.08, lip=0.)


def _foot_front(m, w, door):
    """The street side: the way in, three windows, a cash machine in a niche."""
    niche, windows = (1.15, .5, 2.65, 2.9), (4.6, w - 4.6, w - 2.)
    with m.along((BX, BY1), (-BX, BY1)):
        banded(m, w, .5, BASE, [door, niche, *[(x - .75, 1.7, x + .75, 3.5) for x in windows]])
        for x in windows:
            square(m, x, 1.7, 1.5, 1.8, .24, out=.08, lip=0., kind="drapes")
        reveal(m, door, 0, .5, "stone", CREAM, "lrt")
        for a, b in ((-.1, door[0]), (door[2], w + .1)):
            box(m, "stone", (a, -.12, -.6), (b, .498, .5), .01, 1.6, "fb", tint=GRANITE)
        _cash_niche(m, niche)
        for a, b in ((0, door[0]), (door[2], w)):
            wear.band(m, "splash", a + .1, b - .1, .525, .55, .45, -.085, [niche])
        plates(m, door[2] + 1.15, 2.35, ("TAPIA TRUST", "ISLAS Y MARES", "FIDEICOMISO 9", "M. R. Q. LTD", "ALTAMAR", "SIN NOMBRE S.A."), 2, 3, .42, .22, y=-.082)


def _cash_niche(m, hole):
    """A cash machine in a niche of its own, and the lamp that buzzes over it."""
    reveal(m, hole, 0, .36, "stone", CREAM, "lrt")
    with m.at((hole[0] + hole[2]) / 2, .28, .09):
        cash(m, NAVY, "CAJERO", "#ffd58a", hood=False)
        modern.bars(m, "stone", [(-.75, .41, -.5, 2.81), (.5, .41, .75, 2.81), (-.5, 2.42, .5, 2.81), (-.5, .41, .5, .56)], .04, .04, "lrtb", tint=ROSE)
    box(m, "lamp", (hole[0] + .3, .1, hole[3] - .05), (hole[2] - .3, .2, hole[3] - .005), 0, 9., "t", tint="#ffe9c4")


def _portico(m):
    """Four columns too fat for what they carry, the name on the beam, a balcony nobody has stood on since the opening."""
    x1, y0, y1, low = 4.6, BY1, 10.95, 4.1
    for x in (-3.9, -1.75, 1.75, 3.9):
        y = y1 - .62
        box(m, "stone", (x - .52, y - .52, -.3), (x + .52, y + .52, .35), .02, 1.5, "b", tint=GRANITE)
        lathe(m, "smooth", [(.46, .35), (.46, .55), (.4, .6), (.4, 1.5), (.382, 1.51), (.382, 1.53), (.4, 1.54), (.4, 2.44), (.382, 2.45), (.382, 2.47), (.4, 2.48), (.4, 3.35)], x, y, seg=28, tint=COPPER)   # cast in three drums
        lathe(m, "brass", [(.39, 3.28), (.45, 3.32), (.45, 3.44), (.39, 3.5)], x, y, seg=28, tint="gold")
        prism(m, "stone", x, y, [(3.44, .1, .1), (3.46, .36, .36), (3.85, .52, .52), (low + .02, .52, .52)], tint=CREAM)
    for lo, hi, out, paint, hide in ((low, low + .3, .08, ROSE, "kb"), (low + .298, BASE - .248, 0, CREAM, "ktb"), (BASE - .25, BASE, .2, ROSE, "k")):
        box(m, "stone", (-x1 - out, y0 - .02, lo), (x1 + out, y1 + out, hi), .015, 1.5, hide, tint=paint)
    under(m, "ply", -x1 - .0665, y0 + .002, x1 + .0665, y1 + .0665, low, tint="#c9a06a")
    with m.along((x1, y1), (-x1, y1)):
        name(m, "TAPIA TRUST", .78, x1, 5.02, "carved", "gloss", NAVY, deep=.05, off=.02, space=.18)
        wear.band(m, "streaks", .1, 2 * x1 - .1, BASE - .25, .9, .45, -.005)
    stone.balustrade(m, [(x1, y0 + .1), (x1, y1 - .05), (-x1, y1 - .05), (-x1, y0 + .1)], .85, .34, 3., plain=True, z=BASE, wide=.26, tint=CREAM)
    for x in (-2.9, 0, 2.9):
        downlight(m, x, y1 - 1.1, low - .004)
    flags(m, -x1, BY1 - .5, x1, y1 + .05, .065, .9, .9, "marble", "#d9a99b", .006, 0, .05)
    with m.along((X, Y1), (-X, Y1)):
        for x in (5.95, 2 * X - 5.95):
            signs_more.flag(m, "flag_sol", .95, x, -.26, 7.6, 2.1)


def _hall(m):
    """Squares of rose and cream, a desk like a tomb, two columns that go nowhere, and the two Ts."""
    x0, x1, y0, y1 = -5.4, 5.4, .8, BY1 - .5
    lobby(m, x0, x1, y0, y1, 4.1, "#ead9bd", ("marble", "#ead9c4"), ("marble", ROSE), gap=(-2.9, 2.9))
    tiles = [(x0 + .9 * i, y0 + .9 * j) for i in range(12) for j in range(8) if (i + j) % 2]
    m.quads("marble", [[(a, b, .058), (a + .9, b, .058), (a + .9, b + .9, .058), (a, b + .9, .058)] for a, b in tiles], tint=ROSE)
    with m.along((2.9, y1), (-2.9, y1)):
        front(m, 5.8, 4.1, [0, 1.5, 4.3, 5.8], (1.5, 4.3), 2.72, "gloss", NAVY, GLASSY, .2)
        with m.at(2.9, 0, .06):
            swing(m, 2.74, 2.64, 2, 0, "gloss", NAVY, "gold", GLASSY)
    reception(m, 0, 3.4, 3.2, tint=NAVY)
    with m.along((x1, y0), (x0, y0)):
        monogram(m, x1, 2.75, .62, NAVY, GOLD)
        for x in (1.7, 9.1):
            with m.at(x, 0, .055):
                lifts(m, 1.3, tint="gold")
    for x in (-3.5, 3.5):
        lathe(m, "smooth", [(.34, .06), (.34, .3), (.28, .34), (.28, 3.7), (.4, 3.9), (.4, 4.1)], x, 5., seg=18, tint=COPPER)
        with m.at(x * 1.33, 7.2, .055):
            gardens.potted(m, "yucca", plain=True)


# what stands about --------------------------------------------------------------------------------------------

def _street(m):
    """Balls of granite along the kerb, clipped trees in rose tubs, a bench like a little temple."""
    for x in (-6.3, -7.9, 6.3, 7.9):
        lathe(m, "stone", [(.2, 0), (.22, .04), (.3, .12), (.38, .3), (.38, .46), (.3, .64), (.18, .74), (0, .78)], x, 10.6, .05, seg=24, tint="#a39a8d")
    for x in (-7., 7.):
        _standard(m, x, BY1 + .75)
    with m.at(-8.9, BY1 + .62, .05):
        box(m, "stone", (-.95, -.24, .36), (.95, .24, .48), .015, 1.5, tint=CREAM)
        for s in (-1, 1):
            lathe(m, "smooth", [(.2, 0), (.2, .36)], s * .62, 0, seg=14, tint=COPPER)
    with m.along((BX, BY1), (-BX, BY1)):
        dome(m, 6.55, 3.9, -.08)
        intercom(m, 2 * BX - 6.6, 1.5, -.08, "brass", "gold")


def _standard(m, x, y):
    """A tree clipped to a ball on a stem, in a square tub."""
    planter(m, x - .38, y - .38, x + .38, y + .38, .05, .62, "stone", ROSE, None)
    rod(m, "dark", (x, y, .5), (x, y, 1.6), .035, 7)
    with m.at(x, y, 1.45):
        plants.bush(m, "ficus", 1.0, .95, wild=0)


def _yard(m):
    """The back: a garage that says no, the door the cleaners use, a skip full of the third floor."""
    w, gate = 2 * BX, (13.4, 0, 16.8, 2.7)
    with m.along((-BX, BY0), (BX, BY0)):
        panel(m, "stucco", walls.slab(w, BASE + .5, -.6), [gate], cut=1.4, tint="#cdbb9b")
        for a, b in ((-.02, .3), (w - .3, w + .02)):
            box(m, "stone", (a, -.06, -.6), (b, .3, BASE - .1), .01, 1.6, "fb", tint=CREAM)
        garage(m, 15.1, 3.4, 2.7, "#8c8578", "stucco", "#cdbb9b", .35)
        service(m, 2.2, NAVY, number="B")
        louvres(m, 8.6, 1., 11.6, 3.1, -.106, "#a59a86")
        wear.stain(m, "soot", 10.1, 3.3, 2.6, 1.3, .55)
        for a, b in ((.3, gate[0]), (gate[2], w - .3)):
            wear.band(m, "splash", a, b, .05, .8, .55)
        wear.band(m, "streaks", .3, w - .3, BASE - .1, 1.4, .5)
        fittings.meter(m, 18.4, 0, 1.5, 4.6)
        fittings.tap_and_hose(m, 12.5, 0, .6)
    keypad(m, 7.6, BY0 - 1.5, turn=180)
    skip(m, -4.35, BY0 - .95, turn=2)
    with m.at(-1.9, BY0 - .8, .05, 205):
        rooms.chair(m, 0, 0, 0, "plastic", "charcoal")
