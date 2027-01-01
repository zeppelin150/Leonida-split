"""The back of the Old Costume House, the side nobody photographs: a cafe in the gallery, its kitchen boarded into two of the arches, costumes airing in two others, the
cellar door, the coolers, the bins and what the electrician left.

The arches are counted from the left as one sees them from behind. Most of it is drawn in the back wall's own frame, where x runs from 0 at the left corner and -y is out.
"""
import numpy as np

from parts import fittings, gardens, plants, props, rooftop
from parts.arcades import bays
from parts.birds import cock
from parts.cloth import garment
from parts.rooms import cell, pane
from parts.wear import stain
from parts.windows import awning
from shop import letters
from shop.outline import grow, oblong
from shop.solids import beam, box, lathe, rod, tube

from .lm_brick_house_porch import threshold
from .lm_brick_plan import BB, BX, CORNER, FLOOR, GRANITE, OLIVE, PB, PIER, PX, RAIL, SPRING
from .lm_brick_work import plate, square, up

IRON, GREY, GREEN = "#23262a", "#a8a196", "#47543a"
SHUT, OPEN = (8, 9), 7                                           # the kitchen's arches, and the one without a parapet, where the stairs come up
FOOT, WIDE = PB - .12, 1.15                                     # where the stairs begin to stand off the wall, and how wide they are


def back(m):
    service_stairs(m)
    with m.along((-PX, PB), (PX, PB)):
        kitchen(m)
        cellar(m, PX - 9.36)
        bustle(m)
        airing(m)
        wires(m)
        with m.at(.35, -.1, 0):
            plants.bougainvillea(m, [(0, 0, 0), (.02, -.02, 1.4), (.05, -.03, 2.9), (.3, .05, 3.9), (1.2, .1, 4.6), (2.3, .12, 5.1)], None, "white", .4, .7, .35, plain=True)
    stores(m)


def arches():
    """Left and right edge of each arch, in the wall's frame."""
    return bays(2 * PX, [1] * 10, PIER, CORNER)


def middle(k):
    return sum(arches()[k]) / 2


# the cafe --------------------------------------------------------------------------------------------------------------

def service_stairs(m):
    """Concrete steps along the back wall up to the open arch, with a pipe rail."""
    a, b = (x - PX for x in arches()[OPEN])
    count, going = 11, .28
    rise, y0, y1 = FLOOR / count, FOOT - WIDE, FOOT
    box(m, "concrete", (a - .15, y0, -.6), (b + .1, y1 + .02, FLOOR), bevel=.012, hide="f", cut=1.3, tint=GREY)
    for k in range(count - 1):
        x = a - .15 - k * going
        box(m, "concrete", (x - going, y0 + .004 * (k + 1), -.6), (x + .03, y1, FLOOR - (k + 1) * rise), bevel=.01, hide="frb", cut=1.4, tint=GREY)          # runs on behind the one above it, each a hair further back
    with m.at(0, PB, 0, turn=180):
        threshold(m, -b, -a, .115)
    foot = a - .15 - (count - 1) * going
    line = [(b + .05, y1, 0), (b + .05, y0 + .05, 0), (a - .15, y0 + .05, 0), (foot, y0 + .05, rise - FLOOR)]
    with m.at(0, 0, FLOOR):
        fittings.pipe_rail(m, line, .95, 2, .021, 1.5, "#50565a", False, 6)


def bustle(m):
    """The cafe: its name on the side of the landing, a striped awning over the way in, tables behind the parapet, ferns in the arches and flowers on the sill."""
    a, b = arches()[OPEN]
    with m.at((a + b) / 2, -.12 - WIDE - .002, FLOOR * .53):
        name(m, b - a - .1, 1.24)
    awning(m, b - a + .62, 1.3, .62, GREEN, "cream", .27, .2, .03, (a + b) / 2, up(87), -.07)
    for k in (3, 4, 5, 6):
        gardens.hanging_basket(m, middle(k), .25, SPRING + 1.07, "fern", plain=True)
    for k in (4, 5):
        with m.at(middle(k), .32, RAIL + .2):
            gardens.window_box(m, 1.5, "geranium", OLIVE, "ivy", plain=k == 4)
            box(m, "paint", (-.75, -.002, -.17), (.75, .016, .004), bevel=0, hide="b", tint=OLIVE)          # its back, which a wall would hide
        props.prop(m, "table_cafe", middle(k) + .1, 1.25, FLOOR, turn=20 * k, light=True)
        for s in (-1, 1)[k - 4:]:
            props.prop(m, "chair_cafe", middle(k) + .1 + s * .72, 1.3, FLOOR, turn=-90 * s + m.rnd(-14, 14), light=True)


