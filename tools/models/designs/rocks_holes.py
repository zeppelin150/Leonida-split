"""The three holes in the sea floor: caves whose roofs fell in when the sea stood lower, and which then filled. Divers see them from the inside.

Every shaft is the stand-in's: the radius of each step, how deep its ledge lies and how the outline wobbles come from terrain/deep_holes.py, because the seabed of the
island is cut to the same numbers. 0, 0, 0 is the middle of the hole at the height of the sea, +y is north. Nothing is drawn of the rock's outside: the sea floor
begins where the sand of the rim ends.

the blue hole   wide and light, five steps, white sand pouring over every ledge, a garden round the rim
El Ojo          narrow, its walls fluted by rain from before the sea came; from 43 m down a cave leads north, with a dry-time hall of columns on the way
the back door   a hole in the reef the size of a house, crowded with sponges, and the cave's other end in its south wall
"""
import numpy as np

from parts import rocks
from shop.mesh import unit
from shop.order import model

from . import rocks_life as life
from .rocks_cave import drip
from .rocks_line import guide_line

# rim, floor and how deep the seabed is round it, the ledges (depth, radius of the shaft below), the number behind its outline
HOLES = {
    1: dict(rim=62., floor=-119., sill=-6.5, tiers=((-17., 51.), (-37., 40.5), (-61., 30.5), (-88., 20.)), seed=1., cell=.95, count=61000, low=(-81, -79, -121), high=(83, 80, -3)),
    2: dict(rim=40., floor=-76., sill=-1.7, tiers=((-14., 32.), (-33., 24.), (-54., 16.)), seed=4., cell=.75, count=66000, low=(-54, -55, -78.5), high=(55, 271, 2)),
    3: dict(rim=17., floor=-31., sill=-2.8, tiers=((-12., 12.5),), seed=7.5, cell=.33, count=58000, low=(-26, -26, -33), high=(26, 26, 0)),
}
# the cave from El Ojo to the back door, as seen from the middle of El Ojo: points along it and how wide it is there
CAVE = np.array([(0, 21, -42.4, 5.), (0, 34, -43, 5.2), (4, 56, -45, 5), (16, 88, -47, 5.6), (22, 120, -45, 9.5), (16, 148, -42, 13.5), (4, 174, -40, 9), (-10, 200, -36, 5.2), (-20, 226, -30, 4.8),
                 (-23, 252, -25, 5), (-22, 276, -23, 5), (-22, 282, -23, 5)], float)
DOOR = np.array((-22., 286., 0.))          # where the back door lies from El Ojo


def _curve(line, each=4):
    """Points along a bent line through all the given ones."""
    ends = np.vstack([2 * line[0] - line[1], line, 2 * line[-1] - line[-2]])
    out = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for t in np.arange(each) / each:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array([*out, line[-1]])


WAY = _curve(CAVE)


