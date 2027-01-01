"""The ground and the air of the three forts: grass that is burnt in one place and green in the next, ways trodden through it, salt that hazes old brick, and the
silver buttonwood at the street of Fort West Martini.

The pictures of grass and sand cannot fade into one another, so both are painted towards the same dull green where they meet, and the eye does the rest.
"""
import math

import numpy as np

from parts import gardens, plants_more, wear
from parts.leaves import cell
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import Model
from shop.outline import lines

from .lm_forts_brick import _tiles, inside

GREEN, DRY, WORN = (np.array(c) for c in ((.74, .66, .72), (1., .66, .44), (1., .74, .7)))              # light values on the picture of grass
SHELL, RIM = np.array([.84, .84, .88]), np.array([.36, .36, .24])                                       # and on that of sand: a way's middle, and where it turns to grass

SILVER = np.array([.39, .5, .44])


def along(points, step=.55):
    """A way through points cut into short pieces: its line and the directions across it."""
    p = np.asarray(points, float)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    t = np.linspace(0, s[-1], max(4, round(s[-1] / step)) + 1)
    line = np.stack([np.interp(t, s, p[:, j]) for j in (0, 1)], -1)
    for _ in range(3):                                                                     # feet cut corners
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    way = np.gradient(line, axis=0)
    return line, np.stack([-way[:, 1], way[:, 0]], -1) / np.hypot(*way.T)[:, None]


def shade(at, near=0., dry=.5):
    """The light values of grass at points of the whole model; near says how close each is to where people walk."""
    at, near = np.reshape(at, (-1, 3)), np.reshape(near, (-1, 1))
    burnt = np.clip((noise(at, 5.5, 5) + .5 * noise(at, 1.7, 9) - .95 + .5 * dry) * 2.6, 0, 1)[:, None]
    tone = GREEN + (DRY - GREEN) * burnt
    return np.clip((tone + (WORN - tone) * near * .75) * (.86 + .3 * noise(at, .9, 13))[:, None], 0, 1)


