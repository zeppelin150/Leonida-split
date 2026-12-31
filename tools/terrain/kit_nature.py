"""Palms, shade trees, mangroves and small street and beach props."""
import math
import random


def frond(b, x, y, z, angle, reach, droop, paint):
    """A drooping palm leaf: four bent strips, folded along the middle."""
    c, s, last = math.cos(angle), math.sin(angle), None
    for i in range(5):
        t = i / 4
        out, down = reach * t, droop * t * t - reach * .22 * math.sin(math.pi * t * .6)
        half = reach * .13 * math.sin(math.pi * min(1, .12 + t * .92))
        spine = (x + c * out, y + s * out, z - down)
        left, right = [(spine[0] - s * k * half, spine[1] + c * k * half, spine[2] - half * .55) for k in (1, -1)]
        if last:
            b.face(paint, last[0], spine, left, last[1])
            b.face(paint, last[0], last[2], right, spine)
        last = (spine, left, right)


def palm(b, tall, reach, lean, seed, crown=11):
    dice, x, y = random.Random(seed), 0.0, 0.0
    parts = 5
    for i in range(parts):
        nx = lean * ((i + 1) / parts) ** 2
        start = len(b.verts)
        b.tube("trunk", 0, 0, tall * i / parts - (.6 if i == 0 else 0), tall * (i + 1) / parts, .2 - .015 * i, .19 - .015 * i, 6)
        b.verts[start:] = [(px + (x if pz < tall * (i + .5) / parts else nx), py, pz) for px, py, pz in b.verts[start:]]
        x = nx
    for i in range(crown):
        frond(b, x, y, tall, i * math.tau / crown + dice.uniform(-.2, .2), reach * dice.uniform(.85, 1.1), reach * dice.uniform(.35, .95), "leaf" if i % 3 else "leaf2")


def blob(b, x, y, z, r, flat, paint, dice):
    """A lumpy ball of leaves."""
    rings, turns = 4, 7
    grid = []
    for i in range(rings + 1):
        up = math.pi * i / rings
        grid.append([(x + r * math.sin(up) * math.cos(j * math.tau / turns) * (k := dice.uniform(.8, 1.12)), y + r * math.sin(up) * math.sin(j * math.tau / turns) * k,
                      z + r * flat * math.cos(up)) for j in range(turns)])
    for i in range(rings):
        for j in range(turns):
            k = (j + 1) % turns
            b.face(paint, grid[i][j], grid[i + 1][j], grid[i + 1][k], grid[i][k])


def shade(b, seed):
    dice = random.Random(seed)
    b.tube("trunk", 0, 0, -.5, 3.4, .38, .24, 7)
    for i in range(5):
        a = i * math.tau / 5
        blob(b, math.cos(a) * 1.9, math.sin(a) * 1.9, 4.6 + dice.uniform(-.4, .7), dice.uniform(1.7, 2.3), .72, "leaf3" if i % 2 else "leaf", dice)
    blob(b, 0, 0, 6, 2.2, .75, "leaf3", dice)


def mangrove(b, seed):
    dice = random.Random(seed)
    for i in range(7):
        a = i * math.tau / 7
        b.face("trunk", (math.cos(a) * 1.3, math.sin(a) * 1.3, -.9), (math.cos(a) * 1.4, math.sin(a) * 1.4, -.9), (.1, 0, 1.3), (0, .1, 1.2))
    for i in range(3):
        a = i * math.tau / 3 + seed
        blob(b, math.cos(a) * 1.1, math.sin(a) * 1.1, 2.3 + dice.uniform(-.2, .5), dice.uniform(1.5, 2.0), .68, "leaf4", dice)


def street_light(b):
    b.tube("metal", 0, 0, -.3, 7.6, .11, .07, 6)
    b.box("metal", -.05, 0, 7.5, .05, 2.1, 7.6)
    b.box("lamp", -.16, 1.5, 7.4, .16, 2.2, 7.5)


def lounger(b):
    b.box("trim", -.33, -.9, .25, .33, .35, .36, "awning")
    b.face("awning", (-.33, .35, .36), (.33, .35, .36), (.33, .95, .85), (-.33, .95, .85))
    for x in (-.28, .28):
        b.box("trim", x - .03, -.8, -.1, x + .03, -.74, .25)
        b.box("trim", x - .03, .2, -.1, x + .03, .26, .25)


def parasol(b):
    b.tube("trim", 0, 0, -.2, 2.2, .03, sides=5)
    for i in range(8):
        a, c = i * math.tau / 8, (i + 1) * math.tau / 8
        b.face("awning" if i % 2 else "trim", (math.cos(a) * 1.25, math.sin(a) * 1.25, 1.95), (math.cos(c) * 1.25, math.sin(c) * 1.25, 1.95), (0, 0, 2.4))


def fit(b, wide, deep, top):
    """Stretches what is drawn over the ground to a real plant's size."""
    xs, ys, zs = zip(*b.verts)
    sx, sy, sz = wide / (max(xs) - min(xs)), deep / (max(ys) - min(ys)), top / max(zs)
    b.verts = [(x * sx, y * sy, z * sz if z > 0 else z) for x, y, z in b.verts]


def real_palm(b, kind, n, size, bent=False):
    """A palm as tall and as wide as the game's own. The tips of its leaves rise a little over the trunk."""
    wide, deep, top, _ = size
    reach = (wide + deep) / 4
    palm(b, top - reach * .16, reach, min(top * .16, 2.4) if bent else (.15, .7, 1.3)[n % 3] * (kind == "palm"), n, 13 if kind == "royal_palm" else 11)


def draw(b, kind, n):
    if kind == "palm":
        palm(b, (6.5, 8.5, 5.0, 7.5)[n % 4], (2.9, 3.2, 2.6, 3.0)[n % 4], (.5, 1.9, .2, 1.1)[n % 4], n)
    elif kind == "royal_palm":
        palm(b, 11.5 + n % 3, 3.4, 0, n, 13)
    elif kind in ("shade", "mangrove"):
        (shade if kind == "shade" else mangrove)(b, n)
    else:
        {"street_light": street_light, "lounger": lounger, "parasol": parasol}[kind](b)
