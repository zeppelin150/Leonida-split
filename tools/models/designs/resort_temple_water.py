"""Moving water at the temple: what runs down a slide, what leaves it and goes white, the arc a stone serpent spits. Clear water is glass, and the white in it is the
ragged paint that parts/wear.py uses for salt, so that no edge of it is straight."""
import math

import numpy as np

from parts.wear import splat
from shop.solids import tube

from .resort_temple_plan import WATER

WHITE, CLEAR = "#f4fbfa", "#cfeeed"


def strands(m, line, wide, much=.8, fine=(5., .9), draw=None):
    """White threads in falling water: a ribbon along a line, torn lengthwise. wide: half its width at every point of the line; draw: m.both for one that is also seen from
    below."""
    line, wide = np.asarray(line, float), np.broadcast_to(np.asarray(wide, float), len(line))
    u = np.linspace(-1, 1, 5)
    arch = .22 * (1 - u ** 2)
    net = np.array([[(x + w * v, y, z + w * a) for v, a in zip(u, arch)] for (x, y, z), w in zip(line, wide)])
    fade = np.clip(much - .45 * u[None] ** 2 + m.dice.uniform(-.2, .2, net.shape[:2]), 0, 1)
    fade[:, [0, -1]] *= .3
    far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    uv = np.stack(np.meshgrid(u * np.mean(wide) * fine[0], far * fine[1]), -1) + m.dice.uniform(0, 5, 2)
    (draw or m.grid)("wallpaint", net, uv=uv, tint=WHITE, fade=fade.ravel())


def froth(m, x, y, w, d, n=7, z=WATER):
    """Foam where water falls into water: one broad patch, and torn ones round it that lie over one another."""
    m.put("glass", *_disc(x, y, z + .004, w * .62, d * .62), tint=WHITE, fade=np.r_[.42, np.full(12, .28), np.zeros(12)])
    splat(m, x, y, z + .008, w, d, WHITE, .95)
    for k in range(n):
        a, r = m.rnd(0, math.tau), m.rnd(.25, .62)
        splat(m, x + w * r * math.cos(a), y + d * r * math.sin(a), z + .011 + .003 * k, m.rnd(.3, .6) * w, m.rnd(.25, .5) * d, WHITE, m.rnd(.65, .9))


def _disc(x, y, z, w, d):
    """A disc in two rings whose rim fades out: corners, triangles, the way they look."""
    a = np.arange(12) * math.tau / 12
    ring = lambda s: np.column_stack([x + s * w * np.cos(a), y + s * d * np.sin(a), np.full(12, z)])
    j, k = np.arange(12), (np.arange(12) + 1) % 12
    t = np.vstack([np.column_stack([0 * j, 1 + j, 1 + k]), np.column_stack([1 + j, 13 + j, 13 + k]), np.column_stack([1 + j, 13 + k, 1 + k])])
    return np.vstack([[(x, y, z)], ring(.5), ring(1.)]), t, np.tile((0, 0, 1.), (25, 1))


def spurt(m, a, far, drop, r=.085, foam=1.1):
    """An arc of water from a along +y, far out and drop down: a clear stem that grows thin as it falls, threads of white in it, foam below."""
    t = np.linspace(0, 1, 8)
    line = np.column_stack([np.full(8, a[0]), a[1] + far * t, a[2] - drop * t ** 1.9])
    tube(m, "glass", line, r * (1.05 - .45 * t) * m.dice.uniform(.9, 1.1, 8), 7, "none", tint=CLEAR, fade=.34)
    strands(m, line + (0, 0, r * .3), r * (1.15 - .2 * t), .85, (14., 1.1), m.both)
    froth(m, a[0], a[1] + far + .05, foam, foam, 4, a[2] - drop)


def rush(m, line, trough):
    """What runs down a slide's floor: a film of glass, and white where it is fast, towards the foot."""
    wet = np.array([[(x + u, y, z + v + .03) for u, v in trough] for x, y, z in line])
    m.grid("glass", wet, tint=CLEAR, fade=.3)
    n = len(line)
    for side in (-.28, .05, .33):
        part = line[m.pick((3, 5, 7)):n]
        net = np.array([[(x + side + w, y, z + .045 + .1 * (side + w) ** 2) for w in (-.16, -.05, .05, .16)] for x, y, z in part])
        far = np.linspace(.35, .85, len(part))[:, None]
        fade = np.clip(far * (1, 1, 1, 1) + m.dice.uniform(-.25, .2, net.shape[:2]), 0, 1) * (.3, 1, 1, .3)
        uv = np.stack(np.meshgrid(np.arange(4) * .5, np.arange(len(part)) * .9), -1) + m.dice.uniform(0, 5, 2)
        m.grid("wallpaint", net, uv=uv, tint=WHITE, fade=fade.ravel())


def outfall(m, p):
    """Where a slide ends over the lagoon: the sheet that shoots out, and a white heap of foam in front of it."""
    x, y, z = p
    t = np.linspace(0, 1, 6)
    line = np.column_stack([np.full(6, x), y + 1.25 * t, z + .07 - (z + .05 - WATER) * t ** 1.7])
    net = np.array([[(x + .72 * (1 + .2 * s) * u, b, c + .06 * u * u) for u in np.linspace(-1, 1, 7)] for (_, b, c), s in zip(line, t)])
    m.both("glass", net, tint=CLEAR, fade=.34)
    for side in (-.45, 0, .45):
        strands(m, line + (side, 0, .012), .3 * (1 + .25 * t), .8, (4., 1.2))
    froth(m, x, y + 1.7, 2.5, 1.9, 9)
