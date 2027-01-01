"""Tapia Trust's new tower: a slim white grid on zigzag legs over a lobby of nothing but glass.

The sides of its uprights are painted the colours of the evening sky, and only those that look one way: who comes from the one end of the street sees a
sunset, who comes from the other a white building. The grid runs on over the roof, where a helipad stands on stilts, and out across the pavement.
"""
import numpy as np

from parts import fittings, gardens, modern, props, rooftop, rooms, steel, wear
from shop.solids import box, lathe, rod, tube

from .banks_back import louvres, service
from .banks_blind import coin
from .banks_crate import monogram
from .banks_glass import Skin, pane, wall
from .banks_roof import deck, duct, helipad, plant, rail
from .banks_shell import apron, belt, cladding, downlight, lifts, lobby, reception, reveal, under
from .banks_street import ashes, bollard, dome, front, mat, planter
from .banks_terrace import palm
from .banks_toys import buggy, dusk, kite, letters_on, shoal, slider, totem, valves, windsock

P, R, REACH, HALF = 1.95, 1.8, .55, .07                                    # a bay, a row, how far the grid stands out, half its thickness
GX, GY0, GY1 = 9.75, -8.7, 8.85                                            # the glass behind the grid
FOOT, ROOF, TOP = 7.2, 25.2, 27.
LX, LY0, LY1, LH = 8.2, -1.8, 6.6, 6.9                                     # the lobby
CY = -8.2                                                                  # the back of the solid part behind it
WHITE, PALE, NIGHT = "#f1eee6", "#e6e2d8", "#35306b"
SKIN = Skin((.74, .84, .88), "#d3d8d6", "steel", "#c3cacb", .07, 0., .06, .06, .32)
CLEAR = (.76, .84, .86)
LIFTS = [(i, k) for i in (4, 5) for k in range(5)]                         # bays and floors at the back without windows
SIDES = (((GX, GY1), (-GX, GY1), 10, 0), ((-GX, GY1), (-GX, GY0), 9, 1), ((-GX, GY0), (GX, GY0), 10, 0), ((GX, GY0), (GX, GY1), 9, 1))


def grid(m):
    """The whole building."""
    apron(m, 11.3, 11.1, tint="#d9d6ce", stuff="stone")
    _net(m)
    _offices(m)
    _blinds(m)
    _belly(m)
    _legs(m)
    _core(m)
    _hall(m)
    _people(m)
    _way_in(m)
    _plaza(m)
    _beds(m)
    _top(m)
    _yard(m)


# the grid and what is in it -----------------------------------------------------------------------------------

def _net(m):
    """Uprights and levels as thin as they can be, eleven rows, the last of them with only sky behind it."""
    ring = [(GX, GY0), (GX, GY1), (-GX, GY1), (-GX, GY0)]
    for k in range(12):
        z = FOOT + R * k
        belt(m, "smooth", ring, z - HALF, z + HALF, REACH, 0., WHITE, closed=True, inner=2 * HALF if k > 9 else 0, cut=P)
    for a, b, n, painted in SIDES:
        with m.along(a, b):
            _uprights(m, n, painted)
            for _ in range(n + 4):                                          # rust from the pins in it, and what the rain makes of it
                x, k = P * int(m.rnd(0, n + .99)), int(m.rnd(0, 10.99))
                wear.stain(m, m.pick(("drip", "drip", "rustrun")), x, FOOT + R * (k + 1) - HALF, HALF * 2, m.rnd(.5, 1.4), m.rnd(.3, .7), -REACH - .003)


def _uprights(m, n, painted):
    """The uprights of one wall, row by row between the levels. One cheek of each has the colours of the evening: painted says whether the left (0) or the right."""
    x = np.repeat(np.arange(n + 1) * P, 11)
    row = np.tile(np.arange(11), n + 1)
    a, b, lo, hi = x - HALF, x + HALF, FOOT + R * row + HALF, FOOT + R * (row + 1) - HALF
    near, far = np.full(len(x), -REACH), np.zeros(len(x))
    face = [np.stack([np.stack(c, -1) for c in q], 1) for q in (((a, near, lo), (b, near, lo), (b, near, hi), (a, near, hi)),
            ((a, far, lo), (a, near, lo), (a, near, hi), (a, far, hi)), ((b, near, lo), (b, far, lo), (b, far, hi), (b, near, hi)),
            ((b, far, lo), (a, far, lo), (a, far, hi), (b, far, hi)))]
    m.quads("smooth", np.concatenate([face[0], face[2 - painted], face[3][row == 10]]), tint=WHITE)
    m.quads("gloss", face[1 + painted], tint=np.repeat(dusk((row + .5) / 11) * m.dice.uniform(.94, 1.04, (len(row), 1)), 4, 0))


