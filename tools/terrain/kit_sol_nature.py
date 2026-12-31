"""Rock and water on Islas del Sol: the rock bridge, the swim-in cave, the sea cliffs and the tide pools.

Limestone, pale and pitted, darker and undercut where the sea works at it. +Y is the side toward
the open ocean, and the height zero is the sea.
"""
import math

from kit_rock import blend, jig

CHALK, WARM, SHADE, WET, SCRUB = (.62, .58, .48), (.52, .46, .36), (.30, .28, .24), (.17, .17, .16), (.24, .30, .12)
LIT = (.70, .68, .58)


def limestone(z, n, high=11.0):
    """Colour of a rock face by height: wet and dark at the water, pale above, some scrub near the top."""
    if z < .9:
        return WET if z < .2 else blend(WET, SHADE, .6)
    base = blend(WARM, CHALK, min(z / high, 1))
    return blend(base, (SHADE, LIT, base, WARM)[n % 4], .28)


def mossy(x, y, n=0):
    """Whether scrub grows at a spot on top of the rock: in patches, not in squares."""
    return math.sin(x * .31 + n) + math.sin(y * .37 + x * .13 + n * 2) + jig(round(x), round(y), n) * .7 > -.25


def sheet(b, rows, paint, closed=False):
    """Skins a grid of points. paint(r, c, middle) gives a colour, or None to leave a hole."""
    for r, (low, high) in enumerate(zip(rows, rows[1:])):
        count = len(low) if closed else len(low) - 1
        for c in range(count):
            d = (c + 1) % len(low)
            ring = (low[c], low[d], high[d], high[c])
            middle = [sum(p[i] for p in ring) / 4 for i in range(3)]
            colour = paint(r, c, middle)
            if colour:
                b.face(colour, *ring)


# ---- cliffs ----

def sea_cliff(b, w, d, h, n):
    """A stretch of cliff: ribs and cracks down the face, a notch the waves have cut, scrub along the top."""
    levels = (-3.5, -.6, .3, 1.5, 2.6, h * .42, h * .6, h * .78, h * .92, h)
    push = (.5, .1, -1.5, -1.3, .3, .55, .25, .5, -.1, -.9)
    count, rows = 10, []
    for k, (z, out) in enumerate(zip(levels, push)):
        rows.append([(-w / 2 + w * i / count, d / 2 - 1.6 + out + jig(i, n, 3) * .75 + jig(i, k, n) * .45, z + (jig(i, n) * .5 if k > 4 else 0)) for i in range(count + 1)])
    rows.append([(x, -d / 2, z - .5 + jig(i, n, 8) * .3) for i, (x, _, z) in enumerate(rows[-1])])
    sheet(b, rows, lambda r, c, m: SCRUB if r == len(rows) - 2 else limestone(m[2], r * 5 + c * 3 + n, h))


# ---- the rock bridge ----

def rock_window(b, w, d, h, n):
    """An arch of rock under the road, wide enough to see the pale water on one side from the dark water on the other."""
    half, slices = w / 2, 11
    arcs, tops = [], []
    for k in range(slices):
        t = k / (slices - 1) * 2 - 1
        y, end = t * d / 2, max(abs(t) - .58, 0) / .42
        crown, top = h * (.72 - .16 * end), h - .35 - 3.6 * end ** 1.3
        arc = []
        for i in range(17):
            a = math.pi * i / 16
            x = -math.cos(a) * half * .64 * (1 + .05 * jig(i, k))
            arc.append((x + jig(k, i, 2) * .3, y + jig(i, k, 5) * .5 * end, -2.0 + (crown + 2.0) * math.sin(a) ** .62 + jig(i, k, 7) * .22))
        arcs.append(arc)
        tops.append([(-half + w * i / 16, y + jig(i, k, 4) * .7 * end, top + jig(i, k, 6) * (.12 + .5 * end)) for i in range(17)])
    sheet(b, arcs, lambda r, c, m: blend(limestone(m[2], r * 3 + c, h), SHADE, .35))
    sheet(b, tops, lambda r, c, m: blend(SCRUB, WARM, .3 + .2 * jig(r, c)) if mossy(m[0], m[1]) else limestone(h * .9, r + c, h))
    for k in (0, slices - 1):
        sheet(b, [arcs[k], [tuple((p + q) / 2 for p, q in zip(lo, hi)) for lo, hi in zip(arcs[k], tops[k])], tops[k]], lambda r, c, m: limestone(m[2], r * 5 + c, h))


# ---- the swim-in cave ----

DOORS = ((.35, 4.4), (2.5, 3.6), (4.45, 4.0))          # where the ways in are: angle, half width
SKYLIGHTS = ((-4.0, 3.0, 2.4), (5.5, -1.5, 1.9), (-1.0, -6.0, 1.5))          # holes in the roof: east, north, radius


def dome(w, d, h, base, wild, seed):
    """Rows of a rough dome from under the water to the top, closer together near the top so that it doesn't end in a fan."""
    rows, around = [], 64
    for k, t in enumerate([*(k / 20 for k in range(20)), .975, .99, .997, .9995, 1.0]):
        up = base + (h - base) * math.sin(t * math.pi / 2) ** .8
        wide = max(math.cos(t * math.pi / 2), 0) ** .38 * (1 - .10 * math.exp(-((up - .6) / 1.1) ** 2))          # undercut at the waterline
        rows.append([(math.cos(a) * w * wide * (1 + wild * jig(i, k, seed)), math.sin(a) * d * wide * (1 + wild * jig(k, i, seed)), up + jig(i, k, seed + 3) * wild * 6 * (1 - t * .6)) for i, a in ((i, i * math.tau / around) for i in range(around))])
    return rows


