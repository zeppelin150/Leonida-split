"""The striped walls of the Second National Bank: red brick and cream paint by turns, every stripe running on round the corners and back into the openings; nests of
diamonds over the upper windows, a frieze of panels, and a row of tiles along the top."""
import math

import numpy as np

from parts import roofs
from parts.clay import barrels, half_tile
from parts.mouldings import blocks, moulding
from parts.rooms import cell, pane, slice_of
from parts.wear import band, stain
from shop.mesh import Model, unit
from shop.solids import beam, box, plate

from .lm_brick_bank_plan import (BELT, COAT, CORNICE, CREAM, CREAM_STONE, EAST, FLAT, FLOOR, FOOT, FRONT, HALF, HEAD, IRON, LAST, LEFT, NORTH, OCHRE, OXBLOOD, RED, RIGHT, SILL,
                                 SPRING, STREET, TILE, TOP, WALL, WOOD)
from .lm_brick_work import COURSE, Round, block, face, follow, sashes, slab, square, up

HALL = .37                                                # the number its windows share, so that they are lit or dark together
ABOVE = (("halfblind", (0, 0, 1, 1)), ("drapes", (0, 0, 1, 1)), ("blind", (0, .3, 1, 1)), ("office", (0, 0, 1, 1)), ("gap", (0, 0, 1, 1)))


# stripes and openings ---------------------------------------------------------------------------------------------------

def striped(m, long, bands, things=(), x0=0.):
    """A stretch of wall in bands, and its openings: things are (x, z, opening). Each band counts its courses from its own foot."""
    holes = [h for x, z, u in things for h in u.holes(x, z)]
    for z0, z1, clay in bands:
        cut = [(a, max(b, z0), c, min(d, z1)) for a, b, c, d in holes if b < z1 - .004 and d > z0 + .004]
        face(m, clay, slab(long, z0, z1, x0), cut, cut=1.3, shift=(0, -z0))
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m, (x, z))


def jambs(m, half, z0, z1, deep, bands=WALL, lift=0.):
    """The sides of an opening from z0 to z1, striped like the wall. lift is the height of the frame at hand."""
    for a, b, clay in bands:
        lo, hi = max(a, z0), min(b, z1)
        for s in (-1, 1) if hi - lo > .01 else ():
            y = (0, deep)[::-s]
            q = np.array([(s * half, y[0], lo - lift), (s * half, y[1], lo - lift), (s * half, y[1], hi - lift), (s * half, y[0], hi - lift)])
            m.quads(clay.stuff, [q], q[:, 1:] + (0, lift - a), tint=clay.tone(m, q))


class Arch(Round):
    """A window of the upper floor. Its arch is a plain cream band a finger proud of the wall."""

    def __init__(self, w=1.05, fill=None, foot=FLOOR, wide=.3, steps=12, deep=.24):
        super().__init__(w, SPRING - foot + w / 2, None, ((wide, 0.),), None, deep, steps, fill, RED, feet=False)

    def draw(self, m, at=(0., 0.)):
        self.at, by, y = (at[0], at[1] - SPRING), self.over, -.022
        self.shoulders(m, by)
        follow(m, self, CREAM, [(by, 0.), (by, y), (0., y), (0., self.deep)], legs=False)
        half, z = self.w / 2, self.spring
        m.quads(CREAM.stuff, [[(a, 0, z), (b, 0, z), (b, y, z), (a, y, z)] for a, b in ((-half - by, -half), (half, half + by))], tint=CREAM.tint)
        jambs(m, half, at[1], SPRING, self.deep, lift=at[1])
        m.quads("stone", [[(-half, 0, .0), (half, 0, .0), (half, self.deep, .02), (-half, self.deep, .02)]], tint=CREAM_STONE)
        if self.fill:
            self.fill(m, self)


class Tall:
    """A square-headed window of the banking hall, under a flat arch of cream render that spreads upwards into the stripe over it."""

    def __init__(self, w=1.25, fill=None, foot=SILL, top=HEAD, deep=.3, sill=True, flat=FLAT, bands=WALL, splay=.37):
        self.w, self.h, self.fill, self.deep, self.sill, self.flat, self.bands, self.splay = w, top - foot, fill, deep, sill, flat, bands, splay

    def holes(self, x, z):
        return [(x - self.w / 2, z, x + self.w / 2, z + self.h)]

    def draw(self, m, at=(0., 0.)):
        half, h, deep = self.w / 2, self.h, self.deep
        jambs(m, half, at[1], at[1] + h, deep, self.bands, at[1])
        far, top = half + .03 + self.splay, self.flat - at[1]
        spread = [(-half - .03, h), (half + .03, h), (far, top), (-far, top)]
        plate(m, "stucco", spread, .02, y=-.02, back=False, tint=CREAM_STONE, vary=.02)
        m.quads("stucco", [[(-half, deep, h), (half, deep, h), (half, 0, h), (-half, 0, h)]], tint=CREAM_STONE)
        if self.sill:
            box(m, "stone", (-half - .1, -.09, -.1), (half + .1, deep, .0), bevel=.012, hide="f", tint=CREAM_STONE)
            stain(m, "drip", m.rnd(-half, half), -.1, .25, m.rnd(.3, .6), m.rnd(.3, .6))
        if self.fill:
            self.fill(m, self)


