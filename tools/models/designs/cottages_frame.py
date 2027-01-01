"""What the cottages from 02 on are put together with: porches of any outline, their floors and ceilings, and the steps at the back.
The walls, and the piers under them, are in cottages.py beside the first house; the roofs are in cottages_roofs.py."""
import math

import numpy as np

from parts import furniture, porch, props
from shop.solids import beam, floor

from .cottages import FLOOR, FRONT, LOW, flight

# How a porch is dressed unless a house says otherwise: posts, how thick and where they start, rails, brackets and how big, the two paints, piers, what
# closes the gap below.
PORCH = dict(post="chamfer", wide=.1, stand=FLOOR, rail="picket", high=.95, bracket="scroll", size=.3, white="white", bright="teal", pier=(.28, "block", "chalk"),
             skirt="lattice", skirt_tint="white", stuff="gloss", beam=.18, worn=.7)


def strew(m, *rows, z=FLOOR):
    """Loose things from parts.props in their cheap form: name, x, y, which way they look, and sometimes a paint."""
    for name, x, y, turn, *tint in rows:
        props.prop(m, name, x, y, z, turn=turn, light=True, **dict(zip(("tint",), tint)))


# porches ------------------------------------------------------------------------------------------------------

def gallery(m, spots, top, steps=(), free=(), ends=(), bare=(), **look):
    """The edge of a porch: piers, posts up to top, a beam on them, and in each bay a rail and something below the floor.
    spots run as walls do, the house on their left. steps are the bays left open for a way in, free those that only have no rail, ends the spots that lie
    against the house and need no post, bare those where the floor stops short of the post, whose piers have to come up to it."""
    how = {**PORCH, **look}
    for k, (x, y) in enumerate(spots):
        if k not in ends:
            porch.pier(m, x, y, LOW, FLOOR if k in bare else min(FLOOR - .17, how["stand"]), *how["pier"])
            porch.column(m, x, y, how["stand"], top, how["post"], how["wide"], how["white"])
    for k, (a, b) in enumerate(zip(spots, spots[1:])):
        beam(m, how["stuff"], (*a, top + how["beam"] / 2), (*b, top + how["beam"] / 2), .11, how["beam"], tint=how["white"])
        below(m, a, b, how, k in steps, k in free)
        for p, q, post in ((a, b, k), (b, a, k + 1)):
            if how["bracket"] and post not in ends:
                way = np.subtract(q, p) / math.dist(p, q)
                porch.bracket(m, *(np.array(p) + way * how["wide"] / 2), top, way, how["size"], how["bracket"], how["bright"])


def below(m, a, b, how, steps, free):
    """One bay of a porch from the floor down, and the rail on it."""
    way = np.subtract(b, a) / math.dist(a, b) * how["wide"] / 2
    if not steps and not free:
        RAILS.get(how["rail"], porch.rail)(m, (*(a + way), FLOOR), (*(b - way), FLOOR), how["rail"], how["high"], how["white"], top=how["bright"])
        furniture.chipped(m, (*a, FLOOR + how["high"]), (*b, FLOOR + how["high"]), (way[1], -way[0], 0), .07, .0015, how["worn"])
    if not steps and how["skirt"]:
        SKIRTS.get(how["skirt"], porch.skirt)(m, a, b, -.2, FLOOR - .17, how["skirt"], how["skirt_tint"], age=.8)


def notched(m, a, b, style, high, tint, top=None):
    """Flat boards with notches sawn out of their edges: a third of the work of a turned rail, and what most people could afford."""
    a, b, up = np.asarray(a, float), np.asarray(b, float), np.array([0, 0, 1.])
    for lift, wide, thick in ((high - .018, .09, .036), (high - .066, .04, .06), (.13, .045, .06)):
        beam(m, "gloss", a + up * lift, b + up * lift, wide, thick, bevel=.005, tint=top or tint, vary=.03)
    n, tall, w, shape = max(1, round(math.dist(a, b) / .225)), high - .256, .062, np.array(SAWN[style])
    with m.along(a, b, a[2] + .16):
        for k in range(n):
            rows = [[(math.dist(a, b) * (k + .5) / n + side * w * u, y, tall * v) for u, v in shape] for side, y in ((-1, -.01), (1, -.01), (1, .01), (-1, .01))]
            m.quads("gloss", [[p[j], q[j], q[j + 1], p[j + 1]] for p, q in zip(rows, rows[1:] + rows[:1]) for j in range(len(shape) - 1)], tint=tint, vary=.03)


def slatted(m, a, b, z0, z1, style, tint, age):
    """Upright slats with the dark showing between them, one of them gone here and there."""
    with m.along(a, b):
        n = round(math.dist(a, b) / .125)
        for k in range(n):
            if not m.chance(.06 * age):
                x = math.dist(a, b) * (k + .5) / n
                beam(m, "paint", (x, 0, z0 + m.rnd(-.03, .01)), (x, 0, z1), .085, .018, up=(0, -1, 0), bevel=0, end="none", tint=tint, vary=.06)
        beam(m, "paint", (0, -.016, z1 - .05), (math.dist(a, b), -.016, z1 - .05), .09, .02, up=(0, -1, 0), bevel=.003, tint=tint)


