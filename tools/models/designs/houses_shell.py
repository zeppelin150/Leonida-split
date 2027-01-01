"""What a clapboard house on Islas del Sol stands on and is closed in by: foundation, lapped walls with their trim, a porch's ceiling. Roofs are in houses_roofs.py.

Walls and eaves go round a house counter-clockwise from above, so that from outside they run left to right, as m.along wants them.
"""
import math

import numpy as np

from parts import porch, walls, wear
from parts.doors import Arch, Door
from shop.mesh import unit
from shop import outline
from shop.outline import grow, span
from shop.solids import beam, floor

from . import houses_worn
from .houses_light import Kitchen, Light, corner, grille, seal

FLOOR, FRONT, EDGE, LOW = .7, 3.8, 6., -.8          # the floor, the front wall, the porch's edge, and how far down the foundation goes
FOOT, SILL = .5, .36                                 # where the boards start, and the timber under them


class Look:
    """A house's paints, and how they have fared: age 0 is fresh, 1 has lost a good part of it. wind is where the weather comes from, as (x, y): walls that
    look that way have suffered, those in the lee hardly. frames is the paint round the windows, if it isn't that of the other trim."""

    def __init__(self, body, trim="white", shade="teal", door=None, age=.5, rise=.13, high=4., pitch=.075, wind=(0, -1), frames=None):
        self.body, self.trim, self.shade, self.door, self.age, self.rise, self.high, self.pitch = body, trim, shade, door or shade, age, rise, high, pitch
        self.wind, self.frames = unit(np.array(wind, float)), frames or trim

    def worn(self, a, b):
        """How much of its paint the wall from a to b has lost. The front wall has a porch before it."""
        much = self.age * (.3 + 1.1 * max(0., float(unit(np.array([b[1] - a[1], a[0] - b[0]], float)) @ self.wind)))
        return min(1., much) * (.5 if a[1] == b[1] == FRONT else 1.)

    def win(self, w=.85, h=1.8, shutters="louvre", **more):
        """A tall window for the porch, where people walk past it."""
        return self.far(w, h, shutters, soft=.005, **more)

    def far(self, w=.95, h=1.6, shutters=None, **more):
        """One for the sides and the back."""
        return Light(w, h, shutters=shutters, **{**dict(trim=self.frames, shade=self.shade, pitch=self.pitch, age=self.age), **more})

    def way_in(self, w=.95, h=2.1, style="panel", **more):
        """The front door."""
        return Door(w, h, style, **{**dict(tint=self.door, trim=self.trim, extra=seal), **more})

    def out_back(self, w=.9, h=2.05, style="glass", **more):
        """The kitchen door: glass above and a panel below, or plank."""
        return Kitchen(w, h, style, **{**dict(tint=self.door, trim=self.trim), **more})


def sides(ring):
    """The walls of a house from its corners: each from its left end to its right, seen from outside."""
    return [(tuple(a), tuple(b)) for a, b in zip(ring, np.roll(np.asarray(ring, float), -1, 0))]


# walls --------------------------------------------------------------------------------------------------------

def wall(m, look, a, b, things=(), rise=0., high=None, end=None, gone=(), tint=None, age=None, crown=None, clip=0., coat=None, ends=(True, True)):
    """Lapped boards from a to b up to high, with corner boards, a board that throws the water off the foundation and one along the top.

    end is the height on the right where the top slopes, rise what a gable adds in the middle. things are (along, up from the floor, window or
    door), and gone the places that something else hides. crown puts the board along the top, as gables have one and eaves hide theirs. clip is the
    share of a gable's rise that is cut off level, as clipped cuts its roof. coat lays the boards, where one paint all over won't do. ends tells which
    of the two get a corner board: where a wing goes on in line with the house, the house's own board covers the joint.
    """
    wide, high, worn = math.dist(a, b), high or look.high, look.worn(a, b) if age is None else age
    tops = _tops(wide, high, end, rise, clip)
    shape = [(0, FOOT), (wide, FOOT)] + [(x, z + .05) for x, z in tops[::-1]]
    holes = [u.hole(x, FLOOR + up) for x, up, u in things] + list(gone) + _by_the_shutters(a, b, things, look.rise) + _under_a_slope(wide, high, end, look.rise)
    with m.along(a, b):
        (coat or lapped)(m, shape, holes, tint or look.body, look.rise, worn)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        _rained_on(m, look.rise, wide, things, worn * (coat is None))                                        # a coat knows best where it is worn
        _trim(m, look, wide, tops, rise if crown is None else crown, ends, worn)


