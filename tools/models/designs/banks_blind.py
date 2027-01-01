"""What gathers on the blind sides of the offshore banks: a window for people who wouldn't get out of the car, the islands in tile, the letterboxes of
companies without an office, a coin as high as a man; and the pipes, chains and ladders of a back wall.

Things on a wall are in its own frame (x along, z up, outside is -y); things on the ground stand at x, y.
"""
import math

import numpy as np

from parts import fittings, rooftop, rooms, steel_more, wear
from parts.modern import bars
from shop.colour import tint as light
from shop.outline import fill, wound
from shop.solids import box, lathe, rod, tube

from .banks_glass import pane
from .banks_shell import name, script


# on a wall ----------------------------------------------------------------------------------------------------

def teller(m, x, trim="#efe6da", ink="#2f8f8a"):
    """A bank clerk's window for cars, shut since the cash machine came: a shutter that stuck half way, a steel drawer, a round speaker, a hood with its name. 700 triangles."""
    x0, x1, z0, z1 = x - .8, x + .8, 1.05, 2.05
    pane(m, rooms.cell(m, "blind"), x0, z0, x1, z1, (x0, z0, x1, z1), -.012, .75)
    steel_more.roller(m, x, z0, 1.6, 1., -.014, .42, "silver", hood=False, plain=True, age=.8)
    bars(m, "steel", [(x0 - .2, z0 - .14, x1 + .2, z0), (x0 - .2, z1, x1 + .2, z1 + .16), (x0 - .2, z0, x0 - .1, z1), (x1 + .1, z0, x1 + .2, z1)], -.1, 0, tint="silver")
    box(m, "chrome", (x - .32, -.2, .68), (x + .32, 0, .9), .012, 1., "f", tint="silver")
    rod(m, "chrome", (x - .2, -.225, .8), (x + .2, -.225, .8), .012, 6)
    box(m, "smooth", (x - 1.3, -.34, 2.42), (x + 1.3, 0, 2.58), .015, 1.5, "f", tint=trim)
    box(m, "led", (x - .5, -.24, 2.39), (x + .5, -.12, 2.421), 0, 9., "t")
    name(m, "AUTOBANCO", .36, x, 2.98, "motel", "gloss", trim, side=ink, space=.08)
    with m.at(x1 + .46, 0, 1.5, tip=90):
        lathe(m, "chrome", [(.13, 0), (.13, .03), (.1, .035)], seg=16, tint="silver")
        lathe(m, "paint", [(.1, .03), (0, .028)], seg=16, tint="#1b1d1c")
    bars(m, "paint", [(x1 + .36, 1.08, x1 + .56, 1.26)], -.02, 0, tint="chalk")
    bars(m, "paint", [(x - .36, 1.1, x + .36, 1.4)], -.08, -.07, tint="#f0e7cf")                # the card that says so
    script(m, "CERRADO", .12, x, 1.3, -.081, "heavy", "#a3352a", fit=(.6, .12))
    script(m, "USE EL CAJERO", .05, x, 1.17, -.081, "plain", "#3a3a38", fit=(.6, .06))
    for s in (-1, 1):                                                        # bent pipe that kept bumpers off the drawer, and the bumpers' paint on it
        a = x + s * .95
        tube(m, "gloss", fittings.bend([(a, -.12, -.1), (a, -.12, .78), (a, -.36, .78), (a, -.36, -.1)], .09, 3), .03, 7, tint="yellow")
    wear.stain(m, "rustrun", x - .1, .68, .5, .5, .7, -.036)
    wear.stain(m, "drip", x + 1.1, 2.42, .5, 1.3, .6, -.006)


