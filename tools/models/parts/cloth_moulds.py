"""The moulds of washing: a small cloth solver lets a garment or a sheet hang from its pegs, once for each of four ways to hang. cloth.garment stamps them out."""
import functools
import math

import numpy as np


def _odd(*key):
    """A fixed number from 0 to 1 for each key: a mould must come out the same whichever model asks for it first."""
    return abs(math.sin(sum(k * w for k, w in zip(key, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1


def _ties(table, gap):
    """Threads between the points of a net: along both ways, across each square, and weak ones over two squares that keep folds from closing."""
    out, (rows, cols) = [], table.shape
    for di, dj, firm, push in ((0, 1, 1, 0), (1, 0, 1, 0), (1, 1, .35, 0), (1, -1, .35, 0), (0, 2, .04, 1), (2, 0, .04, 1)):
        i, j = np.meshgrid(np.arange(rows - di), np.arange(max(0, -dj), cols - max(0, dj)), indexing="ij")
        a, b, near = table[i, j].ravel(), table[i + di, j + dj].ravel(), np.minimum(np.minimum(j, j + dj), cols - 2)
        cut = (gap[i, near] | gap[i + di, near]).ravel() & (dj != 0)
        keep = (a >= 0) & (b >= 0) & (a != b) & ~cut
        out.append(np.stack([a, b, np.full(a.size, firm), np.full(a.size, push)], -1)[keep])
    return np.unique(np.concatenate(out), axis=0)


def _settle(p, flat, ties, held, steps=70, rounds=10, wind=0., keep=0., over=None, fall=.0026):
    """Lets a net of threads drop and come to rest. held points stay. wind blows towards +y, in parts of gravity. keep holds folds where they are."""
    i, j, firm, push = ties[:, 0].astype(int), ties[:, 1].astype(int), ties[:, 2], ties[:, 3] > 0
    long, n = np.linalg.norm(flat[j] - flat[i], axis=1), len(p)
    share = 1.5 / np.maximum(np.bincount(i, firm, n) + np.bincount(j, firm, n), 1e-6)[:, None]
    spots, old, home = p[held].copy(), p.copy(), p[:, 0].copy()
    drop = np.stack([np.zeros(n), wind * (.6 + .5 * np.sin(flat[:, 0] * 2.7 + flat[:, 2] * 1.9)), np.full(n, -1.)], -1) * fall
    for _ in range(steps):
        p, old = p + (p - old) * .94 + drop, p
        p[:, 0] += (home - p[:, 0]) * keep
        for _ in range(rounds):
            d = p[j] - p[i]
            size = np.sqrt((d * d).sum(1)) + 1e-9
            off = np.where(push, np.minimum(size - long, 0), size - long)
            d *= (off * firm / size * .5)[:, None]
            p = p + np.stack([np.bincount(i, d[:, k], n) - np.bincount(j, d[:, k], n) for k in range(3)], -1) * share
            p[held] = spots
            p = over(p) if over else p
    return p


def _legs(rows):
    """Trousers as rows of (height, half width, half the gap between the legs)."""
    return [(z, (-a, -(a + g) / 2, -g, g, (a + g) / 2, a)) for z, a, g in rows]


_ARMS = (-.46, -.36, -.26, -.12, 0, .12, .26, .36, .46)
CUTS = {  # rows from the top: height, and where the points are across it (nan: no cloth there)
    "shirt": [(z, _ARMS) for z in (0, -.11, -.22)] + [(z, (math.nan,) * 2 + _ARMS[2:7] + (math.nan,) * 2) for z in (-.34, -.46, -.58, -.7)],
    "trousers": _legs([(0, .2, 0), (-.13, .225, 0), (-.27, .24, 0), (-.41, .25, .02), (-.54, .25, .03), (-.68, .25, .035), (-.82, .25, .04), (-.95, .255, .045), (-1.08, .26, .045)]),
    "shorts": _legs([(0, .2, 0), (-.12, .225, 0), (-.24, .245, 0), (-.34, .265, .02), (-.46, .28, .03)]),
    "dress": [(z, tuple(a * k / 3 for k in range(-3, 4))) for z, a in ((0, .17), (-.12, .2), (-.25, .19), (-.37, .165), (-.5, .23), (-.66, .31), (-.83, .38), (-1., .44))],
}
REPEAT = {"shirt": .46, "trousers": .54, "shorts": .46, "dress": .5}       # metres down one repeat of a print: it has to end on a row
PEGGED = {"shirt": (2, 6), "trousers": (0, 5), "shorts": (0, 5), "dress": (1, 5)}              # columns with a peg
SHEETS = {"sheet": (1.8, 1.4, 13, 9, 4), "cloth": (1.1, .95, 10, 8, 3), "towel": (.68, 1.2, 7, 10, 2), "case": (.5, .7, 6, 7, 2)}   # wide, tall, points, pegs


@functools.lru_cache(maxsize=None)
def hung(kind, take):
    """A single cloth on its pegs, as a net of points, and where the pegs are along the line."""
    w, h, cols, rows, pegs = SHEETS[kind]
    x, z = np.meshgrid(np.linspace(-w / 2, w / 2, cols), np.linspace(0, -h, rows))
    flat = np.stack([x.ravel(), 0 * x.ravel(), z.ravel()], -1)
    held = np.unique(np.round(np.linspace(0, cols - 1, pegs)).astype(int))
    slack = np.array([.97 - .2 * _odd(take, k, 1) for k in range(pegs - 1)])          # some lengths are pulled nearly tight, others hang loose
    at = np.concatenate([[0], np.cumsum(slack * np.diff(flat[held, 0]))])
    k = np.clip(np.searchsorted(flat[held, 0], flat[:, 0], "right") - 1, 0, pegs - 2)
    span, down = np.diff(flat[held, 0])[k], -flat[:, 2]
    deep = span / math.pi * np.sqrt(1 / slack[k] - 1) * (1 + .4 * np.sin(k * 2.1 + take))
    turn = 2 * math.pi * (flat[:, 0] - flat[held, 0][k]) / span + .9 * np.sin(down * 1.7 + take * 2 + k) * down / h
    fold = -deep * np.cos(turn) * np.clip(down / .3, 0, 1) + .012 * np.sin(flat[:, 0] * 7 + down * 5 + take)
    p = np.stack([np.interp(flat[:, 0], flat[held, 0], at - at[-1] / 2), fold, flat[:, 2]], -1)
    ties = _ties(np.arange(rows * cols).reshape(rows, cols), np.zeros((rows, cols - 1), bool))
    return _settle(p, flat, ties, held, wind=.1 + .12 * _odd(take, 5), keep=.03).reshape(rows, cols, 3), p[held, 0]


def _cut(kind, legs):
    """A garment's front laid flat: where its points are, which stands where, where there is no cloth, and who is sewn to the back."""
    x = np.array([r[1] for r in CUTS[kind]])
    z, table = np.repeat([[r[0]] for r in CUTS[kind]], x.shape[1], 1), np.where(np.isnan(x), -1, np.arange(x.size).reshape(x.shape))
    gap = ~(np.diff(x, axis=1) > (.092 if legs else 0))             # where there is no cloth, and where legs part
    shut = np.pad(gap, ((0, 0), (1, 0)), constant_values=True) != np.pad(gap, ((0, 0), (0, 1)), constant_values=True)
    if legs:
        table[:3, 3], shut[:2, 2:4] = table[:3, 2], False
    if kind == "shirt":                                             # shoulders and under the sleeves, but not the neck or the cuffs
        shut[:3] = False
        shut[0:3:2, (0, 1, 2, -3, -2, -1)] = True
    return np.nan_to_num(x), z, table, gap, shut.ravel()


@functools.lru_cache(maxsize=None)
def sewn(kind, take):
    """A garment of two layers on its pegs. One take in four hangs upside down by the hem, as some shirts and trousers do."""
    legs = kind in ("trousers", "shorts")
    x, z, table, gap, shut = _cut(kind, legs)
    n, flip = x.size, take % 4 == 3 and kind != "dress"
    i, j = np.nonzero(~gap[:-1] & ~gap[1:])
    quads, back = np.stack([table[i, j], table[i + 1, j], table[i + 1, j + 1], table[i, j + 1]], -1), np.where(shut, 0, n) + np.arange(n)
    ties = _ties(table, gap)
    ties = np.concatenate([ties, np.column_stack([back[ties[:, :2].astype(int)], ties[:, 2:]])])
    arm = np.maximum(np.abs(x) - .2, 0) * (kind == "shirt")         # sleeves are cut to hang, and hang lower than that
    flat = np.stack([x - .2 * np.sign(x) * arm, 0 * x, z - (.7 - .6 * flip) * arm], -1).reshape(-1, 3)
    p = flat * (.95, 1, -1 if flip else 1) + (0, 0, z.min() * flip)
    p = np.concatenate([p, p])
    p[:, 1] = np.repeat([-.02, .02], n) * ~np.tile(shut, 2) + .012 * np.sin(p[:, 0] * 11 + p[:, 2] * 6 + take)
    held = table[-1 if flip else 0, list((0, 2, 3, 5) if flip and legs else PEGGED[kind])]
    held = np.unique(np.concatenate([held, back[held]]))
    p[held, 1] *= .2
    inside = np.nonzero(~shut)[0]
    stand = .022 + .03 * np.sin(np.clip(z.ravel()[inside] / z.min(), 0, 1) * 2.8)          # air gets in, most of all in the middle

    def apart(p):
        short = np.maximum(stand - p[inside + n, 1] + p[inside, 1], 0) / 2
        p[inside, 1] -= short
        p[inside + n, 1] += short
        return p
    p = _settle(p, np.concatenate([flat, flat]), ties, held, steps=55, rounds=9, wind=.1 + .1 * _odd(take, 7), over=apart)
    col = np.tile((0, .25, .5, .5, .75, 1) if legs else np.linspace(0, 1, x.shape[1]), len(x))
    print_ = np.stack([col * 2, z.ravel() / REPEAT[kind]], -1)
    whole = np.stack([x.ravel() / .92 + .5 if kind == "shirt" else col, 1 - z.ravel() / (z.min() if legs else -.92)], -1)
    return p, np.concatenate([quads, back[quads][:, ::-1]]), np.tile(print_, (2, 1)), np.tile(whole, (2, 1)), np.unique(np.round(p[held, 0], 2))
