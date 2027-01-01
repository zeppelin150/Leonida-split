"""The stalls of Mile End Pier: seven huts a metre and a half deep between the lamp posts, each with the thing it sells on its roof, large enough to be read from a boat.

Each is drawn in its front's frame: x along the counter, outside (where the walkers are) -y, the rail and the sea behind it at y 1.35.
"""
import math

import numpy as np

from parts import barroom, household, kitchen, lamps, market, marine_more, rooms, signs_more
from parts.roofs import cover
from pictures.signs import drawing
from shop.letters import flat, moved
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from .waterfront import ENDS, board, solid_words, striped, words

TEAL, CORAL, CREAM, GOLD, NIGHT, PINK, GREEN = "#2c8a8c", "#d9654a", "#efe4c6", "#e6a936", "#16333c", "#d9799a", "#5f9a4a"
FRONT, DEEP, LONG = 6.4, 1.3, 6.2


def stalls(m, deck):
    """Seven of them on the side with the walkers, none where the water taxi lands."""
    looks = (("CARNADA", TEAL, (TEAL, CREAM), _bait, _fish_top, 0), ("MANGO CON CHILE", GOLD, (CORAL, GOLD), _mango, _mango_top, 1), ("TIRO AL PATO", CORAL, (CORAL, CREAM), _ducks, _duck_top, 3),
             ("HELADOS", PINK, (PINK, CREAM), _ices, _cone_top, 5), ("MADAME OLA", "#5b3a86", ("#5b3a86", GOLD), _fortune, _moon_top, 10), ("OSTRAS", "#2f6f9f", ("#2f6f9f", CREAM), _oysters, _shell_top, 11),
             ("SOMBREROS", GREEN, (GREEN, CREAM), _hats, _hat_top, 12))
    for name, tint, stripes, goods, top, bay in looks:
        mid = 9.5 + 9 * bay
        with m.along((FRONT, mid + LONG / 2), (FRONT, mid - LONG / 2), deck):
            _hut(m, tint, stripes)
            goods(m)
            _sign(m, name, tint)
            _seaward(m, name, tint)
            with m.at(LONG / 2, .62, 3.16):
                top(m)


def _hut(m, tint, stripes):
    """Four posts, a counter with a flap, a back of boards with a shelf, a roof of tin towards the sea and an awning towards the customers."""
    for x in (.06, LONG - .06):
        box(m, "gloss", (x - .06, .02, 0), (x + .06, .14, 2.72), bevel=.01, hide="tb", tint=CREAM), box(m, "gloss", (x - .06, DEEP - .14, 0), (x + .06, DEEP, 2.5), bevel=.01, hide="tb", tint=CREAM)
    x = .14
    for k in range(20):
        if x < LONG - 1.1:
            w = m.pick((.24, .3, .34))
            board(m, "paint", (x, -.01, .03), (min(x + w, LONG - .95) - .005, .03, .95), tint=tint if k % 2 else CREAM, vary=.08)
            x += w
    box(m, "varnish", (.02, -.2, .95), (LONG - .95, .42, 1.0), bevel=.012, cut=2), box(m, "varnish", (LONG - .93, -.02, .97), (LONG - .12, .4, 1.01), bevel=.008)
    box(m, "ply", (.13, .36, .45), (LONG - 1.0, .4, .95), bevel=0, hide="t"), box(m, "bare", (.13, .05, .44), (LONG - 1.0, .355, .47), bevel=0)
    x = .12
    while x < LONG - .14:
        w = m.pick((.2, .26, .3))
        board(m, "paint", (x, DEEP - .06, 1.0), (min(x + w, LONG - .12) - .004, DEEP - .03, 2.5), tint=m.pick((tint, tint, CREAM)), vary=.1)
        x += w
    for z in (1.42, 1.9):
        box(m, "bare", (.14, DEEP - .32, z), (LONG - .14, DEEP - .06, z + .03), bevel=.003, cut=3)
    _roof(m, tint, stripes)


