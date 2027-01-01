"""What a hundred years do to walls and floors: render that has come off in sheets, salt on old brick, bricks underfoot that were lifted and laid again. Walls are
drawn in their own frame, x along, z up and outside towards -y, as in walls.py."""
import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import unit
from shop.outline import area, clip, lines

from .walls import carried, render
from .wear import band


def peeled(m, outline, holes=(), tint="stucco", under="coral", under_tint=None, gone=.3, spots=(), thick=.022, stuff="stucco", age=.5, corners=(True, True), step=.17,
           plain=False):
    """A wall whose render has come off in sheets, a broken edge as thick as a finger round every bare place and the old stones or bricks behind. 45 triangles a
    square metre, plain 15. Like walls.render, and for that; walls.render itself has the small spots.

    gone is the share of the wall that is bare. It falls off where damp gets in: at the foot, under the eaves, below the corners of openings, and surely in spots, each
    (x, z, half width, half height). under: coral, brick, whitebrick, block, ashlar. corners tells whether the wall ends at a corner of the house to the left and the
    right, where the render of two sides has to meet. Casings stand 36 mm out of a wall and clear of it."""
    render(m, outline, holes, under_tint, under, age)
    thick = min(thick, .006) if plain else thick
    shape, face = _reaching(outline, corners, thick - .001), -thick - .001
    holes = [(a - .003, b - .003, c + .003, d + .003) for a, b, c, d in holes]          # its edge keeps clear of the casing's
    xs, zs = (lines(shape[:, k].min(), shape[:, k].max(), step * (1 + plain), np.ravel([(h[k], h[k + 2]) for h in holes])) for k in (0, 1))
    hold = _hold(m, xs, zs, holes, spots, gone)
    pieces, rim = _coat(xs, zs, hold, _open(xs, zs, holes), 3 if plain else 5)
    tone, slide = lambda p: light(tint) * (1 - .24 * noise(np.insert(p, 1, 0, 1), .8, 5))[:, None], m.slide()
    for alike in _sorted(pieces, shape):
        _pieces(m, stuff, alike, -thick, tone, slide)
    if not plain:
        _broken(m, stuff, rim + _ends(xs, zs, hold, holes) + _slopes(xs, zs, hold, shape), shape, outline, thick, tone)
    (x0, z0), x1 = shape.min(0), shape[:, 0].max()
    band(m, "splash", x0, x1, z0, .7, .55 + .4 * age, face, holes)
    band(m, "streaks", x0, x1, shape[shape[:, 0] < x0 + 1e-6][:, 1].max(), 1.4, .25 + .5 * age, face, holes)


def _reaching(outline, corners, by):
    """The shape of a wall, a little longer where it ends at a corner of the house: as far as the face of the render on the next side."""
    shape = np.array(outline, float)
    left, right = (1. * (np.abs(shape[:, 0] - end) < 1e-6) for end in (shape[:, 0].min(), shape[:, 0].max()))
    shape[:, 0] += by * (right * bool(corners[1]) - left * bool(corners[0]))
    return shape


def _sorted(pieces, shape):
    """What of the pieces lies in the wall, those with the same number of corners together."""
    inside = [q for q in (np.array(clip(p, shape)) for p in pieces) if len(q) > 2 and area(q) > 1e-6]
    return [np.array([q for q in inside if len(q) == n]) for n in sorted({len(q) for q in inside})]


def _open(xs, zs, holes):
    """Which squares of the net lie in an opening."""
    x, z = np.meshgrid((xs[1:] + xs[:-1]) / 2, (zs[1:] + zs[:-1]) / 2, indexing="ij")
    return np.any([(x > a) & (x < c) & (z > b) & (z < d) for a, b, c, d in holes] or [np.zeros(x.shape, bool)], 0)


