"""A hundred and twenty years of weather on the copper of the Millionaire's House: the joints of its sheets, some greener and some darker than their
neighbours, a few that were changed after a storm and are still brown, and long dark runs where the rain comes down."""
import numpy as np

from parts import roofs
from parts.wear import stain
from shop.outline import upright

PALE, DEEP, BROWN = ("#8fb4a5", "#87aa9d"), ("#587b6f", "#628476"), ("#8b6f54", "#7a6753", "#957857")
JOINT = "#46605a"


def aged(m, plane, gap=.46, storm=None, runs=1.):
    """What lies on one slope besides the sheets that roofs.cover has put there with this gap. storm: a place (x along the eave, y up the slope, how far round it)."""
    with roofs.laid(m, plane) as on:
        x0, x1 = on[:, 0].min() + .012, on[:, 0].max() - .012
        at = np.linspace(x0, x1, max(1, round((x1 - x0) / gap)) + 1)
        for k, (x, to) in enumerate(zip(at, at[1:])):
            _strip(m, on, x + .012, to - .012, k % 2, storm)
        _runs(m, on[3][0], on[2][0], on[2][1], runs)


def _strip(m, on, x, to, odd, storm, long=2.2):
    """One strip between two standing seams: a flat joint every two metres or so, never beside its neighbour's, and here and there a sheet of another shade."""
    (a, b), (c, d) = upright(on, x), upright(on, to)
    foot, head = max(a, c), min(b, d)
    joints = np.arange(foot + long * (.5 * odd + m.rnd(.2, .42)), head - .25, long)
    level = [foot] if abs(a - c) < .01 else []               # beside a hip the lowest sheet is cut at a slant, and keeps its colour
    ends = [*level, *joints]
    for low, high in zip(ends, ends[1:]):
        paint = _shade(m, (x + to) / 2, (low + high) / 2, storm)
        if paint:
            m.quads("seam", [_piece(x, to, low, high, .0032)], tint=paint, vary=.05)
    if len(joints):
        m.quads("seam", [_piece(x, to, v - .007, v + .009, .0055) for v in joints], tint=JOINT, vary=.1)


def _piece(x, to, low, high, z):
    return [(x, low, z), (to, low, z), (to, high, z), (x, high, z)]


def _shade(m, x, y, storm):
    """Another colour for a sheet, or none for most of them."""
    if storm and np.hypot(x - storm[0], (y - storm[1]) * .6) < storm[2]:
        return m.pick(BROWN)
    luck = m.rnd()
    return m.pick(PALE) if luck < .17 else m.pick(DEEP) if luck < .36 else None


def _runs(m, x0, x1, head, much, gap=.62):
    """What the rain washes off the platform and the chimneys, in broad and narrow stripes that fade on the way down."""
    for x in np.arange(x0 + .2, x1, gap):
        long = m.rnd(1., 3.4)
        stain(m, "drip", x + m.rnd(-.2, .2), head - .05 - long / 2, m.rnd(.3, .95), long, much * m.rnd(.4, .9), .0068, m.pick(("#8c7358", "#5f6a5c", "#75634e")), flat=True)
