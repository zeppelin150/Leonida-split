"""Where the sea comes into Hacienda Tapia's moat: a footbridge, under it an iron grate, and the gear that lifts it."""
import numpy as np

from parts import docks, gardens, mouldings, screens, signs, wear
from shop.mesh import Model
from shop.solids import beam, box, lathe, panel, rod, tube

from .hacienda_plan import IRON, PALE, PLASTER
from .tapia_moat_bridge import lantern_pier
from .tapia_moat_wall import WATER

NEAR, FAR, MID, GAP, SIDE = 82., 85.6, 83.8, 4., 5.9
RUST = "#f6d3bb"


def channel(m, north):
    """Everything in the channel but its walls. The sea is at +y."""
    grate(m)
    deck(m)
    for x in (-2.1, 2.1):
        gear(m, x)
    for x in (-1, 1):
        lantern_pier(m, x * (GAP + 1.2), 86.4, 0, 1.4, 2.6, 1.3)
    words = (("NO NADAR", "stencil", "red", 0, .09, 1.15, .2), ("ELLOS SÍ", "stencil", "navy", 0, -.13, .8, .15)) if north else (("PROPIEDAD", "stencil", "red", 0, .09, 1.15, .17), ("PRIVADA", "stencil", "red", 0, -.12, .95, .17))
    with m.along((3., FAR + .012), (-3., FAR + .012)), m.at(3., 0, .53):
        signs.lettered(m, words, 1.35, .58, tint="cream", rim="red", age=.35, back=True)


def grate(m):
    """Twenty-five bars as thick as a wrist across the whole of it, pointed at the foot, with four ties. Nothing longer than a hand gets through."""
    bar = Model("bar", 4)
    box(bar, "rust", (-.05, -.05, -6.6), (.05, .05, -.5), bevel=0, cut=1.6, hide="tb", tint=RUST)
    bar.put("rust", [(-.05, -.05, -6.6), (.05, -.05, -6.6), (.05, .05, -6.6), (-.05, .05, -6.6), (0, 0, -6.95)], [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], tint=RUST)
    x = -GAP + .16 + np.arange(25) * (GAP * 2 - .32) / 24
    with docks.weedy(m, WATER, .6):
        m.place(bar, [(v, MID, 0) for v in x], vary=.12)
        for z in (-5.6, -4., -2.55, -1.2):
            box(m, "rust", (-GAP, MID - .09, z), (GAP, MID + .09, z + .14), bevel=0, cut=1.2, hide="lr", tint=RUST)
        for s in (-1, 1):                                                     # the slots it slides in
            for y in (-.24, .12):
                box(m, "stone", (min(s * GAP, s * (GAP - .14)), MID + y, -7), (max(s * GAP, s * (GAP - .14)), MID + y + .12, -.5), bevel=.02, hide="b", tint=PALE)
    spots = np.stack([m.dice.choice(x, 26), np.full(26, MID) + m.dice.choice((-.06, .06), 26), m.dice.uniform(-2.75, -2.3, 26)], -1)
    gardens.seaweed(m, spots, np.column_stack([m.dice.normal(0, .3, 26), np.sign(spots[:, 1] - MID), np.zeros(26)]), .55, "wrack", .15, plain=True)
    caught(m)


def caught(m):
    """What the tide has pushed against it: a board, a fender, and half an oar."""
    with m.at(1.4, MID + .22, WATER + .04, turn=8):
        box(m, "dock", (-.9, -.09, -.05), (.75, .09, .0), bevel=.004)
    with m.at(-2.3, MID + .24, WATER + .02, lean=86):
        lathe(m, "plastic", [(0, -.35), (.08, -.33), (.12, -.25), (.12, .25), (.08, .33), (0, .35)], seg=10, tint="#d8642a")
    with m.at(-1., MID + .17, WATER + .05, turn=-4, lean=62):
        rod(m, "bare", (0, 0, -.5), (0, 0, .75), .022, 6)
        box(m, "bare", (-.075, -.012, -.95), (.075, .012, -.45), bevel=.004)


def deck(m):
    """Slabs of stone from wall to wall on a flat beam, between two low parapets."""
    box(m, "stone", (-GAP, NEAR, -.5), (GAP, FAR, .1), bevel=.03, hide="t", cut=2., tint=PALE)
    xs, ys = np.linspace(-SIDE, SIDE, 9), (NEAR + .03, MID, FAR - .03)
    for p, q in zip(xs, xs[1:]):
        for c, d in zip(ys, ys[1:]):
            m.quads("stone", [[(p, c, .1), (q, c, .1), (q, d, .1), (p, d, .1)]], tint=PALE, vary=.07)
    for a, b in (((-SIDE, NEAR), (SIDE, NEAR)), ((SIDE, FAR), (-SIDE, FAR))):
        with m.along(a, b):
            _parapet(m, 2 * SIDE)
            wear.band(m, "streaks", 1.9, 2 * SIDE - 1.9, -.05, .45, .8)


def _parapet(m, long, thick=.25, high=.85):
    """In the middle, over the water, an iron rail instead of the wall, so that one can see down."""
    for p, q in ((0, 3.6), (long - 3.6, long)):
        for y, flip in ((0, False), (thick, True)):
            panel(m, "stucco", [(p, .1), (q, .1), (q, high), (p, high)], (), y, 1.4, flip, tint=PLASTER)
        m.quads("stucco", [[(p, thick, .1), (p, 0, .1), (p, 0, high), (p, thick, high)], [(q, 0, .1), (q, thick, .1), (q, thick, high), (q, 0, high)]], tint=PLASTER)
        with m.at(0, thick / 2, 0):
            mouldings.coping(m, [(p, 0), (q, 0)], high, thick + .1, .1, "flat", stone=1.2, tint=PALE)
    mouldings.moulding(m, (0, long), "string", -.07, .19, .08, tint=PALE, joint=1.6)
    with m.at(3.6, thick / 2, .1):
        screens.railing(m, long - 7.2, .82, style="plain", gap=.15, tint=IRON, posts=False)


def gear(m, x):
    """A toothed bar that comes up through the deck beside a cast pillar with a hand wheel. Two men and a quarter of an hour."""
    with m.at(x, MID, .1):
        lathe(m, "steel", [(.24, 0), (.24, .05), (.15, .09), (.11, .2), (.1, .7), (.17, .76), (.17, 1.02), (.1, 1.06), (0, 1.06)], seg=10, limit=45, tint="bottle")
        beam(m, "rust", (.2, 0, -.6), (.2, 0, 1.75), .09, .07, bevel=.006, tint=RUST)
        for k in range(13):
            box(m, "rust", (.115, -.03, .2 + .115 * k), (.156, .03, .25 + .115 * k), bevel=0, hide="r", tint=RUST)
        rod(m, "steel", (0, -.34, .89), (0, .2, .89), .03, 8, tint="#8b8f8d")
        a = np.linspace(0, 2 * np.pi, 15)
        tube(m, "steel", [(.34 * np.cos(t), -.34, .89 + .34 * np.sin(t)) for t in a], .02, 5, end="none", tint="red")
        for t in (.3, .3 + 2.09, .3 + 4.19):
            rod(m, "steel", (0, -.34, .89), (.34 * np.cos(t), -.34, .89 + .34 * np.sin(t)), .015, 5, end="none", tint="red")