def _hold(m, xs, zs, holes, spots, gone):
    """Where the render holds: a number for each crossing of the net, above 0 where it does and below on as large a share of the wall as gone says."""
    x, z = np.meshgrid(xs, zs, indexing="ij")
    at, seed = np.stack([x.ravel() * .6, 0 * x.ravel(), z.ravel()], -1), int(m.rnd(0, 9999))          # what falls is wider than it is high
    f = sum(much * noise(at, size, seed + size) for size, much in ((1.9, 1.), (.8, .55), (.34, .38), (.19, .26))).reshape(x.shape)
    f -= .45 * np.exp(-((z - zs[0]) / .55) ** 2) + .25 * np.exp(-((zs[-1] - z) / .3) ** 2)
    for p, q in [(p, b - .15) for a, b, c, _ in holes for p in (a, c)]:
        f -= .4 * np.exp(-((x - p) / .5) ** 2 - ((z - q) / .4) ** 2)
    for a, b, r, s in spots:
        f -= 2. * np.clip(1 - np.hypot((x - a) / r, (z - b) / s), 0, 1)
    wall = ~_open(xs, zs, holes)
    return f - (np.quantile(f[:-1, :-1][wall], min(gone, 1.)) if gone > 0 else f.min() - 1)


def _coat(xs, zs, f, gaps, big):
    """The render that is left, piece by piece, and the lines along which it broke, each with the render on its left."""
    on = f > 0
    count = (on[:-1, :-1].astype(int) + on[1:, :-1] + on[1:, 1:] + on[:-1, 1:]) * ~gaps
    pieces, rim = [[(xs[i], zs[j]), (xs[i + w], zs[j]), (xs[i + w], zs[j + h]), (xs[i], zs[j + h])] for i, j, w, h in _merged(count == 4, big)], []
    for i, j in zip(*np.nonzero((count > 0) & (count < 4))):
        piece, cut = _piece([(xs[i + a], zs[j + b], f[i + a, j + b]) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
        pieces.append(piece), rim.extend(cut)
    return pieces, rim


def _merged(full, big):
    """Whole squares of the net laid together by up to big times big: (i, j, how many across, how many up)."""
    left, out = full.copy(), []
    for i, j in zip(*np.nonzero(full)):
        if left[i, j]:
            w = next((k for k in range(1, big) if i + k >= left.shape[0] or not left[i + k, j]), big)
            h = next((k for k in range(1, big) if j + k >= left.shape[1] or not left[i:i + w, j + k].all()), big)
            left[i:i + w, j:j + h] = False
            out.append((i, j, w, h))
    return out


def _piece(corners):
    """What is left of one square of the net, and the line or two along which it broke."""
    shape, marks = [], []
    for (x0, z0, a), (x1, z1, b) in zip(corners, corners[1:] + corners[:1]):
        if a > 0:
            shape.append((x0, z0)), marks.append(False)
        if (a > 0) != (b > 0):
            t = a / (a - b)
            shape.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)), marks.append(True)
    after = [(k + 1) % len(shape) for k in range(len(shape))]
    return shape, [(shape[k], shape[n]) for k, n in enumerate(after) if marks[k] and marks[n] and np.hypot(*np.subtract(shape[k], shape[n])) > 1e-4]


def _inside(shape, a, b):
    """What of a line from a to b lies in the wall: its two ends, or None."""
    a, b, way = np.asarray(a, float), np.asarray(b, float), np.roll(shape, -1, 0) - shape
    u, v = (way[:, 0] * (p[1] - shape[:, 1]) - way[:, 1] * (p[0] - shape[:, 0]) for p in (a, b))          # above 0 on the wall's side of each of its edges
    out, turn = np.minimum(u, v) < -1e-9, np.where(np.abs(u - v) > 1e-12, u - v, 1e-12)
    low, high = np.max((u / turn)[out & (u < v)], initial=0.), np.min((u / turn)[out & (u >= v)], initial=1.)
    return None if (np.maximum(u, v) < -1e-9).any() or high - low < 1e-6 else (a + (b - a) * low, a + (b - a) * high)


