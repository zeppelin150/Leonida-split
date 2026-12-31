"""What turns the boss's house on Cayo Secreto into an outpost: a wall you can walk along, a gate, gun nests, alarms,
the generator that runs the searchlights, and a store nobody should shoot at.

The watchtowers, rock armour, boat traps and boom are the ones that used to stand round Hacienda Tapia (kit_tapia.py). +Y is out.
"""
import math

from kit_owned import wall
from kit_tapia import limb

STUCCO, COPING, STAIN, CEMENT = (.74, .62, .54), (.56, .52, .46), (.50, .44, .39), (.50, .48, .44)
IRON, WIRE, SANDY, GUN = (.06, .06, .065), (.44, .45, .46), (.52, .45, .30), (.05, .05, .055)
OLIVE, RED, GRASS = (.20, .24, .16), (.60, .06, .04), (.20, .30, .08)
WALK = 2.9          # how high the ledge behind the wall is


def coil(b, x0, x1, y, z, r=.32):
    """Barbed wire along the top: loops, not a tube, so that the sky shows through."""
    turns = max(3, round((x1 - x0) / .5))
    for k in range(turns):
        x = x0 + (x1 - x0) * (k + .5) / turns
        ring = [(x + .18 * math.sin(a), y + r * math.cos(a), z + r + r * math.sin(a)) for a in (i * math.tau / 7 for i in range(7))]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            b.face(WIRE, p, q, (q[0] + .03, q[1], q[2] + .02), (p[0] + .03, p[1], p[2] + .02))


def fort_wall(b, w, d, h, n):
    """Twelve metres of it: a sloping foot, a coping with wire, and behind it a ledge on piers for the guards."""
    face = d / 2
    b.box(STUCCO, -w / 2, face - .6, -2.0, w / 2, face, h - .5)
    b.box(COPING, -w / 2 - .02, face - .72, h - .5, w / 2 + .02, face + .12, h - .3)
    b.face(COPING, (w / 2, face, .9), (-w / 2, face, .9), (-w / 2, face + .5, -2.0), (w / 2, face + .5, -2.0))
    b.box(CEMENT, -w / 2, -d / 2, WALK - .22, w / 2, face - .6, WALK)
    for k in range(4):
        x = -w / 2 + .3 + k * (w - .6) / 3
        b.box(CEMENT, x - .2, -d / 2 + .1, -2.0, x + .2, -d / 2 + .5, WALK - .2)
    for low in (.5, 1.0):
        b.box(IRON, -w / 2, -d / 2 + .03, WALK + low - .04, w / 2, -d / 2 + .07, WALK + low)
    for k in range(5):
        x = -w / 2 + .05 + k * (w - .1) / 4
        b.box(IRON, x - .03, -d / 2 + .02, WALK, x + .03, -d / 2 + .08, WALK + 1.0)
        b.box(IRON, x - .03, face - .33, h - .3, x + .03, face - .27, h + .35)
    coil(b, -w / 2, w / 2, face - .3, h - .3)
    for k in range(3):
        x = -w / 2 + 2 + (k * 4.1 + n * 1.7) % (w - 3)
        b.face(STAIN, (x + .5, face + .012, 1.0), (x, face + .012, 1.0), (x - .15, face + .012, h - .55), (x + .4, face + .012, h - .55))


def fort_stair(b, w, d, h, n):
    """Steps up to the ledge, from inside."""
    count = 15
    for k in range(count):
        z = WALK * (k + 1) / count
        b.box(CEMENT, -w / 2, -d / 2 + k * d / count, -1.0 if k < 3 else z - .4, w / 2, -d / 2 + (k + 1) * d / count, z)


