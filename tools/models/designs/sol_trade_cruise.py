"""The hall for the ships at Puerto Capitana, built in 1994 with borrowed money: one long room of glass under five white shells bellied out like spinnakers, slung
between masts. Town in front (+y) reads the port's name, whoever comes off a ship reads the welcome behind. What stands in and before it is in sol_trade_quay.py.

Every shell is the same formula: across it an arch, along it a sweep that lies low over the sea side and rises into a prow over the street.
"""
import math

import numpy as np

from parts import lamps, modern, rooftop, signs_more, smart, wear
from shop.letters import lay, moved, raised
from shop.mesh import net_normals
from shop.outline import clip
from shop.solids import beam, box, lathe, panel, rod, tube

from . import sol_trade_quay as quay

FLOOR, FRONT, BACK, END = .12, 7.4, -8.8, 30.6                        # the floor, and where the two glass walls and the end walls stand
HALF, THICK, STEP = 6.2, .3, 1.55                                     # half a shell, how thick it is, from one upright of the glass to the next
SHELLS = {-24.8: 9.2, -12.4: 10.9, 0.: 12.7, 12.4: 10.9, 24.8: 9.2}   # the middle of each shell, and how high its prow rises
WHITE, CORAL, GLASS, STEEL = "#f4f1ea", "#e0573f", "#a9d3cf", "#e9ebe8"


def hall(m):
    _ground(m), _ends(m), _corners(m), _canopies(m)
    for cx, top in SHELLS.items():
        _shell(m, cx, top), _edges(m, cx, top), _seams(m, cx, top)
    _valleys(m), _masts(m), _names(m), _sign_lamps(m), _on_top(m)
    with m.at(0, FRONT, 0, turn=180):
        _glasswall(m, lambda x: under(-x, FRONT), FRONT_GAPS), _doors(m, FRONT_GAPS)
    with m.at(0, BACK, 0):
        _glasswall(m, lambda x: under(x, BACK), BACK_GAPS), _doors(m, BACK_GAPS)
    quay.everything(m, FLOOR)


# the shells ---------------------------------------------------------------------------------------------------

def skin(cx, top, u, v):
    """A point of the upper face: u from -1 to 1 across the shell, v from 0 at the sea to 1 at the street."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
    belly = 1 - np.abs(u) ** 2.1
    back, front = -10.6 - .5 * belly, 9.6 + 3.2 * belly
    low, high = 5.3 + .5 * v, 6.9 + (top - 6.9) * v ** 1.7
    return np.stack([cx + HALF * u, back + v * (front - back), low + (high - low) * belly], -1)


def under(x, y):
    """How high the lower face of the roof hangs over a place on the floor."""
    cx = min(SHELLS, key=lambda c: abs(c - x))
    u = min(1., abs(x - cx) / HALF)
    belly = 1 - u ** 2.1
    v = (y + 10.6 + .5 * belly) / (20.2 + 3.7 * belly)
    return float(skin(cx, SHELLS[cx], u, v)[2]) - THICK


def _shell(m, cx, top):
    """Both faces, with a slot along the crown where a strip of ribbed fibreglass lets the day in."""
    us = np.sort(np.append(np.linspace(-1, 1, 20), (-.075, .075)))
    vs = np.concatenate([np.linspace(0, .2, 3), np.linspace(.2, .76, 9)[1:], np.linspace(.76, 1, 5)[1:]])
    p = skin(cx, top, us[None], vs[:, None])
    low, n, slot = p - (0, 0, THICK), net_normals(p), int(np.searchsorted(us, 0)) - 1
    for a, b, drop in ((0, 3, ()), (2, 11, (slot,)), (10, 15, ())):
        m.grid("membrane", p[a:b], n=n[a:b], drop=list(drop), tint="#ffffff", vary=.015)
        m.grid("smooth", low[a:b, ::-1], n=-n[a:b, ::-1], drop=[len(us) - 2 - k for k in drop], tint=WHITE, vary=.01)
    _kerb(m, low[2:11, slot:slot + 2], p[2:11, slot:slot + 2] + (0, 0, .09))
    m.both("milky", p[2:11, slot:slot + 2] + np.array([(-.06, 0, .1), (.06, 0, .1)]), tint="#e4f2ee", fade=.75)


def _kerb(m, low, high):
    """The sides of the slot, from the ceiling to a hand's breadth over the skin: a face to the hole, one to the weather, and a top."""
    for j, way in ((0, -1), (1, 1)):
        _walled(m, low[:, j], high[:, j], np.array((way, 0, 0)))
    for i, way in ((0, -1), (-1, 1)):
        _walled(m, low[i], high[i], np.array((0, way, 0)))


