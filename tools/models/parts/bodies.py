"""Soft bodies in one skin: animals, and whatever else has no edges. What they are is none of this file's business: see animals.py.

A body is a handful of limbs, lines with a width and a height at each of their points. They melt into one another where they meet, one skin is drawn round
all of them, and it is thinned until it has as few triangles as one is willing to pay. Corners stay where the shape bends and where the coat changes its
colour, so that a stripe keeps its edge.
    limbs = dict(back=limb([(0, -.2, .1), (0, .1, .12)], (.05, .06), (.06, .07)), ...)
    skin = draw(limbs, coat, 600)                     # coat(p, n, at) gives linear rgb; at[name] says how far along a limb a point is, how much of it is
                                                      # there, and how near to its back (1) or its belly (-1)
    put(m, "fur", skin)
"""
import itertools
import math

import numpy as np

from shop import stuffs
from shop.colour import tint
from shop.kept import kept
from shop.mesh import box_uv, unit

FAR = 9.                       # metres: nowhere near
stuffs.add("fur", "stone", .3, gain=1.25, bump=.4, dirt=.6)
stuffs.add("plume", "stone", .3, gain=1.25, bump=.3, dirt=.6, two=True)             # single feathers, combs and the like, seen from both sides


# limbs --------------------------------------------------------------------------------------------------------

def flow(v, n):
    """More points along a soft curve through the ones given."""
    v = np.asarray(v, float)
    w = np.concatenate([[2 * v[0] - v[1]], v, [2 * v[-1] - v[-2]]])
    at = np.linspace(0, len(v) - 1 - 1e-9, n)
    k, t = at.astype(int), (at % 1).reshape(-1, *[1] * (v.ndim - 1))
    a, b, c, d = (w[k + j] for j in range(4))
    return b + .5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))


def limb(line, wide, tall=None, up=(0, 0, 1.), n=None):
    """A soft tube through some points, half as wide and half as tall as said at each of them. up is the way its height runs, one for all or one for each
    point: where the spine is, if it is a back."""
    n = n or (len(line) - 1) * 3 + 1
    line, wide, tall = flow(line, n), np.maximum(flow(wide, n), .002), np.maximum(flow(wide if tall is None else tall, n), .002)
    way = unit(np.diff(line, axis=0))
    side = unit(np.cross(way, up if np.ndim(up) == 1 else flow(up, n - 1)))
    return dict(line=line, wide=wide, tall=tall, way=way, side=side, up=np.cross(side, way))


def _off(q, one):
    """How far points lie outside a limb (less than nothing is inside), how far along it, 0 to 1, and how far round it, 1 on its back to -1 below."""
    best, along, top, last = np.full(len(q), FAR), np.zeros(len(q)), np.zeros(len(q)), len(one["way"])
    for k in range(last):
        a, way = one["line"][k], one["line"][k + 1] - one["line"][k]
        t = np.clip((q - a) @ way / max(way @ way, 1e-12), 0, 1)
        off = q - a - t[:, None] * way
        w, h = (one[v][k] + t * (one[v][k + 1] - one[v][k]) for v in ("wide", "tall"))
        x, y, z = off @ one["side"][k], off @ one["up"][k], off @ one["way"][k]
        small = np.minimum(w, h)
        r, s = np.sqrt(x * x + y * y + z * z), np.sqrt((x / w) ** 2 + (y / h) ** 2 + (z / small) ** 2)
        far = np.where(s > 1e-3, r - r / np.maximum(s, 1e-3), -small)
        nearer = far < best
        best, along, top = np.where(nearer, far, best), np.where(nearer, (k + t) / last, along), np.where(nearer, y / np.maximum(r, 1e-9), top)
    return best, along, top


def field(q, limbs, melt, ground=None):
    """How far points lie outside a whole body, and for each limb how far along it they are, how much of it is there and how near its back. melt is how wide
    the limbs melt together; ground is the height of the floor that the body presses on."""
    total, at = np.zeros(len(q)), {}
    for name, one in limbs.items():
        reach = max(one["wide"].max(), one["tall"].max()) + 8 * melt
        near = np.flatnonzero(((q > one["line"].min(0) - reach) & (q < one["line"].max(0) + reach)).all(1))
        along, there, top = np.zeros((3, len(q)))
        off, along[near], top[near] = _off(q[near], one)
        there[near] = np.exp(-np.clip(off / melt, -60, 60))
        total, at[name] = total + there, (along, there, top)
    far = np.where(total > 1e-20, -melt * np.log(np.maximum(total, 1e-20)), FAR)
    return far if ground is None else np.maximum(far, ground - q[:, 2]), {k: (a, w / np.maximum(total, 1e-20), up) for k, (a, w, up) in at.items()}


