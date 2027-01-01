"""What people have on the terraces of the villas, and what stands behind them: sun beds, sofas, tables, bars, showers, rails, coolers, bins. All in light forms, because every
villa stands on the islands twenty times over."""
import math

import numpy as np

from parts import cloth
from parts.mouldings import blocks
from parts.roofs import laid
from parts.wear import stain
from shop.colour import shade
from shop.outline import circle
from shop.solids import beam, box, lathe, rod, sweep, tube

from .villas_glass import grained
from .villas_shell import FLOOR


# to lie and sit on ------------------------------------------------------------------------------------------------------

def sunbed(m, x, y, turn=0., pad="white", frame="white", towel=None, up=32., z=FLOOR, pillow=None, stuff="gloss"):
    """A broad sun bed with its foot to +y: a low frame, a mattress in three parts, its back propped up. 260 triangles."""
    c, s, hinge = math.cos(math.radians(up)), math.sin(math.radians(up)), -.25
    with m.at(x, y, z, turn=turn):
        blocks(m, stuff, [(a, b, 0) for a in (-.34, .27) for b in (-.9, .84)], [(a + .07, b + .07, .17) for a in (-.34, .27) for b in (-.9, .84)], "klrf", frame)
        blocks(m, stuff, [(-.36, -.98, .17)], [(.36, .98, .25)], "klrftb", frame)
        for k, far in enumerate((.63, .05)):
            cloth.cushion(m, 0, far, .25, .68, .6, .1, tint=pad, soft=.2, pinch=.01, plain=True)
        cloth.cushion(m, 0, hinge - .36 * c - .05 * s, .25 + .36 * s - .0, .68, .76, .1, tint=pad, tip=-up, soft=.2, pinch=.01, plain=True)
        beam(m, stuff, (0, hinge - .025 * s, .25 - .025 * c), (0, hinge - .74 * c - .025 * s, .25 + .74 * s - .025 * c), .66, .025, bevel=0, cut=9, tint=frame)
        if pillow:
            cloth.cushion(m, 0, hinge - .58 * c - .12 * s, .36 + .56 * s, .46, .24, .12, tint=pillow, tip=-up, plain=True)
        if towel:
            q, r = np.meshgrid((-.37, -.33, .33, .37), (.9, .5, .1, -.2))
            cloth.sheet(m, np.stack([q, r, .372 - .09 * (np.abs(q) > .35)], -1), "plain", towel, "white", "ends")


def sofa(m, x, y, turn=0., long=2.1, pad="white", frame="varnish", pillows=(), z=FLOOR, tint=None, deep=.85):
    """An outdoor sofa on a timber frame, its back to -y. 64 triangles a cushion and 60."""
    half, seats = long / 2, max(1, round(long / .75))
    with m.at(x, y, z, turn=turn):
        blocks(m, frame, [(-half, 0, .1), (-half, -.06, .1), (-half - .06, -.06, .1), (half, -.06, .1)], [(half, deep, .26), (half, 0, .7), (-half, deep, .5), (half + .06, deep, .5)], "klrftb", tint or "white")
        for k in range(seats):
            a = -half + (k + .5) * long / seats
            cloth.cushion(m, a, deep * .5 + .03, .26, long / seats - .02, deep - .1, .17, tint=pad, soft=.2, pinch=.01, plain=True)
            cloth.cushion(m, a, .1, .42, long / seats - .04, .46, .16, tint=pad, tip=76, soft=.25, pinch=.02, plain=True)
        for k, paint in enumerate(pillows):
            cloth.cushion(m, (k - (len(pillows) - 1) / 2) * long / max(1, len(pillows)) * .8, .26, .46, .42, .42, .13, tint=paint, tip=62, turn=m.rnd(-14, 14), plain=True)


def table(m, x, y, w=1.6, d=.9, high=.74, stuff="varnish", tint=None, turn=0., z=FLOOR, leg=.07):
    """A table on four legs. 50 triangles."""
    a, b = w / 2 - .05, d / 2 - .05
    with m.at(x, y, z, turn=turn):
        box(m, stuff, (-w / 2, -d / 2, high - .05), (w / 2, d / 2, high), bevel=.008, tint=tint)
        low, top = [(p - leg * (p > 0), q - leg * (q > 0), 0) for p in (-a, a) for q in (-b, b)], [(p + leg * (p < 0), q + leg * (q < 0), high - .05) for p in (-a, a) for q in (-b, b)]
        grained(m, stuff, low, top, "klrf", tint or "white") if stuff == "teak" else blocks(m, stuff, low, top, "klrf", tint or "white")


