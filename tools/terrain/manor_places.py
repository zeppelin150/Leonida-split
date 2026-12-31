"""Everything on Cayo Ocaso: the hacienda inside its moat, the gardens, the dock, the household and the sharks.

Spots here are metres from the middle of the island, east then north.
"""
import math

import numpy as np

import manor_shore
import outer_ground


class Local:
    """The same, in metres from the middle of the manor."""

    def __init__(self, far):
        self.far, (self.cx, self.cy) = far, outer_ground.MANOR

    def at(self, x, y):
        return self.cx + x, self.cy + y

    def put(self, kind, x, y, heading, base=None, name=""):
        self.far.put(kind, *self.at(x, y), heading, outer_ground.LEVEL if base is None else base, name)

    def floor(self, x, y, lift):
        """Height of the garden, or of the slope outside it."""
        base = outer_ground.LEVEL if abs(x) < 92 and abs(y) < 80 else self.far.z(*self.at(x, y))
        return round(base + lift, 2)

    def pave(self, kind, x0, y0, x1, y1, lift=.06):
        """A floor laid in four-metre pieces."""
        out = []
        xs, ys = np.append(np.arange(x0, x1, 4.0), x1), np.append(np.arange(y0, y1, 4.0), y1)
        for a, c in zip(xs, xs[1:]):
            for d, e in zip(ys, ys[1:]):
                out.append([[round(self.cx + float(u), 2), round(self.cy + float(v), 2), self.floor(u, v, lift)] for u, v in ((a, d), (c, d), (c, e), (a, e))])
        self.far.ground.append([kind, out])


def run(far):
    m = Local(far)
    m.put("moat", 0, 0, 0)
    m.put("hacienda", -10, 0, 90)
    m.put("guest_house", 36, 38, 180)
    m.put("pool_terrace", -46, 14, 90)
    m.put("helipad", -46, -36, 0)
    m.put("private_heli", -46, -36, 40, outer_ground.LEVEL + .2)
    for x, y, n in ((26, 17, 0), (26, -17, 0), (47, 17, 90), (47, -17, 90)):
        m.put("parterre", x, y, n)
    m.put("fountain", 36, 0, 0)
    m.put("manor_pier", 146, 0, 90, 0.0)
    m.put("yacht", 181.2, 0, 0, 0.0)          # alongside the end of the pier
    m.put("gofast", 158, -6.5, 90, 0.0)
    m.put("gofast", 145, 6.5, 270, 0.0)
    m.pave("tile", 28, -5.5, 57, 5.5)
    m.pave("path", 9, -8.4, 28, 8.4, .05)
    m.pave("lawn", 16.4, -7.6, 25, 7.6, .08)
    m.put("reflecting_pool", 20.7, 0, 90)
    m.pave("tile", 28, -8, 44, 8, .07)
    m.pave("path", 84, -3.5, 122, 3.5, .1)
    for s in (1, -1):
        m.put("launch_house", shore(far, m, s * 21) + 7.4, s * 21, 90, 0.0)
    m.pave("path", 26, 27, 52, 31)
    gardens(far, m)
    lamps(far, m)
    guards(far, m)
    household(far, m)
    sharks(far, m)
    manor_shore.run(far, m)


def shore(far, m, y):
    """Where the east beach meets the water, in the manor's own metres."""
    return next(x for x in range(96, 170) if far.z(*m.at(x, y)) < .3)


def each(far, m, kind, spots, heading=None):
    for x, y in spots:
        far.plant(kind, *m.at(x, y), heading, outer_ground.LEVEL)


def gardens(far, m):
    palms(far, m)
    beds(far, m)
    hedges(far, m)
    outside(far, m)
    furniture(far, m)


def palms(far, m):
    """Royal palms up the drive and along the causeway to the pier."""
    each(far, m, "royal_palm", [(x, s * 7.4) for x in range(15, 57, 6) if not 27 < x < 45 for s in (1, -1)])
    each(far, m, "royal_palm", [(x, s * 5.4) for x in range(88, 121, 7) for s in (1, -1)])


