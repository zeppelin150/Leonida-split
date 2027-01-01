"""Working gear that both fishing boats and the dive boat carry: barrels, floats, otter boards, baskets, nets spread to dry, white lines left by birds."""
import math

import numpy as np

from parts import marine_more
from shop.mesh import Model, unit
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_marks as marks


def barrel(m, x, y, z, tint="#3f6f9c", full=None, r=.25, high=.72):
    """A plastic drum with its top cut off, for bait or for water. 200 triangles."""
    rim = [(0, 0), (r * .93, 0), (r, .04), (r, high * .3), (r * 1.04, high * .33), (r, high * .36), (r, high * .66), (r * 1.04, high * .69), (r, high * .72), (r, high), (r * .95, high), (r * .95, high * .78)]
    lathe(m, "plastic", rim, x, y, z, 12, limit=50, tint=tint)
    lathe(m, "gloss" if full else "plastic", [(r * .95, high * .79), (0, high * .8)], x, y, z, 12, tint=full or "charcoal")


def buoy(m, x, y, z, tint="orange"):
    """A foam trap float on its side, a stripe round it, any way round."""
    with m.at(x, y, z, turn=m.rnd(0, 360), tip=90):
        lathe(m, "plastic", [(0, -.15), (.05, -.14), (.085, -.06), (.085, .02)], seg=8, limit=60, tint=tint), lathe(m, "plastic", [(.085, .02), (.085, .07)], seg=8, tint=m.pick(("navy", "red", "white")))
        lathe(m, "plastic", [(.085, .07), (.05, .14), (0, .15)], seg=8, limit=60, tint=tint)


def trap_line(m, points, r=.01):
    """A line thrown over the traps."""
    q = np.array(points, float)
    t = np.linspace(0, len(q) - 1, 6 * (len(q) - 1) + 1)
    p = np.stack([np.interp(t, np.arange(len(q)), q[:, k]) for k in range(3)], -1)
    p[:, 1] += .12 * np.sin(t * 6)
    tube(m, "rope", p, r, 4, tint="#d9a441")


def basket(m, x, y, z, tint="#d87a34", full="#d39a86", r=.24, high=.36):
    """A bushel basket of plastic, heaped."""
    lathe(m, "plastic", [(0, 0), (r * .78, 0), (r * .96, high * .9), (r * 1.05, high * .9), (r * 1.05, high), (r * .93, high), (r * .74, .02), (0, .02)], x, y, z, 12, limit=50, tint=tint)
    for k in range(3):
        v = high * (.25 + .2 * k)
        lathe(m, "plastic", [(r * (.79 + .2 * v / high) + .004, v), (r * (.8 + .2 * v / high) + .004, v + .035)], x, y, z, 12, tint="#1c1c1d")
    if full:
        a = np.linspace(0, 2 * math.pi, 9)
        rows = [np.stack([x + r * w * np.cos(a), y + r * w * np.sin(a), z + high * u + m.dice.uniform(-.02, .02, 9) * (w < .9)], -1) for w, u in ((.92, .85), (.6, 1.02), (.01, 1.1))]
        for p in rows:
            p[-1] = p[0]
        m.grid("rubble", np.array(rows), tint=full)


def otter_board(m, at, turn=0., tip=12., long=2.1, high=1.05):
    """One of the two doors that hold a trawl open under water: planks in an iron frame, a shoe below, chains. 400 triangles."""
    with m.at(*at, turn=turn, tip=tip):
        for k in range(5):
            z = .08 + k * (high - .08) / 5
            box(m, "dock", (-long / 2, -.03, z), (long / 2, .03, z + (high - .08) / 5 - .012), .006, tint="tan", vary=.1)
        box(m, "rust", (-long / 2 - .04, -.05, 0), (long / 2 + .06, .05, .1), .012)
        for x in (-.42, .0, .42):
            box(m, "rust", (x * long - .035, -.045, .05), (x * long + .035, .045, high), .005)
        for x in (-.42, .42):
            tube(m, "iron", [(x * long, -.05, high * .75), (.0, -.32, high * .55)], .018, 5, tint="charcoal")
        with m.at(.0, -.33, high * .55):
            lathe(m, "iron", [(.05, -.012), (.07, 0), (.05, .012), (.035, 0), (.05, -.012)], seg=8, tint="charcoal")