class Gap(Tall):
    """Only the hole, for the other side of a wall."""

    def draw(self, m, at=(0., 0.)):
        pass


def hall(at=None):
    """A window of the banking hall. at says where along the clerks' counter in there its view begins, from 0 to .7; otherwise chance does."""
    def draw(m, u):
        share = u.w / u.h / 2                              # the picture is twice as wide as high
        start = m.rnd(0, 1 - share) if at is None else at
        before, m.number = getattr(m, "number", None), HALL
        banking(m, u, "counter", (start, start + share))
        m.number = before
    return draw


def banking(m, u, room="office", part=(0, 1), iron=True):
    """What fills a tall window: a frame in oxblood, a bar across at two thirds, glass, and iron in front. part is the stretch of the room that shows."""
    half, h, y = u.w / 2, u.h, u.deep - .1
    place = slice_of(cell(m, room), *part)
    drawn = cell(m, "shade") if room == "counter" and m.chance(.8) else place          # a linen blind against the sun, without which the windows are black from across the street
    square(m, "gloss", -half, 0, half, h, .075, y, .1, OXBLOOD, .1)
    bar, whole, mids = h * .7, (-half, 0, half, h), (-half + .06, 0, half - .06) if u.w > 1 else (-half + .06, half - .06)
    beam(m, "gloss", (-half + .07, y + .03, bar), (half - .07, y + .03, bar), .07, .07, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=OXBLOOD)
    for a, b in zip(mids, mids[1:]):
        for seen, lo, hi, frame in ((place, .09, bar - .02, whole), (drawn, bar + .02, h - .06, whole if drawn is place else (-half, bar - h * .9, half, h))):
            pane(m, seen, a, lo, b, hi, frame, y + .055, m.rnd(.75, 1.))
    for x in mids[1:-1]:
        beam(m, "gloss", (x, y + .035, .09), (x, y + .035, h - .06), .05, .06, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=OXBLOOD)
    if iron:
        grille(m, u.w - .02, h - .02, .07)


def grille(m, w, h, y, gap=.125, both=False):
    """Bars with points, four flat rails, and a row of diamonds between the middle two: 200 triangles, or 450 to be seen from both sides."""
    xs = np.linspace(-w / 2 + .02, w / 2 - .02, max(3, round(w / gap)) + 1)
    mid, more = h * .58, "f" * both
    top = mid + (xs[1] - xs[0]) * 1.5
    uprights(m, xs, ((.02, mid), (top, h - .1)), y, "klr" + more)
    flats = np.array((.13, mid, top, h - .26))[:, None]
    blocks(m, "iron", flats * (0, 0, 1) + (-w / 2, y - .014, -.016), flats * (0, 0, 1) + (w / 2, y + .002, .016), "ktb" + "flr" * both, IRON)
    for flat, edges in ((_points(xs, h), (0, 1, 3)), (_links(xs, mid, top), (0, 2))):
        if both:
            thick(m, flat, y, edges)
        else:
            m.quads("iron", np.insert(np.array(flat), 1, y - .01, axis=2), tint=IRON)


def thick(m, flat, y, edges, deep=.008):
    """Flat iron that is seen from both sides: its front, its back, and the edges that start at the corners named."""
    front = np.insert(np.array(flat), 1, y - deep / 2, axis=2)
    back = front + (0, deep, 0)
    rims = [np.stack([back[:, j], back[:, (j + 1) % 4], front[:, (j + 1) % 4], front[:, j]], 1) for j in edges]
    m.quads("iron", np.concatenate([front, back[:, ::-1], *rims]), tint=IRON)


def uprights(m, xs, spans, y, faces):
    """Thin square bars at xs, each from a to b for every span (a, b)."""
    lo = np.array([(x, y, a) for x in xs for a, _ in spans])
    hi = np.array([(x, y, b) for x in xs for _, b in spans])
    blocks(m, "iron", lo - (.008, .008, 0), hi + (.008, .008, 0), faces, IRON)


