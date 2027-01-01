"""The working half of the rum house: a hall of bare coral rock with its doors open so that the copper can breathe, a brick chimney with the word painted down it,
casks in racks behind and everything that waits in the yard.
"""
import math

import numpy as np

from parts import arcades, furniture_light, lamps, props, roofs, signs_more, steel_tanks, trades, walls, wear, wheels
from parts.arched import Arched
from parts.doors import Arch
from shop.colour import tint as light
from shop.mesh import Model
from shop.outline import fill
from shop.solids import beam, box, lathe, panel, rod, tube

BASE, ROCK, TRIM, GREEN = .4, "#e6d6b6", "#dccfb4", "#1f4d3a"
X0, X1, Y0, Y1, EAVE, RISE = 7.4, 18.4, -6.2, 8.8, 5.5, 3.3           # the hall, its ridge along y
COPPER, DULL = "#b56c46", "#74442e"


def hall(m):
    """Three walls with arches one can look through, a back wall with a door, trusses and a roof the colour of rust."""
    great, small, side = Arch(4.4, 4.7, stuff="coral", tint=ROCK, deep=.5), Arch(1.3, 2.9, stuff="coral", tint=ROCK, deep=.5), Arch(2.6, 3.6, stuff="coral", tint=ROCK, deep=.5)
    wide, long = X1 - X0, Y1 - Y0
    front = [(wide / 2, BASE, great), (1.6, BASE, small), (wide - 1.6, BASE, small)]
    _wall(m, (X1, Y1), (X0, Y1), walls.gable(wide, EAVE, RISE), front)
    _wall(m, (X1, Y0), (X1, Y1), walls.slab(long, EAVE), [(x, BASE, side) for x in (2.9, 7.5, 12.1)])
    _wall(m, (X0, Y1), (X0, Y0), walls.slab(long, EAVE), [(12.2, BASE, small)])
    _wall(m, (X0, Y0), (X1, Y0), walls.gable(wide, EAVE, RISE), [(2.4, BASE, small), (8.4, BASE, small)])
    m.quads("paving", [[(X0, Y0, BASE + .02), (X1, Y0, BASE + .02), (X1, Y1, BASE + .02), (X0, Y1, BASE + .02)]], tint="#d8b49c")
    with m.at((X0 + X1) / 2, (Y0 + Y1) / 2, turn=90):
        roofs.gable(m, long, wide, EAVE, RISE, roofs.Style("seam", "#9c4a36", trim="#dccfb4", plain=True, under="#6b543c", age=.8), over=.45, rake=.35)
    for y in np.linspace(Y0 + 1.6, Y1 - 1.6, 5):
        _truss(m, y)
    _gable_words(m)
    _leaves(m, great)


def _wall(m, a, b, outline, units):
    """A wall half a metre thick, both faces, with the arches' stones drawn apart."""
    high = np.array(outline)
    with m.along(a, b):
        holes = [u.hole(x, z) for x, z, u in units]
        walls.render(m, high, holes, ROCK, "coral", .6)
        for x, z, u in units:
            with m.at(x, 0, z):
                u.draw(m), _voussoirs(m, u)
        wear.band(m, "splash", 0, math.dist(a, b), BASE, .9, .8, y=-.008, holes=holes), wear.band(m, "streaks", 0, math.dist(a, b), EAVE - 1.1, 1.1, .6, y=-.008, holes=holes)
    with m.along(b, a):
        long = math.dist(a, b)
        with m.at(0, -.5, 0):
            if len(high) == 4:
                box(m, "dark", (.02, .012, EAVE - .1), (long - .02, .488, EAVE - .02), bevel=0, cut=3, tint="#7a5f44")
            walls.render(m, [(long - x, z) for x, z in high][::-1], [(long - h[2], h[1], long - h[0], h[3]) for h in holes], "#efe6d2", "coral", .5)


