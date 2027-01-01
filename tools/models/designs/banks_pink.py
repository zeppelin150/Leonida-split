"""Coral Fidelity, 1986: a pink box with its corner rounded off, ribbons of mirror glass running round it, a stair in a drum of glass blocks that glows at night.

Three white fins with a line of neon up each cut through the roof. The pool at the corner has been dry since the pump went, and somebody has planted it.
"""
import numpy as np

from parts import fittings, gardens, rooftop, rooms, steel, walls, wear
from shop.outline import circle
from shop.solids import box, floor, lathe, panel, plate, sweep

from .banks_back import binstore, louvres, service
from .banks_blind import teller
from .banks_bronze import seafan
from .banks_glass import BRONZE, MIRROR, Skin, arc, blocks, pane, porthole, strip
from .banks_roof import bigdish, deck, plant
from .banks_shell import apron, belt, downlight, flags, lobby, name, reception, reveal, runs
from .banks_street import cash, dome, front, intercom, swing

X, Y = 9.6, 8.4
ROOF, TOP = 15.5, 16.
DRUM = (7., 5.8, 3.)                                                       # the glass stair: its middle and radius
ROUND = arc(-5.1, 3.9, 4.5, 90, 180, 10)
NOSE = [(5.5, Y), *ROUND, *arc(-7.6, -6.4, 2., 180, 270, 6), (X, -Y), (X, 4.3)]     # the wall, from one side of the drum round to the other
RIBBONS = [(5.9, 7.6), (9.3, 11.), (12.7, 14.4)]
LEVELS = (5., 8.4, 11.8)
PINK, ROSE, WHITE, AQUA, TILE = "#dfa195", "#b9605f", "#efe6da", "#7cc8c0", "#97625c"
SKIN = Skin(MIRROR, ROSE, "steel", "#efe9df", .07, 0., .05, .06, .3)
DOOR = (1.6, 7.7)                                                          # the way in, along the front from the drum


def pink(m):
    """The whole building."""
    apron(m, 10., 9., tint="#d8c2b2")
    _bands(m)
    _eyebrow(m)
    _ribbons(m)
    _front(m)
    _hall(m)
    _canopy(m)
    _drum(m)
    _fins(m)
    _sides(m)
    _escape(m)
    _roof(m)


# walls and windows --------------------------------------------------------------------------------------------

def _bands(m):
    """The wall between the ribbons, all the way round: pink, with a darker line under every strip of glass."""
    foot = NOSE[1:]
    belt(m, "tiles", foot, -.6, .9, .03, .05, TILE, cut=1.5)
    belt(m, "stucco", foot, .9, 4.7, 0, .02, PINK, cut=1.3)
    for low, high in ((4.85, 5.5), (7.6, 8.9), (11., 12.3), (14.4, 15.2)):
        belt(m, "stucco", NOSE, low, high, 0, .14, PINK, cut=1.3)
        belt(m, "stucco", NOSE, high, high + (.4 if high < 15 else .8), .02, .16, ROSE if high < 15 else PINK, cut=1.3)
    belt(m, "smooth", NOSE, 4.7, 4.85, .09, .1, WHITE, cut=2.)
    belt(m, "smooth", NOSE, TOP - .02, TOP + .08, .07, .28, WHITE, inner=.6, cut=2.)
    for z in (14.72, 14.86, 15.):
        belt(m, "smooth", NOSE, z, z + .06, .03, 0., AQUA, cut=4.)
    for low, _ in RIBBONS:
        runs(m, NOSE, low - .02, 1.1, .42, -.024)
    runs(m, NOSE, TOP - .03, .9, .4, -.024)
    runs(m, foot, .95, .8, .45, -.004, "splash")


def _eyebrow(m):
    """A line of glass blocks round the corner, over the heads of the street, in a thin white frame."""
    path = arc(-5.1, 3.9, 4.53, 104, 166, 8)
    blocks(m, path, 2.35, 3.35, .25, (.50, .80, 1.))
    for z in (2.25, 3.35):
        belt(m, "smooth", path, z, z + .1, .07, .03, WHITE, cut=3.)
    for side in (arc(-5.1, 3.9, 4.53, 104, 104.4, 1), arc(-5.1, 3.9, 4.53, 165.6, 166, 1)):
        belt(m, "smooth", side, 2.35, 3.35, .07, .03, WHITE, cut=3.)


