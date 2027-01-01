"""A house of the rows that is being built, and has been for eleven years: bare posts and blocks, pipes and planks before them, an orange net, steel that waits
for a third storey, a bathtub on its way up.

Fronts are drawn in the frame of rows_house.street; what stands on the roof or along the walk in the world's.
"""
import math

import numpy as np

from parts.furniture import umbrella
from parts.props import prop
from parts.wear import stain
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .rows_arcades import overhead
from .rows_empty import scaffold
from .rows_ends import torn
from .rows_goods2 import board
from .rows_house import DECK, WALK, WALL, opened, rear, sheet, street
from .rows_signs import field, fitted, onwall
from .rows_wear import band

RUST, FORM = "#a4562f", "#b9b4a8"


# as poured --------------------------------------------------------------------------------------------------------------------------------

def raw(m, h, xs=(-.955, -.34, .34, .955), z=3.16, props=(-.66, -.1, .12, .68)):
    """Posts and a beam of concrete that still show the boards they were cast in, and jacks of steel that were to stay for a month. 400 triangles."""
    y = h.face - .2
    for share in xs:
        x = share * (h.half - .02)
        box(m, "form", (x - .19, y - .19, WALK - .01), (x + .19, y + .19, z), bevel=.012, cut=.9, hide="tb", tint=FORM)
        for s in (-1, 1):
            tube(m, "rust", [(x + s * .2, y + .1, z - .5), (x + s * .24, y + .12, z - .3), (x + s * .23, y + .1, z - .05)], .008, 4, tint=RUST)
    box(m, "form", (-h.half, y - .2, z), (h.half, y + .215, DECK), bevel=.012, cut=1.1, tint=FORM)
    for s in (-1, 1):
        x0, x1 = sorted((s * h.half, s * (h.half - .24)))
        box(m, "form", (x0, WALL - .02, z + .05), (x1, y - .17, DECK), bevel=0, cut=1., hide="kf", tint=FORM)
    for share in props:
        x = share * h.half
        rod(m, "rust", (x, y, WALK + .01), (x, y, WALK + 1.7), .03, 7, tint=RUST), rod(m, "steel", (x, y, WALK + 1.7), (x + .01, y, z), .021, 6, end="none", tint="silver")
        for v, e in ((WALK, .07), (z - .012, .07)):
            box(m, "rust", (x - e, y - e, v), (x + e, y + e, v + .012), bevel=0, tint=RUST)
        rod(m, "rust", (x - .09, y, WALK + 1.68), (x + .09, y, WALK + 1.68), .011, 5, tint=RUST)
    overhead(m, h, y - .2)
    with street(m, y + .215):
        band(m, "streaks", -h.half, h.half, DECK, .7, .9)
        for share in (-.86, -.52, -.18, .2, .47, .81):          # where its irons lie too near to the air
            stain(m, "rustrun", share * h.half + m.rnd(-.15, .15), z + m.rnd(.35, .6), m.rnd(.1, .2), m.rnd(.3, .55), .75)


