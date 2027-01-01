"""The hall of the straw market: three naves on painted iron columns, a louvred lantern along each ridge, and gables plaited out of boards as if they were
straw too. Floor, posts and aisles lie as in the stand-in. The stalls are in sol_trade_stalls.py.
"""
import math

import numpy as np

from parts import lamps, roofs, signs, wear, wheels, windows
from shop.colour import tint as light
from shop.mesh import Model
from shop.outline import circle, clip, oblong
from shop.solids import beam, box, lathe, panel, rod, tube

from . import sol_trade_stalls as stalls
from .sol_trade_goods import Ready

FLOOR, EAVE, HALF, OUT, LAN = .15, 5., 9., 13.75, 1.25           # the floor, where roofs begin, half a nave, how far roofs reach, half a lantern
NAVES = ((-18., 3.3, "#e07a5a", "#f0e0b4"), (0., 4.3, "#2f9a94", "#e8c98a"), (18., 3.3, "#e0a52e", "#f0e0b4"))          # middle, rise, its strong paint, its straw
ROWS = (-12.6, -6.3, 0., 6.3, 12.6)
LINES = (-26.7, -9., 9., 26.7)
WHITE, TIN = "#ece6d6", ("#e9dfca", "#d9e4dc", "#ecd9cb")


def market(m):
    ready = Ready(m)
    _ground(m), _columns(m)
    for k, nave in enumerate(NAVES):
        _roof(m, nave, TIN[k]), _trusses(m, nave), _lantern(m, nave, TIN[k])
        for side in (1, -1):
            _gable(m, nave, side, k)
    _gutters(m), _sides(m), _names(m), _ceiling(m), _old_roof(m), _overhead(m, ready), _outside(m, ready)
    stalls.all_of_them(m, ready)
    _pigeons(m, ready)


def _ground(m):
    """A slab of red concrete, polished by feet and gone pale where they walk; stone along its edge."""
    x, y = np.linspace(-26.7, 26.7, 37), np.linspace(-12.7, 12.7, 23)
    p = np.array([[(a, b, FLOOR) for a in x] for b in y])
    near = np.maximum(np.exp(-((np.abs(p[..., 1]) - 6.7) / 1.6) ** 2), np.maximum(np.exp(-(p[..., 1] / 1.5) ** 2), np.exp(-((np.abs(p[..., 0]) - 9) / 1.1) ** 2)))
    tone = light("#c98f74") * (1 - near[..., None] * .8) + light("#e2c8b0") * near[..., None] * .8
    m.grid("concrete", p, tint=tone.reshape(-1, 3))
    for a, b in (((-27, 12.7), (27, 13)), ((-27, -13), (27, -12.7)), ((26.7, -12.7), (27, 12.7)), ((-27, -12.7), (-26.7, 12.7))):
        box(m, "stone", (*a, -.6), (*b, FLOOR + .004), bevel=.02, cut=1.8, hide="b", tint="#cbbfa6")
    for k in range(16):
        with m.at(0, 0, FLOOR + .003):
            wear.stain(m, ("blot", "mud", "oil")[k % 3], m.rnd(-25, 25), m.pick((-6.7, 0, 6.7)) + m.rnd(-1.4, 1.4), m.rnd(.8, 2.2), m.rnd(.6, 1.4), .5, flat=True)


def _column(m, paint):
    """Cast iron on a block of concrete: the block in the nave's paint, the shaft in two, where hands and baskets rub against it. 330 triangles."""
    box(m, "concrete", (-.27, -.27, 0), (.27, .27, .62), bevel=.025, hide="b", tint=paint)
    box(m, "concrete", (-.3, -.3, 0), (.3, .3, .12), bevel=0, hide="b", tint="#8f867a")
    lathe(m, "gloss", [(.2, .62), (.2, .68), (.14, .76), (.125, 1.9)], seg=8, limit=50, tint=paint)
    lathe(m, "gloss", [(.125, 1.9), (.145, 1.92), (.145, 1.97), (.12, 2.0)], seg=8, limit=50, tint="#f2d15a")
    lathe(m, "gloss", [(.12, 2.), (.1, 3.95), (.14, 3.98), (.14, 4.04), (.1, 4.08), (.1, 4.4), (.2, 4.52)], seg=8, limit=50, tint=WHITE)
    box(m, "gloss", (-.24, -.24, 4.52), (.24, .24, 4.6), bevel=0, tint=paint)


