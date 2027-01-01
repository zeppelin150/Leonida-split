"""What stands in the sixteen wide rooms of pictures/halls.py: cold cases, tills, glass counters, mirrors, barber's chairs, boards, tanks, paintings,
wine glasses. Made to be seen from five metres off, through a window. Everything faces -y.
"""
import math

import numpy as np

from parts.rooms import bottle, legs, sheet
from shop.solids import beam, box, lathe, rod, tube

FRUITY = ("orange", "lime", "red", "royal", "aqua", "butter", "coral", "green")
SWEETS = ("pink", "#e9dcae", "#8a5a3a", "aqua", "#f0a7a0", "#b9d48a", "white", "#f2b84a", "lilac")


def fridge(m, x, y, wide=.96, head="red", band="white"):
    """An upright cold case with its light on, full of bottles and tins."""
    for a, b in ((x, x + .05), (x + wide - .05, x + wide)):
        box(m, "gloss", (a, y, 0), (b, y + .7, 2.1), bevel=.006, tint="white")
    box(m, "gloss", (x, y - .01, 0), (x + wide, y + .7, .24), bevel=.01, tint="charcoal")
    box(m, "gloss", (x, y - .03, 1.84), (x + wide, y + .7, 2.12), bevel=.015, tint=head)
    sheet(m, "plastic", x + .08, x + wide - .08, 1.92, 2.04, y - .034, band)
    sheet(m, "set_cold", x + .05, x + wide - .05, .24, 1.84, y + .55, "white")
    for k in range(5):
        z = .3 + k * .31
        box(m, "chrome", (x + .05, y + .05, z - .012), (x + wide - .05, y + .5, z), bevel=0, tint="silver")
        at, paint = x + .07, m.pick(FRUITY)
        while at < x + wide - .13:
            if m.chance(.22):
                paint = m.pick(FRUITY)
            if k % 2:
                at += bottle(m, at, y + .12, z, .25, 12, paint)
            else:
                lathe(m, "gloss", [(.03, 0), (.033, .01), (.033, .11), (.027, .12), (0, .12)], at + .033, y + .12, z, 12, tint=paint)
                at += .072
    beam(m, "chrome", (x + wide * .5, y - .01, .24), (x + wide * .5, y - .01, 1.84), .03, .02, up=(0, -1, 0), tint="silver")


def till(m, x, y, z, tint="charcoal"):
    """A cash register with its little screen, and a card reader."""
    box(m, "plastic", (x - .19, y - .18, z), (x + .19, y + .2, z + .1), bevel=.01, tint=tint)
    with m.at(x, y + .05, z + .1, tip=-20):
        box(m, "plastic", (-.15, -.02, .06), (.15, .02, .3), bevel=.01, tint=tint)
        sheet(m, "set_screen", -.13, .13, .08, .28, -.022, "gunmetal")
    box(m, "plastic", (x + .3, y - .1, z), (x + .38, y + .04, z + .06), bevel=.006, tint="slate")


def showcase(m, x0, x1, y, high=1.02, deep=.5, tint="varnish", stuff="varnish", glow="set_lit", goods=None):
    """A glass counter with a light in it. goods(m, x, y, z) puts one thing down."""
    box(m, stuff, (x0, y, 0), (x1, y + deep, .42), bevel=.008, tint=None if stuff == tint else tint)
    sheet(m, glow, x0 + .03, x1 - .03, .45, high - .06, y + deep - .03, "white")
    box(m, "smooth", (x0 + .02, y + .02, .42), (x1 - .02, y + deep - .04, .44), bevel=0, tint="bone")
    box(m, "chrome", (x0, y, high - .04), (x1, y + deep, high), bevel=.004, tint="silver")
    for x in np.linspace(x0, x1, max(2, round((x1 - x0) / .9) + 1)):
        beam(m, "chrome", (x, y + .01, .42), (x, y + .01, high - .03), .022, .02, up=(0, -1, 0), tint="silver")
    for z in (.44, .72):
        if z > .5:
            box(m, "smooth", (x0 + .02, y + .1, z - .01), (x1 - .02, y + deep - .05, z), bevel=0, tint="sky")
        for x in np.arange(x0 + .1, x1 - .08, .13) if goods else ():
            goods(m, x + m.rnd(-.02, .02), y + .14, z)


