"""The Birdman's House: its plan, its walls, and the windows and doors in them.

Five bays behind six plain square posts. Downstairs the porch runs along the whole front; upstairs it is let in between two corner rooms that stand
out as far as the posts do. The back is the same once more, only plainer.
"""
from types import SimpleNamespace

import numpy as np

from parts import doors, walls
from parts.doors import Door
from parts.rooms import cell, one_room, pane
from parts.wear import band
from parts.windows import Window
from shop.solids import beam, box, floor, sweep

from .lm_houses2_openings import French, Light, Shut, louvred, panelled
from .lm_houses2_worn import boarded

X, FRONT, BACK = 5.85, 4.85, -5.25                       # the corners of the house, porches and all
WALL, REAR = 2.62, -3.25                                 # the walls behind the porches
FLOOR, UPPER, PLATE, RISE = .86, 4.14, 6.86, 3.85        # the two floors, where the walls end, how far the roof climbs from there
POSTS, ROOM, THICK = (5.7, 3.72, 1.02), 3.57, .3         # where the posts stand, left and right of the middle; how far in the corner rooms reach
MID, DEEP = (FRONT + BACK) / 2, FRONT - BACK
WHITE, SEA, LEAF, DARK, GREY = "#ecebe3", "#5c9e8c", "#3f7d54", "#24503c", "#97999a"   # the walls, three greens, the porch floors
DOOR = "#3b6451"                                          # the front door


def house(m):
    from . import lm_houses2_bird_garden as garden, lm_houses2_bird_porch as porch, lm_houses2_bird_roof as roof
    ground_floor(m)
    upper_floor(m)
    ends(m)
    porch.porches(m)
    roof.roof(m)
    garden.garden(m)


def face(m, a, b, z, shape, things=(), age=.4, cut=1.5, low=.4):
    """One wall from a to b, left to right as one stands before it: lapped boards, and what is let into them as (along, up, what). low: how wet its foot gets."""
    with m.along(a, b, z):
        boarded(m, shape, [u.hole(x, h) for x, h, u in things], WHITE, age, cut, low=low)
        for x, h, u in things:
            with m.at(x, 0, h):
                u.draw(m)


# the walls ------------------------------------------------------------------------------------------------------

def ground_floor(m):
    """Front and back, under the porches. Each window lights one side of the house, the door the hall between them."""
    high = UPPER - FLOOR - .3
    window = lambda room: Window(.94, 1.74, panes=(3, 2), trim=WHITE, hood="cap", room=room, extra=panelled(DARK), age=.3)
    face(m, (X, WALL), (-X, WALL), FLOOR, walls.slab(2 * X, high), [(3.02, .6, window("lamp")), (X, 0, Entrance()), (2 * X - 3.02, .6, window("glow"))], .35, .9)
    kitchen = Door(.92, 2.08, "screen", tint=DARK, trim=WHITE, knob="lever", room="kitchen", age=.5, extra=_behind)
    hall = French(1.24, 2.2, WHITE, WHITE, "dark")
    face(m, (-X, REAR), (X, REAR), FLOOR, walls.slab(2 * X, high), [(2.3, .72, _plain("floral")), (4.45, 0, kitchen), (6.7, 0, hall), (9.5, .72, _plain("sill"))], .6)
    for a, b in (((X, WALL), (-X, WALL)), ((-X, REAR), (X, REAR))):
        with m.along(a, b, FLOOR):                          # half of each corner board; the other half is on the end of the house
            for x, side in ((0, 1), (2 * X, -1)):
                walls.corner(m, x, -.02, high, .12, tint=WHITE, side=side, age=0)


def _behind(m, u):
    """What one sees through the wire of the kitchen door."""
    pane(m, cell(m, "kitchen"), -u.w / 2, 0, u.w / 2, u.h, (-u.w / 2, 0, u.w / 2, u.h), u.deep + .015, .8)


def _plain(room, shade=None, w=.86, h=1.45, solid=None):
    """A window for upstairs, the back and the ends. shade paints its louvred shutters, solid its panelled ones."""
    return Light(w, h, louvred(shade) if shade else panelled(solid) if solid else None, room, WHITE)


