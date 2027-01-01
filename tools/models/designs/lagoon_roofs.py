"""Roofs for the villas and clubs by the water. Palm leaf comes from parts/thatch.py; here stands what the shared parts don't have: a pointed thatch over any
rectangle, a cloth thrown over a sunken one, a slatted roof, canvas sails, shakes that are folded over a hip."""
import math

import numpy as np

from parts import cloth, fittings, roofs, thatch
from parts.roofs_small import POLE                                   # noqa: F401
from parts.thatch import bell, between, courses, mended, roll          # noqa: F401  the designs take them from here
from shop import letters
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import unit
from shop.solids import beam, floor, rod, tube


def pointed(m, box_, z, rise, over=.55, ridge=.15, tint=None, gap=.74, frame=3, sticks=0.):
    """A hipped or pointed thatch over the house (x0, y0, x1, y1) whose beams are at z, its ridge along y. About 3,000 triangles over five metres
    by four."""
    x0, y0, x1, y1 = box_
    w, d, mid = x1 - x0, y1 - y0, np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0])
    k = rise / (w / 2)
    low, top, ex, ey = z + .12 - over * k, z + .12 + rise, w / 2 + over, d / 2 + over
    c = np.array([(ex, ey, low), (-ex, ey, low), (-ex, -ey, low), (ex, -ey, low)]) + mid
    ends = np.array([(0, ridge / 2, top), (0, -ridge / 2, top)]) + mid
    heads = [(ends[0], ends[0]), (ends[0], ends[1]), (ends[1], ends[1]), (ends[1], ends[0])]
    ways = []
    for j, (left, right) in enumerate(heads):
        a, b = c[j], c[(j + 1) % 4]
        foot = np.linspace(a, b, max(3, round(math.dist(a, b) / gap)) + 1)
        courses(m, foot, np.linspace(left, right, len(foot)), tint, frame=frame)
        ways.append(unit(np.cross(b - a, left - a)))
    for j in range(4):
        end = heads[j][0]
        roll(m, between(c[j] + (end - c[j]) * .03, end), ways[j - 1], ways[j], .22, .1, tint, ends="a")
    roll(m, between(ends[1] - (0, .12, 0), ends[0] + (0, .12, 0)), ways[1], ways[3], .34, .15, tint, sticks)


class Sunk(thatch.Sunk):
    """The sunken roof with a cloth over its hole."""

    def over(self, s, x, climb, off):
        """Points on a cloth thrown over the ridge: a share climb of the way up the slope s, and beyond 1 down the other side. It clears the bundles on top."""
        near, x = climb <= 1, np.asarray(x, float)
        top = np.clip(1.15 - np.abs(climb - 1) / .2, 0, 1)[:, None]
        at = np.where(near[:, None], self.spot(s, x, climb), self.spot(-s, x, 2 - climb))
        way = np.where(near[:, None], self.out[s < 0], self.out[s > 0]) * (1 - top) + top * (0, 0, 1)
        return at + unit(way) * (np.reshape(off, (-1, 1)) + .3 * top)

    def banner(self, m, s, x, climb, layers, w, h, turn=0., off=.11):
        """A painted cloth w by h, its middle at x and climb as in over, turned so many degrees and roped down by its corners. layers: as letters.flat has them."""
        def spot(q):
            p = q @ letters.spin(math.radians(turn))
            return self.over(s, x - s * p[:, 0], climb + p[:, 1] / self.long, off + .035 * np.sin(p[:, 0] * 4.6 + p[:, 1] * 2.7) + .03 * np.sin(p[:, 1] * 5.3 - p[:, 0] * 2))
        side, up = np.array([(.004, 0), (0, .004)])
        cuts = [np.array([(k, -h / 2), (k, h / 2)]) for k in np.arange(-w / 2, w / 2, .3)[1:]] + [np.array([(-w / 2, k), (w / 2, k)]) for k in np.arange(-h / 2, h / 2, .3)[1:]]
        grime = lambda q: .72 + .36 * noise(np.column_stack([q, q[:, :1] * 0]), .9, 4)[:, None]
        letters.flat(m, "canvas", layers, cuts=cuts, tone=grime, over=lambda q: (spot(q), unit(np.cross(spot(q + side) - spot(q - side), spot(q + up) - spot(q - up)))))
        for p in spot(np.array([(a * w / 2, b * h / 2) for a in (-1, 1) for b in (-1, 1)]) * .99):
            foot = self.spot(1 if p[1] > 0 else -1, p[0], 0, .1)[0]
            rod(m, "rope", p, foot, .008, 4, end="none", tint="white"), rod(m, "rope", foot, foot - (0, 0, .9), .008, 4, end="none", tint="white")


def ceiling(m, outline, z, stuff="bare", tint=None):
    """Boards over a room, seen from below."""
    floor(m, stuff, outline, z, cut=1.6, flip=True, tint=tint)


def pergola(m, x0, y0, x1, y1, z, posts=(), run="x", gap=.2, stuff="paint", tint="white", slat=(.045, .12), over=.25, beams=None, foot=1.5):
    """A slatted roof: two or three beams, and slats on edge across them. posts are (x, y) to stand under it. run is the way the slats lie. 20 triangles a slat."""
    look, along = dict(tint=tint, vary=.05), run == "x"
    (a0, a1), (b0, b1) = ((x0 - over, x1 + over), (y0 - over, y1 + over))[:: 1 if along else -1]          # the slats' length, and the beams'
    put = lambda a, b, z_: (a, b, z_) if along else (b, a, z_)
    for x, y in posts:
        beam(m, stuff, (x, y, foot), (x, y, z - .2), .12, .12, up=(0, 1, 0), bevel=.008, **look)
    for at in beams or (a0 + over, a1 - over):
        beam(m, stuff, put(at, b0, z - .1), put(at, b1, z - .1), .09, .2, bevel=.006, **look)
    for c in np.arange(b0 + over + gap / 2, b1 - over, gap):
        beam(m, stuff, put(a0, c, z + slat[1] / 2), put(a1, c, z + slat[1] / 2), slat[0], slat[1], bevel=0, cut=3, **look)


