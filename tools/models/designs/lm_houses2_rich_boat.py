"""Half of the first boat that the millionaire's yard ever launched. It rotted, his granddaughters had it sawn through and set the fore part on end behind
the house: an arbour with a bench in it, a shelf for the flower pots, and a lamp."""
import math

import numpy as np

from parts import cloth, fittings
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, sweep, tube

from .lm_houses2_rich import NAVY, TRIM
from .lm_houses2_rich_things import GOLD
from .lm_houses2_things import lettered

TALL, HALF, DEEP = 2.4, .7, .64                           # how high it stands; half its width and its depth where it was sawn through
STRAKES = 7                                               # lapped boards on each side
BOTTOM = "#8d4a3c"                                        # the paint that kept the worms out


def boat(m):
    """It stands on its cut edge with its keel against y = 0 and its bow in the air, and looks out to -y. 1,000 triangles."""
    t = np.concatenate([np.linspace(0, .8, 7), (.87, .93, .97, .995)])
    _planks(m, t)
    _inside(m, t)
    for s in (-1, 1):
        sweep(m, "varnish", oblong(.05, .042), _net(t, [s * math.pi / 2])[:, 0], up=(0, -1, 0), cut=9., tint="#a8683a")
    sweep(m, "gloss", [(-.02, -.026), (.055, -.026), (.055, .026), (-.02, .026)], _net(t, [0])[:, 0], up=(1, 0, 0), ring_closed=False, smooth=True, limit=40, cut=9., tint="#74392d")          # her keel
    head = _net([.995], [0])[0, 0]
    beam(m, "varnish", head + (0, -.06, -.16), head + (0, -.01, .1), .07, .09, up=(0, -1, 0), bevel=.008, tint="#a8683a")
    _bench(m)


def _net(t, a, out=0.):
    """Points of the hull so far up (0 to 1) and so far round it (-90 degrees one rail, 0 the keel, 90 the other), as rows by columns."""
    t, a = np.asarray(t, float)[:, None], np.asarray(a, float)[None]
    wide, deep, rail = HALF * (1 - t ** 2.3) ** .9, DEEP * np.sqrt(1 - t ** 4), -DEEP - .05 - .1 * t ** 2
    sin, cos = np.sin(a), np.cos(a)
    x, y = (wide + out) * np.sign(sin) * np.abs(sin) ** .8, rail + (deep + out) * np.clip(cos, 0, 1) ** .7
    return np.stack([x, y, np.broadcast_to(t * TALL, x.shape)], -1)


def _planks(m, t):
    """The outside: each board stands a finger over the next one towards the keel. Red below the water, a white line, navy above."""
    a = np.linspace(0, math.pi / 2, STRAKES + 1)
    for s in (-1, 1):
        for k in range(STRAKES):
            edge, p, q = (_net(t, [s * a[i]], out)[:, 0] for i, out in ((k, 0), (k, .014), (k + 1, 0)))
            paint = ([BOTTOM] * 2 + [TRIM] + [NAVY] * STRAKES)[k]
            _strip(m, p, q, s, paint)
            if k:
                _strip(m, edge, p, s, paint)                    # the edge with which it stands over its neighbour


def _strip(m, a, b, s, paint):
    """The faces between two lines that run up the hull, looking out on the side s."""
    a, b = (a, b) if s < 0 else (b, a)
    m.quads("gloss", np.stack([a[:-1], b[:-1], b[1:], a[1:]], 1), tint=paint, vary=.03)


def _inside(m, t):
    """White within, with three ribs."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 11)
    p = _net(t, a, -.016)
    m.grid("gloss", p[:, ::-1] if _looks_in(p) else p, None, None, tint="#e9e5d8")
    for h in (.3, .52, .74):
        rib = _net([h], np.linspace(-1.45, 1.45, 9), -.03)[0]
        tube(m, "gloss", rib, .017, 5, end="none", tint="#dcd6c6")


def _looks_in(p):
    """Whether a net's faces look back at the wall: they must look out of the boat."""
    return np.cross(p[1, 5] - p[0, 5], p[0, 6] - p[0, 5])[1] < 0


def _bench(m):
    """A seat with a striped cushion, a shelf of pots with her name on its edge, and a lamp under the bow."""
    for z, shelf in ((.46, False), (1.5, True)):
        ring = _net([z / TALL], np.linspace(-1.5, 1.5, 9), -.02)[0][:, :2]
        ring = ring[::-1] if ring[0, 0] < ring[-1, 0] else ring
        edge = ring[:, 1].min()
        for lift, flip in ((0, False), (-.03, True)):
            floor(m, "varnish", ring, z + lift, flip=flip, tint="#b27a4a")
        half = abs(ring[:, 0]).max()
        box(m, "varnish", (-half, edge - .012, z - .035), (half, edge + .012, z + .004), bevel=.004, tint="#a8683a")
        if shelf:
            with m.at(0, edge - .014, z - .015):
                lettered(m, oblong(.9, .15), [("LA PRIMERA", "roman", GOLD, 0, 0, .78, .09)], NAVY, age=0, thick=.014)
            for x, r in ((-.2, .07), (-.02, .085), (.18, .075)):
                lathe(m, "stucco", [(r * .7, 0), (r, r * 1.6), (r * 1.12, r * 1.62), (r * 1.12, r * 2), (r * .95, r * 2), (r * .9, r * 1.7), (0, r * 1.65)], x, -.47, z, 9, limit=50, tint="terracotta")
        else:
            cloth.cushion(m, 0, edge + .28, z + .006, half * 1.5, .46, .09, "plain", "white", soft=.2, pinch=0, second="navy", stripes="down")
    at = _net([.8], [0], -.02)[0, 0]
    with m.at(0, at[1], 0):
        fittings.bulkhead(m, 0, 0, at[2], .075, TRIM, cage=False)
