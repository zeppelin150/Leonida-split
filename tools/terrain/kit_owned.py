"""Places the player can buy, with rooms to walk into: a warehouse, the grow room under it and two homes.

Walls are thin boxes with real gaps for doors, because these are the only buildings here you can enter.
"""
import math

from kit_letters import write

LEAF, SILVER, PIPE = (.10, .34, .06), (.70, .72, .74), (.62, .60, .55)
SHAFT = (-9.0, -6.0)          # the goods lift, in both the warehouse and the room below


def wall(b, paint, x0, x1, y0, y1, z0, z1, gaps=()):
    """A wall along its longer side, with gaps given as (start, end, bottom, top)."""
    flat = x1 - x0 >= y1 - y0

    def part(u0, u1, low, high):
        if u1 - u0 > .01 and high - low > .01:
            b.box(paint, *((u0, y0, low, u1, y1, high) if flat else (x0, u0, low, x1, u1, high)))
    at, end = (x0, x1) if flat else (y0, y1)
    for u0, u1, low, high in sorted(gaps):
        part(at, u0, z0, z1)
        part(u0, u1, z0, low)
        part(u0, u1, high, z1)
        at = u1
    part(at, end, z0, z1)


def shell(b, w, d, z0, z1, gaps, paint="wall", thick=.25):
    """Four walls. gaps maps front, back, left, right to openings."""
    wall(b, paint, -w / 2, w / 2, d / 2 - thick, d / 2, z0, z1, gaps.get("front", ()))
    wall(b, paint, -w / 2, w / 2, -d / 2, -d / 2 + thick, z0, z1, gaps.get("back", ()))
    wall(b, paint, -w / 2, -w / 2 + thick, -d / 2, d / 2, z0, z1, gaps.get("left", ()))
    wall(b, paint, w / 2 - thick, w / 2, -d / 2, d / 2, z0, z1, gaps.get("right", ()))


def glaze(b, side, spot, u0, u1, low, high):
    """Glass and a frame in a gap."""
    for a, c in ((u0, u0 + .08), ((u0 + u1) / 2 - .04, (u0 + u1) / 2 + .04), (u1 - .08, u1)):
        b.box("trim", *((a, spot - .06, low, c, spot + .06, high) if side == "y" else (spot - .06, a, low, spot + .06, c, high)))
    b.box("glass", *((u0, spot - .02, low, u1, spot + .02, high) if side == "y" else (spot - .02, u0, low, spot + .02, u1, high)))


def lift(b, z0, z1):
    """A caged goods lift."""
    x, y = SHAFT
    b.box("metal", x - 1.6, y - 1.6, z0, x + 1.6, y + 1.6, z0 + .1)
    for dx in (-1.6, 1.6):
        for dy in (-1.6, 1.6):
            b.box("yellowfish", x + dx - .08, y + dy - .08, z0, x + dx + .08, y + dy + .08, z1)
    for k in range(9):
        z = z0 + .3 + k * .28
        b.box("metal", x - 1.6, y - 1.62, z, x + 1.6, y - 1.58, z + .04)
        b.box("metal", x - 1.62, y - 1.6, z, x - 1.58, y + 1.6, z + .04)
    b.box("cone", x - 1.6, y - 1.6, z1 - .3, x + 1.6, y + 1.6, z1 - .1)