def _seaward(m, name, tint):
    """The back, for those who come by boat: the name once more, painted on a field over the boards with what they sell beside it, and the back of the sign."""
    picture, ink = dict(CARNADA=("fish", CREAM), HELADOS=("pelican", CREAM), OSTRAS=("crab", CREAM), SOMBREROS=("palm", CREAM)).get(name) or {"MANGO CON CHILE": ("pineapple", CREAM), "TIRO AL PATO": ("sun", CREAM), "MADAME OLA": ("wave", GOLD)}[name]
    flip = name in ("MANGO CON CHILE", "OSTRAS", "MADAME OLA")
    with m.at(LONG, DEEP - .03, 0, turn=180):
        at = LONG - 1.15 if flip else 1.15
        flat(m, "wallpaint", [(tint, [[oblong(LONG - .5, 1.06, LONG / 2, 1.79)]]), (ink, [[oblong(LONG - .7, .035, LONG / 2, 1.34)], [oblong(LONG - .7, .035, LONG / 2, 2.24)]])], -.004, fade=.9)
        flat(m, "wallpaint", [(p, moved(q, at, 1.36, size=.86)) for p, q in drawing(picture)], -.007, fade=.92)
        words(m, name, "slab", (3.3, .5), LONG / 2 + (-.65 if flip else .65), 1.79, ink, -.007, "wallpaint")
    with m.at(LONG / 2, -.17, 0, turn=180):
        words(m, name, "block", (1.3, .28), -1.35, 3.05, CREAM, -.004, "wallpaint")


def _roof(m, tint, stripes):
    eave = [(-.12, -.12, 2.76), (LONG + .12, -.12, 2.76), (LONG + .12, DEEP + .22, 2.46), (-.12, DEEP + .22, 2.46)]
    cover(m, "corrugated", [eave[2], eave[3], eave[0], eave[1]], "#bdb6a4", age=.5, plain=True)
    m.quads("ply", [[(x, y, z - .03) for x, y, z in eave[::-1]]], tint="#b39a74")
    for a, b in zip(eave, eave[1:] + eave[:1]):
        beam(m, "gloss", np.array(a) - (0, 0, .03), np.array(b) - (0, 0, .03), .11, .11, bevel=0, tint=tint)
    striped(m, .0, LONG, (-.14, 2.68), (-.95, 2.3), 16, stripes, .17, .03)
    for x in (.02, LONG - .02):
        rod(m, "iron", (x, -.02, 2.0), (x, -.93, 2.29), .012, 5, tint="charcoal")
    lamps.bulb(m, LONG / 2, .5, 2.25, .035, .3)


def _sign(m, name, tint):
    """The name on a board over the awning, lit by a row of bulbs."""
    with m.at(LONG / 2, -.2, 0):
        box(m, "gloss", (-2.2, -.03, 2.78), (2.2, .03, 3.32), bevel=.012, tint=NIGHT)
        solid_words(m, name, "block", (3.9, .36), 0, 3.05, CREAM if tint != GOLD else GOLD, tint if tint != GOLD else CORAL, .035, -.03, back=False, fine=.06)
        for k in range(16):
            lathe(m, "led", [(0, -.02), (.024, 0), (0, .02)], -2.1 + .28 * k, -.05, 3.3, 4, limit=80, tint="#ffcf8a")


def _prices(m, lines, x):
    signs_more.chalkboard(m, lines, x, .55, .62, .72, -.02)


# what they sell -------------------------------------------------------------------------------------------------

