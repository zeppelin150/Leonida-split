"""Where Islas del Sol makes its money: the straw market, the cruise hall, the rum house, the golf course and
the Junkanoo shed, with the shells and slabs that people come to look at. +Y is the front.
"""
import math

from kit_letters import write
from kit_sol_civic import COPPER, LIME, OAK, RED, column
from kit_sol_town import INK, PALE, PASTELS, PINK, STONE, WHITE, arcade, propped, slab, tin_roof, wall_of

SAND, GREEN, FAIRWAY, STRAW = (.80, .72, .52), (.13, .40, .10), (.18, .36, .10), (.72, .56, .28)


def straw_market(b, w, d, h, n):
    """One long roof on posts, three painted gables to the street, and rows of stalls hung with straw."""
    wall = h - 4.2
    b.box("concrete", -w / 2, -d / 2, -.6, w / 2, d / 2, .15)
    for i in range(9):
        for y in (-d / 2 + .4, 0, d / 2 - .4):
            b.box(WHITE, -w / 2 + .3 + (w - .6) * i / 8 - .16, y - .16, .15, -w / 2 + .3 + (w - .6) * i / 8 + .16, y + .16, wall)
    for i in range(3):
        x0 = -w / 2 + w / 3 * i
        b.gable(PASTELS[(2, 0, 3)[i]], PASTELS[(3, 9, 0)[i]], x0 + .4, -d / 2, x0 + w / 3 - .4, d / 2, wall, h, "y", .5)
        b.box(WHITE, x0 + .4, d / 2 - .1, wall - .5, x0 + w / 3 - .4, d / 2 + .06, wall)
    write(b, INK, "MERCADO DE PAJA", 1.0, lambda u, v: (-u, d / 2 + .1, wall + 1.1 + v))
    for row in range(4):
        for i in range(10):
            market_stall(b, -w / 2 + 3 + i * (w - 6) / 9, -d / 2 + 3 + row * (d - 6) / 3, row * 10 + i)


def market_stall(b, x, y, k):
    """A table and a rack: hats, bags, wooden turtles, the same six things as next door."""
    b.box(PASTELS[k % 10], x - 1.7, y - .5, .15, x + 1.7, y + .5, 1.0, STRAW)
    b.box(OAK, x - 1.75, y - .55, .15, x - 1.68, y - .48, 2.5)
    b.box(OAK, x + 1.68, y - .55, .15, x + 1.75, y - .48, 2.5)
    b.box(OAK, x - 1.75, y - .55, 2.4, x + 1.75, y - .48, 2.5)
    for i in range(6):
        u = x - 1.4 + i * .56
        b.tube((STRAW, PALE, PASTELS[(k + i) % 10])[i % 3], u, y - .42, 1.45 + (i * k) % 3 * .22, 1.6 + (i * k) % 3 * .22, .24, .1, 6)
        if i % 2:
            b.box(PASTELS[(k * 3 + i) % 10], u - .2, y - .2, 1.0, u + .2, y + .2, 1.28)


