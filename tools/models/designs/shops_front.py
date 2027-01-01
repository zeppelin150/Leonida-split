"""The arcades of the shops of Islas del Sol: what stands along the street, the walk behind it, what hangs over it, and its open ends.

Every one leaves the walk free from side to side: piers and posts stand at the street edge only, and nothing hangs lower than a tall man can pass.
"""
import numpy as np

from parts.doors import Arch
from parts.fittings import tube_light
from parts.mouldings import moulding
from parts.orders import column
from parts.porch import bracket
from parts.porch import column as post
from parts.stone import archring, rustic
from parts.wear import band
from shop.solids import beam, box, floor, lathe, rod

from parts.arcades import Segment, arches, bays, between, boarded, ironpost, joists, keystone, pier, runs, spandrel, turned, twins, valance, walk
from .shops_goods import lantern, tinlamp
from .shops_shell import CEILING, DECK, DEEP, FRONT, HALF, WALK, WALL, street

END, LONG = .36, FRONT - DEEP - WALL          # how thick the two end arches are, and how long
SIDES = ((1, (HALF, WALL), (HALF, FRONT - DEEP)), (-1, (-HALF, FRONT - DEEP), (-HALF, WALL)))


def ends(m, look, spring, rise=None, kind=Arch, band_=None, impost=.07, ring=None):
    """The arches at both ends of the walk, which runs on through them to the neighbours."""
    for s, a, b in SIDES:
        with m.along(a, b):
            arches(m, LONG, DECK, [(0., LONG)], spring, rise, END, kind, look.body, look.inside, band_, ring)
        x0, x1 = sorted((s * (HALF + .02), s * (HALF - END - .02)))
        box(m, "stone", (x0, WALL - .03, spring - .17), (x1, WALL + impost, spring), bevel=.02, hide="k", tint=look.trim)


def overhead(m, look, half=HALF - END, y1=FRONT - DEEP + .01):
    """What hangs over the walk: boards on beams, boards alone, or plaster."""
    if look.over == "plaster":
        return floor(m, "smooth", [(-half, WALL), (half, WALL), (half, y1), (-half, y1)], CEILING, cut=1.2, flip=True, tint=look.sky)
    boarded(m, -half, WALL, half, y1, CEILING, look.sky, .15 if look.over == "boards" else .2)
    if look.over == "beams":
        joists(m, -half, WALL, half, y1, CEILING, .58, .085, .15, look.beam, "varnish" if look.beam is None else "gloss")
    return None


# of stone and render ------------------------------------------------------------------------------------------------

def round_arches(m, look, shares=(1, 1, 1), wide=.56, end=.5, spring=2.1, rise=None, key=True):
    """Round arches on stout square piers, each with a raised band and a keystone: the oldest houses of the port. A rise of its own flattens them."""
    gaps = bays(2 * HALF, shares, wide, end)
    with street(m):
        arches(m, 2 * HALF, DECK, gaps, spring, rise, DEEP, tint=look.body, inside=look.inside, band_=(.17, .035, "stone", look.trim), age=look.age, steps=18)
        for a, b in between(2 * HALF, gaps):
            pier(m, a, b, WALK, spring, DEEP, look.body, look.trim, age=look.age)
        for a, b in gaps if key else ():
            keystone(m, (a + b) / 2, spring + (rise or (b - a) / 2), tint=look.trim)
    ends(m, look, spring, .95, band_=(.13, .03, "stone", look.trim))
    overhead(m, look)


def rusticated(m, look, wide=.74, spring=2.56, rise=.62):
    """Low arches with cut keystones on piers of big blocks: a house that wants to be taken for a bank."""
    gaps = bays(2 * HALF, (1, 1, 1), wide, wide - .06)
    with street(m):
        arches(m, 2 * HALF, DECK, gaps, spring, rise, DEEP, Segment, look.body, look.inside, ring=archring(.3, .05, "plain", False, False, tint=look.trim), steps=10, age=look.age)
        for a, b in between(2 * HALF, gaps):
            box(m, "stone", (a + .004, .004, WALK), (b - .004, DEEP - .004, spring), bevel=.003, cut=1.2, hide="tb", tint=look.trim)
            rustic(m, a + .008, b - .008, WALK + .3, spring, high=.45, long=1.2, out=.02, tint=look.trim, age=look.age)
            moulding(m, [(a, 0), (b, 0), (b, DEEP), (a, DEEP)], "foot", WALK, .3, .04, True, tint=look.trim, joint=0, steps=1)
    for s, a, b in SIDES:          # the outer faces of the corner piers
        with m.along(*((b, (HALF, FRONT)) if s > 0 else ((-HALF, FRONT), a))):
            rustic(m, .008, DEEP - .008, WALK + .3, spring, high=.45, long=1.2, out=.02, tint=look.trim, age=look.age)
    ends(m, look, spring, .5, Segment, ring=archring(.26, .04, None, False, False, tint=look.trim))
    overhead(m, look)


