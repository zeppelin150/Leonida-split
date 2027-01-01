"""The houses of the rows that nobody lives in: one that burnt out, one that closed, one that is being put to rights, with its scaffold.

Boards, chains, soot, ragged walls that one sees the sky through, and the tree that has come up where the kitchen was.
"""
import math

import numpy as np

from parts import plants, walls
from parts.fittings import chain as links
from parts.wear import CELLS, CLEAR, patches, stain
from shop.solids import beam, box, floor, panel, rod, tube

from .rows_house import BACK, DECK, JOINT, rear, sheet, street, string, units
from .rows_wear import band, crack, fallen

THICK, INNER = .34, "#8f8a7e"


# holes where windows were -------------------------------------------------------------------------------------------------

class Gaping:
    """An opening that the fire has left: bare brick inside, a piece of its frame, and soot above it on the wall. 90 triangles."""

    def __init__(self, w=1.1, h=1.7, soot=.55, frame=True, tone="#5c4a40", deep=THICK, shut=False, lining=("dark", None)):
        self.w, self.h, self.soot, self.frame, self.tone, self.deep, self.shut, self.lining = w, h, soot, frame, tone, deep, shut, lining

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def draw(self, m):
        half, h = self.w / 2, self.h
        walls.reveals(m, [(-half, 0, half, h)], self.deep, "oldbrick", self.tone)
        if self.shut:
            self._room(m, -half - .5, half + .5, self.deep, self.deep + 1.1, -.4, h + .3)
        box(m, "stone", (-half - .1, -.09, -.09), (half + .1, .06, .008), bevel=.01, tint="grey")
        if self.frame:
            beam(m, "dark", (-half + .04, .12, 0), (-half + .05, .12, h * m.rnd(.6, 1.)), .07, .08, bevel=0)
            beam(m, "dark", (half - .04, .12, 0), (half - .06, .12, h), .07, .08, bevel=0)
            beam(m, "dark", (-half, .128, h - .05), (half, .128, h - .05 - m.rnd(0, .2)), .07, .08, up=(0, 1, 0), bevel=0)
        if self.soot:
            licks(m, 0, h - .06, self.w * 1.25, h * m.rnd(.9, 1.1) * self.soot, gap=half)

    def _room(self, m, a, b, y0, y1, low, high):
        """Nothing behind it but the dark: a room that still has its ceiling, and the inner side of the wall round the opening."""
        half, (stuff, tone) = self.w / 2, self.lining
        m.quads(stuff, [[(a, y1, low), (b, y1, low), (b, y1, high), (a, y1, high)], [(a, y0, low), (a, y1, low), (a, y1, high), (a, y0, high)],
                        [(b, y1, low), (b, y0, low), (b, y0, high), (b, y1, high)], [(a, y0, low), (b, y0, low), (b, y1, low), (a, y1, low)],
                        [(a, y1, high), (b, y1, high), (b, y0, high), (a, y0, high)],
                        *[[(q, y0, u), (p, y0, u), (p, y0, v), (q, y0, v)] for p, q, u, v in ((a, -half, low, high), (half, b, low, high), (-half, half, self.h, high),
                                                                                             (-half, half, low, 0))]], tint=tone)


def licks(m, x, z, w, h, strength=.95, gap=None):
    """Soot that went up a wall from the head of an opening, half of it gap metres wide: two soft clouds, and tongues of it inside them. On both
    sides of the opening it reaches lower than its head."""
    gap = w * .4 if gap is None else gap
    for kind, dx, wide, high, up, k in (("soot", 0, 1.5, 1.45, .45, strength), ("oil", -.1, 1.1, 1.05, .28, strength * .8), ("oil", .16, .8, 1.3, .4, strength * .7),
                                        ("oil", -.24, .5, 1.2, .5, strength * .6)):
        a, b, c, d = CELLS[kind]
        x0, x1, z0, z1, y = x + w * (dx - wide / 2), x + w * (dx + wide / 2), z + h * (up - high / 2), z + h * (up + high / 2), -CLEAR * (1.1 + up)
        for p, q, low in ((x0, min(x1, x - gap), z0), (max(x0, x - gap), min(x1, x + gap), max(z0, z + .065)), (max(x0, x + gap), x1, z0)):
            if q - p > .01:
                s, t, v = a + (c - a) * (p - x0) / (x1 - x0), a + (c - a) * (q - x0) / (x1 - x0), b + (d - b) * (low - z0) / (z1 - z0)
                m.quads("atlas_grime", [[(p, y, low), (q, y, low), (q, y, z1), (p, y, z1)]], [(s, v), (t, v), (t, d), (s, d)], fade=k)


