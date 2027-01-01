"""What one sees through the open front of the Haggerty mansion: a long panelled bar under green lamps, the old staircase in the hall, a few tables, and the
window to the kitchen, which is always lit.

The room stands in the frame of its own back wall: x from the house's +x end to the other, z up from the floor, and -y into the room.
"""
import math

import numpy as np

from parts import fittings, props, rooms, shopfront, signs_more
from parts.mouldings import blocks
from parts.walls import slab
from shop.solids import beam, box, floor, lathe, panel, rod

from .lm_houses1_haggerty_porch import AXIS, FLOOR, FRONT, MIDDLES, WHITE, X0, X1
from .lm_houses1_queen_porch import decking
from .lm_houses1_things import cheap

WIDE, DEEP, HIGH = X1 - X0 - .4, 4.05, 2.96
WALLS, DADO, OAK, GREEN = "#d6c8a2", "#8fa39b", "#b98e66", "#47685a"
SKIN = {WALLS: "smooth", DADO: "paint"}                          # plaster above, boards below
HATCH = (.55, 1.06, 2.05, 1.78)                                 # the window to the kitchen
WELL = (2.72, -1., 5.24, 0.)                                     # where the stair goes up through the ceiling: x0, y0, x1, y1


def bar(m):
    back = FRONT - .17 - DEEP
    with m.along((X1 - .2, back), (X0 + .2, back), FLOOR):
        room(m)
        front_wall(m)
        counter(m, 6.9, 11.2)
        stairs(m, 6.25)
        kitchen_window(m)
        table(m, 1.2, -2.5, 0, (30, 200))
        table(m, 3.45, -2.75, 0, (80, 320))
        for x in (2.4, 9.2):
            rooms.fan(m, x, -2.4, HIGH - .42, .62, m.rnd(0, 60), .42)


def room(m):
    """Cream walls over a green dado, a board floor, a white ceiling."""
    for a, b in (((0, 0), (WIDE, 0)), ((0, -DEEP), (0, 0)), ((WIDE, 0), (WIDE, -DEEP))):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, "smooth", slab(long, HIGH - .97, .97), [HATCH] if b == (WIDE, 0) else (), cut=1.4, tint=WALLS)
            panel(m, "paint", slab(long, .97), cut=1.4, tint=DADO)
            x = np.arange(.1, long - .05, .34)
            blocks(m, "gloss", np.stack([x, 0 * x - .012, 0 * x + .16], -1), np.stack([x + .05, 0 * x, 0 * x + .97], -1), "klr", DADO)
            for z, high, out in ((.97, .07, .04), (0, .16, .025), (HIGH - .12, .12, .07)):
                box(m, "gloss", (0, -out, z), (long, 0, z + high), bevel=0, cut=3., hide="f", tint=WHITE)
    edge = [(0, -DEEP), (WIDE, -DEEP), (WIDE, 0), (0, 0)]
    decking(m, edge, 0, .135, OAK)
    floor(m, "paint", edge, HIGH, [WELL], cut=2., flip=True, tint="#e6e2d4")
    _well(m)


def _well(m, high=.95):
    """The opening in the ceiling over the stair, with a white board round it, and as much of the landing as one sees from below."""
    x0, y0, x1, y1 = WELL
    a, b = HIGH, HIGH + high
    m.quads("smooth", [[(x0, y1, a), (x1, y1, a), (x1, y1, b), (x0, y1, b)], [(x0, y0, a), (x0, y1, a), (x0, y1, b), (x0, y0, b)],
                       [(x1, y1, a), (x1, y0, a), (x1, y0, b), (x1, y1, b)], [(x1, y0, a), (x0, y0, a), (x0, y0, b), (x1, y0, b)],
                       [(x0, y1, b), (x1, y1, b), (x1, y0, b), (x0, y0, b)]], tint="#a79c80")
    blocks(m, "gloss", [(x0 - .07, y0 - .07, a - .025), (x0 - .07, y0, a - .025), (x1, y0, a - .025)], [(x1 + .07, y0, a), (x0, y1, a), (x1 + .07, y1, a)], "klrfb", WHITE)


def front_wall(m, half=.83, high=2.72):
    """The same wall paint on the inner side of the front, between its five openings, and white boards round each of them."""
    with m.at(WIDE / 2, -DEEP, 0, turn=180):
        at = [x - AXIS for x in MIDDLES[::-1]]
        ends = [-WIDE / 2, *(v for x in at for v in (x - half, x + half)), WIDE / 2]
        sheet = lambda a, b, z0, z1, paint: m.quads(SKIN[paint], [[(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)]], tint=paint)
        for a, b in zip(ends[::2], ends[1::2]):
            sheet(a, b, 0, .97, DADO), sheet(a, b, .97, high, WALLS)
        sheet(-WIDE / 2, WIDE / 2, high, HIGH, WALLS)
        lo = [v for x in at for v in ((x - half - .1, -.03, 0), (x + half, -.03, 0), (x - half - .13, -.04, high))]
        hi = [v for x in at for v in ((x - half, 0, high), (x + half + .1, 0, high), (x + half + .13, 0, high + .12))]
        blocks(m, "gloss", lo, hi, "klrtb", WHITE)


