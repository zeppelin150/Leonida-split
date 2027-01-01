"""Where the crew lives: cabins in storeys, the bridge across the whole ship on top of them, the stairs behind, the boats at the sides, the mast and its radars."""
import numpy as np

from parts import marine, rooftop
from parts.lamps import floodlight
from shop.solids import box, lathe, rod
from shop.mesh import net_normals

from . import freighters_bits as bits

STOREY = 3.


def storeys(m, c, y0, y1, half, z, first, last, windows):
    """Cabins from storey first to last, one block: its walls, a ledge at every deck, and the windows that windows(side, storey) gives as places along the wall."""
    low, high = z + first * STOREY, (last - first) * STOREY
    bits.block(m, bits.square(-half, y0, half, y1), low, high, c.house, roof=c.decks_up)
    walls = (("aft", (-half, y0), (half, y0)), ("right", (half, y0), (half, y1)), ("front", (half, y1), (-half, y1)), ("left", (-half, y1), (-half, y0)))
    for side, a, b in walls:
        long = abs(b[0] - a[0]) + abs(b[1] - a[1])
        with m.along(a, b):
            for k in range(first, last):
                foot = z + k * STOREY
                if k > first:
                    past = .07 * (side in ("aft", "front"))          # only these run round the corner, or two would lie on one another there
                    box(m, "steel", (-past, -.07, foot - .06), (long + past, 0, foot + .06), 0, 30., hide="f", tint=c.house)
                spots = windows(side, k)
                holes = [(x - .6, foot + 1., x + .6, foot + 2.25) for x in spots]
                bits.drips(m, long, foot + STOREY - .1, m.rnd(.9, 1.9), c.age * .9, holes=holes)
                for x in spots:
                    bits.window(m, x, foot + 1.12, rim=c.house, age=c.age * .5)


def ledge(m, x0, y0, x1, y1, z, tint, rails="", rail="white", thick=.14):
    """A deck that stands out from the house, its top at z, railed off on the sides named: l r f k."""
    box(m, "steel", (x0, y0, z - thick), (x1, y1, z), .01, 4., tint=tint)
    lines = dict(l=((x0 + .08, y1 - .08), (x0 + .08, y0 + .08)), r=((x1 - .08, y0 + .08), (x1 - .08, y1 - .08)), f=((x1 - .08, y1 - .08), (x0 + .08, y1 - .08)), k=((x0 + .08, y0 + .08), (x1 - .08, y0 + .08)))
    for side in rails:
        a, b = lines[side]
        bits.rail(m, [(*a, z), (*b, z)], tint=rail)


def steps(m, a, b, wide=.75, tint="white", rails=(-1, 1)):
    """A steep ship's stair from a up to b: two cheeks, treads, hand rails. 14 triangles a step."""
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) * (1, 1, 0) / np.linalg.norm((b - a)[:2])
    side = np.array([way[1], -way[0], 0]) * wide / 2
    bits.sticks(m, "steel", [a + side * s - (0, 0, .05) for s in (-1, 1)], [b + side * s - (0, 0, .05) for s in (-1, 1)], .11, tint, 4)
    n = max(3, round((b - a)[2] / .24))
    p = a + (b - a) * (np.arange(1, n) / n)[:, None]
    bits.sheets(m, "steel", np.stack([p - side - way * .13, p + side - way * .13, p + side + way * .13, p - side + way * .13], 1), .03, tint="grey")
    for s in rails:
        e = side * s * 1.1
        bits.sticks(m, "steel", [a + e + (0, 0, .95), a + e + (0, 0, .5)], [b + e + (0, 0, .95), b + e + (0, 0, .5)], .026, tint)
        share = np.linspace(.04, .96, 4)[:, None]
        bits.sticks(m, "steel", a + e + (b - a) * share, a + e + (b - a) * share + (0, 0, .95), .024, tint)


