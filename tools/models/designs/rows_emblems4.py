"""What stands over the doors of the rows, the last of them: a planet, a top as tall as a man, a boot for a giant, and the things that the cafeteria, the
dance hall and the shoe mender have before their doors and behind their houses.

In the frame of a front: x along, z up, out to -y. On a roof, which has the world's frame, turn them by 180.
"""
import math

import numpy as np

from parts import gardens
from shop.colour import shade
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from .rows_house import WALK
from .rows_signs import field, onwall, words
from .rows_wear import fallen


# from space --------------------------------------------------------------------------------------------------------------------------------

def planet(m, x, y, z, r=.6, tint="#e2733b", belt="#f4cf9a", ring="#f3ead2", moon="#2a9c94", foot=7.):
    """A planet with its ring, a line of light round that, and a moon on a wire, on a pole from foot. 690 triangles."""
    rod(m, "steel", (x, y, foot), (x, y, z - r * .9), .055, 8, tint="silver")
    with m.at(x, y, z, tip=16, lean=-20):
        t = np.linspace(-math.pi / 2, math.pi / 2, 9)
        for a, b, paint in ((0, 3, tint), (3, 4, belt), (4, 6, tint), (6, 7, belt), (7, 8, shade(tint, .8))):
            lathe(m, "gloss", [(r * math.cos(v), r * math.sin(v)) for v in t[a:b + 1]], seg=16, limit=80, tint=paint)
        lathe(m, "gloss", [(1.36 * r, -.02), (1.86 * r, -.02), (1.86 * r, .02), (1.36 * r, .02), (1.36 * r, -.02)], seg=26, limit=30, tint=ring)
        tube(m, "led", [(1.9 * r * math.cos(a), 1.9 * r * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 27)], .02, 4, end="none", tint="#ffb04a")
        for a in (40, 130, 220, 310):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            rod(m, "steel", (c * r * .96, s * r * .96, 0), (c * r * 1.4, s * r * 1.4, 0), .014, 4, tint="silver")
        rod(m, "steel", (0, 0, r * .9), (.9 * r, 0, r * 1.5), .012, 4, tint="silver")
        lathe(m, "gloss", [(0, -.24 * r), (.17 * r, -.17 * r), (.24 * r, 0), (.17 * r, .17 * r), (0, .24 * r)], .98 * r, 0, r * 1.56, 9, limit=80, tint=moon)


