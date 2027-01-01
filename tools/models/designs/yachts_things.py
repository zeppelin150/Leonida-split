"""What the yachts carry: a tender with soft sides, a water scooter, a gangway, deck gear at the bow, a helm seat, flags, drinks left standing."""
import math

import numpy as np

from parts import marine, marine_more
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, rod, tube

from .yachts_form import WHITE


def rib(m, x, y, z, turn=0., long=3.5, tubes="#cfd2d0", hull="#e6e3da", pad="#33383d", motor=True, name="", cover=None):
    """A tender with soft sides, her bow to +y, her keel at z: tubes, a hard hull under them, a stand to steer at, a seat and a motor. 1,300 triangles,
    500 under her cover."""
    half, r = long * .2, .2
    k = np.array([(half, -.5), (half, .1), (half * .96, .27), (half * .72, .4), (half * .36, .485), (0, .51)]) * (1, long)
    line = np.concatenate([k, k[-2::-1] * (-1, 1)])
    high = .42 + .16 * np.clip((line[:, 1] / long - .05) / .45, 0, 1) ** 2
    with m.at(x, y, z, turn):
        fat = np.full(len(line), r)
        fat[[0, -1]] = r * .5
        tube(m, "gelcoat", np.column_stack([line, high]), fat, 9, tint=tubes)
        for s in (-1, 1):
            tube(m, "rubber", [(s * (half + r), -long * .4, .42), (s * (half + r), long * .1, .42), (s * (half * .96 + r * .97), long * .27, .46)], .022, 5, tint="charcoal")
        keel = np.array([(0, -.5, 0), (0, .2, 0), (0, .36, .1), (0, .49, .42)]) * (1, long, 1)
        side = np.array([(half, -.5, .3), (half, .2, .32), (half * .8, .36, .4), (.02, .49, .5)]) * (1, long, 1)
        for s in (False, True):
            with m.at(mirror=s):
                m.both("gelcoat", np.stack([keel, side]), tint=hull)
        box(m, "gelcoat", (-half, -long * .5 + .006, .28), (half, -long * .5 + .06, .54), .01, tint=hull)
        m.quads("gelcoat", [[(-half, -long * .5, .3), (0, -long * .5, 0), (0, -long * .5, 0), (half, -long * .5, .3)]], tint=hull)
        if cover:
            _cover(m, half + r * .7, long, cover)
            return
        m.quads("tread", [[(-half, -long * .5, .34), (half, -long * .5, .34), (half * .9, long * .32, .4), (-half * .9, long * .32, .4)], [(-half * .9, long * .32, .4), (half * .9, long * .32, .4), (half * .3, long * .49, .5), (-half * .3, long * .49, .5)]], tint="grey")
        box(m, "gelcoat", (-.28, -.05, .34), (.28, .22, .98), .05, hide="b", tint=hull)
        marine.helm(m, 0, -.06, .18, .5, hull, stand=False)
        marine.windscreen(m, [(.26, .04, .98), (.24, .2, .98), (0, .24, .98), (-.24, .2, .98), (-.26, .04, .98)], .2, .4)
        for v, d in ((-long * .3, .36), (long * .2, .3)):
            box(m, "gelcoat", (-.42, v, .34), (.42, v + d, .58), .03, hide="b", tint=hull), box(m, "canvas", (-.42, v, .58), (.42, v + d, .66), .03, hide="b", tint=pad)
        if motor:
            marine_more.outboard(m, 0, -long * .5, .56, True, "#2a2d30", tilt=0)
        if name:
            for s in (-1, 1):
                with m.at(s * (half + r * .93), -.35, .495, turn=90 * s), m.at(tip=-21):      # on the tube above its rubber strip
                    letters.flat(m, "paint", [("charcoal", letters.lay(name, "plain", .09, fine=.05))], -.009)


def _cover(m, half, long, tint):
    """A fitted sheet over her, pulled down by a line."""
    k, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-.52, .55, 11))
    wide = half * np.clip(1 - np.clip((v - .15) / .44, 0, 1) ** 2.4, .05, 1)
    hump = .34 * np.exp(-((v - .02) / .16) ** 2)
    p = np.stack([k * wide, v * long, .5 + (.2 + hump) * (1 - np.abs(k) ** 2.6) + .1 * np.clip(v, 0, 1) - .06 * np.abs(k) ** 6], -1)
    m.grid("canvas", p, tint=tint)
    rim = np.concatenate([p[:, -1], p[::-1, 0]])
    tube(m, "rope", np.concatenate([rim, rim[:1]]), .014, 4, tint="white")