def _ribbons(m):
    """Three ribbons round the curve, and shorter ones at the back and the right; solid wall fills the heights between them."""
    left, far, right = [(4.9, Y), *ROUND, (-X, -4.4)], [(-6.2, -Y), (2.2, -Y)], [(X, -6.6), (X, 3.)]
    solid = [[(5.5, Y), (4.9, Y)], [(-X, -4.4), *arc(-7.6, -6.4, 2., 180, 270, 6), (-6.2, -Y)], [(2.2, -Y), (X, -Y), (X, -6.6)], [(X, 3.), (X, 4.3)]]
    for k, (low, high) in enumerate(RIBBONS):
        for path in (left, far, right):
            strip(m, path, low, high, SKIN, 1.25, "work", .1, askew=k == 1 and path is right)
        for path in solid:
            belt(m, "stucco", path, low, high, 0, .12, PINK, cut=1.3)
    with m.along((2.4, Y), (1.15, Y)):                                     # one pane came out of somebody else's order
        pane(m, rooms.cell(m, "blind"), 0, 9.36, 1.25, 10.94, (0, 9.36, 1.25, 10.94), .092, 1., BRONZE)


def _front(m):
    """The street side of the ground floor: a deep doorway between tiled cheeks, the name over it, the cash machine between the fins."""
    hole, w = (DOOR[0], 0, DOOR[1], 3.3), 5.5 + 5.1
    with m.along((5.5, Y), (-5.1, Y)):
        panel(m, "stucco", walls.slab(w, 3.8, .9), [hole], cut=1.3, tint=PINK)
        belt_ = [(0, -.6, hole[0], .9), (hole[2], -.6, w, .9), (hole[0], -.6, hole[2], .05)]
        for a, b, c, d in belt_:
            box(m, "tiles", (a, -.03, b), (c, .001, d), 0, 1.5, "fb", tint=TILE)
        reveal(m, hole, 0, 1.6, "tiles", AQUA, "lrt")
        name(m, "CORAL FIDELITY", .54, 4.1, 4.37, "motel", "gloss", WHITE, side=ROSE, halo="neon_pink", space=.1)
        wear.band(m, "streaks", .1, w - .1, 4.7, .8, .45, -.004)
        wear.band(m, "splash", hole[2], w, .05, .7, .5, -.034)
        with m.at(.84, -.03, 0):
            cash(m, "#2f8f8a", "CAJERO 24 H", "#9fe8ff")
        dome(m, hole[2] + .22, 3.5, 0)
        intercom(m, hole[2] + .22, 1.4, 0)


def _hall(m):
    """Pink terrazzo, two palms, and the firm's sea fan in pink neon behind the desk."""
    x0, x1, y0, y1 = 5.5 - DOOR[1] - .9, 5.5 - DOOR[0] + .6, .6, Y - 1.6
    lobby(m, x0, x1, y0, y1, 3.3, "#efd9cc", ("marble", "#e9c3b6"), ("smooth", "#d98f86"), gap=(5.5 - DOOR[1], 5.5 - DOOR[0]))
    flags(m, 5.5 - DOOR[1], y1, 5.5 - DOOR[0], Y + .03, .062, 1.2, .8, "marble", "#e9c3b6", .006, 0, .03)
    with m.along((5.5 - DOOR[0], y1), (5.5 - DOOR[1], y1)):
        front(m, 6.1, 3.3, [0, 1.05, 2.1, 4., 5.05, 6.1], (2.1, 4.), 2.4, "steel", "white", (.62, .74, .8), .28)
        with m.at(3.05, 0, .06):
            swing(m, 1.86, 2.33, 2, 0, "steel", "white", "gold")
    mid = 5.5 - sum(DOOR) / 2
    reception(m, mid, 2.2, 2.6, tint=AQUA, top="marble", glow="lamp")
    with m.along((x1, y0), (x0, y0)):
        seafan(m, x1 - mid, 1.7, 1.15, "neon_pink", None, -.05)
    for x in (x0 + .7, x1 - .7):
        with m.at(x, 4.9, .055):
            gardens.potted(m, "yucca", plain=True)
    for x in (mid - 2, mid, mid + 2):
        downlight(m, x, Y - .8, 3.3)


