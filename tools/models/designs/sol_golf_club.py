"""Palm Grove Golf Club: a planter's house that took in golfers.

A lemon-yellow house under one great whitewashed roof that breaks over its verandas, a portico with the name, a clock on the ridge that half the island sets its watch by. On the
viewer's right a wing for the pro shop, with the putting clock before it; on the left an open shed where bags are washed and carts stand in the shade. This file is the plan, the walls
and the verandas; sol_golf_club_roof.py is what lies on them, sol_golf_club_rooms.py what one sees through the glass, sol_golf_club_grounds.py the terrace, the green and the yard.
"""
import itertools
import math

import numpy as np

from parts import arcades, lamps, masonry, porch, porch_more, walls, windows
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, floor, sweep

from .sol_golf_club_grounds import grounds, yard
from .sol_golf_club_roof import roofing
from .sol_golf_club_rooms import trophies
from .sol_golf_club_shed import shed

LEMON, WHITE, GREEN, DECK, CREAM = "#fae6a6", "#f6f3ec", "#2c5a45", "#93a39a", "#f0e6cf"
FLOOR, CEIL, LOW = .35, 3.42, -.3                                         # floors, the veranda's ceiling, and how deep things go into the ground
HALF, FRONT, BACK = 10.5, 5., -8.                                        # the house itself
SIDE, EDGE = 13.2, 8.3                                                     # where the veranda's posts stand
POSTS = (2.35, 4.95, 7.6, 10.4)                                            # along the front, either side of the way in
TROPHY = (-5.1, 4.5, 2.5)                                                  # the big window: its middle, its width and height


class Glass(Window):
    """A wide window one can look through: a frame with slim bars, and the room behind it is there. 400 triangles."""

    def __init__(self, w, h, **how):
        super().__init__(w, h, style="fixed", panes=(4, 3), through=True, deep=.12, age=0., **how)


@model("sol_golf_club_01", dirt=.4)
def club(m, n):
    """The whole of it: house, wing, shed, and the grounds as far as the steps."""
    _stand(m), _house(m), _wing(m), _veranda(m), _portico(m), _lights(m)
    roofing(m), shed(m), grounds(m), yard(m)


def _stand(m):
    """The platform it all stands on: coral rock with a worn kerb, paved outside, boarded under the verandas."""
    ring = [(21, 12.4), (-21, 12.4), (-21, -9.2), (21, -9.2)]
    sweep(m, "coral", [(0, -1.2), (0, .22), (.05, .235), (.05, .33), (.03, FLOOR), (-.32, FLOOR)], [(x, y, 0) for x, y in ring], closed=True, ring_closed=False, caps=False, tint="#ded2b8")
    masonry.flags(m, (-13.7, 8.62, 13.7, 12.1), FLOOR, paints=("#d8ccb0", "#cfc3a8", "#e2d8c0", "#d9c7a8"), turn=0, edge=.02)
    for x0, y0, x1, y1 in ((13.7, -9.17, 20.97, 12.37), (-20.97, -9.17, -13.7, 12.37)):          # well under the kerb, which lies a centimetre higher
        floor(m, "cement", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FLOOR - .01, cut=2., tint="#d9d0bd")
    floor(m, "cement", [(-13.7, -9.17), (13.7, -9.17), (13.7, BACK), (-13.7, BACK)], FLOOR - .01, cut=2., tint="#d9d0bd")
    for x0, y0, x1, y1, run in ((-13.5, FRONT, 13.5, 8.62, "x"), (HALF, BACK, 13.5, FRONT, "y"), (-13.5, BACK, -HALF, FRONT, "y")):
        arcades.boarded(m, x0, y0, x1, y1, FLOOR + .03, DECK, .17, "gloss", run, True)
    sweep(m, "gloss", [(.02, -.06), (.053, -.06), (.053, .034), (-.1, .034)], [(13.45, BACK, FLOOR), (13.45, 8.6, FLOOR), (-13.45, 8.6, FLOOR), (-13.45, BACK, FLOOR)], ring_closed=False, caps="all", cut=3., tint=WHITE)


