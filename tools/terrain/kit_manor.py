"""The hacienda, its guest house, the moat's walls, bridge and gates, and the gardens."""
import math

import kit_tapia
from outer_ground import CHANNEL, CHANNELS, MOAT_IN, MOAT_OUT

PLASTER, STONE, CLAY, BEAM, IRON = (.86, .80, .68), (.60, .53, .42), (.50, .19, .10), (.18, .10, .06), (.05, .05, .055)
GRAVEL, BOX, ROSE, GOLD = (.66, .58, .45), (.05, .15, .04), (.70, .06, .16), (.78, .52, .10)
FORWARD = 5.0          # how far the hacienda's middle sits behind the front of its wings


def arches(b, x0, x1, y, z0, z1, count, deep=.45, paint=PLASTER, along="x"):
    """A wall of round arches between x0 and x1, open underneath."""
    def at(u, v, z):
        return (u, v, z) if along == "x" else (v, u, z)
    bay, pier = (x1 - x0) / count, .3
    for i in range(count):
        left, right = x0 + bay * i + pier, x0 + bay * (i + 1) - pier
        r, mid = (right - left) / 2, (left + right) / 2
        spring = max(z0 + .6, z1 - r - .45)
        rise = z1 - .4 - spring
        curve = [(mid - r * math.cos(math.pi * k / 8), spring + rise * math.sin(math.pi * k / 8)) for k in range(9)]
        for (ax, az), (cx, cz) in zip(curve, curve[1:]):
            for v in (y, y + deep):
                b.face(paint, at(ax, v, az), at(cx, v, cz), at(cx, v, z1), at(ax, v, z1))
            b.face(paint, at(ax, y, az), at(cx, y, cz), at(cx, y + deep, cz), at(ax, y + deep, az))
        for u0, u1 in ((x0 + bay * i, left), (right, x0 + bay * (i + 1))):
            pillar(b, paint, at, u0, u1, y, y + deep, z0, z1)


def pillar(b, paint, at, u0, u1, v0, v1, z0, z1):
    (ax, ay, _), (cx, cy, _) = at(u0, v0, 0), at(u1, v1, 0)
    b.box(paint, min(ax, cx), min(ay, cy), z0, max(ax, cx), max(ay, cy), z1)


def wing(b, x0, y0, x1, y1, z0, z1, rise):
    """A plastered block under a clay hip roof with a stone foot."""
    b.box(PLASTER, x0, y0, z0, x1, y1, z1)
    b.box(STONE, x0 - .12, y0 - .12, z0 - .4, x1 + .12, y1 + .12, z0 + .8)
    b.hip(CLAY, x0, y0, x1, y1, z1, z1 + rise, .8)


def grilles(b, wall, u0, u1, count, low, wide=1.1, tall=1.9):
    """Deep windows with dark shutters and an iron rail under each."""
    axis, spot, sign = wall
    b.windows(wall, u0, u1, count, low, wide, tall, "wood")
    gap = (u1 - u0) / count
    for i in range(count):
        mid = u0 + gap * (i + .5)
        lo, hi = sorted((spot, spot + sign * .4))
        b.box(IRON, *((mid - .8, lo, low - .1, mid + .8, hi, low + .02) if axis == "y" else (lo, mid - .8, low - .1, hi, mid + .8, low + .02)))
        for k in range(7):
            u, v = mid - .75 + k * .25, spot + sign * .37
            x, y = (u, v) if axis == "y" else (v, u)
            b.box(IRON, x - .02, y - .02, low, x + .02, y + .02, low + .9)


