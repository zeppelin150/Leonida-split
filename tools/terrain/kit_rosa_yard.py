"""What stands in the yards behind Isla Rosa's midrises: low walls, cisterns, cooking sheds, washing and rubble.

People put these here to live with, and in a fight they are what you get behind. The walls and the tanks stop
a bullet, the washing only hides you. Nothing is over chest height except the sheds, so a man standing on a roof
can see into every yard. +Y is the front.
"""
import math
import random

BLOCKWORK, MORTAR, HOLE = (.33, .32, .29), (.24, .23, .21), (.06, .06, .06)
PAINTED = [(.33, .32, .29), (.24, .36, .35), (.33, .32, .29), (.42, .28, .20), (.38, .33, .20)]
TIN, POLE, CHAR = [(.40, .41, .41), (.33, .19, .12), (.36, .24, .15)], (.22, .16, .11), (.045, .04, .038)
CLOTH = [(.70, .68, .63), (.52, .16, .14), (.17, .29, .48), (.70, .52, .17), (.25, .42, .33), (.60, .38, .45)]
REBAR = (.26, .12, .07)


def courses(b, paint, x0, y0, x1, y1, top):
    """Laid block with the joints showing on both long sides."""
    b.box(paint, x0, y0, -.4, x1, y1, top)
    along = "x" if x1 - x0 > y1 - y0 else "y"
    for k in range(1, int(top / .2) + 1):
        z = k * .2
        for side in (-1, 1):
            if along == "x":
                y = (y0 if side < 0 else y1) + side * .004
                b.face(MORTAR, (x0, y, z - .012), (x1, y, z - .012), (x1, y, z + .012), (x0, y, z + .012))
            else:
                x = (x0 if side < 0 else x1) + side * .004
                b.face(MORTAR, (x, y0, z - .012), (x, y1, z - .012), (x, y1, z + .012), (x, y0, z + .012))


def yard_wall(b, w, d, h, n):
    """A length of block wall with a return at one end, stepped where it was never finished or has been knocked down."""
    dice, paint = random.Random(n * 13 + 5), PAINTED[n % len(PAINTED)]
    steps = [h, h, h * .86, h * dice.uniform(.45, .8), h * dice.uniform(.3, .6)][:5]
    if n % 3 == 0:
        steps = [h * .55, h, h, h, h * .75]
    long = w / len(steps)
    for k, top in enumerate(steps):
        courses(b, paint, -w / 2 + k * long, -.1, -w / 2 + (k + 1) * long, .1, round(top / .2) * .2)
    side = -w / 2 if n % 2 else w / 2 - .2
    courses(b, paint, side, .1 if n % 2 else -d, side + .2, d if n % 2 else -.1, round(h * .8 / .2) * .2)
    for k in range(2):          # starter bars
        x = -w / 2 + .3 + k * .25
        b.box(REBAR, x, -.02, steps[0] - .1, x + .025, .005, steps[0] + .35)


def cistern(b, w, d, h, n):
    """A tank for what the city doesn't send: block, plastered once, with a lid and a tap."""
    paint = PAINTED[(n * 2 + 1) % len(PAINTED)]
    b.box(paint, -w / 2, -d / 2, -.4, w / 2, d / 2, h - .12)
    b.box(BLOCKWORK, -w / 2 - .08, -d / 2 - .08, h - .12, w / 2 + .08, d / 2 + .08, h)
    b.box("rust", -.35, -.35, h, .35, .35, h + .06)
    b.box("metal", w / 2 - .5, d / 2, .5, w / 2 - .44, d / 2 + .14, .56)
    b.tube((.08, .20, .42), w / 2 - .47, d / 2 + .36, 0, .38, .2, .24, 9)
    b.face(MORTAR, (-w * .2, d / 2 + .006, .1), (w * .06, d / 2 + .006, .1), (w * .02, d / 2 + .006, h - .3), (-w * .12, d / 2 + .006, h - .3))


