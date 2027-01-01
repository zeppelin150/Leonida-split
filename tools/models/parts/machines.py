"""Machines that stand behind things and on roofs, and what hides or vents them: transformer, standby generator, louvres, the bin store, a big dish, the landing mark for a
helicopter with its wind sock, water heated by the sun, a sack truck.

Transformer, generator and store have their fronts to +y and stand on z; louvres are drawn in a wall's own frame. Coolers, tanks, small dishes and vents are in
rooftop, skips, drums and masts in yard_more, meters and cables in fittings, wheeled bins and the builder's chute in street.
"""
import math

import numpy as np

from shop.colour import shade
from shop.solids import beam, box, lathe, rod, tube

from . import fittings, household, wear  # noqa: F401 (household brings the stuff tin)
from .lamps import glow
from .modern import bars
from .signs_more import notice
from .wheels import rolling


def transformer(m, x=0., y=0., z=0., turn=0., w=1.9, d=1.1, h=1.5, tint="#55665a", foot="stone", plate="danger"):
    """A transformer cabinet on its plinth: ribbed sides, two doors with louvres, a plate out of the signs picture or none. 370 triangles.
    The plinth is .1 m high and .3 deep in the paint foot."""
    with m.at(x, y, z, turn):
        box(m, "concrete", (-w / 2 - .12, -d / 2 - .12, -.3), (w / 2 + .12, d / 2 + .12, .1), .015, 1., "b", tint=foot)
        box(m, "steel", (-w / 2, -d / 2, .1), (w / 2, d / 2, h), 0, .8, "bt", tint=tint)
        box(m, "steel", (-w / 2 - .05, -d / 2 - .05, h), (w / 2 + .05, d / 2 + .06, h + .06), .012, 2., tint=tint)
        with m.at(0, d / 2, 0, turn=180):
            bars(m, "steel", [(-w / 2 + .06, .18, -.02, h - .08), (.02, .18, w / 2 - .06, h - .08)], -.018, 0, "f", tint=tint, vary=.05)
            slots = [(s * w / 4 - .26, b + k * .05, s * w / 4 + .26, b + k * .05 + .02) for s in (-1, 1) for b in (.3, h - .42) for k in range(4)]
            bars(m, "paint", slots, -.021, -.018, "flrtb", tint="#20251f")
            tube(m, "steel", [(.08, -.02, h * .55), (.08, -.07, h * .56), (.08, -.07, h * .66), (.08, -.02, h * .67)], .011, 5, end="none", tint="silver")
            if plate:
                notice(m, plate, -w / 4, h * .62, .24, "stuck", y=-.02)
        for s in (-1, 1):
            for a in np.linspace(.12 - d / 2, d / 2 - .12, 7):
                lo, hi = sorted((s * w / 2, s * (w / 2 + .07)))
                box(m, "steel", (lo, a - .012, .24), (hi, a + .012, h - .18), 0, 9., "r" if s < 0 else "l", tint=tint)


def generator(m, x=0., y=0., z=0., turn=0., w=2.6, d=1.15, h=1.45, tint="#c9a13a", stack=3.2, foot="stone", plate="danger", flue=None):
    """A standby generator in its steel hood: louvred ends, doors with handles, a flue as tall as stack, 0 for a short one on the lid. 530 triangles,
    or 430. It stands on a slab .08 m high and .3 deep in the paint foot; h is .8 or more. flue is the paint of its pipe, None for bare zinc."""
    hand, slots = min(.9, max(h - .55, .42)), min(6, round((h - .68) / .07))                 # a low one has its handles and its plate further down
    with m.at(x, y, z, turn):
        box(m, "concrete", (-w / 2 - .15, -d / 2 - .15, -.3), (w / 2 + .15, d / 2 + .15, .08), .015, 1., "b", tint=foot)
        box(m, "steel", (-w / 2, -d / 2, .08), (w / 2, d / 2, .3), .01, 1., "b", tint="charcoal")
        box(m, "steel", (-w / 2 + .02, -d / 2 + .02, .3), (w / 2 - .02, d / 2 - .02, h), .03, .9, "b", tint=tint)
        for turned in (0, 180):
            with m.at(turn=turned), m.at(0, d / 2 - .02, 0, turn=180):
                bars(m, "steel", [(a, .4, a + w / 3 - .1, h - .12) for a in (-w / 2 + .1, -w / 6 + .05, w / 6)], -.014, 0, "f", tint=tint, vary=.06)
                bars(m, "paint", [(-w / 2 + .18, .56 + k * .07, -w / 6 - .08, .6 + k * .07) for k in range(slots)], -.018, -.014, "flrtb", tint="black")
                bars(m, "steel", [(w / 6 + .1, hand, w / 6 + .16, hand + .18), (.02, hand, .08, hand + .18)], -.04, -.014, "f", tint="charcoal")
                if plate and not turned:
                    notice(m, plate, w / 3 + .04, hand + .08, .2, "stuck", y=-.016)
        for s in (-1, 1):
            with m.at(s * (w / 2 - .02), 0, 0, turn=90 * s):
                bars(m, "paint", [(-d / 2 + .12, .46 + k * .08, d / 2 - .12, .5 + k * .08) for k in range(round((h - .6) / .08))], -.004, 0, "flrtb", tint="black")
        _flue(m, w / 2 - .5, d / 2 + .1, h, stack, flue)


