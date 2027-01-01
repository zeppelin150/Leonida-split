"""The Stone Road: two rows of big flat stones on the sand in five metres of water, ninety metres of them, and nobody can say who laid them, or whether anybody did.

Each stone is a cushion of worn limestone with its own outline; the sand lies in the joints and half over the lower ones. What grows there sits where it would: fans and sponges on
the edges, weed on the sand, crust on the tops. Somebody from a university has laid a measuring frame over two of the stones and not come back for it.
"""
import math

import numpy as np

from parts import gardens, marine_more, rocks, shells
from shop.colour import tint
from shop.mesh import net_normals, unit
from shop.order import model
from shop.solids import box, rod, tube

from . import rocks_life as life

SAND, PALE, GREY, TURF, CRUST, SILT = (tint(c) for c in ("#fbf6ec", "#cfc8b2", "#8f9086", "#6f7a48", "#b9808a", "#d6c9a2"))
LONG = 92.


def _bend(y):
    """How far the road swings to the side, as the stand-in has it."""
    return np.sin((np.asarray(y, float) + LONG / 2 - 2) / 3.826 * .35) * 2.2


class Stone:
    """One of them: its middle, half its size, its turn, how high its top lies and which way it tips. gone: how far it has sunk under the sand."""

    def __init__(self, m, x, y, w, d, top, turn=0., tip=(0., 0.)):
        self.at, self.half, self.top, self.turn, self.tip = np.array([x, y]), (w / 2, d / 2), top, math.radians(turn), tip
        self.knock = m.dice.uniform(-.09, .07, 5), m.dice.uniform(0, math.tau, 5)
        self.seed = int(m.dice.integers(1000))

    def rim(self, a):
        """How far its edge lies from its middle that way: a square with its corners worn round and a bite out of it here and there."""
        c, s = np.abs(np.cos(a)) / self.half[0], np.abs(np.sin(a)) / self.half[1]
        out = (c ** 5 + s ** 5) ** (-1 / 5)
        return out * (1 + sum(k * np.sin(n * a + p) for n, (k, p) in zip((2, 3, 5, 7, 11), zip(*self.knock))) * .6)

    def level(self, x, y):
        """Its top at some place, dished and tilted."""
        p = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.zeros(1)), -1)
        return self.top + self.tip[0] * (x - self.at[0]) + self.tip[1] * (y - self.at[1]) + .07 * rocks.clouds(p, 1.3, self.seed) - .05 * np.maximum(0, rocks.noise(p, .45, self.seed + 3))

    def spot(self, a, far):
        """A place on it, so far out as a share of the way to its edge."""
        r = self.rim(np.asarray(a, float)) * far
        x, y = self.at[0] + r * np.cos(a + self.turn), self.at[1] + r * np.sin(a + self.turn)
        return np.array([float(x), float(y), float(self.level(x, y)[0])])


@model("sol_stone_road_01", dirt=.5, ground=None)
def stone_road(m, n):
    """All of it: the sand, the stones in it, what lives on them, and what people left."""
    stones = _laid(m)
    for s in stones:
        _cushion(m, s)
    bed = _sand(m, stones)
    _rubble(m, bed), _life(m, stones, bed), _people(m, stones, bed)


def _laid(m):
    """Two rows with a stone missing here and there, one broken across, one stood on end by some storm, and both ends running out under the sand."""
    out = []
    for k in range(24):
        y = -LONG / 2 + 2 + k * (LONG - 4) / 23
        end = max(0., 1 - min(k, 23 - k) / 3.)
        for s in (-1, 1):
            if (k * 5 + s) % 11 == 0:
                continue
            w, d = 3. + (k * 7 + s) % 4 * .4, 3.3 + m.rnd(-.1, .35)
            x = s * (w / 2 + .12 + m.rnd(0, .18)) + float(_bend(y))
            top, tip = .5 + m.rnd(-.14, .2) - .34 * end, (m.rnd(-.07, .07), m.rnd(-.06, .06))
            if (k, s) in ((6, 1), (15, -1)):                 # broken across
                out += [Stone(m, x - .05, y - d * .27, w, d * .46, top, m.rnd(-4, 4), (tip[0], .1)), Stone(m, x + .08, y + d * .26, w * .94, d * .44, top - .1, m.rnd(-4, 9), (tip[0], -.08))]
            else:
                out.append(Stone(m, x, y + m.rnd(-.1, .1), w, d, top, m.rnd(-5, 5), tip))
    for x, y, w, d, top, turn in ((7.2, -21, 1.7, 1.3, .42, 25), (-6.9, 9.5, 2., 1.5, .36, -18), (6.4, 30.5, 1.4, 1.6, .33, 50)):
        out.append(Stone(m, x, y, w, d, top, turn, (.09, -.05)))
    return out


