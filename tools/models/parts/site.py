"""What workmen bring and leave about: step ladder, paint tins, scaffold, mixer, blocks, heaps of sand, iron for concrete, cones and tape, a sheet over a leaking roof. And
what is carried out when a house is cleared, a mattress, a door off its hinges, and what an opening is closed with: boarded_up.

Things on the ground face +y and stand on z. scaffold, mattress, loose_door and boarded_up are drawn in a wall's own frame, where outside is -y; roof_sheet in the frame of a
roof's plane (with roofs.laid(m, slope)). Sawhorses, planks and storm wreckage are in household_more, pallets, drums, tyres and skips in yard_more, rubble in ruins,
spades, cement sacks, toolboxes and barriers in props.
"""
import math

import numpy as np

from shop.colour import shade
from shop.solids import beam, box, lathe, plate, rod, tube

from . import cloth, household, wear  # noqa: F401 (household brings the stuff tin)
from .fittings import hang, loop
from .modern import bars

PINE = "#c8ab7c"


def stepladder(m, x=0., y=0., z=0., turn=0., high=1.55, tint=PINE, stuff="bare", shut=False):
    """A wooden step ladder, its treads to +y; shut=True folds it, to lean it on something inside m.at(tip=-8). 180 triangles."""
    look, out = dict(bevel=0, tint=tint), .02 if shut else .3
    n = max(3, round(high / .27))
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            beam(m, stuff, (s * .25, out, 0), (s * .18, 0, high), .07, .025, up=(0, 1, .2), **look)
            beam(m, stuff, (s * .235, -out * 1.3 - .03, 0), (s * .17, -.05, high - .05), .045, .022, up=(0, -1, .2), **look)
        for t in np.arange(1, n) / n:
            box(m, stuff, (-.245 + .07 * t, out * (1 - t) - .05, high * t - .012), (.245 - .07 * t, out * (1 - t) + .07, high * t + .012), **look)
        box(m, stuff, (-.22, -.11, high), (.22, .11, high + .03), **look)
        beam(m, stuff, (-.215, -out * .85 - .05, high * .35), (.215, -out * .85 - .05, high * .35), .04, .018, up=(0, -1, .2), **look)
        if not shut:
            for s in (-1, 1):
                rod(m, "iron", (s * .2, out * .62, high * .4), (s * .2, -out * .8, high * .4), .006, 3, end="none", tint="black")


def paint_tins(m, spots=((0., 0., 0.),), paints=("#f6f6f2", "#d9a441", "#7fa5a0"), r=.085, h=.19, shut=False, handle=True):
    """Paint tins at spots, open and with a run down the side, or shut; each holds the next of paints. 130 triangles each."""
    for k, (x, y, z) in enumerate(spots):
        tint = paints[k % len(paints)]
        with m.at(x, y, z + .002, turn=m.rnd(0, 360)):
            lathe(m, "tin", [(r, 0), (r, h), (r - .008, h + .004)] + ([(r - .012, h - .002), (0, h - .002)] if shut else [(r - .012, h - .004), (r - .012, h - .04)]), seg=9, limit=40, tint="silver")
            if not shut:
                lathe(m, "gloss", [(r - .01, h - .035), (0, h - .035)], seg=9, tint=tint)
            lathe(m, "paint", [(r + .0015, h * .2), (r + .0015, h * .76)], seg=9, tint=tint)
            run, flat = h * m.rnd(.3, .75), r * math.cos(math.pi / 9) + .003
            with m.at(turn=10):                                         # in the middle of one of its nine sides
                m.quads("gloss", [[(w, flat, h - a), (-w, flat, h - a), (-w, flat, h), (w, flat, h)] for w, a in ((.016, run * .6), (.007, run))], tint=tint)
            if handle:
                a = np.linspace(0, math.pi, 5)                          # fallen down over one side
                tube(m, "iron", np.stack([-np.cos(a) * r, 1.1 * r * np.sin(a), h * .82 - .8 * r * np.sin(a) ** .5], -1), .0025, 3, tint="silver")


