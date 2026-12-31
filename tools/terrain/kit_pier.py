"""Mile End Pier: the long timber deck, the compass rose at its end, the tin roof bar and its tables.

The pier runs out toward +Y. Its middle is the origin and heights are from sea level.
"""
import math

from kit_letters import write

DECK, WIDE, HEAD, REACH = 2.0, 16.0, 30.0, 158.0          # height, width, width of the octagon at the end, length
CUT = HEAD * .293                                          # taken off each corner of the octagon
JOIN = REACH - HEAD + (WIDE / 2 - (HEAD / 2 - CUT))          # where the deck meets the octagon
LANDING = (61.5, 64.0)          # gap in the west rail for the water taxi stairs
ROSE = REACH - HEAD / 2
PLANKS = [(.170, .070, .036), (.150, .060, .032), (.190, .080, .042), (.140, .055, .030)]
CAP, SLAT, PILE, LEDGE = (.20, .030, .015), (.030, .165, .190), (.29, .155, .085), (.16, .19, .21)
TIN, SEAM = (.56, .59, .62), (.43, .46, .49)
NAVY, CREAM, TEAL, GOLD, RED, CORAL = (.012, .035, .085), (.72, .65, .48), (.015, .17, .21), (.62, .38, .06), (.46, .025, .025), (.72, .21, .12)
LIME, LIME2 = (.71, .80, .15), (.60, .70, .11)
BRIGHT = [(.68, .06, .11), (.03, .38, .37), (.83, .60, .03), (.20, .07, .32), (.80, .24, .05)]


def beam(b, paint, p, q, wide, z0, z1):
    """A box between two points on the plan, in any direction."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    long = math.hypot(dx, dy) or 1
    nx, ny = -dy / long * wide / 2, dx / long * wide / 2
    ring = [(p[0] + nx, p[1] + ny), (p[0] - nx, p[1] - ny), (q[0] - nx, q[1] - ny), (q[0] + nx, q[1] + ny)]
    for a, c in zip(ring, ring[1:] + ring[:1]):
        b.face(paint, (*a, z0), (*c, z0), (*c, z1), (*a, z1))
    b.face(paint, *[(*a, z1) for a in ring])
    b.face(paint, *[(*a, z0) for a in reversed(ring)])


def spaced(p, q, gap):
    """Points from p up to but not including q."""
    count = max(1, round(math.dist(p, q) / gap))
    return [(p[0] + (q[0] - p[0]) * i / count, p[1] + (q[1] - p[1]) * i / count) for i in range(count)]


def half_width(y):
    """Half the deck's width at a distance along the pier."""
    if y <= JOIN:
        return WIDE / 2
    return min(HEAD / 2, WIDE / 2 + y - JOIN, HEAD / 2 - (y - (REACH - CUT)))


def head_outline():
    h, c = HEAD / 2, HEAD / 2 - CUT
    return [(WIDE / 2, JOIN), (h, REACH - HEAD + CUT), (h, REACH - CUT), (c, REACH), (-c, REACH), (-h, REACH - CUT), (-h, REACH - HEAD + CUT), (-WIDE / 2, JOIN)]


def light_poles():
    """Where the string lights hang, side by side: two lists down the deck and one round the end."""
    side = [5 + 9 * i for i in range(14)]
    return [[(-WIDE / 2 + .25, y) for y in side], [(WIDE / 2 - .25, y) for y in side], [(x * .975, ROSE + (y - ROSE) * .975) for x, y in head_outline()]]


def mile_pier(b, w, d, h, n):
    start = len(b.verts)
    planking(b)
    under(b)
    rails(b)
    lights(b)
    taxi_landing(b)
    gateway(b)
    b.verts[start:] = [(x, y - d / 2, z) for x, y, z in b.verts[start:]]


