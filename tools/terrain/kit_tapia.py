"""The front of Hacienda Tapia, after Vizcaya's west front, and the towers and defences round the island.

Two tall wings under deep eaves, a lower middle with three arches, and grand blue doors that
open onto the courtyard. The door leaves are separate meshes (door_leaf) so they can swing.
"""
import math

STUCCO, STONE, CLAY, EAVE = (.86, .75, .67), (.62, .56, .46), (.52, .21, .11), (.20, .12, .07)
BLUE, GOLD, IRON, FERN = (.015, .13, .48), (.86, .60, .10), (.05, .05, .055), (.12, .34, .06)
ROCK, CEMENT = [(.44, .42, .38), (.36, .35, .32), (.52, .49, .43)], (.58, .57, .54)
WING, HIGH, FLOOR = 13.0, 11.4, .6          # width and height of the tall wings, and how far the hall stands above the garden
BAYS = (-6.2, 0.0, 6.2)
SPAN, SPRING, CROWN = 3.6, 3.9, 5.7          # clear width of an arch, where it starts to curve, its top


def front(b, half, inner, face, edge):
    """Everything forward of the courtyard. inner is the courtyard's edge, face the middle wall, edge the front of the wings."""
    for s in (1, -1):
        tall_wing(b, s, half, inner, edge)
    middle(b, half - WING, inner, face)
    steps(b, half - WING, face, edge)
    for s in (1, -1):
        urn(b, s * (half - WING - .9), edge + 1.6, FLOOR, 2.0)
        urn(b, s * 3.1, face - .5, 8.5, .9)


def tall_wing(b, s, half, inner, edge):
    x0, x1 = sorted((s * half, s * (half - WING)))
    b.box(STUCCO, x0, inner, 0, x1, edge, HIGH)
    b.box(STONE, x0 - .14, inner - .14, -.4, x1 + .14, edge + .14, 1.0)
    for z in (4.9, 8.4):
        b.box(STONE, x0 - .1, inner, z, x1 + .1, edge + .1, z + .22)
    b.box(EAVE, x0 - 1.3, inner - 1.3, HIGH, x1 + 1.3, edge + 1.3, HIGH + .16)
    for k in range(12):
        x = x0 - .9 + (x1 - x0 + 1.8) * k / 11
        b.box(EAVE, x - .09, edge, HIGH - .34, x + .09, edge + 1.1, HIGH)
    b.hip(CLAY, x0, inner, x1, edge, HIGH + .3, HIGH + 3.2, 1.5)
    for x in (x0, x1):
        quoins(b, x, edge)
    for u in (.27, .73):
        x = x0 + (x1 - x0) * u
        stone_window(b, x, edge, 1.5, 1.35, 2.7)
        stone_window(b, x, edge, 5.7, 1.2, 1.9)
        stone_window(b, x, edge, 9.0, 1.15, 1.35)
    side_windows(b, s * half, s, inner, edge)
    side_windows(b, s * (half - WING), -s, edge - 5, edge)


def quoins(b, x, edge):
    """Long and short stones up a corner."""
    for k in range(20):
        wide = .85 if k % 2 else .5
        z = 1.0 + k * .52
        b.box(STONE, x - wide, edge - wide, z, x + wide, edge + .09, z + .46)


def stone_window(b, x, y, low, wide, tall):
    b.box(STONE, x - wide / 2 - .32, y, low - .3, x + wide / 2 + .32, y + .14, low + tall + .34)
    b.box(STONE, x - wide / 2 - .5, y, low + tall + .34, x + wide / 2 + .5, y + .34, low + tall + .5)
    b.box("wood", x - wide / 2, y, low, x + wide / 2, y + .17, low + tall)
    for k in range(int(tall / .22)):
        b.box(EAVE, x - wide / 2 + .06, y, low + .08 + k * .22, x + wide / 2 - .06, y + .2, low + .16 + k * .22)


def side_windows(b, x, s, y0, y1):
    lo, hi = sorted((x, x + s * .14))
    for low, tall in ((1.5, 2.7), (5.7, 1.9), (9.0, 1.35)):
        for k in range(2):
            y = y0 + (y1 - y0) * (k + .5) / 2
            b.box(STONE, lo, y - .95, low - .3, hi, y + .95, low + tall + .4)
            lo2, hi2 = sorted((x, x + s * .18))
            b.box("wood", lo2, y - .62, low, hi2, y + .62, low + tall)


