"""What stands behind and beside La Perleria: the table where shell is sorted for the button makers, and the divers' things on a line."""
import math

import numpy as np

from parts import cloth, household
from shop.solids import beam, box, lathe, rod, tube

from .rosa_big_shells import midden


def shell_table(m, x, half=1.05):
    """Planks on trestles under the window, in the frame of the back wall: rough shell at one end, a sieve in the middle, the crate of bright shell at the other. Below it
    what was no good."""
    for k in range(3):
        beam(m, "dock", (x - half - m.rnd(0, .06), -.23 - k * .175, .82), (x + half + m.rnd(0, .06), -.23 - k * .175, .82), .16, .035, vary=.15, bevel=0)
    for s in (-1, 1):
        for a, b in (((-.14, -.16), (.02, -.3)), ((.14, -.64), (-.02, -.52))):
            beam(m, "bare", (x + s * .75 + a[0], a[1], 0), (x + s * .75 + b[0], b[1], .8), .06, .05, tint="tan", bevel=0)
        beam(m, "bare", (x + s * .75, -.17, .775), (x + s * .75, -.62, .775), .07, .05, tint="tan", bevel=0)
    with m.at(0, 0, .838):
        midden(m, x - .68, -.4, .2, 14)
        household.crate(m, x + .7, -.4, 0, 8)
    sieve(m, x + .05, -.4, .84, .2)
    midden(m, x - .35, -.38, .24, 12)
    household.pail(m, x + .35, -.42, 0, 40)


def sieve(m, x, y, z, r=.24):
    """A hoop with wire across it, in which the grit falls through and the seed pearls don't."""
    lathe(m, "bare", [(r - .012, .002), (r, .002), (r, .09), (r - .012, .09), (r - .012, .002)], x, y, z, 14, limit=40, tint="tan")
    for k in range(-3, 4):
        c, w = k * r / 4, math.sqrt(1 - (k / 4) ** 2) * r
        for p, q in (((x + c, y - w), (x + c, y + w)), ((x - w, y + c), (x + w, y + c))):
            rod(m, "iron", (*p, z + .02), (*q, z + .02), .0022, 3, end="none", tint="#8b8f90")


def washing_line(m, x0, x1, z):
    """A line between two hooks on a wall, in its frame, with a diver's shirt, two towels and a net bag over it."""
    t = np.linspace(0, 1, 9)
    sag = lambda u: z - .16 * 4 * u * (1 - u)
    tube(m, "rope", [(x0 + (x1 - x0) * u, -.2, sag(u)) for u in t], .006, 4, tint="#cfc5ad")
    for x in (x0, x1):
        box(m, "iron", (x - .012, -.22, z - .012), (x + .012, 0, z + .012), bevel=0, tint="charcoal")
    for u, w, h, what, tint in ((.17, .5, .62, "plain", "#d0633c"), (.43, .62, .8, "tee", "#4f7f94"), (.72, .7, .95, "flowers", "#d9c9a6")):
        hung(m, x0 + (x1 - x0) * u, sag(u), w, h, what, tint)


def hung(m, x, z, w, h, what, tint):
    """One thing over the line, folded once, its lower edge moving in the wind off the lake."""
    u = np.linspace(-.5, .5, 9)
    ripple = lambda v: .03 * v * np.sin(u * 11 + x * 3)
    rows = [np.stack([x + u * w, -.2 - .012 - ripple(v), 0 * u + z - v * h], -1) for v in (0, .15, .4, .7, 1.)]
    back = [np.stack([x + u * w, -.2 + .012 + .3 * ripple(v), 0 * u + z - v * h * .5], -1) for v in (1., .5)]
    cloth.sheet(m, np.array(back + [rows[0] + (0, .012, .008)] + rows[1:]), what, tint)