def drum(m, x, y, r=.24, high=.42, tint="white", stuff="stone", z=FLOOR, glasses=2):
    """A little round table, and what is left in the glasses on it. 110 triangles."""
    with m.at(x, y, z):
        lathe(m, stuff, [(r * .7, 0), (r * .55, high * .45), (r, high - .03), (r, high), (0, high)], seg=12, limit=50, tint=tint)
        for k in range(glasses):
            glass(m, r * .5 * math.cos(k * 2.3), r * .5 * math.sin(k * 2.3), high, m.pick(("orange", "lime", "red", "butter", "white")))


def glass(m, x, y, z, tint="orange"):
    """A long drink with a straw. 30 triangles."""
    lathe(m, "plastic", [(.026, 0), (.034, .13), (0, .125)], x, y, z, 6, limit=80, tint=tint)
    beam(m, "plastic", (x, y, z + .05), (x + .04, y + .02, z + .2), .007, .007, bevel=0, end="none", tint="white")


def chair(m, x, y, turn=0., tint="white", pad=None, z=FLOOR, stuff="gloss", high=.45, back=.9):
    """A garden chair that faces +y. 90 triangles, 150 with a cushion."""
    with m.at(x, y, z, turn=turn):
        blocks(m, stuff, [(-.24, -.22, 0), (.2, -.22, 0), (-.24, .18, 0), (.2, .18, 0)], [(-.2, -.18, back), (.24, -.18, back), (-.2, .22, high + .2), (.24, .22, high + .2)], "klrft", tint)
        blocks(m, stuff, [(-.25, -.213, high - .04)], [(.25, .24, high)], "klrftb", tint)
        blocks(m, stuff, [(-.2, -.21, back - .1), (-.2, -.21, back - .3)], [(.2, -.19, back - .003), (.2, -.19, back - .22)], "kftb", tint)     # one looks up at chairs on a balcony
        blocks(m, stuff, [(-.25, -.2, high + .18), (.19, -.2, high + .18)], [(-.19, .24, high + .22), (.25, .24, high + .22)], "klrftb", tint)
        if pad:
            cloth.cushion(m, 0, .02, high, .42, .4, .07, tint=pad, soft=.22, pinch=.01, plain=True)


def round_chair(m, x, y, turn=0., tint="orange", z=FLOOR, high=.4, r=.38):
    """A shell of moulded plastic on four thin legs, as the sixties had them, facing +y. 190 triangles."""
    with m.at(x, y, z, turn=turn):
        for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
            beam(m, "steel", (a * .3, b * .28, 0), (a * .14, b * .12, high - .03), .018, .018, bevel=0, end="none", tint="charcoal")
        a, t = np.meshgrid(np.radians(np.linspace(0, 360, 15)), np.linspace(0, 1, 5), indexing="ij")
        rise = high + .1 * t ** 2 + .42 * t ** 3 * np.clip(.35 - np.sin(a), 0, 1.35) / 1.35
        p = np.stack([r * t ** .8 * np.cos(a), r * .95 * t ** .8 * np.sin(a) * (1 + .1 * (np.sin(a) < 0)), rise], -1)
        deep = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))      # towards its hollow side, where its other face lies
        m.grid("plastic", p, tint=tint), m.grid("plastic", (p + deep / np.maximum(np.linalg.norm(deep, axis=-1, keepdims=True), 1e-9) * .008 * ((t > 0) * (t < 1))[..., None]).transpose(1, 0, 2), tint=tint)


