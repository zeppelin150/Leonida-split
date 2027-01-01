"""Things that stand in more than one of the player's places: kitchen cupboards, a cooker, a sink, and the bench where the deck is built and mended."""
import math

import numpy as np

from parts import cloth
from parts.mouldings import blocks
from shop.solids import beam, box, lathe, rod, tube

STEEL, INK = "#b9bdbd", "#1c1f22"


# kitchens ------------------------------------------------------------------------------------------------------

def cupboards(m, x0, x1, deep=.6, low=.1, high=.88, tint="#8ea08c", stuff="gloss", drawers=(), knobs="brass", panels=True, width=.5, y=0., open_=()):
    """A run of cupboards in a wall's frame, their fronts to -y; drawers numbers the ones that are three drawers, open_ those without a door."""
    n = max(1, round((x1 - x0) / width))
    w, face = (x1 - x0) / n, y - deep
    box(m, stuff, (x0, face, low), (x1, y, high), bevel=0, hide="bft", tint=tint)
    if low < .3:          # a plinth, unless they hang on the wall
        box(m, "dark", (x0 + .02, face + .06, 0), (x1 - .02, y, low), bevel=0, hide="bft")
    for k in range(n):
        if k not in open_:
            front(m, x0 + k * w + .012, x0 + (k + 1) * w - .012, face, low, high, k, k in drawers, panels, stuff, tint, knobs)


def front(m, a, b, face, low, high, k, drawers, panels, stuff, tint, knobs):
    """One door with a raised frame, or three drawers, each with its handle."""
    cuts = [low + .012, low + (high - low) * .36, low + (high - low) * .7, high - .012] if drawers else [low + .012, high - .012]
    lo, hi, pulls = [], [], []
    for z0, z1 in zip(cuts, cuts[1:]):
        lo.append((a, face - .02, z0)), hi.append((b, face, z1 - .012 * (z1 < high - .02)))
        pulls.append(((a + b) / 2, z1 - .07) if drawers else ((a + .05) if k % 2 else (b - .05), high - .12))
        if panels and z1 - z0 > .3:
            lo += [(a, face - .03, z0), (b - .07, face - .03, z0), (a + .07, face - .03, z0), (a + .07, face - .03, z1 - .07)]
            hi += [(a + .07, face - .02, z1), (b, face - .02, z1), (b - .07, face - .02, z0 + .07), (b - .07, face - .02, z1)]
    blocks(m, stuff, lo, hi, "klrtb", tint, .012)
    metal = ("brass", "gold") if knobs == "brass" else ("chrome", STEEL)
    for x, z in pulls:
        box(m, metal[0], (x - .045, face - .055, z - .007), (x + .045, face - .035, z + .007), bevel=0, tint=metal[1])


def top(m, x0, x1, deep=.63, z=.88, stuff="marble", tint=None, y=0., thick=.035, hole=None):
    """A worktop, with a hole for a sink: (x0, y0, x1, y1)."""
    face = y - deep
    if not hole:
        return box(m, stuff, (x0, face, z), (x1, y, z + thick), bevel=.005, tint=tint)
    a, b, c, d = hole
    for lo, hi in (((x0, face), (a, y)), ((c, face), (x1, y)), ((a, face), (c, b)), ((a, d), (c, y))):
        box(m, stuff, (*lo, z), (*hi, z + thick), bevel=0, tint=tint)
    return None


def sink(m, hole, z=.915, deep=.2, tint="white", stuff="gloss", tap="brass", tall=.3):
    """A basin under its hole in the worktop, and a tap like a swan's neck."""
    a, b, c, d = hole
    low, z = z - deep, z - .002          # a hair under the worktop, in its hole
    a, b, c, d = a + .002, b + .002, c - .002, d - .002
    m.quads(stuff, [[(a, b, low), (c, b, low), (c, d, low), (a, d, low)], [(a, d, z), (a, d, low), (c, d, low), (c, d, z)], [(c, b, z), (c, b, low), (a, b, low), (a, b, z)], [(a, b, z), (a, b, low), (a, d, low), (a, d, z)], [(c, d, z), (c, d, low), (c, b, low), (c, b, z)]], tint=tint)
    x, y = (a + c) / 2, d + .05
    path = [(x, y, z), (x, y, z + tall * .7), (x, y - .03, z + tall * .92), (x, y - .09, z + tall), (x, y - .16, z + tall * .9), (x, y - .17, z + tall * .74)]
    tube(m, tap, path, .012, 7, tint="gold" if tap == "brass" else STEEL)
    for s in (-.1, .1):
        lathe(m, tap, [(.018, 0), (.014, .05), (.03, .055), (.03, .07), (0, .072)], x + s, y, z, 8, tint="gold" if tap == "brass" else STEEL)