def _offices(m):
    """Glass behind the grid on all four sides, five floors of it, and a few bays of white wall at the back where the lifts are."""
    floors = [(z, z + .2, z + 3.42, z + 3.6) for z in FOOT + 3.6 * np.arange(5)]
    for side, (a, b, n, _) in enumerate(SIDES):
        dusty = [m.rnd(.1, .5) for _ in range(n)]
        with m.along(a, b):
            wall(m, n * P, n, floors, SKIN, "work", haze=lambda i, k: dusty[i] * (.75 if k < 2 else .25), skip=LIFTS if side == 2 else (), askew=((7, 3), None, None, (5, 1))[side])
    with m.along(*SIDES[2][:2]), m.at(4 * P):
        _lift_wall(m, 2 * P)
    for sx, sy in ((1, GY1), (-1, GY1), (-1, GY0), (1, GY0)):                # where two walls of glass meet
        box(m, "steel", (sx * GX - .05, sy - .05, FOOT), (sx * GX + .05, sy + .05, ROOF), 0, 3.6, "tb", tint=SKIN.tint)
    with m.along(*SIDES[0][:2]):
        kite(m, 6.45 * P, FOOT + 6.9 * R)


def _lift_wall(m, w):
    """The strip of wall before the lifts: white panels with a slit of glass from top to bottom."""
    slit = (w / 2 - .2, FOOT + .6, w / 2 + .2, ROOF - .6)
    cladding(m, w, FOOT, ROOF, [slit], P, R, "smooth", PALE, .03, .014, 0, .025, "#6c6a66", ends=(0, 0))
    lo = np.linspace(slit[1], slit[3], 11)
    for a, b in zip(lo, lo[1:]):
        pane(m, rooms.cell(m, "sheer"), slit[0], a, slit[2], b, (slit[0], a, slit[2], b), .1, .9, SKIN.glass)
    reveal(m, slit, -.03, .1, "smooth", PALE)
    wear.band(m, "streaks", .1, w - .1, ROOF, 5., .4, -.034)


def _blinds(m):
    """Cloth let down in some squares of the grid against the sun, in the same colours. One has come off its rail."""
    clear = {2: [(i, r) for i in (4, 5) for r in range(10)], 0: [(i, r) for i in (1, 5, 6, 7) for r in (4, 5, 6, 7)]}       # before the lifts, and round the kite
    w = P - 2 * HALF - .06
    for side, (a, b, n, _) in enumerate(SIDES):
        with m.along(a, b):
            for k in np.flatnonzero(m.dice.uniform(0, 1, n * 10) < .13):
                i, r = divmod(int(k), 10)
                if (i, r) not in clear.get(side, ()):
                    _blind(m, i * P + HALF + .03, FOOT + R * (r + 1) - HALF, w, m.pick((.45, .8, 1.2, 1.55)), dusk((r + .5) / 11))
    with m.along(*SIDES[0][:2]):
        _blind(m, P + HALF + .03, FOOT + R * 5 - HALF, w, 1.1, dusk(.4), 13.)


def _blind(m, x, z, w, drop, paint, hangs=0.):
    """One blind from a box under a level: cloth with a little belly in it, a bar at its foot. hangs tips it by some degrees. 30 triangles."""
    with m.at(x, -REACH * .62, z, lean=hangs):
        box(m, "steel", (0, -.04, -.09), (w, .04, -.002), 0, 3., "t", tint="white")
        ys, zs = (0, -.03, -.035, 0), np.linspace(-.05, -drop, 4)
        m.grid("canvas", [[(u, y * np.sin(np.pi * u / w) - .01, v) for u in np.linspace(.03, w - .03, 4)] for y, v in zip(ys[::-1], zs[::-1])], tint=np.repeat(paint[None], 16, 0))
        box(m, "steel", (.02, -.02, -drop - .03), (w - .02, .01, -drop), 0, 3., "", tint="white")


