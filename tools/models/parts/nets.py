"""Camouflage nets laid over whatever shall not be seen: a tent, a roof, a lorry, a pile of crates. One that stands on poles of its own is military.camonet; fishing nets are
cloth.netting and beach.hung_net.
"""
import numpy as np

from shop.colour import tint as light
from shop.solids import tube

from . import military          # noqa: F401  the stuff camonet is registered there

GREENS = ("#6b6b3e", "#a08f63", "#47502f")


def camouflage(m, w=7., d=6., under=lambda x, y: np.where((np.abs(x) < 2.6) & (np.abs(y) < 2.), 1.8 - .35 * np.abs(x), 0), tints=GREENS, lift=.05, cut=.45, taut=6, rope=True, plain=False):
    """A camouflage net w by d over something about the origin: under(x, y) is its height there, for whole arrays, and that of the level ground beside it. The net clears
    it by lift, goes straight from one high place to the next, hangs down past its edges as far as it is long and lies on the ground with the rest. taut: how tightly,
    0 to 30. rope: the cord in its hem. 10 triangles a m2 and 13 a metre of hem, plain 3 and none: 7 by 6 m 764 and 126."""
    cell = cut * (1.8 if plain else 1)
    nx, ny = (max(3, round(v / cell)) for v in (w, d))
    v, u = np.meshgrid(np.linspace(d / 2, -d / 2, ny + 1), np.linspace(-w / 2, w / 2, nx + 1), indexing="ij")
    a = m.dice.uniform(0, 6, 4)
    p = _draped(np.stack([u, v], -1), under, max(lift, .12 * cell), cell, 1 + .16 * np.sin((u + v) * 2.9 + a[3]))
    for _ in range(taut):
        p[1:-1, 1:-1, 2] = np.maximum(p[1:-1, 1:-1, 2], (p[:-2, 1:-1, 2] + p[2:, 1:-1, 2] + p[1:-1, :-2, 2] + p[1:-1, 2:, 2]) / 4)
    _lifted(p, under)
    blotch = np.sin(u * 1.5 + a[0]) + np.sin(v * 1.9 + a[1]) + .8 * np.sin((u + v) * 2.4 + a[2])
    paint = np.array([light(c) for c in tints])[np.digitize(blotch, (-.7, .8)) % len(tints)] * 1.2
    uv = np.stack([_run(p.swapaxes(0, 1)).T, -_run(p)], -1) * 1.08 + m.dice.uniform(0, 5, 2)
    m.grid("camonet", p[::-1], uv=uv[::-1], tint=paint[::-1].reshape(-1, 3))
    for hem in (p[0], p[-1], p[:, 0], p[:, -1]) if rope and not plain else ():
        tube(m, "rope", hem, .008, 3, end="none", tint="#8f8a66")


def _run(p):
    """How far each point of a net lies from its middle row, along the net: what its picture goes by, or it would be drawn out where the net hangs."""
    far = np.concatenate([0 * p[:1, :, 0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=-1), 0)])
    return far - far[len(p) // 2]


def _clear(under, x, y, cell):
    """How high a net must lie there so that nothing within a cell of it comes through: on an even slope that is the slope itself, beside a step all of the step."""
    steep = [(under(x + a, y + b) - under(x - a, y - b)) / .08 for a, b in ((.04, 0), (0, .04))]
    steep = [np.where(np.abs(g) < 2, g, 0) for g in steep]
    ring = [(a * cell, b * cell) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1)]
    return np.max([under(x + a, y + b) - steep[0] * a - steep[1] * b for a, b in ring], 0)


def _draped(q, under, lift, cell, long):
    """Where a net's points q come to lie: on what is under them, or beside it, hanging from the nearest place that holds them and then along the ground."""
    spots = np.stack(np.meshgrid(*(np.linspace(-s, s, 70) for s in np.abs(q).max((0, 1)))), -1).reshape(-1, 2)
    tall = under(*spots.T)
    ground = float(tall.min())
    spots = spots[tall > ground + .3]
    if not len(spots):
        return np.concatenate([q, (_clear(under, *np.moveaxis(q, -1, 0), cell) + lift)[..., None]], -1)
    near = np.where((under(*np.moveaxis(q, -1, 0)) > ground + .3)[..., None], q, spots[((q[..., None, :] - spots) ** 2).sum(-1).argmin(-1)])
    far = np.linalg.norm(q - near, axis=-1)
    loose = np.maximum(far - .45 * cell, 0) * long                                             # what goes past the edge; the first half cell stands off, or a corner would come through
    high = _clear(under, near[..., 0], near[..., 1], cell)
    hung = np.minimum(loose, (high - ground) / .95)
    away = np.minimum(far, .45 * cell) + .22 * hung + (loose - hung)
    return np.concatenate([near + (q - near) / np.maximum(far, 1e-9)[..., None] * away[..., None], (high + lift - .95 * hung)[..., None]], -1)


def _lifted(p, under, spare=.015):
    """Lifts a net where it would cut off a ridge or a corner, for between its points it runs straight."""
    for _ in range(2):
        for a, b in ((p[1:], p[:-1]), (p[:, 1:], p[:, :-1]), (p[1:, 1:], p[:-1, :-1]), (p[1:, :-1], p[:-1, 1:])):
            for t in (.2, .4, .6, .8):
                q = a * (1 - t) + b * t
                short = np.maximum(under(q[..., 0], q[..., 1]) + spare - q[..., 2], 0)
                a[..., 2] += short
                b[..., 2] += short