def letterboxes(m, x0, z0, cols=18, rows=12, w=.15, h=.105):
    """A wall of little brass doors, each the whole office of a company. One hangs open, a few are so full that the post sticks out. 7 triangles a door."""
    wide, high = cols * w, rows * h
    box(m, "varnish", (x0 - .1, -.05, z0 - .1), (x0 + wide + .1, 0, z0 + high + .1), .01, 1.2, "f", tint="#6b4a30")
    bars(m, "paint", [(x0, z0, x0 + wide, z0 + high)], -.0605, -.05, tint="#1c1713")          # close behind the doors, or one looks in between from the street
    at = [(x0 + i * w, z0 + j * h) for j in range(rows) for i in range(cols) if (i, j) != (11, 4)]
    tone = np.repeat(light("gold") * (1 + m.dice.normal(0, .09, (len(at), 1))), 4, 0)
    m.quads("brass", [[(a + .006, -.062, b + .006), (a + w - .006, -.062, b + .006), (a + w - .006, -.062, b + h - .006), (a + .006, -.062, b + h - .006)] for a, b in at], tint=np.clip(tone, 0, 1))
    m.quads("paint", [[(a + .03, -.064, b + .062), (a + w - .03, -.064, b + .062), (a + w - .03, -.064, b + .074), (a + .03, -.064, b + .074)] for a, b in at], tint="#1c1713")
    for k in range(9):                                                       # post nobody has come for
        a, b = at[int(m.rnd(0, len(at) - .01))]
        letter = [(a + .035, -.066, b + .066), (a + w - .04, -.066, b + .068), (a + w - .035, -.13, b + .03 - .01 * (k % 3)), (a + .03, -.13, b + .034)]
        m.quads("paint", [letter, letter[::-1]], tint=("chalk", "#e8d7a8", "#c9d6de")[k % 3])
    a, b = x0 + 11 * w, z0 + 4 * h
    m.quads("brass", [[(a + .006, -.062, b + .006), (a - .05, -.19, b + .006), (a - .05, -.19, b + h - .006), (a + .006, -.062, b + h - .006)][::s] for s in (1, -1)], tint="gold")
    script(m, "%d  %s" % (cols * rows, "COMPAÑÍAS"), .085, x0 + wide / 2, z0 + high + .2, -.008, "plain", "#57432f")


# the islands in tile --------------------------------------------------------------------------------------------

# Outlines traced from the plan of the islands that we drew ourselves (docs/gta6/maps): x to the east, y to the south, a hundred metres about five units.
ISLANDS = (
    ("#e0a24a", [(42, 156), (41, 150), (44, 143), (46, 134), (49, 132), (53, 133), (56, 136), (60, 136), (98, 129), (101, 131), (101, 140), (98, 150), (99, 156), (95, 160), (85, 163), (74, 164), (70, 163), (66, 160), (60, 163), (52, 161), (45, 158)]),
    ("#8fa657", [(73, 125), (74, 121), (83, 117), (100, 112), (112, 110), (119, 111), (120, 114), (115, 118), (102, 120), (88, 122), (76, 125)]),
    ("#b9b27a", [(119, 156), (120, 151), (124, 148), (130, 147), (150, 151), (168, 155), (170, 159), (165, 165), (170, 173), (170, 178), (164, 181), (145, 178), (128, 173), (124, 168), (120, 162)]),
    ("#d9887c", [(56, 18), (58, 15), (70, 11), (86, 7), (100, 9), (113, 14), (119, 18.6), (130, 21), (139, 28), (144, 36), (144, 41), (140, 43), (135, 40), (124, 26.6), (119, 24.2), (112, 23.4), (106, 20), (96, 18), (89, 21), (83, 18), (70, 16), (60, 20)]),
    ("#6f9152", [(152, 47), (156, 45), (161, 49), (162, 53), (159, 55), (154, 51)]),
    ("#6f9152", [(169, 86), (170, 80), (173, 77), (175, 80), (176, 85), (175, 96), (172, 97), (169, 94)]),
    ("#8fa657", [(160, 131), (162, 127), (169, 119), (172, 116), (174, 118), (168, 126), (163, 132)]),
    ("#e7b3b4", [(135, 119), (137, 115), (144, 114), (150, 115), (151, 119), (147, 124), (140, 125), (136, 123)]),
    ("#8fa657", [(25, 71), (30, 69), (34, 66), (37, 67), (37, 70), (30, 73)]))