def fort_gate(b, w, d, h, n):
    """Two pillars, a lintel with lights on it and steel leaves standing half open."""
    for s in (1, -1):
        x0, x1 = sorted((s * w / 2, s * (w / 2 - 2.2)))
        b.box(STUCCO, x0, -d / 2, -2.0, x1, d / 2, h - .8)
        b.box(COPING, x0 - .2, -d / 2 - .2, h - .8, x1 + .2, d / 2 + .2, h - .5)
        b.tube(COPING, (x0 + x1) / 2, 0, h - .5, h + .3, .5, .3, 8)
        b.box("lamp", (x0 + x1) / 2 - .3, d / 2 + .02, 3.4, (x0 + x1) / 2 + .3, d / 2 + .16, 3.8)
        hinge, turn = s * (w / 2 - 2.2), math.radians(62)
        ex, ey = hinge - s * math.cos(turn) * (w / 2 - 2.3), -math.sin(turn) * (w / 2 - 2.3)
        for lift, paint in ((0, (.13, .16, .15)), (.06, (.18, .21, .20))):
            b.face(paint, (hinge, lift, .1), (ex, ey + lift, .1), (ex, ey + lift, 3.6), (hinge, lift, 3.6))
        limb(b, IRON, (hinge, .03, .1), (hinge, .03, 3.8), .07, .07, 6)
    b.box(STUCCO, -w / 2 + 2, -.5, h - 1.9, w / 2 - 2, .5, h - .9)


def gun_nest(b, w, d, h, n):
    """A ring of sandbags with a heavy gun looking out through the gap, under tin."""
    r = min(w, d) / 2 - .3
    for level in range(5):
        for k in range(16):
            a = (k + level % 2 * .5) * math.tau / 16
            slot, back = level > 2 and abs(math.sin(a) - 1) < .16, abs(math.sin(a) + 1) < .1          # room for the gun, and a way in behind it
            if not slot and not back:
                sandbag(b, a, r, level * .24)
    for x in (-r * .72, r * .72):
        for y in (-r * .72, r * .72):
            b.box("wood", x - .06, y - .06, -.5, x + .06, y + .06, h - .3)
    b.lean("rust", -r, r, -r, r, h, h - .35)
    b.tube(GUN, 0, r * .45, 0, 1.12, .06, .05, 6)
    b.box(GUN, -.08, r * .1, 1.12, .08, r * .75, 1.32)
    limb(b, GUN, (0, r * .7, 1.23), (0, r + .75, 1.27), .035, .028, 6)
    b.box(OLIVE, .1, r * .25, 1.02, .38, r * .6, 1.3)


def sandbag(b, a, r, z):
    """One bag of a ring."""
    x, y, t = math.cos(a) * r, math.sin(a) * r, a + math.pi / 2
    c, s = math.cos(t) * .52, math.sin(t) * .52
    u, v = math.cos(a) * .2, math.sin(a) * .2
    top = [(x - c - u, y - s - v, z + .22), (x + c - u, y + s - v, z + .22), (x + c + u, y + s + v, z + .22), (x - c + u, y - s + v, z + .22)]
    low = [(px, py, z) for px, py, _ in top]
    b.face(SANDY, *top)
    for i in range(4):
        b.face(SANDY, low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i])


def alarm_post(b, w, d, h, n):
    """A pole with two horns and a red lamp. The box at its foot is what you cut."""
    b.box(WIRE, -.06, -.06, -.5, .06, .06, h)
    for s in (1, -1):
        for k in range(8):
            a, c = k * math.tau / 8, (k + 1) * math.tau / 8
            x0, x1 = s * .1, s * .55
            b.face((.62, .62, .58), (x0, math.cos(a) * .07, h - .6 + math.sin(a) * .07), (x0, math.cos(c) * .07, h - .6 + math.sin(c) * .07), (x1, math.cos(c) * .27, h - .6 + math.sin(c) * .27), (x1, math.cos(a) * .27, h - .6 + math.sin(a) * .27))
    b.tube("reddoor", 0, 0, h, h + .22, .11, .08, 8)
    b.box((.62, .14, .08), -.24, .06, .9, .24, .3, 1.6)
    b.box((.80, .76, .20), -.12, .3, 1.15, .12, .312, 1.4)