def _knee(m, way, ring=False, long=1.25, high=1.1, paint=WHITE):
    """A curved bracket from a column out to the beam, on the fronts with a ring in its corner, in the frame of its column. 50 triangles, the ring 60."""
    a = np.linspace(0, math.pi / 2, 4)
    line = [(way[0] * (.05 + (long + .05) * (1 - math.cos(t))), way[1] * (.05 + (long + .05) * (1 - math.cos(t))), 4.6 - high + high * math.sin(t)) for t in a]
    for p, q in zip(line, line[1:]):
        beam(m, "gloss", p, q, .07, .09, bevel=0, end="none", tint=paint)
    if not ring:
        return
    with m.facing((way[0] * .36, way[1] * .36, 4.34), (way[0], way[1], 0), (0, 0, 1)):
        lathe(m, "gloss", [(.15, -.02), (.19, -.02), (.19, .02), (.15, .02), (.15, -.02)], seg=8, limit=30, tint=paint)


def _columns(m):
    """The four lines that carry the valleys, and along both fronts two more to a nave."""
    kits = {}
    for k, x in enumerate(LINES):
        for y in ROWS:
            key = NAVES[min(k, 2) if y > 0 else max(k - 1, 0)][2], int(x < 26), int(x > -26), int(y < 12), int(y > -12)
            kits[key] = kits.get(key) or _post(*key)
            m.place(kits[key], [(x, y, FLOOR)], vary=.03)
    for cx, _, paint, _ in NAVES:
        m.place(_post(paint, 1, 1, 0, 0), [(cx + s * 3, y, FLOOR) for s in (-1, 1) for y in (ROWS[0], ROWS[-1])], vary=.03)


def _post(paint, right, left, front, back):
    """A column as a kit, with a bracket to each side that is not 0; on the two fronts they have rings."""
    one = Model("column", 7)
    _column(one, paint)
    for there, way in ((right, (1, 0)), (left, (-1, 0)), (front, (0, 1)), (back, (0, -1))):
        if there:
            _knee(one, way, way[0] != 0 and not front * back)
    return one


def _roof(m, nave, tin):
    """Painted sheets on both slopes up to the lantern, and on up to the ridge before and behind it; below them what one sees of it from the stalls."""
    cx, rise, *_ = nave
    z = lambda off: EAVE + .18 + rise * (1 - off / HALF)
    for s in (1, -1):
        for a, b, y0, y1 in ((HALF - .18, LAN, -OUT, OUT), (LAN, 0., 11.2, OUT), (LAN, 0., -OUT, -11.2)):
            low, high = [(cx + s * a, y, z(a)) for y in (y0, y1)], [(cx + s * b, y, z(b)) for y in (y1, y0)]
            _slope(m, [*low, *high] if s > 0 else [low[1], low[0], high[1], high[0]], tin, b > 0)
        for off in np.linspace(HALF - .5, LAN + .1, 7):
            beam(m, "paint", (cx + s * off, -OUT + .05, z(off) - .135), (cx + s * off, OUT - .05, z(off) - .135), .07, .13, up=(s * rise / HALF, 0, 1), bevel=0, cut=5.5, hide="t", tint="#b9a88c")
        _verge(m, nave, s, z, tin)


