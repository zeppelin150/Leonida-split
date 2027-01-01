"""Leaves and stems: what every plant here is made of. Leaves are cards cut out of one picture; CELLS in pictures/foliage.py says what there is.

The corners of a card do not face the way the card does but outwards from the middle of its plant, so that a bush takes the light like one round thing.
"""
import numpy as np

from parts.names import Names
from pictures.foliage import CELLS, SIZE, UNIT
from shop.colour import tint as paint
from shop.mesh import unit

UP = np.array([0., 0, 1])
CELLS = Names("leaves", CELLS)


def cell(name, pad=3.):
    """Where a cell lies in the picture: left, bottom, right, top, drawn in by some pixels so that its neighbours never show."""
    left, top, wide, high = (v * UNIT for v in CELLS[name])
    return (left + pad) / SIZE, 1 - (top + high - pad) / SIZE, (left + wide - pad) / SIZE, 1 - (top + pad) / SIZE


def cards(m, name, root, way, face, long, wide=None, droop=0., fold=0., rows=1, tone=1., rise=(1., 1.), tint=None, centre=None, bent=.7, part=(0., 1.), both=False):
    """Many leaves or sprays of one cell at once. root, way and face are N x 3: where each starts, how it grows, where its front looks.
    long and wide are in metres. droop bends the tip away from the front and fold lifts both halves like an open book, in radians. Normals
    lean by bent from the card's own to the line away from centre. tone is how light each card is, or a function of its corners' places;
    rise makes its foot and tip lighter or darker. tint: a paint by name, or a colour as light, or one of either for each card; it only makes the
    picture darker. part shows only that share of the cell, from its bottom up. both lays a second card on the back: what draws the picture
    turns a normal round when it sees the back of a card, and a round bush would have black leaves on its far edge.
    """
    root = np.asarray(root, float).reshape(-1, 3)
    count, turned = len(root), m.dice.random(len(root)) < .5
    each = lambda v: np.broadcast_to(np.asarray(v, float), count).reshape(-1, 1, 1)
    way = unit(np.broadcast_to(way, (count, 3)))
    face = np.broadcast_to(face, (count, 3))
    face = unit(face - way * (face * way).sum(1, keepdims=True))
    u0, v0, u1, v1 = cell(name)
    if wide is None:
        wide = np.asarray(long) * CELLS[name][2] / CELLS[name][3] / (part[1] - part[0])
    t, s = np.linspace(0, 1, rows + 1)[:, None], np.array([-1., 0, 1] if np.any(fold) else [-1., 1])
    bend, fold = each(np.where(np.abs(droop) < 1e-3, 1e-3, droop)), each(fold)[..., None]
    sin, cos = np.sin(bend * t), np.cos(bend * t)
    out = face[:, None] * cos + way[:, None] * sin                                             # where the front looks, row by row
    middle = root[:, None] + each(long) * (way[:, None] * sin + face[:, None] * (cos - 1)) / bend
    right, half, s_ = np.cross(way, face)[:, None, None], each(wide)[..., None] / 2, s[None, None, :, None]
    p = middle[:, :, None] + right * s_ * half * np.cos(fold) + out[:, :, None] * np.abs(s_) * half * np.sin(fold)
    flat = out[:, :, None] * np.cos(fold) - right * np.sign(s_) * np.sin(fold)
    n = flat if centre is None else flat * (1 - bent) + bent * unit(p - np.broadcast_to(centre, (count, 3))[:, None, None])
    lean = (n * flat).sum(-1, keepdims=True)
    n = unit(n + flat * (np.maximum(np.abs(lean), .2) - lean))                                 # never more than square to the card
    u = np.where(turned[:, None], -s, s) * .5 + .5
    uv = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * u[:, None], (v0 + (v1 - v0) * (part[0] + (part[1] - part[0]) * t))[None]), -1)
    light = (tone(p) if callable(tone) else each(tone)) * (rise[0] + (rise[1] - rise[0]) * t[None])
    hue = np.clip(1 + m.dice.normal(0, .035, (count, 1, 1, 3)), .88, 1) * _hue(tint)
    rgb, net = np.clip(np.broadcast_to(light[..., None], p.shape) * hue, 0, 1).reshape(-1, 3), _net(rows, len(s), count)
    if both:
        under = unit(n - 2 * flat * (n * flat).sum(-1, keepdims=True) + UP * .6)               # turned up as far as it goes, as if light came through
        under = unit(under - flat * (.15 + (under * flat).sum(-1, keepdims=True)).clip(0))
        m.put("atlas_leaves", p - flat * .0016, net[:, ::-1], under, uv, tint=rgb * .95)
    m.put("atlas_leaves", p + flat * .0016 * both, net, n, uv, tint=rgb)


