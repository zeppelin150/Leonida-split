"""Shops, bars, motels, workshops, civic buildings and docks."""
from kit_homes import across, base, house, shifted, sides, storeys


def storefront(b, x0, x1, front, high, awning="awning", wall="wall"):
    """Glass front, door, awning and a sign board between x0 and x1."""
    mid = (x0 + x1) / 2
    wide = (x1 - x0) / 2 - .9
    b.pane(("y", front, 1), mid - wide / 2 - .55, .45, wide, 2.0)
    b.pane(("y", front, 1), mid + wide / 2 + .55, .45, wide, 2.0)
    b.pane(("y", front, 1), mid, .1, .95, 2.3, glass="door")
    b.face(awning, (x0 + .3, front, 3.25), (x1 - .3, front, 3.25), (x1 - .3, front + 1.4, 2.75), (x0 + .3, front + 1.4, 2.75))
    b.face(awning, (x0 + .3, front + 1.4, 2.75), (x1 - .3, front + 1.4, 2.75), (x1 - .3, front + 1.4, 2.5), (x0 + .3, front + 1.4, 2.5))
    b.box("sign", x0 + .7, front, 3.5, x1 - .7, front + .14, min(high - .3, 4.4))


def roof_clutter(b, w, d, top, n):
    for i in range(1 + n % 3):
        x = -w / 4 + i * w / 4
        b.box("metal", x - .7, -d / 5, top, x + .7, -d / 5 + 1.3, top + 1.0)


def flat_block(b, w, d, h, wall="wall"):
    """Walls with a parapet round a flat roof."""
    base(b, w, d, .1)
    b.box(wall, -w / 2, -d / 2, 0, w / 2, d / 2, h - .7, "flatroof")
    for x0, y0, x1, y1 in ((-w / 2, d / 2 - .25, w / 2, d / 2), (-w / 2, -d / 2, w / 2, -d / 2 + .25),
                           (-w / 2, -d / 2, -w / 2 + .25, d / 2), (w / 2 - .25, -d / 2, w / 2, d / 2)):
        b.box(wall, x0, y0, h - .7, x1, y1, h, "trim")


def upstairs(b, w, d, h, shutter=None):
    """Windows on every floor over the shopfronts of a flat-roofed building, if it's tall enough to have any."""
    for f in range(round((h - 5.2) / 3.05)):
        z = 4.9 + f * 3.05
        for sign in (1, -1):
            b.windows(("y", sign * d / 2, sign), -w / 2 + .4, w / 2 - .4, across(w, 2.9), z, 1.1, 1.5, shutter)
        sides(b, w, -d / 2 + .4, d / 2 - .4, across(d, 4), z, shutter)


def fronts(b, w, front, high, each=8.5):
    """Shopfronts side by side under one colour of awning."""
    count = across(w, each, 1)
    for i in range(count):
        storefront(b, -w / 2 + w / count * i, -w / 2 + w / count * (i + 1), front, min(high, 4.7))


def shop(b, w, d, h, n):
    d -= 1.4
    flat_block(b, w, d, h)
    fronts(b, w, d / 2, h)
    if n % 2:
        b.box("wall2", -w / 4, d / 2 - .3, h, w / 4, d / 2, h + .9, "trim")
    sides(b, w, -d / 2, d / 2, across(d, 6), 1.4, None)
    upstairs(b, w, d, h)
    roof_clutter(b, w, d, h - .7, n)


def shop_row(b, w, d, h, n):
    d -= 1.4
    units = across(w, 7.6 + n % 2, 2)
    flat_block(b, w, d, h - .6)
    for i in range(units):
        x0, x1 = -w / 2 + w / units * i, -w / 2 + w / units * (i + 1)
        b.box(("wall", "wall2", "trim", "wall2")[i % 4], x0 + .04, d / 2 - .1, 0, x1 - .04, d / 2 + .1, h - (0 if i % 2 else .5))
        storefront(b, x0, x1, d / 2 + .1, min(h, 5.2), "awning" if i % 2 else "shutter")
    upstairs(b, w, d + .2, h - .6)
    roof_clutter(b, w, d, h - 1.3, n + 1)


