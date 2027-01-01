"""What the people in the Cigar Baron's House have left about: the signs, the great cigar over the steps, the cigar roller's table, the hall, the court."""
import math

import numpy as np

from parts import cloth, fittings, furniture, gardens, plants, props, rooms, signs_more
from parts.wear import stain
from shop.outline import circle, rounded
from shop.solids import beam, box, floor, lathe, plate, rod

from . import lm_houses2_cigar_life as life
from .lm_houses2_cigar import BAYS, FLOOR, FRONT, HALL, HIGH, HX, INB, INF, INX, PB, PF, PX, UPPER
from .lm_houses2_cigar_porch import HEAD, LINE, RAIL
from .lm_houses2_things import crate, lettered, onion_lantern, tall_palm

LEAF, WRAP, RED, GOLD, CREAM = "#7a4f2a", "#6a3f22", "#8f2a22", "#e0b04a", "#efe3c4"


def things(m):
    from .lm_houses2_cigar_garden import garden
    names(m)
    great_cigar(m, 0, LINE, 3.6)
    lower_veranda(m)
    upper_veranda(m)
    hall(m)
    court(m)
    garden(m)


# its names --------------------------------------------------------------------------------------------------------

def names(m):
    """A board sawn like the band of a cigar on the rail over the steps, and the hairdresser's between the windows of the corner room."""
    half, h, a, b = 1.19, .2, .45, .39
    arc = np.linspace(math.asin(h / b), math.pi - math.asin(h / b), 13)
    top = np.stack([a * np.cos(arc), b * np.sin(arc)], -1)
    band = np.concatenate([[(half, -h), (half, h)], top, [(-half, h), (-half, -h)], -top])
    crown = [[np.array([(-.15, 0), (.15, 0), (.2, .19), (.1, .09), (0, .22), (-.1, .09), (-.2, .19)]) + (0, .05)]] + [[circle(.022, 8, x, z + .05)] for x, z in ((.2, .205), (0, .237), (-.2, .205))]
    with m.at(0, LINE + .07, UPPER + .46, turn=180):
        lettered(m, band, [("CIGAR", "carved", GOLD, -.79, 0, .62, .25), ("BARON'S", "carved", GOLD, .79, 0, .64, .25), ("1889", "slab", GOLD, 0, -.16, .3, .12)], RED, GOLD, more=[(GOLD, crown)], back=True)
    with m.at(0, LINE + .08, UPPER - .21, turn=180):
        lettered(m, rounded(2.0, .26, .06, 2), [("HOUSE", "carved", GOLD, -.68, 0, .5, .17), ("rooms by the week", "script", CREAM, .3, 0, 1.2, .15)], RED, GOLD)
    with m.along((HX, FRONT), (-HX, FRONT)), m.at(HX - (BAYS[0] + BAYS[1]) / 2, -.03, 4.2):
        lettered(m, rounded(1.9, .72, .12, 3), [("SALÓN LOLA", "retro", "#c2306a", 0, .1, 1.68, .3), ("peinados, uñas, chismes", "hand", "#2d6f78", 0, -.2, 1.5, .13)], "#f2dcc6", "#c2306a", age=.6)
        for s in (-1, 1):
            stain(m, "drip", s * .8, -.36, .2, .7, .5, .006)


def great_cigar(m, x, y, z, long=2.1, r=.15):
    """Two metres of cigar on two rods over the steps. Its ember is a lamp: when that comes on, there is a bed free. 420 triangles."""
    with m.at(x + long / 2, y, z, lean=-90 + m.rnd(-1.5, 1.5)):
        body = [(0, 0), (.3, .004), (.55, .05), (.86, .2), (1., .45), (1., long - .26), (.97, long - .25)]
        lathe(m, "bare", [(r * a, h) for a, h in body], seg=14, limit=40, tint="#9a6236")
        for k in range(5):                                  # the wrapper leaf goes round it on the slant
            beam(m, "bare", (-.02, -r - .001, .4 + k * .33), (.05, -r - .001, .62 + k * .33), .012, .004, bevel=0, hide="b", tint=WRAP)
        lathe(m, "neon_orange", [(r * .965, long - .25), (r * .965, long - .215)], seg=14, limit=40)
        lathe(m, "cement", [(r * .97, long - .215), (r * .9, long - .12), (r * .93, long - .05), (r * .6, long), (0, long + .004)], seg=14, limit=50, tint="#b9b4ab")
        for a, b, out, paint in ((.6, .96, .004, RED), (.6, .635, .007, GOLD), (.925, .96, .007, GOLD)):
            lathe(m, "gloss", [(r, a), (r + out, a), (r + out, b), (r, b)], seg=14, limit=40, tint=paint)
        for h in (.5, long - .5):
            rod(m, "iron", (r * .96, 0, h), (.4, 0, h), .007, 5, end="none", tint="black")
            lathe(m, "iron", [(r + .002, h - .015), (r + .008, h - .015), (r + .008, h + .015), (r + .002, h + .015)], seg=14, limit=40, tint="black")
    with m.at(x + .15, y, z, turn=180), m.at(0, -r - .006, 0):
        plate(m, "gloss", circle(.1, 12), .006, tint=GOLD)


