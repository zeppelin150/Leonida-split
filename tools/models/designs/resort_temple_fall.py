"""La Caida: a bridge out from the top, a cage, a trapdoor, and a clear tube that goes down almost upright and comes out through a tank with two sharks in it. The sharks were
here before the insurance."""
import math

import numpy as np

from parts import steel
from parts.wear import stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .resort_temple_plan import RED, TOP, WATER, height
from .resort_temple_water import spurt

X = 5.
LINE = [(X, 9.9, 19.3), (X, 10.05, 18.2), (X, 10.55, 16.), (X, 11.4, 12.8), (X, 12.3, 9.6), (X, 13.2, 6.4), (X, 13.9, 4.1), (X, 14.7, 2.55), (X, 15.8, 1.6), (X, 17.2, 1.2), (X, 19., 1.0), (X, 21., .78)]
TANK = (X - 1.75, 15.7, X + 1.75, 19.9, .1, 2.75)


def fall(m):
    bridge(m), cage(m), pipe(m), tank(m)


def smooth(points, n):
    """A soft line through points (Catmull and Rom's)."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-2]])


def bridge(m):
    """Grating on two channels, on four legs that stand on the steps."""
    y0, y1, x0, x1 = 2.5, 11., 3.95, 6.05
    steel.grating(m, x0, y0, x1, 9.35, TOP + .02, plain=True)
    steel.grating(m, x0, 10.6, x1, y1, TOP + .02, plain=True)
    for x in (x0, x1):
        beam(m, "steel", (x, y0, TOP - .12), (x, y1, TOP - .12), .1, .26, bevel=.01, cut=5., tint="#2f6f9c")
        for h in (.55, 1.05):
            rod(m, "steel", (x, y0 + (x == x0) * 1.6, TOP + h), (x, y1, TOP + h), .025, 6, tint="#e8b52e")
        for y in np.linspace(y0 + 1.6, y1, 6):
            rod(m, "steel", (x, y, TOP - .1), (x, y, TOP + 1.05), .025, 5, end="none", tint="#e8b52e")
    for h in (.55, 1.05):
        rod(m, "steel", (x1, y0, TOP + h), (4.1, y0, TOP + h), .025, 6, tint="#e8b52e")
    for y in np.arange(y0 + .1, y1, 1.4):
        beam(m, "steel", (x0, y, TOP - .12), (x1, y, TOP - .12), .07, .16, bevel=0, tint="#2f6f9c")
    for x in (x0, x1):
        for y in (5.4, 8.7):
            z = height(x, y)
            rod(m, "steel", (x, y, z), (x, y, TOP - .2), .09, 8, end="none", tint="#2f6f9c")
            box(m, "steel", (x - .2, y - .2, z), (x + .2, y + .2, z + .04), bevel=.005, tint="#2f6f9c")
            stain(m, "rustwide", x, y, 1., .7, .7, z + .004, flat=True)
        beam(m, "steel", (x, 8.7, TOP - 3.4), (x, 11., TOP - .2), .1, .1, bevel=0, tint="#2f6f9c")
        rod(m, "steel", (x, 5.4, TOP - 5.), (x, 8.7, TOP - .4), .03, 5, tint="silver"), rod(m, "steel", (x, 8.7, TOP - 5.), (x, 5.4, TOP - .4), .03, 5, tint="silver")
    for z in (TOP - 4.9, TOP - .5):
        rod(m, "steel", (x0, 8.7, z), (x1, 8.7, TOP - 5.4 - (z - TOP)), .03, 5, tint="silver")


def cage(m):
    """Where one stands on the trapdoor: a booth of clear sheet with a red light, a green one, and a chair for the boy who pulls the lever."""
    with m.at(X, 9.95, TOP):
        lathe(m, "gloss", [(.5, -.35), (.62, -.35), (.7, 0), (.66, .05), (.5, .05), (.5, -.3)], seg=16, limit=50, tint=RED)
        lathe(m, "glass", [(.6, .05), (.6, 2.1)], seg=16, tint="#cfe9ef", fade=.3)
        lathe(m, "gloss", [(.0, 2.1), (.66, 2.1), (.66, 2.25), (.3, 2.5), (0, 2.55)], seg=16, limit=50, tint=RED)
        lathe(m, "led", [(.1, 2.52), (.1, 2.68), (0, 2.74)], seg=8, limit=70, tint="#ff4a3a")
        for a in range(0, 360, 90):
            rod(m, "chrome", (.63 * math.cos(math.radians(a)), .63 * math.sin(math.radians(a)), 0), (.63 * math.cos(math.radians(a)), .63 * math.sin(math.radians(a)), 2.1), .025, 5, end="none")
    with m.along((6.3, 11.06), (3.7, 11.06)):
        plate(m, "gloss", [(0, TOP + .1), (2.6, TOP + .1), (2.6, TOP + 1.0), (0, TOP + 1.0)], .05, y=-.03, tint="#1f5f7a")
        writing.flat(m, "led", [("#ffe07a", moved(lay("LA CAIDA", "heavy", fit=(2.2, .5)), 1.3, TOP + .6))], -.036)


def pipe(m):
    """The tube: clear sheet, a collar at every joint, a little water running down its back."""
    line = smooth(LINE, 4)
    tube(m, "glass", line, .5, 12, "none", tint="#bfe6ee", fade=.34)
    way = np.cumsum(np.r_[0, np.linalg.norm(np.diff(line, axis=0), axis=1)])
    for far in np.arange(.3, way[-1], 1.95):
        p, q = (np.array([np.interp(far + d, way, line[:, k]) for k in range(3)]) for d in (-.06, .06))
        tube(m, "gloss", [p, q], .56, 12, tint=RED)
    for far in (4.6, 8.4, 12.2):                                        # held off the steps
        p = np.array([np.interp(far, way, line[:, k]) for k in range(3)])
        for s in (-1, 1):
            y = p[1] - 1.5
            rod(m, "steel", (p[0] + s * .5, p[1], p[2]), (p[0] + s * .8, y - .3, height(p[0] + 1, y - .3)), .05, 6, tint="white")
    end = line[-1]
    spurt(m, (end[0], end[1] - .2, end[2] - .22), 1., end[2] - .22 - WATER, .2, 1.5)


def tank(m):
    """Sheets of acrylic in a steel frame, water, two sharks, and what people have thrown in."""
    x0, y0, x1, y1, z0, z1 = TANK
    box(m, "glass", (x0 + .04, y0 + .04, z0), (x1 - .04, y1 - .04, z1 - .28), bevel=0, hide="b", cut=2., tint="#4aa9bd", fade=.42)
    floor(m, "sand", [(x0 + .05, y0 + .05), (x1 - .05, y0 + .05), (x1 - .05, y1 - .05), (x0 + .05, y1 - .05)], .46, tint="#d9cba0")
    for x in (x0, x1):
        for y in (y0, (y0 + y1) / 2, y1):
            box(m, "steel", (x - .06, y - .06, 0), (x + .06, y + .06, z1), bevel=.01, tint="#2f6f9c")
        for z in (.4, z1 - .05):
            beam(m, "steel", (x, y0, z), (x, y1, z), .112, .112, bevel=.01, cut=5., tint="#2f6f9c")
    for y in (y0, y1):
        for z in (.4, z1 - .05):
            beam(m, "steel", (x0, y, z), (x1, y, z), .104, .104, bevel=.01, cut=5., tint="#2f6f9c")
    shark(m, X - 1.05, 17.6, 1.55, 8, 2.1), shark(m, X + 1.05, 18.1, 1.3, 190, 1.9)
    with m.along((x1, y1 + .07), (x0, y1 + .07)):
        plate(m, "gloss", [(.5, z1 + .02), (3., z1 + .02), (3., z1 + .62), (.5, z1 + .62)], .04, y=-.02, tint="#f3e2b4")
        writing.flat(m, "paint", [("#1f5f7a", moved(lay("PLEASE DO NOT", "block", .15), 1.75, z1 + .46)), ("#a3262c", moved(lay("TAP ON THE SHARKS", "block", fit=(2.2, .2)), 1.75, z1 + .2))], -.026)


def shark(m, x, y, z, turn, long):
    """A shark two metres long in 200 triangles: a body that tapers both ways, a white belly, five fins."""
    t = np.array([0, .06, .18, .35, .55, .75, .9, 1.])
    wide = np.array([.01, .07, .125, .14, .115, .065, .03, .02]) * long
    a = np.linspace(0, math.tau, 9)
    with m.at(x, y, z, turn=turn):
        at = lambda k, v: (wide[k] * math.cos(v) + .05 * long * math.sin(3 * t[k]), long * (.5 - t[k]), .9 * wide[k] * math.sin(v))
        net = np.array([[at(k, v) for v in a] for k in range(len(t))])
        m.grid("gloss", net[:, :5], tint="#64757e"), m.grid("gloss", net[:, 4:], tint="#d9dcd8")
        bend = lambda s: .05 * long * math.sin(3 * s)
        fin = lambda p: m.both("gloss", np.array([[p[0], p[1]], [p[3], p[2]]]), thick=.006, tint="#5b6b74")
        b = bend(.4)
        fin([(b, .12 * long, .1 * long), (b, -.06 * long, .1 * long), (b, -.1 * long, .24 * long), (b, -.04 * long, .25 * long)])
        b = bend(1.)
        fin([(b, -.44 * long, 0), (b, -.5 * long, 0), (b + .02, -.68 * long, .2 * long), (b + .02, -.62 * long, .2 * long)]), fin([(b, -.44 * long, 0), (b, -.5 * long, 0), (b + .02, -.6 * long, -.12 * long), (b + .02, -.55 * long, -.12 * long)])
        for s in (-1, 1):
            fin([(s * .1 * long, .2 * long, -.03 * long), (s * .1 * long, .06 * long, -.04 * long), (s * .3 * long, -.04 * long, -.1 * long), (s * .31 * long, .01 * long, -.1 * long)])
