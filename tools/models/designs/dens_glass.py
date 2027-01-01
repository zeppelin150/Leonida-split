"""The glass of Banco Guardia: one street window and the pair of doors, in brass frames that fit the openings of dens_front.py, with the bank's name in gold leaf;
and the same glass when it lies on the pavement."""
import math

import numpy as np

from shop import letters
from shop.outline import clip, grow, oblong
from shop.solids import beam, box, rod

from .dens_front import GOLD

LEAF = "#e6c05e"          # gold leaf, as it looks on glass


def frame(m, x0, z0, x1, z1, wide=.06, deep=.084, foot=None):
    """Four brass bars round a sheet of glass."""
    look, foot = dict(bevel=.006, tint=GOLD), foot or wide
    for a, b in ((x0, x0 + wide), (x1 - wide, x1)):
        box(m, "brass", (a, -deep / 2, z0), (b, deep / 2, z1), **look)
    for a, b in ((z0, z0 + foot), (z1 - wide, z1)):
        box(m, "brass", (x0 + wide, -deep / 2 + .002, a), (x1 - wide, deep / 2 - .002, b), hide="lr", **look)
    sheet(m, x0 + wide, z0 + foot, x1 - wide, z1 - wide)


def sheet(m, x0, z0, x1, z1):
    """Plate glass, seen from both sides."""
    q = [(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)]
    m.quads("glass", [[(x, -.002, z) for x, _, z in q], [(x, .002, z) for x, _, z in q][::-1]], tint=(.5, .6, .58), fade=.16)


def gilt(m, drawn):
    """Gold leaf between the two faces of the glass, as thin as it is, or one would see its far side past its edge: right way round from the street, back to front from the hall."""
    letters.flat(m, "gloss", drawn, 0)
    with m.at(turn=180, mirror=True):
        letters.flat(m, "gloss", [("#a8873f", loops) for _, loops in drawn], 0)


def line(w, h, x, z, t=.011):
    """A thin gold line round a pane."""
    edge = oblong(w, h, x, z)
    return [[edge, grow(edge, -t)[::-1]]]


def window(m):
    """Two tall lights under two low ones. The name runs across both."""
    with m.along((0, 0), (-1, 0)):
        for s in (-1, 1):
            x0, x1 = sorted((s * 1.549, s * .0))
            frame(m, x0, .0, x1, 2.78, .055, foot=.09), frame(m, x0, 2.78, x1, 3.498, .055)
            mid = (x0 + x1) / 2
            gilt(m, [(LEAF, line(1.3, 2.5, mid, 1.42)), (LEAF, line(1.25, 2.45, mid, 1.42, .004)), (LEAF, line(1.3, .5, mid, 3.14))])
            words = ("BANCO", "AHORROS") if s < 0 else ("GUARDIA", "GIROS")
            gilt(m, [(LEAF, letters.moved(letters.lay(words[0], "carved", fit=(1.02, .2), fine=.04), mid, 1.55)),
                     (LEAF, letters.moved(letters.lay(words[1], "roman", .062, space=.12, fine=.06), mid, 1.3))])
        for z in (1.0,):          # the rail that people lean on, inside
            rod(m, "brass", (-1.5, .03, z), (1.5, .03, z), .012, 6, end="none", tint=GOLD)


