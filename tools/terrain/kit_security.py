"""Helicopters and a guarded gate."""
import math

from kit_airport import fin, fuselage


def rotor(b, x, y, z, reach, blades):
    b.tube("metal", x, y, z - .5, z + .1, .22, .18, 7)
    for i in range(blades):
        a = i * math.tau / blades + .35
        c, s = math.cos(a), math.sin(a)
        b.face("rubber", (x - s * .14, y + c * .14, z), (x + s * .14, y - c * .14, z), (x + c * reach + s * .14, y + s * reach - c * .14, z - .15), (x + c * reach - s * .14, y + s * reach + c * .14, z - .15))


def tail_rotor(b, y, z, reach):
    for i in range(4):
        a = i * math.tau / 4 + .4
        c, s = math.cos(a) * reach, math.sin(a) * reach
        b.face("rubber", (.32, y - s * .08, z + c * .08), (.32, y + s * .08, z - c * .08), (.32, y + c, z + s), (.32, y + c * .9, z + s * .9))


def helicopter(b, w, d, h, paint, stripe=None, r=1.05, blades=4):
    """Rounded cabin, tail boom and skids."""
    fuselage(b, r, -d * .16, d * .34, 1.55, paint)
    b.box(paint, -.28, -d * .5, 1.75, .28, -d * .12, 2.25)
    fin(b, paint, -d * .42, -d * .47, 1.3, .8, 2.0, h - .6)
    b.box(paint, -r * .55, -d * .1, 2.35, r * .55, d * .14, 2.95)
    b.face("glass", (-r * .8, d * .25, 1.5), (r * .8, d * .25, 1.5), (r * .62, d * .17, 2.45), (-r * .62, d * .17, 2.45))
    for s in (1, -1):
        b.box("glass", *sorted((s * r * .96, s * r * 1.03))[:1], -d * .02, 1.6, max(s * r * .96, s * r * 1.03), d * .15, 2.2)
        b.box("metal", s * 1.15 - .05, -d * .12, .02, s * 1.15 + .05, d * .22, .12)
        for y in (-d * .04, d * .14):
            b.box("metal", min(s * .6, s * 1.15), y - .04, .1, max(s * .6, s * 1.15), y + .04, .9)
    if stripe:
        b.box(stripe, -.3, -d * .4, 1.72, .3, -d * .3, 2.28)
    rotor(b, 0, d * .04, h - .5, w / 2, blades)
    tail_rotor(b, -d * .48, 2.6, .9)


def valkyrie(b, w, d, h, n):
    """Troop carrier with open doors, a nose gun and door guns."""
    helicopter(b, w, d, h, "tactical", r=1.3)
    b.box("rubber", -1.36, -.7, 1.0, 1.36, 1.1, 2.3)
    b.tube("metal", 0, d * .32, .55, .95, .26, .3, 8)
    b.box("metal", -.07, d * .32, .62, .07, d * .32 + 1.5, .74)
    for s in (1, -1):
        b.box("metal", s * 1.55 - .06, -.2, 1.35, s * 1.55 + .06, 1.2, 1.5)
        b.box("metal", min(s * 1.2, s * 2.1), .3, 1.9, max(s * 1.2, s * 2.1), .7, 2.0)


def attack_heli(b, w, d, h, n):
    helicopter(b, w, d, h, "tactical", r=.85, blades=5)
    for s in (1, -1):
        b.box("tactical", min(s * .8, s * 1.7), 0, 1.3, max(s * .8, s * 1.7), .5, 1.4)
        b.box("rubber", s * 1.5 - .17, -.3, 1.0, s * 1.5 + .17, .9, 1.3)


def rescue_heli(b, w, d, h, n):
    helicopter(b, w, d, h, "hull", "reddoor", r=1.1)
    b.box("reddoor", -1.12, -1.1, 1.2, 1.12, -.5, 2.0)


def checkpoint(b, w, d, h, n):
    """Booth on one side, striped arms over both lanes, floodlights and a stop line."""
    b.box("block", w / 2 - 2.6, -1.4, -.3, w / 2 - .3, 1.4, 2.7)
    b.box("glass", w / 2 - 2.65, -1.1, 1.1, w / 2 - .25, 1.1, 2.1)
    b.box("cladding", w / 2 - 3.1, -1.9, 2.7, w / 2 + .1, 1.9, 2.9)
    for s in (1, -1):
        x = s * 3.55
        b.box("cone", x - .2, -.2, -.2, x + .2, .2, 1.15)
        for i in range(6):
            lo, hi = sorted((x - s * i * .56, x - s * (i + 1) * .56))
            b.box("reddoor" if i % 2 else "hull", lo, -.05, .98, hi, .05, 1.1)
    for x in (-w / 2 + .5, w / 2 - .5):
        b.box("metal", x - .07, -2.8, -.4, x + .07, -2.66, h + 2)
        b.box("lamp", x - .4, -2.7, h + 1.6, x + .4, -2.5, h + 2)
    for y in (-3.0, 3.0):
        b.box("sack", -w / 2 + .2, y - .5, -.2, -w / 2 + 2.4, y + .5, 1.1)
