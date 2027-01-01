"""What the three sisters on Parliament Square and the governor's house have in common: pink render, white stone, one family of windows, the islands' slabs of
whitewashed stone on the roofs, and dirt where seventy rainy seasons have left it.

Walls are drawn from their middle: side(m, "front", 4.4) puts x = 0 in the middle of that wall, x running to the right as one looks at it and outside towards -y.
"""
import math

import numpy as np

from parts import orders, roofs, wear
from parts.arched import Arched
from parts.mouldings import cornice, course, dentils, moulding
from parts.stone import _stops, balustrade, quoins, surround, walk
from parts.walls import render
from parts.windows import Window
from shop import letters
from shop.colour import shade
from shop.letters import lay, moved
from shop.solids import box, floor

PINK, WHITE, STONE, BOTTLE, IRON = "#f2b3aa", "#f6f2e8", "#d9cfb8", "#1f4a3a", "#2a2c2d"
TURN = dict(front=180., back=0., left=-90., right=90.)


def side(m, which, at, mid=0.):
    """A wall's frame about its middle: the one that looks this way and stands at from the middle of the house, mid being where its own middle is along it."""
    return m.at(*((mid, at) if which in ("front", "back") else (at, mid)), 0, turn=TURN[which])


# openings ------------------------------------------------------------------------------------------------------------------

def low(shade=BOTTLE, wall=PINK, w=1.1, h=2.2, **how):
    """A window of the ground floor, round-headed, a keystone over it."""
    return Arched(w, h, **{**dict(wall=("stucco", wall), wide=.16, key=True, trim=WHITE, shutters="louvre", shade=shade, pitch=.135, room="work", panes=(2, 2), age=.35), **how})


def high(shade=BOTTLE, hood="shelf", w=1.05, h=1.8, **how):
    """A window of the upper floor, square, under a hood of stone; without one where nobody looks."""
    if hood:
        how = dict(case="none", extra=surround(hood, .15, .05, WHITE, field="shell"), wide=.17) | how
    return Window(w, h, **{**dict(trim=WHITE, case="band", wide=.13, shutters="louvre", shade=shade, pitch=.135, room="work", panes=(2, 1), age=.4), **how})


def wall(m, half, z0, z1, spots, tint=PINK, age=.45, plinth=None):
    """One wall about its middle from z0 up to z1, and what stands in it: (x, z, opening)."""
    holes = [u.hole(x, z) for x, z, u in spots]
    render(m, [(-half, z0), (half, z0), (half, z1), (-half, z1)], holes, tint, age=age)
    for x, z, u in spots:
        with m.at(x, 0, z):
            u.draw(m)
    for h in [h for h in holes if h[1] > z0 + .4]:          # what the sills let through
        wear.band(m, "streaks", h[0] - .2, h[2] + .2, h[1] - .14, min(1., h[1] - z0 - .2), age * m.rnd(.5, 1.3), holes=holes)
    return holes


def gilt(m, text, size, x, z, y=0., tint="#bd9238", font="roman", deep=.024):
    """Letters of gilded board, each with as few corners as it can carry. 100 triangles a letter."""
    letters.raised(m, "gloss", moved(lay(text, font, size, fine=.05), x, z), deep, y - .002, tint, shade(tint, .5), soft=.004 * (deep > .025), back=False)


def tablet(m, text, size, z0, z1, tint, out=.1, x=0.):
    """A name on a smooth slab let into the beam of a portico from z0 up to z1, so that no moulding runs through the letters."""
    wide = letters.size_of(lay(text, "roman", size))[0] / 2 + .28
    box(m, "smooth", (x - wide, -out, z0), (x + wide, 0, z1), .012, tint=STONE)          # with its back: some hang lower than what is behind them
    box(m, "smooth", (x - wide + .05, -out - .012, z0 + .045), (x + wide - .05, -out, z1 - .045), .006, hide="f", tint=WHITE)
    gilt(m, text, size, x, (z0 + z1) / 2, -out - .012, tint)


def box_of(x0, y0, x1, y1):
    """A house's outline, walked with the house on the left."""
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# what goes round it ------------------------------------------------------------------------------------------------------------

