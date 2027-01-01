"""Walls made of whatever came ashore: lapped and upright boards, flattened oil drums, roof tin, plywood, other people's signs, each zone of a wall in
its own stuff. And what fills the openings: hatches on leather hinges, curtains for doors."""
import math

import numpy as np

from parts import cloth, rooms, roofs, walls, wear
from shop import letters
from shop.colour import mix
from shop.outline import cells, clip, span
from shop.solids import beam, panel, rod

from .pearl_base import FLOOR

FOOT = FLOOR - .05                       # how far the boards hang below the floor
DRUMS = ("#4d6f8a", "#98503b", "#bd9c4c", "#5a7a62", "#cfc9b8", "#4d6f8a", "#7e4a30", "#b9703c")
NAILED = (("rust", None, .2), ("seam", "#85837a", .25))


def wall(m, a, b, tops, zones, things=(), low=FOOT, age=.6, ends=(1, 1), trim=None, strips=True):
    """A wall from a to b, left to right from outside. tops are the corners of its upper edge as (along, up from the floor), zones the pieces it is made of
    as (from, to, foot, head, kind, paint), up from the floor too; None reaches to the wall's edge. things are (along, up, hatch, window or door)."""
    long = math.dist(a, b)
    outline = np.array([(0, low), (long, low), *((x, FLOOR + z) for x, z in reversed(tops))])
    holes = [u.hole(x, FLOOR + up) for x, up, u in things]
    with m.along(a, b):
        beam(m, "bare", (.03, .046, low - .014), (long - .03, .046, low - .014), .085, .1, up=(0, -1, 0), bevel=0, cut=2.5, tint="tan")
        for k, zone in enumerate(zones):
            with m.at(0, -.005 * (k % 2)):                       # boards of two zones run past each other, so they don't lie in one plane
                _zone(m, zone, low, long, outline, holes, trim if strips else None, strips, age)
        _dados(m, zones, low, long, holes, trim)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
                _below_step(m, u)
        _corners(m, outline, low, long, ends, trim)


def _below_step(m, u):
    """The underside of a door's step: who stands under the house sees it where the boards of the porch end."""
    if getattr(u, "step", False):
        a, b = u.w / 2 + .04, u.deep
        m.quads("dock" if u.case == "wood" else "stone", [[(-a, -.07, -.04), (-a, b, -.04), (a, b, -.04), (a, -.07, -.04)]])


def _corners(m, outline, low, long, ends, trim):
    for x, side in [(0, 1)] * bool(ends[0]) + [(long, -1)] * bool(ends[1]):
        top = span(outline[:, ::-1], min(max(x, .01), long - .01))[1]
        walls.corner(m, x, low - .02, top, .09, .034 if side > 0 else .031, trim or "silver", side=side)


def _zone(m, zone, low, long, outline, holes, trim, strips, age):
    (x0, x1, z0, z1), piece = _piece(zone, low, long, outline)
    if len(piece) > 2:
        KINDS[zone[4]](m, piece, [h for h in holes if _meets(h, x0, x1, z0, z1)], zone[5], age)
        if strips and 0 < x1 < long - .01:
            _strip(m, x1, max(z0, low), min(z1, span(outline[:, ::-1], x1)[1]), holes, trim)


def _piece(zone, low, long, outline):
    """The bounds of a zone with the wall's own edges in place of None, and its shape inside the wall."""
    x0, x1, z0, z1 = (d if v is None else v + k for v, d, k in zip(zone, (0, long, low, 99), (0, 0, FLOOR, FLOOR)))
    return (x0, x1, z0, z1), clip(np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], float), outline)


def _meets(h, x0, x1, z0, z1):
    return h[0] < x1 and h[2] > x0 and h[1] < z1 and h[3] > z0


def _strip(m, x, z0, z1, holes, trim):
    """A lath over the joint between two stuffs."""
    for p, q in wear.free(z0, z1, [(h[1], h[3]) for h in holes if h[0] - .05 < x < h[2] + .05]):
        beam(m, "paint" if trim else "bare", (x, -.033, p), (x, -.033, q), .065, .018, up=(0, -1, 0), bevel=0, cut=2., hide="b", tint=trim, vary=.1)


def _dados(m, zones, low, long, holes, trim):
    """A lath along the level joint where a lower paint ends."""
    for x0, x1, _, head, kind, _ in zones:
        if head and kind in ("lap", "batten") and low == FOOT:
            _dado(m, (x0 or 0) + .05, (x1 or long) - .05, FLOOR + head, holes, trim)


