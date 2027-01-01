"""Forts and churches: battlements, gun ports, corbels, leaning walls, sentry boxes, buttresses, pinnacles and pointed windows with tracery. Broken walls are in ruins.py.

Things on a wall are drawn in its own frame: x along, z up, outside is -y. Paths are as in mouldings.py: walk them with the building on the left.
Port, Lancet and Rose are openings: give their hole(x, z) to the wall and draw them at x, z like a Window.
"""
import numpy as np

from shop import stuffs
from shop.colour import tint as tint_
from shop.mesh import unit
from shop.outline import circle, fill, grow, lines, oblong
from shop.solids import floor, lathe, panel, plate, sweep

from .doors import Arch, spandrels
from .mouldings import COPES, blocks, carved, carved_strip, long_and_short, moulding, stone_tone, stones, sunk, trace, walk
from .wear import band, stain
from .windows import Window

stuffs.add("leaded", None, gain=1., rough=.16, dirt=.15)        # old coloured glass, seen dark from outside


# forts ----------------------------------------------------------------------------------------------------------

def _across(w, a, b, closed):
    """A stretch of a path that may run a little past its ends, or over the point where it closes."""
    if closed and (a < 0 or b > w.long):
        return np.concatenate([w.part(a % w.long, w.long), w.part(0, b % w.long)[1:]])
    line = w.part(max(a, 0), min(b, w.long))
    line[0] += unit(line[0] - line[1]) * max(0, -a)
    line[-1] += unit(line[-1] - line[-2]) * max(0, b - w.long)
    return line


def battlements(m, path=6., z=3., h=.75, low=.45, merlon=.9, gap=.6, thick=.45, top="cap", closed=False, stuff="stucco", tint="stucco", cap="stone"):
    """A breast wall low high with merlons h high on it, along the outer edge of a roof or a tower, round or square. Corners get a merlon bent round them.

    top: cap (a coping stone), plain, or ridge (a pointed back). cap is the coping's tint. 60 triangles a merlon with its cap, 30 without.
    """
    w = walk(path, z, closed)
    line, look = w.part(0, w.long), dict(smooth=not w.corners, limit=50)
    sweep(m, stuff, [(0, 0), (0, low), (-thick, low + .04), (-thick, 0)], line[:-1] if closed else line, closed=closed, tint=tint, **look)
    back = [(0, h + .03), (-thick / 2, h + .3), (-thick, h + .03)] if top == "ridge" else [(0, h - .03), (-.03, h), (.03 - thick, h), (-thick, h - .03)]
    foot = (-thick, .04)                                                                      # the breast wall behind stands so much higher
    for s in _merlons(w, merlon, gap, closed):
        half = max(merlon / 2, thick + .1) if any(abs(c - s) < .01 for c in w.corners) else merlon / 2          # arms long enough to get round a corner
        sweep(m, stuff, np.array([(0, .0), *back, foot]) + (0, low), _across(w, s - half, s + half, closed), tint=tint, vary=.04, **look)
        if top == "cap":
            sweep(m, "stone", np.array(COPES["saddle"]) * (thick + .12, .15) + (-thick / 2, low + h - .01), _across(w, s - half - .05, s + half + .05, closed), tint=cap, vary=.06, **look)


def _merlons(w, merlon, gap, closed):
    """Their middles: one on every corner, one flush with each open end, the rest evenly between."""
    marks = [0., *w.corners, w.long]
    inset = [0. if closed or 0 < s < w.long else merlon / 2 for s in marks]
    at = [np.linspace(a + p, b - q, max(1, round((b - a - p - q) / (merlon + gap))) + 1) for a, b, p, q in zip(marks, marks[1:], inset, inset[1:])]
    return np.unique(np.round(np.concatenate(at), 4))[:-1 if closed else None]


