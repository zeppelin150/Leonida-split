"""Round-headed windows and French doors for the three grand houses, with louvred shutters whose heads are half an arch each.

Drawn like every window here: about the middle of the opening's foot, x along, z up, outside is -y. An Arched goes wherever a Window goes.
"""
import math

import numpy as np

from parts.doors import Arch, spandrels
from parts.rooms import cell, pane
from parts.wear import stain
from parts.windows import leaf
from shop.colour import shade as darker
from shop.mesh import unit
from shop.solids import beam, box, plate

THRESHOLD = "#8d8475"                                            # the worn board under a door


class Arched(Arch):
    """An opening under a round or flat arch. kind: french (two glazed leaves), sash, door (taller, with a fan light), or blind (shutters shut).

    wall is what the wall is made of, as (stuff, tint). rim paints the line round the opening and its sill, None leaves it out.
    rise is how high the curve climbs. shade is the shutters' paint, None for no shutters; ajar how far they stand off the wall, in degrees.
    plain squares off the small edges, for windows nobody can walk up to.
    """

    def __init__(self, w=1., h=2.7, kind="french", rise=None, wall=("stucco", "white"), frame="white", rim="bottle", shade=None, ajar=(2, 9),
                 deep=.17, sill=.1, key=True, room="home", pitch=.055, bars=(1, 3), age=.3, extra=None, steps=11, plain=False):
        super().__init__(w, h, h - (w / 2 if rise is None else rise), wall[0], wall[1], deep, steps=steps)
        self.kind, self.sash, self.rim, self.shade, self.ajar, self.sill, self.key = kind, frame, rim, shade, ajar, sill, key
        self.room, self.pitch, self.bars, self.age, self.extra, self.plain = room, pitch, bars, age, extra, plain

    def hole(self, x, z):
        """What to leave out of the wall: a hair less than the opening, so that no light comes through where the wall meets its corners."""
        return x - self.w / 2 + .0015, z, x + self.w / 2 - .0015, z + self.h - .002

    def edge(self, by=0.):
        """The opening's outline moved out by so much: from its right foot round the head to its left foot."""
        side = self.w / 2 + by
        return np.concatenate([[(side, 0)], self.line(by), [(-side, 0)]])

    def glass(self, m, x0, z0, x1, z1, y):
        pane(m, self.place, x0, z0, x1, z1, (-self.w / 2, 0, self.w / 2, self.h), y, self.tone)

    def draw(self, m):
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        spandrels(m, self)
        if self.rim:
            follow(m, self, "gloss", [(0, self.deep), (0, -.016), (.06, -.016), (.06, .004)], self.rim)
        else:
            follow(m, self, self.stuff, [(0, self.deep), (0, 0)], self.tint)
        KINDS[self.kind](m, self)
        if self.sill:
            _sill(m, self)
        elif self.kind != "blind":
            box(m, "gloss", (-self.w / 2, -.06, -.03), (self.w / 2, self.deep, .014), bevel=.006, hide="b", tint=THRESHOLD)
        if self.key:
            keystone(m, self)
        if self.shade:
            shutters(m, self)
        if self.extra:
            self.extra(m, self)


def follow(m, u, stuff, section, tint, **look):
    """A moulding that runs up one side of an opening, round its head and down the other. section lists (how far out from the opening's
    edge, how deep in the wall) from the inside outwards; every step of it is a flat face."""
    ring = u.edge()
    way = np.gradient(ring, axis=0)
    out = unit(np.stack([way[:, 1], -way[:, 0]], -1))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    for (g0, y0), (g1, y1) in zip(section, section[1:]):
        p, q = ([(x, y, z) for x, z in u.edge(g)] for g, y in ((g0, y0), (g1, y1)))
        long = math.hypot(g1 - g0, y1 - y0)
        n = np.stack([out[:, 0] * (y1 - y0), np.full(len(ring), g0 - g1), out[:, 1] * (y1 - y0)], -1) / long
        net, slide = np.array([q, p]), m.dice.uniform(0, 5, 2)
        uv = np.stack(np.broadcast_arrays(run, np.array([[long], [0.]])), -1) + slide
        if np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0]) @ n[0] < 0:
            net, uv = net[::-1], uv[::-1]
        m.grid(stuff, net, np.stack([n, n]), uv, tint=tint, **look)


