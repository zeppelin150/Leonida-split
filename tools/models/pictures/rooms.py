"""The rooms behind our windows: small stage sets, built with the workshop's own tools and photographed from the street.

parts/rooms.py says what the twenty are called and where each one goes, pictures/stage.py how a set stands. The tiling sets have to be there first.
"""
import math

import numpy as np

from parts.rooms import INKS, TALL, WIDE, blind, bottle, chair, cloth, desk, fan, frame, hat, lamp, legs, pendant, row, sheet, shelves, sofa, table, tee
from shop.colour import tint as light
from shop.solids import beam, box, lathe, rod, tube

from .stage import BACK, album, far_window, plant, shell, strips
from .tools import save

ALONE = True
FINE = (18, 40)                                        # cuts in a curtain: these are seen closer than any on a house


# furniture ----------------------------------------------------------------------------------------------------

def news(m, w, h, brown):
    """A sheet of newspaper, or of wrapping paper, with tape at its corners."""
    sheet(m, "smooth", -w / 2, w / 2, -h / 2, h / 2, 0, "#a98d60" if brown else "#cbc3ab")
    for c in () if brown else range(4):
        column(m, .02 - w / 2 + c * (w - .04) / 4, (w - .04) / 4, h, m.rnd(-.1, .08) if c % 2 else h)
    x = .03 - w / 2 if not brown else w
    while x < w / 2 - .05:                             # the headline
        wide = m.rnd(.014, .034)
        sheet(m, "smooth", x, x + wide, h / 2 - .075, h / 2 - .03, -.0006, "#45423e")
        x += wide + (.02 if m.chance(.2) else .006)
    for s in (-1, 1):
        with m.at(s * (w / 2 - .02), -.0012, h / 2 - .01, lean=s * 40):
            sheet(m, "plastic", -.045, .045, -.012, .012, 0, "butter")


def column(m, x, wide, h, low):
    """A column of print, with a picture in it from low up."""
    for z in np.arange(.02 - h / 2, h / 2 - .1, .0085):
        if not low < z < low + .13:
            sheet(m, "smooth", x, x + wide * (.9 if m.chance(.85) else m.rnd(.2, .8)), z, z + .0042, -.0006, "#77726a")
    sheet(m, "smooth", x, x + wide * .9, min(low, h / 2 - .01), min(low + .125, h / 2), -.0006, "#8b857a")


def flowers(m, u, v):
    """The colours of a cloth printed with flowers, u and v in metres. Edges fade over a few millimetres, so the net under them doesn't show."""
    out, step = np.repeat(light("#d8ceb6")[None], u.size, 0).reshape(*u.shape, 3), .115
    def ink(inside, colour):
        much = np.clip(inside / .004 + .5, 0, 1)[..., None]
        out[...] = out * (1 - much) + colour * much
    for j in range(int(v.min() / step) - 1, int(v.max() / step) + 2):
        for i in range(-1, int(u.max() / step) + 2):
            x, z = u - (i + .5 * (j % 2)) * step - m.rnd(-.02, .02), v - j * step - m.rnd(-.02, .02)
            r, a, big, first = np.hypot(x, z), np.arctan2(z, x), m.rnd(.03, .05), m.rnd(0, 6)
            for side in (-1, 1):
                lx, lz = x * math.cos(first) + z * math.sin(first) - side * big * 1.15, z * math.cos(first) - x * math.sin(first)
                ink((1 - np.sqrt((lx / .026) ** 2 + (lz / .01) ** 2)) * .01, light("sage"))
            ink(big * (.66 + .34 * np.cos(5 * a + first)) - r, light(m.pick(("coral", "conch", "brick", "blue"))) * (1.25 - .5 * np.minimum(r / big, 1))[..., None])
            ink(big * .24 - r, light("mustard"))
    return out


# the sixteen tall sets ----------------------------------------------------------------------------------------

def sheer(m):
    shell(m, "butter", door=-.05)
    table(m, -.3, 1., .9, .6, .8)
    plant(m, -.25, .9, .82, .6)
    for a, b, y in ((-.6, -.02, .09), (.05, .6, .11)):
        cloth(m, a, b, .5, 2.3, y, "#fbf8f0", 8, thin=.5, stuff="set_sheer", fine=FINE)


def blinds(m):
    shell(m, "sand")
    far_window(m, .3)
    blind(m, -.46, .46, .815, 2.2, tip=50, pitch=.0215, wide=.025, skew=.012, bent=.05, fine=(15, 4))


