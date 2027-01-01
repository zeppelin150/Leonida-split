"""Offices, banks, hotels, terminals: glass walls, ribbon windows, concrete frames with sunshades, balconies, entrance roofs, parapets, roof screens.

All in a wall's own frame: x along, z up, outside is -y. Whole walls (curtainwall, facade) start at x = 0, like those in walls.py. Single windows, bays
and balconies are drawn about their middle. A facade closes the building by itself: nothing is needed behind it.
"""
import contextlib
import math

import numpy as np

from shop import stuffs
from shop.colour import shade as darker
from shop.solids import beam, box, lathe, panel, rod, sweep

from .glasswalls import STOREY, bars, is_wide, look_in, rooms_along, sash, true_part
from .lamps import glow
from .rooms import cell, one_room, pane
from .walls import reveals
from .wear import band, free, stain

stuffs.add("coloured", "plastic", 1.6, rough=.22, bump=.4)          # the opaque coloured glass between the floors of an office


# glass walls --------------------------------------------------------------------------------------------------

def curtainwall(m, w=12., h=14.4, floor=3.6, bay=1.5, band_=.95, tint="silver", glass="#2f4f4c", room="tower", vents=.1, hall=False, proud=.13, doors=()):
    """A wall of glass: mullions that stand proud, coloured glass where the floors are, rooms behind the rest, here and there a vent pushed open.

    hall makes it one tall space with lamps in a high ceiling, for a terminal: give it room="lobby". doors lists the bays, counted from 0, with a pair
    of glass doors at the foot, and makes a lobby of the ground floor. About 45 triangles for each bay of each floor.
    """
    n, levels = max(1, round(w / bay)), _storeys(h, floor, band_, hall, doors)
    step, rows = w / n, _let(m, n, w / n, room, levels, hall, doors)
    with one_room(m, (0, 0, w, h)) if hall else contextlib.nullcontext():
        for level, row in zip(levels, rows):
            _storey(m, level, row, n, step, tint, None if hall else glass, vents, doors)
        for i in doors:
            _way_in(m, i, next(r for r in rows[0] if r[0] <= i < r[1]), step, levels[0][2], tint)
    _mullions(m, w, h, step, levels, tint, proud, [(i * step, (i + 1) * step) for i in doors])


def _let(m, n, step, room, levels, hall, doors):
    """Who has which bays on each floor of a glass wall. The ground floor is a lobby if there is a door; above it a hall has only a ceiling with lamps."""
    rows = [rooms_along(m, n, room, step=step, high=z1 - z0) for *_, z0, z1 in levels]
    if doors:
        rows[0] = rooms_along(m, n, "lobby", step=step, high=levels[0][4])
    if hall:
        rows[1:] = [[(a, b, (u0, v1 - .26 * (v1 - v0), u1, v1), tone) for a, b, (u0, v0, u1, v1), tone in rooms_along(m, n, "desks", step=step)]] * (len(levels) - 1)
    return rows


def _way_in(m, i, room, step, top, tint):
    """A pair of doors in bay i of a glass wall, looking into the room that bay belongs to."""
    from .shopfront import glassdoor
    a, b, place, tone = room
    with m.at((i + .5) * step, 0, 0):
        glassdoor(m, step - .07, WAY_IN, step > 1.3, trim=tint, transom=0, metal=True, glass=(place, tone, ((a - i - .5) * step, 0, (b - i - .5) * step, top)))


WAY_IN = 2.5                                           # the height of a pair of doors in a glass wall


def _storeys(h, floor, band_, hall, doors):
    """For each floor of a glass wall: its foot, where its clear glass starts and stops, and from where to where its picture reaches."""
    n = max(1, round(h / floor))
    rise, open_ = h / n, hall or len(doors) > 0
    line = lambda j: (j * rise, j * rise, (j + 1) * rise, rise, h) if hall else (j * rise, j * rise + band_, (j + 1) * rise, j * rise + band_, (j + 1) * rise)
    return [(0, .12, rise, 0, rise)] * open_ + [line(j) for j in range(open_, n)]


def _storey(m, level, row, n, step, tint, glass, vents, doors):
    """One floor of a glass wall: coloured glass at its foot, unless it is a hall, and rooms of several bays."""
    base, low, top, z0, z1 = level
    feet = np.full(n, low)
    if not base:
        feet[list(doors)] = WAY_IN
    if glass and low - base > .2:
        bars(m, "coloured", [(i * step, base, (i + 1) * step, low) for i in range(n)], .03, .04, "lrtb", tint=glass, vary=.05)
    for a, b, place, tone in row:
        whole = (a * step, z0, b * step, z1)
        with one_room(m, whole):
            for light in [(i * step, feet[i], (i + 1) * step, top) for i in range(a, b)]:
                if m.chance(vents * (base > 0)):
                    vent(m, light, .03, tint, place, tone, whole)
                else:
                    look_in(m, [light], whole, .03, None, .22 * bool(glass) * (low - base > .2), tone, place)