def _hue(tint):
    """The colour of some cards, one for each or one for all. Paints are told by name, and numbers are light as they are."""
    if isinstance(tint, str) or tint is not None and len(tint) and isinstance(tint[0], str):
        tint = [paint(t) for t in ([tint] if isinstance(tint, str) else tint)]
    return 1. if tint is None else np.asarray(tint, float).reshape(-1, 1, 1, 3)


def blooms(m, name, at, way, r, deep=.5, tone=1.):
    """Round flowers with some body, each looking along its way: domes, or funnels if deep is below 0. r is their radius. 6 triangles each."""
    at, way = np.asarray(at, float).reshape(-1, 3), unit(np.asarray(way, float).reshape(-1, 3))
    count, b = len(at), np.radians(15 + 60 * np.arange(6))
    side, a = unit(np.cross(way, (.31, .17, .93)))[:, None], (b + m.dice.uniform(0, 6.3, (count, 1)))[..., None]
    ring, r = np.cos(a) * side + np.sin(a) * np.cross(way[:, None], side), np.broadcast_to(r, count)[:, None, None]
    p = at[:, None] + np.concatenate([way[:, None] * deep, ring], 1) * r
    n = np.concatenate([way[:, None], unit(way[:, None] * .7 + ring * np.sign(deep) * .7)], 1)
    u0, v0, u1, v1 = cell(name)
    uv = np.concatenate([[[.5, .5]], .5 + .53 * np.stack([np.cos(b), np.sin(b)], -1)]) * (u1 - u0, v1 - v0) + (u0, v0)
    fan = np.array([(0, k, k % 6 + 1) for k in range(1, 7)]) + 7 * np.arange(count)[:, None, None]
    light = np.clip(np.broadcast_to(tone, count) * m.dice.uniform(.85, 1, count), 0, 1)
    m.put("atlas_leaves", p, fan, n, np.broadcast_to(uv, (count, 7, 2)), tint=np.broadcast_to(light[:, None, None], p.shape).reshape(-1, 3))


def _net(rows, cols, count):
    """The triangles of count nets with rows strips each."""
    i, j = np.meshgrid(np.arange(rows), np.arange(cols - 1), indexing="ij")
    a = (i * cols + j).ravel()
    one = np.concatenate([np.stack([a, a + 1, a + cols + 1], -1), np.stack([a, a + cols + 1, a + cols], -1)])
    return (one[None] + np.arange(count)[:, None, None] * (rows + 1) * cols).reshape(-1, 3)


def stalk(m, name, points, r, tip=.5, seg=5, tone=1.):
    """A stem through points wearing one of the long cells: bark, cane, trunk or stem. r is its radius, tip what is left of it at the end."""
    q = np.asarray(points, float)
    way = unit(np.gradient(q, axis=0))
    side = [unit(np.cross(way[0], UP if abs(way[0, 2]) < .9 else (0., 1, 0)))]
    for w in way[1:]:
        side.append(unit(side[-1] - w * (side[-1] @ w)))
    side, a = np.array(side)[:, None], np.linspace(0, 2 * np.pi, seg + 1)[None, :, None]
    n = np.cos(a) * side + np.sin(a) * np.cross(way[:, None], side)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    thick = r * (1 + (tip - 1) * run / run[-1])[:, None, None]
    u0, v0, u1, v1 = cell(name, 10)
    far = run * min(1., 1 / max(run[-1], 1e-6)) if run[-1] > 1 else run                          # a metre and a half of stem to the cell
    uv = np.stack(np.broadcast_arrays(u0 + (u1 - u0) * np.linspace(0, 1, seg + 1)[None], v0 + (v1 - v0) * far[:, None]), -1)
    m.grid("atlas_leaves", q[:, None] + n * thick, n, uv, tint=np.full((len(q) * (seg + 1), 3), float(tone)))


def bow(a, b, lift=.15, n=5):
    """Points on a curve from a to b that rises above the straight line by that share of its length."""
    a, b, t = np.asarray(a, float), np.asarray(b, float), np.linspace(0, 1, n)[:, None]
    return a + (b - a) * t + UP * lift * np.linalg.norm(b - a) * 4 * t * (1 - t)


def _ring(m, count, loose=.25):
    """Ways round the compass, evenly but not quite."""
    a = (np.arange(count) + m.dice.normal(0, loose, count)) * 2 * np.pi / count + m.rnd(0, 6.3)
    return np.stack([np.cos(a), np.sin(a), np.zeros(count)], -1)
