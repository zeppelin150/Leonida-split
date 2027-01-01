"""The arithmetic behind quick.py, second half: how much light reaches a point and what colour that makes.

Numba keeps what it has compiled and only looks at this file to see whether it is still good. After a change in raster.py, heaven.py or views.py, throw
shop/__pycache__ away.
"""
import math

import numpy as np
from numba import njit

from .heaven import chance, jitter
from .raster import (BASE, BUMP, BUMPS, GLOW, GROUND, HOW, IN, LINEAR, METAL, NEW, NUMBER, OWN, PACKED, PLACE, PLAIN, ROUGH, SHINES, TELLY, TINT, TWO, UV, WAY, _box, _dot, _mix, _planes,
                     _shares, _texel, _unit, ahead)
from .views import BRIGHT, SKY

(Z0, LOW), (Z1, MIDDLE), (Z2, HIGH) = SKY


@njit(**IN)
def _along(f, k, row, p):
    """One row of light k's frame, for a point."""
    return f[k, row, 0] * p[0] + f[k, row, 1] * p[1] + f[k, row, 2] * p[2] + f[k, row, 3]


@njit(**IN)
def _open(maps, f, k, p, slack, jx, jy):
    """1 if light k sees a point, 0 if not. Outside its map nothing is in the way."""
    x, y = _along(f, k, 0, p) + jx, _along(f, k, 1, p) + jy
    if x < 0 or y < 0 or x >= maps.shape[2] or y >= maps.shape[1]:
        return 1.
    return 1. if maps[k, int(y), int(x)] <= _along(f, k, 2, p) + slack else 0.


@njit(**IN)
def _lit(s, p, n, x, y):
    """How much of the sun a point sees: four looks at its map, spread a little."""
    step, c = s.sun_frame[0, 3, 0], chance(x, y, 1)
    lift = step * (1.2 + 1.5 * (1 - abs(_dot(n, s.sun))))
    at = (p[0] + n[0] * lift, p[1] + n[1] * lift, p[2] + n[2] * lift)
    sees = 0.
    for k in range(4):
        sees += _open(s.sun_map, s.sun_frame, 0, at, step * 1.5, jitter(c, 2 * k, 2.4), jitter(c, 2 * k + 1, 2.4))
    return sees / 4