def _voussoirs(m, u):
    """Cut stones round an arch, every other one longer, and a darker keystone."""
    n, r, rise = 11 if u.w > 2 else 7, u.w / 2, u.h - u.spring
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        out = .42 if k % 2 else .3
        q = [(r * math.cos(a0), rise * math.sin(a0)), ((r + out) * math.cos(a0), (rise + out) * math.sin(a0)), ((r + out) * math.cos(a1), (rise + out) * math.sin(a1)), (r * math.cos(a1), rise * math.sin(a1))]
        _stone(m, [(x * .995, z + u.spring) for x, z in q], .07 if k == n // 2 else .045)
    for s in (-1, 1):
        for k, z in enumerate(np.arange(0, u.spring - .2, .5)):
            x0, x1 = sorted((s * r, s * (r + (.45 if k % 2 else .3))))
            _stone(m, [(x0, z), (x1, z), (x1, min(z + .485, u.spring)), (x0, min(z + .485, u.spring))], .045)


def _stone(m, q, out):
    """A flat stone standing out of the wall: its face and its edges. 12 triangles."""
    tone = m.pick(("#e9ddc2", "#d8c9aa", "#e2d4b6"))
    panel(m, "stone", q, y=-out, tint=tone), panel(m, "stone", q, y=-.002, flip=True, tint=tone)          # seen from inside where it reaches past the arch
    m.quads("stone", [[(*a, 0)[:1] + (0., a[1]), (b[0], 0., b[1]), (b[0], -out, b[1]), (a[0], -out, a[1])] for a, b in zip(q, q[1:] + q[:1])], tint=tone)


def _truss(m, y):
    c, half = (X0 + X1) / 2, (X1 - X0) / 2 - .5
    look = dict(bevel=0, cut=3, tint="#7a5f44")
    beam(m, "dark", (c - half, y, EAVE - .1), (c + half, y, EAVE - .1), .22, .28, **look)
    for s in (-1, 1):
        beam(m, "dark", (c + s * half, y, EAVE - .05), (c, y, EAVE + RISE - .35), .18, .22, **look), beam(m, "dark", (c, y, EAVE), (c + s * half * .52, y, EAVE + RISE * .42), .13, .13, **look)
    beam(m, "dark", (c, y, EAVE), (c, y, EAVE + RISE - .4), .16, .16, up=(0, 1, 0), **look)


def _gable_words(m):
    """High on the gable, painted straight on limewash and half gone again: the snail's own shell, and the year."""
    with m.along((X1, Y1), (X0, Y1)):
        wide = X1 - X0
        a = np.linspace(0, 6.5 * math.pi, 46)
        for t, u in zip(a, a[1:]):                                                     # a spiral that grows: nobody who has seen it forgets the label
            p, q = [(wide / 2 + .09 * math.exp(.108 * v) * math.cos(v), 6.95 + .09 * math.exp(.108 * v) * math.sin(v)) for v in (t, u)]
            beam(m, "gloss", (p[0], -.026, p[1]), (q[0], -.026, q[1]), .05, .05 + .008 * t, up=(0, 0, 1) if abs(q[0] - p[0]) > abs(q[1] - p[1]) else (1, 0, 0), bevel=0, tint="#e0a93e")
        for x in (wide / 2 - 3.6, wide / 2 + 3.6):
            lamps.gooseneck(m, x, -.02, 5.1, .5, .18, tint="bottle", plain=True)
        m.under = "chips"
        for x, word in ((wide / 2 - 2.35, "17"), (wide / 2 + 2.35, "89")):
            signs_more.painted(m, word, x, 6.2, .62, "slab", "#7a3a24", field="#f1e8d4", left=.93, y=-.012)


def _leaves(m, u):
    """The great doors, folded back against the wall outside, bottle green, their feet pale with splashes."""
    with m.along((X1, Y1), (X0, Y1)):
        for s in (-1, 1):
            hinge = (X1 - X0) / 2 + s * (u.w / 2 + .5)
            lo, hi = sorted((hinge, hinge + s * .95))
            box(m, "paint", (lo, -.16, BASE + .08), (hi, -.1, 3.6), bevel=.006, cut=.9, tint=GREEN)
            for z in (.9, 2., 3.1):
                box(m, "paint", (lo + .03, -.2, z), (hi - .03, -.16, z + .16), bevel=.004, tint="#2c6049")


def _pot(m, big=1.):
    """A pot still: brick furnace, belly, onion, and a neck that bends over into its vat of cold water, 2.9 m to the right. 1,300 triangles."""
    box(m, "oldbrick", (-1.25, -1.25, 0), (1.25, 1.25, .95), bevel=.02, cut=1., hide="b", tint="#c09a86"), box(m, "stone", (-1.32, -1.32, .95), (1.32, 1.32, 1.05), bevel=.02, cut=1.4, tint="#b9ad98")
    with m.at(0, 1.26, 0, turn=180):
        panel(m, "iron", [(-.36, .1), (.36, .1), (.36, .5), (.2, .68), (-.2, .68), (-.36, .5)], y=-.01, tint="charcoal")
        m.quads("led", [[(-.2, -.016, .2), (.2, -.016, .2), (.2, -.016, .32), (-.2, -.016, .32)]], tint="#ff8a3a")
        wear.stain(m, "soot", 0, .6, 1.1, .8, .9, y=-.012)
    body = [(.95, 1.05), (1.1, 1.2), (1.18, 1.7), (1.1, 2.2), (.8, 2.5), (.46, 2.62), (.4, 2.8), (.62, 3.0), (.7, 3.25), (.56, 3.55), (.3, 3.75), (.17, 3.99)]
    for a, b, tone in ((0, 3, "#8c4f34"), (2, 6, COPPER), (5, 12, "#c98660")):           # darker where the fire licks it, rubbed bright where hands reach
        lathe(m, "chrome", body[a:b], seg=20, limit=50, tint=tone)
    for r, z in ((1.19, 1.66), (1.0, 2.34), (.44, 2.7)):
        lathe(m, "brass", [(r - .01, z), (r + .03, z + .01), (r + .03, z + .07), (r - .14, z + .08)], seg=20, limit=40, tint=DULL)
    for k in range(18):
        a = k * math.pi / 9
        m.put("brass", *_dome(1.2 * math.cos(a), 1.2 * math.sin(a), 1.7), tint="#e09a5a")
    neck = [(0, 0, 3.9), (.03, 0, 4.25), (.25, 0, 4.5), (.6, 0, 4.55), (1.2, 0, 4.3), (1.9, 0, 3.85), (2.5, 0, 3.4), (2.75, 0, 3.0), (2.8, 0, 2.5)]
    tube(m, "chrome", neck, np.linspace(.2, .09, 9), 9, tint=COPPER)
    with m.at(0, 1.13, 1.75, tip=-90):
        lathe(m, "brass", [(.32, 0), (.32, .07), (.26, .09), (0, .1)], seg=12, limit=40, tint=DULL)
    vat(m, 2.8, 0, 0, .95, 2.6)
    rod(m, "brass", (2.8, .9, .8), (2.8, 1.2, .76), .03, 6, tint=COPPER)


def _dome(x, y, z, r=.028):
    """A rivet: a little pyramid looking away from the pot."""
    way = np.array([x, y, 0]) / math.hypot(x, y)
    side = np.array([-way[1], way[0], 0])
    at = np.array([x, y, z]) - way * .03
    p = [at + side * r, at + (0, 0, r), at - side * r, at - (0, 0, r), at + way * .05]
    return np.array(p), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]


