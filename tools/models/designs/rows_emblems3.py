"""What hangs over the doors of the rows, continued: a throne for a shop that sold chairs, a cigar as long as a boat, a record, and the smaller things that go with them.

In the frame of a front: x along, z up, out to -y. On a roof, which has the world's frame, turn them by 180.
"""
import math

import numpy as np

from shop.colour import shade
from shop.solids import beam, box, lathe, plate, rod, sweep, tube

from .rows_goods import crate
from .rows_signs import onwall, words


# a seat for a king ------------------------------------------------------------------------------------------------------------------------------------

def armchair(m, x, y, z, w=2., deep=1.6, high=2.3, tint="#a8493f", wood="#b99a4f", seats=1, turn=0., crown=False, stuff="canvas"):
    """An armchair with rolled arms and a back that swells, or with more seats a sofa. Its back is at y, it looks out to -y. 400 triangles."""
    k, half, dark = high / 2.3, w / 2, shade(tint, .8)
    arm, seat = .36 * k, .86 * k
    with m.at(x, y, z, turn=turn):
        box(m, stuff, (arm * .5 - half, .06 * k - deep, .25 * k), (half - arm * .5, -.012, seat - .16 * k), bevel=.04 * k, tint=dark)
        step = (w - 2 * arm) / seats
        for i in range(seats):
            a = arm - half + step * i
            box(m, stuff, (a + .01, -deep, seat - .24 * k), (a + step - .01, -.3 * k, seat + .04 * k), bevel=.08 * k, tint=tint, vary=.04)
            for p, q in ((.25, .55), (.5, .55), (.75, .55), (.37, .8), (.63, .8)):
                with m.at(a + step * p, -.33 * k, seat + (high - seat) * q * .9, tip=90):
                    lathe(m, stuff, [(.05 * k, 0), (0, .035 * k)], seg=6, tint=dark)
        e, low = half - arm * .55, high * .82
        bow = [(e * math.cos(a), low + (high - low) * math.sin(a) ** 1.4) for a in np.linspace(.0, math.pi, 11)]
        plate(m, stuff, [(-e, seat * .7), (e, seat * .7), *bow], .3 * k, y=-.33 * k, tint=tint)
        sweep(m, "gloss", [(-.035 * k, -.01 * k), (.035 * k, -.01 * k), (.035 * k, .37 * k), (-.035 * k, .37 * k)], [(a, 0, b) for a, b in bow], up=(0, -1, 0), caps="all",
              limit=50, tint=wood)
        for s in (-1, 1):
            a = s * (half - arm * .5)
            box(m, stuff, (a - arm * .36, .03 * k - deep, .24 * k), (a + arm * .36, 0, high * .52), bevel=.03 * k, hide="t", tint=tint)
            with m.at(a, 0, high * .53, tip=90):
                lathe(m, stuff, [(0, 0), (arm * .5, 0), (arm * .5, deep)], seg=10, limit=50, tint=tint)
                lathe(m, "gloss", [(arm * .5, deep), (arm * .42, deep + .03 * k), (0, deep + .03 * k)], seg=10, limit=50, tint=wood)
            for b in (-.14 * k, .18 * k - deep):
                lathe(m, "gloss", [(.05 * k, 0), (.1 * k, .08 * k), (.055 * k, .15 * k), (.1 * k, .26 * k)], a, b, 0, 8, tint=wood)
        if crown:
            _crown(m, 0, -.3 * k, high - .05 * k, .62 * k, wood)


def _crown(m, x, y, z, w, tint):
    """A crown sawn out of sheet iron, a ball on each point."""
    tips = [(-.5, .62), (-.27, .8), (0, .95), (.27, .8), (.5, .62)]
    line = [(-.42, 0), (.42, 0)]
    for (a, high), dip in zip(tips[::-1], (.28, .3, .3, .28, None)):
        line += [(a, high)] + ([(a - .13, dip)] if dip else [])
    plate(m, "gloss", np.array(line) * w + (x, z), .05, y=y, tint=tint)
    for a, high in tips:
        lathe(m, "gloss", [(0, -.05 * w), (.06 * w, 0), (0, .07 * w)], x + a * w, y + .025, z + high * w + .02, 7, tint="red")


