"""Pearl oysters: single ones, heaps of them, baskets full, and whole walls shingled with the prettiest. Thousands of them, so each is one fan of triangles."""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import lathe

RIM = np.array([(.1, -.86), (.62, -.62), (.96, .02), (.74, .68), (.1, .98), (-.6, .76), (-.94, .1), (-.66, -.58)])          # a shell's edge, its hinge at the foot
NACRE, LIPS = ("#f1ece2", "#efdcd6", "#dfe6df", "#e9e1ee"), ("#6f7a70", "#8a8272", "#a79a82", "#5f6460")           # the inside, and the dark edge round it
ROUGH = ("#a89d88", "#bdb19b", "#8d8675", "#cdc1aa", "#77735f")                                                   # the outside: grey, flaky, a little green


def oysters(m, at, out, size=.13, up=None, inside=.5, cup=.11, paints=None, rim=.45, flat=.05, both=False):
    """Shells lying at points at, looking along out. inside: how many show their nacre; or paints gives each one its own colour, and then none is dark.
    up: which way their round end points; else any way. rim: how dark the edge is. flat: how far the middle of an open shell
    stands out; only its shading is hollow, because a real hollow would show the back of its raised rim. both: seen from behind
    as well. 8 triangles each."""
    at, out = np.asarray(at, float), unit(np.broadcast_to(np.asarray(out, float), np.shape(at)))
    n, dice = len(at), m.dice
    near = np.where(np.abs(out[:, 2:]) > .9, [[1., 0, 0]], [[0., 0, 1]])
    side = unit(np.cross(near, out))
    top = np.cross(out, side)
    if up is None:
        a = dice.uniform(0, 2 * math.pi, (n, 1))
        side, top = side * np.cos(a) + top * np.sin(a), top * np.cos(a) - side * np.sin(a)
    wide = np.broadcast_to(size, n)[:, None, None] * .5 * dice.uniform(.8, 1.15, (n, 1, 1))
    edge = RIM[None] * dice.normal(1, .06, (n, 8, 1))
    ring = at[:, None] + (edge[..., :1] * side[:, None] + edge[..., 1:] * top[:, None]) * wide
    shown = np.ones(n, bool) if paints is not None else dice.random(n) < inside
    dent = np.where(shown, flat, cup)[:, None, None] * wide
    lift = np.maximum(-dent, 0)                                  # a cup stands on its back, so its rim is what is high
    mid = at[:, None] - .25 * wide * top[:, None]
    p = np.concatenate([mid + out[:, None] * (lift + dent + .004), ring + out[:, None] * (lift + .004)], 1)
    radial = unit(ring - at[:, None])
    nrm = np.concatenate([out[:, None], unit(out[:, None] + radial * np.where(shown, -.45, .5)[:, None, None])], 1)
    for stuff, mine, tone in (("plastic", shown, _bright(m, n, paints, rim)), ("stone", ~shown, _dull(m, n))):
        if mine.any():
            _fans(m, stuff, p[mine], nrm[mine], tone[mine])
            if both:
                back = p[mine] - np.where(np.arange(9)[:, None] > 0, 0, .012) * out[mine][:, None]
                _fans(m, stuff, back, -nrm[mine], tone[mine], -1)


def _bright(m, n, paints, rim):
    """The colours of shells seen from inside: the middle pale, the edge darker."""
    base = np.array([light(c) for c in (paints if paints is not None else m.dice.choice(NACRE, n))]) * m.dice.uniform(.82, 1.06, (n, 1))
    lips = np.array([light(c) for c in m.dice.choice(LIPS, n)])
    edge = base[:, None] * (1 - rim) + lips[:, None] * rim * m.dice.uniform(.5, 1.5, (n, 8, 1))
    return np.concatenate([base[:, None], np.clip(edge, 0, 1)], 1)


def _dull(m, n):
    base = np.array([light(c) for c in m.dice.choice(ROUGH, n)])[:, None]
    return np.concatenate([base * 1.1, base * m.dice.uniform(.55, 1.2, (n, 8, 1))], 1)


def _fans(m, stuff, p, n, tone, way=1):
    first = np.arange(len(p))[:, None, None] * 9
    t = np.array([(0, k + 1, (k + 1) % 8 + 1) for k in range(8)])[None, :, ::way] + first
    uv = np.tile(np.concatenate([[(0, 0)], RIM]) * .07, (len(p), 1, 1)) + m.dice.uniform(0, 5, (len(p), 1, 2))
    m.put(stuff, p, t.reshape(-1, 3), n, uv, tint=tone.reshape(-1, 3))


