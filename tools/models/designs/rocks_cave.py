"""La Linterna: a hollow rock in the sea that you swim into. By day three holes in its roof let the sun down on the water, by night the lantern that gave it its name
hangs in the largest of them.

The three ways in (angle, half width) and the three holes (x, y, radius) are the stand-in's, and the hollow is never smaller than it was. There is no floor: the
seabed of the island runs through underneath.
"""
import numpy as np

from parts import fittings, rocks
from shop.order import model
from shop.solids import lathe, rod, tube

from . import rocks_life as life

WIDE, DEEP, HIGH = 28., 23., 13.
IN_X, IN_Y, ROOF = 18.48, 15.18, 9.36
DOORS = ((.35, 4.4), (2.5, 3.6), (4.45, 4.0))
SKYLIGHTS = ((-4., 3., 2.4), (5.5, -1.5, 1.9), (-1., -6., 1.5))
LEDGE = 1.35          # a shelf along the north wall, on which you can climb out


def _dome(p, wide, deep, high):
    """How far outside a dome with steep sides and a broad top, in metres near it and no more than 6."""
    x, y, z = p.T
    r, q = np.hypot(x / wide, y / deep), np.maximum(z, 0) / high
    over = r ** 5.2 + q ** 2.5 - 1
    steep = np.sqrt((5.2 * r ** 4.2 / (.5 * (wide + deep))) ** 2 + (2.5 * q ** 1.5 / high) ** 2)
    return np.clip(over / np.maximum(steep, .09), -6, 6)


def _ways_in(p):
    """How far outside the nearest of the three passages: low vaults, each bent a little, wider at the water than above it."""
    x, y, z = p.T
    out = np.full(len(p), 9.)
    for k, (at, half) in enumerate(DOORS):
        along, side = x * np.cos(at) + y * np.sin(at), y * np.cos(at) - x * np.sin(at)
        side = side + .5 * np.sin(along * .22 + k * 2) * rocks.rise(along, 14, 20)
        wide, high = half * 1.32 + .5 * np.exp(-((z - .5) / .7) ** 2), 3.5 + (.9, .3, .6)[k]
        far = (np.sqrt((side / wide) ** 2 + ((z + .2) / high) ** 2) - 1) * min(half, high)
        far = np.maximum(far, np.where(z < -.2, np.abs(side) - wide, -9))
        out = np.minimum(out, np.maximum(far, 7 - along))
    return out


def _skies(p):
    """How far outside the holes in the roof: narrowest in the thick of the rock, flaring to both sides, no two with the same outline."""
    x, y, z = p.T
    out = np.full(len(p), 9.)
    for k, (cx, cy, r) in enumerate(SKYLIGHTS):
        a = np.arctan2(y - cy, x - cx)
        own = r * (1.06 + .1 * np.sin(2 * a + k * 2) + .07 * np.sin(3 * a + k) + .55 * rocks.rise(z, 9.4, 7.4) + .3 * rocks.rise(z, 10.8, 13.2))
        out = np.minimum(out, np.maximum(np.hypot(x - cx, y - cy) - own, 6 - z))
    return out


def _lining(p):
    """How far outside the hollow: a vault in beds, hung with stone where water comes through, a shelf to climb out on along the north wall."""
    x, y, z = p.T
    a = np.arctan2(y, x)
    beds = rocks.noise(p, (6, 6, 1.5), 15)
    ribs = rocks.rise(rocks.noise(p, (2.1, 2.1, 9), 17), .1, .5) * rocks.rise(z, 1.5, 5)          # curtains of lime down the walls and across the roof
    void = _dome(p, IN_X + 1.5, IN_Y + 1.5, ROOF + .95) - .9 * beds - .95 * rocks.relief(a * 14, z + 2, "honey") + .85 * ribs
    shelf = np.maximum(z - LEDGE - .15 * rocks.clouds(p, 1.1, 4) + .25 * rocks.noise(p, 3, 6), 13.4 + .9 * rocks.noise(p, 3.2, 2) + .5 * rocks.rise(.9 - z, 0, 1) - y)
    return np.maximum(void, -np.maximum(shelf, np.abs(x - 1) - 6.5 - .8 * rocks.noise(p, 2, 9)))


