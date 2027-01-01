"""The second Café con Conch: a hut of planks on skids. The nephew built it from what the boatyard threw out. A paper cup lies on its roof and has poured itself out
over the front, and his guests sit on swings that hang from the frame of the awning."""
import math

import numpy as np

from parts import beach, fittings, household, lamps, resort, roofs, rooms, shells, signs_more, walls, wheels, yard_more
from parts.doors import Door
from shop.letters import flat, lay, moved, raised
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from .waterfront import ENDS, inner_door, napkins, shaker, solid_words, street, striped
from .waterfront_cups import cup, lever_machine, tins

CORAL, TURQ, CREAM, COFFEE, GOLD = "#e0796a", "#2c8f92", "#f2e6c9", "#643517", "#e3a93a"
TOP, FOOT, HALF, BACK, FRONT, FACE = 1.13, .12, 1.7, -1.3, .9, 1.25          # the last is where the board with the name stands, clear of the roof


def hut(m):
    _skids(m)
    _planked(m)
    _shelter(m)
    _false_front(m)
    _spilt(m)
    _swings(m)
    _counter(m)
    _inside(m)
    _round_it(m)


def _skids(m):
    """Two timbers it was dragged here on, blocks under them, and the floor."""
    for x in (-1.3, 1.3):
        beam(m, "dock", (x, BACK - .15, .03), (x, FRONT + .25, .03), .16, .14, bevel=.01)
        for y in (BACK + .1, FRONT - .1):
            box(m, "cinder", (x - .2, y - .1, -.35), (x + .2, y + .1, -.035), bevel=.006)
    floor(m, "ply", [(HALF, BACK), (HALF, FRONT), (-HALF, FRONT), (-HALF, BACK)], FOOT)


def _top(m, a, b, z, deep=0.):
    """The upper edge of boards that end below a counter or a door, in the wall's frame: one looks down on it. deep: as far in as the lining."""
    m.quads("paint", [[(a, -.018, z), (b, -.018, z), (b, deep, z), (a, deep, z)]], tint=CORAL)


def _planked(m):
    """Boards all round below the counter; above it the back and half of either side, in whatever paint was left over."""
    low = [(0, .06), (3.4, .06), (3.4, 1.06), (0, 1.06)]
    with street(m, FRONT, HALF):
        walls.planks(m, low, tint=CORAL, wide=.17, age=.45, batten=0)
        _top(m, 0, 3.4, 1.06, .04)
        _waves(m, 3.4)
    door = (.34, FOOT, 1.16, 2.14)
    with m.along((-HALF, BACK), (HALF, BACK)):
        walls.planks(m, [(0, .06), (3.4, .06), (3.4, 2.36), (0, 2.36)], [door], tint=CORAL, wide=.17, age=.7)
        with m.at(.75, 0, FOOT):
            Door(.82, 2.02, "flush", GOLD, step=False).draw(m)
        _top(m, door[0], door[2], FOOT)
    for s in ENDS:
        a, b = ((HALF, BACK), (HALF, FRONT)) if s > 0 else ((-HALF, FRONT), (-HALF, BACK))
        blind = (0, .95) if s > 0 else (1.25, 2.2)
        with m.along(a, b):
            walls.planks(m, [(0, .06), (2.2, .06), (2.2, 1.06), (0, 1.06)], tint=CORAL, wide=.17, age=.6)
            walls.planks(m, [(blind[0], 1.06), (blind[1], 1.06), (blind[1], 2.45), (blind[0], 2.45)], tint=TURQ if s > 0 else CORAL, wide=.17, age=.55)
            _top(m, 0, 2.2, 1.06, .04)
        with m.along(b, a):
            panel(m, "ply", [(0, FOOT), (2.2, FOOT), (2.2, 1.06), (0, 1.06)], y=-.04)
            panel(m, "ply", [(2.2 - blind[1], 1.06), (2.2 - blind[0], 1.06), (2.2 - blind[0], 2.45), (2.2 - blind[1], 2.45)], y=-.04)
    with m.along((HALF, BACK), (-HALF, BACK)):
        panel(m, "ply", [(0, FOOT), (3.4, FOOT), (3.4, 2.36), (0, 2.36)], y=-.13)
    with m.along((-HALF, FRONT), (HALF, FRONT)):
        panel(m, "ply", [(0, FOOT), (3.4, FOOT), (3.4, 1.06), (0, 1.06)], y=-.04)
    for s in ENDS:
        for y, top in ((BACK + .03, 2.38), (-.35, 2.5), (FRONT - .03, 2.62)):
            beam(m, "gloss", (s * (HALF - .01), y, .05), (s * (HALF - .01), y, top), .1, .1, up=(0, 1, 0), bevel=.008, tint=TURQ)


