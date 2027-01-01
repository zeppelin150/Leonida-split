"""Limestone of the islands: shapes cut out of the full block, with overhangs, caves and broken planes, and what sea, rain and birds have done to them.

A rock is a function f(p) that says of points p how far each lies outside the stone, in metres, below 0 inside. sculpt() looks for the surface on a fine grid, has
Blender thin it out where nothing happens, paints every corner and puts it into the model. So shapes are added and cut with plain arithmetic:
    def f(p):
        return rocks.cut(rocks.ball(p, (0, 0, 0), 2) + .1 * rocks.clouds(p, .6, 1), rocks.ball(p, (1.5, 0, 0), 1))          # a lump with a bite out of it
    rocks.sculpt(m, f, (-3, -3, -3), (3, 3, 3), .1, 2000, rocks.coast())
What makes it look like rock: relief(), pressed in from scans of real cliffs (run forge.py textures rock_relief once), joints(), which breaks it into blocks, and the
paints, which know where a corner lies: on top, on a face, in a hollow, between the tides or under water.
Two stuffs for all of it: karst, eaten into pits and knife edges, for whatever looks up, and cliffrock for the faces.
"""
import functools

import numpy as np

from shop import stuffs
from shop.colour import tint
from shop.mesh import box_uv, cross, unit
from shop.places import PROPS

stuffs.add("karst", "karst", 3., gain=1.3)
stuffs.add("cliffrock", "cliffrock", 4., gain=1.3)
stuffs.add("atlas_seafan", "seafan", 1., gain=1.15, rough=.9, dirt=.3, alpha="MASK", two=True)          # left half a lace fan, right half a sea rod

CHUNK = 10                         # cells along one side of the lumps in which space is searched
LATTICE = 64                       # corners of the noise before it repeats


# the voices a shape is made of ----------------------------------------------------------------------------------

@functools.lru_cache(None)
def _table(seed):
    return np.random.default_rng(seed).uniform(-1, 1, (LATTICE,) * 3).astype(np.float32)


def noise(p, size=1., seed=0):
    """Soft lumps between -1 and 1, about size across. size may be three numbers: (1, 1, .2) gives flat beds, (.3, .3, 4) streaks that run down."""
    q = np.asarray(p, np.float32) / np.asarray(size, np.float32) + seed * 7.31
    low = np.floor(q)
    f, i = q - low, low.astype(np.int64) & (LATTICE - 1)
    f = f * f * (3 - 2 * f)
    j, t, (x, y, z) = (i + 1) & (LATTICE - 1), _table(seed % 17), f.T
    flat = lambda a, b: (t[a, b, i[:, 2]] * (1 - z) + t[a, b, j[:, 2]] * z)
    return (flat(i[:, 0], i[:, 1]) * (1 - y) + flat(i[:, 0], j[:, 1]) * y) * (1 - x) + (flat(j[:, 0], i[:, 1]) * (1 - y) + flat(j[:, 0], j[:, 1]) * y) * x


def clouds(p, size=1., seed=0, turns=3, rough=.5):
    """Lumps with smaller lumps on them, turns deep."""
    return sum(noise(p, np.asarray(size) * .47 ** k, seed + k) * rough ** k for k in range(turns))


def knives(p, size=1., seed=0, turns=2):
    """Sharp crests between round hollows, 0 in the hollows and 1 on the crests."""
    return sum((1 - np.abs(noise(p, np.asarray(size) * .45 ** k, seed + k)) * 2).clip(0, 1) * .5 ** k for k in range(turns)) / (2 - .5 ** (turns - 1))


