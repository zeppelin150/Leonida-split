"""The five villas over the lagoon of Islas del Sol. Each stands on the same deck (lagoon_deck.py), which people walk on, and is a house of its own above it:

1  one round-ended room under a tall thatch that swings out like a bell, for people on their honeymoon
2  two small houses with a slatted roof between them, for a family
3  a shingled one with a lookout on the roof, for somebody who fishes
4  glass and dark boards under a roof that flies
5  the one the resort has given up, where the caretaker lives

Front (+y) is the boardwalk, back (-y) the open water. All names are made up.
"""
import math

import numpy as np

from parts import cloth, docks, fittings, furniture, gardens, props
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.solids import beam, floor, lathe, panel, rod

from . import lagoon_craft as craft
from . import lagoon_deck as deck
from . import lagoon_rooms as rooms
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_deck import BACK, DECK, DEEP, FRONT, HALF, WIDE


# one: the bell -------------------------------------------------------------------------------------------------------

CUT = 1.9                                                      # how much is cut off the corners of the first villa
EIGHT = [(HALF - CUT, FRONT), (CUT - HALF, FRONT), (-HALF, FRONT - CUT), (-HALF, BACK + CUT), (CUT - HALF, BACK), (HALF - CUT, BACK), (HALF, BACK + CUT), (HALF, FRONT - CUT)]
BELL = ((4.85, 3.98), (2.95, 5.28), (.05, 8.5))                # its roof: how far out and how high the eave, the knee and the top are
MIDS = (-.1, 1.7)                                              # the two middles of its round ends


def under_bell(x, y):
    """How high the underside of the first villa's roof is over a spot."""
    far = math.hypot(x, y - min(max(y, MIDS[0]), MIDS[1]))
    (r0, z0), (r1, z1), _ = BELL
    return z0 + (r0 - far) * (z1 - z0) / (r0 - r1) - .1


def crown(a, b, n=6, into=0.):
    """The top edge of a wall from a to b under that roof, right to left. into: how far it runs up into the thatch, so that no light comes in over it."""
    long = math.dist(a, b)
    return [(long * t, under_bell(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) + into) for t in np.linspace(1, 0, n + 1)]


@model("sol_overwater_villa_{:02d}", (1,), ground=None, tide=.35, dirt=.8)
def bell(m, n):
    """Dark posts, woven bamboo and a thatch like a bell. Two loungers, a net over the water, a kayak for two, and wine on ice."""
    p = EIGHT
    deck.stand(m, tall={(0, 0): 2.55, (2, 4): 2.7, (0, 4): 2.7})
    deck.edging(m), deck.under(m, shape=p)
    deck.boards(m, age=.5)
    deck.boards(m, [(s * (HALF - CUT) if s < 0 else HALF - CUT, y, HALF if s > 0 else CUT - HALF, y + CUT, "x") for s in (1,) for y in (FRONT - CUT, BACK)]
                + [(-HALF, y, CUT - HALF, y + CUT, "x") for y in (FRONT - CUT, BACK)])
    edge = deck.plunge(m, .5, tint="sand", band="teal", wet="aqua", pale="grey", dress=lambda m, hull, low: deck.slatted(m, hull, low, "#e6cfa6"))
    deck.pad(m, edge, "stone", "sand")
    deck.steps(m), deck.banister(m)
    tops.bell(m, *MIDS, BELL, longer=.6)
    rooms.trunks(m, p, [under_bell(*q) for q in p])
    way_in = Door(1.36, 2.16, "louvre", "teal", double=True, trim=rooms.WOOD, hood=None, room="lamp")
    look = dict(cane="#ead9b4", boards="teal", age=.22)
    small = lambda: Window(.95, 1.12, "casement", (1, 2), trim=rooms.WOOD, hood=None, room="sheer", extra=rooms.flap())
    wide = lambda: Window(1.25, 1.12, "casement", (2, 2), trim=rooms.WOOD, hood=None, room="lamp", extra=rooms.blind())      # a flap would bar the walk
    for a, b, things in ((p[0], p[1], [(HALF - CUT, 0, way_in)]), (p[1], p[2], [(1.34, .92, small())]), (p[7], p[0], [(1.34, .92, small())]),
                         (p[2], p[3], [(1.35, .92, wide()), (2.95, .92, wide())]), (p[6], p[7], [(4.3, .92, wide())])):
        rooms.woven(m, a, b, things, crown=crown(a, b), into=.048, **look)
    for a, b, leaves, slid in ((p[3], p[4], 2, {}), (p[4], p[5], 4, {3: -1.}), (p[5], p[6], 2, {})):
        rooms.glazing(m, a, b, leaves=leaves, slid=slid, high=3.98)
        over_glass(m, a, b)
    inside_bell(m)
    sea_side(m)
    at_the_gate(m)


