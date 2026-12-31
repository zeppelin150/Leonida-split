"""The promenade's stands and stage, the gym, the gun shop, launch houses and the ops center."""
import math

from kit_town import flat_block, storefront


def coffee_stand(b, w, d, h, n):
    """A tiled kiosk with a counter hatch, a striped awning and a big cup on the roof."""
    b.box("wall2", -w / 2 + .4, -d / 2 + .3, 0, w / 2 - .4, d / 2 - .7, 1.05)
    for x in (-w / 2 + .45, w / 2 - .45):
        for y in (-d / 2 + .35, d / 2 - .75):
            b.box("trim", x - .06, y - .06, 1.05, x + .06, y + .06, 2.5)
    b.box("wall", -w / 2 + .4, -d / 2 + .3, 1.05, w / 2 - .4, -d / 2 + .45, 2.5)
    b.box("wood", -w / 2 + .2, d / 2 - .85, 1.05, w / 2 - .2, d / 2 - .4, 1.13)
    b.box("metal", -.9, -.5, 1.05, -.2, 0, 1.6)
    b.box("lamp", -w / 2 + .6, -d / 2 + .5, 2.42, w / 2 - .6, -d / 2 + .6, 2.48)
    b.box("roof", -w / 2 + .1, -d / 2, 2.5, w / 2 - .1, d / 2 - .4, 2.66)
    for i in range(8):
        x = -w / 2 + .1 + (w - .2) * i / 8
        b.face("awning" if i % 2 else "hull", (x, d / 2 - .4, 2.62), (x + (w - .2) / 8, d / 2 - .4, 2.62), (x + (w - .2) / 8, d / 2 + .6, 2.15), (x, d / 2 + .6, 2.15))
    b.tube("hull", .9, -.3, 2.66, 3.3, .24, .32, 10)
    b.tube("wood", .9, -.3, 2.85, 3.08, .275, .3, 10)


def food_truck(b, w, d, h, n):
    """Long side to the customers, hatch open."""
    b.box("sign", -w / 2, -d / 2, .5, w / 2 - 1.5, d / 2, h - .2)
    b.box("hull", w / 2 - 1.5, -d / 2, .5, w / 2, d / 2, 2.3)
    b.box("glass", w / 2 - .6, -d / 2 + .15, 1.4, w / 2 + .02, d / 2 - .15, 2.2)
    b.box("rubber", -w / 2 + .8, d / 2 - .02, 1.4, w / 2 - 2.4, d / 2 + .02, 2.4)
    b.box("lamp", -w / 2 + .9, d / 2 - .1, 2.3, w / 2 - 2.5, d / 2 + .04, 2.38)
    b.face("awning", (-w / 2 + .8, d / 2, 2.45), (w / 2 - 2.4, d / 2, 2.45), (w / 2 - 2.4, d / 2 + 1.1, 2.75), (-w / 2 + .8, d / 2 + 1.1, 2.75))
    b.box("metal", -w / 2 + .8, d / 2, 1.3, w / 2 - 2.4, d / 2 + .4, 1.36)
    for x in (-w / 2 + 1.2, w / 2 - 1.2):
        for y in (-d / 2, d / 2 - .25):
            b.box("rubber", x - .4, y, 0, x + .4, y + .25, .8)


def dance_floor(b, w, d, h, n):
    """Lit squares under strings of bulbs on four poles."""
    count = 8
    for i in range(count):
        for j in range(count):
            x, y = -w / 2 + 1 + (w - 2) * i / count, -d / 2 + 1 + (d - 2) * j / count
            step = (w - 2) / count
            paint = ("party1", "party2", "party3", "party4")[(i * 3 + j * 5 + i * j) % 4]
            b.box(paint, x + .04, y + .04, 0, x + step - .04, y + step - .04, .2)
    b.box("trim", -w / 2 + .8, -d / 2 + .8, -.3, w / 2 - .8, d / 2 - .8, .14)
    corners = [(-w / 2 + .3, -d / 2 + .3), (w / 2 - .3, -d / 2 + .3), (w / 2 - .3, d / 2 - .3), (-w / 2 + .3, d / 2 - .3)]
    for x, y in corners:
        b.tube("wood", x, y, -.3, h, .09, .07, 6)
    pairs = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3)]
    for p, q in pairs:
        (x0, y0), (x1, y1) = corners[p], corners[q]
        bulbs = 14
        for k in range(1, bulbs):
            t = k / bulbs
            x, y, z = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h - .1 - math.sin(t * math.pi) * .9
            b.box("lamp", x - .06, y - .06, z - .14, x + .06, y + .06, z)