def stool(m, x, y, tint="white", high=.72, legs="white", z=FLOOR):
    """A bar stool. 90 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, "gloss", [(.1, high - .05), (.17, high - .04), (.17, high), (0, high + .01)], seg=10, limit=50, tint=tint)
        for k in range(4):
            a = math.radians(90 * k + 45)
            beam(m, "gloss", (.2 * math.cos(a), .2 * math.sin(a), 0), (.1 * math.cos(a), .1 * math.sin(a), high - .04), .03, .03, bevel=0, end="none", tint=legs)
        ring = [(.165 * math.cos(a), .165 * math.sin(a), .24) for a in np.radians(np.arange(4) * 90 + 45)]
        sweep(m, "gloss", [(-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012)], ring, closed=True, tint=legs)


# to cook, wash and cool with ----------------------------------------------------------------------------------------------

def kitchen(m, x, y, turn=0., long=3., body="stone", tint="white", top="charcoal", doors="varnish", door_tint=None, grill=True, z=FLOOR, high=.9):
    """An outdoor kitchen, guests in front of it at +y and the cook behind: a counter with cupboards, a sink, a built-in grill with its hood up. 200 triangles."""
    half = long / 2
    with m.at(x, y, z, turn=turn):
        box(m, body, (-half, -.3, 0), (half, .3, high - .05), bevel=.01, hide="bt", cut=2., tint=tint)
        box(m, "stone", (-half - .04, -.34, high - .05), (half + .04, .42, high), bevel=.01, cut=2., tint=top)
        count = max(2, round(long / .62))
        for k in range(count):
            a = -half + .05 + k * (long - .1) / count
            box(m, doors, (a + .01, -.325, .08), (a + (long - .1) / count - .01, -.3, high - .1), bevel=0, hide="f", tint=door_tint)
        if grill:
            hob(m, half - .75, high)
        box(m, "steel", (.2 - half, -.2, high), (.72 - half, .18, high + .012), bevel=.004, hide="b", tint="silver")
        tube(m, "steel", [(.46 - half, .22, high), (.46 - half, .22, high + .3), (.46 - half, .16, high + .36), (.46 - half, .04, high + .34)], .014, 6, tint="silver")


def hob(m, x, high):
    """A gas grill let into a counter under a round hood with a bar to lift it by, the cook at -y. 90 triangles."""
    box(m, "steel", (x - .42, -.32, high - .22), (x + .42, .22, high + .06), bevel=.008, tint="silver")
    hood = [(-.2, 0), (.27, 0), (.27, .11), (.21, .22), (.07, .29), (-.1, .28), (-.2, .2)]
    sweep(m, "steel", hood, [(x - .38, 0, high + .06), (x + .38, 0, high + .06)], caps="all", cut=9., limit=50, tint="#b9bdbd")
    rod(m, "steel", (x - .3, -.31, high + .17), (x + .3, -.31, high + .17), .014, 6, tint="silver")
    for k in range(4):
        rod(m, "plastic", (x - .28 + .18 * k, -.32, high - .08), (x - .28 + .18 * k, -.35, high - .08), .022, 6, tint="charcoal")


def shower(m, x, y, turn=0., wall="white", tile="pooltiles", tint=None, z=FLOOR, high=2.2, wide=1., stuff="stucco"):
    """An outdoor shower that faces +y: a tiled wall, a pipe over it with a broad rose, a grating to stand on. 130 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, stuff, (-wide / 2, -.14, 0), (wide / 2, 0, high - .1), bevel=.012, hide="b", tint=wall)
        m.quads(tile, [[(wide / 2 - .08, .004, .1), (.08 - wide / 2, .004, .1), (.08 - wide / 2, .004, high - .2), (wide / 2 - .08, .004, high - .2)]], tint=tint)
        tube(m, "steel", [(0, .04, .9), (0, .04, high + .06), (0, .1, high + .12), (0, .42, high + .12)], .016, 6, tint="silver")
        lathe(m, "steel", [(0, high + .06), (.12, high + .06), (.12, high + .075), (.03, high + .1)], 0, .42, 0, 12, tint="silver")
        for a in (-.1, .1):
            rod(m, "steel", (a, .0, 1.1), (a, .07, 1.1), .03, 6, tint="silver")
        box(m, "varnish", (-wide / 2 + .06, .02, 0), (wide / 2 - .06, .92, .04), bevel=.006, hide="b", tint="bone")


def cooler(m, x, y, turn=0., tint="bone", z=FLOOR, size=.84):
    """The outside half of an air conditioner on its slab, blowing upwards. 130 triangles."""
    h, r = size * .9, size / 2
    with m.at(x, y, z, turn=turn):
        box(m, "stone", (-r - .1, -r - .1, 0), (r + .1, r + .1, .07), bevel=.01, hide="b", tint="silver")
        box(m, "steel", (-r, -r, .09), (r, r, h), bevel=.03, tint=tint)
        for k in range(4):
            with m.at(turn=90 * k):
                zs = np.linspace(.2, h - .12, 9)
                m.quads("steel", [[(-r + .07, -r - .003, a), (r - .07, -r - .003, a), (r - .07, -r - .003, a + .035), (.07 - r, -r - .003, a + .035)] for a in zs], tint="#3d3f3c")
        lathe(m, "steel", [(r * .8, h + .003), (0, h + .003)], seg=14, tint="#20211f")
        for a, b in ((r * .8, r * .72), (r * .5, r * .44), (r * .2, 0)):
            lathe(m, "steel", [(a, h + .012), (b, h + .012)], seg=14, tint=tint)
        stain(m, "rustwide", 0, .3, size * .8, .24, .5, -r - .004)