def _boards(x, low, top, rise):
    """A cut of no width through all the boards between low and top, and through none of them only half way."""
    return x, FOOT + rise * math.floor((low - FOOT) / rise), x, FOOT + rise * math.floor((top - FOOT) / rise)


def _by_the_shutters(a, b, things, rise):
    """Cuts through the boards just outside folded shutters. Light is measured at the corners, and a board from one window to the next, whose ends both lie
    behind shutters, would come out grey. In the shade of the porch that doesn't show."""
    wide = 0 if a[1] == b[1] == FRONT else math.dist(a, b)
    pairs = [(x, FLOOR + up, u.w + u.wide + .03, u.h) for x, up, u in things if getattr(u, "shutters", None) in ("louvre", "board", "panel")]
    return [_boards(x, z, z + high, rise) for mid, z, far, high in pairs for x in (mid - far, mid + far) if .1 < x < wide - .1]


def _under_a_slope(wide, high, end, rise):
    """The same for the boards close under a sloping top, whose ends lie in the dark of the eaves at one side and of the joint at the other. The cuts stop
    below the slope: a board that it cuts slantwise would come to a point above it."""
    return [_boards(wide * t, min(high, end) - .3, high + (end - high) * t - .04, rise) for t in ((.14, .38, .62, .86) if wide > 2.5 else (.5,))] if end else []


def _rained_on(m, rise, wide, things, worn):
    """Where a wall loses its paint first: on its lowest boards, which the ground splashes, and under the windows, where the water runs off the sills."""
    if worn < .08:
        return
    for a, b in wear.free(.08, wide - .08, [(x - u.w / 2 - .12, x + u.w / 2 + .12) for x, up, u in things if up < .25]):
        _splashed(m, rise, a, b, worn)
    for x, up, u in things:
        if up > .25:
            _under_a_sill(m, rise, x, FLOOR + up - .08, u.w / 2 + u.wide, worn)


def _splashed(m, rise, a, b, worn):
    """The three lowest boards from a to b, each worn less, and less of it, than the one below."""
    for k in range(3 if b - a > .4 else 0):
        if m.chance(.95 - .25 * k):
            _bare(m, rise, *(sorted(m.dice.uniform(a, b, 2)) if k else (a, b)), FOOT + k * rise, .5 + .28 * worn - .05 * k)


def _under_a_sill(m, rise, x, sill, half, worn):
    """Streaks from both ends of a sill, and the two boards below it bare in places."""
    for s in (-1, 1):
        wear.stain(m, "drip", x + s * half, sill, .15, m.rnd(.35, .8) * (.5 + worn), .25 + .5 * worn, -.0215)
    for k in (1, 2):
        _bare(m, rise, x - half - m.rnd(-.1, .25), x + half + m.rnd(-.1, .25), FOOT + (int((sill - FOOT) / rise) - k) * rise, .54 + .24 * worn - .04 * k, .0008)


def _flaked(m, shape, holes, rise, worn):
    """Places in the open wall where the paint has let go: a few large ones, worst in the middle and thinning out over the boards about it, more of them
    low down and towards the ends. The shared boards can chip by themselves, but they do it all over a wall and in an even pattern."""
    (x0, z0), (x1, z1) = np.min(shape, 0), np.max(shape, 0)
    for n in range(round((x1 - x0) * (z1 - z0) * worn * .2 + m.rnd(-.3, .6))):
        at, row, far, tall = m.dice.random(), int(m.dice.random() ** 1.9 * (z1 - z0) / rise), m.rnd(.45, 1.15), m.dice.integers(2, 7)
        at = at if m.chance(.4) else at ** 3 if m.chance(.5) else 1 - at ** 3
        for k in range(tall):
            near, low, x = 1 - abs(2 * (k + .5) / tall - 1), z0 + (row + k) * rise, x0 + at * (x1 - x0) + m.rnd(-.16, .16)
            half = far * (.3 + .7 * near)
            for a, b in _open(shape, holes, low, low + rise, x - half, x + half):
                _bare(m, rise, a, b, low, .55 + (.07 + .28 * worn) * near * m.rnd(.75, 1.15), .0016 + n % 4 * .0008)


def _open(shape, holes, low, top, a, b):
    """The parts of a board between a and b that are on the wall, and not in an opening."""
    left, right = span(shape, top) or (0, 0)
    return wear.free(max(left, a), min(right, b), [(h[0], h[2]) for h in holes if h[1] < top and h[3] > low])


