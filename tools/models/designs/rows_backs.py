"""Where the people of the rows take their shoes off: back doors, steps, pipes, washing, bins, and the wall that nobody has painted since the front was done.

A look says what its back has: rearlow and rearhigh are openings as (x, z, unit), rearthings what is put before them, and behind what the ground floor does where
the rooms above stand back from it. Everything is in the frame of rows_house.rear: x is the world's, from the middle of the house.
"""
import math

import numpy as np

from parts import cloth, porch, roofs
from parts.mouldings import moulding
from parts.props import prop
from parts.rooftop import puddle
from parts.wear import stain
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .rows_house import BACK, DECK, RISE, ground, inward, opened, rear, sheet, skin, units
from .rows_yards import yard
from .rows_wear import band

TIN = "#c3c6c3"          # galvanised sheet that has gone dull


def _upstairs(m, h, low):
    """The wall behind the rooms, and the gable on it where the roof has its ridge across the row."""
    look = dict(kind=h.upskin, tint=h.reartone)
    top = h.eave if h.ridge is None else h.ridge[0] + (.04 if h.roof == "ridge" else .08)
    opened(m, h, sheet(-h.half, h.half, low, top), h.rearhigh, ends=h.roof != "saddle", **look)          # under a gable no rain runs down
    if h.roof == "saddle":
        skin(m, h, [(-h.half, h.eave), (h.half, h.eave), (0, h.eave + h.roofhow.get("rise", 2.))], [u.hole(x, z) for x, z, u in h.reargable], **look)
        units(m, h.reargable)


def back(m, h):
    """Both storeys of a back wall, the gable that stands on it, and what is before them."""
    deep = h.rearface - BACK > .1
    for _, _, u in (*h.rearlow, *h.rearhigh, *h.reargable):
        u.plain = True          # square edges: nobody stands so near to a back that he could see soft ones
    with rear(m):
        ground(m, h, -h.half, h.half, h.rearlow, top=h.behind[0] if deep else DECK, tint=h.reartone, ends=not deep)
        if not deep:
            moulding(m, (-h.half, h.half), "string", DECK - .1, .17, .05, tint=h.trim, joint=0, steps=1)
    if h.roof != "ruin":          # a ruin has no more of it than it draws itself
        with rear(m, h.rearface):
            _upstairs(m, h, h.behind[1] - .1 if deep and h.behindkind != "yard" else DECK)
    if deep:
        BEHIND[h.behindkind](m, h, **h.behindhow)
    with rear(m):
        for what in h.rearthings:
            what(m, h)


# where the rooms stand back -----------------------------------------------------------------------------------------------------

def deck(m, h, stuff="terracotta", rail=None, high=.9, wash=("sheet", "shirt", "towel", "shorts", "dress", "shirt"), tint=None, solid=True):
    """A terrace over the kitchen with a wall or a railing to it, and somebody's washing across it."""
    z, y1, half = h.behind[0], h.rearface, h.half
    floor(m, stuff, [(half, BACK + .1), (half, y1), (-half, y1), (-half, BACK + .1)], z + .01, cut=.9, tint=tint)
    puddle(m, m.rnd(-half * .5, half * .5), (BACK + y1) / 2, z + .016, 1.2, .5)
    with rear(m):
        if solid:          # its end stands a little behind the wall at the end of the row
            box(m, "stucco", (-half + .005 * (h.way < 0), -.004, z - .05), (half - .005 * (h.way > 0), .16, z + high), bevel=.012, cut=1.2, hide="b" + inward(h), tint=h.body)
            box(m, "stone", (-half, -.04, z + high), (half, .2, z + high + .07), bevel=.016, cut=1.5, hide=inward(h), tint=h.trim)
            band(m, "streaks", -half, half, z + high, 2.2, .4 + .4 * h.age, -.004, [u.hole(x, v) for x, v, u in h.rearlow])          # before its render
        else:
            box(m, "stone", (-half, -.05, z - .1), (half, .2, z + .05), bevel=.016, cut=1.5, hide=inward(h), tint=h.trim)
            rail(m, (-half + .1, .1), (half - .1, .1), z + .05), band(m, "streaks", -half, half, z - .1, 1.7, .4 + .4 * h.age, holes=[u.hole(x, v) for x, v, u in h.rearlow])
    if wash:
        y = (BACK + y1) / 2 - .1
        for s in (-1, 1):
            rod(m, "steel", (s * (half - .5), y, z), (s * (half - .5), y, z + 1.9), .02, 6, tint="silver")
        cloth.washing(m, (half - .5, y, z + 1.84), (.5 - half, y, z + 1.84), .14, wash, .55 if h.w > 9.5 else .6)


