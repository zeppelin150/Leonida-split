"""What the shops of the port have in their windows and on their rails: by the row, for shopfront.display and rooms.row, and clothes that hang.

The things for rows are drawn on a floor at z with their left end at x, looking out to -y, and say how much room they took. Clothes hang from the middle of
their collar at x, y, z.
"""
import math

import numpy as np

from parts import rooms
from shop import letters as writing
from shop.colour import shade
from shop.mesh import net_normals
from shop.outline import circle
from shop.solids import beam, box, lathe, rod, tube

CLOTHS = ("navy", "oxblood", "chalk", "slate", "teal", "straw", "plum", "sage", "coral", "sky")


# by the row, for shop windows and shelves ------------------------------------------------------------------------------

def flask(m, x, y, z, high=.28, seg=5):
    """A bottle with a label for a row of many. 45 triangles, rooms.bottle has 90."""
    r, k = high * m.rnd(.13, .17), m.rnd(.5, .62)
    lathe(m, "plastic", [(r, 0), (r, high * k), (r * .38, high * (k + .2)), (r * .38, high), (0, high)], x + r, y, z, 5, limit=85, tint=m.pick(rooms.GLASSES))
    lathe(m, "smooth", [(r * 1.05, high * .14), (r * 1.05, high * .42)], x + r, y, z, 5, tint=m.pick(rooms.LABELS))
    return r * 2 + m.rnd(.008, .03)


def crock(m, x, y, z, high=.28, seg=0):
    """A jar with its lid. 40 triangles, rooms.jar has 110."""
    r, h = high * m.rnd(.16, .22), high * m.rnd(.5, .8)
    lathe(m, "plastic", [(r, 0), (r, h * .8), (r * .86, h * .86), (r * .86, h), (0, h)], x + r, y, z, 6, limit=70, tint=m.pick(rooms.LABELS))
    return 2 * r + m.rnd(.01, .05)


def packet(m, x, y, z, high=.28, seg=0):
    """A box with a label: soap, a telephone, a watch, a bar of chocolate. 12 triangles."""
    w, h = high * m.rnd(.4, .8), high * m.rnd(.4, .9)
    box(m, "smooth", (x, y - .05, z), (x + w, y + .06, z + h), bevel=0, hide="bf", tint=m.pick(rooms.LABELS))
    m.quads("smooth", [[(x + w * .14, y - .052, z + h * .3), (x + w * .86, y - .052, z + h * .3), (x + w * .86, y - .052, z + h * .7), (x + w * .14, y - .052, z + h * .7)]], tint=m.pick(CLOTHS))
    return w + m.rnd(.01, .06)


def folded(m, x, y, z, high=.28, seg=0):
    """A pile of folded cloth. 40 triangles, rooms.shirts has 190."""
    w, n, up = m.rnd(.26, .32), m.dice.integers(2, 6), z
    for _ in range(n):
        h, dx = m.rnd(.03, .045), m.rnd(-.008, .008)
        box(m, "canvas", (x + dx, y - .1, up), (x + w + dx, y + .14, up + h), bevel=0, hide="bf", tint=m.pick(CLOTHS), vary=.05)
        up += h + .003
    return w + m.rnd(.03, .08)


def loaf(m, x, y, z, high=.28, seg=0):
    """Bread, or a cake on a foot of glass. 50 triangles."""
    if m.chance(.3):
        r = .13
        lathe(m, "smooth", [(r * .6, 0), (.02, .03), (.02, .1), (r, .115), (r, .125), (0, .125)], x + r, y, z, 9, limit=50, tint="white")
        lathe(m, "smooth", [(r * .82, .125), (r * .82, .2), (r * .7, .215), (0, .22)], x + r, y, z, 9, limit=50, tint=m.pick(("umber", "cream", "conch", "#c08a4a")))
        return 2 * r + m.rnd(.03, .08)
    w, r = m.rnd(.2, .3), m.rnd(.055, .075)
    with m.at(x + w / 2, y, z + r * .8, lean=90, turn=m.rnd(-25, 25)):
        lathe(m, "canvas", [(0, -w / 2), (r * .7, -w * .42), (r, -w * .2), (r, w * .2), (r * .7, w * .42), (0, w / 2)], seg=6, limit=80, tint=m.pick(("#c08a4a", "#a9713a", "#d0a05c")))
    return w + m.rnd(.02, .05)