def _ends(xs, zs, f, holes):
    """Where the render ends at an opening or all round the wall, with the render on the left."""
    side = lambda i, j, n: (np.column_stack([np.full(n - j + 1, xs[i]), zs[j:n + 1]]), f[i, j:n + 1])
    level = lambda j, i, k: (np.column_stack([xs[i:k + 1], np.full(k - i + 1, zs[j])]), f[i:k + 1, j])
    back = lambda line: tuple(v[::-1] for v in line)
    right, top = len(xs) - 1, len(zs) - 1
    out = [back(side(0, 0, top)), side(right, 0, top), back(level(top, 0, right)), level(0, 0, right)]
    for a, b, c, d in holes:
        (i, k), (j, n) = (np.abs(xs[:, None] - (a, c)).argmin(0), np.abs(zs[:, None] - (b, d)).argmin(0))
        out += [side(i, j, n), back(side(k, j, n)), back(level(j, i, k)), level(n, i, k)]
    return [s for p, v in out for s in _held(p, v)]


def _slopes(xs, zs, f, shape):
    """The same along the sloping sides of a wall, such as those of a gable."""
    out = []
    for a, b in zip(shape, np.roll(shape, -1, 0)):
        if np.abs(b - a).min() > 1e-6:
            p = a + (b - a) * np.linspace(0, 1, max(2, round(np.hypot(*(b - a)) / (xs[1] - xs[0]))) + 1)[:, None]
            (i, u), (j, v) = ((k, (q - at[k]) / (at[k + 1] - at[k])) for q, at, k in ((q, at, np.clip(np.searchsorted(at, q) - 1, 0, len(at) - 2)) for q, at in ((p[:, 0], xs), (p[:, 1], zs))))
            out += _held(p, (1 - v) * ((1 - u) * f[i, j] + u * f[i + 1, j]) + v * ((1 - u) * f[i, j + 1] + u * f[i + 1, j + 1]))
    return out


def _held(p, f):
    """The stretches of a straight line of points along which the render holds."""
    ends = np.diff(np.concatenate([[0], f > 0, [0]]))
    at = lambda k, n: p[k] + (p[n] - p[k]) * f[k] / (f[k] - f[n]) if 0 <= n < len(p) else p[k]
    return [(at(a, a - 1), at(b, b + 1)) for a, b in zip(np.flatnonzero(ends == 1), np.flatnonzero(ends == -1) - 1)]


def _pieces(m, stuff, q, y, tone, slide):
    """Flat pieces with any one number of corners."""
    p, n = q.reshape(-1, 2), q.shape[1]
    first = np.arange(len(q)) * n
    t = np.concatenate([np.stack([first, first + j, first + j + 1], -1) for j in range(1, n - 1)])
    m.put(stuff, np.insert(p, 1, y, 1), t, np.repeat([(0., -1., 0.)], len(p), 0), p + slide, tint=tone(p))


def _broken(m, stuff, rim, shape, bare, thick, tone):
    """The edges, which look away from the render and are paler than it is, since nothing has weathered them for long. Past a corner of the house they lead back to
    the corner itself, so that the last finger's breadth has a back where the render of the next side is gone."""
    rim = [s for s in (_inside(shape, *line) for line in rim) if s]
    if rim:
        (a, b), ends = np.array(rim, float).transpose(1, 0, 2), np.array(bare, float)[:, 0]
        back = lambda p: np.column_stack([np.clip(p[:, 0], ends.min(), ends.max()), 0 * p[:, 0], p[:, 1]])
        q = np.stack([back(a), back(b), np.insert(b, 1, -thick, 1), np.insert(a, 1, -thick, 1)], 1)
        m.quads(stuff, q, tint=np.repeat(tone(a) * .55 + light("#c4beb0") * .4, 4, 0))


