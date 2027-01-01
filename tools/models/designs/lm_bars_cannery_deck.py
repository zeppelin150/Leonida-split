"""The deck of the Turtle Cannery, the two pens in it with the sea and the turtles, the rooms behind its open doors, and everything that lies about on the dock."""
import math

import numpy as np

from parts import birds, docks, lamps, marine_more, porch, props, signs, signs_more
from parts.cloth import netting
from parts.fittings import hang
from parts.porch import lattice, steps
from parts.porch_more import ramp
from parts.shopfront import counter
from parts.wear import stain
from shop import letters as writing
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from . import lm_bars_bits as bits
from . import lm_bars_cannery_things as things
from .lm_bars_bits import sized
from .lm_bars_cannery import DARK, DECK, EDGE, GREEN, HALL, LONG, LOW, PENS, PORCH, SILVER, WATER

STREET = 8.1


def decks(m):
    """Planks round the pens, before the long shed and under the porch, each grey in its own way, on joists and piles."""
    (ax0, ay0, ax1, ay1), (bx0, _, bx1, _) = PENS
    x0, x1, back = LONG[0], HALL[0] - .05, LONG[3]
    run(m, x0, x1, back, ay0), run(m, x0, x1, ay1, EDGE)
    for a, b in ((x0, ax0), (ax1, bx0), (bx1, x1)):
        run(m, a, b, ay0, ay1)
    run(m, HALL[0] - .05, HALL[2] + .2, HALL[3], PORCH + .2)
    front(m, x0, x1, EDGE), front(m, HALL[0] - .05, HALL[2] + .2, PORCH + .2)
    for a, b, c, d in ((x0, back, x0, EDGE), (HALL[2] + .2, HALL[3], HALL[2] + .2, PORCH + .2), (HALL[0] - .05, EDGE, HALL[0] - .05, PORCH + .2)):
        turned = (c, d, a, b) if a < 5 else (a, b, c, d)
        cheek(m, turned[:2], turned[2:])
    shadows(m)


def run(m, x0, x1, y0, y1, wide=.19):
    """Boards along y, or along x where the strip is narrow; one in thirty is new, one in fifty gone."""
    across = (y1 - y0) < (x1 - x0)
    a0, a1, b0, b1 = (x0, x1, y0, y1) if across else (y0, y1, x0, x1)
    n = max(1, round((a1 - a0) / wide))
    step = (a1 - a0) / n
    for k in range(n):
        if m.chance(.012) and n > 20:
            continue
        a, b, z = a0 + k * step + .004, a0 + (k + 1) * step - .004, DECK + m.rnd(-.004, .004)
        lo, hi = ((a, b0, z - .045), (b, b1, z)) if across else ((b0, a, z - .045), (b1, b, z))
        box(m, "dock", lo, hi, bevel=0, cut=2.2, hide="b", tint=m.pick(("white", "#f3efe6", "#e0dad0", "white", "#d5cfc4")), vary=.12)
    floor(m, "dark", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], DECK - .05, cut=3., tint="#3a342d")


def front(m, x0, x1, y):
    with m.along((x1, y), (x0, y)):
        _face(m, x1 - x0)


def cheek(m, a, b):
    with m.along(a, b):
        _face(m, math.dist(a, b))


def _face(m, long):
    """The edge of the deck: a beam, piles, and the dark under there."""
    beam(m, "bare", (0, .02, DECK - .158), (long, .02, DECK - .158), .2, .07, up=(0, -1, 0), bevel=.006, cut=2., tint=DARK)
    m.quads("dark", [[(.1, .12, -.6), (long - .1, .12, -.6), (long - .1, .12, DECK - .05), (.1, .12, DECK - .05)]], tint="#3a342d")
    for x in np.linspace(.2, long - .2, max(2, round(long / 1.9) + 1)):
        docks.pile(m, x, .05, -.6, DECK - .24, .12, water=.05, plain=True)


def shadows(m):
    """The dark under the deck where its edge leaves a gap: between the two sheds, beside the shop, and in the corners at the steps and at the fish house."""
    (x0, _, x1, y1), back, (left, right) = HALL, LONG[3], (LONG[0], LONG[2])
    alley = [(right - .17, back - .01), (right, back + .08), (x0, back + .08), (x0 + .17, back - .01)]
    spots = list(zip(alley, alley[1:])) + [((x1 - .17, y1 - .01), (x1 + .09, y1 + .11)), ((x0 + .08, EDGE + .11), (x0 - .16, EDGE - .13)), ((left + .12, back + .11), (left + .17, back - .01))]
    m.quads("dark", [[(*a, -.6), (*b, -.6), (*b, DECK - .05), (*a, DECK - .05)] for a, b in spots], tint="#3a342d")


