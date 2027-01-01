"""What goes on behind the rows besides washing: a yard with a wall round it, masts that wait for a ship, fish on a line, pigeons, a goal painted on a wall, sets
that nobody came back for, a tanner's vats.

yard is one of the things that rows_backs can put where a house stands back. The others are made for a look's list rearthings (or the list things of a yard):
functions of m and the house in the frame of a back wall, where x runs along it, outside is -y and the ground is at 0.
"""
import math

import numpy as np

from parts.mouldings import moulding
from parts.wear import stain
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from .rows_house import BACK, DECK, JOINT, RISE, flank, ground, inward, rear, sheet, street
from .rows_signs import fitted, onwall
from .rows_wear import band


def yard(m, h, stuff="cement", tint=None, lime="#e6dfca", doors=(), things=()):
    """Where both storeys of a house stand back behind a wall as tall as a man. doors are the openings of the house on it, things stand before that wall.
    The face towards the lane with its gate belongs to rows_backs.back, the one at an open end to rows_house.endwall."""
    top, y0, y1, half = h.behind[0], BACK + .18, h.rearface, h.half
    floor(m, stuff, [(half, y0), (half, y1), (-half, y1), (-half, y0)], .02, cut=.9, tint=tint)
    with rear(m, y1):
        ground(m, h, -half, half, doors, top=DECK, tint=h.reartone)
        moulding(m, (-half, half), "string", DECK - .1, .17, .05, tint=h.trim, joint=0, steps=1)
        for what in things:
            what(m, h)
    with rear(m):          # the rest of the wall to the lane, and its coping
        panel(m, "stucco", sheet(-half + JOINT * (h.way < 0), half - JOINT * (h.way > 0), top, top + RISE), cut=1.2, tint=h.reartone or h.body)
        box(m, "stone", (-half, -.05, top + RISE), (half, .23, top + RISE + .08), bevel=.016, cut=1.5, hide=inward(h), tint=h.trim)
        band(m, "streaks", -half, half, top + RISE, 1.3, .5 + .4 * h.age)
    with street(m, y0):
        panel(m, "stucco", sheet(.006 - half, half - .006, .02, top + RISE), cut=1.2, tint=lime), band(m, "splash", -half, half, .02, .8, .7)
    for s in (-1, 1):
        with flank(m, s * (half - JOINT), -s):
            a, b = sorted((-s * y0, -s * y1))
            panel(m, "stucco", sheet(a, b, .02, top - .14), cut=1.2, tint=lime), band(m, "splash", a, b, .02, .8, .7)


# the chandler's and the fisherman's ---------------------------------------------------------------------------------------------

def spars(x, longs=(5.6, 4.9, 5.2, 3.4), step=.34, out=1.25, tints=("#b98a52", "#c79c66", "#e9e2d0", "#b98a52"), sail=True):
    """Masts and booms that lean against the house until somebody breaks his own, one still with its sail round it. 30 triangles each."""
    def draw(m, h):
        for k, long in enumerate(longs):
            a = np.array([x + step * k, -out - m.rnd(-.15, .15), .05])
            b = np.array([x + step * k * .7 + m.rnd(-.2, .2), -.1, math.sqrt(long ** 2 - out ** 2)])
            rod(m, "paint", a, b, .055, 7, tint=tints[k % len(tints)])
            if sail and k == 1:
                p, q = a + (b - a) * .2, a + (b - a) * .86
                rod(m, "canvas", p, q, .13, 8, tint="#e8dfc6")
                for t in (.28, .42, .56, .7, .8):
                    c = a + (b - a) * t
                    rod(m, "rope", c - (b - a) * .006, c + (b - a) * .006, .142, 8, end="none", tint="#8a7448")
    return draw


FISH = np.array([(-.055, 0), (0, -.035), (.055, 0), (.018, -.09), (.085, -.17), (.11, -.28), (.05, -.42), (0, -.47), (-.05, -.42), (-.11, -.28), (-.085, -.17), (-.018, -.09)])


def fish(a, b, n=8, out=.42, size=1., tints=("#c9a878", "#b98f63", "#d3bb93")):
    """Split fish drying on a line between two arms, a and b as (x, z): what other people do with washing. 45 triangles each."""
    def draw(m, h):
        for x, z in (a, b):
            beam(m, "steel", (x, 0, z), (x, -out - .04, z), .03, .03, bevel=0, tint="grey"), beam(m, "steel", (x, 0, z - .3), (x, -out * .7, z), .02, .02, bevel=0, tint="grey")
        t = np.linspace(0, 1, 7)
        tube(m, "rope", [(a[0] + (b[0] - a[0]) * u, -out, a[1] + (b[1] - a[1]) * u - .28 * u * (1 - u)) for u in t], .008, 4, end="none", tint="cream")
        for u in (np.arange(n) + .5) / n:
            x, z = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - .28 * u * (1 - u)
            with m.at(x, -out, z, turn=m.rnd(-35, 35), lean=m.rnd(-5, 5), size=size * m.rnd(.85, 1.15)):
                plate(m, "canvas", FISH[::-1], .012, y=-.006, tint=m.pick(tints), vary=.05)
    return draw


