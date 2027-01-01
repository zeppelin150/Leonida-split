"""The relief group's soup kitchen on Isla Rosa: a canvas roof with a green cross on it, and everything between a sack of rice and a full bowl.

From the street inwards: two rails that hold the queue, the serving table with three pots and a ladle each, room for three who serve, the gas rings where the next pots
cook, and at the back the sacks, the water and the washing up. The taps stand outside the rail, so that whoever only needs water need not queue for soup.
"""
import math

import numpy as np

from parts import cloth, props
from parts.fittings import hang, tube_light
from parts.household import pallet
from parts.yard_more import tyres
from parts.wear import CELLS, stain
from shop.colour import shade
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_roofs as tops
from .rosa_street_stalls import trestle
from .rows_goods import crate, knobs

GREEN, SHEET = "#2f8f5a", "#ece8da"
X, BACK, FRONT, EAVE, TOP = 4.0, -4.5, 1.25, 2.74, .6
MID = (BACK + FRONT) / 2


@model("sol_food_point_{:02d}", range(1, 2), dirt=.9)
def food_point(m, n):
    """The roof first, then everything under it from the back to the street."""
    _roof(m), _frame(m), _crosses(m)
    _serving(m), _rings(m), _stores(m), _water(m), _washing_up(m), _queue(m), _light(m)


# the roof -------------------------------------------------------------------------------------------------------------