def _bait(m):
    _prices(m, (("CAMARON", "butter"), ("LISA | 4", "chalk"), ("HIELO | 2", "chalk")), 2.6)
    with m.at(.9, .75, 0):
        marine_more.rods(m, 0, .25, .3, 4, .22, 1.9)
    for x, tint in ((1.6, "white"), (2.25, "#2f6fa8"), (2.9, "red")):
        lathe(m, "plastic", [(.1, 0), (.13, .2), (.135, .21), (.12, .2), (.11, .12), (0, .12)], x, .12, 1.0, 9, limit=45, tint=tint)
    household.coolbox(m, 4.3, .05, 1.0, 180, "aqua")
    rooms.row(m, .3, 5.8, DEEP - .2, 1.45, ("packet", "jar", "packet", "crock"), .24, 9, plain=True), rooms.row(m, .3, 5.8, DEEP - .2, 1.93, ("jar", "packet"), .2, 9, plain=True)
    for k in range(6):
        x = .9 + .8 * k
        lathe(m, "foam", [(0, 0), (.05, .03), (.07, .11), (.05, .19), (0, .22)], x, -.03, 2.0, 7, limit=60, tint=(CORAL, CREAM)[k % 2])
        rod(m, "rope", (x, -.03, 2.2), (x, -.03, 2.68), .005, 3, end="none")


def _mango(m):
    _prices(m, (("MANGO", "butter"), ("CON CHILE | 3", "chalk"), ("CON TODO | 4", "chalk")), 2.6)
    for x, kind in ((.75, "gold"), (1.45, "lime"), (2.15, "orange"), (2.85, "red")):
        market.tray(m, x, .06, 1.02, .6, .5, kind, plain=True)
    for k in range(5):
        market.pineapple(m, 3.5 + .24 * k, .05 + .12 * (k % 2), 1.0)
    barroom.drinks(m, [(4.75, 0), (4.95, .1), (4.85, -.1)], 1.0, ("yellow", "coral"))
    rooms.row(m, .3, 5.8, DEEP - .2, 1.45, ("jar", "crock", "cups"), .3, 12, plain=True)


def _ducks(m):
    """Three rows of tin ducks on painted waves, a gun on a chain, and prizes nobody has won since spring."""
    for j, z in enumerate((1.12, 1.5, 1.98)):
        for k in range(7):
            _duck(m, .75 + .78 * k + .39 * (j % 2), DEEP - .42 - .05 * (j == 0), z + .05, .13, k % 2 == j % 2)
        xs = np.linspace(.2, LONG - .2, 25)
        top = [(x, z + .05 + .045 * (k % 2)) for k, x in enumerate(xs)]
        plate(m, "gloss", [(.2, z - .08), (LONG - .2, z - .08), *top[::-1]], .015, y=DEEP - .5 - .06 * (j == 0), tint=("#2f6f9f", TEAL, "#7fc0c0")[j])
    for x in (1.4, 3.6):
        box(m, "varnish", (x, -.1, 1.02), (x + .32, -.06, 1.1), bevel=.01), rod(m, "iron", (x + .3, -.08, 1.08), (x + .85, -.08, 1.08), .014, 6, tint="charcoal")
    for k in range(8):
        x, tint = .5 + .74 * k, (CORAL, GOLD, PINK, TEAL)[k % 4]
        for z, r in ((2.1, .11), (2.27, .08)):
            t = np.linspace(-math.pi / 2, math.pi / 2, 6)
            lathe(m, "canvas", list(zip(r * np.cos(t), z + r * np.sin(t))), x, .22, 0, 8, limit=70, tint=tint)
        for s in ENDS:
            lathe(m, "canvas", [(0, -.03), (.035, 0), (0, .03)], x + s * .055, .22, 2.34, 6, limit=70, tint=tint)
    _prices(m, (("10 TIROS", "butter"), ("2 PESOS", "chalk"), ("SIN LLORAR", "chalk")), 2.6)


def _duck(m, x, y, z, r, left):
    """A duck cut from tin, painted on the side one shoots at."""
    shape = np.array([(-1.5, .5), (-1.0, .0), (.5, -.1), (1.1, .4), (1.0, .9), (.95, 1.1), (1.45, 1.15), (1.4, 1.35), (1.05, 1.5), (.75, 1.75), (.35, 1.7), (.15, 1.4), (.3, .95), (-.6, .85)]) * r
    plate(m, "gloss", (shape * (-1, 1))[::-1] + (x, z) if left else shape + (x, z), .012, y=y, tint=GOLD)


