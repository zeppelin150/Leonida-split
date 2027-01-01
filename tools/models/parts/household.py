"""Household things we make ourselves, for kitchens, porches, yards and docks: what the scans of props.py don't have.

Each stands on z = 0 with its middle at the origin and its front to +y, like the props. What hangs on a wall says so and is drawn in the wall's
own frame: x along, z up, outside is -y.
    household.crate(m, 1.2, .5, turn=12)
    household.coolbox(m, 0, .4, tint="red")
Where they used to be they can still be called: crates, boxes, pails, pallets, brooms, bottles, traps, floats and coils as props.coolbox() and so on; the door mat,
the wind chime, the extinguisher and the gas bottles as fittings.door_mat().
"""
import math
from contextlib import contextmanager

import numpy as np

from shop import stuffs
from shop.colour import shade
from shop.outline import arc
from shop.solids import beam, box, lathe, rod, sweep, tube

from .cloth import sheet
from .fittings import bend, hoop, lifted, loop

stuffs.add("bottleglass", None, 1., gain=1., rough=.15, dirt=.3)
stuffs.add("tin", "metal_paint", 1., rough=.8, two=True)                   # painted sheet so thin that one side does for both
stuffs.add("rustsheet", "rust", 1.2, gain=1.1, two=True)                   # the same gone to rust: torn roofing
stuffs.add("wires", "grating", .2, gain=1.1, metal=.8, alpha="MASK", two=True)            # welded wire, a bar every 2 cm along v: baskets, trolleys, shelves
stuffs.add("spoke", "metal_paint", 1., gain=1.1, rough=.4, metal=1., bump=.2, two=True)   # bright metal as thin as a wire
ENAMEL = "enamel"
stuffs.add(ENAMEL, "plastic", .8, rough=.55, bump=.5)                    # sheet metal with a factory finish: fridges, washing machines, mopeds
stuffs.add("foam", "concrete", .5, gain=1.2, bump=.4)  # painted foam that has been dragged about: chalky, with knocks and stains


@contextmanager
def aside(m):
    """Draws what is inside with dice of its own, thrown by where it stands. The rest of a model then comes out as if it weren't there."""
    hers, m.dice = m.dice, np.random.default_rng(int(abs(m.moved @ (137000., 251000., 83000.))))
    try:
        yield m
    finally:
        m.dice = hers


# boxes and crates ---------------------------------------------------------------------------------------------

def crate(m, x=0., y=0., z=0., turn=0., w=.71, d=.4, h=.334, tint="#d8c4a0", lid=True, stuff="bare"):
    """A crate of weathered boards with cleats and rope handles at its ends, .8 x .4 x .33. 242 triangles, also with lid=False, which leaves it open and empty."""
    top, a, b, look = h - .018 * lid, w / 2, d / 2, dict(bevel=0, tint=tint, vary=.1)
    step, grip = (top - .004) / 3, min(.13, b - .035)                                    # the cleats keep inside a narrow one
    with m.at(x, y, z, turn):
        if lid:
            box(m, "dark", (.016 - a, .016 - b, .004), (a - .016, b - .016, top), 0, tint="#1a1712")        # what one sees between the boards, or from below through a grating
        for s, along, across in ((-1, "f", "r"), (1, "k", "l")):
            for low in .004 + step * np.arange(3):
                box(m, stuff, (-a, s * (b - .008) - .008, low), (a, s * (b - .008) + .008, low + step - .007), hide=along * lid, **look)
                box(m, stuff, (s * (a - .008) - .008, .016 - b, low), (s * (a - .008) + .008, b - .016, low + step - .007), hide="fk" + across * lid, **look)
            for v in (-grip, grip):
                box(m, stuff, (s * (a + .01) - .01, v - .025, .004), (s * (a + .01) + .01, v + .025, top - .008), hide=across, **look)
            tube(m, "rope", [(s * (a + .018), v, h * u) for v, u in ((-grip, .7), (-grip * .4, .56), (grip * .4, .56), (grip, .7))], .009, 4, tint="sand")
        for v in np.arange(-1, 2) * d / 3:
            low, up, half = (top, h, a + .004) if lid else (.006, .02, a - .01)
            box(m, stuff, (-half, v - d / 6 + .0025, low), (half, v + d / 6 - .0025, up), hide="" if lid else "lr", **look)


