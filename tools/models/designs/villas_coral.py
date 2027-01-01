"""The fifth villa of Islas del Sol: two pavilions of coral stone under steep thatch with a hall of louvred doors between them, built by a man who found a wreck."""
import math

import numpy as np

from parts import furniture, household_more, marine_more, masonry, planting
from parts.modern import bars
from parts.mouldings import blocks
from parts.roofs_more import palapa, thatch
from parts.rooms import cell, one_room, pane
from shop.order import model
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .villas_gardens import climbing, trees
from .villas_glass import louvres
from .villas_ground import bed, boulder, dark_water, fig, grow, kidney, pool_in, pool_lamps, retaining, rough_edge, turf, way_up
from .villas_masonry import jar
from .villas_rooms import rooms
from .villas_shell import EDGE, FLOOR, HALF, LOT, SEA, UPPER, Glazed, block, frames, gather, lantern, leaf, ledge, mottled, sides, wall, words
from .villas_things import bins, cooler, drum, gas, mast, meters, shower, sofa, sunbed, table

CORAL, TIMBER, SEA_PAINT, RUST, STRAW = "#fff3dd", "#9c7c5b", "#4fa9a4", "#c9562c", "#f7ead0"
FLAGS = ("#eadfc4", "#ddd0b2", "#f2e9d4", "#cfc2a4")             # coral that has been walked on
RIM = .28
BIG, SMALL = (2.9, -2., 9.1, 7.4), (-9.1, .4, -3.5, 7.)          # the two pavilions as x0, y0, x1, y1


@model("sol_villa_{:02d}", (5,), dirt=.65)
def deep_end(m, n):
    """He dived for forty years and kept whatever came up. The stone was cut out of the hole that is now the pool."""
    retaining(m, "coral", CORAL, coping=None, age=.7, weeps=3.1, rust=True), rough_edge(m, "coral", CORAL)
    fig(m, LOT[3], LOT[0], [(4., -3, 5.5, 2.9, .8), (18., -3, 4., 2.2, .7)]), fig(m, LOT[2], LOT[3], [(3.4, -3, 4., 2.9, .7)])
    _big(m), _loft(m), _small(m), _hall(m), _thatch(m), _court(m), _name(m), _terrace(m), _shelter(m), _finds(m)
    mottled(m, "thatch", .25, 2.4, (1., .98, .92))
    gather(m, "dock", "paint", steel=("paint", None), bare=("dock", None), varnish=("dock", None), gloss=("paint", None), rope=("dock", "#f0d9ad"), pooltiles=("stone", None), rust=("paint", "#9a6444"), plastic=("paint", None), dark=("dock", "#6b5a48"), stucco=("stone", None))


# stone -------------------------------------------------------------------------------------------------------------------

class Opening(Glazed):
    """A way through thick stone: a beam of wreck timber over it, and a pair of louvred leaves as broad as the opening itself."""

    def __init__(self, w=1.2, h=1.4, leaves=2, panes=(1, 2), kick=0., shut=None, hung=None, **rest):
        super().__init__(w, h, leaves, panes, kick, None, **{**dict(case="none", trim="#dccfb4", sash=TIMBER, deep=.22, room="dive"), **rest})
        self.broad, self.hung = shut, hung

    def draw(self, m):
        super().draw(m)
        beam(m, "dock", (-self.w / 2 - .22, -.03, self.h + .1), (self.w / 2 + .22, -.03, self.h + .1), .14, .22, cut=3., tint=TIMBER, vary=.08)
        if self.kick == 0:
            box(m, "stone", (-self.w / 2 - .08, -.09, -.09), (self.w / 2 + .08, .1, -.008), bevel=.012, hide="f", tint="#dccfb4")
        if self.broad:
            for s in (-1, 1):
                with m.at(s * (self.w / 2 + .03), -.02, .02, mirror=s < 0):
                    leaf(m, self.w / 2, self.h - .04, self.broad, .13)
        if self.hung:
            propped(m, self.w + .1, self.h + .05, self.hung)


