"""Sizes of the terminal as kit_airport.py draws it, its paints, and the few things all its files use."""
import math

import numpy as np

from shop.letters import flat, lay, moved

HALF, DEEP, HALL = 42., 12., 19.32          # half the whole, half its depth, half the glass hall
FLOOR, LOW, GLASS = .12, 8.06, 11.4         # the floor, the wings' roof, how far out the glass walls stand
SPRING, RISE, WIDE = 8.96, 3.74, 22.32      # the curved roof: where it begins, how much it rises, half its span
BACK, FRONT = -15., 16.
PINK, WHITE, TEAL, CORAL, SUN = "#dda596", "#e9e5da", "#1f6f6c", "#c96a52", "#dca63a"
BAYS = np.linspace(-HALL, HALL, 13)
DOORS = (-8., 0., 8.)


def vault(x):
    """How high the underside of the hall's roof is at x."""
    return SPRING + RISE * math.sin(math.pi * (np.clip(x, -WIDE, WIDE) + WIDE) / (2 * WIDE))


def outward(m, y, x=0., z=0.):
    """A frame on a wall that faces the front (y > 0) or the apron: x runs to the right as one looks at it from outside, and outside is -y."""
    return m.along((x, y), (x - 1, y), z) if y > 0 else m.along((x, y), (x + 1, y), z)


def words(m, text, font, fit, x, z, ink, y=-.004, stuff="gloss", fine=.05):
    flat(m, stuff, [(ink, moved(lay(text, font, fit=fit, fine=fine), x, z))], y)


def members(m, stuff, rects, y0, y1, hide="", **look):
    """Many square members of a wall at once, (x0, z0, x1, z1), seen from both sides."""
    blocks_ = [((a, y0, c), (b, y1, d)) for a, c, b, d in rects]
    for lo, hi in blocks_:
        x0, y_0, z0 = lo
        x1, y_1, z1 = hi
        q = {"k": [(x0, y_0, z0), (x1, y_0, z0), (x1, y_0, z1), (x0, y_0, z1)], "f": [(x1, y_1, z0), (x0, y_1, z0), (x0, y_1, z1), (x1, y_1, z1)],
             "l": [(x0, y_1, z0), (x0, y_0, z0), (x0, y_0, z1), (x0, y_1, z1)], "r": [(x1, y_0, z0), (x1, y_1, z0), (x1, y_1, z1), (x1, y_0, z1)],
             "t": [(x0, y_0, z1), (x1, y_0, z1), (x1, y_1, z1), (x0, y_1, z1)], "b": [(x0, y_1, z0), (x1, y_1, z0), (x1, y_0, z0), (x0, y_0, z0)]}
        m.quads(stuff, [q[k] for k in "kflrtb" if k not in hide], **look)
