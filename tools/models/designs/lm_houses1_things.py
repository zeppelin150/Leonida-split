"""Small things the three grand houses share: single bricks, flagstones, iron rails for steps, scanned chairs."""
import functools
import math

import numpy as np

from parts import props
from parts.mouldings import lay, tones
from shop.mesh import unit
from shop.outline import grow
from shop.solids import beam, floor, lathe, panel

OLD_BRICKS = ("#8c5049", "#9c5f55", "#7c4645", "#93574d", "#6a474c", "#a8776a", "#7f6a68", "#b8988a", "#87514f")
FLAGSTONES = ("#a7a09b", "#b6ac9b", "#9b999c", "#beb4a4", "#a9a5a6")


# scanned things -----------------------------------------------------------------------------------------------

@functools.lru_cache(None)
def _thinned(name, near=.006):
    """The cheap form of a scanned thing without the faces that lie right under others. Its boards have shrunk to a millimetre or none, and since each face
    shows from both sides, top and bottom flicker. Of two such faces the one that looks down or inwards goes. Each is tried a little off its middle, because
    the middle of half a board lies on the line between the halves of the other side."""
    p, n, uv, t = props.shape(name, True)
    a, b, c = (p[t[:, k]] for k in range(3))
    f = unit(np.cross(b - a, c - a))
    mid, keep = a * .29 + b * .33 + c * .38, np.ones(len(t), bool)
    for k in np.argsort(f[:, 2] + 2 * (f[:, :2] * mid[:, :2]).sum(1)):
        over = (np.abs(((mid[k] - a) * f).sum(1)) < near) & (np.abs(f @ f[k]) > .98)
        for u, v in ((a, b), (b, c), (c, a)):
            over &= (np.cross(v - u, mid[k] - u) * f).sum(1) > 0
        over[k] = False
        keep[k] = not (over & keep).any()
    return p, n, uv, t[keep]


def cheap(m, name, x, y, z, turn=0., tint=None):
    """A scanned thing in its cheap form, standing at x, y on z with its front to +y, as props.prop does it, but without the flicker in its boards."""
    p, n, uv, t = _thinned(name)
    with m.at(x, y, z, turn):
        m.put("atlas_props", p, t, n, uv, tint=tint)


# masonry ------------------------------------------------------------------------------------------------------

def tablets(m, q, out, soft, stuff, paints, vary=.06, sides=4):
    """Blocks standing out of a wall, their edges drawn in by soft. q holds the outlines, each four corners (x, z) counter-clockwise, and every block takes
    one of paints. 10 triangles each, 8 with three sides: the one left out is the left one, or the lower one if the corners start at the right foot."""
    q = np.asarray(q, float).reshape(-1, 4, 2)
    far = np.broadcast_to(np.asarray(out, float), len(q))[:, None]
    at = lambda flat, d: np.stack([flat[..., 0], np.broadcast_to(-d, flat.shape[:2]), flat[..., 1]], -1)
    front, foot = at(np.array([grow(r, -soft) for r in q]), far), at(q, far * 0)
    faces = np.stack([front] + [np.stack([foot[:, k], foot[:, (k + 1) % 4], front[:, (k + 1) % 4], front[:, k]], 1) for k in range(sides)], 1)
    which = m.dice.integers(len(paints), size=len(q))
    for k, paint in enumerate(paints):
        mine = which == k
        if mine.any():
            lay(m, stuff, faces[mine], tones(m, paint, vary, int(mine.sum())))


def bricks(m, long, high, z=0., holes=(), paints=OLD_BRICKS, mortar="#c6beb0", course=.092, brick=.236, joint=.021, bed=True):
    """A wall of old bricks laid one by one in thick pale mortar, in a wall's own frame from x = 0 to long. About 45 bricks a square metre."""
    if bed:
        panel(m, "concrete", [(0, z), (long, z), (long, z + high), (0, z + high)], holes, 0, .7, tint=mortar)
    rows, q = max(1, round(high / course)), []
    step = high / rows
    for k in range(rows):
        low = z + k * step
        q += [_laid(m, a, b, low + joint / 2, low + step - joint / 2) for a, b in _course(m, long, brick, joint, .5 * (k % 2)) if _clear(holes, a, b, low, low + step)]
    tablets(m, q, np.clip(m.dice.normal(.011, .0035, len(q)), .004, .022), .005, "concrete", paints, .09, sides=3)


def _clear(holes, a, b, low, top):
    """Whether no opening is in the way of this brick."""
    return not any(h[0] < b and h[2] > a and h[1] < top and h[3] > low for h in holes)


