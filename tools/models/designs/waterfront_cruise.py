"""The cruise pier: a concrete deck on fat piles, and on it a hall from 1958 whose roof is folded like paper. Ships come, a thousand people walk through, nobody
stays; the hall has benches for sixty all the same.

Sections stand end to end, so the deck runs out flush at y = +-31 and nothing blocks the ways past the hall (x 4 to 5.5 on either side). The deck is at 2, piles
and bollards every 4.3 m, the hall from y -6.2 to 15.5: as in kit_waterfront.py.
"""
import math

import numpy as np

from parts import docks, fittings, furniture_light, lamps, marine, marine_more, plants_more, signs_more, yard_more
from parts.wear import band, patches, stain
from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from .waterfront import ENDS, solid_words, street

DECK, HALF, LONG = 2.0, 7.0, 31.0
WIDE, BACK, FRONT, SILL, HEAD = 4.0, -6.2, 15.5, 2.95, 5.15          # the hall: half its width, its ends, its glass
SPOTS = np.linspace(-28, 28, 14)
WHITE, TURQ, YELLOW, CORAL, GREY = "#e9e4d4", "#3b9a98", "#e5b23c", "#d9694f", "#b6b3a8"


@model("cayo_cruise_pier_01", ground=None, tide=.35, dirt=1.)
def cruise_pier(m, n):
    _deck(m)
    _painted(m)
    _mended(m)
    _piles(m)
    _edges(m)
    _hall(m)
    _roof(m)
    _canopy(m)
    _inside(m)
    _names(m)
    _lights(m)
    _traffic(m)


def _deck(m):
    """Slabs cast in lengths of 7.75 with joints of tar, stains where the lorries stand, and the spalled edge a pier gets from fifty years of salt."""
    m.still = True
    for k in range(8):
        y0, y1 = -LONG + 7.75 * k - .012 * (k == 0), -LONG + 7.75 * (k + 1) + .012 * (k == 7)          # the first and the last run on to the edge
        for a, b in ((-HALF, 0), (0, HALF)):
            floor(m, "cement", [(b - .012 * (b == 0), y0 + .012), (b - .012 * (b == 0), y1 - .012), (a + .012 * (a == 0), y1 - .012), (a + .012 * (a == 0), y0 + .012)], DECK, cut=2.6, tint="#c3beb0", vary=.04)
    m.still = False
    m.quads("tar", [[(HALF - .02, -LONG, DECK - .012), (HALF - .02, LONG, DECK - .012), (-HALF + .02, LONG, DECK - .012), (-HALF + .02, -LONG, DECK - .012)]])
    m.quads("cement", [[(-HALF, -LONG, 1.1), (-HALF, LONG, 1.1), (HALF, LONG, 1.1), (HALF, -LONG, 1.1)]], tint="#8f8b80")
    for a, b in (((HALF, -LONG), (HALF, LONG)), ((HALF, LONG), (-HALF, LONG)), ((-HALF, LONG), (-HALF, -LONG)), ((-HALF, -LONG), (HALF, -LONG))):
        long = math.dist(a, b)
        with m.along(a, b):
            m.under = "spallraw"
            panel(m, "cement", [(0, 1.1), (long, 1.1), (long, DECK), (0, DECK)], tint="#aba698", cut=3)
            band(m, "streaks", 0, long, DECK, .85, .7)
            if long > 20:
                patches(m, "spallraw", 0, long, 1.12, 1.9, .28, cut=.45, low=.4)
    for x, y, w, h, kind in ((3, -20, 2.4, 1.6, "mud"), (-4.6, 22, 2, 1.2, "mud"), (5.2, 4, 1.2, 2.4, "mud"), (-2, -25, 1.5, 2.2, "mud"), (1.5, 27, 2.2, 1.2, "mud"), (-5, -2, 1.3, 2.0, "mud")):
        with m.at(0, 0, DECK + .004):
            stain(m, kind, x, y, w, h, .5, flat=True)
    for x, y in ((-3.6, -18.5), (4.4, 24.5), (2.2, -27)):
        yard_more.oil(m, x, y, DECK + .003, 1.1, .7)