def half_blind(m):
    shell(m, "haint", door=-.55)
    frame(m, .42, 1.62, .5, .62, BACK), sofa(m, .25, 2.5, 1.9, "slate", pillow="coral")
    table(m, -.42, 1.7, .5, .45, .6)
    lamp(m, -.42, 1.7, .6, .62, "cream", seg=26)
    blind(m, -.46, .46, 1.42, 2.2, pitch=.0215, wide=.025, skew=.045, bent=.14, fine=(15, 4))


def gap(m):
    shell(m, "seafoam", door=.32)
    frame(m, -.52, 1.65, .5, .42, BACK)
    sofa(m, -.35, 2.6, 1.7, "brick", pillow="butter"), fan(m, .1, 2.3)
    for a, b, y in ((-.52, -.2, .09), (.24, .52, .1)):
        cloth(m, a, b, .5, 2.3, y, "chalk", 5, .032, fine=FINE)


def table_lamp(m):
    shell(m, "peach")
    far_window(m, -.35, z=.95, high=1.), frame(m, .6, 1.6, .45, .55, BACK)
    table(m, .1, .5, .7, .42, .78)
    lamp(m, .12, .48, .78, .62, "teal", .17, "set_lit", 26)
    box(m, "varnish", (-.24, .5, .78), (-.1, .52, .96), tint="tan")
    for s, y in ((-1, .09), (1, .1)):
        cloth(m, *sorted((s * .5, s * .05)), .5, 2.3, y, "bone", 7, tie=1.15, out=s, fine=FINE)


def drapes(m):
    shell(m, "cream")
    sofa(m, .1, 2.2, 1.7, "olive"), far_window(m, .1)
    for a, b, y in ((-.58, -.05, .09), (.05, .58, .11)):
        cloth(m, a, b, .5, 2.3, y, "#b08a58", 6, .04, fine=FINE)
    beam(m, "canvas", (-.6, .05, 2.13), (.6, .05, 2.13), .05, .12, tint="#9a7748")


def sill(m):
    shell(m, "sky")
    far_window(m, .35)
    table(m, -.3, 2.3, 1.1, .7)
    chair(m, .45, 2.1, 150)
    box(m, "gloss", (-.5, .02, .765), (.5, .24, .8), tint="white")
    plant(m, -.27, .14, .8, .36, "sage", 15, "clay", .8, .12)
    plant(m, .31, .15, .8, .24, "green", 13, "white", .9, .16)
    for x, tall, tint in ((-.08, .24, "#6b3f16"), (.02, .3, "#20402c"), (.13, .17, "#a9b9b4")):
        bottle(m, x, .13, .8, tall, 16, tint)
    cloth(m, -.5, .5, 2.02, 2.3, .09, "cream", 13, .02, fine=(18, 8))


def bamboo(m):
    """A shade of split cane, rolled part of the way up."""
    shell(m, "tan", door=-.3)
    table(m, .3, 1.3, .7, .5, .5)
    plant(m, .25, 1.3, .5, .6)
    low, c = 1.19, np.linspace(-.47, .47, 9)
    for z in np.arange(low + .07, 2.25, .0068):
        y, cane = .07 + .004 * math.sin(z * 11), light(m.pick(("#d8b878", "#c6a262", "#e3c68e", "#b98f52"))) * m.rnd(.8, 1.1)
        m.grid("plastic", np.array([[(x, y + d, z + h + .002 * math.sin(x * 3)) for x in c] for d, h in ((0, 0), (-.0018, .0028), (0, .0056))]), tint=np.repeat(cane[None], 27, 0))
    for x in (-.3, .02, .33):
        beam(m, "canvas", (x, .064, low), (x, .064, 2.25), .006, .002, up=(0, -1, 0), bevel=0, tint="brown")
    rod(m, "ply", (-.47, .065, low + .03), (.47, .072, low + .022), .036, 14)


def dark(m):
    shell(m, "stone", door=.5)
    frame(m, -.35, 1.55, .55, .45, BACK)
    sofa(m, -.5, 2.5, 1.6, "brown", pillow="sand")
    fan(m, .05, 2.2, turn=26), table(m, .45, 1.5, .7, .5, .5)
    plant(m, .5, 1.5, .5, .45)