def _walled(m, low, high, out):
    """One side of the kerb; out is the way off the hole. Its outer face goes on to where it meets that of the next side."""
    wide = np.repeat(out[None] * .06, len(low), 0)
    for end, next_ in ((0, 1), (-1, -2)):
        wide[end] += .06 * (low[end] - low[next_]) / np.linalg.norm(low[end] - low[next_])
    for net, way, tint in (([low, high], -out, WHITE), ([low + wide, high + wide], out, STEEL), ([high, high + wide], np.array((0, 0, 1)), STEEL)):
        net = np.array(net)
        faces = np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0]) @ way
        m.grid("smooth", net if faces > 0 else net[:, ::-1], tint=tint)


def _edges(m, cx, top):
    """The prow's rounded lip with a coral line under it, the plain edge over the sea side, and the outer sides of the last two shells."""
    u = np.linspace(-1, 1, 20)
    for v, s, out in ((1., -1, .1), (0., 1, .05)):
        e = skin(cx, top, u[::s], v)
        lip = np.array([e - (0, 0, THICK), e + (0, -s * out * .8, -THICK * .8), e + (0, -s * out, -THICK * .4), e])
        m.grid("gloss", lip, tint=WHITE), m.quads("gloss", [lip[:, 0], lip[::-1, -1]], tint=WHITE)
    line = skin(cx, top, np.linspace(-.985, .985, 23), 1.) + (0, .02, -THICK - .03)
    tube(m, "gloss", line, .055, 6, end="flat", tint=CORAL)
    if abs(cx) > 20:
        side = math.copysign(1, cx)
        e = skin(cx, top, side, np.linspace(0, 1, 12)[::int(side)])
        m.grid("gloss", np.array([e - (0, 0, THICK), e]), tint=WHITE)


def _seams(m, cx, top):
    """Battens over the joints of the skin, from the sea side to the lip, and ribs of pipe below that carry it."""
    v = np.linspace(.004, .996, 15)
    for u in (-.86, -.7, -.53, -.36, -.19, .19, .36, .53, .7, .86):
        rows = [skin(cx, top, u + d, v) + (0, 0, h) for d, h in ((-.006, 0), (-.003, .04), (.003, .04), (.006, 0))]
        m.grid("gloss", np.array(rows)[::-1], tint="#e6e6e0")
    for y in (-6., -2., 2., 5.8):
        x = np.clip(cx + np.linspace(-HALF + .02, HALF - .02, 17), -END + .2, END - .2)
        tube(m, "gloss", [(a, y, under(a, y) - .12) for a in x], .08, 6, end="flat", tint=WHITE)


def _valleys(m):
    """A gutter between each two shells that falls to the sea side, where a white pipe as thick as a post takes the rain down."""
    for x in (-18.6, -6.2, 6.2, 18.6):
        net = np.array([[(x + d, y, 5.36 + .5 * (y + 10.6) / 20.2 + .03 * abs(d) * 5) for d in (-.2, 0, .2)] for y in np.linspace(-10.55, 9.5, 8)])
        m.grid("seam", net, tint="#b9bbb4"), m.grid("seam", net[:, ::-1] - (0, 0, .012), tint="#b9bbb4")
        for d, y in ((-.05, -9.6), (.06, -6.1), (0, -2.5), (.02, 2.8)):
            wear.splat(m, x + d, y, 5.41 + .5 * (y + 10.6) / 20.2, .3, 1.4, tint="#7d7a63", much=.9)
    for x in (-30.8, -18.6, -6.2, 6.2, 18.6, 30.8):
        rod(m, "gloss", (x, -10.35, FLOOR), (x, -10.35, 5.2), .11, 12, tint=WHITE)
        lathe(m, "steel", [(.24, 0), (.24, .03), (.13, .1), (.13, .14)], x, -10.35, FLOOR, seg=12, tint="#c9c8c0")
        for turn in (30, 150, 270):
            with m.at(x, -10.35, 0, turn=turn), m.at(0, -.112, 0):
                wear.stain(m, "rustrun", 0, 5.0, .18, m.rnd(.8, 2.2), .7)