# the pens ------------------------------------------------------------------------------------------------------------------

def pens(m):
    """Two pens: stakes driven side by side round each, a rail on top where elbows have been, green water, and the herd."""
    for k, (x0, y0, x1, y1) in enumerate(PENS):
        floor(m, "sand", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], LOW, cut=1., tint="#5f8a72")
        ring = [(x0, y1), (x1, y1), (x1, y0), (x0, y0)]                  # seen from inside the pen
        for a, b in zip(ring, ring[1:] + ring[:1]):
            stakes(m, a, b)
        herd(m, k, x0, y0, x1, y1)
        floor(m, "water", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], WATER, cut=.8, tint="#5fa08c")
        rails(m, x0, y0, x1, y1)
    for x, y in ((-9.9, 2.9), (-2.1, .1), (-8., .0)):
        stain(m, "mud", x, y, 1.6, 1.3, .6, LOW + .004, flat=True)


def stakes(m, a, b, gap=.22):
    """Mangrove stakes from the sea's floor to just above the deck, weed up to where the tide comes."""
    with m.along(a, b):
        long = math.dist(a, b)
        m.quads("dark", [[(-.08, .07, -.05), (long + .08, .07, -.05), (long + .08, .07, DECK - .05), (-.08, .07, DECK - .05)]], tint="#4b4438")
        for x in np.arange(gap / 2, long, gap):
            r, top = m.rnd(.07, .092), DECK + m.rnd(.02, .14)
            tint = m.pick(("#cfc8ba", "#b9b1a2", "#ded7ca"))
            lathe(m, "bare", [(r, LOW - .1), (r, WATER + .12), (r * .95, top - .01), (0, top)], x, .03, 0, 6, limit=70, upright=True, tint=tint)
            lathe(m, "gloss", [(r + .012, LOW), (r + .0011, WATER + m.rnd(.05, .16))], x, .03, 0, 6, tint=m.pick(("#3f4f34", "#4a5a3a", "#36432e")))


def rails(m, x0, y0, x1, y1, high=1.0):
    """Posts round a pen, a rail on top that was sea green when there was money for paint, a rope below it."""
    o = .14
    ring = [(x1 + o, y1 + o), (x0 - o, y1 + o), (x0 - o, y0 - o), (x1 + o, y0 - o), (x1 + o, y1 + o)]
    for a, b in zip(ring, ring[1:]):
        spots = bits.along(a, b, 1.75)
        for p in spots[:-1]:
            beam(m, "bare", (*p, DECK), (*p, DECK + high + .06), .1, .1, bevel=.01, tint=SILVER)
        beam(m, "paint", (*a, DECK + high), (*b, DECK + high), .14, .045, bevel=.006, cut=2., tint="#4f9a90")
        beam(m, "bare", (*a, DECK + .12), (*b, DECK + .12), .035, .09, bevel=0, cut=2.5, tint=DARK)
        for p, q in zip(spots, spots[1:]):
            tube(m, "rope", hang((*p, DECK + .62), (*q, DECK + .62), .07, 5), .018, 5, "none")


def herd(m, k, x0, y0, x1, y1):
    """Those who stayed on purpose. Horace has a pen to himself and two friends."""
    kit = [(.9, .8, .3, 20, .72), (3.1, 3.2, .3, 200, .8), (1.9, 3.6, .25, 120, .62), (4.1, 1.5, .28, -60, .7)] if k else [(2.7, 2.2, .24, 155, 1.35), (1.1, 3.7, .28, 10, .6), (4.2, .9, .28, 75, .66)]
    for u, v, z, t, s in kit:
        with m.at(x0 + u, y0 + v, WATER - .25 * s + .035, turn=t, size=s):
            things.turtle(m, seg=14, stroke=m.rnd(-16, 24))


# the rooms ---------------------------------------------------------------------------------------------------------------------

