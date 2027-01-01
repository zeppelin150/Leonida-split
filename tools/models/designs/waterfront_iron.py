"""Iron to lift, and what stands round it in a gym. Everything on the floor at x, y, its front to +y."""
import math

import numpy as np

from shop.solids import beam, box, lathe, rod, tube

from .waterfront import ENDS

PLATES = {"red": (.225, .05), "royal": (.225, .045), "yellow": (.2, .04), "charcoal": (.17, .035), "white": (.12, .03)}
STEEL = dict(tint="silver")


def disc(m, x, r, thick, tint, seg=16, hole=.3):
    """A weight on a bar along x, its middle at x: a rim, a dish, a hub."""
    for s in ENDS:
        with m.at(x + s * thick / 2, 0, 0, lean=90 * s):
            lathe(m, "gloss", [(r, -thick / 2), (r, -.004), (r - .012, 0), (r * .78, 0), (r * .7, -thick * .22), (r * hole, -thick * .22), (r * hole * .8, 0), (0, 0)], seg=seg, limit=40, tint=tint)


def barbell(m, x, y, z, load=("red", "charcoal"), long=2.1, turn=0.):
    with m.at(x, y, z, turn=turn):
        rod(m, "steel", (-long / 2, 0, 0), (long / 2, 0, 0), .015, 7, **STEEL)
        for s in ENDS:
            at = s * (long / 2 - .36)
            for name in load:
                r, thick = PLATES[name]
                disc(m, at + s * thick / 2, r, thick, name)
                at += s * (thick + .006)


def dumbbell(m, x, y, z, size=1., tint="charcoal", turn=0.):
    with m.at(x, y, z, turn=turn, size=size):
        rod(m, "steel", (-.06, 0, 0), (.06, 0, 0), .015, 6, end="none", **STEEL)
        for s in ENDS:
            with m.at(s * .06, 0, 0, lean=90 * s):
                lathe(m, "gloss", [(.0, .0), (.045, 0), (.06, .012), (.06, .07), (.045, .085), (0, .085)], seg=6, limit=30, tint=tint)


def kettlebell(m, x, y, z, tint="red", size=1.):
    with m.at(x, y, z, turn=m.rnd(0, 180), size=size):
        lathe(m, "gloss", [(.06, 0), (.1, .05), (.1, .12), (.05, .18), (0, .185)], seg=9, limit=60, tint=tint)
        tube(m, "steel", [(-.055, 0, .15), (-.065, 0, .24), (.065, 0, .24), (.055, 0, .15)], .016, 6, tint="charcoal")


def rack(m, x, y, turn=0., tint="#d9682b", load=("red", "royal"), z=0.):
    """A cage with a barbell waiting in its hooks, spare plates on its back legs."""
    with m.at(x, y, z, turn=turn):
        for sx in ENDS:
            for sy in ENDS:
                beam(m, "gloss", (sx * .6, sy * .6, -.02), (sx * .6, sy * .6, 2.35), .075, .075, up=(0, 1, 0), bevel=.005, tint=tint)
            for lift in (.065, .75, 2.31):
                beam(m, "gloss", (sx * .6, -.56, lift), (sx * .6, .56, lift), .06 if lift != .75 else .03, .07, bevel=.004, tint=tint)
            box(m, "steel", (sx * .6 - .045, .64, 1.32), (sx * .6 + .045, .74, 1.36), bevel=.003, tint="silver"), box(m, "steel", (sx * .6 - .045, .72, 1.36), (sx * .6 + .045, .74, 1.42), bevel=.003, tint="silver")
            for lift, name in ((.5, "royal"), (1.05, "charcoal"), (1.6, "yellow")):
                with m.at(sx * .66, -.6, lift):
                    disc(m, sx * .03, PLATES[name][0], .045, name, 14)
        for sy in ENDS:
            beam(m, "gloss", (-.56, sy * .6, 2.31), (.56, sy * .6, 2.31), .06, .07, bevel=.004, tint=tint)
        box(m, "rubber", (-1.2, -1.0, .0), (1.2, 1.6, .018), bevel=.004, tint="#1c1c1e")
        barbell(m, 0, .69, 1.385, load)


