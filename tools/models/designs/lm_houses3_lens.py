"""A lens of ground glass in a brass cage, as lighthouses had them: a drum of plain glass round the flame, prisms in rings above and below it. A large one
burns in the Cayo Hueso light; the old small one stands on the keeper's porch and is polished there."""
import math

import numpy as np

from shop.solids import lathe, rod, tube

SEA, BRASS = "#c9dccb", "#b98a3c"


def lens(m, r=.42, h=1.1, seg=14, ribs=7, lit=True, rings=(5, 7)):
    """Standing on 0, its widest part r from the middle. rings: how many prisms below the drum and above it. 900 triangles with 14 sides, 1,700 with 24."""
    low, high = h * .24, h * .62
    lathe(m, "brass", [(0, 0), (r * .95, 0), (r * .98, .03), (0, .035)], seg=seg, limit=40, tint=BRASS)
    _prisms(m, np.linspace(.04, low, rings[0] + 1), lambda t: r * (.8 + .18 * t), seg, 1)
    lathe(m, "glass", [(r, low), (r * 1.05, (low + high) / 2), (r, high)], seg=seg, limit=80, tint=SEA, fade=.42)
    _prisms(m, np.linspace(high, h * .96, rings[1] + 1), lambda t: r * math.cos(t * 1.18), seg, -1)
    for z, q in ((low, 1.), (high, 1.)):
        lathe(m, "brass", [(r * q + .004, z - .012), (r * q + .03, z - .012), (r * q + .03, z + .012), (r * q + .004, z + .012), (r * q + .004, z - .012)], seg=seg, limit=40, tint=BRASS)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        line = [(r * .86, .03), (r * 1.06, low), (r * 1.075, (low + high) / 2), (r * 1.06, high)] + [(r * (math.cos(t * 1.18) + .09), high + (h * .97 - high) * t) for t in (.25, .5, .75, 1.)]
        tube(m, "brass", [(u * math.cos(a), u * math.sin(a), z) for u, z in line], .009 + r * .008, 4, end="none", tint=BRASS)
    lathe(m, "brass", [(0, h * .95), (r * .48, h * .95), (r * .46, h), (.05, h * 1.03), (0, h * 1.06)], seg=seg, limit=50, tint=BRASS)
    if lit:
        rod(m, "brass", (0, 0, 0), (0, 0, h * .36), .03, 7, tint=BRASS)
        lathe(m, "lamp", [(0, h * .36), (.05, h * .38), (.06, h * .45), (.02, h * .54), (0, h * .55)], seg=8, limit=80)


def _prisms(m, stops, wide, seg, way):
    """Rings of glass with a sharp outer edge, each a step wider or narrower than its neighbour: what makes the thing look like a beehive."""
    n = len(stops) - 1
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        r, gap = wide((k + .5) / n), (b - a) * .1
        edge = a + gap if way < 0 else b - gap
        lathe(m, "glass", [(r * .9, a + gap), (r * 1.07, edge), (r * .9, b - gap)] if way < 0 else [(r * .9, a + gap), (r * 1.07, edge), (r * .9, b)], seg=seg, limit=20, tint=SEA, fade=.55)