def planking(b):
    """Boards laid across the pier, narrowing with the octagon, and a ramp up from the beach."""
    step, rows = .5, int(REACH / .5)
    turns = (JOIN, REACH - HEAD + CUT, REACH - CUT)
    for i in range(rows):
        y0, y1 = i * step, (i + 1) * step
        cuts = [y0, *[t for t in turns if y0 < t < y1], y1]
        for a, c in zip(cuts, cuts[1:]):
            ha, hc = half_width(a), half_width(c)
            b.face(PLANKS[(i * 7 + i // 5) % 4], (-ha, a, DECK), (ha, a, DECK), (hc, c, DECK), (-hc, c, DECK))
    b.face((.55, .52, .46), (-WIDE / 2, -7, 1.2), (WIDE / 2, -7, 1.2), (WIDE / 2, 0, DECK), (-WIDE / 2, 0, DECK))


def under(b):
    """Fascia, cross beams, bearing piles and the row of fender piles outside the rail."""
    edge = [(-WIDE / 2, 0), (WIDE / 2, 0), *head_outline()]
    for p, q in zip(edge[1:], edge[2:] + edge[:1]):
        beam(b, PILE, p, q, .2, DECK - .55, DECK - .01)
    beam(b, PILE, edge[0], edge[1], .2, DECK - .55, DECK - .01)
    for i in range(int(REACH / 6)):
        y = 3 + i * 6
        reach = half_width(y) - 1.2
        b.box(PILE, -reach, y - .15, DECK - .5, reach, y + .15, DECK - .1)
        for x in (-reach, -reach / 3, reach / 3, reach):
            b.tube(PILE, x, y, -11, DECK - .5, .2, sides=6)
    for i in range(23):
        y = 18 + i * 4.8
        for s in (-1, 1):
            if s < 0 or not 58 < y < 102:
                b.tube(PILE, s * (WIDE / 2 + 1.2), y, -11, 3.0 + (i * 3 + s) % 4 * .18, .24, .22, 7)


def rail(b, p, q):
    """Posts, three teal boards and a wide red-brown cap."""
    for x, y in spaced(p, q, 2.4):
        b.box(PILE, x - .07, y - .07, DECK, x + .07, y + .07, DECK + 1.0)
    for low in (.14, .42, .70):
        beam(b, SLAT, p, q, .05, DECK + low, DECK + low + .19)
    beam(b, CAP, p, q, .2, DECK + 1.0, DECK + 1.07)


def rails(b):
    x = WIDE / 2 - .1
    rail(b, (-x, 0), (-x, JOIN))
    rail(b, (x, 0), (x, LANDING[0]))
    rail(b, (x, LANDING[1]), (x, JOIN))
    ring = [(px * .993, ROSE + (py - ROSE) * .993) for px, py in head_outline()]
    for p, q in zip(ring, ring[1:]):
        rail(b, p, q)
    for s, y0, y1 in ((-1, 6, JOIN - 2), (1, 6, LANDING[0] - 1), (1, 104, JOIN - 2)):
        beam(b, LEDGE, (s * (WIDE / 2 + .22), y0), (s * (WIDE / 2 + .22), y1), .42, DECK + .93, DECK + .99)


def lights(b):
    """Poles with speakers, and bulbs on sagging wires between them."""
    for line in light_poles():
        for n, (x, y) in enumerate(line):
            b.tube(PILE, x, y, DECK, DECK + 4.4, .11, .09, 6)
            if n % 2:
                inward = -1 if x > 0 else 1
                b.box("rubber", *sorted((x + inward * .12, x + inward * .46))[:1], y - .16, DECK + 3.0, max(x + inward * .12, x + inward * .46), y + .16, DECK + 3.65)
        for p, q in zip(line, line[1:]):
            string(b, p, q, DECK + 4.3)


def string(b, p, q, z, sag=.55, bulbs=8):
    last = (*p, z)
    for k in range(1, bulbs + 1):
        t = k / bulbs
        here = (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z - sag * 4 * t * (1 - t))
        b.face("rubber", last, here, (here[0], here[1], here[2] + .03), (last[0], last[1], last[2] + .03))
        if k < bulbs:
            b.tube("lamp", here[0], here[1], here[2] - .17, here[2], .055, .03, 5)
        last = here


def taxi_landing(b):
    """Stairs down the west side to a floating dock, with steps into the water at its far end."""
    x0, x1, top = WIDE / 2, WIDE / 2 + 2.4, LANDING[1]
    b.box(PILE, x0, LANDING[0], DECK - .3, x1, top, DECK)
    b.face(PLANKS[0], (x0 + .1, top, DECK), (x1, top, DECK), (x1, top + 11, .5), (x0 + .1, top + 11, .5))
    for i in range(16):
        y, z = top + i * 11 / 16, DECK - i * 1.5 / 16
        b.box(PLANKS[2], x0 + .1, y, z - .06, x1, y + .12, z + .02)
    for y0, y1, z0, z1 in ((LANDING[0], top, DECK, DECK), (top, top + 11, DECK, .5)):
        b.face(CAP, (x1, y0, z0 + .95), (x1, y1, z1 + .95), (x1, y1, z1 + 1.03), (x1, y0, z0 + 1.03))
    b.box("deck", x0 + .3, top + 11, -.3, x0 + 4.4, top + 30, .5)
    b.face("deck", (x0 + .8, top + 30, .5), (x0 + 3.9, top + 30, .5), (x0 + 3.9, top + 37, -2.0), (x0 + .8, top + 37, -2.0))
    for x in (x0 + .3, x0 + 4.4):
        for y in (top + 12, top + 21, top + 29):
            b.tube(PILE, x, y, -11, 2.2, .18, sides=6)


def gateway(b):
    """The arch over the start of the deck, with the name on both sides."""
    for x in (-WIDE / 2 + .3, WIDE / 2 - .3):
        b.tube(PILE, x, 1, .6, DECK + 5.4, .24, .2, 8)
        b.box("lamp", x - .16, .84, DECK + 5.4, x + .16, 1.16, DECK + 5.8)
    reach, parts = WIDE / 2 - .3, 12
    for i in range(parts):
        x0, x1 = -reach + 2 * reach * i / parts, -reach + 2 * reach * (i + 1) / parts
        z0, z1 = (DECK + 4.1 + 1.0 * math.cos(x / reach * math.pi / 2) for x in (x0, x1))
        for y in (.92, 1.08):
            b.face(SLAT, (x0, y, z0), (x1, y, z1), (x1, y, z1 + 1.25), (x0, y, z0 + 1.25))
        b.face(CAP, (x0, .85, z0 + 1.25), (x1, .85, z1 + 1.25), (x1, 1.15, z1 + 1.25), (x0, 1.15, z0 + 1.25))

    def bend(u):
        return DECK + 4.72 + 1.0 * math.cos(u / reach * math.pi / 2)
    write(b, LIME, "MILE END PIER", .8, lambda u, v: (u, .89, bend(u) + v))
    write(b, LIME, "MILE END PIER", .8, lambda u, v: (-u, 1.11, bend(u) + v))


def disc(b, paint, r, z, sides=48):
    b.face(paint, *[(math.cos(i * math.tau / sides) * r, math.sin(i * math.tau / sides) * r, z) for i in range(sides)])


def point(b, angle, reach, waist, z, left, right):
    """One point of the star, light on one side and dark on the other. Angles are clockwise from north."""
    def at(a, r):
        return math.sin(a) * r, math.cos(a) * r, z
    spread = math.pi / 8 if waist > .9 else math.pi / 16
    b.face(left, (0, 0, z), at(angle, reach), at(angle - spread, waist))
    b.face(right, (0, 0, z), at(angle + spread, waist), at(angle, reach))


def ticks(b, r, z):
    """Thirty-two marks round the rim, longer every fourth."""
    for i in range(32):
        a, long, half = i * math.tau / 32, .05 if i % 4 else .085, .05 if i % 4 else .09
        c, s = math.cos(a), math.sin(a)
        b.face(NAVY, *[(s * u + c * v, c * u - s * v, z) for u, v in ((r * (.95 - long), -half), (r * (.95 - long), half), (r * .95, half), (r * .95, -half))])


def compass_rose(b, w, d, h, n):
    """Set into the deck in tile. North is +Y whatever way the pier runs."""
    r = w / 2
    for k, (paint, size) in enumerate(((NAVY, 1.0), (CREAM, .965), (NAVY, .745), (GOLD, .725), (TEAL, .70))):
        disc(b, paint, r * size, .012 * (k + 1))
    ticks(b, r, .034)
    for count, offset, reach, waist, z, dark in ((8, math.pi / 8, .44, .14, .072, GOLD), (4, math.pi / 4, .56, .19, .084, CORAL), (4, 0, .685, .20, .096, RED)):
        for i in range(count):
            point(b, offset + i * math.tau / count, r * reach, r * waist, z, dark, CREAM)
    disc(b, GOLD, r * .085, .108, 24)
    disc(b, NAVY, r * .05, .12, 24)
    for i, letter in enumerate("NESW"):
        c, s = math.cos(i * math.pi / 2), math.sin(i * math.pi / 2)
        write(b, RED if letter == "N" else NAVY, letter, r * .135, lambda u, v: (s * (r * .815 + v) + c * u, c * (r * .815 + v) - s * u, .036))


def tin_tier(b, z0, z1, r0, r1):
    """Eight sheets of standing-seam metal and a dark edge."""
    for i in range(8):
        a, c = (i - .5) * math.tau / 8, (i + .5) * math.tau / 8
        low, high = [(math.cos(t) * r0, math.sin(t) * r0) for t in (a, c)], [(math.cos(t) * r1, math.sin(t) * r1) for t in (a, c)]
        for k in range(7):
            t0, t1 = k / 7, (k + 1) / 7
            quad = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z) for (p, q), z, t in ((low, z0, t0), (low, z0, t1), (high, z1, t1), (high, z1, t0))]
            b.face(SEAM if k % 2 else TIN, *quad)
        b.face(SEAM, (*low[0], z0 - .18), (*low[1], z0 - .18), (*low[1], z0), (*low[0], z0))


def tier_bar(b, w, d, h, n):
    """An open octagonal bar under three stacked tin roofs."""
    r = w / 2
    corners = [(math.cos((i - .5) * math.tau / 8), math.sin((i - .5) * math.tau / 8)) for i in range(8)]
    b.tube(PLANKS[0], 0, 0, -.5, .16, r - .9, sides=8)
    for x, y in corners:
        b.box(PILE, x * (r - 1.6) - .14, y * (r - 1.6) - .14, .1, x * (r - 1.6) + .14, y * (r - 1.6) + .14, 3.3)
        b.box("lamp", x * 4.9 - .12, y * 4.9 - .12, 2.75, x * 4.9 + .12, y * 4.9 + .12, 3.0)
    bar(b, corners)
    for z0, z1, r0, r1 in ((3.1, h * .47, r, r * .52), (h * .50, h * .66, r * .66, r * .31), (h * .69, h * .92, r * .42, .06)):
        tin_tier(b, z0, z1, r0, r1)
    for z0, z1, size in ((h * .43, h * .53, r * .5), (h * .62, h * .72, r * .3)):
        b.tube("wood", 0, 0, z0, z1, size, sides=8)
    b.tube(PILE, 0, 0, h * .9, h, .06, .03, 6)


def bar(b, corners):
    """A counter on seven of eight sides, bottles round the middle post and stools outside."""
    for p, q in zip(corners, corners[1:]):
        p, q = (p[0] * 3.7, p[1] * 3.7), (q[0] * 3.7, q[1] * 3.7)
        beam(b, SLAT, p, q, .3, .16, 1.08)
        beam(b, CAP, p, q, .7, 1.08, 1.15)
    b.tube("wood", 0, 0, .16, 3.2, .9, sides=8)
    for k in range(24):
        x, y, z = math.cos(k * math.tau / 12) * 1.02, math.sin(k * math.tau / 12) * 1.02, 1.3 + k // 12 * .6
        b.box(BRIGHT[k % 5], x - .06, y - .06, z, x + .06, y + .06, z + .34)
    for k in range(12):
        a = k * math.tau / 12 + .2
        stool(b, math.cos(a) * 4.75, math.sin(a) * 4.75, .16, BRIGHT[k % 5])


def stool(b, x, y, z, paint):
    """Four splayed legs, a ring and a square seat at counter height."""
    b.box(paint, x - .19, y - .19, z + .6, x + .19, y + .19, z + .66)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b.face(paint, *[(x + sx * r, y + sy * r + dy, z + up) for r, up, dy in ((.22, 0, -.03), (.22, 0, .03), (.15, .6, .03), (.15, .6, -.03))])
            b.face(paint, *[(x + sx * r + dx, y + sy * r, z + up) for r, up, dx in ((.22, 0, -.03), (.22, 0, .03), (.15, .6, .03), (.15, .6, -.03))])
    for s in (-1, 1):
        b.box(paint, x - .2, y + s * .19 - .015, z + .22, x + .2, y + s * .19 + .015, z + .26)
        b.box(paint, x + s * .19 - .015, y - .2, z + .22, x + s * .19 + .015, y + .2, z + .26)


def bar_stool(b, n):
    stool(b, 0, 0, 0, BRIGHT[n % 5])


def bar_table(b, n):
    """A painted counter-height table with the parasol pole through it."""
    paint = BRIGHT[(n * 2 + 1) % 5]
    b.box(paint, -.48, -.48, .9, .48, .48, .96)
    b.box(paint, -.42, -.42, .8, .42, .42, .9)
    for x in (-.38, .38):
        for y in (-.38, .38):
            b.box(paint, x - .05, y - .05, 0, x + .05, y + .05, .85)


def lime_parasol(b, n):
    """A square market umbrella with a vent cap."""
    r = 1.38
    b.tube("wood", 0, 0, 0, 2.75, .03, sides=6)
    ring = [(-r, -r), (0, -r * 1.02), (r, -r), (r * 1.02, 0), (r, r), (0, r * 1.02), (-r, r), (-r * 1.02, 0)]
    for i, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        b.face(LIME if i // 2 % 2 else LIME2, (*p, 2.18), (*q, 2.18), (q[0] * .16, q[1] * .16, 2.62), (p[0] * .16, p[1] * .16, 2.62))
        b.face(LIME2, (*p, 2.04), (*q, 2.04), (*q, 2.18), (*p, 2.18))
    for p, q in zip(ring, ring[1:] + ring[:1]):
        b.face(LIME, (p[0] * .27, p[1] * .27, 2.62), (q[0] * .27, q[1] * .27, 2.62), (0, 0, 2.8))
