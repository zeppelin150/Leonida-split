"""The Millionaire's House: its plan, its walls and what is let into them.

A block with verandas on two floors that sweep round its front corners, and a wider block behind it. The man owned the shipyard and had his house painted
with his ships, every spring: white on white, navy shutters, mahogany and brass, and copper on the roof that has long gone green.
"""
import math

import numpy as np

from parts import walls
from parts.rooms import cell, slice_of
from shop.solids import beam, box, plate

from .lm_houses2_arched import Arched, ArchedDoor
from .lm_houses2_openings import French, Light, louvred

WX, FRONT, MID, RX, BACK = 6.5, 3.8, -1., 8.7, -7.3       # the front block: half its width, its front; where the wider block begins, half its width, its back
FLOOR, UPPER, STONE = .9, 4.5, .72                        # the two floors, and the top of the stone foot
CEILING, HEAD, SOFFIT, EAVE = 4.24, 7.36, 7.62, 7.95      # the two ceilings of the veranda, the underside of the eaves, the edge of the roof
WHITE, TRIM, NAVY, GREY, HAINT = "#eeece4", "#f8f6ef", "#2e4566", "#8c979c", "#b7d6da"
MAHOGANY, COPPER = "#8a4428", "#76998f"


def house(m):
    from . import lm_houses2_rich_garden as garden, lm_houses2_rich_porch as porch, lm_houses2_rich_roof as roof, lm_houses2_rich_things as things
    front(m)
    flanks(m)
    rear(m)
    porch.porches(m)
    roof.roof(m)
    things.things(m)
    garden.garden(m)


def face(m, a, b, low, high, things=(), cut=2.4, age=.1):
    """One wall from a to b, left to right as one stands before it, and what is let into it as (along, height, what)."""
    with m.along(a, b):
        long = math.dist(a, b)
        gaps = [q for x, h, u in things for q in (u.holes(x, h) if hasattr(u, "holes") else [u.hole(x, h)])]
        walls.siding(m, [(0, low), (long, low), (long, high), (0, high)], gaps, WHITE, .115, age=age, cut=cut)
        for x, h, u in things:
            with m.at(x, 0, h):
                u.draw(m)


def flat(m, stuff, ring, **look):
    """One level or sloping face with any number of corners, counter-clockwise seen from outside."""
    p = np.array(ring, float)
    way = np.cross(p[1] - p[0], p[-1] - p[0])
    m.put(stuff, p, [(0, k, k + 1) for k in range(1, len(p) - 1)], np.tile(way / np.linalg.norm(way), (len(p), 1)), p[:, :2] if abs(way[2]) > np.abs(way[:2]).max() else p[:, (0, 2)], **look)


# windows ----------------------------------------------------------------------------------------------------------

def dressed(shade=NAVY, peak=True, pitch=.07):
    """What goes on a window: louvred shutters, and a shallow gable of boards over its casing."""
    shutters = louvred(shade, pitch, (1, 6)) if shade else None

    def draw(m, u):
        if shutters:
            shutters(m, u)
        if peak:
            hood(m, u.w / 2 + u.wide, u.h + u.wide * 1.1 + .006)
    return draw


def hood(m, half, z, rise=.17):
    """The gable over a window: a board sawn to a low peak under two strips that throw the rain off."""
    w = half + .035
    plate(m, "gloss", [(-w, z), (w, z), (w, z + .05), (0, z + rise), (-w, z + .05)], .05, y=-.05, tint=TRIM)
    for s in (-1, 1):
        beam(m, "gloss", (s * (w + .045), -.045, z + .04), (0, -.045, z + rise + .012), .1, .026, bevel=.004, tint=TRIM)


def sash(room, h=1.95, w=.88, shade=NAVY, peak=True, panes=(1, 1), **how):
    return Light(w, h, dressed(shade, peak, .07 if peak else .086), room, TRIM, panes, .11, age=.1, **how)


def front(m):
    """Four tall windows on each floor of the front block, with the grand door in the middle and a wide one over it."""
    from .lm_houses2_rich_door import Grand
    living, dining, suite = (cell(m, name) for name in ("living", "dining", "suite"))
    low = {5.1: slice_of(living, .02, .3), 2.9: slice_of(living, .34, .62), -2.9: slice_of(dining, .1, .38), -5.1: slice_of(dining, .5, .78)}
    high = {5.1: "drapes", 2.9: slice_of(suite, .3, .58), -2.9: "sheer", -5.1: "lamp"}
    things = [(WX, FLOOR, Grand()), (WX, UPPER, French(1.25, 2.2, TRIM, TRIM, slice_of(suite, .05, .3), (1, 2), .5, .11, extra=dressed(None)))]
    things += [(WX - s * 1.07, UPPER + .5, Light(.42, 1.7, None, "sheer", TRIM, (1, 2), .11, age=.05)) for s in (1, -1)]
    for x in low:
        things += [(WX - x, FLOOR + .42, sash(low[x], 2.)), (WX - x, UPPER + .42, sash(high[x], 1.8))]
    face(m, (WX, FRONT), (-WX, FRONT), FLOOR - .05, HEAD + .05, things, 1.8)
    corners(m, (WX, FRONT), (-WX, FRONT), FLOOR, HEAD)


