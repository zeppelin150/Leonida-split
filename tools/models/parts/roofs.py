"""Roofs. A covering is laid in a plane's own frame: x along the eave, y up the slope, z out of the roof.
gable, hip, shed and flat put up whole roofs about the middle of a building; cover lays any one plane. The sheets are in sheets.py, clay tiles in clay.py."""
import importlib
import math
from contextlib import contextmanager

import numpy as np

from shop import stuffs
from shop.colour import shade
from shop.mesh import unit
from shop.outline import area, grow, lines, span, upright          # noqa: F401
from shop.solids import beam, box, floor, lathe, sweep

from .clay import BARREL, COURSE, MORTAR, PITCH, barrels, bed, claytile, half_tile, head, rake          # noqa: F401  designs that lay tiles of their own look for some of them here
from .sheets import COARSE, LEAD, MILKY, Names, VERDIGRIS, beyond, copper, corrugated, crimp, facing, milky, notched, pieces, seam          # noqa: F401  so are these
from .walls import aside
from .wear import stain, weathered

stuffs.add("asphalt", "roof_shingle", 2., gain=1.1)          # sixteen courses of shingles, tinted
stuffs.add("felt", "concrete_old", 2.4, gain=1.1)            # roofing felt gone grey in the sun
stuffs.add("paleasphalt", "roof_shingle_pale", 2., gain=1.1) # the same nearly white


def cover(m, finish, corners, tint=None, **how):
    """Lays a covering on one plane. corners run counter-clockwise seen from outside, the eave first, left to right; its sides may bend inwards. finish: seam,
    copper, crimp, corrugated, milky, claytile, shingle, paleshingle (for white, sand and pale grey, which the dark picture under shingle turns to slate), tin,
    shake, patched, paletile, stepped, and for flat roofs tar, coated or membrane; tint and how go to the function of that name here, in sheets, clay, tin,
    roofs_more, roofs_small or tops. It is the covering alone, open at both sides and below: where no wall or hip closes a side, rim does."""
    if finish not in COVERS and finish in ELSEWHERE:
        _later(ELSEWHERE[finish])
    with laid(m, corners) as flat:
        if finish not in FLAT and notched(flat, int(finish in ROWS)):
            print(f"    ! a roof of {finish} about {np.ptp(flat, 0).round(2).tolist()} m has a notch in its {'top or foot' if finish in ROWS else 'side'} that gets covered: lay it in two parts")
        COVERS[finish](m, flat, tint, **how)


def _later(name):
    """One of the files that build on this one, fetched only when it is asked for."""
    return importlib.import_module("." + name, __package__)


def _one(corners):
    if np.ndim(corners[0]) > 1:
        raise ValueError("this is a list of slopes, and one is wanted: slopes[0], or one after the other")
    return np.asarray(corners, float)


@contextmanager
def laid(m, corners):
    """A plane's own frame, and its corners measured in it."""
    p = _one(corners)
    x, y = p[1] - p[0], p[-1] - p[0]
    ex, ey = unit(x), unit(np.cross(np.cross(x, y), x))
    with m.facing(p[0], x, y):
        yield np.stack([(p - p[0]) @ ex, (p - p[0]) @ ey], -1)


@contextmanager
def on(m, corners, x=0., back=1.):
    """The frame of what stands in a slope and looks out over its eave, such as a dormer: x metres from the middle of the eave and back metres in from it.
    Gives how steeply the slope rises: with roofs.on(m, slopes[0], 0, 1.2) as k: roofs_more.dormer(m, slope=k)."""
    p = _one(corners)
    n, way = normal(p), unit(p[1] - p[0])
    flat_ = math.hypot(n[0], n[1])
    at = (p[0] + p[1]) / 2 + way * x + np.array([-n[0], -n[1], flat_ ** 2 / n[2]]) / flat_ * back
    with m.at(*at, turn=math.degrees(math.atan2(way[1], way[0]))):
        yield flat_ / n[2]


