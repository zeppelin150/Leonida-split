"""Behind the Southernmost-ish house: the kitchen under its own red hat, the back porch with the wooden stair the maids use, and the yard."""
import math

import numpy as np

from parts import fittings, porch, props, roofs, rooftop, stone, walls
from parts.doors import Door
from parts.mouldings import blocks
from parts.rooms import pendant, row
from shop.colour import shade
from shop.solids import beam, box, floor, panel, plate

from .lm_houses1_queen_porch import BACK, BRICK, CREAM, FLOOR, PEACH, TEAL, TIN, UPPER, X0, X1, decking, entablature, group, sunburst
from .lm_houses1_openings import Arched
from .lm_houses1_tin import gutter_ends, hipline, pipe, slope

WING, WALL = ((-6.6, -8.1), (-2.6, BACK)), 3.3                  # the kitchen: two corners, and how high its walls are
DECK, RAIL = (-1.9, -7.45, 4.6), .92                            # the back porch: from where to where, and its outer edge
BOARD = "#a9b3ae"
REAR, SIDE = -8.86, 9.56                                         # the edges of the yard


def back(m):
    kitchen(m)
    gallery(m)
    yard(m)


def kitchen(m):
    """One storey of peach brick with a red hipped roof, a screen door that never stays shut, and the cooker's hood."""
    (x0, y0), (x1, y1) = WING
    sash = Arched(.9, 1.5, "sash", rise=.14, wall=(BRICK, PEACH), rim=TEAL, key=False, room="kitchen", steps=8)
    for a, b, things in (((x0, y1), (x0, y0), [(1.25, 1.2, sash)]), ((x0, y0), (x1, y0), [(1.2, 1.2, sash), (3., .1, Door(.92, 2.1, "screen", tint=TEAL, through=True))]), ((x1, y0), (x1, y1), [])):
        long, holes = math.dist(a, b), [u.hole(x, z) for x, z, u in things]
        with m.along(a, b):
            panel(m, "ashlar", [(0, -.6), (long, -.6), (long, .1), (0, .1)], tint=CREAM)
            walls.render(m, walls.slab(long, WALL - .1, .1), holes, tint=PEACH, stuff=BRICK, age=.3)
            for x, z, u in things:
                with m.at(x, 0, z):
                    u.draw(m)
            walls.band(m, "splash", 0, long, .1, .6, .6, holes=holes)
    _hat(m, x0 - .34, y0 - .34, x1 + .34)
    with m.along((x0, y0), (x1, y0)):
        _pantry(m, 2.4, 3.9, .1, 2.4)
    with m.along((x0, y0), (x1, y0)):
        fittings.vent(m, 2.1, 0, 2.5, .42, .36, tint=CREAM)
        fittings.bulkhead(m, 3.7, 0, 2.35, tint="white")
        box(m, "concrete", (2.35, -.55, -.6), (3.65, .02, .1), bevel=.015, tint="#b0aba0")
    with m.along((x1, y0), (x1, y1)):
        fittings.gas_bottles(m, 1.3, 0, .05, 2)


def _pantry(m, a, b, low, top, deep=1.6):
    """What one sees past the screen door: a lit passage with shelves at its end."""
    m.quads("smooth", [[(a, deep, low), (b, deep, low), (b, deep, top), (a, deep, top)], [(a, .12, low), (a, deep, low), (a, deep, top), (a, .12, top)],
                       [(b, deep, low), (b, .12, low), (b, .12, top), (b, deep, top)], [(a, .12, top), (a, deep, top), (b, deep, top), (b, .12, top)]], tint="#b3aa92")
    m.quads("smooth", [[(q, .12, z0), (p, .12, z0), (p, .12, z1), (q, .12, z1)] for p, q, z0, z1 in ((a, 2.54, low, top), (3.46, b, low, top), (2.54, 3.46, 2.2, top))],
            tint="#b3aa92")                                          # and the wall the door is in, for whoever steps in and turns round
    floor(m, "checker", [(a, 0), (b, 0), (b, deep), (a, deep)], low + .004)
    for k, kinds in enumerate((("carton",), ("jar", "bottle"), ("carton",))):
        box(m, "varnish", (a, deep - .28, low + .5 + .4 * k), (b, deep, low + .53 + .4 * k), bevel=0, hide="lrb")
        row(m, a + .05, b - .05, deep - .14, low + .53 + .4 * k, kinds, .28, 4)
    pendant(m, (a + b) / 2, .8, top - .35, .3, .12, TEAL, seg=8)


