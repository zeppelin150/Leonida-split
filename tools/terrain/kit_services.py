"""Police, bus depot, warehouses and freight yards."""
import math

from kit_homes import across
from kit_town import flat_block


def police(b, w, d, h, n):
    """Concrete with a blue band, a glass entrance and radio mast, on one floor or two."""
    flat_block(b, w, d, h)
    band = h * .5 if h > 6.5 else h - 1.3
    b.box("mailblue", -w / 2 - .06, -d / 2 - .06, band - .4, w / 2 + .06, d / 2 + .06, band + .4)
    for z in (1.1, h * .5 + 1.0) if h > 6.5 else (1.1,):
        for sign in (1, -1):
            b.windows(("y", sign * d / 2, sign), -w / 2 + .5, w / 2 - .5, round(w / 3), z, 1.7, 1.3, skip=(round(w / 6),) if z < 2 and sign > 0 else ())
    b.box("glass", -2.6, d / 2, .1, 2.6, d / 2 + 1.8, 3.4)
    b.box("mailblue", -3.2, d / 2, 3.4, 3.2, d / 2 + 2.6, 3.9)
    b.box("hull", -5, d / 2 + .02, h - 1.1, 5, d / 2 + .2, h - .2)
    b.tube("metal", w / 2 - 3, -d / 2 + 3, h, h + 9, .16, .05, 6)
    for x in (-w / 4, w / 6):
        b.box("metal", x - 1, -2, h - .7, x + 1, 0, h + .7)


sheriff = police


def bus_depot(b, w, d, h, n):
    """Open bays for servicing buses beside an office."""
    wall, office = h * .8, w * .28
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, .08)
    b.box("wall", w / 2 - office, -d / 2, .08, w / 2, d / 2, h * .55, "flatroof")
    b.windows(("y", d / 2, 1), w / 2 - office + .4, w / 2 - .4, 4, 1, 1.6, 1.4)
    b.box("cladding", -w / 2, -d / 2, .08, w / 2 - office, -d / 2 + .3, wall)
    b.box("cladding", -w / 2, -d / 2, .08, -w / 2 + .3, d / 2, wall)
    b.gable("cladding", "cladding", -w / 2, -d / 2, w / 2 - office, d / 2, wall, h, "x", .5)
    for i in range(5):
        x = -w / 2 + .3 + (w - office - .6) * i / 4
        b.box("trim", x - .18, d / 2 - .4, 0, x + .18, d / 2 - .04, wall)
    b.box("sign", -w / 3, d / 2, wall - .2, w / 8, d / 2 + .2, wall + .8)


def warehouse(b, w, d, h, n):
    """Tilt-up concrete box with loading docks along the front."""
    flat_block(b, w, d, h, "block" if n % 2 else "wall2")
    docks = across(w - 13, 6.3, 1) + 1
    b.box("concrete", -w / 2 + 2, d / 2, -.3, w / 2 - 6, d / 2 + 1.2, 1.1)
    for i in range(docks):
        x = -w / 2 + 4 + i * (w - 13) / (docks - 1)
        b.pane(("y", d / 2, 1), x, 1.1, 3.0, 3.2, glass="shutterdoor")
        for s in (-1.8, 1.8):
            b.box("rubber", x + s - .15, d / 2 + 1.2, .5, x + s + .15, d / 2 + 1.35, 1.0)
    b.pane(("y", d / 2, 1), w / 2 - 2.4, .05, 1.0, 2.1, glass="door")
    b.box("sign", w / 2 - 9, d / 2, h - 2.4, w / 2 - 1.5, d / 2 + .15, h - 1)
    for i in range(3):
        b.tube("metal", -w / 3 + i * w / 3, 0, h - .7, h + .4, .5, .4, 8)
    b.windows(("x", w / 2, 1), -d / 2 + 1, d / 2 - 1, 5, h * .66, 2, .7)
    b.windows(("x", -w / 2, -1), -d / 2 + 1, d / 2 - 1, 5, h * .66, 2, .7)


def storage_units(b, w, d, h, n):
    """A long row of lock-ups with roller doors on both sides."""
    b.box("block", -w / 2, -d / 2, -.4, w / 2, d / 2, h - .3)
    b.gable("cladding", "block", -w / 2, -d / 2, w / 2, d / 2, h - .3, h + .4, "x", .35)
    count = round(w / 3.1)
    for sign in (1, -1):
        for i in range(count):
            x = -w / 2 + w / count * (i + .5)
            b.pane(("y", sign * d / 2, sign), x, 0, 2.4, 2.3, glass="cone" if n % 2 else "mailblue")