def trellis(m, a, b, z0, z1, style, tint, age):
    """Lattice with wider gaps than the usual one, for a porch that has a lot of it."""
    with m.along(a, b):
        porch.lattice(m, 0, z0, math.dist(a, b), z1, tint=tint, gap=.19, wide=.045, frame=True)


SAWN = dict(notched=[(1, 0), (1, .2), (.42, .35), (1, .5), (.42, .65), (1, .8), (1, 1)],          # half a board's outline: how wide, how high
            vase=[(.92, 0), (.5, .15), (1.08, .42), (.42, .82), (.95, 1)])
RAILS, SKIRTS = dict(notched=notched, vase=notched), dict(slats=slatted, trellis=trellis)


def boards(m, x0, x1, y1, gap=None, y0=FRONT, **look):
    """A porch floor from x0 to x1 and y0 to y1. gap is cut out of its edge for the steps: from, to, and the y where they start."""
    if not gap:
        return porch.deck(m, x0, y0, x1, y1, FLOOR, **look)
    a, b, y = gap
    return porch.deck(m, x0, y0, a, y1, FLOOR, **look), porch.deck(m, b, y0, x1, y1, FLOOR, **look), porch.deck(m, a, y0, b, y, FLOOR, **look)


def ceiling(m, x0, y0, x1, y1, z, tint="haint", gap=.62):
    """Boards over a porch with a batten on every joint, in the blue that keeps the wasps away."""
    floor(m, "paint", [(x1, y1), (x0, y1), (x0, y0), (x1, y0)], z, flip=True, tint=tint)
    for x in np.arange(x0 + gap / 2, x1, gap):
        beam(m, "paint", (x, y0, z - .006), (x, y1, z - .006), .05, .012, bevel=0, end="none", hide="t", tint=tint, vary=.05)


def stoop(m, x, y, out=(0, -1), wide=1.1, deep=.85, post="grey", side=0, rise=.86):
    """The landing at a back door and its steps. x, y is the middle of the door's foot and out the way off the wall. side sends the steps along
    the wall, where there is no room to come straight out: 1 to your right as you leave, -1 to your left."""
    turn = math.degrees(math.atan2(-out[0], out[1]))
    with m.at(x, y, 0, turn=turn):
        porch.deck(m, -wide / 2, 0, wide / 2, deep, FLOOR, run="x", age=.8)
        spot = dict(x=side * wide / 2, y=deep / 2, turn=-90 * side) if side else dict(x=0, y=deep)
        flight(m, (deep if side else wide) - .06, rise=rise, **spot)
        for s in (-1, 1):
            porch.column(m, s * (wide / 2 - .1), deep - .07, LOW, FLOOR - .17, "square", .1, tint=post)


def ramp(m, x0, x1, y0, y1, tint=None):
    """Boards from the porch's floor at y0 down to the ground at y1, for a hand truck. 140 triangles."""
    a, b = np.array([0, y0, FLOOR]), np.array([0, y1, -.02])
    way = (b - a) / math.dist(a, b)
    up = np.array([0, -way[2], way[1]])
    for x in (x0 + .05, x1 - .05):
        beam(m, "dock", a + (x, 0, 0) - up * .1, b + (x, 0, 0) - up * .1, .05, .14, up=up, bevel=0, end="none", tint=tint)
    for t in np.arange(.07, math.dist(a, b), .145):
        c = a + way * t - up * .018
        beam(m, "dock", c + (x0, 0, 0), c + (x1, 0, 0), .139, .035, up=up, bevel=0, tint=tint, vary=.08)


def fence(m, points, high=.92, tint="white", gap=.14):
    """Pickets nailed to two rails from point to point, one missing here and there. 120 triangles a metre."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        with m.along(a, b):
            for z in (.25, .68):
                beam(m, "paint", (0, 0, z), (long, 0, z), .07, .03, up=(0, -1, 0), bevel=0, cut=3., tint=tint)
            for x in np.linspace(.06, long - .06, max(2, round(long / 1.8) + 1)):
                beam(m, "paint", (x, .05, LOW), (x, .05, high - .04), .08, .08, up=(0, -1, 0), bevel=0, cut=3., tint=tint)
            for x in np.arange(gap / 2, long, gap):
                if m.chance(.95):
                    w, z, top = .036, m.rnd(.04, .08), high + m.rnd(-.02, .02)
                    face = np.array([(-w, z), (w, z), (w, top - .05), (0, top), (-w, top - .05)]) + (x, 0)
                    front, rear = (np.stack([face[:, 0], np.full(5, y), face[:, 1]], -1) for y in (-.034, -.016))
                    m.put("paint", front, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], uv=front[:, [2, 0]], tint=tint, vary=.06)
                    m.put("paint", rear[::-1], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], uv=rear[::-1, [2, 0]], tint=tint, vary=.06)
                    m.quads("paint", [[rear[k], rear[(k + 1) % 5], front[(k + 1) % 5], front[k]] for k in range(1, 5)], tint=tint)
