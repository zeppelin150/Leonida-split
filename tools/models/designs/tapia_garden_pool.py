"""The pool of Hacienda Tapia: blue water in a stone edge with a compass on its floor, three gilded lions that pour into it, and a pergola of stone and heavy timber
with a tiled bar under it. What stands about on the terrace is in tapia_garden_pool_things.py."""
import numpy as np

from parts import fittings, fountains, gardens, lamps, mouldings, orders, plants, pools, tilework, wear
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, floor, plate, rod, sweep, tube

from .hacienda_plan import BLUE, GOLD, IRON, PALE, PLASTER
from .tapia_garden_pool_things import bar_things, lounge, sunbathers, swan

X, Y, LOW = 12., 8.5, .1                                      # half the terrace and its height
EDGE, WET = .28, .23                                         # the top of the pool's stones, and its water
BEAM, HEAD = 2.66, 2.9                                       # the underside of the pergola's beams, and of its rafters
OAK = "#c49a6c"                                              # timber that stands in the sun
POSTS = (-11, -3.7, 3.7, 11)


@model("cayo_hacienda_pool_01", dirt=.7)
def pool(m, n):
    terrace(m)
    for x in (-5.2, 0, 5.2):
        lion(m, x)
    pergola(m)
    bar(m)
    bar_things(m, LOW)
    lounge(m, LOW)
    sunbathers(m, LOW)
    swan(m, 3.4, -2.6, WET)


def notched(x0, y0, x1, y1, r=.85, steps=5, inset=0.):
    """An oblong whose corners curve inwards, as in the pools of old palaces; or the line that runs inset metres inside it."""
    out, r = [], r + inset
    skip = np.degrees(np.arcsin(inset / r))
    for cx, cy, first in ((x0, y0, 90), (x1, y0, 180), (x1, y1, 270), (x0, y1, 0)):
        a = np.radians(np.linspace(first - skip, first - 90 + skip, steps + 1))
        out += list(zip(cx + r * np.cos(a), cy + r * np.sin(a)))
    return np.array(out)


def spaced(line, step):
    """The same outline with points on its straight sides too."""
    out = []
    for a, b in zip(line, np.roll(line, -1, 0)):
        count = max(1, round(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / count for k in range(count)]
    return np.array(out)


def terrace(m):
    """Clay tiles between bands of stone, the pool in the middle with painted tiles on the front of its edge."""
    line = spaced(notched(-8.4, -4.9, 8.4, 1.9), .9)
    pools.raised_pool(m, line, EDGE, (-X + .5, -Y + .5, X - .5, Y - .5), EDGE - LOW, .05, .6, "stone", PALE, "royal", ground="saltillo", wall="azulejoband", paint=None, steps=(-8.4, -1.5), wet="#58cbd6", deep=("#d6f7f0", "#3aa6c4"))
    bottom = .049                                                # just over the floor that raised_pool() lays
    pools.compass_rose(m, 0, -1.5, bottom, 1.75, ("#e9c46a", BLUE), 8)
    for grow, wide in ((0, .22), (.34, .07)):
        a, b = (notched(-8.4, -4.9, 8.4, 1.9, inset=g) for g in (.7 + grow, .7 + grow + wide))
        q = np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], 1)
        m.quads("pooltiles", np.concatenate([q, np.full((*q.shape[:2], 1), bottom + .003)], -1), tint=BLUE)
    i = X - .5, Y - .5
    for x0, y0, x1, y1 in ((-X, -Y, X, -i[1]), (-X, i[1], X, Y), (-X, -i[1], -i[0], i[1]), (i[0], -i[1], X, i[1])):
        floor(m, "stone", oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2), LOW, cut=1.2, tint=PALE)
    sweep(m, "stone", [(0, -.3), (0, LOW - .08), (.03, LOW - .07), (.035, LOW - .02), (.02, LOW), (0, LOW)], [(x, y, 0) for x, y in oblong(2 * X, 2 * Y)], closed=True, ring_closed=False, limit=50, tint=PALE)
    pools.pool_ladder(m, 8.43, -3.3, EDGE + .014, 90, deep=.3, steps=1)
    for x, y, w, d in ((-4, -5.9, 1.5, .7), (2, -6, 1.1, .6), (-9.6, -2, .8, 1.6), (5.4, 3.2, 1.6, .7)):
        wear.stain(m, "blot", x, y, w, d, .42, LOW + .004, flat=True)


