"""On top of the offshore banks: flat roofs with their plant, a window cleaners' cradle, a mast, a helipad, and terraces for people with a key.

Drawn in the building's frame, z the height of the roof.
"""
import math

import numpy as np

from parts import fittings, rooftop, steel, wear
from shop.outline import circle, oblong
from shop.solids import beam, box, floor, lathe, rod, tube


def deck(m, x0, y0, x1, y1, z, stuff="tar", tint=None, holes=(), puddles=2, cut=1.8, outline=None):
    """A flat roof with its standing water, darker along the edges where the leaves rot. outline is for a roof that isn't an oblong, and has to be convex."""
    floor(m, stuff, oblong(x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2) if outline is None else outline, z, holes, cut, tint=tint)
    for _ in range(puddles):
        rooftop.puddle(m, m.rnd(x0 + 1.5, x1 - 1.5), m.rnd(y0 + 1.2, y1 - 1.2), z, m.rnd(1., 2.), m.rnd(.6, 1.2), m.chance(.5))


def plant(m, things, z):
    """Roof clutter at places: (name, x, y, turn and whatever else that part of rooftop wants). Names as in parts/rooftop.py."""
    for name, x, y, turn, *how in things:
        with m.at(x, y, z, turn):
            getattr(rooftop, name)(m, **(how[0] if how else {}))


def duct(m, points, w=.5, h=.4, tint="silver"):
    """An air duct across a roof on little feet, its joints showing. points are its middle line."""
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        beam(m, "zinc", a, b, w, h, bevel=0, cut=1.2, tint=tint)
        long = np.linalg.norm(b - a)
        for s in np.arange(.3, long - .1, 1.2):
            p = a + (b - a) * s / long
            way = (b - a) / long * .025
            beam(m, "zinc", p - way, p + way, w + .05, h + .05, bevel=0, tint="grey")


# the cradle ---------------------------------------------------------------------------------------------------

def davit(m, x, y, z, reach=1.3, high=1.9, tint="silver"):
    """A small crane at the edge of a roof, its arm out over y + reach. Gives back where its rope hangs from."""
    box(m, "concrete", (x - .3, y - 1.1, z), (x + .3, y - .5, z + .35), .015, 1., "b", tint="stone")
    steel.bar(m, (x, y - .2, z), (x, y - .2, z + high), "box", .12, .12, tint=tint)
    steel.bar(m, (x, y - 1., z + high - .05), (x, y + reach, z + high + .12), "box", .1, .1, tint=tint)
    steel.bar(m, (x, y - .2, z + .6), (x, y + .5, z + high - .02), "box", .06, .06, tint=tint)
    steel.bar(m, (x, y - .85, z + .3), (x, y - .85, z + high - .05), "box", .06, .06, tint=tint)
    lathe(m, "steel", [(.02, -.03), (.09, -.03), (.09, .03), (.02, .03)], x, y + reach - .06, z + high + .02, seg=9, tint="charcoal")
    return x, y + reach - .06, z + high + .02


def cradle(m, a, b, z, lean=2.2, tint="orange"):
    """A window cleaners' cradle hung between the ropes at a and b (each x, y, z where the rope leaves its davit), its floor at z and not quite level:
    a trough of grating with rails, a winch at each end, and what they left in it. 1,500 triangles."""
    (xa, y, za), (xb, _, zb) = a, b
    x, half = (xa + xb) / 2, abs(xb - xa) / 2
    with m.at(x, y, z, lean=lean):
        for s in (-1, 1):
            steel.bar(m, (-half - .1, s * .3, 0), (half + .1, s * .3, 0), "box", .07, .05, tint=tint)
            for h in (.5, .95):
                rod(m, "steel", (-half - .1, s * .3, h), (half + .1, s * .3, h), .02, 6, tint=tint)
            for k in range(5):
                u = -half + half * k / 2
                rod(m, "steel", (u, s * .3, 0), (u, s * .3, .95), .018, 6, end="none", tint=tint)
            box(m, "seam", (-half - .1, s * .3 - .006, .03), (half + .1, s * .3 + .006, .2), 0, 1., tint="yellow")
        box(m, "tread", (-half - .1, -.28, -.02), (half + .1, .28, .01), 0, 1., tint="silver")
        for s in (-1, 1):
            box(m, "steel", (s * half - .1, -.14, .32), (s * half + .1, .14, .72), .02, 1., tint="charcoal")
            steel.bar(m, (s * half, 0, 0), (s * half, 0, 1.35), "box", .05, .05, tint="silver")
        _kit(m, half)
    for p, q, s in ((xa, za, -1 if xa < xb else 1), (xb, zb, 1 if xa < xb else -1)):
        foot = z + 1.35 - s * half * math.sin(math.radians(lean))
        rod(m, "steel", (p, y, foot), (p, y, q), .008, 5, 9., "none", tint="charcoal")
        rod(m, "rubber", (p + .05, y, z - m.rnd(.8, 2.4)), (p + .05, y, q), .006, 5, 9., "none", tint="black")