def _verge(m, nave, s, z, tin):
    """Two boards up the gable's edge on each front, as on a good house, and the cap of the ridge behind them."""
    cx, _, paint, _ = nave
    for y, deep, high, tone in ((-OUT, .04, .3, WHITE), (-OUT, .075, .13, paint), (OUT, .04, .3, WHITE), (OUT, .075, .13, paint)):
        beam(m, "gloss", (cx + s * (HALF - .1), y, z(HALF - .1) - high / 2 + .03), (cx, y, z(0) - high / 2 + .03), deep, high, up=(0, 0, 1), bevel=.006, cut=4.6, tint=tone)
    for y0, y1 in ((11.2, OUT + .03), (-OUT - .03, -11.2)):
        cap = [(cx, z(0) + .055), (cx + .2 * s, z(.2) + .045), (cx + .205 * s, z(.2) - .03)]
        m.quads("seam", [[(p, y0, a), (q, y0, b), (q, y1, b), (p, y1, a)][::s] for (p, a), (q, b) in zip(cap, cap[1:])], tint=tin)


def _slope(m, q, tin, great):
    """One field of roof, its underside, and for the great ones the edges between them."""
    roofs.cover(m, "seam", q, tint=tin, plain=True, age=.45 if great else .3)
    under, n, k = np.array(q[::-1]) - (0, 0, .07), 15 if great else 4, 6 if great else 2
    t, u = np.linspace(0, 1, n)[:, None, None], np.linspace(0, 1, k)[None, :, None]
    net = (under[0] * (1 - t) + under[1] * t) * (1 - u) + (under[3] * (1 - t) + under[2] * t) * u
    m.grid("paint", net.transpose(1, 0, 2), tint="#cfdcd6")
    if great:
        q = np.array(q)
        m.quads("seam", [[under[3], under[2], q[1], q[0]]], tint=tin), m.quads("paint", [[under[1], under[0], q[3], q[2]]], tint="#cfdcd6")


def _trusses(m, nave):
    """Timber in five frames: a tie beam, rafters, two queen posts under the lantern and struts like the ribs of a fan."""
    cx, rise, paint, _ = nave
    z = lambda off: EAVE - .07 + rise * (1 - off / HALF)
    for k, y in enumerate(ROWS):
        end = k in (0, 4)
        stick = lambda a, b, w, h, tone=WHITE: beam(m, "paint", (cx + a[0], y, a[1]), (cx + b[0], y, b[1]), w, h, up=(0, 1, 0) if abs(a[0] - b[0]) < .1 else (0, 0, 1), bevel=0, cut=2.5, hide="" if end else "", tint=tone)
        stick((-8.95, EAVE - .12), (8.95, EAVE - .12), .16, .28)
        for s in (-1, 1):
            stick((s * 8.9, z(8.9)), (s * .02, z(.02)), .14 + .01 * s, .2)
            stick((s * LAN, EAVE), (s * LAN, z(LAN) - .05), .12, .12, paint)
            for a, b, w in ((LAN, 3.4, .09), (LAN, 5.6, .1), (5.6, 5.6, .09), (3.4, 3.4, .08)):
                stick((s * a, EAVE), (s * b, z(b)), w, .11)
            for x in (LAN, 5.6):
                box(m, "iron", (cx + s * x - .1, y - .1, EAVE - .3), (cx + s * x + .1, y + .1, EAVE + .06), bevel=0, tint="charcoal")


