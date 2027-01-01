"""Fort Zachary, the low sea fort at the harbour mouth: six sides round a parade ground, water round all but its door.

The land side is at +y, with the barracks over the gate. Three sides to the sea have two tiers of gun rooms; the other two were cut down to one and carry grass.
A granite stair climbs to the upper tier, an earth ramp to the grass, and the grass climbs on to the roof.
"""
import math

import numpy as np

from parts import wear
from shop.outline import grow, lines
from shop.solids import box, floor

from . import lm_forts_zach_front as gatehouse
from . import lm_forts_zach_life as life
from .lm_forts_brick import Arch, face, mend, missing, net, opening, runs, scattered, wash
from .lm_forts_cells import GRANITE, plinth, port_outside, rail, room
from .lm_forts_ground import haze, rained, shade
from .lm_forts_zach_plan import CORNERS, CURB, FLOOR, FRONT, GREEN, GUNS, K, LEFT, LOW, MOAT, RISING, SEA, SIDES, SLANT, UPPER, WALL, corner, handrail, marks, slab, string, top

ROOMS = {"left": (LEFT, 4, 2), "slant": (SLANT, 3, 2), "sea": (SEA, 8, 2), "rising": (RISING, 3, 1)}


def fort(m):
    for name, (side, count, tiers) in ROOMS.items():
        gun_rooms(m, name, side, count, tiers)
        outer(m, side, count, tiers)
        yard_face(m, side, count, tiers)
    green_side(m)
    decks(m)
    moat(m)
    stair(m)
    ramp(m)
    gatehouse.draw(m)
    life.draw(m)


# the rooms ------------------------------------------------------------------------------------------------------------

def gun_rooms(m, name, side, count, tiers):
    half = side.inner / count / 2
    with side.yard(m):
        for tier in range(tiers):
            for j, (x, _) in enumerate(side.mids(count)):
                ways = "l" * (j > 0) + "r" * (j < count - 1)
                with m.at(x, 0, UPPER if tier else FLOOR):
                    room(m, K, GUNS, half, ways, (.23, .23) if not tier else (.23,), plain=tier > 0, gone=.01)
                    if tier and not (name == "left" and j == 2):
                        rail(m, -1.75, 1.75)


def outer(m, side, count, tiers):
    """The wall to the water: granite at its foot, a port for every gun, a course of granite below the breast wall."""
    w, h, sill = GUNS.port
    with side.outside(m):
        long, heads = side.long, [top(side, s) + 1. for s in marks(side, 8)]
        spots = [(u, z) for _, u in side.mids(count) for z in (FLOOR, UPPER)[:tiers]]
        holes = [(u - w / 2, z + sill, u + w / 2, z + sill + h) for u, z in spots]
        flat = min(heads)
        face(m, K, [(0, -.6), (long, -.6), (long, flat), (0, flat)], holes=holes, cut=1.15)
        slope(m, long * marks(side, 8), flat, np.array(heads))
        for u, z in spots:
            with m.at(u, 0, z):
                port_outside(m, GUNS, shutters=m.pick([None, 15, 62, 74]), plain=z > 1)
                wear.stain(m, "rustrun", m.rnd(-.3, .3), sill + .02 - .2, .5, m.rnd(.8, 1.5), .7)
        plinth(m, 0, long)
        if side is not RISING:
            string(m, 0, long, flat - .48)
        weathered(m, long, flat, holes)


def slope(m, xs, low, heads):
    """The part of a wall above low whose top rises and falls along xs."""
    if heads.max() > low:
        p = np.array([np.stack([xs, low + (heads - low) * f], -1) for f in (0, .5, 1)])
        net(m, K, np.insert(p, 1, 0, axis=2), (0, -1, 0), p)


def weathered(m, long, high, holes):
    """Salt low down, rain marks from above, lost bricks and one or two mended places."""
    runs(m, 0, long, high - .9, round(long / 2.6), holes, size=(1.2, 3.2), strength=.7)
    haze(m, .1, long - .1, .52, min(high - .6, 5.2), .34, clear=holes)
    a = m.rnd(.05, .3) * long                                                                # the whitewash has held on along one stretch, not all round
    wash(m, a, a + m.rnd(.3, .45) * long, .55, min(high - 1.2, 3.2), .42, clear=holes, tint="#c6b3a5")
    wear.band(m, "splash", 0, long, .5, 1.1, .8, holes=holes)
    missing(m, K, scattered(m, .3, long - .3, .8, high - .3, round(long * high / 7), holes))
    done = []
    for _ in range(round(long / 12)):
        x, z = m.rnd(1.5, long - 1.5), m.rnd(.8, high - 2)
        if not any(a - 1.1 < x < c + 1.1 and b - 1.2 < z < d for a, b, c, d in holes):
            x += apart(x, z, done)
            mend(m, K, x, z, m.rnd(.8, 1.5), round(m.rnd(7, 15)), m.pick(["#e3c6c0", "#c9acae"]))