def corbels(m, path=6., z=3., out=.34, h=.55, gap=.7, w=.26, closed=False, stuff="stone", tint="stone"):
    """Rounded brackets in three steps with a course of stone on them, to carry battlements that stand out from a wall. z is the top. 60 triangles a bracket."""
    way, third = walk(path, 0, closed), np.array([1 / 3, 1 / 3])
    side = np.concatenate([[(0, 0)]] + [np.array([k, k]) / 3 + third * [(.62, .06), (.92, .3), (1, .72), (1, 1)] for k in range(3)] + [[(0, 1)]])
    count = max(1, round(way.long / gap))
    for s in way.long * (np.arange(count) + .5) / count:
        p = way.at(s)
        with m.at(p[0], p[1], z - h - .12, turn=way.turn(s) - 90):
            plate(m, stuff, side * (out, h), w, y=-w / 2, limit=50, tint=tint, vary=.06)
    moulding(m, path, [(0, 0), (.96, 0), (1, .1), (1, .9), (.96, 1), (0, 1)], z - .12, .12, out + .03, closed, stuff=stuff, tint=tint)


def _prism(m, stuff, plan, z0, tops, tint):
    """An upright block over a plan (counter-clockwise from above), each corner with a height of its own."""
    p, tops = np.asarray(plan, float), np.broadcast_to(np.asarray(tops, float), len(plan))
    for k, (a, b) in enumerate(zip(p, np.roll(p, -1, 0))):
        j, long = (k + 1) % len(p), float(np.linalg.norm(b - a))
        with m.along(a, b):
            panel(m, stuff, [(0, z0), (long, z0), (long, tops[j]), (0, tops[k])], tint=tint)
    m.put(stuff, np.column_stack([p, tops]), [(0, k, k + 1) for k in range(1, len(p) - 1)], tint=tint)


def gun_parapet(m, w=8., z=0., h=1.3, thick=1.6, guns=(4.,), neck=.6, mouth=1.5, stuff="coral", tint=None, cap="stone"):
    """A thick breast wall for cannon along a wall's edge, with a gap for each gun that widens outwards; guns are their places along x. Its outer face is at y = 0."""
    marks = [0., *[v for g in guns for v in (g - mouth / 2, g + mouth / 2)], w]
    narrow = [0., *[v for g in guns for v in (g - neck / 2, g + neck / 2)], w]
    for k in range(0, len(marks), 2):
        plan = [(marks[k], 0), (marks[k + 1], 0), (narrow[k + 1], thick), (narrow[k], thick)]
        _prism(m, stuff, plan, z, z + h - np.array([.14, .14, 0, 0]), tint)
        edge = np.array([plan[0], plan[1]]) + [(.004 * (k == 0), .2), (-.004 * (k == len(marks) - 2), .2)]          # its ends just inside those of the wall
        sweep(m, "stone", np.array(COPES["flat"]) * (.5, .09), np.column_stack([edge, [z + h - .13] * 2]), limit=50, tint=cap, vary=.05)
    for g in guns:          # the sill of the gap falls away outwards
        q = [(g - mouth / 2, 0, z + .3), (g + mouth / 2, 0, z + .3), (g + neck / 2, thick, z + .5), (g - neck / 2, thick, z + .5)]
        m.quads("stone", [q, [(g - mouth / 2, 0, z), (g + mouth / 2, 0, z), q[1], q[0]], [(g + neck / 2, thick, z), (g - neck / 2, thick, z), q[3], q[2]]], tint=cap)


