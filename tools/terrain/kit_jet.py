"""Flight 419: a four-engined jumbo as it flies, and as it lies on the sand. Nose toward +Y, wheels at zero.

The body is hollow, with a floor and seats, so the wreck can be swum through: in at the open
doors or the split behind the wing, and out through the cockpit.
"""
import math

from kit_airport import fin, slab_wing
from kit_letters import write
from kit_ships import growth, lean
from kit_tapia import limb
from kit_vehicles import wheel

SKIN, BELLY, TEAL, SUN, DARK, SEAT = (.86, .87, .88), (.60, .62, .64), (.02, .30, .36), (.90, .48, .08), (.05, .06, .07), (.10, .18, .30)
SOAKED = {SKIN: (.52, .55, .50), BELLY: (.36, .40, .36), TEAL: (.07, .24, .25), SUN: (.46, .30, .14), "metal": "rust", "hull": "dirty"}
R, UP = 3.25, 5.4          # radius of the body and height of its middle
SIDES = 16
# along the body: position, share of the radius, how far the middle is raised
ROWS = [(-36, .10, 2.4), (-30, .42, 1.6), (-22, .78, .7), (-15, 1, .1), (-8, 1, 0), (-4, 1, 0), (6, 1, 0), (14, 1, 0), (21, 1, 0), (26, .94, -.1), (29.5, .74, -.5), (32, .34, -1.0)]
DOORS = [(-14.2, -12.6), (-2.6, -1.0), (9.4, 11.0), (20.0, 21.6)]
SPLIT = (-10.6, -8.8)
ENGINES = [(11.6, 1.5), (21.0, -5.5)]


def between(y):
    """Radius and lift of the body at any point along it."""
    for (y0, k0, u0), (y1, k1, u1) in zip(ROWS, ROWS[1:]):
        if y0 <= y <= y1:
            t = (y - y0) / (y1 - y0)
            return R * (k0 + (k1 - k0) * t), UP + u0 + (u1 - u0) * t
    return R * ROWS[-1][1], UP


def ring(y, hump=0.0):
    r, mid = between(y)
    out = []
    for k in range(SIDES):
        a = k * math.tau / SIDES
        z = math.sin(a) * r
        out.append((math.cos(a) * r * (1 - .28 * hump * max(math.sin(a), 0)), y, mid + z + hump * 2.1 * max(math.sin(a), 0)))
    return out


def hump_at(y):
    """The upper deck: nothing behind the wing, full height over the first class cabin."""
    return max(0.0, min((y - 4) / 7, (31.0 - y) / 5, 1.0))


def cuts(wrecked):
    """Where along the body the skin is divided: at its bends, the doors and the split."""
    return sorted({y for y, _, _ in ROWS} | {v for d in DOORS for v in d} | ({*SPLIT} if wrecked else set()) | {4.0, 8.0, 11.5, 17.0, 24.0})


