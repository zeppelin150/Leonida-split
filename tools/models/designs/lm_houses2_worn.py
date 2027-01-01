"""Paint that has come off lapped boards in the places where it does come off: along the foot where the rain splashes, at the ends of a wall, under the
corners of sills, below a gutter that leaks. In the open it is rare. parts.walls.siding strews its chips by chance, which on a big pale wall looks like a
pattern; so here the boards are laid without any, and the bare places are laid over them board by board."""
import numpy as np

from parts import walls
from parts.wear import weathered
from shop.outline import span

CELL, CASING, OUT = .36, .13, .0016                       # how finely a bare place is drawn along a board; what windows keep for themselves; how far it lies out
SHOWS, LEAST = .5, .2                                     # from which fade on the picture of the chips shows anything, and what it has where nothing is bare


def boarded(m, shape, holes=(), tint="white", age=.4, cut=1.2, rise=.115, proud=.02, bare="#efe3cf", low=1.):
    """A wall of lapped boards as walls.siding lays it, with its bare places where weather and hands make them. low: how much its foot suffers, 0 under a porch."""
    walls.siding(m, shape, holes, tint=tint, rise=rise, proud=proud, age=0, cut=cut)
    if age > .1:                                            # new paint holds
        flaked(m, shape, holes, age, rise, proud, bare, low)


def _sills(holes):
    """The feet of the openings: a round-headed one comes in several pieces, one on the other, and only the lowest has a sill."""
    return [h for h in holes if not any(abs(o[3] - h[1]) < .02 and o[0] < h[2] and o[2] > h[0] for o in holes)]


def flaked(m, shape, holes, age, rise, proud, bare, low=1.):
    """The bare places alone. 2 triangles for every foot of board that shows some."""
    shape = np.asarray(shape, float)
    z0, z1 = shape[:, 1].min(), shape[:, 1].max()
    spots = np.array(_spots(m, shape, _sills(holes), age, low))
    shut = [(a - CASING, c - .04, b + CASING, d + CASING) for a, c, b, d in holes if b > a]
    found = []
    for z in np.arange(z0, z1 - rise * .9, rise):
        ends = _ends(shape, z + 1e-3, min(z + rise, z1 - 1e-3))
        if ends:
            found += _board(m, spots, ends, z, rise, proud, [h for h in shut if h[1] < z + rise and h[3] > z])
    if found:
        q, uv, fade = zip(*found)
        m.quads("chips", q, np.array(uv), tint=weathered(m, bare, .06), fade=np.clip(np.concatenate(fade), 0, 1))


def _ends(shape, low, high):
    """From where to where a board runs between two heights, or nothing where the wall is too narrow for one."""
    a, b = span(shape, low), span(shape, high)
    if a and b and min(a[1], b[1]) - max(a[0], b[0]) >= .3:
        return max(a[0], b[0]) + .02, min(a[1], b[1]) - .02
    return None


def _board(m, spots, ends, z, rise, proud, shut):
    """The pieces of one board that show something: their corners, how those lie on the picture of the chips, and how bare they are."""
    x, out = _stops(*ends, shut), []
    fade = _bare(spots, x, z + rise / 2) * m.dice.uniform(.8, 1.15) + m.dice.normal(0, .05, len(x))
    slide = m.dice.uniform(0, 5, 2)
    for a, b, p, q in zip(x, x[1:], fade, fade[1:]):
        if b - a > .03 and max(p, q) > SHOWS and not any(h[0] < (a + b) / 2 < h[2] for h in shut):
            out.append(([(a, -proud - OUT, z), (b, -proud - OUT, z), (b, -.004 - OUT, z + rise), (a, -.004 - OUT, z + rise)],
                        np.array([(a, z), (b, z), (b, z + rise), (a, z + rise)]) + slide, [p, q, q * .93, p * .93]))
    return out


def _stops(a, b, shut):
    """Where one board is cut: every foot or so, and at the casings of the openings."""
    even = np.linspace(a, b, max(2, round((b - a) / CELL)) + 1)
    return np.unique(np.concatenate([even, [v for h in shut for v in (h[0], h[2]) if a < v < b]]))


def _bare(spots, x, z):
    """How bare a board is at each x, for the picture of the chips: under SHOWS nothing is seen of it."""
    if not len(spots):
        return np.full(len(x), LEAST)
    sx, sz, rx, rz, much = spots.T
    far = ((x[:, None] - sx) / rx) ** 2 + ((z - sz) / rz) ** 2
    return LEAST + (much * np.clip(1.25 - far, 0, 1)).max(1)


def _spots(m, shape, holes, age, low):
    """Middle, half width, half height and strength of each bare place."""
    (x0, z0), (x1, z1) = shape.min(0), shape.max(0)
    wide, out = x1 - x0, []
    for _ in range(round(wide * age * low / 1.1)):
        out.append((m.rnd(x0, x1), z0 + m.rnd(-.05, .16), m.rnd(.35, 1.2), m.rnd(.13, .34), m.rnd(.42, .78)))
    for end in (x0, x1):
        for _ in range(1 + m.chance(age)):
            out.append((end, z0 + (z1 - z0) * m.rnd(0, .8) ** 1.3, m.rnd(.25, .8), m.rnd(.18, .5), m.rnd(.3, .5) + .3 * age))
    for a, c, b, d in holes:
        if c > z0 + .3 and m.chance(.35 + age):
            out.append((m.pick((a - .08, b + .08)), c - m.rnd(.16, .3), m.rnd(.2, .5), m.rnd(.14, .4), m.rnd(.35, .55) + .25 * age))
    for _ in range(round(wide * (z1 - z0) * age / 11)):
        out.append((m.rnd(x0, x1), m.rnd(z0, z1), m.rnd(.3, .7), m.rnd(.08, .2), m.rnd(.33, .45)))
    return out
