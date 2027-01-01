"""The houses of 1938: round corners, windows that run round them, eyebrows, lines like a ship's at speed, a blade of neon, a marquee.

An upper or an arcade takes the model and the house. What follows a corner is drawn in the world's frame, about the middle of the house; the rest in
rows_house.street.
"""
import math

import numpy as np

from parts.mouldings import moulding
from parts.orders import column
from parts.rooms import pane, seen, slice_of
from parts.wear import stain
from shop.outline import lines, oblong
from shop.solids import beam, box, floor, lathe, plate, rod, sweep

from .rows_arcades import between, lintels, slick, soft
from .rows_house import BACK, CEILING, CROSS, DECK, DEEP, RISE, WALK, WALL, joined, opened, part, sheet, street
from .rows_signs import art, fitted, tubes, writing
from .rows_wear import band

LINE = [(0, 0), (1, .12), (1, .88), (0, 1)]          # the section of a raised band


# round a corner -----------------------------------------------------------------------------------------------------------

def bend(h, r, inset=0., lead=None, tail=None, n=10, turned=False):
    """The line of the front as points (x, y), left to right as one stands before it: so many metres of the end wall (lead), the round corner, and so many of
    the front (tail); all of it up to the next house if tail is left out. turned lets it turn into the wall where it ends, for a moulding to be closed there."""
    cx, cy, R = h.half - r, h.face - r, r - inset
    line = [(cx + R * math.cos(a), cy + R * math.sin(a)) for a in np.linspace(0, math.pi / 2, n + 1)]
    inward = lambda *p: [p] if turned else []
    if lead:
        line = [*inward(h.half - inset - .15, cy - lead), (h.half - inset, cy - lead), *line]
    if tail:
        line = [*line, (cx - tail, h.face - inset), *inward(cx - tail, h.face - inset - .15)]
    elif tail is None:
        line = [*line, (-h.half, h.face - inset)]
    return line if h.way > 0 else [(-x, y) for x, y in line[::-1]]


def bent(m, stuff, line, z0, z1, tint=None, flip=False, cut=1.3, **look):
    """A wall that follows a line in plan, as smooth as a hull."""
    line = np.asarray(line, float)
    run, zs = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]), lines(z0, z1, cut)
    net, uv = np.array([[(x, y, z) for x, y in line] for z in zs]), np.array([[(s, z) for s in run] for z in zs])
    m.grid(stuff, net[:, ::-1] if flip else net, None, uv[:, ::-1] if flip else uv, tint=tint, **look)


def bands(m, h, r, zs, high=.1, out=.05, tint=None, lead=None, tail=None):
    """Raised lines that run round the corner."""
    for z in zs:
        moulding(m, bend(h, r, 0, lead, tail, turned=True), LINE, z, high, out, tint=tint or h.accent, joint=0, smooth=True)


def glazed(m, h, r, z0, z1, room="lobby", bars=5, frame="silver", deep=.1, sill=None):
    """A window that goes round the corner: sheets of glass between steel bars, one wide room behind all of them."""
    line, place = bend(h, r, deep, tail=0, n=bars), seen(m, room, 3.)
    for k, (a, b) in enumerate(zip(line, line[1:])):
        long = math.dist(a, b)
        with m.along(a, b):
            pane(m, slice_of(place, k / bars, (k + 1) / bars), 0, z0, long, z1, (0, z0, long, z1), 0, .95, bow=.03)
            for z in (z0 + .03, z0 + (z1 - z0) * .7, z1 - .03):
                beam(m, "steel", (0, -.02, z), (long, -.02, z), .06, .04, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=frame)
    for x, y in line:
        rod(m, "steel", (x, y, z0), (x, y, z1), .03, 6, end="none", tint=frame)
    for z, inner in ((z0, 1), (z1, 0)):          # the ledge below the glass, and the underside over it
        out, back = bend(h, r, 0, tail=0), bend(h, r, deep + .06, tail=0)
        for a, b, c, d in zip(out, out[1:], back[1:], back):
            q = [(*a, z), (*b, z), (*c, z), (*d, z)]
            m.quads("stucco", [q if inner else q[::-1]], tint=sill or h.trim)


