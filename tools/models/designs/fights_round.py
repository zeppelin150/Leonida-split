"""Round things that somebody will crouch behind for minutes, so that they have to be round: tyres with a hole and a tread, oil drums, sandbags that bulge
and are pinched at their ends. The shared ones are made to be seen from across a yard."""
import math

import numpy as np

from parts import military, yard_more
from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import box, lathe

BAG = (.56, .34, .195)
LONGWAYS = ((-.5, .72, .5), (-.42, .9, .78), (-.24, 1., 1.), (.02, 1.02, 1.05), (.26, 1., 1.), (.43, .88, .76), (.5, .7, .48))          # along a bag: how wide and how high it is there


def tyre(m, x, y, z, r=.33, wide=.2, tread=True, seg=20, tint="#8d877d"):
    """One tyre lying flat, open in the middle, dust along its shoulder. 700 triangles, 400 without its blocks."""
    from .fights_gear import _lugs
    a, h = r * .58, wide / 2
    with m.at(x, y, z + h, turn=m.rnd(0, 360), tip=m.rnd(-1.5, 1.5)):
        low = r - .01 * tread
        lathe(m, "rubber", [(a, -h * .94), (a * 1.14, -h), (r * .93, -h * .98), (low, -h * .7), (low, h * .7), (r * .93, h * .98), (a * 1.14, h), (a, h * .94)], seg=seg, limit=42, tint=tint, vary=.08)
        lathe(m, "rubber", [(a, h * .94), (a * 1.42, h * .68), (a * 1.42, -h * .68), (a, -h * .94)], seg=seg, limit=50, tint="#4d4944")
        lathe(m, "rubber", [(r * .86, h * .991), (r * .8, h * 1.012), (r * .76, h * .996)], seg=seg, limit=80, tint="#a5977c")
        if tread:
            _lugs(m, low - .002, r, h * .8, 16)


def tyres(m, n, x, y, z=0., r=.33, wide=.2, tread=True):
    """A stack of them, none straight on the one below."""
    for k in range(n):
        tyre(m, x + m.rnd(-.03, .03) * bool(k), y + m.rnd(-.03, .03) * bool(k), z + k * wide, r, wide, tread)


def drum(m, x, y, z=0., tint="#6d4a3a", fill="empty", rusty=.6, seg=22):
    """An oil drum without corners. fill: None (shut), concrete, water or empty. 700 triangles."""
    r, h = .292, .88
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        lathe(m, "steel", yard_more._drum_line(r, h, fill, False), seg=seg, limit=35, tint=tint, vary=.05)
        if fill:
            deep = .05 if fill == "empty" else h - .09
            lathe(m, {"concrete": "cement", "water": "tar"}.get(fill, "rust"), [(r - .004, deep), (r * .5, deep + .012 * (fill == "concrete")), (0, deep)], seg=seg, limit=60)
        _rust(m, r + .0035, h, rusty, seg)


def _rust(m, r, h, rusty, seg):
    """Rust round its foot and under its rim, reaching further in some places than in others."""
    a = np.linspace(0, math.tau, seg + 1)
    n, slide = np.stack([np.cos(a), np.sin(a), 0 * a], -1), m.dice.uniform(0, 5, 2)
    for z0, z1, up in ((.015, .265, 1), (.62, h - .012, 0)):
        reach = m.dice.uniform(.1, .5, seg + 1)
        reach[-1] = reach[0]
        net = np.stack([n * r + (0, 0, z) for z in (z0, z1)])
        fade = np.stack([.5 / (1 - np.clip(reach * rusty * (k == up) * 1.7, 0, .49)) for k in (1, 0)])
        m.grid("rustspots", net, np.stack([n, n]), np.stack([np.stack([a * r, 0 * a + z], -1) for z in (z0, z1)]) + slide, tint="#e6cdb2", fade=fade.ravel())


# sandbags ---------------------------------------------------------------------------------------------------------

def _bag(seg, rings):
    """One bag a metre long, wide and high: points, normals, its place in the picture of jute, triangles."""
    a = (np.arange(seg + 1) + .5) / seg * math.tau
    c, s = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .72
    p = np.array([np.stack([0 * a + at, w * c / 2, .5 + high * s / 2], -1) for at, w, high in rings])
    n = np.stack([np.repeat([[q[0] ** 3 * 9] for q in rings], seg + 1, 1), np.repeat(c[None], len(rings), 0), np.repeat(s[None], len(rings), 0)], -1)
    uv = np.stack(np.broadcast_arrays(p[..., 0] + .5, np.abs(np.linspace(-1, 1, seg + 1))), -1)
    i, j = np.meshgrid(np.arange(len(rings) - 1), np.arange(seg), indexing="ij")
    b = (i * (seg + 1) + j).ravel()
    t = [np.stack([b, b + 1, b + seg + 2], -1), np.stack([b, b + seg + 2, b + seg + 1], -1)]
    first, lid = len(rings) * (seg + 1), np.array([(0, k, k + 1) for k in range(1, seg - 1)])
    ends = np.concatenate([p[0], p[-1]])
    t += [lid[:, ::-1] + first, lid + first + seg + 1]
    return (np.concatenate([p.reshape(-1, 3), ends]), np.concatenate([n.reshape(-1, 3), np.repeat([(-1., 0, 0), (1., 0, 0)], seg + 1, 0)]),
            np.concatenate([uv.reshape(-1, 2), ends[:, 1:] * (.5, .3) + (.5, .2)]), np.concatenate(t))


