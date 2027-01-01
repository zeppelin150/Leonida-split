"""Furniture for porches, gardens, beaches and pools. The pools themselves are in pools.py.

Everything stands at x, y, z and looks out to +y before its turn: a seat's front, a lounger's foot. Cushions, towels and hammocks are cloth
from cloth.py; chains, ropes and bolts come from fittings.py.
"""
import importlib
import math

import numpy as np

from shop.mesh import unit
from shop.outline import arch
from shop.solids import beam, box, lathe, plate, post, rod, sweep, tube

from . import cloth
from .fittings import bend, bolts, chain, hang, hoop, rope

MOVED = "pool", "surround", "pool_ladder", "diving_board", "_mesh", "_coping"


def __getattr__(name):
    """These went to pools.py. Whoever asks for them by their old names still gets them."""
    if name in MOVED:
        return getattr(importlib.import_module(".pools", __package__), name)
    raise AttributeError(f"furniture has no {name}")


def timber(m, sticks=(), both=(), stuff="paint", tint="white", **look):
    """Sticks given as (from, to, width, depth), and those in both again on the other side of x = 0."""
    look = {"bevel": .004, "vary": .06, **look}
    for a, b, w, t in [*sticks, *both, *(((-a[0], *a[1:]), (-b[0], *b[1:]), w, t) for a, b, w, t in both)]:
        beam(m, stuff, a, b, w, t, tint=tint, **look)


def chipped(m, a, b, across, wide, lift, age=.5):
    """Bare spots in the paint of a board whose middle runs from a to b, on the face lift above it; across is the way over that face. 4 triangles."""
    a, b, side = np.asarray(a, float), np.asarray(b, float), unit(across) * (wide / 2 - .005)
    line = np.linspace(a, b, 3) + unit(np.cross(side, b - a)) * (lift + .003)
    worn, far, slide = m.dice.uniform(.3, .55 + .45 * age, (2, 3)), np.linspace(0, math.dist(a, b), 3), m.dice.uniform(0, 5, 2)
    m.grid("chips", np.array([line + side, line - side]), None, np.stack(np.broadcast_arrays(far, [[0], [wide]]), -1) + slide, fade=worn.ravel())


def slats(m, w, path, n, wide=.07, thick=.02, stuff="paint", tints=("white",), age=.5, **look):
    """Boards lying along x, side by side along a path of (y, z) and turned as it turns, 48 triangles each. tints take turns; age is how much of the paint has
    come off."""
    p = np.asarray(path, float)
    run = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    for k, at in enumerate((np.arange(n) + .5) / n * run[-1]):
        (y, z), (y0, z0), (y1, z1) = ([np.interp(at + off, run, p[:, c]) for c in (0, 1)] for off in (0, -.02, .02))
        half = w / 2 + m.rnd(-.004, .004)
        beam(m, stuff, (-half, y, z), (half, y, z), wide, thick, up=(0, z1 - z0, y0 - y1), tint=tints[k % len(tints)], **{"vary": .07, **look})
        if age and stuff == "paint":
            chipped(m, (-half, y, z), (half, y, z), (0, y1 - y0, z1 - z0), wide, thick / 2, age)


SETTLE = [(.25, -.045), (.23, 0), (.1, .012), (-.14, -.02), (-.2, .01), (-.33, .42)]           # a slatted seat and its back, from the front edge


def bench(m, x=0., y=0., z=0., w=1.5, turn=0., tint="bottle", stuff="paint", legs="black"):
    """A slatted bench on cast-iron ends. 1,300 triangles."""
    with m.at(x, y, z + .44, turn=turn):
        slats(m, w, SETTLE, 9, .08, .022, stuff, (tint,))
        for s in (-1, 1):
            with m.at(s * (w / 2 - .14)):
                for path in ([(.27, -.44), (.19, -.2), (.24, -.03), (.1, -.012), (-.15, -.045), (-.215, .0), (-.35, .43)], [(-.34, -.44), (-.2, -.24), (-.16, -.045)],
                             [(.22, -.03), (.25, .17), (.2, .2), (-.27, .2)]):
                    tube(m, "iron", bend([(0, *q) for q in path], .09), .016, 6, tint=legs)


def porch_swing(m, x=0., y=0., z=0., top=2.6, w=1.25, turn=0., tint="white", pad="teal", pillows=(("aloha", "teal"), ("plain", "coral")), sway=3., links=True):
    """A slatted swing on chains from two hooks in the ceiling, top above the floor at z. 5,900 triangles, most of them chain: links=False hangs it on ropes for 1,400."""
    with m.at(x, y, z + top, turn=turn, tip=sway):
        with m.at(0, 0, .45 - top):
            slats(m, w, SETTLE, 9, .08, .02, "paint", (tint,))
            s = w / 2 - .03
            timber(m, [((-s - .06, c, -.06), (s + .06, c, -.06), .05, .06) for c in (.17, -.17)], tint=tint, both=[
                ((s - .05, .25, -.02), (s - .05, -.27, -.045), .035, .05), ((s - .05, -.2, -.03), (s - .05, -.35, .44), .035, .045),
                ((s + .03, .2, -.03), (s + .03, .2, .2), .04, .05), ((s + .03, .27, .215), (s + .03, -.3, .215), .075, .024)])
            if pad:
                cloth.cushion(m, 0, .02, .02, w - .1, .44, .07, tint=pad, soft=.18, pinch=0)
            for side, (what, paint) in zip((.27 - w / 2, w / 2 - .27), pillows):
                cloth.cushion(m, side, -.1, .25, .4, .4, .13, what, paint, m.rnd(-9, 9), -68)
            _hangers(m, w / 2 + .01, top - .45, links)


