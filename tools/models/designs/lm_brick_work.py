"""Brickwork for the three brick landmarks by the harbour: walls whose courses run on unbroken from one piece to the next, round-headed openings in rings of brick, the
sashes that fill them, and patterns laid in relief.

Everything is drawn in a wall's own frame: x along it, z up, outside is -y. Brick takes its picture from where it stands in the wall, never from chance, so that
whatever is drawn apart still meets course for course. A course is a twenty-fourth of the picture: heights that are whole numbers of courses look laid, not cut.
"""
import math

import numpy as np

from parts.props import prop
from parts.rooms import cell, pane
from shop import letters
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import Model, unit
from shop.outline import cells, circle, clip, grow, lines, oblong
from shop.solids import beam, box

COURSE = 1.6 / 24


def up(courses):
    """The height of so many courses of brick."""
    return courses * COURSE


class Clay:
    """What a building is laid in: its brick, and the fired clay or stone that trims it. lumps is how much the bricks differ from one part of a wall to the next,
    scale how much finer than its stuff says the picture is drawn, along the wall and up it, for a picture whose courses would otherwise be too high."""

    def __init__(self, tint="#ffb2b4", trim="#a04c40", stuff="brick", trimmed="stone", lumps=.42, scale=(1., 1.)):
        self.tint, self.trim, self.stuff, self.trimmed, self.lumps, self.scale = tint, trim, stuff, trimmed, lumps, np.array(scale)

    def tone(self, m, p, tint=None, size=1.9):
        """Light values for points in the frame at hand: bricks from one kiln are redder than those from the next."""
        at = np.asarray(p, float).reshape(-1, 3) @ m.turned.T + m.moved
        return light(tint or self.tint) * (1 - self.lumps * noise(at, size, 7))[:, None]

    def uv(self, q, stuff=None):
        """Places in the picture for points given in metres along the wall and up it."""
        return np.asarray(q, float) * (self.scale if stuff in (None, self.stuff) else 1.)


# faces ----------------------------------------------------------------------------------------------------------

def face(m, clay, outline, holes=(), y=0., cut=1., flip=False, tint=None, stuff=None, shift=(0, 0)):
    """A flat piece of wall, its outline convex, cut round square holes (x0, z0, x1, z1). flip makes it look in. shift: see lay."""
    shape = np.asarray(outline, float)
    stops = [lines(shape[:, k].min(), shape[:, k].max(), cut, [*shape[:, k], *(h[j] for h in holes for j in (k, k + 2))]) for k in (0, 1)]
    parts = [clip(np.array([(a, c), (b, c), (b, d), (a, d)]), shape) for a, c, b, d in cells(*stops) if not _gone((a + b) / 2, (c + d) / 2, holes)]
    flat = np.array([q[[0, k, k + 1]] for q in parts if len(q) > 2 for k in range(1, len(q) - 1)]).reshape(-1, 2)
    pts, back = np.unique(np.round(flat, 5), axis=0, return_inverse=True)
    lay(m, clay, pts, back.reshape(-1, 3), y, flip, tint, stuff, shift)


def _gone(x, z, holes):
    return any(h[0] < x < h[2] and h[1] < z < h[3] for h in holes)


def lay(m, clay, pts, t, y=0., flip=False, tint=None, stuff=None, shift=(0, 0)):
    """Triangles over points (x, z) of a wall, in brick that lines up with the rest of it. shift is where the frame at hand stands in the wall."""
    pts, t = np.asarray(pts, float), np.asarray(t).reshape(-1, 3)
    a, b, c = (pts[t[:, k]] for k in range(3))
    size = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    t, size = t[np.abs(size) > 1e-7], size[np.abs(size) > 1e-7]
    t = np.where((size > 0)[:, None] != flip, t, t[:, ::-1])
    p = np.stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]], -1)
    m.put(stuff or clay.stuff, p, t, np.repeat([(0., 1. if flip else -1., 0.)], len(p), 0), clay.uv(pts + shift, stuff), tint=clay.tone(m, p, tint))