def lion(m, x):
    """A stone block on the pool's edge with a gilded lion's head that spouts, and an urn of ferns on top of it."""
    y, z = 2.19, EDGE + .014
    orders.pedestal(m, x, y, z, z + .78, .5, out=.045, base=.13, cap=.11, panel=False, tint=PALE)
    for turn in (0, 180):
        with m.at(x, y, z, turn=turn):
            m.quads("azulejo", [[(-.19, -.256, .17), (.19, -.256, .17), (.19, -.256, .62), (-.19, -.256, .62)]], uv=[(0, 0), (.38, 0), (.38, .45), (0, .45)])
    with m.at(x, y - .256, z):
        mouldings.carved(m, "mask", 0, .41, .33, y=-.004, bulge=.07, tint=GOLD)
    t = np.linspace(0, 1, 9)
    mouth, drop = np.array((x, y - .31, z + .35)), z + .35 - WET
    line = np.stack([0 * t + x, mouth[1] - .62 * t, mouth[2] + .12 * t - (drop + .12) * t ** 2], -1)
    tube(m, "water", line, np.linspace(.016, .028, 9), 6, end="none", tint="#e6f4f4", fade=.82)
    fountains._froth(m, *line[-1][:2], WET + .004, .26)
    fountains.urn(m, x, y, z + .78, .5, tint=PALE, plain=True)
    with m.at(x, y, z + 1.2):
        greens(m)


def greens(m):
    """Ferns and red geraniums over the rim of an urn."""
    gardens.fern(m, .95, plain=True)
    gardens.tuft(m, "geranium", [(-.06, -.05, -.02), (.08, .03, -.02)], .3, 3, .6, heads=True)


# the pergola ----------------------------------------------------------------------------------------------------------

def pergola(m):
    """Stone columns on tiled blocks, squared beams and rafters with shaped ends, laths, and a bougainvillea at each end."""
    for x in POSTS:
        for y in (4.1, 7.9):
            orders.pedestal(m, x, y, LOW - .02, 1., .46, out=.05, base=.14, cap=.11, panel=False, tint=PALE)
            for turn in (0, 90, 180, 270):
                with m.at(x, y, LOW, turn=turn):
                    m.quads("azulejoband", [[(-.15, -.235, .2), (.15, -.235, .2), (.15, -.235, .65), (-.15, -.235, .65)]], uv=[(0, 0), (.3, 0), (.3, .45), (0, .45)])
            orders.column(m, x, y, 1., BEAM, "tuscan", .125, tint=PALE, plain=y > 5)
    timbers(m)
    plants.bougainvillea(m, [(-11.35, 8.2, LOW), (-11.4, 8.15, 1.5), (-11.3, 7.95, 2.85), (-9.6, 7.2, 3.1), (-7.6, 6.4, 3.14), (-5.6, 5.4, 3.12), (-4.2, 4.6, 3.06)], thick=.34, hang=1.1)
    plants.bougainvillea(m, [(11.35, 3.8, LOW), (11.4, 3.75, 1.6), (11.3, 3.95, 2.85), (9.8, 4.5, 3.1), (8., 5.6, 3.14), (6.6, 6.6, 3.1)], thick=.32, hang=1.1)
    for x in (-2, 0, 2):
        rod(m, "iron", (x, 5.9, 2.74), (x, 5.9, HEAD + .2), .008, 4, end="none", tint=IRON)
        lamps.spanish_lantern(m, x, 5.9, 2.78, .3, .85, plain=x != 0, tint=IRON)
    for x in (-7.4, 7.4):
        lamps.spanish_lantern(m, x, 6, HEAD + .19, .5, 1., plain=True, tint=IRON)