def _cushion(m, s, around=17):
    """A stone: its top in rings, its worn shoulder, its side cut in under it where the sand scours. 190 triangles."""
    a = np.linspace(0, math.tau, around + 1)
    rows = ((.0, .03), (.45, .02), (.8, -.015), (.92, -.07), (.985, -.18), (1., -.34), (.96, -1.3))
    p = []
    for far, drop in rows:
        r = s.rim(a) * far
        x, y = s.at[0] + r * np.cos(a + s.turn), s.at[1] + r * np.sin(a + s.turn)
        p.append(np.stack([x, y, s.level(x, y) + drop], -1))
    p = np.array(p)
    p[:, -1] = p[:, 0]
    n = net_normals(p[::-1])[::-1]
    n[0] = (0, 0, 1)
    flat, up = p.reshape(-1, 3), n[..., 2].reshape(-1)
    big, mid, fine = rocks.clouds(flat, 2.2, s.seed + 5), rocks.clouds(flat, .8, s.seed + 9), m.dice.uniform(-.5, .5, len(flat))
    c = np.tile(PALE, (len(flat), 1)) * m.rnd(.82, 1.02)
    for paint, much in ((GREY, .5 + .5 * big), (TURF, rocks.rise(big + .5 * mid, .05, .6) * .75), (CRUST, rocks.rise(mid - .3 * big, .25, .6) * .6), (SILT, rocks.rise(up + .2 * mid, .75, 1.1) * .45)):
        much = np.clip(much, 0, 1)[:, None]
        c = c * (1 - much) + paint * much
    c = c * (1 - .5 * np.clip(.35 - up, 0, 1) / .35 * .8 + .1 * fine)[:, None]
    uv = np.stack([p[..., 0] * .5, p[..., 1] * .5], -1)
    m.grid("karst", p[:5][::-1], n[:5][::-1], uv[:5][::-1], tint=np.clip(c.reshape(*p.shape)[:5][::-1].reshape(-1, 3), 0, 1))
    long = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[5, :, :2], axis=0).T))])
    uv = np.stack([np.broadcast_to(long, p.shape[:2]), p[..., 2]], -1) * .5
    m.grid("karst", p[4:][::-1], n[4:][::-1], uv[4:][::-1], tint=np.clip(c.reshape(*p.shape)[4:][::-1].reshape(-1, 3), 0, 1))


