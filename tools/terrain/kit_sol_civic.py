"""The old town's landmarks on Islas del Sol: parliament, Government House, the cathedral, the fort, the straw
market, the rum house, the cruise hall, the golf club and the candy-striped light. +Y is the front.
"""
import math

from kit_letters import write
from kit_sol_town import GOLD, PALE, PASTELS, PINK, STONE, WHITE, propped, slab

LIME, ROCK, RED, COPPER, GREEN = (.72, .68, .56), (.50, .47, .38), (.62, .05, .06), (.55, .24, .10), (.08, .26, .20)
OAK = (.30, .17, .08)


def column(b, x, y, z0, z1, r=.34, sides=10):
    b.box(WHITE, x - r * 1.3, y - r * 1.3, z0, x + r * 1.3, y + r * 1.3, z0 + .25)
    b.tube(WHITE, x, y, z0 + .25, z1 - .3, r, r * .84, sides)
    b.box(WHITE, x - r * 1.3, y - r * 1.3, z1 - .3, x + r * 1.3, y + r * 1.3, z1)


def pediment(b, x0, x1, y0, y1, z, rise):
    """A shallow triangle over a portico, with its own bit of roof running back."""
    mid = (x0 + x1) / 2
    b.box(WHITE, x0 - .3, y0, z, x1 + .3, y1 + .3, z + .4)
    b.face(WHITE, (x0 - .3, y1 + .3, z + .4), (x1 + .3, y1 + .3, z + .4), (mid, y1 + .3, z + .4 + rise))
    for s in (-1, 1):
        edge = x0 - .3 if s < 0 else x1 + .3
        b.face(PALE, (edge, y0, z + .4), (edge, y1 + .4, z + .4), (mid, y1 + .4, z + .4 + rise), (mid, y0, z + .4 + rise))


def quoins(b, w, y0, y1, z0, z1):
    """Alternating white stones up each corner."""
    for k in range(int((z1 - z0) / .6)):
        wide, z = (.7 if k % 2 else .42), z0 + k * .6
        for sx in (-1, 1):
            for y, sy in ((y0, -1), (y1, 1)):
                x = sx * w / 2
                b.box(WHITE, *sorted((x + sx * .06, x - sx * wide))[:1], *sorted((y + sy * .06, y - sy * wide))[:1], z, *sorted((x + sx * .06, x - sx * wide))[1:], *sorted((y + sy * .06, y - sy * wide))[1:], z + .5)


def window_rows(b, wall, u0, u1, count, floors, paint, wide=1.15, tall=1.7, skip=()):
    for low in floors:
        for i in range(count):
            if (low, i) not in skip:
                propped(b, wall, u0 + (u1 - u0) * (i + .5) / count, low, wide, tall, paint)


# ---- government ----

def parliament(b, w, d, h, n):
    """Pink with white corners, four columns and green shutters. The middle one of the three has the clock."""
    wall, front = h - 3.4, d / 2 - 2.6
    b.box(STONE, -w / 2 - .3, -d / 2 - .3, -.8, w / 2 + .3, front + .3, .5)
    b.box(PINK, -w / 2, -d / 2, .5, w / 2, front, wall)
    quoins(b, w, -d / 2, front, .5, wall)
    b.box(WHITE, -w / 2 - .25, -d / 2 - .25, wall - .5, w / 2 + .25, front + .25, wall)
    b.hip(PALE, -w / 2, -d / 2, w / 2, front, wall, h - .6, .5)
    for y, sign in ((front, 1), (-d / 2, -1)):
        window_rows(b, ("y", y, sign), -w / 2 + .6, w / 2 - .6, 7, (1.2, 5.0), GREEN, skip=((1.2, 3),))
    for s in (1, -1):
        window_rows(b, ("x", s * w / 2, s), -d / 2, front, 3, (1.2, 5.0), GREEN)
    slab(b, GREEN, ("y", front, 1), -.8, .8, .5, 3.1, .1)
    b.box(STONE, -5, front, -.6, 5, d / 2 + .4, .5)
    for x in (-4, -1.5, 1.5, 4):
        column(b, x, d / 2 - .5, .5, wall - .6)
    pediment(b, -4.7, 4.7, front, d / 2, wall - .6, 1.7)
    for i in range(3):
        b.box(STONE, -5 - i * .3, d / 2 + .4 + i * .35, -.6, 5 + i * .3, d / 2 + .75 + i * .35, .33 - i * .16)
    if n == 1:
        cupola(b, h)


