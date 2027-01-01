"""What people play with: table tennis, pool, dominoes and draughts, machines that take coins, a board with a hoop, a goal, a net on the beach, swings and a seesaw.

Things stand on z, their front to +y, long ones along x. cue_rack and a hoop_board without its post are drawn in a wall's own frame, where outside is -y. A dartboard, balls
and a table football are not here: prop "dartboard", prop "ball" and beach.beach_ball are.
"""
import math

import numpy as np

from shop.colour import shade
from shop.letters import flat, lay, moved
from shop.outline import circle, grow
from shop.solids import beam, box, lathe, plate, rod, tube

from .drawings import drawing
from .fittings import hoop, loop
from .modern import bars

UP = (0, 0, 1)
POTS = ("#e9c23a", "#2b4f9c", "#c1342b", "#5b2f7a", "#e07a2a", "#2f7a4a", "#7a2a2a", "#1c1c1e", "#f2ece0")


def _level(m, stuff, rects, z, **look):
    """Flat rectangles (x0, y0, x1, y1) lying at z, looking up."""
    m.quads(stuff, [[(a, b, z), (c, b, z), (c, d, z), (a, d, z)] for a, b, c, d in rects], **look)


def _ball(m, x, y, z, r, tint, seg=7, stuff="plastic"):
    lathe(m, stuff, [(0, 0), (r * .71, r * .29), (r, r), (r * .71, r * 1.71), (0, 2 * r)], x, y, z, seg, limit=100, tint=tint)


# on a table ------------------------------------------------------------------------------------------------------

def tennis_table(m, x=0., y=0., z=0., turn=0., tint="#24608c", legs="concrete", line="white", bats=True):
    """A tennis table along x, for the sea air on two feet of concrete, or legs="steel" on a folding frame; two bats and a ball where the last game stopped. 280 triangles."""
    with m.at(x, y, z, turn):
        box(m, "gloss", (-1.37, -.7625, .72), (1.37, .7625, .76), 0, tint=tint)
        _level(m, "gloss", [(-1.362, -.755, -1.325, .755), (1.325, -.755, 1.362, .755), (-1.325, -.755, 1.325, -.718), (-1.325, .718, 1.325, .755), (-1.325, -.01, 1.325, .01)], .7625, tint=line)
        box(m, "steel", (-.012, -.86, .76), (.012, .86, .9), bevel=0, hide="b", tint="#dfe3e2"), box(m, "gloss", (-.014, -.86, .895), (.014, .86, .912), bevel=0, tint=line)
        for s in (-1, 1):
            if legs == "concrete":
                box(m, "concrete", (s * .8 - .09, -.45, 0), (s * .8 + .09, .45, .72), bevel=.01, hide="bt")
            else:
                for c in (-.55, .55):
                    beam(m, "steel", (s * .85, c, 0), (s * .55, c, .72), .035, .035, bevel=0, tint="charcoal")
                beam(m, "steel", (s * .8, -.55, .12), (s * .8, .55, .12), .03, .03, bevel=0, tint="charcoal")
            if bats:
                _bat(m, s * .95, .3 * s, .762, "#b02c20" if s > 0 else "#1d1f22")
        if bats:
            _ball(m, .5, -.2, .762, .02, "white", 6)


def _bat(m, x, y, z, tint):
    """A bat lying on its face."""
    with m.at(x, y, z, turn=m.rnd(-40, 40)):
        lathe(m, "plastic", [(.078, 0), (.078, .012), (0, .012)], seg=10, limit=40, tint=tint), box(m, "varnish", (-.014, .07, 0), (.014, .17, .018), bevel=0, tint="#c8a574")


