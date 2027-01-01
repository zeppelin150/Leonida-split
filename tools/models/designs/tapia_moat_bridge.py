"""The bridge over Hacienda Tapia's moat: three vaults of stone, sharp piers against the tide, a carriage road, and four lanterns on gate piers."""
import numpy as np

from parts import docks, lamps, mouldings, stone, wear
from parts.doors import Arch
from shop.colour import tint as paint
from shop.solids import box, panel, tube

from .hacienda_plan import IRON, PALE, PLASTER
from .tapia_moat_wall import DEEP, SUNK, WALL, WATER

X0, X1, HALF, SPRING, PIER, ROAD = 62., 82., 3.6, -3.68, .6, .1
BAY = (X1 - X0) / 3
PIERS = (X0 + BAY, X1 - BAY)
ARCH = Arch(BAY - PIER, 3.07, 0., "ashlar", WALL, 2 * HALF, steps=18)


def bridge(m):
    with docks.weedy(m, WATER, .75):
        vaults(m)
        for side in ((X0, -HALF), (X1, -HALF)), ((X1, HALF), (X0, HALF)):
            with m.along(*side):
                face(m)
    road(m)
    apron(m)
    for a, b in (((X0 - .9, -HALF), (X1 + .9, -HALF)), ((X1 + .9, HALF), (X0 - .9, HALF))):
        with m.along(a, b):
            parapet(m, X1 - X0 + 1.8)
    for y in (-3.4, 3.4):                                                     # the other two lanterns hang on the gatehouse, which stands where their piers would be
        lantern_pier(m, X1 + 1.4, y, 0, .96, 2.2)


def drowned(pile, first):
    """Gives everything laid down since first the colour of stone that is always under water, as far up as it is."""
    for p, c in zip(pile.p[first:], pile.c[first:]):
        c[p[:, 2] < WATER - .45, :3] *= paint(SUNK) / paint(WALL)


def vaults(m):
    """The undersides, and the sides of the piers below them."""
    curve, long = ARCH.line(), np.pi * ARCH.w / 2
    for k in range(3):
        mid, half = X0 + BAY * (k + .5), ARCH.w / 2
        ys = np.linspace(-HALF, HALF, 4)
        net = [[(mid + x, y, SPRING + z) for x, z in curve] for y in ys]
        m.grid("ashlar", net, None, [[(y, s) for s in np.linspace(0, long, len(curve))] for y in ys], tint=WALL)
        drowned(m.piles["ashlar"], -1)
        for x, way in ((mid - half, 1), (mid + half, -1)):
            m.quads("ashlar", [[(x, -HALF, DEEP), (x, HALF, DEEP), (x, HALF, SPRING), (x, -HALF, SPRING)][::way]], tint=SUNK)


def face(m):
    """One side of it, in its own frame: the wall over the arches, their stones, the cutwaters."""
    high, curve = -.02, ARCH.line()[::-1]
    u = np.concatenate([[0], *([curve[:, 0] + (k + .5) * BAY] for k in range(3)), [[3 * BAY]]], axis=None)
    w = SPRING + np.concatenate([[0], *([curve[:, 1]] for k in range(3)), [0]], axis=None)
    rows = np.array([0, .35, .7, 1])[:, None]
    net = np.stack([np.broadcast_to(u, (4, len(u))), np.zeros((4, len(u))), w * (1 - rows) + high * rows], -1)
    m.grid("ashlar", net, np.broadcast_to((0., -1, 0), net.shape), net[..., [0, 2]], tint=WALL)
    drowned(m.piles["ashlar"], -1)
    first = len(m.piles["stone"].p) if "stone" in m.piles else 0
    wear.band(m, "streaks", 0, 3 * BAY, high, 1.3, .7)
    for k in range(3):
        with m.at((k + .5) * BAY, 0, SPRING):
            stone.archring(.5, .07, "mask" if k == 1 else "plain", jambs=False, imposts=False, tint=PALE)(m, ARCH)
    drowned(m.piles["stone"], first)
    for x in (.15, 3 * BAY - .15):
        panel(m, "ashlar", [(x - .15, DEEP), (x + .15, DEEP), (x + .15, SPRING), (x - .15, SPRING)], tint=SUNK)
    for k in (1, 2):
        cutwater(m, k * BAY)


def cutwater(m, x, half=.62, out=1.05, head=-1.25):
    """A pier sharpened like a bow, with a stepped cap that leans back to the wall, and a flat strip from there to the parapet."""
    with m.at(x, 0, 0):
        line = [(-half, 0), (-half, -.2), (0, -out), (half, -.2), (half, 0)]
        for a, b in zip(line, line[1:]):
            for z0, z1, tint in ((DEEP, WATER - .5, SUNK), (WATER - .5, head, WALL)):
                m.quads("ashlar", [[(*a, z0), (*b, z0), (*b, z1), (*a, z1)]], tint=tint)
        mouldings.moulding(m, line, "cap", head - .02, .18, .08, tint=PALE, joint=0)
        top = [(p * 1.1, q * 1.06, head + .16) for p, q in line] + [(-.34, 0, head + .85), (.34, 0, head + .85)]
        m.put("stone", top, [(0, 1, 5), (1, 2, 5), (2, 6, 5), (2, 3, 6), (3, 4, 6)], tint=PALE)
        box(m, "stone", (-.36, -.12, head + .5), (.36, 0, .02), bevel=.02, hide="fb", tint=PALE)


