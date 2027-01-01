"""Roofs for people who get their tin one sheet at a time: odd sheets over rough poles, weighed down with whatever is heavy."""
import math

import numpy as np

from parts import gardens, rooftop, roofs
from shop.solids import beam, box, rod, tube

from .pearl_base import FLOOR

OLD, BARE = (("rust", None, .3), ("seam", "#85837a", .3)), "#a3a49d"      # other sheets among the good ones; tin that was never painted


def tin(tint="#a9aaa4", mix=OLD, trim="silver", age=.7, under="umber", sheet=.95, long=3.4, pitch=.21, **how):
    """Corrugated sheets for roofs.gable, roofs.shed and lean. mix: odd ones among them, as (stuff, paint, share)."""
    return roofs.Style("corrugated", tint=tint or BARE, trim=trim, under=under, age=age, plain=True,
                       how=dict(stuff="seam", pitch=pitch, high=.012, sheet=sheet, long=long, mix=mix, ragged=.08, **{"under": "foot", **how}))


def lean(m, x0, x1, y0, y1, high, low, style, posts=(), over=.3, post="bare", tint=None, gap=.95, raft="bare", beamy=None):
    """A roof from the wall at y0 and height high down to low over the porch's posts at y1, up from the floor. One looks up at rough rafters and the sheets
    themselves. posts are their places along x. Gives the slope's corners."""
    a, b, out = FLOOR + high, FLOOR + low, 1 if y1 > y0 else -1
    y0 -= .035 * out                             # its head goes into the wall
    k = (a - b) / abs(y1 - y0)
    ends = [(x1 + .22, y1 + out * over, b - k * over), (x0 - .22, y1 + out * over, b - k * over), (x0 - .22, y0, a), (x1 + .22, y0, a)]
    p = ends if out > 0 else [ends[1], ends[0], ends[3], ends[2]]
    roofs.cover(m, style.finish, p, style.tint, age=style.age, **{**style.how, "under": False, "ragged": .0})
    underside(m, p, style.how["sheet"])
    for x in np.linspace(x0 + .03, x1 - .03, max(2, round((x1 - x0) / gap) + 1)):
        rod(m, raft, (x, y0, a - .075), (x + m.rnd(-.03, .03), y1 + out * (over - .08), b - k * (over - .08) - .075), .042, 6, tint=tint, vary=.12)
    line = beamy or y1 - out * .0
    beam(m, raft, (x0 - .1, line, b - .17), (x1 + .1, line, b - .17), .1, .12, bevel=.006, cut=3., tint=tint, vary=.06)
    for x in posts:
        beam(m, post, (x, line, FLOOR - .25), (x + m.rnd(-.015, .015), line, b - .22), .1, .1, up=(0, 1, 0), bevel=.008, cut=2., tint=tint, vary=.08)
    return p


