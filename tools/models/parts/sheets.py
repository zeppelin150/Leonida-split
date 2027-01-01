"""Roofs of sheet metal and fibreglass: seam, copper, crimp, corrugated and milky. Each is laid in a slope's own frame, as roofs.laid gives it: x along the
eave, y up the slope, z out of the roof; flat is the slope's outline there. roofs.cover and roofs.Style call them by name. Metal rusts where it does by the
sea: along the eave, where the water stands, at the foot of every lap and under a nail here and there; the rain draws dirt down it from the ridge."""
import math
from collections import namedtuple
from itertools import groupby

import numpy as np

from shop import stuffs
from shop.colour import shade, to_eye
from shop.mesh import unit
from shop.outline import clip, span, upright
from shop.solids import beam, floor

from .walls import aside
from .wear import STREAKS, patches, stain, weathered

stuffs.add("duct", "zinc", .5, gain=1.1, metal=1.)           # galvanised sheet, its crystals no bigger than they are

LEAD = "#83878a"                      # paint for a flashing of "seam": bare zinc mirrors the sky, and a narrow strip of it reads as a blue or a white line
VERDIGRIS, BROWNED = "#7ba192", ("#8b6f54", "#7a6753", "#957857")
MILKY = "#dfe8d8"
COARSE = .013                         # half the height of the waves of corrugated(coarse=True)
MOUTH = "#39332d"                      # the shade in the ends of the waves along an eave
HANG = .006                            # how far below the sheets their undersides lie at the ridge, where each strip of sheets lies as it likes


class Names(dict):
    """What the finishes of roofs are called. A name keeps its meaning: a design that gave one of these another would change the roofs of every model drawn after
    it, and nobody would know why. One that there isn't stops with a list of those there are; more: names that come in with a file of their own."""
    more = ()

    def update(self, *more, **named):
        for name, what in dict(*more, **named).items():
            self[name] = what

    def __setitem__(self, name, what):
        old, told = self.get(name, what), lambda f: (getattr(f, "__module__", 0), getattr(f, "__qualname__", f))
        if told(old) != told(what):
            raise ValueError(f"there is a roof called {name!r} already, and it means something else: give yours a name of its own")
        super().__setitem__(name, what)

    def __missing__(self, name):
        raise ValueError(f"there is no roof called {name!r}. There are {', '.join(sorted({*self, *self.more}))}")


# a slope's outline --------------------------------------------------------------------------------------------

def pieces(flat):
    """A slope's outline as convex pieces side by side: itself, unless its sides bend inwards somewhere, as they do at a gablet or round a yard."""
    after, before = np.roll(flat, -1, 0) - flat, flat - np.roll(flat, 1, 0)
    if (before[:, 0] * after[:, 1] - before[:, 1] * after[:, 0] > -1e-6).all():
        return [flat]
    x = np.unique(flat[:, 0].round(5))
    return [piece for a, b in zip(x, x[1:]) for piece in _strips(flat, a, b)]


def _strips(flat, a, b):
    """What an outline leaves between two upright lines with none of its corners in between."""
    p, q = flat, np.roll(flat, -1, 0)
    some = (np.minimum(p[:, 0], q[:, 0]) < (a + b) / 2) & (np.maximum(p[:, 0], q[:, 0]) > (a + b) / 2)
    k = (q[some, 1] - p[some, 1]) / (q[some, 0] - p[some, 0])
    at = np.stack([p[some, 1] + k * (x - p[some, 0]) for x in (a, b)], -1)
    at = at[np.argsort(at.sum(1))]
    return [np.array([(a, low[0]), (b, low[1]), (b, top[1]), (a, top[0])]) for low, top in zip(at[::2], at[1::2])]


def notched(flat, axis):
    """Whether some line runs out of an outline and into it again: an upright one (axis 0), which sheets mind, or a level one (1), which shingles do."""
    way = np.diff(np.append(flat[:, axis], flat[0, axis]))
    way = np.sign(way[np.abs(way) > 1e-4])
    return bool((way != np.roll(way, 1)).sum() > 2)


