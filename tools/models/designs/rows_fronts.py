"""The rooms over the walk: the faces that the houses of a row turn to the street, and the galleries that some of them look out from.

Everything is drawn in the frame of rows_house.street: x = 0 in the middle of the house, left as one stands before it, z up from the ground.
"""
import math

import numpy as np

from parts import porch, roofs, windows
from parts.arcades import balusters, boarded, ironrail, turned
from parts.mouldings import consoles
from shop.colour import tint as light
from shop.solids import beam, box, plate

from .rows_arcades import framed, laced, rafters
from .rows_house import DECK, JOINT, WALL, corners, cornerstones, flank, opened, sheet, skin, street, string
from .rows_wear import band


# openings -------------------------------------------------------------------------------------------------------------

def head(kind="shelf", tint="white", wide=.0):
    """A shelf of stone over an opening, or a pointed or a round gable on it, as its extra. 60 to 130 triangles."""
    def draw(m, u):
        half, z = u.w / 2 + u.wide + .05 + wide, u.h + u.wide
        for z0, z1, out, more in ((0, .06, .07, -.03), (.06, .1, .13, .02)):
            box(m, "stone", (-half - more, -out, z + z0), (half + more, 0, z + z1), bevel=.008, hide="f", tint=tint)
        foot, rise = z + .1, .19 * u.w + .07
        if kind == "point":
            plate(m, "stone", [(-half, foot), (half, foot), (0, foot + rise)], .05, y=-.05, back=False, tint=tint)
            for s in (-1, 1):
                beam(m, "stone", (s * (half + .03), -.06 - .004 * s, foot + .02), (0, -.06 - .004 * s, foot + .02 + rise), .05, .13, up=(0, 0, 1), bevel=.006, tint=tint)
        elif kind == "round":
            bow = [(half * math.cos(a), foot + rise * math.sin(a)) for a in np.linspace(0, math.pi, 11)]
            plate(m, "stone", bow, .05, y=-.05, back=False, tint=tint)
            hood(m, half, rise, foot, tint)
    return draw


def hood(m, half, rise, foot, tint, out=.125, thick=.05, n=12):
    """The bent band of stone over a round gable, in one piece from foot to foot."""
    a = np.linspace(0, math.pi, n)
    inner, outer = (np.stack([(half + t) * np.cos(a), foot + (rise + t) * np.sin(a)], 1) for t in (0., thick))
    at = lambda p, y: (p[0], y, p[1])
    for p, q, r, s in zip(inner, inner[1:], outer, outer[1:]):
        m.quads("stone", [[at(p, -out), at(r, -out), at(s, -out), at(q, -out)], [at(r, -out), at(r, 0), at(s, 0), at(s, -out)], [at(p, 0), at(p, -out), at(q, -out), at(q, 0)]], tint=tint)
    m.quads("stone", [[at(p, -out), at(r, -out), at(r, 0), at(p, 0)][::way] for p, r, way in ((inner[0], outer[0], -1), (inner[-1], outer[-1], 1))], tint=tint)          # its feet


def framing(tint, wide=.1, out=.043):
    """Boards round an opening, as its extra: sides, a head with its drip cap, a sill. 60 triangles, windows.casing has 240."""
    def draw(m, u):
        half = u.w / 2
        for x0, x1, z0, z1, y in ((-half - wide, -half, 0, u.h, out), (half, half + wide, 0, u.h, out),
                                  (-half - wide - .01, half + wide + .01, u.h - .004, u.h + wide * 1.1, out + .006),
                                  (-half - wide - .03, half + wide + .03, u.h + wide * 1.1, u.h + wide * 1.1 + .022, .07), (-half - wide - .03, half + wide + .03, -.05, 0, .09),
                                  (-half - wide, half + wide, -.13, -.053, .024)):
            box(m, "gloss", (x0, -y, z0), (x1, 0, z1), bevel=0, hide="" if z0 == u.h - .004 else "f", tint=tint, vary=.03)          # the head hangs into the opening a little
    return draw


