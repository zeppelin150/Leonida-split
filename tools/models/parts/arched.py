"""Openings with a round, flat or pointed head: windows, French doors, a front door under its fanlight, and shutters whose heads are half an arch each. Besides them
front doors with lights beside and over them, and glazed leaves that stand open and are seen from both sides.

Used like any window: hole(x, z) for the wall, then draw(m) about the middle of the opening's foot, x along, z up, outside is -y.
"""
import math
from copy import copy
from types import SimpleNamespace

import numpy as np

from shop.mesh import unit
from shop.outline import grow, oblong
from shop.solids import beam, box, plate, sweep

from .arcades import keystone
from .doors import LEAVES, PLAIN, Arch, behind_mesh, handle, spandrels
from .masonry import brickhead
from .mouldings import blocks
from .rooms import glimpse
from .walls import reveals
from .wear import stain
from .windows import LAP, Window, around, darker, leaf, plain_leaf

RISE = dict(round=.5, flat=.14, pointed=.866)                        # how high a head climbs, as a share of its width, if nothing else is said


def bow(w, rise, head="round", by=0., n=12):
    """The curve of an arch w wide, moved outwards by so much: (x, height over the spring) from its right end over the crown to its left one."""
    r, t = w / 2 + by, np.linspace(0, 1, n + 1)
    if head == "round":
        return np.stack([r * np.cos(np.pi * t), (rise + by) * np.sin(np.pi * t)], -1)
    if head == "flat":                                                # a piece of a large circle
        big = (w * w / 4 + rise * rise) / (2 * rise)
        a = math.asin(r / (big + by)) * (1 - 2 * t)
        return np.stack([(big + by) * np.sin(a), (big + by) * np.cos(a) - big + rise], -1)
    off = max(0., (rise * rise - w * w / 4) / w)                      # two pieces, the middle of each on the other side
    a = np.linspace(0, math.acos(off / (r + off)), n // 2 + 1)
    half = np.stack([(r + off) * np.cos(a) - off, (r + off) * np.sin(a)], -1)
    return np.concatenate([half, half[-2::-1] * (-1, 1)])


class Arched(Arch):
    """An opening under an arch. 400 triangles, plain 200, a pair of louvred shutters 500 more, plain 430; a door of two leaves 1,290, plain 430.

    kind: sash; french, two glazed leaves down to the floor and a light over them; door, leaves of any of Door's styles under a fanlight, with glass beside them if
    side says how wide; light, fixed glass; blind, closed behind its shutters; open, a way through with nothing in it.
    head: round, flat (the low curve over brick windows) or pointed; rise is how high it climbs. Below the curve, h - rise, there has to be room for a door's leaves.
    wall: what the wall is made of, as (stuff, tint), for the corners beside the arch. In a wall of boards or bricks give None and take the list holes(x, z) out of
    it instead of hole(x, z); the casing covers the steps in it if it is .15 or wider.
    case: band (raised render), wood (boards with a ledge), line (a thin painted moulding), brick (standing bricks, for walls laid with masonry.bricks), None.
    key adds a keystone. panes: how a sash or a leaf is divided, across and up. foot: how high the solid part of a French door is. rays: the bars of a fanlight.
    shutters: None, louvre, board, in the paint shade. ajar opens the leaves of french and door by so many degrees; then, or for a house that one can walk into, say
    through=True. The wall of the room belongs deep behind the outer one, and inner is what that is made of. steps: how many pieces the curve has, an even number.
    """
    glass = Window.glass

    def __init__(self, w=1., h=2.1, kind="sash", head="round", rise=None, wall=("stucco", "white"), case="band", wide=.13, key=False, trim="white", sash=None, panes=(2, 2), foot=.3, rays=None,
                 shutters=None, shade="teal", pitch=.055, style="panel", tint="teal", leaves=2, side=0., knob="brass", ajar=0., deep=.14, room="home", through=False, age=.3, extra=None, plain=False, inner=None, steps=None):
        self.head, self.rise = head, RISE[head] * w if rise is None else rise
        super().__init__(w, h, h - self.rise, *(wall or ("stucco", "white")), deep, steps=steps or dict(flat=6).get(head, 12) - (2 if head == "flat" else 4) * plain)
        self.kind, self.wall, self.case, self.wide, self.key, self.trim, self.sash, self.panes, self.foot = kind, wall, case, wide, key, trim, sash or trim, panes, foot
        self.rays, self.shutters, self.shade, self.pitch = (5 if kind == "door" else 1) if rays is None else rays, shutters, shade, pitch
        self.style, self.paint, self.leaves, self.side, self.knob, self.ajar = style, tint, leaves, side, knob, ajar
        self.room, self.through, self.age, self.extra, self.plain, self.inner = room, through, age, extra, plain, inner or wall

    def line(self, grow=0.):
        return bow(self.w, self.rise, self.head, grow, self.steps) + (0, self.spring)

    def edge(self, by=0.):
        """Its outline moved out by so much, from the right foot over the head to the left foot."""
        side = self.w / 2 + by
        return np.concatenate([[(side, 0)], self.line(by), [(-side, 0)]]) if self.spring > .01 else self.line(by)

    def hole(self, x, z):
        """What to leave out of the wall: a hair less than the opening, or light comes in where the wall meets its corners; but all where one walks through and sees the hair's back."""
        hair = 0 if self.through else .003
        return x - self.w / 2 + hair, z, x + self.w / 2 - hair, z + self.h - hair * 4 / 3

    def holes(self, x, z):
        """What a wall of boards or bricks leaves out: the opening up to the spring, then steps whose corners end under the casing."""
        near, far = (self.line(by)[:self.steps // 2 + 1].T for by in (0., self.wide - .025))
        half, low, out = self.w / 2, self.spring, [(x - self.w / 2, z, x + self.w / 2, z + self.spring)]
        while low < self.h - .005:
            high = min(float(np.interp(-half, -far[0], far[1])), self.h)
            high = high if high > low + .02 else self.h
            out.append((x - half, z + low, x + half, z + high))
            half, low = float(np.interp(high, near[1], near[0])), high
        return out

    def draw(self, m):
        self.place, self.tone = None if self.through else glimpse(m, self.room, self.w, self.h), m.rnd(.75, 1.)
        if self.wall:
            spandrels(m, self, back=False)
        if self.wall and self.through:
            other = copy(self)
            other.stuff, other.tint = self.inner
            with m.at(0, self.deep, 0, turn=180):
                spandrels(m, other, back=False)
        _round(m, self)
        KINDS[self.kind](m, self)
        _foot(m, self)
        if self.key:
            keystone(m, 0, self.h, self.w * .17, self.wide + .1, .06, self.trim)
        if self.shutters and self.kind != "blind":
            shutters(m, self)
        if self.extra:
            self.extra(m, self)


def follow(m, u, section, tint, stuff="gloss", **look):
    """A moulding up one side of an opening u, round its head and down the other. section lists (how far out from the opening's edge, how deep in the wall) from the
    inside outwards, and every step of it is a flat face."""
    ring, slide, long = u.edge(), m.dice.uniform(0, 5, 2), 0.
    way = np.gradient(ring, axis=0)
    out = unit(np.stack([way[:, 1], -way[:, 0]], -1))
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    for (g0, y0), (g1, y1) in zip(section, section[1:]):
        step = math.hypot(g1 - g0, y1 - y0)
        n = np.insert(out * (y1 - y0) / step, 1, (g0 - g1) / step, 1)
        net = np.array([np.insert(u.edge(g), 1, y, 1) for g, y in ((g1, y1), (g0, y0))])
        m.grid(stuff, net, np.stack([n, n]), np.array([[(r, v) for r in run] for v in (long + step, long)]) + slide, tint=tint, **look)
        long += step


# round it -----------------------------------------------------------------------------------------------------------

def _far(u):
    """How far the sides of an opening reach: to the wall of the room behind it, or if there is none a little beyond the glass."""
    return u.deep + (0 if u.through else .02)


def _round(m, u):
    """The sides of the opening, and the casing."""
    deep, w = _far(u), u.wide
    if u.case in (None, "brick"):
        follow(m, u, [(0, deep), (0, 0)], *((u.tint, u.stuff) if u.case is None else (None, "oldbrick")))
        return brickhead(m, u, plain=u.plain) if u.case else None
    lines = dict(band=[(0, -.028), (.011, -.038), (w - .011, -.038), (w, -.028), (w, .004)], wood=[(0, -.034), (w - .045, -.034), (w - .045, -.052), (w, -.052), (w, .004)],
                 line=[(0, -.018), (.055, -.018), (.055, .004)])
    line = [(0, -.034), (w, -.034), (w, .004)] if u.plain and u.case != "line" else lines[u.case]
    return follow(m, u, [(0, deep), *line], u.trim, "stucco" if u.case == "band" else "gloss")


def _foot(m, u):
    """A sill with the streaks under its ends, or the threshold of a door."""
    half, wood = u.w / 2, u.case in ("wood", "line")
    if u.kind in ("french", "door", "open"):
        box(m, "dock" if wood else "stone", (-half - .04, -.07, -.04), (half + .04, u.deep + .02, .016), bevel=0 if u.plain else .008, hide="b")
        return
    _sill(m, u, half, half + (u.wide if u.case in ("band", "wood") else .06) + .035, "gloss" if wood else "stucco")


def _sill(m, u, half, far, stuff):
    """In one piece as far as the glass, or where one sees through as far as the inner wall."""
    box(m, stuff, (-far, -.085, -.085), (far, .004 if u.through else u.deep + .02, 0), bevel=0 if u.plain else .01, hide="f", tint=u.trim)
    if u.through:
        m.quads(stuff, [[(-half, 0, .001), (half, 0, .001), (half, u.deep, 0), (-half, u.deep, 0)]], tint=u.trim)
    for s in (-1, 1):
        if m.chance(u.age):
            stain(m, "drip", s * (far - .05), -.085, .16, m.rnd(.4, .9), .5 * u.age)


# what stands in it --------------------------------------------------------------------------------------------------

def _frame(m, u, y, wide=.045, deep=.08):
    """The fixed frame, its face at y, and its back where one gets behind it."""
    follow(m, u, [(.004, y + deep)] * bool(u.through) + [(-wide, y + deep), (-wide, y), (.004, y)], u.sash)


def _transom(m, u, z, y, high=.06, deep=.075):
    """A level bar from side to side, a little proud of the frame."""
    beam(m, "gloss", (-u.w / 2, y + deep / 2 - .002, z), (u.w / 2, y + deep / 2 - .002, z), high, deep, up=(0, -1, 0), bevel=0 if u.plain else .004, cut=3., end="none", hide="" if u.through else "b", tint=u.sash)


def _bars(m, u, low, y, rows, inset=.04):
    """Glazing bars from low up into the arch: as many upright ones as the panes ask for, and rows level ones, the last of them where the curve starts."""
    line, back = u.line(-inset)[::-1], "f" * bool(u.through)
    a, r = .011, u.w / 2 - inset
    x = np.linspace(-r, r, u.panes[0] + 1)[1:-1]
    if len(x):
        blocks(m, "gloss", [(v - a, y, low) for v in x], [(v + a, y + .026, np.interp(v, *line.T)) for v in x], "klr" + back, u.sash, .02, grain=True)
    z = np.linspace(low, u.spring, rows + 1)[1:] if u.spring > low + .1 else ()
    if len(z):
        blocks(m, "gloss", [(-r, y + .002, v - a) for v in z], [(r, y + .024, v + a) for v in z], "ktb" + back, u.sash, .02, grain=True)


def _leaf(m, u, x0, z0, x1, z1, y, panes, stile=.05, foot=.07, back=False):
    """One glazed leaf: windows.leaf, or for a plain one the same with square edges. It has a back where one sees through it, or when told."""
    back = bool(back or u.through)
    if not u.plain:
        return leaf(m, u, x0, z0, x1, z1, y, panes, stile, stile, foot, back=back)
    a, b, c, d, far = x0 + stile, z0 + foot, x1 - stile, z1 - stile, "f" * back
    blocks(m, "gloss", [(x0, y, z0), (c, y, z0)], [(a, y + .034, z1), (x1, y + .034, z1)], "klrt" + far + "b" * (z0 > .05), u.sash, .02, grain=True)
    blocks(m, "gloss", [(a, y, z0), (a, y, d)], [(c, y + .034, b), (c, y + .034, z1)], "ktb" + far, u.sash, .02, grain=True)
    x, z = np.linspace(a, c, panes[0] + 1)[1:-1], np.linspace(b, d, panes[1] + 1)[1:-1]
    lo, hi = [(v - .01, y + .006, b) for v in x] + [(a, y + .008, v - .01) for v in z], [(v + .01, y + .03, d) for v in x] + [(c, y + .03, v + .01) for v in z]
    if lo:
        blocks(m, "gloss", lo, hi, "klrtb" + far, u.sash, .02, grain=True)
    return u.glass(m, a, b, c, d, y + .022)


def _sashes(m, u):
    """Two sashes, the upper one rounded to the arch. Now and then the lower one is up."""
    half, mid, y = u.w / 2 - .042, u.h * .47, .045
    lift = m.rnd(.08, .3) if m.chance(.15) else 0.
    _frame(m, u, y, .042, .1)
    u.glass(m, -half, mid, half, u.h, y + .03)
    _bars(m, u, mid, y + .004, max(1, round((u.spring - mid) * u.panes[1] / mid)) if u.panes[1] > 1 else 0)
    _transom(m, u, mid, y, .05, .034)
    _leaf(m, u, -half, lift, half, mid + .02 + lift, y + .037, u.panes)
    if lift:
        u.glass(m, -half, 0, half, lift + .02, y + .066)               # up into the foot of the lifted leaf


def _light(m, u):
    """Glass that doesn't open: bars like a window's, or from a half hub like a fan's if there are more rays than one."""
    y, low = .05, u.spring if u.rays > 1 else 0.
    _frame(m, u, y)
    u.glass(m, -u.w / 2 + .04, 0, u.w / 2 - .04, u.h, y + .03)
    if u.rays > 1:
        _rays(m, u, y + .004)
    if low > .05:
        _transom(m, u, low, y, .05, .034)
    beam(m, "gloss", (-u.w / 2, y + .018, .025), (u.w / 2, y + .018, .025), .05, .04, up=(0, -1, 0), bevel=0, cut=3., end="none", hide="b", tint=u.sash)
    if u.rays < 2:
        _bars(m, u, 0., y + .004, u.panes[1] if u.panes[1] > 1 else 0)


def _rays(m, u, y, hub=.3):
    """Bars from a half hub out to the arch, like the ribs of a fan; a single one is an upright."""
    line = u.line(-.03) - (0, u.spring)
    angle, far = np.arctan2(line[:, 1], line[:, 0]), np.linalg.norm(line, axis=1)
    at = lambda share, t: np.array([math.cos(t) * share, 0, math.sin(t) * share]) + (0, y + .014, u.spring)
    look = dict(up=(0, -1, 0), bevel=0, cut=3., end="none", hide="" if u.through else "b", tint=u.sash)
    for t in np.linspace(0, np.pi, u.rays + 2)[1:-1]:
        reach = float(np.interp(t, angle, far))
        beam(m, "gloss", at(reach * hub * (u.rays > 1), t), at(reach, t), .022, .028, **look)
    if u.rays > 1:
        ring = [at(float(np.interp(t, angle, far)) * hub, t) for t in np.linspace(0, np.pi, 5 if u.plain else 9)]
        sweep(m, "gloss", oblong(.024, .034), ring, up=(0, -1, 0), smooth=True, caps=False, tint=u.sash)


def fanlight(m, u, y):
    """The glass in the head of an arch over a door, with the bar it stands on."""
    _transom(m, u, u.spring, y)
    u.glass(m, -u.w / 2 + .03, u.spring, u.w / 2 - .03, u.h, y + .04)
    if u.rays:
        _rays(m, u, y + .01)


def _french(m, u):
    """Two glazed leaves with a raised panel in their feet."""
    half, high, y = u.w / 2 - .045, u.spring - .05, .062
    _frame(m, u, .05), fanlight(m, u, .05)
    for s in (-1, 1):
        at = 0 if u.ajar else s * half                                # shut, the two show one room between them; open, each turns on its hinge
        a, b = sorted((at, at - s * (half - .003)))
        with m.at(0 if at else s * half, y, .018, turn=-s * u.ajar):
            _leaf(m, u, a, 0, b, high, 0, u.panes, .06, u.foot, bool(u.ajar))
            if u.foot > .2:
                raised(m, [(a + .07, .06), (b - .07, .06), (b - .07, u.foot - .05), (a + .07, u.foot - .05)], 0, u.sash)
    if not u.ajar:
        _strip(m, y, high, u.sash, u.through)
        with m.at(-.03, y, 0):
            handle(m, 0, 1., u.knob, u.plain)


def _strip(m, y, high, tint, back=False):
    """What covers the crack between two leaves."""
    box(m, "gloss", (-.016, y - .012, .02), (.016, y + .004, high + .016), bevel=0, hide="bt" if back else "fbt", tint=tint)


def _doors(m, u):
    """One or two leaves of a Door's style, and beside them narrow glass."""
    half, high, y = u.w / 2 - .045, u.spring - .05, .05
    _frame(m, u, y), fanlight(m, u, y)
    door = half - (u.side + .05 if u.side else 0)
    span = door if u.leaves == 2 else 2 * door
    for s in (-1, 1)[:u.leaves]:
        with m.at(s * door, y + .034, .018, turn=-s * u.ajar, mirror=s > 0):
            _door_leaf(m, u, span - .003 * (u.leaves == 2), high)
    for s in (-1, 1) if u.side else ():
        _sidelight(m, u, s, door, half, high, y)
    behind_mesh(m, u, u.style, door + .02, high + .1)
    if u.leaves == 2 and not u.ajar:
        _strip(m, y + .01, high, u.paint, u.through)


def _door_leaf(m, u, w, h):
    look = SimpleNamespace(tint=u.paint, sash=u.paint, through=u.through, ajar=u.ajar, place=u.place, tone=u.tone)
    (PLAIN if u.plain else LEAVES)[u.style](m, look, w, h)
    handle(m, w - .067, 1., u.knob, u.plain)


def _sidelight(m, u, s, x0, x1, high, y):
    """The post beside a door and the glass beyond it."""
    beam(m, "gloss", (s * (x0 + .026), y + .037, 0), (s * (x0 + .026), y + .037, high + .03), .048, .074, up=(0, -1, 0), bevel=0 if u.plain else .004, cut=3., end="none", hide="" if u.through else "b", tint=u.sash)
    a, b = sorted((s * (x0 + .05), s * x1))
    _leaf(m, u, a, .018, b, high + .018, y + .012, (1, 3), .035, .55, u.through)
    raised(m, [(a + .05, .09), (b - .05, .09), (b - .05, .5), (a + .05, .5)], y + .012, u.sash)


def _blind(m, u):
    """Its shutters closed, meeting in the middle, and the dark behind the cracks."""
    a = u.w / 2
    m.quads("dark", [[(-a, .05, 0), (a, .05, 0), (a, .05, u.h), (-a, .05, u.h)]], tint="charcoal")
    for s in (-1, 1):
        with m.at(s * u.w / 2, .04, .004, mirror=s > 0):
            half_leaf(m, u.w / 2 - .003, u.spring, u.h - .01, u.shade, u.shutters or "louvre", u.head, u.pitch, u.plain)


KINDS = dict(sash=_sashes, french=_french, door=_doors, light=_light, blind=_blind, open=lambda m, u: None)


def raised(m, outline, y, tint, high=.01, slope=.022, stuff="gloss"):
    """A raised panel on a board whose face is at y: its edges slope up to a flat middle. 10 triangles with four corners."""
    low = np.asarray(outline, float)
    if (side := np.ptp(low, 0).min()) < .03:                           # a strip too narrow for a panel
        return
    a, b = (np.insert(p, 1, h, 1) for p, h in ((low, y - .0008), (grow(low, -min(slope, .3 * side)), y - high)))
    m.quads(stuff, [[a[k], a[k - len(a) + 1], b[k - len(a) + 1], b[k]] for k in range(len(a))], tint=tint)
    m.put(stuff, b, [(0, k, k + 1) for k in range(1, len(b) - 1)], np.tile((0., -1, 0), (len(b), 1)), b[:, ::2], tint=tint)


# shutters -----------------------------------------------------------------------------------------------------------

def shutters(m, u):
    """A pair folded back against the wall, their tall edges outwards, on strap hinges. Now and then one has come a little way off it again."""
    gap = u.wide - .01 if u.case in ("band", "wood") else .06
    for s in (-1, 1):
        open_ = m.rnd(2, 8) + (m.rnd(8, 25) if m.chance(.12) else 0)
        with m.at(s * (u.w / 2 + gap), -.045, .01, turn=-s * open_, lean=m.dice.normal(0, .2), mirror=s < 0):
            half_leaf(m, u.w / 2 - .003, u.spring, u.h - .01, u.shade, u.shutters, u.head, u.pitch, u.plain)
            high = u.h * .5 if u.spring < .3 else u.spring
            blocks(m, "iron", [(-.03, -.041, high * t - .02) for t in (.14, .86)], [(.17, -.03, high * t + .02) for t in (.14, .86)], "klrtb", "black", 0)


def half_leaf(m, w, spring, h, tint="teal", kind="louvre", head="round", pitch=.055, plain=False):
    """A shutter whose head is half an arch: hinged at x = 0, where its side is spring high, its tall edge at w is h high. Louvred 250 triangles, plain 200; kind board,
    with raised panels, 75. Its back is a flat sheet."""
    n, s = 6 if plain else 12, .055
    outer, inner = (bow(2 * w, h - spring, head, by, n)[n // 2:][::-1] + (w, spring) for by in (0., -s))
    if kind == "board":
        return _solid(m, w, outer, inner, tint)
    lap, mid = 0 if plain else LAP, h * .47
    _skeleton(m, w, h, outer, inner, s, mid, tint, lap)
    for z0, z1 in ((.11, mid - .0375), (mid + .0375, h - s)):
        _slats(m, w - s + lap, inner - (lap, 0), z0, z1, tint, pitch)
    for ring, y, way, tone in ((outer, 0., 1, .8), (inner, -.0015, -1, .42)):                  # a plain back, and the dark one sees between the slats
        ring = np.concatenate([[(w, 0), (ring[0, 0], 0)], ring])
        m.put("gloss", np.insert(ring, 1, y, 1), [(0, k, k + 1)[::way] for k in range(1, len(ring) - 1)], np.tile((0., way, 0), (len(ring), 1)), ring, tint=darker(tint, tone))
    return None


def _skeleton(m, w, h, outer, inner, s, mid, tint, lap, t=.034):
    """Stiles, two level rails and the curved head of a louvred leaf."""
    look = dict(up=(0, -1, 0), bevel=lap, hide="bs", cut=3., tint=tint, vary=.03)
    for x, z in ((s / 2, outer[0, 1]), (w - s / 2, float(np.interp(w - s, *inner.T)))):
        beam(m, "gloss", (x, -t / 2 + .0005, 0), (x, -t / 2 + .0005, z + LAP), s, t - .001, **look)
    for z, high in ((.055, .11), (mid, .075)):
        beam(m, "gloss", (s - lap, .0009 - t / 2, z), (w - s + lap, .0009 - t / 2, z), high, t - .0022, end="none", **look)          # back to the sheet that closes it
    plate(m, "gloss", np.concatenate([outer, inner[::-1]])[::-1], t, y=-t, back=False, limit=50, tint=tint, vary=.02)


def _slats(m, right, curve, z0, z1, tint, pitch, f=-.033, r=-.002, lip=.008):
    """Sloping slats up to right, cut off on the left where the curved head comes down. 4 triangles each, 6 where one looks up into them."""
    count, over = max(1, round((z1 - z0) / pitch)), (m.turned @ (0, 0, z1) + m.moved)[2] > 3.2
    z = z0 + (np.arange(count) + .5) * (z1 - z0) / count
    drop = .52 * pitch
    left = np.interp(z - drop + lip, curve[:, 1], curve[:, 0])        # where its front edge, the part one sees, meets the curve
    z, left = z[left < right - .02], left[left < right - .02]
    at = lambda x, y, up: np.stack([np.broadcast_to(x, z.shape), np.full(len(z), y), z + up], -1)
    strip = lambda p, q: np.stack([at(left, *p), at(right, *p), at(right, *q), at(left, *q)], 1)
    q = np.concatenate([strip((f, -drop), (f, lip - drop)), strip((f, lip - drop), (r, drop + lip))] + [strip((r, drop), (f, -drop))] * bool(over))
    m.quads("paint", q, q[..., (0, 2)] * (1, .6) + m.dice.uniform(0, 5, (len(q), 1, 2)), tint=tint, vary=.03)


def _solid(m, w, outer, inner, tint, t=.032):
    """A solid leaf with three raised panels, the uppermost under the curve."""
    plate(m, "gloss", np.concatenate([[(0, 0), (w, 0)], outer[::-1]]), t, y=-t, limit=40, tint=tint, vary=.03)
    s, mid = .07, outer[-1, 1] * .44
    for lo, hi in ((.1, .1 + (mid - .1) * .42), (.1 + (mid - .1) * .42 + .09, mid)):
        raised(m, [(s, lo), (w - s, lo), (w - s, hi), (s, hi)], -t, tint)
    top = inner[(inner[:, 0] < w - s - .01) & (inner[:, 0] >= s)]
    raised(m, np.concatenate([[(s, mid + .09), (w - s, mid + .09), (w - s, float(np.interp(w - s, *inner.T)))], top[::-1]]), -t, tint)


# square openings ----------------------------------------------------------------------------------------------------

def toplights(m, x0, x1, z0, z1, n=4, tint="white", y=0., deep=.034, wide=.04, u=None):
    """A row of small lights over an open door, seen from both sides. 36 triangles and 8 more for each light. u is the window they belong to, if they aren't clear glass."""
    bars_ = np.linspace(x0 + wide, x1 - wide, n + 1)[1:-1]
    blocks(m, "gloss", [(x0, y, z0), (x1 - wide, y, z0)], [(x0 + wide, y + deep, z1), (x1, y + deep, z1)], "klrftb", tint, .02, grain=True)
    blocks(m, "gloss", [(x0 + wide, y, z0), (x0 + wide, y, z1 - wide)], [(x1 - wide, y + deep, z0 + wide), (x1 - wide, y + deep, z1)], "kftb", tint, .02, grain=True)
    if n > 1:
        blocks(m, "gloss", [(x - .011, y + .004, z0 + wide) for x in bars_], [(x + .011, y + deep - .004, z1 - wide) for x in bars_], "klrf", tint, .02, grain=True)
    _clear(m, x0 + wide, z0 + wide, x1 - wide, z1 - wide, y + deep / 2) if u is None else u.glass(m, x0 + wide, z0 + wide, x1 - wide, z1 - wide, y + deep / 2)


def _clear(m, x0, z0, x1, z1, y):
    """Clear glass, to be seen from both sides."""
    q = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float)
    m.quads("glass", [q, q[::-1]], tint=(.55, .68, .68), fade=.28)


def open_leaf(m, w, h, panes=(2, 4), tint="white", kick=.23, stile=.07, deep=.036):
    """A glazed door leaf that stands open and is seen from both sides, its foot at 0, its hinge at x = 0. 90 triangles. kick is the solid part at its foot."""
    a, b, c, d = stile, max(kick, stile), w - stile, h - stile
    blocks(m, "gloss", [(0, 0, 0), (c, 0, 0)], [(a, deep, h), (w, deep, h)], "klrft", tint, .02, grain=True)
    blocks(m, "gloss", [(a, .001, 0), (a, .001, d)], [(c, deep - .001, b), (c, deep - .001, h)], "kftb", tint, .02, grain=True)
    x, z = np.linspace(a, c, panes[0] + 1)[1:-1], np.linspace(b, d, panes[1] + 1)[1:-1]
    lo = [(v - .01, .006, b) for v in x] + [(a, .007, v - .01) for v in z]
    if lo:
        blocks(m, "gloss", lo, [(v + .01, deep - .006, d) for v in x] + [(c, deep - .007, v + .01) for v in z], "klrftb", tint, .02, grain=True)
    _clear(m, a, b, c, d, deep / 2)
    for turn, x0, y in ((0, 0, 0), (180, w, deep)) if kick > .35 else ():
        with m.at(x0, y, 0, turn=turn):
            raised(m, [(a + .02, .09), (c - .02, .09), (c - .02, b - .06), (a + .02, b - .06)], .001, tint)


class Folding(Window):
    """A wide opening onto a porch or a terrace whose glazed leaves are folded back into the house, under a row of small lights. 470 triangles, 710 with four leaves,
    plain 310 and 530. One looks right through it, so give it a room.

    leaves: two, one on each side, or four, folded up in pairs. light is how high the lights over them are, 0 for none. open_ is how far they have swung, in degrees.
    The rest is as for a Window: trim, sash, case, wide, hood.
    """

    def __init__(self, w=1.7, h=2.7, leaves=2, light=.42, panes=(2, 4), kick=.23, open_=86., lights=4, **rest):
        super().__init__(w, h, **{"through": True, "panes": panes, "deep": .2, **rest})
        self.leaves, self.light, self.kick, self.open, self.lights = leaves, light, kick, open_, lights

    def draw(self, m):
        half, bar = self.w / 2, self.h - self.light - .06 * (self.light > 0)
        reveals(m, [(-half, 0, half, self.h)], _far(self), "gloss" if self.case == "wood" else "stucco", self.trim, sides="lrt")
        around(m, self, sill=False)
        box(m, "varnish" if self.case == "wood" else "stone", (-half - .03, -.06, -.05), (half + .03, self.deep + .04, .014), bevel=0 if self.plain else .008, hide="b")
        if self.light:
            beam(m, "gloss", (-half, .07, bar + .03), (half, .07, bar + .03), .07, .08, up=(0, -1, 0), bevel=0 if self.plain else .005, cut=3., end="none", tint=self.sash)
            toplights(m, -half, half, bar + .06, self.h, self.lights, self.sash, .05)
        wide = (self.w - .03) / self.leaves
        for s in (-1, 1):
            with m.at(s * (half - .006), .1, .016, turn=-s * self.open, mirror=s > 0):
                open_leaf(m, wide, bar - .03, self.panes, self.sash, self.kick)
                if self.leaves > 2:                                   # the second leaf comes back along the first, hinged to its face
                    with m.at(wide, 0, 0, turn=-(2 * self.open - 4), mirror=False), m.at(0, .002, 0):
                        open_leaf(m, wide, bar - .03, self.panes, self.sash, self.kick)
        if self.extra:
            self.extra(m, self)


class Entrance(Window):
    """A front door between two narrow windows, under a row of lights, all in one frame. 1,000 triangles, with two leaves 1,500, plain 360 and 480. Under an arch the
    same is Arched(kind="door", side=.35).

    door is how wide the door is, one leaf or, double, two, in one of Door's styles and the paint tint; kick is how high the panel under the side lights is. The rest is
    as for a Window.
    """

    def __init__(self, w=1.8, h=2.6, door=.95, style="panel", tint="teal", double=False, light=.38, kick=.7, lights=5, ajar=0., knob="brass", **rest):
        super().__init__(w, h, **rest)
        self.door, self.kind, self.tint, self.double, self.light, self.kick, self.lights, self.ajar, self.knob = min(door, w - .1), style, tint, double, light, kick, lights, ajar, knob

    def draw(self, m):
        half, bar, side = self.w / 2, self.h - self.light - .05 * (self.light > 0), self.door / 2
        reveals(m, [(-half, 0, half, self.h)], _far(self), "gloss" if self.case == "wood" else "stucco", self.trim, sides="lrt")
        around(m, self, sill=False)
        box(m, "dock" if self.case == "wood" else "stone", (-half - .04, -.07, -.04), (half + .04, self.deep + .02, .018), bevel=0 if self.plain else .008, hide="b")
        self.place, self.tone = None if self.through else glimpse(m, self.room, self.w, self.h), m.rnd(.75, 1.)
        look = dict(up=(0, -1, 0), bevel=0 if self.plain else .004, cut=3., end="none", hide="" if self.through else "b", tint=self.sash)
        if self.light:
            beam(m, "gloss", (-half, .065, bar + .025), (half, .065, bar + .025), .06, .08, **look)
            toplights(m, -half, half, bar + .05, self.h, self.lights, self.sash, .045, u=self)
        self._beside(m, side, half, bar, look)
        self._doors(m, side, bar)
        if self.extra:
            self.extra(m, self)

    def _beside(self, m, side, half, bar, look):
        """The posts of the door and the glass beyond them, or where there is no room for any, broader posts."""
        post = .05 if half - side > .17 else half - side
        for s in (-1, 1):
            beam(m, "gloss", (s * (side + post / 2), .064, 0), (s * (side + post / 2), .064, bar), post, .078, **look)
            if post != .05:
                continue
            a, b = sorted((s * (side + .05), s * half))
            (plain_leaf if self.plain else leaf)(m, self, a, .018, b, bar, .05, (1, 3), .035, .04, self.kick)
            raised(m, [(a + .05, .1), (b - .05, .1), (b - .05, self.kick - .05), (a + .05, self.kick - .05)], .05, self.sash)

    def _doors(self, m, side, high):
        """The door itself, one leaf or two, between its posts."""
        for s in (-1, 1)[:2 if self.double else 1]:
            span = side if self.double else 2 * side
            with m.at(s * side, .075, .02, turn=-s * self.ajar, mirror=s > 0):
                (PLAIN if self.plain else LEAVES)[self.kind](m, self, span - .003 * self.double, high - .025)
                handle(m, span - .07, 1., self.knob, self.plain)
        if self.double and not self.ajar:
            _strip(m, .05, high - .02, self.tint, self.through)
        behind_mesh(m, self, self.kind, side + .02, high + .03)