def dj_stage(b, w, d, h, n):
    """A low stage with a desk, two speaker stacks and a lighting truss."""
    b.box("wood", -w / 2, -d / 2, -.3, w / 2, d / 2, .7)
    b.box("rubber", -1.6, .4, .7, 1.6, 1.2, 1.7)
    b.box("party2", -1.55, 1.2, .85, 1.55, 1.24, 1.55)
    b.box("metal", -1.2, .5, 1.7, -.3, 1.1, 1.78)
    b.box("metal", .3, .5, 1.7, 1.2, 1.1, 1.78)
    for x in (-w / 2 + 1.1, w / 2 - 1.1):
        for k in range(3):
            b.box("rubber", x - .7, 1.2, .7 + k * 1.05, x + .7, 2.3, 1.7 + k * 1.05)
            b.tube("metal", x, 2.3, 0, 0, .1, .1, 3)
            b.box("metal", x - .4, 2.3, .85 + k * 1.05, x + .4, 2.33, 1.55 + k * 1.05)
    for x in (-w / 2 + .15, w / 2 - .15):
        b.box("metal", x - .12, -d / 2 + .2, 0, x + .12, -d / 2 + .44, h)
        b.box("metal", x - .12, d / 2 - .44, 0, x + .12, d / 2 - .2, h)
    for y in (-d / 2 + .3, d / 2 - .3):
        b.box("metal", -w / 2, y - .12, h - .3, w / 2, y + .12, h)
    for i in range(7):
        x = -w / 2 + 1 + (w - 2) * i / 6
        b.box(("party1", "party3", "party4")[i % 3], x - .18, d / 2 - .45, h - .7, x + .18, d / 2 - .1, h - .3)
    b.face("shutter", (-w / 2, -d / 2 + .3, .7), (w / 2, -d / 2 + .3, .7), (w / 2, -d / 2 + .3, h - .3), (-w / 2, -d / 2 + .3, h - .3))


def fountain(b, w, d, h, n):
    r = w / 2
    b.tube("concrete", 0, 0, -.3, .55, r, sides=20)
    b.tube("pool", 0, 0, .5, .58, r - .45, sides=20)
    b.tube("concrete", 0, 0, .55, 1.5, .45, .35, 10)
    b.tube("concrete", 0, 0, 1.4, 1.6, .5, 1.3, 14)
    b.tube("pool", 0, 0, 1.6, 1.64, 1.2, sides=14)
    b.tube("hull", 0, 0, 1.6, h, .12, .02, 6)
    for i in range(10):
        a = i * math.tau / 10
        c, s = math.cos(a), math.sin(a)
        b.face("jelly", (c * 1.2, s * 1.2, 1.6), (c * 1.25 - s * .1, s * 1.25 + c * .1, 1.6), (c * 1.9, s * 1.9, .6), (c * 1.8, s * 1.8, .6))


def bandstand(b, w, d, h, n):
    """Eight posts, a raised floor and a pointed roof."""
    r, sides = w / 2, 8
    b.tube("concrete", 0, 0, -.4, .8, r, sides=sides)
    for i in range(sides):
        a = i * math.tau / sides
        x, y = math.cos(a) * (r - .3), math.sin(a) * (r - .3)
        b.box("trim", x - .09, y - .09, .8, x + .09, y + .09, h - 2.2)
    b.tube("trim", 0, 0, h - 2.3, h - 2.1, r + .1, sides=sides)
    b.tube("shutter", 0, 0, h - 2.1, h - .5, r + .3, .3, sides)
    b.tube("trim", 0, 0, h - .5, h, .15, .02, 6)
    b.box("lamp", -.3, -.3, h - 2.45, .3, .3, h - 2.3)
    for k in range(4):
        b.box("concrete", -1, r + k * .3 - .3, -.4, 1, r + k * .3, .65 - k * .18)