def _flue(m, x, back, h, stack, tint=None):
    """Out of the lid and up behind, or straight up if it is short, with a rain cap."""
    path = [(x, 0, h - .02), (x, 0, h + .35), (x, -back, h + .5), (x, -back, h + stack)] if stack > .6 else [(x, 0, h - .02), (x, 0, h + .42)]
    look = dict(stuff="steel", tint=tint) if tint else dict(stuff="zinc")
    tube(m, points=fittings.bend(path, .12, 2), r=.07, seg=8, end="none", **look)
    for hat in ([(.14, 0), (.1, .07), (0, .1)], [(0, .02), (.14, 0)]):
        lathe(m, profile=hat, x=path[-1][0], y=path[-1][1], z=path[-1][2] + .05, seg=8, **look)


def louvres(m, x0=-.6, z0=.4, x1=.6, z1=1.6, y=0., tint="charcoal", pitch=.11, blade=.09, stuff="steel", back=True):
    """A ventilation grille of any size in an opening of a wall: a frame and slanting blades before the dark. 44 triangles and 6 a blade. It goes .1 into the wall:
    y=-.1 sets it on a wall without a hole. back=False leaves out the dark behind."""
    if back:
        m.quads("paint", [[(x0, y + .08, z0), (x1, y + .08, z0), (x1, y + .08, z1), (x0, y + .08, z1)]], tint="#14130f")          # clear of the wall's own face
    bars(m, stuff, [(x0 - .05, z0 - .05, x0, z1 + .05), (x1, z0 - .05, x1 + .05, z1 + .05), (x0, z1, x1, z1 + .05), (x0, z0 - .05, x1, z0)], y - .025, y + .1, "", tint=tint)
    zs = np.arange(z0 + .02, z1 - .03, pitch)
    low, high = y - .012, y + .07
    q = [[(x0, low, z), (x1, low, z), (x1, high, z + blade), (x0, high, z + blade)] for z in zs] + [[(x0, low, z - .008), (x1, low, z - .008), (x1, low, z), (x0, low, z)] for z in zs]
    q += [[(x0, high, z + blade - .008), (x1, high, z + blade - .008), (x1, low, z - .008), (x0, low, z - .008)] for z in zs]
    m.quads(stuff, q, tint=tint, vary=.02)


def bin_store(m, x=0., y=0., z=0., turn=0., n=3, high=1.3, tint="#8d7f6a", cap="stone", tints=("#3b5a46", "#3b5a46", "#2f5b94", "#8a3a30"), stuff="concrete", gates=False):
    """Wheeled bins behind three low walls, open to +y, the middle of its back wall at y = 0; one of them won't shut. 230 triangles and 220 a bin; gates of boards,
    one of them ajar, 170 more."""
    from .street import wheelie_bin
    w = n * .74 + .5
    with m.at(x, y, z, turn):
        for lo, hi in (((-w / 2 - .12, 0, 0), (w / 2 + .12, .12, high)), ((-w / 2 - .12, .12, 0), (-w / 2, 1.15, high)), ((w / 2, .12, 0), (w / 2 + .12, 1.15, high))):
            box(m, stuff, lo, hi, 0, 1., "bt", tint=tint)
            box(m, "concrete", (lo[0] - .03, lo[1] - .03, hi[2]), (hi[0] + .03, hi[1] + .03, hi[2] + .05), .01, 2., tint=cap)
        for k in range(n):
            wheelie_bin(m, (k - (n - 1) / 2) * .74 + m.rnd(-.03, .03), .62 + m.rnd(-.05, .08), 0, m.rnd(-7, 7), tints[k % len(tints)], ajar=(4, 24, 0, 9)[k % 4])
        for s in (-1, 1) if gates else ():
            with m.at(s * w / 2, 1.2, 0, mirror=s < 0), m.at(turn=180 if s < 0 else 138):
                wide = (w / 2 - .03) / 6
                bars(m, "bare", [(.02 + k * wide, .08, .014 + (k + 1) * wide, high - .04) for k in range(6)], -.02, 0, vary=.06)
                m.both("bare", [[(w / 2 - .016, 0, v), (.02, 0, v)] for v in (.08, high - .04)], tint="#b5ada0", under="#2a241e")
                for v in (.25, high - .35):
                    box(m, "bare", (.04, 0, v), (w / 2 - .04, .03, v + .09), bevel=0, hide="k")