def beyond(flat, step=.5):
    """Blocks covering the part of a plane's square that lies outside it, for things that only know squares. Each is as wide as the slope asks for at its foot or
    at its head, for a slope may get wider on the way up, as beside a valley."""
    (x0, y0), (x1, y1), out = flat.min(0), flat.max(0), []
    for y in np.arange(y0, y1, step):
        (a, b), (c, d) = (span(flat, at) or (x0, x0) for at in (max(y, y0 + 1e-4), min(y + step, y1 - 1e-4)))
        out += [(x0 - 1, y - .01, max(a, c) + .01, y + step + .01), (min(b, d) - .01, y - .01, x1 + 1, y + step + .01)]
    return out


def facing(q, way):
    """The corners of a plate in the order that makes it look the given way."""
    q = np.asarray(q, float)
    return q if np.cross(q[1] - q[0], q[2] - q[0]) @ way > 0 else q[::-1]


# flat sheets --------------------------------------------------------------------------------------------------

def seam(m, flat, tint=None, gap=.42, high=.032, stuff="seam", age=.3, plain=False, rusts=True):
    """Painted sheet with standing seams. plain: each seam is a fold with two faces, and the roof costs a third. rusts=False: zinc, which only gets dirty."""
    for x in _joints(m, flat, tint, gap, stuff, age, plain):
        a, b = upright(flat, x)
        if b - a > .05 and plain:
            _fin(m, stuff, x, a, b, high * .75, tint)
        elif b - a > .05:
            beam(m, stuff, (x, a, high / 2), (x, b - .01, high / 2), .016, high, up=(0, 0, 1), bevel=0, cut=2.6, hide="b", tint=tint, vary=.02)
    _rust(m, flat, age if rusts else 0)


def _joints(m, flat, tint, gap, stuff, age, plain):
    """Lays the sheets of a seamed roof and gives back where their seams belong."""
    stops = [flat[:, 0].min() + .012, *(p[0, 0] for p in pieces(flat)[1:]), flat[:, 0].max() - .012]
    at = np.concatenate([np.linspace(a, b, max(1, round((b - a) / gap)) + 1)[int(a > stops[0]):] for a, b in zip(stops, stops[1:])])
    _pans(m, stuff, flat, at, tint, age, 0 if plain else .035)
    return at


def _fin(m, stuff, x, a, b, high, tint):
    """A seam as a sharp fold from a to b, closed at its foot and its head. Lower than a real one, or its shade would lie over the whole of the sheets beside it."""
    foot, head = np.array([(x - .011, a, 0), (x + .011, a, 0), (x, a, high)]), np.array([(x - .011, b, 0), (x + .011, b, 0), (x, b, high)])
    m.quads(stuff, [[foot[0], foot[2], head[2], head[0]], [foot[2], foot[1], head[1], head[2]]], tint=tint)
    m.put(stuff, [*foot, *head], [(0, 1, 2), (4, 3, 5)], tint=tint)


def _pans(m, stuff, flat, at, tint, age, by=0.):
    """The sheets between the joints, each faded in its own way, and the rain's streaks. by: how far from a joint they have corners again, to keep its shade there."""
    (x0, y0), (x1, y1), parts = flat.min(0) - 1, flat.max(0) + 1, pieces(flat)
    for x, to in zip([x0, *at[1:-1]], [*at[1:-1], x1]):
        cuts = [(max(x, x0 + 1) + by, y1 - 1.2, min(to, x1 - 1) - by, y1 - 1.2)] if by else ()          # no hole, only lines for corners to lie on
        sheet, tone = np.array([(x, y0), (to, y0), (to, y1), (x, y1)]), tuple(to_eye(weathered(m, tint, .02 + age * .09)))
        for part in filter(len, (clip(sheet, part) for part in parts)):
            floor(m, stuff, part, 0, cuts, 2.6, tint=tone)
        (a, b), (c, d), u = upright(flat, x), upright(flat, to), m.rnd()
        long = min(b - a, d - c) * m.rnd(.4, 1)
        if long > .3:
            x, to = max(x, x0 + 1), min(to, x1 - 1)
            m.quads("atlas_grime", [[(x, b - long, .0075), (to, d - long, .0075), (to, d, .0075), (x, b, .0075)]],
                    [(u + k, v) for k, v in ((0, STREAKS[0] + .004), (.06, STREAKS[0] + .004), (.06, STREAKS[1] - .004), (0, STREAKS[1] - .004))], fade=min(age * m.rnd(.5, 1.6), 1.))


