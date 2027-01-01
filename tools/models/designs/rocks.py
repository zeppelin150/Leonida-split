"""Rocks of the islands: the lump that lies about on every reef and shore, and four stretches of sea cliff that stand side by side.

What tells the cliffs apart, each with one thing to know it by from a boat:
    01 La Colmena    a whole wall eaten into hollows like a comb, with a row of scoops halfway up where pigeons could sleep
    02 La Muela      a slab as high as a house has come away and leans out, with daylight behind it and its broken pieces at its foot
    03 La Boca       a cave at the waterline with a pillar in its mouth and old dripstone in its roof
    04 Las Gradas    thick beds that have broken back in steps, with sea grape on every one
They meet at their ends: there all four have the same outline, and only the small relief differs. +y is the sea.
"""
import numpy as np

from parts import rocks
from shop.order import model

from . import rocks_life as life


# the small one ------------------------------------------------------------------------------------------------------

def _lump(p):
    """Two humps on one foot, undercut all round, the larger bitten by the sea on one side, its crests worn to edges."""
    a = rocks.ball(p, (-.22, .0, .07), (.8, .92, .64)) + .1 * rocks.clouds(p, .6, 3, 2)
    f = rocks.join(a, rocks.ball(p, (.56, -.16, .0), (.54, .74, .42)), .2)
    f = rocks.cut(f, rocks.ball(p, (.36, 1., .05), (.42, .45, .26)), .1)
    own, crack = rocks.joints(p, (.9, .8, .6), 2)
    f = f + .07 * own + .07 * np.clip(1 - crack / .09, 0, 1)
    notch = np.exp(-((p[:, 2] + .06) / .1) ** 2) * .12
    f = np.maximum(f, (p[:, 2] - .6 - .12 * p[:, 0] - .1 * rocks.noise(p, .5, 6)) * .9)
    f = f + notch - .12 * rocks.knives(p, (.55, .55, .8), 4, 1) + .045
    foot = rocks.slab(p, (.5, -.8, -.25), (.3, .24, .34), .1) + .06 * rocks.clouds(p, .3, 9, 2)          # what the cracks have cut off stands on the ground
    return rocks.join(f, foot, .12)


@model("cayo_sea_rock_01", dirt=.4, ground=None, rays=32)
def sea_rock(m, n):
    """It is set down five thousand times, on reefs, in shallows and on shores, turned any way: so no side of it may be flat, and one stuff must do."""
    rocks.sculpt(m, _lump, (-1.5, -1.3, -.56), (1.5, 1.3, 1.05), .05, 1400, _weathered, reach=.5, fine=2., both=("karst", "karst"), wide=.12)


def _weathered(s):
    """Dry or wet, upright or not, it has to look right: pale crests, brown pits, a little weed low down."""
    mid = rocks.clouds(s.p, .5, 2)
    c = rocks.ink(np.tile(rocks._ink("#bbb5a4"), (len(s.p), 1)), "#8f8a7a", .5 + .6 * mid)
    c = rocks.ink(c, "#a98a58", .6 * rocks.rise(rocks.clouds(s.p, .8, 7), .05, .6))
    c = rocks.ink(c, rocks.CHALK, .8 * rocks.rise(s.edge, .15, .6))
    c = rocks.ink(c, rocks.SLIME, .55 * (1 - rocks.rise(s.z + .15 * mid, -.3, .15)))
    return c * (1 - .6 * rocks.rise(s.hollow, .15, .8))[:, None]


# the cliffs ---------------------------------------------------------------------------------------------------------

WIDE, DEEP, HIGH = 7.5, 3.5, 11.
LAND = 7.3          # how far back its top reaches over the land


def _middle(p):
    """1 in the middle of a stretch and 0 at its ends, where it has to meet its neighbours."""
    return rocks.rise(WIDE - np.abs(p[:, 0]), .2, 2.6)


def _front(p, n, face, much):
    """How far out the face stands at each point: the outline all four share, the scan's relief, and the notch that the waves have cut."""
    z, mid = p[:, 2], _middle(p)
    notch = 1.5 * np.exp(-((z - .75) / .62) ** 2) * (1 + .25 * rocks.noise(p, (3, 3, 9), n))
    lip = .45 * np.exp(-((z + .55) / .45) ** 2)
    own = rocks.relief(p[:, 0] + n * 11.7, z + n * .9, face) * much * (.45 + .55 * mid) + .5 * rocks.noise(p, (5, 5, 4), n + 2) * mid
    return 2.15 - .09 * np.maximum(z - 4, 0) + own - notch + lip


def _crown(p, n):
    """The top: it comes up to the lip and falls a little to the land behind, pitted all over."""
    top = HIGH - .28 - .05 * (DEEP - p[:, 1]) + .22 * rocks.clouds(p, 2.2, n + 5) - .22 * rocks.knives(p, 1.1, n + 3)
    return p[:, 2] - top