def vat(m, x, y, z, r, high, water=True):
    """A vat of staves, narrower above, with four hoops. 250 triangles."""
    with m.at(x, y, z):
        lathe(m, "dark", [(r, 0), (r * .92, high), (r * .86, high), (r * .86, high - .2)], seg=18, limit=50, upright=True, tint="#a5855c")
        for t in (.08, .34, .62, .9):
            q = r * (1 - .08 * t)
            lathe(m, "iron", [(q - .002, high * t), (q + .018, high * t), (q + .016, high * t + .08), (q - .006, high * t + .08)], seg=18, limit=50, tint="#4a4540")          # into the staves above and below
        lathe(m, "gloss" if water else "dark", [(r * .87, high - .18), (0, high - .18)], seg=18, tint="#4f4a3a" if water else "#7a5f44")


def copper(m):
    """Two great pots facing the arch, a smaller one behind for the second run, vats of molasses wash, and pipes along the wall."""
    one = Model("still", 3)
    _pot(one)
    m.place(one, [(9.5, 4.2, BASE + .02, 0, 1), (14.1, 4.4, BASE + .02, 0, 1.05), (9.3, -1., BASE + .02, 0, .8)], vary=.03)
    for k, (x, y) in enumerate(((13.3, -1.1), (15.6, -1.3), (14.4, -3.4), (17., -3.6))):
        vat(m, x, y, BASE + .02, 1.02, 2.1 + .2 * (k % 2), k != 2)
    steel_tanks.pipe_run(m, ((8.1, 7.6, 3.3), (8.1, -4.6, 3.3), (16.5, -4.9, 3.3), (16.5, -4.9, .9)), .07, "#a86a44", stands=0, valves=(.3,), plain=True)
    for x, y in ((9.8, 1.9), (14.6, 1.9), (13., -4.6)):
        lamps.onion_lantern(m, x, y, EAVE - .24, .9, 1.3, plain=True)
    for x, y, t in ((8.3, 6.8, 20), (8.95, 7.3, 80), (17.4, 1.6, 0)):
        props.prop(m, "barrel", x, y, BASE + .02, t, light=True)
    trades.sacks(m, 12.9, 6.9, BASE + .02, 160)