def wall(m, a, b, things=(), high=CEIL + .1, tint=LEMON, age=.35, gone=()):
    """Lapped boards from a to b, left to right from outside, with what stands in them: (along, up, window or door)."""
    wide = math.dist(a, b)
    with m.along(a, b):
        walls.siding(m, walls.slab(wide, high - LOW, LOW), [u.hole(x, FLOOR + up) for x, up, u in things] + list(gone), tint, .17, .022, age=age, cut=2.)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        box(m, "gloss", (0, -.045, FLOOR), (wide, -.02, FLOOR + .2), bevel=.006, hide="f", tint=WHITE) if not any(up < .2 for _, up, _ in things) else None
        for x, side in ((0, 1), (wide, -1)):
            walls.corner(m, x, LOW, high, .13, .026 if side > 0 else .023, WHITE, side=side)


def tall(room="dining", **how):
    """A French window of two leaves with green louvred shutters folded back."""
    return Window(1.3, 2.5, style="casement", panes=(2, 4), trim=WHITE, shutters="louvre", shade=GREEN, room=room, pitch=.07, plain=True, age=.2, **how)


def _house(m):
    """Four walls: doors and French windows to the veranda, the glass of the trophy room, a plain back with the kitchen behind it."""
    small = dict(trim=WHITE, pitch=.07, plain=True, shade=GREEN)
    door = Door(1.9, 2.3, "glass", GREEN, double=True, transom=.4, lining=.2, step=False, room="lobby")
    x, w, h = TROPHY
    front = [(HALF - 8.3, .04, tall()), (HALF - 5.55, .04, tall("drapes")), (HALF - 2.8, .04, tall("cigars")), (HALF, .03, door), (HALF - x, .32, Glass(w, h, trim=WHITE)), (HALF + 9., .04, tall("gap"))]
    wall(m, (HALF, FRONT), (-HALF, FRONT), front)
    side = [(2.2, .9, Window(1.1, 1.5, shutters="louvre", room="kitchen", **small)), (5.6, .04, tall("drapes")), (8.3, .04, tall()), (11., .04, tall("sheer"))]
    wall(m, (HALF, BACK), (HALF, FRONT), side)
    wall(m, (-HALF, FRONT), (-HALF, BACK), [(2.2, .04, tall("cigars")), (6.5, .04, tall("halfblind")), (10.6, .9, Window(1.1, 1.5, shutters="louvre", room="office", **small))])
    back = [(1.9, 1., Window(1.1, 1.4, shutters="bahama", room="office", **small)), (4.6, 1., Window(1.1, 1.4, shutters="bahama", room="sheer", **small)), (7.1, 1.7, Window(.6, .6, style="jalousie", room="dark", **small)), (18.6, 1., Window(1.1, 1.4, shutters="bahama", room="kitchen", **small))]
    wall(m, (-HALF, BACK), (HALF, BACK), back, high=4.3, gone=[(10.05, .4, 16.45, 2.9)])
    trophies(m, TROPHY)


def _wing(m):
    """The pro shop: a shop window and a glass door under a striped awning, and top-hung shutters on the sea side."""
    a, b, c, d = (-14.5, 2.5), (-20.3, 2.5), (-20.3, BACK), (-14.5, BACK)
    bahama = dict(trim=WHITE, pitch=.07, plain=True, shade=GREEN, shutters="bahama", room="shop")
    show = Window(2.9, 2.0, style="fixed", panes=(3, 1), trim=WHITE, room="shop", plain=True, age=.1)
    door = Door(1.05, 2.25, "glass", GREEN, step=False, room="shop", lining=.2)
    wall(m, a, b, [(1.95, .5, show), (4.75, .02, door)], 3.3, "#f4f0e2")
    wall(m, b, c, [(2.2, .95, Window(1.1, 1.5, **bahama)), (5.25, .95, Window(1.1, 1.5, **bahama)), (8.3, .95, Window(1.1, 1.5, **bahama))], 3.3, "#f4f0e2")
    wall(m, c, d, [(2.9, 1.2, Window(1.5, 1.1, **bahama))], 3.3, "#f4f0e2")
    wall(m, d, a, [(3., .02, Door(.95, 2.15, "louvre", GREEN, step=False, plain=True))], 3.3, "#f4f0e2")
    with m.along(a, b):
        windows.awning(m, 3.5, 1.05, .5, GREEN, WHITE, .29, .2, .03, 1.95, 3.0, -.03)
        with m.at(4.75, -.03, 3.0):
            box(m, "gloss", (-.72, -.05, -.17), (.72, 0, .17), bevel=.01, hide="f", tint=GREEN)
            letters.flat(m, "gloss", [(CREAM, letters.lay("PRO SHOP", "slab", .2, fit=1.24))], y=-.053)
    with m.along(b, c), m.at(3.75, -.04, 2.05):                             # what the trade wind side says to those who come along the beach
        box(m, "paint", (-.52, -.03, -.3), (.52, .01, .3), bevel=.006, hide="f", tint=CREAM)
        letters.flat(m, "gloss", [(GREEN, letters.lay("shoes|optional", "hand", .2, fit=.9))], y=-.033)


