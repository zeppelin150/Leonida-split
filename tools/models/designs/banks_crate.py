"""Tapia Trust, 1971: three floors of deep concrete egg crate standing on tapered legs, the lobby set back under them, cars behind.

Its blind end wears a sunrise in glazed tile that was the pride of the chairman. It has been losing tiles since he left.
"""
import math

import numpy as np

from parts import fittings, gardens, modern, props, rooftop, rooms, signs_more, walls, wear, yard_more
from shop.outline import circle
from shop.solids import box, floor, lathe, panel, plate, sweep, tube

from .banks_back import barrier, covered, service
from .banks_glass import arc, blocks, panels
from .banks_roof import deck, plant
from .banks_shell import apron, flags, lobby, name, prism, reception, script, under, waffle
from .banks_street import ashes, front, swing

X, Y = 10., 9.
BASE, BELLY, SLAB, TOP, ROOF = 3.75, 3.92, 5.2, 15.2, 15.62           # underside of the beam and of the floor, foot and head of the crate, the roof
FLOOR = (TOP - SLAB) / 3
RAW, CREAM, BROWN = "#b3a78f", "#d9cdae", "#4b382a"
WARM = ("#c9742c", "#d19a32", "#8a4b25", "#d19a32", "#c9742c", "#b9a070")
LEGS = [(x, y) for x in (-8.4, -2.8, 2.8, 8.4) for y in (7.4, 0., -7.4)]
TOWER = (5., -7.38, 2.5)                                              # the stairs: middle and radius of their round end


def crate(m):
    """The whole building."""
    apron(m, X, Y, tint="#b9ab94")
    _under(m)
    _hall(m)
    _crate(m)
    _corners(m)
    _stairs(m)
    _roof(m)
    _yard(m)
    with m.along((X, -Y), (X, Y)):
        mural(m, 2 * Y)


def _under(m):
    """What you walk in under: twelve legs, the beam they carry and the coffers between."""
    flags(m, -X + .1, .0, X - .1, Y - .1, .065, 1.2, 1.2, "marble", "#e2d2b2", .008, 0, .05)
    for x, y in LEGS:
        prism(m, "form", x, y, [(.05, .3, .42), (1.2, .36, .42), (2.6, .52, .42), (BASE + .2, .86, .42)], vary=.05)
    sweep(m, "form", [(-.55, .5), (-.55, 0), (0, 0), (.06, .06), (.06, SLAB - BASE), (-.1, SLAB - BASE)], [(X, -Y, BASE), (X, Y, BASE), (-X, Y, BASE), (-X, -Y, BASE)],
          closed=True, ring_closed=False, cut=1.4)
    under(m, "concrete", -X + .5, -Y + .5, X - .5, Y - .5, BELLY + .3, tint=RAW)
    waffle(m, -X + .5, -Y + .5, X - .5, Y - .5, BELLY + .3, 1.36, .3, .17, "concrete", RAW)
    for x, y in ((-6.1, 6.2), (-.7, 6.2), (4.7, 6.2), (-7.5, -3.4), (7.5, -3.4)):
        lathe(m, "lamp", [(0, -.2), (.14, -.15), (.17, -.05), (.12, .03)], x, y, BELLY + .22, seg=10)
    with m.along((X, Y), (-X, Y)):
        with m.at(10, -.06, 0):
            name(m, "TAPIA TRUST", .72, .55, 4.5, "retro", "gloss", "#c9622a", side=BROWN)
            monogram(m, -3.75, 4.5, .48)
        wear.band(m, "streaks", .2, 19.8, SLAB - .02, .9, .55, -.06)
        wear.stain(m, "drip", 15.4, SLAB, .8, 1.5, .8, -.061)


def monogram(m, x, z, r, tint="#c9622a", ink="#efe4c6"):
    """Two Ts in a round field, the trust's mark since 1971."""
    plate(m, "gloss", circle(r, 20 if r < .25 else 40, x, z), .05, y=-.09, back=False, tint=tint)
    modern.bars(m, "gloss", [(x - r * .66, z + r * .2, x + r * .66, z + r * .42), (x - r * .38, z - r * .6, x - r * .14, z + r * .2), (x + r * .14, z - r * .6, x + r * .38, z + r * .2)],
                -.105, -.09, tint=ink)


