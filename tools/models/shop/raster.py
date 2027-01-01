"""The arithmetic behind quick.py, first half: which triangle is seen at each point. Compiled by numba. The other half is in paint.py.

Corners come as (x, y, 1) times their distance, so a triangle that passes behind the eye needs no cutting. Depth is kept as 1 / distance: more is nearer.
Everything here is written out in single numbers read straight from the big arrays: even looking at one row of an array costs more than the sum it is for.
"""
import math
from collections import namedtuple

import numpy as np
from numba import njit

NEW = dict(cache=True, fastmath=True, error_model="numpy")          # for what makes an array of its own
HOW = dict(NEW, _nrt=False)          # the rest keeps no count of who uses which array, or handing the scene from one to the next would take longer than the sums
IN = dict(HOW, forceinline=True)          # written into whatever calls it
NEAR = .04
FEW = 5          # how wide a triangle may be, in dots, for every dot of its box to be tried
LAG = .004          # backs of one-sided faces count as this much farther off, so where two parts touch the one that faces the eye is seen
BASE, PACKED, BUMPS, METAL, ROUGH, BUMP, ALPHA, TWO, SHINES, NUMBER, TELLY, GLOW = range(12)          # what a row of stuffs holds; GLOW is three wide
MASK, BLEND = 1, 2
OWN, ROOM = 1, 2          # what shines in its own colours, and the rooms that are lit at night
PLACE, WAY, UV, TINT = 0, 3, 6, 8          # where these begin in a row of corners
GROUND = -2          # in place of a triangle's number: bare ground, or the sea. -1 is the sky
Scene = namedtuple("Scene", "p uv tint t places corners stuff along up stuffs pixels at size light eye sun sun_map sun_frame domes dome_frames dome_light ground guess lamps dim rays level sea")
LINEAR = np.array([c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in np.arange(256) / 255.])
PLAIN = np.arange(256) / 255.


@njit(**IN)
def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


@njit(**IN)
def _unit(x, y, z):
    f = 1. / max(math.sqrt(x * x + y * y + z * z), 1e-12)
    return x * f, y * f, z * f


# which triangle ------------------------------------------------------------------------------------------------

@njit(**IN)
def _planes(s, q, k):
    """The triangle's area, and for each corner three numbers that give its share at any point of the picture."""
    i, j, l = s.t[k, 0], s.t[k, 1], s.t[k, 2]
    a, b, c = (q[i, 0], q[i, 1], q[i, 2]), (q[j, 0], q[j, 1], q[j, 2]), (q[l, 0], q[l, 1], q[l, 2])
    u = (b[1] * c[2] - b[2] * c[1], b[2] * c[0] - b[0] * c[2], b[0] * c[1] - b[1] * c[0])
    v = (c[1] * a[2] - c[2] * a[1], c[2] * a[0] - c[0] * a[2], c[0] * a[1] - c[1] * a[0])
    w = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    area = _dot(a, u)
    f = 1. / area if area != 0. else 0.
    return area, (u[0] * f, u[1] * f, u[2] * f), (v[0] * f, v[1] * f, v[2] * f), (w[0] * f, w[1] * f, w[2] * f)


@njit(**IN)
def _shares(u, v, w, x, y):
    """Each corner's share at a dot, divided by distance."""
    return u[0] * (x + .5) + u[1] * (y + .5) + u[2], v[0] * (x + .5) + v[1] * (y + .5) + v[2], w[0] * (x + .5) + w[1] * (y + .5) + w[2]


@njit(**IN)
def _box(s, q, k, wide, high):
    """The part of the picture a triangle can touch. Only what is in front of the eye counts."""
    x0, y0, x1, y1 = 1e30, 1e30, -1e30, -1e30
    for i in range(3):
        m, n = s.t[k, i], s.t[k, (i + 1) % 3]
        a, b = (q[m, 0], q[m, 1], q[m, 2]), (q[n, 0], q[n, 1], q[n, 2])
        if a[2] > NEAR:
            x, y = a[0] / a[2], a[1] / a[2]
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
        if (a[2] > NEAR) != (b[2] > NEAR):
            f = (NEAR - a[2]) / (b[2] - a[2])
            x, y = (a[0] + f * (b[0] - a[0])) / NEAR, (a[1] + f * (b[1] - a[1])) / NEAR
            x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    return _dots(x0, x1, wide), _dots(y0, y1, high)


@njit(**IN)
def _dots(low, high, side):
    """The first and the last dot whose middle lies between two places."""
    return int(math.ceil(max(low - .5, 0.))), int(math.floor(min(max(high - .5, -1.), side - 1.)))


