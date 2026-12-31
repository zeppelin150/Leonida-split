"""The jet the viewer can ride in: how it looks from outside, and the cabin and cockpit inside it.

Nose toward +Y, wheels at zero. The inside is a mesh of its own, with real holes for windows,
because from a seat you look out through them. While someone is aboard, the engine draws that and
ride_wing (everything outside that can be seen from a window) in place of the whole jet.
"""
import math

from kit_airport import fin, gear, slab_wing
from kit_tapia import limb

SKIN, NAVY, COPPER, DARK = (.88, .89, .90), (.03, .07, .13), (.70, .38, .16), (.04, .05, .06)
CREAM, ROOF, WOOD, CARPET, LEATHER, STEEL, SCREEN = (.80, .75, .66), (.90, .88, .84), (.27, .14, .06), (.09, .12, .17), (.72, .56, .38), (.45, .47, .50), (.05, .32, .40)
SIDES = 16
FLOOR, SHELL = 1.27, .10          # height of the cabin floor, and how thick the wall is
# along the body: position, underside, top, half width
ROWS = [(-8.6, 2.70, 2.95, .12), (-6.8, 1.95, 3.15, .58), (-4.6, 1.15, 3.22, 1.05), (-3.6, .92, 3.22, 1.15), (4.4, .92, 3.22, 1.15), (5.4, .98, 3.16, 1.10), (6.0, 1.04, 2.95, 1.02), (6.9, 1.16, 2.28, .84), (7.8, 1.32, 1.98, .55), (8.5, 1.52, 1.76, .18)]
WINDOWS = [-2.95, -1.85, -.75, .35, 1.45, 2.4]          # middles of the cabin windows
HOLE = .27          # half their width
LOW, HIGH = 3.0, 30.0          # the band they sit in, in degrees round the body from level
DOOR = (2.92, 3.82)
SEATS = [(.62, -.35, 1), (.62, 1.75, -1), (-.62, -.35, 1), (-.62, 1.75, -1), (-.62, -2.1, 1)]          # across, along, and which way they face


def section(y, inward=0.0):
    """Middle height, half height and half width of the body at a point along it."""
    for (y0, *a), (y1, *c) in zip(ROWS, ROWS[1:]):
        if y0 <= y <= y1:
            under, top, half = (p + (q - p) * (y - y0) / (y1 - y0) for p, q in zip(a, c))
            return (under + top) / 2, (top - under) / 2 - inward, half - inward
    raise ValueError(y)


def at(y, degrees, inward=0.0):
    mid, tall, half = section(y, inward)
    a = math.radians(degrees)
    return half * math.cos(a), y, mid + tall * math.sin(a)


def coat(over_nose, up):
    """The windscreen is dark, the belly navy and the rest white."""
    if over_nose and up > .3:
        return DARK
    return NAVY if up < -.35 else SKIN


def skin(b, y0, y1):
    """A stretch of the outside, closed at the front."""
    b.face(SKIN, *[at(y1, k * 360 / SIDES) for k in range(SIDES)])
    marks = sorted({y0, y1, *(r[0] for r in ROWS if y0 < r[0] < y1)})
    for a, c in zip(marks, marks[1:]):
        for k in range(SIDES):
            d0, d1 = k * 360 / SIDES, (k + 1) * 360 / SIDES
            b.face(coat(a >= 6.0 and c <= 6.9, math.sin(math.radians((d0 + d1) / 2))), at(a, d0), at(a, d1), at(c, d1), at(c, d0))


def oval(y, degrees, wide, tall, out):
    """Eight corners of a window lying on the skin."""
    return [at(y + math.cos(t) * wide, degrees + math.sin(t) * tall, -out) for t in (math.pi / 8 + k * math.pi / 4 for k in range(8))]


