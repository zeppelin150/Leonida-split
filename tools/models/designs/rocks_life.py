"""What holds on to the rocks: scrub in the cracks, and under water sponges, fans and corals on the walls."""
import math

import numpy as np

from parts import gardens, plants_more
from parts.rocks import noise
from shop.colour import tint as paint
from shop.mesh import cross, unit
from shop.solids import tube


def perches(m, rock, count, where=None, level=.8, apart=1.):
    """Spots on a sculpted rock that are level enough to hold something, no two closer than apart. where: a function of points that says which will do.
    rock is what rocks.sculpt gave back. Returns points and the ways the surface looks there."""
    p, t, _ = rock
    flat = cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    size, mid = np.linalg.norm(flat, axis=1), p[t].mean(1)
    way = unit(flat)
    good = way[:, 2] > level if level > -1 else np.ones(len(t), bool)
    if where is not None:
        good &= where(mid)
    if not good.any():
        return np.zeros((0, 3)), np.zeros((0, 3))
    some = m.dice.choice(len(t), min(count * 12, int(good.sum())), replace=False, p=size * good / (size * good).sum())
    out = []
    for k in some:
        if len(out) < count and all(((mid[k] - mid[j]) ** 2).sum() > apart ** 2 for j in out):
            out.append(k)
    return mid[out], way[out]


def scrub(m, spots, kinds=("seagrape", "silver", "wild"), high=(.5, 1.1), plain=True):
    """A wind-bent bush on each spot, its foot a little sunk into its crack."""
    for x, y, z in spots:
        h = m.rnd(*high)
        with m.at(x, y, z - .08, turn=m.rnd(0, 360), tip=m.rnd(-12, 12)):
            plants_more.shrub(m, m.pick(kinds), wide=h * m.rnd(1.1, 1.6), high=h, plain=plain)


def tufts(m, spots, size=.3, kinds=("grass", "straw", "weed")):
    """Salt grass and weeds in the pits."""
    for name in kinds:
        mine = [s for s in spots if m.chance(1 / len(kinds) + .15)]
        if mine:
            gardens.tuft(m, name, [(x, y, z - .03) for x, y, z in mine], size=size, ways=3)


# under water -----------------------------------------------------------------------------------------------------

def _away(way):
    """Any two directions square to one."""
    a = unit(np.cross(way, (0, 0, 1) if abs(way[2]) < .9 else (1, 0, 0)))
    return a, np.cross(way, a)


def cup(m, at, way, high, r, tint, sides=10, flare=.2):
    """A sponge like a vase or a barrel: a ribbed wall that swells, a torn rim, and the dark inside. flare opens its mouth."""
    a, b = _away(way)
    turn = np.linspace(0, math.tau, sides + 1)
    rings = [(-.1, .5), (.12, .72), (.4, .95), (.72, 1. + flare * .4), (1., .88 + flare), (.95, .62 + flare), (.5, .45), (.44, .03)]
    wild = m.dice.uniform(.9, 1.1, sides) * np.where(np.arange(sides) % 2, 1.1, .92)
    torn = m.dice.uniform(-.14, .08, sides)
    wild, torn = np.append(wild, wild[0]), np.append(torn, torn[0])
    lean = a * m.rnd(-.3, .3) * high
    net = [[at + way * (h + k * (h > .9)) * high + lean * h * h + (a * math.cos(s) + b * math.sin(s)) * r * w * v for s, v, k in zip(turn, wild, torn)] for h, w in rings]
    shade = np.array([.8, 1.1, 1.35, 1.5, 1.75, .8, .25, .12])[:, None] * (.3 + .7 * wild)
    for part in (slice(0, 5), slice(4, 8)):          # the outside and the inside, with an edge between them
        m.grid("karst", net[part], tint=np.clip(shade[part].reshape(-1, 1) * np.array(paint(tint)), 0, 1))


def cups(m, at, way, size, tint):
    """A large one and the young ones at its foot."""
    a, b = _away(way)
    flare = m.pick((-.15, 0, .3, .55))
    for k in range(m.pick((1, 2, 3))):
        s, big = m.rnd(0, math.tau), size * (1 if k == 0 else m.rnd(.3, .6))
        side = (a * math.cos(s) + b * math.sin(s)) * (k > 0)
        cup(m, at + side * size * .55, unit(way + side * .3), big * m.rnd(.7, 1.15), big * m.rnd(.28, .42), tint, 10 if k == 0 else 6, flare)


def pipes(m, at, way, tint, count=5, high=.8, r=.07):
    """A clump of tube sponges out of one foot."""
    a, b = _away(way)
    for k in range(count):
        s = k * 2.4 + m.rnd(0, 1)
        lean = unit(way + np.array([0, 0, .5]) + (a * math.cos(s) + b * math.sin(s)) * .45)
        cup(m, at + (a * math.cos(s) + b * math.sin(s)) * r * 1.4, lean, high * m.rnd(.5, 1.1), r * m.rnd(.8, 1.2), tint, 6)


