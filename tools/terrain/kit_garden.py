"""Garden pieces for the shore of Hacienda Tapia: a belvedere, an orchid house, a pergola of roses, a footbridge and marble."""
import math

from kit_manor import arches

MARBLE, STONE, CLAY, IRON = (.80, .78, .72), (.60, .53, .42), (.50, .19, .10), (.05, .05, .055)
WHITE, ROSE, LEAF, GLAZING = (.82, .82, .78), (.70, .06, .16), (.05, .15, .04), (.46, .60, .58)


def belvedere(b, w, d, h, n):
    """Eight columns and a tiled dome, with a seat all the way round and the sea on two sides."""
    r = w / 2
    b.tube(STONE, 0, 0, -1.2, .3, r, sides=24)
    b.tube(MARBLE, 0, 0, .3, .36, r - .15, sides=24)
    for k in range(8):
        a = math.radians(k * 45 + 22.5)
        x, y = math.sin(a) * (r - .55), math.cos(a) * (r - .55)
        b.tube(MARBLE, x, y, .36, .56, .27, sides=10)
        b.tube(MARBLE, x, y, .56, h - 2.5, .17, .145, 10)
        b.tube(MARBLE, x, y, h - 2.5, h - 2.3, .26, sides=10)
        if k % 2 == 0:
            seat(b, a + math.radians(22.5), r - .75)
    b.tube(MARBLE, 0, 0, h - 2.3, h - 1.9, r - .2, sides=24)
    for k in range(5):
        lo, hi = math.radians(k * 18), math.radians((k + 1) * 18)
        b.tube(CLAY, 0, 0, h - 1.9 + 1.5 * math.sin(lo), h - 1.9 + 1.5 * math.sin(hi), (r - .3) * math.cos(lo), max((r - .3) * math.cos(hi), .05), 24)
    b.tube(MARBLE, 0, 0, h - .42, h, .1, .03, 8)
    b.tube("lamp", 0, 0, h - 2.6, h - 2.35, .16, .1, 8)


def seat(b, a, r):
    """A length of marble bench on a curve between two columns."""
    for i in range(4):
        lo, hi = a - .26 + i * .13, a - .13 + i * .13
        for z, near, far in ((.86, r - .55, r),):
            b.face(MARBLE, *[(math.sin(t) * u, math.cos(t) * u, z) for t, u in ((lo, near), (lo, far), (hi, far), (hi, near))][::-1])
            b.face(MARBLE, *[(math.sin(t) * near, math.cos(t) * near, v) for t, v in ((lo, .36), (hi, .36), (hi, z), (lo, z))][::-1])


def orchid_house(b, w, d, h, n):
    """White iron and glass on a low wall, full of flowers, with a door at each end."""
    eave = 2.6
    for x0, y0, x1, y1 in ((-w / 2, -d / 2, w / 2, -d / 2 + .3), (-w / 2, d / 2 - .3, w / 2, d / 2), (-w / 2, -d / 2, -w / 2 + .3, -1), (-w / 2, 1, -w / 2 + .3, d / 2), (w / 2 - .3, -d / 2, w / 2, -1), (w / 2 - .3, 1, w / 2, d / 2)):
        b.box(STONE, x0, y0, -.8, x1, y1, .8)
    ribs = round(w / 1.8)
    for k in range(ribs + 1):
        x = -w / 2 + .1 + k * (w - .2) / ribs
        for s in (1, -1):
            b.box(WHITE, x - .035, s * (d / 2 - .16) - .035, .8, x + .035, s * (d / 2 - .16) + .035, eave)
            b.face(WHITE, (x - .035, s * (d / 2 - .16), eave), (x + .035, s * (d / 2 - .16), eave), (x + .035, 0, h), (x - .035, 0, h))
    for s in (1, -1):
        y = s * (d / 2 - .16)
        b.box("glass", -w / 2 + .1, y - .008, .82, w / 2 - .1, y + .008, eave - .75)
        for k in range(ribs):          # panes over the flowers, every third one propped open
            x0, x1 = -w / 2 + .16 + k * (w - .2) / ribs, -w / 2 + .04 + (k + 1) * (w - .2) / ribs
            if k % 3:
                b.face(GLAZING, (x0, s * .5, h - .42), (x1, s * .5, h - .42), (x1, s * 1.5, h - 1.02), (x0, s * 1.5, h - 1.02))
    b.box(WHITE, -w / 2, -.06, h - .08, w / 2, .06, h + .06)
    b.box(WHITE, -w / 2, d / 2 - .2, eave - .06, w / 2, d / 2 - .1, eave + .04)
    b.box(WHITE, -w / 2, -d / 2 + .1, eave - .06, w / 2, -d / 2 + .2, eave + .04)
    for s in (1, -1):
        y0, y1 = sorted((s * 1.2, s * (d / 2 - .5)))
        b.box("wood", -w / 2 + .7, y0, .7, w / 2 - .7, y1, .78)
        for k in range(26):
            x, y = -w / 2 + 1 + k * (w - 2) / 26, y0 + .25 + k * .37 % (y1 - y0 - .4)
            b.tube(LEAF, x, y, .78, 1.05, .16, .22, 6)
            b.tube((ROSE, "coral1", MARBLE, "coral3")[k % 4], x, y, 1.05, 1.24 + k % 3 * .08, .16, .05, 5)


