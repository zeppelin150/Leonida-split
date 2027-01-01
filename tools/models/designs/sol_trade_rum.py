"""The rum house of the Caracol family: a mill tower of coral rock whose arms have turned nothing since steam came, the house with its gallery beside it, and in
sol_trade_still.py the hall where the copper is, the chimney, the casks and the yard.
"""
import math

import numpy as np

from parts import arcades, furniture_light, jars, lamps, roofs, signs, signs_more, stone, wear, windows
from parts.arched import Arched
from parts.old_walls import peeled
from shop.colour import tint as light
from shop.mesh import Model
from shop.solids import beam, box, lathe, panel, rod, tube

from . import sol_trade_still as still

BASE, GREEN, LIME, BUTTER, CLAY = .4, "#1f4d3a", "#efe6d2", "#e9cf94", "#c08a6a"
WEST, EAST, BACK, WALL, FRONT, TOP = -7.2, 6.4, 1., 10.4, 12.9, 8.   # the house: its sides, its walls, the gallery's posts, where the roof begins
DECK = 4.3
MILL = (-13.4, 5.6, 4.1, 3.0, 9.4)                                   # the tower: where it stands, how wide at foot and head, how high


def distillery(m):
    _ground(m), _house(m), _gallery(m), _pots(m), _mill(m), _arms(m)
    still.hall(m), still.copper(m), still.chimney(m), still.casks(m), still.yard(m)


def _ground(m):
    """One platform of old stone under everything, paler where carts and people went, and three steps down to the street."""
    x, y = np.linspace(-19, 19, 31), np.linspace(-13, 13.3, 23)
    p = np.array([[(a, b, BASE + .004 * ((i * 7 + k * 5) % 3)) for k, a in enumerate(x)] for i, b in enumerate(y)])
    way = np.maximum(np.exp(-((p[..., 1] - 12) / 1.7) ** 2), np.exp(-((p[..., 0] - 7) / 1.4) ** 2 - (p[..., 1] < -4)))
    tone = light("#b3a48c") * (1 - way[..., None]) + light("#e9dfc8") * way[..., None]
    m.grid("paving", p, tint=tone.reshape(-1, 3))
    for k, (a, b) in enumerate((((-19, 13.3), (19, 13.3)), ((19, 13.3), (19, -13)), ((19, -13), (-19, -13)), ((-19, -13), (-19, 13.3)))):
        with m.along(b, a):
            long = math.dist(a, b)
            panel(m, "coral", [(0, -.8), (long, -.8), (long, BASE), (0, BASE)], cut=3, tint="#cdbfa6")
            box(m, "stone", (0, -.05, BASE - .12 + .002 * (k % 2)), (long, .2, BASE + .018 - .002 * (k % 2)), bevel=.02, cut=2, tint="#d8ccb2")
    for k in range(2):
        box(m, "stone", (-2.2 - .3 * k, 13.36 + .01 * k, -.3), (2.2 + .3 * k, 13.66 + .32 * k, BASE - .14 * (k + 1)), bevel=.03, cut=1.5, hide="b", tint="#d8ccb2")


def _windows():
    tall = lambda **how: Arched(1.15, 2.35, "french", head="flat", rise=.16, wall=("stucco", BUTTER), wide=.17, trim=LIME, shutters="board", shade=GREEN, plain=True, room="gap", **how)
    sash = Arched(1.05, 1.7, "sash", head="flat", rise=.16, wall=("stucco", BUTTER), wide=.16, trim=LIME, shutters="board", shade=GREEN, plain=True, room="halfblind")
    return tall, sash


def _wall(m, a, b, units, spots, gone=.16):
    """One side of the house: butter render that has let go of the coral below, where the rain gets at it."""
    with m.along(a, b):
        long = math.dist(a, b)
        peeled(m, [(0, BASE - .05), (long, BASE - .05), (long, TOP), (0, TOP)], [u.hole(x, z) for x, z, u in units], BUTTER, gone=gone, spots=spots, plain=True, step=.24)
        for x, z, u in units:
            with m.at(x, 0, z):
                u.draw(m)
        stone.quoins(m, 0, BASE, TOP, 1, plain=True, tint="#dccfb4")
        box(m, "stone", (0, -.08, DECK - .1), (long, .04, DECK + .08), bevel=.01, cut=2.2, tint="#dccfb4")          # a hair before the corner stones and the thresholds
        wear.band(m, "splash", 0, long, BASE, .7, .7, y=-.026, holes=[u.hole(x, z) for x, z, u in units])


