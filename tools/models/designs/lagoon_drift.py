"""What La Concha is built and furnished with: trunks the sea has washed up, a shell as big as a boat, torches, swings for a bar, stumps to sit on, a dugout full
of ice, logs that hold the sand, floats in a net."""
import math

import numpy as np

from parts import fittings, signs  # noqa: F401  signs brings the stuffs of neon tubes, which burn on the torches
from shop import letters
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from . import lagoon_roofs as tops
from .lagoon_club import D, FLOOR, W

PALE, CANE = "#f4ecdf", "#b79a63"                              # wood bleached by the sun; bamboo


def driftwood(m, a, b, r=.13, crook=.14, forks=1, tint=PALE, seg=8):
    """A bleached trunk from a to b, bent and knotted, thinner towards b, with the stubs of its branches. 110 triangles and 40 for each stub."""
    a, b = np.array(a, float), np.array(b, float)
    long, way = math.dist(a, b), unit(b - a)
    side = unit(np.cross(way, (.3, .9, .2)))
    t = np.linspace(0, 1, 7)
    off = np.sin(t * math.pi)[:, None] * m.dice.uniform(-crook, crook, 2) + np.sin(t * 2 * math.pi)[:, None] * m.dice.uniform(-crook, crook, 2) * .7
    line = a + (b - a) * t[:, None] + side * off[:, :1] + np.cross(way, side) * off[:, 1:]
    thick = r * np.interp(t, (0, .1, 1), (1.35, 1.08, .8)) * m.dice.uniform(.88, 1.12, 7)
    tube(m, "bare", line, thick, seg, tint=tint, vary=.08)
    for _ in range(forks):
        k, turn = m.rnd(.45, .85), m.rnd(0, 2 * math.pi)
        root = a + (b - a) * k + side * np.interp(k, t, off[:, 0]) + np.cross(way, side) * np.interp(k, t, off[:, 1])
        out = unit(side * math.cos(turn) + np.cross(way, side) * math.sin(turn) + way * m.rnd(.4, 1.1))
        reach = long * m.rnd(.08, .16)
        tube(m, "bare", [root, root + out * reach * .55, root + out * reach + way * reach * .3], np.array([r * .62, r * .45, r * .25]), 6, tint=tint, vary=.08)


def _rounded(points):
    """A soft line through points, with one more between every two."""
    p = np.array(points)
    q = np.concatenate([p[:1] * 2 - p[1:2], p, p[-1:] * 2 - p[-2:-1]])
    out = np.empty((len(p) * 2 - 1, 2))
    out[::2], out[1::2] = p, (9 * (q[1:-2] + q[2:-1]) - q[:-3] - q[3:]) / 16
    return out


# the line down a whorl from the seam to the far end, and the line of the lip, as (distance from the axis, distance from the point), the shoulder being 1 wide
WHORL = _rounded([(.44, .84), (.78, .98), (1., 1.18), (.98, 1.42), (.86, 1.78), (.64, 2.28), (.4, 2.72), (.22, 3.06), (.12, 3.36)])
LIP = _rounded([(.2, .62), (1.02, .24), (1.68, .1), (2.16, .42), (2.32, 1.1), (2.12, 1.85), (1.6, 2.5), (.9, 2.98), (.2, 3.4)])


def _whorl(a, rows):
    """Points of the shell at the turns a (0 is the lip, -2 pi a whole turn earlier) for the given rows of its line."""
    grow = 1.85 ** (a / (2 * math.pi))
    line = np.broadcast_to(WHORL, (len(a), 17, 2)).copy()
    out = np.clip(a / math.radians(95) + 1, 0, 1)[:, None, None] ** 1.9
    line[:, 1:8, 0] *= 1 + np.array([.04, .12, .28, .36, .28, .12, .04]) * np.maximum(0, np.cos(a[:, None] * 6)) ** 2 * (1 - out[..., 0])
    line = line * grow[:, None, None] * (1 - out) + LIP * (1 + .03 * np.sin(np.arange(17) * 1.2)[:, None]) * out
    return np.stack([line[..., 1] - 1.6, -line[..., 0] * np.sin(a)[:, None], line[..., 0] * np.cos(a)[:, None]], -1)[:, rows]