def bench(x, w=1.5, y=-.36, stuff="dock", tint=None, high=.84):
    """A board on two trestles that fish have been gutted on since before anybody asked. 110 triangles."""
    def draw(m, h):
        box(m, stuff, (x - w / 2, y - .26, high - .06), (x + w / 2, y + .26, high), bevel=.008, cut=1.5, tint=tint)
        for s in (-1, 1):
            e = x + s * (w / 2 - .18)
            for t in (-1, 1):
                beam(m, "bare", (e, y + t * .24, 0), (e, y + t * .06, high - .06), .06, .05, bevel=0)
            beam(m, "bare", (e, y - .15, .36), (e, y + .15, .36), .05, .04, bevel=0)
    return draw


def bird(m, x, y, z, turn=0., size=1., coat="#8d93a0", neck="#5f6b76", breast=None):
    """A pigeon, or a gull in other colours, that sits and looks to -y. 75 triangles."""
    with m.at(x, y, z, turn=turn, size=size):
        with m.at(0, .05, .02, tip=52):
            lathe(m, "canvas", [(0, -.02), (.05, .02), (.055, .09), (.018, .165), (0, .17)], seg=5, limit=90, tint=coat)
        lathe(m, "canvas", [(.034, .09), (.03, .185), (0, .212)], 0, -.055, 0, 5, limit=90, tint=breast or neck)
        tail = [(-.02, .09, .05), (.02, .09, .05), (.03, .21, .035), (-.03, .21, .035)]
        m.quads("canvas", [tail, tail[::-1]], tint=neck)
        beam(m, "gloss", (0, -.08, .184), (0, -.112, .178), .012, .012, bevel=0, tint="orange")


