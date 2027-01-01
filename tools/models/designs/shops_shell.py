"""The body that the arcaded shops of Islas del Sol share: footing, walls, strings and the places where the render has come off.

A shop is described by its look, a SimpleNamespace made in shops.py. Heights and lines are the stand-in's (kit_sol_town.island_unit): a pavement at .1 that runs
through behind the piers, the shop's wall 2.4 m behind the front, rooms above from 3.9.
"""
import math
from types import SimpleNamespace

import numpy as np

from parts import walls
from parts.mouldings import moulding
from parts.rooms import cell, pane, slice_of
from parts.wear import band, patches
from shop.solids import beam, box, panel, plate

from parts.arcades import runs

HALF, BACK, WALL, FRONT, DEEP = 5., -7., 4.6, 6.95, .42          # half the width; the back wall; the shop's wall; the face to the street; how thick that is
WALK, CEILING, DECK, EAVE, LOW = .1, 3.64, 3.9, 7.1, -.5          # the pavement; what hangs over it; the rooms' floor; where the walls end; the foot of the footing
CHIPS = .36          # no wall gets more small chips than one of this age: many of them look like spots, so where much has come off there is a Fallen


# frames -------------------------------------------------------------------------------------------------------------

def street(m, y=FRONT):
    """Something that faces the street at y: x from 0 at the left to 10 as you stand before it."""
    return m.along((HALF, y), (-HALF, y))


def rear(m):
    return m.along((-HALF, BACK), (HALF, BACK))


def side(m, way):
    """One of the two long walls: way 1 is the one at +x, which the sun and the camera like best, -1 the other."""
    return m.along((HALF, BACK), (HALF, FRONT)) if way > 0 else m.along((-HALF, FRONT), (-HALF, BACK))


def at(way, y):
    """Where y lies in that wall's frame."""
    return y - BACK if way > 0 else FRONT - y


def stretch(way, y0, y1, z0, z1):
    """A piece of that wall from y0 to y1."""
    a, b = sorted((at(way, y0), at(way, y1)))
    return [(a, z0), (b, z0), (b, z1), (a, z1)]


# walls --------------------------------------------------------------------------------------------------------------

DAMP = {None: (1., 1.), "rising": (1.4, 0.), "clean": (.5, 0.)}          # how much dirt climbs up from the foot, and how much runs down from the top


def skin(m, look, shape, holes=(), tint=None, age=None, kind=None, sores=(), damp=None, sound=False, calm=()):
    """A stretch of wall in the house's finish: render, lapped boards, or blocks. sores are the holes of a Fallen, over which the dirt runs on. damp says where
    the wet comes from, where it isn't the rain. Nothing falls off a sound one, or off a
    calm place in it: that is how one keeps a wall with one's name on it."""
    kind, tint, age = kind or look.skin, tint or look.body, look.age if age is None else age
    if kind == "boards":
        return walls.siding(m, shape, [*holes, *sores], tint, .18, age=age, cut=4.7)
    (x0, z0), x1 = np.min(shape, 0), np.max(shape, 0)[0]
    z1, chips, (up, down) = _shoulder(shape, x0), min(age, CHIPS) * look.sheds, DAMP[damp]
    panel(m, kind, shape, [*holes, *sores], 0, 1., tint=tint)
    if kind in ("stucco", "smooth") and chips and not sound:
        patches(m, "spall", x0, x1, z0, z1, chips * .52, holes=[*holes, *sores, *calm], low=chips * .45, big=1.)
    band(m, "splash", x0, x1, z0, min(.7 + .4 * age, (z1 - z0) * .4) * max(1., up), min(1., (.55 + .45 * age) * up), holes=holes)
    if down:
        runs(m, x0, x1, z1, min(1.6 + .6 * age, (z1 - z0) * .7), min(1., .25 + .75 * age), holes)
    return None


def _shoulder(shape, x0):
    """How high a wall is at its left end: a gable goes on from there."""
    return max(z for x, z in shape if abs(x - x0) < 1e-6)


def opened(m, look, shape, things=(), gone=(), **how):
    """A wall with things in it: (x, z, unit), where a unit has a hole and knows how to draw itself, as a Window does. One with a Fallen in it has no chips."""
    sores = [u.hole(x, z) for x, z, u in things if isinstance(u, Fallen)]
    skin(m, look, shape, [u.hole(x, z) for x, z, u in things if not isinstance(u, Fallen)] + list(gone), sores=sores, **{**how, "sound": how.get("sound") or bool(sores)})
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m)


