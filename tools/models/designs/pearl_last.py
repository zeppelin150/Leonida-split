"""The pearl divers' houses six to eight: the man who dives with a hose, the maker of kites, and the old couple under thatch."""
import math

import numpy as np

from parts import cloth, fittings, furniture_light, household, marine_more, porch, props, rooftop, roofs, roofs_more
from parts.doors import Door
from parts.fittings import hang
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from . import pearl_base as base
from . import pearl_shells as shells
from . import pearl_work as work
from .pearl_base import BACK, EDGE, FLOOR, FRONT, GROUND, UNDER
from .pearl_roofs import lean, put, tin, underside
from .pearl_walls import Doorway, Hatch, wall


@model("sol_pearl_diver_house_{:02d}", (6,), dirt=1.15, ground=0.)
def manguera(m, n):
    """La Manguera. He goes deeper than the others, on sixty metres of yellow hose, and locks up what he breathes from."""
    high, bay = 2.55, 2.85
    base.stand(m, mended=((2, 2),), square=((0, 2), (3, 2)), braces=(("left", 1), ("right", 0)))
    base.platform(m)
    base.porch_floor(m, rim="royal")
    base.stair(m, risers=("mustard",), tint="silver")
    gold, blue = dict(trim="chalk", age=.7), "#3c5f86"
    wall(m, (4.2, FRONT), (-4.2, FRONT), [(0, high), (8.4, high)], [(None, 1.35, None, None, "raw", None), (1.35, None, None, .95, "batten", blue), (1.35, None, .95, None, "batten", "mustard")],
         [(2.55, .95, Window(1.1, 1.1, "sash", trim="chalk", plain=True)), (4.4, 0, Door(.92, 2.04, "plank", blue, trim="chalk", plain=True)), (6.5, .95, Hatch(1.1, .9, "top", blue, "chalk", "white"))], strips=False, **gold)
    wall(m, (-4.2, FRONT), (-4.2, BACK), [(0, high), (7.6, high)], [(None, 3.4, None, .95, "batten", blue), (None, 3.4, .95, None, "batten", "mustard"), (3.4, None, None, None, "tin", None)], [(1.7, .95, Hatch(.9, .9, "pair", blue, "chalk")), (5.6, 1., Hatch(.8, .8, None, None, None, None, 4))], **gold)
    wall(m, (4.2, BACK), (4.2, FRONT), [(0, high), (7.6, high)], [(None, 2.7, None, None, "drum", None), (2.7, None, None, .95, "batten", blue), (2.7, None, .95, None, "batten", "mustard")], [(4., .95, Hatch(.95, .9, "top", blue, "chalk", "coral")), (6.4, .95, Hatch(.7, .9, "left", blue, "chalk"))], **gold)
    wall(m, (-4.2, BACK), (4.2, BACK), [(0, high), (8.4, high)], [(None, 2.8, None, None, "ply", "mustard"), (2.8, 5.6, None, None, "raw", None), (5.6, None, None, None, "tin", "#8d5a45")], [(1.4, 1., Hatch(.85, .8, "top", blue)), (4.2, 0, Door(.85, 1.95, "plank", blue, trim="chalk", plain=True))], **gold)
    with m.at(0, (FRONT + BACK) / 2):
        planes = roofs.hip(m, 8.4, FRONT - BACK, FLOOR + high, 1.75, roofs.Style("crimp", tint="#8a4a36", trim="chalk", under="umber", age=1., plain=True), .35)
        put(m, planes[0], [("tyre", .3, .3), ("tyre", .62, .55)]), put(m, planes[2], [("tyre", .7, .3), ("patch", .4, .35), ("vent", .55, .6)]), put(m, planes[1], [("tyre", .45, .3)])
        with roofs.laid(m, planes[3]), m.at(3.6, 1.2, 0):
            rooftop.dish(m, .42, 10, 40, slope=24, on="crimp")
    lean(m, -4.2, bay, FRONT + .02, EDGE - .1, 2.36, 2.08, tin(None, mix=(("rust", None, .35), ("seam", blue, .15))), (-4.1, -2.85, -.1, bay - .05), .28, tint="silver")
    _bay(m, bay)
    base.rails(m, "poles", [((base.STAIR + .55, EDGE - .1), (bay, EDGE - .1)), ((-4.18, EDGE - .1), (base.STAIR - .55, EDGE - .1)), ((-4.18, FRONT + .03), (-4.18, EDGE - .14))], tint="chalk")
    _hoses(m)
    _store(m, blue)
    _manguera_below(m)