def paired(m, look, spring=2.36, gap=.4, r=.1):
    """Round arches on slim columns that stand two by two, the whole front no heavier than it has to be."""
    wide = gap + 3.2 * r
    gaps = bays(2 * HALF, (1, 1, 1), wide, wide + .04)
    with street(m):
        arches(m, 2 * HALF, DECK, gaps, spring, None, DEEP, tint=look.body, inside=look.inside, band_=(.13, .03, "stone", look.trim), age=look.age, steps=16)
        for a, b in between(2 * HALF, gaps):
            twins(m, (a + b) / 2, WALK, spring, DEEP, r, gap, look.trim, .46)
    ends(m, look, spring, .92, band_=(.13, .03, "stone", look.trim))
    overhead(m, look)


def slender(m, look, count=5, spring=2.58, r=.125):
    """Five narrow round arches on single columns, for a house that sells lace."""
    gaps = bays(2 * HALF, (1,) * count, .3, .34)
    with street(m):
        arches(m, 2 * HALF, DECK, gaps, spring, None, DEEP, tint=look.body, inside=look.inside, band_=(.1, .03, "stone", look.trim), age=look.age, steps=14)
        for a, b in between(2 * HALF, gaps):
            x = min(max((a + b) / 2, .2), 2 * HALF - .2)
            for w, z0, z1 in ((.2, WALK, WALK + .1), (.155, WALK + .1, WALK + .42), (.19, WALK + .42, WALK + .5)):
                box(m, "stone", (x - w, DEEP / 2 - w, z0), (x + w, DEEP / 2 + w, z1), bevel=.016, hide="b" if w != .155 else "tb", tint=look.trim)
            column(m, x, DEEP / 2, WALK + .5, spring - .1, "tuscan", r, tint=look.trim, plain=True, seg=14)
            box(m, "stone", (a - .04, -.045, spring - .1), (b + .04, DEEP + .03, spring), bevel=.012, tint=look.trim)
    ends(m, look, spring, .8, band_=(.1, .03, "stone", look.trim))
    overhead(m, look)


# of timber, iron and concrete ------------------------------------------------------------------------------------------

def framed(m, look, z, y, high=.26, wide=.16, tint=None, stuff="gloss", half=HALF - .06):
    """A beam along the street at y whose underside is at z, and one from it to the shop's wall at each end."""
    look_ = dict(bevel=.01, cut=2., tint=tint or look.trim)
    beam(m, stuff, (-half, y, z + high / 2), (half, y, z + high / 2), wide, high, **look_)
    for s in (-1, 1):
        beam(m, stuff, (s * (half - wide / 2), WALL, z + high / 2), (s * (half - wide / 2), y - wide / 2 + .02, z + high / 2), wide, high, **{**look_, "end": "none"})


def timber(m, look, xs=(-4.82, -2.9, -.98, .98, 2.9, 4.82), style="chamfer", wide=.17, z=3.34, reach=.5, kind="curve", drop=.0, wood=None, block=.3):
    """Timber posts on blocks of stone under a beam that carries the gallery, with a sawn bracket on each side of every post and pointed boards along the edge."""
    y, wood = FRONT - .16, wood or look.trim
    for x in xs:
        box(m, "coral", (x - .17, y - .17, WALK - .02), (x + .17, y + .17, WALK + block), bevel=.02, hide="b", tint=look.foottone)
        if style == "turned":
            turned(m, x, y, WALK + block, z, wide + .02, wood)
        else:
            post(m, x, y, WALK + block, z, style, wide, wood)
        for way in (-1, 1):
            if abs(x + way * .6) < HALF:
                bracket(m, x + way * wide / 2, y, z, (way, 0), reach, kind, look.brackets, .045)
    framed(m, look, z, y, tint=wood)
    if drop:
        valance(m, (HALF - .03, y + .09), (-HALF + .03, y + .09), z + .2, drop, look.brackets, .125), valance(m, (HALF - .01, WALL), (HALF - .01, y), z + .2, drop, look.brackets, .125)
        valance(m, (-HALF + .01, y), (-HALF + .01, WALL), z + .2, drop, look.brackets, .125)
    overhead(m, look, HALF - .012, FRONT - .04)