def propped(m, w, h, tint, open_=38.):
    """A shutter hung from its head and held off the wall by two sticks, as everywhere on these islands."""
    a = math.radians(open_)
    with m.at(-w / 2, -.05, h, tip=-open_), m.at(0, 0, -h):
        leaf(m, w, h, tint, .13, back=True)
    for x in (.08 - w / 2, w / 2 - .08):
        beam(m, "dock", (x, -.02, .12), (x, -.05 - h * .8 * math.sin(a), h - h * .8 * math.cos(a)), .03, .03, bevel=0, tint=TIMBER)


def _big(m):
    """The larger pavilion, its foot of coral blocks: a room to the street, a kitchen that opens onto the terrace."""
    x0, y0, x1, y1 = BIG
    look = dict(z1=3.5, tint=CORAL, stuff="coral", age=.5)
    wall(m, (x1, y1), (x0, y1), [(3.1, FLOOR, Opening(2.5, 2.5, 2, (1, 3), .45, shut=SEA_PAINT, room=("living", 0)))], **look)
    wall(m, (x1, y0), (x1, y1), [(x, 1.25, Opening(1.25, 1.35, hung=SEA_PAINT)) for x in (1.7, 4.7, 7.7)], **look)
    wall(m, (x0, y0), (x1, y0), [(3.1, FLOOR, Opening(4.2, 2.55, 4, (1, 3), .1, room=("dining", .16)))], **look)
    wall(m, (x0, y1), (x0, y0), [(7.6, 1.2, Opening(.9, 1.3, 1, (2, 2))), (3.6, FLOOR, Opening(1.1, 2.2, 2, (1, 3), .5))], **look)
    for x, y, u, v in ((x1, y1, -1, -1), (x0, y1, 1, -1), (x1, y0, -1, 1), (x0, y0, 1, 1)):
        for k in range(8):                                       # big corner stones, turned this way and that by turns
            (p, q), z = ((.66, .4) if k % 2 else (.4, .66)), FLOOR + .395 * k
            xs, ys = sorted((x - .03 * u, x + p * u)), sorted((y - .03 * v, y + q * v))
            box(m, "stone", (xs[0], ys[0], z), (xs[1], ys[1], z + .38), bevel=.016, tint="#eadfc6", vary=.06)
    ledge(m, block(*BIG), 3.44, .24, .09, TIMBER, "dock")


def _loft(m):
    """The upper floor of the big pavilion, a sleeping porch: log posts with louvres between them, a balcony to the street and one to the sea."""
    x0, y0, x1, y1 = BIG
    kinds = ((1, 0, 1), (1, 1, 1, 1), (0, 0, 0), (1, 2, 1, 1))  # round the house from the front: louvres, glass doors, or both
    plans = [("suite", 3, 0)], [("gallery", 2, .23), ("cigars", 2, .02)], [("living", 3, 0)], [("-suite", 2, .25), ("gallery", 2, .25)]          # his shells lie in all those boxes
    for (a, b), row, plan in zip(sides(block(x0 + .1, y0 + .1, x1 - .1, y1 - .1)), kinds, plans):
        long = math.dist(a, b)
        with m.along(a, b):
            xs = np.linspace(0, long, len(row) + 1)
            for p, q, kind, seen in zip(xs, xs[1:], row, rooms(m, plan, xs, UPPER, UPPER + 3.1)):          # the panes meet behind the posts, and at the corners of the house
                _bay(m, p + .08, q - .08, kind, (p + .1 * (p == 0), q - .1 * (q == long)), seen)
            for x in xs[:-1]:
                rod(m, "dock", (x, 0, 3.6), (x, 0, 6.35), .1, 8, end="none", tint=TIMBER, vary=.1)
            shut = [[(s, -s, 3.6), (.14 + s, .14 - s, 3.6), (.14 + s, .14 - s, 6.3), (s, -s, 6.3)][::way] for s, way in ((.006, 1), (-.006, -1))]
            m.quads("dock", shut, tint="#3a3128")                 # nobody looks through the corner from one side to the next
            beam(m, "dock", (-.15, 0, 6.15), (long + .15, 0, 6.15), .16, .2, cut=3., tint=TIMBER)
    floor(m, "dock", list(block(x0 + .01, y0 + .01, x1 - .01, y1 - .01)), UPPER - .03, cut=3., tint=TIMBER)
    for y, far in ((y1, y1 + 1.25), (y0, y0 - 1.25)):
        _balcony(m, x0, x1, y, far)