# under it -----------------------------------------------------------------------------------------------------

def _belly(m):
    """The underside of the grid: white, with dark joints where the grid would come down, lamps and a brown ring under a pipe that leaks."""
    z, holes = FOOT - HALF - .006, [(-LX, LY0, LX, LY1), (-LX, CY, 3., LY0), (3., -4.2, LX, LY0)]
    under(m, "smooth", -GX - REACH + .01, GY0 - REACH + .01, GX + REACH - .01, GY1 + REACH - .01, z, holes, tint=PALE)
    lines_ = [(GX - P * k - .012, GX - P * k + .012, a, b) for k in range(1, 10) for a, b in ((LY1, GY1 + REACH), (GY0 - REACH, CY))]
    lines_ += [(a, b, GY1 - P * k - .012, GY1 - P * k + .012) for k in range(1, 9) for a, b in ((-GX - REACH, -LX), (LX, GX + REACH))]
    m.quads("paint", [[(x0, y0, z - .003), (x0, y1, z - .003), (x1, y1, z - .003), (x1, y0, z - .003)] for x0, x1, y0, y1 in lines_], tint="#8d8a86")
    for x in (-5.85, -1.95, 1.95, 5.85):
        downlight(m, x, 7.75, z, .1, lit=abs(x) > 3)
    with m.at(6.9, 8.2, z - .004, tip=180):
        wear.stain(m, "rustwide", 0, 0, 1.5, 1.1, .7, flat=True)


def _leg(m, foot, top):
    """A leg of steel, thickest in its middle."""
    foot, top = np.array(foot, float), np.array(top, float)
    mid = (foot + top) / 2
    rod(m, "gloss", foot, mid, .075, 10, 9., taper=1.75, tint=WHITE)
    rod(m, "gloss", mid, top, .131, 10, 9., taper=.57, tint=WHITE)


def _legs(m):
    """Legs in zigzag from every second upright down to shoes of bare steel, round the two front corners and along the sides; the middle stays open for the door."""
    z, x1, y1 = FOOT - HALF - .01, GX + .18, GY1 + .18
    for s in (-1, 1):
        for x, y, tops in ((x1, y1, ((7.8, y1), (x1, GY1 - P))), (5.85, y1, ((3.9, y1), (7.8, y1))), (x1, GY1 - 2 * P, ((x1, GY1 - P), (x1, GY1 - 3 * P))), (x1, GY1 - 4 * P, ((x1, GY1 - 3 * P), (x1, GY1 - 5 * P)))):
            for a, b in tops:
                _leg(m, (s * (x + (a - x) * .03), y + (b - y) * .03, .2), (s * a, b, z))
            _shoe(m, s * x, y)
    _leg(m, (7.9, CY + .3, .2), (7.9, CY + .3, z))                          # a straight one where the cart stands
    _shoe(m, 7.9, CY + .3)


def _shoe(m, x, y):
    lathe(m, "chrome", [(.24, -.05), (.24, .02), (.15, .05), (.13, .17), (0, .19)], x, y, .05, seg=14, tint="silver")


def _core(m):
    """The solid part behind the lobby, in white panels that keep to the grid. One corner of it is left out for the cart."""
    for a, b in (((-LX, LY0), (-LX, CY)), ((-LX, CY), (3., CY)), ((3., CY), (3., -4.2)), ((3., -4.2), (LX, -4.2)), ((LX, -4.2), (LX, LY0))):
        w = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            cladding(m, w, 0, FOOT - HALF, [], P, R, "smooth", PALE, .03, .014, 0, .025, "#6c6a66", ends=(0 if a == (-LX, LY0) or a == (3., -4.2) else 1, 0 if b == (LX, LY0) or a == (3., CY) else 1))
            box(m, "stone", (.0, -.05, -.6), (w, .02, .16), 0, 2., "b", tint="#77736d")
            wear.band(m, "splash", 0, w, .16, .7, .45, -.034)
            wear.band(m, "streaks", 0, w, FOOT - .1, 2.2, .3, -.034)


# the lobby ----------------------------------------------------------------------------------------------------