def shingle(m, flat, tint=None, age=.4, step=.145, stuff="asphalt", plain=False):
    """Asphalt shingles, each course lapping the one below. plain: only every other course has an edge that stands out, at a quarter of the triangles."""
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    faces, lips, tones, high, long = [], [], [], step * (1 + plain), .9 * (1 + plain)
    for low in np.arange(y0, y1 - .02, high):
        top = min(low + high, y1)
        (a, b), (c, d) = (span(flat, y) or (0, 0) for y in (low + 1e-4, top - 1e-4))
        cuts = lines(0, 1, max(.02, long / max(b - a, .1)))
        for s, t in zip(cuts, cuts[1:]):
            p = [a + (b - a) * s, a + (b - a) * t, c + (d - c) * t, c + (d - c) * s]
            faces.append([(p[0], low, .012), (p[1], low, .012), (p[2], top, .001), (p[3], top, .001)])
            lips.append([(p[0], low, 0), (p[1], low, 0), (p[1], low, .012), (p[0], low, .012)])
            tones.append(weathered(m, tint, .05 + .06 * age))
    faces, lips, tone = np.array(faces), np.array(lips), np.repeat(np.array(tones), 4, 0)
    m.quads(stuff, faces, faces[..., :2] * (1, .125 / step) + (m.rnd(0, 5), .125 * round(m.rnd(0, 15))), tint=tone)
    m.quads(stuff, lips, lips[..., ::2], tint=tone * .6)


def tar(m, flat, tint=None, age=.5, stuff="felt"):
    """A flat roof's felt, with seams and stains. stuff: felt is old and grey, tar black, smooth painted. 2 triangles a square metre."""
    tint = tint or ("#8a867c" if stuff == "felt" else None)
    for part in pieces(flat):
        floor(m, stuff, part, 0, cut=1.5, tint=tint)
    _puddles(m, flat, .05 * age * 2)
    for y in np.arange(flat[:, 1].min() + .9, flat[:, 1].max() - .1, .95):
        for a, b in _level(flat, y):
            m.quads(stuff, [[(a, y, .0035), (b, y, .0035), (b, y + .06, .0035), (a, y + .06, .0035)]], tint=shade(tint, .55))


def membrane(m, flat, tint=None, age=.4):
    """The welded white skin of a modern flat roof. Its laps, patches and dried puddles are in the picture, 3 m square. tint: nothing for white, "#cfcdc6", or a sand."""
    for part in pieces(flat):
        floor(m, "membrane", part, 0, cut=1.5, tint=tint)
    _puddles(m, flat, .05 * age)


def _puddles(m, flat, much, off=.6):
    """Stains where water has stood. Those that would reach over the edge of a roof with slanting sides are left out."""
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    square = len(flat) == 4 and abs(area(flat) - (x1 - x0) * (y1 - y0)) < .01
    for _ in range(int((x1 - x0) * (y1 - y0) * much) + 1):
        kind, x, y, w, h = m.pick(("blot", "oil", "mud")), m.rnd(x0 + off, x1 - off), m.rnd(y0 + off, y1 - off), m.rnd(.8, 2.2), m.rnd(.8, 2.2)
        if square or all(any(a <= x - w / 2 and x + w / 2 <= b for a, b in _level(flat, at)) for at in (y - h / 2, y, y + h / 2)):
            stain(m, kind, x, y, w, h, .6, .0035, flat=True)
        else:
            m.chance(.5)          # as the stain would have asked, so that what comes after stays as it is


def _level(flat, y):
    """Where a level line runs inside an outline, as (from, to)."""
    p, q = flat, np.roll(flat, -1, 0)
    some = (p[:, 1] <= y) != (q[:, 1] <= y)
    x = np.sort(p[some, 0] + (y - p[some, 1]) * (q[some, 0] - p[some, 0]) / (q[some, 1] - p[some, 1]))
    return list(zip(x[::2], x[1::2]))


COVERS = Names(seam=seam, copper=copper, crimp=crimp, corrugated=corrugated, milky=milky, claytile=claytile, shingle=shingle, tar=tar,
              tin=lambda m, flat, tint=None, **how: _later("tin").shingles(m, flat, tint, **how),
              paleshingle=lambda m, flat, tint=None, **how: shingle(m, flat, tint, **{"stuff": "paleasphalt", **how}),
              coated=lambda m, flat, tint=None, age=.5: tar(m, flat, tint or "#cbc7ba", age, "smooth"), membrane=membrane)