def generator(b, w, d, h, n):
    """A diesel set in a steel box, with its tank. Take it out and the lights and the alarm go with it."""
    b.box(CEMENT, -w / 2, -d / 2, -1.0, w / 2, d / 2, .15)
    b.box((.60, .46, .10), -w / 2 + .3, -d / 2 + .4, .3, w * .22, d / 2 - .4, h - .5)
    for k in range(6):
        for s in (1, -1):
            y = s * (d / 2 - .4)
            b.box(GUN, -w / 2 + .8, *sorted((y, y + s * .02))[:1], .7 + k * .22, w * .1, sorted((y, y + s * .02))[1], .82 + k * .22)
    b.tube("rust", -w / 2 + 1.0, 0, h - .5, h + .6, .11, sides=7)
    b.tube((.50, .10, .07), w / 2 - .8, 0, .15, h * .62, .62, sides=12)
    b.tube("metal", w / 2 - .8, 0, h * .62, h * .68, .62, .3, 12)
    limb(b, GUN, (w / 2 - .8, 0, .5), (w * .22, 0, .5), .05, .05, 5)
    for k in range(3):
        b.box((.12, .12, .13), -w / 2 + .5 + k * .5, d / 2 - .38, .15, -w / 2 + .6 + k * .5, d / 2 + .1, .22)