def cupola(b, h):
    b.box(WHITE, -1.7, -3.0, h - 1.4, 1.7, .4, h + 1.4)
    for x, y in ((0, .42), (0, -3.02)):
        b.tube(WHITE, x, y, h + .2, h + .2, .01, .01, 3)
        b.face("rubber", *[(math.cos(k * math.tau / 12) * .85, y + (.04 if y > 0 else -.04), h + .1 + math.sin(k * math.tau / 12) * .85) for k in range(12)])
        b.face(PALE, *[(math.cos(k * math.tau / 12) * .74, y + (.06 if y > 0 else -.06), h + .1 + math.sin(k * math.tau / 12) * .74) for k in range(12)])
    b.tube(WHITE, 0, -1.3, h + 1.4, h + 3.2, 1.3, 1.3, 8)
    b.tube(GREEN, 0, -1.3, h + 3.2, h + 4.8, 1.6, .1, 8)
    b.tube("metal", 0, -1.3, h + 4.8, h + 6.4, .05, .03, 5)


def libertador(b, w, d, h, n):
    """The Liberator on a tall plinth, one arm out toward the sea and a gull's opinion on his hat."""
    for k in range(3):
        b.box(STONE, -w / 2 + k * .5, -d / 2 + k * .5, -.4 + k * .3, w / 2 - k * .5, d / 2 - k * .5, k * .3)
    b.box(LIME, -.95, -.95, .6, .95, .95, 3.9)
    b.box(WHITE, -1.15, -1.15, 3.9, 1.15, 1.15, 4.2)
    write(b, GOLD, "LIBERTAD", .26, lambda u, v: (-u, .97, 2.6 + v))
    b.box(GREEN, -.34, -.26, 4.2, .34, .26, 5.3)
    b.box(GREEN, -.42, -.3, 5.3, .42, .3, 6.5)
    b.tube(GREEN, 0, 0, 6.5, 7.0, .2, .2, 8)
    b.box(GREEN, -.5, -.22, 7.0, .5, .3, 7.14)
    b.box(GREEN, .42, .1, 6.0, .62, 1.6, 6.24)
    b.box(GREEN, -.64, -.12, 5.3, -.42, .12, 6.4)
    b.box(WHITE, -.12, -.1, 7.14, .12, .12, 7.24)