def pool_table(m, x=0., y=0., z=0., turn=0., long=2.5, wide=1.4, tint="#1f6a4c", wood="#6b3a22", balls=8, cues=2, plain=False):
    """A pool table along x, with pockets, balls left as they ran and two cues across it. 1,250 triangles, plain 300: no balls, square legs. tint is its cloth."""
    a, b, rim = long / 2, wide / 2, .13
    with m.at(x, y, z, turn):
        box(m, "varnish", (-a + .05, -b + .05, .58), (a - .05, b - .05, .79), bevel=0, tint=wood)
        _level(m, "smooth", [(rim - a, rim - b, a - rim, b - rim)], .793, tint=tint)
        for s in (-1, 1):
            box(m, "varnish", (-a, s * (b - rim / 2) - rim / 2, .76), (a, s * (b - rim / 2) + rim / 2, .84), .008, tint=wood)
            box(m, "varnish", (s * (a - rim / 2) - rim / 2, rim - b - .004, .76), (s * (a - rim / 2) + rim / 2, b - rim + .004, .838), bevel=0, tint=wood)
            beam(m, "smooth", (rim - a + .05, s * (b - rim - .02), .818), (a - rim - .05, s * (b - rim - .02), .818), .045, .035, up=UP, bevel=0, tint=shade(tint, .9))
            beam(m, "smooth", (s * (a - rim - .02), rim - b + .05, .818), (s * (a - rim - .02), b - rim - .05, .818), .045, .035, up=UP, bevel=0, tint=shade(tint, .9))
            for c in (-1, 1):
                _leg(m, c * (a - .25), s * (b - .2), wood, plain)
        _pockets(m, [(c * (a - rim * .8), s * (b - rim * (.8 if c else .62))) for s in (-1, 1) for c in (-1, 0, 1)], plain)
        if not plain:
            for k in range(balls):
                _ball(m, m.rnd(-a + .3, a - .3), m.rnd(-b + .3, b - .3), .794, .029, POTS[k % len(POTS)])
            for k in range(cues):
                _cue(m, (m.rnd(-.9, .3) * a, -b - .03 + .1 * k, .856), (m.rnd(.5, .8) * a, b - .1 - .1 * k, .85))


def _pockets(m, spots, plain):
    """Dark holes in the rim of a pool table, ringed with brass."""
    for at in spots:
        m.put("rubber", [(*p, .8425) for p in circle(.062, 9, *at)], [(0, k, k + 1) for k in range(1, 8)], [UP] * 9, tint="#17181a")
        if not plain:
            loop(m, "brass", [(*p, .843) for p in circle(.064, 9, *at)], .007, 3, "gold")


def _leg(m, x, y, tint, plain):
    if plain:
        return beam(m, "varnish", (x, y, 0), (x, y, .58), .12, .12, bevel=0, tint=tint)
    return lathe(m, "varnish", [(.045, 0), (.06, .05), (.042, .1), (.058, .36), (.085, .5), (.085, .58)], x, y, 0, 7, limit=50, tint=tint)


def _cue(m, a, b):
    """A cue from its thick end at a to its tip at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    far = b - a
    tube(m, "gloss", [a, a + far * .28], (.0155, .0128), 5, tint="#33211c"), tube(m, "varnish", [a + far * .28, b], (.0122, .006), 5, tint="#d9b27a")


def cue_rack(m, x=0., z=1.5, n=5, y=0., tint="#6b3a22"):
    """Cues standing in a rack on a wall, in its frame, its middle at x and the cues' feet at z - .7. 210 triangles."""
    w = n * .09 + .08
    for h in (-.72, .25):
        box(m, "varnish", (x - w / 2, y - .1, z + h), (x + w / 2, y, z + h + .03), bevel=0, tint=tint)
    bars(m, "varnish", [(x - w / 2, z - .69, x - w / 2 + .05, z + .25), (x + w / 2 - .05, z - .69, x + w / 2, z + .25)], y - .03, y, "", tint=tint)
    for k in range(n):
        u = x - w / 2 + .085 + k * (w - .17) / max(1, n - 1)
        if m.chance(.85):
            _cue(m, (u, y - .06, z - .69), (u + m.rnd(-.008, .008), y - .05, z + .76))


def dominoes(m, x=0., y=0., z=.75, turn=0., n=9, hands=4, reach=.3):
    """A game of dominoes as it was left on a table at z: a crooked line of them, and hands still standing round the edges, reach from the middle. 10 triangles a piece."""
    with m.at(x, y, z + .001, turn):
        for k in range(hands):
            with m.at(turn=90 * k + m.rnd(-6, 6)):
                for j in range(3 + k % 3):
                    box(m, "plastic", (-.1 + .034 * j, reach, 0), (-.068 + .034 * j, reach + .014, .052), bevel=0, hide="b", tint="#efe9da")
        at, way = np.array([-.17, -.13]), 0.
        for k in range(n):
            with m.at(*at, 0, turn=way):
                box(m, "plastic", (-.029, -.015, 0), (.029, .015, .009), bevel=0, hide="b", tint="#f4efe2" if k % 3 else "#e5dcc6")
            way = 90. if k in (3, 4) else 180. * (k > 4)
            at = at + .062 * np.array([math.cos(math.radians(way)), math.sin(math.radians(way))])


