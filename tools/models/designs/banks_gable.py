"""The top of Tapia Trust's tower: cornice, corner turrets, a split gable with a stopped clock in it, and the copper barrel that hides behind all that.

The measures of the whole building stand here, because its parts meet at the cornice.
"""
import math

import numpy as np

from parts import wear
from shop.solids import box, lathe, plate, sweep

from .banks_arches import COPPER, CREAM, NAVY, ROSE
from .banks_back import louvres
from .banks_roof import deck, plant
from .banks_shell import belt, name, prism

X, Y0, Y1 = 9.8, -8.7, 8.5                                                 # the body
CORNICE, TOP = 25.3, 26.1
ROOF, RENDER = TOP - .75, "#e0cfae"
HALF, RISE, V0, V1 = 5.1, 3.65, Y0 + .9, Y1 - 1.7                           # the barrel: half its width, its height over the roof, where it starts and ends
VERDIGRIS = "#4f9481"                                                       # what runs off copper


def crown(m):
    """Everything above the cornice, and the cornice."""
    _cornice(m)
    _turrets(m)
    _gable(m)
    _barrel(m)
    _roofs(m)


def _cornice(m):
    """Three steps of stone round the top, the last of them the parapet."""
    path = [(-X, Y1), (-X, Y0), (X, Y0), (X, Y1)]
    for z0, z1, out, paint in ((CORNICE, CORNICE + .25, .3, CREAM), (CORNICE + .252, CORNICE + .498, .46, ROSE)):
        belt(m, "stone", path, z0, z1, out, .1, paint, closed=True, cut=1.8)
    belt(m, "stone", path, CORNICE + .5, TOP, .64, .3, CREAM, closed=True, inner=.8, cut=1.8)
    with m.along((X, Y1), (-X, Y1)):
        for k in range(21):
            x = 1.2 + k * .86
            box(m, "stone", (x - .11, -.44, CORNICE + .08), (x + .11, -.29, CORNICE + .26), 0, 2., "ft", tint=CREAM)


def _turrets(m):
    """A square pier of rose stone on every corner, and over the cornice a copper pyramid with a ball on it."""
    for sx in (-1, 1):
        for y0, y1 in ((Y1 - .7, Y1 + .22), (Y0 - .22, Y0 + .7)):
            x0, x1 = sorted((sx * (X - .7), sx * (X + .22)))
            box(m, "stone", (x0, y0, 5.9), (x1, y1, CORNICE + .01), .02, 1.6, "tb", tint=ROSE)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            box(m, "stone", (cx - .62, cy - .62, TOP - .01), (cx + .62, cy + .62, TOP + .55), .02, 1.5, "b", tint=CREAM)
            prism(m, "seam", cx, cy, [(TOP + .54, .62, .62), (TOP + .55, .7, .7), (TOP + .63, .7, .7), (TOP + 1.9, .06, .06)], tint=COPPER)
            lathe(m, "brass", [(0, -.02), (.12, .03), (.17, .15), (.12, .27), (0, .32)], cx, cy, TOP + 1.86, seg=12, tint="gold")


# the gable ----------------------------------------------------------------------------------------------------

def _gable(m):
    """A gable as wide as a house and two metres thick, split to make room for the clock."""
    mid, r = 2.95, 1.72
    notch = [(r * math.cos(t), mid + r * math.sin(t)) for t in np.radians(np.linspace(40, -220, 23))]
    with m.along((X, Y1 + .5), (-X, Y1 + .5)), m.at(X, 0, TOP - .02):
        plate(m, "stone", [(-6.7, 0), (6.7, 0), (6.7, .55), *notch, (-6.7, .55)], 2.3, tint=ROSE)
        for s in (1, -1):
            _raking(m, (s * 6.95, .5), (s * (notch[0][0] - .1), notch[0][1] + .07))
            for x in (3.5, 4.6):
                box(m, "steel", (s * x - .36, -.05, .55), (s * x + .36, .01, 1.27), .01, 2., "f", tint=COPPER)
        box(m, "stone", (-6.95, -.16, .01), (6.95, 2.46, .22), .02, 1.8, "b", tint=CREAM)
        name(m, "MCMLXXXIX", .46, 0, .72, "carved", "gloss", NAVY, deep=.04, off=.015, space=.16)
        box(m, "stone", (-.5, .1, .2), (.5, 1.9, 1.5), .02, 1.5, "b", tint=CREAM)
        for turn, deep, lost in ((0, 1.1, 8), (180, .9, None)):
            with m.at(0, 1.2, mid, turn):
                clock(m, 1.3, deep, lost=lost)
        for x, z, w, fall in ((4.05, .55, 1.9, .34), (-4.05, .55, 1.9, .34), (.9, 1.5, .5, .6)):
            wear.stain(m, "drip", x, z, w, fall, .6, -.004, tint=VERDIGRIS)


def _raking(m, a, b):
    """The sloping cornice on one half of the gable, over its whole thickness: cream stone under a sheet of copper."""
    a, b = np.array(a), np.array(b)
    up = np.array([-(b - a)[1], (b - a)[0]]) / np.linalg.norm(b - a)
    up = up if up[1] > 0 else -up
    for t, h, over, paint, stuff in ((.0, .24, .18, CREAM, "stone"), (.242, .07, .3, COPPER, "steel")):
        q = [a + up * t, b + up * t, b + up * (t + h), a + up * (t + h)]
        plate(m, stuff, [tuple(p) for p in q], 2.3 + 2 * over, y=-over, tint=paint)


