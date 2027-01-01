"""Candy Light on Islas del Sol: one red stripe wound twice round a white tower. Every spring the keeper starts at the bottom with a bosun's chair and eleven tins of cherry red, and gets as far
as eleven tins go; above that it is last decade's red, which the sun has turned to coral, up to the gallery, where the ministry paints.

This file has the tower, its gallery and its lantern. The cottage, the yard and the beehives, which are painted like the tower, are in sol_church_keeper.py.
"""
import math

import numpy as np

from parts import birds, ironwork, lamps, mouldings, signs, tops, windows
from parts.bends import girdle, on_shaft, shaft
from shop.mesh import net_normals
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, floor, frame, lathe, plate, rod, tube

from .lm_houses3_lens import lens
from .sol_church_fort_keep import drum

CONE = [(0., 3.1), (29.4, 1.9), (29.76, 1.9)]
PITCH, RAN_OUT, AGAIN = 14.7, 11.6, 25.9                # metres of tower to a turn; how far this year's paint went; where the ministry's begins
CHERRY, CORAL, WHITE, CHALK = "#b3201f", "#cf7561", "#f1ede2", "#e6ddcb"
GREEN, IRON, STONE = "#24503f", "#33332c", "#d8cfba"
DECK, RAIL, GLASS, EAVE = 29.9, 2.75, 1.25, 32.6       # the gallery's floor and its rail, half the lantern's width, and where its roof starts
DOOR = 270.                                              # the way the tower's door looks


@model("sol_candy_light_01", dirt=.45, soil="#b9ab8c")
def candy(m, n):
    """Eighteen nautical miles, one flash every nine seconds, honey at the gate."""
    from . import sol_church_keeper as keeper
    tower(m)
    gallery(m)
    lantern(m)
    keeper.draw(m)


def reach(z):
    return float(np.interp(z, *np.array(CONE).T))


def up_to(z0, z1):
    """The tower's outline between two heights."""
    return [(z, reach(z)) for z in (z0, z1)]


def tower(m):
    """Brick under render, in three ages of the same paint. Where the newest stops it has run."""
    pane = lambda: windows.Window(.62, 1.15, "fixed", (2, 3), trim=GREEN, case="none", room="shade", plain=True, deep=.06)
    looks = [(180., 6.9), (262., 11.9), (350., 16.2), (78., 20.4), (170., 24.3)]
    stages = ((0., RAN_OUT, CHERRY, WHITE), (RAN_OUT, AGAIN, CORAL, CHALK), (AGAIN, 29.76, CHERRY, WHITE))
    for z0, z1, red, white in stages:
        holes = [(t, z, pane()) for t, z in looks if z0 < z < z1] + [(DOOR, 1.1, 1.14, 2.35)] * (z0 == 0)
        shaft(m, up_to(z0, z1), holes, stuff="smooth", deep=.34, spiral=(PITCH, (red, white)), cols=48, cut=1.4, jamb=WHITE)
    for t, z in looks:
        with on_shaft(m, CONE, t, z, 1.15):
            box(m, "stone", (-.46, -.13, -.14), (.46, .1, -.008), bevel=.02, hide="f", tint=STONE), box(m, "stone", (-.46, -.16, 1.158), (.46, .1, 1.29), bevel=.02, hide="f", tint=STONE)
            for s in (-1, 1):
                box(m, "stone", (s * .395 - .075, -.07, -.008), (s * .395 + .075, .1, 1.158), bevel=.012, hide="ftb", tint=STONE)
        scar(m, t, z - .2, .5, 2.6, "#8f8a7c", .5)
    foot(m)
    way_in(m)
    worn(m)


def foot(m):
    """Three courses of reef stone, which the render stops short of."""
    drum(m, lambda z: 3.34 - .03 * z, [(-180., 166.)], 0., .96, (), STONE, .32, .8, stuff="stone")
    a = np.radians(np.linspace(-180, 166, 42))
    rows = np.array([np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], -1) for r, z in ((3.33, .95), (3.28, 1.03), (reach(1.1) - .03, 1.1))])
    m.grid("stone", rows, tint=STONE)
    m.grid("stone", np.array([np.stack([(3.34) * np.cos(a), 3.34 * np.sin(a), 0 * a + z], -1) for z in (-1., .01)]), tint="#a59d88")