def _hangers(m, half, high, links):
    """A swing's chains or ropes: two from each side of the seat to a knot, one on up to a hook in the ceiling."""
    for s in (-half, half):
        for a, b in [((s, c, -.03), (s, 0, 1.02)) for c in (.17, -.17)] + [((s, 0, 1.02), (s, 0, high - .02))]:
            chain(m, a, b, r=.0055, tint="silver") if links else rope(m, [a, b], .008, 5)
        hoop(m, (s, 0, high - .02), (1, 0, 0), .022, .007, "iron", 8, "black")


def rocking_chair(m, x=0., y=0., z=0., turn=0., tint="white", pad=None, rock=-5., stuff="paint"):
    """A porch rocker with a tall slatted back. 1,500 triangles."""
    with m.at(x, y, z, turn=turn, tip=rock):
        y_ = np.linspace(-.56, .4, 11)
        for s in (-1, 1):
            sweep(m, stuff, [(-.016, -.022), (.016, -.022), (.016, .022), (-.016, .022)], [(s * .25, c, .022 + (c + .03) ** 2 / 2.1) for c in y_], limit=60, tint=tint)
            turned = lambda a, b, r: tube(m, stuff, np.linspace(a, b, 9), r * np.array([1, 1.15, .8, 1.1, 1.2, 1.1, .8, 1.15, 1]), 7, tint=tint)
            turned((s * .25, .23, .05), (s * .27, .25, .64), .017), turned((s * .25, -.22, .04), (s * .25, -.25, .44), .017)
            turned((s * .25, -.25, .42), (s * .25, -.47, 1.1), .018)
            rod(m, stuff, (s * .25, .22, .2), (s * .25, -.22, .2), .01, 6, tint=tint), rod(m, stuff, (s * .25, .235, .3), (s * .25, -.235, .3), .01, 6, tint=tint)
            rod(m, stuff, (-.25, s * .22, .24), (.25, s * .22, .24), .011, 6, tint=tint)
        slats(m, .53, [(.27, .405), (.24, .43), (-.02, .415), (-.24, .405)], 7, .068, .018, stuff, (tint,))
        timber(m, both=[((.275, .31, .655), (.27, -.36, .665), .07, .02)], stuff=stuff, tint=tint)
        with m.at(0, -.255, .47, turn=180, tip=-18):                # the back: a shaped rail at the top, a plain one below, slats between
            plate(m, stuff, [(-.255, .54), (.255, .54), (.255, .6), (.15, .64), (0, .655), (-.15, .64), (-.255, .6)], .022, y=-.011, tint=tint, vary=.05)
            timber(m, [((-.25, 0, .04), (.25, 0, .04), .02, .05)] + [((c, 0, .05), (c, 0, .56), .046, .011) for c in np.linspace(-.19, .19, 6)], stuff=stuff, tint=tint)
        if pad:
            cloth.cushion(m, 0, .0, .425, .48, .46, .06, tint=pad, soft=.2, pinch=.02)


def adirondack(m, x=0., y=0., z=0., turn=0., tint="aqua", pillow=None):
    """A low garden chair of boards with a fanned back and wide arms. 670 triangles."""
    with m.at(x, y, z, turn=turn):
        timber(m, tint=tint, both=[((.235, .38, .31), (.235, -.56, .03), .022, .11), ((.262, .33, 0), (.262, .33, .53), .026, .085),
                                   ((.262, -.3, .1), (.262, -.38, .53), .026, .07)])
        slats(m, .5, [(.44, .29), (.42, .36), (.36, .385), (-.1, .245)], 6, .084, .02, "paint", (tint,))
        timber(m, [((-.3, -.345, .5), (.3, -.345, .5), .06, .026), ((-.24, -.14, .22), (.24, -.14, .22), .03, .07)], tint=tint)
        with m.at(0, -.12, .2, turn=180, tip=-24):
            for k in range(-3, 4):
                with m.at(k * .066, m.rnd(-.001, .001), 0, lean=k * 2.6):
                    plate(m, "paint", arch(.068, .76 - .018 * k * k, .79 - .018 * k * k, 4), .02, tint=tint, vary=.06)
                    chipped(m, (0, 0, .1), (0, 0, .76 - .018 * k * k), (1, 0, 0), .066, 0)
        for s in (-1, 1):
            arm = np.array([(-.05, -.42), (.045, -.42), (.062, .1), (.075, .38), (.05, .43), (-.06, .43), (-.075, .36)])
            with m.at(s * .3, 0, .553, tip=-90):
                plate(m, "paint", (arm * (s, 1))[::s], .022, tint=tint, vary=.06), chipped(m, (0, 0, -.4), (0, 0, .41), (1, 0, 0), .09, 0, .8)
        if pillow:
            cloth.cushion(m, 0, -.13, .5, .38, .32, .11, tint=pillow, tip=-64)