def over_glass(m, a, b):
    """The matting between the glass and the roof of the first villa. The side towards the room goes up further: the roof climbs on its way in."""
    shape, inner = ([(0, 4.1), (math.dist(a, b), 4.1), *crown(a, b, into=up)] for up in (.048, .085))
    with m.along(a, b):
        panel(m, "wicker", shape, y=.03, tint="#ead9b4"), panel(m, "wicker", inner, y=.06, flip=True, tint="#d9c69c")


def inside_bell(m):
    """The room: matting up into the roof, a bed under a net with its foot to the sea."""
    y = -.35
    floor(m, "dock", [(HALF, y + .1), (-HALF, y + .1), (-HALF, BACK + CUT), (CUT - HALF, BACK), (HALF - CUT, BACK), (HALF, BACK + CUT)], DECK - .012, cut=1.4, tint="#e9c79a")
    low, knee = under_bell(HALF, y), BELL[1]
    with m.along((-HALF, y), (HALF, y)):
        panel(m, "wicker", [(.04, DECK), (2 * HALF - .04, DECK), (2 * HALF - .04, low), (HALF + knee[0], knee[1] - .1), (HALF - knee[0], knee[1] - .1), (.04, low)], cut=1.2, tint="#e6d3ab")
        loft = [(HALF - knee[0], knee[1] - .1), (HALF + knee[0], knee[1] - .1), (HALF + 1.7, 6.3), (HALF - 1.7, 6.3)]
        panel(m, "wicker", loft, cut=1.6, tint="#d9c69c"), panel(m, "dark", loft, y=.004, cut=3, flip=True, tint="grey")      # its back shows through the slit at the knee
        for x in (1.9, HALF + .0, 2 * HALF - 1.9):
            beam(m, "varnish", (x, -.03, DECK), (x, -.03, 5.3), .08, .06, up=(0, -1, 0), hide="b", tint=rooms.WOOD)
        beam(m, "varnish", (0, -.04, 4.2), (2 * HALF, -.04, 4.2), .12, .06, up=(0, -1, 0), hide="b", tint=rooms.WOOD)
        rooms.framed(m, HALF, 3.5, 1.05, .8, "map")
    for s in (-1, 1):
        a, b = [(s * HALF, BACK + CUT), (s * HALF, y)][::-s]
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "wicker", [(0, DECK), (long, DECK), *crown(a, b, 4, .05)], y=-.06, cut=1.2, tint="#d9c69c")
    rooms.sleeping(m, 0, y, 1.8, ("plain", "white"), throw="coral", lamps="teal", pillows=("coral", "teal"), nets=True)
    rooms.paper_lamp(m, -2.7, -1.5, 3.75), rooms.paper_lamp(m, 2.75, -1.35, 3.6, .2)
    rooms.hangings(m, [(-1.72, BACK + .28, 0), (1.72, BACK + .28, 0), (-2.2, BACK + .62, -45), (3.45, -2.5, 45)], tint="cream")


def sea_side(m):
    """What lies on the back deck: loungers, wine, the net with its cushions, a shower by the steps, a lantern on every other post."""
    spot = deck.sea_net(m)
    for s, t, paint, turn in ((.3, .68, "coral", 20), (.62, .74, "teal", -30), (.5, .35, "cream", 70)):
        cloth.cushion(m, *(np.array(spot(s, t)) + (0, 0, .0)), .5, .5, .15, tint=paint, turn=turn)
    for x, paint in ((-.42, "white"), (.72, "white")):
        furniture.lounger(m, x, -5., DECK, 180, "chalk", paint, 34, towel="coral" if x < 0 else "seafoam", plain=True)
    with m.at(.15, -4.62, DECK):
        lathe(m, "varnish", [(.06, 0), (.05, .03), (.035, .38), (.2, .4), (.2, .43), (0, .43)], seg=12, limit=40, tint="tan")
        with m.at(0, .03, .43):
            craft.bucket(m)
    with m.at(4.55, -5.95, DECK, turn=-90):
        craft.shower(m)
    post = WIDE - .09
    deck.rope_rail(m, [[(x, -DEEP + .09) for x in (3.85, post)] + [(post, y) for y in (-4.6, -2.7, -.8, 1.1, 3., 4.8, 6.41)] + [(x, 6.41) for x in (3.1, 1.1)],
                       [(-x, 6.41) for x in (1.1, 3.1, post)] + [(-post, y) for y in (4.8, 3., 1.1, -.8, -2.7, -4.2)]], lamps=(0, 10, 11))