def hacienda(b, w, d, h, n):
    """Three wings round a courtyard, closed in front by the arches and tall wings in kit_tapia.py."""
    deep, top, half, back = 9.0, 7.4, w / 2, -d / 2
    inner = d / 2 - 13          # the courtyard's edge on the entrance side
    b.box(STONE, -half - 1, back - 1, -.4, half + 1, d / 2 + .6, .12)
    wing(b, -half, back, -half + deep, inner, 0, top, 2.6)
    wing(b, half - deep, back, half, inner, 0, top, 2.6)
    wing(b, -half + deep, back, half - deep, back + deep, 0, top, 2.6)
    kit_tapia.front(b, half, inner, d / 2 - FORWARD, d / 2)
    courtyard(b, half - deep, back + deep, inner)
    for wall in (("x", -half, -1), ("x", half, 1)):
        for low in (1.0, 4.6):
            grilles(b, wall, back + 1, inner - 1, 5, low)
    for low in (1.0, 4.6):
        grilles(b, ("y", back, -1), -half + 1, half - 1, 10, low)


def courtyard(b, half, back, front):
    """Arcades on all four sides, open to the hall in front, and a tiled pool in the middle."""
    b.box(CLAY, -half, back, .1, half, front, .16)
    arches(b, -half, half, back + 2.2, .1, 3.8, 7, .4)
    for x in (-half + 2.2, half - 2.6):
        arches(b, back, front, x, .1, 3.8, 4, .4, along="y")
    for x0, y0, x1, y1 in ((-half, back, half, back + 2.6), (-half, back, -half + 2.6, front), (half - 2.6, back, half, front)):
        b.box(PLASTER, x0, y0, 3.8, x1, y1, 3.95, CLAY)
    for wall, u0, u1, count in ((("x", -half, 1), back + 1, front - 1, 5), (("x", half, -1), back + 1, front - 1, 5), (("y", back, 1), -half + 1, half - 1, 8)):
        b.windows(wall, u0, u1, count, 4.6, 1.0, 1.9, "wood")
        b.windows(wall, u0, u1, count - 1, .16, 1.2, 2.5, "wood")
    for i in range(3):
        b.box(STONE, -9.6, front - 1.1 - (i + 1) * .4, .1, 9.6, front - 1.1 - i * .4, .6 - (i + 1) * .12)
    fountain_and_pots(b, half, back, front)


def fountain_and_pots(b, half, back, front):
    mid = (back + front) / 2
    b.tube(STONE, 0, mid, .1, .75, 2.4, sides=8)
    b.tube("pool", 0, mid, .7, .78, 2.0, sides=8)
    b.tube(STONE, 0, mid, .7, 2.3, .28, .2, 8)
    b.tube(STONE, 0, mid, 1.9, 2.2, .3, 1.0, 10)
    for x in (-half + 3.4, half - 3.4):
        for y in (back + 3.4, front - 3.4):
            b.tube(CLAY, x, y, .1, .7, .35, .5, 8)
            b.tube(BOX, x, y, .7, 1.7, .55, .3, 7)


def guest_house(b, w, d, h, n):
    """One floor, an arched porch and a chimney."""
    front = d / 2 - 3
    wing(b, -w / 2, -d / 2, w / 2, front, 0, 3.9, h - 3.9)
    arches(b, -w / 2, w / 2, d / 2 - .45, 0, 3.3, 5)
    b.lean(CLAY, -w / 2 - .4, w / 2 + .4, front, d / 2 + .5, 4.1, 3.2)
    b.box(CLAY, -w / 2, front, -.3, w / 2, d / 2, .1)
    b.pane(("y", front, 1), 0, .1, 1.3, 2.4, glass="door")
    grilles(b, ("y", front, 1), -w / 2 + .5, -1.4, 2, 1.0)
    grilles(b, ("y", front, 1), 1.4, w / 2 - .5, 2, 1.0)
    grilles(b, ("x", -w / 2, -1), -d / 2 + .5, front - .5, 2, 1.0)
    grilles(b, ("x", w / 2, 1), -d / 2 + .5, front - .5, 2, 1.0)
    b.box(PLASTER, w / 4, -d / 4, 4, w / 4 + 1.1, -d / 4 + 1.1, h + .7)
    b.box("lamp", -.15, front, 2.8, .15, front + .2, 3.1)