def site(m, h, top=7.1, render="#efe8d6", tries=("#e59aa5", "#efcf5b", "#7fb7c9"), net="#ef7a2a", bay=(-4.25, 1.75), sign=("PRÓXIMAMENTE", "GRAN APERTURA: MAÑANA"), more=()):
    """Blocks between posts, a skin of render that has got as far as the money, three colours that were tried out on it, and the scaffold. 2,500 triangles."""
    with street(m, h.face):
        opened(m, h, sheet(-h.half, h.half, DECK - .04, top), h.front, tint="#b5b0a5", kind="block", age=.2)
        for x in (-h.half + .15, -.34 * h.half, .34 * h.half, h.half - .15):
            box(m, "form", (x - .15, -.018, DECK), (x + .15, 0, top - .28), bevel=.006, cut=1.2, hide="fb", tint=FORM)
        box(m, "form", (-h.half, -.03, top - .28), (h.half, .3, top), bevel=.01, cut=1.2, hide="tblrf", tint=FORM)
        skinned = torn(m, [(1.25, DECK + .05), (h.half - .05, DECK + .05), (h.half - .05, top - .4), (1.9, top - .5), (1.45, 5.6)], .22, .5)
        plate(m, "cement", skinned, .03, [[(a, b), (c, b), (c, d), (a, d)] for a, b, c, d in (u.hole(x, z) for x, z, u in h.front if x > 1.5)], y=-.045, back=False, tint=render)
        for k, paint in enumerate(tries):
            onwall(m, [(paint, field(m, .5, .62, 2.2 + .62 * k, 4.28))], 1., y=-.047)
        scaffold(m, h, tuple(np.linspace(*bay, 4)), -.9, (DECK + .08, 5.95, 7.75), .1, 8.75, .72,
                 sheets=[lambda m, h: netting(m, bay[0] - .05, bay[0] + 1.98, 4.05, 6.0, -.96, net),
                         lambda m, h: tarp(m, bay[0] + 2.1, bay[0] + 5.9, 8.79, -.955, net)])
        if sign:
            mid = (bay[0] + bay[1]) / 2 + .2
            board(m, mid, 6.9, 4.6, 1.2, *sign, "white", "#2d5f8f", "#f0cf52", y=-1.0, nails=True)          # before the braces, which would cross its words
            m.quads("ply", [[(mid + 2.3, -.987, 6.3), (mid - 2.3, -.987, 6.3), (mid - 2.3, -.987, 7.5), (mid + 2.3, -.987, 7.5)]])
        for what in more:
            what(m, h)


def tarp(m, x0, x1, z, y, tint, drop=.85, ties=5):
    """A tarpaulin lashed to a rail: it sags from tie to tie, and its folds open towards the hem. 150 triangles."""
    phase, net = m.rnd(0, 6), []
    for v in np.linspace(1, 0, 5):
        fall, row = 1 - v, []
        for u in np.linspace(0, 1, 18):
            fold = math.sin(u * 2 * math.pi * 3.3 + phase + .7 * fall)
            long = drop + .12 * math.sin(u * 5 + phase) - .3 * max(0, u - .8) / .2          # one corner is hitched up
            row.append((x0 + (x1 - x0) * u - .05 * fall * fold, y - .03 - (.015 + .085 * fall) * (1 + fold) / 2 - .05 * fall,
                        z - .09 * abs(math.sin(math.pi * u * (ties - 1))) * v - long * fall))
        net.append(row)
    net = np.array(net[::-1])
    m.grid("canvas", net, None, net[..., (0, 2)], tint=tint)
    for u in np.linspace(0, 1, ties):
        rod(m, "rope", (x0 + (x1 - x0) * u, y - .045, z - .07), (x0 + (x1 - x0) * u, y + .03, z + .03), .012, 3, end="none", tint="#d9c79c")


def netting(m, x0, x1, z0, z1, y, tint, loose=.25, stuff="net"):
    """A net against falling things, which has come loose below. 40 triangles."""
    xs, zs = np.linspace(x0, x1, 6), np.linspace(z0, z1, 5)
    phase = m.rnd(0, 6)
    net = np.array([[(x + .05 * math.sin(z * 3 + phase), y + .05 * math.sin(x * 4 + z * 2 + phase),
                      z + loose * (z1 - z) / (z1 - z0) * .5 * (1 + math.sin(x * 2.3 + phase))) for x in xs] for z in zs])
    uv = net[..., (0, 2)]
    m.grid(stuff, net, None, uv, tint=tint, vary=.05)


# on the roof --------------------------------------------------------------------------------------------------------------------------------