def trim(b):
    """Windows, the stripe under them and the outline of the door."""
    for s in (0, 1):
        for y in WINDOWS:
            b.face(DARK, *oval(y, 180 - 16.5 if s else 16.5, HOLE, 14, .012))
        turn = (lambda d, s=s: 180 - d if s else d)
        for a, c in zip((-5.6, -3.6, 4.4), (-3.6, 4.4, 6.6)):
            b.face(COPPER, at(a, turn(-14), -.012), at(c, turn(-14), -.012), at(c, turn(-9), -.012), at(a, turn(-9), -.012))


def wings(b):
    for s in (1, -1):
        slab_wing(b, SKIN, s * .85, s * 7.6, 3.5, 1.35, 1.0, -2.6, 1.22, 1.62, .14)
        slab_wing(b, NAVY, s * 7.6, s * 7.95, 1.35, .7, -2.6, -3.5, 1.64, 2.7, .05)
        slab_wing(b, SKIN, s * .05, s * 2.9, 1.7, .9, -7.0, -8.1, 5.35, 5.45, .09)
        limb(b, SKIN, (s * 1.78, -3.0, 2.62), (s * 1.78, -4.7, 2.62), .56, .54, 14)
        limb(b, STEEL, (s * 1.78, -4.7, 2.62), (s * 1.78, -5.9, 2.62), .5, .28, 14)
        b.face(DARK, *[(s * 1.78 + math.cos(t) * .47, -2.98, 2.62 + math.sin(t) * .47) for t in (k * math.tau / 14 for k in range(14))])
        b.box(SKIN, *sorted((s * .75, s * 1.4))[:1], -4.6, 2.5, max(s * .75, s * 1.4), -3.3, 2.72)
    fin(b, NAVY, -5.0, -7.0, 3.2, 1.75, 3.0, 5.45)


def ride_wing(b, w, d, h, n):
    """What can be seen from the windows and the cockpit: the wings, the engines, the tail and the tip of the nose."""
    wings(b)
    skin(b, 6.9, 8.5)


def stairs(b):
    """The door let down as a flight of steps, with the light of the cabin behind it."""
    y0, y1 = DOOR
    round_it = (218, 202, 186, 170, 154, 140)
    for d0, d1 in zip(round_it, round_it[1:]):
        b.face(WOOD if d0 > 190 else CREAM, *[at(y, d, -.015) for y, d in ((y0, d0), (y1, d0), (y1, d1), (y0, d1))])
    for k in range(5):
        x, z = -1.2 - k * .30, FLOOR - (k + 1) * FLOOR / 5.6
        b.box(STEEL, x - .30, y0 + .08, z - .05, x, y1 - .08, z)
    for y in (y0 + .05, y1 - .05):
        limb(b, SKIN, (-1.12, y, FLOOR - .08), (-2.72, y, .06), .05, .05, 6)
        limb(b, STEEL, (-1.12, y, FLOOR + .9), (-2.55, y, .98), .022, .022, 5)


def ride_jet(b, w, d, h, n):
    """From outside: 0 parked with the door open, 1 shut with the wheels down, 2 with them up."""
    skin(b, ROWS[0][0], ROWS[-1][0])
    trim(b)
    wings(b)
    if n < 2:
        gear(b, ((0, 5.6), (-1.45, -.7), (1.45, -.7)), 1.25, .36)
    if n == 0:
        stairs(b)


# ---- inside

def lining(b, y0, y1, d0, d1):
    """A panel of the inner wall between two points along it and two angles round it."""
    up = math.sin(math.radians((d0 + d1) / 2))
    b.face(ROOF if up > .72 else WOOD if up < -.42 else CREAM, at(y0, d0, SHELL), at(y1, d0, SHELL), at(y1, d1, SHELL), at(y0, d1, SHELL))