def _painted(m):
    """What fifty years of harbour masters have painted on the concrete: the way past the hall, the way aboard, where nothing may stand."""
    lane, sides = [], []
    for s in ENDS:
        for k in range(8):
            y = -27.1 + 7.75 * k
            lane.append([oblong(1.05, 7.2, s * 4.85, y)])
            sides += [[oblong(.09, 7.2, s * (4.85 + e * .58), y)] for e in ENDS]
    with m.at(0, 0, DECK + .004, tip=-90):
        flat(m, "wallpaint", [("#5f9a8f", lane), ("#e6e0cf", sides)], 0, fade=.72)
        arrow = lambda x, y, s: [[[(x - .1, y - s * .7), (x + .1, y - s * .7), (x + .1, y + s * .1), (x + .3, y + s * .1), (x, y + s * .6), (x - .3, y + s * .1), (x - .1, y + s * .1)][::s]]]
        for s in ENDS:
            flat(m, "wallpaint", [("#e6e0cf", [q for y in (-20, -4, 11, 27) for q in arrow(s * 4.85, y, s)])], -.002, fade=.85)
        flat(m, "wallpaint", [("#e6e0cf", moved(lay("EMBARQUE", "block", fit=(5.6, 1.), fine=.05), 0, -21.5)), (YELLOW, [[oblong(5.9, .14, 0, -22.35)], [oblong(5.9, .14, 0, -20.65)]])], 0, fade=.8)
        hatch = [[[(x, 20.2), (x + .28, 20.2), (x + 1.18, 21.6), (x + .9, 21.6)]] for x in np.arange(-3, 1.9, .62)]
        flat(m, "wallpaint", [(YELLOW, hatch + [[oblong(6.2, .12, 0, 20.1)], [oblong(6.2, .12, 0, 21.7)]])], 0, fade=.8)
    with m.at(0, 0, DECK + .004, turn=180), m.at(tip=-90):
        flat(m, "wallpaint", [("#e6e0cf", moved(lay("SALIDA", "block", fit=(4.4, 1.), fine=.05), 0, -25))], 0, fade=.8)


def _mended(m):
    """Slabs cast again, in a frame of tar, gratings for the rain, two lids."""
    for x, y, w, d, paint in ((-1.9, -28.2, 2.8, 2.1, "#dad6c9"), (2.3, 28.6, 2.2, 3.2, "#9d988b"), (-5.9, 10.4, .9, 2.6, "#d6d2c6"), (1.2, -17.6, 2.0, 1.5, "#a8a294")):
        m.quads("tar", [[(x - w / 2 - .05, y - d / 2 - .05, DECK + .005), (x + w / 2 + .05, y - d / 2 - .05, DECK + .005), (x + w / 2 + .05, y + d / 2 + .05, DECK + .005), (x - w / 2 - .05, y + d / 2 + .05, DECK + .005)]])
        floor(m, "cement", oblong(w, d, x, y), DECK + .009, tint=paint)
    for x, y in ((-2.6, -15.6), (2.6, 23.2), (6.05, -11), (-6.05, 17.5)):
        box(m, "iron", (x - .3, y - .3, DECK), (x + .3, y + .3, DECK + .012), bevel=0, hide="b", tint="charcoal")
        for k in range(6):
            box(m, "tar", (x - .24 + .085 * k, y - .24, DECK + .006), (x - .2 + .085 * k, y + .24, DECK + .0145), bevel=0, hide="blrfk")
    for x, y in ((-3.5, -24.5), (3.6, 17.2)):
        lathe(m, "iron", [(.36, DECK), (.36, DECK + .014), (.31, DECK + .014), (.31, DECK + .009), (0, DECK + .012)], x, y, 0, 16, limit=40, tint="#6d6a63")


def _piles(m):
    for y in SPOTS:
        for s in ENDS:
            docks.pile(m, s * 5.8, y, -9, 1.0, .55, "concrete", tint="#a9a598", plain=True)
        box(m, "cement", (-6.7, y - .6, .72), (6.7, y + .6, 1.1), bevel=.03, hide="t", tint="#989487", cut=3)