def _hall(m):
    """Seven metres high and glass on three sides: a wall the colour of a deep sea, a gallery, and the shoal."""
    x0, x1 = -LX, LX
    lobby(m, x0, x1, LY0 + .03, LY1, LH, "#d9d6ce", ("stone", "#d5d1c6"), ("smooth", NIGHT), lit=0, sides=(0, 0))
    w, d, steps = 2 * LX, LY1 - LY0, (0, 1.5, 3.05, 4.6, 6.1, 10.3, 11.8, 13.35, 14.9, 16.4)
    with m.along((x1, LY1), (x0, LY1)):
        front(m, w, LH, steps, (6.1, 10.3), 3.3, "gloss", WHITE, CLEAR, .2, ends=(2, 2))
        box(m, "gloss", (-.08, -.08, LH), (w + .08, .06, FOOT - HALF), 0, 2., "t", tint=WHITE)
    for a, b, ends in (((-LX, LY1), (-LX, LY0), (0, 1)), ((LX, LY0), (LX, LY1), (1, 0))):
        with m.along(a, b):
            front(m, d, LH, [0, 1.7, 3.35, 5.05, 6.7, d], None, 3.3, "gloss", WHITE, CLEAR, .2, ends=ends)
            box(m, "stone", (0, -.06, -.6), (d, .05, .06), 0, 2., "bk", tint="#77736d")
            box(m, "gloss", (.05 * ends[1], -.08, LH), (d - .05 * ends[0], .06, FOOT - HALF), 0, 2., "t", tint=WHITE)
    for x in (-4.6, 4.6):
        under(m, "neon_white", x - .06, LY0 + 1.9, x + .06, LY1 - .7, LH - .006, cut=9., tint="#fff1d8")
    shoal(m, -3.1, 3.2, 4.9, LH, 170)


def _people(m):
    """What a lobby has for people who aren't there: a gallery with doors, a desk, gates, benches, two palms."""
    x0, x1, y = -LX + .02, LX - .02, LY0 + .03
    box(m, "smooth", (x0, y, 3.55), (x1, y + 1.5, 3.8), .01, 2., "k", tint="white")
    rail(m, [(x1, y + 1.45), (x0, y + 1.45)], 3.8, 1., "glass", "silver")
    with m.along((x1, y), (x0, y)):
        for x in (2.2, 5.4, 8.2, 11., 14.2):
            modern.bars(m, "gloss", [(x - .5, 3.8, x + .5, 5.95)], -.03, 0, "b", tint="#4a4488")
            modern.bars(m, "chrome", [(x + .3, 4.7, x + .34, 4.95)], -.06, -.03, tint="silver")
        for x in (3.1, 13.3):
            with m.at(x, 0, .055):
                lifts(m, 1.3, tint="silver")
        monogram(m, LX, 2.55, .52, "#b23a8e", "white")
    reception(m, 0, 1.5, 3.6, tint="white", glow="neon_pink")
    for x in (-6.9, -5.9, -4.9, -3.9):                                      # the gates before the lifts
        box(m, "chrome", (x - .09, .6, .06), (x + .09, 1.7, 1.), .02, 1., "b", tint="silver")
    for x, y, t in ((5.6, 4.2, 0), (5.6, 2.3, 180)):
        with m.at(x, y, .055, t):
            box(m, "smooth", (-1.1, -.3, 0), (1.1, .3, .36), .04, 2., "b", tint="white")
            box(m, "foam", (-1.08, -.28, .36), (1.08, .28, .46), .03, 2., "b", tint="#b23a8e")
    box(m, "glass", (5.1, 2.95, .4), (6.1, 3.55, .43), 0, 3., tint=CLEAR, fade=.5)
    palm(m, 7.2, 5.4, .05, "fan", 3.1, .9)
    palm(m, -7.1, 5.3, .05, "areca", 3.4, .9)