def _bay(m, x0, x1, kind, behind, seen):
    """Between two posts: 0 glass doors, 1 louvres from floor to beam, 2 louvres over boards. behind is how far the glass goes on behind the posts, seen what is in there."""
    z0, z1, (place, whole, tone) = UPPER, 6.05, seen
    with one_room(m, whole):
        pane(m, place, behind[0], z0, behind[1], z1, whole, .1, tone)
    bars(m, "paint", [(x0, z0, x1, z0 + .09), (x0, z1 - .1, x1, z1)], -.04, .06, tint=SEA_PAINT if kind else TIMBER)
    if kind == 0:
        frames(m, x0, z0 + .09, x1, z1 - .1, .06, TIMBER, 2, (1, 3), .3)
    else:
        louvres(m, x0, x1, z0 + .17 if kind == 1 else z0 + 1., z1 - .2, .165, .085, -.05, SEA_PAINT, "paint", .07)
    if kind == 2:
        box(m, "dock", (x0, -.03, z0 + .09), (x1, .05, z0 + .95), bevel=0, hide="fb", tint=TIMBER)


def _balcony(m, x0, x1, y, far):
    """Boards on joists of round timber, braced against the stone; a rail of rope on posts."""
    s = np.sign(far - y)
    box(m, "dock", (x0 - .1, min(y, far), UPPER - .1), (x1 + .1, max(y, far), UPPER), bevel=0, cut=2., tint="#c9b296")
    for x in np.linspace(x0 + .2, x1 - .2, 5):
        rod(m, "dock", (x, y - .1 * s, UPPER - .2), (x, far + .16 * s, UPPER - .2), .075, 7, tint=TIMBER), rod(m, "dock", (x, y, UPPER - 1.25), (x, far - .2 * s, UPPER - .25), .055, 6, tint=TIMBER)
    at = far - .07 * s
    roped(m, [(x0 - .02, y + .1 * s), (x0 - .02, at), (x1 + .02, at), (x1 + .02, y + .1 * s)], UPPER, .95)


def roped(m, path, z, high=1., gap=2.1, rows=3, r=.06, tint=TIMBER):
    """A rail of ropes slung between round posts. 120 triangles a bay."""
    for a, b in zip(path, path[1:]):
        count = max(1, round(math.dist(a, b) / gap))
        line = [np.add(a, np.subtract(b, a) * k / count) for k in range(count + 1)]
        for p, q in zip(line, line[1:]):
            rod(m, "dock", (*p, z), (*p, z + high + .12), r, 7, tint=tint, vary=.1)
            for k in range(rows):
                h, sag = z + high * (1 - .3 * k), m.rnd(.03, .07) * math.dist(p, q) / 2
                tube(m, "rope", [(*(p + (q - p) * t), h - sag * 4 * t * (1 - t)) for t in (0, .25, .5, .75, 1)], .018, 5, end="none", tint="white")
    rod(m, "dock", (*path[-1], z), (*path[-1], z + high + .12), r, 7, tint=tint)


def _small(m):
    """The smaller pavilion, stone up to its eaves: guests below, his study above with a balcony just big enough for a chair."""
    x0, y0, x1, y1 = SMALL
    look = dict(z1=5.8, tint=CORAL, stuff="coral", age=.55)
    wall(m, (x1, y1), (x0, y1), [(2.8, 1.1, Opening(2.2, 1.5, 3, hung=SEA_PAINT, room=("workshop", .1))), (2.8, UPPER, Opening(1.3, 1.95, 2, (1, 2), .4, shut=SEA_PAINT, room=("suite", .5)))], **look)
    wall(m, (x0, y1), (x0, y0), [(1.4, 1.2, Opening(1.1, 1.3, hung=SEA_PAINT)), (4.9, FLOOR, Opening(.95, 2.1, 1, (1, 2), 1.1)), (3.3, 4.2, Opening(1.4, 1.2, 2, (1, 2), room=("suite", .02)))], **look)
    wall(m, (x0, y0), (x1, y0), [(2.8, FLOOR, Opening(1.9, 2.4, 2, (1, 3), .4, shut=SEA_PAINT, room=("workshop", .63))), (2.8, 4.1, Opening(1.7, 1.35, 2, (1, 2), hung=SEA_PAINT, room=("suite", .3)))], **look)
    wall(m, (x1, y0), (x1, y1), [(3.4, FLOOR, Opening(1., 2.15, 1, (1, 2), 1.1))], **look)
    box(m, "dock", (-7.3, y1, UPPER - .12), (-5.3, y1 + .95, UPPER), bevel=0, cut=2., tint="#c9b296")
    for x in (-7.1, -5.5):
        rod(m, "dock", (x, y1, UPPER - 1.), (x, y1 + .8, UPPER - .12), .06, 7, tint=TIMBER)
    roped(m, [(-7.25, y1 + .05), (-7.25, y1 + .9), (-5.35, y1 + .9), (-5.35, y1 + .05)], UPPER, .9, r=.045)


