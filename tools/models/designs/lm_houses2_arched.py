"""Round-headed openings for two of the three grand houses: sash windows, doors under a fan light, and solid shutters whose heads are half an arch each.

Drawn about the middle of the opening's foot: x along, z up, outside is -y. No corner needs filling in: the wall leaves out a hole in two steps
(holes), and the wide flat casing covers its jagged edge.
"""
import math

import numpy as np

from parts import doors
from parts.rooms import cell, lot, pane
from parts.wear import stain
from shop.mesh import unit
from shop.outline import circle, grow, oblong
from shop.solids import beam, box, plate, sweep

from .lm_houses2_openings import sticks


class Arched:
    """A sash window w wide under half a circle that starts at spring. wide is its casing. shade: None, or the paint of its solid shutters, and ajar how
    far they stand off the wall; shut closes them over it. fine gives the casing a second step. room as in parts.rooms."""

    def __init__(self, w=.98, spring=1.8, room="home", trim="white", wide=.17, shade=None, shut=False, ajar=(2, 8), deep=.1, age=.4, fine=False, sash=None, extra=None, sill=True):
        self.w, self.spring, self.h, self.room, self.trim, self.wide = w, spring, spring + w / 2, room, trim, wide
        self.shade, self.shut, self.ajar, self.deep, self.age, self.fine = shade, shut, ajar, deep, age, fine
        self.sash, self.extra, self.sill = sash or trim, extra, sill

    def holes(self, x, z):
        """What the wall leaves out: the opening up to the spring, and steps above it whose corners end under the casing."""
        r, far = self.w / 2, self.w / 2 + self.wide - .02
        low = min(math.sqrt(far ** 2 - r ** 2), r + .02)    # so far up its straight sides may go on
        out = [(x - r, z, x + r, z + self.spring + low)]
        while low < r - .03:
            high = min(math.sqrt(far ** 2 - r ** 2 + low ** 2), r + .02)
            half = math.sqrt(r ** 2 - low ** 2)
            out.append((x - half, z + self.spring + low, x + half, z + self.spring + high))
            low = high
        return out

    def edge(self, by=0.):
        """The opening's outline moved out by so much, from its right foot round the head to its left foot."""
        a, r = np.linspace(0, math.pi, 15 if self.fine else 11), self.w / 2 + by
        return np.concatenate([[(r, 0)], np.stack([r * np.cos(a), self.spring + r * np.sin(a)], -1), [(-r, 0)]])

    def draw(self, m):
        out = .034
        around(m, self, [(0, self.deep), (0, -out), (self.wide - .045, -out), (self.wide - .045, -out - .018), (self.wide, -out - .018), (self.wide, 0)] if self.fine else
               [(0, self.deep), (0, -out), (self.wide, -out), (self.wide, 0)], self.trim)
        self.place, self.tone = cell(m, self.room), m.rnd(.75, 1.)
        self.fill(m)
        if self.sill:
            far = self.w / 2 + self.wide
            sticks(m, [(-far - .02, -.055, far + .02, .004, -.1, 0), (.003 - self.w / 2, -.055, self.w / 2 - .003, .004, 0, .118), (-far + .03, -.14, far - .03, -.055, -.03, 0)], self.trim)
            if m.chance(self.age):
                stain(m, "drip", m.pick((-1, 1)) * (far - .05), -.13, .16, m.rnd(.4, 1.), .5 * self.age, -.022)
        if self.shade and not self.shut:
            self._shutters(m)
        if self.extra:
            self.extra(m, self)

    def fill(self, m):
        """Two sashes of two lights each, or the shutters closed."""
        if self.shut:
            for s in (-1, 1):
                with m.at(s * self.w / 2, .03, .004, mirror=s > 0):
                    half_leaf(m, self.w / 2 - .003, self.spring, self.shade)
            return
        r, mid = self.w / 2, self.h * .47
        up = m.rnd(.12, .45) if m.chance(.18) else 0.
        around(m, self, [(-.045, .1), (-.045, .05), (.004, .05)], self.sash)
        self.glaze(m, mid, .075)
        pane(m, self.place, -r + .04, .06 + up, r - .04, mid + up, (-r, 0, r, self.h), .1, self.tone)
        lay = [(-r, mid - .02, r, mid + .025, .046, .102), (-.011, mid, .011, self.h - .03, .058, .074), (-.011, up + .07, .011, mid + up, .088, .099)]
        lay += [(-r, up, -r + .052, mid + up, .084, .11), (r - .052, up, r, mid + up, .084, .11), (.002 - r, up + .002, r - .002, up + .075, .082, .1125)]
        sticks(m, lay, self.sash)
        if up:
            pane(m, self.place, -r, 0, r, up + .03, (-r, 0, r, self.h), .099, self.tone * .5)

    def _light(self, low, inset):
        """The outline of the glass above low, drawn in by inset."""
        arc = self.edge(-inset)[1:-1]
        return np.concatenate([[(inset - self.w / 2, low), (self.w / 2 - inset, low)], arc[arc[:, 1] > low + .01]])

    def glaze(self, m, low, y, inset=.04):
        """The rounded sheet of glass from low up to the arch, with the same room in it as the panes below."""
        r, h = self.w / 2, self.h
        ring = self._light(low, inset)
        u0, v0, u1, v1 = self.place
        page, left = ("atlas_halls", 1) if min(u0, u1) >= 1 else ("atlas_rooms", 0)
        uv = np.stack([u0 - left + (u1 - u0) * (ring[:, 0] + r) / self.w, v0 + (v1 - v0) * ring[:, 1] / h], -1)
        n = np.tile(unit(np.array([m.dice.normal(0, .004), -1., m.dice.normal(0, .004)])), (len(ring), 1))
        m.put(page, np.insert(ring, 1, y, 1), [(0, k, k + 1) for k in range(1, len(ring) - 1)], n, uv, tint=(self.tone,) * 3, fade=lot(m, (-r, 0, r, h)))

    def _shutters(self, m):
        for s in (-1, 1):
            open_ = m.rnd(*self.ajar) + (m.rnd(10, 35) if m.chance(.12) else 0)
            with m.at(s * (self.w / 2 + self.wide * .55), -.05, .004, turn=-s * open_, lean=m.dice.normal(0, .25), mirror=s < 0):
                half_leaf(m, self.w / 2, self.spring, self.shade, both=True)


