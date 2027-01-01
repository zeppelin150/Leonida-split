"""What four landmarks of old Cayo Hueso share: the clapboard wall with its table of openings, closed blinds, painted boards, brass plates and the ground
they stand on. The houses themselves: the oldish one in lm_houses3_old.py, the light in lm_houses3_light.py, its keeper's house in lm_houses3_keeper.py,
and the little off-white one in lm_houses3_white.py."""
import math

import numpy as np

from parts import porch, walls
from parts.wear import free, patches
from parts.windows import Window, casing, shutter
from shop import letters
from shop.outline import grow, rounded
from shop.solids import beam, box, floor, panel, plate

WHITE, TRIM, BLIND = "#e6e5de", "#f1efe7", "#2f453b"            # old white paint, the newer white of boards and sashes, the nearly black green of the blinds


def face(m, a, b, things=(), shape=None, foot=.5, high=3., tint=WHITE, age=.25, corners=(1, 1), rise=.125, gone=(), trim=TRIM):
    """Lapped boards from a to b, left to right from outside. shape is its outline if it isn't level. things are (along, height of the sill, window or door).
    corners says which of its ends have a corner board, gone which places something else hides. foot is where the lowest board begins."""
    long = math.dist(a, b)
    shape = walls.slab(long, high - foot, foot) if shape is None else shape
    holes = [u.hole(x, z) for x, z, u in things]
    shape = np.asarray(shape, float)
    foot = shape[:, 1].min()
    tall = [(x, shape[abs(shape[:, 0] - x) < .01, 1].max()) for x in (0., shape[:, 0].max())]
    with m.along(a, b):
        walls.siding(m, shape, holes + list(gone), tint=tint, rise=rise, age=age)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
        for (x, top), side in [(t, s) for t, s, on in zip(tall, (1, -1), corners) if on]:
            walls.corner(m, x, foot - .02, top, .11, .024 if side > 0 else .021, trim, side=side)
        sill(m, long, foot - .068, things, trim)


def sill(m, long, z, things, tint):
    """The board under the lowest lap, its top just below it, or the lap would lie in the dark, with a strip behind the gap. It stops at the casing of a door."""
    doors = [(x - u.w / 2 - .09, x + u.w / 2 + .09) for x, low, u in things if low < z + .078]
    for a, b in free(0, long, doors):
        beam(m, "gloss", (a, -.014, z), (b, -.014, z), .05, .13, bevel=.006, hide="r", tint=tint)
        m.quads("paint", [[(a, .003, z + .05), (b, .003, z + .05), (b, .003, z + .09), (a, .003, z + .09)]], tint=tint)


class Shut(Window):
    """A window behind closed louvres. The wall runs on behind it, for nobody can look in."""

    def __init__(self, w=.8, h=1.4, leaves=2, shade=BLIND, pitch=.06, plain=True, **rest):
        super().__init__(w, h, shade=shade, pitch=pitch, plain=plain, **{"trim": TRIM, "age": .25, **rest})
        self.leaves = leaves

    def hole(self, x, z):
        return x, z, x, z

    def draw(self, m):
        casing(m, self)
        w = self.w / self.leaves
        m.quads("dark", [[(-self.w / 2, -.022, 0), (self.w / 2, -.022, 0), (self.w / 2, -.022, self.h), (-self.w / 2, -.022, self.h)]], tint="black")
        for k in range(self.leaves):
            with m.at(-self.w / 2 + k * w + .003, -.026, .004, lean=m.dice.normal(0, .15)):
                shutter(m, w - .006, self.h - .01, self.shade, pitch=self.pitch, plain=self.plain)


def sash(w=.85, h=1.5, **how):
    """A white sash window with six small panes in each half and dark blinds folded back."""
    return Window(w, h, **{"panes": (3, 2), "shutters": "louvre", "shade": BLIND, "trim": TRIM, "pitch": .055, "age": .25, "room": "home", **how})


# words -----------------------------------------------------------------------------------------------------------

def put(text, font, x, z, wide, high):
    """A line of words as large as fits into wide by high, its middle at x, z. Small ones come with fewer corners."""
    return letters.moved(letters.lay(text, font, fit=(wide, high), fine=.05 if high < .12 else None), x, z)


def lettered(m, shape, lines, tint, rim=None, thick=.03, age=.3, back=False, stuff="paint"):
    """A board sawn to a shape with painted words, its back at y = 0. lines: (words, font, paint, x, z, wide, high)."""
    shape = np.asarray(shape, float)
    plate(m, stuff, shape, thick, y=-thick, back=back, limit=50, tint=tint)
    paint = [(ink, put(text, font, x, z, wide, high)) for text, font, ink, x, z, wide, high in lines]
    if rim:
        paint.append((rim, [[grow(shape, -.022), grow(shape, -.04)[::-1]]]))
    letters.flat(m, "paint", paint, -thick - .003)
    if age:
        (x0, z0), (x1, z1) = shape.min(0) + .05, shape.max(0) - .05
        patches(m, "chips", x0, x1, z0, z1, age * .3, -thick - .006, cut=.3, low=.3)


def brass(m, x, z, w, h, lines, y=0., ink="#2a2018"):
    """A brass plate screwed to a wall, polished in the middle and brown at its rim: what every old house in the town has beside its door."""
    with m.at(x, y, z):
        plate(m, "brass", rounded(w + .03, h + .03, .018), .0105, y=-.012, limit=50, tint="#6b4a22")          # on a round tower one sees in behind it
        plate(m, "brass", rounded(w, h, .012), .006, y=-.018, back=False, limit=50, tint="gold")
        letters.flat(m, "paint", [(ink, put(text, font, 0, at, wide, high)) for text, font, at, wide, high in lines], -.0195)
        for s in (-1, 1):
            for q in (-1, 1):
                box(m, "brass", (s * (w / 2 - .018) - .006, -.022, q * (h / 2 - .018) - .006), (s * (w / 2 - .018) + .006, -.017, q * (h / 2 - .018) + .006), bevel=0, hide="f", tint="umber")


# ground ------------------------------------------------------------------------------------------------------------

def ground(m, lo, hi, z=.05, stuff="lawn", tint="#dccfb6", holes=(), low=-.6, skirt="#9c8f78", cut=2.2):
    """A level piece of ground from corner lo to corner hi, with earth down its four sides where the land falls away."""
    (x0, y0), (x1, y1) = lo, hi
    floor(m, stuff, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, holes, cut=cut, tint=tint)
    c = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for a, b in zip(c, c[1:] + c[:1]):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "concrete", [(0, low), (long, low), (long, z), (0, z)], cut=3., tint=skirt)


def path(m, lo, hi, z, stuff="concrete", tint="#cfc8b8", edge=.012, cut=1.2):
    """A slab to walk on, lying in the grass with its rim just out of it."""
    box(m, stuff, (*lo, z - .05), (*hi, z), bevel=edge, cut=cut, hide="b", tint=tint)


def piers(m, spots, z0, z1, w=.4, stuff="whitebrick", tint=WHITE):
    for x, y in spots:
        porch.pier(m, x, y, z0, z1, w, stuff, tint, cap=False)