def underside(m, corners, sheet, wave=.19):
    """The sheets seen from under the porch: one wavy net, a shade from sheet to sheet, close under the real ones."""
    with roofs.laid(m, corners) as flat:
        (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
        for a in np.arange(x0, x1, sheet):
            x = np.linspace(a, min(a + sheet, x1), 25)
            n = np.stack([-np.sin(x * 2 * math.pi / wave) * .42, 0 * x, -np.ones(25)], -1)
            p = [np.stack([x, np.full(25, y), .009 * np.cos(x * 2 * math.pi / wave) - .022], -1) for y in (y1, y0)]
            n /= np.linalg.norm(n, axis=1, keepdims=True)
            m.grid("seam", p, [n, n], tint=m.pick(("#9c9a92", "#8c7a68", "#a8a79e", "#7d5a44")), vary=.08)
        out, into = [[(x0 + e, y0 + e), (x1 - e, y0 + e), (x1 - e, y1 - e), (x0 + e, y1 - e)] for e in (-.0015, .003)]
        low, top = -.034, .03
        for k in range(4):                                         # the gap between the two closed by a lip round the sheets' edge that one sees from every side
            a, b, c, d = out[k], out[k - 3], into[k - 3], into[k]
            m.quads("rust", [[(*a, low), (*b, low), (*b, top), (*a, top)], [(*c, low), (*d, low), (*d, top), (*c, top)],
                             [(*a, top), (*b, top), (*c, top), (*d, top)], [(*d, low), (*c, low), (*b, low), (*a, low)]])


def put(m, corners, things):
    """Things lying on a slope against the wind. things are (kind, along, up), shares of its width and height; kind: tyre, block, rock, anchor or plank."""
    with roofs.laid(m, corners) as flat:
        (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
        for kind, u, v in things:
            with m.at(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, .028 * (kind not in FLUSH), turn=m.rnd(-25, 25) * (kind not in FLUSH)):
                WEIGHTS[kind](m)


def _rock(m):
    with m.at(0, 0, .05):
        gardens.stone(m, (0, 0, 0), .17, tint="bone")


FLUSH = ("patch", "black", "vent")
WEIGHTS = dict(tyre=lambda m: rooftop.tyre(m, plain=True), block=lambda m: box(m, "cinder", (-.2, -.1, 0), (.2, .1, .19), bevel=.008), rock=_rock,
               plank=lambda m: beam(m, "dock", (-1.1, 0, .03), (1.1, .05, .03), .2, .05, bevel=.004, tint="silver"),
               patch=lambda m: rooftop.patch(m, w=1., h=.8, on="corrugated"), black=lambda m: rooftop.patch(m, "tar", 1.1, .8, on="corrugated"),
               vent=lambda m: rooftop.vent(m, .5, .05, on="corrugated"))


def tied(m, corners, shares, drop=.55, over=None):
    """Ropes thrown over the roof with stones on their ends: from the ridge down the slope, over the eave and hanging."""
    c, n = np.asarray(corners, float), roofs.normal(corners) * .035
    for u in shares:
        foot, top = c[0] + (c[1] - c[0]) * u + n, c[3] + (c[2] - c[3]) * u + n
        out = foot + (foot - top) / math.dist(foot, top) * .05
        end = out - (0, 0, drop + m.rnd(-.1, .12))
        tube(m, "rope", [top, top + (foot - top) * .5, foot, out - (0, 0, .03), end], .013, 5, end="none")
        with m.at(*end):
            box(m, "cinder", (-.1, -.2, -.19), (.1, .2, 0), bevel=.008) if m.chance(.4) else gardens.stone(m, (0, 0, -.1), .14, tint="silver")


def poles(m, corners, ups=(.25, .6), tint=None):
    """Long poles laid across a roof and wired down."""
    with roofs.laid(m, corners) as flat:
        (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
        for v in ups:
            y = y0 + (y1 - y0) * v
            rod(m, "bare", (x0 + .1, y, .06), (x1 - .1, y + m.rnd(-.06, .06), .06), .035, 6, tint=tint, vary=.1)


def pitched(m, x0, x1, front, ridge, back, style, over=.35, side=.3):
    """Two slopes that needn't match, meeting over a ridge along x. front, ridge and back are (y, height above the floor). Gives the corners of both."""
    out = []
    (yr, zr), top = ridge, FLOOR + ridge[1] + style.thick
    for s, (y, z) in ((1, front), (-1, back)):
        k = (zr - z) / abs(y - yr)
        a, b = (x1 + side, x0 - side) if s > 0 else (x0 - side, x1 + side)
        low = FLOOR + z + style.thick - over * k
        p = [(a, y + s * over, low), (b, y + s * over, low), (b, yr, top), (a, yr, top)]
        roofs.dress(m, style, p, k, over, .14)
        for x in (a, b):
            roofs.barge(m, (x, y + s * over, low), (x, yr, top), style, math.copysign(1, x - (x0 + x1) / 2), .14)
        out.append(p)
    roofs.cap(m, style.finish, (x0 - side - .02, yr, top), (x1 + side + .02, yr, top), roofs.normal(out[0]), roofs.normal(out[1]), style.cap or style.tint)
    return out
