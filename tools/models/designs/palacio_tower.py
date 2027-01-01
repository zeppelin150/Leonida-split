"""The two towers of the Palacio del Sol: five blocks each, stepping down to both sides, with round turrets on their corners, domes on those, and the bridge between them."""
import math

import numpy as np

from parts.mouldings import blocks
from parts.wear import band
from shop.outline import fill
from shop.solids import lathe

from .palacio_ground import awning, front
from .palacio_house import deck, pier, plain
from .palacio_kit import CORAL, GOLD, TURQUOISE, WHITE, arched, belt, parapet, stamp, strip
from .palacio_sea import dome, scallop, seahorse, sun

FOOT, HIGH = 5., 2.95
ROSE, BLUSH = "#eeb5a2", "#f4d0c1"
# each block: from x to x, its floors, half its depth, its paint, and its front: rooms from the inside outwards, then how many of its top floors are arches
BLOCKS = [(10, 32, 20, 12.5, ROSE, ("flat/glass", "bow/bars", "bow/bars", "bow/bars", "flat/glass"), 2),
          (32, 50, 16, 11.1, BLUSH, ("flat/glass", "flat/solid", "flat/solid", "flat/glass"), 1),
          (50, 66, 11, 10., ROSE, ("bow/solid", "flat/glass", "flat/glass", "bow/solid"), 1),
          (66, 81, 7, 9., BLUSH, ("flat/glass", "bow/bars", "bow/bars", "flat/glass"), 1),
          (81, 94, 4, 8., ROSE, ("flat/solid", "flat/solid", "flat/solid"), 1)]
TOP = [FOOT + b[2] * HIGH for b in BLOCKS]
GAP, SPRING, CROWN, SUITE, ROOF = 9., 41., 47., 47.4, 58.4          # the bridge: half its depth, where its arch begins and ends, where its rooms do


def tower(m, rooms, s):
    """One half of the house, s the side it stands on."""
    for k, (x0, x1, floors, y, paint, row, arches) in enumerate(BLOCKS):
        low = BLOCKS[k + 1][2] if k + 1 < len(BLOCKS) else 0
        _front(m, rooms, s, k), _back(m, rooms, s, k), _end(m, rooms, s, k, low)
        a, b = sorted((s * x0, s * x1))
        deck(m, a, -y, b, y, TOP[k] + .01, tint="#ead9c4")
        parapet(m, [(b, y), (a, y), (a, -y), (b, -y)], TOP[k], 1.0, paint=paint)
        for p, q in (((b + .02, y), (a - .02, y)), ((a - .02, -y), (b + .02, -y))):
            belt(m, [p, q], TOP[k] - .4, .4, .35, "shelf")
            with m.along(p, q):                                  # a line of light under the eaves, so that the steps of the house can be read after dark
                strip(m, "led", [(.1, -.05), (abs(q[0] - p[0]) - .1, -.05)], TOP[k] - .5, TOP[k] - .43, "#ffdca8")
        turret(m, s * (x1 - .9), y - .9, TOP[k] - (floors - low) * HIGH * (k < 4) - 2 * HIGH * (k == 4), TOP[k], paint, 2.9 - .13 * k, s)
    _inner(m, rooms, s), _crown(m, s)


def _rows(k):
    _, _, floors, _, _, row, arches = BLOCKS[k]
    return [list(row)] * (floors - arches) + [["arch"] * len(row)] * arches


def _glazed(row):
    return [r.replace("bow/bars", "bow/glass") for r in row]


def _front(m, rooms, s, k):
    x0, x1, floors, y, paint, row, _ = BLOCKS[k]
    n, long = len(row), x1 - x0
    with m.along((max(s * x0, s * x1), y), (min(s * x0, s * x1), y)):
        rows = [_glazed(row) if f > 3 else row for f, row in enumerate(_rows(k))]       # bars only where one can see them
        rooms.draw(m, [r[::-s] for r in rows], long / n, HIGH, paint, 0, FOOT, .9)
        for c in {0: (1, n - 1), 3: (1, n - 1), 1: (0, n)}.get(k, ()):
            pier(m, min(max(long / n * c, .41), long - .41), FOOT, TOP[k] - (.5 if k else 2.2 * HIGH), 1.55 if k == 1 else 1.95, .7, "#e59d88" if k else WHITE)
        for f in range(4, floors - 1, 5):
            belt(m, [(-.02, 0), (long + .02, 0)], FOOT + f * HIGH - .17, .2, .12, "string")