def _lantern(m, nave, tin):
    """Slats along both sides of the ridge that let out the heat of two hundred people, under a little roof of their own."""
    cx, rise, paint, _ = nave
    z0 = EAVE + .18 + rise * (1 - LAN / HALF) - .04
    z1, top, n = z0 + .95, z0 + 1.5, 9
    long = 22.4 / n
    for a, b in (((cx + LAN, -11.2), (cx + LAN, 11.2)), ((cx - LAN, 11.2), (cx - LAN, -11.2))):
        with m.along(a, b):
            for k in range(n):
                windows.slats(m, k * long + .05, (k + 1) * long - .05, z0 + .16, z1 - .04, "#dfe3da", pitch=.13, deep=.1, y=-.02, back=True)
            for k in range(n + 1):
                box(m, "gloss", (k * long - .05, -.04, z0), (k * long + .05, .06, z1), bevel=0, hide="bt", tint=paint)
            box(m, "gloss", (-.06, -.05, z0), (22.46, .05, z0 + .16), bevel=.008, cut=2.5, tint=WHITE), box(m, "gloss", (-.06, -.05, z1 - .05), (22.46, .05, z1 + .05), bevel=.008, cut=2.5, tint=WHITE)
    for s in (1, -1):
        with m.along((cx + LAN * s, 11.2 * s), (cx - LAN * s, 11.2 * s)):
            panel(m, "gloss", [(0, z0), (2 * LAN, z0), (2 * LAN, z1), (LAN, top), (0, z1)], tint=paint), panel(m, "gloss", [(0, z0), (2 * LAN, z0), (2 * LAN, z1), (LAN, top), (0, z1)], y=.03, flip=True, tint=paint)
            m.quads("gloss", [[(0, 0, z0), (0, .03, z0), (2 * LAN, .03, z0), (2 * LAN, 0, z0)]], tint=paint)
            lathe_hole(m, LAN, z1 + .02, .2)
        q = [(cx + s * (LAN + .3), -11.5 * s, z1), (cx + s * (LAN + .3), 11.5 * s, z1), (cx, 11.5 * s, top + .06), (cx, -11.5 * s, top + .06)]
        roofs.cover(m, "seam", q, tint=tin, plain=True, age=.5)
        m.quads("paint", [np.array(q[::-1]) - (0, 0, .05)], tint="#cfdcd6")
        for y in (-11.5, 11.5):
            beam(m, "gloss", (*q[0][:1], y, z1 - .03), (cx, y, top + .03), .035, .14, bevel=0, tint=WHITE)
        beam(m, "gloss", (q[0][0], -11.5, z1 - .03), (q[0][0], 11.5, z1 - .03), .03, .1, bevel=0, cut=3, tint=WHITE)
        cap = [(cx, top + .1), (cx + .17 * s, top + .035), (cx + .175 * s, top - .02)]             # its hem reaches down to the sheets
        m.quads("seam", [[(p, -11.49, a), (q, -11.49, b), (q, 11.49, b), (p, 11.49, a)][::s] for (p, a), (q, b) in zip(cap, cap[1:])], tint=tin)


def lathe_hole(m, x, z, r):
    """A round vent with a rim, on a wall."""
    with m.at(x, -.005, z, tip=90):
        lathe(m, "gloss", [(r, 0), (r + .05, .0), (r + .05, .05), (r, .05), (r, 0)], seg=14, limit=40, tint=WHITE)
    m.put("dark", [(x + a, -.008, z + b) for a, b in circle(r, 12)], [(0, j, j + 1) for j in range(1, 11)], [(0, -1, 0)] * 12, tint="#3a3128")


def plait(m, outline, step, paints, y=0., bulge=.05):
    """Boards woven over and under on the slant, cut to a convex outline in a wall's frame. paints: one list for the strips that climb to the right, one for
    the others. Every piece bulges where it lies on top. 4 triangles each."""
    c = math.sqrt(.5)
    flat = np.asarray(outline, float)
    uv = flat @ np.array([(c, -c), (c, c)])
    lo, hi = np.floor(uv.min(0) / step).astype(int), np.ceil(uv.max(0) / step).astype(int)
    turn = np.array([(c, c), (-c, c)])
    for i in range(lo[0], hi[0]):
        for j in range(lo[1], hi[1]):
            over, gap = (i + j) % 2 == 0, step * .035
            tone, tone2 = (paints[0][j % len(paints[0])], .04) if over else (paints[1][i % len(paints[1])], .04)
            for half in (0, 1):
                a, b = (half / 2, half / 2 + .5)
                q = np.array([(i + a, j), (i + b, j), (i + b, j + 1), (i + a, j + 1)] if over else [(i, j + a), (i + 1, j + a), (i + 1, j + b), (i, j + b)], float) * step
                mid, along = np.array([i + .5, j + .5]) * step, 0 if over else 1
                q[:, 1 - along] = mid[1 - along] + (q[:, 1 - along] - mid[1 - along]) * (1 - 2 * gap / step)
                cut = clip(q @ turn, flat)
                if len(cut) > 2:
                    deep = bulge * np.clip(1 - np.abs((cut @ turn.T)[:, along] - mid[along]) / (step / 2), 0, 1) ** .7
                    p = np.stack([cut[:, 0], y - deep, cut[:, 1]], -1)
                    m.put("paint", p, [(0, k, k + 1) for k in range(1, len(p) - 1)], uv=(cut @ turn.T)[:, [along, 1 - along]], tint=tone, vary=tone2)