def in_a_door(x, y, z, reach):
    a, r = math.atan2(y, x) % math.tau, math.hypot(x, y)
    return z < reach and any(abs(math.sin(a - at)) * r < half and math.cos(a - at) > 0 for at, half in DOORS)


def under_the_sky(x, y, grow=1.0):
    return any(math.dist((x, y), hole[:2]) < hole[2] * grow for hole in SKYLIGHTS)


def grotto(b, w, d, h, n):
    """La Linterna: a hollow rock with three ways in at the waterline and three holes that let the sun down into it."""
    outer, inner = dome(w / 2, d / 2, h, -3.6, .07, 1), dome(w * .33, d * .33, h * .72, -3.4, .05, 6)

    def shell(r, c, m):
        if in_a_door(*m, 2.9) or under_the_sky(m[0], m[1], 1.42) and m[2] > h * .6:
            return None
        return blend(SCRUB, WARM, .25 + .2 * jig(r, c)) if m[2] > h * (.70 + .1 * jig(c, 3)) and mossy(m[0], m[1], 2) else limestone(m[2], r * 5 + c, h)

    def lining(r, c, m):
        if in_a_door(*m, 2.9) or under_the_sky(m[0], m[1], 1.35) and m[2] > h * .45:
            return None
        return blend(limestone(m[2], r * 3 + c, h), LIT if m[2] > 1 else (.20, .42, .40), .25)
    sheet(b, outer, shell, True)
    sheet(b, inner, lining, True)
    for at, half in DOORS:
        tunnel(b, at, half, w, d)
    for x, y, radius in SKYLIGHTS:
        rim = h * math.sin(math.acos(min(math.hypot(x / w, y / d) * 2, 1) ** 2.6)) ** .8
        rings = [[(x + math.cos(k * math.tau / 14) * radius * wide * (1 + .08 * jig(k, i)), y + math.sin(k * math.tau / 14) * radius * wide * (1 + .08 * jig(i, k)), z + jig(k, i, 4) * .15) for k in range(14)]
                 for i, (wide, z) in enumerate(((1.9, h * .66), (1.12, h * .715), (1.0, h * .84), (1.1, rim + .35), (1.7, rim + .45), (2.5, rim - .5)))]
        sheet(b, rings, lambda r, c, m: blend(CHALK, LIT, .5) if r < 3 else limestone(m[2], r + c, h), True)


def tunnel(b, at, half, w, d):
    """The passage from an opening in the outside to the chamber."""
    rings, far = [], math.hypot(math.cos(at) * w / 2, math.sin(at) * d / 2)
    side = (-math.sin(at), math.cos(at))
    for i, r in enumerate((far * .96, far * .84, far * .70, far * .56)):
        rings.append([(math.cos(at) * r + side[0] * math.cos(k * math.pi / 8) * half * 1.12, math.sin(at) * r + side[1] * math.cos(k * math.pi / 8) * half * 1.12, -3.0 + 6.3 * math.sin(k * math.pi / 8) ** .6 + jig(k, i) * .25) for k in range(9)])
    sheet(b, rings, lambda r, c, m: blend(limestone(m[2], r + c, 9), SHADE, .4))


# ---- tide pools ----

def tide_pools(b, w, d, h, n):
    """A shelf of rock below the cliff with round baths in it, filled by the bigger waves."""
    pools = ((-13, 2, 3.4), (-5, -4, 2.6), (3, 3, 4.0), (11, -3, 3.0), (15.5, 5, 1.8), (-17.5, -5, 1.9))
    cols, lines, rows = 30, 18, []
    for j in range(lines + 1):
        row = []
        for i in range(cols + 1):
            x, y = -w / 2 + w * i / cols, -d / 2 + d * j / lines
            rim = min(min(i, cols - i) / 3, min(j, lines - j) / 3, 1)
            z = -2.6 + (2.6 + h * .82 + jig(i, j) * .22) * min(rim * 1.2, 1) ** .7
            near = min(math.dist((x, y), p[:2]) - p[2] for p in pools)
            row.append((x + jig(i, j, 2) * .3, y + jig(j, i, 2) * .3, min(z, h * .82 - 1.0 + max(near + .6, 0) * 1.4) if near < .4 else z))
        rows.append(row)
    sheet(b, rows, lambda r, c, m: limestone(m[2] * 3, r * 3 + c, 8))
    for x, y, radius in pools:
        b.face("pool", *[(x + math.cos(k * math.tau / 14) * (radius + .1), y + math.sin(k * math.tau / 14) * (radius + .1), h * .82 - .42) for k in range(14)])


# ---- a small light for the end of a mole ----

def jetty_light(b, w, d, h, n):
    b.tube("concrete", 0, 0, -.6, .5, 1.5, 1.4, 10)
    for k in range(4):
        b.tube("reddoor" if k % 2 else "whitepaint", 0, 0, .5 + k * (h - 2.2) / 4, .5 + (k + 1) * (h - 2.2) / 4, .62 - k * .06, .56 - k * .06, 10)
    b.tube("metal", 0, 0, h - 1.7, h - 1.55, .8, .8, 10)
    b.tube("lamp", 0, 0, h - 1.55, h - .7, .34, .34, 8)
    b.tube("reddoor", 0, 0, h - .7, h - .1, .5, .08, 10)
