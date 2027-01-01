"""The long wall of the Second National Bank to the street, and the balcony on it: scrolled brackets in three steps, turned balusters, slim green columns in pairs under
stepped capitals, a roof of red tiles and a ceiling painted the blue that is said to keep wasps and ghosts away."""
import math

import numpy as np

from parts import roofs
from parts.doors import Door
from parts.gardens import hanging_basket, potted
from parts.mouldings import blocks, console, moulding
from parts.props import prop
from parts.rooms import pendant
from parts.wear import band, stain
from shop import letters
from shop.mesh import Model
from shop.solids import beam, box, floor, lathe

from .lm_brick_bank_plan import CREAM_STONE, FLOOR, FOOT, FRONT, OCHRE, OXBLOOD, SAGE, SILL, TILE, WOOD
from .lm_brick_bank_walls import Arch, Tall, _gem, _sash, hall, hip, side
from .lm_brick_work import sashes, square

LONG = math.dist(*FRONT)
X0, X1, OUT = 1.95, LONG - 1.95, 1.3                          # where the balcony starts and ends along the wall, and how far it stands out
POSTS = [X0 + .17 + k * (X1 - X0 - .34) / 4 for k in range(5)]
BAYS = [(a + b) / 2 for a, b in zip(POSTS, POSTS[1:])]
DECK, RAIL, BEAM, EAVE = FLOOR - .02, FLOOR + .82, 6.68, 6.94          # its floor, the top of its rail, the foot of the beam on its columns, and its eaves
RED_WOOD, TURNED = "#6a3324", "#a5714c"                       # its timber, and the lighter balusters


def front(m):
    """The wall behind: windows at both ends, tall doors on the balcony, and below them two windows, a cash machine and the side door."""
    ends = (.95, LONG - .95)
    things = [(x, SILL, Tall(.8, hall())) for x in ends] + [(x, FLOOR, Arch(1.05, _sash(m))) for x in ends]
    things += [(x, SILL, Tall(1.3, hall(.3 * k))) for k, x in enumerate(BAYS[:2])] + [(BAYS[2], SILL, Tall(1.2, machine)), (BAYS[3], .12, Tall(1.15, side_door, foot=.12, sill=False))]
    room = lambda: sashes(2, OCHRE, WOOD, m.pick(("drapes", "gap", "sheer")), tone=(.7, .95), split=.42, wide=.085)
    things += [(x, FLOOR, Arch(1.2, room())) for x in BAYS]
    side(m, FRONT, things, [0, X0, LONG - X0, LONG], [.95, LONG - .95], fields=((0, X0, [0, X0]), (X1, LONG, [X1, LONG])))


def side_door(m, u):
    """A panelled door for the staff, with a light over it."""
    with m.at(0, u.deep - .12, .0):
        Door(u.w - .02, 2.16, "panel", OXBLOOD, step=False, case="none", trim=WOOD, deep=.1, transom=.55, knob="brass").draw(m)
    box(m, "marble", (-.75, -.3, -.3), (.75, .3, .0), bevel=.015, hide="b", tint="#cfc6b4")
    for s in (-1, 1):                                        # the wall's own sides start on top of the plinth
        m.quads("smooth", [[(s * u.w / 2, y, z) for y, z in ((0, -.02), (u.deep, -.02), (u.deep, FOOT - .12), (0, FOOT - .12))[::-s]]], tint=OXBLOOD)


def machine(m, u):
    """A cash machine in a sheet of steel that fills the window: a lit sign above, the machine under a hood at a height one can reach, and a notice about the price."""
    half, h, y = u.w / 2, u.h, .1
    square(m, "gloss", -half, 0, half, h, .075, y - .05, .1, OXBLOOD, .1)
    m.quads("gloss", [[(-half, y, .05), (half, y, .05), (half, y, h), (-half, y, h)]], tint="#39443f")
    box(m, "led", (-half + .13, y - .1, h - .52), (half - .13, y, h - .14), bevel=.014, hide="f", tint="#efe3bf")
    letters.flat(m, "paint", [("oxblood", letters.moved(letters.lay("CASH", "slab", fit=(u.w - .46, .19)), 0, h - .33))], y - .1035)
    with m.at(0, y, .06):
        teller(m)
    box(m, "paint", (.02, y - .006, 1.2), (.4, y, 1.4), bevel=0, hide="f", tint="cream")
    letters.flat(m, "paint", [("navy", letters.moved(letters.lay("FEE: $9.95|EACH WAY", "block", fit=(.32, .14)), .21, 1.3))], y - .009)
    stain(m, "drip", -.25, h - .52, .4, .5, .4, y)