def _mullions(m, w, h, step, levels, tint, proud, gaps):
    """The metal of a glass wall: level bars, uprights standing proud of them, a deeper bar at the foot. gaps are left for doors."""
    look = dict(up=(0, -1, 0), hide="b", vary=.02)
    for z in sorted({z for level in levels for z in level[1:3]}):
        for a, b in free(.03, w - .03, gaps if z == levels[0][1] else ()):
            beam(m, "steel", (a, -.01, z), (b, -.01, z), .055, .09, bevel=.006, cut=step * 2, end="none", tint=tint, **look)
    for x in np.clip(np.arange(round(w / step) + 1) * step, .035, w - .035):
        beam(m, "steel", (x, .02 - proud / 2, .003), (x, .02 - proud / 2, h + .03), .065, proud + .04, bevel=.008, cut=h / len(levels), tint=tint, **look)
    for a, b in free(0, w, gaps):
        beam(m, "steel", (a, -.02, .06), (b, -.02, .06), .12, .14, bevel=.008, cut=step * 2, tint=darker(tint, .8), **look)


def vent(m, light, y, tint, place, tone, whole, out=.3):
    """A top-hung light pushed open at its foot, with the dark of the room behind. 50 triangles."""
    x0, z0, x1, z1 = light
    low = z1 - min(1.1, (z1 - z0) * .5)
    pane(m, place, x0, z0, x1, low, whole, y, tone)
    m.quads("steel", [[(x0, y, low), (x1, y, low), (x1, y, z1), (x0, y, z1)]], tint="#0c0e0e")
    tip = math.degrees(math.asin(out / (z1 - low)))
    with m.at(0, -.045, z1 - .03, tip=-tip):
        drop = low - z1 + .06
        bars(m, "steel", [(x0 + .05, drop, x0 + .1, 0), (x1 - .1, drop, x1 - .05, 0), (x0 + .1, drop, x1 - .1, drop + .05), (x0 + .1, -.05, x1 - .1, 0)], -.02, .02, tint=tint)
        pane(m, place, x0 + .1, drop + .05, x1 - .1, -.05, (whole[0], whole[1] - z1, whole[2], whole[3] - z1), 0., tone)
        m.quads("steel", [[(x1 - .05, .021, drop), (x0 + .05, .021, drop), (x0 + .05, .021, 0), (x1 - .05, .021, 0)]], tint="#151818")


def ribbon(m, w=7.2, h=1.5, bay=1.2, room="work", tint="charcoal", sill="white", brow=.0, deep=.24, drawn=.4):
    """A strip of windows drawn about the middle of its foot, set back behind a sill that throws off water. 30 triangles a bay and 100 over.

    brow is how far a thin slab over it reaches out, as on the old hotels by the beach. The rooms behind are as high as rooms are: one sees what is above the sill.
    """
    half, n = w / 2, max(1, round(w / bay))
    reveals(m, [(-half, 0, half, h)], deep, "stucco", sill, sides="lrt")
    sweep(m, "stone", [(-deep, -.07), (.07, -.07), (.07, -.045), (.09, -.045), (.09, -.01), (-deep, .035)], [(-half - .06, 0, 0), (half + .06, 0, 0)], tint=sill, cut=1.2)
    lights = sash(m, -half, .03, half, h, deep - .1, tint=tint, parts=n, wide=.055)
    opens = [(a, b, c, d) for k, (a, b, c, d) in enumerate(lights) if k % 3 == 1]
    for a, b, c, d in opens:
        bars(m, "steel", [(a, b, a + .035, d), (c - .035, b, c, d), (a + .035, b, c - .035, b + .035), (a + .035, d - .035, c - .035, d)], deep - .115, deep - .05, tint=tint)
    head = h + .25
    for a, b, place, tone in rooms_along(m, n, room, step=w / n, high=max(STOREY, head)):
        low, top = (min(0, head - STOREY), head) if is_wide(place) else (0, h)
        look_in(m, lights[a:b], (lights[a][0], low, lights[b - 1][2], top), deep - .055, None, drawn, tone, place)
    if brow:
        sweep(m, "stucco", [(-.02, 0), (brow - .03, .01), (brow - .03, -.015), (brow, -.015), (brow, .085), (brow - .04, .1), (-.02, .12)], [(-half - .15, 0, h + .05), (half + .15, 0, h + .05)], tint=sill, cut=1.2)


