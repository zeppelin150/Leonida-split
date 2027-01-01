"""The office of the Dry Storage Company, where the owner sleeps more often than he says: a green sofa, a fridge, a wall of pigeon-holes, a chart of the keys, and the
deck on the workbench. Over it, under the roof, a loft with a rail.

z counts from the floor. The office reaches from x 6.4 to the right wall and from y 2.2 to the front.
"""
import math

import numpy as np

from parts import cloth, furniture, games, gardens, household_more, lamps, rooms as glimpses, signs_more, smart
from parts.steel import guard
from shop.solids import box, lathe, rod

from . import owned_rooms as own, owned_things as made
from .owned_store_goods import carton, crates, trunk

LEFT, NEAR, RIGHT, FRONT = 6.4, 2.2, 12.7, 9.7
HIGH, T = 2.9, .1
DOOR, PANE, SIDE = (1.0, 0, 2.0, 2.2), (2.8, 1.05, 5.2, 2.15), (2.4, 1.05, 4.6, 2.15)          # in the wall towards the racks, seen from there; the last in the left wall
CREAM, OLIVE, WOOD = "#e9dfc6", "#5f7f78", "#9a7350"


def office(m):
    walls(m), loft(m), desk(m), sofa_corner(m), kitchenette(m), on_walls(m)


def walls(m):
    """Thin walls of boards, cream over green, with glass in them so that one sees who comes."""
    for a, b, holes in (((LEFT, NEAR), (RIGHT, NEAR), (DOOR, PANE)), ((LEFT, FRONT - 2.4), (LEFT, NEAR), (SIDE,))):
        both(m, a, b, holes)
    box(m, "gloss", (LEFT - .02, FRONT - 2.42, 0), (LEFT + T + .02, FRONT - 2.38, HIGH), bevel=.004, tint=OLIVE)
    m.quads("checker", [[(LEFT, NEAR, .005), (RIGHT, NEAR, .005), (RIGHT, FRONT, .005), (LEFT, FRONT, .005)]], tint="#c9bfa8")
    with m.at(LEFT + .97, NEAR + .04, 0, turn=98):          # the door stands open into the office
        box(m, "gloss", (0, -.02, .01), (.98, .02, 2.17), bevel=.004, tint=OLIVE), box(m, "brass", (.88, -.06, .98), (.93, .06, 1.03), bevel=.004, tint="gold")


def both(m, a, b, holes):
    """One wall from a to b, seen from the racks with a on the left, and its other face."""
    long = math.dist(a, b)
    n = np.array([-(b[1] - a[1]), b[0] - a[0]]) / long * T
    back = [(long - r, low, long - l, high) for l, low, r, high in holes]
    for p, q, cuts in ((a, b, holes), (tuple(np.add(b, n)), tuple(np.add(a, n)), back)):
        with m.along(p, q):
            own.boarded(m, long, 0, HIGH, cuts, CREAM, .14, .3, .12, 0)
            own.strips(m, own.between(0, long, [(l, r) for l, low, r, _ in cuts if low < .9]), .03, .12, .95, OLIVE, "k"), own.strips(m, own.between(0, long, [(l, r) for l, low, r, _ in cuts if low < .9]), .045, .95, 1.0, WOOD)
            for cut in cuts:
                own.casing(m, cut, WOOD, .07, cut[1] > .5, deep=T / 2)
    panes(m, a, b, holes)


def panes(m, a, b, holes):
    """Clear glass in the windows of a wall, in three lights."""
    with m.along(a, b):
        for l, low, r, high in holes:
            if low > .5:
                smart.sheet(m, [[(l, T / 2, low), (r, T / 2, low), (r, T / 2, high), (l, T / 2, high)]])
                for x in np.linspace(l, r, 4)[1:-1]:
                    box(m, "gloss", (x - .015, .03, low), (x + .015, .07, high), bevel=0, hide="tb", tint=WOOD)