def _hat(m, x0, y0, x1, z=WALL + .05, pitch=.5):
    """Three slopes and a short ridge that runs into the house."""
    half = (x1 - x0) / 2
    mid, top = x0 + half, z + half * pitch
    tip, end, up = (mid, y0 + half, top), (mid, BACK, top), lambda x: (x, BACK, z)
    left, rear, right = [up(x0), (x0, y0, z), tip, end], [(x0, y0, z), (x1, y0, z), tip], [(x1, y0, z), up(x1), end, tip]
    for p in (left, rear, right):
        slope(m, TIN, p)
    roofs.eaves(m, [*left[:2], *right[:2]], .17, tint=TEAL, gutter=TEAL, closed=False)
    hipline(m, TIN, (x0, y0, z), tip, left, rear, .1)
    hipline(m, TIN, (x1, y0, z), tip, rear, right, .1)
    hipline(m, TIN, tip, end, left, right, .1)
    with m.at(mid + 1.1, y0 + 2.3, z + (half - 1.1) * pitch, turn=-90):
        pipe(m, .5, .07, math.degrees(math.atan(pitch)))


def gallery(m, top=6.84):
    """Pairs of columns, plain white pickets, a low red roof, and the long stair that comes down along it."""
    x0, y, x1 = DECK
    decking(m, [(x0, y), (x1, y), (x1, BACK), (x0, BACK)], UPPER)
    decking(m, [(x0, y), (x1, y), (x1, BACK), (x0, BACK)], UPPER - .24, .2, CREAM, True)
    for a, b in (((x0, BACK), (x0, y)), ((x0, y), (x1, y)), ((x1, y), (x1, BACK))):
        beam(m, "gloss", (*a, UPPER - .136), (*b, UPPER - .136), .06, .26, bevel=.006, cut=2., tint=TEAL)
    stands = (x0 + .2, 1.3, x1 - .2)
    for x in stands:
        group(m, x, y + .15, UPPER, top)
        porch.column(m, x, y + .15, 0, UPPER - .26, "boxed", .16, CREAM)
    entablature(m, [(x0 + .05, BACK), (x0 + .05, y + .15), (x1 - .05, y + .15), (x1 - .05, BACK)], top, .26)
    for a, b in ((x0 + 1.36, stands[1] - .28), (stands[1] + .28, stands[2] - .28)):
        porch.rail(m, (a, y + .15, UPPER), (b, y + .15, UPPER), "picket", RAIL, CREAM)
    for x in (x0 + .05, x1 - .05):
        porch.rail(m, (x, y + .3, UPPER), (x, BACK, UPPER), "picket", RAIL, CREAM)
    for x, turn in ((stands[0] + .27, 0), (stands[1] - .27, 180), (stands[1] + .27, 0), (stands[2] - .27, 180)):
        sunburst(m, x, y + .15, top, turn, .42)
    low, high = y - .3, top + .26
    deep = BACK - low
    lean = [(x0 - .25, low, high), (x1 + .25, low, high), (x1 + .25, BACK, high + .38 * deep), (x0 - .25, BACK, high + .38 * deep)]
    slope(m, TIN, lean)
    roofs.fascia(m, lean[0], lean[1], .17, tint=TEAL, gutter=TEAL)
    gutter_ends(m, lean[0], lean[1], TEAL)
    for a, b, left, right in (((x1 + .24, low), (x1 + .24, BACK), 0, deep), ((x0 - .24, BACK), (x0 - .24, low), deep, 0)):
        with m.along(a, b, high):
            plate(m, "gloss", [(0, -.16), (deep, -.16), (deep, .38 * right - .02), (0, .38 * left - .02)], .03, tint=TEAL)
    for x in (x0 - .24, x1 + .24):
        beam(m, "gloss", (x, low - .03, high - .01), (x, BACK, high + .38 * deep - .01), .06, .1, bevel=.005, tint=TEAL)
    _stair(m, x0 + .62, y)
    with m.along((X0, BACK), (X1, BACK)):                        # beside the doors on both floors
        for x, z in ((8.6, UPPER + 1.9), (9.46, FLOOR + 1.85)):
            fittings.coach_lantern(m, x, 0, z, high=.34, tint="black")


def _stair(m, x, y, w=.95):
    """The flight along the edge of the porch, and the landing at its head."""
    edge = [(x - .59, y), (x - .59, y - w + .01), (x + .69, y - w + .01), (x + .69, y)]
    decking(m, edge, UPPER)
    box(m, "gloss", (x - .6, y - w, UPPER - .24), (x + .7, y, UPPER - .02), bevel=.006, tint=CREAM)
    for a, b in zip(edge, edge[1:]):                             # the ends of the boards
        with m.along(a, b, UPPER):
            long = math.dist(a, b)
            m.quads("gloss", [[(0, 0, -.022), (long, 0, -.022), (long, 0, 0), (0, 0, 0)], [(long, .001, -.022), (0, .001, -.022), (0, .001, -.0005), (long, .001, -.0005)]], tint=BOARD)
    for dx in (-.55, .6):
        porch.column(m, x + dx, y - w + .07, 0, UPPER - .2, "boxed", .13, CREAM)
    with m.at(x + .7, y - w / 2, .06, turn=-90):
        _flight(m, w, UPPER - .06)
    for a, b in (((x - .6, y), (x - .6, y - w + .05)), ((x - .6, y - w + .05), (x + .66, y - w + .05))):
        porch.rail(m, (*a, UPPER), (*b, UPPER), "picket", RAIL, CREAM)
    for px, py, e in ((x - .58, y - w + .05, .05), (x + .68, y - w + .05, .05), (x + .68, y + .06, .07)):          # the last takes the porch's rail too
        box(m, "gloss", (px - e, py - e, UPPER - .05), (px + e, py + e, UPPER + 1.05), bevel=.006, tint=CREAM)
        stone.finial(m, px, py, UPPER + 1.05, 2.6 * e, "ball", stuff="gloss", tint=CREAM)


