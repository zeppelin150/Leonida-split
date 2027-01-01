"""What a shop hangs out to be known by from the far end of the street: an anchor, three golden balls, a fish as long as a boat.

Every house of the rows that has one has another. In the frame of its front (rows_house.street), or about the spot that it stands on.
"""
import math

import numpy as np

from parts import marine_more
from parts.screens import scroll
from parts.wear import stain
from shop.colour import tint as paint
from shop.solids import beam, box, lathe, plate, rod


# the ship chandler's ------------------------------------------------------------------------------------------------------

def hoist(m, z=9.75, out=.8, drop=.75, size=1.35, tint="rust"):
    """The beam in a merchant's gable that goods were hauled up by, and the anchor that has hung from it since the last ship. 420 triangles."""
    beam(m, "varnish", (0, .4, z), (0, -out, z), .2, .24, bevel=.02, end="bevel")
    beam(m, "varnish", (0, 0, z - .62), (0, -out * .62, z - .1), .12, .12, bevel=.01, end="none")
    for s in (-1, 1):
        box(m, "iron", (s * .105 - .008, -out + .04, z - .16), (s * .105 + .008, -out + .16, z + .16), bevel=0, tint="black")
    y = -out + .12
    # a block with its sheave
    box(m, "varnish", (-.055, y - .07, z - .5), (.055, y + .07, z - .3), bevel=.03), rod(m, "iron", (-.075, y, z - .4), (.075, y, z - .4), .02, 7)
    rod(m, "iron", (0, y, z - .3), (0, y, z - .1), .014, 6)
    rod(m, "rope", (0, y, z - .5), (0, y, z - drop - .04), .02, 6, end="none")
    marine_more.anchor(m, 0, y, z - drop, size, "stock", tint)
    rod(m, "rope", (.03, y, z - .5), (.1, -.05, z - 2.6), .012, 5, end="none")


def irons(m, spots, size=.34, kind="x"):
    """The ends of the rods that hold an old front to its floors: two irons crossed, or an S. 50 triangles."""
    for x, z in spots:
        if kind == "x":
            for a in (45, -45):
                c, s = math.cos(math.radians(a)) * size, math.sin(math.radians(a)) * size
                beam(m, "iron", (x - c, -.02, z - s), (x + c, -.02, z + s), .06, .03, up=(0, -1, 0), bevel=.006, tint="black")
        else:
            with m.at(0, -.03, 0):
                scroll(m, x, z, size * 2, "S", flat=True, tint="black", r=.014, count=12)
        nut(m, x, z), stain(m, "rustrun", x, z - size * .5, .14, 1., .8)


def nut(m, x, z, y=-.03, r=.05):
    """The round head of a bolt in a wall."""
    with m.at(x, y, z, tip=90):
        lathe(m, "iron", [(r, 0), (r * .8, .03), (0, .045)], seg=7, limit=60, tint="black")


# the pawnbroker's ------------------------------------------------------------------------------------------------------------

def balls(m, x, z, out=1., r=.17, tint="gold", iron="black"):
    """Three golden balls under an iron arm: money is lent here. 620 triangles."""
    beam(m, "iron", (x, 0, z), (x, -out - .16, z), .045, .045, bevel=.006, tint=iron), box(m, "iron", (x - .07, -.02, z - .62), (x + .07, 0, z + .16), bevel=.006, tint=iron)
    with m.at(x, 0, z, turn=90):
        scroll(m, -out * .46, -.27, .5, "S", flat=False, tint=iron, r=.012, count=13)
    top = z + .02
    for dx, dy, drop in ((0, -out - .1, .16), (0, -out + .42, .16), (0, -out + .16, .5)):
        rod(m, "iron", (x + dx, dy, top), (x + dx, dy, top - drop - .02), .01, 5, tint=iron)
        a = np.linspace(-math.pi / 2, math.pi / 2, 9)
        lathe(m, "brass", [(abs(r * math.cos(t)), r * math.sin(t)) for t in a], x + dx, dy, top - drop - r, 12, limit=60, tint=tint)