def cook_shed(b, w, d, h, n):
    """A tin roof on posts over a block stove, a table and a bench. The whole landing eats here."""
    for x in (-w / 2 + .1, w / 2 - .1):
        for y in (-d / 2 + .1, d / 2 - .1):
            b.box(POLE, x - .06, y - .06, -.3, x + .06, y + .06, h - (.05 if y < 0 else .4))
    b.lean(TIN[n % 3], -w / 2 - .2, w / 2 + .2, -d / 2 - .25, d / 2 + .25, h, h - .42)
    b.box(BLOCKWORK, -w / 2 + .2, -d / 2 + .15, -.2, w / 2 - 1.6, -d / 2 + .85, .85)
    b.box(CHAR, -w / 2 + .5, -d / 2 + .28, .85, -w / 2 + 1.0, -d / 2 + .72, .88)
    b.tube("metal", -w / 2 + .75, -d / 2 + .5, .88, 1.14, .2, .23, 9)
    b.box(BLOCKWORK, w / 2 - .3, -d / 2 + .1, -.2, w / 2 - .12, d / 2 - .5, 1.15)
    b.box("wood", -.8, d / 2 - 1.3, .7, w / 2 - .8, d / 2 - .6, .76)
    b.box("wood", -.7, d / 2 - 1.05, 0, -.6, d / 2 - .85, .7)
    b.box("wood", w / 2 - 1.0, d / 2 - 1.05, 0, w / 2 - .9, d / 2 - .85, .7)
    b.box("wood", -.9, d / 2 - .4, .4, w / 2 - .7, d / 2 - .12, .46)


def wash_line(b, w, d, h, n):
    """Three lines between two posts, all of them full."""
    dice = random.Random(n * 7 + 1)
    for x in (-w / 2 + .05, w / 2 - .05):
        b.box(POLE, x - .05, -.05, -.3, x + .05, .05, h)
        b.box(POLE, x - .04, -d / 2, h - .16, x + .04, d / 2, h - .08)
    for k in range(3):
        y = -d / 2 + .12 + k * (d - .24) / 2
        b.box("metal", -w / 2, y - .008, h - .1, w / 2, y + .008, h - .084)
        x = -w / 2 + .3
        while x < w / 2 - 1.0:
            wide, drop = dice.uniform(.5, 1.5), dice.uniform(.7, 1.45)
            b.box(dice.choice(CLOTH), x, y - .012, h - .1 - drop, min(x + wide, w / 2 - .2), y + .012, h - .08)
            x += wide + dice.uniform(.08, .5)


def rubble(b, w, d, h, n):
    """What is left where a wall came down: low enough to climb, high enough to lie behind."""
    dice = random.Random(n * 29 + 3)
    for k in range(26):
        a, r = dice.uniform(0, math.tau), math.sqrt(dice.random())
        x, y, size = math.cos(a) * r * (w / 2 - .5), math.sin(a) * r * (d / 2 - .45), dice.uniform(.35, 1.1)
        top = max(.16, h * (1 - r * r) * dice.uniform(.6, 1.0))
        b.box((BLOCKWORK, MORTAR, PAINTED[(n + k) % len(PAINTED)])[k % 3], x - size / 2, y - size * .35, -.2, x + size / 2, y + size * .35, top)
    b.face(BLOCKWORK, (-w * .2, -d * .3, .25), (w * .3, -d * .22, .1), (w * .24, d * .2, h * .9), (-w * .24, d * .12, h))
    b.face(MORTAR, (-w * .24, d * .12, h - .16), (w * .24, d * .2, h * .9 - .16), (w * .3, -d * .22, -.05), (-w * .2, -d * .3, .1))
    for k in range(5):
        x = -w * .2 + k * w * .1
        b.box(REBAR, x, d * .14, h * .85, x + .025, d * .14 + .5 + k % 3 * .2, h * .85 + .025)
