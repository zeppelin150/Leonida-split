"""La Ventana: a bridge of rock with the road on top, the dark ocean on one side and the pale bay on the other.

The top (as far as 11.6 m to either side of the middle), the opening under it and the slopes at both edges lie where the stand-in has them: cars cross it, boats
go through, and people fight over it. The island's own road lies on the rock between y -7.6 and 7.6, so the top rises and falls with that road, and at both ends
it comes down to the land beside it. +y is the ocean. That side is eaten back under an overhanging lip and black with spray; the bay side
has come down in steps, and carries the two pipes and the cable that everything east of here lives on.
"""
import numpy as np

from parts import fittings, rocks, signs
from shop.order import model
from shop.solids import box, rod, tube

from . import rocks_life as life

HALF, LONG, FLAT = 17., 20., 11.6
ROAD, SLOPE, LEVEL, LAND = 10.56, .06, (-1.4, 6.6), 9.12          # the road on top: its height over the middle, how steeply it falls away outside LEVEL, and the land at both ends


def _ends(y):
    """0 over the flat of the top, 1 at the outer edges."""
    return np.clip((np.abs(y) / LONG - .58) / .42, 0, 1)


def _bed(x, y):
    """Height of the top as far as it is flat: a hand under the road and its kerbs, and beside them down to the land at both ends."""
    road = ROAD - .16 - SLOPE * np.maximum(np.maximum(LEVEL[0] - x, x - LEVEL[1]), 0)
    return road + (LAND - road) * rocks.rise(np.abs(x), 9.5, 16.4) * rocks.rise(np.abs(y), 7.9, 10.5)


def _top(p):
    """Height of the ground on top: ruled where the road lies, pitted beside it, and down to the edges in two or three ledges."""
    end = _ends(p[:, 1] + .9 * rocks.noise(p * (1, 1, 0), 4, 8) * (np.abs(p[:, 1]) > FLAT))
    step = end * 3
    down = (np.floor(step) + rocks.rise(step - np.floor(step), .45, 1.)) / 3
    wild = rocks.rise(np.abs(p[:, 1]), 7.7, 10.)
    rough = .1 * rocks.clouds(p * (1, 1, 0), 2.1, 3) - .16 * rocks.knives(p * (1, 1, 0), 1.2, 5) + .03
    return _bed(p[:, 0], p[:, 1]) - 3.6 * (.35 * end ** 1.3 + .65 * down) + rough * wild * (1 + (1.4 + 2.2 * (p[:, 1] > 0)) * end)


def _hollow(p):
    """How far inside the opening a point lies, below 0 in the rock. The arch is the stand-in's; at the water both legs are undercut, and the roof hangs in beds."""
    x, y, z = p.T
    end = _ends(y)
    crown = 10.4 * (.72 - .16 * end) + 2
    wide = HALF * .64 + .55 * rocks.noise(p, (9, 4.5, 3.5), 11) + .7 * np.exp(-((z - .6) / .7) ** 2)
    q = np.maximum((z + 2) / (crown + .45 * rocks.noise(p, (4, 4, 30), 12)), 1e-3)
    a, b = (x / wide) ** 2, q ** 3.226
    over = a + b - 1
    steep = np.sqrt((2 * x / wide ** 2) ** 2 + (3.226 * q ** 2.226 / crown) ** 2)
    return np.clip(over / np.maximum(steep, .12), -6, 6)


def _ceiling(p, own):
    """How far the rock under the road stands out or has dropped: thick beds peeling off one by one, blocks gone along the cracks, and pockets."""
    x, y, z = p.T
    across = np.arctan2(z + 2, x) * 9.5
    beds = rocks.noise(p, (5, 4.2, 9), 21) * 3.2
    beds = (np.floor(beds) + rocks.rise(beds - np.floor(beds), 0, .22)) * .42
    return np.clip(beds, -.8, .55) + .75 * rocks.relief(y + 20, across, "honey") + .55 * own


