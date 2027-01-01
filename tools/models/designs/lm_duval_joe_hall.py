"""Inside Soggy Joe's: one big room that is open to both streets, with the long bar across its back, a stage against the wall of the shirt shop, high tables,
fans, flags of everybody who ever drank here, and a marlin. The shirt shop is the third bay of the main street and has a way through to the bar.

Everything stands on FLOOR. The room's corners are at LEFT, BACKWALL and the insides of the two street walls.
"""
import numpy as np

from parts import cloth, fittings, signs_more
from parts.arcades import boarded, joists
from parts.rooms import cloth as hangings
from parts.rooms import tee
from parts.shopfront import counter
from parts.walls import slab
from parts.wear import band, free, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from . import lm_duval_joe_things as things
from .lm_duval_bits import OUT, gas, shine, strip_light
from .lm_duval_joe import ARCH, BACK, DEEP, DOORS, FLOOR, FRONT, GATES, SIDE, WEST, YARD

BACKWALL, CEIL, LEFT, SHOP = -2.9, 4.72, -3.05, 3.4                # the wall behind the bar, the ceiling, the wall of the shop, the shop's back
CREAM, GREEN, WOOD, RED = "#d9c9a0", "#2d4a3c", "#5b3423", "#a07a5c"
SHIRTS = ("aqua", "coral", "butter", "white", "orange", "conch", "seafoam", "navy", "red", "sky", "charcoal")
THROUGH = (6.25, 7.85)                                              # the way from the shop into the bar
STAGE = (.6, 5.6, 2.5, .42)                                         # from, to, how deep, how high


def hall(m):
    """The whole inside, as far as one can see from either street."""
    shell(m)
    store(m)
    bar(m)
    stage(m)
    company(m)
    overhead(m)
    signs(m)
    shop(m)


# the room -------------------------------------------------------------------------------------------------------------

def shell(m):
    """Floor, ceiling and the inner faces of the walls: green boards as high as a chair's back, smoky cream above them."""
    x0, x1, y1 = WEST + DEEP, SIDE - DEEP, FRONT - DEEP
    floor(m, "concrete", [(x0, BACKWALL), (x1, BACKWALL), (x1, y1), (x0, y1)], FLOOR, cut=1.1, tint=RED)
    for _ in range(26):
        stain(m, m.pick(("blot", "oil", "mud", "blot")), m.rnd(LEFT, x1), m.rnd(0, y1), m.rnd(.5, 1.6), m.rnd(.4, 1.2), m.rnd(.3, .7), FLOOR, flat=True)
    boarded(m, LEFT, BACKWALL, x1, y1, CEIL, "#8a775c", .46), boarded(m, x0, SHOP, LEFT, y1, CEIL, "#a79b82", .5)
    joists(m, LEFT, BACKWALL, x1, y1, CEIL, 1.25, .1, .2, "#4a3b2c", "dark")
    for x in (1.1, 5.2):
        beam(m, "dark", (x, BACKWALL, CEIL - .34), (x, y1, CEIL - .34), .2, .28, bevel=.01, tint="#5c4a38")
        for y in (2.9,):
            post(m, x, y)
    doors, arches = [(x - 1.62, 0, x + 1.62, 3.42) for x in DOORS], [(x - ARCH["w"] / 2, 0, x + ARCH["w"] / 2, ARCH["h"]) for x in GATES[2:]]
    with m.along((SIDE, FRONT), (WEST, FRONT)):
        inner(m, DEEP, SIDE - LEFT, doors[:2]), inner(m, SIDE - LEFT, SIDE - WEST - DEEP, doors[2:], "#c9c6ba", plain=True)
    with m.along((SIDE, YARD), (SIDE, FRONT)):
        inner(m, BACKWALL - YARD, FRONT - DEEP - YARD, arches)
    way = [(y - BACKWALL, 0, v - BACKWALL, 2.4) for y, v in (THROUGH,)]
    with m.along((LEFT, BACKWALL), (LEFT, y1)):
        face(m, 0, y1 - BACKWALL, way)
    with m.along((x1, BACKWALL), (LEFT, BACKWALL)):
        face(m, 0, x1 - LEFT, ())