def crimp(m, flat, tint=None, sheet=.61, high=.013, stuff="seam", age=.4):
    """Five-V sheet: two small ridges at each join and one between."""
    x0, x1, rows = flat[:, 0].min(), flat[:, 0].max(), []
    _pans(m, stuff, flat, [*np.arange(x0, x1 - .1, sheet), x1], tint, age)
    for k in range(int((x1 - x0) / sheet) + 1):
        for off in (.015, .06, sheet / 2 + .037):
            x = x0 + k * sheet + off
            if x < x1 - .02:
                a, b = upright(flat, x)
                rows += [[(x - .013, a, 0), (x, a, high), (x, b, high), (x - .013, b, 0)], [(x, a, high), (x + .013, a, 0), (x + .013, b, 0), (x, b, high)]]
    q = np.array(rows)
    m.quads(stuff, q, q[..., :2], tint=tint)
    _rust(m, flat, age)


def copper(m, flat, tint=None, gap=.46, age=.6, plain=False, long=2.2):
    """Copper with standing seams, which never rusts: gone green, its sheets paler, darker or still brown, with flat joints between them and dark runs where the
    rain comes down. tint: "#7d5a44" for copper of ten years. It costs what seam does."""
    tint = tint or VERDIGRIS
    seam(m, flat, tint, gap, age=age * .3, plain=plain, rusts=False)
    stops, paints = np.linspace(flat[:, 0].min() + .012, flat[:, 0].max() - .012, max(1, round((np.ptp(flat[:, 0]) - .024) / gap)) + 1), (shade(tint, 1.25), shade(tint, .6))
    for k, (x, to) in enumerate(zip(stops + .012, stops[1:] - .012)):
        (a, b), (c, d) = upright(flat, x), upright(flat, to)
        joints = np.arange(max(a, c) + long * (.5 * (k % 2) + m.rnd(.2, .42)), min(b, d) - .25, long)          # never beside its neighbour's
        for low, high in zip(joints, joints[1:]):
            luck = m.rnd()
            if luck < .42:
                m.quads("seam", [_plate(x, to, low, high, .0032)], tint=m.pick(paints) if luck > .07 else m.pick(BROWNED), vary=.05)
        if len(joints):
            m.quads("seam", [_plate(x, to, y - .007, y + .009, .0055) for y in joints], tint=shade(tint, .36), vary=.1)
        if m.chance(age):
            stain(m, "drip", (x + to) / 2, min(b, d) - .03 - .5 * (drop := m.rnd(.4, .8) * (min(b, d) - max(a, c))), m.rnd(.3, .6), drop, age * m.rnd(.4, .9), .0068, m.pick(("#8c7358", "#5f6a5c", "#75634e")), flat=True)


def _plate(x, to, low, high, z):
    return [(x, low, z), (to, low, z), (to, high, z), (x, high, z)]


# rust ---------------------------------------------------------------------------------------------------------

def _rust(m, flat, age, rows=None, holes=()):
    """Rust where it begins. rows are the courses of sheets, each (from, to, how high the rust lies at its foot, and how much higher at its head); it stops at
    the holes."""
    if age <= .15:
        return
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    square = len(flat) == 4 and np.abs(np.sort(flat[:, 0]) - (x0, x0, x1, x1)).max() < .02
    holes = list(holes) + ([] if square else beyond(flat))
    with m.at(tip=-90):          # nothing comes of this: models made when rust was strewn all over threw their dice here, and go on from there as they did
        patches(m, "rustspots", x0 + .03, x1 - .03, y0 + .01, y1 - .02, -1., cut=.55)
    with aside(m):
        for low, top, lift, climb in rows or [(y0, y1, 0., 0.)]:
            with m.at(0, low, lift, tip=math.degrees(math.atan2(climb, top - low)) - 90), m.at(z=-low):
                patches(m, "rustspots", x0 + .03, x1 - .03, low + .01, top - .02, age * .17, .0014, None, holes, .55)
                patches(m, "rustspots", x0 + .03, x1 - .03, low + .004, min(low + .2 + .6 * age, top - .02), age * .5, 0, None, holes, .4, age * 1.1)
                _bled(m, flat, low, top, age, holes)


