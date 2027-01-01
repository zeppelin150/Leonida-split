"""Banco del Sol, 1968: a white slab whose balconies swell like the sea, their undersides painted from coral to gold, and a sun of steel rays coming up on the roof.

There is a pool on the podium for clients of a certain size. Somebody on the third floor has given up his flat and lives in his office.
"""
import math

import numpy as np

from parts import fittings, furniture, gardens, hulls, modern, props, rooms, screens, signs_more, walls, wear  # noqa: F401  (hulls brings teak)
from parts.cloth import washing
from parts.shopfront import beside
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel, plate, rod, sweep, tube

from .banks_back import louvres, service
from .banks_blind import islands
from .banks_glass import Skin, arc, wall
from .banks_roof import bigdish, deck, mast, plant
from .banks_shell import apron, belt, downlight, flags, lobby, name, over, reception, reveal, runs, script, settee, under
from .banks_street import dome, front, intercom, sheet, swing
from .banks_terrace import grow, palm, spill

X, Y0, Y1, FOOT, STOREY, N = 10.5, -2.6, 4.6, 5.2, 3.3, 6                  # the slab: half its length, its back and front, where its floors begin
ROOF = FOOT + STOREY * N
PX, PY0, PY1, BAND, TOP, DECK = 11., -9.4, 9., 4.45, 5.9, 5.1              # the podium and its white band
SUN = ("#d4543f", "#dd6c3c", "#e5853a", "#eb9b3b", "#f0b044", "#f3c35a")   # the undersides of the balconies, floor by floor
WHITE, AQUA, GOLD = "#f1ece0", "#2f9f9b", "#e9ae34"
HALL = (8., 6.6)                                                           # half the width of the porch, and where its glass stands
GLASS = (.72, .93, .9)


def sol(m):
    """The whole building."""
    apron(m, 11.1, 11.05, tint="#d9d0bf")
    _podium(m)
    _porch(m)
    _hall(m)
    _canopy(m)
    _slab(m)
    _ends(m)
    _balconies(m)
    _lodger(m)
    _crown(m)
    _pool(m)
    _street(m)
    _behind(m)


# the slab -----------------------------------------------------------------------------------------------------

def _slab(m):
    """Glass to the floor behind the balconies, strips of window and painted panels at the back, each floor in its colour of the morning."""
    for k in range(N):
        z = FOOT + STOREY * k
        skin = Skin(GLASS, SUN[k], "steel", "white", .05, 0., .05, .06, .45)
        with m.along((X, Y1), (-X, Y1)):
            wall(m, 2 * X, 14, [(z, z + .1, z + 2.7, z + STOREY)], skin, "work")
        with m.along((-X, Y0), (X, Y0)):
            wall(m, 2 * X, 14, [(z, z + 1.05, z + 2.65, z + STOREY)], skin, "work", askew=(9, 0) if k == 3 else None)
            belt(m, "smooth", [(0, 0), (2 * X, 0)], z - .12, z + .1, .09, .02, WHITE, cut=3.)
            wear.band(m, "streaks", 0, 2 * X, z + 1.02, .9, .45, -.008)
    box(m, "smooth", (-X, Y1 - .05, DECK - .05), (X, Y1 + .03, FOOT + .05), 0, 2., "bk", tint=WHITE)
    for y, a, b in ((Y1, X, -X), (Y0, -X, X)):
        with m.along((a, y), (b, y)):
            panel(m, "stucco", walls.slab(2 * X, 1.05, ROOF - .1), cut=1.5, tint=WHITE)
            wear.band(m, "streaks", 0, 2 * X, ROOF + .94, .9, .5)
    path = [(X, Y0), (X, Y1), (-X, Y1), (-X, Y0)]
    for x, y in path:
        lathe(m, "steel", [(.06, DECK), (.06, ROOF)], x, y, seg=8, tint="white")
    belt(m, "smooth", path, ROOF + .92, ROOF + 1.02, .07, .25, WHITE, closed=True, inner=1.02, cut=2.)