def joints(p, size=1., seed=0):
    """Rock broken into blocks: for each point its block's own number, -1 to 1 and 0 on the cracks, and how far it lies from the nearest crack, 0 on it."""
    size = np.broadcast_to(np.asarray(size, np.float32), 3)
    q = np.asarray(p, np.float32) / size
    base, t = np.floor(q - .5).astype(np.int64), [_table((seed + k) % 17) for k in range(4)]
    first, second, own = np.full(len(q), 9., np.float32), np.full(len(q), 9., np.float32), np.zeros(len(q), np.float32)
    for k in range(8):
        cell = base + (k & 1, k >> 1 & 1, k >> 2 & 1)
        at = tuple((cell + seed * 5).T & (LATTICE - 1))
        spot = cell + .5 + .42 * np.stack([t[a][at] for a in range(3)], -1)
        far = np.sqrt(((q - spot) ** 2).sum(1))
        near = far < first
        second = np.where(near, first, np.minimum(second, far))
        own, first = np.where(near, t[3][at], own), np.where(near, far, first)
    crack = (second - first) * size.min()
    return own * np.clip(crack / (.1 * size.min()), 0, 1), crack


@functools.lru_cache(None)
def _faces():
    file = PROPS / "rock_relief.npz"
    if not file.exists():
        raise FileNotFoundError(f"{file} is missing: run forge.py textures rock_relief")
    with np.load(file) as d:
        return {k: d[k].astype(np.float32) for k in d}


def relief(u, z, face="honey", size=1., light=False):
    """How far a real cliff stands out at u metres along it and z up it, -1.6 to 1.4, or how light it is there, round 1. It repeats every 35 m and 6 m.
    face: honey, all pockets and lips, or massive, thick beds. size shrinks it: .3 for a boulder."""
    a = _faces()[face + "_light" * light]
    x, y = np.asarray(u) / (.06 * size), np.asarray(z) / (.06 * size)
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy, (h, w) = x - i, y - j, a.shape
    row = lambda r: a[r % h, i % w] * (1 - fx) + a[r % h, (i + 1) % w] * fx
    return (row(j) * (1 - fy) + row(j + 1) * fy) * (1 if light else size)


# shapes ----------------------------------------------------------------------------------------------------------

def ball(p, at, r):
    """How far outside a ball. r may be three numbers, and then it is only about right."""
    r = np.broadcast_to(np.asarray(r, float), 3)
    return (np.sqrt((((p - at) / r) ** 2).sum(1)) - 1) * r.min()


def slab(p, at, half, soft=.1):
    """How far outside a box with its middle at, half as wide as half, its edges rounded off by soft."""
    q = np.abs(p - at) - (np.asarray(half, float) - soft)
    return np.sqrt((np.maximum(q, 0) ** 2).sum(1)) + np.minimum(q.max(1), 0) - soft


def pole(p, line, r):
    """How far outside a pipe through points, r thick at each of them: a tunnel, a stalactite, a root."""
    line, r = np.asarray(line, float), np.broadcast_to(np.asarray(r, float), len(line))
    out = np.full(len(p), 1e9)
    for a, b, ra, rb in zip(line, line[1:], r, r[1:]):
        way = b - a
        t = np.clip((p - a) @ way / max(way @ way, 1e-9), 0, 1)
        out = np.minimum(out, np.sqrt(((p - a - t[:, None] * way) ** 2).sum(1)) - (ra + (rb - ra) * t))
    return out


def join(a, b, soft=0.):
    """Two shapes as one, grown together over soft metres."""
    if not soft:
        return np.minimum(a, b)
    h = np.maximum(soft - np.abs(a - b), 0) / soft
    return np.minimum(a, b) - h * h * soft / 4


def cut(a, b, soft=0.):
    """The first shape without the second."""
    return -join(-a, b, soft)


# from a shape to triangles ---------------------------------------------------------------------------------------