def outdoor_gym(b, w, d, h, n):
    """Benches, racks and bars on a rubber mat."""
    b.box("mailblue", -w / 2, -d / 2, -.3, w / 2, d / 2, .08)
    for i in range(3):
        x = -w / 2 + 2.4 + i * 3.4
        b.box("rubber", x - .2, -2.6, .4, x + .2, -1.0, .52)
        for s in (-.55, .55):
            b.box("metal", x + s - .04, -1.3, .08, x + s + .04, -1.2, 1.15)
        b.box("metal", x - .95, -1.3, 1.1, x + .95, -1.24, 1.15)
        for s in (-.85, .85):
            b.box("rubber", x + s - .06, -1.5, .9, x + s + .06, -1.04, 1.36)
    b.box("metal", -w / 2 + 1, d / 2 - 1.2, .5, -w / 2 + 6, d / 2 - .7, .56)
    for i in range(9):
        b.box("rubber", -w / 2 + 1.1 + i * .55, d / 2 - 1.25, .56, -w / 2 + 1.4 + i * .55, d / 2 - .65, .78)
    for x in (2.5, 5, 7.5):
        b.box("reddoor", x - .06, 1.4, .08, x + .06, 1.52, 2.6)
        b.box("reddoor", x - .06, 3.4, .08, x + .06, 3.52, 2.6)
    for y in (1.46, 3.46):
        b.box("reddoor", 2.5, y - .03, 2.5, 7.5, y + .03, 2.58)
    b.box("metal", 3, -3.6, .08, 7.6, -3.5, 1.2)


def gym(b, w, d, h, n):
    """A converted hall with a glass front and rows of machines behind it."""
    flat_block(b, w, d, h)
    b.box("glass", -w / 2 + 1, d / 2, .4, w / 2 - 5, d / 2 + .1, 3.6)
    for i in range(8):
        x = -w / 2 + 1 + (w - 6) * i / 7
        b.box("trim", x - .07, d / 2, .3, x + .07, d / 2 + .18, 3.7)
    b.box("rubber", w / 2 - 4, d / 2, 0, w / 2 - 1.6, d / 2 + .12, 2.6)
    b.box("cone", -w / 2 + .6, d / 2 + .02, 4.6, w / 2 - .6, d / 2 + .3, 6.6)
    b.box("hull", -5, d / 2 + .3, 5.5, 5, d / 2 + .4, 5.7)
    for s in (-1, 1):
        for k, tall in ((3.4, 1.5), (4.1, 1.1), (4.7, .7)):
            b.box("hull", s * k - .22, d / 2 + .3, 5.6 - tall / 2, s * k + .22, d / 2 + .42, 5.6 + tall / 2)


def gun_shop(b, w, d, h, n):
    """Red, white and black front, barred windows and a steel door."""
    flat_block(b, w, d, h, "hull")
    storefront(b, -w / 2, w / 2, d / 2, 3.6, "reddoor", "hull")
    b.box("reddoor", -w / 2 - .1, d / 2, 3.7, w / 2 + .1, d / 2 + .35, 5.7)
    b.box("hull", -w / 2 + 1.2, d / 2 + .35, 4.2, w / 2 - 1.2, d / 2 + .42, 5.2)
    b.box("rubber", -w / 2 - .1, d / 2, 5.7, w / 2 + .1, d / 2 + .4, 6.0)
    for i in range(15):
        x = -w / 2 + 1 + (w - 2) * i / 14
        b.box("metal", x - .025, d / 2 + .1, .8, x + .025, d / 2 + .16, 3.0)