def upper_floor(m):
    """Two corner rooms and the porch between them, in front and behind."""
    high = PLATE - UPPER
    glazed = lambda w: French(w, 2.12, WHITE, WHITE, m.pick(("gap", "sheer", "drapes")))
    for front, wall, way in ((FRONT, WALL, 1), (BACK, REAR, -1)):
        paint = LEAF if way > 0 else SEA
        for a, b in ((X, ROOM), (-ROOM, -X)):
            face(m, (way * a, front), (way * b, front), UPPER, walls.slab(X - ROOM, high), [((X - ROOM) / 2, .5, _plain(m.pick(("sheer", "lamp", "gap")), paint, .9, 1.42))], .45)
        side = _plain("dark", SEA, .86, 1.45)
        face(m, (way * ROOM, wall), (-way * ROOM, wall), UPPER, walls.slab(2 * ROOM, high), [(1.3, .5, side), (ROOM, 0, glazed(1.3)), (2 * ROOM - 1.3, .5, side)], .3)
        deep = abs(front - wall)
        for a, b in (((way * ROOM, front), (way * ROOM, wall)), ((-way * ROOM, wall), (-way * ROOM, front))):
            face(m, a, b, UPPER, walls.slab(deep, high), [(deep / 2, 0, glazed(1.06))], .3)


def ends(m):
    """The two gable ends: a door with a window on each side, four windows over them and two more under the roof."""
    low = WALL - REAR
    for way, room in ((1, "glow"), (-1, "sheer")):
        _gable_end(m, way)
        a, b = ((X, REAR), (X, WALL)) if way > 0 else ((-X, WALL), (-X, REAR))
        door = Door(1.2, 2.16, "glass" if way > 0 else "panel", tint=WHITE if way > 0 else DARK, trim=WHITE, double=True, room=room, age=.4)
        pair = [(.98, .62, _plain("gap", None, .82, 1.6, DARK)), (low - .98, .62, _plain("sill", None, .82, 1.6, DARK))]
        face(m, a, b, FLOOR, walls.slab(low, UPPER - FLOOR - .1), pair + [(low / 2, 0, door)], .6, low=1.3)
        with m.along(a, b, FLOOR):
            for x, side in ((0, 1), (low, -1)):
                walls.corner(m, x, -.02, UPPER - FLOOR - .1, .17, tint=WHITE, side=side)


def _gable_end(m, way):
    """Upstairs at one end. One window on each side has been shut since the daughters left; the newest paint is on the one the street sees."""
    high, shut, green = PLATE - UPPER, 3 if way > 0 else 1, 0 if way < 0 else -1
    row = [(x, .5, _plain(room, LEAF if (k == 0) == (green == 0) else SEA)) for k, (x, room) in enumerate(((1.14, "sheer"), (3.7, "drapes"), (6.4, "gap"), (8.96, "bamboo")))]
    row[shut] = (row[shut][0], .5, Shut(.86, 1.42, SEA, WHITE))
    attic = [(x, high + .62, _plain("dark", None, .74, 1.16)) for x in (DEEP / 2 - 1.05, DEEP / 2 + 1.05)]
    a, b = ((X, BACK), (X, FRONT)) if way > 0 else ((-X, FRONT), (-X, BACK))
    face(m, a, b, UPPER, walls.gable(DEEP, high, RISE + .02), row + attic, .36)


# what is let into them ------------------------------------------------------------------------------------------