def _ices(m):
    _prices(m, (("COCO", "butter"), ("GUAYABA", "chalk"), ("TODO 3", "chalk")), 2.6)
    box(m, "gloss", (.5, -.14, 1.0), (3.1, .36, 1.1), bevel=.01, tint=CREAM)
    for k in range(6):
        for j in range(2):
            x, y = .74 + .42 * k, .0 + .23 * j
            t = np.linspace(0, math.pi / 2, 4)
            lathe(m, "smooth", list(zip(.1 * np.cos(t), 1.1 + .07 * np.sin(t))), x, y, 0, 8, limit=60, tint=("#f2c6cf", "#e9dfb8", "#8fc7a5", "#8a5a3c", "#f0a860", "#d9607a", "#f4efe2", "#c9a0d0", "#f2d96a")[(k * 2 + j) % 9])
    m.quads("glass", [[(.5, -.16, 1.1), (3.1, -.16, 1.1), (3.1, .0, 1.42), (.5, .0, 1.42)]], tint="#a9c4c6", fade=.2)
    for k in range(4):
        x = 3.5 + .16 * k
        for j in range(3):
            lathe(m, "wicker", [(0, 0), (.04, .13), (.043, .13)], x, .05, 1.0 + .05 * j, 7, limit=60, tint="#d9a860")
    rooms.row(m, .3, 5.8, DEEP - .2, 1.45, ("cups", "jar", "cups"), .25, 14, plain=True)


def _fortune(m):
    """Curtains, a table with a ball, cards, candles; behind it a sky she painted herself."""
    for a, b, tied in ((.15, 1.25, 1), (LONG - 1.95, LONG - 1.0, 0)):
        n = 15
        xs = np.linspace(a, b, n)
        rows = [[(a + (x - a) * (f if tied else 1), .06 + .1 * (k % 2) * (1.25 - .5 * f), z) for k, x in enumerate(xs)] for z, f in ((1.02, .55), (1.3, .46), (1.5, .36), (1.56, .38), (1.8, .62), (2.1, .86), (2.45, 1))]
        m.both("canvas", rows, tint="#6a2f7c", under="#4a1f58")
    t = np.linspace(-1.2, math.pi / 2, 7)
    lathe(m, "gloss", [(.1, 1.0), (.1, 1.03), (.06, 1.05), (.07, 1.08)], 2.6, .1, 0, 10, limit=45, tint=GOLD)
    lathe(m, "led", list(zip(.13 * np.cos(t), 1.19 + .13 * np.sin(t))), 2.6, .1, 0, 12, limit=80, tint="#3f7f9f")
    for k in range(5):
        x = 3.1 + .16 * k
        m.quads("smooth", [[(x, -.08, 1.003), (x + .09, -.1, 1.003), (x + .12, .05, 1.003), (x + .03, .07, 1.003)]], tint=(CREAM, CORAL)[k % 2])
    for x in (1.7, 1.9, 4.2):
        rod(m, "smooth", (x, .2, 1.0), (x, .2, 1.0 + m.rnd(.1, .2)), .025, 7, tint=CREAM)
    for k in range(16):
        x, z = .5 + .34 * k, 1.6 + .55 * ((k * 7) % 5) / 5
        m.quads("gloss", [[(x, DEEP - .07, z - .05), (x + .035, DEEP - .07, z), (x, DEEP - .07, z + .05), (x - .035, DEEP - .07, z)]], tint=GOLD)
    box(m, "gloss", (.55, -.04, .3), (4.65, -.01, .8), bevel=.01, tint=NIGHT)
    words(m, "MANOS  CARTAS  MAREAS", "slab", (3.7, .24), 2.6, .55, GOLD, -.0425)


