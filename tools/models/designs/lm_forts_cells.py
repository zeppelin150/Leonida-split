"""The gun rooms of a brick fort, one beside another: a barrel vault each, open to the yard under an arch, a gun port through the outer wall, and low ways from room
to room through the piers. Ranges of them follow the fort's outline.

A room is drawn in the frame of the face to the yard: x along it with the room's middle at 0, its floor at 0, y into the building.
"""
import math

import numpy as np

from shop.solids import beam, box, floor

from .lm_forts_brick import Arch, face, lay, lining, voussoirs

GRANITE = "#b3aea4"
IRON = "#4a3a33"


class Range:
    """One side of a fort: its outer wall from a to b, as far back as deep, and where its inner face begins and ends, given the ways of the sides before and after."""

    def __init__(self, a, b, inner_a, inner_b):
        self.a, self.b, self.ia, self.ib = (np.asarray(p, float) for p in (a, b, inner_a, inner_b))
        self.long, self.way = math.dist(a, b), (self.b - self.a) / math.dist(a, b)
        self.inner = math.dist(inner_a, inner_b)
        self.first = float((self.ia - self.a) @ self.way)

    def outside(self, m, z=0.):
        return m.along(self.a, self.b, z)

    def yard(self, m, z=0.):
        """The frame of its face to the yard, which runs the other way."""
        return m.along(self.ib, self.ia, z)

    def mids(self, count):
        """The middles of so many rooms, along the face to the yard and along the outer wall."""
        pitch = self.inner / count
        return [(pitch * (j + .5), self.first + self.inner - pitch * (j + .5)) for j in range(count)]


def outline(points, deep):
    """The ranges round a fort whose corners are points, counter-clockwise; deep is how far each goes back."""
    q, n = np.asarray(points, float), len(points)
    ways = [(q[(k + 1) % n] - q[k]) / math.dist(q[k], q[(k + 1) % n]) for k in range(n)]
    lines = [(q[k] + np.array([-w[1], w[0]]) * deep[k], w) for k, w in enumerate(ways)]
    inner = []
    for k in range(n):
        (p, u), (o, v) = lines[k - 1], lines[k]
        t = np.linalg.solve(np.stack([u, -v], 1), o - p)
        inner.append(p + u * t[0])
    return [Range(q[k], q[(k + 1) % n], inner[k], inner[(k + 1) % n]) for k in range(n)]


class Room:
    """What the rooms of one tier share. clear: the width of the arch to the yard; wall: how thick the outer wall is, which the port goes through; way: the arch
    through the piers; port: (width, height, sill) of its hole in the outer face."""

    def __init__(self, clear=3.5, spring=2., rise=1.1, deep=6.4, wall=1.5, way=Arch(1.4, 1.45, .5, 8), port=(1.15, .95, .85), pale="#fffaf0", ground="brickfloor", paint="#c9b3a6", niche=Arch(2.3, 1.15, .6, 8)):
        self.arch, self.deep, self.wall, self.way, self.port, self.pale = Arch(clear, spring, rise, 14), deep, wall, way, port, pale
        self.ground, self.paint, self.niche = ground, paint, niche


def room(m, k, r, half, ways="lr", rings=(.23, .23), plain=False, port=True, **look):
    """One gun room whose piers end half to each side of its middle. ways: the sides that lead on to a neighbour."""
    a, back = r.arch, r.deep - r.wall
    voussoirs(m, k, a, 0, 0, 0, rings, plain, **look)
    lining(m, k, a, 0, back, jambs=False, tint=r.pale, cut=1.4, lip=(.002, 0))
    for s in (-1, 1):
        p, q = ((s * a.w / 2, 0), (s * a.w / 2, back)) if s < 0 else ((a.w / 2, back), (a.w / 2, 0))
        things = [(back / 2, 0., r.way)] if "lr"[s > 0] in ways else []
        with m.along(p, q):
            face(m, k, [(0, 0), (back, 0), (back, a.spring), (0, a.spring)], things, cut=1.3, tint=r.pale)
            for u, z, w in things:
                lining(m, k, w, 0, half - a.w / 2 + .002, u, z, tint=r.pale, lip=(.002 * (not plain), 0))
                floor(m, r.ground, [(u - w.w / 2, -.002), (u + w.w / 2, -.002), (u + w.w / 2, half - a.w / 2 + .002), (u - w.w / 2, half - a.w / 2 + .002)], 0, tint=r.paint)
                if not plain:
                    voussoirs(m, k, w, u, z, 0, (.2,), True)
    with m.at(0, back, 0):
        back_wall(m, k, r, port, plain)
    floor(m, r.ground, [(-a.w / 2, 0), (a.w / 2, 0), (a.w / 2, back + .9), (-a.w / 2, back + .9)], 0, cut=1.6, tint=r.paint)