def _rock(p):
    x, y, z = p.T
    side = np.sign(y)
    u = x + side * 31
    lean = np.where(y > 0, -.9 * rocks.rise(5.4 - z, 0, 4), .8 * rocks.rise(5 - z, 0, 4))          # the ocean has eaten its side back, the bay lies on a foot
    notch = 1.1 * np.exp(-((z - .7) / .6) ** 2)
    bays = 1.5 * rocks.noise(p, (5.5, 30, 14), 3) - 1.1 * rocks.rise(rocks.noise(p, (2.6, 30, 30), 14), .25, .6) - .5          # coves and clefts, seen from above
    face = np.abs(y) - (LONG + lean - notch + .8 * rocks.relief(u, z + 3, "massive") + bays)
    own, crack = rocks.joints(p, (3.6, 3.2, 2.6), 9)
    face = face * .8 + .45 * own
    body = rocks.cut(face, -(z - _top(p)), .5)
    f = np.maximum(body, -_hollow(p) - _ceiling(p, own) * rocks.rise(z, -2, 1) * (1 - .85 * _ends(y)))
    f = np.minimum(f, np.maximum(np.maximum(body, _top(p) - .6 - z), np.abs(y) - LONG + 1.5))          # nobody is to fall through where the roof is thin
    return f + .1 * np.clip(1 - crack / .16, 0, 1) * (z < 9.2) - .07 * rocks.clouds(p, 1., 2, 2) * (z < 9.5)


FALLEN = ((-9.8, 19.6, -.9, 1.5, .5), (-7.9, 20.1, -1.6, 1.2, 1.6), (10.4, 19.3, -.8, 1.3, 2.2), (-10.6, 17.6, .2, .8, 1.1), (9.4, -18.8, -1.3, 1.2, .3))


def _blocks(p):
    """What the ocean has broken off and can't carry away, at the foot of the legs."""
    out = np.full(len(p), 9.)
    for x, y, z, r, turn in FALLEN:
        c, s = np.cos(turn), np.sin(turn)
        q = (p - (x, y, z)) @ np.array([[c, -s, .25], [s, c, -.2], [-.3, .15, 1]]).T
        out = np.minimum(out, rocks.slab(q, (0, 0, 0), (r, r * .85, r * .7), r * .18))
    return out + .12 * rocks.clouds(p, .9, 6) + .07 * rocks.knives(p, .8, 5, 1)


def _shape(p):
    closed = np.maximum(np.abs(p[:, 0]) - HALF + .06, -2.15 - p[:, 2])
    return np.maximum(rocks.join(_rock(p), _blocks(p), .1), closed)


def _paint(s):
    """The ocean side is greyer and blacker, the bay side warmer; dust and dropped gravel along the road."""
    wet, dry = rocks.coast(seed=2, honey=.5, sooty=1., spray=5., birds=.5)(s), rocks.coast(seed=6, honey=1., sooty=.4, spray=1.6, birds=.3)(s)
    side = rocks.rise(s.p[:, 1] + 3 * rocks.noise(s.p, 5, 3), -6, 9)[:, None]
    c = wet * side + dry * (1 - side)
    c = rocks.ink(c, rocks.SOOT, .6 * side[:, 0] * rocks.rise(1 - s.up, .25, .8) * rocks.rise(rocks.clouds(s.p, (4, 4, 7), 5), -.3, .5))
    flat, mid = rocks.rise(s.up, .75, .95) * (s.z > 5), rocks.clouds(s.p, 2.4, 8)
    c = rocks.ink(c, "#8b8a5f", .55 * flat * rocks.rise(mid, .1, .6))
    c = rocks.ink(c, rocks.SILT, .8 * flat * rocks.rise(s.hollow - .5 * mid, .15, .6))
    film = flat * rocks.rise(s.p[:, 1] + 3.5 * rocks.noise(s.p, 4, 10) + 1.5 * mid, 10.5, 17)
    c = rocks.ink(c, "#57564a", .8 * film * (1 - .8 * s.edge))          # black with what grows in the spray
    road = flat * rocks.rise(10.2 - np.abs(s.p[:, 1]) + rocks.noise(s.p, 1.5, 9), 0, 2.5) * (s.z > 9)
    c = rocks.ink(c, "#a7a8a1", .55 * rocks.rise(-s.up, .1, .7) * rocks.rise(s.z, 2, 5))          # dry and dull under the road, where neither sun nor spray comes
    c = rocks.ink(c, "#77756a", .75 * flat * rocks.rise(rocks.clouds(s.p, 5.5, 33) + .35 * mid, .0, .3) * rocks.rise(np.abs(s.p[:, 1]), 2.5, 7))          # old crust
    return rocks.ink(c, "#b5a98e", .6 * road * np.clip(.75 + .6 * mid, .2, 1))


@model("sol_rock_bridge_01", dirt=.35, ground=None)
def rock_bridge(m, n):
    rock = rocks.sculpt(m, _shape, (-HALF - .2, -21.4, -2.3), (HALF + .2, 21.6, 10.8), .24, 56000, _paint, reach=3.4, wide=.8)
    _mains(m)
    _ocean_side(m)
    _green(m, rock)


