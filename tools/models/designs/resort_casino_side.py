"""The casino's long sides: half buckets of sand against the wall, and between them blind arches with the four suits in gilt and neon, so that one knows from the golf course what is
done in here."""
import math

import numpy as np

from parts import fittings, lamps, planting, plants_more
from parts.steel_more import steel_door
from parts.wear import stain
from shop.outline import circle
from shop.solids import box, lathe, panel, tube

from .resort_casino_plan import BACK, CROWN, FRONT, GOLD, GROUND, SAND, TRIM, WIDE
from .resort_casino_wall import wall
from .resort_kit import along, bulbs, round_net, shell_arc

LONG = FRONT - BACK


def side(m, s):
    ends = ((WIDE, BACK), (WIDE, FRONT)) if s > 0 else ((-WIDE, FRONT), (-WIDE, BACK))
    bays = [9.75 + 5.9 * k for k in range(5)]
    with m.along(*ends):
        door = bays[2]
        wall(m, LONG, [(door - .55, GROUND, door + .55, 2.35)])
        for k, x in enumerate(bays):
            if k != 2:
                suit_bay(m, x, k if k < 2 else k - 1)
        exit_(m, door)
        for k in range(6):
            half_bucket(m, 6.8 + 5.9 * k)
        fittings.downpipe(m, 7.9, 0, GROUND, CROWN - .9, .07, .7, GOLD, plain=True), fittings.downpipe(m, LONG - 7.9, 0, GROUND, CROWN - .9, .07, .7, GOLD, plain=True)
    green(m, s)


def half_bucket(m, x):
    """Half a pail against the wall, as high as the canopy, with three teeth."""
    with m.at(x, 0, 0):
        rows = [(1.02, GROUND), (1., 1.35), (.95, 1.5), (.78, 7.5)]
        m.grid("stucco", round_net(rows[2:], 12, 180, 360), tint=SAND)
        m.grid("coral", round_net([(1.1, -.15), (1.08, 1.3)], 12, 180, 360), tint="#d9c196"), m.grid("stucco", round_net([(1.08, 1.3), (.95, 1.52)], 12, 180, 360), tint="#d9c196")
        lathe(m, "stucco", [(.78, -.14), (.92, -.06), (.96, .06), (.96, .34), (.9, .4), (0, .4)], 0, 0, 7.55, 14, limit=50, first=180, sweep=180, tint=SAND)
        for t in (-60, 0, 60):
            with m.at(0, 0, 7.94, turn=t):
                box(m, "stucco", (-.24, -.94, 0), (.24, -.6, .44), bevel=.04, hide="b", tint=SAND)
        for t in (-54, -18, 18, 54):
            a = math.radians(t - 90)
            tube(m, "stucco", [(.96 * math.cos(a), .96 * math.sin(a), 1.5), (.8 * math.cos(a), .8 * math.sin(a), 7.45)], .06, 5, "none", tint=SAND)


SUITS = ("heart", "spade", "diamond", "club")


def suit(kind, r):
    """The outline of a suit in a box 2 r high, counter-clockwise."""
    t = np.linspace(0, math.tau, 41)[:-1]
    if kind == "diamond":
        q = np.array([(0, -1), (.72, 0), (0, 1), (-.72, 0)], float)
        return [q * r]
    heart = np.stack([16 * np.sin(t) ** 3, 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t)], -1)[::-1] / 16
    heart = (heart - (0, -.12)) * (1.02, 1.)
    if kind == "heart":
        return [heart * r]
    stem = np.array([(-.42, -1.05), (.42, -1.05), (.12, -.7), (.07, -.1), (-.07, -.1), (-.12, -.7)]) * r
    if kind == "spade":
        return [(heart * (1, -1))[::-1] * r * .92 + (0, r * .12), stem]
    return [circle(.43 * r, 20, x * r, z * r) for x, z in ((0, .52), (-.46, -.18), (.46, -.18))] + [stem]


def suit_bay(m, x, k):
    """A blind arch of blue green tiles with a suit on it as high as a man."""
    from shop import letters as writing
    w, spring = 3.1, 4.9
    arc = shell_arc(x, spring, w / 2, 0, 180, 14)
    shape = np.vstack([[(x - w / 2, 2.1), (x + w / 2, 2.1)], arc])
    panel(m, "pooltiles", shape, y=-.03, cut=2., tint="#7fc4bd")
    line = np.vstack([[(x + w / 2, 2.1)], arc, [(x - w / 2, 2.1)]])
    out = np.vstack([[(x + w / 2 + .2, 2.1)], shell_arc(x, spring, w / 2 + .2, 0, 180, 14), [(x - w / 2 - .2, 2.1)]])
    lift = lambda q, y: np.stack([q[:, 0], np.full(len(q), y), q[:, 1]], -1)
    m.grid("brass", np.array([lift(line, -.12), lift(out, -.12)])[:, ::-1][::-1][::-1], tint=GOLD), m.grid("brass", np.array([lift(line, -.02), lift(line, -.12)])[:, ::-1], tint=GOLD), m.grid("brass", np.array([lift(out, -.12), lift(out, -.0)])[:, ::-1], tint=GOLD)
    box(m, "smooth", (x - w / 2 - .32, -.3, 1.92), (x + w / 2 + .32, 0, 2.1), bevel=.03, hide="f", tint=TRIM)
    loops = [[q + (x, 4.35) for q in suit(SUITS[k], 1.12)]]
    red = k % 2 == 0
    writing.raised(m, "gloss", loops, .1, -.06, tint="#c3202e" if red else "#1d2230", edge=GOLD, soft=0)
    lamps.gas(m, [q for q in loops[0][:1 if k != 3 else 3]], "pink" if red else "aqua", -.2, .022, True, lights=False)
    points = along(out * (1, 1) + 0, .42)
    bulbs(m, lift(points - (points - (x, 4.2)) * .03, -.125), (0, -1, 0), .05, ("#ffe6ad", "#ffb44a"))
    stain(m, "drip", x - .8, 1.92, 1.2, 1., .5, -.01), stain(m, "drip", x + 1., 1.92, .8, 1.3, .4, -.01)


def exit_(m, x):
    """The way out for a fire, which has been used for everything else."""
    with m.at(x, 0, GROUND):
        steel_door(m, 0, 0, 1.1, 2.2, y=.1, tint="#8a2430")
        box(m, "smooth", (-.75, -.06, 2.203), (.75, .1, 2.36), bevel=.02, tint=TRIM)
        lamps.bulkhead(m, 0, 0, 2.8, .13, GOLD, plain=True, lights=False)
    fittings.meter(m, x + 1.3, 0, 1.6)


def green(m, s):
    """A narrow bed along the foot of the wall, royal palms in it, and a tap that drips."""
    with m.at(0, 0, GROUND):
        for y0, y1 in ((-18.6, -6.2), (-.9, 11.2)):
            a, b = sorted((s * (WIDE + .15), s * (WIDE + 1.9)))
            outline = [(a, y0), (b, y0), (b, y1), (a, y1)]
            planting.thicket(m, outline, "show" if s > 0 else "shade", .5, back=(3,) if s > 0 else (1,), dense=.5, standing=.2, rim="stone", plain=True)
        for k, y in enumerate((-15.2, -9.3, 2.5, 8.4)):
            plants_more.royal(m, 7.4 + .5 * (k % 3), x=s * (WIDE + 1.25), y=y + .05, turn=50 * k, plain=True, leaves=11, long=2.1)
