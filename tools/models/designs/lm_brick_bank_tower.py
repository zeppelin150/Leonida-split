"""The corner of the Second National Bank: the door in its cut-off edge, and the open turret over it with its bell, its tiles and its gilded pig."""
import math

import numpy as np

from parts import roofs
from parts.doors import Door
from parts.fittings import gooseneck
from parts.mouldings import console, moulding, trace
from parts.orders import column
from parts.roofs_more import finial
from parts.signs import board, raised
from parts.wear import band, stain
from shop.outline import fill
from shop.solids import beam, box, floor, lathe, plate, rod

from .lm_brick_bank_plan import BELT, C, COPING, CORNICE, CREAM_STONE, DOOR, FLOOR, FRONT, GATE, HALF, HUB, IMPOST, IRON, LINTEL, LOW, OXBLOOD, R, RIGHT, STEP, TILE, TOP, WALL, WOOD, ring, stripes
from .lm_brick_bank_walls import Arch, Gap, Tall, diamonds, fanlight, frieze, hip, striped, _sash
from .lm_brick_work import face, slab

BELL = stripes(COPING, "r2 c3 r5 c3 r5 c3 r5 c3 r5 c2")      # the turret's piers
PLATE, BODY = BELL[-1][1], R - .12                           # the top of them, and how far its faces are from its middle


# the door -----------------------------------------------------------------------------------------------------------------

def door_wall(m):
    """The wall with the door: stripes beside it, pale stone over it, then a pink panel, a window and the patterns that run round from the other walls."""
    long = 2 * HALF
    with m.along(*DOOR):
        striped(m, long, LOW[:6], [(HALF, 0, Gap(2 * GATE, top=LINTEL, foot=0))])
        striped(m, long, WALL[len(LOW):], [(HALF, FLOOR, Arch(1.12, _sash(m), wide=.34))])
        diamonds(m, 0, long, [0, long], [(HALF, .9)])
        frieze(m, long, 2.2)
        band(m, "streaks", 0, long, CORNICE - .02, .5, .35), band(m, "streaks", 0, long, TOP, .6, .3)
        surround(m, long)
        with m.at(HALF):
            panel(m), doors(m)


def surround(m, long):
    """Cream stone round the head of the door, with twisted shafts at its edges, a scroll for a keystone, and a board under the string."""
    x0, x1, look = HALF - GATE, HALF + GATE, dict(tint=CREAM_STONE)
    shape = [(0, IMPOST), (x0, IMPOST), (x0, LINTEL), (x1, LINTEL), (x1, IMPOST), (long, IMPOST), (long, BELT + .01), (0, BELT + .01)]
    plate(m, "stone", shape, .03, y=-.03, back=False, vary=.02, **look)
    for s in (-1, 1):
        edge = HALF + s * GATE
        m.quads("stone", [[(edge, y, z) for y, z in ((0, STEP), (.3, STEP), (.3, LINTEL), (0, LINTEL))][::-s]], tint=OXBLOOD)
        moulding(m, sorted((edge, HALF + s * HALF)), "cap", IMPOST - .02, .12, .15, joint=0, **look)
        pts, t = fill([(edge - s * out, IMPOST - .02 + up) for out, up in trace("cap", .15, .12)])          # the back of it, which one sees from the hall
        m.put("stone", np.insert(pts, 1, 0, axis=1), t[:, ::-1], np.repeat([(0., 1, 0)], len(pts), 0), pts, **look)
        column(m, HALF + s * (HALF - .07), -.055, IMPOST + .1, FLOOR - .11, "twisted", .052, plain=True, stuff="stone", **look)
    m.quads("stone", [[(x0, .3, LINTEL), (x1, .3, LINTEL), (x1, 0, LINTEL), (x0, 0, LINTEL)]], **look)
    for s in (-1, 1):
        q = [(s * .1, LINTEL - .02), (s * (GATE - .06), LINTEL - .02), (s * (GATE + .16), LINTEL + .33), (s * .13, LINTEL + .33)][::s]
        with m.at(HALF):
            plate(m, "stone", q, .03, y=-.058, back=False, vary=.03, **look)
            foot = ((GATE - .06, LINTEL - .02), (.1, LINTEL - .02), (.102, LINTEL + .002), (GATE - .047, LINTEL + .002))          # hangs below the lintel: its back, seen from the hall
            m.quads("stone", [[(s * x, -.0285, z) for x, z in foot][::s]], **look)
    with m.at(HALF):
        console(m, 0, LINTEL + .36, .19, .46, .17, y=-.03, leaf=True, **look)
        with m.at(0, -.03):
            board(m, "FOUNDED 1897|ROBBED 1898", 1.5, .4, None, "slab", "navy", "white", "line", "navy", solid=False, lift=LINTEL + .39, age=.12)