def turf(m, outline, z, ways=(), bald=(), holes=(), cut=1.1, dry=.5, rise=0.):
    """Thin grass over a convex outline: greener in hollows, straw where the soil is thin, yellow beside the ways (points, wide) and round the bald spots (x, y, r).
    dry runs from 0 to 1; rise makes it lumpy."""
    pts, t = _tiles(np.asarray(outline, float), list(holes), cut)
    at = np.insert(pts, 2, 0., axis=1) @ m.turned.T + m.moved
    near = np.zeros(len(pts))
    for points, wide in ways:
        line = along(points)[0]
        far = np.sqrt(((pts[:, None] - line[None]) ** 2).sum(-1)).min(1)
        near = np.maximum(near, np.clip(1.35 - (far - wide / 2) / 1.1, 0, 1))
    for x, y, r in bald:
        near = np.maximum(near, np.clip(1.4 - np.hypot(pts[:, 0] - x, pts[:, 1] - y) / (r * 1.25), 0, 1))
    p = np.insert(pts, 2, z + rise * noise(at, 1.3, 17), axis=1)
    a, b, c = (pts[t[:, j]] for j in range(3))
    up = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) > (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    m.put("lawn", p, np.where(up[:, None], t, t[:, ::-1]), np.broadcast_to((0., 0, 1), p.shape), pts + m.slide(), tint=shade(at, near, dry))


def path(m, points, wide, z, open_=(False, False), tufts=True):
    """A way of crushed shell: pale where feet go, its edges lost in the grass. open_: which of its ends lie against a pavement and stay as wide as they are."""
    line, side = along(points)
    n = len(line)
    far = np.minimum(1, np.stack([np.arange(n) + (99 if open_[0] else .6), np.arange(n)[::-1] + (99 if open_[1] else .6)]).min(0) / 3.)
    across, sink = np.array([-.5, -.36, -.14, .14, .36, .5]), np.array([0., .004, .006, .006, .004, 0.])
    rag = 1 + m.dice.uniform(-.2, .24, (n, 6)) * (np.abs(across) > .3)
    rows = line[:, None] + side[:, None] * (across * rag * wide * (.45 + .55 * far[:, None]))[..., None]
    p = np.concatenate([rows, np.broadcast_to((z + sink)[None, :, None], (n, 6, 1))], -1)
    mid = np.clip(np.array([0., .62, 1., 1., .62, 0.]) * far[:, None] * m.dice.uniform(.7, 1.15, (n, 6)), 0, 1)
    _sand(m, p, mid)
    for row in (p[0], p[-1]):          # where it ends on a pavement one sees from the steps below how thick it lies
        m.both("sand", np.stack([row, row - (0, 0, .04)]), tint=SHELL * .8, rim=False)
    if tufts:
        edge = np.concatenate([rows[:, 0], rows[:, -1]])
        edge = edge[m.dice.random(len(edge)) < .35]
        edge = edge + m.dice.normal(0, .12, edge.shape)
        gardens.tuft(m, "straw", np.insert(edge, 2, z - .01, axis=1), m.dice.uniform(.08, .2, len(edge)), 2)


def _sand(m, p, mid):
    """A net of coral sand over rows of points: mid is 1 where it is bare and 0 where the grass takes over."""
    tone = (RIM + (SHELL - RIM) * mid[..., None]) * m.dice.uniform(.93, 1.05, (*mid.shape, 1))
    up = np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[2] > 0
    p, tone = (p, tone) if up else (p[::-1], tone[::-1])
    m.grid("sand", p, np.broadcast_to((0., 0, 1), p.shape), p[..., :2], tint=np.clip(tone, 0, 1).reshape(-1, 3))


def bald(m, x, y, w, d, z):
    """A bare place in the grass: pale in the middle, its rim wandering and gone to grass, straw round it. About 150 triangles."""
    a = np.linspace(0, 2 * math.pi, 23)
    r = 1 + .26 * np.sin(2 * a + m.rnd(0, 6)) + .15 * np.sin(3 * a + m.rnd(0, 6)) + .09 * np.sin(7 * a + m.rnd(0, 6))
    share = np.array([.02, .5, .8, 1.])[:, None]
    p = np.stack([x + w * r * np.cos(a) * share, y + d * r * np.sin(a) * share, np.full((4, 23), z) + np.array([.006, .005, .003, 0])[:, None]], -1)
    _sand(m, p[::-1], np.broadcast_to(np.array([1., .85, .5, 0.])[:, None], (4, 23))[::-1] * 1.)
    gardens.tuft(m, "straw", [(*(q[:2] + m.dice.normal(0, .16, 2)), z - .01) for q in p[-1][::2]], .17, 2)


def clumps(m, spots, z, size=.2, each=6, kinds=("grass", "grass", "straw"), ways=()):
    """Grass that the mower has missed: it stands in clumps about spots (x, y), not scattered one by one, and not on the ways (points, wide)."""
    spots = [q for q in spots if all(np.hypot(*(along(points)[0] - q).T).min() > wide / 2 + .9 for points, wide in ways)]
    for x, y in spots:
        n, r = max(2, round(each * m.rnd(.6, 1.4))), m.rnd(.25, .7)
        at = np.insert(m.dice.normal(0, r, (n, 2)) * (1, .7) + (x, y), 2, z - .01, axis=1)
        gardens.tuft(m, m.pick(kinds), at, size * m.dice.uniform(.6, 1.3, n), 2)


def rained(m, x0, x1, y0, y1, count):
    """What stands and dries on a flat roof at z = 0: dark pools, moss, and the pale salt where they were."""
    for _ in range(count):
        x, y = m.rnd(x0, x1), m.rnd(y0, y1)
        wear.stain(m, m.pick(["blot", "moss", "blot"]), x, y, m.rnd(1.2, 3.), m.rnd(.7, 1.6), m.rnd(.3, .6), 0, flat=True)
        wear.splat(m, x + m.rnd(-1, 1), y + m.rnd(-.8, .8), .0005, m.rnd(.8, 1.8), m.rnd(.5, 1.1), "#cfc8bb", .6)


def haze(m, x0, x1, z0, z1, much=.3, y=0., clear=(), step=.74, tint="#ddd0c8", out=.0028, drift=5):
    """Salt that the sea wind has left on brick and damp has drawn out of it: a pale bloom with soft edges, thickest at the foot. much is how white it gets, 0 to 1.
    clear: squares it stays out of."""
    xs, zs = (lines(a, b, step, sorted({v for q in clear for v in (q[j], q[j + 2]) if a < v < b})) for j, a, b in ((0, x0, x1), (1, z0, z1)))
    u, v = np.meshgrid(xs, zs)
    at = np.stack([u, np.full(u.shape, y), v], -1)
    lumps = noise(at.reshape(-1, 3) @ m.turned.T + m.moved, 1.9, drift) * .62 + noise(at.reshape(-1, 3) @ m.turned.T + m.moved, .7, drift + 3) * .38
    lumps = lumps.reshape(u.shape)
    ends = np.clip(np.minimum(u - x0, x1 - u) / 1.2, 0, 1) * np.clip((z1 - v) / (.55 * (z1 - z0)), 0, 1)
    fade = np.clip((lumps - .36) * 2.4, 0, 1) * ends * much * m.dice.uniform(.7, 1.15, u.shape)
    keep = [(a, b) for a, b in np.ndindex(len(zs) - 1, len(xs) - 1) if fade[a:a + 2, b:b + 2].max() > .03 and not inside((xs[b] + xs[b + 1]) / 2, (zs[a] + zs[a + 1]) / 2, clear)]
    if keep:
        k = np.array(keep)
        corner = np.stack([k, k + (0, 1), k + (1, 1), k + (1, 0)], 1)
        q = at[corner[..., 0], corner[..., 1]] - (0, out, 0)
        m.quads("milky", q, q[..., (0, 2)], np.broadcast_to((0., -1, 0), q.shape), tint=tint, fade=fade[corner[..., 0], corner[..., 1]].ravel())


def silver_tree(m, x, y, high, wide, deep, z=0., clear=1.7):
    """A silver buttonwood: the common tree with leaves the colour of old felt, which is what everybody stops for. No tint can make a green picture paler, so its
    sprays are moved to the palest ones on the picture, and those are tinted."""
    kit = Model("silver buttonwood", 11)
    plants_more.tree(kit, "buttonwood", high, wide, deep, clear=clear)
    (u0, v0, u1, v1), (w0, z0, *_) = cell("button"), cell("white")
    pile = kit.piles["atlas_leaves"]
    for k, (uv, c) in enumerate(zip(pile.uv, pile.c)):
        mine = (uv[:, 0] > min(u0, u1) - 1e-6) & (uv[:, 0] < max(u0, u1) + 1e-6) & (uv[:, 1] > min(v0, v1) - 1e-6) & (uv[:, 1] < max(v0, v1) + 1e-6)
        pile.uv[k] = uv + mine[:, None] * np.array([w0 - u0, z0 - v0])
        shade_ = c[:, :3].mean(1, keepdims=True) / c[:, :3].mean()
        pile.c[k] = np.concatenate([np.where(mine[:, None], np.clip(SILVER * shade_, 0, 1), c[:, :3]), c[:, 3:]], 1)
    m.place(kit, [(x, y, z)], shift=False)
