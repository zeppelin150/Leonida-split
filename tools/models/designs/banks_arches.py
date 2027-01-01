"""Windows, arches, bays and bands of stone for the offshore bank that wanted to be older than it is.

All in a wall's own frame: x along, z up, outside is -y. The wall is cut by whoever draws it.
"""
import dataclasses

import numpy as np

from parts import modern, rooms, walls, wear
from shop.outline import arch, lines
from shop.solids import box, panel, plate

from .banks_glass import pane, strip
from .banks_shell import belt, reveal

CREAM, ROSE, NAVY, COPPER, GOLD = "#e8d8b8", "#c58675", "#2b3d63", "#6fae9a", "#d9a63a"
GLASS = (.66, .76, .9)
KINDS = ("blind", "blind", "sheer", "office", "lamp", "drapes", "dark", "gap")


def banded(m, w, z0, z1, holes=(), paints=(CREAM, ROSE), high=.6, out=.08, gap=.045, ends=(1, 1)):
    """Courses of stone in two colours by turns, a shadow between them. Openings have to begin and end on a course. ends: which ends reach round the corner."""
    panel(m, "stone", walls.slab(w, z1 - z0, z0), holes, cut=1.8, tint="#5d4c44")
    a, b = -out * ends[0], w + out * ends[1]
    for k in range(round((z1 - z0) / high)):
        low, top, paint = z0 + k * high, z0 + (k + 1) * high, paints[k % 2]
        met = [(h[0], h[2]) for h in holes if h[1] < (low + top) / 2 < h[3]]
        for p, q in wear.free(a, b, met):
            xs = lines(p, q, 1.9)
            modern.bars(m, "stone", [(c, low + gap / 2, d, top - gap / 2) for c, d in zip(xs, xs[1:])], -out, 0, "lr", tint=paint, vary=.06)
        # the cheeks: round a corner the next wall covers them, at an opening and at a loose end they show
        _cheeks(m, [h[0] for h in met] + [b] * (not ends[1]), -1, low + gap / 2, top - gap / 2, out, paint)
        _cheeks(m, [h[1] for h in met] + [a] * (not ends[0]), 1, low + gap / 2, top - gap / 2, out, paint)


def _cheeks(m, xs, way, low, top, out, paint):
    """The cut ends of a course of stone at some places, looking along x (-1) or back (1)."""
    if xs:
        m.quads("stone", [[(x, 0, low), (x, -out, low), (x, -out, top), (x, 0, top)][::way] for x in xs], tint=paint)


def square(m, x, z, w=1.3, h=1.3, deep=.26, kind=None, sill=True, out=.04, lip=None):
    """A square window about x with its foot at z: a deep reveal, a navy frame with a cross in it, a sill and what has run off it. 90 triangles.
    out is how far the stone stands off the wall; lip where the reveal begins, if not there: banded() draws the cheeks of its courses itself."""
    hole = (x - w / 2, z, x + w / 2, z + h)
    reveal(m, hole, -out if lip is None else lip, deep, "stone", CREAM)
    pane(m, rooms.cell(m, kind or m.pick(KINDS)), *hole, (hole[0] - .15, z, hole[2] + .15, z + h), deep - .01, 1., GLASS)
    t = .07
    rects = [(hole[0], z, hole[2], z + t), (hole[0], z + h - t, hole[2], z + h), (hole[0], z + t, hole[0] + t, z + h - t), (hole[2] - t, z + t, hole[2], z + h - t),
             (x - t / 2, z + t, x + t / 2, z + h - t), (hole[0] + t, z + h / 2 - t / 2, hole[2] - t, z + h / 2 + t / 2)]
    modern.bars(m, "gloss", rects, deep - .09, deep - .01, tint=NAVY)
    if sill:
        box(m, "stone", (hole[0] - .1, -.17, z - .14), (hole[2] + .1, -out + .01, z + .004), 0, 1.5, "f", tint=CREAM)
        wear.stain(m, "drip", x + m.rnd(-.25, .25), z - .13, m.rnd(.5, .9), min(m.rnd(.7, 1.3), 1.3 - .86 * (out > .05)), m.rnd(.35, .6), -out - .002)