def _bled(m, flat, low, top, age, holes):
    """What the rain has washed out of a lap or a nail, and down the sheet below."""
    for _ in range(int(np.ptp(flat[:, 0]) * (top - low) * age * .16 + m.rnd())):
        y, wide = top - .1 if m.chance(.6) else m.rnd(low + .3, top), m.rnd(.16, .34)
        foot = max(y - m.rnd(.3, .5 + .6 * age), flat[:, 1].min() + .002)
        x0, x1 = _inside(flat, foot, y, .15)
        x = m.rnd(x0, max(x0, x1))
        if x1 > x0 and y - foot > .2 and not _hit((x - wide / 2, foot, x + wide / 2, y), holes):
            stain(m, m.pick(("rustrun", "rustrun", "rustwide")), x, y, wide, y - foot, min(1., age * m.rnd(.7, 1.3)), .0009)


def _inside(flat, low, top, off):
    """How far something from low to top may go to the left and to the right to stay off the sides of a slope."""
    (a, b), (c, d) = span(flat, low) or (0, 0), span(flat, top) or (0, 0)
    return max(a, c) + off, min(b, d) - off


def _hit(box, blocks):
    return any(a < box[2] and c > box[0] and b < box[3] and d > box[1] for a, b, c, d in blocks)


# waved sheets -------------------------------------------------------------------------------------------------

def corrugated(m, flat, tint=None, pitch=.076, high=.009, sheet=.8, long=2.4, stuff="duct", mix=(), ragged=.03, age=.5, under=None, plain=False, fade=.7, coarse=False):
    """Wavy sheets, each a little different, lapped up the slope. 110 triangles a square metre, plain 30: flat sheets that take the light like waves. mix adds odd
    sheets: ((stuff, tint, share), ...); "milky" ones are skylights, with fade for how much light they keep back. Boards are drawn below, and dark wood in the
    ends of the waves along the eave. under=True, or a paint, draws the undersides instead, for a shed or a porch with no boards below the tin: 60 to 100
    triangles more for each metre of eave. under="foot" draws them only as far in as one sees where there are boards. coarse=True is for a wide roof that one
    stands under: bigger waves in one piece from eave to ridge, undersides and all, 90 triangles for each metre of eave however long the slope is."""
    if coarse:
        return _coarse(m, flat, (stuff, tint, mix), ragged, age, fade, under)
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    steps, look = np.linspace(y0, y1, max(1, round((y1 - y0) / long)) + 1), dict(pitch=pitch, high=high, plain=plain)
    runs = [_run(m, flat, k % 2, xs, steps, (stuff, tint, mix), ragged, (age, fade), look) for k, xs in enumerate(_across(x0, x1, sheet, pitch, plain))]
    if stuff != "milky":
        _rust(m, flat, age, *_laps(flat, steps, high, plain, runs))
    _sides(m, runs, look, bool(under))
    if under:
        _below(m, flat, runs, under, look)
    if under is None:
        _mouths(m, flat, [run[0] for run in runs], look)
    if under in (None, "foot") and not _skylights(runs):
        _boards(m, flat)


def _boards(m, flat):
    """The boards below, which one sees in under the waves of the sheets, and from beneath where a design draws no ceiling close to them. Their edge comes down
    behind the board along the eave, whose top lies a little lower."""
    look, y = dict(tint="#6a6056"), flat[:, 1].min()
    with aside(m):
        for piece in pieces(flat):
            floor(m, "bare", piece, -.002, cut=9., **look)
            with m.at(tip=-.02):                      # one edge along the eave for both, and a hair apart behind it
                floor(m, "bare", piece, -.002, cut=9., flip=True, **look)
        eave = [x for x, at in flat if at < y + .01]
        if (a := min(eave)) < (b := max(eave)):
            m.quads("bare", [[(a, y, -.012), (b, y, -.012), (b, y, -.002), (a, y, -.002)], [(b, y, -.012), (a, y, -.012), (a, y + .03, -.002), (b, y + .03, -.002)]], **look)