def gov_house(b, w, d, h, n):
    """Government House: a pink mansion on its own terrace, a double stair and columns two floors high."""
    terrace, wall, front = 2.2, h - 3.0, d / 2 - 7
    b.box(LIME, -w / 2 - 1, -d / 2, -2.5, w / 2 + 1, d / 2 - 3.4, terrace)
    b.box(PINK, -w / 2 + 2, -d / 2 + 1, terrace, w / 2 - 2, front, wall)
    b.box(WHITE, -w / 2 + 1.7, -d / 2 + .7, wall - .5, w / 2 - 1.7, front + .3, wall)
    b.hip(PALE, -w / 2 + 2, -d / 2 + 1, w / 2 - 2, front, wall, h, .6)
    lows = (terrace + .7, terrace + 4.6)
    window_rows(b, ("y", front, 1), -w / 2 + 3, w / 2 - 3, 9, lows, WHITE, 1.25, 2.1, skip=((lows[0], 4),))
    window_rows(b, ("y", -d / 2 + 1, -1), -w / 2 + 3, w / 2 - 3, 9, lows, WHITE, 1.25, 2.1)
    slab(b, WHITE, ("y", front, 1), -.9, .9, terrace, terrace + 3.0, .12)
    for x in (-5.4, -1.9, 1.9, 5.4):
        column(b, x, front + 2.8, terrace, wall - .7, .42)
    pediment(b, -6.2, 6.2, front, front + 3.2, wall - .7, 2.1)
    b.railing(-w / 2 - .8, d / 2 - 3.6, -3, d / 2 - 3.6, terrace)
    b.railing(3, d / 2 - 3.6, w / 2 + .8, d / 2 - 3.6, terrace)
    for s in (1, -1):
        for k in range(9):
            x0, x1 = sorted((s * (2.6 + k * .55), s * (3.15 + k * .55)))
            b.box(STONE, x0, d / 2 - 3.4, -.8, x1, d / 2 - 1.4, terrace - (k + 1) * .24)
    b.box(STONE, -2.6, d / 2 - 3.4, -.8, 2.6, d / 2 - 1.2, terrace)
    for x in (-w * .42, w * .42):
        b.tube("metal", x, d / 2 - 5, terrace, terrace + 9, .09, .05, 6)
        b.face(PASTELS[2] if x < 0 else GOLD, (x, d / 2 - 5, terrace + 8.8), (x + 2.4, d / 2 - 5, terrace + 8.7), (x + 2.4, d / 2 - 5, terrace + 7.4), (x, d / 2 - 5, terrace + 7.5))


# ---- the cathedral ----

def lancet(b, wall, at, low, wide, tall):
    """A tall window with a pointed head."""
    axis, spot, sign = wall
    slab(b, "glass", wall, at - wide / 2, at + wide / 2, low, low + tall, .07)

    def p(u, z):
        return (u, spot + sign * .07, z) if axis == "y" else (spot + sign * .07, u, z)
    b.face("glass", p(at - wide / 2, low + tall), p(at + wide / 2, low + tall), p(at, low + tall + wide * .9))
    slab(b, WHITE, wall, at - wide / 2 - .12, at + wide / 2 + .12, low - .2, low, .16)


def cathedral(b, w, d, h, n):
    """Coral stone, a square tower with four pinnacles, buttresses down both sides and a tin roof."""
    nave, wall, tower = w * .56, h * .36, d / 2 - 5
    b.box(LIME, -nave / 2, -d / 2, -1.0, nave / 2, d / 2 - 9, wall)
    b.gable((.40, .42, .43), LIME, -nave / 2, -d / 2, nave / 2, d / 2 - 9, wall, wall + 6.5, "y", .5)
    for s in (1, -1):
        x0, x1 = sorted((s * nave / 2, s * w / 2))
        b.box(LIME, x0, -d / 2 + 4, -1.0, x1, d / 2 - 11, wall * .52)
        b.face((.40, .42, .43), (s * nave / 2, -d / 2 + 4, wall * .76), (s * nave / 2, d / 2 - 11, wall * .76), (s * w / 2, d / 2 - 11, wall * .52), (s * w / 2, -d / 2 + 4, wall * .52))
        for k in range(6):
            y = -d / 2 + 5 + (d - 18) * k / 5
            lo, hi = sorted((s * w / 2, s * (w / 2 + .9)))
            b.box(ROCK, lo, y - .4, -1.0, hi, y + .4, wall * .44)
            if k < 5:
                lancet(b, ("x", s * w / 2, s), y + (d - 18) / 10, 1.6, 1.1, 2.0)
                lancet(b, ("x", s * nave / 2, s), y + (d - 18) / 10, wall * .80, .9, .9)
    bell_tower(b, tower, h)
    lancet(b, ("y", -d / 2, -1), 0, 3.0, 3.2, 6.0)