def fanlight(m, w, h, y, n=10):
    """What is over a door instead, seen from the hall too: bars from top to bottom and one row of diamonds between two rails."""
    xs, low, top = np.linspace(-w / 2 + .01, w / 2 - .01, n + 1), h * .28, h * .72
    uprights(m, xs, ((0, low), (top, h)), y, "klrf")
    blocks(m, "iron", [(-w / 2, y - .014, z - .012) for z in (low, top)], [(w / 2, y + .012, z + .012) for z in (low, top)], "ktbf", IRON)
    thick(m, _links(xs, low, top), y - .006, (0, 2))


def _points(xs, h):
    return [[(x - .018, h - .1), (x + .018, h - .1), (x + .002, h - .02), (x - .002, h - .02)] for x in xs]


def _links(xs, mid, top, thin=.7):
    """A diamond of flat iron between every two bars."""
    r, way = np.array([(xs[1] - xs[0]) / 2, (top - mid) / 2]) - .004, np.array([(1, 0), (0, 1), (-1, 0), (0, -1)], float)
    mids = [((a + b) / 2, (mid + top) / 2) for a, b in zip(xs, xs[1:])]
    return [[c + r * p, c + r * q, c + r * q * thin, c + r * p * thin] for c in mids for p, q in zip(way, np.roll(way, -1, 0))]


# the field of diamonds, the frieze, the cornice -------------------------------------------------------------------------

def diamonds(m, x0, x1, mids, arches, rows=20, every=5):
    """Steps of cream headers in the red field: nests of diamonds about each of mids, clear of the arches (x, radius). 80 triangles a metre."""
    q, half = [], .1
    fence = [x0, *((a + b) / 2 for a, b in zip(mids, mids[1:])), x1]
    for r in range(rows):
        z, away = SPRING + up(r), abs(2 * r + 1 - rows) // 2
        holes = [(x - c, x + c) for x, c in ((x, math.sqrt(max(0., far ** 2 - (z + COURSE / 2 - SPRING) ** 2))) for x, far in arches) if c > 0]
        for mid, lo, hi in zip(mids, fence, fence[1:]):
            for k in range(-16, 17):
                if (abs(k) + away) % every == 0:
                    q += _clear(max(lo, mid + (k - 1) * half), min(hi, mid + (k + 1) * half), holes, z)
    q = np.array(q)
    m.quads(CREAM.stuff, q, CREAM.uv(q[..., (0, 2)] * (1, COAT / COURSE)), tint=CREAM.tone(m, q))          # here a pale brick is as low as the red ones round it


def _clear(a, b, holes, z, y=-.004):
    """One header from a to b at height z, less what an arch covers."""
    for lo, hi in holes:
        if a >= lo and b <= hi:
            return []
        a, b = (hi if lo <= a < hi else a), (lo if lo < b <= hi else b)
    return [[(a, y, z), (b, y, z), (b, y, z + COURSE), (a, y, z + COURSE)]] if b - a > .02 else []


def frieze(m, long, unit=1.25):
    """Panels framed in cream and cream diamonds by turns, on red. A diamond stands between two panels, never on a corner."""
    z, high = TOP + .2, CORNICE - TOP - .2
    count = max(1, round(long / unit))
    step, mid = long / count, z + high / 2 + .01
    frames, gems = [(step * (k + .5), 0, mid) for k in range(count)], [(step * k, 0, mid) for k in range(1, count)]
    m.place(_frame(step * .58, high * .72), frames), m.place(_gem(.13, high * .36), gems)


def _frame(w, h, wide=.05, out=.022):
    kit, look = Model("frame", 2), dict(tint=CREAM_STONE)
    a = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
    b = a - np.sign(a) * wide
    at = lambda p, y: np.insert(p, 1, y, axis=1)
    for p, q, y0, y1 in ((a, b, -out, -out), (a, a, 0, -out), (b, b, -out, 0)):
        p, q = at(p, y0), at(q, y1)
        kit.quads("stucco", [[p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]] for j in range(4)], **look)
    return kit


def _gem(w, h, out=.03):
    """A flat diamond: 10 triangles."""
    kit = Model("gem", 2)
    p = np.array([(0, -h), (w, 0), (0, h), (-w, 0)])
    low, high = np.insert(p, 1, 0, axis=1), np.insert(p * .9, 1, -out, axis=1)
    kit.quads("stucco", [high] + [[low[j], low[(j + 1) % 4], high[(j + 1) % 4], high[j]] for j in range(4)], tint=CREAM_STONE)
    return kit