def way_in(m):
    """A green door up five steps on the side away from the weather, and over it the year."""
    with on_shaft(m, CONE, DOOR, 1.1, 2.35):
        box(m, "dark", (-.57, .25, 0), (.57, .27, 2.35), 0, hide="f", tint="black")
        for s in (-1, 1):
            box(m, "gloss", (s * .285 - .28, .2, .02), (s * .285 + .28, .26, 2.35), bevel=.008, hide="f", tint="#3f7a63")
            for z in (.25, 1.2):
                box(m, "gloss", (s * .285 - .19, .185, z), (s * .285 + .19, .2, z + .75), bevel=.008, hide="f", tint="#4f8d74")
            box(m, "stone", (s * .72 - .16, -.12, -.12), (s * .72 + .16, .21, 2.36), bevel=.02, hide="f", tint=STONE)          # back into the wall, which bends away from it
        box(m, "stone", (-.98, -.16, 2.34), (.98, .25, 2.66), bevel=.02, hide="f", tint=STONE)
        plate(m, "stone", [(-.98, 2.66), (.98, 2.66), (0, 3.16)], .39, y=-.14, tint=STONE)
        with m.at(0, -.16, 2.5):
            signs.lettered(m, [("1863", "roman", "#4f4637", 0, 0, .6, .17)], .8, .22, tint=STONE, stuff="stone", thick=.012)
        rod(m, "brass", (.07, .15, 1.05), (.07, .19, 1.05), .03, 8, tint="gold")
        lamps.onion_lantern(m, 1.25, .1, 2.2, drop=.15, size=1., bracket=.35)
        box(m, "stone", (-1.05, -1.3, -2.), (1.05, .3, .014), bevel=.02, hide="fb", tint=STONE)
        for k in range(1, 5):
            box(m, "stone", (-.95, -1.3 - .32 * k, -2.), (.95, -1.3 - .32 * (k - 1) + .01, -.2 * k), bevel=.015, hide="fb", tint=STONE, vary=.05)
        for s in (-1, 1):
            tube(m, "gloss", [(s * .98, -.1, .95), (s * .98, -1.25, .95), (s * .98, -2.6, .08)], .02, 6, tint=IRON)
            for y, z0, z1 in ((-.25, 0, .95), (-1.2, 0, .95), (-2.5, -.85, .14)):
                rod(m, "gloss", (s * .98, y, z0), (s * .98, y, z1), .014, 5, tint=IRON)


