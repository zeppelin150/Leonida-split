"""What crowns the Instituto: a cornice that runs level from the corners, swings up over the two columns and rolls itself in on either side of a painted coat of
arms; behind it a breast wall with pedestals, two urns with their lids on, and a small gable with a lamp like a glass tulip on its very top.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import fountains, gardens, mouldings
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import shapes
from shop.solids import box, floor, lathe, panel, plate, rod, sweep

from .lm_duval_bits import OUT, sheet
from .lm_duval_inst import CHALK, CREAM, GILT, HALF, RED, SIDE, face
from .lm_duval_inst_upper import BREAK, CROWN, FOOT, PAIR
from .lm_duval_strand import garland

PARAPET, PEAK = 11.62, 12.74                                        # top of the breast wall, top of the gable
RISE, EYE, ROLL = .64, .66, .31                                     # how high the cornice swings, where its rolls are, how thick they are


def crown(m):
    """From the foot of the cornice to the lamp."""
    for s in (1, -1):
        with m.at(mirror=s < 0):
            cornice(m)
            roll(m)
            ramp(m)
            pedestals(m)
            parapet(m)
    frieze(m)
    gable(m)
    arms(m)
    lamp(m)
    growth(m)


def wave(u):
    """How high the cornice's foot is, u from the middle."""
    t = np.clip((1.95 - np.abs(u)) / (1.95 - EYE - .1), 0, 1)
    return FOOT + RISE * t * t * (3 - 2 * t)


def under(u):
    """The line of the wall's head below it: two arches that meet in a point over the name."""
    u = np.abs(u)
    t = np.clip((1.95 - u) / 1.2, 0, 1)
    return np.where(u > .75, 10.12 + .58 * t * t * (3 - 2 * t), 10.7 - .24 * np.clip(1 - u / .75, 0, 1) ** 1.7)


def cornice(m):
    """The right half, walked from the roll in the middle out to the corner and round it."""
    line, edge = mouldings.trace("cornice", .5, CROWN - FOOT), [(.44, .49), (.525, .49), (.525, .545), (.3, .57)]
    u = np.linspace(EYE + .1, 1.95, 9)
    rise = [(x, BREAK, z) for x, z in zip(u, wave(u))]
    flat = [(1.95, BREAK, FOOT), (2.85, BREAK, FOOT), (2.85, 0, FOOT), (HALF, 0, FOOT), (HALF, SIDE, FOOT)]
    for path, smooth in ((rise, True), (flat, False)):
        sweep(m, "smooth", line, path, smooth=smooth, limit=50 if smooth else 40, ring_closed=False, cut=1.1, tint=CHALK)
        sweep(m, "gloss", edge, path, smooth=smooth, limit=50 if smooth else 40, ring_closed=False, cut=1.4, tint=RED)
    sweep(m, "smooth", [(.31, .566), (-.12, .6)], flat, ring_closed=False, cut=1.6, tint="#ead6bc")
    floor(m, "smooth", [(1.9, BREAK), (2.85, BREAK), (2.85, 0), (1.9, 0)], FOOT + .002, flip=True, tint=CHALK)
    with m.along((HALF, SIDE), (HALF - 1, SIDE)):
        ends = [np.array([(-x, z + FOOT) for x, z in shape])[::-1] for shape in ([*line[:-2], (.31, .566), (0, .59)], edge)]
        writing.flat(m, "smooth", [(CHALK, [[ends[0]]]), (RED, [[ends[1]]])])
    lid = np.array([[(x, y, wave(x) + CROWN - FOOT - .003) for x in np.append(u, 2.85)] for y in (BREAK - .06, .1)])
    m.grid("smooth", lid, tint="#ead6bc")
    weeps(m)