def hammock(m, a=(-2., 0, 1.5), b=(2., 0, 1.5), low=.5, wide=1.2, tint="red", second="cream", what="plain", pillow="teal", posts=False):
    """A striped hammock slung from a to b, its ends gathered by cords to rings, its middle low above the frame's floor. 900 triangles, 1,600 with posts."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    line, side = hang(a, b, (a[2] + b[2]) / 2 - low, 60), unit(np.array([a[1] - b[1], b[0] - a[0], 0]))
    u, v = np.meshgrid(np.linspace(0, 1, 15), np.linspace(-1, 1, 13), indexing="ij")
    mid, full = line[np.round(14 + 32 * u).astype(int)], np.sin(u * math.pi)
    turn, ends = v * (.95 + .25 * full), np.abs(2 * u - 1) ** 3
    deep = wide * (.46 + .54 * full ** .8) / 2.2
    p = mid + side * (deep * np.sin(turn) + .01 * np.sin(v * 25) * ends)[..., None]
    p[..., 2] += deep * (1 - np.cos(turn)) * (.75 + .25 * ends) + ends * .018 * np.cos(v * 22) + .012 * np.sin(u * 9 + v * 4)
    cloth.sheet(m, p, what, tint, second, "down" if what == "plain" else None, fold=.16)
    for row, end, ring in ((p[0], a, line[5]), (p[-1], b, line[-6])):
        for q in row:
            rod(m, "rope", ring, q, .0035, 3, end="none")
        rope(m, np.concatenate([row[:1], row[1:-1:2], row[-1:]]), .008, 4)
        hoop(m, ring, b - a, .03, .006, "iron", 9, "silver"), rope(m, [ring, end], .009, 5)
        if posts:
            out = unit(end - ring) * (1, 1, 0) * .07
            post(m, "dock", *(end + out)[:2], -.4, end[2] + .22, .12)
            loop = np.linspace(0, 6 * math.pi, 31)
            rope(m, np.stack([end[0] + out[0] + .088 * np.cos(loop), end[1] + .088 * np.sin(loop), end[2] - .03 + .012 * loop / math.pi], -1), .009, 5)
    if pillow:
        cloth.cushion(m, *(p[2, 6] + (0, 0, .03)), .5, .3, .12, tint=pillow, turn=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + 90, tip=18)


def lounger(m, x=0., y=0., z=0., turn=0., tint="white", pad="yellow", up=38., towel=None, plain=False):
    """A sun lounger with its foot to +y and its back raised up degrees. pad None leaves the straps bare. 950 triangles, plain 840."""
    c, s, hinge, straps = math.cos(math.radians(up)), math.sin(math.radians(up)), -.28, 9 if plain else 18
    path = [(.96, .3), (hinge, .3), (hinge - .72 * c, .3 + .72 * s)]
    with m.at(x, y, z, turn=turn):
        for side in (-.31, .31):
            tube(m, "steel", bend([(side, .97, .285), (side, -.92, .285)], .1), .016, 6, tint=tint)
            tube(m, "steel", [(side * .9, hinge, .29), (side * .9, *path[-1])], .014, 6, tint=tint)
            tube(m, "steel", bend([(side, .74, .28), (side, .8, .01), (side, .62, .01), (side, .62, .28)], .05, 2), .013, 5, tint=tint)
            tube(m, "steel", bend([(side, -.62, .28), (side, -.7, .01), (side, -.5, .01), (side, -.5, .28)], .05, 2), .013, 5, tint=tint)
            rod(m, "steel", (side * .9, hinge - .5 * c, .3 + .5 * s), (side * .9, -.75, .29), .009, 5, tint=tint)
        slats(m, .57, path, straps, 1.3 / straps, .008, "plastic", (tint,), bevel=0)
        for k in range(5) if pad else ():                           # three pads on the seat, two up the back
            lift, back, far = .008 + .012 * (k % 2), k > 2, k * .385 + hinge - .76
            spot = (hinge - far * c + lift * s, .3 + far * s) if back else (.76 - k * .385, .3)
            cloth.cushion(m, 0, spot[0], spot[1] + lift, .6, .39, .075, tint=pad, tip=-up * back, soft=.2, pinch=.01, plain=True)
        if towel:                                                   # it lies on the pads, millimetres above them, and hangs down beside them
            q, y = np.meshgrid((-.345, -.315, -.22, -.08, .08, .22, .315, .345), np.linspace(.62, -.26, 9))
            lie = np.array([386, 400, 401, 403, 393, 389, 390, 388, 418])[:, None] / 1000 - np.interp(np.abs(q), (.08, .22, .315, .345), (0, .002, .03, .075))
            cloth.sheet(m, np.stack([q, y, lie + .002 * np.sin(q * 11 + y * 9)], -1), "plain", towel, "white", "ends")


def cafe_table(m, x=0., y=0., z=0., r=.36, high=.74, tint="white", foot="black", cover=None):
    """A round table on an iron foot. cover names a cloth to spread over it, such as "gingham". 690 triangles, 850 with its cloth."""
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, "steel", [(0, high - .03), (r - .008, high - .03), (r, high - .022), (r, high - .006), (r - .008, high), (0, high)], seg=22, limit=30, tint=tint)
        lathe(m, "iron", [(.05, .1), (.05, .16), (.026, .2), (.022, .4), (.034, .44), (.022, .48), (.024, high - .1), (.12, high - .034)], seg=9, limit=50, tint=foot)
        for k in range(4):
            with m.at(turn=90 * k):
                tube(m, "iron", bend([(.03, 0, .15), (.12, 0, .16), (.24, 0, .02), (.3, 0, .012)], .08), np.linspace(.021, .015, 10), 5, tint=foot)
        if cover:
            cloth.tablecloth(m, r * 2, z=high, drop=.26, what=cover, round_=True)


def picnic_table(m, x=0., y=0., z=0., w=1.8, turn=0., tints=("yellow", "royal"), legs="silver", plain=False):
    """A picnic table with its benches, planks in two paints, bolted together. 1,100 triangles, plain 740."""
    with m.at(x, y, z, turn=turn):
        slats(m, w, [(.37, .745), (-.37, .745)], 5, .14, .036, "paint", tints)
        for s in (-1, 1):
            slats(m, w, [(s * .58 + .14, .445), (s * .58 - .14, .445)], 2, .135, .036, "paint", tints[::s])
            a = s * (w / 2 - .3)
            timber(m, [((a, -.35, .682), (a, .35, .682), .038, .085), ((a, -.71, .382), (a, .71, .382), .038, .085)] +
                   [((a - s * .0385, c * .24, .715), (a - s * .0385, c * .62, -.01), .038, .09) for c in (-1, 1)] + [((a - s * .05, 0, .36), (s * .12, 0, .705), .07, .038)], tint=legs)
            if not plain:
                bolts(m, [(a + s * .019, c * (.27 + .15 * k), .665 - .29 * k) for c in (-1, 1) for k in (0, 1)], (s, 0, 0), .01, plain=True)
                bolts(m, [(a, c, .764) for c in (-.296, -.148, 0, .148, .296)], (0, 0, 1), .007, plain=True)


def bar_stool(m, x=0., y=0., z=0., high=.75, turn=0., tint="teal", legs="varnish", back=True):
    """A high stool with a low curved back, for a counter with its front to +y. 520 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "plastic", [(0, high - .04), (.155, high - .04), (.175, high - .03), (.172, high - .006), (.15, high), (0, high - .008)], seg=16, limit=40, tint=tint)
        for c, d in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            foot, head = np.array([c * .2, d * .2, 0]), np.array([c * .115, d * .115, high - .035])
            rod(m, legs, foot, head, .016, 7, taper=1.15)
            for spot in (foot + (head - foot) * (t + .06 * (c == d)) for t in (.22, .48)):          # rungs to the next leg
                rod(m, legs, spot, (-spot[1], spot[0], spot[2]), .01, 6)
        if back:
            bow = [(.17 * math.cos(a), -.06 + .17 * math.sin(a), high + .24) for a in np.radians(np.linspace(195, 345, 8))]
            sweep(m, "plastic", [(-.009, -.045), (.009, -.045), (.009, .045), (-.009, .045)], bow, smooth=True, tint=tint)
            for k in (1, 3, 4, 6):
                rod(m, legs, np.array(bow[k]) * (.85, .85, 0) + (0, 0, high - .02), np.array(bow[k]) - (0, 0, .04), .009, 6)


