"""Walls that bend: round corners, bows and round towers, and what follows them: painted lines, windows that run round the bend, thin slabs over them, parapets, ship's
rails, banisters, flower beds. For hotels and houses of the thirties, stair towers, lighthouses.

A wall follows a Way: a line seen from above, its outside on the right hand as for Model.along. Way([(0, 0), (6, 0, 1.5), (6, 4)]) has a round corner of 1.5 m, and wherever
a way is asked for, the list of its corners will do. s is how far along it a thing is, in metres. Streaks and splash round it: wear.wrap(m, kind, way.line(), z, h).
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import Model
from shop.outline import lines
from shop.solids import lathe, rod, sweep, tube

from .modern import bars
from .mouldings import blocks
from .porch import TURNED
from .rooms import cell, one_room, pane
from .wear import SPLASH, STREAKS

BOW = ((0., 0.), (4., 0., 1.4), (4., 3.))


class Way:
    """The line a wall follows, seen from above, its outside to the right as one walks it. corners are (x, y) or (x, y, radius of the bend there); step is how many degrees
    one piece of a bend may turn."""

    def __init__(self, corners, step=11.5):
        at = [np.array(c[:2], float) for c in corners]
        p, n = [], []
        for k, c in enumerate(corners):
            ways = [_unit(at[j + 1] - at[j]) for j in (k - 1, k) if 0 <= j < len(at) - 1]      # the legs that meet here: two, or one at an end
            if len(ways) == 2 and len(c) > 2 and c[2]:
                points, out = _bend(at[k], *ways, c[2], step)
                p += points
                n += out
            else:
                p += [at[k]] * len(ways)
                n += [_right(d) for d in ways]
        self._lay(p, n)

    def _lay(self, p, n):
        self.p, self.n = np.array(p), np.array(n)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.long = float(self.s[-1])
        self.sharp = [float(a) for a, b in zip(self.s, self.s[1:]) if b - a < 1e-6]

    @classmethod
    def arc(cls, r, a=0., b=360., x=0., y=0., steps=12):
        """A way along a circle, from a to b degrees: 0 is +x, 90 is +y."""
        way = cls([(0, 0), (1, 0)])
        t = np.radians(np.linspace(a, b, steps + 1))
        out = np.column_stack([np.cos(t), np.sin(t)])
        way._lay(out * r + (x, y), out)
        return way

    def legs(self):
        """Its straight pieces: where each begins and ends along the way, and the number of its first end."""
        return [(a, b, k) for k, (a, b) in enumerate(zip(self.s, self.s[1:])) if b - a > 1e-6]

    def near(self, x, y):
        """How far along the way one comes closest to a spot."""
        best = []
        for a, b, k in self.legs():
            p, q = self.p[k], self.p[k + 1]
            t = float(np.clip((np.array([x, y]) - p) @ (q - p) / (b - a) ** 2, 0, 1))
            best.append((float(np.linalg.norm(p + (q - p) * t - (x, y))), a + (b - a) * t))
        return min(best)[1]

    def at(self, s):
        """The point there and the way out from it."""
        k = int(np.clip(np.searchsorted(self.s, s, "right") - 1, 0, len(self.s) - 2))
        long = self.s[k + 1] - self.s[k]
        t = (s - self.s[k]) / long if long > 1e-6 else 0.
        return self.p[k] + (self.p[k + 1] - self.p[k]) * t, _unit(self.n[k] + (self.n[k + 1] - self.n[k]) * t)

    def frame(self, m, s, z=0.):
        """The wall's own frame at s, for a window or a lamp: with way.frame(m, 2.5, .9): Window().draw(m). Its hole in bent() is (s - w / 2, z, s + w / 2, z + h)."""
        p, n = self.at(s)
        return m.at(*p, z, turn=math.degrees(math.atan2(n[0], -n[1])))

    def marks(self, s0=0., s1=None, gap=99., near=0.):
        """Where a thing that follows the way from s0 to s1 has to bend, or to have a post: no two further apart than gap. near adds two more so close to each sharp corner,
        which keeps the light of a smooth sweep from running round it."""
        s1 = self.long if s1 is None else s1
        bends = np.unique(np.round(np.r_[self.s, np.add.outer(self.sharp, (-near, near)).ravel()], 6))
        ends = [s0, *bends[(bends > s0 + .04) & (bends < s1 - .04)], s1]
        return np.concatenate([lines(a, b, gap)[:-1] for a, b in zip(ends, ends[1:])] + [[s1]])

    def line(self, s0=0., s1=None, out=0., gap=99., near=0.):
        """Points along it, moved out by so much."""
        found = []
        for s in self.marks(s0, s1, gap, near):
            p, n = self.at(s)
            for k in np.flatnonzero(np.abs(self.s - s) < 1e-5)[:-1]:       # on a sharp corner the two sides meet where both stand out by as much
                both = self.n[k] + self.n[k + 1]
                n = both * 2 / (both @ both)
            found.append(tuple(p + n * out))
        return found