def _edges(m):
    """Along either side a kerb with gaps at the bollards, tyres hung on chains, two ladders, a yellow line, numbers for the berths."""
    for s in ENDS:
        a, b = ((HALF, -LONG), (HALF, LONG)) if s > 0 else ((-HALF, LONG), (-HALF, -LONG))
        with m.along(a, b):
            step = SPOTS[1] - SPOTS[0]
            for k, y in enumerate(SPOTS):
                x = y + LONG
                _bollard(m, x, "#8c2f26" if k % 4 == 0 else "#33353a")
            for y in SPOTS[:-1]:
                _tyre(m, y + LONG + step / 2), _kerb(m, y + LONG + .55, step - 1.1)
            for x in (12.6, 47.05):
                docks.ladder(m, x, 0, DECK, -1.1, .5)
            _lines(m, step)


def _bollard(m, x, tint):
    """Cast iron with a waist, polished where the ropes go round it."""
    lathe(m, "gloss", [(.3, 0), (.3, .035), (.2, .06), (.15, .16), (.145, .3), (.2, .42), (.215, .47), (.16, .53), (0, .55)], x, .4, DECK, 11, limit=50, tint=tint)
    lathe(m, "steel", [(.151, .17), (.146, .29)], x, .4, DECK, 11, tint="silver")


def _kerb(m, x, long):
    box(m, "cement", (x, .02, DECK), (x + long, .26, DECK + .2), bevel=.02, hide="b", tint="#b9b4a4")
    for u in np.arange(x + .07, x + long - .4, 1.03):
        box(m, "gloss", (u, .016, DECK + .02), (u + .5, .264, DECK + .204), bevel=0, hide="b", tint=YELLOW)


def _tyre(m, x):
    """A lorry's tyre flat against the concrete on two chains."""
    with m.at(x, -.16, 1.3, tip=90):
        lathe(m, "rubber", [(.5, -.15), (.56, -.09), (.56, .09), (.5, .15), (.34, .15), (.3, .1), (.3, -.14)], seg=13, limit=50, tint="#2b2b2d")
    for s in ENDS:
        rod(m, "iron", (x + s * .3, -.17, 1.72), (x + s * .36, -.01, 1.98), .016, 5, tint="rust")


def _lines(m, step):
    """Ropes that came off a ship this morning: two coiled, one still hanging down to the water."""
    for k in (2,):
        x = SPOTS[k] + LONG
        marine_more.coil(m, x + .1, .95, DECK, .34, 4, 1, .03)
    x = SPOTS[5] + LONG
    docks.lashing(m, x, .36, DECK + .08, .16, 3, .03)
    tube(m, "rope", [(x + .1, .2, DECK + .16), (x + .3, .0, DECK + .05), (x + .36, -.1, 1.5), (x + .5, -.16, .2), (x + .9, -.3, -.5)], .03, 6)


# the hall -------------------------------------------------------------------------------------------------------

def _hall(m):
    """Steel frames every 1.55 m, panels in three colours below, glass above, and doors of glass at both ends."""
    box(m, "terrazzo", (-WIDE - .12, BACK - .1, DECK), (WIDE + .12, FRONT + .1, DECK + .06), bevel=.01, hide="b", tint="#cfc8b8", cut=3)
    for s in ENDS:
        a, b = ((WIDE, BACK), (WIDE, FRONT)) if s > 0 else ((-WIDE, FRONT), (-WIDE, BACK))
        with m.along(a, b):
            long = FRONT - BACK
            xs = np.linspace(0, long, 15)
            for k, (p, q) in enumerate(zip(xs, xs[1:])):
                _bay(m, p, q, (TURQ, WHITE, YELLOW, TURQ, CORAL, WHITE, TURQ)[k % 7])
            for x in xs:
                beam(m, "gloss", (x, .0, DECK), (x, .0, HEAD + .1), .09, .16, up=(0, 1, 0), bevel=.006, tint=WHITE)
            for z in (SILL, 4.3, HEAD):
                box(m, "gloss", (0, -.045, z - .035), (long, .05, z + .035), bevel=.006, tint=WHITE, cut=4)
            band(m, "splash", 0, long, DECK + .06, .5, .6, y=-.028)
    for s, y in ((-1, BACK), (1, FRONT)):
        with (street(m, FRONT) if s > 0 else m.along((-1, BACK), (0, BACK))), m.at(0 if s > 0 else 1):
            _end(m)