@njit(**IN)
def _texel(s, image, u, v, level):
    """The four dots of a picture nearest to a place, and how far it lies between them."""
    w, h = max(s.size[image, 0] >> level, 1), max(s.size[image, 1] >> level, 1)
    x, y = (u - math.floor(u)) * w - .5, (v - math.floor(v)) * h - .5
    i, j = int(math.floor(x)), int(math.floor(y))
    fx, fy = x - i, y - j
    i0, i1, j0, j1 = i % w, (i + 1) % w, j % h, (j + 1) % h
    at = s.at[image, level]
    return at + 4 * (j0 * w + i0), at + 4 * (j0 * w + i1), at + 4 * (j1 * w + i0), at + 4 * (j1 * w + i1), fx, fy


@njit(**IN)
def _mix(table, px, d, k):
    """One channel of what _texel found, read through a table."""
    top = table[px[d[0] + k]] * (1 - d[4]) + table[px[d[1] + k]] * d[4]
    low = table[px[d[2] + k]] * (1 - d[4]) + table[px[d[3] + k]] * d[4]
    return top * (1 - d[5]) + low * d[5]


@njit(**IN)
def _holds(s, k, a, b, c, level):
    """Whether a cut-out has anything at this point."""
    i, j, l, f = s.t[k, 0], s.t[k, 1], s.t[k, 2], 1. / (a + b + c)
    u = (a * s.uv[i, 0] + b * s.uv[j, 0] + c * s.uv[l, 0]) * f
    v = (a * s.uv[i, 1] + b * s.uv[j, 1] + c * s.uv[l, 1]) * f
    fade = (a * s.tint[i, 3] + b * s.tint[j, 3] + c * s.tint[l, 3]) * f
    return _mix(PLAIN, s.pixels, _texel(s, int(s.stuffs[s.stuff[k], BASE]), u, v, level), 3) * fade > .5


@njit(**HOW)
def see(s, q, levels, deep, who):
    """Fills in the nearest solid triangle at every point."""
    high, wide = deep.shape
    for k in range(len(s.t)):
        kind = s.stuffs[s.stuff[k], ALPHA]
        if kind == BLEND:
            continue
        (x0, x1), (y0, y1) = _box(s, q, k, wide, high)
        if x0 > x1 or y0 > y1:
            continue
        area, u, v, w = _planes(s, q, k)
        if area != 0.:
            _paint(s, k, kind == MASK, levels[k], LAG if area > 0 and not s.stuffs[s.stuff[k], TWO] else 0., u, v, w, x0, x1, y0, y1, deep, who)


@njit(**IN)
def _within(gain, first, x0, x1):
    """Narrows a row of dots to those where a share isn't below zero: gain is what it grows by from dot to dot, first what it is at the dot called 0.
    Kept between the ends before it becomes a whole number, because a number too large for one makes a loop that never ends."""
    if gain > 0:
        return int(math.ceil(min(max(-first / gain - 1e-6, x0), x1 + 1.))), x1
    if gain < 0:
        return x0, int(math.floor(max(min(-first / gain + 1e-6, x1), x0 - 1.)))
    return (x0, x1) if first >= 0 else (1, 0)


@njit(**IN)
def _row(u, v, w, y, x0, x1):
    """The dots of one row that lie on a triangle, give or take the last."""
    for n in (u, v, w):
        x0, x1 = _within(n[0], n[0] * .5 + n[1] * (y + .5) + n[2], x0, x1)
    return x0, x1


@njit(**IN)
def _paint(s, k, cut, level, lag, u, v, w, x0, x1, y0, y1, deep, who):
    for y in range(y0, y1 + 1):
        first, last = _row(u, v, w, y, x0, x1) if x1 - x0 > FEW else (x0, x1)
        for x in range(first, last + 1):
            a, b, c = _shares(u, v, w, x, y)
            if ahead(a, b, c, deep[y, x] / (1 - lag * deep[y, x])) and not (cut and not _holds(s, k, a, b, c, level)):
                deep[y, x], who[y, x] = (a + b + c) / (1 + lag * (a + b + c)), k


@njit(**IN)
def ahead(a, b, c, deep):
    """Whether a dot with these shares lies on the triangle, in front of the eye and nearer than what is there."""
    return min(a, b, c) >= 0 and deep < a + b + c <= 1 / NEAR


@njit(**HOW)
def reach(p, rows):
    """How far everything stretches along two directions: the least of both, then the most of both."""
    x0, y0, x1, y1 = 1e30, 1e30, -1e30, -1e30
    for i in range(len(p)):
        x = p[i, 0] * rows[0, 0] + p[i, 1] * rows[0, 1] + p[i, 2] * rows[0, 2]
        y = p[i, 0] * rows[1, 0] + p[i, 1] * rows[1, 1] + p[i, 2] * rows[1, 2]
        x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    return x0, y0, x1, y1