class Fallen:
    """A place where the render has come away from the wall: at its rim one sees the coat that held it, then the wall itself. Set into a wall like a window; low
    ones run into the ground and stand against something at their right end, a corner or the side of a gate, where the damp has climbed highest."""

    def __init__(self, w=1.6, h=.9, tint="cream", behind="coral", tone=None, low=True, deep=.044):
        self.w, self.h, self.tint, self.behind, self.low, self.deep = w, h, tint, behind, low, deep
        self.tone = tone or ("#eee3cc" if behind == "coral" else None)

    def hole(self, x, z):
        return x - self.w / 2, z, x + self.w / 2, z + self.h

    def edge(self, m):
        """The ragged line where the render still holds, left to right over the top, or all the way round."""
        half, n = self.w / 2 - .03, 23 - 5 * self.low
        loose = m.dice.random(n)
        teeth = (loose + np.roll(loose, 1) + np.roll(loose, 2)) / 3          # render breaks in long lines with small teeth, not like a star
        if self.low:
            t, high = np.linspace(0, 1, n), np.array([0, .18, .36, .31, .6, .55, .84, .92, 1.]) * m.dice.uniform(.9, 1.1, 9)
            rise = np.interp(t, (0, .06, .2, .3, .42, .55, .7, .85, 1), high) * (.84 + .32 * teeth)
            return np.stack([t * (2 * half + .03) - half, (self.h - .04) * rise / rise.max()], -1)
        a, r = np.linspace(0, 2 * math.pi, n, endpoint=False), 1.04 - .4 * teeth - .05 * m.dice.random(n)
        r = r * (.82 + .18 * np.sin(2 * a + m.rnd(0, 6)) * np.sin(3 * a + m.rnd(0, 6)))
        return np.stack([half * np.sign(np.cos(a)) * abs(np.cos(a)) ** .7 * r, self.h / 2 + (self.h / 2 - .03) * np.sign(np.sin(a)) * abs(np.sin(a)) ** .7 * r], -1)

    def draw(self, m):
        half, line, y = self.w / 2, self.edge(m), self.deep
        frame, far = [(-half, 0), (-half, self.h), (half, self.h), (half, 0)], m.dice.uniform(.03, .11, len(line))
        panel(m, self.behind, [(-half, 0), (half, 0), (half, self.h), (-half, self.h)], y=y, cut=.5, tint=self.tone)
        if self.low:
            line[0, 1], top = 0., line[-1, 1]
            inner = np.stack([line[:, 0] + .05 * np.linspace(1, 0, len(line)), line[:, 1] - np.minimum(line[:, 1] * .4, far)], -1)
            plate(m, "stucco", [*line, frame[2], frame[1], frame[0]], y / 2, back=False, edge="cement", tint=self.tint)
            plate(m, "cement", [*inner, *line[::-1]], y / 2, y=y / 2, back=False, tint="#f6ecda")
            m.quads("cement", [[(half, y, 0), (half, 0, 0), (half, 0, top), (half, y, top)]], tint="#f6ecda")
        else:
            plate(m, "stucco", frame[::-1], y, [line], back=False, edge="cement", tint=self.tint)
        if self.low:
            band(m, "splash", -half, half, 0, self.h * .4, .5, y)
        else:
            band(m, "streaks", -half * .8, half * .8, self.h * .8, self.h * .7, .5, y)


def view(m, room, w, h, at=None):
    """As much of a room's picture as an opening w by h shows without squeezing it: the wide ones look like a room for dolls if one puts them whole behind a
    door. at says which part, 0 at its left end to 1 at the right."""
    place, share = cell(m, room), min(1., w / h / 2)
    if place[2] - place[0] < .2:
        return place
    a = (1 - share) * (m.rnd(.2, .8) if at is None else at)
    return slice_of(place, a, a + share)


def part(room, a, b):
    """A piece of one of the wide pictures, from a to b of its width, for the glass of a door: both of its leaves show it."""
    return slice_of(cell(FIRST, room), a, b)


FIRST = SimpleNamespace(pick=lambda names: names[0])          # part() knows what it wants