def _bay(m, p, q, paint):
    box(m, "gloss", (p + .045, -.024, DECK + .06), (q - .045, .03, SILL - .03), bevel=.008, tint=paint)
    for z0, z1 in ((SILL + .035, 4.265), (4.335, HEAD - .035)):
        m.quads("glass", [[(p + .04, .0, z0), (q - .04, .0, z0), (q - .04, .0, z1), (p + .04, .0, z1)]], tint="#5b7f80", fade=.18)


def _end(m):
    """Three pairs of doors with pulls of brass, glass over them."""
    for k in range(7):
        x = -WIDE + k * 2 * WIDE / 6
        beam(m, "gloss", (x, 0, DECK), (x, 0, HEAD + .1), .09 if k % 2 else .13, .16, up=(0, 1, 0), bevel=.006, tint=WHITE)
    for z in (4.3, HEAD):
        box(m, "gloss", (-WIDE, -.045, z - .045), (WIDE, .05, z + .045), bevel=.006, tint=WHITE, cut=4)
    for k in range(6):
        p, q = -WIDE + k * 2 * WIDE / 6, -WIDE + (k + 1) * 2 * WIDE / 6
        solid = k in (0, 5)
        if solid:
            box(m, "gloss", (p + .05, -.024, DECK + .06), (q - .05, .03, SILL), bevel=.008, tint=TURQ)
        else:
            box(m, "chrome", (p + .05, -.02, DECK + .06), (q - .05, .02, DECK + .3), bevel=.004, tint="silver")
            pull = q - .16 if k % 2 == 1 else p + .16
            rod(m, "brass", (pull, -.06, 3.0), (pull, -.06, 3.5), .014, 6, tint="gold")
        m.quads("glass", [[(p + .04, 0, z0), (q - .04, 0, z0), (q - .04, 0, z1), (p + .04, 0, z1)] for z0, z1 in ((SILL if solid else DECK + .3, 4.255), (4.345, HEAD - .045))], tint="#5b7f80", fade=.18)


def _folds(m, x0, x1, y0, y1, n, low, high, thick=.13, tint=WHITE):
    """A roof folded n times along y: ridges and valleys run across, and its ends show as a zigzag."""
    ys = np.linspace(y0, y1, 2 * n + 1)
    zs = [(low, high)[k % 2] for k in range(2 * n + 1)]
    top = lambda x, y, z: (x, y, z + thick)
    for k in range(2 * n):
        a, b = (ys[k], zs[k]), (ys[k + 1], zs[k + 1])
        m.quads("membrane", [[top(x1, *a), top(x1, *b), top(x0, *b), top(x0, *a)]], tint="#d9d5c8")
        m.quads("smooth", [[(x0, *a), (x0, *b), (x1, *b), (x1, *a)]], tint=tint)
        m.quads("gloss", [[(x1, *a), (x1, *b), top(x1, *b), top(x1, *a)], [(x0, *b), (x0, *a), top(x0, *a), top(x0, *b)]], tint=tint)
    m.quads("gloss", [[(x0, y0, low), (x1, y0, low), top(x1, y0, low), top(x0, y0, low)], [(x1, y1, low), (x0, y1, low), top(x0, y1, low), top(x1, y1, low)]], tint=tint)