def _waves(m, wide):
    """Three rows of sea along the foot of the front, and conchs where the shore would be."""
    x = np.linspace(.01, wide - .01, 41)
    layers = []
    for k, paint in enumerate(("#f2e6c9", "#58b5b1", "#1f5f7d")):
        z = .62 - k * .13 + .035 * np.sin(x * 9 + k * 1.9) + .018 * np.sin(x * 21 + k)
        layers.append((paint, [[np.concatenate([np.stack([x, z], -1), [(wide - .01, .1), (.01, .1)]])[::-1]]]))
    flat(m, "wallpaint", layers, -.0235, fade=.93)
    words = lay("AQUÍ SE ARREGLA EL MUNDO", "hand", fit=(2.5, .13), fine=.06)
    flat(m, "gloss", [(CREAM, moved(words, wide / 2, .86))], -.0235)


def _shelter(m):
    """A tin roof falling to the back, and in front the frame on two posts that carries the canvas and the swings."""
    tin = roofs.Style("corrugated", tint="#c9c2ae", trim=TURQ, under="tan", age=.85, how=dict(mix=(("milky", "#d9e4c8", .2), ("rust", None, .2))), thick=.06)
    with m.at(0, (BACK + FRONT) / 2, turn=180):
        roofs.shed(m, 2 * HALF, FRONT - BACK, 2.38, 2.66, tin, over=.22, side=.2)
    for s in ENDS:
        fittings.post_shoe(m, s * 1.86, 2.02, 0, .09, tint="charcoal")
        beam(m, "gloss", (s * 1.86, 2.02, .03), (s * 1.86, 2.02, 2.16), .085, .085, up=(0, 1, 0), bevel=.008, tint=TURQ)
        beam(m, "gloss", (s * 1.86, FRONT, 2.54), (s * 1.86, 2.1, 2.13), .06, .1, bevel=.006, tint=TURQ)
        beam(m, "gloss", (s * 1.86, 2.02, 1.72), (s * 1.5, 2.02, 2.1), .05, .05, bevel=.005, tint=TURQ)
        beam(m, "gloss", (s * 1.86, FRONT + .03, 2.5), (s * 1.72, FRONT + .03, 2.5), .07, .1, bevel=.004, tint=TURQ)
    beam(m, "gloss", (-1.95, 2.02, 2.14), (1.95, 2.02, 2.14), .07, .09, bevel=.006, tint=TURQ)
    beam(m, "gloss", (-1.9, 1.56, 2.26), (1.9, 1.56, 2.26), .07, .1, bevel=.006, tint=TURQ)
    striped(m, -1.82, 1.82, (FRONT + .04, 2.6), (2.12, 2.2), 13, (GOLD, CREAM), drop=.13, sag=.05, scallop=False)
    lamps.string_lights(m, [(-1.86, 2.16, 2.05), (0, 2.16, 2.06), (1.86, 2.16, 2.05)], sag=.1, gap=.34, lights=False)


def _false_front(m):
    """A sawn board higher than the roof with the name on it, stayed from behind."""
    a = np.linspace(0, math.pi, 13)
    top = np.stack([1.85 * np.cos(a), 2.9 + .16 * np.sin(a) ** .8], -1)
    with street(m, FACE):
        plate(m, "paint", np.concatenate([[(-1.85, 2.52), (1.85, 2.52)], top]), .04, tint=TURQ, vary=.03)
        flat(m, "wallpaint", [(CREAM, [[np.concatenate([[(-1.78, 2.57), (1.78, 2.57)], top * (.965, 1) + (0, -.045)])], [np.concatenate([[(-1.755, 2.595), (1.755, 2.595)], top * (.95, 1) + (0, -.07)])[::-1]]])], -.0025, fade=.95)
        solid_words(m, "café con", "marker", (1.0, .22), -.28, 2.78, GOLD, "#8a5a14", .03, -.001, back=False)
        solid_words(m, "CONCH", "retro", (1.42, .24), .98, 2.79, CREAM, CORAL, .04, -.001, back=False)
        for x in (-1.5, 0, 1.5):
            beam(m, "bare", (x, .065, 2.53), (x, .065, 2.96), .07, .05, up=(0, 1, 0), bevel=.004)
            beam(m, "bare", (x, .08, 2.9), (x, .95, 2.72), .05, .05, bevel=.004)


def _round_the_sleeve(q):
    """Where the writing lies on the cup's sleeve, which is wider above."""
    a, r = q[:, 0] / .276, .28 + .108 * q[:, 1]
    return np.stack([r * np.sin(a), -r * np.cos(a), q[:, 1]], -1), np.stack([np.sin(a), -np.cos(a), 0 * a], -1)