def _hall(m):
    """Between the two a hall as high as the house. One sees the sea through it from the street, and walks through it to the pool."""
    x0, x1, y0, y1 = -3.5, 2.9, 1.4, 6.2
    with m.along((x1, y1), (x0, y1)):
        _street_doors(m, 5.3)
    with m.along((x0, y0), (x1, y0)):
        _sea_doors(m, 5.3)
    for y, high, tint in ((4.9, 1.1, "#b98e6c"), (4.15, .85, "#a87f62"), (2.1, 1., "#c49a78")):          # jars from the wreck, with forty years of sea on them
        jar(m, -3.05, y, None, .3, high, tint)
    with m.along((2.9, 7.4), (2.9, -2.)):
        household_more.oars(m, 2.15, 2.75, 2.3, 36, TIMBER, "white", RUST)


def _street_doors(m, z):
    """Louvred doors five metres tall, which he opens in the morning and shuts when it rains; behind them the floor, the ceiling and two lamps of the hall."""
    for hinge, turned, back in ((.2, 0, 0), (1.2, 0, 0), (2.2, 86., 0), (4.2, -79., -1.), (4.2, 0, 0), (5.2, 0, 0)):          # the middle pair stands open
        with m.at(hinge, .02, FLOOR + .03, turn=turned), m.at(back):
            leaf(m, .98, 4.35, m.pick((SEA_PAINT, "#5fb3aa", "#469a98", "#74b9ae")), .15, .09, .055, back=True)
    for x in (.1, 6.3):
        rod(m, "dock", (x, 0, FLOOR), (x, 0, z), .14, 9, end="none", tint=TIMBER)
    beam(m, "dock", (0, 0, 4.85), (6.4, 0, 4.85), .2, .24, cut=3., tint=TIMBER), beam(m, "dock", (0, 0, 5.25), (6.4, 0, 5.25), .16, .18, cut=3., tint=TIMBER)
    blocks(m, "dock", [(x, -.05, 4.95) for x in np.arange(.5, 6.2, .5)], [(x + .09, .05, 5.2) for x in np.arange(.5, 6.2, .5)], "klr", TIMBER)
    m.quads("stucco", [[(0, .08, 4.9), (6.4, .08, 4.9), (6.4, .08, 5.3), (0, .08, 5.3)], [(0, 4.8, 4.86), (6.4, 4.8, 4.86), (6.4, 0, 4.86), (0, 0, 4.86)]], tint="#4a3d30")
    m.quads("dock", [[(0, 0, FLOOR + .01), (6.4, 0, FLOOR + .01), (6.4, 4.85, FLOOR + .01), (0, 4.85, FLOOR + .01)]], tint="#ead8bb")
    blocks(m, "dock", [(0, y, 4.7) for y in (1.15, 2.3, 3.45)], [(6.4, y + .14, 4.87) for y in (1.15, 2.3, 3.45)], "kfb", TIMBER)
    for y in (1.2, 3.5):
        lathe(m, "lamp", [(0, 0), (.13, .05), (.18, .18), (.13, .31), (0, .36)], 3.2, y, 3.1, 9, limit=60, tint="#ffdf9e"), rod(m, "dock", (3.2, y, 3.45), (3.2, y, 4.86), .012, 4, end="none", tint=TIMBER)