# the lobby ----------------------------------------------------------------------------------------------------

def _hall(m):
    """A glass front between two walls of orange tile, a desk, a settee and three globes: nothing in it has been changed since it opened."""
    w, y0, y1 = 5.2, -1.6, 3.9
    lobby(m, -w, w, y0, y1, BELLY - .02, "#d6c39a", ("terracotta", "#d8c0aa"), ("varnish", "#a07a52"), lit=0)
    for a, b in (((-w - .06, y1), (-w - .06, y0)), ((w + .06, y0), (w + .06, y1))):
        with m.along(a, b):
            panels_of_tile(m, y1 - y0, BELLY + .3)
        box(m, "steel", (a[0] - .08, y1 - .1, .05), (a[0] + .08, y1 + .1, BELLY + .31), 0, 2., "tb", tint=BROWN)
    with m.along((w, y1), (-w, y1)):
        _hall_front(m, w)
    _hall_things(m, w, y0)


def _hall_front(m, w):
    """Brown steel and clear glass the whole width of the lobby, a pair of orange doors in the middle."""
    front(m, 2 * w, BELLY, [0, 1.45, 2.9, 4.2, 6.2, 7.5, 8.95, 2 * w], (4.2, 6.2), 2.5, tint=BROWN)
    modern.bars(m, "concrete", [(0, BELLY - .01, 2 * w, BELLY + .31)], -.09, .1, "lrt", tint=RAW)
    with m.at(w, 0, .06):
        swing(m, 1.96, 2.43, 2, 0, tint="#c9742c", pull="gold")


def _hall_things(m, w, y0):
    """The desk, the settee, the globes, and the chairman's plant."""
    reception(m, 0, .2, 2.7, tint="#a0562a", z=.06)                       # between two of the legs, which come down through the lobby
    with m.at(-4.5, 1.4, .06, 90):
        rooms.sofa(m, 0, 0, 2.2, "#c08a2c", pillow="#8a4b25")
    with m.along((w, y0), (-w, y0)):
        monogram(m, w, 2.6, .55)
    for x in (-3.2, 0, 3.2):
        lathe(m, "lamp", [(0, -.19), (.13, -.13), (.18, 0), (.13, .13), (0, .19)], x, 1.6, 2.85, seg=11)
        lathe(m, "steel", [(.012, 0), (.012, .9)], x, 1.6, 3.03, seg=5, tint="charcoal")
    with m.at(4.4, 2.9, .06):
        gardens.potted(m, "monstera", plain=True)


def panels_of_tile(m, w, h, tint="#c9742c"):
    """A wall of glazed tile that looks as new as it did then, but for the corner cars have found."""
    panel(m, "tiles", walls.slab(w, h - .05, .05), cut=1., tint=tint)
    wear.patches(m, "spall", w - 1.2, w, .1, 1.1, .7, -.002, big=.8)


# the crate ----------------------------------------------------------------------------------------------------

def _crate(m):
    """Three sides of sunshade, each cell deep enough to stand in, with a coloured panel under its window."""
    how = dict(floors=3, floor=FLOOR, shade="egg", tint=RAW, accent=CREAM, trim=BROWN, room="work", sill=.85, lights=2, deep=1., column=.3, edge=.42, coolers=.13, age=-.7)
    gone = [(i, j) for i in (5, 6) for j in range(3)]
    for a, b, n, skip in (((X, Y), (-X, Y), 8, ()), ((-X, Y), (-X, -Y), 7, ()), ((-X, -Y), (X, -Y), 8, gone)):
        with m.along(a, b, SLAB + .003 * (a[0] == b[0])):             # a hair higher at the side, where its slabs meet those of the front
            modern.facade(m, n, bay=math.dist(a, b) / n, skip=skip, **how)
            _ledges(m, math.dist(a, b))
            _colours(m, math.dist(a, b) / n, [(i, j) for i in range(n) for j in range(3) if (i, j) not in skip], WARM if b[0] < 0 else (CREAM,))
    with m.along((X, Y), (-X, Y), SLAB):
        _tenants(m)
    sweep(m, "form", [(-.4, 0), (.14, 0), (.14, .8), (-.3, .8), (-.3, ROOF - TOP)], [(X, -Y, TOP), (X, Y, TOP), (-X, Y, TOP), (-X, -Y, TOP)], closed=True, ring_closed=False, cut=1.4)
    for a, b in (((X, Y), (-X, Y)), ((-X, Y), (-X, -Y)), ((-X, -Y), (X, -Y)), ((X, -Y), (X, Y))):
        with m.along(a, b):
            wear.band(m, "streaks", .1, math.dist(a, b) - .1, TOP + .78, .8, .7, -.14)


