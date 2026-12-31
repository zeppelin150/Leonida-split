"""Buildings the events happen in, with rooms you can walk into: the bank, the stash house, the
pickpockets' trailer and the raised flats that get raided. +Y is the front.

The bank's front wall and windows are separate meshes, so they can be shot to pieces.
"""
import math

from kit_letters import write
from kit_owned import conch_walls, glaze, sofa, table, wall
from kit_tapia import limb

CREAM, SALMON, SCORCH, BRICK, BRASS = (.80, .72, .52), (.66, .40, .30), (.16, .14, .12), (.46, .24, .16), (.62, .46, .16)
SHUT, MARBLE, OXBLOOD, PLASTIC, VAT = (.05, .24, .18), (.62, .60, .55), (.24, .06, .05), (.70, .74, .74), (.05, .18, .42)
PILLS = [(.85, .25, .50), (.20, .55, .80), (.90, .75, .20), (.45, .75, .35)]
WINDOWS = ((-8.0, -4.9), (-4.6, -1.5), (1.5, 4.6), (4.9, 8.0))
SILL, HEAD, CELL = .7, 4.2, .5
# where the cannon hits the front: across, up, reach
CRATERS = [(-6.8, 5.2, 1.5), (-3.2, 7.4, 1.7), (.4, 4.9, 1.6), (3.4, 6.6, 1.3), (6.4, 3.0, 1.9), (7.6, 8.6, 1.5), (-1.4, 2.4, 1.0), (-8.4, 1.6, 1.2), (2.2, 9.8, 1.2)]


# ---- the bank ----

def bank(b, w, d, h, n):
    """An old Little Cuba landmark with a bank put into it: banking hall, counter, vault and offices above."""
    back, front = -d / 2, d / 2
    b.box("concrete", -w / 2 - .4, back - .3, -.6, w / 2 + .4, front + 1.6, .12)
    for x0, x1 in ((-w / 2, -w / 2 + .35), (w / 2 - .35, w / 2)):
        b.box(CREAM, x0, back, .1, x1, front - .5, h - .6)
        b.box(SALMON, x0 - .04, back - .04, .1, x1 + .04, front - .5, 1.1)
    b.box(CREAM, -w / 2, back, .1, w / 2, back + .35, h - .6)
    b.windows(("x", -w / 2, -1), back + 1, front - 2, 4, 6.2, 1.1, 2.2, "shutter")
    b.windows(("x", w / 2, 1), back + 1, front - 2, 4, 6.2, 1.1, 2.2, "shutter")
    b.box(MARBLE, -w / 2 + .3, back + .3, .1, w / 2 - .3, front - .5, .2)
    b.box("wood", -w / 2 + .3, back + .3, 5.0, w / 2 - .3, front - .5, 5.3)
    b.box("flatroof", -w / 2, back, h - .8, w / 2, front - .5, h - .6)
    for x0, y0, x1, y1 in ((-w / 2, back, -w / 2 + .35, front - .5), (w / 2 - .35, back, w / 2, front - .5), (-w / 2, back, w / 2, back + .35)):
        b.box(CREAM, x0, y0, h - .6, x1, y1, h, "trim")
    banking_hall(b, w, back)
    from placed_meshes import FOR_ENGINE
    if not FOR_ENGINE["on"]:
        bank_front(b, w, d, h, 0)
        for x0, x1 in WINDOWS:
            b.box("glass", x0, front - .3, SILL, x1, front - .24, HEAD)