def panel(m):
    """The pink panel between the strings, BANK on it in bronze, and two lamps."""
    z0, z1, w = BELT + .11, FLOOR - .12, HALF - .14
    box(m, "smooth", (-w, -.02, z0), (w, 0, z1), bevel=.008, hide="f", tint="#c8a097")
    raised(m, "BANK", .29, 0, (z0 + z1) / 2, "heavy", "gold", "#5d4420", deep=.035, off=.03, rust=0)
    for s in (-1, 1):
        gooseneck(m, s * (w - .06), -.005, FLOOR + .1, .5, .13, IRON)


def doors(m):
    """Two glazed leaves, standing open, under an iron light, and a worn step."""
    top, y = 2.34, .2
    for lo, hi in (((-GATE, y, STEP), (-GATE + .073, y + .1, LINTEL)), ((GATE - .073, y, STEP), (GATE, y + .1, LINTEL)), ((-GATE + .07, y, top), (GATE - .07, y + .1, top + .07))):
        box(m, "gloss", lo, hi, bevel=.006, tint=OXBLOOD)
    with m.at(0, y + .06, top + .07):
        fanlight(m, 2 * GATE - .14, LINTEL - top - .07, 0)
    with m.at(0, y, STEP + .01):
        Door(2 * GATE - .14, top - STEP - .01, "glass", WOOD, double=True, ajar=78., knob="pull", step=False, case="none", trim=OXBLOOD, deep=.1, through=True).draw(m)
    box(m, "marble", (-.95, -.52, -.1), (.95, .3, STEP), bevel=.02, hide="b", tint="#cfc6b4")
    stain(m, "mud", 0, -.2, .9, .5, .5, STEP + .004, flat=True)


# the turret ---------------------------------------------------------------------------------------------------------------

def turret(m):
    """Eight piers on a cream cornice, open to the wind on every side, under a roof of red tiles."""
    lower = ring(R)
    look = dict(closed=True, joint=0, stuff="stucco", tint=CREAM_STONE)
    moulding(m, lower, [(0, 0), (.25, 0), (.25, .52), (.5, .6), (.6, .72, "round"), (1, .78), (1, .94), (.9, 1), (-1.4, 1)], CORNICE, COPING - CORNICE, .16, **look)
    for a, b in zip(lower[3:], [*lower[4:], lower[0]]):
        with m.along(a, b):
            face(m, WALL[0][2], slab(2 * HALF, 7.6, CORNICE + .01))
    outer, inner = ring(BODY), ring(BODY - .36)
    gap = dict(foot=BELL[1][0], top=BELL[7][1], deep=.36, sill=False, flat=PLATE, bands=BELL, splay=.26)
    for k in range(8):
        a, b, c, d = outer[k], outer[(k + 1) % 8], inner[(k + 1) % 8], inner[k]
        for p, q, kind in ((a, b, Tall), (c, d, Gap)):
            long = math.dist(p, q)
            with m.along(p, q):
                striped(m, long, BELL, [(long / 2, BELL[1][0], kind(.86, None, **gap))])
                if kind is Tall:
                    opening(m, long)
    bell(m, inner)
    cornice(m, outer)


def returns(m):
    """The two narrow sides where the corner stands out from the long walls."""
    for a, b in ((RIGHT[1], C[0]), (C[3], FRONT[0])):
        with m.along(a, b):
            striped(m, math.dist(a, b), WALL + [(CORNICE, COPING, WALL[1][2])])