def flaps(tint, wide=None, boards=3, skew=0.):
    """A pair of board shutters folded back against the wall, as an opening's extra. 190 triangles, side_shutters has 560."""
    def draw(m, u):
        w, h = wide or u.w / 2 + .03, u.h + .04
        for s in (-1, 1):
            with m.at(s * (u.w / 2 + .05), -.05, -.02, turn=-s * 2.5, lean=s * skew * m.rnd(.5, 1)):
                for k in range(boards):
                    a, b = sorted((s * w * k / boards, s * (w * (k + 1) / boards - .008)))
                    box(m, "paint", (a, -.028, m.rnd(-.008, .0)), (b, 0, h), bevel=0, tint=tint, vary=.06)
                for z in (h * .14, h * .84):
                    box(m, "paint", (*sorted((s * .03, s * (w - .03)))[:1], -.05, z - .055), (sorted((s * .03, s * (w - .03)))[1], -.028, z + .055), bevel=.004, hide="f",
                        tint=tint)
                    box(m, "iron", (min(0, s * w * .6), -.056, z - .018), (max(0, s * w * .6), -.05, z + .018), bevel=0, hide="f", tint="black")
                beam(m, "paint", (s * .06, -.039, h * .18), (s * (w - .08), -.039, h * .8), .09, .02, up=(0, -1, 0), bevel=0, hide="b", tint=tint)
    return draw


def jalousies(tint, wide=None, pitch=.1, skew=0.):
    """A pair of louvred shutters folded back, as an opening's extra. 280 triangles for a tall window."""
    def draw(m, u):
        w, h = wide or u.w / 2 + .02, u.h + .04
        for s in (-1, 1):
            a, b = sorted((s * .005, s * w))
            with m.at(s * (u.w / 2 + .05), -.05, -.02, turn=-s * 2.5, lean=s * skew * m.rnd(.5, 1)):
                for p, q, r, t in ((a, a + .06, 0, h), (b - .06, b, 0, h), (a + .06, b - .06, 0, .1), (a + .06, b - .06, h - .08, h),
                                   (a + .06, b - .06, h * .5 - .04, h * .5 + .04)):
                    box(m, "gloss", (p, -.036, r), (q, 0, t), bevel=0, hide="f", tint=tint)
                windows.slats(m, a + .06, b - .06, .1, h * .5 - .04, tint, pitch, -.021, .022), windows.slats(m, a + .06, b - .06, h * .5 + .04, h - .08, tint, pitch, -.021, .022)
                m.quads("dark", [[(a + .05, -.003, .05), (b - .05, -.003, .05), (b - .05, -.003, h - .05), (a + .05, -.003, h - .05)]])
    return draw


def both(*extras):
    """Several extras for one opening."""
    def draw(m, u):
        for e in extras:
            e(m, u)
    return draw


def balconet(tint="bottle", stone="white", out=.42, more=.28, high=.9, feet=True):
    """A shallow iron balcony before a tall window, on a slab and two consoles, as its extra. 260 triangles."""
    def draw(m, u):
        half = u.w / 2 + more
        box(m, "stone", (-half, -out, -.14), (half, .02, 0), bevel=.018, hide="f", tint=stone)
        if feet:
            with m.at(-half):
                consoles(m, 2 * half, -.14, half * 1.5, w=.13, h=.3, out=out * .75, plain=True, tint=stone)
        a = half - .04
        ironrail(m, (-a, .05 - out), (a, .05 - out), 0, high, tint, bay=9.)
        for s in (-a, a):          # its two sides are too short for more than bars
            for z in (.09, high * .84, high - .02):
                beam(m, "iron", (s, 0, z), (s, .05 - out, z), .02, .02, bevel=0, tint=tint)
            for y in (-out * .33, -out * .6):
                beam(m, "iron", (s, y, .09), (s, y, high - .02), .014, .014, bevel=0, end="none", tint=tint)
    return draw


# faces flush with the street ----------------------------------------------------------------------------------------------------

