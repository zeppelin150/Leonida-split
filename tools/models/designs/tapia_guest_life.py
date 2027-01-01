"""What stands, hangs and grows at Hacienda Tapia's guest house, and the painter who lives there. The house itself is tapia_guest.py."""
import numpy as np

from parts import fittings, furniture_light, gardens, jars, lamps, masonry, mouldings, plants, signs, stone
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, rod

from .hacienda_green import pot
from .hacienda_plan import IRON, PALE

X, FRONT, BACK, ARCHES, FLOOR = 9., 3.5, -6.5, 6.5, .1
CLAY = "#b9694a"


# underfoot -------------------------------------------------------------------------------------------------------

def underfoot(m):
    """Clay tiles inside a border of painted ones, and a step of stone in front."""
    def sheet(stuff, x0, y0, x1, y1, **look):
        floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), FLOOR, **look)
    a, b = .45, .6
    sheet("saltillo", -X + b, FRONT + b, X - b, ARCHES - .45 - .3)
    sheet("stone", -X, FRONT, X, FRONT + a, tint=PALE), sheet("stone", -X, ARCHES - .6, X, ARCHES, tint=PALE)
    sheet("stone", -X, FRONT + a, -X + a, ARCHES - .6, tint=PALE), sheet("stone", X - a, FRONT + a, X, ARCHES - .6, tint=PALE)
    sheet("azulejoband", -X + a, FRONT + a, X - a, FRONT + b), sheet("azulejoband", -X + a, ARCHES - .75, X - a, ARCHES - .6)
    sheet("azulejoband", -X + a, FRONT + b, -X + b, ARCHES - .75), sheet("azulejoband", X - b, FRONT + b, X - a, ARCHES - .75)
    ring = [(X, FRONT), (X, ARCHES), (-X, ARCHES), (-X, FRONT)]
    mouldings.moulding(m, ring, [(0, 0), (1, 0), (1, .8), (.9, 1), (-.2, 1)], -.3, .399, .09, tint=PALE, joint=1.6, steps=1)
    for k in range(4):                                                        # a broad low step where the path arrives
        x = -1.86 + .93 * k
        box(m, "stone", (x, ARCHES + .09, -.3), (x + .92, ARCHES + .5, .045), bevel=.015, hide="bk", tint=PALE, vary=.05)


# the back ----------------------------------------------------------------------------------------------------------

def woodpile(m, x0, x1, high=1.05, r=.062):
    """Split logs for the oven between two stakes, their ends to the yard. In a wall's frame."""
    z, row = r, 0
    while z < high:
        for x in np.arange(x0 + r * (1 + row % 2), x1 - r, 2.04 * r):
            rod(m, "bare", (x, -.42 + m.rnd(-.05, .05), z), (x + m.rnd(-.01, .01), -.06, z), r * m.rnd(.82, 1.06), 5, end="bevel" if row % 3 else "flat", tint=m.pick(("#e8cfa6", "#f0dcb8", "#cfae84", "#dcc096")), vary=.12)
        z, row = z + r * 1.74, row + 1
    for x in (x0 - .05, x1 + .05):
        beam(m, "dock", (x, -.25, -.1), (x, -.25, high + .2), .05, .07)


def gas(m, x):
    """Two bottles of gas on a slab, one in use."""
    box(m, "cement", (x - .42, -.46, -.2), (x + .42, -.04, .06), bevel=.01, hide="b")
    for k, tint in enumerate(("silver", "#d9793c")):
        with m.at(x - .2 + .4 * k, -.25, .06):
            lathe(m, "steel", [(.12, 0), (.15, .03), (.155, .1), (.155, .62), (.12, .73), (.05, .78), (.035, .85), (0, .86)], seg=12, limit=45, tint=tint)
            lathe(m, "steel", [(.1, .74), (.1, .9), (.09, .9), (.09, .74)], seg=10, tint=tint)
    fittings.conduit(m, [(x - .2, -.1, .9), (x - .2, 0, 1.3), (x + .55, 0, 1.3)], .01, "#b98a5c")
    box(m, "gloss", (x + .5, -.035, 1.26), (x + .6, 0, 1.34), bevel=.006, hide="f", tint="bone")