def scaffold(m, long=6., lifts=(2., 4.), bays=3, deep=.95, gap=.28, tint="silver", boards=3, ladder=True, head=1.1, foot=0., toe=True):
    """A scaffold of steel tube before a wall, in its frame from x = 0 to long: boards at the height of each of lifts, rails, a brace in each, a ladder. 1,000 triangles with
    two lifts. gap is how far its inner tubes stand off the wall, head how far it goes on over the last boards, toe a board on edge. tint="rust" for an old one."""
    look = dict(tint={"rust": "#9a5a3c"}.get(tint, tint))
    xs, near, far, top = np.linspace(.05, long - .05, bays + 1), -gap, -gap - deep, lifts[-1] + head
    for k, x in enumerate(xs):
        for y, high in ((near, top - .4), (far, top + .12 * (k % 2))):
            rod(m, "steel", (x, y, foot + .02), (x, y, high), .025, 5, **look)
            box(m, "steel", (x - .075, y - .075, foot), (x + .075, y + .075, foot + .02), 0, 9., "b", **look)
        for z in lifts:
            rod(m, "steel", (x, near + .12, z - .06), (x, far - .1, z - .06), .023, 5, **look)
    for k, z in enumerate(lifts):
        below, i = lifts[k - 1] if k else foot, k % bays                                                  # one brace a lift, this way and that
        rod(m, "steel", (xs[i + 1 - k % 2], far - .05, below + .1), (xs[i + k % 2], far - .05, z - .1), .022, 5, **look)
        _lift(m, long, z, near, far, boards, toe, look)
    if ladder:
        _rungs(m, (xs[1] + .22, far - .48, foot), (xs[1] + .22, far - .05, lifts[0] + .95))


def _lift(m, long, z, near, far, boards, toe, look):
    """One storey of a scaffold: the tubes along it, two rails, its boards, which lap over each other, and one on edge."""
    for y, up in ((near, -.11), (far + .05, -.11), (far + .05, .5), (far + .05, 1.)):
        rod(m, "steel", (-.1, y, z + up), (long + .1, y, z + up), .023, 5, **look)
    wide = (near - far - .06) / boards
    for k in range(boards):
        a, b = near - .05 - k * wide, near - .05 - (k + .93) * wide
        cut, slip = m.rnd(.35, .65) * long, m.rnd(-.12, .12)
        for p, q, lift in ((-.18 + slip, cut, 0), (cut - .3, long + .18 + slip, .042)):
            box(m, "dock", (p, b, z - .035 + lift), (q, a, z + .005 + lift), 0, 3., tint=m.pick(("#d9c8ab", "#c2b194", "#cdbb98")), vary=.05)
    if toe:
        box(m, "dock", (-.1, far + .01, z + .05), (long + .1, far + .035, z + .2), 0, 3., tint="#c2b194")


def _rungs(m, a, b, wide=.38, tint=PINE):
    """A builder's ladder from a to b, leaning on whatever is there. 12 triangles a rung."""
    a, b, across = np.asarray(a, float), np.asarray(b, float), np.array([wide, 0, 0])
    for s in (0, 1):
        beam(m, "bare", a + across * s, b + across * s, .03, .06, up=(1, 0, 0), bevel=0, tint=tint)
    for t in np.linspace(.07, .95, max(3, round(np.linalg.norm(b - a) / .29))):
        rod(m, "bare", a + (b - a) * t, a + (b - a) * t + across, .014, 4, end="none", tint=tint)


def mixer(m, x=0., y=0., z=0., turn=0., tint="#e8862e", tip=40.):
    """A concrete mixer that nobody rinsed, its mouth to +y and tipped over by tip. 680 triangles."""
    grey = "#b9b3a6"
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            beam(m, "gloss", (s * .3, .24, 0), (s * .3, 0, .7), .04, .04, up=(1, 0, 0), bevel=0, tint=tint), beam(m, "gloss", (s * .3, -.24, .12), (s * .3, 0, .7), .04, .04, up=(1, 0, 0), bevel=0, tint=tint)
            with m.at(s * .36, -.24, .13, lean=90):
                lathe(m, "rubber", [(.085, -.022), (.12, -.022), (.128, 0), (.12, .022), (.085, .022)], seg=10, limit=60, tint="charcoal"), lathe(m, "gloss", [(0, -.012), (.085, -.022)], seg=10, tint=tint)
                lathe(m, "gloss", [(.085, .022), (0, .012)], seg=10, tint=tint)
        rod(m, "steel", (-.36, -.24, .13), (.36, -.24, .13), .014, 5, end="none", tint="charcoal"), beam(m, "gloss", (-.3, .17, .2), (.3, .17, .2), .035, .035, bevel=0, tint=tint)
        beam(m, "steel", (-.36, 0, .7), (.36, 0, .7), .045, .045, bevel=0, tint="charcoal"), box(m, "gloss", (.33, -.16, .44), (.52, .16, .84), .02, 9., tint=tint)
        _hand_wheel(m, -.4, .7, tint)
        with m.at(0, 0, .7, tip=-tip):
            lathe(m, "cement", [(0, -.34), (.17, -.34), (.31, -.16), (.31, .1), (.18, .42)], seg=13, limit=40, tint=grey, vary=.05), lathe(m, "iron", [(.18, .42), (.2, .425), (.2, .44), (.165, .44)], seg=13, limit=40, tint="#8f887c")
            lathe(m, "cement", [(.165, .44), (.29, .1), (.26, -.06), (0, -.08)], seg=13, limit=60, tint="#8f897d")
            lathe(m, "gloss", [(.315, -.1), (.332, -.06), (.315, -.02)], seg=13, limit=40, tint=tint)


