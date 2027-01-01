"""Los Baños: a shelf of rock below the cliff with six round baths in it, which the bigger waves fill. +y is the sea.

The shelf (z about 1.97), the six pools and the height of their water (1.55) are the stand-in's. The pools have rims that stand up a little, as lime settles where
water laps over, and lips that hang over their own walls. Families have come here since before there was a road: somebody cut steps, somebody let in an iron ladder.
"""
import numpy as np

from parts import beach, fittings, furniture, household, household_more, marine, rocks
from shop.order import model
from shop.solids import box, rod, tube

from . import rocks_life as life

POOLS = ((-13, 2, 3.4), (-5, -4, 2.6), (3, 3, 4.0), (11, -3, 3.0), (15.5, 5, 1.8), (-17.5, -5, 1.9))
LEVEL, WATER = 1.97, 1.55
# gutters by which one bath runs over into the next, and the last one into the sea: points and half width
GUTTERS = (((-13, 5, 0), (-13.6, 8, 0), (-12.4, 13, 0)), ((-5, -2, 0), (-2.6, .2, 0), (0, 1.6, 0)), ((3, 6, 0), (4.4, 9, 0), (3.6, 13, 0)), ((11, -1, 0), (13.2, 2.2, 0), (14.8, 4, 0)))
POTS = ((-9, 6.5, .55), (-8.1, 7.3, .3), (8.3, 6.4, .6), (-1.5, -8, .45), (17.2, -5.5, .5), (6.2, -7, .35), (-17, 4.9, .4), (7.3, 8.6, .8), (-4.6, 6.6, .42), (9.3, 7.2, .25))


def _rim(x, y, k):
    """How far a spot lies outside pool k, whose outline is as round as dripping water makes it, and no rounder. Five waves or more round it, and it reads as a polygon."""
    cx, cy, r = POOLS[k]
    a, far = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
    return far - r * (1 + .05 * np.sin(2 * a + k) + .025 * np.sin(3 * a + k * 2.1) + .005 * np.sin(9 * a + k))


def _edge(p):
    """How far a spot lies inside the outline of the whole shelf: bays and noses on the sea side, straighter where it joins the land."""
    x, y = p[:, 0], p[:, 1]
    flat = p * (1, 1, 0)
    bays = 1.5 * rocks.noise(flat, 4.2, 3) + .7 * rocks.noise(flat, 1.7, 4)
    sea = rocks.rise(y, -8, 2)
    u, v = np.abs(x) / 19.6, np.where(y > 0, y / 11.6, y / 11.9)
    far = (u ** 4 + np.abs(v) ** 4) ** .25
    return (1 - far) * 11.5 + bays * (.3 + .7 * sea) - .5


def _shape(p):
    x, y, z = p.T
    flat = p * (1, 1, 0)
    near = np.min([_rim(x, y, k) for k in range(len(POOLS))], 0)
    edge = np.maximum(_edge(p), np.minimum(1.9 - near, 2.5))
    steps = np.maximum(rocks.rise(edge, 0, 3), rocks.rise(1.4 - near, 0, 1))
    calm = rocks.rise(near, .15, 1.2)          # round the baths bare feet have worn it smooth
    own, crack = rocks.joints(p * (1, 1, .2), (3.4, 2.7, 9), 5)
    high = LEVEL + .03 + .1 * np.exp(-(near / .45) ** 2) + calm * (.09 * rocks.clouds(flat, 1.6, 8) - .15 * rocks.knives(flat, .9, 2) + .07 * own)
    high = high - (1 - steps) * (1. + .5 * own) - .8 * rocks.rise(y + 1.1 * rocks.noise(flat, 2.3, 6) + .6 * own, 9.5, 9.9)          # one bed lower on the sea side
    f = rocks.cut(z - high, edge + .55 * rocks.relief(x + y * .5, z + 4, "honey") + .35 * own + .5 * rocks.rise(z, .6, -1.6) - .75 * np.exp(-((z - .35) / .4) ** 2), .35)
    f = f + .09 * np.clip(1 - crack / .09, 0, 1) * calm
    for k, (cx, cy, r) in enumerate(POOLS):
        f = np.maximum(f, -_bath(p, k))
    for cx, cy, r in POTS:
        f = rocks.cut(f, rocks.ball(p * (1, 1, .8), (cx, cy, LEVEL * .8 + r * .25), r), .08)
    for line in GUTTERS:
        way = np.array(line, float) + (0, 0, WATER + .12)
        f = rocks.cut(f, rocks.pole(p + .22 * rocks.noise(p, 1.3, 9)[:, None] * (1, 1, 0), way, .3), .15)
    f = _stairs(p, f)
    return np.maximum(f, np.maximum(-2.55 - z, np.abs(x) - 20.5)) - .035 * rocks.clouds(p, .5, 1, 2)