def _way_in(m):
    """A thin white roof on rods, the name on its edge, sliding doors of which one has stopped half way."""
    z, x1, y1 = 3.48, 3.5, 10.75
    box(m, "gloss", (-x1, LY1 - .06, z), (x1, y1, z + .13), .02, 1.6, tint=WHITE)
    m.quads("gloss", [[(-x1 + .12, LY1 + .1, z - .003), (-x1 + .12, y1 - .12, z - .003), (x1 - .12, y1 - .12, z - .003), (x1 - .12, LY1 + .1, z - .003)]], tint="#b23a8e")
    for s in (-1, 1):
        rod(m, "steel", (s * 2.6, y1 - 1.3, z + .1), (s * 2.6, LY1 + .6, FOOT - HALF), .018, 6, tint="silver")
        lathe(m, "steel", [(.05, 0), (.05, .03), (.02, .05)], s * 2.6, y1 - 1.3, z + .13, seg=8, tint="silver")
        downlight(m, s * 1.6, 9., z - .004, .08)
    with m.along((x1, y1 - .12), (-x1, y1 - .12)):
        letters_on(m, "TAPIA TRUST", .82, x1, z + .13, tint="#c4267f", side="#5a2a86")
        wear.band(m, "streaks", .1, 2 * x1 - .1, z + .11, .1, .5, -.125)
    with m.along((2.1, LY1), (-2.1, LY1)), m.at(2.1, 0, .06):
        slider(m, 4.12, 3.24)
    mat(m, 0, LY1 - 1.1, .058, 3.2, 1.5, NIGHT)


# outside ------------------------------------------------------------------------------------------------------

def _plaza(m):
    """Pale stone with the lines of the grid drawn on across it, a long bench, a blade with names, posts of steel, agaves in a trough."""
    z = .054
    lines_ = [(GX - P * k - .03, LY1, GX - P * k + .03, 11.08) for k in range(11)] + [(-11.28, y - .03, 11.28, y + .03) for y in (GY1, 10.8)]
    lines_ += [(a, GY1 - P * k - .03, b, GY1 - P * k + .03) for k in range(1, 9) for a, b in ((-11.28, -LX - .06), (LX + .06, 11.28))]
    m.quads("stone", [[(a, b, z), (c, b, z), (c, d, z), (a, d, z)] for a, b, c, d in lines_], tint="#77736d")
    totem(m, 6.7, 10.35, .05, ("TAPIA TRUST", "MERIDIAN BANK", "ISLAS Y MARES S.A.", "ALTAMAR HOLDINGS", "FIDEICOMISO 9", "M. R. Q. LTD", "CORDILLERA 2", "VACANT"))
    for x in (-10.4, -8.6, -6.8, 4.1, 9.2, 10.6):
        bollard(m, x, 10.95, .05)
    coin(m, -8.5, 10.05)
    with m.at(-5.15, 9.95, .05):
        box(m, "smooth", (-1.75, -.27, .3), (1.75, .27, .44), .03, 1.5, tint="white")
        for s in (-1, 1):
            box(m, "steel", (s * 1.2 - .05, -.2, 0), (s * 1.2 + .05, .2, .3), 0, 2., "tb", tint="charcoal")
    planter(m, -7.9, 7.05, -2.9, 7.65, .05, .5, "smooth", "white", "agave", plain=True)
    ashes(m, 3.4, 7.2)
    props.prop(m, "bucket", 6.95, 8.15, .05, 30, light=True)                 # under the pipe that leaks
    props.prop(m, "sign_wet", 6.2, 8.5, .05, 25, light=True)
    rooftop.puddle(m, 7.1, 7.95, .056, 1.1, .7)
    with m.along((LX, LY1), (-LX, LY1)):
        dome(m, 5.9, 3.05, -.07)


def _beds(m):
    """Green under the overhang on both sides, between the glass and the legs: what is too big for an office."""
    for s in (-1, 1):
        x0, x1 = sorted((s * 8.55, s * 9.5))
        planter(m, x0, -1.2, x1, 6.1, .05, .42, "smooth", "white", None)
        for k in range(9):
            with m.at(s * (9.03 + m.rnd(-.12, .12)), -.75 + .8 * k, .37, m.rnd(0, 360), size=m.rnd(.85, 1.15)):
                _one(m, ("monstera", "fern", "heart", "fern", "round", "monstera", "fern", "striped", "heart")[k])


def _one(m, kind):
    """One plant of a shady bed."""
    if kind == "fern":
        gardens.fern(m, 1.)
    else:
        gardens.leafy(m, kind, 1.05, 11, .46, 1.15)