def rounded(m, h, r=1.5, top=8.5, window=(4.75, 6.2), lines_=(6.9, 7.15, 7.4), brow=.42, ribbon=3., bars=5, room="lobby", more=()):
    """A front whose corner at the open end is round, with a window that runs round it under an eyebrow."""
    z0, z1 = window
    bent(m, "stucco", bend(h, r, lead=.012, tail=.012), h.arcadehow.get("z", 2.9), DECK, h.body)          # as far as the soft edges of the straight beams
    for a, b in ((DECK, z0), (z1, top)):
        bent(m, "stucco", bend(h, r, tail=0), a, b, h.body)
    glazed(m, h, r, z0, z1, room, bars)
    bands(m, h, r, lines_, lead=h.face - r - BACK - .02, tail=ribbon)
    moulding(m, bend(h, r, 0, 1.55, ribbon, turned=True), [(0, 0), (.9, .1), (1, .35), (1, .8), (.9, 1), (0, 1.1)], z1 + .06, .12, brow, tint=h.trim, joint=0, smooth=True)
    moulding(m, bend(h, r, 0, 1.55, ribbon, turned=True), LINE, z0 - .14, .14, .07, tint=h.trim, joint=0, smooth=True)
    whole = bend(h, r, .25)
    bent(m, "stucco", whole, h.eave - .1, top, h.body, flip=True)
    ring = [(-.18, 0), (.18, 0), (.18, .1), (-.18, .1)]
    sweep(m, "stone", ring, [(x, y, top) for x, y in bend(h, r, .12)], limit=40, smooth=True, tint=h.trim)
    e, y = h.way * np.array([h.half, h.half - .25]), h.face - r          # where the high corner stops and the side wall is lower, and the other end of the front
    for q in ([(e[1], y, h.eave), (e[0], y, h.eave), (e[0], y, top), (e[1], y, top)],
              [(-e[0], h.face, h.eave - .1), (-e[0], h.face - .25, h.eave - .1), (-e[0], h.face - .25, top), (-e[0], h.face, top)]):
        m.quads("stucco", [q if h.way > 0 else q[::-1]], tint=h.body)
    for x, y, dx, dy in ((h.half, h.face - r, -.16, 0), (h.half - r, h.face, 0, -.16)):          # the two sides of the window
        q = [(h.way * x, y, z0), (h.way * (x + dx), y + dy, z0), (h.way * (x + dx), y + dy, z1), (h.way * x, y, z1)]
        m.quads("stucco", [q if (dx < 0) == (h.way > 0) else q[::-1]], tint=h.trim)
    with street(m, h.face):
        x0, x1 = sorted((-h.way * (h.half - r), h.way * h.half))
        opened(m, h, sheet(x0, x1, DECK - .012, top), h.front, kind="stucco")          # down to where the soft edge of the beam begins
        for what in more:
            what(m, h)


def undercorner(m, h, r=1.5, shares=(1, 1), wide=.55, z=2.9, flutes=4, pillar=.3):
    """The arcade under such a front: soft piers along the street and one round pillar that carries the corner."""
    run = h.w - r
    clear, gaps, x = (run - wide * (len(shares) + 1)) / sum(shares), [], wide
    for share in shares:
        gaps.append((x, x + clear * share))
        x += clear * share + wide
    with street(m, h.face), m.at(r - h.half if h.way > 0 else -h.half):
        if h.way < 0:
            gaps = [(run - b, run - a) for a, b in gaps[::-1]]
        for a, b in between(run, gaps):
            slick(m, h, a, b, z, flutes)
        box(m, "stucco", (0, 0, z), (run, DEEP, DECK), bevel=.012, cut=1., hide="lr", tint=h.body), band(m, "streaks", 0, run, DECK, .8, h.age)
    _pillar(m, h, r, z, flutes, pillar), lintels(m, h, z + .06, tint=h.body, stop=r), _ceiling(m, h, r)


def _pillar(m, h, r, z, flutes, pillar):
    """The round end of the beam, and the pillar under it."""
    bent(m, "stucco", bend(h, r, DEEP, tail=0), z, CEILING + .05, h.body, flip=True)
    a, b = bend(h, r, 0, tail=0), bend(h, r, DEEP, tail=0)
    m.quads("stucco", [[(*p, z), (*s, z), (*t, z), (*q, z)] for p, q, s, t in zip(a, a[1:], b, b[1:])], tint=h.body)
    (x0, x1), y = sorted((h.way * h.half, h.way * (h.half - DEEP))), h.face - r          # the beam along the end lies a little higher
    m.quads("stucco", [[(x0, y, z), (x1, y, z), (x1, y, z + .08), (x0, y, z + .08)]], tint=h.body)
    c = (r - .32) * math.sqrt(.5)
    x, y = h.way * (h.half - r + c), h.face - r + c
    column(m, x, y, WALK, z + .01, "round", pillar, tint=h.body, plain=True, seg=16)
    for k in range(flutes):
        lathe(m, "stucco", [(pillar * .75, 0), (pillar + .035, .015), (pillar + .035, .065), (pillar * .75, .08)], x, y, z - .2 - .14 * k, 16, limit=50, tint=h.trim)
    lathe(m, "tiles", [(pillar + .012, 0), (pillar + .012, .6), (pillar, .605)], x, y, WALK, 16, tint=h.accent)