def _way(corners):
    return corners if isinstance(corners, Way) else Way(corners)


def _bend(corner, before, after, r, step):
    """A round corner between two directions: its points, and the way out from each."""
    turn = math.atan2(before[0] * after[1] - before[1] * after[0], before @ after)
    hand = math.copysign(1, turn)
    middle = corner - before * r * math.tan(abs(turn) / 2) - hand * r * _right(before)
    a = np.linspace(0, turn, max(2, round(abs(math.degrees(turn)) / step)) + 1)
    out = [_right(np.array([before[0] * math.cos(t) - before[1] * math.sin(t), before[0] * math.sin(t) + before[1] * math.cos(t)])) for t in a]
    return [middle + hand * r * v for v in out], out


def _unit(v):
    return np.asarray(v, float) / max(1e-9, float(np.linalg.norm(v)))


def _right(d):
    return np.array([d[1], -d[0]])


# walls along a way --------------------------------------------------------------------------------------------

def bent(m, way=BOW, z0=0., z1=3., gaps=(), tint="white", stripes=(), stuff="stucco", s0=0., s1=None, cut=1.6, vary=0.):
    """A wall along a way, smooth round its bends. gaps are left open: (s0, z0, s1, z1). stripes are painted round it: (from, to, paint). 2 triangles for each piece
    between the lines of gaps, bends and stripes."""
    way = _way(way)
    zs = _cuts(z0, z1, [z for piece in (*gaps, *stripes) for z in _heights(piece)], cut)
    k, t0, t1, p, r, lo, hi = np.array(_pieces(way, gaps, zs, s0, way.long if s1 is None else s1, cut)).T
    (u, nu), (v, nv) = _along(way, k.astype(int), t0), _along(way, k.astype(int), t1)
    q = np.stack([np.column_stack(c) for c in ((u, lo), (v, lo), (v, hi), (u, hi))], 1)
    n = np.stack([np.column_stack([c, 0 * lo]) for c in (nu, nv, nv, nu)], 1)
    uv = np.stack([np.column_stack(c) for c in ((p, lo), (r, lo), (r, hi), (p, hi))], 1)
    first = 4 * np.arange(len(q))[:, None]
    m.put(stuff, q.reshape(-1, 3), np.hstack([first + (0, 1, 2), first + (0, 2, 3)]).reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2) + m.dice.uniform(0, 5, 2),
          tint=np.repeat([_striped(stripes, z, tint) for z in (lo + hi) / 2], 4, 0), vary=vary)


def _pieces(way, gaps, zs, s0, s1, cut):
    """The pieces of a wall that stand between its gaps: the number of the leg, where on it a piece begins and ends (0 to 1), the same along the whole way, its foot and its head."""
    found = []
    for a, b, k in way.legs():
        lo, hi = max(a, s0), min(b, s1)
        ss = _cuts(lo, hi, [g[j] for g in gaps for j in (0, 2)], cut) if hi - lo > 1e-4 else ()
        for p, r in zip(ss, ss[1:]):
            found += [(k, (p - a) / (b - a), (r - a) / (b - a), p, r, *band) for band in zip(zs, zs[1:]) if not _in_gap(gaps, (p + r) / 2, sum(band) / 2)]
    return found