CAYS = ((47, 14, 2.4), (40, 9, 1.3), (152, 31, 1.7), (165, 62, 1.8), (172, 69, 1.1), (174, 107, 1.2), (133, 131, 2.6), (154, 128, 2.), (145, 136, 1.5), (116, 139, 1.4), (114, 148, 2.4), (115, 166, 2.4), (22, 164, 3.), (27, 173, 2.), (91, 180, 2.8))


def islands(m, x, z, w=8.4, h=3.3, sea="#22617f", gold="#e9ae34"):
    """A map of the islands in tile, drawn long to fill the wall, with a sun for every branch of the bank. One sun has fallen off, and a name has been chiselled away. 2,300 triangles."""
    bars(m, "tiles", [(x, z, x + w, z + h)], -.014, 0, tint=sea)
    bars(m, "smooth", [(x - .12, z - .12, x + w + .12, z), (x - .12, z + h, x + w + .12, z + h + .12), (x - .12, z, x, z + h), (x + w, z, x + w + .12, z + h)], -.07, 0, tint="#f1ece0")
    across = [(x, z + h * k / 6 - .008, x + w, z + h * k / 6 + .008) for k in range(1, 6)]
    bars(m, "tiles", across + [(x + w * k / 12 - .008, z, x + w * k / 12 + .008, z + h) for k in range(1, 12)], -.017, -.014, "lrtb", tint="#4f93a8")

    def spot(p, q):
        return (p - 14) / 168 * w, h - (q + 1) / 190 * h
    with m.at(x, 0, z):
        _land(m, spot)
        _marks(m, spot, gold)


def _land(m, spot):
    """Every island in three cuts of tile: the shallows round it, its beach, its own colour."""
    cays = [("#8fa657", [(a + r * math.cos(t) * .9, b + r * math.sin(t) * 1.5) for t in np.linspace(0, 5.5, 8)]) for a, b, r in CAYS]
    for paint, line in (*ISLANDS, *cays):
        for grow, tone, y in ((.17, "#79cdbf", -.02), (0., "#f0dfb4", -.026), (-.04, paint, -.032)):
            _flat(m, "tiles", _swollen([spot(*p) for p in line], grow), y, tone)


def _marks(m, spot, gold):
    """Suns for the branches, a rose for the compass, names; and bare mortar where the sun of Isla Rosa hung, and where somebody didn't want to find a name."""
    for p in ((64, 143), (104, 116), (158, 157), (168, 124)):
        _flat(m, "brass", _star(*spot(*p), .15, 8), -.045, gold)
    _flat(m, "cement", _star(*spot(88, 14), .15, 8), -.045, "#8f8674")
    for r, points, tone, y in ((.5, 4, gold, -.036), (.34, 8, "#f1ece0", -.03)):
        _flat(m, "tiles", _star(*spot(28, 118), r, points, .2), y, tone)
    script(m, "ISLAS DEL SOL", .48, *spot(91, 78), -.03, "slab", gold, "tiles")
    pale, dark = "#f6f0df", "#3a2f22"
    for text, p, ink in (("ISLA ROSA", (88, 33), pale), ("LA CIUDAD", (80, 152), dark), ("PARAÍSO", (98, 104), pale), ("CORAL POINT", (146, 168), dark), ("CAYO VIEJO", (154, 107), pale)):
        script(m, text, .15, *spot(*p), -.038, "plain", ink, "gloss")
    a, b = spot(147, 61)
    m.quads("cement", [[(a - .42, -.036, b - .1), (a + .4, -.036, b - .12), (a + .43, -.036, b + .1), (a - .4, -.036, b + .12)]], tint="#8f8674")


def _flat(m, stuff, line, y, tint):
    """A flat shape on a wall, facing out."""
    p, t = fill(wound(line))
    m.put(stuff, np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1), t, np.repeat([[0., -1, 0]], len(p), 0), p * 1., tint=tint)


def _swollen(line, by):
    """An outline moved outward by so many metres: each corner along the middle of its two edges' normals."""
    p = wound(np.array(line, float))
    by = max(by, -.24 * float(np.ptp(p, 0).min()))                            # the smallest have nothing to give
    a, b = p - np.roll(p, 1, 0), np.roll(p, -1, 0) - p
    n = sum(np.stack([e[:, 1], -e[:, 0]], -1) / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9) for e in (a, b))
    return p + by * n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)