def crown(m, a, b, corners=(False, False)):
    """The cornice of one wall: brick set out in steps over a row of brick teeth, and a slope of short tiles on top. corners says at which ends another wall goes on."""
    long = math.dist(a, b)
    with m.along(a, b, CORNICE):
        for out, z0, z1, faces in ((.04, 0, up(1), "kblr"), (.12, up(2.5), up(3.5), "kblr"), (.18, up(3.5), up(4.5), "kblr")):
            block(m, RED, (0, -out, z0), (long + out * corners[1], 0, z1), faces)          # the far end of each wall fills the corner
        xs = np.arange(.1, long - .05, .2)
        teeth = [(x - .05, x + .05) for x in xs] + [(long - .06, long + .1)] * corners[1]
        blocks(m, RED.stuff, [(x0, -.1, up(1)) for x0, _ in teeth], [(x1, 0, up(2.5)) for _, x1 in teeth], "klrb", RED.tint, vary=.06)
        face(m, RED, slab(long, up(.5), up(3)), cut=3.)
        z, (s0, s1) = up(4.5), corners
        blocks(m, "cement", [(.365 * s0, .32, -.1)], [(long - .365 * s1, .365, z + .185)], "ftk", "#8d7a68")          # mortar behind the tiles
        edge = lambda y: (y * s0, long - y * s1)          # where a line y into the wall starts and ends, mitred at the corners
        (o0, o1), (i0, i1) = edge(-.24), edge(.36)
        m.quads("terracotta", [[(o0, -.24, z + .004), (o1, -.24, z + .004), (i1, .36, z + .11), (i0, .36, z + .11)], [(0, 0., z), (long, 0, z), (o1, -.24, z + .004), (o0, -.24, z + .004)]], tint="#7a3a2c")
        for x, way, open_end in ((0, 1, not s0), (long, -1, not s1)):
            if open_end:
                m.quads("cement", [[(x, y, h) for y, h in ((.36, z), (0, z), (-.24, z + .004), (.36, z + .11))[::way]]], tint="#8d7a68")
        slope(m, long, z, corners)


def hip(m, a, b, left, right):
    """Covers up the line from a to b where two slopes meet. parts.clay beds them in mortar of one pale colour, which shows between these dark tiles like splinters."""
    a, b, ways = np.asarray(a, float), np.asarray(b, float), [roofs.normal(p) for p in (left, right)]
    barrels(m, a, b, unit(ways[0] + ways[1]), TILE)
    long = float(np.linalg.norm(b - a))
    way, t = (b - a) / long, np.linspace(0, 1, max(4, round(long / .2)))[:, None]
    for n in ways:
        down = np.cross(n, way) * np.sign(-np.cross(n, way)[2])
        slant = way[2] / math.hypot(n[0], n[1])
        late = math.sqrt(max(1 - slant ** 2, 0)) / slant          # the further out from the hip, the further up it starts: along the eave
        net = [a + way * (out * late + (long - out * late) * t) + down * (out + m.dice.uniform(-.02, .02, t.shape)) + n * high for out, high in ((.14, .018), (.05, .09))]
        net = np.array(net)[::1 if np.cross(net[0][-1] - net[0][0], net[1][0] - net[0][0]) @ n > 0 else -1]
        m.grid("cement", net, None, tint="#7c5a48", vary=.06)


def slope(m, long, z, corners):
    """The tiles of one wall: whole ones, short ones up to the line of a corner, and a row lying on that line."""
    kit, rise = Model("coping", 4), lambda y: z + .006 + (y + .27) * .175
    half_tile(kit, (0, -.27, rise(-.27)), (0, .36, rise(.36)), .09, TILE, seg=5, stop=.05)
    x0, x1 = .1 - .2 * corners[0], long - .1 + .2 * corners[1]          # .1 in from an open end, and on past a corner
    xs = np.linspace(x0, x1, round((x1 - x0) / .2) + 1)
    far = np.minimum(np.minimum(xs if corners[0] else 9., long - xs if corners[1] else 9.), .36)          # where each one ends
    m.place(kit, [(x, 0, 0) for x in xs[far > .35]], vary=.09)
    short = (far > -.2) & (far <= .35)
    for x, end in zip(xs[short], far[short]):
        half_tile(m, (x, -.27, rise(-.27)), (x, end, rise(end)), .09, TILE, seg=5, stop=.05, free=True)          # the row on the corner leaves their mortar open to the roof
    if corners[1]:
        for y0, y1 in ((-.29, .04), (-.02, .36)):
            half_tile(m, (long - y0, y0, rise(y0) + .07), (long - y1, y1, rise(y1) + .075), .1, TILE, seg=6, stop=.05)
        bed = lambda y, side, up_: (long - y + side * .058, y + side * .058, rise(y) + up_)          # and the mortar they lie in, one over the other
        m.quads("cement", [[bed(*p, -.05), bed(*q, -.05), bed(*q, .075), bed(*p, .075)] for p, q in (((-.24, 1), (.36, 1)), ((.36, -1), (-.24, -1)), ((-.24, -1), (-.24, 1)))], tint="#8d7a68")
        t = np.linspace(-.12, np.pi + .12, 7)          # mortar in the upper end, which one sees from the roof
        out = .0855 * math.sqrt(.5) * np.cos(t)
        m.put("cement", np.stack([long - .357 + out, .357 + out, rise(.36) + .075 + .0705 * np.sin(t)], -1), [(0, k + 1, k) for k in range(1, 6)], tint="#8d7a68")