def teller(m):
    """The machine itself: a screen with bad news, a slot for the card with a green light round it, keys on a slope, and a mouth for the notes. Its foot is at 0."""
    dark, black = "#1f2b27", (.05, .05, .05)
    for lo, hi in (((-.41, -.15, 0), (-.35, 0, 1.08)), ((.35, -.15, 0), (.41, 0, 1.08)), ((-.41, -.2, 1.02), (.41, 0, 1.08))):
        box(m, "gloss", lo, hi, bevel=.012, hide="f", tint="bottle")
    face = [((-.35, -.04, .36), (.35, -.04, 1.02)), ((-.35, -.15, .24), (.35, -.04, .36)), ((-.35, -.15, 0), (.35, -.15, .24))]          # the screen's panel, the slope of keys, the front below
    m.quads("gloss", [[(a[0], a[1], a[2]), (b[0], a[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])] for a, b in face], tint=dark)
    box(m, "led", (-.27, -.05, .5), (.1, -.04, .86), bevel=0, hide="f", tint="#27627c")
    letters.flat(m, "led", [("#e6f0e4", letters.moved(letters.lay("INSUFFICIENT|FUNDS", "block", fit=(.3, .12)), -.085, .7))], -.0525)
    box(m, "led", (.17, -.056, .62), (.31, -.04, .7), bevel=.006, hide="f", tint="#58c878"), box(m, "dark", (.19, -.06, .655), (.29, -.055, .668), bevel=0, hide="f", tint=black)
    box(m, "chrome", (.17, -.05, .8), (.31, -.04, .84), bevel=.004, hide="f"), box(m, "dark", (.185, -.053, .815), (.295, -.05, .825), bevel=0, hide="f", tint=black)
    with m.facing((-.04, -.095, .3), (1, 0, 0), (0, .11, .12)):
        keys = [(-.09 + .06 * c, .048 - .034 * r) for r in range(4) for c in range(4)]
        blocks(m, "steel", [(x - .024, -.01, z - .013) for x, z in keys], [(x + .024, 0, z + .013) for x, z in keys], "klrtb", "silver", vary=.06)
    box(m, "chrome", (-.22, -.165, .1), (.22, -.15, .18), bevel=.006, hide="f", tint="#aeb4b4"), box(m, "dark", (-.18, -.168, .125), (.18, -.164, .145), bevel=0, hide="f", tint=black)


# the balcony ----------------------------------------------------------------------------------------------------------------

def balcony(m):
    with m.along(*FRONT):
        edge = [(X0, 0), (X0, -OUT), (X1, -OUT), (X1, 0)]
        deck(m, edge)
        for x in POSTS:
            bracket(m, x)
        rail(m), columns(m), cover(m, edge), company(m)
        name_board(m, (X0 + X1) / 2, DECK + .05)


def name_board(m, x, z, w=4.6, h=.48, y=-OUT - .08):
    """The bank's name in gold on a dark board with a gilt frame, screwed to the balcony's rail. (signs.board would wash streaks down a wall that isn't there.)"""
    box(m, "gloss", (x - w / 2, y - .03, z - h / 2), (x + w / 2, y, z + h / 2), bevel=.006, tint="#4a1d1a")
    words = letters.moved(letters.lay("SECOND NATIONAL BANK", "slab", fit=(w - .3, h - .17)), x, z)
    letters.flat(m, "gloss", [("black", letters.moved(words, .012, -.014)), ("gold", words)], y - .0335)
    for a, b in (((x - w / 2, z - h / 2), (x + w / 2, z - h / 2)), ((x + w / 2, z - h / 2), (x + w / 2, z + h / 2)), ((x + w / 2, z + h / 2), (x - w / 2, z + h / 2)), ((x - w / 2, z + h / 2), (x - w / 2, z - h / 2))):
        beam(m, "gloss", (a[0], y - .02, a[1]), (b[0], y - .02, b[1]), .045, .05, up=(0, -1, 0), bevel=.01, cut=3., tint="#b98f45")
    band(m, "streaks", x - w / 2 + .05, x + w / 2 - .05, z + h / 2 - .02, h * .8, .3, y=y - .0365)