def spread(m, top, foot, tint, n=(13, 7), belly=.5, uv=.9, bights=.2):
    """A net spread to dry between two lines, each (from, to): it sags between them and its foot hangs in bights."""
    t, v = np.linspace(0, 1, n[0]), np.linspace(0, 1, n[1])[:, None, None]
    a, b = (np.array(k[0], float) + (np.array(k[1], float) - k[0]) * t[:, None] for k in (foot, top))
    folds = .11 * np.sin(t * 19 + 1) + .07 * np.sin(t * 43)
    p = a * (1 - v) + b * v
    way = unit(np.cross(unit(b[-1] - b[0]), (0, 0, 1)))
    p = p + way * ((1 - v) * folds[:, None] + .25 * np.sin(v * math.pi)) - np.array([0, 0, belly]) * (np.sin(v * math.pi) * np.sin(t * math.pi)[:, None] + bights * (1 - v) ** 1.5 * np.abs(np.sin(t * 9))[:, None])
    far = np.linalg.norm(b[-1] - b[0])
    for lift in (0., .07, .15):
        m.grid("net", p + way * lift + (0, 0, -lift * .4), uv=np.stack(np.broadcast_arrays(t[None] * far * uv + lift * 7, v[..., 0] * np.linalg.norm(b - a, axis=1) * uv), -1), tint=tint, vary=.05)
    for row, r in ((0, .016), (-1, .012)):
        tube(m, "rope", p[row], r, 4, tint=None if row else "#8a8f6a")
    return p


def bunched(m, a, b, tint, r=.17, n=15, lash=5):
    """The part of a net that isn't spread: gathered along a spar from a to b and tied to it every metre or so. 300 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, n)
    ties = np.abs(np.sin(t * lash * math.pi))
    wide = r * (.45 + .55 * ties) * m.dice.uniform(.85, 1.15, n) * np.clip(np.minimum(t, 1 - t) * 9 + .25, 0, 1)
    line = a + (b - a) * t[:, None] - np.array([0, 0, 1]) * (.5 * wide + .05 * ties)[:, None]
    tube(m, "canvas", line, list(wide), 8, tint=tint)
    tube(m, "net", line - (0, 0, .02), list(wide * 1.12), 8, end="none", tint=tint)
    for k in range(1, lash):
        c, way = a + (b - a) * k / lash, unit(b - a) * .05
        rod(m, "rope", c - way - (0, 0, .04), c + way - (0, 0, .04), r * .75, 8, end="none")


def leaning_net(m, foot, top, r=.5, tint="#4f8a6a"):
    """A trawl hauled up by its tail from a boom, its mouth still on the rail."""
    foot, top = np.asarray(foot, float), np.asarray(top, float)
    z = unit(top - foot)
    x = unit(np.cross((0, 1, 0), z))
    with m.facing(foot, x, np.cross(z, x)):
        slack(m, float(np.linalg.norm(top - foot)), r, tint)


def slack(m, long, r, tint, low=0., heavy=.9):
    """A trawl hanging by its tail as wet twine does: bellied out of line, flatter than it is wide, its mouth torn and uneven."""
    kit = Model("slack", int(m.dice.integers(1 << 30)))
    marine_more.trawl(kit, 0, 0, long, low, r, tint)
    turn, seed = m.rnd(0, 6), m.dice.uniform(0, 6, 3)
    for stuff, pile in kit.piles.items():
        p, n, uv, c, t = pile.whole()
        k = np.clip((p[:, 2] - low) / (long - low), 0, 1)
        a, foot = np.arctan2(p[:, 1], p[:, 0]), np.clip(1 - k * 3.2, 0, 1)
        q = np.stack([p[:, 0] * (1 + .12 * np.sin(k * 9 + seed[0])), p[:, 1] * .68, p[:, 2]], -1)
        swing = np.sin(k * math.pi) * heavy * .32
        q[:, 0] += swing * math.cos(turn) + .07 * np.sin(k * 13 + seed[1])
        q[:, 1] += swing * math.sin(turn)
        q[:, 2] -= foot * r * (.75 * np.sin(a * 2 + seed[2]) + .4 * np.sin(a * 5 + seed[1]))
        m.put(stuff, q, t, n, uv, tint=c[:, :3], fade=c[:, 3])
    rod(m, "rope", (0, 0, long - .1), (0, 0, long + .12), .05, 7)


def whitewash(m, x, y, z, n=4, far=.6):
    """What gulls leave under the place where they sit."""
    for _ in range(n):
        w = m.rnd(.12, .34)
        marks.splat(m, x + m.rnd(-far, far), y + m.rnd(-far, far), z + .002, w * 1.3, w * m.rnd(1., 1.8))


def gallows(m, x, y, z, high, tint="#8d9a86"):
    """A bar across two posts over her stern, braced, for hauling the doors."""
    for s in (-1, 1):
        rod(m, "steel", (s * x, y, z), (s * x * .86, y, high), .07, 8, tint=tint)
        rod(m, "steel", (s * x * .97, y + 1.1, z), (s * x * .9, y, high * .8), .045, 7, tint=tint)
        beam(m, "rust", (s * x - .14, y, z + .012), (s * x + .14, y, z + .012), .28, .024, bevel=0)
    rod(m, "steel", (-x * .86 - .2, y, high), (x * .86 + .2, y, high), .07, 8, tint=tint)