def block(m, clay, lo, hi, faces="klr", tint=None, stuff=None, cut=1.2):
    """A block of brick from corner to corner, with only the faces named as for solids.box (k is the face in front), its courses level with the wall's."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    zs, stuff = lines(z0, z1, cut), stuff or clay.stuff
    sides = dict(k=((x0, y0), (x1, y0)), r=((x1, y0), (x1, y1)), f=((x1, y1), (x0, y1)), l=((x0, y1), (x0, y0)))
    for name, (a, b) in sides.items():
        if name not in faces:
            continue
        long, first = math.dist(a, b), x0 if name in "kf" else 0.
        p = np.array([[(*a, z), (*b, z)] for z in zs])
        m.grid(stuff, p, np.broadcast_to(unit((b[1] - a[1], a[0] - b[0], 0)), p.shape), clay.uv([[(first, z), (first + long, z)] for z in zs], stuff), tint=clay.tone(m, p, tint))
    for name, z, way in (("t", z1, 1), ("b", z0, -1)):
        if name in faces:
            q = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])[::way]
            m.quads(stuff, [q], clay.uv([q[:, :2]], stuff), tint=clay.tone(m, q, tint))


def prism(m, clay, ring, z0, z1, cut=1., tint=None, stuff=None):
    """The sides of a pier whose outline runs counter-clockwise, the bricks going round its corners."""
    ring, run, zs = np.asarray(ring, float), 0., lines(z0, z1, cut)
    for a, b in zip(ring, np.roll(ring, -1, 0)):
        long = math.dist(a, b)
        p = np.array([[(*a, z), (*b, z)] for z in zs])
        m.grid(stuff or clay.stuff, p, np.broadcast_to(unit((b[1] - a[1], a[0] - b[0], 0)), p.shape), clay.uv([[(run, z), (run + long, z)] for z in zs], stuff), tint=clay.tone(m, p, tint))
        run += long


# openings --------------------------------------------------------------------------------------------------------

class Round:
    """An opening with a round head, drawn about the middle of its foot.

    orders are its rings of brick from the outside in, each (how wide, how deep it lies); all but the first also run down the jambs. deep is how far the
    innermost goes back. label is a moulding round the outermost, (how wide, how far out), or None; a third word, True, makes it a plain one for an arch nobody gets
    near to. fill(m, u) draws what stands in it. feet: it has a sill of its own.
    """

    def __init__(self, w, h, rise=None, orders=((.36, 0.),), label=(.08, .055), deep=.3, steps=16, fill=None, clay=None, ring=None, feet=True):
        self.w, self.h, self.rise, self.orders, self.label, self.deep = w, h, w / 2 if rise is None else rise, orders, label, deep
        self.steps, self.fill, self.clay, self.ring, self.feet = 4 * round(steps / 4), fill, clay or Clay(), ring, feet
        self.spring, self.at = h - self.rise, (0., 0.)
        self.over = sum(o[0] for o in orders)
        self.step = self.over - orders[0][0] if orders else 0.

    def holes(self, x, z):
        """What to leave out of the wall when it stands at x, z."""
        half, low = self.w / 2 + self.over, self.w / 2 + self.step
        out = [(x - half, z + self.spring, x + half, z + self.h + self.over)]
        return out + ([(x - low, z, x + low, z + self.spring)] if self.spring > .01 else [])

    def edge(self, by=0., legs=True):
        """Its outline moved out by so much, from the right foot over the top to the left foot; without legs only the arch."""
        a = np.linspace(0, np.pi, self.steps + 1)
        bow = np.stack([(self.w / 2 + by) * np.cos(a), self.spring + (self.rise + by) * np.sin(a)], -1)
        side = self.w / 2 + by
        return np.concatenate([[(side, 0)], bow, [(-side, 0)]]) if legs and self.spring > .01 else bow

    def draw(self, m, at=(0., 0.)):
        """at is where it stands in the wall, so that its courses meet the wall's."""
        self.at, by = at, self.over
        self.shoulders(m, self.over)
        if self.feet and self.spring > .01:
            half, y = self.w / 2 + self.step, self.deep
            m.quads(self.clay.trimmed, [[(-half, 0, 0), (half, 0, 0), (half, y, .02), (-half, y, .02)]], tint=self.clay.trim)
        for k, (wide, y) in enumerate(self.orders):
            back = self.orders[k + 1][1] if k + 1 < len(self.orders) else self.deep
            ring = dict(tint=self.ring) if self.ring else {}
            follow(m, self, self.clay, [(by, y), (by - wide, y)], legs=k > 0, **ring)
            follow(m, self, self.clay, [(by - wide, y), (by - wide, back)])
            by -= wide
        if self.label:
            self.hood(m, *self.label)
        if self.fill:
            self.fill(m, self)

    def hood(self, m, wide, out, plain=False):
        """The moulding round the outermost ring, with the undersides of its two feet."""
        line = [(self.over + wide, .0), (self.over + wide, -out * .5), (self.over + wide * .55, -out), (self.over, -out), (self.over, .0)]
        line = [line[0], *line[2:]] if plain else line
        follow(m, self, self.clay, line, trim=True, legs=False)
        for s in (-1, 1):
            end = np.array([(s * (self.w / 2 + g), y, self.spring) for g, y in line])[::s]
            m.put(self.clay.trimmed, end, [(0, k, k + 1) for k in range(1, len(line) - 1)], np.repeat([(0., 0, -1)], len(line), 0), end[:, :2], tint=self.clay.trim)

    def back(self, m, at=(0., 0.)):
        """The wall round its head as seen from behind, where the same wall has no rings."""
        self.at = at
        self.shoulders(m, 0., self.deep, True)

    def shoulders(self, m, by, y=0., flip=False):
        """The wall between the arch, drawn out by so much, and the square round it."""
        ring = self.edge(by, False)
        c, half, high = np.array([0, self.spring]), self.w / 2 + by, self.rise + by
        a = np.linspace(0, np.pi, self.steps + 1)
        reach = 1 / np.maximum(np.maximum(np.abs(np.cos(a)), np.sin(a)), 1e-6)
        box = c + np.stack([half * np.cos(a) * reach, high * np.sin(a) * reach], -1)
        k, n = np.arange(self.steps), self.steps + 1
        t = np.concatenate([np.stack([k, n + k, n + k + 1], -1), np.stack([k, n + k + 1, k + 1], -1)])
        lay(m, self.clay, np.concatenate([ring, box]), t, y, flip, shift=self.at)


