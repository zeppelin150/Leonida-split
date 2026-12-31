"""Offshore lights, party boats and what marks a dive site."""
import math

import kit_people
from kit_ships import block, hull

GRANITE = (.30, .36, .33)


def reef_light(b, w, d, h, n):
    """An iron lighthouse on screw piles: open legs, a keeper's house on a deck and a lantern on top."""
    paint = ("reddoor", "rust", "hull")[n % 3]
    deck, top = 9.0, h - 4.5
    legs = [(math.cos(i * math.tau / 8 + .39), math.sin(i * math.tau / 8 + .39)) for i in range(8)]
    for x, y in legs:
        for z0, z1, r0, r1 in ((-9, deck, w / 2, w / 2 * .72), (deck, top, w / 2 * .72, 1.7)):
            b.face(paint, *[(x * r + dx, y * r + dy, z) for r, z, s in ((r0, z0, 1), (r0, z0, -1), (r1, z1, -1), (r1, z1, 1)) for dx, dy in ((-y * .18 * s, x * .18 * s),)])
            b.face(paint, *[(x * r + x * .18 * s, y * r + y * .18 * s, z) for r, z, s in ((r0, z0, 1), (r0, z0, -1), (r1, z1, -1), (r1, z1, 1))])
    braces(b, paint, legs, w, deck, top)
    lantern(b, paint, w, deck, top, h)


def braces(b, paint, legs, w, deck, top):
    """Rings of iron between the legs."""
    for k in range(6):
        z = deck + (top - deck) * k / 6
        r = w / 2 * .72 + (1.7 - w / 2 * .72) * k / 6
        for (ax, ay), (cx, cy) in zip(legs, legs[1:] + legs[:1]):
            b.face(paint, (ax * r, ay * r, z), (cx * r, cy * r, z), (cx * r, cy * r, z + .2), (ax * r, ay * r, z + .2))


def lantern(b, paint, w, deck, top, h):
    """The keeper's house, the stair tube and the light."""
    b.tube("deck", 0, 0, deck, deck + .3, w / 2 * .85, sides=8)
    b.tube("hull", 0, 0, deck + .3, deck + 3.4, w / 2 * .5, sides=8)
    b.tube(paint, 0, 0, deck + 3.4, deck + 5.2, w / 2 * .62, .9, 8)
    b.tube(paint, 0, 0, deck + 4, top, .9, .8, 10)
    b.tube("metal", 0, 0, top, top + .25, 2.6, sides=12)
    b.tube("glow", 0, 0, top + .5, top + 2.4, .7, sides=10)
    for i in range(10):
        a = i * math.tau / 10
        b.box(paint, math.cos(a) * 1.4 - .05, math.sin(a) * 1.4 - .05, top + .25, math.cos(a) * 1.4 + .05, math.sin(a) * 1.4 + .05, top + 2.8)
    b.tube(paint, 0, 0, top + 2.8, h, 1.8, .15, 10)
    b.box("wood", -.5, -w / 2 - 3, .6, .5, -w / 2 + 1.5, .8)


def party_boat(b, w, d, h, n):
    """A flat pontoon boat with a rail, a canopy and lights."""
    for x in (-w / 2 + .5, w / 2 - .5):
        b.box("metal", x - .4, -d / 2, -.45, x + .4, d / 2 - .6, .35)
        b.face("metal", (x - .4, d / 2 - .6, -.45), (x + .4, d / 2 - .6, -.45), (x + .4, d / 2 + .2, .3), (x - .4, d / 2 + .2, .3))
    b.box("deck", -w / 2, -d / 2, .35, w / 2, d / 2, .5)
    for x in (-w / 2 + .05, w / 2 - .05):
        b.box(("sign", "mailblue", "awning")[n % 3], x - .04, -d / 2, .5, x + .04, d / 2 - .5, 1.15)
    for x in (-w / 2 + .15, w / 2 - .15):
        for y in (-d / 2 + .3, 0):
            b.box("metal", x - .04, y - .04, .5, x + .04, y + .04, 2.7)
    b.box("awning", -w / 2, -d / 2 + .1, 2.7, w / 2, .3, 2.8)
    for x in (-w / 2 + .12, w / 2 - .12):
        b.box("lamp", x - .05, -d / 2 + .2, 2.62, x + .05, .2, 2.69)
    for i in range(5):
        b.box(("party1", "party2", "party3")[i % 3], -w / 2 + .2 + i * (w - .6) / 4, .26, 2.52, -w / 2 + .4 + i * (w - .6) / 4, .36, 2.7)
    b.box("rubber", -.3, -d / 2 - .6, -.4, .3, -d / 2, 1.1)
    if n % 3 == 0:
        b.box("rubber", -1.1, -d / 2 + .5, .5, 1.1, -d / 2 + 1.2, 1.5)
        for x in (-1.3, 1.3):
            b.box("rubber", x - .3, -d / 2 + .5, .5, x + .3, -d / 2 + 1.1, 1.9)


