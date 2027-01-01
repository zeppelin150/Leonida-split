"""What the three houses of a row share: frames, walls, the pavement that runs through under all of them, and the walls between them that rise through the roofs.

A house is a SimpleNamespace that rows.py makes of its look and its place: mid and half (its middle, and half its width), way (1 if its end at +x is open, -1 if the
one at -x is, 0 between two others). It is drawn about its own middle, its front to +y. Heights and lines are the stand-in's (kit_sol_town.island_unit): a pavement
at .1, the shop's wall 2.4 m behind the front, rooms above from 3.9. Each front stands a few centimetres before or behind the next, as houses do that were built
by different people.

In a front's frame x = 0 is the middle of the house, and left is left as one stands in the street. Behind it x is the world's, on a flank it is the world's y.
"""
import math
from types import SimpleNamespace

import numpy as np

from parts import walls
from parts.arcades import boarded, worn
from parts.mouldings import moulding
from parts.rooms import cell, pane, seen, slice_of
from parts.stone import quoins
from parts.wear import patches, stain
from shop.solids import beam, box, floor, panel, plate, sweep

from .rows_wear import band, dry, fallen, plastered, sided

BACK, WALL, FRONT, DEEP = -7., 4.6, 6.95, .42          # the back wall; the shop's wall; the face to the street, more or less; how thick that is
WALK, CEILING, DECK, LOW = .1, 3.64, 3.9, -.5          # the pavement; what hangs over it; the floor of the rooms; the foot of the footing
CROSS = .24                                             # how thick the crossings over the walk are, on each side of the line between two houses
JOINT, RISE, KERB = .13, .34, .26                      # half the thickness of a wall between two houses; how far it stands over their roofs; a kerb stone


# frames -------------------------------------------------------------------------------------------------------------

def joined(h, more=""):
    """The letters that leave out a box's ends where they stand against the houses beside this one, for a box drawn in the street's frame."""
    return more + {1: "r", 0: "lr", -1: "l"}[h.way]


def rounding(h, back=.34):
    """The way of a moulding along the front in the street's frame, for ends=True. At the end of a row it goes on a little round the corner, where a plain run
    would stand open."""
    line = [(-h.half, 0), (h.half, 0)]
    return [(-h.half, back), *line] if h.way > 0 else [*line, (h.half, back)] if h.way < 0 else (-h.half, h.half)


def street(m, y=FRONT):
    """Something that faces the street at y."""
    return m.along((0, y), (-1, y))


def rear(m, y=BACK):
    return m.along((0, y), (1, y))


def flank(m, x, way):
    """A wall at x that looks to +x (way 1) or -x. In it x is the world's y, or minus that if it looks the other way."""
    return m.along((x, 0), (x, way))


def inward(h):
    """The ends of something across the back of this house (see box) that the houses beside it cover."""
    return ("" if h.way < 0 else "l") + ("" if h.way > 0 else "r")


def outward(h):
    """The end of such a thing that stands over an open end, whose own wall covers it."""
    return {-1: "l", 1: "r"}.get(h.way, "")


def sheet(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


# walls ----------------------------------------------------------------------------------------------------------------

def skin(m, h, shape, holes=(), tint=None, kind=None, age=None, ends=True):
    """A stretch of wall in one of the finishes that a house may have. ends=False says that it goes on above, in a gable."""
    kind = kind or h.skin
    SKINS.get(kind, plastered if ends else dry)(m, shape, holes, tint or h.body, kind, h.age if age is None else age)


def tiled(m, shape, holes, tint, kind, age):
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    panel(m, kind, shape, holes, cut=1.2, tint=tint), patches(m, "chips", x0, x1, z0, z1, age * .4, holes=holes)


SKINS = dict(tiles=tiled, azulejo=tiled, checker=tiled, boards=sided,
             battens=lambda m, shape, holes, tint, kind, age: walls.planks(m, shape, holes, tint, .36, batten=.05, age=age, cut=2.4))


def opened(m, h, shape, things=(), **how):
    """A wall with things in it: (x, z, unit), where a unit has a hole and knows how to draw itself, as a Window does."""
    skin(m, h, shape, [u.hole(x, z) for x, z, u in things], **how)
    units(m, things)


def units(m, things):
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m)


