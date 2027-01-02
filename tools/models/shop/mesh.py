"""A model while it is being built: triangles in piles, one pile for each stuff they are made of.

Metres. x runs along the front, +y is the front, z is up, and 0, 0, 0 is the middle of the base at ground level.
"""
import functools
import math
import zlib
from contextlib import contextmanager

import numpy as np

from .colour import on, tint as to_tint
from .moving import Moving


def unit(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.sqrt(np.add.reduce(v * v, -1, keepdims=True)), 1e-12)


def cross(a, b):
    """np.cross for points and ways in space, without its detours. Drawing a house calls it thousands of times."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.ndim == b.ndim == 1:
        (x, y, z), (u, v, w) = a.tolist(), b.tolist()
        return np.array([y * w - z * v, z * u - x * w, x * v - y * u])
    x, y, z, u, v, w = a[..., 0], a[..., 1], a[..., 2], b[..., 0], b[..., 1], b[..., 2]
    out = np.empty(np.broadcast_shapes(a.shape, b.shape))
    out[..., 0], out[..., 1], out[..., 2] = y * w - z * v, z * u - x * w, x * v - y * u
    return out


def spin(turn=0., tip=0., lean=0.):
    """Degrees: turn about z, then tip about x, then lean about y, as a 3 x 3."""
    a, b, c = (math.radians(v) for v in (turn, tip, lean))
    z = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    x = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    y = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]])
    return z @ x @ y

SEEN = .002                    # a sheet thicker than this shows its edge

class Pile:
    """Triangles of one stuff."""

    def __init__(self):
        self.p, self.n, self.uv, self.c, self.t, self.count = [], [], [], [], [], 0

    def add(self, p, n, uv, c, t):
        self.p.append(p), self.n.append(n), self.uv.append(uv), self.c.append(c), self.t.append(t + self.count)
        self.count += len(p)

    def whole(self):
        if len(self.p) > 1:
            self.p, self.n, self.uv, self.c, self.t = ([np.concatenate(x)] for x in (self.p, self.n, self.uv, self.c, self.t))
        return self.p[0], self.n[0], self.uv[0], self.c[0], self.t[0]


class Model(Moving):
    def __init__(self, name, seed=None):
        self.name = name
        self.dice = np.random.default_rng(zlib.crc32(name.encode()) if seed is None else seed)
        self.piles = {}
        self.under = "spall"          # what shows where render has come away: "spall" is block, "spallbrick" an older house, "spallraw" bare concrete
        self.still = False          # True while pieces shall share one picture, so that the bricks of one run on in the next
        self.turned, self.moved = np.eye(3), np.zeros(3)
        self._known = None, None, False
        self._stand_still()

    def slide(self, count=2):
        """Where a piece begins in its picture: somewhere else each time, or it would show the same spots as its neighbour."""
        return self.dice.uniform(0, 5, count) * (not self.still)

    # where things go ------------------------------------------------------------------------------------------

    @contextmanager
    def at(self, x=0., y=0., z=0., turn=0., tip=0., lean=0., size=1., mirror=False):
        """Everything drawn inside stands here, turned this way. mirror flips left and right."""
        old = self.turned, self.moved
        self.moved = self.turned @ np.array([x, y, z], float) + self.moved
        self.turned = self.turned @ spin(turn, tip, lean) @ (np.diag([-1. if mirror else 1., 1., 1.]) * size)
        try:
            yield self
        finally:
            self.turned, self.moved = old

    @contextmanager
    def facing(self, origin, x, y):
        """A frame given by its origin and the ways its x and y run; z comes out of the face they make."""
        x = unit(x)
        z = unit(np.cross(x, y))
        old = self.turned, self.moved
        self.moved = self.turned @ np.asarray(origin, float) + self.moved
        self.turned = self.turned @ np.stack([x, np.cross(z, x), z], -1)
        try:
            yield self
        finally:
            self.turned, self.moved = old

    @contextmanager
    def along(self, a, b, z=0.):
        """A wall's own frame: x runs from a to b, y goes into the building (left of that way), z up.

        Walk round a building with the inside on your left and every wall faces out. Outside, x runs left to right.
        """
        way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        with self.at(a[0], a[1], z, turn=way):
            yield self

    # chance ---------------------------------------------------------------------------------------------------

    def rnd(self, a=0., b=1.):
        return float(self.dice.uniform(a, b))

    def pick(self, options):
        return options[int(self.dice.integers(len(options)))]

    def chance(self, p):
        return bool(self.dice.random() < p)

    # putting triangles down -----------------------------------------------------------------------------------

    def put(self, stuff, p, t, n=None, uv=None, tint=None, vary=0., fade=1.):
        """Corners and triangles in the frame at hand. uv in metres; tint a paint, or linear rgb for each corner.

        vary makes each piece a little lighter or darker than the next. fade is for see-through stuff only.
        """
        p, t = np.asarray(p, float).reshape(-1, 3), np.asarray(t, np.int64).reshape(-1, 3)
        if not np.isfinite(p).all():
            raise ValueError(f"{stuff}: a corner of this piece is not a number, so something was divided by nothing on the way here")
        if n is None:
            p, t, n, uv, tint = split_flat(p, t, uv, tint)
        if stuff in ("atlas_rooms", "atlas_halls") and isinstance(fade, float) and fade == 1.:
            fade = self.rnd(.02, .98)          # each window's own number: the walkthrough lights some of them at night
        n = np.asarray(n, float).reshape(-1, 3)
        uv = box_uv(p, n) if uv is None else np.asarray(uv, float).reshape(-1, 2)
        back, mirrored = self._frame()
        if mirrored:
            t = t[:, ::-1]
        way, pile = unit(n @ back), self.piles.setdefault(stuff, Pile())
        if self._part:
            self._part.spans.append((stuff, pile.count, pile.count + len(p)))
        pile.add(p @ self.turned.T + self.moved, way, uv, self._paint(len(p), on(stuff, tint), vary, fade), t)

    def _frame(self):
        """The way back out of the frame at hand, and whether it swaps left and right. Worked out once for each frame, not for each piece."""
        if self._known[0] is not self.turned:
            self._known = self.turned, np.linalg.inv(self.turned), np.linalg.det(self.turned) < 0
        return self._known[1:]

    def _paint(self, count, tint, vary, fade):
        rgba = np.ones((count, 4))
        rgba[:, :3] = tint if isinstance(tint, np.ndarray) and tint.ndim == 2 else to_tint(tint)
        if vary:
            rgba[:, :3] *= max(.2, 1 + self.dice.normal(0, vary)) * (1 + self.dice.normal(0, vary * .3, 3))
        rgba[:, 3] = fade
        return rgba

    def quads(self, stuff, q, uv=None, n=None, **look):
        """Four-cornered faces, counter-clockwise seen from outside: k x 4 x 3."""
        q = np.asarray(q, float).reshape(-1, 4, 3)
        if n is None:
            n = np.repeat(unit(cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]))[:, None], 4, 1)
        first = np.arange(len(q))[:, None] * 4
        t = np.concatenate([first + (0, 1, 2), first + (0, 2, 3)])
        self.put(stuff, q, t, n, uv, **look)

    def grid(self, stuff, p, n=None, uv=None, drop=None, **look):
        """A net of corners p[i][j]. Outside is the side where j runs left to right while i runs up.

        drop lists the columns between j and j + 1 to leave open.
        """
        p = np.asarray(p, float)
        self.put(stuff, p, net_cells(p, drop), net_normals(p) if n is None else n, uv, **look)

    def both(self, stuff, p, n=None, uv=None, drop=None, thick=.0015, under=None, rim=True, **look):
        """A net seen from both sides: canvas, a single sheet of tin, a sail. Outside as in grid; the other side lies thick behind it, in the tint under.

        Two grids back to back are cut along different diagonals and poke through each other wherever the net is hollow. Here both are cut alike.
        Where one can see how thick it is its edges are closed, unless rim=False.
        """
        p = np.asarray(p, float)
        n, t = net_normals(p) if n is None else np.broadcast_to(np.asarray(n, float), p.shape), net_cells(p, drop)
        self.put(stuff, p, t, n, uv, **look)
        self.put(stuff, p - n * thick, t[:, ::-1], -n, uv, **look | ({} if under is None else {"tint": under}))
        if thick > SEEN and rim:
            self._rim(stuff, p, p - n * thick, uv, **look)

    def _rim(self, stuff, p, back, uv, tint=None, **look):
        """Closes the edges of a sheet one can see the thickness of, except where it meets itself, as a sleeve does, or runs to a point."""
        spots = np.arange(p.shape[0] * p.shape[1]).reshape(p.shape[:2])
        each = isinstance(tint, np.ndarray) and tint.ndim == 2
        look.pop("vary", None)
        for side, other in ((spots[0], spots[-1]), (spots[:, -1], spots[:, 0]), (spots[-1, ::-1], spots[0, ::-1]), (spots[::-1, 0], spots[::-1, -1])):
            edge, across = p.reshape(-1, 3)[side], p.reshape(-1, 3)[other]
            if np.abs(edge - across).max() < 1e-4 or np.abs(edge - edge[0]).max() < 1e-4:
                continue
            both = np.concatenate([side, side])
            self.grid(stuff, np.array([back.reshape(-1, 3)[side], edge]), None, None if uv is None else np.asarray(uv, float).reshape(-1, 2)[both], tint=tint[both] if each else tint, **look)

    def place(self, kit, spots, shift=True, vary=0.):
        """Copies of another model, one at each spot (x, y, z, turn in degrees, size)."""
        for x, y, z, turn, size in (tuple(s) + (0., 1.)[len(s) - 3:] for s in spots):
            with self.at(x, y, z, turn=turn, size=size):
                slide = self.dice.uniform(0, 7, 2) if shift else np.zeros(2)
                light = max(.3, 1 + self.dice.normal(0, vary)) if vary else 1.
                for stuff, pile in kit.piles.items():
                    p, n, uv, c, t = pile.whole()
                    self.put(stuff, p, t, n, uv + slide * (not stuff.startswith("atlas")), tint=c[:, :3] * light, fade=c[:, 3])

    # looking --------------------------------------------------------------------------------------------------

    def triangles(self):
        return sum(sum(len(t) for t in pile.t) for pile in self.piles.values())

    def bounds(self):
        every = np.concatenate([p for pile in self.piles.values() for p in pile.p])
        return every.min(0), every.max(0)


def split_flat(p, t, uv, tint):
    """Every triangle gets its own corners, so each face is flat."""
    corners = t.reshape(-1)
    q = p[corners].reshape(-1, 3, 3)
    n = np.repeat(unit(cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])), 3, 0)
    each = isinstance(tint, np.ndarray) and tint.ndim == 2
    return (q.reshape(-1, 3), np.arange(len(corners)).reshape(-1, 3), n,
            None if uv is None else np.asarray(uv, float).reshape(-1, 2)[corners], tint[corners] if each else tint)


def net_cells(p, drop=None):
    """The triangles of a net of corners p[i][j], two for each cell, without the columns in drop."""
    return _cells_of(*p.shape[:2], frozenset(() if drop is None else drop))


@functools.lru_cache(4096)
def _cells_of(rows, cols, drop):
    i, j = np.meshgrid(np.arange(rows - 1), [k for k in range(cols - 1) if k not in drop], indexing="ij")
    a = (i * cols + j).ravel()
    t = np.concatenate([np.stack([a, a + 1, a + cols + 1], -1), np.stack([a, a + cols + 1, a + cols], -1)]).astype(np.int64)
    t.flags.writeable = False          # many nets share it
    return t


def net_normals(p):
    """Smooth normals for a net of corners."""
    di, dj = np.gradient(p, axis=0), np.gradient(p, axis=1)
    return unit(cross(dj, di))


def box_uv(p, n):
    """Pictures laid on from the side a face looks to, in metres: across and up for walls, x and y for floors."""
    big = np.abs(n).argmax(1)
    side = np.where(n[np.arange(len(n)), big] < 0, -1., 1.)
    u = np.where(big == 0, p[:, 1] * side, np.where(big == 1, -p[:, 0] * side, p[:, 0]))
    return np.stack([u, np.where(big == 2, p[:, 1], p[:, 2])], -1)