def edge_wall(b, x0, y0, x1, y1, side, low=-5.0, top=.55):
    """A retaining wall along the water, thick on the land side, with a coping you can lean on."""
    thick = 1.9
    if x0 == x1:
        lo, hi = sorted((x0, x0 + side * thick))
        b.box(STONE, lo, y0, low, hi, y1, .06)
        lo, hi = sorted((x0, x0 + side * .5))
        b.box(PLASTER, lo, y0, .06, hi, y1, top, STONE)
        return
    lo, hi = sorted((y0, y0 + side * thick))
    b.box(STONE, x0, lo, low, x1, hi, .06)
    lo, hi = sorted((y0, y0 + side * .5))
    b.box(PLASTER, x0, lo, .06, x1, hi, top, STONE)


def moat(b, w, d, h, n):
    """All the stonework round the water. Heights are from the ground of the garden."""
    (ix, iy), (ox, oy), gap = MOAT_IN, MOAT_OUT, CHANNEL / 2
    for s in (1, -1):
        edge_wall(b, -ix, s * iy, ix, s * iy, -s)
        at = CHANNELS[0][0] if s > 0 else CHANNELS[1][0]
        edge_wall(b, -ox - 1.9, s * oy, at - gap, s * oy, s)
        edge_wall(b, at + gap, s * oy, ox + 1.9, s * oy, s)
    for x, end, landing, s in ((-ix, iy, 7, 1), (-ox, oy, 42, -1)):
        edge_wall(b, x, -end, x, landing, s)
        edge_wall(b, x, landing, x, landing + 2.2, s, top=.06)
        edge_wall(b, x, landing + 2.2, x, end, s)
        water_steps(b, x, x - s * 2, landing)
    for y0, y1, x, s in ((-iy, -4.2, ix, -1), (4.2, iy, ix, -1), (-oy, -4.2, ox, 1), (4.2, oy, ox, 1)):
        edge_wall(b, x, y0, x, y1, s)
    for x, s in ((ix, -1), (ox, 1)):
        edge_wall(b, x, -4.2, x, 4.2, s, top=.06)
    for at, way in CHANNELS:
        channel(b, at, way, gap, oy)
    bridge(b, ix, ox)
    gatehouse(b, ix - 2.2)


def water_steps(b, x0, x1, landing):
    """The only way out of the water: a stair along the wall from under the surface to a landing."""
    x0, x1 = sorted((x0, x1))
    b.box(STONE, x0, landing, -5, x1, landing + 2.2, .06)
    low, run = -5.0, 15.0
    b.face(STONE, (x0, landing - run, low), (x1, landing - run, low), (x1, landing, .06), (x0, landing, .06))
    for x in (x0, x1):
        b.face(STONE, (x, landing - run, low - .9), (x, landing, low - .9), (x, landing, .06), (x, landing - run, low))
    for i in range(24):
        y, z = landing - run + i * run / 24, low + (.06 - low) * i / 24
        b.box(PLASTER, x0, y, z, x1, y + .14, z + .03)


def channel(b, at, way, gap, start):
    """Walls out to the shore, and an iron grate under a footbridge."""
    end = start + 46
    y0, y1 = sorted((way * start, way * end))
    for s in (1, -1):
        edge_wall(b, at + s * gap, y0, at + s * gap, y1, s, top=.3)
    lo, hi = sorted((way * (start + 12), way * (start + 15.6)))
    b.box(STONE, at - gap - 1.9, lo, -.5, at + gap + 1.9, hi, .1)
    for y in (lo, hi - .25):
        for x0, x1 in ((at - gap - 1.9, at + gap + 1.9),):
            b.box(PLASTER, x0, y, .1, x1, y + .25, .95, STONE)
    middle, seaward = (lo + hi) / 2, way * (start + 16.4)
    for i in range(25):
        x = at - gap + .16 + i * (gap * 2 - .32) / 24
        b.box(IRON, x - .05, middle - .05, -6.6, x + .05, middle + .05, -.5)
    for z in (-5.6, -4.0, -2.55, -1.2):
        b.box(IRON, at - gap, middle - .09, z, at + gap, middle + .09, z + .14)
    for s in (1, -1):
        x = at + s * (gap + 1.2)
        b.box(STONE, x - .7, seaward - .7, 0, x + .7, seaward + .7, 2.6)
        b.box("lamp", x - .22, seaward - .22, 2.6, x + .22, seaward + .22, 3.1)