def store(m):
    """What the fanlight of the shut doors looks into: a dark little room with cartons in it."""
    x0, x1, y0, y1, z1, mid = 6.2, SIDE - DEEP, BACK + .3, BACKWALL - .15, 4.3, YARD + GATES[1]
    for a, b in (((x1, y1), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x0, y0))):
        with m.along(a, b):
            hole = [(y1 - mid - 1.15, 0, y1 - mid + 1.15, 3.32)] if a[0] == b[0] == x1 else []
            panel(m, "smooth", slab(float(np.hypot(b[0] - a[0], b[1] - a[1])), z1 - FLOOR, FLOOR), hole, cut=1.5, tint="#8d8266")
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    floor(m, "concrete", corners, FLOOR, cut=2., tint="#6d675c"), floor(m, "ply", corners, z1, cut=2., flip=True, tint="#8d8266")
    for x, y, z, w in ((6.6, -4.2, FLOOR, .7), (6.7, -5.2, FLOOR, .8), (6.62, -4.3, FLOOR + .7, .6), (7.2, -6.2, FLOOR, .9)):
        box(m, "ply", (x - w / 2, y - .35, z), (x + w / 2, y + .35, z + .68), bevel=0, hide="b", tint="#a98d62")


def post(m, x, y):
    """A boxed timber post with its corners rubbed bare, and what people have nailed to it."""
    box(m, "dark", (x - .11, y - .11, FLOOR), (x + .11, y + .11, CEIL - .48), bevel=.02, cut=.8, hide="tb", tint="#7a644c")
    box(m, "gloss", (x - .15, y - .15, FLOOR), (x + .15, y + .15, FLOOR + .9), bevel=.012, hide="b", tint=GREEN)
    for turn, piece in ((0, "beer_ad"), (90, "tide_table"), (180, "soda_ad"), (270, "notice")):
        with m.at(x, y, 0, turn=turn):
            signs_more.notice(m, piece, 0, FLOOR + 1.75, .3 if piece != "notice" else .2, y=-.112)


def inner(m, a, b, holes, tint=CREAM, plain=False):
    """The inner face of a street wall from a to b, seen from the room, in the frame of its outside."""
    panel(m, "smooth", slab(b - a, CEIL + .03 - FLOOR, FLOOR) + (a, 0), holes, y=DEEP, cut=1., flip=True, tint=tint)
    with m.at(0, DEEP, 0, turn=180):
        for u, v in free(a, b, [(h[0], h[2]) for h in holes]):
            if not plain:
                wainscot(m, -v, -u)
            band(m, "streaks", -v, -u, CEIL, 1.4, .5)


def face(m, a, b, holes, tint=CREAM):
    """A wall of the room in its own frame."""
    panel(m, "smooth", slab(b - a, CEIL + .03 - FLOOR, FLOOR) + (a, 0), holes, cut=1., tint=tint)
    for u, v in free(a, b, [(h[0], h[2]) for h in holes]):
        wainscot(m, u, v)
    band(m, "streaks", a, b, CEIL, 1.6, .5, holes=holes)


def wainscot(m, a, b, high=1.08):
    """Green boards along the foot of a wall, with a rail where the chairs hit it, and their ends closed where a doorway cuts them off."""
    panel(m, "paint", slab(b - a, high, FLOOR) + (a, 0), y=-.022, cut=1.2, upright=True, tint=GREEN)
    m.quads("paint", [[(x, y, FLOOR), (x, -.022 - y, FLOOR), (x, -.022 - y, FLOOR + high), (x, y, FLOOR + high)] for x, y in ((a, 0.), (b, -.022))], tint=GREEN)
    beam(m, "gloss", (a, -.03, FLOOR + high), (b, -.03, FLOOR + high), .05, .06, up=OUT, bevel=.008, cut=2., tint="#223a2f")
    beam(m, "gloss", (a, -.03, FLOOR + .07), (b, -.03, FLOOR + .07), .14, .03, up=OUT, bevel=.006, cut=2., hide="b", tint="#223a2f")


# the bar --------------------------------------------------------------------------------------------------------------

