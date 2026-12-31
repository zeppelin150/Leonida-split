"""Shapes for the Merryweather base: barracks, boat shelters, range and obstacle course."""
import math

from kit_airport import tube_along
from kit_town import flat_block


def long_hut(b, w, d, h, doors, floors=1):
    wall = h * .72
    b.box("concrete", -w / 2 - .3, -d / 2 - .3, -.5, w / 2 + .3, d / 2 + .3, .2)
    b.box("block", -w / 2, -d / 2, .2, w / 2, d / 2, wall)
    b.gable("cladding", "block", -w / 2, -d / 2, w / 2, d / 2, wall, h, "x", .5)
    storey = wall / floors
    for f in range(floors):
        for sign in (1, -1):
            spots = max(4, round(w / 2.6))
            skip = [round(spots * (i + .5) / doors) for i in range(doors)] if sign > 0 and f == 0 else []
            b.windows(("y", sign * d / 2, sign), -w / 2 + .4, w / 2 - .4, spots, f * storey + 1.1, 1.1, 1.0, skip=skip)
            for i in skip:
                b.pane(("y", d / 2, 1), -w / 2 + .4 + (w - .8) / spots * (i + .5), .2, 1.1, 2.1, glass="door")


def barracks(b, w, d, h, n):
    """Two floors of bunk rooms with an outside stair at each end."""
    long_hut(b, w, d, h, 3, 2)
    mid = h * .36
    for sign in (1, -1):
        end = sign * w / 2
        lo, hi = sorted((end, end + sign * 1.3))
        b.box("metal", lo, -1, mid - .12, hi, 1, mid)
        b.pane(("x", end, sign), 0, mid, 1, 2, glass="door")
        for i in range(9):
            b.box("metal", lo, 1 + i * .32, mid - .3 - i * mid / 9, hi, 1.32 + i * .32, mid - .18 - i * mid / 9)


def mess_hall(b, w, d, h, n):
    long_hut(b, w, d, h, 2)
    b.box("metal", w / 4, -d / 4, h * .8, w / 4 + 1.4, -d / 4 + 1.4, h + .9)
    b.box("cladding", -4, d / 2, 2.6, 4, d / 2 + 2, 2.75)
    for x in (-3.8, 3.8):
        b.box("metal", x - .07, d / 2 + 1.8, -.3, x + .07, d / 2 + 1.94, 2.6)


def armory(b, w, d, h, n):
    """Blank concrete, one steel door and slit vents."""
    flat_block(b, w, d, h)
    b.paints = ["concrete" if p in ("wall", "wall2") else p for p in b.paints]
    b.pane(("y", d / 2, 1), -w / 4, 0, 3.2, 3, glass="shutterdoor")
    b.pane(("y", d / 2, 1), w / 4, 0, 1.1, 2.1, glass="door")
    b.windows(("x", w / 2, 1), -d / 2, d / 2, 4, h * .62, 1.2, .3)
    b.windows(("x", -w / 2, -1), -d / 2, d / 2, 4, h * .62, 1.2, .3)


def posts(b, paint, xs, ys, top, thick=.1, low=-.5):
    for x in xs:
        for y in ys:
            b.box(paint, x - thick, y - thick, low, x + thick, y + thick, top)


def guard_tower(b, w, d, h, n):
    top = h - 3
    posts(b, "metal", (-w * .4, w * .4), (-d * .4, d * .4), top, .12)
    for i in range(int(top / .4)):
        b.box("metal", -.3, d * .42, i * .4, .3, d * .45, i * .4 + .05)
    b.box("deck", -w / 2, -d / 2, top, w / 2, d / 2, top + .15)
    for x0, y0, x1, y1 in ((-w / 2, -d / 2, w / 2, -d / 2 + .12), (-w / 2, d / 2 - .12, w / 2, d / 2), (-w / 2, -d / 2, -w / 2 + .12, d / 2), (w / 2 - .12, -d / 2, w / 2, d / 2)):
        b.box("block", x0, y0, top, x1, y1, top + 1.1)
    posts(b, "metal", (-w * .45, w * .45), (-d * .45, d * .45), h - .4, .07, top)
    b.hip("cladding", -w / 2, -d / 2, w / 2, d / 2, h - .4, h + .5, .4)


def boat_shelter(b, w, d, h, n):
    posts(b, "metal", [-w / 2 + .3 + (w - .6) * i / 3 for i in range(4)], (-d / 2 + .3, d / 2 - .3), h * .75, .14)
    b.gable("cladding", "cladding", -w / 2, -d / 2, w / 2, d / 2, h * .75, h, "x", .4)
    b.box("concrete", -w / 2, -d / 2, -.4, w / 2, d / 2, .06)
    for x in (-w / 3, 0, w / 3):
        start = len(b.verts)
        gofast(b, 2.8, 12.5, 2, n)
        b.verts[start:] = [(x + p, q * .95, z + 1.1) for p, q, z in b.verts[start:]]
        for y in (-3, 2.5):
            b.box("metal", x - .9, y, 0, x + .9, y + .2, .95)