class Bared:
    """A place where the render has come away and shows what the wall is made of. Set into a wall like a window; those that stand on the ground are open below."""

    def __init__(self, w=1.6, h=.9, tint="cream", behind="oldbrick", low=False, tone=None, deep=.03):
        self.w, self.h, self.tint, self.behind, self.low, self.tone, self.deep = w, h, tint, behind, low, tone, deep

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def line(self, m):
        """Where the render still holds: a ragged line, left to right over the top, or all the way round."""
        n, half = 21, self.w / 2 - .02
        rough = np.convolve(m.dice.random(n + 2), (.3, .4, .3), "valid")
        r = np.clip(1.02 - .42 * rough, .55, 1)
        a = np.linspace(math.pi, 0, n) if self.low else np.linspace(0, 2 * math.pi, n, endpoint=False)
        square = lambda v: np.sign(v) * abs(v) ** .62          # nearer to a box than to an egg
        if self.low:
            return np.stack([half * square(np.cos(a)) * r, (self.h - .03) * square(np.sin(a)) * r * (a > 0) * (a < math.pi)], -1)
        return np.stack([half * square(np.cos(a)) * r, self.h / 2 + (self.h / 2 - .02) * square(np.sin(a)) * r], -1)

    def draw(self, m):
        half, line, y = self.w / 2, self.line(m), self.deep
        frame = [(half, 0), (half, self.h), (-half, self.h), (-half, 0)]
        panel(m, self.behind, sheet(-half, half, 0, self.h), y=y, cut=.6, tint=self.tone)
        if self.low:
            plate(m, "stucco", [*line, *frame], y, back=False, edge="cement", tint=self.tint)
        else:
            plate(m, "stucco", [frame[3], *frame[:3]], y, [line], back=False, edge="cement", tint=self.tint)
        band(m, "streaks", -half * .8, half * .8, self.h * .85, self.h * .7, .5, y)


def part(room, w, h):
    """The part of a wide room's picture that an opening w by h shows without squeezing it. room: (name, where its middle lies, 0 at the left end of the picture
    and 1 at the right), so that the windows and the door of one shop show one room. Two more numbers look closer: which share of the picture's height is seen,
    and where the middle of that lies."""
    (name, middle), (near, up) = room[:2], room[2:] or (1., .5)
    share = min(1., near * w / h / 2)
    a, low = min(max(middle - share / 2, 0.), 1 - share), min(max(up - near / 2, 0.), 1 - near)
    u0, v0, u1, v1 = slice_of(cell(SimpleNamespace(pick=lambda names: names[0]), name), a, a + share)
    return u0, v0 + (v1 - v0) * low, u1, v0 + (v1 - v0) * (low + near)


def sight(m, room, w, h):
    """What an opening shows of a room: anything, where the room has only a name, or the part that it asks for."""
    return seen(m, room, w) if isinstance(room, str) else part(room, w, h)


def den(room="bar", deep=1.3, tint="tan", more=.3):
    """What is seen through a door that stands open, as the door's extra: a floor, three walls, and the room's picture at the back. 16 triangles."""
    def draw(m, u):
        half, y0, y1, h = u.w / 2 + more, u.deep + .02, u.deep + deep, u.h + .05
        a, b, c, d = (-half, y0), (half, y0), (half, y1), (-half, y1)
        m.quads("smooth", [[(*a, 0), (*d, 0), (*d, h), (*a, h)], [(*c, 0), (*b, 0), (*b, h), (*c, h)], [(*a, h), (*d, h), (*c, h), (*b, h)]], tint=tint)
        m.quads("terracotta", [[(*a, .004), (*b, .004), (*c, .004), (*d, .004)]])
        m.quads("smooth", [[(x1, y0, 0), (x0, y0, 0), (x0, y0, h), (x1, y0, h)] for x0, x1 in ((-half, -u.w / 2), (u.w / 2, half))]
                + [[(u.w / 2, y0, u.h), (-u.w / 2, y0, u.h), (-u.w / 2, y0, h), (u.w / 2, y0, h)]], tint=tint)
        pane(m, sight(m, room, 2 * half, h), -half, 0, half, h, (-half, 0, half, h), y1, .8)
    return draw


def corners(m, h, z0, z1, wide=.34, out=.035, tint=None, stuff="stucco"):
    """Flat bands of render up both edges of a front, in its frame."""
    for s in (-1, 1):
        x0, x1 = sorted((s * h.half, s * (h.half - wide)))
        box(m, stuff, (x0, -out, z0), (x1, 0, z1), bevel=.01, cut=1.4, hide="ftb", tint=tint or h.trim)


def cornerstones(m, h, z0, z1, **how):
    """Long and short stones up both edges of a front, in its frame."""
    for s in (-1, 1):
        quoins(m, s * h.half, z0, z1, -s, plain=True, tint=h.trim, **{**dict(long=.7, short=.44, high=.42, out=.045), **how})