class Port:
    """A gun port, or a slit for muskets, through a thick wall: it narrows from w x h outside to its throat. Use it like a Window. gun runs an old muzzle out of it. 240 triangles, 500 with the gun."""

    def __init__(self, w=1.1, h=.85, throat=.55, deep=.8, tint="stone", frame=.2, gun=False, stuff="stone", dark=True):
        self.w, self.h, self.throat, self.deep, self.tint, self.frame, self.gun, self.stuff, self.dark = w, h, throat, deep, tint, frame, gun, stuff, dark

    hole = Window.hole

    def draw(self, m):
        mid, half = np.array([0, self.h / 2]), oblong(self.w, self.h)
        rings = [[(x, y, z) for x, z in half * s + mid] for s, y in ((1, 0), (self.throat, self.deep * .55), (self.throat, self.deep))]
        m.quads(self.stuff, [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for a, b in zip(rings, rings[1:]) for k in range(4)], tint=self.tint)
        if self.dark:
            panel(m, "smooth", half * (self.throat + .02) + mid, y=self.deep - .004, tint="black")
        if self.frame:
            long_and_short(m, self, self.frame, .05, self.tint, self.stuff)
            far = self.w / 2 + self.frame * 1.3
            stones(m, [[(-far, -self.frame * .7), (far, -self.frame * .7), (far, 0), (-far, 0)]], .07, .014, stuff=self.stuff, tint=self.tint)
        band(m, "streaks", -self.w * .5, self.w * .5, -self.frame * .7 - .01, .9, .7)
        if self.gun:
            with m.at(0, self.deep * .5, self.h * .45, tip=90):
                lathe(m, "rust", [(.13, 0), (.11, .5), (.1, .7), (.135, .74), (.14, .8), (.105, .84), (.12, .9), (.12, .93), (.06, .935), (.055, .6), (0, .6)], seg=14, limit=40, tint="charcoal")


def battered(m, w=8., z0=0., z1=4., lean=.1, holes=(), stuff="coral", tint=None, age=.5):
    """A fort's wall leaning back as it rises, lean metres for each metre of height: from y = 0 at the foot. holes: squares (x0, z0, x1, z1) as they lie on the slope."""
    with m.at(0, 0, z0, tip=-np.degrees(np.arctan(lean))):
        long = (z1 - z0) * (1 + lean ** 2) ** .5
        panel(m, stuff, [(0, 0), (w, 0), (w, long), (0, long)], holes, tint=tint)
        band(m, "splash", 0, w, 0, min(1.2, long * .3), age)
        band(m, "streaks", 0, w, long, min(2., long * .5), age)
        for x in lines(0, w, 2.6)[:-1]:
            stain(m, m.pick(("moss", "drip", "moss")), x + m.rnd(.3, 2.2), long * m.rnd(.5, .95), m.rnd(.5, 1.2), m.rnd(.8, 1.8), age * m.rnd(.5, 1.))


def turret(m, x=0., y=0., z=3., r=.62, h=2.1, stuff="stucco", tint="stucco", trim="stone", slits=5):
    """A sentry box corbelled out from the corner of a fort: a round body with slits under a little dome. Its floor is at z. 1,350 triangles."""
    with m.at(x, y, z):
        lathe(m, "stone", trace([(0, -1.1), (.05, -1.1), (.24, -1.02, "round"), (.24, -.9), (.5, -.72, "round"), (.5, -.6), (.8, -.38, "round"), (.8, -.24), (1.08, -.06, "round"), (1.08, .04), (1., .06)], r, r * 1.3), seg=18, limit=50, tint=trim)
        lathe(m, stuff, [(r, .03), (r, h * .35), (r, h * .7), (r, h)], seg=18, tint=tint)
        lathe(m, "stone", trace([(1., 0), (1.14, .05, "wave"), (1.14, .1), (1., .12)], r, 1.) + (0, h - .06), seg=18, limit=50, tint=trim)
        t = np.radians(np.linspace(0, 90, 7))
        lathe(m, stuff, np.stack([r * np.cos(t), h + .05 + r * .9 * np.sin(t)], -1), seg=18, limit=60, tint=tint)
        lathe(m, "stone", trace([(.2, 0), (.2, .08), (.08, .14, "hollow"), (.08, .2), (0, .46, "bead"), (0, .47)], r, r) + (0, h + .03 + r * .9), seg=10, limit=50, tint=trim)
        for k in range(slits):
            with m.at(turn=-90 + 180 * (k + .5) / slits):
                blocks(m, "smooth", (-.045, -r - .012, h * .42), (.045, -r * .9, h * .72), "klr", "black", 0)
                blocks(m, "stone", [(-.11, -r - .04, h * .42 - .09), (-.11, -r - .04, h * .72)], [(.11, -r * .9, h * .42), (.11, -r * .9, h * .72 + .08)], "klrtb", trim)
        floor(m, "stone", circle(r, 18), .05, tint=trim)