ELSEWHERE = dict(shake="roofs_more", patched="roofs_more", paletile="tops", stepped="tops")
COVERS.more = tuple(ELSEWHERE)
ROWS, FLAT = ("shingle", "paleshingle", "shake", "tin", "stepped"), ("tar", "coated", "membrane")
CAPS = Names(shingle="asphalt", paleshingle="paleasphalt", shake="bare", milky="milky")     # what hips and ridges are covered with, where it isn't sheet metal
OWN = dict(copper=VERDIGRIS, milky=MILKY)        # what these are painted when nobody says


# edges --------------------------------------------------------------------------------------------------------

def cap(m, finish, a, b, left, right, tint=None, wide=.13, level=False, under=None):
    """Covers the line where two planes meet, from a up to or along to b. left and right are their outward normals. level: a strip over a hip is cut along
    the eave at its foot, where it otherwise ends square and stands out over the corner like two ears. under: True, or a paint, for waved sheets that one sees
    from below: a second strip there keeps the daylight out. 24 triangles; in shake 60 a metre, in paletile 50, in claytile 210."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, top, long = unit(b - a), unit(left + right), np.linalg.norm(b - a)
    if finish in ("claytile", "paletile"):
        return _clay_cap(m, a, b, left, right, tint, finish == "paletile")
    if finish == "tin":
        _bead(m, a, b, top, tint)
    if finish != "shake" or long < .5:
        return _fold(m, finish, a, b, left, right, tint or OWN.get(finish), wide, level, under)
    for y in np.arange(0, long - .12, .27):         # short pieces, each over the one below
        paint = tint or m.pick(("#c9bba8", "#b3a594", "#9d8f80"))
        _fold(m, finish, a + way * y + top * .016, a + way * min(y + .33, long), left, right, paint, wide + m.rnd(-.02, .01), level and not y)


def _clay_cap(m, a, b, left, right, tint, light):
    if light:
        return _later("tops").ridgetiles(m, a, b, tint, stop="both" if abs(b[2] - a[2]) < .1 else True)
    return barrels(m, a, b, unit(left + right), tint), bed(m, a, b, left), bed(m, a, b, right)


def _level_foot(down, way):
    """Which way the foot of a strip over a hip runs when it is cut along the eave. A ridge has none to be cut along."""
    return down - way * down[2] / way[2] if abs(way[2]) > .01 else down


def _fold(m, finish, a, b, left, right, tint, wide, level=False, under=None):
    """One strip bent over the line from a to b, closed along its edges and at its ends."""
    way, top, (stuff, look) = unit(b - a), unit(left + right), _stuff(finish, tint)
    for n in (left, right):
        down = np.cross(n, way) * np.sign(np.cross(n, way) @ (n - top * (n @ top)))
        lift = dict(seam=.036, copper=.036, shake=.048, patched=.041, corrugated=.047, milky=.045, stepped=.052).get(finish, .03)
        foot = _level_foot(down, way) if level else down
        p = [a + top * lift * 1.25, b + top * lift * 1.25, b + down * wide + n * lift, a + foot * wide + n * lift]
        ends = [([p[j], p[3 - j], p[3 - j] - n * (lift + sunk), c - top * sunk], out) for j, c, out, sunk in ((0, a, -way, .02 * level * (finish == "shake")), (1, b, way, 0))]
        edge = n * (.007 if under else lift)
        _liner(m, a, b, n, down, foot, wide, lift, shade(tint or "#a3a49e", .6) if under is True else under, (finish, stuff, tint))
        for q, out in [(p, n), ([p[3], p[2], p[2] - edge, p[3] - edge], down)] + ends:
            q = facing(q, out)
            m.quads(stuff, [q], [np.stack([(q - a) @ down, (q - a) @ way * .9], -1)] if "shingle" in finish else None, **look)


def _stuff(finish, tint):
    """What the strips over the edges of a finish are made of, and how they look."""
    look = {"tint": tint, "vary": .02, **dict(shake=dict(vary=.06), milky=dict(fade=.8)).get(finish, {})}
    return CAPS.get(finish, "duct" if finish == "corrugated" and tint is None else "seam"), look


def _liner(m, a, b, n, down, foot, wide, lift, tint, own):
    """What lies under a cap on one side of it: with a paint a whole strip, its edge turned up into the waves. Without one only what closes its foot, and both
    ends of a level one, for these may stand out past the roof."""
    low, up, (finish, stuff, paint) = [p - n * .012 for p in (a, b, b + down * (wide - .04), a + foot * (wide - .04))], n * (lift + .01), own
    for q, out in ((low, -n), ([low[3], low[2], low[2] + up, low[3] + up], down)) if tint else ():
        m.quads("paint", [facing(q, out)], tint=tint)
    if not tint and finish not in ("shake", "milky"):
        on = unit(b - a) * .08
        ends = ((a, foot * wide, on), (b, down * wide, -on))[:1 + (abs(on[2]) < .004)]
        m.quads(stuff, [facing([c, c + q, c + q + far, c + far], -n) for c, q, far in ends], tint=paint)


def _bead(m, a, b, top, tint):
    """The round rib along the cap of a stamped tin roof, 18 triangles."""
    sweep(m, "seam", [(.03, -.006), (.03, .036), (.016, .058), (-.016, .058), (-.03, .036), (-.03, -.006)], [a, b], up=top, limit=80, tint=tint, vary=.02)


TROUGH = np.array([(0, -.1), (.075, -.1), (.105, -.06), (.11, 0), (.1, 0), (.095, -.055), (.07, -.09), (.0, -.09)])          # a gutter: out from its board, and up


def fascia(m, a, b, high=.19, thick=.028, tint="white", gutter=None, stuff="gloss", drip="silver", plain=False):
    """A board along the eave, its top at the line a to b, which runs left to right seen from outside. drip is the strip of metal over it, None for none.
    Where several meet at corners, eaves draws them in one run. 28 triangles a metre, plain 6, a gutter 16 more."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    drop, out = np.array([0, 0, high / 2 + .004]), unit(np.cross(b - a, (0, 0, 1.)))
    light = dict(cut=6., hide="t") if plain else {}
    beam(m, stuff, a - drop, b - drop, thick, high, bevel=0 if plain else .004, tint=tint, vary=.03, **light)
    if gutter:
        line = np.array([a, b]) + out * thick / 2 - (0, 0, .03)
        sweep(m, "seam", TROUGH, line, limit=25, tint=gutter)
        with aside(m):
            beam(m, "seam", a + out * .01, b + out * .01, .03, .012, bevel=0, cut=9., tint=gutter)          # its flange, or one would look in over the board
            _stops(m, *line, gutter)
    elif drip:
        beam(m, "cement" if drip == MORTAR else "seam", a + out * .02, b + out * .02, .05, .012, bevel=0, tint=drip, **(dict(cut=6.) if plain else {}))


