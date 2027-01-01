"""The casino's bucket towers: each one a pail of sand turned over, with a smaller one on top of it and a lantern of glass; and the fourth, over which the red bucket still stands,
with its spade beside it."""
import math

import numpy as np

from parts import bends, signs
from parts.wear import stain
from parts.windows import Window
from shop.solids import box, floor, lathe, plate, rod, tube

from .resort_casino_plan import GOLD, MOULD, RED, ROOF, SAND, TOWER_R, TRIM, WET
from .resort_kit import bulbs, glass_dome, merlons, spot

LOWER = ((-.8, TOWER_R), (10.6, 3.66))
SHOP = (1.84, 2.1)
UPPER = ((11.2, 2.75), (15., 2.4))


def openings(front):
    """Small barred windows, one above the other round the stairs, and to the street a shop window."""
    holes = [(t, z, .7, 1.25) for t, z in ((90, 2.6), (60, 4.6), (0, 6.6), (-30, 8.2), (240, 6.9), (150, 7.3))]
    return holes + ([(180, 1.6, Window(1.84, 2.1, "fixed", panes=(1, 1), case="none", room="jewels", trim=GOLD, sash=GOLD))] if front else [])


def tower(m, x, y):
    front = y > 0
    with m.at(x, y):
        foot(m, front)
        rim(m, 3.66, 10.6, .62, 14)
        floor(m, "stucco", [spot(3.5, t) for t in range(0, 360, 20)], 11.05, cut=9., tint=SAND)
        bends.shaft(m, UPPER, [(t, 12.4, .55, 1.15) for t in (180, 60, 300)], tint=SAND, stuff="stucco", cols=36, cut=2.5, deep=.3, jamb="#3a2c22")
        for t in (180, 60, 300):
            with bends.on_shaft(m, UPPER, t, 12.4, 1.15):
                lattice(m, .55, 1.15, False)
        ribs(m, UPPER, 9, .1)
        rim(m, 2.4, 15., .5, 9, .6)
        floor(m, "tar", [spot(2.35, t) for t in range(0, 360, 20)], 15.48, cut=9., tint="#4a4038")
        glass_dome(m, 2.1, 2.5, 15.5, ribs=8, rings=3, sides=16, glass=("#3fb0ab", "#f2c35a", "#3fb0ab"), rib=.055, inner="#d08a34")
        points = [(*spot(2.47, t), 15.24) for t in range(0, 360, 15)]
        bulbs(m, points, [(*spot(1, t), 0) for t in range(0, 360, 15)], .075, ("#ffe6ad", "#ffb44a"))


def foot(m, front):
    """The lower pail, its ribs, its wet foot."""
    bends.shaft(m, LOWER, openings(front), tint=SAND, stuff="stucco", cols=48, cut=2.2, deep=.34, jamb="#3a2c22")
    for t, z, *size in openings(front):
        w, h = size if len(size) > 1 else SHOP
        with bends.on_shaft(m, LOWER, t, z, h):
            lattice(m, w, h, t == 180)
    ribs(m, LOWER, 12, .15, z0=1.35)                                    # from the edge of the wet foot, or one sees up into them
    lathe(m, "coral", [(TOWER_R + .1, -.15), (TOWER_R + .08, 1.35)], seg=48, tint=WET), lathe(m, "stucco", [(TOWER_R + .08, 1.35), (TOWER_R - .1, 1.5)], seg=48, tint=WET)
    bends.girdle(m, LOWER, "streaks", 10.5, 2.4, .5), bends.girdle(m, LOWER, "splash", 1.5, 1., .4)


def lattice(m, w, h, shop):
    """What closes an opening: gilt bars, or a show window of the jeweller who buys rings at a discount."""
    if not shop:
        m.quads("led", [[(-w / 2, .25, 0), (w / 2, .25, 0), (w / 2, .25, h), (-w / 2, .25, h)]], tint=m.pick(("#3a2c22", "#b9772e")))
        for x in np.linspace(-w / 2, w / 2, 4)[1:-1]:
            rod(m, "brass", (x, .1, 0), (x, .1, h), .025, 5, end="none", tint=GOLD)
        box(m, "smooth", (-w / 2 - .14, -.14, -.16), (w / 2 + .14, .06, .012), bevel=.03, tint=TRIM)
        stain(m, "drip", 0, -.16, w, 1.2, .5, -.03)
        return
    box(m, "brass", (-w / 2 - .12, -.16, -.16), (w / 2 + .12, .06, .012), bevel=.03, tint=GOLD)
    with m.at(0, -.1, h + .55):
        signs.lettered(m, (("ANILLOS", "motel", "#ffe9b8", 0, .1, 1.9, .34), ("new and nearly new", "script", "#ffe9b8", 0, -.2, 1.5, .17)), 2.3, .8, tint=RED, rim=GOLD, thick=.06, back=True)


def ribs(m, profile, n, r, z0=None):
    """The pail's ribs, pressed into the sand."""
    (a, ra), (b, rb) = profile
    low = a + .05 if z0 is None else z0
    rlow = ra + (rb - ra) * (low - a) / (b - a)
    for k in range(n):
        t = 360 * k / n + 15
        tube(m, "stucco", [(*spot(rlow + .02, t), low), (*spot(rb + .02, t), b)], (r, r * .85), 6, "none", tint=SAND)