def _dado(m, x0, x1, z, holes, trim):
    for p, q in wear.free(x0, x1, [(h[0] - .07, h[2] + .07) for h in holes if h[1] - .06 < z < h[3] + .06]):
        beam(m, "paint" if trim else "bare", (p, -.04, z), (q, -.04, z), .055, .022, up=(0, -1, 0), bevel=0, cut=2., hide="b", tint=trim, vary=.08)


# what walls are made of -------------------------------------------------------------------------------------------

def lapped(m, shape, holes, tint, age):
    walls.siding(m, shape, holes, tint, .155, .022, age=age, cut=1.2)


def upright(m, shape, holes, tint, age):
    walls.planks(m, shape, holes, tint, .2, .02, .0, .006, age=age, ragged=.04, vary=.07, cut=1.4)


def battened(m, shape, holes, tint, age):
    walls.battened(m, shape, holes, tint, .29, .045, age=age, cut=1.4)


def raw(m, shape, holes, tint, age):
    """Grey boards that never saw paint."""
    walls.planks(m, shape, holes, tint or "#f2eee6", .19, .02, .0, .006, "bare", 0, ragged=.05, vary=.16, cut=1.4)


def _bays(shape, holes):
    """A shape cut into upright cells round its openings."""
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    across, up = ([a, b] + [np.clip(h[k], a, b) for h in holes for k in ks] for a, b, ks in ((x0, x1, (0, 2)), (z0, z1, (1, 3))))
    for a, b, c, d in cells(across, up):
        u, v = (a + c) / 2, (b + d) / 2
        piece = clip(np.array([(a, b), (c, b), (c, d), (a, d)]), shape)
        if len(piece) > 2 and min(c - a, d - b) >= .06 and not any(_meets(h, u, u, v, v) for h in holes):
            yield piece


def tin(m, shape, holes, tint, age):
    """Roof tin stood on end and nailed on, over the dark."""
    panel(m, "dark", shape, holes, .004, 9., upright=True, tint="charcoal")
    for piece in _bays(shape, holes):
        with m.at(tip=90):
            roofs.corrugated(m, piece, tint or "#a9aaa3", pitch=.13, high=.011, sheet=.78, long=4., stuff="seam", mix=NAILED, ragged=.0, age=age)


def drums(m, shape, holes, tint, age):
    """Oil drums cut open and hammered flat: sheets of 1.8 by .86 m or half that, in the paint of whoever had them, their hoops still standing out."""
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    paints = DRUMS if tint is None else tint
    last, k = None, 0
    panel(m, "dark", shape, holes, .004, 9., upright=True, tint="charcoal")
    for j, z in enumerate(np.arange(z0, z1, .84)):
        x = x0 - m.rnd(0, .8) * (j % 2)
        while x < x1 - .05:
            wide = m.pick((.9, 1.8, 1.8))
            last = m.pick([p for p in paints if p != last])
            piece = clip(np.array([(x, z), (x + wide, z), (x + wide, z + .88), (x, z + .88)]), shape)
            x += wide - .03
            if len(piece) > 2 and min(np.ptp(piece, 0)) > .04:
                _drum(m, piece, holes, last, .007 + .006 * (j % 2) + .003 * (k := 1 - k), z)
    low = min(span(shape[:, ::-1], x)[1] for x in (x0 + .01, x1 - .01))
    wear.patches(m, "rustspots", x0, x1, z0, low, min(.46, age * .44), y=-.021, holes=holes, cut=.6, low=.5)


def _drum(m, piece, holes, paint, out, z):
    a, b = piece[:, 0].min(), piece[:, 0].max()
    low = piece[:, 1].min()
    panel(m, "steel", piece, holes, -out, 1.4, tint=mix(paint, "#8b8378", m.rnd(.05, .3)), vary=.09)
    _streaked(m, piece, holes, a, b, low, out)
    for p, q in wear.free(a, b, [(h[0], h[2]) for h in holes if h[1] < low < h[3]]):
        m.quads("rust", [[(p, .003, low), (q, .003, low), (q, -out, low), (p, -out, low)]])
    for up in (.29, .58):
        reach = span(piece, z + up)
        for p, q in wear.free(*reach, [(h[0], h[2]) for h in holes if h[1] - .03 < z + up < h[3] + .03]) if reach else ():
            beam(m, "steel", (p + .01, -out - .002, z + up), (q - .01, -out - .002, z + up), .034, .016, up=(0, -1, 0), bevel=.005, cut=2.5, end="none", hide="b", tint=paint, vary=.06)