# the verandas -------------------------------------------------------------------------------------------------------

def hands(m, a, b, count, long=.55, leaves=6, leaf="beech", tint=None, cord=True, broad=.95):
    """Hands of tobacco hung on a cord to dry. 26 triangles a hand. broad: how wide a leaf's picture is for its length."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    at = np.repeat(a + (b - a) * ((np.arange(count) + .5) / count)[:, None], leaves, 0)
    round_ = np.arange(len(at)) * 2 * math.pi / leaves + m.dice.uniform(-.4, .4, len(at))
    out = np.stack([np.cos(round_), np.sin(round_), 0 * round_], -1)
    size = long * m.dice.uniform(.75, 1.1, len(at))
    plants.cards(m, leaf, at + out * .012, out * .17 - (0, 0, 1), out, size, size * broad, .3, .35, 1, m.dice.uniform(.5, 1., len(at)), tint=tint)
    if cord:
        rod(m, "rope", a, b, .005, 4, end="none", tint="tan")
    for p in at[::leaves]:
        rod(m, "rope", p + (0, 0, .012), p - (0, 0, .05), .014, 5, tint="sand")


def lower_veranda(m):
    """Two rockers on one side of the steps, and on the other the table of the last man who still rolls cigars here."""
    onion_lantern(m, 0, LINE - 1.05, UPPER - .2, .3, .95, "black", False)
    for x, y, turn in ((3.25, 7.95, 14), (2.0, 7.75, -12)):
        props.prop(m, "rocker", x, y, FLOOR, turn, light=True)
    with m.at(2.62, 7.62, FLOOR):
        lathe(m, "varnish", [(.16, 0), (.03, .05), (.03, .48), (.2, .5), (.2, .525), (0, .525)], seg=10, limit=40)
        box(m, "gloss", (-.1, -.07, .525), (.08, .06, .6), bevel=.003, tint=CREAM), box(m, "gloss", (-.103, -.073, .585), (.083, .063, .604), bevel=.002, tint=RED)
    roller(m, -2.65, 8.2, FLOOR)
    hands(m, (-1.55, LINE - .3, 3.93), (-3.75, LINE - .3, 3.93), 10)
    box(m, "rope", (-.5, 7.16, FLOOR + .003), (.5, 7.72, FLOOR + .024), bevel=.006, tint="#a08255")
    for x, plant in ((1.74, "fern"), (-1.74, "geranium")):
        with m.at(x, 8.75, FLOOR):
            gardens.potted(m, plant, plain=True)


def roller(m, x, y, z):
    """A table with a raised edge, his board and knife, what he has rolled since breakfast, and the leaf he had in his hands. He is at lunch."""
    with m.at(x, y, z):
        for a in (-.58, .58):
            for b in (-.27, .27):
                beam(m, "varnish", (a, b, 0), (a, b, .72), .055, .055, bevel=0, end="none")
        box(m, "varnish", (-.66, -.34, .72), (.66, .34, .76), bevel=.006)
        box(m, "varnish", (-.66, .3, .3), (.66, .335, .86), bevel=.006, tint="tan")
        with m.at(0, .335, .55, turn=180):
            lettered(m, rounded(1.16, .34, .05, 2), [("PUROS", "western", RED, 0, .03, .8, .18), ("hechos a mano", "script", "#4a3020", 0, -.115, .62, .08)], CREAM, None, thick=.012)
        box(m, "bare", (-.24, -.3, .76), (.24, .06, .785), bevel=.004, tint="tan")
        for k in range(6):
            rod(m, "varnish", (-.5 + .034 * k, -.12 + m.rnd(-.01, .01), .778), (-.5 + .034 * k, .05, .778), .014, 6, tint=LEAF)
        lathe(m, "varnish", [(.085, .76), (.085, .93), (0, .93)], .46, .02, 0, 10, limit=40, tint=LEAF), lathe(m, "gloss", [(.088, .82), (.088, .86)], .46, .02, 0, 10, limit=40, tint=GOLD)
        box(m, "bare", (.18, .1, .76), (.42, .28, .86), bevel=.003, tint="tan"), box(m, "iron", (.02, -.2, .785), (.15, -.12, .789), bevel=0, tint="silver")
        plants.cards(m, "beech", [(-.15, -.2, .79), (-.05, -.1, .793), (.36, -.2, .768)], [(1, .3, 0), (.8, -.5, 0), (-.4, 1, 0)], [(0, 0, 1)] * 3, .42, .4, .1, .1, 1, .8)
    rooms_chair(m, x + .1, y - .62, z, 8)


def rooms_chair(m, x, y, z, turn):
    """A plain chair with its back to the wall."""
    with m.at(x, y, z, turn=180 + turn):
        rooms.chair(m, stuff="varnish", tint="#b98a58")


def upper_veranda(m):
    """Two lanterns by the door, and a rug on the rail that somebody has been beating."""
    with m.along((HX, FRONT), (-HX, FRONT), UPPER):
        for s in (-1, 1):
            fittings.coach_lantern(m, HX + s * 1.18, 0, 2.05, .42)
    cloth.towel(m, 2.68, LINE, UPPER + RAIL + .005, 0, 1.3, .78, .62, .055, "kilim", None, None, None)
    for x in (-2.65, 2.65):
        gardens.hanging_basket(m, x, LINE - .22, HEAD + .02, "fern", .36, .42, plain=True)
    with m.at(3.55, 7.5, UPPER):
        gardens.potted(m, "snake", plain=True)


# the hall and the court ---------------------------------------------------------------------------------------------

def hall(m):
    """A lamp, a runner, ten letter boxes, and the notices everybody has to read on the way out."""
    rooms.pendant(m, 0, (INF + FRONT) / 2, HIGH - .95, .95, .2, "bottle")
    furniture.rug(m, 0, (INF + FRONT) / 2, FLOOR + .004, .95, 3.1, 0, "kilim", "red", "cream", fringe=None)
    with m.along((-HALL, INF), (-HALL, FRONT), FLOOR), m.at(2.55, -.02, 1.5):
        box(m, "varnish", (-.62, -.06, -.27), (.62, 0, .27), bevel=.008, hide="f")
        for k in range(10):
            x, z = -.48 + .24 * (k % 5), .125 - .25 * (k // 5)
            box(m, "brass", (x - .105, -.072, z - .11), (x + .105, -.05, z + .11), bevel=.003, hide="f", tint="gold")
            m.quads("dark", [[(x - .06, -.0745, z + .05), (x + .06, -.0745, z + .05), (x + .06, -.0745, z + .068), (x - .06, -.0745, z + .068)]], tint="black")
    with m.along((-HALL, INF), (-HALL, FRONT), FLOOR):
        signs_more.posted(m, .98, 1.75, 1.62, .8, 3, ("poster_domino", "notice", "poster_music"), y=-.004)
    with m.along((HALL, FRONT), (HALL, INF), FLOOR):
        fittings.extinguisher(m, 2.9, 0, 1.0)


def court(m):
    """Bricks, a well with a wheel over it, a palm that has grown out of the roof, leaf hung up to dry, and everybody's washing."""
    floor(m, "brickfloor", [(-INX, INB), (INX, INB), (INX, INF), (-INX, INF)], FLOOR - .03, cut=1.2, tint="#f6e8d6")
    life.well(m, 0, -1.15, FLOOR - .03)
    life.palm_ring(m, -2.75, -1.5, FLOOR - .03, lambda: tall_palm(m, 9.15, .7, 14, 2.15, .13, shaft=False, nuts=5))
    for y, x0, x1 in ((PB - .3, 1.3, -1.3), (PB + .35, 4.1, 1.6)):
        hands(m, (x0, y, 4.05 if y < PB else 3.95), (x1, y, 4.05 if y < PB else 3.95), 9)
    for x, y, turn, tone in ((1.95, INB + .45, 3, "tan"), (1.9, INB + .46, -6, "#b58d5c"), (2.75, INB + .42, 9, "#c9a87a")):
        crate(m, x, y, FLOOR - .03 + (.4 if tone == "#b58d5c" else 0), turn, .62, .45, .39, tone)
    cloth.washing(m, (PX - .05, .6, UPPER + 2.0), (-PX + .05, .6, UPPER + 2.05), .3, full=.62)
    for x, y, plant in ((PX - .5, PF - .45, "croton"), (1.5, PF - .5, "snake"), (-PX + .35, PB + .4, "aloe"), (-1.55, PB + .42, "croton"), (PX - .4, -2.9, "fern")):
        with m.at(x, y, FLOOR - .03, turn=m.rnd(0, 360)):
            gardens.potted(m, plant, plain=True)
    _court_lamps(m)


def _court_lamps(m):
    """Bare bulbs on the two beams across from one another."""
    for x, y in ((0, PB - .35), (PX + .6, (PF + PB) / 2)):
        fittings.bulb(m, x, y, UPPER - .05, .045, .35)