def string(m, h, z=DECK - .1, high=.2, out=.07, kind="string", tint=None, x0=None, x1=None):
    """A moulding across a front, and what the rain draws below it."""
    a, b = -h.half if x0 is None else x0, h.half if x1 is None else x1
    moulding(m, (a, b), kind, z, high, out, tint=tint or h.trim, joint=0, steps=1)
    band(m, "streaks", a, b, z, .8, h.age * .9)


# underfoot --------------------------------------------------------------------------------------------------------------

def pavement(m, houses, kerb="stone"):
    """One pavement under all three, with kerb stones along its open sides; each house has paved its own piece as it liked."""
    half = houses[-1].x1
    path = [(half, WALL), (half, 7.), (-half, 7.), (-half, WALL)]
    moulding(m, path, [(1, 0), (1, .95), (0, 1), (-KERB / .03, 1)], LOW, WALK - LOW, .03, tint=kerb, joint=1.1, vary=.05)
    for h in houses:
        x0, x1, y1 = h.x0 + KERB * (h.way < 0), h.x1 - KERB * (h.way > 0), 7. - KERB
        if h.paving == "dock":
            boarded(m, x0, WALL, x1, y1, WALK - .001, h.pavetint, .16, "dock", "y", up=True)
        else:
            floor(m, h.paving, [(x1, WALL), (x1, y1), (x0, y1), (x0, WALL)], WALK - .001, cut=.9, tint=h.pavetint)
        with m.at((x0 + x1) / 2):
            worn(m, (x1 - x0) / 2, WALL, y1, WALK, h.age)
        if h.way < 1:          # a strip of stone where one man's paving ends and the next one's begins
            box(m, "stone", (h.x1 - .05, WALL, WALK - .03), (h.x1 + .05, y1, WALK + .004), bevel=.003, cut=1.2, hide="bk", tint="grey")


def footing(m, h):
    """What shows of the foot of the house behind the pavement, where the land falls away."""
    out = .02          # it stands out by so much, and the two strips meet at the corner
    runs = [((-h.half - out * (h.way < 0), BACK), (h.half + out * (h.way > 0), BACK))]
    if h.way:
        ends = (h.half, BACK - out), (h.half, WALL)
        runs.append(ends if h.way > 0 else tuple((-x, y) for x, y in ends[::-1]))
    for a, b in runs:
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, h.foot, sheet(0, long, LOW, 0), y=-out, cut=1.6, tint=h.foottone)
            m.quads(h.foot, [[(0, -out, 0), (long, -out, 0), (long, 0, 0), (0, 0, 0)]], tint=h.foottone)


# the walls between the houses, and the ends of the row ----------------------------------------------------------------------

def height(line, y, side):
    """How high a line of (y, z) is at y, just behind it (side -1) or just before it (1)."""
    for (y0, z0), (y1, z1) in zip(line, line[1:]):
        if y0 - 1e-9 <= y + side * 1e-4 <= y1 + 1e-9 and y1 - y0 > 1e-6:
            return z0 + (z1 - z0) * (y - y0) / (y1 - y0)
    return line[0][1] if y <= line[0][0] else line[-1][1]


def stops(lines):
    """Every y where one of the lines bends or two of them cross."""
    ys = sorted({round(float(y), 4) for line in lines for y, _ in line})
    out = set(ys)
    for a, b in zip(ys, ys[1:]):
        p, q = ([height(line, y, s) for line in lines] for y, s in ((a, 1), (b, -1)))
        if len(lines) == 2 and (p[0] - p[1]) * (q[0] - q[1]) < 0:
            out.add(a + (b - a) * (p[0] - p[1]) / (p[0] - p[1] - q[0] + q[1]))
    return sorted(out)


def runs(lines, rise=RISE):
    """Pieces of the wall over one or two roofs, from back to front: (y0, y1, its top at y0, its top at y1)."""
    ys = stops(lines)
    return [(a, b, max(height(v, a, 1) for v in lines) + rise, max(height(v, b, -1) for v in lines) + rise) for a, b in zip(ys, ys[1:])]