def _along(way, k, t):
    """Points on the legs k of a way, t of the way from one end to the other, and the way out from each."""
    out = way.n[k] + (way.n[k + 1] - way.n[k]) * t[:, None]
    return way.p[k] + (way.p[k + 1] - way.p[k]) * t[:, None], out / np.linalg.norm(out, axis=1)[:, None]


def _heights(piece):
    """Between which heights a gap (s0, z0, s1, z1) or a stripe (from, to, paint) lies."""
    return piece[1::2] if len(piece) == 4 else piece[:2]


def _in_gap(gaps, s, z):
    return any(g[0] < s < g[2] and g[1] < z < g[3] for g in gaps)


def _striped(stripes, z, tint):
    """The paint of a wall at that height."""
    return light(next((paint for low, top, paint in stripes if low < z < top), tint))


def _cuts(a, b, more, step):
    """The heights or lengths between a and b at which a wall is cut: at all of more, and not further apart than step."""
    ends = [a, *sorted({round(v, 4) for v in more if a + .004 < v < b - .004}), b]
    return np.concatenate([lines(p, q, step)[:-1] for p, q in zip(ends, ends[1:])] + [[b]])


def ribbon(m, way=BOW, s0=1., s1=None, z0=.9, z1=2.3, room="living", tint="white", trim="white", rows=2, bay=1.05, deep=.13, wide=.045, foot=.06, stuff="stucco"):
    """A window that follows the wall round its bend, in a gap (s0, z0, s1, z1) of bent(): flat sheets between uprights, level bars right round, one room behind it all.
    36 triangles a sheet. rows of lights, bay the longest sheet, foot how high the solid part at the bottom is (a door's .3); trim and stuff for the wall's own edge round it."""
    way = _way(way)
    s1 = way.long - 1. if s1 is None else s1
    front, back = (np.array(way.line(s0, s1, off, bay)) for off in (0., -deep))
    _reveal(m, front, back, z0, z1, trim, stuff)
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(back, axis=0), axis=1))]
    place, tone = cell(m, room), m.rnd(.8, 1.)
    with one_room(m, (*front[0], *front[-1])):                             # its sheets light up together at night
        for a, b, p, q in zip(back, back[1:], far, far[1:]):
            with m.along(a, b):
                pane(m, place, 0, z0, q - p, z1, (-p, z0, far[-1] - p, z1), 0., tone)
                thin = min(wide, .4 * max(0., q - p - .2))                 # in a tight bend the uprights are thinner, or there are none
                bars(m, "gloss", [(0, z0, thin, z1), (q - p - thin, z0, q - p, z1)] if thin else (), -.05, 0, "tb", tint=tint)
    zs = np.linspace(z0 + foot, z1 - .05, rows + 1)
    for low, top in [(z0, z0 + foot), (z1 - .05, z1), *((z - .014, z + .014) for z in zs[1:-1])]:
        _swept(m, "gloss", [(-deep, low), (.045 - deep, low), (.045 - deep, top), (-deep, top)], way, s0, s1, 0., False, "", limit=30, tint=tint)


def _reveal(m, front, back, z0, z1, tint, stuff):
    """What shows of a wall's thickness round such a window: its sill, its head and both ends."""
    up = lambda p, z: np.column_stack([p, np.full(len(p), z)])
    a, b, c, d = up(front, z0), up(back, z0), up(front, z1), up(back, z1)
    q = [*np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), *np.stack([c[1:], c[:-1], d[:-1], d[1:]], 1), np.stack([a[0], b[0], d[0], c[0]]), np.stack([b[-1], a[-1], c[-1], d[-1]])]
    m.quads(stuff, q, tint=tint)


