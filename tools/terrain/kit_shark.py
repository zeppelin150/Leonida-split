"""Martillo, the hammerhead everyone on the island has a story about. Nose toward +Y.

Drawn about four metres long, the size of an ordinary great hammerhead, and scaled up to nearly eight
where he appears, so that the swimming shader bends him like the others.
"""
import math

from kit_wildlife import leaf

SKIN, BELLY, OLD = "tactical", "hull", "dirty"
# along the body: distance, half width, half height, height of the middle
BODY = [(-1.80, .03, .06, .02), (-1.45, .09, .11, .02), (-1.0, .17, .19, .01), (-.5, .27, .29, 0), (0, .35, .36, 0), (.45, .36, .35, 0), (.85, .30, .28, 0), (1.15, .23, .19, 0), (1.42, .17, .11, 0), (1.62, .10, .06, 0)]
# across the hammer: how far out, where its middle sits, half length, half thickness
HAMMER = [(0, 1.56, .22, .085), (.18, 1.60, .20, .075), (.40, 1.61, .17, .060), (.56, 1.57, .15, .055), (.62, 1.55, .11, .040)]
SIDES = 12


def body(b):
    ring = [(math.cos(math.tau * i / SIDES), math.sin(math.tau * i / SIDES)) for i in range(SIDES)]
    for (y0, w0, h0, z0), (y1, w1, h1, z1) in zip(BODY, BODY[1:]):
        for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
            b.face(BELLY if az + cz < -.75 else SKIN, (ax * w0, y0, z0 + az * h0), (cx * w0, y0, z0 + cz * h0), (cx * w1, y1, z1 + cz * h1), (ax * w1, y1, z1 + az * h1))


def hammer(b):
    ring = [(math.cos(math.tau * i / 8), math.sin(math.tau * i / 8)) for i in range(8)]
    for s in (1, -1):
        for (x0, y0, l0, t0), (x1, y1, l1, t1) in zip(HAMMER, HAMMER[1:]):
            for (ay, az), (cy, cz) in zip(ring, ring[1:] + ring[:1]):
                b.face(BELLY if az + cz < -.3 else SKIN, (s * x0, y0 + ay * l0, az * t0), (s * x0, y0 + cy * l0, cz * t0), (s * x1, y1 + cy * l1, cz * t1), (s * x1, y1 + ay * l1, az * t1))
        x, y, reach, thick = HAMMER[-1]
        b.face(SKIN, *[(s * x, y + a * reach, c * thick) for a, c in ring])
        b.box("yellowfish", min(s * .60, s * .645), y - .045, -.028, max(s * .60, s * .645), y + .045, .034)
        b.box("rubber", min(s * .63, s * .655), y - .014, -.022, max(s * .63, s * .655), y + .014, .028)


def fin(b, points, thick=.018, paint=SKIN):
    """A fin standing upright on the middle line, with a little thickness at the root."""
    b.face(paint, *[(thick, y, z) for y, z in points])
    b.face(paint, *[(-thick, y, z) for y, z in reversed(points)])


def fins(b):
    fin(b, [(.62, .30), (.34, .72), (.10, 1.12), (-.02, 1.20), (-.04, 1.02), (.03, .92), (-.07, .84), (-.02, .66), (.02, .34)])          # the tall one, with a bite out of it
    fin(b, [(-1.0, .17), (-1.16, .38), (-1.28, .42), (-1.26, .15)])
    fin(b, [(-1.0, -.16), (-1.18, -.36), (-1.30, -.38), (-1.24, -.12)])
    fin(b, [(-1.62, .08), (-1.98, .52), (-2.32, 1.02), (-2.44, 1.06), (-2.28, .72), (-2.06, .28), (-1.90, .06)])
    fin(b, [(-1.62, -.04), (-1.86, -.34), (-2.06, -.46), (-2.0, -.22), (-1.90, .06)])
    for s in (1, -1):
        for lift, paint in ((.012, SKIN), (-.012, BELLY)):
            leaf(b, paint, (s * .30, .78, -.10 + lift), (s * .74, .46, -.26 + lift), (s * 1.02, .16, -.36 + lift), (s * .86, .20, -.31 + lift), (s * .30, .34, -.14 + lift))
            leaf(b, paint, (s * .18, -.62, -.16 + lift), (s * .42, -.86, -.27 + lift), (s * .16, -.92, -.13 + lift))


def jaws(b):
    b.face("rubber", *[(math.cos(math.pi * k / 8) * .165, 1.16 + math.sin(math.pi * k / 8) * .17, -.168 + math.sin(math.pi * k / 8) * .055) for k in range(9)])
    for k in range(9):
        a = math.pi * (k + .5) / 9
        x, y, z = math.cos(a) * .16, 1.16 + math.sin(a) * .165, -.166 + math.sin(a) * .055
        b.face(BELLY, (x - .014, y, z), (x + .014, y, z), (x, y - .01, z - .045))
    for s in (1, -1):
        for k in range(5):
            y = 1.02 - k * .062
            b.box("rubber", min(s * .20, s * (.285 + k * .012)), y - .009, -.11, max(s * .20, s * (.285 + k * .012)), y + .009, .10)


def history(b):
    """Scars, a harpoon he never lost, and other people's fishing tackle."""
    for x, y, z, long, tilt in ((.335, .32, .13, .34, .10), (.355, .22, .06, .30, .12), (.30, -.22, .16, .26, -.08), (-.33, .30, .15, .42, .06), (-.34, -.05, .10, .24, .16), (-.26, -.55, .10, .30, .02)):
        s = 1 if x > 0 else -1
        b.face(OLD, (x + s * .012, y, z), (x + s * .012, y - long, z + tilt), (x + s * .014, y - long, z + tilt + .022), (x + s * .014, y, z + .022))
    lean = [(.05 + k * .10, -.18 - k * .16, .33 + k * .19) for k in range(6)]
    for (x0, y0, z0), (x1, y1, z1) in zip(lean, lean[1:]):
        for turn in (0, 1):
            dx, dy = (.014, 0) if turn else (0, .014)
            b.face("metal", (x0 - dx, y0 - dy, z0), (x0 + dx, y0 + dy, z0), (x1 + dx, y1 + dy, z1), (x1 - dx, y1 - dy, z1))
    x, y, z = lean[-1]
    rope = [(x, y, z), (x + .05, y - .35, z - .12), (x - .03, y - .8, z - .10), (x + .06, y - 1.25, z - .24)]
    for a, c in zip(rope, rope[1:]):
        b.face("sack", (a[0], a[1], a[2] - .012), (c[0], c[1], c[2] - .012), (c[0], c[1], c[2] + .012), (a[0], a[1], a[2] + .012))
    for s, drop in ((1, .22), (1, .30), (-1, .26)):
        b.face("metal", (s * .15, 1.17, -.17), (s * .165, 1.17, -.17), (s * .17, 1.02 - drop * .3, -.17 - drop), (s * .16, 1.02 - drop * .3, -.17 - drop))


def martillo(b, look=0):
    body(b)
    hammer(b)
    fins(b)
    jaws(b)
    history(b)