def conch(m, long=1.8, shell="#f6dfb8", bands="#c0743f", lip="#ffa79b", deep="#ea5478"):
    """A queen conch lying along x, its point to -x, its pink mouth open to -y and the lip standing up like a wing. It rests on z = 0. 1,900 triangles."""
    k, turn = long / 3.4, 2 * math.pi
    last, old = np.linspace(-turn, 0, 25), -turn * np.concatenate([np.linspace(4.5, 3, 11), np.linspace(3, 2, 13)[1:], np.linspace(2, 1, 25)[1:]])
    with m.at(0, 0, .86 * k, size=k):
        for a, rows in ((last, np.arange(17)), (old, np.arange(0, 9, 2))):
            band = .5 + .5 * np.sin(rows * 1.05 + 1.3 * np.sin(a[:, None] * 3))
            tone = light(shell) + (light(bands) - light(shell)) * (.08 + .7 * band ** 2)[..., None]
            glaze = np.clip(1 - (a + turn) / 2.2, 0, 1)[:, None, None] ** .5 * (a is last)
            m.grid("gloss", _whorl(a, rows)[::-1], tint=(tone + (light(lip) - tone) * glaze)[::-1].reshape(-1, 3))
        a = last[-17:]
        skin, out = _whorl(a, np.arange(17)), np.clip(1 + a / 2.1, 0, 1)[:, None, None]
        inner = skin - unit(np.cross(np.gradient(skin, axis=0), np.gradient(skin, axis=1))) * .07
        tone = np.broadcast_to(light(deep) + (light(lip) - light(deep)) * out ** .8, (17, 17, 3))
        m.grid("gloss", inner, tint=tone.reshape(-1, 3))
        tube(m, "gloss", (inner[-1] + skin[-1]) / 2, .06, 6, tint="#ffd9cc"), tube(m, "gloss", ((inner + skin) / 2)[:, -1], .055, 5, tint=lip)


def torch(m, x, y, high=2.2, z=FLOOR, lights=True):
    """A torch on a bamboo pole with a plaited collar. It burns; lights says whether it is also one of the lamps that light the place after dark. 120 triangles."""
    with m.at(x, y, z, lean=m.rnd(-2, 2), tip=m.rnd(-2, 2)):
        rod(m, "varnish", (0, 0, -.3), (0, 0, high - .1), .022, 7, end="none", tint=CANE)
        lathe(m, "wicker", [(.02, high - .34), (.075, high - .02), (.085, high), (.05, high - .01)], seg=8, limit=60, tint="#d6b483")
        lathe(m, "iron", [(.05, high - .03), (.05, high + .05), (.018, high + .06)], seg=8, limit=50, tint="gold")
        lathe(m, "neon_orange" if lights else "led", [(.0, high + .05), (.036, high + .1), (.024, high + .2), (0, high + .3)], seg=6, limit=80, tint=None if lights else "orange")


def palm_umbrella(m, x, y, z, r=1.45, high=2.92):
    """Palm leaf on six ribs round a trunk, with a knot of rope at its tip, high enough to walk under. 620 triangles."""
    ring = lambda far, up: np.column_stack([np.resize(circle(far, 14), (15, 2)), np.full(15, up)])
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        rod(m, "bare", (0, 0, -.3), (m.rnd(-.04, .04), 0, high - .05), .06, 8, taper=.8, tint=PALE, vary=.1)
        tops.courses(m, ring(r, high - 1.), ring(.05, high), step=.25, hang=.42, frame=0)
        tops.courses(m, ring(.4, high - .2), ring(.035, high + .1), step=.17, hang=.3, eave=1, frame=0, lining=False)
        for a, b in circle(r * .93, 6):
            rod(m, "bare", (a * .06, b * .06, high - .12), (a, b, high - 1.02), .018, 5, tint=CANE), rod(m, "bare", (0, 0, high - 1.05), (a * .55, b * .55, high - .62), .015, 5, tint=CANE)
        lathe(m, "thatch", [(.05, 0), (.045, .15), (.085, .27), (.05, .33), (0, .34)], 0, 0, high, 7, limit=70, tint=(.8, .8, .8))
        lathe(m, "rope", [(.052, .1), (.072, .115), (.072, .15), (.05, .165)], 0, 0, high, 7, limit=70)


