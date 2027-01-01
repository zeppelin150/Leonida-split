"""What stands at the front of an offshore bank: a revolving door, a cash machine, brass plates with names nobody can place, cameras, bollards, planters.

Things on a wall are in its own frame (x along, z up, outside is -y); things on the ground stand at x, y with their front to +y.
"""
import math

import numpy as np

from parts import fittings, gardens, plants, signs  # noqa: F401  (signs brings the neon stuffs)
from parts.modern import bars
from shop.solids import box, lathe, rod, sweep, tube

from .banks_glass import frame
from .banks_shell import script

COMPANIES = ("MERIDIAN BANK", "PALOMA NOMINEES LTD", "SHELL CO. (HOLDINGS)", "THIRD COUSIN TRUST", "P.O. BOX 9 S.A.", "NO FIXED ABODE LTD", "LUNES Y MARTES S.A.", "GENTLY USED FUNDS", "SEVEN REEFS CAPITAL",
             "NOBODY IN PARTICULAR", "COMPAÑÍA DEL SUR", "RAINY DAY TRUSTEES", "HALF MOON SHIPPING", "AFTER HOURS ASSETS", "THE WIDOW'S FUND", "SUBMARINO & HIJOS")


def sheet(m, q, glass=(.58, .68, .66), fade=.24):
    """Clear glass you can see from both sides."""
    q = np.asarray(q, float).reshape(-1, 4, 3)
    m.quads("glass", np.concatenate([q, q[:, ::-1]]), tint=glass, fade=fade)


# doors --------------------------------------------------------------------------------------------------------

def revolving(m, r=1.12, h=2.3, turn=28., metal="brass", tint="gold", cap=.42, lit=True, top=True):
    """A revolving door about the origin on a floor at z = 0: two curved glass sides, four wings about a post, a round head with a lamp in it. 620 triangles."""
    for side in (0, 180):
        t = np.radians(side + np.linspace(-44, 44, 7))
        x, y = np.cos(t) * r, np.sin(t) * r
        sheet(m, [[(x[k], y[k], .1), (x[k + 1], y[k + 1], .1), (x[k + 1], y[k + 1], h), (x[k], y[k], h)] for k in range(6)])
        for z0, z1 in ((0, .1), (h - .06, h)):
            tube_wall(m, metal, x, y, z0, z1, .03, tint)
        for k in (0, 6):
            lathe(m, metal, [(.032, 0), (.032, h)], x[k], y[k], 0, seg=8, tint=tint)
    for k in range(4):
        with m.at(turn=turn + 90 * k):
            _wing(m, r - .05, h, metal, tint)
    lathe(m, metal, [(.035, 0), (.035, h)], seg=8, tint=tint)
    lathe(m, metal, [(r + .05, h), (r + .06, h + cap)], seg=28, limit=20, tint=tint)
    if top:
        lathe(m, metal, [(r + .06, h + cap), (0, h + cap + .03)], seg=28, tint=tint)
    lathe(m, "smooth", [(0, h - .002), (r + .05, h)], seg=28, tint="chalk")
    lathe(m, "rubber", [(r, .008), (0, .01)], seg=24, tint="#4a4a4a")
    if lit:
        lathe(m, "lamp", [(0, h - .03), (.13, h - .025), (.15, h - .002)], r * .52, r * .1, 0, seg=10)


def tube_wall(m, stuff, x, y, z0, z1, half, tint):
    """A low curved band through points in plan, seen from both sides: the foot and head rail of curved glass."""
    way = np.stack([x, y], -1) / np.hypot(x, y)[:, None]
    for s in (1, -1):
        p = np.stack([x, y], -1) + way * half * s
        net = np.stack([np.column_stack([p, np.full(len(p), z)]) for z in (z0, z1)])
        m.grid(stuff, net if s > 0 else net[:, ::-1], tint=tint)
    a, b = (np.stack([x, y], -1) + way * half * s for s in (1, -1))
    for p, q, z in ((a, b, z1), (b, a, z0)):
        m.grid(stuff, np.stack([np.column_stack([p, np.full(len(p), z)]), np.column_stack([q, np.full(len(q), z)])]), tint=tint)