def owned_warehouse(b, w, d, h, n):
    """A plain brick store with its roller door up, racking inside and a lift in the back corner."""
    b.box("concrete", -w / 2 - .3, -d / 2 - .3, -.5, w / 2 + .3, d / 2 + .3, .1)
    shell(b, w, d, .1, h - .8, {"front": ((-8.5, -3.5, .1, 4.4), (5.0, 6.2, .1, 2.5), (8, 11, 1.4, 2.8))}, "wall2", .3)
    glaze(b, "y", d / 2 - .15, 8, 11, 1.4, 2.8)
    b.box("cladding", -w / 2, -d / 2, h - .8, w / 2, d / 2, h - .55, "flatroof")
    for x0, y0, x1, y1 in ((-w / 2, d / 2 - .3, w / 2, d / 2), (-w / 2, -d / 2, w / 2, -d / 2 + .3), (-w / 2, -d / 2, -w / 2 + .3, d / 2), (w / 2 - .3, -d / 2, w / 2, d / 2)):
        b.box("wall2", x0, y0, h - .55, x1, y1, h, "trim")
    b.box("shutterdoor", -8.6, d / 2 - .7, 4.3, -3.4, d / 2 - .3, 4.9)
    b.box("mailblue", -2.6, d / 2, 4.6, 4.6, d / 2 + .12, 5.8)
    write(b, "hull", "DRY STORAGE", .72, lambda u, v: (1 - u, d / 2 + .14, 5.2 + v))
    for i in range(6):
        x = -w / 2 + 2 + i * (w - 4) / 5
        b.box("metal", x - .1, -d / 2 + .3, h - 1.3, x + .1, d / 2 - .3, h - .8)
    for x in (-6, 2, 9):
        for y in (-4, 4):
            b.box("glow", x - .9, y - .12, h - 1.55, x + .9, y + .12, h - 1.45)
    racking(b, w, d)
    office(b, w, d)
    lift(b, .1, 3.4)


def racking(b, w, d):
    """Two aisles of shelving full of boxes."""
    for row, x in enumerate((-1.6, 3.2)):
        for z in (.1, 1.7, 3.3):
            b.box("metal", x - .55, -d / 2 + 2, z + .12, x + .55, 3.4, z + .2)
            for k in range(7):
                y = -d / 2 + 2.3 + k * 1.55
                if (k * 5 + row * 3 + int(z)) % 4:
                    b.box(("sack", "wood", "tarp")[(k + row) % 3], x - .45, y, z + .2, x + .45, y + 1.1, z + 1.0 + (k % 3) * .15)
        for y in (-d / 2 + 2, -3, 3.3):
            for dx in (-.52, .52):
                b.box("cone", x + dx - .04, y - .04, .1, x + dx + .04, y + .04, 4.6)
    for k in range(3):
        b.box("wood", -7.5 + k * 1.5, 1.2, .1, -6.4 + k * 1.5, 2.3, .25)
        b.box("sack", -7.4 + k * 1.5, 1.3, .25, -6.5 + k * 1.5, 2.2, 1.0 + k * .2)


def office(b, w, d):
    """A corner office with a desk and a deck workbench."""
    x0, y0 = 6.4, 2.2
    wall(b, "wall", x0, w / 2, y0, y0 + .12, .1, 2.9, ((7.4, 8.4, .1, 2.2), (9.2, 11.6, 1.1, 2.2)))
    wall(b, "wall", x0, x0 + .12, y0 + .12, d / 2 - 2.6, .1, 2.9)
    b.box("trim", x0, y0, 2.9, w / 2 - .3, d / 2 - .3, 3.0)
    b.box("wood", 9.6, 3.2, .1, 12.2, 4.1, .9)
    b.box("rubber", 10.2, 3.5, .9, 11.0, 3.6, 1.45)
    b.box("party2", 10.25, 3.61, .95, 10.95, 3.63, 1.4)
    b.box("rubber", 10.4, 4.6, .1, 11.0, 5.2, .6)
    b.box("rubber", 10.4, 5.1, .6, 11.0, 5.2, 1.2)


def grow_room(b, w, d, h, n):
    """The business under the warehouse: rows of plants under lamps, drying lines and a packing table."""
    b.box("concrete", -w / 2 - .4, -d / 2 - .4, -.4, w / 2 + .4, d / 2 + .4, 0)
    shell(b, w + .6, d + .6, 0, h, {}, SILVER, .3)
    b.box("concrete", -w / 2 - .3, -d / 2 - .3, h, w / 2 + .3, d / 2 + .3, h + .4)
    for i in range(4):
        plant_row(b, -3.6 + i * 3.9, -d / 2 + 1.4, d / 2 - 1.6, h, i)
    for x in (-w / 2 + .5, w / 2 - .5):
        b.tube(PIPE, x, 0, h - .75, h - .35, .3, sides=8)
        b.box(SILVER, x - .3, -d / 2 + .4, h - .8, x + .3, d / 2 - .4, h - .3)
    drying(b, -w / 2 + 1.0, 1.0, d / 2 - .6)
    b.box(SILVER, -9.6, -1.6, 0, -6.6, -.5, .92)
    for k in range(6):
        b.box((LEAF, "sack", "hull")[k % 3], -9.4 + k * .46, -1.4, .92, -9.1 + k * .46, -.8, 1.05 + k % 2 * .1)
    b.box("metal", -7.3, -1.3, .92, -6.9, -.9, 1.2)
    for k in range(3):
        b.tube("tarp", w / 2 - 1.1, -d / 2 + 1.4 + k * 1.7, 0, 1.6, .65, sides=10)
    lift(b, 0, h)