def market_table(m, x=0., y=0., z=0., w=1.9, d=.8, turn=0., skirt="bluecheck", goods=("orange", "lime", "red"), tint=None, plain=False):
    """A stall: boards on trestles, a gathered skirt round its front, and sloping trays of fruit in the paints of goods. 550 triangles, 770 more a tray. With
    plain=True 200 and 250 to 670 a tray, all single fruit of market.KINDS, like papaya or avocado."""
    from . import market
    if plain:
        return market.stall(m, x, y, z, turn, w, d, goods, skirt, tint, plain=True)
    with m.at(x, y, z, turn=turn):
        slats(m, w, [(d / 2, .765), (-d / 2, .765)], 5, d / 5 - .006, .028, "dock", (tint,))
        a = w / 2 - .25
        timber(m, both=[((a, c * .1, .74), (a, c * .36, 0), .04, .06) for c in (-1, 1)] + [((a, -.26, .3), (a, .26, .3), .03, .05)], stuff="dock", tint=tint)
        if skirt:
            t = np.linspace(0, 1, round(w / .07) + 1)
            cloth.sheet(m, [[(w * (.5 - c), d / 2 + .03 + (.008 + .02 * k) * math.cos(c * w * 45), .785 - .24 * k) for c in t] for k in range(4)], skirt)
        for k, paint in enumerate(goods):
            wide = w / len(goods) - .05
            with m.at((k - (len(goods) - 1) / 2) * w / len(goods), .02, .84, tip=-13):
                box(m, "bare", (-wide / 2, -.3, -.03), (wide / 2, .3, -.01), bevel=0)
                timber(m, [((-wide / 2, c, .02), (wide / 2, c, .02), .014, .1) for c in (-.3, .3)], [((wide / 2, -.3, .02), (wide / 2, .3, .02), .014, .1)], "bare", None)
                market.skin(m, wide - .03, .57, paint)


