"""What stands about in depots, yards and loading bays: a forklift, plastic barrels, a foam cannon on its pillar, a goods lift in its cage.

Everything looks to +y. Oil drums, pallets, skips, cabins and barriers are in yard_more.py, trolleys and carts in wheels.py, tanks and pipes in steel_tanks.py.
"""
import math

import numpy as np

from shop.solids import beam, box, lathe, plate, rod, tube

from . import fittings, wear
from .lamps import beacon, bulkhead, glow
from .marine import pod
from .steel import bar

GREY, IRON, BLACK, RUBBER = "#3a3d40", "#4a4f52", "#222326", "#26272a"
BARRELS = ("#2f5f96", "#2b4f86", "#3d6fa5", "#2f5f96", "#dadfdb")          # most of them are blue


# a forklift -----------------------------------------------------------------------------------------------------

def forklift(m, x=0., y=0., z=0., turn=0., tint="#e0a526", lift=.12, load=None, rust=.5, lights=False, plain=False):
    """A forklift of the gas kind, 3.4 m long with its forks, 1.1 wide and 2.2 high, its forks to +y and lift metres off the ground, at most 3. load draws what lies on them,
    about 0, 0, 0 in the middle of the forks. x, y is its middle without them. 2,800 triangles, plain 600. lights: its two lamps and its beacon are on."""
    with m.at(x, y, z, turn=turn):
        for along, r, wide, out in ((.62, .31, .2, .43), (-.7, .24, .17, .41)):
            for s in (-1, 1):
                _wheel(m, s * out, along, r, wide, tint, plain)
        _body(m, tint, plain), _driver(m, plain), _guard(m, lights, plain), _mast(m, lift, plain)
        if not plain:
            _bottle(m), _worn(m, rust)
        if load:
            with m.at(0, 1.64, lift):
                load(m)


def _wheel(m, x, y, r, wide, tint, plain):
    """A tyre of solid rubber on a dished wheel, its outer side away from the middle."""
    s, h, seg = math.copysign(1, x), wide / 2, 8 if plain else 12
    with m.facing((x, y, r), (0, s, 0), (0, 0, 1)):
        lathe(m, "rubber", [(0, -h), (r, -h), (r, h), (r * .6, h)] if plain else [(0, -h), (r * .9, -h), (r, .03 - h), (r, h - .03), (r * .9, h), (r * .6, h)], seg=seg, tint=RUBBER)
        lathe(m, "steel", [(r * .6, h), (0, h)] if plain else [(r * .6, h), (r * .5, h - .05), (r * .2, h - .03), (0, h - .03)], seg=seg, tint=tint)


def _side(m, outline, half, stuff, tint):
    """A block whose shape one sees from its side, as points (y, z): from half to the left of the middle to half to the right of it."""
    with m.at(half, turn=90):
        plate(m, stuff, outline, 2 * half, tint=tint)


def _body(m, tint, plain):
    """Frame, cowl and engine hood, steps and mudguards, and at the back the iron that keeps her from tipping over her load."""
    box(m, "steel", (-.31, -.95, .17), (.31, .87, .49), 0, hide="t", tint=GREY), box(m, "tread", (-.405, -.07, .47), (.405, .43, .5), 0, tint=GREY)
    _side(m, [(.4, .46), (.88, .46), (.88, .74), (.66, 1.02), (.54, 1.04), (.42, .7)], .4, "gloss", tint)
    _side(m, [(-.8, .47), (-.1, .47), (-.04, .53), (-.06, .93), (-.1, .98), (-.8, 1.)], .42, "gloss", tint)
    if plain:
        box(m, "gloss", (-.52, -1.27, .5), (.52, -.7, 1.04), 0, tint=GREY), box(m, "gloss", (-.52, -1.27, .22), (.52, -.95, .5), 0, hide="t", tint=GREY)
        return
    pod(m, "gloss", [(.22, .5, .16, -1.11, 7), (.5, .53, .18, -1.09, 7), (.56, .54, .29, -.98, 7), (.88, .54, .29, -.98, 7), (1., .51, .27, -.98, 7), (1.04, .45, .22, -.97, 7)], 20, tint=GREY)
    for k in range(4):                                            # where her breath goes out, and a warning below it
        for z in (.66, .74):
            m.quads("dark", [[(.18 - .15 * k, -1.2715, z), (.29 - .15 * k, -1.2715, z), (.29 - .15 * k, -1.2715, z + .04), (.18 - .15 * k, -1.2715, z + .04)]], tint="black")
        a = .27 - .2 * k
        m.quads("gloss", [[(a, -1.273, .3), (a + .09, -1.273, .3), (a + .01, -1.273, .42), (a - .08, -1.273, .42)]], tint="yellow")
    for s in (-1, 1):
        box(m, "tread", (s * .31, -.36, .31), (s * .51, .2, .36), .01, tint=GREY)
        way = np.array([(.62 + .36 * math.cos(a), .31 + .36 * math.sin(a)) for a in np.radians(np.linspace(188, 42, 7))])
        net = np.array([[(s * x_, u, v) for u, v in way] for x_ in (.3, .55)][::s])
        m.both("gloss", net, thick=.014, tint=tint)