# churches ---------------------------------------------------------------------------------------------------------

def buttress(m, x=0., z0=0., z1=5., w=.8, out=.9, steps=2, stuff="stone", tint="stone", cap=None, crown=0., plain=False):
    """A stepped prop against a wall, its middle at x: each step stands out less than the one below and wears a sloping stone. crown gives the last one a flat top
    with a pinnacle that high on it, plain without its carving. cap tints those stones. 160 triangles, 700 with a pinnacle, 360 with a plain one."""
    half, cap, tall = w / 2, cap or tint, z1 - z0
    deep = [*(out * np.linspace(1, max(.42, .62 * w / out) if crown else .42, steps)), 0.]
    drops = [(a - b) * 1.25 + .08 for a, b in zip(deep, deep[1:])]
    if crown:
        drops[-1] = 0.
    low = z0
    for d, after, top in zip(deep, deep[1:], z0 + tall * np.linspace(.48, 1, steps) - drops):
        panel(m, stuff, [(x - half, low), (x + half, low), (x + half, top), (x - half, top)], y=-d, tint=tint)
        for a, b in (((x + half, -d), (x + half, 0)), ((x - half, 0), (x - half, -d))):
            with m.along(a, b):
                panel(m, stuff, [(0, low), (d, low), (d, top), (0, top)], tint=tint)
        if after or not crown:
            _shed(m, x, half, d, after, top, cap)
        else:
            way = [(x - half, 0), (x - half, -d), (x + half, -d), (x + half, 0)]
            moulding(m, way, "cap", top, .12, .06, tint=cap), floor(m, "stone", way, top + .12, tint=cap)
            pinnacle(m, x, -d / 2 - .02, top + .12, crown, min(w, d) * .84, plain, tint=cap)
        band(m, "streaks", x - half, x + half, top, min(1.3, top - low), .55, y=-d)
        low = top + .05
    moulding(m, [(x - half, 0), (x - half, -out), (x + half, -out), (x + half, 0)], "base", z0, min(.4, tall * .1), .08, stuff="stone", tint=cap)


def _shed(m, x, half, d, after, top, tint):
    """The sloping stone on one step of a buttress, black where the rain runs."""
    high, long = top + .07 + (d + .05 - after) * 1.25, (d + .05 - after) * 1.6
    slope = [(0, top), (d + .05, top), (d + .05, top + .07), (after, high), (0, high)]
    with m.at(x, 0, 0, turn=-90):
        plate(m, "stone", slope if after else slope[:4], 2 * half + .1, y=-half - .05, tint=tint, vary=.04)
    with m.at(x, -d - .05, top + .07, tip=-np.degrees(np.arctan(1 / 1.25))):
        band(m, "streaks", -half - .05, half + .05, long, long, .8), band(m, "splash", -half - .05, half + .05, 0, long * .5, .7, y=-.003)


def pinnacle(m, x=0., y=0., z=0., h=2.8, w=.5, plain=False, stuff="stone", tint="stone"):
    """A church's pinnacle: a square shaft with sunk panels, a gable on each side, and a steep spire with leaves up its edges. 510 triangles, 70 plain."""
    look, shaft, half = dict(stuff=stuff, tint=tuple(stone_tone(m, tint))), h * .4, w / 2
    with m.at(x, y, z):
        if plain:
            blocks(m, stuff, (-half * 1.15, -half * 1.15, 0), (half * 1.15, half * 1.15, h * .07), "klfrt", look["tint"], 0)
            blocks(m, stuff, (-half, -half, h * .07), (half, half, shaft), "klfr", look["tint"], 0)
        else:
            moulding(m, oblong(w, w), "base", 0, h * .07, w * .12, True, **look)
        for k in range(4):
            with m.at(z=-.002 * (k % 2), turn=90 * k):                                      # or two of the gables would meet in one plane below
                if not plain:
                    with m.at(-half, -half, 0):
                        sunk(m, 0, h * .07, w, shaft, w * .16, .03, **look)
                plate(m, stuff, [(-half * 1.16, shaft - .01), (half * 1.16, shaft - .01), (0, shaft + w * .95)], half, y=-half - .05, back=False, tint=look["tint"])
                m.put(stuff, [(-half * .84, -half * .84, shaft), (half * .84, -half * .84, shaft), (0, 0, h * .94)], [(0, 1, 2)], tint=look["tint"])
        lathe(m, stuff, np.array([(0, .89), (.15, .93), (.06, .97), (0, 1.)]) * (w, h) if plain else trace([(.05, .89), (.12, .905), (.17, .935, "round"), (.05, .955, "hollow"), (.09, .975), (0, 1.)], w, h), seg=4 if plain else 6, limit=60, tint=look["tint"])
        if not plain:
            _crockets(m, w, h, shaft, look["tint"])