def timbers(m):
    """Two beams on the columns, rafters over them whose ends are sawn to a curve, and laths across."""
    look = dict(bevel=.014, tint=OAK)
    for y in (4.1, 7.9):
        beam(m, "bare", (-11.6, y, (BEAM + HEAD) / 2), (11.6, y, (BEAM + HEAD) / 2), .2, HEAD - BEAM, **look)
    end = [(0, 0), (.1, 0), (.16, .05), (.22, .06), (.3, .1), (.36, .18)]
    side = [(3.5 + .36 - u, HEAD + v) for u, v in end]
    outline = [(3.5, HEAD + .18), *side[::-1][1:-1], (3.86, HEAD), (8.04, HEAD), *[(8.4 - .36 + u, HEAD + v) for u, v in end[1:-1]], (8.4, HEAD + .18)]
    for x in np.linspace(-11.4, 11.4, 14):
        with m.at(x + m.rnd(-.02, .02), 0, 0, turn=90):
            plate(m, "bare", outline, .09, y=-.045, tint=OAK)
    for y in np.linspace(3.75, 8.15, 9):
        beam(m, "bare", (-11.75, y, HEAD + .2), (11.75, y, HEAD + .2), .05, .04, hide="", tint="#d2ac80")


def bar(m):
    """A tiled counter with a stone top, and behind it a wall with a painted ship over the shelf of bottles."""
    with m.at(0, 6.65, LOW):
        box(m, "stucco", (-2.9, -.25, 0), (2.9, .3, 1.02), bevel=0, hide="bt", tint=PLASTER)
        mouldings.moulding(m, oblong(5.8, .55, 0, .025), "base", 0, .12, .03, closed=True, tint=PALE)
        box(m, "stone", (-3.06, -.42, 1.02), (3.06, .37, 1.1), bevel=.022, tint=PALE, cut=.9)
        m.quads("azulejo", [[(-2.8, -.257, .14), (2.8, -.257, .14), (2.8, -.257, .74), (-2.8, -.257, .74)]], uv=[(0, 0), (5.6, 0), (5.6, .6), (0, .6)])
        m.quads("azulejoband", [[(-2.8, -.258, .77), (2.8, -.258, .77), (2.8, -.258, .92), (-2.8, -.258, .92)]], uv=[(0, 0), (5.6, 0), (5.6, .15), (0, .15)])
        for x in np.linspace(-2.2, 2.2, 5):
            box(m, "bare", (x - .05, -.38, .86), (x + .05, -.25, 1.02), bevel=.012, hide="ft", tint=OAK)
        tube(m, "brass", [(-2.8, -.4, .2), (2.8, -.4, .2)], .022, 8, tint=GOLD)
        for x in (-2.6, -.9, .9, 2.6):
            rod(m, "brass", (x, -.4, .2), (x, -.25, .2), .014, 6, end="none", tint=GOLD)
    with m.at(0, 8.24, LOW):
        t = np.linspace(-1, 1, 17)
        top = np.column_stack([2.6 * t, 2.14 + .34 * np.cos(t * np.pi / 2) ** 2])
        plate(m, "stucco", [(-2.6, 0), (2.6, 0), *top[::-1]], .2, tint=PLASTER, edge=None)
        with m.at(0, .1, 0):
            beamline = [(x, 0, z) for x, z in top]
            sweep(m, "stone", [(-.15, -.0), (.15, -.0), (.15, .035), (.11, .06), (-.11, .06), (-.15, .035)], beamline, smooth=True, caps="all", tint=PALE)
        tilework.tilepicture(m, "ship", 0, 1.6, 1.65, 1.05, scene="sea", size=.56, foot=.1)
        tilework.dado(m, -2.6, 2.6, .8, 0)
        box(m, "stone", (-2.55, -.34, .84), (2.55, .0, .9), bevel=.014, hide="f", tint=PALE, cut=.9)
        for x in (-2.35, -.8, .8, 2.35):
            box(m, "stucco", (x - .06, -.3, 0), (x + .06, 0, .84), bevel=0, hide="bt", tint=PLASTER)
    with m.along((2.6, 8.44), (-2.6, 8.44), LOW):
        tilework.dado(m, 0, 5.2, .95, 0)
        wear.band(m, "drip", .2, 5., 2.05, .8, .5, -.004)
        with m.at(1.3, -.02, 0):                                              # its back is seen from the garden: a vine on a trellis, the cook's tap, and the net for leaves
            plants.climber(m, 2.6, 2.1, "vine", .95, lattice="white", foot=.5, plain=True)
        fittings.tap_and_hose(m, .45, -.02, .62, side=.42, hook=1.2, age=0, plain=True)
        pools.skimmer(m, (4.75, -.5, -.06), (4.55, -.05, 2.3), tint=BLUE)