def _driver(m, plain):
    """His seat, his wheel, his levers."""
    box(m, "rubber", (-.24, -.6, .98), (.24, -.12, 1.09), .03 * (not plain), tint=BLACK)
    with m.at(0, -.58, 1.07, tip=8):
        box(m, "rubber", (-.23, -.1, 0), (.23, 0, .46), .035 * (not plain), tint=BLACK)
    if plain:
        return
    rod(m, "steel", (0, .58, .98), (0, .24, 1.2), .024, 6, tint=GREY)
    with m.facing((0, .235, 1.203), (1, 0, 0), (0, .55, .84)):
        t = np.linspace(0, 2 * np.pi, 11)[:-1]
        fittings.loop(m, "rubber", np.stack([.17 * np.cos(t), .17 * np.sin(t), 0 * t], -1), .014, 5, BLACK)
        for a in (90, 210, 330):
            with m.at(turn=a):
                box(m, "rubber", (.0, -.014, -.008), (.17, .014, .004), 0, hide="l", tint=BLACK)
    for k in range(3):
        rod(m, "steel", (.2 + .06 * k, .56, 1.02), (.2 + .06 * k, .47, 1.19), .007, 4, end="none", tint="silver")
        box(m, "plastic", (.184 + .06 * k, .455, 1.18), (.216 + .06 * k, .487, 1.215), 0, tint=("red", BLACK, BLACK)[k])


def _guard(m, lights, plain):
    """Four posts and a roof of bars, so that what falls off the top pallet lands beside the driver."""
    edge, bars, (stuff, hue) = .008 * (not plain), 3 if plain else 7, glow(lights)
    for s in (-1, 1):
        beam(m, "steel", (s * .39, .68, .7), (s * .42, .36, 2.06), .05, .06, bevel=edge, cut=3., tint=GREY)
        beam(m, "steel", (s * .44, -.86, .98), (s * .42, -.62, 2.06), .05, .06, bevel=edge, cut=3., tint=GREY)
        beam(m, "steel", (s * .42, -.68, 2.08), (s * .42, .42, 2.08), .05, .06, bevel=edge, cut=3., tint=GREY)
    for y in (-.655, .395):
        beam(m, "steel", (-.396, y, 2.085), (.396, y, 2.085), .05, .05, bevel=0, cut=3., end="none", tint=GREY)
    for x in np.linspace(-.3, .3, bars):
        beam(m, "steel", (x, -.632, 2.09), (x, .372, 2.09), .022, .034, bevel=0, cut=3., end="none", tint=GREY)
    for s in () if plain else (-1, 1):
        box(m, "plastic", (s * .42 - .07, .4, 1.9), (s * .42 + .07, .49, 2.02), .015, tint=BLACK)
        m.quads(stuff, [[(s * .42 + .055, .491, 1.915), (s * .42 - .055, .491, 1.915), (s * .42 - .055, .491, 2.005), (s * .42 + .055, .491, 2.005)]], tint=hue if lights else "#dfe3dd")
    if not plain:
        beacon(m, .3, -.56, 2.1, .05, "#e8862e", lights)