# a concrete frame ---------------------------------------------------------------------------------------------

def facade(m, bays=6, floors=4, bay=3.6, floor=3.2, shade="fins", tint="white", accent=None, trim="charcoal", room="hotel", sill=.0, lights=2, deep=.55, column=.34, edge=.34,
           reach=0., coolers=.06, age=.4, skip=()):
    """A whole wall of concrete frame, floor by floor and bay by bay, each window set back half a metre behind a sunshade.

    shade: fins, egg (an egg crate), hoods, deep (splayed surrounds), blades, or none. sill puts a panel under the windows. reach lets the columns
    stand out past the floors, as tall fins. skip lists (bay, floor) pairs to leave open. 130 to 200 triangles for each bay of each floor, a front of 72 of them 9,000 to 15,000.
    """
    with m.at(0, 0, .003 * round(abs(m.turned[1, 0]))):          # a hair higher on two sides of a house: where two fronts cross at a corner, their slabs would lie in one plane
        _frame(m, bays, floors, bay, floor, tint, deep, column, edge, reach, age)
        for i, j in ((i, j) for j in range(floors) for i in range(bays) if (i, j) not in skip):
            hole = (i * bay + column / 2, j * floor + edge / 2, (i + 1) * bay - column / 2, (j + 1) * floor - edge / 2)
            left = SHADES[shade](m, hole, deep, accent or tint)
            _bay(m, left or hole, deep, 0 if left else sill, lights, trim, tint, room)
            if m.chance(coolers):
                aircon(m, m.rnd(hole[0] + .6, hole[2] - .6), hole[1] + max(sill - .55, .05), deep - .14, age)


def _frame(m, bays, floors, bay, floor, tint, deep, column, edge, reach, age):
    """The columns, and the edges of the floors a little forward of them. The ends stand a little proud of the walls round the corner, from where one sees their backs."""
    w, h, look = bays * bay, floors * floor, dict(up=(0, -1, 0), bevel=.014, hide="b", tint=tint, vary=.015)
    for i in range(bays + 1):
        x = np.clip(i * bay, column / 2 - .02, w - column / 2 + .02)
        beam(m, "stucco", (x, (deep - reach) / 2, .003), (x, (deep - reach) / 2, h + (reach * .5 or -.003)), column, deep + reach, cut=floor / 2, **look | dict(hide="b" * (0 < i < bays)))
    for j in range(floors + 1):
        high = edge if 0 < j < floors else edge / 2
        z = np.clip(j * floor, edge / 4, h - edge / 4)
        beam(m, "stucco", (-.03, deep / 2 - .03, z), (w + .03, deep / 2 - .03, z), high, deep + .06, cut=bay / 2, **look)
        if j:
            band(m, "streaks", .05, w - .05, z + high / 2 - .02, high * .9, .35 + .5 * age, -.06)


def _bay(m, hole, deep, sill, lights, trim, tint, room):
    """The back of one bay: a panel under the sill if there is one, a frame, and a room."""
    x0, z0, x1, z1 = hole
    if sill:
        y, top = deep - .2, z0 + sill
        m.quads("stucco", [[(x0, y, z0), (x1, y, z0), (x1, y, top), (x0, y, top)], [(x0, y, top), (x1, y, top), (x1, deep, top), (x0, deep, top)]], tint=tint)
    whole = (x0, z0 + sill, x1, z1)
    look_in(m, sash(m, *whole, deep - .14, tint=trim, parts=lights), whole, deep - .1, room)


def _fins(m, hole, deep, tint):
    x0, z0, x1, z1 = hole
    xs = np.linspace(x0, x1, max(3, round((x1 - x0) / .75)) + 1)[1:-1]
    bars(m, "smooth", [(x - .035, z0, x + .035, z1) for x in xs], -.1, deep - .24, "", back=True, tint=tint, vary=.02)            # they stand out past the floors


def _egg(m, hole, deep, tint):
    """Upright and level slabs crossing: an egg crate. Its edges stay behind the side of a column that stands at the corner of the next front."""
    x0, z0, x1, z1 = hole
    xs, zs = np.linspace(x0, x1, max(2, round((x1 - x0) / 1.05)) + 1)[1:-1], np.linspace(z0, z1, 4)[1:-1]
    bars(m, "smooth", [(x - .035, a, x + .035, b) for x in xs for a, b in zip([z0, *zs], [*zs, z1])], -.016, deep - .26, "tb", tint=tint, vary=.02)
    bars(m, "smooth", [(x0, z - .03, x1, z + .03) for z in zs], -.01, deep - .26, "", tint=tint, vary=.02)