def cooker(m, x, w=.9, deep=.64, high=.91, tint="#2f4a44", rail="brass", y=0., pots=True):
    """A cooker with five gas rings, two ovens and a rail for the cloth."""
    a, b, face = x - w / 2, x + w / 2, y - deep
    metal = "gold" if rail == "brass" else STEEL
    box(m, "gloss", (a, face, .09), (b, y, high), bevel=.008, hide="bf", tint=tint), box(m, "dark", (a + .02, face + .05, 0), (b - .02, y, .09), bevel=0, hide="bft")
    box(m, "iron", (a, face - .01, high), (b, y, high + .02), bevel=.004, tint=INK)
    cut = a + w * .6
    for lo, hi, z0, z1 in ((a + .02, cut - .01, .14, .68), (cut + .01, b - .02, .14, .68)):
        box(m, "gloss", (lo, face - .025, z0), (hi, face, z1), bevel=.006, hide="f", tint=tint), rod(m, rail, (lo + .04, face - .06, z1 - .07), (hi - .04, face - .06, z1 - .07), .01, 6, tint=metal)
        box(m, "dark", (lo + .07, face - .028, z0 + .1), (hi - .07, face - .02, z1 - .17), bevel=0, hide="f")
    for k in range(6):
        with m.facing((a + w * (k + .5) / 6, face, .78), (1, 0, 0), (0, 0, 1)):
            lathe(m, rail, [(.022, 0), (.022, .02), (.0, .022)], seg=9, tint=metal)
    for dx, dy in ((-.3, -.17), (-.3, .14), (.3, -.17), (.3, .14), (0, 0)):
        p = x + dx * w / .9, face + deep / 2 + dy
        for turn in (0, 90):
            with m.at(*p, high + .02, turn=turn):
                box(m, "iron", (-.11, -.008, .012), (.11, .008, .028), bevel=0, tint=INK)
        lathe(m, "iron", [(.05, 0), (.045, .012), (0, .013)], *p, high + .02, 10, tint="#3a3d40")


def hood(m, x, z0, z1, w=.9, deep=.5, tint=STEEL, stuff="steel"):
    """A hood over it that narrows to its flue."""
    lo, hi = [(-w / 2, -deep), (w / 2, -deep), (w / 2, 0), (-w / 2, 0)], [(-.16, -.3), (.16, -.3), (.16, 0), (-.16, 0)]
    at = lambda p, z: [(x + a, b, z) for a, b in p]
    for low, up, a, b in ((lo, lo, z0, z0 + .07), (lo, hi, z0 + .07, z0 + .4), (hi, hi, z0 + .4, z1)):
        p, q = at(low, a), at(up, b)
        m.quads(stuff, [[p[k], p[(k + 1) % 4], q[(k + 1) % 4], q[k]] for k in (0, 1, 3)], tint=tint)
    m.quads("dark", [at(lo, z0)[::-1]])


def hanging_pots(m, x0, x1, y, z, n=5):
    """Pans on hooks along a rail."""
    rod(m, "iron", (x0, y, z), (x1, y, z), .008, 6, tint=INK)
    for k in range(n):
        x, r = x0 + (x1 - x0) * (k + .5) / n, .07 + .018 * (k * 2 % 3)
        rod(m, "iron", (x, y - .012, z), (x, y - .012, z - .17), .007, 5, tint=INK)
        with m.facing((x, y - .035, z - .17 - r), (1, 0, 0), (0, 0, 1)):
            lathe(m, "brass" if k % 2 else "iron", [(0, 0), (r * .9, 0), (r, .012), (r * 1.06, .05), (r * .98, .05), (r * .9, .012), (0, .01)], seg=14, tint="#b8683f" if k % 2 else INK)


# the deck bench -----------------------------------------------------------------------------------------------