def _mast(m, lift, plain):
    """Two rails that stand, two that climb half as fast as the forks, and the forks on their carriage."""
    up, kind, low = lift / 2, ("box", "box") if plain else ("u", "i"), lift - .04
    for s in (-1, 1):
        a, b = ((s * .37, .97, .09), (s * .37, .97, 2.1))[::1 if s > 0 or plain else -1]
        bar(m, a, b, kind[0], .12, .05, up=(0, 1, 0), cut=3., tint=IRON)
        bar(m, (s * .27, .98, .11 + up), (s * .27, .98, 2.06 + up), kind[1], .1, .05, up=(0, 1, 0), cut=3., tint="#6b7073")
        _fork(m, s * .26, low)
    for z, y, half in ((.24, .93, .36), (2.05, .93, .36), (.16 + up, .98, .26), (2. + up, .98, .26)):
        beam(m, "steel", (-half, y, z), (half, y, z), .05, .08, bevel=0, cut=3., tint=IRON)
    _carriage(m, lift, up, plain)


def _carriage(m, lift, up, plain):
    """Two bars that carry the forks, the grid that keeps a load off the mast, and what lifts it: a cylinder, two chains, and a pair of them that tips the mast."""
    for z, high in ((lift + .1, .12), (lift + .44, .1)):
        box(m, "steel", (-.5, 1.06, z), (.5, 1.1, z + high), .006 * (not plain), tint=GREY)
    if plain:
        m.both("steel", [[(x, 1.09, lift + v) for x in (-.48, .48)] for v in (.54, 1.1)], thick=.02, tint=GREY)
        return
    for x in np.linspace(-.48, .48, 7):
        beam(m, "steel", (x, 1.08, lift + .5), (x, 1.08, lift + 1.1), .024, .024, bevel=0, end="none", tint=GREY)
    beam(m, "steel", (-.495, 1.08, lift + 1.11), (.495, 1.08, lift + 1.11), .03, .035, bevel=.006, tint=GREY)
    rod(m, "steel", (0, .95, .12), (0, .95, 1.1), .045, 8, tint=IRON), rod(m, "chrome", (0, .95, 1.1), (0, .95, 2. + up), .028, 7, end="none", tint="silver")
    for s in (-1, 1):
        m.both("iron", [[(s * .1 - .02, 1.03, z), (s * .1 + .02, 1.03, z)] for z in (lift + .2, 2.02 + up)], thick=.008, tint=RUBBER)
        rod(m, "chrome", (s * .24, .8, .42), (s * .24, .95, .74), .022, 6, tint="silver")


def _fork(m, x, z):
    """One fork: up behind the load, and under it out to a flat tip, which is worn bright."""
    with m.at(x + .055, turn=90):
        plate(m, "steel", [(1.1, z), (1.9, z), (2.16, z + .026), (2.16, z + .04), (1.145, z + .04), (1.145, z + .56), (1.1, z + .56)], .11, tint="#8d9193")


def _bottle(m):
    """Her gas, strapped down across the back."""
    with m.facing((0, -.98, 1.2), (0, 1, 0), (0, 0, 1)):
        lathe(m, "steel", [(0, -.39), (.09, -.385), (.14, -.35), (.155, -.3), (.155, .3), (.14, .35), (.09, .385), (0, .39)], seg=12, limit=50, tint="#c9cecb")
        for a in (-.2, .16):
            lathe(m, "steel", [(.157, a), (.161, a), (.161, a + .05), (.157, a + .05)], seg=12, tint=BLACK)
        lathe(m, "brass", [(.03, .385), (.03, .44), (0, .445)], seg=6, limit=50, tint="gold")
    for x in (-.18, .18):
        box(m, "steel", (x - .03, -1.1, 1.03), (x + .03, -.86, 1.09), 0, hide="b", tint=BLACK)