def _hoods(m, hole, deep, tint):
    """A box of thin slabs standing out round each window, its cheeks cut away towards the foot."""
    (x0, z0, x1, z1), out, low = hole, -.42, -.1
    top = [[(x0, out, z1 - .09), (x1, out, z1 - .09), (x1, out, z1 + .02), (x0, out, z1 + .02)], [(x0, out, z1 + .02), (x1, out, z1 + .02), (x1, 0, z1 + .07), (x0, 0, z1 + .07)],
           [(x0, 0, z1 - .05), (x1, 0, z1 - .05), (x1, out, z1 - .09), (x0, out, z1 - .09)]]
    for x, s in ((x0, 1), (x1, -1)):
        a, b = (x, x + .08) if s > 0 else (x - .08, x)
        side = lambda at: [(at, 0, z0), (at, low, z0), (at, out, z1 - .09), (at, 0, z1 - .05)]
        top += [side(a), side(b)[::-1], [(a, low, z0), (b, low, z0), (b, out, z1 - .09), (a, out, z1 - .09)], [(a, 0, z0), (b, 0, z0), (b, low, z0), (a, low, z0)]]
    ends = [[(x, 0, z1 - .05), (x, out, z1 - .09), (x, out, z1 + .02), (x, 0, z1 + .07)] for x in (x0, x1)]
    a, b, y, sill = x0 + .08, x1 - .08, -.07, z0 + .06
    top += [ends[0], ends[1][::-1], [(a, y, z0 - .02), (b, y, z0 - .02), (b, y, sill), (a, y, sill)], [(a, y, sill), (b, y, sill), (b, deep - .2, sill + .04), (a, deep - .2, sill + .04)]]
    m.quads("smooth", top, tint=tint, vary=.02)


def _deep(m, hole, deep, tint):
    """A surround of cast concrete, splayed back to a smaller window. Gives back what is left of the opening."""
    x0, z0, x1, z1 = hole
    a, b, c, d, y, back = x0 + .3, z0 + .5, x1 - .3, z1 - .22, -.05, deep - .16
    outer, inner = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(a, back, b), (c, back, b), (c, back, d), (a, back, d)]
    lip = [(x0 + .07, y, z0 + .07), (x1 - .07, y, z0 + .07), (x1 - .07, y, z1 - .07), (x0 + .07, y, z1 - .07)]
    m.quads("smooth", [[p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]] for p, q in ((outer, lip), (lip, inner)) for k in range(4)], tint=tint, vary=.02)
    m.quads("smooth", [[(x1, .03, z0), (x1, .03, z1), (x1, y, z1), (x1, y, z0)], [(x0, .03, z1), (x0, .03, z0), (x0, y, z0), (x0, y, z1)]], tint=tint)
    return a, b, c, d


def _blades(m, hole, deep, tint):
    """Level blades across the upper half, tipped against the sun."""
    x0, z0, x1, z1 = hole
    for z in np.arange(z1 - .12, z0 + (z1 - z0) * .42, -.24):
        beam(m, "smooth", (x0, .12, z), (x1, .12, z), .24, .025, up=(0, -.6, 1), bevel=0, cut=9, end="none", tint=tint, vary=.02)
    bars(m, "smooth", [(x - .03, z0 + (z1 - z0) * .4, x + .03, z1) for x in (x0 + .5, x1 - .5)], .2, deep - .2, tint=tint)


SHADES = dict(none=lambda *_: None, fins=_fins, egg=_egg, hoods=_hoods, deep=_deep, blades=_blades)


def aircon(m, x=0., z=0., y=0., age=.5):
    """A cheap air conditioner pushed through a wall at y, with the mark of its drip. 54 triangles."""
    box(m, "plastic", (x - .32, y - .38, z), (x + .32, y, z + .4), bevel=.02, hide="f", tint="bone", vary=.06)
    m.quads("plastic", [[(x + a, y - .383, z + b), (x + c, y - .383, z + b), (x + c, y - .383, z + d), (x + a, y - .383, z + d)] for a, b, c, d in
                        [(-.27, .05 + .062 * k, .27, .085 + .062 * k) for k in range(5)]], tint="#3d4240")
    stain(m, "drip", x + m.rnd(-.2, .2), z + .02, .3, m.rnd(.5, .9), .5 + .4 * age, y - .01)


# balconies and hotel rooms ------------------------------------------------------------------------------------

