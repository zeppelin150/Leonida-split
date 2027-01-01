"""The grand door of the Millionaire's House: mahogany leaves with bevelled glass between leaded side lights, under a fan of coloured glass as wide as all of it."""
import math

import numpy as np

from parts import doors, ramparts
from parts.mouldings import console, cornice
from parts.orders import pilaster
from parts.rooms import cell, one_room, pane
from parts.windows import Window
from shop.solids import beam, box, plate, sweep

from .lm_houses2_arched import raised
from .lm_houses2_openings import sticks
from .lm_houses2_rich import MAHOGANY, TRIM

HALF, LEAF, POST, HEAD, SPRING, RISE = 1.24, .56, .72, 2.22, 2.34, .62        # the opening, a leaf, the post beside it, the top of the leaves, where the fan begins, its height
GLASS = ("#8a5a1c", "#1f5a48", "#223f74", "#7a2420", "#8f6a2a", "#2c6a70")     # old coloured glass with the light behind you


class Grand(Window):
    """The whole of it is 3.2 wide and 3.4 high."""

    def __init__(self, room="glow", **how):
        super().__init__(2 * HALF, SPRING + RISE, trim=TRIM, room=room, wide=.38, deep=.16, **how)

    def hole(self, x, z):
        return x - HALF - .1, z, x + HALF + .1, z + SPRING + RISE + .1

    def draw(self, m):
        self.place, self.tone = cell(m, self.room), 1.
        self._surround(m)
        self._frame(m)
        for s in (-1, 1):
            self._side_light(m, s)
        with one_room(m, (-LEAF, 0, LEAF, HEAD)):           # one hall behind both leaves, not the same lamp twice
            for s in (-1, 1):
                with m.at(s * (LEAF - .003), .05, .02, mirror=s > 0):
                    _leaf(m, LEAF - .006, HEAD - .024, self.place, self.tone, (LEAF + s * LEAF, 0, LEAF - s * LEAF, HEAD + .1))
        box(m, "varnish", (-.02, .038, .02), (.02, .06, HEAD), bevel=.005, hide="fbt", tint=MAHOGANY)
        _fan(m)

    def arch(self, by=0., n=18):
        """The head of the opening from its right end over to its left one, moved out by so much."""
        a = np.linspace(0, math.pi, n + 1)
        return np.stack([(HALF + by) * np.cos(a), SPRING + (RISE + by) * np.sin(a)], -1)

    def _surround(self, m):
        """A flat face as tall as the door, fluted columns on it, a moulding round the fan, and a ledge on top."""
        inner = np.concatenate([[(-HALF, 0)], self.arch()[::-1], [(HALF, 0)]])
        plate(m, "gloss", np.concatenate([inner, [(1.66, 0), (1.66, 3.16), (-1.66, 3.16), (-1.66, 0)]]), .05, y=-.05, limit=30, tint=TRIM)
        m.quads("gloss", [[(a[0], 0, a[1]), (a[0], .2, a[1]), (b[0], .2, b[1]), (b[0], 0, b[1])] for a, b in zip(inner, inner[1:])], tint=TRIM)
        ring = [(0, 0), (.13, 0), (.13, .05), (.1, .05), (.085, .034), (.03, .034), (.02, .02), (0, .02)]
        sweep(m, "gloss", ring, np.insert(self.arch(), 1, -.049, 1), up=(0, -1, 0), smooth=True, limit=40, tint=TRIM)
        for s in (-1, 1):
            pilaster(m, s * 1.45, 0, 3.02, .27, .05, flutes=5, tint=TRIM, stuff="gloss", y=-.05)
        console(m, 0, SPRING + RISE + .2, .19, .36, .15, y=-.05, leaf=True, stuff="gloss", tint=TRIM)
        cornice(m, (-1.66, 1.66), 3.02, .32, .22, face=.05, stuff="gloss", tint=TRIM, age=0)

    def _frame(self, m):
        box(m, "gloss", (-HALF, .0, HEAD), (HALF, .15, SPRING), bevel=.012, hide="flr", tint=TRIM)
        box(m, "stone", (-HALF, -.07, -.06), (HALF, .2, .018), bevel=.012, hide="bf", tint="#d9d6cc")
        for s in (-1, 1):
            x0, x1 = sorted((s * LEAF, s * POST))
            box(m, "gloss", (x0, .01, .018), (x1, .15, HEAD), bevel=.008, hide="fbt", tint=TRIM)
            box(m, "gloss", (x0 + .03, -.006, .2), (x1 - .03, .01, HEAD - .1), bevel=.005, hide="f", tint=TRIM)

    def _side_light(self, m, s):
        """A panel below, leaded glass above it."""
        x0, x1 = sorted((s * POST, s * HALF))
        a, b, c, d = x0 + .05, .82, x1 - .05, HEAD - .07
        sticks(m, [(x0, .018, a, HEAD, .05, .1), (c, .018, x1, HEAD, .05, .1), (a, .018, c, b, .05, .1), (a, d, c, HEAD, .05, .1)], TRIM)
        raised(m, corners_of(a + .03, .2, c - .03, .7), .05, TRIM)
        m.quads("iron", [[(a, .098, b), (c, .098, b), (c, .098, d), (a, .098, d)]], tint="charcoal")
        ramparts.leaded(m, a, b, c, d, .09, .105, .16)