def bell_tower(b, y, h):
    b.box(LIME, -4.4, y - 4.4, -1.0, 4.4, y + 4.4, h - 5)
    for z in (h * .3, h * .56, h - 5):
        b.box(WHITE, -4.6, y - 4.6, z - .3, 4.6, y + 4.6, z)
    slab(b, OAK, ("y", y + 4.4, 1), -1.3, 1.3, 0, 3.6, .1)
    b.face(OAK, (-1.3, y + 4.5, 3.6), (1.3, y + 4.5, 3.6), (0, y + 4.5, 5.0))
    for wall in (("y", y + 4.4, 1), ("x", 4.4, 1), ("x", -4.4, -1), ("y", y - 4.4, -1)):
        at = 0 if wall[0] == "y" else y
        lancet(b, wall, at, h * .34, 1.4, 3.4)
        for off in (-1.6, 1.6):
            lancet(b, wall, at + off, h * .60, 1.2, 3.6)
    for x in (-4.1, 4.1):
        for v in (y - 4.1, y + 4.1):
            b.box(LIME, x - .5, v - .5, h - 5, x + .5, v + .5, h - 2.6)
            b.tube(WHITE, x, v, h - 2.6, h, .62, .03, 4)
    for s in (1, -1):
        for k in range(5):
            b.box(LIME, -3.4 + k * 1.5, y + s * 4.4 - .2, h - 5, -2.6 + k * 1.5, y + s * 4.4 + .2, h - 4.1)


# ---- the fort and the tower ----

def fort_outline(w, d):
    """Shaped like a paddle steamer: a sharp prow to sea and a round stern."""
    pts = [(0, d / 2), (-w * .32, d * .20), (-w / 2, d * .02), (-w / 2, -d * .26)]
    pts += [(-w / 2 * math.cos(a * math.pi / 8), -d * .26 - d * .24 * math.sin(a * math.pi / 8)) for a in range(1, 8)]
    return [*pts, (w / 2, -d * .26), (w / 2, d * .02), (w * .32, d * .20)]


def fort_sol(b, w, d, h, n):
    """Rough limestone walls leaning inward, a gun deck, a round keep and nine old cannon."""
    ring, top = fort_outline(w, d), h * .62
    inner = [(x * .94, y * .94) for x, y in ring]
    deck = [(x * .84, y * .84) for x, y in ring]
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        b.face(ROCK if i % 2 else LIME, (*ring[i], -4.0), (*ring[j], -4.0), (*inner[j], top), (*inner[i], top))
        b.face(LIME, (*inner[i], top), (*inner[j], top), (*deck[j], top), (*deck[i], top))
        b.face(ROCK, (*deck[i], top), (*deck[j], top), (*deck[j], top - 1.3), (*deck[i], top - 1.3))
    b.face(STONE, *[(x, y, top - 1.3) for x, y in deck])
    b.tube(LIME, 0, -d * .2, top - 1.3, h, w * .2, w * .18, 14)
    b.tube(STONE, 0, -d * .2, h, h + .05, w * .16, w * .16, 14)
    for k in range(14):
        a = k * math.tau / 14
        x, y = math.cos(a) * w * .17, -d * .2 + math.sin(a) * w * .17
        b.box(LIME, x - .5, y - .5, h, x + .5, y + .5, h + .9)
    b.tube("metal", 0, -d * .2, h, h + 8, .1, .05, 6)
    b.face(PASTELS[2], (0, -d * .2, h + 7.9), (3.0, -d * .2, h + 7.8), (3.0, -d * .2, h + 6.0), (0, -d * .2, h + 6.1))
    for k in range(9):
        cannon(b, *[(x * .86, y * .86) for x, y in ((0, d * .40), (-w * .22, d * .24), (w * .22, d * .24), (-w * .44, d * .02), (w * .44, d * .02), (-w * .44, -d * .14), (w * .44, -d * .14), (-w * .4, -d * .30), (w * .4, -d * .30))][k], top - 1.3)
    slab(b, OAK, ("y", -d / 2 * .97, -1), -1.5, 1.5, -.5, 3.2, .3)