def banking_hall(b, w, back):
    for x in (-5.4, 5.4):
        for y in (back + 8, back + 14):
            b.tube(MARBLE, x, y, .2, 5.0, .34, .3, 10)
            b.box(BRASS, x - .44, y - .44, 4.6, x + .44, y + .44, 5.0)
    counter = back + 6
    b.box("wood", -7, counter - .4, .2, 5, counter + .4, 1.25, MARBLE)
    for k in range(9):
        x = -6.8 + k * 1.45
        b.box(BRASS, x - .03, counter - .03, 1.25, x + .03, counter + .03, 2.4)
    b.box("glass", -6.9, counter - .02, 1.3, 4.9, counter + .02, 2.3)
    wall(b, OXBLOOD, -w / 2 + .3, w / 2 - .3, back + 3.4, back + 3.7, .2, 5.0, ((-6, -4.6, .2, 2.6), (2.2, 5.0, .2, 3.2)))
    vault = 3.6
    b.tube("metal", vault, back + 3.2, .2, .3, 1.7, 1.7, 14)
    limb(b, "metal", (vault + 2.1, back + 3.1, 1.75), (vault + 2.1, back + 3.7, 1.75), 1.35, 1.35, 16)
    limb(b, BRASS, (vault + 2.1, back + 3.72, 1.75), (vault + 2.1, back + 3.85, 1.75), .5, .5, 8)
    for k in range(4):
        b.box("metal", vault - 3 + k * 1.5, back + .4, .2, vault - 1.8 + k * 1.5, back + 1.0, 2.2)
        b.box((.20, .42, .22), vault - 2.9 + k * 1.5, back + .5, 2.2, vault - 2.0 + k * 1.5, back + .9, 2.45)
    for x, y in ((-6.6, back + 12), (6.6, back + 11), (6.6, back + 15)):
        table(b, x, y, .2, 1.8, .9)
        b.box("rubber", x - .3, y - .1, .96, x + .2, y, 1.35)
    b.box("glow", -5, back + 9, 4.9, -2, back + 9.3, 5.0)
    b.box("glow", 2, back + 9, 4.9, 5, back + 9.3, 5.0)


def hole_in(x, z):
    """Which openings a square of the front falls in: street windows, the door, or the shuttered windows upstairs."""
    if SILL < z < HEAD and any(a < x < c for a, c in WINDOWS) or abs(x) < 1.15 and z < 3.4:
        return True
    return 6.0 < z < 8.7 and any(abs(x - k * 3.4) < .75 for k in range(-2, 3))


def damage_at(x, z):
    """How badly a square is hit: over 1 is gone, over 0 is scorched."""
    return max((1.75 - math.dist((x, z), (cx, cz)) / r for cx, cz, r in CRATERS), default=0)


def paint_at(z, hit):
    if hit > .3:
        return SCORCH if hit > .62 else BRICK
    return SALMON if z < .7 or 4.3 < z < 4.8 else CREAM


def front_wall(b, w, h, y0, y1, n):
    for i in range(int(w / CELL)):
        for k in range(int((h - .1) / CELL) + 1):
            x, z = -w / 2 + (i + .5) * CELL, .1 + (k + .5) * CELL
            hit = damage_at(x, z) if n else 0
            if hole_in(x, z) or z > h or hit > .95:
                continue
            b.box(paint_at(z, hit), x - CELL / 2, y0, z - CELL / 2, x + CELL / 2, y1 - (.16 if hit > .3 else 0), z + CELL / 2)


def bank_front(b, w, d, h, n):
    """The street wall. The second look has been through the shooting."""
    y1 = d / 2
    front_wall(b, w, h, y1 - .5, y1, n)
    shutters(b, y1, n)
    balcony(b, y1, 1.2 if n else 8.6)
    if n:
        limb(b, "concrete", (1.6, y1 + .7, 5.8), (4.4, y1 + 1.5, 1.2), .3, .22, 4)
    for x0, x1 in WINDOWS:
        b.box(BRASS, x0 - .05, y1 - .34, SILL - .1, x1 + .05, y1 - .2, SILL)
        if not n:
            b.box(BRASS, (x0 + x1) / 2 - .04, y1 - .34, SILL, (x0 + x1) / 2 + .04, y1 - .2, HEAD)
    write(b, BRASS, "BA CO  UAR IA" if n else "BANCO GUARDIA", .72, lambda u, v: (-u, y1 + .06, 5.25 + v))
    if not n:
        write(b, SALMON, "CASA GUARDIA", .42, lambda u, v: (-u, y1 + .06, 9.9 + v))