def sliding(m, w=2.6, h=2.2, room="hotel", tint="white", lights=2, deep=.12, trim=None, ajar=.15):
    """A sliding glass door drawn about the middle of its foot, one leaf in front of the other. 130 triangles. ajar is how often it stands a little open."""
    half, each = w / 2, w / lights
    reveals(m, [(-half, 0, half, h)], deep, "stucco", trim or tint, sides="lrt")
    place, tone, whole = true_part(m, cell(m, room), w, h), m.rnd(.75, 1.), (-half, 0, half, h)
    bars(m, "steel", [(-half, 0, half, .035), (-half, h - .05, half, h), (-half, .035, .045 - half, h - .05), (half - .045, .035, half, h - .05)], deep - .11, deep, tint=tint)
    open_ = m.rnd(.15, .5) if m.chance(ajar) else 0
    for k in range(lights):
        y, slip = deep - (.05 if k % 2 else .085), open_ if k == lights - 1 else 0
        a, b = -half + k * each + (.04 if not k else -.03) - slip, -half + (k + 1) * each - (.04 if k == lights - 1 else 0) - slip
        bars(m, "steel", [(a, .035, a + .055, h - .05), (b - .055, .035, b, h - .05), (a + .055, .035, b - .055, .11), (a + .055, h - .11, b - .055, h - .05)], y - .015, y + .02, tint=tint)
        pane(m, place, a + .055, .11, b - .055, h - .11, whole, y, tone)
    if open_:
        m.quads("steel", [[(half - .05 - open_, deep - .005, .03), (half - .04, deep - .005, .03), (half - .04, deep - .005, h - .05), (half - .05 - open_, deep - .005, h - .05)]], tint="#0c0e0e")


def balcony(m, w=3.4, out=1.4, front="glass", high=1.05, tint="white", rail="silver", slab_=.2, chair=.5, towel=.35, sides=True, tiles=None):
    """A balcony on a wall at y = 0, its floor at z = 0: a slab with a drip edge, a front, now and then a chair and a towel over the rail.

    front: glass, steel (upright bars), rails (level pipes), solid, breeze (pierced blocks). 140 to 210 triangles, steel 520, breeze 430.
    """
    half = w / 2
    way = [(-half, 0, 0), (-half, -out, 0), (half, -out, 0), (half, 0, 0)]
    m.quads("terracotta" if tiles else "stucco", [[(-half, -out, 0), (half, -out, 0), (half, 0, 0), (-half, 0, 0)]], tint=tiles or darker(tint, .88))
    m.quads("stucco", [[(-half, 0, -slab_), (half, 0, -slab_), (half, -out, -slab_), (-half, -out, -slab_)]], tint=tint)
    edge = [(0, -slab_), (-.05, -slab_), (-.05, -slab_ - .025), (0, -slab_ - .025), (0, -.05), (.025, -.05), (.025, 0), (0, 0)]
    run = way if sides else way[1:3]
    sweep(m, "stucco", edge[2:], run, ring_closed=False, tint=tint, cut=2., vary=.015)
    FRONTS[front](m, [np.array(p) for p in run], high, tint, rail)
    if m.chance(chair):
        seat(m, m.rnd(-half + .6, half - .6), -out * .5, turn=m.rnd(-35, 35))
    if m.chance(towel) and front != "breeze":
        hang(m, m.rnd(-half + .5, half - .5), -out, high + .005)


def legs_of(run):
    """The straight lengths of a path, as (a, b, its length)."""
    return [(a, b, float(np.linalg.norm(b - a))) for a, b in zip(run, run[1:])]


def _uprights(m, run, high, rail, gap, thick=.04):
    """Posts along a front and a rail over them."""
    for a, b, long in legs_of(run):
        n = max(1, round(long / gap))
        for k in range(n + (b is run[-1])):
            p = a + (b - a) * np.clip(k / n, .02 / long, 1 - .02 / long)
            beam(m, "steel", p, p + (0, 0, high - .02), thick, thick, bevel=0, end="none", cut=9, tint=rail)
    sweep(m, "steel", [(-.025, high - .03), (.025, high - .03), (.032, high - .012), (.025, high), (-.025, high), (-.032, high - .012)], run, limit=70, cut=9, tint=rail)


def _glazed(m, run, high, tint, rail):
    _uprights(m, run, high, rail, 1.25)
    for a, b, long in legs_of(run):
        n = max(1, round(long / 1.25))
        for k in range(n):
            p, q = (a + (b - a) * ((k + s) / n) for s in (.03, .97))
            for c, d in ((p, q), (q, p)):
                m.quads("glass", [[c + (0, 0, .07), d + (0, 0, .07), d + (0, 0, high - .05), c + (0, 0, high - .05)]], tint=(.62, .8, .76), fade=.3)


