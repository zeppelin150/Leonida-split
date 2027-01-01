"""What both aeroplanes on the sea bed are made of: round bodies and wings as nets for wrecks_skin.skin(), the ribs inside them, engines, seats and loose wires.

Their noses look to +y. A body's net runs from its tail to its nose and round it from below, over the left side (-x) and the top to the right.
"""
import math

import numpy as np

from parts.bodies import flow
from shop.letters import flat, onto
from shop.mesh import unit
from shop.outline import oblong
from shop.solids import beam, box, lathe, rod, sweep, tube

from .wrecks_skin import overgrown

PRIMER = "#7c8068"          # the green every rib and girder was painted with, gone dull
ROUND = np.radians(np.linspace(270, -90, 27))          # and where a stripe may run, 22 to 30 degrees up both sides
ROUND = np.sort(np.concatenate([ROUND, *(np.radians([22, 22.8, 30, 30.8, 149.2, 150, 157.2, 158]),)]))[::-1]


# flight 419, which two files draw on: its radius, the height of its middle and of its cabin floor, its doors
R, UP, LOW = 3.25, 5.4, 4.3
DOORS = ((-14.2, -12.6), (-2.6, -1.0), (9.4, 11.0), (20.0, 21.6))
ROWS = np.array([(-36.2, .06, 2.45), (-33, .27, 2.), (-30, .42, 1.6), (-26, .62, 1.1), (-22, .8, .64), (-18, .94, .25), (-15, .99, .07), (-12, 1, 0), (21, 1, 0), (24, .985, -.03), (26.5, .92, -.13), (28.5, .8, -.33), (30, .63, -.6), (31.2, .42, -.85), (32.1, .16, -1.02)])


def reach_at(y):
    return R * np.interp(y, ROWS[:, 0], ROWS[:, 1])


def middle(y):
    return UP + np.interp(y, ROWS[:, 0], ROWS[:, 2])


def hump_at(y):
    """The upper deck: nothing behind the wing, full height over the first cabin."""
    t = np.clip(np.minimum((np.asarray(y, float) - 4) / 7, (31. - y) / 5), 0, 1)
    return t * t * (3 - 2 * t)


def jumbo(y, a):
    """Its rings, for body()."""
    up, k, r = np.clip(np.sin(a), 0, 1), hump_at(y), reach_at(y)
    return np.cos(a) * r * (1 - .28 * k * up), middle(y) + np.sin(a) * r + k * 2.1 * up


def body(ys, shape, turn=ROUND):
    """A net of rings: shape(y, angles) gives how far out (x) and how high (z) they are at one place."""
    return np.array([np.column_stack([(q := shape(y, turn))[0], np.full(len(turn), y), q[1]]) for y in ys])


