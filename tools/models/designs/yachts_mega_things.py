"""What only Force Majeure has: a grand piano out of doors, a laid table for eight, a round hot tub, loungers, a folding crane, a bar that glows."""
import math

import numpy as np

from parts import barroom, furniture_light, marine, resort
from shop.outline import rounded, wound
from shop.solids import box, lathe, plate, rod, tube

from . import yachts_form as form

WHITE = form.WHITE


def grand(m, x, y, z, turn=0., tint="#111214"):
    """A concert grand with its lid up, the keys to -y, a long stool before it. 500 triangles."""
    rim = np.array([(-.75, 0), (.75, 0), (.75, .55), (.72, .95), (.5, 1.25), (.3, 1.55), (.12, 2.0), (-.15, 2.25), (-.5, 2.25), (-.72, 2.05), (-.75, 1.7)])
    with m.at(x, y, z, turn):
        body = marine.soft_corners(rim, .09, 2)
        marine.slab(m, "gloss", body, .98, .3, .012, tint=tint)
        marine.slab(m, "brass", form.grow(wound(body), -.09)[3:], .984, .01, .002, under=False, tint="#b98f45")
        with m.at(-.75, 0, 1.0, lean=-38):                        # the lid, hinged on the long straight side
            lid = [(0, .5), (1.45, .5), (1.45, .95), (1.2, 1.25), (1.0, 1.55), (.84, 2.0), (.58, 2.22), (.2, 2.22), (0, 2.0)]
            marine.slab(m, "gloss", marine.soft_corners(lid, .08, 2), .03, .03, .006, tint=tint)
        rod(m, "gloss", (.6, .9, .97), (.38, .95, 1.86), .012, 5, tint=tint)
        box(m, "gloss", (-.7, -.13, .62), (.7, .04, .72), .012, tint=tint)
        m.quads("gloss", [[(-.62, -.12, .726), (.62, -.12, .726), (.62, .02, .726), (-.62, .02, .726)]], tint="#f3efe2")
        for k in range(36):
            if k % 7 not in (2, 6):
                a = -.62 + (k + .72) * 1.24 / 36
                box(m, "gloss", (a, -.04, .726), (a + .02, .02, .742), 0, hide="bf", tint="black")
        box(m, "gloss", (-.36, .1, 1.02), (.36, .13, 1.28), .006, tint=tint)
        for a, b in ((-.6, .15), (.6, .15), (-.3, 1.9)):
            lathe(m, "gloss", [(.03, 0), (.045, .06), (.04, .3), (.075, .68)], a, b, 0, 8, tint=tint)
        box(m, "canvas", (-.42, -.82, .44), (.42, -.45, .52), .03, tint="#8f2f2c")
        for a in (-.36, .36):
            rod(m, "gloss", (a, -.63, 0), (a, -.63, .45), .025, 6, tint=tint)


def glasses(m, spots, z):
    """Wine glasses, some of them not finished. 70 triangles each."""
    for k, (x, y) in enumerate(spots):
        lathe(m, "smoked", [(.034, 0), (.005, .008), (.005, .09), (.036, .125), (.04, .17), (.033, .21), (.03, .208), (.036, .168), (0, .13)], x, y, z, 7, limit=60, tint=(.55, .6, .62))
        if k % 3:
            lathe(m, "gloss", [(.036, .128), (.038, .15), (0, .151)], x, y, z, 7, tint=("#7c1626", "#e3c25c")[k % 2])


def table(m, x, y, z, turn=0., long=3.1, seats=3):
    """A long table laid for eight: plates, glasses, candles, a bowl of lemons; chairs of cord, one pushed back. 2,600 triangles."""
    with m.at(x, y, z, turn):
        marine.slab(m, "gloss", rounded(long, 1.15, .2, 4), .75, .05, .015, tint=form.WOOD)
        for s in (-1, 1):
            _leg(m, s * long * .3)
        places = [(s, k) for s in (-1, 1) for k in np.linspace(-.5, .5, seats) * (long - 1.)]
        _seats(m, long, places)
        glasses(m, [(k + .16, s * .24) for s, k in places], .75)
        resort.fruit_bowl(m, 0, 0, .75, "lemon", 7, .17)
        for k in (-.55, .5):
            lathe(m, "brass", [(.05, 0), (.015, .02), (.012, .2), (.025, .22), (0, .22)], k, 0, .75, 7), rod(m, "gelcoat", (k, 0, .96), (k, 0, 1.2), .011, 5, tint="white")
            lathe(m, "led", [(0, 0), (.009, .015), (0, .045)], k, 0, 1.2, 5, tint="#ffcf7a")


