"""The lawn before the Little Off-White House: concrete walks the navy poured, croton beds, a flagpole, a board, and a stone with more brass than stone."""
import math

from parts import birds, gardens, masonry, planting, plants_more, porch, rooftop, signs_more
from shop.outline import rounded
from shop.solids import beam, box, floor, lathe

from .lm_houses3 import TRIM, brass, ground, lettered, path

NEAR, FAR, SIDE = 7.4, -7.4, 15.9
INK = "#2a3a4a"


def lawn(m, edge, fore, high, door):
    ground(m, (-SIDE, FAR), (SIDE, NEAR), .03, "lawn", "#dfe2bb")
    path(m, (door - .85, edge + .95), (door + .85, NEAR - .02), .055)
    path(m, (-SIDE + .02, 6.15), (SIDE - .02, 7.1), .05)
    beds(m, edge, fore, door)
    board(m, -4.6, 5.95)
    stone(m, door + 2.15, 5.6)
    signs_more.flag(m, "flag_sol", 1.25, -12.1, 5.55, mast=True, pole=8.6, wind=.5)
    lathe(m, "concrete", [(.34, 0), (.34, .1), (.1, .14), (.05, .2)], -12.1, 5.55, .02, 14, limit=40, tint="#cfc8b8")
    for k in range(9):
        a = k * 2 * math.pi / 9
        gardens.stone(m, (-12.1 + .5 * math.cos(a), 5.55 + .5 * math.sin(a), .05), .09, "coral", "#eceade", plain=True)
    painter(m, 13.1, fore + .2)
    for x, high_, lean in ((7.7, 7.0, .15), (-7.3, 7.3, .1)):
        plants_more.royal(m, high_, 15, 2.5, .17, lean, x=x, y=5.45, z=.03, plain=True)
    birds.hen(m, -2.2, 6.6, .05, 130, "standing", "brown")
    for k, (x, kind) in enumerate(((.6, "white"), (1.3, "barred"))):
        birds.hen(m, x - 3.2, 5.2 + .3 * k, .03, 200 + 60 * k, "pecking", kind)
    side_steps(m, high)
    behind(m)


def beds(m, edge, fore, door):
    """Crotons along the foot of the porch, clipped by a man who was once in the navy."""
    look = dict(plain=True, rim=None)
    for x0, x1, y, mix, tall in ((-9.5, door - 2.1, edge, "show", .8), (door + 2.1, 8.9, edge, "show", .75), (-14.6, -9.9, edge, "yard", .65), (9.1, 12.2, fore, "show", .7)):
        with m.at(0, 0, .02):
            planting.thicket(m, [(x1, y + .1), (x0, y + .1), (x0, y + .85), (x1, y + .85)], mix, tall, (0,), .8, **look)
        masonry.edging(m, [(x0, y + .9), (x1, y + .9)], "flat")


def behind(m, wall=-6.6):
    """Along the back: what likes the shade and is never clipped, between the doors, and two iron boxes on a slab that hum all summer."""
    for x0, x1, mix, tall in ((-11.7, -7.5, "shade", .8), (-5.3, 1.6, "yard", .6), (9.5, 14., "shade", .7)):
        with m.at(0, 0, .02):          # its fallen leaves clear of the lawn
            planting.thicket(m, [(x0, wall - .03), (x1, wall - .03), (x1, wall - .68), (x0, wall - .68)], mix, tall, (0,), .8, plain=True, rim=None)
    for x in (-9.9, 11.6):          # one old monstera each, climbing out of the bed
        with m.at(x, wall - .36, .03):
            gardens.leafy(m, "monstera", 1.1, 12, .44, .5, plain=True)
    box(m, "concrete", (4.3, wall - .76, -.3), (6.9, wall - .04, .09), bevel=.012, hide="b", tint="#c9c2b2")
    for x in (5., 6.1):
        with m.at(x, wall - .42, .07, turn=180):
            rooftop.condenser(m, .74, .56, .74, fall=0.)
    for k, x in enumerate((2.55, 3.15)):          # bins, one of them the cook's
        lathe(m, "zinc", [(0, 0), (.22, 0), (.25, .6), (.27, .62), (.27, .66), (.24, .7), (.06, .76), (.05, .8), (0, .8)], x, wall - .36 - .04 * k, .03, 14, limit=40)