def _streaked(m, piece, holes, a, b, low, out):
    """Dirt and rust that come out from under the sheet above."""
    top = min(span(piece[:, ::-1], x)[1] for x in (a + .01, b - .01))
    if top > low + .4:
        wear.band(m, "streaks", a + .01, b - .01, top, min(.5, top - low), m.rnd(.45, .8), -out - .001, holes, tint=m.pick(("#8a5a3c", "umber", "#6f6a60")))


def ply(m, shape, holes, tint, age):
    """Sheets of plywood with laths over their joints, painted if there was paint."""
    panel(m, "paint" if tint else "ply", shape, holes, -.012, 1., tint=tint or "#f4ecdf", vary=.12)
    a, b = shape[:, 0].min(), shape[:, 0].max()
    for x in np.arange(a + 1.22, b - .2, 1.22):
        _strip(m, x, *span(shape[:, ::-1], x), holes, None)
    wear.band(m, "splash", a, b, shape[:, 1].min(), .6, .7, -.014, holes=holes, tint="umber")


def sign(m, shape, holes, tint, age):
    """A piece of somebody's sign, cut to fit whether the words did or not. The paint is (ground, [(words, ink, height, along, up from the floor, font, how far turned), ...])."""
    ground, words = tint
    panel(m, "paint", shape, holes, -.02, .9, tint=ground, vary=.04)
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    m.quads("paint", [[(x0, .0, z0), (x1, .0, z0), (x1, -.02, z0), (x0, -.02, z0)]], tint="umber")
    off = [np.array(r, float) for r in ([(x0 - 9, z0 - 9), (x0 + .004, z0 - 9), (x0 + .004, z1 + 9), (x0 - 9, z1 + 9)], [(x1 - .004, z0 - 9), (x1 + 9, z0 - 9), (x1 + 9, z1 + 9), (x1 - .004, z1 + 9)],
                                        *([(h[0] - .1, h[1] - .1), (h[2] + .1, h[1] - .1), (h[2] + .1, h[3] + .1), (h[0] - .1, h[3] + .1)] for h in holes))]
    for text, ink, high, x, z, font, turn in words:
        word = letters.moved(letters.lay(text, font, high, fine=.04), x, FLOOR + z, turn)
        letters.flat(m, "wallpaint", [(ink, word)] + [("-", [[r]]) for r in off], -.0215, fade=.97)
    wear.patches(m, "chips", x0, x1, z0, z1, age * .5, y=-.023, holes=holes, cut=.6, low=.4)


KINDS = dict(lap=lapped, up=upright, batten=battened, raw=raw, tin=tin, drum=drums, ply=ply, sign=sign)


# openings ---------------------------------------------------------------------------------------------------------

class Hatch:
    """An opening without glass, framed in rough timber. flap: top (propped on a stick), pair, left, right (a leaf folded back on leather hinges), shut, or
    None. cloth: a paint for the curtain in it. bars: laths nailed across."""

    def __init__(self, w=.9, h=.95, flap="top", tint="teal", trim=None, cloth=None, bars=0, room="poor", lift=52, what="plain"):
        self.w, self.h, self.flap, self.tint, self.trim, self.cloth, self.bars, self.room, self.lift, self.what = w, h, flap, tint, trim, cloth, bars, room, lift, what

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def draw(self, m):
        w, h = self.w, self.h
        _framed(m, w, h, self.trim, sill=True)
        rooms.pane(m, rooms.glimpse(m, self.room, w, h), -w / 2, 0, w / 2, h, (-w / 2, 0, w / 2, h), .13, .62, bow=0.)
        if self.cloth:
            with m.at(-w * .22, .07, .02):
                cloth.drape(m, w * .52, h - .04, .8, plain=True, rows=4, tint=self.cloth, what=self.what)
        for k in range(self.bars):
            x = w * ((k + 1) / (self.bars + 1) - .5)
            beam(m, "bare", (x, .02, -.01), (x + m.rnd(-.015, .015), .02, h + .01), .035, .02, up=(0, -1, 0), bevel=0, cut=3., tint="silver")
        if self.flap:
            getattr(self, "_" + self.flap)(m)

    def _top(self, m):
        w, h = self.w + .1, self.h + .06
        with m.at(0, -.05, self.h + .05, tip=-self.lift):
            leaf(m, -w / 2, -h, w, h, self.tint)
        far, low = math.sin(math.radians(self.lift)) * h * .93, math.cos(math.radians(self.lift)) * h * .93
        rod(m, "bare", (w * .3, -.05, .0), (w * .36, -.05 - far, self.h + .04 - low), .013, 5, tint="silver")
        self._straps(m, [(x, self.h + .05, 0) for x in (-w * .32, w * .32)])

    def _pair(self, m):
        for s in (-1, 1):
            self._side(m, s, self.w / 2)

    def _left(self, m):
        self._side(m, -1, self.w)

    def _right(self, m):
        self._side(m, 1, self.w)

    def _shut(self, m):
        with m.at(0, -.045, 0):
            leaf(m, -self.w / 2, 0, self.w, self.h, self.tint)

    def _side(self, m, s, wide):
        """A leaf folded back against the wall, not quite flat."""
        with m.at(s * (self.w / 2 + .075), -.06, -.01, turn=-s * m.rnd(5.5, 11)):
            leaf(m, 0 if s > 0 else -wide, 0, wide, self.h + .02, self.tint)
        self._straps(m, [(s * (self.w / 2 + .06), z, 90) for z in (self.h * .2, self.h * .8)])

    def _straps(self, m, spots):
        for x, z, turn in spots:
            with m.at(x, -.062, z, lean=turn):
                beam(m, "rubber", (0, 0, -.07), (0, 0, .07), .05, .012, up=(0, -1, 0), bevel=0, hide="b", tint="#7a5436")