def _roof(m):
    """Seven folds over the hall, with glass in the gables that the folds leave above the walls."""
    y0, y1, n = BACK - .55, FRONT + .55, 7
    _folds(m, -WIDE - .75, WIDE + .75, y0, y1, n, 5.24, 5.95)
    ys = np.linspace(y0, y1, 2 * n + 1)
    for s in ENDS:
        for k in range(n):
            a, c, b = ys[2 * k], ys[2 * k + 1], ys[2 * k + 2]
            tri = [(s * WIDE, a, 5.25), (s * WIDE, b, 5.25), (s * WIDE, c, 5.93)][::s]
            m.put("plastic", tri, [(0, 1, 2)], np.repeat([[s, 0, 0.]], 3, 0), tint="#31474a")
            back = [(s * (WIDE - .01), y, z) for _, y, z in tri][::-1]
            m.put("smooth", back, [(0, 1, 2)], np.repeat([[-s, 0, 0.]], 3, 0), tint="#cfc8b4")
        m.quads("smooth", [[(s * WIDE, y0, 5.25), (s * WIDE, y1, 5.25), (s * (WIDE - .01), y1, 5.25), (s * (WIDE - .01), y0, 5.25)][::-s]], tint="#cfc8b4")          # below them, where the folds run on past the walls
        beam(m, "gloss", (s * WIDE, BACK, 5.24), (s * WIDE, FRONT, 5.24), .2, .14, bevel=.01, cut=4, tint=WHITE)
    for y in (BACK, FRONT):
        box(m, "gloss", (-WIDE + .1, y - .1, HEAD + .04), (WIDE - .1, y + .1, 5.5), bevel=.01, tint=WHITE, cut=3)


def _canopy(m):
    """Where the coaches' passengers queue: three folds more on columns that open like a hand."""
    _folds(m, -5.4, 5.4, -12.3, -6.85, 3, 5.0, 5.45, .11, TURQ)
    for y in (-11.39, -7.76):
        for s in ENDS:
            beam(m, "cement", (s * 2.9, y, DECK), (s * 2.9, y, 3.7), .3, .22, up=(0, 1, 0), bevel=.03, tint=WHITE)
            for dx, dy in ((-1.3, 0), (1.3, 0)):
                beam(m, "cement", (s * 2.9, y, 3.6), (s * 2.9 + dx, y + dy, 5.16), .2, .2, bevel=.02, taper=.7, tint=WHITE)
            box(m, "gloss", (s * 2.9 - .165, y - .125, DECK), (s * 2.9 + .165, y + .125, DECK + .3), bevel=.006, hide="tb", tint="#3a4449")
        beam(m, "cement", (-5.2, y, 5.14), (5.2, y, 5.14), .16, .2, bevel=.01, tint=WHITE, cut=4)


def _inside(m):
    """Benches back to back, the counter with its clock, a wall with the islands on it, lamps like limpets."""
    z = DECK + .06
    for y in (-2.4, .6, 9.2, 12.0):
        for s in ENDS:
            _pew(m, s * 1.7, y, z, s)
    box(m, "gloss", (-2.2, 4.6, z), (2.2, 4.78, 5.0), bevel=.02, tint="#2b5f6c", cut=2)
    for s in ENDS:
        with (street(m, 4.79) if s > 0 else m.along((-1, 4.59), (0, 4.59))), m.at(0 if s > 0 else 1):
            _wall_side(m, s)
    box(m, "varnish", (-1.7, 5.6, z), (1.7, 6.2, z + 1.02), bevel=.015), box(m, "terrazzo", (-1.8, 5.5, z + 1.02), (1.8, 6.3, z + 1.07), bevel=.01)
    for x in (-.9, .9):
        box(m, "plastic", (x - .2, 5.75, z + 1.07), (x + .2, 5.8, z + 1.37), bevel=.01, tint="charcoal")
    _waiting(m)
    for y in np.linspace(BACK + 1.6, FRONT - 1.6, 5):
        for s in ENDS:
            lamps.bowl(m, s * 1.9, y, 5.3, .22, .2, lights=s > 0)