def _crockets(m, w, h, shaft, tint):
    """Leaves curling off the four edges of a spire."""
    for k in range(4):
        with m.at(turn=45 + 90 * k):
            for t in np.linspace(.2, .86, 5):
                r, z, e = w * .42 * 2 ** .5 * (1 - t), shaft + (h * .94 - shaft) * t, w * (.34 - .16 * t)
                carved_strip(m, "acanthus", [(0, -r + .01, z), (0, -r - e * .45, z + e * .3), (0, -r - e * .8, z + e * .9), (0, -r - e * .55, z + e * 1.15)], e * .8, sag=e * .12, tint=tint)


def _pointed(w, rise, spring, n=8, grow_=0.):
    """A pointed arch from its right foot over the tip to its left foot, n sides to each half."""
    r = (rise ** 2 + w ** 2 / 4) / w
    a = np.linspace(0, np.arccos(np.clip((r - w / 2) / (r + grow_), -1, 1)), n + 1)
    right = np.stack([w / 2 - r + (r + grow_) * np.cos(a), spring + (r + grow_) * np.sin(a)], -1)
    return np.concatenate([right, right[-2::-1] * (-1, 1)])


def _cusped(shape, n, foot, deep):
    """A light with a point of stone reaching in from each side of its head. shape is foot corners first, then the arch."""
    way = unit(np.roll(shape, -1, 0) - np.roll(shape, 1, 0))
    u = np.abs(np.arange(len(shape)) - foot - n) / n          # 0 at the tip of the arch, 1 at its feet
    return shape + np.stack([-way[:, 1], way[:, 0]], -1) * (.006 + deep * np.clip(1 - np.abs(u - .56) / .4, 0, 1) ** 1.5)[:, None]


def _foil(x, z, r, lobes, first=90.):
    """A clover with so many leaves that just fits in a circle."""
    small, n = r * {3: .52, 4: .46, 5: .39}.get(lobes, .34), 5
    far, half = r - small, np.pi / lobes
    open_ = np.pi - np.arccos(np.clip(far * np.sin(half) / small, -1, 1)) - (np.pi / 2 - half)
    a = np.radians(first) + np.repeat(np.arange(lobes) * 2 * half, n)
    b = a + np.tile(np.linspace(-open_, open_, n + 1)[:-1], lobes)
    return np.stack([x + far * np.cos(a) + small * np.cos(b), z + far * np.sin(a) + small * np.sin(b)], -1)


def _clover(x, z, r):
    """What stands in a roundel: six leaves, four in a small one, nothing in the smallest."""
    return _foil(x, z, r * .94, 4 if r < .3 else 6) if r > .12 else None


def _within(shape, p):
    """Which points lie inside an outline."""
    a, b = shape[None], np.roll(shape, -1, 0)[None]
    x, z = p[:, None, 0], p[:, None, 1]
    with np.errstate(divide="ignore", invalid="ignore"):
        hit = ((a[..., 1] > z) != (b[..., 1] > z)) & (x < a[..., 0] + (z - a[..., 1]) * (b[..., 0] - a[..., 0]) / (b[..., 1] - a[..., 1]))
    return hit.sum(1) % 2 == 1