def _sea_doors(m, z):
    """Four glass doors to the pool, the middle two slid away behind the others."""
    room = cell(m, "living")
    for k in range(4):
        a = .2 + 1.5 * k
        if k in (1, 2):
            continue
        pane(m, room, a, FLOOR, a + 1.5, 4.76, (.2, FLOOR, 6.2, 4.76), .1, .85), frames(m, a, FLOOR, a + 1.5, 4.76, .05, TIMBER, 2, (1, 4), .25, .07)
        m.quads("paint", [[(a + 1.5, .108, FLOOR), (a, .108, FLOOR), (a, .108, 4.8), (a + 1.5, .108, 4.8)]], tint="#d8c9a6")          # blinds on its inner side
    for x in (.1, 1.7, 4.7, 6.3):
        rod(m, "dock", (x, 0, FLOOR), (x, 0, z), .11, 8, end="none", tint=TIMBER)
    beam(m, "dock", (0, 0, 4.85), (6.4, 0, 4.85), .2, .26, cut=3., tint=TIMBER)
    m.quads("dock", [[(0, .02, 4.9), (6.4, .02, 4.9), (6.4, .02, 5.4), (0, .02, 5.4)]], tint=TIMBER)


def _thatch(m):
    """Three roofs of palm leaf grown into each other, the newest patch still yellow."""
    for (x0, y0, x1, y1), z, rise, tint in ((BIG, 6.2, 3.75, STRAW), (SMALL, 5.75, 3.25, "#e4dcc8")):
        with m.at((x0 + x1) / 2, (y0 + y1) / 2):
            thatch(m, x1 - x0, y1 - y0, z, rise, "hip", .66, tint=tint, plain=True)
    with m.at(-.3, 3.8):
        thatch(m, 6.4, 4.8, 5.3, 1.75, "gable", .6, .55, tint="#fff3c8", plain=True)


# the street side --------------------------------------------------------------------------------------------------------

def _court(m):
    """A court of broken coral flags between two beds that have long since become a jungle."""
    way_up(m, 2.9, .15, stuff="coral", tint=CORAL, splay=.12)
    left, right, front = RIM - HALF, HALF - RIM, EDGE - RIM       # the floor stops at every wall, for the doors bring their own
    for x0, y0, x1, y1 in ((-2.6, 6.05, 3.2, front), (left, 7., -2.6, 8.3), (-3.5, 6.05, -2.6, 7.), (3.2, 7.4, right, 9.4), (left, .4, -9.1, 7.), (9.1, -2., right, 7.4), (left, -2., 2.9, .4), (-3.5, .4, 2.9, 1.4)):
        masonry.crazy(m, (x0, y0, x1, y1), FLOOR + .004, .62, .05, FLAGS, bed="#8a7f66", edge=0, plain=True)
    for x0, y0, x1, y1 in ((left, 8.3, -2.6, front), (3.2, 9.4, right, front)):
        bed(m, x0, y0, x1, y1, .28, "coral", CORAL, .22)
        with m.at(0, 0, FLOOR + .19):
            planting.thicket(m, [(x0 + .1, y0 + .1), (x1 - .1, y0 + .1), (x1 - .1, y1 - .1), (x0 + .1, y1 - .1)], ("schefflera 2 glossy 2 hibiscus 2 croton 1", "leafy ti areca", "fern arrow periwinkle"), .85, plain=True, standing=.35)
    grow(m, ("banana", -7.7, 9.7, 1.25), ("traveller", -5.2, 9.3, .85), ("monstera", -3.3, 9.3, 1.1), ("bismarck", 8.1, 10.6, .85), ("bromeliad", 3.8, 9.9, 1.), z=FLOOR + .19, full=(2, 4))
    trees(m, ("coconut", -8.9, 10.5, 8.2, 20), ("coconut", 5.4, 10.6, 7.6, 10), full=(0, 1))
    with m.along((-9.1, 7.), (-9.1, .4)):
        climbing(m, [(.3, -.06, FLOOR), (.25, -.08, 2.4), (.35, -.1, 4.), (1.3, -.1, 4.7), (2.3, -.1, 4.9)], [(.35, -.1, 3.2), (1., -.1, 3.25), (2.4, -.1, 3.1)], colour="white", share=.16)
    with m.along((2.9, 6.2), (-3.5, 6.2)):
        for x in (.1, 6.3):
            lantern(m, x, -.13, 2.1, 1.3, tint="#4b4036")
    with m.along((-3.5, 7.), (-9.1, 7.)):
        for k, tint in enumerate((RUST, "#f2ead6", SEA_PAINT, "#e9b23e", RUST, "#f2ead6", "#e9b23e")):
            _float(m, .28 + .2 * k - .7 * (k > 3), -.1, FLOOR + (2.25 if k > 3 else 1.75) - .07 * (k % 2), tint)