def _stops(m, a, b, tint, out=0., by=None):
    """The plates that close a gutter at both its ends, a little inside them. by: its next corners on the way, out how far its back lies from the line."""
    shape = (TROUGH[:4] + TROUGH[:3:-1]) / 2
    shape = np.concatenate([shape, [(0, 0)]]) + (out, 0)
    for end, near, s in zip((a, b), by if by is not None else (b, a), (-1, 1)):
        way = unit(end - near)
        p = end - way * .004 + shape[:, :1] * unit(np.cross(way * s, (0, 0, 1.))) + shape[:, 1:] * (0, 0, 1.)
        for face, n in ((1, way), (-1, -way)):
            m.put("seam", p + n * .0008, [(0, k, k + 1)[::-s * face] for k in range(1, 4)], np.repeat([n], 5, 0), shape, tint=tint)


def eaves(m, line, high=.19, thick=.028, tint="white", gutter=None, stuff="gloss", drip="silver", closed=True, plain=False):
    """The board along a whole eaves line in one run with mitred corners, and on it the gutter or the strip of metal: fascia leaves gaps where two meet.
    line: the corners of the roof's upper edge, counter-clockwise seen from above. closed goes round the whole house. 9 triangles a metre, 13 with a gutter, plain 4."""
    run = dict(closed=closed, cut=6. if plain else 2.5)
    half, foot = thick / 2, -high - .004
    board = [(-half, foot), (half, foot), (half, -.004), (-half, -.004)] if plain else [(-half, foot), (half - .004, foot), (half, foot + .004), (half, -.004), (-half, -.004)]
    sweep(m, stuff, board, line, tint=tint, vary=.03, **run)
    if gutter:
        ring = TROUGH[[0, 1, 2, 3, 4, 7]] if plain else TROUGH
        sweep(m, "seam", ring + (half, -.03), line, limit=25, tint=gutter, **run)
        with aside(m):
            sweep(m, "seam", [(-.005, -.006), (.025, -.006), (.025, .006), (-.005, .006)], line, tint=gutter, **run | dict(cut=9.))
            if not closed:
                way = np.array(line, float) - (0, 0, .03)
                _stops(m, way[0], way[-1], gutter, half, way[[1, -2]])
        return
    if drip:
        sweep(m, "cement" if drip == MORTAR else "seam", [(-.005, -.006), (.045, -.006), (.045, .006), (-.005, .006)], line, tint=drip, **run)