def _seats(m, long, places):
    """A plate and a chair for everyone, and one at either end."""
    for s, k in places:
        lathe(m, "gelcoat", [(.07, 0), (.14, .014), (.135, .016), (.06, .008), (0, .008)], k, s * .38, .75, 10, limit=60, tint="white")
        chair(m, k + m.rnd(-.05, .05), s * (.78 + (.25 if m.chance(.25) else 0)), 0, 180 if s > 0 else 0)
    for s in (-1, 1):
        chair(m, s * (long / 2 + .3), 0, 0, 90 * s)
        lathe(m, "gelcoat", [(.07, 0), (.14, .014), (.135, .016), (.06, .008), (0, .008)], s * (long / 2 - .26), 0, .75, 10, limit=60, tint="white")


def _leg(m, x):
    with m.at(x, 0, 0):
        marine.pod(m, "gelcoat", [(0, .16, .36, 0, 4), (.05, .06, .2, 0, 4), (.66, .06, .2, 0, 4), (.7, .16, .36, 0, 4)], 10, tint=WHITE)


def chair(m, x, y, z, turn=0., pad="#d9cdb4", tint="#3a2a1e"):
    """A dining chair with a round back of cord, looking to +y. 190 triangles."""
    with m.at(x, y, z, turn):
        for a, b in ((-.2, .18), (.2, .18), (-.19, -.19), (.19, -.19)):
            rod(m, "gloss", (a * 1.1, b * 1.1, 0), (a, b, .44), .014, 5, tint=tint)
        marine.slab(m, "canvas", rounded(.48, .46, .12, 3), .49, .07, .025, tint=pad)
        t = np.radians(np.linspace(185, 355, 8))
        ring = np.stack([.25 * np.cos(t), .04 + .27 * np.sin(t)], -1)
        m.both("wicker", np.stack([np.insert(ring, 2, h, 1) for h in (.52, .78)]), tint="#b99a6b")
        tube(m, "gloss", np.insert(ring * 1.02, 2, .79, 1), .014, 5, tint=tint)


def lounger(m, x, y, z, turn=0., pad="#d9cdb4", towel=None):
    """A low sun bed on a teak frame, its foot to +y. 200 triangles."""
    with m.at(x, y, z, turn):
        box(m, "gloss", (-.33, -.95, .16), (.33, .98, .22), .012, tint=form.WOOD)
        for a in (-.27, .27):
            for b in (-.8, .82):
                rod(m, "gloss", (a, b, 0), (a, b, .17), .022, 5, tint=form.WOOD)
        box(m, "canvas", (-.32, -.2, .22), (.32, .97, .31), .035, hide="b", tint=pad)
        with m.at(0, -.2, .23, tip=-34):
            box(m, "canvas", (-.32, -.78, 0), (.32, 0, .09), .035, tint=pad), box(m, "canvas", (-.2, -.72, .09), (.2, -.46, .16), .03, hide="b", tint=WHITE)
        if towel:
            box(m, "canvas", (-.24, .3, .305), (.24, 1.0, .322), .006, hide="b", tint=towel)


def tub(m, x, y, z, r=1.15):
    """A hot tub in a round of teak, lit from below, the water never still. 620 triangles."""
    with m.at(x, y, z):
        lathe(m, "gelcoat", [(r + .32, 0), (r + .32, .5), (r + .26, .58), (r + .05, .6), (r, .57), (r - .12, .2), (0, .2)], seg=30, limit=40, tint=WHITE)
        t = np.linspace(0, 2 * math.pi, 31)
        ring = lambda v, h: np.column_stack([v * np.cos(t), v * np.sin(t), np.full(31, h)])
        m.grid("teak", np.stack([ring(r + .25, .592), ring(r + .04, .606)]), uv=np.stack([np.stack([t * r, np.full(31, v)], -1) for v in (0, .22)]))
        k = np.linspace(0, 1, 5)
        water = np.stack([ring(r * .99 * (1 - v), .5) + np.column_stack([0 * t, 0 * t, .018 * np.sin(t * 5 + v * 9) * v]) for v in k])
        m.grid("led", water, tint="#3fa9bd")
        for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
            lathe(m, "gelcoat", [(.1, 0), (.06, .025), (0, .03)], r * .62 * math.cos(a), r * .62 * math.sin(a), .5, 7, limit=60, tint="white")