def gofast(b, w, d, h, n):
    """Long, low race boat: pointed bow, small cockpit, three outboards."""
    half, deck = w / 2, .75
    outline = [(-half, -d / 2), (half, -d / 2), (half, 0), (half * .62, d * .27), (0, d / 2), (-half * .62, d * .27), (-half, 0)]
    keel = [(x * .5, y * .88) for x, y in outline]
    for i in range(7):
        j = (i + 1) % 7
        b.face("tactical", (*keel[i], -.35), (*keel[j], -.35), (*outline[j], deck), (*outline[i], deck))
    b.face("hull", *[(x, y, deck) for x, y in outline])
    b.box("tactical", -.35, d * .02, deck, .35, d * .36, deck + .05)
    b.box("door", -half * .72, -d * .3, deck - .02, half * .72, -d * .04, deck + .03)
    for x in (-.55, .55):
        for y in (-d * .26, -d * .14):
            b.box("skirt", x - .28, y, deck, x + .28, y + .55, deck + .75)
    b.face("glass", (-half * .7, -d * .02, deck), (half * .7, -d * .02, deck), (half * .55, -d * .07, deck + .62), (-half * .55, -d * .07, deck + .62))
    for x in (-.75, 0, .75):
        b.box("door", x - .22, -d / 2 - .6, -.2, x + .22, -d / 2, deck + .5)


def fuel_tank(b, w, d, h, n):
    """An upright tank, or one lying on saddles where it's longer than it is tall."""
    if d > h * 1.3:
        r = min(w, h - .5) / 2
        tube_along(b, "trim", 0, -d / 2, d / 2, h - r, r, 14, "trim")
        tube_along(b, "reddoor", 0, -.3, .3, h - r, r + .03, 14, "reddoor")
        for y in (-d * .3, d * .3):
            b.box("concrete", -r * .8, y - .25, -.4, r * .8, y + .25, h - r * 1.6)
        return
    b.tube("trim", 0, 0, -.3, h - .5, w * .46, sides=18)
    b.tube("trim", 0, 0, h - .5, h, w * .46, w * .1, 18)
    b.tube("reddoor", 0, 0, h * .45, h * .53, w * .47, sides=18)


def flagpole(b, w, d, h, n):
    b.tube("concrete", 0, 0, -.2, .3, .6, .5)
    b.tube("metal", 0, 0, 0, h, .07, .04, 6)
    for y in (0, .02):
        b.face("tactical", (.05, y, h - 1.7), (2.6, y, h - 1.6), (2.6, y, h - .1), (.05, y, h - .1))


def range_shelter(b, w, d, h, n):
    """Open shed over the firing line with a bench for each lane."""
    b.box("concrete", -w / 2, -d / 2, -.4, w / 2, d / 2, .08)
    posts(b, "wood", [-w / 2 + .2 + (w - .4) * i / 6 for i in range(7)], (-d / 2 + .2, d / 2 - .2), h - .7, .1)
    b.lean("cladding", -w / 2 - .4, w / 2 + .4, -d / 2 - .4, d / 2 + .5, h - .7, h)
    for i in range(6):
        x = -w / 2 + w / 6 * (i + .5)
        b.box("wood", x - .9, d / 2 - 1.5, .85, x + .9, d / 2 - .7, .95)
        b.box("wood", x - .8, d / 2 - 1.3, 0, x - .7, d / 2 - .9, .85)
        b.box("wood", x + .7, d / 2 - 1.3, 0, x + .8, d / 2 - .9, .85)


def berm(b, w, d, h, n):
    """An earth bank, steep on the side that gets shot at."""
    x, back, crest0, crest1, front = w / 2, -d / 2, -d * .12, d * .06, d / 2
    rows = [(back, -.4), (crest0, h), (crest1, h), (front, -.4)]
    for (y0, z0), (y1, z1) in zip(rows, rows[1:]):
        b.face("earth", (-x, y0, z0), (x, y0, z0), (x, y1, z1), (-x, y1, z1))
    for side in (-x, x):
        b.face("earth", *[(side, y, z) for y, z in rows])


side_berm = berm


def target(b, w, d, h, n):
    b.box("wood", -.3, -.05, -.4, -.24, .02, 1.5)
    b.box("wood", .24, -.05, -.4, .3, .02, 1.5)
    b.box("paper", -w / 2, .02, .7, w / 2, .05, h)
    b.box("door", -.2, .05, .8, .2, .07, 1.4)
    b.box("door", -.1, .05, 1.45, .1, .07, 1.7)


def sandbags(b, w, d, h, n):
    for row in range(4):
        for i in range(5 - row % 2):
            x = -w / 2 + (i + .5 + row % 2 * .5) * w / 5
            b.box("sack", x - w / 10 + .02, -d * .3, row * h / 4, x + w / 10 - .02, d * .3, (row + 1) * h / 4 - .02)