def party(m, x, left, right, rise=RISE):
    """The wall at x between two houses, left and right as one sees them from the street. Each sees it over its own roof in its neighbour's paint."""
    reach = reaching(left, right)
    top = [(a, min(b, reach), p, q) for a, b, p, q in runs([left.line, right.line], rise) if a < reach - .01]
    for h, other, way in ((left, right, 1), (right, left, -1)):
        with flank(m, x + way * JOINT, way):
            _over(m, h, other, top, way)
    edge = [p for a, b, p0, p1 in top for p in ((a, p0), (b, p1))]
    coping(m, x, edge, m.pick((left.trim, right.trim)))
    tall, low = max((left, right), key=lambda h: h.line[-1][1]), min(DECK - .34 * ("giant" in (left.arcade, right.arcade)), left.line[-1][1] - .25, right.line[-1][1] - .25)
    across = lambda y, a, b: [(x + JOINT, y, a), (x - JOINT, y, a), (x - JOINT, y, b), (x + JOINT, y, b)]          # two fronts never quite meet, nor do two backs
    sloping = abs(edge[-1][1] - edge[-2][1]) > .02 * (edge[-1][0] - edge[-2][0])
    m.quads("stucco", [across(reach, low, edge[-1][1] - (0 if sloping else .083))], tint=tall.body)          # up to the end of the coping
    proud = .045 if {"boards", "battens"} & {left.upskin, right.upskin} else .012          # before the ends of the boards
    box(m, "stucco", (x - JOINT - .004, BACK - proud, 0), (x + JOINT + .004, BACK + .03, edge[0][1]), bevel=0, cut=2., hide="ftb", tint=left.body)
    box(m, "stucco", (x - .1, WALL - .03, WALK), (x + .1, WALL + .03, DECK + .4), bevel=.008, cut=1.3, hide="ktb", tint=left.trim)


def reaching(left, right):
    """How far towards the street the wall between two houses goes: as far as the one that stands back."""
    return min(left.face, right.face) - .02


def last(m, h, rise=RISE):
    """The same at an open end of the row: its inner face, and the coping. endwall draws the outer one."""
    x, line = h.way * h.half, [(min(y, h.face - h.corner - .004), z) for y, z in h.line if y <= h.back + 1e-6]
    top = runs([line], rise)
    with flank(m, x - h.way * JOINT, -h.way):
        _over(m, h, h, top, -h.way)
    edge = [p for a, b, p0, p1 in top for p in ((a, p0), (b, p1))]
    coping(m, x, edge, h.trim)
    a, b = sorted((x, x - h.way * JOINT))
    y = BACK - .012          # just before the wall that it goes on from
    far, low, high = edge[-1][0], line[-1][1] - .25, edge[-1][1]          # and the end towards the street, seen where the roof comes down to the front
    foot, head = line[0][1] - .25, edge[0][1] - .083
    m.quads("stucco", [[(a, y, foot), (b, y, foot), (b, y, head), (a, y, head)], [(a, y, foot), (a, BACK, foot), (b, BACK, foot), (b, y, foot)],
                       *([(v, y, foot), (v, BACK, foot), (v, BACK, head), (v, y, head)][::way] for v, way in ((x, h.way), (x - h.way * JOINT, -h.way))),
                       [(b, far, low), (a, far, low), (a, far, high), (b, far, high)]], tint=h.body)


def _over(m, h, other, top, way):
    """One face of such a wall, from a little under this house's roof to its top, in the frame of the side it looks to."""
    m.under = other.under
    for a, b, p, q in top:
        low = _lowest(m, h, other, a, b, way)
        if max(p - low[0], q - low[1]) < .03:
            continue
        shape = [(a, low[0]), (b, low[1]), (b, max(q, low[1] + .01)), (a, max(p, low[0] + .01))]
        panel(m, "stucco", shape if way > 0 else [(-y, z) for y, z in shape[::-1]], cut=1.3, tint=other.body)
        x0, x1 = sorted((way * a, way * b))
        if min(p - low[0], q - low[1]) > .9:          # a wall that has looked over its neighbour's roof for a hundred years
            fallen(m, x0, x1, max(low), min(p, q), .25 + .5 * other.age)
        if abs(p - q) < .2:
            band(m, "streaks", x0, x1, min(p, q) - .02, min(1.2, min(p, q) - max(low)), .5 + .3 * other.age)


def _lowest(m, h, other, a, b, way):
    """Where such a face begins at both its ends. Beside a roof over the walk it goes down to where the arches end, in a portico as far as its neighbour's beam,
    and is closed there."""
    low = [height(h.line, y, s) - .14 for y, s in ((a, 1), (b, -1))]
    if a > h.back - .01:
        low = [min(z, DECK - (.34 if h.arcade == "giant" else .05)) for z in low]
        (x0, z0), (x1, z1) = sorted(((way * a, low[0]), (way * b, low[1])))
        m.quads("stucco", [[(x0, JOINT, z0), (x1, JOINT, z1), (x1, 0, z1), (x0, 0, z0)]], tint=other.body)
    return low