def leanto(m, h, finish="corrugated", tint=None, over=.3, flue=True):
    """A kitchen under a roof of tin against the back of the house."""
    (low, high), y1, half = h.behind, h.rearface, h.half
    k = (high - low) / (y1 - BACK)
    roofs.cover(m, finish, [(-half, BACK - over, low - k * over + .05), (half, BACK - over, low - k * over + .05), (half, y1, high + .05), (-half, y1, high + .05)], tint,
                age=h.age)
    at = low - k * over
    m.quads("bare", [[(-half, BACK - over, at + .02), (-half, BACK + .02, low - .01), (half, BACK + .02, low - .01), (half, BACK - over, at + .02)]], tint="grey")
    for s in (-1, 1):          # a board closes the eave at each end
        beam(m, "gloss", (s * (half - .02), BACK - over + .01, at + .05), (s * (half - .02), BACK, low + .05), .036, .1, bevel=0, end="none", tint=h.trim)
        u, v = .05 * math.sin(math.atan(k)), .05 * math.cos(math.atan(k))
        m.quads("gloss", [[(s * (half - .02) + e, BACK - over + .01 - t * u, at + .05 + t * v) for e, t in ((-.018, -1), (.018, -1), (.018, 1), (-.018, 1))]], tint=h.trim)
    with rear(m):
        beam(m, "gloss", (-half, -over, at - .01), (half, -over, at - .01), .03, .16, bevel=.006, cut=3., tint=h.trim)
    with rear(m, y1):
        beam(m, "steel", (-half, -.03, high + .12), (half, -.03, high + .12), .012, .18, up=(0, -1, .3), bevel=0, cut=3., tint=TIN), band(m, "splash", -half, half, high + .1, .5, .6)
    if flue:
        x = m.rnd(-.5, .5) * half
        stovepipe(m, x, (BACK + y1) / 2, (low + high) / 2, 1.3)


def stovepipe(m, x, y, z, high=1.3, r=.07):
    """A stove's pipe with a hat on it. 110 triangles."""
    rod(m, "steel", (x, y, z - .1), (x, y, z + high), r, 9, tint=TIN)          # painted: bare metal is as blue as the sky on its shaded side
    lathe(m, "steel", [(r * 2.1, high + .06), (0, high + .2)], x, y, z, 9, tint=TIN)
    lathe(m, "steel", [(0, high + .055), (r * 2.1, high + .06)], x, y, z, 9, tint=TIN)
    for a in range(3):
        c, s = math.cos(a * 2.1) * r, math.sin(a * 2.1) * r
        beam(m, "steel", (x + c, y + s, z + high - .05), (x + c, y + s, z + high + .08), .012, .012, bevel=0, tint=TIN)


BEHIND = dict(deck=deck, leanto=leanto, yard=yard)


# on a back wall, or any other: in its frame --------------------------------------------------------------------------------------------