def _bath(p, k):
    """The hollow of one pool: wider under its lip than at it, its floor a bowl with a step to sit on along one side."""
    x, y, z = p.T
    r = POOLS[k][2]
    out = _rim(x, y, k)
    belly = .32 * np.exp(-((z - 1.25) / .3) ** 2) - .05
    floor = .62 + .3 * rocks.rise(out, -r * .7, 0) + .1 * rocks.noise(p, .8, 4)
    a = np.arctan2(y - POOLS[k][1], x - POOLS[k][0])
    seat = 1.16 * (np.cos(a - 1.2 - k * 2) > .35) * rocks.rise(out, -.62, -.5)
    return np.maximum(out - belly + .06 * rocks.noise(p, .6, 7), np.maximum(floor, seat) - z)


def _stairs(p, f):
    """Five steps cut by hand from the landward edge, and three more into the largest bath."""
    for k in range(5):
        f = np.maximum(f, -rocks.slab(p, (-9.4, -12.1 + k * .42, LEVEL - .18 * (4 - k) + 1.), (.62, .24, 1.), .03))
    for k in range(3):
        f = np.maximum(f, -rocks.slab(p, (5.6 - k * .36, 5.9 - k * .36, LEVEL - .05 - .2 * k + .6), (.45, .45, .6), .04))
    return f


def _paint(s):
    """Worn white round the baths, green and brown inside them, rust under the irons."""
    c = rocks.coast(tide=.3, honey=.75, birds=.35, spray=1.5, sooty=.5, seed=7)(s)
    near, mid = np.min([_rim(s.p[:, 0], s.p[:, 1], k) for k in range(len(POOLS))], 0), rocks.clouds(s.p, .8, 5)
    flat = rocks.rise(s.up, .6, .9)
    c = rocks.ink(c, "#8f8c7b", .55 * flat * rocks.rise(near + .8 * mid, 1.2, 2.6) * rocks.rise(s.p[:, 1], -11, 4))
    c = rocks.ink(c, "#efe6d2", .75 * flat * np.exp(-(near / .8) ** 2))
    deep = rocks.rise(WATER + .07 - s.z, 0, .5) * (near < .7)
    c = rocks.ink(c, "#a9a06a", .75 * deep * (1 - flat * .5))
    c = rocks.ink(c, "#d8cca4", .8 * deep * flat)
    c = rocks.ink(c, "#77705c", .6 * flat * rocks.rise(rocks.clouds(s.p, 5, 31) + .3 * mid, .02, .35) * rocks.rise(near, .8, 2))
    film = rocks.rise(s.p[:, 1] + 4.5 * rocks.noise(s.p, (5, 4, 9), 12) + 1.5 * mid, 3, 9) * rocks.rise(near, .5, 1.6)
    c = rocks.ink(c, "#57564a", .8 * film * (1 - .7 * s.edge))          # where spray keeps it damp a black film grows
    return rocks.ink(c, "#4b4a34", .7 * (near < .7) * np.exp(-((s.z - WATER) / .05) ** 2))


@model("sol_tide_pools_01", dirt=.3, ground=None)
def tide_pools(m, n):
    rock = rocks.sculpt(m, _shape, (-20.6, -12.5, -2.6), (20.6, 13.2, 2.6), .13, 43000, _paint, reach=1.5, wide=.35, top=.6)
    _filled(m)
    _irons(m)
    _people(m)
    dry = lambda p: (np.min([_rim(p[:, 0], p[:, 1], k) for k in range(len(POOLS))], 0) > 1.1) & (p[:, 1] < 4) & (p[:, 2] > 1.5)
    life.tufts(m, life.perches(m, rock, 46, lambda p: dry(p) & (p[:, 1] < -5), .7, .5)[0], .2, ("grass", "weed"))
    life.scrub(m, life.perches(m, rock, 7, lambda p: dry(p) & (p[:, 1] < -9), .7, 1.5)[0], ("silver", "twiggy"), (.35, .7))


