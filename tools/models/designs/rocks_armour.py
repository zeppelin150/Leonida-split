"""What holds the beach at Cayo Secreto: ten metres of quarried stone tipped in front of a storm wall, with concrete cubes and tetrapods thrown in where the
last hurricane had pulled some out. It is set down in long rows, ninety times over, a hand's width above the sea: so both ends stop along a cut, and nothing lies
here that one would know again twelve metres on. +y is the sea."""
import numpy as np

from parts import docks, rocks, wear
from shop.mesh import spin, unit
from shop.order import model
from shop.solids import box, plate, tube

WALL, TOP = -3.5, 1.5
# rows of blocks from the wall to the toe: y, how high their middles lie, and how far apart they are
ROWS = ((-2.55, .62, 1.75), (-1.15, .28, 1.95), (.3, -.02, 1.8), (1.75, -.42, 2.0), (3.0, -.62, 2.2))
CUBES = {(1, 1): 15, (2, 4): 38, (3, 1): 70, (3, 5): 24, (0, 4): 52}          # row and number of the ones that are concrete, and how they are turned
# the tetrapods: where the middle of each is, and how it is turned, tipped and leant; one sits as it was cast, the others have rolled
LEGS = (((4.0, 2.2, .12), (10, 24, 8)), ((-3.3, 2.35, -.02), (75, 128, 20)), ((.6, .95, .42), (200, 100, -28)))
FEET = ((0, 0, 1.), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33))


def _cut(p, f):
    """Closed where the next length of the row begins, and against the wall."""
    return np.maximum(f, np.maximum(np.abs(p[:, 0]) - 6.02, WALL + .09 - p[:, 1]))


class Heap:
    """Blocks as they fell: where each lies, how it is turned, how large it is, and the planes along which it has split."""

    def __init__(self, m):
        self.blocks = []
        for r, (y, z, gap) in enumerate(ROWS):
            first = -6 + gap * (.35 if r % 2 else .78)
            for k in range(int((11.9 - gap * .5) / gap) + 1):
                cube = CUBES.get((r, k))
                x = first + k * gap + m.rnd(-.12, .12)
                x = np.clip(x, -5.3, 5.3)
                half = np.array((.68, .68, .68)) if cube else np.array((m.rnd(.78, 1.08), m.rnd(.62, .85), m.rnd(.48, .68)))
                way = spin(cube, m.rnd(8, 24), m.rnd(-14, 14)) if cube else spin(m.rnd(0, 180), m.rnd(-26, 26), m.rnd(-22, 22))
                chips = [(unit(m.dice.normal(0, 1, 3)), m.rnd(.66, .84)) for _ in range(3)]
                self.blocks.append((np.array((x, y + m.rnd(-.15, .15), z + m.rnd(-.1, .12))), way, half, chips, bool(cube)))

    def parts(self, p, cubes):
        """How far outside each block of one kind."""
        for at, way, half, chips, cube in self.blocks:
            if cube == cubes:
                q = (p - at) @ way
                far = rocks.slab(q, (0, 0, 0), half, .07 if cube else .1)
                for to, share in chips:
                    far = np.maximum(far, (q @ to - share * np.abs(half * to).sum()) if not cube else far)
                yield far

    def stone(self, p):
        out = np.min(list(self.parts(p, False)), 0)
        return _cut(p, out + .06 * rocks.clouds(p, .55, 3, 2) + .035 * rocks.knives(p, .4, 5, 1))

    def cast(self, p):
        """The cubes and the tetrapods."""
        out = np.min(list(self.parts(p, True)), 0)
        for mid, turned in LEGS:
            mid, way = np.array(mid), spin(*turned)
            for to in FEET:
                out = np.minimum(out, rocks.pole(p, (mid, mid + way @ unit(np.array(to)) * 1.12), (.36, .25)))
        return _cut(p, out + .012 * rocks.clouds(p, .3, 6, 2))

    def which(self, p):
        """The number of the block each corner belongs to."""
        return np.argmin([far for far in self.parts(p, False)], 0)


def _quarried(heap):
    """Every block came off another lorry: some white, some yellow, some grey, all dark and green towards the toe."""
    sea = rocks.coast(tide=.35, honey=.45, birds=.25, sooty=.5, spray=1.6, seed=4)
    shades = ("#d9d2c2", "#c9b48d", "#a7a398", "#cfc8b6", "#b9a98a", "#96938b", "#e0d9c8")

    def paint(s):
        c, one = sea(s), heap.which(s.p)
        own = np.array([rocks._ink(shades[k * 5 % 7]) for k in range(one.max() + 1)])[one]
        dry = rocks.rise(s.z, .1, .8)[:, None]
        return c * (1 - .65 * dry) + own * (.62 + .38 * s.up[:, None].clip(0, 1)) * .65 * dry
    return paint


def _cement(s):
    mid = rocks.clouds(s.p, .7, 3)
    c = rocks.ink(np.tile(rocks._ink("#d6d2c8"), (len(s.p), 1)), "#aca89e", .5 + .5 * mid)
    c = rocks.ink(c, "#a06a3e", .5 * rocks.rise(rocks.noise(s.p, (.3, .3, 1.6), 4), .45, .8))
    return rocks.shore(s, c * (1 - .5 * s.hollow)[:, None], .2, .7, mid)


@model("sol_secreto_rock_armour_01", dirt=.5, ground=None)
def rock_armour(m, n):
    heap = Heap(m)
    docks.seawall(m, (6, WALL), (-6, WALL), TOP, -1.2, age=.9)
    _back(m)
    low = (-6.1, WALL + .05, -1.2)
    rocks.sculpt(m, heap.stone, low, (6.1, 4.25, 1.9), .085, 6200, _quarried(heap), reach=.3, wide=.25, fine=1.6)
    rocks.sculpt(m, heap.cast, low, (6.1, 4.25, 1.9), .07, 2300, _cement, reach=.3, wide=.2, both=("cement", "cement"))
    _slings(m, heap)


def _slings(m, heap):
    """The iron loops by which the crane held the cubes, rusted through on some of them."""
    for at, way, half, _, cube in heap.blocks:
        if cube and m.chance(.8):
            loop = [(-.16, 0, half[2] - .05), (-.13, 0, half[2] + .13), (.13, .03, half[2] + .14), (.16, 0, half[2] - .05)]
            tube(m, "rust", [at + way @ np.array(q) for q in loop], .016, 5, end="none")


def _back(m):
    """The side towards the beach: the wall's own thickness, closed at both cut ends, and the ribs that keep the sea from pushing it over."""
    box(m, "cement", (-5.99, WALL - .3, -1.2), (5.99, WALL - .002, TOP - .12), bevel=0, cut=1.2, hide="ft")
    box(m, "cement", (-5.985, WALL - .31, TOP - .215), (5.985, WALL + .09, TOP - .012), bevel=0, hide="fktb")
    for x in (-4.5, -1.5, 1.5, 4.5):
        with m.at(x + .15, WALL - .298, 0, turn=90):
            plate(m, "cement", [(.02, -1.2), (.02, .95), (-.06, .95), (-.3, .1), (-.3, -1.2)], .3, vary=.06)
    with m.along((-5.99, WALL - .3), (5.99, WALL - .3)):
        wear.band(m, "streaks", 0, 11.98, TOP - .22, .8, .6, y=-.003)
        wear.band(m, "splash", 0, 11.98, .1, .5, .7, y=-.004)