def downpipe(m, x, y, top, foot, out, tint="white"):
    """A square downpipe from a gutter to the ground. out is the way off the wall, as (x, y). 220 triangles."""
    o, p = np.array([*out, 0.]), np.array([x, y, 0.])
    path = [p + o * .32 + (0, 0, top), p + o * .32 + (0, 0, top - .12), p + o * .05 + (0, 0, top - .45), p + o * .05 + (0, 0, foot + .2), p + o * .2 + (0, 0, foot + .06)]
    for a, b in zip(path, path[1:]):
        beam(m, "seam", a, b, .075, .055, up=o if abs(b[2] - a[2]) > .1 else None, bevel=.006, tint=tint)
    for z in np.linspace(foot + .6, top - .8, 2):
        box(m, "seam", p + o * .05 + (-.05, -.05, z - .015), p + o * .05 + (.05, .05, z + .015), bevel=.002, tint=tint)


def tails(m, a, b, slope, over, gap=.6, wide=.045, high=.09, tint="white", thick=.03, hips=None, plain=False):
    """Rafter ends under an open eave, which runs from a to b (left to right from outside) at the roof's upper face. hips, where both ends of
    the eave are corners, is how many metres a hip goes in for each metre along: rafters there stop short of it. 28 triangles each, plain 10."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way, drop = float(np.linalg.norm(b - a)), unit(b - a), np.array([0, 0, thick + high / 2 + .01])
    back = np.array([-way[1], way[0], 0])
    for s in np.linspace(.12, long - .12, max(2, round(long / gap) + 1)):
        p, far = a + way * s - drop, min(over + .1, min(s, long - s) * hips - .07 if hips else 9)
        if far > .1:
            beam(m, "paint", p + back * .03 + (0, 0, .03 * slope), p + back * far + (0, 0, far * slope), wide, high, bevel=0 if plain else .004, hide="t" if plain else "", tint=tint, vary=.04)


# whole roofs --------------------------------------------------------------------------------------------------

class Style:
    """How a roof is dressed. finish as for cover, tint its paint, cap that of its hips and its ridge if it is another. plain is for houses by the hundred: fewer rafter
    ends, sharp edges, light seams or shingles; corrugated stays waved unless how=dict(plain=True) says so, claytile tiled unless how=dict(real=False). A gable roof of 6 by
    4 m: 2,000 to 3,000 triangles, plain 900 to 2,000; in corrugated, milky, shake, patched and claytile 6,000 to 9,000, plain and light 1,400, 1,800, 6,300, 8,200 and 4,800.
    sawn: the boards up its gables are sawn along their foot into scallop, teeth or drops, as in tin.verge. Under "milky" lie no boards, for one sees through it."""

    def __init__(self, finish="seam", tint="silver", trim="white", under=None, open_=True, gutter=None, thick=.1, age=.3, how=None, cap=None, plain=False, sawn=None):
        self.finish, self.tint, self.trim, self.under, self.open = finish, OWN.get(finish, tint) if tint == "silver" else tint, trim, under or trim, open_
        self.gutter, self.thick, self.age, self.how, self.cap, self.plain, self.sawn = gutter, thick, age, how or {}, cap, plain, sawn
        drip = dict(claytile=MORTAR, patched=None).get(finish, "silver")          # odd sheets hang over the board, each as it likes
        self.edge = dict(gutter=gutter, drip=drip, **(dict(plain=True) if self.light else {}))

    @property
    def light(self):
        """Whether its timbers may do without their upper sides: not where one sees them through the sheets."""
        return self.plain and self.finish != "milky"

    @property
    def below(self):
        """What the undersides of its sheets are painted, or True for bare ones, if there are no boards below them."""
        under = self.how.get("under", self.how.get("coarse"))
        return under if under != "foot" else None

    @property
    def metal(self):
        """What the strips of metal over its edges are painted: nothing if they are bare."""
        return dict(seam=self.tint, copper=self.tint, crimp=self.tint, tin=self.cap or self.tint).get(self.finish)

    def lay(self, m, corners):
        light = dict(plain=True) if self.plain and self.finish in ("seam", "copper", "shingle", "paleshingle", "tin", "milky") else {}
        cover(m, self.finish, corners, self.tint, **{"age": self.age, **light, **self.how})
        if self.finish == "milky" or self.below:          # one looks up at the sheets themselves
            return
        with laid(m, np.asarray(corners, float) - (0, 0, .03)) as flat:
            for part in pieces(flat):
                floor(m, "paint", part, 0, cut=4. if self.plain else 1.2, flip=True, tint=self.under)


def normal(corners):
    """Which way a slope faces."""
    return unit(np.cross(np.subtract(corners[1], corners[0]), np.subtract(corners[-1], corners[0])))


def dress(m, style, p, k, over, high=.19, hips=None):
    """One whole slope, which rises k for each metre: its covering, the board along its eave, high across (0 for none), and the rafter ends where they show."""
    style.lay(m, p)
    if high:
        fascia(m, p[0], p[1], high, tint=style.trim, **style.edge)
    if style.open:
        tails(m, p[0], p[1], k, over, .9 if style.plain else .6, tint=style.under, hips=hips, plain=style.light)


def turned(planes):
    """The slopes of a roof drawn with a quarter turn to the left, as they lie outside that turn."""
    return [[(-y, x, z) for x, y, z in p] for p in planes]


def gable(m, w, d, z, rise, style, over=.45, rake=.35, back=None):
    """A ridge along x over a building w by d whose walls end at z. Gives the corners of its slopes in the frame it was drawn in, as hip and shed do: what you
    lay on them belongs inside the same `with m.at(...)`. back: another Style for the slope behind (-y), where a light one will do or old sheets lie. Prices: Style."""
    k = rise / (d / 2)
    low, top = z + style.thick - over * k, z + style.thick + rise
    e, r, planes = d / 2 + over, w / 2 + rake, []
    for s, look in ((1, style), (-1, back or style)):
        planes.append([(s * r, s * e, low), (-s * r, s * e, low), (-s * r, 0, top), (s * r, 0, top)])
        dress(m, look, planes[-1], k, over)
        for x in (r, -r):
            rim(m, (x, s * e, low), (x, 0, top), look, np.sign(x))
    cap(m, style.finish, (-r - .02, 0, top), (r + .02, 0, top), normal(planes[0]), normal(planes[1]), style.cap or style.tint, under=style.below)
    for s in (-1, 1):
        knot(m, s * r, s, top, style.trim)
    return planes


def knot(m, x, side, top, tint="white"):
    """The block where the two boards of a gable meet, at the end x of a ridge as high as top, on the side -1 or 1."""
    box(m, "gloss", (x - .016 + side * .022, -.07, top - .24), (x + .016 + side * .022, .07, top + .005), bevel=.004, tint=tint)


def barge(m, a, b, style, side, high=.2):
    """The board up the edge of a gable, with a strip of flashing over it. 100 triangles, in a plain Style 50."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = unit(b - a)
    up = unit(np.array([0, 0, 1.]) - way * way[2])
    lap = np.array([side * (.016 if a[1] > b[1] else .012), 0, 0])        # of two boards that meet at the top, one goes over the other
    more = _raised(style)
    off, strip = lap - up * (high / 2 + .002), lap - (side * .032, 0, 0) + up * (.0095 + more / 2)
    if style.sawn:
        _sawn(m, a + lap - way * .02, b + lap, side, style, high * 1.25)
    else:
        beam(m, "gloss", a + off - way * .02, b + off + way * .004, .03, high, up=up, bevel=0 if style.plain else .004, cut=4. if style.plain else 1.2, tint=style.trim, vary=.03)
        _heel(m, *((a - way * .02, way, up) if way[2] > 0 else (b + way * .004, -way, up)), lap - up * .002, high, style.trim)
    if style.finish == "claytile":
        return rake(m, a, b, side, style.tint)
    if style.finish == "paletile":          # mortar in the slit between that strip and the last row of tiles
        bed_ = lap + up * .036 - (side * .008, 0, 0)
        with aside(m):
            beam(m, "cement", a + bed_, b + bed_, .024, .022, up=up, bevel=0, cut=9., tint=MORTAR)
    return beam(m, "seam", a + strip - way * .005 * (more > 0), b + strip, .1, .031 + more, up=up, bevel=0, tint=style.metal or "silver")