def middle(b, half, inner, face):
    """A hall open at both ends through three arches, under a flat roof with a band of tile."""
    for y, out in ((face, 1), (inner, -1)):
        arcade(b, half, y, out)
    for s in (1, -1):
        lo, hi = sorted((s * half, s * (half - .3)))
        b.box(STUCCO, lo, inner + .04, 0, hi, face - .04, 7.4)
    b.box(STONE, -half, inner - 1.1, -.4, half, face + 1.1, FLOOR)
    for i in range(int(half * 2)):
        for j in range(int(face - inner)):
            if (i + j) % 2:
                b.face(CLAY, *[(-half + i + u, inner + j + v, FLOOR + .012) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
    b.box(EAVE, -half + .3, inner + .5, 6.3, half - .3, face - .5, 6.5)
    b.box(STUCCO, -half + .02, inner + .1, 6.5, half - .02, face - .1, 7.86, "flatroof")
    b.lean(CLAY, -half, half, face - 1.5, face + .7, 8.5, 7.8)
    b.box(STONE, -half, face - .1, 7.5, half, face + .45, 7.75)
    for x in BAYS:
        b.box(IRON, x - .02, (inner + face) / 2 - .02, 5.2, x + .02, (inner + face) / 2 + .02, 6.3)
        b.box("lamp", x - .2, (inner + face) / 2 - .2, 4.6, x + .2, (inner + face) / 2 + .2, 5.2)
    for s in (1, -1):
        b.box(IRON, s * (half - .5) - .05, face + .02, 1.0, s * (half - .5) + .05, face + .14, 7.4)          # downpipes


def arcade(b, half, y, out):
    """A wall with three tall arches, paired columns between them, stone round each and swags of blue and gold."""
    lo, hi = sorted((y, y - out * .5))
    edges = [-half, *[e for x in BAYS for e in (x - SPAN / 2, x + SPAN / 2)], half]
    for x0, x1 in zip(edges[::2], edges[1::2]):
        b.box(STUCCO, x0, lo, 0, x1, hi, CROWN + .6)
    b.box(STUCCO, -half, lo, CROWN + .6, half, hi, 7.9)
    for x in BAYS:
        ring(b, x, lo, hi, y, out)
        swag(b, x, y - out * .25)
        for s in (1, -1):
            for off in (.27, .82):
                column(b, x + s * (SPAN / 2 + off), y + out * .34)


def curve(x, r, steps=10):
    return [(x - r * math.cos(math.pi * k / steps), SPRING + (CROWN - SPRING) * (r / (SPAN / 2)) * math.sin(math.pi * k / steps)) for k in range(steps + 1)]


def ring(b, x, lo, hi, y, out):
    """The wall above an arch, its underside, and the stone band on its face."""
    inner, outer = curve(x, SPAN / 2), curve(x, SPAN / 2 + .42)
    top = CROWN + .6
    for (a, c), (o, p) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
        for v in (lo, hi):
            b.face(STUCCO, (a[0], v, a[1]), (c[0], v, c[1]), (c[0], v, top), (a[0], v, top))
        b.face(STONE, (a[0], lo, a[1]), (c[0], lo, c[1]), (c[0], hi, c[1]), (a[0], hi, a[1]))
        f = y + out * .1
        b.face(STONE, (a[0], f, a[1]), (c[0], f, c[1]), (p[0], f, p[1]), (o[0], f, o[1]))
        b.face(STONE, (o[0], f, o[1]), (p[0], f, p[1]), (p[0], y, p[1]), (o[0], y, o[1]))
    b.box(STONE, x - .28, min(y, y + out * .2), CROWN - .1, x + .28, max(y, y + out * .2), CROWN + .7)


def swag(b, x, y):
    """Drapery in the head of an arch: blue cloth looped up with gold."""
    r = SPAN / 2 - .05
    rim = curve(x, r)
    for k, (a, c) in enumerate(zip(rim, rim[1:])):
        drop = [SPRING + .35 + .5 * abs(math.sin(math.pi * 3 * (k + i) / 10)) for i in (0, 1)]
        b.face(BLUE, (a[0], y, max(a[1], drop[0])), (c[0], y, max(c[1], drop[1])), (c[0], y, drop[1]), (a[0], y, drop[0]))
        b.face(GOLD, (a[0], y + .02, drop[0]), (c[0], y + .02, drop[1]), (c[0], y + .02, drop[1] + .13), (a[0], y + .02, drop[0] + .13))
        b.face(GOLD, (a[0], y - .02, drop[0]), (c[0], y - .02, drop[1]), (c[0], y - .02, drop[1] + .13), (a[0], y - .02, drop[0] + .13))


def column(b, x, y):
    b.box(STONE, x - .27, y - .27, 0, x + .27, y + .27, FLOOR + .5)
    b.tube(STONE, x, y, FLOOR + .5, SPRING - .3, .2, .17, 8)
    b.box(STONE, x - .27, y - .27, SPRING - .3, x + .27, y + .27, SPRING + .05)


def door_leaf(b, w, d, h, n):
    """Half of one of the grand doors: blue panels with gold beading. Hinged at the origin, closed along +X."""
    wide, tall = SPAN / 2 - .03, SPRING + .5 - FLOOR
    b.box(BLUE, 0, -.05, .02, wide, .05, tall)
    for z0, z1 in ((.25, 1.15), (1.35, 2.55), (2.75, tall - .2)):
        for y in (-.075, .055):
            b.box(GOLD, .2, y, z0, wide - .2, y + .02, z0 + .05)
            b.box(GOLD, .2, y, z1 - .05, wide - .2, y + .02, z1)
            for x in (.2, wide - .25):
                b.box(GOLD, x, y, z0, x + .05, y + .02, z1)
            b.tube(GOLD, wide / 2, y, (z0 + z1) / 2 - .16, (z0 + z1) / 2 + .16, .12, .12, 6)
    b.box(GOLD, wide - .16, -.14, 1.0, wide - .08, .14, 1.5)


def door_spots(inner, face):
    """Where each leaf hangs, in the house's own metres: hinge across, along, turn when shut, and which way it opens."""
    return [(x + s * SPAN / 2, y, 0 if s < 0 else 180, s * -out) for y, out in ((face - .25, 1), (inner + .25, -1)) for x in BAYS for s in (-1, 1)]


def steps(b, half, face, edge):
    """Broad steps the width of the middle, up to the hall, with a low wall each side."""
    count, start = 4, face + 1.1
    for i in range(count):
        z = FLOOR * (1 - (i + 1) / (count + 1))
        b.box(STONE, -half, start + i * .42 - .02 * (i == 0), -.4 - .01 * i, half, start + (i + 1) * .42, z)
    for s in (1, -1):
        x0, x1 = sorted((s * half, s * (half - 1.8)))
        b.box(STONE, x0, edge, -.4, x1, edge + 3.2, FLOOR)
        planter(b, (x0 + x1) / 2, edge + 2.4)
    for x in (-3.1, 3.1):
        b.tube(CLAY, x, start - .4, FLOOR, FLOOR + .8, .42, .56, 8)
        b.tube(FERN, x, start - .4, FLOOR + .8, FLOOR + 3.0, .5, .1, 7)


def planter(b, x, y):
    b.tube(CLAY, x, y, FLOOR, FLOOR + .6, .34, .46, 8)
    for i in range(9):
        a = i * math.tau / 9
        b.face(("agave", FERN)[i % 2], (x - math.sin(a) * .1, y + math.cos(a) * .1, FLOOR + .6), (x + math.sin(a) * .1, y - math.cos(a) * .1, FLOOR + .6), (x + math.cos(a) * .95, y + math.sin(a) * .95, FLOOR + 1.5))


def urn(b, x, y, z, size):
    """A carved urn on a pedestal."""
    b.box(STONE, x - .55 * size / 2, y - .55 * size / 2, z - .4, x + .55 * size / 2, y + .55 * size / 2, z + .75 * size)
    b.tube(STONE, x, y, z + .75 * size, z + .95 * size, .14 * size, .14 * size, 8)
    b.tube(STONE, x, y, z + .95 * size, z + 1.45 * size, .16 * size, .36 * size, 8)
    b.tube(STONE, x, y, z + 1.45 * size, z + 1.7 * size, .3 * size, .1 * size, 8)


def reflecting_pool(b, w, d, h, n):
    """A long low basin with round ends set in the lawn, reeds at both ends."""
    def outline(grow):
        r = d / 2 + grow
        run = w / 2 - d / 2
        return [(math.copysign(run, math.cos(a)) + math.cos(a) * r, math.sin(a) * r) for a in (math.pi * 2 * k / 28 + .056 for k in range(28))]
    rim, water = outline(0), outline(-.45)
    for (a, c), (e, g) in zip(zip(rim, rim[1:] + rim[:1]), zip(water, water[1:] + water[:1])):
        b.face(STONE, (*a, -.2), (*c, -.2), (*c, .34), (*a, .34))
        b.face(STONE, (*a, .34), (*c, .34), (*g, .34), (*e, .34))
        b.face(STONE, (*e, .34), (*g, .34), (*g, .16), (*e, .16))
    b.face("pool", *[(*p, .2) for p in water])
    for s in (1, -1):
        for k in range(26):
            a, r = k * 2.4, .25 + (k % 7) * .16
            x, y, tall = s * (w / 2 - 1.5) + math.cos(a) * r, math.sin(a) * r, .9 + (k % 5) * .2
            b.face(FERN if k % 3 else GOLD, (x - .05, y, .2), (x + .05, y, .2), (x + math.cos(a) * .35, y + math.sin(a) * .35, .2 + tall))


# ---- round the island ----

def manor_tower(b, w, d, h, n):
    """A plastered watchtower: battered foot, an open gallery under a tiled cap, a searchlight and a ladder."""
    r, deck = w / 2 - .8, h - 4.2
    foot(b, r + .9, r + .2, -1.5, 1.4)
    square(b, STUCCO, r, 1.2, deck)
    for z in (3.4, deck - 1.8):
        for s in (1, -1):
            b.box(IRON, s * r - .06, -.16, z, s * r + .06, .16, z + 1.0)
            b.box(IRON, -.16, s * r - .06, z, .16, s * r + .06, z + 1.0)
    square(b, STONE, r + .75, deck, deck + .3)
    for k in range(4):
        a = math.pi / 2 * k
        for off in range(-2, 3):
            x, y = (r + .55) * math.cos(a) - off * .55 * math.sin(a), (r + .55) * math.sin(a) + off * .55 * math.cos(a)
            b.box(STONE, x - .1, y - .1, deck - .5, x + .1, y + .1, deck)
    gallery(b, r + .7, deck + .3, h)
    b.box(IRON, r - .1, -.35, 0, r + .05, -.28, deck)
    b.box(IRON, r - .1, .28, 0, r + .05, .35, deck)
    for k in range(int(deck / .4)):
        b.box(IRON, r, -.3, .3 + k * .4, r + .06, .3, .34 + k * .4)


def foot(b, wide, narrow, z0, z1):
    """A base with sloping sides."""
    low, high = ([(sx * r, sy * r, z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, z in ((wide, z0), (narrow, z1)))
    for i in range(4):
        b.face(STONE, low[i], low[(i + 1) % 4], high[(i + 1) % 4], high[i])
    b.face(STONE, *high)


def square(b, paint, r, z0, z1):
    b.box(paint, -r, -r, z0, r, r, z1)


def gallery(b, r, z, top):
    for s in (1, -1):
        b.box(STUCCO, -r, s * r - .1, z, r, s * r + .1, z + 1.05, STONE)
        b.box(STUCCO, s * r - .1, -r, z, s * r + .1, r, z + 1.05, STONE)
        for t in (1, -1):
            b.box(STUCCO, s * (r - .22) - .22, t * (r - .22) - .22, z, s * (r - .22) + .22, t * (r - .22) + .22, top - 1.5)
    b.hip(CLAY, -r, -r, r, r, top - 1.4, top, .55)
    b.box(IRON, -.3, r - .3, z + 1.05, .3, r + .3, z + 1.2)
    b.tube("metal", 0, r + .05, z + 1.2, z + 1.75, .3, .34, 8)
    b.box("lamp", -.24, r + .3, z + 1.26, .24, r + .42, z + 1.7)


def rock_armour(b, w, d, h, n):
    """Ten metres of heavy stone and cast tetrapods along a beach, with a storm wall behind."""
    b.box(CEMENT, -w / 2, -d / 2, -1.2, w / 2, -d / 2 + .5, 1.5, STONE)
    for k in range(26):
        x, y = -w / 2 + (k * 3.7 % w), -d / 2 + 1.1 + (k * 2.3 % (d - 2.0))
        s, z = .55 + (k * 7 % 5) * .13, .8 - (y + d / 2) / d * 1.7
        boulder(b, x, y, z, s, ROCK[(k + n) % 3], k + n)
    for k in range(4):
        tetrapod(b, -w / 2 + 1.4 + k * w / 4 + (k % 2) * .5, d / 2 - 1.0 - (k % 2) * 1.3, -.55, 1.0, k + n)


def boulder(b, x, y, z, s, paint, seed):
    pts = []
    for ring_, (r, up) in enumerate(((.55, -.6), (1.0, -.1), (.8, .45))):
        pts.append([(x + math.cos(a) * r * s * jig, y + math.sin(a) * r * s * (2 - jig), z + up * s) for a, jig in ((i * math.tau / 6 + ring_ * .5, .85 + (seed * 31 + i * 17 + ring_ * 7) % 10 * .03) for i in range(6))])
    for low, up in zip(pts, pts[1:]):
        for i in range(6):
            b.face(paint, low[i], low[(i + 1) % 6], up[(i + 1) % 6], up[i])
    b.face(paint, *pts[-1])


def tetrapod(b, x, y, z, s, seed):
    """Four stubby legs from a middle, one of them up."""
    mid = (x, y, z + .75 * s)
    turn = seed * .9
    ends = [(0, 0, 1.0)] + [(math.cos(turn + k * math.tau / 3) * .94, math.sin(turn + k * math.tau / 3) * .94, -.33) for k in range(3)]
    for dx, dy, dz in ends:
        limb(b, CEMENT, mid, (mid[0] + dx * 1.15 * s, mid[1] + dy * 1.15 * s, mid[2] + dz * 1.15 * s), .36 * s, .25 * s)


def limb(b, paint, a, c, r0, r1, sides=6):
    """A tapering bar between any two points."""
    way = [c[i] - a[i] for i in range(3)]
    size = math.sqrt(sum(v * v for v in way)) or 1
    way = [v / size for v in way]
    side = (-way[1], way[0], 0) if abs(way[2]) < .95 else (1, 0, 0)
    k = math.hypot(*side[:2]) or 1
    side = (side[0] / k, side[1] / k, 0)
    up = (way[1] * side[2] - way[2] * side[1], way[2] * side[0] - way[0] * side[2], way[0] * side[1] - way[1] * side[0])

    def ring_(p, r):
        return [tuple(p[i] + (side[i] * math.cos(t) + up[i] * math.sin(t)) * r for i in range(3)) for t in (j * math.tau / sides for j in range(sides))]
    low, high = ring_(a, r0), ring_(c, r1)
    for j in range(sides):
        b.face(paint, low[j], low[(j + 1) % sides], high[(j + 1) % sides], high[j])
    b.face(paint, *high)


def boat_trap(b, w, d, h, n):
    """Crossed steel beams on a concrete foot, standing on the bed with their tips out of the water."""
    b.box(CEMENT, -1.1, -1.1, -.6, 1.1, 1.1, .5)
    for k in range(3):
        a = k * math.pi / 3 + n * .4
        c, s = math.cos(a), math.sin(a)
        limb(b, "rust", (-c * 1.5, -s * 1.5, .1), (c * 1.5, s * 1.5, h), .13, .13, 4)


def boom(b, w, d, h, n):
    """Twelve metres of floating barrier: steel drums, a net above and spikes to seaward."""
    for k in range(4):
        x = -w / 2 + 1.5 + k * w / 4
        limb(b, ("cone", "metal")[k % 2], (x - 1.2, 0, .05), (x + 1.2, 0, .05), .42, .42, 8)
        b.box("metal", x - .05, -.05, .4, x + .05, .05, 1.9)
        limb(b, IRON, (x, 0, .5), (x, 1.2, 1.1), .05, .02, 4)
    for z in (.9, 1.35, 1.8):
        b.box(IRON, -w / 2, -.02, z, w / 2, .02, z + .04)
    for k in range(25):
        x = -w / 2 + k * w / 24
        b.box(IRON, x - .015, -.015, .5, x + .015, .015, 1.85)