def _masts(m):
    """Six masts as on a yacht, with crosstrees, stays to the prows and to the sea side, and the republic's flag."""
    for x, high in ((-31., 11.2), (-18.6, 12.9), (-6.2, 14.3), (6.2, 14.3), (18.6, 12.9), (31., 11.2)):
        y = 9.05 if abs(x) < 30 else 10.1
        tube(m, "gloss", [(x, y, z) for z in np.linspace(FLOOR, high, 6)], [.19, .19, .18, .16, .13, .07], 12, end="flat", tint=WHITE)
        lathe(m, "steel", [(.34, 0), (.34, .04), (.21, .14), (.21, .22)], x, y, FLOOR, seg=14, tint="#c9c8c0")
        lathe(m, "gloss", [(.2, 0), (.215, .01), (.215, .34), (.2, .35)], x, y, 1.15, seg=14, tint=CORAL)
        beam(m, "gloss", (x - 1.1, y, high * .84), (x + 1.1, y, high * .84 + .04), .07, .05, bevel=.01, tint=WHITE)
        lathe(m, "gloss", [(0, -.06), (.1, 0), (0, .06)], x, y, high + .03, seg=10, limit=60, tint=CORAL)
        _stays(m, x, y, high)
        with m.at(x, y, high - 1.5, turn=180 if x > 0 else 200):
            signs_more.flag(m, "flag_sol", 1.15 if abs(x) < 30 else .9, .0, .0, pole=2.1, mast=True, wind=.72, plain=abs(x) > 20)


def _stays(m, x, y, high):
    """Wires over the crosstrees down to the tips of the next shells, and one each back along the gutter."""
    for s in (-1, 1):
        cx = x + s * HALF
        near = min(SHELLS, key=lambda c: abs(c - cx))
        if abs(near - cx) < 1:
            tip = skin(near, SHELLS[near], -s * .16, .965)
            rod(m, "steel", (x + s * 1.08, y, high * .84 + .03), tip + (0, 0, .03), .017, 5, cut=9, end="none", tint="#aeb3b3")
            box(m, "steel", tip + (-.07, -.07, -.02), tip + (.07, .07, .05), bevel=0, hide="b", tint="#9aa0a0")
        rod(m, "steel", (x, y, high - .15), (x + s * 1.08, y, high * .84 + .03), .014, 4, cut=9, end="none", tint="#aeb3b3")
    if abs(x) < 30:
        rod(m, "steel", (x, y, high - .2), (x, -9.9, 5.45), .017, 5, cut=9, end="none", tint="#aeb3b3")


def _sign_lamps(m):
    """Four lamps on arms off the slab's edge that look back at the port's name; without them it is a black word after dark."""
    with m.at(0, 11.15, 0, turn=180):
        for x in (-8.4, -2.8, 2.8, 8.4):
            beam(m, "steel", (x, .02, 3.56), (x, -1.02, 3.72), .035, .035, bevel=0, cut=5, tint="#d5d7d3")
            with m.at(x, -1.06, 3.74, turn=180):
                lamps.floodlight(m, 0, 0, 0, .3, tilt=-24, tint="#d5d7d3")


def _on_top(m):
    """What a helicopter sees besides: fans, a hatch, two mends in the skin, what the gulls leave under the prows."""
    for cx, u, v, draw, look in ((-24.8, .45, .2, "turbine", dict(r=.3)), (-24.8, -.45, .2, "turbine", dict(r=.3)), (24.8, .45, .2, "turbine", dict(r=.3)), (24.8, -.5, .34, "patch", dict(kind="skin", w=1.5, h=1.1)),
                                 (-12.4, .5, .16, "stack", dict(kind="mushroom", h=.7, r=.26)), (12.4, -.5, .16, "stack", dict(kind="mushroom", h=.7, r=.26)), (12.4, .42, .4, "patch", dict(kind="skin", w=1., h=1.8)), (0., .4, .14, "hatch", dict(w=.9, d=.9))):
        at, right, up = (skin(cx, SHELLS[cx], u + a, v + b) for a, b in ((0, 0), (.02, 0), (0, .02)))
        with m.facing(at + (0, 0, .01), right - at, up - at):
            with m.at(turn=180):
                getattr(rooftop, draw)(m, on="membrane", **look)
    for cx, u, v, w in ((0., .2, .9, .5), (0., -.3, .84, .35), (12.4, .05, .93, .6), (-12.4, -.16, .9, .5), (-24.8, .1, .9, .7), (24.8, .3, .86, .4)):
        at, right, up = (skin(cx, SHELLS[cx], u + a, v + b) for a, b in ((0, 0), (.02, 0), (0, .02)))
        with m.facing(at + (0, 0, .012), right - at, up - at):
            wear.splat(m, 0, 0, 0, w, w * 1.8, tint="#8f8c7c", much=.85)


