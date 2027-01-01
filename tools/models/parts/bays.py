"""What stands out from a house's wall and what a house stands on: bay windows, and foundations with low arches or vents. Both are drawn in a wall's own frame, x along
it and outside towards -y, as m.along gives it."""
import math

import numpy as np

from shop.solids import floor, sweep

from . import roofs
from .doors import Arch
from .mouldings import blocks
from .porch import bracket
from .walls import battened, corner, render, reveals, siding
from .windows import Window, slats

OVER = .16          # how far a bay's roof stands out over its sides


def bay(m, x=0., wide=2.4, out=.62, cant=.5, foot=.75, top=3.05, sills=(1.15,), high=1.5, skin="boards", tint="white", trim="white", under="brackets", finish="seam",
        roof=None, rise=.55, age=.4, plain=False, **how):
    """A bay window: three sides of an old house's wall with windows in each, on two brackets and under a roof of its own. 2,400 triangles, plain 1,600, in render 1,600 and 900.

    wide and out are its size at the wall, cant how far its front corners are drawn in, 0 for a square one. foot is where it ends below, top where its roof begins;
    sills are the heights of its windows, two of them for two storeys. skin: boards, battens, or a stuff such as stucco. under: brackets, None, or (stuff, tint) for a
    bay that stands on the ground. finish is what its roof is covered with and roof the paint of that, as in roofs.cover, or finish is the roofs.Style of the house;
    None leaves it out, where the bay runs up under the eaves. how goes to its windows.
    The wall behind it needs a hole: bays.behind(x, wide, foot, top)."""
    ring = [(-wide / 2, 0), (cant - wide / 2, -out), (wide / 2 - cant, -out), (wide / 2, 0)]
    with m.at(x):
        for a, b in zip(ring, ring[1:]):
            with m.along(a, b):
                _side(m, math.dist(a, b), foot, top, sills, high, skin, dict(tint=tint, age=age), trim, dict(trim=trim, plain=plain, age=age, **how))
        floor(m, "paint", ring, foot, flip=True, tint=trim)
        lip = [(0, -.07), (.028, -.07), (.028, .0), (.012, .016), (0, .016)]
        sweep(m, "gloss", lip[:1] + lip[1:2] + [(.028, .016), (0, .016)] if plain else lip, [(*p, foot) for p in ring], ring_closed=False, limit=30, cut=3., tint=trim)
        _carry(m, ring, foot, under, trim)
        if finish:
            _small_roof(m, wide, out, cant, top, rise, _style(finish, roof, trim, plain))


def behind(x=0., wide=2.4, foot=.75, top=3.05):
    """The hole that a wall needs where a bay hides it."""
    return x - wide / 2 + .05, foot + .05, x + wide / 2 - .05, top - .02


def _side(m, long, foot, top, sills, high, skin, look, trim, window):
    """One side of a bay: its skin, its windows side by side, and a board up each edge."""
    count = max(1, round((long - .2) / 1.15))
    step = (long - .16) / count
    unit = Window(**{**dict(w=step - .2, h=high, wide=.075, hood=None), **window})
    spots = [(.08 + (k + .5) * step, z) for k in range(count) for z in sills]
    outline, holes = [(0, foot), (long, foot), (long, top), (0, top)], [unit.hole(*p) for p in spots]
    if skin in ("boards", "battens"):
        dict(boards=siding, battens=battened)[skin](m, outline, holes, **look)
        for at, side in ((0, 1), (long, -1)):
            corner(m, at, foot, top, .07, tint=trim, age=look["age"], side=side)
    else:
        render(m, outline, holes, stuff=skin, **look)
    for at, z in spots:
        with m.at(at, 0, z):
            unit.draw(m)


def _carry(m, ring, foot, under, trim):
    """What a bay rests on: two brackets, or a base down into the ground."""
    if under == "brackets":
        for a, b in (ring[1:3], ring[2:0:-1]):
            bracket(m, a[0] + .14 * np.sign(b[0] - a[0]), 0, foot - .02, (0, -1, 0), min(-a[1] * .8, .5), "scroll", trim)
    elif under:
        inner = [(x * .97, y * .95) for x, y in ring]
        for a, b in zip(inner, inner[1:]):
            with m.along(a, b):
                render(m, [(0, -.3), (math.dist(a, b), -.3), (math.dist(a, b), foot), (0, foot)], stuff=under[0], tint=under[1], age=.3)


def _style(finish, paint, trim, plain):
    """How a bay's roof is dressed: as its house is, or with a covering and a paint for it."""
    if not isinstance(finish, str):
        return finish
    return roofs.Style(finish, paint or dict(seam="silver", copper="silver", crimp="silver").get(finish), trim, plain=plain)


