"""The furniture of the Blue Purgatory's yard: a horse off a merry-go-round, tables laid with broken tiles, a ping-pong table that has been rained on, a water tank
on stilts, blue bottles, and the graves of roosters."""
import math

import numpy as np

from parts import birds, fittings
from parts.wear import stain
from shop import letters as writing
from shop.colour import tint as light
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import body, fin, sized

TILES = ("red", "yellow", "royal", "aqua", "orange", "white", "magenta", "lime", "teal", "#d8c9a0")


# the horse -----------------------------------------------------------------------------------------------------------

def horse(m, x, y, z, turn=0.):
    """A carousel horse in white, teal and violet, sold off when the fair went broke and parked here until its owner pays. 1,500 triangles."""
    white, grey, teal, violet = light("#ece8de"), light("#cfc9bd"), "#1f97a8", "#7a4a9c"
    with m.at(x, y, z, turn=turn):
        lathe(m, "gloss", [(.0, .0), (.5, .0), (.5, .1), (.46, .13), (0, .13)], seg=16, limit=50, tint=violet)
        rod(m, "brass", (0, 0, .1), (0, 0, 2.25), .025, 8, tint="#c9a24a"), lathe(m, "brass", [(0, 0), (.05, .03), (.06, .08), (0, .15)], 0, 0, 2.22, 8, limit=80, tint="#c9a24a")
        rows = [(-.66, 1.0, .05, .05), (-.6, 1.0, .17, .15), (-.44, 1.0, .235, .2), (-.2, .96, .215, .19), (.05, .95, .225, .195), (.28, .99, .25, .205), (.45, 1.04, .22, .17), (.55, 1.08, .1, .1)]
        body(m, "gloss", rows, lambda t, up, _: white * (1 if up > -.4 else 0) + grey * (0 if up > -.4 else 1), 14)
        neck = np.array([(.34, 0, 1.08), (.5, 0, 1.28), (.6, 0, 1.5), (.66, 0, 1.68), (.7, 0, 1.76)])
        tube(m, "gloss", neck, [.19, .155, .125, .11, .07], 10, tint=tuple([.92, .9, .86]))
        face = np.array([(.6, 0, 1.75), (.7, 0, 1.74), (.84, 0, 1.63), (.96, 0, 1.52), (1.02, 0, 1.47)])
        tube(m, "gloss", face, [.07, .115, .09, .07, .045], 9, tint=tuple([.92, .9, .86]))
        for k in (-1, 1):
            fin(m, [(0, 0), (.06, .0), (.03, .15)], "white", .6, k * .06, 1.82, thick=.02, turn=k * 20)
            lathe(m, "gloss", [(0, 0), (.02, .01), (0, .022)], .8, k * .088, 1.68, 7, limit=90, tint="black")
        legs(m), trappings(m, teal, violet), hair(m)


def legs(m):
    """Two in the air and two to spring from."""
    for s, hip, knee, foot in ((1, (.38, .12, .92), (.66, .13, .74), (.52, .13, .5)), (-1, (.36, -.12, .92), (.6, -.13, .62), (.42, -.13, .44)), (1, (-.48, .12, .92), (-.66, .13, .6), (-.84, .13, .36)), (-1, (-.5, -.12, .92), (-.56, -.13, .58), (-.78, -.13, .4))):
        q = np.array([hip, (np.array(hip) + knee) / 2 + (0, s * .01, -.02), knee, (np.array(knee) + foot) / 2, foot])
        tube(m, "gloss", q, [.12, .085, .055, .04, .045], 8, tint="#e6e1d6")
        way = (q[-1] - q[-2]) / np.linalg.norm(q[-1] - q[-2])
        rod(m, "gloss", q[-1], q[-1] + way * .1, .055, 8, tint="#b98a34")