def trinket(m, x, y, z):
    """A watch on its cushion, or a ring box."""
    if m.chance(.5):
        lathe(m, "canvas", [(.045, 0), (.04, .07), (0, .075)], x, y, z, 10, tint=m.pick(("navy", "white", "plum")))
        with m.at(x, y - .03, z + .075, tip=35):
            lathe(m, "brass", [(0, 0), (.026, 0), (.026, .012), (0, .013)], 0, 0, 0, 14, tint="gold")
    else:
        box(m, "canvas", (x - .04, y - .04, z), (x + .04, y + .03, z + .035), bevel=.006, tint=m.pick(("oxblood", "navy", "bone")))
        lathe(m, "brass", [(.016, 0), (.018, .008), (.012, .016), (0, .02)], x, y, z + .035, 10, tint="gold")


def cigar_box(m, x, y, z):
    box(m, "ply", (x - .1, y - .07, z), (x + .1, y + .07, z + .062), bevel=.003, tint=m.pick(("#e0b478", "#c99658", "#b98248", "#d8c090", "#8d5a34")), vary=.1)
    sheet(m, "smooth", x - .035, x + .035, z + .014, z + .048, y - .072, m.pick(("brick", "gold", "green", "bone", "oxblood")))


def pastries(m, x0, x1, y, z, high=.42, deep=.42):
    """A case of cakes that stands on a counter."""
    sheet(m, "set_lit", x0 + .02, x1 - .02, z + .02, z + high - .03, y + deep - .02, "white")
    for a in (x0, x1 - .03):
        box(m, "chrome", (a, y, z), (a + .03, y + deep, z + high), bevel=.004, tint="silver")
    box(m, "chrome", (x0, y, z + high - .03), (x1, y + deep, z + high), bevel=.006, tint="silver")
    for k, at in enumerate((z + .01, z + .2)):
        box(m, "smooth", (x0 + .03, y + .06, at - .008), (x1 - .03, y + deep - .05, at), bevel=0, tint="white")
        for x in np.arange(x0 + .14, x1 - .1, .19):
            r, tint = m.rnd(.05, .075), m.pick(SWEETS)
            lathe(m, "smooth", [(r * 1.2, 0), (r * 1.25, .01), (r, .012), (r, .055), (r * .9, .07), (0, .072)], x, y + .17, at, 18, tint=tint)
            lathe(m, "gloss", [(.014, 0), (.018, .012), (0, .028)], x, y + .17, at + .07, 9, tint="red")


def pool_of_light(m, x, y, z, tint="charcoal", tip=35, power=16, colour=(1., .8, .58)):
    """A spotlight on a rail, and what it throws."""
    with m.at(x, y, z, tip=tip):
        lathe(m, "gloss", [(.055, -.16), (.06, -.15), (.06, 0), (.045, .02), (0, .02)], seg=14, tint=tint)
        lathe(m, "set_bulb", [(.05, -.15), (0, -.145)], seg=14, tint="white")
    m.bulbs.append((x, y, z - .2, power, colour))


def painting(m, x, z, wide, high, y, kind=0, wood="white"):
    """A large canvas: a sea with a sun, blocks of colour, a fish, palms against the evening."""
    box(m, "gloss", (x - wide / 2 - .03, y - .05, z - high / 2 - .03), (x + wide / 2 + .03, y, z + high / 2 + .03), bevel=.006, hide="f", tint=wood)
    a, b, c, d = x - wide / 2, x + wide / 2, z - high / 2, z + high / 2
    PICTURES[kind % len(PICTURES)](m, a, b, c, d, y - .055)


def _disc(m, x, y, z, r, tint, squash=1.):
    t = np.linspace(0, 2 * np.pi, 25)[:-1]
    m.put("smooth", [(x + r * math.cos(k), y, z + r * squash * math.sin(k)) for k in t], [(0, k, k + 1) for k in range(1, 23)], np.repeat([[0, -1., 0]], 24, 0), np.zeros((24, 2)), tint=tint)