def fence(b, w, d, tall=2.2, gate=7.0):
    """Chain-link round a yard: posts, a top rail and thin wires, with a gap at the front."""
    runs = [((-w / 2, -d / 2), (w / 2, -d / 2)), ((-w / 2, -d / 2), (-w / 2, d / 2)), ((w / 2, -d / 2), (w / 2, d / 2)),
            ((-w / 2, d / 2), (-gate / 2, d / 2)), ((gate / 2, d / 2), (w / 2, d / 2))]
    for (x0, y0), (x1, y1) in runs:
        for z in (.25, .75, 1.25, 1.75, tall):
            b.box("metal", min(x0, x1) - .015, min(y0, y1) - .015, z - .015, max(x0, x1) + .015, max(y0, y1) + .015, z + .015)
        steps = max(1, round((abs(x1 - x0) + abs(y1 - y0)) / 3))
        for i in range(steps + 1):
            x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
            b.box("metal", x - .04, y - .04, -.4, x + .04, y + .04, tall + .1)


def box_container(b, x, y, z, along, paint, long=6.1):
    a, c = (long / 2, 1.22) if along else (1.22, long / 2)
    b.box(paint, x - a, y - c, z, x + a, y + c, z + 2.6)
    for i in range(1, 8):
        t = -1 + i / 4
        if along:
            b.box(paint, x + a * t - .06, y - c - .04, z + .1, x + a * t + .06, y + c + .04, z + 2.5)
        else:
            b.box(paint, x - a - .04, y + c * t - .06, z + .1, x + a + .04, y + c * t + .06, z + 2.5)


def container_yard(b, w, d, h, n):
    """Fenced slab stacked with shipping containers."""
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, .08)
    fence(b, w, d)
    paints = ("rust", "mailblue", "cone", "tactical", "hull", "sign", "awning")
    for row, y in enumerate((-d / 2 + 2, -d / 2 + 5, -d / 2 + 11)):
        for i in range(4):
            x = -w / 2 + 4.4 + i * 6.9
            for level in range((i * 3 + row * 5 + n) % 3 + (row < 2)):
                box_container(b, x, y, .08 + level * 2.62, True, paints[(i * 3 + row + level * 2 + n) % 7])
    b.box("wall", w / 2 - 6.5, d / 2 - 4.5, .08, w / 2 - 1, d / 2 - 1.5, 2.8, "flatroof")
    b.windows(("y", d / 2 - 1.5, 1), w / 2 - 6.3, w / 2 - 1.2, 2, 1, 1.2, 1)


def truck_yard(b, w, d, h, n):
    """Fenced asphalt with painted bays. The trucks are parked on it separately."""
    b.box("asphalt", -w / 2, -d / 2, -.5, w / 2, d / 2, .08)
    fence(b, w, d)
    for i in range(9):
        x = -w / 2 + 1.4 + i * 3.4
        b.box("hull", x - .06, -d / 2 + .6, .08, x + .06, -d / 2 + 8, .1)
    b.box("cladding", w / 2 - 6, d / 2 - 5, .08, w / 2 - 1, d / 2 - 1, 3, "flatroof")


def big_warehouse(b, w, d, h, n):
    """The same, twice the size, with a glazed office corner and a taller parapet."""
    warehouse(b, w, d, h, n)
    b.box("glass", w / 2 - 7, d / 2, .4, w / 2 - .5, d / 2 + .25, h * .7)
    for z in (h * .24, h * .48):
        b.box("trim", w / 2 - 7.1, d / 2, z, w / 2 - .4, d / 2 + .32, z + .3)
    for x in range(int((w - 6) / 8)):
        b.box("metal", -w / 2 + 5 + x * 8, -d / 4, h - .7, -w / 2 + 7.4 + x * 8, -d / 4 + 2, h + .7)