def _star(x, z, r, n, deep=.45):
    t = np.arange(2 * n) * math.pi / n + math.pi / 2
    far = np.where(np.arange(2 * n) % 2, r * deep, r)
    return np.stack([x + far * np.cos(t), z + far * np.sin(t)], -1)


# water ----------------------------------------------------------------------------------------------------------

def downpipe(m, x, z0, z1, r=.05, tint="silver", stuff="steel"):
    """A pipe from a box under the gutter to a shoe over the paving, held by straps. 300 triangles for six metres."""
    box(m, stuff, (x - .14, -.22, z1 - .05), (x + .14, 0, z1 + .2), .01, 1., "f", tint=tint)
    box(m, stuff, (x - .08, -.17, z1 - .18), (x + .08, -.03, z1 - .05), .01, 1., "t", tint=tint)
    tube(m, stuff, fittings.bend([(x, -.1, z1 - .1), (x, -.1, z0 + .22), (x, -.27, z0 + .06)], .1, 3), r, 9, tint=tint)
    for z in np.arange(z0 + .7, z1 - .3, 1.7):
        box(m, stuff, (x - r - .05, -.1 - r - .004, z), (x + r + .05, -.1 + r + .004, z + .035), 0, 3., tint=tint)
        box(m, stuff, (x - .012, -.1 + r, z), (x + .012, 0, z + .035), 0, 3., "fk", tint=tint)
    wear.stain(m, "moss", x, z0 + .55, .7, .55, .7, -.012)


def rainchain(m, x, y, z0, z1, step=.34, tint="#6fa08d"):
    """Copper cups on a chain, gone green, that lead the rain down from a spout. 42 triangles a cup."""
    rod(m, "iron", (x, y, z0), (x, y, z1), .006, 4, 9., "none", tint="charcoal")
    for z in np.arange(z0 + .05, z1 - .12, step):
        lathe(m, "steel", [(.014, 0), (.06, .11), (.053, .11), (.012, .02)], x + m.rnd(-.01, .01), y + m.rnd(-.01, .01), z, seg=7, tint=tint, vary=.08)


def cistern(m, x, y, z=.05, r=.78, h=1.45, tint="#c4cdc9"):
    """A ribbed steel tank for rain on a ring of blocks, open at the top, with a tap and a line of rust where it has overflowed. 500 triangles."""
    with m.at(x, y, z):
        lathe(m, "concrete", [(r + .06, -.1), (r + .06, .14), (0, .14)], seg=20, tint="stone")
        rib = [(r + .018 * (k % 2), .14 + (h - .14) * k / 12) for k in range(13)]
        lathe(m, "steel", [*rib, (r + .03, h), (r + .03, h + .04), (r - .03, h + .04), (r - .03, h - .25)], seg=24, tint=tint)
        lathe(m, "coloured", [(r - .03, h - .22), (0, h - .22)], seg=24, tint="#31453f")
        with m.at(0, -r, .42, tip=90):
            lathe(m, "brass", [(.03, -.03), (.03, .09), (.018, .1), (.018, .16), (0, .16)], seg=8, tint="gold")
        rod(m, "gloss", (-.07, -r - .09, .49), (.07, -r - .09, .49), .01, 5, tint="red")
        with m.at(0, -r - .024):
            wear.stain(m, "rustrun", .2, h, .28, 1., .7, 0.)