def _bare(m, rise, x0, x1, low, much, out=0.):
    """Paint gone from a board between x0 and x1, mostly along its lower edge, where it stays wet longest, and less towards the ends. Two such places may
    meet on one board: out is how much further than others this one lies before it, so that they don't flicker."""
    if x1 - x0 < .06:
        return
    xs, slide = [x0, x0 + (x1 - x0) * m.rnd(.15, .4), x1 - (x1 - x0) * m.rnd(.15, .4), x1], m.dice.uniform(0, 5, 2)
    rows = [[(x, y, z) for x in xs] for y, z in ((-.0222 - out, low), (-.0062 - out, low + rise))]
    fade = [[.46, much + m.rnd(-.03, .05), much + m.rnd(-.03, .05), .46], [.44, .49, .49, .44]]
    m.grid("chips", rows, uv=np.array(rows)[..., ::2] + slide, fade=np.clip(fade, 0, 1).ravel())


def _tops(wide, high, end, rise, clip):
    """The line a wall ends in: level, falling to end on the right, or a gable whose point may be cut off."""
    if not rise:
        return [(0, high), (wide, end or high)]
    peak = [(wide / 2 * (1 + s * clip), high + rise * (1 - clip)) for s in ((-1, 1) if clip else (0,))]
    return [(0, high), *peak, (wide, high)]


def lapped(m, shape, holes, tint, rise, age):
    """Boards in one paint, in longer pieces than the shared ones have, which saves a third, and with the wear where I want it."""
    walls.siding(m, shape, holes, tint=tint, rise=rise, age=0, cut=2.1)
    _flaked(m, shape, holes, rise, age)


def halves(left, right):
    """A coat for a wall with two owners: each has painted as far as the middle."""
    def coat(m, shape, holes, tint, rise, age):
        mid = (min(x for x, _ in shape) + max(x for x, _ in shape)) / 2
        for x0, x1, paint in ((-9, mid, left), (mid, 99, right)):
            lapped(m, outline.clip(np.array(shape, float), np.array([(x0, -9), (x1, -9), (x1, 99), (x0, 99)], float)), holes, paint, rise, age)
    return coat


def _trim(m, look, wide, tops, crown, ends, worn):
    """The boards that finish a wall: its corners, its foot, and its top where the eaves don't hide it."""
    for x, side, z, here in ((0, 1, tops[0][1], ends[0]), (wide, -1, tops[-1][1], ends[1])):
        if here:
            corner(m, x, FOOT - .15, z, side, look.trim, worn)
    low = [(x, -.02, FOOT - .08) for x in (.05 * ends[0], wide - .05 * ends[1])]
    beam(m, "paint", *low, .05, .15, bevel=.006, cut=2.5, tint=look.trim)                            # just clear of the first board
    houses_worn.board(m, *((x, -.045, z) for x, _, z in low), (0, -1, 0), .138, worn, .2 + .4 * worn, 1.1)
    for (x0, z0), (x1, z1) in zip(tops, tops[1:]) if crown else ():
        out = -.022 - .002 * (z1 < z0)                                                                # one lies over the other at the peak
        beam(m, "paint", (x0, out, z0 - .08), (x1, out, z1 - .08), .03, .2, bevel=.005, cut=2.5, tint=look.trim)


def strip(m, look, a, b, z0, z1):
    """The part of a wall that shows between a lower roof at z0 and its own eaves."""
    with m.along(a, b):
        wide = math.dist(a, b)
        lapped(m, [(0, z0), (wide, z0), (wide, z1 + .05), (0, z1 + .05)], (), look.body, look.rise, look.worn(a, b))


# what it stands on ---------------------------------------------------------------------------------------------

def solid(m, ring, stuff="coral", tint=None, vents=2.9, gone=()):
    """A foundation wall all round, a little behind the boards, with iron vents to keep the floor dry. gone are the sides that a porch hides."""
    for a, b in (pair for k, pair in enumerate(sides(grow(ring, -.05))) if k not in gone):
        wide = math.dist(a, b)
        with m.along(a, b):
            walls.render(m, walls.slab(wide, FOOT - LOW, LOW), stuff=stuff, tint=tint, age=.6)
            for k in range(round(wide / vents)):
                grille(m, (k + .5) * wide / round(wide / vents), .25, frame=tint or "chalk")


def plinth(m, stuff="coral", tint=None, x=5.42, y=5.94, back=FRONT, vents=0.):
    """The same under the three open sides of a front porch, with a vent every so many metres."""
    back -= .07                                                        # to meet the foundation, which stands a little behind the boards
    for a, b in (((x, back), (x, y)), ((x, y), (-x, y)), ((-x, y), (-x, back))):
        wide = math.dist(a, b)
        with m.along(a, b):
            walls.render(m, walls.slab(wide, FOOT - LOW, LOW), stuff=stuff, tint=tint, age=.5)
            for k in range(round(wide / vents) if vents else 0):
                if abs(wide * (k + .5) / round(wide / vents) - wide / 2) > 1.5 or wide < 3:        # the steps stand before the middle
                    grille(m, (k + .5) * wide / round(wide / vents), .25, frame=tint or "chalk")


