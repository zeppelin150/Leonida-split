"""The long basin in the lawn before Hacienda Tapia: two bronze herons pouring water into it, lilies, reeds at its round ends and a few fat goldfish under them."""
import functools

import numpy as np

from parts import fountains, gardens, mouldings, pools, wear
from parts.bodies import draw, limb, put
from parts.lamps import glow
from shop.colour import tint as light
from shop.mesh import Model
from shop.order import model
from shop.outline import grow
from shop.solids import lathe, rod, sweep, tube

from .hacienda_plan import GOLD, PALE

TOP, WATER, WIDE = .34, .2, .45                            # its edge, its water, and how broad the edge is
BRONZE, GREEN = "#5f4630", "#6d9c8b"                        # the metal, and what the spray has made of it


@model("cayo_hacienda_basin_01", dirt=.8)
def basin(m, n):
    edge = pools.stadium(13., 4.8, steps=14)
    shell(m, edge)
    pond(m, grow(edge, -WIDE))
    for s, turn in ((-1, 62), (1, -108)):
        heron(m, s * 1.05, s * .18, turn)
    banks(m, grow(edge, -WIDE))


def shell(m, edge):
    """A moulded stone edge to sit on, its front set with a row of blue tiles."""
    ring = [(x, y, 0) for x, y in spaced(edge, 1.1)]
    look = dict(closed=True, ring_closed=False, smooth=True, tint=PALE)
    sweep(m, "stone", [(.02, -.25), (.02, .07), (-.02, .1), (-.045, .1)], ring, **look)
    sweep(m, "azulejoband", [(-.05, .095), (-.05, .245)], ring, closed=True, ring_closed=False, smooth=True)
    mouldings.run(m, "stone", [(-.05, .24), (-.02, .245), (.03, .275), (.04, .29), (.04, .325), (.025, TOP), (-WIDE + .02, TOP), (-WIDE, TOP - .015), (-WIDE, .02)], mouldings.stones_of(m, ring, 0, True, 1.1), closed=True, tint=PALE, smooth=True, limit=50)
    for x in (-3.4, -.6, 2.7, 4.3):
        for y in (2.36, -2.36):
            with m.along((x - .5, y), (x + .5, y)) if y < 0 else m.along((x + .5, y), (x - .5, y)):
                wear.stain(m, "drip", .5, .27, m.rnd(.4, .9), .26, .5, y=.02)


def spaced(line, step):
    """The same outline with points on its straight sides too."""
    out = []
    for a, b in zip(line, np.roll(line, -1, 0)):
        count = max(1, round(np.linalg.norm(b - a) / step))
        out += [a + (b - a) * k / count for k in range(count)]
    return np.array(out)


def pond(m, rim):
    """Dark green tiles, fish over them, water, and lilies on it in two drifts."""
    p = spaced(rim, .6)
    spokes = np.array([(np.clip(x, -4.2, 4.2), 0) for x, _ in p])
    net = [np.column_stack([spokes + (p - spokes) * k, np.full(len(p), .03)]) for k in (1, .55, 0)]
    net = np.array([np.vstack([q, q[:1]]) for q in net])
    m.grid("stone", net, None, net[..., :2], tint="#4c5a3e")
    m.grid("water", net + (0, 0, WATER - .03), None, net[..., :2], tint="#7d9a78", fade=.55)
    for x, y, turn in ((-2.9, .7, 20), (-3.3, .2, 50), (-2.2, -.9, -30), (.2, 1.1, 170), (2.4, -.7, 200), (3.1, .5, 160), (3.5, -.1, 120), (.1, -1.2, 10), (-.3, -.7, 35)):
        fish(m, x, y, turn)
    for x in (-3.6, 3.3):
        pools.lilies(m, pools.stadium(3.9, 3.7, x, 0), WATER, 15, 5, .21, clear=.12)
    pools.lilies(m, pools.stadium(3., 3.7), WATER, 5, 1, .17, clear=.1)


def fish(m, x, y, turn):
    """A goldfish as long as a forearm, seen from above: gold, or white with red on its back."""
    tint, long = m.pick(("#f08a24", "#f2a03a", "#efe6d8", "#d8452a")), m.rnd(.3, .46)
    s = np.linspace(0, 1, 7)
    bend = .09 * np.sin(s * 5 + m.rnd(0, 6)) * s
    wide = .13 * np.array([.35, .9, 1., .8, .45, .2, .75])
    with m.at(x, y, WATER - .07, turn=turn, size=long):
        mid = np.stack([s, bend, .09 * np.sin(np.pi * np.clip(s * 1.2, 0, 1))], -1)
        side = np.stack([0 * s, wide, 0 * s], -1)
        m.grid("gloss", np.stack([mid - side - mid * (0, 0, 1), mid, mid + side - mid * (0, 0, 1)]), np.broadcast_to([0, 0, 1.], (3, 7, 3)), tint=tint)
        if tint == "#efe6d8":
            m.grid("gloss", np.stack([mid[1:4] - side[1:4] * .7, mid[1:4] + (0, 0, .012), mid[1:4] + side[1:4] * .5]), np.broadcast_to([0, 0, 1.], (3, 3, 3)), tint="#d8452a")