def _wing(m, r, h, metal, tint):
    """One leaf of a revolving door, from the post out along x."""
    for lo, hi in (((.03, -.02, .02), (r, .02, .24)), ((.03, -.02, h - .1), (r, .02, h - .02)), ((r - .05, -.02, .24), (r, .02, h - .1))):
        box(m, metal, lo, hi, 0, 9., tint=tint)
    sheet(m, [(.03, 0, .24), (r - .05, 0, .24), (r - .05, 0, h - .1), (.03, 0, h - .1)])
    for s in (-1, 1):
        tube(m, metal, [(r * .35, s * .02, 1.05), (r * .35, s * .07, 1.05), (r * .85, s * .07, 1.05), (r * .85, s * .02, 1.05)], .012, 5, tint=tint)


def swing(m, w=1.9, h=2.4, leaves=2, ajar=0., metal="steel", tint="charcoal", pull="silver", glass=(.58, .68, .66), deep=.06):
    """Glass doors you can see through, about the middle of their foot in a wall's frame: stiles, rails, a kick plate, long handles. 110 triangles a leaf."""
    wide = w / leaves
    for k in range(leaves):
        side = 1 if k == 0 else -1
        with m.at((k - leaves / 2 + (side < 0)) * wide, 0, 0, turn=ajar * side):
            a, b = (.006, wide - .006) if side > 0 else (-wide + .006, -.006)
            for lo, hi in (((a, 0, .01), (b, 0, .22)), ((a, 0, h - .09), (b, 0, h - .01)), ((a, 0, .22), (a + .07, 0, h - .09)), ((b - .07, 0, .22), (b, 0, h - .09))):
                box(m, metal, (lo[0], -deep / 2, lo[2]), (hi[0], deep / 2, hi[2]), 0, 9., tint=tint)
            sheet(m, [[(a + .07, 0, .22), (b - .07, 0, .22), (b - .07, 0, h - .09), (a + .07, 0, h - .09)]], glass)
            x = b - .035 if side > 0 else a + .035
            for s in (-1, 1):
                tube(m, "chrome", [(x, s * deep / 2, .8), (x, s * (deep / 2 + .05), .8), (x, s * (deep / 2 + .05), 1.5), (x, s * deep / 2, 1.5)], .013, 6, "none", tint=pull)


def front(m, w, h, xs, gap=None, transom=2.5, metal="steel", tint="charcoal", glass=(.66, .68, .62), fade=.24, half=.06, wide=.035, ends=(1, 1)):
    """A glass wall before a lobby, seen through from both sides, w wide and h high: posts at xs, rails at the foot, over the doors and under the ceiling.
    gap is the way in, from x to x, both among xs: no rail at its foot and no glass under the transom. ends says what stands at each end: 1 a post like
    the others, 2 a square one on the corner, in which the rails of the next wall end too, and 0 nothing, for that next wall."""
    way, far = gap or (0, 0), half + .012
    lone = np.clip(xs, wide, w - wide)[int(ends[0] != 1):len(xs) - int(ends[1] != 1)]
    frame(m, w, metal, [(x - wide, .06, x + wide, h) for x in lone], half + .01, "tb", tint=tint)
    for x in np.array((0, w))[np.array(ends) == 2]:
        box(m, metal, (x - far, -far, .06), (x + far, far, h), 0, 3., "tb", tint=tint)
    frame(m, w, metal, [(0, .06, way[0], .15), (way[1], .06, w, .15)][way[0] == 0:] + [(0, transom, w, transom + .09), (0, h - .09, w, h)], half, "lr", tint=tint)
    bays = list(zip(xs, xs[1:]))
    sheet(m, [[(a, 0, transom + .09), (b, 0, transom + .09), (b, 0, h - .09), (a, 0, h - .09)] for a, b in bays], glass, fade)
    sheet(m, [[(a, 0, .15), (b, 0, .15), (b, 0, transom), (a, 0, transom)] for a, b in bays if not way[0] <= a < way[1]], glass, fade)


# on the wall --------------------------------------------------------------------------------------------------