def name(m, w, h):
    """Painted straight on the concrete, and the rain has been at it."""
    edge = oblong(w, h)
    arrow = np.array([(.3, .035), (-.16, .035), (-.16, .1), (-.32, 0), (-.16, -.1), (-.16, -.035), (.3, -.035)]) + (0, .19 - h / 2)          # to the foot of the steps
    words = [letters.moved(letters.lay(t, font, fit=(w * wide, h * high), fine=.06), 0, h * at) for t, font, wide, high, at in
             (("COFFEE AT", "block", .5, .11, .36), ("THE BUSTLE", "slab", .84, .28, .11), ("UP IN THE GALLERY", "block", .7, .11, -.18))]
    m.quads("paint", np.insert(edge, 1, 0, axis=1)[None], tint=GREEN)
    letters.flat(m, "paint", [("cream", [[grow(edge, -.04), grow(edge, -.06)[::-1]]]), *(("cream", t) for t in words), ("butter", [[arrow]])], -.002)
    for x in (-.8, .3, .95):
        stain(m, "drip", x, h / 2 + .05, m.rnd(.2, .5), m.rnd(.5, 1.), m.rnd(.35, .6), -.003)


# the kitchen --------------------------------------------------------------------------------------------------------------

def kitchen(m):
    """Two arches shut with boards: a louvre in one, a window in the other, a hood for the smell, and the coolers on their slab before them."""
    for k in SHUT:
        a, b = arches()[k]
        with m.at((a + b) / 2, .2, RAIL + .03):
            boarded(m, (b - a) / 2, SPRING - RAIL - .03)
            louvre(m, -.35, .35, 1.5, 1.95)
            if k == SHUT[0]:
                window(m, -.55, .55, .28, 1.2)
            else:
                hood(m, .1, .55)
    box(m, "concrete", (PX + 9.1, -1.55, -.2), (PX + 14.4, -.22, .1), bevel=.02, cut=1.4, tint=GREY)
    for x, tint in ((10., "chalk"), (11.6, "#c9c4b4"), (13.3, "chalk")):
        with m.at(PX + x, -.88, .1, turn=m.rnd(-2, 2)):
            rooftop.condenser(m, on="tar", tint=tint)
    for x in (25.5, 27.1, 28.8):
        tube(m, "plastic", [(x + .2, -.45, .5), (x + .3, -.3, .55), (x + .32, -.1, .8), (x + .32, -.06, 1.5), (x + .32, .1, 1.62)], .03, 6, tint="charcoal")


def boarded(m, half, leg):
    """Boards standing in an arch with a batten over every joint, run on into the brick behind its edge."""
    stops = np.linspace(-half, half, 9)
    top = lambda x: leg + np.sqrt((half + .05) ** 2 - np.square(x))          # a little wider than the arch, whose curve each board follows
    fan = np.array([(0, k, k + 1) for k in range(1, 6)])
    for x0, x1 in zip(stops, stops[1:]):
        xs = np.linspace(x1, x0, 5)
        q = np.array([(x0, 0), (x1, 0), *zip(xs, top(xs))])
        for y, way in ((0., -1), (.022, 1)):
            m.put("paint", np.insert(q, 1, y, axis=1), fan[:, ::-way], np.repeat([(0., way, 0)], 7, 0), q, tint=OLIVE, vary=.12)
    for x, z in zip(stops[1:-1], top(stops[1:-1])):
        beam(m, "paint", (x, -.01, 0), (x, -.01, z), .05, .02, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=OLIVE)
    for z in (.06, leg):
        beam(m, "paint", (-half, -.02, z), (half, -.02, z), .12, .04, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=OLIVE)