def _course(m, long, brick, joint, shift):
    """From where to where each brick of one course goes, a few of them halves."""
    wide = brick * np.where(m.dice.random(int(long / brick * 1.5) + 4) < .16, .5, m.dice.uniform(.92, 1.05, int(long / brick * 1.5) + 4))
    at = np.cumsum(np.concatenate([[m.rnd(-.03, .03) - brick * shift], wide]))
    ends = np.stack([np.maximum(at[:-1] + joint / 2, .004), np.minimum(at[1:] - joint / 2, long - .004)], -1)
    return ends[ends[:, 1] - ends[:, 0] > .04]


def _laid(m, a, b, low, top):
    """One brick, not quite straight, its corners from the right foot round: nobody sees the under side of it."""
    tilt, lift = m.dice.normal(0, .0022, 2), m.dice.normal(0, .0025)
    return [(b, low + lift + tilt[0]), (b, top + lift + tilt[1]), (a, top + lift - tilt[1]), (a, low + lift - tilt[0])]


def flags(m, x0, y0, x1, y1, z, paints=FLAGSTONES, stuff="stone", deep=(.34, .62), long=(.4, 1.), joint=.016, across=False):
    """Flagstones of no two sizes, their worn tops at z: rows along x, or along y if across. 10 triangles each."""
    if across:
        with m.at(0, 0, 0, turn=90):
            return flags(m, y0, -x1, y1, -x0, z, paints, stuff, deep, long, joint)
    q, y = [], y0
    while y < y1 - .01:
        row = m.rnd(*deep)
        row, x = (y1 - y if y1 - y - row < deep[0] * .7 else row), x0
        while x < x1 - .01:
            wide = m.rnd(*long)
            wide = x1 - x if x1 - x - wide < long[0] * .7 else wide
            g = joint / 2
            q.append([(x + g, y + g), (x + wide - g, y + g), (x + wide - g, y + row - g), (x + g, y + row - g)])
            x += wide
        y += row
    with m.at(0, 0, z - .0125, tip=-90):
        tablets(m, q, np.clip(m.dice.normal(.0125, .0015, len(q)), .008, .016), .008, stuff, paints, .05)
    floor(m, "concrete", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .0125, tint="#8d8679")


def rough_edge(m, a, b, z0, z1, paints=FLAGSTONES, stuff="stone", high=.26, foot=-.6):
    """The stone side of a terrace from a to b (left to right from outside): rough blocks in courses from z0 to z1, and a plain face below them."""
    long = math.dist(a, b)
    with m.along(a, b):
        panel(m, "concrete", [(0, foot), (long, foot), (long, z1), (0, z1)], tint="#7d776b")
        q, rows = [], max(1, round((z1 - z0) / high))
        step = (z1 - z0) / rows
        for k in range(rows):
            x = 0.
            while x < long - .01:
                wide = m.rnd(.35, .85)
                wide = long - x if long - x - wide < .25 else wide
                q.append([(x + .007, z0 + k * step + .006), (x + wide - .007, z0 + k * step + .006), (x + wide - .007, z0 + (k + 1) * step - .006), (x + .007, z0 + (k + 1) * step - .006)])
                x += wide
        tablets(m, q, np.clip(m.dice.normal(.03, .008, len(q)), .012, .05), .014, stuff, paints, .06)


# iron ---------------------------------------------------------------------------------------------------------

def step_rail(m, a, b, high=.9, gap=.14, tint="black", run=0.):
    """A square iron rail beside some steps, from a on the landing to b at the foot, going on level by run at the top. 24 triangles a baluster."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    back = a + unit(a - b) * (1, 1, 0) * run
    lift, look = np.array([0, 0, 1.]), dict(tint=tint, bevel=.002)
    for p in (back, b) if run else (a, b):
        beam(m, "iron", p - lift * .04, p + lift * (high + .03), .036, .036, **look)
        lathe(m, "iron", [(.018, 0), (.03, .016), (.03, .034), (.016, .05), (0, .056)], *(p + lift * (high + .025)), seg=8, limit=60, tint=tint)
    for p, q in ((a, b), (back, a)) if run else ((a, b),):
        for z, w, t in ((high, .045, .02), (.12, .03, .014)):
            beam(m, "iron", p + lift * z, q + lift * z, w, t, **look)
        n = max(2, round(float(np.linalg.norm(q - p)) / gap))
        for k in range(1, n):
            c = p + (q - p) * k / n
            beam(m, "iron", c + lift * .12, c + lift * high, .013, .013, bevel=0, end="none", cut=3., tint=tint)