# what fills them -----------------------------------------------------------------------------------------------

def _frame(m, u, wide=.052, y=.075):
    """The fixed frame that follows the arch, and the level bar where the curve starts."""
    follow(m, u, "gloss", [(-wide, y + .06), (-wide, y), (.004, y)], u.sash)
    beam(m, "gloss", (-u.w / 2, y + .02, u.spring), (u.w / 2, y + .02, u.spring), .06, .05, up=(0, -1, 0), bevel=.004, hide="b", tint=u.sash)


def _glazed(m, u, x0, z0, x1, z1, y, bars, stile, rail, foot, thick=.034):
    """A glazed leaf: windows.leaf, or the same with square edges and a third of its triangles."""
    if not u.plain:
        leaf(m, u, x0, z0, x1, z1, y, bars, stile, rail, foot, thick)
        return
    mid, a, b, c, d = y + thick / 2, x0 + stile, z0 + foot, x1 - stile, z1 - rail
    sticks = [((x, z0), (x, z1), stile, 0) for x in (x0 + stile / 2, x1 - stile / 2)] + [((a, z0 + foot / 2), (c, z0 + foot / 2), foot, 0), ((a, z1 - rail / 2), (c, z1 - rail / 2), rail, 0)]
    sticks += [((x, b), (x, d), .02, .005) for x in np.linspace(a, c, bars[0] + 1)[1:-1]] + [((a, z), (c, z), .02, .005) for z in np.linspace(b, d, bars[1] + 1)[1:-1]]
    for p, q, wide, back in sticks:
        beam(m, "gloss", (p[0], mid + back, p[1]), (q[0], mid + back, q[1]), wide, thick, up=(0, -1, 0), bevel=0, end="none", hide="b", cut=9., tint=u.sash)
    u.glass(m, a, b, c, d, mid + .004)


def _french(m, u):
    """Two leaves with a panel at the foot, a light with one upright above them."""
    _frame(m, u)
    half, top, y = u.w / 2 - .048, u.spring - .028, .082
    foot = .42 if u.h > 2.4 else .3
    m.quads("gloss", [[(-half, y + .004, -.01), (half, y + .004, -.01), (half, y + .004, .02), (-half, y + .004, .02)]], tint="umber")          # the draught strip under the leaves
    _meeting(m, top, y)
    for s in (-1, 1):
        x0, x1 = sorted((s * .004, s * half))
        _glazed(m, u, x0, .012, x1, top, y, u.bars, .052, .055, foot)
        box(m, "gloss", (x0 + .07, y - .006, .1), (x1 - .07, y + .01, foot - .07), bevel=0, hide="f", tint=u.sash)
        box(m, "iron", (s * .03 - .007, y - .03, .98), (s * .03 + .007, y, 1.1), bevel=0, hide="f", tint="charcoal")
    u.glass(m, -half, u.spring, half, u.h - .01, y + .02)
    beam(m, "gloss", (0, y + .014, u.spring), (0, y + .014, u.h - .04), .03, .03, up=(0, -1, 0), bevel=.003, end="none", hide="b", tint=u.sash)


def _meeting(m, top, y):
    """The dark line where two leaves meet."""
    m.quads("gloss", [[(-.02, y + .03, 0), (.02, y + .03, 0), (.02, y + .03, top), (-.02, y + .03, top)]], tint="umber")


def _sash(m, u):
    """Two sashes, the upper one rounded to the arch."""
    follow(m, u, "gloss", [(-.05, .15), (-.05, .075), (.004, .075)], u.sash)
    half, mid = u.w / 2 - .046, u.h * .5
    lift = m.rnd(.06, .2) if m.chance(.2) else 0.
    u.glass(m, -half, -.008, half, u.h - .01, .118)
    _glazed(m, u, -half, lift - .006, half, mid + lift * .5, .105, (2, 1), .045, .045, .075)
    beam(m, "gloss", (-half, .095, mid), (half, .095, mid), .045, .045, up=(0, -1, 0), bevel=.004, end="none", hide="b", tint=u.sash)
    beam(m, "gloss", (0, .106, mid), (0, .106, u.h - .04), .026, .028, up=(0, -1, 0), bevel=.003, end="none", hide="b", tint=u.sash)