def fan(m, at, way, size, tint, rod=False):
    """A sea fan: one bowed leaf of lace, standing out from the wall across the current. rod=True is the bushy kind, two cut-outs through one another. 12
    triangles, 24."""
    a = unit(np.cross(way, (0, 0, 1)) + 1e-3)
    sides = (a, np.cross(way, a)) if rod else (unit(a + np.cross(way, a) * m.rnd(-.5, .5)),)
    u, v = np.meshgrid(np.linspace(0, 1, 4), np.linspace(0, 1, 3))
    for side in sides:
        out, bow = np.cross(side, way), m.rnd(-.22, .22)
        net = np.asarray(at) - way * .03 * size + size * (side * (u - .5)[..., None] + way * v[..., None] + out * (bow * ((u * 2 - 1) ** 2 + v * v))[..., None])
        lit = unit(way + .6 * out + (0, 0, .5))          # a cut-out lit from its own flat side would flash as one passes
        shade = (.55 + .6 * v).reshape(-1, 1) * np.array(paint(tint))
        m.grid("atlas_seafan", net, np.broadcast_to(lit, net.shape), np.stack([u * .48 + .01 + .5 * rod, v * .97 + .004], -1), tint=np.clip(shade, 0, 1))


def brain(m, at, way, r, tint):
    """A head of hard coral, wider than high, a little lopsided. 50 triangles."""
    a, b = _away(way)
    turn, own = np.linspace(0, math.tau, 10), m.dice.uniform(.85, 1.12, 9)
    own = np.append(own, own[0])
    net = [[np.asarray(at) + way * (r * up * (.9 + .15 * w)) + (a * math.cos(s) + b * math.sin(s)) * r * w * out for s, w in zip(turn, own)]
           for out, up in ((.86, -.4), (1., .12), (.86, .46), (.48, .7), (.02, .78))]
    shade = np.repeat((.45, .8, 1.1, 1.25, 1.3), 10)[:, None] * np.array(paint(tint))
    m.grid("karst", net, tint=np.clip(shade, 0, 1))


def plates(m, at, way, r, tint, count=3):
    """Lettuce coral: thin shelves that step down a wall, each wavy along its pale edge. 42 triangles a shelf."""
    flat = unit(way * (1, 1, 0) + 1e-3)
    side, turn = np.array((-flat[1], flat[0], 0)), np.linspace(-1.5, 1.5, 8)
    for k in range(count):
        mid = np.asarray(at) + side * m.rnd(-.5, .5) * r - np.array((0, 0, k * r * .5)) - flat * .1 * r
        wave = .09 * np.sin(turn * 5 + m.rnd(0, 6)) + m.rnd(.05, .25)
        rim = np.array([mid + (flat * math.cos(s) + side * math.sin(s) * 1.15) * r * m.rnd(.85, 1.1) + np.array((0, 0, w * r)) for s, w in zip(turn, wave)])
        root = np.array([mid + (flat * math.cos(s) + side * math.sin(s)) * r * .1 for s in turn])
        net = np.stack([root - (0, 0, .34 * r), rim - (0, 0, .05 * r), rim, root])          # a wedge: thin where it grows, thick where it holds
        m.grid("karst", net, tint=np.clip(np.repeat((.2, .7, 1.45, .55), 8)[:, None] * np.array(paint(tint)), 0, 1))


def whips(m, at, way, tint, count=4, long=1.6):
    """Wire corals: thin springs that stand out from a wall and curl."""
    a, b = _away(way)
    for k in range(count):
        s, far = m.rnd(0, math.tau), long * m.rnd(.5, 1.2)
        side = a * math.cos(s) + b * math.sin(s)
        points = [at + way * far * t + side * far * .35 * math.sin(t * 5 + k) * t + np.array([0, 0, -.25 * far * t * t]) for t in np.linspace(0, 1, 6)]
        tube(m, "plastic", points, .014, 3, tint=tint)


SPONGES = ("#a8745a", "#a8945c", "#7d5f70", "#9c5f52", "#8d8a55", "#a3896c", "#c0a33e")
FANS = ("#7d4b95", "#8f5aa6", "#b0662f", "#8a4f7c", "#c4983a", "#6d4a8c")
RODS = ("#9a8452", "#8a6a8f", "#a08a5e", "#7b7146")
HEADS = ("#a39a5c", "#8d7f4b", "#97a06a", "#a5805a")


def _grow(m, kind, p, way, size):
    """One of a kind on its spot."""
    up = unit(way + (0, 0, .8))
    if kind == "cup":
        cups(m, p, up, m.rnd(.5, 1.2) * size, m.pick(SPONGES))
    elif kind == "pipes":
        pipes(m, p, way, m.pick(SPONGES), m.pick((3, 4, 5)), m.rnd(.6, 1.1) * size, .08 * size)
    elif kind in ("fan", "rod"):
        fan(m, p, unit(way + (0, 0, .5)), m.rnd(.8, 1.7) * size, m.pick(FANS if kind == "fan" else RODS), kind == "rod")
    elif kind == "brain":
        brain(m, p, up, m.rnd(.25, .7) * size, m.pick(HEADS))
    elif kind == "plates":
        plates(m, p, way, m.rnd(.4, .8) * size, m.pick(HEADS), m.pick((2, 3, 4)))
    else:
        whips(m, p, unit(way), m.pick(("#c9b04a", "#a5582e")), 3, m.rnd(1.2, 2.2) * size)


def garden(m, rock, count, where, apart=2., size=1., mix=("cup", "fan", "pipes", "fan", "whips", "fan", "rod", "plates")):
    """Strews a wall with whatever filters its living out of the water."""
    thick = lambda p: where(p) & (noise(p, 7 * size, 51) + .5 * noise(p, 2.5 * size, 52) > .16)          # they crowd where the current serves them
    at, ways = perches(m, rock, count, thick, -2, apart)
    for p, way in zip(at, ways):
        _grow(m, m.pick(mix) if way[2] < .8 else m.pick(("fan", "rod", "brain", "cup", "brain", "rod")), p, way, size)          # no shelves on level ground