def corners_of(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _leaf(m, w, h, room, tone, frame):
    """A mahogany leaf, its hinge at 0: a sheet of bevelled glass with a round head over two raised panels, a brass plate at its foot. frame: where the
    whole opening lies, in the leaf's own frame, for the picture of the hall."""
    s, look = .085, dict(tint=MAHOGANY, vary=.02)
    a = np.linspace(0, math.pi, 9)
    mid, r, top = w / 2, w / 2 - s, h - .13
    glass = np.concatenate([[(s, .86), (w - s, .86)], np.stack([mid + r * np.cos(a), top - r + r * np.sin(a)], -1)])
    plate(m, "varnish", corners_of(0, 0, w, h), .046, [glass], limit=40, **look)
    for z0, z1 in ((.24, .46), (.52, .78)):
        raised(m, corners_of(s, z0, w - s, z1), 0, MAHOGANY)
    pane(m, room, s - .01, .85, w - s + .01, top + .01, frame, .03, tone)
    box(m, "brass", (.03, -.004, .025), (w - .03, 0, .19), bevel=.002, hide="f", tint="gold")
    doors.handle(m, w - .045, .98, "brass")


def _fan(m, rings=(.22, .5, .78, .97), rays=11):
    """Coloured glass between leads that spread like the ribs of a fan, over the dark of the hall."""
    at = lambda t, a: (HALF * t * math.cos(a), SPRING + RISE * t * math.sin(a))
    _half_moon(m, "iron", [at(.995, a) for a in np.linspace(0, math.pi, 19)], .098, "charcoal")
    for i, (t0, t1) in enumerate(zip(rings, rings[1:])):
        _panes(m, at, i, t0, t1, rays)
    _half_moon(m, "leaded", [at(rings[0] - .02, a) for a in np.linspace(0, math.pi, 9)], .088, GLASS[0])
    line = [at(1., a) for a in np.linspace(0, math.pi, 19)]
    sweep(m, "gloss", [(-.045, 0), (.004, 0), (.004, .05), (-.045, .05)], [(x, .1, z) for x, z in line], up=(0, -1, 0), smooth=True, tint=TRIM)
    for a in np.linspace(0, math.pi, 5)[1:-1]:
        p, q = at(.2, a), at(.96, a)
        beam(m, "gloss", (p[0], .075, p[1]), (q[0], .075, q[1]), .03, .03, up=(0, -1, 0), bevel=0, tint=TRIM)


def _half_moon(m, stuff, line, y, tint):
    m.put(stuff, [(x, y, z) for x, z in line], [(0, k, k + 1) for k in range(1, len(line) - 1)], np.tile((0., -1, 0), (len(line), 1)), line, tint=tint)


def _panes(m, at, ring, t0, t1, rays):
    """One ring of the fan, in colours that are the same on both sides."""
    step, gap = math.pi / rays, .012 / t0
    for k in range(rays):
        a0, a1 = k * step, (k + 1) * step
        q = [at(t0 + .014, a0 + gap), at(t1 - .014, a0 + gap * t0 / t1), at(t1 - .014, a1 - gap * t0 / t1), at(t0 + .014, a1 - gap)]
        m.quads("leaded", [[(x, .088, z) for x, z in q]], tint=GLASS[(ring * 2 + min(k, rays - 1 - k)) % len(GLASS)], vary=.12)
