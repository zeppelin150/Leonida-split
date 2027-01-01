"""Render as it is left on an old wall: a coat as thick as a finger that has come off in sheets, with a broken edge all round every hole in it, and the bricks behind.

A field says where the coat still holds: above 0 it does. It is made of soft lumps, of places where the wall has lost its coat for a reason, and of what must stay free.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.finish import noise


def lumps(x, z, size, seed, rough=.5):
    """Soft lumps of three sizes one in the other, about -1 to 1."""
    p = np.stack([np.ravel(x), np.full(np.size(x), seed * 3.7), np.ravel(z)], -1)
    total = sum(rough ** k * (noise(p, size / 2.3 ** k, seed + k) - .5) for k in range(4)) * 2 / sum(rough ** k for k in range(4))
    return total.reshape(np.shape(x)) * 1.9


def near(x, z, spots):
    """How deep a place lies in any of some ovals (x, z, half width, half height): 1 in the middle, 0 at the edge, below 0 outside."""
    if not len(spots):
        return np.full(np.shape(x), -9.)
    return np.max([1 - np.hypot((x - a) / r, (z - b) / s) for a, b, r, s in spots], 0)


def coat(m, field, span, rise, step, y, stuff, tone, thick=0., big=5, scale=1.):
    """Draws the coat over span (x0, x1) by rise (z0, z1) in the frame at hand, its face at y and its broken edge thick deep. tone(x, z) gives light values.

    Whole squares are laid together by up to big times big: a wall of a hundred square metres takes about 5,000 triangles at a step of .16. scale is how much finer
    the picture is drawn, as for a Clay.
    """
    xs, zs = (np.linspace(a, b, max(2, round((b - a) / step)) + 1) for a, b in (span, rise))
    f = field(*np.meshgrid(xs, zs, indexing="ij"))
    on = f > 0
    count = on[:-1, :-1].astype(int) + on[1:, :-1] + on[1:, 1:] + on[:-1, 1:]
    quads = [[(xs[i], zs[j]), (xs[i + w], zs[j]), (xs[i + w], zs[j + h]), (xs[i], zs[j + h])] for i, j, w, h in _sheets(count == 4, big)]
    flat, rim = [], []
    for i, j in zip(*np.nonzero((count > 0) & (count < 4))):
        shape, cut = _piece([(xs[i], zs[j], f[i, j]), (xs[i + 1], zs[j], f[i + 1, j]), (xs[i + 1], zs[j + 1], f[i + 1, j + 1]), (xs[i], zs[j + 1], f[i, j + 1])])
        flat += [(shape[0], shape[k], shape[k + 1]) for k in range(1, len(shape) - 1)]
        rim += cut
    _lay(m, stuff, np.array(quads), y, tone, scale), _lay(m, stuff, np.array(flat), y, tone, scale)
    if thick and rim:
        _edge(m, stuff, np.array(rim), y, thick, tone)


def _sheets(full, big):
    """Whole squares laid together: (i, j, how many across, how many up)."""
    left, out = full.copy(), []
    for i, j in zip(*np.nonzero(full)):
        if not left[i, j]:
            continue
        w = h = 1
        while w < big and i + w < left.shape[0] and left[i + w, j]:
            w += 1
        while h < big and j + h < left.shape[1] and left[i:i + w, j + h].all():
            h += 1
        left[i:i + w, j:j + h] = False
        out.append((i, j, w, h))
    return out


def _piece(corners):
    """What is left of one square, and the lines along which it broke, each with the coat on its left. corners run counter-clockwise as (x, z, field)."""
    shape, marks = [], []
    for (x0, z0, a), (x1, z1, b) in zip(corners, corners[1:] + corners[:1]):
        if a > 0:
            shape.append((x0, z0)), marks.append(False)
        if (a > 0) != (b > 0):
            t = a / (a - b)
            shape.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)), marks.append(True)
    n = len(shape)
    return shape, [(shape[k], shape[(k + 1) % n]) for k in range(n) if marks[k] and marks[(k + 1) % n] and math.dist(shape[k], shape[(k + 1) % n]) > 1e-4]


def _lay(m, stuff, q, y, tone, scale):
    """Flat pieces of any one number of corners, in the picture's own place in the wall."""
    if len(q):
        flat = q.reshape(-1, 2)
        k, n = np.arange(len(q)) * q.shape[1], q.shape[1]
        t = np.concatenate([np.stack([k, k + j, k + j + 1], -1) for j in range(1, n - 1)])
        m.put(stuff, np.insert(flat, 1, y, axis=1), t, np.repeat([(0., -1., 0.)], len(flat), 0), flat * scale, tint=tone(flat[:, 0], flat[:, 1]))