def _door(m, u, rays=5):
    """A pair of glazed doors under a fan light."""
    _frame(m, u, .06)
    half, top, y = u.w / 2 - .056, u.spring - .028, .085
    _meeting(m, top, y)
    for s in (-1, 1):
        x0, x1 = sorted((s * .004, s * half))
        _glazed(m, u, x0, .9, x1, top, y, (1, 1), .085, .09, .11)
        _glazed(m, u, x0, .012, x1, .9, y, (1, 1), .085, .02, .2)
        box(m, "iron", (s * .05 - .018, y - .012, 1.02), (s * .05 + .018, y, 1.3), bevel=.003, hide="f", tint="black")
        box(m, "iron", (s * .05 - .008, y - .058, 1.06), (s * .05 + .008, y - .01, 1.25), bevel=.004, hide="f", tint="black")
    u.glass(m, -half, u.spring, half, u.h - .01, y + .02)
    high, look = u.h - u.spring, dict(up=(0, -1, 0), bevel=.003, end="none", hide="b", tint=u.sash)
    for a in np.radians(np.linspace(0, 180, rays + 1)[1:-1]):
        way = np.array([math.cos(a), 0, math.sin(a)])
        beam(m, "gloss", (0, y + .01, u.spring) + way * .16, (0, y + .01, u.spring) + way * (half * .99, 0, high * .94), .024, .03, **look)
    a = np.radians(np.linspace(0, 180, 9))
    hub = np.stack([.17 * np.cos(a), 0 * a + y + .008, u.spring + .17 * np.sin(a)], -1)
    for p, q in zip(hub, hub[1:]):
        beam(m, "gloss", p, q, .026, .034, **look)


def _blind(m, u):
    """Its shutters closed: two half arches that meet in the middle."""
    for s in (-1, 1):
        with m.at(s * u.w / 2, .03, 0, mirror=s > 0):
            half_leaf(m, u.w / 2 - .003, u.spring, u.h - .008, u.shade or "olive", u.pitch, u.plain)


KINDS = dict(french=_french, sash=_sash, door=_door, blind=_blind)


def _sill(m, u):
    """A sloping sill a hand wide, and the streaks below its ends."""
    half = u.w / 2 + .11
    box(m, "gloss", (-half, -.075, -u.sill), (half, u.deep, -.004), bevel=.01, tint=u.rim or u.sash)
    for s in (-1, 1):
        if m.chance(.35 + u.age):
            stain(m, "drip", s * (half - .06), -u.sill, .15, m.rnd(.3, .75), .3 + .5 * u.age, -.002)


def keystone(m, u, gap=.07, high=.2, tint=None):
    """A little raised block of plaster over the head, a hand above it."""
    z, w = u.h + gap, .1
    outline = [(-w, z), (w, z), (w * 1.45, z + high), (-w * 1.45, z + high)]
    plate(m, u.stuff, outline, .03, y=-.026, back=False, tint=tint or u.tint)


# shutters -----------------------------------------------------------------------------------------------------

def shutters(m, u):
    """One half arch folded back on each side, its tall edge outwards, on black strap hinges."""
    wide = u.w / 2 - .004
    for s in (-1, 1):
        open_ = m.rnd(*u.ajar) + (m.rnd(8, 22) if m.chance(.12) else 0)
        with m.at(s * (u.w / 2 + .05), -.05, .012, turn=-s * open_, mirror=s < 0):
            half_leaf(m, wide, u.spring, u.h - .012, u.shade, u.pitch, u.plain, u.kind == "sash")
            for z in (u.spring * .16, u.spring * .84):
                box(m, "iron", (-.055, -.046, z - .022), (.2, -.034, z + .022), bevel=0, hide="f", tint="black")
                box(m, "iron", (-.022, -.056, z - .042), (-.002, -.034, z + .042), bevel=0, hide="f", tint="black")