def unfinished(m, h, stubs=(-.95, 0., .95), rows_=(-6.3, -2.2, 2.2, 6.3), things=()):
    """A slab with steel standing out of it, where a third storey is to go as soon as the cousin sends the money. 900 triangles."""
    half, z, y0, y1 = h.half - .1, h.eave, h.rearface, h.back
    floor(m, "cement", [(-half, y0), (half, y0), (half, y1 - .15), (-half, y1 - .15)], z, cut=1.5, tint="#bdb8ac")
    box(m, "form", (-h.half, y1 - .15, z - .26), (h.half, y1 + .035, z), bevel=.01, cut=1.2, hide="klr", tint=FORM)          # the beam that the front ends in
    with rear(m, h.rearface):
        box(m, "form", (-h.half, -.02, z - .3), (h.half, .2, z + .06), bevel=.01, cut=1.2, hide="blr", tint=FORM)
    for y in rows_:
        for share in stubs:
            x, high = share * (half - .25), m.rnd(.12, .4) + .5 * (m.chance(.25))
            box(m, "form", (x - .17, y - .17, z), (x + .17, y + .17, z + high), bevel=.012, hide="b", tint=FORM)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    a = np.array([x + sx * .11, y + sy * .11, z + high - .01])
                    tip = np.array([m.rnd(-.12, .12), m.rnd(-.12, .12), m.rnd(.65, .95)])
                    tube(m, "rust", [a, a + tip * (.3, .3, .55), a + tip], .012, 3, tint=RUST)
            if m.chance(.7):
                box(m, "rust", (x - .125, y - .125, z + high + .18), (x + .125, y + .125, z + high + .192), bevel=0, tint=RUST)
    for tx, ty, draw in things:
        with m.at(tx, ty, z):
            draw(m)


def gallows(m, reach=1.5, high=2.55, hang=2.1, tub="#eaa3b1"):
    """A timber arm with a pulley, and a bathtub that has been on its way up since the spring. Its foot is at the origin, it points to +y. 520 triangles."""
    look = dict(bevel=.008, tint="#b08a5c")
    beam(m, "bare", (0, 0, 0), (0, 0, high), .13, .13, up=(0, 1, 0), **look), beam(m, "bare", (0, -1.5, high - .06), (0, reach, high - .06), .12, .16, **look)
    beam(m, "bare", (0, 0, high - .75), (0, .7, high - .12), .08, .08, **look)
    beam(m, "bare", (-.6, 0, .05), (.6, 0, .05), .12, .1, **look)
    beam(m, "bare", (0, -1.4, .05), (0, .2, .05), .12, .1, **look)
    for s in (-1, 1):
        beam(m, "bare", (s * .55, 0, .08), (0, 0, high * .6), .07, .07, **look)
    for k in range(3):
        box(m, "canvas", (-.24, -1.45 + .02 * k, .115 + .16 * k), (.24, -.95, .285 + .16 * k), bevel=.05, tint="#c9bb95")
    with m.at(0, reach - .15, high - .32, turn=90, tip=90):
        lathe(m, "steel", [(0, -.03), (.1, -.03), (.085, 0), (.1, .03), (0, .03)], seg=10, limit=30, tint="charcoal")
    low = high - hang
    rod(m, "rope", (0, reach - .06, high - .3), (0, reach - .06, low + .55), .013, 5, tint="#d9c79c")
    for a, b in ((-.52, -.2), (.52, -.2), (-.52, .2), (.52, .2)):
        rod(m, "rope", (0, reach - .06, low + .55), (a, reach - .06 + b, low), .01, 4, tint="#d9c79c")
    with m.at(0, reach - .06, low - .5, lean=7):
        bathtub(m, tub)


def bathtub(m, tint="#eaa3b1", inside="#f4efe6", seg=16):
    """A bathtub on four feet, in the pink of 1974. 300 triangles."""
    ring = lambda z, a, b: [(a * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), b * math.copysign(abs(math.sin(t)) ** .8, math.sin(t)), z) for t in np.linspace(0,
        2 * math.pi, seg + 1)]
    m.grid("gloss", [ring(.1, 0, 0), ring(.1, .48, .2), ring(.17, .6, .27), ring(.34, .69, .33), ring(.5, .73, .355)], None, None, tint=tint)
    m.grid("gloss", [ring(.5, .73, .355), ring(.52, .78, .4), ring(.545, .77, .39), ring(.54, .7, .33), ring(.3, .64, .28), ring(.17, .5, .2), ring(.165, 0, 0)], None,
           None, tint=inside)
    for a, b in ((-.42, -.18), (.42, -.18), (-.42, .18), (.42, .18)):
        lathe(m, "gloss", [(0, 0), (.045, .015), (.03, .07), (.055, .15), (0, .152)], a, b, 0, 6, limit=60, tint="gold")