def sheets(net, r):
    """How a picture of plates lies on a body: straight along it, whatever its rings do. For skin(uv=)."""
    round_ = np.append(0, np.cumsum(np.linalg.norm(np.diff(net[len(net) // 2], axis=0), axis=1)))          # its real width, for the rings' points don't lie at even steps
    return np.stack([net[..., 1], np.broadcast_to(round_ / round_[-1] * math.tau * r, net.shape[:2])], -1)


def wing(a, b, chord0, chord1, thick=.14, spans=12, around=9, seam=()):
    """A wing, tailplane or fin as a net round its edges: from its leading edge at its root a to that at its tip b. thick is a share of the chord; seam: shares of it where paint changes,
    for a line of corners on both sides."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    span = unit((b - a) * (1, 0, 1))
    up = np.cross((0, -1., 0), span)
    c = np.sort(np.append((1 - np.cos(np.linspace(0, math.pi, around))) / 2, [s + d for s in seam for d in (-.004, .004)]))          # close together at both edges
    h = 2.6 * (.2969 * np.sqrt(c) - .126 * c - .3516 * c ** 2 + .2843 * c ** 3 - .1015 * c ** 4) * 1.9
    loop = np.concatenate([np.column_stack([c, h]), np.column_stack([c, -.7 * h])[-2::-1]])
    rows = []
    for t in np.linspace(0, 1, spans):
        chord = chord0 + (chord1 - chord0) * t
        rows.append(a + (b - a) * t + loop[:, :1] * (0, -chord, 0) + loop[:, 1:] * up * chord * thick)
    return np.array(rows)


def along(net, t, c, top=True):
    """A place on a wing's net: t from root to tip, c from its leading to its trailing edge."""
    half = (net.shape[1] + 1) // 2
    row = net[int(round(t * (len(net) - 1)))]
    side = row[:half] if top else row[half - 1:][::-1]
    share = np.linspace(0, 1, half)
    return np.array([np.interp((1 - math.cos(math.pi * 0) + 2 * math.acos(1 - 2 * c) / math.pi) / 2, share, side[:, j]) for j in range(3)])


def hoops(m, ys, shape, inner=.07, size=(.09, .035), tint=PRIMER, gone=None, stuff="steel", floor=None):
    """Ribs inside a body, each from floor to floor if there is one, or all round. gone(y, k) says whether the k-th of twelve pieces is missing."""
    a = np.radians(np.linspace(-90, 270, 25))
    for y in ys:
        x, z = shape(y, a)
        mid = (x.max() + x.min()) / 2, (z.max() + z.min()) / 2
        p = np.column_stack([mid[0] + (x - mid[0]) * (1 - inner / max(np.ptp(x) / 2, .2)), np.full(25, y), mid[1] + (z - mid[1]) * (1 - inner / max(np.ptp(z) / 2, .2))])
        left = [gone is None or not gone(y, k) for k in range(12)]
        k = 0
        while k < 12:
            e = k
            while e < 12 and left[e]:
                e += 1
            if e > k:
                sweep(m, stuff, oblong(*size), p[2 * k:2 * e + 1], up=(0, 1, 0), cut=2., caps="all", smooth=True, tint=tint, vary=.08)
            k = max(e, k + 1)


def spars(m, net, chords=(.18, .62), ribs=7, tint=PRIMER, stuff="steel", t0=.03, t1=.97):
    """What is inside a wing: girders along it and ribs across, to be seen through the holes."""
    for c in chords:
        a, b, e, f = (along(net, t, c, top) for t in (t0, t1) for top in (True, False))
        beam(m, stuff, (a + b) / 2, (e + f) / 2, .05, max(.05, np.linalg.norm(a - b) * .8), taper=np.linalg.norm(e - f) / max(np.linalg.norm(a - b), .01), cut=2., bevel=0, tint=tint)
    for t in np.linspace(t0, t1, ribs):
        top, low = np.array([along(net, t, c) for c in (.06, .3, .6, .92)]), np.array([along(net, t, c, False) for c in (.06, .3, .6, .92)])
        mid = (top + low) / 2
        m.both(stuff, np.array([mid + (low - mid) * .86, mid + (top - mid) * .86]), thick=.0003, tint=tint)


def radial(m, r=.62, blades=3, long=1.05, bent=1., tint="#8d8f88", paint="#26292b", tips="#d9a92c"):
    """A radial engine and its propeller, looking up +z from 0: nine finned cylinders round a crank case, a hub, blades bent back by the sand. 1,500 triangles."""
    lathe(m, "steel", [(r * .55, -.5), (r * .55, 0), (r * .5, .12), (r * .3, .26), (.1, .34), (.1, .5)], seg=14, tint=tint)
    lathe(m, "steel", [(r * 1.12, -.37), (r * 1.12, -.34), (0, -.33)], seg=14, tint="#3c3e3a")          # with an edge, for it stands out past what it is bolted to
    for k in range(9):
        a = k * math.tau / 9
        c, s = math.cos(a), math.sin(a)
        for q in range(3):
            d = r * (.54 + .15 * q)
            rod(m, "steel", (c * d, s * d, -.1), (c * (d + r * .07), s * (d + r * .07), -.1), r * (.17 - .01 * q), 8, tint="#6f706a")
        rod(m, "steel", (c * r * .5, s * r * .5, -.1), (c * r * .98, s * r * .98, -.1), r * .12, 8, tint="#4c4c48")
        tube(m, "steel", [(c * r * .4, s * r * .4, .16), (c * r * .75, s * r * .75, .08), (c * r * .95, s * r * .95, .0)], .014, 4, tint="#9a9a90")
    lathe(m, "steel", [(.11, .42), (.13, .46), (.13, .62), (.08, .72), (0, .74)], seg=12, tint=paint)
    for k in range(blades):
        a = k * math.tau / blades + .5
        out, side = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        net = []
        for t in np.linspace(0, 1, 8):
            back = -bent * (.55, .1, .4)[k % 3] * max(0, t - .35) ** 2 * 1.6
            twist = math.radians(62 - 44 * t)
            wide = side * math.cos(twist) + np.array((0, 0, 1)) * math.sin(twist)
            mid = out * (.1 + long * t * (1 - .12 * bent * (.55, .1, .4)[k % 3] * t)) + (0, 0, .54 + back)
            thick = np.cross(wide, out) * .016 * (1.3 - t)
            net.append([mid + wide * w * (.05 + .075 * math.sin(math.pi * min(1, t * .9 + .12)) ** .7) + thick * h for w, h in ((-1, 0), (-.35, 1), (.35, 1), (1, 0), (.35, -1), (-.35, -1), (-1, 0))])
        net = np.array(net)
        m.grid("steel", net[:7], tint=paint), m.grid("steel", net[6:], tint=tips)


def wires(m, starts, drop=1.2, r=.011, tints=("#2b2826", "#8f3a2c", "#b8a13c", "#3f5f7a"), reach=.5):
    """Cables torn through, hanging from places (x, y, z, which way in y)."""
    for x, y, z, way in starts:
        long, side, out = drop * m.rnd(.25, 1.2), m.rnd(-.45, .45), way * reach * m.rnd(.2, 1.3)
        line = [(x - side * .3, y - way * .5, z + m.rnd(0, .08)), (x, y, z), (x + side * .4, y + out * .6, z - long * m.rnd(.02, .2)), (x + side * .8, y + out, z - long * .5), (x + side * m.rnd(.4, 1.3), y + out * m.rnd(.5, 1.3), z - long * .85), (x + side * m.rnd(0, 1.6), y + out * m.rnd(.3, 1.8), z - long)]
        tube(m, "plastic", flow(line, 11), r * m.rnd(.6, 1.3), 4, end="none", tint=m.pick(tints))


def seats(m, x, y, z, n=2, turn=0., wide=.48, tint="#2f5a6e", second="#c9783c", back=0., tip=0., arms=True):
    """A row of seats, worn, their foam showing where the cloth has gone. They look to +y. 140 triangles a seat."""
    with m.at(x, y, z, turn=turn, tip=tip):
        w = n * wide
        for s in (-1, 1):
            beam(m, "steel", (s * (w / 2 - .18), -.2, 0), (s * (w / 2 - .18), .1, .33), .04, .05, tint="#9a9d9a", bevel=0), beam(m, "steel", (s * (w / 2 - .18), .22, 0), (s * (w / 2 - .18), .1, .33), .04, .05, tint="#9a9d9a", bevel=0)
        for k in range(n):
            a = -w / 2 + k * wide + .03
            box(m, "canvas", (a, -.22, .33), (a + wide - .06, .26, .47), bevel=.04, tint=tint, vary=.1)
            with m.at(0, -.24, .42, tip=14 + back + m.rnd(-5, 5)):
                box(m, "canvas", (a + .01, -.1, 0), (a + wide - .07, .02, .68), bevel=.04, tint=tint, vary=.1)
                box(m, "canvas", (a + .06, .0, .5), (a + wide - .12, .035, .68), bevel=0, tint=second, vary=.1)
        for k in range(n + 1) if arms else ():
            box(m, "plastic", (-w / 2 + k * wide - .025, -.2, .58), (-w / 2 + k * wide + .025, .2, .63), bevel=0, tint="#5a5f62")


def written(m, layers, cuts, reach, lift=.008, left=.9, stuff="wallpaint", look=None):
    """Writing on a curved skin, in a frame whose y = 0 lies inside it and that looks along -y; where the skin has a hole there is none, nor where the crust of its look hides it."""
    place = onto(m, lift, 0, reach)

    def seen(q):
        p, n = place(q)
        return left * (p[:, 1] < -lift - 1e-3) * (1 if look is None else ~overgrown(m, p, n, look))
    flat(m, stuff, layers, cuts=cuts, over=place, fade=seen)


def window(m, at, out, w, h, tint="#8e9492", r=.014):
    """The frame of a window that lost its pane, in the skin at a place that looks out."""
    out = unit(out)
    u = unit(np.cross((0, 0, 1.), out))
    v = np.cross(out, u)
    a = np.linspace(0, math.tau, 13)
    p = [np.asarray(at) + u * math.copysign(abs(math.cos(s)) ** .6, math.cos(s)) * w / 2 + v * math.copysign(abs(math.sin(s)) ** .6, math.sin(s)) * h / 2 for s in a]
    tube(m, "steel", p, r, 4, end="none", tint=tint)