def rim(m, r, z, h, n, size=1.):
    """The pail's rim, and the teeth on it."""
    lathe(m, "stucco", [(r - .02, -.35), (r + .22, -.2), (r + .28, 0), (r + .28, h - .1), (r + .2, h), (r - .5, h)], 0, 0, z, 40, limit=50, tint=SAND)
    merlons(m, r + .2, z + h, n, .9 * size + .05, .85 * size, .42 * size + .05, tint=SAND)


# the one that isn't finished --------------------------------------------------------------------------------------------------------

def unmoulded(m):
    """The fourth tower: the sand still inside the bucket, its rim three storeys up, and the spade as high as the dome, stuck where the roof would have leaked anyway."""
    with m.at(*MOULD):
        foot(m, True)
        rim(m, 3.66, 10.6, .3, 0)
        bucket(m, 10.75, 20.4, 4.45, 3.35)
    spade(m, MOULD[0] + 6.6, MOULD[1] - 9.4)


def bucket(m, z0, z1, r0, r1):
    """A child's bucket, upside down, its handle hanging. 1,500 triangles."""
    at = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    n = 48
    lathe(m, "plastic", [(0, .5), (r0 - .3, .5), (r0 - .3, 0), (r0 + .22, 0), (r0 + .28, .12), (r0 + .28, .5), (r0 + .2, .62), (at(z0 + .62), .62)], 0, 0, z0, n, tint="#c8242c")
    lathe(m, "plastic", [(at(z0 + .6), .6), (at(z0 + 2.3), 2.3)], 0, 0, z0, n, tint="#c8242c")
    lathe(m, "plastic", [(at(z0 + 2.3) - .02, 2.3), (at(z0 + 2.3) + .05, 2.3), (at(z0 + 2.3) + .05, 2.34), (at(z0 + 3.1) + .05, 3.1), (at(z0 + 3.1), 3.14)], 0, 0, z0, n, tint="#f4ead2")
    lathe(m, "plastic", [(at(z0 + 3.1), 3.1), (at(z1 - .9), z1 - z0 - .9), (at(z1 - .9) - .08, z1 - z0 - .85), (at(z1) - .2, z1 - z0 - .1), (r1 - .45, z1 - z0), (r1 - .7, z1 - z0), (r1 - .8, z1 - z0 - .12), (0, z1 - z0 - .12)], 0, 0, z0, n, tint="#c8242c")
    lathe(m, "plastic", [(1.6, 0), (1.6, .1), (1.45, .14), (1.35, .02)], 0, 0, z1 - .12, 24, tint="#b01f27")
    with m.at(0, 0, 0, turn=180), m.at(0, -at(z0 + 5.6) - .02, z0 + 5.6, tip=-6.5):
        star = [(r * math.sin(math.pi * k / 5), r * math.cos(math.pi * k / 5)) for k in range(10) for r in ((1.75, .78)[k % 2],)][::-1]
        plate(m, "plastic", star, .6, y=-.16, tint="#f2c03a")
    a = np.radians(np.linspace(0, 180, 25))
    for s in (-1, 1):
        with m.at(s * (r0 + .2), 0, z0 + .32, lean=90 * s):
            lathe(m, "plastic", [(.34, 0), (.34, .12), (.2, .2), (0, .22)], 0, 0, 0, 12, tint="#f2c03a")
    line = [((r0 + .36) * math.cos(v), (r0 + .5) * math.sin(v), z0 + .3 - 1.6 * math.sin(v)) for v in a]
    tube(m, "plastic", line, .11, 7, tint="#f4ead2")
    for t, z, w, h in ((207, z1 - 1.1, .6, 5.5), (151, z1 - 1.1, .7, 4.), (20, z1 - 1.1, .7, 6.), (330, z1 - 1.1, .6, 3.)):
        with bends.on_shaft(m, ((z0, r0), (z1, r1)), t, z - h, h), m.at(0, 0, h / 2, tip=-6.5):
            stain(m, "drip", 0, h / 2, w, h, .55, -.03)
    bends.girdle(m, ((z0, r0), (z1, r1)), "splash", z0 + .7, 1.5, .35)


def spade(m, x, y):
    """A spade to go with it, yellow once. It leans on nothing but the founder's promise."""
    with m.at(x, y, ROOF, turn=28, tip=7, lean=-5):
        outline = [(-1.5, 3.6), (-1.55, 1.6), (-1.2, .5), (-.5, -.15), (0, -.3), (.5, -.15), (1.2, .5), (1.55, 1.6), (1.5, 3.6), (1.1, 4.), (.3, 4.15), (-.3, 4.15), (-1.1, 4.)][::-1]
        plate(m, "plastic", outline[::-1], .22, y=-.11, tint="#e8b52e")
        box(m, "plastic", (-.16, -.24, 1.), (.16, .24, 4.4), bevel=.06, tint="#dca728")
        rod(m, "plastic", (0, 0, 4.1), (0, 0, 11.6), .24, 10, tint="#e8b52e")
        ring = [(1.05 * math.cos(v) * (1 if math.sin(v) < .6 else .96), 0, 12.45 + .95 * math.sin(v)) for v in np.linspace(-math.pi / 2, math.pi * 1.5, 25)]
        tube(m, "plastic", ring, .2, 8, tint="#e8b52e")
    for k in range(5):
        stain(m, "rustwide", x + m.rnd(-.8, .8), y + m.rnd(-.8, .8), 1.8, 1.4, .6, ROOF + .003 + .0005 * k, flat=True)
    lathe(m, "concrete", [(2.3, 0), (2.2, .25), (1.6, .45), (0, .5)], x, y, ROOF, 20, limit=60, tint="#d8cba9")