def _hand_wheel(m, x, z, tint):
    """What a mixer's drum is tipped with."""
    a = np.linspace(0, 2 * math.pi, 11)
    loop(m, "gloss", np.stack([0 * a + x - .03, .17 * np.cos(a), z + .17 * np.sin(a)], -1), .011, 3, tint)
    for b in (0., math.pi / 2):
        rod(m, "gloss", (x - .03, -.17 * math.cos(b), z - .17 * math.sin(b)), (x - .03, .17 * math.cos(b), z + .17 * math.sin(b)), .008, 3, end="none", tint=tint)


def blocks(m, x=0., y=0., z=0., turn=0., wide=3, high=4, deep=1, missing=2, tint="#c3beb2", stuff="cement", size=(.4, .2, .2), hollow=True):
    """A stack of hollow blocks, the last course begun: 12 triangles each, and 8 for the holes of those on top. For bricks take hollow=False,
    size=(.21, .1, .065) and tint="#a8553c": the stuffs brick and redbrick are pictures of whole walls."""
    w, d, h = size
    top = {}
    with m.at(x, y, z, turn):
        for k, j, i in np.ndindex(high, deep, wide):
            if k == high - 1 and i + j * wide >= wide * deep - missing:
                continue
            top[i, j] = k
            a, b = (i - wide / 2) * (w + .012) + m.rnd(-.008, .008), (j - deep / 2) * (d + .012) + m.rnd(-.006, .006)
            box(m, stuff, (a, b, k * h + .003), (a + w, b + d, (k + 1) * h), 0, 2., tint=tint, vary=.07)
        for (i, j), k in top.items() if hollow else ():
            a, b = (i - wide / 2) * (w + .012), (j - deep / 2) * (d + .012)
            m.quads("paint", [[(a + u, b + .04, (k + 1) * h + .002), (a + u + w * .36, b + .04, (k + 1) * h + .002), (a + u + w * .36, b + d - .04, (k + 1) * h + .002),
                               (a + u, b + d - .04, (k + 1) * h + .002)] for u in (w * .1, w * .54)], tint="#3b3832")


def heap(m, x=0., y=0., z=0., wide=1.5, deep=1.2, high=.5, stuff="sand", tint=None, turn=0.):
    """Sand, gravel or earth tipped off a lorry, with a slope trodden flat on one side. 130 triangles."""
    a, rings = np.linspace(0, 2 * math.pi, 14), np.array([1, .86, .62, .36, .14, 0])
    lump = 1 + .12 * np.sin(a * 2 + m.rnd(0, 6)) + .06 * np.sin(a * 5 + m.rnd(0, 6))
    lump[-1] = lump[0]
    tall = np.array([-.04, .1, .42, .78, .97, 1.])[:, None] * (1 + .11 * np.sin(a * 3) * rings[:, None])
    with m.at(x, y, z, turn):
        net = np.stack([wide / 2 * rings[:, None] * lump * np.cos(a) + .1 * wide * tall, deep / 2 * rings[:, None] * lump * np.sin(a), high * tall], -1)
        m.grid(stuff, net, None, net[..., :2], tint=tint)


