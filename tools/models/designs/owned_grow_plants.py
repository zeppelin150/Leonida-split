"""The rows: four tables of plants at four ages, the lamps over them, the water that reaches each pot by its own thin pipe, and bunches hung up to dry.

The plants have leaves like narrow hands. Each age is drawn once and copied.
"""
import math

import numpy as np

from parts.leaves import cards, stalk
from shop.mesh import Model
from shop.solids import box, lathe, rod, tube

ROWS = (-3.6, .3, 4.2, 8.1)
Y0, Y1, TOP = -7.6, 7.4, .72                                   # the tables: from, to, and the rim of their trays
PINK, WHITE, FRESH = "#ff4fb4", "#ffe9c8", (1., 1., .8)
SPOTS = [Y0 + .45 + .85 * k for k in range(17)]


def rows(m):
    young, grown, ripe = kit(7, .5, 4, 0), kit(8, .8, 5, 0), kit(9, 1.05, 6, 9)
    for k, (x, sort) in enumerate(zip(ROWS, (young, grown, ripe, ripe))):
        table(m, x), water(m, x), lights(m, x, PINK if k in (0, 2) else WHITE, k < 2, ((0, 2), (1, 3), (1, 3), (0, 2, 3))[k])
        spots = [(x + dx, y + .1 * s, TOP - .2, m.rnd(0, 360), m.rnd(.88, 1.12)) for y in SPOTS for s, dx in ((-1, -.32), (1, .32))]
        m.place(sort, spots, vary=.05), m.place(pot(), [(*s[:3], s[3], 1.) for s in spots])
        if k > 1:
            net(m, x)
    drying(m)


def kit(seed, high, tiers, buds):
    """One plant standing at 0, 0 with its foot .2 under the rim of the tray: a stem, tiers of leaves with narrow fingers that hang a little, small growth between them, and if it is
    ripe, its flowers."""
    k = Model("plant", seed)
    foot, middle = .2, .2 + high * .4
    stalk(k, "stem", [(0, 0, foot), (.01, 0, foot + high * .5), (0, .01, foot + high)], .011, .4, 4)
    for t in range(tiers):
        z, reach = foot + high * (.14 + .8 * t / tiers), high * (.46 - .28 * t / tiers)
        a = np.arange(4) * math.pi / 2 + t * .8 + k.dice.uniform(-.25, .25, 4)
        side = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        long = reach * k.dice.uniform(.85, 1.15, 4) + .14
        cards(k, "hemp", side * .01 + (0, 0, z), side + (0, 0, .75), -side * .75 + (0, 0, 1.), long, droop=1.1, rows=2 if t < 3 else 1, tone=k.rnd(1., 1.25), tint=FRESH, centre=(0, 0, middle), both=True)
        for turn, share, lift in ((.8, .78, 1.1), (2.3, .58, 1.7)):                                    # smaller ones between, and higher
            b = a + turn
            between = np.stack([np.cos(b), np.sin(b), 0 * b], -1)
            cards(k, "hemp", between * .02 + (0, 0, z + .03 * lift), between + (0, 0, lift), -between * lift + (0, 0, 1.), long * share, droop=.6, tone=k.rnd(.95, 1.2), tint=FRESH, centre=(0, 0, middle), both=True)
    for b in range(buds):
        a, far = b * 2.4, 0 if b == 0 else k.rnd(.35, .62) * high * .3
        z = foot + high * (.99 if b == 0 else k.rnd(.66, .88))
        bud(k, far * math.cos(a), far * math.sin(a), z, 1.05 if b == 0 else .8)
    return k


def bud(k, x, y, z, size, hung=False):
    """A flower: a narrow spindle of knobs, thicker in the middle, with small leaves standing out of it. hung: one looks up at it, so it has an end below."""
    shape = [(.012, -.08), (.03, -.05), (.021, -.02), (.026, .01), (.015, .045), (0, .085)]
    lathe(k, "mown", [(0, -.084 * size)] * hung + [(r * size * k.rnd(.85, 1.15), h * size) for r, h in shape], x, y, z, 5, limit=70, tint=k.pick(("#6d9a52", "#7aa65c", "#86ad66", "#94a468")), vary=.15)
    a = np.arange(3) * 2.1 + k.rnd(0, 2)
    side = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    cards(k, "hemp", (x, y, z) + side * .008 * size - (0, 0, .05 * size), side + (0, 0, 1.3), (0, 0, 1.) - side * .5, .11 * size, droop=.5, tone=1.15, tint=(1., 1., .7), both=True)