def bar(m):
    """Thirty feet of varnish with a return at its end, a back bar of bottles under lamps, the fish above it, and a row of stools nobody has pushed in."""
    with m.at(0, 0, FLOOR):
        counter(m, [(7.9, BACKWALL + .05), (7.9, -.55), (-1.7, -.55)], 1.08, .62, "panel", WOOD, "varnish", stock=False)
        for z in (.1, .55):                                           # a board where the shelves of the two arms run into each other
            box(m, "ply", (7.36, -1.09, z - .031), (7.87, -.58, z + .011), bevel=0)
        for x in np.arange(-1.1, 7.6, 1.02):
            things.perch(m, x + m.rnd(-.12, .12), .12 + m.rnd(0, .22), 0, .78, m.rnd(0, 90))
        for x in (5.6, .9):
            with m.at(x, -.72, 1.08, turn=180):
                things.taps(m, n=4)
        things.bottles(m, 2.3, 4.4, -.95, 1.08, .26, .5, .2)
        for x in (3.5, -.6):
            box(m, "plastic", (x - .2, -1.05, 1.08), (x + .2, -.72, 1.34), bevel=.02, tint="charcoal")
            box(m, "chrome", (x - .17, -1.02, 1.34), (x + .17, -.95, 1.47), bevel=.006, tint="silver")
    with m.along((SIDE - DEEP, BACKWALL), (LEFT, BACKWALL)):
        backbar(m, 1.9, 10.8)
        with m.at(6.3, 0, 3.95):
            things.marlin(m, 3.3)
        glow(m, "SOGGY", "JOE'S", 6.35, 3.05)


def backbar(m, a, b, deep=.52):
    """Cupboards, a marble shelf, three tiers of bottles in front of an old mirror, pilasters and a cornice with a lamp behind it."""
    mid, thirds = (a + b) / 2, np.linspace(a, b, 4)
    box(m, "gloss", (a, -deep, FLOOR), (b, 0, FLOOR + .94), bevel=.008, cut=1.2, hide="bf", tint=WOOD)
    box(m, "marble", (a - .04, -deep - .04, FLOOR + .94), (b + .04, 0, FLOOR + .98), bevel=.008, hide="f", tint="bone")
    panel(m, "chrome", slab(b - a - .2, 1.35, FLOOR + 1.0) + (a + .1, 0), y=-.02, cut=1.1, tint="#7f8a86")
    for k, (z, y, x0, x1) in enumerate(((FLOOR + 1.07, -.34, a, b), (FLOOR + 1.3, -.22, a, b), (FLOOR + 1.83, -.15, a, b))):
        box(m, "varnish", (x0 + .1, y - .09, z - .05 if k != 1 else z - .2), (x1 - .1, y + .09, z), bevel=.005, hide="f", tint=None)
        for p, q in zip(thirds, thirds[1:]):
            things.bottles(m, p + .16, q - .14, y, z, (.3, .28, .25)[k], .12, .125, labels=k < 2)
    for x in thirds:
        box(m, "varnish", (x - .07, -.3, FLOOR + .98), (x + .07, 0, FLOOR + 2.38), bevel=.01, hide="bf")
    box(m, "varnish", (a - .05, -.36, FLOOR + 2.36), (b + .05, 0, FLOOR + 2.52), bevel=.02, hide="f")
    box(m, "varnish", (a - .1, -.42, FLOOR + 2.52), (b + .1, 0, FLOOR + 2.58), bevel=.015, hide="f")
    for p, q, stuff in ((a + .2, mid - 1, "led"), (mid - 1, mid + 1, "lamp"), (mid + 1, b - .2, "led")):          # one stretch of it is enough to light the bar by
        box(m, stuff, (p, -.27, FLOOR + 2.33), (q, -.22, FLOOR + 2.358), bevel=0, tint="#ffb765")
    for x in (a + .9, mid, b - .9):
        box(m, "chrome", (x - .42, -deep - .012, FLOOR + .1), (x + .42, -deep, FLOOR + .86), bevel=.006, hide="f", tint="silver")
        m.quads("glass", [[(x - .36, -deep - .014, FLOOR + .16), (x + .36, -deep - .014, FLOOR + .16), (x + .36, -deep - .014, FLOOR + .8), (x - .36, -deep - .014, FLOOR + .8)]], tint=(.04, .09, .1), fade=.9)


