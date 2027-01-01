"""The porches of the clapboard houses: posts along a line round the house, and what runs between them. Most of a house's face is in here."""
import math

import numpy as np

from parts import porch
from shop.mesh import unit
from shop.solids import beam, plate, post

from . import houses_worn as worn
from .houses_light import boards, bracket, column, rail, walked_on
from .houses_roofs import put_up
from .houses_shell import FLOOR, LOW, skirt

OUT = .14                                            # how far the floor goes on beyond the middle of the posts


class Veranda:
    """A porch along a line of posts. The line runs left to right seen from outside; its first and last points are on the house's own wall and get
    no post. The stretches between are counted from 0: gaps have no rail (steps come up there), fill gives some of them something else instead of a
    rail, as function(m, wide) in the stretch's own frame on the floor, and comb hangs a band of sawn slats under the beam.

    top is the underside of the beam, knee how high a masonry pier stands on the floor under each post, and pier what stands below it, unless skirt is
    None because the floor lies on a wall. bare are the
    stretches with nothing under the floor, lost gives the uprights missing from a stretch's rail, and odd are the posts, counted from 1, that rough
    timber stands in for, without brackets. rails names another rail for some stretches. age is how far gone the paint is on all of it.
    """

    def __init__(self, line, top=3.35, post="turned", w=.13, rail="picket", bracket="scroll", size=.4, pier=("block", "chalk"), knee=0., skirt="laths",
                 gaps=(), comb=(), fill=None, tint="white", top_rail=None, accent=None, beam_tint=None, high=.2, apron=True, bare=(), lost=None, odd=(), rails=None, age=0.):
        self.line, self.top, self.post, self.w, self.rail, self.bracket, self.size, self.pier = [tuple(p) for p in line], top, post, w, rail, bracket, size, pier
        self.knee, self.skirt, self.gaps, self.comb, self.fill, self.tint = knee, skirt, gaps, comb, fill or {}, tint
        self.top_rail, self.accent, self.beam_tint, self.high, self.apron, self.bare = top_rail, accent or tint, beam_tint or tint, high, apron, bare
        self.lost, self.odd, self.rails, self.age = lost or {}, odd, rails or {}, age
        self.half = .19 if knee else w / 2           # how much room a post takes at the height of the rail

    def draw(self, m):
        last = len(self.line) - 1
        for k, p in enumerate(self.line[1:-1], 1):
            self._post(m, *p, k in self.odd)
        for a, b, first, end in self._runs():
            self._beam(m, a, b, first, end)
        for k, (a, b) in enumerate(zip(self.line, self.line[1:])):
            self._stretch(m, k, np.array(a), np.array(b), last)

    def _stretch(self, m, k, a, b, last):
        """What lies between two posts: the lattice under the floor, the rail, and the brackets."""
        way = unit(b - a)
        if self.skirt and k not in self.gaps and k not in self.bare:
            out = np.array([way[1], -way[0]]) * OUT * .6
            skirt(m, a + out, b + out, self.skirt, self.tint, top=FLOOR - .2, y=0)
        room = self.w / 2 if k in self.fill else self.half                       # what fills a whole stretch runs into the masonry under the posts
        self._between(m, k, a + way * (room if k else .01), b - way * (room if k < last - 1 else .01))
        self._brackets(m, k, a, b, way, last)

    def _runs(self):
        """The line from corner to corner. What lies over or under several posts is one timber: two that meet or overlap in one plane would flicker."""
        start, last = 0, len(self.line) - 1
        for k in range(1, last + 1):
            a, b, c = (np.array(self.line[j]) for j in (start, k, min(k + 1, last)))
            if k == last or abs(np.dot(unit(b - a), unit(c - b))) < .999:
                yield a, b, start == 0, k == last
                start = k

    def _post(self, m, x, y, rough):
        stuff, tint = self.pier[:2]
        if self.skirt:
            porch.pier(m, x, y, LOW, FLOOR - .175, .3, stuff, tint, cap=False)
        foot = FLOOR
        if self.knee:
            porch.pier(m, x, y, FLOOR, FLOOR + self.knee, .36, stuff, self.accent if stuff != "coral" else tint, cap=False)
            porch.plate_cap(m, x, y, FLOOR + self.knee, .42, self.accent, high=.09)
            foot += self.knee + .05
        if rough:
            return beam(m, "dock", (x, y, foot), (x + .012, y, self.top), .12, .12, up=(0, 1, 0), bevel=.006, cut=2)
        column(m, x, y, foot, self.top, self.post, self.w, self.tint)
        worn.post(m, x, y, foot, self.top, self.post, self.w, self.age)

    def _beam(self, m, a, b, first, last):
        """The beam over the posts of a run, and the painted board along the floor's edge. At a corner one of them runs past the end of the other."""
        way, mid = unit(b - a), self.top + self.high / 2 + .003 * (abs(b[0] - a[0]) > .1)                       # a hair higher along the front: where they meet, neither flickers
        out = np.array([way[1], -way[0]]) * OUT
        if self.high:                                                            # a deck has posts and a rail but no roof
            beam(m, "gloss", (*(a - way * .06 * (not first)), mid), (*(b + way * .06 * (not last)), mid), .13, self.high, bevel=.006, cut=2.5, tint=self.beam_tint)
            worn.board(m, (*(a + out * .465), mid), (*(b + out * .465), mid), (*out, 0), self.high - .02, self.age, .2)
        if self.apron:
            p, q = a + out * 1.08 - way * .14 * (not first), b + out * 1.08 + way * .161 * (not last)
            beam(m, "paint", (*p, FLOOR - .135), (*q, FLOOR - .135), .026, .2, bevel=.004, cut=2.5, tint=self.tint)
            worn.board(m, (*(p + out * .094), FLOOR - .135), (*(q + out * .094), FLOOR - .135), (*out, 0), .19, self.age, .2 + .4 * self.age)

    def _between(self, m, k, a, b):
        if k in self.fill:
            with m.along(a, b, FLOOR):
                self.fill[k](m, math.dist(a, b))
        elif k not in self.gaps:
            rail(m, a, b, self.rails.get(k, self.rail), self.tint, self.top_rail, FLOOR, lost=self.lost.get(k, ()))
            worn.handrail(m, a, b, FLOOR + .95, self.age, (.146, .339, .531, .724) if self.rails.get(k, self.rail) == "planks" else ())
        if k in self.comb:
            comb(m, a, b, self.top, tint=self.tint)

    def _brackets(self, m, k, a, b, way, last):
        size, z = min(self.size, math.dist(a, b) * .42), self.top - (.25 if k in self.comb else 0)
        if self.bracket:
            for p, d, post in ((a, way, k > 0 and k not in self.odd), (b, -way, k < last - 1 and k + 1 not in self.odd)):
                if post:
                    bracket(m, *(p + d * self.w * .48), z, d, size, self.bracket, self.accent)