class Nailed:
    """An opening with boards nailed across it, or a sheet of ply. 80 triangles."""

    def __init__(self, w=1.1, h=1.7, tint=None, sheet_=False, count=5, frame="chalk", deep=0.):
        self.w, self.h, self.tint, self.sheet, self.count, self.frame, self.deep = w, h, tint, sheet_, count, frame, deep

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def draw(self, m):
        from .rows_fronts import framing
        half, h = self.w / 2, self.h
        m.quads("dark", [[(-half, .1, 0), (half, .1, 0), (half, .1, h), (-half, .1, h)]])
        m.quads("dark", [] if self.deep else [[(-half, 0, 0), (-half, .1, 0), (-half, .1, h), (-half, 0, h)], [(half, .1, 0), (half, 0, 0), (half, 0, h), (half, .1, h)],
                                              [(-half, 0, h), (-half, .1, h), (half, .1, h), (half, 0, h)], [(-half, 0, 0), (half, 0, 0), (half, .1, 0), (-half, .1, 0)]])
        if self.deep:          # seen from the inside too, where there is no roof
            m.quads("bare", [[(half, .11, 0), (-half, .11, 0), (-half, .11, h), (half, .11, h)]], tint="grey")
            walls.reveals(m, [(-half, 0, half, h)], self.deep, "oldbrick", "#5c4a40")
        if self.frame:
            framing(self.frame, .09, .025)(m, self)
        if self.sheet:
            box(m, "ply", (-half - .05, -.05, .04), (half + .05, -.03, h - .03), bevel=0, cut=1.2, tint=self.tint)
            stain(m, "drip", m.rnd(-half, half) * .5, h - .05, self.w * .7, h * .9, .5, -.051)
        for k in range(0 if self.sheet else self.count):
            z = h * (k + .5) / self.count
            with m.at(m.rnd(-.05, .05), -.045 - .012 * (k % 2), z, lean=m.rnd(-7, 7)):
                box(m, "bare", (-half - m.rnd(.03, .16), -.012, -.085), (half + m.rnd(.03, .16), .012, .085), bevel=0, tint=self.tint, vary=.12)


# burnt out -----------------------------------------------------------------------------------------------------------------------

CREST = (0, 7.25), (.16, 7.3), (.24, 6.9), (.36, 6.75), (.45, 6.28), (.58, 6.35), (.66, 6.8), (.78, 7.35), (1, 7.35)


def gutted(m, h, crest=CREST, more=()):
    """The front of a house that has burnt out: its top fallen in a ragged line, the sky behind its windows. Both its sides are drawn: there is no roof."""
    holes = [u.hole(x, z) for x, z, u in h.front]
    with street(m, h.face):
        ragged(m, h, crest, holes, h.body)
        units(m, h.front), string(m, h)
        for what in more:
            what(m, h)


def ragged(m, h, crest, holes, tint, inner=INNER):
    """A wall with a broken top, in a wall's frame, the wall's outside and its inside, and the bricks that show between them."""
    pts = [(-h.half + h.w * s, z) for s, z in crest]
    for (x0, a), (x1, b) in zip(pts, pts[1:]):
        shape = [(x0, DECK), (x1, DECK), (x1, b), (x0, a)]
        panel(m, "stucco", shape, holes, cut=1., tint=tint), panel(m, "stucco", shape, holes, y=THICK, flip=True, cut=1.3, tint=inner)
        m.quads("oldbrick", [[(x0, 0, a), (x1, 0, b), (x1, THICK, b), (x0, THICK, a)]], tint="#a08a7c")
        for k in range(max(1, round(math.dist((x0, a), (x1, b)) / .34))):
            t = m.rnd(.05, .95)
            x, z = x0 + (x1 - x0) * t, a + (b - a) * t
            box(m, "oldbrick", (x - .12, m.rnd(.0, .08), z - .06), (x + .12, THICK - m.rnd(.0, .1), z + m.rnd(.03, .1)), bevel=.008, hide="b")
    dip, low = min(pts, key=lambda p: p[1])          # beside the place where the wall has come down the furthest the rain has got behind the render
    dip = min(((a + b) / 2 for a, b in walls.free(-h.half, h.half, [(q[0], q[2]) for q in holes])), key=lambda x: abs(x - dip))
    places = [(dip, low - .1, m.rnd(1., 1.4), m.rnd(.9, 1.3), 2.2), *crack(m, dip + m.rnd(-.3, .3), low - .9), (m.pick((-h.half, h.half)), DECK + .4, .6, 1.1, 1.6)]
    fallen(m, -h.half, h.half, DECK, low, 1., holes, places=places), band(m, "streaks", -h.half, h.half, low, 1.5, .8, holes=holes)