def trappings(m, teal, violet):
    """Saddle, blanket, straps and roses."""
    for r, x0, x1, tint, stuff in ((.245, -.3, .2, violet, "gloss"), (.262, -.18, .12, teal, "gloss")):
        a = np.linspace(-1.9, 1.9, 13)
        net = np.array([[(x, .92 * r * np.sin(t), .955 + r * np.cos(t)) for t in a] for x in np.linspace(x1, x0, 4)])
        m.both(stuff, net, tint=tint, under=tint, thick=.003)
    tube(m, "gloss", [(-.24, 0, 1.24), (-.1, 0, 1.19), (.06, 0, 1.2), (.14, 0, 1.3)], [.05, .09, .07, .03], 8, tint="#b98a34")
    for x, r, tint in ((.47, .215, teal), (-.5, .235, violet)):
        a = np.linspace(0, 2 * np.pi, 17)
        fittings.loop(m, "gloss", np.stack([0 * a + x, .9 * r * np.sin(a), 1.03 + r * np.cos(a)], -1), .022, 5, tint=tint)
    a = np.linspace(0, 2 * np.pi, 11)
    for t, r in ((.84, .098), (.93, .08)):
        fittings.loop(m, "gloss", np.stack([t - .06 * np.cos(a), r * np.sin(a), 1.63 - (t - .84) * .9 + .085 * np.cos(a)], -1), .01, 4, tint=teal)
    for k in (-1, 1):
        for x, z in ((.4, 1.08), (.33, .94), (-.42, 1.08), (-.52, .96), (-.24, .8), (.16, .8)):
            with m.at(x, k * (.2 if abs(z - .95) < .1 else .185), z, tip=-90 * k):
                lathe(m, "gloss", [(.046, 0), (.05, .012), (.03, .022), (.018, .018), (0, .026)], seg=8, limit=40, tint=m.pick(("red", "red", "yellow", "pink")))


def hair(m):
    """A cream mane blown to one side and a tail of the same."""
    for k, t in enumerate(np.linspace(0, 1, 9)):
        root = np.array([.3 + .32 * t, 0, 1.25 + .6 * t])
        for s in (-1, 1):
            tube(m, "gloss", [root + (0, 0, .02), root + (-.09, s * .09, .03), root + (-.16, s * .13, -.1), root + (-.13, s * .14, -.24 + .02 * (k % 2))], [.04, .05, .036, .008], 5, tint=m.pick(("#e2d3a8", "#d6c390", "#eadfbd")))
    for s in (-.05, 0, .05):
        tube(m, "gloss", [(-.62, s * .5, 1.08), (-.78, s, 1.12), (-.92, s * 1.4, .95), (-.95, s * 1.2, .72), (-1.05, s, .58)], [.03, .055, .06, .05, .008], 6, tint=m.pick(("#e2d3a8", "#d6c390", "#eadfbd")))


# tables ---------------------------------------------------------------------------------------------------------------

def mosaic(m, x, y, z, r=.52, rim="bottle"):
    """A round table laid by hand with whatever the tiler had left: five rings of broken tile in dark grout. 700 triangles."""
    lathe(m, "iron", [(.26, 0), (.26, .015), (.06, .05), (.035, .1), (.035, .66), (.16, .7)], x, y, z, 10, tint="black")
    lathe(m, "gloss", [(0, .69), (r - .01, .69), (r, .7), (r, .735), (r - .012, .742), (0, .742)], x, y, z, 20, tint=rim)
    chips = {t: [] for t in TILES}
    for k in range(5):
        a, b = r * (.04 + .19 * k), r * (.04 + .19 * (k + 1)) - .012
        n = max(4, round(2 * np.pi * b / .13))
        cuts = np.cumsum(m.dice.uniform(.7, 1.3, n))
        cuts = cuts / cuts[-1] * 2 * np.pi
        for p, q in zip(np.roll(cuts, 1) - 2 * np.pi * (np.arange(n) == 0), cuts):
            e = .012 / max(a, .05)
            quad = [(c * math.cos(t), c * math.sin(t)) for c, t in ((a, p + e), (b, p + .012 / b), (b, q - .012 / b), (a, q - e))]
            chips[m.pick(TILES)].append(np.array(quad))
    for tint, tiles in chips.items():
        if tiles:
            m.quads("gloss", [[(x + u, y + v, z + .7455) for u, v in t] for t in tiles], tint=tint, vary=.15)


def laid(m, x, y, z, r=.52):
    """What a breakfast leaves: plates, coffee, a bottle of something hot, a jar of flowers."""
    for k in range(2):
        a = k * np.pi + m.rnd(-.3, .3)
        u, v = x + r * .6 * math.cos(a), y + r * .6 * math.sin(a)
        lathe(m, "gloss", [(.07, 0), (.12, .014), (.115, .016), (0, .006)], u, v, z + .746, 12, tint=m.pick(("royal", "white", "yellow")))
        lathe(m, "gloss", [(.028, 0), (.038, .08), (.03, .075), (0, .07)], x + r * .5 * math.cos(a + .8), y + r * .5 * math.sin(a + .8), z + .746, 8, tint=m.pick(("aqua", "coral", "white")))
    lathe(m, "bottleglass", [(.024, 0), (.026, .1), (.01, .13), (.01, .17), (0, .17)], x + .05, y + .03, z + .746, 7, tint="#8a2418")
    lathe(m, "bottleglass", [(.035, 0), (.04, .1), (.035, .12), (0, .1)], x - .06, y, z + .746, 8, tint="#9cc0c4")
    for k in range(5):
        a = k * 1.26
        p = (x - .06 + .07 * math.cos(a), y + .07 * math.sin(a), z + .93 + .03 * (k % 2))
        rod(m, "leaves", (x - .06, y, z + .82), p, .004, 3, end="none"), lathe(m, "gloss", [(0, -.012), (.026, .0), (.03, .012), (0, .02)], *p, 6, limit=90, tint=m.pick(("magenta", "yellow", "orange")))