# on roofs -------------------------------------------------------------------------------------------------------

def big_dish(m, x=0., y=0., z=0., turn=0., r=1.5, tint="white", tilt=38.):
    """A dish of two or three metres with ribs, a feed on three struts and a stand of pipes; it looks up along +y. tilt is how far up. 490 triangles."""
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            rod(m, "steel", (s * r * .5, -r * .5, .03), (0, 0, r * .9), .035, 6, end="none", tint="silver"), rod(m, "steel", (s * r * .5, r * .5, .03), (0, 0, r * .9), .035, 6, end="none", tint="silver")
            beam(m, "steel", (s * r * .5, -r * .6, .03), (s * r * .5, r * .6, .03), .08, .06, tint="charcoal")
        with m.at(0, 0, r * .95, tip=tilt - 90):
            far = np.linspace(0, 1, 4)
            rise = .1 + .24 * r * far ** 2
            lathe(m, "gloss", [(r * u, v) for u, v in zip(far[::-1], rise[::-1])], seg=18, limit=90, tint=tint)
            lathe(m, "gloss", [(r * u, v - .03) for u, v in zip(far, rise)] + [(r, rise[-1])], seg=18, limit=50, tint=shade(tint, .8))
            for a in np.arange(8) * math.pi / 4:                     # ribs of sheet that follow its back
                m.grid("tin", [[(r * u * .98 * math.cos(a), r * u * .98 * math.sin(a), v - out) for u, v in zip(far, rise)] for out in (.03, .1)], tint="silver")
            lathe(m, "steel", [(0, -.1), (.16, -.1), (.16, .09)], seg=8, limit=50, tint="charcoal")
            top = .1 + r * .95
            for a in (.5, 2.6, 4.7):
                rod(m, "steel", (r * .9 * math.cos(a), r * .9 * math.sin(a), .1 + .24 * r * .81), (.03 * math.cos(a), .03 * math.sin(a), top), .012, 4, tint="silver")
            lathe(m, "gloss", [(0, top - .1), (.05, top - .08), (.07, top + .06), (0, top + .08)], seg=8, limit=50, tint="charcoal")


def helipad(m, x=0., y=0., z=0., r=5., tint="#4f5a60", ink="#e9e6dc", ring="yellow", lamps=8, lights=False):
    """A landing mark: a painted disc .03 high, its ring, an H, lamps round the edge that only glow. 230 triangles and 30 a lamp."""
    t = np.linspace(0, 2 * math.pi, 33)
    ways = np.stack([np.cos(t), np.sin(t)], -1)
    flat = lambda v, lift: np.column_stack([ways * v, np.full(33, lift)])
    with m.at(x, y, z):
        m.put("concrete", flat(r, .03)[:-1], [(0, k, k + 1) for k in range(1, 31)], np.repeat([[0., 0, 1]], 32, 0), tint=tint), m.grid("concrete", [flat(r, 0), flat(r, .03)], tint=tint)
        for far, near, paint in ((.95, .86, ring), (.58, .52, ink)):
            m.grid("concrete", [flat(r * far, .035), flat(r * near, .035)], tint=paint)
        h = np.array([[(-.32, -.42), (-.18, -.42), (-.18, .42), (-.32, .42)], [(.18, -.42), (.32, -.42), (.32, .42), (.18, .42)], [(-.18, -.08), (.18, -.08), (.18, .08), (-.18, .08)]]) * r * .8
        m.quads("concrete", np.concatenate([h, np.full((3, 4, 1), .04)], -1), tint=ink)
        wear.stain(m, "oil", r * .2, -r * .2, .9, .9, .5, y=.045, flat=True)
        stuff, paint = glow(lights, "#9dff8a")
        for k in range(lamps):
            a = 2 * math.pi * (k + .5) / lamps
            with m.at(math.cos(a) * r * .985, math.sin(a) * r * .985, .03):
                lathe(m, "steel", [(.09, 0), (.045, .055)], seg=6, tint="charcoal"), lathe(m, stuff, [(.045, .05), (.04, .11), (0, .13)], seg=6, limit=70, tint=paint)