def salted(m, x=0., z=0., w=2., h=1., strength=.6, stuff="brick", tint="#c9a090", y=0.):
    """Salt that damp draws out of a wall made with walls.render: its bricks gone pale, palest in the middle of their foot or head at z and like the rest at the edges.
    h is how far that climbs, or runs down if below 0; stuff and tint are those of the wall. Nothing gets paler than the picture is, so the wall needs a tint that
    darkens it, like this one. 25 triangles a square metre."""
    u, v = np.meshgrid(*(np.linspace(a, b, max(4, round((b - a) / .3)) + 1) for a, b in ((x - w / 2, x + w / 2), sorted((z, z + h)))))
    thick = np.clip(1 - (2 * (u - x) / w) ** 2, 0, 1) * np.clip(1 - np.abs(v - z) / abs(h), 0, 1) ** .8
    pale = np.clip(thick * (.5 + .8 * strength) * m.dice.uniform(.4, 1.5, u.shape), 0, 1).reshape(-1, 1)
    p = np.stack([u, np.full(u.shape, y - .003), v], -1)
    m.grid(stuff, p, np.broadcast_to((0., -1., 0.), p.shape), carried(m, stuff, p.reshape(-1, 3)), tint=light(tint) * (1 - pale) + np.array([.98, .97, .94]) * pale)


def paved(m, x0=-3., y0=-3., x1=3., y1=3., z=.03, path=(), reach=.9, stuff="brickfloor", tint="#b98f7e", worn="#e2ddd2", damp=.5, uneven=.012, step=.5, edge=.06):
    """Old bricks underfoot for courts, wharves and lanes: one barrow redder than the next, sunk a little here and there and black with damp where they are, pale where
    people walk. 10 triangles a square metre; masonry.brickwalk lays the bricks of a garden path one by one. path: the way people take, [(x, y), ...]; reach: how
    far to either side of it; uneven: how deep the hollows are; edge: how far its sides go down, 0 for none."""
    x, y = np.meshgrid(*(np.linspace(a, b, max(2, round((b - a) / step)) + 1) for a, b in ((x0, x1), (y0, y1))))
    at, seed = np.column_stack([x.ravel(), y.ravel(), 0 * x.ravel()]), m.rnd(0, 99)
    lumps = lambda size, k: (sum(.8 ** j * noise(at, size / 2.3 ** j, seed + k + j) for j in range(3)) / 2.44 - .5) * 3
    old, trod = np.clip(lumps(2.6, 0), -1.5, 1.5), np.clip(1.3 - _from(path, at[:, :2]) / reach, 0, 1) if len(path) > 1 else 0 * at[:, 0]
    dusty = np.clip(trod + .3 * lumps(1.4, 7), 0, .9)[:, None]
    wet = np.clip((-old - .6 + damp), 0, .75)[:, None] * (1 - dusty)
    tone = (light(tint) * (1 + .2 * old[:, None]) * (1 - dusty) + light(worn) * dusty) * (1 - wet) + light("#5f6053") * wet
    high = (uneven * old).reshape(x.shape)
    dy, dx = np.gradient(high, y[:, 0], x[0])
    top, tone = np.stack([x, y, z + high], -1), np.maximum(tone, 0).reshape(*x.shape, 3)
    m.grid(stuff, top, unit(np.stack([-dx, -dy, np.ones(x.shape)], -1)), at[:, :2] + m.slide(), tint=tone.reshape(-1, 3))
    for side in ((0, slice(None)), (slice(None), -1), (-1, slice(None, None, -1)), (slice(None, None, -1), 0)) if edge else ():
        m.grid(stuff, np.stack([top[side] - (0, 0, edge), top[side]]), tint=np.tile(tone[side] * .6, (2, 1)))


def _from(path, p):
    """How far points are from a path."""
    line = np.asarray(path, float)[:, :2]
    a, way = line[:-1], np.diff(line, axis=0)
    t = np.clip(((p[:, None] - a) * way).sum(-1) / np.maximum((way * way).sum(-1), 1e-9), 0, 1)
    return np.linalg.norm(a + way * t[..., None] - p[:, None], axis=-1).min(1)
