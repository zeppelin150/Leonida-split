"""The quiet rooms of Casa Salina: a bedroom that looks at the sea stair, a bathroom with a basin cut from one stone, and the room on the roof."""
import math

import numpy as np

from parts import cloth, furniture, furniture_light, gardens, household, lamps, rooms as glimpses
from parts.household_more import guitar, sandals, telescope
from parts.mouldings import blocks
from shop.solids import box, lathe, rod, tube

from . import owned_rooms as own, owned_things as made
from .owned_modern_plan import BRONZE, CEIL, FLOOR, PARTING, PINK, ROOF, SALT, SEA, TEAK, UPPER, WET, WHITE, X1, Y0, Y1
from .owned_modern_rooms import CLAY, LINEN, horizon, salt_pans

# half a circle in front and two straight sides back to the wall: the outline of the bowl in the bathroom, seen from above
OVAL = [(1, -1)] + [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 13)] + [(-1, -1)]
DOOR, BATH = (-1.2, -.2, FLOOR, 2.7), (9.0, 9.95, FLOOR, 2.7)          # from the great room into the bedroom (y), from there to the bath (x)


def rooms(m):
    partitions(m)
    with m.at(0, 0, FLOOR):
        bedroom(m), soft(m), dressing(m), bath(m), washing(m)


def partitions(m, t=.07):
    """The wall between the great room and the bedroom, and the one between bedroom and bath."""
    a, b = (PARTING, Y0), (PARTING, Y1)
    both(m, a, b, [(DOOR[0] - Y0, FLOOR, DOOR[1] - Y0, DOOR[3])], t, WHITE), both(m, (PARTING + t, WET), (X1, WET), [(BATH[0] - PARTING - t, FLOOR, BATH[1] - PARTING - t, BATH[3])], t, WHITE)


def both(m, a, b, near, t, tint):
    """A wall from a to b with both its faces; near are its holes as one sees them with a on the left."""
    a, b = np.array(a, float), np.array(b, float)
    long = math.dist(a, b)
    n = np.array([b[1] - a[1], a[0] - b[0]]) / long * t
    far = [(long - r, low, long - l, high) for l, low, r, high in near]
    for p, q, holes in ((a + n, b + n, near), (b - n, a - n, far)):
        with m.along(tuple(p), tuple(q)):
            own.plain(m, long, FLOOR, CEIL, holes, tint, skirt=.07)
            for hole in holes:
                own.jambs(m, hole, 0, t + .001, tint, "lrt", "smooth")


def bedroom(m):
    """A low bed against a board of teak as wide as the room, linen, and a painting over it."""
    y = -4.95
    box(m, "teak", (7.3, y - .05, 0), (X1, y + .05, 2.35), bevel=.004, tint=TEAK)
    blocks(m, "teak", [(7.3 + .148 * k, y + .05, .0) for k in range(20)], [(7.3 + .148 * k + .135, y + .072, 2.35) for k in range(20)], "lrf", "#c4ab8a", .09, grain=True)
    box(m, "teak", (7.5, y + .07, .08), (9.7, -2.75, .26), bevel=.01, tint="#b08a66")
    cloth.cushion(m, 8.6, -3.83, .26, 1.95, 2.1, .24, tint=SALT, soft=.1, pinch=0)
    for s, paint in ((-.5, SALT), (.5, SALT)):
        cloth.cushion(m, 8.6 + s, -4.55, .52, .8, .46, .16, tint=paint, tip=32), cloth.cushion(m, 8.6 + s * .8, -4.3, .55, .5, .4, .13, tint=PINK if s < 0 else SEA, tip=48, plain=True)
    with m.at(8.6, -3.0, .5):
        cloth.towel(m, 0, 0, -.06, 0, 2.05, .5, .55, .04, tint="#b9cfc9", second=SALT)
    for s in (-1, 1):
        box(m, "teak", (8.6 + 1.3 * s - .2, y + .08, .3), (8.6 + 1.3 * s + .2, y + .45, .36), bevel=.004, tint="#b08a66"), lathe(m, "led", [(0, 0), (.08, .02), (.1, .1), (.07, .18), (0, .2)], 8.6 + 1.3 * s, y + .27, .362, 12, tint="#e6c48a")
    furniture.rug(m, 8.4, -2.6, 0, 3.0, 2.2, 0, "burlap", "#cdbb98", fringe=None)
    with m.along((PARTING + .07, Y0), (PARTING + .07, DOOR[0])):
        own.framed(m, 6.6, 1.6, 1.1, 1.3, lambda m, w, h: salt_pans(m, w, h, 3, 4), "teak", TEAK, y=0, margin=0)
    club(m, 7.4, -1.9 + 1.5, 150), own.standard_lamp(m, 7.2, .1, 0, 1.6, "#e6d3ae", "iron")
    with m.along((X1, WET - .07), (PARTING + .07, WET - .07)):
        own.framed(m, 2.4, 1.6, 1.5, .8, horizon, "teak", TEAK, y=0, margin=0)


