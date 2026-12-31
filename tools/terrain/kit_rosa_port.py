"""Isla Rosa's cargo port and works: cranes with a stair to the top, factories, a power station, the breakers' beach.

+Y is the front. The quay crane faces the water: its front legs stand on the quay's edge and the boom reaches out over the ship.
"""
import math
import random

from kit_letters import write
from kit_owned import wall
from kit_tapia import limb

PAINTS = [(.70, .47, .06), (.12, .28, .44), (.46, .17, .10)]          # crane yellow, faded blue, red lead
BOXES = [(.46, .13, .09), (.10, .26, .40), (.62, .36, .08), (.18, .32, .20), (.50, .48, .44), (.30, .12, .08), (.12, .36, .38), (.60, .56, .50)]
RUSTY, SOOTY, BRICK, SHEET = (.32, .15, .08), (.13, .12, .115), (.44, .22, .15), (.52, .55, .55)
CEMENT, DUST, HOLE, STEEL = (.52, .50, .46), (.60, .57, .52), (.05, .05, .055), (.36, .37, .38)
NAMES = ["TEXTILES ROSA", "ENVASES", "PLASTICOS", "CALZADO", "UNIFORMES", "REPUESTOS"]


# ---- the quay ----

def climb(b, x, y, top, paint):
    """A stair tower: flights of ten steps back and forth, wide enough to fight on."""
    flights = math.ceil(top / 2.4)
    rise = top / flights / 12
    for k in range(flights):
        flight(b, x, y, k * rise * 12, rise, 1 if k % 2 == 0 else -1, paint)
    for dx in (-1.1, 1.1):
        for dy in (-2.8, 2.8):
            b.box(paint, x + dx - .07, y + dy - .07, 0, x + dx + .07, y + dy + .07, top + 1.1)


def flight(b, x, y, z, rise, s, paint):
    """Ten steps one way or the other, the landing at the top and its rails."""
    left, right = (x - 1.0, x - .05) if s > 0 else (x + .05, x + 1.0)
    for i in range(12):
        u = s * (-1.8 + i * .3)
        lo, hi = sorted((y + u, y + u + s * .32))
        b.box(STEEL, left, lo, z + (i + 1) * rise - .05, right, hi, z + (i + 1) * rise)
    near, far, up, edge = *sorted((y + s * 1.8, y + s * 2.8)), z + 12 * rise, x - s * 1.05
    b.box(STEEL, x - 1.05, near, up - .06, x + 1.05, far, up)
    for low in (.5, 1.0):
        end = y + s * 2.8
        b.box(paint, x - 1.05, end - .03, up + low - .04, x + 1.05, end + .03, up + low)
        limb(b, paint, (edge, y - s * 1.8, z + low + .1), (edge, y + s * 1.8, up + low), .03, .03, 4)


def quay_crane(b, w, d, h, n):
    """A ship-to-shore gantry. Legs at y -18 and -2, boom from the back of the yard to 26 m over the water."""
    paint, half, deck = PAINTS[n % len(PAINTS)], w / 2 - .8, 25.0
    legs(b, half, deck, paint)
    boom(b, d, deck, paint)
    mast(b, d, deck, min(h - .5, 43.0), paint)
    b.box(SHEET, -3.2, -16.5, deck + 1.8, 3.2, -9.5, deck + 5.0, "flatroof")
    b.box(SHEET, -1.1, 6.2, deck - 2.6, 1.1, 8.6, deck - .1)          # the driver's cab
    b.box("glass", -1.0, 8.58, deck - 2.4, 1.0, 8.66, deck - .8)
    for x in (-1.0, 1.0):
        for y in (12.4, 14.6):
            b.box(SOOTY, x - .03, y - .03, 12.0, x + .03, y + .03, deck)
    b.box((.72, .50, .06), -3.05, 12.2, 11.6, 3.05, 14.8, 12.0)
    crate(b, 0, 13.5, 9.0, True, BOXES[n % len(BOXES)])
    climb(b, half - 2.4, -21.3, deck, paint)
    b.box(STEEL, 1.6, -d / 2 + .4, deck - .02, half, -18.4, deck + .06)


