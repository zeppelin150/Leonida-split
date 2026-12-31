"""The big money on Islas del Sol: the Palacio del Sol and its water park, the casino, the old Grand Hotel, beach
clubs and pools, and two wrecks offshore. +Y is the front.
"""
import math

from kit_letters import write
from kit_sol_civic import LIME, OAK, RED, column
from kit_sol_town import GOLD, INK, PALE, PASTELS, PINK, STONE, WHITE, arcade, propped, slab

CORAL, DEEP, TEAL, SEA = (.80, .43, .34), (.58, .27, .22), (.05, .36, .38), (.10, .46, .50)


def rooms(b, x0, x1, y, sign, z0, floors, tall=3.1, step=4.2, rail=True):
    """Floors of balconies on one face: a slab, a rail and dark glass behind."""
    count = max(1, round((x1 - x0) / step))
    wide = (x1 - x0) / count
    for f in range(floors):
        z = z0 + f * tall
        for i in range(count):
            u0, u1 = x0 + wide * i + .45, x0 + wide * (i + 1) - .45
            b.face("glass", (u0, y + sign * .03, z + .1), (u1, y + sign * .03, z + .1), (u1, y + sign * .03, z + 2.4), (u0, y + sign * .03, z + 2.4))
        if rail:
            lo, hi = sorted((y, y + sign * 1.3))
            b.box(WHITE, x0 + .2, lo, z - .12, x1 - .2, hi, z + .04)
            b.face(PALE, (x0 + .2, y + sign * 1.3, z), (x1 - .2, y + sign * 1.3, z), (x1 - .2, y + sign * 1.3, z + .95), (x0 + .2, y + sign * 1.3, z + .95))


def block_of_rooms(b, paint, x0, x1, y0, y1, floors, base=5.0, tall=3.1):
    top = base + floors * tall
    b.box(paint, x0, y0, -.8, x1, y1, top, "flatroof")
    b.box(WHITE, x0 - .2, y0 - .2, base - .5, x1 + .2, y1 + .2, base - .1)
    rooms(b, x0, x1, y1, 1, base, floors, tall)
    rooms(b, x0, x1, y0, -1, base, floors, tall)
    return top