def _values(f, low, cell, shape, reach, rough):
    """f at every corner of the grid that lies near the surface, and something far off elsewhere. rough is a cheaper f; the true one is within reach of it."""
    axes = [low[k] + np.arange(shape[k]) * cell for k in range(3)]
    out = np.empty(shape, np.float32)
    parts, mids = _lumps(axes)
    far = np.concatenate([(rough or f)(mids[k:k + 200_000]) for k in range(0, len(mids), 200_000)])
    wanted = []
    for part, away in zip(parts, far):
        if abs(away) > CHUNK * cell * .9 + reach:
            out[part] = away
        else:
            wanted.append(part)
    for k in range(0, len(wanted), 250):
        _fill(out, f, axes, wanted[k:k + 250])
    return out


def _lumps(axes):
    """The grid cut into lumps: the stretch of it that each one takes up, and its middle."""
    lumps = np.ndindex(*(-(-len(a) // CHUNK) for a in axes))
    parts = [tuple(slice(k * CHUNK, (k + 1) * CHUNK) for k in s) for s in lumps]
    return parts, np.array([[a[min(s.start + CHUNK // 2, len(a) - 1)] for a, s in zip(axes, part)] for part in parts])


def _fill(out, f, axes, parts):
    spots = [np.stack([g.ravel() for g in np.meshgrid(*(axes[k][s[k]] for k in range(3)), indexing="ij")], -1) for s in parts]
    got, at = f(np.concatenate(spots)), 0
    for s, q in zip(parts, spots):
        out[s] = got[at:at + len(q)].reshape(out[s].shape)
        at += len(q)


def _skin(v, low, cell):
    """The surface where v passes 0: one corner for each cell it runs through, and the triangles between them, facing out of the stone."""
    inside = v < 0
    count = sum(inside[i:v.shape[0] - 1 + i, j:v.shape[1] - 1 + j, k:v.shape[2] - 1 + k].astype(np.int8) for i, j, k in np.ndindex(2, 2, 2))
    cells = np.stack(np.nonzero((count > 0) & (count < 8)), -1)
    which = np.full(count.shape, -1, np.int64)
    which[tuple(cells.T)] = np.arange(len(cells))
    total, n = np.zeros((len(cells), 3)), np.zeros(len(cells))
    for axis in range(3):
        for a, b in np.ndindex(2, 2):
            first = np.insert(np.array([a, b]), axis, 0)
            second = first + np.eye(3, dtype=int)[axis]
            p, q = v[tuple((cells + first).T)], v[tuple((cells + second).T)]
            on = (p < 0) != (q < 0)
            t = p[on] / (p[on] - q[on])
            total[on] += first + np.eye(3)[axis] * t[:, None]
            n[on] += 1
    points = low + (cells + total / n[:, None]) * cell
    return points, np.concatenate([_between(inside, which, axis) for axis in range(3)])


def _between(inside, which, axis):
    """Two triangles for every edge of the grid along one axis that the surface cuts."""
    a, b = (axis + 1) % 3, (axis + 2) % 3
    s = np.moveaxis(inside, (axis, a, b), (0, 1, 2))
    w = np.moveaxis(which, (axis, a, b), (0, 1, 2))
    here, there = s[:-1, 1:-1, 1:-1], s[1:, 1:-1, 1:-1]
    i, j, k = np.nonzero(here != there)
    q = np.stack([w[i, j, k], w[i, j + 1, k], w[i, j + 1, k + 1], w[i, j, k + 1]], -1)
    turn = ~here[i, j, k]
    q[turn] = q[turn][:, ::-1]
    return np.concatenate([q[:, (0, 1, 2)], q[:, (0, 2, 3)]])


def _whole(t, count, least=.02):
    """The triangles without crumbs that hang loose: pieces with less than this share of the largest."""
    mark, edges = np.arange(count), np.concatenate([t[:, :2], t[:, 1:]])
    while True:
        low = np.minimum(mark[edges[:, 0]], mark[edges[:, 1]])
        new = mark.copy()
        np.minimum.at(new, mark[edges[:, 0]], low), np.minimum.at(new, mark[edges[:, 1]], low)
        new = new[new]
        if (new == mark).all():
            break
        mark = new
    size = np.bincount(mark[t[:, 0]], minlength=count)
    return t[size[mark[t[:, 0]]] > size.max() * least]


def slope(f, p, step):
    """Which way f grows at points, and how fast."""
    ways = np.array([(1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)], float)
    return sum(w * f(p + w * step)[:, None] for w in ways) / (4 * step)


def _settled(f, p, cell):
    """Corners moved the last bit onto the surface, which brings back edges that the grid has blunted."""
    g, v = slope(f, p, cell * .3), f(p)
    move = -v[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .05)
    far = np.sqrt((move * move).sum(1, keepdims=True))
    return p + move * np.minimum(1, cell * .4 / np.maximum(far, 1e-9))


def shape(f, low, high, cell, count=None, reach=1., rough=None):
    """The surface of f inside a box, as points and triangles, thinned to about count of them. Where it runs out of the box it stays open."""
    from pictures.thinning import thinned
    low, high = np.asarray(low, float), np.asarray(high, float)
    size = np.maximum(np.round((high - low) / cell).astype(int) + 1, 3)
    p, t = _skin(_values(f, low, cell, tuple(size), reach, rough), low, cell)
    t = _whole(t, len(p))
    p = _settled(f, p, cell)
    if count and count < len(t):
        p, t = thinned(p, t, np.zeros((len(t), 3, 2)), np.zeros(len(t), int), count)[:2]
    return _unfolded(p, t), t


def _unfolded(p, t, turns=14):
    """Corners round triangles that were folded over in the thinning, drawn together until they lie flat again."""
    p = p.copy()
    for _ in range(turns):
        flat = unit(cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]))
        n = np.zeros_like(p)
        for k in range(3):
            np.add.at(n, t[:, k], flat)
        bad = (flat * unit(n[t].sum(1))).sum(1) < .1
        if not bad.any():
            break
        move = np.zeros(len(p), bool)
        move[t[bad].ravel()] = True
        total, near = np.zeros_like(p), np.zeros(len(p))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            for i, j in ((a, b), (b, a)):
                np.add.at(total, t[:, i], p[t[:, j]])
                np.add.at(near, t[:, i], 1)
        p[move] = .4 * p[move] + .6 * total[move] / near[move][:, None]
    return p


# putting it down --------------------------------------------------------------------------------------------------

class Spot:
    """What a paint is told about corners: where they are (p), which way they look (n, up is its z), how deep in a hollow (0 to 1) and how far out on an edge."""

    def __init__(self, p, n, hollow, edge):
        self.p, self.n, self.up, self.z, self.hollow, self.edge = p, n, n[:, 2], p[:, 2], hollow, edge


def sculpt(m, f, low, high, cell, count, paint, reach=1., rough=None, top=.55, wide=None, both=("karst", "cliffrock"), keep=None, fine=1.):
    """Draws the rock f as far as it lies in the box from low to high, in about count triangles.

    cell: how fine the search is; a tenth of a boulder, .1 on a cliff, 1 in a shaft 100 m deep. rough: a simpler f to find the surface by, never further off than
    reach. paint: coast(), sunk() or a function of a Spot. top: how level a face is that wears the first of both stuffs. wide: how far round a corner its hollows and
    edges are looked for. fine: how much smaller than life the pits in the picture are, 2 on a small rock. keep: a function of triangles' middles that says which to draw. Returns points, triangles and normals, for things to stand on.
    """
    p, t = shape(f, low, high, cell, count, reach, rough)
    flat = cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if keep is not None:
        on = keep(p[t].mean(1), unit(flat))
        t, flat = t[on], flat[on]
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, t[:, k], flat)
    n, true = unit(n), unit(slope(f, p, cell))
    n = unit(n + .8 * np.clip((n * true).sum(1, keepdims=True), 0, 1) * true)
    p, t, n = _apart(p, t, n, unit(flat))
    spot = Spot(p, n, *_lie(f, p, n, wide or cell * 3))
    colour = np.clip(paint(spot), 0, 1)
    _laid(m, p, t, n, colour, unit(flat), top, both, fine)
    return p, t, n


def _apart(p, t, n, flat):
    """Triangles on a blade so thin that its two sides share corners get corners of their own, lit from the side they look to."""
    bad = np.flatnonzero((flat * n[t].sum(1)).sum(1) < .35)
    t = t.copy()
    more, new = t[bad].ravel(), len(p) + np.arange(len(bad) * 3)
    t[bad] = new.reshape(-1, 3)
    return np.concatenate([p, p[more]]), t, np.concatenate([n, np.repeat(flat[bad], 3, 0)])


def _lie(f, p, n, far):
    """How much stone stands round each corner in front of it, and how little behind: hollows and edges."""
    out = [f(p + n * d) / d for d in (far * .5, far * 1.3)]
    back = [-f(p - n * d) / d for d in (far * .5, far * 1.3)]
    return np.clip(1 - (out[0] + out[1]) / 2, 0, 1), np.clip(1 - (back[0] + back[1]) / 2, 0, 1)


def _laid(m, p, t, n, colour, flat, top, both, fine):
    """Hands the triangles to the model, each with its picture laid on from the side it faces most, so that nothing is stretched."""
    level = _agreed(flat[:, 2] + .18 * noise(p[t].mean(1), .7, 5) > top, t, len(p))
    way = np.abs(flat * (1, 1, 1.15)).argmax(1)
    way = way * 2 + (flat[np.arange(len(flat)), way] < 0)
    for stuff, mine in ((both[0], level | True),) if both[0] == both[1] else zip(both, (level, ~level)):
        if not mine.any():
            continue
        key = t[mine] * 6 + way[mine][:, None]
        every, back = np.unique(key, return_inverse=True)
        v, side = every // 6, every % 6
        face = np.zeros((len(v), 3))
        face[np.arange(len(v)), side // 2] = np.where(side % 2, -1., 1.)
        m.put(stuff, p[v], back.reshape(-1, 3), n[v], box_uv(p[v], face) * fine, tint=colour[v])


def _agreed(level, t, count):
    """Triangles go the way most of those round them do: a single one of sand in the middle of a wall looks like a mistake."""
    for _ in range(2):
        share = np.bincount(t.ravel(), np.repeat(level, 3).astype(float), count) / np.maximum(np.bincount(t.ravel(), minlength=count), 1)
        level = share[t].mean(1) > .5
    return level


# paints -----------------------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def _ink(name):
    return tuple(tint(name))


def ink(c, name, much):
    """Colours c moved towards a paint by much, 0 to 1 for each row."""
    much = np.clip(much, 0, 1)[:, None]
    return c * (1 - much) + np.array(_ink(name)) * much


def rise(a, low, high):
    """0 below low, 1 above high, and a soft climb between."""
    t = np.clip((a - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


CHALK, PALE, GREY, HONEY, OCHRE, SOOT, WET, SLIME, GUANO = "#e9e4d6", "#d3ccba", "#a8a598", "#d3b384", "#a08257", "#5a584f", "#3a382f", "#56602c", "#f6f4ec"


def coast(tide=.45, honey=.8, birds=.5, seed=0, spray=2.4, sooty=.6):
    """Rock that stands in the sea and the sun: grey and bleached on top, honey on the faces, dark where water runs, a black belt where the spray dries, yellow in the
    notch at the water, then weed. tide: the height of high water; spray: how far up the black belt goes; birds: how much they have whitened the crests."""
    def paint(s):
        big, mid = clouds(s.p, 4.5, seed + 1), clouds(s.p, .9, seed + 4)
        steep = rise(1 - np.abs(s.up), .25, .7)
        c = ink(np.tile(_ink(PALE), (len(s.p), 1)), GREY, .45 + .5 * big + .3 * mid)
        c = ink(c, HONEY, steep * honey * rise(noise(s.p, (9, 9, 1.1), seed + 2) + .6 * mid + .8 * s.hollow, -.35, .75))
        c = ink(c, OCHRE, steep * rise(s.hollow + .25 * mid, .35, .95) * .6)
        c = ink(c, "#85817a", .7 * rise(clouds(s.p, 6, seed + 9) + .25 * mid, -.05, .45))
        c = ink(c, SOOT, sooty * rise(1 - s.up, .3, .9) * rise(noise(s.p, (.6, .6, 6), seed + 3) + .6 * big, 0., .4))
        c = ink(c, GUANO, birds * .8 * steep * rise(noise(s.p, (.42, .42, 7), seed + 6) + .8 * clouds(s.p, 3.4, seed + 8, 2), .42, .7) * (s.z > tide + spray))
        c = ink(c, CHALK, rise(s.edge + .15 * mid, .25, .8) * .75)
        c = ink(c, GUANO, birds * rise(s.up, .3, .8) * rise(s.edge + .5 * big + .3 * mid, .35, .8) * (s.z > tide + 1))
        c = c * (1 - .5 * rise(s.hollow, .3, 1))[:, None]
        return shore(s, c, tide, spray, mid)
    return paint


def shore(s, c, tide, spray, mid):
    """The belts that the sea draws: black where only spray comes, yellow brown between the tides, green and dark below."""
    z = s.z - tide + .22 * mid
    c = ink(c, SOOT, .72 * rise(z, .25, .7) * (1 - rise(z, spray * .45, spray)) * (1 - .6 * s.edge))
    c = ink(c, HONEY, .5 * rise(z, -.25, 0) * (1 - rise(z, .3, .6)))
    c = ink(c, SLIME, .8 * (1 - rise(z, -.25, .12)) * rise(s.up + mid, -.5, .5))
    c = ink(c, WET, .62 * (1 - rise(z, -.35, .02)))
    return ink(c, "#8d8a66", .55 * (1 - rise(z, -1.6, -.5)))


TURF, CRUST, RUSTY, PLUM, DEEP, SILT = "#7f7f58", "#a98f86", "#9c6547", "#6d5263", "#3f474a", "#ece6d6"


def sunk(top=-2., floor=-60., seed=0):
    """Rock that never dries: weed, pink crust and sponges like rust near the top, bare grey and then dark further down, silt on whatever looks up."""
    def paint(s):
        big, mid, deep = clouds(s.p, 9, seed + 1), clouds(s.p, 2.1, seed + 4), np.clip((top - s.z) / (top - floor), 0, 1)
        light = np.exp(-deep * 4.5)
        c = ink(np.tile(_ink("#b3ab98"), (len(s.p), 1)), GREY, .5 + .5 * big)
        c = ink(c, HONEY, .35 * rise(noise(s.p, (16, 16, 2.2), seed + 2), 0, .6) * (1 - np.abs(s.up)))
        c = ink(c, TURF, light * rise(big + .6 * mid, -.3, .5) * .85)
        for k, (name, much) in enumerate(((CRUST, .75), (RUSTY, .6), (PLUM, .55))):
            c = ink(c, name, much * rise(light, .1, .55) * rise(clouds(s.p, 3.2 - k * .7, seed + 7 + k * 3), .3 + .06 * k, .62))
        c = ink(c, SOOT, .7 * rise(noise(s.p, (1.1, 1.1, 9), seed + 3) + .5 * big, .1, .7) * (1 - rise(s.up, .1, .5)))
        c = ink(c, DEEP, .75 * rise(deep, .12, .8))
        c = c * (1 - .6 * rise(s.hollow, .2, .9) + .25 * rise(s.edge, .2, .8))[:, None]
        return ink(c, SILT, rise(s.up + .12 * mid, .62, .86) * (.95 - .4 * deep))
    return paint