def porthole(b, y, turn):
    """The corners and the rim of one window, with nothing in the middle."""
    def rim(t, inward):
        return at(y + math.cos(t) * HOLE, turn((LOW + HIGH) / 2 + math.sin(t) * (HIGH - LOW) / 2), inward)
    ring = [k * math.tau / 16 for k in range(17)]
    for t0, t1 in zip(ring, ring[1:]):
        corner = at(y + math.copysign(HOLE, math.cos((t0 + t1) / 2)), turn(HIGH if math.sin((t0 + t1) / 2) > 0 else LOW), SHELL)
        b.face(CREAM, rim(t0, SHELL), rim(t1, SHELL), corner)
        b.face(ROOF, rim(t0, SHELL), rim(t1, SHELL), rim(t1, 0), rim(t0, 0))


def cabin_wall(b):
    """Both sides and the ceiling from the back of the cabin to the flight deck."""
    ends = (-3.6, 4.05)
    for turn in (lambda d: d, lambda d: 180 - d):
        for d0, d1 in ((-46, -22), (-22, LOW), (HIGH, 50), (50, 70), (70, 90)):
            lining(b, *ends, turn(d0), turn(d1))
        marks = [ends[0], *[v for y in WINDOWS for v in (y - HOLE, y + HOLE)], ends[1]]
        for y0, y1 in zip(marks[::2], marks[1::2]):
            lining(b, y0, y1, turn(LOW), turn((LOW + HIGH) / 2))
            lining(b, y0, y1, turn((LOW + HIGH) / 2), turn(HIGH))
        for y in WINDOWS:
            porthole(b, y, turn)
    for s in (1, -1):
        b.box("lamp", *sorted((s * .62, s * .66))[:1], -3.4, 2.975, max(s * .62, s * .66), 3.9, 2.99)


def seat(b, x, y, way):
    """An armchair. way is 1 when it faces the nose."""
    def block(paint, x0, y0, z0, x1, y1, z1):
        b.box(paint, x + x0, min(y + y0 * way, y + y1 * way), FLOOR + z0, x + x1, max(y + y0 * way, y + y1 * way), FLOOR + z1)
    block(WOOD, -.2, -.2, 0, .2, .2, .22)
    block(LEATHER, -.29, -.28, .22, .29, .32, .46)
    block(LEATHER, -.27, -.44, .40, .27, -.26, 1.02)
    block(CREAM, -.16, -.43, 1.02, .16, -.29, 1.22)
    for s in (-1, 1):
        block(LEATHER, *sorted((s * .29, s * .38))[:1], -.36, .22, max(s * .29, s * .38), .26, .64)


def table(b, side):
    b.box(WOOD, *sorted((side * .34, side * 1.02))[:1], .42, FLOOR + .66, max(side * .34, side * 1.02), .98, FLOOR + .70)
    b.box(STEEL, side * .62 - .04, .66, FLOOR, side * .62 + .04, .74, FLOOR + .66)
    b.tube(SKIN, side * .5, .82, FLOOR + .70, FLOOR + .78, .035, .045, 10)


def furniture(b):
    b.box(CARPET, -.80, -3.65, FLOOR - .06, .80, 6.0, FLOOR)
    for x, y, way in SEATS:
        seat(b, x, y, way)
    table(b, 1)
    table(b, -1)
    b.box(LEATHER, .52, -3.45, FLOOR + .1, 1.0, -1.25, FLOOR + .44)          # a sofa along the right side
    b.box(LEATHER, .84, -3.45, FLOOR + .4, 1.04, -1.25, FLOOR + .84)
    for y in (-3.45, -1.33):
        b.box(LEATHER, .52, y, FLOOR + .1, 1.0, y + .08, FLOOR + .62)
    b.box(WOOD, .42, 2.86, FLOOR, 1.0, 3.95, FLOOR + 1.02, CREAM)          # galley, across from the door
    b.box(STEEL, .56, 3.0, FLOOR + 1.02, .84, 3.3, FLOOR + 1.30)
    for k in range(3):
        b.tube((.02, .10, .04), .62 + k * .1, 3.62, FLOOR + 1.02, FLOOR + 1.30, .035, .018, 8)