def brow(m, way=BOW, s0=0., s1=None, z=2.5, out=.55, thick=.16, tint="white", stuff="stucco", closed=False):
    """A thin slab over windows that goes round the bend with them and throws their shade. 10 triangles for each piece of the way. In an inner corner out has to be less
    than the radius of the bend, or the corner sharp."""
    e = min(.03, .35 * thick)          # its edges are rounded off
    _swept(m, stuff, [(-.03, 0), (out - e, e / 2), (out, 1.5 * e), (out, thick - e), (out - e, thick), (-.03, thick + .035)], way, s0, s1, z, closed, "all", limit=50, tint=tint)


def parapet(m, way=BOW, z=3., drop=.5, thick=.16, high=.06, out=.035, tint="white", s0=0., s1=None, stuff="stone", caps="all", closed=False):
    """The coping of a wall that stands up past its roof, and its inner side down by drop to that roof. 8 triangles for each piece."""
    _swept(m, stuff, [(-.01, -.02), (out, -.02), (out, high), (out - thick, high), (out - thick, -drop)], way, s0, s1, z, closed, caps, limit=40, tint=tint)


def _clear(way, outs):
    """How close to a way's sharp corners the next points of a thing may be that reaches from the least of outs to the greatest: as far off as it stands out to the inner
    side of a corner, or its ends would cross there."""
    near = [.12]
    for k in np.flatnonzero(np.diff(way.s) < 1e-6):
        (a, b), (c, d) = way.n[k], way.n[k + 1]
        near.append(1.05 * (-min(outs) if a * d > b * c else max(outs)))
    return max(near)


def _swept(m, stuff, outline, way, s0, s1, z, closed, caps, **look):
    """An outline drawn along a way, its light smooth round the bends and sharp at the corners."""
    way = _way(way)
    path = way.line(s0, s1, near=_clear(way, [x for x, _ in outline]))
    path = path[:-1] if closed else path
    sweep(m, stuff, outline, [(*p, z) for p in path], closed=closed, smooth=True, ring_closed=False, caps="" if closed else caps, cut=9., **look)


def shiprail(m, way=BOW, z=0., high=1., rows=3, tint="white", r=.024, post=1.5, s0=0., s1=None, out=0.):
    """A liner's rail along a way: a broad hand rail, thinner bars under it, and stanchions. 14 triangles for each bar and bend, 12 a stanchion."""
    way = _way(way)
    s1 = way.long if s1 is None else s1
    path = way.line(s0, s1, out)
    for row in range(rows):
        h = high * (1 - row / rows * .9)
        tube(m, "steel", [(x, y, z + h) for x, y in path], r if row == 0 else r * .62, 6, tint=tint)
    for s in np.linspace(s0, s1, max(1, round((s1 - s0) / post)) + 1):
        p, n = way.at(s)
        rod(m, "steel", (*(p + n * out), z), (*(p + n * out), z + high), r * .85, 6, end="none", tint=tint)


def banister(m, way=BOW, z=0., s0=0., s1=None, high=.9, gap=.165, tint="white", top=None, turned=True, r=.027, out=0., plain=False):
    """A porch's wooden rail that goes round a curve with its way: a moulded hand rail in the colour top, a foot rail, and turned balusters or, with turned=False, square
    ones. 650 triangles a metre, plain 360, square 100. The rest of a porch with a round corner: columns at way.at(s)[0], orders.entablature(m, way.line(), half=.1) on
    them, a floor and a ceiling by porch_more.decking and ceiling, whose outline is way.line(out=.15) and the corners of the house, and roofs.cover piece by piece."""
    way = _way(way)
    s1 = way.long if s1 is None else s1
    path, half = [(*p, z) for p in way.line(s0, s1, out, near=.06)], [(.028, -.1), (.028, -.045), (.052, -.045), (.052, -.014), (.036, 0)]
    hand = [(x, high + y) for x, y in half + [(-x, y) for x, y in half[::-1]]]
    for shape, paint in ((hand, top or tint), ([(-.032, .085), (.032, .085), (.032, .15), (-.032, .15)], tint)):
        sweep(m, "gloss", shape, path, smooth=True, limit=50, cut=9., tint=paint, vary=.02)
    n = max(1, round((s1 - s0) / gap))
    stands = [way.at(s0 + (s1 - s0) * (k + .5) / n) for k in range(n)]
    m.place(_baluster(high - .244, r, tint, turned, plain), [(*(p + q * out), z + .147, math.degrees(math.atan2(q[0], -q[1]))) for p, q in stands], vary=.03)