def legs(b, half, deck, paint):
    for x in (-half, half):
        for y in (-18.0, -2.0):
            b.box(paint, x - .55, y - .55, 1.5, x + .55, y + .55, deck)
            b.box(SOOTY, x - .7, y - 2.2, .1, x + .7, y + 2.2, 1.5)
        b.box(paint, x - .4, -18, 11.5, x + .4, -2, 12.7)
        b.box(paint, x - .45, -18, deck - 1.2, x + .45, -2, deck)
        limb(b, paint, (x, -17.5, 2), (x, -2.5, 11.6), .28, .28, 6)
    for y in (-18.0, -2.0):
        b.box(paint, -half, y - .45, deck - 1.3, half, y + .45, deck)
        b.box(paint, -half, y - .3, 12, half, y + .3, 12.8)


def boom(b, d, deck, paint):
    """Two girders with a walkway beside each."""
    for x in (-2.0, 2.0):
        b.box(paint, x - .3, -d / 2, deck, x + .3, d / 2, deck + 1.7)
        side = 1 if x > 0 else -1
        lo, hi = sorted((x + side * .3, x + side * 1.3))
        b.box(STEEL, lo, -d / 2, deck, hi, d / 2 - 2, deck + .08)
        for low in (.55, 1.05):
            b.box(paint, x + side * 1.3 - .03, -d / 2, deck + low, x + side * 1.3 + .03, d / 2 - 2, deck + low + .05)
    for k in range(14):
        y = -d / 2 + 1 + k * (d - 2) / 13
        b.box(paint, -2, y - .12, deck + .2, 2, y + .12, deck + .5)


def mast(b, d, deck, top, paint):
    """The mast and the stays that hold the boom up."""
    for x in (-2.0, 2.0):
        limb(b, paint, (x, -2, deck + 1.6), (x * .5, -4, top), .35, .25, 6)
        limb(b, paint, (x, -17, deck + 1.6), (x * .5, -4, top), .28, .22, 6)
        for reach in (9.0, d / 2 - 2):
            limb(b, STEEL, (x * .5, -4, top), (x, reach, deck + 1.7), .09, .09, 4)
    b.box(paint, -1.4, -4.6, top - .5, 1.4, -3.4, top)


def crate(b, x, y, z, along, paint, long=6.06):
    """A shipping container: six sides and a few dark lines for the ribs."""
    a, c = (long / 2, 1.22) if along else (1.22, long / 2)
    b.box(paint, x - a, y - c, z, x + a, y + c, z + 2.59)
    dark = tuple(v * .62 for v in paint)
    for i in range(1, 7):
        t = -1 + i / 3.5
        for s in (1, -1):
            if along:
                u = x + a * t
                b.face(dark, (u + .05 * s, y + s * (c + .01), z + .15), (u - .05 * s, y + s * (c + .01), z + .15), (u - .05 * s, y + s * (c + .01), z + 2.45), (u + .05 * s, y + s * (c + .01), z + 2.45))
            else:
                u = y + c * t
                b.face(dark, (x + s * (a + .01), u - .05 * s, z + .15), (x + s * (a + .01), u + .05 * s, z + .15), (x + s * (a + .01), u + .05 * s, z + 2.45), (x + s * (a + .01), u - .05 * s, z + 2.45))