def swing(m, x, y, top, seat=.74, tint=PALE):
    """A plank on two ropes from a beam, to sit at a bar on. 150 triangles."""
    z = FLOOR + seat + m.rnd(-.015, .015)
    beam(m, "bare", (x - .29, y, z), (x + .29, y, z), .26, .045, bevel=.006, tint=tint, vary=.1)
    for s in (-1, 1):
        for d in (-.09, .09):
            rod(m, "rope", (x + s * .24, y + d, z + .02), (x + s * .24, y, z + .62), .011, 4, end="none", tint="cream")
            lathe(m, "rope", [(.0, -.05), (.024, -.03), (.02, 0)], x + s * .24, y + d, z - .02, 5, limit=90, tint="cream")
        rod(m, "rope", (x + s * .24, y, z + .6), (x + s * .24, y, top), .015, 5, end="none", tint="cream")
        lathe(m, "rope", [(.016, -.05), (.032, 0), (.016, .05)], x + s * .24, y, z + .62, 6, limit=80, tint="cream")


def stump(m, x, y, r=.19, h=.44, tint=PALE):
    """A piece of trunk to sit on. 40 triangles."""
    tube(m, "bare", [(x, y, FLOOR - .02), (x + .01, y, FLOOR + h * .5), (x, y, FLOOR + h)], r * m.dice.uniform(.92, 1.1, 3), 9, tint=tint, vary=.14)


def slab(m, x, y, r=.44, h=.72):
    """A table: a slice of a big trunk on a small one. 110 triangles."""
    a = np.linspace(0, 2 * math.pi, 13)[:-1]
    edge = np.column_stack([np.cos(a), np.sin(a)]) * (r * m.dice.uniform(.9, 1.08, 12))[:, None]
    with m.at(x, y, FLOOR + h, tip=-90):
        plate(m, "bare", edge, .06, y=-.06, tint="#d9b07c")
    tube(m, "bare", [(x, y, FLOOR), (x, y, FLOOR + h * .5), (x, y, FLOOR + h - .005)], np.array([.19, .13, .17]), 8, tint=PALE)


def dugout(m, x, y, z, turn=0., long=3.3, tint="#8fc7bd", inside="#cdb58c", bottles=16):
    """An old canoe cut from one trunk, on two logs, full of ice and bottles. 1,100 triangles."""
    s, a = np.linspace(-1, 1, 13), np.linspace(-math.pi / 2, math.pi / 2, 9)
    half, sheer = .31 * (1 - np.abs(s) ** 3.2) + .012, .12 * np.abs(s) ** 2.5
    skin = lambda k, rise: np.stack([np.stack([np.full(9, t * long / 2 * k), w * k * np.sin(a), .5 + h - (.5 - rise + h * .6) * np.cos(a) ** .7 * 1.], -1) for t, w, h in zip(s, half, sheer)])
    with m.at(x, y, z, turn):
        m.grid("paint", skin(1., .12), tint=tint), m.grid("bare", skin(.965, .2)[:, ::-1], tint=inside)
        for side in (0, -1):
            tube(m, "bare", skin(.985, .1)[:, side] + (0, 0, .005), .018, 5, tint=inside)
        for c in (-.5, .5):
            rod(m, "bare", (c * long, 0, .14), (c * long * 1.01, 0, .66), .026, 6, tint=inside)
        for c in (-.9, .9):
            tube(m, "bare", [(c, -.42, .07), (c + .03, 0, .08), (c, .42, .07)], .09, 7, tint=PALE)
        u, v = np.meshgrid(np.linspace(-.78, .78, 14), np.linspace(-1, 1, 6))
        wide = .25 * (1 - np.abs(u) ** 3.2)
        ice = np.stack([u * long / 2, v * wide, .43 + m.dice.uniform(-.03, .03, u.shape)], -1)
        cubes = np.stack([ice[:-1, :-1], ice[:-1, 1:], ice[1:, 1:], ice[1:, :-1]], 2).reshape(-1, 4, 3)
        m.quads("gloss", cubes, tint="#dff0f6", vary=.1)
        for k in range(bottles):
            c, e = m.rnd(-.7, .7), m.rnd(-.7, .7)
            with m.at(c * long / 2, e * .2, .36, turn=m.rnd(0, 360), tip=m.rnd(-30, 30)):
                lathe(m, "plastic", [(.03, 0), (.03, .14), (.012, .2), (.012, .27), (0, .27)], seg=6, limit=70, tint=m.pick(("#5a3413", "#2f5a38", "#6b4119", "#c9d6d2")), vary=.1)