def _ledges(m, long):
    """What the rain has left on the edges of two floors. The facade's own streaks begin under them and hang in the air, so they are turned off (age)."""
    for j in (1, 2):
        wear.band(m, "streaks", .05, long - .05, j * FLOOR + .2, .4, .8, -.061)


def _colours(m, bay, cells, paints):
    """The panels under the windows, back in the depth of the crate."""
    for i, j in cells:
        panels(m, [(i * bay + .2, j * FLOOR + .25, (i + 1) * bay - .2, j * FLOOR + 1.03)], .785, m.pick(paints))


def _tenants(m):
    """What the few who still work here have done to the front: plants on the ledges, a fan of foil against the sun, and the sheet that says the rest is to let."""
    for x, j, kind in ((3.1, 1, "snake"), (3.65, 1, "aloe"), (4.3, 1, "snake"), (16.2, 0, "aloe")):
        with m.at(x, .42, j * FLOOR + .24):
            lathe(m, "terracotta", [(.1, 0), (.14, .24), (.12, .24), (.1, .19), (0, .19)], seg=10)
            with m.at(0, 0, .19):
                gardens.spiky(m, kind, .55, plain=True)
    bay = 2.5
    for x in (17.72, 18.83):
        m.quads("chrome", [[(x, .84, 2 * FLOOR + 1.1), (x + 1.0, .84, 2 * FLOOR + 1.1), (x + 1.0, .84, 3 * FLOOR - .35), (x, .84, 3 * FLOOR - .35)]], tint="silver")
    with m.at(5.1 * bay, -.16, 2 * FLOOR + .62):
        banner(m, 4.5, 1.25)


def banner(m, w, h, paint="#e5b526", ink="#9c2a1e"):
    """A printed sheet tied to the building by its corners, sagging between them: SE ALQUILA, and a number."""
    def out(u, v):
        return (u * w - w / 2, .012 * math.sin(11 * u), v * h - .1 * math.sin(math.pi * u) * (1 - .25 * v))
    us, vs = np.linspace(0, 1, 13), np.linspace(0, 1, 5)
    net = np.array([[out(u, v) for u in us] for v in vs])
    m.grid("canvas", net, tint=paint)
    y = -.016
    for word, high, x, z in (("SE ALQUILA", .44, 0, h * .6), ("OFICINAS  T. 555-0131", .2, 0, h * .2)):
        script(m, word, high, x, z, y, "heavy", ink, fit=(w * .88, high * 1.1))
    for s in (-1, 1):
        for v in (0, 1):
            a = out((s + 1) / 2, v)
            tube(m, "rope", [a, (a[0] + s * .28, .1, a[2] + (.16 if v else -.12))], .008, 4, tint="white")


def _corners(m):
    """Solid piers where two sides of crate meet, or one would see round the end of the windows."""
    for y in (Y, -Y):
        a, b = sorted((y + math.copysign(.045, y), y - math.copysign(1.02, y)))
        for z0, z1 in ((SLAB, SLAB + FLOOR), (SLAB + FLOOR, TOP - FLOOR), (TOP - FLOOR, TOP)):
            box(m, "form", (-X - .045, a, z0), (-X + 1.02, b, z1), 0, 1.7, "tb")