def beds(far, m):
    """A mango grove on the south lawn, flowers along the wall and shade trees."""
    each(far, m, "mango", [(x, y) for x in range(-22, 56, 9) for y in (-44, -35)])
    each(far, m, "bougainvillea", [(x, 47.5) for x in range(-56, 26, 5)] + [(-59.5, y) for y in range(-24, 46, 6)] + [(59, y) for y in (-46, -40, -34, 34, 40, 46)])
    each(far, m, "shade", [(-24, 38), (-8, 41), (8, 38), (18, 30), (-26, -28), (52, 31), (-56, 44)])
    each(far, m, "agave", [(x, -29.2) for x in range(16, 57, 5)] + [(13.5, s * y) for y in (12, 18, 24) for s in (1, -1)])
    each(far, m, "banana", [(-34, 44), (-38, 45), (-30, 46), (2, -47), (22, 47)])


def hedges(far, m):
    each(far, m, "hedge", [(x, -48.4) for x in range(-33, 60, 2)], 0)
    each(far, m, "hedge", [(-34, y) for y in range(-47, -24, 2)], 90)


def outside(far, m):
    """Palms and sea grape on the beach side of the garden walk, clear of the drive, the channels and what stands there."""
    for a in np.arange(0, math.tau, .06):
        x, y = math.cos(a) * 118 + far.dice.uniform(-4, 3), math.sin(a) * 105 + far.dice.uniform(-4, 3)
        if open_beach(x, y) and far.z(*m.at(x, y)) > .7:
            far.plant(far.dice.choice(("palm", "palm", "seagrape", "palm")), *m.at(x, y))
    each(far, m, "royal_palm", [(x, 78) for x in (-78, -65, -52, -39, -26, -13, 0, 13, 26, 52, 65, 78)] + [(x, -78) for x in (-78, -65, -52, -26, -13, 26, 39, 52, 65, 78)])
    each(far, m, "bougainvillea", [(x, y) for x in (87, 93, -87, -93) for y in (85.2, -85.2)])


def open_beach(x, y):
    """Clear of the pier and the two channels, the launch houses, the pavilion and the belvederes."""
    across, along = abs(x), abs(y)
    if along < 9 or abs(across - 40) < 9 or math.dist((across, along), (96, 85)) < 8:
        return False
    return along > (54 if x < 0 else 32) or across < 100


def furniture(far, m):
    """Benches, pots, and loungers by the pool."""
    level = outer_ground.LEVEL
    for x, y, heading in ((26.4, 5, 90), (26.4, -5, 90), (50, 9.5, 180), (50, -9.5, 0), (0, 31, 180), (-16, 31, 180), (8, -30, 0), (-16, -30, 0)):
        far.prop("bench", *m.at(x, y), heading, level + .05)
    for x, y in ((14.6, 6.6), (14.6, -6.6), (56, 7), (56, -7), (-30, 28), (-30, 2)):
        far.prop("planter", *m.at(x, y), 0, level + .06)
    for y in range(4, 27, 4):
        far.plant("lounger", *m.at(-36.5, y), 270, level + .1)
    for y in (9.6, 17.6, 25.6):
        far.plant("parasol", *m.at(-37.4, y), 0, level + .1)


# east, north and height above the garden of each real light: arcades, porch, fountain, bridge, pool, helipad, guest house and garden corners
LAMPS = [(-19, -9, 3.2), (-19, 9, 3.2), (2, -9, 3.2), (2, 9, 3.2), (12, -16, 3.4), (12, -5, 3.4), (12, 5, 3.4), (12, 16, 3.4), (36, -6, 3.6), (36, 6, 3.6),
         (60.6, -3.4, 2.8), (60.6, 3.4, 2.8), (83.4, -3.4, 2.8), (83.4, 3.4, 2.8), (-46, 14, 3.0), (-38, 26, 3.0), (-46, -46, 2.6), (36, 29, 3.0), (20, 25, 3.0), (20, -25, 3.0)]