# for coats ----------------------------------------------------------------------------------------------------

def mix(a, b, t):
    """From one colour to another, point by point."""
    return a + (np.asarray(b) - a) * np.clip(t, 0, 1)[:, None]


def soft(v, a, b):
    """0 below a, 1 above b, and smooth in between."""
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(p, size, seed=0.):
    """Something between -1 and 1 that wanders from place to place, blotches about half as wide as size."""
    a = np.array([(1., .35, -.2), (-.3, 1., .4), (.25, -.45, 1.), (.7, .7, .3)]) * 2 * math.pi / size
    return np.sin(p @ a.T + seed + np.arange(4) * 1.7 + 1.3 * np.sin(p[:, [1, 2, 0, 1]] * 4.4 / size + seed)).mean(1) * 1.5


# a skin round them --------------------------------------------------------------------------------------------

def _wrapped(far, low, high, step):
    """The surface where far(points) is nothing, in a box: points, and triangles that look out. Most of the box is only looked at in steps of four."""
    size = (np.ceil((high - low) / step / 4).astype(int) * 4 + 1)
    spots = np.stack(np.meshgrid(*(low[k] + step * np.arange(size[k]) for k in range(3)), indexing="ij"), -1)
    rough = far(spots[::4, ::4, ::4].reshape(-1, 3)).reshape((size - 1) // 4 + 1)
    d = np.repeat(np.repeat(np.repeat(rough, 4, 0), 4, 1), 4, 2)[tuple(slice(0, n) for n in size)]
    close = np.abs(d) < step * 9
    d[close] = far(spots[close])
    return _net(d, low, step)


def _net(d, low, step):
    """One point in each cell of a grid that the surface runs through, and four-cornered faces between them, cut in two."""
    cells = np.array(d.shape) - 1
    total, count = np.zeros((*cells, 3)), np.zeros(cells)
    for axis, (s, t) in itertools.product(range(3), itertools.product((0, 1), repeat=2)):
        spot = np.insert([s, t], axis, 0)
        a, b = (d[tuple(slice(o, n + o) for o, n in zip(spot + np.eye(3, dtype=int)[axis] * up, cells))] for up in (0, 1))
        cut = (a < 0) != (b < 0)
        total += cut[..., None] * (spot + np.eye(3)[axis] * np.divide(a, a - b, out=np.zeros(cells), where=cut)[..., None])
        count += cut
    there = count > 0
    number = np.full(cells, -1)
    number[there] = np.arange(there.sum())
    faces = [_faces(d, number, axis) for axis in range(3)]
    return low + step * (np.argwhere(there) + total[there] / count[there][:, None]), np.concatenate(faces)


def _faces(d, number, axis):
    """A face across every line of the grid along one axis that goes from inside to outside."""
    u, v = (axis + 1) % 3, (axis + 2) % 3
    inner = [slice(1, -1)] * 3
    a, b = list(inner), list(inner)
    a[axis], b[axis] = slice(0, -1), slice(1, None)
    a, b = d[tuple(a)] < 0, d[tuple(b)] < 0
    at = np.argwhere(a != b)
    out = a[tuple(at.T)]
    at = at + 1 - np.eye(3, dtype=int)[axis]
    e = np.eye(3, dtype=int)
    q = np.stack([number[tuple((at - e[u] * i - e[v] * j).T)] for i, j in ((1, 1), (0, 1), (0, 0), (1, 0))], 1)
    q = np.where(out[:, None], q, q[:, ::-1])
    return np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])


def onto(q, far, times=1, e=.0005):
    """Points moved onto the surface, and the way it looks there."""
    for _ in range(times):
        d = far(q)
        g = np.stack([far(q + v) - d for v in np.eye(3) * e], 1) / e
        q = q - d[:, None] * g / np.maximum((g * g).sum(1), .2)[:, None]
    return q, unit(g)


# thinning -----------------------------------------------------------------------------------------------------

def _cross(p, t):
    return np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])