def _filled(m):
    """Sea water in the baths and the larger pots. Each sheet runs on into the rock all round, so that it meets it wherever the edge happens to be."""
    for k, (cx, cy, r) in enumerate(POOLS):
        a = np.linspace(0, 2 * np.pi, 25)
        rows = [[(cx + np.cos(t) * (r + .45) * q, cy + np.sin(t) * (r + .45) * q, WATER) for t in a] for q in (1, .75, .4, 0)]
        fade = np.repeat([.4, .62, .74, .78], 25)
        m.grid("water", rows, None, None, tint=("#5fc9c2", "#74cfc0", "#4fbfc4", "#68cdb8", "#8fd6bf", "#86cfae")[k], fade=fade)
    for cx, cy, r in POTS:
        if r > .4:
            m.grid("water", [[(cx + np.cos(t) * r * q, cy + np.sin(t) * r * q, LEVEL - .12 - r * .2) for t in np.linspace(0, 2 * np.pi, 11)] for q in (1, 0)], tint="#9ccfb4", fade=.5)


def _irons(m):
    """A ladder let into the lip of the largest bath, and a hand rope on iron pins along the sea side where the waves come over."""
    marine.ladder(m, (1.1, 6.85, .75), (1.25, 7.0, 2.), .42, .26, .017, "rust", "#b98a66", (np.cos(.45), np.sin(.45), 0), .75)
    pins = [(-9.5, 7.6), (-6.9, 8.5), (-4.1, 8.1), (-1.2, 8.7), (1.6, 9.), (5.4, 8.9), (8.9, 9.), (12., 8.)]
    tops = []
    for x, y in pins:
        lean = m.rnd(-.05, .05)
        rod(m, "rust", (x, y, 1.1), (x + lean, y, 2.86), .022, 6)
        tube(m, "rust", [(x + lean + .045 * np.cos(t), y, 2.9 + .045 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 9)], .01, 4, end="none")
        tops.append(np.array((x + lean, y, 2.9)))
    for a, b in zip(tops, tops[1:]):
        fittings.rope(m, [a + (b - a) * t - np.array((0, 0, .8 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .014, 5)


def _ground(x, y):
    """Height of the rock at spots on the shelf."""
    x, y = np.atleast_1d(x), np.atleast_1d(y)
    z = np.arange(2.5, .4, -.02)
    spots = np.stack([np.repeat(x, len(z)), np.repeat(y, len(z)), np.tile(z, len(x))], -1)
    return z[(_shape(spots).reshape(len(x), -1) < 0).argmax(1)]


def _people(m):
    """What a family left lying while they are in the water."""
    for x, y, turn, tint, second in ((-.6, -1.9, 24, "coral", "white"), (.9, -2.6, 12, "aqua", "cream")):
        c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        u, v = np.meshgrid(np.linspace(-.42, .42, 9), np.linspace(-.85, .85, 17))
        px, py = x + u * c - v * s, y + u * s + v * c
        z = np.max([_ground((px + dx).ravel(), (py + dy).ravel()) for dx, dy in ((0, 0), (.06, 0), (-.06, 0), (0, .06), (0, -.06))], 0).reshape(u.shape)
        for _ in range(9):          # cloth spans the pits
            wide = np.pad(z, 1, mode="edge")
            z = np.maximum(z, (wide[:-2, 1:-1] + wide[2:, 1:-1] + wide[1:-1, :-2] + wide[1:-1, 2:]) / 4)
        z = z + .02 * np.abs(np.sin(u * 9 + v * 4 + turn)) * np.abs(v) ** 2 * 1.5          # its ends are rucked up by whoever lay there
        bands = np.array([rocks._ink(second if k in (2, 3, 13, 14) else tint) for k in range(17)])
        m.both("canvas", np.stack([px, py, z + .025], -1), tint=np.repeat(bands, 9, 0))
    for x, y, turn, tint in ((.3, -1., 40, "royal"), (-1.6, -1.4, -20, "pink")):
        household_more.sandals(m, x, y, float(_ground(x, y)[0]), turn, tint)
    x, y = -.1, -3.9
    household.coolbox(m, x, y, float(_ground(np.array([x - .25, x, x + .25]), np.array([y, y, y])).max()) - .02, 64, "royal")
    x, y = 2.1, -3.
    furniture.umbrella(m, x, y, float(_ground(x, y)[0]) - .12, 1.15, 2.1, "round", ("yellow", "white"), pole="white", foot=False, turn=30, lean=-13)          # its stick is wedged in a pit
    beach.swim_ring(m, 7.6, .6, float(_ground(np.array([7.4, 7.6, 7.8]), np.array([.6, .8, .5])).max()), 30)
