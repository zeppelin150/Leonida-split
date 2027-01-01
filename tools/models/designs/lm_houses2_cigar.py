"""The Cigar Baron's House: its plan, its walls and what is let into them.

A ring of rooms, two floors high, round a court that is open to the sky. Seven round-headed bays to the street, the middle three behind a veranda. The
front door stands open: from the pavement one looks through the hall into the court, and one can walk in.
"""
import math

import numpy as np

from parts import arcades, walls
from parts.rooms import cell, slice_of
from shop.outline import fill
from shop.solids import box

from .lm_houses2_arched import Arched, ArchedDoor, Passage
from .lm_houses2_worn import boarded

HX, FRONT, BACK = 9.6, 7., -9.                            # the outer walls
FLOOR, UPPER, PLATE, LOW = .6, 4.4, 7.9, .3               # the two floors, where the walls end, where the boards begin
BACK_RISE = .135                                          # how high the boards are that nobody was meant to see
ROOM, GALLERY = 3.9, 1.35                                 # how deep the rooms are, and the galleries round the court
INX, INF, INB = HX - ROOM, FRONT - ROOM, BACK + ROOM      # the walls round the court
PX, PF, PB = INX - GALLERY, INF - GALLERY, INB + GALLERY  # the posts of its galleries
HALL, HIGH = 1.3, UPPER - .32                             # half the hall's width, and its ceiling
BAYS = (8.15, 5.6, 2.62, 0., -2.62, -5.6, -8.15)          # the middles of the seven bays
SIDE = (1.5, 4.1, 6.7, 9.3, 11.9, 14.5)                   # and of those at the sides, along the wall
TAN, TRIM, MINT, GREY = "#cdbc8a", "#e9ece8", "#a9d6c0", "#8e9593"
BARE = "#d8c6a6"                                          # the boards where the paint has gone
SUN, SHADE = ("open", "bare", "shut", "bare", "open", "open"), ("open", "", "open", "shut", "bare", "open")      # the shutters of the lower windows at the sides
ROOMS = ("papered", "shade", "gap", "floral", "sheer", "boxes", "bamboo", "lamp", "drapes", "blind", "glow", "sill", "dark", "halfblind")


def house(m):
    from . import lm_houses2_cigar_porch as porch, lm_houses2_cigar_roof as roof, lm_houses2_cigar_things as things
    front(m)
    sides(m)
    back(m)
    court(m)
    hall(m)
    porch.porches(m)
    roof.roof(m)
    things.things(m)


def face(m, a, b, things=(), low=LOW, age=.55, cut=2.2, rise=.115, fresh=None, rain=1.):
    """One wall from a to b over both floors, left to right as one stands before it, and what is let into it as (along, height, what). fresh is where the
    new paint begins: along the wall, and the height it has got to. rain: how much of it reaches the foot of the wall."""
    with m.along(a, b):
        gaps, long = [q for x, h, u in things for q in u.holes(x, h)], math.dist(a, b)
        parts = [(0, low, long, PLATE, TAN, age)] if not fresh else [
            (0, low, fresh[0], PLATE, TAN, age), (fresh[0], low, long, fresh[1], "#f0d074", .06), (fresh[0], fresh[1], long, PLATE, TAN, age + .15)]
        for x0, z0, x1, z1, tint, old in parts:
            boarded(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], gaps, tint, old, cut, rise, bare=BARE, low=rain if z0 == low else 0)
        for x, h, u in things:
            with m.at(x, 0, h):
                u.draw(m)


def window(room, spring=1.8, **how):
    return Arched(.98, spring, room, TRIM, **how)


# the outside ----------------------------------------------------------------------------------------------------

def front(m):
    """All its shutters are still there but one pair. The room upstairs at the corner has had them shut for years; below it is the hairdresser's. At the
    other end somebody has begun to paint, and has come as far as his ladder reaches."""
    salon = cell(m, "barber")
    low = (slice_of(salon, .04, .32), slice_of(salon, .4, .68), "drapes", None, "floral", "sheer", "papered")
    high = ("dark", "shade", "gap", None, "sheer", "bamboo", "boxes")
    things = [(HX, FLOOR, ArchedDoor(1.5, 2.4, "glow", TRIM, (96, 88), 5, trim=TRIM, fine=True, deep=.2)), (HX, UPPER, ArchedDoor(1.24, 2.1, "gap", TRIM, trim=TRIM, fine=True))]
    for k, x in enumerate(BAYS):
        if x:
            things += [(HX - x, FLOOR + .5, window(low[k], 1.86, shade=TRIM, fine=True)), (HX - x, UPPER + .52, window(high[k], 1.66, shade=None if k == 5 else TRIM, shut=k == 0, fine=True))]
    face(m, (HX, FRONT), (-HX, FRONT), things, age=.5, cut=1.2, fresh=(HX + 4.1, LOW + 30 * .115))
    _corners(m, (HX, FRONT), (-HX, FRONT), .22)