def _mouths(m, flat, sheets, look):
    """Dark wood in the ends of the waves along an eave, and from there back to the edge of the boards: one looked up under the crests there and through the backs
    of the sheets at the sky. 3 triangles for each wave, for light sheets 2 each."""
    for s in sheets:
        foot = _wave(s, 2, **look)[0][0]
        if s.stuff == "milky" or (s.cut[1] - s.cut[0]).max() < .01:
            continue
        x, y, low = foot[:, 0], foot[:, 1], foot * (1, 1, 0) + (0, 0, foot[:, 2].min() + .1 * look["high"] * (not look["plain"]))          # as high as most hollows
        bends = [0, *np.flatnonzero(np.abs(np.diff(np.diff(y) / np.diff(x))) > .02) + 1, len(x) - 1]          # the foot climbs beside a valley
        back = np.array([(a, upright(flat, a)[0] + .002, -.002) for a in x[bends]])
        m.quads("bare", [[back[j], back[j + 1], low[b], low[a]] for j, (a, b) in enumerate(zip(bends, bends[1:]))], tint=MOUTH)
        points, faces = _crests(foot, low)
        if points:
            m.put("bare", points, faces, tint=MOUTH)


def _crests(foot, low):
    """What fills each wave from one hollow to the next, at the foot of a sheet: the corners and the triangles."""
    z, last, points = foot[:, 2], len(foot) - 1, []
    ends = [0, *(np.flatnonzero((z[1:-1] <= z[:-2]) & (z[1:-1] <= z[2:])) + 1).tolist(), last]
    for a, b in zip(ends, ends[1:]):
        ring = [*low[:a == 0], *foot[a:b + 1], *low[last:][:b == last]]          # the first and the last wave may be cut through
        for p, q in zip(ring[1:], ring[2:]):
            if np.linalg.norm(np.cross(q - ring[0], p - ring[0])) > 1e-6:
                points += [ring[0], q, p]
    return points, np.arange(len(points)).reshape(-1, 3)


def _laps(flat, steps, high, plain, runs):
    """Where waved sheets rust, course by course, and where not: below the crests, which stay bright, half-way between their flat tops and the flat bottoms of the
    hollows; not in the skylights, nor beside a gable, where it would lie in the plane of the strip on the board."""
    (x0, y0), (x1, y1), flush = flat.min(0), flat.max(0), high + .002 if plain else 1.05 * high - .0003
    rows = [(low - .1 * (r > 0), top, flush + .009 * (r > 0), -.009 * (r > 0)) for r, (low, top) in enumerate(zip(steps, steps[1:]))]
    return rows, _skylights(runs) + [(x - .075, y0 - 1, x + .075, y1 + 1) for x in (x0, x1)]


def _coarse(m, flat, kinds, ragged, age, fade, under):
    """The cheapest sheets that still show their waves from below and along the eave: six waves to a sheet, three corners to a wave."""
    x0, x1, share, milk = flat[:, 0].min(), flat[:, 0].max(), np.linspace(0, 1, 19), []
    turn, ends, gap = share * 12 * np.pi, np.linspace(x0, x1, max(1, round((x1 - x0) / .84)) + 1), np.array([0, 0, .0008]) * np.ones((2, 19, 1))
    gap[1, 1:-1, 2] = .005          # the underside keeps as close to the sheet at its foot and its sides as can be, or one would see in between
    for a, b in zip(ends, ends[1:]):
        (stuff, tint), xs = _odd(m, *kinds), a + (b - a) * share
        cut = np.array([upright(flat, x) for x in xs]).T - [[m.rnd(0, ragged)], [0]]
        p = np.stack(np.broadcast_arrays(xs, cut, COARSE * (1 + np.cos(turn))), -1)
        n = np.broadcast_to(unit(np.stack([COARSE * 12 * np.pi / (b - a) * np.sin(turn), 0 * xs, 0 * xs + 1], -1)), p.shape)
        uv, tone = p[..., :2] + m.slide(), weathered(m, tint, .06) * np.repeat([1, 1 - .45 * min(1, age)], 19)[:, None]          # dirty towards the ridge
        m.grid(stuff, p, n, uv, tint=tone, **(dict(fade=fade) if stuff == "milky" else {}))
        if stuff == "milky":
            milk.append((a, flat[:, 1].min() - 1, b, flat[:, 1].max() + 1))
        else:
            m.grid("seam", (p - gap)[:, ::-1], -n[:, ::-1], uv[:, ::-1], tint=_dull(tint if under in (None, True, "foot") else under))
    if kinds[0] != "milky":
        _rust(m, flat, age, [(flat[:, 1].min(), flat[:, 1].max(), COARSE / 2, 0)], milk)