def around(m, u, section, tint, stuff="gloss"):
    """A moulding up one side of an opening, round its head and down the other. section: how far out from the opening's edge, how deep in the wall, from the
    inside outwards. Every step of it is a flat face: 24 triangles each."""
    ring = u.edge()
    out = np.concatenate([[(1, 0)], unit(ring[1:-1] - (0, u.spring)), [(-1, 0)]])
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    slide = m.dice.uniform(0, 5, 2)
    for (g0, y0), (g1, y1) in zip(section, section[1:]):
        p, q = (np.insert(u.edge(g), 1, y, 1) for g, y in ((g0, y0), (g1, y1)))
        long = math.hypot(g1 - g0, y1 - y0)
        n = np.insert(out * (y1 - y0) / long, 1, (g0 - g1) / long, 1)
        net, uv = np.array([q, p]), np.array([[(r, v) for r in run] for v in (long, 0.)]) + slide
        if np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0]) @ n[0] < 0:
            net, uv = net[::-1], uv[::-1]
        m.grid(stuff, net, np.stack([n, n]), uv, tint=tint)


# solid shutters ---------------------------------------------------------------------------------------------------

def half_leaf(m, r, spring, tint, both=False):
    """One solid leaf: half of an arch r wide, its hinge at 0 and its tall edge at r, with three raised panels. 110 triangles."""
    a = np.linspace(math.pi / 2, math.pi, 7)
    head = lambda by: np.stack([r + (r - by) * np.cos(a), spring + (r - by) * np.sin(a)], -1)
    plate(m, "gloss", np.concatenate([[(0, 0), (r, 0)], head(0)]), .032, y=-.032, limit=40, back=both, tint=tint, vary=.03)
    s, mid = .07, spring * .5
    for lo, hi in ((.1, .36), (.45, mid)):
        raised(m, [(s, lo), (r - s, lo), (r - s, hi), (s, hi)], -.032, tint)
    top = head(s)
    top = top[top[:, 0] < r - s]
    raised(m, np.concatenate([[(s, mid + .1), (r - s, mid + .1), (r - s, spring + math.sqrt((r - s) ** 2 - s ** 2))], top]), -.032, tint)