def office(m):
    """Upright blinds, a few of them missing, and a desk."""
    shell(m, "chalk", "canvas", "slate", 5., 4.6, 2.6)
    strips(m, (-.9, .9), (1.2, 2.6, 4.), 2.58)
    shelves(m, -1.3, -.1, 0, 1.9, 4.25, (("carton",), ("binder",), ("binder",), ("binder", "book"), ("carton",)), stuff="steel", tint="grey")
    desk(m, .35, 1.9, 1.5, 2, "set_screen")
    desk(m, -.6, 3.2, 1.3, 1, "set_screen")
    for x in np.linspace(-.5, .5, 13):
        a, half = math.radians(58 + m.dice.normal(0, 4)), .044
        bow = [(x + math.cos(a) * d, .1 + math.sin(a) * d + .006 * (1 - (d / half) ** 2)) for d in np.linspace(-half, half, 5)]
        if not -.1 < x < .2:
            m.grid("canvas", np.array([[(p, q, z) for p, q in bow] for z in (.7, 1.4, 2.3)]), tint="bone", vary=.02)


def kitchen(m):
    """Checked half curtains, cupboards and a fridge."""
    shell(m, "butter", "checker", wide=3.2)
    for x0, x1 in ((-1.3, -.72), (-.7, -.12), (.5, 1.1)):
        box(m, "gloss", (x0, 3.05, 1.45), (x1, 3.38, 2.15), tint="white")
        box(m, "gloss", (x0 + .07, 3.03, 1.52), (x1 - .07, 3.06, 2.08), bevel=.01, tint="white")
    box(m, "gloss", (-1.5, 2.8, 0), (.45, 3.38, .88), tint="white")
    box(m, "varnish", (-1.5, 2.77, .88), (.45, 3.38, .92))
    box(m, "plastic", (.5, 2.72, 0), (1.15, 3.36, 1.4), bevel=.03, tint="aqua")
    row(m, -1.2, -.2, 3.15, .92, ("jar", "bottle", "jar", "carton"), .3, 14)
    pendant(m, -.05, 1.7, 1.85, .6, .17, "brick", seg=24)
    check = lambda u, v: (light("white") * (1 - .5 * ((np.modf(u / .05)[0] > .5) * 1. + (np.modf(v / .05)[0] > .5))[..., None] * (.25, .8, .85)))
    cloth(m, -.52, .52, .6, 1.38, folds=12, deep=.022, paint=check, fine=(18, 90))
    rod(m, "brass", (-.5, .09, 1.385), (.5, .09, 1.385), .007, 8, tint="gold")
    bottle(m, .2, .03, .8, .24, 16, "#a9b9b4")


def papered(m):
    """Newspaper and wrapping paper stuck to the inside of the glass. One sheet has come loose."""
    shell(m, "stone", door=.3)
    for k, (x, z, turn) in enumerate(((-.27, 1.08, 1.5), (.2, 1.05, -2.5), (-.24, 1.6, -1), (.23, 1.56, 2), (-.2, 2.08, 1), (.36, 2.04, -24))):
        with m.at(x, .03 - .0015 * k, z, lean=turn):
            news(m, .52, .58, k in (1, 4))


def boxes(m):
    shell(m, "cream")
    fan(m, .1, 2.6)
    box(m, "gloss", (-.6, .02, .765), (.6, .2, .8), tint="white")
    for x, y, z, w, h, turn in ((-.24, .42, .55, .5, .42, 4), (.27, .4, .55, .44, .36, -6), (-.2, .44, .97, .42, .34, -3), (.24, .46, .91, .36, .24, 9), (-.29, .45, 1.31, .3, .22, 12)):
        with m.at(x, y, z, turn=turn):
            box(m, "smooth", (-w / 2, -.19, 0), (w / 2, .19, h), tint="#b08a5b", vary=.07)
            sheet(m, "plastic", -.03, .03, h * .6, h, -.1915, "#c9a877")
            sheet(m, "smooth", w * .12, w * .38, h * .15, h * .42, -.1915, "chalk")


def shade(m):
    """A roller shade marked by damp, its ring hanging."""
    shell(m, "conch", door=.5)
    table(m, -.2, 1.6, .9, .6)
    chair(m, .35, 1.7, 200, "gloss", "white")
    row(m, -.5, .1, 1.6, .72, ("bottle", "jar", "bottle"), .3, 14)
    xs, zs = np.meshgrid(np.linspace(-.45, .45, 70), np.linspace(1.24, 2.25, 80))
    spot = sum(np.exp(-(((xs - m.rnd(-.45, .45)) / m.rnd(.05, .2)) ** 2 + ((zs - m.rnd(1.24, 2.2)) / m.rnd(.05, .4)) ** 2)) for _ in range(5))
    bow = .006 * np.cos(xs * 3.4) * (1 + np.sin(zs * 9)) + .0015 * np.sin(zs * 31 + xs * 5)
    m.grid("canvas", np.stack([xs, .07 + bow, zs], -1), tint=(light("cream") * (1 - .25 * np.clip(spot, 0, 1)[..., None] * (.3, .5, .8))).reshape(-1, 3))
    box(m, "canvas", (-.45, .064, 1.236), (.45, .076, 1.264), tint="cream")
    a = np.linspace(0, 2 * np.pi, 15)
    tube(m, "canvas", [(0, .066, 1.24), (0, .066, 1.17)], .002, 5, tint="chalk")
    tube(m, "brass", np.stack([.018 * np.cos(a), .066 + 0 * a, 1.152 + .018 * np.sin(a)], -1), .003, 6, end="none", tint="gold")