def rebar(m, a=(-1.5, 0., .02), b=(1.5, 0., .02), n=9, r=.008, tint="#8f5a3c", ties=3):
    """A bundle of iron rods for concrete from a to b, rusty, tied with wire. 14 triangles a rod, 24 a tie."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    side = np.cross(way, (0, 0, 1.)) if abs(way[2]) < .9 else np.array([1., 0, 0])
    up = np.cross(side, way)
    for k in range(n):
        row, col = divmod(k, 5)
        off = side * ((col - 2 + .5 * (row % 2)) * 2.3 * r) + up * row * 2. * r
        slip = way * m.rnd(-.12, .12)
        line = [a + off + slip, (a + b) / 2 + off * 1.3 + up * m.rnd(0, .006), b + off * m.rnd(.9, 1.8) + slip]
        tube(m, "rust", line, r, 3, tint=tint)
    for t in np.linspace(.15, .85, ties):
        mid, wide, tall = a + (b - a) * t, 2.6 * 2.3 * r, ((n - 1) // 5 + 1) * 2 * r
        ring = [mid + side * u + up * v for u, v in ((-wide, -r), (wide, -r), (wide, tall), (-wide, tall))]
        loop(m, "iron", ring, .003, 3, "charcoal")


def starter(m, x=0., y=0., z=0., high=.35, rods=.85, w=.24, tint="#b9b3a6", bent=6.):
    """The stump of a concrete column on a flat roof, its iron left long for the storey that never came. 100 triangles."""
    with m.at(x, y, z):
        box(m, "concrete", (-w / 2, -w / 2, -.02), (w / 2, w / 2, high), .012, 2., "b", tint=tint, vary=.05)
        for s in (-1, 1):
            for c in (-1, 1):
                foot = np.array([s * w * .32, c * w * .32, high - .05])
                lean = np.radians(m.rnd(-bent, bent)), np.radians(m.rnd(-bent, bent))
                end = foot + np.array([math.sin(lean[0]), math.sin(lean[1]), 1]) * (rods * m.rnd(.75, 1.05) + .05)
                tube(m, "rust", [foot, foot + (end - foot) * .5, end + (m.rnd(-.03, .03), m.rnd(-.03, .03), 0)], .008, 3, tint="#8f5a3c")


def cones(m, spots=((0., 0., 0.),), high=.7, tint="#e8602a", band="white", fallen=()):
    """Traffic cones at spots, 66 triangles each. fallen are the numbers of those that have been knocked over."""
    for k, (x, y, z) in enumerate(spots):
        h, r = high, high * .19
        with m.at(x, y, z, turn=m.rnd(0, 360)), m.at(0, 0, high * .225 if k in fallen else 0, tip=-79 if k in fallen else 0):
            box(m, "rubber", (-r * 1.3, -r * 1.3, .003), (r * 1.3, r * 1.3, .03), 0, 9., tint="charcoal")
            at = lambda v: r + (.025 - r) * v
            for lo, hi, paint in ((.03 / h, .42, tint), (.42, .66, band), (.66, .97, tint)):
                lathe(m, "plastic", [(at(lo), h * lo), (at(hi), h * hi)], seg=8, tint=paint)
            lathe(m, "plastic", [(at(.97), h * .97), (0, h * .98)], seg=6, limit=40, tint="black")


def tape(m, points=((-1.5, 0., .9), (1.5, 0., .9)), tints=("#d8331f", "white"), wide=.07, piece=.24, sag=.06, twist=1.):
    """Warning tape from point to point, striped and twisted by the wind. 4 triangles for each piece of it, 17 a metre."""
    for a, b in zip(points, points[1:]):
        n = max(2, round(math.dist(a, b) / piece))
        line = np.asarray(hang(a, b, sag, n), float)
        turn = np.cumsum(m.dice.normal(0, .35 * twist, n + 1))
        turn -= np.linspace(turn[0], turn[-1], n + 1)
        way = np.asarray(b, float) - a
        side = np.array([-way[1], way[0], 0]) / max(1e-6, math.hypot(way[0], way[1]))
        half = (np.cos(turn)[:, None] * (0, 0, 1.) + np.sin(turn)[:, None] * side) * wide / 2
        for k in range(n):
            m.both("plastic", [[line[k] - half[k], line[k + 1] - half[k + 1]], [line[k] + half[k], line[k + 1] + half[k + 1]]], thick=0., tint=tints[k % len(tints)])


def roof_sheet(m, x=0., y=0., w=2.6, h=1.9, tint="royal", laths=True, lift=.06):
    """A plastic sheet over the place where the rain came in, nailed down under two laths: in the frame of a roof's plane, x along its eave and y up the slope.
    lift is how high it lies over the plane, for tiles or ribs. 90 triangles."""
    across, up = np.linspace(0, w, max(5, round(w / .28))), np.linspace(0, h, max(4, round(h / .36)))
    a, b = m.rnd(0, 6), m.rnd(0, 6)
    net = np.array([[(x + u + m.rnd(-.025, .025), y + v + m.rnd(-.025, .025), lift + .016 * math.sin(u * 7 + v * 2 + a) + .012 * math.sin(v * 9 + b)) for u in across] for v in up])
    net[:, [0, -1], 2] -= lift * .7                                      # its edges lie down
    net[[0, -1], :, 2] -= lift * .5
    cloth.sheet(m, net, "tarp", tint)
    for v in (.16, h - .16) if laths else ():
        beam(m, "dock", (x - .06, y + v, lift + .035), (x + w + .07, y + v + m.rnd(-.04, .04), lift + .035), .07, .03, up=(0, 0, 1), bevel=0, cut=3)


# out of a house that is being cleared ----------------------------------------------------------------------------

def mattress(m, x=0., z=0., y=0., long=1.9, wide=.9, thick=.16, tint="#d9cfb9", stripe="#7f97a8", lean=12., slump=.1, lying=False, plain=False):
    """An old mattress stood on its long side against a wall at y, in the wall's frame, sagging at its corners; lying=True puts it flat on the floor at z, its middle at
    x, y. 1,000 triangles, plain 350. wide=1.4 for a double one, stripe=None without its ticking."""
    pairs, thin = 4 if plain else 8, .035
    step = np.append(np.tile([(long - pairs * thin) / (pairs + 1), thin], pairs), (long - pairs * thin) / (pairs + 1))               # broad and narrow stripes by turns
    u, v = np.meshgrid(np.append(0, np.cumsum(step)) - long / 2, np.linspace(0, wide, 5 if plain else 8))
    edge = np.clip(7 * np.minimum(.5 - np.abs(u / long), .5 - np.abs(v / wide - .5)), 0, 1)
    fat = thick * (.3 + .2 * np.sqrt(edge)) + (0 if plain else .009 * np.cos(u * 16) * np.cos(v * 16) * edge)
    ticking = {} if stripe is None else dict(second=stripe, stripes="down")
    if lying:                                                         # its one broad side looks down then, and its foot is at -y
        frame, mid = m.at(x, y - wide / 2, z + thick * .5 + .004, tip=-90), np.stack([u, .02 * np.sin(u * 2.2 + 1) * edge, v], -1)
    else:
        frame, mid = m.at(x, y - thick * .5 - wide * math.sin(math.radians(lean)), z + .004, tip=-lean), np.stack([u, 0 * u, v - slump * (v / wide) ** 2 * (2 * np.abs(u) / long) ** 2.5], -1)
    with frame:
        for s in (-1, 1):
            net = mid + np.stack([0 * u, s * fat, 0 * u], -1)
            cloth.sheet(m, net if s < 0 else net[:, ::-1], "plain", tint, **ticking)
        loop(m, "canvas", np.concatenate([mid[0], mid[1:, -1], mid[-1, -2::-1], mid[-2:0:-1, 0]]), thick * .3, 4 if plain else 6, tint)


def loose_door(m, x=0., z=0., y=0., w=.82, h=1.95, tint="#5d8f8a", panels=True, age=.5, knob=True, hinges=True):
    """A house door that has come off: in a wall's frame, its outer face at y - .05, panelled on both sides, chipped, with its knobs and the hinges that tore out. 360 triangles,
    290 without panels. Lean it inside m.at(0, -.4, 0, tip=-12), or lay it down inside m.at(tip=-90)."""
    a, b, face, back = x - w / 2, x + w / 2, y - .045, y - .01
    box(m, "paint", (a, face, z), (b, back, z + h), 0 if panels else .004, 1.2, tint=shade(tint, .82) if panels else tint)
    if panels:
        rails = [(a, z, a + .11, z + h), (b - .11, z, b, z + h), (a + .11, z, b - .11, z + .18), (a + .11, z + .82, b - .11, z + 1.), (a + .11, z + h - .13, b - .11, z + h)]
        bars(m, "paint", rails, face - .011, face, "", tint=tint, vary=.04)
        with m.at(2 * x, face + back, 0, turn=180):
            bars(m, "paint", rails, face - .011, face, "", tint=tint, vary=.04)
    wear.patches(m, "chips", a + .02, b - .02, z + .02, z + h - .02, age, y=face - (.0125 if panels else .0015), cut=.35, low=.6)
    for high in (.3, h - .34) if hinges else ():
        box(m, "iron", (a - .014, face + .004, z + high), (a + .03, back - .004, z + high + .09), 0, 9., tint="#8b6a50")
    for s, at in ((-1, face - .011), (1, back + .011)) if knob else ():
        with m.at(b - .06, at, z + .96, tip=90 * -s):
            lathe(m, "chrome", [(.03, 0), (.03, .006), (.012, .01), (.012, .035), (.028, .045), (.027, .064), (0, .074)], seg=8, limit=60, tint="#a78d55")


# closed up ---------------------------------------------------------------------------------------------------------

def boarded_up(m, x=0., z=0., w=1.2, h=1.5, y=0., rise=0., kind="boards", tint=None, sheets=None, screws=True):
    """A window, a door or an arch that somebody has closed, from the middle of its foot at x, z, in its wall's frame. 170 triangles in boards,
    270 under an arch; 60 and 90 in plywood, 160 in planks.
    kind: boards (upright, a batten over every joint), ply (sheets of plywood, before a storm), planks (some nailed across, a little crooked: one sees past them).
    w, h is the opening, rise how much higher its arch goes: w / 2 for a round one. y is the face of the wall they are fixed to; where they stand inside the reveal
    give how deep."""
    with m.at(x, y, z):
        if kind == "planks":
            _across(m, w, h + rise, tint or "#b9a07c")
        elif kind == "ply":
            _ply(m, w + .12, h + .06, rise, tint, sheets or max(1, math.ceil(w / 1.22 - .1)), screws)
        else:
            _upright(m, w, h, rise, tint or "#6f7a5e", max(3, round(w / .15)))


def _closing(a, b, w, h, rise, n=5):
    """The outline of a board from a to b under an arch, from its foot left and counter-clockwise."""
    if not rise:
        return [(a, 0), (b, 0), (b, h), (a, h)]
    us = np.linspace(b, a, n)
    return [(a, 0), (b, 0)] + list(zip(us, h + rise * np.sqrt(np.clip(1 - (us / (w / 2)) ** 2, 0, 1))))


def _upright(m, w, h, rise, tint, n):
    stops, top = np.linspace(-w / 2, w / 2, n + 1), lambda u: h + rise * math.sqrt(max(0., 1 - (u / (w / 2)) ** 2))
    for a, b in zip(stops, stops[1:]):
        plate(m, "paint", _closing(a, b, w, h, rise), .022, y=-.022, back=True, tint=tint, vary=.12)
    bars(m, "paint", [(u - .024, 0, u + .024, top(u) - .01) for u in stops[1:-1]], -.036, -.022, "b", tint=tint, vary=.08)
    bars(m, "paint", [(-w / 2, v - .06, w / 2, v + .06) for v in (.16, h - .2)], -.062, -.036, "", tint=tint, vary=.08)


def _ply(m, w, h, rise, tint, n, screws):
    stops, heads = np.linspace(-w / 2, w / 2, n + 1), []
    for a, b in zip(stops, stops[1:]):
        edge = np.array(_closing(a + .004, b - .004, w, h, rise))
        plate(m, "ply" if tint else "freshply", edge, .018, y=-.018, back=True, tint=tint, vary=.1)
        middle = edge.mean(0)
        if screws:
            heads += [p + (middle - p) * .05 / math.dist(p, middle) + m.rnd(-.008, .008) for p, q in zip(edge, np.roll(edge, -1, 0))] + [(p + q) / 2 + (middle - (p + q) / 2) * .03 for p, q in zip(edge, np.roll(edge, -1, 0)) if math.dist(p, q) > .5]
    if heads:
        m.quads("steel", [[(u - .009, -.0195, v), (u, -.0195, v - .009), (u + .009, -.0195, v), (u, -.0195, v + .009)] for u, v in heads], tint="silver")


def _across(m, w, h, tint):
    n = max(2, round(h / .34))
    for k in range(n):
        v, tilt = h * (k + .5) / n + m.rnd(-.04, .04), m.rnd(-.07, .07)
        a, b = -w / 2 - m.rnd(.06, .16), w / 2 + m.rnd(.06, .16)
        beam(m, "bare", (a, -.013 - .004 * (k % 2), v - tilt * w / 2), (b, -.013 - .004 * (k % 2), v + tilt * w / 2), .15 * m.rnd(.85, 1.1), .024, up=(0, -1, 0), bevel=.002, cut=1.4, tint=tint, vary=.15)