def rosette(m, x, z, r, paints, y=0.):
    """The crown of a great hat seen from above: a braid sewn round and round. 400 triangles."""
    with m.at(x, y, z, tip=90):
        edge = np.linspace(r, .12, 9)
        for k, (a, b) in enumerate(zip(edge, edge[1:])):
            high = .04 + .035 * k ** .8
            lathe(m, "canvas", [(a, high - .02), (a - .015, high + .02), (b, high + .03)], seg=22, limit=60, tint=paints[k % len(paints)], vary=.06)
        lathe(m, "gloss", [(.13, .26), (.1, .32), (0, .34)], seg=10, limit=60, tint=paints[1])


def _gable(m, nave, side, k):
    """The plaited gable over each front: strips of straw one way, strips of the nave's paint the other."""
    cx, rise, paint, straw = nave
    with m.along((cx + HALF * side, 12.85 * side), (cx - HALF * side, 12.85 * side)):
        tri = [(.45, EAVE + .06), (17.55, EAVE + .06), (9, EAVE + .1 + rise * .952)]
        for y, flip in ((.02, False), (.05, True)):
            panel(m, "paint", tri, y=y, cut=2, flip=flip, tint="#5d4a33" if not flip else "#bfae8e")
        panel(m, "paint", [(.45, EAVE - .04), (17.55, EAVE - .04), (17.55, EAVE + .065), (.45, EAVE + .065)], y=.049, cut=6, flip=True, tint="#bfae8e")          # down to the beam
        plait(m, tri, .47, ((straw, "#d9b87a", straw, "#e8d5a4"), (paint, straw, paint, "#f4ead0")))
        for a, b in (((-.0, EAVE - .25), (18, EAVE - .25)),):
            beam(m, "gloss", (a[0], -.02, a[1]), (b[0], -.02, b[1]), .12, .5, bevel=.01, cut=3.1, tint=WHITE), beam(m, "gloss", (a[0], -.1, EAVE + .03), (b[0], -.1, EAVE + .03), .18, .09, bevel=.01, cut=2.2, tint=paint)
        wear.band(m, "streaks", .02, 17.98, EAVE - .02, .46, .6, y=-.081)
    for a, b in ((cx - 9, cx - 3), (cx - 3, cx + 3), (cx + 3, cx + 9)):
        _valance(m, (a + .25, 12.8 * side), (b - .25, 12.8 * side), EAVE - .5, .36, paint, .3)
    if k != 1:
        with m.along((cx + HALF * side, 12.85 * side), (cx - HALF * side, 12.85 * side)):
            rosette(m, 9, EAVE + 1.35, 1.12, ("#f2e3b8", paint, "#e3c27e", "#f2e3b8", "#2f8f8c"), -.06)


def _valance(m, a, b, z, high, tint, wide):
    """Boards sawn to a point that hang under a beam from a to b, drawn as one saw-toothed strip so that no light shows between them. 15 triangles a board."""
    a, b = np.array([*a, z], float), np.array([*b, z], float)
    n = max(1, round(np.linalg.norm(b - a) / wide))
    run, deep = (b - a) / n, np.array([(b - a)[1], (a - b)[0], 0]) / np.linalg.norm(b - a) * .012
    ends = [high * (1. if k % 2 else .8) for k in range(n)]
    for k, h in enumerate(ends):
        _tooth(m, a + run * k, a + run * (k + 1), h, ([0., *ends][k], [*ends, 0.][k + 1]), deep, tint)