def opening(m, long):
    """The pale sill of one opening, and the soot and rain below it."""
    with m.at(long / 2, 0, BELL[1][0]):
        box(m, "stone", (-.5, -.05, -.06), (.5, .38, .0), bevel=.012, tint="#d8d2c2")
        stain(m, "drip", m.rnd(-.4, .4), -.06, .2, .1, .5)


def bell(m, inner):
    """A floor, a boarded ceiling, a beam, and the bell that rings when the vault opens."""
    floor(m, "tar", inner, BELL[1][0] - .08, cut=1.2), floor(m, "paint", inner, PLATE - .03, cut=1.2, flip=True, tint="haint")
    with m.at(*HUB, turn=22):
        beam(m, "bare", (-1.9, 0, PLATE - .16), (1.9, 0, PLATE - .16), .14, .18, tint="umber")
        line = [(0, .44), (.1, .43), (.145, .38), (.16, .27), (.195, .14), (.24, .03), (.28, .005), (.31, 0), (.29, .03), (.21, .14), (.175, .28), (.16, .4), (.11, .465), (0, .47)]
        lathe(m, "brass", line, 0, 0, PLATE - .86, seg=14, limit=60, tint="#a98550")
        lathe(m, "iron", [(0, -.05), (.05, -.02), (.05, .03), (.012, .07), (.012, .4)], 0, 0, PLATE - .88, seg=8, tint=IRON)
        for x in (-.07, .07):
            rod(m, "iron", (x, 0, PLATE - .42), (x, 0, PLATE - .2), .014, 6, tint=IRON)


def cornice(m, outer):
    """A red soffit, a pale cornice under the eaves, a low roof of tiles that clears them both, and the pig that shows where the wind blows."""
    look = dict(closed=True, joint=0, stuff="paint")
    moulding(m, outer, [(0, 0), (.35, .15), (.5, .6), (1, .8), (1, 1), (0, 1)], PLATE, .15, .2, tint=OXBLOOD, **look)
    moulding(m, outer, [(0, .0), (.86, .0), (.86, .45), (.94, .5), (1, .62), (1, 1), (0, 1)], PLATE + .15, .16, .4, tint=CREAM_STONE, **look)
    eave, rise = PLATE + .4, 1.56
    foot, top = ring(BODY + .52, eave), np.array([*HUB, eave + rise])
    slopes = [(foot[k], foot[(k + 1) % 8], top) for k in range(8)]
    for k, p in enumerate(slopes):
        roofs.cover(m, "claytile", p, TILE, age=.5)
        hip(m, p[0], top, slopes[k - 1], p)
    roofs.eaves(m, foot, .13, tint=CREAM_STONE, drip="#7c5a48")
    floor(m, "paint", foot[:, :2], eave - .09, cut=1.2, flip=True, tint=CREAM_STONE)
    with m.at(*HUB, eave + rise + .03):
        finial(m)
        pig(m, .02)


PIG = [(-.30, .17), (-.335, .2), (-.33, .225), (-.29, .215), (-.24, .255), (-.15, .29), (-.02, .295), (.08, .285), (.13, .325), (.16, .28), (.22, .25), (.245, .215), (.29, .205),
       (.295, .155), (.25, .14), (.2, .1), (.17, .07), (.175, .0), (.13, .0), (.115, .07), (.07, .055), (.06, .0), (.015, .0), (.01, .05), (-.1, .05), (-.135, .0), (-.18, .005), (-.165, .065),
       (-.2, .07), (-.225, .005), (-.27, .01), (-.25, .08), (-.28, .12)]


def pig(m, z):
    """A weathervane: a gilded pig that runs before the wind."""
    rod(m, "iron", (0, 0, z - .1), (0, 0, z + .3), .012, 6, tint=IRON)
    for k in range(2):
        way = np.array([math.cos(.5 + k * 1.571), math.sin(.5 + k * 1.571), 0]) * .17
        rod(m, "iron", -way + (0, 0, z + .1), way + (0, 0, z + .1), .007, 5, tint=IRON)
    with m.at(0, 0, z + .2, turn=-18):
        plate(m, "brass", np.array(PIG)[::-1] * 1.15, .02, y=-.01, tint="gold")