class Bed:
    """The sand round the stones: a wide low bank, higher where it has drifted up against a stone, going down under the sea's own floor at its edges."""

    def __init__(self, m, stones):
        self.stones, self.phase = stones, m.dice.uniform(0, math.tau, 4)

    def high(self, x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        side = np.abs(x - _bend(y)) - 4.4
        z = .1 + .05 * np.sin(x * .9 + self.phase[0]) * np.sin(y * .7 + self.phase[1]) + .018 * np.sin((y + .5 * np.sin(x * 1.3)) * 9)
        drift = np.zeros(x.shape)
        for s in self.stones[::1]:
            far = np.hypot((x - s.at[0] - .5) / (s.half[0] + 1.1), (y - s.at[1] - .6) / (s.half[1] + 1.2))
            drift = np.maximum(drift, (.12 + .18 * (math.sin(s.seed) > .2)) * np.clip(1.6 - far, 0, 1))
        end = np.clip((np.abs(y) - LONG / 2 + 2.2) / 2.2, 0, 1)
        z = z + drift * .8 - .55 * np.clip((side + .5 * np.sin(y * .55 + self.phase[2]) + .35 * np.sin(y * 1.3 + self.phase[3])) / 3., 0, 1.3) ** 1.5 - .6 * end
        for s in self.stones:                                                # the sand stops at the shoulder of a stone: nothing lies level with its top
            a = np.arctan2(y - s.at[1], x - s.at[0]) - s.turn
            inside = np.hypot(x - s.at[0], y - s.at[1]) < s.rim(a) * .96
            z = np.where(inside, np.minimum(z, s.level(x.ravel(), y.ravel()).reshape(x.shape) - .17), z)
        return z


def _sand(m, stones):
    """The bank, its net following the road. 4,500 triangles."""
    bed = Bed(m, stones)
    y, across = np.linspace(-LONG / 2, LONG / 2, 101), np.array([-8., -6.4, -5.2, -4.4, -3.6, -2.7, -1.8, -.9, -.3, .3, .9, 1.8, 2.7, 3.6, 4.4, 5.2, 6.4, 8.])
    yy, u = np.meshgrid(y, across, indexing="ij")
    x = np.clip(u + _bend(yy), -8.95, 8.95)
    z = bed.high(x, yy)
    tone = SAND * m.dice.uniform(.9, 1.04, (*z.shape, 1)) * (1 - .16 * np.clip(np.sin(yy * 1.7 + 2 * np.sin(x)), 0, 1))[..., None]
    m.grid("sand", np.stack([x, yy, z], -1), None, None, tint=np.clip(tone, 0, 1).reshape(-1, 3))
    return bed


def _rubble(m, bed):
    """Broken pieces between the stones and beside them."""
    for k in range(40):
        y = m.rnd(-44, 44)
        x = float(_bend(y)) + m.pick((-1, 1)) * m.rnd(.0, 7.) * (1 if k % 3 else .05)
        r = m.rnd(.1, .34)
        gardens.stone(m, (x, y, float(bed.high(x, y)) - r * .28), r, "karst", m.pick(("#b9b39d", "#8f927f", "#a79a86", "#9c8a86")), plain=r < .13)


# what lives there ---------------------------------------------------------------------------------------------------------------

def _life(m, stones, bed):
    """Fans broadside to the current, sponges in clumps at the corners, hard heads on the tops, weed where there is sand."""
    up = np.array([0, 0, 1.])
    for k, s in enumerate(stones):
        for j in range(2):
            a = m.rnd(0, math.tau)
            at = s.spot(a, m.rnd(.7, .93))
            what = ("fan", "cups", "fan", "rod", "brain", "pipes", "fan", "brain")[(k * 3 + j * 5) % 8]
            _grow(m, what, at - up * .04, unit(up + .25 * np.array([math.cos(a), math.sin(a), 0])))
    _weeds(m, stones, bed)
    for s, a, c in ((stones[5], 1., "#d9702f"), (stones[13], 3.6, "#b8412f"), (stones[27], 5., "#d99a3c"), (stones[34], 2.1, "#d9702f")):
        _star(m, s.spot(a, .4), c)
    for s, a in ((stones[2], .8), (stones[9], 2.2), (stones[20], 4.), (stones[31], 5.6)):
        _urchin(m, s.spot(a, 1.02) - (0, 0, .28))


def _weeds(m, stones, bed):
    """Turtle grass on the bank, tufts in the joints, wrack along the edges of the stones."""
    spots = []
    for y0, side, many in ((-39, 1, 16), (-29, -1, 24), (-14.5, 1, 20), (-3, -1, 14), (9, 1, 24), (21, -1, 18), (33, 1, 13), (40, -1, 10)):          # meadows, thick in the middle
        far, a = np.sqrt(m.dice.random(many)), m.dice.uniform(0, math.tau, many)
        y = y0 + 3.4 * far * np.sin(a)
        spots += zip(_bend(y) + side * (5.9 + 1.25 * far * np.cos(a)), y)
    for name, part in (("grass", spots[::3]), ("straw", spots[1::3]), ("grass", spots[2::3])):
        gardens.tuft(m, name, [(x, y, max(0., float(bed.high(x, y))) - .03) for x, y in part], .32, 3, .35)
    joints = [(float(_bend(y)) + m.rnd(-.12, .12), y) for y in m.dice.uniform(-42, 42, 34)]
    gardens.tuft(m, "tuft", [(x, y, float(bed.high(x, y)) - .02) for x, y in joints], .3, 3, .5)
    _wrack(m, stones)


def _wrack(m, stones):
    """Brown weed that holds on to the edge of every stone."""
    edges = [(s, m.rnd(0, math.tau)) for s in stones]
    places = [s.spot(a, .97) - (0, 0, .1) for s, a in edges]
    gardens.seaweed(m, places, [(math.cos(a + s.turn), math.sin(a + s.turn), .5) for s, a in edges], .36, "wrack", .5)


def _grow(m, what, at, way):
    size = m.rnd(.75, 1.15)
    if what in ("fan", "rod"):
        life.fan(m, at, way, size * .8, m.pick(("#7a5f78", "#8d7a4c", "#6b5168", "#96865a")), rod=what == "rod")
    elif what == "cups":
        life.cups(m, at, way, size * .38, m.pick(("#8a5e4a", "#75606c", "#937a50")))
    elif what == "pipes":
        life.pipes(m, at, way, m.pick(("#a08c54", "#7b6c82", "#8f6a50")), 5, .42 * size, .045)
    else:
        life.brain(m, at, way, size * .3, m.pick(("#8f8860", "#7b8262", "#94805f")))


def _star(m, at, paint):
    """A cushion star, its five arms thick and blunt. 40 triangles."""
    a = np.arange(11) * math.tau / 10 + m.rnd(0, 6)
    r = np.where(np.arange(11) % 2, .09, .21)
    net = np.array([[(at[0] + k * q * math.cos(t), at[1] + k * q * math.sin(t), at[2] + h) for t, q in zip(a, r)] for k, h in ((1, .0), (.62, .05), (0, .075))])
    m.grid("stone", net, tint=paint)


def _urchin(m, at, n=26):
    """Black spines out of a ledge. 3 triangles each."""
    way = m.dice.normal(0, 1, (n, 3))
    way[:, 2] = np.abs(way[:, 2])
    for w in unit(way):
        rod(m, "gloss", at, at + w * m.rnd(.14, .22), .006, 3, end="none", taper=.3, tint="#1d1a22")


# what people left ---------------------------------------------------------------------------------------------------------------

def _people(m, stones, bed):
    """The frame of white pipe with its strings and its scale, little numbered flags, a slate with a pencil on it; farther on an anchor that somebody had to cut loose, and a mask."""
    s = stones[24]
    x, y = s.at
    z = s.top + .2
    for k in (-1, 1):
        rod(m, "plastic", (x + k, y - 1.02, z), (x + k, y + 1.02, z), .024, 7, tint="#eee9d6"), rod(m, "plastic", (x - 1.02, y + k, z), (x + 1.02, y + k, z), .024, 7, tint="#eee9d6")
        for j in (-1, 1):
            rod(m, "iron", (x + k, y + j, z + .06), (x + k, y + j, float(s.level(x + k, y + j)[0]) - .05), .012, 5, tint="charcoal")
    for k in (-.5, 0, .5):
        rod(m, "gloss", (x + k, y - 1, z + .024), (x + k, y + 1, z + .024), .004, 3, end="none", tint="#e8c53a"), rod(m, "gloss", (x - 1, y + k, z + .026), (x + 1, y + k, z + .026), .004, 3, end="none", tint="#e8c53a")
    for k in range(5):
        box(m, "gloss", (x - .5 + .2 * k, y - 1.35, float(s.level(x, y - 1.35)[0]) + .02), (x - .3 + .2 * k, y - 1.28, float(s.level(x, y - 1.35)[0]) + .035), bevel=0, tint="#f2efe4" if k % 2 else "#23262a")
    for s2, a in ((stones[24], .6), (stones[25], 2.6), (stones[23], 4.6), (stones[26], 1.2)):
        q = s2.spot(a, .6)
        rod(m, "iron", q - (0, 0, .05), q + (0, 0, .34), .005, 4, tint="silver")
        m.both("plastic", np.array([[q + (0, 0, .24), q + (.13, .01, .24)], [q + (0, 0, .33), q + (.13, .01, .33)]]), None, None, thick=.002, tint="#e2571f")
    q = stones[25].spot(3.4, .55)
    with m.at(*(q + (0, 0, .015)), turn=25):
        box(m, "plastic", (-.15, -.11, 0), (.15, .11, .012), bevel=.004, tint="#e9ecea"), rod(m, "gloss", (.0, .05, .02), (.13, -.03, .02), .005, 5, tint="#d9a52f")
    a = stones[8].at + (2.6, .4)
    marine_more.anchor(m, float(a[0]), float(a[1]), float(bed.high(*a)) + .12)
    line = [(float(a[0]) + .3 * k, float(a[1]) + .5 * math.sin(k * 1.1), float(bed.high(a[0] + .3 * k, a[1] + .5 * math.sin(k * 1.1))) + .03) for k in range(9)]
    tube(m, "rope", line, .016, 6, tint="#b7ab86")
    q = stones[14].spot(1., .3)
    shells.conch(m, *q, 40, .27), shells.conch(m, *stones[30].spot(4., .5), 200, .25)