def milky(m, flat, tint=None, age=.5, fade=.7, plain=False):
    """Corrugated fibreglass that lets the light through, for a patio: one skin, seen from both sides, dirty along its laps. Draw no boards under it. tint:
    greenish when nothing is given, "#e6d9a8" gone yellow, "#cfe3df" new; fade is how much light it keeps back. 100 triangles a square metre, plain 13."""
    corrugated(m, flat, tint or MILKY, high=.011, sheet=.9, long=3., stuff="milky", ragged=.02, age=age, plain=plain, fade=fade)


Sheet = namedtuple("Sheet", "stuff tint xs cut lift")          # where it has corners, where it begins and ends at each, how high it lies at its foot and its head


def _across(x0, x1, sheet, pitch, plain):
    """Where each sheet along an eave has its corners: eight to a wave and its hollow, or for a light one only where the wave is steepest."""
    count, half, out = max(1, round((x1 - x0) / sheet)), pitch / 2, []
    for k in range(count):
        a, b = x0 + k * sheet, x1 if k == count - 1 else min(x1, x0 + (k + 1) * sheet + half * (not plain))
        mids = (np.arange(math.ceil(a / half), math.ceil(b / half)) + .5) * half
        out.append(np.array([a, *mids[(mids > a + .004) & (mids < b - .004)], b]) if plain else np.linspace(a, b, max(3, round((b - a) / pitch * 4)) + 1))
    return out


def _run(m, flat, odd, xs, steps, kinds, ragged, wear, look):
    """One strip of sheets from the eave to the ridge, each with its foot on the one below."""
    ends, run = np.array([upright(flat, x) for x in xs]), []
    for r, (low, top) in enumerate(zip(steps, steps[1:])):
        stuff, tint = _odd(m, *kinds)
        over = m.rnd(0, ragged) if r == 0 else .12
        lift = (.0045 * odd + m.rnd(0, .003)) * (not look["plain"])          # never as high as its neighbours, or the laps would flicker
        run.append(Sheet(stuff, tint, xs, _cut(ends, low, top, over, r == 0), (lift + .009 * (r > 0), lift)))
        _sheet(m, run[-1], wear[0] * (1 if r == len(steps) - 2 else .6), wear[1], look)
    return run


def _odd(m, stuff, tint, mix):
    """One of the odd sheets, as often as its share says, or else the usual one."""
    k = int((m.rnd() >= np.cumsum([share for *_, share in mix])).sum())
    stuff, tint = mix[k][:2] if k < len(mix) else (stuff, tint)
    return stuff, MILKY if stuff == "milky" and tint is None else tint


def _cut(ends, low, top, over, first):
    """Where a sheet begins and ends at each of its corners, cut to the slope's outline. The first of a run hangs over its foot, also where that climbs beside a
    valley; the others lie over the sheet below."""
    head = np.clip(top, ends[:, 0], ends[:, 1])
    return np.stack([np.where(ends[:, 0] < top, ends[:, 0] - over, head) if first else np.clip(low - over, ends[:, 0], ends[:, 1]), head])


