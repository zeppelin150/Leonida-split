"""The resort at street level: glass fronts with the restaurant, the shops and the halls behind them, doors, awnings, back doors and what stands beside those."""
import numpy as np

from parts.mouldings import blocks
from parts.rooms import cell, lot, pane, slice_of
from parts.wear import band, stain
from shop.solids import panel

from .palacio_kit import CORAL, WHITE, cheeks, strip


def glassfront(m, x, w, h, room, lights=3, sill=0., transom=.62, door=False, tint=WHITE, deep=.16, tone=1.05):
    """A wide window about x with one of the big pictures behind it, a row of low lights over it. A door is its middle light, with a handle. 60 triangles."""
    low, high, x0, x1, y = sill, sill + h, x - w / 2, x + w / 2, deep
    share = min(1., w / (h + .5) / 2)
    place = slice_of(cell(m, room), (a := m.rnd(0, 1 - share)), a + share)
    cut, whole, rows = np.linspace(x0, x1, lights + 1), (x0, low, x1, high), [low + .1, high - transom, high]
    for a, b in zip(cut, cut[1:]):
        for r, s in zip(rows, rows[1:]):
            pane(m, place, a + .04, r + .03, b - .04, s - .03, whole, y + .05, tone)
    blocks(m, "smooth", [(c - .045, y - .05, low) for c in cut], [(c + .045, y + .06, high) for c in cut], "klr", tint)
    blocks(m, "smooth", [(x0, y - .03, r - .05) for r in (low + .05, high - transom, high - .03)], [(x1, y + .06, r + .05) for r in (low + .05, high - transom, high - .03)], "ktb", tint)
    if door:
        mid = cut[len(cut) // 2 - 1], cut[len(cut) // 2]
        blocks(m, "brass", [(mid[1] - .2, y - .11, .85)], [(mid[1] - .16, y - .07, 1.75)], "klr", "gold")
        blocks(m, "smooth", [(mid[0], y - .035, .08)], [(mid[1], y + .05, .32)], "kt", tint)
    return lot(m, whole)


def front(m, long, high, units, paint=CORAL, low=-.8, cut=3.):
    """A ground floor's wall from x = 0 with its glass fronts: units are (x, w, h, room, door)."""
    holes = [(x - w / 2, 0., x + w / 2, h) for x, w, h, *_ in units]
    panel(m, "stucco", [(0, low), (long, low), (long, high), (0, high)], holes, cut=cut, tint=paint)
    for (x, w, h, room, door), hole in zip(units, holes):
        cheeks(m, hole, .25, True)
        glassfront(m, x, w, h, room, 3 if w > 2 else 2, door=door)
    band(m, "splash", 0, long, 0, .7, .35, holes=holes)


def awning(m, x, z, w, out=1.3, drop=.7, paints=("#2f9fa0", "#efe9dc"), hem=.22):
    """Striped canvas over a shop's window. 60 triangles."""
    n = max(4, 2 * round(w / .5))
    at = np.linspace(x - w / 2, x + w / 2, n + 1)
    for k, (a, b) in enumerate(zip(at, at[1:])):
        mid = (a + b) / 2
        m.quads("canvas", [[(a, -out, z - drop), (b, -out, z - drop), (b, -.01, z), (a, -.01, z)]], tint=paints[k % 2])
        m.put("canvas", [(a, -out - .01, z - drop), (a, -out - .01, z - drop - hem * .6), (mid, -out - .01, z - drop - hem), (b, -out - .01, z - drop - hem * .6), (b, -out - .01, z - drop)],
              [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=paints[k % 2])
    for s in (-1, 1):
        q = [(x + s * w / 2, -.01, z), (x + s * w / 2, -out, z - drop), (x + s * w / 2, -.01, z - drop)]
        m.put("canvas", q, [(0, 1, 2)], tint=paints[0])


def service(m, x, w=3.2, h=3.2, tint="#8fa3a0", shut=.0):
    """A roller door for lorries: ribbed steel in a frame, scuffed at its foot."""
    n = 14
    z = np.linspace(shut * h, h, n + 1)
    line = [(y, v) for k in range(n) for y, v in ((.14, z[k]), (.10, (z[k] + z[k + 1]) / 2))] + [(.14, h)]
    m.both("steel", np.array([[(x - w / 2, y, v), (x + w / 2, y, v)] for y, v in line]), tint=tint)
    blocks(m, "steel", [(x - w / 2 - .12, -.05, 0), (x + w / 2, -.05, 0), (x - w / 2 - .12, -.05, h)], [(x - w / 2, .16, h), (x + w / 2 + .12, .16, h), (x + w / 2 + .12, .16, h + .35)], "klrtb", "#c9ccc6")
    stain(m, "soot", x, 0, w, .9, .3, y=.095) if shut == 0 else None


def bay(m, x, w, h, deep=4.5, tint="#b9b3a4"):
    """The dock behind a roller door that is not all the way down: bare walls, a strip lamp, two pallets of what the kitchen ordered."""
    a, b, c, h = x - w / 2 - .04, x + w / 2 + .04, deep, h + .04
    m.quads("stucco", [[(a, c, 0), (b, c, 0), (b, c, h), (a, c, h)], [(b, 0.1, 0), (b, 0.1, h), (b, c, h), (b, c, 0)], [(a, .1, 0), (a, c, 0), (a, c, h), (a, .1, h)], [(a, .1, 0), (b, .1, 0), (b, c, 0), (a, c, 0)],
                       [(a, .1, h), (a, c, h), (b, c, h), (b, .1, h)]], tint=tint)
    m.quads("stucco", [[(b, 0, 0), (b, 0, h), (b, .1, h), (b, .1, 0)], [(a, 0, 0), (a, .1, 0), (a, .1, h), (a, 0, h)], [(a, 0, h), (a, .1, h), (b, .1, h), (b, 0, h)]], tint=tint)
    blocks(m, "led", [(x - .8, deep * .5 - .08, h - .1)], [(x + .8, deep * .5 + .08, h - .02)], "klrb", "#fff4d8")
    for p, q, r in ((a + .8, 2., 1.1), (b - .8, 2.6, .7)):
        load(m, p, q, 0, 2 if r > 1 else 1)


def load(m, x, y, z=0., tiers=2):
    """A pallet of cartons, no two quite in line, with tape over their seams; now and then one is missing from the top. 130 triangles for two tiers."""
    blocks(m, "smooth", [(x - .55, y + v - .05, z) for v in (-.42, 0, .42)], [(x + .55, y + v + .05, z + .1) for v in (-.42, 0, .42)], "klrf", "#a98d68"), blocks(m, "smooth", [(x - .58, y - .49, z + .1)], [(x + .58, y + .49, z + .14)], "klrft", "#b79b74")
    for k in range(4 * tiers - m.pick((0, 1))):
        a, b, low = x + (.27 if k % 2 else -.27) + m.rnd(-.02, .02), y + (.22 if k % 4 > 1 else -.22) + m.rnd(-.02, .02), z + .145 + .4 * (k // 4)
        blocks(m, "smooth", [(a - .25, b - .2, low)], [(a + .25, b + .2, low + .395)], "klrft", m.pick(("#ab8c66", "#b99a72", "#a58560", "#d8d0c0")))
        blocks(m, "smooth", [(a - .03, b - .203, low + .28), (a - .03, b - .2, low + .39)], [(a + .03, b + .203, low + .397), (a + .03, b + .2, low + .398)], "kft", "#dccba2")


def backdoor(m, x, h=2.15, w=1., tint="#5f8f8c", step=.9):
    """A steel door on the wall with a lamp over it and a step before it."""
    blocks(m, "steel", [(x - w / 2, -.045, .12)], [(x + w / 2, 0, h)], "klrt", tint)
    blocks(m, "smooth", [(x - w / 2 - .09, -.06, 0), (x + w / 2, -.06, 0), (x - w / 2 - .09, -.06, h)], [(x - w / 2, 0, h), (x + w / 2 + .09, 0, h), (x + w / 2 + .09, 0, h + .1)], "klrtb", WHITE)
    blocks(m, "smooth", [(x - .8, -step, -.6)], [(x + .8, 0, .12)], "klrt", "#cfc6b4"), blocks(m, "steel", [(x + w / 2 - .16, -.09, 1.)], [(x + w / 2 - .12, -.045, 1.25)], "klrtb", "silver")
    blocks(m, "lamp", [(x - .09, -.16, h + .25)], [(x + .09, 0, h + .43)], "klrtb", "#fff1d0"), stain(m, "rustrun", x - .1, h + .25, .2, .5, .35)


def grille(m, x, z, w, h, n=8, tint="#c4c2b6"):
    """A louvred opening for the kitchen's air, with the soot over it."""
    at = np.linspace(z, z + h, n + 1)[:-1]
    m.quads("steel", [[(x - w / 2, .02, z), (x + w / 2, .02, z), (x + w / 2, .02, z + h), (x - w / 2, .02, z + h)]], tint="#2c2f30")
    m.quads("steel", [[(x - w / 2, -.07, v), (x + w / 2, -.07, v), (x + w / 2, .01, v + h / n * .8), (x - w / 2, .01, v + h / n * .8)] for v in at], tint=tint)
    blocks(m, "steel", [(x - w / 2 - .06, -.08, z - .06), (x + w / 2, -.08, z - .06), (x - w / 2, -.08, z + h), (x - w / 2, -.08, z - .06)],
           [(x - w / 2, 0, z + h + .06), (x + w / 2 + .06, 0, z + h + .06), (x + w / 2, 0, z + h + .06), (x + w / 2, 0, z)], "klrtb", tint)
    stain(m, "soot", x, z + h + 1.2, w * 1.3, 1.2, .3, flat=True)


def basewall(m, line, high, paint, low=-.9):
    """The foot of a wall going round corners: a band of another paint."""
    strip(m, "stucco", line, low, high, paint)