def _stairs(m):
    """The stair tower at the back: board-marked concrete round one end, with a seam of amber glass blocks up its middle."""
    x, y, r = TOWER
    path = [(x - r, -6.2)] + arc(x, y, r, 180, 360, 9) + [(x + r, -6.2)]
    levels = np.linspace(-.6, 17.9, 12)
    for k, (a, b) in enumerate(zip(path, path[1:])):
        with m.along(a, b):
            w = math.dist(a, b)
            top = [(0, lo, w, hi) for lo, hi in zip(levels, levels[1:])]
            if k == 5:
                blocks(m, [(0, 0), (w, 0)], 2.7, 17.1, .28, (1., .72, .38), face=.1)
                modern.bars(m, "concrete", [(0, 2.6, w, 2.7), (0, 17.1, w, 17.9), (0, -.6, w, 2.6)], 0, .2, "lr", tint=RAW)
                modern.bars(m, "concrete", [(-.05, 2.7, .03, 17.1), (w - .03, 2.7, w + .05, 17.1)], -.02, .2, "tb", tint=RAW)
                continue
            m.quads("form", [[(p, 0, q), (s, 0, q), (s, 0, t), (p, 0, t)] for p, q, s, t in top])
            wear.band(m, "streaks", 0, w, 17.8, 1.6, .5)
    sweep(m, "form", [(-.02, -.1), (.12, -.1), (.12, .14), (-.25, .14)], [(*p, 17.9) for p in path], closed=True, ring_closed=False, cut=2.)
    floor(m, "cement", path, 18.03, cut=2.)
    with m.along((x + r, -6.2), (x - r, -6.2)):
        m.quads("form", [[(0, 0, lo), (2 * r, 0, lo), (2 * r, 0, hi), (0, 0, hi)] for lo, hi in ((0, 1.4), (1.4, 2.8), (2.8, BELLY + .3), (ROOF - .1, 18.0))])
        with m.at(0, 0, ROOF):
            service(m, 1.3, "#8a4b25")


# the picture in tile -------------------------------------------------------------------------------------------

SKY = ("#c8642a", "#d17f2d", "#d9983a", "#dfb055", "#e4c67c", "#e7d5a2", "#e9dfbd", "#dfe0cc", "#cbd8cf", "#b7cdcd")
SEA = (("#234d63", 1., .84), ("#2f7f86", .84, .67), ("#e8dcb8", .67, .59), ("#5fa9a3", .59, .34), ("#234d63", .34, 0.))


def mural(m, w, size=.6, cols=28, rows=15):
    """A sunrise over the sea in square tiles and quarter rounds, 1971 through and through."""
    x0, z0 = (w - size * cols) / 2, SLAB + .5
    panel(m, "form", walls.slab(w, TOP - SLAB, SLAB), cut=1.4)
    modern.bars(m, "concrete", [(x0 - .12, z0 - .12, x0 + size * cols + .12, z0), (x0 - .12, z0 + size * rows, x0 + size * cols + .12, z0 + size * rows + .12)], -.09, 0, tint=RAW)
    modern.bars(m, "concrete", [(x0 - .12, z0, x0, z0 + size * rows), (x0 + size * cols, z0, x0 + size * cols + .12, z0 + size * rows)], -.09, 0, "tb", tint=RAW)
    with m.at(x0, 0, z0):
        _sky(m, size, cols, rows)
        _sun(m, size * 19, size * 8.4)
        _sea(m, size, cols)
        _gulls(m, size)
        _losses(m, size, cols, rows)
    wear.band(m, "streaks", .1, w - .1, TOP, TOP - z0 - size * rows - .12, .7, -.001)
    for kind, x, wide, fall, much in (("drip", 4.6, 1.2, 5.4, .75), ("drip", 13.9, .7, 3.4, .6), ("rustrun", 16.6, .5, 1.7, .8)):
        wear.stain(m, kind, x, z0 + size * rows, wide, fall, much, -.05)   # the leaks come out again from under the frame


def _pie(m, x, z, r1, r0, a, b, steps, tint, y):
    """Part of a ring of tile, from angle a to b in degrees."""
    t = np.radians(np.linspace(a, b, steps + 1))
    net = np.stack([np.stack([x + np.cos(t) * r, np.full(steps + 1, y), z + np.sin(t) * r], -1) for r in (r1, max(r0, .001))])
    m.grid("tiles", net, np.repeat([[0., -1, 0]], 2 * (steps + 1), 0), tint=tint, vary=.05)