def open_crate(b, x, y, z, paint, long=6.06):
    """One with its doors open at the +X end: somewhere to hide."""
    a, inside = long / 2, tuple(v * .5 for v in paint)
    b.box(inside, x - a, y - 1.22, z, x + a, y + 1.22, z + .12)
    b.box(paint, x - a, y - 1.22, z + 2.5, x + a, y + 1.22, z + 2.59)
    b.box(paint, x - a, y - 1.22, z, x - a + .06, y + 1.22, z + 2.5)
    for s in (1, -1):
        lo, hi = sorted((y + s * 1.22, y + s * 1.16))
        b.box(paint, x - a, lo, z, x + a, hi, z + 2.5)
        lo, hi = sorted((y + s * 1.22, y + s * 1.28))
        b.box(paint, x + a - 1.2, lo, z + .1, x + a, hi, z + 2.45)


def container_rows(b, w, d, h, n):
    """A block of the stacks: two double rows with a lane between them, a way across, and the odd open box."""
    dice = random.Random(n * 29 + 7)
    b.box(CEMENT, -w / 2, -d / 2, -1, w / 2, d / 2, .06)
    count = int(w / 6.35)
    cut = 1 + n % (count - 2)
    for row, y in enumerate((-d / 2 + 1.3, -d / 2 + 3.9, d / 2 - 3.9, d / 2 - 1.3)):
        for i in range(count):
            if i == cut:          # the way across
                continue
            x, tall = -w / 2 + 3.2 + i * 6.35, dice.choice((1, 2, 2, 3, 3, 4) if row in (0, 3) else (1, 1, 2, 3))
            for level in range(min(tall, int(h / 2.6))):
                paint = dice.choice(BOXES)
                if level == 0 and dice.random() < .16:
                    open_crate(b, x, y, .06, paint)
                else:
                    crate(b, x + dice.uniform(-.1, .1), y, .06 + level * 2.6, True, paint)


# ---- the works ----

def gate_and_yard(b, w, d, y, names, n):
    """A roller door, a loading dock and a name over them, on the front wall at y."""
    for x in (-w * .30, -w * .12):
        b.box(CEMENT, x - 2.4, y, -.6, x + 2.4, y + 2.2, 1.05)
        b.pane(("y", y, 1), x, 1.05, 3.4, 3.2, glass="shutterdoor")
        for s in (-1.9, 1.9):
            b.box("rubber", x + s - .15, y + 2.2, .3, x + s + .15, y + 2.32, .95)
    b.pane(("y", y, 1), w * .14, 0, 4.6, 4.4, glass=HOLE)
    b.pane(("y", y, 1), w * .30, .1, 1.0, 2.1, glass="door")


def factory(b, w, d, h, n):
    """A sewing shed: block walls, high louvres, and a sawtooth roof that lights the machines."""
    paint, eave, front = (DUST, (.46, .54, .52), (.60, .50, .40), (.52, .52, .50))[n % 4], h - 3.6, d / 2 - 2.4
    b.box(paint, -w / 2, -d / 2, -1, w / 2, front, eave)
    b.box((.30, .36, .40) if n % 2 else BRICK, -w / 2 - .04, -d / 2 - .04, -1, w / 2 + .04, front + .04, 1.1)
    teeth = 6
    for k in range(teeth):
        x0, x1 = -w / 2 + w * k / teeth, -w / 2 + w * (k + 1) / teeth
        b.face(SHEET if (k + n) % 3 else RUSTY, (x0, -d / 2, eave), (x1, -d / 2, h - .4), (x1, front, h - .4), (x0, front, eave))
        b.face("glass", (x1, -d / 2, eave + .3), (x1, front, eave + .3), (x1, front, h - .5), (x1, -d / 2, h - .5))
        b.face(paint, (x1, -d / 2, eave), (x1, front, eave), (x1, front, eave + .3), (x1, -d / 2, eave + .3))
        for y in (-d / 2, front):
            b.face(paint, (x0, y, eave), (x1, y, eave), (x1, y, h - .4))
    for y, s in ((front, 1), (-d / 2, -1)):
        b.windows(("y", y, s), -w / 2 + 1, w / 2 - 1, 12, eave - 1.9, 2.6, 1.2)
    for x, s in ((w / 2, 1), (-w / 2, -1)):
        b.windows(("x", x, s), -d / 2 + 1, front - 1, 7, eave - 1.9, 2.6, 1.2)
        b.pane(("x", x, s), 0, .1, 1.2, 2.2, glass="shutterdoor")
    gate_and_yard(b, w, d, front, NAMES, n)
    name = NAMES[n % len(NAMES)]
    b.box((.20, .24, .28), w * .16, front, eave - 3.4, w * .16 + len(name) * .9 + .8, front + .1, eave - 2.2)
    write(b, (.82, .80, .74), name, .7, lambda u, v: (w * .16 + len(name) * .45 + .4 - u, front + .115, eave - 2.8 + v))