def _roundels(main, lights, low, bar, least, most=4):
    """The biggest circles that fit between the lights and the arch over them, one after another: (x, z, r), in pairs where they stand off the middle."""
    dense = lambda p: np.concatenate([np.linspace(a, b, 9)[:-1] for a, b in zip(p, np.roll(p, -1, 0))])
    edge, out = np.concatenate([dense(s) for s in (main, *lights)]), []
    spots = np.stack(np.meshgrid(np.linspace(0, main[:, 0].max(), 30), np.linspace(low, main[:, 1].max(), 60)), -1).reshape(-1, 2)
    spots = spots[_within(main, spots) & ~np.any([_within(s, spots) for s in lights], 0)]
    for _ in range(most):
        room = np.linalg.norm(spots[:, None] - edge[None], axis=-1).min(1) - bar
        room[(spots[:, 0] > 1e-6) & (spots[:, 0] < room + bar / 2)] = 0          # its twin would run into it
        k = int(room.argmax())
        if room[k] < least:
            break
        (x, z), r = spots[k], room[k]
        for s in (1, -1) if x > 1e-6 else (1,):
            out.append((s * x, z, r))
            edge = np.concatenate([edge, circle(r, 40, s * x, z)])
        spots = spots[np.linalg.norm(spots - (x, z), axis=1) > r]
    return out


def _pierce(m, rim, holes, inner, y, tint, bevel=.022, deep=.05):
    """Tracery: a face with its openings splayed back to a second, thinner layer where the cusps are. inner: a smaller outline for every hole, or None."""
    at = lambda p, d: np.stack([p[:, 0], np.full(len(p), d), p[:, 1]], -1)
    flat = lambda p, t, d: m.put("stone", at(p, d), t, np.repeat([[0., -1, 0]], len(p), 0), p, tint=tint)
    wide = [grow(h, bevel) for h in holes]
    flat(*fill(rim, wide), y)
    for big, hole, small in zip(wide, holes, inner):
        loops = [(big, y), (hole, y + deep)] + ([(small, y + deep), (small, y + deep + .05)] if small is not None else [(hole, y + deep + .04)])
        if small is not None:
            flat(*fill(hole, [small]), y + deep)
        for (a, p), (b, q) in ((loops[0], loops[1]), (loops[-2], loops[-1])):
            net = np.stack([at(np.concatenate([b, b[:1]]), q), at(np.concatenate([a, a[:1]]), p)])
            m.quads("stone", [[net[1, k], net[1, k + 1], net[0, k + 1], net[0, k]] for k in range(len(a))], tint=tint)


DULL, BRIGHT = ("#1a2226", "#20282a", "#232b24", "#1b232d", "#2a2c28"), ("#481a1c", "#57421c", "#1c3056", "#33253f", "#1f4038")       # old glass from outside


def leaded(m, x0, z0, x1, z1, y=0., size=.19, colour=.22):
    """Old glass in lead: small diamond panes, no two quite flat, colour of them red, gold, blue and violet. 2 triangles a pane."""
    w, h = x1 - x0, z1 - z0
    nx, nz = max(1, round(w / size)), max(1, round(h / size / 1.5))
    i, j = (v.ravel() for v in np.meshgrid(np.arange(0, nx + .6, .5), np.arange(0, nz + .6, .5)))
    keep = (np.round(2 * (i + j)) % 2 == 0) & (i > 0) & (i < nx) & (j > 0) & (j < nz)          # two sets of diamonds, one in the gaps of the other
    x, z = x0 + i[keep] * w / nx, z0 + j[keep] * h / nz
    a, c = w / nx / 2 - .005, h / nz / 2 - .007
    q = np.stack([np.stack([x + p * a, 0 * x + y, z + r * c], -1) for p, r in ((0, -1), (1, 0), (0, 1), (-1, 0))], 1)
    way = unit(np.column_stack([m.dice.normal(0, .06, len(x)), -np.ones(len(x)), m.dice.normal(0, .06, len(x))]))
    light = np.array([tint_(m.pick(BRIGHT if m.chance(colour) else DULL)) * m.rnd(.7, 1.35) for _ in x])
    m.quads("leaded", q, None, np.repeat(way, 4, 0), tint=np.repeat(light, 4, 0))
    m.quads("smooth", [[(x0, y + .004, z0), (x1, y + .004, z0), (x1, y + .004, z1), (x0, y + .004, z1)]], tint="black")