def pingpong(m, x, y, z, turn=0.):
    """A table whose net has been a cardigan for a while, two bats and a ball nobody can find. 300 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            box(m, "paint", (.012 * s if s > 0 else -1.37, -.7625, .73), (1.37 if s > 0 else .012 * s, .7625, .76), bevel=.004, tint="#2c6a8e")
            a, b = sorted((s * .03, s * 1.35))
            paint = [[oblong(b - a, .02, (a + b) / 2, v)] for v in (-.742, 0, .742)] + [[oblong(.02, 1.5, s * 1.35, 0)]]
            bits.lying(m, [("white", paint)], 0, 0, .7625, stuff="paint")
            for v in (-.55, .55):
                for u, w in ((.25, .1), (1.1, 1.2)):
                    rod(m, "steel", (s * u, v, 0), (s * w, v, .73), .016, 6, end="none", tint="#3a3f44")
            rod(m, "steel", (s * .25, -.55, .1), (s * .25, .55, .1), .012, 5, tint="#3a3f44")
            stain(m, "blot", s * .7, .1, .9, .7, .5, .765, flat=True)
        cardigan(m)
        for u, v, t, tint in ((-1.1, .35, 30, "red"), (.95, -.4, 200, "black")):
            with m.at(u, v, .764, turn=t):
                lathe(m, "rubber", [(0, 0), (.075, .0), (.078, .007), (.075, .014), (0, .014)], seg=12, limit=50, tint=tint)
                box(m, "varnish", (-.014, -.17, .0), (.014, -.06, .016), bevel=.004)


def cardigan(m):
    """What is left of the net, between its two posts."""
    for v in (-.85, .85):
        rod(m, "iron", (0, v, .7), (0, v, .92), .012, 6, tint="black")
    top = np.array([(0, v, .905 - .05 * (1 - (v / .85) ** 2)) for v in np.linspace(-.85, .85, 9)])
    for w in np.linspace(.0, .13, 5):
        tube(m, "rope", top - (0, 0, w), .004, 3, end="none", tint="grey" if w else "white")
    for v in np.linspace(-.8, .8, 26):
        drop = .05 * (1 - (v / .85) ** 2)
        rod(m, "rope", (0, v, .905 - drop), (0, v, .775 - drop), .003, 3, end="none", tint="grey")


# the tower ------------------------------------------------------------------------------------------------------------------

def tower(m, x, y, z, stand=3.75):
    """A cypress tank on four legs: rain for the shower that hangs below it, two prices painted on the door, and a rooster on top that turns with the wind.
    2,400 triangles."""
    with m.at(x, y, z):
        for u in (-1, 1):
            for v in (-1, 1):
                beam(m, "bare", (u * 1.0, v * 1.0, -.1), (u * .72, v * .72, stand), .17, .17, bevel=.012, tint="#ddd6c8")
                box(m, "concrete", (u * 1.0 - .2, v * 1.0 - .2, -.5), (u * 1.0 + .2, v * 1.0 + .2, .1), bevel=.02, tint="#9f998c")
        ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
            p = lambda q, r, h: (q * (1 - .28 * h / stand), r * (1 - .28 * h / stand), h)
            if (b, d) != (1, 1):
                beam(m, "bare", p(a, b, .5), p(c, d, 2.1), .11, .05, bevel=0, tint="#d6cfc0"), beam(m, "bare", p(c, d, .5), p(a, b, 2.1), .11, .05, bevel=0, tint="#e4ddcf")
            beam(m, "bare", p(a, b, 2.3), p(c, d, 2.3), .14, .08, bevel=.006, tint="#d8d1c3"), beam(m, "bare", p(a, b, stand - .12), p(c, d, stand - .12), .2, .1, bevel=.006, tint="#d8d1c3")
        for u in np.linspace(-.95, .95, 9):
            beam(m, "bare", (u, -1.05, stand + .03), (u, 1.05, stand + .03), .19, .06, bevel=.004, tint="#e8e1d3", vary=.1)
        barrel(m, stand + .07)
        shower(m, stand)


def barrel(m, z, r=.88, high=1.55):
    """Staves, hoops, a lid of tin, and the name of the place going round it."""
    n = 26
    for k in range(n):
        a, b = 2 * np.pi * k / n, 2 * np.pi * (k + 1) / n
        p = np.array([(r * math.cos(a), r * math.sin(a)), (r * math.cos(b), r * math.sin(b))])
        m.quads("bare", [[(*p[0], z), (*p[1], z), (*(p[1] * .95), z + high), (*(p[0] * .95), z + high)]], tint=m.pick(("#e0d4bf", "#cdbfa8", "#ece2d0", "#d6c9b4")))
    lathe(m, "bare", [(0, z), (r, z), (r, z + .01)], seg=n, tint="#b0a796")
    for h in (.1, .45, .85, 1.3):
        q = r * (1 - .05 * h / high)
        lathe(m, "rust", [(q - .004, z + h), (q + .014, z + h + .01), (q + .014, z + h + .05), (q - .006, z + h + .06)], seg=26, limit=60)
    lathe(m, "seam", [(r * .9, z + high - .03), (r + .12, z + high - .03), (r + .13, z + high), (.08, z + high + .5), (0, z + high + .52)], seg=16, limit=20, tint="#9fb4bc")
    word = sized("BLUE PURGATORY", 2.0, .3, "western")
    over = lambda q: (np.stack([.868 * np.sin(q[:, 0] / .868), -.868 * np.cos(q[:, 0] / .868), q[:, 1] + z + .67], -1), np.stack([np.sin(q[:, 0] / .868), -np.cos(q[:, 0] / .868), 0 * q[:, 0]], -1))
    nets = [[(x, -.2), (x, .2)] for x in np.linspace(-1, 1, 13)]
    for turn in (135, -70):
        with m.at(turn=turn):
            writing.flat(m, "paint", [("#2c5f9c", word)], cuts=nets, over=over)
    with m.at(0, 0, z + high + .5):
        rod(m, "iron", (0, 0, 0), (0, 0, .42), .016, 6, tint="black")
        for t in (0, 90):
            with m.at(turn=t + 20):
                rod(m, "iron", (-.3, 0, .16), (.3, 0, .16), .009, 5, tint="black")
        rooster(m, .36)


def rooster(m, z, s=1.0):
    """A rooster cut out of sheet iron and painted on both sides by somebody who liked him."""
    with m.at(0, .01, z, turn=28, size=s):
        line = np.array([(-.05, .0), (.06, .0), (.14, .1), (.26, .16), (.33, .32), (.32, .47), (.4, .5), (.34, .56), (.35, .64), (.29, .6), (.27, .7), (.22, .62), (.17, .69), (.15, .58), (.13, .44), (.02, .33), (-.1, .34), (-.16, .52), (-.28, .62), (-.42, .58), (-.5, .42), (-.38, .46), (-.44, .3), (-.34, .34), (-.36, .2), (-.24, .22), (-.16, .08)])
        plate(m, "gloss", line, .018, y=-.009, tint="#b8342a")
        for turn in (0, 180):
            with m.at(turn=turn, mirror=False):
                f = 1 if turn == 0 else -1
                flip = lambda q: (np.array(q) * (f, 1))[::f]
                shapes = [("#e0a63a", [[flip([(.14, .12), (.25, .18), (.31, .33), (.3, .47), (.2, .55), (.15, .46), (.1, .3)])]]), ("#274f8a", [[flip([(-.18, .34), (-.2, .5), (-.3, .57), (-.4, .54), (-.3, .48), (-.24, .36)])], [flip([(-.2, .28), (-.34, .44), (-.42, .42), (-.3, .3), (-.22, .2)])]]),
                          ("#1f6a5a", [[flip([(-.12, .12), (.06, .1), (.12, .22), (-.02, .26), (-.16, .24)])]]), ("white", [[flip([(.22, .5), (.26, .5), (.26, .54), (.22, .54)])]])]
                writing.flat(m, "gloss", shapes, -.0115)
        rod(m, "iron", (0, 0, -.1), (0, 0, .05), .016, 6, tint="black")


def shower(m, stand):
    """Below the tank: a rose on a pipe, a stall of old doors, and the tariff."""
    fittings.conduit(m, [(-.55, .0, stand), (-.55, .0, 2.25), (-.2, .0, 2.25)], r=.018, tint="grey")
    lathe(m, "chrome", [(0, 0), (.1, 0), (.1, .01), (.03, .04), (.02, .1)], -.2, 0, 2.14, 10)
    for a, b, tint in (((-.72, .82), (-.72, -.78), "#5b8fcb"), ((-.72, -.78), (.75, -.78), "#d98d6c"), ((.75, .82), (-.72, .82), "#e0c34e")):
        with m.along(a, b, .25):
            bits.boarded(m, math.dist(a, b), 1.55, tint, 8)
    with m.along((.75, .85), (-.72, .85), .25):
        with m.at(.74, -.04, 1.18):
            plate(m, "paint", oblong(1.1, .5), .02, tint="#f0e9d2")
            writing.flat(m, "paint", [("#2c5f9c", sized("SHOWER 1", .9, .16, "marker", 0, .1)), ("#b8342a", sized("WITH WATER 5", .95, .15, "marker", 0, -.12))], -.023)


# small things ------------------------------------------------------------------------------------------------------------------

GRAVES = (("FRED", "CROWED ONCE|TOO OFTEN"), ("SUNDAY", "HE WAS|DELICIOUS"), ("GENERAL", "19 WINS|1 BUS"), ("NO NAME", "NO MORE|NEITHER"), ("LUCKY", "1988–1988"))


def graves(m, x, y, z, turn=0.):
    """Where the fighting cocks of the old days lie, each under a stone of his own, with shells and a paper flower. 500 triangles a grave at most."""
    with m.at(x, y, z, turn=turn):
        for k, (name, line) in enumerate(GRAVES):
            u, v = -1.5 + .75 * k, .18 * (-1) ** k
            with m.at(u, v, 0, turn=m.rnd(-7, 7), lean=m.rnd(-5, 5), tip=m.rnd(-4, 4)):
                w, h = .4, m.rnd(.46, .58)
                arc = [(w / 2 * math.cos(a), h - .14 + .14 * math.sin(a)) for a in np.linspace(0, np.pi, 9)]
                plate(m, "stone", [(-w / 2, -.1), (w / 2, -.1), *arc], .07, y=-.035, tint=m.pick(("#cfcabb", "#bdb7a6", "#d8d2c2")))
                writing.flat(m, "paint", [("#3b3a36", sized(name, w * .8, .085, "carved", 0, h - .14) + sized(line, w * .8, .1, "hand", 0, h - .29, fine=.06))], -.038)
            lathe(m, "soil", [(.24, .0), (.2, .05), (.1, .09), (0, .1)], u, v - .32, 0, 9, limit=80, tint="#b5a184")
            for a in np.linspace(0, 5.6, 7):
                lathe(m, "stone", [(.035, 0), (.03, .03), (0, .04)], u + .24 * math.cos(a), v - .32 + .22 * math.sin(a), 0, 5, limit=90, tint="#e6ded0")
            rod(m, "leaves", (u, v - .3, .08), (u + .03, v - .3, .27), .006, 4, end="none"), lathe(m, "gloss", [(0, -.02), (.045, .01), (.05, .03), (0, .03)], u + .03, v - .3, .27, 7, limit=60, tint=m.pick(("red", "magenta", "yellow")))


def flock(m, z):
    """Nobody keeps them and nobody would dare to move them."""
    for x, y, t, pose, kind in ((4.0, 5.2, 200, "pecking", "brown"), (4.7, 4.8, 70, "standing", "buff"), (2.9, 1.3, 20, "pecking", "barred"), (5.6, 1.9, -60, "standing", "white"), (7.4, 3.5, 140, "sitting", "black")):
        birds.hen(m, x, y, z, t, pose, kind)
    birds.cock(m, 5.3, 4.1, z, 110, "crowing", "red"), birds.cock(m, -3.4, 7.55, .06, 200, "standing", "red")


def bottles(m, a, b, gap=.075):
    """Blue bottles set neck up along a board, to keep the spirits out. 30 triangles each."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for p in bits.along(a, b, gap):
        r = m.rnd(.026, .033)
        lathe(m, "bottleglass", [(r, 0), (r, .15), (.011, .21), (.011, .28), (0, .28)], *p, 6, limit=75, tint=m.pick(("#1f3fc0", "#2a4fd6", "#1a34a0")))