def fountain(m, x, y, z):
    """A tower of champagne glasses on a round table with a cloth; one is missing out of the second row. 2,300 triangles."""
    with m.at(x, y, z):
        lathe(m, "canvas", [(.5, .0), (.46, .4), (.46, .74), (.44, .76), (0, .76)], seg=22, limit=40, tint="#efeae0")
        for row in range(4):
            n, high = 4 - row, .76 + .2 * row
            for a in range(n):
                for b in range(n - a):
                    if (row, a, b) != (1, 2, 0):
                        glasses(m, [((a + b / 2 - (n - 1) / 2) * .125, (b - (n - 1) / 3) * .108)], high)
        for a in (.33, 2.6, 4.4):
            lathe(m, "smoked", [(.04, 0), (.042, .2), (.015, .28), (.016, .33), (0, .33)], .34 * math.cos(a), .34 * math.sin(a), .76, 8, tint=(.05, .12, .06))


def mirrors(m, x, y, z, r=.34, rows=13):
    """A mirror ball whose glasses are as small as they should be, each catching something else. 1,000 triangles."""
    with m.at(x, y, z):
        t = np.linspace(-math.pi / 2, math.pi / 2, rows + 1)
        for a, b in zip(t, t[1:]):
            n = max(5, int(2 * math.pi * math.cos((a + b) / 2) / (math.pi / rows)))
            c = np.linspace(0, 2 * math.pi, n + 1)
            p = lambda v, h: (r * math.cos(h) * math.cos(v), r * math.cos(h) * math.sin(v), r * math.sin(h))
            net = [[p(u, a), p(v, a), p(v, b), p(u, b)] for u, v in zip(c, c[1:])]
            m.quads("chrome", net, tint=np.repeat(np.array([[.8, .84, .9]]) * m.dice.uniform(.3, 1.15, (n, 1)).clip(0, 1), 4, 0))
        rod(m, "steel", (0, 0, r), (0, 0, r + .32), .006, 4, end="none", tint="charcoal")


def crane(m, x, y, z, turn=0., tint=WHITE):
    """A folding crane: a post, a knuckled arm along the deck, its hook made fast. 400 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "gelcoat", [(.2, 0), (.2, .05), (.14, .09), (.13, .85), (.16, .9), (.16, 1.0), (0, 1.02)], seg=12, tint=tint)
        for a, b, w in (((-.1, 0, 1.1), (1.5, 0, 1.28), .17), ((1.45, 0, 1.28), (2.5, 0, 1.05), .12)):
            form.beam(m, "gelcoat", a, b, w, w * 1.3, bevel=.02, tint=tint, vary=0)
        rod(m, "chrome", (.12, 0, .5), (.9, 0, 1.12), .035, 7, tint="silver")
        lathe(m, "steel", [(.05, 0), (.05, .1), (0, .11)], 2.45, 0, .82, 7, tint="charcoal"), rod(m, "steel", (2.45, 0, .9), (2.45, 0, 1.05), .008, 4)


def bar(m, x, y, z, turn=0., wide=2.6, glow="#ffb56b"):
    """A bar whose front glows: a marble top, bottles on it in ice, three stools before it at -y. 1,100 triangles."""
    with m.at(x, y, z, turn):
        marine.pod(m, "gelcoat", [(0, wide / 2 - .1, .28, 0, 7), (.1, wide / 2 - .08, .3, 0, 7), (1.02, wide / 2, .34, 0, 7)], 26, tint=WHITE)
        for h in (.2, .46, .72):
            m.quads("led", [[(-wide / 2 + .25, -.345 - .012 * h, h), (wide / 2 - .25, -.345 - .012 * h, h), (wide / 2 - .25, -.348 - .012 * h, h + .035), (-wide / 2 + .25, -.348 - .012 * h, h + .035)]], tint=glow)
        marine.slab(m, "marble", rounded(wide + .16, .82, .2, 4), 1.07, .05, .014)
        barroom.drinks(m, [(-wide * .3, -.2), (-wide * .1, -.24), (wide * .22, -.15)], 1.07)
        resort.wine_cooler(m, wide * .36, .05, 1.07, glasses=0)
    for k in (-.8, 0, .8):
        with m.at(x, y, z, turn):
            furniture_light.stool(m, k * wide * .36, -.75, 0, .76, tint="#d9cdb4", legs="silver")