def _yard(m):
    """Behind: the cart on its cable, red pipes for the fire brigade, a door, the breath of the machines."""
    with m.along((-LX, CY), (3., CY)):
        service(m, 1.9, "#8b8a92", y=-.03, number="2")
        louvres(m, 4., .9, 7.4, 3.3, -.14, "#b9b7b0")
        louvres(m, 1., 4.9, 10.2, 6.5, -.14, "#b9b7b0")
        wear.stain(m, "soot", 5.7, 3.5, 3.4, 1.2, .5, -.036)
        wear.stain(m, "rustrun", 7.9, 4.8, .7, 2.3, .5, -.036)
        with m.at(y=-.034):
            valves(m, 9.3)
            fittings.conduit(m, ((.6, 0, 7.), (.6, 0, 1.3)), .03)
        props.hang(m, "powerbox_wide", .6, .95, -.04, light=True)
    buggy(m, 5.4, -6.7, .05, 180)
    with m.along((3., -4.2), (LX, -4.2)):
        box(m, "plastic", (.9, -.2, 1.), (1.2, -.03, 1.5), .02, 2., tint="white")
        modern.bars(m, "plastic", [(1.01, 1.36, 1.09, 1.4)], -.203, -.2, "lrtb", tint="#8dffb0")
        service(m, 3.9, "#8b8a92", y=-.03, number="1")
    tube(m, "rubber", [(4.05, -4.42, 1.05), (4.05, -4.6, .5), (4.3, -4.8, .1), (4.7, -5.1, .08), (4.9, -5.45, .3), (4.84, -5.55, .55)], .014, 5, tint="black")
    box(m, "rubber", (4.4, -5.05, .05), (6.4, -4.9, .15), .02, 2., "b", tint="yellow")


# the roof -----------------------------------------------------------------------------------------------------

def _top(m):
    """A pale roof inside the last row of the grid: machines on one side, the landing place on stilts on the other."""
    z = ROOF + .03
    deck(m, -GX, GY0, GX, GY1, z, "cement", "#dcd8cd", puddles=3)
    plant(m, [("packaged", -7.6, 4.8, 90), ("packaged", -7.6, 1.6, 90), ("packaged", -7.6, -1.6, 90), ("vent", -4.6, 6.9, 0), ("vent", -4.1, 6.9, 0), ("hatch", -5.2, 3.4, 0)], z)
    duct(m, [(-6.1, -2.6, z + .5), (-6.1, 5.6, z + .5)], .5, .4, "white")
    box(m, "smooth", (-7.9, -7.6, z - .01), (-3.2, -4.2, z + 2.3), .02, 1.8, "b", tint=PALE)
    with m.along((-3.2, -7.6), (-3.2, -4.2)):
        service(m, 1.6, "#8b8a92", y=-.005, number=None, lit=False)
    with m.at(5.4, 4.2, z):
        _pad(m, 5.1, 3.05)


def _pad(m, r, high):
    """The landing place about the origin, high over the roof: a thin disc, a ring beam, six legs that lean out, a net for whoever steps back too far, a stair."""
    t = np.linspace(0, 2 * np.pi, 37)
    c, s = np.cos(t), np.sin(t)
    lathe(m, "smooth", [(0, high - .5), (r * .7, high - .42), (r, high - .16), (r, high), (r - .03, high - .02)], seg=36, limit=30, tint=WHITE)
    helipad(m, 0, 0, high - .03, r - .002, "#67707a", "#f2eee4", "#f2c12e", 5)
    for k in range(6):
        a = np.pi * (2 * k + 1) / 6
        _leg(m, (1.9 * np.cos(a), 1.9 * np.sin(a), 0), (3.7 * np.cos(a), 3.7 * np.sin(a), high - .38))
    outer = [np.stack([c * d, s * d, np.full(37, h)], -1) for d, h in ((r + .02, high - .1), (r + .95, high + .12))]
    m.grid("mesh", outer, tint="#8f9496")
    m.grid("mesh", outer[::-1], tint="#8f9496")
    for k in range(18):
        a = np.pi * k / 9
        rod(m, "steel", (r * np.cos(a), r * np.sin(a), high - .11), ((r + .95) * np.cos(a), (r + .95) * np.sin(a), high + .11), .018, 4, tint="silver")
    tube(m, "steel", [tuple(q) for q in outer[1]], .02, 5, tint="silver")
    with m.at(-r - 3.2, -2.2, 0, -90):
        steel.stair(m, high - .03, 3.75, .8, tint="silver", rail="white", plain=True)
    windsock(m, -r * .72, -r * .68, high - .1, 1.95)