def chimney(m):
    """Brick, square at the foot and eight-sided above, with iron bands since the earthquake. The word runs down it so that ships can read it."""
    with m.at(15.4, -9.4, BASE):
        box(m, "oldbrick", (-1.15, -1.15, -.1), (1.15, 1.15, 3.1), bevel=.02, cut=1.1, hide="b", tint="#e0b8a0"), box(m, "stone", (-1.25, -1.25, 3.1), (1.25, 1.25, 3.32), bevel=.03, cut=1.4, tint="#b9ad98")
        wide = lambda z: 1.02 - .034 * (z - 3.3)
        rows = np.linspace(3.3, 12.6, 7)
        lathe(m, "oldbrick", [(wide(z), z) for z in rows], seg=8, limit=20, upright=True, tint="#e0b8a0")
        lathe(m, "oldbrick", [(wide(12.6), 12.6), (.86, 12.75), (.86, 13.), (.95, 13.12), (.95, 13.4), (.62, 13.42), (.55, 12.6)], seg=8, limit=20, upright=True, tint="#8a6a5c")
        for z in (4.8, 6.9, 9., 11.1, 12.3):
            lathe(m, "iron", [(wide(z) + .004, z), (wide(z) + .025, z), (wide(z) + .025, z + .09), (wide(z) + .002, z + .09)], seg=8, limit=20, tint="#5a3a2c")
        _chimney_letters(m, wide)
        for z in np.arange(.5, 13., .42):                                              # rungs, for the sweep
            beam(m, "iron", (-.17, -wide(max(z, 3.3)) * .93 - .12 - .2 * (z < 3.4), z), (.17, -wide(max(z, 3.3)) * .93 - .12 - .2 * (z < 3.4), z), .03, .03, bevel=0, tint="charcoal")
    box(m, "oldbrick", (14.7, -8.3, BASE), (16.1, -6.15, 1.9), bevel=.02, cut=1.1, hide="b", tint="#e0b8a0")


