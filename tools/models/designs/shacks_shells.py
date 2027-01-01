"""Queen conchs for the fry shacks and the conch stands: one to hold, kits of them for heaps, a row of them along an edge, and one painted on a wall."""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import Model, unit

# The shell along its axis, from its snout to the point of its spire: where, how thick, how far out its lip reaches, how much of a knob stands there, and how
# far the lip leans towards the spire. The shoulder with the knobs is row 6, the lip ends at row 9.
WHORL = np.array([(-.5, 0, 0, 0, 0), (-.45, .05, .09, 0, 0), (-.36, .1, .23, 0, 0), (-.22, .145, .33, 0, 0), (-.06, .185, .39, .05, 0), (.06, .21, .42, .35, .02), (.13, .205, .43, 1, .04),
                  (.185, .16, .42, .3, .05), (.23, .12, .35, 0, .024), (.265, .135, .135, .55, 0), (.325, .08, .08, 0, 0), (.35, .09, .09, .4, 0), (.5, 0, 0, 0, 0)])
FINE = ((0, 2, 4, 6, 8, 9, 10, 12), 8), ((0, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12), 12), (tuple(range(13)), 24)          # which of them are drawn, in how many steps round
SKIN, LIP, DEEP, FLECK = "#dcbd94", "#f58f8a", "#c0403f", "#7a4f33"
START, TURN = 1.15, 5.05                       # where the mouth's upper edge lies round the axis, and how far round the shell runs from there


def conch(m, size=.24, fine=1, skin=SKIN, lip=LIP, deep=DEEP, knobs=.1, slot=False, fleck=FLECK):
    """A conch size long with its axis along x and its spire to +x. It lies on 0 on its side, its pink mouth open to +y and up. fine: 0 for a heap, 124 triangles;
    1 for a counter, 256; 2 for a giant on a roof, 576. slot is the cut by the spire that whoever took the animal out has made."""
    rows, cols = FINE[fine]
    x, r, far, knob, sweep = WHORL[list(rows)].T[..., None]
    lips = (np.array(rows) < 9)[:, None]                          # the rows along the mouth; beyond them the spire goes all the way round
    a = np.linspace(0, 1, cols + 1) * np.where(lips, TURN, 2 * math.pi)          # from the mouth's upper edge over the back and under to the edge of the lip
    wing = lips * np.clip((a - 2.9) / (TURN - 2.9), 0, 1) ** 1.4
    bump = np.cos(np.arange(cols + 1) * math.pi * (.5 if fine == 2 else 1) + math.pi) * (wing[0] < .25) * (np.arange(cols + 1) > 0)
    wide = r + (far - r) * wing + knobs * knob * np.clip(bump, -.25, 1)

    def ring(k, b, lean=0.):
        return np.stack(np.broadcast_arrays(x + sweep * lean, k * np.cos(b + START), k * np.sin(b + START)), -1)
    edge, last = wide[:, -1:], a[:, -1:]
    inner = np.concatenate([ring(edge, last, 1.), ring(r + (edge - r) * .45, last - .1 * lips, .6), ring(r * (1 - .65 * lips), last + .25 * lips), ring(r, a[:, :1])], 1)[:lips.sum() + 1]
    with m.at(z=.19 * size, size=size):
        _net(m, "smooth", ring(wide, a, wing), _skin(m, x, wing, knob * np.clip(bump, 0, 1), skin, fleck))
        _net(m, "plastic", inner, np.stack([light(c) for c in ("#ffe3cc", lip, deep, lip)]))
        if slot:
            y, z = .146 * math.cos(START + 1.3), .146 * math.sin(START + 1.3)
            m.quads("smooth", [[(at, y - z * s, z + y * s) for at, s in ((.235, .26), (.27, .2), (.256, -.26), (.222, -.16))]], tint="#3a211a")


def _skin(m, x, wing, crown, skin, fleck):
    """Its outside: dark along the foot of the spire, flecked with what is left of its brown skin, pale on the lip and worn to cream on the knobs."""
    brown = np.clip(m.dice.normal(.2, .24, wing.shape), 0, .72) + np.interp(x, (-.5, -.3, .15, .21, .26, .3, .5), (.5, .1, .05, .6, .5, .1, .35))
    brown[:, -1] = np.where(wing[:, -1] > 0, brown[:, -1], brown[:, 0])
    brown = np.clip(brown * (1 - .8 * wing) * (1 - crown), 0, .85)[..., None]
    pale = np.clip(.75 * crown + .3 * wing, 0, 1)[..., None]
    return (light(skin) * (1 - brown) + light(fleck) * brown) * (1 - pale) + light("#f4e9d4") * pale


def _net(m, stuff, p, tone):
    """A net of points, its normals smooth but for the step at the top of the lip, without the empty triangles where a row has shrunk to a point."""
    rows, cols = p.shape[:2]
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    a, q = (i * cols + j).ravel(), p.reshape(-1, 3)
    t = np.concatenate([np.stack([a, a + 1, a + cols + 1], -1), np.stack([a, a + cols + 1, a + cols], -1)])
    way = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]])
    full = np.linalg.norm(way, axis=1) > 1e-7
    t, way, n = t[full], way[full], np.zeros_like(q)
    np.add.at(n, t.ravel(), np.repeat(way, 3, 0))
    n = n.reshape(p.shape)
    point = np.ptp(p, axis=1).max(1) < 1e-6
    n[point] = n[point].sum(1, keepdims=True)
    n, tone = unit(n.reshape(-1, 3)), np.broadcast_to(tone, p.shape).reshape(-1, 3)
    step = (unit(way) * n[t].sum(1)).sum(1) < .6
    m.put(stuff, q, t[~step], n, tint=tone)
    if step.any():
        m.put(stuff, q, t[step], tint=tone)