def board(m, x, y):
    """The name, for visitors who are not sure it is the one."""
    with m.at(x, y, 0, turn=180):
        for s in (-1, 1):
            beam(m, "gloss", (s * 1.02, 0, -.4), (s * 1.02, 0, 1.55), .1, .1, tint=TRIM)
            porch.plate_cap(m, s * 1.02, 0, 1.55, .12, TRIM, .06)
        with m.at(0, .02, 1.02):
            lettered(m, rounded(1.92, .84, .04), [("THE", "roman", INK, 0, .31, .3, .075), ("LITTLE OFF-WHITE HOUSE", "roman", INK, 0, .165, 1.72, .15), ("Tours on the hour. Naps on the half.", "script", "#8d3a30", 0, -.02, 1.5, .11),
                                                  ("PLEASE DO NOT SUGGEST A COLOUR", "plain", INK, 0, -.2, 1.45, .075), ("It has been discussed.", "script", INK, 0, -.32, .7, .07)], "#f3f0e4", rim=INK, thick=.05, age=.15, back=True)


def stone(m, x, y):
    """A lump of keystone with a brass plate about what took place here, which was lunch."""
    gardens.stone(m, (x, y, .16), .46, "coral", "#d8cfbb")
    with m.at(x, y + .47, .5, turn=180):
        box(m, "coral", (-.36, -.02, -.5), (.36, .5, .14), bevel=.05, hide="b", tint="#d8cfbb")
        with m.at(0, -.022, -.1):
            brass(m, 0, 0, .56, .34, [("ON THIS LAWN", "roman", .11, .4, .042), ("IN THE WINTER OF 1938", "roman", .055, .44, .032), ("NOTHING WAS DECIDED", "roman", .005, .46, .036), ("AND EVERYONE", "roman", -.05, .3, .028), ("FELT BETTER FOR IT", "roman", -.1, .36, .028)])


def painter(m, x, y):
    """Under the seven whites: a step ladder, tins with seven lids, and a cloth on the grass."""
    with m.at(x + .85, y + .55, .03, turn=196):
        for s in (-1, 1):
            beam(m, "bare", (s * .25, -.3, 0), (s * .18, 0, 1.55), .07, .025, up=(0, -1, .2), tint="#c8ab7c")
            beam(m, "bare", (s * .24, .42, 0), (s * .17, .05, 1.5), .045, .022, up=(0, -1, -.2), tint="#c8ab7c")
        for k in range(1, 6):
            t = k / 5.4
            box(m, "bare", (-.25 + .07 * t, -.3 + .3 * t - .07, 1.55 * t - .012), (.25 - .07 * t, -.3 + .3 * t + .06, 1.55 * t + .012), bevel=.003, tint="#c8ab7c")
        box(m, "bare", (-.22, -.1, 1.55), (.22, .12, 1.58), bevel=.004, tint="#c8ab7c")
        beam(m, "bare", (-.22, .3, .55), (.22, .3, .55), .04, .018, tint="#c8ab7c")
        tin(m, .05, .0, 1.58, "#f0e6cf")
    for k, (dx, dy, paint) in enumerate(((-.5, .35, "#dcdccf"), (-.28, .5, "#e6d9c0"), (-.55, .62, "#d9cfb9"), (-.05, .36, "#f6f6f2"), (.12, .62, "#d3d8d6"), (-.3, .8, "#efe0d2"))):
        tin(m, x + dx, y + dy, .045, paint)
    sheet = [(x - .95 + m.rnd(-.05, .05), y + .12), (x + .4, y + .15), (x + .46, y + 1.05), (x - .2, y + 1.12), (x - 1., y + 1.0)]
    floor(m, "paint", sheet, .042, tint="#cdc4b0")


def tin(m, x, y, z, paint, r=.085, h=.19):
    """A paint tin, open, with a run down its side."""
    lathe(m, "zinc", [(0, 0), (r, 0), (r, h), (r - .006, h + .004), (r - .012, h - .002), (r - .012, h - .03)], x, y, z, 12, limit=40)
    lathe(m, "gloss", [(r - .012, h - .028), (0, h - .028)], x, y, z, 12, tint=paint)
    lathe(m, "paint", [(r + .0015, h * .2), (r + .0015, h * .78)], x, y, z, 12, tint=paint)


def side_steps(m, high):
    """Two steps at the doors round the sides and the back, and the cooling."""
    for x, y, turn in ((-14.58, -1.9, 90), (14.6, -1.2, -90), (-12.6, -6.6, 180), (-6.4, -6.6, 180), (8.2, -6.6, 180)):
        with m.at(x, y, 0, turn=turn):
            box(m, "concrete", (-.7, -.02, -.4), (.7, .42, .36), bevel=.012, hide="bk", tint="#c9c2b2")
            box(m, "concrete", (-.7, .42, -.4), (.7, .74, .18), bevel=.012, hide="bk", tint="#c9c2b2")