def floral(m):
    shell(m, "sand")
    far_window(m, 0)
    for a, b, y in ((-.58, -.04, .09), (.07, .58, .1)):
        cloth(m, a, b, .5, 2.3, y, folds=7, deep=.032, paint=lambda u, v: flowers(m, u, v), fine=(48, 420))


def glow(m):
    shell(m, "butter")
    shelves(m, .15, 1.1, 0, 1.95, 3.1, (("book",), ("shirts",), ("book",), ("jar", "book"), ("book",)))
    frame(m, -.5, 1.6, .6, .5, BACK), sofa(m, -.5, 2.55, 1.6, "teal", pillow="orange")
    lathe(m, "set_lit", [(.19 * math.sin(a), .12 - .12 * math.cos(a)) for a in np.linspace(.1, 3, 14)], .05, 1.8, 1.9, 30)
    rod(m, "plastic", (.05, 1.8, 2.1), (.05, 1.8, 2.6), .005, 5, tint="charcoal")
    m.bulbs = [(.05, 1.8, 1.8, 30)]
    for a, b, y in ((-.54, -.3, .09), (.32, .54, .1)):
        cloth(m, a, b, .5, 2.3, y, "cream", 4, fine=FINE)


# the four wide ones -------------------------------------------------------------------------------------------

def shop(m):
    """Shirts, hats and boxes of things to take home."""
    shell(m, "chalk", "tiles", "bone", 8, 5.5, 2.7)
    strips(m, (-2.4, 0, 2.4), (1.4, 3., 4.6), 2.68)
    for x0, x1 in ((-3.6, -1.1), (1., 3.6)):
        shelves(m, x0, x1, .2, 2.2, 5.1, (("shirts",), ("carton", "jar"), ("shirts",), ("bottle", "jar"), ("carton",)), .35, "ply", "white", seg=12)
    box(m, "ply", (-.8, 3.9, 0), (.75, 4.4, 1.), tint="white")
    box(m, "plastic", (.1, 4., 1.), (.5, 4.3, 1.26), bevel=.03, tint="charcoal")
    for x0, y in ((-2.9, 2.5), (1.2, 2.9)):
        rod(m, "chrome", (x0, y, 1.5), (x0 + 1.5, y, 1.5), .014, 8)
        for x in np.arange(x0 + .05, x0 + 1.45, .045):
            box(m, "canvas", (x, y - .24, 1.46 - m.rnd(.62, .8)), (x + .03, y + .24, 1.46), bevel=.01, tint=m.pick(INKS + ("coral", "aqua", "white", "orange")), vary=.1)
    for x, tint in ((-1.45, "aqua"), (-.72, "coral"), (1.5, "butter")):
        tee(m, x, .55, 1.3, tint, 1.3)
    table(m, -.05, .55, 1.3, .6, .62, "ply", "white")
    row(m, -.66, .6, .6, .62, ("shirts", "carton", "shirts"), .24, 12)
    for x, z in ((.95, 1.15), (.72, .92), (1.2, 1.)):
        hat(m, x, .5, z, seg=24)


def desks(m):
    """Rows of desks under strip lights, after hours or before."""
    shell(m, "chalk", "canvas", "slate", 9, 7.5, 2.7, door=2.4)
    strips(m, (-3., -1., 1., 3.), (1.2, 3., 4.8, 6.6), 2.68)
    for y in (1.5, 3.3, 5.1):
        for x in (-2.7, -.95, .8, 2.55):
            if m.chance(.9):
                desk(m, x + m.rnd(-.05, .05), y, 1.5, m.pick((1, 1, 2)), m.pick(("set_screen", "set_screen", "plastic")))
            box(m, "canvas", (x - .84, y + .44, 0), (x + .84, y + .48, 1.15), tint="#7f8f93")
    sheet(m, "plastic", -1.9, -.2, 1.1, 2.1, 7.45, "white")
    plant(m, -3.1, 6.4, 0, 1.3, pot="charcoal")
    plant(m, .9, 1.94, .0, 1., pot="white")