def bust(m, x, y, z, high=.28, seg=0):
    """A necklace on shoulders of velvet, broad below and with a long neck, as jewellers have them. It belonged to somebody's grandmother. 90 triangles."""
    k = high / .3
    mid, turns, tint = x + .15 * k, np.radians((-90, -52, -18, 18, 52, 90)), m.pick(("cream", "#d8d2c4", "bone", "cream"))
    across = lambda w, b, h: [(mid + w * k * math.sin(a), y + .03 - b * k * math.cos(a), z + high * h) for a in turns]
    net = np.array([across(*row) for row in ((.082, .03, 0), (.12, .045, .1), (.146, .058, .3), (.138, .06, .42), (.1, .055, .53), (.056, .047, .61), (.041, .042, .7), (.039, .04, .94), (.03, .036, .99))])
    m.grid("canvas", net, tint=tint), m.put("canvas", net[-1], [(0, k, k + 1) for k in range(1, 5)], tint=tint)
    chain = [(s * p * k + mid, y + .03 - b * k, z + high * h) for s, p, b, h in ((-1, .044, .035, .66), (-1, .06, .056, .5), (0, 0, .068, .3), (1, .06, .056, .5), (1, .044, .035, .66))]
    for a, b in zip(chain, chain[1:]):
        beam(m, "brass", a, b, .009, .006, up=(0, -1, 0), bevel=0, end="none", tint="gold")
    low = chain[2]
    box(m, "brass", (mid - .016, low[1] - .01, low[2] - .034), (mid + .016, low[1] + .01, low[2] + .004), bevel=0, hide="f", tint=m.pick(("gold", "gold", "#7fb8c9", "#b8463a")))
    return .3 * k + m.rnd(.02, .08)


def timepiece(m, x, y, z, high=.28, seg=0):
    """A watch in its open case. 30 triangles."""
    w, tint = m.rnd(.11, .15), m.pick(("navy", "oxblood", "bottle", "umber"))
    box(m, "smooth", (x, y - .06, z), (x + w, y + .05, z + .045), bevel=0, hide="bf", tint=tint)
    m.quads("canvas", [[(x, y + .03, z + .045), (x + w, y + .03, z + .045), (x + w, y + .055, z + .15), (x, y + .055, z + .15)]], tint="cream")
    for r, out, stuff, paint in ((.038, .022, "brass", "gold"), (.029, .019, "gloss", "white")):
        ring = circle(r, 9, x + w / 2, z + .098)
        m.put(stuff, [(p, y + out, q) for p, q in ring], [(0, k, k + 1) for k in range(1, 8)], tint=paint)
    return w + m.rnd(.02, .09)


def boater(m, x, y, z, high=.28, seg=0):
    """A straw hat on its stand, its crown to the street. 90 triangles."""
    r, up = m.rnd(.14, .165), high * m.rnd(.45, 1.)
    beam(m, "gloss", (x + r, y, z), (x + r, y, z + up), .02, .02, bevel=0, end="none", tint="white")
    with m.at(x + r, y, z + up, tip=m.rnd(24, 44), lean=m.rnd(-9, 9)):
        lathe(m, "canvas", [(r, 0), (r * .57, .014), (r * .5, .09), (0, .102)], seg=12, limit=50, tint=m.pick(("#ecd9a4", "#f3ead2", "#dcc08a", "#ecd9a4", "#e9dcc0")), vary=.05)
        lathe(m, "canvas", [(r * .585, .016), (r * .56, .044)], seg=12, tint=m.pick(("navy", "coral", "teal", "oxblood", "white")))
    return 2 * r + m.rnd(.02, .09)


