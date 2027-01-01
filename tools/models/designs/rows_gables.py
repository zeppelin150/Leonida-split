"""More of what the houses of the rows wear on their heads: gables of every curve that the islands' masons knew, a belfry, a false front of boards, a mansard.

Each is drawn in the frame of rows_house.street and takes the model and the house first, as the crowns in rows_tops do.
"""
import math

import numpy as np

from parts import tops
from parts.arcades import arches
from parts.mouldings import cornice, moulding
from shop import letters as writing
from shop.outline import circle
from shop.solids import beam, box, lathe, panel, plate, rod

from .rows_house import rounding, street
from .rows_wear import band, washed
from .rows_signs import onwall, ray, words

THICK = .28


# curves ------------------------------------------------------------------------------------------------------------------

def outline(half, z, top, moves, n=6):
    """A gable's edge from its moves, each in shares of half its width and of its height: a line, a hollow that climbs ever steeper, or a swell that climbs
    ever less. They go from the left shoulder to the middle; the right side is the same again."""
    x, v, line = -half, z, [(-half, z)]
    for kind, a, b in moves:
        a, b = a * half, b * (top - z)
        t = np.linspace(0, math.pi / 2, n + 1)[1:]
        line += {"line": lambda: [(x + a, v + b)], "hollow": lambda: [(x + a * math.sin(k), v + b * (1 - math.cos(k))) for k in t],
                 "swell": lambda: [(x + a * (1 - math.cos(k)), v + b * math.sin(k)) for k in t]}[kind]()
        x, v = x + a, v + b
    return np.array(line + [(-p, q) for p, q in (line[-2::-1] if abs(x) < 1e-6 else line[::-1])])


SHAPES = dict(
    clock=(("line", 0, .13), ("line", .07, 0), ("hollow", .35, .34), ("line", 0, .05), ("swell", .58, .48)),
    neck=(("line", 0, .13), ("line", .05, 0), ("hollow", .5, .42), ("line", 0, .28), ("line", .45, .17)),
    shell=(("line", 0, .12), ("line", .04, 0), ("swell", .2, .22), ("line", 0, .05), ("line", .08, 0), ("swell", .68, .61)),
    spout=(("line", 0, .1), ("line", .05, 0), ("line", .75, .72), ("line", 0, .18)),
    temple=(("line", 0, .12), ("line", 1., .88)),
)


def gable(m, h, shape="clock", top=10.2, year=None, things=(), more=(), wide=.16, urns=0., font="roman", drop=.5):
    """A gable in one of the SHAPES, with what it has for windows, its year, and whatever else belongs on it."""
    edge = outline(h.half, h.eave, top, SHAPES[shape])
    with street(m, h.face):
        tops.gablewall(m, edge, h.eave, h.body, h.trim, age=0, wide=wide, things=things), washed(m, edge, h.age, [u.hole(x, z) for x, z, u in things])
        if year:
            onwall(m, [(h.ink, words(year, font, .36, 0, top - drop))], 1.13)
        for s in (-1, 1) if urns else ():
            x, z, w = s * (h.half - .22), edge[1][1] + .05, urns * .34          # its block stands on a foot, for the coping falls away under it
            box(m, "stone", (x - w, -.03, z - .3), (x + w, THICK + .03, z), bevel=0, hide="t", tint=h.trim)
            box(m, "stone", (x - w - .02, THICK / 2 - w - .02, z - .05), (x + w + .02, THICK / 2 + w + .02, z + .01), bevel=0, tint=h.trim)
            tops.vase(m, x, THICK / 2, z, urns, h.trim)
        for what in more:
            what(m, h)


def pediment(m, x, z, w=2., high=.5, tint="white", y=0., out=.12):
    """A small gable of stone on a moulded foot, over a neck or a niche. 80 triangles."""
    for a, b, more in ((0, .09, 0), (.09, .15, .05)):
        box(m, "stone", (x - w / 2 - more, y - out * .7 - more * .6, z + a), (x + w / 2 + more, y, z + b), bevel=.008, hide="f", tint=tint)
    plate(m, "stone", [(x - w / 2, z + .15), (x + w / 2, z + .15), (x, z + .15 + high)], .06, y=y - .06, back=False, tint=tint)
    for s in (-1, 1):
        beam(m, "stone", (x + s * (w / 2 + .06), y - out * .5, z + .17), (x, y - out * .5, z + .19 + high), .07, out + .04, up=(0, -1, 0), bevel=.008, tint=tint)