def pot():
    """A pot of black felt with earth in it."""
    k = Model("pot", 3)
    lathe(k, "rubber", [(.12, 0), (.135, .21), (.125, .215), (.12, .19)], seg=8, limit=60, tint="#3b3d3f"), lathe(k, "soil", [(.121, .195), (0, .2)], seg=8, limit=60, tint="#8a7a68")
    return k


def table(m, x):
    """A steel frame on feet with a deep white tray on it."""
    for y in np.linspace(Y0 + .25, Y1 - .25, 6):
        for s in (-.55, .55):
            rod(m, "steel", (x + s, y, 0), (x + s, y, .47), .022, 6, end="none", tint="silver"), rod(m, "steel", (x + s, y, 0), (x + s, y, .012), .045, 8, tint="silver")
        rod(m, "steel", (x - .55, y, .2), (x + .55, y, .2), .016, 5, end="none", tint="silver")
    a, b = x - .65, x + .65
    box(m, "plastic", (a, Y0, .47), (b, Y1, TOP), bevel=0, hide="t", cut=3., tint="#e6e8e2")
    c, d, t = a + .04, b - .04, .03
    m.quads("plastic", [[(a, Y0, TOP), (b, Y0, TOP), (d, Y0 + t, TOP), (c, Y0 + t, TOP)], [(b, Y0, TOP), (b, Y1, TOP), (d, Y1 - t, TOP), (d, Y0 + t, TOP)], [(b, Y1, TOP), (a, Y1, TOP), (c, Y1 - t, TOP), (d, Y1 - t, TOP)], [(a, Y1, TOP), (a, Y0, TOP), (c, Y0 + t, TOP), (c, Y1 - t, TOP)],
                          [(c, Y0 + t, .52), (c, Y1 - t, .52), (c, Y1 - t, TOP), (c, Y0 + t, TOP)], [(d, Y1 - t, .52), (d, Y0 + t, .52), (d, Y0 + t, TOP), (d, Y1 - t, TOP)],
                          [(d, Y0 + t, .52), (c, Y0 + t, .52), (c, Y0 + t, TOP), (d, Y0 + t, TOP)], [(c, Y1 - t, .52), (d, Y1 - t, .52), (d, Y1 - t, TOP), (c, Y1 - t, TOP)]], tint="#dfe2da")
    m.quads("plastic", [[(c, Y0 + t, .525), (d, Y0 + t, .525), (d, Y1 - t, .525), (c, Y1 - t, .525)]], tint="#6f776e")


def water(m, x):
    """A black pipe down the middle of the tray, a thin one from it to every pot, and the drain."""
    rod(m, "rubber", (x, Y0 - .1, TOP + .03), (x, Y1 - .1, TOP + .03), .012, 6, tint="#26282a")
    for y in SPOTS:
        for s, dx in ((-1, -.32), (1, .32)):
            tube(m, "rubber", [(x, y, TOP + .035), (x + dx * .5, y + .05 * s, TOP + .11), (x + dx * .8, y + .1 * s, TOP + .01)], .0035, 3, tint="#26282a")
    tube(m, "plastic", [(x, Y0 - .1, TOP + .03), (x, Y0 - .16, TOP - .05), (x, Y0 - .16, .1), (x, -8.72, .1)], .018, 7, tint="#dfe2da"), tube(m, "plastic", [(x + .4, Y1 - .1, .47), (x + .4, Y1 - .1, .12), (x + .4, Y1 + .5, .05)], .025, 7, tint="#dfe2da")