def cruise_hall(b, w, d, h, n):
    """What the ships see first: five pastel gables, a clock tower and a welcome in tall letters."""
    wall, front = h - 6.2, d / 2
    b.box("concrete", -w / 2 - 1, -d / 2, -.8, w / 2 + 1, front + 3, .12)
    for i in range(5):
        x0, x1 = -w / 2 + w / 5 * i, -w / 2 + w / 5 * (i + 1)
        paint = PASTELS[(0, 3, 2, 6, 4)[i]]
        b.box(paint, x0, -d / 2, .1, x1, front - 2.6, wall)
        b.gable(PALE, paint, x0 + .1, -d / 2, x1 - .1, front - 2.6, wall, wall + 3.6, "y", .3)
        slab(b, "glass", ("y", front - 2.6, 1), x0 + 1.2, x1 - 1.2, .4, 3.6, .06)
        slab(b, "glass", ("y", -d / 2, -1), x0 + 1.2, x1 - 1.2, .4, 5.4, .06)
        propped(b, ("y", front - 2.6, 1), (x0 + x1) / 2, wall - 1.6, 1.4, 1.5, WHITE)
    arcade(b, WHITE, -w / 2, w / 2, front, 4.6, 15, True)
    b.box(WHITE, -w / 2, front - 2.6, 4.6, w / 2, front, 4.8)
    b.railing(-w / 2, front - .1, w / 2, front - .1, 4.8)
    b.box(PINK, -3.2, front - 7, wall, 3.2, front - 1, h - 3.4)
    b.hip(PALE, -3.2, front - 7, 3.2, front - 1, h - 3.4, h, .5)
    b.face(WHITE, *[(math.cos(k * math.tau / 14) * 1.5, front - .95, h - 5.2 + math.sin(k * math.tau / 14) * 1.5) for k in range(14)])
    b.box("rubber", -.07, front - .95, h - 5.2, .07, front - .9, h - 4.1)
    b.box("rubber", 0, front - .95, h - 5.27, .85, front - .9, h - 5.13)
    write(b, INK, "BIENVENIDOS A ISLAS DEL SOL", .8, lambda u, v: (-u, front + .08, 5.35 + v))


def rum_house(b, w, d, h, n):
    """An old estate house in front, the still house behind it with its copper showing, and barrels everywhere."""
    front, back, wall = d / 2 - 2.6, -d / 2, h - 5.6
    b.box(STONE, -w / 2, back, -.8, w / 2, d / 2 + .3, .4)
    b.box(PASTELS[3], -w * .3, 0, .4, w * .3, front, wall)
    b.hip(PALE, -w * .3, 0, w * .3, front, wall, wall + 3.4, .7)
    for x in (-w * .27, -w * .09, w * .09, w * .27):
        column(b, x, d / 2 - .4, .4, wall, .3)
    b.box("deck", -w * .3, front, 4.1, w * .3, d / 2, 4.3)
    b.railing(-w * .3, d / 2 - .1, w * .3, d / 2 - .1, 4.3)
    b.lean(PALE, -w * .3, w * .3, front, d / 2 + .3, wall + .5, wall)
    for low in (1.1, 5.0):
        for x in (-w * .22, -w * .11, w * .11, w * .22):
            propped(b, ("y", front, 1), x, low, 1.2, 1.9, (.10, .26, .16))
    slab(b, OAK, ("y", front, 1), -.8, .8, .4, 2.9, .09)
    still_house(b, w, back, h)
    write(b, OAK, "RON CARACOL  1789", .7, lambda u, v: (-u, d / 2 + .02, 3.55 + v))
    for k in range(16):
        x, y = -w / 2 + 1.0 + k % 8 * .95, d / 2 - 1.2 - k // 8 * 1.0
        if x < -w * .31:
            b.tube(OAK, x, y, .4, 1.4, .38, .38, 9)


def still_house(b, w, back, h):
    b.box(LIME, -w / 2, back, .4, w * .02, -1, 6.4)
    b.gable((.40, .42, .43), LIME, -w / 2, back, w * .02, -1, 6.4, 9.4, "x", .4)
    for x in (-w * .40, -w * .22, -w * .06):
        slab(b, "glass", ("y", back, -1), x - 1.8, x + 1.8, .8, 5.0, .06)
    b.tube((.44, .24, .17), -w * .44, back + 2, .4, h, .9, .65, 10)
    for i, x in enumerate((w * .13, w * .28, w * .42)):
        b.tube(COPPER, x, back + 5, .4, 3.4, 1.7, 1.7, 12)
        b.tube(COPPER, x, back + 5, 3.4, 4.8, 1.7, .45, 12)
        b.tube(COPPER, x, back + 5, 4.8, 7.2 - i * .5, .4, .3, 8)
    b.box(COPPER, w * .13, back + 4.8, 6.4, w * .42, back + 5.2, 6.7)
    for x in (w * .05, w * .48):
        for y in (back + 1, back + 9):
            b.box(WHITE, x - .12, y - .12, .4, x + .12, y + .12, 8.2)
    b.box(PALE, w * .03, back + .4, 8.2, w * .5, back + 9.6, 8.4)