# in front ----------------------------------------------------------------------------------------------------------

def terrace(m):
    """Jars and pots along the wall, a bench by the door, and a table nobody has cleared."""
    for s in (-1, 1):
        with m.at(s * 1.45, FRONT + .48, FLOOR):
            jars.citrus(m, kind="orange" if s < 0 else "lemon", high=1.95, wide=.9, tint="#1f4f94" if s < 0 else "#2a5ba3")
    stone.bench(m, 4.95, FRONT + .42, FLOOR, 1.6, tint=PALE)
    furniture_light.round_table(m, 6.9, 5.15, FLOOR, .42, tint="white", top="marble", things=4)
    for x, y, turn in ((6.1, 5.0, -80), (7.72, 5.35, 100)):
        furniture_light.chair(m, x, y, FLOOR, turn, tint="#2a5ba3", kind="garden", pad="cream")
    with m.at(8.35, FRONT + .5, FLOOR):
        gardens.potted(m, "fern", "clay", .5)
    with m.along((X, ARCHES), (-X, ARCHES)), m.at(X - 1.8, 0, 2.62):                  # the house's name on tiles, between two arches
        box(m, "azulejoband", (-.5, -.022, -.25), (.5, 0, .25), bevel=0, hide="f")
        signs.lettered(m, (("CASA DE", "roman", "royal", 0, .075, .6, .11), ("INVITADOS", "roman", "royal", 0, -.07, .72, .13)), .86, .36, tint="#f1ece0", thick=.03, age=.1)
    for x in (-8.6, -5.62):                                                   # slung behind the last arch, so that the way out at the end stays free
        fittings.hoop(m, (x, 5.72 if x < -8 else 6.0, 1.9), (1, 0, 0) if x < -8 else (0, 1, 0), .05, .01, "rust", 7)
    furniture_light.hammock(m, (-8.58, 5.72, 1.87), (-5.62, 5.99, 1.87), .55, 1.15, tint="royal", second="cream")


def garden(m):
    """Agaves in clay at the step, bougainvillea up the last pier and along the eave, a bed of ferns at the sunny end, lavender-blue at the tower's foot."""
    for s in (-1, 1):
        pot(m, s * 2.25, ARCHES + .33, .02, .32, .46)
        with m.at(s * 2.25, ARCHES + .33, .44, turn=40 * s):
            gardens.spiky(m, "agave", 1.05)
    up = [(-X + .1, ARCHES + .2, .05), (-X + .2, ARCHES + .22, 1.3), (-X + .05, ARCHES + .24, 2.5), (-X + .5, ARCHES + .42, 3.24), (-X + 1.9, ARCHES + .34, 3.5), (-X + 3.5, ARCHES + .4, 3.45), (-X + 4.9, ARCHES + .36, 3.38)]
    plants.bougainvillea(m, path=up, colour="magenta", thick=.33, hang=.8)
    with m.along((X, BACK), (X, FRONT)):
        with m.at(4.05):
            gardens.bed(m, 1.9, .62, "brick", ("croton", "hibiscus"), ("fern", "periwinkle"), .75, plain=True)
    with m.along((-X, FRONT), (-X, BACK)):
        for x, high in ((1.1, .85), (4.3, .7), (5.75, .78)):
            jars.jar(m, x, -.42, -.02, r=.3, high=high, tint=CLAY, plant="geranium" if x > 5 else None)
        gardens.weeds(m, 9., .25, plain=True)


# the painter -------------------------------------------------------------------------------------------------------