@njit(**IN)
def _cast(s, f, k, i):
    """A corner on a light's map: across, down and how near to the light."""
    x, y, z = s.places[k, i, 0], s.places[k, i, 1], s.places[k, i, 2]
    return (f[0, 0] * x + f[0, 1] * y + f[0, 2] * z + f[0, 3], f[1, 0] * x + f[1, 1] * y + f[1, 2] * z + f[1, 3],
            f[2, 0] * x + f[2, 1] * y + f[2, 2] * z + f[2, 3])


@njit(**IN)
def _places(f, row, flat, k):
    """Where the three corners of a triangle lie across (row 0) or down (row 1) a light's map."""
    u, v, w, o = f[row, 0], f[row, 1], f[row, 2], f[row, 3]
    return (u * flat[0, k] + v * flat[1, k] + w * flat[2, k] + o, u * flat[3, k] + v * flat[4, k] + w * flat[5, k] + o,
            u * flat[6, k] + v * flat[7, k] + w * flat[8, k] + o)


@njit(**IN)
def _middle(a, b, c, less, more, last):
    """Whether the middle of any dot lies between the least and the most of three places, or within a hair of it."""
    return np.ceil(max(min(a, b, c) - less, last - last)) <= np.floor(min(max(a, b, c) - more, last))


@njit(**HOW)
def touching(flat, f, side, two, hit):
    """Strikes out the triangles that miss the middle of every dot on a light's map, as most small ones do, and those that turn their backs to the light
    unless they have two sides. flat has the corners number by number and everything stays in short numbers, so that sixteen go through at once."""
    less, more, last, flip = np.float32(.502), np.float32(.498), np.float32(side - 1), np.float32(1e-6)
    for k in range(len(hit)):
        a, b, c = _places(f, 0, flat, k)
        d, e, g = _places(f, 1, flat, k)
        hit[k] &= _middle(a, b, c, less, more, last) & _middle(d, e, g, less, more, last) & (((b - a) * (g - d) - (c - a) * (e - d) < flip) | two[k])


@njit(**HOW)
def heights(s, frame, hit, cut, out):
    """A map of what a far light sees: for every dot, how near to the light the first thing is. hit marks the triangles that count."""
    side = len(out)
    for k in range(len(s.t)):
        if not hit[k]:
            continue
        a, b, c = _cast(s, frame, k, 0), _cast(s, frame, k, 1), _cast(s, frame, k, 2)
        x0, x1 = _dots(min(a[0], b[0], c[0]), max(a[0], b[0], c[0]), side)
        y0, y1 = _dots(min(a[1], b[1], c[1]), max(a[1], b[1], c[1]), side)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if x0 <= x1 and y0 <= y1 and abs(area) >= 1e-12:
            _raise(s, k, cut and s.stuffs[s.stuff[k], ALPHA] == MASK, a, b, c, 1. / area, x0, x1, y0, y1, out)


@njit(**IN)
def _tried(s, k, cut, v0, v1, w0, w1, z0, z1, x0, x1, row):
    for x in range(x0, x1 + 1):
        v, w, z = v0 + v1 * x, w0 + w1 * x, z0 + z1 * x
        if min(v, w, 1 - v - w) >= -1e-7 and z > row[x] and (not cut or _holds(s, k, 1 - v - w, v, w, 1)):
            row[x] = z


@njit(**IN)
def _raise(s, k, cut, a, b, c, f, x0, x1, y0, y1, out):
    """Writes one triangle into the map, row by row."""
    v1, w1 = (c[1] - a[1]) * f, (a[1] - b[1]) * f
    z1 = v1 * (b[2] - a[2]) + w1 * (c[2] - a[2])
    for y in range(y0, y1 + 1):
        v0 = ((.5 - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y + .5 - a[1])) * f
        w0 = ((b[0] - a[0]) * (y + .5 - a[1]) - (.5 - a[0]) * (b[1] - a[1])) * f
        z0 = a[2] + v0 * (b[2] - a[2]) + w0 * (c[2] - a[2])
        if cut or x1 - x0 <= FEW:          # trying every dot of a short row is quicker than working out where it begins and ends
            _tried(s, k, cut, v0, v1, w0, w1, z0, z1, x0, x1, out[y])
        else:
            p0, p1 = _within(v1, v0, x0, x1)
            p0, p1 = _within(w1, w0, p0, p1)
            p0, p1 = _within(-v1 - w1, 1 - v0 - w0, p0, p1)
            for x in range(p0, p1 + 1):
                out[y, x] = max(out[y, x], z0 + z1 * x)