# the bar --------------------------------------------------------------------------------------------------------

def counter(m, a, b):
    """The bar with three stools before it, taps, lamps with green shades, and behind it the shelves, lit from below."""
    shopfront.counter(m, ((a, -1.36), (b, -1.36)), 1.06, .5, "panel", GREEN, "varnish", stock=False)
    counter_back(m, a, b, -1.36)
    for x in np.linspace(a + .6, b - .9, 3):
        rooms.stool(m, x + m.rnd(-.1, .1), -1.9, .76, "wood")
    for x in np.linspace(a + .6, b - .6, 3):
        rooms.pendant(m, x, -1.5, 1.92, HIGH - 2.08, .16, GREEN, seg=10)
    for k in range(3):
        x = a + 1.9 + .13 * k
        rod(m, "chrome", (x, -1.2, 1.06), (x, -1.2, 1.36), .022, 7, tint="silver")
        rod(m, "gloss", (x, -1.24, 1.36), (x, -1.26, 1.56), .017, 6, tint=("red", "gold", "green")[k])
    box(m, "gloss", (a + .1, -.42, 0), (b - .1, 0, .9), bevel=.006, hide="bf", tint=GREEN)
    box(m, "varnish", (a + .06, -.46, .9), (b - .06, 0, .945), bevel=.006, hide="f")
    for z in (1.34, 1.76):
        box(m, "varnish", (a + .2, -.26, z), (b - .2, 0, z + .03), bevel=0, hide="f")
        box(m, "lamp", (a + .25, -.05, z - .022), (b - .25, -.02, z), bevel=0, hide="tf")
    for z, gone in ((1.37, .35), (1.79, .5)):
        rooms.row(m, a + .3, b - .3, -.13, z, ("bottle", "bottle", "jar"), .3, 5, gone)
    for x in (a + .15, b - .15):
        box(m, "gloss", (x - .07, -.3, .945), (x + .07, 0, 2.3), bevel=.006, hide="bf", tint=GREEN)
    box(m, "gloss", (a, -.36, 2.3), (b, 0, 2.48), bevel=.012, hide="f", tint=GREEN)
    signs_more.notice(m, "bar_menu", a - .5, 1.62, .46, "frame")


def counter_back(m, a, b, y, high=1.):
    """The barman's side of a counter in one sheet, over the part's own, where the backs of two mouldings lie in the plane of the boards and flicker."""
    m.quads("ply", [[(b, y + .034, 0), (a, y + .034, 0), (a, y + .034, high), (b, y + .034, high)]])


def stairs(m, foot, n=14, going=.25, riser=.205, wide=.95):
    """The flight to the rooms upstairs, rising to the left along the back wall and out through the ceiling, with a thin oak rail and a cupboard under it."""
    for k in range(n):
        right, top = foot - k * going, (k + 1) * riser
        box(m, "gloss", (right - going, -wide, 0), (right, 0, top - .035), bevel=0, hide="btfl" if k < n - 1 else "btf", tint=WHITE, vary=0)
        box(m, "bare", (right - going - .01, -wide - .03, top - .035), (right + .025, 0, top), bevel=0, hide="f", tint=OAK)
    x = foot - (np.arange(2 * n) + .6) * going / 2
    z = np.repeat(np.arange(1, n + 1) * riser, 2)
    top = np.minimum(z + .7 + riser * np.tile((.2, .7), n), HIGH + .8)          # into the rail, not through it
    blocks(m, "gloss", np.stack([x - .013, 0 * x - wide + .02, z], -1), np.stack([x + .013, 0 * x - wide + .046, top], -1), "klrf", WHITE)
    lift = np.array([0, -wide + .033, .86])
    beam(m, "varnish", lift + (foot + .06, 0, 0), lift + (foot - 2.95, 0, 2.95 / going * riser), .06, .05, bevel=.01)
    box(m, "varnish", (foot - .01, -wide - .02, 0), (foot + .11, -wide + .1, 1.12), bevel=.01, hide="b")
    lathe(m, "varnish", [(.02, 0), (.055, .04), (.055, .08), (0, .125)], foot + .05, -wide + .04, 1.12, 8, limit=70)
    _cupboard(m, foot - n * going + .28, -wide)
    line = fittings.hang((foot + .05, -wide + .04, .92), (foot + .05, -.01, .92), .1, 8)     # a rope for those who think the rooms are open
    for p, q in zip(line, line[1:]):
        rod(m, "rope", p, q, .011, 5, end="none", tint="#a8443c")