def plant_row(b, x, y0, y1, h, row):
    b.box("rubber", x - .65, y0, .45, x + .65, y1, .72)
    for y in (y0 + .2, (y0 + y1) / 2, y1 - .3):
        b.box("metal", x - .6, y, 0, x + .6, y + .1, .45)
    b.box(("growpink", "glow")[row % 2], x - .32, y0 + .3, h - 1.05, x + .32, y1 - .3, h - .97)
    b.box("metal", x - .4, y0 + .3, h - .97, x + .4, y1 - .3, h - .85)
    count = int((y1 - y0) / .85)
    for k in range(count):
        for dx in (-.32, .32):
            plant(b, x + dx, y0 + .45 + k * .85, .72, .75 + (row * 3 + k) % 4 * .13, k + row)


def plant(b, x, y, z, tall, n):
    """Seven-fingered leaves in tiers up a stem."""
    b.box(LEAF, x - .015, y - .015, z, x + .015, y + .015, z + tall)
    for tier in range(4):
        reach, up = .34 - tier * .06, z + tall * (.25 + tier * .22)
        for k in range(5):
            a = k * math.tau / 5 + tier * .6 + n
            c, s = math.cos(a), math.sin(a)
            b.face("leaf2" if (k + tier) % 2 else LEAF, (x, y, up), (x + c * reach * .5 - s * .06, y + s * reach * .5 + c * .06, up + .08), (x + c * reach, y + s * reach, up - .02), (x + c * reach * .5 + s * .06, y + s * reach * .5 - c * .06, up + .08))


def drying(b, x, y0, y1):
    for z in (2.1, 2.7):
        b.box("wood", x - .03, y0, z, x + .03, y1, z + .05)
        for k in range(int((y1 - y0) / .3)):
            y = y0 + .15 + k * .3
            b.face("leaf4", (x - .1, y, z), (x + .1, y, z), (x + .03, y + .03, z - .5), (x - .03, y - .03, z - .5))


def ramp(b, x0, x1, y0, y1, z0, z1, treads=True):
    """A stair you can walk up: a slope with thin treads drawn on it."""
    b.face("wood", (x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1))
    count = max(2, int((z1 - z0) / .19)) if treads else 0
    for i in range(count):
        t = i / count
        y, z = y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
        b.box("trim", x0, min(y, y + (y1 - y0) / count * .3), z, x1, max(y, y + (y1 - y0) / count * .3), z + .025)


def table(b, x, y, z, w=1.6, d=.9):
    b.box("wood", x - w / 2, y - d / 2, z + .7, x + w / 2, y + d / 2, z + .76)
    for dx in (-w / 2 + .08, w / 2 - .08):
        for dy in (-d / 2 + .08, d / 2 - .08):
            b.box("wood", x + dx - .04, y + dy - .04, z, x + dx + .04, y + dy + .04, z + .7)


def sofa(b, x, y, z, wide, back):
    """Seat for three; back is +1 or -1 along Y."""
    b.box("awning", x - wide / 2, y - .45, z, x + wide / 2, y + .45, z + .42)
    lo, hi = sorted((y + back * .28, y + back * .5))
    b.box("awning", x - wide / 2, lo, z + .42, x + wide / 2, hi, z + .85)


def bed_and_lamp(b, x, y, z):
    b.box("wood", x - .95, y - 1.1, z, x + .95, y + 1.1, z + .3)
    b.box("hull", x - .9, y - 1.05, z + .3, x + .9, y + 1.0, z + .55)
    b.box("shutter", x - .92, y - 1.07, z + .5, x + .92, y + .2, z + .58)
    b.box("wood", x - 1.0, y + 1.05, z, x + 1.0, y + 1.15, z + 1.1)
    b.box("glow", x + 1.2, y + .8, z + .55, x + 1.4, y + 1.0, z + .85)