def comb(m, a, b, z, high=.22, gap=.13, tint="white"):
    """A band of flat slats between two rails under a porch beam, as the carpenters here have always sawn them."""
    a, b = np.array([*a[:2], z]), np.array([*b[:2], z])
    count = max(2, round(math.dist(a, b) / gap))
    for drop in (.02, high):
        beam(m, "gloss", a - (0, 0, drop), b - (0, 0, drop), .045, .04, bevel=.004, cut=4, tint=tint)
    for k in range(count):
        p = a + (b - a) * (k + .5) / count
        beam(m, "gloss", p - (0, 0, .03), p - (0, 0, high - .01), .05, .016, up=unit(np.cross(b - a, (0, 0, 1.))), bevel=0, end="none", tint=tint, vary=.04)


def screened(m, wide, high=2.6, tint="white", kick=.55, door=None, ends=True):
    """A stretch closed with insect mesh in a timber frame, boarded below. door is the paint of a screen door, which takes the last panel. Without ends
    the posts at either end belong to the stretches beside it."""
    count = max(1, round(wide / .95))
    beam(m, "gloss", (0, 0, high - .03), (wide, 0, high - .03), .058, .07, bevel=.004, tint=tint)
    for k in range(count + 1) if ends else range(1, count):
        x = wide * k / count
        beam(m, "gloss", (x, 0, 0), (x, 0, high - .06), .045, .05, up=(0, 1, 0), bevel=.003, end="none", tint=tint)
    solid = wide * (count - bool(door)) / count
    if solid:
        beam(m, "gloss", (0, 0, kick), (solid, 0, kick), .058, .07, bevel=.004, tint=tint)
        for z in np.arange(.08, kick - .06, .15):
            beam(m, "paint", (.03, -.006, z), (solid - .03, -.006, z), .022, .145, bevel=.003, tint=tint, vary=.05)
    if door:
        _mesh_door(m, solid + .04, wide - .04, tint, door)
    for x0, x1, low in ((0, solid, kick), (solid, wide, 0)) if door else ((0, wide, kick),):
        if x1 > x0:
            m.quads("screen", [[(x0, .01, low), (x1, .01, low), (x1, .01, high - .06), (x0, .01, high - .06)]], [(x0, low), (x1, low), (x1, high), (x0, high)], tint="charcoal")


