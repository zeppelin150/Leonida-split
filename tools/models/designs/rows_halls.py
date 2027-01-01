"""Houses that were built to be looked at: a cafeteria from the year of the first satellites, with a roof folded like paper and a window that leans out over the
street, and a dance hall with half a sun of coloured glass in its front and a parapet that climbs to the middle in steps.

Fronts are drawn in the frame of rows_house.street, roofs in the world's.
"""
import math

import numpy as np

from parts import modern
from parts.arcades import arches
from parts.doors import Arch
from parts.mouldings import moulding
from shop.solids import beam, box, lathe

from .rows_house import DECK, sheet, skin, street
from .rows_wear import band

THICK = .34


# paper -----------------------------------------------------------------------------------------------------------------------------------

def folds(h, n=4, high=.7, side=.4, **_):
    """Where the folds of such a roof run, as (x, how far above the eave) in the world. At an open end of the row they go out past the wall."""
    a, b = -h.half + (.05 if h.way >= 0 else -side), h.half + (side if h.way > 0 else -.05)
    return [(a + (b - a) * k / (2 * n), high * (k % 2)) for k in range(2 * n + 1)]


def lift(h):
    """How much higher than the eave the last fold meets the end wall."""
    (x0, a), (x1, b) = folds(h, **h.roofhow)[:2] if h.way < 0 else folds(h, **h.roofhow)[-2:]
    return a + (b - a) * (h.way * h.half - x0) / (x1 - x0)


def folded(m, h, n=4, high=.7, side=.4, out=.9, thick=.12, tint="white", under="turquoise", glass="#3d5862"):
    """A roof folded like paper, its edge a zigzag over the street, glass in the gables below it. 60 triangles a fold."""
    line, z, y0, y1 = [(x, h.eave + up) for x, up in folds(h, n, high, side)], h.eave, h.rearface - .25, h.face + out
    for (p, a), (q, b) in zip(line, line[1:]):
        c, d = a + thick, b + thick
        m.quads("felt", [[(p, y0, c), (q, y0, d), (q, y1 - .3, d), (p, y1 - .3, c)]], tint="#c9cdca", vary=.05)
        m.quads("concrete", [[(p, y1 - .3, c), (q, y1 - .3, d), (q, y1, d), (p, y1, c)], [(q, y1, b), (p, y1, a), (p, y1, c), (q, y1, d)],
                             [(p, y0, a), (q, y0, b), (q, y0, d), (p, y0, c)]], tint=tint)
        m.quads("stucco", [[(q, h.face - .1, b), (p, h.face - .1, a), (p, y1, a), (q, y1, b)], [(q, y0, b), (p, y0, a), (p, h.rearface + .05, a), (q, h.rearface + .05, b)]],
                tint=under, vary=.03)
        beam(m, "steel", (p, y1 + .012, c - .03), (q, y1 + .012, d - .03), .02, .07, bevel=0, end="none", tint="silver")
    if h.way:          # what juts out past the end wall, from below
        e, a = line[0] if h.way < 0 else line[-1]
        rear, front = h.rearface + .049, h.face - .099          # between the two strips that are drawn already
        q = [(e, rear, a), (h.way * h.half, rear, z + lift(h)), (h.way * h.half, front, z + lift(h)), (e, front, a)]
        m.quads("stucco", [q if h.way > 0 else q[::-1]], tint=under)
    for way, (x, a) in ((-1, line[0]), (1, line[-1])):
        q = [(x, y0, a), (x, y1, a), (x, y1, a + thick), (x, y0, a + thick)]
        m.quads("concrete", [q if way > 0 else q[::-1]], tint=tint)
    for (p, _), (x, top), (q, _) in zip(line[::2], line[1::2], line[2::2]):
        _gables(m, h, max(p, -h.half), x, min(q, h.half), (p, q), top, z, glass)


def _gables(m, h, a, x, b, ends, top, z, glass):
    """The two triangles of wall under one fold, glass to the street and render to the yard, cut off where the house ends."""
    at = lambda v: z + (top - z) * ((v - ends[0]) / (x - ends[0]) if v < x else (ends[1] - v) / (ends[1] - x))
    line = [(a, z), (a, at(a)), (x, top), (b, at(b)), (b, z)]          # from the left as one sees it from the yard, over the top
    fan = [(0, 2, 1), (0, 4, 2), (4, 3, 2)]
    m.put("stucco", [(u, h.rearface, v) for u, v in line], fan, tint=h.body), m.put("gloss", [(u, h.face - .06, v) for u, v in line], [t[::-1] for t in fan], tint=glass)
    beam(m, "gloss", (x, h.face - .03, z), (x, h.face - .03, top), .07, .06, up=(0, 1, 0), bevel=0, end="none", tint=h.trim)
    beam(m, "gloss", (a, h.face - .02, z + .04), (b, h.face - .02, z + .04), .08, .08, up=(0, 1, 0), bevel=0, end="none", tint=h.trim)