def wind_sock(m, x=0., y=0., z=0., turn=-50., high=3., droop=28., tints=("#ef6a1f", "white"), long=1.5, r=.24):
    """A wind sock on its pole, blown towards turn, droop degrees below the level. 230 triangles."""
    rod(m, "gloss", (x, y, z), (x, y, z + high + .12), .03, 7, tint="white")
    with m.at(x, y, z + high, turn, tip=-90 - droop), m.at(turn=180):
        fittings.hoop(m, (0, 0, .1), (0, 0, 1), r, .014, "steel", 12, "charcoal")
        for s in (-1, 1):
            rod(m, "steel", (0, 0, 0), (s * r, 0, .1), .008, 4, end="none", tint="charcoal")
        far, step = np.linspace(1, .42, 6) * r, long / 5
        for k in range(5):
            a, b = (far[k], .1 + step * k), (far[k + 1], .1 + step * (k + 1))
            lathe(m, "canvas", [a, b], seg=12, tint=tints[k % 2])


def sun_heater(m, x=0., y=0., z=0., turn=0., tint="white"):
    """Water heated on a roof: a dark panel on legs, tilted to +y, the tank along its top. 180 triangles."""
    with m.at(x, y, z, turn):
        with m.at(0, 0, .5, tip=-28):
            box(m, "gloss", (-.62, -.95, -.05), (.62, .95, .02), bevel=0, tint="silver")
            m.quads("gloss", [[(-.57, -.9, .024), (.57, -.9, .024), (.57, .9, .024), (-.57, .9, .024)]], tint="#14181d")
            m.quads("gloss", [[(c - .006, -.9, .028), (c + .006, -.9, .028), (c + .006, .9, .028), (c - .006, .9, .028)] for c in np.linspace(-.48, .48, 7)], tint="#5a4a3c")
        for s in (-1, 1):
            beam(m, "gloss", (s * .5, -.8, 0), (s * .5, -.8, .9), .04, .04, bevel=0, tint="silver"), beam(m, "gloss", (s * .5, .8, 0), (s * .5, .8, .1), .04, .04, bevel=0, tint="silver")
        with m.at(-.72, -1.0, 1.12, lean=90):
            lathe(m, "gloss", [(0, 0), (.2, .02), (.24, .06), (.24, 1.38), (.2, 1.42), (0, 1.44)], seg=12, limit=60, tint=tint)


def sack_truck(m, x=0., y=0., z=0., turn=0., tint="red", tip=12., load=()):
    """A sack truck on two wheels leaning back by tip, its plate to +y; load is a list of paints for the boxes on it, such as "#b98f5e". 350 triangles, 12 a box."""
    with m.at(x, y, z + .125, turn, tip=-tip):
        for s in (-1, 1):
            tube(m, "gloss", [(s * .17, 0, -.06), (s * .17, 0, 1.06), (s * .15, -.05, 1.16), (s * .12, -.16, 1.2)], .014, 6, tint=tint)
            with m.at(turn=90):
                rolling(m, -.07, s * .23, 0, .125, .032, plain=True)
        rod(m, "steel", (-.23, -.07, 0), (.23, -.07, 0), .012, 5, end="none", tint="silver")
        for v in (.1, .42, .74, 1.0):
            rod(m, "gloss", (-.17, 0, v), (.17, 0, v), .011, 5, end="none", tint=tint)
        box(m, "gloss", (-.2, 0, -.1), (.2, .24, -.09), bevel=0, tint=tint)
        for k, paint in enumerate(load):
            box(m, "smooth", (-.17, .02, -.088 + .26 * k), (.17, .32, .165 + .26 * k), bevel=0, tint=paint)
