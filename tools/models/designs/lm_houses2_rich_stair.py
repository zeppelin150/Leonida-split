"""The iron stair behind the Millionaire's House. It climbed out of the engine room of his third steamer; when she was broken up he had it set against the
back wall, so that the maids needn't come through the hall."""
import math

import numpy as np

from shop.solids import beam, box, lathe, rod, tube

from .lm_houses2_rich_things import GOLD

REACH, OFF, STEPS, TURN = .72, .8, 22, 20.5               # how wide it is, how far its pole stands from the wall, its treads, degrees from one to the next
RAIL, IRON = .92, "#33496a"


def stair(m, x, top, door, foot=.04):
    """In the wall's own frame: the pole at x, a landing at top from there to the far side of a door. It goes once round and a quarter. 1,000 triangles."""
    rise = (top - foot) / STEPS
    with m.at(x, -OFF, 0):
        rod(m, "iron", (0, 0, foot - .1), (0, 0, top + RAIL + .08), .045, 9, end="none", tint=IRON)
        lathe(m, "brass", [(.05, 0), (.05, .02), (.03, .03), (.062, .075), (.06, .12), (0, .165)], 0, 0, top + RAIL + .08, 9, limit=70, tint=GOLD)
        rail = []
        for k in range(STEPS - 1):                          # from the one under the landing down to the lowest
            a, z = math.radians(90 + TURN * (k + .5)), top - rise * (k + 1)
            _tread(m, a, z)
            at = np.array([(REACH - .03) * math.cos(a), (REACH - .03) * math.sin(a), z])
            rod(m, "iron", at, at + (0, 0, RAIL), .009, 4, end="none", tint=IRON)
            rail.append(at + (0, 0, RAIL))
        tube(m, "iron", [(0, REACH - .03, top + RAIL), *rail], .019, 5, tint=IRON)
    _landing(m, x, top, door)


def _tread(m, a, z, thick=.035):
    """A wedge of chequered plate, bent down at its edge. 14 triangles."""
    half = math.radians(TURN / 2 + 1.5)
    line = [(r * math.cos(a + s * half), r * math.sin(a + s * half)) for r, s in ((.04, -1), (REACH, -1), (REACH * 1.012, 0), (REACH, 1), (.04, 1))]
    up, down = [(*p, z) for p in line], [(*p, z - thick) for p in line]
    m.put("tread", up, [(0, 1, 2), (0, 2, 3), (0, 3, 4)], np.tile((0., 0, 1), (5, 1)), np.array(line) * 1.2, tint=IRON)
    m.put("tread", down, [(0, 2, 1), (0, 3, 2), (0, 4, 3)], np.tile((0., 0, -1), (5, 1)), np.array(line) * 1.2, tint=IRON)
    m.quads("iron", [[down[j], down[(j + 1) % 5], up[(j + 1) % 5], up[j]] for j in range(4)], tint=IRON)


def _landing(m, x, top, door):
    """A plate on two brackets before the maids' door, with a rail along its front and its far end."""
    deep = OFF + .03
    box(m, "tread", (x, -deep, top - .035), (door, -.02, top), bevel=0, tint=IRON)
    box(m, "iron", (x, -deep - .012, top - .1), (door + .012, -deep, top + .012), bevel=0, hide="", tint=IRON)
    for a in (x + .12, door - .1):
        beam(m, "iron", (a, -.02, top - .07), (a, -deep, top - .07), .04, .07, bevel=0, tint=IRON)
        beam(m, "iron", (a, -.02, top - .62), (a, -deep * .8, top - .1), .035, .035, bevel=0, end="none", tint=IRON)
    corner = [(x, -deep + .02), (door - .02, -deep + .02), (door - .02, -.02)]
    tube(m, "iron", [(*corner[0], top + RAIL), (corner[1][0] - .03, corner[1][1], top + RAIL), (corner[1][0], corner[1][1] + .03, top + RAIL), (*corner[2], top + RAIL)], .019, 5, tint=IRON)
    for a, b in zip(corner, corner[1:]):
        count = round(math.dist(a, b) / .15)
        for t in np.arange(1, count + 1) / count:
            p = np.array(a) + (np.array(b) - a) * t
            rod(m, "iron", (*p, top), (*p, top + RAIL), .009 if t < 1 else .016, 4, end="none", tint=IRON)
    lathe(m, "zinc", [(.1, 0), (.13, .245), (.142, .245), (.142, .255), (.125, .255), (.095, .06), (0, .06)], door - .2, -.24, top, 9, limit=50)
    rod(m, "bare", (door - .2, -.26, top + .07), (door - .36, -.03, top + 1.36), .012, 5, end="none", tint="#d9c39c")          # the mop that was going to be put away