def bar(m):
    """Bottles in front of a warm light, stools, lamps on cords."""
    shell(m, "#6b3a2c", "varnish", None, 8, 5.4, 2.7, "brown", "brown")
    sheet(m, "set_amber", -2.7, 2.7, .95, 2.15, 5.3, "white")
    for x0, x1 in ((-2.7, -.95), (-.9, .9), (.95, 2.7)):
        shelves(m, x0, x1, .9, 2.2, 4.95, (("bottle",),) * 3, .2, "varnish", back=False, seg=14)
    box(m, "varnish", (-3.1, 3.5, 0), (3.1, 3.95, 1.04))
    box(m, "varnish", (-3.2, 3.38, 1.04), (3.2, 4., 1.1), bevel=.02)
    rod(m, "brass", (-3.1, 3.36, .18), (3.1, 3.36, .18), .022, 10, tint="gold")
    for x in np.arange(-2.5, 2.6, .72):
        lathe(m, "varnish", [(.16, .7), (.17, .74), (.15, .76), (0, .76)], x + m.rnd(-.1, .1), 3., 0, 18)
        legs(m, x, 3., .36, .36, .71, .035)
    for x in (-1.1, .4):
        lathe(m, "brass", [(.05, 0), (.035, .05), (.035, .28), (.07, .3), (.07, .36), (0, .37)], x, 3.7, 1.1, 14, tint="gold")
    for x in (-1.9, -.65, .65, 1.9):
        pendant(m, x, 3.55, 1.92, .6, .15, "bottle", seg=22)
    m.bulbs = [(x, 3.55, 1.85, 9) for x in (-1.9, -.65, .65, 1.9)]
    for x, turn in ((-1.2, 15), (1.35, -10)):
        table(m, x, 1.35, .75, .75, .74)
        chair(m, x - .62, 1.4, 90 + turn), chair(m, x + .6, 1.3, turn - 90)
        row(m, x - .2, x + .12, 1.35, .74, ("bottle", "jar"), .24, 14)


def lobby(m):
    """A desk before a lit screen, two columns, settees and palms."""
    shell(m, "cream", "marble", "chalk", 9, 7, 3.1)
    sheet(m, "set_lit", -1.9, 1.9, .2, 2.5, 6.9, "white")
    for x in np.arange(-1.9, 1.95, .11):
        beam(m, "varnish", (x, 6.8, .1), (x, 6.8, 2.6), .045, .05, up=(0, -1, 0))
    box(m, "varnish", (-1.5, 5.4, 0), (1.5, 5.95, 1.08))
    box(m, "marble", (-1.58, 5.34, 1.08), (1.58, 6., 1.14))
    for x in (-2.35, 2.35):
        lathe(m, "marble", [(.3, 0), (.3, .1), (.22, .14), (.21, 2.8), (.3, 2.95), (.3, 3.1)], x, 4., 0, 30)
        plant(m, x * 1.25, 4.8, 0, 1.5, pot="white")
    box(m, "canvas", (-1.9, 1.5, 0), (1.9, 3.5, .014), bevel=.004, tint="#9a6a58")
    sofa(m, -1.45, 2.5, 1.7, "sand", 90, "teal"), sofa(m, 1.45, 2.5, 1.7, "sand", -90, "coral")
    table(m, 0, 2.5, .9, .6, .4, "marble")
    plant(m, .05, 2.5, .4, .42, pot="aqua")
    for r, z in ((.5, 2.35), (.32, 2.55)):
        for a in np.arange(0, 2 * np.pi, 2.4 * .1 / r):
            lathe(m, "set_lit", [(0, 0), (.03, .02), (.03, .1), (0, .12)], r * math.cos(a), 3.4 + r * math.sin(a), z, 10)
    m.bulbs = [(0, 3.4, 2.2, 40), (0, 5.2, 2., 30)]


# taking the pictures ------------------------------------------------------------------------------------------

STAGE = dict(sheer=sheer, blind=blinds, halfblind=half_blind, lamp=table_lamp, drapes=drapes, gap=gap, sill=sill, bamboo=bamboo, dark=dark, office=office,
             kitchen=kitchen, papered=papered, boxes=boxes, shade=shade, floral=floral, glow=glow, shop=shop, desks=desks, bar=bar, lobby=lobby)


def rooms():
    """All twenty laid out as parts/rooms.py expects."""
    places = [(k % 8 * 512, k // 8 * 768) if k < 16 else ((k - 16) * 1024, 1536) for k in range(20)]
    save("rooms", *album([(name, STAGE[name], name in WIDE, *at) for name, at in zip(TALL + WIDE, places)], 7), quality=93)


SETS = {"rooms": rooms}