def mattress(m, x, y=-.1, z=0., w=.9, high=1.85, lean=0., tint="#d9d2c0", stripe="#8aa0b5"):
    """A mattress that leans against a wall, striped as they all were. 60 triangles."""
    with m.at(x, y, z, tip=7, lean=lean):
        box(m, "canvas", (-w / 2, -.17, 0), (w / 2, 0, high), bevel=.045, tint=tint)
        m.quads("canvas", [[(a, -.173, .05), (a + .05, -.173, .05), (a + .05, -.173, high - .05), (a, -.173, high - .05)] for a in np.arange(.08 - w / 2, w / 2 - .1, .13)],
                tint=stripe)


# smoke ----------------------------------------------------------------------------------------------------------------------------------------------------

def cigar(m, x, z, long=4.2, r=.23, rise=3., out=.42, leaf="#a5693c", label="#a8292e", high=1.5):
    """A cigar as long as a boat that lies across a front on three irons, from x to the right: its band, its ash, the glow between, a curl of iron for its
    smoke. 560 triangles."""
    with m.at(x, -out, z, turn=90, tip=90 - rise):
        cuts = np.linspace(.18, long * .86, 9)
        lathe(m, "paint", [(0, -.02), (r * .6, .0), (r * .92, .08), (r, .18)], seg=14, tint=leaf)
        for k, (a, b) in enumerate(zip(cuts, cuts[1:])):
            lathe(m, "paint", [(r, a), (r * 1.012, (a + b) / 2), (r, b)], seg=14, limit=60, tint=shade(leaf, 1.1 if k % 2 else .92))
        a, b = long * .86, long
        lathe(m, "lamp", [(r * 1.01, a), (r * 1.01, a + .06)], seg=14, tint="#ff7a2a")
        lathe(m, "cement", [(r * .99, a + .06), (r * .95, b - .08), (r * .7, b - .01), (0, b)], seg=14, limit=50, tint="#b9b4ab")
        for p, q, e, paint in ((.86, 1.34, .008, label), (.82, .88, .014, "gold"), (1.32, 1.38, .014, "gold")):
            lathe(m, "gloss", [(r + e, p), (r + e, q)], seg=14, tint=paint)
    c, s = math.cos(math.radians(rise)), math.sin(math.radians(rise))
    for t in (.14, .5, .8):
        a, b = x + long * t * c, z + long * t * s - r - .02
        beam(m, "iron", (a, 0, b), (a, -out - r * .7, b), .05, .035, bevel=0, tint="black"), beam(m, "iron", (a, 0, b - .5), (a, -out, b - .01), .035, .035, bevel=0, tint="black")
        box(m, "iron", (a - .05, -.02, b - .58), (a + .05, 0, b + .08), bevel=0, hide="f", tint="black")
    t, tip = np.linspace(0, 1, 24), np.array([x + (long + .0) * c, -out, z + long * s])
    tube(m, "gloss", [tip + ((.05 + .2 * k) * math.sin(k * 12) + .25 * k, (.04 + .1 * k) * (math.cos(k * 12) - 1), high * k) for k in t], .04 - .026 * t, 5, tint="white")


def leaves(m, x, y, z, n=5, long=.62, tint="#8a5a2e"):
    """A hand of tobacco hung up by its stalks to dry. 12 triangles a leaf."""
    for k in range(n):
        a, w, l = 2 * math.pi * k / n + m.rnd(-.3, .3), long * m.rnd(.15, .21), long * m.rnd(.85, 1.1)
        c, s, tone = math.cos(a), math.sin(a), shade(tint, m.rnd(.75, 1.2))
        net = np.array([[(x + c * o - s * w * v, y + s * o + c * w * v, z - l * t) for v in (-1, 0, 1)] for t, w, o in ((0, .01, .01), (.4, w, .05), (.75, w * .75, .1),
            (1, .01, .07))])
        m.grid("canvas", net, None, net[..., (0, 2)], tint=tone)          # canvas shows from both sides


# music ------------------------------------------------------------------------------------------------------------------------------------------------------