def golf_club(b, w, d, h, n):
    """A low clubhouse with a wide veranda, a cupola and a view of everyone's putting."""
    wall, front = h - 5.0, d / 2 - 4
    b.box(STONE, -w / 2, -d / 2, -1.2, w / 2, d / 2, .35)
    b.box(PASTELS[5], -w / 2 + 1, -d / 2 + 1, .35, w / 2 - 1, front, wall)
    b.hip((.20, .38, .31), -w / 2, -d / 2, w / 2, d / 2, wall, h - 1.6, .7)
    b.box(WHITE, -1.8, -2.4, h - 3.2, 1.8, 1.2, h - 1.0)
    b.hip((.20, .38, .31), -1.8, -2.4, 1.8, 1.2, h - 1.0, h + .6, .4)
    for i in range(11):
        b.box(WHITE, -w / 2 + .3 + (w - .6) * i / 10 - .13, d / 2 - .4, .35, -w / 2 + .3 + (w - .6) * i / 10 + .13, d / 2 - .14, wall)
    for i in range(8):
        x = -w / 2 + 1 + (w - 2) * (i + .5) / 8
        slab(b, "glass", ("y", front, 1), x - 1.6, x + 1.6, .5, 3.4, .07)
        propped(b, ("y", -d / 2 + 1, -1), x, 1.2, 1.4, 1.6, WHITE)
    write(b, GREEN, "PALM GROVE", .7, lambda u, v: (-u, d / 2 - .1, wall - .75 + v))


def golf_green(b, w, d, h, n):
    """A raised green with its flag, a fringe and two or three bunkers. look turns it about."""
    ring = [(math.cos(k * math.tau / 18), math.sin(k * math.tau / 18)) for k in range(18)]

    def patch(paint, cx, cy, rx, ry, z, wobble):
        rim = [(cx + a * rx * (1 + wobble * math.sin(3 * k + n)), cy + c * ry * (1 + wobble * math.cos(2 * k + n))) for k, (a, c) in enumerate(ring)]
        b.face(paint, *[(x, y, z) for x, y in rim])
        for (ax, ay), (cx2, cy2) in zip(rim, rim[1:] + rim[:1]):
            b.face(paint, (ax, ay, z), (cx2, cy2, z), (cx2 + (cx2 - cx) * .12, cy2 + (cy2 - cy) * .12, z - 1.6), (ax + (ax - cx) * .12, ay + (ay - cy) * .12, z - 1.6))
    patch(FAIRWAY, 0, 0, w * .44, d * .42, .32, .08)
    patch(GREEN, 0, 0, w * .33, d * .30, .42, .08)
    for k in range(2 + n % 2):
        a = 1.1 + n + k * 2.1
        patch(SAND, math.cos(a) * w * .40, math.sin(a) * d * .40, 3.0 + k * .6, 2.2, .40, .15)
    x, y = math.cos(n * 2.0) * 2.6, math.sin(n * 2.0) * 2.0
    b.tube(WHITE, x, y, .4, 3.0, .03, .03, 5)
    b.face(RED, (x, y, 3.0), (x + .85, y, 2.75), (x, y, 2.45))


def junkanoo_hall(b, w, d, h, n):
    """Where the parade costumes are built: a big shed with the doors open and feathers coming out of it."""
    back = -d / 2
    b.box("concrete", -w / 2, back, -.6, w / 2, d / 2, .12)
    for x0, x1 in ((-w / 2, -w / 2 + .3), (w / 2 - .3, w / 2)):
        b.box(PASTELS[8], x0, back, .1, x1, d / 2 - 1, h - 2.4)
    b.box(PASTELS[8], -w / 2, back, .1, w / 2, back + .3, h - 2.4)
    b.gable(PASTELS[3], PASTELS[2], -w / 2, back, w / 2, d / 2 - 1, h - 2.4, h, "x", .5)
    write(b, RED, "JUNKANOO", 1.3, lambda u, v: (-u, d / 2 - .4, h - 3.6 + v))
    b.box(PASTELS[4], -w / 2, d / 2 - 1.2, h - 4.0, w / 2, d / 2 - .5, h - 2.4)
    for i in range(7):
        costume(b, -w / 2 + 3 + i * (w - 6) / 6, d / 2 - 3.5 - i % 3 * 4, i)