def _edges(m, stuff, x0, z0, x1, z1, y, tint):
    """The outer edges of a square frame that stands before the boards."""
    a = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
    b = a * (1, 0, 1)
    m.quads(stuff, [[a[j], b[j], b[k], a[k]] for j, k in ((0, 1), (1, 2), (2, 3), (3, 0))], tint=tint)


def louvre(m, x0, x1, z0, z1):
    m.quads("dark", [[(x0, -.024, z0), (x1, -.024, z0), (x1, -.024, z1), (x0, -.024, z1)]], tint=(.12, .11, .1))
    square(m, "paint", x0 - .05, z0 - .05, x1 + .05, z1 + .05, .06, -.05, .03, OLIVE)
    _edges(m, "paint", x0 - .05, z0 - .05, x1 + .05, z1 + .05, -.05, OLIVE)
    for z in np.arange(z0 + .05, z1, .08):
        q = np.array([(x0, -.05, z - .03), (x1, -.05, z - .03), (x1, -.026, z + .03), (x0, -.026, z + .03)])
        m.quads("paint", [q, q[::-1] - (0, 0, .001)], tint=OLIVE)          # one looks up at them from the street


def window(m, x0, x1, z0, z1):
    square(m, "gloss", x0, z0, x1, z1, .06, -.055, .03, "cream"), _edges(m, "gloss", x0, z0, x1, z1, -.055, "cream")
    pane(m, cell(m, "kitchen"), x0 + .05, z0 + .05, x1 - .05, z1 - .05, (x0, z0, x1, z1), -.03, .8)
    beam(m, "gloss", (0, -.045, z0 + .05), (0, -.045, z1 - .05), .035, .02, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint="cream")
    box(m, "gloss", (x0 - .05, -.12, z0 - .05), (x1 + .05, 0, z0), bevel=.008, hide="f", tint="cream")


def hood(m, x, z):
    """Where the kitchen breathes out: a box of sheet with a sloping top, and the grease it has left on the boards."""
    w, h, out = .34, .5, .36
    p = [(-.0, 0), (-out, 0), (-out, h * .55), (-.0, h)]
    for s in (-1, 1):
        q = np.array([(x + s * w, y, z + v) for y, v in p])
        m.quads("zinc", [q[::-s]])
    m.quads("zinc", [[(x - w, *a), (x + w, *a), (x + w, *b), (x - w, *b)] for a, b in ((np.add(p[j], (0, z)), np.add(p[j + 1], (0, z))) for j in (1, 2))])
    m.quads("dark", [[(x - w, 0, z), (x + w, 0, z), (x + w, -out, z), (x - w, -out, z)]], tint=(.08, .07, .06))
    stain(m, "oil", x, z + .05, .8, .9, .7, -.002), stain(m, "drip", x - .2, z, .4, 1.1, .7, -.002)


# below ---------------------------------------------------------------------------------------------------------------------

