"""The stair hall of the Instituto, as far as one sees from the street: a marble stair with painted tiles on its risers, blue and white tiles round the walls as
high as your chest, a brass lamp with ten arms, and somebody's umbrella.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import mouldings, rooms
from parts.walls import slab
from parts.wear import stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from .lm_duval_bits import sitters
from .lm_duval_inst import CHALK, DEEP, FLOOR, face
from .lm_duval_inst_loggia import CEIL, DOOR, WOOD

NEAR, FAR, WIDE = DEEP + .26, 9.3, 2.9                              # from the glass doors to the wall behind the stair, half the room
FOOT, STEPS, RISER, GOING, HALF_ = 5.7, 11, .17, .28, 1.15          # the stair
TOP = FOOT + STEPS * GOING                                          # where its landing starts
DADO = 1.5


def stair_hall(m):
    """Walls, stair, lamp."""
    shell(m)
    stair(m)
    rails(m)
    picture(m)
    lamp(m)
    odds(m)


def shell(m):
    """Three walls in tiles below and plaster above, a door in each side wall, the back of the front wall, floor and ceiling."""
    low = FLOOR
    for a, b, holes in (((-WIDE, FAR), (WIDE, FAR), []), ((WIDE, FAR), (WIDE, NEAR), [(1.5, 0, 2.6, 2.6)]), ((-WIDE, NEAR), (-WIDE, FAR), [(2.84, 0, 3.94, 2.6)])):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            panel(m, "azulejo", slab(long, DADO, low), holes, cut=1.2), panel(m, "azulejoband", slab(long, .16, low + DADO), holes, cut=1.2)
            panel(m, "smooth", slab(long, CEIL - low - DADO - .16, low + DADO + .16), holes, cut=1.2, tint="#f1e8cf")
            mouldings.moulding(m, [(0, 0), (long, 0)], "string", z=low + DADO + .15, h=.06, out=.03, stuff="smooth", tint=CHALK, joint=0), mouldings.moulding(m, [(0, 0), (long, 0)], "shelf", z=CEIL - .18, h=.18, out=.14, stuff="smooth", tint=CHALK, joint=0)
            for x0, _, x1, z1 in holes:
                side_door(m, x0, x1, z1)
    corners = [(-WIDE, NEAR), (WIDE, NEAR), (WIDE, FAR), (-WIDE, FAR)]
    floor(m, "checker", corners, low + .002, cut=1.2, tint="#e3dccb"), floor(m, "smooth", corners, CEIL, cut=1.6, flip=True, tint="#f3ecd8")
    with m.at(0, NEAR, 0, turn=180):
        face(m, np.concatenate([[(-WIDE, low), (-DOOR.r, low)], DOOR.line(0.)[::-1], [(DOOR.r, low), (WIDE, low), (WIDE, CEIL), (-WIDE, CEIL)]]), tint="#f1e8cf", cut=1.6, stuff="smooth")


def side_door(m, x0, x1, z1):
    """A dark pair of doors in a white frame, with what they lead to over them."""
    box(m, "varnish", (x0, 0, FLOOR), (x1, .06, z1), bevel=0, hide="bf", tint=WOOD)
    for a, b in ((x0 + .08, (x0 + x1) / 2 - .05), ((x0 + x1) / 2 + .05, x1 - .08)):
        for v0, v1 in ((.35, 1.1), (1.25, 2.45)):
            box(m, "varnish", (a, -.02, v0), (b, 0, v1), bevel=.008, hide="f", tint="#6b4128")
    for lo, hi, hide in (((x0 - .1, -.05, FLOOR), (x0, .0, z1 + .1), "fb"), ((x1, -.05, FLOOR), (x1 + .1, .0, z1 + .1), "fb"), ((x0, -.05, z1), (x1, .0, z1 + .1), "f")):
        box(m, "smooth", lo, hi, bevel=.006, hide=hide, tint=CHALK)
    writing.flat(m, "gloss", [("#8a3128", moved(lay("TEATRO" if x0 < 2 else "AULAS", "roman", fit=(.9, .17), space=.1, fine=.1), (x0 + x1) / 2, z1 + .28))], -.003)


def stair(m):
    """Eleven white steps worn in the middle, painted tiles between them, a landing, and the first steps of the two flights that go on from it."""
    for k in range(STEPS):
        y, z = FOOT + k * GOING, FLOOR + k * RISER
        box(m, "azulejoband", (-HALF_, y, z), (HALF_, y + .02, z + RISER - .03), bevel=0, hide="lrtbf")
        box(m, "marble", (-HALF_ - .03, y - .03, z + RISER - .035), (HALF_ + .03, y + GOING + (.018 if k < STEPS - 1 else -.03), z + RISER), bevel=.008, hide="f", tint="#ece7da")
    z = FLOOR + STEPS * RISER
    box(m, "marble", (-WIDE, TOP - .03, z - .05), (WIDE, FAR, z), bevel=.008, cut=1.4, hide="lrf", tint="#ece7da")
    m.quads("smooth", [[(-WIDE, TOP, FLOOR), (-HALF_, TOP, FLOOR), (-HALF_, TOP, z - .05), (-WIDE, TOP, z - .05)], [(HALF_, TOP, FLOOR), (WIDE, TOP, FLOOR), (WIDE, TOP, z - .05), (HALF_, TOP, z - .05)]], tint="#e9dfc6")
    for s in (-1, 1):
        q = [(s * HALF_, FOOT, FLOOR), (s * HALF_, TOP, FLOOR), (s * HALF_, TOP, z)]
        q += [(s * HALF_, FOOT + (k + u) * GOING, FLOOR + (k + v) * RISER - .03 * v) for k in range(STEPS) for u, v in ((0, 0), (1 - .03 / RISER, 1), (0, 1))]          # and under each tread
        m.put("smooth", np.array(q), np.arange(len(q)).reshape(-1, 3)[:, ::s], np.array([[s, 0, 0.]] * len(q)), tint="#e9dfc6")
        for k in range(5):
            x0 = HALF_ + .1 + k * GOING
            a, b = sorted((s * x0, s * WIDE))
            box(m, "marble", (a, TOP + .1, z + k * RISER), (b, FAR, z + (k + 1) * RISER), bevel=.008, hide="bf", tint="#e3dccb")
    stain(m, "blot", 0, FOOT + .6, 1., 1.2, .25, FLOOR + .19, flat=True)


def rails(m):
    """Iron bars with a knot in each second one under a round brass rail, which begins on a marble post with a lamp on it."""
    z0, z1, slope = FLOOR + .92, FLOOR + STEPS * RISER + .92, RISER / GOING
    for s in (-1, 1):
        x = s * (HALF_ - .08)
        for k in range(STEPS):
            y = FOOT + (k + .5) * GOING
            base = FLOOR + (k + 1) * RISER
            rod(m, "iron", (x, y, base), (x, y, z0 + (y - FOOT) * slope), .009, 4, end="none", tint="#1b1c1e")
            if k % 2:
                lathe(m, "brass", [(0, -.05), (.026, 0), (0, .05)], x, y, base + .42, 6, limit=100, tint="gold")
        tube(m, "brass", [(x, FOOT - .1, z0 - .04), (x, TOP, z1), (x + s * .25, TOP + .05, z1 + .03), (s * WIDE, TOP + .05, z1 + 1.)], .028, 8, tint="gold")
        box(m, "marble", (x - .11, FOOT - .3, FLOOR), (x + .11, FOOT - .08, FLOOR + .98), bevel=.015, hide="b", tint="#ece7da"), box(m, "marble", (x - .14, FOOT - .33, FLOOR + .98), (x + .14, FOOT - .05, FLOOR + 1.04), bevel=.012, tint="#ece7da")
        lathe(m, "brass", [(.07, 0), (.03, .05), (.02, .4), (.05, .43), (.03, .432)], x, FOOT - .19, FLOOR + 1.04, 8, tint="gold")
        lathe(m, "lamp", [(.04, 0), (.1, .07), (.11, .13), (.07, .21), (0, .23)], x, FOOT - .19, FLOOR + 1.47, 10, limit=80, tint="#ffedc8")


def picture(m):
    """Over the landing, the founders: eleven men and one woman in a heavy gilt frame, with a brass lamp over them."""
    w, h, z = 2.5, 1.35, 3.72
    with m.at(0, FAR, 0):
        for a, b in (((-w / 2, z - h / 2), (w / 2, z - h / 2)), ((w / 2, z - h / 2), (w / 2, z + h / 2)), ((w / 2, z + h / 2), (-w / 2, z + h / 2)), ((-w / 2, z + h / 2), (-w / 2, z - h / 2))):
            beam(m, "gloss", (a[0], -.05, a[1]), (b[0], -.05, b[1]), .14, .09, up=(0, -1, 0), bevel=.02, tint="#b98f3c")
        people = [(-.95 + .32 * k + .15 * r, z - .3 + .27 * r + m.rnd(-.03, .03)) for r in range(2) for k in range(7 - r)]
        block = [[np.array([(-w / 2, z - h / 2), (w / 2, z - h / 2), (w / 2, z + h / 2), (-w / 2, z + h / 2)])]]
        floor_ = [[np.array([(-w / 2, z - h / 2), (w / 2, z - h / 2), (w / 2, z - .42), (-w / 2, z - .42)])]]
        writing.flat(m, "smooth", [("#8c7a58", block), ("#5d4c34", floor_)] + sitters(people[7:], .95, "#2f2a26") + sitters(people[:7]), -.02)
        rod(m, "brass", (-.35, -.2, z + .78), (.35, -.2, z + .78), .03, 8, tint="gold"), rod(m, "brass", (0, 0, z + .74), (0, -.2, z + .78), .01, 5, tint="gold")


def lamp(m):
    """Ten brass arms with little shades, on a chain."""
    y, z = 5.0, 3.35
    rod(m, "brass", (0, y, z + .4), (0, y, CEIL), .01, 5, end="none", tint="gold")
    lathe(m, "brass", [(0, -.25), (.05, -.2), (.02, -.14), (.1, -.04), (.11, .04), (.04, .1), (.03, .3), (.07, .36), (0, .42)], 0, y, z, 10, tint="gold")
    for k in range(10):
        a = k * np.pi / 5
        way = np.array([np.cos(a), np.sin(a), 0])
        t = np.linspace(0, 1, 6)
        arm = np.array([0, y, z]) + way * (.08 + .47 * t)[:, None] + np.stack([0 * t, 0 * t, -.16 * np.sin(t * np.pi) + .06 * t], -1)
        tube(m, "brass", arm, .009, 4, end="none", tint="gold")
        lathe(m, "lamp", [(0, .1), (.06, .02), (.07, .02), (.035, .12), (0, .13)], *arm[-1], 7, limit=70, tint="#ffe9bd")
    lathe(m, "gloss", [(0, CEIL - .06), (.18, CEIL - .03), (.2, CEIL)], 0, y, 0, 12, tint=CHALK)


def odds(m):
    """A table with leaflets, a stand with one umbrella, and an upright piano waiting for four men."""
    with m.at(-2.55, 5.0, FLOOR, turn=-90):
        rooms.table(m, 0, 0, 1.1, .45, .8, tint="#6b4128")
        for k in range(3):
            box(m, "smooth", (-.4 + k * .3, -.12, .8), (-.2 + k * .3, .12, .83 + .02 * k), bevel=0, hide="b", tint=("#e9c86a", "#b9d4d2", "#e2a08a")[k])
    with m.at(2.53, 6.9, FLOOR, turn=90):
        piano(m)


def piano(m):
    """An upright piano with its lid up, two keys short. 150 triangles."""
    for lo, hi in (((-.74, -.28, .06), (.74, .3, .62)), ((-.74, -.02, .62), (.74, .3, 1.22)), ((-.78, -.06, 1.22), (.78, .32, 1.26)), ((-.74, -.32, .62), (-.66, 0, .8)), ((.66, -.32, .62), (.74, 0, .8))):
        box(m, "varnish", lo, hi, bevel=.01, hide="b", tint="#43281a")
    box(m, "plastic", (-.66, -.3, .68), (.66, -.1, .71), bevel=.003, hide="b", tint="#ece6d4")
    for k in range(25):
        if k % 7 not in (2, 6):
            x = -.62 + k * .05
            box(m, "plastic", (x - .01, -.22, .71), (x + .01, -.1, .725), bevel=0, hide="bf", tint="#1b1a1a")
    box(m, "smooth", (-.2, -.05, .84), (.2, -.03, 1.1), bevel=0, hide="f", tint="#efe8d4")