def shelving(m, x=0., y=0., z=0., w=1.1, high=1.7, d=.36, n=4, turn=0., stuff="dock", tint=None, goods=(("carton",), ("jar", "carton"), ("jar",), ()), plain=False):
    """A rack of n shelves with a boarded back. goods says what stands on each, from the bottom up, in the kinds rooms.row() knows. 700 triangles bare, 1,500 stocked; plain 420 and 900."""
    from .rooms import row
    with m.at(x, y, z, turn=turn):
        timber(m, both=[((w / 2, c, 0), (w / 2, c, high), .07, .05) for c in (-d / 2, d / 2)], stuff=stuff, tint=tint, bevel=0 if plain else .004)
        slats(m, w, [(-d / 2 - .034, .1), (-d / 2 - .034, high)], n * 2, (high - .1) / n / 2 - .006, .014, stuff, (tint,), bevel=0)
        for k, c in enumerate(np.linspace(.16, high - .06, n)):
            slats(m, w - .07, [(d / 2 + .03, c), (-d / 2, c)], 3, d / 3, .026, stuff, (tint,), bevel=0 if plain else .004)
            timber(m, both=[((w / 2 - .045, -d / 2, c - .042), (w / 2 - .045, d / 2, c - .042), .022, .055)], stuff=stuff, tint=tint, bevel=0)
            if goods and goods[k % len(goods)]:
                with m.at(0, 0, c + .016, turn=180):
                    row(m, .08 - w / 2, w / 2 - .1, 0, 0, goods[k % len(goods)], .27, 6, plain=plain)


def cool_box(m, x=0., y=0., z=0., w=.62, turn=0., tint="royal", lid="white"):
    """A cool box with a pale lid, a label and a swinging handle. 380 triangles."""
    with m.at(x, y, z, turn=turn, size=w / .62):
        box(m, "plastic", (-.285, -.17, 0), (.285, .17, .3), bevel=.03, tint=tint)
        box(m, "plastic", (-.31, -.19, .29), (.31, .19, .385), bevel=.024, tint=lid), box(m, "plastic", (-.23, -.13, .38), (.23, .13, .396), bevel=.012, hide="b", tint=lid)
        box(m, "plastic", (-.15, .165, .1), (.15, .175, .2), bevel=.004, hide="k", tint=lid)
        tube(m, "plastic", bend([(-.3, 0, .26), (-.325, .02, .26), (-.325, .215, .235), (.325, .215, .235), (.325, .02, .26), (.3, 0, .26)], .05), .011, 6, tint=lid)


def barbecue(m, x=0., y=0., z=0., turn=0., kind="kettle", tint=None):
    """Something to grill on: kettle (round, on three legs, its lid hung on the rim, 1,800 triangles) or drum (half an oil drum on a stand, lid up, 980)."""
    with m.at(x, y, z, turn=turn):
        (_kettle if kind == "kettle" else _drum)(m, tint or ("red" if kind == "kettle" else "rust"))


def _bars(m, half, reach, z, gap=.035):
    for c in np.arange(-half, half + .001, gap):
        rod(m, "chrome", (c, -reach(c), z), (c, reach(c), z), .003, 3, end="none", tint="silver")


def _kettle(m, tint):
    a, lift = np.radians(np.linspace(-82, 0, 7)), np.radians(np.linspace(0, 90, 7))
    lathe(m, "plastic", np.stack([.29 * np.cos(a), .76 + .2 * np.sin(a)], -1), seg=20, limit=60, tint=tint)
    lathe(m, "plastic", np.stack([.283 * np.cos(a), .76 + .19 * np.sin(a)], -1)[::-1], seg=20, limit=60, tint="charcoal")
    lathe(m, "plastic", [(.283, .76), (.298, .758), (.298, .768), (.283, .768), (.283, .76)], seg=20, tint=tint)
    lathe(m, "rubber", [(.27, .64), (.16, .675), (0, .68)], seg=14, limit=60), _bars(m, .26, lambda c: math.sqrt(.283 ** 2 - c * c), .755)
    with m.at(0, -.36, .74, tip=72):                                # the lid hangs on the rim behind
        lathe(m, "plastic", [(.29, 0), *np.stack([.295 * np.cos(lift), .17 * np.sin(lift)], -1)], seg=20, limit=60, tint=tint)
        lathe(m, "plastic", np.stack([.29 * np.cos(lift), .165 * np.sin(lift)], -1)[::-1], seg=20, limit=60, tint="charcoal")
        tube(m, "varnish", bend([(-.07, 0, .16), (-.07, 0, .215), (.07, 0, .215), (.07, 0, .16)], .03), .011, 6)
    for k in range(3):
        c, s = math.cos(.52 + k * 2.094), math.sin(.52 + k * 2.094)
        rod(m, "steel", (c * .17, s * .17, .61), (c * .33, s * .33, .07 * (k < 2)), .012, 6, tint="silver")
        if k < 2:
            with m.at(c * .345, s * .345, .08, turn=math.degrees(.52 + k * 2.094), lean=90):
                lathe(m, "rubber", [(0, -.02), (.06, -.018), (.08, -.015), (.08, .015), (.06, .018), (0, .02)], seg=12)
    lathe(m, "steel", [(0, .36), (.13, .37), (.15, .4), (.145, .4), (.12, .378), (0, .37)], seg=14, tint="silver")
    tube(m, "varnish", bend([(.29, -.07, .74), (.37, -.07, .74), (.37, .07, .74), (.29, .07, .74)], .03), .011, 6)