def _bay(m, bay):
    """The end of the porch closed in with tin, to keep the gear dry."""
    look = dict(trim="chalk", age=.8)
    wall(m, (4.26, EDGE - .04), (bay, EDGE - .04), [(0, 2.05), (4.26 - bay, 2.05)], [(None, None, None, None, "tin", "#b9bcb4")], [(.72, .95, Hatch(.7, .7, "top", "mustard"))], **look)
    wall(m, (4.26, FRONT), (4.26, EDGE - .04), [(0, 2.4), (EDGE - FRONT - .04, 2.05)], [(None, None, None, None, "drum", ("#c9a23c", "#3f6f9a", "#d6d0bf"))], ends=(0, 1), **look)
    wall(m, (bay, EDGE - .04), (bay, FRONT), [(0, 2.05), (EDGE - FRONT - .04, 2.4)], [(None, None, None, None, "raw", None)], [(.85, 0, Doorway(.8, 1.9, "royal", None, "gingham"))], ends=(0, 0), **look)
    p = [(4.5, EDGE + .2, FLOOR + 2.06), (bay - .08, EDGE + .2, FLOOR + 2.06), (bay - .08, FRONT + .02, FLOOR + 2.45), (4.5, FRONT + .02, FLOOR + 2.45)]
    roofs.cover(m, "corrugated", p, None, stuff="rust", pitch=.165, high=.012, sheet=.85, long=3., age=.8)
    underside(m, p, .85)


