"""Windows, doors and shutters of the three grand houses. Light ones for upper floors, backs and ends, where nobody puts his nose to the glass: they have
square edges and cost a fifth of parts.windows. Solid shutters with raised panels. Used like a Window: hole(x, z) and draw(m)."""
from types import SimpleNamespace

import numpy as np

from parts import doors, walls
from parts.mouldings import blocks
from parts.rooms import cell
from parts.wear import stain
from parts.windows import Window, slats
from shop.solids import beam, box


def sticks(m, lay, tint, stuff="gloss", faces="klrtb"):
    """Square-edged pieces of wood from a list of (x0, z0, x1, z1, y0, y1)."""
    q = np.array(lay, float)
    blocks(m, stuff, q[:, (0, 4, 1)], q[:, (2, 5, 3)], faces, tint, .03)


def light_casing(m, u, sill=True):
    """Boards round an opening, a cap over them and a sill under it."""
    w, h, c = u.w / 2, u.h, u.wide
    lay = [(-w - c, 0, -w + .008, h, -.034, 0), (w - .008, 0, w + c, h, -.034, 0), (-w - c - .012, h - .003, w + c + .012, h + c * 1.1, -.04, 0),
           (-w - c - .035, h + c * 1.1, w + c + .035, h + c * 1.1 + .024, -.072, 0)]
    if sill:
        lay += [(-w - c - .03, -.05, w + c + .03, .004, -.085, .03), (-w - c + .02, -.13, w + c - .02, -.05, -.026, 0)]
    sticks(m, lay, u.trim)


class Light(Window):
    """A sash window. panes says how each half is divided, across and up. shutters: None, or a function(m, u) such as louvred() or panelled()."""

    def __init__(self, w=.9, h=1.45, shutters=None, room="home", trim="white", panes=(3, 2), wide=.1, deep=.11, sash=None, age=.4):
        super().__init__(w, h, trim=trim, sash=sash, panes=panes, wide=wide, deep=deep, room=room, age=age, extra=shutters)

    def draw(self, m):
        w, h = self.w / 2, self.h
        walls.reveals(m, [(-w, 0, w, h)], self.deep + .02, "gloss", self.trim)
        light_casing(m, self)
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        up = m.rnd(.1, .3) * h if m.chance(.12) else 0.
        glazing(m, self, -w, h * .5 - .015, w, h, .032, self.panes)
        glazing(m, self, -w, up, w, h * .5 + .015 + up, .07, self.panes, foot=.07)
        if up:
            self.glass(m, -w, 0, w, up, .1)
        if self.extra:
            self.extra(m, self)
        for s in (-1, 1):
            if m.chance(self.age):
                stain(m, "drip", s * (w + self.wide * .7), -.12, .16, m.rnd(.4, .9), .5 * self.age, -.022)


def glazing(m, u, x0, z0, x1, z1, y, panes=(3, 2), stile=.042, foot=.045):
    """One glazed frame with its bars and a single sheet behind them."""
    a, b, c, d = x0 + stile, z0 + foot, x1 - stile, z1 - .045
    upright = [(x0, z0, a, z1, y, y + .034), (c, z0, x1, z1, y, y + .034)] + [(x - .01, b, x + .01, d, y + .008, y + .03) for x in np.linspace(a, c, panes[0] + 1)[1:-1]]
    across = [(a, z0, c, b, y, y + .034), (a, d, c, z1, y, y + .034)] + [(a, z - .01, c, z + .01, y + .01, y + .03) for z in np.linspace(b, d, panes[1] + 1)[1:-1]]
    sticks(m, upright, u.sash, faces="klrb")                  # one sees the feet of the upper sash from below
    sticks(m, across, u.sash, faces="ktb")                    # their ends are in the uprights
    u.glass(m, a, b, c, d, y + .022)


class French(Window):
    """A pair of glazed doors, each with three panes over a raised panel."""

    def __init__(self, w=1.2, h=2.12, tint="white", trim="white", room="gap", panes=(1, 3), foot=.7, wide=.1, deep=.12, age=.3, extra=None):
        super().__init__(w, h, trim=trim, sash=tint, room=room, panes=panes, wide=wide, deep=deep, age=age, extra=extra)
        self.foot = foot

    def draw(self, m):
        w, h = self.w / 2, self.h
        walls.reveals(m, [(-w, 0, w, h)], self.deep + .02, "gloss", self.trim, "lrt")
        light_casing(m, self, sill=False)
        box(m, "dock", (-w - .04, -.06, -.04), (w + .04, self.deep, .016), bevel=.008, hide="b", tint="#948b7d")
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        for s in (-1, 1):
            x0, x1 = sorted((s * .004, s * w))
            self._leaf(m, x0, x1, h)
            with m.at(s * .05, .06, 0, mirror=s < 0):
                doors.handle(m, 0, 1., "brass" if s > 0 else None)
        sticks(m, [(-.016, .02, .016, h, .045, .07)], self.sash, faces="klr")
        if self.extra:
            self.extra(m, self)

    def _leaf(self, m, x0, x1, h, y=.055, stile=.1):
        a, c, mid = x0 + stile, x1 - stile, self.foot
        lay = [(x0, .02, a, h, y, y + .04), (c, .02, x1, h, y, y + .04), (a, .02, c, .22, y, y + .04), (a, mid, c, mid + .12, y, y + .04), (a, h - .11, c, h, y, y + .04)]
        b, d = mid + .12, h - .11
        lay += [(a, z - .012, c, z + .012, y + .008, y + .034) for z in np.linspace(b, d, self.panes[1] + 1)[1:-1]]
        lay += [(x - .012, b, x + .012, d, y + .008, y + .034) for x in np.linspace(a, c, self.panes[0] + 1)[1:-1]]
        sticks(m, lay, self.sash)
        with m.at(0, y + .03, 0):
            doors.field(m, SimpleNamespace(tint=self.sash), a, .22, c, mid, .03)
        self.glass(m, a, b, c, d, y + .028)


