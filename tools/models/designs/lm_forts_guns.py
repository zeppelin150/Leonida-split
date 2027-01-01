"""Old guns for the forts: a bottle-shaped one of the sixties and a slimmer one before it, on iron carriages that swing on rails, and what lies about them."""
import functools
import math

import numpy as np

from shop.mesh import Model
from shop.solids import beam, box, lathe, plate, rod

BLACK, RUST, SLIDE, IRON_ = "#2f3130", "#6a4433", "#57382b", "#37322f"
BOTTLE = [(0, -1.52), (.16, -1.5), (.3, -1.4), (.38, -1.2), (.405, -.9), (.4, -.5), (.35, -.1), (.27, .4), (.215, 1.0), (.19, 1.7), (.19, 1.78), (.175, 1.8), (.1, 1.8), (.095, 1.2), (0, 1.2)]
SLIM = [(0, -1.62), (.07, -1.6), (.1, -1.52), (.08, -1.43), (.2, -1.38), (.31, -1.28), (.32, -1.05), (.3, -1.02), (.3, -.35), (.265, -.3), (.255, .25), (.225, .3), (.175, 1.35), (.2, 1.5), (.215, 1.58), (.2, 1.64), (.1, 1.64), (.095, 1.1), (0, 1.1)]


@functools.lru_cache(None)
def _kit(kind, mount, seg):
    """One gun with its muzzle to -y (out through the wall), its axis 1.35 above the floor on a carriage, .4 if it lies on timbers."""
    m = Model(f"gun {kind} {mount}", 5)
    axis, paint = {"barbette": 1.72, "casemate": 1.28, "lying": .5}[mount], "#8d7f76" if mount == "lying" else BLACK
    stuff, seg = ("rust", 18) if mount == "lying" else ("iron", seg)
    with m.at(0, .35, axis, tip=90 if mount == "lying" else 87):
        lathe(m, stuff, BOTTLE if kind == "bottle" else SLIM, seg=seg, limit=35, tint=paint)
    for s in (-1, 1):
        rod(m, stuff, (s * .28, .25, axis - .02), (s * .52, .25, axis - .02), .075, 8, tint=paint)
    if mount != "lying":
        _carriage(m, axis, mount == "barbette")
    return m


def _carriage(m, axis, fine):
    """Two cheeks of riveted iron on a slide of two long beams, rollers under both its ends, a screw under the breech that lifts it. fine: with its bolts, for those out in the open."""
    base = .52 if axis > 1.5 else .3
    for s in (-1, 1):
        x = s * .44
        cheek(m, x, s, base, axis, fine)
        beam(m, "iron", (x, -1.25, base + .14), (x, 2.55, base + .3), .12, .26, bevel=.012, tint=SLIDE)
        for y in (-1.0, 2.35):
            rod(m, "iron", (x * .9 - .06, y, base * .5), (x * .9 + .06, y, base * .5), base * .5 - .01, 16, tint="#4a3a33")
            rod(m, "iron", (x * .9 - .075, y, base * .5), (x * .9 + .075, y, base * .5), base * .17, 8, tint=SLIDE)
            box(m, "iron", (x + s * .01, y - .08, base * .5 - .07), (x + s * .05, y + .08, base + .1), 0, tint=SLIDE)
        for y in (-.9, .1, 1.1, 2.1) if fine else ():
            bolt(m, x + s * .06, y, base + .2 + .042 * y, s, .028)
    for y in (-1.15, .6, 2.45):
        beam(m, "iron", (-.44, y, base + .12), (.44, y, base + .12), .16, .14, bevel=0, tint=SLIDE)
    rod(m, "iron", (-.62, .85, base + .42), (.62, .85, base + .42), .035, 7, tint="#4a3a33")
    rod(m, "iron", (0, 1.22, base + .2), (0, 1.22, axis - .3), .045, 8, tint="#4a3a33")


def bolt(m, x, y, z, s, r):
    """The head of a bolt on an upright face that looks along x to s."""
    rod(m, "iron", (x - s * .004, y, z), (x + s * .016, y, z), r, 6, tint="#5a483e")