def follow(m, u, clay, section, tint=None, legs=True, trim=False, stuff=None):
    """A strip that runs round an opening. section lists corners (how far out from its edge, how deep) from the outside in; every step between them is a flat face.

    In brick its courses lie across it, as the bricks of an arch do. trim draws it in the wall's trimming, stuff in anything else.
    """
    stuff, tint = stuff or (clay.trimmed if trim else clay.stuff), tint or (clay.trim if trim else clay.tint)
    for a, b in zip(section, section[1:]):
        net, n, uv = _strip(u, a, b, legs)
        m.grid(stuff, net, n, clay.uv(uv, stuff), tint=clay.tone(m, net, tint) if stuff == clay.stuff else tint)


def _strip(u, a, b, legs):
    """One flat face of a strip: its corners, normals and places in the picture."""
    (g0, y0), (g1, y1) = a, b
    mid = u.edge((g0 + g1) / 2, legs)
    way = np.gradient(mid, axis=0)
    out = unit(np.stack([way[:, 1], -way[:, 0]], -1))
    net = np.array([np.insert(u.edge(g, legs), 1, y, axis=1) for g, y in (a, b)])
    run, long = _run(u, mid, legs), math.hypot(g1 - g0, y1 - y0)
    n = np.stack([-out[:, 0] * (y1 - y0), np.full(len(mid), g1 - g0), -out[:, 1] * (y1 - y0)], -1) / long
    slide = y0 if abs(y1 - y0) > abs(g1 - g0) else g1
    uv = np.array([np.stack([np.full(len(run), slide + d), run], -1) for d in (long, 0)])
    if np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0]) @ n[0] < 0:
        net, uv = net[::-1], uv[::-1]
    return net, np.stack([n, n]), uv


def _run(u, mid, legs):
    """How far along a strip each corner of it is, stretched a little over the arch so that both jambs come down on the courses of the wall."""
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
    low = u.at[1] + (0 if legs else u.spring)
    bow = run[-1] - 2 * (u.spring if legs and u.spring > .01 else 0)
    want = max(1, round((bow + 2 * low + 2 * (run[-1] - bow) / 2) / COURSE)) * COURSE - 2 * low - (run[-1] - bow)
    foot = (run[-1] - bow) / 2
    return low + np.where(run < foot, run, np.where(run > foot + bow, run - bow + want, foot + (run - foot) * want / bow))


