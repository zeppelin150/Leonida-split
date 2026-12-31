"""What the gang puts in the streets of Isla Rosa, and what the relief people put up against it.

The gun truck is our own stand-in: a plain pickup with a heavy machine gun on a post in the bed. The aid
group is made up and its mark is a green cross on white, because the red one isn't ours to use. +Y is the front.
"""
import math
import random

from kit_letters import write
from kit_tapia import limb
from kit_vehicles import body, cabin, wheel, wheels

GUN, PLATE, SANDY, OLIVE = (.05, .05, .055), (.30, .29, .27), (.52, .45, .30), (.20, .22, .15)
CANVAS, BLUE, GREEN = (.80, .80, .76), (.08, .26, .50), (.05, .42, .22)
TARPS = [(.08, .26, .50), (.08, .26, .50), (.62, .62, .58), (.16, .36, .28), (.50, .34, .20)]
TIN, POLE, CHAR = [(.36, .37, .37), (.33, .18, .12), (.37, .22, .13)], (.24, .18, .12), (.045, .04, .038)
CEMENT, YELLOW = (.38, .365, .33), (.72, .56, .08)


def mark(b, x, y, z, size, facing=1):
    """The green cross on a white panel, on a wall that faces +Y or -Y."""
    lo, hi = sorted((y, y + facing * .03))
    b.box(CANVAS, x - size, lo, z - size, x + size, hi, z + size)
    lo, hi = sorted((y, y + facing * .05))
    b.box(GREEN, x - size * .24, lo, z - size * .72, x + size * .24, hi, z + size * .72)
    b.box(GREEN, x - size * .72, lo - .004, z - size * .24, x + size * .72, hi + .004, z + size * .24)


def mark_up(b, x, y, z, size):
    """The same laid flat on a roof, to be read from the air."""
    b.box(CANVAS, x - size, y - size, z, x + size, y + size, z + .04)
    b.box(GREEN, x - size * .24, y - size * .72, z, x + size * .24, y + size * .72, z + .07)
    b.box(GREEN, x - size * .72, y - size * .24, z, x + size * .72, y + size * .24, z + .078)


# ---- the gang ----

def gun_truck(b, w, d, h, n):
    """A pickup with a gun in the bed, steel welded round it, and fuel strapped on the back."""
    paint, belt = ((.52, .50, .44), (.40, .12, .09), (.20, .24, .26), (.58, .46, .26))[n % 4], 1.05
    body(b, w, d, belt, paint)
    cabin(b, w, belt, (-.35, 1.35), (-.15, .6), 1.75, paint)
    wheels(b, w, d * .31, -d * .31, .42)
    b.box("rubber", -w / 2 + .1, -d / 2 + .1, belt - .1, w / 2 - .1, -.5, belt + .02)
    for x in (-w / 2, w / 2 - .06):
        b.box(PLATE, x, -d / 2 + .1, belt - .1, x + .06, -.45, belt + .62)
    b.box(PLATE, -w / 2 + .1, -.52, belt, w / 2 - .1, -.44, belt + .5)
    b.box(PLATE, -.74, d * .33, belt - .02, .74, d * .36, belt + .5)          # a plate over the grille, with a slit left to see through
    y, top = -d * .24, belt + 1.05
    b.tube(GUN, 0, y, belt, top, .09, .07, 8)
    for a in range(3):
        t = a * math.tau / 3
        limb(b, GUN, (0, y, top - .45), (math.cos(t) * .5, y + math.sin(t) * .5, belt), .035, .035, 5)
    b.box(GUN, -.09, y - .45, top, .09, y + .35, top + .2)
    limb(b, GUN, (0, y + .3, top + .12), (0, y + 1.55, top + .17), .035, .028, 7)
    b.box(OLIVE, .09, y - .25, top - .06, .36, y + .12, top + .2)
    for s in (1, -1):
        lo, hi = sorted((s * .06, s * .52))
        b.box(PLATE, lo, y + .36, top - .25, hi, y + .40, top + .5)
        limb(b, GUN, (s * .03, y - .45, top + .08), (s * .16, y - .62, top + .02), .02, .02, 5)
    for k in range(2):
        b.box((.44, .10, .07), -.6 + k * .5, -d / 2 - .22, .7, -.25 + k * .5, -d / 2 - .04, 1.15)
    if n % 2:
        for z in (.55, .8):          # bars across the nose
            b.box(GUN, -w / 2 + .1, d / 2 + .06, z, w / 2 - .1, d / 2 + .12, z + .07)