SHAKES = ("#dcd5ca", "#d3c8b8", "#c9bba8", "#bfae98", "#b3a594", "#9d8f80")          # the greys and browns that roofs_more.shake mixes


def cut_hip(m, low, top, style, z=0.):
    """Four slopes from the eaves (x0, y0, x1, y1, height) up to a level edge (the same) that something stands on, with boards over the hips. Gives the planes."""
    corners = lambda b: np.array([(b[2], b[3], b[4]), (b[0], b[3], b[4]), (b[0], b[1], b[4]), (b[2], b[1], b[4])], float)
    c, t = corners(low), corners(top)
    planes = [[c[j], c[(j + 1) % 4], t[(j + 1) % 4], t[j]] for j in range(4)]
    for p in planes:
        way = unit(p[1] - p[0]) * .07                       # a covering ends a little short of the hip, or its lifted edges come through the boards
        style.lay(m, [p[0] + way, p[1] - way, p[2] - way, p[3] + way])
    roofs.eaves(m, c, .19, tint=style.trim, **style.edge)
    for j in range(4):
        way = unit(t[j] - c[j])
        head = t[j] - way * .09 / np.abs(way[:2]).max()                    # it ends in the side of what stands on the roof
        sides = [(roofs.normal(planes[k]), unit(c[other % 4] - c[j])) for k, other in ((j - 1, j + 3), (j, j + 1))]
        _hip(m, c[j], head, sides, style.tint)
        beam(m, "bare", c[j] + way * .14, head, .24, .07, up=sides[0][0] + sides[1][0], bevel=0, cut=9, tint=style.tint)       # this and the next shut the joint
        m.quads("bare", [c[j] + np.array([(0, 0, 0), sides[0][1] * .18, way * .2, sides[1][1] * .18]) - (0, 0, .015)], tint=style.tint)       # for those under the eaves
    return planes


def _hip(m, foot, head, slopes, tint, wide=.17, lift=.12, edge=.1, low=.68, step=.4):
    """Shakes in pairs over a hip, from the eave up, each pair over the heads of the one below, their edges going down to the covering so that nobody looks in
    under them. At the eave, where the covering has only begun to pile up, the first ones lie at low of lift. slopes: of the one on the left and the one on
    the right its outward way and the way its eave runs from this corner. 12 triangles a pair."""
    way, long = unit(head - foot), float(np.linalg.norm(head - foot))
    peak, count = (slopes[0][0] + slopes[1][0]) / (1 + slopes[0][0] @ slopes[1][0]), round(long / step)
    faces, tones, flat = [], [], []
    for k in range(count):
        a, b = (foot + (head - foot) * u for u in (k / count, min(1, (k + 1.1) / count)))
        for (n, e), s in zip(slopes, (-1, 1)):
            w = wide * m.rnd(.84, 1.08)
            out, tone = e * w / np.linalg.norm(np.cross(e, way)), light(tint) * light(m.pick(SHAKES)) * m.rnd(.86, 1.02)
            h0, d0, h1, d1 = (lift + .03, lift * .8, lift, lift - edge) if k else (lift * low + .03, -.01, lift, 0)
            p, q, r, t = a + peak * h0, a + out + n * h0, b + out + n * h1, b + peak * h1
            faces += [[p, q, r, t][::s], [a + peak * d0, a + out + n * d1, q, p][::s], [q, a + out + n * (lift - edge), b + out + n * (lift - edge), r][::s]]
            tones += [tone, tone * .5, tone * .8]
            flat += [np.array([(0, 0), (0, across), (up, across), (up, 0)])[::s] + m.rnd(0, 5) for up, across in ((step, w), (.03, w), (step, edge))]
    m.quads("bare", np.array(faces), np.array(flat), tint=np.repeat(np.array(tones), 4, 0))


def sail(m, corners, sag=.2, tint="white", second=None, stripes="down", n=8, edge=2.6, ties=(), rope="white", cord="rope"):
    """Canvas stretched between four points, given in order round its edge, clockwise from above; its borders curve in and a rope is sewn into them.
    stripes as in cloth.sheet, in the paint second. ties: the point each corner's rope goes to, or None for a corner without one; cord is the stuff of the
    ropes. 2 n n + 24 n triangles."""
    c = np.asarray(corners, float)
    tight, loose = cloth._film(c, n, 0., edge), cloth._film(c, n, 1., edge)
    p = tight + (loose - tight) * sag / max(float((tight - loose)[..., 2].max()), 1e-6)
    cloth.sheet(m, p, "plain", tint, second, stripes if second else None)
    for side in (p[0], p[-1], p[:, 0], p[:, -1]):
        tube(m, cord, side, .014, 4, end="none", tint=rope)
    for a, b in zip(c, ties):
        if b is not None:
            rod(m, cord, a, b, .012, 5, end="none", tint=rope)
            fittings.hoop(m, a, unit(np.subtract(b, a)) + (.3, .2, 0), .045, .009, "chrome", 7, "silver")


def guy(m, a, b, r=.008, tint="silver"):
    """A wire stay pulled tight, with a screw at its foot."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "chrome", a, b, r, 5, end="none", tint=tint)
    way = unit(a - b)
    tube(m, "chrome", [b + way * .1, b + way * .32], .018, 6, tint=tint)