def _canopy(m):
    """Part of a white disc over the doorway, three lines round its edge and a pink tube under it, on two pillars that hold nothing up."""
    x, y, r, z = 5.5 - sum(DOOR) / 2, 7.2, 2.84, 3.32
    rim = arc(x, y, r, 25, 155, 18)
    sweep(m, "smooth", [(-.02, 0), (0, .03), (0, .1), (-.02, .11), (-.02, .13), (0, .14), (0, .21), (-.02, .22), (-.02, .24), (0, .25), (0, .33), (-.06, .36)], [(a, b, z) for a, b in rim], cut=9., ring_closed=False, tint=WHITE)
    floor(m, "smooth", arc(x, y, r - .05, 25, 155, 18), z + .358, cut=1.5, tint=WHITE)
    floor(m, "smooth", rim, z + .002, cut=1.5, flip=True, tint=WHITE)
    sweep(m, "neon_pink", [(-.22, -.05), (-.17, -.05), (-.17, .01), (-.22, .01)], [(a, b, z) for a, b in rim], cut=9.)
    for a in (50, 130):
        p = (x + np.cos(np.radians(a)) * (r - .5), y + np.sin(np.radians(a)) * (r - .5))
        lathe(m, "smooth", [(.24, -.65), (.24, .25), (.17, .3), (.17, z)], *p, .05, seg=24, tint=WHITE)          # its foot stands out over the kerb, so it goes down with it
        lathe(m, "smooth", [(.18, .3), (.18, .55), (.169, .553)], *p, .05, seg=24, tint=AQUA)
        downlight(m, p[0] + (-.9 if a < 90 else .9), p[1] - .1, z)


def _drum(m):
    """The stair in its drum: glass blocks between white rings, a flat hat, a tube of light under the hat."""
    x, y, r = DRUM
    path = arc(x, y, r, -30, 120, 16)
    belt(m, "tiles", path, -.6, .9, .03, .05, TILE, cut=3.)
    for low, high in ((.9, 4.7), (4.85, 8.3), (8.45, 11.7), (11.85, 16.1)):
        blocks(m, path, low, high, .32, (.50, .80, 1.))
    for z in (4.7, 8.3, 11.7):
        belt(m, "smooth", path, z, z + .15, .08, .1, WHITE, cut=3.)
    for p in (path[0], path[-1]):
        lathe(m, "smooth", [(.09, .9), (.09, 16.1)], *p, seg=8, tint=WHITE)
    whole = circle(r, 32, x, y)
    belt(m, "stucco", arc(x, y, r, 120, 330, 20), ROOF - .1, 16.1, 0, .05, PINK, cut=3.)
    sweep(m, "smooth", [(-.1, 0), (.28, 0), (.32, .05), (.32, .3), (.28, .35), (-.2, .35)], [(a, b, 16.1) for a, b in whole], closed=True, ring_closed=False, cut=3., tint=WHITE)
    floor(m, "smooth", whole, 16.44, cut=2., tint=WHITE)
    sweep(m, "neon_aqua", [(.1, -.06), (.16, -.06), (.16, .01), (.1, .01)], [(a, b, 16.1) for a, b in arc(x, y, r, -28, 118, 22)], cut=9.)
    for z in (4.68, 8.28, 11.68):
        runs(m, path, z, 1.2, .35, -.012)


def _fins(m):
    """Three white blades that start at the pavement and end above the roof."""
    edge = [(.0, -.3), (.34, -.3), (.95, 4.4), (.95, 18.3), (.3, 18.3), (-3.1, 16.3), (-3.1, ROOF - .1), (0, ROOF - .1)]
    for x in (-2.6, -3.85 - .0, -5.1):
        with m.facing((x, Y, 0), (0, 1, 0), (-1, 0, 0)):
            plate(m, "smooth", edge, .16, y=-.08, tint=WHITE)
            box(m, "neon_aqua", (.95, -.02, 4.9), (.985, .02, 18.1), 0, 20., "tb")
            wear.band(m, "streaks", .1, .9, 18.25, 2.2, .4, -.084)


# the other sides ----------------------------------------------------------------------------------------------

def _sides(m):
    """Portholes along the right, the dry pool at the corner, doors, grilles and bins behind."""
    with m.along((X, -Y), (X, 4.3)):
        for x in (2.6, 5.2, 7.8, 10.4):
            porthole(m, x, 2.75, .55, tint=WHITE)
            wear.stain(m, "drip", x + .1, 2.1, .7, 1.1, .5, -.006)
    _pool(m, -8.95, 7.95)
    with m.along((-7.6, -Y), (X, -Y)):
        service(m, 1.4, "#3f7f7c", number="2")
        louvres(m, 3., 1.3, 6.4, 3.3, -.106, "#c9b9ae")
        fittings.meter(m, 6.85, 0, 1.5, 4.4)
        for x, z, fall in ((2.2, 4.95, 1.3), (3.4, 4.95, 1.3), (6.6, 8.35, .16), (1.05, 11.75, 1.3)):
            rooftop.split(m, x, z - .55, tint="white", drop=.5)
            wear.stain(m, "rustrun", x + .1, z - .6, .35, fall, .6, -.026)
        with m.at(8.6, -.03, .0, 180):
            binstore(m, 2, tint="#c98f86", cap=WHITE)
    with m.along((-X, 3.9), (-X, -6.4)):
        teller(m, 2.9, WHITE, "#2f8f8a")
        fittings.tap_and_hose(m, 7.4, 0, .6)
        wear.stain(m, "moss", 8.3, .95, .9, .8, .6, -.006)