def coping(m, x, edge, tint="white", wide=.14, half=JOINT + .05):
    """Coping stones along the top of a party wall, edge as (y, z) from back to front."""
    ring = [(-wide * .6, -half), (wide * .2, -half), (wide * .4, .04 - half), (wide * .4, half - .04), (wide * .2, half), (-wide * .6, half)]
    with flank(m, x, 1):
        sweep(m, "stone", ring, [(y, 0, z) for y, z in edge[::-1]], up=(0, -1, 0), limit=50, cut=1.6, tint=tint, vary=.03)


def _dressed(m, h):
    """Boards where the siding of an end meets that of the front and the back, and a moulding where the floor of the rooms is."""
    for y in (h.rearface, h.back) if h.upskin in ("boards", "battens") else ():
        x = h.way * y
        foot = DECK - .3 * (y == h.back and h.upper == "pent")          # over a pent roof the boards of the front begin lower
        box(m, "gloss", (x - .1, -.045, foot), (x + .1, .094, height(h.ending, y, 1 if y < 0 else -1)), bevel=.008, cut=2.5, hide="t", tint=h.trim)          # not in the plane of the first rafter
    for a, b in h.belt:
        moulding(m, sorted((h.way * a, h.way * min(b, h.back, h.face - h.corner))), "string", DECK - .1, .17, .05, tint=h.trim, joint=0, steps=1, ends=True)


def endwall(m, h, low=(), high=()):
    """An open end of the row: the ground floor back to the shop's wall, the rooms over it, and as much more as hides the edge of the roof. low and high are
    the openings as (y, z, unit) in world y."""
    turned = lambda things: [(h.way * y, z, u) for y, z, u in things]
    for _, _, u in high:
        u.plain = True          # as at the back: up there square edges do
    foot = h.rearface if h.behindkind == "yard" else BACK          # a yard has its own low wall here
    with flank(m, h.way * h.half, h.way):
        if foot > BACK:
            ground(m, h, *sorted((h.way * BACK, h.way * foot)), top=h.behind[0] + RISE)
        ground(m, h, *sorted((h.way * foot, h.way * WALL)), turned(low))
        _upstairs(m, h, foot, turned(high)), _dressed(m, h)


def _upstairs(m, h, foot, things):
    """The wall of the rooms at an open end, as high as the roof or the parapet over it."""
    line = [(y, z) for y, z in h.ending if foot <= y <= h.back + 1e-6]
    holes = [u.hole(x, z) for x, z, u in things]
    for a, b, p, q in runs([line], RISE if h.parapet else 0.):
        b = min(b, h.face - h.corner)
        shape = [(a, DECK), (b, DECK), (b, q), (a, p)]
        skin(m, h, shape if h.way > 0 else [(-y, z) for y, z in shape[::-1]], holes, kind=h.upskin)
    units(m, things)


def ground(m, h, x0, x1, things=(), top=DECK, tint=None, ends=True):
    """A wall of the ground floor, its foot painted in another colour up to h.dado if the house has one. ends=False: under an arcade, where no rain gets at it."""
    holes = [u.hole(x, z) for x, z, u in things]
    if h.dado:
        skin(m, h, sheet(x0, x1, 0, h.dado), holes, h.low, h.lowskin, min(1., h.age * 1.3))
        for a, b in walls.free(x0, x1, [(q[0], q[2]) for q in holes if q[1] < h.dado < q[3]]):
            beam(m, "stucco", (a, -.008, h.dado), (b, -.008, h.dado), .05, .03, up=(0, -1, 0), bevel=.01, hide="b", end="none", cut=2., tint=h.trim)
            _stopped(m, a, b, h.dado, h.trim)
    skin(m, h, sheet(x0, x1, h.dado, top), holes, tint or h.body, "stucco" if h.skin in ("boards", "battens") else h.skin, ends=ends)
    units(m, things)


def _stopped(m, a, b, z, tint):
    """The two ends of the rail over a painted foot. One sees them at the corners of the row."""
    ring = ((0, -.025), (-.013, -.025), (-.023, -.015), (-.023, .015), (-.013, .025), (0, .025))
    for x, way in ((a, 1), (b, -1)):
        m.put("stucco", [(x, y, z + up) for y, up in ring], [(0, k, k + 1)[::way] for k in range(1, 5)], tint=tint)


def marks(m, spots, strength=.6):
    """Single dark runs on a wall: (x, z, width, length)."""
    for x, z, w, high in spots:
        stain(m, m.pick(("drip", "drip", "soot", "moss")), x, z, w, high, strength)