def back_wall(m, k, r, port, plain):
    """The end of a room: a niche under a flat arch, and in it the port with its iron lips."""
    a, n = r.arch, r.niche
    low = [(-a.w / 2, 0), (a.w / 2, 0), (a.w / 2, a.spring), (-a.w / 2, a.spring)]
    square = (-n.w / 2, 0, n.w / 2, n.h)
    face(m, k, low, holes=[(square[0], 0, square[2], a.spring)], tint=r.pale, cut=1.2)
    xs = np.unique(np.round(np.concatenate([a.bow()[:, 0], n.bow()[:, 0]]), 5))
    top = np.interp(xs, a.bow()[::-1, 0], a.bow()[::-1, 1])
    head = np.where(np.abs(xs) <= n.w / 2 + 1e-6, np.interp(xs, n.bow()[::-1, 0], n.bow()[::-1, 1]), a.spring)
    for i in range(len(xs) - 1):
        inside = abs(xs[i] + xs[i + 1]) / 2 < n.w / 2
        p, q = (head[i], head[i + 1]) if inside else (a.spring, a.spring)
        lay(m, k, [(xs[i], p), (xs[i + 1], q), (xs[i + 1], max(q, top[i + 1])), (xs[i], max(p, top[i]))], [(0, 1, 2), (0, 2, 3)], tint=r.pale)
    lining(m, k, n, 0, .9, tint=r.pale, cut=1., lip=(.002, 0))
    voussoirs(m, k, n, 0, 0, 0, (.2,), True)
    w, h, sill = r.port
    tw, th, tz = w * .55, h * .72, sill + h * .14
    with m.at(0, .9, 0):
        outline_ = [(-n.w / 2, 0), (n.w / 2, 0), *n.bow()]
        face(m, k, outline_, holes=[(-tw / 2, tz, tw / 2, tz + th)] if port else (), tint=r.pale, cut=1.3)
        if port:
            funnel(m, (tw, th, tz), (tw, th, tz), 0, .12, IRON, "iron")


def funnel(m, near, far, y0, y1, tint, stuff="concrete", look="k"):
    """The four sides of a square way through a wall that widens or narrows: near and far are (width, height, sill) at y0 and y1."""
    ring = lambda s, y: [(-s[0] / 2, y, s[2]), (s[0] / 2, y, s[2]), (s[0] / 2, y, s[2] + s[1]), (-s[0] / 2, y, s[2] + s[1])]
    a, b = ring(near, y0), ring(far, y1)
    m.quads(stuff, [[a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]] for j in range(4)], tint=tint, vary=.04)


def port_outside(m, r, thick=.58, shutters=0., plain=False):
    """A gun port on the outer face, about the middle of the room's floor in the outer wall's frame: a splayed mouth of granite with iron lips, and its iron
    shutters, open by so many degrees or gone (None)."""
    w, h, sill = r.port
    tw, th, tz = w * .55, h * .72, sill + h * .14
    for lo, hi in (((-w / 2 - .22, -.03, sill - .2), (w / 2 + .22, .1, sill)), ((-w / 2 - .22, -.03, sill + h), (w / 2 + .22, .1, sill + h + .26)),
                   ((-w / 2 - .2, -.022, sill), (-w / 2, .1, sill + h)), ((w / 2, -.022, sill), (w / 2 + .2, .1, sill + h))):
        box(m, "stone", lo, hi, 0 if plain else .012, hide="f", tint=GRANITE, vary=.06)
    funnel(m, (w, h, sill), (tw, th, tz), 0, thick - .1, "#9c8a80")
    funnel(m, (tw, th, tz), (tw, th, tz), thick - .1, thick + .02, IRON, "iron")
    if shutters is not None:
        for s in (-1, 1):
            with m.at(s * tw / 2, thick - .13, tz, turn=s * (shutters + m.rnd(-6, 6))):
                box(m, "rust", (-tw / 2 if s > 0 else 0, -.03, 0), (0 if s > 0 else tw / 2, 0, th), 0, tint="#d8c8c0")


def plinth(m, x0, x1):
    """Blocks of granite along the foot of an outer wall, the joints between them a dark line: 2 triangles a joint."""
    box(m, "stone", (x0, -.07, -.6), (x1, .02, .52), .02, hide="fb", tint=GRANITE, cut=1.4)
    at, x = [], x0 + m.rnd(.5, 1.2)
    while x < x1 - .4:
        at.append(x)
        x += m.rnd(1.0, 1.9)
    m.quads("concrete", [[(a, -.0725, -.5), (a + .012, -.0725, -.5), (a + .012, -.0725, .505), (a, -.0725, .505)] for a in at], tint="#4f4a42")


def rail(m, x0, x1, y=.12, high=1.0, tint=IRON):
    """An iron rail across the open side of an upper room."""
    for z in (high, high * .55):
        beam(m, "iron", (x0, y, z), (x1, y, z), .035, .035, bevel=0, cut=9, end="none", tint=tint)
    for x in np.linspace(x0, x1, max(2, round((x1 - x0) / 1.7)) + 1):
        beam(m, "iron", (x, y, 0), (x, y, high), .035, .035, bevel=0, cut=9, end="none", tint=tint)


def reveal(m, a, b, c, d, deep):
    """The brick sides of a square hole, a hair closer together at the back, where they meet the frame of a window."""
    p, q = a + .006, c - .006
    m.quads("redbrick", [[(a, 0, b), (p, deep, b), (p, deep, d), (a, 0, d)], [(c, 0, b), (q, deep, b), (q, deep, d), (c, 0, d)][::-1]], tint="#a58f88")


def loophole(m, a, b, c, d):
    """A slit with splayed cheeks, dark at its end, a stone under it and one over it."""
    w, e = .05, .26
    p, q = [(a, 0, b), (c, 0, b), (c, 0, d), (a, 0, d)], [(a + w, e, b + .04), (c - w, e, b + .04), (c - w, e, d - .04), (a + w, e, d - .04)]
    m.quads("concrete", [[p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]] for j in range(4)], tint="#6b4a40")
    m.quads("concrete", [q], tint="#0a0808")
    for z0, z1 in ((b - .14, b), (d, d + .2)):
        box(m, "stone", (a - .15, -.02, z0), (c + .15, .06, z1), .01, hide="f", tint=GRANITE, vary=.06)