def fuel_farm(b, w, d, h, n):
    """Five storage tanks in a walled yard with pipework and a loading rack."""
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, .08)
    for x0, y0, x1, y1 in ((-w / 2 + 1.5, -d / 2 + 1.5, w / 2 - 1.5, -d / 2 + 1.8), (-w / 2 + 1.5, d / 2 - 10, w / 2 - 1.5, d / 2 - 9.7), (-w / 2 + 1.5, -d / 2 + 1.5, -w / 2 + 1.8, d / 2 - 9.7),
                           (w / 2 - 1.8, -d / 2 + 1.5, w / 2 - 1.5, d / 2 - 9.7)):
        b.box("concrete", x0, y0, 0, x1, y1, 1.2)
    fence(b, w, d)
    for i, (x, y, r, tall) in enumerate(((-w * .32, -d * .22, 5.4, h), (-w * .02, -d * .22, 5.4, h), (w * .27, -d * .25, 4.6, h * .8), (-w * .17, d * .02, 3.0, h * .6), (w * .13, d * .02, 3.0, h * .6))):
        b.tube("hull" if i % 3 else "trim", x, y, .08, tall - .7, r, sides=20)
        b.tube("trim", x, y, tall - .7, tall, r, r * .1, 20)
        b.tube("reddoor", x, y, tall * .45, tall * .52, r * 1.01, sides=20)
        for k in range(14):
            a = k * .11
            b.box("metal", x + math.cos(a) * (r + .3) - .35, y + math.sin(a) * (r + .3) - .35, tall * k / 14, x + math.cos(a) * (r + .3) + .35, y + math.sin(a) * (r + .3) + .35, tall * k / 14 + .1)
    for z, paint in ((.7, "cone"), (1.1, "metal"), (1.5, "leaf")):
        b.box(paint, -w * .4, d / 2 - 9, z, w * .4, d / 2 - 8.8, z + .18)
    b.box("cladding", -6, d / 2 - 8, 4.6, 6, d / 2 - 2, 4.9)
    for x in (-5.6, 5.6):
        for y in (d / 2 - 7.6, d / 2 - 2.4):
            b.box("metal", x - .12, y - .12, 0, x + .12, y + .12, 4.6)
    for x in (-2.5, 2.5):
        b.box("cone", x - .3, d / 2 - 5.6, .1, x + .3, d / 2 - 4.4, 1.9)


def strip_shops(b, w, d, h, n):
    """Four small storefronts under one covered walk."""
    from kit_town import storefront
    d -= 2.2
    flat_block(b, w, d, h)
    for i in range(4):
        x0, x1 = -w / 2 + w / 4 * i, -w / 2 + w / 4 * (i + 1)
        storefront(b, x0, x1, d / 2, h - .2, ("awning", "shutter", "sign", "wall2")[(i + n) % 4])
        b.box(("sign", "awning", "mailblue", "cone")[(i + n) % 4], x0 + .5, d / 2 + 2.1, 3.0, x1 - .5, d / 2 + 2.25, 3.8)
    b.box("trim", -w / 2, d / 2, 2.9, w / 2, d / 2 + 2.1, 3.05)
    b.box("concrete", -w / 2, d / 2, -.3, w / 2, d / 2 + 2.2, .12)
    for i in range(5):
        x = -w / 2 + .15 + (w - .3) * i / 4
        b.box("trim", x - .08, d / 2 + 1.95, .1, x + .08, d / 2 + 2.11, 2.9)
    for x in (-w / 4, w / 5):
        b.box("metal", x - .8, -d / 4, h - .7, x + .8, -d / 4 + 1.4, h + .5)


def raised_shop(b, w, d, h, n):
    """A bait shop, bar or laundry up on posts, with a wide deck and parking below."""
    from kit_livestock import stair, stilts
    from kit_town import storefront
    floor, front = 3.3, d / 2 - 3
    stilts(b, w, d, floor, 4, 3)
    b.box("deck", -w / 2, -d / 2, floor, w / 2, d / 2, floor + .25)
    start = len(b.verts)
    flat_block(b, w - .6, d - 3.4, h - floor)
    storefront(b, -w / 2 + .3, w / 2 - .3, d / 2 - 1.7, h - floor, ("awning", "sign", "shutter")[n % 3])
    b.verts[start:] = [(x, y - 1.3, max(z, 0) + floor + .25) for x, y, z in b.verts[start:]]
    b.railing(-w / 2 + .1, d / 2 - .1, w / 2 - 1.8, d / 2 - .1, floor + .25)
    stair(b, w / 2 - .9, d / 2, floor + .25, 1.4)
    b.box("wall2", -w / 2 + .6, -d / 2 + .6, 0, -w / 2 + 4, -d / 2 + 4, floor)


def farm_stand(b, w, d, h, n):
    """An open mango stall under a tin roof."""
    for x in (-w / 2 + .2, 0, w / 2 - .2):
        for y in (-d / 2 + .2, d / 2 - .2):
            b.box("wood", x - .09, y - .09, -.4, x + .09, y + .09, h - .9)
    b.gable("roof", "wood", -w / 2, -d / 2, w / 2, d / 2, h - .9, h, "x", .5)
    b.box("wood", -w / 2 + .5, d / 2 - 1.6, .4, w / 2 - .5, d / 2 - .5, .95)
    for i in range(6):
        b.box("cone" if i % 2 else "leaf2", -w / 2 + .8 + i * 1.25, d / 2 - 1.45, .95, -w / 2 + 1.7 + i * 1.25, d / 2 - .65, 1.2)
    b.box("wood", -w / 2 + .2, -d / 2 + .2, 0, w / 2 - .2, -d / 2 + .3, 2.2)