def _chimney_letters(m, wide):
    """R, O, N in white on the two faces that look to the town and the sea."""
    for turn in (-22.5, -112.5):
        for k, letter in enumerate("RON"):
            z = 10.35 - 2.1 * k
            with m.at(0, 0, 0, turn=turn), m.at(0, wide(z) * math.cos(math.pi / 8) + .02, z, turn=180, tip=-1.95):
                m.under = "chips"
                signs_more.painted(m, letter, 0, -.45, .86, "heavy", "#f4eddc", left=.95)


def casks(m):
    """Behind the house a shed open to the yard: three racks, and the oldest at the bottom, where nobody can get at them without moving the rest."""
    x0, x1, y0, y1 = -11.5, 6.2, -11.6, -5.2
    look = dict(bevel=0, cut=3, tint="#8a6a4a")
    for x in np.linspace(x0, x1, 5):
        beam(m, "dark", (x, y0, BASE), (x, y0, 2.9), .18, .18, **look), beam(m, "dark", (x, y1, BASE), (x, y1, 4.), .18, .18, **look)
        beam(m, "dark", (x, y0 - .3, 2.95), (x, y1 + .3, 4.13), .12, .18, **look)
    beam(m, "dark", (x0 - .2, y0, 2.92), (x1 + .2, y0, 2.92), .16, .22, **look), beam(m, "dark", (x0 - .2, y1, 4.02), (x1 + .2, y1, 4.02), .16, .22, **look)
    slope = [(x0 - .4, y0 - .45, 3.08), (x1 + .4, y0 - .45, 3.08), (x1 + .4, y1 + .45, 4.3), (x0 - .4, y1 + .45, 4.3)]
    roofs.cover(m, "seam", slope, tint="#a9583c", plain=True, age=.9), m.quads("paint", [np.array(slope[::-1]) - (0, 0, .05)], tint="#8a7c68")
    for a, b in zip(slope, slope[1:] + slope[:1]):
        beam(m, "dark", (*a[:2], a[2] - .05), (*b[:2], b[2] - .05), .05, .16, **look)
    _mends(m, slope)
    for x in (-7.5, 2.4):
        lamps.onion_lantern(m, x, -7.45, 3.5, .5, plain=True)
    _racks(m, x0)


def _mends(m, slope):
    """Sheets that the hall's roof left over, and two of plastic for light."""
    with m.facing(slope[0], (1, 0, 0), np.subtract(slope[3], slope[0])):
        for x, y, w, h, tone in ((1.7, 3.9, .84, 3.3, "#c98a62"), (9.66, .05, 1.26, 2.9, "#9fb0a8"), (14.3, 2.6, .84, 4.6, "#8f4a34")):
            box(m, "seam", (x, y, .028), (x + w, y + h, .045), bevel=0, cut=1.1, hide="b", tint=tone)
        for x in (5.46, 12.18):
            box(m, "milky", (x, 1.4, .03), (x + .84, 5.6, .046), bevel=0, cut=1.4, hide="b", tint="#dfe8d2", fade=.72)


def _racks(m, x0):
    """Casks on two timbers, three high, in three rows."""
    one = _cask()
    for y, full in ((-10.6, 12), (-8.5, 12), (-6.4, 9)):
        for row in range(3):
            m.place(one, [(x0 + 3.1 + .76 * (k + row / 2), y + m.rnd(-.03, .03), BASE + .1 + .6 * row, 0, 1) for k in range(full - row) if row < 2 or k not in (2, 7)], vary=.1)
        for dy in (-.3, .3):
            beam(m, "dark", (x0 + 2.7, y + dy, BASE + .06), (x0 + 12.2, y + dy, BASE + .06), .1, .12, bevel=0, cut=3, tint="#5a4632")


