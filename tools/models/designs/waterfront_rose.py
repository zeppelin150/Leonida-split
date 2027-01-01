"""The compass in the paving of the plaza and at the end of the pier: every stone cut and laid by itself, sand in the joints, brass let in where it has to last.

North is +y. Feet have rounded the middle and polished the points; nothing stands higher than .13.
"""
import math

import numpy as np

from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import area, fill, grow
from shop.solids import lathe

LOW, BED, FIELD, POINT = -.06, .094, .106, .117          # the kerb's foot, the sand, the stones, and the star that is set a little proud of them
NAVY, CREAM, TEAL, RED, CORAL, SAND = "#2c3b55", "#dccfae", "#3f8a86", "#a63a30", "#cf7f63", "#b9a67f"


@model("cayo_compass_rose_01", dirt=.5)
def rose(m, n):
    lathe(m, "gravel", [(7.99, LOW), (7.99, BED), (0, BED)], seg=64, limit=30, tint=SAND)
    _rings(m)
    _field(m)
    _star(m)
    _letters(m)
    _hub(m)


def slab(m, stuff, outline, z=FIELD, edge=.012, gap=.006, **look):
    """One stone: its top, and round it an edge that leans out down to the sand."""
    out = np.asarray(outline, float)
    out = out if area(out) > 0 else out[::-1]
    low, top = grow(out, -gap), grow(out, -gap - edge)
    count = len(top)
    here = np.column_stack([top, np.full(count, z)])
    pts, t = fill(top)
    m.put(stuff, np.column_stack([pts, np.full(len(pts), z)]), t, np.repeat([[0, 0, 1.]], len(pts), 0), pts + m.slide(), **look)
    foot = np.column_stack([low, np.full(count, BED - .002)])
    m.quads(stuff, [[foot[k], foot[(k + 1) % count], here[(k + 1) % count], here[k]] for k in range(count)], **look)


def sector(r0, r1, a, b, steps=2):
    """Part of a ring from a to b degrees, as a chain of stones narrow enough to have hardly any hollow."""
    t = np.radians(np.linspace(a, b, steps + 1))
    return np.concatenate([np.stack([r1 * np.cos(t), r1 * np.sin(t)], -1), np.stack([r0 * np.cos(t), r0 * np.sin(t)], -1)[::-1]])


def course(m, stuff, r0, r1, count, tints, first=0., vary=.07, z=FIELD):
    """A ring of count stones between two radii."""
    step = 360 / count
    for k in range(count):
        shape = sector(r0, r1, first + k * step, first + (k + 1) * step, 64 // count)
        slab(m, stuff, shape, z + m.rnd(-.0015, .0015), tint=tints[k % len(tints)], vary=vary)


def _rings(m):
    course(m, "stone", 7.72, 7.97, 32, (NAVY,))
    course(m, "travertine", 6.9, 7.72, 32, (CREAM, "#d3c4a0", "#e0d5b8"), 5.625)
    course(m, "travertine", 5.98, 6.9, 32, ("#d8caa6", CREAM, "#cfbf9a", "#e2d8bd"))
    course(m, "stone", 5.79, 5.98, 32, (NAVY,))
    course(m, "brass", 5.7, 5.79, 32, ("gold",), vary=.03, z=FIELD + .002)
    for k in range(64):                                          # ticks of brass, a long one at each of the thirty-two winds
        a = k * 360 / 64
        if k % 2 or k % 16:
            long = .34 if k % 2 == 0 else .17
            w = .9 if k % 2 == 0 else .55
            t0, t1 = 7.72 - long, 7.68
            shape = [(r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d))) for r, d in ((t0, -w * .4), (t1, -w * .4), (t1, w * .4), (t0, w * .4))]
            slab(m, "brass", shape, FIELD + .007, .006, 0, tint="gold")


def _field(m):
    """Green stone in four rounds, darker inwards, one of them broken by a dropped anchor and mended with what there was."""
    rounds = ((4.55, 5.7, 32, "#37797a"), (3.4, 4.55, 32, "#326e6f"), (2.3, 3.4, 16, "#2d6263"), (1.0, 2.3, 16, "#285859"))
    for j, (r0, r1, count, paint) in enumerate(rounds):
        course(m, "marble", r0, r1, count, (paint, paint, "#437f7d" if j < 2 else paint), 5.6 * j, .1)


def _star(m):
    """Sixteen points, each of two stones, one in the light and one in the shade."""
    for reach, half, inner, paints, count, first, lift in ((3.5, 5.2, 1.5, (CREAM, "#a79a78"), 8, 22.5, 0), (4.5, 8.5, 1.45, ("#e2957a", "#b05f48"), 4, 45, .003), (5.5, 10.5, 1.4, ("#bd483c", "#7f2822"), 4, 0, .006)):
        for k in range(count):
            a = 90 + first + k * 360 / count
            tip, root = _at(reach, a), _at(.9, a)
            for side, paint in zip((-1, 1), paints):
                slab(m, "marble", [root, _at(inner, a + side * 180 / 8 * (2.0 if count == 4 and first == 0 else 1.6)), tip], POINT + lift, .01, .004, tint=paint, vary=.05)


def _at(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def _letters(m):
    """N in red stone, E S W and the four winds between them in the blue of the rim, each with its foot towards the middle."""
    for k, (c, high) in enumerate((("N", .98), ("NE", .42), ("E", .9), ("SE", .42), ("S", .9), ("SW", .42), ("W", .9), ("NW", .42))):
        with m.at(turn=-45 * k), m.at(0, 0, FIELD + .006, tip=-90):
            ink = "#9c2f26" if k == 0 else NAVY
            flat(m, "gloss", [(ink, moved(lay(c, "carved", high, fine=.008), 0, 6.72 - (.0 if k % 2 == 0 else .1)))], 0)
    with m.at(0, 0, FIELD + .006, tip=-90):
        flat(m, "gloss", [("#6a5a3a", moved(lay("CAYO HUESO", "carved", fit=(1.7, .2), fine=.03), 0, -7.42))], 0)


def _hub(m):
    lathe(m, "brass", [(.95, FIELD), (.94, .12), (.7, .123), (.69, .119), (.5, .119), (.49, .124), (.2, .127), (0, .128)], seg=40, limit=30, tint="gold")
    for k in range(8):
        slab(m, "gloss", [_at(.53, k * 45 + 4), _at(.66, k * 45 + 4), _at(.66, k * 45 + 41), _at(.53, k * 45 + 41)], .1215, .004, 0, tint=NAVY)