def _sky(m, size, cols, rows):
    """Squares of tile that pale as they rise, about half of them with a quarter round in the colour of the row above."""
    for j in range(4, rows):
        for i in range(cols):
            x, z = i * size, j * size
            m.quads("tiles", [[(x, -.036, z), (x + size, -.036, z), (x + size, -.036, z + size), (x, -.036, z + size)]], tint=SKY[min(j - 4, 9)], vary=.05)
            if (i * 5 + j * 3) % 7 < 3:
                k = (i + 2 * j) % 4
                _pie(m, x + size * (k in (1, 2)), z + size * (k > 1), size, 0, 90 * k, 90 * k + 90, 4, SKY[min(j - 3, 9)], -.04)


def _sun(m, x, z):
    for k, (r, paint) in enumerate(((2.55, "#efe3bf"), (2.05, "#e2ab33"), (1.55, "#cf6a28"), (1.05, "#a93f2a"), (.5, "#efe3bf"))):
        inner = (2.05, 1.55, 1.05, .5, 0)[k]
        _pie(m, x, z, r, inner, 0, 360, 28 if k < 3 else 18, paint, -.048)
    for k in range(20):
        _pie(m, x, z, 3.5 if k % 2 else 3.05, 2.67, k * 18 + 2, k * 18 + 16, 2, "#e2ab33" if k % 2 else "#cf6a28", -.045)


def _sea(m, size, cols):
    """Rows of round waves, each hiding the feet of the row behind it."""
    r, wide = size * 2, size * cols
    for row in range(4):
        for k in range(cols // 4 + row % 2):
            x = r * 2 * k + (0 if row % 2 else r)
            a, b = (0, 90) if x < .01 else (90, 180) if x > wide - .01 else (0, 180)
            for paint, out, inn in SEA:
                _pie(m, x, size * (3 - row), r * out, r * inn, a, b, 12 if b - a > 90 else 6, paint, -.052 - .004 * row)


def _gulls(m, size):
    for x, z, s in ((4.2, 6.9, .9), (5.6, 7.6, .65), (3.2, 7.9, .5), (7.4, 6.4, .55)):
        for side in (-1, 1):
            _pie(m, x + side * s * .5, z - s * .2, s * .56, s * .4, 20 if side < 0 else 40, 140 if side < 0 else 160, 5, "#f1ecdc", -.045)


def _losses(m, size, cols, rows, tile=1.4 / 12):
    """Where tiles have come off: bare mortar on the grid of the picture, in a few runs, and one square mended with somebody's kitchen."""
    spots = []
    for x, z, n in ((3.9, 7.6, 16), (15.1, 1.9, 12), (9.3, 8.5, 7), (.5, 3.2, 9), (12.6, 4.1, 8)):
        i, j = round(x / tile), round(z / tile)
        for _ in range(n):
            spots.append((i * tile, j * tile))
            i, j = i + m.pick((-1, 0, 1)), j - m.pick((0, 1, 1))
    q = [[(a, -.072, b), (a + tile, -.072, b), (a + tile, -.072, b + tile), (a, -.072, b + tile)] for a, b in {(round(a, 3), round(max(b, 0), 3)) for a, b in spots}]
    m.quads("cement", sorted(q), tint="#8f8674")
    x, z = 6 * size, 2 * size
    m.quads("azulejo", [[(x, -.069, z), (x + size, -.069, z), (x + size, -.069, z + size), (x, -.069, z + size)]])


# roof and yard ------------------------------------------------------------------------------------------------

def _roof(m):
    """Half of it was felted again when the top floor leaked; the other half still has its first screed, with the tar of every repair since."""
    deck(m, -X + .28, -Y + .28, .4, Y - .28, ROOF, "tar", puddles=2)
    deck(m, .4, -Y + .28, X - .28, Y - .28, ROOF, "cement", "#cfc4ac", puddles=1)
    box(m, "tar", (.3, -Y + .28, ROOF - .02), (.62, Y - .28, ROOF + .035), .01, 1.5, "b")
    m.quads("tar", [[(a, b, ROOF + .012), (c, b, ROOF + .012), (c, d, ROOF + .012), (a, d, ROOF + .012)] for a, b, c, d in ((3.2, -1.1, 3.5, 7.8), (3.5, 2.0, 6.4, 2.25), (6.2, -5.1, 6.9, -3.9), (8.9, 1.6, 9.5, 5.2))])
    for x in (-5.6, -2.9):
        with m.at(x, -2.6, ROOF, 90):
            rooftop.packaged(m)
    plant(m, [("tank", 7.4, -3.2, 0, dict(kind="steel", r=.95, h=1.5, stand=1.)), ("aerial", -7.9, 5.9, 20, dict(h=3.4, on="tar")), ("hatch", 1.8, 4.8, 0), ("vent", 4.2, 3.1, 0),
              ("vent", 4.8, 2.7, 0), ("stack", -7.9, -5.8, 0, dict(kind="cowl", h=1.0)), ("patch", -2.4, 5.0, 12, dict(kind="tar", w=2.2, h=1.4, on="tar")), ("dish", 8.3, 6.6, 0, dict(r=.5, on="tar")),
              ("heater", .6, 1.0, 0, dict(on="tar"))], ROOF)
    with m.at(3.1, 6.4, ROOF):
        props.prop(m, "chair_plastic", 0, 0, 0, 160, tint="chalk", light=True)
        props.prop(m, "bucket", .7, .1, 0, 40, light=True)


def _yard(m):
    """Behind: numbered bays, a car under its cover that nobody has come back for, and the man who lifts the barrier."""
    with m.at(0, 0, .055):
        yard_more.bays(m, 3, 2.5, 4.4, -6.3, -4.5, turn=180, worn=.7)
        yard_more.bays(m, 1, 2.5, 4.4, 8.7, -4.5, turn=180, worn=.7)
        yard_more.oil(m, -3.9, -6.2, size=1.1)
        yard_more.oil(m, -8.4, -7., size=.8)
    covered(m, -6.3, -6.7, .05, 2)
    with m.at(-6.3, -6.7, .06):
        gardens.litter(m, -1.5, -2.4, 1.5, 2.3, .6, plain=True)
    w, y = 5.26, -3.5
    for a, b in (((-w, y), (w, y)), ((-w, -1.6), (-w, y)), ((w, y), (w, -1.6))):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "block", walls.slab(long, BELLY + .3, .0), cut=1.3, tint="#c9b88f")
            wear.band(m, "splash", 0, long, .05, .9, .6)
    with m.along((-w, y), (w, y)):
        service(m, 2.8, "#8a4b25")
        fittings.meter(m, 4.6, 0, 1.5, 3.3)
        props.hang(m, "powerbox_wide", 5.9, 1.0, light=True)
        script(m, "P2", .5, 1.0, 1.7, -.005, "stencil", "#8a4b25")
    barrier(m, 1.9, -8.6, turn=180, long=4.6)
    _guard(m)


