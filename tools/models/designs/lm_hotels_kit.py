"""What both hotels are made of: awnings with a hem that the wind has been at, little iron balconies, walls with their openings, roofs that bend with the house."""
import math

import numpy as np

from parts import tops
from parts.mouldings import blocks, moulding, walk
from parts.walls import render, slab
from parts.wear import stain
from shop.letters import flat, grown, lay, moved
from shop.solids import beam, lathe, rod


def wall(m, long, z0, z1, units=(), tint="cream", age=.3, cut=1.1, x0=0.):
    """A rendered wall in its own frame from x0 to long, with its openings: units are (x, z, unit)."""
    render(m, slab(long - x0, z1 - z0, z0) + (x0, 0), [u.hole(x, z) for x, z, u in units], tint=tint, age=age, cut=cut)
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)


def ledge(m, x0, x1, z, h, out, kind="string", tint="white", ends=False):
    """A plain moulding along a wall: 10 to 20 triangles a metre less than one laid in stones."""
    moulding(m, [(x0, 0), (x1, 0)], kind, z=z, h=h, out=out, stuff="smooth", tint=tint, joint=0, steps=1, ends=ends)


def girdle(m, path, z, h, out, kind="string", tint="white", gaps=(), closed=False):
    """A plain moulding round the corners of a house: path in x and y with the house on the left. gaps are (how far along, how wide), where a door stands in its way."""
    way, x, parts = walk(path), 0., []
    for mid, w in sorted(gaps):
        parts.append((x, mid - w / 2))
        x = mid + w / 2
    for a, b in [*parts, (x, way.long)]:
        if b - a > .05:
            line = path if closed else [tuple(p[:2]) for p in way.part(a, b)]
            moulding(m, line, kind, z=z, h=h, out=out, stuff="smooth", tint=tint, joint=0, steps=1, closed=closed, ends=not closed)


def guard(m, w, tint="#2b2e33"):
    """Five bars between two rails before a French window that opens on nothing. 60 triangles."""
    xs = np.linspace(-w / 2 + .1, w / 2 - .1, 6)
    blocks(m, "iron", [(x - .008, -.05, .1) for x in xs], [(x + .008, -.034, .95) for x in xs], "klr", tint)
    blocks(m, "iron", [(-w / 2, -.056, z) for z in (.08, .95)], [(w / 2, -.03, z + .03) for z in (.08, .95)], "klrtb", tint)
    for s in (-1, 1):
        stain(m, "rustrun", s * w / 2, .08, .14, m.rnd(.4, .9), .4)


def pit(m, x, y, z, r=.46, tint="#cfc6b0"):
    """The square of earth a palm stands in where the ground is paved, with a low stone rim."""
    m.quads("soil", [[(x - r, y - r, z + .012), (x + r, y - r, z + .012), (x + r, y + r, z + .012), (x - r, y + r, z + .012)]])
    e, t = r + .09, .055
    lo = [(x - e, y - e, z), (x - e, y + r, z), (x - e, y - r, z), (x + r, y - r, z)]
    hi = [(x + e, y - r, z + t), (x + e, y + e, z + t), (x - r, y + r, z + t - .002), (x + e, y + r, z + t - .002)]
    blocks(m, "stone", lo, hi, "klrft", tint)


def halo(m, text, high, x, z, font, fit, tint="#fbf0d2", wide=.065, y=-.006):
    """A pale rim painted on the wall round letters that stand off it. After dark it shines, as if there were a lamp behind each of them."""
    flat(m, "led", [(tint, grown(moved(lay(text, font, high, fit), x, z), wide))], y)