def scooter(m, x, y, z, turn=0., body="#e5482d", second="#1f2326", seat="#2b2e31"):
    """A water scooter, her nose to +y, on two chocks. 700 triangles."""
    with m.at(x, y, z, turn):
        for v in (-.7, .55):
            box(m, "rubber", (-.3, v - .07, 0), (.3, v + .07, .14), .02, hide="b")
        marine.pod(m, "gelcoat", [(.08, .12, 1.05, -.05, 2.6, .05), (.2, .42, 1.35, 0, 3, .07), (.36, .54, 1.5, .02, 3, .07), (.44, .56, 1.5, .02, 3, .07)], 18, tint=second)
        marine.pod(m, "gelcoat", [(.42, .57, 1.52, .02, 3, .07), (.5, .52, 1.46, .02, 3, .08), (.56, .3, 1.3, .0, 3, .1)], 18, tint=body)
        marine.pod(m, "gelcoat", [(.5, .33, .62, .72, 2.6, .0), (.74, .29, .5, .62, 2.6, -.05), (.9, .2, .28, .5, 2.4, -.1), (.97, .1, .14, .45, 2, -.1)], 14, tint=body)
        marine.pod(m, "canvas", [(.53, .2, .8, -.52, 4), (.7, .2, .8, -.52, 4), (.8, .17, .76, -.53, 4), (.84, .08, .6, -.55, 3)], 14, tint=seat)
        for s in (-1, 1):
            tube(m, "rubber", [(s * .05, .4, .97), (s * .25, .32, 1.02), (s * .4, .24, 1.0)], .02, 6)
            marine.pod(m, "smoked", [(.9, .03, .05, .4, 2), (.98, .05, .05, .42, 2), (1.02, .03, .03, .42, 2)], 8, tint=(.02, .02, .02))


def duck(m, x, y, z, turn=0., size=1., tint="#f0c02c", bill="#e8752a"):
    """A rubber duck that two can sit in, her bill to +y: a fat ring, a soft neck, wings, handles and a valve. 1,900 triangles."""
    with m.at(x, y, z, turn, size=size):
        t = np.linspace(-math.pi, math.pi, 13)
        lathe(m, "plastic", np.stack([.5 + .2 * np.cos(t), .2 + .2 * np.sin(t)], -1), seg=30, limit=120, tint=tint)
        neck = [(.18, .2, .2, .46, 2, 0.), (.38, .2, .2, .47, 2, 0.), (.54, .13, .145, .49, 2, 0.), (.67, .13, .145, .5, 2, 0.), (.77, .185, .2, .51, 2, 0.),
                (.88, .24, .26, .52, 2, 0.), (1., .255, .275, .52, 2, 0.), (1.12, .215, .235, .51, 2, 0.), (1.2, .13, .15, .5, 2, 0.), (1.235, .01, .01, .5, 2, 0.)]
        marine.pod(m, "plastic", neck, 20, lids=False, tint=tint)
        ball(m, (0, .84, .95), (.125, .17, .045), bill), ball(m, (0, .81, .89), (.095, .13, .035), "#c95a1e")
        for s in (-1, 1):
            ball(m, (s * .17, .7, 1.05), (.052, .05, .06), "white", 8), ball(m, (s * .18, .735, 1.055), (.03, .03, .035), "black", 8)
            ball(m, (s * .64, -.1, .38), (.1, .36, .2), "#f6d565", 14, tip=14, lean=s * 24)
            tube(m, "plastic", [(s * .34, .32, .36), (s * .33, .33, .46), (s * .2, .37, .5), (s * .16, .36, .42)], .018, 6, tint="white")
        ball(m, (0, -.66, .42), (.19, .24, .11), "#f6d565", 12, tip=-38)
        lathe(m, "plastic", [(.035, 0), (.035, .03), (.02, .035), (.02, .05), (0, .052)], .36, -.4, .385, 8, tint="white")