def scent(m, x, y, z, high=.28, seg=0):
    """Perfume: a squat bottle of cut glass with a stopper as large as a plum. 40 triangles."""
    r, tint = high * m.rnd(.2, .27), m.pick(("#eccabf", "#e3cf96", "#b9d3c3", "#cdbfe0", "#ecd9d2"))
    lathe(m, "gloss", [(r * .8, 0), (r, high * .12), (r, high * .36), (r * .34, high * .46), (r * .3, high * .54)], x + r, y, z, 5, first=m.rnd(0, 72), limit=20, tint=tint)
    lathe(m, "gloss", [(r * .3, high * .54), (r * .55, high * .66), (r * .42, high * .78), (0, high * .84)], x + r, y, z, 5, limit=90, tint=m.pick(("gold", "white", "gold", "#d98f86")))
    return r * 2 + m.rnd(.03, .09)


def handset(m, x, y, z, high=.28, seg=0):
    """A telephone leaning on its stand with a picture lit on it, and the box it came in beside some. 30 triangles."""
    w, h = high * .5, high * m.rnd(.85, 1.)
    with m.at(x + w / 2, y, z, tip=-14, turn=m.rnd(-9, 9)):
        box(m, "smooth", (-w / 2, -.006, .004), (w / 2, .006, h), bevel=0, hide="b", tint=m.pick(("black", "charcoal", "black", "white")))
        low, high_ = m.pick((("#0d2c44", "#1d5273"), ("#42132a", "#7a3350"), ("#10332a", "#2c5f4c"), ("#4a270b", "#7d5222"), ("#211a44", "#483c70")))
        for a, b, tint in ((.05, .55, low), (.55, .95, high_)):
            m.quads("led", [[(-w * .44, -.0075, h * a), (w * .44, -.0075, h * a), (w * .44, -.0075, h * b), (-w * .44, -.0075, h * b)]], tint=tint)
    if m.chance(.35):
        return w + .02 + packet(m, x + w + .02, y + .02, z, high * .9)
    return w + m.rnd(.03, .08)


# so that shop windows and shelves can ask for them by name. rooms.py has a flask, a crock, a packet and folded cloth of its own: under those names mine would
# take their place in every other family's rooms too, whenever both are built in one go
rooms.THINGS.update(boater=boater, loaf=loaf, bust=bust, timepiece=timepiece, scent=scent, handset=handset, shopflask=flask, shopcrock=crock, shopbox=packet, shopcloth=folded)


def tiers(m, x0, x1, z, rows, cloth="oxblood", drape=None):
    """Steps covered in cloth behind the glass of a shop window whose floor is at z, with goods along each: rows are (kinds, how high, how often one is
    missing), the lowest first. drape hangs a curtain of that colour behind them."""
    for k, (kinds, high, gaps) in enumerate(rows):
        y, top = .27 + .15 * k, z + .122 * (k + 1)          # at .12 a pile of cloth in shop 02 ends level with the step behind it
        box(m, "canvas", (x0, y, z), (x1, .27 + .15 * len(rows), top), bevel=0, hide="bf", cut=2., tint=cloth)
        rooms.row(m, x0 + .07, x1 - .05, y + .08, top, kinds, high, gaps=gaps)
    if drape:
        xs, high = np.linspace(x0 - .03, x1 + .03, max(9, round((x1 - x0) / .11))), z + .86
        m.grid("canvas", np.array([[(x, .625 - .02 * (k % 2), v) for k, x in enumerate(xs)] for v in (z, high)]), tint=drape)
        rod(m, "brass", (x0 - .03, .6, high + .005), (x1 + .03, .6, high + .005), .012, 5, end="none", tint="gold")


