"""Finds faces that lie on one another and look the same way. A game draws now the one and now the other, dot by dot, so the place flickers as one walks by."""
from collections import namedtuple

import numpy as np

from .far import thumb
from .rays import Rays

NEAR = .0006                   # metres; faces further apart than this keep their order from any distance
HIDE, LEAST, MOST = .03, 2e-4, 6          # what lies this close in front hides both; square metres of the smallest face looked at; spots on a large one
ALIKE = .05                    # a difference between two colours that nobody notices
FEW = .15                      # square metres that nobody minds
AROUND = ((0, 0, 1), (.8, 0, .6), (-.8, 0, .6), (0, .8, .6), (0, -.8, .6), (.55, .55, .63), (-.55, -.55, .63))
Net = namedtuple("Net", "parts p uv c t part two n area rays")


def doubles(parts):
    """Every such place that one can see, largest first: square metres, the two stuffs, a point on it. parts are as shop.glb loads them."""
    net = net_of([q for q in parts if q[0].get("alphaMode", "OPAQUE") != "BLEND"])
    one, two, at, size = _pairs(net)
    if not len(one):
        return []
    (a, clear), (b, through) = _looks(net, one, at), _looks(net, two, at)
    shows = np.flatnonzero(clear & through & (np.abs(a - b).max(1) > ALIKE))
    shows = shows[np.unique(at[shows], axis=0, return_index=True)[1]]          # a spot counts once, however many faces lie there
    places = {}
    for i, j, q, s in zip(one[shows], two[shows], at[shows], size[shows]):
        if seen(net, q, net.n[i]):
            names = sorted(net.parts[net.part[k]][0]["name"] for k in (i, j))
            places.setdefault((*names, *np.round(net.n[i], 1), round(float(q @ net.n[i]), 1)), []).append((s, tuple(q.tolist())))
    return sorted(((sum(s for s, _ in spots), *key[:2], max(spots)[1]) for key, spots in places.items()), key=lambda v: -v[0])


def says(found, most=3):
    """The same in words: nothing if it is hardly worth it."""
    total = sum(f[0] for f in found)
    spots = [f"{area:.2f} m2 {a} on {b} near ({at[0]:.2f}, {at[1]:.2f}, {at[2]:.2f})" for area, a, b, at in found[:most]]
    return [f"{total:.2f} m2 of faces lie on one another and will flicker (forge.py where NAME tells which lines drew them): " + "; ".join(spots)] if total > FEW else []


def net_of(parts):
    """All of them as one thing to measure against."""
    first, count = np.cumsum([0] + [len(q[1]) for q in parts]), [len(q[5]) for q in parts]
    p, uv, c = (np.concatenate([np.asarray(q[k], float) for q in parts]) for k in (1, 3, 4))
    t = np.concatenate([q[5] + f for q, f in zip(parts, first)])
    n = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    long = np.linalg.norm(n, axis=1)
    return Net(parts, p, uv, c, t, np.repeat(np.arange(len(parts)), count), np.repeat([bool(q[0].get("doubleSided")) for q in parts], count),
               n / np.maximum(long, 1e-12)[:, None], long / 2, Rays(p, t))


def _pairs(net):
    """Spots on faces that have a larger one in the same place: both faces, the spot, and the square metres it stands for. A spot comes once for each larger face."""
    many = np.where(net.area > LEAST, np.minimum(MOST, 1 + (net.area * 60).astype(int)), 0)
    one = np.repeat(np.arange(len(net.t)), many)
    inside = .02 + .94 * np.random.default_rng(1).dirichlet((1, 1, 1), len(one))          # off the edges, where a neighbour in the same plane begins
    at = (inside[:, :, None] * net.p[net.t[one]]).sum(1)
    k, two = _under(net, one, at)
    return one[k], two, at[k], (net.area / np.maximum(many, 1))[one[k]]


def _under(net, one, at):
    """Which of these spots lie on a larger face than their own, straight below or above, and on which."""
    n = net.n[one]
    hit = net.rays.through(at + n * NEAR, -n, 2 * NEAR)
    k, at = np.nonzero(hit >= 0)
    i, j = one[k], hit[k, at]
    along = (net.n[i] * net.n[j]).sum(1)
    larger = (net.area[j] > net.area[i]) | (net.area[j] == net.area[i]) & (j > i)
    fits = larger & ((along > .995) | (along < -.995) & (net.two[i] | net.two[j]))
    return k[fits], j[fits]


def _looks(net, tri, at):
    """The colour faces have at these spots, as a screen counts, and whether a cut-out is there at all."""
    a, b, c = (net.p[net.t[tri, k]] for k in range(3))
    whole = net.area[tri] * 2
    w = np.stack([(np.cross(c - b, at - b) * net.n[tri]).sum(1), (np.cross(a - c, at - c) * net.n[tri]).sum(1)], 1) / whole[:, None]
    w = np.concatenate([w, 1 - w.sum(1, keepdims=True)], 1)[:, :, None]
    uv, tint = (w * net.uv[net.t[tri]]).sum(1), (w * net.c[net.t[tri]]).sum(1)
    out = np.ones((len(tri), 4))
    for k in np.unique(net.part[tri]):
        mine = net.part[tri] == k
        out[mine] = picture_at(net.parts[k][0]["pic"], uv[mine])
    return np.sqrt(np.clip(out[:, :3] * tint[:, :3], 0, 1)), out[:, 3] * tint[:, 3] > .5


def picture_at(pic, uv):
    """Colour and cover of a picture at places given as a file has them."""
    if not pic:
        return np.ones((len(uv), 4))
    small = thumb(pic)
    high, wide = small.shape[:2]
    return small[(-uv[:, 1] % 1 * high).astype(int) % high, (uv[:, 0] % 1 * wide).astype(int) % wide][:, (0, 1, 2, 5)]


def seen(net, q, n):
    """Whether anybody could see this spot: nothing close in front, and not inside a closed body, where most looks would meet the backs of faces."""
    start = q + n * .0012
    if net.rays.one(start, n, HIDE)[1] >= 0:
        return False
    side = np.cross(n, (0, 0, 1.) if abs(n[2]) < .9 else (1., 0, 0))
    side /= np.linalg.norm(side)
    ways = np.array(AROUND) @ np.stack([side, np.cross(n, side), n])
    (who,) = net.rays.first([start], ways[None])[1]
    backs = (who >= 0) & ~net.two[who] & ((net.n[who] * ways).sum(1) > 0)
    return backs.sum() * 2 < len(AROUND)