def _small_roof(m, wide, out, cant, top, rise, style):
    """Three slopes that lean against the wall, with a board along their eaves and a strip of lead where they meet it."""
    slant, slope, flip = math.hypot(cant, out), rise / (out + OVER), (-1, 1, 1)
    low, edge = top + .06 - slope * OVER, ((out + OVER) * cant - OVER * slant) / out
    back, front = np.array([(-wide / 2 - OVER * slant / out, 0, low), (edge - wide / 2, -out - OVER, low)])
    peak = np.array((min(0., slant - wide / 2), 0, low + rise))
    crest = [peak * flip, peak] if peak[0] else [peak]          # a narrow bay's front ends in a point
    planes = [[back, front, peak], [front, front * flip, *crest], [front * flip, back * flip, peak * flip]]
    for p in planes:
        style.lay(m, p)
    line = [back, front, front * flip, back * flip]
    roofs.eaves(m, line, .13, tint=style.trim, closed=False, **style.edge)
    floor(m, "paint", [p[:2] for p in line], low - .09, flip=True, tint=style.under)
    for p, left, right in ((1, *planes[:2]), (flip, *planes[1:])):
        roofs.cap(m, style.finish, front * p, peak * p, roofs.normal(left), roofs.normal(right), style.cap or style.tint, .1 if style.finish == "shake" else .07)
    foot = [back, *crest[::-1], back * flip]
    for a, b in zip(foot, foot[1:]):
        m.quads("seam", [[np.add(p, (0, -.03, z)) for p, z in ((a, -.03), (b, -.03), (b, .09), (a, .09))]], tint="#7f817b")


# what a house stands on -------------------------------------------------------------------------------------------

class Vent:
    """An opening in a foundation wall with the dark behind it. kind: arch, a low one with iron bars; louvre; grid, bars crossing. An arch is 80 triangles, the others 20 to 40.

    For a wall of your own take hole(x, z) for it and draw it in the wall's frame at the middle of its foot."""

    def __init__(self, kind="louvre", w=.5, h=.24, stuff="coral", tint=None, iron="charcoal", plain=False):
        self.kind, self.w, self.h, self.stuff, self.tint, self.iron, self.plain = kind, w, h, stuff, tint, iron, plain

    hole = Window.hole

    def draw(self, m):
        w, h, deep = self.w / 2, self.h, .2 if self.kind == "arch" else .09
        if self.kind == "arch":
            Arch(self.w, h, h * .52, self.stuff, self.tint, deep, steps=6 if self.plain else 10).draw(m)
            m.quads(self.stuff, [[(-w, 0, 0), (w, 0, 0), (w, deep, 0), (-w, deep, 0)]], tint=self.tint)
        else:
            reveals(m, [(-w, 0, w, h)], deep, self.stuff, self.tint)
        m.quads("dark", [[(-w, deep - .003, 0), (w, deep - .003, 0), (w, deep - .003, h), (-w, deep - .003, h)]], tint="black")
        if self.kind == "louvre":
            return slats(m, -w, w, .01, h - .01, self.iron, .05, .03, .045, stuff="iron", stop=deep)
        x = np.linspace(-w, w, max(3, round(self.w / (.3 if self.plain else .17))) + 1)[1:-1]
        up = h * .52 + h * .48 * np.sqrt(1 - (x / w) ** 2) + .01 if self.kind == "arch" else 0 * x + h
        self._bars(m, x, 0 * x, up)
        return self._cross(m, w, h) if self.kind == "grid" else None

    def _bars(self, m, x, low, high, y=.05, t=.008):
        blocks(m, "iron", np.stack([x - t, 0 * x + y, low], -1), np.stack([x + t, 0 * x + y + 2 * t, high], -1), "klr", self.iron)

    def _cross(self, m, w, h):
        z = np.linspace(0, h, max(2, round(h / .12)) + 1)[1:-1]
        blocks(m, "iron", np.stack([0 * z - w, 0 * z + .046, z - .008], -1), np.stack([0 * z + w, 0 * z + .062, z + .008], -1), "ktb", self.iron)


def foundation(m, path=((-4., 0.), (4., 0.)), high=.65, low=-.3, vents="arch", gap=2.6, size=None, stuff="coral", tint=None, cap="#cbc4b4", age=.5, closed=False, plain=False):
    """The low wall that a house stands on, with openings that keep its floor dry and the goats out. 60 triangles a metre with arches, 30 with vents.

    path: points with the outside on the right hand, so counter-clockwise round a house. high is the level of the floor, low how deep the wall goes into the ground.
    vents: arch, louvre, grid or None, one every gap metres in the middle of its share of a side; size (w, h) if not as usual. cap paints the course along the top."""
    line = np.array([(*p, 0.)[:2] for p in path], float)
    ring = np.concatenate([line, line[:1]]) if closed else line
    unit = Vent(vents, *(size or dict(arch=(1.2, high - .06)).get(vents, (.5, .24))), stuff=stuff, tint=tint, plain=plain)
    for a, b in zip(ring, ring[1:]):
        with m.along(a, b):
            _aired(m, math.dist(a, b), low, high, unit, gap if vents else 0, age)
    if cap:
        edge = [(-.02, high - .075), (.035, high - .075), (.035, high - .012), (.022, high + .002), (-.02, high + .002)]
        sweep(m, "concrete", edge, [(*p, 0.) for p in line], closed=closed, limit=30, cut=2.5, tint=cap)


def _aired(m, long, low, high, unit, gap, age):
    """One side of a foundation and its openings; a short side has none."""
    foot, count = -.06 if unit.kind == "arch" else high * .6 - unit.h / 2, max(1, round(long / gap)) if gap and long > unit.w + .5 else 0
    spots = [long * (k + .5) / count for k in range(count)]
    render(m, [(0, low), (long, low), (long, high), (0, high)], [unit.hole(x, foot) for x in spots], unit.tint, unit.stuff, age)
    for x in spots:
        with m.at(x, 0, foot):
            unit.draw(m)
