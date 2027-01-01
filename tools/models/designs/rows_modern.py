"""The youngest houses of the rows, from the years when the ferry first brought cement: a screen of pierced blocks, upright fins, a roof folded like paper.

An upper takes the model and the house and draws in the frame of rows_house.street; how tall things are is counted from the ground.
"""
import math

import numpy as np

from parts import modern
from shop.colour import shade
from shop.solids import beam, box

from .rows_fronts import framebox
from .rows_house import DECK, WALK, WALL, opened, sheet, street
from .rows_trades import breezeblocks
from .rows_wear import band


def slab(m, x0, x1, z0, z1, y0=-.05, y1=.34, stuff="tiles", tint="turquoise", trim="white", age=.4):
    """A wall that stands by itself and rises over the roof, its edges capped. 90 triangles."""
    box(m, stuff, (x0, y0, z0), (x1, y1, z1), bevel=.012, cut=1., hide="b", tint=tint)
    box(m, "concrete", (x0 - .05, y0 - .05, z1), (x1 + .05, y1 + .05, z1 + .1), bevel=.014, cut=1.6, tint=trim)
    band(m, "streaks", x0, x1, z1, 1.6, age, y0), band(m, "splash", x0, x1, z0, .7, age, y0)


def screened(m, h, tower=(-4.1, -2.4, 9.6), size=.42, kind="diamond", z0=3.62, z1=7.9, tile="turquoise", stuff="tiles", more=()):
    """A front that is all screen in a frame of concrete, and beside it a tower that carries the name. tower is its left, its right, its top, in the frame of the street."""
    left, right, top = tower
    a, b = (right, h.half) if left < 0 else (-h.half, left)
    with street(m, h.face):
        for x0, x1, v0, v1 in ((a, b, z0, z0 + .2), (a, b, z1 - .2, z1), (a, a + .2, z0 + .2, z1 - .2), (b - .2, b, z0 + .2, z1 - .2)):
            box(m, "concrete", (x0, -.1, v0), (x1, .5, v1), bevel=.014, cut=1.2, hide="f", tint=h.trim)
        breezeblocks(m, a + .2, b - .2, z0 + .2, z1 - .2, h.body, size, .13, .04, kind, gap=.1)
        m.quads("stucco", [[(b, .5, h.eave - .1), (a, .5, h.eave - .1), (a, .5, z1 - .02), (b, .5, z1 - .02)]], tint=h.accent)
        m.quads("concrete", [[(b, .501, z1 - .2), (a, .501, z1 - .2), (a, .501, z1 - .01), (b, .501, z1 - .01)]], tint=h.trim)
        band(m, "streaks", a, b, z1, .9, h.age, -.103), band(m, "streaks", a, b, z0 + .2, .2, .9, -.103)
        slab(m, left, right, WALK, top, stuff=stuff, tint=tile, trim=h.trim, age=h.age)
        rest = (-h.half, left) if left < 0 else (right, h.half)          # what is left between the tower and the next house
        for x0, x1, v0 in ((*rest, 3.2), (a, b, 3.2)):
            if x1 - x0 > .05:
                box(m, "stucco", (x0, .1, v0), (x1, .5, z1 if (x0, x1) == rest else z0), bevel=0, cut=1.4, hide="b" if (x0, x1) == rest else "fb", tint=h.accent)
        for what in more:
            what(m, h)