def doors(m):
    """Two leaves with bars to pull, kick plates, and the year over them."""
    with m.along((0, 0), (-1, 0)):
        for s in (-1, 1):
            x0, x1 = sorted((s * 1.098, s * .004))
            frame(m, x0, .015, x1, 2.56, .075, foot=.26)
            mid = (x0 + x1) / 2
            for y in (-.045, .045):
                box(m, "brass", (x0 + .09, min(y, y * 1.06), .05), (x1 - .09, max(y, y * 1.06), .25), bevel=0, tint="#b08b3c")
            gilt(m, [(LEAF, line(.86, 2.12, mid, 1.38)), (LEAF, letters.moved(letters.lay("BANCO" if s < 0 else "GUARDIA", "carved", fit=(.66, .13), fine=.05), mid, 1.72))])
            pull(m, s * .25, -1), pull(m, s * .25, 1)
        frame(m, -1.098, 2.575, 1.098, 3.198, .065)
        gilt(m, [(LEAF, letters.moved(letters.lay("1911", "roman", .2, space=.3), 0, 2.885)), (LEAF, line(1.9, .44, 0, 2.885))])
        for s in (-1, 1):
            box(m, "iron", (s * .35 - .16, .045, 2.47), (s * .35 + .16, .1, 2.53), bevel=.006, tint="#3a3732")          # the closers


def pull(m, x, way):
    """A bar to pull by, on two feet."""
    for z in (.95, 1.55):
        rod(m, "brass", (x, way * .003, z), (x, way * .1, z), .012, 6, tint=GOLD)
    rod(m, "brass", (x, way * .1, .88), (x, way * .1, 1.62), .016, 8, tint=LEAF)


# what lies on the pavement ------------------------------------------------------------------------------------

def broken(m, count=82):
    """Plate glass on the ground: long splinters further out, a heap of small stuff where the window stood, a few pieces leaning on others, gold on some."""
    for k in range(count):
        far = m.rnd(0, 1) ** .7
        x, y = m.dice.normal(0, .78) * (1.1 - .3 * far), -1.3 + 2.7 * far + m.rnd(-.1, .1)
        r = m.rnd(.03, .1) if k > 26 else m.rnd(.13, .36)
        x, y = np.clip(x, r - 1.7, 1.7 - r), np.clip(y, r - 1.5, 1.5 - r)
        up = m.rnd(5, 24) if k % 9 == 0 else m.rnd(-1.5, 1.5)
        with m.at(x, y, .006 + .0011 * (k % 9) + r * math.sin(math.radians(abs(up))) * .7, turn=m.rnd(0, 360), tip=up):
            splinter(m, r, gold=k % 8 == 3)
    bent_bar(m)


def splinter(m, r, gold=False):
    """One piece: three or four corners, never square, with a bright edge."""
    a = np.sort(m.dice.uniform(0, 2 * math.pi, m.pick((3, 4, 4, 5))))
    a = a if np.diff(np.append(a, a[0] + 6.283)).max() < 3.4 else np.array([.2, 2.1, 4.4])
    p = np.stack([r * np.cos(a) * m.rnd(.45, 1.), r * np.sin(a)], -1)
    top, n = np.column_stack([p, np.full(len(p), .004)]), len(p)
    m.put("glass", top, [(0, k, k + 1) for k in range(1, n - 1)], [(0, 0, 1.)] * n, tint=(.62, .76, .74), fade=.5)
    low = top * (1, 1, -.5)
    edge = [[low[k], low[(k + 1) % n], top[(k + 1) % n], top[k]] for k in range(n)]
    m.quads("gloss", edge + [q[::-1] for q in edge], tint="#a9cfc4")          # both ways: one sees the far edges through the glass
    if gold:
        bit = clip(oblong(r * .9, r * .16, r * .05, 0), p)
        if len(bit) > 2:
            m.put("gloss", np.column_stack([bit, np.full(len(bit), .0055)]), [(0, k, k + 1) for k in range(1, len(bit) - 1)], [(0, 0, 1.)] * len(bit), tint=LEAF)


def bent_bar(m):
    """Two bars of the frame that came out with it: one kinked where it hit the kerb, one torn off short."""
    for a, b in (((-1.3, -1.02, .018), (-.35, -1.22, .018)), ((-.37, -1.222, .018), (.3, -1.06, .1)), ((1.0, -.3, .02), (1.42, .28, .024))):
        beam(m, "brass", a, b, .05, .03, bevel=.005, tint="#d9b25a")