def _name(m):
    """The name on a hatch cover from the wreck, and over it the helmet he wore when he found her, with a lamp in it. Beside it her anchor."""
    with m.along((-1.95, 11.5), (-3.6, 11.5)):
        for x in (.12, 1.53):
            rod(m, "dock", (x, .05, FLOOR - .1), (x, .05, FLOOR + 1.35), .06, 7, tint=TIMBER)
        box(m, "dock", (-.1, -.05, FLOOR + .55), (1.75, 0, FLOOR + 1.15), bevel=.012, tint="#8a6b4c")
        words(m, "THE DEEP END", .825, FLOOR + .85, .2, "slab", "#f4ead2", -.056, fit=1.6)
    helmet(m, -2.77, 11.45, FLOOR + 1.35)
    with m.at(3.02, 8.6, FLOOR + 2.15, turn=90, tip=4):
        marine_more.anchor(m, 0, 0, 0, 1.9)


def helmet(m, x, y, z, size=1., tint="#b87445"):
    """A copper diving helmet with round windows, a light behind them. 300 triangles."""
    r = .2 * size
    with m.at(x, y, z):
        lathe(m, "steel", [(0, .012), (r * 1.25, .012), (r * 1.3, .03), (r * 1.05, .1), (r * .72, .16), (r * .72, .2), (r, r * 1.45), (r * .96, r * 2.), (r * .62, r * 2.5), (0, r * 2.68)], seg=14, limit=50, tint=tint)
        for turn, tip in ((0, 0), (90, 0), (-90, 0), (0, 48)):
            with m.at(0, 0, r * 1.65, turn=turn), m.at(tip=-90 + tip):
                lathe(m, "steel", [(r * .5, r * .8), (r * .52, r * 1.08), (r * .4, r * 1.1), (r * .38, r * 1.)], seg=10, limit=50, tint="#d9a25c"), lathe(m, "lamp", [(r * .39, r * 1.02), (0, r * 1.05)], seg=8, tint="#ffe3a6")


# the side by the sea ----------------------------------------------------------------------------------------------------