def ruin(m, h, ribs=(1, 1, 0, 1, 1, .5, 0, 1, .6, 1), rise=1.9, tree=True, tins=3):
    """What is under the sky in it: charred rafters, a floor of ash, the rooms' plaster on the walls, a few sheets of its roof, a tree."""
    half, y0, y1 = h.half - JOINT, BACK + THICK, h.face - THICK
    floor(m, "gravel", [(-half, y0 - .1), (half, y0 - .1), (half, y1 + .1), (-half, y1 + .1)], DECK + .05, cut=1.4, tint="#4e4742")
    for s in (-1, 1):
        _roomwall(m, h, s, half - .01, *sorted((-s * y0, -s * y1)))
    with rear(m):
        ragged(m, h, ((0, h.eave + .1), (.3, h.eave), (.42, h.eave - .5), (.62, h.eave - .35), (.8, h.eave + .05), (1, h.eave + .1)), [u.hole(x, z) for x, z, u in h.rearhigh],
               h.body)
        units(m, h.rearhigh)
    _rafters(m, h, half, y0, y1, ribs, rise)
    _fallen(m, half, y0, y1, tins)
    if tree:
        with m.at(-h.way * half * .35, y0 + 2.6, DECK + .05):
            sapling(m, 3.4)


def _roomwall(m, h, s, x, a, b):
    """What one sees of the rooms along a side wall, each still in its own paint."""
    mid, holes = a + (b - a) * .45, _gaps(h, s)
    with m.along((s * x, 0), (s * x, -s)):
        for p, q, paint in ((a, mid, "#9db0a4"), (mid, b, "#b79d86")):
            panel(m, "stucco", sheet(p, q, DECK, h.eave + .32), [o for o in holes if p < o[0] and o[2] < q], cut=1.4, tint=paint)
            m.quads("oldbrick", [[(p, 0, h.eave + .32), (q, 0, h.eave + .32), (q, .14, h.eave + .32), (p, .14, h.eave + .32)]], tint="#a08a7c")
            patches(m, "spall", p, q, DECK, h.eave + .3, .8, holes=holes, big=1.)
            for c, d in walls.free(p, q, [(o[0], o[2]) for o in holes]):          # soot, but none across a window
                licks(m, (c + d) / 2, DECK + .4, (d - c) * .9, 2.4, .8)


def _gaps(h, s):
    """The windows of that wall that have lost their glass, from inside."""
    return [(-s * y - u.w / 2, z, -s * y + u.w / 2, z + u.h) for y, z, u in h.endhigh if isinstance(u, Gaping)] if s == h.way else ()


def _fallen(m, half, y0, y1, tins):
    """Sheets of the roof and charred timber, where they came down."""
    xs, p = np.linspace(-.45, .45, 13), []
    for y in (-1.1, -.35, .4, 1.1):          # one sheet, buckled where it hit the floor
        p.append([(x, y, .022 * (k % 2) + .1 * (y - .1) ** 2) for k, x in enumerate(xs)])
    for _ in range(tins):
        with m.at(m.rnd(-half * .6, half * .6), m.rnd(y0 + 1, y1 - 2), DECK + m.rnd(.3, .7), turn=m.rnd(0, 360), tip=m.rnd(-32, 32), lean=m.rnd(-14, 14)):
            m.both("rust", p, thick=.0015, tint="#9a8478", under="#8b6a55")
    for _ in range(9):
        x, y = m.rnd(-half + .5, half - .5), m.rnd(y0 + .5, y1 - .5)
        with m.at(x, y, DECK + .12, turn=m.rnd(0, 180), tip=m.rnd(-14, 14)):
            beam(m, "dark", (-m.rnd(.5, 1.3), 0, 0), (m.rnd(.5, 1.3), 0, m.rnd(0, .35)), .11, .13, bevel=0)