def zigzag(m, c, x, y, z, count, half=4., tint=None):
    """Outside stairs up the after wall at y: an open landing at every storey and a stair from each to the next, left and right by turns and in two lanes, so that
    nobody knocks his head on the next flight."""
    tint = tint or c.house
    for k in range(count + 1):
        at, s = z + k * STOREY, 1 if k % 2 else -1
        with m.at(x, y, 0):
            if k:
                ledge(m, -half, -1., half, 0, at, c.decks_up, "lr", tint)
                ledge(m, min(s * half, s * 1.9), -2.88, max(s * half, s * 1.9), -1., at - .03, c.decks_up, "k" + ("r" if s > 0 else "l"), tint)
                bits.rail(m, [(-s * half, -1., at), (s * 1.9, -1., at)], tint=tint)
            if k < count:
                with m.along((-half, 0), (half, 0), at):
                    bits.door(m, half - s * 2.4, 0, tint, lit=not k)
                lane = -1.48 - .92 * (k % 2)
                steps(m, (s * 1.9, lane, at), (-s * 1.9, lane, at + STOREY - .02), .8, tint)
    for e in (-half + .1, half - .1):
        bits.sticks(m, "steel", [(x + e, y - 2.78, z)], [(x + e, y - 2.78, z + count * STOREY)], .09, tint, 4)


# the bridge ---------------------------------------------------------------------------------------------------