def glow(m, one, two, x, z):
    """The name again over the bottles, in tube on a dark board between a pair of lamps."""
    box(m, "gloss", (x - 1.3, -.1, z - .27), (x + 1.3, -.02, z + .27), bevel=.012, hide="f", tint="#17211d")
    for word, at, colour in ((one, x - .62, "red"), (two, x + .62, "orange")):
        gas(m, [q for w in moved(lay(word, "roman", fit=(1.05, .3)), at, z) for q in w], colour, -.13, .008, .09, seg=4)


# the stage --------------------------------------------------------------------------------------------------------------

def stage(m):
    """Boards on trestles against the wall of the shop, a red curtain behind, the band's gear on it and their lamps above. They are having a beer."""
    a, b, deep, high = STAGE
    with m.along((LEFT, a), (LEFT, b), FLOOR):
        long = b - a
        box(m, "dark", (0, -deep, 0), (long, 0, high), bevel=.012, cut=.9, hide="bf", tint="#6d5846")
        panel(m, "canvas", slab(long, high - .08, .02), y=-deep - .008, cut=.8, tint="#1d1a1c")
        hangings(m, .05, long - .05, high, 3.5, -.12, "#6e1f22", 15, .05, "canvas", fine=(6, 5))
        rod(m, "iron", (-.1, -.13, 3.52), (long + .1, -.13, 3.52), .02, 8, tint="black")
        board(m, long / 2, 3.05)
        with m.at(long / 2, -.95, high):
            things.kit(m)
        things.amp(m, .6, -.55, high, .7, .95), things.amp(m, long - .55, -.5, high, .62, .6, turn=-8), things.amp(m, long - .5, -.5, high + .6, .5, .34, turn=-8)
        for x, turn in ((.9, 20), (long / 2 + .1, 0), (long - .9, -15)):
            things.mic(m, x, -deep + .55, high, 1.5, turn)
        things.guitar(m, 1.45, -.75, high, 12), things.guitar(m, long - 1.35, -.7, high, -16, "#7c1f1c")
        for x in (.35, long - .35):
            things.amp(m, x, -deep + .2, high, .45, .95, .38)
        lamps(m, long, deep)


def board(m, x, z):
    """What the band plays in front of: a painted cloth with the house's name."""
    writing.flat(m, "canvas", [("#1d2a3a", [[np.array([(x - 1.55, z - .32), (x + 1.55, z - .32), (x + 1.55, z + .32), (x - 1.55, z + .32)])]]),
                               ("butter", moved(lay("SOGGY JOE'S", "western", fit=(2.7, .3), fine=.02), x, z + .09)),
                               ("aqua", moved(lay("live music · wet floor", "script", fit=(1.9, .15), fine=.03), x, z - .19))], -.215)


def lamps(m, long, deep):
    """A bar of stage lamps hung from the ceiling, each with its own colour."""
    rod(m, "iron", (0, -deep - .3, 3.55), (long, -deep - .3, 3.55), .022, 6, tint="black")
    for x in (.3, long - .3):
        rod(m, "iron", (x, -deep - .3, 3.55), (x, -deep - .3, CEIL - FLOOR), .01, 5, end="none", tint="black")
    for x, colour in zip(np.linspace(.5, long - .5, 5), ("red", "blue", "orange", "pink", "aqua")):
        with m.at(x, -deep - .3, 3.4, tip=40):
            lathe(m, "iron", [(.078, 0), (.086, -.06), (.095, -.06), (.085, 0), (.07, .2), (.02, .22)], seg=8, limit=60, tint="black")
            stuff, tint = shine(colour)
            lathe(m, stuff, [(0, .0), (.08, .0)], seg=8, tint=tint)


# tables, and everything overhead ------------------------------------------------------------------------------------------

def company(m):
    """High tables where there is room to get between them, with what the last round left behind."""
    for x, y, seats in ((4.1, 6.9, 3), (6.9, 4.9, 3), (2.9, 4.4, 3), (7.3, 2., 2), (3.3, 1.9, 3)):
        things.hightable(m, x, y, FLOOR, seats)
        things.bottles(m, x - .16, x + .14, y + m.rnd(-.1, .1), FLOOR + 1.06, .23, .35, .12)