class Hole:
    """One shaft: how far its walls stand at any height, and the rock round it."""

    def __init__(self, n):
        self.n = n
        self.__dict__.update(HOLES[n])
        self.lip = min(9., self.rim * .3)
        self.walls = np.array([self.rim, *(r for _, r in self.tiers)])

    def round(self, a):
        s = self.seed
        return 1 + .055 * np.sin(2 * a + s) + .04 * np.sin(3 * a + s * 2.3) + .022 * np.sin(7 * a + s * 1.7) + .012 * np.sin(13 * a + s)

    def foot(self, a, k):
        """How deep ledge k lies in a direction; the last one is the floor."""
        if k == len(self.tiers):
            return np.full_like(a, self.floor)
        return self.tiers[k][0] + 1.3 * np.sin(2 * a + self.seed + k * 1.9) + .7 * np.sin(5 * a + k)

    def shaft(self, p, rough=True):
        """How far outside the water of the shaft a point lies: below each ledge the wall falls back, so that the ledge hangs over it."""
        x, y, z = p.T
        a, r = np.arctan2(y, x), np.hypot(x, y)
        wob, small = self.round(a), self.rim / 62 * .6 + .4
        out, above = np.full(len(p), 99.), np.full(len(p), self.sill)
        for k, wall in enumerate(self.walls):
            foot = self.foot(a, k)
            t = np.clip((above - z) / (above - foot), 0, 1)
            back = np.interp(t, (0, .05, .12, .3, .5, .72, .9, 1), (-.2, -.5, .1, 2.2, 2.9, 1.4, .5, .1)) * small
            side, low = r - wall * wob - back, foot - z
            if rough:
                near = (z > foot - 4) & (z < above + 4) & (np.abs(side) < 12)
                side[near] -= self.wild(p[near], (a * wall)[near], k)
                near = np.abs(low) < 5
                low[near] += self.silt(p[near], a[near], r[near], k)
            out = np.minimum(out, np.maximum(side, low))
            above = foot
        return out

    def wild(self, p, u, k):
        """What makes a wall of it: beds, flutes, alcoves and blocks that have come away. Positive where the water has eaten further in."""
        z = p[:, 2]
        big = 1. if self.n == 1 else .8 if self.n == 2 else .42
        own, crack = rocks.joints(p, (6.5 * big, 6.5 * big, 4.2 * big), 11 + k)
        flutes = rocks.knives(np.stack([u, z * .12, 0 * z], -1), 4.4 * big, 7 + k, 2)
        alcove = rocks.rise(rocks.noise(p, (9 * big, 9 * big, 4 * big), 31 + k), .28, .55)
        out = -1.05 * rocks.relief(u + k * 9, z, "massive", 2.2 * big) + .5 * big * own + big * 1.1 * alcove
        return out - big * (1.1 if self.n == 2 else .5) * flutes - .35 * big * np.clip(1 - crack / .5, 0, 1) + .2 * big * rocks.clouds(p, 1.9 * big, 3)

    def silt(self, p, a, r, k):
        """Height of the sand over a ledge: banked against its wall, thin at the lip, gone in gullies where it pours over. On the floor it lies in a cone."""
        flat = p * (1, 1, 0)
        if k == len(self.tiers):
            inner = np.clip(r / self.walls[k], 0, 1)
            return .4 + 2. * (1 - inner) ** 1.5 + .18 * rocks.clouds(flat, 4, 5)
        inner = self.walls[k + 1] * self.round(a)
        share = np.clip((r - inner) / np.maximum(self.walls[k] * self.round(a) - inner, 1), 0, 1)
        return .12 + .3 * share + .5 * rocks.rise(share, .6, 1) + .12 * rocks.clouds(flat, 3, 5) + .35 * rocks.rise(rocks.noise(flat, 5, 9), .25, .5) * (1 - share)

    def top(self, p):
        """Height of the sea floor round the rim: broken rock at the edge, running out under the sand."""
        r, a = np.hypot(p[:, 0], p[:, 1]), np.arctan2(p[:, 1], p[:, 0])
        out = np.clip((r - self.rim * self.round(a)) / self.lip, 0, 1)
        knobs = rocks.rise(rocks.noise(p * (1, 1, 0), 2.6, 19) + .4 * rocks.noise(p * (1, 1, 0), 1.1, 20), .05, .55) * rocks.rise(1 - out, .1, .5)
        return self.sill + .1 - .65 * out + knobs * (.9 if self.n < 3 else .6) * (1 - .5 * out)

    def cave(self, p):
        """How far outside the cave, whose floor is flat with silt and whose roof is a vault; 99 where there is none."""
        if self.n == 1:
            return np.full(len(p), 99.)
        q = p + DOOR * (self.n == 3)
        out, line = np.full(len(p), 99.), WAY[32:] if self.n == 3 else WAY
        near = (q[:, 1] > 8) & (q[:, 2] < -12) & (q[:, 2] > -58)
        q = q[near]
        best, bed, dust = np.full(len(q), 99.), np.zeros(len(q)), .25 + .12 * rocks.clouds(q * (1, 1, 0), 2.5, 6)
        for a, b in zip(line, line[1:]):          # a stretch counts only for what lies beside it
            t = np.clip(((q - a[:3]) @ (b - a)[:3]) / ((b - a)[:3] ** 2).sum(), 0, 1)
            mid = a + (b - a) * t[:, None]
            far = np.sqrt((((q - mid[:, :3]) * (1, 1, 1.12)) ** 2).sum(1)) - mid[:, 3]
            bed = np.where(far < best, mid[:, 2] - mid[:, 3] * .62, bed)
            best = np.minimum(best, far)
        big = .8 - .3 * rocks.rise(q[:, 1], 256, 268)          # the same in both models where one hands the cave over to the other
        own, _ = rocks.joints(q, (3.6, 3.6, 2.2), 15)
        best = best - big * (.8 * rocks.relief(q[:, 1] + 20, q[:, 2] + q[:, 0], "honey", 1.5) + .45 * own + .5 * rocks.knives(q * (1, 1, .3), 3, 4))
        out[near] = np.maximum(best, bed + dust - q[:, 2])
        return out

    def rock(self, p):
        """The stone that is left: below the sea floor, and neither shaft nor cave."""
        water = rocks.join(self.shaft(p), self.cave(p), 1.2)
        return np.maximum(p[:, 2] - self.top(p), -water)

    def plain(self, p):
        """The same without its roughness, to find it by."""
        cave = np.full(len(p), 99.)
        if self.n > 1:
            q, line = p + DOOR * (self.n == 3), WAY
            for a in line:
                cave = np.minimum(cave, np.sqrt(((q - a[:3]) ** 2).sum(1)) - a[3])
        return np.maximum(p[:, 2] - self.top(p), -np.minimum(self.shaft(p, False), cave))

    def shown(self, mid, way):
        """Which triangles to keep: not the cut round the outside, nor the floor of the box."""
        r, a = np.hypot(mid[:, 0], mid[:, 1]), np.arctan2(mid[:, 1], mid[:, 0])
        edge = r < self.rim * self.round(a) + self.lip + .8 * rocks.noise(mid, 3, 8)
        mine = (mid[:, 1] > -17.8) | (mid[:, 2] > -15.5) | (self.n < 3)          # from there on the cave belongs to El Ojo, whose end lies inside this one's
        return (edge | (mid[:, 2] < self.sill - 4)) & mine

    def paint(self, s):
        """This hole's own colours; in the back door's south wall they turn into those of the cave that comes out there, where the two models lie in one another."""
        c = self.colours(s)
        if self.n != 3:
            return c
        there = rocks.Spot(s.p + DOOR, s.n, s.hollow, s.edge)
        much = (rocks.rise(-s.p[:, 1], 13.4, 15.) * rocks.rise(-s.z, 14., 16.))[:, None]
        return c * (1 - much) + Hole(2).colours(there) * much

    def colours(self, s):
        """Weeds and crusts where there is light, bare stone below, and white sand that has run down the walls under every gully."""
        c = rocks.sunk(self.sill, self.floor, self.n * 5)(s)
        a = np.arctan2(s.p[:, 1], s.p[:, 0])
        u = np.stack([np.cos(a), np.sin(a), 0 * a], -1) * self.rim * .7
        falls = rocks.rise(rocks.noise(u, 3.4, 41) + .25 * rocks.noise(s.p, (.8, .8, 7), 42), .3, .5) * (1 - rocks.rise(s.up, .5, .8)) * rocks.rise(s.up, -.25, .15)
        broken = np.clip(.35 + .9 * rocks.clouds(s.p, (1.3, 1.3, 4), 44) + .6 * s.up, 0, 1)
        c = rocks.ink(c, rocks.SILT, .7 * falls * broken)
        if self.n == 2:
            c = rocks.ink(c, "#a89f8b", .5 * rocks.rise(s.p[:, 1], 30, 50))          # no weed and no dust from above gets far into the cave
        under = rocks.rise(-s.up, .1, .7) * rocks.rise(rocks.clouds(s.p, 2.4, 43), -.1, .4) * rocks.rise(s.z, -45, -12)
        return rocks.ink(c, "#86604e", .5 * under)          # cup corals and crusts hang where no sand can settle