def draughts(m, x=0., y=0., z=.75, turn=0., size=.36, n=14, tints=("#c0392b", "#1d1f22"), board=("#e5d3a8", "#5a3420")):
    """A board of 64 squares on a table at z with n pieces still on it: for two old men under a tree. 75 triangles, 18 a piece."""
    step = size / 8
    with m.at(x, y, z, turn):
        box(m, "varnish", (-size / 2 - .02, -size / 2 - .02, 0), (size / 2 + .02, size / 2 + .02, .014), bevel=0, hide="b", tint=board[1]), _level(m, "smooth", [(-size / 2, -size / 2, size / 2, size / 2)], .0155, tint=board[0])
        _level(m, "smooth", [(i * step - size / 2, j * step - size / 2, (i + 1) * step - size / 2, (j + 1) * step - size / 2) for i in range(8) for j in range(8) if (i + j) % 2 == 0], .017, tint=board[1])
        black = [(i, j) for j in range(8) for i in range(8) if (i + j) % 2 == 0]
        for k, c in enumerate(m.dice.permutation(len(black))[:n]):
            i, j = black[c]
            lathe(m, "varnish", [(step * .4, 0), (step * .4, .009), (0, .009)], (i + .5) * step - size / 2, (j + .5) * step - size / 2, .0175, 6, limit=40, tint=tints[k % 2])


# what takes coins ---------------------------------------------------------------------------------------------------

CABINET = np.array([(-.4, 0), (.3, 0), (.3, .84), (.42, .93), (.42, .99), (.14, 1.08), (.0, 1.52), (.2, 1.58), (.2, 1.8), (-.4, 1.8)])           # a side of it: y, z


def _between(m, line, w, looks):
    """Strips from side to side along an outline (y, z), looks a (stuff, paint) for each of its edges."""
    for p, q, look in zip(line, np.roll(line, -1, 0), looks):
        if look:
            m.quads(look[0], [[(w, *p), (-w, *p), (-w, *q), (w, *q)]], tint=look[1])


def arcade(m, x=0., y=0., z=0., turn=0., title="CRAB RUSH", tint="#2c2f6b", side="#e0a32e", picture="crab", ink="#ffd24a", w=.66, glow="led"):
    """A games machine with its name lit up over the screen, a stick and buttons, its front to +y. 350 triangles with a short name, and picture, a name from
    drawings, on both sides: 100 to 300 each."""
    dark, edge = ("smooth", "#17181c"), ("gloss", tint)
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            with m.at(s * (w / 2 - .01), 0, 0, turn=90 * s):
                plate(m, "gloss", (CABINET * (s, 1))[::s], .02, y=-.01, back=True, tint=side)
                if picture:
                    flat(m, "gloss", [(p, moved(q, -.05 * s, .28, size=.5)) for p, q in drawing(picture)], -.013)
        _between(m, grow(CABINET, -.014), w / 2 - .02, (None, edge, edge, dark, dark, dark, dark, dark, edge, dark))
        _screen(m, ink, glow, w / .66)
        with m.at(0, .189, 1.69, turn=180):
            m.quads(glow, [[(-w / 2 + .03, 0, -.09), (w / 2 - .03, 0, -.09), (w / 2 - .03, 0, .09), (-w / 2 + .03, 0, .09)]], tint=shade(side, .22)), flat(m, glow, [(ink, lay(title, "block", fit=(w - .16, .1), fine=.08))], -.003)
        for u, paint in ((.1, "#d8331f"), (.17, "#f2c22e"), (.24, "#3f9a5a")):
            lathe(m, "plastic", [(.016, 0), (.014, .012), (0, .013)], -u * w / .66, .26, 1.03, 6, limit=60, tint=paint)
        rod(m, "chrome", (.26 * w, .27, 1.02), (.26 * w + .005, .285, 1.1), .006, 4, end="none"), _ball(m, .26 * w + .005, .287, 1.09, .017, "#d8331f", 6)
        box(m, "steel", (-.13, .284, .3), (.13, .296, .62), bevel=0, hide="k", tint="#3a3d42"), m.quads("dark", [[(u + .012, .2975, .48), (u - .012, .2975, .48), (u - .012, .2975, .54), (u + .012, .2975, .54)] for u in (-.05, .05)])