def cannon(b, x, y, z):
    """Points outward from the middle of the fort."""
    size = math.hypot(x, y + 6) or 1
    ux, uy = x / size, (y + 6) / size
    for k in range(6):
        r = .30 - k * .018
        cx, cy = x + ux * k * .42, y + uy * k * .42
        b.box("tactical", cx - r, cy - r, z + .62 - r, cx + r, cy + r, z + .62 + r)
    b.box(OAK, x - .4, y - .4, z, x + .4, y + .4, z + .5)


def water_tower(b, w, d, h, n):
    """A concrete shaft with a gallery you can see the whole chain from."""
    b.tube(LIME, 0, 0, -1.5, h * .74, w * .30, w * .24, 16)
    for k in range(9):
        a, z = k * 1.1, 4 + k * 2.6
        b.box("glass", math.cos(a) * w * .27 - .4, math.sin(a) * w * .27 - .4, z, math.cos(a) * w * .27 + .4, math.sin(a) * w * .27 + .4, z + 1.2)
    b.tube(WHITE, 0, 0, h * .74, h * .78, w * .24, w * .5, 16)
    b.tube("glass", 0, 0, h * .78, h * .85, w * .40, w * .40, 16)
    for k in range(16):
        a, c = k * math.tau / 16, (k + 1) * math.tau / 16
        for z in (.5, 1.05):
            b.face(WHITE, *[(math.cos(t) * w * .49, math.sin(t) * w * .49, h * .78 + z + dz) for t, dz in ((a, 0), (c, 0), (c, .07), (a, .07))])
        b.box(WHITE, math.cos(a) * w * .49 - .04, math.sin(a) * w * .49 - .04, h * .78, math.cos(a) * w * .49 + .04, math.sin(a) * w * .49 + .04, h * .78 + 1.1)
    b.tube(LIME, 0, 0, h * .85, h * .97, w * .44, w * .44, 16)
    b.tube(PALE, 0, 0, h * .97, h, w * .47, .2, 16)
    b.box(OAK, -.7, w * .26, -.5, .7, w * .33, 2.4)


def candy_light(b, w, d, h, n):
    """The candy-striped light: a red spiral up a white tower, and the keeper's cottage at its foot."""
    from kit_sol_town import island_cottage
    turns, sides, r0, r1, top = 26, 16, 3.1, 1.9, h - 5.6
    for k in range(turns):
        z0, z1 = top * k / turns, top * (k + 1) / turns
        a0, a1 = r0 + (r1 - r0) * k / turns, r0 + (r1 - r0) * (k + 1) / turns
        for i in range(sides):
            a, c = i * math.tau / sides, (i + 1) * math.tau / sides
            band = (i * 2 / sides + k * 2 / 13) % 2          # two turns of the stripe on the way up
            b.face(RED if band < 1 else WHITE, (math.cos(a) * a0, math.sin(a) * a0, z0), (math.cos(c) * a0, math.sin(c) * a0, z0), (math.cos(c) * a1, math.sin(c) * a1, z1), (math.cos(a) * a1, math.sin(a) * a1, z1))
    b.tube(WHITE, 0, 0, top, top + .5, r1, r1 + 1.0, sides)
    b.tube("lamp", 0, 0, top + .5, top + 3.2, 1.25, 1.25, 10)
    b.tube(RED, 0, 0, top + 3.2, top + 5.2, 1.75, .15, 10)
    for k in range(12):
        a = k * math.tau / 12
        b.box(RED, math.cos(a) * 2.75 - .04, math.sin(a) * 2.75 - .04, top + .5, math.cos(a) * 2.75 + .04, math.sin(a) * 2.75 + .04, top + 1.5)
    start = len(b.verts)
    island_cottage(b, 6.5, 7, 4.6, 5)
    b.verts[start:] = [(x + 1.0, y + d / 2 - 1.2, z) for x, y, z in b.verts[start:]]
