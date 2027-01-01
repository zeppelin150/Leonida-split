"""On the roof of the operations centre: the watch room with its leaning glass and the lit tables one sees at night, the radar's dome, the mast."""
import math

import numpy as np

from parts import lamps, marine, rooftop, smart, steel, wear
from shop.solids import beam, box, lathe, rod

from .airport_ops import GREY, NAVY, RED, WHITE
from .airport_plan import members, words

FOOT, SILL, HEAD, TOP = 7., 7.85, 9.55, 9.9
X, Y, LEAN = 5., 4., .42


def watch(m):
    cabin(m)
    tables(m)
    hat(m)
    dome(m)
    mast(m)


def cabin(m):
    """A white breast wall, and over it panes that lean out at their heads so that the lamps inside don't shine in the watchman's eyes."""
    q = [(X, -Y), (X, Y), (-X, Y), (-X, -Y)]
    for a, b in zip(q, q[1:] + q[:1]):
        long, n = math.dist(a, b), 6 if a[0] != b[0] else 5
        with m.along(a, b):
            box(m, "stucco", (-.0, 0, FOOT), (long, .14, SILL - .05), bevel=0, cut=1.5, hide="lrb", tint=WHITE)
            box(m, "gloss", (-.05, -.05, SILL - .06), (long + .05, .16, SILL), bevel=.01, cut=2, tint=RED)
            wear.band(m, "streaks", .05, long - .05, SILL - .06, .6, .6, y=-.002)
            glazing(m, long, n, door=a[1] == b[1] == -Y)
    with m.along((-X, -Y), (X, -Y)):
        box(m, "gloss", (7.2, -.03, FOOT + .05), (8.1, .0, SILL - .07), bevel=0, tint=NAVY)


def glazing(m, long, n, door):
    """Six panes across the long sides, five across the short, steel between them, a wider one at each corner."""
    low, top = np.linspace(0, long, n + 1), np.linspace(-LEAN, long + LEAN, n + 1)
    panes = [[(low[k], 0, SILL), (low[k + 1], 0, SILL), (top[k + 1], -LEAN, HEAD), (top[k], -LEAN, HEAD)] for k in range(n)]
    smart.sheet(m, panes, "#7fa39c", .26)
    for k in range(n + 1):
        if 0 < k:
            r = .1 if k == n else .05
            beam(m, "gloss", (low[k], 0, SILL - .02), (top[k], -LEAN, HEAD + .04), r, r * 1.5, bevel=0, tint="#3f4a4c")
    beam(m, "gloss", (top[0], -LEAN, HEAD), (top[-1], -LEAN, HEAD), .07, .1, bevel=0, cut=3, tint="#3f4a4c")
    if door:
        k = .74
        beam(m, "gloss", (0, -LEAN * k, SILL + (HEAD - SILL) * k), (long, -LEAN * k, SILL + (HEAD - SILL) * k), .05, .06, bevel=0, cut=3, tint="#3f4a4c")