# the walls ----------------------------------------------------------------------------------------------------

FRONT_GAPS = ((-13.95, -10.85), (-4.65, 4.65), (10.85, 13.95))        # ways in, each in its own wall's frame
BACK_GAPS = ((-13.95, -10.85), (-1.55, 1.55), (23.25, 26.35))
DOOR = 2.75
LEVELS = (DOOR, 4.95, 7.15, 9.35, 99.)                               # where the level bars run; the last is the sky


def _glasswall(m, top, gaps):
    """White uprights from the floor to the roof, level bars, and glass cut to the arch of each shell."""
    xs = np.arange(-20, 21) * STEP * 1.
    xs[0], xs[-1] = -END, END
    _uprights(m, xs, top, gaps)
    level, panes, odd = [], [], []
    for a, b in zip(xs, xs[1:]):
        way_in = _within(a, b, gaps)
        level += [q for z in LEVELS[:-1] for q in _level(a, b, z, top)] + [(a + .04, FLOOR, b - .04, FLOOR + .1)] * (not way_in)
        for low, high in zip((FLOOR + .06, *LEVELS)[way_in:], LEVELS[way_in:]):
            (odd if m.chance(.03) else panes).extend(_pane(a, b, low, high, top))
    modern.bars(m, "gloss", level, -.05, .05, back=True, tint=WHITE)
    smart.sheet(m, panes, GLASS, .26), smart.sheet(m, odd or panes[:1], "#8fb7c4", .4)
    _head(m, top)


def _uprights(m, xs, top, gaps):
    foot = [DOOR if _within(x - .05, x + .05, gaps) else FLOOR for x in xs]
    modern.bars(m, "gloss", [(x - .04, z, x + .04, top(x) + .1) for x, z in zip(xs, foot)], -.07, .07, back=True, tint=WHITE)


def _within(a, b, gaps):
    """Whether a stretch of the wall lies in one of its ways in."""
    return any(p - .01 < a and b < q + .01 for p, q in gaps)


def _level(a, b, z, top):
    """One level bar between two uprights, as far as it stays under the roof."""
    ta, tb = top(a), top(b)
    if max(ta, tb) < z + .2:
        return []
    cut = a + (z - ta) / (tb - ta) * (b - a) if min(ta, tb) < z else None
    left, right = (cut, b) if cut and ta < z else (a, cut) if cut else (a, b)
    return [(left + .04, z - .03, right - .04, z + .03)]


def _pane(a, b, low, high, top):
    """The glass between two uprights and two levels, cut to the slope of the roof, as quads."""
    p = clip([(a, 0), (b, 0), (b, top(b)), (a, top(a))], [(a, low), (b, low), (b, high), (a, high)])
    p = [(x, 0, z) for x, z in p]
    return [[p[0], p[k], p[k + 1], p[min(k + 2, len(p) - 1)]] for k in range(1, len(p) - 1, 2)]


def _head(m, top):
    """A white band that follows the arches and hides how the glass meets the roof."""
    x = np.concatenate([[-END], *[c + HALF * np.linspace(-1, 1, 15)[:-1] for c in SHELLS], [END]])
    x = x[(x >= -END) & (x <= END)]
    z = np.array([top(a) for a in x])
    for y, way in ((-.085, 1), (.085, -1)):
        m.grid("gloss", np.array([np.stack([x, 0 * x + y, z - .24], -1), np.stack([x, 0 * x + y, z + .06], -1)])[:, ::way], tint=WHITE)
    m.grid("gloss", np.array([np.stack([x, 0 * x + y, z - .24], -1) for y in (.085, -.085)]), tint=WHITE)