def raised(m, outline, y, tint, high=.01, slope=.024):
    """A raised panel: its edges slope up from the board to a flat face."""
    low = np.asarray(outline, float)
    top = grow(low, -slope)
    a, b = (np.insert(p, 1, h, 1) for p, h in ((low, y - .001), (top, y - high)))
    m.quads("gloss", [[a[k], a[k - len(a) + 1], b[k - len(a) + 1], b[k]] for k in range(len(a))], tint=tint)
    m.put("gloss", b, [(0, k, k + 1) for k in range(1, len(b) - 1)], np.tile((0., -1, 0), (len(b), 1)), b[:, ::2], tint=tint)


# doors ------------------------------------------------------------------------------------------------------------

class ArchedDoor(Arched):
    """Two panelled leaves under a half-round fan light. open_ says how far each leaf is swung into the house, in degrees; plain ones have no brass."""

    def __init__(self, w=1.3, spring=2.3, room="dark", tint="white", open_=(0, 0), rays=4, plain=False, **how):
        super().__init__(w, spring, room, sill=False, **how)
        self.tint, self.open, self.rays, self.plain = tint, open_, rays, plain

    def fill(self, m):
        r, y, top, ajar = self.w / 2, .07, self.spring - .05, any(self.open)
        around(m, self, [(0, .13)] * ajar + [(-.05, .13), (-.05, .05), (.004, .05)], self.trim)
        box(m, "gloss", (-r, .03, top), (r, .126, self.spring + .05), bevel=.008, hide="lr", tint=self.trim)
        box(m, "dock", (-r - .03, -.07, -.05), (r + .03, .16, .018), bevel=.01, hide="b", tint="#948b7d")
        (self._clear if ajar else self.glaze)(m, self.spring + .04, y + .03)
        self._fan(m, r, y, "" if ajar else "b")
        for s, turn in zip((-1, 1), self.open):
            with m.at(s * (r - .053), y, .02, turn=turn if s < 0 else -turn, mirror=s > 0):
                leaf(m, r - .055, top - .017, self.tint, back=turn > 0, knob=not self.plain)
        if not ajar:
            box(m, "gloss", (-.018, y - .012, .02), (.018, y + .01, top), bevel=.004, hide="fbt", tint=self.tint)

    def _clear(self, m, low, y):
        """Plain glass over a door that stands open: one looks through it from both sides."""
        ring = self._light(low, .04)
        for way in (-1, 1):
            fan = [(0, k, k + 1)[::-way] for k in range(1, len(ring) - 1)]
            m.put("glass", np.insert(ring, 1, y + .002 * way, 1), fan, np.tile((0., way, 0), (len(ring), 1)), ring, tint=(.55, .68, .68), fade=.25)

    def _fan(self, m, r, y, hide):
        """Bars like the ribs of a fan, from a small half ring to the arch."""
        look = dict(up=(0, -1, 0), bevel=0, end="none", hide=hide, tint=self.sash)
        for a in np.radians(np.linspace(0, 180, self.rays + 1)[1:-1]):
            way = np.array([math.cos(a), 0, math.sin(a)])
            beam(m, "gloss", way * .15 + (0, y + .01, self.spring + .04), way * (r - .045) + (0, y + .01, self.spring), .024, .03, **look)
        sweep(m, "gloss", oblong(.028, .034), [(x, y + .008, self.spring + .04 + z) for x, z in circle(.16, 12)[:7]], up=(0, -1, 0), cut=9., tint=self.sash)


def leaf(m, w, h, tint, back=False, knob=True):
    """A door leaf with its hinge at 0: two long panels side by side over two short ones, as in the old photographs of such houses. 90 triangles."""
    box(m, "gloss", (0, 0, 0), (w, .045, h), bevel=.005, hide="" if back else "f", tint=tint)
    s, mid, c = .09, h * .34, w / 2
    lay = [(s, .2, c - .035, mid - .06), (c + .035, .2, w - s, mid - .06), (s, mid + .06, c - .035, h - .13), (c + .035, mid + .06, w - s, h - .13)]
    for x0, z0, x1, z1 in lay:
        raised(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, tint)
        if back:
            with m.at(w, .045, 0, turn=180):
                raised(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 0, tint)
    if knob:
        doors.handle(m, w - .055, 1.0, "brass")
    else:
        box(m, "iron", (w - .075, -.05, .97), (w - .035, 0, 1.03), bevel=0, hide="f", tint="charcoal")


class Passage(ArchedDoor):
    """An arch without doors in it, as deep as the wall: the hall runs out into the court here."""

    def fill(self, m):
        box(m, "dock", (-self.w / 2, -.05, -.05), (self.w / 2, self.deep, .012), bevel=.01, hide="blr", tint="#948b7d")