def height(x, y):
    """How high the canvas is: four slopes to a short ridge, hollow between its poles."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    far = np.minimum((X - np.abs(x)) * .95, (FRONT - BACK) / 2 - np.abs(y - MID))
    t = np.clip(far / ((FRONT - BACK) / 2 - .12), 0, 1)
    slack = .05 * np.sin(np.pi * t) * (1 + .6 * np.cos(x * np.pi / 1.3) * np.cos((y - MID) * 2.2))
    edge = .05 * (1 - t) ** 4 * (1 - np.cos((x - 1.3) * 2 * np.pi / 2.6)) * (np.abs(x) < X - .01)
    return EAVE + TOP * t - slack - edge


def _roof(m):
    """Canvas, drawn from above and from below, with the strip that hangs from its edge."""
    x, y = np.meshgrid(np.linspace(-X, X, 27), np.linspace(BACK, FRONT, 19))
    p = np.stack([x, y, height(x, y)], -1)
    wide = np.floor((x + 4 * 1.31) / 1.31 + .01).astype(int)            # each width of canvas has had its own weather, and they all go grey towards the eaves
    low = np.minimum(X - np.abs(x), np.minimum(y - BACK, FRONT - y))
    tone = np.array([.9, .97, .84, .95, .8, .97, .88, .93])[wide.clip(0, 7)] * (.86 + .14 * np.clip(low / 1.1, 0, 1)) * m.dice.uniform(.95, 1.02, x.shape)
    for a, b, far, deep in ((-2.6, -.25, .5, .3), (2.9, -.9, .45, .32), (-2.9, -3.5, .55, .28), (.5, .2, .4, .22), (.9, -4.0, .5, .25)):          # where the rain stands
        away = np.hypot(x - a, (y - b) * .8) / far
        tone = tone * (1 - deep * np.exp(-away ** 2))
    bits.awned(m, "canvas", p, (light(SHEET) * tone[..., None]).reshape(-1, 3), shade(SHEET, .76))
    _weather(m)
    for a in (-2.62, -1.31, 0, 1.31, 2.62):                            # where the widths of canvas are sewn together
        y_ = np.linspace(BACK + .03, FRONT - .03, 25)
        m.grid("canvas", np.stack([np.stack([a + s + 0 * y_, y_, height(a + s, y_) + .007], -1) for s in (.022, -.022)]), tint=shade(SHEET, .78))
    for x0, y0, w, h in ((-3.1, .1, .5, .34), (2.0, -3.9, .42, .5)):    # mended
        u, v = np.meshgrid(np.linspace(x0, x0 + w, 5), np.linspace(y0, y0 + h, 5))
        m.grid("canvas", np.stack([u, v, height(u, v) + .009], -1), tint=("#c9c0a4", "#a9b8a0")[x0 > 0])
    ring = [(x_, FRONT) for x_ in np.linspace(X, -X, 27)] + [(-X, y_) for y_ in np.linspace(FRONT, BACK, 20)[1:]] + [(x_, BACK) for x_ in np.linspace(-X, X, 27)[1:]] + [(X, y_) for y_ in np.linspace(BACK, FRONT, 20)[1:]]
    ring = np.array(ring)
    z = height(ring[:, 0], ring[:, 1])
    way = np.stack([np.sign(ring[:, 0]) * (np.abs(ring[:, 0]) > X - .01), np.where(ring[:, 1] > FRONT - .01, 1., np.where(ring[:, 1] < BACK + .01, -1., 0.))], -1)
    drop = lambda low, out: np.column_stack([ring + way * (out + .012 * np.sin(np.arange(len(ring)) * 2.1))[:, None], z - low])
    rows = np.stack([drop(.24 + .03 * (np.arange(len(ring)) % 2), .03), drop(.16, .02), drop(0, .0)])
    bits.awned(m, "canvas", rows[1:], SHEET), bits.awned(m, "canvas", rows[:2], GREEN)


def _weather(m):
    """What lies on the canvas: soot over the fires, mould on the side that never dries, what ran off the ridge."""
    for kind, x0, y0, w, h, much, tint in (("soot", -.2, -2.6, 2.6, 2.2, .8, None), ("moss", 2.7, -3.7, 2.1, 1.1, .8, None), ("drip", 1.9, .55, 1.3, 1.1, .6, None)):
        s, t = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 7))
        u0, v0, u1, v1 = CELLS[kind]
        x, y = x0 + (s - .5) * w, y0 + (t - .5) * h
        m.grid("atlas_grime", np.stack([x, y, height(x, y) + .01], -1), None, np.stack([u0 + (u1 - u0) * s, v0 + (v1 - v0) * t], -1), tint=tint, fade=much)


def _crosses(m):
    """A green cross on white, twice on the roof so that a helicopter reads it, and once over the table."""
    for s in (-1, 1):
        for w, h, paint, up in ((2.5, 1.9, "white", .012), (1.5, .48, GREEN, .024), (.48, 1.5, GREEN, .024)):
            u, v = np.meshgrid(np.linspace(-w / 2, w / 2, max(3, round(w / .3)) + 1), np.linspace(-h / 2, h / 2, max(3, round(h / .3)) + 1))
            y = MID + s * 1.42 + v
            m.grid("smooth", np.stack([u, y, height(u, y) + up + .016 * (paint != "white")], -1), tint=shade(paint, .86))
    _hanging_cross(m)


def _hanging_cross(m):
    """The one over the table, on two sheets sewn together between two rods."""
    with m.along((1.0, FRONT + .05), (-1.0, FRONT + .05)), m.at(1.0, -.02, 2.16):
        lies = lambda x, z: -.012 - .012 * math.sin(x * 5 + z * 3)
        for turn in (0, 180):
            with m.at(turn=turn):
                m.grid("canvas", [[(x, lies(x, z), z) for x in np.linspace(-.48, .48, 7)] for z in (-.38, -.1, .18, .46)], tint="white")
                m.grid("canvas", [[(.48, lies(.48, z), z), (.48, -lies(-.48, z), z)] for z in (-.38, -.1, .18, .46)], tint="white")          # sewn up at the side
                for a, b, off in ((.34, .11, .003), (.11, .34, .004)):
                    m.grid("paint", [[(x, lies(x, z) - off, z) for x in np.linspace(-a, a, 5)] for z in np.linspace(.02 - b, .02 + b, 4)], tint=GREEN)
        rod(m, "zinc", (-.52, 0, .46), (.52, 0, .46), .012, 6), rod(m, "zinc", (-.5, 0, -.38), (.5, 0, -.38), .01, 6)


def _frame(m):
    """Steel tubes in sockets, two tall ones under the ridge, a ring of tube under the eaves, guys to pegs."""
    spots = [(x, y) for y in (FRONT - .17, BACK + .12) for x in (-3.88, -1.3, 1.3, 3.88)] + [(-3.88, MID), (3.88, MID)]
    for x, y in spots:
        rod(m, "zinc", (x, y, -.1), (x, y, float(height(x, y)) - .01), .03, 7), box(m, "steel", (x - .1, y - .1, 0), (x + .1, y + .1, .012), bevel=0, tint="charcoal")
    for x in (-1.3, 1.3):
        rod(m, "zinc", (x, MID, -.1), (x, MID, float(height(x, MID)) - .01), .036, 8)
        bits.sack(m, x, MID - .02, 0, .34, .24, "#d8d2be")
    rod(m, "zinc", (-1.5, MID, float(height(1.3, MID)) - .05), (1.5, MID, float(height(1.3, MID)) - .05), .028, 7)
    for a, b in (((-3.88, FRONT - .17), (3.88, FRONT - .17)), ((-3.88, BACK + .12), (3.88, BACK + .12)), ((-3.88, BACK + .12), (-3.88, FRONT - .17)), ((3.88, BACK + .12), (3.88, FRONT - .17))):
        rod(m, "zinc", (*a, 2.6), (*b, 2.6), .022, 6)
    for x in (-3.88, 3.88):
        for y, out in ((FRONT - .17, .5), (BACK + .12, -.15)):
            bits.guy(m, (x, y, 2.66), (x * 1.05, y + out, 0), .03)


# the work --------------------------------------------------------------------------------------------------------------

def _serving(m):
    """What stands on the tables: a pot for each ladle, bowls, bread."""
    _tables(m)
    for x, r, food, name in ((-2.0, .29, "#f0ead6", "ARROZ"), (.0, .31, "#7a3a24", "HABICHUELA"), (2.0, .28, "#d08a35", "SANCOCHO")):
        bits.pot(m, x, .46, .84, r, r * 1.05, "silver", .25, full=food, seg=16), bits.ladle(m, x + .04, .44, .84 + r * .85, 200, .44, 28)
        _heap(m, x, .46, .84 + r * .86, r * .8, food)
        with m.along((x - .18, .8), (x - .82, .8)):
            bits.placard(m, .32, .95, .5, .17, ((name, .085, GREEN, "slab"),), "white", m.rnd(-2, 2))
    for x, n, paint in ((-3.25, 9, "#3f7fb5"), (-3.05, 7, "#e0b040"), (-1.2, 10, "#c8443a"), (-.98, 6, "#3f7fb5"), (.82, 9, "#e0b040"), (1.05, 8, "#3f9f78"), (2.95, 10, "#c8443a")):
        for k in range(n):
            lathe(m, "plastic", [(.045, 0), (.085, .045), (.072, .042), (.04, .006), (0, .006)] if k == n - 1 else [(.045, 0), (.085, .045), (.044, .0165)], x + m.rnd(-.004, .004), .36 + m.rnd(-.004, .004), .84 + .017 * k, 10, limit=60, tint=paint)
    for x in (-1.25, 3.18):                                              # bread, in crates lined with cloth
        with m.at(x, .62, .84):
            box(m, "ply", (-.24, -.16, 0), (.24, .16, .02), bevel=0), cloth.cushion(m, 0, 0, .01, .5, .36, .05, "gingham", None, plain=True)
            for k in range(9):
                lathe(m, "smooth", [(.05, 0), (.058, .025), (.035, .05), (0, .056)], -.15 + .15 * (k % 3), -.09 + .09 * (k // 3), .055 + .0 * k, 7, limit=90, tint="#b87a3c", vary=.12)
    props.prop(m, "jug", .62, .5, .84, 30, tint="#a8d0d8", light=True)


def _tables(m):
    """Three folding tables in a row, a skirt of canvas along them with the one rule there is."""
    for k, x in enumerate((-2.34, 0, 2.34)):
        box(m, "plastic", (x - 1.15, .18, .8), (x + 1.15, .88, .84), bevel=.008, tint="#dcd9cc")
        for s in (-1, 1):
            for y in (.26, .8):
                rod(m, "steel", (x + s * .98, y, 0), (x + s * .9, y, .8), .014, 6, tint="charcoal")
            rod(m, "steel", (x + s * .97, .26, .12), (x + s * .97, .8, .12), .012, 5, tint="charcoal")
        with m.along((x + 1.15, .885), (x - 1.15, .885)):
            net = np.array([[(u, skirt(u, z, k), z) for u in np.linspace(-.02, 2.32, 25)] for z in (.825, .62, .42)])
            bits.awned(m, "canvas", net[::-1], ("white", "#dfe6da", "white")[k], "#b9b5a8")
            lie = lambda q, k=k: (np.stack([q[:, 0], skirt(q[:, 0], q[:, 1], k) - .006, q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0))
            for text, high, z, font in RULE[k]:
                flat(m, "paint", [(GREEN, moved(lay(text, font, fit=(1.9, high), fine=.05), 1.15, z))], over=lie)


RULE = {2: (("UN PLATO", .22, .62, "slab"),), 1: (("POR CABEZA", .2, .62, "slab"),), 0: (("la tuya no", .15, .71, "marker"), ("cuenta doble", .15, .53, "marker"))}


def skirt(u, z, k):
    """How far the canvas before table k stands out at u along it and z up: tight at the table's edge, in soft folds below."""
    return -.006 - .013 * np.clip((.825 - np.asarray(z, float)) / .205, 0, 1) * (1 + np.sin(np.asarray(u, float) * 8 + k))


