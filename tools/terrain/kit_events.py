"""Things only the events need: the APC, weapons and bags, fishing gear, wreckage and an ambulance.

Hand-held things have their grip at the origin and point toward +Y.
"""
import math

from kit_tapia import limb
from kit_vehicles import wheel

ARMOUR, SHADE, CASING, WOODEN = (.10, .12, .10), (.055, .065, .06), (.05, .05, .055), (.30, .14, .05)


def apc(b, w, d, h, n):
    """An eight-wheeled armoured carrier: sloped nose, high sides, troop doors at the back."""
    half, top = w / 2, 2.05
    side = [(-d / 2, .75), (-d / 2 + .1, top), (d * .22, top), (d * .40, 1.45), (d / 2, 1.05), (d * .44, .55), (-d * .44, .55)]
    for s in (1, -1):
        b.face(ARMOUR, *[(s * half, y, z) for y, z in side])
    for (y0, z0), (y1, z1) in zip(side, side[1:] + side[:1]):
        b.face(ARMOUR if z0 + z1 > 1.4 else SHADE, (-half, y0, z0), (half, y0, z0), (half, y1, z1), (-half, y1, z1))
    for y in (d * .33, d * .13, -d * .13, -d * .33):
        for x in (-half + .06, half - .06):
            wheel(b, x, y, .54, .34)
    for s in (1, -1):
        lo, hi = sorted((s * half, s * (half + .1)))
        b.box(SHADE, lo, -d * .42, 1.12, hi, d * .2, 1.72)
        b.box("lamp", *sorted((s * half * .55, s * half * .8))[:1], d * .455, 1.12, sorted((s * half * .55, s * half * .8))[1], d * .465, 1.28)
        b.box("glass", *sorted((s * .25, s * .95))[:1], d * .30, 1.66, sorted((s * .25, s * .95))[1], d * .335, 1.86)
        b.box(SHADE, *sorted((s * .06, s * (half - .2)))[:1], -d / 2 - .06, .85, sorted((s * .06, s * (half - .2)))[1], -d / 2 + .04, 1.9)
    b.box(SHADE, -half + .2, -d * .42, top, half - .2, -d * .16, top + .1)
    b.box("hull", -half - .012, -d * .12, 1.3, half + .012, d * .06, 1.42)


def apc_turret(b, w, d, h, n):
    """The turret, turning about the origin, with a long automatic cannon."""
    b.box(ARMOUR, -.78, -1.0, 0, .78, .85, .55)
    b.face(ARMOUR, (-.78, .85, .55), (.78, .85, .55), (.4, 1.25, .2), (-.4, 1.25, .2))
    b.box(SHADE, -.95, -.7, .1, -.78, .5, .5)
    limb(b, CASING, (0, .9, .32), (0, 3.5, .32), .07, .055, 8)
    limb(b, CASING, (0, 3.3, .32), (0, 3.6, .32), .1, .1, 8)
    b.tube(SHADE, -.35, -.35, .55, .72, .3, .3, 8)
    b.box("glass", .3, .3, .55, .6, .6, .8)


def ak(b, w, d, h, n):
    b.box(CASING, -.02, -.08, -.02, .02, .34, .06)
    b.box(WOODEN, -.022, -.42, -.06, .022, -.08, .05)
    b.box(WOODEN, -.024, .2, -.02, .024, .42, .045)
    limb(b, CASING, (0, .3, .035), (0, .68, .035), .012, .012, 5)
    b.face(CASING, (0, .1, -.02), (0, .19, -.02), (0, .29, -.24), (0, .20, -.25))
    b.box(WOODEN, -.018, -.06, -.13, .018, .01, -.02)


def rifle(b, w, d, h, n):
    b.box(CASING, -.02, -.1, -.02, .02, .3, .07)
    b.box(CASING, -.02, -.36, -.05, .02, -.1, .05)
    limb(b, CASING, (0, .3, .035), (0, .62, .035), .014, .012, 5)
    b.box(CASING, -.014, .06, -.2, .014, .13, -.02)


def pistol(b, w, d, h, n):
    b.box(CASING, -.016, -.03, .0, .016, .17, .045)
    b.box(CASING, -.015, -.04, -.11, .015, .02, .0)


def duffle(b, w, d, h, n):
    paint = ((.07, .08, .08), (.16, .18, .12), (.10, .12, .20))[n % 3]
    limb(b, paint, (-.42, 0, 0), (.42, 0, 0), .2, .2, 8)
    for x in (-.2, .2):
        b.box("skirt", x - .025, -.21, -.21, x + .025, .21, .24)