def wall(m, clay, outline, things=(), y=0., cut=1., gone=(), tint=None):
    """A wall's face with its openings: things are (x, z, opening), gone the squares that something else fills."""
    face(m, clay, outline, [h for x, z, u in things for h in u.holes(x, z)] + list(gone), y, cut, tint=tint)
    for x, z, u in things:
        with m.at(x, y, z):
            u.draw(m, (x, z))


def slab(w, z0, z1, x=0.):
    return [(x, z0), (x + w, z0), (x + w, z1), (x, z1)]


def mend(m, clay, x, z, w, courses, tint="#d99c8c", y=0.):
    """A place where the wall was mended with bricks of another kiln, toothed into the old ones: 2 triangles a course."""
    z = round(z / COURSE) * COURSE
    half, q = .12, []
    for k in range(courses):
        a, b = (x + s * w / 2 + half * ((k + (s > 0)) % 2) - half / 2 + .24 * m.chance(.15) * s for s in (-1, 1))
        q.append([(a, y - .004, z + up(k)), (b, y - .004, z + up(k)), (b, y - .004, z + up(k + 1)), (a, y - .004, z + up(k + 1))])
    q = np.array(q)
    m.quads(clay.stuff, q, clay.uv(q[..., (0, 2)] + (.37, 0)), tint=clay.tone(m, q, tint))


def gaps(things):
    """What dirt must stay clear of: the openings (x, foot, Round) of a wall as boxes."""
    return [(x - u.w / 2, z, x + u.w / 2, z + u.h) for x, z, u in things]


def bloom(m, clay, x, z, w, h, strength=.5, y=0.):
    """Salt that damp draws out of brick: the same bricks gone pale, palest in the middle of their foot or head at z and like the rest at the edges, so that no edge
    shows. h is how far it climbs from there, or runs down if it is less than 0. About 30 triangles a square metre."""
    xs, zs = (np.linspace(a, b, max(4, round((b - a) / .3)) + 1) for a, b in ((x - w / 2, x + w / 2), sorted((z, z + h))))
    u, v = np.meshgrid(xs, zs)
    thick = np.clip(1 - (2 * (u - x) / w) ** 2, 0, 1) * np.clip(1 - np.abs(v - z) / abs(h), 0, 1) ** .8
    p = np.stack([u, np.full(u.shape, y - .003), v], -1)
    pale = np.clip(thick * (.5 + .8 * strength) * m.dice.uniform(.4, 1.5, u.shape), 0, 1).reshape(-1, 1)
    m.grid(clay.stuff, p, np.broadcast_to((0., -1., 0.), p.shape), clay.uv(p[..., (0, 2)]), tint=clay.tone(m, p) * (1 - pale) + np.array([.98, .97, .94]) * pale)


def streetlamp(m, x, y, turn=180, light=True, **look):
    """The scanned lamp post, with panes of real light laid over its lantern, which is only painted on."""
    with m.at(x, y, 0, turn=turn):
        prop(m, "lamppost", 0, 0, light=light, **look)
        half = lambda z: .116 + (z - 3.25) * .227          # the lantern opens out upwards
        for side in range(4):
            with m.at(turn=90 * side):
                m.quads("lamp", [[(s * (half(z) - .01), -half(z) - .003, z) for s, z in ((-1, 3.15), (1, 3.15), (1, 3.52), (-1, 3.52))]], tint="#ffe6b0")


def plate(m, text, w, h, font="block", ink="white", tint="teal", small=None, low=None, line=True, thick=.03, stuff="paint", fine=.06, hide="f"):
    """A painted board against a wall, the middle of its back at 0, 0, with a smaller second line if it has one: 250 to 500 triangles, where a board of
    parts.signs takes 1,000 to 2,000 and brings the weather with it. For indoors, under a roof and small print. hide names its faces nobody sees."""
    edge, pad = oblong(w, h), .05 + h * .06
    box(m, stuff, (-w / 2, -thick, -h / 2), (w / 2, 0, h / 2), bevel=.006, hide=hide, tint=tint)
    main = letters.lay(text, font, fit=(w - 2.4 * pad, h - 2.2 * pad - (h * .27 if small else 0)), fine=fine)
    paint = [(ink, letters.moved(main, 0, h * .14 if small else 0))]
    paint += [(ink, [[grow(edge, -.022), grow(edge, -.03)[::-1]]])] * line
    if small:
        paint += [(low or ink, letters.moved(letters.lay(small, "block", fit=(w - 3 * pad, h * .17), fine=fine * 1.5), 0, pad + h * .13 - h / 2))]
    letters.flat(m, stuff, paint, -thick - .002)