def cellar(m, x, w=1.2, h=1.28):
    """The way into the cellar: two low doors of boards between posts of granite, and a plate of steel for the trolleys."""
    for s in (-1, 1):
        box(m, "stone", (x + s * (w / 2 + .1) - .1, -.17, -.3), (x + s * (w / 2 + .1) + .1, 0, h), bevel=.012, hide="fb", tint=GRANITE)
    box(m, "stone", (x - w / 2 - .26, -.19, h), (x + w / 2 + .26, 0, h + .2), bevel=.012, hide="f", tint=GRANITE)
    m.quads("dark", [[(x - w / 2, -.121, .02), (x + w / 2, -.121, .02), (x + w / 2, -.121, h), (x - w / 2, -.121, h)]], tint=(.06, .05, .05))          # behind the joints
    for s in (-1, 1):
        for k in range(3):
            a, b = sorted((x + s * (k * w / 6 + .004), x + s * ((k + 1) * w / 6)))
            m.quads("paint", [[(a, -.125, .02), (b, -.125, .02), (b, -.125, h), (a, -.125, h)]], tint=OLIVE, vary=.12)
        for z in (.28, h - .22):
            beam(m, "iron", (x + s * (w / 2), -.13, z), (x + s * .12, -.13, z), .05, .012, up=(0, -1, 0), bevel=0, cut=9., hide="b", taper=.5, tint=IRON)
    m.quads("dark", [[(x - .006, -.129, .02), (x + .006, -.129, .02), (x + .006, -.129, h), (x - .006, -.129, h)]], tint=(.05, .05, .05))
    rod(m, "iron", (x + .07, -.16, h * .45), (x + .07, -.16, h * .6), .01, 6, tint=IRON)
    for z in (h * .45, h * .6):
        rod(m, "iron", (x + .07, -.125, z), (x + .07, -.16, z), .01, 6, end="none", tint=IRON)
    m.quads("tread", [[(x - .62, -1.05, .012), (x + .62, -1.05, .012), (x + .62, -.13, .13), (x - .62, -.13, .13)]], tint="#6c7072")
    for s in (-1, 1):
        m.put("tread", [(x + s * .62, -1.05, .0), (x + s * .62, -.13, 0), (x + s * .62, -.13, .13), (x + s * .62, -1.05, .012)], np.array([(0, 1, 2), (0, 2, 3)])[:, ::s], tint="#6c7072")
    m.quads("tread", [[(x - .62, -1.05, 0), (x + .62, -1.05, 0), (x + .62, -1.05, .012), (x - .62, -1.05, .012)]], tint="#6c7072")
    with m.at(middle(1) + (middle(2) - middle(1)) / 2, -.002, up(50)):
        plate(m, "KEEP CLEAR", .66, .34, "block", "oxblood", "cream", "GOWNS LOADING")


def stores(m):
    """Bins, boxes and a cock who lives here."""
    for x, kind, tint, turn in ((-13.3, "bin", "#3f6f63", 184), (-12.55, "bin", "#3f6f63", 176), (-11.75, "bin_rusty", None, 190)):
        props.prop(m, kind, x, PB - .5, 0, turn=turn, size=1.25 if kind == "bin" else 1.1, tint=tint, light=True)
    props.prop(m, "carton", -11., PB - .5, 0, turn=17, tint="#c8ab86", light=True)
    props.prop(m, "handtruck", -7.85, PB - .5, 0, turn=172, light=True)
    cock(m, .9, PB - 1.25, 0, 118)


# the electrician -----------------------------------------------------------------------------------------------------------

def wires(m):
    """A meter on the pier by the middle, and from it a black cable, slung from clip to clip over the arches, that feeds the kitchen and the coolers."""
    piers = [(b + c) / 2 for (_, b), (c, _) in zip(arches(), arches()[1:])]
    x, z = piers[3], up(85.5)
    fittings.meter(m, x, -.02, 1.35, 1.5, .05)
    tube(m, "rubber", [(x + .05, -.09, 1.5), (x + .08, -.13, 1.64), (x + .08, -.13, 1.93), (x + .07, -.08, 2.15), (x + .06, -.13, SPRING - .1), (x + .05, -.05, 4.6), (x + .05, -.03, z)], .014, 5, end="none", tint="black")
    spots = [x + .05, *piers[4:7], piers[7] + .2]
    for a, b in zip(spots, spots[1:]):
        fittings.cable(m, (a, -.03, z), (b, -.03, z), m.rnd(.05, .2), .014, n=6)
    for a in spots:
        box(m, "steel", (a - .03, -.06, z - .03), (a + .03, 0, z + .03), bevel=0, hide="f", tint="silver")
    a = spots[-1]
    tube(m, "rubber", [(a, -.03, z), (a + .04, -.05, 4.7), (a + .02, -.14, SPRING - .1), (a, -.08, 2.6), (a + .05, -.12, 1.4), (a + .06, -.07, 1.04)], .014, 5, end="none", tint="black")
    box(m, "steel", (a - .05, -.12, .74), (a + .17, .01, 1.05), bevel=.008, hide="f", tint="silver")          # the switch that one pulls before one mends a cooler
    box(m, "gloss", (a + .165, -.085, .86), (a + .19, -.045, 1.), bevel=.004, hide="l", tint="red")
    tube(m, "rubber", [(a + .1, -.06, .75), (a + .12, -.12, .5), (a + .3, -.5, .34), (a + .58, -.8, .42)], .012, 5, end="none", tint="black")