def wall_across(b, y, opening):
    """A bulkhead that fills the body, with or without a way through."""
    ring = [at(y, d, SHELL) for d in range(-46, 227, 8)]
    middle = (0.0, y, FLOOR + 1.0)
    if not opening:
        b.face(WOOD, *ring)
        b.box(CREAM, -.30, y, FLOOR, .30, y + .04, FLOOR + 1.6)          # the washroom door
        return
    for p, q in zip(ring, ring[1:]):
        b.face(WOOD, p, q, *[door_edge(v, middle, y) for v in (q, p)])


def door_edge(point, middle, y):
    """Where a line from the wall to the middle meets the edge of the doorway."""
    dx, dz = point[0] - middle[0], point[2] - middle[2]
    share = min(.36 / max(abs(dx), 1e-6), (.72 if dz > 0 else 1.0) / max(abs(dz), 1e-6), 1.0)
    return middle[0] + dx * share, y, middle[2] + dz * share


def screens(b, x):
    """A pair of displays: the horizon on the left, the map on the right."""
    low, high, face = FLOOR + .62, FLOOR + .84, 5.605
    b.box(SCREEN, x - .27, face, low, x - .03, 5.62, high)
    b.box(WOOD, x - .27, face - .002, low, x - .03, face, low + .10)
    b.box(ROOF, x - .20, face - .004, low + .098, x - .10, face, low + .104)
    b.box(DARK, x + .03, face, low, x + .27, 5.62, high)
    for k in range(3):
        b.box(SCREEN, x + .06 + k * .06, face - .003, low + .03 + k * .05, x + .13 + k * .05, face, low + .05 + k * .05)
    b.box(COPPER, x + .145, face - .004, low + .02, x + .155, face, high - .02)


def flight_deck(b):
    """Two seats, the panel with its screens, and posts between the panes."""
    for turn in (lambda d: d, lambda d: 180 - d):
        for y0, y1, d0, d1 in ((4.05, 6.0, -46, -22), (4.05, 6.0, -22, LOW), (4.05, 4.75, LOW, 34), (5.62, 6.0, LOW, 34), (4.05, 5.4, 34, 60), (4.05, 5.4, 60, 90), (5.4, 6.0, 34, 60), (5.4, 6.0, 60, 90), (6.0, 6.9, -46, LOW), (6.0, 6.9, LOW, 16)):
            lining(b, y0, y1, turn(d0), turn(d1))
        limb(b, DARK, at(6.0, turn(20), SHELL * .5), at(6.9, turn(24), SHELL * .5), .045, .045, 6)
    limb(b, DARK, at(6.0, 90, SHELL * .5), at(6.9, 90, SHELL * .5), .035, .035, 6)
    for x in (-.46, .46):
        seat(b, x, 4.72, 1)
        b.box(DARK, x - .30, 5.62, FLOOR + .56, x + .30, 5.68, FLOOR + .88)
        screens(b, x)
        b.box(DARK, x - .02, 5.2, FLOOR + .30, x + .02, 5.5, FLOOR + .34)
        b.box(DARK, x - .16, 5.18, FLOOR + .52, x + .16, 5.23, FLOOR + .62)
    b.box(DARK, -.92, 5.62, FLOOR + .84, .92, 5.98, FLOOR + .91)
    b.box(DARK, -1.0, 5.92, FLOOR - .1, 1.0, 5.98, FLOOR + .86)
    b.box(DARK, -.13, 4.7, FLOOR, .13, 5.62, FLOOR + .52)
    b.box(STEEL, -.05, 5.0, FLOOR + .52, .05, 5.1, FLOOR + .68)


def ride_cabin(b, w, d, h, n):
    cabin_wall(b)
    furniture(b)
    wall_across(b, -3.6, False)
    wall_across(b, 4.05, True)
    flight_deck(b)