def gabion(b, w, d, h, n):
    for i in range(3):
        x = -w / 2 + w / 3 * i
        b.box("sack", x + .02, -d / 2, -.3, x + w / 3 - .02, d / 2, h, "earth")


def course_hurdles(b, w, d, h, n):
    for i in range(4):
        y = -d / 2 + d * (i + .5) / 4
        posts(b, "wood", (-w / 2 + .1, w / 2 - .1), (y,), h * (.6 + .13 * i), .1)
        b.box("wood", -w / 2, y - .09, h * (.6 + .13 * i) - .18, w / 2, y + .09, h * (.6 + .13 * i))


def course_wall(b, w, d, h, n):
    b.box("wood", -w / 2, -.12, -.4, w / 2, .12, h)
    for x in (-w / 2 + .3, 0, w / 2 - .3):
        b.box("trunk", x - .1, -.7, -.4, x + .1, .7, .15)
        b.box("trunk", x - .1, -.22, -.4, x + .1, .22, h - .3)
    for x in (-w / 4, w / 4):
        b.box("sack", x - .03, .14, .2, x + .03, .2, h)


def course_beams(b, w, d, h, n):
    for x in (-w / 3, 0, w / 3):
        b.box("wood", x - .12, -d / 2, h * .6, x + .12, d / 2, h * .6 + .22)
        posts(b, "trunk", (x,), (-d / 2 + .3, 0, d / 2 - .3), h * .6, .12)


def course_bars(b, w, d, h, n):
    posts(b, "metal", (-w / 2 + .1, w / 2 - .1), (-d / 2 + .1, 0, d / 2 - .1), h, .07)
    for x in (-w / 2 + .1, w / 2 - .1):
        b.box("metal", x - .05, -d / 2, h - .05, x + .05, d / 2, h + .05)
    for i in range(int(d / .45)):
        y = -d / 2 + .2 + i * .45
        b.box("metal", -w / 2, y - .025, h - .02, w / 2, y + .025, h + .03)


def course_crawl(b, w, d, h, n):
    """Low wire over sand."""
    b.box("earth", -w / 2, -d / 2, -.3, w / 2, d / 2, .05)
    lines = [-d / 2 + d * i / 6 for i in range(7)]
    posts(b, "wood", (-w / 2, w / 2), lines, h * .75, .05)
    for y in lines:
        b.box("rust", -w / 2, y - .015, h * .6, w / 2, y + .015, h * .6 + .03)
    for x in (-w / 2, -w / 4, 0, w / 4, w / 2):
        b.box("rust", x - .015, -d / 2, h * .6, x + .015, d / 2, h * .6 + .03)


def course_net(b, w, d, h, n):
    """Cargo net up one side of a frame and down the other."""
    posts(b, "wood", (-w / 2 + .15, 0, w / 2 - .15), (0,), h, .15)
    b.box("wood", -w / 2, -.15, h - .15, w / 2, .15, h + .15)
    for sign in (1, -1):
        foot = sign * d / 2
        for i in range(13):
            x = -w / 2 + .2 + (w - .4) * i / 12
            b.face("sack", (x - .025, foot, 0), (x + .025, foot, 0), (x + .025, 0, h), (x - .025, 0, h))
        for i in range(1, 13):
            t = i / 13
            b.box("sack", -w / 2 + .2, foot * (1 - t) - .02, h * t - .03, w / 2 - .2, foot * (1 - t) + .02, h * t + .02)


def course_ropes(b, w, d, h, n):
    posts(b, "wood", (-w / 2 + .15, w / 2 - .15), (-d / 2 + .1, d / 2 - .1), h, .13)
    b.box("wood", -w / 2, -.13, h - .1, w / 2, .13, h + .16)
    for x in (-w / 2 + .15, w / 2 - .15):
        b.box("wood", x - .1, -d / 2, h - .3, x + .1, d / 2, h - .1)
    for i in range(5):
        b.tube("sack", -w / 2 + w * (i + 1) / 6, 0, .3, h, .035, sides=5)


def course_pipes(b, w, d, h, n):
    """Three concrete pipes to crawl through."""
    for x in (-w / 3, 0, w / 3):
        ring = [(x + .7 * math.cos(math.tau * i / 12), .55 + .7 * math.sin(math.tau * i / 12)) for i in range(12)]
        for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
            b.face("concrete", (ax, -d / 2, az), (cx, -d / 2, cz), (cx, d / 2, cz), (ax, d / 2, az))


def course_tyres(b, w, d, h, n):
    for i in range(12):
        x, y = -w / 4 + (i % 2) * w / 2, -d / 2 + (i // 2 + .5) * d / 6
        b.tube("door", x, y, -.1, h * .6, .45, .4, 10)
        b.tube("earth", x, y, h * .6, h * .6 + .01, .22, .22, 8)
