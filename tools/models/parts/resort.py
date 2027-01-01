"""What a hotel, a beach club or a yacht puts out for its guests: tents with curtains, day beds, egg chairs, baths, wine on ice, rolled towels, torches, luggage,
a kitchen in the garden.

Things stand at x, y, z with their front to +y. towel_pegs and slat_screen belong on a wall, in its own frame (m.along): x along, z up, outside is -y. Sunbeds, sofas
and tables are in furniture_light, umbrellas that stand open in furniture, what floats and slides in beach, the bar and its music in barroom.
"""
import math

import numpy as np

from shop.colour import shade
from shop.outline import creased
from shop.solids import beam, box, extrude, lathe, rod, tube

from . import cloth, marine, market
from .lamps import glow
from .modern import bars

CANE, OIL = "#d9b98a", "#a8713c"


# tents --------------------------------------------------------------------------------------------------------

def cabana(m, x=0., y=0., z=0., turn=0., tints=("pink", "white"), wide=2.3, deep=2.6, high=2.35, tied=(.5, .5, .5, .5), flag="yellow", frame="white", n=6, plain=False):
    """A tent for two on four posts: a striped top that swings up to a point, a scalloped edge, a curtain at each corner tied back at the share tied of its height, 0 to
    hang free, None for no curtain: left and right in front, then behind. 1,500 triangles, plain 830."""
    a, b, n = wide / 2, deep / 2, 4 if plain else n
    corners = np.array([(-a, b), (a, b), (a, -b), (-a, -b)])[::-1]
    with m.at(x, y, z, turn):
        for c in corners:
            rod(m, "gloss", (*c * .97, 0), (*c * .97, high), .032, 6, end="none", tint=frame)
        for p, q in zip(corners, np.roll(corners, -1, 0)):
            _side(m, p * 1.04, q * 1.04, high, tints, n, 2 if plain else 4)
        lathe(m, "gloss", [(0, high + .78), (.05, high + .78), (.06, high + .84), (.018, high + .9), (.018, high + 1.22), (0, high + 1.23)], seg=6, limit=50, tint=frame)
        if flag:
            wave = np.array([[(0, 0, high + .98), (.18, .03, high + 1.02), (.34, 0, high + 1.07)], [(0, 0, high + 1.2), (.18, .03, high + 1.15), (.34, 0, high + 1.09)]])
            m.grid("canvas", wave, tint=flag), m.grid("canvas", wave[:, ::-1], tint=flag)
        for c, tie, k in zip(corners[[3, 2, 1, 0]], tied, range(4)):
            _curtain(m, c, tie, high, tints[k % len(tints)], flag or frame, plain)


def _curtain(m, c, tie, high, tint, cord, plain):
    """A tent's curtain at one of its corners, drawn towards the post."""
    if tie is None:
        return
    (sx, sy), rows, tie = np.sign(c), 5 if plain else 8, min(tie, .9)
    with m.at(c[0] * .97 - sx * .2, c[1] * .95, 0, turn=180 if sy > 0 else 0):
        cloth.drape(m, .4, high - .04, .8 if plain else .95, tie, int(-sx * sy), "plain", tint, cord, rows=rows, plain=True)


def _side(m, p, q, z, tints, n, scallop):
    """One side of a tent's top from corner p to q, clockwise from above, seen from above and from below, and the flaps along its edge."""
    edge = p + (q - p) * np.linspace(0, 1, n + 1)[:, None]
    rows = [np.column_stack([edge * r, np.full(n + 1, z + h)]) for r, h in ((1, 0), (.55, .24), (.22, .56), (.02, .86))]
    for k in range(n):
        strip, tint = [r[k:k + 2] for r in rows], tints[k % len(tints)]
        m.grid("canvas", strip, tint=tint), m.grid("canvas", [s[::-1] - (0, 0, .012) for s in strip], tint=tint)
        u = np.linspace(0, 1, scallop + 1)[:, None]
        top = rows[0][k] + (rows[0][k + 1] - rows[0][k]) * u
        low = top - np.column_stack([0 * u, 0 * u, .14 + .1 * np.sin(u * math.pi)])
        m.grid("canvas", [low, top], tint=tint), m.grid("canvas", [low[::-1], top[::-1]], tint=tint)