def pergola(b, w, d, h, n):
    """White posts and beams with roses grown over the top."""
    count = round(w / 3)
    for k in range(count + 1):
        x = -w / 2 + .15 + k * (w - .3) / count
        for y in (-d / 2 + .15, d / 2 - .15):
            b.box(MARBLE, x - .13, y - .13, -.6, x + .13, y + .13, h - .34)
            b.tube(LEAF, x, y, 0, h - .5, .24, .16, 6)
        b.box(WHITE, x - .07, -d / 2 - .25, h - .18, x + .07, d / 2 + .25, h)
    for y in (-d / 2 + .15, d / 2 - .15):
        b.box(WHITE, -w / 2 - .2, y - .08, h - .34, w / 2 + .2, y + .08, h - .18)
    for k in range(26):
        x, y = -w / 2 + .5 + k * (w - 1) / 25, (k * 1.7 % (d - .4)) - d / 2 + .2
        b.tube(LEAF, x, y, h - .06, h + .3 + k % 3 * .1, .55, .2, 6)
        b.tube((ROSE, ROSE, MARBLE)[k % 3], x + .2, y + .1, h + .16, h + .42, .13, .05, 5)


def footbridge(b, w, d, h, n):
    """One low arch, walked along +Y."""
    steps, half = 12, d / 2
    top = [h - .95 - (h - .95) * (2 * k / steps - 1) ** 2 for k in range(steps + 1)]
    for k in range(steps):
        y0, y1 = -half + d * k / steps, -half + d * (k + 1) / steps
        z0, z1 = top[k] + .06, top[k + 1] + .06
        b.face(STONE, (-w / 2, y0, z0), (w / 2, y0, z0), (w / 2, y1, z1), (-w / 2, y1, z1))
        b.face(STONE, (-w / 2, y1, z1 - .5), (w / 2, y1, z1 - .5), (w / 2, y0, z0 - .5), (-w / 2, y0, z0 - .5))
        for x, s in ((-w / 2, -1), (w / 2, 1)):
            rail(b, x, s, y0, y1, z0, z1)
    for x in (-w / 2, w / 2):
        for y in (-half, half):
            b.box(STONE, x - .22, y - .22, -.8, x + .22, y + .22, 1.25)
            b.tube(MARBLE, x, y, 1.25, 1.6, .2, .05, 8)


def rail(b, x, s, y0, y1, z0, z1):
    """A solid parapet that follows the arch, seen from both sides, with a coping."""
    inner = x - s * .16
    for u in ((x, inner) if s > 0 else (inner, x)):
        b.face(MARBLE, (u, y0, z0 - .5), (u, y1, z1 - .5), (u, y1, z1 + .85), (u, y0, z0 + .85))
        b.face(MARBLE, (u, y0, z0 + .85), (u, y1, z1 + .85), (u, y1, z1 - .5), (u, y0, z0 - .5))
    lo, hi = sorted((x + s * .04, inner - s * .04))
    b.face(STONE, (lo, y0, z0 + .86), (hi, y0, z0 + .86), (hi, y1, z1 + .86), (lo, y1, z1 + .86))


def garden_statue(b, w, d, h, n):
    """A figure in a long robe on a plinth, looking out over the water."""
    b.box(STONE, -w / 2, -d / 2, -.4, w / 2, d / 2, .25)
    b.box(MARBLE, -w / 2 + .15, -d / 2 + .15, .25, w / 2 - .15, d / 2 - .15, 1.15, STONE)
    b.tube(MARBLE, 0, 0, 1.15, 2.0, .34, .2, 10)
    b.tube(MARBLE, 0, 0, 2.0, 2.5, .2, .27, 10)
    b.tube(MARBLE, 0, 0, 2.5, 2.62, .27, .08, 10)
    b.tube(MARBLE, 0, .02, 2.62, 2.95, .115, .1, 9)
    side = 1 if n % 2 else -1
    for k in range(4):          # one arm raised, one at the hip
        t = k / 4
        b.box(MARBLE, side * (.24 + t * .22) - .06, .02, 2.44 + t * .55, side * (.24 + t * .22) + .06, .14, 2.62 + t * .55)
        b.box(MARBLE, -side * (.27 + .1 * math.sin(t * math.pi)) - .055, -.02, 2.38 - t * .5, -side * (.27 + .1 * math.sin(t * math.pi)) + .055, .1, 2.55 - t * .5)


def loggia(b, w, d, h, n):
    """A bathing pavilion on the beach: three arches, a tiled roof and cushions."""
    for y in (-d / 2, d / 2 - .4):
        arches(b, -w / 2, w / 2, y, 0, h - 1.4, 3, .4, MARBLE)
    for x in (-w / 2, w / 2 - .4):
        arches(b, -d / 2, d / 2, x, 0, h - 1.4, 1, .4, MARBLE, along="y")
    b.box(STONE, -w / 2 - .3, -d / 2 - .3, -1.0, w / 2 + .3, d / 2 + .3, .1)
    b.hip(CLAY, -w / 2, -d / 2, w / 2, d / 2, h - 1.4, h, .6)
    for k in range(3):
        x = -w / 2 + w * (k + .5) / 3
        b.box("hull", x - 1.1, -d / 2 + .7, .1, x + 1.1, -d / 2 + 1.7, .5)
        b.box(("coral1", "bluefish", "coral2")[k], x - 1.0, -d / 2 + .7, .5, x + 1.0, -d / 2 + .95, .95)
    b.box("wood", -.7, .1, .45, .7, .9, .52)
    b.box("lamp", -.2, -.2, h - 1.9, .2, .2, h - 1.6)