def _kit(m, half):
    """Two buckets, a squeegee on its pole, a cloth and somebody's shirt over the rail."""
    from parts import modern, props
    props.pail(m, -half * .45, .05, .01, 20, "royal")
    props.pail(m, half * .3, -.08, .01, 70, "red")
    tube(m, "steel", [(-half * .2, .1, .02), (half * .25, .33, 1.9)], .012, 5, tint="silver")
    box(m, "rubber", (half * .25 - .2, .31, 1.88), (half * .25 + .2, .35, 1.94), 0, 2., tint="black")
    modern.hang(m, half * .62, .3, .97, .5, "yellow")
    modern.hang(m, -half * .75, .3, .97, .3, "chalk")


# masts and pads -----------------------------------------------------------------------------------------------

def mast(m, x, y, z, h=5., tint="white", dishes=2, lamp=True):
    """A slim lattice mast with whips, panels and a red lamp at its tip, stayed by three wires. 900 triangles."""
    with m.at(x, y, z):
        foot = circle(.26, 3, first=30)
        for a in foot:
            rod(m, "steel", (*a, 0), (*(a * .45), h), .022, 6, tint=tint)
        bays = max(4, round(h / .6))
        for k in range(bays):
            s, t = (1 - .55 * k / bays), (1 - .55 * (k + 1) / bays)
            for i in range(3):
                rod(m, "steel", (*(foot[i] * s), h * k / bays), (*(foot[(i + 1) % 3] * t), h * (k + 1) / bays), .01, 4, end="none", tint=tint)
        for k in range(3):
            a = math.radians(90 + 120 * k)
            rod(m, "steel", (math.cos(a) * .1, math.sin(a) * .1, h * .8), (math.cos(a) * 2.1, math.sin(a) * 2.1, .05), .005, 4, 9., "none", tint="charcoal")
        for k, a in enumerate((20, 140, 260)):
            with m.at(0, 0, h * .72 + k * .05, turn=a):
                box(m, "plastic", (-.08, .2, -.4), (.08, .27, .4), .01, 2., tint="chalk")
        for k in range(dishes):
            with m.at(0, 0, h * (.38 + .2 * k), turn=60 + 130 * k, tip=90):
                lathe(m, "plastic", [(0, -.6), (.14, -.58), (.23, -.5), (.26, -.38), (0, -.34)], seg=12, tint="white")
        rod(m, "steel", (0, 0, h - .1), (0, 0, h + 1.1), .012, 5, tint=tint)
        if lamp:
            lathe(m, "neon", [(0, 0), (.05, 0), (.06, .06), (.04, .13), (0, .15)], .09, 0, h, seg=8, tint="#ff3b2a")