def _back(m, rooms, s, k):
    """Behind it is plainer: balconies with white walls, and where the lifts run a strip of windows between two ribs."""
    x0, x1, floors, y, paint, row, _ = BLOCKS[k]
    n, long = len(row), x1 - x0
    plan = [["window" if c == (1 if k % 2 else n - 2) else "flat/solid" for c in range(n)]] * floors
    with m.along((min(s * x0, s * x1), -y), (max(s * x0, s * x1), -y)):
        rooms.draw(m, [r[::s] for r in plan], long / n, HIGH, paint, 0, FOOT, .45)
        c = plan[0][::s].index("window")
        for x in (c, c + 1):
            pier(m, max(.3, x * long / n), FOOT, TOP[k] + 1.3, 1.5, .5, WHITE if k % 2 == 0 else ROSE, k == 0)


def _end(m, rooms, s, k, low):
    """Its outer side, as much of it as stands over the next block."""
    _, x1, floors, y, paint, _, _ = BLOCKS[k]
    n, z = 5, FOOT + low * HIGH
    with m.along((s * x1, -s * y), (s * x1, s * y)):
        rooms.draw(m, [["window", "window", "french", "window", "window"]] * (floors - low), 2 * y / n, HIGH, paint, 0, z, 0)
        band(m, "streaks", 0, 2 * y, TOP[k], 2., .2, holes=[(2 * y / n * (c + .5) - 1.4, z, 2 * y / n * (c + .5) + 1.4, TOP[k]) for c in range(n)])
        _side_door(m, 2 * y, paint) if k == 4 else None
    if k < 4:                                                    # where it stands out before the next block and behind it
        ny = BLOCKS[k + 1][3]
        for a, b in ((-y, -ny), (ny, y)):
            with m.along(*(((s * x1, a), (s * x1, b)) if s > 0 else ((s * x1, b), (s * x1, a)))):
                plain(m, b - a, -.8, z, paint, 6.)


def _side_door(m, long, paint):
    """The foot of the last block: the spa's own door between two windows, for those who don't want to be seen in the lobby."""
    front(m, long, FOOT, [(2.9, 2.8, 3.1, "living", False), (long / 2, 3.2, 3.2, "living", True), (long - 2.9, 2.8, 3.1, "suite", False)], paint)
    awning(m, long / 2, 4.0, 3.6, 1.5, paints=(TURQUOISE, WHITE)), belt(m, [(-.02, 0), (long + .02, 0)], FOOT - .42, .32, .25, "shelf")
    blocks(m, "smooth", [(long / 2 - 1.9, -1.1, -.6)], [(long / 2 + 1.9, 0, .1)], "klrt", "#efe2cc")


def _inner(m, rooms, s):
    """The side that looks at the other tower across the gap, but for where the bridge goes in."""
    y, paint = BLOCKS[0][3], ROSE
    n, w = 5, 2 * y / 5
    with m.along((s * 10, s * y), (s * 10, -s * y)):
        for f0, f1 in ((3, 12), (18, 20)):
            rooms.draw(m, [["window", "window", "french", "window", "window"]] * (f1 - f0), w, HIGH, paint, 0, FOOT + f0 * HIGH, 0)
        plain(m, 2 * y, FOOT, FOOT + 3 * HIGH, paint), plain(m, 2 * y, FOOT + 12 * HIGH, FOOT + 18 * HIGH, paint, 5.)
        pier(m, y - s * (y - .41), FOOT, TOP[0] - .5, .4, .7, WHITE, False)