def canopy(m, x=0., y=0., z=0., turn=0., wide=5., deep=5., low=2.3, peak=3.9, tint="sky", hem=.2, pole="white", middle=True):
    """A large cloth drawn up to a point and out to four corner poles, hollow in between, with a straight valance: over a dance floor, a market, a wedding. 400 triangles.
    middle=False leaves out the pole under its point, for one that hangs from a tree or a mast."""
    c, s = np.array([(-wide / 2, -deep / 2), (wide / 2, -deep / 2), (wide / 2, deep / 2), (-wide / 2, deep / 2)]), np.linspace(0, 1, 5)[:-1, None]
    edge = np.concatenate([p + (q - p) * s for p, q in zip(c, np.roll(c, -1, 0))] + [c[:1]])
    bow, t = np.append(np.tile(1 - (2 * s[:, 0] - 1) ** 2, 4), 0.), np.array([.02, .1, .24, .44, .7, 1.])[:, None]
    flat = edge * (t * (1 - .07 * bow * t))[..., None]
    high = low + (peak - low) * (1 - t) ** 1.4 - .07 * bow * np.sin(math.pi * t) + .05 * bow * t ** 3
    net = np.concatenate([flat, high[..., None]], -1)
    with m.at(x, y, z, turn):
        cloth.sheet(m, net, "plain", tint, fold=.06), cloth.sheet(m, np.stack([net[-1] * (1.004, 1.004, 1), net[-1] * (1.004, 1.004, 1) - (0, 0, hem)]), "plain", tint, fold=.05)
        for u, v in c * .985:
            rod(m, "steel", (u, v, -.3), (u, v, low + .05), .036, 8, tint=pole)
        if middle:
            rod(m, "steel", (0, 0, -.3), (0, 0, peak - .03), .045, 8, tint=pole)
        lathe(m, "gloss", [(.04 * middle, -.04), (.15, -.04), (.13, .02), (.035, .07), (.05, .12), (0, .17)], 0, 0, peak - .02, 8, limit=60, tint=pole)