def lights(m, x, tint, low, real):
    """Four frames of light bars on chains. The middle of one bar in two of them lights the room, all the others only shine."""
    z = 2.32 if low else 2.5
    for k in range(4):
        y0 = Y0 + .35 + 3.65 * k
        y1 = y0 + 3.3
        for s in (-.45, -.15, .15, .45):
            box(m, "steel", (x + s - .03, y0, z), (x + s + .03, y1, z + .035), bevel=0, tint="#e6e9e6")
            box(m, "led", (x + s - .02, y0 + .03, z - .008), (x + s + .02, y1 - .03, z - .001), bevel=0, hide="t", tint={PINK: "#d9409a", WHITE: "#d9c39a"}[tint])
        if k in real:
            box(m, "lamp", (x - .2, (y0 + y1) / 2 - .25, z - .02), (x + .2, (y0 + y1) / 2 + .25, z + .03), bevel=0, hide="t", tint=tint)
        for y in (y0 + .5, y1 - .5):
            box(m, "steel", (x - .5, y - .025, z + .035), (x + .5, y + .025, z + .065), bevel=0, tint="#b9bdb9")
            for s in (-.42, .42):
                rod(m, "steel", (x + s, y, z + .06), (x + s * .5, y, 3.4), .004, 3, end="none", tint="silver")
        box(m, "gloss", (x - .1, (y0 + y1) / 2 - .25, z + .065), (x + .1, (y0 + y1) / 2 + .25, z + .14), bevel=.006, tint="#3a3f42")
        tube(m, "rubber", [(x, (y0 + y1) / 2 + .25, z + .1), (x + .06, (y0 + y1) / 2 + .5, 3.1), (x, (y0 + y1) / 2 + .6, 3.42)], .007, 4, tint="black")
    tube(m, "steel", [(x, Y0 + .2, 3.37), (x, Y1 + .9, 3.37)], .016, 6, tint="silver")


def net(m, x):
    """A net of white cord that the ripe plants lean on."""
    z = TOP + .78
    m.both("mesh", [[(x - .62, Y0 + .1, z), (x + .62, Y0 + .1, z)], [(x - .62, Y1 - .1, z), (x + .62, Y1 - .1, z)]], tint="#e6e6da")
    for s in (-.62, .62):
        rod(m, "bare", (x + s, Y0 + .1, z), (x + s, Y1 - .1, z), .01, 5, tint="#c9b48a")
        for y in np.linspace(Y0 + .1, Y1 - .1, 6):
            rod(m, "bare", (x + s, y, TOP - .02), (x + s, y, z + .03), .011, 5, end="none", tint="#c9b48a")


def drying(m, x=-11.):
    """Two lines along the left wall with bunches hung head down, tied with red string, green at one end and brown at the other."""
    kits = [bunch(21, (1., .9, .5)), bunch(22, (1., .55, .22)), bunch(23, (.95, .4, .2))]
    for z, off in ((2.1, .22), (2.7, -.12)):
        rod(m, "bare", (x + off, .9, z), (x + off, 8.5, z), .018, 6, tint="#c2a77c")
        for k in range(25):
            y = 1.05 + .3 * k
            sort = kits[min(2, int(max(0, m.rnd(-.5, .5) + 3 * k / 25)))]
            m.place(sort, [(x + off, y, z, m.rnd(0, 360), m.rnd(.85, 1.15))], vary=.08)
    for y in (.9, 4.7, 8.5):
        rod(m, "steel", (x - .12, y, 2.7), (x - .12, y, 3.4), .006, 4, end="none"), rod(m, "steel", (x + .22, y, 2.1), (x + .22, y, 3.4), .006, 4, end="none")


def bunch(seed, tint):
    """A shoot hung by its foot: a stem, limp leaves, four flowers."""
    k = Model("bunch", seed)
    stalk(k, "stem", [(0, 0, .02), (.01, 0, -.25), (0, 0, -.5)], .008, .5, 4), rod(k, "rope", (0, 0, -.03), (0, 0, .01), .014, 5, tint="#b3261e")
    a = np.arange(5) * 1.26
    side = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    cards(k, "hemp", side * .01 + np.stack([0 * a, 0 * a, -.12 - .06 * np.arange(5)], -1), side * .5 - (0, 0, 1.), side + (0, 0, .4), .24, .15, droop=.3, rows=1, tone=1.1, tint=tint, both=True)
    for b in range(3):
        bud(k, .03 * math.cos(b * 2), .03 * math.sin(b * 2), -.28 - .09 * b, 1.1, hung=True)
    return k