def costume(b, x, y, k):
    """A stand of cardboard, crepe paper and feathers taller than whoever will wear it."""
    paints = [PASTELS[(k * 3 + i) % 10] for i in range(5)]
    b.box(OAK, x - .06, y - .06, .1, x + .06, y + .06, 2.0)
    for r, p in ((2.0, paints[0]), (1.55, paints[1]), (1.05, paints[2])):
        off = .02 * r
        b.face(p, *[(x + math.cos(math.pi * i / 14) * r * (1.12 if i % 2 else .9), y + off, 1.3 + math.sin(math.pi * i / 14) * r * (1.12 if i % 2 else .9)) for i in range(15)])
    b.box(paints[3], x - .35, y - .2, .6, x + .35, y + .25, 1.7)
    b.tube(paints[4], x, y, 1.7, 2.1, .22, .2, 8)


# ---- on the shore and under the water ----

def conch_hill(b, w, d, h, n):
    """Sixty years of empty shells behind the fish dock."""
    for k in range(260):
        a, t = k * 2.399, (k / 260) ** .5
        r, x, y = .28 + k * 7 % 5 * .05, math.cos(a) * t * w * .47, math.sin(a) * t * d * .47
        z = h * (1 - t) ** .8 * .92
        b.tube((PALE, PINK, WHITE, SAND)[k % 4], x, y, z - .5, z + r * 1.7, r * 1.5, .05, 5)
    for k in range(10):
        a, c = k * math.tau / 10, (k + 1) * math.tau / 10
        b.face(SAND, (math.cos(a) * w * .48, math.sin(a) * d * .48, -.6), (math.cos(c) * w * .48, math.sin(c) * d * .48, -.6), (math.cos(c) * w * .1, math.sin(c) * d * .1, h * .72), (math.cos(a) * w * .1, math.sin(a) * d * .1, h * .72))


def stone_road(b, w, d, h, n):
    """The Stone Road: two rows of squared slabs on the sand in six metres of water. Nobody agrees who laid it."""
    for k in range(24):
        y = -d / 2 + 2 + k * (d - 4) / 23
        for s in (-1, 1):
            if (k * 5 + s) % 11 == 0:
                continue
            tilt, wide = math.sin(k * 3.1 + s) * .16, 3.0 + (k * 7 + s) % 4 * .4
            x = s * (wide / 2 + .25) + math.sin(k * .35) * 2.2
            z = .55 + math.cos(k * 1.7 + s) * .16
            corners = [(x - wide / 2, y - 1.6), (x + wide / 2, y - 1.5), (x + wide / 2 - .2, y + 1.6), (x - wide / 2 + .2, y + 1.5)]
            tops = [(px, py, z + tilt * (1 if i in (1, 2) else -1)) for i, (px, py) in enumerate(corners)]
            b.face(LIME, *tops)
            for i in range(4):
                j = (i + 1) % 4
                b.face(STONE, tops[i], tops[j], (*corners[j], -1.2), (*corners[i], -1.2))


def pig_shelter(b, w, d, h, n):
    """A tin roof on four posts, a trough and a sign asking visitors not to feed them rum."""
    for x in (-w / 2 + .2, w / 2 - .2):
        for y in (-d / 2 + .2, d / 2 - .2):
            b.tube("wood", x, y, -.6, h - .7, .08, sides=5)
    tin_roof(b, w, d, h - .9, h - .2, wall_of(2))
    b.box("wood", -w * .3, -.4, 0, w * .3, .3, .45, "pool")
    b.box("wood", w * .42, d / 2 + .6, -.4, w * .42 + .1, d / 2 + .7, 1.7)
    b.box(WHITE, w * .2, d / 2 + .7, 1.0, w * .64, d / 2 + .76, 1.9)
    write(b, RED, "NO RUM", .28, lambda u, v: (w * .42 - u, d / 2 + .78, 1.45 + v))