def _house(m):
    """Five openings wide. The ground floor is the bodega, upstairs somebody still does the books by hand."""
    tall, sash = _windows()
    door = Arched(1.5, 2.9, "door", wall=("stucco", BUTTER), wide=.22, trim="#dccfb4", case="band", key=True, style="panel", tint="#7a4a26", knob="brass", plain=True)
    lower = [(6.4, BASE, door)] + [(x, BASE + .02, tall(ajar=0.)) for x in (1.3, 3.9, 9., 11.9)]
    upper = [(x, DECK + .1, tall()) for x in (1.3, 3.9, 6.4, 9., 11.9)]
    _wall(m, (EAST, WALL), (WEST, WALL), lower + upper, ((2.6, 3.9, 1., .5), (10.4, 7.4, 1.4, .6), (5.1, 1.2, .5, .7)))
    _wall(m, (WEST, WALL), (WEST, BACK), [(2.2, 1.4, sash), (6.8, 1.4, sash), (2.2, 5.2, sash), (6.8, 5.2, sash)], ((4.5, 5.6, 1.2, 1.3), (8.2, 1.4, .9, 1.)), .24)
    _wall(m, (WEST, BACK), (EAST, BACK), [(2.3, 1.4, sash), (11.2, 1.4, sash), (2.3, 5.2, sash), (6.8, 5.2, sash), (11.2, 5.2, sash), (6.8, BASE, Arched(1.1, 2.4, "door", head="flat", rise=.16, wall=("stucco", BUTTER), wide=.17, trim=LIME, style="panel", tint=GREEN, plain=True))], ((4.5, 3.6, 1.4, 1.), (9.3, 1.2, 1.3, .8)), .28)
    _wall(m, (EAST, BACK), (EAST, WALL), [(7.2, 6.2, Arched(.8, 1.1, "sash", wall=("stucco", BUTTER), wide=.14, trim=LIME, plain=True))], ((3, 6.8, 1.6, .8),), .3)
    with m.at((EAST + WEST) / 2, (BACK + FRONT) / 2):
        roofs.hip(m, EAST - WEST, FRONT - BACK, TOP, 3.1, roofs.Style("claytile", "#d9b49a", trim="#dccfb4", plain=True, how=dict(real=False)), over=.45)
    with m.at((EAST + WEST) / 2 + 3.4, 5.4, TOP + 1.9):
        box(m, "stucco", (-.45, -.4, -1), (.45, .4, 1.5), bevel=.02, hide="b", tint=LIME), box(m, "stone", (-.56, -.51, 1.5), (.56, .51, 1.64), bevel=.02, tint="#b8aa90")
        for s in (-.22, .22):
            lathe(m, "terracotta", [(.13, 1.64), (.11, 2.0), (.13, 2.04), (.09, 2.04), (.07, 1.9)], s, 0, 0, seg=8, limit=50)


def _gallery(m):
    """Four stone piers below, timber posts above them, and a rail somebody painted as high as she could reach."""
    xs = (WEST + .3, WEST + 4.05, EAST - 4.05, EAST - .3)
    for x in xs:
        with m.at(x, FRONT - .2):
            box(m, "ashlar", (-.3, -.3, BASE), (.3, .3, 3.5), bevel=.02, cut=1.2, hide="bt", tint="#e0d2b6"), box(m, "stone", (-.37, -.37, BASE), (.37, .37, BASE + .3), bevel=.02, hide="b", tint="#cdbfa6"), box(m, "stone", (-.37, -.37, 3.42), (.37, .37, 3.62), bevel=.02, tint="#dccfb4")
        arcades.turned(m, x, FRONT - .2, DECK, TOP - .25, .2, LIME)
        for way in (1, -1):
            if WEST < x + way < EAST:
                arcades.spandrel(m, x, FRONT - .2, TOP - .25, way, .6, GREEN)
    beam(m, "dark", (WEST - .1, FRONT - .2, 3.8), (EAST + .1, FRONT - .2, 3.8), .3, .34, bevel=.01, cut=2.2, tint="#8a6a4a")
    beam(m, "gloss", (WEST - .1, FRONT - .2, TOP - .14), (EAST + .1, FRONT - .2, TOP - .14), .2, .24, bevel=.01, cut=2.2, tint=LIME)
    arcades.joists(m, WEST, WALL, EAST, FRONT + .12, DECK - .05, .8, .1, .2, "#7a5a3c", "dark")
    box(m, "dock", (WEST, WALL, DECK - .05), (EAST, FRONT + .15, DECK), bevel=.01, cut=2., hide="k")
    m.quads("paint", [[(WEST, WALL, TOP - .03), (WEST, FRONT + .2, TOP - .03), (EAST, FRONT + .2, TOP - .03), (EAST, WALL, TOP - .03)]], tint="#a9cdc4")
    for a, b in zip(xs, xs[1:]):
        arcades.ironrail(m, (b - .12, FRONT - .2), (a + .12, FRONT - .2), DECK, .98, GREEN, .15)
    for x, s in ((WEST + .1, 1), (EAST - .1, -1)):
        arcades.ironrail(m, *((x, FRONT - .3), (x, WALL + .1))[::s], DECK, .98, GREEN, .15)
    with m.along((EAST, FRONT - .2), (WEST, FRONT - .2)), m.at(6.8, -.19, 3.38):
        signs.lettered(m, [("RON CARACOL", "slab", "#f2dca8", 0, .1, 4.3, .46), ("se hace despacio · desde 1789", "script", "#e9c46a", 0, -.3, 3.6, .2)], 4.8, .94, tint="#1f3d30", rim="#e0a93e", thick=.05, age=.3, back=True)
    for x in (WEST + 2.2, EAST - 2.2):
        lamps.onion_lantern(m, x, FRONT - 1.1, 3.95, .5, plain=True)