def furled(m, a=(0, 0, 0), b=(0, .35, 2.1), tints=("red", "white"), r=.075, pole="#d9c9a6"):
    """A beach umbrella furled round its pole, from its point at a to its tip at b, in two colours that wind up it: leant on a wall, stuck in a bucket. 100 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = float(np.linalg.norm(b - a))
    way = (b - a) / long
    side = np.cross(way, (0, 1., 0) if abs(way[1]) < .9 else (0, 0, 1.))
    side /= np.linalg.norm(side)
    other, turns = np.cross(way, side), np.linspace(0, 2 * np.pi, 9)
    for tint, pick in zip(tints, ((0, 1, 4, 5), (2, 3, 6, 7))):
        for k in pick:
            net = [[a + way * long * s + (side * np.cos(t + 2 * s) + other * np.sin(t + 2 * s)) * r * f * (1 + .16 * (j % 2)) for j, t in enumerate(turns[k:k + 2], k)]
                   for s, f in ((.3, .12), (.305, .9), (.36, 1.), (.62, .8), (.9, .3), (.93, .12))]
            m.grid("canvas", np.array(net), tint=tint)
    rod(m, "varnish", a, b, .014, 5, tint=pole)


# to sit and lie on ----------------------------------------------------------------------------------------------

def daybed(m, x=0., y=0., z=0., turn=0., w=1.9, d=1.6, high=.3, stuff="varnish", tint=OIL, pad="white", cushions=("orange", "white", "charcoal"), what="plain"):
    """A low platform with a thick mattress and cushions along its back. 210 triangles and 64 a cushion."""
    with m.at(x, y, z, turn):
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(m, stuff, (sx * (w / 2 - .12) - .05, sy * (d / 2 - .12) - .05, 0), (sx * (w / 2 - .12) + .05, sy * (d / 2 - .12) + .05, high - .1), bevel=0, hide="tb", tint=tint)
        box(m, stuff, (-w / 2, -d / 2, high - .1), (w / 2, d / 2, high), bevel=.008, tint=tint)
        box(m, "canvas", (-w / 2 + .04, -d / 2 + .04, high + .002), (w / 2 - .04, d / 2 - .04, high + .17), bevel=.04, tint=pad)
        for k, paint in enumerate(cushions):
            each = w / len(cushions) * .96
            cloth.cushion(m, (k - (len(cushions) - 1) / 2) * each, -d / 2 + .24, high + .36, each, .46, .17, what, paint, turn=m.rnd(-6, 6), tip=-62, plain=True)


def egg_chair(m, x=0., y=0., z=0., turn=0., top=2.6, tint=CANE, pad="orange", stand=None):
    """A woven chair like half an egg, its seat .45 over z. It hangs on a chain from top, or from a bent pipe on a round foot when stand is the pipe's paint.
    690 triangles, on its stand 810."""
    with m.at(x, y, z, turn):
        _egg(m, tint)
        for s in (-1, 1):
            rod(m, "chrome", (s * .244, 0, 1.53), (0, 0, 1.86), .007, 4, end="none", tint="silver")
        rod(m, "chrome", (0, 0, 1.84), (0, 0, 2.02 if stand else top - z), .009, 5, tint="silver")
        cloth.cushion(m, 0, .03, .52, .68, .6, .2, tint=pad, soft=.8, plain=True), cloth.cushion(m, 0, -.22, .86, .6, .5, .16, tint=pad, tip=-68, plain=True)
        if stand:
            tube(m, "gloss", [(0, -.5, .02), (0, -.74, .5), (0, -.72, 1.3), (0, -.45, 1.86), (0, 0, 2.02), (0, .06, 2.0)], .03, 6, tint=stand)
            lathe(m, "gloss", [(0, 0), (.56, 0), (.56, .018), (0, .03)], seg=14, limit=60, tint=stand)


def _egg(m, tint):
    """The woven shell of an egg chair in two skins: closed all round up to the seat, open to +y above it, its edges bound with cane."""
    shape = [(.06 * (t > -85) + .47 * max(0., math.cos(math.radians(t))) ** .8 * (1 - .0044 * max(t, 0)), .98 + .62 * math.sin(math.radians(t))) for t in (-90, -66, -40, -15, 12, 38, 62)]
    ring = lambda q, b: (shape[q][0] * .99 * math.cos(b), shape[q][0] * .99 * math.sin(b), shape[q][1])
    for near, way in ((1, 1), (.975, -1)):
        lathe(m, "wicker", [(r * near, h + .012 * (near < 1)) for r, h in shape[:3][::way]], seg=17, limit=80, first=142, tint=tint)
        lathe(m, "wicker", [(r * near, h) for r, h in shape[2:][::way]], seg=12, limit=80, first=142, sweep=256, tint=tint)
    for b in (38, 142):
        tube(m, "wicker", [ring(q, math.radians(b)) for q in range(2, 7)], .016, 5, tint=tint)
    for q, a, b, n in ((6, 142, 398, 9), (2, 38, 142, 6)):
        tube(m, "wicker", [ring(q, t) for t in np.radians(np.linspace(a, b, n))], .015, 5, tint=tint)


def wicker_chair(m, x=0., y=0., z=0., turn=0., tint="#efe9db", pad="navy", pillow="white", high=.3):
    """A round armchair of cane, a cushion to sit on and one for the back. high is how far its back rises over the arms: .3 a club's, .8 a peacock's. 400 triangles."""
    a = np.radians(np.linspace(-128, 128, 11))
    top = .6 + high * np.clip(np.cos(a * .9), 0, 1) ** 1.3
    flare = .07 * np.clip(top - .7, 0, None)
    at = lambda r, h: np.stack([(r + flare * (h is top)) * np.sin(a), -(r + flare * (h is top)) * np.cos(a), np.broadcast_to(h, a.shape)], -1)
    with m.at(x, y, z, turn):
        lathe(m, "wicker", [(.27, 0), (.3, .07), (.325, .38), (.3, .4), (0, .4)], seg=12, limit=50, tint=tint)
        m.grid("wicker", np.array([at(.325, .38), at(.345, .5), at(.385, top)]), tint=tint), m.grid("wicker", np.array([at(.3, .39)[::-1], at(.35, top)[::-1]]), tint=tint)
        for k in (0, -1):                                                                                                                 # the ends of the arms
            shape = [at(r, h)[k] for r, h in ((.345, .5), (.325, .38), (.3, .39), (.35, top), (.385, top))]
            shape = shape if k else shape[::-1]
            n = np.cross(shape[1] - shape[0], shape[2] - shape[0])
            m.put("wicker", shape, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], np.repeat([n / np.linalg.norm(n)], 5, 0), tint=tint)
        tube(m, "wicker", at(.367, top) + (0, 0, .008), .024, 5, tint=tint)
        lathe(m, "canvas", [(.27, .4), (.3, .43), (.285, .48), (.2, .505), (0, .51)], seg=12, limit=80, tint=pad)
        if pillow:
            cloth.cushion(m, 0, -.19, .68, .4, .36, .12, tint=pillow, tip=-74, plain=True)


def bar_swing(m, x=0., y=0., z=0., turn=0., top=2.6, seat=.74, tint="#c9b28c", rope="cream"):
    """A plank on two ropes from a beam at top, to sit at a bar on. 190 triangles."""
    with m.at(x, y, z + seat + m.rnd(-.015, .015), turn):
        beam(m, "bare", (-.29, 0, 0), (.29, 0, 0), .26, .045, bevel=.006, tint=tint, vary=.1)
        for s in (-.24, .24):
            for d in (-.09, .09):
                rod(m, "rope", (s, d, .02), (s, 0, .62), .011, 4, end="none", tint=rope), lathe(m, "rope", [(0, -.07), (.024, -.05), (.02, -.02)], s, d, 0, 5, limit=90, tint=rope)
            rod(m, "rope", (s, 0, .6), (s, 0, top - z - seat), .015, 5, end="none", tint=rope), lathe(m, "rope", [(.016, -.05), (.032, 0), (.016, .05)], s, 0, .62, 6, limit=80, tint=rope)


# the bath and the bar trolley --------------------------------------------------------------------------------------

def bathtub(m, x=0., y=0., z=0., turn=0., long=1.75, wide=.82, high=.58, tint="white", inside=None, feet=None, water=None, tap=True):
    """A bath that stands free, lying along x, its rim rolled, a pipe with a tap at its side. feet: paint of four claws it stands on; water: how full, 0 to 1.
    420 triangles, feet 120 more."""
    up, a = .13 * bool(feet), np.linspace(0, 2 * math.pi, 19)
    ring = lambda r, h: np.column_stack([r * long / 2 * np.cos(a), r * wide / 2 * np.sin(a), np.full(len(a), h + up)])
    with m.at(x, y, z, turn):
        for rows, paint in ((((.0, .004), (.72, .004), (.84, .06), (.95, .3), (1., high - .03), (1.02, high), (.97, high + .008)), tint),
                            (((.97, high + .008), (.9, high - .05), (.8, .2), (.66, .1), (0, .09)), inside or "white")):
            m.grid("gelcoat", [ring(r, h) for r, h in rows], tint=paint)
        if water:
            m.grid("water", [ring(r, .12 + water * (high - .2)) for r in (.72 + .17 * water, 0)], tint="#bfe0e2")
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)) if feet else ():
            tube(m, "brass", [(sx * long * .33, sy * wide * .26, .17), (sx * long * .37, sy * wide * .34, .1), (sx * long * .37, sy * wide * .33, .02)], np.array([.03, .024, .032]), 5, tint=feet)
        if tap:
            tube(m, "chrome", [(0, -wide * .62, 0), (0, -wide * .62, high + up + .24), (0, -wide * .6, high + up + .3), (0, -wide * .34, high + up + .3), (0, -wide * .32, high + up + .24)], .014, 5, tint="silver")
            rod(m, "chrome", (-.07, -wide * .62, high + up + .1), (.07, -wide * .62, high + up + .1), .012, 5, tint="silver")


def wine_cooler(m, x=0., y=0., z=0., turn=0., glasses=2, tint="silver", stand=False):
    """A bottle on ice and glasses beside it, or the bucket alone on a stand as high as a table. 360 triangles, on the stand 300."""
    up = .6 * stand
    with m.at(x, y, z, turn):
        if stand:
            lathe(m, "chrome", [(.14, 0), (.14, .012), (.016, .03), (.016, .57), (.07, up)], seg=8, limit=50, tint=tint)
        with m.at(0, 0, up):
            lathe(m, "chrome", [(0, .001), (.075, .001), (.08, .01), (.105, .19), (.112, .2)], seg=12, limit=50, tint=tint), lathe(m, "chrome", [(.112, .2), (.1, .195), (.094, .155)], seg=12, limit=50, tint=tint)
            lathe(m, "plastic", [(.096, .165), (.05, .172), (0, .166)], seg=12, limit=20, tint="#d9e6ea")
            with m.at(.01, 0, .1, tip=12, lean=14):
                lathe(m, "plastic", [(.043, 0), (.043, .13), (.03, .18), (.015, .215)], seg=8, limit=60, tint="#24432c"), lathe(m, "brass", [(.016, .21), (.0165, .275), (0, .28)], seg=7, limit=60, tint="gold")
        for k in range(0 if stand else glasses):
            lathe(m, "smooth", [(.03, .001), (.006, .008), (.005, .09), (.026, .12), (.03, .19), (0, .17)], .2 + .1 * k, -.05 + .1 * (k % 2), 0, 7, limit=60, tint="#e9dfae")


def fruit_bowl(m, x=0., y=0., z=0., kind="lemon", n=7, r=.16, tint="white"):
    """A bowl with one kind of fruit in it: lemon, lime, orange, apple, passion, avocado, red or gold (both mangoes), or any paint. 360 triangles."""
    with m.at(x, y, z):
        lathe(m, "smooth", [(0, .001), (.06, .001), (.07, .015), (r, .1)], seg=14, limit=50, tint=tint), lathe(m, "smooth", [(r, .1), (r - .012, .1), (.07, .05), (0, .045)], seg=14, limit=50, tint=tint)
        market.fruit(m, [(r * .52 * math.cos(k * 1.047), r * .52 * math.sin(k * 1.047), .1, m.rnd(0, 360)) for k in range(n - 1)] + [(0, 0, .135, m.rnd(0, 360))], kind)


# towels and bags --------------------------------------------------------------------------------------------------

def towel_rolls(m, x=0., y=0., z=0., turn=0., n=6, wide=.5, tints=("white",), long=.3, r=.062, plain=False):
    """Towels rolled up and piled like logs, their ends to +y, as many in a row as wide can carry. 84 triangles each, plain 24."""
    left, row, across = n, 0, max(1, int(wide / (2 * r) + .01))
    with m.at(x, y, z, turn):
        while left > 0 and row < across:
            for k in range(min(left, across - row)):
                at = ((k - (across - row - 1) / 2) * 2 * r, r + row * 1.72 * r)
                a, b, paint = (at[0], -long / 2 + m.rnd(-.01, .01), at[1]), (at[0], long / 2 + m.rnd(-.01, .01), at[1]), m.pick(tints)
                rod(m, "canvas", a, b, r * .97, 7, tint=paint, vary=.06) if plain else _rolled(m, a, b, r, paint)
            left, row = left - (across - row), row + 1


def _rolled(m, a, b, r, paint):
    """A towel rolled up from a to b, which lie along y: where it ends there is a step, and a shadow winds in to the middle of either end."""
    way, wind = m.rnd(0, 2 * math.pi), np.linspace(0, 2 * math.pi, 11)
    with m.at(a[0], 0, a[2], lean=math.degrees(way)):
        edge = np.stack([np.cos(wind), np.sin(wind)], -1) * r * np.linspace(.86, 1., 11)[:, None]
        extrude(m, "canvas", creased(edge, limit=60), (0, a[1], 0), (0, b[1], 0), (0, 0, 1), tint=paint, vary=.06)
        wind = np.linspace(.3, 3.1 * math.pi, 12)
        for s, y in ((1, b[1] + .0015), (-1, a[1] - .0015)):
            line = [np.stack([s * k * np.cos(wind), 0 * wind + y, k * np.sin(wind)], -1) for k in (r * (.1 + .067 * wind), r * (.1 + .067 * wind) + .0035)]
            m.grid("canvas", line, np.full((2, 12, 3), (0, s, 0.)), tint=shade(paint, .3))


def towel_pegs(m, x=0., z=1.6, y=0., towels=("white", "aqua", None), gap=.24, tint="white", peg="varnish"):
    """A board with pegs on a wall, a towel hung up by its middle on each, None for a bare one. 80 triangles a towel."""
    n = len(towels)
    with m.at(x, y, z):
        beam(m, "gloss", (-gap * (n + .2) / 2, -.012, 0), (gap * (n + .2) / 2, -.012, 0), .09, .024, up=(0, -1, 0), bevel=.005, hide="b", tint=tint)
        for k, paint in enumerate(towels):
            u = (k - (n - 1) / 2) * gap
            rod(m, peg, (u, -.02, -.005), (u, -.1, .025), .011, 5)
            if paint:
                _hung(m, u, paint)


def _hung(m, x, tint):
    """A towel that hangs from one point, its folds opening downwards."""
    a = np.linspace(-.1, math.pi + .1, 9)
    fold = 1 + .3 * np.cos(np.arange(9) * math.pi) * np.linspace(0, 1, 5)[:, None]
    wide, deep, low = np.array([.012, .04, .07, .095, .11])[:, None], np.array([.01, .035, .05, .06, .062])[:, None], np.array([.035, .0, -.12, -.35, m.rnd(-.72, -.6)])[:, None]
    net = np.stack(np.broadcast_arrays(x + wide * fold * -np.cos(a), -.025 - deep * fold * np.sin(a).clip(0), low + .02 * np.sin(a * 5) * (low < -.5)), -1)
    m.grid("canvas", net[::-1], tint=tint)


def beach_bag(m, x=0., y=0., z=0., turn=0., tint="white", second="royal", towel="yellow"):
    """A striped bag standing open, a towel in it, its handles fallen to one side. 190 triangles."""
    a = np.linspace(0, 2 * math.pi, 11)
    ring = lambda w, d, h: np.column_stack([w * np.cos(a), d * np.sin(a), np.full(11, h)])
    with m.at(x, y, z, turn):
        rows = [ring(*r) for r in ((.17, .08, 0), (.2, .1, .1), (.21, .1, .2), (.22, .085, .3), (.225, .07, .34), (.2, .05, .3))]
        for k, (p, q) in enumerate(zip(rows, rows[1:])):
            m.grid("canvas", [p, q], tint=second if k % 2 else tint)
        m.grid("canvas", [ring(.2, .055, .29), ring(.14, .035, .345), ring(0, 0, .35)], tint=towel)
        for s in (-1, 1):
            tube(m, "canvas", [(-.1, s * .07, .33), (-.06, s * .15, .4), (.06, s * .15, .4), (.1, s * .07, .33)], .009, 4, end="none", tint="cream")


def suitcase(m, x=0., y=0., z=0., turn=0., w=.46, h=.66, d=.26, tint="teal", out=0.):
    """A hard case on four wheels, ribbed on both sides; out is how far its long handle is pulled up. 210 triangles."""
    top = .05 + h
    with m.at(x, y, z, turn):
        box(m, "plastic", (-w / 2, -d / 2, .05), (w / 2, d / 2, top), bevel=.03, tint=tint)
        for s in (-1, 1):
            at = [(k * w - .022, .1, k * w + .022, h) for k in (-.3, 0, .3)]
            with m.at(turn=90 - 90 * s):
                bars(m, "plastic", at, -d / 2 - .009, -d / 2 + .001, tint=tint)
        for sx, sy in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            rod(m, "rubber", (sx * (w / 2 - .06) - .014, sy * (d / 2 - .05), .028), (sx * (w / 2 - .06) + .014, sy * (d / 2 - .05), .028), .028, 6, tint="black")
        tube(m, "plastic", [(-.07, 0, top - .01), (-.06, 0, top + .03), (.06, 0, top + .03), (.07, 0, top - .01)], .011, 4, end="none", tint="charcoal")
        if out:
            tube(m, "chrome", [(-.1, .04 - d / 2, top - .01), (-.1, .04 - d / 2, top + out), (.1, .04 - d / 2, top + out), (.1, .04 - d / 2, top - .01)], .01, 4, end="none", tint="silver")


def hat_box(m, x=0., y=0., z=0., turn=0., r=.17, h=.16, tint="cream", lid="oxblood", ribbon="gold"):
    """A round box for a hat with a ribbon round it. 100 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "smooth", [(0, .001), (r, .001), (r, h * .7)], seg=12, limit=50, tint=tint), lathe(m, "smooth", [(r, h * .7), (r + .005, h * .7), (r + .005, h), (0, h)], seg=12, limit=50, tint=lid)
        if ribbon:
            far = r + .007
            line = [(-far, .003), (-far, h + .002), (far, h + .002), (far, .003)]
            band = [[(-.014, *p), (.014, *p), (.014, *q), (-.014, *q)] for p, q in zip(line, line[1:])]
            m.quads("smooth", band + [band[0][::-1], band[2][::-1]], tint=ribbon)