def logs(m, r=.15, gap=3.1):
    """The edge of a terrace of sand: two logs one on the other all round, held by stakes. 2,600 triangles."""
    ring = [(W, D), (-W, D), (-W, -D), (W, -D)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        p, q = np.array([*p, 0.]), np.array([*q, 0.])
        way, n = unit(q - p), round(math.dist(p, q) / gap)
        out = np.array([way[1], -way[0], 0])
        for j, z in enumerate((FLOOR - .1, FLOOR - .1 - r * 1.85)):
            stops = [p + (q - p) * min(max((k + .5 * (j % 2) * (0 < k < n)) / n, 0), 1) for k in range(n + 1)]
            for a, b in zip(stops, stops[1:]):
                tube(m, "bare", [a + (0, 0, z), (a + b) / 2 + (0, 0, z + m.rnd(-.02, .02)), b + (0, 0, z)] - out * (.06 - .03 * j), r * m.dice.uniform(.9, 1.1, 3), 8, tint=PALE, vary=.14)
        for k in range(1, n):
            a = p + (q - p) * k / n + out * (r + .02)
            rod(m, "bare", a - (0, 0, 1.), a + (0, 0, FLOOR + m.rnd(.05, .2)), .065, 7, tint=PALE, vary=.1)


def pendant(m, x, y, z, top, r=.24, tint="#e6c58f"):
    """A lamp under a basket. 110 triangles."""
    rod(m, "rope", (x, y, z + .2), (x, y, top), .008, 4, end="none", tint="tan")
    lathe(m, "wicker", [(.02, .24), (.046, .232), (r * .8 - .006, .116), (r - .006, 0), (r, 0), (r * .8, .12), (.05, .24), (.02, .25)], x, y, z, 11, limit=60, tint=tint)
    lathe(m, "lamp", [(0, .0), (.055, .035), (.06, .07), (.02, .13)], x, y, z, 8, limit=80)


def float_(m, x, y, z, r=.13, tint="aqua"):
    """A glass float in its net. 110 triangles."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 6)
    lathe(m, "gloss", [(r * math.cos(t) + 1e-3, r * math.sin(t)) for t in a], x, y, z, 9, limit=90, tint=tint)
    for turn in (0, 90):
        fittings.hoop(m, (x, y, z), (math.cos(math.radians(turn)), math.sin(math.radians(turn)), 0), r + .004, .006, "rope", 10, "cream")


def shells(m, x, y, top, long=.9, n=5):
    """A string with shells on it that clicks in the wind. 80 triangles."""
    rod(m, "rope", (x, y, top), (x, y, top - long), .004, 4, end="none", tint="cream")
    for k in range(n):
        with m.at(x, y, top - long * (k + .7) / n, turn=m.rnd(0, 360), tip=m.rnd(-20, 20)):
            r = m.rnd(.03, .055)
            fan = [(0, -r)] + [(r * math.cos(t), r * .8 * math.sin(t)) for t in np.linspace(-.5, math.pi + .5, 6)]
            plate(m, "gloss", fan, .012, y=-.006, tint=m.pick(("white", "#f4c9b4", "#efe0c4", "#d9a58a")))


def hung_net(m, a, b, drop=1.1, sag=.35, tint="#9aa88a", floats=("aqua", "green", "sky"), n=9):
    """A fishing net swagged from a to b, its lower edge hanging, glass floats caught in it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u, v = np.meshgrid(np.linspace(0, 1, 13), np.linspace(0, 1, 5))
    p = a + (b - a) * u[..., None] - np.array([0, 0, 1.]) * (sag * np.sin(u * math.pi) * (.45 + .55 * v) + drop * v * (.55 + .45 * np.cos(u * math.pi * 4) ** 2))[..., None]
    p = p + unit(np.cross(b - a, (0, 0, 1.))) * (.09 * np.sin(u * 17 + v * 4) * v)[..., None]
    m.grid("net", p, uv=np.stack([u * math.dist(a, b), v * drop], -1) * 1.1, tint=tint)
    for k in range(n):
        q = p[m.pick((1, 2, 3)), m.pick(range(1, 12))]
        float_(m, *(q - (0, 0, .05)), m.rnd(.08, .14), m.pick(floats))


def guitar(m, x, y, z, turn=0., tint="#cf7d2e"):
    """A guitar leaning back, its strings to -y: two rounded bouts and a waist, a dark bridge, a rose round the hole. 230 triangles."""
    up = np.array([0, .03, .1, .22, .36, .5, .6, .7, .8, .9, .97, 1.])
    wide = np.array([.07, .125, .17, .188, .17, .135, .125, .132, .143, .13, .09, .05])
    body = np.concatenate([np.column_stack([wide, up * .47]), np.column_stack([-wide, up * .47])[::-1]])
    ring = lambda r, n: np.column_stack([r * np.cos(np.arange(n) * 2 * math.pi / n), .29 + r * np.sin(np.arange(n) * 2 * math.pi / n)])
    with m.at(x, y, z, turn, tip=-14):
        plate(m, "gloss", body, .095, y=0, back=True, tint=tint)
        letters.flat(m, "paint", [("#5a3a26", [[ring(.062, 14)]]), ("black", [[ring(.045, 12)]])], -.0035)
        for a, b, wide_, deep in (((0, -.01, .36), (0, -.01, .94), .046, .026), ((0, .0, .93), (0, .03, 1.1), .07, .016)):
            beam(m, "varnish", a, b, wide_, deep, up=(0, -1, 0), bevel=0, tint="#5a3a26")
        box(m, "varnish", (-.06, -.012, .115), (.06, 0, .135), bevel=0, hide="f", tint="#5a3a26")
        for k in (-1, 0, 1):
            rod(m, "iron", (k * .014, -.014, .125), (k * .012, -.026, .95), .0012, 3, end="none", tint="silver")


def beads(m, w=1., h=2.1, paints=("#f08f86", "cream", "#3fa79c", "mustard"), y=.03):
    """Strings of beads in a doorway, in a wall's frame, knotted up a little in the middle. 300 triangles."""
    for k, x in enumerate(np.linspace(-w / 2 + .03, w / 2 - .03, 15)):
        pull = -.55 * x * math.exp(-(x / .3) ** 2)
        line = np.array([(x, y, h), (x + pull * .6, y + m.rnd(-.02, .02), h * .55), (x + pull * .9, y + m.rnd(-.03, .03), h * m.rnd(.04, .09))])
        for j, (a, b) in enumerate(zip(line, line[1:])):
            rod(m, "plastic", a, b, .011, 4, end="none", tint=paints[(k + j) % len(paints)])