def _spilt(m):
    """The cup, as long as an arm, on its side with its sleeve still on, and the coffee that has run out of it, down the board and off the edge of the canvas."""
    x = 1.28
    with m.at(x, FACE - .46, 3.27, tip=-97, turn=8):
        lathe(m, "smooth", [(0, .0), (.2, .0), (.2, .02), (.29, .66), (.3, .67), (.3, .69), (.275, .69), (.27, .65), (.19, .06)], seg=22, limit=45, tint="#f4efe2")
        lathe(m, "ply", [(.22, .2), (.262, .21), (.29, .47), (.26, .48)], seg=22, limit=45, tint="#d9b98c")
        lathe(m, "gloss", [(.268, .62), (.0, .622)], seg=16, tint=COFFEE)
        with m.at(0, 0, .34):
            flat(m, "gloss", [(CORAL, lay("con|conch", "script", fit=(.24, .2), fine=.05))], cuts=[[(x, -.2), (x, .2)] for x in np.linspace(-.1, .1, 6)], over=_round_the_sleeve)
    for s in ENDS:
        box(m, "bare", (x + s * .2 - .04, FACE - .5, 2.72), (x + s * .2 + .04, FACE - .06, 3.02), bevel=.004)
    left, right, drops = -.27, .25, ((-.2, 2.42), (-.09, 2.66), (.03, 2.34), (.13, 2.6), (.21, 2.5))
    with street(m, FACE, x):
        line = [(right, 3.05), (left, 3.05)]
        for k, (c, low) in enumerate(drops):
            w = .045
            line += [(c - w, low + .1), (c - w * .8, low + .02), (c, low - .01), (c + w * .8, low + .02), (c + w, low + .1)]
            if k < len(drops) - 1:
                line += [((c + w + drops[k + 1][0] - w) / 2, max(low, drops[k + 1][1]) + .2)]
        raised(m, "gelcoat", [[np.array(line)]], .07, -.01, tint=COFFEE, edge=COFFEE, soft=.022, back=True)
        for c, low in drops:
            lathe(m, "gelcoat", [(0, -.05), (.03, -.045), (.05, -.01), (.046, .03), (.03, .07), (0, .09)], c, -.06, low + .02, 9, limit=90, tint=COFFEE)
    with m.at(x - .01, FACE - .04, 3.06, turn=180):
        tongue = [[(u, v, .07 * math.cos(u * 5) - max(0, -v - .02) ** 1.4 * 1.1) for u in np.linspace(.26, -.26, 7)] for v in (.1, .0, -.06, -.12, -.15)]
        m.both("gelcoat", tongue, tint=COFFEE, under=COFFEE)


def _swings(m):
    for x, lean in ((1.22, 3), (-1.15, -2)):
        with m.at(x, 1.56, 0):
            resort.bar_swing(m, 0, 0, 0, lean, 2.22, .76, "#3a79a6" if x > 0 else CORAL, CREAM)


def _counter(m):
    """Three boards off a dock, varnished once a year, and everything he makes coffee with."""
    for k in range(3):
        y = .5 + k * .235
        box(m, "varnish", (-1.9 - m.rnd(0, .03), y, TOP - .055), (1.9 + m.rnd(0, .03), y + .229, TOP - m.rnd(0, .003)), bevel=.008, cut=.9, vary=.07)
    for s in ENDS:
        box(m, "varnish", (s * 1.72 - .17, -.33, TOP - .05), (s * 1.72 + .17, .497, TOP - .002), bevel=.006, vary=.05)
    lever_machine(m, .98, .78, TOP, TURQ, name="Yuma")
    for k, x in enumerate((-.62, -1.02, -1.42)):
        _dome(m, x, .84 + .05 * (k % 2), k)
    shaker(m, .44, 1.02, TOP), napkins(m, -.32, 1.03, TOP)
    _sock(m, .12, .68)
    for x, y, p in ((.2, 1.03, CORAL), (.07, 1.0, GOLD), (-.1, 1.05, TURQ)):
        cup(m, x, y, TOP, p, True)
    shells.conches(m, (1.45, 1.06, TOP), (1.78, .2, TOP), 3, .19, 0, 0)