def arched(m, x, z, bay, high, w, foot=.6, spring=1.3, stuff="stone", tint=ROSE, ring=CREAM, kind=None, deep=.3, y=-.04):
    """A bay of wall from x - bay / 2, z high by bay, with a round-headed window in it, a ring of stone about the window. 260 triangles."""
    hole = arch(w, spring, spring + w / 2, 12) + (x, z + foot)
    plate(m, stuff, [(x - bay / 2, z), (x + bay / 2, z), (x + bay / 2, z + high), (x - bay / 2, z + high)], deep, [hole], y=y, back=False, tint=tint)
    plate(m, "stone", arch(w + .44, spring + .12, spring + .12 + w / 2 + .22, 12) + (x, z + foot - .12), .07, [arch(w, spring, spring + w / 2, 12) + (x, z + foot)], y=y - .07, back=False, tint=ring)
    with m.at(x, y + deep - .03, z + foot):
        arch_glass(m, w, spring, kind or m.pick(KINDS))
        plate(m, "gloss", arch(w, spring, spring + w / 2, 12), .07, [arch(w - .15, spring - .075, spring - .15 + w / 2, 12) + (0, .075)], y=-.07, back=False, tint=NAVY)
        modern.bars(m, "gloss", [(-.035, .07, .035, spring + w / 2 - .06), (-w / 2 + .07, spring - .035, -.035, spring + .035), (.035, spring - .035, w / 2 - .07, spring + .035)], -.06, 0, tint=NAVY)


def arch_glass(m, w, spring, kind="blind", y=0., tone=1.):
    """One sheet with a round head, standing on the origin."""
    p = arch(w, spring, spring + w / 2, 12)
    u0, v0, u1, v1 = rooms.cell(m, kind)
    uv = np.stack([u0 + (u1 - u0) * (p[:, 0] / w + .5), v0 + (v1 - v0) * p[:, 1] / (spring + w / 2)], -1)
    n = len(p)
    whole = (-w / 2, 0, w / 2, spring + w / 2)
    m.put("atlas_rooms", np.stack([p[:, 0], np.full(n, y), p[:, 1]], -1), [(0, k, k + 1) for k in range(1, n - 1)], np.repeat([[0., -1, 0]], n, 0), uv, tint=tuple(tone * c for c in GLASS), fade=rooms.lot(m, whole))


def oriel(m, x, floors, skin, half=1.15, out=.55):
    """A bay of navy panels and glass hung on a wall through some floors, on a stepped foot of copper, under a hood that drains down the wall. 1,100 triangles for four floors."""
    path = [(x - half, 0.), (x - half, -out), (x + half, -out), (x + half, 0.)]
    low, top = floors[0] + .25, floors[-1] + 2.65
    for z in floors:
        strip(m, path, z + .85, z + 2.3, dataclasses.replace(skin, fin=.045), 1.15, "tower", 0)        # the posts end inside the navy belts
    for s in (-1, 1):                                                       # the corners, where two walls of glass meet
        a, b = sorted((x + s * (half - .09), x + s * (half + .055)))
        box(m, "gloss", (a, -out - .055, low), (b, -out + .09, top), .01, 3., tint=NAVY)
    cuts = [low, *[v for z in floors for v in (z + .85, z + 2.3)], top]
    for a, b in zip(cuts[::2], cuts[1::2]):
        belt(m, "gloss", path, a, b, .05, .12, NAVY, cut=3.)
    for z0, z1, share in ((low - .22, low + .004, .84), (low - .44, low - .218, .6), (low - .64, low - .438, .34)):
        box(m, "steel", (x - half * share, -out * share, z0), (x + half * share, 0, z1), 0, 2., "f", tint=COPPER)
    belt(m, "steel", path, top, top + .14, .12, .1, COPPER, cut=3.)
    a, b, c, e, z = x - half - .12, x + half + .12, x - half * .45, x + half * .45, top + .138
    m.quads("seam", [[(a, -out - .12, z), (b, -out - .12, z), (e, 0, z + .8), (c, 0, z + .8)]], tint=COPPER)
    m.put("seam", [(a, 0, z), (a, -out - .12, z), (c, 0, z + .8), (b, -out - .12, z), (b, 0, z), (e, 0, z + .8)], [(0, 1, 2), (3, 4, 5)], tint=COPPER)
    wear.stain(m, "drip", x, low - .6, .9, .52, .75, -.045, tint="#4f9481")