def _sea(m, a, b, c, d, y):
    h = d - c
    for k, ink in enumerate(("#1f4d6b", "#2b7f8d", "#58b3ad", "#f2c98b", "#ee8f62", "#d8545a")):
        sheet(m, "smooth", a, b, c + h * k / 6, c + h * (k + 1) / 6, y, ink)
    _disc(m, (a + b) / 2, y - .003, c + h * .56, h * .15, "#fbe9a8")
    for k in range(5):
        at, wide = c + h * (.05 + .085 * k), (b - a) * (.1 + .05 * k)
        sheet(m, "smooth", (a + b) / 2 - wide / 2, (a + b) / 2 + wide / 2, at, at + h * .02, y - .003, "#fbe9a8")


def _blocks(m, a, b, c, d, y):
    w, h = b - a, d - c
    sheet(m, "smooth", a, b, c, d, y, "#f1e7d2")
    for k in range(13):
        x, z, p, q = m.rnd(.03, .72), m.rnd(.03, .72), m.rnd(.14, .25), m.rnd(.12, .25)
        sheet(m, "smooth", a + w * x, a + w * (x + p), c + h * z, c + h * (z + q), y - .002 - .001 * k, m.pick(("coral", "teal", "mustard", "navy", "pink", "#1e8f86", "white")))


def _fish(m, a, b, c, d, y):
    w, h, x, z = b - a, d - c, (a + b) / 2, (c + d) / 2
    sheet(m, "smooth", a, b, c, d, y, "#2aa59c")
    _disc(m, x - w * .04, y - .003, z, w * .3, "#f4b63f", .5)
    m.put("smooth", [(x + w * .2, y - .004, z), (x + w * .42, y - .004, z + h * .2), (x + w * .36, y - .004, z), (x + w * .42, y - .004, z - h * .2)], [(0, 3, 2), (0, 2, 1)], np.repeat([[0, -1., 0]], 4, 0), np.zeros((4, 2)), tint="#e0562f")
    for k in range(4):
        sheet(m, "smooth", x - w * (.12 - .07 * k), x - w * (.095 - .07 * k), z - h * .15, z + h * .15, y - .005, "#e0562f")
    _disc(m, x - w * .24, y - .006, z + h * .04, w * .025, "navy")


def _palms(m, a, b, c, d, y):
    w, h = b - a, d - c
    for k, ink in enumerate(("#3a2450", "#7a3566", "#d0566a", "#f08a5d", "#f7c56b")):
        sheet(m, "smooth", a, b, d - h * (k + 1) / 5, d - h * k / 5, y, ink)
    for share, tall in ((.3, .74), (.62, .55), (.8, .66)):
        x, top = a + w * share, c + h * tall
        beam(m, "smooth", (x - w * .04, y - .004, c), (x, y - .004, top), w * .02, .002, up=(0, -1, 0), bevel=0, tint="#1d1526")
        for t in np.arange(-.3, 3.6, .55):
            beam(m, "smooth", (x, y - .005, top), (x + w * .15 * math.cos(t), y - .005, top + w * .1 * math.sin(t) - w * .02), w * .028, .002, up=(0, -1, 0), bevel=0, tint="#1d1526")


PICTURES = (_sea, _blocks, _fish, _palms)


def surfboard(m, x, y, high=2.05, tint="white", stripe="coral", lean=0.):
    """A board stood up on its tail against the wall."""
    t = np.linspace(0, 1, 22)
    half = .25 * np.sin(np.pi * np.clip(t * .96 + .03, 0, 1) ** .82) ** .55
    with m.at(x, y, .03, lean=lean):
        rows = [np.stack([side * half, np.full(22, -.03 * bulge), t * high], -1) for side, bulge in ((-1, 0), (-.8, 1), (0, 1.4), (.8, 1), (1, 0))]
        m.grid("gelcoat", np.array(rows)[:, ::1].transpose(1, 0, 2), tint=tint)
        for side, ink in ((-.1, stripe), (.1, stripe)):
            line = [(side * half[k] - .012, -.045, t[k] * high) for k in range(1, 21)], [(side * half[k] + .012, -.045, t[k] * high) for k in range(1, 21)]
            m.grid("gelcoat", np.array(line).transpose(1, 0, 2), tint=ink)