def _dome(m, x, y, k):
    """Something from his mother's oven on a foot, under a bell of glass."""
    lathe(m, "gloss", [(.08, 0), (.03, .02), (.03, .06), (.15, .075), (.155, .085), (0, .085)], x, y, TOP, 14, limit=45, tint="#f1ead8")
    if k == 1:
        lathe(m, "foam", [(.12, .085), (.125, .1), (.12, .15), (0, .155)], x, y, TOP, 14, limit=45, tint="#c98a3c"), lathe(m, "gloss", [(.126, .11), (.126, .125)], x, y, TOP, 14, tint="#8e2230")
    else:
        for j in range(6):
            a = j * math.tau / 6
            lathe(m, "foam", [(.034, 0), (.042, .012), (.03, .03), (0, .035)], x + .078 * math.cos(a), y + .078 * math.sin(a), TOP + .086, 3 if k else 7, limit=60, first=m.rnd(0, 90), tint="#c5843a", vary=.12)
        lathe(m, "foam", [(.034, 0), (.042, .012), (.03, .03), (0, .035)], x, y, TOP + .112, 7, limit=60, tint="#c5843a")
    lathe(m, "glass", [(.145, .086), (.145, .2), (.12, .25), (.06, .28), (0, .288)], x, y, TOP, 14, limit=60, tint="#dfeae6", fade=.2)
    lathe(m, "gloss", [(.01, .285), (.022, .31), (0, .325)], x, y, TOP, 7, limit=60, tint=CORAL)


def _sock(m, x, y):
    """The old way: a cloth strainer on a stand over an enamel pot."""
    box(m, "varnish", (x - .1, y - .1, TOP), (x + .1, y + .1, TOP + .02), bevel=.004)
    beam(m, "varnish", (x, y - .09, TOP), (x, y - .09, TOP + .36), .03, .03, bevel=.003), beam(m, "varnish", (x, y - .09, TOP + .35), (x, y + .03, TOP + .35), .06, .018, bevel=.003)
    lathe(m, "canvas", [(0, .15), (.02, .17), (.045, .28), (.05, .36)], x, y, TOP, 9, limit=90, tint="#8c6a48")
    lathe(m, "gloss", [(.05, .02), (.058, .03), (.05, .1), (.04, .13), (.036, .13), (0, .1)], x, y, TOP, 10, limit=50, tint="#3f6f9c")


def _inside(m):
    with m.along((HALF - .06, BACK + .135), (.06 - HALF, BACK + .135)):
        for z, kinds in ((1.52, ("jar", "crock")), (1.86, ("bottle", "crock", "packet"))):
            box(m, "bare", (.06, -.24, z), (1.2, 0, z + .03), bevel=.003, hide="f")
            rooms.row(m, .1, 1.16, -.12, z + .03, kinds, .24, plain=True)
        with m.at(0, 0, FOOT):
            inner_door(m, 2.56, .8, 2.02, GOLD, CREAM, "#3f6f9c")
        tins(m, 1.02, 1.55, -.3, .94, (TURQ, GOLD, CORAL))
        signs_more.chalkboard(m, (("HOY", "butter"), ("cafecito | 1", "chalk"), ("colada | 2", "chalk"), ("cortadito | 2", "chalk"), ("pastelito | 2", "chalk"), ("consejos | gratis", "#e9a08c")), 1.68, 1.86, .78, .92)
        box(m, "gloss", (.05, -.46, FOOT), (1.6, 0, .9), bevel=.005, hide="fb", tint=TURQ), box(m, "varnish", (.02, -.48, .9), (1.63, 0, .94), bevel=.005, hide="f")
        household.coolbox(m, .6, -.24, .94, 180, GOLD)
    household.crate(m, -.25, -.95, FOOT, 4), household.crate(m, -.23, -.97, FOOT + .335, -3)
    rooms.pendant(m, -.1, .35, 2.56, .34, .15, GOLD, seg=12), rooms.pendant(m, -1.1, .7, 2.56, .3, .13, CORAL, seg=10, lights=False)


def _round_it(m):
    """His board against the blind wall, his bicycle behind, rain water in a drum, empty sacks."""
    with m.along((HALF, BACK), (HALF, FRONT)):
        with m.at(.42, -.36, 1.04, tip=81):
            beach.surfboard(m, 0, 0, 0, 0, 2.1, CREAM, CORAL, "bands")
    with m.along((-HALF, BACK), (HALF, BACK)):
        lamps.bulkhead(m, 1.45, 0, 2.1, cage=True, plain=True)
        fittings.meter(m, 1.75, 0, 1.55, top=2.3, plain=True, head=False)
        signs_more.notice(m, "poster_regatta", 2.35, 1.62, .5, y=-.027)
    wheels.bicycle(m, 1.0, BACK - .2, 0, 180, TURQ, lean=8, stand=False, basket="wicker", rust=.4, plain=True)
    yard_more.drum(m, -2.02, -1.0, 0, "#3a79a6", rusty=.7, plain=True)
    for k in range(3):
        box(m, "wicker", (-1.95, -.5 - k * .01, .02 + k * .05), (-1.77, .1 + k * .02, .065 + k * .05), bevel=.015, tint="tan", vary=.1)