def _ends(m):
    """The blind ends: the name from top to bottom on a stripe of turquoise, and on the other side the stair's windows and a duct."""
    z0 = DECK
    with m.along((X, Y0), (X, Y1)):
        panel(m, "stucco", walls.slab(Y1 - Y0, ROOF + .95 - z0, z0), cut=1.5, tint=WHITE)
        a, b = 3.95, 6.25
        modern.bars(m, "tiles", [(a, z0, b, ROOF + .9)], -.05, 0, "tb", tint=AQUA)
        z = ROOF - .55
        for k, letter in enumerate("BANCO DEL SOL"):                       # the light behind DEL went out in some storm
            if letter == " ":
                z -= .75
                continue
            name(m, letter, 1.28, (a + b) / 2, z, "slab", "gloss", WHITE, y=-.05, deep=.09, off=.07, side="#cfc8b8", halo=None if 5 < k < 9 else ("neon_white", "led", "led")[k % 3])
            z -= 1.5
        wear.band(m, "streaks", 0, Y1 - Y0, ROOF + .9, 3.2, .5, -.006)
        wear.stain(m, "drip", 2.2, 17.5, 1.1, 5., .5, -.006)
        for z in FOOT + STOREY * np.arange(1, N):
            modern.bars(m, "paint", [(0, z - .012, a, z + .012), (b, z - .012, Y1 - Y0, z + .012)], -.004, 0, "lrtb", tint="#b5aea0")
    with m.along((-X, Y1), (-X, Y0)):
        slot = (1.9, FOOT + .6, 3.3, ROOF - .6)
        panel(m, "stucco", walls.slab(Y1 - Y0, ROOF + .95 - z0, z0), [slot], cut=1.5, tint=WHITE)
        reveal(m, slot, 0, .2, "tiles", AQUA)
        levels = np.linspace(slot[1], slot[3], 9)
        with m.at(slot[0], .18, 0):
            wall(m, 1.4, 2, [(a, a + .5, b, b) for a, b in zip(levels, levels[1:])], Skin(GLASS, AQUA, "steel", "white", .05, 0., .05, .06, .1), "tower")
        wear.band(m, "streaks", 0, Y1 - Y0, ROOF + .9, 2.6, .5, -.006)
        beam(m, "zinc", (5.6, -.24, z0), (5.6, -.24, ROOF + .6), .5, .42, bevel=0, cut=1.4, tint="silver")
        for z in np.arange(z0 + 1, ROOF + .5, 2.2):
            beam(m, "zinc", (5.6, -.24, z), (5.6, -.24, z + .05), .56, .48, bevel=0, tint="grey")
            wear.stain(m, "rustrun", 5.28, z, .2, .9, .6, -.006)


# balconies ----------------------------------------------------------------------------------------------------