def _tooth(m, p, q, h, near, deep, tint):
    """One board from p to q and h long; near is how long those beside it are, 0 where there is none."""
    ring = [p, p - (0, 0, .7 * h), (p + q) / 2 - (0, 0, h), q - (0, 0, .7 * h), q]
    for face in (ring, [v - deep for v in ring[::-1]]):
        m.put("gloss", face, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=tint, vary=.1)
    edges = [(ring[1], ring[2]), (ring[2], ring[3])] + [(u - (0, 0, .7 * o), v) for u, v, o in ((p, ring[1], near[0]),) if h > o] + [(v, u - (0, 0, .7 * o)) for u, v, o in ((q, ring[3], near[1]),) if h > o]
    m.quads("gloss", [[u, u - deep, v - deep, v] for u, v in edges], tint=tint)


def _gutters(m):
    """Troughs in the two valleys and along both sides, and the pipes that bring the rain down the corner columns."""
    end = OUT - .03                                                                    # inside the boards that close them
    for x in (-9, 9):
        m.quads("seam", [[(x - .42, -end, EAVE + .36), (x + .42, -end, EAVE + .36), (x + .42, end, EAVE + .36), (x - .42, end, EAVE + .36)]], tint="#8f958f")
        box(m, "paint", (x - .62, -end, EAVE + .1), (x + .62, end, EAVE + .15), bevel=0, cut=5, tint="#cfdcd6")
        for y in (OUT, -OUT):
            with m.along((x + .62 * np.sign(y), y), (x - .62 * np.sign(y), y)):
                panel(m, "gloss", [(0, EAVE + .1), (1.24, EAVE + .1), (1.24, EAVE + .36), (0, EAVE + .36)], y=.02, tint=WHITE), panel(m, "gloss", [(0, EAVE + .1), (1.24, EAVE + .1), (1.24, EAVE + .36), (0, EAVE + .36)], y=.04, flip=True, tint=WHITE)
    for s in (-1, 1):
        box(m, "seam", (s * 26.83, -OUT, EAVE + .02), (s * 26.985, OUT, EAVE + .17), bevel=0, cut=2.5, tint="#b9bdb4")
        box(m, "seam", (s * 26.9 - .06, 12.78, .3), (s * 26.9 + .06, 12.9, EAVE + .1), bevel=0, cut=2.5, tint="#b9bdb4")
        for x in (-9, 9):
            line = [(x, s * 12.78, z) for z in (EAVE - .48, 3.2, 2., .98)]                     # a slim pipe down the shaft, with a shoe that spits over the block
            tube(m, "gloss", [*line, (x, s * 12.83, .84), (x, s * 12.95, .74)], .045, 6, tint=WHITE)


def _sides(m):
    """Along the two ends a beam and its boards, kept low against the evening sun."""
    for s, paint in ((1, NAVES[2][2]), (-1, NAVES[0][2])):
        beam(m, "gloss", (s * 26.72, -12.9, EAVE - .22), (s * 26.72, 12.9, EAVE - .22), .12, .46, bevel=.01, cut=2.2, tint=WHITE)
        for a, b in zip(ROWS, ROWS[1:]):
            _valance(m, (s * 26.72, a + .25), (s * 26.72, b - .25), EAVE - .42, .5, paint, .3)
    for x in (-9, 9):
        beam(m, "paint", (x, -12.8, EAVE - .2), (x, 12.8, EAVE - .2), .16, .3, bevel=0, cut=2.5, tint=WHITE)


def _names(m):
    """The name over both ends of the middle nave, with lamps, for it is the last thing to close."""
    for side, second in ((1, "Hecho a mano · made by hand · mostly here"), (-1, "Gracias · come back with a bigger suitcase")):
        with m.along((HALF * side, 12.85 * side), (-HALF * side, 12.85 * side)):
            with m.at(9, -.05 if side > 0 else -.12, EAVE + .28):
                signs.board(m, "MERCADO DE PAJA", 8.6, 1.35, second=second, font="slab", ink="#f6ecd4", tint="#8f3a2c", trim="#f2d15a", low="#f2d15a", side="#4a2a1c", hold="wall", lift=0, lamps=0) if side > 0 else signs.lettered(
                    m, [("MERCADO DE PAJA", "slab", "#f6ecd4", 0, .16, 8., .7), (second, "script", "#f2d15a", 0, -.42, 6., .26)], 8.6, 1.35, tint="#8f3a2c", rim="#f2d15a")
            for x in (6.3, 11.7):
                lamps.gooseneck(m, x, -.14, EAVE + 2.2, .55, .17, tint="bottle", plain=True)