def apart(x, z, done):
    """How far a mended place has to move so that it doesn't lie on another one."""
    near = any(abs(x - a) < 1.4 and abs(z - b) < 1.1 for a, b in done)
    done.append((x, z))
    return -1.6 * near


def yard_face(m, side, count, tiers):
    """The face to the parade with the arches of its rooms, a band of bricks on end over each tier and a granite edge."""
    with side.yard(m):
        long, high = side.inner, min(top(side, 0), top(side, 1))
        things = [(x, z, GUNS.arch) for x, _ in side.mids(count) for z in (FLOOR, UPPER)[:tiers]]
        face(m, K, [(0, -.1), (long, -.1), (long, high), (0, high)], things, cut=1.15)
        clear = [b for x, z, a in things for b in a.boxes(x, z)]
        xs = long * (1 - marks(side, 7))[::-1]
        slope(m, xs, high, np.array([top(side, 1 - x / long) for x in xs]))
        runs(m, 0, long, high - .1, round(long / 3), clear, size=(.8, 2.))
        wear.band(m, "splash", 0, long, 0, .6, .7, holes=clear)
        missing(m, K, scattered(m, .2, long - .2, .3, high - .3, round(long * high / 8), clear))
        if tiers > 1:
            string(m, 0, long, UPPER - .42)


# the tops ---------------------------------------------------------------------------------------------------------------

def decks(m):
    """Flagstones over the rooms of the sea sides, grass over the others, and the breast wall with its granite lid round all of them."""
    for k, side in enumerate(SIDES[1:], 1):
        grass = side in (RISING, GREEN)
        p = np.array([deck_row(m, k, side, f, grass and 0 < f < 1) for f in np.linspace(0, 1, 5)])
        p = p[::-1] if np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[2] < 0 else p
        tint = shade(p, 0., .75) if grass else m.dice.uniform(.72, .98, (p.shape[0] * p.shape[1], 1)) * np.array([.74, .7, .66])
        m.grid("lawn" if grass else "cement", p, None, p[..., :2], tint=tint)
        breast(m, k, side)
        if not grass:
            with side.outside(m, 7.304):
                rained(m, 3, side.long - 3, 2.2, 5.6, round(side.long / 4))


def deck_row(m, k, side, f, lumpy):
    """Points along a side's roof, so far (0 to 1) from the breast wall to the yard; grass is lumpy but for its edges."""
    a, b = (p + (q - p) * f for p, q in ((corner(k, WALL), np.array(side.ia)), (corner(k + 1, WALL), np.array(side.ib))))
    return [(*(a + (b - a) * s), top(side, s) + (m.rnd(.03, .09) if lumpy and 0 < s < 1 else 0)) for s in marks(side, max(4, round(side.long / 2.2)))]


def breast(m, k, side):
    """The breast wall on one side: its inner face, and the granite on top, a slab knocked askew here and there."""
    a, b = corner(k, WALL), corner(k + 1, WALL)
    n = max(4, round(side.long / 1.9))
    s = (1 - marks(side, n))[::-1]
    with m.along(b, a):
        long = math.dist(a, b)
        low, high = [top(side, 1 - x) for x in s], [top(side, 1 - x) + 1. for x in s]
        net(m, K, [[(x * long, 0, z) for x, z in zip(s, row)] for row in (low, high)], (0, -1, 0), [[(x * long, z) for x, z in zip(s, row)] for row in (low, high)])
    a0, b0, a1, b1 = np.array(side.a), np.array(side.b), corner(k, WALL + .06), corner(k + 1, WALL + .06)
    out = np.array([side.way[1], -side.way[0]]) * .07
    s, e = marks(side, n), .004 / side.long
    for j in range(len(s) - 1):
        q = [a0 + out + (b0 - a0) * (s[j] + e), a0 + out + (b0 - a0) * (s[j + 1] - e), a1 + (b1 - a1) * (s[j + 1] - e), a1 + (b1 - a1) * (s[j] + e)]
        z = [top(side, s[j]) + 1., top(side, s[j + 1]) + 1.]
        slab(m, q, [z[0], z[1], z[1], z[0]], .2, m.rnd(.84, 1.06))
    bed(m, side, s, (a0, b0), (a, b))