def _screen(m, ink, glow, wide=1.):
    """What moves on a games machine when nobody plays: ten of them coming down on one."""
    on = lambda u, v, up=0.: (u * wide, .137 - .318 * (v - 1.08) + up, v)
    m.quads(glow, [[on(.25, 1.14), on(-.25, 1.14), on(-.25, 1.47), on(.25, 1.47)]], tint="#07182a")
    spots = [(-.2 + .1 * i, 1.41 - .07 * j) for j in range(2) for i in range(5)] + [(.05, 1.17)]
    m.quads(glow, [[on(u + d, v + e, .002) for d, e in ((.022, -.016), (-.022, -.016), (-.022, .016), (.022, .016))] for u, v in spots], tint=ink)


def pinball(m, x=0., y=0., z=0., turn=0., title="HURRICANE", tint="#8a1f2b", field="#2c6e8a", ink="#ffd24a", w=.6, glow="led"):
    """A pinball table, the player's end to +y: a field with lamps under glass, its name lit up at the back. 530 triangles."""
    top = lambda u, v, up=0.: (u, .68 - 1.28 * v, .92 + .1 * v + up)                                         # u across, v from the player's end to the back
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            with m.at(s * (w / 2 - .0125), 0, 0, turn=90 * s):
                line = np.array([(-.62, .62), (.7, .58), (.7, .94), (-.62, 1.04)]) * (s, 1)
                plate(m, "gloss", line[::s], .025, y=-.0125, back=True, tint=tint)
            for a, b in ((.64, .0), (-.56, .0)):
                beam(m, "chrome", (s * (w / 2 - .03), a, 0), (s * (w / 2 - .03), a, .62), .04, .04, bevel=0, tint="silver")
        half = w / 2 - .025
        m.quads("gloss", [[(half, .69, .58), (-half, .69, .58), (-half, .69, .94), (half, .69, .94)], [(-half, -.61, .62), (half, -.61, .62), (half, -.61, 1.04), (-half, -.61, 1.04)]], tint=tint)
        m.quads("dark", [[(-half, .69, .59), (half, .69, .59), (half, -.61, .63), (-half, -.61, .63)][::-1]])
        m.quads("smooth", [[top(half, 0), top(-half, 0), top(-half, 1), top(half, 1)]], tint=field)
        for k, (u, v) in enumerate(((.0, .72), (-.11, .62), (.11, .62), (-.06, .5), (.07, .48))):
            p = top(u, v)
            lathe(m, "gloss", [(.042, 0), (.03, .02), (.042, .03), (0, .034)], *p, 8, limit=50, tint=(ink, "#d8331f", "white")[k % 3])
        m.quads(glow, [[top(u + d * .016, v + e * .012, .002) for d, e in ((1, -1), (-1, -1), (-1, 1), (1, 1))] for u, v in ((-.2, .8), (-.13, .86), (0, .89), (.13, .86), (.2, .8), (-.2, .3), (.2, .3), (-.1, .22), (.1, .22))], tint=ink)
        for s in (-1, 1):
            beam(m, "plastic", top(s * .12, .1, .012), top(s * .03, .055, .012), .022, .018, up=UP, bevel=0, tint="white")
        box(m, "gloss", (-w / 2 - .02, -.66, 1.04), (w / 2 + .02, -.44, 1.72), bevel=0, tint=tint)
        with m.at(0, -.437, 1.38, turn=180):
            m.quads(glow, [[(-w / 2 + .02, 0, -.27), (w / 2 - .02, 0, -.27), (w / 2 - .02, 0, .27), (-w / 2 + .02, 0, .27)]], tint=shade(field, .25))
            flat(m, glow, [(ink, moved(lay(title, "western", fit=(w - .12, .14), fine=.08), 0, .12)), (shade(ink, .5), [[circle(.1, 12, 0, -.1)]]), (ink, [[circle(.07, 12, 0, -.1)]])], -.003)
        rod(m, "chrome", (-w / 2 + .05, .69, .78), (-w / 2 + .05, .75, .78), .01, 5), box(m, "chrome", (-half, .655, .915), (half, .702, .95), bevel=0, tint="silver")


