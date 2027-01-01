"""What gives the long walls and the backs of the arcaded shops shapes of their own, so that ten of them in a row don't read as one house in ten paints.

Units for openings come first, used as Opening(w, h, what), then what is hung on a wall or painted on it. All of it is drawn in the frame of a wall, x along
it, outside is -y, and keeps within an arm's length of it.
"""
import math

import numpy as np

from parts import roofs, windows
from parts.rooms import one_room, pane, seen
from parts.walls import reveals
from parts.wear import stain
from shop.colour import shade
from shop.outline import circle
from shop.solids import beam, box, lathe, rod, sweep, tube

from parts.arcades import ironrail
from .shops_goods import jacketed
from .shops_openings import showcase
from .shops_shell import DECK
from .shops_signs import fitted, onwall, ray, words


def slats(m, x0, x1, z0, z1, y=0., step=.125, deep=.05, tint="green"):
    """Louvres shut against the sun, between two uprights: faces that lean back, and the shade under each. 4 triangles a slat."""
    lows = np.linspace(z0, z1, max(1, round((z1 - z0) / step)) + 1)
    m.quads("gloss", [[(x0, y, a), (x1, y, a), (x1, y + deep, b), (x0, y + deep, b)] for a, b in zip(lows, lows[1:])], tint=tint, vary=.04)
    m.quads("gloss", [[(x0, y + deep, b), (x1, y + deep, b), (x1, y, b), (x0, y, b)] for b in lows[1:-1]], tint=shade(tint, .45))


# openings -------------------------------------------------------------------------------------------------------------------

def sleeping(m, w, h, tint="green", trim="white", bays=6, awake=(2, 4)):
    """A sleeping porch shut in with louvres, as they have been here since before there were fans; those who can't sleep have pushed a flap out. 560 triangles."""
    reveals(m, [(-w / 2, 0, w / 2, h)], .1, "stucco", trim)
    xs = np.linspace(-w / 2, w / 2, bays + 1)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        mid = (a + b) / 2
        if k in awake:
            pane(m, seen(m, "home", b - a), a, 0, b, h, (a, 0, b, h), .052, .95)          # against the uprights, or one looks past its edge
            beam(m, "gloss", (mid, -.03, h - .03), (mid, -.44, .1 * h), b - a - .05, .035, bevel=0, tint=tint)
            for s in (-.3, .3):
                rod(m, "iron", (mid + s, 0, .05), (mid + s, -.42, .1 * h), .008, 4, end="none", tint="charcoal")
        else:
            slats(m, a + .03, b - .03, 0, h, .015, tint=tint), beam(m, "gloss", (a, .02, h * .48), (b, .02, h * .48), .07, .05, up=(0, -1, 0), bevel=0, hide="b", end="none", tint=tint)
    for x in xs:
        beam(m, "gloss", (x, .01, 0), (x, .01, h), .08, .08, up=(0, -1, 0), bevel=0, hide="b", end="none", tint=trim)
    for z, high, out in ((-.049, .09, .1), (h + .054, .1, .05)):
        box(m, "stone", (-w / 2 - .08, -out, z - high / 2), (w / 2 + .08, .1, z + high / 2), bevel=.01, cut=2., tint=trim)


def corner_shop(m, w, h, tint="navy", stripe="white"):
    """The shop's second window, round the corner: two who are dressed already, and the awning that keeps them from fading. 1,100 triangles."""
    showcase(m, w, h, goods=("shopcloth",), trim=tint, tint=tint, riser=.5, room="shop", transom=.42)
    for x, cloth, tie, high in ((-.74, "#6d3f5b", "gold", 1.42), (.62, "#b9a888", "navy", 1.34)):
        jacketed(m, x, .36, .53, cloth, tie, high, m.rnd(-25, 25))
    windows.awning(m, w + .5, .46, .36, tint, stripe, .24, .13, z=h + .46)