def plinth(m, ring, top=.5, deep=.8, out=.12):
    """The foot of the house, of cut stone: a plain face down into the ground and a moulded edge at floor height."""
    pts = np.array(ring)
    for a, b in zip(pts, np.roll(pts, -1, 0)):
        long = math.dist(a, b)
        with m.along(a, b):
            m.still = True
            m.quads("ashlar", [[(-out, -out, -deep), (long + out, -out, -deep), (long + out, -out, top - .07), (-out, -out, top - .07)]], tint="#e2d8c2")
            m.still = False
            wear.band(m, "splash", -out, long + out, 0, .45, .7, y=-out)
    moulding(m, ring, "string", top - .12, .13, out + .05, True, tint=STONE)


def belt(m, ring, z, teeth=(), h=.5, out=.5, beam=.42, closed=True, age=.3):
    """What crowns the walls: a flat beam, and over it the cornice, its teeth only along the stretches that are looked at."""
    course(m, ring, z, .16, .06, "string", closed, tint=WHITE, age=0)
    pts = np.array(ring, float)
    for a, b in list(zip(pts, np.roll(pts, -1, 0)))[:None if closed else -1]:
        with m.along(a, b):
            long = math.dist(a, b) + .012          # as far as it stands out, so that two of them meet at a corner
            m.quads("smooth", [[(-.012, -.012, z + .1), (long, -.012, z + .1), (long, -.012, z + beam + .03), (-.012, -.012, z + beam + .03)]], tint=WHITE)
    cornice(m, ring, z + beam - .014, h, out, None, closed, tint=WHITE, age=age)
    w = h * .2
    for a, b in teeth:
        with m.along(a, b):
            dentils(m, (0, math.dist(a, b)), z + beam - .014 + h * .505 - w, w, w, w * .8, w * .8, out * .24, tint=WHITE)


def corners(m, spots, z0, z1, plain=False):
    """Long and short stones up the corners of a building: (which wall, where it stands, where the corner is along it)."""
    for which, at, x in spots:
        with side(m, which, at):
            quoins(m, x, z0, z1, 1 if x < 0 else -1, .78, .46, .42, .06, tint=WHITE, plain=plain or which == "back", age=.6)


# roofs --------------------------------------------------------------------------------------------------------------------------

def gabled(m, half, y0, y1, z, rise, over=.06, tint=WHITE, courses=7, drop=.236):
    """Two slopes of whitewashed slabs whose ridge runs from y1, where they lie on the mouldings of a pediment, back into the roof behind. drop: how far the board
    under the eaves reaches down."""
    k, e, ridge = rise / half, half + over, z + rise
    foot = z - over * k
    for s in (1, -1):
        q = [(s * e, y0, foot), (s * e, y1, foot), (0, y1, ridge), (0, y0, ridge)]
        roofs.cover(m, "stepped", q if s > 0 else [q[1], q[0], q[3], q[2]], tint, step=math.hypot(e, rise) / courses)
        m.quads("smooth", [[(0, y1 + .002, ridge - .09), (s * e, y1 + .002, foot - .09), (s * e, y1 + .002, foot + .05), (0, y1 + .002, ridge + .05)][::-s],
                           [(0, y1 - .002, ridge - .02), (s * e, y1 - .002, foot - .02), (s * e, y1 - .002, foot + .05), (0, y1 - .002, ridge + .05)][::s],
                           [(0, y1 - .002, ridge + .05), (s * e, y1 - .002, foot + .05), (s * e, y1 + .002, foot + .05), (0, y1 + .002, ridge + .05)][::s],          # the edge of that board
                           [(s * e, y0, foot - drop), (s * e, y1, foot - drop), (s * e, y1, foot + .04), (s * e, y0, foot + .04)][::s],
                           [(s * e, y0, foot - drop), (s * (e - .4), y0, foot - drop), (s * (e - .4), y1, foot - drop), (s * e, y1, foot - drop)][::s],
                           [(s * e, y1 + .002, foot - drop), (s * (e - .5), y1 + .002, foot - drop), (s * (e - .5), y1 + .002, foot + .5 * k), (s * e, y1 + .002, foot)][::s],
                           [(0, y0, ridge - .09), (0, y1, ridge - .09), (s * e, y1, foot - .09), (s * e, y0, foot - .09)][::s],
                           [(0, y0 + .0045, ridge - .09), (s * e, y0 + .0045, foot - .09), (s * e, y0 + .0045, foot + .05), (0, y0 + .0045, ridge + .05)][::s],
                           [(0, y0 + .005, ridge - .02), (s * e, y0 + .005, foot - .02), (s * e, y0 + .005, foot + .05), (0, y0 + .005, ridge + .05)][::-s]], tint=tint)
    box(m, "stucco", (-.11, y0, ridge - .02), (.11, y1, ridge + .1), .02, tint=tint)