def _mesh_door(m, x0, x1, tint, paint, high=2.05):
    """The frame of a screen door, its push bar worn by hands."""
    beam(m, "gloss", (x0 - .03, 0, high + .03), (x1 + .03, 0, high + .03), .058, .05, bevel=.003, tint=tint)
    for x in (x0 + .04, x1 - .04):
        beam(m, "gloss", (x, -.012, .02), (x, -.012, high), .08, .03, up=(0, 1, 0), bevel=.003, tint=paint)
    for z, tall in ((.14, .22), (1., .1), (high - .05, .09)):
        beam(m, "gloss", (x0 + .08, -.012, z), (x1 - .08, -.012, z), .028, tall, bevel=0, end="none", tint=paint)
    beam(m, "brass", (x0 + .1, -.04, 1.), (x0 + .1, -.04, 1.14), .016, .016, up=(0, 1, 0), bevel=.003, tint="gold")


def behind_mesh(m, u):
    """For a screen door's extra: the room one sees through its mesh."""
    u.glass(m, -u.w / 2, .02, u.w / 2, u.tall, u.deep)


def sunburst(m, x, z, r, tint, rays=7, y=-.03):
    """Half a sun of sawn boards, its middle at x, z on a wall: what a carpenter puts in a gable he is proud of."""
    for k in range(rays):
        a = math.pi * (k + .5) / rays
        c, s = math.cos(a), math.sin(a)
        beam(m, "gloss", (x + c * r * .28, y - .012, z + s * r * .28), (x + c * r, y - .012, z + s * r), r * .17, .022, up=(0, -1, 0), bevel=0, hide="b", taper=1.9, tint=tint, vary=.05)
    plate(m, "gloss", [(r * .24 * math.cos(a), r * .24 * math.sin(a)) for a in np.linspace(0, math.pi, 8)] + np.array([x, z]), .03, y=y - .03, tint=tint)


def truss(m, low, top, k, tint="white"):
    """The open timbers under the end of a gable: a tie at low, a king post and two struts. The roof is at top in the middle and falls k a metre."""
    reach, look = (top - .13 - low) / k, dict(bevel=.005, cut=3, tint=tint)
    beam(m, "gloss", (-reach, 0, low), (reach, 0, low), .09, .12, **look)
    beam(m, "gloss", (0, .012, low - .2), (0, .012, top - .12), .12, .09, up=(0, 1, 0), **look)
    for s in (-1, 1):
        beam(m, "gloss", (s * .05, 0, low + .05), (s * reach * .55, 0, top - .12 - reach * .55 * k), .08, .07, up=(0, 1, 0), **look)


def hood(m, style, x, y, z, wide=1.4, deep=.75, turn=180., tint="white"):
    """A little roof on two brackets over a door whose wall is at y; z is where it leaves the wall. turn is the way it looks: 180 for the back."""
    with m.at(x, y, z, turn=turn):
        planes = [[(wide / 2, deep, -.24), (-wide / 2, deep, -.24), (-wide / 2, 0, 0), (wide / 2, 0, 0)]]
        put_up(m, style, planes, rakes=[((s * wide / 2, deep, -.24), (s * wide / 2, 0, 0), (s, 0)) for s in (1, -1)], high=.1)
        for s in (-1, 1):
            bracket(m, s * (wide / 2 - .1), .02, -.2, (0, 1, 0), deep * .8, "brace", tint)
            beam(m, "gloss", (s * (wide / 2 - .1), 0, -.15), (s * (wide / 2 - .1), deep - .05, -.33), .07, .07, bevel=0, tint=tint)


def painted_steps(m, w, x, y, tint):
    """Four wooden steps in the floor's paint, which the feet have taken off the middle of most treads."""
    porch.steps(m, w, FLOOR, x, y, stuff="paint", tint=tint)
    for k in range(3):
        for c in (.07, .212):
            if m.chance(.85):
                walked_on(m, *((x + s * w * .36, y + .28 * k + c, FLOOR - .175 * (k + 1)) for s in (1, -1)), .12, 0)


def flight(m, w, x=0., y=0., tint=None, paint="white"):
    """Wooden steps down from the floor's edge at y, as wide as the gap between two posts, whose handrails run on to those posts. On the shared ones the
    newel and the foot of the string have a face in one plane."""
    painted_steps(m, w, x, y, tint)
    for s in (-1, 1):
        at, run, low = x + s * (w / 2 - .02), y + .9, FLOOR / 4
        post(m, "gloss", at, run, -.05, low + .92, .09, bevel=.006, tint=paint)
        porch.plate_cap(m, at, run, low + .92, .09, paint)
        a, b = np.array([at, y - .07, FLOOR + .041]), np.array([at, run, low])
        for lift, wide, tall in ((.9, .07, .04), (.12, .04, .06)):
            beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), wide, tall, bevel=.005, tint=paint)
        for k in range(7):
            p = a + (b - a) * (k + .6) / 7.6
            beam(m, "gloss", p + (0, 0, .13), p + (0, 0, .89), .032, .032, up=(0, 1, 0), bevel=0, end="none", cut=2, tint=paint)