class Porthole:
    """A round window, r its half width, in a ring that stands off the wall. 310 triangles."""

    def __init__(self, r=.42, tint="white", ring="royal", room="home", stuff="stucco", deep=.13):
        self.r, self.tint, self.ring, self.room, self.stuff, self.deep = r, tint, ring, room, stuff, deep

    def hole(self, x, z):
        return x - self.r, z, x + self.r, z + 2 * self.r

    def draw(self, m):
        r, turns = self.r, np.radians(np.arange(24) * 15)          # the corners of its hole among them
        way = np.stack([np.cos(turns), np.sin(turns)], -1)
        inner, outer = ([(x, z + r) for x, z in p * r] for p in (way, way / np.abs(way).max(1, keepdims=True)))
        pairs = list(zip(inner, inner[1:] + inner[:1], outer, outer[1:] + outer[:1]))
        m.quads(self.stuff, [[(a[0], 0, a[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (b[0], 0, b[1])] for a, b, c, d in pairs], tint=self.tint)
        m.quads("gloss", [[(b[0], 0, b[1]), (b[0], self.deep, b[1]), (a[0], self.deep, a[1]), (a[0], 0, a[1])] for a, b, _, _ in pairs], tint="white")
        pane(m, seen(m, self.room, 2 * r), -r, 0, r, 2 * r, (-r, 0, r, 2 * r), self.deep * .7, .9)
        sweep(m, "gloss", [(-.015, .0), (.09, 0), (.075, .04), (0, .05)], [(x, 0, z) for x, z in inner], up=(0, -1, 0), closed=True, limit=40, tint=self.ring)


def workroom(m, w, h, tint="charcoal", bays=8, rows=3, tipped=5):
    """A workroom's wall of glass, for the even light on that side: thin bars of steel, one light tipped open. 230 triangles."""
    xs, zs, frame = np.linspace(-w / 2, w / 2, bays + 1), np.linspace(0, h, rows + 1), (-w / 2, 0, w / 2, h)
    reveals(m, [frame], .15, "stucco", "white")
    with one_room(m, frame):
        place = seen(m, "shop", w)
        for a, b in zip(xs[::2], xs[2::2]):
            pane(m, place, a, 0, b, h, frame, .1, m.rnd(.85, 1.))
        with m.at((xs[tipped] + xs[tipped + 1]) / 2, .03, h - .03, tip=24):
            half, low = (xs[1] - xs[0]) / 2, zs[2] - h + .04
            pane(m, place, -half + .03, low, half - .03, -.03, (-w / 2 - xs[tipped], -h, w / 2 - xs[tipped], 0), 0, 1.)
            for a, b in (((-half + .02, low), (-half + .02, 0)), ((half - .02, low), (half - .02, 0)), ((-half, low), (half, low)), ((-half, -.02), (half, -.02))):
                beam(m, "steel", (a[0], 0, a[1]), (b[0], 0, b[1]), .045, .03, up=(0, -1, 0), bevel=0, tint=tint)
    for k, x in enumerate(xs):
        beam(m, "steel", (x, .07, 0), (x, .07, h), .035 if 0 < k < bays else .07, .05, up=(0, -1, 0), bevel=0, end="none", tint=tint)
    for k, z in enumerate(zs):
        beam(m, "steel", (-w / 2, .075, z), (w / 2, .075, z), .03 if 0 < k < rows else .07, .04, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=tint)
    box(m, "stone", (-w / 2 - .1, -.1, -.09), (w / 2 + .1, .1, -.004), bevel=.012, cut=2., tint="white"), box(m, "stone", (-w / 2 - .14, -.05, h), (w / 2 + .14, 0, h + .17), bevel=.012, cut=2., hide="f", tint="white")


# hung on a wall -----------------------------------------------------------------------------------------------------------

def hoist(m, x, z=6.66, out=.8, cleat=1.62, tint="umber"):
    """The beam over a loading door, its wheel, and the rope that comes down beside the gate: everything that is sold below went up here first. 190 triangles."""
    beam(m, "dock", (x, .05, z), (x, -out, z), .15, .2, bevel=.012, tint=tint)
    box(m, "iron", (x - .085, -out - .005, z - .11), (x + .085, -out + .07, z + .11), bevel=0, tint="charcoal"), rod(m, "iron", (x, -out + .2, z - .1), (x, -out + .2, z - .27), .012, 5, tint="charcoal")
    with m.at(x, -out + .17, z - .36, tip=90):
        lathe(m, "iron", [(.13, -.03), (.13, -.022), (.105, -.01), (.105, .01), (.13, .022), (.13, .03), (0, .03)], seg=10, tint="slate"), lathe(m, "iron", [(0, -.03), (.13, -.03)], seg=10, tint="slate")
    y, top = -out + .17, z - .36
    tube(m, "rope", [(x - .11, y, top), (x - .11, y + .02, 3.5)], .014, 5, end="none"), tube(m, "iron", [(x - .11, y + .02, 3.52), (x - .11, y + .02, 3.4), (x - .05, y + .02, 3.32), (x - .11, y + .02, 3.25), (x - .18, y + .02, 3.32)], .014, 5, tint="charcoal")
    tube(m, "rope", [(x + .11, y, top), (x + cleat * .6, y * .5, 3.4), (x + cleat, -.08, 1.45)], .014, 5, end="none"), beam(m, "iron", (x + cleat, -.07, 1.28), (x + cleat, -.07, 1.56), .03, .04, up=(0, -1, 0), bevel=0, tint="charcoal")
    for k in range(3):
        sweep(m, "rope", [(-.012, -.012), (.012, -.012), (.012, .012), (-.012, .012)], [(x + cleat + (.05 + .012 * k) * math.cos(t), -.1 - .018 * k, 1.18 + (.24 + .02 * k) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], up=(0, -1, 0), closed=True)


def boat_door(m, x, w=2.7, h=2.55, tint="royal", word="BOTES"):
    """A wide door of planks that hangs from a rail on two wheels, for what doesn't go through the other one. 230 triangles."""
    box(m, "paint", (x - w / 2, -.07, .05), (x + w / 2, -.04, h), bevel=0, tint=shade(tint, .4))
    edges = np.linspace(x - w / 2, x + w / 2, round(w / .27) + 1)
    for a, b in zip(edges, edges[1:]):
        box(m, "paint", (a + .005, -.095, .05 + m.rnd(0, .015)), (b - .005, -.07, h), bevel=0, hide="f", tint=tint, vary=.07)
    for z in (.32, h * .52, h - .28):
        beam(m, "paint", (x - w / 2 + .03, -.11, z), (x + w / 2 - .03, -.11, z), .16, .03, up=(0, -1, 0), bevel=0, hide="b", tint=tint)
    for s in (-1, 1):
        beam(m, "paint", (x + s * (w / 2 - .1), -.108, .42), (x + s * .08, -.108, h * .52 - .1), .14, .026, up=(0, -1, 0), bevel=0, hide="b", tint=tint)
        beam(m, "iron", (x + s * w * .32, -.118, h - .42), (x + s * w * .32, -.118, h + .17), .06, .012, up=(0, -1, 0), bevel=0, tint="charcoal")
        with m.at(x + s * w * .32, -.1, h + .17, tip=90):
            lathe(m, "iron", [(0, -.02), (.075, -.02), (.075, .03), (0, .03)], seg=9, tint="slate")
    beam(m, "iron", (x - w * .56, -.085, h + .1), (x + w * 1.02, -.085, h + .1), .07, .025, up=(0, -1, 0), bevel=0, cut=9., tint="rust")
    for k in np.linspace(-.52, .98, 5):
        beam(m, "iron", (x + k * w, 0, h + .1), (x + k * w, -.085, h + .1), .05, .05, bevel=0, end="none", tint="rust")
    beam(m, "iron", (x + w / 2 - .17, -.16, 1.0), (x + w / 2 - .17, -.16, 1.34), .03, .03, up=(0, -1, 0), bevel=0, tint="charcoal"), box(m, "brass", (x + w / 2 - .06, -.15, .98), (x + w / 2 + .02, -.1, 1.08), bevel=.006, tint="gold")
    onwall(m, [("white", words(word, "heavy", .34, x, h * .72))], .99, 1., y=-.0962, swing=.02, base=0)
    stain(m, "rustrun", x - w * .32, h + .1, .2, 1.1, .5, -.096), stain(m, "moss", x, .2, 2.2, .7, .7, -.126, flat=True)


def outlook(m, x, z=3.98, w=2.7, h=2.28, out=.46, tint="sage", trim="white", tiles=None):
    """A closed balcony as the first settlers brought it from the Canaries: one sees the whole street from it, and the street sees nobody. 560 triangles."""
    with m.at(x, 0, z):
        box(m, "gloss", (-w / 2 - .06, -out - .07, -.12), (w / 2 + .06, 0, 0), bevel=.012, cut=1.6, hide="f", tint=trim)
        for s in (-.44, 0, .44):
            _bracket(m, s * w, out, trim)
        for a, b, bays, posts in (((-w / 2, -out), (w / 2, -out), 3, 4), ((w / 2, -out), (w / 2, 0), 1, 0), ((-w / 2, 0), (-w / 2, -out), 1, 0)):
            with m.along(a, b):
                _shuttered(m, math.dist(a, b), h, bays, posts, tint, trim)
        box(m, "gloss", (-w / 2 - .05, -out - .05, h), (w / 2 + .05, 0, h + .1), bevel=.01, cut=1.6, hide="f", tint=trim)
        low, high, far = h + .1, h + .42, out + .16
        roofs.cover(m, "paletile", [(-w / 2 - .14, -far, low), (w / 2 + .14, -far, low), (w / 2 + .14, 0, high), (-w / 2 - .14, 0, high)], tiles, pitch=.31)
        m.quads("gloss", [[(-w / 2 - .14, 0, high - .01), (w / 2 + .14, 0, high - .01), (w / 2 + .14, .012 - far, low - .008), (-w / 2 - .14, .012 - far, low - .008)]], tint=trim)
        top, front = low + .32 * (1 - (out + .044) / far), -out - .044          # under the tiles one would look in over the front
        m.quads("gloss", [[(-w / 2 - .05, front, low - .01), (w / 2 + .05, front, low - .01), (w / 2 + .05, front, top), (-w / 2 - .05, front, top)]], tint=trim)
        for s in (-1, 1):          # its ends: a board up the edge of the tiles, and the wall under it closed down to the floor of the roof
            beam(m, "gloss", (s * (w / 2 + .145), -far, low + .012), (s * (w / 2 + .145), 0, high + .012), .03, .11, up=(0, 0, 1), bevel=0, tint=trim)
            p = [(s * (w / 2 + .05), -far + .06, low), (s * (w / 2 + .05), 0, low), (s * (w / 2 + .05), 0, high - .02)]
            m.put("gloss", p if s > 0 else p[::-1], [(0, 1, 2)], tint=trim)


def _bracket(m, x, out, tint):
    """A sawn bracket: a post on the wall, an arm under the floor, and the brace between them."""
    for a, b, wide in (((0, -.12), (0, -.72), .09), ((-.03, -.16), (-out + .03, -.16), .08), ((-.02, -.64), (-out + .1, -.2), .08)):
        beam(m, "gloss", (x, a[0] - .035, a[1]), (x, b[0] - .035, b[1]), .07, wide, up=(1, 0, 0) if a[0] == b[0] else (0, 0, 1), bevel=0, hide="", tint=tint)


def _shuttered(m, long, h, bays, posts, tint, trim, sill=.92):
    """One side of a closed balcony: panels below, louvres above, rails between, and the posts, which the front has for all of them."""
    xs = np.linspace(0, long, bays + 1)
    for a, b in zip(xs, xs[1:]):
        m.quads("gloss", [[(a, .015, .05), (b, .015, .05), (b, .015, sill), (a, .015, sill)]], tint=tint)
        if b - a > .5:
            box(m, "gloss", (a + .15, -.012, .2), (b - .15, .015, sill - .14), bevel=.02, hide="f", tint=tint), slats(m, (a + b) / 2, b - .03, sill + .05, h - .05, -.005, .135, .05, tint)
            beam(m, "gloss", ((a + b) / 2, 0, sill), ((a + b) / 2, 0, h), .05, .05, up=(0, -1, 0), bevel=0, hide="b", end="none", tint=tint), slats(m, a + .03, (a + b) / 2, sill + .05, h - .05, -.005, .135, .05, tint)
        else:
            slats(m, a + .03, b - .03, sill + .05, h - .05, -.005, .135, .05, tint)
    for x in xs[:posts]:
        beam(m, "gloss", (x, 0, 0), (x, 0, h), .09, .09, up=(0, -1, 0), bevel=.008, end="none", tint=trim)
    for z in (.05, sill, h - .04):
        beam(m, "gloss", (0, 0, z), (long, 0, z), .08, .07, up=(0, -1, 0), bevel=.006, hide="b", end="none", tint=trim)


def flat_balcony(m, x0, x1, out=.72, iron="white", tint="chalk"):
    """A slab of concrete that came later than the house, and the railing round it. 90 triangles a metre."""
    box(m, "concrete", (x0, -out, DECK - .14), (x1, 0, DECK), bevel=.012, cut=1., hide="f", tint=tint)
    a, b, y = x0 + .05, x1 - .05, -out + .05
    for p, q in (((a, 0), (a, y)), ((a, y), (b, y)), ((b, y), (b, 0))):
        ironrail(m, p, q, DECK, .95, iron)
    for x in np.linspace(x0 + .3, x1 - .3, 4):
        stain(m, "drip", x, DECK - .14, .3, .9, .6)


def stairwell(m, x, z0=2.66, z1=6.62, w=1.7, cols=4, tint="#b9b5a6"):
    """The stairs to the flats, behind blocks with holes in them: the only window they have, with a lamp that burns day and night. 560 triangles."""
    rows = round((z1 - z0) / (w / cols))
    m.quads("dark", [[(x - w / 2, -.006, z0), (x + w / 2, -.006, z0), (x + w / 2, -.006, z1), (x - w / 2, -.006, z1)]], tint="grey"), box(m, "lamp", (x - .16, -.035, 4.72), (x + .16, -.008, 4.8), bevel=0, tint="white")
    xs, zs, look = np.linspace(x - w / 2, x + w / 2, cols + 1), np.linspace(z0, z1, rows + 1), dict(up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=tint)
    for v in xs[1:-1]:
        beam(m, "concrete", (v, -.07, z0), (v, -.07, z1), .045, .09, **look)
    for v in zs[1:-1]:
        beam(m, "concrete", (xs[0], -.068, v), (xs[-1], -.068, v), .045, .09, **look)
    for i, (a, b) in enumerate(zip(xs, xs[1:])):
        for k, (c, d) in enumerate(zip(zs, zs[1:])):
            p, q = ((a, c), (b, d)) if (i + k) % 2 else ((a, d), (b, c))
            beam(m, "concrete", (p[0], -.062, p[1]), (q[0], -.062, q[1]), .05, .07, **look)
    for lo, hi in (((xs[0] - .14, z0 - .14), (xs[0], z1 + .14)), ((xs[-1], z0 - .14), (xs[-1] + .14, z1 + .14)), ((xs[0], z0 - .14), (xs[-1], z0)), ((xs[0], z1), (xs[-1], z1 + .14))):
        box(m, "concrete", (lo[0], -.17, lo[1]), (hi[0], 0, hi[1]), bevel=0, cut=1.2, hide="f", tint=tint)
    box(m, "concrete", (x - w / 2 - .3, -.45, z0 - .3), (x + w / 2 + .3, 0, z0 - .15), bevel=.012, cut=1.2, hide="f", tint=tint)
    stain(m, "drip", x - .8, z0 - .3, .3, 1.2, .8), stain(m, "drip", x + .85, z0 - .3, .25, .9, .7)


def letterboxes(m, x, z=1.55, count=3):
    """A tin box and a bell for each family, and who lives there. 24 triangles a family."""
    for k in range(count):
        a = x + k * .3
        box(m, "steel", (a - .13, -.11, z - .18), (a + .13, 0, z + .18), bevel=0, hide="f", tint=("silver", "grey", "bottle")[k % 3]), m.quads("dark", [[(a - .09, -.1115, z + .08), (a + .09, -.1115, z + .08), (a + .09, -.1115, z + .1), (a - .09, -.1115, z + .1)]], tint="black")
    onwall(m, [("white", words("1 2 3", "block", .11, x + .3, z - .06))], .97, y=-.107, swing=.02, base=0), onwall(m, [("oxblood", words("APTOS", "block", .17, x + .3, z + .33))], .96, swing=.03, base=0)
    stain(m, "rustrun", x, z - .18, .2, .8, .6), stain(m, "rustrun", x + .62, z - .18, .2, 1., .7)


# painted ------------------------------------------------------------------------------------------------------------------

def sundial(m, x, z, r=.95):
    """The admiral's own, cut for a town two hundred miles off and wrong by twenty minutes ever since. It counts only the bright hours and says so."""
    foot = z + r * .34
    hours = [ray(x, foot, r * (.5 if a % 30 else .36), r * (.86 if a % 30 else .78), a, .035 if a % 30 else .06) for a in range(90, 271, 15)]
    names = [q for a, word in ((180, "XII"), (135, "IX"), (225, "III"), (98, "VI"), (262, "VI")) for q in words(word, "roman", .17, x + 1.14 * r * math.sin(math.radians(a)), foot + 1.14 * r * math.cos(math.radians(a)), .03)]
    sun = [[circle(.17, 14, x, foot)]] + [[ray(x, foot, .2, .31, a, .07)] for a in range(-75, 76, 25)]
    onwall(m, [("gold", [[circle(r * 1.37, 28, x, z)]]), ("navy", [[circle(r * 1.3, 28, x, z)]])], .985, 1.4, swing=.03, base=2)
    onwall(m, [("cream", [[q] for q in hours] + names), ("gold", sun)], .995, 2., -.004, swing=.02, base=0)
    onwall(m, [("navy", fitted("SOLO CUENTO LAS HORAS CLARAS", "roman", 3.7, .2, x, z - r * 1.37 - .14, .03))], .995, swing=.02)
    rod(m, "brass", (x, 0, foot), (x, -.42, foot - .46), .016, 6, tint="gold"), rod(m, "brass", (x, 0, foot - .62), (x, -.4, foot - .44), .011, 5, tint="gold")


def ghost(m, x, w=6.1, floor=2.72, eave=5.15, ridge=6.72):
    """The boarding house next door came down in one night, in September. The colours of its rooms are still on this wall, the holes its joists left, the line of
    its roof, the stairs, and a mirror that nobody can reach. 500 triangles."""
    a, b, mid = x - w / 2, x + w / 2, x - w * .08
    room = lambda x0, x1, z0, z1: [[np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])]]
    steps = [p for k in range(11) for p in ((mid + .42 + k * .25, .05 + k * .225), (mid + .42 + k * .25, .05 + (k + 1) * .225))]
    under = np.array([*steps, (b, steps[-1][1]), (b, .03), (mid + .42, .03)])[::-1]          # nobody painted what the stairs hid
    onwall(m, [("aqua", room(a, mid - .06, .03, floor - .14)), ("mustard", room(mid + .06, b, .03, floor - .14)), ("#cf8f8a", [[np.array([(a, floor + .13), (b, floor + .13), (b, eave), (x, ridge), (a, eave)])]]),
               ("#a3927b", [[under]]), ("#8d4f4a", room(a + .5, a + 1.5, floor + .13, floor + 2.1)), ("#eadfd6", room(x + 1.2, x + 1.75, 4.1, 4.8) + room(a + .6, a + 1.25, 1.5, 2.05))], .9, 1.1, swing=.16, base=3)
    m.quads("tiles", [[(a, -.016, .03), (mid - .9, -.016, .03), (mid - .9, -.016, 1.12), (a, -.016, 1.12)], [(mid - .9, -.016, .03), (mid - .45, -.016, .03), (mid - .45, -.016, .78), (mid - .9, -.016, .78)]], tint="white")
    holes = np.arange(a + .22, b - .1, .43)
    m.quads("dark", [[(h - .06, -.012, floor - .11), (h + .06, -.012, floor - .11), (h + .06, -.012, floor + .1), (h - .06, -.012, floor + .1)] for h in holes], tint="charcoal")
    for h in holes[[2, 3, 7, 11]]:
        box(m, "dock", (h - .05, -m.rnd(.1, .34), floor - .1), (h + .05, 0, floor + .08), bevel=0, hide="f", tint="#c9b59a", vary=.15)
    for p, q, y in (((a - .22, eave - .2), (x + .03, ridge + .03), -.014), ((b + .22, eave - .2), (x - .03, ridge + .03), -.018)):          # where its roof was let into the wall
        beam(m, "asphalt", (p[0], y, p[1]), (q[0], y, q[1]), .17, .016, up=(0, -1, 0), bevel=0, cut=1.2, hide="b", tint="grey")
    beam(m, "zinc", (b - .9, -.05, eave + .55), (b - 1.9, -.07, eave + 1.06), .2, .008, up=(0, -.5, 1), bevel=0, tint="rust")
    stain(m, "soot", mid, 5.6, .9, 4.6, .95, -.02), stain(m, "soot", mid, 2.3, .8, 2., .8, -.02)
    box(m, "varnish", (x + .5, -.05, 4.3), (x + .95, -.012, 4.95), bevel=.01, hide="f"), m.quads("chrome", [[(x + .54, -.052, 4.34), (x + .91, -.052, 4.34), (x + .91, -.052, 4.91), (x + .54, -.052, 4.91)]], tint="silver")