def _oysters(m):
    _prices(m, (("DOCENA | 9", "butter"), ("MEDIA | 5", "chalk"), ("LIMON GRATIS", "chalk")), 2.6)
    for x in (1.1, 2.3):
        kitchen.fish_tray(m, x, .08, 1.0, 0, 1.1, .5)
    for k in range(5):
        x = 3.6 + .3 * k
        lathe(m, "bottleglass", [(.03, 0), (.03, .1), (.012, .15), (.012, .2), (0, .2)], x, .05, 1.0, 6, limit=60, tint="#a33227")
    market.fruit(m, [(3.7 + .11 * k, -.1 + .05 * (k % 2), 1.0, 70 * k) for k in range(8)], "lime")
    rooms.row(m, .3, 5.8, DEEP - .2, 1.45, ("bottle", "crock"), .25, 16, plain=True)


def _hats(m):
    _prices(m, (("PALMA | 12", "butter"), ("CAPITAN | 15", "chalk"), ("SOL: GRATIS", "chalk")), 2.6)
    for k in range(7):
        for j, z in enumerate((1.45, 1.93)):
            _hat(m, .6 + .8 * k + .3 * j, DEEP - .2, z, m.pick(("straw", "#e9d9b0", CORAL, CREAM, "#7fb5ac")))
    for k in range(4):
        _hat(m, .7 + .85 * k, .1, 1.0, m.pick(("straw", "#e9d9b0", PINK))), _hat(m, .7 + .85 * k, .1, 1.05, "straw") if k % 2 else None
    for k in range(5):
        x = 4.3 + .1 * k
        m.both("canvas", [[(x, -.1, 1.55), (x + .07, -.1, 1.55)], [(x - .01, -.1, 2.2), (x + .08, -.1, 2.2)]], tint=(CORAL, TEAL, GOLD, PINK, GREEN)[k], under=CREAM)


def _hat(m, x, y, z, tint, size=1.):
    lathe(m, "wicker", [(0, .002), (.2 * size, .004), (.2 * size, .012), (.1 * size, .022), (.09 * size, .1 * size), (.05 * size, .13 * size), (0, .125 * size)], x, y, z, 10, limit=50, tint=tint)
    lathe(m, "canvas", [(.106 * size, .021 * size), (.1015 * size, .055 * size)], x, y, z, 10, limit=50, tint=m.pick((NIGHT, CORAL, TEAL)))


# what stands on their roofs -------------------------------------------------------------------------------------

def _ball(m, stuff, x, y, z, r, tint, seg=12, rows=7):
    t = np.linspace(-math.pi / 2, math.pi / 2, rows)
    lathe(m, stuff, list(zip(r * np.cos(t), r * np.sin(t))), x, y, z, seg, limit=70, tint=tint)


def _struts(m, x, low=-.52):
    for s in ENDS:
        beam(m, "iron", (s * x, 0, low), (s * x, 0, .2), .04, .04, up=(0, 1, 0), bevel=0, tint="charcoal")


def _fish_top(m):
    _struts(m, .5)
    with m.at(0, 0, .62, lean=-10):
        barroom.marlin(m, 0, 0, 0, 2.3)
        with m.at(turn=180):
            barroom.marlin(m, 0, 0, 0, 2.3, left=True)


def _mango_top(m):
    _struts(m, .2)
    lathe(m, "gloss", [(0, 0), (.3, .06), (.48, .3), (.5, .55), (.4, .85), (.2, 1.05), (0, 1.1)], 0, 0, 0, 14, limit=70, tint=GOLD)
    for k in range(4):
        a = k * 1.6
        tube(m, "gloss", [(.0, 0, .9), (.05 * math.cos(a), .05 * math.sin(a), 1.3)], .03, 5, tint="#7a4a2a")
        plate_leaf(m, a)
    lathe(m, "gloss", [(.46, .18), (.505, .33), (.512, .5)], 0, 0, 0, 14, limit=70, tint=CORAL)