def rod(b, w, d, h, n):
    """A sea rod bent by whatever is on the line. The first look is straight."""
    bend = 0 if n % 2 == 0 else .7
    pts = [(0, k * .28, k * .24 - bend * (k / 8) ** 2 * 1.3) for k in range(9)]
    for a, c in zip(pts, pts[1:]):
        limb(b, CASING, a, c, .017, .012, 4)
    b.tube("metal", .06, .28, .14, .26, .05, .05, 6)


def surfboard(b, w, d, h, n):
    """A long board. The second look has had a bite taken out of it."""
    paint = "yellowfish" if n < 2 else "tealfish"
    rim = [(math.sin(a) * w / 2 * (1 - .15 * math.cos(a)), math.cos(a) * d / 2) for a in (k * math.tau / 24 for k in range(24))]
    if n % 2:
        rim = [(x * (.35 if x > 0 and -.55 < y / d * 2 < .15 else 1), y) for x, y in rim]
    for (ax, ay), (cx, cy) in zip(rim, rim[1:] + rim[:1]):
        b.face(paint, (ax, ay, .06), (cx, cy, .06), (0, 0, .12))
        b.face("hull", (ax, ay, .06), (cx, cy, .06), (0, 0, 0))
    b.box("hull", -.03, -d * .46, .1, .03, d * .46, .125)


def raft_plank(b, w, d, h, n):
    """A piece of deck big enough to hold on to."""
    for k in range(5):
        b.box("deck" if k % 2 else "wood", -w / 2 + k * w / 5, -d / 2 + (k * 7 % 3) * .16, -.04, -w / 2 + (k + .92) * w / 5, d / 2 - (k * 5 % 4) * .14, .05)
    b.box("wood", -w / 2, -.1, -.12, w / 2, .06, -.04)


def debris(b, w, d, h, n):
    """Splintered hull, a cushion and a cooler."""
    for k in range(7):
        a, r = k * 2.4, .3 + k * .24
        x, y = math.cos(a) * r, math.sin(a) * r
        paint = ("hull", "deck", "mailblue", "hull", "cone", "deck", "sack")[k]
        b.box(paint, x - .3, y - .12, -.05, x + .32, y + .1, .06 + (.2 if paint in ("cone", "sack") else 0))


def rubble(b, w, d, h, n):
    """Broken masonry and glass in a heap."""
    for k in range(34):
        a, r = k * 2.4, (k / 34) ** .7
        x, y, s = math.cos(a) * r * w / 2, math.sin(a) * r * d / 2, .12 + (k * 7 % 9) * .035
        z = (1 - r) * h
        b.box(((.74, .68, .52), "concrete", (.60, .54, .40), "glass", "trim")[k % 5], x - s, y - s * .8, -.05, x + s, y + s * .8, z * .8 + s)


def ambulance(b, w, d, h, n):
    b.box("hull", -w / 2, -d / 2, .5, w / 2, d * .16, h)
    b.box("hull", -w / 2 + .08, d * .16, .5, w / 2 - .08, d * .30, h * .82)
    b.box("hull", -w / 2 + .12, d * .30, .5, w / 2 - .12, d / 2, h * .48)
    b.face("glass", (-w / 2 + .15, d * .305, h * .5), (w / 2 - .15, d * .305, h * .5), (w / 2 - .2, d * .26, h * .8), (-w / 2 + .2, d * .26, h * .8))
    b.box("reddoor", -w / 2 - .012, -d / 2, 1.25, w / 2 + .012, d * .3, 1.45)
    for s in (1, -1):
        x = s * (w / 2 + .015)
        b.box("reddoor", x - .01, -d * .2, 1.75, x + .01, -d * .17 + .2, 2.35)
        b.box("reddoor", x - .01, -d * .2 - .2, 1.95, x + .01, -d * .17 + .4, 2.15)
        for y in (d * .33, -d * .30):
            wheel(b, s * (w / 2 - .14), y, .4, .26)
    b.box("reddoor", -.8, d * .1, h, -.1, d * .14, h + .16)
    b.box("mailblue", .1, d * .1, h, .8, d * .14, h + .16)


def wallets(b, w, d, h, n):
    """A day's takings: wallets, watches and phones in a heap."""
    for k in range(40):
        a, r = k * 2.4, (k / 40) ** .6 * .36
        x, y = math.cos(a) * r, math.sin(a) * r
        b.box((WOODEN, CASING, (.34, .20, .10), (.60, .45, .12), (.12, .14, .22))[k % 5], x - .055, y - .045, (1 - r / .36) * .16, x + .055, y + .045, (1 - r / .36) * .16 + .03)


def hook_line(b, w, d, h, n):
    """A fishing line a metre long, to be stretched to fit."""
    limb(b, "hull", (0, 0, 0), (0, 1, 0), .008, .008, 3)