def _barred(m, run, high, tint, rail):
    _uprights(m, run, high, rail, 1.8)
    for a, b, long in legs_of(run):
        n = max(2, round(long / .125))
        beam(m, "steel", a + (0, 0, .09), b + (0, 0, .09), .03, .03, bevel=0, end="none", cut=9, tint=rail)
        for k in range(1, n):
            p = a + (b - a) * k / n
            beam(m, "steel", p + (0, 0, .1), p + (0, 0, high - .03), .016, .016, bevel=0, end="none", cut=9, tint=rail)


def _piped(m, run, high, tint, rail):
    _uprights(m, run, high, rail, 1.3, .045)
    for a, b, long in legs_of(run):
        for z in (high * .32, high * .64):
            rod(m, "steel", a + (0, 0, z), b + (0, 0, z), .02, 6, end="none", cut=9, tint=rail)


def _solid(m, run, high, tint, rail):
    sweep(m, "stucco", [(-.1, 0), (.0, 0), (.0, .1), (.0, high - .14), (.0, high - .05), (.03, high - .05), (.03, high), (-.13, high), (-.13, high - .05), (-.1, high - .05)], run, tint=tint, cut=2., vary=.015)


def _breeze(m, run, high, tint, rail, size=.3):
    """Pierced blocks between a curb and a coping: each a square with a bar across its middle."""
    sweep(m, "stucco", [(-.1, 0), (.0, 0), (.0, .07), (-.1, .07)], run, tint=tint, cut=2)
    sweep(m, "stucco", [(-.13, high - .06), (.03, high - .06), (.03, high), (-.13, high)], run, tint=tint, cut=2)
    rows = max(1, round((high - .13) / size))
    zs = np.linspace(.07, high - .06, 2 * rows + 1)
    for a, b, long in legs_of(run):
        xs = np.linspace(0, long, max(1, round(long / size)) + 1)
        with m.along(a, b, 0):
            for rects, y in (([(x - .036, .07, x + .036, high - .06) for x in xs], 0.), ([(0, z - t, long, z + t) for z, t in zip(zs[1:-1], ([.018, .034] * rows))], .008)):
                bars(m, "smooth", rects, .012 + y, .088 - y, "tb" if not y else "lr", tint=tint, vary=.03)
                m.quads("smooth", [[(x1, .088 - y, z0), (x0, .088 - y, z0), (x0, .088 - y, z1), (x1, .088 - y, z1)] for x0, z0, x1, z1 in rects], tint=tint)


FRONTS = dict(glass=_glazed, steel=_barred, rails=_piped, solid=_solid, breeze=_breeze)


def seat(m, x=0., y=0., turn=0., tint=None):
    """A stacking chair of plastic, good from a few metres off. 80 triangles."""
    look = dict(tint=tint or m.pick(("white", "white", "seafoam", "butter")), vary=.03)
    with m.at(x, y, 0, turn=turn):
        box(m, "plastic", (-.24, -.24, .4), (.24, .2, .44), bevel=0, **look)
        with m.at(0, .2, .44, tip=-14):
            box(m, "plastic", (-.23, -.02, 0), (.23, .015, .46), bevel=0, **look)
        for s in (-1, 1):
            beam(m, "plastic", (s * .24, -.24, .62), (s * .24, .24, .66), .05, .03, bevel=0, cut=9, **look)
            for fy in (-.22, .2):
                beam(m, "plastic", (s * .25, fy * 1.05, 0), (s * .24, fy, .63), .045, .04, bevel=0, cut=9, end="none", **look)


def hang(m, x=0., y=0., z=1.05, wide=.6, tint=None):
    """A beach towel thrown over a rail along x. 30 triangles."""
    ink, xs = tint or m.pick(("coral", "aqua", "butter", "royal", "conch", "orange")), np.linspace(-wide / 2, wide / 2, 4) + x
    line = [(-.05, -m.rnd(.45, .7)), (-.055, -.2), (-.035, .0), (.0, .014), (.035, .0), (.045, -m.rnd(.3, .5))]
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        net = np.array([[(a, y + p, z + q + .02 * k), (b, y + p * 1.1, z + q + .02 * k)] if r in (0, 5) else [(a, y + p, z + q), (b, y + p, z + q)] for r, (p, q) in enumerate(line)])
        m.grid("canvas", net, tint=ink if k != 1 else "white")