def cheek(m, x, s, base, axis, fine):
    """One side of a carriage: a plate that climbs in a curve to the gun's trunnion, stiffened by a flange all round and two ribs."""
    u = np.linspace(0, 1, 4)
    back = [(1.25 - .8 * a, base + .52 + (axis - .5 - base) * a ** 1.7) for a in u]
    q = [(-.55, base + .3), (1.35, base + .3), *back, (.32, axis + .12), (.16, axis + .12), (.03, axis + .02), (-.16, axis - .3), (-.42, base + .55)]
    with m.at(x, 0, 0, turn=90):
        plate(m, "iron", np.array(q), .035, y=-.0175, tint=IRON_)
    for a, b in zip(q, q[1:] + q[:1]):
        beam(m, "iron", (x + s * .028, *a), (x + s * .028, *b), .07, .03, bevel=0, cut=9, tint="#45403c")
    for y0, y1, top in ((.24, .1, axis - .14), (.24, .85, base + .74 + .1 * (axis - base))):
        beam(m, "iron", (x + s * .03, y0, axis - .14), (x + s * .03, y1, base + .36), .05, .035, bevel=0, cut=9, tint="#45403c")
    lathe_cap(m, x, s, axis)
    for y, z in ((-.3, base + .42), (.25, base + .42), (.8, base + .42)) if fine else ():
        bolt(m, x + s * .018, y, z, s, .03)


def lathe_cap(m, x, s, axis):
    """The strap over the trunnion, and the trunnion's own round end."""
    t = np.radians(np.linspace(0, 180, 5))
    line = [(x + s * .02, .25 + .1 * math.cos(a), axis + .02 + .1 * math.sin(a)) for a in t]
    for a, b in zip(line, line[1:]):
        beam(m, "iron", a, b, .06, .025, bevel=0, cut=9, end="none", tint="#45403c")


def gun(m, x, y, z=0., turn=0., kind="bottle", mount="barbette", seg=14):
    """A gun whose muzzle looks to -y before it is turned. 1,500 triangles, 500 lying."""
    m.place(_kit(kind, mount, seg), [(x, y, z, turn)], shift=False, vary=.06)


def rails(m, x, y, z, radii=(1.1, 2.45), a=20., b=160., turn=0., wide=.11, bed=True):
    """Iron rails let into stone on which a gun's carriage swung, parts of circles about x, y from a to b degrees."""
    with m.at(x, y, z, turn=turn):
        for r in radii:
            n = max(5, round(r * math.radians(b - a) / .35))
            t = np.radians(np.linspace(a, b, n + 1))
            c = np.stack([np.cos(t), np.sin(t)], -1)
            for lo, hi, h, stuff, tint in ((r - .28, r + .28, .02, "stone", "#a39e94"), (r - wide / 2, r + wide / 2, .045, "iron", RUST))[1 - bed:]:
                p = np.array([np.insert(c * s, 2, d, axis=1) for s, d in ((hi, 0), (hi, h), (lo, h), (lo, 0))])
                for i, way in ((0, 1), (1, 0), (2, -1)):
                    nrm = np.broadcast_to((0., 0, 1), (2, n + 1, 3)) if way == 0 else np.broadcast_to(np.insert(c * way, 2, 0, axis=1), (2, n + 1, 3))
                    m.grid(stuff, p[i:i + 2], nrm, p[i:i + 2, :, :2], tint=tint, vary=.05)
                for e, s in ((0, 1), (n, -1)):
                    q = [(*(c[e] * (r - wide / 2)), 0), (*(c[e] * (r + wide / 2)), 0), (*(c[e] * (r + wide / 2)), .045), (*(c[e] * (r - wide / 2)), .045)][::s]
                    m.quads("iron", [q], tint=RUST)
        rod(m, "iron", (0, 0, -.02), (0, 0, .16), .09, 9, tint=RUST)


def balls(m, x, y, z=0., n=4, r=.12, turn=0., tint=BLACK):
    """A heap of shot, n along each side of its foot."""
    with m.at(x, y, z, turn=turn):
        for k in range(n):
            for i in range(n - k):
                for j in range(n - k):
                    lathe(m, "iron", [(0, -r), (r * .71, -r * .71), (r, 0), (r * .71, r * .71), (0, r)], (i - (n - k - 1) / 2) * 2 * r, (j - (n - k - 1) / 2) * 2 * r, r + k * r * 1.42, 7, limit=90, tint=tint, vary=.1)
        for s in (-1, 1):
            beam(m, "bare", (s * n * r, -n * r, .04), (s * n * r, n * r, .04), .07, .09, bevel=0), beam(m, "bare", (-n * r, s * n * r, .04), (n * r, s * n * r, .04), .07, .09, bevel=0)