def leaf(m, x, z, wide, high, tint, back=True):
    """A shutter of upright boards on two ledges, in a wall's frame; its left lower corner at x, z. 80 triangles."""
    n = max(2, round(wide / .2))
    stuff, paint = ("paint", tint) if tint else ("bare", None)
    for k in range(n):
        a, b = x + wide * k / n + .002, x + wide * (k + 1) / n - .002
        beam(m, stuff, ((a + b) / 2, 0, z + m.rnd(-.008, .008)), ((a + b) / 2, 0, z + high + m.rnd(-.008, .008)), b - a, .02, up=(0, -1, 0), bevel=0, cut=.7, tint=paint, vary=.1)
    for up in (.18, .8):
        beam(m, stuff, (x + .03, -.018, z + high * up), (x + wide - .03, -.018, z + high * up), .08, .018, up=(0, -1, 0), bevel=0, cut=2., hide="b", tint=paint, vary=.05)


def _framed(m, w, h, trim, sill):
    """Rough boards round an opening, and its inner sides. They reach back to the thinnest wall, which is plywood."""
    stuff = "paint" if trim else "bare"
    with m.at(0, -.03):
        walls.reveals(m, [(-w / 2 + .003, .003, w / 2 - .003, h - .003)], .17, stuff, trim or "grey")
    for s in (-1, 1):
        beam(m, stuff, (s * (w / 2 + .03), -.0285, -.05), (s * (w / 2 + .03), -.0285, h + .03), .075, .037, up=(0, -1, 0), bevel=.003, cut=2., hide="b", tint=trim, vary=.08)
    beam(m, stuff, (-w / 2 - .11, -.0325, h + .045), (w / 2 + .11, -.0325, h + .045 + m.rnd(-.012, .012)), .09, .045, up=(0, -1, 0), bevel=.003, cut=2., hide="b", tint=trim, vary=.08)
    if sill:
        beam(m, stuff, (-w / 2 - .1, -.05, -.025), (w / 2 + .1, -.05, -.025), .1, .045, bevel=.004, cut=2., tint=trim, vary=.08)


class Doorway:
    """An opening to walk through with a curtain for a door, hooked to one side. A dark room behind."""

    def __init__(self, w=.9, h=2.02, tint="coral", trim=None, what="flowers", tied=.45, side=-1, room="dark"):
        self.w, self.h, self.tint, self.trim, self.what, self.tied, self.side, self.room = w, h, tint, trim, what, tied, side, room

    hole = Hatch.hole

    def draw(self, m):
        w, h = self.w, self.h
        _framed(m, w, h, self.trim, sill=False)
        rooms.pane(m, rooms.glimpse(m, self.room, w, h), -w / 2, 0, w / 2, h, (-w / 2, 0, w / 2, h), .3, .5, bow=0.)
        with m.at(0, .14):
            walls.reveals(m, [(-w / 2, 0, w / 2, h)], .17, "bare", "umber")
        m.quads("dock", [[(-w / 2, -.03, .004), (w / 2, -.03, .004), (w / 2, .3, .004), (-w / 2, .3, .004)]])
        rod(m, "bare", (-w / 2, .03, h - .05), (w / 2, .03, h - .05), .012, 5, tint="grey")
        with m.at(0, .03, .05):
            cloth.drape(m, w * .96, h - .1, 1.3, self.tied, self.side, self.what, self.tint, rows=7, plain=True, cord="cream")