def _ceiling(m, h, r):
    half = h.half - CROSS
    ceiling = [(-half, WALL), (h.half - .05, WALL), *[(h.half - .05 if x > h.half - .05 else x, y) for x, y in bend_plain(h, r, .05)], (-half, h.face - .05)]
    floor(m, "smooth", ceiling if h.way > 0 else [(-x, y) for x, y in ceiling[::-1]], CEILING, cut=1.2, flip=True, tint=h.sky)
    with m.at(0, 0, 2 * CEILING), m.at(tip=180):
        for _ in range(3):
            stain(m, m.pick(("blot", "moss")), m.rnd(-2.5, 2.5), -m.rnd(WALL + .5, h.face - 1.), m.rnd(.6, 1.4), m.rnd(.5, 1.), .5 * h.age, CEILING, flat=True)


def bend_plain(h, r, inset):
    """The round corner as if it were at +x."""
    return [(h.half - r + (r - inset) * math.cos(a), h.face - r + (r - inset) * math.sin(a)) for a in np.linspace(0, math.pi / 2, 9)]


# flat fronts of the same years ----------------------------------------------------------------------------------------------------

def deco(m, h, top=8.4, pylons=(), lines_=(), brows=(), waves=(), more=()):
    """A flat front with pylons that step up out of it: (left, right, out, top, paint). lines_ are raised bands (z, high, paint), brows thin slabs over windows
    (left, right, z, out), waves bands that swell like the sea (z, height of a wave, length of a wave, paint)."""
    with street(m, h.face):
        opened(m, h, sheet(-h.half, h.half, DECK, top), h.front, kind="stucco")
        box(m, "stone", (-h.half, -.05, top), (h.half, .33, top + .1), bevel=.02, cut=1.4, hide=joined(h), tint=h.trim)
        m.quads("stucco", [[(h.half, .28, h.eave - .1), (-h.half, .28, h.eave - .1), (-h.half, .28, top), (h.half, .28, top)]], tint=h.body)
        for s, a, b in ((-1, .28, 0), (1, 0, .28)):          # its sides: a hair short of the neighbour's wall, at the very corner only over the wall of an open end
            x, z = (s * h.half, h.eave + RISE * h.parapet) if s == -h.way else (s * (h.half - .004), h.eave - .004)
            m.quads("stucco", [[(x, a, z), (x, b, z), (x, b, top), (x, a, top)]], tint=h.body)
        for z, high, paint in lines_:
            moulding(m, (-h.half, h.half), LINE, z, high, .045, tint=paint, joint=0)
        for a, b, z, out in brows:
            moulding(m, (a, b), [(0, 0), (.92, .1), (1, .35), (1, .8), (.92, 1), (0, 1.1)], z, .13, out, tint=h.trim, joint=0, steps=1), band(m, "streaks", a, b, z, .6, h.age)
        for z, high, long, paint in waves:
            xs = np.linspace(-h.half, h.half, max(12, round(h.w / long * 8)))
            sweep(m, "gloss", [(-.06, -.01), (.06, -.01), (.06, .035), (-.06, .035)], [(x, 0, z + high * math.sin(x / long * 2 * math.pi)) for x in xs], up=(0, -1, 0),
                  limit=50, smooth=True, tint=paint)
        for a, b, out, high, paint in pylons:
            soft(m, "stucco", (a, -out, DECK), (b, .4, high), .05, 2, 1.1, tint=paint)
            m.quads("stucco", [[(a, .4, DECK), (b, .4, DECK), (b, -out, DECK), (a, -out, DECK)]], tint=paint)
            band(m, "streaks", a, b, high, 1.2, h.age, -out)
            box(m, "stone", (a - .05, -out - .05, high), (b + .05, .45, high + .1), bevel=.02, cut=1.5, tint=h.trim)
        for what in more:
            what(m, h)