SETTS, SLABS, INNER = "#ddd0b6", "#b9a987", HALF - .35
LANES = [(-INNER, -1.25, "paving", SETTS), (-1.25, -.65, "stone", SLABS), (-.65, .65, "paving", SETTS), (.65, 1.25, "stone", SLABS), (1.25, INNER, "paving", SETTS)]


def lanes(m, x0, x1, z0, z1, count):
    """Setts between two rows of slabs for the wheels, from x0 to x1, rising from z0 to z1."""
    xs, zs = np.linspace(x0, x1, count + 1), np.linspace(z0, z1, count + 1)
    for a, b, stuff, tint in LANES:
        for p, q, u, v in zip(xs, xs[1:], zs, zs[1:]):
            m.quads(stuff, [[(p, a, u), (q, a, v), (q, b, v), (p, b, u)]], tint=tint, vary=.09 if stuff == "stone" else .02)


def apron(m, x0=57., low=.07):
    """The same road on through the gate and down to the drive, so that nobody steps off the bridge onto grass under the arch."""
    x1 = X0 - 2
    lanes(m, x0, x1, low, ROAD, 2)
    m.quads("stone", [[(x0, INNER, -.2), (x0, -INNER, -.2), (x0, -INNER, low), (x0, INNER, low)], [(x0, -INNER, -.2), (x1, -INNER, -.2), (x1, -INNER, ROAD), (x0, -INNER, low)],
                      [(x1, INNER, -.2), (x0, INNER, -.2), (x0, INNER, low), (x1, INNER, ROAD)]], tint=SLABS)


def road(m):
    """The carriage road over the bridge and a kerb on either side."""
    x0, x1, inner = X0 - 2, X1 + 2, INNER
    lanes(m, x0, x1, ROAD, ROAD, 19)
    for s in (-1, 1):
        for p, q in zip(np.linspace(X0 - .9, X1 + .9, 16), np.linspace(X0 - .9, X1 + .9, 16)[1:]):
            y = sorted((s * inner, s * (inner - .24)))
            box(m, "stone", (p + .008, y[0], ROAD - .03), (q - .008, y[1], ROAD + .13), bevel=.02, hide="bk" if s < 0 else "bf", tint=PALE, vary=.06)
    for x, way in ((x0, 1), (x1, -1)):
        m.quads("stone", [[(x, inner + .35, -.3), (x, -inner - .35, -.3), (x, -inner - .35, ROAD), (x, inner + .35, ROAD)][::way]], tint=PALE)


def parapet(m, long, high=.95, thick=.35):
    """Plastered panels between small stone piers, one over each pier of the bridge. In its own frame, which starts .9 before the water."""
    for y, flip in ((0, False), (thick, True)):
        panel(m, "stucco", [(0, .1), (long, .1), (long, high), (0, high)], (), y, 1.6, flip, tint=PLASTER)
    wear.band(m, "streaks", 0, long, high, .5, .6), wear.band(m, "splash", 0, long, .1, .4, .5)
    mouldings.moulding(m, (0, long), "string", -.06, .2, .11, tint=PALE, joint=1.8)
    with m.at(0, thick / 2, 0):
        mouldings.coping(m, [(0, 0), (long, 0)], high, thick + .14, .1, "saddle", stone=1.25, tint=PALE)
    for k, x in enumerate((.9 + BAY / 2, .9 + BAY, .9 + 1.5 * BAY, .9 + 2 * BAY, .9 + 2.5 * BAY)):
        r = .36 if k % 2 else .28
        box(m, "stone", (x - r, -.1, .12), (x + r, thick + .1, 1.1 + .1 * (k % 2)), bevel=.02, hide="b", tint=PALE)
        box(m, "stone", (x - r - .05, -.15, 1.1 + .1 * (k % 2)), (x + r + .05, thick + .15, 1.2 + .1 * (k % 2)), bevel=.03, tint=PALE)


def lantern_pier(m, x, y, z, w, h, size=1.15):
    """A stone pier with a hoop of iron on it, and a lantern hanging in the hoop."""
    stone.pier(m, x, y, z, h, w, None, tint=PALE)
    with m.at(x, y, z + h - .01, turn=45):
        a = np.linspace(0, np.pi, 11)
        tube(m, "iron", [(.36 * np.cos(t) * (1 + .14 * np.sin(t)), 0, .98 * np.sin(t) ** .7) for t in a], .022, 6, tint=IRON)
        lamps.spanish_lantern(m, 0, 0, .97, .1, size, tint=IRON)