# at the wall -------------------------------------------------------------------------------------------------------------------------------

def boarding(m, h, seams=7, tint="#7fb0c8", raw="#f3dcb0", new=5):
    """Sheets of ply in the developer's blue over the whole front of the shop that is to be, one of them new and not painted yet, with two holes to look
    through, one for children. In the frame of its wall."""
    xs = np.linspace(-h.half + .24, h.half - .24, seams + 1)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        lean = m.rnd(-.02, .02)
        box(m, "ply" if k == new else "paint", (a + .006, -.05 - abs(lean), WALK), (b - .006, -.02, WALK + 2.44 + lean), bevel=0, hide="f", cut=1.3, tint=raw if k == new else tint,
            vary=.05)
        if k % 2:
            beam(m, "bare", (a, -.065, WALK + .5), (a, -.065, WALK + 2.5), .07, .03, up=(0, -1, 0), bevel=0)
    for x, z, r in ((xs[2] + .55, WALK + 1.55, .075), (xs[2] + .85, WALK + .95, .075)):
        plate(m, "dark", circle(r, 10, x, z), .003, y=-.0745, back=False)
    beam(m, "bare", (xs[0], -.07, WALK + 2.3), (xs[-1], -.07, WALK + 2.3), .09, .035, up=(0, -1, 0), bevel=0)


def mixer(m, x, y=-.42, z=WALK, tint="#e8862e", turn=20.):
    """A cement mixer that somebody forgot to rinse. 300 triangles."""
    with m.at(x, y, z, turn=turn, size=.94):
        for s in (-1, 1):
            beam(m, "gloss", (s * .3, -.22, 0), (s * .3, 0, .68), .04, .04, up=(1, 0, 0), bevel=0, tint=tint)
            beam(m, "gloss", (s * .3, .24, .1), (s * .3, 0, .68), .04, .04, up=(1, 0, 0), bevel=0, tint=tint)
            with m.at(s * .36, .24, .13, turn=90, tip=90):
                lathe(m, "rubber", [(0, -.03), (.13, -.03), (.13, .03), (0, .03)], seg=10, limit=40, tint="black")
        beam(m, "steel", (-.34, 0, .68), (.34, 0, .68), .045, .045, bevel=0, tint="charcoal"), box(m, "gloss", (.33, -.15, .45), (.5, .15, .82), bevel=.02, tint=tint)
        with m.at(0, 0, .68, tip=42):
            lathe(m, "cement", [(0, -.34), (.16, -.34), (.31, -.16), (.31, .08), (.17, .4), (.185, .42), (.15, .42), (.27, .06), (0, .0)], seg=12, limit=40, tint="#b9b3a6")
            lathe(m, "gloss", [(.309, -.09), (.325, -.06), (.309, -.03)], seg=12, limit=50, tint=tint)


def barrow(m, x, y=-.34, z=WALK, tint="#3f7f5c", turn=78.):
    """A wheelbarrow that stands on its nose against the wall. 130 triangles."""
    with m.at(x, y, z, tip=turn):
        o, i = [(-.3, -.1), (.3, -.1), (.34, .6), (-.34, .6)], [(-.2, .05), (.2, .05), (.22, .45), (-.22, .45)]
        for k in range(4):
            a, b, c, d = o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]
            m.quads("gloss", [[(*a, .5), (*d, .25), (*c, .25), (*b, .5)], [(*b, .505), (*c, .255), (*d, .255), (*a, .505)],          # outside, inside and rim
                              [(*a, .5), (*b, .5), (*b, .505), (*a, .505)]], tint=tint)
        m.quads("gloss", [[(*p, .255) for p in i], [(*p, .25) for p in i[::-1]]], tint=tint)
        for s in (-1, 1):
            beam(m, "bare", (s * .1, -.45, .13), (s * .3, 1.0, .29), .04, .04, bevel=0)
            beam(m, "iron", (s * .24, .5, .24), (s * .24, .5, 0), .03, .03, up=(0, 1, 0), bevel=0, tint="black")
        with m.at(0, -.42, .13, turn=90, tip=90):
            lathe(m, "rubber", [(0, -.035), (.15, -.035), (.16, 0), (.15, .035), (0, .035)], seg=10, limit=40, tint="black")