def den(room="bar", deep=1.3, walls_="tan", more=.27, at=None):
    """The room behind a door that stands open, as the door's extra: a floor, three walls, and its picture at the back. It is wider than the door by more on
    each side. 32 triangles."""
    def draw(m, u):
        half, y0, y1, h = u.w / 2 + more, u.deep + .02, u.deep + deep, u.h + .05
        a, b, c, d = (-half, y0), (half, y0), (half, y1), (-half, y1)
        m.quads("smooth", [[(*a, 0), (*d, 0), (*d, h), (*a, h)], [(*c, 0), (*b, 0), (*b, h), (*c, h)], [(*a, h), (*d, h), (*c, h), (*b, h)]], tint=walls_)
        m.quads("terracotta", [[(-half, .002, .004), (half, .002, .004), (*c, .004), (*d, .004)]])          # from the wall's face on, or one looks down through the sill
        w, top = u.w / 2 + .001, u.tall + .001          # the wall round the door as one sees it from inside, over a transom too, and the edges between its two sides
        m.quads("smooth", [[(q, y0, z), (p, y0, z), (p, y0, h), (q, y0, h)] for p, q, z in ((-half, -w, 0), (w, half, 0), (-w, w, top))], tint=walls_)
        m.quads("smooth", [[(-w, .03, 0), (-w, y0, 0), (-w, y0, top), (-w, .03, top)], [(w, y0, 0), (w, .03, 0), (w, .03, top), (w, y0, top)],
                           [(-w, .03, top), (-w, y0, top), (w, y0, top), (w, .03, top)]], tint=walls_)
        if u.case == "wood":          # the boards round the door have no backs, and their edges stand a little way into it
            m.quads("gloss", [[(q, .0005, 0), (p, .0005, 0), (p, .0005, top), (q, .0005, top)] for p, q in ((-w, .005 - w), (w - .005, w))], tint=u.trim)
        pane(m, view(m, room, 2 * half, h, at), -half, 0, half, h, (-half, 0, half, h), y1, .85)
    return draw


def sealed(m, u):
    """Strips behind the cracks round a door's leaves, as the door's extra: where the light over them begins, at both sides and at the foot."""
    half, y = u.w / 2, u.deep * .55 + .036
    for a, b in (((-half, u.tall), (half, u.tall)), ((-half, 0), (-half, u.tall)), ((half, 0), (half, u.tall)), ((-half, .015), (half, .015))):
        beam(m, "gloss", (a[0], y, a[1]), (b[0], y, b[1]), .05, .012, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=u.tint)


def aloft(m, u):
    """The extra of a door upstairs that opens on nothing: as it has no step, one would look into the house over its foot."""
    half = u.w / 2
    sealed(m, u), m.quads("stone", [[(-half, 0, .004), (half, 0, .004), (half, u.deep, .004), (-half, u.deep, .004)]], tint=u.trim)


def footing(m, look):
    """What shows of the ground floor's foot where the land falls away, along the sides and the back."""
    path = [(-HALF, WALL), (-HALF, BACK), (HALF, BACK), (HALF, WALL)]
    for a, b in zip(path, path[1:]):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, look.foot, [(0, LOW), (long, LOW), (long, 0), (0, 0)], y=-.02, cut=1.6, tint=look.foottone)
            m.quads(look.foot, [[(0, -.02, 0), (long, -.02, 0), (long, 0, 0), (0, 0, 0)]], tint=look.foottone)
            patches(m, "spall", 0, long, LOW + .1, -.01, .3, -.02)


def body(m, look):
    """The two long walls and the back, each in two storeys, with what is set into them."""
    for way in (1, -1):
        low, high = look.sides[way]
        with side(m, way):
            storey(m, look, way, stretch(way, BACK, WALL, 0, DECK), low)
            opened(m, look, stretch(way, BACK, look.reach[way], DECK, EAVE), [(at(way, y), z, u) for y, z, u in high], **finish(look, way))
    low, high = look.rear
    with rear(m):
        storey(m, look, 0, [(0, 0), (10, 0), (10, DECK), (0, DECK)], low)
        top = [(0, DECK), (10, DECK), (10, EAVE), (HALF, EAVE + look.peak), (0, EAVE)] if look.peak else [(0, DECK), (10, DECK), (10, EAVE), (0, EAVE)]
        opened(m, look, top, [(x + HALF, z, u) for x, z, u in high], **finish(look, 0))
        if look.peak:          # where its gable stands on it
            moulding(m, (0, 10), "string", EAVE - .1, .18, .06, tint=look.trim, joint=0, steps=1)
    if look.upskin:
        ground = lambda a, b, z=DECK: beam(m, "gloss", (a - .03, -.014, z), (b + .03, -.014, z), .1, .05, up=(0, -1, 0), bevel=.006, cut=3., hide="b", end="flat", tint=look.trim)
        for way in (1, -1):          # the board that lapped ones start from: one looks up into the lowest of them from the yard
            with side(m, way):
                ground(*sorted((at(way, BACK), at(way, look.reach[way]))))
        with rear(m):
            ground(0, 10, DECK - .004)