def clock(m, x, z, r=.55, paint="white", ink="black", trim="white", at=(10, 9), y=0., dead=False):
    """A clock face with a moulded ring round it. Each tells its own time. 260 triangles."""
    plate(m, "gloss", circle(r, 24, x, z), .03, y=y - .035, back=False, tint=paint)
    for a, b in zip(ring := circle(r + .03, 20, x, z), np.roll(ring, -1, 0)):
        beam(m, "stone", (a[0], y - .03, a[1]), (b[0], y - .03, b[1]), .1, .07, up=(0, -1, 0), bevel=0, end="none", tint=trim)
    marks = [ray(x, z, r * (.72 if k % 3 else .62), r * .86, k * 30, r * (.05 if k % 3 else .09)) for k in range(12)]
    minute, hour = at[1] * 6, (at[0] + at[1] / 60) * 30
    hands = [ray(x, z, -r * .16, r * .78, minute, r * .08), ray(x, z, -r * .12, r * .5, hour, r * .12)][dead:]
    writing.flat(m, "gloss", [(ink, [[q] for q in marks])], y - .039), writing.flat(m, "gloss", [(ink, [[q] for q in hands])], y - .045)


# a belfry -------------------------------------------------------------------------------------------------------------------------------

def belfry(m, h, high=.62, top=10.4, wide=1.9, hole=.95, year=None, bell=True, balls=True):
    """A parapet with a wall standing in its middle that is open in an arch, and in the arch the bell that rang when a ship came in."""
    z, deep = h.eave + high, .5
    with street(m, h.face):
        box(m, "stucco", (-h.half, -.004, h.eave), (h.half, THICK, z), bevel=0, cut=1., hide="b", tint=h.body)
        band(m, "streaks", -h.half, h.half, z - .03, 1.3, .25 + .5 * h.age, y=-.004)
        moulding(m, (-h.half, h.half), "cornice", z - .03, .17, .12, tint=h.trim, joint=0, steps=1)
        m.quads("stone", [[(-h.half, -.1, z + .134), (h.half, -.1, z + .134), (h.half, THICK + .03, z + .134), (-h.half, THICK + .03, z + .134)],
                          [(h.half, THICK + .03, z), (-h.half, THICK + .03, z), (-h.half, THICK + .03, z + .134), (h.half, THICK + .03, z + .134)],
                          *[[(s * h.half, -.1, z), (s * h.half, THICK + .03, z), (s * h.half, THICK + .03, z + .134), (s * h.half, -.1, z + .134)][::s] for s in (-1, 1)]],
                          tint=h.trim)
        foot, spring = z + .14, z + 1.0
        for s in (-1, 1):
            x0, x1 = sorted((s * wide / 2, s * hole / 2))
            box(m, "stucco", (x0, -.02, z), (x1, deep, spring), bevel=.01, cut=.9, hide="tb", tint=h.body)
            box(m, "stone", (x0 - .04, -.06, spring - .1), (x1 + .04, deep + .04, spring), bevel=.008, tint=h.trim)
            plate(m, "stucco", [(s * (wide / 2 + .9), foot), (s * wide / 2, foot), (s * wide / 2, foot + .8), (s * (wide / 2 + .12), foot + .34),
                                (s * (wide / 2 + .42), foot + .1)][::-s], .26, y=.06, tint=h.body)          # its scrolled shoulders
        with m.at(-wide / 2):
            arches(m, wide, top - .55, [((wide - hole) / 2, (wide + hole) / 2)], spring, hole / 2, deep, tint=h.body, band_=(.12, .03, "stone", h.trim), steps=12)
        pediment(m, 0, top - .57, wide + .12, .42, h.trim, .0, .14), pediment_back(m, top - .57, wide + .12, .42, deep, h)
        if bell:
            _bell(m, 0, deep / 2, spring + hole / 2 - .1, hole * .36)
        if year:
            onwall(m, [(h.ink, words(year, "roman", .24, 0, h.eave + high * .62))], 1.13)
        for s in (-1, 1) if balls else ():
            tops.ball(m, s * (h.half - .25), THICK / 2, z + .14, .17, h.trim), tops.ball(m, s * h.half * .52, THICK / 2, z + .14, .17, h.trim)