def iron(m, look, xs=(-4.8, -1.667, 1.667, 4.8), z=3.3):
    """Cast-iron columns and scrolled brackets under a beam that carries the whole front of the house: the newest thing, a hundred years ago."""
    y = FRONT - DEEP / 2
    for x in xs:
        ironpost(m, x, y, WALK, z, tint=look.iron, block="white")
        for way in (-1, 1):
            if abs(x + way) < HALF:
                spandrel(m, x + way * .05, y, z, way, .72, look.iron)
    with street(m):
        lintel(m, look, 2 * HALF, z, DEEP)
    for s, a, b in SIDES:
        with m.along(a, b):
            lintel(m, look, LONG, z, END, ends_=False)
    overhead(m, look)


def lintel(m, look, long, z, deep, ends_=True):
    """A plastered beam with a moulding along its foot."""
    box(m, "stucco", (0, 0, z), (long, deep, DECK), bevel=.012, cut=1., hide="t" + ("" if ends_ else "lr"), tint=look.body)
    moulding(m, [(0, deep), (0, 0), (long, 0), (long, deep)] if ends_ else (0, long), "string", z + .02, .12, .045, tint=look.trim, joint=0, steps=1)
    runs(m, 0, long, DECK, .5, look.age)


def concrete(m, look, xs=(-4.84, -1.85, 1.85, 4.84), wide=.26, z=3.02):
    """Square posts of bare concrete under a deep box of sheet metal that says what is sold: what a house gets when the old front has come down in a storm."""
    y = FRONT - .2
    for x in xs:
        box(m, "form", (x - wide / 2, y - wide / 2, WALK), (x + wide / 2, y + wide / 2, z + .3), bevel=.014, cut=.8, hide="tb", tint=look.posts)
        box(m, "paint", (x - wide / 2 - .006, y - wide / 2 - .006, WALK), (x + wide / 2 + .006, y + wide / 2 + .006, 1.05), bevel=.014, hide="tb", tint=look.shut)
        for turn in range(4):
            with m.at(x, y, 0, turn=90 * turn):
                band(m, "splash", -wide / 2, wide / 2, WALK, .6, .8, -wide / 2 - .007)
    framed(m, look, z + .28, y, .34, .22, look.posts, "concrete")
    for s in (-1, 1):          # from the beam to the edge of the floor above
        x0, x1 = sorted((s * 4.9, s * (HALF - .018)))
        box(m, "concrete", (x0, WALL, z + .58), (x1, FRONT - .04, z + .61), bevel=0, cut=2., hide="t", tint=look.posts)
    overhead(m, look, HALF - .2, y - .1)


ARCADES = dict(round=round_arches, rusticated=rusticated, paired=paired, slender=slender, timber=timber, iron=iron, concrete=concrete)


def arcade(m, look):
    """The walk under the house and all that stands and hangs in it, but for the shop itself."""
    walk(m, HALF, WALL, 7., WALK, stuff=look.paving, tint=look.pavetint, kerb=look.kerb, age=look.age)
    ARCADES[look.arcade](m, look, **look.arcadehow)
    y = (WALL + FRONT - DEEP) / 2
    for x in np.atleast_1d(look.lampsat):
        LAMPS[look.lamps](m, x, y)


def fan(m, x, y, z, drop=.3, r=.6, tint="varnish"):
    """A ceiling fan with a lamp under it. 190 triangles, fittings.ceiling_fan has 530."""
    with m.at(x, y, z - drop, turn=m.rnd(0, 72)):
        rod(m, "iron", (0, 0, 0), (0, 0, drop), .014, 6, tint="bone")
        lathe(m, "gloss", [(.0, -.09), (.07, -.08), (.11, -.03), (.11, .03), (.05, .07), (.05, .1)], seg=9, limit=50, tint="bone")
        lathe(m, "lamp", [(0, -.17), (.05, -.155), (.07, -.12), (.055, -.085)], seg=8, limit=80, tint="white")
        for k in range(5):
            with m.at(turn=72 * k, lean=10):
                q = [(.1, -.035, 0), (r, -.065, 0), (r, .065, 0), (.1, .035, 0)]
                m.quads(tint, [q, [(a, b, -.0002) for a, b, _ in q[::-1]]]), beam(m, "iron", (.08, 0, .004), (.2, 0, .004), .03, .008, bevel=0, tint="bone")


# lights and fans along the middle of the walk, over the heads of the people
LAMPS = dict(lantern=lambda m, x, y: lantern(m, x, y, CEILING), fan=lambda m, x, y: fan(m, x, y, CEILING),
             tin=lambda m, x, y: tinlamp(m, x, y, 2.95, CEILING - 3.1), tube=lambda m, x, y: tube_light(m, x, y, CEILING + .002, 1.3))