def kitchen(b, x0, x1, y, z):
    b.box("hull", x0, y, z, x1, y + .62, z + .88, "concrete")
    b.box("wood", x0, y, z + 1.45, x1 - 1.6, y + .35, z + 2.1)
    b.box("metal", x1 - .8, y, z, x1, y + .7, z + 1.85)


def workbench(b, x, y, z):
    """Where the deck gets worked on."""
    b.box("wood", x - 1.0, y - .35, z + .8, x + 1.0, y + .35, z + .88)
    for dx in (-.9, .9):
        b.box("metal", x + dx - .05, y - .3, z, x + dx + .05, y + .3, z + .8)
    b.box("rubber", x - .45, y - .25, z + .88, x + .15, y - .2, z + 1.32)
    b.box("party2", x - .42, y - .19, z + .92, x + .12, y - .18, z + 1.28)
    b.box("tactical", x + .35, y - .2, z + .88, x + .8, y + .2, z + 1.0)


def conch_walls(b, w, d, floor, up, top, front):
    """Two storeys of walls with windows, the front door and the door to the balcony."""
    mid, deep = (front - d / 2) / 2, front + d / 2
    sides = ((-3, -1, 1.3, 2.8), (2, 4, 1.3, 2.8))
    glass = {"front": ((-4.6, -2.6, 1.3, 2.8), (2.6, 4.6, 1.3, 2.8)), "back": ((-3, -1, 1.3, 2.8),), "left": sides, "right": sides}
    for z0, z1, lift, door in ((floor, up, 0, (-.6, .6, floor, 2.8)), (up, top, 3.1, (-.6, .6, up + .02, up + 2.2))):
        gaps = {k: tuple((a, c, low + lift, high + lift) for a, c, low, high in v) for k, v in glass.items()}
        gaps["front"] += (door,)
        shifted_shell(b, w, deep, mid, z0, z1, gaps)
        for u0, u1 in ((-4.6, -2.6), (2.6, 4.6)):
            glaze(b, "y", front - .12, u0, u1, 1.3 + lift, 2.8 + lift)
        glaze(b, "y", -d / 2 + .12, -3, -1, 1.3 + lift, 2.8 + lift)
        for x in (-w / 2 + .12, w / 2 - .12):
            for u0, u1, *_ in sides:
                glaze(b, "x", x, mid + u0, mid + u1, 1.3 + lift, 2.8 + lift)


def home_conch(b, w, d, h, n):
    """A restored two-storey conch house: porches front and back, furnished on both floors."""
    floor, up, top, front = .6, 3.7, 6.6, d / 2 - 2.6
    b.box("trim", -w / 2, -d / 2, -.5, w / 2, front, floor - .1)
    b.box("deck", -w / 2, -d / 2, floor - .1, w / 2, front, floor)
    conch_walls(b, w, d, floor, up, top, front)
    sx = w / 2 - 1.6
    for x0, y0, x1, y1 in ((-w / 2, -d / 2, sx - .1, front), (sx - .1, -d / 2, w / 2, -4.6), (sx - .1, .9, w / 2, front)):
        b.box("deck", x0, y0, up - .12, x1, y1, up + .02)
    ramp(b, sx, w / 2 - .3, .9, -4.6, floor, up)
    b.railing(sx - .15, -4.6, sx - .15, .9, up)
    b.gable("roof", "wall", -w / 2, -d / 2, w / 2, front, top, h, "y", .5)
    b.box("trim", -w / 2, -d / 2, top - .02, w / 2, front, top + .06)
    b.porch(-w / 2, w / 2, front, d / 2, floor, up - .1, 6)
    b.porch(-w / 2, w / 2, front, d / 2, up, top - .1, 6, False)
    b.railing(-w / 2 + .1, d / 2 - .12, w / 2 - .1, d / 2 - .12, up)
    b.lean("roof", -w / 2 - .3, w / 2 + .3, front, d / 2 + .3, top + .5, top)
    ramp(b, -.8, .8, d / 2 + 1.3, d / 2, 0, floor)
    sofa(b, -2.6, front - 1.6, floor, 2.4, 1)
    table(b, -2.6, front - 3.2, floor, 1.2, .6)
    table(b, 1.4, front - 6.6, floor)
    kitchen(b, -w / 2 + .3, -w / 2 + 4.6, -d / 2 + .3, floor)
    workbench(b, 1.6, -d / 2 + 1.0, floor)
    bed_and_lamp(b, -2.4, front - 2.6, up + .02)
    for z in (up - .22, top - .1):
        b.box("glow", -1.6, -1.2, z - .06, -1.2, -.8, z)