def turret(m, x, y, z0, z1, paint, r, s, n=10):
    """A round tower on a corner, from a corbel like a shell up to its dome: every second side of it has a window."""
    a = np.radians(np.linspace(-100, 200, n + 1)) if s > 0 else np.radians(np.linspace(-20, 280, n + 1))
    at, step, floors = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)]), 2 * r * math.sin(math.radians(15)), round((z1 - z0) / HIGH)
    k = arched(step, HIGH, .46, 1.45, door=False, fan="plain", n=7)
    for j, (p, q) in enumerate(zip(at, at[1:])):
        with m.along(p, q, z0):
            high = (z1 - z0) / max(floors, 1)
            if j % 2:
                stamp(m, k, [(step / 2, 0, high * f) for f in range(floors)], paint, open_=.2)
            else:
                plain(m, step, 0, z1 - z0, paint, 6.)
    lathe(m, "smooth", [(.1, z0 - 3.4), (.5, z0 - 3.2), (.45, z0 - 2.8), (r * .55, z0 - 1.5), (r * .6, z0 - 1.3), (r * .95, z0 - .25), (r * 1.06, z0 - .15), (r * 1.06, z0 + .06), (r * .98, z0 + .1)], x, y, 0, 15, limit=45, tint=WHITE)
    lathe(m, "stucco", [(r * .93, z1 - .01), (r * 1.01, z1), (r * 1.01, z1 + 1.25)], x, y, 0, 20, limit=45, tint=paint)
    for b in np.radians(np.arange(0, 360, 72)):                  # shells under its eaves
        with m.at(x, y, z1 + .15, turn=math.degrees(b) + 90), m.at(0, -r, 0):
            scallop(m, r=.62, out=.2, ribs=5, rows=2, tint=GOLD, stuff="brass", back="flat")          # the wall bends away behind them
    dome(m, x, y, z1 + 1.2, r * 1.02, r * 1.2, tip=1.9, seg=16, ribs=8, drum=.5, rows=6)


def _crown(m, s):
    """On the highest block a round pavilion with arches under a great dome, a shell on its front as wide as three rooms, and a sea horse that looks at the sun."""
    x, y, z, r, n = s * 21., -.8, TOP[0], 6.6, 12
    a = np.linspace(0, 2 * math.pi, n + 1)
    at, step = np.column_stack([x + r * np.cos(a), y + r * np.sin(a)]), 2 * r * math.sin(math.pi / n)
    k = arched(step, 5., 1.15, 2.9, door=False)
    for p, q in zip(at, at[1:]):
        with m.along(p, q, z):
            stamp(m, k, [(step / 2, 0, 0)], BLUSH, open_=0)
            blocks(m, "smooth", [(-.22, -.16, 0), (-.3, -.24, 4.3)], [(.22, .1, 4.3), (.3, .1, 4.6)], "klrtb", WHITE)
    dome(m, x, y, z + 5., r * 1.03, 7.2, tip=4.4, seg=32, ribs=16, drum=.9, rows=9)
    with m.along((x + 5, BLOCKS[0][3]), (x - 5, BLOCKS[0][3]), z + 1.0):
        blocks(m, "stucco", [(0, 0, 0)], [(10, .9, 1.2)], "klrft", ROSE)
        scallop(m, 5, 1.2, 4.1, .15, .24, 15, WHITE, GOLD, rows=7, back=True)
        scallop(m, 1.1, 1.2, 1.5, .2, .24, 9, WHITE, GOLD, rows=4, back=True), scallop(m, 8.9, 1.2, 1.5, .2, .24, 9, WHITE, GOLD, rows=4, back=True)
    with m.at(s * 12.9, 9.6, z):
        blocks(m, "stucco", [(-1.3, -1.3, 0)], [(1.3, 1.3, 2.1)], "klrf", ROSE), blocks(m, "smooth", [(-1.5, -1.5, 2.1)], [(1.5, 1.5, 2.45)], "klrftb", WHITE)
        seahorse(m, z=2.4, high=8.2, turn=180 if s > 0 else 0, seg=12)