def cannery(b, w, d, h, n):
    """Tuna and conch, tinned: a long hall, a brick chimney and a tank on legs."""
    eave, front = h * .48, d / 2 - 2.4
    b.box((.56, .60, .58), -w / 2, -d / 2, -1, w / 2, front, eave)
    b.gable(SHEET, (.56, .60, .58), -w / 2, -d / 2, w / 2, front, eave, eave + 3.4)
    b.box((.40, .42, .40), -w / 2 + 6, -1.6, eave + 2.6, w / 2 - 6, -.2, eave + 4.6)
    b.windows(("y", front, 1), -w / 2 + 1, w / 2 - 1, 9, eave - 2.4, 2.0, 1.4)
    b.windows(("y", -d / 2, -1), -w / 2 + 1, w / 2 - 1, 9, eave - 2.4, 2.0, 1.4)
    gate_and_yard(b, w, d, front, NAMES, n)
    b.box((.18, .30, .40), w * .16, front, eave - 4.3, w * .47, front + .1, eave - 2.9)
    write(b, (.84, .82, .74), "CONSERVAS", .86, lambda u, v: (w * .315 - u, front + .115, eave - 3.6 + v))
    x, y = -w / 2 + 3.2, -d / 2 - .1 + 3.2
    b.tube(BRICK, x, y, -1, h * 1.35, 1.35, .95, 12)
    for z in (.7, .98, 1.26):
        b.tube((.62, .58, .52), x, y, h * z, h * z + .35, 1.36 - z * .28, sides=12)
    b.tube(SOOTY, x, y, h * 1.35, h * 1.38, 1.02, sides=12)
    for dx in (-1.6, 1.6):
        for dy in (-1.6, 1.6):
            b.box(RUSTY, w / 2 - 4 + dx - .12, dy - 5 - .12, eave, w / 2 - 4 + dx + .12, dy - 5 + .12, h - 3)
    b.tube((.44, .50, .50), w / 2 - 4, -5, h - 3, h, 2.3, sides=14)
    b.tube(RUSTY, w / 2 - 4, -5, h, h + .9, 2.4, .2, 14)