def bins(m, x, y, turn=0., tints=("bottle", "royal"), z=FLOOR, lid="charcoal"):
    """Wheeled bins side by side, their fronts to +y. 70 triangles each."""
    for k, paint in enumerate(tints):
        with m.at(x, y, z, turn=turn):
            with m.at(k * .68, m.rnd(-.05, .05), 0, turn=m.rnd(-7, 7)):
                low, top = (-.22, -.24, .22, .24), (-.28, -.34, .28, .32)
                a, b = ([(q[0], q[1], h), (q[2], q[1], h), (q[2], q[3], h), (q[0], q[3], h)] for q, h in ((low, .05), (top, 1.)))
                m.quads("plastic", [[a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]] for j in range(4)], tint=paint)
                box(m, "plastic", (-.3, -.38, 1.), (.3, .36, 1.05), bevel=.01, tint=paint if k % 2 else lid)
                for s in (-.25, .25):
                    rod(m, "plastic", (s - .03, -.24, .1), (s + .03, -.24, .1), .1, 10, tint="charcoal")


def gas(m, x, y, n=2, tint="white", z=FLOOR):
    """Tall gas bottles against a wall. 120 triangles each."""
    for k in range(n):
        lathe(m, "steel", [(.17, .0), (.18, .04), (.18, 1.05), (.14, 1.16), (.06, 1.2), (.06, 1.32), (0, 1.32)], x + .42 * k, y, z, 12, limit=45, tint=tint)


def meters(m, x, z=1.4, top=3.2, tint="silver"):
    """The electricity meter on a wall with its pipe going up, in the wall's frame. 110 triangles."""
    box(m, "steel", (x - .16, -.13, z), (x + .16, 0, z + .46), bevel=.008, hide="f", tint=tint)
    with m.at(x, -.13, z + .3, tip=90):
        lathe(m, "steel", [(.1, 0), (.1, .04), (.07, .075), (0, .08)], seg=10, limit=50, tint="#59615f")
    for a, b, off in ((z + .46, top, 0.), (FLOOR, z, .08)):
        tube(m, "steel", [(x + off, -.05, a), (x + off, -.05, b)], .024, 6, end="none", tint=tint)
    box(m, "steel", (x + .28, -.1, z + .04), (x + .52, 0, z + .36), bevel=.006, hide="f", tint="bone")


def panels(m, slope, x, y, cols=3, rows=1, w=1.02, h=1.68, tint="#16233c", tilt=0.):
    """Solar panels lying on a roof's slope, whose corners slope gives: x, y is the middle of their foot in its frame. 22 triangles each."""
    with laid(m, slope):
        for c in range(cols):
            for r in range(rows):
                with m.at(x + (c - (cols - 1) / 2) * (w + .03), y + r * (h + .03), .1, tip=tilt):
                    box(m, "steel", (-w / 2, 0, 0), (w / 2, h, .045), bevel=0, hide="" if tilt else "b", tint="silver")
                    lines = [((a - .006, .03), (a + .006, h - .03)) for a in np.linspace(-w / 2 + .03, w / 2 - .03, 4)[1:-1]] + [((-w / 2 + .03, b - .006), (w / 2 - .03, b + .006)) for b in np.linspace(.03, h - .03, 6)[1:-1]]
                    m.quads("gloss", [[(.03 - w / 2, .03, .047), (w / 2 - .03, .03, .047), (w / 2 - .03, h - .03, .047), (.03 - w / 2, h - .03, .047)]], tint=tint)
                    m.quads("steel", [[(*a, .05), (b[0], a[1], .05), (*b, .05), (a[0], b[1], .05)] for a, b in lines], tint="#5d6b80")


# rails --------------------------------------------------------------------------------------------------------------------