def wetsuit(m, x, y, z, tint="charcoal", band="aqua"):
    """A diving suit on a hanger, turned a little so that one sees its front: shoulders, arms, legs, a coloured chest."""
    with m.at(x, y, z, turn=m.rnd(38, 62)):
        for s in (-1, 1):
            lathe(m, "rubber", [(.0, -1.2), (.05, -1.19), (.058, -.9), (.078, -.55), (.07, -.5)], s * .085, 0, 0, 10, tint=tint)
            tube(m, "rubber", [(s * .16, 0, -.05), (s * .25, 0, -.14), (s * .27, 0, -.4), (s * .26, -.01, -.68)], .045, 9, tint=tint)
        box(m, "rubber", (-.18, -.075, -.56), (.18, .075, -.02), bevel=.06, tint=tint)
        box(m, "rubber", (-.15, -.082, -.34), (.15, -.06, -.1), bevel=.01, tint=band)
        lathe(m, "rubber", [(.085, -.04), (.06, .02), (.05, .04), (0, .03)], 0, 0, 0, 12, tint=tint)
        tube(m, "chrome", [(0, 0, .03), (0, 0, .1), (.03, 0, .13), (0, 0, .15)], .005, 6, tint="silver")


def tank(m, x, y, tint="yellow"):
    """A diver's air tank with its valve."""
    lathe(m, "gloss", [(.085, 0), (.09, .02), (.09, .55), (.07, .62), (.03, .66), (.03, .7), (0, .7)], x, y, 0, 18, tint=tint)
    lathe(m, "rubber", [(.096, 0), (.1, .06), (.09, .07)], x, y, 0, 18, tint="charcoal")
    rod(m, "chrome", (x - .06, y, .72), (x + .06, y, .72), .018, 8, tint="silver")


def barber_chair(m, x, y, tint="red", turn=0.):
    """A barber's chair from the 1950s: round foot, chrome arms, a headrest."""
    with m.at(x, y, 0, turn=turn):
        lathe(m, "chrome", [(.3, 0), (.31, .03), (.24, .06), (.08, .09), (.07, .42), (0, .42)], seg=24, tint="silver")
        box(m, "canvas", (-.27, -.28, .44), (.27, .26, .58), bevel=.05, tint=tint)
        with m.at(0, .26, .58, tip=-12):
            box(m, "canvas", (-.25, -.06, 0), (.25, .06, .58), bevel=.05, tint=tint)
            box(m, "canvas", (-.14, -.05, .64), (.14, .05, .82), bevel=.04, tint=tint)
        for s in (-1, 1):
            box(m, "gloss", (s * .33 - .04, -.24, .72), (s * .33 + .04, .24, .77), bevel=.015, tint="white")
            tube(m, "chrome", [(s * .31, -.2, .5), (s * .33, -.22, .72), (s * .33, .2, .72), (s * .31, .24, .5)], .016, 8, tint="silver")
        tube(m, "chrome", [(-.2, -.3, .48), (-.19, -.5, .2), (.19, -.5, .2), (.2, -.3, .48)], .016, 8, tint="silver")
        box(m, "chrome", (-.2, -.56, .18), (.2, -.44, .2), bevel=.004, tint="silver")