def bed(m, side, s, *edges):
    """The mortar that the granite of a breast wall lies in, which shows in its joints: between two edges, each from corner to corner."""
    p = np.array([[(*(a + (b - a) * f), top(side, f) + 1) for f in s] for a, b in edges])
    net(m, K, p, (0, 0, 1), p[..., :2])


def green_side(m):
    """The side that was cut down: a plain wall with loopholes for muskets, earth and grass on top of it, held by a wall to the parade."""
    with GREEN.outside(m):
        long = GREEN.long
        slits = [(x + d - .09, 1.35, x + d + .09, 2.25) for x in np.arange(3.4, long - 2, 4.3) for d in (0, 1.1)]
        face(m, K, [(0, -.6), (long, -.6), (long, LOW + 1), (0, LOW + 1)], holes=slits, cut=1.15)
        for a, b, c, d in slits:
            slit(m, a, b, c, d)
        plinth(m, 0, long)
        weathered(m, long, LOW + 1, slits)
    with GREEN.yard(m):
        long = GREEN.inner
        face(m, K, [(0, -.1), (long, -.1), (long, LOW), (0, LOW)], cut=1.2)


def slit(m, a, b, c, d):
    """A loophole: dark behind, granite over and under it."""
    m.quads("concrete", [[(a, .3, b), (c, .3, b), (c, .3, d), (a, .3, d)], [(a, 0, b), (a, .3, b), (a, .3, d), (a, 0, d)], [(c, 0, b), (c, .3, b), (c, .3, d), (c, 0, d)][::-1], [(a, 0, d - .004), (a, .3, d - .004), (c, .3, d - .004), (c, 0, d - .004)],
                           [(a, .04, b - .003), (c, .04, b - .003), (c, .3, b - .003), (a, .3, b - .003)]],
            tint=np.repeat(np.array([[.012] * 3, [.2, .1, .08], [.2, .1, .08], [.1, .05, .04], [.1, .05, .04]]), 4, 0))
    for z0, z1 in ((b - .15, b), (d, d + .2)):
        box(m, "stone", (a - .16, -.02, z0), (c + .16, .06, z1), .01, hide="f", tint=GRANITE, vary=.06)


# water and ways up ----------------------------------------------------------------------------------------------------------

def moat(m):
    """Shallow green water between the walls and a kerb of old stone, except before the gate, where a causeway comes in."""
    wall, edge, far = (np.asarray(grow(CORNERS, d)) for d in (.02, MOAT, MOAT + CURB))
    (x0, x1), (a, b) = gatehouse.APRON, edge[:2, 0]
    gate = [(0., (a - x1) / (a - b)), ((a - x0) / (a - b), 1.)]
    for k in range(6):
        on = lambda w, s, k=k: w[k] + (w[(k + 1) % 6] - w[k]) * s
        for s0, s1 in [(0., 1.)] if k else gate:
            lake(m, on(wall, s0), on(wall, s1), on(edge, s1), on(edge, s0), k == 0)
            run = lines(s0, s1, 1.3 / math.dist(edge[k], edge[(k + 1) % 6]))
            for s, t in zip(run, run[1:]):
                kerbstone(m, [on(edge, s + .0006), on(far, s + .0006), on(far, t - .0006), on(edge, t - .0006)])


def kerbstone(m, q):
    """A block over the corners q (x, y), its top a little higher or lower than the next."""
    h = .42 + m.rnd(-.025, .02)
    up, low = [[(*p, z) for p in q] for z in (h, -.6)]
    m.quads("stone", [up] + [[low[j], low[(j + 1) % 4], up[(j + 1) % 4], up[j]] for j in range(4)], tint="#9b948a", vary=.09)


def lake(m, a, b, c, d, front):
    """One stretch of the moat: a weedy bottom and water over it."""
    n = max(3, round(math.dist(a, b) / 2.4))
    for stuff, z, look in (("sand", .03, dict(tint="#6c6f4d")), ("water", .2, dict(tint="#5f8577", fade=.78))):
        s, t = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, 3))
        p = (a + (b - a) * s[..., None]) * (1 - t[..., None]) + (d + (c - d) * s[..., None]) * t[..., None]
        p = np.concatenate([p, np.full((*p.shape[:2], 1), z)], -1)
        p = p[::-1] if np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[2] < 0 else p
        m.grid(stuff, p, np.broadcast_to((0., 0, 1), p.shape), p[..., :2], **look)