def _worn(m, rust):
    """Paint gone from her sides, soot where she breathes out."""
    for a, b in (((.42, -.78), (.42, -.1)), ((-.42, -.1), (-.42, -.78))):
        with m.along(a, b):
            wear.patches(m, "rustspots", .01, .67, .52, .9, rust, -.003), wear.stain(m, "drip", .34, .92, .5, .36, .7 * rust, -.005)
    with m.along((-.5, -1.27), (.5, -1.27)):
        wear.stain(m, "soot", .5, 1.0, .6, .5, .8 * rust, -.004)


# barrels --------------------------------------------------------------------------------------------------------

def barrel(m, x=0., y=0., z=0., turn=0., tint=None, kind="lid", full=None, label="white", lying=False, plain=False):
    """A plastic barrel, .6 across and .88 high, blue as a rule. kind: lid (a black one, held by a steel ring), bung (closed, with two screw caps), cut (its top sawn off: full
    is the paint of the water, bait or rubbish in it, None leaves it empty). label: the paint of the paper on its front, or None. 340 triangles, plain 60."""
    tint, seg, r, top = tint or m.pick(BARRELS), 9 if plain else 12, .285, .7 if kind == "cut" else .82
    with m.at(x, y, z + .3 * lying, turn=turn, lean=90 * lying), m.at(z=-.44 * lying):
        shape = [(0, 0), (r, 0)] if plain else [(0, 0), (.255, 0), (r, .04), *((r + .012 * (k % 3 == 1), h) for k, h in enumerate((.28, .305, .33, .56, .585, .61)))]
        lathe(m, "plastic", [*shape, (r, top)], seg=seg, limit=50, tint=tint)
        _barrel_top(m, kind, r, top, seg, tint, full, plain)
        if label:                                                 # it lies on two of the barrel's flat sides
            step = 360 / seg
            lathe(m, "paint", [(r + .0015, .36), (r + .0015, .53)], seg=2, first=step * round(90 / step - 1), sweep=2 * step, limit=60, tint=label)


def _barrel_top(m, kind, r, z, seg, tint, full, plain):
    """What a barrel ends in, from height z up."""
    if kind == "cut":
        deep = .05 if full is None else z - .07
        lathe(m, "plastic", [(r, z), (r - .008, z), (r - .008, deep)], seg=seg, tint=tint)
        lathe(m, "gloss" if full else "plastic", [(r - .007, deep), (0, deep)], seg=seg, tint=full or tint)
    elif plain:
        lathe(m, "plastic", [(r, z), (r - .015, z + .05), (0, z + .04)], seg=seg, tint=BLACK if kind == "lid" else tint)
    elif kind == "bung":
        lathe(m, "plastic", [(r, z), (r - .012, z + .045), (r - .03, z + .055), (r - .045, z + .035), (0, z + .04)], seg=seg, limit=40, tint=tint)
        for a in (-.16, .16):
            lathe(m, "plastic", [(.036, z + .034), (.036, z + .056), (0, z + .056)], a, 0, seg=8, tint=BLACK)
    else:
        lathe(m, "steel", [(r - .004, z), (r + .014, z + .004), (r + .014, z + .032), (r - .004, z + .036)], seg=seg, limit=60, tint="silver")
        lathe(m, "plastic", [(r + .008, z + .03), (r - .03, z + .052), (r - .055, z + .038), (0, z + .042)], seg=seg, limit=40, tint=BLACK)


# a foam cannon --------------------------------------------------------------------------------------------------

def monitor(m, x=0., y=0., z=0., turn=0., up=18., tint="red", mouth="gold", plain=False):
    """A cannon for water or foam on its pillar, 1.5 m high, for tank farms, quays and fire boats. It aims to +y, up degrees over the sea. 760 triangles, plain 330."""
    seg = 7 if plain else 10
    with m.at(x, y, z, turn=turn):
        flange = [] if plain else [(.085, .7), (.13, .7), (.13, .74), (.085, .74)]
        lathe(m, "steel", [(.19, 0), (.19, .03), (.085, .03), *flange, (.085, .96), (.12, .97), (.12, 1.02), (0, 1.02)], seg=seg, tint=tint)
        for a in () if plain else (45, 135, 225, 315):
            with m.at(turn=a):
                lathe(m, "steel", [(.018, .03), (.018, .05), (0, .05)], .145, 0, seg=6, tint="silver")
        for s in (-1, 1):                                         # the water parts here and meets again in the hinge: so nothing kicks sideways
            way = [(s * .03, 0, 1.), (s * .17, 0, 1.08), (s * .17, 0, 1.3), (s * .1, 0, 1.4)]
            tube(m, "steel", way if plain else fittings.bend(way, .07, 2), .045, 4 if plain else 7, tint=tint)
        with m.at(0, 0, 1.4, tip=up):
            _nozzle(m, seg, tint, mouth, plain)