def _cask():
    """A cask lying down, its heads to the front and the back. 200 triangles."""
    cask = Model("cask", 2)
    with cask.at(0, 0, .34, tip=90):
        lathe(cask, "varnish", [(.25, -.45), (.33, -.2), (.345, 0), (.33, .2), (.25, .45)], seg=12, limit=60, upright=True, tint="#c29a68")
        for s in (-1, 1):
            lathe(cask, "dark", [(.25, s * .45), (0, s * .43)][::s], seg=12, tint="#c8a06c")
            for z in (.24, .41):
                lathe(cask, "iron", [(.398 - .32 * q, s * q) for q in (z - .03, z + .03)][::s], seg=12, limit=60, tint="#4a4540")
    return cask


def cane(m, spots):
    """Sugar cane in clumps: jointed stalks and long leaves that fall over. 300 triangles a clump, four drawn."""
    kits = []
    for k in range(3):
        one = Model("cane", k + 1)
        for _ in range(9):
            a, r, high = one.rnd(0, 6.28), one.rnd(.05, .42), one.rnd(1.9, 2.9)
            x, y, lx, ly = r * math.cos(a), r * math.sin(a), .35 * math.cos(a), .35 * math.sin(a)
            rod(one, "bare", (x, y, 0), (x + lx * .7, y + ly * .7, high), .022, 4, end="none", tint=one.pick(("#a9b36a", "#b39a5a", "#8fa04e")))
            for j in range(4):
                t, far = a + one.rnd(-1.6, 1.6), one.rnd(.7, 1.15)
                s, c = math.sin(t), math.cos(t)
                root = np.array([x + lx * .7 * (.7 + .1 * j), y + ly * .7 * (.7 + .1 * j), high * (.72 + .09 * j)])
                mid = [root + (c * far * u, s * far * u, .55 * u - 1.15 * u * u) for u in (0, .45, 1.)]
                half = [np.array([-s, c, 0]) * w for w in (.02, .035, .004)]
                one.both("canvas", [[p - h for p, h in zip(mid, half)], [p + h for p, h in zip(mid, half)]], tint=one.pick(("#7f9a4a", "#93a852", "#6c8a42")), vary=.1)
        kits.append(one)
    for s in spots:
        m.place(m.pick(kits), [s], vary=.08)


def _bed(m, outline):
    """Earth where paving was taken up, held by old kerb stones, with last year's leaves rotting on it. The outline runs counter-clockwise."""
    points, triangles = fill(np.array(outline))
    m.put("grit", np.column_stack([points, np.full(len(points), BASE + .06)]), triangles, np.tile((0., 0, 1), (len(points), 1)), points, tint="#9c7f60")
    for k, ((a, b), (c, d)) in enumerate(zip(outline, outline[1:] + outline[:1])):          # no two that meet are of one height
        beam(m, "stone", (a, b, BASE + .05 + .003 * k), (c, d, BASE + .05 + .003 * k), .14, .13, up=(0, 0, 1), bevel=.015, cut=.8, hide="b", tint=m.pick(("#cfc2a6", "#c4b698")), vary=.05)
    for _ in range(5 * len(outline)):                                                  # a dead leaf somewhere in one of the bed's triangles
        (u, v), t = m.dice.dirichlet((1, 1, 1)) @ points[m.pick(triangles)], m.rnd(0, 6.28)
        c, s = math.cos(t), math.sin(t)
        m.quads("canvas", [[(u - .4 * c, v - .4 * s, BASE + .068), (u + .03 * s, v - .03 * c, BASE + .075), (u + .4 * c, v + .4 * s, BASE + .068), (u - .03 * s, v + .03 * c, BASE + .075)]], tint="#c9b27c", vary=.12)