def _rafters(m, h, half, y0, y1, ribs, rise):
    """Charred rafters that lean on a ridge beam, the ones that are left. ribs: how much there is of each pair."""
    z, top = h.eave + .18, h.eave + rise
    beam(m, "dark", (0, y0, top - .1), (.06, y1 - 3.3, top - .16), .14, .24, bevel=0)
    for s in (-1, 1):
        beam(m, "dark", (s * (half - .1), y0, z - .08), (s * (half - .1), y1, z - .08), .2, .14, bevel=0)
    for k, share in enumerate(ribs):
        y = y0 + .4 + (y1 - y0 - 1.) * k / len(ribs)
        for s in (-1, 1):
            much = share if s > 0 else ribs[(k * 3 + 2) % len(ribs)]
            if much:
                x0, x1 = s * (half - .05), s * (half * (1 - much))
                beam(m, "dark", (x0, y, z), (x1, y + m.rnd(-.05, .05), z + (top - z) * much), .07, .15, bevel=0, taper=1. if much == 1 else .6)
    for y in (y0 + (y1 - y0) * .2, y0 + (y1 - y0) * .55):
        beam(m, "dark", (-half, y, z), (half, y, z), .1, .16, bevel=0), beam(m, "dark", (0, y, z), (0, y, top - .1), .094, .094, bevel=0)


def sapling(m, high=3., kind="buttonwood"):
    """A tree that nobody planted: three stems and two lumps of leaves. 400 triangles."""
    for a, r in ((20, .05), (150, .04), (265, .035)):
        x, y = math.cos(math.radians(a)) * .5, math.sin(math.radians(a)) * .5
        tube(m, "bare", [(0, 0, 0), (x * .3, y * .3, high * .3), (x, y, high * .7)], r, 5, tint="#7a6a58")
    for dx, dy, w, z, tall in ((.15, .1, 1.9, high * .42, high * .55), (-.5, -.3, 1.4, high * .3, high * .42)):
        with m.at(dx, dy, z):
            plants.bush(m, kind, w, tall, plain=True)


def shores(*ys, out=1.5, high=4.7):
    """Timbers that hold up the end of a row: from one foot on the ground two beams rake up to a plank on the wall. In the frame of the end. 110 triangles each."""
    def draw(m, h):
        for y in ys:
            x = h.way * y
            box(m, "bare", (x - .16, -.1, high - 3.4), (x + .16, -.02, high + .35), bevel=.01, cut=2., hide="f", tint="tan")
            box(m, "bare", (x - .2, -out - .2, .0), (x + .2, -out + .25, .12), bevel=.012, hide="b", tint="grey")
            for top, w in ((high, .2), (high * .55, .16)):
                beam(m, "bare", (x, -out, .1), (x, -.1, top), w, w, bevel=.012, cut=2.5, tint="tan")
                box(m, "bare", (x - .08, -.24, top + .02), (x + .08, -.08, top + .2), bevel=0, tint="brown")
            for t in (.2, .5):
                beam(m, "bare", (x - .11, -out * (1 - t), .1 + (high - .1) * t), (x - .11, -.06, .1 + (high - .1) * t * .8), .05, .14, bevel=0, tint="tan")
        a, b = sorted(h.way * y for y in (min(ys), max(ys)))
        for t in (.3, .62) if len(ys) > 1 else ():
            beam(m, "bare", (a - .2, -out * (1 - t) - .12, .1 + (high - .1) * t), (b + .2, -out * (1 - t) - .12, .1 + (high - .1) * t), .05, .16, bevel=0, cut=2.5, tint="tan")
    return draw


# closed ------------------------------------------------------------------------------------------------------------------------------