def overhead(m):
    """Fans that stir the smoke, flags tied to the joists, a life ring, string lights along the beams."""
    for x, y in ((3.1, 6.3), (7.2, 6.3), (3.1, 2.2), (7.2, 1.4), (-.9, 7.2)):
        fittings.ceiling_fan(m, x, y, CEIL - .2, drop=.55, r=.72, tint="#3a322a", wood="varnish", light=False)
        lathe(m, "led", [(0, -.785), (.05, -.775), (.075, -.74), (.06, -.688)], x, y, CEIL - .2, 12, limit=80, tint="#ffd9a0")
    kinds, k = ("flag_sol", "flag_hueso", "flag_rosa", "flag_dive", "flag_pig", "flag_white", "flag_alpha"), 0
    for y in (7.7, 5.1, .9):
        for x in (-1.9, .2, 2.2, 4.3, 6.3, 8.3):
            if m.chance(.78):
                pennant(m, x + m.rnd(-.2, .2), y + m.rnd(-.15, .15), CEIL - .22, kinds[k % len(kinds)])
            k += 1
    for x in (1.1, 5.2):
        things.bulbs(m, (x + .12, BACKWALL + .4, CEIL - .5), (x + .12, 3, CEIL - .52)), things.bulbs(m, (x + .12, 3, CEIL - .52), (x + .12, FRONT - .5, CEIL - .5))


def signs(m):
    """Tubes before the panes over the doors, and the amber lamps under which one waits for somebody to come out."""
    with m.along((SIDE, FRONT), (WEST, FRONT)):
        for x, one, two, a, b in ((DOORS[0], "COLD", "BEER", "aqua", "yellow"), (DOORS[1], "LIVE", "TONIGHT", "orange", "blue")):
            for word, colour, at, font in ((one, a, -.62, "tube"), (two, b, .55 if len(two) < 6 else .64, "tubescript")):
                gas(m, [q for w in moved(lay(word, font, fit=(1.32 if len(word) > 5 else 1.05, .32)), x + at, 2.97) for q in writing.strokes([w], .32, .02)], colour, .068, .011, .028, closed=False, seg=4)
            box(m, "iron", (x - 1.3, .078, 3.17), (x + 1.3, .094, 3.19), bevel=0, tint="black")
        for x in (DOORS[0] - .9, DOORS[0] + .95, DOORS[1] - .95, DOORS[1] + .9, DOORS[2]):
            with m.at(x, 1.1, 2.72):
                rod(m, "plastic", (0, 0, .2), (0, 0, CEIL - 2.72), .005, 4, end="none", tint="black")
                lathe(m, "lamp", [(0, -.1), (.09, -.085), (.15, .0), (.16, .07), (.1, .16), (.04, .2)], seg=14, limit=70, tint="#ff9a3c"), lathe(m, "brass", [(.1, .158), (.045, .215), (0, .22)], seg=14, tint="gold")


def pennant(m, x, y, z, kind, high=.95):
    """A flag hanging by its long edge from the ceiling, limp, seen from both sides. 24 triangles."""
    (u0, v0, u1, v1), wide, tall, stuff = signs_more.place(kind)
    w, a = high * wide / tall, m.rnd(0, 6)
    s, t = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 3))
    p = np.stack([(s - .5) * w, .05 * np.sin(s * 9 + a) * (1.2 - t), (t - 1) * high], -1)
    with m.at(x, y, z, turn=m.rnd(-9, 9)):
        m.grid(stuff, p, None, np.stack([u0 + (u1 - u0) * s, v0 + (v1 - v0) * t], -1))


# the shirt shop -------------------------------------------------------------------------------------------------------------