def bags(m, at, turn=0., size=BAG, tints=military.EARTH, much=2):
    """Sandbags at spots x, y, z, turned so far, each filled and slumped in its own way. 160 triangles a bag; much=1 takes 96, for walls of them, 0 takes 44, for
    walls that nobody comes near."""
    p, n, uv, t = _bag((6, 10, 12)[much], [LONGWAYS[k] for k in ((0, 2, 4, 6), (0, 1, 3, 5, 6), range(7))[much]])
    at = np.reshape(at, (-1, 3)).astype(float)
    many, cell = len(at), military.CELLS["burlap"][0]
    big = np.array(size) * (1 + m.dice.normal(0, (.03, .05, .05), (many, 3)))
    wave, lean = m.dice.uniform(0, 6, (many, 1)), m.dice.uniform(-.14, .14, (many, 1))
    q = np.repeat(p[None], many, 0)
    q[..., 1] += .05 * np.sin(q[..., 0] * 4 + wave) + lean * (q[..., 2] - .5)
    q[..., 2] *= 1 + .07 * np.sin(q[..., 0] * 7 + 2 * wave)
    q = q * big[:, None]
    q[..., 2] -= (p[:, 0] * 2) ** 2 * m.dice.uniform(.06, .2, (many, 1)) * big[:, 2:]          # the ends droop over the joints below
    a = np.radians(np.broadcast_to(turn, many))[:, None]
    way = unit(np.broadcast_to(n, q.shape) / big[:, None])
    q, way = (np.stack([v[..., 0] * np.cos(a) - v[..., 1] * np.sin(a), v[..., 0] * np.sin(a) + v[..., 1] * np.cos(a), v[..., 2]], -1) for v in (q, way))
    turned = np.where(m.dice.random((many, 1, 2)) < .5, uv, 1 - uv)
    uv = (np.clip(turned, 0, 1) * (1 - 16 / 512) + 8 / 512 + (cell % 4, 3 - cell // 4)) / 4
    tone = np.array([light(c) for c in tints])[m.dice.integers(len(tints), size=many)] * (1 + m.dice.normal(0, .07, (many, 1)))
    m.put(military.SACK, q + at[:, None], t + np.arange(many)[:, None, None] * len(p), way, uv, tint=np.repeat(tone, len(p), 0))


def wall(m, points, high, worn=.25, tints=military.EARTH, much=1):
    """A wall of bags along points: joints broken, the odd courses ended with a bag laid across, the top one ragged. Spilt earth inside stops the daylight."""
    path, step = np.array(points, float), BAG[2] * .84
    run = np.append(0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1)))
    long, rows, out = run[-1], max(1, round(high / step)), []
    for r in range(rows):
        n = max(1, round(long / .5))
        s = (np.arange(n) + .5) * long / n if r % 2 == 0 else np.concatenate([[.17], np.linspace(.6, long - .6, n - 1), [long - .17]])
        across = np.zeros(len(s)) if r % 2 == 0 else np.array([90.] + [0.] * (n - 1) + [90.])
        keep = m.dice.random(len(s)) >= worn * (r == rows - 1)
        at, way = military._on(path, s)
        in_ = np.stack([-way[:, 1], way[:, 0]], -1) * (.17 + .006 * r + m.dice.normal(0, .012, (len(s), 1)))
        sink = .02 * np.sin(s * 1.3 + 1) + .012 * np.sin(s * 3.1)
        turn = np.degrees(np.arctan2(way[:, 1], way[:, 0])) + across + m.dice.normal(0, 3.5, len(s))
        out.append(np.column_stack([at + in_, np.maximum(r * step + sink * r / rows, 0), turn])[keep])
    out = np.concatenate(out)
    bags(m, out[:, :3], out[:, 3], tints=tints, much=much)
    for a, b in zip(path, path[1:]):
        with m.along(a, b):
            box(m, "soil", (.12, .12, 0), (math.dist(a, b) - .12, .22, high - .2), 0, tint="#8a7c66")