def _cupboard(m, x, y, w=.66, high=1.72):
    """The door of the cupboard under the stair, where the brooms live, and two panels beside it that grow lower with the steps."""
    frame_ = [(x - .07, 0, x, high + .07), (x + w, 0, x + w + .07, high + .07), (x, high, x + w, high + .07), (x + .1, .18, x + .13, .78), (x + w - .13, .18, x + w - .1, .78),
              (x + .1, .78, x + w - .1, .81), (x + .1, .15, x + w - .1, .18), (x + .1, .95, x + .13, 1.55), (x + w - .13, .95, x + w - .1, 1.55), (x + .1, 1.55, x + w - .1, 1.58),
              (x + .1, .92, x + w - .1, .95)]
    for a, top in ((x + w + .22, 1.3), (x + w + 1., .72)):
        b = a + .58
        frame_ += [(a, .18, a + .03, top), (b - .03, .18, b, top), (a, top, b, top + .03), (a, .15, b, .18)]
    blocks(m, "gloss", [(p[0], y - .018, p[1]) for p in frame_], [(p[2], y, p[3]) for p in frame_], "klrtb", "#f0eee6")
    lathe(m, "brass", [(0, -.02), (.02, -.012), (.02, .008), (0, .016)], x + w - .05, y - .03, .98, 7, limit=70, tint="gold")


def kitchen_window(m):
    """A hatch into white light: plates waiting under the lamp, and the slips nobody can read."""
    x0, z0, x1, z1 = HATCH
    m.quads("smooth", [[(x0, .55, z0), (x1, .55, z0), (x1, .55, z1), (x0, .55, z1)], [(x0, 0, z0), (x0, .55, z0), (x0, .55, z1), (x0, 0, z1)],
                       [(x1, .55, z0), (x1, 0, z0), (x1, 0, z1), (x1, .55, z1)], [(x0, .55, z1), (x1, .55, z1), (x1, 0, z1), (x0, 0, z1)]], tint="#eeeadd")
    box(m, "steel", (x0 - .06, -.16, z0 - .04), (x1 + .06, .55, z0), bevel=.004, tint="silver")
    box(m, "lamp", (x0 + .1, .3, z1 - .05), (x1 - .1, .36, z1 - .01), bevel=0)
    for x0_, x1_, a, b in ((x0 - .08, x0, z0, z1 + .08), (x1, x1 + .08, z0, z1 + .08), (x0, x1, z1, z1 + .08)):
        box(m, "gloss", (x0_, -.03, a), (x1_, 0, b), bevel=0, hide="f", tint=WHITE)
    for k in range(3):
        _plate(m, x0 + .3 + .42 * k, -.02, z0)
    for x in np.linspace(x0 + .2, x1 - .3, 5):
        m.quads("paint", [[(x, -.032, z1 - .2), (x + .09, -.032, z1 - .2), (x + .09, -.032, z1), (x, -.032, z1)]], tint="#f0ead6")


# tables ---------------------------------------------------------------------------------------------------------

def table(m, x, y, z=0., round_=(20, 140, 260), chair="#e4e1d8", laid=True):
    """A café table with white chairs pushed back from it at the angles round_, and what the last guests left on it."""
    cheap(m, "table_cafe", x, y, z + .004, m.rnd(0, 90))
    for a in round_:
        a, far = math.radians(a + m.rnd(-9, 9)), m.rnd(.56, .72)
        turn = math.degrees(math.atan2(math.cos(a), -math.sin(a)))
        cheap(m, "chair_white", x + far * math.cos(a), y + far * math.sin(a), z + .004, turn + m.rnd(-14, 14), chair)
    if laid:
        top = z + props.top("table_cafe")
        for a in round_[:2]:
            a = math.radians(a)
            _plate(m, x + .2 * math.cos(a), y + .2 * math.sin(a), top)
            _glass(m, x + .2 * math.cos(a + .9), y + .2 * math.sin(a + .9), top)
        lathe(m, "plastic", [(.026, 0), (.028, .1), (.01, .14), (0, .17)], x, y, top, 6, limit=60, tint=m.pick(("red", "mustard")))


def _plate(m, x, y, z):
    lathe(m, "gloss", [(.055, .002), (.115, .017), (.065, .008), (0, .008)], x, y, z, 14, limit=80, tint="#efece2")


def _glass(m, x, y, z):
    lathe(m, "bottleglass", [(.026, 0), (.034, .12), (.03, .12), (0, .085)], x, y, z, 7, limit=60, tint=m.pick(("#d9e6e2", "#e0b25e", "#9fc4a4")))