def pediment_back(m, z, w, high, deep, h):
    """The side of a belfry's gable that looks over the roofs."""
    m.quads("stucco", [[(w / 2, deep, z), (-w / 2, deep, z), (-w / 2, deep, z + .15), (w / 2, deep, z + .15)]], tint=h.body)
    m.put("stucco", [(w / 2, deep, z + .15), (-w / 2, deep, z + .15), (0, deep, z + .17 + high)], [(0, 1, 2)], tint=h.body)
    for s in (-1, 1):
        a, b, e = (s * w / 2, z + .15), (0, z + .17 + high), s * w / 2
        q, side = [(a[0], -.02, a[1]), (a[0], deep, a[1]), (b[0], deep, b[1]), (b[0], -.02, b[1])], [(e, -.02, z), (e, deep, z), (e, deep, z + .15), (e, -.02, z + .15)]
        m.quads("stone", [q if s > 0 else q[::-1], side if s > 0 else side[::-1]], tint=h.trim)
    m.quads("stone", [[(-w / 2, 0, z), (-w / 2, deep, z), (w / 2, deep, z), (w / 2, 0, z)]], tint=h.trim)


def _bell(m, x, y, z, r, tint="#8a7a4a"):
    """A bell under its yoke, and the rope that goes down inside. 220 triangles."""
    beam(m, "varnish", (x - r * 1.5, y, z), (x + r * 1.5, y, z), .1, .12, bevel=.012)
    lathe(m, "brass", [(r * .9, -r * 1.95), (r, -r * 1.9), (r * .84, -r * 1.6), (r * .62, -r * .9), (r * .5, -r * .45), (r * .2, -r * .25), (0, -r * .2)], x, y, z, 14,
          limit=50, tint=tint)
    lathe(m, "dark", [(0, -r * .5), (r * .5, -r * .5), (r * .9, -r * 1.95)], x, y, z, 14, limit=60), rod(m, "iron", (x, y, z - r * .5), (x, y, z - r * 2.05), .02, 5, tint="black")
    lathe(m, "iron", [(0, -r * 2.2), (r * .16, -r * 2.05), (0, -r * 1.9)], x, y, z, 7, limit=60, tint="black")
    rod(m, "iron", (x, y, z - .02), (x, y, z - r * .25), .03, 6, tint="black")


# boards and slates ------------------------------------------------------------------------------------------------------------------------

def falsefront(m, h, top=9.6, shoulder=.55, middle=.56, step=.9, tint=None, more=()):
    """A front of boards that is a good deal taller than the house behind it, as anybody can see from the side: struts hold it up."""
    from parts import walls
    half, z = h.half, h.eave
    zs, k = (z + shoulder, top), middle * half
    edge = [(-half, zs[0]), (-k, zs[0]), (-k, zs[0] + step * .5), (-k + .35, zs[1]), (k - .35, zs[1]), (k, zs[0] + step * .5), (k, zs[0]), (half, zs[0])]
    with street(m, h.back):
        for shape in ([(-half, z), (-k, z), (-k, zs[0]), (-half, zs[0])], [(-k, z), (k, z), (k, edge[2][1]), (k - .35, top), (.35 - k, top), (-k, edge[2][1])],
                      [(k, z), (half, z), (half, zs[0]), (k, zs[0])]):
            walls.siding(m, shape, (), tint or h.body, .17, age=h.age, cut=2.4)
            panel(m, "bare", shape, y=.02, flip=True, cut=2.5, upright=True, tint="grey")
        for p, q in zip(edge, edge[1:]):
            flat_ = abs(p[1] - q[1]) < .01
            beam(m, "gloss", (p[0], -.02, p[1]), (q[0], -.02, q[1]), .2 if flat_ else .14, .09 if flat_ else .07, up=(0, 0, 1) if flat_ else (0, -1, 0), bevel=.008, cut=2.5,
                 tint=h.trim)
        for x in (-k * .8, 0, k * .8):
            beam(m, "bare", (x, .1, top - .4), (x, 1.9, z + .25), .09, .09, bevel=0), beam(m, "bare", (x, .1, z), (x, .1, top - .1), .09, .09, bevel=0)
        for what in more:
            what(m, h)