def rooms(m):
    """Behind the big door of the front shed a shop with a counter and a wall of soup; behind the other a bench, a cart and nets."""
    x0, _, x1, y1 = HALL
    front_ = y1 - .16
    door = (x1 - 5.3, DECK, x1 - 2.9, DECK + 2.3)
    a, b, back, top = x0 + .2, x1 - .2, -1.2, DECK + 2.7
    floor(m, "bare", [(a, back), (b, back), (b, front_ + .1), (a, front_ + .1)], DECK + .004, cut=1.3, tint=(2., 1.8, 1.5))
    bits.room(m, a, back, b, front_, DECK, top, "#8d7f6b", {"f": [door]}, stuff="bare", smoke=.6)
    floor(m, "dark", [(a, back), (b, back), (b, front_), (a, front_)], top, cut=2., flip=True, tint="#6a5d4c")
    for y in np.arange(back + .6, front_, 1.3):
        beam(m, "bare", (a, y, top - .1), (b, y, top - .1), .1, .18, bevel=.006, tint="#8d7f6b")
    shop(m, a, b, back, top), fish_house(m)


def shop(m, a, b, back, top):
    with m.at(0, 0, DECK):
        counter(m, ((b - 2.0, back + 1.4), (a + 1.6, back + 1.4)), 1.0, .6, "boards", GREEN, "varnish", trim="#1d4a33", rail=False)
        things.tins(m, 7.6, 8.9, back + 1.05, .9, 5), things.soup(m, 9.9, 2.9, 0, turn=170), things.soup(m, 6.3, 2.7, 0, turn=195)
        box(m, "steel", (7.0, back + .9, .9), (7.35, back + 1.2, 1.2), bevel=.01, tint="#a98a4a")
        props.prop(m, "rack", 5.0, 1.4, 0, turn=-80), props.prop(m, "barrel", 11.3, 2.0, 0), props.prop(m, "barrel", 11.4, 1.2, 0)
    with m.along((b, back), (a, back)):
        for z in (1.0, 1.5, 2.0):
            box(m, "ply", (1.4, -.26, DECK + z - .03), (6.4, 0, DECK + z), bevel=0, hide="f")
            things.tins(m, 1.5, 6.3, -.13, DECK + z, 1, .15)
        with m.at(3.9, -.06, DECK + 2.48):
            signs.lettered(m, [("NO TURTLES IN THIS SOUP SINCE 1971", "slab", "#ece2c0", 0, 0, 3.0, .13)], 3.4, .24, tint=GREEN, rim="#ece2c0", age=.3)
    for x, y in ((6.4, 3.0), (8.2, 3.3), (10., 1.6)):
        things.floats(m, x, y, top - .55)
    with m.at(8.2, 1.2, top - .75, turn=30, tip=8):
        with m.at(size=1.1):
            things.turtle(m, shell="#7a5a36", seam="#3a2616", skin="#8a7a5a", seg=20)
    for s in (-.3, .3):
        rod(m, "rope", (8.2 + s, 1.2 + s * .5, top - .55), (8.2 + s, 1.2 + s * .5, top), .006, 4, end="none")
    lamps.bulb(m, 8.2, 2.9, top - .6, .05, cord=.55), lamps.bulb(m, 7.2, .2, top - .5, .05, cord=.45)


def fish_house(m):
    x1, y1 = LONG[2], LONG[3]
    a, b, back, front_, top = x1 - 6.4, x1 - .2, y1 - 3.4, y1 - .16, DECK + 2.45
    door = (x1 - 4.55, DECK, x1 - 2.75, DECK + 2.15)
    floor(m, "bare", [(a, back), (b, back), (b, front_ + .1), (a, front_ + .1)], DECK + .004, cut=1.3, tint=(2., 1.8, 1.5))
    bits.room(m, a, back, b, front_, DECK, top, "#7f7261", {"f": [door]}, stuff="bare", smoke=.6)
    floor(m, "dark", [(a, back), (b, back), (b, front_), (a, front_)], top, cut=2., flip=True, tint="#5a4f42")
    with m.at(0, 0, DECK):
        box(m, "zinc", (x1 - 4.9, back + .5, .82), (x1 - 2.3, back + 1.2, .86), bevel=.004, tint="grey")
        for x in (x1 - 4.8, x1 - 2.4):
            for y in (back + .58, back + 1.12):
                beam(m, "bare", (x, y, 0), (x, y, .82), .08, .08, bevel=0, tint=DARK)
        props.prop(m, "handtruck", x1 - 1.6, back + .9, 0, turn=-30, light=True), props.prop(m, "crate_wood", x1 - 5.5, back + .6, 0, light=True), props.prop(m, "crate_wood", x1 - 5.45, back + .6, .36, turn=9, light=True), props.prop(m, "bucket", x1 - 3.0, back + .8, .86, light=True)
        things.tins(m, x1 - 4.7, x1 - 3.4, back + .85, .86, 3)
    things.floats(m, x1 - 4.3, back + 1.7, top - .5)
    lamps.bulb(m, x1 - 3.6, back + 1.7, top - .5, .05, cord=.45)