def luggage_cart(m, x=0., y=0., z=0., turn=0., cases=("teal", "oxblood", "#c9a46a"), tint="gold", carpet="oxblood", high=1.75, hats="cream"):
    """The trolley a hotel's porter pushes: a carpet on four wheels under two hoops of brass, up to three cases on it, a hat box on the first. 540 triangles and 190 a
    case."""
    with m.at(x, y, z, turn):
        box(m, "brass", (-.55, -.3, .17), (.55, .3, .215), bevel=.012, tint=tint), box(m, "canvas", (-.52, -.27, .215), (.52, .27, .226), bevel=0, hide="b", tint=carpet)
        for s in (-1, 1):
            for d in (-.22, .22):
                rod(m, "rubber", (s * .43 - .018, d, .08), (s * .43 + .018, d, .08), .08, 8, tint="black"), rod(m, "brass", (s * .43, d, .15), (s * .43, d, .18), .03, 5, end="none", tint=tint)
            b = np.linspace(0, math.pi, 7)
            tube(m, "brass", [(s * .5, -.26, .2), *[(s * .5 * (1 - .75 * math.sin(t)), -.26 * math.cos(t), high - .3 + .3 * math.sin(t)) for t in b], (s * .5, .26, .2)], .016, 5, end="none", tint=tint)
        rod(m, "brass", (-.13, 0, high), (.13, 0, high), .016, 5, tint=tint), lathe(m, "brass", [(0, -.03), (.03, 0), (0, .035)], 0, 0, high + .02, 7, limit=90, tint=tint)
        for (at, size, lie), paint in zip((((-.26, 0, .226), (.44, .6, .24), 0), ((.24, -.13, .226), (.4, .5, .2), 4), ((.24, .13, .226), (.36, .42, .18), -5)), cases):
            suitcase(m, *at, lie, *size, tint=paint)
        if hats:
            hat_box(m, -.27, 0, .226 + .664 * bool(cases), 20, tint=hats)