def mirror(m, x, z, wide, high, y, wood="white", bulbs=True):
    """A mirror with bulbs down both sides. What it shows is a light grey-blue room."""
    box(m, "gloss", (x - wide / 2, y - .05, z - high / 2), (x + wide / 2, y, z + high / 2), bevel=.01, hide="f", tint=wood)
    sheet(m, "set_glass", x - wide / 2 + .07, x + wide / 2 - .07, z - high / 2 + .05, z + high / 2 - .05, y - .054, "white")
    sheet(m, "smooth", x - wide * .1, x + wide * .05, z - high / 2 + .05, z + high * .1, y - .057, "#8ca3a5")
    for s in (-1, 1) if bulbs else ():
        for k in np.linspace(z - high * .38, z + high * .38, 5):
            lathe(m, "set_bulb", [(0, 0), (.02, .006), (.026, .025), (.015, .045), (0, .05)], x + s * (wide / 2 - .03), y - .09, k - .025, 10)


def goblet(m, x, y, z, high=.19, tint="sky"):
    lathe(m, "set_clear", [(.034, 0), (.005, .006), (.004, high * .45), (.03, high * .55), (.036, high * .78), (.028, high)], x, y, z, 14, tint=tint, fade=.45)


def post(m, x, y, high=.95):
    """A brass post for a rope that keeps a queue in line."""
    lathe(m, "brass", [(.16, 0), (.16, .02), (.03, .05), (.022, .1), (.022, high - .08), (.045, high - .06), (.045, high - .02), (0, high)], x, y, 0, 18, tint="gold")


def clock(m, x, z, y, r=.19, wood="charcoal"):
    with m.facing((x, y, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "gloss", [(r, 0), (r, .05), (r - .02, .05), (r - .025, .035), (0, .035)], seg=32, tint=wood)
        lathe(m, "smooth", [(r - .025, .036), (0, .037)], seg=32, tint="white")
    for a, long in ((.6, .55), (2.4, .8)):
        beam(m, "smooth", (x, y - .042, z), (x + r * long * math.sin(a), y - .042, z + r * long * math.cos(a)), .012, .002, up=(0, -1, 0), bevel=0, tint="charcoal")


def cabinet(m, x0, x1, y, high=.9, deep=.5, tint="white", top="marble", doors=None, stuff="gloss"):
    """A counter or a row of cupboards with handles."""
    box(m, stuff, (x0, y, .08), (x1, y + deep, high - .04), bevel=.004, tint=tint)
    box(m, top, (x0 - .02, y - .03, high - .04), (x1 + .02, y + deep, high), bevel=.008)
    n = doors or max(1, round((x1 - x0) / .5))
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n + .012, x0 + (x1 - x0) * (k + 1) / n - .012
        box(m, stuff, (a, y - .016, .1), (b, y, high - .07), bevel=.006, tint=tint)
        rod(m, "chrome", (b - .05, y - .035, high * .55), (b - .05, y - .035, high * .75), .006, 6, tint="silver")


def waiting(m, x, y, n=3, tint="royal", turn=0.):
    """Chairs bolted to one rail."""
    with m.at(x, y, 0, turn=turn):
        for k in range(n):
            c = (k - (n - 1) / 2) * .56
            box(m, "plastic", (c - .24, -.22, .42), (c + .24, .2, .46), bevel=.018, tint=tint)
            with m.at(c, .2, .5, tip=-10):
                box(m, "plastic", (-.23, -.018, 0), (.23, .018, .42), bevel=.016, tint=tint)
        half = n * .28
        beam(m, "chrome", (-half, 0, .39), (half, 0, .39), .05, .04, tint="silver")
        for s in (-1, 1):
            legs(m, s * (half - .2), 0, .1, .44, .4, .035, "chrome", "silver")


def ball(m, x, y, z, r=.24):
    """A mirror ball, its little panes each in a light of its own."""
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 29), np.linspace(.02, np.pi - .02, 15))
    p = np.stack([x + r * np.sin(v) * np.cos(u), y + r * np.sin(v) * np.sin(u), z + r * np.cos(v)], -1)
    for i in range(14):
        for j in range(28):
            q = [p[i + 1, j], p[i + 1, j + 1], p[i, j + 1], p[i, j]]
            m.quads("set_bulb" if m.chance(.1) else "chrome", [q], tint=m.pick(("silver", "sky", "pink", "white", "slate")), vary=.15)
    rod(m, "chrome", (x, y, z + r), (x, y, z + r + .5), .006, 6)