def _heel(m, foot, way, up, off, high, tint):
    """The lower end of a board up a gable, cut plumb and level as carpenters do it. It ends square to its slope, which leaves a V between it and the board at the eave."""
    if way[2] < .03:
        return
    top, deep = foot + off, high * way[2] / (1 + math.hypot(*way[:2]))          # how far the cut runs on along its lower edge until it is as low as the board at the eave
    line = np.array([top, top - (0, 0, high), top - up * high - way * deep, top - up * high])
    across = np.array([.015, 0, 0])
    with aside(m):
        for p, q in zip([line - across, line + across, *((line[k] - across, line[k] + across, line[k + 1] + across, line[k + 1] - across) for k in range(3))], (-across, across, -way * (1, 1, 0), (0, 0, -1.), -up)):
            p = facing(np.array(p), np.array(q))
            m.quads("gloss", [p], [np.stack([(p - foot) @ way, (p - foot) @ up], -1)], tint=tint)


def _raised(style):
    """How much higher than elsewhere the strip up a gable lies over shakes, steps and the crests of waves, or they would come out through it."""
    if style.finish in ("corrugated", "milky", "patched"):
        flat = style.how.get("plain") or style.plain and style.finish == "milky"
        high = .011 if style.finish == "milky" else COARSE if style.how.get("coarse") else .009
        return 0. if flat else 2 * style.how.get("high", high) - .0065
    return dict(shake=.016, stepped=.022).get(style.finish, 0.)