def canopy(m, w, out=.75, drop=.62, tint="bottle", second=None, hem=.16, z=0., stripes=None, sag=.0, stay=True):
    """A square awning over a window, closed at its sides, its back edge on the wall at z: a frame, one sheet of canvas and a scalloped hem. 40 to 70 triangles."""
    n = stripes or max(4, 2 * round(w / .36))
    xs, tilt = np.linspace(-w / 2, w / 2, n + 1), m.dice.normal(0, .012)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        paint = second if second and k % 2 else tint
        za, zb = (z - drop + tilt * (x / w) - sag * (1 - (2 * x / w) ** 2) for x in (a, b))
        low = hem * m.rnd(.92, 1.06)
        m.quads("canvas", [[(a, -out, za), (b, -out, zb), (b, -.01, z), (a, -.01, z)]], tint=paint, vary=.02)
        mid = (a + b) / 2
        m.put("canvas", [(a, -out - .004, za - hem * .72), (mid, -out - .012, (za + zb) / 2 - low), (b, -out - .004, zb - hem * .72), (b, -out, zb), (a, -out, za)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=paint, vary=.02)
    for s in (-1, 1):
        p = [(s * w / 2, -.01, z), (s * w / 2, -out, z - drop), (s * w / 2, -out, z - drop - hem * .72), (s * w / 2, -.01, z - drop - hem * .72)]
        m.put("canvas", p, [(0, 1, 2), (0, 2, 3)], [(s, 0, 0)] * 4, tint=tint)
        if stay:
            rod(m, "zinc", (s * (w / 2 - .02), -out + .01, z - drop), (s * (w / 2 - .02), 0, z - drop - .05), .011, 4, end="none")


def dome(m, r, out=1., tint="royal", second=None, hem=.2, rise=None, gores=10, edge=None):
    """A round awning over an arch of radius r, whose crown is at z = 0 where it meets the wall: gores of canvas on hoops, and a hem, in the paint edge. 100 triangles."""
    rise = rise or r
    a = np.linspace(0, math.pi, gores + 1)
    for k in range(gores):
        paint = second if second and k % 2 else tint
        b = a[k:k + 2]
        net = []
        for t in np.linspace(0, math.pi / 2, 5):                                   # from the wall down to the front edge
            net.append([(-math.cos(v) * r, -out * math.sin(v) * math.sin(t), rise * math.sin(v) * math.cos(t) - rise) for v in b])
        m.grid("canvas", np.array(net)[::-1], tint=paint, vary=.03)
        foot = np.array([(-math.cos(v) * r, -out * math.sin(v), -rise) for v in b])
        mid = foot.mean(0) * (1.01, 1.02, 1) - (0, 0, hem * m.rnd(.9, 1.1))
        low = foot - (0, 0, hem * .7)
        m.put("canvas", [low[0], mid, low[1], foot[1], foot[0]], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=edge or paint)


def juliet(m, w, h=.92, out=.24, tint="#2b2e33", gap=.13):
    """A rail of iron bars before a French window, its slab a shelf no wider than a foot. 130 triangles."""
    half = w / 2
    moulding(m, [(-half - .06, 0), (-half - .06, -out - .05), (half + .06, -out - .05), (half + .06, 0)], "shelf", z=-.16, h=.15, out=.05, stuff="smooth", tint="white", joint=0, steps=1)
    m.quads("smooth", [[(-half - .07, -out - .06, -.012), (half + .07, -out - .06, -.012), (half + .07, 0, -.012), (-half - .07, 0, -.012)], [(-half - .06, 0, -.155), (half + .06, 0, -.155), (half + .06, -out - .05, -.155), (-half - .06, -out - .05, -.155)]], tint="white")
    xs = np.linspace(-half, half, max(3, round(w / gap)) + 1)
    blocks(m, "iron", [(x - .008, -out - .008, 0) for x in xs], [(x + .008, -out + .008, h) for x in xs], "lrkf", tint)
    for z in (.08, h):
        beam(m, "iron", (-half - .01, -out, z), (half + .01, -out, z), .035, .018, bevel=0, cut=9., tint=tint)
        for s in (-1, 1):
            beam(m, "iron", (s * half, 0, z), (s * half, -out, z), .03, .018, bevel=0, cut=9., end="none", tint=tint)
    for s in (-1, 1):
        blocks(m, "iron", [(s * half - .008, -out * .5 - .008, 0)], [(s * half + .008, -out * .5 + .008, h)], "lrkf", tint)
    stain(m, "rustrun", m.pick((-1, 1)) * half, -.16, .3, m.rnd(.5, 1.1), .45)


# roofs -----------------------------------------------------------------------------------------------------------------------------

def laid(m, style, p, over):
    """One slope of tiles with its board and its underside, and the rafter ends under it."""
    tops.slope(m, style, p, over)
    a, b = np.asarray(p[0], float), np.asarray(p[1], float)
    up = np.asarray(p[2], float) - b
    way = (b - a) / np.linalg.norm(b - a)
    flat = up - way * (up @ way)
    tops.tails(m, a + way * .5, b - way * .5, flat[2] / np.hypot(*flat[:2]), over, style.trim, gap=1.05)


def knob(m, p, tint):
    """The round end tile that closes a hip at the eave. 30 triangles."""
    lathe(m, "claytile", [(0, -.06), (.13, -.06), (.14, .06), (.09, .15), (0, .18)], p[0], p[1], p[2], 6, limit=70, tint=tint)


def hipped(m, w, d, z, k, style, over, x=0., y=0., turn=0.):
    """A hipped roof over walls w by d, its ridge along the longer way, k the rise for each metre in. Gives the height of its ridge."""
    with m.at(x, y, 0, turn=turn):
        if d >= w:
            tops.hip(m, w, -d / 2, d / 2, z, k * w / 2, style, over)
        else:
            with m.at(turn=90):
                tops.hip(m, d, -w / 2, w / 2, z, k * d / 2, style, over)
    return z + style.thick + k * min(w, d) / 2