def _baluster(tall, r, tint, turned, plain):
    kit = Model("baluster", 3)
    if turned:
        lathe(kit, "gloss", np.array(TURNED)[[0, 2, 3, 4, 6, 8] if plain else slice(None)] * (r, tall), seg=5 if plain else 6, limit=60, tint=tint)
    else:
        blocks(kit, "gloss", (-.017, -.017, 0), (.017, .017, tall), "kflr", tint)
    return kit


def bed(m, way=BOW, s0=0., s1=None, wide=.8, high=.22, z=0., tint="white", earth="#6a5440", stuff="stone", free=False, gap=.75):
    """A flower bed that follows a wall, its kerb round both ends of it, or with free round all of it. Gives back spots to plant, gap apart. 30 triangles for each piece."""
    way = _way(way)
    s1 = way.long if s1 is None else s1
    near, far, rim = (np.array(way.line(s0, s1, off, 1.2)) for off in (0., wide - .06, wide))
    a, b = (np.column_stack([q, np.full(len(q), z + high * .7)]) for q in (near, far))
    m.quads("stucco", np.stack([b[:-1], b[1:], a[1:], a[:-1]], 1), tint=earth)
    path = [near[0], *rim, near[-1], *(near[-2:0:-1] if free else ())]
    sweep(m, stuff, [(0, 0), (0, high - .02), (-.02, high), (-.12, high), (-.12, high * .6)], [(*p, z) for p in path], closed=free, ring_closed=False, caps="", cut=3., limit=50, tint=tint)
    return [p + n * wide * .48 for p, n in map(way.at, np.linspace(s0 + .45, s1 - .45, max(2, round((s1 - s0) / gap))))]


# round towers -------------------------------------------------------------------------------------------------

