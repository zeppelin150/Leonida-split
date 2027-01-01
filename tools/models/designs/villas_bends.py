"""Walls that bend, for the captain's villa: a line seen from above with round corners, and what follows it: walls with painted lines, windows that run round the bend, thin
slabs over them, parapets, rails and flower beds."""
import math

import numpy as np

from parts.modern import bars
from parts.rooms import one_room, pane
from shop.colour import tint as light
from shop.outline import lines
from shop.solids import rod, sweep, tube

from .villas_rooms import rooms
from .villas_shell import FLOOR


class Way:
    """The line a wall follows, seen from above and with its outside to the right as one walks it. corners are (x, y) or (x, y, radius of the bend there)."""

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
        self.p, self.n = np.array(p), np.array(n)
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.long = float(self.s[-1])

    def legs(self):
        """Its straight pieces: where each begins and ends along the way, and the numbers of its two ends."""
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

    def marks(self, s0, s1, gap=99.):
        """Where a thing that follows the way from s0 to s1 has to bend, or to have a post: no two further apart than gap."""
        inner = [s for s in self.s if s0 + .04 < s < s1 - .04]
        ends = [s0, *[s for k, s in enumerate(inner) if k == 0 or s - inner[k - 1] > 1e-6], s1]
        return np.concatenate([lines(a, b, gap)[:-1] for a, b in zip(ends, ends[1:])] + [[s1]])

    def line(self, s0=0., s1=None, out=0., gap=99.):
        """Points along it, moved out by so much."""
        return [tuple(p + n * out) for p, n in map(self.at, self.marks(s0, self.long if s1 is None else s1, gap))]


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


def bent(m, way, z0, z1, gaps=(), tint="white", stripes=(), stuff="stucco", s0=0., s1=None, cut=1.6, vary=.0):
    """A wall along a way, smooth round its bends. gaps are left open: (s0, z0, s1, z1). stripes are painted round it: (from, to, paint). 2 triangles for each
    piece between the lines of gaps, bends and stripes."""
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


def ribbon(m, way, s0, s1, z0, z1, plan, storey, tint="white", trim="white", rows=2, bay=1.05, deep=.13, wide=.045, foot=.06):
    """A window that follows the wall round its bend: flat sheets between uprights, level bars right round. plan are the rooms behind it from left to right (see
    villas_rooms.rooms), storey their floor and their ceiling. foot is how high the solid part at a door's foot is. 45 triangles a sheet."""
    marks = way.marks(s0, s1, bay)
    front, back = (np.array([p + n * off for p, n in map(way.at, marks)]) for off in (0., -deep))
    reveal(m, front, back, z0, z1, trim)
    far = s0 + np.r_[0, np.cumsum(np.linalg.norm(np.diff(back, axis=0), axis=1))]
    for a, b, p, q, (place, whole, tone) in zip(back, back[1:], far, far[1:], rooms(m, plan, far, *storey)):
        with one_room(m, whole), m.along(a, b):                  # a room's sheets light up together at night
            pane(m, place, 0, z0, q - p, z1, (whole[0] - p, whole[1], whole[2] - p, whole[3]), 0., tone)
            _sheet(m, q - p, z0, z1, rows, tint, wide, foot)


def _sheet(m, long, z0, z1, rows, tint, wide, foot):
    """The woodwork of one sheet: an upright at each end, a foot, a head and level bars between them."""
    zs = np.linspace(z0 + foot, z1 - .05, rows + 1)
    bars(m, "gloss", [(0, z0, wide, z1), (long - wide, z0, long, z1)], -.05, 0, "tb", tint=tint)
    bars(m, "gloss", [(wide, z0, long - wide, z0 + foot), (wide, z1 - .05, long - wide, z1), *[(wide, z - .014, long - wide, z + .014) for z in zs[1:-1]]], -.045, 0, "lr", tint=tint)