def slabbed(m, x0, x1, top, out=.16, tint="white", trim="white", z0=DECK):
    """A flat pylon that runs up a front and over it. 50 triangles."""
    soft(m, "stucco", (x0, -out, z0), (x1, .31, top), .04, 2, 1.2, tint=tint), band(m, "streaks", x0, x1, top, 1.3, .5, -out)
    box(m, "stone", (x0 - .05, -out - .05, top), (x1 + .05, .35, top + .1), bevel=.02, tint=trim)


def porthole(m, x, z, r=.34, tint="white", glass="#2f4650"):
    """A round window in a thick ring. 110 triangles."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "gloss", [(r + .12, 0), (r + .12, .05), (r + .08, .08), (r, .08), (r - .01, .01)], seg=16, limit=40, tint=tint)
        lathe(m, "glass", [(r, .012), (0, .012)], seg=16, tint=glass)
    beam(m, "gloss", (x - r, -.03, z), (x + r, -.03, z), .03, .03, up=(0, -1, 0), bevel=0, end="none", tint=tint)
    beam(m, "gloss", (x, -.028, z - r), (x, -.028, z + r), .03, .03, up=(0, -1, 0), bevel=0, end="none", tint=tint)


def glassblocks(m, x0, x1, z0, z1, size=.2, y=-.01, tint="#a9c6c9"):
    """A panel of glass blocks: each a shallow cushion in a white joint. 10 triangles a block."""
    nx, nz = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    a, b = (x1 - x0) / nx, (z1 - z0) / nz
    m.quads("smooth", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint="white")
    for k in range(nz):
        for i in range(nx):
            box(m, "gloss", (x0 + a * i + .012, y - .02, z0 + b * k + .012), (x0 + a * (i + 1) - .012, y, z0 + b * (k + 1) - .012), bevel=0, hide="f", tint=tint, vary=.12)


# neon and paper ------------------------------------------------------------------------------------------------------------------------

def blade(m, x, z0, z1, text="CINE", out=.82, thick=.24, tint="oxblood", glow="#ffdf9e", ring="yellow", font="heavy", high=.44, crown=None):
    """A sign that stands out from a front like the fin of a fish, its letters one above the other on both sides. 120 triangles and 200 a letter."""
    y0, y1, mid = -out, -.06, -(out + .06) / 2
    box(m, "steel", (x - thick / 2, y0, z0), (x + thick / 2, y1, z1), bevel=.05, tint=tint)
    for z in (z0 + .35, z1 - .5):
        beam(m, "steel", (x, .0, z), (x, y1, z), .1, .14, bevel=0, end="none", tint="charcoal")
    step = (z1 - z0 - .3) / len(text)
    for way in (1, -1):
        with m.at(x + way * thick / 2, mid, 0, turn=90 * way):
            for k, c in enumerate(text):
                if c != " ":
                    tubes(m, c, high, 0, z1 - .15 - step * (k + .5), glow, font, y=-.045, r=.014, paint="#fff1cf")
            w = (out - .06) / 2 - .06
            line = [(-w, z0 + .07), (w, z0 + .07), (w, z1 - .07), (-w, z1 - .07), (-w, z0 + .07)]
            for a, b in zip(line, line[1:]):
                rod(m, "neon", (a[0], -.02, a[1]), (b[0], -.02, b[1]), .01, 4, end="none", tint=ring)
            stain(m, "rustrun", 0, z1 - .05, .3, 1.4, .6)
    if crown:
        crown(m, x, mid, z1)


def moon(m, x, y, z, r=.74, tint="#f0d062"):
    """A crescent of sheet iron edged with light, on top of a blade. 130 triangles."""
    outer = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(.75, 2 * math.pi - .75, 16)]
    inner = [(r * .42 + r * .72 * math.cos(a), r * .72 * math.sin(a)) for a in np.linspace(2 * math.pi - 1.25, 1.25, 12)]
    with m.at(x, y, z + r * .96, turn=90, lean=-18):
        plate(m, "gloss", np.array([*outer, *inner]), .1, y=-.05, tint=tint)
        for d in (-.065, .065):
            for a, b in zip(outer[1:-1], outer[2:-1]):
                rod(m, "neon", (a[0] * .9, d, a[1] * .9), (b[0] * .9, d, b[1] * .9), .012, 4, end="none", tint="yellow")
        star = [(r * .52 + r * (.26 if k % 2 == 0 else .1) * math.sin(k * math.pi / 5), r * (.26 if k % 2 == 0 else .1) * math.cos(k * math.pi / 5)) for k in range(10)][::-1]
        plate(m, "gloss", np.array(star), .06, y=-.03, tint=tint), rod(m, "iron", (0, 0, -r * .3), (r * .5, 0, 0), .015, 5, end="none", tint="black")
    rod(m, "steel", (x, y, z - .05), (x, y, z + .2), .05, 6, tint="charcoal")


def marquee(m, x0, x1, z0, z1, rows, out=.55, face="#f4efe0", trim="oxblood", ink="black", side=("HOY",), lamps=7):
    """The box over a cinema's door that says what is on, lit from inside, with bulbs under it. 150 triangles and 15 a letter."""
    box(m, "lamp", (x0, -out, z0 + .07), (x1, .02, z1 - .07), bevel=0, hide="tb", tint=face)
    for a, b, more in ((z0, z0 + .08, .03), (z1 - .08, z1, .03)):
        box(m, "gloss", (x0 - more, -out - more, a), (x1 + more, .02, b), bevel=.012, hide="f", tint=trim)
    n, step = len(rows), (z1 - z0 - .22) / len(rows)
    layers = [(ink, fitted(text, "block", (x1 - x0) * .9, step * .68, (x0 + x1) / 2, z1 - .11 - step * (k + .5), .04)) for k, text in enumerate(rows)]
    writing.flat(m, "gloss", layers, -out - .006)
    for z in [z1 - .11 - step * k for k in range(1, n)]:
        box(m, "steel", (x0, -out - .012, z - .008), (x1, -out, z + .008), bevel=0, hide="f", tint="silver")
    for x, way in ((x1, 1), (x0, -1)):
        with m.at(x, -out / 2, 0, turn=90 * way):
            writing.flat(m, "gloss", [(ink, fitted(side[0], "block", out * .8, .2, 0, (z0 + z1) / 2, .04))], -.006)
    for k in range(lamps):
        x = x0 + (x1 - x0) * (k + .5) / lamps
        lathe(m, "lamp", [(0, -.07), (.05, -.04), (.04, 0)], x, -out * .6, z0, 7, limit=60, tint="#ffe2a8")


