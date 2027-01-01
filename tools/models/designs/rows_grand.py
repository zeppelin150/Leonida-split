"""The houses that wanted to be something better: a hotel under a roof of slates with round windows in it, a loggia of pointed arches, and a roof whose end is
cut off slantwise, as a house may have that stands at the corner.

Fronts are drawn in the frame of rows_house.street, roofs in the world's.
"""
import math

import numpy as np

from parts import roofs, tops
from parts.arcades import Segment, arches, bays, between, boarded
from parts.mouldings import moulding, stones
from parts.orders import column
from shop.solids import box, lathe

from .rows_arcades import crossing, overhead, soft, under_eave
from .rows_fronts import cheeks, decking
from .rows_gables import dormer, iron_crest
from .rows_house import DECK, DEEP, WALK, flank, joined, opened, rear, rounding, sheet, street
from .rows_tops import dressed, ridge_of, strew
from .rows_wear import band

LOW, JUTS = .1, .03          # how far over the eave the slates begin, and how far they end before the wall to the neighbours


# slates ---------------------------------------------------------------------------------------------------------------------------------------

def _slates(m, half, inset, eave, z0, z1, tint):
    """One side of it: the bent field of slates, the roll of zinc along its top and the drip at its foot."""
    bend = [(0., 0.), (.2, .1), (.42, .3), (.62, .56), (1., 1.)]          # in from the face and up, in shares
    line = [(.02 + inset * a, z0 + (z1 - z0) * b) for a, b in bend]
    xs, low = np.linspace(-half, half, 7), z0 - .02
    run = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(line, line[1:])])])
    m.grid("asphalt", np.array([[(x, q, z) for x in xs] for q, z in line]), None, [[(x, v) for x in xs] for v in run], tint=tint, vary=.05)
    box(m, "zinc", (-half, inset - .1, z1 - .05), (half, inset + .2, z1 + .1), bevel=.03, cut=2., hide="lr", tint="grey")
    m.quads("zinc", [[(-half, -.03, low), (half, -.03, low), (half, .05, z0 + .02), (-half, .05, z0 + .02)],
                     [(-half, -.006, eave - .1), (half, -.006, eave - .1), (half, -.006, z0), (-half, -.006, z0)],
                     [(-half, -.03, low), (-half, 0, low), (half, 0, low), (half, -.03, low)]], tint="grey")