# light and screens --------------------------------------------------------------------------------------------------

def torch(m, x=0., y=0., z=0., high=2.2, tint=CANE, lights=True):
    """A torch on a bamboo pole with a plaited collar. It burns; lights=False for those that only glow. 120 triangles."""
    stuff, paint = glow(lights, "orange")
    with m.at(x, y, z, lean=m.rnd(-2, 2), tip=m.rnd(-2, 2)):
        rod(m, "varnish", (0, 0, -.3), (0, 0, high - .1), .022, 6, end="none", tint=tint)
        lathe(m, "wicker", [(.02, high - .34), (.075, high - .02), (.085, high), (.05, high - .01)], seg=8, limit=60, tint=tint)
        lathe(m, "iron", [(.05, high - .03), (.05, high + .05), (.018, high + .06), (0, high + .055)], seg=7, limit=50, tint="gold")
        lathe(m, stuff, [(0, high + .05), (.036, high + .1), (.024, high + .2), (0, high + .3)], seg=6, limit=80, tint=paint)


def slat_screen(m, x0=-.65, x1=.65, z0=0., z1=2.6, y=0., gap=.034, wide=.05, stuff="varnish", tint=OIL, track=None, steel="charcoal"):
    """A sliding screen of upright slats before a wall or a window, .13 thick, one sees between them. track=(from, to) is the rail it runs on, above it.
    150 triangles a metre."""
    n = max(2, round((x1 - x0 + gap) / (wide + gap)))
    at = x0 + np.arange(n) * (x1 - x0 - wide) / (n - 1)
    bars(m, stuff, [(u, z0, u + wide, z1) for u in at], y - .125, y - .086, tint=tint, vary=.08)
    with m.at(0, y, 0, turn=180):
        m.quads(stuff, [[(-u - wide, .086, z0), (-u, .086, z0), (-u, .086, z1), (-u - wide, .086, z1)] for u in at], tint=tint)
    for v in (z0 + .1, (z0 + z1) / 2, z1 - .1):
        beam(m, "steel", (x0, y - .07, v), (x1, y - .07, v), .05, .03, up=(0, -1, 0), bevel=0, tint=steel)
    if track:
        beam(m, "steel", (track[0], y - .06, z1 + .06), (track[1], y - .06, z1 + .06), .07, .1, up=(0, -1, 0), bevel=0, tint=steel)