def weeps(m):
    """What the rain leaves on the cornice, on the one upright face that the moulding has."""
    flat, out = FOOT + .395, .37                                       # its top, and how far it stands out
    band(m, "streaks", 2.85 + out, HALF + out, flat, .097, .9, y=-out), band(m, "streaks", 1.95, 2.85 + out, flat, .097, .9, y=BREAK - out)
    for x in (3.9, 4.8, 5.6, 6.5, 7.4):
        stain(m, "drip", x + m.rnd(-.3, .3), flat, m.rnd(.3, .7), .097, .8, -out - .002)


def roll(m):
    """The end of the swing: the whole cornice rolled up like a mat, its spiral to the street."""
    z = wave(EYE + .1) + CROWN - FOOT - ROLL
    with m.at(EYE, -.05, float(z), tip=90):
        lathe(m, "smooth", [(ROLL, 0), (ROLL, .95), (ROLL - .035, .97), (ROLL - .035, .95), (0, .95)], seg=18, limit=60, tint=CHALK)
    t = np.linspace(0, 1, 23)
    a, r = np.radians(95 - 800 * t), (ROLL - .03) * (1 - .86 * t)
    sweep(m, "smooth", [(.026, 0), (.02, .03), (-.02, .03), (-.026, 0)], [(EYE + r_ * np.cos(a_), -1.0, float(z) + r_ * np.sin(a_)) for a_, r_ in zip(a, r)], up=OUT, smooth=True, limit=80, ring_closed=False, tint=CHALK)
    with m.at(EYE, -1.0, float(z), tip=90):
        lathe(m, "smooth", [(.055, 0), (.05, .035), (0, .05)], seg=8, limit=60, tint=CHALK)
    stain(m, "drip", EYE, float(z) + .04, .34, ROLL * .85, .6, -1.)


def ramp(m):
    """Near the corner the cornice lifts its edge once more into a small scroll."""
    t = np.linspace(0, 1, 7)
    top = np.stack([6.05 + .9 * t, CROWN + .01 + .3 * t ** 2.2], -1)
    plate(m, "smooth", np.concatenate([[(6.05, CROWN - .03), (6.95, CROWN - .03)], top[::-1]]), .42, y=-.5, back=True, tint=CHALK)
    sweep(m, "gloss", [(-.44, 0), (.03, 0), (.03, .035), (-.44, .035)], [(x, -.5, z) for x, z in top], tint=RED)
    with m.at(7.0, -.06, CROWN + .14, tip=90):
        lathe(m, "smooth", [(.18, 0), (.18, .48), (.15, .5), (.15, .48), (.1, .48), (.1, .5), (.05, .5), (.05, .48), (0, .48)], seg=12, limit=60, tint=CHALK)


def frieze(m):
    """The wall over the name, standing forward to meet the blocks over the columns, with its double arch below."""
    u = np.linspace(-1.95, 1.95, 29)
    low = np.stack([u, under(u)], -1)
    high = np.stack([u, np.where(np.abs(u) > EYE + .1, wave(u) + .03, FOOT + RISE)], -1)
    plate(m, "stucco", np.concatenate([low, high[::-1]]), -BREAK, y=BREAK, back=False, limit=50, tint=CREAM)
    sweep(m, "smooth", mouldings.trace("string", .07, .1), [(x, BREAK, z) for x, z in low], smooth=False, limit=40, ring_closed=False, tint=CHALK)
    stain(m, "drip", -1.2, 10.9, .7, .4, .6, BREAK - .004), stain(m, "drip", 1.3, 10.9, .7, .4, .5, BREAK - .004)


# the breast wall and what stands on it -----------------------------------------------------------------------------------------

