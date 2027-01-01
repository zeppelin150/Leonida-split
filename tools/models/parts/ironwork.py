"""Iron by the piece, one pattern set down again and again as a foundry cast it: rails for the balconies, galleries and roofs of grand houses, hotels and halls.
screens.railing has straight bars and scrolls, porch_more.lacerail waves and hoops, fences.railings the ones with points that stand on the ground."""
import math

import numpy as np

from shop.mesh import Model
from shop.solids import lathe, sweep, tube

from .mouldings import blocks, walk

LOW, MID = .18, .8          # the two thin rails between which the pattern stands, as shares of the height


def castrail(m, path=3., high=1., z=0., style="lens", tint="black", posts=True, closed=False, plain=False):
    """A rail of cast iron with a pattern that repeats, along a path walked with the open air on the right, and a square post at each corner. style: lens, bows that
    cross and rolled bars round a slot, 730 triangles a metre; rings, hoops in rows over and under straight bars, 610; fans, rays that spread from the foot, 270.
    plain leaves out what one sees only from close by: 165, 245, 165. It follows a bow in straight pieces."""
    way = walk(path, z, closed)
    stops = [0., *way.corners, way.long]
    for a, b in zip(stops, stops[1:]):
        line, n = way.part(a, b), max(1, round((b - a) / STEPS[style]))
        for up, wide, thick in ((high - .022, .07, .044), (high * MID, .034, .022), (high * LOW, .034, .022), (.07, .04, .026)):
            sweep(m, "iron", [(-wide / 2, up - thick / 2), (wide / 2, up - thick / 2), (wide / 2, up + thick / 2), (-wide / 2, up + thick / 2)], line, smooth=len(line) > 2, cut=3., tint=tint)
        kit = Model("casting", 7)
        PATTERNS[style](kit, (b - a) / n, high, tint, plain, "flat" if len(line) > 2 else "none")
        m.place(kit, _chords(way, a, b, n), vary=.04)
    for s in stops[:len(stops) - bool(closed)] if posts else ():
        _post(m, *way.at(s), high + .1, way.turn(s), tint)


def _chords(way, a, b, n):
    """Where n straight pieces go between two distances of a path, each with its ends on those of its neighbours. In a bend they lie half way between the chord
    and the bow, so that they stay under the rails."""
    ends, mids = (np.array([way.at(s) for s in np.linspace(a + gap, b - gap, count)]) for gap, count in ((0, n + 1), ((b - a) / n / 2, n)))
    off = (mids - (ends[1:] + ends[:-1]) / 2) / 2
    ends[1:-1] += (off[1:] + off[:-1]) / 2
    return [(*(p + q) / 2, math.degrees(math.atan2(*(q - p)[1::-1]))) for p, q in zip(ends, ends[1:])]


def _post(m, x, y, z, high, turn, tint, w=.05):
    """A cast post with a plinth and a cap like a small roof. 44 triangles."""
    with m.at(x, y, z, turn=turn):
        for grow, low, top in ((.014, 0, .1), (0, .1, high - .07), (.018, high - .07, high - .04)):
            blocks(m, "iron", (-w - grow, -w - grow, low), (w + grow, w + grow, top), "klrftb" if grow else "klrf", tint)
        lathe(m, "iron", [(w * 1.3, high - .04), (w * .5, high), (0, high + .006)], seg=4, first=45, limit=20, tint=tint)


def bar(m, points, r=.008, y=0., tint="black", seg=3, end="none"):
    """A bar bent along flat points, x and z, in front of a wall or in the plane of a rail. 6 triangles for each piece."""
    p = np.asarray(points, float)
    tube(m, "iron", np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1), r, seg, end=end, tint=tint)


def coil(x, z, r, first, turns, n=7, tip=.3):
    """Flat points of a scroll that winds in round x, z: from r at the angle first to tip times r. turns below 0 wind the other way."""
    t = np.linspace(0, 1, n)
    a, out = np.radians(first + 360 * turns * t), r * (1 - (1 - tip) * t)
    return np.stack([x + out * np.cos(a), z + out * np.sin(a)], -1)


def ring(m, x, z, r, bar_=.007, n=8, y=0., tint="black"):
    """A hoop. 6 triangles for each of its n pieces."""
    a, b = np.linspace(0, 2 * np.pi, n + 1)[:, None], np.linspace(0, 2 * np.pi, 4)[None]
    out = np.stack(np.broadcast_arrays(np.cos(a) * np.cos(b), np.sin(b), np.sin(a) * np.cos(b)), -1)
    rim = np.stack([np.cos(a), 0 * a, np.sin(a)], -1)
    m.grid("iron", (x, y, z) + r * rim + bar_ * out, out, np.stack(np.broadcast_arrays(a * r, b * bar_), -1), tint=tint)