def glass_rail(m, path, z, high=1.05, post="silver", gap=1.5, top=True):
    """Sheets of glass between slim posts under a flat rail. 60 triangles a sheet."""
    for leg, (a, b) in enumerate(zip(path, path[1:])):
        long = math.dist(a, b)
        count = max(1, round(long / gap))
        with m.along(a, b, z):
            xs = np.linspace(0, long, count + 1)
            posts = xs[leg > 0:]                                 # the leg before this one has put up the post at the corner
            blocks(m, "steel", [(x - .02, -.02, 0) for x in posts], [(x + .02, .02, high - .012) for x in posts], "klrf", post)
            for p, q in zip(xs, xs[1:]):
                sheet = [(p + .05, 0, .08), (q - .05, 0, .08), (q - .05, 0, high - .06), (p + .05, 0, high - .06)]
                m.quads("glass", [sheet, sheet[::-1]], tint=(.8, .93, .9), fade=.13)
            if top:
                beam(m, "steel", (.026 * (leg > 0), 0, high), (long + .025, 0, high), .05, .035, bevel=.004, cut=6., tint=post)


def ring(m, x, y, z, r=.42, thick=.1, tint="coral", second="white", turn=0., tip=0.):
    """A swimming ring or a lifebelt in two paints. 200 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        a = np.radians(np.linspace(0, 360, 17))
        for k, (p, q) in enumerate(zip(a, a[1:])):
            net = [[((r + thick * math.cos(t)) * math.cos(u), (r + thick * math.cos(t)) * math.sin(u), thick * math.sin(t)) for u in (p, q)] for t in np.radians(np.linspace(0, 360, 7))]
            m.grid("plastic", np.array(net), None, tint=second if k % 4 == 0 else tint)


def mast(m, x, y, high=6., z=FLOOR, kind="sun", size=.9, turn=200., tint="white"):
    """A white mast with a flag streaming from it: one of cloth.FLAGS, a paint, or dive, the divers' own. 260 triangles."""
    u0, v0, u1, v1, shape = cloth.FLAGS.get(kind, (0, 0, 1, 1, 1.5))
    lathe(m, "stone", [(.2, 0), (.17, .22), (.07, .3), (0, .3)], x, y, z, 8, limit=40, tint="chalk")
    lathe(m, "gloss", [(.055, .2), (.03, high), (.065, high + .03), (.065, high + .1), (0, high + .14)], x, y, z, 8, limit=60, tint=tint)
    t, s = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, 1, 11), indexing="ij")
    band = {}
    if kind == "dive":                                           # red with a white band from corner to corner: there are divers about
        s = np.array([np.r_[np.linspace(0, max(0, k - .13), 5), k, np.linspace(min(1, k + .13), 1, 5)] for k in np.linspace(.0, 1., 6)])
        kind, shape, band = "red", 1.25, dict(second="white", where=np.isin(np.arange(50) % 10, (4, 5)))
    far = s * size * shape * .93
    with m.at(x, y, z, turn=turn):
        p = np.stack([.04 + far, .11 * np.sin(s * 8.5 + t * 1.4) * s ** .7, high - .12 - t * size - .2 * size * s ** 1.6 + .03 * np.sin(s * 9 + 1) * t], -1)
        uv = np.stack([u0 + (u1 - u0) * s, v1 + (v0 - v1) * t], -1)
        cloth.lay(m, p, cloth._quads(6, 11), uv, "flags" if kind in cloth.FLAGS else "plain", None if kind in cloth.FLAGS else kind, **band)


def telescope(m, x, y, turn=0., z=FLOOR, tint="gold"):
    """A brass telescope on three wooden legs, looking along +y. 90 triangles."""
    with m.at(x, y, z, turn=turn):
        for a in (90, 210, 330):
            beam(m, "varnish", (.34 * math.cos(math.radians(a)), .34 * math.sin(math.radians(a)), 0), (0, 0, 1.28), .035, .025, bevel=0, end="none")
        rod(m, "gloss", (0, -.42, 1.28), (0, .28, 1.42), .035, 8, tint=tint), rod(m, "gloss", (0, .28, 1.42), (0, .62, 1.488), .046, 8, tint=tint)