def _waiting(m):
    """A machine that keeps the money, palms that live on cold coffee, and over the doors which ship goes from which side."""
    z = DECK + .06
    for s in ENDS:
        with m.at(s * 3.0, 4.69, z):
            box(m, "plastic", (-.48, -.38, .04), (.48, .38, 1.85), bevel=.02, tint=(CORAL, TURQ)[s > 0])
            with m.along((.0, .381), (-1, .381)):
                signs_more.notice(m, "vending", 0, .96, .9, "stuck")
        for y in (BACK + .75, FRONT - .75):
            with m.at(s * 3.45, y, z):
                lathe(m, "gloss", [(.17, 0), (.24, .42), (.25, .46), (.21, .46), (.2, .4), (0, .4)], seg=10, limit=45, tint="#cfc6ae")
                for k in range(8):
                    a = k * 2.4
                    plants_more.fan(m, (0, 0, .38), (math.cos(a), math.sin(a), 1.2 + .25 * k), .55 + .06 * k, .5, plain=True)
    for y, name in ((BACK + 1.1, "PUERTA 1"), (FRONT - 1.1, "PUERTA 2")):
        box(m, "gloss", (-.95, y - .03, 4.32), (.95, y + .03, 4.66), bevel=.01, tint="#2b5f6c")
        for s in ENDS:
            rod(m, "iron", (s * .8, y, 4.66), (s * .8, y, 5.3), .01, 4, end="none", tint="charcoal")
            with m.along((0, y + s * .031), (-s, y + s * .031)):
                flat(m, "gloss", [(WHITE, moved(lay(name, "block", fit=(1.6, .22), fine=.06), 0, 4.49))], -.003)


def _wall_side(m, s):
    if s > 0:
        rows = (("ISLA DEL SOL", "08:15"), ("CAYO PERDIDO", "10:40"), ("LA HABANA", "--:--"), ("TIERRA FIRME", "17:05"))
        box(m, "plastic", (-1.7, -.05, 3.55), (1.7, 0, 4.75), bevel=.01, hide="f", tint="#14181b")
        for k, (place, time) in enumerate(rows):
            layers = [("#e5b23c", moved(lay(place, "typed", fit=(1.9, .15), fine=.08), -.6, 4.55 - .27 * k)), ("#f2ead6", moved(lay(time, "typed", fit=(.6, .15), fine=.08), 1.2, 4.55 - .27 * k))]
            flat(m, "led", layers, -.053)
    else:
        signs_more.mural(m, "sail", -.9, 4.0, 1.5, .98), signs_more.mural(m, "isles", .9, 4.0, 1.5, .98)


def _pew(m, x, y, z, s):
    """A bench of slats on steel, back to back with another, long enough for eight."""
    for q in ENDS:
        for k in range(3):
            beam(m, "teak", (x - 1.15, y + q * (.18 + k * .15), z + .42), (x + 1.15, y + q * (.18 + k * .15), z + .42), .125, .025, bevel=.004, cut=3)
        for k in range(2):
            beam(m, "teak", (x - 1.15, y + q * (.1 - .03 * k), z + .6 + k * .19), (x + 1.15, y + q * (.1 - .03 * k), z + .6 + k * .19), .02, .14, bevel=.004, cut=3)
    for u in (-.95, .95):
        beam(m, "steel", (x + u, y - .5, z + .4), (x + u, y + .5, z + .4), .04, .04, bevel=0, tint="charcoal"), beam(m, "steel", (x + u, y, z), (x + u, y, z + .9), .05, .05, up=(0, 1, 0), bevel=0, tint="charcoal")


def _names(m):
    """MUELLE DE CRUCEROS along both eaves and over the way in, letters standing free on a rail."""
    for a, b in (((WIDE + .8, 0), (WIDE + .8, 1)), ((-WIDE - .8, 1), (-WIDE - .8, 0))):
        with m.along(a, b), m.at(4.65 if a[0] > 0 else 1 - 4.65):
            for z in (6.14, 6.62):
                beam(m, "iron", (-3.55, .05, z), (3.55, .05, z), .03, .03, bevel=0, cut=12, tint="charcoal")
            for x in np.linspace(-3.3, 3.3, 6):
                beam(m, "iron", (x, .05, 5.5), (x, .05, 6.66), .03, .03, bevel=0, tint="charcoal")
            solid_words(m, "MUELLE DE CRUCEROS", "block", (9.6, .7), 0, 6.38, WHITE, CORAL, .08, .03, fine=.05)
    with m.along((-1, -12.32), (0, -12.32)), m.at(1):
        for z in (5.42, 5.72):
            beam(m, "iron", (-2.6, .05, z), (2.6, .05, z), .03, .03, bevel=0, cut=12, tint="charcoal")
        for x in (-2.4, -.8, .8, 2.4):
            beam(m, "iron", (x, .05, 5.1), (x, .05, 5.75), .03, .03, bevel=0, tint="charcoal")
        solid_words(m, "MUELLE DE CRUCEROS", "block", (7.2, .52), 0, 5.57, WHITE, CORAL, .07, .03, fine=.05)