def missing(y0, y1):
    """Which panels of a stretch are gone after the crash: most of them at the split, one a side at an open door."""
    if y0 >= SPLIT[0] and y1 <= SPLIT[1]:
        return {k for k in range(SIDES) if k % 5}
    return {0, SIDES // 2 - 1} if any(a <= y0 and y1 <= c for a, c in DOORS) else set()


def body(b, wrecked):
    """The skin, with holes where the doors are open and where it split."""
    marks = cuts(wrecked)
    for y0, y1 in zip(marks, marks[1:]):
        low, high = ring(y0, hump_at(y0)), ring(y1, hump_at(y1))
        gone = missing(y0, y1) if wrecked else set()
        for k in sorted({*range(SIDES)} - gone):
            up = math.sin((k + .5) * math.tau / SIDES)
            b.face(BELLY if up < -.55 else SKIN, low[k], low[(k + 1) % SIDES], high[(k + 1) % SIDES], high[k])
    b.face(SKIN, *ring(ROWS[-1][0]))
    windows(b)


def windows(b):
    for s in (1, -1):
        for k in range(44):
            y = -18 + k * .98
            if any(a - .3 < y < c + .3 for a, c in DOORS) or SPLIT[0] - .4 < y < SPLIT[1] + .4:
                continue
            r, mid = between(y)
            x = s * (r + .02) * math.cos(.14)
            b.box(DARK, x - .04, y - .16, mid + .3, x + .04, y + .16, mid + .8)
        for k in range(9):
            y, x = 12.4 + k * 1.3, s * 2.12
            b.box(DARK, x - .1, y - .16, UP + 3.55, x + .1, y + .16, UP + 4.0)
        r, mid = between(0)
        b.face(TEAL, (s * (r + .03), -21, mid - .5), (s * (r + .03), 24, mid - .5), (s * (r + .03), 24, mid - .15), (s * (r + .03), -21, mid - .15))
    for x0, x1 in ((-1.5, -.1), (.1, 1.5)):
        b.face(DARK, (x0, 30.0, UP + 2.7), (x1, 30.0, UP + 2.7), (x1 * .8, 28.8, UP + 3.9), (x0 * .8, 28.8, UP + 3.9))


def cabin_floor(b):
    b.box("skirt", -2.9, -20, UP - 1.25, 2.9, -10.6, UP - 1.1)
    b.box("skirt", -2.9, -8.8, UP - 1.25, 2.9, 25.5, UP - 1.1)
    for k in range(38):
        y = -19 + k * 1.15
        if any(a - .4 < y < c + .4 for a, c in DOORS) or SPLIT[0] - .6 < y < SPLIT[1] + .6 or k % 11 == 7:
            continue
        for x0, x1 in ((-2.7, -1.5), (-.9, .9), (1.5, 2.7)):
            b.box(SEAT, x0, y, UP - 1.1, x1, y + .5, UP - .62)
            b.box(SEAT, x0, y, UP - .62, x1, y + .12, UP + .15)


def wing(b, s, tip, lost):
    """One side's wing and tailplane, with the engines it still has. A torn wing has no fin at its tip."""
    share = (tip - 2.6) / 27.4
    slab_wing(b, BELLY, s * 2.6, s * tip, 14.5, 14.5 - 10.5 * share, 9, 9 - 22 * share, UP - 1.7, UP - 1.7 + 2.0 * share, .5)
    slab_wing(b, SKIN, s * .5, s * 11.0, 7.5, 3.0, -28, -34, UP + 2.0, UP + 2.9, .3)
    if tip > 25:
        fin(b, TEAL, -13, -14.5, 3.2, 1.4, UP + .4, UP + 2.8)
        b.verts[-12:] = [(x + s * tip, y, z) for x, y, z in b.verts[-12:]]
    for n, (x, y) in enumerate(ENGINES):
        if n != lost:
            engine(b, s * x, y, UP - 3.0 + n * .55)


def wings(b, wrecked):
    wing(b, 1, 30.0, 0 if wrecked else None)
    wing(b, -1, 22.0 if wrecked else 30.0, 1 if wrecked else None)
    fin(b, TEAL, -24, -33.5, 11, 4.6, UP + 2.2, UP + 13.6)
    for x in (.1, -.1):
        b.face(SUN, *[(x, -31.6 + math.cos(a) * 2.1, UP + 8.6 + math.sin(a) * 2.1) for a in (k * math.tau / 12 for k in range(12))])


def engine(b, x, y, z, broken=False):
    limb(b, SKIN, (x, y + 2.3, z), (x, y - 1.6, z), 1.3, 1.1, 12)
    limb(b, "metal", (x, y - 1.6, z), (x, y - 3.0, z), .8, .35, 10)
    b.face(DARK, *[(x + math.cos(a) * 1.12, y + 2.32, z + math.sin(a) * 1.12) for a in (k * math.tau / 12 for k in range(12))])
    if not broken:
        b.box(SKIN, x - .16, y - 2.6, z + .9, x + .16, y + .8, z + 2.0)


def landing_gear(b):
    for x, y in ((-1.9, -1), (1.9, -1), (-1.9, -4.4), (1.9, -4.4), (0, 24)):
        b.box("metal", x - .15, y - .15, .6, x + .15, y + .15, UP - 2.6)
        for dx in (-.42, .42):
            for dy in (-.8, .8) if y < 10 else (0,):
                wheel(b, x + dx, y + dy, .62, .36)


def markings(b):
    for s in (1, -1):
        write(b, TEAL, "AIR MANANA", 1.15, lambda u, v, s=s: (s * (R + .06), 13.5 + u * s, UP + 1.55 + v))
        write(b, "hull", "419", 1.5, lambda u, v, s=s: (s * .14, -31.4 + u * s, UP + 12.2 + v))


def jumbo(b, w, d, h, n):
    """In one piece. The second look has its wheels up."""
    body(b, False)
    wings(b, False)
    markings(b)
    if n % 2 == 0:
        landing_gear(b)


def wreck_jumbo(b, w, d, h, n):
    """After the water has had it: listing a little, split behind the wing, two engines and a wingtip lying nearby."""
    start = len(b.verts)
    body(b, True)
    cabin_floor(b)
    wings(b, True)
    markings(b)
    b.paints = [SOAKED.get(p, p) for p in b.paints]
    lean(b, start, .10, -2.6, .035)
    mark = len(b.verts)
    engine(b, 0, 0, 1.1, True)
    b.verts[mark:] = [(x * .7 - y * .7 - 17, x * .7 + y * .7 - 17, z) for x, y, z in b.verts[mark:]]
    mark = len(b.verts)
    engine(b, 0, 0, 1.0, True)
    b.verts[mark:] = [(x * .3 + y * .95 + 16, y * .3 - x * .95 + 15, z) for x, y, z in b.verts[mark:]]
    slab_wing(b, "dirty", -25, -33, 6, 4, -16, -21, .5, .1, .4)
    for k in range(18):
        a, r = k * 2.4, 6 + k * 1.1
        x, y = math.cos(a) * r, math.sin(a) * r * 1.4 - 6
        b.box(("mailblue", "dirty", "sack", "reddoor", "skirt")[k % 5], x, y, -.1, x + .5 + k % 3 * .25, y + .7, .35 + k % 4 * .12)
    growth(b, [(-2.5, 18, 5.6), (2.2, 2, 5.7), (0, -18, 6.4), (12, -3, 3.4), (-14, 0, 3.6), (3, -30, 9), (-17, -17, 1.6), (1, 24, 6.5)], n)


def feathers(b, w, d, h, n):
    """What's left of a bird: a few drifting feathers."""
    for k in range(5):
        a = k * 2.2
        b.face("hull" if k % 2 else "skirt", (math.cos(a) * .3, math.sin(a) * .3, k * .1), (math.cos(a) * .3 + .16, math.sin(a) * .3, k * .1), (math.cos(a) * .3 + .1, math.sin(a) * .3 + .05, k * .1 + .06))