def launch_house(b, w, d, h, n):
    """A boathouse over the water, open at the front, with a launch inside and a deck behind."""
    for x in (-w / 2 + .2, w / 2 - .2):
        for y in range(5):
            spot = -d / 2 + .3 + (d - .6) * y / 4
            b.box("wood", x - .18, spot - .18, -7, x + .18, spot + .18, 4)
        b.box("cladding", x - .1, -d / 2, .5, x + .1, d / 2, 4)
        lo, hi = sorted((x, x - math.copysign(1.5, x)))
        b.box("deck", lo, -d / 2, .5, hi, d / 2, .72)
    b.box("deck", -w / 2, -d / 2 - 3.5, .5, w / 2, -d / 2 + 1.4, .72)
    b.box("cladding", -w / 2, -d / 2 - .1, .7, w / 2, -d / 2 + .1, 4)
    b.box("door", -.6, -d / 2 - .15, .72, .6, -d / 2 + .15, 2.8)
    b.gable("shutter", "cladding", -w / 2, -d / 2, w / 2, d / 2, 4, h, "y", .4)
    b.box("lamp", -.3, d / 2 - .3, 3.7, .3, d / 2 - .1, 3.9)
    start = len(b.verts)
    from kit_ships import patrol_boat
    patrol_boat(b, 2.8, 9, 3.4, n)
    b.verts[start:] = [(x, y + .8, z) for x, y, z in b.verts[start:]]


def ops_center(b, w, d, h, n):
    """Three floors with a glazed watch room, a radar dome and an antenna farm."""
    flat_block(b, w, d, h - 4)
    for z in (1.0, 4.0):
        b.windows(("y", d / 2, 1), -w / 2, w / 2, 8, z, 1.3, 1.4)
        b.windows(("y", -d / 2, -1), -w / 2, w / 2, 8, z, 1.3, 1.4)
    b.box("wall", -5, -4, h - 4, 5, 4, h - 3.2)
    b.box("glass", -4.9, -3.9, h - 3.2, 4.9, 3.9, h - 1.4)
    b.box("trim", -5.6, -4.6, h - 1.4, 5.6, 4.6, h - 1.1)
    b.tube("hull", w / 2 - 4, 0, h - 4, h - 2.8, 1.2, 1.2, 10)
    for z0, z1, r0, r1 in ((h - 2.8, h - 1.6, 1.8, 2.2), (h - 1.6, h - .4, 2.2, 1.7), (h - .4, h + .4, 1.7, .3)):
        b.tube("hull", w / 2 - 4, 0, z0, z1, r0, r1, 12)
    for x in (-w / 2 + 2, -w / 2 + 4, -w / 2 + 6):
        b.tube("metal", x, -3, h - 4, h + 3, .05, .02, 5)
    b.box("reddoor", -w / 2 - .03, d / 2 - 3, 3.0, w / 2 + .03, d / 2 + .04, 3.4)


def radar_mast(b, w, d, h, n):
    """A lattice tower with dishes and a turning bar."""
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        b.face("metal", (x * 2 - .1, y * 2, -.4), (x * 2 + .1, y * 2, -.4), (x * .6 + .06, y * .6, h - 3), (x * .6 - .06, y * .6, h - 3))
        b.face("metal", (x * 2, y * 2 - .1, -.4), (x * 2, y * 2 + .1, -.4), (x * .6, y * .6 + .06, h - 3), (x * .6, y * .6 - .06, h - 3))
    for k in range(7):
        r, z = 2 - 1.4 * k / 7, (h - 3) * k / 7
        for s in (1, -1):
            b.box("reddoor" if k % 2 else "hull", -r, s * r - .04, z, r, s * r + .04, z + .1)
            b.box("reddoor" if k % 2 else "hull", s * r - .04, -r, z, s * r + .04, r, z + .1)
    b.box("metal", -1.1, -1.1, h - 3, 1.1, 1.1, h - 2.85)
    b.box("hull", -2.2, -.2, h - 1.5, 2.2, .2, h - .8)
    b.tube("metal", 0, 0, h - 2.9, h - 1.4, .12, .12, 6)
    b.tube("reddoor", 0, 0, h - .8, h - .4, .14, .14, 6)
    b.box("block", 2.2, -2.6, -.3, 4.6, 1.2, 2.6)