def _ceiling(m):
    """Fans under the tie beams, four to a nave, and a lamp in every second."""
    for k, (cx, *_) in enumerate(NAVES):
        for j, y in enumerate((-9.4, -3.1, 3.1, 9.4)):
            rod(m, "iron", (cx, y, EAVE + .1), (cx, y - .01, EAVE + NAVES[k][1] * .8), .014, 4, end="none", tint="charcoal")
            lamps.ceiling_fan(m, cx, y, EAVE + .15, .55, .85, 4, WHITE, "varnish", light=(j + k) % 2 == 0, plain=True)


def _pigeons(m, ready):
    """They were here before the roof was. What they leave lies under where they sit."""
    spots = [(-14.2, 6.3, EAVE + .03, 40, 1), (-13.7, 6.3, EAVE + .03, -20, 1), (-4.1, -6.3, EAVE + .03, 170, 1), (4.4, 0, EAVE + .03, 80, 1), (4.9, 0, EAVE + .03, 95, 1), (21.2, 6.3, EAVE + .03, 10, 1)]
    ready.put(m, ready.pigeons[:3], spots)
    for x, y, *_ in spots:
        wear.splat(m, x, y, FLOOR + .006, .5, .4)
    ready.put(m, ready.pigeons, [(x, y, FLOOR, m.rnd(0, 360), 1) for x, y in ((-10.4, 11.6), (-9.8, 11.9), (-9.5, 11.2), (1.2, 7.1), (1.7, 6.6), (11.5, -6.9), (12.2, -6.5))])
    ready.put(m, ready.pigeons[:3], [(cx + .08, y, EAVE + .24 + rise, t, 1) for cx, rise, y, t in ((-18, 3.3, 12.6, 80), (-18, 3.3, 12.9, 60), (18, 3.3, -12.4, 250))])
    with m.at():
        for x, y in ((-10, 11.5), (11.9, -6.8)):
            for _ in range(12):
                box(m, "bare", (x + (a := m.rnd(-.5, .5)), y + (b := m.rnd(-.4, .4)), FLOOR), (x + a + .012, y + b + .012, FLOOR + .008), bevel=0, hide="b", tint="#e8c98a")


def _old_roof(m):
    """Forty summers on the tin: sheets of fibreglass that let light down on the ways, some that came from another roof, dirt below the lanterns, rust where
    the sheets lap, and white under the ridge where the birds sit."""
    for k, (cx, rise, paint, _) in enumerate(NAVES):
        long = math.hypot(HALF, rise)
        for s in (1, -1):
            with m.facing((cx + s * (HALF - .18), 0, EAVE + .18 + rise * .02), (0, s, 0), (-s * HALF, 0, rise)):          # x along the eave, y up the slope
                for x in (-9.45, -3.15, 3.15, 9.45):
                    if (x, s, k) not in ((9.45, 1, 1), (-3.15, -1, 2)):
                        box(m, "milky", (x - .42, 1.2, .034), (x + .42, 5.6, .05), bevel=0, cut=1.2, hide="b", tint="#dfe8d2", fade=.72)
                for x, y, w, h, tone in ((-7.2 + k, .1, .84, 3.4, "#c98a6a"), (.2 + 1.5 * k, 2.6, 1.26, 3.2, "#9fb9b4"), (11.2, .1, .84, 2.2, "#b98a63"), (-12. + k, .2, .84, 4.1, "#8fa8a6"), (5. + k, .1, .42, 3., "#a9583c"))[(s < 0):]:
                    box(m, "seam", (x, y, .03), (x + w, y + h, .046), bevel=0, cut=1., hide="b" if y > 1 else "", tint=tone)          # the street looks under those by the eave
                with m.at(0, 0, .037, tip=-90):                                       # a wall's frame lying on the slope
                    for _ in range(9):
                        wear.stain(m, m.pick(("drip", "rustrun", "drip")), m.rnd(-12.5, 12.5), long - 1.9 - m.rnd(0, 2.5), m.rnd(.5, 1.6), m.rnd(2., 4.5), .55)
                for _ in range(3):
                    wear.splat(m, m.rnd(-11, 11), long - 1.9 - m.rnd(0, .6), .04, m.rnd(.3, .7), m.rnd(.3, .8))