def _doors(m, gaps):
    """A revolving door in the middle of the street side, which has been out of order since the hurricane, and glass doors that stand open."""
    for a, b in gaps:
        mid, w = (a + b) / 2, b - a
        if w > 5:
            smart.revolving(m, mid, 0, FLOOR, r=1.12, h=2.3, metal="gloss", tint=WHITE, cap=.3, lights=False)
            for s in (-1, 1):
                smart.glassdoors(m, mid + s * 3.1, 0, FLOOR, w=2.94, h=DOOR - FLOOR - .1, ajar=82, metal="gloss", tint=WHITE, glass=GLASS)
                modern.bars(m, "gloss", [(mid + s * 1.55 - .06, FLOOR, mid + s * 1.55 + .06, DOOR)], -.07, .07, back=True, tint=WHITE)
                x = sorted((mid + s * 1.2, mid + s * 1.5))
                smart.sheet(m, [[(x[0], 0, FLOOR), (x[1], 0, FLOOR), (x[1], 0, DOOR), (x[0], 0, DOOR)]], GLASS, .26)
        else:
            smart.glassdoors(m, mid, 0, FLOOR, w=w - .16, h=DOOR - FLOOR - .1, ajar=82 if abs(mid) < 15 else 0, metal="gloss", tint=WHITE, glass=GLASS)
        for x in (a + .5, mid, b - .5):
            lamps.downlights(m, [(x, -.7, 3.3)], .07, lights=False)


def _corners(m):
    """Where a short wall meets the glass: a white post into the roof."""
    for x in (-END, END):
        for y in (FRONT, BACK):
            box(m, "smooth", (x - (.14 if x < 0 else .25), y - .14, FLOOR - .1), (x + (.14 if x > 0 else .25), y + .14, under(x, y) + .1), bevel=.01, hide="tb", tint=WHITE)


def _ends(m):
    """The two short walls: white render, a strip of windows, a roller door for baggage on one and the staff's door on the other."""
    for s, holes in ((-1, [(3.2, FLOOR, 6.4, 3.2)]), (1, [(11.9, FLOOR, 12.9, 2.25)])):
        a, b = ((-END, FRONT), (-END, BACK)) if s < 0 else ((END, BACK), (END, FRONT))
        with m.along(a, b):
            long = FRONT - BACK
            z0, z1 = under(a[0], a[1]) + .12, under(b[0], b[1]) + .12
            shape = [(0, -.3), (long, -.3), (long, z1), (0, z0)]
            panel(m, "stucco", shape, holes, tint=WHITE), panel(m, "smooth", shape, holes if s > 0 else (), y=.2, flip=True, tint=WHITE)
            for x0, low, x1, high in holes:
                box(m, "smooth", (x0 - .1, -.03, low), (x0, .19, high + .1), bevel=0, tint=STEEL), box(m, "smooth", (x1, -.03, low), (x1 + .1, .19, high + .1), bevel=0, tint=STEEL)
                box(m, "smooth", (x0, -.03 if s > 0 else .12, high), (x1, .19, high + .1), bevel=0, tint=STEEL)
            if s < 0:
                quay.painted_end(m, shape, holes)
            box(m, "gloss", (0, -.03, 3.62), (long, 0, 3.78), bevel=0, hide="f", cut=4, tint=CORAL)
            wear.band(m, "splash", .02, long - .02, -.28, 1., .6, holes=holes), wear.band(m, "streaks", .02, long - .02, min(z0, z1) - .25, 1.3, .45)
            quay.end_wall(m, s, holes, FLOOR)


# the ground and the slabs over the doors ----------------------------------------------------------------------

def _ground(m):
    """Polished floor inside, paving round it, a kerb with a dip before the doors, yellow studs along it for whoever can't see it."""
    for name, x0, y0, x1, y1, tint, n in (("terrazzo", -END, BACK, END, FRONT, (1.3, 1.2, 1.06), (21, 7)), ("paving", -34, FRONT, 34, 15, "#d9d2c4", (24, 5)), ("concrete", -34, -12, 34, BACK, "#cfc8ba", (24, 3)),
                                          ("concrete", -34, BACK, -END, FRONT, "#c4bdae", (3, 7)), ("concrete", END, BACK, 34, FRONT, "#c4bdae", (3, 7))):
        x, y = np.linspace(x0, x1, n[0]), np.linspace(y0, y1, n[1])
        m.grid(name, np.array([[(a, b, FLOOR) for a in x] for b in y]), tint=tint, vary=.02)
    for a, b in (((34, 15), (-34, 15)), ((-34, 15), (-34, -12)), ((-34, -12), (34, -12)), ((34, -12), (34, 15))):
        with m.along(a, b):
            long = math.dist(a, b)
            short = long < 40                                                          # those two stop short of the corners, which the long ones turn
            panel(m, "concrete", [(0, -.8), (long, -.8), (long, FLOOR), (0, FLOOR)], cut=4, tint="#b9b2a4")
            box(m, "concrete", (.24 * short - .02, -.02, FLOOR - .1), (long + .02 - .24 * short, .22, FLOOR + .012), bevel=.01, cut=4, hide="fb" + "lr" * short, tint="#e7e2d6")
    for x0, x1 in ((-5, 5), (-14.4, -10.4), (10.4, 14.4)):
        box(m, "rubber", (x0, 13.9, FLOOR), (x1, 14.5, FLOOR + .016), bevel=0, cut=2, hide="b", tint="#e8b53a")
        box(m, "rubber", (x0 + .6, FRONT + .5, FLOOR), (x1 - .6, FRONT + 1.5, FLOOR + .014), bevel=0, cut=2, hide="b", tint="#3b4448")
    _trodden(m)