# what fills them ---------------------------------------------------------------------------------------------------

def square(m, stuff, x0, z0, x1, z1, wide, y, deep, tint, foot=None):
    """A flat frame with its inner edges: 16 triangles, where four sticks would take 24."""
    foot = foot or wide
    a = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)])
    b = np.array([(x0 + wide, y, z0 + foot), (x1 - wide, y, z0 + foot), (x1 - wide, y, z1 - wide), (x0 + wide, y, z1 - wide)])
    c = b + (0, deep, 0)
    turn = [(k, (k + 1) % 4) for k in range(4)]
    m.quads(stuff, [[a[j], a[k], b[k], b[j]] for j, k in turn] + [[b[j], b[k], c[k], c[j]] for j, k in turn], tint=tint)


def _piece_of(m, room, part):
    """The piece of a picture behind the glass that is shown: left, bottom, right, top, as shares of it."""
    u0, v0, u1, v1 = cell(m, room)
    return u0 + (u1 - u0) * part[0], v0 + (v1 - v0) * part[1], u0 + (u1 - u0) * part[2], v0 + (v1 - v0) * part[3]


def sashes(pairs=1, frame="#4c5032", sash="#2a342a", room="shade", part=(0., 0., 1., 1.), light_=True, tone=(.8, 1.), split=.5, wide=.07, above=None, below=None):
    """What fills a round-headed window: a frame, a bar where the arch starts, a half-round light over it and one or two pairs of sliding sashes.

    room names the picture behind the glass and part the piece of it that is shown, so that a blind can be drawn right down. above and below are (room, part)
    for the round light and the lower sashes, where a blind doesn't reach. 130 triangles, 230 in pairs.
    """
    def draw(m, u):
        y, half, top = u.deep - .1, u.w / 2, u.spring
        round_, upper, lower = (_piece_of(m, *(other or (room, part))) for other in (above, None, below))
        whole, shine = (-half, 0, half, u.h), m.rnd(*tone)
        follow(m, u, u.clay, [(0., y), (-wide, y), (-wide, y + .1)], frame, stuff="gloss")
        beam(m, "gloss", (-half + .04, y + .04, top), (half - .04, y + .04, top), .1, .1, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=frame)
        stops = np.linspace(-half + wide, half - wide, pairs + 1)
        if pairs > 1:
            beam(m, "gloss", (0, y + .035, 0), (0, y + .035, top), .13, .1, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=frame)
        for k, (a, b) in enumerate(zip(stops, stops[1:])):
            a, b, mid = a + .05 * (k > 0), b - .05 * (k < pairs - 1), top * split
            for z0, z1, back, foot, place in ((mid - .025, top - .05, .03, .045, upper), (.0, mid + .025, .062, .085, lower)):
                square(m, "gloss", a, z0, b, z1, .045, y + back, .03, sash, foot)
                pane(m, place, a + .04, z0 + foot, b - .04, z1 - .04, whole, y + back + .024, shine)
            low = mid - .025                               # the upper sash stands out over the lower one, and one sees it from below
            m.quads("gloss", [[(a, y + .062, low), (b, y + .062, low), (b, y + .03, low), (a, y + .03, low)]], tint=sash)
        if light_:
            follow(m, u, u.clay, [(-wide, y + .035), (-wide - .045, y + .035), (-wide - .045, y + .07)], sash, legs=False, stuff="gloss")
            pane(m, round_, -half, top + .03, half, u.h, whole, y + .06, shine)
    return draw