def roomfront(m, bays=6, floors=4, w=4.2, h=3.1, out=1.4, wall=None, tint="white", **how):
    """The front of a hotel from x = 0: room bays side by side and stacked, with a wall at each end. wall may be several paints, taken in turn from
    left to right; the rest is as in roombay. About 330 triangles a room.
    """
    walls = [wall] if wall is None or isinstance(wall, str) else wall
    for i, j in ((i, j) for j in range(floors) for i in range(bays)):
        with m.at((i + .5) * w, 0, j * h):
            roombay(m, w, h, out, wall=walls[i % len(walls)], tint=tint, fin="last" if i == bays - 1 else True, **how)
    bars(m, "stucco", [(0, j * h - .2, .14, (j + 1) * h - .2) for j in range(floors)], -out - .06, 0, "b", tint=tint)


def roombay(m, w=4.2, h=3.1, out=1.4, front="glass", tint="white", rail="silver", wall=None, door=(2.5, 2.2), room="hotel", fin=True, life=1., lights=True):
    """One hotel room from floor to floor, drawn about its middle, to set side by side and stack: wall, sliding door, lamp, balcony, and at its
    right a wall against the neighbours (fin, which is "last" where the building ends there). life is how many chairs and towels there are. roomfront draws many.

    About 330 triangles with a glass, solid or pipe front, 540 with upright bars and 470 with breeze blocks. lights=False: the lamp shines, but lights nothing.
    """
    wall, x, half = wall or tint, m.pick((-1, 1)) * (w - door[0]) * .18, door[0] / 2
    panel(m, "stucco", [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], [(x - half, 0, x + half, door[1])], cut=2.2, tint=wall)
    with m.at(x, 0, 0):
        sliding(m, *door, room, lights=2, trim=wall)
    lit = x - half - .22 if x > 0 else x + half + .22
    stuff, paint = glow(lights, "white")
    box(m, stuff, (lit - .05, -.09, 1.9), (lit + .05, .0, 2.08), bevel=0, hide="f", tint=paint)
    balcony(m, w - (.14 if fin else 0), out, front, tint=tint, rail=rail, sides=not fin, chair=.55 * life, towel=.3 * life)
    if fin:
        with m.at(w / 2 - (.07 if fin == "last" else 0), 0, 0):
            bars(m, "stucco", [(-.07, -.2, .07, h - .2)], -out - .06, 0, "b", tint=tint)


# entrances and roofs ------------------------------------------------------------------------------------------

def entrance(m, w=8., out=5., high=3.6, tint="white", accent="teal", columns=(2, 2), lamps=(3, 2), foot="stone", lights=True):
    """A roof over a hotel's drive on round columns, drawn about the middle of the wall it meets at y = 0: three stepped edges, lamps in the ceiling.

    columns and lamps are how many along x and along y. lights=False: the lamps shine, but light nothing. 2,300 triangles.
    """
    half, way = w / 2, [(-w / 2, 0, high), (-w / 2, -out, high), (w / 2, -out, high), (w / 2, 0, high)]
    edge = [(-.3, 0), (-.16, 0), (-.16, .1), (-.06, .1), (-.06, .2), (0, .22), (0, .5), (.03, .5), (.03, .58), (-.3, .6)]
    sweep(m, "stucco", edge, way, tint=tint, cut=1., vary=.015)
    sweep(m, "gloss", [(.004, .3), (.012, .3), (.012, .38), (.004, .38)], way, tint=accent, cut=2)
    panel_y = lambda z, flip: [(-half + .1, -out + .1, z), (half - .1, -out + .1, z), (half - .1, 0, z), (-half + .1, 0, z)][::-1 if flip else 1]
    m.quads("smooth", [panel_y(high + .05, True)], tint=tint), m.quads("tar", [panel_y(high + .56, False)])
    stuff, paint = glow(lights, "white")
    for x in np.linspace(-half, half, lamps[0] + 2)[1:-1]:
        for y in np.linspace(-out, 0, lamps[1] + 2)[1:-1]:
            lathe(m, stuff, [(.16, .0), (.12, -.035), (0, -.045)][::-1], x, y, high + .05, 14, tint=paint)
            lathe(m, "chrome", [(.16, -.02), (.19, -.015), (.19, 0)], x, y, high + .05, 14, tint="silver")
    for x in np.linspace(-half + .7, half - .7, columns[0]):
        for y in np.linspace(-out + .7, -.9, columns[1]) if columns[1] > 1 else (-out + .7,):
            lathe(m, "stucco", [(.2, .34), (.185, high * .5), (.17, high - .2), (.2, high - .16), (.2, high - .1), (.28, high - .03), (.28, high + .05)], x, y, 0, 18, tint=tint)
            lathe(m, foot, [(.3, 0), (.3, .26), (.28, .3), (.2, .34)], x, y, 0, 18, tint=accent if foot == "tiles" else "keystone")