def press(m):
    """The mill that came before the windmill: three upright rollers of ironwood, a bent pole that an ox pulled round, and what is left when the juice is out."""
    with m.at(-15.2, -7.4, BASE):
        ring = np.array([[(r * math.cos(t), r * math.sin(t), .012) for t in np.linspace(0, 2 * math.pi, 25)] for r in (3.1, 2.5, 1.9)])
        m.grid("wallpaint", ring, uv=ring[..., :2] * .5, tint="#8a7458", fade=np.repeat((.35, .8, .35), 25))
        for s in (-1, 1):
            box(m, "dark", (s * .95 - .13, -.16, 0), (s * .95 + .13, .16, 1.75), bevel=.015, hide="b", tint="#8a6f52")
        for z in (.45, 1.5):
            box(m, "dark", (-1.2, -.2, z), (1.2, .2, z + .2), bevel=.015, cut=1.3, tint="#7a6248")
        for x, tone in ((-.5, "#b59a72"), (0, "#a5855c"), (.5, "#b59a72")):
            lathe(m, "bare", [(.14, .65), (.23, .65), (.23, 1.5), (.14, 1.5)], x, 0, 0, seg=12, upright=True, tint=tone)          # thicker than the beams they turn in
            for z in (.72, 1.36):
                lathe(m, "iron", [(.233, z), (.245, z), (.245, z + .07), (.233, z + .07)], x, 0, 0, seg=12, tint="#5a4a40")
        lathe(m, "bare", [(.11, 1.7), (.1, 2.35), (0, 2.38)], seg=9, limit=50, tint="#9b8c76")
        tube(m, "bare", [(-.5, -.3, 2.25), (.2, .1, 2.3), (1.5, .9, 2.42), (2.6, 1.55, 2.1), (3.1, 1.85, 1.45)], (.1, .11, .09, .07, .055), 7, tint="#a89a84")
        box(m, "stone", (-.5, .25, 0), (.5, .85, .3), bevel=.03, hide="b", tint="#b9ad98"), m.quads("dark", [[(-.4, .32, .303), (.4, .32, .303), (.4, .78, .303), (-.4, .78, .303)]], tint="#4a3c2c")
    for k in range(70):                                                                # pressed cane, thrown where the wind had already put some
        t, far = m.rnd(0, 6.28), m.rnd(0, 1.) ** .6
        x, y, z, a = -17. + 1.1 * far * math.cos(t), -10.9 + 1. * far * math.sin(t), BASE + .05 + .62 * (1 - far) * m.rnd(.6, 1.), m.rnd(0, 6.28)
        long, drop = m.rnd(.2, .42), .12 * far
        beam(m, "bare", (x - long * math.cos(a), y - long * math.sin(a), max(BASE + .02, z - drop)), (x + long * math.cos(a), y + long * math.sin(a), z), .05, .022, bevel=0, tint=m.pick(("#d9c08a", "#c9a96a", "#e2cf9c")))
    lathe(m, "bare", [(1.05, 0), (.7, .3), (.3, .52), (0, .58)], -17., -10.9, BASE + .004, seg=11, limit=60, tint="#c2a670")