def chained(w=1.7, h=2.5, tint="charcoal", chain=True, back="dark", trim="chalk"):
    """A gate of bars with a chain round its middle, and nothing but the dark behind it. 300 triangles."""
    from parts.shopfront import Opening

    def draw(m, w, h):
        walls.reveals(m, [(-w / 2, 0, w / 2, h)], .2, "stucco", trim), m.quads(back, [[(-w / 2, .2, 0), (w / 2, .2, 0), (w / 2, .2, h), (-w / 2, .2, h)]])
        for z in (.08, h * .5, h - .06):
            beam(m, "iron", (-w / 2, .02, z), (w / 2, .02, z), .05, .03, up=(0, -1, 0), bevel=0, tint=tint)
        for x in np.arange(-w / 2 + .06, w / 2 - .03, .13):
            beam(m, "iron", (x, .02, .02), (x, .02, h), .022, .022, bevel=0, end="none", tint=tint)
        for x in (-.03, .03):
            beam(m, "iron", (x, .0, .02), (x, .0, h), .05, .04, bevel=0, end="none", tint=tint)
        if chain:
            for z, sag in ((h * .5, .1), (h * .5 + .04, .16)):
                links(m, (-.24, -.02, z), (.24, -.02, z), sag, .011, "steel", "silver")
            box(m, "brass", (-.055, -.075, h * .5 - .27), (.055, -.03, h * .5 - .15), bevel=.01, tint="gold")
            tube(m, "steel", [(-.03, -.05, h * .5 - .16), (-.03, -.05, h * .5 - .09), (.03, -.05, h * .5 - .09), (.03, -.05, h * .5 - .16)], .009, 5, end="none", tint="silver")
    return Opening(w, h, draw)


def orphan(x, z, w=1.3, tint="grey"):
    """What is left of a balcony that came down: two stumps of iron, a scar, and the rust that has run from them."""
    def draw(m, h):
        box(m, "cement", (x - w / 2 - .2, -.012, z - .2), (x + w / 2 + .2, 0, z), bevel=0, hide="f", tint=tint)
        for s in (-1, 1):
            e = x + s * w * .42
            beam(m, "iron", (e, 0, z - .1), (e, -.42, z - .13), .07, .1, bevel=0, tint="rust"), stain(m, "rustwide", e, z - .12, .3, 1.3, .9)
            tube(m, "iron", [(e, 0, z + .9), (e, -.16, z + .86), (e + .04, -.22, z + .7)], .012, 5, tint="rust")
    return draw


# under repair --------------------------------------------------------------------------------------------------------------------------

def _planks(m, a, b, y, z, n):
    """Planks on a level of a scaffold, two to a row, the second one lying on the end of the first."""
    for k in range(n):
        v, x0 = y + k * .27, a + m.rnd(-.3, .1)
        for lift, p, q in ((0, x0, (a + b) / 2 + .2), (.042, (a + b) / 2 - .1, b + m.rnd(0, .35))):
            box(m, "bare", (p, v, z + lift), (q, v + .24, z + lift + .04), bevel=0, cut=2.5, tint=m.pick((None, "tan", "grey")), vary=.1)


def _braces(m, xs, y, levels, steel):
    """Slanting pipes at both ends of a scaffold, a storey higher in the second bay than in the first."""
    for p, q, z0, z1 in ((xs[0], xs[1], levels[0], levels[1]), (xs[-1], xs[-2], levels[0], levels[1]), (xs[1], xs[2], levels[1], levels[2]),
                         (xs[-2], xs[-3], levels[1], levels[2])):
        rod(m, "steel", (p, y - .03, z0), (q, y - .03, z1), .02, 5, tint=steel)


def scaffold(m, h, xs=(-4., -2., 0., 2., 4.), y=-.9, levels=(3.95, 5.9, 7.8), foot=.1, top=8.9, gap=.75, boards=2, sheets=(), steel="silver"):
    """Steel pipes, planks and braces before a front, standing at the street's edge. xs are its uprights in the frame of the street, y the outer row of them."""
    inner, a, b = y + gap, xs[0], xs[-1]
    for k, x in enumerate(xs):
        for v, high in ((y, top + .1 * (k % 2)), (inner, top)):
            rod(m, "steel", (x, v, foot if v == y else levels[0] - .3), (x, v, high), .026, 6, tint=steel)
        if foot < .5:
            box(m, "steel", (x - .08, y - .08, foot - .01), (x + .08, y + .08, foot + .02), bevel=0, tint="rust")
        for z in levels:
            rod(m, "steel", (x, y - .08, z), (x, inner + .08, z), .022, 5, tint=steel)
    for z in levels:
        for v, up in ((y, .03), (inner, .03), (y, 1.)):
            rod(m, "steel", (a - .1, v, z + up), (b + .1, v, z + up), .022, 5, tint=steel)
        _planks(m, a, b, y + .12, z + .055, boards)
    _braces(m, xs, y, levels, steel)
    for draw in sheets:
        draw(m, h)

