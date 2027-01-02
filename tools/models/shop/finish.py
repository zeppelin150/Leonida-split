"""The last pass over a model: shade in the corners, dirt near the ground, sun on top. All of it goes into the corner colours."""
import numpy as np

from .colour import tint
from .rays import Rays
from .stuffs import look

NEAR, FAR = .5, 3.
BURIED, DIM = .16, .34          # a corner this dark ends inside something else, where nobody sees it; up to DIM it is a nook, whose dark belongs to the nook alone
LARGE, LIFT = .2, .85          # faces narrower than this keep that dark, such as the laps of boards and tiles; others get most of the light found so far along


def ray_ways(count):
    """Directions spread evenly over a half dome, more of them near its top."""
    k = np.arange(count) + .5
    r, a = np.sqrt(k / count), np.pi * (1 + 5 ** .5) * k
    return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(1 - r * r, 0))], -1)


def shade(m, rays=24, ground=0.):
    """How open each corner is to the sky, 0 to 1: near things count for more. A floor at ground level blocks too."""
    solid = {k: pile.whole() for k, pile in m.piles.items() if not look(k)["alpha"]}
    if not solid:
        return {}
    first = np.cumsum([0] + [len(w[0]) for w in solid.values()])
    tree = Rays(np.concatenate([w[0] for w in solid.values()]), np.concatenate([m.shading(k, w[4]) + f for (k, w), f in zip(solid.items(), first)]))
    ways, out = ray_ways(rays), {}
    for name, pile in m.piles.items():
        p, n, _, _, t = pile.whole()
        if not look(name)["dirt"]:
            continue
        key = np.concatenate([np.round(p, 2), np.round(n, 1)], 1) + 0.
        _, one, back = np.unique(key, axis=0, return_index=True, return_inverse=True)
        back = back.reshape(-1)
        light = _cast(tree, p[one], n[one], ways, ground)
        out[name] = _lifted(light, p[one], n[one], back[t], lambda at, way: _cast(tree, at, way, ways[::2], ground))[back]
    return out


def _lifted(light, p, n, t, see):
    """A wall's corners behind a window frame see nothing, and would spread that dark along a whole board or half a metre up the wall like soot. So each
    takes the light that is found a step along its edges, and a corner in a nook some of it. Where an edge stays hidden and the face is narrow, as under
    the lap of a board, the dark stays."""
    a, b, c = np.concatenate([t[:, way] for way in ((0, 1, 2), (1, 2, 0), (2, 0, 1), (1, 0, 2), (2, 1, 0), (0, 2, 1))]).T
    edge = p[b] - p[a]
    long = np.linalg.norm(edge, axis=1)
    use = (light[a] < DIM) & (long > LARGE)
    a, edge, long, side = a[use], edge[use], long[use], p[c[use]] - p[a[use]]
    found = see(p[a] + edge * np.minimum(.5, LARGE / long)[:, None], n[a])
    hidden, share = found < BURIED, np.clip((DIM - light[a]) / (DIM - BURIED), 0, 1)
    wide = np.linalg.norm(np.cross(edge, side), axis=1) / long
    best = np.zeros(len(p))
    np.maximum.at(best, a[~hidden], (light[a] + share * (found * LIFT - light[a]))[~hidden])
    best[a[hidden & (wide < LARGE)]] = 0
    return np.maximum(light, best)


def _cast(tree, p, n, ways, ground, most=20_000):
    """How much light each corner gets: 1 less what its looks run into. So many corners at a time, or the looks would fill the memory."""
    side = np.cross(n, np.where(np.abs(n[:, 2:]) > .9, [[1., 0, 0]], [[0., 0, 1]]))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    start, top, light = p + n * .012, np.cross(n, side), np.empty(len(p))
    for k in range(0, len(p), most):
        some = slice(k, k + most)
        every = ways[None, :, :1] * side[some, None] + ways[None, :, 1:2] * top[some, None] + ways[None, :, 2:] * n[some, None]
        light[some] = 1 - _lost(tree.first(start[some], every, FAR)[0], every[..., 2], None if ground is None else start[some, 2:] - ground).mean(1)
    return light


def _lost(far, rise, above):
    """What a look costs a corner, by how far it goes: near things count most. above is the corner's height over the ground, which counts less than a wall."""
    if above is not None:
        with np.errstate(divide="ignore", invalid="ignore"):
            hit = np.where(rise < -.05, above / -rise, -1)
        far = np.where((hit >= 0) & (hit < far), hit * 1.6, far)
    return np.where(far < FAR, .55 * np.maximum(0, 1 - far / NEAR) + .45 * (1 - far / FAR), 0)


def noise(p, size, seed=0):
    """Soft lumps from 0 to 1, about size metres across."""
    q = np.asarray(p, float) / size + seed * 17.13
    low = np.floor(q)
    f = q - low
    f = f * f * (3 - 2 * f)
    total = np.zeros(len(q))
    for k in range(8):
        step = np.array([k & 1, k >> 1 & 1, k >> 2 & 1])
        total += np.abs(np.modf(np.sin((low + step) @ (127.1, 311.7, 74.7)) * 43758.5453)[0]) * np.prod(np.where(step, f, 1 - f), 1)
    return total


def finish(m, ground=0., soil="#8f8468", dirt=1., tide=None, rays=24, deep=.62):
    """Shade and age everything. dirt 0 is new, 1 is lived in, 2 is neglected. tide: the height of high water on piles."""
    opened = shade(m, rays, ground)
    earth = tint(soil)
    for name, pile in m.piles.items():
        s = look(name)
        p, n, uv, c, t = pile.whole()
        rgb = c[:, :3] * s["gain"]
        if name in opened:
            o = np.clip(opened[name], 0, 1)[:, None]
            rgb = rgb * (1 - deep * s["dirt"] * (1 - o) ** 1.15)
            rgb = _age(rgb, p, n, o, earth, dirt * s["dirt"], ground, tide)
        c[:, :3] = np.clip(rgb, 0, 1)
    return m


def _age(rgb, p, n, opened, earth, dirt, ground, tide):
    lumps = noise(p, 2.3, 1) * .6 + noise(p, .7, 2) * .4
    if ground is not None:
        low = np.clip(1 - (p[:, 2] - ground) / (.25 + .75 * lumps), 0, 1) ** 1.6 * (p[:, 2] > ground - .3)
        rgb = _stain(rgb, earth, np.clip(low * .42 * dirt, 0, .7))
    rgb = _stain(rgb, earth * .5, np.clip((1 - opened[:, 0]) * lumps * .26 * dirt, 0, .5))
    rgb = rgb * (1 - .12 * dirt * (lumps - .5))[:, None]
    if tide is not None:
        wet = np.clip((tide + .25 * (lumps - .5) - p[:, 2]) / .12, 0, 1)
        rgb = rgb * (1 - .72 * wet[:, None] * np.array([1., .86, .95]))
    return rgb


def _stain(rgb, colour, how):
    """Dirt over paint: darkens towards the dirt's own colour."""
    how = how[:, None]
    return rgb * (1 - how) + rgb * colour * how * 1.6