def _heap(m, x, y, z, r, tint):
    """What is in a pot stands a little above its rim, and is not smooth."""
    a = np.linspace(0, 2 * math.pi, 13)
    rows = [np.stack([x + r * t * np.cos(a), y + r * t * np.sin(a), z + .05 * (1 - t * t) + np.append(m.dice.normal(0, .008, 12), 0) * (t < 1)], -1) for t in (1., .66, .33, .01)]
    for row in rows:
        row[-1] = row[0]
    m.grid("foam", np.stack(rows), tint=tint, vary=.05)


def _rings(m):
    """Three rings on stands, a hose to each, two pots at work and one waiting to be scrubbed."""
    for k, x in enumerate((-.75, .35, 1.45)):
        y = -2.05 if k != 1 else -2.2
        for a in range(4):
            c, s = math.cos(a * 1.571 + .785), math.sin(a * 1.571 + .785)
            rod(m, "iron", (x + .3 * c, y + .3 * s, 0), (x + .26 * c, y + .26 * s, .46), .016, 5, tint="charcoal")
        lathe(m, "iron", [(.27, .43), (.31, .43), (.31, .46), (.27, .46), (.27, .43)], x, y, 0, 14, limit=50, tint="charcoal")
        for r, z in ((.16, .38), (.08, .38)):
            lathe(m, "iron", [(r - .015, z), (r + .015, z), (r + .015, z + .03), (r - .015, z + .03), (r - .015, z)], x, y, 0, 12, limit=50, tint="#3a3a3c")
        if k < 2:
            for j in range(12):
                a = j * .5236
                lathe(m, "led", [(.009, 0), (.007, .02), (0, .045)], x + .16 * math.cos(a), y + .16 * math.sin(a), .41, 4, limit=90, tint="#5fa8ff")
        bits.pot(m, x, y, .465, (.38, .34, .3)[k], (.46, .4, .34)[k], "silver", .6, lid=k == 1, full=("#c98a4a", None, None)[k], seg=16)
        rod(m, "rubber", (x, y - .1, .385), (x, y - .62, .2), .012, 5, tint="orange")
    _heap(m, -.75, -2.05, .465 + .4, .3, "#c98a4a")
    rod(m, "varnish", (-.7, -2.0, .75), (-.42, -1.72, 1.55), .02, 6, tint="sand")                     # a paddle, as for a boat
    for k, x in enumerate((-.75, .35, 1.1, 1.5)):
        props.prop(m, "gas", x, -2.85 + .06 * (k % 2), 0, m.rnd(0, 90), tint=("#e0b040", "#e0b040", "#3f9f78", "#e0b040")[k], light=True)