# the walls themselves ---------------------------------------------------------------------------------------------------

def walls(m):
    """Every wall the street sees, but the one with the door."""
    five, upper = [12.985 * (k + .5) / 5 for k in range(5)], lambda w=1.05, **how: Arch(w, _sash(m), **how)
    low = [(x, SILL, Tall(1.3, hall(.17 * k))) for k, x in enumerate(five)]          # one long counter seen through five windows
    side(m, RIGHT, low + [(x, FLOOR, upper()) for x in five], [12.985 * k / 5 for k in range(6)], five)
    for wall in (EAST, NORTH):
        things = [(HALF, SILL, Tall(.72, hall())), (HALF, FLOOR, upper(.92))]
        side(m, wall, things, [0, 2 * HALF], [HALF], .46, False)
    for wall in (LEFT, LAST):
        long = math.dist(*wall)
        side(m, wall, [(long / 2, SILL, Tall(1.1, hall())), (long / 2, FLOOR, upper())], [0, long], [long / 2])
    strings(m)


def side(m, wall, things, mids, arches, half=.525, tiles=True, fields=None):
    """One wall: its stripes and openings, diamonds about mids, and what the rain has done to it. fields are stretches (x0, x1, mids) of diamonds where they don't run all along."""
    long = math.dist(*wall)
    with m.along(*wall):
        striped(m, long, WALL, things)
        for x0, x1, centres in fields or ((0, long, mids),):
            diamonds(m, x0, x1, centres, [(x, half + .3) for x in arches])
        frieze(m, long)
        box(m, "stucco", (0, -.02, FLAT), (long, 0, BELT + .02), bevel=0, hide="t", tint=CREAM_STONE)
        band(m, "streaks", 0, long, CORNICE - .02, .5, .35), band(m, "streaks", 0, long, BELT, .5, .3, y=-.022), band(m, "streaks", 0, long, TOP, .6, .3)
    if tiles:
        crown(m, *wall, (wall in (RIGHT, LEFT), wall in (FRONT, LAST)))


def _sash(m):
    room, part = m.pick(ABOVE)
    return sashes(1, OCHRE, WOOD, room, part, tone=(.7, .95), split=.48, wide=.085)


def strings(m):
    """The mouldings along the street and round the turret: plinth, belt, sills, and the ledge under the frieze."""
    look = dict(joint=0, tint=CREAM_STONE, stuff="stucco", ends=True)
    moulding(m, STREET, [(0, 0), (.35, 0), (.35, .3), (1, .45, "round"), (1, .8), (.3, 1), (0, 1)], BELT, .1, .07, **look)
    moulding(m, STREET, [(0, 0), (.4, .1), (.5, .4, "hollow"), (1, .5), (1, .88), (.9, 1), (0, 1)], FLOOR - .1075, .1075, .09, **look)
    moulding(m, STREET, [(0, 0), (.3, 0), (.3, .5), (.6, .62, "round"), (1, .7), (1, .94), (.92, 1), (0, 1)], TOP, .2, .1, **look)
    for a, b in zip(STREET, STREET[1:]):
        long = math.dist(a, b)
        if long > .5:
            with m.along(a, b):
                band(m, "splash", 0, long, .0, .5, .6, y=-.085), band(m, "streaks", 0, long, FLOOR - .1, .45, .35)


def plinth(m, path):
    """Dark red render, battered at the top, down into the ground."""
    moulding(m, path, [(0, 0), (1, 0), (1, .9), (.9, .93), (0, 1)], -.6, .6 + FOOT, .08, joint=0, stuff="smooth", tint=OXBLOOD, ends=True)