def bench(m, x, y, turn=0., pad="#b23a2c", up=0., z=0.):
    """A bench with a padded board, its back raised up degrees."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-.15, -.1, .38), (.15, .62, .46), bevel=.02, tint=pad)
        with m.at(0, -.12, .4, tip=up):
            box(m, "plastic", (-.15, -.78, -.02), (.15, 0, .06), bevel=.02, tint=pad)
        beam(m, "gloss", (0, -.75, .3), (0, .55, .36), .07, .07, bevel=.004, tint="charcoal")
        for q in (-.7, .5):
            beam(m, "gloss", (0, q, .03), (0, q, .36), .06, .06, up=(0, 1, 0), bevel=.004, tint="charcoal"), beam(m, "gloss", (-.28, q, .03), (.28, q, .03), .06, .05, bevel=.004, tint="charcoal")


def dumbbells(m, x0, x1, y, z=0., tint="#d9682b"):
    """Two long shelves of them, small to large, and one that somebody put back in the wrong place."""
    for x in np.linspace(x0, x1, 4):
        beam(m, "gloss", (x, y - .3, 0), (x, y - .18, 1.0), .05, .08, up=(0, 1, 0), bevel=.004, tint=tint), beam(m, "gloss", (x, y - .32, .03), (x, y + .3, .03), .06, .05, bevel=.004, tint=tint)
    for row, (back, high) in enumerate(((.05, .36), (-.16, .8))):
        beam(m, "gloss", (x0 - .1, y + back - .08, high + .03), (x1 + .1, y + back - .08, high + .03), .05, .03, bevel=.003, tint="charcoal")
        beam(m, "gloss", (x0 - .1, y + back + .1, high - .02), (x1 + .1, y + back + .1, high - .02), .05, .03, bevel=.003, tint="charcoal")
        for k, x in enumerate(np.arange(x0 + .1, x1 - .05, .27)):
            dumbbell(m, x, y + back, high + .09, .85 + .35 * (k / 12 % 1) + .1 * (1 - row), "#b23a2c" if row and k == 7 else "charcoal", 90 + m.rnd(-4, 4))


def treadmill(m, x, y, turn=0., tint="#2c3038", z=0.):
    """Its runner looks to +y. 260 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-.4, -.85, .03), (.4, .85, .17), bevel=.03, tint=tint), box(m, "rubber", (-.27, -.84, .17), (.27, .6, .178), bevel=0, hide="b", tint="#151517")
        box(m, "plastic", (-.42, .5, .1), (.42, .92, .32), bevel=.05, tint=tint)
        for s in ENDS:
            beam(m, "gloss", (s * .38, .72, .2), (s * .38, .55, 1.3), .06, .09, bevel=.008, tint="silver"), beam(m, "plastic", (s * .38, .58, 1.12), (s * .38, .02, 1.02), .05, .05, bevel=.01, tint=tint)
        with m.at(0, .56, 1.34, tip=-25):
            box(m, "plastic", (-.44, -.05, -.16), (.44, .05, .18), bevel=.03, tint=tint), box(m, "led", (-.28, -.055, -.06), (.28, -.04, .14), bevel=0, tint="#4fb5d9")


def bag(m, x, y, top, long=1.25, tint="#8e2230", sway=0., r=.18):
    """A heavy bag on four chains, taped where it is hit most."""
    with m.at(x, y, top, lean=sway):
        for a in range(3):
            rod(m, "iron", (0, 0, -.02), (.9 * r * math.cos(a * 2.1), .9 * r * math.sin(a * 2.1), -.62), .006, 4, tint="silver")
        lathe(m, "plastic", [(0, -.64 - long), (r * .9, -.63 - long), (r, -.56 - long), (r, -.68), (r * .9, -.62), (0, -.61)], seg=14, limit=45, tint=tint)
        for lift in (-.9, -1.28):
            lathe(m, "plastic", [(r + .003, lift - .1), (r + .003, lift)], seg=14, tint="silver")


def ring(m, x, y, size=5., z=0., high=.55, mat="#3c6f8f", ropes=("#b23a2c", "#efe6cf", "#2e4a7d")):
    """A boxing ring: skirted stand, mat, posts with pads, three ropes that hang a little."""
    half, rope = size / 2, size / 2 - .28
    with m.at(x, y, z):
        box(m, "canvas", (-half, -half, 0), (half, half, high - .05), bevel=0, hide="bt", tint="#20242b"), box(m, "canvas", (-half - .02, -half - .02, high - .06), (half + .02, half + .02, high), bevel=.015, tint=mat)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            rod(m, "gloss", (a * half * .95, b * half * .95, high - .03), (a * half * .95, b * half * .95, high + 1.45), .05, 8, tint="charcoal")
            paint = ropes[0] if a == b else ropes[2]
            with m.at(a * (rope + .0), b * (rope + .0), high + .28, turn=45):
                box(m, "plastic", (-.11, -.11, 0), (.11, .11, 1.12), bevel=.04, tint=paint)
        for k, paint in enumerate(ropes):
            lift = high + .42 + .37 * k
            for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
                t = np.linspace(0, 1, 5)[:, None]
                line = np.array(p) * (1 - t) + np.array(q) * t
                tube(m, "plastic", np.column_stack([line * rope, lift - .035 * np.sin(np.pi * t[:, 0])]), .018, 5, end="none", tint=paint)


def bike(m, x, y, turn=0., tint="#d9682b", z=0.):
    """A bicycle that goes nowhere, with a fan for a wheel."""
    with m.at(x, y, z, turn=turn):
        for q in (-.5, .5):
            beam(m, "gloss", (-.25, q, .03), (.25, q, .03), .07, .05, bevel=.005, tint="charcoal")
        beam(m, "gloss", (0, -.5, .05), (0, .5, .05), .06, .06, bevel=.004, tint="charcoal")
        with m.at(0, .36, .48, lean=90):
            lathe(m, "gloss", [(0, -.05), (.3, -.05), (.33, -.03), (.33, .03), (.3, .05), (0, .05)], seg=18, limit=40, tint=tint)
        beam(m, "gloss", (0, -.28, .05), (0, -.34, .92), .05, .06, bevel=.004, tint="charcoal"), box(m, "plastic", (-.1, -.46, .92), (.1, -.2, .98), bevel=.03, tint="black")
        beam(m, "gloss", (0, .3, .5), (0, .2, 1.1), .05, .06, bevel=.004, tint="charcoal"), rod(m, "rubber", (-.26, .16, 1.1), (.26, .16, 1.1), .018, 6)