def parapet(m, path=((3, 2), (-3, 2), (-3, -2), (3, -2)), z=0., high=.8, thick=.22, tint="white", coping="chalk", closed=True, spouts=3.2, belt=True, age=.5):
    """A low wall round a flat roof, walked counter-clockwise, its outer face on the path: a coping with a drip, streaks
    below it, a moulding at its foot (belt), spouts for rain.

    About 30 triangles a metre. high is the height of the wall over z; the roof behind it may lie a little lower.
    """
    run = [(x, y, z) for x, y in path]
    sweep(m, "stucco", [(0, high), (-thick, high), (-thick, -.05)], run, closed=closed, ring_closed=False, tint=darker(tint, .92), cut=2.5)
    sweep(m, "stucco", [(0, 0), (0, .1), (0, high - .14), (0, high)], run, closed=closed, ring_closed=False, tint=tint, cut=1.6)
    if belt:
        sweep(m, "stone", [(-.02, -.07), (.03, -.07), (.03, -.05), (.06, -.02), (.06, .02), (-.02, .05)], run, closed=closed, tint=coping, cut=2, vary=.02)
    low, back = high - .015, -thick - .05
    cap = [(back, low), (-thick, low), (-thick, high), (0, high), (0, low), (.05, low), (.05, high + .05), (-thick / 2, high + .075), (back, high + .05)]
    sweep(m, "stone", cap, run, closed=closed, tint=coping, cut=1.4, vary=.02)
    for a, b in zip(path, [*path[1:], path[0]] if closed else path[1:]):
        long = math.dist(a, b)
        with m.along(a, b, z):
            band(m, "streaks", .03, long - .03, high - .012, high * .85, .2 + .5 * age, -.001)
            at = np.arange(spouts / 2, long - .3, spouts) if spouts else ()
            bars(m, "steel", [(x - .07, .1, x + .07, .2) for x in at], -.16, 0, tint="silver")
            bars(m, "steel", [(x - .055, .112, x + .055, .188) for x in at], -.163, 0, "lrtb", tint="#151515")
            for x in at:
                stain(m, "drip", x, .1, .35, .9, .5 + .4 * age, -.002)


def screen(m, w=8., d=5., h=2.2, z=0., tint="slate", pitch=.2, plant=True):
    """A louvred screen round the machines on a roof, drawn about its middle. 760 triangles for 8 x 5 m, the machines 740 more."""
    for side, (a, b) in enumerate((((w / 2, d / 2), (-w / 2, d / 2)), ((-w / 2, d / 2), (-w / 2, -d / 2)), ((-w / 2, -d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)))):
        long, cap = math.dist(a, b), h - .002 * (side % 2)                      # two of the capping beams a hair lower, for they cross at the corners
        with m.along(a, b, z):
            for low in np.arange(.22, h - .05, pitch):
                f, r, top = -.02, .1, low + pitch * .8                               # their noses and backs, mitred where two sides meet
                nose, back = [(f, f), (long - f, f)], [(r, r), (long - r, r)]
                strip = [[(*p, a), (*q, a), (*u, b), (*v, b)] for (p, q), a, (u, v), b in (
                    (nose, low, back[::-1], top), (nose, low - .03, nose[::-1], low), (nose[::-1], low - .03, back, top - .02), (back[::-1], top - .02, back, top))]
                m.quads("seam", strip, tint=tint, vary=.03)
            n = max(1, round(long / 2.4))
            for k in range(n):
                beam(m, "steel", (k * long / n, .07, 0), (k * long / n, .07, h), .09, .1, up=(0, -1, 0), bevel=.006, cut=3, tint=tint)
            beam(m, "steel", (-.03, .03, cap), (long + .03, .03, cap), .06, .2, up=(0, -1, 0), bevel=.008, cut=3, tint=darker(tint, .85))
    for x in np.linspace(-w / 2, w / 2, max(1, round(w / 3)) * 2 + 1)[1::2] if plant else ():
        box(m, "steel", (x - 1., -d * .28, z + .1), (x + 1., d * .28, z + h * .72), bevel=.03, cut=2, tint="bone")
        for y in (-d * .14, d * .14):
            lathe(m, "steel", [(.5, 0), (.5, .1), (.45, .1), (.45, .02), (0, .02)], x, y, z + h * .72, 14, tint="charcoal")