def _trodden(m):
    """What four ships a week leave on the paving."""
    for k in range(26):
        wear.splat(m, m.rnd(-33, 33), m.pick((m.rnd(9.5, 14.6), m.rnd(-11.8, -9.3))), FLOOR + .006 + .0005 * (k % 5), m.rnd(.2, .8), m.rnd(.2, .7), tint=m.pick(("#8a8578", "#9a917f", "#f1ede2")), much=.8)


def _canopies(m):
    """Two thin slabs hung between the masts, for the street's names and the sea's: smooth below, a coral edge, water standing on top."""
    for y0, y1, wide in ((FRONT + .09, 11.1, 19.2), (-11.3, BACK - .09, 19.2)):
        box(m, "smooth", (-wide, y0, 3.36), (wide, y1, 3.62), bevel=.02, cut=3, tint=WHITE)
        for (a, b) in (((wide, y1), (-wide, y1)), ((-wide, y0), (wide, y0))):
            if abs(a[1]) > 9:
                with m.along(a, b):
                    box(m, "gloss", (0, -.05, 3.34), (2 * wide, .02, 3.66), bevel=.012, cut=4, tint=CORAL)
                    box(m, "led", (.1, .0, 3.325), (2 * wide - .1, .1, 3.35), bevel=0, cut=4, hide="t", tint="#fff0d8")
                    wear.band(m, "streaks", .1, 2 * wide - .1, 3.65, .3, .5, y=-.052)
        for k in range(9):
            wear.splat(m, m.rnd(-wide + 1, wide - 1), (y0 + y1) / 2 + m.rnd(-1, 1), 3.626 + .0006 * (k % 3), m.rnd(.8, 2.), m.rnd(.5, 1.2), tint="#8f8a78", much=.75)
        lamps.downlights(m, [(x, (y0 + y1) / 2 + .4, 3.35) for x in np.linspace(-wide + 1.6, wide - 1.6, 12)], .08, lights=False)
    for x in (-10.5, 0., 10.5):
        lamps.downlights(m, [(x, 9.6, 3.34)], .1, lights=True)


def _names(m):
    """Letters as tall as a child, on rails over the slab: the port's name to the street, a welcome to the sea."""
    for y, turn, text, high, wide, tint in ((10.75, 180, "PUERTO CAPITANA", 1.9, 20.5, CORAL), (-10.95, 0, "BIENVENIDOS A ISLAS DEL SOL", 1.05, 20., "#1f7f8a")):
        with m.at(0, y, 0, turn=turn):
            letters = moved(lay(text, "heavy", high, (wide, high)), 0, 3.86 + high / 2)
            size = np.concatenate([np.concatenate(w) for w in letters])
            x0, x1, top = size[:, 0].min(), size[:, 0].max(), size[:, 1].max()
            raised(m, "gloss", letters, .16, 0, tint, WHITE, back=True, loose=.3)
            for z in (3.98, top - .16):
                beam(m, "steel", (x0, .05, z), (x1, .05, z), .05, .05, bevel=0, cut=5, tint="#d5d7d3")
            for x in np.linspace(x0 + .3, x1 - .3, 9):
                beam(m, "steel", (x, .09, 3.62), (x, .09, top - .1), .05, .05, bevel=0, cut=5, tint="#d5d7d3"), beam(m, "steel", (x, .1, top - .2), (x, .95, 3.62), .04, .04, bevel=0, cut=5, tint="#d5d7d3")