# the dock ------------------------------------------------------------------------------------------------------------------------

def dock(m):
    """Steps and a ramp from the street, crushed shell, an anchor, traps, a scale for turtles, and the chair of the man who sells the tickets."""
    m.still = True
    floor(m, "concrete", [(-13.2, EDGE - .05), (4.05, EDGE - .05), (4.05, STREET), (-13.2, STREET)], .03, cut=1., tint="#aaa08f"), floor(m, "concrete", [(4.05, PORCH + .1), (13.2, PORCH + .1), (13.2, STREET), (4.05, STREET)], .03, cut=1., tint="#aaa08f")
    box(m, "concrete", (-13.2, STREET - .01, -.6), (13.2, STREET + .14, .045), bevel=.02, cut=1.5, hide="b", tint="#b3aa9a")
    m.still = False
    bits.dropped(m, ("oil", "blot"), 9, -12.5, EDGE + .4, 12.5, STREET - .3, .034, (.4, 1.4))
    steps(m, 2.6, DECK - .03, 8.1, PORCH + .24, .03, going=.25, stuff="bare", tint=SILVER), steps(m, 1.5, DECK - .03, 2.1, EDGE + .04, .03, going=.27, stuff="bare", tint=SILVER)
    ramp(m, (-5.6, EDGE + .75, DECK), (-1.0, EDGE + .75, .05), 1.1, rails=True, rail_tint="#a39c90", stuff="bare")
    steps(m, 1.9, DECK - .03, HALL[2] + .05, HALL[1] + 7., .0, turn=-90, going=.24, stuff="bare", tint=SILVER, plain=True)          # the side doors open over the water, or did; the town filled it in
    steps(m, 1.9, DECK - .03, LONG[0] + 5.2, LONG[1] - .05, .0, turn=180, going=.24, stuff="bare", tint=SILVER, plain=True)
    landing(m), lattice_front(m), clutter(m), hangings(m)


def landing(m, x0=-6.85, x1=-5.6, y=EDGE + 1.3):
    """Where the ramp arrives: a square of planks beside the deck, railed on the two sides one could fall from."""
    run(m, x0, x1, EDGE, y), front(m, x0, x1, y), cheek(m, (x0, y), (x0, EDGE)), cheek(m, (x1, EDGE), (x1, y))
    look = dict(bevel=.006, tint="#a39c90")
    corner = (x0 + .06, y - .05)
    beam(m, "gloss", (*corner, DECK), (*corner, DECK + 1.02), .09, .09, **look)
    porch.rail(m, (x1 - .05, y - .05, DECK), (corner[0] + .05, corner[1], DECK), tint="#a39c90"), porch.rail(m, (corner[0], corner[1] - .05, DECK), (corner[0], EDGE, DECK), tint="#a39c90")


def lattice_front(m):
    """The rail along the deck's edge, lattice below, a broad board above, open at the steps."""
    for a, b in ((-12.6, -6.85), (-5.55, 1.2), (3.0, 4.0)):
        with m.along((b, EDGE - .08), (a, EDGE - .08), DECK):
            long = b - a
            lattice(m, .05, .1, long - .05, .93, tint="silver", gap=.17, wide=.045, stuff="bare")
            beam(m, "bare", (0, 0, .95), (long, 0, .95), .05, .14, bevel=.006, cut=2., tint=SILVER), beam(m, "bare", (0, 0, .07), (long, 0, .07), .05, .09, bevel=0, cut=2., tint=DARK)
            for x in np.linspace(.05, long - .05, max(2, round(long / 1.9) + 1)):
                beam(m, "bare", (x, .02, 0), (x, .02, 1.02), .11, .11, bevel=.01, tint=SILVER)