def silos(b, w, d, h, n):
    """Cement: five silos, a head house and the conveyor down to the quay."""
    for k in range(5):
        x = -w / 2 + 2.9 + k * (w - 9.4) / 4
        b.tube(DUST if k % 2 else CEMENT, x, -d / 4 + 1, -1, h * .74, 2.75, sides=16)
        b.tube(CEMENT, x, -d / 4 + 1, h * .74, h * .78, 2.9, sides=16)
        b.face((.44, .42, .39), (x - .8, -d / 4 + 3.78, h * .1), (x + .5, -d / 4 + 3.78, h * .1), (x + .7, -d / 4 + 3.78, h * .7), (x - .5, -d / 4 + 3.78, h * .7))
    b.box(SHEET, -w / 2, -d / 4 - .6, h * .78, w / 2 - 5, -d / 4 + 2.6, h * .90, "flatroof")
    b.box(CEMENT, w / 2 - 5.4, -d / 2 + 1, -1, w / 2, -d / 2 + 7.6, h, "flatroof")
    b.windows(("y", -d / 2 + 7.6, 1), w / 2 - 5.2, w / 2 - .2, 2, h * .82, 1.2, 1.4)
    b.windows(("x", w / 2, 1), -d / 2 + 1.4, -d / 2 + 7.2, 2, h * .82, 1.2, 1.4)
    limb(b, SHEET, (w / 2 - 2.7, -d / 2 + 7.4, h * .84), (w / 2 - 2.7, d / 2 - .5, 3.2), 1.1, 1.1, 6)
    for t in (.35, .7):
        y, z = -d / 2 + 7.4 + (d - 8) * t, h * .84 + (3.2 - h * .84) * t
        b.box(RUSTY, w / 2 - 3.6, y - .15, -1, w / 2 - 3.4, y + .15, z)
        b.box(RUSTY, w / 2 - 2.0, y - .15, -1, w / 2 - 1.8, y + .15, z)
    b.box(DUST, -w / 2, d / 2 - 6, -1, -2, d / 2 - 1.2, 3.4, "flatroof")
    b.pane(("y", d / 2 - 1.2, 1), -w / 4 - 1, 0, 1, 2.1, glass="door")
    b.windows(("y", d / 2 - 1.2, 1), -w / 2 + .3, -w / 4 - 2, 2, 1.1, 1.2, 1.1)
    write(b, (.30, .29, .27), "CEMENTOS", 1.5, lambda u, v: (-w * .11 - u, -d / 4 + 2.62, h * .84 + v))


def power_station(b, w, d, h, n):
    """The island's one diesel station. Whoever holds it decides when it is dark."""
    eave = h * .42
    b.box((.50, .50, .46), -w / 2, -d / 2, -1, w * .22, d / 2 - 8, eave, "flatroof")
    b.box((.40, .42, .40), -w / 2, -d / 2, eave, w * .22, -d / 2 + 7, eave + 2.6, "flatroof")
    for k in range(7):          # louvred bays
        x = -w / 2 + 2.2 + k * (w * .72 - 4.4) / 6
        b.box((.22, .24, .24), x - 1.3, d / 2 - 8, 1.0, x + 1.3, d / 2 - 7.9, eave - 1.2)
        for z in range(int((eave - 2.4) / .5)):
            b.box((.44, .46, .44), x - 1.3, d / 2 - 7.92, 1.1 + z * .5, x + 1.3, d / 2 - 7.8, 1.3 + z * .5)
    for k in range(3):
        x = -w / 2 + 6 + k * 7
        b.tube(RUSTY if k == n % 3 else STEEL, x, -d / 2 + 3.4, eave, h - 1.4, 1.05, .95, 12)
        b.tube(SOOTY, x, -d / 2 + 3.4, h - 1.4, h, .98, sides=12)
    b.tube(STEEL, w / 2 - 5.6, -d / 2 + 6.0, -1, h * .34, 5.0, sides=18)
    b.tube((.44, .46, .46), w / 2 - 5.6, -d / 2 + 6.0, h * .34, h * .37, 5.0, .6, 18)
    for k in range(3):          # transformers behind wire
        x = w * .22 + 2.6 + k * 3.4
        b.box((.32, .38, .36), x - 1.1, d / 2 - 6.4, 0, x + 1.1, d / 2 - 4.2, 2.3)
        for s in (-.6, 0, .6):
            b.tube((.42, .22, .14), x + s, d / 2 - 5.3, 2.3, 3.2, .1, .06, 6)
    yard_fence(b, w * .22 + .4, d / 2 - 8, w / 2, d / 2 - 2.2)
    b.pane(("y", d / 2 - 8, 1), w * .20 - 1.5, .1, 1.0, 2.1, glass="door")
    b.box((.70, .56, .06), -w * .17, d / 2 - 7.9, eave - .95, w * .05, d / 2 - 7.8, eave - .1)
    write(b, (.08, .08, .08), "ENERGIA", .55, lambda u, v: (-w * .06 - u, d / 2 - 7.78, eave - .52 + v))