def bigdish(m, x, y, z, r=1.2, aim=30., up=42., tint="white"):
    """A dish as wide as a car on a steel mount, looking up at whatever it is the bank listens to. 420 triangles."""
    with m.at(x, y, z, turn=aim):
        box(m, "concrete", (-.5, -.5, 0), (.5, .5, .25), .015, 1., "b", tint="stone")
        lathe(m, "steel", [(.16, .25), (.13, .4), (.13, r * .95), (0, r)], seg=10, tint="grey")
        for s in (-1, 1):
            rod(m, "steel", (s * .42, -.38, .25), (s * .1, 0, r * .85), .03, 6, tint="grey")
        with m.at(0, .12, r * .98, tip=up - 90):                     # its axis, z, now looks out over y and up
            bowl = [(r * f, r * (.1 + .32 * f * f)) for f in (.08, .35, .6, .8, 1.)]
            lathe(m, "smooth", [(0, r * .1), *bowl], seg=22, tint=tint)
            lathe(m, "smooth", [(a, b + .02) for a, b in bowl[::-1]] + [(0, r * .1 + .02)], seg=22, tint=tint)
            lathe(m, "steel", [(r, r * .42), (r + .02, r * .43), (r, r * .44)], seg=22, tint=tint)
            tip = (0, 0, r * .98)
            for k in range(3):
                a = math.radians(90 + 120 * k)
                rod(m, "steel", (math.cos(a) * r * .92, math.sin(a) * r * .92, r * .38), tip, .014, 5, tint="grey")
            lathe(m, "plastic", [(.0, -.14), (.08, -.12), (.07, .06), (0, .1)], *tip, seg=8, tint="chalk")


def helipad(m, x, y, z, r=5., tint="#4f5a60", ink="#e9e6dc", ring="yellow", lamps=8):
    """A landing mark on a flat roof: a painted disc, its ring, an H worn by nobody's skids, and lamps round the edge. 400 triangles."""
    steps = 40
    t = np.linspace(0, 2 * math.pi, steps + 1)
    ways = np.stack([np.cos(t), np.sin(t)], -1)
    for r0, r1, paint, lift in ((.0, r, tint, .03), (r * .86, r * .95, ring, .036), (r * .52, r * .58, ink, .036)):
        net = np.stack([np.column_stack([ways * v + (x, y), np.full(steps + 1, z + lift)]) for v in (r1, r0)])
        m.grid("concrete", net, np.repeat([[0., 0, 1]], 2 * (steps + 1), 0), tint=paint)
    edge = np.stack([np.column_stack([ways * r + (x, y), np.full(steps + 1, v)]) for v in (z - .0, z + .03)])
    m.grid("concrete", edge, tint=tint)
    for a, b, c, d in ((-.32, -.42, -.18, .42), (.18, -.42, .32, .42), (-.18, -.08, .18, .08)):
        q = np.array([(a, b), (c, b), (c, d), (a, d)]) * r * .8 + (x, y)
        m.quads("concrete", [np.column_stack([q, np.full(4, z + .042)])], tint=ink)
    for k in range(lamps):
        a = 2 * math.pi * (k + .5) / lamps
        lathe(m, "steel", [(.09, 0), (.08, .05), (.05, .06)], x + math.cos(a) * r * .99, y + math.sin(a) * r * .99, z + .02, seg=8, tint="charcoal")
        lathe(m, "neon", [(.045, .05), (.04, .11), (0, .13)], x + math.cos(a) * r * .99, y + math.sin(a) * r * .99, z + .02, seg=7, tint="#9dff8a")
    with m.at(x, y, z + .045):
        wear.stain(m, "oil", r * .2, -r * .2, .9, .9, .5, flat=True)


def rail(m, points, z, high=1.05, front="glass", tint="silver"):
    """A rail along the edge of a terrace: posts, a top bar and glass or wires between."""
    path = [(a, b, z) for a, b in points]
    if front == "wires":
        return fittings.pipe_rail(m, path, high, 4, .016, 1.6, tint, False, 5)
    from .banks_street import sheet
    for a, b in zip(np.array(path, float), np.array(path[1:], float)):
        n = max(1, round(np.linalg.norm(b - a) / 1.5))
        for k in range(n + 1):
            p = a + (b - a) * k / n
            box(m, "steel", p - (.02, .02, 0), p + (.02, .02, high), 0, 9., "b", tint=tint)
        beam(m, "steel", a + (0, 0, high), b + (0, 0, high), .06, .035, bevel=.004, cut=3., tint=tint)
        step = (b - a) / n
        sheet(m, [[a + step * (k + .04) + (0, 0, .1), a + step * (k + .96) + (0, 0, .1), a + step * (k + .96) + (0, 0, high - .06), a + step * (k + .04) + (0, 0, high - .06)] for k in range(n)])