def _pool(m, x, y):
    """A round basin with a sea fan of green bronze in it, and weeds and an aloe where there was water."""
    lathe(m, "tiles", [(1.0, 0), (1.0, .42), (.96, .46), (.78, .46), (.76, .4), (.76, .2)], x, y, .05, seg=24, tint=AQUA)
    lathe(m, "soil", [(.77, .34), (0, .37)], x, y, .05, seg=18)
    with m.at(x, y, .42, turn=180 + 35):
        seafan(m, 0, .3, 1.25, "brass", "#4f8d7c", 0.)
    for a, b, kind, wide in ((.35, .2, "aloe", .6), (-.3, .35, "snake", .5), (.1, -.42, "agave", .6)):
        with m.at(x + a, y + b, .42):
            gardens.spiky(m, kind, wide, plain=True)


def _escape(m):
    """The fire escape down the back: three flights folded against the wall, in aqua that has gone to rust at the welds."""
    left, right = 11.4, 16.4                                              # where the landings begin, along the back from its left end
    with m.along((-7.6, -Y), (X, -Y)):
        box(m, "concrete", (right - .8, -1.62, -.6), (right + .75, -.605, .05), .015, 1.2, "b", tint="stone")     # it comes down beyond the paving
        for x0, x1, y, z0, z1 in ((right - .1, left, -1.18, .05, LEVELS[0]), (left, right - .75, -.41, LEVELS[0], LEVELS[1]), (right - .75, left, -1.18, LEVELS[1], LEVELS[2])):
            with m.at(x0, y, z0, turn=-90 if x1 > x0 else 90):
                steel.stair(m, z1 - z0, abs(x1 - x0), .72, tint=AQUA, rail=AQUA, plain=True)
        for k, (x, z) in enumerate(((left - 1.05, LEVELS[0]), (right - .75, LEVELS[1]), (left - 1.05, LEVELS[2]))):
            _landing(m, x, LEVELS[0] if k == 2 else -.55, z, k % 2)
            with m.at(0, 0, z):
                service(m, x + .52, "#3f7f7c", lit=k == 0)
            wear.stain(m, "rustrun", x + .2, z - .1, .4, 1.6, .6, -.024)


def _landing(m, x, foot, z, right):
    """A landing of the fire escape from x, a metre wide, on posts that stand at foot, with rails on the sides where one could fall."""
    w, d = 1.05, 1.56
    box(m, "tread", (x, -d, z - .04), (x + w, -.01, z), 0, 1., tint=AQUA)
    for a in (x + .04, x + w - .04):
        for b in (-d + .04, -.1):
            steel.bar(m, (a, b, foot), (a, b, z), "box", .07, .07, tint=AQUA)
    edge = x + w if right else x
    steel.guard(m, [(edge, -.03, z), (edge, -d, z), (x if right else x + w, -d, z)], 1., tint=AQUA, toe=0, plain=True)


def _roof(m):
    """Two dishes that were the pride of 1986, the plant, and a strip of felt where the fins let the water in."""
    deck(m, -6, -6, 5, 4, ROOF, "cement", "#ddd2c6", puddles=3, outline=[(a * .985, b * .985) for a, b in NOSE])
    bigdish(m, 2.6, -4.6, ROOF, 1.25, 20, 44)
    bigdish(m, -1.6, -5.2, ROOF, 1.0, -14, 50)
    for x, y, t in ((6.6, -5.8, 0), (6.6, -3.4, 0)):
        with m.at(x, y, ROOF, t):
            rooftop.packaged(m)
    plant(m, [("hatch", -5.6, -3.4, 0), ("vent", 1.2, 1.6, 0), ("vent", 1.9, 1.2, 0), ("patch", -3.7, 4.2, 4, dict(kind="tar", w=3.6, h=1.2, on="tar")), ("stack", -7., -4.6, 0, dict(kind="drum", h=.8))], ROOF)