def finned(m, h, n=9, out=.5, z0=DECK - .1, z1=7.5, panel_="orange", other="white", sill=4.85, foot=3.2, more=()):
    """Blades of concrete from floor to roof that keep the low sun off, panels in two paints between their feet, windows above those."""
    half, step = h.half, h.w / n
    with street(m, h.face):
        box(m, "concrete", (-half, -out, z0 - .2), (half, .3, z0), bevel=.014, cut=1.2, hide="f", tint=h.trim)
        box(m, "concrete", (-half, -out - .12, z1), (half, .3, z1 + .22), bevel=.014, cut=1.2, tint=h.trim)
        _behind(m, h, .285, h.eave - .05, z1 + .02)          # into the slab, whose edge is chamfered
        m.quads("stucco", [_strip(h, foot, z0 - .2)], tint=h.body)
        _flank(m, h, foot, z0)
        for k in range(n + 1):
            x = min(max(-half + step * k, .05 - half), half - .05)
            box(m, "concrete", (x - .045, -out + .03, z0), (x + .045, .05, z1), bevel=.01, cut=1.3, hide="tbf", tint=h.body)
        for k in range(n):
            a, b = -half + step * k + .045, -half + step * (k + 1) - .045
            box(m, "gloss", (a, .0, z0), (b, .05, sill), bevel=0, hide="lrbf", tint=panel_ if (k * 2 + k // 3) % 5 < 2 else other)
            box(m, "concrete", (a, -.1, sill - .05), (b, .13, sill + .02), bevel=.008, hide="lrf", tint=h.trim)
        lights = modern.sash(m, -half + .05, sill + .02, half - .05, z1, .08, tint="silver", parts=n, wide=.05, cross=(sill + (z1 - sill) * .74,))          # two panes to a bay
        for a, b, place, tone in modern.rooms_along(m, n, "hotel"):
            modern.look_in(m, lights[2 * a:2 * b], (-half + step * a, sill, -half + step * b, z1), .125, None, .5, tone, place)
        band(m, "streaks", -half, half, z0, .2, .8, -out - .003), band(m, "streaks", -half, half, z1 + .22, .22, .8, -out - .123)
        for what in more:
            what(m, h)


def _behind(m, h, y, z0, z1, tint=None):
    """The back of a front that rises over its roof, a little into the walls of the houses beside it."""
    m.quads("stucco", [[(h.half, y, z0), (-h.half, y, z0), (-h.half, y, z1), (h.half, y, z1)]], tint=tint or h.body)
    for s in (-1, 1):
        if s != -h.way:
            box(m, "stucco", (min(s * (h.half - .04), s * (h.half + .1)), y - .08, z0), (max(s * (h.half - .04), s * (h.half + .1)), y - .003, z1 - .01), bevel=0, hide="b",
                tint=tint or h.body)


def _strip(h, z0, z1):
    """The front between a canopy and the rooms. At an open end it stops where its side stands, or one sees round its edge."""
    a, b = -h.half + .005 * (h.way > 0), h.half - .005 * (h.way < 0)
    return [(a, 0, z0), (b, 0, z0), (b, 0, z1), (a, 0, z1)]


def _flank(m, h, z0, z1):
    """At an open end, the side of what lies between a canopy and the rooms."""
    if h.way:
        x = -h.way * (h.half - .005)
        y = h.face - WALL + .02          # a little way in behind the end wall, which stands 5 mm before it
        q = [(x, y, z0), (x, 0, z0), (x, 0, z1), (x, y, z1)]
        m.quads("stucco", [q if h.way > 0 else q[::-1]], tint=h.body)


def slipcover(m, h, top=8.5, low=4.05, cols=15, rows_=3, gone=(), loose=(), out=.15, tint=None, old="#c6a488", rust="#9a5a3c", foot=3.2, more=()):
    """Ribbed sheets on rails, which an owner had hung before his grandfather's front in 1958 so that it would look like tomorrow. gone: the sheets that have
    come down since, as (column, row from below), loose: those that hang by one corner. Behind them the old front is still there."""
    half, wide, high = h.half, h.w / cols, (top - low) / rows_
    with street(m, h.face):
        opened(m, h, sheet(-half, half, DECK, top), h.front, tint=old, kind="stucco")
        _behind(m, h, .3, h.eave - .1, top, old)
        m.quads("stucco", [_strip(h, foot, DECK)], tint=old)
        _flank(m, h, foot, DECK)
        _rails(m, half, out, np.linspace(low, top, rows_ + 1), np.arange(0, cols + 1, 3) * wide - half, rust)
        _sheets(m, half, wide, high, low, out, [(i, j) for j in range(rows_) for i in range(cols)], gone, loose, tint or h.body)
        _returns(m, half, out, low, top, shade(tint or h.body, .8))
        box(m, "steel", (-half - .01, -out - .05, top), (half + .01, .34, top + .1), bevel=.012, cut=2., hide="lr" if not h.way else "", tint=h.trim)
        box(m, "steel", (-half, -out - .04, low - .1), (half, .02, low), bevel=.01, cut=2., hide="f", tint=h.trim)
        for what in more:
            what(m, h)


def _sheets(m, half, wide, high, low, out, places, gone, loose, tint):
    for i, j in places:
        if (i, j) not in gone:
            with m.at(-half + wide * i, -out, low + high * (j + 1)):
                _hung(m, wide, high, shade(tint, m.rnd(.84, 1.07)), (i, j) in loose, any(math.dist((i, j), other) < 1.1 for other in gone))


def _rails(m, half, out, zs, xs, rust):
    """What the sheets are screwed to: rails across at the heights zs, uprights at the places xs."""
    for k, z in enumerate(zs):
        beam(m, "steel", (-half, -out + .05, z), (half, -out + .05, z), .05, .06, bevel=0, cut=2., tint="charcoal" if k % (len(zs) - 1) else "grey")
    for x in np.clip(xs, .03 - half, half - .03):
        beam(m, "steel", (x, -out + .07, zs[0]), (x, -out + .07, zs[-1]), .05, .05, up=(0, 1, 0), bevel=0, cut=3., tint=rust)


def _hung(m, wide, high, tint, loose, bare):
    """One sheet, from its upper left corner. loose: it hangs by that corner alone. bare: there is a gap beside it, so one sees its back."""
    with m.at(0, -.05 * loose, 0, lean=m.rnd(9, 17) * m.pick((-1, 1)) if loose else 0):
        _ribbed(m, wide, high, tint, loose or bare)


def _returns(m, half, out, low, top, tint):
    """The sheets that close the cover at both its ends, seen from either side."""
    for s in (-1, 1):
        for e, way in ((.006, -1), (0, 1)):          # a hand's breadth over the end wall, or the two would lie in one plane
            x = s * (half + e)
            front = (s * half, -out)          # both begin at the edge of the sheets, so that no slit is left between them
            m.quads("steel", [[(x, .3 * e / .006, low), (*front, low), (*front, top), (x, .3 * e / .006, top)][::s * way]], tint=tint)


def _ribbed(m, w, h, tint, back=False, ribs=3, deep=.032):
    """A sheet with folded ribs, hung from its upper left corner. 24 triangles a side."""
    xs, ys = [0.], [0.]
    for k in range(ribs):
        for t, d in ((.18, 0), (.3, 1), (.66, 1), (.78, 0)):
            xs.append((k + t) / ribs * w), ys.append(-deep * d)
    xs, ys = np.array(xs + [w]), np.array(ys + [0.])
    q = [[(a, c, -h), (b, d, -h), (b, d, 0), (a, c, 0)] for a, b, c, d in zip(xs, xs[1:], ys, ys[1:])]
    m.quads("gloss", q, tint=tint)
    if back:
        m.quads("steel", [[(x, y + .003, z) for x, y, z in p[::-1]] for p in q], tint="grey")
        m.quads("steel", [[(0, .003, -h), (0, 0, -h), (0, 0, 0), (0, .003, 0)], [(w, 0, -h), (w, .003, -h), (w, .003, 0), (w, 0, 0)]], tint=tint)          # its edges


def plain(m, h, z1=None, things=None, more=(), strips=(), panels=(), foot=DECK - .3):
    """A wall of smooth render with long windows in it: strips are frames that stand out round a part of it (x0, x1, z0, z1), panels fields of colour. foot:
    where it begins, over a thin canopy lower than the floor of the rooms."""
    with street(m, h.face):
        opened(m, h, sheet(-h.half, h.half, foot, z1 or h.eave), h.front if things is None else things, kind="stucco"), _flank(m, h, foot, DECK)
        for x0, x1, a, b in strips:
            framebox(m, x0, x1, a, b, .42, .13, h.trim)
        for x0, x1, a, b, tint in panels:
            box(m, "gloss", (x0, -.025, a), (x1, .0, b), bevel=.006, cut=1.2, hide="f", tint=tint)
            for x in np.arange(x0 + .06, x1 - .08, .16):          # ribs of sheet metal from top to bottom
                box(m, "gloss", (x, -.055, a + .05), (x + .07, -.025, b - .05), bevel=0, cut=2., hide="ft", tint=tint, vary=.04)
        for what in more:
            what(m, h)