def plates(m, x, z, names=(), cols=2, rows=4, w=.36, h=.2, gap=.05, tint="gold", y=0., fine=3, skip=()):
    """A wall of small brass plates, the left top corner of the first at x, z, for companies that are never in. The first few can be read; the others
    have lines of engraving, as far as anyone ever looks. skip lists plates that have been unscrewed and left their shadow."""
    for k in range(cols * rows):
        i, j = k % cols, k // cols
        a, b = x + i * (w + gap), z - j * (h + gap) - h
        if k in skip:
            bars(m, "paint", [(a, b, a + w, b + h)], y - .002, y, "lrtb", tint="#6d5f4c")
            fittings.bolts(m, [(a + .03, y, b + h - .03), (a + w - .03, y, b + .03)], r=.005, plain=True)
            continue
        bars(m, "brass", [(a, b, a + w, b + h)], y - .014, y, "", tint=tint, vary=.14)
        if k < fine:
            script(m, names[k % len(names)], .03, a + w / 2, b + h * .62, y - .0155, "roman", fit=(w * .84, .034))
            bars(m, "paint", [(a + w * .3, b + h * .3, a + w * .7, b + h * .34)], y - .0155, y, "lrtb", tint="#3a2c1c")
        else:
            lines = [(m.rnd(.28, .42), .66, .1), (m.rnd(.14, .24), .5, .035), (m.rnd(.2, .34), .36, .05), (m.rnd(.2, .34), .25, .05)][:m.pick((2, 3, 4, 4))]
            bars(m, "paint", [(a + w * (.5 - s), b + h * f, a + w * (.5 + s), b + h * (f + t)) for s, f, t in lines], y - .0155, y, "lrtb", tint="#5a482e")


def cash(m, tint="teal", word="CAJERO 24 H", glow="#9fd6ff", hood=True):
    """A cash machine in a wall, about the middle of its foot on the ground: a steel face with screen, keys and slots under a lit sign. 900 triangles."""
    box(m, "chrome", (-.5, -.06, .55), (.5, .1, 2.05), .012, 1., "f", tint="silver")
    box(m, "gloss", (-.53, -.14, 2.05), (.53, .1, 2.42), .02, 1., tint=tint)
    script(m, word, .12, 0, 2.235, -.143, "heavy", "white", fit=(.9, .13))
    if hood:
        box(m, "lamp", (-.4, -.11, 2.035), (.4, -.07, 2.05), 0, 9., "t")
    box(m, "plastic", (-.4, -.1, 1.02), (.4, -.05, 1.9), .01, 1., tint="charcoal")
    bars(m, "neon", [(-.27, 1.5, .12, 1.8)], -.104, -.1, "lrtb", tint=glow)
    bars(m, "paint", [(-.22, z, .02, z + .018) for z in (1.72, 1.67, 1.59)], -.106, -.1, "lrtb", tint="#1f4a66")
    for s, x in ((1, -.31), (-1, .16)):
        bars(m, "plastic", [(x - .02, z, x + .02, z + .03) for z in (1.53, 1.6, 1.67, 1.74)], -.112, -.1, "", tint="silver")
    bars(m, "plastic", [(.22, 1.66, .35, 1.69), (.22, 1.52, .35, 1.56)], -.106, -.1, "lrtb", tint="black")
    bars(m, "neon", [(.21, 1.63, .36, 1.645)], -.108, -.1, "lrtb", tint="#7dff9a")
    with m.at(0, -.1, 1.26, tip=-52):
        box(m, "chrome", (-.3, -.02, -.12), (.3, .1, .12), .006, 2., "f", tint="silver")
        bars(m, "plastic", [(x - .022, z - .018, x + .022, z + .018) for x in (-.1, -.04, .02, .09) for z in (-.07, -.025, .02, .065)], -.028, -.02, "", tint="chalk")
    bars(m, "plastic", [(-.27, 1.08, .27, 1.14)], -.108, -.1, "", tint="black")
    box(m, "chrome", (-.34, -.26, .98), (.34, -.06, 1.01), .006, 2., tint="silver")


def dome(m, x, z, y=0., out=.16, tint="white"):
    """A black half globe on a bracket: you are seen. 110 triangles."""
    box(m, "plastic", (x - .05, y - out - .05, z), (x + .05, y, z + .07), .01, 2., tint=tint)
    lathe(m, "plastic", [(.075, 0), (.08, .03), (.05, .05)], x, y - out, z - .05, seg=12, tint=tint)
    lathe(m, "coloured", [(0, -.066), (.04, -.055), (.062, -.03), (.068, 0)], x, y - out, z - .05, seg=12, tint="#15171a")


def intercom(m, x, z=1.35, y=0., metal="chrome", tint="silver"):
    """A speaking grille, a lens and a button, and a slot for letters under them: as near as most people get."""
    bars(m, metal, [(x - .08, z - .15, x + .08, z + .15)], y - .018, y, "", tint=tint)
    bars(m, "paint", [(x - .045, z - .02 - k * .016, x + .045, z - .013 - k * .016) for k in range(5)], y - .0195, y, "lrtb", tint="black")
    lathe_on(m, "coloured", x, y - .018, z + .09, .022, "#101214")
    lathe_on(m, "brass", x, y - .018, z + .03, .014, "gold")
    bars(m, metal, [(x - .17, z - .48, x + .17, z - .38)], y - .014, y, "", tint=tint)
    bars(m, "paint", [(x - .135, z - .445, x + .135, z - .412)], y - .0155, y, "lrtb", tint="black")