def lamps(far, m):
    """Real lights after dark, with two more at each grate and a row down the pier."""
    at_grates = [(at + s * 5, way * 86.4, 3.2) for at, way in outer_ground.CHANNELS for s in (1, -1)]
    for x, y, up in [*LAMPS, *at_grates]:
        far.lamps.append([*(round(v, 1) for v in m.at(x, y)), round(outer_ground.LEVEL + up, 1)])
    for x in range(126, 176, 14):
        far.lamps.append([*(round(v, 1) for v in m.at(x, 0)), 4.0])


def ring_line(m, x, y, z):
    corners = [(-x, -y), (x, -y), (x, y), (-x, y), (-x, -y)]
    out = []
    for (ax, ay), (cx, cy) in zip(corners, corners[1:]):
        steps = max(2, int(math.dist((ax, ay), (cx, cy)) / 6))
        out += [[*(round(v, 2) for v in m.at(ax + (cx - ax) * i / steps, ay + (cy - ay) * i / steps)), z] for i in range(steps)]
    return out + [out[0]]


def guards(far, m):
    """Men in dark suits, and few of them: two at the gatehouse, one at the door, and one who walks the garden inside the moat."""
    far.walkers.append([len(far.lines), .2, 1, "suit", far.dice.randrange(6), .95, "always"])
    far.lines.append(ring_line(m, 58.5, 46.5, round(outer_ground.LEVEL + .12, 2)))
    for x, y, h in ((56, -4.6, 90), (56, 4.6, 90), (12.6, 3.2, 90)):
        far.person("stand", "suit", *m.at(x, y), m.floor(x, y, .08), h, "always")


def household(far, m):
    """Gardeners by day, and guests at the pool."""
    level = outer_ground.LEVEL
    for x, y in ((24, 27), (47, -27.5), (-10, -40), (6, 44), (-20, 45), (40, -40), (-52, 36), (53, 25.8)):
        far.person("stand", "worker", *m.at(x, y), level + .05, far.dice.randrange(360), "work")
    for x, y in ((-39.5, 8), (-40, 15), (-39.2, 21), (-52, 27), (-54, 9), (-50, 1.5)):
        far.person("stand", "beach", *m.at(x, y), level + .12, far.dice.randrange(360), "beach")
    for y in (4, 12, 20):
        far.person("lie", "beach", *m.at(-36.5, y), level + .47, 270, "beach")


def sharks(far, m):
    """Sixteen of them going round the moat, some high enough to show a fin."""
    (ix, iy), (ox, oy) = outer_ground.MOAT_IN, outer_ground.MOAT_OUT
    for lane, kind, depth, speed, size, count in ((-5.5, "shark", -.42, 1.5, 1.7, 4), (-1.5, "hammerhead", -2.6, 1.9, 1.15, 3), (2.5, "shark", -3.4, 1.7, 1.9, 4), (5.5, "shark", -.5, 1.3, 1.5, 3), (0, "hammerhead", -.75, 1.6, .95, 2)):
        x, y, r = (ix + ox) / 2 + lane, (iy + oy) / 2 + lane, 9
        pts = []
        for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            pts += [m.at(sx * (x - r) + r * math.cos(math.radians(a0 + k * 15)), sy * (y - r) + r * math.sin(math.radians(a0 + k * 15))) for k in range(7)]
        line = [[round(px, 1), round(py, 1), round(depth, 2)] for px, py in (pts if len(far.rounds) % 2 else pts[::-1])]
        far.rounds.append(dict(kind=kind, speed=speed, pts=line, starts=[round(n / count + .03 * n, 3) for n in range(count)], swims=True, size=size))