def _flight(m, w, rise, going=.25, riser=.196):
    """Wooden steps between two boards, going down towards +y from the landing at 0, with pickets on both sides. 1,800 triangles for five metres, where the
    shared steps take 3,600, because they round every edge of every tread."""
    n = math.ceil(rise / riser - 1e-6)
    high, run, h = rise / n, (n - 1) * going + .04, w / 2 - .04
    strip = lambda p, q: [(-h, *p), (h, *p), (h, *q), (-h, *q)]
    for k in range(n):
        top, back, front = rise - (k + 1) * high, k * going, (k + 1) * going + .028
        foot, head = top if k < n - 1 else -.05, top + high - .034
        faces = [strip((back - .006, head), (back - .006, foot)), strip((back - .022, foot), (back - .022, head))]
        if k < n - 1:                                            # a tread with a worn nose, that runs under the board behind it
            line = [(back - .03, top), (front - .012, top), (front, top - .012), (front, top - .036), (back - .03, top - .036), (back - .03, top)]
            faces += [strip(a, b) for a, b in zip(line, line[1:])]
        m.quads("gloss", faces, tint=shade(BOARD, m.rnd(.9, 1.04)))
    edge = lambda y, lift: rise + high * (.028 - y) / going + lift
    ends = (edge(0, -.33) + .1) * going / high                     # where the lower edge of the boards goes into the ground
    for s in (-1, 1):
        x = s * (w / 2 - .03)
        with m.at(s * (w / 2 - .022), turn=90):
            plate(m, "gloss", [(0, edge(0, -.33)), (ends, -.1), (run, -.1), (run, edge(run, .05)), (.028 + .05 * going / high, rise), (0, rise)], .044, y=-.022, tint=CREAM)
        box(m, "gloss", (x - .045, run - .02, -.05), (x + .045, run + .07, high + .95), bevel=.006, hide="tb", tint=CREAM)
        porch.plate_cap(m, x, run + .025, high + .95, .09, CREAM)
        for lift, wide, thick in ((.9, .07, .04), (.14, .04, .06)):
            beam(m, "gloss", (x, 0, edge(0, lift)), (x, run, edge(run, lift)), wide, thick, bevel=.005, tint=CREAM)
        y = np.arange(.09, run - .05, .125)
        blocks(m, "gloss", np.stack([0 * y + x - .016, y - .016, edge(y, .15)], -1), np.stack([0 * y + x + .016, y + .016, edge(y, .89)], -1), "klrf", CREAM)


def yard(m):
    """Concrete, coolers humming under the porch, bins, and a low white wall with balls on its posts."""
    floor(m, "concrete", [(-SIDE, REAR), (SIDE, REAR), (SIDE, BACK + .1), (-SIDE, BACK + .1)], .05, cut=3., tint="#d3c8b2")
    with m.along((X0, BACK), (X1, BACK)):
        rooftop.split(m, 5.35, .06, .9, .74, .34, tint="white", wall=False)
        rooftop.split(m, 6.45, .06, .9, .74, .34, tint="white", wall=False)
        fittings.meter(m, 11.6, 0, 1.7, top=3.6)
    porch.steps(m, 1.3, FLOOR - .05, X0 + 8.4, BACK, .05, turn=180, stuff="concrete", tint="#c9c0ae", solid=True)
    for x, turn in ((5.7, 176), (6.5, 190)):
        props.prop(m, "bin", x, -6.2, .054, turn=turn, tint=TEAL, light=True)
    props.prop(m, "crate_plastic", -.9, -6.1, .054, turn=12, tint="white", light=True)
    for a, b in ((SIDE - .1, 7.7), (4.4, -SIDE + .1)):
        with m.along((min(a, b), REAR), (max(a, b), REAR)):
            long = abs(a - b)
            box(m, "stucco", (0, 0, -.6), (long, .18, .72), bevel=.015, hide="b", tint="white")
            box(m, "concrete", (-.02, -.03, .72), (long + .02, .21, .79), bevel=.015, tint="#d5cfc2")
    for x in (SIDE - .1, 7.7, 4.4, -2.6, -SIDE + .1):
        box(m, "stucco", (x - .18, REAR - .09, -.6), (x + .18, REAR + .27, 1.05), bevel=.012, hide="b", tint="white")
        box(m, "concrete", (x - .22, REAR - .13, 1.05), (x + .22, REAR + .31, 1.13), bevel=.012, tint="#d5cfc2")
        stone.finial(m, x, REAR + .09, 1.13, .34, "ball", stuff="stucco", tint="white")