# clothes that hang -----------------------------------------------------------------------------------------------------

def _round(rows, seg):
    """Rings round a body: rows of (half its width, half its depth, height), from the hem up."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    return np.array([np.stack([w * np.sin(a), -d * np.cos(a), np.full(seg + 1, h)], -1) for w, d, h in rows])


SHIRT = ((.236, .05, -.68), (.232, .08, -.46), (.226, .092, -.26), (.205, .075, -.13), (.13, .05, -.035), (.07, .04, 0.))


def tee(m, x, y, z, tint, ink=("red", "white"), turn=0.):
    """A T-shirt on a hanger with the divers' flag on its chest. 130 triangles."""
    w, d, h = np.array(SHIRT).T
    with m.at(x, y, z, turn=turn):
        m.grid("canvas", _round(SHIRT, 10), tint=tint)
        for s in (-1, 1):
            tube(m, "canvas", [(s * .16, 0, -.085), (s * .25, 0, -.155), (s * .33, 0, -.25)], (.062, .078, .084), 6, end="none", tint=tint)
        chest = lambda q: (np.stack([q[:, 0], -np.interp(q[:, 1], h, d) * np.sqrt(1 - np.clip(q[:, 0] / np.interp(q[:, 1], h, w), -.95, .95) ** 2) - .005, q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0))
        flag, neck = [(-.11, -.345), (.11, -.345), (.11, -.205), (-.11, -.205)], [(.062 * np.cos(a), -.004 - .05 * np.sin(a)) for a in np.linspace(np.pi, 0, 7)]
        writing.flat(m, "canvas", [(ink[0], [[np.array(flag)]]), (ink[1], [[np.array([(-.11, -.235), (.065, -.345), (.11, -.345), (.11, -.315), (-.065, -.205), (-.11, -.205)])]]), (shade(tint, .4), [[np.array(neck)]])], over=chest, cuts=[[(0, -.5), (0, .1)]])          # cut where the shirt's own front has its fold
        rod(m, "steel", (0, 0, -.03), (0, 0, .5), .004, 3, end="none")


DIVER = ((.15, .075, -.78), (.168, .088, -.66), (.15, .078, -.5), (.178, .1, -.3), (.19, .09, -.16), (.13, .07, -.06), (.06, .05, 0.), (.058, .048, .05))          # from the hips to the collar


def wetsuit(m, x, y, z, tint, second, turn=0., size=1.):
    """A wetsuit on a hanger, heavy with water: a chest, two arms, two legs, and a stripe in another colour. 230 triangles."""
    with m.at(x, y, z, turn=turn, size=size):
        net = _round(DIVER, 8)
        m.grid("plastic", net, tint=tint), m.put("dark", net[-1][:-1] - (0, 0, .01), [(0, k, k + 1) for k in range(1, 7)], tint="black")
        m.put("plastic", net[0][:-1], [(0, k + 1, k) for k in range(1, 7)], tint=tint)
        band_ = _round(((.167, .094, -.44), (.181, .106, -.34)), 8)
        m.grid("canvas", band_, net_normals(band_), tint=second)
        for s in (-1, 1):
            swing = m.rnd(-.02, .02)
            tube(m, "plastic", [(s * .15, 0, -.1), (s * .225, 0, -.27), (s * .25, -.02, -.5), (s * .24 + swing, -.035, -.68)], (.058, .052, .044, .034), 6, tint=tint)
            tube(m, "plastic", [(s * .085, 0, -.7), (s * .092, -.005, -.94), (s * .09 + swing, 0, -1.16), (s * .085 + swing, .012, -1.4)], (.086, .074, .06, .042), 6, tint=tint)
            tube(m, "canvas", [(s * .091, -.005, -.98), (s * .09 + swing, 0, -1.1)], (.077, .07), 6, end="none", tint=second)
        rod(m, "steel", (0, 0, 0), (0, 0, .14), .006, 4, end="none", tint="silver")
