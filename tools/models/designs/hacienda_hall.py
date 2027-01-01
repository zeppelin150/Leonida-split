"""The hall of Hacienda Tapia: three arches at each end with the grand doors in them, paired columns, swags of blue and gold, and the front steps."""
import numpy as np

from parts import cloth, fittings, mouldings, orders, roofs, walls
from parts.doors import Arch, Door
from shop.mesh import Model
from shop.outline import arc, oblong
from shop.solids import beam, box, floor

from .hacienda_plan import BAYS, COURT, CROWN, EAVE, EDGE, FACE, HALL, INNER, IRON, MID, NEAR, PALE, PLASTER, SPAN, SPRING, dado, framing, outside

OPEN = roofs.Style("claytile", trim=EAVE, under="#6b4b34", open_=True, age=.4, how=dict(shut=True))        # NEAR, with mortar in its upper ends: one stands behind them on the flat roof
BLOCK = SPRING + .05                                     # the top of the blocks the columns carry
LIP = [(0, 0), (0, .5), (1, .62, "round"), (1, .95), (0, 1)]                # the edge of the floor's slab
BAND = [(.42, 0), (.42, .09), (.38, .12), (.34, .12), (.32, .09), (.3, .08), (.19, .07), (.18, .055), (.05, .05), (.035, .035), (-.002, .035), (-.002, -.03)]    # the moulding round an arch


def hall(m):
    """Open at both ends, under a flat roof with a band of tile in front."""
    pavement(m)
    for a, b, fine in (((MID, FACE), (-MID, FACE), True), ((-MID, INNER), (MID, INNER), False)):
        arches(m, a, b)
        columns(m, a, b, fine)
        drapes(m, a, b, fine)
    for a, b in (((-MID + .3, INNER), (-MID + .3, FACE)), ((MID - .3, FACE), (MID - .3, INNER))):
        side(m, a, b)
    ceiling(m)
    top(m)
    steps(m)


# floor and steps ------------------------------------------------------------------------------------------------

def stones(m, x0, x1, y0, y1, z0, z1, long=1.5, hide="bk"):
    """A course of cut stone, every block a little lighter or darker than the next."""
    n = max(1, round((x1 - x0) / long))
    cuts = x0 + (np.arange(n + 1) + np.concatenate([[0], m.dice.uniform(-.16, .16, n - 1), [0]])) * (x1 - x0) / n
    for a, b in zip(cuts, cuts[1:]):
        box(m, "stone", (a, y0, z0), (b, y1, z1), bevel=.012, hide=hide + ("" if a == cuts[0] else "l") + ("" if b == cuts[-1] else "r"), tint=PALE, vary=.045)


def chequer(m, x0, y0, across, along, size, z):
    """Squares of white marble and of small clay tiles, turn about."""
    i, j = (v.ravel() for v in np.meshgrid(np.arange(across), np.arange(along)))
    p = np.stack([x0 + i * size, y0 + j * size, 0 * i + z], -1)
    square = np.array([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)]) * size
    for stuff, which, vary in (("marble", (i + j) % 2 == 0, .05), ("terracotta", (i + j) % 2 == 1, .07)):
        spots = p[which]
        slide = m.dice.integers(0, 9, (len(spots), 1, 2)) * 1.6 / 9 if stuff == "terracotta" else m.dice.uniform(0, 5, (len(spots), 1, 2))
        tone = np.repeat(mouldings.tones(m, "white" if stuff == "marble" else None, vary, len(spots)), 4, 0)
        m.quads(stuff, spots[:, None] + square, square[None, :, :2] + slide, tint=tone)