def deck(m, edge):
    """Boards on a moulded beam, with a row of pegs under it."""
    shape = [(X0, -OUT), (X1, -OUT), (X1, 0), (X0, 0)]
    floor(m, "dock", shape, DECK, cut=1.2), floor(m, "paint", shape, DECK - .12, cut=1.2, flip=True, tint="#8a5a40")
    moulding(m, edge, [(-.6, .5), (-.6, 0), (.3, 0), (.3, .4), (.55, .5, "round"), (.55, .8), (1, .86), (1, 1), (-.6, 1)], DECK - .24, .264, .07, joint=0, stuff="gloss", tint=RED_WOOD)
    beam(m, "gloss", (X0, -.62, DECK - .2), (X1, -.62, DECK - .2), .14, .16, bevel=.01, tint=RED_WOOD)
    pegs(m, edge, DECK - .3, .16, .07, .06, "#8d5a3e")
    band(m, "streaks", X0, X1, DECK + .01, .24, .4, y=-OUT - .072)


def pegs(m, edge, z, gap, high, out, tint):
    """Little blocks in a row along the edge of something."""
    for a, b in zip(edge, edge[1:]):
        long = math.dist(a, b)
        xs = (np.arange(round(long / gap)) + .5) * long / round(long / gap)
        with m.along(a, b):
            blocks(m, "gloss", [(x - high * .45, -out, z) for x in xs], [(x + high * .45, 0, z + high) for x in xs], "fklrbt", tint, vary=.08)


def bracket(m, x):
    """Three scrolls, each standing further out than the one below it, with a flat slab on every one."""
    for z, h, out in ((DECK - .3, .36, 1.22), (DECK - .7, .36, .86), (DECK - 1.08, .38, .5)):
        console(m, x, z, .2, h, out, stuff="gloss", tint=RED_WOOD)
        box(m, "gloss", (x - .14, -out - .03, z), (x + .14, 0, z + .045), bevel=.008, hide="f", tint=TURNED)
    for z, out in ((DECK - .5, 1.1), (DECK - .9, .76)):
        console(m, x, z + .17, .12, .16, out, stuff="gloss", tint=TURNED)


def rail(m):
    """Posts with a pale diamond on each, and turned balusters between two rails."""
    kit = Model("baluster", 4)
    lathe(kit, "gloss", [(.03, 0), (.03, .05), (.02, .07), (.042, .17), (.044, .24), (.018, .42), (.03, .46), (.018, .5), (.03, .56), (.03, .6)], seg=7, limit=40, tint=TURNED)
    low, y = DECK + .1, -OUT + .11
    runs = [((a + .15, y), (b - .15, y)) for a, b in zip(POSTS, POSTS[1:])] + [((POSTS[0], -.0), (POSTS[0], y + .1)), ((POSTS[-1], y + .1), (POSTS[-1], .0))]
    for a, b in runs:
        long = math.dist(a, b)
        with m.along(a, b):
            count = round(long / .145)
            m.place(kit, [((k + .5) * long / count, 0, low + .05) for k in range(count)], vary=.08)
            beam(m, "gloss", (0, 0, low + .025), (long, 0, low + .025), .1, .06, bevel=.008, cut=3., end="none", tint=RED_WOOD)
            beam(m, "gloss", (0, 0, RAIL - .05), (long, 0, RAIL - .05), .13, .07, bevel=.012, cut=3., end="none", tint=RED_WOOD)
    gem = _gem(.1, .2, .018)
    for k, x in enumerate(POSTS):
        box(m, "gloss", (x - .16, y - .11, DECK), (x + .16, y + .11, RAIL), bevel=.012, hide="b", tint=RED_WOOD)
        box(m, "gloss", (x - .19, y - .14, RAIL - .03), (x + .19, y + .14, RAIL + .03), bevel=.012, tint=RED_WOOD)
        with m.at(x, y - .11, (DECK + RAIL) / 2):
            m.place(gem, [(0, 0, 0)])
        if k in (0, 4):
            with m.at(x + (.16 if k else -.16), y, (DECK + RAIL) / 2, turn=90 if k else -90):
                m.place(gem, [(0, 0, 0)])