# costumes ---------------------------------------------------------------------------------------------------------------------

def airing(m):
    """Underwear of another century on a line across one arch, and behind the next a rail of other people's Saturday nights."""
    a, b = arches()[1]
    z = SPRING + .28
    fittings.cable(m, (a - .0, .2, z), (b + .0, .2, z), .05, .006, "white", n=8)
    for k, (kind, paint) in enumerate((("trousers", "white"), ("dress", "cream"), ("trousers", "pink"), ("dress", "white"))):
        x = a + (b - a) * (k + .6) / 4.2
        with m.at(x, .2, z - .05 * 4 * (k + .6) / 4.2 * (1 - (k + .6) / 4.2), turn=m.rnd(-9, 9)):
            garment(m, kind, "plain", paint)
    with m.at(middle(2), .95, FLOOR, turn=-3):
        rail(m, 2.2)


def rail(m, long, high=1.78):
    """A clothes rail on castors."""
    for s in (-1, 1):
        rod(m, "chrome", (s * long / 2, 0, .1), (s * long / 2, 0, high), .016, 8, tint="silver")
        rod(m, "chrome", (s * long / 2, -.26, .1), (s * long / 2, .26, .1), .016, 8, tint="silver")
        for y in (-.24, .24):
            lathe(m, "plastic", [(.0, 0), (.035, .01), (.035, .06), (0, .07)], s * long / 2, y, .0, 8, tint="charcoal")
    for z in (.12, high):
        rod(m, "chrome", (-long / 2 - .05, 0, z), (long / 2 + .05, 0, z), .016, 8, tint="silver")
    kinds = ("dress", "shirt", "dress", "dress", "dress", "shirt", "dress")
    paints = ("magenta", "white", "butter", "teal", "coral", "navy", "red")
    for k, (kind, paint) in enumerate(zip(kinds, paints)):
        x = -long / 2 + .22 + k * (long - .44) / (len(kinds) - 1)
        with m.at(x, 0, high - .09, turn=52 + m.rnd(-16, 16)):
            garment(m, kind, "plain", paint)
            tube(m, "iron", [(0, 0, .0), (0, 0, .05), (.025, 0, .075), (.0, 0, .11), (-.02, 0, .09)], .003, 4, tint=IRON)


def hat_boxes(m, x, y, z, paints, r=.23):
    """Round boxes in a pile, each with a darker lid and a ribbon."""
    for paint in paints:
        high = r * .95
        cx, cy = x + m.rnd(-.011, .011), y + m.rnd(-.011, .011)          # no box hangs over the lid of the one below it
        lathe(m, "paint", [(r, 0), (r, high)], cx, cy, z, 18, tint=paint)
        lathe(m, "paint", [(r + .008, high - .05), (r + .008, high + .01), (r - .005, high + .016), (0, high + .016)], cx, cy, z, 18, tint="cream")
        z, r = z + high + .016, r * .9


def storeroom(m):
    """Against the back wall of the gallery: hat boxes, trunks, and a bell for deliveries."""
    hat_boxes(m, -5.5, BB - .5, FLOOR, ("butter", "coral", "haint", "pink"))
    props.prop(m, "crate_chest", 3.1, BB - .5, FLOOR, turn=180, light=True)
    props.prop(m, "carton", 3.3, BB - .5, FLOOR + .465, turn=160, light=True)
    with m.along((-BX, BB), (BX, BB), FLOOR):
        with m.at(BX + 1.65, 0, 1.66):
            plate(m, "DELIVERIES", .9, .42, "block", "white", "royal", "RING AND WAIT")
        fittings.bulkhead(m, BX - 1.5, 0, 2.5)