def reveal(m, front, back, z0, z1, tint):
    """What shows of a wall's thickness round such a window: its sill, its head and both ends."""
    up = lambda p, z: np.column_stack([p, np.full(len(p), z)])
    a, b, c, d = up(front, z0), up(back, z0), up(front, z1), up(back, z1)
    q = [*np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), *np.stack([c[1:], c[:-1], d[:-1], d[1:]], 1), np.stack([a[0], b[0], d[0], c[0]]), np.stack([b[-1], a[-1], c[-1], d[-1]])]
    m.quads("stucco", q, tint=tint)


def brow(m, way, s0, s1, z, out=.55, thick=.16, tint="white", stuff="stucco", closed=False):
    """A thin slab over windows that goes round the bend with them and throws their shade. 10 triangles for each piece of the way."""
    line = way.line(s0, s1)
    sweep(m, stuff, [(-.03, 0), (out - .03, .015), (out, .045), (out, thick - .03), (out - .03, thick), (-.03, thick + .035)], [(*p, z) for p in line], closed=closed, smooth=True, ring_closed=False, caps="all",
          cut=9., limit=50, tint=tint)


def parapet(m, way, z, drop, thick=.16, high=.06, out=.035, tint="white", s0=0., s1=None, stuff="stone", caps="all"):
    """The coping of a wall that stands up past its roof, and its inner side down to that roof. 8 triangles for each piece."""
    sweep(m, stuff, [(-.01, -.02), (out, -.02), (out, high), (out - thick, high), (out - thick, -drop)], [(*p, z) for p in way.line(s0, s1)], smooth=True, ring_closed=False, caps=caps, cut=9., limit=40, tint=tint)


def ship_rail(m, way, z, high=1., rows=3, tint="white", r=.024, post=1.5, s0=0., s1=None, out=0.):
    """A liner's rail along a way: a broad hand rail, thinner bars under it, and stanchions. 14 triangles for each bar and bend."""
    s1 = way.long if s1 is None else s1
    path = way.line(s0, s1, out)
    for row in range(rows):
        h = high * (1 - row / rows * .9)
        tube(m, "steel", [(x, y, z + h) for x, y in path], r if row == 0 else r * .62, 6, tint=tint)
    for s in np.linspace(s0, s1, max(1, round((s1 - s0) / post)) + 1):
        p, n = way.at(s)
        rod(m, "steel", (*(p + n * out), z), (*(p + n * out), z + high), r * .85, 6, end="none", tint=tint)


def skirt(m, way, s0, s1, wide=.8, high=.22, z=FLOOR, tint="white", earth="#6a5440", stuff="stone", free=False, gap=.75):
    """A flower bed that follows a wall, its kerb round both ends of it, or with free round all of it. Gives back spots to plant, gap apart."""
    marks = way.marks(s0, s1, 1.2)
    ends = [way.at(s) for s in marks]
    near, far = (np.array([(*(p + n * off), z + high * .7) for p, n in ends]) for off in (0., wide - .06))
    m.quads("stucco", np.stack([far[:-1], far[1:], near[1:], near[:-1]], 1), tint=earth)
    path = [ends[0][0], *[p + n * wide for p, n in ends], ends[-1][0], *([p for p, _ in ends[-2:0:-1]] if free else ())]
    sweep(m, stuff, [(0, 0), (0, high - .02), (-.02, high), (-.12, high), (-.12, high * .6)], [(*p, z) for p in path], closed=free, ring_closed=False, caps="", cut=3., limit=50, tint=tint)
    return [p + n * wide * .48 for p, n in map(way.at, np.linspace(s0 + .45, s1 - .45, max(2, round((s1 - s0) / gap))))]


def round_arc(r, a, b, x=0., y=0., steps=12):
    """A way along part of a circle, from a to b degrees."""
    way = Way([(0, 0), (1, 0)])
    t = np.radians(np.linspace(a, b, steps + 1))
    way.n = np.column_stack([np.cos(t), np.sin(t)])
    way.p = way.n * r + (x, y)
    way.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(way.p, axis=0), axis=1))]
    way.long = float(way.s[-1])
    return way
