"""Garden and wild plants: hedges, bushes, flowers, bananas, sea grape and mango trees."""
import math
import random

from kit_nature import blob


def bush(b, n):
    dice = random.Random(n)
    for i in range(2 + n % 2):
        blob(b, dice.uniform(-.5, .5), dice.uniform(-.5, .5), .45, dice.uniform(.5, .8), .8, ("leaf", "leaf3", "leaf2")[(n + i) % 3], dice)


def hedge(b, n):
    """A clipped two-metre section."""
    dice = random.Random(n)
    tall = 1.0 + n % 3 * .15
    rows = [[(x * .5, side * (.34 + dice.uniform(-.04, .05)), z) for x in range(-2, 3)] for side, z in ((-1, -.1), (-1, tall), (1, tall), (1, -.1))]
    for a, c in zip(rows, rows[1:]):
        for i in range(4):
            b.face("leaf3" if (i + n) % 3 else "leaf", a[i], a[i + 1], c[i + 1], c[i])
    for i in (0, 4):
        b.face("leaf3", *[row[i] for row in rows])


def bougainvillea(b, n):
    dice = random.Random(n)
    for i in range(3):
        blob(b, (i - 1) * .7, dice.uniform(-.2, .2), .8 + dice.uniform(0, .6), dice.uniform(.6, .85), .85, "flower" if i != n % 3 else "leaf", dice)


def banana(b, n):
    """A clump of three stems with long paddle leaves."""
    dice = random.Random(n)
    for i in range(3):
        a = i * math.tau / 3 + n
        x, y, tall = math.cos(a) * .5, math.sin(a) * .5, dice.uniform(1.8, 2.9)
        b.tube("leaf2", x, y, -.2, tall, .12, .08, 5)
        for j in range(6):
            turn = j * math.tau / 6 + dice.uniform(-.3, .3)
            c, s, reach = math.cos(turn), math.sin(turn), dice.uniform(1.2, 1.8)
            mid, tip = (x + c * reach * .5, y + s * reach * .5, tall + .75), (x + c * reach, y + s * reach, tall + .2)
            for k in (.24, -.24):
                b.face("leaf" if j % 2 else "leaf2", (x, y, tall), (mid[0] - s * k, mid[1] + c * k, mid[2] - .08), tip, mid)


def seagrape(b, n):
    dice = random.Random(n)
    for i in range(3):
        a = i * math.tau / 3 + n
        blob(b, math.cos(a) * .9, math.sin(a) * .9, .8, dice.uniform(.9, 1.3), .7, "leaf2" if i % 2 else "leaf", dice)


def agave(b, n):
    for i in range(11):
        a, reach = i * math.tau / 11, .75 + i % 3 * .12
        c, s = math.cos(a), math.sin(a)
        b.face("agave", (c * .08 - s * .09, s * .08 + c * .09, .05), (c * .08 + s * .09, s * .08 - c * .09, .05), (c * reach, s * reach, .35 + i % 2 * .4))


def mango(b, n):
    """A dense, round orchard tree hung with fruit."""
    dice = random.Random(n)
    b.tube("trunk", 0, 0, -.5, 2.0, .3, .22, 7)
    for i in range(4):
        a = i * math.tau / 4 + n
        blob(b, math.cos(a) * 1.4, math.sin(a) * 1.4, 3.3, dice.uniform(1.5, 1.9), .8, "leaf3" if i % 2 else "leaf4", dice)
    blob(b, 0, 0, 4.4, 1.9, .8, "leaf3", dice)
    for _ in range(14):
        a, z = dice.uniform(0, math.tau), dice.uniform(1.9, 3.6)
        x, y = math.cos(a) * 2.9, math.sin(a) * 2.9
        b.tube("cone" if dice.random() < .6 else "leaf2", x, y, z - .11, z + .11, .08, .06, 5)


def coral_fan(b, n):
    """Sea fans standing across the current."""
    paint = ("coral1", "coral3", "coral2")[n % 3]
    for i in range(3):
        a, x = i * 1.1 + n, (i - 1) * .45
        c, s, r = math.cos(a), math.sin(a), .55 + .2 * (i == 1)
        b.face(paint, *[(x + c * r * math.cos(t), s * r * math.cos(t), .5 + r * math.sin(t)) for t in (-1.9, -.6, .2, 1.0, 1.6, 2.2, 3.0, 3.8)])


def coral_brain(b, n):
    dice = random.Random(n)
    for i in range(2 + n % 2):
        blob(b, dice.uniform(-.6, .6), dice.uniform(-.6, .6), .15, dice.uniform(.4, .8), .7, ("coral2", "sack", "coral1")[(n + i) % 3], dice)


def coral_staghorn(b, n):
    dice = random.Random(n)
    for _ in range(14):
        a, tilt, tall = dice.uniform(0, math.tau), dice.uniform(.1, .6), dice.uniform(.4, 1.1)
        x, y = math.cos(a) * tilt, math.sin(a) * tilt
        b.face(("coral2", "sack")[n % 2], (x * .3 - .05, y * .3, -.1), (x * .3 + .05, y * .3, -.1), (x + .02, y, tall), (x - .02, y, tall))
        b.face(("coral2", "sack")[n % 2], (x * .3, y * .3 - .05, -.1), (x * .3, y * .3 + .05, -.1), (x, y + .02, tall), (x, y - .02, tall))


def sponge(b, n):
    for i in range(4):
        a = i * 1.7 + n
        b.tube(("coral3", "cone", "coral1")[n % 3], math.cos(a) * .22, math.sin(a) * .22, -.1, .45 + i * .16, .1, .14, 7)


def sea_rock(b, n):
    dice = random.Random(n)
    blob(b, 0, 0, .1, .9 + n % 3 * .25, .55, "concrete", dice)
    blob(b, .5, .3, .5, .35, .8, "coral2" if n % 2 else "leaf4", dice)


def seagrass(b, n):
    dice = random.Random(n)
    for _ in range(26):
        x, y, tall = dice.uniform(-1.2, 1.2), dice.uniform(-1.2, 1.2), dice.uniform(.3, .6)
        b.face("leaf2" if n % 2 else "leaf", (x - .025, y, -.05), (x + .025, y, -.05), (x + dice.uniform(-.1, .1), y + .1, tall))


def draw(b, kind, n):
    globals()[kind](b, n)


KINDS = {"bush", "hedge", "bougainvillea", "banana", "seagrape", "agave", "mango", "coral_fan", "coral_brain", "coral_staghorn", "sponge", "sea_rock", "seagrass"}