def _hanging(m, hole):
    """Stalactites under the ledges, from the time when the shaft was a dry cave, in clusters of very different length."""
    for k in range(len(hole.tiers)):
        below = hole.walls[k + 1]
        steps = int(below * (.95 if hole.n < 3 else 1.5))
        for j in range(steps):
            a = j * 2 * np.pi / steps + m.rnd(-.03, .03)
            if rocks.noise(np.array([[np.cos(a) * below, np.sin(a) * below, k * 20.]]), 9, 3)[0] > -.12:
                for out in (1.0, 2.1)[:1 + m.chance(.5)]:
                    _hang(m, hole, k, np.array([a]), out)


def _hang(m, hole, k, a, out):
    """One of them, so far behind the lip of ledge k."""
    small = 1 if hole.n < 3 else .45
    r = (hole.walls[k + 1] * hole.round(a) + out * small)[0]
    x, y = r * np.cos(a[0]), r * np.sin(a[0])
    long = (m.rnd(1.4, 4.) if m.chance(.7) else m.rnd(4.5, 7.)) * small
    drip(m, x, y, _roof(hole, x, y, hole.foot(a, k)[0] - .9 * small), long, long * m.rnd(.07, .11) + .12 * small, tint="#a39a86")


def _roof(hole, x, y, z):
    """The height at which the stone over a spot begins, and a little into it."""
    zs = np.arange(z - 4, z + 3, .2)
    solid = hole.rock(np.stack([np.full_like(zs, x), np.full_like(zs, y), zs], -1)) < 0
    return zs[solid.argmax()] + .35 if solid.any() else z