def _nozzle(m, seg, tint, mouth, plain):
    """The part that tips: the hinge, the barrel along +y with its wider foam pipe and its mouth, and behind it what one holds on to."""
    rod(m, "steel", (-.16, 0, 0), (.16, 0, 0), .07, seg, tint=tint)
    with m.facing((0, 0, 0), (1, 0, 0), (0, 0, -1)):
        lathe(m, "steel", [(0, -.06), (.06, -.06), (.06, .36), (.05, .42)], seg=seg, limit=40, tint=tint)
        lathe(m, "steel", [(.05, .42), (.085, .46), (.085, 1.02)], seg=seg, limit=40, tint=GREY)
        lathe(m, "brass", [(.085, 1.02), (.1, 1.03), (.1, 1.1), (.084, 1.1), (.07, .96)], seg=seg, limit=40, tint=mouth), lathe(m, "dark", [(.072, .97), (0, .97)], seg=seg, tint="black")
        flat = .085 * math.cos(math.pi / seg) + .001
        for a in () if plain else range(18, 378, 72):             # it draws its air in through these
            with m.at(turn=a):
                m.quads("dark", [[(flat, -.013, .5), (flat, .013, .5), (flat, .013, .6), (flat, -.013, .6)]], tint="black")
    path = [(-.22, -.5, .06), (-.22, -.42, .02), (-.05, -.05, 0), (.05, -.05, 0), (.22, -.42, .02), (.22, -.5, .06)]
    tube(m, "steel", path, .012, 4 if plain else 5, tint=GREY)


# a goods lift ---------------------------------------------------------------------------------------------------

def goods_lift(m, x=0., y=0., z=0., turn=0., wide=3.2, deep=3.2, high=4.5, floor=.1, shut="kl", tint="#d9a521", lights=True, plain=False):
    """An open goods lift: a plate of patterned steel, floor metres up, between four posts high metres tall, its winch and its ropes overhead, its buttons on a cable. shut: the
    sides with wire mesh, any of l r f k; the front, when it is open, has a folding gate that somebody has pushed aside. 1,900 triangles, plain 580."""
    a, b = wide / 2, deep / 2
    with m.at(x, y, z, turn=turn):
        _platform(m, a - .09, b - .09, floor, tint, plain), _lift_posts(m, a, b, high, tint, plain), _lift_head(m, a, b, high, floor, tint, plain)
        for side in shut:
            p, q = dict(f=((a, b), (-a, b)), l=((-a, b), (-a, -b)), k=((-a, -b), (a, -b)), r=((a, -b), (a, b)))[side]
            with m.along(p, q):
                _meshed(m, math.dist(p, q), high, tint)
        if not plain:
            _lift_gate(m, -a + .13, b) if "f" not in shut else None
            _buttons(m, a - .2, -b + .16, high)
            with m.along((.5, -b + .055), (-.5, -b + .055)):
                bulkhead(m, .5, 0, high - .32, .11, cage=False, lights=lights, back=tint)


def _platform(m, a, b, floor, tint, plain):
    """What one stands on, its edge striped."""
    box(m, "tread", (-a, -b, floor - .1), (a, b, floor), 0, hide="" if plain else "lrfk", tint="#8f979b")
    for side, (half, out) in enumerate(((a, b), (b, a), (a, b), (b, a)) if not plain else ()):
        edge = np.linspace(-half, half, 2 * round(half / .2) + 2)
        with m.at(0, 0, 0, turn=90 * side):
            for k, (p, q) in enumerate(zip(edge, edge[1:])):
                m.quads("paint", [[(p, -out, floor - .1), (q, -out, floor - .1), (q, -out, floor), (p, -out, floor)]], tint="#1d1e1f" if k % 2 else tint)