@njit(**IN)
def _sky_light(s, p, n, x, y, every):
    """Light from the sky where nothing is in the way, and how open the point is, from one in so many of the directions. Each dot asks others than its neighbours."""
    r = g = b = free = 0.
    count, c = len(s.domes), chance(x, y, 2)
    for k in range((x % 3 + 3 * (y % (every // 3))) % every, count, every):
        step, j = s.dome_frames[k, 3, 0], (k // every) % 5
        at = (p[0] + n[0] * step * 1.5, p[1] + n[1] * step * 1.5, p[2] + n[2] * step * 1.5)
        sees = _open(s.domes, s.dome_frames, k, at, step * 1.5, jitter(c, 2 * j, 3.), jitter(c, 2 * j + 1, 3.))
        free += sees
        facing = max(n[0] * s.dome_light[k, 0] + n[1] * s.dome_light[k, 1] + n[2] * s.dome_light[k, 2], 0.) * sees
        r, g, b = r + s.dome_light[k, 3] * facing, g + s.dome_light[k, 4] * facing, b + s.dome_light[k, 5] * facing
    many = 2. * every / count
    return r * many * s.guess[0], g * many * s.guess[0], b * many * s.guess[0], free * every / count


@njit(**IN)
def sky(z):
    """The sky's colour by how high one looks."""
    a, b, f = (LOW, MIDDLE, max(z, 0.) / Z1) if z < Z1 else (MIDDLE, HIGH, min((z - Z1) / (Z2 - Z1), 1.))
    return BRIGHT * (a[0] + (b[0] - a[0]) * f), BRIGHT * (a[1] + (b[1] - a[1]) * f), BRIGHT * (a[2] + (b[2] - a[2]) * f)


@njit(**IN)
def _shine(rough, facing):
    """How strongly a surface mirrors its surroundings: what to multiply its own shine by, and what to add."""
    a, b = 1 - rough, .0425 - .0275 * rough
    low = min(a * a, 2. ** (-9.28 * facing)) * a + b
    return max(-1.04 * low + 1.04 - .572 * rough, 0.), max(1.04 * low - .04 + .022 * rough, 0.)


SHUT, ROOM = .6, (.3, -.05)          # the less of the sky a place sees, below this much of it, the more it is in a room, where light goes round and reaches floors as well as ceilings


@njit(**IN)
def _glint(n, v, l, rough):
    """The sun's own spot on a surface."""
    h = _unit(v[0] + l[0], v[1] + l[1], v[2] + l[2])
    nh, nl, nv = max(_dot(n, h), 1e-4), max(_dot(n, l), 0.), max(_dot(n, v), 1e-3)
    a = max(rough * rough, .03)
    d, k = a * a / (math.pi * ((nh * a * a - nh) * nh + 1) ** 2), a / 2
    return d / (4 * (nl * (1 - k) + k) * (nv * (1 - k) + k)) * nl


@njit(**IN)
def _tone(colour, sun, above, below, own, mirror, spot, hollow, metal):
    """One of red, green and blue: dull light from sun, sky and ground, then what the surface mirrors, then the sun's spot."""
    return colour * (1 - metal) * (sun + (above + below) * hollow) + own * mirror + spot


@njit(**IN)
def _lamps(s, p, n, v, rough):
    """What the lamps of the models throw on a point at night, and their spots on it. Nothing stands in their way, just as in the walkthrough."""
    r = g = b = u = w = q = 0.
    for k in range(len(s.lamps)):
        to = (s.lamps[k, 0] - p[0], s.lamps[k, 1] - p[1], s.lamps[k, 2] - p[2])
        far = math.sqrt(_dot(to, to))
        if far < s.lamps[k, 3] and _dot(n, to) > 0:
            l, part = _unit(to[0], to[1], to[2]), far / s.lamps[k, 3]
            fall = (1 - part ** 4) ** 2 * max(far, .05) ** -1.4
            dull, spot = fall * _dot(n, l), fall * _glint(n, v, l, rough) * .4 * math.pi
            r, g, b = r + s.lamps[k, 4] * dull, g + s.lamps[k, 5] * dull, b + s.lamps[k, 6] * dull
            u, w, q = u + s.lamps[k, 4] * spot, w + s.lamps[k, 5] * spot, q + s.lamps[k, 6] * spot
    return r, g, b, u, w, q


@njit(**IN)
def light(s, p, n, flat, v, colour, rough, metal, hollow, x, y, heaven):
    """What leaves a surface towards the eye. heaven is what _sky_light found there."""
    sun = _lit(s, p, flat, x, y) if _dot(flat, s.sun) > 0 else 0.
    r, g, b, free = heaven
    dull = max(_dot(n, s.sun), 0.) * sun / math.pi
    shut = (1 - min(free / SHUT, 1.)) ** 2
    below = (1 - shut) * ((.5 - .5 * n[2]) * (s.guess[1] + s.guess[2] * free) + s.guess[3]) + shut * (ROOM[0] + ROOM[1] * n[2])
    nv = max(_dot(n, v), 0.)
    up = 2 * nv * n[2] - v[2]
    mirror = sky(up) if up > 0 else (s.ground[0] / s.dim[0], s.ground[1] / s.dim[1], s.ground[2] / s.dim[2])
    share, more = _shine(rough, nv)
    spot, seen = _glint(n, v, s.sun, rough) * sun, .15 + .85 * free
    own = .04 * (1 - metal)
    f0, f1, f2 = own + colour[0] * metal, own + colour[1] * metal, own + colour[2] * metal
    lit = _lamps(s, p, n, v, rough)
    return (_tone(colour[0], s.light[0] * dull + lit[0], r, s.ground[0] * below, (f0 * share + more) * seen, mirror[0] * s.dim[0], f0 * (spot * s.light[0] + lit[3]), hollow, metal),
            _tone(colour[1], s.light[1] * dull + lit[1], g, s.ground[1] * below, (f1 * share + more) * seen, mirror[1] * s.dim[1], f1 * (spot * s.light[1] + lit[4]), hollow, metal),
            _tone(colour[2], s.light[2] * dull + lit[2], b, s.ground[2] * below, (f2 * share + more) * seen, mirror[2] * s.dim[2], f2 * (spot * s.light[2] + lit[5]), hollow, metal))


# what a triangle looks like at one point ------------------------------------------------------------------------

@njit(**IN)
def _level(s, image, run):
    """Which of a picture's smaller copies to read. run is how much of it passes from one dot to the next, as an area squared."""
    far = run * float(s.size[image, 0]) * s.size[image, 0] * s.size[image, 1] * s.size[image, 1]
    return min(max((math.frexp(far)[1] + 1) >> 2, 0), s.size[image, 2] - 1)          # a quarter of the logarithm, to the nearest whole number


@njit(**IN)
def _bent(s, k, n, image, u, v, level, scale):
    """The normal after the picture's own bumps."""
    d, t, w = _texel(s, image, u, v, level), s.along, s.up
    a, b = (2 * _mix(PLAIN, s.pixels, d, 0) - 1) * scale, (2 * _mix(PLAIN, s.pixels, d, 1) - 1) * scale
    c = max(2 * _mix(PLAIN, s.pixels, d, 2) - 1, .05)
    return _unit(t[k, 0] * a + w[k, 0] * b + n[0] * c, t[k, 1] * a + w[k, 1] * b + n[1] * c, t[k, 2] * a + w[k, 2] * b + n[2] * c)


@njit(**IN)
def _blend(s, k, b, c):
    """Column c of the corners at a point of triangle k."""
    return s.corners[k, 0, c] * b[0] + s.corners[k, 1, c] * b[1] + s.corners[k, 2, c] * b[2]


@njit(**IN)
def _three(s, k, b, c):
    return _blend(s, k, b, c), _blend(s, k, b, c + 1), _blend(s, k, b, c + 2)


@njit(**IN)
def _where(s, k, b):
    """Place, normal and way to the eye at a point of triangle k. Both sides of a leaf face whoever looks."""
    p, n = _three(s, k, b, PLACE), _three(s, k, b, WAY)
    n = _unit(n[0], n[1], n[2])
    v = _unit(s.eye[0] - p[0], s.eye[1] - p[1], s.eye[2] - p[2])
    if s.stuffs[s.stuff[k], TWO] and _dot(n, v) < 0:
        n = (-n[0], -n[1], -n[2])
    return p, n, v


@njit(**IN)
def _glow(s, kind, colour, number):
    """What a stuff shines by itself. A room behind a window is lit or dark by the number in its corners: the same sums as in the walkthrough's rooms.gdshader."""
    m, how = s.stuffs, s.stuffs[kind, SHINES]
    g = (m[kind, GLOW], m[kind, GLOW + 1], m[kind, GLOW + 2])
    if how == 0:
        return g
    if how == OWN:
        return colour[0] * g[0], colour[1] * g[1], colour[2] * g[2]
    own = number * 13.7 + m[kind, NUMBER]
    own -= math.floor(own)
    if own < .52:
        return 0., 0., 0.
    if own > m[kind, TELLY]:
        g = (.42, .6, 1.)
    f = 2.5 + 3.5 * own
    r, t, c = (colour[0] + .004) * g[0] * f, (colour[1] + .004) * g[1] * f, (colour[2] + .004) * g[2] * f
    f = 1.23 / (1 + .5 * max(r, t, c))
    return r * f, t * f, c * f


@njit(**IN)
def look(s, k, b, run, x, y, found, spots):
    """Light and cover of triangle k where its corners have the shares b. Where it covers nothing its light isn't worked out."""
    kind, m = s.stuff[k], s.stuffs
    image, colour, clear = int(m[kind, BASE]), _three(s, k, b, TINT), _blend(s, k, b, TINT + 3)
    u, w, number = _blend(s, k, b, UV), _blend(s, k, b, UV + 1), clear
    if image >= 0:
        d = _texel(s, image, u, w, _level(s, image, run))
        colour = (colour[0] * _mix(LINEAR, s.pixels, d, 0), colour[1] * _mix(LINEAR, s.pixels, d, 1), colour[2] * _mix(LINEAR, s.pixels, d, 2))
        clear *= _mix(PLAIN, s.pixels, d, 3)
    if clear < .004:
        return 0., 0., 0., 0.
    p, flat, v = _where(s, k, b)
    hollow, rough, metal, n = 1., m[kind, ROUGH], m[kind, METAL], flat
    if image >= 0:
        image = int(m[kind, PACKED])
        d = _texel(s, image, u, w, _level(s, image, run))
        hollow, rough, metal, image = _mix(PLAIN, s.pixels, d, 0), rough * _mix(PLAIN, s.pixels, d, 1), metal * _mix(PLAIN, s.pixels, d, 2), int(m[kind, BUMPS])
        n = _bent(s, k, flat, image, u, w, _level(s, image, run), m[kind, BUMP])
    r, g, c = light(s, p, n, flat, v, colour, min(max(rough, .05), 1.), metal, hollow, x, y, _heaven(s, p, flat, x, y, found, spots))
    shine = _glow(s, kind, colour, number)
    return r + shine[0], g + shine[1], c + shine[2], clear


@njit(**IN)
def _run(a0, a1, a2, u, v, w, a, b, c):
    """How fast a corner value changes from one dot to the next, across and down, squared and added."""
    f = 1. / (a + b + c)
    here = (a0 * a + a1 * b + a2 * c) * f
    x = (a0 * u[0] + a1 * v[0] + a2 * w[0] - here * (u[0] + v[0] + w[0])) * f
    y = (a0 * u[1] + a1 * v[1] + a2 * w[1] - here * (u[1] + v[1] + w[1])) * f
    return x * x + y * y


@njit(**IN)
def _at(s, k, u, v, w, x, y, wide, found, spots):
    """Triangle k at a dot that stands for wide dots across."""
    a, b, c = _shares(u, v, w, x, y)
    f, z = 1. / (a + b + c), s.corners
    du = _run(z[k, 0, UV], z[k, 1, UV], z[k, 2, UV], u, v, w, a, b, c)
    dv = _run(z[k, 0, UV + 1], z[k, 1, UV + 1], z[k, 2, UV + 1], u, v, w, a, b, c)
    return look(s, k, (a * f, b * f, c * f), du * dv * wide ** 4, x, y, found, spots)


@njit(**HOW)
def survey(s, q, who, spots):
    """For every point of the picture where it lies and which way it faces, in six sheets. Where there is only sky it faces nowhere."""
    for y in range(spots.shape[1]):
        for x in range(spots.shape[2]):
            k = who[2 * y, 2 * x]
            if k != -1:
                p, n = _spot(s, q, k, 2 * x, 2 * y)
                spots[0, y, x], spots[1, y, x], spots[2, y, x], spots[3, y, x], spots[4, y, x], spots[5, y, x] = p[0], p[1], p[2], n[0], n[1], n[2]


@njit(**IN)
def _spot(s, q, k, x, y):
    """Where a dot lies, and which way it faces."""
    if k == GROUND:
        return _below(s, _way(s, x, y)), (0., 0., 1.)
    _, u, v, w = _planes(s, q, k)
    a, b, c = _shares(u, v, w, x, y)
    f = 1. / (a + b + c)
    return _where(s, k, (a * f, b * f, c * f))[:2]


@njit(**IN)
def _heaven(s, p, n, x, y, found, spots):
    """The sky's light at a dot: the survey's, if it was made on this surface."""
    j, i = y >> 1, x >> 1
    off = (spots[0, j, i] - p[0]) * n[0] + (spots[1, j, i] - p[1]) * n[1] + (spots[2, j, i] - p[2]) * n[2]
    if found[4, j, i] > 0 and abs(off) < .015 and spots[3, j, i] * n[0] + spots[4, j, i] * n[1] + spots[5, j, i] * n[2] > .85:
        return found[0, j, i], found[1, j, i], found[2, j, i], found[3, j, i]
    return _sky_light(s, p, n, x, y, 12)


@njit(**HOW)
def fill(s, q, who, found, spots, out, holes):
    """Colours every point where see() found something. Four dots make a point of the picture, and those on one triangle share one answer."""
    for y in range(0, who.shape[0], 2):
        for x in range(0, who.shape[1], 2):
            alike = who[y, x] == who[y, x + 1] == who[y + 1, x] == who[y + 1, x + 1]
            for i in range(4):
                v, u, j = y + (i >> 1), x + (i & 1), _twin(who, x, y, i)
                if j < i:
                    for c in range(3):
                        out[v, u, c] = out[y + (j >> 1), x + (j & 1), c]
                else:
                    _dab(s, q, who, found, spots, out, holes, u, v, 2. if alike else 1.4)


@njit(**IN)
def _twin(who, x, y, i):
    """The first of the four dots that is on the same triangle as dot i."""
    for j in range(i):
        if who[y + (j >> 1), x + (j & 1)] == who[y + (i >> 1), x + (i & 1)]:
            return j
    return i


@njit(**IN)
def _dab(s, q, who, found, spots, out, holes, x, y, wide):
    """One dot. The back of a one-sided face comes out magenta: in the game it is a hole."""
    k = who[y, x]
    if k < 0:
        out[y, x, 0], out[y, x, 1], out[y, x, 2] = _outside(s, k, x, y, found, spots)
        return
    area, u, v, w = _planes(s, q, k)
    if holes and area > 0 and not s.stuffs[s.stuff[k], TWO]:
        out[y, x, 0], out[y, x, 1], out[y, x, 2] = 3., 0., 3.
    else:
        out[y, x, 0], out[y, x, 1], out[y, x, 2], _ = _at(s, k, u, v, w, x, y, wide, found, spots)


@njit(**HOW)
def glaze(s, q, order, deep, found, spots, out):
    """Lays what can be seen through over the rest, the farthest first."""
    high, wide = deep.shape
    for k in order:
        (x0, x1), (y0, y1) = _box(s, q, k, wide, high)
        area, u, v, w = _planes(s, q, k)
        if area == 0. or (area > 0 and not s.stuffs[s.stuff[k], TWO]):
            continue
        for y in range(y0 & -2, y1 + 1, 2):
            for x in range(x0 & -2, x1 + 1, 2):
                _over(s, k, u, v, w, x, y, deep, found, spots, out)


@njit(**IN)
def _over(s, k, u, v, w, x, y, deep, found, spots, out):
    """Four dots again. Those it covers share the answer found at the first of them."""
    sees, first = 0, -1
    for i in range(3, -1, -1):
        a, b, c = _shares(u, v, w, x + (i & 1), y + (i >> 1))
        if ahead(a, b, c, deep[y + (i >> 1), x + (i & 1)]):
            sees, first = sees | 1 << i, i
    if first < 0:
        return
    r, g, t, clear = _at(s, k, u, v, w, x + (first & 1), y + (first >> 1), 2. if sees == 15 else 1.4, found, spots)
    for i in range(4 if clear > 0 else 0):
        if sees >> i & 1:
            j, l = y + (i >> 1), x + (i & 1)
            out[j, l, 0], out[j, l, 1], out[j, l, 2] = (out[j, l, 0] * (1 - clear) + r * clear, out[j, l, 1] * (1 - clear) + g * clear,
                                                        out[j, l, 2] * (1 - clear) + t * clear)


@njit(**IN)
def _way(s, x, y):
    """Which way one looks through a dot."""
    u, v = x + .5, y + .5
    return s.rays[0, 0] * u + s.rays[0, 1] * v + s.rays[0, 2], s.rays[1, 0] * u + s.rays[1, 1] * v + s.rays[1, 2], s.rays[2, 0] * u + s.rays[2, 1] * v + s.rays[2, 2]


@njit(**IN)
def _below(s, d):
    """Where a look meets the ground."""
    far = (s.level - s.eye[2]) / d[2]
    return s.eye[0] + d[0] * far, s.eye[1] + d[1] * far, s.level


@njit(**HOW)
def beyond(s, hole, deep, who):
    """Marks the dots where bare ground or the sea at s.level lies nearer than whatever has been drawn."""
    down = s.level - s.eye[2]
    for y in range(deep.shape[0] if down != 0 else 0):
        for x in range(deep.shape[1]):
            d = _way(s, x, y)
            if d[2] / down > deep[y, x] and not _inside(hole, _below(s, d)):
                deep[y, x], who[y, x] = d[2] / down, GROUND


@njit(**IN)
def _inside(hole, p):
    return hole[0] < p[0] < hole[2] and hole[1] < p[1] < hole[3]


@njit(**IN)
def _outside(s, k, x, y, found, spots):
    """Bare ground, sea or sky at a dot."""
    d = _way(s, x, y)
    back, up = _unit(-d[0], -d[1], -d[2]), (0., 0., 1.)
    if k == GROUND:
        p, colour, rough = _below(s, d), (.03, .12, .13) if s.sea else (.3, .27, .2), .12 if s.sea else .95
        return light(s, p, up, up, back, colour, rough, 0., 1., x, y, _heaven(s, p, up, x, y, found, spots))
    r, g, b = sky(-back[2])
    return r * s.dim[0], g * s.dim[1], b * s.dim[2]


# film ----------------------------------------------------------------------------------------------------------

@njit(**NEW)
def gathered(out):
    """Four dots to one point. Very bright ones count for less, or their edges would stay jagged."""
    small = np.empty((out.shape[0] // 2, out.shape[1] // 2, 3), np.float32)
    for y in range(small.shape[0]):
        for x in range(small.shape[1]):
            r = g = b = many = 0.
            for i in range(4):
                u, v = 2 * y + (i >> 1), 2 * x + (i & 1)
                f = 1. / (1. + max(out[u, v, 0], out[u, v, 1], out[u, v, 2]))
                r, g, b, many = r + out[u, v, 0] * f, g + out[u, v, 1] * f, b + out[u, v, 2] * f, many + f
            small[y, x, 0], small[y, x, 1], small[y, x, 2] = r / many, g / many, b / many
    return small


@njit(**IN)
def _step(v, side):
    """Where a brightness falls in the film table, as a whole step and a part of one."""
    x = min(max((math.log2(max(v, 1e-9)) + 12) / 19 * (side - 1), 0.), side - 1.001)
    return int(x), x - int(x)


@njit(**HOW)
def develop(out, gain, film):
    """Scene light to what the screen shows, read from a table of Blender's own film."""
    side = film.shape[0]
    for y in range(out.shape[0]):
        for x in range(out.shape[1]):
            i, a = _step(out[y, x, 0] * gain, side)
            j, b = _step(out[y, x, 1] * gain, side)
            k, c = _step(out[y, x, 2] * gain, side)
            for v in range(3):
                near = (film[k, j, i, v] * (1 - a) + film[k, j, i + 1, v] * a) * (1 - b) + (film[k, j + 1, i, v] * (1 - a) + film[k, j + 1, i + 1, v] * a) * b
                far = (film[k + 1, j, i, v] * (1 - a) + film[k + 1, j, i + 1, v] * a) * (1 - b) + (film[k + 1, j + 1, i, v] * (1 - a) + film[k + 1, j + 1, i + 1, v] * a) * b
                out[y, x, v] = near * (1 - c) + far * c