def painter(m):
    """Three weeks, he was told. Easel, stool, paints, and the ones that were sent back with their faces to the wall."""
    with m.at(-4.9, 5.0, FLOOR, turn=155):
        easel(m)
    with m.at(-4.3, 4.35, FLOOR):
        furniture_light.stool(m, high=.62, tint="#8a6a48", stuff="varnish")
        for k, paint in enumerate(("red", "yellow", "royal", "white")):
            a = k * 1.6
            lathe(m, "gloss", [(.03, 0), (.034, .07), (0, .071)], .09 * np.cos(a), .09 * np.sin(a), .645, 7, tint=paint)
    for k, (x, w, h) in enumerate(((-5.55, .9, 1.15), (-5.2, .7, .9), (-4.75, 1.1, .8))):
        with m.at(x, FRONT + .12 + .05 * k, FLOOR, tip=0), m.at(0, .18, 0, tip=9):
            box(m, "canvas", (-w / 2, -.015, 0), (w / 2, .015, h), bevel=.003, tint=("#c9b48c", "#b98f6a", "#e9e2d0")[k])
            for z in (.03, h - .05):
                box(m, "bare", (-w / 2, .015, z), (w / 2, .035, z + .04), bevel=0, tint="tan")
            for s in (-w / 2, w / 2 - .04):
                box(m, "bare", (s, .0155, .07), (s + .04, .034, h - .05), bevel=0, tint="tan")
    floor(m, "canvas", [(-5.7, 4.5), (-4.0, 4.42), (-3.9, 5.7), (-5.6, 5.78)], FLOOR + .008, tint="#d9cdb2")
    for k in range(9):
        x, y = m.rnd(-5.4, -4.2), m.rnd(4.7, 5.5)
        r, a = m.rnd(.02, .07), np.linspace(0, 2 * np.pi, 8)[:-1]
        floor(m, "gloss", np.stack([x + r * np.cos(a) * m.rnd(.6, 1.2), y + r * np.sin(a)], -1), FLOOR + .011, tint=m.pick(("red", "royal", "mustard", "teal")))


def easel(m, w=.95, h=.75):
    """A seascape on it, nearly done: the boss's ship, for want of his face."""
    for a, b in (((-.4, -.1, 0), (-.07, .06, 1.85)), ((.4, -.1, 0), (.07, .06, 1.85)), ((0, .66, 0), (0, .07, 1.75))):
        beam(m, "varnish", a, b, .04, .022, tint="tan")
    box(m, "varnish", (-.46, -.11, .82), (.46, .02, .85), bevel=.004, tint="tan")
    with m.at(0, -.052, .852, tip=-6):
        box(m, "canvas", (-w / 2, -.012, 0), (w / 2, .012, h), bevel=.003, tint="#a8c6c8")
        m.quads("gloss", [[(.004 - w / 2, -.0132, .004), (w / 2 - .004, -.0132, .004), (w / 2 - .004, -.0132, h * .36), (.004 - w / 2, -.0132, h * .3)]], tint="#2f6f86")
        signs.cutout(m, "ship", -.06, h * .52, .56, .004, .018)


def lights(m):
    """Iron lanterns beside the door, in two of the arches, at the tower's end, and a plain lamp at the kitchen door."""
    with m.along((X, FRONT), (-X, FRONT)):
        for x in (X - 1.25, X + 1.25):
            lamps.spanish_lantern(m, x, 0, 2.6, .22, .72, bracket=.34, tint=IRON)
    for x in (-7.2, 7.2):
        lamps.spanish_lantern(m, x, 5.0, 3.42, .5, .85, tint=IRON, plain=True)
    with m.along((-X, FRONT), (-X, BACK)):
        lamps.spanish_lantern(m, .95, 0, 3.4, .22, .8, bracket=.42, tint=IRON, plain=True)
    with m.along((-4., BACK), (X, BACK)):
        lamps.bulkhead(m, 7.3, 0, 2.2, tint="bottle", plain=True)
