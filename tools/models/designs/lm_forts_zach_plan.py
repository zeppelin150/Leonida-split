"""The plan of Fort Zachary, which its walls, its gate and what stands in it share: corners, heights, bricks, and the few shapes all of them are trimmed with."""
import math

import numpy as np

from shop.outline import grow, lines
from shop.solids import beam

from .lm_forts_brick import Kiln, net
from .lm_forts_cells import Room, outline

OLD = ("#8f5646", "#8f5646", "#9c6654", "#80483b", "#80483b", "#b07c68", "#5e3f37", "#a87a66")
K = Kiln("#ecdcea", paints=OLD, mortar="#cdc3b0", salt=.75, damp=.5, lumps=.42, tide=.42)
FLOOR, UPPER, LOW, ROOF, WALL = .14, 3.9, 3.95, 7.3, 1.5
CORNERS = [(34, 19), (-34, 19), (-34, -7.6), (-20, -19.3), (20, -19.3), (34, -7.6)]
SIDES = outline(CORNERS, [6.] + [6.4] * 5)
FRONT, LEFT, SLANT, SEA, RISING, GREEN = SIDES
GUNS = Room()
MOAT, CURB = 2.75, .5


def top(side, x):
    """How high the roof is at so much of a side's length from its start (0 to 1)."""
    return {id(RISING): ROOF + (LOW - ROOF) * min(1, max(0, (x - .08) / .84)), id(GREEN): LOW}.get(id(side), ROOF)


def marks(side, n):
    """Where a side is cut lengthwise, from 0 to 1: the kinks of the sloping one have to be among them."""
    return np.unique(np.concatenate([np.linspace(0, 1, n + 1), [.08, .92] if side is RISING else []]))


def string(m, x0, x1, z, out=.05):
    """Two courses of brick that stand out of a wall, the lower one less."""
    xs = np.array(lines(x0, x1, 1.6))
    down, ahead, up = (0, 0, -1), (0, -1, 0), (0, 0, 1)
    for d, low, looks in ((out / 2, z, (down, ahead)), (out, z + K.course, (down, ahead, up))):
        p = [(0, low), (-d, low), (-d, low + K.course), (0, low + K.course)]
        for a, b, n in zip(p, p[1:], looks):
            rows = np.array([np.stack([xs, np.full(len(xs), y), np.full(len(xs), h)], -1) for y, h in (a, b)])
            net(m, K, rows, n, np.stack([rows[..., 0], rows[..., 1] + rows[..., 2]], -1))
        for x, way in ((x0, -1), (x1, 1)):          # and their ends, which show where a wall steps down
            end = np.array([[(x, y, h) for y in (0, -d)] for h in (low, low + K.course)])
            net(m, K, end, (way, 0, 0), end[..., 1:])


def corner(k, back):
    """A corner of the fort moved in by so much."""
    return grow(CORNERS, -back)[k % len(CORNERS)]


def slab(m, q, z, thick, light):
    """A stone with four upright sides, its corners q (x, y) counter-clockwise, each at its own height z."""
    lift = [m.rnd(-.012, .012) for _ in range(4)]
    up, low = ([(*p, h + d + l) for p, h, l in zip(q, z, lift)] for d in (thick, -.02))
    m.quads("stone", [up, low[::-1]] + [[low[j], low[(j + 1) % 4], up[(j + 1) % 4], up[j]] for j in (0, 2, 1, 3)], tint=np.repeat([np.array([.47, .43, .37]) * light], 24, 0))


def handrail(m, points, high=.95, tint="#4a3a33"):
    """Two bars on posts along points, for a stair or a landing."""
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        for z in (high, high * .52):
            beam(m, "iron", a + (0, 0, z), b + (0, 0, z), .035, .035, bevel=0, cut=9, tint=tint)
        for f in np.linspace(0, 1, max(1, round(math.dist(a, b) / 1.5)) + 1):
            p = a + (b - a) * f
            beam(m, "iron", p - (0, 0, .05), p + (0, 0, high), .035, .035, bevel=0, cut=9, end="none", tint=tint)