def shaft(m, profile=((0., 2.4), (8., 1.9)), holes=(), x=0., y=0., z=0., stuff="smooth", tint="white", deep=.3, stripes=(), spiral=None, cols=48, cut=1., jamb=None):
    """The wall of a round tower that may lean, swell and flare: one skin from foot to top, cut round its openings, whose sides go straight in. 100 triangles a metre.

    profile is (height, radius) from the foot up. holes are (turn, sill, width, height) or (turn, sill, Window(case="none")), which is drawn in it too; turn as in m.at: 180
    looks to the front. deep is how far their sides go in, jamb their paint. stripes are painted round it, (from, to, paint); spiral=(6., ("white", "red")) winds
    them up like a barber's pole, 6 m a turn. cols=24, cut=3. makes a light one. on_shaft() is the frame of what hangs on it, girdle() its dirt."""
    holes = [_hole(h) for h in holes]
    levels = lines(profile[0][0], profile[-1][0], cut, _heights_of(profile, holes, stripes))
    r = np.interp(levels, *np.array(profile, float).T)
    az, spans = _columns(levels, r, holes, cols)
    n = np.stack([np.sin(az), -np.cos(az), np.repeat(-np.gradient(r, levels)[:, None], cols + 1, 1)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    p = np.stack([r[:, None] * np.sin(az), -r[:, None] * np.cos(az), np.repeat(levels[:, None], cols + 1, 1)], -1)
    uv = np.stack([az * r.mean(), p[..., 2]], -1) + m.dice.uniform(0, 5, 2)
    with m.at(x, y, z):
        for i, mid in enumerate((levels[1:] + levels[:-1]) / 2):
            drop = _open_columns(holes, spans, mid)
            row = p[i:i + 2], n[i:i + 2], uv[i:i + 2]
            if spiral:
                _wound(m, stuff, *row, az[i:i + 2], levels[i:i + 2], drop, *spiral)
            else:
                m.grid(stuff, *row, drop=drop or None, tint=_striped(stripes, mid, tint))
        for h, span in zip(holes, spans):
            _opening(m, profile, p, levels, h, span, deep, stuff, jamb or tint)


def _open_columns(holes, spans, z):
    """The squares of a shaft's net that are holes at a height."""
    return [j for h, span in zip(holes, spans) if h[1] < z < h[1] + h[3] for j in range(*span)]


def _hole(h):
    """A hole as its turn, sill, width, height and what is to be drawn in it."""
    return (*h[:2], h[2].w, h[2].h, h[2]) if len(h) == 3 else (*h, None)


def _heights_of(profile, holes, stripes):
    """Every height at which a shaft's net has to be cut."""
    return [z for z, _ in profile] + [v for h in holes for v in (h[1], h[1] + h[3])] + [v for s in stripes for v in s[:2]]


def on_shaft(m, profile, turn=180., z=0., h=0., deep=0., lean=False):
    """A wall's own frame on a shaft(): x along it, upright, its face at the height z + h / 2, or so deep in it. For lamps, signs, steps before the door.
    lean=True tips it to lie along the wall from z to z + h, for a long sign, a stain or a ladder on a tower that narrows."""
    line = np.array(profile, float).T
    r, low, high = (float(np.interp(v, *line)) for v in (z + h / 2, z, z + (h or .5)))
    if lean:
        r = low
    return m.at((r - deep) * math.sin(math.radians(turn)), (deep - r) * math.cos(math.radians(turn)), z, turn=turn, tip=math.degrees(math.atan2(high - low, h or .5)) if lean else 0.)


def _columns(levels, r, holes, cols):
    """The angles at which a shaft's net is cut, row by row, and between which two columns each hole lies. Beside a hole those two step aside to its edges. The net's seam
    lies where no hole is near."""
    free = [min([abs((turn - t[0] + 180) % 360 - 180) for t in holes] or [0]) for turn in range(0, 360, 15)]
    first, step = math.radians(15 * int(np.argmax(free))), 2 * math.pi / cols
    az, spans = np.repeat(first + np.arange(cols + 1)[None] * step, len(levels), 0), []
    for turn, low, w, h, _ in holes:
        mid = (math.radians(turn) - first) % (2 * math.pi) + first
        rows = (levels > low - .001) & (levels < low + h + .001)
        reach = np.arcsin(w / 2 / r[rows])
        a = int(round((mid - reach.mean() - first) / step))
        b = max(int(round((mid + reach.mean() - first) / step)), a + 1)
        az[rows, a], az[rows, b] = mid - reach, mid + reach
        inner = (np.arange(a + 1, b) - a) / (b - a)
        az[np.ix_(rows, range(a + 1, b))] = (mid - reach)[:, None] + 2 * reach[:, None] * inner
        spans.append((a, b))
    return az, spans


def _opening(m, profile, p, levels, hole, span, deep, stuff, tint):
    """The sides of a hole in a shaft, from where its skin stands at their edge to one flat plane, and what belongs in it."""
    turn, low, _, h, unit = hole
    rows = np.flatnonzero((levels > low - .001) & (levels < low + h + .001))
    r = float(np.interp(low + h / 2, *np.array(profile, float).T))
    (a, b), way = span, np.array([-math.sin(math.radians(turn)), math.cos(math.radians(turn)), 0])
    for edge in (p[rows[0], a:b + 1], p[rows, b], p[rows[-1], a:b + 1][::-1], p[rows, a][::-1]):
        far = edge + way * (deep - r - edge @ way)[:, None]
        m.quads(stuff, np.stack([edge[:-1], edge[1:], far[1:], far[:-1]], 1), tint=tint)
    if unit:
        with on_shaft(m, profile, turn, low, h, deep):
            unit.draw(m)


def _wound(m, stuff, p, n, uv, az, z, drop, pitch, paints):
    """One row of a shaft in stripes that wind up it: every square of its net cut along the lines between two paints."""
    s = (az / (2 * math.pi) + z[:, None] / pitch) * len(paints)
    points, cells, tints, count = [], [], [], 0
    for j in set(range(p.shape[1] - 1)) - set(drop):
        corner = lambda v: np.array([v[0, j], v[0, j + 1], v[1, j + 1], v[1, j]])
        own = corner(s)
        for k in range(math.floor(own.min() + 1e-6), math.ceil(own.max() - 1e-6)):
            w = _between(own, k, k + 1)
            points.append(w @ np.column_stack([corner(p), corner(n), corner(uv)]))
            cells += [(count, count + i, count + i + 1) for i in range(1, len(w) - 1)]
            tints.append(np.tile(light(paints[k % len(paints)]), (len(w), 1)))
            count += len(w)
    v = np.vstack(points)
    m.put(stuff, v[:, :3], cells, v[:, 3:6], v[:, 6:], tint=np.vstack(tints))


def _between(s, low, high):
    """What is left of a square, as shares of its four corners, where a value that is s at the corners lies between low and high."""
    w = np.eye(4)
    for sign, edge in ((1, low), (-1, high)):
        v, out = (w @ s - edge) * sign, []
        for a, b, p, q in zip(v, np.roll(v, -1), w, np.roll(w, -1, 0)):
            if a > -1e-7:
                out.append(p)
            if min(a, b) < -1e-7 and max(a, b) > 1e-7:
                out.append(p + (q - p) * a / (a - b))
        w = np.array(out)
    return w


def girdle(m, profile=((0., 2.4), (8., 1.9)), kind="streaks", at=8., h=2., strength=.6, holes=(), x=0., y=0., z=0., cols=48, tint=None):
    """Streaks down from the height at, or splash up from it, right round a shaft() of the same profile: wear.wrap for a wall that leans. 200 triangles; it leaves out
    the holes it meets."""
    (v0, v1), low = (STREAKS, at - h) if kind == "streaks" else (SPLASH, at)
    zs, rs = np.array(profile, float).T
    rows, a = lines(low, low + h, h / 2, zs), np.linspace(0, 2 * np.pi, cols + 1)
    r = np.interp(rows, zs, rs)[:, None] + .006
    net = np.stack([r * np.sin(a), -r * np.cos(a), np.repeat(rows[:, None], cols + 1, 1)], -1)
    n = np.stack([np.sin(a), -np.cos(a), 0 * a], -1)
    turns = max(1, round(2 * np.pi * float(r.mean()) / h / 4))
    uv = np.stack(np.broadcast_arrays(a / (2 * np.pi) * turns + m.rnd(), v0 + .004 + (rows[:, None] - low) / h * (v1 - v0 - .008)), -1)
    with m.at(x, y, z):
        for i, mid in enumerate((rows[1:] + rows[:-1]) / 2):
            m.grid("atlas_grime", net[i:i + 2], np.broadcast_to(n, net[i:i + 2].shape), uv[i:i + 2], drop=_met(holes, rows[i:i + 2], a, float(r.mean())) or None, tint=tint, fade=strength)


def _met(holes, rows, a, r):
    """The columns of a girdle that would hang in front of a hole."""
    found = []
    for turn, low, w, h, _ in map(_hole, holes):
        if low < rows[1] and low + h > rows[0]:
            off = abs(((a[1:] + a[:-1]) / 2 - math.radians(turn) + math.pi) % (2 * math.pi) - math.pi) * r
            found += np.flatnonzero(off < w / 2 + (a[1] - a[0]) * r / 2).tolist()
    return sorted(set(found))