def flush(m, h, top=None, edge="band", strings=True, more=()):
    """Rooms that reach out over the walk, their windows in the face of the house. top is where this face ends and the crown goes on."""
    top = top or h.eave
    with street(m, h.face):
        opened(m, h, sheet(-h.half, h.half, DECK, top + .09 * (h.roof == "ridge")), h.front, ends=h.crown not in GABLES)          # a roof along the street lies a hand higher
        if strings:
            string(m, h)
        EDGES[edge](m, h, DECK, top)
        for what in more:
            what(m, h)


GABLES = ("gable", "steps", "belfry")                               # crowns that go on in the plane of the front
EDGES = dict(band=corners, stones=cornerstones, none=lambda *_: None)


def pilasters(xs, z0, z1, wide=.36, out=.06, tint=None):
    """Flat pillars on a face, each with a foot and a cap."""
    def draw(m, h):
        for x in xs:
            paint = tint or h.trim
            box(m, "stucco", (x - wide / 2, -out, z0), (x + wide / 2, .01, z1), bevel=.012, cut=1.3, hide="ftb", tint=paint)
            for a, b, more in ((z0, z0 + .22, .035), (z1 - .2, z1 - .1, .03), (z1 - .1, z1, .06)):
                box(m, "stone", (x - wide / 2 - more, -out - more, a), (x + wide / 2 + more, .01, b), bevel=.01, hide="f", tint=paint)
    return draw


# galleries ------------------------------------------------------------------------------------------------------------------------

def waisted(m, a, b, z, high=.95, tint="white", top=None, wide=.13, gap=.19):
    """A railing of boards sawn to a waist. Like parts.arcades.splats, but the two faces of a board lie in one plane, so that no slit shows between them.
    16 triangles a board."""
    long = math.dist(a, b)
    n = max(1, round(long / gap))
    x = (np.arange(n) + .5) * long / n
    half, v = np.array([(1, 0), (.42, .3), (.95, .5), (.42, .7), (1, 1)]).T
    at = lambda k, s: np.stack([x + s * half[k] * wide / 2, 0 * x, 0 * x + .12 + (high - .14) * v[k]], -1)
    q = np.concatenate([np.stack([at(k, -1), at(k, 1), at(k + 1, 1), at(k + 1, -1)], 1) for k in range(4)])
    tone = np.tile(light(tint) * (1 + m.dice.normal(0, .035, (n, 1))), (4, 1)).repeat(4, 0)
    with m.along(a, b, z):
        beam(m, "gloss", (0, 0, high), (long, 0, high), .09, .05, bevel=.01, cut=3., tint=top or tint)
        beam(m, "gloss", (0, 0, .1), (long, 0, .1), .05, .06, bevel=.006, cut=3., tint=tint)
        for ring in (q - (0, .0001, 0), q[:, ::-1] + (0, .0001, 0)):
            m.quads("gloss", ring, ring[..., (0, 2)], tint=tone)


RAILS = dict(iron=lambda m, a, b, z, h: ironrail(m, a, b, z, .95, h.iron), splat=lambda m, a, b, z, h: waisted(m, a, b, z, .95, h.rail, h.trim),
             cross=lambda m, a, b, z, h: porch.rail(m, (*a, z), (*b, z), "cross", .95, h.rail, top=h.trim),
             stone=lambda m, a, b, z, h: balusters(m, [a, b], z, .84, .32, 9., h.rail, ends=False))


def decking(m, h, tint, edge, stuff="dock", deep=.3):
    """A gallery's floor from the rooms to the street, and the board along its edge. At an end of the row its side is seen too."""
    half, y1 = h.half, h.face - .004
    boarded(m, -half, h.back, half, y1, DECK, tint, .17, stuff, "y", up=True)
    lines = [((half, y1), (-half, y1))] + ([((h.way * (half - .004), min(h.back, WALL)), (h.way * (half - .004), y1))] if h.way else [])
    for a, b in lines:
        beam(m, "gloss", (*a, DECK - .004 - deep / 2), (*b, DECK - .004 - deep / 2), .04, deep, bevel=.008, cut=2.5, tint=edge)
        beam(m, "gloss", (*a, DECK + .005), (*b, DECK + .005), .11, .03, bevel=.006, cut=2.5, tint=edge)