def canted(m, x0, x1, z0=4.75, z1=6.45, tip=13., parts=6, room="bar", tint="white", side="white"):
    """A long window that leans out over the street like a control tower's, so that the sun doesn't stand on the tables. 250 triangles."""
    lean, step = math.radians(tip), (x1 - x0) / parts
    high, out = (z1 - z0) / math.cos(lean), .1 + (z1 - z0) * math.tan(lean)
    with m.at(0, -.1, z0, tip=tip):
        lights = modern.sash(m, x0, 0, x1, high, 0, tint="silver", parts=parts, wide=.07)
        for a, b, place, tone in modern.rooms_along(m, parts, room):
            modern.look_in(m, lights[a:b], (x0 + step * a, 0, x0 + step * b, high), .045, None, .4, tone, place)
    for s, x in ((-1, x0 - .05), (1, x1 + .05)):
        q = [(x + s * .045, 0, z0), (x + s * .045, -.1, z0), (x + s * .045, -out, z1), (x + s * .045, 0, z1)]
        m.quads("gloss", [q if s < 0 else q[::-1]], tint=side)
        beam(m, "gloss", (x, -.08, z0), (x, .02 - out, z1), .1, .08, up=(0, 1, 0), bevel=0, end="none", tint=tint)
    box(m, "concrete", (x0 - .14, -.24, z0 - .14), (x1 + .14, 0, z0), bevel=.015, cut=1.5, hide="f", tint=tint)
    box(m, "concrete", (x0 - .14, -out - .12, z1), (x1 + .14, 0, z1 + .15), bevel=.015, cut=1.5, hide="f", tint=tint)
    band(m, "streaks", x0, x1, z0 - .14, 1., .5)


# half a sun -----------------------------------------------------------------------------------------------------------------------------------

def sunrise(m, h, z=4.62, r=2.1, top=7.35, rays=11, sun="#ffd35a", sky=("#ee8a3c", "#f6d9a2"), bars="white", bulbs=23, more=()):
    """A wall with half a sun in it, a fan of coloured glass four metres wide that lights up when the band plays. 700 triangles."""
    with street(m, h.face):
        skin(m, h, sheet(-h.half, h.half, DECK, z), kind=h.upskin)
        with m.at(-h.half):
            arches(m, h.w, top, [(h.half - r, h.half + r)], z, r, .24, Arch, h.body, h.body, (.2, .07, "stone", h.trim), steps=22, age=0)
        fan(m, z, r, rays, sun, sky, bars)
        box(m, "stone", (-r - .25, -.16, z - .14), (r + .25, .22, z), bevel=.02, cut=1.3, hide="f", tint=h.trim), band(m, "streaks", -r, r, z - .14, .7, .6)
        moulding(m, (-h.half, h.half), "string", DECK - .1, .17, .06, tint=h.trim, joint=0, steps=1)
        for a in np.linspace(.04, math.pi - .04, bulbs):
            with m.at((r + .1) * math.cos(a), -.07, z + (r + .1) * math.sin(a), tip=90):
                lathe(m, "led", [(.055, 0), (.045, .05), (0, .075)], seg=6, limit=80, tint="#fff0c4")          # they glow; the sun behind them gives the light
        for what in more:
            what(m, h)


def fan(m, z, r, rays, sun, sky, bars, y=.17, core=.3):
    """The glass in it, pane by pane, and the lead between."""
    arc = lambda q, a, b, n: [(q * math.cos(t), y, z + q * math.sin(t)) for t in np.linspace(a, b, n)]
    look = dict(up=(0, -1, 0), bevel=0, hide="b", tint=bars)
    inner = arc(r * core, 0, math.pi, 13)
    m.put("lamp", [(0, y, z), *inner], [(0, k + 1, k + 2) for k in range(12)], tint=sun)
    for k in range(rays):
        a, b = math.pi * k / rays, math.pi * (k + 1) / rays
        for p, q in ((core, .62), (.62, 1.01)):
            low, high = arc(r * p, a, b, 3), arc(r * q, a, b, 3)
            m.quads("gloss", [[low[i], high[i], high[i + 1], low[i + 1]] for i in range(2)], tint=sky[(k + (p == core)) % 2], vary=.05)
    for k in range(rays + 1):
        a = math.pi * k / rays
        beam(m, "gloss", (r * core * math.cos(a), y, z + r * core * math.sin(a)), (r * math.cos(a), y, z + r * math.sin(a)), .045, .05, end="none", **look)
    for q in (core, .62):
        ring = arc(r * q, 0, math.pi, 13)
        for a, b in zip(ring, ring[1:]):
            beam(m, "gloss", b, a, .06, .055, end="none", **look)


def ziggurat(m, h, steps=((1., .5), (.64, 1.4), (.34, 2.15)), out=.09, ribs=5, more=()):
    """A parapet that climbs to the middle in steps, each of them a hand before the last, and ribs up the middle one. 300 triangles."""
    with street(m, h.face):
        for k, (share, high) in enumerate(steps):
            x, y, low, top = share * h.half, -out * k, h.eave - .1 * (k > 0) + (steps[k - 1][1] - .5) * (k > 1), h.eave + high
            box(m, "stucco", (-x, y, low), (x, THICK - .005 * k, top), bevel=.014 * (k > 0), cut=1.1, hide="" if k else "b", tint=h.body)
            box(m, "stone", (-x - .05 * (k > 0), y - .06, top), (x + .05 * (k > 0), THICK + .05, top + .11), bevel=.02, cut=1.4, tint=h.trim)
            band(m, "streaks", -x, x, top, high * .8, h.age, y)
        for i in range(ribs):
            a = x * (-.78 + 1.56 * i / max(1, ribs - 1))
            box(m, "stone", (a - .05, y - .05, low + .0), (a + .05, y, top), bevel=.012, hide="ft", tint=h.trim)
        for what in more:
            what(m, h)


def trumpet(m, x, y, z, foot, tint="white"):
    """A column that opens like a trumpet into the slab it carries. 220 triangles."""
    lathe(m, "concrete", [(.21, foot), (.21, foot + .05), (.14, foot + .1), (.125, foot + 1.5), (.15, z - .66), (.21, z - .34), (.31, z - .12), (.42, z)], x, y, 0, 16,
          limit=50, tint=tint)
