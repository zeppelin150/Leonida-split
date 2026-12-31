"""Everyday buildings of Islas del Sol: arcaded shops, clapboard houses, villas, offshore banks and beach shacks.

Pastel walls, white trim and lime-washed roofs, the way the Bahamas build. look picks the colours and
the shape. +Y is the front.
"""
import math

PASTELS = [(.84, .46, .46), (.88, .64, .30), (.36, .68, .64), (.90, .80, .46), (.50, .62, .84), (.90, .86, .76), (.86, .50, .30), (.54, .74, .46), (.78, .46, .64), (.44, .72, .80)]
WHITE, STONE, PINK, GOLD, PALE = (.88, .88, .85), (.66, .62, .52), (.82, .40, .42), (.66, .48, .14), (.80, .78, .70)
INK = (.05, .11, .20)          # signs on pale walls
ROOFS = [(.84, .83, .78), (.50, .22, .13), (.84, .83, .78), (.20, .38, .31), (.44, .46, .47)]
SHUTTERS = [(.08, .28, .27), (.88, .88, .85), (.10, .18, .42), (.52, .12, .10), (.14, .34, .16)]


def wall_of(n):
    return PASTELS[n % len(PASTELS)]


def roof_of(n):
    return ROOFS[(n * 3 + n // 5) % len(ROOFS)]


def shutter_of(n):
    return SHUTTERS[(n * 2 + 1) % len(SHUTTERS)]


def slab(b, paint, wall, u0, u1, z0, z1, deep, back=0.0):
    """A flat panel standing off a wall given as (axis, position, outward sign)."""
    axis, spot, sign = wall
    lo, hi = sorted((spot + sign * back, spot + sign * deep))
    b.box(paint, *((u0, lo, z0, u1, hi, z1) if axis == "y" else (lo, u0, z0, hi, u1, z1)))


def propped(b, wall, at, low, wide, tall, paint):
    """A window under a louvred shutter hinged at the top and propped open."""
    axis, spot, sign = wall
    slab(b, WHITE, wall, at - wide / 2 - .09, at + wide / 2 + .09, low - .09, low + tall + .1, .05)
    slab(b, "glass", wall, at - wide / 2, at + wide / 2, low, low + tall, .07)

    def spot3(u, out, z):
        return (u, spot + sign * out, z) if axis == "y" else (spot + sign * out, u, z)
    a, c, high = at - wide / 2 - .05, at + wide / 2 + .05, low + tall + .08
    b.face(paint, spot3(a, .08, high), spot3(c, .08, high), spot3(c, .08 + tall * .52, low + tall * .28), spot3(a, .08 + tall * .52, low + tall * .28))


def side_windows(b, w, y0, y1, count, low, paint, tall=1.4):
    for sign in (1, -1):
        for i in range(count):
            propped(b, ("x", sign * w / 2, sign), y0 + (y1 - y0) * (i + .5) / count, low, .95, tall, paint)


def corners(b, w, y0, y1, z0, z1):
    """White boards up the corners."""
    for x in (-w / 2, w / 2):
        for y in (y0, y1):
            b.box(WHITE, x - .1, y - .1, z0, x + .1, y + .1, z1)


# ---- shops ----

def arcade_arch(b, paint, x0, x1, y, z0, z1, deep=.35):
    """One arched opening: the wall above it and its two halves."""
    mid, r = (x0 + x1) / 2, (x1 - x0) / 2
    spring = z1 - r - .25
    pts = [(mid - r * math.cos(math.pi * k / 8), spring + r * math.sin(math.pi * k / 8)) for k in range(9)]
    for (ax, az), (cx, cz) in zip(pts, pts[1:]):
        for v in (y, y - deep):
            b.face(paint, (ax, v, az), (cx, v, cz), (cx, v, z1), (ax, v, z1))
        b.face(WHITE, (ax, y, az), (cx, y, cz), (cx, y - deep, cz), (ax, y - deep, az))


def arcade(b, paint, x0, x1, y, high, bays, arched):
    """Columns along the pavement holding up the floor above."""
    step = (x1 - x0) / bays
    for i in range(bays + 1):
        x = x0 + step * i
        b.box(paint if arched else WHITE, x - .2, y - .4, 0, x + .2, y - .01, high - .02)
    if arched:
        for i in range(bays):
            arcade_arch(b, paint, x0 + step * i + .2, x0 + step * (i + 1) - .2, y, 0, high, .4)
    else:
        b.box(WHITE, x0 - .2, y - .36, high - .35, x1 + .2, y - .04, high)


def shop_glass(b, x0, x1, y, n):
    """A shop window either side of a door, and a painted board above."""
    mid, wide = (x0 + x1) / 2, (x1 - x0) / 2 - 1.1
    wall = ("y", y, 1)
    for s in (1, -1):
        slab(b, WHITE, wall, mid + s * (wide / 2 + .75) - wide / 2 - .1, mid + s * (wide / 2 + .75) + wide / 2 + .1, .4, 2.75, .05)
        slab(b, "glass", wall, mid + s * (wide / 2 + .75) - wide / 2, mid + s * (wide / 2 + .75) + wide / 2, .5, 2.65, .08)
    slab(b, shutter_of(n), wall, mid - .5, mid + .5, .1, 2.4, .09)
    slab(b, wall_of(n + 3), wall, x0 + .5, x1 - .5, 2.95, 3.5, .1)


def upper(b, x0, x1, y0, y1, z0, z1, n, veranda):
    """The floor over an arcade: either a deep veranda or a flush wall of shuttered windows."""
    wall, count = ("y", y1 - (2.0 if veranda else 0), 1), max(2, round((x1 - x0) / 2.6))
    b.box(wall_of(n), x0, y0, z0, x1, wall[1], z1)
    for i in range(count):
        propped(b, wall, x0 + (x1 - x0) * (i + .5) / count, z0 + .7, 1.05, 1.6, shutter_of(n))
    if veranda:
        b.box("deck", x0, wall[1], z0 - .16, x1, y1, z0)
        b.railing(x0 + .08, y1 - .1, x1 - .08, y1 - .1, z0)
        for i in range(count + 1):
            x = x0 + .1 + (x1 - x0 - .2) * i / count
            b.box(WHITE, x - .07, y1 - .17, z0, x + .07, y1 - .03, z1)


def curved_gable(b, paint, x0, x1, y, z, rise):
    """A shaped parapet, stepped and rounded like the old trading houses."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    pts = [(-1, 0), (-1, .25), (-.7, .3), (-.55, .62), (-.3, .9), (0, 1), (.3, .9), (.55, .62), (.7, .3), (1, .25), (1, 0)]
    for v in (y, y - .3):
        b.face(paint, *[(mid + px * half, v, z + pz * rise) for px, pz in pts])
    for (ax, az), (cx, cz) in zip(pts, pts[1:]):
        b.face(WHITE, (mid + ax * half, y + .04, z + az * rise), (mid + cx * half, y + .04, z + cz * rise), (mid + cx * half, y - .34, z + cz * rise), (mid + ax * half, y - .34, z + az * rise))


def island_unit(b, x0, x1, back, front, h, n):
    """One shop: arcade below, rooms above, and one of three tops."""
    floor, wall, style = 3.9, h - 1.9, n % 3
    b.box("concrete", x0, back, -.5, x1, front, .1)
    b.box(wall_of(n), x0, back, 0, x1, front - 2.4, floor)
    shop_glass(b, x0, x1, front - 2.4, n)
    arcade(b, wall_of(n), x0, x1, front, floor, max(2, round((x1 - x0) / 3.2)), style != 1)
    upper(b, x0, x1, back, front, floor, wall, n, style == 1)
    if style == 2:
        b.box("flatroof", x0 + .1, back + .1, wall, x1 - .1, front - .1, wall + .12)
        for y0, y1 in ((front - .3, front), (back, back + .3)):
            b.box(wall_of(n), x0, y0, wall, x1, y1, wall + .7, WHITE)
        curved_gable(b, wall_of(n), x0 + (x1 - x0) * .2, x1 - (x1 - x0) * .2, front, wall + .7, 1.3)
    else:
        b.hip(roof_of(n), x0, back, x1, front, wall, h, .45)


def island_shop(b, w, d, h, n):
    island_unit(b, -w / 2, w / 2, -d / 2, d / 2, h, n)
    side_windows(b, w, -d / 2, d / 2 - 2.4, 2, 1.0, shutter_of(n))
    side_windows(b, w, -d / 2, d / 2 - 2.4, 3, 4.5, shutter_of(n))


def island_row(b, w, d, h, n):
    """Three shops shoulder to shoulder, no two the same."""
    cuts = [-w / 2, -w / 2 + w * (.30 + n % 3 * .03), w / 2 - w * .32, w / 2]
    for i, (x0, x1) in enumerate(zip(cuts, cuts[1:])):
        island_unit(b, x0, x1, -d / 2, d / 2, h - (i * 7 + n) % 3 * .5, n * 3 + i * 4 + 1)
    side_windows(b, w, -d / 2, d / 2 - 2.4, 3, 4.5, shutter_of(n))


# ---- homes ----

def clapboards(b, w, y0, y1, z0, z1):
    """Thin shadow lines down the sides so that a wall reads as boards."""
    for z in range(int(z0 * 2) + 1, int(z1 * 2)):
        for s in (1, -1):
            b.face(PALE, (s * (w / 2 + .012), y0, z / 2), (s * (w / 2 + .012), y1, z / 2), (s * (w / 2 + .012), y1, z / 2 + .035), (s * (w / 2 + .012), y0, z / 2 + .035))


def fretwork(b, x0, x1, y, z):
    """Gingerbread under the porch eave."""
    count = max(4, round((x1 - x0) / .55))
    step = (x1 - x0) / count
    for i in range(count):
        x = x0 + step * i
        b.face(WHITE, (x + .04, y, z), (x + step - .04, y, z), (x + step / 2, y, z - .28))


def island_house(b, w, d, h, n):
    """A raised clapboard house with a deep porch, a hip or gable roof and shutters propped open."""
    floor, wall, front = .7, h - 2.3, d / 2 - 2.2
    b.box(STONE, -w / 2, -d / 2, -.8, w / 2, d / 2 - .04, floor - .15)
    b.box(wall_of(n), -w / 2, -d / 2, floor - .1, w / 2, front, wall)
    clapboards(b, w, -d / 2, front, floor, wall)
    corners(b, w, -d / 2, front, floor, wall)
    b.porch(-w / 2, w / 2, front, d / 2, floor, wall, 4 + n % 2)
    fretwork(b, -w / 2 + .2, w / 2 - .2, d / 2 - .1, wall)
    b.steps(0, d / 2, floor)
    if n % 3 == 0:
        b.gable(roof_of(n), wall_of(n), -w / 2, -d / 2, w / 2, d / 2, wall, h, "y")
    else:
        b.hip(roof_of(n), -w / 2, -d / 2, w / 2, d / 2, wall, h, .5)
    b.pane(("y", front, 1), 0, floor, .95, 2.05, glass=wall_of(n + 6))
    for x in (-w * .3, w * .3):
        propped(b, ("y", front, 1), x, floor + .7, 1.1, 1.35, shutter_of(n))
    side_windows(b, w, -d / 2, front, 3, floor + .7, shutter_of(n), 1.3)


def island_cottage(b, w, d, h, n):
    """Two rooms, a steep gable and a door in the brightest paint going."""
    floor, wall = .5, h - 2.0
    b.box(STONE, -w / 2, -d / 2, -.7, w / 2, d / 2 - .04, floor - .15)
    b.box(wall_of(n), -w / 2, -d / 2, floor - .1, w / 2, d / 2 - 1.4, wall)
    clapboards(b, w, -d / 2, d / 2 - 1.4, floor, wall)
    corners(b, w, -d / 2, d / 2 - 1.4, floor, wall)
    b.gable(roof_of(n + 1), wall_of(n), -w / 2, -d / 2, w / 2, d / 2 - 1.4, wall, h, "x" if n % 2 else "y", .35)
    b.box("deck", -w / 2, d / 2 - 1.4, floor - .15, w / 2, d / 2, floor)
    b.lean(roof_of(n + 1), -w / 2, w / 2, d / 2 - 1.4, d / 2 + .2, wall, wall - .55)
    for x in (-w / 2 + .1, w / 2 - .1):
        b.box(WHITE, x - .06, d / 2 - .16, floor, x + .06, d / 2 - .04, wall - .5)
    b.pane(("y", d / 2 - 1.4, 1), -w * .12, floor, .9, 2.0, glass=wall_of(n + 4))
    propped(b, ("y", d / 2 - 1.4, 1), w * .27, floor + .7, .9, 1.2, shutter_of(n))
    side_windows(b, w, -d / 2, d / 2 - 1.4, 2, floor + .7, shutter_of(n), 1.2)


def island_villa(b, w, d, h, n):
    """Two floors behind a white colonnade, with a pool terrace at the back."""
    back, front, wall = -d / 2 + 9, d / 2 - 2.6, h - 2.2
    b.box(STONE, -w / 2, -d / 2, -3.0, w / 2, d / 2, .3)
    b.box(wall_of(n), -w / 2, back, .3, w / 2, front, wall)
    corners(b, w, back, front, .3, wall)
    b.hip(roof_of(n * 2), -w / 2, back, w / 2, d / 2, wall, h, .6)
    for i in range(6):
        b.tube(WHITE, -w / 2 + .3 + (w - .6) * i / 5, d / 2 - .4, .3, wall, .2, .17, 8)
    b.box("deck", -w / 2, front, 3.5, w / 2, d / 2 - .2, 3.7)
    b.railing(-w / 2, d / 2 - .3, w / 2, d / 2 - .3, 3.7)
    for i in range(5):
        x = -w / 2 + w * (i + .5) / 5
        propped(b, ("y", front, 1), x, 4.3, 1.2, 1.8, shutter_of(n))
        if i != 2:
            propped(b, ("y", front, 1), x, 1.1, 1.2, 1.7, shutter_of(n))
        slab(b, "glass", ("y", back, -1), x - 1.3, x + 1.3, .4, 2.8, .08)
        slab(b, "glass", ("y", back, -1), x - .9, x + .9, 4.2, 6.0, .08)
    slab(b, wall_of(n + 5), ("y", front, 1), -.8, .8, .3, 2.7, .1)
    villa_pool(b, w, d)


def villa_pool(b, w, d):
    y0, y1 = -d / 2 + 1.6, -d / 2 + 6.2
    b.box(WHITE, -w * .32, y0, .3, w * .32, y1, .42)
    b.box("pool", -w * .32 + .4, y0 + .4, .3, w * .32 - .4, y1 - .4, .44)
    b.railing(-w / 2 + .2, -d / 2 + .2, w / 2 - .2, -d / 2 + .2, .3)
    for x in (-w * .42, w * .42):
        b.box(WHITE, x - .35, y0 + .6, .55, x + .35, y0 + 2.5, .7)


# ---- money ----

def bank_block(b, w, d, h, n):
    bank_tower(b, w, d, h, n + 1)


def bank_tower(b, w, d, h, n):
    """An offshore bank: stone foot, glass between pale fins, and a brass name nobody can place."""
    from kit_letters import write
    name = ("BANCO DEL SOL", "TAPIA TRUST", "CORAL FIDELITY", "MERIDIAN BANK")[n % 4]
    floors = max(3, round((h - 6) / 3.4))
    tall = (h - 6) / floors
    b.box(STONE, -w / 2, -d / 2, -.6, w / 2, d / 2, 5.2)
    for x0, y0, x1, y1 in ((-w * .46, -d * .46, w * .46, d * .46),):
        b.box("glass", x0, y0, 5.2, x1, y1, h - 1.0, "flatroof")
    for f in range(floors):
        z = 5.2 + f * tall
        b.box(WHITE, -w * .475, -d * .475, z, w * .475, d * .475, z + .5)
    for i in range(9):
        x, y = -w * .47 + w * .94 * i / 8, -d * .47 + d * .94 * i / 8
        for s in (1, -1):
            b.box(wall_of(n + 5), x - .14, s * d * .48 - .16, 5.2, x + .14, s * d * .48 + .16, h - .4)
            b.box(wall_of(n + 5), s * w * .48 - .16, y - .14, 5.2, s * w * .48 + .16, y + .14, h - .4)
    b.box("metal", -w * .2, -d * .2, h - 1.0, w * .2, d * .1, h + 1.4)
    for x in (-w * .32, -w * .1, w * .1, w * .32):
        b.box("glass", x - w * .09, d / 2, .5, x + w * .09, d / 2 + .06, 3.6)
    write(b, INK, name, .75, lambda u, v: (-u, d / 2 + .12, 4.15 + v))


# ---- shacks ----

def tin_roof(b, w, d, low, high, paint):
    """A sheet roof falling toward the back, with ribs."""
    for lift in (0, .06):
        b.face(paint, (-w / 2 - .3, d / 2 + .5, high + lift), (w / 2 + .3, d / 2 + .5, high + lift), (w / 2 + .3, -d / 2 - .3, low + lift), (-w / 2 - .3, -d / 2 - .3, low + lift))
    for i in range(int(w / .8) + 1):
        x = -w / 2 + i * .8
        b.face(WHITE, (x, d / 2 + .5, high + .07), (x + .07, d / 2 + .5, high + .07), (x + .07, -d / 2 - .3, low + .07), (x, -d / 2 - .3, low + .07))


def fry_shack(b, w, d, h, n):
    """A fish fry shack: counter hatch, hand-painted board, a deck with stools, louder paint than its neighbour's."""
    from kit_letters import write
    name = ("TIA LOLA", "CONCH KING", "EL PULPO", "GOLDIE S", "BIG FISH", "LA OLA", "SKY JUICE", "DE ROSA")[n % 8]
    back, front = -d / 2, d / 2 - 2.8
    b.box("deck", -w / 2, back, -.4, w / 2, d / 2, .35)
    b.box(wall_of(n), -w / 2, back, .35, w / 2, front, h - 1.3)
    b.box(wall_of(n + 4), -w / 2 - .02, back - .02, .35, w / 2 + .02, front + .02, 1.25)
    slab(b, "rubber", ("y", front, 1), -w * .36, w * .20, 1.35, 2.6, .05)
    slab(b, WHITE, ("y", front, 1), -w * .38, w * .22, 1.2, 1.34, .6)
    slab(b, shutter_of(n), ("y", front, 1), w * .30, w * .44, .35, 2.4, .07)
    b.face(wall_of(n + 7), (-w * .38, front + .05, 2.65), (w * .22, front + .05, 2.65), (w * .22, front + 1.3, 3.0), (-w * .38, front + 1.3, 3.0))
    tin_roof(b, w, d - 2.6, h - 1.2, h - .5, roof_of(n + 2))
    b.box(wall_of(n + 2), -w * .4, front + .3, h - .55, w * .4, front + .42, h + .45)
    write(b, INK, name, .55, lambda u, v: (-u, front + .44, h - .05 + v))
    for i in range(4):
        b.tube("wood", -w * .32 + i * w * .16, front + 1.1, .35, 1.05, .17, .17, 7)
    b.railing(-w / 2 + .1, d / 2 - .1, -w * .1, d / 2 - .1, .35)


def conch_stand(b, w, d, h, n):
    """Posts, palm thatch, a cutting table and the day's shells underfoot."""
    for x in (-w / 2 + .2, w / 2 - .2):
        for y in (-d / 2 + .2, d / 2 - .2):
            b.tube("wood", x, y, -.4, h - .9, .07, sides=5)
    b.hip("thatch", -w / 2, -d / 2, w / 2, d / 2, h - .9, h, .4)
    b.box(wall_of(n), -w / 2 + .1, d / 2 - .7, 0, w / 2 - .1, d / 2 - .1, 1.0, WHITE)
    b.box(wall_of(n + 3), -w * .4, d / 2 - .05, h - 1.0, w * .4, d / 2, h - .55)
    for k in range(9):
        a = k * 2.4
        x, y, r = math.cos(a) * (.9 + k * .1), d / 2 + .5 + math.sin(a) * .5, .13 + k % 3 * .03
        b.tube(PINK if k % 2 else PALE, x, y, -.02, r * 1.6, r, .02, 5)


def cabana(b, w, d, h, n):
    """A striped beach tent with a day bed."""
    for x in (-w / 2, w / 2):
        for y in (-d / 2, d / 2):
            b.box(WHITE, x - .05, y - .05, -.4, x + .05, y + .05, h - .7)
    b.hip(wall_of(n * 3 + 2), -w / 2, -d / 2, w / 2, d / 2, h - .7, h, .15)
    for k in range(6):
        y = -d / 2 + d * k / 6
        b.face(WHITE if k % 2 else wall_of(n * 3 + 2), (-w / 2, y, .1), (-w / 2, y + d / 6, .1), (-w / 2, y + d / 6, h - .8), (-w / 2, y, h - .8))
        x = -w / 2 + w * k / 6
        b.face(WHITE if k % 2 else wall_of(n * 3 + 2), (x, -d / 2, .1), (x + w / 6, -d / 2, .1), (x + w / 6, -d / 2, h - .8), (x, -d / 2, h - .8))
    b.box(WHITE, -w * .36, -d * .34, .1, w * .36, d * .3, .5)


def bungalow(b, w, d, h, n):
    """A thatched villa on stilts over the lagoon, with a deck, steps into the water and a plunge pool."""
    floor, back, front = 1.6, -d / 2 + 2.6, d / 2 - 1.0
    b.box("deck", -w / 2, -d / 2, floor - .2, w / 2, d / 2, floor)
    for x in (-w / 2 + .4, 0, w / 2 - .4):
        for y in (-d / 2 + .4, 0, d / 2 - .4):
            b.tube("wood", x, y, -5.5, floor - .2, .16, sides=6)
    b.box(PASTELS[5], -w * .38, back, floor, w * .38, front, floor + 2.7)
    b.hip("thatch", -w * .38, back, w * .38, front, floor + 2.6, h, 1.0)
    slab(b, "glass", ("y", back, -1), -w * .32, w * .32, floor + .1, floor + 2.4, .06)
    for s in (1, -1):
        slab(b, "glass", ("x", s * w * .38, s), -d * .12, d * .2, floor + .8, floor + 2.2, .06)
    slab(b, wall_of(n * 2 + 2), ("y", front, 1), -.6, .6, floor, floor + 2.2, .07)
    b.box("pool", -w * .44, -d / 2 + .3, floor, -w * .1, -d / 2 + 2.1, floor + .04)
    for k in range(6):
        b.box("wood", w * .22, -d / 2 - .3 - k * .28, floor - .3 - k * .36, w * .36, -d / 2 - k * .28, floor - .2 - k * .36)