def cheeks(m, h, top, tint=None):
    """The walls between this gallery and the neighbours' houses."""
    for s in (-1, 1):
        if s != h.way:
            with flank(m, s * (h.half - JOINT - .004), -s):          # each looks in, at the other one
                skin(m, h, sheet(*sorted((-s * h.back, -s * h.reach.get(s, h.face))), DECK, top), (), tint, "stucco")
            x, y = sorted((s * (h.half - JOINT - .004), s * (h.half + JOINT))), h.reach.get(s, h.face) - .006          # and its edge to the street
            m.quads("stucco", [[(x[1], y, DECK), (x[0], y, DECK), (x[0], y, top), (x[1], y, top)]], tint=tint or h.body)


def gallery(m, h, xs=(-.97, -.5, 0, .5, .97), style="turned", rail="iron", top=6.55, wide=.15, reach=.42, kind="curve", blinds=(), lace=0., deck="grey", edge=None):
    """A veranda over the walk: a wall of doors set back, posts, a railing, brackets, and louvred blinds where the sun gets in. xs are shares of half the house."""
    with street(m, h.back):
        opened(m, h, sheet(-h.half, h.half, DECK, h.eave), h.front, kind=h.upskin)
    y, half = h.face - .13, h.half - .08
    decking(m, h, deck, edge or h.trim), cheeks(m, h, top + .3)
    spots = [(-share * half, y) for share in xs]          # left to right as seen from the street
    posted(m, h, spots, top, style, wide, reach, kind), framed(m, h, top, y, .22, .13, back=h.back)
    ends = [((h.way * half, h.back), (h.way * half, y))[::h.way]] if h.way else []
    for a, b in [*zip(spots, spots[1:]), *ends]:
        RAILS[rail](m, a, b, DECK, h)
    for k in blinds:
        louvred(m, (spots[k][0] - wide / 2, y), (spots[k + 1][0] + wide / 2, y), top, .95, h.shade)
    if lace:
        laced(m, (half, y + .07), (-half, y + .07), top + .02, lace, h.brackets, .13)
    boarded(m, -h.half + .03 * (h.way < 0), h.back, h.half - .03 * (h.way > 0), y, top + .2, h.sky, .2)


def posted(m, h, spots, top, style, wide, reach, kind):
    """The posts of a gallery, each with a bracket to either side."""
    for x, y in spots:
        POSTS.get(style, porch.column)(m, x, y, DECK, top, style, wide, h.trim)
        for way in (-1, 1) if reach else ():
            if abs(x + way * .5) < h.half:
                porch.bracket(m, x + way * wide / 2, y, top, (way, 0), reach, kind, h.brackets, .04)


POSTS = dict(turned=lambda m, x, y, z0, z1, style, wide, tint: turned(m, x, y, z0, z1, wide + .03, tint, .38))


def louvred(m, a, b, z, high, tint):
    """A panel of slats that hangs between two posts from z down."""
    long = math.dist(a, b)
    with m.along(a, b, z - high):
        for p, q in (((0, .03), (long, .03)), ((0, high - .03), (long, high - .03)), ((.03, 0), (.03, high)), ((long - .03, 0), (long - .03, high)),
                     ((long / 2, 0), (long / 2, high))):
            beam(m, "gloss", (p[0], 0, p[1]), (q[0], 0, q[1]), .06, .035 if p[1] == q[1] else .03, up=(0, -1, 0), bevel=0, tint=tint)
        for x0, x1 in ((.06, long / 2 - .03), (long / 2 + .03, long - .06)):
            windows.slats(m, x0, x1, .06, high - .06, tint, .075, 0, .05, back=True, ends=True)