def _green(m, rock):
    beside = lambda p: (np.abs(p[:, 1]) > 9.5) & (p[:, 2] > 5) & (np.abs(p[:, 0]) < 16)
    for count, kinds, high in ((16, ("seagrape", "silver"), (.7, 1.5)), (14, ("wild", "twiggy", "silver"), (.4, .9))):
        life.scrub(m, life.perches(m, rock, count, beside, .7, 1.6)[0], kinds, high)
    life.tufts(m, life.perches(m, rock, 90, beside, .7, .5)[0], .36)
    life.tufts(m, life.perches(m, rock, 50, lambda p: (np.abs(p[:, 1]) > 7.9) & (np.abs(p[:, 1]) < 10.5) & (p[:, 2] > 9), .8, .6)[0], .22, ("straw", "grass"))


def _ground(x, y):
    """Where the top of the rock is at a spot."""
    return float(_top(np.array([[x, y, 9.]]))[0])


def _mains(m):
    """Water and fuel for the port, and the power cable, laid over the rock on the bay side because nobody could dig. At both ends they go into the ground."""
    y, bends = -12.9, (-15.2, LEVEL[0], LEVEL[1], 15.2)
    spots = np.arange(-14.4, 15, 3.2)
    high = np.array([max(_ground(x + d, y) for d in np.linspace(-1.5, 1.5, 7)) for x in bends]) + .15
    high += max(0, max(_ground(x, y) + .12 - np.interp(x, bends, high) for x in np.linspace(-15.2, 15.2, 60)))

    def rest(x):
        return float(np.interp(x, bends, high))          # where the pipes' undersides run
    for x in spots:
        box(m, "cement", (x - .2, y - .62, _ground(x, y) - .5), (x + .2, y + .62, rest(x)), bevel=.03, hide="b", vary=.08)
    for dy, r, tint in ((.3, .17, "#5f7f86"), (-.27, .12, "#8c8577")):
        _pipe(m, [(x, y + dy, rest(x) + r) for x in bends], r, tint, spots)
    cable = [(x, y + .82 + .1 * np.sin(x * 1.3), _ground(x, y + .82) + (.05 if abs(x) < 16 else -.5)) for x in np.linspace(.3 - HALF, HALF - .3, 34)]
    tube(m, "rubber", cable, .04, 6, tint="charcoal", end="none")


def _pipe(m, line, r, tint, spots):
    """One pipe with its flanges, strapped down where it rests, and both ends bent into the ground."""
    (_, y, _), x, z = line[0], [p[0] for p in line], [p[2] for p in line]
    line = [(1.2 - HALF + r, y, LAND - 1), *line, (HALF - 1.2 - r, y, LAND - 1)]
    for a, b in zip(line, line[1:]):
        rod(m, "steel", a, b, r, 12, 2.4, tint=tint, vary=.04)
    for at in np.arange(-13.6, 15, 6.8):
        rod(m, "rust", (at - .05, y, np.interp(at - .05, x, z)), (at + .05, y, np.interp(at + .05, x, z)), r * 1.55, 12)
    for at in spots:
        over = float(np.interp(at, x, z))
        tube(m, "rust", [(at, y + np.cos(a) * (r + .015), over + np.sin(a) * (r + .015)) for a in np.linspace(-.3, np.pi + .3, 7)], .02, 4, end="none")


def _ocean_side(m):
    """A cross for somebody whom a wave took off the edge, and the sign that was put up afterwards."""
    x, y = 6.4, 12.3
    z = _ground(x, y)
    with m.at(x, y, z - .1, turn=12, tip=-4):
        box(m, "paint", (-.045, -.045, -.2), (.045, .045, 1.15), bevel=.008, tint="white", vary=.1)
        box(m, "paint", (-.32, -.05, .72), (.32, .05, .81), bevel=.008, tint="white", vary=.1)
        for k in range(9):
            with m.at(m.rnd(-.12, .12), .07, .76 + m.rnd(-.1, .08)):
                rod(m, "plastic", (0, 0, 0), (0, .03, 0), .035, 6, tint=m.pick(("pink", "red", "yellow", "white")), vary=.1)
    x = -5.2
    z = _ground(x, y)
    rod(m, "zinc", (x, y, z - .4), (x + .12, y, z + 2.05), .032, 8)
    with m.at(x + .1, y - .05, z + 1.35, lean=3):
        signs.board(m, "PELIGRO|OLAS", 1.05, .62, font="block", ink="black", tint="#d9b33a", edge="line", solid=False, age=.9, plain=True, lift=0)
        box(m, "zinc", (-.525, .004, 0), (.525, .03, .62), bevel=0)