def _drum(m, tint, r=.29, long=.88, high=.84):
    ribs = [(r, -long / 2)] + [(r + d, c) for s in (-.15, .15) for c, d in ((s - .02, 0), (s, .014), (s + .02, 0))] + [(r, long / 2)]
    for z, y, tip, half in ((high, 0, 0, -90), (high + .012, -r, 78, 90)):      # the half that holds the fire, and the one it is hinged to
        with m.at(0, y, z, tip=tip), m.at(0, r * (half > 0), 0, lean=90):
            lathe(m, "rust", [(0, -long / 2)] + ribs + [(0, long / 2)], seg=12, first=half, sweep=180, tint=None if tint == "rust" else tint)
            lathe(m, "rust", [(0, long / 2 - .008), (r - .008, long / 2 - .008), (r - .008, .008 - long / 2), (0, .008 - long / 2)], seg=12, first=half, sweep=180, tint="charcoal")
        with m.at(0, y, z, tip=tip), m.at(0, r * (half > 0)):                   # the thickness of its sheet, all round the cut
            a, b, t, way = long / 2, r, .008, 1 if half < 0 else -1
            m.quads("rust", [[(u, v, 0), (w, v, 0), (w, q, 0), (u, q, 0)][::way] for u, v, w, q in ((-a, -b, a, t - b), (-a, b - t, a, b), (-a, t - b, t - a, b - t), (a - t, t - b, a, b - t))], tint="charcoal")
    timber(m, [((-long / 2, c, high - .005), (long / 2, c, high - .005), .03, .03) for c in (r, -r)], stuff="steel", tint="charcoal", bevel=0,
           both=[((long / 2 - .1, c * .3, high - .1), (long / 2 - .1, -c * .3, 0), .03, .03) for c in (-1, 1)] + [((long / 2 - .1, -.2, .18), (long / 2 - .1, .2, .18), .03, .03)])
    _bars(m, long / 2 - .03, lambda c: r - .01, high - .012, .045)
    i, j = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 15), indexing="ij")
    m.grid("rubber", np.stack([j * (long / 2 - .02), i * .24, high - .13 + .03 * np.sin(i * 9 + j * 17) * np.cos(j * 23)], -1))
    slats(m, long - .1, [(r + .19, high - .03), (r + .02, high - .03)], 2, .08, .02, "dock", (None,))
    rod(m, "rust", (long / 2 - .1, -r - .1, high + .1), (long / 2 - .1, -r - .1, high + .75), .045, 9), rod(m, "varnish", (-.15, -.19, high + .6), (.15, -.19, high + .6), .012, 6)