def shutters(b, y, n):
    """Shuttered windows upstairs. Three of them lose a leaf and their glass in the shooting."""
    for k in range(-2, 3):
        x = k * 3.4
        broken = n and k in (-1, 1, 2)
        b.box("glass" if not broken else "rubber", x - .7, y - .4, 6.05, x + .7, y - .3, 8.6)
        for s in (-1,) if broken else (1, -1):
            lo, hi = sorted((x + s * .75, x + s * 1.35))
            b.box(SHUT, lo, y, 6.05, hi, y + .07, 8.6)


def balcony(b, y, end):
    b.box("concrete", -8.6, y, 5.78, end, y + 1.3, 5.95)
    for k in range(int((end + 8.6) / .32)):
        x = -8.55 + k * .32
        b.box("rubber", x - .02, y + 1.22, 5.95, x + .02, y + 1.26, 6.95)
    b.box("rubber", -8.6, y + 1.2, 6.95, end, y + 1.28, 7.02)


def bank_pane(b, w, d, h, n):
    """One street window: a sheet of glass with gold lettering."""
    b.box("glass", -1.52, -.03, 0, 1.52, .03, HEAD - SILL)


def bank_door(b, w, d, h, n):
    b.box("glass", -1.1, -.03, 0, 1.1, .03, 3.2)
    b.box(BRASS, -.05, -.06, 0, .05, .06, 3.2)
    for s in (1, -1):
        b.box(BRASS, s * .25 - .03, .03, .9, s * .25 + .03, .12, 1.6)


def shards(b, w, d, h, n):
    """Glass on the pavement."""
    for k in range(46):
        a, r = k * 2.4, (k / 46) ** .6 * 1.7
        x, y, s = math.cos(a) * r, math.sin(a) * r * .8, .05 + (k * 7 % 5) * .03
        b.face("glass" if k % 3 else "hull", (x - s, y, .02), (x + s, y + s * .3, .02), (x + s * .2, y + s, .02 + s * .3))


# ---- the stash house ----

def stash_house(b, w, d, h, n):
    """From the street an old Conch house that wants paint. Inside, the ground floor is one long lab."""
    floor, up, top, front = .6, 3.7, 6.6, d / 2 - 2.6
    b.box("dirty", -w / 2, -d / 2, -.5, w / 2, front, floor - .1)
    b.box("deck", -w / 2, -d / 2, floor - .1, w / 2, front, floor)
    first = len(b.paints)
    conch_walls(b, w, d, floor, up, top, front)
    b.paints[first:] = ["dirty" if p == "wall" else p for p in b.paints[first:]]
    b.box("deck", -w / 2, -d / 2, up - .12, w / 2, front, up + .02)
    b.gable("rust", "dirty", -w / 2, -d / 2, w / 2, front, top, h, "y", .5)
    b.porch(-w / 2, w / 2, front, d / 2, floor, up - .1, 5)
    b.lean("rust", -w / 2 - .3, w / 2 + .3, front, d / 2 + .3, up + .5, up)
    for i in range(3):
        b.box("wood", -.8, d / 2 + i * .32, -.3, .8, d / 2 + (i + 1) * .32, floor - (i + 1) * .16)
    boarded(b, w, d, front)
    lab(b, w, d, floor, front)


def boarded(b, w, d, front):
    """Planks and plastic over the windows."""
    for x0, x1 in ((-4.6, -2.6), (2.6, 4.6)):
        for k in range(4):
            b.box("wood", x0 - .1, front - .32, 1.3 + k * .4, x1 + .1, front - .26, 1.6 + k * .4)
    for s in (1, -1):
        x = s * (w / 2 - .28)
        for y in (-4.6, .4):
            b.box(PLASTIC, x - .02, y - .2, 1.1, x + .02, y + 2.4, 3.0)