def _columns(m, hole):
    """The hall halfway along the cave: columns where drip and stump have met, and the ones that haven't yet."""
    for k in range(34):
        t = m.rnd(14.5, 26.5)
        a = WAY[int(t)]
        side = m.rnd(-.72, .72) * a[3]
        x, y = a[0] + side, a[1] + m.rnd(-2, 2)
        zs = np.arange(a[2], a[2] + 15, .2)
        line = lambda z: np.stack([np.full_like(z, x), np.full_like(z, y), z], -1)
        up = zs[(hole.rock(line(zs)) < 0).argmax()]
        zs = np.arange(a[2], a[2] - 12, -.2)
        down = zs[(hole.rock(line(zs)) < 0).argmax()]
        high, r = up - down, m.rnd(.3, .85)
        if high < 3:
            continue
        share = 1.25 if k % 4 == 0 else m.rnd(.2, .8)
        drip(m, x, y, up + .4, high * share * .6, r * (1.5 if share > 1 else 1), tint="#c4b89d")
        drip(m, x, y, down - .3, high * share * (.55 if share > 1 else .25), r * 1.3, True, tint="#b5a98e")


@model("cayo_blue_hole_{:02d}", range(1, 4), dirt=.2, ground=None, deep=True)
def blue_hole(m, n):
    hole = Hole(n)
    rock = rocks.sculpt(m, hole.rock, hole.low, hole.high, hole.cell, hole.count, hole.paint, reach=4., rough=hole.plain, top=.8, wide=hole.cell * 2.2,
                        both=("sand", "cliffrock"), keep=hole.shown, fine=(.8, .85, 1.)[n - 1])
    _hanging(m, hole)
    size = (1.5, 1.35, .95)[n - 1]
    light = lambda p: (p[:, 2] < hole.sill - 1.5) & (p[:, 2] > max(hole.sill - 30, hole.floor + 4)) & (p[:, 1] < hole.rim * 1.3)
    life.garden(m, rock, (340, 260, 420)[n - 1], light, (.95, .85, .42)[n - 1], size)
    life.garden(m, rock, (150, 95, 100)[n - 1], lambda p: p[:, 2] > hole.sill - 1.2, (1.4, 1.2, .55)[n - 1], size * .85, ("fan", "cup", "rod", "fan", "pipes", "brain"))
    if n == 2:
        _columns(m, hole)
        guide_line(m, hole, WAY)