def bridge(m, c, y0, y1, half, z, wings, high=2.9, rake=-.35, stays=0., closed=True):
    """The wheelhouse, half metres to each side, with its windows leaning out over the bow, and wings reaching out to wings. closed wings have windows all round, open ones a dodger."""
    box(m, "steel", (-wings, y0, z - .22), (wings, y1 + .2, z), .02, 4., tint=c.house)
    wide = wings if closed else half
    front = max(6, round(wide * 2 / 1.5))
    marine.house(m, bits.square(-wide, y0, wide, y1), z, high, {0: 0, 1: rake * .3, 2: rake, 3: rake * .3}, {
        2: [(1., 2.25, .008, .992, front)], 1: [(1., 2.25, .05, .95, 4)], 3: [(1., 2.25, .05, .95, 4)], 0: [(1., 2.1, .04, .3, max(3, front // 5)), (1., 2.1, .7, .96, max(3, front // 5))]},
        tint=c.house, stuff="steel", rim="charcoal", thick=.07)
    marine.roof(m, bits.square(-wide, y0, wide, y1 - rake), z + high, .18, .35, .16, .06, tint=c.house, edge=c.trim, stuff="steel", age=c.age)
    with m.along((-wide, y0), (wide, y0), z):
        bits.door(m, wide, 0, c.house, lit=True)
    low_half = min(wide, c.house_half - .1)
    with m.along((low_half, y1 - .6), (-low_half, y1 - .6), z):       # the cabins' front stands back a little under the bridge
        bits.drips(m, 2 * low_half, -.24, 1.3, c.age)
    if not closed:
        for s in (-1, 1):
            _wing(m, c, s, half, wings, y1 - 3.4, y1, z)
    for s in (-1, 1) if stays else ():                            # struts under the wings
        bits.sticks(m, "steel", [(s * (wings - .8), y, z - .2) for y in (y1 - .6, y1 - 2.8)], [(s * (min(c.house_half, half + 1.8) + .02), y, z - stays) for y in (y1 - .6, y1 - 2.8)], .16, c.house, 4)


def _wing(m, c, s, half, wings, y0, y1, z):
    """An open wing: a breast-high wall round its end, a stand with the spare controls, a searchlight, and her side light in its box."""
    edge = [(s * half, y1), (s * (wings - .08), y1), (s * (wings - .08), y0), (s * half, y0)][::-s]
    marine.trim(m, "steel", [(0, 0), (0, 1.15), (-.1, 1.15), (-.1, 0)], [(*p, z) for p in edge], tint=c.house)
    marine.trim(m, "steel", [(-.17, 1.15), (.07, 1.15), (.07, 1.21), (-.17, 1.21)], [(*p, z) for p in edge], tint=c.trim)
    x = s * (wings - 1.1)
    box(m, "steel", (x - .35, y1 - .9, z), (x + .35, y1 - .45, z + 1.05), .03, tint="grey")
    with m.at(x, y1 - 1.9, z):
        lathe(m, "steel", [(.07, 0), (.05, 1.3)], seg=6, tint=c.house)
        with m.at(0, 0, 1.5, tip=78):
            lathe(m, "steel", [(0, -.25), (.24, -.2), (.28, .2), (.25, .22), (.0, .17)], seg=10, tint=c.house)
    sidelight(m, s, s * wings, y1 - 1.6, z + .5)
    back = y1 - 5.95
    m.quads("steel", [[(a, b, z + .012) for a, b in bits.square(min(s * half, s * (wings - .1)), back, max(s * half, s * (wings - .1)), y1 - .1)]], tint=c.decks_up)
    bits.rail(m, [(s * half, back, z), (s * (wings - .1), back, z), (s * (wings - .1), y0, z)][::s], tint=c.house)


def sidelight(m, s, x, y, z):
    """Red to port, green to starboard, in front of a board of the same colour."""
    tint = "#0c9a4a" if s > 0 else "#d5141b"
    box(m, "gloss", (min(x, x + s * .5), y - .5, z), (max(x, x + s * .5), y - .44, z + .5), 0, tint=tint)
    box(m, "gloss", (min(x, x + s * .5), y - .5, z - .05), (max(x, x + s * .5), y + .35, z), 0, tint="black")
    lathe(m, "led", [(0, 0), (.1, .0), (.12, .12), (.1, .3), (0, .3)], x + s * .25, y - .1, z, seg=8, tint=tint)


def tower(m, c, x, y, z, high, flag=None, yard=3.):
    """The radar mast: a tapering box, platforms with turning bars, yards with lamps, aerials, and the line with her flags."""
    foot, tip = .62, .2
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        bits.sticks(m, "steel", [(x + a * foot, y + b * foot, z)], [(x + a * tip, y + b * tip, z + high)], .09, c.mast, 4)
    at = lambda k: (foot + (tip - foot) * k, z + high * k)
    ks = np.linspace(0, 1, int(high / 1.3) + 1)
    for k0, k1 in zip(ks, ks[1:]):
        (r0, z0), (r1, z1) = at(k0), at(k1)
        ring0, ring1 = (np.array([(x - r, y - r, h), (x + r, y - r, h), (x + r, y + r, h), (x - r, y + r, h)]) for r, h in ((r0, z0), (r1, z1)))
        bits.sticks(m, "steel", ring0, np.roll(ring1, -1, 0), .045, c.mast)
        bits.sticks(m, "steel", ring1, np.roll(ring1, -1, 0), .05, c.mast)
    for k, wide in ((.3, 3.6), (.55, 2.5)):
        r, up = at(k)
        box(m, "steel", (x - .9, y, up - .1), (x + .9, y + 1.9, up), .01, tint=c.mast)
        bits.rail(m, [(x - .85, y + .6, up), (x - .85, y + 1.85, up), (x + .85, y + 1.85, up), (x + .85, y + .6, up)], .9, 1., 2, c.mast)
        with m.at(x, y + 1.2, up, size=1.8):
            marine.radar(m, 0, 0, 0, wide / 1.8, m.rnd(-60, 60), "#e9e6dc")
    for k, w in ((.72, yard), (.9, yard * .55)):
        r, up = at(k)
        bits.sticks(m, "steel", [(x - w, y, up)], [(x + w, y, up)], .07, c.mast, 4)
        for s in (-1, 1):
            bits.sticks(m, "steel", [(x + s * w * .8, y, up), (x + s * w * .5, y, up)], [(x + s * w * .8, y, up + m.rnd(1, 2.4)), (x + s * w * .5, y, up + .5)], .02, "white")
    with m.at(x, y, z + high, size=2.2):
        marine.light(m, 0, 0, 0)
    bits.sticks(m, "rope", [(x + yard * .9, y, z + high * .72)], [(x + yard * .9, y - 2, z + .9)], .012, "white")
    if flag:
        _flag(m, x + yard * .9, y - .3, z + high * .55, flag)


def _flag(m, x, y, z, paints, long=1.9, high=1.2):
    """A flag standing out to aft in the wind, in level stripes."""
    k, n = np.linspace(0, 1, 7), len(paints)
    for j, paint in enumerate(paints):
        rows = [np.stack([x + .16 * np.sin(k * 7) * k, y - k * long, np.full(7, z + high * (n - j - 1 + e) / n) - .15 * k], -1) for e in (0, 1)]
        m.both("canvas", np.stack(rows), tint=paint)


def ensign(m, x, y, z, high, paints):
    """A staff at the stern with her flag."""
    rod(m, "steel", (x, y, z), (x, y - .6, z + high), .05, 6, end="none", tint="white")
    _flag(m, x, y - .6, z + high - 2., paints, 2.8, 1.8)


def monkey(m, c, x0, y0, x1, y1, z):
    """What stands on the bridge's roof: rails, domes, aerials, lamps that light the boxes in front, a compass on its stand."""
    bits.rail(m, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], 1.05, 1.8, 3, c.house, closed=True)
    for x, r in ((x0 + 1.6, 1.05), (x1 - 1.5, .7), (x1 - 3.3, .42)):
        bits.sticks(m, "steel", [(x, y0 + 1.5, z)], [(x, y0 + 1.5, z + 1.2)], .1, c.house, 4)
        marine.dome(m, x, y0 + 1.5, z + 1.2, r)
    for x in (x0 + .6, x0 + 3.2, x1 - .5, x1 - 4.4):
        marine.whip(m, x, y1 - .3, z, m.rnd(3.5, 6.5), m.rnd(-3, 5))
    for s, x in ((-1, x0 + 2.5), (1, x1 - 2.5)):
        with m.along((x + .5, y1 + .1), (x - .5, y1 + .1), z):
            floodlight(m, .5, -.02, .3, .7, 28., tint="charcoal")
    lathe(m, "gelcoat", [(.2, 0), (.16, .9), (.24, 1.), (.22, 1.3), (0, 1.42)], (x0 + x1) / 2, y1 - 1.2, z, seg=10, tint="bone")


# boats --------------------------------------------------------------------------------------------------------

def lifeboat(m, x, y, z, side, long=7.6, tint="#d8602a"):
    """A closed lifeboat in her davits, her keel at z: hull, hood, the cox's little turret, a row of ports, falls and cradles. 700 triangles. side: which way she swings out."""
    k = np.linspace(-1, 1, 11)
    full = np.sqrt(np.clip(1 - np.abs(k) ** 3.2, .004, 1))
    a = np.radians(np.linspace(-90, 270, 17))
    wide, tall = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85
    half, high = 1.25, 1.35
    net = np.stack([np.stack([x + half * f * wide, np.full(17, y + long / 2 * v), z + high + high * (.35 + .65 * f) * tall + .12 * v * v], -1) for v, f in zip(k, full)])
    skin = net.transpose(1, 0, 2)
    m.grid("gelcoat", skin, net_normals(skin), tint=tint)
    ring = np.arange(8)
    for end in (net[0], net[-1][::-1]):
        m.quads("gelcoat", np.stack([end[ring], end[ring + 1], end[15 - ring], end[16 - ring]], 1), tint=tint)
    box(m, "gelcoat", (x - half - .08, y - long * .36, z + high - .07), (x + half + .08, y + long * .36, z + high + .05), .03, tint="white")
    box(m, "gelcoat", (x - .5, y - long * .33, z + 2 * high - .15), (x + .5, y - long * .17, z + 2 * high + .5), .1, tint=tint)
    box(m, "gloss", (x - .52, y - long * .31, z + 2 * high + .12), (x + .52, y - long * .19, z + 2 * high + .36), .01, tint="#1d2a33")
    for s in (-1, 1):
        for v in np.linspace(-.2, .28, 5):
            box(m, "gloss", (min(x + s * .9, x + s * 1.07), y + v * long - .2, z + high + .62), (max(x + s * .9, x + s * 1.07), y + v * long + .2, z + high + .85), .01, tint="#1d2a33")
    for e in (-.34, .34):
        _davit(m, x, y + e * long, z, side, 2 * high)


def _davit(m, x, y, z, side, high):
    """One of the two arms a lifeboat hangs from, over the cradle it sits in."""
    inner = x - side * 1.75
    q = [(inner, y, z - .5), (inner, y, z + high + .7), (x - side * .6, y, z + high + 1.15), (x + side * .25, y, z + high + .95)]
    bits.sticks(m, "steel", q[:-1], q[1:], .16, "white", 4)
    bits.sticks(m, "steel", [(x + side * .1, y, z + high + .95)], [(x + side * .1, y, z + high - .1)], .05, "charcoal", 4)
    bits.sticks(m, "steel", [(inner, y, z - .35)], [(x + side * .9, y, z - .05)], .14, "white", 4)


def rafts(m, x, y, z, side, count=3):
    """White canisters with life rafts, tipped towards the sea on their rack."""
    for k in range(count):
        with m.at(x, y + k * 1.5, z + .5, turn=90, tip=side * 14):
            lathe_lying(m, .34, 1.15)
        bits.sticks(m, "steel", [(x - .3, y + k * 1.5, z), (x + .3, y + k * 1.5, z)], [(x - .3, y + k * 1.5, z + .45), (x + .3, y + k * 1.5, z + .3)], .05, "white", 4)


def lathe_lying(m, r, long):
    with m.at(-long / 2, 0, 0, lean=90):
        lathe(m, "gelcoat", [(0, 0), (r * .85, .03), (r, .12), (r, long - .12), (r * .85, long - .03), (0, long)], seg=10, tint="white")


def gangway(m, x, y, z, long, side, tint="silver"):
    """The accommodation ladder, hoisted up and stowed on its edge along the rail."""
    with m.at(x, y, z):
        for e in (0, .8):
            bits.sticks(m, "duct", [(side * .2, -long / 2, .1 + e)], [(side * .2, long / 2, .1 + e)], .08, tint, 4)
        ys = np.arange(-long / 2 + .2, long / 2, .42)
        bits.sticks(m, "duct", [(side * .2, v, .1) for v in ys], [(side * .2, v, .9) for v in ys], .04, tint)
        for e in (-.42, .42):
            bits.sticks(m, "steel", [(0, e * long, -.1), (0, e * long, 2.)], [(0, e * long, 2.), (side * .8, e * long, 2.3)], .09, "white", 4)


def clutter(m, x0, y0, x1, y1, z, tint="white"):
    """What stands about on a ship's flat roofs: cooling units in a row, a hatch with its wheel, ventilators, and a run of pipes between them."""
    wide, deep = x1 - x0, y1 - y0
    for k in range(max(1, int(wide / 7))):
        with m.at(x0 + 1.6 + k * 2.7, y0 + deep * .45, z):
            rooftop.packaged(m, 2., min(1.2, deep * .6), 1.1, tint, None)
    x, y = x1 - 1.4, y0 + deep * .5
    box(m, "steel", (x - .5, y - .5, z), (x + .5, y + .5, z + .55), .02, 9., tint=tint)
    box(m, "steel", (x - .56, y - .56, z + .55), (x + .56, y + .56, z + .63), .02, 9., tint="#8d8a82")
    for _ in range(3 * (wide > 7)):
        bits.mushroom(m, m.rnd(x0 + wide * .55, x1 - 2.6), m.rnd(y0 + .4, y1 - .4), z, m.rnd(.18, .34), m.rnd(.6, 1.2), tint)
    line = [(x0 + .3, y0 + .1, z + h) for h in (.16, .32)]
    bits.sticks(m, "steel", line, [(x1 - .3, y, h) for _, y, h in line], .05, tint, 5)
    bits.sticks(m, "steel", [(v, y0 + .1, z) for v in np.arange(x0 + .5, x1, 2.)], [(v, y0 + .1, z + .4) for v in np.arange(x0 + .5, x1, 2.)], .04, tint, 4)