def ball(m, at, r, tint, seg=12, stuff="plastic", tip=0., lean=0.):
    """A smooth body, r its half width, half length and half height."""
    t = np.linspace(-math.pi / 2, math.pi / 2, max(6, seg // 2 + 2))
    with m.at(*at, tip=tip, lean=lean):
        marine.pod(m, stuff, [(r[2] * math.sin(a), max(r[0] * math.cos(a), 1e-4), max(r[1] * math.cos(a), 1e-4), 0, 2, 0.) for a in t], seg, lids=False, tint=tint)


def gangway(m, a, b, wide=.5, rail=True):
    """A gangway of teak slats between two pipes, from her stern to the quay."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for s in (-1, 1):
        rod(m, "chrome", a + (s * wide / 2, 0, 0), b + (s * wide / 2, 0, 0), .028, 7, tint="silver")
    for k in np.linspace(.04, .96, max(3, int(np.linalg.norm(b - a) / .16))):
        p = a + (b - a) * k
        box(m, "varnish", p + (-wide / 2, -.055, .005), p + (wide / 2, .055, .03), 0, hide="b", tint="#b58a5c", vary=.06)
    if rail:
        tips = [p + (wide / 2, 0, h) for p, h in ((a, 0), (a, .85), (b, .85), (b, 0))]
        marine.pipe(m, tips, .016)


def bow_gear(m, h, y, rust=.3, tint="silver"):
    """What lies at her stem: a windlass with its chain running to the roller, two cleats, a deck hatch for the locker."""
    z = h.deck(y)
    end, top = h.net[-1, -1, 1], h.net[-1, -1, 2]
    with m.at(0, y, z):
        box(m, "gelcoat", (-.26, -.3, 0), (.26, .3, .05), .015, hide="b", tint=WHITE)
        lathe(m, "chrome", [(.15, .05), (.15, .16), (.1, .19), (.12, .3), (.14, .33), (.14, .37), (0, .38)], seg=12, limit=40, tint=tint)
        box(m, "chrome", (.13, -.14, .05), (.25, .14, .22), .02, hide="b", tint=tint)
    marine_more.chain(m, [(0, y + .13, z + .15), (0, (y + end) / 2, z + .24), (0, end - .12, top + .03)], .055, "silver" if rust < .4 else "rust")
    box(m, "chrome", (-.1, end - .55, top - .03), (.1, end + .1, top - .004), .01, tint=tint)
    with m.at(0, end - .02, top + .03, tip=90), m.at(tip=-64):
        marine_more.anchor(m, 0, 0, .0, .62, "ship", "silver" if rust < .4 else "rust")
    side = h.out(y - .7, h.deck(y - .7)) - .24                     # her bow flares: at the deck she is narrower than at the rail
    for s in (-1, 1):
        marine.cleat(m, s * side, y - .7, h.deck(y - .7), .34, 90)


def captain(m, x, y, z, tint="#b5532c", base=WHITE, turn=0.):
    """A helm seat on its pillar. 260 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "chrome", [(.2, 0), (.2, .015), (.06, .04), (.05, .5)], seg=10, tint="silver")
        box(m, "gelcoat", (-.27, -.25, .46), (.27, .25, .52), .02, tint=base), box(m, "canvas", (-.25, -.22, .52), (.25, .26, .62), .04, tint=tint)
        with m.at(0, -.24, .6, tip=-8):
            box(m, "canvas", (-.25, -.1, 0), (.25, .02, .55), .045, tint=tint), box(m, "gelcoat", (-.26, -.13, .03), (.26, -.095, .5), .02, tint=base)


def cans(m, spots, z, tints=("#d8a21c", "#c9ccc9", "#2f6fa5")):
    """Empty cans left standing, and one that fell over."""
    for k, (x, y) in enumerate(spots):
        fallen = k % 4 == 3
        with m.at(x, y, z + .034 * fallen, turn=m.rnd(0, 360), tip=90 * fallen):
            lathe(m, "chrome", [(0, .004)] * fallen + [(.026, 0), (.033, .01), (.033, .105), (.026, .118), (0, .116)], seg=8, limit=60, tint=m.pick(tints))


def shoes(m, x, y, z, pairs=4):
    """A basket beside the gangway: no shoes on the teak."""
    lathe(m, "wicker", [(.2, 0), (.25, .24), (.235, .24), (.19, .02), (0, .02)], x, y, z, 12, limit=60)
    for k in range(pairs):
        with m.at(x + m.rnd(-.1, .1), y + m.rnd(-.1, .1), z + .17 + .025 * k, turn=m.rnd(0, 360), tip=m.rnd(20, 50)):
            marine.slab(m, "canvas", rounded(.09, .26, .04, 2), .02, .02, .006, tint=m.pick(("coral", "navy", "tan", "gold", "pink")))


def towel(m, x, y, z, turn, tint="white", second="coral", wide=.7, long=1.5):
    """A striped towel spread out, its rim a little rumpled."""
    k, v = np.meshgrid(np.linspace(-.5, .5, 11), np.linspace(-.5, .5, 7))
    p = np.stack([k * wide, v * long, .012 + .008 * np.abs(np.sin(k * 9 + v * 4))], -1)
    with m.at(x, y, z, turn):
        for i in range(10):
            m.grid("canvas", p[:, i:i + 2], tint=(tint, second)[i % 2])


def moor(m, h, ys, tint="white"):
    """Cleats along her rail with lines made fast to some."""
    for k, y in enumerate(ys):
        x, z = h.rail(y)
        for s in (-1, 1):
            marine.cleat(m, s * (x - h.thick / 2), y, z + .03, .3, 90)
            if (k + (s > 0)) % 2:
                marine_more.coil(m, s * (x - .42), y - .1, h.deck(y, x - .42) + .01, .17, 3, 1, .013, tint)


def curve(a, b, n=7, sag=0.):
    """Points from a to b hanging sag in the middle."""
    k = np.linspace(0, 1, n)[:, None]
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k - np.array([0, 0, sag]) * np.sin(k * math.pi)