def soft(m):
    """What makes the bedroom soft: linen at the window, a bench with a throw and a book at the end of the bed, flowers."""
    with m.along((X1, Y1), (X1, Y0)):          # x = 4.25 - y
        for x, s in ((5.55, -1), (10.0, 1)):
            with m.at(x, -.1, 0):
                cloth.drape(m, .55, 3.15, 1.8, 0, s, tint="#efe8d8")
        box(m, "steel", (5.2, -.12, 3.16), (10.4, -.085, 3.18), bevel=0, tint=BRONZE)
    with m.at(8.6, -2.35):
        box(m, "teak", (-.75, -.2, .38), (.75, .2, .43), bevel=.008, tint="#b08a66")
        for s in (-.6, .6):
            box(m, "teak", (s - .025, -.18, 0), (s + .025, .18, .38), bevel=0, hide="tb", tint="#b08a66")
        household.folded(m, -.4, 0, .43, 4, 2, .42, .3), sandals(m, .2, .42, 0, 170, "tan")
        box(m, "smooth", (.2, -.1, .43), (.42, .12, .455), bevel=0, tint="#33506a")
    own.vase(m, 7.3, -4.68, .36, .22, .07, SEA, lambda m: gardens.tuft(m, "oats", ((0, 0, -.02), (.03, .02, 0)), .45, 3))


def club(m, x, y, turn, tint=CLAY):
    """A low armchair: a shell of bent ply with two cushions in it."""
    with m.at(x, y, 0, turn=turn):
        for s in (-.33, .33):
            tube(m, "steel", [(s, .3, .0), (s, .28, .34), (s, -.3, .3), (s, -.36, 0)], .012, 6, tint=BRONZE)
        cloth.cushion(m, 0, .02, .3, .68, .66, .16, tint=tint, soft=.18, pinch=0), cloth.cushion(m, 0, -.24, .45, .68, .55, .15, tint=tint, soft=.2, pinch=0, tip=-68)


def dressing(m):
    """Behind the board of the bed: open rails and shelves with clothes, a case that is packed."""
    with m.along((X1, Y0), (PARTING + .07, Y0)):
        made.cupboards(m, .05, 3.5, .58, .08, 2.5, "#d8cdb9", panels=False, width=.69)
    cloth.cushion(m, 7.6, -7.0, 0, .62, .34, .36, tint="#3d4a40", turn=80, soft=.7, pinch=.02), guitar(m, 9.9, -5.3, 0, 205, 10)
    with m.at(7.4, -5.6):
        gardens.potted(m, "snake", "glazed", tint=SALT)


def bath(m):
    """Walls of sea-green tiles up to the slot of the window, a tub one steps down to, and a basin cut out of a block."""
    with m.along((PARTING + .07, Y1 - .001), (X1, Y1 - .001)):
        m.quads("tiles", [[(0, -.008, 0), (X1 - PARTING, -.008, 0), (X1 - PARTING, -.008, 2.04), (0, -.008, 2.04)]], tint="#7fb5ae")
    with m.at(8.5, Y1 - .55):
        box(m, "travertine", (-.95, -.45, 0), (.95, .42, .56), bevel=.01, hide="b", tint="#e2d8c6")
        box(m, "gloss", (-.82, -.33, .561), (.82, .32, .564), bevel=0, hide="b", tint="#dfe9e6"), box(m, "water", (-.8, -.31, .566), (.8, .3, .568), bevel=0, hide="lrfkb", tint="#9fd4cf", fade=.6)
        tube(m, "brass", [(1.02, 0, 0), (1.02, 0, .82), (.95, 0, .9), (.75, 0, .88)], .014, 7, tint="gold")
    with m.along((PARTING + .07, WET + .07), (PARTING + .07, Y1)):
        with m.at(1.7, 0):
            box(m, "travertine", (-.7, -.5, .58), (.7, 0, .8), bevel=.01, tint="#e9e0cf"), box(m, "smooth", (-.4, -.42, .801), (.4, -.14, .803), bevel=0, hide="b", tint="#b9ae98")
            rod(m, "brass", (0, 0, 1.0), (0, -.2, 1.0), .013, 7, tint="gold"), rod(m, "brass", (0, -.2, 1.005), (0, -.2, .95), .013, 7, tint="gold")
            with m.facing((0, -.02, 1.65), (1, 0, 0), (0, 0, 1)):
                lathe(m, "chrome", [(0, .012), (.42, .012), (.42, 0)][::-1], seg=28, tint="#dfe6e6"), lathe(m, "brass", [(.418, 0), (.435, .0), (.435, .02), (.41, .02)], seg=28, tint="gold")
            household.folded(m, -.45, -.25, .8, 0, 2, .3, .24)
    cloth.dropped(m, 8.4, 2.6, .01, 1.2, .7, "plain", SALT, crumpled=.05, second=SEA, stripes="ends")
    lamps.bowl(m, 8.4, 2.2, CEIL - FLOOR, .16, .12)
    with m.at(9.8, 3.1):
        gardens.potted(m, "fern", "glazed", tint=SEA, plain=True)