def railing(m, path, h, gap, pier, z=0., tint=WHITE):
    """Stone balusters in the light kind, with lids on the blocks they stand on: without those one looks into them from above."""
    balustrade(m, path, h, gap, pier, plain=True, z=z, tint=tint)
    w, half, e = walk(path, z, False), .2, gap * .34 * .8
    lids = [.132 + (h - .27) * .09]
    if len({p[2:] for p in path}) > 1:          # on a slope one sees their heads too
        lids.append(.134 + h - .27)
    stops = _stops(w, pier, [0., w.long])
    for a, b in zip(stops, stops[1:]):
        long = b - a - 2 * half
        count = max(1, round(long / gap))
        for s in a + half + long * (np.arange(count) + .5) / count:
            with m.at(*w.at(s), turn=w.turn(s)):
                for up in lids:
                    floor(m, "stone", [(-e, -e), (e, -e), (e, e), (-e, e)], up, tint=tint)


# porticoes -----------------------------------------------------------------------------------------------------------------------

def portico(m, xs, y, back, z0, z1, style="ionic", r=.4, h=.95, rise=1.7, flutes=16, field=None, tints=None):
    """Columns in a row at y before a wall at back, a beam on them that runs back to the wall, and a pediment. field(m) draws what stands in it, in the wall's
    frame with z = 0 at its foot. tints: another paint and no flutes for some of the columns, as {number: paint}."""
    for k, x in enumerate(xs):
        odd = (tints or {}).get(k)
        orders.column(m, x, y, z0, z1, style, r, 0 if odd else flutes, odd or WHITE, turn=0)
    end, half = xs[-1], r * .84
    orders.entablature(m, [(end, back), (end, y), (-end, y), (-end, back)], z1, h, half=half, tint=WHITE, age=.3)
    for s in (-1, 1):          # the flat columns that answer them on the wall
        with side(m, "front", back):
            orders.pilaster(m, s * end, z0, z1, 2 * r, .1, style if style == "leafy" else "tuscan", tint=WHITE)
    with side(m, "front", y + half):
        orders.pediment(m, 2 * (end + half), rise, z1 + h, .3, h * .42, field=None, base=False, tint=WHITE)
        if field:
            with m.at(0, 0, z1 + h):
                field(m)
    return end + half + h * .42, y + half


def landing(m, x, y0, y1, z=.5, stuff="checker", count=3, tint=STONE):
    """The floor under a portico and the steps before it, as many and as deep as they stand on the islands."""
    box(m, "stone", (-x, y0 - .1, -.6), (x, y1, z - .012), .02, hide="bkt", cut=1.2, tint=tint)
    floor(m, stuff, [(-x + .32, y0 - .1), (x - .32, y0 - .1), (x - .32, y1 - .34), (-x + .32, y1 - .34)], z, cut=1.)
    for lo, hi in (((-x - .03, y1 - .34, z - .18), (x + .03, y1 + .04, z + .003)), ((-x - .03, y0, z - .1), (-x + .32, y1 - .34, z + .002)), ((x - .32, y0, z - .1), (x + .03, y1 - .34, z + .002))):
        box(m, "stone", lo, hi, .016, cut=1.1, tint=tint, vary=.04)
    for i in range(count):
        half, near, top = x + i * .3, y1 + i * .35, z - (i + 1) * z / count + .01
        for a, b in zip(*(lambda c: (c, c[1:]))(np.linspace(-half, half, 5) + [0, *m.dice.uniform(-.3, .3, 3), 0])):
            box(m, "stone", (a + .003, near - .05, -.6), (b - .003, near + .35, top), .016, hide="b" if i and half in (-a, b) else "bk", cut=1.3, tint=tint, vary=.05)          # the outer ones reach past the step behind them
