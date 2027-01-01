"""The plaster scallop over the door of the pearl office, and the heap of shell beside it."""
import math

import numpy as np

from shop.outline import circle
from shop.solids import box, lathe, tube

RIBS = 11


def crown(m, x, y, z, r=.98):
    """A scallop open to the street with a milk glass pearl lying in it, on a block with two volutes. y is the face of the wall it stands on."""
    with m.along((x + 1, y), (x - 1, y)), m.at(1, .14, z):
        box(m, "smooth", (-.95, -.2, -.02), (.95, .2, .13), bevel=.02, tint="white"), box(m, "smooth", (-.62, -.17, .13), (.62, .17, .25), bevel=.02, tint="white")
        for s in (-1, 1):
            volute(m, s)
        with m.at(0, 0, .3):
            scallop(m, r)
            lathe(m, "smooth", [(0, -.06), (.2, -.03), (.25, .06), (.24, .07), (0, .03)], 0, -.25, .0, 14, limit=50, tint="#e9c7bd")
            pearl(m, 0, -.26, .27, .26)


def scallop(m, r):
    """Ribs that fan from the hinge, each ending in its own round on the rim. It is hollow towards the street, pale rose inside and white with age behind."""
    a = np.radians(np.linspace(-14, 194, RIBS * 4 + 1))
    wave = .5 + .5 * np.cos(np.linspace(0, RIBS * math.tau, len(a)) + math.pi)
    far = np.array([.1, .3, .52, .74, .9, 1.])
    grow = r * far[:, None] * (1 + .05 * wave * far[:, None] ** 3)
    out = -(.02 + .36 * far[:, None] ** 2.2) - .05 * wave * far[:, None]
    front = np.stack([np.cos(a) * grow, out, np.sin(a) * grow], -1)
    tone = np.array([(1., .78, .74)]) * (.72 + .28 * wave[:, None])
    tints = np.stack([tone * (.9 + .1 * f) + (1 - tone) * f * .55 for f in far])
    m.grid("smooth", front[:, ::-1], None, None, tint=tints[:, ::-1].reshape(-1, 3).copy())
    back = front + (0, .06, 0)
    m.grid("smooth", back, None, None, tint="#d9d0c6")
    m.quads("smooth", [[back[0, k + 2], back[0, k + 1], back[0, k], (0, back[0, 0, 1], -.06)] for k in range(0, len(a) - 2, 2)], tint="#d9d0c6")          # behind the hinge
    for k, s in ((0, 1), (-1, -1)):          # where it ends to the left and the right of the hinge
        m.grid("smooth", np.stack([front[:, k], back[:, k]][::s], 1), None, None, tint="#d9d0c6")
    tube(m, "smooth", (front[-1] + back[-1]) / 2, .036, 5, tint="white")


def pearl(m, x, y, z, r):
    """Milk glass with a lamp in it."""
    t = np.radians(np.linspace(-90, 90, 9))
    lathe(m, "lamp", np.stack([np.cos(t) * r, np.sin(t) * r], -1), x, y, z, 16, limit=80, tint="#fff1e6")


def volute(m, s):
    """A plaster scroll beside the block."""
    a = np.linspace(0, 1, 15)
    turn, size = a * 2.4 * math.pi, .2 * (1 - a * .78)
    path = np.stack([s * (.86 - np.cos(turn) * size), np.full(15, .0), .33 - np.sin(turn) * size * -1], -1)
    tube(m, "smooth", np.concatenate([[(s * .62, 0, .2)], path]), np.linspace(.075, .035, 16), 6, tint="white")


def midden(m, x, y, r, n):
    """Shell thrown down for so many years that it has become a slope, grey below and bright where it is new."""
    lathe(m, "stone", [(r, -.05), (r * .7, r * .2), (r * .3, r * .42), (0, r * .46)], x, y, 0, 12, limit=60, tint="#cfc5bb")
    for k in range(n):
        a, d = m.rnd(0, math.tau), r * 1.08 * m.rnd() ** .5
        size, bright = m.rnd(.045, .08), m.chance(.6)
        z = max(r * float(np.interp(d / r, (0, .3, .7, 1), (.46, .42, .2, -.05))), 0) + .02
        with m.at(x + d * math.cos(a), y + d * math.sin(a), z, turn=math.degrees(a) - 90, tip=-min(34, 44 * d / r) + m.rnd(-10, 10), lean=m.rnd(-18, 18)):
            ring = circle(1, 7) * (size * 1.25, size * .85)
            p = np.concatenate([[(0, 0, .02)], np.c_[ring, np.zeros(7)]])
            fan, tone = [(0, 1 + i, 1 + (i + 1) % 7) for i in range(7)], m.pick(("#eadfe2", "#d9d6e2", "#f0e4dc")) if bright else "#9a9186"
            m.put("smooth", p, fan, np.tile((0, 0, 1.), (8, 1)), None, tint=tone)
            m.put("stone", np.concatenate([p[:1] - (0, 0, .008), p[1:]]), [f[::-1] for f in fan], np.tile((0, 0, -1.), (8, 1)), None, tint="#857d72")