def pent(m, h, z0=4.3, z1=3.42, out=.34, finish="crimp", tint=None, sheets=None):
    """Rooms that stand back over the shop, and below their windows a roof of tin that runs down over the walk to the posts at the street."""
    from parts import roofs
    with street(m, h.back):
        opened(m, h, sheet(-h.half, h.half, DECK - .3, h.eave), h.front, kind=h.upskin)
    k = (z1 - z0) / (h.face - .16 - h.back)
    y1, low = h.face + out, z1 + k * (out + .16)
    corners_ = [(h.half, y1, low), (-h.half, y1, low), (-h.half, h.back, z0), (h.half, h.back, z0)]
    roofs.cover(m, finish, corners_, tint or h.tin, age=h.age, **(sheets or {}))
    rafters(m, h, WALL, z0 - .1 - k * (h.back - WALL), y1 - .03, low - .05)
    beam(m, "gloss", (h.half, y1, low - .075), (-h.half, y1, low - .075), .03, .17, bevel=.006, cut=3., tint=h.trim)
    for s in (-1, 1):          # a board along the whole of an open end, and along as much of the other as looks out past the neighbour
        y0 = h.back if s == h.way else h.face - .05
        beam(m, "gloss", (s * (h.half + .005), y0, z0 + k * (y0 - h.back) - .07), (s * (h.half + .005), y1, low - .07), .03, .17, bevel=.006 * (s == h.way), cut=3., tint=h.trim)
    with street(m, h.back):          # the wall of the rooms hangs down a little before that of the shop, and one can look up between the two
        m.quads("stucco", [[(-h.half, h.back - WALL, DECK - .3), (h.half, h.back - WALL, DECK - .3), (h.half, 0, DECK - .3), (-h.half, 0, DECK - .3)]], tint=h.body)
    if h.way:
        a, b = sorted((h.way * WALL, h.way * (h.back + .003)))
        with flank(m, h.way * (h.half - .004), h.way):
            m.quads("stucco", [[(a, 0, DECK - .3), (b, 0, DECK - .3), (b, 0, DECK + .02), (a, 0, DECK + .02)]], tint=h.body)
    with street(m, h.back):          # the strip of zinc where roof and wall meet, and the rust that comes of it
        beam(m, "zinc", (-h.half, -.03, z0 + .07), (h.half, -.03, z0 + .07), .012, .2, up=(0, -1, .3), bevel=0, cut=3.)
        band(m, "splash", -h.half, h.half, z0 + .12, .5, .5)


def boxed(x0, x1, z0=3.98, z1=6.45, out=.66, n=5, tint="varnish", stuff="varnish", slats=None, lit=(2,), tin="paletile", tile=None, room="lamp"):
    """A balcony of dark timber closed with louvres, on beams that stand out of the wall, under a little roof of its own: for flush's more. 1,300 triangles."""
    def draw(m, h):
        look = dict(bevel=.006, tint=None if stuff == "varnish" else tint)
        step = (x1 - x0) / n
        for k in range(n + 1):
            x = x0 + step * k
            beam(m, stuff, (x, .0, z0 - .13), (x, -out - .12, z0 - .13), .13, .2, end="bevel", hide="", **look)
            beam(m, stuff, (x, -out + .05, z0), (x, -out + .05, z1), .11, .1, up=(0, 1, 0), **look)
        box(m, "dock", (x0 - .06, -out - .03, z0 - .04), (x1 + .06, 0, z0 + .02), bevel=.01, cut=2., hide="f")
        for z, t in ((z0 + .09, .14), (z0 + .96, .1), (z1 - .06, .14)):
            beam(m, stuff, (x0 - .05, -out + .05, z), (x1 + .05, -out + .05, z), .13, t, up=(0, 0, 1), cut=2.5, **look)
            for x in (x0, x1):
                beam(m, stuff, (x, 0, z), (x, -out + .05, z), .1, t - .008, end="none", **look)
        _leaves(m, x0, x1, n, z0, z1, out, stuff, tint, slats, lit, room)
        top, low, over = z1 + .5, z1 + .08, .24
        roofs.cover(m, tin, [(x0 - .2, -out - over, low), (x1 + .2, -out - over, low), (x1 + .2, 0, top), (x0 - .2, 0, top)], tile or h.tin, age=h.age)
        m.quads("bare", [[(x0 - .2, 0, low - .05), (x1 + .2, 0, low - .05), (x1 + .2, -out - over, low - .05), (x0 - .2, -out - over, low - .05)]], tint=h.trim)
        beam(m, "gloss", (x0 - .2, -out - over, low - .01), (x1 + .2, -out - over, low - .01), .03, .09, bevel=0, cut=3., tint=h.trim)
        for x, way in ((x0 - .2, -1), (x1 + .2, 1)):
            q = [(x, 0, low - .05), (x, -out - over, low - .05), (x, -out - over, low), (x, 0, top)]
            m.quads("bare", [q if way < 0 else q[::-1]], tint=h.trim), beam(m, "gloss", (x, 0, top + .01), (x, -out - over, low + .01), .03, .14, bevel=0, tint=h.trim)
    return draw