def sides(m):
    """Plain sash windows; a door on to the balcony in the sun, and one to the dustbins in the shade."""
    for a, b, sunny in (((HX, BACK), (HX, FRONT), True), ((-HX, FRONT), (-HX, BACK), False)):
        things = []
        for k, x in enumerate(SIDE):
            things.append((x, UPPER, ArchedDoor(1.1, 2.1, "gap", TRIM, trim=TRIM)) if sunny and k == 3 else (x, UPPER + .6, window(m.pick(ROOMS), 1.55, shade=TRIM, shut=m.chance(.18))))
            things.append((x, FLOOR, ArchedDoor(1., 2.05, "dark", "#7c8a80", trim=TRIM)) if not sunny and k == 1 else (x, FLOOR + .55, _side_window(m, (SUN if sunny else SHADE)[k])))
        face(m, a, b, things, age=.6, rise=.115 if sunny else BACK_RISE)
        _corners(m, a, b, .18)


def _side_window(m, state):
    """Downstairs some have lost their shutters, and one on each side is never opened."""
    return window(m.pick(ROOMS), 1.75, shade=None if state == "bare" else TRIM, shut=state == "shut")


def _corners(m, a, b, wide):
    """A white board up each end of a wall."""
    with m.along(a, b):
        for x, side in ((0, 1), (math.dist(a, b), -1)):
            walls.corner(m, x, LOW, PLATE, wide, tint=TRIM, side=side)


def back(m):
    """Nobody has painted here since the factory closed. Two windows went when the lean-to was built."""
    things = []
    for k, x in enumerate(BAYS):
        upper = ArchedDoor(.95, 2.05, "dark", "#8a7f6c", trim=TRIM, plain=True) if k == 5 else window(m.pick(ROOMS), 1.5)
        lower = ArchedDoor(1., 2.05, "kitchen", "#6f8a7c", trim=TRIM) if k == 2 else window(m.pick(ROOMS), 1.55)
        things += [(HX - x, UPPER + .65 * (k != 5), upper)] + [(HX - x, FLOOR + .75 * (k != 2), lower)] * (k > 1)
    face(m, (-HX, BACK), (HX, BACK), things, age=1.5, cut=2.8, rise=BACK_RISE)
    _corners(m, (-HX, BACK), (HX, BACK), .18)


# the court and the way into it ----------------------------------------------------------------------------------

def court(m):
    """Four walls that look at one another. Each room to let has a door of its own on the gallery."""
    long, short = (1.45, 3.55, INX, 2 * INX - 3.55, 2 * INX - 1.45), (1.4, 4.1, 6.8)
    corners = [(-INX, INF), (INX, INF), (INX, INB), (-INX, INB)]
    for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        things = []
        for j, x in enumerate(short if k % 2 else long):
            door = j % 2 == (k % 2)
            for z in (FLOOR, UPPER):
                things.append((x, z, _room_door(m, z)) if door else (x, z + .5, window(m.pick(ROOMS), 1.55, age=.2)))
        if k == 0:
            things[4] = (INX, FLOOR, Passage(1.5, 2.4, trim=TRIM, deep=.2, fine=True))
        face(m, a, b, things, low=FLOOR - .06, age=.45, cut=2.8, rise=BACK_RISE, rain=.4)


def _room_door(m, z):
    return ArchedDoor(1.02, 1.98, m.pick(("glow", "gap", "dark", "sheer")), m.pick((TRIM, TRIM, "#8fb3a3", "#b99f7a")), trim=TRIM, plain=True, age=.2)


def hall(m):
    """Boards worn down the middle, panelling to the height of a hand, plaster above it that was red once."""
    arcades.boarded(m, -HALL, INF, HALL, FRONT, FLOOR, "#94744f", .12, "varnish", "y", up=True)
    arcades.boarded(m, -HALL, INF, HALL, FRONT, HIGH, TRIM, .12)
    long, high = FRONT - INF, HIGH - FLOOR
    for a, b in (((HALL, FRONT), (HALL, INF)), ((-HALL, INF), (-HALL, FRONT))):
        with m.along(a, b, FLOOR):
            walls.planks(m, walls.slab(long, 1.1), tint="#7f9c8b", wide=.13, age=.35)
            m.quads("smooth", [[(x, 0, 1.1), (x + long / 4, 0, 1.1), (x + long / 4, 0, high), (x, 0, high)] for x in np.arange(4) * long / 4], tint="#b98e72")
            for z, t, out in ((1.1, .05, .05), (0, .16, .03), (high - .12, .12, .05)):
                box(m, "gloss", (0, -out, z), (long, 0, z + t), bevel=.006, hide="flr", tint=TRIM)
    for a, b in (((HALL, INF + .2), (-HALL, INF + .2)), ((-HALL, FRONT - .2), (HALL, FRONT - .2))):
        with m.along(a, b, FLOOR):                          # no more than a face: the lining of each opening comes as far as this
            hole = Passage(1.5, 2.4, fine=True).edge()[::-1] + (HALL, 0)
            hole[[0, -1], 1] = .002                          # a hair over the floor, or it would cut the wall in two
            p, t = fill(walls.slab(2 * HALL, high), [hole])
            m.put("smooth", np.insert(p, 1, 0, 1), t, np.tile((0., -1, 0), (len(p), 1)), p, tint="#b98e72")