def bar(b, w, d, h, n):
    """Open-sided bar under a big low roof."""
    wall, back = 3.0, -d / 6
    base(b, w, d, .2)
    b.box("deck", -w / 2, -d / 2, .15, w / 2, d / 2, .3)
    b.box("wall", -w / 2 + .5, -d / 2 + .5, .3, w / 2 - .5, back, wall)
    b.hip("thatch" if n % 2 else "roof", -w / 2, -d / 2, w / 2, d / 2, wall + .1, h, .6)
    posts = across(w, 4.5, 3)
    for i in range(posts + 1):
        x = -w / 2 + .3 + (w - .6) * i / posts
        b.tube("wood", x, d / 2 - .3, .3, wall, .11, sides=6)
    for x in (-w / 2 + .3, w / 2 - .3):
        b.tube("wood", x, d / 8, .3, wall, .11, sides=6)
    b.box("wood", -w / 3, d / 10, .3, w / 3, d / 10 + .6, 1.4, "trim")
    for i in range(6):
        b.tube("metal", -w / 3 + .4 + i * w / 8.5, d / 10 + 1.1, .3, 1.05, .16, sides=6)
    b.windows(("y", back, 1), -w / 2 + 1, w / 2 - 1, across(w, 5.5), .9, 1.4, 1.2)
    b.box("sign", -w / 4, d / 2 + .5, wall + .35, w / 4, d / 2 + .65, wall + 1.35)


def food(b, w, d, h, n):
    (bar if n % 3 == 0 else shop)(b, w, d, h, n)