def washing(m):
    """The closet by the door, and towels on a ladder."""
    with m.at(7.25, WET + .07, turn=180):
        for lo, hi, grow in ((.1, .4, (.62, .8, .95, 1.)), (.402, .425, (1.03, 1.05, 1.05, 1.03))):          # a bowl that hangs on the wall, round in front; its lid
            zs = np.linspace(lo, hi, 4)
            rings = [[(.19 * g * u, -.3 - (.27 * g if v > 0 else .3) * v, z) for u, v in OVAL[::-1]] for g, z in zip(grow, zs)]
            m.grid("gloss", rings, tint="white")
            m.quads("gloss", [[a, b, (0, -.3, hi), (0, -.3, hi)] for a, b in zip(rings[-1], rings[-1][1:] + rings[-1][:1])], tint="white")
        box(m, "brass", (-.1, -.018, .95), (.1, 0, 1.08), bevel=.004, hide="f", tint="gold")
    with m.along((X1, Y1), (X1, WET + .07)):          # x = 4.25 - y
        for s in (2.3, 2.75):
            rod(m, "teak", (s, -.3, 0), (s, -.02, 1.9), .016, 6, tint="#b08a66")
        for k in range(5):
            z = .35 + .33 * k
            rod(m, "teak", (2.3, -.3 + .147 * z, z), (2.75, -.3 + .147 * z, z), .011, 6, tint="#b08a66")
        for z, tint in ((1.34, SALT), (.68, PINK)):
            cloth.towel(m, 2.52, -.3 + .147 * z, z + .012, 0, .36, .03, .3, .03, tint=tint)


def upstairs(m):
    """The room on the roof, for the evenings: a day bed, a telescope, a bar on wheels, and the best painting in the house."""
    x0, x1, y0, y1, top = UPPER
    z = ROOF + .06
    with m.at(0, 0, z):
        furniture.rug(m, -5.6, -5.7, 0, 3.4, 2.3, 0, "kilim", "#8fb3ae", "#e9dcc2")
        furniture_light.sofa(m, -6.0, -8.3, 0, 3.0, 0, LINEN, "teak", TEAK, (PINK, SEA, "#d9a441")), club(m, -3.6, -6.2, 60, SEA), club(m, -8.5, -5.6, -70)
        box(m, "travertine", (-6.5, -6.6, .24), (-5.2, -5.9, .32), bevel=.01, tint="#e9e0cf"), box(m, "iron", (-6.2, -6.4, 0), (-5.5, -6.1, .24), bevel=0, hide="tb", tint="#2a2724")
        glimpses.cups(m, -5.6, -6.2, .32, .09, 8), own.bowl(m, -6.1, -6.25, .32, .14, .06, CLAY)
        telescope(m, -8.7, -4.2, 0, 20, "#d9d6cc", "#4b4138", 16)
        own.standard_lamp(m, -8.9, -8.3, 0, 1.6, "#e6d3ae", "iron")
        with m.along((x0, y0), (x0, y1)):
            own.framed(m, 2.9, 1.45, 2.6, 1.3, salt_pans, "teak", TEAK, y=0, margin=0)
        with m.along((x1, y0), (x0, y0)):
            own.framed(m, 3.5, 1.75, 1.9, .85, horizon, "teak", TEAK, y=0, margin=0)
        with m.along((x1, y1), (x1, y0)):
            for h in own.bookcase(m, 1.6, 4.4, .0, 1.9, .3, 5, "teak", TEAK):
                own.books(m, 1.66, m.rnd(2.6, 4.3), -.03, h, .29)
    lamps.downlights(m, tuple((x, -6.2, top) for x in (-8., -4.)), .06, lights=False)
