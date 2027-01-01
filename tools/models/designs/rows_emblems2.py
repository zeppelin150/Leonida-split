"""More of what the shops of the rows hang out: an ice cream taller than a man, a penguin, a bolt of lightning, buckets for the rain, a pen, a razor."""
import math

import numpy as np

from shop import letters as writing
from shop.outline import area, circle
from shop.solids import beam, box, lathe, plate, rod, tube



def stay(m, x, z, out, tint="white", stuff="iron"):
    """A stout bracket for something heavy: an arm, a strut, a plate on the wall. 50 triangles."""
    box(m, stuff, (x - .1, -.02, z - .5), (x + .1, 0, z + .14), bevel=.006, hide="f", tint=tint)
    beam(m, stuff, (x, 0, z), (x, -out, z), .07, .07, bevel=.006, tint=tint), beam(m, stuff, (x, -.02, z - .42), (x, -out * .8, z - .03), .05, .05, bevel=0, tint=tint)


# the bar that leaks ------------------------------------------------------------------------------------------------------------------

PAILS = ("#c9503a", "silver", "royal", "#d9b13c", "silver", "bottle", "white")


def pails(m, xs, y, z, drop=.35, size=.15, tints=PAILS, wet=True):
    """Buckets on cords under a roof that has let the rain in for thirty years. 60 triangles each."""
    for k, x in enumerate(xs):
        d = drop * m.rnd(.7, 1.5)
        with m.at(x, y + m.rnd(-.06, .06), z - d, lean=m.rnd(-7, 7), tip=m.rnd(-6, 6)):
            lathe(m, "gloss", [(0, -size * 1.9), (size * .72, -size * 1.9), (size, -.02), (size * 1.06, -.02), (size * 1.06, 0), (size * .96, 0)], seg=10, limit=60,
                  tint=tints[k % len(tints)])
            lathe(m, "dark", [(size * .96, 0), (size * .8, -size * 1.2)], seg=10), lathe(m, "water" if wet else "dark", [(size * .84, -size * .6), (0, -size * .6)], seg=10)
            tube(m, "iron", [(-size, 0, 0), (-size * .6, 0, size * .9), (0, 0, size * 1.2), (size * .6, 0, size * .9), (size, 0, 0)], .006, 4, end="none", tint="black")
        rod(m, "rope", (x, y, z), (x, y, z - d + size * 1.15), .006, 4, end="none")


# ice cream ---------------------------------------------------------------------------------------------------------------------------------

def icecream(m, x, z, high=2.2, out=.75, scoops=("#f1b6c1", "#f3ead2", "#9fd1b4"), tint="#c98f4d"):
    """A cone with three scoops and a cherry, on a bracket before a front. z is the foot of the cone. 560 triangles."""
    y, r, k = -out, high * .2, high * .5
    stay(m, x, z + k * .62, out - .1, "white")
    tube(m, "iron", [(x + (r * .78) * math.cos(a), y + (r * .78) * math.sin(a), z + k * .62) for a in np.linspace(0, 2 * math.pi, 15)], .03, 5, end="none", tint="white")
    lathe(m, "wicker", [(0, 0), (r * .95, k * .92)], x, y, z, 16, tint=tint)
    lathe(m, "gloss", [(r * .9, k * .9), (r * 1.06, k * .91), (r * 1.1, k), (r * .9, k)], x, y, z, 16, tint=tint)
    at = k * .96
    for i, paint in enumerate(scoops):
        s = r * (1.12 - .17 * i)
        line = [(s * .7, 0), (s * 1.08, s * .1), (s * 1.02, s * .28), (s * .98, s * .5), (s * .8, s * .82), (s * .45, s * 1.02), (0, s * 1.08)]
        a = np.linspace(0, 2 * np.pi, 16)
        wave = 1 + .07 * np.sin(a * 5 + i * 2)          # where it has begun to run
        net = np.array([[(x + p * math.cos(t) * (w if j == 1 else 1), y + p * math.sin(t) * (w if j == 1 else 1),
                          z + at + v - (.35 * s * (w - 1) * 3 if j < 2 else 0)) for t, w in zip(a, wave)] for j, (p, v) in enumerate(line)])
        m.grid("gloss", net, None, None, tint=paint), lathe(m, "gloss", [(0, .0), (s * .7, 0)], x, y, z + at, 12, tint=paint)
        at += s * .84
    lathe(m, "gloss", [(.0, -.03), (.09, .02), (.1, .09), (.06, .16), (0, .17)], x, y, z + at, 10, limit=60, tint="#b01f2e")
    rod(m, "iron", (x, y, z + at + .15), (x + .06, y, z + at + .34), .012, 5, tint="bottle")