def at_the_gate(m):
    """The front: a plank over to the boardwalk with a gate of poles hung with flowers, two lamps, two pots, and round the corner the newlyweds' kayak."""
    for k in range(5):
        beam(m, "dock", (-.72 + k * .36, DEEP - .1, DECK + .02), (-.72 + k * .36, DEEP + deck.OUT, DECK + .02), .34, .04, bevel=.005, vary=.08)
    for s in (-1, 1):
        beam(m, "dock", (s * .6, DEEP - .3, DECK - .05), (s * .6, DEEP + 1.34, DECK - .05), .08, .1, bevel=0)
        rod(m, "bare", (s * .98, DEEP + .56, deck.LOW), (s * .9, DEEP + .56, DECK + 2.66), .055, 8, taper=.8, tint=tops.POLE)
    rod(m, "bare", (-1.25, DEEP + .56, DECK + 2.5), (1.28, DEEP + .56, DECK + 2.54), .042, 8, tint=tops.POLE)
    for s in (-1, 1):
        docks.lashing(m, s * .905, DEEP + .56, DECK + 2.51, .075, 3, tint="cream")
    with m.at(0, DEEP + .6, 0, turn=180):
        things.garland(m, (-1.2, -.02, DECK + 2.56), (-.05, -.02, DECK + 2.5), .2), things.garland(m, (.05, -.02, DECK + 2.5), (1.2, -.02, DECK + 2.56), .2)
        things.nameplate(m, "Luna", .84, .3, 0, DECK + 2.22, trim="cream", cords=.13, both=True)
    fittings.door_mat(m, 0, FRONT + .36, DECK, tint="straw")
    with m.along(EIGHT[0], EIGHT[1]):
        for x in (.62, 2 * (HALF - CUT) - .62):
            fittings.coach_lantern(m, x, -.02, DECK + 1.72, .28, "charcoal")
    with m.at(1.35, FRONT + .36, DECK):
        gardens.potted(m, "areca", "glazed", .4, tint="teal", plain=True)
    with m.at(-1.38, FRONT + .34, DECK):
        gardens.potted(m, "bromeliad", "clay", .36)
    things.suitcase(m, 3.12, FRONT - .3, DECK, 150, .46, .7, .27, "coral", .3), things.suitcase(m, 3.62, FRONT - .62, DECK, 118, .38, .5, .2, "cream")
    with m.along((HALF, BACK + CUT), (HALF, FRONT - CUT)):
        props.hang(m, "lifering", 2.1, DECK + 1.55, light=True)
    with m.along((WIDE, .6), (WIDE, 4.6)):
        kayak_for_two(m)
    with m.along((HALF, FRONT - CUT), (HALF - CUT, FRONT)):
        craft.paddle(m, (.3, -.12, DECK), (.42, -.06, DECK + 2.1), blade="coral")


def kayak_for_two(m):
    """On its side over the water, in two arms that stick out from under the deck, so that the walk beside the house stays free; with what the wedding guests
    tied to it."""
    for x in (1.0, 2.9):
        beam(m, "dock", (x, .3, DECK - .115), (x, -.52, DECK - .115), .07, .1, bevel=.005)
        beam(m, "dock", (x, -.49, DECK - .16), (x, -.52, DECK + .3), .06, .05, up=(0, 1, 0), bevel=.005)
        rod(m, "rope", (x + .05, -.04, DECK + .72), (x + .05, -.49, DECK + .27), .01, 4, end="none", tint="cream")
    with m.at(1.95, -.045, DECK + .29, turn=90):
        with m.at(lean=-73):
            craft.kayak(m, 3.5, "orange", "yellow", 2, plain=True)
    things.tins(m, (.18, -.28, DECK + .2))
    with m.at(1.95, -.53, 0):
        things.nameplate(m, "Recién casados", 1.5, .28, 0, DECK - .36, y=0., tint="white", ink="magenta", cords=.12)