def _errors(x, t, care):
    """For every corner, a measure of how far any spot would lie from the faces that met there, in place and in colour (Garland and Heckbert's)."""
    a, b, c = (x[t[:, k]] for k in range(3))
    e = unit(b - a)
    f = unit(c - a - ((c - a) * e).sum(1)[:, None] * e)
    m = np.eye(x.shape[1]) - e[:, :, None] * e[:, None] - f[:, :, None] * f[:, None]
    v = -np.einsum("tij,tj->ti", m, a)
    k, size = -(v * a).sum(1), np.linalg.norm(_cross(x[:, :3], t), axis=1) * care[t].mean(1)
    whole = np.zeros((len(x), m[0].size + v[0].size + 1))
    each = np.concatenate([m.reshape(len(t), -1), v, k[:, None]], 1) * size[:, None]
    for j in range(3):
        np.add.at(whole, t[:, j], each)
    return whole


def _asked(x, errors, e):
    """Where the two ends of every edge would best meet, and what that costs."""
    n, both = x.shape[1], errors[e[:, 0]] + errors[e[:, 1]]
    m, v, mid = both[:, :n * n].reshape(-1, n, n), both[:, n * n:-1], (x[e[:, 0]] + x[e[:, 1]]) / 2
    hold = np.maximum(np.trace(m, axis1=1, axis2=2), 1e-9) * 2e-3
    spot = np.linalg.solve(m + np.eye(n) * hold[:, None, None], (mid * hold[:, None] - v)[..., None])[..., 0]
    return spot, np.einsum("ei,eij,ej->e", spot, m, spot) + 2 * (spot * v).sum(1) + both[:, -1] + 1e-3 * hold * ((x[e[:, 0]] - x[e[:, 1]]) ** 2).sum(1)


def _apart(pairs, beside, stuck, most):
    """Of some edges, the cheapest first, those that can go at the same time: none of them next to another, and none that would fold the skin."""
    taken, out = set(), []
    for k, (i, j) in enumerate(pairs):
        if i in taken or j in taken or (i, j) in stuck or len(beside[i] & beside[j]) != 2:
            continue
        taken |= beside[i] | beside[j]
        out.append(k)
        if len(out) >= most:
            break
    return out


def _merged(pairs, beside):
    """Keeps account of which corners lie next to which when the second of each pair becomes the first."""
    for i, j in pairs:
        for k in beside.pop(j):
            beside[k].discard(j)
            if k != i:
                beside[k].add(i), beside[i].add(k)


def _flat(t):
    return (t[:, 0] == t[:, 1]) | (t[:, 1] == t[:, 2]) | (t[:, 2] == t[:, 0])