# under the marquee ----------------------------------------------------------------------------------------------------------------------

def booth(m, x, r=.72, tint="cream", trim="oxblood", text="BOLETOS"):
    """A ticket booth that swells out of a wall: tiles as high as a counter, glass round it, a lid with a line of light. In the frame of the shop's wall. 420 triangles."""
    look = dict(seg=12, first=180, sweep=180)
    for stuff, line, paint in (("tiles", [(r, WALK), (r, 1.06)], trim), ("marble", [(r, 1.06), (r + .1, 1.07), (r + .1, 1.13), (r - .12, 1.14)], None),
                               ("gloss", [(0, 2.235), (r - .05, 2.24), (r + .12, 2.25), (r + .12, 2.5), (r * .6, 2.62), (0, 2.66)], tint)):
        lathe(m, stuff, line, x, 0, 0, **look, tint=paint)
    for first in (182, 295):          # a line of light on both sides of the name
        lathe(m, "neon", [(r + .135, 2.33), (r + .145, 2.345), (r + .135, 2.36), (r + .135, 2.33)], x, 0, 0, seg=5, first=first, sweep=63, tint="#ff5148")
    place, spots = part(("counter", .2), 1.6, 1.12), [(x + (r - .05) * math.cos(a), (r - .05) * math.sin(a)) for a in np.linspace(math.pi, 2 * math.pi, 7)]
    for k, (a, b) in enumerate(zip(spots, spots[1:])):
        long = math.dist(a, b)
        with m.along(a, b):
            pane(m, slice_of(place, k / 6, (k + 1) / 6), 0, 1.13, long, 2.25, (0, 1.13, long, 2.25), 0, 1.)
    for a in spots:
        beam(m, "chrome", (*a, 1.13), (*a, 2.25), .035, .035, bevel=0, end="none")
    box(m, "gloss", (x - .34, -r - .13, 2.3), (x + .34, -r - .1, 2.46), bevel=0, hide="f", tint=trim)
    writing.flat(m, "gloss", [("white", fitted(text, "block", .58, .1, x, 2.38, .04))], -r - .134)
    box(m, "brass", (x - .16, -r - .04, 1.14), (x + .16, -r + .05, 1.17), bevel=0, tint="gold")