def bed(m, x=0., y=0., z=0., w=1.5, turn=0., frame="varnish", cover="quilt", tint=None, sheets="white"):
    """A made bed, its foot to +y: frame, mattress, two pillows and a cover hanging over its sides. 760 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, frame, (-w / 2, -1, .2), (w / 2, 1, .32)), box(m, frame, (-w / 2 - .03, -1.05, .1), (w / 2 + .03, -1, 1.05), bevel=.015)
        timber(m, both=[((w / 2 - .05, c, 0), (w / 2 - .05, c, .2), .07, .07) for c in (-.94, .94)], stuff=frame, tint=None)
        cloth.cushion(m, 0, 0, .32, w - .03, 1.97, .2, tint=sheets, soft=.1, pinch=0)
        for s in (-1, 1):
            cloth.cushion(m, s * w / 4, -.74, .5, w / 2 - .08, .44, .15, tint=sheets, turn=m.rnd(-5, 5), tip=9)
        across = [(-w / 2 - .035, .2), (-w / 2 - .03, .4), (-w / 2 + .01, .53), (-w / 4, .545), (0, .55), (w / 4, .545), (w / 2 - .01, .53), (w / 2 + .03, .4), (w / 2 + .035, .2)]
        cloth.sheet(m, [[(a + .012 * math.sin(k * 1.7 + j) * (b < .5), 1.03 - .22 * max(k - 1, 0) + .02 * (k == 0), b - .25 * (k == 0) * (b > .3)) for j, (a, b) in enumerate(across)][::-1]
                        for k in range(8)][::-1], cover, tint)


def sofa(m, x=0., y=0., z=0., w=1.8, turn=0., tint="sand", pillows=("teal", "coral"), what="plain"):
    """A sofa with loose cushions, soft enough to glimpse from a doorway. 1,200 triangles."""
    with m.at(x, y, z, turn=turn):
        for lo, hi in (((-w / 2, -.42, .1), (w / 2, .36, .28)), ((-w / 2, -.42, .28), (w / 2, -.28, .74)), ((-w / 2, -.42, .28), (.18 - w / 2, .36, .58)), ((w / 2 - .18, -.42, .28), (w / 2, .36, .58))):
            box(m, "canvas", lo, hi, bevel=.035, tint=tint)
        timber(m, both=[((w / 2 - .07, c, 0), (w / 2 - .07, c, .1), .05, .05) for c in (-.36, .3)], stuff="varnish", tint=None)
        one = (w - .38) / round(w / .8)
        for at in (np.arange(round(w / .8)) + .5) * one - (w - .38) / 2:
            cloth.cushion(m, at, .06, .27, one, .68, .17, what, tint, soft=.2, pinch=.01), cloth.cushion(m, at, -.15, .62, one, .42, .17, what, tint, soft=.3, pinch=.02, tip=-76)
        for s, paint in zip((-1, 1), pillows):
            cloth.cushion(m, s * (w / 2 - .36), .0, .58, .4, .4, .13, tint=paint, turn=m.rnd(-12, 12), tip=-66)


def rug(m, x=0., y=0., z=0., w=2., d=1.35, turn=0., what="kilim", tint=None, second=None, stripes=None, fringe="cream"):
    """A rug lying not quite flat: kilim, ragrug, or "burlap" in "straw" for a beach mat. 410 triangles, 190 without a fringe."""
    s, t = np.meshgrid(np.linspace(-1, 1, 13), np.linspace(1, -1, 9))
    p = np.stack([s * w / 2, t * d / 2 * (1 + .012 * np.sin(s * 5)), .0105 + .0035 * np.sin(s * 9 + t * 5) + .0035 * np.sin(t * 11 - s * 4)], -1)
    with m.at(x, y, z, turn=turn):
        if what == "kilim":                                         # the picture is a quarter of it, mirrored both ways
            cloth.lay(m, p, cloth._quads(9, 13), np.stack([np.abs(s), np.abs(t)], -1), what, tint, fold=0)
        else:
            cloth.sheet(m, p, what, tint, second, stripes, fold=0)
        for k in (-1, 1) if fringe else ():
            edge = np.linspace(-d / 2, d / 2, 2 * round(d / .05) + 1)[::k]
            cloth.sheet(m, [[(k * (w / 2 + far * (.05 + .02 * (j % 2))), c, .0105 - .007 * far) for j, c in enumerate(edge)] for far in (0, 1)], "plain", fringe, fold=0, tile=.3)


def umbrella(m, x=0., y=0., z=0., r=1.3, high=2.45, kind="round", tints=("coral", "butter"), up=True, pole="white", foot=True, turn=0., lean=0., plain=False):
    """A garden umbrella. kind: round (eight gores and a scalloped edge), square, or thatch. up=False furls it. 860 triangles, plain 300, furled 800, thatch 1,600."""
    with m.at(x, y, z, turn=turn, lean=lean):
        if kind == "thatch":
            from .roofs_more import thatch
            post(m, "bare", 0, 0, -.3, high - .2, .1, bevel=.025, tint="sand"), thatch(m, r * 1.5, 0, high - .8, r * .52, "cone", r * .25, plain=plain)
            return
        rod(m, "varnish" if pole is None else "steel", (0, 0, .05), (0, 0, high + .03), .02, 8, tint=pole)
        lathe(m, "varnish", [(.012, 0), (.03, .03), (.018, .06), (0, .08)], 0, 0, high, 7, limit=70)
        if foot:
            lathe(m, "concrete", ([(.045, .05)] if lean else [(.25, 0), (.25, .05), (.21, .085), (.045, .09)]) + [(.045, .3), (0, .3)], seg=14)
        (_spread if up else _furled)(m, r, high, kind == "square", tints, plain)
    if foot and lean and kind != "thatch":                          # the pole leans, its foot lies flat on the ground
        lathe(m, "concrete", [(.25, 0), (.25, .05), (.21, .085), (0, .09)], x, y, z, seg=14)


def _spread(m, r, top, square, tints, plain=False):
    """An umbrella's cloth stretched over its ribs, sinking a little between them, with a valance and a small cap to let the wind out."""
    a, n = np.radians(45 * np.arange(9)), 2 if plain else 4
    far = r / (np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) if square else 1)
    tips, head, down = np.stack([far * np.cos(a), far * np.sin(a), 0 * a], -1), np.array([0, 0, top]), np.array([0, 0, r])
    t, u = np.linspace(.04, 1, n + 1)[:, None, None], np.linspace(0, 1, n + 1)[None, :, None]
    hem = np.zeros((n + 1, 3)) + (0, 0, .1) if square else np.array([(0, 0, .07 + .075 * math.sin(math.pi * v) ** .6) for v in u[0, :, 0].clip(0, 1 - 1e-9)])
    for k in range(8):
        gore = (tips[k] * (1 - u) + tips[k + 1] * u) * t + head - down * (.3 * t ** 1.2 + .035 * np.sin(math.pi * u) * t)
        cloth.sheet(m, np.concatenate([gore, gore[-1:] * (1.005, 1.005, 1) - hem]), "plain", tints[k % len(tints)], fold=.05)
        cloth.sheet(m, [[tips[k + j] * share + head + (0, 0, up) for j in (0, 1)] for share, up in ((.045, .06), (.25, -.02 * r))], "plain", tints[0], fold=0)
    if not plain:
        _ribs(m, tips[:8], r, head)