def bowl(m, r, h, tint=RAW):
    """A round concrete dish for plants, as every forecourt had one."""
    lathe(m, "concrete", [(r * .5, 0), (r * .55, .04), (r * .97, h * .8), (r, h), (r * .88, h), (r * .84, h * .85)], seg=18, tint=tint)
    lathe(m, "soil", [(r * .86, h * .86), (0, h * .9)], seg=12)


def _guard(m):
    """A chair, a fan, a radio on a crate, and a machine that has been out of Soursip since Easter."""
    with m.at(-6.9, 4.6, .065):
        props.prop(m, "chair_plastic", 0, 0, 0, 25, tint="seafoam", light=True)
        props.prop(m, "crate_plastic", .75, .05, 0, 12, light=True)
        props.prop(m, "radio", .75, .05, .25, 15, light=True)
    with m.at(-5.69, 1.3, .065, 90):                                         # its back to the side of the lobby, where the socket is
        box(m, "plastic", (-.45, -.4, 0), (.45, .36, 1.75), .02, 1., tint="#3f7d4a")
        with m.at(0, .36, 0, 180):
            signs_more.notice(m, "vending", 0, .9, .84, "stuck", y=-.002)
    ashes(m, 7.3, 6.2, .065)
    with m.at(8.4, 4.9, .065):
        bowl(m, .62, .5)
        with m.at(0, 0, .44):
            gardens.spiky(m, "agave", 1.1)