def _wall(n, face="honey", much=.9):
    """The plain cliff as a shape. Its edge at the top is broken off in lumps rather than ruled."""
    def f(p):
        out = (p[:, 1] - _front(p, n, face, much)) * .8 - .1 * rocks.clouds(p, .8, n + 1)
        return rocks.cut(out, -_crown(p, n), .35)
    return f


def _comb(p):
    """Scoops in a row halfway up, and smaller ones above and below them."""
    f = _wall(1, "honey", .95)(p)
    pull = np.stack([.8 * rocks.clouds(p, 1.4, k, 3) for k in (3, 5, 7)], -1) * (1, .3, .8)
    for x, z, r, wide in ((-4.7, 6.3, 1.1, 1.2), (-2.3, 6.9, 1.45, 1.35), (1.2, 6.5, 1.3, 1.6), (4.2, 7.3, .95, 1.1), (-3.9, 3.9, .55, 1.5), (-1., 4.1, .45, 1.), (2.9, 3.1, .8, 1.9), (.3, 9., .6, 1.2),
                          (5.3, 4.9, .5, 1.1), (-5.5, 8.6, .5, 1.3), (3., 8.9, .4, 1.)):
        hole = rocks.ball(p + pull, (x, 2.5, z), (r * wide, 1.9, r * .66))
        f = rocks.cut(f, hole, .2)
    return f


def _slab(p):
    """The slab: a thick plate on its edge, its top tipped seaward, its sides broken square."""
    y = p[:, 1] - 2.7 - .06 * (p[:, 2] - 3) - .35 * rocks.relief(p[:, 0] + 9, p[:, 2] + 2, "honey")
    own, crack = rocks.joints(p, (1.9, 2.5, 2.3), 5)
    body = np.maximum(np.abs(y) - .62 - .12 * own, np.abs(p[:, 0] - 1.7 - .05 * p[:, 2]) - 2.1 + .5 * rocks.noise(p, (9, 9, 1.6), 4))
    body = np.maximum(body, p[:, 2] - 8.1 + .9 * np.abs(p[:, 0] - 1.2) * .6 + .4 * own)
    return body + .05 * rocks.clouds(p, .7, 2) + .06 * np.exp(-(crack / .07) ** 2)


def _rubble(p, lumps):
    """Broken pieces lying on one another: x, y, z, half sizes and how they are tipped."""
    out = np.full(len(p), 9.)
    for k, (x, y, z, r, turn) in enumerate(lumps):
        c, s = np.cos(turn), np.sin(turn)
        q = (p - (x, y, z)) @ np.array([[c, -s, .3 * s], [s, c, 0], [-.3 * s, .25, 1]]).T
        out = np.minimum(out, rocks.slab(q, (0, 0, 0), (r, r * .8, r * .62), r * .2))
    return out + .12 * rocks.clouds(p, .8, 4) + .04 * rocks.knives(p, .5, 2)


MUELA = ((-.9, 2.9, -.2, .95, .4), (-2.5, 2.6, -.5, .8, 1.3), (-1.7, 2.3, .8, .55, 2.2), (4.9, 2.9, -.3, .9, .9), (4.2, 3.2, -1.2, .7, .2), (-4.1, 2.7, -1., .6, .7))


def _tooth(p):
    back = _wall(2, "massive", .9)(p) + .85 * np.exp(-((p[:, 0] - 1.7) / 2.3) ** 2 - ((p[:, 2] - 4.5) / 5) ** 4)
    return rocks.join(rocks.join(back, _slab(p)), _rubble(p, MUELA), .1)


def _mouth(p):
    """The cave: a room that narrows inwards, its roof stepped along a bed, a pillar that has been left standing, and dripstone."""
    f = _wall(3, "honey", .8)(p)
    x, y, z = p.T
    roof = 3.9 + .5 * rocks.noise(p, (2.2, 2.2, 9), 1) - .2 * (2.4 - y)
    room = np.maximum(np.abs(x + 1.2 + .25 * y) - 3. + .5 * rocks.noise(p, (9, 9, 1.4), 6) + .28 * np.maximum(z - 1.6, 0), z - roof)
    room = np.maximum(room, -2.9 - y)
    f = rocks.cut(f, room * .85 + .1 * rocks.clouds(p, .7, 9), .3)
    pillar = np.hypot(x + .1 - .1 * z, y - .85) - .5 - .2 * ((z - 1.7) / 1.7) ** 2
    f = rocks.join(f, np.maximum(pillar + .1 * rocks.clouds(p, .6, 2), z - 4.6), .5)
    for k, (at, out, long) in enumerate(((-3.1, 1.2, 1.1), (-2.5, .2, 1.6), (-1.6, 1.3, .8), (-2.0, -.9, 1.3), (-3.4, 0, .7), (1.1, .7, .9))):
        f = rocks.join(f, rocks.pole(p, ((at, out, 4.5), (at + .05 * k, out, 3.6 - long)), (.34, .05)), .25)
    return f