def knob(m, x, z, r=.026, tint="black"):
    """A cast bead on a bar. 8 triangles."""
    p = np.array([(x - r, 0, z), (x + r, 0, z), (x, -r, z), (x, r, z), (x, 0, z - r), (x, 0, z + r)])
    m.put("iron", p, [(0, 2, 5), (2, 1, 5), (1, 3, 5), (3, 0, 5), (2, 0, 4), (1, 2, 4), (3, 1, 4), (0, 3, 4)], tint=tint)


def _lens(kit, wide, high, tint, plain, end):
    """Two bows that cross at their tips, half a slot on either side of them held by a bar that rolls up over and under it, and a chain of long diamonds on top."""
    half, mid, tall, over, top = wide / 2, high * (LOW + MID) / 2, high * (MID - LOW) / 2, high * (MID + .98) / 2, high * .97
    t, slot = np.linspace(-1.5, 1.5, 5), tall - (.0 if plain else .13)
    for s in (-1, 1):
        bar(kit, np.stack([s * .07 * (1 - t ** 2 * .8), mid + t * tall / 1.5], -1), .0145, .0012 * s, tint, end=end)
        x = s * (half - .078)
        blocks(kit, "iron", (x - .009, -.01, mid - slot), (x + .009, .01, mid + slot), "klrf" if plain else "klrftb", tint)
        _diamond(kit, s, half, over, top - over - .01, tint, plain, end)
        if not plain:
            _rolled(kit, s, half, mid, tall, slot, tint, "kftb" + "lr" * (end == "flat"))
    if not plain:
        ring(kit, 0, over, .036, .012, 6, tint=tint)
        for k in range(3):
            knob(kit, ((k + .5) / 3 - .5) * wide, high * LOW - .055, .032, tint)


def _diamond(kit, s, half, z, reach, tint, plain, end):
    """One side of a long diamond between two rails: two bars to the hoop in its middle, or a single one right across, which the other side crosses."""
    for v in (1,) if plain else (-1, 1):
        bar(kit, [(s * half, z + v * reach), (-s * half, z - v * reach) if plain else (s * .029, z + v * .009)], .013, .0012 * s * plain, tint, end=end)


def _rolled(kit, s, half, mid, tall, slot, tint, faces):
    """The bar on one side of a slot, rolled up at both ends, the beads that tie them together, and the slot's own ends as far as the next piece."""
    roll = coil(.056 - .112, tall - .068, .056, 180, -1.05, 6)
    bar(kit, np.concatenate([roll[::-1], roll * (1, -1)]) * (-s, 1) + (s * (half - .224), mid), .0145, 0, tint, end="flat")
    for v in (-1, 1):
        knob(kit, s * (half - .095), mid + v * slot * .72, .026, tint)
        x, z = np.sort([s * (half - .087), s * half]), mid + v * (slot - .009)
        blocks(kit, "iron", (x[0], -.009, z - .009), (x[1], .009, z + .009), faces, tint)


def _rings(kit, wide, high, tint, plain, end):
    """Straight bars, and a hoop to each pair of them in the two narrow rows over and under them."""
    low, mid, top = high * LOW, high * MID, high * .97
    for x in np.array([-.25, .25]) * wide:
        blocks(kit, "iron", (x - .008, -.008, low), (x + .008, .008, mid), "klrf", tint)
        if not plain:
            knob(kit, x, (low + mid) / 2, .024, tint)
    ring(kit, 0, (top + mid) / 2, (top - mid) / 2 - .012, .009, 8 if plain else 12, tint=tint)
    if not plain:
        knob(kit, 0, (top + mid) / 2, .03, tint)
        ring(kit, 0, (low + .07) / 2, (low - .07) / 2 - .012, .008, 9, tint=tint)


def _fans(kit, wide, high, tint, plain, end):
    """Rays that spread from the middle of the foot rail to the rail above and to those of the next piece, which they meet in a bead."""
    low, mid, half = high * LOW, high * MID, wide / 2
    for a in np.radians(np.linspace(18, 162, 5 if plain else 7)):
        c, s = math.cos(a), math.sin(a)
        far = min(half / max(abs(c), 1e-6), (mid - low) / s)
        bar(kit, [(c * .07, low + s * .07), (c * far, low + s * far)], .009, 0, tint)
        if c > 0 and s * far < mid - low - .02:
            knob(kit, half, low + s * far, .02, tint)
    for r, n in ((.07, 4),) if plain else ((.07, 5), (half * .62, 8)):
        bar(kit, coil(0, low, r, 0, .5, n + 1, 1.), .011, .0015, tint)
    for x in (-half / 2, half / 2):
        bar(kit, [(x - half / 2, mid), (x, high * .97), (x + half / 2, mid)], .009, 0, tint)


STEPS = dict(lens=.5, rings=.28, fans=.62)
PATTERNS = dict(lens=_lens, rings=_rings, fans=_fans)