def flanks(m):
    """The sides of the front block and, at right angles to them, the doors in which the verandas end."""
    for s in (1, -1):
        a, b = ((WX, MID), (WX, FRONT)) if s > 0 else ((-WX, FRONT), (-WX, MID))
        things = []
        for y in (.25, 2.55):
            along = y - MID if s > 0 else FRONT - y
            things += [(along, FLOOR + .42, sash(m.pick(("drapes", "sheer", "glow", "gap")), 2.)), (along, UPPER + .42, sash(m.pick(("sheer", "halfblind", "lamp", "gap")), 1.8))]
        face(m, a, b, FLOOR - .05, HEAD + .05, things, 2.4)
        corners(m, a, b, FLOOR, HEAD)
        a, b = ((RX, MID), (WX, MID)) if s > 0 else ((-WX, MID), (-RX, MID))
        doors = [(1.1, z, French(1.1, 2.15, TRIM, TRIM, "gap", (1, 2), .5, .11, extra=dressed(None))) for z in (FLOOR, UPPER)]
        face(m, a, b, FLOOR - .05, HEAD + .05, doors, 2.4)


def rear(m):
    """The wider block: its two sides, and the back with a tall window that lights the stairs."""
    sunny = [(1.35, FLOOR, ArchedDoor(.95, 1.95, "kitchen", "#a8bf7e", trim=TRIM, wide=.12)), (2.95, FLOOR + 1., Light(1., 1.15, None, "kitchen", TRIM, (1, 2), .11, age=.1)),
             (4.8, FLOOR + .42, sash("drapes", 2., peak=False)), (1.7, UPPER + .42, sash("gap", 1.8, peak=False)), (4.7, UPPER + .42, sash("lamp", 1.8, peak=False))]
    shady = [(x, z + .42, sash(room, h, peak=False)) for (x, z, h), room in zip(((1.5, FLOOR, 2.), (4.6, FLOOR, 2.), (1.5, UPPER, 1.8), (4.6, UPPER, 1.8)), ("sheer", "drapes", "halfblind", "sheer"))]
    face(m, (RX, BACK), (RX, MID), STONE, SOFFIT - .26, sunny)
    face(m, (-RX, MID), (-RX, BACK), STONE, SOFFIT - .26, shady)
    things = [(RX, FLOOR + 1.95, Arched(1.35, 2.5, "glow", TRIM, .15, age=.1, fine=True)), (RX - 2.5, FLOOR, ArchedDoor(.95, 1.95, "dark", NAVY, trim=TRIM, wide=.12, plain=True))]
    for x in (-7., -4.7, 4.7, 7.):
        things += [(RX + x, FLOOR + .6, sash(m.pick(("sheer", "sill", "gap", "blind")), 1.75, peak=False)), (RX + x, UPPER + .5, sash(m.pick(("sheer", "halfblind", "lamp")), 1.65, peak=False))]
    things += [(RX + 2.5, FLOOR + 1.1, Light(.6, .95, None, "shade", TRIM, (1, 1), .1, age=.1)), (RX + 2.5, UPPER - .02, ArchedDoor(.82, 1.95, "gap", NAVY, trim=TRIM, wide=.12, plain=True)),
               (RX - 2.5, UPPER + .9, Light(.6, 1., None, "sheer", TRIM, (1, 1), .1, age=.1))]
    face(m, (-RX, BACK), (RX, BACK), STONE, SOFFIT - .26, things, 2.8)
    for a, b in (((RX, BACK), (RX, MID)), ((-RX, MID), (-RX, BACK)), ((-RX, BACK), (RX, BACK))):
        corners(m, a, b, STONE, SOFFIT - .3)


def corners(m, a, b, low, high, wide=.2):
    """A flat column at each end of a wall, with a cap and a foot."""
    with m.along(a, b):
        long = math.dist(a, b)
        for x0, x1 in ((-.04, wide), (long - wide, long + .04)):
            box(m, "gloss", (x0, -.045, low), (x1, .02, high), bevel=.006, hide="b", cut=2.5, tint=TRIM)
            for z, t, out in ((low, .22, .018), (high - .2, .05, .02), (high - .1, .1, .03)):
                box(m, "gloss", (x0 - out, -.045 - out, z), (x1 + out, 0, z + t), bevel=.005, hide="f", tint=TRIM)