def tables(m):
    """Desks round three sides with screens that glow, two chairs, a core with the chart of the straits on it."""
    m.quads("rubber", [[(-X, -Y, FOOT + .1), (X, -Y, FOOT + .1), (X, Y, FOOT + .1), (-X, Y, FOOT + .1)]], tint="#6c7376")
    for a, b, c, d in ((-X + .2, Y - .95, X - .2, Y - .2), (X - .95, -2.6, X - .2, Y - .95), (-X + .2, -2.6, -X + .95, Y - .95)):
        box(m, "plastic", (a, b, FOOT + .76), (c, d, FOOT + .82), bevel=.01, cut=2, tint="#8b6a48")
        box(m, "gloss", (a + .05, b + .1, FOOT + .1), (c - .05, d, FOOT + .76), bevel=0, cut=2, hide="tb", tint="#8f9896")
    for k, x in enumerate((-3.6, -2.5, -1.4, .9, 2.0, 3.1)):
        screen(m, x, Y - .5, m.rnd(-9, 9), ("#3f9a78", "#3b7fa6", "#c9a13a")[k % 3])
    for s in (-1, 1):
        for y in (-1.6, .3, 1.5):
            screen(m, s * (X - .5), y, -s * 90, ("#3b7fa6", "#3f9a78")[y > 0])
    lathe(m, "gloss", [(.42, FOOT + .1), (.42, FOOT + .95), (.36, FOOT + 1.02), (.355, FOOT + 1.005)], -.25, 1.6, seg=14, limit=40, tint=NAVY)          # the plot of the radar, flat like a table
    lathe(m, "led", [(.0, FOOT + 1.01), (.37, FOOT + 1.01)][::-1], -.25, 1.6, seg=16, tint="#4fd39a")
    box(m, "smooth", (-1.6, -3.3, FOOT + .1), (1.6, -1.9, TOP - .1), bevel=0, cut=1.5, hide="tb", tint="#dcd8cc")
    with m.along((-1.6, -3.3), (1.6, -3.3), FOOT + .1):          # its back, which one sees from the roof: a cupboard for the radios, a board of papers
        box(m, "steel", (.25, -.05, 0), (1.25, 0, 2.05), bevel=.008, hide="f", tint=NAVY)
        for u in (.72, .78):
            members(m, "steel", [(u - .012, .95, u + .012, 1.15)], -.085, -.05, "f", tint="silver")
        box(m, "steel", (.35, -.056, 1.5), (1.15, -.048, 1.85), bevel=0, hide="f", tint="#2b2f31")
        box(m, "plastic", (1.65, -.03, .95), (2.95, 0, 1.85), bevel=.008, hide="f", tint="#a98a5c")
        for k, tint in enumerate(("#efe9da", "#e6d9a8", "#efe9da", "#cfe0e4", "#efe9da")):
            a, b = 1.73 + .24 * k, 1.1 + .07 * (k * 3 % 4)
            m.quads("smooth", [[(a, -.034, b), (a + .2, -.034, b), (a + .2, -.034, b + .3), (a, -.034, b + .3)]], tint=tint)
    with m.along((1.6, -1.9), (-1.6, -1.9)):
        box(m, "gloss", (.3, -.04, FOOT + .95), (2.9, 0, FOOT + 2.3), bevel=.01, tint="#3b7fa6")
        islands(m)
    for x, y, turn in ((-2.1, 2.1, 10), (2.3, 2.0, -20), (-3.3, -.2, 80)):
        with m.at(x, y, FOOT + .1, turn):
            box(m, "canvas", (-.25, -.25, .42), (.25, .25, .52), bevel=.03, tint="#2f3a44"), box(m, "canvas", (-.23, -.3, .55), (.23, -.22, 1.1), bevel=.03, tint="#2f3a44")
            rod(m, "steel", (0, 0, .05), (0, 0, .42), .03, 6, tint=GREY), lathe(m, "steel", [(.28, 0), (.26, .05), (.03, .07)], seg=8, tint=GREY)
    lamps.downlights(m, [(0, 1.2, HEAD + .04)], .14), lamps.downlights(m, [(x, 1.2, HEAD + .04) for x in (-3.2, 3.2)], .14, lights=False)


def islands(m):
    """The chart: a string of keys in the blue."""
    for x, z, w, h in ((.7, 1.25, .2, .05), (1.0, 1.2, .24, .07), (1.35, 1.22, .18, .06), (1.7, 1.35, .3, .1), (2.1, 1.55, .25, .09), (2.5, 1.85, .2, .14), (1.2, 1.9, .5, .12)):
        m.quads("gloss", [[(x - w / 2, -.045, FOOT + z), (x + w * .4, -.045, FOOT + z - h * .5), (x + w / 2, -.045, FOOT + z + h * .6), (x - w * .3, -.045, FOOT + z + h)]], tint="#e6d9a8")