def penguin(m, x, z, high=1.5, y=-.03, scoop="#f1b6c1", coat="#22303c", beak="orange"):
    """A penguin sawn out of board and painted, with an ice cream in one wing unless scoop is None. 330 triangles."""
    s = high
    egg = lambda a, b, u=0., v=0., n=18: np.stack([x + s * (u + a * np.cos(np.linspace(0, 2 * np.pi, n, endpoint=False))),
        z + s * (v + b * np.sin(np.linspace(0, 2 * np.pi, n, endpoint=False)))], -1)
    poly = lambda *p: (q := np.array([(x + s * a, z + s * b) for a, b in p]))[::1 if area(q) > 0 else -1]
    plate(m, "gloss", egg(.25, .36, 0, .42, 22), .05, y=y, tint=coat), plate(m, "gloss", egg(.17, .17, 0, .8), .05, y=y - .004, tint=coat)
    plate(m, "gloss", poly((-.2, .55), (-.36, .24), (-.3, .2), (-.16, .4)), .04, y=y - .008, tint=coat)
    plate(m, "gloss", poly((.16, .5), (.36, .62), (.42, .58), (.2, .36)), .04, y=y - .008, tint=coat)
    plate(m, "gloss", poly((-.18, .04), (-.02, .04), (-.04, .1), (-.14, .1)), .09, y=y - .05, tint=beak)
    plate(m, "gloss", poly((.02, .04), (.18, .04), (.14, .1), (.04, .1)), .09, y=y - .05, tint=beak)
    layers = [("white", [[egg(.18, .28, 0, .38)]]), ("white", [[egg(.07, .09, -.06, .79, 12)], [egg(.07, .09, .06, .79, 12)]]),
              ("black", [[egg(.02, .028, -.05, .81, 8)], [egg(.02, .028, .05, .81, 8)]])]
    writing.flat(m, "gloss", layers, y - .011)
    plate(m, "gloss", poly((-.05, .76), (0, .69), (.05, .76), (0, .785)), .05, y=y - .05, tint=beak)
    box(m, "gloss", (x - .15 * s, y - .03, z + .6 * s), (x + .15 * s, y, z + .655 * s), bevel=.01, hide="f", tint="red")
    if scoop:
        plate(m, "gloss", poly((.36, .58), (.4, .56), (.46, .74), (.34, .76)), .05, y=y - .02, tint="#c98f4d")
        plate(m, "gloss", egg(.085, .075, .4, .8, 12), .07, y=y - .03, tint=scoop)


# lightning ----------------------------------------------------------------------------------------------------------------------------------

def bolt(m, x, z, high=1.5, y=-.12, tint="yellow", side="red", deep=.1):
    """A bolt of lightning in sheet iron. 60 triangles."""
    line = np.array([(.1, .5), (-.28, -.06), (-.03, -.03), (-.16, -.5), (.28, .1), (.04, .08), (.26, .5)]) * (high, high) + (x, z)
    plate(m, "gloss", line, deep, y=y, edge="gloss", tint=side), writing.flat(m, "gloss", [(tint, [[(line - (x, z)) * .84 + (x, z)]])], y - .005)
    rod(m, "steel", (x, y + deep, z + .1), (x, .02, z + .1), .03, 6, end="none", tint="silver")


# words on a desk ------------------------------------------------------------------------------------------------------------------------------

def inkwell(m, x, z, size=1., out=.62, glass="#27506f", ink="white"):
    """A bottle of ink as large as a barrel, with a quill in it, on a bracket. z is its foot. 420 triangles."""
    s, y = size, -out
    stay(m, x, z - .04, out + .22 * s, "black")
    lathe(m, "gloss", [(0, 0), (.3 * s, 0), (.34 * s, .05 * s), (.34 * s, .36 * s), (.27 * s, .47 * s), (.13 * s, .52 * s), (.13 * s, .62 * s), (.17 * s, .64 * s),
                       (.17 * s, .7 * s), (.11 * s, .7 * s), (.1 * s, .6 * s)], x, y, z, 14, limit=40, tint=glass)
    plate(m, "gloss", np.array([(-.2, .1), (.2, .1), (.2, .34), (-.2, .34)]) * s + (x, z), .02, y=y - .355 * s, tint="cream")
    writing.flat(m, "gloss", [(glass, [[circle(.05 * s, 9, x, z + .2 * s), circle(.03 * s, 9, x, z + .2 * s)[::-1]]])], y - .36 * s)
    foot, tip = np.array([x + .02, z + .5 * s]), np.array([x + .55 * s, z + 2.1 * s])
    way = (tip - foot) / np.linalg.norm(tip - foot)
    across, long = np.array([-way[1], way[0]]), float(np.linalg.norm(tip - foot))
    spot = lambda t, w: foot + way * (t * long) + across * (w * s) + (-.16 * s * math.sin(t * math.pi), 0)
    left, right = [spot(t, w) for t, w in ((.3, .03), (.36, .16), (.44, .15), (.46, .2), (.6, .21), (.62, .17), (.75, .2), (.9, .12))], [spot(t, -w) for t, w in ((.95, .05),
        (.8, .12), (.65, .15), (.63, .1), (.5, .14), (.34, .1), (.3, .02))]
    plate(m, "gloss", np.array([*left, spot(1.02, .02), *right])[::-1], .03, y=y - .015, tint=ink)
    for a, b in zip(np.linspace(0, .9, 6), np.linspace(.18, 1., 6)):
        beam(m, "gloss", (*(p := spot(a, 0))[:1], y, p[1]), (*(q := spot(b, 0))[:1], y, q[1]), .035 * s, .045, bevel=0, end="none", tint="#c9b98f")