def plastic_crate(m, x=0., y=0., z=0., turn=0., tint="red", w=.51, d=.41, h=.25, bottles=0):
    """A plastic crate to stack, its sides slotted. 90 triangles; bottles puts so many empties in it, 15 each, twelve fill it."""
    a, b = w / 2, d / 2
    rings = [[(i - a, i - b, c), (a - i, i - b, c), (a - i, b - i, c), (i - a, b - i, c)] for i, c in ((.02, .003), (.008, h - .03), (-.002, h - .03), (-.002, h), (.014, h), (.03, .016))]
    with m.at(x, y, z, turn):
        for low, top in zip(rings, rings[1:]):
            m.quads("plastic", [(low[k - 1], low[k], top[k], top[k - 1]) for k in range(4)], tint=tint)
        m.quads("plastic", [rings[-1], rings[0][::-1]], tint=tint)
        for k in range(4):
            with m.at(turn=90 * k):
                _slots(m, (a, b)[k % 2], (b, a)[k % 2], h, shade(tint, .16))
        for k in range(bottles):
            lathe(m, "plastic", [(.017, h - .1), (.014, h + .03), (0, h + .03)], (k % 4 - 1.5) * .105 * w / .51, (k // 4 - 1) * .11 * d / .41, 0, 5, tint=m.pick(("#20402c", "#6b3f16", "#2c4a52", "#3a1a12")))


def _slots(m, half, out, h, tint):
    """Dark places for the holes in one side of a crate, a hair in front of it, with a field for a label left between them."""
    for low, top in ((.14, .27), (.34, .47), (.6, .73)):
        (y0, z0), (y1, z1) = ((.0185 - .012 * (v * h - .003) / (h - .033) - out, v * h) for v in (low, top))
        m.quads("plastic", [[(u0, y0, z0), (u1, y0, z0), (u1, y1, z1), (u0, y1, z1)] for u0, u1 in ((.04 - half, -.24 * half), (.24 * half, half - .04))], tint=tint)


def coolbox(m, x=0., y=0., z=0., turn=0., tint="royal", lid="#eae4d2", size=1.):
    """A cool box with a stripe, a handle folded down, a lid gone yellow in the sun and tape where it cracked, .62 wide. 310 triangles."""
    with m.at(x, y, z, turn, size=size):
        box(m, "plastic", (-.3, -.175, .002), (.3, .175, .3), .022, hide="t", tint=tint)
        box(m, "plastic", (-.312, -.187, .296), (.312, .187, .372), .02, tint=lid)
        for s in (-1, 1):
            box(m, "plastic", (s * .31 - .012, -.05, .22), (s * .31 + .012, .05, .262), .004, hide="l" if s > 0 else "r", tint=tint)
            box(m, "plastic", (s * .3018 - .0018, -.152, .186), (s * .3018 + .0018, .152, .204), 0, hide="l" if s > 0 else "r", tint=lid)
        box(m, "plastic", (-.277, .175, .186), (.277, .1786, .204), 0, hide="k", tint=lid)
        fold = np.array([(-.06, .3755), (.168, .3755), (.1905, .353), (.1905, .298)])
        at, run = m.pick((-.19, -.12, .1, .17)), np.r_[0, np.cumsum(np.linalg.norm(np.diff(fold, axis=0), axis=1))]
        m.grid("canvas", [[(at + w + .04 * (.168 - v), v, h) for v, h in fold] for w in (.05, 0)], [[(0, v, h) for v, h in ((0, 1), (.38, .92), (.92, .38), (1, 0))]] * 2,
               np.stack(np.broadcast_arrays(np.array([[.05], [0]]), run), -1), tint="#8f9392")
        side = [(.312, .0, .24), (.312, .14, .268), (.306, .184, .276), (.27, .19, .277)]
        tube(m, "plastic", [(-u, v, w) for u, v, w in side] + side[::-1], .009, 5, tint=lid)
        lathe(m, "plastic", [(.0, .0), (.016, .0), (.016, .014), (.0, .014)], .2, .185, .05, 6, tint=lid)


def pail(m, x=0., y=0., z=0., turn=0., tint="#e4dfd0", full=None):
    """A five-gallon plastic bucket, .37 high, its wire handle down. full: a paint for what stands in it. 280 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "plastic", [(.0, .004), (.13, .004), (.134, .012), (.146, .33), (.155, .332), (.155, .345), (.147, .348), (.147, .36), (.152, .366), (.145, .366), (.13, .02), (.0, .02)], seg=12, tint=tint)
        tube(m, "iron", [(-.158, 0, .325), (-.14, .09, .27), (0, .165, .235), (.14, .09, .27), (.158, 0, .325)], .003, 4, tint="silver")
        if full:
            lathe(m, "smooth", [(.143, .29), (.0, .292)], seg=12, tint=full)


def pallet(m, x=0., y=0., z=0., turn=0., tint="#b9a581"):
    """A shipping pallet, 1.2 x 1 x .14. 150 triangles."""
    with m.at(x, y, z, turn):
        for k in range(7):
            x0 = -.6 + k * 1.1 / 6
            box(m, "bare", (x0, -.5, .122), (x0 + .1, .5, .144), 0, tint=tint, vary=.08)
        for s in (-.46, 0, .46):
            box(m, "bare", (-.6, s - .04, .022), (.6, s + .04, .122), 0, hide="b", tint=tint, vary=.05)
            box(m, "bare", (-.6, s - .05, 0), (.6, s + .05, .022), 0, hide="b", tint=tint, vary=.05)


def broom(m, x=0., y=0., z=0., turn=0., tip=0., tint="green", straw=False):
    """A yard broom standing on its bristles, 1.45 high. tip=10 leans it back on a wall .25 behind it. 90 triangles. straw=True is one of broom corn, sewn flat, tint its thread: 180."""
    with m.at(x, y, z, turn, tip):
        if straw:
            return _besom(m, tint)
        tube(m, "bare", [(0, 0, .1), (0, -.004, .8), (0, 0, 1.45)], .0125, 6, tint="#d8b98a")
        box(m, "paint", (-.17, -.03, .085), (.17, .03, .125), .008, tint="#c9a06a")
        low, high = ((-.185, -.045), (.185, -.045), (.185, .045), (-.185, .045)), ((-.165, -.027), (.165, -.027), (.165, .027), (-.165, .027))
        m.quads("wicker", [[(*low[k], 0), (*low[k - 3], 0), (*high[k - 3], .09), (*high[k], .09)] for k in range(4)], tint=tint)


def _besom(m, thread):
    """Straw bound round a stick, pressed flat and sewn across."""
    tube(m, "bare", [(0, 0, .3), (0, -.004, .8), (0, 0, 1.4)], .0125, 6, tint="#d8b98a")
    a = np.linspace(0, 2 * np.pi, 9)
    ring = lambda w, d, z, up=0.: np.stack([w * np.cos(a), d * np.sin(a), z + up * np.cos(4 * a)], -1)
    m.grid("thatch", [ring(.16, .03, 0, .006), ring(.15, .036, .12), ring(.075, .038, .33), ring(.022, .022, .42)], tint="#d9bd7a")
    for w, d, z in ((.139, .039, .16), (.114, .04, .22)):
        loop(m, "plastic", ring(w, d, z), .003, 3, thread)


GLASS = ("#3a1f0c", "#3a1f0c", "#1c3a1e", "#4d3218", "#34523c")


def bottles(m, x=0., y=0., z=0., n=3, wide=.3, deep=None, labels=("cream", "yellow", "red", "clean"), light=False):
    """Empty beer bottles standing about on a table, a rail or a step. 220 triangles each, light 120."""
    deep, seg = wide if deep is None else deep, 6 if light else 10
    for k in range(n):
        at = x + (k + .5 - n / 2) * wide / n + m.rnd(-.02, .02), y + m.rnd(-.5, .5) * deep, z
        glass, label, foot = m.pick(GLASS), m.pick(labels), m.pick(labels)
        lathe(m, "bottleglass", [(.0, .0), (.028, .0), (.0305, .005), (.0305, .045)], *at, seg, tint=glass)
        for low, high, paint in ((.045, .105, label),) if light else ((.045, .063, foot), (.063, .105, label)):
            lathe(m, "plastic", [(.0305, low), (.0305, high)], *at, seg, tint=paint)
        lathe(m, "bottleglass", [(.0305, .105), (.0305, .13), (.026, .152), (.0135, .188), (.0135, .222), (.0155, .224), (.0155, .231), (.0, .231)], *at, seg, tint=glass)


# by the door and the back wall -----------------------------------------------------------------------------------

def door_mat(m, x=0., y=0., z=0., w=.75, d=.46, tint="tan", edge="umber", turn=0.):
    """A bristle mat with a dark border, lying on the floor at z a little askew. 68 triangles."""
    with m.at(x, y, z, turn=turn + m.rnd(-4, 4)):
        box(m, "rubber", (-w / 2, -d / 2, .002), (w / 2, d / 2, .016), bevel=.004, tint=edge)
        px, py = np.meshgrid(np.linspace(-w / 2 + .05, w / 2 - .05, 5), np.linspace(d / 2 - .05, .05 - d / 2, 4))
        sheet(m, np.stack([px, py, 0 * px + .02], -1), "burlap", tint, fold=0, tile=.25)


def wind_chime(m, x=0., y=0., z=2.3, kind="metal"):
    """Tubes round a ring of wood, a clapper and a sail for the wind. kind: metal, bamboo. 320 triangles."""
    tubes = dict(r=.008, stuff="chrome", tint="silver") if kind == "metal" else dict(r=.012, stuff="bare", tint="straw")
    with m.at(x, y, z, turn=m.rnd(0, 60), tip=m.rnd(-4, 4), lean=m.rnd(-4, 4)):
        for r, h in ((.055, -.17), (.026, -.34)):
            lathe(m, "varnish", [(0, h), (r, h), (r, h + .016), (0, h + .016)], seg=9)
        box(m, "varnish", (-.03, -.003, -.7), (.03, .003, -.61), bevel=0)
        ring = [(.046 * math.cos(k * 1.047), .046 * math.sin(k * 1.047)) for k in range(6)]
        for p, q in [((0, 0, 0), (*c, -.155)) for c in ring[::2]] + [((0, 0, -.17), (0, 0, -.62))] + [((*c, -.17), (*c, -.21)) for c in ring]:
            beam(m, "rope", p, q, .002, .002, bevel=0)
        for k, c in enumerate(ring):
            rod(m, tubes["stuff"], (*c, -.4 - .035 * k), (*c, -.2), tubes["r"], 6, tint=tubes["tint"])


def extinguisher(m, x=0., y=0., z=.9):
    """A red fire extinguisher on its bracket, its middle at z. 430 triangles."""
    with m.at(x, y, z):
        box(m, "steel", (-.04, -.02, -.18), (.04, 0, .2), bevel=.003, hide="f", tint="charcoal")
        with m.at(0, -.1, 0):
            lathe(m, "steel", [(0, -.25), (.06, -.25), (.075, -.235), (.078, .13), (.06, .18), (.025, .21), (.02, .235), (0, .235)], seg=12, limit=50, tint="red")
            hoop(m, (0, 0, .05), r=.08, thick=.006, stuff="steel", seg=12, tint="charcoal")
            box(m, "plastic", (-.045, -.0815, -.12), (.045, -.05, .02), bevel=0, tint="cream"), box(m, "brass", (-.018, -.018, .23), (.018, .018, .27), bevel=.003, tint="gold")
            beam(m, "steel", (0, .03, .275), (0, -.1, .262), .022, .006, bevel=0, tint="charcoal"), beam(m, "steel", (0, .016, .272), (0, -.1, .316), .022, .006, bevel=0, tint="charcoal")
            tube(m, "rubber", bend([(.01, 0, .25), (.1, 0, .25), (.105, -.01, -.1), (.085, -.02, -.14)], .05), .008, 5, tint="black")


def gas_bottles(m, x=0., y=0., z=0., n=2, tall=True, cage=True, tint="white", plain=False):
    """Gas bottles against a wall, in a locked cage with a tin roof. 370 triangles a bottle, plain 130, and 270 the cage."""
    r, h = (.19, 1.12) if tall else (.155, .42)
    with m.at(x, y, z):
        for k in range(n):
            with m.at((k - (n - 1) / 2) * r * 2.25, -r - .06, .03 * cage, turn=m.rnd(0, 360)):
                if plain:
                    _plain_bottle(m, r, h, tint)
                    continue
                lathe(m, "steel", [(r * .8, 0), (r * .98, .05), (r, .1), (r, h - .1), (r * .94, h - .05), (r * .72, h - .015), (r * .3, h), (0, h + .002)], seg=14, limit=50, tint=tint, vary=.06)
                for a in (20, 200):                                 # the guard is two curved plates, and the valve shows between them
                    sweep(m, "steel", [(-.005, 0), (0, 0), (0, .09), (-.005, .09)], [(*q, h - .02) for q in arc(r * .66, a, a + 140, 6)], tint=tint)
                lathe(m, "brass", [(.016, 0), (.016, .03), (.011, .034), (.011, .045)], 0, 0, h, 6, tint="gold"), rod(m, "brass", (0, 0, h + .022), (.055, 0, h + .022), .01, 6, tint="gold")
                lathe(m, "plastic", [(0, .045), (.024, .047), (.024, .062), (0, .064)], 0, 0, h, 7, tint="charcoal")
        if cage:
            _cage(m, n * r * 2.25 + .08, r * 2 + .12, h + .4)


def _plain_bottle(m, r, h, tint):
    lathe(m, "steel", [(r * .86, 0), (r, .06), (r, h - .1), (r * .72, h - .015), (0, h)], seg=10, limit=50, tint=tint, vary=.06)
    for a in (20, 200):                                             # the guard in two pieces with the valve between them, or it looks like an open jar
        q = arc(r * .64, a, a + 138, 3)
        m.both("steel", [[(*c, v) for c in q] for v in (h - .05, h + .085)], thick=0., tint=tint, under=shade(tint, .7))
    lathe(m, "brass", [(.021, 0), (.021, .045)], 0, 0, h - .012, 5, tint="gold"), lathe(m, "plastic", [(.04, .045), (.036, .066), (0, .068)], 0, 0, h - .012, 7, limit=50, tint="charcoal")


def _cage(m, w, d, top):
    box(m, "concrete", (-w / 2 - .06, -d - .06, -.1), (w / 2 + .06, 0, .03), hide="b")
    sides = [((-w / 2, 0), (-w / 2, -d)), ((-w / 2, -d), (w / 2, -d)), ((w / 2, -d), (w / 2, 0))]
    m.quads("mesh", [[(*a, .05), (*b, .05), (*b, top), (*a, top)] for a, b in sides])
    for a, b in [((*a, c), (*b, c)) for a, b in sides for c in (.05, top * .5, top)] + [((c, -d, .03), (c, -d, top)) for c in (-w / 2, 0, w / 2)]:
        beam(m, "steel", a, b, .03, .03, bevel=0, tint="charcoal")
    beam(m, "zinc", (-w / 2 - .06, -d / 2 - .01, top + .05), (w / 2 + .06, -d / 2 - .01, top + .05), d + .16, .012, up=(0, -.12, 1), bevel=0)
    box(m, "brass", (.02, -d - .045, top * .5 - .05), (.06, -d - .02, top * .5), bevel=.004, tint="gold")


# from the dock ------------------------------------------------------------------------------------------------

def trap(m, x=0., y=0., z=0., turn=0., tint=None, light=False, tip=0.):
    """A lobster trap of weathered laths on a concrete foot, .8 x .56 x .44, with its black funnel on top. 530 triangles, light 190. tip=90 stands it on its long side."""
    with m.at(x, y, z + lifted(tip, (.28, 0), (.28, .4)), turn, tip):
        wood = tint or m.pick(("#e0d8c8", "#cfc7b8", "#e6dac2", "#b9b2a4"))
        box(m, "concrete", (-.4, -.28, 0), (.4, .28, .04), 0 if light else .005, hide="" if tip else "b", tint="#a8a294")
        (_trap_block if light else _trap_laths)(m, wood)


def _trap_block(m, wood):
    """The light one: a dark block with a few wide laths round it."""
    box(m, "dark", (-.386, -.265, .04), (.386, .265, .4125), 0, hide="b", tint="#1a1712")
    for up in (.0925, .231, .3695):
        for s, (along, across) in ((-1, "fr"), (1, "kl")):
            _lath(m, (0, s * .272, up), (.8, .014, .085), wood, along)
            _lath(m, (s * .393, 0, up), (.014, .53, .085), wood, across)
    for k in range(5):
        _lath(m, (k * .16 - .32, 0, .419), (.13, .56, .012), wood, "b")


def _trap_laths(m, wood):
    """The full one, which you can see through."""
    for up in np.linspace(.073, .389, 5):
        for s in (-1, 1):
            _lath(m, (0, s * .272, up), (.8, .014, .046), wood)
            _lath(m, (s * .393, 0, up), (.014, .53, .046), wood)
    for x in np.linspace(-.35, .35, 8):
        for y, deep in ((0, .56),) if abs(x) > .11 else ((-.2, .16), (.2, .16)):
            _lath(m, (x, y, .419), (.07, deep, .012), wood)
    for x, y in ((-.37, -.25), (-.37, .25), (.37, -.25), (.37, .25)):
        box(m, "dock", (x - .015, y - .015, .04), (x + .015, y + .015, .412), 0, hide="tb", tint=wood)
    lathe(m, "rubber", [(.0, .26), (.07, .262), (.112, .424), (.13, .426), (.13, .436), (.11, .438), (.066, .275), (.0, .27)], seg=8, tint="black")


def _lath(m, mid, size, tint, hide=""):
    box(m, "dock", [a - b / 2 for a, b in zip(mid, size)], [a + b / 2 for a, b in zip(mid, size)], 0, hide=hide, tint=tint, vary=.06)


def trap_float(m, x=0., y=0., z=0., tints=("yellow", "red"), tip=0., lean=0., turn=0., light=False):
    """A foam trap float, .3 tall, scuffed, in its owner's two colours, with the end of its rope. 200 triangles, light 56 and no rope.
    One that lies, tip=90, has its middle at z: .066 over what it lies on."""
    low, high, seg = [(.05, .004), (.066, .03)], [(.062, .2), (.042, .27), (.014, .295)], dict(seg=12)
    if light:
        low, high, seg = [(.056, .012)], [(.05, .252)], dict(seg=7, limit=70)
    with m.at(x, y, z, turn, tip, lean):
        lathe(m, "foam", [(.0, .0), *low, (.066, .12)], tint=tints[0], **seg)
        lathe(m, "foam", [(.066, .12), (.066, .16)], tint="clean", **seg)
        lathe(m, "foam", [(.066, .16), *high, (.0, .296)], tint=tints[1], **seg)
        if not light:
            tube(m, "rope", [(0, 0, .285), (.004, .002, .312), (.018, .006, .335)], .007, 5)


OWNERS = (("yellow", "red"), ("clean", "turquoise"), ("orange", "navy"), ("lime", "clean"), ("coral", "yellow"), ("clean", "red"), ("royal", "orange"))


def floats(m, x=0., z=2., n=9, w=1.1, y=0., light=False):
    """Trap floats hung up in a bunch on a wall, in the wall's own frame (outside is -y), the way fishermen keep them and bars show them off.
    220 triangles each, light 70."""
    for k in range(n):
        u, drop = x + m.rnd(-.5, .5) * w, m.rnd(.1, .75)
        out = y - .075 - .07 * (k % 3)
        rope = [(u, y - .01, z), (u, out, z - .05), (u, out, z - drop)]
        tube(m, "rope", rope, .005, *((3, "none") if light else (4,)))
        trap_float(m, u, out, z - drop - .29, m.pick(OWNERS), turn=m.rnd(0, 90), light=light)


def coil(m, x=0., y=0., z=0., r=.3, turns=5, thick=.014, tint=None):
    """Rope coiled down flat on a deck, with its end left lying. 600 triangles."""
    points, steps = [], 11
    for k in range(turns * steps + 1):
        a, layer = 2 * math.pi * k / steps, k / steps
        far = r - .03 * (layer % 3) + m.rnd(-.008, .008)
        points.append((x + far * math.cos(a), y + far * math.sin(a), z + thick * (1 + 1.5 * layer / 1.6)))
    points += [(x + r * a, y + r * b, z + thick) for a, b in ((1.12, .28), (1.24, .6), (1.5, .82), (1.72, .7), (1.95, .78))]
    tube(m, "rope", points, thick, 5, tint=tint)


def folded(m, x=0., y=0., z=0., turn=0., n=1, w=.38, d=.28, thick=.045, tints=("#e8e2d2", "#8fb3b8", "#c9785e", "#d9b45a"), what="plain"):
    """Cloth folded up and lying flat, its fold to the front: towels, sheets, a blanket, a tablecloth; n on top of each other, none quite square. 34 triangles each.
    what is a pattern of cloth.py: gingham, aloha, quilt, roses, tarp, burlap ..."""
    with m.at(x, y, z, turn):
        for k in range(n):
            with m.at(m.rnd(-.01, .01), m.rnd(-.01, .01), k * (thick + .001), m.rnd(-3, 3)):
                _folded(m, w * m.rnd(.95, 1.) / 2, d / 2, thick, tints[k % len(tints)], what)


def _folded(m, a, b, t, tint, what):
    """One of them: a skin over its top and round its front, and at the other sides the edges of its layers with the dark between them."""
    line = [(-b, .93 * t), (0, t), (b - .32 * t, .97 * t), (b, .7 * t), (b, .3 * t), (b - .3 * t, .002)]
    sheet(m, [[(a, *p), (-a, *p)] for p in line], what, tint, fold=0)
    dark, edges = [], []
    for s in (-1, 1):
        q = [(s * (a - .004), -b + .004, .002), (s * (a - .004), b - .012, .002), (s * (a - .004), b - .012, .96 * t), (s * (a - .004), -b + .004, .93 * t)]
        dark.append(q[::s])
        for k in range(3):
            lo, hi, far = t * (.02 + k * .33), t * (.28 + k * .33), b - (.3 * t if k != 1 else 0)
            edges.append([(s * a, -b, lo), (s * a, far, lo), (s * a, far, hi), (s * a, -b, hi)][::s])
    dark.append([(-a, -b + .004, .002), (a, -b + .004, .002), (a, -b + .004, .93 * t), (-a, -b + .004, .93 * t)])
    edges += [[(-a, -b, t * lo), (a, -b, t * lo), (a, -b, t * (lo + .26)), (-a, -b, t * (lo + .26))] for lo in (.02, .35, .68)]
    m.quads("smooth", dark, tint=shade(tint, .3)), m.quads("smooth", edges, tint=shade(tint, .92), vary=.05)