# out of doors --------------------------------------------------------------------------------------------------------

def hoop_board(m, x=0., z=3.05, y=0., tint="white", ink="orange", net=True, post=False, w=1.1):
    """A board with a hoop at z, in the frame of the wall it hangs on, 160 triangles. post=True stands it on a pole of its own, whose foot is on z = 0 and 1.1 behind the
    board, which then looks to -y at y."""
    a, b, c, h, small = x - w / 2, x + w / 2, y - .03, w * .36, min(1., w / 1.1)
    box(m, "gloss", (a, c - .02, z - .12), (b, c, z - .12 + 2 * h), bevel=0, tint=tint)
    lines = [(a, z - .12, b, z - .085), (a, z - .155 + 2 * h, b, z - .12 + 2 * h), (a, z - .085, a + .035, z - .155 + 2 * h), (b - .035, z - .085, b, z - .155 + 2 * h)]
    lines += [(x + u * small, z + p * small, x + v * small, z + q * small) for u, p, v, q in ((-.23, .03, .23, .065), (-.23, .36, .23, .395), (-.23, .065, -.195, .36), (.195, .065, .23, .36))]
    m.quads("gloss", [[(p, c - .0225, q), (r, c - .0225, q), (r, c - .0225, s), (p, c - .0225, s)] for p, q, r, s in lines], tint=ink)
    hoop(m, (x, c - .27, z), (0, 0, 1), .2, .009, "gloss", 12, ink), box(m, "iron", (x - .07, c - .08, z - .05), (x + .07, c - .02, z + .012), bevel=0, tint=ink)
    if net:
        t = np.linspace(0, 2 * math.pi, 9)
        m.grid("net", [np.stack([x + r * np.cos(t), c - .27 + r * np.sin(t), 0 * t + z - d], -1) for d, r in ((.38, .11), (.18, .125), (.01, .197))],
               uv=[[(u / 9 * 1.2, v) for u in range(9)] for v in (0, .25, .45)], tint="white")
    if post:
        tube(m, "steel", [(x, y + 1.1, 0), (x, y + 1.1, z - .9), (x, y + .85, z - .2), (x, y + .03, z + .25)], .055, 8, tint="charcoal"), beam(m, "steel", (x, y + .9, z - .32), (x, y + .01, z + .02), .05, .05, bevel=0, tint="charcoal")
    else:
        bars(m, "bare", [(x + s - .04, z - .2, x + s + .04, z + 2 * h - .04) for s in (-w * .3, w * .3)], c, y, back=True)


def goal(m, x=0., y=0., z=0., turn=0., wide=3., high=2., deep=1., tint="white", net="white", r=.035):
    """A football goal of steel pipe, its mouth to +y and its net let down behind it. 220 triangles; net=None for the bare frame."""
    a = wide / 2
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            rod(m, "gloss", (s * a, 0, 0), (s * a, 0, high), r, 7, tint=tint), rod(m, "gloss", (s * a, -.3 * deep, high), (s * a, -deep, .03), r * .6, 5, tint=tint)
            rod(m, "gloss", (s * a, 0, high), (s * a, -.3 * deep, high), r * .6, 5, tint=tint), rod(m, "gloss", (s * a, 0, .03), (s * a, -deep, .03), r * .6, 5, tint=tint)
        rod(m, "gloss", (-a, 0, high), (a, 0, high), r, 7, tint=tint), rod(m, "gloss", (-a, -deep, .03), (a, -deep, .03), r * .6, 5, tint=tint)
        if net:
            xs = np.linspace(-a, a, 7)
            sag = .1 * np.sin(np.linspace(0, math.pi, 7))
            m.grid("net", [np.stack([xs, 0 * xs - d + sag * k, 0 * xs + h - sag * f], -1) for d, h, k, f in ((0., high, 0, 0), (.3 * deep, high, 0, 1), (.66 * deep, high * .5, -1, 0), (deep, .03, 0, 0))],
                   uv=[[(u * wide / 6, v) for u in range(7)] for v in (0, .3, 1.2, 2.3)], tint=net)
            m.quads("net", [[(s * a, 0, .03), (s * a, -deep, .03), (s * a, -.3 * deep, high), (s * a, 0, high)] for s in (-1, 1)], tint=net)