def screen(m, x, y, turn, tint):
    """A screen on its foot, looking along -y until it is turned."""
    with m.at(x, y, FOOT + .82, turn):
        box(m, "plastic", (-.3, -.02, .1), (.3, .03, .5), bevel=.008, tint="#2b2f31")
        box(m, "plastic", (-.06, -.02, 0), (.06, .06, .1), bevel=0, tint="#2b2f31")
        m.quads("led", [[(-.27, -.024, .13), (.27, -.024, .13), (.27, -.024, .47), (-.27, -.024, .47)]], tint=tint)
        m.quads("led", [[(-.2, -.026, .2 + .07 * k), (-.2 + .1 + .25 * ((k * 7 + int(x * 3)) % 3) / 2, -.026, .2 + .07 * k), (-.2 + .1 + .25 * ((k * 7 + int(x * 3)) % 3) / 2, -.026, .225 + .07 * k), (-.2, -.026, .225 + .07 * k)] for k in range(4)], tint="#d6f0e2")


def hat(m):
    """A flat roof that stands out over the glass, a red edge, and on it what sees and hears: lamp, siren, whips."""
    a, b = X + .72, Y + .72
    box(m, "gloss", (-a, -b, HEAD + .05), (a, b, TOP), bevel=.02, cut=2, tint=WHITE)
    for p, q in (((a, -b), (a, b)), ((a, b), (-a, b)), ((-a, b), (-a, -b)), ((-a, -b), (a, -b))):
        with m.along(p, q):
            long = math.dist(p, q)
            members(m, "gloss", [(0, HEAD + .1, long, HEAD + .26)], -.012, 0, "f", tint=RED)
            wear.band(m, "streaks", .05, long - .05, TOP - .02, .3, .6, y=-.014)
    with m.along((a, b), (-a, b)):
        box(m, "gloss", (a - 2.3, .12, TOP), (a + 2.3, .2, TOP + .62), bevel=.01, hide="b", tint=NAVY)
        words(m, "CG · 24 H", "block", (3.4, .42), a, TOP + .32, "#f4efe2", .116)
    for y in (-2.6, .2, 2.4):          # the joints of the roofing, and two vents
        box(m, "membrane", (-a + .1, y, TOP - .002), (a - .1, y + .12, TOP + .012), bevel=0, cut=2, hide="b", tint="#bdbab0")
    for x in (-2.6, 1.2):
        with m.at(x, 1.2, TOP):
            rooftop.vent(m, .45, .09, on="tar")
    for s in (-1, 1):
        with m.at(s * 4.6, 3.7, TOP, turn=-s * 32):
            rod(m, "steel", (0, 0, 0), (0, 0, .45), .04, 7, tint=GREY)
            with m.at(0, -.16, .62, tip=-78):
                lathe(m, "gloss", [(.0, 0), (.16, .0), (.23, .16), (.23, .38)], seg=14, limit=40, tint=NAVY), lathe(m, "led", [(.0, .378), (.232, .378)][::-1], seg=14, tint="#dfe9ee")
    marine.radar(m, 0, -2.8, TOP + .55, 2.2, 32), box(m, "steel", (-.2, -3.0, TOP), (.2, -2.6, TOP + .56), bevel=.02, tint=GREY)
    for x, y, high in ((-4.9, -3.9, 3.2), (4.9, -3.9, 2.6), (-3.4, -4.1, 2.2)):
        marine.whip(m, x, y, TOP, high, 2.)
    for k in range(3):
        with m.at(3.0, -3.2, TOP + .35 + .24 * k, turn=120 * k, tip=90):
            lathe(m, "gloss", [(.05, 0), (.07, .1), (.17, .28), (.15, .28), (.05, .1), (0, .1)], seg=10, tint=RED)
    rod(m, "steel", (3.0, -3.2, TOP), (3.0, -3.2, TOP + 1.0), .035, 6, tint=GREY)