def stair(m):
    """Granite steps from the parade to the upper tier on a slope of brick with an arch under its landing."""
    high, wide, n = UPPER, 1.75, 22
    with LEFT.yard(m):
        long = LEFT.inner
        x1, x0 = long - .5, long - 6.1
        going, land = (x1 - x0) / n, 3.1
        for j in range(n):
            a = x1 - going * (j + 1)
            box(m, "stone", (a, -wide, high * j / n - .12), (a + going + .03, .002, high * (j + 1) / n), .012, hide="b", tint=GRANITE, vary=.06)
        under = Arch(2.0, 1.7, .8, 10)
        with m.at(0, -wide + .06, 0):
            face(m, K, [(x0 - land, -.1), (x0, -.1), (x0, high - .24), (x0 - land, high - .24)], [(x0 - land / 2, 0, under)], cut=1.1)
            face(m, K, [(x0, -.1), (x1, -.1), (x1, -.05), (x0, high - .05)], cut=1.1)
            opening(m, K, under, x0 - land / 2, 0, 0, wide - .063, (.23,))
        face(m, K, [(x0, -.1), (x1, -.1), (x1, -.05), (x0, high - .05)], y=-.004, flip=True, cut=1.3)          # its back, which one sees from the gun rooms
        face(m, K, [(x0 - land, -.1), (x0, -.1), (x0, high - .05), (x0 - land, high - .05)], [(x0 - land / 2, 0, under)], y=-.004, flip=True, cut=1.3)
        with m.along((x0 - land, 0), (x0 - land, -wide + .06)):
            face(m, K, [(0, -.1), (wide - .06, -.1), (wide - .06, high - .24), (0, high - .24)], cut=1.1)
        box(m, "stone", (x0 - land - .05, -wide - .03, high - .24), (x0 + .02, .002, high), .014, hide="f", tint=GRANITE, cut=1.2)
        iron = [(x0 - land, -.1, high), (x0 - land, -wide + .08, high), (x0, -wide + .08, high), (x1 - .2, -wide + .08, .2)]
        handrail(m, iron)


def ramp(m):
    """The way up for guns on wheels: trodden earth between brick cheeks, along the side with the grass."""
    wide, n = 3.1, 7
    with GREEN.yard(m):
        long = GREEN.inner
        x0, x1 = 3.4, long - .6                                                       # its head and its foot
        xs = np.linspace(x0, x1, n + 1)
        high = lambda x: LOW * (x1 - x) / (x1 - x0)
        p = np.array([[(x, -wide + .4 + (wide - .4) * f, high(x) + .05 + m.rnd(0, .03)) for x in xs] for f in np.linspace(0, 1, 4)])
        p = np.concatenate([p[:, :1] - (.3, 0, .1), p], 1)          # its head dips into the grass, and its side stays under the roof's edge, or one sees beneath it
        p[-1, :, 2] = np.minimum(p[-1, :, 2], LOW - .03)
        m.grid("sand", p, None, p[..., :2], tint="#b9a888"), m.grid("lawn", p[2:] + (0, 0, .02), None, p[2:, :, :2], tint="#c9cbb8")
        floor(m, "lawn", [(0, -wide + .4), (x0, -wide + .4), (x0, .01), (0, .01)], LOW, tint="#dde0cf")
        for y, flip in ((-wide, False), (-wide + .42, True)):
            face(m, K, [(x0, -.1), (x1, -.1), (x1, .35), (x0, LOW + .35)], y=y, flip=flip, cut=1.1)
            face(m, K, [(0, -.1), (x0, -.1), (x0, LOW + .35), (0, LOW + .35)], y=y, flip=flip, cut=1.1)
        for a, b in zip([0, *xs], xs):
            za, zb = LOW + .35 if a <= x0 else high(a) + .35, high(b) + .35
            slab(m, [(a + .005, -wide - .05), (b - .005, -wide - .05), (b - .005, -wide + .47), (a + .005, -wide + .47)], [za, zb, zb, za], .14, m.rnd(.85, 1.05))
        with m.along((x1, -wide), (x1, -wide + .42)):
            face(m, K, [(0, -.1), (.42, -.1), (.42, .35), (0, .35)])
        with m.at(0, -wide, 0):
            runs(m, 0, long - 6, 2.6, 4, size=(.8, 1.8)), missing(m, K, scattered(m, .3, 9, .3, 2.2, 12))