def _overhead(m, ready):
    """Over the ways hang strings of hats, one below the other, and boards that tell the way."""
    for x, y in ((-22.3, 6.3), (-13.7, -6.3), (-4.2, 6.3), (4.2, -6.3), (4.2, 6.3), (13.7, 6.3), (22.3, -6.3), (-4.2, 0), (13.7, 0)):
        rod(m, "rope", (x, y, EAVE - .2), (x, y, 2.95), .008, 3, end="none")
        m.place(m.pick(ready.hats), [(x, y, 3.0 + .36 * j, m.rnd(0, 90), 1.25 - .06 * j) for j in range(5)], vary=.08)
    for x, y, text, tone in ((-9, 4.6, "SALIDA", "#2f6f4a"), (9, -4.6, "BAÑOS 25¢", "#2f5b94"), (0, .01, "NO SE FÍA", "#8f3a2c")):
        for turn in (0, 180):
            with m.at(x, y, 3.55, turn=turn), m.at(0, -.02, 0):
                signs.lettered(m, [(text, "block", "#f6ecd4", 0, 0, 1.25, .26)], 1.5, .42, tint=tone, rim="#f2d15a", back=True)
        for u in (-.6, .6):
            rod(m, "iron", (x + u, y, 3.76), (x + u, y, EAVE - .1), .008, 3, end="none", tint="charcoal")


def _outside(m, ready):
    """Spikes on the gables, a tin hat that turns with the wind, and by the corners how the leaf gets here: on a bicycle and on a cart."""
    for cx, rise, paint, _ in NAVES:
        for y in (-OUT, OUT):
            lathe(m, "gloss", [(.06, -.25), (.06, .1), (.13, .16), (.15, .26), (.1, .36), (.03, .42), (.02, .8), (0, .95)], cx, y, EAVE + .18 + rise, seg=8, limit=50, tint=paint)
    top = EAVE + .18 + NAVES[1][1] * (1 - LAN / HALF) + 1.5
    rod(m, "iron", (0, 9.5, top), (0, 9.5, top + 1.5), .025, 5, tint="charcoal")
    with m.at(0, 9.5, top + 1.2, turn=63):
        for y, flip in ((-.002, False), (.002, True)):                                  # the hat, cut from sheet, so its two sides lie back to back; and its band
            for part in ([(-.62, -.02), (.62, -.02), (.55, .08), (.3, .1), (-.3, .1), (-.55, .08)], [(-.3, .1), (.3, .1), (.24, .42), (-.24, .42)]):
                panel(m, "gloss", part, y=0., flip=flip, tint="#e9c46a")
            panel(m, "gloss", [(-.3, .1), (.3, .1), (.29, .19), (-.29, .19)], y=y, flip=flip, tint="#c8453a")
        ring = [(-.3, .1), (.3, .1), (.29, .19), (-.29, .19)]
        m.quads("gloss", [[(a, .002, b), (c, .002, d), (c, -.002, d), (a, -.002, b)] for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1])], tint="#c8453a")          # its edge
    wheels.bicycle(m, 14.2, 12.2, FLOOR, 174, "#2f6f8c", plain=True, basket="wicker", rack="crate")
    wheels.hand_cart(m, -25.3, 6.4, FLOOR, 96, plain=True)
    for x, y, z in ((-25.2, 6.1, .62), (-25.15, 6.5, .62), (-25.2, 6.3, .86)):
        with m.at(x, y, z + FLOOR, tip=90, turn=m.rnd(-6, 6)):
            lathe(m, "thatch", [(.1, -.75), (.15, -.3), (.08, 0), (.15, .3), (.13, .8)], seg=9, limit=70), lathe(m, "rope", [(.085, -.03), (.09, 0), (.085, .03)], seg=9, limit=70)