def grill_counter(m, x=0., y=0., z=0., turn=0., long=2.8, stuff="stucco", tint="white", top="charcoal", doors="varnish", door_tint=None, grill=True, bar=False, high=.9):
    """A kitchen in the garden, the cook before it at +y: a counter with cupboards, a sink, a gas grill under a round hood. 360 triangles, without it 250; bar=True
    100 more for a raised board at the back, where guests sit on stools."""
    half, count, gas = long / 2, max(2, round(long / .6)), long / 2 - .62
    with m.at(x, y, z, turn + 180):
        box(m, stuff, (-half, -.3, 0), (half, .3, high - .05), .01, 2., "bt", tint=tint)
        box(m, "stone", (-half - .04, -.34, high - .05), (half + .04, .34, high), .01, 2., tint=top)
        for k in range(count):
            a, b = (-half + .05 + (k + v) * (long - .1) / count for v in (0, 1))
            box(m, doors, (a + .01, -.322, .09), (b - .01, -.3, high - .32 * (grill and a < gas + .4 and b > gas - .4) - .09), 0, hide="f", tint=door_tint)
            box(m, "chrome", (b - .06, -.338, .42), (b - .045, -.322, .54), 0, hide="f", tint="silver")
        if grill:
            _gas_grill(m, gas, high)
        _sink(m, .5 - half, high)
        if bar:
            box(m, stuff, (-half, .3, 0), (half, .42, high + .17), .008, 2., "b", tint=tint), box(m, "stone", (-half - .04, .24, high + .17), (half + .04, .68, high + .21), .01, 2., tint=top)