def turret(b, x, y, z, r, tall, paint=CORAL):
    """A round corner tower under a sea-green dome."""
    b.tube(paint, x, y, -.8, z, r, r, 14)
    for k in range(14):
        a, c = (k + .2) * math.tau / 14, (k + .8) * math.tau / 14
        for level in range(int(z // 3.6)):
            low = 1.4 + level * 3.6
            b.face("glass", *[(x + math.cos(t) * (r + .05), y + math.sin(t) * (r + .05), v) for t, v in ((a, low), (c, low), (c, low + 2.0), (a, low + 2.0))])
    b.tube(WHITE, x, y, z, z + .7, r + .5, r + .5, 14)
    for k in range(4):
        a, c = math.pi / 2 * k / 4, math.pi / 2 * (k + 1) / 4
        b.tube(TEAL, x, y, z + .7 + math.sin(a) * tall, z + .7 + math.sin(c) * tall, math.cos(a) * (r + .3), max(math.cos(c) * (r + .3), .12), 14)
    b.tube(GOLD, x, y, z + tall + .7, z + tall + 3.0, .16, .04, 6)


# ---- the Palacio del Sol ----

STEPS = ((18, 37, 17), (37, 56, 12), (56, 76, 8), (76, 94, 5))          # each wing's blocks: from, to, floors


def sun_palace(b, w, d, h, n):
    """A stack of coral-pink terraces climbing to one tower, with a golden sun on top that can be seen from any
    beach in the islands. It is lit all night, whether or not the rooms are."""
    y0, y1, tall = -11.0, 11.0, 2.95
    top = block_of_rooms(b, CORAL, -18, 18, y0 - 1.5, y1 + 1.5, 20, 5.0, tall)
    for s in (1, -1):
        turret(b, s * 18, y1 + .5, top + 1.5, 3.4, 4.6)
        turret(b, s * 18, y0 - .5, top + 1.5, 3.4, 4.6)
        for near, far, floors in STEPS:
            shy, (x0, x1) = (17 - floors) * .28, sorted((s * near, s * far))
            high = block_of_rooms(b, (.84, .50, .40) if floors % 2 else CORAL, x0, x1, y0 + shy, y1 - shy, floors, 5.0, tall)
            turret(b, s * far, y1 - shy - 1, high + 1.2, 2.8, 3.8)
            b.box("leaf", *sorted((s * (near + 2), s * (far - 4)))[:1], y1 - shy - 2.4, high, *sorted((s * (near + 2), s * (far - 4)))[1:], y1 - shy - .6, high + 1.1)
    golden_sun(b, top)
    lobby(b, d)
    for s in (1, -1):
        shop_wing(b, s, w, y1)


def shop_wing(b, s, w, y1):
    """A low arcade of boutiques either side of the entrance."""
    x0, x1 = sorted((s * 34, s * (w / 2 - 8)))
    b.box((.84, .50, .40), x0, y1, -.8, x1, y1 + 9, 5.4, "flatroof")
    for k in range(12):
        x = s * (37 + k * 4.4)
        b.face("glass", (x - 1.5, y1 + 9.04, .5), (x + 1.5, y1 + 9.04, .5), (x + 1.5, y1 + 9.04, 3.9), (x - 1.5, y1 + 9.04, 3.9))


def horn(b, s, middle):
    """One of the two curved arms that hold the sun up."""
    for k in range(6):
        a, c = math.pi * (.5 + k / 9), math.pi * (.5 + (k + 1) / 9)
        quad = [(s * math.cos(t) * r, middle - math.sin(t) * r * .96) for t, r in ((a, 9.4), (c, 9.4), (c, 11.0), (a, 11.0))]
        for y in (-1.0, 1.0):
            b.face(WHITE, *[(x, y, z) for x, z in quad])
        b.face(WHITE, (quad[3][0], -1.0, quad[3][1]), (quad[2][0], -1.0, quad[2][1]), (quad[2][0], 1.0, quad[2][1]), (quad[3][0], 1.0, quad[3][1]))


def disc(b, paint, y, middle, r, parts):
    b.face(paint, *[(math.cos(k * math.tau / parts) * r, y, middle + math.sin(k * math.tau / parts) * r) for k in range(parts)])


def golden_sun(b, top):
    """A lit disc with twenty rays, seen from both sides."""
    middle = top + 12.5
    b.box(WHITE, -12, -5, top, 12, 5, top + 1.6)
    horn(b, 1, middle)
    horn(b, -1, middle)
    for y in (-.7, .7):
        disc(b, GOLD, y, middle, 5.4, 28)
        disc(b, "lamp", y * 1.1, middle, 3.9, 20)
        for k in range(20):
            a, long = k * math.tau / 20, 8.6 if k % 2 else 7.2
            b.face("lamp" if k % 2 else GOLD, *[(math.cos(t) * r, y * .8, middle + math.sin(t) * r) for t, r in ((a - .10, 5.7), (a + .10, 5.7), (a, long))])


def lobby(b, d):
    """The domed entrance hall at the foot of the tower, with a portico for cars."""
    b.tube((.84, .50, .40), 0, 2, -.8, 13, 16, 16, 24)
    for k in range(24):
        a, c = (k + .18) * math.tau / 24, (k + .82) * math.tau / 24
        b.face("glass", *[(math.cos(t) * 16.05, 2 + math.sin(t) * 16.05, v) for t, v in ((a, 1), (c, 1), (c, 9.5), (a, 9.5))])
    rim = 16.4
    for z, r in ((13, 16.4), (17, 14.2), (20, 10.0), (22, 5.0)):
        b.tube(GOLD if z == 13 else TEAL, 0, 2, z, z + {13: 4, 17: 3, 20: 2, 22: 1.2}[z], rim, r if z == 13 else r * .72, 24)
        rim = r if z == 13 else r * .72
    y = d / 2 - 2
    b.box(WHITE, -14, 17, 6.2, 14, y, 7.2)
    for x in (-12.6, -4.6, 4.6, 12.6):
        column(b, x, y - 1.2, 0, 6.2, .55)
    write(b, TEAL, "PALACIO DEL SOL", 1.6, lambda u, v: (-u, y + .08, 8.2 + v))
    b.box(WHITE, -13, y - .5, 7.2, 13, y, 9.2)


def resort_wing(b, w, d, h, n):
    """A long building of sea-view rooms, one of three colours, stepped at both ends."""
    paint = (PASTELS[6], PASTELS[2], PASTELS[3])[n % 3]
    floors = max(3, round((h - 7) / 3.1))
    block_of_rooms(b, paint, -w * .34, w * .34, -d / 2 + 1.5, d / 2 - 1.5, floors, 4.4)
    for s in (1, -1):
        x0, x1 = sorted((s * w * .34, s * w / 2))
        block_of_rooms(b, paint, x0, x1, -d / 2 + 2.5, d / 2 - 2.5, floors - 2, 4.4)
    b.hip(TEAL, -w * .34, -d / 2 + 1.5, w * .34, d / 2 - 1.5, 4.4 + floors * 3.1, h + 1, 1.0)
    arcade(b, WHITE, -w * .34, w * .34, d / 2 + .4, 4.0, 14, True)


# ---- the casino ----

def casino(b, w, d, h, n):
    """A gold-ribbed dome, a ring of palm-shaped columns and a sign that can be read from the runway."""
    r = d * .36
    b.box("concrete", -w / 2, -d / 2, -.8, w / 2, d / 2, .15)
    b.box(PASTELS[5], -w / 2 + 2, -d / 2 + 2, .1, w / 2 - 2, d / 2 - 9, 9.0, "flatroof")
    b.box(DEEP, -w / 2 + 1.8, -d / 2 + 1.8, 8.2, w / 2 - 1.8, d / 2 - 8.8, 9.6, "flatroof")
    b.tube(PASTELS[5], 0, -3, 9.0, 13.0, r, r, 28)
    for k in range(6):
        a, c = math.pi / 2 * k / 6, math.pi / 2 * (k + 1) / 6
        b.tube(GOLD if k % 2 else TEAL, 0, -3, 13 + math.sin(a) * 10, 13 + math.sin(c) * 10, math.cos(a) * r, max(math.cos(c) * r, .3), 28)
    b.tube(GOLD, 0, -3, 23, h + 2, .5, .08, 8)
    for k in range(14):
        x = -w / 2 + 3 + k * (w - 6) / 13
        palm_column(b, x, d / 2 - 5, 7.6)
    b.box(PASTELS[5], -w / 2 + 1, d / 2 - 9, 7.6, w / 2 - 1, d / 2 - 2, 8.6)
    for k in range(9):
        x = -w / 2 + 6 + k * (w - 12) / 8
        slab(b, "glass", ("y", d / 2 - 9, 1), x - 2.6, x + 2.6, .4, 6.4, .06)
    marquee(b, d)


def palm_column(b, x, y, high):
    b.tube(GOLD, x, y, .1, high - 1.6, .32, .26, 8)
    for k in range(8):
        a = k * math.tau / 8
        ux, uy = math.cos(a), math.sin(a)
        b.face(TEAL, (x, y, high - 1.7), (x + ux * .9 - uy * .3, y + uy * .9 + ux * .3, high - .5), (x + ux * 1.7, y + uy * 1.7, high - .1), (x + ux * .9 + uy * .3, y + uy * .9 - ux * .3, high - .5))


def marquee(b, d):
    """Bulbs round a red board, lit after dark."""
    y = d / 2 - 1.9
    b.box(RED, -15, y - .6, 8.6, 15, y, 14.2)
    write(b, "lamp", "CASINO", 3.2, lambda u, v: (-u, y + .06, 11.9 + v))
    write(b, "lamp", "MONTE SOL", .9, lambda u, v: (-u, y + .06, 9.6 + v))
    for k in range(38):
        t = k / 38 * 71.2
        x, z = (-15 + t, 8.6) if t < 30 else (15, 8.6 + t - 30) if t < 35.6 else (15 - (t - 35.6), 14.2) if t < 65.6 else (-15, 14.2 - (t - 65.6))
        b.box("lamp", x - .16, y, z - .16, x + .16, y + .14, z + .16)


# ---- water ----

def water_temple(b, w, d, h, n):
    """A stepped pyramid with slides down three sides into a ring of pool, one of them through a tank of sharks."""
    b.box(PALE, -w / 2, -d / 2, -1.2, w / 2, d / 2, .25)
    b.box("pool", -w / 2 + 1.2, -d / 2 + 1.2, .2, w / 2 - 1.2, d / 2 - 1.2, .3)
    steps = 7
    for k in range(steps):
        r, z = w * .31 * (1 - k / (steps + 1.4)), k * (h - 6) / steps
        b.box(LIME if k % 2 else STONE, -r, -r, z - .4, r, r, z + (h - 6) / steps)
    top = h - 6
    b.box(DEEP, -3.4, -3.4, top, 3.4, 3.4, top + 3.6, LIME)
    b.box(GOLD, -3.8, -3.8, top + 3.6, 3.8, 3.8, top + 4.2)
    b.box("rubber", -1.2, 3.38, top, 1.2, 3.46, top + 2.6)
    for i, (turn, paint) in enumerate(((0, PASTELS[2]), (math.pi / 2, PASTELS[3]), (-math.pi / 2, PASTELS[0]))):
        slide(b, turn, top, w * .42, paint, (0, 3.2, -3.2)[i])
    for k in range(14):
        z = k * top / 14
        r = w * .31 * (1 - z / top * 7 / 8.4) + .25
        b.box(WHITE, -1.4, -r - .6, z, 1.4, -r + .2, z + .5)


def slide(b, turn, top, reach, paint, bend):
    """A half-pipe from the top to the pool."""
    ca, sa = math.cos(turn), math.sin(turn)
    pts = [(bend * math.sin(math.pi * k / 12), 3.2 + (reach - 3.2) * k / 12, .5 + (top + .4) * (1 - k / 12) ** 1.35) for k in range(13)]
    for (ax, ay, az), (cx, cy, cz) in zip(pts, pts[1:]):
        for u0, u1, v0, v1 in ((-1.1, -.7, .9, .1), (-.7, .7, .1, .1), (.7, 1.1, .1, .9)):
            quad = [(ax + u0, ay, az + v0), (ax + u1, ay, az + v1), (cx + u1, cy, cz + v1), (cx + u0, cy, cz + v0)]
            b.face("pool" if v0 == v1 else paint, *[(x * ca - y * sa, x * sa + y * ca, z) for x, y, z in quad])


def lagoon_pool(b, w, d, h, n):
    """A pool in the shape of nothing in particular, with an island, a bar and a wide deck."""
    ring = [(math.cos(k * math.tau / 30), math.sin(k * math.tau / 30)) for k in range(30)]

    def shape(rx, ry, wob):
        return [(x * rx * (1 + wob * math.sin(k * .63 + n)), y * ry * (1 + wob * math.cos(k * .42 + n * 2))) for k, (x, y) in enumerate(ring)]
    deck, edge, water = shape(w / 2, d / 2, .02), shape(w * .43, d * .41, .10), shape(w * .42, d * .40, .10)
    b.face(PALE, *[(x, y, .22) for x, y in deck])
    for (ax, ay), (cx, cy) in zip(deck, deck[1:] + deck[:1]):
        b.face(PALE, (ax, ay, -2.0), (cx, cy, -2.0), (cx, cy, .22), (ax, ay, .22))
    b.face(TEAL, *[(x, y, .25) for x, y in edge])
    b.face("pool", *[(x, y, .28) for x, y in water])
    b.tube(LIME, w * .12, 0, .1, .7, 4.2, 3.4, 12)
    b.tube("leaf", w * .12, 0, .7, .8, 3.3, 3.0, 12)
    b.hip("thatch", -w * .24, -2.4, -w * .10, 2.4, 3.0, 5.0, .6)
    b.box(OAK, -w * .22, -1.4, .2, -w * .12, 1.4, 1.35, WHITE)
    for x in (-w * .24, -w * .10):
        for y in (-2.2, 2.2):
            b.tube("wood", x, y, .2, 3.0, .1, sides=6)
    for k in range(18):
        a = k * math.tau / 18
        x, y = math.cos(a) * w * .465, math.sin(a) * d * .45
        b.box(WHITE, x - .4, y - .9, .3, x + .4, y + .9, .52)


def beach_club(b, w, d, h, n):
    """White decks, a thatched bar and curtains blowing about."""
    b.box("deck", -w / 2, -d / 2, -1.0, w / 2, d / 2, .4)
    b.box(WHITE, -w * .42, -d * .42, .4, w * .42, -d * .12, 3.4, "flatroof")
    slab(b, "glass", ("y", -d * .12, 1), -w * .36, w * .36, .6, 3.0, .06)
    b.hip("thatch", -w * .30, -d * .12, w * .30, d * .30, 3.6, h, .9)
    b.box(OAK, -w * .22, d * .02, .4, w * .22, d * .10, 1.5, WHITE)
    for x in (-w * .28, 0, w * .28):
        b.tube("wood", x, d * .28, .4, 3.6, .13, sides=6)
    for i in range(6):
        x = -w * .42 + i * w * .84 / 5
        b.box(PASTELS[(n * 2 + i) % 10], x - .8, d * .36, .4, x + .8, d * .46, .8)
        b.tube("trim", x, d * .34, .4, 2.6, .04, sides=5)
        b.tube(PASTELS[(n * 2 + i + 4) % 10], x, d * .34, 2.4, 3.0, 1.5, .05, 8)
    write(b, TEAL, ("OLA AZUL", "LA CONCHA", "PLAYA PAPI")[n % 3], .8, lambda u, v: (-u, -d * .12 + .1, 2.95 + v))


# ---- the Grand Hotel ----

def grand_hotel(b, w, d, h, n):
    """El Colonial: pink, 1922, a central tower with an open loggia, and the only elevator operator left in the islands."""
    wall, front = 23.0, d / 2 - 6
    b.box(STONE, -w / 2, -d / 2, -1.0, w / 2, front, .6)
    b.box(PINK, -w / 2, -d / 2 + 2, .6, w / 2, front - 8, wall)
    for s in (1, -1):
        x0, x1 = sorted((s * w / 2, s * w * .34))
        b.box(PINK, x0, front - 8, .6, x1, front, wall)
        b.hip((.50, .22, .13), x0, -d / 2 + 2, x1, front, wall, wall + 4.0, .8)
        grand_windows(b, x0, x1, front, 1)
    b.hip((.50, .22, .13), -w * .34, -d / 2 + 2, w * .34, front - 8, wall, wall + 3.4, .8)
    grand_windows(b, -w * .34, -w * .09, front - 8, 1)
    grand_windows(b, w * .09, w * .34, front - 8, 1)
    grand_windows(b, -w / 2, w / 2, -d / 2 + 2, -1)
    b.box(PINK, -w * .09, front - 16, .6, w * .09, front - 5, h - 8)
    arcade(b, WHITE, -w * .08, w * .08, front - 5, h - 8 + 0.01, 3, False)
    b.box(WHITE, -w * .10, front - 16.6, h - 8, w * .10, front - 4.4, h - 7.3)
    for x in (-w * .08, w * .08):
        for y in (front - 15.4, front - 5.6):
            b.box(PINK, x - .9, y - .9, h - 7.3, x + .9, y + .9, h - 3.2)
    b.hip((.50, .22, .13), -w * .09, front - 16, w * .09, front - 5, h - 3.2, h + 1, .9)
    b.box(WHITE, -w * .34, front - 8, .6, w * .34, front - 1, .9)
    arcade(b, PINK, -w * .34, w * .34, front - 1, 5.0, 18, True)
    b.railing(-w * .34, front - 1.1, w * .34, front - 1.1, 5.0)
    b.box("deck", -w * .34, front - 8, 4.8, w * .34, front - 1, 5.0)
    write(b, INK, "EL COLONIAL", 1.5, lambda u, v: (-u, front - 4.86, 17.5 + v))


def grand_windows(b, x0, x1, y, sign):
    count = max(2, round(abs(x1 - x0) / 3.6))
    for f in range(6):
        for i in range(count):
            x = x0 + (x1 - x0) * (i + .5) / count
            propped(b, ("y", y, sign), x, 1.7 + f * 3.6, 1.2, 1.9, (.88, .88, .85) if f else (.08, .26, .20))


# ---- wrecks ----

def concrete_wreck(b, w, d, h, n):
    """A concrete ship from the first war, run aground with a hold full of rum in a storm. The sea comes in one side and out the other."""
    half = w / 2
    ribs = [(-d / 2 + d * k / 22) for k in range(23)]

    def beam(y):
        """Half the ship's width at a point along her: finer at the bow, blunt at the stern."""
        t = y / (d / 2)
        return half * (1 - max(0, t - .45) ** 2 * 2.6 - max(0, -t - .8) * 1.2)
    for k, (y0, y1) in enumerate(zip(ribs, ribs[1:])):
        for s in (1, -1):
            top0, top1 = h * (.62 + .20 * math.sin(k * 2.3 + s)), h * (.62 + .20 * math.sin(k * 2.3 + s + .9))
            if (k * 7 + s) % 5:
                b.face(STONE if k % 2 else LIME, (s * beam(y0), y0, -5), (s * beam(y1), y1, -5), (s * beam(y1), y1, top1 - 5), (s * beam(y0), y0, top0 - 5))
            b.box("rust" if k % 3 == 0 else STONE, *sorted((s * beam(y0), s * (beam(y0) - .7)))[:1], y0 - .25, -5, *sorted((s * beam(y0), s * (beam(y0) - .7)))[1:], y0 + .25, h * .72 - 5)
        if k % 4 == 1:
            b.box(STONE, -beam(y0), y0 - .3, h * .60 - 5, beam(y0), y0 + .3, h * .66 - 5)
    b.box(LIME, -half * .8, -d * .42, h * .3 - 5, half * .8, -d * .28, h - 5)
    for x in (-3, 0, 3):
        b.box("rubber", x - .7, -d * .28, h * .75 - 5, x + .7, -d * .278, h * .86 - 5)


def sunk_plane(b, w, d, h, n):
    """A cargo plane that came in short with its lights off. Shallow enough to stand on the wing."""
    from kit_airport import fin, fuselage, slab_wing
    fuselage(b, 1.7, -d / 2, d / 2 - 1.0, 1.5, "metal", 12)
    for s in (1, -1):
        slab_wing(b, "metal", s * 1.4, s * w / 2, 4.6, 1.9, 1.8, .4, 1.0, 2.4 if s > 0 else .3)
        b.tube("tactical", s * 5.2, 3.6, .3, 1.9, .8, .7, 9)
        for k in range(3):
            a = k * math.tau / 3 + .5
            b.box("rust", s * 5.2 + math.cos(a) * .9 - .12, 4.7, 1.2 + math.sin(a) * .9 - .5, s * 5.2 + math.cos(a) * .9 + .12, 4.8, 1.2 + math.sin(a) * .9 + .5)
        slab_wing(b, "metal", s * .4, s * 5.4, 2.4, 1.1, -d / 2 + 1.6, -d / 2 + 1.0, 2.2, 2.4)
    fin(b, "metal", -d / 2 + 2.4, -d / 2 + .6, 3.2, 1.5, 2.4, h)
    b.box("rubber", 1.68, 1.0, .6, 1.78, 3.2, 2.6)
    for k in range(18):
        a = k * 1.9
        b.tube(("coral1", "coral2", "coral3", "leaf2")[k % 4], math.cos(a) * (2 + k * .6), math.sin(a) * (2 + k * .4), -.4, .5 + k % 3 * .3, .5, .15, 5)