def pavement(m, size=1.6 / 3):
    """Marble and clay squares inside a border of stone, on a slab whose edges show front and back."""
    x, y0, y1 = size * 18, 5.9 + .3, 5.9 + .3 + size * 18
    chequer(m, -x, y0, 36, 18, size, HALL)
    for lo, hi in (((-MID, 5.9), (MID, y0)), ((-MID, y1), (MID, 16.1)), ((-MID, y0), (-x, y1)), ((x, y0), (MID, y1))):
        floor(m, "marble", oblong(hi[0] - lo[0], hi[1] - lo[1], (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2), HALL, tint="#b9b4a8")
    for a, b in (((MID, 16.1), (-MID, 16.1)), ((-MID, 5.9), (MID, 5.9))):
        mouldings.moulding(m, [a, b], LIP, HALL - .14, .14, .035, tint=PALE)
    with walls.aside(m):                                                                             # the slab's two ends over the courtyard, past the steps
        for s in (-1, 1):
            x0, x1 = sorted((s * (MID - .45), s * (MID - .004)))
            box(m, "stone", (x0, 5.904, COURT - .03), (x1, INNER + .02, HALL - .12), bevel=0, hide="tb" + ("r" if s < 0 else "l"), tint=PALE)
            mouldings.moulding(m, [(s * MID, 5.866), (s * MID, INNER + .02)][::s], LIP, HALL - .14, .14, .035, tint=PALE)


def steps(m):
    """Broad steps up from the garden, three down into the courtyard, and a block each side of the way in."""
    for k in range(4):
        stones(m, -MID, MID, 16.1 + .42 * k - .1, 16.1 + .42 * (k + 1), 0, HALL * (4 - k) / 5)
    for k in range(3):
        stones(m, -9.6, 9.6, 5.5 - .4 * k, 5.9 - .4 * k + .1, .1, .48 - .12 * k, hide="bf")
    for y in (17.76, 18.63):                                                                         # a landing between the lowest step and the stone round the house
        stones(m, -MID, MID, y, y + .87, -.05, .115, 1.3)
    for s in (-1, 1):
        x0, x1 = sorted((s * (MID - 1.8), s * MID))
        box(m, "stone", (x0 + .05, EDGE + .05, 0), (x1 - .05, EDGE + 3.15, HALL - .1), bevel=.01, hide="bt", tint=PALE)
        box(m, "stone", (x0, EDGE, HALL - .12), (x1, EDGE + 3.2, HALL), bevel=.025, tint=PALE)
        box(m, "stone", (x0, EDGE, -.05), (x1, EDGE + 3.2, .16), bevel=.02, hide="b", tint=PALE)


# the end walls ----------------------------------------------------------------------------------------------------

def arches(m, a, b, thick=.5):
    """A wall with three tall arches, seen from both sides, a moulding and a keystone to each."""
    mids = [MID + x for x in BAYS]
    arch = Arch(SPAN, CROWN - HALL, SPRING - HALL, tint=PLASTER, deep=thick, steps=20)
    holes = [arch.hole(x, HALL) for x in mids]
    curve = arc(1, 0, 180, 20) * (SPAN / 2, CROWN - SPRING) + (0, SPRING)
    line = np.concatenate([[(SPAN / 2, HALL)], curve, [(-SPAN / 2, HALL)]])
    with m.along(a, b):
        walls.render(m, walls.slab(MID * 2, 7.9), holes, tint=PLASTER, age=.25, cut=1.)
        for x in mids:
            with m.at(x):
                with m.at(0, 0, HALL):
                    arch.draw(m)
                framing(m, line, BAND, smooth=True)
                mouldings.console(m, 0, CROWN + .74, .44, .9, .34, leaf=True, tint=PALE)
        for x in np.array(BAYS[:2]) + 3.1 + MID:
            mouldings.carved(m, "shell", x, 5.62, .95, y=-.01, bulge=.07, tint=PALE)
    with m.along(b, a):
        with m.at(0, -thick):
            walls.render(m, walls.slab(MID * 2, 6.6), holes, tint=PLASTER, age=.1, cut=1.)
            for x in mids:
                with m.at(x):
                    framing(m, line, size=.6, smooth=True, cut=3.)


def columns(m, a, b, fine):
    """Two columns on a pedestal each side of every arch: twisted and leafy in front, plainer towards the courtyard."""
    kit = Model("pair", 4)
    orders.pair(kit, 0, 0, 0, BLOCK - HALL, gap=.55, foot=.62, style="twisted" if fine else "leafy", r=.165, tint=PALE, block=.3, plain=not fine)
    with m.along(a, b, HALL):
        m.place(kit, [(MID + x + s * (SPAN / 2 + .545), -.34, 0) for x in BAYS for s in (-1, 1)], vary=.03)


def drapes(m, a, b, fine):
    """Blue cloth looped up with gold in the head of each arch, clear of the doors."""
    with m.along(a, b):
        for x in BAYS:
            with m.at(MID + x, .02):
                cloth.swags(m, ((-1.66, 0, 4.66), (-.62, 0, 5.5), (.62, 0, 5.5), (1.66, 0, 4.66)), .62, tails=.95, plain=not fine)


# the long sides -----------------------------------------------------------------------------------------------------

def side(m, a, b):
    """A tiled dado, a carved door in the middle and a lantern to each side of it."""
    door = Door(1.7, 2.9, "panel", tint="#4a2f1d", double=True, case="none", deep=.16, knob="pull", step=False)
    outside(m, a, b, 6.6, [(4., HALL, door)], age=.08, z=HALL)
    dado(m, a, b, HALL, HALL + 1.2, [(4 - 1.15, 0, 4 + 1.15, 3.6)], short=.08)
    with m.along(a, b):
        for s in (-1, 1):
            orders.pilaster(m, 4 + s * 1.08, HALL, HALL + 3.1, .3, .09, "leafy", husk=True, tint=PALE)
            fittings.spanish_lantern(m, 4 + s * 2.35, 0, 3.55, .22, 1.05, bracket=.36, tint=IRON)
        orders.entablature(m, (4 - 1.3, 4 + 1.3), HALL + 3.1, .42, .2, carve="leaf", tint=PALE, age=0)
        with m.at(4, 0, HALL + 3.52):
            orders.pediment(m, 2.3, .62, kind="broken", field="arms", base=False, out=.2, h=.2, tint=PALE)


def ceiling(m):
    """Dark beams on brackets, boards between them, and three lanterns on chains."""
    floor(m, "varnish", oblong(MID * 2, FACE - INNER, 0, (FACE + INNER) / 2), 6.58, flip=True, tint="#6a4a30", cut=1.4)
    for x in np.linspace(-MID + .9, MID - .9, 13):
        beam(m, "varnish", (x, INNER + .5, 6.44), (x, FACE - .5, 6.44), .2, .28, bevel=.012, hide="t", tint=EAVE)
        for y, turn in ((INNER + .5, 180), (FACE - .5, 0)):
            with m.at(x, y, 6.3, turn=turn):
                mouldings.console(m, 0, 0, .17, .36, .5, stuff="varnish", tint=EAVE)
    for x in BAYS:
        fittings.spanish_lantern(m, x, (FACE + INNER) / 2, 6.3, .78, 1.7, tint=IRON)


# the roof -------------------------------------------------------------------------------------------------------------

def top(m):
    """Cornice and frieze, the band of tile behind them, a low wall and the flat roof."""
    front, back = [(MID, FACE), (-MID, FACE)], [(-MID, INNER), (MID, INNER)]
    orders.entablature(m, front, 6.84, .92, .42, carve="vine", tint=PALE, age=.25)
    orders.entablature(m, back, 7.1, .7, .3, tint=PALE, age=.25)
    band = [(MID, FACE + .7, 7.8), (-MID, FACE + .7, 7.8), (-MID, FACE - 1.5, 8.5), (MID, FACE - 1.5, 8.5)]
    OPEN.lay(m, band)
    roofs.fascia(m, band[0], band[1], .1, tint=EAVE, **NEAR.edge)
    box(m, "stucco", (-MID, FACE - 1.72, 7.8), (MID, FACE - 1.5, 8.5), bevel=.01, hide="blr", tint=PLASTER, cut=1.)
    roofs.cap(m, "claytile", (-MID, FACE - 1.61, 8.5), (MID, FACE - 1.61, 8.5), roofs.normal(band), roofs.normal(band) * (1, -1, 1))
    floor(m, "cement", oblong(MID * 2, FACE - INNER - 1.7, 0, (FACE - 1.5 + INNER + .2) / 2), 7.86, tint="#cfc8ba")
    box(m, "stucco", (-MID, INNER + .004, 7.8), (MID, INNER + .22, 8.15), bevel=.01, hide="blr", tint=PLASTER, cut=1.)
    stones(m, -MID, MID, INNER - .05, INNER + .27, 8.15, 8.23, 1.2, hide="")


