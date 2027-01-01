"""Cormorants: upright on a rail, or with their wings hung out to dry. And what a colony of them leaves on everything below."""
import functools
import math

import numpy as np

from parts.bodies import bead, draw, limb, mix, noise, outside, put, soft
from parts.wear import runs, splat
from shop.colour import tint as light
from shop.mesh import Model
from shop.solids import tube

WHITE = "#dcd8cc"


def _coat(p, n, limbs):
    """Black with a brown back, a bare orange chin."""
    c = np.broadcast_to(light("#23231f"), p.shape) * (1 + .15 * noise(p, .05))[:, None]
    c = mix(c, light("#43382c"), soft(-p[:, 1], -.02, .05) * .8)
    head = limbs["head"]
    return mix(c, light("#d08a2e"), soft(head[1] * soft(p[:, 1], .09, .12), .4, .6) * soft(-n[:, 2], -.2, .3))


@functools.lru_cache(None)
def _kit(drying, count=230):
    kit = Model("cormorant", 1)
    lift = .02 if drying else 0
    limbs = dict(body=limb([(0, -.1, .13), (0, -.05, .22), (0, .015, .33), (0, .035, .42)], (.045, .085, .08, .045), (.045, .08, .08, .05)),
                 neck=limb([(0, .03, .4), (0, .07, .48), (0, .03, .56), (0, .035, .63 + lift)], (.046, .032, .026, .025), (.05, .034, .028, .026), (0, -1, .2)),
                 head=limb([(0, .035, .645 + lift), (0, .1, .66 + lift)], (.03, .02), (.029, .02), n=3),
                 tail=limb([(0, -.1, .14), (0, -.2, .0)], (.03, .04), (.014, .01), n=3))
    for s, side in ((-1, "left"), (1, "right")) if not drying else ():
        limbs[side + " wing"] = limb([(s * .06, .01, .39), (s * .088, -.03, .3), (s * .06, -.11, .16), (s * .02, -.17, .06)], (.016, .022, .018, .006), (.03, .07, .05, .014))
    far = outside(limbs, .022)
    put(kit, "fur", draw(limbs, _coat, count, .022, .01))
    tube(kit, "plastic", [(0, .1, .66 + lift), (0, .16, .657 + lift), (0, .172, .645 + lift)], np.array([.012, .008, .004]), 5, tint="#8a7a52")
    for s in (-1, 1):
        bead(kit, far, (s * .05, .075, .668 + lift), (-s, 0, 0), .006, .006, ("#0c0a08", "#2f8f86"))
        tube(kit, "plastic", [(s * .035, .0, .14), (s * .038, .02, .01)], .011, 4, tint="#1c1b1a")
        web = [(s * .038 - .035, .09, .008), (s * .038, -.01, .008), (s * .038, -.01, .008), (s * .038 + .035, .09, .008)]
        kit.quads("plastic", [web, [(x, y, z - .0003) for x, y, z in web[::-1]]], tint="#1c1b1a")          # from below too: they stand on rails
        if drying:
            _wing(kit, s)
    return kit


def _wing(kit, s):
    """Held half open, the wrist high and the long feathers hanging."""
    edge = np.array([(.05, .0, .4), (.16, -.02, .46), (.27, -.03, .47), (.38, -.05, .42), (.47, -.07, .33)])
    drop = np.array([.16, .25, .3, .3, .2])
    rows = [edge + np.stack([.05 * k * np.arange(5) / 4, -.05 * k * (1 - k) * 0 * drop - .05 * k, -drop * k], -1) for k in (1., .55, 0.)]
    net = np.array(rows) * (s, 1, 1)
    kit.both("plume", net[:, ::-1] if s > 0 else net, tint="#2c2a26", under="#1e1d1b")


def cormorant(m, x, y, z, turn=0., drying=False, size=1.1):
    """One of them with its feet at z. 420 triangles."""
    m.place(_kit(drying), [(x, y, z, turn, size)], shift=False)


def along(m, a, b, n, z=None, mess=True, turn=0., share=.35):
    """n of them on a rail from a to b, unevenly, most looking out over the rail's left, turn degrees more; and under each what it has dropped down a wall."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = math.degrees(math.atan2(*(b - a)[1::-1]))
    for k in range(n):
        p = a + (b - a) * (k + m.rnd(.2, .8)) / n
        cormorant(m, *p, way + turn + m.rnd(-35, 35), m.chance(share), m.rnd(1., 1.18))


def fouled(m, spots, z, big=(.3, 1.), n=12, tint=WHITE):
    """White on a level place: n marks strewn round the spots (x, y, how far)."""
    for _ in range(n):
        x, y, far = m.pick(spots)
        a, r, w = m.rnd(0, 6.3), far * m.rnd() ** .5, m.rnd(*big)
        splat(m, x + r * math.cos(a), y + r * math.sin(a), z, w, w * m.rnd(.6, 1.2), tint, .9)


def dripping(m, x0, x1, z, h, n, y=0., tint=WHITE):
    """White down a wall, in its frame, from the height z and at most h long."""
    for _ in range(n):
        runs(m, m.rnd(x0, x1), z, m.rnd(.08, .24), h * m.rnd(.35, 1.), y - .002 - m.rnd(0, .002), tint)