def dormer(m, x, y, z, r=.42, tint="white", roof="seam", back=1.1):
    """A round window in a mansard, under its own hood of zinc. 170 triangles. y and z are its middle on the slope."""
    ring = circle(r, 16, x, z)
    plate(m, "gloss", circle(r + .16, 16, x, z), .1, [ring], y=y - .12, back=False, tint=tint)
    plate(m, "gloss", ring, .01, y=y - .05, back=False, tint="#33424c")          # blind: nobody looks into it from below
    for a in (0, 90):
        c, s = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        beam(m, "gloss", (x - c, y - .07, z - s), (x + c, y - .07, z + s), .035, .03, up=(0, -1, 0), bevel=0, tint=tint)
    _hood(m, x, y, z, r, back, roof, tint)


def _hood(m, x, y, z, r, back, roof, tint):
    """The bent sheet over a round dormer, and the rim of it that one sees from before."""
    bow = [(x + (r + .2) * math.cos(t), z + (r + .2) * math.sin(t)) for t in np.linspace(-.35, math.pi + .35, 13)]
    less, at = [(x + (p - x) * .84, z + (q - z) * .84) for p, q in bow], lambda line, e: [(p, e, q) for p, q in line]
    m.grid(roof, np.array([at(bow, y + back), at(bow, y - .2)]), None, [[(k * .1, e) for k in range(len(bow))] for e in (0, 1.2)], tint=tint)
    m.grid(roof, np.array([at(bow, y - .2), at(less, y - .2), at(less, y - .11)]), None, None, tint=tint)
    _hem(m, [(*bow[k], *less[k]) for k in (0, -1)], y - .2, y + back, roof, tint)


def _hem(m, ends, y0, y1, roof, tint):
    """What closes the two lower ends of such a hood, which one sees from the street."""
    for (p, q, a, b), way in zip(ends, (-1, 1)):
        m.quads(roof, [[(p, y0, q), (p, y1, q), (a, y1, b), (a, y0, b)][::way]], tint=tint)


def iron_crest(m, h, z, y=.9, high=.34, gap=.3, tint="black"):
    """A row of iron points along the top of a roof. 20 triangles each."""
    half = h.half - .2
    for lift in (.05, high * .6):
        beam(m, "iron", (-half, y, z + lift), (half, y, z + lift), .02, .03, bevel=0, cut=9., tint=tint)
    for x in np.arange(-half, half + .01, gap):
        beam(m, "iron", (x, y, z), (x, y, z + high), .02, .02, bevel=0, end="none", taper=.3, tint=tint)


def heavy(m, h, high=.55, out=.42, blocks_=True, more=()):
    """A cornice on blocks that throws a shadow over half the front."""
    from parts.mouldings import blocks
    with street(m, h.face):
        cornice(m, rounding(h), h.eave - .1, high, out, None, tint=h.trim, age=h.age, steps=1)
        xs = np.arange(-h.half + .2, h.half - .15, .42) if blocks_ else ()
        if len(xs):
            blocks(m, "stone", [(x, -out * .62, h.eave - .26) for x in xs], [(x + .17, .01, h.eave - .08) for x in xs], "lrkbt", h.trim)
        z = h.eave + high - .1
        m.quads("stone", [[(-h.half, 0, z), (h.half, 0, z), (h.half, THICK, z), (-h.half, THICK, z)]], tint=h.trim)
        for what in more:
            what(m, h)