def bench(m, w=2., deep=.75, high=.78, wood="#8a6242", legs="iron", glow="#1f9a86", second="#c4701c", mat="#24403c", lamp=True, screens=True):
    """A workbench about 0, 0 at which one stands at +y: a mat with the deck opened up on it, a soldering iron, bins of parts, two screens and a lamp on an arm."""
    box(m, "teak", (-w / 2, -deep / 2, high - .05), (w / 2, deep / 2, high), bevel=.008, tint=wood)
    for x in (-w / 2 + .07, w / 2 - .07):
        for y in (-deep / 2 + .07, deep / 2 - .07):
            box(m, legs, (x - .03, y - .03, 0), (x + .03, y + .03, high - .05), bevel=0, hide="bt", tint=INK)
        box(m, legs, (x - .02, -deep / 2 + .1, .12), (x + .02, deep / 2 - .1, .16), bevel=0, hide="fk", tint=INK)
    box(m, legs, (-w / 2 + .1, -deep / 2 + .05, .12), (w / 2 - .1, -deep / 2 + .09, .16), bevel=0, hide="lr", tint=INK)
    with m.at(0, 0, high):
        box(m, "rubber", (-.42, -.12, 0), (.36, .34, .006), bevel=0, hide="b", tint=mat)
        deck(m, -.05, .1, .006, 180, glow), iron(m, .5, .08, glow), small_things(m, -.72, .12)
        if screens:
            screen(m, -.42, -.18, 0, .62, .36, 180 - 9, glow), screen(m, .3, -.2, 0, .5, .3, 180 + 10, second)
        bins(m, w / 2 - .25, -.2, second)
        if lamp:
            arm_lamp(m, -w / 2 + .12, -.26, second)


def deck(m, x, y, z, turn=0., glow="#1f9a86"):
    """The cyber deck itself: a fat keyboard with a strip of screen, one side of its case off and the boards to be seen, a cable with a clip."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-.2, -.1, 0), (.2, .1, .035), bevel=.008, tint="#33383b"), box(m, "plastic", (-.2, .055, .035), (.2, .1, .06), bevel=.006, tint="#33383b")
        m.quads("led", [[(-.17, .053, .038), (.05, .053, .038), (.05, .06, .058), (-.17, .06, .058)]], tint=glow)
        lo = [(-.185 + .0305 * k, -.085 + .031 * j, .035) for j in range(4) for k in range(9)]
        blocks(m, "plastic", lo, [(a + .026, b + .026, c + .009) for a, b, c in lo], "fklrt", "#8f958f", .05)
        box(m, "gloss", (.1, -.085, .033), (.19, .045, .037), bevel=0, hide="b", tint="#2d6b48")
        chips = [(.108, -.07), (.14, -.07), (.108, -.03), (.15, -.02), (.12, .015)]
        blocks(m, "plastic", [(a, b, .037) for a, b in chips], [(a + .024, b + .024, .043) for a, b in chips], "fklrt", INK, .05)
        tube(m, "plastic", [(.2, .07, .03), (.27, .08, .012), (.33, .01, .006), (.3, -.08, .006), (.38, -.13, .006)], .005, 5, tint="#c9452f")


def iron(m, x, y, glow):
    """A soldering station, and smoke it has left on its sponge."""
    box(m, "plastic", (x - .07, y - .08, 0), (x + .07, y + .06, .1), bevel=.008, tint="#3f5f8a"), m.quads("led", [[(x + .05, y + .0605, .05), (x - .05, y + .0605, .05), (x - .05, y + .0605, .085), (x + .05, y + .0605, .085)]], tint="#e8553a")
    for k in range(5):
        lathe(m, "chrome", [(.02 - .002 * k, .02 * k), (.022 - .002 * k, .02 * k + .01)], x + .15, y, .01, 8, tint=STEEL)
    rod(m, "plastic", (x + .15, y, .1), (x + .17, y + .02, .22), .011, 7, tint="#2c5f8a"), tube(m, "rubber", [(x + .17, y + .02, .22), (x + .2, y + .05, .2), (x + .18, y + .12, .01), (x + .05, y + .08, .01)], .004, 4, tint=INK)


def small_things(m, x, y):
    """A multimeter, a spool of solder, a mug, and loose boards."""
    box(m, "plastic", (x - .04, y - .07, 0), (x + .04, y + .07, .03), bevel=.006, tint="#d9a62c"), m.quads("led", [[(x + .03, y + .0, .0305), (x + .03, y + .05, .0305), (x - .03, y + .05, .0305), (x - .03, y, .0305)]], tint="#9fb9a0")
    lathe(m, "chrome", [(.03, 0), (.03, .006), (.018, .01), (.018, .035), (.03, .04), (.03, .046), (0, .046)], x + .12, y + .1, 0, 10, tint=STEEL)
    lathe(m, "gloss", [(.036, 0), (.04, .09), (.035, .09), (.032, .015), (0, .015)], x - .08, y - .16, 0, 12, tint="#c65a3e"), lathe(m, "smooth", [(.035, .075), (0, .075)], x - .08, y - .16, 0, 10, tint="#2e1c12")
    for k in range(3):
        with m.at(x + .1, y - .1 - .07 * k, .001 + .004 * k, turn=m.rnd(-30, 30)):
            box(m, "gloss", (-.05, -.035, 0), (.05, .035, .003), bevel=0, tint=("#2d6b48", "#23506e", "#2d6b48")[k]), box(m, "plastic", (-.02, -.015, .003), (.01, .015, .008), bevel=0, tint=INK)


def screen(m, x, y, z, w, h, turn, glow):
    """A screen on a foot, its face to -y in its own frame: lines of text and a plan of somebody else's network."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-w / 2, -.02, .12), (w / 2, .012, .12 + h), bevel=.006, tint=INK), box(m, "plastic", (-.02, .01, 0), (.02, .03, .3), bevel=0, tint=INK), box(m, "plastic", (-.11, -.07, 0), (.11, .09, .012), bevel=.004, tint=INK)
        m.quads("led", [[(-w / 2 + .01, -.021, .13), (w / 2 - .01, -.021, .13), (w / 2 - .01, -.021, .11 + h), (-w / 2 + .01, -.021, .11 + h)]], tint="#04100f")
        rows = int((h - .05) / .024)
        spans = [(-w / 2 + .025 + .02 * m.pick((0, 0, 1, 2)), .135 + .024 * k, m.rnd(.06, w * .42)) for k in range(rows)]
        m.quads("led", [[(a, -.0235, b), (a + c, -.0235, b), (a + c, -.0235, b + .009), (a, -.0235, b + .009)] for a, b, c in spans], tint=glow)
        spots = [(w * m.rnd(.08, .42), .15 + m.rnd(0, h - .08)) for _ in range(6)]
        m.quads("led", [[(a - .009, -.029, b - .009), (a + .009, -.029, b - .009), (a + .009, -.029, b + .009), (a - .009, -.029, b + .009)] for a, b in spots], tint=glow)
        for (a, b), (c, d) in zip(spots, spots[1:]):
            n = np.array([b - d, c - a]) / max(math.hypot(c - a, d - b), .01) * .0016
            m.both("led", [[(a - n[0], -.0262, b - n[1]), (c - n[0], -.0262, d - n[1])], [(a + n[0], -.0262, b + n[1]), (c + n[0], -.0262, d + n[1])]], tint=glow)