def bridge(m, rooms):
    """Forty metres up the towers join hands: a wide arch, two storeys of tall windows over it where the dearest rooms are, and on its roof the sun that comes up out of shells."""
    t = np.linspace(math.pi, 0, 17)
    arc = np.column_stack([10 + 10 * np.cos(t), SPRING + (CROWN - SPRING) * np.sin(t) ** .9])
    p, tri = fill([*arc, (20, SUITE), (0, SUITE)])
    up = lambda q, y: np.column_stack([q[:, 0], np.full(len(q), float(y)), q[:, 1]])
    k, normal = arched(4., 5.5, 1.35, 3.2, .6), lambda q: np.repeat([(0, -1., 0)], len(q), 0)
    low = arc - (0, .75)
    for turn in (1, -1):
        with m.along((turn * 10, turn * GAP), (-turn * 10, turn * GAP)):
            m.put("stucco", up(p, 0), tri, normal(p), tint=BLUSH)
            m.grid("smooth", np.stack([up(low, -.22), up(arc + (0, .25), -.22)]), np.broadcast_to((0, -1., 0), (2, 17, 3)), tint=WHITE)
            m.grid("smooth", np.stack([up(arc + (0, .25), -.22), up(arc + (0, .25), 0)]), tint=WHITE)
            m.grid("led", np.stack([up(low + (0, .14), -.235), up(low + (0, .24), -.235)]), np.broadcast_to((0, -1., 0), (2, 17, 3)), tint="#ffdca8")
            stamp(m, k, [(4 * c + 2, 0, SUITE + 5.5 * f) for f in (0, 1) for c in range(5)], BLUSH, open_=.3)
            for c in range(1, 5):
                pier(m, 4 * c, SUITE, ROOF - .7, .35, .55, WHITE)
            belt(m, [(0, 0), (20, 0)], SUITE - .2, .5, .3, "shelf"), belt(m, [(0, 0), (20, 0)], ROOF - .7, .7, .6, "cornice")
            belt(m, [(0, 0), (20, 0)], SUITE + 5.3, .25, .12, "string")
    world = lambda q, y: np.column_stack([q[:, 0] - 10, np.full(len(q), float(y)), q[:, 1]])
    for y0, y1 in zip(np.linspace(-GAP - .22, GAP + .22, 5), np.linspace(-GAP - .22, GAP + .22, 5)[1:]):          # out to the white bands
        m.grid("stucco", np.stack([world(low, y1), world(low, y0)]), tint="#f0dccb")
    deck(m, -10, -GAP, 10, GAP, ROOF + .01), parapet(m, [(10, GAP), (-10, GAP)], ROOF, 1.1, paint=BLUSH, closed=False), parapet(m, [(-10, -GAP), (10, -GAP)], ROOF, 1.1, paint=BLUSH, closed=False)
    _sunrise(m)


def _sunrise(m):
    z = ROOF
    blocks(m, "stucco", [(-7, -2.4, z), (-4.4, -1.9, z + 3.2)], [(7, 2.4, z + 3.2), (4.4, 1.9, z + 4.6)], "klrft", ROSE)
    belt(m, [(7, 2.4), (-7, 2.4), (-7, -2.4), (7, -2.4)], z + 2.8, .4, .35, "cornice", closed=True)
    for turn in (0, 180):
        with m.at(0, 0, z, turn=turn):
            scallop(m, 0, 4.4, 5.0, -2.1, .22, 17, WHITE, GOLD, rows=7, back="flat")
            for s in (-1, 1):
                with m.at(s * 4.9, -2.2, 3.2, lean=0):
                    scallop(m, 0, 0, 3.3, 0, .24, 13, BLUSH, GOLD, rows=5, back="flat")
                with m.at(s * 2.5, -3.0, 3.2):
                    scallop(m, 0, 0, 1.9, 0, .26, 9, WHITE, GOLD, rows=4, back="flat")
    for s in (-1, 1):                                            # what holds the disc up
        blocks(m, "steel", [(s * 1.6 - .12, -.14, z + 4.6)], [(s * 1.6 + .12, .14, z + 8.6)], "klrf", "#b9b2a2")
    sun(m, 0, 0, z + 13.2, 5.4, 18, 10.2)
    for s in (-1, 1):                                            # floodlights behind the breast walls: the shells and the gold are lit all night
        blocks(m, "steel", [(-.45, s * 7.6 - .2, z), (-.5, s * 7.6 - .3, z + .25)], [(.45, s * 7.6 + .2, z + .25), (.5, s * 7.6 + .3, z + .6)], "klrftb", "#8e918c")
        blocks(m, "lamp", [(-.42, s * 7.25 - .06, z + .3)], [(.42, s * 7.25 + .06, z + .56)], "klrftb", "#ffd9a0")


__all__ = ["BLOCKS", "TOP", "FOOT", "HIGH", "ROSE", "BLUSH", "CORAL", "TURQUOISE", "tower", "bridge", "ROOF"]