def lab(b, w, d, z, front):
    back = -d / 2 + .3
    wall(b, "dirty", -w / 2 + .3, w / 2 - .3, 2.2, 2.32, z, 3.58, ((-1.0, 1.0, z, 2.9),))
    for k in range(7):          # a strip curtain in the doorway
        b.box(PLASTIC, -.98 + k * .29, 2.25, z + .1, -.74 + k * .29, 2.27, 2.9)
    sofa(b, -4.2, 4.4, z, 2.2, -1)
    table(b, 3.6, 4.0, z, 1.8, 1.0)
    for k in range(6):
        b.box((.30, .46, .28), 3.0 + k * .24, 3.8, z + .76, 3.18 + k * .24, 3.95, z + .84 + k % 3 * .06)
    benches(b, w, back, z)
    vats(b, w, back, z)
    press(b, .2, back + 5.0, z)
    for x, y in ((-3, back + 3), (3, back + 3), (0, back + 6.6), (0, 4.2)):
        b.box("glow", x - .8, y - .08, 3.42, x + .8, y + .08, 3.5)
    limb(b, "metal", (-w / 2 + .6, back + .8, 3.2), (w / 2 - .6, back + .8, 3.2), .18, .18, 8)
    b.box("metal", w / 2 - 1.5, back + .1, 2.6, w / 2 - .7, back + 1.0, 3.4)


def benches(b, w, back, z):
    """Steel benches along the left wall with glassware, burners and trays."""
    b.box("metal", -w / 2 + .4, back + .5, z + .8, -w / 2 + 1.3, back + 8, z + .86)
    for k in range(4):
        b.box("metal", -w / 2 + .5, back + .7 + k * 2.3, z, -w / 2 + .6, back + .8 + k * 2.3, z + .8)
    for k in range(11):
        x, y = -w / 2 + .75 + k % 2 * .25, back + 1 + k * .62
        kind = k % 4
        b.tube("glass", x, y, z + .86, z + 1.05 + kind * .07, .11, .05 if kind % 2 else .11, 8)
        if kind == 1:
            b.tube("glass", x, y, z + 1.12, z + 1.4, .03, .03, 6)
        elif kind == 2:
            b.box("mailblue", x - .1, y - .1, z + .86, x + .1, y + .1, z + .93)
    for k in range(3):
        limb(b, "glass", (-w / 2 + .8, back + 1.6 + k * 2, z + 1.4), (-w / 2 + .8, back + 2.6 + k * 2, z + 1.2), .02, .02, 5)