def _pots(m):
    """Two oil jars by the door with something green in them, and the bench where drivers wait."""
    for x in (-1.45, 1.45):
        jars.jar(m, x, WALL + .55, BASE, 0, .3, .8, plant="croton", plain=True)
    furniture_light.bench(m, -5., WALL + .5, BASE, 1.5, 0, GREEN)


def _girth(z):
    """How wide the tower is at a height: it bellies a little, as they built them."""
    return MILL[2] + (MILL[3] - MILL[2]) * (max(z - BASE, 0) / (MILL[4] - BASE)) ** .8


def _mill(m):
    """Coral rock under scraps of limewash, leaning in as it goes up; a door to the street, two holes for light, a cap of grey boards."""
    cx, cy, *_, high = MILL
    r = _girth
    door, hole = (72, 108), (40, 52)                                                   # degrees round the tower, left open
    cuts = sorted({*range(0, 361, 12), *door, *hole, 84, 96})
    rows = ((BASE - .1, 1., 2., 3.3), (3.3, 4.6, 5.6), (5.6, 6.7), (6.7, 8., high))
    within = lambda lo, hi: list(range(cuts.index(lo), cuts.index(hi)))
    gone = (within(*door), [], within(*hole) + within(84, 96), [])
    a = np.radians(cuts)
    for zs, drop in zip(rows, gone):
        around = lambda zs, out: np.array([[(cx + (r(z) + out) * math.cos(t), cy + (r(z) + out) * math.sin(t), z) for t in a] for z in zs])
        cloth = lambda zs: np.array([[(t * 1.43, z * .4) for t in a] for z in zs])
        m.grid("coral", around(zs, 0), uv=cloth(zs), drop=drop, tint="#e2d3b4", vary=.05)
        fine = np.interp(np.arange(0, len(zs) - .75, .5), np.arange(len(zs)), zs)
        m.grid("wallpaint", around(fine, .016), uv=cloth(fine), drop=drop, tint="#eee2c6", fade=_lime(np.degrees(a), fine))
    for z, wide in ((BASE, .22), (3.42, .1), (high - .12, .16)):
        inner = [(r(z + .3) - .05, z + .3)] + [(r(z) - .05, z - .02)] * (z == BASE)          # the lowest is the door's sill too, and has a side to the room
        lathe(m, "stone", [(r(z) - .05, z - .02), (r(z) + wide, z), (r(z) + wide, z + .2), *inner], cx, cy, 0, seg=30, limit=60, tint="#d8ccb2")
    _mill_holes(m), _cap(m)


def _lime(deg, zs):
    """How much limewash is left at each corner: nearly all of it in the lee, little on the side the storms come from, at the foot and under the windows."""
    deg, z = np.meshgrid(deg, zs)
    off = lambda at, wide: np.exp(-(((deg - at + 180) % 360 - 180) / wide) ** 2)
    bare = .5 * off(215, 34) * np.exp(-((z - 6.4) / 1.9) ** 2) + .55 * off(150, 26) * np.exp(-((z - 1.2) / 1.1) ** 2) + .5 * off(46, 13) * np.exp(-((z - 4.5) / .8) ** 2)
    bare += .45 * off(300, 30) * np.exp(-((z - 8.) / 1.) ** 2) + .3 * np.exp(-((z - BASE) / .45) ** 2)
    return np.clip(.98 - bare + .035 * np.sin(deg * .21 + z * 2.3), .2, 1.).ravel()