def _shape(p):
    x, y, z = p.T
    a = np.arctan2(y, x)
    own, crack = rocks.joints(p, (4.2, 4.2, 2.8), 12)
    lumps = 1.3 * rocks.noise(p * (1, 1, .5), 7.5, 3) + .5 * rocks.noise(p, 3.1, 4)
    hide = _dome(p, WIDE - .3, DEEP - .3, HIGH - .25) + 2.2 * np.exp(-((z - .6) / .9) ** 2) - lumps * rocks.rise(z + 3.6, 0, 3)
    hide = hide * .85 - .85 * rocks.relief(a * 25, z * 1.1 + 1, "honey") * rocks.rise(12 - z, 0, 4) + .42 * own + .22 * rocks.knives(p, 1.5, 3) * rocks.rise(z, 6, 10)
    lining = np.maximum(_lining(p), hide + 1.3)          # the roof is never thinner than this, or it would end in flakes and chance holes
    hollow = rocks.join(lining, _ways_in(p) - .35 * rocks.relief(x + y, z + 3, "massive"), .7)
    sky = _skies(p)
    f = rocks.cut(hide, rocks.join(hollow + .25 * own * rocks.rise(sky, .5, 2), sky - .25 * rocks.noise(p, 1.6, 5), 1.2), .6)          # grown together, or blades of rock would stand between them
    f = f + .1 * np.clip(1 - crack / .16, 0, 1) * rocks.rise(np.abs(sky), .3, 1.2) - .06 * rocks.clouds(p, .9, 2, 2)
    return np.maximum(f, -3.7 - z)


def _paint(s):
    """Outside like every rock of this coast, white with birds on top; inside dark, green to the height of the tide, pale where lime has run down."""
    out, c_in = rocks.coast(seed=9, honey=.85, birds=.9, spray=3.)(s), np.tile(rocks._ink("#a9aaa4"), (len(s.p), 1))
    big, mid = rocks.clouds(s.p, 4, 21), rocks.clouds(s.p, 1, 22)
    c_in = rocks.ink(c_in, "#85837b", .55 * rocks.rise(big + .4 * mid, -.1, .5))
    c_in = rocks.ink(c_in, "#f4f1e8", .95 * rocks.rise(rocks.noise(s.p, (1.7, 1.7, 11), 23) + .5 * big, .05, .38) * (1 - rocks.rise(s.up, .2, .7)))
    c_in = rocks.ink(c_in, "#717c4a", .5 * rocks.rise(1 - _skies(s.p) * .22, .1, .9) * rocks.rise(mid + .4 * big, -.3, .3) * (s.z > 4))          # ferns' dust and moss where light falls in
    c_in = rocks.ink(c_in, "#9db8ae", .3 * (1 - rocks.rise(s.z, 1.5, 6)))          # the light in here comes up through the water
    c_in = rocks.shore(s, c_in * (1 - .5 * rocks.rise(s.hollow, .3, 1))[:, None], .45, 1.9, mid)
    within = rocks.rise(-_dome(s.p, WIDE - 4.5, DEEP - 4., HIGH - 2.), -.2, 1.5)[:, None]
    return out * (1 - within) + c_in * within


@model("sol_swim_in_cave_01", dirt=.3, ground=None)
def swim_in_cave(m, n):
    rock = rocks.sculpt(m, _shape, (-30.6, -25.6, -3.9), (30.6, 25.6, 14.6), .27, 78000, _paint, reach=4., wide=.8)
    _stones_from_the_roof(m)
    _lantern(m)
    _hand_line(m)
    above = lambda p: (p[:, 2] > 8.5) & (_skies(p) > .8)
    life.scrub(m, life.perches(m, rock, 26, above, .7, 1.6)[0], ("seagrape", "silver", "twiggy"), (.6, 1.4))
    life.tufts(m, life.perches(m, rock, 70, above, .65, .6)[0], .34)
    sunny = lambda p: (np.abs(_skies(p)) < 1.1) & (p[:, 2] > 8)
    life.tufts(m, life.perches(m, rock, 26, sunny, .1, .5)[0], .5, ("fern", "weed"))


def _top_of(p, f, way):
    """From points in the hollow along z to the rock above them."""
    for _ in range(40):
        p = p + np.array(way, float) * np.clip(-f(p), -1, 1)[:, None] * -.8
    return p


def _stones_from_the_roof(m):
    """Stalactites in rows along the cracks that leak, and the stumps that the drips have built on the shelf."""
    spots = []
    for k in range(13):
        a, r = m.rnd(0, 6.28), m.rnd(3, 13)
        mid, way = np.array((r * np.cos(a), r * .8 * np.sin(a))), m.rnd(0, 3.14)
        for t in np.arange(-3, 3.1, .55):
            x, y = mid + np.array((np.cos(way), np.sin(way))) * (t + m.rnd(-.2, .2)) + (m.rnd(-.25, .25), m.rnd(-.25, .25))
            spots.append((x, y, 5.))
    spots = np.array(spots)
    spots = spots[_skies(spots * (1, 1, 0) + (0, 0, 8.)) > 1.7]
    for x, y, z in _top_of(spots, lambda p: _shape(p), (0, 0, 1)):
        if 5.5 < z < 12:
            drip(m, x, y, z + .25, m.rnd(.5, 2.2) * (1.6 if m.chance(.2) else 1), m.rnd(.1, .24))