def swingdoors(w=1.6, h=2.4, tint="oxblood", trim="white", metal="gold"):
    """A pair of doors with a porthole in each and a plate of brass to push them by. 330 triangles."""
    from parts import walls
    from parts.shopfront import Opening
    from parts.windows import Window

    from .rows_fronts import framing

    def draw(m, w, h):
        framing(trim, .1, .045)(m, Window(w, h)), walls.reveals(m, [(-w / 2, 0, w / 2, h)], .1, "gloss", trim)
        for s in (-1, 1):
            a, b = sorted((s * .008, s * w / 2))
            box(m, "gloss", (a, .06, .01), (b, .1, h), bevel=0, hide="f", tint=tint), m.quads("dark", [[(a - .02, .1, 0), (b + .02, .1, 0), (b + .02, .1, h), (a - .02, .1, h)]])
            with m.at(0, .06):
                porthole(m, s * w / 4, h * .68, w * .11, metal, "#3a4c50")
            box(m, "brass", (a + .03, .05, .02), (b - .03, .06, .28), bevel=0, hide="f", tint=metal)
            box(m, "brass", (*sorted((s * .05, s * .17))[:1], .045, h * .36), (sorted((s * .05, s * .17))[1], .06, h * .5), bevel=.004, hide="f", tint=metal)
    return Opening(w, h, draw)


def bill(m, x, z, w, h, ground, picture, title, second="", ink="white", strip="oxblood", y=-.03, size=.62, swap=None, stuff="smooth"):
    """A film's bill: a picture on a coloured ground, its title on a strip below. 250 to 500 triangles."""
    foot = z - h / 2
    m.quads(stuff, [[(x - w / 2, y, foot), (x + w / 2, y, foot), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]], tint=ground)
    layers = [(strip, [[oblong(w, h * .25, x, foot + h * .17)]]), *art(picture, x, z + h * .14, min(w * .9, h * size), swap),
              (ink, fitted(title, "heavy", w * .88, h * .14, x, foot + h * .19, .04))]
    if second:
        layers.append(("yellow", fitted(second, "block", w * .7, h * .05, x, foot + h * .08, .05)))
    writing.flat(m, stuff, layers, y - .003)


def case(m, x, z, w=1., h=1.45, tint="chrome", y=0., **what):
    """A lit case on a wall with a bill in it."""
    for a, b, c, d in ((-w / 2, w / 2, h / 2 - .07, h / 2), (-w / 2, w / 2, -h / 2, -h / 2 + .07), (-w / 2, -w / 2 + .07, -h / 2 + .07, h / 2 - .07),
                       (w / 2 - .07, w / 2, -h / 2 + .07, h / 2 - .07)):
        box(m, tint, (x + a, y - .1, z + c), (x + b, y, z + d), bevel=.01, hide="f")
    box(m, "lamp", (x - w / 2 + .07, y - .09, z + h / 2 - .12), (x + w / 2 - .07, y - .04, z + h / 2 - .07), bevel=0, hide="f", tint="#ffe9bd")
    bill(m, x, z - .02, w - .14, h - .16, y=y - .03, **what)


def hoarding(y, z, w=4.4, h=2.6, **what):
    """A bill as large as a truck, painted by hand on boards, on the end of a row under three lamps."""
    from .rows_ends import at

    def draw(m):
        for k in range(4):
            x = -w / 2 + .3 + (w - .6) * k / 3
            beam(m, "bare", (x, -.05, z - h / 2 - .25), (x, -.05, z + h / 2 + .1), .1, .08, up=(0, -1, 0), bevel=0)
        box(m, "ply", (-w / 2, -.13, z - h / 2), (w / 2, -.09, z + h / 2), bevel=0, cut=1.3, hide="", tint="white")
        bill(m, 0, z, w - .14, h - .14, y=-.134, stuff="wallpaint", **what)
        band(m, "streaks", -w / 2, w / 2, z + h / 2, 1.1, .7, -.15)
        for k in range(3):
            x = w * (k - 1) / 3.2
            tubing = [(x, -.05, z + h / 2 + .02), (x, -.3, z + h / 2 + .32), (x, -.72, z + h / 2 + .3)]
            for a, b in zip(tubing, tubing[1:]):
                rod(m, "steel", a, b, .018, 5, end="none", tint="charcoal")
            with m.at(x, -.76, z + h / 2 + .3, tip=-35):
                lathe(m, "steel", [(.15, -.14), (.05, 0), (.05, .05), (0, .06)], seg=9, limit=50, tint="charcoal")
                lathe(m, "lamp", [(0, -.115), (.15, -.135)], seg=9, tint="#ffe2a8")
    return at(y, draw)