def _sheet(m, sheet, age, fade, look):
    """One sheet. The rain's dirt is in its own colour, in streaks that fade on the way down; a milky one lets less light through there."""
    xs, cut = sheet.xs, sheet.cut
    rows = 2 if look["plain"] else max(2, int(np.ptp(cut) / 1.2) + 2)
    p, n = _wave(sheet, rows, **look)
    uv, tone = p[..., :2] + m.dice.uniform(0, 5, 2), weathered(m, sheet.tint, .06)
    with aside(m):
        marks = m.dice.random(max(2, round((xs[-1] - xs[0]) / .11))) ** 2
        marks[[0, -1]] += .3                 # it gathers along the laps
        dirt = np.interp(xs, np.linspace(xs[0], xs[-1], len(marks)), marks) * np.linspace(0, 1, rows)[:, None] ** 1.4 * min(1, age)
    how = dict(fade=np.clip(fade + (.97 - fade) * dirt, 0, 1).ravel()) if sheet.stuff == "milky" else {}
    if (cut[1] - cut[0]).max() > .01:
        m.grid(sheet.stuff, p, n, uv, tint=(tone * (1 - .5 * dirt[..., None])).reshape(-1, 3), **how)


def _wave(sheet, rows, pitch, high, plain=False):
    """The corners of one sheet and which way they look. A plain one is flat and only looks waved."""
    turn, xs, cut = 2 * np.pi / pitch, sheet.xs, sheet.cut
    n = unit(np.stack([high * turn * np.sin(xs * turn), np.zeros(len(xs)), np.ones(len(xs))], -1))
    y = cut[0] + (cut[1] - cut[0]) * np.linspace(0, 1, rows)[:, None]
    wave = high * (1 + np.cos(xs * turn) * (not plain))
    p = np.stack([np.broadcast_to(xs, y.shape), y, wave + np.linspace(*sheet.lift, rows)[:, None]], -1)
    return p, np.broadcast_to(n, p.shape)


def _below(m, flat, runs, under, look):
    """The undersides of runs of sheets: in one piece from the eave to the ridge, or course by course where there are skylights to leave open. With "foot" only
    what hangs over."""
    if under == "foot":
        return _underside(m, [_joined(run[:1], flat[:, 1].min() + .15) for run in runs], None, look)
    paint, open_ = None if under is True else under, _skylights(runs)
    for course in zip(*runs) if open_ else [[_joined(run) for run in runs]]:
        _underside(m, course, paint, look, 0 if open_ else HANG)
    if not open_:
        _edges(m, runs, paint, look)


def _skylights(runs):
    """Where the milky ones among the sheets lie."""
    return [(s.xs[0], s.cut.min(), s.xs[-1], s.cut.max()) for run in runs for s in run if s.stuff == "milky"]


def _edges(m, runs, paint, look):
    """Closes the slits between the sheets and the undersides drawn for them, along both sides of the roof."""
    for run, side in ((runs[0], 0), (runs[-1], -1)):
        base = _wave(_joined(run), 2, **look)[0][:, side]
        for sheet in run:
            top = _wave(sheet, 2, **look)[0][:, side]
            low = np.stack([top[:, 0], top[:, 1], np.interp(top[:, 1], base[:, 1], base[:, 2] - (0, HANG))], -1)
            m.quads("seam", [facing((low[0], low[1], top[1], top[0]), np.array([-1. - 2 * side, 0, 0]))], tint=_dull(paint or sheet.tint))


def _sides(m, runs, look, lined):
    """Turns down the edges of the sheets that lie on their neighbours, every other strip, and of the outer ones, if nothing else closes them: up a gable one
    would look in under the last wave, over the strip on its board. Of the others only what hangs lower than the sheet beside them. 2 triangles each."""
    deeper = .0008 * (not _skylights(runs)) if lined else None          # than the sheet below goes such an edge, where their undersides are drawn
    for k, run in enumerate(runs):
        for side, by in ((0, k - 1), (-1, k + 1)):
            if 0 <= by < len(runs):
                _lapped(m, run, runs[by], side, look, deeper, k % 2 and not look["plain"])
            elif not lined:
                for sheet in run:
                    _shut(m, sheet, side, 1, look)


def _lapped(m, run, other, side, look, deeper, upper):
    """The edge of one strip towards another. Where one sees their undersides it goes down to the sheet it lies on and hardly deeper, for it has a back."""
    if upper:
        for s, o in zip(run, other):
            if deeper is None or o.stuff != "milky":          # one would see its back through a skylight, and there is no slit to close
                _shut(m, s, side, .013 if deeper is None else s.lift[1] - o.lift[1] + deeper, look)
    else:
        foot = other[0].cut[0, -1 - side] + .01
        _shut(m, run[0]._replace(cut=np.stack([run[0].cut[0], np.minimum(foot, run[0].cut[1])])), side, .006, look, .02)


