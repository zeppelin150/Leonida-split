"""Salt raked out of the pink water of La Salina and heaped up to drain. It is white where the rake has just been, grey where a crust has grown over it, and pink at the foot,
where the brine runs out again. The heaps are height maps, so everything that stands on them asks height() where the salt is."""
import math

import numpy as np

from parts import birds, cloth, gardens, household, wear, wheels
from shop.colour import tint
from shop.solids import beam, rod

WHITE, GREY, PINK = "#f2efea", "#c4beb7", "#dd938e"


class Heap:
    """A heap as a height over every place: humps (x, y, height, reach along x, reach along y, how sharp), runnels washed down it, and a part that has been dug away."""

    def __init__(self, m, humps, runnels=17, cut=None):
        self.humps, self.cut, self.n, self.phase = humps, cut, runnels, m.dice.uniform(0, math.tau, 6)

    def height(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        top = np.full(np.broadcast(x, y).shape, -.25)
        for a, b, h, rx, ry, sharp in self.humps:
            far = np.hypot((x - a) / rx, (y - b) / ry)
            way = np.arctan2((y - b) / ry, (x - a) / rx)
            wash = np.abs(np.sin(way * self.n / 2 + self.phase[0] + .5 * np.sin(way * 3 + self.phase[1]))) ** .6
            lump = .035 * np.sin(x * 3.1 + self.phase[2]) * np.sin(y * 2.7 + self.phase[3])
            body = h * (1 - np.minimum(far, 1.25) ** sharp) + lump - .1 * (1 - wash) * 1.25 * np.clip(far * 2.2 - .3, 0, 1) * np.clip(2.4 - far * 2, 0, 1)
            top = np.maximum(top, body)
        top = top - .35 * np.clip((np.maximum(np.abs(x), np.abs(y)) - 2.45) / .55, 0, 1) ** 2          # all round it runs out under the ground before its net ends
        return top if self.cut is None else self.cut(x, y, top)

    def on(self, x, y):
        """How high the heap is there as it has been drawn, on its flat triangles, for things that lie on it. Never lower than the ground."""
        xs, ys, z = self.net
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        u, v = (np.clip((q - line[0]) / (line[1] - line[0]), 0, len(line) - 1.001) for q, line in ((x, xs), (y, ys)))
        j, i = u.astype(int), v.astype(int)
        u, v = u - j, v - i
        low, high = z[i, j], z[i + 1, j + 1]
        right = low + u * (z[i, j + 1] - low) + v * (high - z[i, j + 1])
        left = low + v * (z[i + 1, j] - low) + u * (high - z[i + 1, j])
        return np.maximum(np.where(u >= v, right, left), 0)


def spread(m, heap, half=(3., 3.), cells=52, paint=None, crust=.9, bare=None):
    """The heap itself, left away where it lies under the ground. Each corner is shaded by how deep it lies in a runnel and how near the ground. Up to the height crust a skin has
    dried on it that breaks into flakes, but not where bare(x, y) says so."""
    xs, ys = np.linspace(-half[0], half[0], cells + 1), np.linspace(-half[1], half[1], cells + 1)
    x, y = np.meshgrid(xs, ys)
    z = heap.height(x, y)
    heap.net = xs, ys, z
    dx, dy = np.gradient(z, xs, axis=1), np.gradient(z, ys, axis=0)
    n = np.stack([-dx, -dy, np.ones_like(z)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    hollow = np.gradient(dx, xs, axis=1) + np.gradient(dy, ys, axis=0)
    tone = paint(x, y, z, hollow) * (1 - .09 * np.clip(np.sin(x * 5.3 + 2 * np.sin(y * 1.9)) * np.sin(y * 4.1 + z * 6), 0, 1) + m.dice.normal(0, .025, z.shape))[..., None]
    p = np.stack([x, y, z], -1)
    i, j = np.meshgrid(np.arange(cells), np.arange(cells), indexing="ij")
    a = (i * (cells + 1) + j)
    keep = np.max([z[:-1, :-1], z[1:, :-1], z[:-1, 1:], z[1:, 1:]], axis=0) > -.08
    a = a[keep]
    t = np.concatenate([np.stack([a, a + 1, a + cells + 2], -1), np.stack([a, a + cells + 2, a + cells + 1], -1)])
    run = np.stack([along(x, z, 1), along(y.T, z.T, 1).T], -1)
    m.put("stucco", p, t, n, run, tint=np.clip(tone, 0, 1).reshape(-1, 3))
    low = np.clip((crust - z) / .5, 0, 1) * np.clip(z * 6, 0, 1)
    wander = .5 + .5 * np.sin(x * 1.7 + heap.phase[4]) * np.sin(y * 1.9 + heap.phase[5])
    left = (low * (.45 + .45 * wander) * (1 if bare is None else ~bare(x, y))).ravel()
    m.put("wallpaint", p + n * .007, t[left[t].max(-1) > .3], n, run * .8, tint="#fffdf8", fade=left)


def along(x, z, axis):
    """How far one walks from the middle of each row over ups and downs, so that the picture isn't pulled long on a slope."""
    step = np.hypot(np.diff(x, axis=axis), np.diff(z, axis=axis))
    way = np.concatenate([np.zeros((len(x), 1)), np.cumsum(step, axis=axis)], axis)
    return way - way[:, x.shape[axis] // 2][:, None]


def crusted(grey=.0, foot=.45):
    """The paint of a heap: white, greyer in the runnels, pink where brine stands in its foot."""
    def paint(x, y, z, hollow):
        low = np.clip(1 - z / foot, 0, 1)[..., None]
        wet = np.clip(hollow * .06, 0, .6)[..., None]
        base = tint(WHITE) * (1 - grey) + tint(GREY) * grey
        return (base * (1 - wet) + tint("#b9a9a4") * wet) * (1 - .62 * low) + tint(PINK) * .62 * low
    return paint


def chunks(m, heap, n, ring=(2.3, 2.95), size=(.04, .11), bare=None):
    """Lumps of crust that have rolled down, most of them lying at the foot."""
    for k in range(n):
        a, r = m.rnd(0, math.tau), ring[0] + (ring[1] - ring[0]) * m.rnd() ** .5
        x, y, s = r * math.cos(a), r * math.sin(a), m.rnd(*size) * m.rnd(.6, 1.)
        if bare is not None and bare(x, y):
            continue
        gardens.stone(m, (x, y, float(heap.on(x, y)) + s * .15), s, "stucco", m.pick((WHITE, WHITE, GREY, "#e6bdb7")), plain=k % 3 > 0)


def steps(m, heap, path):
    """Prints of boots up the slope along a path, left and right: soft grey hollows that follow the salt."""
    path = np.asarray(path, float)
    u0, v0, u1, v1 = wear.CELLS["soot"]
    for k, (a, b) in enumerate(zip(path, path[1:])):
        way = (b - a) / np.linalg.norm(b - a)
        side = np.array([-way[1], way[0]])
        mid = a + side * (.12 if k % 2 else -.12)
        if heap.on(*mid) < .03:
            continue
        q = np.array([[mid - side * u * .1 + way * v * .2 for u in (-1, 0, 1)] for v in (-1, 0, 1)])
        p = np.concatenate([q, heap.on(q[..., 0], q[..., 1])[..., None] + .014], -1)
        uv = np.array([[(u0 + (u1 - u0) * u, v0 + (v1 - v0) * v) for u in (0, .5, 1)] for v in (0, .5, 1)])
        m.grid("atlas_grime", p, None, uv, tint="#8f7d7a", fade=.9)


def shovel(m, x, y, z, turn=0., tip=14., tint_="#4f86a6", deep=.16):
    """A square shovel stuck in the salt by its blade, its grip up."""
    with m.at(x, y, z - deep, turn=turn, tip=tip):
        net = np.array([[(a, .05 * (abs(a) / .13) ** 2 - .03, b) for a in (-.13, -.065, 0, .065, .13)] for b in (0, .16, .32)])
        m.both("steel", net, None, None, thick=.005, tint=tint_, under="#8b8f90")
        rod(m, "bare", (0, 0, .28), (0, -.02, 1.2), .017, 6, tint="tan")
        rod(m, "bare", (-.07, -.02, 1.2), (.07, -.02, 1.2), .016, 6, tint="tan")


def rake(m, heap, a, b, wide=.9):
    """The long wooden rake the salt is drawn in with: a board on a pole, lying on the heap from the grip at a to the board at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 30)[:, None]
    line = a + (b - a) * t
    ground = heap.on(line[:, 0], line[:, 1])
    lift = max(0, float((ground - ground[0] - (ground[-1] - ground[0]) * t[:, 0]).max())) + .03
    a, b = np.array([*a, ground[0] + .03]), np.array([*b, ground[-1] + lift])
    rod(m, "bare", a, b, .019, 6, 1.5, tint="#b59a72")
    way = (b - a) / np.linalg.norm(b - a)
    side = np.cross(way, (0, 0, 1.))
    side /= np.linalg.norm(side)
    beam(m, "bare", b - side * wide / 2, b + side * wide / 2, .03, .17, tint="#a58d6a")


# the two of them ----------------------------------------------------------------------------------------------

def cone(m):
    """This week's: one tall cone, planks laid up its side for the barrow, and the barrow left at the top because it is noon."""
    heap = Heap(m, [(0, -.25, 2.75, 2.95, 2.75, 1.02), (.4, .5, 1.5, 2.3, 2.3, 1.2)], cut=lambda x, y, top: np.where(top > 2.1, 2.1 + (top - 2.1) * .22, top))
    spread(m, heap, paint=crusted(.05))
    chunks(m, heap, 34)
    run = [(2.75, 1.85), (1.5, .98), (.55, .3)]
    for k, (a, b) in enumerate(zip(run, run[1:])):
        za, zb = (float(heap.on(*q)) for q in (a, b))
        for off in (-.13, .13):
            s = np.array([-(b[1] - a[1]), b[0] - a[0]]) / math.dist(a, b) * off
            beam(m, "dock", (a[0] + s[0], a[1] + s[1], max(za, 0) + .05 + .03 * k), (b[0] + s[0], b[1] + s[1], zb + .07), .23, .04, vary=.12)
        for t in (.25, .6):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            z = max(za, 0) + (zb - max(za, 0)) * t + .09
            d = np.array([-(b[1] - a[1]), b[0] - a[0]]) / math.dist(a, b) * .24
            beam(m, "bare", (x - d[0], y - d[1], z), (x + d[0], y + d[1], z), .05, .03, tint="tan")
    with m.at(-.02, -.1, float(heap.on(0, -.1)) - .1, turn=213, tip=0, lean=0):
        wheels.wheelbarrow(m, tint="#4f86a6", load="stucco", plain=True)
    shovel(m, -1.15, .75, float(heap.on(-1.15, .75)), 150, 18, "#a53a30")
    rake(m, heap, (-2.95, 1.75), (-1.0, .45))
    steps(m, heap, [(-.4 - .05 * k, 2.55 - .27 * k) for k in range(9)])
    household.pail(m, 1.0, 2.55, max(0, float(heap.on(1.0, 2.55))), 20, full="#e8c3bd")


def ridge(m):
    """Last month's: two heaps that have run together under a crust, half under a sheet, and one end cut back to white where the sacks are being filled."""
    def cut(x, y, top):
        edge = 1.62 + .16 * np.sin(y * 2.3) + .05 * np.sin(y * 6.1) - x          # the face leans back as the shovels leave it, in bites
        floor = np.where(x > .6, np.clip(.1 - (x - 1.6) * .07, -.25, None), 9)
        return np.minimum(top, np.maximum(floor, floor + np.maximum(edge, 0) * 2.7))
    heap = Heap(m, [(-1.15, -.2, 2.3, 1.95, 2.55, 1.35), (.75, .1, 2.0, 2.2, 2.4, 1.3)], 13, cut)
    def paint(x, y, z, hollow):
        fresh = (np.clip((x - .8) * 5, 0, 1) * np.clip(z * 3, 0, 1))[..., None]
        return crusted(.75, .55)(x, y, z, hollow) * (1 - fresh) + tint("#fbf9f6") * fresh
    spread(m, heap, cells=49, paint=paint, crust=1.3, bare=lambda x, y: (np.abs(x + 1.3) < 1.5) & (np.abs(y + .15) < 1.85))
    chunks(m, heap, 30, (1.9, 2.9), (.05, .15), lambda x, y: (np.abs(x + 1.3) < 1.5) & (np.abs(y + .15) < 1.85))
    covered(m, heap)
    for k, (x, y, turn) in enumerate(((2.35, 1.2, 10), (2.45, .55, -8), (2.3, -.2, 20), (2.4, .88, 4))):
        cloth.sack(m, x, y, .16 * (k == 3), .62, .36, .2, turn, "#d8cdb4", "burlap", plain=True)
    for x, y in ((1.75, 1.75), (2.2, 1.9)):
        bag(m, x, y)
    shovel(m, 1.6, .5, .25, 100, 24, "#3c3f42", .14)
    rake(m, heap, (2.9, -2.05), (.75, -1.3))
    steps(m, heap, [(1.9 - .02 * k, -2.5 + .3 * k) for k in range(6)])
    birds.gull(m, .72, .1, float(heap.on(.72, .1)) - .01, 140, "laughing")


def covered(m, heap, at=(-1.3, -.15), turn=6, w=2.6, d=3.3, n=16):
    """The sheet over the old half, lying close on the salt as a wet one does, and the stones along its hem."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    def place(u, v, lift=0.):
        x, y = at[0] + u * c - v * s, at[1] + u * s + v * c
        return np.stack([x, y, np.max([heap.on(x + a, y + b) for a in (-.07, 0, .07) for b in (-.07, 0, .07)], 0) + lift], -1)
    v, u = np.meshgrid(np.linspace(d / 2, -d / 2, n + 1), np.linspace(-w / 2, w / 2, n + 1), indexing="ij")
    hem = 1 + .03 * np.sin(u * 5 + v * 4)
    cloth.sheet(m, place(u * hem, v * hem, .02 + .012 * np.abs(np.sin(u * 7 + v * 4))), "tarp", "#4f7d57")
    for u, v in ((-1.2, 1.55), (1.2, 1.5), (0, 1.57), (-1.22, -1.55), (1.2, -1.5), (-1.25, .1)):
        r = m.rnd(.11, .17)
        gardens.stone(m, tuple(place(np.array(u), np.array(v), r * .3)), r, "coral", "bone", plain=True)


def bag(m, x, y, high=.62, r=.19):
    """A sack standing open, filled to its rim."""
    a = np.linspace(0, math.tau, 11)
    net = np.array([[(x + q * math.cos(t) * (1 + .06 * math.sin(3 * t + z * 9)), y + q * math.sin(t) * .85, z) for t in a] for q, z in ((r * .85, 0), (r * 1.1, .1), (r * 1.06, high * .6), (r * .96, high * .92), (r * 1.06, high), (r * .98, high * .97), (r * .9, high * .9))])
    cloth.sheet(m, net[::-1, ::-1], "burlap", "#cbbd9c")
    m.put("stucco", np.concatenate([[(x, y, high * 1.02)], net[-1]]), [(0, k + 1, k + 2) for k in range(10)], np.tile((0, 0, 1.), (12, 1)), None, tint=WHITE)