def shop(m):
    """Shirts folded, hung and nailed up as far as the ceiling, a counter with a till, and a tube in the window that says what they are."""
    x0, y1 = WEST + DEEP, FRONT - DEEP
    with m.along((LEFT - .1, SHOP), (x0, SHOP)):
        long = LEFT - .1 - x0
        panel(m, "ply", slab(long, CEIL + .03 - FLOOR, FLOOR), cut=1.1, tint="#c6b18c")
        racks(m, .15, long - .15, 3)
        for x in np.linspace(.7, long - .7, 5):
            tee(m, x, -.16, 3.25, m.pick(("aqua", "coral", "butter", "white", "orange", "conch", "seafoam")), turn=0)
    with m.along((x0, SHOP), (x0, y1)):
        panel(m, "ply", slab(y1 - SHOP, CEIL + .03 - FLOOR, FLOOR), cut=1.1, tint="#c6b18c")
        racks(m, .36, 3.4, 3)
        for x in np.linspace(.7, 4.2, 3):
            tee(m, x, -.16, 3.25, m.pick(("sky", "red", "white", "navy", "mustard")), turn=0)
    with m.along((LEFT - .1, y1), (LEFT - .1, SHOP)):
        hole = [(y1 - THROUGH[1], 0, y1 - THROUGH[0], 2.4)]
        panel(m, "ply", slab(y1 - SHOP, CEIL + .03 - FLOOR, FLOOR), hole, cut=1.1, tint="#c6b18c")
        for x in (3.1, 4.2):
            tee(m, x, -.16, 2.0, m.pick(("aqua", "coral", "butter", "orange")), turn=0)
    jambs(m)
    with m.at(0, 0, FLOOR):
        counter(m, [(-7.3, SHOP + 1.9), (-5., SHOP + 1.9)][::-1], .98, .5, "boards", "#3a6f73", "varnish", rail=False, stock=False)
        box(m, "plastic", (-6.5, SHOP + 1.5, .98), (-6.1, SHOP + 1.85, 1.24), bevel=.02, tint="charcoal")
        rail(m, -7.6, 7.2), rail(m, -4.5, 5.4, 90)
    for x in (-7.6, -4.9):
        strip_light(m, x, 6.3, CEIL - .02)
    with m.along((SIDE, FRONT), (WEST, FRONT)):
        gas(m, [q for w in moved(lay("SHIRTS", "tube", .3), DOORS[2], 2.98) for q in writing.strokes([w], .3, .02)], "pink", .3, .01, .028, closed=False, seg=4)


def jambs(m):
    """The sides and the head of the way through the wall between the two rooms."""
    a, b = THROUGH
    for y, s in ((a, 1), (b, -1)):
        box(m, "gloss", (LEFT - .13, min(y, y + s * .07), FLOOR), (LEFT + .03, max(y, y + s * .07), 2.4), bevel=.008, hide="b", tint=GREEN)
    box(m, "gloss", (LEFT - .13, a, 2.33), (LEFT + .03, b, 2.42), bevel=.008, tint=GREEN)


def racks(m, a, b, tiers):
    """Shelves of folded shirts from a to b, as high as one can reach."""
    for k in range(tiers + 1):
        box(m, "ply", (a, -.34, FLOOR + .35 + k * .55), (b, 0, FLOOR + .375 + k * .55), bevel=.003, cut=3., hide="f", tint="#d8c9a6")
    for k in range(tiers):
        for x in np.arange(a + .2, b - .1, .35):
            if m.chance(.9):
                folded(m, x, -.17, FLOOR + .375 + k * .55, int(m.rnd(3, 6.5)))


def folded(m, x, y, z, n):
    """Shirts folded into a pile, none quite square on the one below. 8 triangles each."""
    for k in range(n):
        u, v = x + m.rnd(-.012, .012), y + m.rnd(-.012, .012)
        box(m, "canvas", (u - .125, v - .15, z + k * .055), (u + .125, v + .14, z + k * .055 + .05), bevel=0, hide="bf", tint=m.pick(SHIRTS), vary=.06)


def rail(m, x, y, turn=0., long=1.5):
    """A rail on castors with shirts on hangers, each in its own size. 60 triangles a shirt."""
    with m.at(x, y, 0, turn=turn):
        for s in (-1, 1):
            tube(m, "chrome", [(s * long / 2, -.25, .04), (s * long / 2, 0, .12), (s * long / 2, 0, 1.5)], .016, 6, tint="silver"), rod(m, "chrome", (s * long / 2, 0, .12), (s * long / 2, .25, .04), .016, 6, tint="silver")
        rod(m, "chrome", (-long / 2, 0, 1.5), (long / 2, 0, 1.5), .016, 6, tint="silver")
        for k, u in enumerate(np.arange(-long / 2 + .1, long / 2 - .05, .11)):
            with m.at(u, 0, 1.46, turn=90 + m.rnd(-9, 9)):
                cloth.garment(m, "shirt", tint=m.pick(("coral", "aqua", "butter", "white", "sky", "orange", "navy", "seafoam", "conch")))