def _shut(m, sheet, side, deep, look, least=.1):
    """The edge of one sheet turned down by so much, or as far as the boards."""
    top = _wave(sheet, 2, **look)[0][:, side]
    if sheet.stuff != "milky" and top[1, 1] - top[0, 1] > least:
        low = np.maximum(top - [(0, 0, min(deep, .006)), (0, 0, deep)], top * (1, 1, 0) - (0, 0, .002))          # in front no deeper than the underside, whose end one sees
        m.quads(dict(rust="rust").get(sheet.stuff, "seam"), [facing((low[0], low[1], top[1], top[0]), np.array([-1. - 2 * side, 0, 0]))], tint=_dull(sheet.tint))


def _joined(run, top=9e9):
    """A strip's sheets as one, as far up as top."""
    first = run[0]
    return first._replace(cut=np.stack([first.cut[0], np.maximum(np.minimum(run[-1].cut[1], top), first.cut[0])]), lift=(first.lift[1],) * 2)


def _underside(m, sheets, paint, look, hang=HANG):
    """One course of undersides, open where there are skylights."""
    for milky, some in groupby(enumerate(sheets), lambda q: q[1].stuff == "milky"):
        if not milky:
            some = list(some)
            _undersides(m, some, paint, look, hang), _tongues(m, some, paint, look)


def _undersides(m, sheets, paint, look, hang):
    """Undersides side by side. Each is its sheet's own shape seen from the other side, so that nothing gapes at the eave, and goes on to the next one's first wave.
    hang: how far below its sheet its head lies. Where there are skylights they lie in one plane, for one would look in between through those from above."""
    nets, sides, near = [], [(s.xs[0], s.xs[-1]) for _, s in sheets] + [(9e9, -9e9)], look["pitch"] / 9
    for j, (k, s) in enumerate(sheets):
        p, n = _wave(s, 2, **look)
        keep = (s.xs > sides[j - 1][1] + near) & (s.xs < sides[j + 1][0] - near) if k % 2 else s.xs < 9e9          # where two lap one sees the lower, every other one
        nets.append((p[:, keep] - [[(0, 0, 0)], [(0, 0, hang)]], n[:, keep]))
    for (_, s), (p, n), (q, o) in zip(sheets, nets, nets[1:] + [(None, None)]):
        parts = [(p, n)]
        if q is not None:                    # no lower than the shorter of the two, or it would show beside the longer one from above
            gap = np.stack([p[:, -1], q[:, 0]], 1)
            gap[0, :, 1] = gap[0, :, 1].max()
            parts.append((gap, np.stack([n[:, -1], o[:, 0]], 1)))
        for a, b in parts:
            m.grid(dict(rust="rust").get(s.stuff, "seam"), a[:, ::-1], -b[:, ::-1], a[:, ::-1, :2], tint=_dull(paint or s.tint))


def _tongues(m, sheets, paint, look):
    """The undersides of what the upper ones of sheets side by side hang lower than those they lap: there one sees them, and not the lower ones."""
    near = look["pitch"] / 9
    for (k, a), (_, b) in zip(sheets, sheets[1:]):
        s, foot = (a, b.cut[0, 0]) if k % 2 else (b, a.cut[0, -1])
        over = np.flatnonzero(s.xs > b.xs[0] - near if k % 2 else s.xs < a.xs[-1] + near)
        some = [over[0] - 1, *over] if k % 2 else [*over, over[-1] + 1]
        if foot - s.cut[0, some].max() > .004:
            p, n = _wave(s._replace(xs=s.xs[some], cut=np.stack([s.cut[0, some], np.full(len(some), foot + .015)])), 2, **look)
            m.grid(dict(rust="rust").get(s.stuff, "seam"), p[:, ::-1], -n[:, ::-1], p[:, ::-1, :2], tint=_dull(paint or s.tint))


def _dull(tint):
    """Zinc that no rain has washed is dull: as bare metal it would mirror the sky in stripes."""
    return shade(tint or "#a3a49e", .72)