def rim(m, a, b, style, side, high=.2):
    """The edge of a gable whose covering is laid here as well: its board, and the covers over the last row of light clay tiles."""
    barge(m, a, b, style, side, high)
    if style.finish == "paletile":
        way, inwards = unit(np.subtract(b, a)), np.array([-side * .05, 0, 0])
        _later("tops").verge(m, a + inwards + way * .02, b + inwards - way * .06, style.tint)


def _sawn(m, a, b, side, style, deep):
    _later("tin").verge(m, *((a, b) if np.cross(b - a, (0, 0, 1.))[0] * side > 0 else (b, a)), style.sawn, style.trim, deep, plain=style.plain)


def hip(m, w, d, z, rise, style, over=.5, ridge=None):
    """Four slopes over a building w by d. ridge is its length along the longer side; by default all slopes match. Gives their corners in the frame it was
    drawn in, those on the long sides first and third. In "claytile" its four eaves are laid tile by tile: 30,000 triangles for 12 x 9 m. A Style with
    how=dict(real=False) makes that 20,000, and from the street nobody sees the difference."""
    if w < d:
        with m.at(turn=90):
            return turned(hip(m, d, w, z, rise, style, over, ridge))
    k, run = rise / (d / 2), (w - d if ridge is None else ridge) / 2
    low, top = z + style.thick - over * k, z + style.thick + rise
    ex, ey = w / 2 + over * (w / 2 - run) / (d / 2), d / 2 + over
    c, tops = [(ex, ey, low), (-ex, ey, low), (-ex, -ey, low), (ex, -ey, low)], [(run, 0, top), (-run, 0, top)]
    planes = [[c[j], c[(j + 1) % 4]] + ([tops[0]] if run < .01 else [[tops[1], tops[0]], [tops[1]], [tops[0], tops[1]], [tops[0]]][j]) for j in range(4)]
    high = 0 if style.gutter or style.plain else .19          # with a gutter the boards go round in one run, or it would gape at the corners
    for j, p in enumerate(planes):
        deep, side = (ex - run, ey) if j % 2 else (ey, ex - run)
        dress(m, style, p, (top - low) / deep, over, high, deep / side)
    _hips(m, style, c, tops, planes)
    return planes