def waterer(m, x, top=3.4):
    """The pump and the feed for a wall of plants, and the gardener's hoses going up. 420 triangles."""
    box(m, "concrete", (x - .55, -.66, -.3), (x + .55, -.06, .14), .015, 1., "b", tint="stone")
    rod(m, "gloss", (x - .4, -.36, .33), (x - .02, -.36, .33), .11, 12, tint="royal")
    rod(m, "steel", (x - .02, -.36, .33), (x + .08, -.36, .33), .14, 12, tint="grey")
    box(m, "steel", (x - .36, -.46, .14), (x - .06, -.26, .24), 0, 2., "b", tint="grey")
    lathe(m, "plastic", [(.17, .14), (.17, .78), (.06, .86), (.06, .94), (0, .94)], x + .32, -.36, seg=14, tint="#31689c")
    tube(m, "plastic", fittings.bend([(x + .04, -.36, .45), (x + .04, -.36, .62), (x + .04, -.1, .62), (x + .04, -.1, top), (x + .04, .04, top)], .07, 3), .024, 7, tint="black")
    tube(m, "plastic", fittings.bend([(x - .1, -.1, .2), (x - .1, -.1, top - .3), (x - .1, .04, top - .3)], .07, 3), .018, 6, tint="chalk")
    box(m, "plastic", (x - .42, -.14, 1.1), (x - .2, 0, 1.45), .012, 1.5, "f", tint="white")
    bars(m, "plastic", [(x - .38, 1.3, x - .24, 1.4)], -.144, -.14, "lrtb", tint="#2d3b33")
    bars(m, "paint", [(x - .4, 1.5, x - .16, 1.72)], -.006, 0, "lrtb", tint="#f2e27a")                     # the gardener's note
    script(m, "VIERNES", .045, x - .28, 1.61, -.008, "heavy", "#2a2a2a", fit=(.2, .05))


# other things ---------------------------------------------------------------------------------------------------

def condenser(m, x, z, drop=3.):
    """A roof cooler that wouldn't go up the stairs, so it hangs on the wall on a steel bracket, dripping. 760 triangles."""
    for s in (-.8, .8):
        rod(m, "steel", (x + s, 0, z - .05), (x + s, -1.28, z - .05), .035, 4, tint="grey")
        rod(m, "steel", (x + s, 0, z - .95), (x + s, -1.15, z - .06), .028, 4, tint="grey")
        box(m, "steel", (x + s - .09, -.02, z - 1.05), (x + s + .09, 0, z + .1), 0, 2., "f", tint="grey")
    box(m, "steel", (x - 1.06, -1.34, z - .06), (x + 1.06, -.04, z - .012), 0, 2., tint="grey")
    with m.at(x, -.68, z - .012, 180):
        rooftop.packaged(m, on=None)                                       # no rust on a roof that isn't there
        m.rnd(), m.chance(.5)                                              # the two throws it would have taken
    box(m, "duct", (x - .45, -.2, z + .35), (x + .45, 0, z + .95), .01, 1.5, "f", tint="silver")
    wear.stain(m, "rustrun", x - .78, z - 1.05, .35, drop * .6, .7, -.008)
    wear.stain(m, "drip", x + .2, z - .1, 1.1, drop, .8, -.007)


def coin(m, x, y, z=.05, r=1.15, turn=24., paint="gold", ink="#35306b"):
    """A brass coin as high as a boy, standing in the pavement to half its height as if somebody had dropped it from the roof. 620 triangles."""
    with m.at(x, y, z + r * .52, turn):
        with m.at(tip=90):
            lathe(m, "brass", [(0, -.1), (r * .86, -.1), (r * .88, -.14), (r, -.14), (r, .14), (r * .88, .14), (r * .86, .1), (0, .1)], seg=56, limit=30, tint=paint)
        t = np.arange(56) * 2 * math.pi / 56
        for a in t:                                                          # the milled edge
            rod(m, "brass", (math.cos(a) * r, -.13, math.sin(a) * r), (math.cos(a) * r, .13, math.sin(a) * r), .012, 4, 9., "none", tint=paint)
        for side in (0, 180):
            with m.at(turn=side):
                q = r * .62
                bars(m, "gloss", [(-q * .9, q * .34, q * .9, q * .64), (-q * .54, -q * .7, -q * .2, q * .34), (q * .2, -q * .7, q * .54, q * .34)], -.135, -.1, tint=ink)
                wear.stain(m, "drip", -.3, r * .8, .35, .9, .5, -.102)
    for a in np.arange(7) * .9:                                              # the setts it has pushed up
        with m.at(x + 1.0 * math.cos(a), y + .34 * math.sin(a), z - .03, turn=m.rnd(0, 90), tip=m.rnd(-9, 9)):
            box(m, "stone", (-.11, -.09, 0), (.11, .09, .07), .008, 2., "b", tint="#b9b4a8")