def scar(m, turn, z, w, h, tint, much=.9, stuff="wallpaint", off=.007, reach=reach, fine=7):
    """A mark that follows the bend of the tower, ragged at its rim: runs of lime under a sill, render gone from the brick, this year's paint where it has dripped. z is its top."""
    a, b = np.linspace(-1, 1, fine), np.linspace(0, 1, fine + 2)
    t = math.radians(turn) + a * w / 2 / reach(z)
    zs = z - h * b[::-1]
    p = np.array([[((reach(q) + off) * math.sin(v), -(reach(q) + off) * math.cos(v), q) for v in t] for q in zs])
    fade = np.clip(much * 1.25 - .75 * np.abs(a)[None] ** 1.5 - .35 * b[::-1][:, None] + m.dice.uniform(-.25, .25, (fine + 2, fine)), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = .0
    m.grid(stuff, p, net_normals(p), np.stack(np.broadcast_arrays(a * w / 2, zs[:, None]), -1) * .8 + m.dice.uniform(0, 5, 2), tint=tint, fade=fade.ravel())


def worn(m):
    """Rust below the gallery, green at the foot, brick laid bare on the side to the sea; and runs where eleven tins were not quite enough."""
    line = [(z, r + .004) for z, r in CONE]
    girdle(m, line, "streaks", 29.3, 3.2, .9), girdle(m, line, "splash", 1.1, 1.1, .6, [(DOOR, .9, 1.9, 3.)])
    for k in range(9):
        t = 40 * k + m.rnd(-12, 12)
        scar(m, t, 28.9 - m.rnd(0, .6), m.rnd(.25, .5), m.rnd(1.8, 4.5), m.pick(("#9a5a3a", "#a9694a", "#8f5236")), .75, off=.013)
    for k in range(16):                                                    # this year's paint, where it stops
        t = 22.5 * k + m.rnd(-7, 7)
        red = (t / 360 + (RAN_OUT - .2) / PITCH) * 2 % 2 < 1
        scar(m, t, RAN_OUT + m.rnd(.1, .6), m.rnd(.5, 1.3), m.rnd(.8, 1.4), CHERRY if red else WHITE, .8, off=.005)
    for k in range(18):                                                    # and the ministry's, which ran down over the old coat
        t = 20 * k + m.rnd(-8, 8)
        red = (t / 360 + (AGAIN + .2) / PITCH) * 2 % 2 < 1
        scar(m, t, AGAIN + m.rnd(.05, .25), m.rnd(.35, 1.1), m.rnd(.5, 1.7), CHERRY if red else WHITE, .85, off=.005)
    for t, z, w, h in ((205, 16.2, 2.2, 3.2), (212, 14.2, 1.2, 1.6), (140, 21.6, 1.9, 2.7), (20, 9.6, 2., 2.4), (305, 23.8, 2.2, 3.6), (95, 5.3, 2., 2.2), (160, 9.4, 1.5, 1.7), (255, 20.5, 1.6, 2.4)):
        scar(m, t, z, w, h, None, .95, "spallbrick", .009)
    for t, z in ((225, 24.), (120, 17.), (330, 26.), (60, 24.), (190, 27.), (150, 12.9), (240, 9.5)):
        scar(m, t, z, m.rnd(.7, 1.3), m.rnd(3., 5.5), "#a39a86", .5)
    _conductor(m)
    _chair(m)


def _conductor(m):
    """The copper strip that takes the lightning to the ground, gone green, with a clip at every metre."""
    t = math.radians(228)
    spot = lambda z, out=.02: ((reach(z) + out) * math.sin(t), -(reach(z) + out) * math.cos(t), z)
    beam(m, "gloss", spot(.9, .2), spot(29.7), .05, .012, up=(math.sin(t), -math.cos(t), 0), bevel=0, tint="#5f9c86")
    for z in np.arange(2., 29., 2.):
        with on_shaft(m, CONE, 228, z, .1):
            box(m, "iron", (-.06, -.035, 0), (.06, .02, .05), 0, hide="f", tint="#4a6e60")


def _chair(m):
    """The bosun's chair, left where the eleventh tin gave out: a plank, two ropes to the gallery and the tin on its hook."""
    t, top = math.radians(192), 29.66
    out = np.array([math.sin(t), -math.cos(t), 0])
    side = np.array([math.cos(t), math.sin(t), 0])
    seat = out * (reach(11.) + .17) + (0, 0, RAN_OUT - 1.)
    knot = seat + (0, 0, 1.15)
    rod(m, "rope", tuple(knot), tuple(out * 2.72 + (0, 0, top)), .014, 5, end="none"), lathe(m, "varnish", [(0, -.09), (.06, -.05), (.07, 0), (.06, .05), (0, .09)], *knot, 8, limit=60, tint="#c98e54")
    beam(m, "bare", tuple(seat - side * .36), tuple(seat + side * .36), .24, .035, up=(0, 0, 1), tint="#c9a878")
    for s in (-.32, .32):
        for d in (-.09, .09):
            rod(m, "rope", tuple(seat + side * s + out * d), tuple(knot), .009, 4, end="none")
    with m.at(*(seat + side * .5 - (0, 0, .42))):
        lathe(m, "steel", [(0, 0), (.13, 0), (.135, .01), (.13, .02), (.13, .22), (.12, .23), (.11, .2), (0, .2)], seg=12, limit=40, tint="#c3c6c4"), lathe(m, "gloss", [(.133, .05), (.133, .18)], seg=12, tint=CHERRY)
        rod(m, "steel", (0, 0, .22), (0, 0, .4), .006, 4, tint="silver")
    rod(m, "rope", tuple(seat - side * .34 - (0, 0, .02)), tuple(out * (reach(3.) + .2) - side * .2 + (0, 0, 3.4)), .01, 4, end="none")


# the gallery ---------------------------------------------------------------------------------------------------------------

def gallery(m):
    """An iron floor on sixteen brackets, flaring out from the tower's head, and on it the telescope through which the keeper counts the ferries."""
    lathe(m, "smooth", mouldings.trace([(0, 0), (.1, .02), (.1, .12), (.42, .5, "hollow"), (.46, .5), (.46, .58), (0, .6)], 1., .9) + (1.86, 28.55), seg=48, limit=45, tint=WHITE)
    for k in range(16):
        with m.at(turn=22.5 * k):
            plate(m, "iron", [(1.95, 28.75), (2.1, 28.72), (2.2, 29.1), (2.45, 29.42), (2.86, 29.62), (2.86, 29.74), (1.95, 29.74)], .07, y=-.035, tint=CHERRY)
    lathe(m, "iron", [(1.6, 29.74), (2.9, 29.74), (2.93, 29.77), (2.93, 29.87), (2.9, DECK), (.3, DECK)], seg=48, limit=40, tint=WHITE)
    ring = [tuple(q) for q in circle(RAIL, 24)]
    ironwork.castrail(m, ring, 1., DECK, "rings", CHERRY, posts=False, closed=True, plain=True)
    for k in range(0, 24, 3):
        x, y = ring[k]
        rod(m, "iron", (x, y, DECK), (x, y, DECK + 1.1), .035, 8, tint=CHERRY), lathe(m, "iron", [(.035, 0), (.06, .05), (0, .11)], x, y, DECK + 1.08, 8, limit=80, tint=CHERRY)
    _telescope(m)
    birds.gull(m, 2.75 * math.cos(2.2), 2.75 * math.sin(2.2), DECK + 1.01, 30), birds.pelican(m, 2.75 * math.cos(.35), 2.75 * math.sin(.35), DECK + 1.0, 290)


def _telescope(m):
    with m.at(1.25, 1.75, DECK, turn=215):
        for k in range(3):
            a = math.radians(120 * k + 30)
            rod(m, "varnish", (.34 * math.cos(a), .34 * math.sin(a), 0), (0, 0, 1.15), .02, 6, tint="#d9a066")
        with m.at(0, 0, 1.25, tip=90 - 8):
            lathe(m, "brass", [(0, -.52), (.045, -.52), (.045, -.5), (.032, -.48), (.032, -.3), (.05, -.29), (.05, .05), (.066, .06), (.066, .12)], seg=14, limit=40, tint="#d9b45a")
            lathe(m, "gloss", [(.068, .12), (.068, .5)], seg=14, tint="#5a2e1c"), lathe(m, "brass", [(.066, .5), (.078, .51), (.078, .62), (.06, .62)], seg=14, limit=40, tint="#d9b45a"), lathe(m, "dark", [(.06, .62), (0, .6)], seg=14, tint="black")
        lathe(m, "brass", [(.05, 0), (.05, .06), (0, .08)], 0, 0, 1.13, 8, limit=60, tint="#d9b45a")


def lantern(m):
    """Ten sides of glass in a red frame, the old lens turning in them, and a copper hat with a ship for a weather vane."""
    ring = lambda r, z: [np.array([r * math.cos(a), r * math.sin(a), z]) for a in np.arange(11) * math.tau / 10 + math.tau / 20]
    sill, mid, head = ring(GLASS, DECK + .42), ring(GLASS, DECK + 1.55), ring(GLASS, EAVE)
    lathe(m, "iron", [(GLASS + .07, DECK), (GLASS + .07, DECK + .34), (GLASS + .12, DECK + .36), (GLASS + .12, DECK + .42), (GLASS - .05, DECK + .42), (GLASS - .05, DECK)], seg=10, limit=10, first=18, tint=CHERRY)
    for a, b in zip(range(10), range(1, 11)):
        beam(m, "iron", sill[a], head[a], .06, .06, up=sill[a] * (1, 1, 0), bevel=0, end="none", tint=CHERRY), beam(m, "iron", mid[a], mid[b], .04, .035, bevel=0, end="none", tint=CHERRY)
        out = (sill[a] + sill[b]) * (1, 1, 0)
        for lo, hi in ((sill, mid), (mid, head)):
            m.quads("glass", [[lo[a], lo[b], hi[b], hi[a]]], [(0, 0), (.7, 0), (.7, .6), (0, .6)], np.repeat([out / np.linalg.norm(out)], 4, 0), tint="#b9cfcf", fade=.16)
    lathe(m, "iron", [(.4, 0), (.42, .5), (.5, .55), (0, .56)], z=DECK, seg=14, limit=40, tint=GREEN)
    with m.at(0, 0, DECK + .56):
        lens(m, .62, 1.35, 20, 8)
    lathe(m, "iron", [(1.1, EAVE + .02), (1.72, EAVE - .04), (1.78, EAVE), (1.78, EAVE + .07), (1.7, EAVE + .1), (1.3, EAVE + .5), (.8, EAVE + 1.1), (.4, EAVE + 1.45), (.24, EAVE + 1.52), (.24, EAVE + 1.7), (.33, EAVE + 1.78), (.3, EAVE + 1.95), (.12, EAVE + 2.06), (0, EAVE + 2.08)],
          seg=10, limit=14, first=18, tint="#b3261f")
    for k in range(10):
        a = math.tau * k / 10 + math.tau / 20
        line = [(1.72, .1), (1.31, .52), (.81, 1.12), (.41, 1.47)]
        for (r0, z0), (r1, z1) in zip(line, line[1:]):
            beam(m, "iron", (r0 * math.cos(a), r0 * math.sin(a), EAVE + z0), (r1 * math.cos(a), r1 * math.sin(a), EAVE + z1), .05, .04, bevel=0, end="none", tint="#8f1f1a")
        foot, (way, side, top) = np.array([1.72 * math.cos(a), 1.72 * math.sin(a), EAVE + .1]), frame((1.72 * math.cos(a), 1.72 * math.sin(a), .1), (1.31 * math.cos(a), 1.31 * math.sin(a), .52))
        m.quads("iron", [[foot + side * s * .025 + top * t * .02 for s, t in ((-1, -1), (-1, 1), (1, 1), (1, -1))]], tint="#8f1f1a")          # the cut end of the rib
    with m.at(0, 0, EAVE + 2.06):
        tops.vane(m, "ship", .9, .62, IRON)
    floor(m, "iron", [p[:2] for p in ring(GLASS + .03, 0)[:-1]], EAVE + .004, flip=True, tint=WHITE)          # it meets the underside of the eave