def bridge(b, x0, x1):
    """Three stone arches over the moat, wide enough for a car."""
    b.box(STONE, x0 - 2, -3.6, -.25, x1 + 2, 3.6, .1, GRAVEL)
    for y in (-3.6, 3.25):
        arches(b, x0, x1, y, -4.6, -.2, 3, .35, STONE)
        b.box(PLASTER, x0 - 2, y, .1, x1 + 2, y + .35, 1.05, STONE)
    for x in (x0 - 1.4, x1 + 1.4):
        for y in (-3.4, 3.4):
            b.box(STONE, x - .5, y - .5, 0, x + .5, y + .5, 2.2)
            b.box("lamp", x - .2, y - .2, 2.2, x + .2, y + .2, 2.7)


def gatehouse(b, x):
    """An arch with a tiled cap and iron gates standing open."""
    for y0, y1 in ((-6.4, -3.6), (3.6, 6.4)):
        b.box(PLASTER, x - 1.4, y0, 0, x + 1.4, y1, 5.6)
    arches(b, -3.6, 3.6, x - 1.4, 0, 5.6, 1, 2.8, along="y")
    b.hip(CLAY, x - 1.4, -6.4, x + 1.4, 6.4, 5.6, 7.4, .5)
    for y in (-3.4, 3.4):
        for k in range(10):
            b.box(IRON, x - 1.5 - k * .3, y - .03, .1, x - 1.44 - k * .3, y + .03, 3.2)
        for z in (.4, 1.8, 3.1):
            b.box(IRON, x - 4.4, y - .03, z, x - 1.4, y + .03, z + .08)


def parterre(b, w, d, h, n):
    """Clipped hedges in a pattern round beds of roses, on gravel."""
    b.box(GRAVEL, -w / 2, -d / 2, -.2, w / 2, d / 2, .06)
    for x0, y0, x1, y1 in ((-w / 2 + .6, -d / 2 + .6, w / 2 - .6, d / 2 - .6),):
        for a in ((x0, y0, x1, y0 + .5), (x0, y1 - .5, x1, y1), (x0, y0, x0 + .5, y1), (x1 - .5, y0, x1, y1)):
            b.box(BOX, a[0], a[1], 0, a[2], a[3], .7)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bed(b, sx * w / 4, sy * d / 4, w / 2 - 3.6, d / 2 - 3.6, (sx * sy + n) % 2)
    b.tube(STONE, 0, 0, 0, .5, 1.5, sides=8)
    b.tube(CLAY, 0, 0, .5, 1.3, .5, .75, 8)
    for i in range(12):
        a = i * math.tau / 12
        b.face(("agave", "leaf2")[i % 2], (-math.sin(a) * .1, math.cos(a) * .1, 1.25), (math.sin(a) * .1, -math.cos(a) * .1, 1.25), (math.cos(a) * .9, math.sin(a) * .9, 2.2))