class Entrance:
    """The front door: two dark leaves, a narrow light on each side, a flat column outside each, and a deep moulded head over it all."""
    door, jamb, light, high = .62, .74, 1.0, 2.42                    # half the door, and out to the edge of each thing beside it

    def hole(self, x, z):
        return x - self.light, z, x + self.light, z + self.high

    def draw(self, m):
        deep, h = .17, self.high
        walls.reveals(m, [(-self.light, 0, self.light, h)], deep, "gloss", WHITE, "lrt")
        box(m, "dock", (-self.light - .04, -.08, -.05), (self.light + .04, deep, .02), bevel=.01, hide="b", tint="#8b8376")
        with one_room(m, (-self.light, 0, self.light, h)):
            for s in (-1, 1):
                self._side(m, s, deep)
        for s in (-1, 1):
            with m.at(s * self.door, .1, .02, mirror=s > 0):
                self._leaf(m, self.door - .003, h - .07)
        box(m, "gloss", (-.02, .068, .02), (.02, .09, h - .05), bevel=.004, hide="f", tint=DOOR)
        box(m, "gloss", (-self.door, .05, h - .06), (self.door, deep, h), bevel=.006, hide="ftlr", tint=WHITE)
        self._head(m)

    def _side(self, m, s, deep):
        """A post beside the door, three panes over a panel, and the flat column on the wall."""
        a, b = sorted((s * self.jamb, s * self.light))
        x0, x1 = sorted((s * self.door, s * self.jamb))
        box(m, "gloss", (x0, -.012, .02), (x1, deep, self.high), bevel=.008, hide="bt", tint=WHITE)
        box(m, "gloss", (a, .05, .02), (b, deep, .8), bevel=0, hide="bflr", tint=WHITE)
        with m.at(0, .05, 0):
            doors.field(m, SimpleNamespace(tint=WHITE), a + .035, .14, b - .035, .68, .03)
        box(m, "gloss", (a, .03, .76), (b, .1, .82), bevel=.006, tint=WHITE)
        place, top = cell(m, "sheer"), self.high - .05
        pane(m, place, a, .82, b, top, (-self.light, 0, self.light, self.high), .1)
        for z in np.linspace(.82, top, 4)[1:-1]:
            box(m, "gloss", (a, .075, z - .014), (b, .1, z + .014), bevel=.003, tint=WHITE)
        box(m, "gloss", (a, .03, top - .014), (b, deep, self.high), bevel=.004, hide="t", tint=WHITE)
        p0, p1 = sorted((s * (self.light - .01), s * (self.light + .19)))
        box(m, "gloss", (p0, -.05, .2), (p1, .0, self.high), bevel=.006, hide="fbt", tint=WHITE)
        box(m, "gloss", (p0 + .055, -.062, .3), (p1 - .055, -.045, self.high - .1), bevel=.005, hide="f", tint=WHITE)
        box(m, "gloss", (p0 - .02, -.075, -.02), (p1 + .02, .0, .21), bevel=.008, hide="fb", tint=WHITE)

    def _leaf(self, m, w, h, tint=DOOR):
        """Two long narrow panels side by side, dark as a piano."""
        look, lock = dict(tint=tint, vary=.02, up=(0, -1, 0), bevel=.005, hide="b"), .3
        for x, wide in ((.055, .11), (w / 2, .1), (w - .055, .11)):
            beam(m, "gloss", (x, 0, 0), (x, 0, h), wide, .046, **look)
        for z0, z1 in ((0, lock), (h - .16, h)):
            beam(m, "gloss", (.1, .001, (z0 + z1) / 2), (w - .1, .001, (z0 + z1) / 2), z1 - z0, .044, end="none", **look)
        for a, b in ((.11, w / 2 - .05), (w / 2 + .05, w - .11)):
            doors.field(m, SimpleNamespace(tint=tint), a, lock, b, h - .16, .035)
        doors.handle(m, w - .065, 1.02, "brass")
        box(m, "brass", (w - .088, -.027, .9), (w - .044, -.022, 1.1), bevel=.002, hide="f", tint="#a8843f")

    def _head(self, m):
        """A plain beam on the columns, a cornice as deep as a shelf over that."""
        wide, z = self.light + .21, self.high
        box(m, "gloss", (-wide, -.06, z), (wide, .0, z + .2), bevel=.006, hide="f", tint=WHITE)
        box(m, "gloss", (-wide - .012, -.075, z + .155), (wide + .012, .0, z + .2), bevel=.006, hide="f", tint=WHITE)
        crown = [(0, 0), (.05, 0), (.05, .03), (.1, .09), (.19, .12), (.19, .17), (.225, .2), (.225, .235), (0, .235)]
        sweep(m, "gloss", crown, [(-wide, 0, z + .2), (-wide, -.05, z + .2), (wide, -.05, z + .2), (wide, 0, z + .2)], ring_closed=False, limit=50, tint=WHITE)
        floor(m, "gloss", [(-wide - .22, -.27), (wide + .22, -.27), (wide + .22, 0), (-wide - .22, 0)], z + .434, tint=WHITE)
        band(m, "streaks", -wide, wide, z + .17, .3, .3, y=-.078)