def _terrace(m):
    """The hole the house came out of, full of water now, in the sand he had brought over: rocks at one end with a little fall, sun beds of old deck planks."""
    line = kidney(9.4, 3.9, 2.0, -8.2, .3)
    pool_in(m, line, RIM - HALF, SEA + RIM, HALF - RIM, -2., "sand", "#fff6e2", tint="#e6d8ba", band="#3c8f8c", deep=("#e6efd6", "#7fd3cf"))
    dark_water(m, line, 3.7, -8.55, 1.25, FLOOR - .05)           # the shaft where he taught, thirty metres down they say in the bars, and the float of its line
    lathe(m, "paint", [(0, -.11), (.1, -.05), (.12, .03), (.08, .12), (0, .15)], 3.7, -8.55, FLOOR - .03, 9, limit=60, tint=RUST)
    pool_lamps(m, [(-.6, -6.45, 180), (4.6, -6.45, 180)])
    for x, y, s, h in ((7.7, -9.5, 1.15, .95), (8.8, -8., .9, 1.3), (7.2, -10.9, .7, .8), (8.9, -10.5, .95, 1.1), (7.3, -7.1, .55, .8), (-3.5, -10.6, .6, .7), (6.5, -11., .4, .8)):
        boulder(m, x, y, s, FLOOR - .12, h * .9, "#b7a68a", .07, "coral")
    with m.at(7.25, -9.1, FLOOR, turn=18):
        box(m, "stone", (-.75, -.45, .55), (.3, .45, .72), bevel=.03, tint="#a5977d")
        xs = [(-.5, .74), (-.78, .73), (-.9, .55), (-.97, -.1)]
        m.quads("water", [[(a, .32, p), (a, -.32, p), (b, -.34, q), (b, .34, q)] for (a, p), (b, q) in zip(xs, xs[1:])], tint="white")
    with m.at(0, 0, FLOOR):
        planting.thicket(m, [(9.7, -11.7), (9.7, -6.3), (8.3, -6.2), (7.6, -8.3), (6.3, -10.9), (6., -11.7)], "beach", .8, ground=None, plain=True)
        planting.thicket(m, [(-9.7, -11.7), (-5.6, -11.7), (-7., -10.9), (-9.3, -9.7), (-9.7, -8.9)], "beach", .75, ground=None, plain=True)
    grow(m, ("fern", 8.1, -8.9, 1.), ("bromeliad", 8.9, -9.2, 1.), z=FLOOR + .1, full=(0,))
    trees(m, ("coconut", -9., -10.6, 7.4, 60), ("coconut", -3.3, -11.1, 6.3, 20), ("coconut", 9., -6.4, 8., 130), full=(1,))
    for x0, y0, x1, y1 in ((-9.5, -4.6, -3.2, -4.2), (-3.5, -7.4, -3., -2.6), (-2.4, -11.6, 5.8, -11.), (7.6, -5.6, 9.5, -2.4)):          # where nobody walks
        turf(m, "oats", x0, y0, x1, y1, 2, .5, FLOOR), turf(m, "straw", x0, y0, x1, y1, 6, .22, FLOOR)
    for x, t in ((.1, 174), (1.3, 183), (2.5, 178)):
        sunbed(m, x, -4.7, t, RUST, TIMBER, "white" if x < 1 else None, stuff="dock", pillow=SEA_PAINT if x > 1 else None)
    with m.at(3.7, -4.6, FLOOR):
        palapa(m, 2.5, 2.5, 2.55, 1.15, "cone", "#f2dca8", plain=True)
    roped(m, [(9.86, -5.), (9.86, -11.86), (-9.86, -11.86), (-9.86, -2.)], FLOOR, 1.02, 2.2)
    for x, tint in ((-7.7, RUST), (-3.3, "#f2ead6"), (1.1, "#e9b23e"), (3.3, RUST), (-9.9, SEA_PAINT)):
        _float(m, x, -11.95, FLOOR + .8, tint)


def _float(m, x, y, z, tint):
    """A trap's float hung up by its line."""
    lathe(m, "paint", [(0, 0), (.07, .03), (.085, .16), (.07, .28), (0, .31)], x, y, z - .34, 8, limit=50, tint=tint), rod(m, "dock", (x, y, z - .05), (x, y, z + .18), .012, 4, end="none", tint=TIMBER)


def _shelter(m):
    """Thatch on a ring of trunks over a deck, a hammock slung across it, and a bar made of half a boat."""
    x, y = -6.5, -7.6
    floor(m, "dock", [(x + 2.75 * math.cos(a), y + 2.75 * math.sin(a)) for a in np.radians(np.arange(22.5, 360, 45))], FLOOR + .07, cut=2., tint="#d9c3a5")
    ring = [(x + 2.75 * math.cos(a), y + 2.75 * math.sin(a)) for a in np.radians(np.arange(22.5, 383, 45))]
    m.quads("dock", [[(*a, FLOOR), (*b, FLOOR), (*b, FLOOR + .07), (*a, FLOOR + .07)] for a, b in zip(ring, ring[1:])], tint=TIMBER)
    with m.at(x, y, FLOOR):
        palapa(m, 4.5, 4.5, 2.7, 1.95, "cone", STRAW, plain=True)
        furniture.hammock(m, (-2.02, -.85, 1.45), (1.05, 1.98, 1.45), .75, tint=RUST, second="cream", pillow="teal")
        drum(m, -.95, 1.42, .28, .45, TIMBER, "dock", z=.07)
        lathe(m, "lamp", [(0, 0), (.1, .04), (.13, .13), (.1, .22), (0, .26)], .2, .2, 2.1, 8, limit=60, tint="#ffdf9e"), rod(m, "dock", (.2, .2, 2.35), (.2, .2, 3.6), .012, 4, end="none", tint=TIMBER)
    sofa(m, -8.2, -2.9, 90, 2.4, "#efe4cc", "dock", (RUST, SEA_PAINT), tint=TIMBER), table(m, -6.9, -2.9, 1.1, .65, .4, "dock", TIMBER, 90)
    table(m, 6., -3.35, 3., .95, stuff="dock", tint=TIMBER)
    for s in (-1, 1):
        box(m, "dock", (4.6, -3.35 + .8 * s - .16, FLOOR + .4), (7.4, -3.35 + .8 * s + .16, FLOOR + .46), bevel=.006, tint=TIMBER), blocks(m, "dock", [(x, -3.45 + .8 * s, FLOOR) for x in (4.8, 7.1)], [(x + .08, -3.25 + .8 * s, FLOOR + .4) for x in (4.8, 7.1)], "klrf", TIMBER)