def _edge(m, stuff, rim, y, thick, tone):
    """The broken edge: it looks away from the coat, and is paler, as nothing has weathered it for long."""
    a, b = rim[:, 0], rim[:, 1]
    q = np.stack([np.insert(a, 1, y, axis=1), np.insert(a, 1, y + thick, axis=1), np.insert(b, 1, y + thick, axis=1), np.insert(b, 1, y, axis=1)], 1)
    out = np.cross(q[:, 1] - q[:, 0], q[:, 3] - q[:, 0])
    q = np.where((out[:, 0] * (b - a)[:, 1] - out[:, 2] * (b - a)[:, 0] < 0)[:, None, None], q[:, ::-1], q)
    shade = np.repeat(tone(a[:, 0], a[:, 1]) * .5 + light("#b9b4a8") * .42, 4, 0)
    m.quads(stuff, q, tint=shade)


def paved(m, x0, y0, x1, y1, z, walked=lambda x, y: 0., seed=31, step=.5):
    """Bricks underfoot that have been lifted and laid again for a hundred and fifty years: one barrow redder than the next, sandy where people walk (walked gives 0 to 1),
    black where it stays damp."""
    x, y = np.meshgrid(*(np.linspace(a, b, max(2, round((b - a) / step)) + 1) for a, b in ((x0, x1), (y0, y1))))
    p, old = np.stack([x, y, np.full(x.shape, z)], -1), lumps(x, y, 2.6, seed, .8)
    sand = np.clip(walked(x, y) + .4 * lumps(x, y, 1.4, seed + 5, .8), 0, .9)[..., None]
    damp = np.clip(-old - .25, 0, .75)[..., None] * (1 - sand)
    tone = light("#b98f7e") * (1 + .2 * old[..., None])
    tone = (tone * (1 - sand) + light("#bccdc0") * sand) * (1 - damp) + light("#5f6053") * damp
    m.grid("brickfloor", p, np.broadcast_to((0., 0, 1), p.shape), p[..., :2] + m.dice.uniform(0, 5, 2), tint=np.clip(tone, 0, 1).reshape(-1, 3))


def film(m, field, span, rise, step, y, stuff, tone):
    """A skin with no thickness that flakes off by itself: the picture of the stuff decides where, the field how much of it is left (1 all, below .4 nothing)."""
    xs, zs = (np.linspace(a, b, max(2, round((b - a) / step)) + 1) for a, b in (span, rise))
    f = np.clip(field(*np.meshgrid(xs, zs, indexing="ij")), 0, 1)
    left = np.max([f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]], 0)
    i, j = np.nonzero(left > .46)
    c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
    flat = np.stack([np.stack([xs[a], zs[b]], -1) for a, b in c], 1)
    m.quads(stuff, np.insert(flat, 1, y, axis=2), flat, tint=tone(flat[..., 0].ravel(), flat[..., 1].ravel()), fade=np.stack([f[a, b] for a, b in c], 1).ravel())


def scores(m, field, span, rise, y, high=.42, wide=.84, thin=.012, tint="#77726a"):
    """Lines drawn in the coat while it was wet, to pass it off as cut stone, wherever it still holds."""
    level = [((span[0], z), (span[1], z)) for z in np.arange(rise[0] + high, rise[1], high)]
    upright = [((x, z), (x, min(z + high, rise[1]))) for k, z in enumerate(np.arange(rise[0], rise[1], high))
               for x in np.arange(span[0] + wide * (.5 if k % 2 else 1), span[1], wide)]
    q = []
    for lines, side in ((level, np.array([0, thin / 2])), (upright, np.array([-thin / 2, 0]))):
        for a, b in lines:
            q += [[p - side, r - side, r + side, p + side] for p, r in _held(field, np.array(a), np.array(b))]
    if q:
        m.quads("stucco", np.insert(np.array(q, float), 1, y, axis=2), tint=tint)


def _held(field, a, b):
    """The stretches of a line from a to b along which the coat holds."""
    t = np.linspace(0, 1, max(3, round(math.dist(a, b) / .12)) + 1)[:, None]
    p = a + (b - a) * t
    on = np.concatenate([[False], field(p[:, 0], p[:, 1]) > .06, [False]])
    return [(p[s], p[e]) for s, e in zip(np.flatnonzero(on[1:] & ~on[:-1]), np.flatnonzero(on[:-1] & ~on[1:]) - 1) if e > s]