def yard_fence(b, x0, y0, x1, y1, tall=2.4):
    for a, c, e, g in ((x0, y0, x0, y1), (x1, y0, x1, y1), (x0, y1, x1, y1)):
        for z in (.3, 1.0, 1.7, tall):
            b.box("metal", min(a, e) - .015, min(c, g) - .015, z - .015, max(a, e) + .015, max(c, g) + .015, z + .015)
        for k in range(5):
            x, y = a + (e - a) * k / 4, c + (g - c) * k / 4
            b.box("metal", x - .04, y - .04, -.4, x + .04, y + .04, tall + .1)


# ---- the breakers ----

def squashed(b, dice, x, y, z):
    """A car after the press."""
    paint = dice.choice(BOXES)
    w, d, h = dice.uniform(1.5, 1.8), dice.uniform(3.6, 4.4), dice.uniform(.45, .7)
    b.box(paint, x - d / 2, y - w / 2, z, x + d / 2, y + w / 2, z + h)
    b.box(SOOTY, x - d / 2 - .02, y - w / 2 - .02, z + h * .3, x + d / 2 + .02, y + w / 2 + .02, z + h * .5)
    return z + h


def scrapyard(b, w, d, h, n):
    """Tin fence, stacks of flattened cars, heaps of plate and a grab."""
    dice = random.Random(n * 37 + 1)
    b.box((.26, .22, .18), -w / 2, -d / 2, -1, w / 2, d / 2, .05)
    tin_fence(b, dice, w, d)
    for i, j in ((i, j) for i in range(4) for j in range(3) if (i, j) != (1 + n % 2, 1)):
        x, y, z = -w / 2 + 5.4 + i * 7.4, -d / 2 + 4 + j * 8.0, .05
        for _ in range(dice.randint(2, 6)):
            z = squashed(b, dice, x + dice.uniform(-.3, .3), y + dice.uniform(-.3, .3), z)
    x = w / 2 - 6
    b.box((.62, .42, .06), x - 1.6, -2.2, .7, x + 1.6, 2.2, 3.0)
    b.box(SOOTY, x - 1.9, -2.6, 0, x + 1.9, 2.6, .8)
    limb(b, (.62, .42, .06), (x, 1.0, 2.8), (x - 5, 5.5, h), .3, .2, 6)
    limb(b, SOOTY, (x - 5, 5.5, h), (x - 5, 5.5, 4.2), .04, .04, 4)
    b.tube(RUSTY, x - 5, 5.5, 3.2, 4.2, 1.0, .3, 6)


def tin_fence(b, dice, w, d):
    """Odd sheets all the way round, with a gap for the gate."""
    for k in range(int(w / 1.2)):
        x = -w / 2 + k * 1.2
        for y in (-d / 2, d / 2 - .08):
            if y < 0 or abs(x + .6) > 4.2:
                b.box((SHEET, RUSTY, (.30, .38, .42))[dice.randrange(3)], x, y, -.6, x + 1.18, y + .08, dice.uniform(2.1, 2.7))
    for k in range(int(d / 1.2)):
        y = -d / 2 + k * 1.2
        for x in (-w / 2, w / 2 - .08):
            b.box((SHEET, RUSTY, (.30, .38, .42))[dice.randrange(3)], x, y, -.6, x + .08, y + 1.18, dice.uniform(2.1, 2.7))