def arcade(m, a, b, spots, wide=1.3, stuff="coral", tint=None):
    """A foundation wall from a to b with low barred arches, which keep the floor dry and the goats out; spots are their middles along it."""
    arch, low, high, long = Arch(wide, .56, .3, stuff, tint, .3, steps=8), -.12, .56, math.dist(a, b)
    with m.along(a, b):
        walls.render(m, walls.slab(long, FOOT - LOW, LOW), [arch.hole(x, low) for x in spots], stuff=stuff, tint=tint, age=.6)
        m.quads("dark", [[(0, .003, FOOT), (long, .003, FOOT), (long, .31, FOOT), (0, .31, FOOT)], [(long, .31, LOW), (0, .31, LOW), (0, .31, FOOT), (long, .31, FOOT)]], tint="black")          # its top and its back, seen between the boards of the porch
        for x in spots:
            with m.at(x, 0, low):
                arch.draw(m)
                m.quads("dark", [[(-wide / 2, .29, 0), (wide / 2, .29, 0), (wide / 2, .29, high), (-wide / 2, .29, high)]], tint="black")
                m.quads(stuff, [[(-wide / 2, 0, 0), (wide / 2, 0, 0), (wide / 2, .3, 0), (-wide / 2, .3, 0)]], tint=tint)              # seen where the ground falls away
                for k in range(1, 6):
                    u = k / 3 - 1
                    beam(m, "iron", (u * wide / 2, .07, 0), (u * wide / 2, .07, .3 + .26 * math.sqrt(1 - u * u)), .016, .016, up=(0, -1, 0), bevel=0, end="none", tint="charcoal")


def piers(m, ring, stuff="block", tint="chalk", wide=.42, gap=2.5):
    """Piers under a timber sill, and the dark between them."""
    for a, b in sides(grow(ring, -wide / 2)):
        long = math.dist(a, b)
        count = max(1, round(long / gap))
        for k in range(count):
            porch.pier(m, *(np.array(a) + (np.array(b) - a) * k / count), LOW, SILL, wide, stuff, tint, cap=False)
    for a, b in sides(grow(ring, -.07)):
        beam(m, "bare", (*a, SILL + .07), (*b, SILL + .07), .12, .15, bevel=0, cut=4, tint="grey")
    dark = grow(ring, -.75)
    for a, b in sides(dark):
        m.quads("dark", [[(*a, LOW), (*b, LOW), (*b, SILL + .1), (*a, SILL + .1)]], tint="charcoal")
    for a, b, c, d in zip(*(np.roll(r, -k, 0) for r in (np.asarray(ring, float), dark) for k in (0, 1))):
        m.quads("dark", [[(*q, SILL + .12) for q in (a, c, d, b)]], tint="umber")


def skirt(m, a, b, kind="slats", tint="white", low=-.12, top=SILL, y=.06):
    """Closes the gap under a floor from a to b: level slats, crossed laths or upright boards, running through behind the piers' faces."""
    with m.along(a, b):
        wide = math.dist(a, b)
        if kind == "laths":
            porch.lattice(m, 0, low, wide, top, tint, y, gap=.2, wide=.05)
        for z in np.arange(low + .05, top - .03, .115) if kind == "slats" else ():
            beam(m, "paint", (.006, y, z), (wide - .006, y, z), .02, .085, bevel=0, cut=4, tint=tint, vary=.08)
        for x in np.arange(.45, wide - .42, .145) if kind == "boards" else ():                # there is a pier at either end
            if not m.chance(.03):
                beam(m, "paint", (x, y, low - m.rnd(0, .08)), (x, y, top), .125, .02, up=(0, -1, 0), bevel=0, cut=4, tint=tint, vary=.08)


def ceiling(m, x0, y0, x1, y1, z, tint="haint", gap=1.05):
    """Boards under a porch roof in the pale blue that is said to keep wasps and ghosts away, with battens across them."""
    floor(m, "paint", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, cut=1.1, flip=True, tint=tint)
    count = max(1, round((x1 - x0) / gap))
    for k in range(count + 1):
        x = x0 + (x1 - x0) * k / count
        beam(m, "paint", (x, y0, z - .008), (x, y1, z - .008), .05, .02, bevel=0, hide="t", tint=tint)