def _edge(k):
    """The rim of a floor's balcony from its right end to its left: a swell that has moved on a little with every floor."""
    bend = [(X - 1.7 * (1 - math.cos(a)), math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
    xs = bend + [(x, 1.) for x in np.linspace(X - 1.7, -X + 1.7, 33)[1:-1]] + [(-x, s) for x, s in bend[::-1]]
    return [(x, Y1 + s * (2.3 + 1.2 * math.sin(x * .58 + k * .8))) for x, s in xs]


def _balconies(m):
    for k in range(1, N + 1):
        _balcony(m, _edge(k), FOOT + STOREY * k - .14, SUN[k - 1], k == N)


def _balcony(m, rim, z, paint, last):
    """One floor's balcony: a white lip, a painted underside, and, but for the roof over the last one, a floor and a rail of glass."""
    rim3, flat, share = [(x, y, z) for x, y in rim], beside(rim, -.03), (0, .5, 1)
    m.grid("smooth", [[(x, Y1 + (y - Y1) * f, z) for x, y in flat] for f in share], tint=paint)
    m.grid("concrete", [[(x, Y1 + (y - Y1) * f, z + .2) for x, y in flat[::-1]] for f in share], tint="#d8d0c0")
    sweep(m, "smooth", [(-.06, -.005), (-.01, -.005), (.02, .03), (.02, .17), (-.01, .205), (-.06, .205)], rim3, smooth=True, ring_closed=False, cut=9., caps=False, tint=WHITE)
    runs(m, rim, z + .19, .18, .6, -.02)
    if not last:
        _rail(m, beside(rim, -.1), z + .2)


def _rail(m, rim, z):
    """Panes of glass and a white bar along a balcony's rim, its floor at z."""
    sweep(m, "steel", [(-.03, .82), (.03, .82), (.03, .87), (-.03, .87)], [(x, y, z + .2) for x, y in rim], smooth=True, cut=9., tint="white")
    sheet(m, [[(*a, z + .1), (*b, z + .1), (*b, z + 1.), (*a, z + 1.)] for a, b in zip(rim, rim[1:])], (.50, .80, .78), .3)
    for x, y in rim[1:-1:2]:
        box(m, "steel", (x - .018, y - .018, z), (x + .018, y + .018, z + 1.02), 0, 9., "tb", tint="white")


def _lodger(m):
    """The third floor, right: his washing, his herbs, his chair and his parasol. The others have an ashtray and a plant each."""
    z = FOOT + 2 * STOREY + .065
    washing(m, (7.1, 5.15, z + 2.15), (3.3, 5.15, z + 2.15), .1, ("shirt", "trousers", "towel", "shirt", "shorts"))
    for x, kind in ((9.2, "geranium"), (8.3, "aloe"), (7.3, "yucca"), (6.4, "fern"), (5.6, "croton"), (4.6, "geranium")):
        y = np.interp(x, [p[0] for p in _edge(2)][::-1], [p[1] for p in _edge(2)][::-1])
        with m.at(x, y - .42, z):
            gardens.potted(m, kind, plain=True)
    props.prop(m, "chair_plastic", 7.8, 5.9, z, 20, light=True)
    furniture.umbrella(m, 8.7, 5.9, z, 1., 2.3, tints=("coral", "cream"), plain=True)
    for k, x, kind in ((0, 1.5, "monstera"), (1, -6.2, "snake"), (1, 3.1, "ti"), (3, -2.8, "snake"), (3, 6.9, "fern"), (4, 1.1, "monstera"), (4, -7.4, "ti"), (5, 5.2, "croton"), (5, -4.4, "snake")):
        with m.at(x, Y1 + 1., FOOT + STOREY * k + .065):
            gardens.potted(m, kind, plain=True)
    for k, x, turn in ((1, -5.1, 30), (3, 5.8, -20), (5, -3.3, 170), (4, 2.3, 10)):
        props.prop(m, "chair_cafe", x, Y1 + 1.1, FOOT + STOREY * k + .065, turn, light=True)


# the crown ----------------------------------------------------------------------------------------------------

def sunrise(m, r0, r1, rays=17, deep=1., disc=None, tints=("#d4543f", GOLD), stuff="gloss", glow="neon_yellow", y=0.):
    """Half a sun about the origin of a wall's frame: a disc on the horizon and blades standing out of it, long and short by turns. Seen from both sides."""
    for k, a in enumerate(np.radians(np.linspace(6, 174, rays))):
        far, d, n = r1 * (1 if k % 2 == 0 else .74), np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        w0, w1 = r0 * .085, r0 * .05
        plate(m, stuff, [tuple(p) for p in (d * r0 - n * w0, d * far - n * w1, d * far + n * w1, d * r0 + n * w0)], deep, y=y - deep / 2, tint=tints[k % 2])
    disc = disc or r0 * .84
    half = [(disc * math.cos(a), disc * math.sin(a)) for a in np.linspace(0, math.pi, 21)]
    plate(m, stuff, half, deep * .55, y=y - deep * .275, tint=tints[1])
    if glow:
        for s in (-1, 1):
            tube(m, glow, [(x * 1.08, y + s * deep * .2, z * 1.08 + .02) for x, z in half], .03, 5, tint=None)


def _crown(m):
    """The roof: the sun on its box, the machines behind it, the mast."""
    deck(m, -X + .2, Y0 + .2, X - .2, Y1 - .2, ROOF, "cement", "#ddd5c6", puddles=3)
    box(m, "stucco", (-5., .3, ROOF), (5., 3.1, ROOF + .95), 0, 1.5, "b", tint=WHITE)
    box(m, "smooth", (-5.1, .2, ROOF + .95), (5.1, 3.2, ROOF + 1.05), .01, 2., tint=WHITE)
    with m.along((5., 1.7), (-5., 1.7)):
        with m.at(5., 0, ROOF + 1.06):
            sunrise(m, 1.75, 4.55, deep=1.1)
    for x in (-3.8, 3.8):
        for y in (.72, 2.68):
            box(m, "lamp", (x - .25, y - .06, ROOF + 1.05), (x + .25, y + .06, ROOF + 1.12), 0, 9., "b")
    mast(m, -8.2, .6, ROOF, 4.2)
    bigdish(m, 8., 1.9, ROOF, .95, 25, 40)
    plant(m, [("packaged", 7.6, -1., 0), ("tank", -6.5, -1.2, 0), ("hatch", 2.2, -1.2, 0), ("vent", -2.2, -1.5, 0), ("vent", -1.5, -1.2, 0), ("dish", -9.3, 3.4, 0, dict(r=.5, on="tar"))], ROOF)


# the podium ---------------------------------------------------------------------------------------------------

def _wings():
    """The tiled walls in plan: round the right corner into the porch, and out of it round the left one."""
    (w, y) = HALL
    right = [(PX, PY0), (PX, PY1 - 2.2), *arc(PX - 2.2, PY1 - 2.2, 2.2, 0, 90, 7)[1:], (w, PY1), (w, y)]
    return right, [(-a, b) for a, b in right[::-1]]


def _podium(m):
    """Turquoise mosaic under a deep white band with the name on it, a garden behind the band."""
    for path in _wings():
        belt(m, "tiles", path, -.6, BAND, 0, .02, AQUA, caps=False, cut=1.6)
        runs(m, path, .9, .9, .4, kind="splash")
    (right, left), w = _wings(), HALL[0]
    rim = [(PX, PY0 + .012), *right[1:-1], *left[1:-1], (-PX, PY0 + .012)]
    belt(m, "smooth", rim, BAND - .0, TOP, .24, .1, WHITE, inner=TOP - DECK, cut=2., caps=False)
    runs(m, rim, TOP - .02, .9, .5, -.25)
    with m.along((-PX, PY0), (PX, PY0)):
        panel(m, "stucco", walls.slab(2 * PX, TOP + .6, -.6), cut=1.5, tint=WHITE)
        box(m, "smooth", (-.2, -.1, TOP), (2 * PX + .2, .3, TOP + .08), 0, 2., tint=WHITE)
        with m.at(2 * PX, .25, 0, turn=180):
            panel(m, "stucco", walls.slab(2 * PX, TOP - DECK, DECK), cut=1.8, tint=WHITE)
        wear.band(m, "streaks", 0, 2 * PX, TOP, 1.5, .5)
        wear.band(m, "splash", 0, 2 * PX, .05, .8, .5)
    with m.along((PX, PY1), (-PX, PY1)):
        name(m, "BANCO DEL SOL", .8, PX, 5.2, "block", "gloss", AQUA, y=-.24, deep=.09, off=.06, space=.14, side=WHITE)
    floor(m, "concrete", [(-PX + .1, Y1), (PX - .1, Y1), *arc(PX - 2.2, PY1 - 2.2, 2.1, 0, 90, 7), *arc(2.2 - PX, PY1 - 2.2, 2.1, 90, 180, 7)], DECK, cut=1.8, tint="#d8d0c0")
    for s in (-1, 1):
        over(m, "concrete", min(s * X, s * PX), Y0, max(s * X, s * PX), Y1, DECK, cut=1.8, tint="#d8d0c0")
    bed = [(9.4, PY1 - .5), (-9.4, PY1 - .5)]
    grow(m, bed, TOP - .15, ("ti", "croton", "snake", "hibiscus"), 1.15, 0)
    for s in (-1, 1):
        spill(m, [(7. + 2. * s, PY1), (5. + 2. * s, PY1)] if s > 0 else [(-5., PY1), (-9., PY1)], TOP, ("vine", "ivy"), .5, 7, .25)
    under(m, "smooth", -w - .02, HALL[1], w + .02, PY1 + .24, BAND + .004, cut=1.6, tint=WHITE)


def _porch(m):
    """Six round columns in front of the glass, mosaic as high as a shoulder, lamps in the ceiling."""
    w, y = HALL
    for x in np.linspace(-6.6, 6.6, 6):
        lathe(m, "smooth", [(.2, 1.3), (.2, BAND)], x, PY1 - .5, 0, seg=16, tint=WHITE)
        lathe(m, "tiles", [(.225, -.1), (.225, 1.3), (.2, 1.31)], x, PY1 - .5, 0, seg=16, tint=GOLD)
    for x in np.linspace(-5.3, 5.3, 5):
        downlight(m, x, PY1 - 1.3, BAND, lit=2 < abs(x) < 3)
    flags(m, -w, y, w, PY1, .06, 1.2, 1.2, "marble", "#e8ddc8", .006, 0, .03)
    with m.along((w, y), (-w, y)):
        xs = [0, 1.6, 3.2, 4.8, 6.6, 9.4, 11.2, 12.8, 14.4, 16.]
        front(m, 2 * w, BAND, xs, (6.6, 9.4), 2.72, "steel", "white", GLASS, .2)
        with m.at(8., 0, .06):
            swing(m, 2.74, 2.64, 2, 0, "steel", "white", "gold", GLASS)
        box(m, "steel", (6.1, -.1, .06), (6.5, .05, 1.8), .01, 1., "b", tint="white")
        intercom(m, 6.3, 1.4, -.1, "steel", "silver")


def _hall(m):
    """A floor like sand, turquoise sofas, and the sun coming up in gold behind the desk."""
    w, y1 = HALL
    y0 = -.4
    lobby(m, -w, w, y0, y1, BAND, WHITE, ("marble", "#e8ddc8"), ("tiles", AQUA))
    with m.along((w, y0), (-w, y0)):
        with m.at(w, 0, 1.75):
            sunrise(m, .62, 1.7, 15, .05, stuff="brass", tints=(GOLD, GOLD), glow="neon_yellow", y=-.04)
    reception(m, 0, 2., 3.4, tint="#e7dcc6", glow="plastic")
    for x, turn in ((-4.8, 90), (4.8, -90), (-6.6, 90)):
        with m.at(x, 4.4, .055, turn):
            settee(m, 1.9, AQUA)
    for x in (-7.2, 7.2):
        with m.at(x, 5.9, .055):
            gardens.potted(m, "yucca", plain=True)
    for x, y, r, paint in ((-5.6, 4.4, 1.5, SUN[0]), (-5.6, 4.4, 1.05, GOLD), (5.2, 4.4, 1.2, GOLD), (5.2, 4.4, .8, SUN[0])):      # round carpets
        floor(m, "canvas", circle(r, 20, x, y), .062 + .006 * (r < 1.1), cut=9., tint=paint)
    for x in (-4.3, 4.3):
        _sputnik(m, x, 3.2, BAND - 1.05)


def _sputnik(m, x, y, z, r=.62, n=15):
    """A lamp from the year the bank opened: a brass ball with arms every way and a globe on each. 600 triangles."""
    rod(m, "brass", (x, y, z), (x, y, BAND), .012, 5, tint="gold")
    lathe(m, "brass", [(0, -.09), (.07, -.06), (.09, 0), (.07, .06), (0, .09)], x, y, z, seg=9, tint="gold")
    for k in range(n):
        up, a = 1 - 2 * (k + .5) / n, k * 2.4
        flat = math.sqrt(1 - up * up)
        tip = (x + r * flat * math.cos(a), y + r * flat * math.sin(a), z + r * up)
        rod(m, "brass", (x, y, z), tip, .007, 4, end="none", tint="gold")
        lathe(m, "lamp", [(0, -.05), (.045, -.02), (.045, .02), (0, .05)], *tip, seg=7, tint="#ffe6b8")


def _soft(points, each=5):
    """A closed line that runs smoothly through points."""
    p = np.array(points, float)
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    t = np.linspace(0, 1, each + 1)[:-1, None, None]
    line = .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return [tuple(q) for q in line.transpose(1, 0, 2).reshape(-1, 2)]


def _canopy(m):
    """A slab shaped like a pebble, three holes in it for the sun to put coins on the pavement, on columns no thicker than an arm."""
    rim = _soft([(4.3, 9.3), (3.3, 10.75), (1.3, 10.7), (-.6, 11.), (-3., 10.85), (-4.2, 9.5), (-3.1, 8.0), (0, 7.75), (3.1, 8.05)])
    holes = [circle(r, 14, x, y) for x, y, r in ((2.5, 9.7, .42), (.9, 9.9, .28), (-2.4, 9.9, .5))]
    with m.at(0, 0, 3.42, tip=-90):
        plate(m, "smooth", rim, .2, holes, tint=WHITE)
    for x, y in ((3.2, 10.1), (-.4, 10.55), (-3.4, 10.2)):
        lathe(m, "gloss", [(.1, 0), (.1, .02), (.045, .03), (.045, 3.16), (.13, 3.18)], x, y, .05, seg=10, tint=SUN[0])
    for x, y in ((0, 9.1), (3.4, 9.1), (-3.5, 9.1)):
        downlight(m, x, y, 3.22, lit=x != 0)


# the pool, the street and the back ----------------------------------------------------------------------------

def _pool(m):
    """The pool on the podium, its loungers, its palms, and nobody in it."""
    rim = _soft([(6.9, -6.3), (5.4, -4.7), (3., -5.1), (.4, -4.5), (-1.2, -6.1), (.2, -7.9), (3.2, -7.7), (5.8, -8.)], 4)
    with m.at(0, 0, DECK):
        edge = furniture.pool(m, rim, 1.15, .9, .16, band="royal", plain=True)
        furniture.surround(m, edge, -PX + .09, PY0 + .24, PX - .09, Y0, stuff="teak")
        furniture.pool_ladder(m, 3., -5.06, 0, 180)
        for x, turn in ((-3.4, 200), (-4.6, 172), (8.2, 150)):
            furniture.lounger(m, x, -5.4, 0, turn, pad="coral", towel="aqua" if x > 0 else None, plain=True)
    furniture.umbrella(m, -4., -7.3, DECK, 1.4, tints=("yellow", "white"), plain=True)
    for x, y, h in ((-9.4, -7.6, 2.4), (9.3, -7.8, 2.), (-7.4, -3.9, 1.7)):
        palm(m, x, y, DECK, "fan", h, .95)
    grow(m, [(-6.6, PY0 + .55), (-1.5, PY0 + .55)], DECK, ("bromeliad", "aloe", "fern"), 1., 0)


def _street(m):
    """A breeze-block screen on the lane, palms in white drums, the night safe."""
    with m.along((PX, PY0), (PX, PY1 - 2.2)):
        modern.bars(m, "paint", [(9.6, .9, 14.6, 3.6)], -.004, 0, "lrtb", tint="#23403f")
        screens.breeze(m, 5., 2.7, 9.6, .9, "sunrise", .5, .1, -.13, GOLD, back=False, plain=True)
        modern.bars(m, "smooth", [(9.5, .8, 9.6, 3.7), (14.6, .8, 14.7, 3.7), (9.6, 3.6, 14.6, 3.7), (9.6, .8, 14.6, .9)], -.16, 0, tint=WHITE)
        louvres(m, 1.4, 1.2, 4.6, 3., -.106, "#8fc4c0")
        service(m, 6.6, "#e8e2d4", number="3", lit=False)
    with m.along((-PX, PY1 - 2.2), (-PX, PY0)):
        islands(m, 3.3, .72)
        wear.stain(m, "drip", 6.2, BAND, 1.4, .42, .6, -.008)
        wear.stain(m, "rustrun", 11.9, 4., .5, 1.6, .5, -.05)
    for s in (-1, 1):
        x, y = s * 9.2, 9.85
        lathe(m, "smooth", [(.5, 0), (.62, .62), (.56, .62), (.52, .5), (0, .5)], x, y, .05, seg=18, tint=WHITE)
        m.quads("soil", [[(x - .3, y - .3, .56), (x + .3, y - .3, .56), (x + .3, y + .3, .56), (x - .3, y + .3, .56)]])
        palm(m, x, y, .5, "traveller", 3.3)
    with m.along((8.8, PY1), (HALL[0], PY1)):
        _night_safe(m, .4)
    with m.along((-HALL[0], PY1), (-8.8, PY1)):
        modern.bars(m, "brass", [(.1, 1.35, .7, 1.75)], -.02, 0, "", tint="gold")
        script(m, "BANCO DEL SOL", .05, .4, 1.64, -.0215, "roman", "#33261a", fit=(.5, .06))
        script(m, "DESDE 1968", .035, .4, 1.5, -.0215, "roman", "#33261a", fit=(.5, .05))
        dome(m, .4, 3.6, 0)


def _night_safe(m, x):
    """A steel flap for the takings of the day, polished by hands."""
    box(m, "chrome", (x - .3, -.05, 1.), (x + .3, 0, 1.75), .008, 1., "f", tint="silver")
    box(m, "chrome", (x - .2, -.09, 1.2), (x + .2, -.05, 1.5), .01, 2., "f", tint="silver")
    rod(m, "chrome", (x - .12, -.11, 1.25), (x + .12, -.11, 1.25), .012, 6)
    script(m, "DEPÓSITO NOCTURNO", .045, x, 1.64, -.0515, "heavy", "#3a3f40", fit=(.5, .06))


def _behind(m):
    """The pump room, its pipes and drums of chlorine, the doors, and how the kitchen breathes."""
    with m.along((-PX, PY0), (PX, PY0)):
        service(m, 2.4, "#3a8f8c", lit=False)
        service(m, 9.2, "#3a8f8c", number="1")
        louvres(m, 15., .8, 17.6, 2.8, -.106, "#a9b3b0")
        for x, z, paint in ((18.1, 3.3, "royal"), (18.4, 3.05, "white")):
            tube(m, "plastic", fittings.bend([(x, -.1, 1.), (x, -.1, z), (39.4 - x, -.1, z), (39.4 - x, -.1, 5.6)], .15, 4), .05, 8, tint=paint)
        box(m, "steel", (17.9, -.75, .05), (18.9, -.12, 1.1), .03, 1., "b", tint="royal")
        wear.stain(m, "rustrun", 18.3, 3.2, .6, 1.8, .6)
        wear.stain(m, "soot", 16.3, 3., 2.4, 1.2, .5)
        fittings.conduit(m, ((5.2, -.0, 5.6), (5.2, -.0, 1.4), (7.4, 0., 1.4)), .03, boxes=(1,))
        props.hang(m, "powerbox_wide", 7.4, 1., 0, light=True)
        signs_more.painted(m, "BANCO DEL SOL", 10.4, 3.85, .72, "block", "#2f8f8a", left=.72, second="SU SOL NUNCA SE PONE")
    for x, y, t in ((8.55, -10.1, 0), (9.2, -10.25, 50), (8.9, -10.7, 20)):
        props.prop(m, "drum_plastic", x, y, .05, t, light=True)
    from .banks_green import bicycle
    bicycle(m, -5., -9.75, .05, 178, "#3f8f8c")