def ship_hulk(b, w, d, h, n):
    """A freighter run up the beach and half cut away. Its bow is gone, so you can walk in between the ribs.

    The stern lies toward -Y in the water. Sea level is at zero."""
    half, top, cut = w / 2, h * .52, d / 2 - 9
    for s in (1, -1):
        ship_side(b, s * half, s, d, cut, top)
    b.face(RUSTY, (-half * .62, -d / 2, -2.5), (half * .62, -d / 2, -2.5), (half * .62, -d / 2, top), (-half * .62, -d / 2, top))
    b.box((.22, .12, .08), -half * .96, -d / 2 + 6, .5, half * .96, cut + 6, .7)          # the floor of the hold
    b.face((.24, .13, .08), (-half * .9, cut + 6, .7), (half * .9, cut + 6, .7), (half * .8, d / 2, -.3), (-half * .8, d / 2, -.3))
    wall(b, (.28, .14, .09), -half * .98, half * .98, -d / 2 + 20, -d / 2 + 20.3, .7, top, ((-5.4, -4.0, .7, 2.9), (2.6, 4.0, .7, 2.9)))
    wall(b, (.28, .14, .09), -half * .98, half * .98, cut - 16, cut - 15.7, .7, top * .8, ((-1.2, 1.2, .7, 3.1),))
    b.box((.30, .16, .10), -half * .98, -d / 2 + 1, top - .3, half * .98, -d / 2 + 22, top)          # what is left of the deck
    for x0, x1 in ((-half * .98, -half * .55), (half * .55, half * .98)):
        b.box((.30, .16, .10), x0, -d / 2 + 22, top - .3, x1, cut - 12, top)
    for k in range(3):
        stripped_bridge(b, half, d, top + k * 2.7, k)
    ladder(b, half * .3, -d / 2 + 20.8, .7, top)


def ship_side(b, x, s, d, cut, top):
    """One side of the hull, lower where the cutters have been, and the bare ribs beyond it."""
    spots = [(-d / 2, .62), (-d / 2 + 6, .92), (-d / 2 + 14, 1.0), (cut - 14, 1.0), (cut - 6, 1.0), (cut, 1.0)]
    for k, ((y0, k0), (y1, k1)) in enumerate(zip(spots, spots[1:])):
        high = top if k < 4 else top * .62          # the cutters have been at this part
        b.face(RUSTY if k % 2 else (.26, .13, .08), (x * k0, y0, -2.5), (x * k1, y1, -2.5), (x * k1, y1, high), (x * k0, y0, high))
        b.face((.20, .10, .07), (x * k1 * .98, y1, -2.5), (x * k0 * .98, y0, -2.5), (x * k0 * .98, y0, high), (x * k1 * .98, y1, high))
    lo, hi = sorted((x, x - s * .35))
    for k in range(9):
        y = cut - 5 + k * 1.6
        b.box((.30, .15, .09), lo, y, -1.0, hi, y + .18, top * (.95 - k * .08))


def stripped_bridge(b, half, d, z, k):
    """One deck of the bridge, with everything that could be sold gone."""
    wall(b, (.60, .56, .50) if k % 2 else (.52, .40, .32), -half * .7, half * .7, -d / 2 + 11, -d / 2 + 11.2, z, z + 2.5, tuple((-half * .6 + i * 2.6, -half * .6 + i * 2.6 + 1.2, z + (.9 if i % 2 else 0), z + 2.0) for i in range(4)))
    for x in (-half * .7, half * .7 - .2):
        wall(b, (.56, .50, .42), x, x + .2, -d / 2 + 4, -d / 2 + 11, z, z + 2.5, ((-d / 2 + 5.4, -d / 2 + 6.6, z, z + 2.0),))
    b.box((.44, .38, .32), -half * .74, -d / 2 + 3.6, z + 2.5, half * .74, -d / 2 + 11.6, z + 2.7)


def ladder(b, x, y, z0, z1):
    """A steep ship's stair you can climb."""
    count = math.ceil((z1 - z0) / .24)
    for k in range(count):
        z = z0 + (k + 1) * (z1 - z0) / count
        b.box(STEEL, x - .5, y + (count - k) * .22, z - .05, x + .5, y + (count - k + 1) * .22 + .04, z)