def _hoses(m):
    """Yellow air hose hung up in coils along the porch, his suits, his lead, and the flag that says he is down there."""
    with m.along((4.2, FRONT), (-4.2, FRONT)):
        for x, r, n in ((3.45, .26, 5), (5.35, .3, 6), (7.5, .26, 4)):
            work.hose_coil(m, x, FLOOR + 1.85, -.07, r, n - 1)
        work.lead(m, 3.5, FLOOR + .95), fittings.bulkhead(m, 4.95, -.03, FLOOR + 2.1, age=.5, plain=True)
        fittings.meter(m, 8.1, -.02, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    with m.along((4.2, EDGE), (-4.2, EDGE)):
        rod(m, "bare", (1.45, .1, FLOOR + 1.99), (4.3, .1, FLOOR + 1.97), .02, 6, tint="silver")
        for x, paint, side in ((2., "charcoal", "orange"), (2.75, "navy", "aqua"), (3.5, "charcoal", "yellow")):
            work.suit(m, x, FLOOR + 1.9, .13, paint, side)
    a = np.linspace(0, 5 * math.pi, 46)
    tube(m, "plastic", np.stack([-1. + 1.7 * a / a[-1], np.full(46, EDGE - .1) + .09 * np.sin(a), FLOOR + .93 - .19 + .26 * np.cos(a)], -1), .013, 5, tint="yellow")
    with m.along((4.2, EDGE), (-4.2, EDGE)), m.at(8.35, 0, 0):
        cloth.flag(m, 0, -.02, FLOOR + 2.3, "dive", .5, 1.1)
    furniture_light.bench(m, 1.65, 3.34, FLOOR, 1.3, 0, "mustard", back=False)


def _store(m, blue):
    """The back half of the underside boarded in, under lock and key."""
    top, x1, y0, y1 = -.055, 1.15, -4.42, -1.78
    look = dict(low=GROUND, age=1., ends=(1, 1))
    wall(m, (x1, y1), (-4.2, y1), [(0, top), (x1 + 4.2, top)], [(None, 1.5, None, None, "tin", None), (1.5, 3.9, None, None, "raw", None), (3.9, None, None, None, "ply", None)], [(2.6, GROUND - FLOOR, Door(.95, 1.75, "plank", blue, trim="silver", plain=True)), (4.6, -1.35, Hatch(.7, .6, None, bars=4))], **look)
    wall(m, (-4.2, y1), (-4.2, y0), [(0, top), (y1 - y0, top)], [(None, None, None, None, "raw", None)], [(1.3, -1.35, Hatch(.8, .6, "top", "mustard"))], **look)
    wall(m, (x1, y0), (x1, y1), [(0, top), (y1 - y0, top)], [(None, None, None, None, "drum", ("#c9a23c", "#a5452f", "#8a8f88"))], **look)
    wall(m, (-4.2, y0), (x1, y0), [(0, top), (x1 + 4.2, top)], [(None, 2.4, None, None, "ply", None), (2.4, None, None, None, "raw", None)], [(4.1, -1.4, Hatch(.7, .6, "shut", "mustard"))], **look)
    with m.along((-4.2, y0), (x1, y0)):                            # written on the plywood for everybody who comes by boat
        letters.flat(m, "wallpaint", [(paint, letters.moved(letters.lay(text, "plain", high, fine=.04), x, z, 2)) for paint, text, high, x, z in (("#e8e0cc", "NO", .42, .62, 1.5), ("#e8e0cc", "TOCAR", .42, 1.22, .98), ("#c9543c", "es mi aire", .2, 1.86, .62))], -.0175, fade=.9)
        work.hose_coil(m, 3.3, 1.9, -.06, .28, 3, "orange")
        for k in range(2):
            marine_more.oar(m, (4.75 + .16 * k, -.1, .05), (4.72 + .2 * k, -.06, 1.95))


def _manguera_below(m):
    """The reel, the compressor, and the tables in front of the store."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "planks"), work.openers(m, ax, ay, 30, bowl="yellow", by="jars")
    work.table(m, bx, by, "zinc", legs="drums"), work.openers(m, bx, by, 26, bowl="royal", turn=180), work.hoist(m, 0, BACK - .02, FLOOR + 2.3)
    work.reel(m, 2.1, -2.5, turn=12), work.compressor(m, 2.6, -3.7, turn=6, tint="orange")
    tube(m, "plastic", [(2.9, -3.35, .2), (3.4, -3.1, GROUND + .02), (3.7, -2.5, GROUND + .015), (3.3, -1.95, GROUND + .015), (2.7, -1.95, GROUND + .02), (2.45, -2.2, .25)], .013, 5, tint="yellow")
    props.prop(m, "fuelcan", 3.6, -3.6, GROUND, light=True), props.prop(m, "gas", 3.85, -1.8, GROUND, light=True)
    shells.heap(m, 3.1, 1.85, GROUND, 1.4, 1.05, .4, 84, .17)
    work.scale(m, .2, .75, drop=.5, tint="mustard"), work.bulb(m, -2., .1, tint="royal"), work.bulb(m, 2.2, .1, drop=.42)
    for x, y in ((-.1, 1.7), (.45, 1.9), (-3.8, .9)):
        shells.basket(m, x, y, GROUND, full=m.rnd(.5, .95))
    with m.along((1.15, -1.78), (-4.2, -1.78)):
        work.hose_coil(m, 1.85, 1.75, -.05, .3, 4), work.suit(m, .6, 1.8, -.06, "charcoal", "mustard")
    work.floats(m, 3.9, -.9, UNDER, 5, ("yellow", "orange", "white")), shells.strewn(m, -3.8, -1.5, 3.9, 2.3, GROUND, 34, .13)


KITES = (("magenta", "yellow"), ("lime", "lilac"), ("orange", "sky"), ("red", "white"), ("aqua", "magenta"), ("yellow", "red"), ("lilac", "orange"))


@model("sol_pearl_diver_house_{:02d}", (7,), dirt=1.05, ground=0.)
def cometas(m, n):
    """Las Cometas. When the sea is too rough to dive they make kites, and they built a room on the roof for the boy who tries them out."""
    x1, high, low = 2., 2.72, 2.2
    pink, lime = "#d98a96", "#a9b95a"
    base.stand(m, tint="#dfe3de", mended=((0, 2),), square=((1, 1), (2, 0)), braces=(("back", 2), ("left", 0), ("right", 1)))
    base.platform(m)
    base.porch_floor(m, rim="white")
    porch.deck(m, x1, BACK - .04, 4.3, FRONT - .055, FLOOR, "x", joists=False, wide=.23, age=.9)
    base.stair(m, risers=("magenta", "lime", "yellow"), rails="white")
    wide = x1 + 4.2
    wall(m, (x1, FRONT), (-4.2, FRONT), [(0, high), (wide, high)], [(None, None, None, None, "up", pink)],
         [(1.35, .9, Window(1.2, 1.1, "casement", trim="white", plain=True, shade="lime")), (3.1, 0, Door(.92, 2.04, "panel", lime, trim="white", plain=True)), (4.9, .95, Hatch(.95, .9, "top", lime, "white", "sky"))], trim="white", age=.55)
    wall(m, (-4.2, FRONT), (-4.2, BACK), [(0, high), (7.6, low)], [(None, 3.2, None, None, "up", pink), (3.2, None, None, None, "lap", "#c9c39a")], [(1.6, .95, Hatch(.9, .9, "pair", lime, "white")), (5.4, .9, Hatch(.85, .8, "left", "magenta"))], trim="white", age=.75)
    wall(m, (-4.2, BACK), (x1, BACK), [(0, low), (wide, low)], [(None, 2.2, None, None, "tin", "#b7a6ae"), (2.2, 4., None, None, "raw", None), (4., None, None, None, "ply", lime)], [(3.1, 0, Door(.85, 1.9, "plank", "magenta", trim="white", plain=True)), (5.1, .95, Hatch(.75, .75, "right", "white"))], trim="white", age=.8)
    wall(m, (x1, BACK), (x1, FRONT), [(0, low), (7.6, high)], [(None, 3.1, None, None, "lap", "#c9c39a"), (3.1, None, None, None, "up", pink)], [(1.9, .95, Hatch(.9, .8, "top", lime)), (4.6, 0, Doorway(.9, 2.02, "lime", "white", "flowers"))], trim="white", age=.7)
    with m.at((x1 - 4.2) / 2, (FRONT + BACK) / 2, turn=180):
        p = roofs.shed(m, wide, FRONT - BACK, FLOOR + low, FLOOR + high, tin("#b9bcb4", mix=(("rust", None, .3), ("seam", "#c27f8c", .12)), trim="white", under="umber"), .22, .25)[0]
        put(m, p, [("block", .1, .9), ("block", .62, .14), ("block", .25, .12), ("patch", .8, .5)])
    lean(m, -4.2, x1, FRONT + .02, EDGE - .1, 2.5, 2.14, tin(None, mix=(("rust", None, .25), ("seam", "#a9b95a", .15))), (-4.1, -2.85, -.4, x1), .28, "gloss", "white")
    beam(m, "gloss", (-4.47, FRONT + .18, FLOOR + high + .13), (x1 + .27, FRONT + .18, FLOOR + high + .13), .2, .052, up=(0, .06, 1), bevel=.004, tint="white")          # a board over the head of the sheets
    _crow(m, pink, lime)
    base.rails(m, "sticks", [((base.STAIR + .55, EDGE - .1), (4.18, EDGE - .1)), ((4.18, EDGE - .14), (4.18, BACK + .1)), ((4.18, BACK + .1), (x1 + .1, BACK + .1)), ((-4.18, FRONT + .03), (-4.18, EDGE - .14))], tint="white", gap=.18, tints=("white", None, "white", "magenta", None, "white"))
    _kites(m, x1)
    _cometas_below(m)


def _crow(m, pink, lime):
    """The room on the roof, with a balcony on brackets to fly things from."""
    xa, xb, ya, yb, foot, high, low = -4.1, -.9, -4.35, -.9, 2.2, 4.72, 4.3
    look = dict(low=FLOOR + foot, trim="white", age=.6, strips=False)
    wall(m, (xb, yb), (xa, yb), [(0, high), (xb - xa, high)], [(None, None, None, None, "up", lime)], [(1., 2.72, Door(.8, 1.75, "plank", "magenta", trim="white", plain=True)), (2.35, 3.25, Hatch(.75, .8, "top", "white", "white", "magenta"))], **look)
    wall(m, (xa, yb), (xa, ya), [(0, high), (yb - ya, low)], [(None, None, None, None, "up", lime)], [(1.8, 3.1, Hatch(.9, .85, "pair", "magenta", "white"))], **look)
    wall(m, (xa, ya), (xb, ya), [(0, low), (xb - xa, low)], [(None, None, None, None, "raw", None)], [(1.6, 3.1, Hatch(.8, .75, "top", "magenta"))], **look)
    wall(m, (xb, ya), (xb, yb), [(0, low), (yb - ya, high)], [(None, None, None, None, "up", lime)], [(1.7, 3.1, Hatch(.9, .85, "left", "magenta", "white"))], **look)
    with m.at((xa + xb) / 2, (ya + yb) / 2, turn=180):
        p = roofs.shed(m, xb - xa, yb - ya, FLOOR + low, FLOOR + high, tin(None, mix=(("rust", None, .3),), trim="white"), .3, .25)[0]
        m.both("gloss", [[np.add(q, (0, -.003, z)) for q in (p[2], p[3])] for z in (-.02, .037)], tint="white")          # closes the waves at its head, seen from the balcony
    z, out = FLOOR + 2.7, .05
    porch.deck(m, xa - .05, yb, xb + .05, out, z, "x", joists=False, wide=.2, age=.8)
    for a, b in (((xa - .05, out), (xb + .05, out)), ((xa - .04, yb), (xa - .04, out)), ((xb + .04, yb), (xb + .04, out))):
        beam(m, "gloss", (*a, z - .08), (*b, z - .08), .04, .14, bevel=.004, tint="white")
    for x in (xa + .1, (xa + xb) / 2, xb - .1):
        beam(m, "bare", (x, yb - .02, z - .06), (x, out, z - .06), .07, .09, bevel=.004, tint="white")
    with m.at(0, 0, z - FLOOR):
        base.rails(m, "poles", [((xa, out), (xb, out)), ((xa, yb + .05), (xa, out - .07)), ((xb, yb + .05), (xb, out - .07))], tint="white")
    with m.at(xa + .15, ya + .2, FLOOR + low + .1):
        rod(m, "bare", (0, 0, -.1), (0, 0, 1.35), .02, 6, tint="silver")
        for k, paint in enumerate(("magenta", "yellow", "lime")):
            m.quads("canvas", [[(.0, 0, 1.3 - .16 * k), (.5 - .1 * k, .1, 1.22 - .16 * k), (.5 - .1 * k, .1, 1.18 - .16 * k), (0, 0, 1.16 - .16 * k)], [(0, 0, 1.16 - .16 * k), (.5 - .1 * k, .1, 1.18 - .16 * k), (.5 - .1 * k, .1, 1.22 - .16 * k), (0, 0, 1.3 - .16 * k)]], tint=paint)


def kite(m, x, y, z, paints, size=.9, turn=0., tip=0., lean=0., tail=5):
    """A paper kite of two colours on two canes, hanging by its nose, with a tail of bows; it faces -y. 60 triangles."""
    a, b = paints
    with m.at(x, y, z, turn, tip, lean):
        w, top, low = size * .42, -size * .32, -size
        corners = [(0, 0, 0), (-w, .02, top), (0, 0, low), (w, .02, top)]
        mid = (0, -.02, top)
        for k, paint in enumerate((a, b, a, b)):
            p, q = corners[k], corners[(k + 1) % 4]
            for way, off in (((p, q, mid), 0), ((q, p, mid), .014)):
                m.put("canvas", np.array(way, float)[None] + (0, off, 0), [(0, 1, 2)], np.broadcast_to(np.cross(np.subtract(way[1], way[0]), np.subtract(way[2], way[0])), (1, 3, 3)) * 30, np.array([[(v[0], v[2]) for v in way]]), tint=paint, vary=.05)
        rod(m, "bare", (0, .006, .02), (0, .006, low), .006, 4, tint="tan"), rod(m, "bare", (-w, .022, top), (w, .022, top), .005, 4, tint="tan")
        if tail:
            line = np.array([(.06 * math.sin(k * 1.4), .02 * math.cos(k), low - .16 * k) for k in range(tail + 1)])
            tube(m, "rope", line, .003, 3, end="none", tint="white")
            for k, (u, v, s) in enumerate(line[1:]):
                m.quads("canvas", [[(u - .07, v, s - .03), (u, v, s), (u, v, s), (u - .07, v, s + .03)], [(u + .07, v, s + .03), (u, v, s), (u, v, s), (u + .07, v, s - .03)], [(u - .07, v, s + .03), (u, v, s), (u, v, s), (u - .07, v, s - .03)],
                                    [(u + .07, v, s - .03), (u, v, s), (u, v, s), (u + .07, v, s + .03)]], tint=paints[k % 2])


def _kites(m, x1):
    """Kites drying on lines over the side deck and on the walls, the bench where they are glued, the blue tank."""
    for (ax, ay), (bx, by), spots in (((4.06, EDGE - .2), (4.06, -2.2), (.16, .36, .56, .76)), ((x1 + .1, -2.1), (4.1, -2.2), (.5,))):
        rod(m, "gloss", (bx, by, FLOOR - .2), (bx, by, FLOOR + 2.3), .04, 6, tint="white")
        path = hang((ax, ay, FLOOR + 2.25), (bx, by, FLOOR + 2.25), .14, 12)
        tube(m, "rope", path, .006, 4, tint="white")
        for s in spots:
            x, y, z = path[round(s * (len(path) - 1))]
            kite(m, x, y, z - .02, KITES[round(s * 17) % 7], .95, turn=m.rnd(-40, 40) if ax == bx else m.rnd(-15, 15), tail=4)
    rod(m, "gloss", (4.06, EDGE - .2, FLOOR - .2), (4.06, EDGE - .2, FLOOR + 2.32), .04, 6, tint="white")
    with m.along((x1, FRONT), (-4.2, FRONT)):
        kite(m, 2.25, -.05, FLOOR + 2.35, KITES[0], .95, lean=12, tail=3), kite(m, 3.95, -.05, FLOOR + 2.4, KITES[2], .8, lean=-10, tail=3)
        fittings.bulkhead(m, 3.72, -.03, FLOOR + 2.2, age=.5, plain=True), fittings.meter(m, 5.95, -.02, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    with m.along((x1, BACK), (x1, FRONT)):
        kite(m, 3.4, -.064, FLOOR + 2.3, KITES[4], 1.05, lean=8, tail=3), kite(m, 5.7, -.05, FLOOR + 2.35, KITES[3], .9, lean=-6, tail=3)
    furniture_light.table(m, 3.1, .9, FLOOR, 1.7, .8, .76, 88, "white")
    for k, (x, y, paint) in enumerate(((3.1, .5, "magenta"), (3.2, 1.2, "yellow"), (3., .85, "sky"))):
        with m.at(x, y, FLOOR + .765 + .003 * k, turn=m.rnd(-40, 40)):
            m.quads("canvas", [[(-.25, -.2, 0), (.25, -.2, 0), (.25, .2, 0), (-.25, .2, 0)]], tint=paint)
    work.bundle(m, 2.35, -1., FLOOR, 1.9, 8, .016, 90), lathe(m, "plastic", [(0, 0), (.06, 0), (.065, .1), (.055, .1), (.05, .02), (0, .02)], 3.35, .2, FLOOR + .76, seg=9, tint="chalk")
    with m.at(3.3, -3.6, FLOOR):
        rooftop.tank(m, "poly", .55, 1.1, .7, "royal")
    furniture_light.bench(m, .65, 3.36, FLOOR, 1.4, 0, "lime"), work.jar(m, -1.9, 3.35, FLOOR, "croton", "magenta"), work.jar(m, 2.4, 3.3, FLOOR, "geranium", "yellow")


def _cometas_below(m):
    """The kites that are not finished hang here out of the wind; an old stove boils the glue."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "planks", legs="crossed"), work.openers(m, ax, ay, 40, bowl="magenta", by="none")
    work.table(m, bx, by, "door", "lime"), work.openers(m, bx, by, 36, bowl="white", turn=180), work.rope_ladder(m, -1.1, BACK - .06)
    for k, x in enumerate((-3.1, -2.1, -1.1)):
        kite(m, x, -4.3, UNDER + .05, KITES[(k * 2 + 1) % 7], .9, turn=m.rnd(-20, 20), tail=3)
    props.prop(m, "drum_rust", 2.6, -3.5, GROUND, light=True), lathe(m, "zinc", [(0, .01), (.2, .0), (.22, .24), (.21, .24), (.19, .03), (0, .03)], 2.6, -3.5, GROUND + props.top("drum_rust"), seg=12)
    work.bundle(m, 3.6, -3.1, GROUND, 1.2, 10, .04, 80), household.crate(m, 1.3, -3.6, GROUND, 10), household.crate(m, 1.35, -3.6, GROUND + .335, -8, tint="silver")
    shells.heap(m, -3., -2.9, GROUND, 1.9, 1.5, .5, 160, .15)
    work.scale(m, 3.75, -.75, drop=.5, tint="magenta"), work.mat(m, .2, -.9, -6, 1.5, 1.1, "#8a6f80", 3, 5), work.bulb(m, -2., .1, tint="lime"), work.bulb(m, 2.2, .1, drop=.42, tint="white")
    for x, y in ((3.6, 1.6), (3.3, 2.), (-.1, 1.9)):
        shells.basket(m, x, y, GROUND, full=m.rnd(.5, .95))
    work.hung_net(m, (4.05, 3.9, UNDER), (4.05, -.6, UNDER), .9, "#9a7f8f", ("magenta", "lime", "white"), 12, 2)
    shells.strewn(m, -3.8, -1.8, 3.9, 2.3, GROUND, 34, .13), work.floats(m, 3.8, -4.3, UNDER, 5, ("magenta", "yellow", "white"))


@model("sol_pearl_diver_house_{:02d}", (8,), dirt=.8, ground=0.)
def abuelos(m, n):
    """Los Abuelos. Whitewash every spring, blue round the foot against the flies, and the last palm roof on the beach. Nothing here is out of its place."""
    eave, k, rise = 2.1, .5, 2.35
    base.stand(m, square=((0, 2), (1, 2), (2, 2), (3, 2)), braces=(("back", 0), ("back", 2)))
    base.platform(m)
    base.porch_floor(m, rim="royal", age=.3)
    base.stair(m, risers=("royal",), rails="white")
    white = dict(trim="royal", age=.25, strips=False)
    lower, upper = (None, None, None, .8, "up", "royal"), (None, None, .8, None, "up", "white")
    wall(m, (4.2, FRONT), (-4.2, FRONT), [(0, eave), (1.7, eave + .85), (6.7, eave + .85), (8.4, eave)], [lower, upper],
         [(1.8, .95, Hatch(1.05, .95, "pair", "royal", "royal", "white")), (4.05, 0, Door(.95, 2.04, "plank", "royal", double=True, trim="royal", plain=True)), (6.9, .95, Hatch(.95, .95, "pair", "royal", "royal", "white"))], **white)
    wall(m, (-4.2, FRONT), (-4.2, BACK), [(0, eave), (7.6, eave)], [lower, upper], [(1.9, .9, Hatch(.9, .85, "pair", "royal", "royal", "white")), (5.4, .9, Hatch(.9, .85, "top", "royal", "royal"))], **white)
    wall(m, (4.2, BACK), (4.2, FRONT), [(0, eave), (7.6, eave)], [lower, upper], [(2., .9, Hatch(.9, .85, "top", "royal", "royal")), (5.6, .9, Hatch(.9, .85, "pair", "royal", "royal", "white"))], **white)
    wall(m, (-4.2, BACK), (4.2, BACK), [(0, eave), (8.4, eave)], [lower, upper], [(2.2, 0, Door(.9, 1.95, "plank", "royal", trim="royal", plain=True)), (5.6, .9, Hatch(1., .85, "pair", "royal", "royal"))], **white)
    with m.at(0, (EDGE + BACK) / 2 - .05):
        planes = roofs_more.thatch(m, 8.5, EDGE - BACK - .2, FLOOR + eave + .06, rise, "hip", .42, plain=True)
        _mended(m, planes)
    for x in (-4.1, -2.85, 0, 2.05, 4.1):
        beam(m, "gloss", (x, EDGE - .14, FLOOR - .2), (x, EDGE - .14, FLOOR + eave + .05), .11, .11, up=(0, 1, 0), bevel=.01, tint="white")
    beam(m, "gloss", (-4.25, EDGE - .14, FLOOR + eave + .03), (4.25, EDGE - .14, FLOOR + eave + .03), .1, .13, bevel=.006, tint="royal")
    base.rails(m, "cross", tint="white", top="royal")
    _abuelos_porch(m)
    _abuelos_below(m)


def _spot(p, u, v):
    """A place on a slope that narrows to its ridge: u along it, v up it."""
    return (p[0] * (1 - u) + p[1] * u) * (1 - v) + (p[3] * (1 - u) + p[2] * u) * v


def _mended(m, planes):
    """Last year's leak, covered with fresh palm that is still yellow; poles lie over the older leaf, tied down, so that no storm gets under it."""
    for p, (u0, u1, v0, v1) in ((planes[0], (.2, .44, .2, .62)), (planes[2], (.52, .8, .1, .4))):
        p = np.asarray(p, float)
        out = roofs.normal(p) * .2
        for k in range(3):                                         # three courses, each over the one below
            a, b = v0 + (v1 - v0) * k / 3, v0 + (v1 - v0) * (k + 1.5) / 3
            row = lambda v, lift, wob: np.array([_spot(p, u, v + m.rnd(-wob, wob)) + out * lift for u in np.linspace(u0 + .01 * k, u1 - .012 * k, 7)])
            roofs_more.fringe(m, [row(b, .9, .01), row((a + b) / 2, 1.25, .01), row(a - .035, 1.1, .018)], roofs.normal(p), 1.25, "#ffe9a8")
    for p, ups in ((planes[0], (.13, .68)), (planes[1], (.3,)), (planes[2], (.5,)), (planes[3], (.24,))):
        c = np.asarray(p, float) + roofs.normal(p) * .17
        for v in ups:
            a, b = c[0] + (c[3] - c[0]) * v, c[1] + (c[2] - c[1]) * v
            rod(m, "bare", a + (b - a) * m.rnd(.1, .16), b - (b - a) * m.rnd(.1, .16), .035, 6, tint="tan", vary=.1)


def _abuelos_porch(m):
    """Two rocking chairs, a niche for the Virgin with a light in it, plants in a row."""
    with m.along((4.2, FRONT), (-4.2, FRONT)):
        with m.at(5.2, -.02, FLOOR + 1.25):
            box(m, "gloss", (-.2, -.16, -.03), (.2, 0, 0), bevel=.004, tint="royal")
            for s in (-1, 1):
                box(m, "gloss", (s * .18 - .015, -.14, 0), (s * .18 + .015, 0, .36), bevel=0, tint="white")
                beam(m, "gloss", (s * .24, -.08, .34), (0, -.08, .5), .2, .02, up=(0, 0, 1), bevel=0, tint="royal")
            m.quads("gloss", [[(-.17, -.01, 0), (.17, -.01, 0), (.17, -.01, .4), (-.17, -.01, .4)]], tint="sky")
            lathe(m, "gloss", [(.055, 0), (.06, .02), (.035, .12), (.04, .18), (.022, .21), (.028, .24), (0, .275)], 0, -.07, 0, seg=9, limit=80, tint="#e9e2d2")
            lathe(m, "gloss", [(.063, .0), (.066, .02), (.045, .16), (.0, .17)], 0, -.066, 0, seg=9, limit=80, tint="royal")
            lathe(m, "lamp", [(0, 0), (.018, 0), (.018, .05), (0, .07)], .11, -.1, .0, seg=6)
            shells.oysters(m, np.array([(x, -.165, -.015) for x in np.linspace(-.18, .18, 7)]), (0, -1, 0), .06, up=True, inside=1., cup=-.1)
        fittings.meter(m, 8.1, -.02, FLOOR + 1.3, FLOOR + 2., FLOOR - .02, plain=True), fittings.bulkhead(m, 3.2, -.03, FLOOR + 2.15, age=.2, plain=True)
    for x, turn in ((3.55, 22), (2.9, -8)):
        props.prop(m, "rocker", x, 3.62, FLOOR, turn=turn, light=True)
    for x, plant in ((-2.3, "geranium"), (-1.5, "aloe"), (.8, "geranium"), (1.55, "croton"), (2.9, "geranium"), (3.6, "aloe")):
        work.jar(m, x, EDGE - .42, FLOOR, plant, m.pick(("white", "royal")))
    base.door_mat(m, .15, 3.4)
    with m.along((-4.2, BACK), (4.2, BACK)), m.at(2.2, -.1, 0):
        rooftop.ladder(m, FLOOR, kind="wood", over=.9, tint="#7f9cb5")


def _abuelos_below(m):
    """A cloth on one table and the oysters on the other, every basket by its size, her kitchen garden in fish boxes."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "planks", "chalk"), work.openers(m, ax, ay, 40, bowl="white", by="basin")
    work.table(m, bx, by, "planks", "chalk"), work.openers(m, bx, by, 34, bowl="royal", turn=180, by="jars")
    for k in range(5):
        shells.basket(m, -3.6 + .62 * k, -4.0, GROUND, r=.29 - .018 * k, high=.46 - .03 * k, full=.9)
    furniture_light.hammock(m, (.6, -4.2, 1.75), (3.9, -2.2, 1.8), .6, 1.2, "royal", "white")
    for k, x in enumerate((1.5, 2.3, 3.1)):
        box(m, "bare", (x - .36, 2.02, GROUND), (x + .36, 2.42, GROUND + .26), bevel=.006, tint="white"), box(m, "soil", (x - .32, 2.05, GROUND + .2), (x + .32, 2.39, GROUND + .265), bevel=0, hide="b")
        work.jar(m, x - .15, 2.22, GROUND + .2, ("geranium", "aloe", "croton")[k], "white")
    with m.at(-2.1, -2.6, GROUND):
        for s in (-1, 1):
            _bin(m, s * .62, s)
    work.hung_net(m, (-4.05, 2.4, UNDER), (-4.05, -.7, UNDER), 1., "#8fa9b5", ("white", "royal"), 9, 1)
    work.scale(m, -.3, -1.3, drop=.5, tint="white"), work.mat(m, .15, .85, 3, 1.5, 1.2, "#4f7396", 3, 7), work.bulb(m, -2., .1, tint="royal"), work.bulb(m, 2.2, .1, drop=.42, tint="royal")
    props.prop(m, "stool_white", -3.3, -.9, GROUND, light=True), household.broom(m, 3.9, .9, GROUND, 90, 4)
    for s in np.linspace(-4.1, 4.1, 26):
        shells.oysters(m, np.array([(s, 2.44, GROUND + .004)]), (0, .06, 1), .13, up=True, inside=1.)
    work.stow(m, -.9, -4., 1.4)


def _bin(m, x, s):
    """A bin of boards with shells in it, nacre up in one, rough in the other."""
    for (ax, ay), (bx, by) in (((-.55, -.5), (.55, -.5)), ((.55, -.5), (.55, .5)), ((.55, .5), (-.55, .5)), ((-.55, .5), (-.55, -.5))):
        for z in (.1, .29):
            beam(m, "bare", (x + ax, ay, z), (x + bx, by, z), .03, .17, bevel=.003, cut=3., tint="chalk", vary=.08)
    at = np.stack([x + m.dice.uniform(-.5, .5, 60), m.dice.uniform(-.45, .45, 60), np.full(60, .3) + m.dice.uniform(0, .07, 60)], -1)
    m.quads("stone", [[(x - .54, -.49, .3), (x + .54, -.49, .3), (x + .54, .49, .3), (x - .54, .49, .3)]], tint="#a89c86")
    shells.oysters(m, at, np.array([0, 0, 1.]) + m.dice.normal(0, .09, (60, 3)), .15, inside=1. if s > 0 else 0.)