def vats(b, w, back, z):
    """Blue drums, a steel reaction vat on legs and sacks along the right wall."""
    for k in range(6):
        b.tube(VAT, w / 2 - .8 - k // 3 * .7, back + 1.2 + k % 3 * .72, z, z + .9, .3, .3, 10)
    b.tube("metal", w / 2 - 1.2, back + 5.2, z + .5, z + 1.7, .65, .65, 12)
    b.tube("metal", w / 2 - 1.2, back + 5.2, z + 1.7, z + 2.0, .65, .12, 12)
    b.tube("rubber", w / 2 - 1.2, back + 5.2, z + 2.0, 3.2, .05, .05, 6)
    for k in range(5):
        b.box("sack", w / 2 - 1.6 + k % 2 * .7, back + 7.2 + k // 2 * .5, z + k // 2 * .22, w / 2 - 1.0 + k % 2 * .7, back + 7.6 + k // 2 * .5, z + .24 + k // 2 * .22)


def press(b, x, y, z):
    """The pill press in the middle of the room, and trays of what comes out of it."""
    b.box("metal", x - .4, y - .4, z, x + .4, y + .4, z + 1.0)
    b.tube("metal", x, y, z + 1.0, z + 1.5, .32, .32, 12)
    b.tube("yellowfish", x, y, z + 1.5, z + 1.9, .08, .3, 8)
    limb(b, "reddoor", (x + .42, y, z + .7), (x + .5, y, z + .7), .3, .3, 12)
    table(b, x, y - 1.9, z, 2.6, 1.0)
    for k in range(4):
        tx = x - 1.1 + k * .56
        b.box("metal", tx, y - 2.3, z + .77, tx + .5, y - 1.5, z + .8)
        for i in range(20):
            px, py = tx + .06 + i % 4 * .11, y - 2.24 + i // 4 * .15
            b.box(PILLS[k], px, py, z + .8, px + .06, py + .06, z + .83)


# ---- the pickpockets' trailer ----

def hideout(b, w, d, h, n):
    """A single-wide with the door open, a table for the day's wallets and a television."""
    half, floor, top = w / 2 - .7, .75, h - .75
    b.box("skirt", -half + .05, -d / 2 + .1, -.6, half - .05, d / 2 - .1, floor - .08)
    b.box("deck", -half, -d / 2, floor - .08, half, d / 2, floor)
    for x, gaps in ((-half, ((-4.4, -3.2, 1.6, 2.5), (2.0, 3.2, 1.6, 2.5))), (half - .12, ((-.5, .5, floor, 2.8), (-4.4, -3.2, 1.6, 2.5), (3.0, 4.2, 1.6, 2.5)))):
        wall(b, "wall", x, x + .12, -d / 2, d / 2, floor, top, gaps)
        for y0, y1, low, high in gaps:
            if low > floor:
                glaze(b, "x", x + .06, y0, y1, low, high)
    for y in (-d / 2, d / 2 - .12):
        b.box("wall", -half, y, floor, half, y + .12, top)
    b.gable("roof", "wall", -half, -d / 2, half, d / 2, top, top + .45, "y", .18)
    b.box("deck", half, -1.2, -.3, half + 1.2, 1.2, floor - .02)
    for i in range(3):
        b.box("deck", half + 1.2 + i * .3, -.7, -.3, half + 1.5 + i * .3, .7, floor - .2 - i * .2)
    b.face("tarp", (half, -2.6, top - .1), (half, 2.6, top - .1), (half + 2.4, 2.6, top - .5), (half + 2.4, -2.6, top - .5))
    table(b, -.5, -.2, floor, 1.3, .9)
    b.box("awning", -half + .2, 1.4, floor, -half + 1.0, 3.4, floor + .42)
    b.box("awning", -half + .14, 1.4, floor + .42, -half + .36, 3.4, floor + .85)
    b.box("rubber", half - .5, 4.6, floor + .5, half - .4, 5.7, floor + 1.2)
    b.box("party2", half - .52, 4.68, floor + .56, half - .5, 5.62, floor + 1.14)
    b.box("wood", half - .7, 4.5, floor, half - .15, 5.8, floor + .5)
    b.box("hull", -half + .2, -6.4, floor, half - .3, -5.0, floor + .5)
    b.box("glow", -.12, -.4, top - .12, .12, .3, top - .04)
    for k in range(5):
        b.box(((.2, .3, .4), (.5, .3, .2), (.3, .3, .3))[k % 3], -half + .25, -4.2 + k * .5, floor, -half + .7, -3.85 + k * .5, floor + .4 + k % 2 * .2)


# ---- the flats that get raided ----

def raid_flats(b, w, d, h, n):
    """Raised flats like the others, with stairs at both ends and one real flat in the middle of the first floor."""
    from kit_livestock import stair, stilts
    floor, front = 3.4, d / 2 - 1.7
    tall, z = (h - floor - 2) / 2, floor + .3
    stilts(b, w, d, floor, 7, 3)
    b.box("concrete", -w / 2, -d / 2, floor, w / 2, d / 2, z)
    for x0, x1 in ((-w / 2, -6.0), (6.0, w / 2)):
        b.box("wall", x0, -d / 2, z, x1, front, z + tall)
    b.box("wall", -w / 2, -d / 2, z + tall - .12, w / 2, front, h - 2)
    flat(b, d, z, z + tall - .12, front)
    b.hip("cladding", -w / 2, -d / 2, w / 2, d / 2, h - 2, h, .7)
    for f in (0, 1):
        gallery(b, w, d, z + f * tall, front, f)
    for i in range(7):
        x = -w / 2 + .12 + (w - .24) * i / 6
        b.box("trim", x - .1, d / 2 - .24, z, x + .1, d / 2 - .04, h - 2)
    for s in (1, -1):
        stair(b, s * (w / 2 - 1), d / 2, z, 1.5)


def gallery(b, w, d, z, front, f):
    b.box("concrete", -w / 2, front, z - .2, w / 2, d / 2, z)
    b.railing(-w / 2 + (0 if f else 1.9), d / 2 - .08, w / 2 - (0 if f else 1.9), d / 2 - .08, z)
    for i in range(6):
        x = -w / 2 + w / 6 * (i + .5)
        if f == 0 and i in (2, 3):
            continue
        b.pane(("y", front, 1), x - 1.3, z, .95, 2.05, glass="door")
        b.pane(("y", front, 1), x + .7, z + .9, 1.6, 1.2, "shutter")
    b.windows(("y", -d / 2, -1), -w / 2, w / 2, 12, z + .9, 1.1, 1.2)


def flat(b, d, z, top, front):
    """Two rooms with a doorway onto the gallery, tables, mattresses and what they were guarding."""
    wall(b, "wall", -6.0, 6.0, front - .16, front, z, top, ((-.55, .55, z, z + 2.15), (-4.6, -2.4, z + .9, z + 2.2), (2.4, 4.6, z + .9, z + 2.2)))
    wall(b, "wall", -6.0, 6.0, -d / 2, -d / 2 + .16, z, top, ((-3.6, -2.2, z + .9, z + 2.1), (2.2, 3.6, z + .9, z + 2.1)))
    for u0, u1 in ((-4.6, -2.4), (2.4, 4.6)):
        glaze(b, "y", front - .08, u0, u1, z + .9, z + 2.2)
    wall(b, "wall", 1.9, 2.0, -d / 2 + .16, front - .16, z, top, ((-1.6, -.4, z, z + 2.2),))
    b.box("dirty", -6.0, -d / 2, z, 6.0, front - .16, z + .02)
    sofa(b, -4.4, -.4, z, 2.4, -1)
    table(b, -2.2, 1.6, z, 1.7, 1.0)
    for k in range(9):
        b.box((.86, .86, .80), -2.8 + k % 3 * .4, 1.3 + k // 3 * .28, z + .76, -2.5 + k % 3 * .4, 1.5 + k // 3 * .28, z + .86 + k % 2 * .08)
    b.box("rubber", -5.8, 1.0, z + .6, -5.7, 2.4, z + 1.4)
    b.box("wood", -5.9, .8, z, -5.4, 2.6, z + .55)
    for x, y in ((3.6, -3.4), (5.0, 2.0)):
        b.box("hull", x - .8, y - 1.0, z, x + .8, y + 1.0, z + .28)
    b.box("sack", 4.6, -4.6, z, 5.7, -3.9, z + .7)
    for x in (-3, 4):
        b.box("glow", x - .5, -.1, top - .12, x + .5, .1, top - .04)


def flat_door(b, w, d, h, n):
    """A cheap door, hinged at the origin, closed along +X. Used for the flat, the stash house and the trailer."""
    b.box(("door", (.30, .36, .30), "wood")[n % 3], 0, -.03, .02, 1.08, .03, 2.12)
    b.tube(BRASS, .98, 0, 1.0, 1.06, .07, .07, 6)