def shifted_shell(b, w, deep, mid, z0, z1, gaps):
    start = len(b.verts)
    shell(b, w, deep, z0, z1, gaps)
    b.verts[start:] = [(x, y + mid, z) for x, y, z in b.verts[start:]]


def home_modern(b, w, d, h, n):
    """White boxes, a glass front, a pool deck and a stair up to the roof terrace."""
    floor, top, front = .3, 3.7, d / 2 - 5
    mid, deep = (front - d / 2) / 2, front + d / 2
    b.box("concrete", -w / 2, -d / 2, -.5, w / 2, d / 2, floor)
    gaps = {"front": ((-.9, .9, floor, 2.9), (-8.8, -1.6, floor + .1, 3.2), (1.6, 5.4, floor + .1, 3.2)), "back": ((-7, -3, 1.4, 2.9),), "left": ((-3, 2, 1.2, 2.9),), "right": ((-3, 1, 1.2, 2.9),)}
    start = len(b.paints)
    shifted_shell(b, w, deep, mid, floor, top, gaps)
    b.paints[start:] = ["hull" if p == "wall" else p for p in b.paints[start:]]
    glaze(b, "y", front - .12, -8.8, -1.6, floor + .1, 3.2)
    glaze(b, "y", front - .12, 1.6, 5.4, floor + .1, 3.2)
    glaze(b, "x", -w / 2 + .12, mid - 3, mid + 2, 1.2, 2.9)
    glaze(b, "x", w / 2 - .12, mid - 3, mid + 1, 1.2, 2.9)
    b.box("hull", -w / 2 - .6, -d / 2 - .4, top, w / 2 + .6, front + 1.6, top + .35, "deck")
    b.box("hull", -w / 2 + 1, -d / 2 + .5, top + .35, -w / 2 + 8, -d / 2 + 6, h, "flatroof")
    b.windows(("y", -d / 2 + 6, 1), -w / 2 + 1, -w / 2 + 8, 2, top + 1.0, 2.4, 1.7)
    for x0, y0, x1, y1 in ((-w / 2 - .5, front + 1.5, w / 2 + .5, front + 1.5), (w / 2 + .5, -d / 2 + 5, w / 2 + .5, front + 1.5), (-w / 2 - .5, -d / 2 + 6, -w / 2 - .5, front + 1.5)):
        b.railing(x0, y0, x1, y1, top + .35)
    ramp(b, w / 2 + .1, w / 2 + 1.4, front - .5, -d / 2 + .8, floor - .3, top + .35)
    b.box("deck", -w / 2, front, floor, w / 2, d / 2, floor + .06)
    b.box("pool", -w / 2 + 2, front + 1.4, floor + .06, -w / 2 + 11, d / 2 - .8, floor + .1)
    ramp(b, 3.2, 6.0, d / 2 + 1.4, d / 2, -.1, floor + .06)
    sofa(b, -5.4, front - 2.0, floor, 3.2, 1)
    table(b, -5.4, front - 4.0, floor, 1.4, .7)
    table(b, 3.4, front - 3.0, floor, 2.2, 1.0)
    kitchen(b, .5, 6.5, -d / 2 + .3, floor)
    workbench(b, -8.0, -d / 2 + 1.2, floor)
    bed_and_lamp(b, w / 2 - 2.0, mid - 1.2, floor)
    for x in (-5.4, 3.4):
        b.box("glow", x - .5, mid - .1, top - .1, x + .5, mid + .1, top - .02)