def clock(m, r=1.3, deep=.5, at=(4, 9), lost=8):
    """A clock about the origin, standing out of a wall by deep: a copper rim, a face with a lamp behind it, bars for the hours, hands that stopped one afternoon.
    lost is the hour that has fallen off. 400 triangles."""
    with m.at(tip=90):
        lathe(m, "steel", [(r - .02, 0), (r, .02), (r, deep - .06), (r + .07, deep - .04), (r + .07, deep + .02), (r - .03, deep + .05), (r - .06, deep - .03)], seg=36, limit=40, tint=COPPER)
        lathe(m, "lamp", [(r - .05, deep - .03), (0, deep - .025)], seg=36, tint="#f6ecd0")
    y = -deep + .005
    for k in range(12):
        a = math.radians(90 - 30 * k)
        big = k % 3 == 0
        _hand(m, a, r * (.66 if big else .72), r * .88, .05 * r if big else .028 * r, .05 * r if big else .028 * r, y, "#c9bfa4" if k == lost else NAVY)
    hour, minute = at
    _hand(m, math.radians(90 - 30 * (hour + minute / 60)), -r * .12, r * .5, .05 * r, .03 * r, y - .025, NAVY)
    _hand(m, math.radians(90 - 6 * minute), -r * .16, r * .8, .04 * r, .018 * r, y - .04, NAVY)
    with m.at(0, y - .02, 0, tip=90):
        lathe(m, "brass", [(.07 * r, 0), (.06 * r, .035), (0, .04)], seg=10, tint="gold")


def _hand(m, a, near, far, w0, w1, y, paint):
    """A strip along a ray of the face, from near to far, w0 and w1 half its width at its ends."""
    d, n = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    q = [d * near - n * w0, d * far - n * w1, d * far + n * w1, d * near + n * w0]
    m.quads("gloss", [[(p[0], y, p[1]) for p in (q[0], q[1], q[2], q[3])]], tint=paint)


# behind it ----------------------------------------------------------------------------------------------------

def _barrel(m):
    """A barrel of copper from the gable to the back wall, gone green, its seams standing."""
    arc = [(HALF * math.cos(a), RISE * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
    m.grid("seam", [[(x, y, ROOF + z) for x, z in arc] for y in np.linspace(V1, V0, 9)], tint=COPPER, vary=.04)
    for y in np.linspace(V0 + .06, V1 - .3, 15):
        _seam(m, arc, y)
    with m.along((X, V1 - .02), (-X, V1 - .02)):                            # its front end shows through the split behind the clock
        m.put("stucco", [(X + x, 0, ROOF + z) for x, z in arc], [(0, k, k + 1) for k in range(1, len(arc) - 1)], tint="#8a5a4c")
    with m.along((-X, V0), (X, V0)):
        over = [(X + x * 1.03, ROOF + z * 1.045) for x, z in arc]              # the end wall stands a hand higher than the copper, with a coping
        plate(m, "stucco", over, .2, y=-.1, tint=RENDER)
        sweep(m, "stone", [(-.02, -.06), (.07, -.06), (.07, .26), (-.02, .26)], [(x, -.1, z) for x, z in over], up=(0, 1, 0), smooth=True, cut=9., tint=CREAM)
        louvres(m, X - 1.6, ROOF + .85, X + 1.6, ROOF + 2.45, -.206, "#a59a86")
        wear.stain(m, "drip", X + .3, ROOF + .78, 2.6, .8, .6, -.104)


def _seam(m, arc, y, w=.035, h=.055):
    """One standing seam over the barrel: two sides and a top."""
    far = [(x * (1 + h / HALF), z * (1 + h / RISE)) for x, z in arc]
    for lines_ in ([(y + w / 2, far), (y - w / 2, far)], [(y + w / 2, arc), (y + w / 2, far)], [(y - w / 2, far), (y - w / 2, arc)]):
        m.grid("seam", [[(x, b, ROOF + z) for x, z in line] for b, line in lines_], tint="#62a08d")


def _roofs(m):
    """Flat strips round the barrel, with the machines on them."""
    for x0, y0, x1, y1, wet in ((-X + .2, Y0 + .2, -4.9, Y1 - .2, 1), (4.9, Y0 + .2, X - .2, Y1 - .2, 1), (-4.9, Y0 + .2, 4.9, V0 + .1, 0), (-4.9, V1 - .1, 4.9, Y1 - .2, 0)):
        deck(m, x0, y0, x1, y1, ROOF, "cement", "#d9cfbd", puddles=wet)
    plant(m, [("packaged", 7.6, -2.5, 90), ("packaged", 7.6, 1.2, 90), ("hatch", 7.4, 4.6, 0), ("vent", -6.6, 2., 0), ("vent", -7.2, 2.4, 0), ("packaged", -7.5, -1.4, 90),
              ("stack", -7.6, -4.4, 0, dict(kind="drum", h=.8)), ("dish", -7.8, 5.2, 0, dict(r=.6, on="tar"))], ROOF)