def blocks_(m, x, y=-.3, z=WALK, wide=3, high=4, missing=2):
    """A stack of cement blocks, its top course begun. 12 triangles a block."""
    for k in range(high):
        for i in range(wide - (missing if k == high - 1 else 0)):
            box(m, "block", (x + .42 * (i - wide / 2) + .01, y - .2, z + .2 * k + .004), (x + .42 * (i + 1 - wide / 2) - .01, y + .2, z + .2 * (k + 1)), bevel=0,
                tint="#c3beb2", vary=.06)


def chute(m, x, z1=5.4, n=7, tint="#f0c23a"):
    """Buckets without bottoms, chained one into the other, for what is thrown down from upstairs. 24 triangles each. On a back wall."""
    long = (z1 - .75) / n
    for k in range(n):
        z = .72 + long * k
        out = -.34 - .03 * math.sin(k * 1.3)
        for way in (1, -1):
            lathe(m, "gloss", [(.19 - .004 * (way < 0), z), (.25, z + long + .12)][::way], x, out, 0, 10, tint=tint if way > 0 else "#8f7524")
        rod(m, "iron", (x - .26, out, z + .1), (x - .26, out, z + long + .1), .009, 4, tint="black")
    for s in (-1, 1):
        beam(m, "bare", (x + s * .3, .1, z1 + .12), (x + s * .3, -.6, z1 + .12), .08, .08, bevel=0)
    stain(m, "blot", x, .5, 1.6, 1.1, .7)


def deadline(m, x, z=1.75, w=.95, h=1.3, when=("MARZO 2016", "MAYO 2019", "JUNIO 2024", "PRONTO")):
    """The board that says when the work will be done, and has been put right three times. 700 triangles."""
    box(m, "smooth", (x - w / 2, -.1, z - h / 2), (x + w / 2, -.08, z + h / 2), bevel=0, hide="f", tint="white")
    for s in (-1, 1):
        beam(m, "bare", (x + s * (w / 2 - .06), -.07, z - h / 2 - .06), (x + s * (w / 2 - .06), -.07, z + h / 2 + .06), .05, .03, up=(0, -1, 0), bevel=0)
    onwall(m, [("#2d5f8f", fitted("FIN DE OBRA", "block", w * .84, .17, x, z + h * .36, .03))], 1., y=-.1)
    for k, text in enumerate(when):
        v, last = z + h * .16 - .215 * k, k == len(when) - 1
        onwall(m, [("#b23a2e" if last else "#3b3a3f", fitted(text, "marker", w * .8, .15, x, v, .08))], 1., y=-.1)
        if not last:
            beam(m, "gloss", (x - w * .42, -.108, v + m.rnd(-.02, .02)), (x + w * .42, -.108, v + m.rnd(-.02, .02)), .022, .004, up=(0, -1, 0), bevel=0, end="none", tint="#b23a2e")


def lunch(m):
    """Where the two of them have been having lunch since 2013: a parasol, two chairs, an ice chest. 900 triangles."""
    umbrella(m, 0, 0, 0, 1.35, 2.15, "round", ("#d9483b", "#f3ead2"), lean=6., plain=True)
    for x, turn in ((-.85, 70.), (.8, -75.)):
        prop(m, "chair_white", x, -.15, 0, turn, light=True)
    prop(m, "chest", .05, .62, .006, 8, light=True)