def dark(m, u):
    """Nothing in it: the dark behind, for openings far up or under a porch."""
    m.quads("dark", [[(-u.w / 2, u.deep, 0), (u.w / 2, u.deep, 0), (u.w / 2, u.deep, u.h), (-u.w / 2, u.deep, u.h)]], tint=(.2, .2, .2))


# patterns ------------------------------------------------------------------------------------------------------------

def checker(m, clay, x0, x1, z0, z1, free=(), side=up(3), keep=lambda x, z: True):
    """Square tiles laid by turns: one with a round hollow and a knob in it, the next of bricks, standing on end in every other row.

    free lists the heads of arches to stay clear of, as (x, z, radius); keep(x, z) says where else a tile may lie. About 230 triangles a square metre.
    """
    h = side / 2
    tiles = [q for q in _squares(x0, x1, z0, z1, side) if _clear(*q[2:], h, free) and keep(*q[2:])]
    m.place(_boss(clay, side), [(x, 0, z) for r, c, x, z in tiles if (r + c) % 2], vary=.1)
    _upright(m, clay, [(x, z) for r, c, x, z in tiles if r % 2 and c % 2], h - .006)


def _upright(m, clay, spots, h):
    """Bricks standing on end, in squares of twice h."""
    q = np.array([[(x + a * h, -.005, z + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, z in spots])
    m.quads(clay.stuff, q, clay.uv(q[..., (2, 0)]), tint=clay.tone(m, q))


def _clear(x, z, h, free):
    """Whether a square tile, h half its side, lies outside every arch."""
    return all(math.hypot(max(abs(x - a) - h, 0), max(z - h - b, 0)) >= far for a, b, far in free)


def _squares(x0, x1, z0, z1, side):
    """Row, column and middle of every square that fits, as many on the left as on the right."""
    rows, cols = int((z1 - z0) / side + 1e-6), int((x1 - x0) / side + 1e-6)
    first = (x0 + x1 - cols * side) / 2
    return [(r, c, first + (c + .5) * side, z0 + (r + .5) * side) for r in range(rows) for c in range(cols)]


def _boss(clay, side, r=.07, out=.022):
    """One tile with its hollow, which is a dark round laid on it, as nobody comes nearer than five metres: 19 triangles. Its top would show only from the air."""
    kit, h, look = Model("boss", 3), side / 2 - .006, dict(tint=clay.trim)
    a, b, c, d = ((-h, -h), (h, -h), (h, h), (-h, h))
    sides = [[(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], -out, q[1]), (p[0], -out, p[1])] for p, q in ((a, b), (b, c), (d, a))]
    kit.quads(clay.trimmed, [[(x, -out, z) for x, z in (a, b, c, d)], *sides], **look)
    rim = circle(r, 8, first=22.5)
    shade = .5 - rim[:, 1:] / r / 2                              # its upper side lies in its own shade
    kit.put("dark", np.insert(rim, 1, -out - .004, axis=1), [(0, k, k + 1) for k in range(1, 7)], np.repeat([(0., -1, 0)], 8, 0), tint=np.array([.05, .03, .025]) + shade * (.3, .13, .08))
    ring = np.insert(circle(.034, 5), 1, -out - .0045, axis=1)
    for p, q in zip(ring, np.roll(ring, -1, 0)):
        kit.put(clay.trimmed, [p, q, (0, -out - .018, 0)], [(0, 1, 2)], **look)
    return kit


def beads(m, u, far, size=.045, gap=.09, out=.03, tint=None):
    """A row of little blocks round an arch, so far out from its edge: 10 triangles each."""
    count = round(math.pi * (u.w / 2 + far) / gap)
    a = (np.arange(count) + .5) / count * np.pi
    way = np.stack([np.cos(a), np.sin(a)], -1)
    side = np.stack([way[:, 1], -way[:, 0]], -1)
    mid = (0, u.spring) + way * (u.w / 2 + far, u.rise + far)
    c = np.stack([mid + (side * s + way * t) * size / 2 for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1)
    front, back = (np.insert(c, 1, y, axis=2) for y in (-out, 0.))
    faces = [front] + [np.stack([back[:, j], back[:, k], front[:, k], front[:, j]], 1) for j, k in ((0, 1), (1, 2), (2, 3), (3, 0))]
    m.quads(u.clay.trimmed, np.concatenate(faces), tint=tint or u.clay.trim)