def ammo_store(b, w, d, h, n):
    """A concrete box under turf with steel doors, and red drums somebody should have moved."""
    b.box(CEMENT, -w / 2 + 1.4, -d / 2 + 1.2, -1.0, w / 2 - 1.4, d / 2 - .6, h - .7)
    for (x0, x1, y0, y1) in ((-w / 2, -w / 2 + 1.4, -d / 2, d / 2 - .8), (w / 2, w / 2 - 1.4, -d / 2, d / 2 - .8)):
        b.face(GRASS, (x0, y0, 0), (x0, y1, 0), (x1, y1, h - .5), (x1, y0 + 1.2, h - .5))
        b.face(CEMENT, (x0, y1, 0), (x1, y1, 0), (x1, y1, h - .5))
    b.face(GRASS, (-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2 - 1.4, -d / 2 + 1.2, h - .5), (-w / 2 + 1.4, -d / 2 + 1.2, h - .5))
    b.face(GRASS, (-w / 2 + 1.4, -d / 2 + 1.2, h - .5), (w / 2 - 1.4, -d / 2 + 1.2, h - .5), (w / 2 - 1.4, d / 2 - .8, h - .5), (-w / 2 + 1.4, d / 2 - .8, h - .5))
    b.pane(("y", d / 2 - .6, 1), 0, .02, 2.2, 2.2, glass=(.20, .23, .22))
    b.box((.78, .66, .10), -1.1, d / 2 - .58, 2.35, 1.1, d / 2 - .5, 2.6)
    for k in range(7):
        x, y = -w / 2 + 1.9 + k % 4 * .66, d / 2 + .1 + k // 4 * .62
        b.tube(RED, x, y, 0, .9, .29, sides=10)
        b.tube((.70, .68, .64), x, y, .42, .5, .295, sides=10)
    for k in range(4):
        b.box(OLIVE, w / 2 - 3.6 + k % 2 * .9, d / 2 + .1, k // 2 * .4, w / 2 - 2.8 + k % 2 * .9, d / 2 + .7, k // 2 * .4 + .36)


def guard_post(b, w, d, h, n):
    """Where the watch sleeps: a low block with a gallery and its own water."""
    front = d / 2 - 1.8
    wall(b, STUCCO, -w / 2, w / 2, front - .25, front, -1.0, h - .6, ((-w / 2 + 1.2, -w / 2 + 2.3, .1, 2.3), (-w * .12, w * .06, 1.1, 2.2), (w / 2 - 2.6, w / 2 - 1.5, .1, 2.3)))
    b.box(STUCCO, -w / 2, -d / 2, -1.0, w / 2, front - 3.2, h - .6)
    for x in (-w / 2, w / 2 - .25):
        b.box(STUCCO, x, front - 3.2, -1.0, x + .25, front - .25, h - .6)
    b.box(CEMENT, -w / 2 - .3, -d / 2 - .3, h - .6, w / 2 + .3, d / 2, h - .35)
    b.box(CEMENT, -w / 2, front - 3.2, -.2, w / 2, d / 2, .1)
    for k in range(5):
        x = -w / 2 + .2 + k * (w - .4) / 4
        b.box(STUCCO, x - .14, d / 2 - .32, .1, x + .14, d / 2 - .04, h - .6)
    for k in range(4):          # bunks inside
        x = -w / 2 + 3.2 + k * 2.1
        for z in (.5, 1.4):
            b.box(OLIVE, x, front - 3.1, z, x + 1.9, front - 2.3, z + .14)
    b.windows(("y", -d / 2, -1), -w / 2 + .5, w / 2 - .5, 5, 1.3, 1.0, .8)
    b.tube((.05, .055, .06), -w / 4, -d / 4, h - .35, h + .9, .8, sides=10)


def field_tent(b, w, d, h, n):
    """A soldiers' tent, olive, with its sides rolled up at one corner."""
    eave, sides = h * .6, (OLIVE, (.15, .18, .12))
    for s in (1, -1):
        for lift in (0, .03):
            b.face(sides[0], (s * w / 2, -d / 2, eave + lift), (0, -d / 2, h + lift), (0, d / 2, h + lift), (s * w / 2, d / 2, eave + lift))
        b.face(sides[1], (s * w / 2, -d / 2, 0), (s * w / 2, d / 2 - (2.2 if s > 0 else 0), 0), (s * w / 2, d / 2 - (2.2 if s > 0 else 0), eave), (s * w / 2, -d / 2, eave))
        b.face(sides[1], (s * w / 2, d / 2, 0), (s * .8, d / 2, 0), (s * .8, d / 2, eave), (s * w / 2, d / 2, eave))
    for y in (-d / 2, d / 2):
        b.face(sides[1], (-w / 2, y, eave), (w / 2, y, eave), (0, y, h))
    b.face(sides[1], (-w / 2, -d / 2, 0), (w / 2, -d / 2, 0), (w / 2, -d / 2, eave), (-w / 2, -d / 2, eave))
    for k in range(3):
        b.box((.26, .28, .20), -w / 2 + .4, -d / 2 + .6 + k * 2.2, .35, -w / 2 + 1.2, -d / 2 + 2.4 + k * 2.2, .45)


def fort_breach(b, w, d, h, n):
    """A stretch where the wall came down in a storm. They have hung tin and wire across it and mean to see to it."""
    face, gap = d / 2, 2.3
    for x0, x1, top in ((-w / 2, -gap - 1.2, h - .5), (-gap - 1.2, -gap, h * .55), (gap, gap + .9, h * .68), (gap + .9, w / 2, h - .5)):
        b.box(STUCCO, x0, face - .6, -2.0, x1, face, top)
        if top == h - .5:
            b.box(COPING, x0, face - .72, h - .5, x1, face + .12, h - .3)
            coil(b, x0, x1, face - .3, h - .3)
            b.box(CEMENT, x0, -d / 2, WALK - .22, x1, face - .6, WALK)
            b.box(CEMENT, (x0 + x1) / 2 - .2, -d / 2 + .1, -2.0, (x0 + x1) / 2 + .2, -d / 2 + .5, WALK - .2)
    for k in range(17):          # what fell: low enough to climb over
        x, y, size = -gap - .8 + k * 7.1 % (gap * 2 + 1.2), face - 1.9 + k * 3.7 % 3.0, .5 + k * 5 % 4 * .16
        b.box((STUCCO, COPING, CEMENT)[k % 3], x, y, -.3, x + size, y + size * .8, size * (.3 + k % 3 * .16))
    b.box("rust", -gap + .1, face - .34, .3, -.6, face - .28, 1.7)
    for z in (.7, 1.3, 1.9):
        limb(b, WIRE, (-gap, face - .3, z), (gap, face - .3, z + .12), .015, .015, 4)
