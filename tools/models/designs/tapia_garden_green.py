"""What is clipped and planted in the grounds of Hacienda Tapia: box hedges along any line, a cypress cut into a spiral, beds of flowers as thick as a carpet.

All of it is made for a garden of some four hundred square metres, so a metre of hedge costs 60 to 120 triangles and a square metre of flowers about 90.
"""
import numpy as np

from parts.leaves import cards
from shop.mesh import net_normals, unit
from shop.outline import grow

SIDES = np.array([(.5, 0), (.5, .5), (.47, .84), (.36, .99), (0, 1.03), (-.36, .99), (-.47, .84), (-.5, .5), (-.5, 0)])[::-1]          # a clipped hedge cut across, from its left side to its right: share of its width and height
LOW = SIDES[[0, 2, 3, 5, 6, 8]]                                                                                                        # the same for one that one looks down on


def spaced(path, step, closed=False):
    """Points along a line no further apart than step, its corners among them."""
    p = np.asarray(path, float)
    ends = np.roll(p, -1, 0) if closed else p[1:]
    out = [a + (b - a) * np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(b - a) / step))) + 1)[:-1, None] for a, b in zip(p, ends)]
    return np.concatenate(out + ([] if closed else [p[-1:]]))


def boxrow(m, path, high=.4, deep=.35, z=0., closed=False, each=10., low=False, step=.45, kind="button", tone=1.):
    """A clipped hedge along points (x, y): a close skin of leaves, and each sprays a metre that the shears missed. low draws one that stands under knee height with fewer faces."""
    p, cut = spaced(path, step, closed), LOW if low else SIDES
    rims = _rims(p, cut[:, 0] * deep, closed)
    net = np.stack([np.column_stack([r, np.full(len(r), z + high * up)]) for r, up in zip(rims, cut[:, 1])], 1)
    net[:, 1:-1] += m.dice.normal(0, .012, (len(p), len(cut) - 2, 3))
    if closed:
        net = np.concatenate([net, net[:1]])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(net[:, len(cut) // 2], axis=0), axis=1))])
    round_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cut * (deep, high), axis=0), axis=1))])
    up = np.clip((net[..., 2] - z) / high, 0, 1)
    n = net_normals(net)
    light = np.repeat((tone * (.55 + .45 * up ** .8) * m.dice.normal(1, .05, up.shape)).reshape(-1, 1), 3, 1)
    m.grid("leaves", net, n, np.stack(np.broadcast_arrays(far[:, None], round_[None]), -1) + m.slide(), tint=light)
    if not closed:
        for k, out in ((0, -1), (-1, 1)):
            _end(m, net[k][::out], out * unit(net[-1, 0] - net[-2, 0] if out > 0 else net[1, 0] - net[0, 0]), z, high, tone)
    _sprays(m, net, n, int(far[-1] * each), kind, tone, high)


def _rims(p, sides, closed):
    """Lines beside a path, as far to its right as sides says."""
    if closed:
        return [grow(p, side) for side in sides]
    way = unit(np.gradient(p, axis=0))
    return [p + np.stack([way[:, 1], -way[:, 0]], -1) * side for side in sides]


def _end(m, ring, way, z, high, tone):
    """Where a hedge stops."""
    t = [(0, k, k + 1) for k in range(1, len(ring) - 1)]
    light = np.repeat((tone * (.55 + .45 * (ring[:, 2:] - z) / high)), 3, 1)
    m.put("leaves", ring, t, np.repeat([way], len(ring), 0), ring[:, [1, 2]] + ring[:, [0, 0]], tint=light)


def _sprays(m, net, n, count, kind, tone, high):
    """Sprays on random places of a skin, standing out of it by a finger or two."""
    if not count:
        return
    i, j = m.dice.integers(0, len(net) - 1, count), m.dice.integers(1, net.shape[1] - 2, count)
    u, v = m.dice.random((count, 1)), m.dice.random((count, 1))
    at = (net[i, j] * (1 - u) + net[i + 1, j] * u) * (1 - v) + (net[i, j + 1] * (1 - u) + net[i + 1, j + 1] * u) * v
    out = unit(n[i, j] + n[i, j + 1] + (0, 0, .25))
    way = unit(out * .35 + (0, 0, .15) + m.dice.normal(0, .5, at.shape))             # lying close to the skin: what stands up against the light shows as black specks from afar
    cards(m, kind, at - out * .05, way, out + m.dice.normal(0, .3, at.shape), m.dice.uniform(.08, .125, count) * (.7 + .6 * min(high, .7)), fold=.3, tone=tone * m.dice.uniform(1.25, 1.6, count), centre=at - out - (0, 0, .6), bent=1.)