def dome(m, r=2.2, at=(8., 0., 9.2)):
    """The radar's dome: panels of white resin in five belts, seams between them, on a drum of steel."""
    x, y, z = at
    lathe(m, "gloss", [(1.62, FOOT + .02), (1.62, FOOT + .62), (1.72, FOOT + .64), (1.72, FOOT + .74), (1.45, FOOT + .74)], x, y, seg=20, limit=40, tint=GREY)
    t = np.linspace(math.radians(-50), math.pi / 2, 8)
    lathe(m, "gloss", [(r * math.cos(u), z + r * math.sin(u)) for u in t], x, y, seg=20, limit=60, tint="#eeebe1", vary=.03)
    ring = np.linspace(0, 2 * math.pi, 21)
    for k, u in enumerate(t[1:-1]):
        pts = [(x + r * 1.002 * math.cos(u) * math.cos(v), y + r * 1.002 * math.cos(u) * math.sin(v), z + r * 1.002 * math.sin(u)) for v in ring]
        for p, q in zip(np.array(pts), np.array(pts[1:])):
            on = (q - p) / np.linalg.norm(q - p) * .006          # into the next one, or the joints gape
            beam(m, "gloss", p - on, q + on, .05, .03, bevel=0, end="none", tint="#c2c1b8")
    for k in range(20):
        belt = range(k % 2, len(t) - 2, 2)
        for j in belt:
            p, q = [(x + r * 1.002 * math.cos(u) * math.cos(ring[k]), y + r * 1.002 * math.cos(u) * math.sin(ring[k]), z + r * 1.002 * math.sin(u)) for u in (t[j], t[j + 1])]
            beam(m, "gloss", p, q, .05, .03, bevel=0, end="none", tint="#c2c1b8")
    for k in range(10):
        v = k * math.pi / 5
        rod(m, "steel", (x + 1.68 * math.cos(v), y + 1.68 * math.sin(v), FOOT + .74), (x + 1.68 * math.cos(v), y + 1.68 * math.sin(v), FOOT + .8), .03, 5, tint="silver")


def mast(m, x=-8., y=-3., top=14.):
    """A lattice mast with its stays, an arm for the signal flags, where the red pennant for small craft hangs, and two long whips beside it."""
    steel.box_truss(m, (x, y, FOOT), (x, y, top), .46, 13, .03, "#d6d3c8", "gloss", up=(0, 1, 0))
    box(m, "concrete", (x - .5, y - .5, FOOT), (x + .5, y + .5, FOOT + .2), bevel=.02, tint="#b5ad9e")
    for s, z in ((-1, 12.2), (1, 12.2)):
        rod(m, "gloss", (x, y, z), (x + s * 1.5, y, z), .03, 6, tint="#d6d3c8")
    for dx, dy in ((-3.2, -3.6), (-3.2, 4.2), (5.0, -3.6)):
        rod(m, "steel", (x, y, 12.6), (x + dx, y + dy, FOOT + .1), .008, 4, end="none", tint=GREY)
    for dx in (-2., 2.):
        marine.whip(m, x + dx, y, FOOT + .05, 6.9, 1.)
    for k, (z, r) in enumerate(((13.2, .32), (10.6, .42))):
        with m.at(x, y - .3, z, turn=(180, 150)[k], tip=-90):
            lathe(m, "gloss", [(0, 0), (r * .7, .05), (r, .2), (r, .24), (0, .3)], seg=14, tint="#e6e3d9")
    rod(m, "gloss", (x, y, top), (x, y, top + .5), .02, 5, tint=GREY)
    lathe(m, "led", [(.0, top), (.07, top + .02), (.07, top + .16), (0, top + .2)], x + .2, y, seg=8, tint="#e0402c")
    rod(m, "rope", (x + 1.4, y, 12.2), (x + 1.4, y, FOOT + .6), .007, 4, end="none")
    pennant(m, x + 1.4, y, 12.1)


def pennant(m, x, y, z, high=.9, long=1.9):
    u = np.linspace(0, 1, 10)
    net = np.array([[(x + a * long * .93, y + .14 * a * math.sin(a * 9 + k), z - high / 2 * (1 - k * (1 - a)) - .3 * a * a) for a in u] for k in (1, 0, -1)])
    m.both("canvas", net[::-1], tint="#cf3a2a", under="#cf3a2a")