def chimney(m, x, y, z0, z1, w=.9, d=.7, tint="white", stuff="stucco", trim=None, pots=2, steps=(), flue="charcoal"):
    """A chimney from z0 to z1. steps are its shoulders, as the old houses of the islands have them: (height, how much wider and how much deeper it is below).
    40 triangles and as many for each shoulder."""
    trim, foot = trim or shade(tint, 1.03), z0
    for top, dw, dd in steps:
        box(m, stuff, (x - w / 2 - dw, y - d / 2 - dd, foot), (x + w / 2 + dw, y + d / 2 + dd, top), bevel=.02, cut=2., hide="b", tint=tint)
        foot = top - .02
    box(m, stuff, (x - w / 2, y - d / 2, foot), (x + w / 2, y + d / 2, z1 - .16), bevel=.02, cut=2., hide="bt", tint=tint)
    box(m, stuff, (x - w / 2 - .06, y - d / 2 - .06, z1 - .34), (x + w / 2 + .06, y + d / 2 + .06, z1 - .24), bevel=.012, tint=trim)
    box(m, stuff, (x - w / 2 - .09, y - d / 2 - .09, z1 - .16), (x + w / 2 + .09, y + d / 2 + .09, z1), bevel=.016, tint=trim)
    for k in range(pots):
        lathe(m, "stone", [(.12, 0), (.1, .24), (.13, .26), (.13, .3), (.09, .3), (.08, .1), (0, .1)], x + (k - (pots - 1) / 2) * .34 * (w > d), y + (k - (pots - 1) / 2) * .34 * (w <= d), z1, 9, limit=50, tint=flue)


def porthole_ring(m, x, z, r, y=0., tint="white", stuff="steel", wide=.07, seg=18):
    """The ring round a round window, in the wall's frame. 110 triangles."""
    way = [(*p, 0) for p in circle(r, seg)]
    with m.at(x, y, z, tip=90):
        sweep(m, stuff, [(0, 0), (wide, 0), (wide, .03), (wide * .4, .055), (0, .03)], way, closed=True, smooth=True, cut=9., limit=50, tint=tint)


def strung(m, points, sag=.25, gap=.5, tint="charcoal", r=.032):
    """Bulbs on a cable slung from point to point. 20 triangles a metre."""
    for a, b in zip(points, points[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        long = float(np.linalg.norm(b - a))
        drop = sag * (long / 4) ** 1.4
        at = lambda t: a + (b - a) * t - (0, 0, 4 * drop * t * (1 - t))
        line = [at(t) for t in np.linspace(0, 1, max(4, round(long * 1.2)))]
        sweep(m, "gloss", [(-.007, -.006), (.007, -.006), (0, .007)], line, caps="", cut=99., tint=tint)
        for t in (np.arange(round(long / gap)) + .5) / round(long / gap):
            lathe(m, "lamp", [(0, -.09), (r, -.05), (.014, 0)], *at(t), 4, limit=100, tint="#ffe0a6")


def rags(m, q, tint):
    """Pieces of plain cloth, seen from both sides: four corners each. 2 triangles a piece."""
    k, q = cloth.CELLS["plain"][0], np.asarray(q, float).reshape(-1, 4, 3)
    spot = np.array([(k % 4 + .5) / 4, (3.5 - k // 4) / 4])
    m.quads("atlas_cloths", q, np.tile(spot + np.array([(-.03, -.03), (.03, -.03), (.03, .03), (-.03, .03)]), (len(q), 1, 1)), tint=tint)


def cake(m, x, y, z, tint="white", trim="pink"):
    """Three tiers and a ribbon round each. 130 triangles."""
    for r, low, high in ((.24, 0, .15), (.17, .15, .29), (.1, .29, .42)):
        lathe(m, "gloss", [(r, low), (r, high), (0, high)], x, y, z, 14, limit=50, tint=tint)
        lathe(m, "gloss", [(r + .004, low), (r + .004, low + .04)], x, y, z, 14, limit=50, tint=trim)


def spread_cloth(m, x, y, w, d, z, high=.75, tint="white", turn=0., what="plain"):
    """A long table under a cloth that hangs to the floor in folds. 130 triangles."""
    with m.at(x, y, z, turn=turn):
        ring = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
        xs = np.linspace(-w / 2, w / 2, max(2, round(w / .9)) + 1)
        cloth.sheet(m, [[(u, v, high) for u in xs] for v in (d / 2, -d / 2)], what, tint)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            count = max(4, round(math.dist(a, b) / .28))
            with m.along(a, b):
                x_ = np.linspace(0, math.dist(a, b), count + 1)
                wave = .03 * np.where(np.arange(count + 1) % 2, 1, .1)
                wave[[0, -1]] = 0
                cloth.sheet(m, [[(u, -.004 - .0 * v, high) for u, v in zip(x_, wave)], [(u, -v, high * .55) for u, v in zip(x_, wave)], [(u, -v * 2, .01) for u, v in zip(x_, wave)]], what, tint)