def parapet(m):
    """A plain breast wall set back a hand from the face, with a red tiled coping, on the front and round the side; and its inner face."""
    a, x, y = 1.2, HALF - .08, .08
    path = [(a, y), (x, y), (x, SIDE)]
    for p, q in zip(path, path[1:]):
        with m.along(p, q):
            long = float(np.hypot(q[0] - p[0], q[1] - p[1]))
            panel(m, "stucco", [(0, CROWN - .05), (long, CROWN - .05), (long, PARAPET), (0, PARAPET)], cut=.9, tint=CREAM)
            panel(m, "stucco", [(0, CROWN - .6), (long, CROWN - .6), (long, PARAPET), (0, PARAPET)], y=.24, flip=True, cut=1.2, tint="#eed1ad")
            band(m, "streaks", 0, long, PARAPET, .6, .5)
    sweep(m, "smooth", mouldings.trace("string", .06, .12), [(u, v, PARAPET - .16) for u, v in path], caps="all", cut=1.4, tint=CHALK)
    sweep(m, "gloss", [(-.3, 0), (.07, 0), (.07, .045), (-.11, .08), (-.3, .045)], [(u, v, PARAPET) for u, v in path], cut=1.4, tint=RED)


def pedestals(m):
    """Two steps and a red cap, twice: one with an urn on it over the column, one bare at the corner."""
    for x0, x1, y0, y1, urn in ((PAIR - .5, PAIR + .5, -.16, .5, True), (6.95, HALF + .02, -.02, 1.02, False)):
        for by, z0, z1 in ((0., CROWN - .05, 11.5), (.11, 11.5, 11.98)):
            box(m, "stucco", (x0 + by, y0 + by, z0), (x1 - by, y1 - by, z1), bevel=.014, hide="b", cut=.9, tint=CREAM)
            path = [(x0 + by, y1 - by), (x0 + by, y0 + by), (x1 - by, y0 + by), (x1 - by, y1 - by)]
            sweep(m, "smooth", mouldings.trace("string", .06, .1), [(u, v, z1 - .1) for u, v in path], closed=True, ring_closed=False, tint=CHALK)
        q = [(x0 + .02, y0 + .02, 12.03), (x1 - .02, y0 + .02, 12.03), (x1 - .02, y1 - .02, 12.03), (x0 + .02, y1 - .02, 12.03)]
        sheet(m, "gloss", q, .055, RED)
        if urn:
            fountains.urn(m, (x0 + x1) / 2, (y0 + y1) / 2, 12.03, .98, "lidded", stuff="smooth", tint=CHALK, band_="egg")


def gable(m):
    """A small gable with a stepped and swinging top, its edge tiled in red, a moulding run inside it."""
    half = np.array([(1.3, CROWN - .6), (1.3, 11.98), (1.24, 12.05), (1.1, 12.06), (1.0, 12.12), (.93, 12.24), (.85, 12.38), (.74, 12.46), (.6, 12.47), (.5, 12.53), (.28, 12.68), (0, PEAK)])
    line = np.concatenate([half, (half * (-1, 1))[::-1][1:]])
    face(m, line, y=-.003, cut=.6)
    with m.at(0, .26, 0, turn=180):
        face(m, line, cut=.8, tint="#eed1ad")
    m.grid("stucco", np.array([[(x, y, z) for x, z in line] for y in (-.003, .26)]), tint=CREAM)
    sweep(m, "gloss", [(-.02, -.3), (.045, -.3), (.045, .07), (-.02, .07)], [(x, 0, z) for x, z in line], up=OUT, tint=RED)
    inner = np.concatenate([half[1:] * (.86, 1) - (0, .13), ((half[1:] * (.86, 1) - (0, .13)) * (-1, 1))[::-1][1:]])
    sweep(m, "smooth", [(.03, 0), (.03, .03), (0, .05), (-.04, .03), (-.04, 0)], [(x, 0, z) for x, z in inner], up=OUT, ring_closed=False, tint=CHALK)
    stain(m, "drip", -.5, 12.3, .5, .6, .6), stain(m, "drip", .7, 12.2, .5, .6, .6)