def _ribs(m, tips, r, head):
    """What holds an umbrella's cloth up, seen from below: ribs, and struts from a collar on the pole."""
    lathe(m, "varnish", [(.02, -.04), (.04, -.03), (.04, .03), (.02, .04)], 0, 0, head[2] - r * .55, 8)
    for tip in tips:
        mid = tip * .52 + head - (0, 0, .137 * r + .025)
        for a, b in ((head - (0, 0, .05), mid), (mid, tip + head - (0, 0, .3 * r + .025)), (head - (0, 0, r * .55), mid)):
            beam(m, "varnish", a, b, .012, .016, bevel=0)


def _furled(m, r, top, square, tints, plain=False):
    """The same umbrella shut: its gores folded round the pole and tied with a strap."""
    t, a = np.meshgrid(np.linspace(0, 1, 6 if plain else 10), np.linspace(0, 2 * math.pi, 17 if plain else 33), indexing="ij")
    far = np.interp(t, (0, .05, .45, .62, .68, .74, 1), (.02, .05, .1, .1, .062, .1, .14)) * (1 + (.16 + .2 * t) * np.cos(8 * a + .6 * np.sin(t * 5)))
    p = np.stack([far * np.cos(a + .25 * t), far * np.sin(a + .25 * t), top - .01 - t * r * 1.06 + .05 * t ** 6 * np.cos(8 * a)], -1)
    gore = np.arange((t.shape[0] - 1) * (t.shape[1] - 1)) % (t.shape[1] - 1) // (2 if plain else 4) % 2
    cloth.lay(m, p, cloth._quads(*t.shape), np.stack([a / math.pi * 4, 1 - t], -1), "plain", tints[0], tints[-1], gore, fold=.2)
    lathe(m, "canvas", [(.072, -.02), (.076, 0), (.072, .02)], 0, 0, top - r * .72, 10, limit=90, tint="white")


def patio_heater(m, x=0., y=0., z=0., high=2.2, tint="silver"):
    """A gas heater with a tin hat, for terraces on cool nights. 550 triangles."""
    with m.at(x, y, z):
        lathe(m, "steel", [(.24, 0), (.24, .03), (.2, .05), (.2, .72), (.17, .77), (.03, .79), (.03, high - .42), (.07, high - .4), (.08, high - .38), (0, high - .38)], seg=14, tint=tint)
        lathe(m, "iron", [(.075, high - .38), (.085, high - .36), (.085, high - .2), (.1, high - .18), (.1, high - .15), (0, high - .1)], seg=12, tint="black")
        lathe(m, "zinc", [(0, high - .06), (.4, high - .09), (.43, high - .12), (.435, high - .1), (.4, high - .07), (.1, high + .03), (0, high + .04)], seg=20, limit=50)


def lifeguard_chair(m, x=0., y=0., z=0., turn=0., high=1.8, tint="white", trim="red", shade=("red", "white"), ring=True):
    """A lifeguard's high chair of bolted timber with a ladder up its front, a footboard, an umbrella and a ring. 1,900 triangles."""
    with m.at(x, y, z, turn=turn):
        legs = [((.54, .55, -.1), (.37, .3, high + .28), .07, .11), ((.54, -.62, -.1), (.37, -.36, high + .72), .07, .11)]
        arms = [((.38, .44, high + .3), (.38, -.46, high + .3), .13, .035), ((.461, .44, high - .12), (.451, -.5, high - .12), .035, .12), ((.54, .5, .45), (.47, -.47, high - .25), .03, .09), ((.54, -.56, .45), (.47, .37, high - .25), .03, .09)]
        timber(m, [((-.6 + c * .05, .57 - c * .13, c), (.6 - c * .05, .57 - c * .13, c), .035, .1) for c in np.arange(.35, high - .5, .34)] +
               [((-.42, .5, high - .42), (.42, .5, high - .42), .2, .03), ((-.44, -.56, .6), (.44, -.43, high - .2), .03, .07)], legs + arms, tint=tint)
        slats(m, .68, [(.34, high), (-.36, high - .04)], 6, .1, .025, "paint", (tint,)), slats(m, .76, [(-.33, high + .28), (-.38, high + .7)], 3, .115, .022, "paint", (trim, tint))
        for s in (-1, 1):
            bolts(m, [(s * .479, .32, high - .12), (s * .478, -.37, high - .12), (s * .556, -.54, .465), (s * .556, .48, .465)], (s, 0, 0), .016, plain=True)
        if shade:
            rod(m, "steel", (.3, -.42, high - .3), (.3, -.42, high + 1.55), .018, 7, tint="white")
            with m.at(.3, -.42, high, lean=-8):
                _spread(m, .95, 1.55, False, shade, plain=True)
        if ring:
            from .marine import lifebuoy
            with m.along((.56, 0), (.56, 1)):
                lifebuoy(m, 0, high - .62, 0, r=.34)