def volley_net(m, a=(-4.5, 0., 0.), b=(4.5, 0., 0.), high=2.3, drop=.95, tint="charcoal", band="yellow", posts="bare", sag=.07):
    """A net across the sand from post to post, their feet at a and b, with tape along its edges and ropes that hold the posts. 170 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, n = (b - a) / math.dist(a, b), 8
    t = np.linspace(.02, .98, n + 1)
    top = a + (b - a) * t[:, None] + np.array([0, 0, 1.]) * (high - .05 - sag * np.sin(np.pi * t))[:, None]
    low = top - (0, 0, drop)
    far = t * math.dist(a, b)
    m.grid("net", [low + (0, 0, .03), top - (0, 0, .03)], uv=[np.stack([far, 0 * far + v], -1) for v in (0, drop)], tint=tint)
    for line in (top, low):
        m.grid("canvas", [line - (0, 0, .03), line + (0, 0, .03)], tint=band)
    for p, s in ((a, -1), (b, 1)):
        rod(m, posts, p - (0, 0, .3), p + (0, 0, high), .05, 7, tint="brown" if posts == "bare" else None)
        for c in (-.5, .5):
            foot = p + way * s * 1.3 + np.array([-way[1], way[0], 0]) * c
            rod(m, "rope", p + (0, 0, high - .1), foot, .006, 3, end="none"), beam(m, "bare", foot - (0, 0, .1), foot + (0, 0, .12), .03, .03, bevel=0)


def swings(m, x=0., y=0., z=0., turn=0., n=2, high=2.2, tint="#3f7fa0", seat="#1f2022", sway=8.):
    """Swings on a frame of steel pipe, along x, one of them still moving: 90 triangles and 70 a seat."""
    a = n * .62 + .25
    with m.at(x, y, z, turn):
        rod(m, "gloss", (-a - .08, 0, high), (a + .08, 0, high), .035, 7, tint=tint)
        for s in (-1, 1):
            for c in (-1, 1):
                rod(m, "gloss", (s * a, 0, high), (s * (a + .22), c * .8, 0), .03, 6, end="none", tint=tint)
            rod(m, "gloss", (s * (a + .12), -.44, high * .45), (s * (a + .12), .44, high * .45), .022, 5, end="none", tint=tint)
        for k in range(n):
            with m.at((k - (n - 1) / 2) * 1.24, 0, high, tip=m.rnd(-sway, sway) * (k == 0)):
                _seat(m, high, seat)


def _seat(m, high, paint):
    """A swing's seat of belting on its two chains, hung from the origin."""
    bow = np.array([(-.22, .46), (0, .41), (.22, .46)])
    m.both("plastic", [[(u, c, v - high) for u, v in bow] for c in (-.08, .08)], thick=.015, tint=paint)
    for s in (-1, 1):
        rod(m, "iron", (s * .24, 0, 0), (s * .22, 0, .45 - high), .006, 4, end="none", tint="silver")
        tube(m, "plastic", [(u, s * .08, v - high - .0075) for u, v in bow], .011, 4, tint=paint)
        m.quads("plastic", [[(s * u, s * c, v - high) for u, c, v in ((.2233, -.08, .4454), (.2233, .08, .4454), (.22, .08, .46), (.22, -.08, .46))]], tint=paint)


def seesaw(m, x=0., y=0., z=0., turn=0., long=2.8, tint="#c1463a", frame="#3f7fa0", down=1):
    """A seesaw along x, the end on the side of down (1 or -1) on the ground. 200 triangles."""
    h, tilt = .5, math.degrees(math.asin(min(.9, .46 / (long / 2))))
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            rod(m, "gloss", (-.28, s * .2, 0), (0, s * .2, h), .025, 6, tint=frame), rod(m, "gloss", (.28, s * .2, 0), (0, s * .2, h), .025, 6, end="none", tint=frame)
        rod(m, "gloss", (0, -.24, h), (0, .24, h), .03, 7, tint=frame)
        with m.at(0, 0, h + .03, lean=tilt * down):
            box(m, "paint", (-long / 2, -.13, 0), (long / 2, .13, .045), bevel=.006, tint=tint)
            for s in (-1, 1):
                u = s * (long / 2 - .42)
                tube(m, "gloss", [(u, -.1, .04), (u, -.1, .22), (u, .1, .22), (u, .1, .04)], .012, 5, end="none", tint=frame)