def plate_leaf(m, a):
    c, s = math.cos(a), math.sin(a)
    q = [(0, 0), (.25, .1), (.5, 0), (.25, -.1)]
    top = [(u * c - v * s, u * s + v * c, 1.1 + .1 * math.sin(u * 5)) for u, v in q]
    m.quads("gloss", [top[::-1], top], tint=GREEN)


def _duck_top(m):
    _struts(m, .35)
    lathe(m, "gloss", [(0, 0), (.45, .05), (.62, .28), (.55, .5), (.3, .62), (0, .64)], 0, 0, 0, 14, limit=70, tint=GOLD)
    _ball(m, "gloss", -.38, 0, .88, .33, GOLD)
    lathe(m, "gloss", [(.0, -.0), (.14, .02), (.1, .09), (0, .1)], -.72, 0, .8, 8, limit=60, tint=CORAL)
    for s in ENDS:
        _ball(m, "gloss", -.62, s * .17, .97, .05, NIGHT, 8, 5)
        _ball(m, "gloss", .12, s * .52, .36, .2, "#d1942a", 10, 5)
    plate(m, "gloss", [(.5, .3), (.95, .62), (.72, .25)], .25, y=-.125, tint=GOLD)


def _cone_top(m):
    with m.at(0, 0, -.5, lean=8):
        lathe(m, "wicker", [(0, 0), (.1, .15), (.36, .95), (.4, .97), (.4, 1.04), (.3, 1.06)], 0, 0, 0, 12, limit=45, tint="#d9a860")
        for x, y, z, tint in ((-.16, 0, 1.18, "#e58aa0"), (.17, .08, 1.2, CREAM), (0, -.02, 1.5, "#8a5a3c")):
            _ball(m, "gloss", x, y, z, .27, tint)
        _ball(m, "gloss", .02, 0, 1.79, .07, "#b3202a", 8, 5)


def _moon_top(m):
    _struts(m, .2)
    t = np.linspace(math.radians(40), math.radians(320), 20)
    out, inner = np.stack([.62 * np.cos(t), .62 * np.sin(t)], -1), np.stack([.22 + .5 * np.cos(t * .93 + .22), .5 * np.sin(t * .93 + .22)], -1)
    for k in range(len(t) - 1):
        plate(m, "gloss", np.array([out[k], out[k + 1], inner[k + 1], inner[k]]) + (0, .72), .1, y=-.05, tint=GOLD)
    a = np.linspace(0, math.tau, 11)[:-1] + math.pi / 2
    r = np.where(np.arange(10) % 2, .09, .22)
    plate(m, "gloss", np.stack([r * np.cos(a) + .36, r * np.sin(a) + .8], -1), .08, y=-.04, tint=CREAM)


def _shell_top(m):
    """An oyster, open, with its pearl lit."""
    _struts(m, .3)
    a = np.linspace(0, math.tau, 17)
    wave = .62 + .05 * np.cos(a * 8)
    for tip, tint, inside in ((0, "#8d8f8a", "#e9e4da"), (-62, "#7d807c", "#ded8ee")):
        with m.at(0, .35, .15, tip=tip), m.at(0, -.45, 0):
            bowl = np.array([[(f * w * math.cos(t), f * w * math.sin(t) * .85, -.16 * (1 - f * f) * (1 if not tip else -1)) for t, w in zip(a, wave)] for f in (.05, .5, .85, 1.)])
            m.both("gloss", bowl, tint=inside if not tip else tint, under=tint if not tip else inside)
    _ball(m, "led", 0, -.15, .2, .17, "#cfc4b4", 12, 7)


def _hat_top(m):
    _struts(m, .3)
    with m.at(0, 0, .05, lean=-7):
        _hat(m, 0, 0, 0, "#e9cf8f", 4.4)