def spiral(m, high=1.6, r=.42, turns=2.6, each=230):
    """A cypress cut into a screw: a full round ribbon of leaves winds up its stem with a narrow groove above it. 1,900 triangles."""
    a, t = np.linspace(0, 2 * np.pi, 19), np.linspace(0, 1, 46)
    edge = lambda a, t: np.clip((1 - t) ** .8, .03, 1) * r * (1 - .62 * _groove(t * turns - a / 2 / np.pi) * np.clip((1 - t) * 6, 0, 1))
    ring = edge(a[None], t[:, None]) * m.dice.normal(1, .02, (46, 19))
    ring[:, -1] = ring[:, 0]
    net = np.stack([ring * np.cos(a), ring * np.sin(a), np.repeat(t[:, None] * high, 19, 1)], -1)
    n = net_normals(net)
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    deep = ring / (np.clip((1 - t) ** .8, .03, 1) * r)[:, None]                          # dark in the groove, light on the rim
    m.grid("leaves", net, n, np.stack([np.broadcast_to(a * r, ring.shape), np.broadcast_to(t[:, None] * high, ring.shape)], -1), tint=np.repeat((.4 + .85 * np.clip(deep * 1.5 - .5, 0, 1)).reshape(-1, 1), 3, 1))
    t, a = 1 - m.dice.random(each) ** .6, m.dice.uniform(0, 2 * np.pi, each)
    far = edge(a, t)
    out = np.stack([np.cos(a), np.sin(a), np.full(each, .3)], -1)
    at = np.stack([far * np.cos(a), far * np.sin(a), t * high], -1)
    cards(m, "button", at - out * .05, out * .5 + (0, 0, .5) + m.dice.normal(0, .3, at.shape), out, m.dice.uniform(.05, .085, each), fold=.3, tone=1.35 * np.clip(far / np.clip((1 - t) ** .8 * r, .01, 9) + .1, .4, 1), centre=at - out, bent=1.)


def _groove(s):
    """How deep the groove is at a place along the screw, from 0 to 1: it takes two fifths of each turn, the round ribbon the rest."""
    s = np.abs(s % 1 - .5)
    return np.clip(1 - s / .27, 0, 1) ** .8 + .12 * np.clip(s / .5, 0, 1) ** 3


def bedding(m, outline, paint, z=.16, high=.24, cell=.38, each=44, size=.15, inside=None):
    """A bed planted so thick that one sees no earth: a low cushion of leaves over any convex outline, and flowers looking up out of it. paint(x, y) names the flower at each place,
    None for leaves alone; inside(x, y) tells of places whether they belong to the bed, if the outline holds more than that."""
    o = np.asarray(outline, float)
    (x0, y0), (x1, y1) = o.min(0), o.max(0)
    _cushion(m, (x0, y0, x1, y1), z, high, cell, inside)
    count = int((x1 - x0) * (y1 - y0) * each)
    p = np.stack([m.dice.uniform(x0, x1, count), m.dice.uniform(y0, y1, count)], -1)
    if inside is not None:
        p = p[inside(p[:, 0], p[:, 1])]
    names = np.array([paint(x, y) or "" for x, y in p])
    at = np.column_stack([p, z + high * m.dice.uniform(.95, 1.35, len(p))])
    for name in sorted(set(names) - {""}):
        blossoms(m, name, at[names == name], size, .42)


def blossoms(m, name, at, size=.14, loose=.3):
    """Flowers of one kind at the places given, looking up, each a little another way: loose says how much. 2 triangles each."""
    up = m.dice.normal(0, loose, at.shape) + (0, 0, 1.)
    way, long = unit(np.cross(up, m.dice.normal(0, 1, up.shape))), size * m.dice.uniform(.8, 1.25, len(at))
    cards(m, name, at - way * long[:, None] / 2, way, up, long, tone=m.dice.uniform(.78, 1., len(at)), centre=at - (0, 0, 1.), bent=.5)


def _cushion(m, box, z, high, cell, inside):
    """The leaves of a bed, lumpy, down to the ground at its edges."""
    x0, y0, x1, y1 = box
    xs, ys = np.linspace(x0, x1, max(3, round((x1 - x0) / cell) + 1)), np.linspace(y0, y1, max(3, round((y1 - y0) / cell) + 1))
    x, y = np.meshgrid(xs, ys)
    p = np.stack([x, y, z + high * m.dice.uniform(.65, 1.1, x.shape)], -1)
    light = np.repeat(np.clip((p[..., 2] - z) / high, .5, 1).reshape(-1, 1) * .8, 3, 1)
    if inside is None:
        m.grid("leaves", p, net_normals(p), p[..., :2], tint=light)
        return
    keep = inside(x, y).reshape(-1)
    i = (np.arange(len(ys) - 1)[:, None] * len(xs) + np.arange(len(xs) - 1)).ravel()
    t = np.concatenate([np.stack([i, i + 1, i + len(xs) + 1], -1), np.stack([i, i + len(xs) + 1, i + len(xs)], -1)])
    m.put("leaves", p, t[keep[t].any(1)], net_normals(p), p[..., :2], tint=light)