def _cap(m):
    """Sixteen fields of grey boards with a lath on every seam, and the iron point that lightning is meant for."""
    cx, cy, _, r1, high = MILL
    with m.at(cx, cy):
        slope = [(r1 + .5, high + .02), (r1 * .62, high + 1.3), (.18, high + 2.5)]
        lathe(m, "bare", slope, seg=16, limit=12, tint="#a89c8a"), lathe(m, "bare", [(r1 + .5, high + .02), (0, high + .06)][::-1], seg=16, limit=12, tint="#8a7c68")
        for k in range(16):
            t = k * math.pi / 8
            line = [((q + .015) * math.cos(t), (q + .015) * math.sin(t), z + .02) for q, z in slope]
            for p, q in zip(line, line[1:]):
                beam(m, "bare", p, q, .07, .05, bevel=0, end="none", tint="#8f8474")
        lathe(m, "iron", [(.2, high + 2.44), (.24, high + 2.6), (.05, high + 2.75), (.03, high + 3.3), (0, high + 3.35)], seg=8, limit=50, tint="charcoal")


def _mill_door(m, w, h):
    """Two leaves of plank, one ajar."""
    for s, turn in ((-1, 0), (1, 162)):
        with m.at(s * w / 2, .06, 0, turn=turn):
            box(m, "paint", (.02, -.03, .05), (w / 2 - .01, .03, h - .04), bevel=.004, cut=.9, tint=GREEN)
            for k in (.5, 1.4, 2.3):
                box(m, "paint", (.03, -.055, k), (w / 2 - .03, .055, k + .13), bevel=0, tint="#2c6049")


def _mill_holes(m):
    """The door between two stones, with a millstone against the wall, and the windows: black, for bats live there."""
    cx, cy, *_ = MILL
    for deg, z, w, h in ((90, BASE, 2., 2.9), (46, 5.6, .7, 1.1), (90, 5.6, .6, 1.1)):
        far = _girth(z + h / 2)
        with m.at(cx, cy, z, turn=deg - 90), m.at(0, far, 0, turn=180):
            deep = .5
            for s in (-1, 1):
                box(m, "stone", (min(s * w / 2, s * (w / 2 + .3)), -.16, 0), (max(s * w / 2, s * (w / 2 + .3)), deep, h), bevel=.02, cut=1.2, hide="b", tint="#dccfb4")
            box(m, "stone", (-w / 2 - .42, -.2, h), (w / 2 + .42, deep, h + .32), bevel=.03, cut=1.5, tint="#dccfb4")
            box(m, "stone", (-w / 2 - .3, -.22, -.14), (w / 2 + .3, deep, .022), bevel=.015, hide="b" if z == BASE else "", tint="#dccfb4")
            m.quads("dark", [[(-w / 2, deep * .8, 0), (w / 2, deep * .8, 0), (w / 2, deep * .8, h), (-w / 2, deep * .8, h)]], tint="#1c1815")
            if z == BASE:
                _mill_door(m, w, h)
                with m.at(2.2, -.5, .86, tip=78):
                    lathe(m, "stone", [(.14, -.12), (.84, -.12), (.86, -.08), (.86, .08), (.84, .12), (.14, .12), (.14, -.12)], seg=18, limit=50, tint="#b9ad98")


def _arms(m):
    """Four arms of pitch pine, their sailcloth long gone. One broke in a storm with a woman's name and nobody took it down."""
    cx, cy, _, r1, high = MILL
    with m.at(cx, cy + r1 + .95, high + .25, turn=180), m.at(0, 0, 0, tip=-5):           # a wall's frame, looking to the street, leaning back as shafts do
        with m.at(tip=90):
            lathe(m, "dark", [(.2, -3.2), (.2, .1), (.3, .12), (.3, .5), (.18, .62), (0, .66)], seg=10, limit=50, tint="#6b543c")
        for k, t in enumerate((24, 114, 204, 294)):
            with m.at(0, -.36 - .09 * (k % 2), 0, lean=t):
                _arm(m, k == 1)


def _arm(m, broken, long=4.7):
    """One arm, upright from the hub: a spar, a frame of laths on one side of it, holes where laths were."""
    end = 2.9 if broken else long
    beam(m, "dark", (0, 0, -.5), (0, 0, end), .2, .16, bevel=.01, cut=1.6, tint="#7a6248")
    if broken:
        beam(m, "bare", (.0, -.02, 2.7), (.1, -.05, 3.25), .1, .07, bevel=0, tint="#c9a46a")
        with m.at(.05, -.1, 2.8, lean=146):
            beam(m, "dark", (0, 0, 0), (0, 0, 1.7), .17, .13, bevel=.01, tint="#7a6248")
    for x in (.34, .72, 1.1):
        beam(m, "bare", (x, 0, 1.0), (x, 0, end - .05 * (x > .5)), .05, .05, bevel=0, cut=2, tint="#9b8c76")
    for j, z in enumerate(np.arange(1.05, end, .42)):
        if m.chance(.86):
            beam(m, "bare", (-.22, .0, z), (1.12 if m.chance(.8) else .74, 0, z + m.rnd(-.03, .03)), .045, .06, bevel=0, tint="#a89a84")