def traps(m, x, y, turn, high):
    """Two lobster traps side by side, a third on the left one if high, and a float on each. The shared stack leaves traps out by chance and hangs its floats in the
    air where they were."""
    def one(k):
        marine_more.trap(k, plain=True, tint="silver")
    with m.at(x, y, 0, turn=turn):
        bits.kits(m, one, (-.42, 0, 0, 2), (.42, .02, 0, 179), *[(-.44, 0, .445, -5)] * high)
        marine_more.trap_float(m, .42, .0, .418, lie=True), marine_more.trap_float(m, -.45, .0, .418 + .445 * high, lie=True)


def clutter(m):
    things.scale(m, -5.9, 1.6, DECK, turn=-12)
    with m.at(0, 0, .03):
        marine_more.anchor(m, 5.35, 7.35, 0, 1.5), traps(m, 11.4, 7.45, 8, 1), traps(m, 3.0, 7.3, -20, 0)
        props.prop(m, "drum_rust", -12.35, 6.05, 0), props.prop(m, "crate_wood", -7.8, 6.1, 0, turn=20), props.prop(m, "crate_wood", -7.75, 6.1, .36, turn=-8)
    for x, r in ((-12.9, .2), (-8.6, .17), (12.95, .2)):
        docks.pile(m, x, 7.4, -.6, 1.9 if x < 0 else 2.3, r, cap="rope", water=-.2)
    docks.mooring(m, (-12.9, 7.4, 1.6), (-8.6, 7.4, 1.6), .5, .03)
    birds.pelican(m, -12.9, 7.4, 1.9, 150), birds.gull(m, 12.95, 7.4, 2.3, 200)
    with m.at(0, 0, DECK):
        props.prop(m, "chair_plastic", 10.9, 5.5, 0, turn=18, tint="#1f9a98"), props.prop(m, "barrel", 4.75, 5.0, 0), props.prop(m, "crate_plastic", 11.8, 5.0, 0, tint="yellow", light=True)
        props.prop(m, "buoy", -12.0, -1.7, 0), props.prop(m, "bucket", -6.3, 3.2, 0), props.prop(m, "crate_plastic", 1.0, 4.6, 0, tint="teal", light=True)
        bits.perch(m, -6.1, -1.6, 0, None, high=.7)
    lamps.lamp_post(m, -7.15, EDGE - .45, DECK, high=3.4)


def hangings(m):
    """Nets over the rail, floats on the porch, a ring for the clumsy, and the rules."""
    netting(m, (-10.8, EDGE - .08, DECK + 1.0), (-8.3, EDGE - .08, DECK + 1.0))
    for x in (4.9, 11.4):
        things.floats(m, x, PORCH - .1, DECK + 1.6, 5)
    with m.along((4.0, EDGE), (-12.6, EDGE)):
        with m.at(12.0, -.09, DECK + .5):
            signs.lettered(m, [("DON'T FEED HORACE", "slab", "#ece2c0", 0, .1, 1.3, .15), ("HE KNOWS WHAT HE DID", "slab", "#ece2c0", 0, -.11, 1.2, .09)], 1.5, .5, tint="#7a3b30", rim="#ece2c0", age=.4, back=True)
        props.hang(m, "lifering", 5.0, DECK + .55, -.08)
    with m.at(-10.6, 6.75, .03, turn=180):
        board(m)


def board(m):
    """The sign by the road, on two posts."""
    for s in (-1, 1):
        beam(m, "bare", (s * .95, .06, -.5), (s * .95, .06, 2.1), .13, .13, bevel=.01, tint=SILVER)
    plate(m, "bare", oblong(2.3, 1.15, 0, 1.45), .05, y=-.05, tint="#e0d8c8")
    words = [(GREEN, sized("TURTLE CANNERY", 1.95, .28, "western", 0, 1.77)), ("#3a2f26", sized("PENS · MUSEUM · NO SOUP", 1.8, .13, "slab", 0, 1.48)), ("#b8342a", sized("ADULTS 4 · TURTLES FREE", 1.8, .12, "marker", 0, 1.27)), (GREEN, [[oblong(2.2, 1.05, 0, 1.45), oblong(2.14, .99, 0, 1.45)[::-1]]])]
    writing.flat(m, "paint", words, -.053)
    signs_more.mural(m, "turtle", 0, 1.06, .32, left=.97, y=-.052)
    tube(m, "rope", [(-.95, .06, 1.9), (-.95, .0, 2.12), (-.95, .06, 2.1)], .012, 5)