class Lancet(Arch):
    """A pointed church window in a splayed stone frame. lights: how many under the one arch, with roundels and clovers over them; 0 leaves the opening free for a door.

    Use it like a Window or an Arch. 820 triangles with one light, 1,800 with two, 2,000 to 2,700 with three; plain (no cusps, hood or sill) 270, 970 and 1,300.
    """

    def __init__(self, w=1.1, h=2.8, spring=None, lights=1, tint="stone", stuff="stucco", wall="stucco", deep=.4, splay=.09, hood=True, sill=True, plain=False, colour=.22, steps=8, fillin=None):
        Arch.__init__(self, w, h, h - w * .95 if spring is None else spring, stuff, wall, deep, None, steps, fillin)
        self.lights, self.stone, self.splay, self.hood, self.sill, self.plain, self.colour = lights, tint, splay, hood and not plain, sill and not plain, plain, colour

    def line(self, grow_=0.):
        return _pointed(self.w, self.h - self.spring, self.spring, self.steps, grow_)

    def draw(self, m):
        spandrels(m, self)
        self._jambs(m)
        if self.lights:
            self._tracery(m)
        if self.hood:
            over = self.line(.13)[::-1]
            path = np.concatenate([[over[0] - (0, .22)], over, [over[-1] - (0, .22)]])
            sweep(m, "stone", trace([(.5, 0), (.5, .3), (-.1, 1, "hollow"), (-.5, 1), (-.5, 0)], .1, .09), [(x, 0, z) for x, z in path], up=(0, -1, 0), smooth=True, limit=50, ring_closed=False, tint=self.stone)
            for x, z in (path[0], path[-1]):
                carved(m, "rose", x, z - .05, .2, y=-.06, bulge=.03, tint=self.stone)
        if self.sill:
            moulding(m, (-self.w / 2 - .1, self.w / 2 + .1), "sill", -.14, .14, .1, tint=self.stone)
            band(m, "streaks", -self.w / 2, self.w / 2, -.14, 1., .5)
        if self.fillin:
            self.fillin(m, self)

    def _jambs(self, m):
        """Splayed stone from the wall's face to the tracery, then straight on through the wall."""
        s, half = self.splay, self.w / 2
        a, b = (np.concatenate([[(half + g, 0)], self.line(g), [(-half - g, 0)]]) for g in (0., -s))
        n = self.steps
        for near, far, y0, y1 in ((a, b, 0., .16), (b, b, .16, self.deep)):
            for p, q in ((0, 2), (1, n + 2), (n + 1, 2 * n + 2), (2 * n + 1, 2 * n + 3)):
                run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(near[p:q], axis=0), axis=1))])
                m.grid("stone", np.array([[(x, y0, z) for x, z in near[p:q]], [(x, y1, z) for x, z in far[p:q]]]), None, [[(r, y) for r in run] for y in (y0, y1)], tint=self.stone)
        if self.lights:
            m.quads("stone", [[(-half, 0, 0), (half, 0, 0), (half - s, .16, .1), (s - half, .16, .1)]], tint=self.stone)

    def _tracery(self, m):
        s, bar, n = self.splay, min(.075, .06 + .01 * self.w), self.steps
        rim = np.concatenate([[(s - self.w / 2, .09), (self.w / 2 - s, .09)], self.line(-s)])
        wide = (self.w - 2 * s - bar * (self.lights + 1)) / self.lights
        drop = (self.lights > 1) * (.12 * self.w + wide * .25)
        mids = np.arange(self.lights) + .5 - self.lights / 2
        lights = [self._light(x * (wide + bar), wide, self.spring - drop + (mids[-1] - abs(x)) * wide * .25, bar) for x in mids]      # the middle one a little taller
        rounds = _roundels(rim, lights, self.spring - drop, bar, max(.05, .028 * self.w)) if self.lights > 1 else []
        holes, inner = lights + [circle(r, 20, x, z) for x, z, r in rounds], [_cusped(q, n, 2, wide * .2) for q in lights] + [_clover(*c) for c in rounds]
        panes = .19 if self.w < 1.5 else .24
        if self.plain:
            inner, panes = [None] * len(holes), .4
        _pierce(m, rim, holes, inner, .16, self.stone)
        leaded(m, -self.w / 2, -.06, self.w / 2, self.h, .25, panes, self.colour)

    def _light(self, x, wide, spring, bar):
        """One light: its two lower corners and its pointed head."""
        rise = wide * .95 if self.lights > 1 else min(wide * 1.1, self.h - self.splay * 1.5 - bar - spring)
        return np.concatenate([[(x - wide / 2, .09 + bar), (x + wide / 2, .09 + bar)], _pointed(wide, rise, spring, self.steps) + (x, 0)])