def _collar(m, x, z, r, tint):
    """The ring of plastic where a pipe comes out of a wall. 30 triangles."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "plastic", [(r * 1.9, 0), (r * 1.8, .014), (r, .018)], seg=8, limit=50, tint=tint)


def pipes(x, z0=0., z1=7., branches=(), tint="white", r=.045, bend=0.):
    """A waste pipe that comes out of a wall at z1 and goes down it, with what runs into it: (z, dx) says where and from which side. 130 triangles and 70 a branch."""
    def draw(m, h):
        line = [(x + bend, .02, z1), (x + bend, -.05, z1), (x + bend, -.09, z1 - .05)] + ([(x + bend, -.09, z1 - .5), (x, -.09, z1 - .9)] if bend else []) + [(x, -.09, z0)]
        tube(m, "plastic", line, r, 7, end="none", tint=tint), _collar(m, x + bend, z1, r, tint)
        for z in np.arange(z0 + .4, z1 - .2, 1.5):
            box(m, "steel", (x - r - .02, -.09 - r - .004, z), (x + r + .02, 0, z + .03), bevel=0, hide="f", tint="grey")
        for z, dx in branches:
            tube(m, "plastic", [(x + dx, .02, z + .1), (x + dx, -.05, z + .1), (x + dx * .9, -.09, z + .09), (x, -.09, z)], r * .7, 6, end="none", tint=tint)
            _collar(m, x + dx, z + .1, r * .75, tint), rod(m, "plastic", (x, -.09, z - .08), (x, -.09, z + .07), r * 1.3, 7, tint=tint)          # and the piece that joins them
            stain(m, "moss", x + dx * .6, z, .4, 1.1, .6)
        band(m, "splash", x - .3, x + .3, z0, .9, .8)
    return draw


def cooler(x, z, size=1., run=1.):
    """An air conditioner on two angle irons, its water running down the wall, run times as far as it does where nothing is in the way. 130 triangles."""
    def draw(m, h):
        w, d, t = .8 * size, .3 * size, .55 * size
        box(m, "steel", (x - w / 2, -.08 - d, z), (x + w / 2, -.08, z + t), bevel=.02, tint="chalk", vary=.06)
        with m.at(x - w * .14, -.083 - d, z + t / 2, tip=90):
            lathe(m, "steel", [(t * .42, 0), (t * .42, .012), (t * .38, .012), (t * .36, .002)], seg=14, tint="grey"), lathe(m, "dark", [(t * .36, .003), (0, .003)], seg=14)
            for r in (.26, .14):
                lathe(m, "steel", [(t * r, .006), (t * (r - .03), .006)], seg=12, tint="grey")
        for s in (-1, 1):
            beam(m, "steel", (x + s * w * .36, 0, z - .02), (x + s * w * .36, -.1 - d, z - .02), .035, .035, bevel=0, tint="grey")
            beam(m, "steel", (x + s * w * .36, 0, z - .3), (x + s * w * .36, -d * .9, z - .03), .025, .025, bevel=0, tint="grey")
        stain(m, "rustrun", x + w * .3, z - .03, .22, 1.6 * run, .7), stain(m, "moss", x + w * .2, z - .2 * run, .5, 1.5 * run, .5)
    return draw


def meter(x, z=1.6, top=3.6, tint="silver"):
    """An electric meter, the pipe up from it, and a box beside it that belongs to the shop next door. 150 triangles."""
    def draw(m, h):
        box(m, "steel", (x - .13, -.12, z - .2), (x + .13, 0, z + .2), bevel=.012, hide="f", tint="grey")
        with m.at(x, -.12, z + .04, tip=90):
            lathe(m, "chrome", [(.085, 0), (.085, .03), (.075, .06)], seg=10, tint=tint), lathe(m, "gloss", [(.075, .06), (0, .075)], seg=10, tint="#c9d2cf")
        rod(m, "steel", (x, -.05, z + .2), (x, -.05, top), .022, 6, tint=tint), rod(m, "steel", (x, -.05, 0), (x, -.05, z - .2), .018, 6, tint=tint)
        tube(m, "steel", [(x, -.05, top), (x, -.08, top + .1), (x, -.2, top + .08)], .03, 6, tint=tint)
        box(m, "steel", (x + .24, -.09, z - .1), (x + .48, 0, z + .22), bevel=.01, hide="f", tint=m.pick(("grey", "chalk", "green")))
        rod(m, "steel", (x + .13, -.04, z), (x + .24, -.04, z), .012, 5, tint=tint)
        stain(m, "rustrun", x + .3, z - .1, .2, .9, .5)
    return draw


def gas(x, n=2, tint=("silver", "silver", "orange"), y=-.3):
    """Gas bottles on a slab, a hose from them into the wall. 110 triangles each."""
    def draw(m, h):
        box(m, "concrete", (x - .25, y - .25, 0), (x + .4 * n - .15, y + .25, .07), bevel=.012, hide="b")
        for k in range(n):
            at = x + .4 * k
            lathe(m, "steel", [(.15, .07), (.16, .12), (.16, .95), (.12, 1.07), (.05, 1.12), (.05, 1.2)], at, y, 0, 10, tint=m.pick(tint), vary=.05)
            lathe(m, "steel", [(.1, 1.1), (.1, 1.24), (0, 1.2)], at, y, 0, 8, tint="grey")
            band_at(m, at, y)
        tube(m, "rubber", [(x + .4 * n - .4, y, 1.2), (x + .4 * n - .4, y * .3, 1.45), (x + .4 * n - .35, 0, 1.5)], .012, 5, tint="orange")
    return draw


def band_at(m, x, y):
    """The chain that keeps a bottle from falling over."""
    tube(m, "iron", [(x - .17, .0, .8), (x - .17, y, .8), (x - .1, y - .15, .8), (x + .1, y - .15, .8), (x + .17, y, .8), (x + .17, .0, .8)], .01, 4, end="none", tint="black")


def steps(x, w=1.2, high=.0, deep=.55, tint="grey", foot=-.02):
    """A slab before a back door, or two."""
    def draw(m, h):
        box(m, "concrete", (x - w / 2, -deep, LOWEST), (x + w / 2, 0, high + foot + .02), bevel=.02, cut=1., hide="fb", tint=tint)
        if high > .2:
            box(m, "concrete", (x - w / 2, -deep - .3, LOWEST), (x + w / 2, -deep, high / 2), bevel=.02, cut=1., hide="fb", tint=tint)
    return draw


LOWEST = -.3


def ladder(x, z0=0., z1=7.5, w=.46, out=.2, tint="charcoal"):
    """An iron ladder that climbs a wall to the roof and bends over its edge. 12 triangles a rung."""
    def draw(m, h):
        for s in (-1, 1):
            e = x + s * w / 2
            tube(m, "steel", [(e, -out, z0), (e, -out, z1 + .7), (e, -out * .4, z1 + .95), (e, .3, z1 + .9), (e, .34, z1 + .1)], .022, 5, tint=tint)
            for z in np.arange(z0 + .6, z1, 1.6):
                box(m, "steel", (e - .02, -out, z), (e + .02, 0, z + .04), bevel=0, hide="f", tint=tint), stain(m, "rustrun", e, z, .1, .8, .6)
        for z in np.arange(z0 + .3, z1 + .6, .32):
            beam(m, "steel", (x - w / 2, -out, z), (x + w / 2, -out, z), .03, .03, bevel=0, end="none", tint=tint)
    return draw


def flue(x, z, r=.12, tint="silver"):
    """The pipe of a dryer that comes out of a wall, with a cowl over it and the fluff of years below. 70 triangles."""
    def draw(m, h):
        box(m, "steel", (x - r * 1.5, -.02, z - r * 1.5), (x + r * 1.5, 0, z + r * 1.5), bevel=.004, hide="f", tint=tint)
        tube(m, "steel", [(x, 0, z), (x, -.13, z), (x, -.24, z - .09), (x, -.24, z - .2)], r, 9, end="none", tint=tint)
        stain(m, "soot", x, z - .2, .5, 1.1, .8), stain(m, "moss", x, z - .5, .3, 1., .5)
        lathe(m, "dark", [(0, 0), (r * 1.02, 0)], x, -.24, z - .2005, 9)
    return draw


def duct(x, z0, z1, w=.5, deep=.38, tint=TIN):
    """The duct of a kitchen, from its wall up over the roof, with a cowl. 60 triangles."""
    def draw(m, h):
        box(m, "steel", (x - w / 2, -deep - .1, z0), (x + w / 2, -.1, z1), bevel=.008, cut=1.2, tint=tint)
        box(m, "steel", (x - w / 2 + .03, -.12, z0 + .05), (x + w / 2 - .03, .05, z0 + .5), bevel=0, hide="f", tint=tint)
        box(m, "steel", (x - w / 2 - .09, -deep - .2, z1 + .1), (x + w / 2 + .09, 0, z1 + .2), bevel=.01, tint=tint)
        box(m, "dark", (x - w / 2 + .03, -deep - .07, z1), (x + w / 2 - .03, -.13, z1 + .1), bevel=0, hide="tb")
        for z in np.arange(z0 + .9, z1, 1.15):
            box(m, "steel", (x - w / 2 - .02, -deep - .12, z), (x + w / 2 + .02, 0, z + .05), bevel=0, tint="grey")
        stain(m, "rustrun", x, z0, w, 1.1, .6)
    return draw


def railing(tint="white", style="picket", high=.95):
    """A railing for the edge of a deck."""
    return lambda m, a, b, z: porch.rail(m, (*a, z), (*b, z), style, high, tint)


def pots_row(x, gap=.45, plants=("geranium", "aloe", "fern"), y=-.28):
    """What grows beside a back door, in whatever there was."""
    from .rows_goods import pots
    return lambda m, h: pots(m, x, y, len(plants), gap, plants, .75, 0.)


def hood(x, z, w=1.3, out=.6, drop=.25, finish="corrugated", tint=None, sticks="gloss"):
    """A little roof of tin over a back door on two struts. 300 triangles."""
    def draw(m, h):
        with m.at(x, 0, z):
            p = [(-w / 2, -out, -drop), (w / 2, -out, -drop), (w / 2, 0, 0), (-w / 2, 0, 0)]
            roofs.cover(m, finish, p, tint, age=.7)
            m.quads("seam", [[(x * 1.02, y * 1.02, v - .014) for x, y, v in p[::-1]]], tint="grey")
            beam(m, "seam", (-w / 2, -out - .006, -drop + .004), (w / 2, -out - .006, -drop + .004), .014, .05, bevel=0, cut=3., tint=tint or "silver")
            for s in (-1, 1):
                e = s * (w / 2 - .08)
                beam(m, "seam", (s * (w / 2 + .011), 0, .004), (s * (w / 2 + .011), -out - .008, -drop + .001), .018, .07, bevel=0, tint=tint or "silver")
                beam(m, sticks, (e, 0, -.6), (e, -out * .86, -drop - .02), .05, .05, bevel=0, tint=h.trim)
                beam(m, sticks, (e, -.02, -.66), (e, -.02, 0), .044, .05, bevel=0, tint=h.trim)
    return draw


def lot(*names, x=0., y=-.4, gap=.68, turn=None):
    """Props in a row against a wall: (name or name:tint)."""
    def draw(m, h):
        for k, name in enumerate(names):
            name, _, tint = name.partition(":")
            prop(m, name, x + gap * k, y + m.rnd(-.05, .05), 0, 180 + (m.rnd(-1, 1) * (6 if "crate" in name else 25) if turn is None else turn), tint=tint or None, light=True)
    return draw


def tank(x, y=.8, z=None, high=.7, r=.62, h_=1.25, tint="#3c5f7d"):
    """A water tank on a stand of timber, on the roof or behind the house. 330 triangles."""
    def draw(m, h):
        foot = h.eave if z is None else z
        for sx in (-1, 1):
            for sy in (-1, 1):
                beam(m, "paint", (x + sx * r * .72, y + sy * r * .72, foot), (x + sx * r * .66, y + sy * r * .66, foot + high), .1, .1, bevel=0, tint="grey")
        box(m, "dock", (x - r, y - r, foot + high), (x + r, y + r, foot + high + .07), bevel=.01, cut=3.)
        lathe(m, "plastic", [(r * .95, .07), (r, .12), (r, .4), (r * 1.03, .45), (r, .5), (r, .8), (r * 1.03, .85), (r, .9), (r, h_), (r * .55, h_ + .2), (r * .3, h_ + .24),
                             (r * .3, h_ + .3), (0, h_ + .32)], x, y, foot + high, 16, limit=50, tint=tint)
        tube(m, "plastic", [(x + r * .7, y - r * .9, foot + high + .2), (x + r * .7, y - r * 1.05, foot + high), (x + r * .7, y - r * 1.05, foot + .1)], .03, 6, tint="white")
    return draw


def patch(x, z, w=1.6, h_=1.2, tint=None, stuff="cement", y=-.012):
    """Where somebody has mended the wall and never come back with the paint. 30 triangles."""
    def draw(m, h):
        a = np.linspace(0, 2 * math.pi, 23, endpoint=False)
        r = .9 + .07 * np.sin(3 * a + m.rnd(0, 6)) + m.dice.normal(0, .022, 23)          # as the trowel went
        line = np.stack([x + w / 2 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .45 * r, z + h_ / 2 * np.sign(np.sin(a)) * abs(np.sin(a)) ** .45 * r], -1)
        plate(m, stuff, line, -y, y=y, back=False, tint=tint), stain(m, "drip", x, z - h_ * .4, w * .6, 1., .4)
    return draw


def above(*things):
    """Things on the wall upstairs, where that stands back behind a terrace or a lean-to."""
    def draw(m, h):
        with m.at(0, h.rearface - BACK, 0):
            for what in things:
                what(m, h)
    return draw


def grime(strength=.6, x0=None, x1=None, z0=0., z1=DECK):
    """What has run down a back wall between its openings."""
    def draw(m, h):
        a, b, holes = -h.half if x0 is None else x0, h.half if x1 is None else x1, [u.hole(x, z) for x, z, u in (*h.rearlow, *(h.rearhigh if h.rearface <= BACK else ()))]
        top = min(z1, h.behind[0] + RISE * (h.behindkind == "yard")) if h.rearface > BACK else z1
        if h.rearface <= BACK or h.behindkind != "deck":          # the wall of a terrace sends its own down
            band(m, "streaks", a, b, top, min(1.8, top - z0), strength, holes=holes)
        band(m, "splash", a, b, z0, 1., strength, holes=holes)
    return draw


def line_across(a, b, what=("sheet", "shirt", "towel"), full=.7, out=.55):
    """Washing on a line between two arms that stand out from a wall, a and b as (x, z)."""
    def draw(m, h):
        for x, z in (a, b):
            beam(m, "steel", (x, 0, z), (x, -out, z), .03, .03, bevel=0, tint="grey"), beam(m, "steel", (x, 0, z - .3), (x, -out * .7, z), .02, .02, bevel=0, tint="grey")
        cloth.washing(m, (a[0], -out + .04, a[1]), (b[0], -out + .04, b[1]), .1, what, full)
    return draw
