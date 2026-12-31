"""Shapes for Livestock Island: block duplexes, raised homes, raised flats and empty slabs."""
from kit_homes import base


def duplex(b, w, d, h, n):
    """Two small homes back to back under one low roof: painted block, louvred windows, a carport."""
    wall, house = h * .7, w * .8
    base(b, w, d, .15)
    x0, x1 = -w / 2, -w / 2 + house
    b.box("wall", x0, -d / 2, .1, x1, d / 2, wall)
    if n % 3:
        b.hip("flatroof" if n % 2 else "roof", x0, -d / 2, x1, d / 2, wall, h, .6)
    else:
        b.box("trim", x0 - .5, -d / 2 - .5, wall, x1 + .5, d / 2 + .5, wall + .3, "flatroof")
    b.box("trim", x1, -d / 2 + 1, wall - .35, w / 2, d / 2 - .5, wall - .2)
    for y in (-d / 2 + 1.1, d / 2 - .7):
        b.box("metal", w / 2 - .15, y, 0, w / 2 - .05, y + .1, wall - .35)
    for i in (0, 1):
        mid = x0 + house * (i + .5) / 2
        b.pane(("y", d / 2, 1), mid - 1.8, .15, .95, 2.05, glass="door")
        b.pane(("y", d / 2, 1), mid + .7, .95, 1.9, 1.15)
        b.box("concrete", mid - 2.6, d / 2, -.3, mid - 1, d / 2 + 1, .12)
        b.box("metal", mid + .3, -d / 2 - .55, .9, mid + 1.1, -d / 2, 1.5)
    b.windows(("y", -d / 2, -1), x0, x1, 4, 1.05, 1.1, 1)
    b.windows(("x", x0, -1), -d / 2, d / 2, 2, 1.05, 1.1, 1)


def stilts(b, w, d, floor, across, deep):
    for i in range(across):
        for j in range(deep):
            x, y = -w / 2 + .4 + (w - .8) * i / (across - 1), -d / 2 + .4 + (d - .8) * j / (deep - 1)
            b.box("concrete", x - .22, y - .22, -1, x + .22, y + .22, floor)


def stair(b, x, y, top, wide=1.1):
    count = 14
    for i in range(count):
        z = top * (1 - i / count)
        b.box("concrete", x - wide / 2, y + i * .27, z - .28, x + wide / 2, y + (i + 1) * .27, z - .08)


def raised_home(b, w, d, h, n):
    """Factory-built box on concrete posts, metal roof, with the car underneath."""
    floor, wall, front = 3.2, h * .8, d / 2 - 1.6
    stilts(b, w, d, floor, 2, 4)
    b.box("deck", -w / 2, -d / 2, floor, w / 2, d / 2, floor + .25)
    b.box("wall", -w / 2 + .1, -d / 2 + .1, floor + .25, w / 2 - .1, front, wall)
    b.gable("cladding", "wall", -w / 2, -d / 2, w / 2, d / 2, wall, h, "y", .35)
    for x in (-w / 2 + .1, w / 2 - .1):
        b.box("trim", x - .07, d / 2 - .2, floor + .25, x + .07, d / 2 - .06, wall)
    b.railing(-w / 2 + .1, d / 2 - .1, w / 2 - 1.5, d / 2 - .1, floor + .25)
    b.pane(("y", front, 1), w / 4, floor + .3, .95, 2.05, glass="door")
    b.pane(("y", front, 1), -w / 4, floor + 1.1, 1.5, 1.2, "shutter")
    for sign in (1, -1):
        b.windows(("x", sign * (w / 2 - .1), sign), -d / 2 + .5, front - .3, 3, floor + 1.15, 1, 1.2, "shutter")
    stair(b, w / 2 - .75, d / 2, floor + .25)
    if n % 3 == 0:
        b.box("cladding", -w / 2 + .6, -d / 2 + .6, 0, 0, -d / 2 + 3.4, floor)


def raised_flats(b, w, d, h, n):
    """Two floors of workers' flats over open parking."""
    floor, front = 3.4, d / 2 - 1.7
    tall = (h - floor - 2) / 2
    stilts(b, w, d, floor, 7, 3)
    b.box("concrete", -w / 2, -d / 2, floor, w / 2, d / 2, floor + .3)
    b.box("wall", -w / 2, -d / 2, floor + .3, w / 2, front, h - 2)
    b.hip("cladding", -w / 2, -d / 2, w / 2, d / 2, h - 2, h, .7)
    for f in (0, 1):
        z = floor + .3 + f * tall
        b.box("concrete", -w / 2, front, z - .2, w / 2, d / 2, z)
        b.railing(-w / 2, d / 2 - .08, w / 2, d / 2 - .08, z)
        for i in range(6):
            x = -w / 2 + w / 6 * (i + .5)
            b.pane(("y", front, 1), x - 1.3, z, .95, 2.05, glass="door")
            b.pane(("y", front, 1), x + .7, z + .9, 1.6, 1.2, "shutter")
        b.windows(("y", -d / 2, -1), -w / 2, w / 2, 12, z + .9, 1.1, 1.2)
    for i in range(7):
        x = -w / 2 + .12 + (w - .24) * i / 6
        b.box("trim", x - .1, d / 2 - .24, floor + .3, x + .1, d / 2 - .04, h - 2)
    stair(b, -w / 2 + 1, d / 2, floor + .3, 1.4)
    b.box("wall2", w / 2 - 4, -d / 2 + 1, 0, w / 2 - .6, front - 1, floor)


def slab(b, w, d, h, n):
    """What's left after a trailer is gone: the pad, the steps and the hook-ups."""
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, .12)
    b.box("concrete", w / 2, 0, -.3, w / 2 + .9, 1.2, .5)
    b.box("concrete", w / 2 + .9, 0, -.3, w / 2 + 1.2, 1.2, .25)
    b.box("wood", -w / 2 - .3, -d / 3, -.4, -w / 2 - .15, -d / 3 + .15, 1.6)
    b.box("metal", -w / 2 - .35, -d / 3 - .1, 1, -w / 2 - .1, -d / 3 + .25, 1.5)
    if n % 2:
        for i in range(5):
            b.box("rust", -w / 3 + i * .7, -d / 4 + (i * 7 % 5) * .8, .12, -w / 3 + i * .7 + .9, -d / 4 + (i * 7 % 5) * .8 + .5, .3 + i % 3 * .1)