# the herons -------------------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def _bird(count=900):
    """A heron looking up, its bill open to the sky; its feet are on 0."""
    kit = Model("heron", 1)
    limbs = dict(body=limb([(0, -.3, .6), (0, -.14, .67), (0, .05, .77), (0, .15, .87)], (.03, .095, .1, .05), (.028, .1, .125, .06)),
                 neck=limb([(0, .13, .85), (0, .25, .95), (0, .2, 1.08), (0, .09, 1.2), (0, .12, 1.33), (0, .17, 1.385)], (.06, .04, .03, .027, .027, .03), None, (0, -1, .3)),
                 head=limb([(0, .15, 1.38), (0, .21, 1.42), (0, .28, 1.46)], (.032, .034, .018), (.03, .035, .018), n=5),
                 bill=limb([(0, .27, 1.455), (0, .4, 1.53), (0, .5, 1.585)], (.017, .013, .0095), (.016, .012, .0095), n=5),
                 tail=limb([(0, -.27, .62), (0, -.42, .55)], (.045, .03), (.02, .011), n=3))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " wing"] = limb([(s * .06, .12, .84), (s * .105, .0, .77), (s * .085, -.17, .66), (s * .035, -.36, .56)], (.022, .026, .022, .01), (.04, .1, .07, .02))
        limbs[side + " thigh"] = limb([(s * .045, -.02, .7), (s * .05, .0, .55)], (.045, .018), n=4)

    def coat(p, n, limbs):
        streaks = np.sin(p[:, 2:] * 23 + 5 * np.sin(p[:, 1:2] * 19) + p[:, :1] * 31) * np.sin(p[:, 1:2] * 37 + p[:, 2:] * 11)
        old = np.clip(.3 - n[:, 2:] * .32 + .3 * streaks - (p[:, 2:] - .7) * .2, 0, .8)
        return light(BRONZE) * (1 - old) + light(GREEN) * old
    put(kit, "brass", draw(limbs, coat, count, .016, .0095))
    for s in (-1, 1):
        rod(kit, "brass", (s * .05, 0, .56), (s * .05, -.04, .3), .012, 6, end="none", tint=BRONZE)
        rod(kit, "brass", (s * .05, -.04, .3), (s * .05, .01 + .05 * s, .01), .0125, 6, end="none", tint=BRONZE), lathe(kit, "brass", [(.01, -.02), (.017, 0), (.01, .02)], s * .05, -.04, .3, 6, limit=80, tint=BRONZE)
        for a in (-35, 0, 35):
            rod(kit, "brass", (s * .05, .01 + .05 * s, .012), (s * .05 + .11 * np.sin(np.radians(a)), .01 + .05 * s + .11 * np.cos(np.radians(a)), .008), .008, 4, tint=BRONZE)
    for s in (-1, 1):
        tube(kit, "brass", [(s * .012, .16, 1.415), (s * .02, .05, 1.42), (s * .025, -.06, 1.36)], [.008, .006, .002], 4, tint=BRONZE)
        lathe(kit, "gloss", [(.008, -.004), (.006, .004), (0, .006)], s * .031, .215, 1.43, 6, tint=GOLD)
    return kit


def heron(m, x, y, turn):
    """One heron on a boulder, water arching out of its bill."""
    with m.at(x, y, 0, turn=turn):
        for a, b, r in ((0, 0, .34), (.3, -.12, .2), (-.26, -.2, .16)):
            with m.at(a, b, .1):
                gardens.stone(m, (0, 0, .05), r, "stone", "#a39b86")
        m.place(_bird(), [(0, 0, .36, 0, .92)], shift=False)
        stuff, paint = glow(True, "#ffe3b4")                               # a lamp at its feet that lights it from below after dark
        with m.at(.2, .36, WATER - .03, tip=18):
            lathe(m, "brass", [(.075, 0), (.08, .05), (.065, .055)], seg=9, limit=50, tint=BRONZE), lathe(m, stuff, [(.065, .055), (0, .07)], seg=9, tint=paint)
        t = np.linspace(0, 1, 11)
        a, high = np.array((0, .46, 1.815)), .22
        fall = a[2] - WATER
        reach = np.stack([0 * t, a[1] + .95 * t, a[2] + 4 * high * t * (1 - t) - fall * t ** 2], -1)
        tube(m, "water", reach, np.linspace(.008, .022, 11), 6, end="none", tint="#e6f4f4", fade=.8)
        fountains._froth(m, 0, reach[-1, 1], WATER, .24)
        for k in range(14):
            i = m.rnd(5, 10)
            p = np.array([np.interp(i, np.arange(11), reach[:, c]) for c in range(3)]) + m.dice.normal(0, .03, 3)
            lathe(m, "water", [(0, -.012), (.009, 0), (0, .012)], *p, 4, tint="#e6f4f4", fade=.85)


# the ends -----------------------------------------------------------------------------------------------------------

def banks(m, rim):
    """Reeds and broad leaves crowding both ends, thinner towards the middle."""
    for s in (-1, 1):
        with m.at(s * 5.05, 0, WATER - .1, turn=90):
            gardens.reeds(m, 2.2, .7, 1.45), gardens.reeds(m, 1.3, .5, 1.1)
        spots = np.array([(s * (4.6 + .8 * np.cos(a)), 1.35 * np.sin(a), WATER - .04) for a in np.radians((-100, -76, -50, 48, 74, 104))]) + m.dice.normal(0, .07, (6, 3)) * (1, 1, 0)
        gardens.tuft(m, "arrow", spots, .55, 3, .5)