def loft(m):
    """The lid of the office is a floor as well: joists, boards, a rail, and more boxes."""
    box(m, "ply", (LEFT - .05, NEAR - .05, HIGH), (RIGHT, FRONT, HIGH + .12), bevel=0, hide="rf", tint="#b59a70")
    for y in np.arange(NEAR + .5, FRONT, .8):
        box(m, "bare", (LEFT + T, y - .03, HIGH - .12), (RIGHT, y + .03, HIGH), bevel=0, hide="lrt", tint="#b59a70")
    guard(m, [(LEFT, FRONT - .05, HIGH + .12), (LEFT, NEAR, HIGH + .12), (RIGHT - .05, NEAR, HIGH + .12)], 1.0, 2, 1.6, tint="#d9a521", plain=True)
    with m.at(0, 0, HIGH + .12):
        for k in range(11):
            x = 7.1 + .62 * (k % 6)
            carton(m, x, 3.1 + .55 * (k // 6), 0, .26, .22, m.rnd(.3, .44), m.rnd(-8, 8), -1)
        for x, y in ((11.6, 3.2), (11.8, 4.4)):
            with m.at(x, y, 0, turn=80):
                trunk(m, .5)
        with m.at(9.3, 5.4):
            crates(m, .5)
        household_more.guitar(m, 7.2, 4.6, 0, 120, 12)


def desk(m):
    with m.at(10.8, 3.6):
        made.bench(m, 2.4, .8, wood=WOOD), made.stool(m, -.1, 1.1, tint="#8c3a2f")
    furniture.rug(m, 9.6, 6.4, .006, 2.9, 2.0, 4, "kilim", "#8c3a2f", "#d9c8a4", fringe=None)


def sofa_corner(m):
    """The sofa under the window, a blanket that says the rest, a low table made of a hatch."""
    couch(m, 11.95, 7.25)
    with m.at(10.5, 7.2):
        box(m, "teak", (-.35, -.6, .34), (.35, .6, .4), bevel=.01, tint=WOOD)
        for a in (-.28, .28):
            for b in (-.5, .5):
                box(m, "iron", (a - .02, b - .02, 0), (a + .02, b + .02, .34), bevel=0, hide="tb", tint="#2a2724")
        glimpses.cups(m, 0, .35, .4, .1, 7), glimpses.flask(m, .15, -.2, .4, .26), games.dominoes(m, -.05, -.1, .4, 20, 7, 0, .22)
    own.standard_lamp(m, 12.3, 9.1, 0, 1.6, "#d9a45a", "iron", lights=False)


def couch(m, x, y):
    """Two seats of worn green leather on a frame of boards, one cushion out of line."""
    with m.at(x, y, 0, turn=90):          # its back to the right wall
        box(m, "gloss", (-1.1, -.4, .1), (1.1, .42, .28), bevel=.02, hide="b", tint="#3d5f47")
        for s in (-1, 1):
            cloth.cushion(m, s * .99, .0, .22, .24, .84, .42, "plain", "#4f7a5c", soft=.3, pinch=0), cloth.cushion(m, s * .44, .07, .27, .86, .72, .2, "plain", "#56835f", soft=.2, pinch=0, turn=2 * s), cloth.cushion(m, s * .44, -.27, .5, .86, .6, .2, "plain", "#4f7a5c", soft=.25, pinch=0, turn=180, tip=70)
        cloth.cushion(m, -.7, .0, .5, .46, .46, .15, "plain", "#c9743c", tip=40, turn=150), cloth.towel(m, .45, .1, .49, 0, .8, .5, .3, .08, tint="#c9b083", second="#8c3a2f")


def kitchenette(m):
    """A fridge with notes on it, a counter with one ring, coffee."""
    household_more.fridge(m, 12.3, 5.45, 0, 90, "#8fb9ae")
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):          # x = x - 6.4
        made.cupboards(m, 1.9, 4.6, .5, tint="#8fb0a0", drawers=(2,), knobs="iron", width=.68), made.top(m, 1.9, 4.6, .53, stuff="teak", tint=WOOD)
        glimpses.row(m, 2.0, 2.8, -.2, .915, ("jar", "bottle"), .25, 7), glimpses.cups(m, 3.1, -.25, .915, .1, 7)
        box(m, "gloss", (3.5, -.42, .916), (4.0, -.12, .98), bevel=.01, tint="#2b2d2f"), lathe(m, "gloss", [(.11, 0), (.12, .03), (.11, .15), (.07, .19), (0, .2)], 3.75, -.27, .985, 14, tint="#b3372c")
        with m.at(4.35, -.25, .915):
            own.vase(m, 0, 0, 0, .18, .06, "#e0b45a", lambda m: gardens.tuft(m, "fern", ((0, 0, 0),), .25, 3))


def on_walls(m):
    """A chart of the keys, notices, pictures from better years, the keys of everybody's locks."""
    with m.along((RIGHT, FRONT), (RIGHT, NEAR)):          # x = 9.7 - y
        own.framed(m, 5.0, 1.75, .8, .6, own.harbour, "teak", WOOD, y=0), own.framed(m, 5.2 + .75, 1.65, .5, .65, own.bird, "teak", WOOD, y=0)
        keys(m, 6.3, 1.35, .9, .75)
    with m.along((RIGHT, NEAR + T), (LEFT, NEAR + T)):          # x = 12.7 - x
        signs_more.notice(m, "map", .55, 1.72, .75, "paper", y=-.014)
    lamps.bowl(m, 9.4, 6.2, HIGH - .12, .18, .14)


def keys(m, x0, z0, w, h):
    """A board of hooks, a key and a paper tag on nearly every one."""
    box(m, "teak", (x0, -.025, z0), (x0 + w, 0, z0 + h), bevel=.004, hide="f", tint=WOOD)
    for i in range(8):
        for j in range(4):
            x, z = x0 + w * (i + .5) / 8, z0 + h * (j + .8) / 4.4
            rod(m, "brass", (x, -.025, z), (x, -.045, z), .004, 4, tint="gold")
            if m.chance(.8):
                box(m, "brass", (x - .006, -.041, z - .07), (x + .006, -.037, z), bevel=0, hide="f", tint="gold"), box(m, "smooth", (x - .016, -.036, z - .1), (x + .016, -.033, z - .05), bevel=0, hide="f", tint=m.pick(("#eee8d8", "#c9573f", "#e0b45a")))