# on the roof -----------------------------------------------------------------------------------------------------------------------------------

def lookout(m, x, y, z, w=2.5, high=2.2, tint="white", roof="crimp", tin="#9a4a3c", sash="bottle", age=.5):
    """A little room of glass on the ridge, from which a merchant saw his ships come in. 900 triangles."""
    from parts import roofs, walls
    from parts.windows import Window
    half = w / 2
    with m.at(x, y, 0):
        for a, b in (((half, half), (-half, half)), ((-half, half), (-half, -half)), ((-half, -half), (half, -half)), ((half, -half), (half, half))):
            with m.along(a, b):
                things = [(w * s, z + .95, Window(.72, high - 1.25, "casement", panes=(1, 2), case="none", trim=tint, sash=sash, room="dark")) for s in (.28, .72)]
                walls.siding(m, [(0, z - .6), (w, z - .6), (w, z + high), (0, z + high)], [u.hole(p, q) for p, q, u in things], tint, .16, age=age, cut=2.4)
                for p, q, u in things:
                    with m.at(p, -.02, q):          # out to the face of the boards: nothing covers the crack beside them
                        u.draw(m)
                for p in (0, w):
                    box(m, "gloss", (p - .06, -.05, z - .5), (p + .06, .02, z + high), bevel=.008, hide="ftb", tint=tint)
                box(m, "gloss", (-.1, -.1, z + .825), (w + .1, .0, z + .925), bevel=.01, hide="f", tint=tint)
        tops.hip(m, w, -half, half, z + high, .95, roofs.Style(roof, tin, tint, "white", open_=False, age=age, how={}), .38)
        lathe(m, "gloss", [(.1, .9), (.07, 1.0), (.12, 1.1), (.05, 1.25), (.0, 1.6)], 0, 0, z + high, 8, limit=60, tint=tint)


# sawn and turned ---------------------------------------------------------------------------------------------------------------------------------

def gingerbread(m, h, rise=3., y=-.42, wide=.34, tint="white", bites=11, fan=7, ball=.1):
    """Sawn boards under both rakes of a gable, a fan of spokes in its point, a turned spike on top, as the ferry's carpenters made them. Its foot is at the eave.
    In the frame of the front. 700 triangles."""
    z, half, long = h.eave + .12, h.half + .05, math.hypot(h.half, rise)
    c, s = h.half / long, rise / long
    for way in (-1, 1):          # u runs down the rake from the top, v away from it
        spot = lambda u, v: (way * (u * c - v * s), z + rise - u * s - v * c)
        edge = [spot(0, .0), spot(0, wide)]
        step = (long - .1) / bites
        for k in range(bites):
            edge += [spot(.05 + step * (k + t), wide - .16 * math.sin(math.pi * t) ** .7) for t in (.0, .18, .5, .82)]
        edge += [spot(long, wide), spot(long, 0)]
        plate(m, "gloss", np.array(edge[::-1] if way < 0 else edge), .045, y=y - .002 * way, tint=tint)
    low = z + rise * .6
    w = h.half * (1 - .6) + .1
    beam(m, "gloss", (-w, y + .03, low), (w, y + .03, low), .07, .13, bevel=.008, tint=tint)
    for k in range(fan):
        a = math.pi * (k + .5) / fan
        r = min(rise * .4 - .1, w * .8 / max(abs(math.cos(a)), .3) * .62)
        beam(m, "gloss", (.16 * math.cos(a), y + .03, low + .16 * math.sin(a)), (r * math.cos(a), y + .03, low + r * math.sin(a)), .05, .04, up=(0, -1, 0), bevel=0, end="none",
             tint=tint)
    bow = [(.2 * math.cos(a), low + .2 * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    plate(m, "gloss", bow, .05, y=y + .005, tint=tint)
    lathe(m, "gloss", [(.05, -.75), (.05, .25), (ball, .3), (ball, .42), (.045, .5), (ball * .8, .62), (.03, .74), (0, 1.15)], 0, y + .05, z + rise, 9, limit=60, tint=tint)