def bins(m, x, y, tint):
    """A little chest of clear drawers, each full of another kind of part."""
    box(m, "plastic", (x - .17, y - .09, 0), (x + .17, y + .07, .36), bevel=.004, tint="#3b4245")
    for j in range(5):
        for k in range(4):
            a, b = x - .16 + .081 * k, .012 + .069 * j
            box(m, "plastic", (a, y + .07, b), (a + .075, y + .078, b + .06), bevel=0, hide="k", tint=m.pick(("#7f8f90", "#8f8468", "#6e8a86", tint)))


def arm_lamp(m, x, y, glow):
    lathe(m, "iron", [(.06, 0), (.06, .02), (.015, .03), (0, .03)], x, y, 0, 12, tint="#c65a3e")
    a, b, c = (x, y, .03), (x - .05, y - .02, .42), (x + .24, y + .2, .58)
    for p, q in ((a, b), (b, c)):
        rod(m, "chrome", p, q, .007, 6, tint=STEEL)
    with m.at(*c):
        lathe(m, "gloss", [(.085, -.1), (.03, .01), (0, .015)], seg=14, tint="#c65a3e"), lathe(m, "gloss", [(.028, .005), (.082, -.1)], seg=14, tint="white")
        lathe(m, "led", [(0, -.085), (.03, -.07), (.03, -.04)], seg=8, tint="#ffe2ad")


def stool(m, x, y, high=.62, tint="#31544f"):
    """A round stool on a screw, as in a dentist's back room."""
    cloth.cushion(m, x, y, high - .06, .36, .36, .08, tint=tint, soft=.25, pinch=0, plain=True)
    rod(m, "chrome", (x, y, .05), (x, y, high - .05), .02, 8, tint=STEEL)
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3
        beam(m, "chrome", (x, y, .07), (x + .25 * math.cos(a), y + .25 * math.sin(a), .03), .03, .02, bevel=0, tint=STEEL)