def columns(m):
    """Green shafts, two by two and three at each corner, on pale blocks; on them three steps of pale wood that carry the beam."""
    shaft, y = Model("shaft", 6), -OUT + .11
    high = BEAM - .26 - RAIL - .12
    lathe(shaft, "gloss", [(.075, 0), (.075, .03), (.055, .06), (.05, .09), (.044, high - .1), (.06, high - .07), (.05, high - .05), (.07, high - .01), (.07, high)], seg=9, limit=42, tint=SAGE)
    spots = [(x + s * .1, y) for x in POSTS[1:4] for s in (-1, 1)]
    for x, s in ((POSTS[0], 1), (POSTS[4], -1)):
        spots += [(x - s * .03, y), (x + s * .17, y), (x - s * .03, y + .2)]
    m.place(shaft, [(x, v, RAIL + .12) for x, v in spots], vary=.04)
    for k, x in enumerate(POSTS):
        ends = {0: (-.13, .27), 4: (-.27, .13)}.get(k, (-.2, .2))
        box(m, "stone", (x + ends[0], y - .1, RAIL + .03), (x + ends[1], y + (.1 if 0 < k < 4 else .3), RAIL + .12), bevel=.01, tint=CREAM_STONE)
        for j, more in enumerate((.0, .12, .24)):
            box(m, "gloss", (x + ends[0] - more, y - .1 - .015 * j, BEAM - .26 + .087 * j), (x + ends[1] + more, y + (.1 if 0 < k < 4 else .3 + more), BEAM - .173 + .087 * j), bevel=.01, tint=(OCHRE, "#c9a468", OCHRE)[j])


def cover(m, edge):
    """Its beam with pairs of pegs, its blue ceiling, and a roof of tiles hipped at both ends."""
    y, over, top = -OUT + .11, .4, 7.44
    line = [(POSTS[0], 0), (POSTS[0], y), (POSTS[-1], y), (POSTS[-1], 0)]
    for a, b in zip(line, line[1:]):
        beam(m, "gloss", (*a, BEAM + .12), (*b, BEAM + .12), .2, .24, bevel=.012, tint=RED_WOOD)
    outer = [(x + (-.1 if k < 2 else .1), v - (.1 if 0 < k < 3 else 0)) for k, (x, v) in enumerate(line)]
    for z in (BEAM + .04, BEAM + .15):
        pegs(m, outer, z, .3, .06, .03, CREAM_STONE)
    a, b, far = X0 - over, X1 + over, -OUT - over
    floor(m, "paint", [(a, far), (b, far), (b, 0), (a, 0)], EAVE - .012, cut=1.2, flip=True, tint="haint")
    run = -far
    front = [(a, far, EAVE), (b, far, EAVE), (b - run, 0, top), (a + run, 0, top)]
    left, right = [(a, 0, EAVE), (a, far, EAVE), (a + run, 0, top)], [(b, far, EAVE), (b, 0, EAVE), (b - run, 0, top)]
    for plane in (front, left, right):
        roofs.cover(m, "claytile", plane, TILE, age=.5)
    roofs.eaves(m, [left[0], left[1], front[1], right[1]], .1, tint=CREAM_STONE, drip="#7c5a48", closed=False)
    hip(m, left[1], left[2], left, front), hip(m, front[1], front[2], front, right)


def company(m):
    """What stands about on it: two chairs and a table, ferns, and a lantern in every other bay."""
    for k, x in enumerate(BAYS):
        pendant(m, x, -.66, EAVE - .02, .4, .13, "cream") if k % 2 == 0 else hanging_basket(m, x, -OUT + .1, EAVE - .05)
    for x, turn in ((BAYS[1] - .45, 200), (BAYS[1] + .5, 155)):
        prop(m, "chair_cafe", x, -.75, DECK, turn, light=True)
    prop(m, "table_cafe", BAYS[1], -.7, DECK, light=True)
    for x in (POSTS[0] + .5, POSTS[3] + .45):
        with m.at(x, -.35, DECK):
            potted(m, "fern", "clay", .34, .3, plain=True)