def _stores(m):
    """Sacks of rice on pallets with the same green cross, oil, crates of onions and plantain, and a table to cut them on."""
    for x in (1.7, 2.9):
        pallet(m, x, -3.75, 0, 0)
    for layer, many, rows in ((0, 4, 2), (1, 4, 2), (2, 3, 2), (3, 2, 1)):
        for j, row in np.ndindex(many, rows):
            with m.at(1.42 + .56 * j + .22 * (layer % 2), -4.02 + .46 * row + .05 * (layer % 2), .145 + .135 * layer, turn=90 + m.rnd(-6, 6)):
                _rice(m, ("#ece6d2", "#e4dcc4", "#efe9da")[(j + row) % 3], layer + row > 1)
    trestle(m, -.95, .75, -4.15, -3.5, .8, tint="tan")
    box(m, "plastic", (-.6, -4.0, .8), (-.1, -3.65, .825), bevel=.004, tint="white")
    for k in range(9):
        lathe(m, "gloss", [(0, 0), (.032, .008), (.043, .035), (.031, .062), (.008, .075), (0, .092)], -.5 + .09 * (k % 4), -3.92 + .09 * (k // 4), .826, 8, limit=90, tint=("#c98a4a", "#8f3a5a")[k % 3 == 0], vary=.1)
    bits.basin(m, .2, -3.82, .8, .17, .09, "#c8443a", "#8fae5a"), bits.basin(m, .55, -3.82, .8, .17, .09, "#3f9f78", "#e0a848")
    for x, y, z, kind in ((-.7, -3.85, 0, "#c98a4a"), (-.15, -3.9, 0, "#7f9a3c"), (.42, -3.85, 0, None)):
        _crate(m, x, y, z, kind)
    for k in range(4):
        props.prop(m, "jerrycan", 3.45 - .02 * k, -2.85 + .25 * k, 0, 90 + m.rnd(-8, 8), light=True)


def _rice(m, tint, marked):
    """A sack lying flat, with the group's cross where one can see it."""
    cloth.cushion(m, 0, 0, 0, .46, .6, .16, "plain", tint, m.rnd(-4, 4), soft=.5, pinch=.04, plain=True)
    for a, b in ((.1, .032), (.032, .1)) if marked else ():
        m.quads("smooth", [[(-a, -b, .168), (a, -b, .168), (a, b, .168), (-a, b, .168)]], tint=GREEN)


def _crate(m, x, y, z, fill):
    """A crate, perhaps with a heap of something round in it."""
    crate(m, x, y, z, .48, .36, .27, m.rnd(-5, 5))
    if fill:
        knobs(m, x, y, z + .19, .42, .3, fill, .08, .06)


def _water(m):
    """A bladder on a platform of scaffold boards, its seams strapped, its lid on top."""
    x0, x1, y0, y1 = -3.72, -1.85, -4.15, -2.55
    for x in np.linspace(x0 + .1, x1 - .1, 3):
        for y in (y0 + .12, y1 - .12):
            box(m, "cinder", (x - .1, y - .2, -.02), (x + .1, y + .2, .38), bevel=.004, hide="b")
    for y in np.linspace(y0 + .1, y1 - .1, 6):
        beam(m, "dock", (x0, y, .405), (x1, y, .405), .24, .045, bevel=0, vary=.1)
    u, v = np.meshgrid(np.linspace(-1, 1, 17), np.linspace(-1, 1, 13))
    full = (1 - np.abs(u) ** 5) * (1 - np.abs(v) ** 5)
    p = np.stack([(x0 + x1) / 2 + .88 * u, (y0 + y1) / 2 + .74 * v, .425 + .515 * full ** .55 + .012 * np.sin(u * 9) * full], -1)
    m.grid("plastic", p, tint="#4f7fa0", vary=.02)
    for a in (-.45, 0, .45):
        line = np.stack([(x0 + x1) / 2 + .88 * (a + 0 * v[:, 0]), (y0 + y1) / 2 + .74 * v[:, 0], .445 + .5 * ((1 - abs(a) ** 5) * (1 - np.abs(v[:, 0]) ** 5)) ** .55], -1)
        m.both("plastic", np.stack([line - (.03, 0, -.014), line + (.03, 0, .014)]).transpose(1, 0, 2), thick=.018, tint="#3a6480")
    lathe(m, "plastic", [(.1, .93), (.1, .99), (0, .99)], -2.5, -3.2, .0, 10, limit=50, tint="black")
    _taps(m)


def _taps(m):
    """The pipe from the bladder, four brass taps, and the cans that keep their owners' places."""
    tube(m, "plastic", [(-3.6, -2.6, .5), (-3.72, -2.3, .3), (-3.74, -1.6, .06), (-3.74, 1.2, .06), (-3.8, 1.6, .06), (-3.8, 1.62, .98)], .022, 6, tint="charcoal")
    for y in (1.62, 3.2):
        rod(m, "zinc", (-3.8, y, -.1), (-3.8, y, 1.0), .024, 7)
    rod(m, "zinc", (-3.8, 1.55, .98), (-3.8, 3.28, .98), .026, 7)
    for k in range(4):
        y = 1.8 + .4 * k
        tube(m, "brass", [(-3.8, y, .96), (-3.9, y, .96), (-3.93, y, .88)], .012, 6), rod(m, "gloss", (-3.87, y - .035, 1.0), (-3.87, y + .035, 1.0), .009, 5, tint=GREEN)
    for y, kind, size, tint in ((1.8, "jerrycan_green", 1., None), (2.6, "jug", 1.25, "white"), (3.45, "jug", 1.3, "#e0b040"), (3.75, "jerrycan", 1., None), (4.08, "jug", 1.2, "#a8c8d8")):
        props.prop(m, kind, -3.95, y, 0, m.rnd(-15, 15), size=size, tint=tint, light=True)
    bits.basin(m, -3.95, 2.2, 0, .2, .16, "#d9487a", "#9fb0b0")
    stain(m, "blot", -3.95, 2.4, .9, 1.9, .9, .005, "#5f5040", flat=True)


def _washing_up(m):
    """Three tubs in a row: soap, water, more water; towels above them."""
    trestle(m, 2.55, 3.62, -1.9, -1.3, .74, tint="sand")
    for k, paint in enumerate(("#c8443a", "#3f7fb5", "#3f7fb5")):
        bits.basin(m, 2.75 + .34 * k, -1.6, .74, .17, .13, paint, ("#dfe8ea", "#9fb0b0", "#8fa5a8")[k])
    bits.washing(m, (1.34, MID + .1, 2.15), (3.86, MID + .1, 2.1), .08, (("towel", "plain", "white"), ("towel", "gingham", None), ("case", "plain", "seafoam"), ("towel", "plain", "butter"), ("towel", "bluecheck", None)))
    props.prop(m, "stool_white", 2.2, -3.05, 0, 20, tint=GREEN, light=True)


def _queue(m):
    """The rails: pipe set in tyres full of concrete, blue rope between, a rule or two, and a child's ball."""
    for s in (-1, 1):
        x = s * 3.4
        for k, y in enumerate((1.8, 2.7, 3.6, 4.42)):
            with m.at(x, y, 0):
                if k % 3 == 0:
                    tyres(m, 1, 0, 0, 0, .27, .15, seg=12), lathe(m, "concrete", [(.17, .1), (0, .115)], seg=10, limit=60)
                rod(m, "zinc", (0, 0, -.12), (0, 0, .97), .024, 7), lathe(m, "plastic", [(.032, .95), (.03, .985), (0, .99)], seg=7, limit=60, tint=GREEN)
        for z in (.92, .5):
            for a, b in ((1.8, 2.7), (2.7, 3.6), (3.6, 4.42)):
                tube(m, "rope", hang((x, a, z), (x, b, z), .05, 7), .011, 5, end="none", tint="#3f74c0")
    with m.along((4.1, 3.9), (3.46, 3.98)), m.at(.32, 0, 0):
        bits.placard(m, 0, .51, .66, 1.0, (("HOY", .13, GREEN, "slab"), ("arroz con", .11, "navy", "marker"), ("lo mismo", .13, "navy", "marker"), ("niños 1ro", .11, "#8f3a6a", "marker")), "white", 1)
        for s in (-.24, .24):
            beam(m, "bare", (s, .03, -.1), (s, .03, .97), .04, .03, bevel=0, tint="tan")          # low enough for the rule on the tables to be read over it
    props.prop(m, "ball", 3.85, 2.6, 0, light=True)


def _light(m):
    """Tubes over the table, bulbs over the fire and the stores, and their cable."""
    for x in (-2.2, 2.2):
        tube_light(m, x, .5, 2.5, 1.2)
        for s in (-.5, .5):
            rod(m, "iron", (x + s, .5, 2.5), (x + s, .5, float(height(x + s, .5)) - .01), .004, 3, end="none")
    for x, y in ((.35, -2.0), (-2.7, -3.3), (2.4, -3.3)):
        z = float(height(x, y)) - .02
        tops.bulb(m, x, y, z, .55)
    tube(m, "rubber", np.array([(-2.7, -3.3, 2.9), (-1.3, MID, 3.12), (.35, -2.0, 3.1), (1.3, MID, 3.12), (2.4, -3.3, 2.9)]) - (0, 0, .06), .006, 4, end="none")