def _steps(p):
    """Beds that have broken back one behind another, their fronts along the cracks. They tilt, and each runs its own way across the face."""
    x, y, z = p.T
    own, crack = rocks.joints(p * (1, 0, .6), (2.9, 2.2, 1.9), 8)          # blocks as seen from the sea: cut in depth as well they leave pillars standing
    room, out = rocks.rise(WIDE - np.abs(x), -.3, 6.), np.full(len(p), 9.)
    for k, (top, back, lean, swing) in enumerate(((3., 0., .07, .5), (5.5, 1.5, -.11, 1.1), (8.5, 3., .1, 1.3), (11., 4.4, 0, .9))):
        face = y - (2.95 - room * (back + lean * x * 2 + swing * np.sin(x * .55 + k * 2.3)) + .4 * own + .35 * rocks.noise(p, (2.2, 2.2, 5), k)
                    + .55 * rocks.relief(x + 20 + k * 5, z, "massive") - 1.3 * np.exp(-((z - .75) / .62) ** 2))
        bed = np.maximum(face * .8, z - top - lean * x + .4 * rocks.noise(p, 2.4, k + 3) + .16 * rocks.knives(p, .9, k) + .25 * own)
        out = np.minimum(out, bed)
    return np.maximum(out + .07 * np.clip(1 - crack / .12, 0, 1), _crown(p, 4)) - .06 * rocks.clouds(p, .6, 1)


def _closed(f, n):
    """The same with a back, ends and a foot, where the land and the next stretch will hide them: wherever they don't, rock shows and not a hole. And its top is carried on
    over the land: under it the island's ground goes down to the sea floor in one step (terrain/press_ground.py), and nobody should see that step."""
    def g(p):
        rough, ends = .12 * rocks.clouds(p, 1.3, 11, 2), np.abs(p[:, 0]) - WIDE + .12
        back = -DEEP + .12 - p[:, 1]
        whole = np.maximum(f(p), np.maximum(np.maximum(ends, back), np.maximum(-3.4 - p[:, 2], p[:, 1] - 3.84)) + rough * .8)
        brim = np.maximum(-LAND + .6 * rocks.clouds(p, 1.9, n + 7, 2) - p[:, 1], back * -1 - .5)          # from its ragged end to half a metre inside the cliff
        over = _crown(p, n) + .9 * rocks.rise(-p[:, 1], LAND - 1.5, LAND + .5) ** 2
        return np.minimum(whole, np.maximum(np.maximum(over, HIGH - 2.1 + .3 * rough - p[:, 2]), np.maximum(brim, ends + rough * .8)))
    return g


def _scar(s):
    """02: where the slab stood the rock is still the colour of bread, and the slab itself has gone grey."""
    c = rocks.coast(seed=5, honey=.6, sooty=.85, birds=.5)(s)
    mid = rocks.clouds(s.p, 1.4, 3)
    behind = rocks.rise(3.1 - np.abs(s.p[:, 0] - 1.8), 0, .9) * rocks.rise(8.6 - s.z, 0, 1.2) * rocks.rise(s.z, 1.6, 2.6)
    slab = behind * rocks.rise(s.p[:, 1], 1.7, 2.)
    c = rocks.ink(c, "#e2bf8c", .7 * (behind - slab) * (1 - .6 * s.hollow))
    return rocks.ink(c, "#8e8a80", slab * np.clip(.5 + .5 * mid, 0, .8))


CLIFFS = {1: (_comb, 10500, rocks.coast(seed=1, honey=1., sooty=.8, birds=.4)), 2: (_tooth, 11500, _scar),
          3: (_mouth, 12000, rocks.coast(seed=8, honey=.9, sooty=.9, birds=.4)), 4: (_steps, 10500, rocks.coast(seed=3, honey=.55, sooty=.9, birds=.9))}


@model("sol_sea_cliff_{:02d}", range(1, 5), dirt=.35, ground=None)
def sea_cliff(m, n):
    shape, count, paint = CLIFFS[n]
    rock = rocks.sculpt(m, _closed(shape, n), (-WIDE - .1, -LAND - .9, -3.6), (WIDE + .1, 3.95, 11.6), .11, count, paint, reach=2.6, wide=.4)
    top = lambda p: (p[:, 2] > HIGH - 1.6) & (np.abs(p[:, 0]) < WIDE - 1) & (p[:, 1] > 1.8 - LAND)
    life.scrub(m, life.perches(m, rock, (15, 12, 14, 13)[n - 1], top, .8, 1.)[0], high=(.5, 1.5))
    life.tufts(m, life.perches(m, rock, 70, top, .7, .4)[0], .36)
    if n == 4:
        life.scrub(m, life.perches(m, rock, 7, lambda p: (p[:, 2] > 2.7) & (p[:, 2] < 9) & (np.abs(p[:, 0]) < WIDE - 1) & (p[:, 1] < 2.7), .85, 1.5)[0], ("seagrape", "seagrape", "silver"), (.7, 1.3))
        life.tufts(m, life.perches(m, rock, 16, lambda p: (p[:, 2] > 2.7) & (p[:, 2] < 9) & (np.abs(p[:, 0]) < WIDE - 1) & (p[:, 1] < 2.7), .7, .5)[0], .3)