def yard(m):
    """What stands between the street and the work: barrels to sit at, a cart of cane, sacks, and cane that seeded itself round the mill."""
    for outline in (((-18.78, -1.3), (-13.6, -1.3), (-13.6, .5), (-15.6, 1.), (-17.3, 2.4), (-17.85, 4.2), (-17.85, 12.1), (-18.78, 12.1)), ((7.6, -12.78), (13., -12.78), (13., -11.45), (7.6, -11.45)), ((17.5, -12.78), (18.78, -12.78), (18.78, -11.45), (17.5, -11.45))):
        _bed(m, outline)
    cane(m, [(x, y, BASE + .05, m.rnd(0, 360), m.rnd(.85, 1.2)) for x, y in ((-18.2, 9.4), (-18.4, 7.2), (-18.3, 4.8), (-18., 2.4), (-16.8, .7), (-14.6, -.2), (-17.9, 11.3))])
    cane(m, [(x, -12.1, BASE + .05, m.rnd(0, 360), m.rnd(.9, 1.2)) for x in (8.3, 9.6, 11.2, 12.4, 18.2)])
    for x, y in ((9.1, 11.3), (11.9, 11.7), (17.2, 11.2)):                            # a cask on its end, three stools: the tasting porch
        props.prop(m, "barrel", x, y, BASE + .012, m.rnd(0, 90), light=True)
        lathe(m, "varnish", [(.0, .0), (.46, .0), (.46, .05), (0, .05)], x, y, BASE + .9, seg=14, limit=50, tint="#a5855c")
        for a in (20, 150, 265):
            furniture_light.stool(m, x + .78 * math.cos(math.radians(a)), y + .78 * math.sin(math.radians(a)), BASE, .68, a, GREEN)
        for dx, dy, tone in ((-.1, .05, "#8a4a1e"), (.12, -.1, "#c98a3a"), (.05, .2, "#5f2f18")):
            lathe(m, "gloss", [(.045, 0), (.045, .17), (.016, .23), (.016, .3), (0, .3)], x + dx, y + dy, BASE + .95, seg=7, limit=50, tint=tone)
    wheels.hand_cart(m, -9.2, 11.6, BASE, 8, tint="#c8603a", wheels="#e0b23c", plain=True)
    for j in range(16):
        y, z = 11.35 + .17 * (j % 4) + .05 * (j // 4 % 2), BASE + .74 + .07 * (j // 4)
        rod(m, "bare", (-10.5 + m.rnd(-.2, .2), y, z), (-7.7 + m.rnd(-.3, .3), y + m.rnd(-.06, .06), z + .05), .032, 5, tint=m.pick(("#a9b36a", "#b39a5a", "#8a5a4e")))
    for k, (x, y) in enumerate(((7.9, 9.6), (7.95, 10.4), (18.1, 9.5))):
        props.prop(m, "barrel", x, y, BASE + .012, 40 * k, light=True)
    props.prop(m, "barrel", 7.95, 10., BASE + .9, 15, light=True)
    _backyard(m), press(m)


def _backyard(m):
    """Where visitors aren't shown round: the molasses tank, crates of empties, drums, a stack of staves and a bicycle that is always there first."""
    with m.at(11., -9.4, BASE, turn=90):
        steel_tanks.lying(m, .95, 3.4, "#b9673f", .6, sign=False)
    steel_tanks.pipe_run(m, ((11., -7.9, 1.55), (11., -6.9, 1.55), (11., -6.9, 3.1), (11., -6.1, 3.1)), .05, "#a86a44", stands=0, plain=True)
    for k in range(7):
        with m.at(7.6 + .62 * (k % 3), -8.1 - .05 * (k % 2), BASE + .31 * (k // 3), turn=m.rnd(-4, 4)):
            box(m, "bare", (-.28, -.2, .005), (.28, .2, .3), bevel=0, hide="b", tint=("#b08a5a", "#a87f50", "#8fa39a")[k % 3])
            for j in range(3):
                lathe(m, "gloss", [(.04, .3), (.016, .36), (.016, .42), (0, .42)], -.17 + .17 * j, .06 * (j % 2), 0, seg=6, limit=50, tint="#4a5a3a")
    for x, y in ((-3.4, -3.9), (-2.7, -4.1), (-3., -3.3)):
        lathe(m, "varnish", [(.26, 0), (.345, .3), (.345, .5), (.26, .88), (.24, .88), (.22, .1), (0, .1)], x, y, BASE + .004, seg=12, limit=60, upright=True, tint="#a5855c")
    for j in range(14):
        with m.at(3.4 + .13 * (j % 7), -4. + .02 * j, BASE + .05 + .05 * (j // 7), turn=90 + m.rnd(-5, 5)):
            box(m, "bare", (-.45, -.05, 0), (.45, .05, .03), bevel=0, tint="#c9a878", vary=.1)
    wheels.bicycle(m, 5.4, .45, BASE, 176, "#8f3a2c", kind="step", plain=True, stand=False, lean=-9)