def lathe_on(m, stuff, x, y, z, r, tint, deep=.012):
    """A small round thing standing out of a wall."""
    with m.at(x, y, z, tip=90):
        lathe(m, stuff, [(r, 0), (r * .9, deep), (0, deep * 1.3)], seg=9, tint=tint)


# on the ground ------------------------------------------------------------------------------------------------

def bollard(m, x, y, z=.05, high=.92, r=.065, tint="silver", stuff="chrome"):
    """A steel post with a slanted cap and a dark band. 140 triangles."""
    lathe(m, stuff, [(r + .03, 0), (r + .03, .012), (r, .014), (r, high - .16), (r * .88, high - .16)], x, y, z, seg=12, tint=tint)
    lathe(m, "rubber", [(r * .9, high - .16), (r * .9, high - .1)], x, y, z, seg=12, tint="black")
    lathe(m, stuff, [(r * .88, high - .1), (r, high - .1), (r, high - .015), (r - .015, high), (0, high + .004)], x, y, z, seg=12, tint=tint)


def planter(m, x0, y0, x1, y1, z0=.05, high=.55, stuff="concrete", tint="stone", plant="hedge", kind="glossy", wall=.09, plain=True):
    """A box for plants with a real rim and soil in it. plant: hedge, agave, snake, grass, bush or None."""
    path = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    sweep(m, stuff, [(0, 0), (0, high - .05), (.02, high - .05), (.02, high), (-wall, high), (-wall, high - .14)], [(a, b, z0) for a, b in path], closed=True, ring_closed=False, tint=tint)
    top = z0 + high - .1
    m.quads("soil", [[(x0 + wall, y0 + wall, top), (x1 - wall, y0 + wall, top), (x1 - wall, y1 - wall, top), (x0 + wall, y1 - wall, top)]])
    long, deep = x1 - x0 - 2 * wall, y1 - y0 - 2 * wall
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, top):
        _grow(m, long, deep, plant, kind, plain)


def _grow(m, long, deep, plant, kind, plain):
    """What stands in a planter that is so long and so deep, about its middle."""
    if long < deep:
        with m.at(turn=90):
            return _grow(m, deep, long, plant, kind, plain)
    if plant == "hedge":
        return plants.hedge(m, (-long / 2, 0), (long / 2, 0), m.rnd(.42, .5), deep * .9, kind, plain)
    step = {"agave": .9, "snake": .42, "grass": .3, "bush": .85}.get(plant, 1.)
    for k in range(n := max(1, round(long / step)) if plant else 0):
        x = (k + .5) / n * long - long / 2 + m.rnd(-.05, .05)
        with m.at(x, m.rnd(-.05, .05), 0, turn=m.rnd(0, 360), size=m.rnd(.85, 1.12)):
            if plant == "bush":
                plants.bush(m, kind, .8, .7, plain=plain)
            elif plant == "grass":
                gardens.tuft(m, "grass", ((0, 0, 0),), .5, 5)
            else:
                gardens.spiky(m, plant, .8 if plant == "agave" else .55, plain=plain)


def mat(m, x, y, z, w, d, tint="#3f3a34"):
    """A big bristle mat let into the floor in a brass frame."""
    m.quads("rubber", [[(x - w / 2, y - d / 2, z), (x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z)]], tint=tint)
    path = [(x + w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z), (x - w / 2, y + d / 2, z), (x - w / 2, y - d / 2, z)]
    sweep(m, "brass", [(.02, -.004), (.02, .004), (-.015, .004)], path, closed=True, ring_closed=False, tint="gold")


def ashes(m, x, y, z=.05, tint="charcoal"):
    """A steel post with a tray for cigarette ends, and the ones that missed."""
    lathe(m, "steel", [(.14, 0), (.13, .02), (.055, .03), (.055, .86), (.11, .9), (.11, .95), (.085, .95), (.07, .91), (0, .91)], x, y, z, seg=11, tint=tint)
    for _ in range(9):
        a, d, t = m.rnd(0, 6.28), m.rnd(.2, .8), m.rnd(0, 3.14)
        p = np.array([x + math.cos(a) * d, y + math.sin(a) * d, z + .006])
        rod(m, "plastic", p, p + (math.cos(t) * .05, math.sin(t) * .05, 0), .005, 4, end="none", tint="#d8c9a8")