def _hips(m, style, c, tops, planes):
    """What covers a hip roof's corners c up to its tops, and its ridge, or the lump of mortar where four hips meet."""
    if style.gutter or style.plain:
        eaves(m, c, tint=style.trim, **style.edge)
    n, paint = [normal(p) for p in planes], style.cap or style.tint
    for j, end in enumerate((tops[0], tops[1], tops[1], tops[0])):
        up = (0, 0, .003 * (j % 2))          # they lie on one another at the top, none quite in the plane of the next
        cap(m, style.finish, np.add(c[j], up), np.add(end, up), n[j - 1], n[j], paint, level=True, under=style.below)
    if tops[0][0] > .01:
        cap(m, style.finish, np.add(tops[1], (0, 0, .006)), np.add(tops[0], (0, 0, .006)), n[0], n[2], paint, under=style.below)
    elif style.finish == "claytile":
        lathe(m, "cement", [(.2, -.04), (.17, .09), (.1, .17), (0, .2)], *tops[0], 9, limit=60, tint=MORTAR)
    if style.finish == "paletile":
        _later("tops").peaks(m, tops)


def shed(m, w, d, low, high, style, over=.35, side=.3):
    """One slope, its low edge at the front (+y): walls end at low in front and high behind. Gives its corners, in a list, in its own frame. Half a gable's triangles."""
    k = (high - low) / d
    z0, z1 = low + style.thick - over * k, high + style.thick + over * k
    p = [(w / 2 + side, d / 2 + over, z0), (-w / 2 - side, d / 2 + over, z0), (-w / 2 - side, -d / 2 - over, z1), (w / 2 + side, -d / 2 - over, z1)]
    dress(m, style, p, k, over, .14)
    fascia(m, p[2], p[3], .14, tint=style.trim, drip=style.edge["drip"])
    for a, b, s in ((p[0], p[3], 1), (p[1], p[2], -1)):
        rim(m, a, b, style, s, .14)
    if "tile" in style.finish and not style.how.get("shut"):
        with laid(m, p) as plane, aside(m):
            head(m, plane, style.finish == "paletile", style.how.get("pitch", PITCH))
    return [p]


def flat(m, w, d, z, parapet=.6, thick=.2, tint="stucco", coping="stone", stuff="stucco", finish="tar", outline=None, felt=None):
    """A flat roof behind a parapet, with a coping that throws the water off. finish: tar for old shops, coated (painted white), or membrane, the white skin of
    new ones, which climbs the parapet and is held there by a strip of metal. felt tints it. outline: corners of its own, counter-clockwise, also round a yard.
    The covering lies at z itself: a slab under it ends a centimetre lower, or leaves its top out. 330 triangles, in membrane 380."""
    ring = np.array([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)]) if outline is None else np.asarray(outline, float)
    inner = grow(ring, -thick)
    with m.at(0, 0, z):
        COVERS[finish](m, inner, felt)
    for a, b, c, e in zip(ring, np.roll(ring, -1, 0), inner, np.roll(inner, -1, 0)):
        m.quads(stuff, np.insert([c, e, b, a], 2, z, 1), tint=tint)          # closed below: on a slab with a bevel one looks in under it
        for p, q in ((a, b), (e, c)):          # corners enough for the dirt to keep to the edges
            m.grid(stuff, [[(*(p + (q - p) * s), z + parapet * t) for s in (0, .5, 1)] for t in (0, .3, .75, 1)], None, tint=tint)
    if finish == "membrane":
        high, line = min(.34, parapet - .07), [(*p, z) for p in inner]
        sweep(m, "membrane", [(-.008, high), (-.01, .07), (-.075, .004)], line, closed=True, ring_closed=False, cut=3., tint=felt)
        sweep(m, "seam", [(-.014, high - .035), (-.004, high - .035), (-.004, high + .003), (-.014, high + .003)], line, closed=True, cut=9., tint=LEAD)
    top = np.array([(-1, 0), (1, 0), (1, .06), (0, .085), (-1, .06)]) * (thick / 2 + .04, 1)
    sweep(m, "stone", top, [(*p, z + parapet) for p in grow(ring, -thick / 2)][::-1], closed=True, tint=coping)


def gutter_ends(w, d, over):
    """Where downpipes belong on a rectangular building: (x, y, out) for the four corners."""
    return [(sx * (w / 2 - .12), sy * d / 2, (0, sy)) for sx in (1, -1) for sy in (1, -1)]


def slope_at(y, d, z, rise, thick=.1):
    """The height of a gable roof's upper face at y."""
    return z + thick + rise * (1 - abs(y) / (d / 2))


def lean(rise, run):
    """How steep a roof is that rises so far over such a run, in degrees: the slope= of what stands on it."""
    return math.degrees(math.atan2(rise, run))