def float_bar(b, w, d, h, n):
    """A thatched bar on a raft."""
    b.box("deck", -w / 2, -d / 2, .1, w / 2, d / 2, .4)
    for x in (-w / 2 + .4, w / 2 - .4):
        for y in (-d / 2 + .4, d / 2 - .4):
            b.tube("wood", x, y, -1.5, 2.8, .12, sides=6)
    for x0, y0, x1, y1 in ((-2, -2, 2, -1.5), (-2, 1.5, 2, 2), (-2, -2, -1.5, 2), (1.5, -2, 2, 2)):
        b.box("wood", x0, y0, .4, x1, y1, 1.45, "deck")
    b.hip("thatch", -w / 2 + .3, -d / 2 + .3, w / 2 - .3, d / 2 - .3, 2.8, h, .5)
    b.box("lamp", -.3, -.3, 2.5, .3, .3, 2.7)


def dive_boat(b, w, d, h, n):
    """A workboat with a tank rack down the middle and a swim step."""
    hull(b, w, d, -.7, 1.1, "hull", "mailblue", sheer=.7)
    block(b, w * .62, d * .02, d * .24, 1.1, 3.0)
    b.box("awning", -w * .45, -d * .42, 3.0, w * .45, d * .26, 3.1)
    for x in (-w * .42, w * .42):
        for y in (-d * .4, -d * .1):
            b.box("metal", x - .04, y - .04, 1.1, x + .04, y + .04, 3.0)
    b.box("wood", -.35, -d * .4, 1.1, .35, -d * .04, 1.5)
    for i in range(8):
        for x in (-.2, .2):
            b.tube(("yellowfish", "metal")[i % 2], x, -d * .38 + i * d * .044, 1.5, 2.15, .1, .07, 6)
    b.box("deck", -w * .4, -d / 2 - .9, .1, w * .4, -d / 2, .25)
    b.box("metal", -.03, d * .05, 3.1, .03, d * .06, h)
    flag(b, 0, d * .055, h - .9)


def flag(b, x, y, z):
    """Diver down: red with a white stripe."""
    b.box("reddoor", x, y - .01, z, x + 1.1, y + .01, z + .8)
    b.face("hull", (x, y + .02, z + .8), (x + .22, y + .02, z + .8), (x + 1.1, y + .02, z), (x + .88, y + .02, z))
    b.face("hull", (x, y - .02, z + .8), (x + .22, y - .02, z + .8), (x + 1.1, y - .02, z), (x + .88, y - .02, z))


def dive_buoy(b, w, d, h, n):
    b.tube("reddoor", 0, 0, -.4, .55, .5, .42, 10)
    b.tube("hull", 0, 0, .1, .25, .49, .47, 10)
    b.box("metal", -.03, -.03, .5, .03, .03, h)
    flag(b, 0, 0, h - .85)
    b.box("rubber", -.02, -.02, -18, .02, .02, -.4)


def sea_statue(b, w, d, h, n):
    """A stone figure on a plinth, sunk on purpose and grown over."""
    b.box(GRANITE, -1.8, -1.8, -1, 1.8, 1.8, 1.4)
    b.box("concrete", -2.2, -2.2, -1, 2.2, 2.2, .3)
    start, first = len(b.verts), len(b.paints)
    kit_people.POSES["stand"](b, "tourist", 1)
    b.verts[start:] = [(x * 3.2, y * 3.2, z * 3.2 + 1.4) for x, y, z in b.verts[start:]]
    b.paints[first:] = [GRANITE] * (len(b.paints) - first)
    for i, (x, y, z) in enumerate(((.5, .3, 5.8), (-.6, .3, 4.6), (.4, .4, 3.2), (-1.5, 1.0, 1.5), (1.5, -1.2, 1.5), (0, 1.7, 1.2))):
        b.tube(("coral1", "coral2", "coral3")[i % 3], x, y, z, z + .5, .35, .1, 6)


def diver(b, n):
    """Someone swimming level with a tank on their back, head toward +Y."""
    suit, tank = (.04, .05, .06), ("yellowfish", "metal", "cone")[n % 3]
    b.box(suit, -.2, -.35, -.12, .2, .35, .12)
    b.box((.60, .42, .30), -.1, .38, -.1, .1, .62, .12)
    b.box("glass", -.09, .6, -.06, .09, .65, .06)
    for s in (1, -1):
        x0, x1 = sorted((s * .04, s * .18))
        b.box(suit, x0, -1.15, -.08, x1, -.35, .07)
        b.box("mailblue", x0 - .03, -1.75, -.02, x1 + .03, -1.15, .02)
        x0, x1 = sorted((s * .22, s * .3))
        b.box(suit, x0, .1, -.25, x1, .75, -.14)
    b.box(tank, -.1, -.3, .13, .1, .32, .33)