def kits(m, count=6, size=.28, old=.35):
    """Shells lying every which way, ready to be stamped. old is the share that has lain in the sun until nothing pink was left."""
    out = []
    for k in range(count):
        kit = Model("conch", int(m.dice.integers(1 << 30)))
        stale = k < round(count * old)
        skins = (m.pick(("#e9e2d2", "#d8ccb6")), "#f0d6c6", "#9c7f70") if stale else (m.pick(("#dcbd94", "#d2a878", "#e8d2ac")), m.pick((LIP, "#f9a79c", "#ef7d7c")), DEEP)
        with kit.at(tip=(0, 25, -40, 70, 35, -15)[k % 6], lean=(0, 14, -10, 25, -20, 32)[k % 6]):
            conch(kit, size * m.rnd(.85, 1.15), 0, *skins, slot=True, fleck="#8b8871" if stale else FLECK)
        out.append(kit)
    return out


def _husks(m, size):
    """Backs of shells that show between the others: 36 triangles each."""
    out = []
    for paint in ("#d9cdb8", "#bfa07c", "#dcc6a2"):
        kit = Model("husk", int(m.dice.integers(1 << 30)))
        at = np.array([(-.5, 0), (-.1, .17), (.13, .25), (.24, .13), (.5, 0)])
        a = np.linspace(0, 2 * math.pi, 7)
        k = at[:, 1:] * (1 + .22 * (np.arange(7) % 2) * (np.arange(5)[:, None] == 2))
        _net(kit, "smooth", np.stack([np.repeat(at[:, :1], 7, 1), k * np.cos(a), k * np.sin(a)], -1) * size, light(paint) * np.array([1.1, 1., 1.15, .7, .95])[:, None, None])
        out.append(kit)
    return out


def _slope(u, v):
    """How high a heap of height 1 is at u, v from its middle, 1 being its foot: a cone with a round top, as steep as loose shells will lie."""
    return max(0., 1 - math.sqrt(u * u + v * v + .05)) / .776


def heap(m, x=0., y=0., z=0., wide=1.2, deep=.9, high=.4, n=32, size=.28, old=.35, wall=99., husks=20):
    """Empty shells piled up, mouths mostly out and to +y. wall: nothing lies beyond this y. 124 triangles a shell, 36 a husk."""
    ready, backs = kits(m, 6, size, old=old), _husks(m, size)
    _rubble(m, (x, y, z), (wide, deep, high), wall)
    for many, models, sink, out in ((husks, backs, .1, .96), (n, ready, .0, 1.)):
        for k in range(many):
            far, a = out * ((k + .5) / many) ** .5, k * 2.39996 + (1.2 if models is backs else 0) + m.rnd(-.12, .12)
            _set(m, models[(k * 5 + k // 6) % len(models)], (x, y, z), far * math.cos(a), far * math.sin(a), (wide, deep, high), wall, sink * size)


def _rubble(m, at, size, wall):
    """What shows between them: older ones, broken, in every tone they fade to. 110 triangles."""
    (x, y, z), (wide, deep, high) = at, size
    s, t = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 8))
    far = np.hypot(s, t) / np.maximum(np.abs(s), np.abs(t)).clip(.01)
    u, v = (q / far.clip(1) + m.dice.uniform(-.06, .06, s.shape) for q in (s, t))
    up = np.array([[_slope(a, b) for a, b in zip(*row)] for row in zip(u, v)]) * high * .9 - .05 + m.dice.uniform(-.05, .05, s.shape) * (np.maximum(np.abs(s), np.abs(t)) < .99)
    net = np.stack([x + u * wide * .47, np.minimum(y + v * deep * .47, wall), z + up], -1)
    paints = np.array([light(c) for c in ("#d9cdb8", "#c9a47c", "#dcc6a2", "#b9a893", "#a08e7a", "#8f7a68")])
    quads = np.stack([net[:-1, :-1], net[:-1, 1:], net[1:, 1:], net[1:, :-1]], 2).reshape(-1, 4, 3)
    m.quads("smooth", quads, tint=np.repeat(paints[m.dice.integers(0, 6, len(quads))], 4, 0) * m.dice.uniform(.08, .36, (len(quads) * 4, 1)))


def _set(m, kit, at, u, v, size, wall, sink):
    """Lays one shell on the side of a heap, its mouth out or to the front."""
    (x, y, z), (wide, deep, high) = at, size
    rise = lambda a, b: high * _slope(a, b)
    lying = min(1., 4 * max(0., 1.08 - math.hypot(u, v)))                                  # those at the foot lie flat on the ground
    n = unit(np.array([(rise(u - .05, v) - rise(u + .05, v)) / (.05 * wide) * lying, (rise(u, v - .05) - rise(u, v + .05)) / (.05 * deep) * lying, 1.]))
    a = math.atan2(v + .55, u * .8) + m.rnd(-1., 1.)                                        # the way its mouth looks
    front = unit(np.array([math.cos(a), math.sin(a), 0]) - n * (n[0] * math.cos(a) + n[1] * math.sin(a)))
    spot = np.array([x + u * wide / 2, min(y + v * deep / 2, wall - .1), z + rise(u, v)]) - n * sink
    with m.facing(spot, np.cross(front, n), front):
        m.place(kit, [(0, 0, 0, 0, m.rnd(.85, 1.15))], vary=.06)


def along(m, a, b, n=8, size=.22, turn=0., fine=1):
    """Shells set out along an edge from a to b with their mouths one way, as people do who have too many."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for t in (np.arange(n) + .5) / n:
        with m.at(*(a + (b - a) * (t + m.rnd(-.02, .02))), turn=turn + m.rnd(-25, 25)):
            conch(m, size * m.rnd(.85, 1.1), fine)