def general(b, w, d, h, n):
    """Could be anything, so it takes turns being a shop, a house or a small office."""
    (shop, house, civic)[n % 3](b, w, d, h, n // 3)


def balcony(b, x, y, sign, z):
    lo, hi = sorted((y, y + sign * 1.5))
    b.box("concrete", x - 1.7, lo, z - .18, x + 1.7, hi, z)
    b.railing(x - 1.7, y + sign * 1.45, x + 1.7, y + sign * 1.45, z)


def hotel(b, w, d, h, n):
    """Rooms with balconies front and back, windows down the sides."""
    floors, rooms, front = storeys(h - 1), across(w, 4.75, 3), d / 2 - 1.8
    tall = (h - 1) / floors
    flat_block(b, w, d - 3.6, h)
    b.hip("roof", -w / 6, -d / 6, w / 6, d / 6, h - .2, h + 2.2)
    for f in range(floors):
        z = f * tall + .1
        for i in range(rooms):
            x = -w / 2 + w / rooms * (i + .5)
            for sign, y in ((1, front), (-1, -front)):
                b.pane(("y", y, sign), x, z, 1.9, 2.2)
                if f:
                    balcony(b, x, y, sign, z)
        sides(b, w, -front + .5, front - .5, across(d, 4.4), z + .8, None)
    b.box("wall2", -4, front, 3.2, 4, d / 2 + .6, 3.6)
    b.box("sign", -5, front + .05, h - 2.2, 5, front + .25, h - .8)


def work(b, w, d, h, n):
    """Corrugated shed with roll-up doors."""
    wall, doors = h * .72, across(w, 7.4, 1) + n % 2
    base(b, w, d, .1)
    b.box("cladding", -w / 2, -d / 2, 0, w / 2, d / 2, wall)
    b.gable("roof", "cladding", -w / 2, -d / 2, w / 2, d / 2, wall, h, "x" if n % 2 else "y", .3)
    for i in range(doors):
        x = -w / 2 + (w - 2.4) / doors * (i + .5)
        b.pane(("y", d / 2, 1), x, 0, min(4.2, (w - 2.4) / doors * .8), min(wall * .8, 4.4), glass="shutterdoor")
    b.pane(("y", d / 2, 1), w / 2 - 1.2, 0, .95, 2.1, glass="door")
    for sign in (1, -1):
        b.windows(("x", sign * w / 2, sign), -d / 2, d / 2, across(d, 5), wall * .66, 1.4, .8)
    b.box("sign", -w / 4, d / 2, wall * .82, w / 4, d / 2 + .12, wall * .82 + .9)


def boat(b, w, d, h, n, low=0.0):
    """Small motor boat, bow towards +Y."""
    half, deck = w * .4, low + .95
    outline = [(-half, -d / 2), (half, -d / 2), (half, d * .1), (half * .6, d * .33), (0, d / 2), (-half * .6, d * .33), (-half, d * .1)]
    keel = [(x * .55, y * .9) for x, y in outline]
    for i in range(7):
        j = (i + 1) % 7
        b.face("hull", (*keel[i], low - .35), (*keel[j], low - .35), (*outline[j], deck), (*outline[i], deck))
    b.face("trim", *[(x, y, deck - .1) for x, y in outline])
    b.box("trim", -half * .6, -d * .12, deck - .1, half * .6, d * .12, deck + .95, "wall2")
    b.pane(("y", d * .12, 1), 0, deck + .35, half, .5)
    b.box("metal", -.25, -d / 2 - .45, low + .1, .25, -d / 2, deck + .35)


def boat_rack(b, w, d, h, n):
    berths, levels = across(w, 4.2), across(h - 1, 2.6, 1)
    for x in range(berths + 1):
        for y in (-d / 2 + .3, d / 2 - .3):
            at = -w / 2 + .2 + (w - .4) * x / berths
            b.box("metal", at - .1, y - .1, -.4, at + .1, y + .1, h)
    for level in range(levels):
        z = .5 + level * (h - 1) / levels
        for y in (-d / 4, d / 4):
            b.box("metal", -w / 2, y - .08, z - .15, w / 2, y + .08, z)
        for i in range(berths):
            if (i * 3 + level + n) % 5:
                shifted(b, -w / 2 + w / berths * (i + .5), 0, lambda k, z=z: boat(k, 3, min(d * .8, 10), 2, i, z + .4))
    b.box("roof", -w / 2 - .2, -d / 2 - .2, h, w / 2 + .2, d / 2 + .2, h + .15)


def civic(b, w, d, h, n):
    """Verandas on the front of every floor, hip roof."""
    wall, front = h - min(h * .26, min(w, d) * .3), d / 2 - min(2, d * .18)
    floors, posts, count = storeys(wall - .2), across(w, 3.4, 4), across(w, 3, 3)
    base(b, w, d, .2)
    b.box("wall", -w / 2, -d / 2, .1, w / 2, front, wall)
    b.hip("roof", -w / 2, -d / 2, w / 2, d / 2, wall, h, .5)
    b.box("deck", -w / 2, front, .05, w / 2, d / 2, .25)
    for i in range(posts):
        x = -w / 2 + .15 + (w - .3) * i / (posts - 1)
        b.box("trim", x - .12, d / 2 - .3, .2, x + .12, d / 2 - .06, wall)
    b.pane(("y", front, 1), -w / 2 + w / count * (count // 2 + .5), .25, 1.5, 2.2, glass="door")
    for f in range(floors):
        z = f * wall / floors
        if f:
            b.box("deck", -w / 2, front, z, w / 2, d / 2, z + .18)
            b.railing(-w / 2, d / 2 - .1, w / 2, d / 2 - .1, z + .18)
        b.windows(("y", front, 1), -w / 2, w / 2, count, z + (.5 if f else .8), 1.2, 1.7, "shutter", skip=() if f else (count // 2,))
        sides(b, w, -d / 2, front, across(d, 4.2), z + .9, "shutter")