# the verandas ------------------------------------------------------------------------------------------------------------------

def pillar(m, x, y, top=CEIL - .3, w=.19):
    """A square timber post on a block of coral rock, with a moulded cap and a collar. 130 triangles."""
    box(m, "coral", (x - .19, y - .19, FLOOR), (x + .19, y + .19, FLOOR + .62), bevel=.02, hide="b", tint="#eee4cd")
    box(m, "gloss", (x - .22, y - .22, FLOOR + .62), (x + .22, y + .22, FLOOR + .7), bevel=.012, tint=WHITE)
    box(m, "gloss", (x - w / 2, y - w / 2, FLOOR + .7), (x + w / 2, y + w / 2, top), bevel=.014, hide="tb", tint=WHITE, cut=3.)
    for z, out, h in ((top - .52, .025, .04), (top - .08, .05, .08)):
        box(m, "gloss", (x - w / 2 - out, y - w / 2 - out, z), (x + w / 2 + out, y + w / 2 + out, z + h), bevel=.01, tint=WHITE)


def rail(m, a, b, high=.9):
    """Boards sawn to a waist between two rails, as on the old galleries, every board with its edges. 200 triangles a metre."""
    a, b = np.array([*a, FLOOR + .03]), np.array([*b, FLOOR + .03])
    for z, w, t in ((high, .09, .05), (.1, .05, .06)):
        beam(m, "gloss", a + (0, 0, z), b + (0, 0, z), w, t, bevel=.008, cut=3., tint=WHITE)
    n = max(1, round(math.dist(a, b) / .18))
    half = [(.065, .12), (.028, .33), (.062, .48), (.028, .64), (.065, .88)]
    porch.cut_boards(m, [a + (b - a) * (k + .5) / n for k in range(n)], b - a, half, WHITE, .02)


def _veranda(m):
    """Posts, the beam on them, sawn boards between, rails in every other bay, and a pale blue ceiling."""
    line = [SIDE, *POSTS[::-1], *(-x for x in (*POSTS, SIDE))]
    for x in line:
        pillar(m, x, EDGE)
    down = [EDGE, 5.15, 2., -1.2, -4.4, -7.8]
    for s, y in itertools.product((1, -1), down[1:]):
        pillar(m, s * SIDE, y)
    beams = [(SIDE, down[-1]), (SIDE, EDGE), (-SIDE, EDGE), (-SIDE, down[-1])]
    sweep(m, "gloss", [(-.09, CEIL), (-.09, CEIL - .3), (.09, CEIL - .3), (.09, CEIL - .1), (.12, CEIL - .08), (.12, CEIL)], [(*p, 0) for p in beams], ring_closed=False, caps="all", cut=3., tint=WHITE)
    for a, b in zip(line, line[1:]):
        porch_more.arch(m, (a - .09, EDGE), (b + .09, EDGE), CEIL - .3, .34, "flat", WHITE, reach=.62)
    for a, b in ((1, 2), (7, 8)):
        rail(m, (line[a] - .2, EDGE), (line[b] + .2, EDGE))
    for s in (1, -1):
        _flank(m, s, down)
    for ring in ((-13.76, FRONT, 13.76, 8.91), (HALF, BACK - .59, 13.76, FRONT), (-13.76, BACK - .59, -HALF, FRONT)):
        porch_more.ceiling(m, ring, CEIL, .5, .05, "haint", trim=WHITE)


def _flank(m, s, down):
    """The veranda along one side of the house: a sawn board in every bay and a rail in all but those one walks out through."""
    for a, b in zip(down, down[1:]):
        p, q = ((s * SIDE, v) for v in ((b + .09, a - .09) if s > 0 else (a - .09, b + .09)))
        porch_more.arch(m, p, q, CEIL - .3, .34, "flat", WHITE, reach=.62)
        if (a, s) != (2., -1) and a != -1.2:
            rail(m, (p[0], p[1] + .11 * s), (q[0], q[1] - .11 * s))