def heap(m, x, y, z, wide=.9, deep=None, high=.28, n=70, size=.13, inside=.6, core="#e6ddce"):
    """Opened oysters thrown in a heap: a lump with n shells lying on it, and a few that have rolled off. 8 triangles a shell and 100."""
    a, b, dice = wide / 2, (deep or wide) / 2, m.dice
    rows, seg = [(1.06, -.01), (.92, .17), (.78, .42), (.46, .8), (.16, .97), (0, 1.)], 14
    turn = np.linspace(0, 2 * math.pi, seg + 1)
    wave = 1 + .1 * np.sin(turn * 2 + m.rnd(0, 6)) + .07 * np.sin(turn * 3 + m.rnd(0, 6))
    net = np.array([np.c_[x + a * r * np.cos(turn) * wave, y + b * r * np.sin(turn) * wave, np.full(seg + 1, z + h * high)] for r, h in rows])
    bump = dice.uniform(-.05, .02, net.shape[:2]) * high * (np.arange(len(rows)) % 5 > 0)[:, None]
    bump[:, -1] = bump[:, 0]
    net[..., 2] += bump
    m.grid("coral", net, None, np.stack(np.broadcast_arrays(turn * (a + b) * .7, np.array([r for r, _ in rows])[:, None] * (a + b) * 1.1), -1), tint=core)
    r, t = _spread(m, n, 1.1, .42)
    put = 1 + .1 * np.sin(t * 2) * .5
    rise = lambda r: np.interp(r, (0, .16, .46, .78, .92, 1.06, 1.2), (1., .97, .8, .42, .17, 0, 0)) * high
    h = rise(r)
    at = np.stack([x + a * r * np.cos(t) * put, y + b * r * np.sin(t) * put, z + h + .016], -1)
    steep = (rise(r - .09) - rise(r + .09)) / .18 * 2 / (a + b)          # they lie flat on the slope, and nearly level on top, or one sees the backs of those beyond it
    steep = np.minimum(steep, np.interp(r, (.5, .88, 1.), (.15, .32, 2)))
    out = np.stack([np.cos(t) * steep, np.sin(t) * steep, np.ones(n)], -1) + dice.normal(0, .05, (n, 3))
    oysters(m, at, out, size * dice.uniform(.8, 1.3, n), inside=inside)


def _spread(m, n, far, power=.5):
    """Places over a round heap that leave no large gaps, as the seeds of a sunflower do: how far out, and which way.
    A smaller power puts more of them outside, where a heap is steep."""
    k = np.arange(n) + .5
    return (k / n) ** power * far * m.dice.uniform(.94, 1.04, n), k * 2.39996 + m.dice.normal(0, .1, n) + m.rnd(0, 6)


def strewn(m, x0, y0, x1, y1, z, n=14, size=.12, inside=.4):
    """Single shells that nobody has swept up."""
    at = np.stack([m.dice.uniform(x0, x1, n), m.dice.uniform(y0, y1, n), np.full(n, z + .003)], -1)
    oysters(m, at, np.array([0, 0, 1.]) + m.dice.normal(0, .05, (n, 3)), size, inside=inside)


def basket(m, x, y, z=0., r=.24, high=.36, full=.9, n=16, tint=None, stuff="wicker"):
    """A wicker basket of oysters, its rim a little out of round. full: how high they come, 1 to the brim. 100 triangles and 8 a shell."""
    with m.at(x, y, z, turn=m.rnd(0, 360), tip=m.rnd(-1.5, 1.5)):
        lathe(m, stuff, [(r * .74, 0), (r * .93, high * .5), (r, high * .94), (r * 1.06, high * .97), (r * 1.05, high), (r * .93, high), (r * .84, high * .3)], seg=10, limit=60, tint=tint, vary=.12)
        level = high * min(full, .93)
        lathe(m, "gravel", [(r * .93, level - .03), (r * .5, level + .01 * full), (0, level + .02 * full)], seg=8, tint="#6f6759")
        if n:
            d, a = _spread(m, n, r * .8)
            at = np.stack([d * np.cos(a), d * np.sin(a), level + .035 * full - d * .1], -1)
            oysters(m, at, np.array([0, 0, 1.]) + m.dice.normal(0, .09, (n, 3)), .125, inside=.3)


def scales(m, shape, paint, holes=(), size=.19, y=-.03, step=.134, rim=.3):
    """A wall shingled with shells, from the top course down, in its own frame. shape(x, z) says whether a place belongs to it, as whole arrays; paint(x, z)
    gives each shell's colour. 8 triangles each, 70 to a square metre."""
    (x0, z0, x1, z1), inside = shape
    rows = np.arange(z0 + size * .4, z1, step)
    spots = np.array([(x0 + (k + .5 * (j % 2)) * step * 1.12, z) for j, z in enumerate(rows) for k in range(int((x1 - x0) / step / 1.12) + 1)])
    spots += m.dice.normal(0, .006, spots.shape)
    keep = inside(spots[:, 0], spots[:, 1])
    for a, b, c, d in holes:
        keep &= ~((spots[:, 0] > a - .05) & (spots[:, 0] < c + .05) & (spots[:, 1] > b - .05) & (spots[:, 1] < d + .05))
    spots = spots[keep]
    at = np.stack([spots[:, 0], np.full(len(spots), y), spots[:, 1]], -1)
    oysters(m, at, np.array([0, -1, .22]) + m.dice.normal(0, .05, (len(at), 3)), size, up=True, flat=-.13, paints=[paint(x, z) for x, z in spots], rim=rim)