def arms(m, x, z, w=1.15, tint="white"):
    """The arms of a house over its front, in stone."""
    from parts.mouldings import carved
    carved(m, "arms", x, z, w, tint=tint)


# the fisherman's ------------------------------------------------------------------------------------------------------------

def dorado(m, x, y, z, long=3.4, back="#2e8f7a", side="#e9c437", belly="#f1ead2", turn=0.):
    """A dolphin fish of sheet iron, its blunt head to the left. z is its middle. 480 triangles."""
    u = np.array([0, .015, .05, .12, .22, .36, .52, .68, .82, .93, 1.])
    up = long * np.array([.005, .06, .105, .128, .128, .118, .098, .074, .05, .032, .026])
    low = long * np.array([.005, .04, .07, .09, .098, .093, .078, .058, .038, .026, .022])
    thick = long * np.array([.002, .035, .056, .068, .07, .062, .05, .036, .022, .012, .008])
    with m.at(x, y, z, turn=turn):
        body(m, long * (u - .5), up, low, thick, (back, side, belly))
        for shape, tint, t in ((((-.4, .12), (-.3, .19), (-.1, .185), (.1, .155), (.3, .105), (.4, .065), (.38, .04), (.1, .085), (-.2, .12)), back, .025),
                               (((.48, .0), (.56, .15), (.66, .2), (.585, .0), (.66, -.19), (.55, -.13)), side, .03),
                               (((.0, -.09), (.22, -.055), (.3, -.06), (.24, -.1), (.1, -.13)), side, .025)):
            plate(m, "gloss", [(long * p, long * q) for p, q in shape[::-1]], t, tint=tint)
        for way in (1, -1):
            with m.at(-long * .2, -way * long * .066, -long * .02, turn=0 if way > 0 else 180):
                plate(m, "gloss", [(0, 0), (long * .1, -long * .05), (long * .14, -long * .03), (long * .12, 0), (long * .04, long * .025)][::way], .02, y=-.03, tint=back)
            with m.at(-long * .425, -way * long * .048, long * .02, tip=90 * way):
                lathe(m, "gloss", [(long * .024, 0), (long * .022, .012), (0, .02)], seg=10, limit=60, tint="white")
                lathe(m, "gloss", [(long * .012, .016), (0, .03)], seg=8, limit=60, tint="black")


def body(m, xs, up, low, thick, paints, seg=12):
    """A beast's body along x from rings: how far each reaches up, down and to the sides; its back, flanks and belly each in its own paint."""
    a = np.linspace(0, 2 * np.pi, seg + 1)[::-1]
    high = np.cos(a)
    net = np.array([[(x, t * math.sin(k), (r if math.cos(k) > 0 else s) * math.cos(k)) for k in a] for x, r, s, t in zip(xs, up, low, thick)])
    tone = np.where(high[:, None] > .55, paint(paints[0]), np.where(high[:, None] > -.5, paint(paints[1]), paint(paints[2])))
    m.grid("gloss", net, None, net[..., (0, 2)], tint=np.tile(tone, (len(xs), 1)), vary=.02)


def perch(m, text, y=0., foot=8.9, z=9.5, w=3.3, h=.56, tint="white", ink="coral", beast=dorado, **how):
    """A name on two posts over a ridge, and the beast it is about on top of it. 300 triangles and the beast."""
    from .rows_signs import nameboard
    for x in (-w * .3, w * .3):
        beam(m, "bare", (x, y, foot), (x, y, z + h + .25), .09, .09, bevel=0), beam(m, "bare", (x, y, z), (x, y + 1.1, foot), .07, .07, bevel=0)
    with m.at(0, y - .05, 0):
        nameboard(m, text, w, h, 0, z - h / 2, "slab", ink, tint, ink, age=.8, hide="")
    beast(m, 0, y, z + h / 2 + .42, **how)