def _leaves(m, x0, x1, n, z0, z1, out, stuff, tint, slats, lit, room):
    """What fills the frame of a closed balcony: panels below, louvres above, and here and there a pane that stands open on a lit room."""
    from parts.rooms import pane, seen
    y, step, wood = -out + .05, (x1 - x0) / n, dict(tint=None if stuff == "varnish" else tint)
    for k in range(n):
        a, b = x0 + step * k + .055, x0 + step * (k + 1) - .055
        m.quads(stuff, [[(a, y, z0 + .16), (b, y, z0 + .16), (b, y, z0 + .91), (a, y, z0 + .91)]], **wood)
        box(m, stuff, (a + .1, y - .025, z0 + .25), (b - .1, y, z0 + .82), bevel=.012, hide="f", **wood)
        if k in lit:
            pane(m, seen(m, room, 1.3), a, z0 + 1.01, b, z1 - .13, (a, z0 + 1.01, b, z1 - .13), y + .02, 1.)
            beam(m, stuff, ((a + b) / 2, y, z0 + 1.01), ((a + b) / 2, y, z1 - .13), .045, .04, up=(0, -1, 0), bevel=0, end="none", **wood)
            continue
        m.quads("dark", [[(a, y + .05, z0 + 1.01), (b, y + .05, z0 + 1.01), (b, y + .05, z1 - .13), (a, y + .05, z1 - .13)]])
        for p, q in ((a, (a + b) / 2 - .02), ((a + b) / 2 + .02, b)):
            windows.slats(m, p, q, z0 + 1.01, z1 - .13, slats or "#6b4630", .105, y, .05)
        beam(m, stuff, ((a + b) / 2, y - .01, z0 + 1.01), ((a + b) / 2, y - .01, z1 - .13), .05, .06, up=(0, -1, 0), bevel=0, end="none", **wood)
    for x, way in ((x0, -1), (x1, 1)):          # its two short sides
        q = [(x, 0, z0), (x, y, z0), (x, y, z1), (x, 0, z1)]
        m.quads(stuff, [q if way < 0 else q[::-1]], **wood), m.quads("dark", [q[::-1] if way < 0 else q])


# the two ends of a modern front: a frame that stands out, and what fills it --------------------------------------------------------

def framebox(m, x0, x1, z0, z1, out=.5, thick=.16, tint="white", stuff="concrete", sill=True):
    """A thin frame that stands out from a face round a field of it, as nearly everybody had it about 1960."""
    for a, b, c, d, gone in ((x0, x1, z1 - thick, z1, "f"), (x0, x1, z0, z0 + thick, "f"), (x0, x0 + thick, z0 + thick, z1 - thick, "ftb"),
                             (x1 - thick, x1, z0 + thick, z1 - thick, "ftb")):
        if sill or (c, d) != (z0, z0 + thick):
            box(m, stuff, (a, -out, c), (b, .01, d), bevel=.014, cut=1.2, hide=gone, tint=tint)
    band(m, "streaks", x0, x1, z1, thick * .95, .8, -out - .003), band(m, "streaks", x0, x1, z0 + thick, thick * .95, .9, -out - .003)


UPPERS = dict(flush=flush, gallery=gallery, pent=pent)


def upper(m, h):
    from . import rows_deco, rows_empty, rows_grand, rows_halls, rows_modern, rows_shells, rows_site
    (UPPERS.get(h.upper) or next(getattr(f, h.upper) for f in (rows_modern, rows_deco, rows_empty, rows_grand, rows_halls, rows_shells, rows_site) if hasattr(f, h.upper)))(m,
        h, **h.upperhow)