def record(m, x, z, r=1., y=0., text="ONDA", label="coral", ink="cream", sides=(90, -90), seg=34, rim=None):
    """A record as tall as a man, its grooves in rings that catch the light by turns, a label on both sides. 500 triangles a side."""
    rings = (1, .985, .9, .8, .72, .6, .5, .4, .345)
    for k, tip in enumerate(sides):
        with m.at(x, y, z, tip=tip):
            for j, (a, b) in enumerate(zip(rings, rings[1:])):
                lathe(m, "gloss", [(r * a, .03 if j else .0), (r * b, .03)], seg=seg, tint=("#2c2e35", "#121317")[j % 2])
            lathe(m, "gloss", [(r * .355, .034), (0, .034)], seg=seg // 2, tint=label), lathe(m, "gloss", [(r * .05, .037), (0, .037)], seg=8, tint="black")
    onwall(m, [(ink, words(text, "retro", r * .15, x, z + r * .17) + words("45 RPM", "block", r * .07, x, z - r * .18))], 1., y=y - .036)
    if rim:          # a ring of neon round its edge, to be seen from the sea
        turn = np.linspace(0, 2 * math.pi, seg + 1)
        tube(m, "neon", [(x + (r + .05) * math.sin(a), y, z + (r + .05) * math.cos(a)) for a in turn], .026, 5, end="none", tint=rim)


def sleeves(m, x, y=-.3, z=.1, n=9, high=.5, tints=("coral", "teal", "mustard", "navy", "cream", "plum", "black", "lime", "red")):
    """A crate of records on a stand, which one goes through with two fingers. 190 triangles."""
    for s in (-1, 1):
        beam(m, "bare", (x + s * .19, y + .12, z), (x + s * .19, y - .1, z + high), .04, .05, bevel=0)
        beam(m, "bare", (x + s * .19, y - .1, z), (x + s * .19, y + .12, z + high), .032, .05, bevel=0)
    crate(m, x, y, z + high, .42, .44, .22)
    for k in range(n):
        b, low, tone = y + .17 - .042 * k, z + high + .03, m.pick(tints)
        q = [(x - .157, b, low), (x + .157, b, low), (x + .157, b + .07, low + .31), (x - .157, b + .07, low + .31)]
        o = [(p, d + .004, v) for p, d, v in q]          # the far side of the cardboard, and its edges
        m.quads("gloss", [q], tint=tone, vary=.05), m.quads("gloss", [o[::-1], *([q[i], o[i], o[j], q[j]] for i, j in ((1, 2), (2, 3), (3, 0)))], tint=tone)
    with m.at(x, b - .002 + .035, low + .155, tip=90 - 13):
        lathe(m, "gloss", [(.09, .004), (0, .004)], seg=10, tint=m.pick(("white", "yellow", "orange")))


def loudhorn(m, x, z, out=.25, r=.24, tilt=12., turn=0., tint="silver"):
    """A horn that lets the whole street hear. 160 triangles."""
    beam(m, "steel", (x, 0, z), (x, -out, z), .04, .04, bevel=0, tint="charcoal")
    with m.at(x, -out + .05, z, turn=turn, tip=90 + tilt):
        bell = [(.05, 0), (.06, .12), (.11, .24), (r, .36)]
        lathe(m, "gloss", bell, seg=12, limit=60, tint=tint)
        lathe(m, "gloss", [(r, .36), (r - .012, .36)], seg=12, tint=tint)
        lathe(m, "gloss", [(a - .012, b) for a, b in bell][::-1], seg=12, limit=60, tint=shade(tint, .6))
        lathe(m, "gloss", [(0, 0), (.05, 0)], seg=12, tint=tint), lathe(m, "dark", [(.05, .004), (0, .004)], seg=12)


# from the sea, the surgery and the yard ------------------------------------------------------------------------------------------------------------------

def squid(m, x, z, size=1.1, y=-.16, tint="#a83f3a", eye="#f2e6c4"):
    """A squid of painted bronze that climbs a wall: a pointed mantle with its two fins, eyes, and six arms that curl. 440 triangles."""
    s = size
    with m.at(x, y, z):
        lathe(m, "gloss", [(0, -.06 * s), (.07 * s, -.04 * s), (.1 * s, .02 * s), (.085 * s, .07 * s), (.14 * s, .1 * s), (.17 * s, .24 * s), (.135 * s, .44 * s),
                           (.05 * s, .62 * s), (0, .68 * s)], seg=10, limit=50, tint=tint)
        plate(m, "gloss", np.array([(0, .68), (-.27, .5), (-.24, .42), (-.1, .36), (.1, .36), (.24, .42), (.27, .5)]) * s, .03, y=.02, tint=shade(tint, .85))
        for way in (-1, 1):
            with m.at(way * .09 * s, -.03 * s, .02 * s, turn=way * 40, tip=90):
                lathe(m, "gloss", [(.045 * s, 0), (.03 * s, .04 * s), (0, .05 * s)], seg=7, limit=60, tint=eye)
                lathe(m, "gloss", [(.02 * s, .046 * s), (0, .06 * s)], seg=5, tint="black")
        t = np.linspace(0, 1, 6)
        for k in range(6):
            a, long, wave = (k - 2.5) / 2.5, .62 - .12 * (k % 2), m.rnd(0, 6)
            spots = np.stack([s * (a * (.06 + .3 * t ** .8) + .07 * t * np.sin(t * 6 + wave)), -s * (.02 + .07 * np.sin(t * 3 + wave) ** 2),
                              s * (-.03 - long * t * (1 - .3 * abs(a)) + .16 * abs(a) * t ** 3)], -1)
            tube(m, "gloss", spots, s * (.036 - .028 * t), 4, tint=shade(tint, .9 + .2 * (k % 2)))


def tooth(m, x, y, z, size=1.5, tint="#f6f2e6", root="#e8dcb9", cusp="gold"):
    """A molar as tall as a child, its roots on a shelf, one cusp of gold. It stands on z. 420 triangles."""
    s, seg = size, 16
    with m.at(x, y, z):
        rows_ = ((.43, .01), (.38, .2), (.46, .26), (.6, .31), (.78, .335), (.92, .31), (1., .26), (1.01, .17), (.95, 0.))
        net = [[((r * (1 + .1 * math.cos(4 * a)) * math.cos(a + math.pi / 4)) * s, (r * (1 + .1 * math.cos(4 * a)) * math.sin(a + math.pi / 4)) * s,
                 (v + (.05 * math.cos(4 * a) if .1 < r < .3 and v > .9 else 0)) * s)
                for a in np.linspace(0, 2 * math.pi, seg + 1)] for v, r in rows_]
        m.grid("gloss", net, None, None, tint=tint)
        for a, b in ((-.12, -.1), (.13, -.09), (.0, .13)):
            tube(m, "gloss", np.array([(a * .9, b * .9, .5), (a * 1.25, b * 1.25, .3), (a * 1.35, b * 1.35, .13), (a * 1.1, b * 1.1, 0)]) * s,
                 np.array((.13, .1, .07, .03)) * s, 8, tint=root)
        c = .14 * s
        lathe(m, "gloss", [(.1 * s, 0), (.1 * s, .1 * s), (.055 * s, .145 * s), (0, .16 * s)], -c, -c, .93 * s, 9, limit=60, tint=cusp)


ROOSTER = ((.52, .62), (.42, .56), (.4, .46), (.36, .32), (.2, .16), (.08, .1), (.06, -.05), (0, -.05), (-.02, .1), (-.16, .2), (-.42, .26), (-.58, .48), (-.43, .48),
           (-.54, .72), (-.36, .62), (-.34, .88),
           (-.12, .48), (.1, .48), (.2, .64), (.22, .8), (.28, .72), (.33, .86), (.37, .74), (.43, .79), (.44, .68))


def vane(m, x, y, z, size=1., turn=25., tint="#2c2a2b"):
    """A cock that shows the wind, over the four letters that say where it comes from. 260 triangles."""
    s = size
    rod(m, "iron", (x, y, z), (x, y, z + .75 * s), .022, 6, tint=tint), lathe(m, "gloss", [(0, 0), (.06 * s, .05 * s), (0, .1 * s)], x, y, z + .2 * s, 8, limit=60, tint="gold")
    for a, b in ((.34, 0), (0, .34)):
        rod(m, "iron", (x - a * s, y - b * s, z + .4 * s), (x + a * s, y + b * s, z + .4 * s), .012, 4, tint=tint)
    with m.at(x, y, z + .78 * s, turn=turn):
        plate(m, "iron", np.array(ROOSTER[::-1]) * s, .025, y=-.012, tint=tint), beam(m, "iron", (-.6 * s, 0, -.04 * s), (.62 * s, 0, -.04 * s), .02, .03, bevel=0, tint=tint)
        plate(m, "iron", np.array([(.58, -.14), (.82, -.04), (.58, .06)]) * s, .02, y=-.01, tint=tint)