# a shave ------------------------------------------------------------------------------------------------------------------------------------------

def razor(m, x, z, size=2.2, y=-.1, handle="#7a2430", turn=0.):
    """An open razor: a blade of steel and the handle it folds into, as wide as a door. 130 triangles."""
    s = size
    with m.at(x, y, z, lean=turn):
        plate(m, "chrome", np.array([(0, -.02), (.56, -.06), (.6, .0), (.6, .12), (.56, .145), (.08, .13), (0, .06)]) * s, .035, y=0)
        plate(m, "steel", np.array([(.02, .09), (.58, .1), (.57, .15), (.06, .14)]) * s, .05, y=-.008, tint="silver")
        with m.at(0, 0, .03 * s, lean=-38):
            for dy in (-.05, .045):
                plate(m, "gloss", np.array([(.04, -.05), (-.1, -.06), (-.5, -.09), (-.62, -.05), (-.64, .01), (-.5, .035), (-.1, .03), (.04, .035), (.07, 0)])[::-1] * s, .03,
                      y=dy, tint=handle)
        with m.at(0, -.056, .03 * s, tip=90):
            lathe(m, "brass", [(.035 * s, 0), (.03 * s, .02), (0, .03)], seg=9, limit=60, tint="gold")
    rod(m, "iron", (x + .3 * s, y, z + .05 * s), (x + .3 * s, 0, z + .05 * s), .03, 6, tint="black"), rod(m, "iron", (x, y, z), (x, 0, z), .03, 6, tint="black")


def barberpole(m, x, z, high=1.3, out=.34, r=.11):
    """Red, white and blue round a pole, a ball of milk glass on top that is lit when he is in. 560 triangles."""
    n, wide = 20, 3          # rows from foot to head, and columns in each of the four stripes
    for v in (z + .08, z + high - .08):
        beam(m, "chrome", (x, 0, v), (x, -out, v), .05, .05, bevel=0)
    for j, paint in enumerate(("red", "white", "royal", "white")):
        t, k = np.meshgrid(np.linspace(j, j + 1, wide + 1) * math.pi / 2, np.linspace(0, 1, n + 1))
        t = t - k * 3 * math.pi
        m.grid("gloss", np.stack([x + r * np.cos(t), r * np.sin(t) - out, z + high * k], -1), None, None, tint=paint)
    lathe(m, "chrome", [(0, -.27), (r * .7, -.2), (r * .9, -.1), (r * 1.25, -.05), (r * 1.25, 0), (r * .96, 0)], x, -out, z, 10, limit=50)
    lathe(m, "chrome", [(r * .96, 0), (r * 1.25, 0), (r * 1.25, .05), (r * .8, .08)], x, -out, z + high, 10, limit=50)
    lathe(m, "lamp", [(r * .8, .07), (r * 1.15, .17), (r * .85, .28), (0, .33)], x, -out, z + high, 10, limit=70, tint="#fff0cf")


# a clean shirt -----------------------------------------------------------------------------------------------------------------------------------------

def bubbles(m, spots, tints=("#dff1f2", "#a9dbe0", "white", "#f4b46a"), y=0.):
    """Soap bubbles of sheet iron along a bent pipe that carries the upper ones past the roof, each with the window of some other room in it. spots are
    (x, z, radius). 80 triangles each."""
    tube(m, "steel", [(x, y - .03, z) for x, z, _ in spots], .024, 5, end="none", tint="silver")
    for k, (x, z, r) in enumerate(spots):
        out = .1 + .07 * (k % 3)
        with m.at(x, y - out, z, tip=90):
            lathe(m, "gloss", [(r, 0), (r * .94, r * .25), (r * .7, r * .5), (0, r * .68)], seg=14, limit=50, tint=tints[k % len(tints)])
            lathe(m, "gloss", [(0, -.005), (r, 0)], seg=14, tint="grey")
        rod(m, "steel", (x, y, z), (x, y - out, z), .02, 5, end="none", tint="silver")
        if r > .2:
            box(m, "gloss", (x - r * .5, y - out - r * .56, z + r * .2), (x - r * .2, y - out - r * .4, z + r * .5), bevel=.01, hide="f", tint="white")