def thinned(x, t, count, care):
    """A closed skin brought down to about count triangles. x holds the place of every corner and then its colour, care how much each matters."""
    errors, beside = _errors(x, t, care), {k: set() for k in range(len(x))}
    for i, j in np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]).tolist():
        beside[i].add(j)
    stuck, wide = set(), 1.5
    while len(t) > count + 1 and wide < 200:
        e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1) @ (len(x), 1))
        e = np.stack(np.divmod(e, len(x)), 1)
        spot, cost = _asked(x, errors, e)
        share = .1 if len(t) > 5 * count else .025
        order = np.argsort(cost, kind="stable")[:max(8, int(len(e) * share * wide))]
        go = order[np.array(_apart(e[order].tolist(), beside, stuck, max(1, min((len(t) - count) // 2, int(len(beside) * share)))), int)]
        fine = _keeps(x, t, e[go], spot[go])
        stuck.update(map(tuple, e[go[~fine]].tolist()))
        wide, go = 1.5 if fine.any() else wide * 3, go[fine]                                # look further if nothing can go here
        i, j = e[go].T
        x[i], errors[i] = spot[go], errors[i] + errors[j]
        _merged(e[go].tolist(), beside)
        to = np.arange(len(x))
        to[j] = i
        t = to[t]
        t = t[~_flat(t)]
    used, back = np.unique(t, return_inverse=True)
    return x[used], back.reshape(-1, 3)


def _keeps(x, t, pairs, spot):
    """Which edges can go to their new spot without turning a triangle over."""
    y, to = x[:, :3].copy(), np.arange(len(x))
    y[pairs[:, 0]], to[pairs[:, 1]] = spot[:, :3], pairs[:, 0]
    new = to[t]
    was, now = _cross(x[:, :3], t), _cross(y, new)
    bad = ~_flat(new) & ((was * now).sum(1) < .3 * np.linalg.norm(was, axis=1) * np.linalg.norm(now, axis=1))
    spoilt = np.zeros(len(x), bool)
    spoilt[new[bad]] = True
    return ~spoilt[pairs[:, 0]]


def outside(limbs, melt=.012, ground=.002):
    """How far points lie outside a body, as one function of the points."""
    return lambda q: field(q, limbs, melt, ground)[0]


def _slender(limbs, at):
    """How much more a corner matters because what it is on is thin: 1 for a belly, up to 5 for an ear."""
    thick = sum(there * np.interp(along, np.linspace(0, 1, len(limbs[k]["line"])), np.minimum(limbs[k]["wide"], limbs[k]["tall"])) for k, (along, there, _) in at.items())
    return np.clip(.05 / np.maximum(thick, 1e-3), 1, 5)


def draw(limbs, coat, count=600, melt=.012, step=.007, ground=.002, care=None, hue=.05):
    """A skin round some limbs in a coat: points, normals, colours, triangles. melt is how wide the limbs flow together, step how fine the first skin is (no
    limb may be thinner than that), care(p) where corners matter more, hue how many metres out of place weigh as much as a change from black to white."""
    p, n, t = kept(_skin, limbs, melt, step, ground)
    at = field(p, limbs, melt, ground)[1]
    c = np.clip(coat(p, n, at), 0, 1) ** (1 / 2.2)
    x, t = kept(thinned, np.concatenate([p, c * hue], 1), t, count, _slender(limbs, at) * (1 if care is None else care(p)))
    return x[:, :3], onto(x[:, :3], outside(limbs, melt, ground), 2)[1], np.clip(x[:, 3:] / hue, 0, 1) ** 2.2, t


def _skin(limbs, melt, step, ground):
    """The first, fine skin: points, the way it looks there, and triangles."""
    far = outside(limbs, melt, ground)
    every = np.concatenate([one["line"] + s * np.maximum(one["wide"], one["tall"])[:, None] for one in limbs.values() for s in (-1, 1)])
    p, t = _wrapped(far, every.min(0) - 3 * step, every.max(0) + 3 * step, step)
    return *onto(p, far), t


def put(m, stuff, skin):
    """Draws a skin where the model stands, its picture laid on from the side that each triangle looks to."""
    p, n, c, t = skin
    side = np.repeat(np.abs(_cross(p, t)).argmax(1), 3)
    both, back = np.unique(t.ravel() * 3 + side, return_inverse=True)
    q, k = both // 3, both % 3
    m.put(stuff, p[q], back.reshape(-1, 3), n[q], box_uv(p[q], np.eye(3)[k] * np.sign(n[q] + 1e-9)), tint=c[q])


def bead(m, far, spot, look, wide, tall, colours, lean=0., up=(0, 0, 1.), stuff="gloss"):
    """A small lens where a look from spot along a way meets a skin: an eye or a nose, 35 triangles. colours are those of its middle, its rim and, if it has
    one, the ring between them; far is what outside() gives."""
    q = np.asarray(spot, float)[None]
    for _ in range(12):
        q = q + far(q)[:, None] * np.asarray(look)
    q, n = onto(q, far)
    side = unit(np.cross(up, n[0]))
    rise, a, lean = np.cross(n[0], side), np.linspace(0, 2 * math.pi, 8)[:-1] + .2, math.radians(lean)
    flat = (np.cos(a) * wide)[:, None] * (side * math.cos(lean) + rise * math.sin(lean)) + (np.sin(a) * tall)[:, None] * (rise * math.cos(lean) - side * math.sin(lean))
    p = np.concatenate([q + flat - n * max(.0012, .35 * min(wide, tall)), q + flat * .7 + n * .0008, q + n * .0016])
    j = np.arange(7)
    o = (j + 1) % 7
    t = np.concatenate([np.stack(v, 1) for v in ((j, o, o + 7), (j, o + 7, j + 7), (j + 7, o + 7, 0 * j + 14))])
    m.put(stuff, p, t, unit(p - q + n * .012), p[:, :2], tint=np.array([tint(colours[1])] * 7 + [tint(colours[-1])] * 7 + [tint(colours[0])]))


def toes(m, foot, aims, r, tint, stuff="plastic"):
    """Thin toes from a foot, each a spike of three triangles that ends at foot + aim."""
    foot, out = np.asarray(foot, float), []
    for aim in np.asarray(aims, float):
        side = unit(np.cross(aim, (0, 0, 1.))) * r
        ring, end = (foot + side - (0, 0, r * .6), foot + (0, 0, r * 1.3), foot - side - (0, 0, r * .6)), foot + aim
        out += [[ring[(k + 1) % 3], ring[k], end, end] for k in range(3)]
    m.quads(stuff, out, tint=tint)
