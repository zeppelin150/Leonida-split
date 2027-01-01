"""What the casino, the grand hotel and the water temple share: rows of bulbs, glass domes with gilt ribs, merlons round a tower, points along curves."""
import math

import numpy as np

from shop.mesh import unit
from shop.solids import box, lathe, tube

TAU = math.tau


def spot(r, turn, x=0., y=0.):
    """A point r from x, y at a turn in degrees counted from +x towards +y."""
    a = math.radians(turn)
    return x + r * math.cos(a), y + r * math.sin(a)


def round_net(rows, n, a0=-90., a1=270., x=0., y=0.):
    """A net round an upright line: rows are (radius, height); its outside is the outside."""
    a = np.radians(np.linspace(a0, a1, n + 1))
    return np.array([[(x + r * math.cos(v), y + r * math.sin(v), z) for v in a] for r, z in rows])


def along(points, gap):
    """Points evenly spaced along a line, both ends included."""
    p = np.asarray(points, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = np.linspace(0, far[-1], max(2, round(far[-1] / gap) + 1))
    return np.stack([np.interp(s, far, p[:, k]) for k in range(p.shape[1])], -1)


def bulbs(m, points, out, r=.07, tints=("#ffd992",), stuff="led", sides=5, back=False):
    """Bulbs screwed into a board, half a ball each, 5 triangles, or as many as sides says for those at eye height: points in space, out the way they look (one or one each). tints take turns, as bulbs that run do.
    back closes them behind, where they stand up over an edge."""
    p = np.asarray(points, float).reshape(-1, 3)
    n = unit(np.broadcast_to(np.asarray(out, float), p.shape))
    side = unit(np.cross(n, np.where(np.abs(n[:, 2:]) > .9, (1., 0, 0), (0, 0, 1.))))
    up = np.cross(side, n)
    a = np.arange(sides) * TAU / sides
    ring = p[:, None] + r * (np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * up[:, None])
    for k, tint in enumerate(tints):
        mine = slice(k, None, len(tints))
        q = np.concatenate([ring[mine], (p + n * r)[mine][:, None]], 1)
        ways = np.concatenate([unit(ring[mine] - p[mine][:, None] + n[mine][:, None] * r * .4), n[mine][:, None]], 1)
        t = np.array([(j, sides, (j + 1) % sides) for j in range(sides)])
        m.put(stuff, q, (np.arange(len(q))[:, None, None] * (sides + 1) + t).reshape(-1, 3), ways, tint=tint)
        if back:
            t = np.array([(0, j, j + 1) for j in range(1, sides - 1)])
            m.put(stuff, ring[mine], (np.arange(len(q))[:, None, None] * sides + t).reshape(-1, 3), np.repeat(-n[mine], sides, 0), tint=tint)


def merlons(m, r, z, n, w, h, thick=.4, x=0., y=0., stuff="stucco", tint="#efe0bd", first=0.):
    """Square teeth round the top of a tower. 40 triangles each."""
    for k in range(n):
        with m.at(x, y, z, turn=first + k * 360 / n):
            box(m, stuff, (-w / 2, r - thick, -.02), (w / 2, r, h), bevel=.05, hide="b", tint=tint)


def glass_dome(m, r, rise, z, x=0., y=0., ribs=12, rings=3, sides=None, glass=("#58b7b4",), fade=.55, rib=.07, metal="brass", tint="gold", inner="#8a5a1e", knob=True):
    """A dome of coloured glass between gilt ribs, and behind the glass the light of the room under it. glass: paints for its rings, from the foot up."""
    sides = sides or ribs * 2
    levels = np.linspace(0, math.pi / 2, rings + 1)
    fine = np.linspace(0, math.pi / 2, max(6, rings * 2) + 1)
    rows = lambda by, v: [(max(.02, math.cos(a) * (r - by)), z + math.sin(a) * (rise - by)) for a in v]
    for k in range(rings):
        part = np.linspace(levels[k], levels[k + 1], 3)
        m.grid("glass", round_net(rows(0., part), sides, x=x, y=y), tint=glass[k % len(glass)], fade=fade)
    m.grid("led", round_net(rows(.25 + r * .015, fine[::2]), ribs, x=x, y=y), tint=inner)
    for k in range(ribs):
        turn = 360 * k / ribs
        line = [(*spot(c, turn, x, y), v) for c, v in rows(-rib * .3, fine)]
        tube(m, metal, line, rib, 5, "none", tint=tint)
    for a in levels[1:-1]:
        c, v = rows(-rib * .2, [a])[0]
        lathe(m, metal, [(c, v - rib * .7), (c + rib * .8, v), (c, v + rib * .7), (c, v - rib * .7)], x, y, 0, sides, tint=tint)
    lathe(m, metal, [(r - .1, -.14), (r + .14, -.14), (r + .2, 0), (r + .05, .12), (r - .1, .14)], x, y, z, sides, tint=tint)
    if knob:
        top = z + rise
        lathe(m, metal, [(0, -.1), (r * .16, -.1), (r * .17, .05), (r * .08, .2), (r * .07, .4), (r * .13, .55), (r * .13, .75), (.05, 1.), (.03, 1.9), (0, 2.)], x, y, top, 12, tint=tint)


def shell_arc(x, z, r, a, b, n=10):
    """Points on a circle in a wall's own frame, a and b in degrees from its right side."""
    t = np.radians(np.linspace(a, b, n + 1))
    return np.stack([x + r * np.cos(t), z + r * np.sin(t)], -1)
