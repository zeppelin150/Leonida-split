"""The iron of a reef light: eight legs on screw piles that lean together, rings and tie rods between them, the gallery and the lantern on top.

Heights are those of kit_outer.py: deck at 9.3, gallery at 33.5, the light itself at 34.9, where the walkthrough's turning beams come from.
"""
import math
from contextlib import contextmanager

import numpy as np

from parts import docks, fittings, lamps
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import cross, unit
from shop.solids import beam, box, floor, lathe, rod, tube

LOW, DECK, TOP, PEAK = -9., 9.3, 33.5, 38.
RUST, DEEP = "#8c5632", "#41261a"


class Plan:
    """Where the legs stand. ways are their directions in plan, far(z) how far out they are at a height."""

    def __init__(self, ways, profile):
        self.ways, self.profile = [np.array(w, float) for w in ways], np.array(profile, float).T

    def far(self, z):
        return float(np.interp(z, *self.profile))

    def at(self, k, z, more=0.):
        return np.append(self.ways[k % len(self.ways)] * (self.far(z) + more), z)

    def ring(self, z, more=0.):
        return [self.at(k, z, more) for k in range(len(self.ways))]


OCTAGON = [(math.cos(math.radians(22.5 + 45 * k)), math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
SQUARE = [(1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0)]


@contextmanager
def rusting(m, much=.5, foot=None, size=.9, seed=3, joints=()):
    """Whatever is drawn inside loses its paint in blotches, more of it below the height foot, where the spray gets, and at the heights of the joints."""
    old = {stuff: len(pile.p) for stuff, pile in m.piles.items()}
    yield m
    for stuff in [s for s in m.piles if s not in ("glass", "lamp", "led") and not s.startswith("atlas")]:
        pile = m.piles[stuff]
        for k in range(old.get(stuff, 0), len(pile.p)):
            p = pile.p[k]
            bare = noise(p, size, seed) * .65 + noise(p, size * .3, seed + 1) * .35
            need = 1 - much if foot is None else 1 - much - .28 * np.clip((foot - p[:, 2]) / 4, -.4, 1)
            for z in joints:
                need = need - .17 * np.exp(-((p[:, 2] - z + .12) / .3) ** 2)
            how = np.clip((bare - need) / .1, 0, 1)[:, None]
            dark = np.clip((bare - need - .18) / .2, 0, 1)[:, None]
            pile.c[k][:, :3] = pile.c[k][:, :3] * (1 - how) + (light(RUST) * (1 - dark) + light(DEEP) * dark) * how


def collar(m, at, way, r, tint, half=.17, seg=6, out=.07):
    """Two flanges bolted together, where one length of leg ends and the next begins and everything else is fastened."""
    side = unit(cross(way, (way[1], -way[0], .01)))
    sleeve = [(r * .86, -half), (r + .03, -.04), (r + out, -.035), (r + out, .035), (r + .03, .04), (r * .86, half)]          # its ends run into the leg, corners too
    with m.facing(at, side, cross(way, side)):
        lathe(m, "steel", sleeve if 0 < at[2] < 11 else [(r, -.06), (r + out, 0), (r, .06)], seg=seg, limit=100, tint=tint)          # from below nobody tells the difference


def legs(m, plan, stops, tint, r=(.17, .1), cut=1.6):
    """Each leg, length by length, thinner from storey to storey."""
    fat = np.linspace(*r, len(stops) - 1)
    for k in range(len(plan.ways)):
        for a, b, q in zip(stops, stops[1:], fat):
            p, e = plan.at(k, a), plan.at(k, b)
            rod(m, "steel", p, e, q, 8, cut, "none", tint=tint, vary=.04)
            if b < stops[-1]:
                collar(m, e, unit(e - p), q, tint)


def screws(m, plan, z, tint="#5a3a2c"):
    """The broad iron discs that carry the legs on the coral."""
    for p in plan.ring(z):
        lathe(m, "iron", [(0, -.14), (.72, -.12), (.72, -.06), (.3, .04), (.2, .3)], *p, seg=10, limit=50, tint=tint)


def rings(m, plan, stops, tint, r=.07, spokes=None):
    """Level struts from leg to leg, and from every leg to a collar on the stair tube (spokes: its radius at a height)."""
    n = len(plan.ways)
    for z in stops:
        ring, tube_ = plan.ring(z), spokes(z) if spokes else 0
        for a, b in zip(ring, ring[1:] + ring[:1]):
            rod(m, "steel", a, b, r, 6, 3.2, "none", tint=tint, vary=.05)
        if spokes:
            lathe(m, "steel", [(tube_ - .02, z - .12), (tube_ + .06, z - .12), (tube_ + .06, z + .12), (tube_ - .02, z + .12)], seg=16, limit=40, tint=tint)
            for k in range(n):
                p = ring[k]
                rod(m, "steel", p, np.append(unit(p[:2]) * tube_, z), r * .62, 5, 9, "none", tint=tint, vary=.05)


def ties(m, plan, stops, tint, r=.022, skip=()):
    """Crossed rods in every bay, each with a tightener where they meet. skip: bays (storey, side) whose rods have rusted away."""
    for s, (a, b) in enumerate(zip(stops, stops[1:])):
        for k in range(len(plan.ways)):
            if (s, k) in skip:
                continue
            p, q, p2, q2 = plan.at(k, a), plan.at(k + 1, a), plan.at(k, b), plan.at(k + 1, b)
            out = unit(cross(q - p, p2 - p)) * r * 1.2
            for e, f, side in ((p, q2, 1), (q, p2, -1)):
                e, f = e + out * side, f + out * side
                rod(m, "steel", e, f, r, 4, 5., "none", tint=tint)
                way = unit(f - e)
                mid = e + (f - e) * .38
                rod(m, "steel", mid - way * .16, mid + way * .16, r * 2.3, 4, tint=tint)


def growing(m, plan, water, high, r):
    """Weed, barnacles and slime round every leg."""
    for k in range(len(plan.ways)):
        docks.growth(m, 0, 0, r, water, high, way=[plan.at(k, z) for z in (-4., 4.)], rough=.05)


# the top ------------------------------------------------------------------------------------------------------

def gallery(m, shape, tint, z=TOP, high=1.05, bars=3):
    """An iron floor over brackets, and a rail. shape: its corners, counter-clockwise."""
    q = np.asarray(shape, float)
    floor(m, "tread", q, z + .25, tint="#54504a")
    floor(m, "iron", q, z + .12, flip=True, tint=tint)
    for a, b in zip(q, np.roll(q, -1, 0)):
        with m.along(a, b):
            long = math.dist(a, b)
            beam(m, "steel", (-.02, -.03, z + .17), (long + .02, -.03, z + .17), .07, .2, bevel=.008, tint=tint)
            n = max(2, round(long / .95))
            for k in range(n):
                beam(m, "steel", (long * k / n, .03, z + .25), (long * k / n, .03, z + .25 + high), .045, .045, (0, 1, 0), 0, end="none", tint=tint)
            for h in np.linspace(high, high / bars, bars):
                rod(m, "steel", (0, .03, z + .25 + h), (long, .03, z + .25 + h), .026 if h == high else .014, 6, end="none", tint=tint)


def brackets(m, plan, r0, r1, tint, z=TOP, n=8, drop=1.2, first=0.):
    """Bent irons under the gallery, from the stair tube out to its rim."""
    for k in range(n):
        a = math.radians(first + 360 * k / n)
        c, s = math.cos(a), math.sin(a)
        line = [(r0 + (r1 - r0) * t, z + .05 - drop * (1 - t) ** 2.2) for t in np.linspace(0, 1, 6)]
        for (u, h), (v, g) in zip(line, line[1:]):
            beam(m, "steel", (u * c, u * s, h), (v * c, v * s, g), .05, .07, bevel=0, cut=9, end="none", tint=tint)
        rod(m, "steel", (r0 * c, r0 * s, z + .05), (r1 * c, r1 * s, z + .05), .03, 5, end="none", tint=tint)


def lantern(m, tint, hat, r=1.38, seg=10, z=TOP + .25, pointed=True):
    """Glass all round the great lens, between leaning bars, and the hat with its vent ball and its rod. The lens is at 34.9."""
    sill, head, first = z + .42, TOP + 2.82, 180 / seg
    lathe(m, "steel", [(r + .07, z), (r + .07, sill - .08), (r + .12, sill - .05), (r + .12, sill), (r - .05, sill), (r - .05, z)], seg=seg, limit=10, first=first, tint=tint)
    a = np.radians(first + np.arange(seg + 1) * 360 / seg)
    low, high = (np.stack([r * np.cos(a), r * np.sin(a), np.full(seg + 1, h)], -1) for h in (sill, head))
    for k in range(seg):
        m.quads("glass", [[low[k], low[k + 1], high[k + 1], high[k]]], tint="#a9c0c0", fade=.2)
        beam(m, "steel", low[k], high[k], .05, .06, up=low[k] * (1, 1, 0), bevel=0, end="none", tint=tint)
        e = (low[k] * .5 + high[k] * .5, low[k + 1] * .5 + high[k + 1] * .5)
        beam(m, "steel", *e, .04, .035, bevel=0, end="none", tint=tint)
    with m.at(0, 0, z):
        lathe(m, "iron", [(.5, 0), (.5, .05), (.2, .1), (.18, .2), (.5, .26)], seg=12, limit=40, tint="#3a3d3f")
    lamps.lens(m, 0, 0, z + .26, .66, 1.5, 16, 8)
    _hat(m, hat, r, seg, first, head, pointed)


def _hat(m, tint, r, seg, first, z, pointed):
    peak = PEAK - .95
    mid = [(1.05, z + (peak - z) * .42)] if pointed else [(r * .9, z + (peak - z) * .62), (.7, z + (peak - z) * .9)]
    lathe(m, "iron", [(0, z - .01), (r + .05, z - .01), (r + .34, z - .05), (r + .36, z + .03), *mid, (.2, peak), (.13, peak + .05), (.13, peak + .12), (.24, peak + .25), (.24, peak + .36), (.12, peak + .48),
                      (.03, peak + .52), (0, peak + .52)], seg=seg * 2 if not pointed else seg, limit=12 if pointed else 40, first=first, tint=tint)
    for k in range(seg * pointed):
        t = math.radians(first + 360 * k / seg)
        line = [(r + .35, z + .04), *mid, (.2, peak)]
        tube(m, "steel", [(u * math.cos(t), u * math.sin(t), h + .015) for u, h in line], .022, 4, end="none", tint=tint)
    rod(m, "steel", (0, 0, peak + .5), (0, 0, PEAK + .55), .016, 5, taper=.4, tint="silver")
    fittings.bolts(m, [(0, -.24, peak + .3)], plain=True)


def solar(m, x, y, z, turn, tilt=28, cols=2, w=.68, h=1.3):
    """Panels on a frame of bright new aluminium, by far the youngest thing out here."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            beam(m, "steel", (s * w * cols * .4, -.3, 0), (s * w * cols * .4, -.3, .9), .05, .05, (0, 1, 0), 0, tint="silver")
            beam(m, "steel", (s * w * cols * .4, .5, 0), (s * w * cols * .4, .5, .45), .05, .05, (0, 1, 0), 0, tint="silver")
        with m.at(0, .1, .68, tip=-tilt):
            for k in range(cols):
                u = (k - (cols - 1) / 2) * w
                box(m, "steel", (u - w / 2 + .01, -h / 2, 0), (u + w / 2 - .01, h / 2, .035), bevel=.004, tint="silver")
                box(m, "gloss", (u - w / 2 + .035, -h / 2 + .025, .03), (u + w / 2 - .035, h / 2 - .025, .0375), bevel=0, hide="b", tint="#18233a")