def half_leaf(m, a, spring, h, tint, pitch=.055, plain=False, below=False):
    """A louvred leaf with half an arch for its head, hinged at x = 0 where it is lowest; its tall edge is at a. About 250 triangles.

    below: for windows high in a wall that people walk along. Its slats lean the other way, or one would see their backs.
    """
    s, t, look = min(.058, a * .14), .034, dict(up=(0, -1, 0), bevel=0 if plain else .004, hide="b", tint=tint, vary=.03, cut=9.)
    rise = h - spring
    beam(m, "gloss", (s / 2, -t / 2, 0), (s / 2, -t / 2, spring + .004), s, t, **look)
    beam(m, "gloss", (a - s / 2, -t / 2, 0), (a - s / 2, -t / 2, h - s), s, t, **look)
    g = np.radians(np.linspace(0, 90, 7))
    outer = np.stack([a - a * np.cos(g), spring + rise * np.sin(g)], -1)
    inner = np.stack([a - (a - s) * np.cos(g), spring + (rise - s) * np.sin(g)], -1)
    plate(m, "gloss", np.concatenate([outer, inner[::-1]])[::-1], t, y=-t, back=False, limit=50, tint=tint)
    mid = h * .47
    for z, high in ((.055, .11), (mid, .075)):
        beam(m, "gloss", (s, -t / 2, z), (a - s, -t / 2, z), high, t - .003, end="none", **{**look, "bevel": 0})
    for z0, z1 in ((.11, mid - .0375), (mid + .0375, h - s)):
        _slats(m, a, s, spring, rise, z0, z1, tint, pitch, below)
        beam(m, "gloss", (a * .52, -t - .004, z0 + .03), (a * .52, -t - .004, z1 - .05), .016, .012, **{**look, "bevel": 0})
    if below:
        m.quads("paint", [[(0, -t / 2, -.0008), (0, 0, -.0008), (a, 0, -.0008), (a, -t / 2, -.0008)]], tint=tint)
    ring, soft = np.concatenate([[(a, 0), (0, 0)], outer]), look["bevel"]
    ring[:, 0] = np.clip(ring[:, 0], soft, a - soft)            # it meets the softened edges of the stiles, or one sees in behind them
    fan = np.array([(0, k, k + 1) for k in range(1, len(ring) - 1)])
    for y, way, tone in ((0, 1., 1.), (-.005, -1., .45)):            # its back, and what one sees of it between the slats
        m.put("paint", [(x, y, z) for x, z in ring], fan[:, ::int(way)], np.repeat([[0., way, 0]], len(ring), 0), ring, tint=darker(tint, tone))


def _slats(m, a, s, spring, rise, z0, z1, tint, pitch, below):
    """Sloping slats between the stiles, cut off where the curved head takes their left ends."""
    count = max(1, round((z1 - z0) / pitch))
    z = z0 + (np.arange(count) + .5) * (z1 - z0) / count
    up = np.clip((z + pitch * .5 - spring) / (rise - s), 0, .9999)
    left = a - (a - s) * np.sqrt(1 - up ** 2)
    keep = left < a - s - .02
    z, left, right = z[keep], left[keep], np.full(keep.sum(), a - s)
    f, r, drop, lip = -.034, -.0055, .52 * pitch, .008
    strip = lambda p, q: np.stack([np.stack([x, np.full(len(z), y), z + d], -1) for x, y, d in ((left, *p), (right, *p), (right, *q), (left, *q))], 1)
    edge, slope = (((f, drop - lip), (f, drop)), ((r, -drop - lip), (f, drop - lip))) if below else (((f, -drop), (f, lip - drop)), ((f, lip - drop), (r, drop + lip)))
    faces = np.concatenate([strip(*edge), strip(*slope)])
    uv = faces[..., (0, 2)] * (1, .6) + m.dice.uniform(0, 5, (len(faces), 1, 2))
    tone = np.repeat(m.dice.normal(1, .035, (len(faces), 1)), 4, 0) * m._paint(1, tint, 0, 1)[:, :3]
    m.quads("paint", faces, uv, tint=tone)