def finish(look, way):
    """What the upper walls of one side (0 is the back) are finished in: look.raw names those that nobody ever had the money to render."""
    return dict(kind="block", tint="#bdb7aa", age=.9) if way in look.raw else dict(kind=look.upskin)


def storey(m, look, way, shape, things):
    """A ground floor wall, its foot painted in another colour up to look.dado where the house has one."""
    put = [(at(way, p) if way else p + HALF, z, u) for p, z, u in things]
    if way in look.raw:
        return opened(m, look, shape, put, **finish(look, way))
    if not look.dado:
        return opened(m, look, shape, put, tint=look.ground, age=look.groundage)
    (x0, _), (x1, _), (_, top), _ = shape
    holes = [u.hole(x, z) for x, z, u in put]
    walls.render(m, [(x0, 0), (x1, 0), (x1, look.dado), (x0, look.dado)], holes, look.low, "stucco", min(1., look.age * 1.3), cut=1.)
    opened(m, look, [(x0, look.dado), (x1, look.dado), (x1, top), (x0, top)], put, tint=look.ground, age=look.groundage)
    for a, b in clear(x0, x1, look.dado, holes + _scars(look, way, top)):
        beam(m, "stucco", (a, -.008, look.dado), (b, -.008, look.dado), .05, .03, up=(0, -1, 0), bevel=.01, hide="b", end="flat", cut=2., tint=look.trim)
    return None


def _scars(look, way, top):
    """Where another house once stood against this side, from y to y: nobody drew the line on there."""
    ends = [sorted((at(way, y0), at(way, y1))) for w, y0, y1 in look.scars if w == way]
    return [(a, 0, b, top) for a, b in ends]


def clear(a, b, z, holes):
    """What is left of a line along a wall at height z between its openings."""
    return [(p, q) for p, q in walls.free(a, b, [(h[0], h[2]) for h in holes if h[1] < z < h[3]]) if q - p > .1]


def ring(y=None):
    """Round the building at the front line y, or at the street's."""
    y = FRONT if y is None else y
    return [(HALF, y), (-HALF, y), (-HALF, BACK), (HALF, BACK)]


def strings(m, look, z=DECK - .08, h=.2, out=.07, kind="string", y=None, tint=None):
    """A moulding round the whole house where one storey stands on the other, and what the rain has drawn below it."""
    line = ring(y)
    if look.upper == "turret":          # cut off where a round room sits on the corner, or its tip would show under that
        line[:1] = [(HALF, FRONT - .3), (HALF - .3, FRONT)]
    moulding(m, line, kind, z, h, out, True, tint=tint or look.trim, steps=1, joint=0)
    for a, b in [e for e in zip(line, line[1:] + line[:1]) if math.dist(*e) > 1]:
        with m.along(a, b):
            runs(m, .05, math.dist(a, b) - .05, z, .8, look.age * .9)


def strips(m, look, z0, z1, y=None, wide=.34, out=.03, tint=None, back=True, stuff="stucco"):
    """The house's corners: flat bands of render, painted like the trim, or boards if its walls are."""
    y = FRONT if y is None else y
    for sx in (-1, 1):
        for sy, edge in ((1, y), (-1, BACK))[:1 + back]:
            if (sx, sy) in look.skip:
                continue
            x0, x1 = sorted((sx * (HALF + out), sx * (HALF - wide)))
            y0, y1 = sorted((edge + sy * out, edge - sy * wide))
            box(m, stuff, (x0, y0, z0), (x1, y1, z1), bevel=.012, cut=1.2, hide="tb" + ("l" if sx > 0 else "r") + ("k" if sy > 0 else "f"), tint=tint or look.trim)