def loft(m, x=1.9, y=-.9, z=3.96, w=2., deep=.95, high=1.15, leg=.45, tint="#dfe7e6", trim="#33506b", name=None):
    """A house for pigeons on a terrace: a run behind wire, holes with a landing board, a tin roof with its people on it. 560 triangles and 20 a letter."""
    z0, z1, a, b = z + leg, z + leg + high, x - w / 2, x + w / 2
    for px in (a + .06, b - .06):
        for py in (y, y + deep):
            beam(m, "paint", (px, py + (.05 if py == y else -.05), z), (px, py + (.05 if py == y else -.05), z0), .07, .07, bevel=0, tint=trim)
    cut = x + w * .06
    box(m, "paint", (cut, y, z0 + .04), (b, y + deep, z1), bevel=0, cut=2., hide="b", tint=tint)
    box(m, "paint", (a, y + deep - .03, z0 + .04), (cut, y + deep, z1), bevel=0, hide="rb", tint=tint), box(m, "paint", (a, y, z0), (b, y + deep, z0 + .04), bevel=0, tint=trim)
    for k in range(6):
        px, pz = cut + (b - cut) * (k % 3 + .5) / 3, z0 + .22 + .46 * (k // 3)
        arch = [(px - .07, pz), (px + .07, pz), (px + .07, pz + .13), (px + .04, pz + .19), (px - .04, pz + .19), (px - .07, pz + .13)]
        panel(m, "dark", arch, y=y - .004)
    for pz in (z0 + .19, z0 + .65):
        box(m, "paint", (cut + .02, y - .16, pz - .025), (b - .02, y, pz), bevel=0, hide="f", tint=trim)
    _run(m, a, cut, y, deep, z0, z1, trim), _tin(m, a, b, cut, y, deep, z1, tint)
    if name:
        onwall(m, [(trim, fitted(name, "block", w * .9, .15, x, z1 + .105))], .97, y=y)
    bird(m, cut + .35, y - .09, z0 + .19, 30, 1.25), bird(m, a + .4, y + deep * .5, z0 + .565, -40, 1.25, "#e9e6de", "#cfcbc0")


def _run(m, a, b, y, deep, z0, z1, trim, n=9):
    """Wires before the place where the pigeons take the air, and their perch."""
    for k in range(n + 1):
        px, post = a + .02 + (b - a - .04) * k / n, k in (0, n)
        thick = .05 if post else .008
        box(m, "paint" if post else "steel", (px - thick / 2, y + .002, z0 + .04), (px + thick / 2, y + .022, z1), bevel=0, hide="tb", tint=trim if post else "grey")
    rod(m, "bare", (a, y + deep * .5, z0 + .55), (b, y + deep * .5, z0 + .55), .018, 5)


def _tin(m, a, b, cut, y, deep, z1, tint, lift=.24, over=.16):
    """The roof of the loft, what fills the wedge under it, and three who sit on it."""
    roof = [(a - over, y - over, z1 + lift), (b + over, y - over, z1 + lift), (b + over, y + deep + .1, z1 - .02), (a - over, y + deep + .1, z1 - .02)]
    under = [(u, v, t - .018) for u, v, t in roof]
    m.quads("seam", [roof, under[::-1], *[(under[k], under[k - 3], roof[k - 3], roof[k]) for k in range(4)]], tint="#a9b3ae")
    m.quads("paint", [[(a, y, z1), (b, y, z1), (b, y, z1 + lift - .03), (a, y, z1 + lift - .03)], [(a, y + deep, z1), (cut, y + deep, z1), (cut, y, z1), (a, y, z1)]], tint=tint)
    for s, px in ((1, b), (-1, a)):
        tri = [(px, y, z1), (px, y + deep, z1), (px, y, z1 + lift - .03)]
        m.put("paint", tri if s > 0 else tri[::-1], [(0, 1, 2)], tint=tint)
    slope = lambda v: z1 + lift - (v - y + over) * (lift + .02) / (deep + over + .1)
    for px, py, t in ((a + .3, y + .1, 20), (a + .52, y + .2, -60), (b - .35, y + .3, 150)):
        bird(m, px, py, slope(py) + .005, t, 1.25, *m.pick((("#8d93a0", "#4f6a66"), ("#e9e6de", "#cfcbc0"), ("#8a6f5c", "#6a4f42"))))


# the barber's and the record shop's ---------------------------------------------------------------------------------------------

def goal(x, w=3., high=2.05, tint="white"):
    """A goal that the boys of the lane have painted on a wall, with the prints of the ball. 60 triangles."""
    def draw(m, h):
        for a, b in (((x - w / 2, .02), (x - w / 2, high)), ((x + w / 2, high), (x + w / 2, .02)), ((x - w / 2 - .05, high), (x + w / 2 + .05, high))):
            beam(m, "paint", (a[0], -.006, a[1]), (b[0], -.006, b[1]), .1 + m.rnd(-.01, .015), .012, up=(0, -1, 0), bevel=0, hide="b", tint=tint)
        for _ in range(7):
            stain(m, "soot", x + m.rnd(-.46, .46) * w, m.rnd(.5, high), .24, .24, .5)
        ball(m, x + w * .28, -.28)
    return draw


def ball(m, x, y, r=.11, tint="#eee8da"):
    lathe(m, "canvas", [(r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(0, math.pi, 7)], x, y, 0, 9, limit=90, tint=tint)


def sets(x, n=8, wide=3, y=-.05):
    """Televisions and radios that were brought to be mended and never fetched, stacked by somebody who meant to sort them. 32 triangles each."""
    def draw(m, h):
        up = [0.] * wide
        for k in range(n):
            col = k % wide
            w, high, deep = m.rnd(.56, .7), m.rnd(.42, .54), m.rnd(.34, .42)
            at, z = x + col * .72 + m.rnd(-.03, .03), up[col]
            with m.at(at, y, z, turn=m.rnd(-5, 5)):
                box(m, "varnish", (-w / 2, -deep, 0), (w / 2, 0, high), bevel=0, hide="b" if z == 0 else "", tint=m.pick(("#7a4a2c", "#94603a", "#3d3330", "#b9b2a2")), vary=.05)
                flat = lambda a, b, c, d, out: [(a, -deep - out, b), (c, -deep - out, b), (c, -deep - out, d), (a, -deep - out, d)]
                m.quads("gloss", [flat(-w / 2 + .03, .05, w / 2 - .15, high - .03, .003)], tint="#c9c2ad"), m.quads("dark", [flat(w / 2 - .13, .06, w / 2 - .03, high * .48, .003)])
                (a, b), (c, d) = (-w / 2 + .055, .075), (w / 2 - .175, high - .055)
                m.quads("gloss", [flat(a, b, c, d, .006)], tint="#2c3836")
                # the sky in its glass
                m.put("gloss", [(a + .02, -deep - .009, d - .02), (a + .02, -deep - .009, d - .16), (a + .17, -deep - .009, d - .02)], [(0, 1, 2)], tint="#60726e")
                for v in (.62, .8):
                    rod(m, "chrome", (w / 2 - .08, -deep - .02, high * v), (w / 2 - .08, -deep, high * v), .028, 6)
            up[col] += high
    return draw


# the shoemaker's --------------------------------------------------------------------------------------------------------------------

def vats(x, n=3, y=-1.25, r=.46, high=.62, dyes=("#7c3a22", "#c08a2e", "#3c4f6b", "#5a3a2a")):
    """Tubs of stone that leather lies in for a month, each in its own brown. 70 triangles each."""
    def draw(m, h):
        for k in range(n):
            at = x + k * (r * 2 + .16)
            lathe(m, "cement", [(r * .96, .02), (r, high), (r * .84, high), (r * .8, high - .14)], at, y, 0, 10, limit=50, tint="#b7ab92")
            lathe(m, "gloss", [(r * .81, high - .13), (0, high - .13)], at, y, 0, 10, tint=dyes[k % len(dyes)])
            stain(m, "drip", at + m.rnd(-.1, .1) * r, high - .05, .16, .5, .8, y - r - .002)          # only where the tub's side lies as flat as the stain
    return draw