def mansard(m, h, rise=2.1, inset=.8, dormers=(-.55, 0., .55), r=.42, tint="#6a7177", crest="black", top="tar", onroof=(), things=()):
    """Slates that stand nearly upright and run out at their foot, round windows in them, an iron crest along the top, and a flat roof that one doesn't see.
    1,500 triangles."""
    half, z0, z1 = h.half - JUTS, h.eave + LOW, h.eave + rise
    for frame, y in ((street, h.back), (rear, h.rearface)):
        with frame(m, y):
            _slates(m, half, inset, h.eave, z0, z1, tint)
    with street(m, h.back):
        for share in dormers:
            z = h.eave + rise * .5
            dormer(m, share * h.half, .44 * inset, z, r, h.trim, "zinc", .5)
        if crest:
            iron_crest(m, h, z1 + .1, inset + .05, .42, .3, crest)
    y0, y1, x = h.rearface + inset, h.back - inset, half
    plane = [(x, y0, z1), (x, y1, z1), (-x, y1, z1), (-x, y0, z1)]
    roofs.cover(m, top, [(-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], None), strew(m, plane, "tar", onroof)
    for tx, ty, draw in things:
        with m.at(tx, ty, z1):
            draw(m)


def hipped(m, h, finish=None, over=.45, onroof=(), ball=True, **how):
    """A ridge along the street whose free end slopes too. h.ridge as for rows_tops.ridge; the eave runs round the corner at one height."""
    (zb, yr, zr, zf), yf = h.ridge, h.roofto
    style, way, party_ = dressed(h, finish, **how), h.way, -h.way * (h.half - .02)
    kf, kb, lift = (zr - zf) / (yf - yr), (zr - zb) / (yr - h.rearface), .1
    out, yf, yb = way * (h.half + over), yf + over, h.rearface - over
    low, back, top = zf + lift - kf * over, zb + lift - kb * over, zr + lift
    apex = (way * (h.half + over - (top - low) / kf), yr, top)
    other, a, b = (party_, yr, top), (out, yf, low), (out, yb, back)
    front = [a, (party_, yf, low), other, apex] if way > 0 else [(party_, yf, low), a, apex, other]
    end = [b, a, apex] if way > 0 else [a, b, apex]
    behind = [(party_, yb, back), b, apex, other] if way > 0 else [b, (party_, yb, back), other, apex]
    for plane in (front, end, behind):
        tops.slope(m, style, plane, over)
    for p, q, one, two in ((a, apex, front, end), (b, apex, end, behind), (apex, other, front, behind)):
        ridge_of(m, style, p, q, *((one, two) if way > 0 or p is apex else (two, one)))
    if ball:
        lathe(m, "gloss", [(.12, -.1), (.09, .1), (.17, .2), (.17, .3), (.07, .42), (.1, .55), (0, .95)], *apex, 10, limit=60, tint=h.trim)
    strew(m, front, style.finish, onroof)


# pointed arches ----------------------------------------------------------------------------------------------------------------------------------

class Pointed(Segment):
    """An arch of two curves that meet in a point, as the Moors left them to the Spaniards and the Spaniards to a dentist."""

    def line(self, grow=0.):
        rise, half = self.h - self.spring, self.w / 2
        r = (half ** 2 + rise ** 2) / (2 * half)
        c, n = half - r, self.steps // 2
        a = np.linspace(0, math.acos(min(1., max(-1., -c / (r + grow)))), n + 1)
        right = np.stack([c + (r + grow) * np.cos(a), self.spring + (r + grow) * np.sin(a)], -1)
        return np.concatenate([right, right[-2::-1] * (-1, 1)])


def striped(m, x, w, spring, rise, tint, wide=.24, n=15, out=.05):
    """Every other stone of a pointed arch in a second colour, laid on its band. 20 triangles a stone."""
    u = Pointed(w, spring + rise, spring, steps=2 * n)
    inner, outer = u.line(.0), u.line(wide)
    stones(m, [[tuple(inner[k] + (x, 0)), tuple(outer[k] + (x, 0)), tuple(outer[k + 2] + (x, 0)), tuple(inner[k + 2] + (x, 0))] for k in range(0, 2 * n - 1, 4)], out, .008,
           tint=tint)


def moorish(m, h, n=3, pier_=.5, end=.42, spring=2.05, rise=1.0, stripe="plum", wide=.24, cross=None):
    """Pointed arches with striped stones, on eight-sided piers."""
    gaps = bays(h.w, (1,) * n, pier_, end)
    with street(m, h.face), m.at(-h.half):
        arches(m, h.w, DECK, gaps, spring, rise, DEEP, Pointed, h.body, h.inside, (wide, .03, "stone", h.trim), steps=14, age=0)
        for a, b in gaps:
            striped(m, (a + b) / 2, b - a, spring, rise, stripe, wide)
        under_eave(m, h)
        for a, b in between(h.w, gaps):
            box(m, "stone", (a - .03, -.03, WALK), (b + .03, DEEP + .03, WALK + .34), bevel=.02, hide="b", tint=h.trim)
            soft(m, "azulejo", (a, 0, WALK + .34), (b, DEEP, WALK + 1.25), .06, 2, tint=h.tilework)
            soft(m, "stucco", (a, 0, WALK + 1.25), (b, DEEP, spring - .14), .06, 2, tint=h.body)
            box(m, "stone", (a - .02, -.02, WALK + 1.22), (b + .02, DEEP + .02, WALK + 1.3), bevel=.012, tint=h.trim)
            box(m, "stone", (a - .05, -.05, spring - .15), (b + .05, DEEP + .05, spring), bevel=.02, tint=h.trim)
            band(m, "splash", a, b, WALK + .34, .6, h.age)
    crossing(m, h, **(cross or {}))
    overhead(m, h)


def loggia(m, h, n=5, rail=.95, spring=5.95, rise=.8, r=.085, deep=.3, stripe=None, top=None, more=()):
    """Rooms behind a row of small pointed arches on thin columns, a low wall with tiles between their feet."""
    top, high = top or h.eave, DECK + rail
    with street(m, h.back):
        opened(m, h, sheet(-h.half, h.half, DECK, top), h.front, kind=h.upskin)
    decking(m, h, "grey", h.trim), cheeks(m, h, top)
    gaps = bays(h.w, (1,) * n, .24, .34)
    with street(m, h.face), m.at(-h.half):
        arches(m, h.w, top, gaps, spring, rise, deep, Pointed, h.body, h.inside, (.1, .025, "stone", h.trim), steps=12, age=0)
        for a, b in gaps if stripe else ():
            striped(m, (a + b) / 2, b - a, spring, rise, stripe, .1, 11, .035)
        box(m, "stucco", (0, 0, DECK), (h.w, deep, high), bevel=0, cut=1.1, hide="tblr", tint=h.body)
        box(m, "stone", (0, -.05, high), (h.w, deep + .05, high + .1), bevel=.02, cut=1.5, hide=joined(h), tint=h.trim)
        for a, b in gaps:
            box(m, "azulejo", (a + .06, -.02, DECK + .22), (b - .06, 0, high - .14), bevel=.01, cut=1.2, hide="f", tint=h.tilework)
        for x, side, way in ((.17, "l", 1), (h.w - .17, "r", -1)):
            box(m, "stucco", (x - .17, 0, high + .1), (x + .17, deep, spring), bevel=.0, cut=1.2, hide="tb" + side * (h.way == way), tint=h.body)
        for a, b in between(h.w, gaps)[1:-1]:
            x = (a + b) / 2
            column(m, x, deep / 2, high + .1, spring - .12, "tuscan", r, tint=h.trim, plain=True, seg=9)
            box(m, "stone", (x - .15, deep / 2 - .17, spring - .13), (x + .15, deep / 2 + .17, spring + .003), bevel=.02, tint=h.trim)
    with street(m, h.face):
        moulding(m, rounding(h, h.face - h.back), "string", DECK - .1, .17, .05, tint=h.trim, joint=0, steps=1, ends=True)
        for what in more:
            what(m, h)
    if h.way:
        _openend(m, h, top, spring, rise, deep)
    boarded(m, -h.half, h.back, h.half, h.face - deep, top - .12, h.sky, .2)


def _openend(m, h, top, spring, rise, deep, high=DECK + .95):
    """At the end of a row such a loggia has an arch of its own, a hair before the edge of the front."""
    with flank(m, h.way * (h.half + .004), h.way):
        a, b = sorted((h.way * h.back, h.way * (h.face - .003)))
        with m.at(a):
            arches(m, b - a, top, [(.3, b - a - .3)], spring, rise, deep, Pointed, h.body, h.inside, (.1, .025, "stone", h.trim), steps=12, age=0)
        box(m, "stucco", (a, 0, DECK), (b, deep, high), bevel=0, cut=1.1, hide="tblr", tint=h.body)
        box(m, "stone", (a, -.05, high - .004), (b, deep + .05, high + .096), bevel=.02, cut=1.5, hide="r" if h.way > 0 else "l", tint=h.trim)
        for x in (a + .15, b - .15):
            box(m, "stucco", (x - .15, 0, high + .1), (x + .15, deep, spring), bevel=.0, cut=1.2, hide="tb", tint=h.body)