def arms(m):
    """The painted arms: a sun over the sea and a sail, a gold book on red, a palm on a green hill; a shell for a crest and a leafy branch on each side."""
    half = np.array([(0, 0), (.17, .09), (.3, .23), (.38, .4), (.42, .58), (.42, 1.1), (.3, 1.07), (.14, 1.09), (0, 1.13)])
    line, y, z = np.concatenate([half, (half * (-1, 1))[::-1][1:-1]]), -.66, 10.74
    with m.at(0, y, z, tip=4):
        plate(m, "gloss", line * (1.1, 1.08) - (0, .04), .16, y=.0, tint=GILT)
        box(m, "iron", (-.05, .1, .6), (.05, .7, .68), bevel=0, tint="#3a3430")
        quarter = np.array([(.02, .0), (.17, .09), (.3, .23), (.38, .4), (.42, .58), (.02, .58)])
        put = lambda orders, w, h, x, v: [(paint, [[q * (w, h) + (x, v) for q in letter] for letter in some]) for paint, some in shapes(orders)]
        sea = put("#8cc4dc/! 0 0 100 0 100 100 0 100; #f2c34a/* 50 42 14 40 24 0; #e9862f/o 50 42 20 14; #2b6a94/! 0 0 100 0 100 42 0 42; white/! 22 30 34 30 34 80; white/! 36 30 46 30 36 70; #6b3a24/! 18 24 50 24 46 16 22 16; #dfeef0/! 56 20 82 20 82 23 56 23; #dfeef0/! 62 10 92 10 92 13 62 13", .8, .44, 0, .62)
        palm = put("#6fae57 0 0 0 0 60 0 100 30 100 46 60 50 30 40 0 46 0 46; #8a6238/! 46 34 52 34 50 78 47 78; #2f6b3c/* 48 80 9 26 6 .3", .34, .5, .2, .09)
        book = put("#e2b547/! 8 40 46 32 46 74 8 80; #f2d27c/! 54 32 92 40 92 80 54 74; #7d4a1e/! 46 30 54 30 54 74 46 74", .34, .5, -.2, .12)
        writing.flat(m, "gloss", [("#f1ead2", [[line]]), ("#a9d2df", [[quarter]]), ("#8f2f2c", [[quarter[::-1] * (-1, 1)]])] + sea + palm + book, -.004)
    mouldings.carved(m, "shell", 0, z + 1.3, .36, .34, y + .02, .06, tint=GILT)
    rod(m, "iron", (0, y + .1, z + 1.3), (0, .05, z + 1.3), .02, 5, tint="#3a3430")
    for s in (-1, 1):
        t = np.linspace(0, 1, 7)
        branch = np.stack([s * (.47 + .17 * np.sin(t * 2.6)), z + .9 + .55 * t], -1)
        garland(m, branch, y + .04, .17, .1, "#3f7a45", "#b3262b")


def lamp(m):
    """A glass tulip on a black stem, the highest thing on the street that is not a palm."""
    y = .12
    lathe(m, "iron", [(.11, 0), (.11, .03), (.05, .06), (.03, .1), (.026, .3), (.05, .33), (.05, .36)], 0, y, PEAK, 8, tint="#232325")
    lathe(m, "lamp", [(.02, .36), (.045, .42), (.045, .5), (0, .55)], 0, y, PEAK, 7, tint="#fff0cc")
    lathe(m, "glass", [(.045, .35), (.1, .42), (.12, .52), (.105, .62), (.135, .68)], 0, y, PEAK, 10, limit=60, tint=(.86, .9, .9), fade=.35)
    lathe(m, "gloss", [(.131, .682), (.135, .675), (.14, .682), (.135, .69), (.131, .682)], 0, y, PEAK, 8, tint="#dfe4e2")


def growth(m):
    """Seeds the birds leave: a weed on the cornice, another behind a pedestal."""
    for x, y, w in ((-5.35, -.3, .5), (3.25, -.2, .35)):
        with m.at(x, y, CROWN):
            gardens.weeds(m, w, .8, plain=True)