def _gas_grill(m, x, high):
    """Let into a counter: a front with knobs, the hood with a bar to lift it by. The cook stands at -y."""
    box(m, "steel", (x - .4, -.335, high - .2), (x + .4, .2, high + .05), .006, hide="b", tint="silver")
    hood = np.array([(-.24, .05), (-.24, .15), (-.17, .26), (-.02, .31), (.12, .27), (.19, .16), (.19, .05)])
    net = np.array([[(x + u, v, high + w) for u in (-.38, .38)] for v, w in hood])
    m.grid("steel", net, tint="#b9bdbd")
    for s in (-1, 1):
        end = net[:, (s + 1) // 2]
        m.put("steel", end, np.array([(0, k, k + 1)[::-s] for k in range(1, len(end) - 1)]), np.broadcast_to((s * 1., 0, 0), end.shape), tint="#a9adad")
    rod(m, "steel", (x - .3, -.29, high + .13), (x + .3, -.29, high + .13), .013, 5, tint="silver")
    for k in range(4):
        box(m, "plastic", (x - .3 + .2 * k - .02, -.36, high - .12), (x - .3 + .2 * k + .02, -.335, high - .08), 0, hide="f", tint="charcoal")


def _sink(m, x, high):
    """A steel basin let into the top, its tap behind it."""
    a, b, deep = np.array((x - .24, -.2)), np.array((x + .24, .16)), .1
    box(m, "steel", (*(a - .02), high - .002), (*(b + .02), high + .006), 0, hide="b", tint="silver")
    m.quads("smooth", [[(a[0], a[1], high + .0075), (b[0], a[1], high + .0075), (b[0], b[1], high + .0075), (a[0], b[1], high + .0075)]], tint="#4c5052")
    tube(m, "chrome", [(x, .22, high), (x, .22, high + .24), (x, .16, high + .3), (x, .05, high + .28)], .013, 5, tint="silver")