def burnt_car(b, w, d, h, n):
    """A shell on its rims."""
    paint = (CHAR, (.13, .06, .038), (.075, .064, .058))[n % 3]
    body(b, w, d, .82, paint)
    for x in (-w / 2 * .82, w / 2 * .82):
        for y0, y1 in ((-1.35, -.9), (-.1, .1), (.85, .45)):
            limb(b, paint, (x, y0, .8), (x * .85, y1, h - .06), .05, .05, 4)
    b.box(paint, -w / 2 * .72, -.95, h - .1, w / 2 * .72, .5, h)
    b.box(CHAR, -w / 2 + .2, -1.2, .8, w / 2 - .2, .9, .84)
    for x in (-w / 2 + .12, w / 2 - .12):
        for y in (d * .31, -d * .31):
            wheel(b, x, y, .24, .16)


def barricade(b, w, d, h, n):
    """Across a street: a wreck, tyres, block, a door off its hinges and a gap a man can get through."""
    dice = random.Random(n * 19 + 3)
    start = len(b.verts)
    burnt_car(b, 1.75, 4.3, 1.4, n)
    turn, off = math.radians(82 + n * 5 % 16), -w / 2 + 2.6
    b.verts[start:] = [(off + x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn), z) for x, y, z in b.verts[start:]]
    for k in range(9):
        x, y = w * .06 + k % 5 * .66, (-.5, .25)[k // 5] + dice.uniform(-.1, .1)
        for level in range(1 + (k * 3 + n) % 3):
            b.tube("rubber", x, y, level * .22, level * .22 + .2, .34, sides=8)
    for k in range(5):
        x = w / 2 - 1.7 + k % 3 * .55
        b.box(CEMENT, x - .25, -.6 + k // 3 * .5, 0, x + .22, -.2 + k // 3 * .5, .4 + k % 2 * .38)
    b.box((.34, .22, .14), w * .05, .62, .05, w * .05 + 2.0, .7, .95)
    b.face(TIN[n % 3], (w * .22, d / 2 - .4, 0), (w * .40, d / 2 - .4, 0), (w * .40, .55, 1.5), (w * .22, .55, 1.5))
    b.tube("rust", w / 2 - .3, d / 2 - .6, 0, .9, .3, sides=9)
    b.box("lamp", w / 2 - .42, d / 2 - .72, .88, w / 2 - .18, d / 2 - .48, .96)


def toll_post(b, w, d, h, n):
    """The gang's checkpoint: a tin shack, sandbags, two chairs, a fire in a drum and a pole to lift for whoever has paid."""
    x0, x1 = -w / 2, -w / 2 + 3.0
    for x in (x0, x1 - .1):
        b.box(TIN[(n + 1) % 3], x, -d / 2, -.4, x + .1, d / 2 - 1.2, 2.3)
    b.box(TIN[n % 3], x0, -d / 2, -.4, x1, -d / 2 + .1, 2.4)
    b.box(TIN[(n + 2) % 3], x0, d / 2 - 1.3, -.4, x1, d / 2 - 1.2, .95)
    b.lean(TIN[n % 3], x0 - .3, x1 + .3, -d / 2 - .2, d / 2 - .4, h - .5, h - .95)
    b.box((.36, .26, .16), x0 + .4, -d / 2 + .5, .42, x0 + 1.9, -d / 2 + 1.1, .5)
    for k in range(3):
        for i in range(5 - k % 2):
            b.box(SANDY, x1 + .4 + i * .52 + k % 2 * .26, d / 2 - 1.0, k * .28, x1 + .88 + i * .52 + k % 2 * .26, d / 2 - .55, k * .28 + .26)
    b.tube("rust", x1 + 1.0, -.2, 0, .88, .3, sides=9)
    b.box("lamp", x1 + .86, -.34, .86, x1 + 1.14, -.06, .95)
    for k in range(2):
        chair(b, x1 + 1.9 + k * .8, -.5 - k * .3, ((.72, .70, .64), (.10, .26, .42))[k])
    b.box("wood", w / 2 - 1.3, d / 2 - .85, 0, w / 2 - 1.15, d / 2 - .7, 1.1)
    b.box(("reddoor", "hull")[n % 2], w / 2 - 1.3, d / 2 - .82, 1.0, w / 2 - 1.2, d / 2 - .74, h + .6)


def chair(b, x, y, paint):
    b.box(paint, x - .22, y - .22, .42, x + .22, y + .22, .46)
    b.box(paint, x - .22, y - .24, .46, x + .22, y - .2, .9)
    for dx in (-.19, .16):
        for dy in (-.2, .17):
            b.box(paint, x + dx, y + dy, 0, x + dx + .04, y + dy + .04, .42)


def lookout(b, w, d, h, n):
    """A nest for a roof: sandbags on three sides, a tarp, a plastic chair and an aerial."""
    for k in range(4):
        off = k % 2 * .24
        for i in range(int(w / .5)):
            b.box(SANDY, -w / 2 + i * .5 + off, d / 2 - .4, k * .26, -w / 2 + i * .5 + .46 + off, d / 2, k * .26 + .24)
        for x in (-w / 2, w / 2 - .36):
            for i in range(int(d / .5) - 1):
                b.box(SANDY, x, -d / 2 + i * .5 + off, k * .26, x + .36, -d / 2 + i * .5 + .46 + off, k * .26 + .24)
    for x in (-w / 2 + .1, w / 2 - .1):
        for y in (-d / 2 + .1, d / 2 - .1):
            b.box(POLE, x - .04, y - .04, 0, x + .04, y + .04, h - (.1 if y < 0 else .35))
    b.face(TARPS[(n + 2) % 5], (-w / 2 - .2, -d / 2 - .2, h - .08), (w / 2 + .2, -d / 2 - .2, h - .08), (w / 2 + .2, d / 2 + .2, h - .36), (-w / 2 - .2, d / 2 + .2, h - .36))
    chair(b, .3, -.3, (.72, .70, .64))
    b.box(GUN, -w / 2 + .3, -d / 2 + .3, 0, -w / 2 + .33, -d / 2 + .33, h + 1.6)


def roof_plank(b, w, d, h, n):
    """Scaffold boards laid from one roof to the next. Level with the roofs at zero."""
    for x in (-w / 4, w / 4):
        b.box((.44, .35, .24) if x < 0 else (.38, .30, .20), x - w / 4 + .02, -d / 2, .02, x + w / 4 - .02, d / 2, .09)
    for y in (-d / 2 + .5, 0, d / 2 - .5):
        b.box(POLE, -w / 2, y - .05, -.05, w / 2, y + .05, .02)


def box_wall(b, w, d, h, n):
    """Containers stacked two high to close a street."""
    from kit_rosa_port import BOXES, crate
    for level in range(2):
        for k, x in enumerate((-w / 4, w / 4)):
            if level == 0 or (k + n) % 2 == 0:
                crate(b, x, 0, level * 2.6, True, BOXES[(n * 3 + k + level * 2) % len(BOXES)], w / 2 - .1)


# ---- relief ----

def shelter(b, w, d, h, n):
    """Poles and a tarp, a family to each."""
    paint, ridge, eave = TARPS[n % len(TARPS)], h, 1.35
    if n % 3 == 2:          # bedsheets and tin instead
        b.lean(TIN[n % 3], -w / 2, w / 2, -d / 2, d / 2 - .4, h - .2, 1.7)
        for x in (-w / 2, w / 2 - .04):
            b.box(TARPS[(n + 3) % 5], x, -d / 2, 0, x + .04, d / 2 - .5, 1.75)
        b.box(TARPS[(n + 1) % 5], -w / 2, -d / 2, 0, w / 2, -d / 2 + .04, 2.2)
        for x in (-w / 2 + .05, w / 2 - .05):
            b.box(POLE, x - .04, d / 2 - .5, -.3, x + .04, d / 2 - .42, 1.75)
        b.box((.60, .20, .18), -w / 2 + .1, d / 2 - .5, .3, .1, d / 2 - .46, 1.7)
        return
    for s in (1, -1):
        for lift in (0, .02):
            b.face(paint, (s * w / 2, -d / 2, eave + lift), (0, -d / 2, ridge + lift), (0, d / 2, ridge + lift), (s * w / 2, d / 2, eave + lift))
        b.face(paint, (s * w / 2, -d / 2, eave), (s * (w / 2 + .1), -d / 2, 0), (s * (w / 2 + .1), d / 2, 0), (s * w / 2, d / 2, eave))
    b.face(paint, (-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, -d / 2, eave), (0, -d / 2, ridge), (-w / 2, -d / 2, eave))
    b.face(paint, (-w / 2, d / 2 - .02, 0), (-w * .12, d / 2 - .02, 0), (0, d / 2 - .02, ridge), (-w / 2, d / 2 - .02, eave))
    b.face((.06, .055, .05), (-w * .12, d / 2 - .4, 0), (w / 2, d / 2 - .4, 0), (w / 2, d / 2 - .4, eave), (0, d / 2 - .4, ridge))
    for y in (-d / 2, d / 2):
        b.box(POLE, -.04, y - .04, 0, .04, y + .04, ridge + .06)
    b.box((.12, .30, .46), w / 2 - .5, d / 2 - .3, 0, w / 2 - .2, d / 2, .38)


def aid_tent(b, w, d, h, n):
    """A big white ridge tent with the green cross on its roof and by its door."""
    eave = h * .58
    for s in (1, -1):
        for lift in (0, .03):
            b.face(CANVAS, (s * w / 2, -d / 2, eave + lift), (0, -d / 2, h + lift), (0, d / 2, h + lift), (s * w / 2, d / 2, eave + lift))
        b.box(CANVAS, *sorted((s * w / 2, s * (w / 2 - .04)))[:1], -d / 2, 0, sorted((s * w / 2, s * (w / 2 - .04)))[1], d / 2, eave)
        for k in range(3):          # windows of mesh
            y = -d / 2 + d * (k + .5) / 3
            b.box((.40, .44, .42), *sorted((s * w / 2, s * (w / 2 + .02)))[:1], y - .6, eave * .45, sorted((s * w / 2, s * (w / 2 + .02)))[1], y + .6, eave * .85)
        slope = math.hypot(w / 2, h - eave)
        for (u0, u1), (v0, v1) in (((-.24, .24), (-.72, .72)), ((-.72, .72), (-.24, .24))):          # the cross, on the slope of the roof
            spots = [(s * w / 4 + s * v / slope * w / 2, u, eave + (h - eave) / 2 - v / slope * (h - eave) + .05 + abs(u0) * .012) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            b.face(GREEN, *spots)
    b.face(CANVAS, (-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, -d / 2, eave), (0, -d / 2, h), (-w / 2, -d / 2, eave))
    for s in (1, -1):
        b.face(CANVAS, (s * w / 2, d / 2, 0), (s * .9, d / 2, 0), (s * .9, d / 2, eave), (s * w / 2, d / 2, eave))
    b.face(CANVAS, (-w / 2, d / 2, eave), (w / 2, d / 2, eave), (0, d / 2, h))
    b.face((.05, .05, .05), (-.9, d / 2 - .5, 0), (.9, d / 2 - .5, 0), (.9, d / 2 - .5, eave), (-.9, d / 2 - .5, eave))
    mark(b, -w / 2 + .95, d / 2, eave * .62, .5)


def water_point(b, w, d, h, n):
    """A tank on a stand with six taps, and the cans people have left to keep their place."""
    b.box(CEMENT, -w / 2, -d / 2, -.6, w / 2, d / 2, .12)
    for x in (-1.3, 1.3):
        for y in (-d / 2 + .5, -d / 2 + 2.5):
            b.box("metal", x - .07, y - .07, .12, x + .07, y + .07, 1.7)
    b.box("metal", -1.5, -d / 2 + .3, 1.6, 1.5, -d / 2 + 2.7, 1.74)
    b.tube((.10, .30, .52) if n % 2 else (.82, .82, .78), 0, -d / 2 + 1.5, 1.74, h - .3, 1.18, sides=14)
    b.tube((.10, .30, .52) if n % 2 else (.82, .82, .78), 0, -d / 2 + 1.5, h - .3, h, 1.18, .3, 14)
    b.box("metal", -w / 2 + .5, .35, .95, w / 2 - .5, .43, 1.03)
    for k in range(6):
        x = -w / 2 + .8 + k * (w - 1.6) / 5
        b.box("metal", x - .03, .4, .8, x + .03, .56, .96)
    for k in range(11):
        x, y = -w / 2 + .6 + k * (w - 1) / 11, .75 + (k * 7 % 3) * .32
        b.box((YELLOW, (.70, .72, .74), (.10, .28, .50))[(k + n) % 3], x, y, .12, x + .24, y + .16, .5)


def latrines(b, w, d, h, n):
    """A row of plastic cabins."""
    count = round(w / 1.25)
    for k in range(count):
        x = -w / 2 + w * k / count
        b.box((.10, .32, .52) if (k + n) % 5 else (.16, .42, .30), x + .03, -d / 2, .1, x + w / count - .03, d / 2, h - .25)
        b.box((.74, .76, .74), x, -d / 2 - .04, h - .25, x + w / count, d / 2 + .04, h)
        b.box((.08, .24, .40), x + .16, d / 2, .15, x + w / count - .16, d / 2 + .03, h - .4)
        b.box("rubber", x, -d / 2, 0, x + w / count, d / 2, .1)


def food_point(b, w, d, h, n):
    """A canopy over a trestle: rice and beans in pots, sacks behind, and a rope to keep the line."""
    for x in (-w / 2 + .1, w / 2 - .1):
        for y in (-d / 2 + .1, d * .12):
            b.box("metal", x - .04, y - .04, -.3, x + .04, y + .04, h - .5)
    b.hip(CANVAS, -w / 2, -d / 2, w / 2, d * .14, h - .5, h, .25)
    b.box("wood", -w / 2 + .5, d * .02, .78, w / 2 - .5, d * .02 + .7, .84)
    for x in (-w / 2 + .7, 0, w / 2 - .7):
        b.box("wood", x - .04, d * .02 + .1, 0, x + .04, d * .02 + .6, .78)
    for k in range(4):
        b.tube("metal", -w / 2 + 1.3 + k * (w - 2.6) / 3, d * .02 + .35, .84, 1.16, .27, sides=10)
    for k in range(14):
        x, z = -w / 2 + .5 + k % 7 * .72, k // 7 * .24
        b.box((.76, .72, .62), x, -d / 2 + .5, z, x + .66, -d / 2 + 1.0, z + .22)
    for x in (-w / 2 + .6, w / 2 - .6):
        for k in range(3):
            y = d * .2 + k * d * .13
            b.tube((.76, .74, .70), x, y, 0, .95, .03, sides=6)
        b.box(BLUE, x - .01, d * .2, .86, x + .01, d * .46, .9)
    mark(b, 0, d * .14 + .26, h - .72, .34)


def clinic(b, w, d, h, n):
    """The old health post: one low concrete building, the cross on its roof for whoever is flying, and a ward full to the gallery."""
    front, white = d / 2 - 2.6, (.76, .77, .72)
    b.box(white, -w / 2, -d / 2, -1.2, w / 2, front, h - 1.0)
    b.box(GREEN, -w / 2 - .02, -d / 2 - .02, .9, w / 2 + .02, front + .02, 1.2)
    b.box(CEMENT, -w / 2 - .4, -d / 2 - .4, h - 1.0, w / 2 + .4, d / 2, h - .75)
    b.box(CEMENT, -w / 2, front, -1.2, w / 2, d / 2, .15)
    for k in range(8):
        x = -w / 2 + .3 + k * (w - .6) / 7
        b.box(white, x - .14, d / 2 - .35, .15, x + .14, d / 2 - .07, h - 1.0)
    b.windows(("y", front, 1), -w / 2 + .6, w / 2 - .6, 9, 1.35, 1.5, 1.2, skip=(4,))
    b.windows(("y", -d / 2, -1), -w / 2 + .6, w / 2 - .6, 9, 1.35, 1.5, 1.2)
    b.pane(("y", front, 1), 0, .15, 1.9, 2.3)
    mark_up(b, 0, -1.4, h - .72, 3.4)
    b.box(white, -4.6, d / 2 - .16, h - .75, 4.6, d / 2 - .02, h + .45)
    write(b, GREEN, "CLINICA", .72, lambda u, v: (-.5 - u, d / 2 - .005, h - .15 + v))
    mark(b, 3.6, d / 2 - .02, h - .15, .46)
    for k in range(5):          # cots along the gallery
        x = -w / 2 + 1.6 + k * 2.3
        b.box("metal", x - .9, front + .35, .5, x + .9, front + 1.05, .56)
        b.box((.72, .74, .70), x - .86, front + .38, .56, x + .86, front + 1.02, .66)
    b.tube((.05, .055, .06), w / 2 - 2, -d / 2 + 2, h - .75, h + .8, .9, sides=10)
    b.box((.30, .34, .30), -w / 2 - 2.6, -d / 2 + 1, 0, -w / 2 - .6, -d / 2 + 3.6, 1.5)


def school(b, w, d, h, n):
    """Two floors of classrooms on galleries. Nobody has had a lesson here since the camp came."""
    front, paint, floor = d / 2 - 2.0, (.56, .64, .62), (h - .9) / 2
    b.box(paint, -w / 2, -d / 2, -1.2, w / 2, front, h - .9)
    b.box((.30, .42, .46), -w / 2 - .02, -d / 2 - .02, -1.2, w / 2 + .02, front + .02, 1.1)
    for level in (1, 2):
        b.box(CEMENT, -w / 2 - .2, -d / 2 - .2, level * floor - .2, w / 2 + .2, d / 2, level * floor + (.04 if level == 2 else 0))
    b.railing(-w / 2 + 1.7, d / 2 - .1, w / 2 - 1.7, d / 2 - .1, floor)
    for k in range(9):
        x = -w / 2 + .2 + k * (w - .4) / 8
        b.box(CEMENT, x - .15, d / 2 - .35, -1.2, x + .15, d / 2 - .05, h - .9)
    for level in (0, 1):
        for k in range(6):
            x = -w / 2 + 2.4 + (w - 4.8) * (k + .5) / 6
            b.pane(("y", front, 1), x - 2.0, level * floor + .02, 1.0, 2.1, glass="door")
            b.pane(("y", front, 1), x + .7, level * floor + 1.1, 2.6, 1.2)
        b.windows(("y", -d / 2, -1), -w / 2 + .6, w / 2 - .6, 12, level * floor + 1.1, 2.0, 1.2)
    for s in (1, -1):
        for k in range(18):
            z = floor * (1 - k / 18)
            b.box(CEMENT, s * (w / 2 - .85) - .8, d / 2 + k * .29, z - .3, s * (w / 2 - .85) + .8, d / 2 + (k + 1) * .29, z)
    b.box(paint, -4.4, d / 2 - .2, h - .9, 4.4, d / 2 - .05, h + .5)
    write(b, (.16, .24, .30), "ESCUELA", .78, lambda u, v: (-u, d / 2 - .035, h - .2 + v))
    for k in range(5):          # sheets hung over the rail by the people who live here now
        x = -w / 2 + 4 + k * w / 6
        b.box(TARPS[(k + n) % 5], x, d / 2 - .06, floor + .1, x + 1.6, d / 2 - .02, floor + .95)


def goal(b, w, d, h, n):
    """A football goal, still used."""
    for x in (-w / 2, w / 2 - .1):
        b.box("whitepaint", x, d / 2 - .1, -.3, x + .1, d / 2, h)
        limb(b, "whitepaint", (x + .05, d / 2 - .05, h), (x + .05, -d / 2, .05), .04, .04, 5)
    b.box("whitepaint", -w / 2, d / 2 - .1, h - .1, w / 2, d / 2, h)


def aid_truck(b, w, d, h, n):
    """A white box truck with a green stripe and the cross on its roof."""
    b.box(CANVAS, -w / 2 + .1, d / 2 - 1.8, .5, w / 2 - .1, d / 2, 2.15)
    b.box("rubber", -w / 2 + .08, d / 2 - .02, .45, w / 2 - .08, d / 2 + .1, .85)
    b.face("glass", (w / 2 - .2, d / 2 + .01, 1.3), (-w / 2 + .2, d / 2 + .01, 1.3), (-w / 2 + .2, d / 2 + .01, 2.0), (w / 2 - .2, d / 2 + .01, 2.0))
    b.box(CANVAS, -w / 2, -d / 2, .7, w / 2, d / 2 - 1.9, h)
    b.box(GREEN, -w / 2 - .02, -d / 2 - .01, 1.1, w / 2 + .02, d / 2 - 1.89, 1.35)
    for s in (1, -1):
        x = s * (w / 2 + .02)
        for (u, v) in ((.14, .44), (.44, .14)):
            lo, hi = sorted((x, x + s * .02))
            b.box(GREEN, lo - u * .01, -1.3 - u, 2.15 - v, hi + u * .01, -1.3 + u, 2.15 + v)
    mark_up(b, 0, -1.2, h, .9)
    wheels(b, w, d * .34, -d * .3, .46)


def white_flag(b, w, d, h, n):
    """A sheet on a pole."""
    b.box(POLE, -.03, -.03, -.5, .03, .03, h)
    b.face((.80, .80, .76), (.03, 0, h - 1.1), (w - .1, .12, h - 1.2), (w - .05, .05, h - .2), (.03, 0, h - .05))


def fire_drum(b, w, d, h, n):
    """An oil drum with holes punched in it and something burning."""
    b.tube("rust", 0, 0, 0, .88, .3, sides=9)
    for k in range(6):
        a = k * math.tau / 6
        b.box(CHAR, math.cos(a) * .29 - .05, math.sin(a) * .29 - .05, .3 + k % 2 * .25, math.cos(a) * .29 + .05, math.sin(a) * .29 + .05, .4 + k % 2 * .25)
    b.box("lamp", -.17, -.17, .84, .17, .17, .93)
    b.tube((.86, .36, .06), 0, 0, .9, 1.25, .14, .02, 5)


def stall(b, w, d, h, n):
    """A market stall: four poles, a cloth, and what came in on the boat this morning."""
    cloth = TARPS[(n * 2 + 1) % 5] if n % 3 else (.70, .22, .16)
    for x in (-w / 2 + .05, w / 2 - .05):
        for y, tall in ((-d / 2 + .05, h), (d / 2 - .05, h - .35)):
            b.box(POLE, x - .035, y - .035, -.3, x + .035, y + .035, tall)
    for lift in (0, .02):
        b.face(cloth, (-w / 2 - .25, -d / 2 - .2, h + lift), (w / 2 + .25, -d / 2 - .2, h + lift), (w / 2 + .25, d / 2 + .3, h - .42 + lift), (-w / 2 - .25, d / 2 + .3, h - .42 + lift))
    b.box("wood", -w / 2 + .1, -.1, .72, w / 2 - .1, d / 2 - .1, .78)
    for x in (-w / 2 + .2, w / 2 - .25):
        b.box("wood", x, .1, 0, x + .05, d / 2 - .2, .72)
    piles = ((.74, .50, .08), (.20, .40, .12), (.66, .16, .10), (.52, .40, .26), (.80, .72, .40))
    for k in range(5):
        x = -w / 2 + .3 + k * (w - .7) / 5
        b.tube(piles[(k + n) % 5], x + .2, d / 4 - .1, .78, 1.0, .22, .08, 7)
    b.box((.52, .40, .26), -w / 2 + .3, -d / 2 + .2, 0, -w / 2 + 1.0, -d / 2 + .7, .4)