def _lights(m):
    """Two masts with two arms, where the walkthrough hangs its lamps."""
    for y in (-15.2, 17.4):
        box(m, "cement", (-.35, y - .35, DECK), (.35, y + .35, DECK + .5), bevel=.03, hide="b", tint=GREY)
        for z in (DECK + .12, DECK + .3):
            box(m, "gloss", (-.354, y - .354, z), (.354, y + .354, z + .09), bevel=0, hide="tb", tint=YELLOW)
        lathe(m, "gloss", [(.1, DECK + .5), (.06, 6.9), (0, 6.95)], 0, y, 0, 10, limit=45, tint=TURQ)
        for s in ENDS:
            tube(m, "gloss", [(0, y, 6.5), (s * .7, y, 6.78), (s * 1.8, y, 6.82)], .035, 6, tint=TURQ)
            yard_more.lamp_head(m, s * 1.95, y, 6.84, .42, 4, 90 * s, plain=True)


def _traffic(m):
    """A trolley of suitcases nobody came back for, barriers, bins, a gangway's wheels chocked by the hall."""
    z = DECK
    with m.at(1.1, -9.2, z, turn=14):
        box(m, "steel", (-.9, -.45, .24), (.9, .45, .29), bevel=.006, tint="silver")
        for a in ENDS:
            for b in ENDS:
                with m.at(a * .7, b * .36, .1, lean=90):
                    lathe(m, "rubber", [(0, -.03), (.1, -.03), (.1, .03), (0, .03)], seg=10, limit=45)
            rod(m, "steel", (-.88, a * .42, .28), (-.88, a * .42, 1.1), .018, 6, tint="silver")
        rod(m, "steel", (-.88, -.42, 1.1), (-.88, .42, 1.1), .018, 6, tint="silver")
        for x, y, w, d, h, zz, paint in ((-.5, -.05, .62, .4, .5, .29, "#7a3b2a"), (.15, .1, .5, .34, .62, .29, "#2f5d7c"), (.62, -.08, .38, .3, .46, .29, "#c9a14a"), (-.42, .0, .5, .36, .28, .79, "#3d5a45")):
            box(m, "plastic", (x - w / 2, y - d / 2, zz), (x + w / 2, y + d / 2, zz + h), bevel=.03, tint=paint)
            tube(m, "plastic", [(x - .08, y, zz + h - .01), (x - .07, y, zz + h + .04), (x + .07, y, zz + h + .04), (x + .08, y, zz + h - .01)], .01, 5, tint="black")
    for s in ENDS:
        with m.along((s * 6.3, 19.2), (s * 6.3, 25.2)) if s > 0 else m.along((s * 6.3, 25.2), (s * 6.3, 19.2)):
            fittings.pipe_rail(m, ((0, 0, z), (6, 0, z)), 1.0, gap=1.5, tint=WHITE, seg=6)
        with m.along((WIDE + .09, 0), (WIDE + .09, 1)) if s > 0 else m.along((-WIDE - .09, 1), (-WIDE - .09, 0)):
            marine.lifebuoy(m, 12.2 if s > 0 else 1 - 12.2, 3.55, -.06, .36, plain=True)
    for x, y, turn in ((-3.2, 18.4, 180), (3.2, 18.4, 180), (-3.3, -14.0, 0), (3.3, -14.0, 0)):
        furniture_light.bench(m, x, y, z, 1.8, turn, TURQ)