def bed(b, x, y, w, d, kind):
    for r, paint, z in ((1.0, BOX, .5), (.82, "earth", .12)):
        b.box(paint, x - w / 2 * r, y - d / 2 * r, 0, x + w / 2 * r, y + d / 2 * r, z if paint == BOX else .55)
    across, deep = max(2, int(w * .82 / .8)), max(2, int(d * .82 / .8))
    for i in range(across):
        for j in range(deep):
            u, v = x - w * .41 + w * .82 * (i + .5) / across, y - d * .41 + d * .82 * (j + .5) / deep
            b.tube((ROSE, GOLD, "flower")[(i + j + kind) % 3 if kind else (i // 2) % 2], u, v, .55, .95 + (i * 3 + j) % 3 * .1, .3, .14, 5)


def pool_terrace(b, w, d, h, n):
    """A tiled pool with a deck, loungers' space and a shaded bar."""
    b.box(CLAY, -w / 2, -d / 2, -.3, w / 2, d / 2, .1)
    b.box(STONE, -w / 2 + 3, -d / 2 + 3, .1, w / 2 - 3, d / 2 - 6, .22)
    b.box("pool", -w / 2 + 3.6, -d / 2 + 3.6, .2, w / 2 - 3.6, d / 2 - 6.6, .26)
    for x in (-w / 2 + 1, w / 2 - 1):
        for y in (d / 2 - 4.4, d / 2 - .6):
            b.box(BEAM, x - .15, y - .15, .1, x + .15, y + .15, 2.9)
    for i in range(14):
        x = -w / 2 + .6 + (w - 1.2) * i / 13
        b.box(BEAM, x - .07, d / 2 - 5, 2.9, x + .07, d / 2 - .1, 3.08)
    b.box(PLASTER, -3, d / 2 - 2.2, .1, 3, d / 2 - 1.5, 1.2, "wood")
    b.box("lamp", -2, d / 2 - 2.6, 2.8, 2, d / 2 - 2.5, 2.88)


def helipad(b, w, d, h, n):
    r = w / 2
    b.tube("concrete", 0, 0, -.3, .18, r, sides=28)
    for i in range(28):
        a, c = i * math.tau / 28, (i + 1) * math.tau / 28
        b.face("whitepaint", *[(math.cos(t) * k, math.sin(t) * k, .2) for t, k in ((a, r * .82), (c, r * .82), (c, r * .9), (a, r * .9))])
        if i % 4 == 0:
            b.box("lamp", math.cos(a) * r * .96 - .1, math.sin(a) * r * .96 - .1, .18, math.cos(a) * r * .96 + .1, math.sin(a) * r * .96 + .1, .3)
    for x0, y0, x1, y1 in ((-1.9, -2.6, -1.1, 2.6), (1.1, -2.6, 1.9, 2.6), (-1.2, -.4, 1.2, .4)):
        b.box("whitepaint", x0, y0, .18, x1, y1, .205)


def private_heli(b, w, d, h, n):
    from kit_security import helicopter
    helicopter(b, w, d, h, IRON, GOLD, blades=4)


def manor_pier(b, w, d, h, n):
    """Stone at the shore end, timber beyond, with a wide head. Runs out toward +Y."""
    b.box("deck", -w / 2, -d / 2, 1.05, w / 2, d / 2, 1.3)
    b.box("deck", -13, d / 2 - 6, 1.05, 13, d / 2, 1.3)
    b.box(STONE, -w / 2 - .6, -d / 2 - 7, -2, w / 2 + .6, -d / 2 + 4, 1.31)
    for i in range(int(d / 5)):
        y = -d / 2 + 5 + i * 5
        for x in (-w / 2 + .2, w / 2 - .2):
            b.box("wood", x - .2, y - .2, -9, x + .2, y + .2, 2.1 if i % 2 else 1.05)
            if i % 2:
                b.box("lamp", x - .14, y - .14, 2.1, x + .14, y + .14, 2.4)
    for x in range(-12, 13, 4):
        b.box("wood", x - .2, d / 2 - .4, -9, x + .2, d / 2, 1.9)
    b.box(PLASTER, -11, d / 2 - 5, 1.3, -7, d / 2 - 1.5, 3.6)
    b.hip(CLAY, -11, d / 2 - 5, -7, d / 2 - 1.5, 3.6, 5.0, .5)