def drip(m, x, y, z, long, r, up=False, tint="#e6dfce"):
    """One stalactite, or with up its stump on the floor: ringed, a little bent, wet at the tip."""
    way, n = 1 if up else -1, 6 if long < 2 else 9 if long < 5 else 13
    a, turn, bend = np.linspace(0, 2 * np.pi, 8)[::way], m.rnd(0, 6), m.rnd(-.05, .05) * long
    net, shade, uv = [], [], []
    for k, h in enumerate(np.linspace(0, 1, n) ** 1.25):
        q = r * ((1 - h) ** .8 * (.95 + .9 * np.exp(-h * long / (r * 2.5))) + .03) * (1 + .16 * np.sin(k * 2.3 + turn) * (0 < k < n - 1))
        flutes = 1 + .16 * np.sin(3 * a + turn + h) + .08 * np.sin(5 * a + k)
        flutes[-1] = flutes[0]
        net.append(np.stack([x + np.cos(a) * q * flutes + bend * h * h, y + np.sin(a) * q * flutes + .6 * bend * h, np.full(8, z + way * h * long)], -1))
        uv.append(np.stack([np.linspace(0, 6.3 * r, 8) * (1 - .6 * h), np.full(8, h * long * 1.6)], -1))          # beds lie round it as rings, not stretched along it
        shade += [.62 + .42 * min(h * 4, 1) - .25 * (h > .9)] * 8
    m.grid("cliffrock", net, None, np.array(uv) + m.rnd(0, 4), tint=np.clip(np.array(rocks._ink(tint)) * np.array(shade)[:, None], 0, 1))


def _lantern(m):
    """An old ship's light on a chain under an iron bar across the largest hole. The fishermen who swim in for lobster light it when somebody is late."""
    x, y, _ = SKYLIGHTS[0]
    tube(m, "rust", [(x - 3.4, y - .9, 12.55), (x, y, 12.25), (x + 3.3, y + .8, 12.5)], .05, 7, end="flat")
    fittings.chain(m, (x, y, 12.2), (x, y, 7.55), 0, .016, "rust", "#7a5a44")
    with m.at(x, y, 6.5, turn=20, size=1.5):
        lathe(m, "brass", [(0, 0), (.15, 0), (.17, .03), (.15, .07), (.11, .09)], seg=12)
        lathe(m, "lamp", [(.1, .09), (.125, .2), (.125, .36), (.1, .45)], seg=12, limit=80)
        lathe(m, "brass", [(.11, .45), (.17, .47), (.15, .54), (.08, .6), (.05, .68), (0, .7)], seg=12)
        for a in np.arange(6) * np.pi / 3:
            rod(m, "brass", (np.cos(a) * .145, np.sin(a) * .145, .05), (np.cos(a) * .145, np.sin(a) * .145, .48), .008, 4)
        for z in (.18, .34):
            tube(m, "brass", [(np.cos(a) * .15, np.sin(a) * .15, z) for a in np.linspace(0, 2 * np.pi, 13)], .006, 4, end="none")
        tube(m, "iron", [(-.08, 0, .58), (-.06, 0, .68), (0, 0, .71), (.06, 0, .68), (.08, 0, .58)], .009, 4, end="none")


def _hand_line(m):
    """A rope along the wall of the widest passage and on to the shelf, for swimmers who meet the swell going out."""
    at, half = DOORS[0]
    way, side = np.array((np.cos(at), np.sin(at), 0)), np.array((-np.sin(at), np.cos(at), 0))
    low = np.array([way * r + side * (half * .7) + (0, 0, .95) for r in (22.5, 20, 17.5, 15.5)] + [(10.8, 9.6, 1.05), (8.2, 11.4, 1.3)])
    spots = [_wall(p, side if k < 4 else np.array((.45, .9, 0))) for k, p in enumerate(low)]
    for p, out in spots:
        rod(m, "rust", p + out * .25, p - out * .14, .018, 6)
        tube(m, "rust", [p - out * .17 + np.array((0, 0, 1)) * .045 * np.cos(t) + np.cross(out, (0, 0, 1)) * .045 * np.sin(t) for t in np.linspace(0, 2 * np.pi, 9)], .01, 4, end="none")
    eyes = [p - out * .17 for p, out in spots]
    for a, b in zip(eyes, eyes[1:]):
        fittings.rope(m, [a + (b - a) * t - np.array((0, 0, 1.3 * t * (1 - t))) for t in np.linspace(0, 1, 9)], .015, 5)


def _wall(p, out):
    """The spot where the rock begins if you go from p the way out points."""
    for t in np.arange(0, 6, .05):
        if _shape((p + out * t)[None])[0] < 0:
            return p + out * t, out
    return p, out