def _treads(m, at, y, half, tint):
    """The steps of an outside stair, their middles at (x, z). Their outer ends, at y, rise a little above the string and are closed."""
    stuff = "paint" if tint else "dock"
    for x, z in at:
        beam(m, stuff, (x, y, z), (x, -.093, z), 2 * half, .036, up=(0, 0, 1), bevel=0, end="none", tint=tint, vary=.09)
    m.quads(stuff, [[(x - half, y, z - .018), (x + half, y, z - .018), (x + half, y, z + .018), (x - half, y, z + .018)] for x, z in at], tint=tint)


def outside_stair(m, x, top, tint="white", tread=None, wide=.9, deep=1.3, n=19, step=.238):
    """The way up to a door under the roof, in the wall's own frame: a landing about x with its floor at top, and a flight going down from it to the
    right, along the wall, in n steps. 800 triangles."""
    x0, x1, drop, y = x - deep / 2, x + deep / 2, top / n, .05 - wide
    boards(m, x0, -wide, x1, -.02, top, "y", tread, wide=.16)
    for a, b in (((x0, -.02), (x0, y)), ((x0, y), (x1, y))):
        beam(m, "gloss", (*a, top - .13), (*b, top - .13), .05, .18, bevel=.004, cut=3, tint=tint)
    _treads(m, [(x1 + (k - .5) * step, top - k * drop - .018) for k in range(1, n)], y + .018, step / 2 + .01, tread)
    end = x1 + n * step
    for side in (y, -.075):
        beam(m, "gloss", (x1 - .03, side, top - .17), (end - .03, side, -.17), .045, .25, up=(0, 0, 1), bevel=.004, cut=3, tint=tint)
    for at in (x0 + .05, x1 - .05):
        post(m, "gloss", at, y, LOW, top + .98, .1, bevel=.006, tint=tint)
        beam(m, "gloss", (at, y, top - .75), (at, -.02, top - .2), .07, .07, up=(1, 0, 0), bevel=0, tint=tint)
    rail(m, (x0, -.03), (x0, y), "picket", tint, None, top, lost=(2,)), rail(m, (x0 + .05, y), (x1 - .05, y), "picket", tint, None, top)
    newel = end - step * .5
    post(m, "gloss", newel, y, -.1, 1.02, .1, bevel=.006, tint=tint), porch.plate_cap(m, newel, y, 1.02, .1, tint)
    a, b = np.array([x1, y, top + .93]), np.array([newel, y, .97])
    beam(m, "gloss", a, b, .09, .045, up=(0, 0, 1), bevel=.006, cut=3, tint=tint)
    for k in range(1, n - 1):
        p = np.array([x1 + (k - .5) * step, y, top - k * drop])
        beam(m, "gloss", p, (p[0], y, float(np.interp(p[0], (a[0], b[0]), (a[2], b[2]))) - .01), .032, .032, up=(0, 1, 0), bevel=0, end="none", cut=3, tint=tint)


def stoop(m, x, y, wide=1.3, deep=1., tint=None, turn=180., age=.7):
    """A small landing at a back door whose wall is at y, and the steps down from it, painted in tint or left grey. turn is the way the steps go down: 180
    straight back."""
    boards(m, x - wide / 2, y - deep, x + wide / 2, y, FLOOR, "x", tint, age=age, worn=(.8, 99) if tint else None)
    for a, b in (((-wide / 2, 0), (-wide / 2, -deep)), ((-wide / 2, -deep), (wide / 2, -deep)), ((wide / 2, -deep), (wide / 2, 0))):
        beam(m, "paint" if tint else "dock", (x + a[0], y + a[1], FLOOR - .11), (x + b[0], y + b[1], FLOOR - .11), .04, .15, bevel=.003, cut=3, tint=tint)
    for dx in (-1, 1):
        porch.column(m, x + dx * (wide / 2 - .07), y - deep + .08, LOW, FLOOR - .175, "square", .1, tint="grey")
    down = {180.: (x, y - deep), 90.: (x - wide / 2, y - deep / 2), -90.: (x + wide / 2, y - deep / 2)}[turn]
    porch.steps(m, (wide if turn == 180 else deep) - .1, FLOOR, *down, turn=turn, tint=tint, **({"stuff": "paint"} if tint else {}))