class Rose:
    """A round church window with petals of stone. Use it like a Window; its hole is square and the corners are filled in. 2,900 triangles with 12 petals."""

    def __init__(self, r=1.5, petals=12, tint="stone", stuff="stucco", wall="stucco", deep=.4, colour=.45):
        self.r, self.petals, self.tint, self.stuff, self.wall, self.deep, self.colour, self.w, self.h = r, petals, tint, stuff, wall, deep, colour, 2 * r, 2 * r

    hole = Window.hole

    def draw(self, m):
        r, n, seg = self.r, self.petals, 36
        with m.at(0, 0, r):
            self._frame(m, r, seg)
            petal, eye = self._petal(np.pi / n)
            turned = [shape @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) for shape in (petal, eye) if len(shape) for a in np.arange(n) * 2 * np.pi / n]
            _pierce(m, circle(r * .945, seg), [circle(r * .17, 16)] + turned, [_foil(0, 0, r * .16, 6)] + [None] * len(turned), .16, self.tint, .016)
            leaded(m, -r, -r, r, r, .25, .21, self.colour)

    def _frame(self, m, r, seg):
        """The wall in the corners of the square, the splayed edge and the two rings of moulding on it."""
        flat, t = fill(oblong(2 * r, 2 * r), [circle(r, seg)])
        for y, way in ((0., -1), (self.deep, 1)):
            m.put(self.stuff, np.insert(flat, 1, y, axis=1), t[:, ::-way], np.repeat([[0., way, 0]], len(flat), 0), flat, tint=self.wall)
        loop = np.insert(circle(r, seg)[[*range(seg), 0]], 1, 0, axis=1)
        m.grid("stone", [loop, loop * .94 + (0, .16, 0)], tint=self.tint)
        for a, b, out in ((.13, .0, .09), (-.005, -.07, .05)):
            shape = trace([(.5, 0), (.5, .4), (0, 1, "hollow"), (-.5, .7, "round"), (-.5, 0)], a - b, out)
            sweep(m, "stone", shape, np.insert(circle(r + (a + b) / 2, seg)[::-1], 1, 0, axis=1), up=(0, -1, 0), closed=True, smooth=True, limit=50, ring_closed=False, tint=self.tint)

    def _petal(self, half):
        """One petal pointing along x, narrow at the hub and round at the rim, and the small hole between it and the next, as big as there is room for: none if that is too little."""
        r, bar, lip = self.r, max(.03 * self.r, .05), .016
        near, far = r * .24, (r * .945 - lip) / (1 + np.sin(half))
        wide = far * np.sin(half) - bar
        a = np.radians(np.linspace(-90, 90, 9))
        petal = np.concatenate([[(near, near * np.sin(half) - bar * .5)], [(near, -near * np.sin(half) + bar * .5)], np.stack([far + wide * np.cos(a), wide * np.sin(a)], -1)])
        for size in np.linspace(.1, .03, 15) * r:
            at = r * .945 - lip - .4 * bar - size
            if np.hypot(at * np.cos(half) - far, at * np.sin(half)) > wide + size + 2 * lip + .4 * bar:
                return petal, circle(size, 8, at * np.cos(half), at * np.sin(half))
        return petal, []