def _finds(m):
    """What lies about: bottles of air in a rack, boards, traps, a flag that says there are divers down, and the works behind the small pavilion."""
    cooler(m, -9.48, 4.4, -90, size=.58), bins(m, -9.4, .9, -90, ("#3c8f8c",))
    with m.at(-3.28, .62, turn=90):
        gas(m, 0, 0, 3, "#e9b23e")
    with m.along((-9.1, 7.), (-9.1, .4)):
        meters(m, 6.1)
    mast(m, 9.3, 8.6, 7.6, kind="dive", size=.95, turn=205)
    shower(m, -3.85, -.35, 90, CORAL, "coral", CORAL, wide=.9, stuff="coral")
    for x, y, turn in ((9.45, 1.2, 84), (9.5, 2.2, 95), (9.45, 1.7, 90)):
        marine_more.trap(m, x, y, FLOOR + (.44 if x == 9.45 and y == 1.7 else 0), turn=turn, plain=True)
    _wetsuits(m, -4.5, -2.5, 24)


SUIT = [(-.08, 0), (-.2, -.05), (-.33, -.58), (-.29, -.68), (-.22, -.64), (-.165, -.24), (-.14, -.5), (-.18, -.7), (-.17, -1.36), (-.07, -1.37), (-.015, -.78)]


def _wetsuits(m, x, y, turn):
    """Three suits on a bar between crossed poles, still dripping, and the fins that go with them. 420 triangles."""
    outline = [(a, b) for a, b in SUIT] + [(-a, b) for a, b in SUIT[::-1]]
    with m.at(x, y, FLOOR, turn=turn):
        for s in (-1.15, 1.15):
            for t in (-1, 1):
                rod(m, "dock", (s, .46 * t, 0), (s, -.05 * t, 2.08), .03, 6, tint=TIMBER, vary=.1)
        rod(m, "dock", (-1.36, 0, 1.96), (1.36, 0, 1.96), .028, 6, tint=TIMBER)
        for a, paint, stripe in ((-.72, "#2a3236", RUST), (-.02, "#1f5364", "#e9b23e"), (.7, "#2a3236", SEA_PAINT)):
            with m.at(a, 0, 1.93, turn=m.rnd(-14, 14), size=m.rnd(.96, 1.1)):
                plate(m, "paint", outline[::-1], .07, y=-.035, tint=paint)
                for s in (-1, 1):
                    m.quads("paint", [[(-.15 * s, -.039 * s, -.44), (.15 * s, -.039 * s, -.44), (.135 * s, -.039 * s, -.34), (-.135 * s, -.039 * s, -.34)]], tint=stripe)
                rod(m, "steel", (0, 0, -.02), (0, 0, .07), .008, 4, end="none", tint="charcoal")
            for s in (-.09, .09):
                with m.at(a + s, .34, 0, turn=m.rnd(-12, 12) + 6 * np.sign(s)):
                    beam(m, "paint", (0, 0, .045), (0, -.24, .055), .1, .07, bevel=.012, tint="charcoal"), box(m, "paint", (-.075, -.62, .02), (.075, -.2, .035), bevel=0, tint=stripe)