# shutters -------------------------------------------------------------------------------------------------------

def louvred(tint, pitch=.08, ajar=(2, 8), plain=True):
    """Louvred shutters folded back, one on each side: for a Light, or as extra for any Window."""
    def draw(m, u):
        for s in (-1, 1):
            open_ = m.rnd(*ajar) + (m.rnd(10, 40) if m.chance(.15) else 0)
            with m.at(s * (u.w / 2 + u.wide - .01), -.045, .008 - m.rnd(0, .018), turn=-open_ * s, lean=m.dice.normal(0, .3), mirror=s < 0):
                louvre_leaf(m, u.w / 2 + .004, u.h - .016, tint, pitch, both=open_ > 14, lined=open_ <= 14)
    return draw


def louvre_leaf(m, w, h, tint, pitch=.08, both=False, lined=False):
    """One louvred leaf with square edges, its left edge at 0. 130 triangles. both draws its far side; lined closes that with one plain face, for a leaf that hangs close to
    the wall, where one sees no more than a sliver of it past a corner."""
    s = .048
    lay = [(0, 0, s, h, -.032, 0), (w - s, 0, w, h, -.032, 0), (s, 0, w - s, .08, -.03, 0), (s, h * .52, w - s, h * .52 + .055, -.03, 0), (s, h - .055, w - s, h, -.03, 0)]
    sticks(m, lay, tint, faces="klrtbf" if both else "klrtb")
    for a, b in ((.08, h * .52), (h * .52 + .055, h - .055)):
        slats(m, s - .004, w - s + .004, a, b, tint, pitch, -.0145, .035, back=both)      # their ends stand in the stiles, and no further out than those
    if lined:
        m.quads("gloss", [[(w, 0, 0), (0, 0, 0), (0, 0, h), (w, 0, h)], [(s, -.0005, .08), (w - s, -.0005, .08), (w - s, -.0005, h - .05), (s, -.0005, h - .05)]], tint=tint)


class Shut(Window):
    """A window behind closed louvres: nobody has been in that room since spring. The wall runs on behind it."""

    def __init__(self, w, h, shade, trim="white", pitch=.075):
        super().__init__(w, h, trim=trim, shade=shade, pitch=pitch)

    def hole(self, x, z):
        return x, z, x, z

    def draw(self, m):
        light_casing(m, self)
        w, h = self.w / 2, self.h
        m.quads("dark", [[(-w, -.024, 0), (w, -.024, 0), (w, -.024, h), (-w, -.024, h)]], tint="charcoal")
        for s in (-1, 1):
            with m.at(s * w, -.026, .004, mirror=s > 0):
                louvre_leaf(m, w - .003, h - .01, self.shade, self.pitch)


def panelled(tint):
    """Solid shutters of two raised panels, one folded back on each side of a Window."""
    def draw(m, u):
        for s in (-1, 1):
            open_ = m.rnd(2, 8) + (m.rnd(10, 30) if m.chance(.2) else 0)
            x = s * (u.w / 2 + .085)
            with m.at(x, -.05, .01, turn=-s * open_, mirror=s < 0):
                panel_leaf(m, u.w / 2 - .005, u.h - .02, tint)
            for z in (.22, u.h - .22):
                box(m, "iron", (x - .014, -.075, z - .05), (x + .014, -.03, z + .05), bevel=0, tint="black", hide="f")
    return draw


def panel_leaf(m, w, h, tint, split=.55):
    """A framed leaf with two raised panels, its left edge at 0."""
    look, s, mid = dict(tint=tint, vary=.03, up=(0, -1, 0), bevel=.004), .075, h * split
    for x in (s / 2, w - s / 2):
        beam(m, "gloss", (x, -.016, 0), (x, -.016, h), s, .032, **look)
    for z0, z1 in ((0, .1), (mid - .04, mid + .04), (h - .08, h)):
        beam(m, "gloss", (s - .007, -.016, (z0 + z1) / 2), (w - s + .007, -.016, (z0 + z1) / 2), z1 - z0, .03, end="none", **look)
    for z0, z1 in ((.1, mid - .04), (mid + .04, h - .08)):
        with m.at(0, -.016, 0):
            doors.field(m, SimpleNamespace(tint=tint), s, z0, w - s, z1, .04)