def _lift_posts(m, a, b, high, tint, plain):
    for u in (-a, a):
        for v in (-b, b):
            bar(m, (u, v, 0), (u, v, high), "box", .14, .14, cut=3., tint=tint)
            for k in (.35, .75, 1.15) if not plain else ():
                box(m, "paint", (u - .0715, v - .0715, k), (u + .0715, v + .0715, k + .16), 0, hide="tb", tint="#1d1e1f")
            box(m, "steel", (u - .14, v - .14, 0), (u + .14, v + .14, .02), 0, hide="b", tint=IRON)


def _lift_head(m, a, b, high, floor, tint, plain):
    """The beams over it, its drum and its motor, and the four ropes it hangs on."""
    kind, top = "box" if plain else "i", high - .104
    for s in (-1, 1):
        bar(m, (-a, s * b, top), (a, s * b, top), kind, .2, .1, tint=tint), bar(m, (s * a, .055 - b, top), (s * a, b - .055, top), kind, .19, .1, tint=tint)
        bar(m, (-a, s * .3, top - .02), (a, s * .3, top - .02), kind, .16, .1, tint=IRON)
    with m.at(0, 0, high - .3):
        with m.facing((-.45, 0, 0), (0, 1, 0), (0, 0, 1)):
            edge = [] if plain else [(.16, 0), (.16, .03), (.11, .03), (.11, .42), (.16, .42), (.16, .45)]
            lathe(m, "steel", [(0, 0), *(edge or [(.13, 0), (.13, .45)]), (0, .45)], seg=8 if plain else 12, tint=IRON)
        box(m, "paint", (.1, -.17, -.16), (.62, .17, .16), .02 * (not plain), tint="#2f6f5f")
    for u in (.25 - a, a - .25):
        for v in (.25 - b, b - .25):
            rod(m, "steel", (u, v, floor), (u * .2, v * .08, high - .24), .009, 4, end="none", tint="#3b4043")
            box(m, "steel", (u - .07, v - .07, floor), (u + .07, v + .07, floor + .08), 0, hide="b", tint=tint)


def _meshed(m, long, high, tint):
    """Wire in a frame between two posts."""
    a, top, mid = .08, high - .55, long / 2
    for p, q in (((a, .16), (long - a, .16)), ((a, top), (long - a, top)), ((a, 1.12), (long - a, 1.12)), ((mid, .18), (mid, top - .02))):
        beam(m, "steel", (p[0], 0, p[1]), (q[0], 0, q[1]), .04, .05, up=(0, 1, 0), bevel=0, cut=3., tint=tint)
    m.both("mesh", [[(a, 0, .16), (long - a, 0, .16)], [(a, 0, top), (long - a, 0, top)]], tint="#8b9294")


def _lift_gate(m, x, y, n=7, high=2.1):
    """A folding gate of flat bars, pushed together against the post."""
    for k in range(n):
        u = x + .065 * k
        box(m, "steel", (u - .008, y - .02, .16), (u + .008, y + .02, high), 0, tint=IRON)
        if k:
            for z in np.arange(.3, high - .3, .55):
                for s, low, top in ((1, z, z + .24), (-1, z + .24, z)):
                    beam(m, "steel", (u - .065, y + .026 * s, low), (u, y + .026 * s, top), .004, .018, bevel=0, end="none", tint="#9aa1a4")


def _buttons(m, x, y, high):
    """Up, down and stop in a box on a cable."""
    tube(m, "rubber", [(x, y, high - .2), (x - .01, y, 2.2), (x - .02, y + .01, 1.45)], .012, 5, end="none", tint="black")
    with m.at(x - .02, y + .01, 1.1):
        box(m, "plastic", (-.05, -.04, 0), (.05, .04, .36), .012, tint="yellow")
        for k, paint in enumerate(("red", "#1d1e1f", "green")):
            with m.facing((0, .04, .08 + .1 * k), (-1, 0, 0), (0, 0, 1)):
                lathe(m, "plastic", [(.024, 0), (.022, .014), (0, .016)], seg=7, tint=paint)