def starburst(m, x, z, r=.7, paints=("gold", "#e2733b", "#2a9c94"), n=14, y=0., face=True):
    """A star of rods with balls at their ends, as they hung in every kitchen of 1960. 300 triangles."""
    with m.at(x, y, z):
        for k in range(n):
            a, long = 2 * math.pi * k / n, r * (1 if k % 2 == 0 else .62)
            c, s = math.cos(a), math.sin(a)
            beam(m, "gloss", (c * r * .2, -.05, s * r * .2), (c * long, -.05, s * long), .022, .022, bevel=0, end="none", tint=paints[0])
            if k % 2 == 0:
                lathe(m, "gloss", [(0, -.06 * r), (.065 * r, 0), (0, .06 * r)], c * long, -.05, s * long, 6, limit=80, tint=paints[1 + k // 2 % 2])
        if face:
            plate(m, "gloss", circle(r * .27, 14), .07, y=-.075, back=False, tint=paints[1]), plate(m, "gloss", circle(r * .17, 12), .02, y=-.092, back=False, tint="cream")


def cosmos(y, z, w=4.4, high=2.7, rows=(("COMIDA", .31, .9), ("DE OTRO", .31, .44), ("PLANETA", .31, -.02)), ground="#24536b", sun="#f0c341",
           paints=("#e2733b", "#7fc4b4", "#f3e3c4"), left=.98):
    """A painted corner of the sky on the end of a row: the sun in the lower corner towards the back, three planets on their ways round it, and what the kitchen
    promises. rows: (words, height, z from the middle). 1,100 triangles."""
    def draw(m, h):
        x = h.way * y
        foot, side = np.array([x - w / 2 + .12, z - high / 2 + .12]), np.linspace(0, math.pi / 2, 13)
        arc = lambda r, turn=side: foot + r * np.column_stack([np.cos(turn), np.sin(turn)])
        layers = [(ground, field(m, w, high, x, z)), (sun, [[np.concatenate([[foot], arc(.62)])]])]
        layers += [(shade(sun, .8), [[np.array([*arc(.7, [a, a + .07]), *arc(.92 if k % 2 else .82, [a + .05, a + .02])])] for k, a in enumerate(np.linspace(.03, 1.46, 9))])]
        for r, turn, size, tone in zip((1.3, 1.78, 2.28), (1.12, .32, .8), (.15, .25, .18), paints):
            layers.append(("cream", [[np.concatenate([arc(r + .012), arc(r - .012)[::-1]])]]))
            layers.append((tone, [[np.array(circle(size, 16, *arc(r, [turn])[0]))]]))
        at = arc(1.78, [.32])[0]          # the middle one has a belt
        belt = lambda a, b: np.array([(at[0] + a * math.cos(t) - b * .35 * math.sin(t), at[1] + b * math.sin(t) + a * .3 * math.cos(t)) for t in np.linspace(0, 2 * math.pi,
                                                                                                                                                             21)[:-1]])
        layers.append(("cream", [[belt(.46, .1), belt(.37, .055)[::-1]]]))
        onwall(m, layers + [("#f6ead0", words(text, "retro", size, x + w * .24, z + dz)) for text, size, dz in rows], left)
        fallen(m, x - w / 2, x + w / 2, z - high / 2, z + high / 2, .3, y=-.006)
    return draw


def rocket(m, x, y=-.42, z=WALK, text="1 PESO", tint="#c8372f", fin="#2a9c94", turn=0.):
    """A rocket for small astronauts, a coin a minute, out of order since the moon landing. 420 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-.42, -.24, 0), (.42, .24, .3), bevel=.02, hide="b", tint="white"), box(m, "chrome", (-.44, -.26, 0), (.44, .26, .06), bevel=.01, hide="b")
        onwall(m, [("navy", words(text, "block", .13, 0, .18))], 1., y=-.24)
        beam(m, "steel", (0, 0, .3), (0, 0, .58), .12, .12, up=(0, 1, 0), bevel=0, end="none", tint="silver")
        with m.at(-.62, 0, .62, turn=90, tip=78):
            lathe(m, "gloss", [(0, 0), (.1, .0), (.13, .1)], seg=12, limit=40, tint="silver")
            lathe(m, "gloss", [(.13, .1), (.2, .34), (.21, .62), (.17, .95)], seg=12, limit=60, tint="white")
            lathe(m, "gloss", [(.17, .95), (.1, 1.2), (.03, 1.36), (0, 1.4)], seg=12, limit=60, tint=tint)
            lathe(m, "gloss", [(.212, .6), (.215, .64), (.209, .68)], seg=12, limit=60, tint=tint)
            for a in (0, 120, 240):
                with m.at(turn=a):
                    plate(m, "gloss", [(.1, -.08), (.38, -.12), (.36, .06), (.17, .34)], .025, y=-.012, tint=fin)
        box(m, "canvas", (-.16, -.1, .78), (.12, .1, .9), bevel=.03, hide="b", tint=tint), beam(m, "chrome", (.16, -.13, .98), (.16, .13, .98), .025, .025, bevel=0)


def stool(m, x, y, z=WALK, tint="#e2733b", high=.74):
    """A stool on one leg, its seat worn by three generations of the same family. 130 triangles."""
    lathe(m, "chrome", [(.19, 0), (.18, .03), (.05, .06), (.032, .1), (.032, high - .08), (.15, high - .06), (.17, high - .05), (.17, high)], x, y, z, 10, limit=40)
    lathe(m, "gloss", [(.15, high - .012), (.172, high - .004), (.185, high + .03), (.17, high + .07), (0, high + .085)], x, y, z, 10, limit=60, tint=tint)


def bar(m, x0, x1, y, deep=.5, high=1.05, front="#2a9c94", top="white", z=0., ribs=True):
    """A counter: ribbed tin below, a slab with a rim of steel on it. 20 triangles and 10 a rib."""
    box(m, "gloss", (x0, y, z), (x1, y + deep, z + high), bevel=0, cut=2., hide="tb", tint=front)
    box(m, "marble", (x0 - .03, y - .12, z + high), (x1 + .03, y + deep + .04, z + high + .05), bevel=.01, cut=1.5, tint=top)
    beam(m, "chrome", (x0 - .03, y - .125, z + high + .022), (x1 + .03, y - .125, z + high + .022), .02, .06, bevel=0, end="none")
    box(m, "chrome", (x0, y - .01, z), (x1, y, z + .14), bevel=0, hide="fb")
    for a in np.arange(x0 + .1, x1, .2) if ribs else ():
        box(m, "gloss", (a, y - .02, z + .16), (a + .07, y, z + high - .03), bevel=0, hide="ftb", tint=shade(front, 1.2))


def espresso(m, x, y, z, w=.8):
    """A coffee machine with an eagle's worth of chrome. 150 triangles."""
    box(m, "chrome", (x - w / 2, y - .2, z + .06), (x + w / 2, y + .2, z + .4), bevel=.03, hide="b")
    box(m, "gloss", (x - w / 2 + .05, y - .26, z), (x + w / 2 - .05, y + .18, z + .05), bevel=0, hide="b", tint="black")
    box(m, "gloss", (x - w * .46, y - .215, z + .29), (x + w * .46, y - .2, z + .38), bevel=0, hide="f", tint="red")
    lathe(m, "chrome", [(.15, .4), (.15, .5), (.1, .6), (.02, .66), (.03, .74), (0, .77)], x, y, z, 10, limit=40)
    for s in (-.26, 0, .26):
        box(m, "chrome", (x + s * w - .035, y - .27, z + .2), (x + s * w + .035, y - .2, z + .27), bevel=0)
        beam(m, "gloss", (x + s * w, y - .27, z + .22), (x + s * w, y - .42, z + .2), .025, .025, bevel=0, tint="black")


# from the dance floor ------------------------------------------------------------------------------------------------------------------------

def spinner(m, x, y, z, high=1.45, tip=9., lean=-12., paints=("#d8392f", "#f2c53d", "#2f6fb0", "#f4efe0")):
    """A wooden top that stands on its point and has just begun to sway, its cord round its foot. 420 triangles."""
    s = high / 1.45
    with m.at(x, y, z, tip=tip, lean=lean, size=s):
        lathe(m, "chrome", [(0, 0), (.022, .03), (.03, .15), (.05, .17)], seg=8, limit=60)
        edge = [(.05, .17), (.16, .3), (.3, .5), (.42, .7), (.51, .9), (.53, 1.02), (.47, 1.15), (.32, 1.25), (.15, 1.3)]
        for k, (a, b) in enumerate(zip(edge, edge[1:])):
            lathe(m, "gloss", [a, b], seg=18, tint=("#b98a4f", "#b98a4f", *paints, paints[0], paints[1])[k])
        lathe(m, "gloss", [(.15, 1.3), (.06, 1.33), (.06, 1.4), (.09, 1.43), (.06, 1.48), (0, 1.49)], seg=9, limit=50, tint=paints[2])
        t = np.linspace(0, 1, 26)
        turns = [((.09 + .19 * k) * math.cos(k * 20), (.09 + .19 * k) * math.sin(k * 20), .22 + .22 * k) for k in t]
        tube(m, "rope", turns, .018, 4, tint="#e6dcc2")


def conga(m, x, y=-.36, z=WALK, high=.74, r=.17, tint="#8f3b2a"):
    """A drum that one plays with the hands. 130 triangles."""
    lathe(m, "varnish", [(r * .72, 0), (r * .86, high * .35), (r * 1.1, high * .62), (r, high * .96)], x, y, z, 12, limit=60, tint=tint)
    lathe(m, "chrome", [(r * 1.05, high * .9), (r * 1.05, high * .97), (r * .95, high * .985)], x, y, z, 12, limit=40)
    lathe(m, "canvas", [(r * .95, high * .985), (0, high)], x, y, z, 12, tint="#efe4c8")


def maracas(m, x, z, size=1., r=.95, ground="#2f3a6b", rim="#f2c53d", paints=(("#d8392f", "#f4efe0", "#f2c53d"), ("#2f9a8c", "#f2c53d", "#f4efe0"))):
    """Two rattles of sheet iron crossed on a disc, as they hang on either side of a dance hall's door. 820 triangles."""
    egg = [(0, 0), (.05, 0), (.14, .09), (.23, .22), (.275, .36), (.27, .49), (.2, .62), (.1, .69), (0, .71)]
    with m.at(x, 0, z, size=size):
        plate(m, "gloss", circle(r + .06, 28), .03, y=-.03, back=False, tint=rim), plate(m, "gloss", circle(r, 28), .02, y=-.05, back=False, tint=ground)
        for s, (main, belt, spots) in zip((-1, 1), paints):
            with m.at(0, -.35 - .06 * s, -.55, lean=s * 33, size=1.2), m.at(0, 0, .42):          # they cross low on their sticks
                lathe(m, "varnish", [(0, -.74), (.05, -.73), (.055, -.66), (.034, -.6), (.038, 0)], seg=7, limit=50, tint="#c99a5b")
                for a, b, paint in ((0, 4, main), (4, 5, belt), (5, 8, main)):
                    lathe(m, "gloss", egg[a:b + 1], seg=14, limit=70, tint=paint)
                for k in range(5):          # dots on its belt, which is what one sees turning when it is shaken
                    with m.at(turn=k * 72 + 20):
                        plate(m, "gloss", circle(.045, 7, 0, .425), .01, y=-.279, back=False, tint=spots)
        beam(m, "iron", (0, 0, -.55), (0, -.38, -.55), .035, .035, bevel=0, tint="black")


def planted(m, x, z, tint="#7d4a29", flowers="geranium", turn=0., size=.3, y=-.13):
    """A boot past mending on a window sill, with something in flower in it. 370 triangles."""
    boot(m, x, y, z, size, tint, shade(tint, .75), turn=turn, seg=8, laces=False)
    gardens.tuft(m, flowers, [(x, y, z + size * 1.03)], .42, 4, .5, heads=True)


def guitar(m, x, z, size=1., tint="#b9743a", edge="#3b2217", lean=0., y=-.01):
    """A guitar on a nail, its strings to the street. 90 triangles."""
    side = [(.06, 0), (.15, .05), (.185, .14), (.17, .25), (.118, .34), (.13, .43), (.1, .53), (.04, .56)]
    with m.at(x, y, z, lean=lean, size=size):
        plate(m, "varnish", [(a, b) for a, b in side] + [(-a, b) for a, b in side[::-1]], .085, y=-.085, tint=tint)
        beam(m, "varnish", (0, -.1, .4), (0, -.1, .93), .05, .03, up=(0, -1, 0), bevel=0, tint=edge), box(m, "varnish", (-.036, -.1, .93), (.036, -.07, 1.06), bevel=0, tint=edge)
        box(m, "varnish", (-.08, -.097, .12), (.08, -.084, .145), bevel=0, hide="f", tint=edge)
        with m.at(0, -.0875, .36, tip=90):
            lathe(m, "dark", [(.045, 0), (0, 0)], seg=9)


def guitarcase(m, x, y=-.14, z=WALK, tint="#2a2a2e", lean=6., size=1.):
    """A case that leans on a wall while its owner has one more. 60 triangles."""
    half = [(.0, 0), (.15, .02), (.2, .14), (.19, .28), (.13, .4), (.15, .52), (.13, .62), (.06, .68), (.055, 1.0), (.08, 1.05), (.07, 1.18), (0, 1.2)]
    with m.at(x, y, z, tip=-8, lean=lean, size=size):
        plate(m, "gloss", half + [(-a, b) for a, b in half[-2:0:-1]], .11, y=-.11, back=False, tint=tint)
        for b in (.2, .52):
            box(m, "brass", (.13, -.1, b), (.2, -.05, b + .05), bevel=0)


def piano(m, x, y=-.01, z=-.02, w=1.42, tint="#5a3a28"):
    """An upright piano that has been put out into the yard, where a fern plays it now. 170 triangles."""
    a, b = x - w / 2, x + w / 2
    box(m, "varnish", (a, y - .3, z), (b, y, z + 1.18), bevel=.012, hide="bf", tint=tint)
    box(m, "varnish", (a - .03, y - .33, z + 1.18), (b + .03, y + .0, z + 1.22), bevel=.01, tint=shade(tint, 1.15))
    box(m, "varnish", (a, y - .5, z + .58), (b, y - .28, z + .68), bevel=.01, tint=tint)
    m.quads("gloss", [[(a + .06, y - .49, z + .684), (b - .06, y - .49, z + .684), (b - .06, y - .33, z + .684), (a + .06, y - .33, z + .684)]], tint="#e9e0c6")
    for k in range(24):
        if k % 7 not in (2, 6):
            c = a + .09 + (w - .18) * (k + .5) / 24
            box(m, "gloss", (c - .012, y - .42, z + .684), (c + .012, y - .33, z + .7), bevel=0, hide="bf", tint="black")
    # its front has gone for firewood
    m.quads("dark", [[(a + .1, y - .304, z + .74), (b - .1, y - .304, z + .74), (b - .1, y - .304, z + 1.1), (a + .1, y - .304, z + 1.1)]])
    for c in np.linspace(a + .16, b - .16, 15):
        box(m, "bare", (c - .01, y - .325, z + .76), (c + .01, y - .304, z + 1.06), bevel=0, hide="f")
    for c in (a + .05, b - .05):
        beam(m, "varnish", (c, y - .46, z), (c, y - .46, z + .58), .07, .07, up=(0, 1, 0), bevel=0, tint=tint)


# from the last -------------------------------------------------------------------------------------------------------------------------------

BOOT = ((0, .14, .43, .15), (.05, .15, .44, .155), (.14, .15, .42, .155), (.22, .13, .38, .15), (.3, .07, .3, .14), (.38, .01, .22, .13), (.5, -.025, .17, .125),
        (.66, -.03, .17, .13), (.9, -.03, .2, .15), (1., -.03, .21, .155))


def boot(m, x, y, z, size=1., tint="#7d4a29", cuff="#8aa083", sole="#2d231d", turn=0., seg=14, laces=True):
    """A boot that no foot has ever filled, its toe to the right. z is the ground it stands on. 400 triangles."""
    ring = lambda up, mid, a, b, e=1.: [(mid + a * e * math.cos(t), b * e * math.sin(t), up) for t in np.linspace(0, 2 * math.pi, seg + 1)]
    with m.at(x, y, z, turn=turn, size=size):
        m.grid("gloss", [ring(u + .07, *r) for u, *r in BOOT[:-1]], None, None, tint=tint)
        m.grid("gloss", [ring(u + .07, *r, 1.07) for u, *r in BOOT[-2:]], None, None, tint=cuff)
        u, *r = BOOT[-2]
        m.grid("gloss", [ring(u + .07, *r, .98), ring(u + .07, *r, 1.07)], None, None, tint=cuff)          # the cuff from below
        u, *r = BOOT[-1]
        m.grid("gloss", [ring(u + .07, *r, 1.07), ring(u + .08, *r, .9), ring(u - .06, *r, .86)], None, None, tint=cuff)
        m.grid("dark", [ring(u - .06, *r, .86), ring(u - .06, *r, .01)], None, None)
        for a, b, e in ((.03, .075, 1.06), (-.05, .03, 1.)):          # the welt, and under it the sole, or as much of it as the heel
            net = [ring(a, .14, .43, .15, e), ring(b, .14, .43, .15, e), ring(b + .001, .14, .43, .15, .9)]
            m.grid("gloss", net if a > 0 else net[:2], None, None, tint=sole), m.grid("gloss", [ring(a, .14, .43, .15, .01), ring(a, .14, .43, .15, e)], None, None, tint=sole)
        box(m, "gloss", (-.28, -.12, -.13), (-.02, .12, -.04), bevel=.03, tint=sole)
        for u, c in ((.36, .24), (.46, .17), (.56, .15), (.66, .145)) if laces else ():
            beam(m, "rope", (c, -.07, u + .07), (c, .07, u + .1), .022, .022, bevel=0, tint="cream")


def hide(m, x, z, w=.95, high=1.25, tint="#a8703f", y=-.1):
    """A hide that dries in a frame of poles on the back wall. 150 triangles."""
    n = 14
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = np.where(np.arange(n) % 7 == 2, 1.16, .9) + m.dice.normal(0, .04, n)
    line = np.stack([x + w * .4 * np.cos(a) * r, z + high / 2 + high * .38 * np.sin(a) * r], -1)
    plate(m, "canvas", line, .012, y=y, tint=tint)
    for p, q in (((-1, 0), (-1, 1)), ((1, 0), (1, 1)), ((-1.1, .06), (1.1, .06)), ((-1.1, .95), (1.1, .95))):
        rod(m, "bare", (x + p[0] * w / 2, y - .01, z + p[1] * high), (x + q[0] * w / 2, y - .01, z + q[1] * high), .025, 5)
    for p in line[::2]:
        out = np.array([x, z + high / 2]) + (p - (x, z + high / 2)) * 1.28
        out = np.clip(out, (x - w / 2, z + .07), (x + w / 2, z + high * .95))
        beam(m, "rope", (p[0], y, p[1]), (out[0], y - .01, out[1]), .01, .01, bevel=0, end="none", tint="cream")


def breast(m, x, h, w=1.75, out=.42, shoulder=4.7, top=9.6, neck=.62, stuff="oldbrick", tint=None, pots=2, foot=0.):
    """A chimney that climbs a wall from its foot and out over the roof. 130 triangles."""
    a, b = w / 2, neck / 2
    line = np.array([(-a, foot), (a, foot), (a, shoulder), (b, shoulder + .75), (b, top), (-b, top), (-b, shoulder + .75), (-a, shoulder)]) + (x, 0)
    plate(m, stuff, line, out, y=-out, back=False, tint=tint)
    box(m, stuff, (x - b + .004, -.01, h.eave - .2), (x + b - .004, .2, top), bevel=0, cut=1.2, hide="kb", tint=tint)
    for lo, hi, e in ((top, top + .12, .07), (top + .12, top + .2, .02)):
        box(m, "stone", (x - b - e, -out - e, lo), (x + b + e, .2 + e, hi), bevel=.014, tint=h.trim)
    for s in (-.5, .5) if pots == 2 else (0,):
        lathe(m, "claytile", [(.1, 0), (.11, .05), (.085, .1), (.1, .4), (.115, .43), (.08, .44), (.075, .3)], x + s * neck * .5, .1 - out / 2, top + .2, 9, limit=50)