def _portico(m):
    """Two posts more on either side before the way in, the name on the beam, and a half sun in the gable over it."""
    for s in (1, -1):
        for x, y in ((2.35, 10.5), (1.85, 10.5), (2.35, 9.95)):
            pillar(m, s * x, y, w=.16)
    outline = [(-.1, CEIL), (-.1, CEIL - .3), (.1, CEIL - .3), (.1, CEIL)]
    sweep(m, "gloss", outline, [(2.35, EDGE, 0), (2.35, 10.5, 0), (-2.35, 10.5, 0), (-2.35, EDGE, 0)], ring_closed=False, caps="all", cut=3., tint=WHITE)
    porch_more.ceiling(m, (-2.96, 8.9, 2.96, 10.62), CEIL + .002, .5, .05, "haint", trim=WHITE)
    porch_more.arch(m, (1.75, 10.5), (-1.75, 10.5), CEIL - .3, .42, "round", WHITE)
    for s in (1, -1):                                                       # from the ceiling up to the roof on either side
        m.quads("gloss", [[(s * 2.95, 8.8, 3.39), (s * 2.95, 10.625, 3.39), (s * 2.95, 10.625, 3.7), (s * 2.95, 8.8, 3.7)][::s]], tint=WHITE)
    with m.along((2.9, 10.62), (-2.9, 10.62)):
        box(m, "gloss", (.28, -.06, 3.16), (5.52, .02, 3.72), bevel=.012, tint=GREEN)
        box(m, "gloss", (.22, -.075, 3.72), (5.58, .02, 3.78), bevel=.01, tint=WHITE), box(m, "gloss", (.22, -.075, 3.1), (5.58, .02, 3.16), bevel=.01, tint=WHITE)
        with m.at(2.9, -.06, 3.44):
            letters.raised(m, "gloss", letters.lay("PALM GROVE", "slab", .36, fit=4.5), .035, 0, "#f6e9c4")
        m.put("paint", [(.08, -.01, 3.78), (5.72, -.01, 3.78), (2.9, -.01, 5.59)], [[0, 1, 2]], tint="#fdf0c4")
        m.put("gloss", [(-.06, -.005, 3.39), (5.86, -.005, 3.39), (5.86, -.005, 3.69), (5.7, -.005, 3.79), (.1, -.005, 3.79), (-.06, -.005, 3.69)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]], tint=WHITE)
        with m.at(2.9, -.01, 3.8):
            _sun(m)


def _sun(m):
    """Sawn rays over a half disc, the club's two words round it."""
    a = np.linspace(0, math.pi, 13)
    half = np.column_stack([.5 * np.cos(a), .5 * np.sin(a)])
    letters.flat(m, "gloss", [(GREEN, [[half]])], y=-.03)
    sweep(m, "gloss", [(.05, 0), (.05, .035), (0, .035), (0, 0)], [(x * 1.02, 0, z * 1.02) for x, z in half], up=(0, -1, 0), caps=False, tint=WHITE)
    for t, r in zip(np.radians((12, 31, 52, 71, 90, 109, 128, 149, 168)), (1.9, 1.35, 1.05, .98, 1.18, .98, 1.05, 1.35, 1.9)):
        beam(m, "gloss", (.58 * math.cos(t), -.028, .58 * math.sin(t)), (r * math.cos(t), -.028, r * math.sin(t)), .07, .035, up=(0, -1, 0), bevel=0, hide="", tint=WHITE)
    with m.at(0, -.034, .2):
        letters.flat(m, "gloss", [("#f6e9c4", letters.lay("GOLF|CLUB", "slab", .15))], y=0)


def _lights(m):
    """Lamps that are lit: one in the portico, two along the veranda, one over the shop door; the others only glow."""
    lamps.spanish_lantern(m, 0, 9.5, CEIL, .55, 1.15, tint=GREEN, plain=True)
    for x, on in ((6.25, True), (-6.25, True), (11.8, False), (-11.8, False)):
        lamps.ceiling_fan(m, x, 6.7, CEIL, .3, .68, 5, WHITE, light=True, plain=True, lights=on)
    for s, y in ((1, .4), (-1, .4)):
        lamps.globe(m, s * 11.85, y, CEIL - .45, .14, 0, .45, lights=s > 0)
    with m.along((2.9, 10.62), (-2.9, 10.62)):
        for x in (1.35, 4.45):
            lamps.gooseneck(m, x, -.02, 4.38, .5, .15, GREEN, plain=True)
    with m.along((-14.5, 2.5), (-20.3, 2.5)):
        lamps.bulkhead(m, 3.85, -.03, 2.25, .11, GREEN, plain=True)
