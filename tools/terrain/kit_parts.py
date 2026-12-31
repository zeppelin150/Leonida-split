"""Building blocks for our own stand-in architecture: boxes, roofs, porches, windows.

A Builder collects faces tagged with a paint name. X runs along the frontage, +Y is the
front, Z is up, and the origin sits at the middle of the base.
"""
import math


class Builder:
    def __init__(self):
        self.verts, self.faces, self.paints = [], [], []

    def face(self, paint, *points):
        base = len(self.verts)
        self.verts += points
        self.faces.append(tuple(range(base, base + len(points))))
        self.paints.append(paint)

    def box(self, paint, x0, y0, z0, x1, y1, z1, top=None):
        a, b, c, d = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
        for p, q in ((a, b), (b, c), (c, d), (d, a)):
            self.face(paint, (*p, z0), (*q, z0), (*q, z1), (*p, z1))
        self.face(top or paint, (*a, z1), (*b, z1), (*c, z1), (*d, z1))
        self.face(paint, (*d, z0), (*c, z0), (*b, z0), (*a, z0))

    def tube(self, paint, x, y, z0, z1, r0, r1=None, sides=8):
        r1 = r0 if r1 is None else r1
        ring = [(math.cos(i * math.tau / sides), math.sin(i * math.tau / sides)) for i in range(sides)]
        for i in range(sides):
            (ax, ay), (bx, by) = ring[i], ring[(i + 1) % sides]
            self.face(paint, (x + ax * r0, y + ay * r0, z0), (x + bx * r0, y + by * r0, z0), (x + bx * r1, y + by * r1, z1), (x + ax * r1, y + ay * r1, z1))
        self.face(paint, *[(x + a * r1, y + b * r1, z1) for a, b in ring])

    def gable(self, roof, wall, x0, y0, x1, y1, z0, z1, along="x", over=0.45):
        """A pitched roof with its ridge along x or y, eaves hanging over."""
        flip = along == "y"
        if flip:
            x0, y0, x1, y1 = y0, x0, y1, x1

        def at(x, y, z):
            return (y, x, z) if flip else (x, y, z)
        mid, drop = (y0 + y1) / 2, (z1 - z0) * over * 2 / (y1 - y0)
        for side, wide in ((y0, -over), (y1, over)):
            for lift in (0, 0.14):
                self.face(roof, at(x0 - over, side + wide, z0 - drop + lift), at(x1 + over, side + wide, z0 - drop + lift),
                          at(x1 + over, mid, z1 + lift), at(x0 - over, mid, z1 + lift))
        for x in (x0, x1):
            self.face(wall, at(x, y0, z0), at(x, y1, z0), at(x, mid, z1))
        for x in (x0 - over, x1 + over):
            for side, wide in ((y0, -over), (y1, over)):
                low = z0 - drop
                self.face("trim", at(x, side + wide, low), at(x, side + wide, low + .14), at(x, mid, z1 + .14), at(x, mid, z1))

    def hip(self, roof, x0, y0, x1, y1, z0, z1, over=0.5):
        x0, y0, x1, y1 = x0 - over, y0 - over, x1 + over, y1 + over
        inset = min(x1 - x0, y1 - y0) / 2
        if x1 - x0 >= y1 - y0:
            r0, r1 = (x0 + inset, (y0 + y1) / 2, z1), (x1 - inset, (y0 + y1) / 2, z1)
        else:
            r0, r1 = ((x0 + x1) / 2, y0 + inset, z1), ((x0 + x1) / 2, y1 - inset, z1)
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        wide = x1 - x0 >= y1 - y0
        for face in (((a, b, r1, r0), (c, d, r0, r1), (b, c, r1), (d, a, r0)) if wide else ((b, c, r1, r0), (d, a, r0, r1), (a, b, r0), (c, d, r1))):
            self.face(roof, *face)
        self.box("trim", x0, y0, z0 - .18, x1, y1, z0)

    def pane(self, wall, at, low, wide, tall, shutter=None, glass="glass"):
        """A framed window or door on a wall given as (axis, position, outward sign)."""
        axis, spot, sign = wall

        def slab(paint, u0, u1, z0, z1, deep):
            lo, hi = sorted((spot, spot + sign * deep))
            self.box(paint, *((u0, lo, z0, u1, hi, z1) if axis == "y" else (lo, u0, z0, hi, u1, z1)))
        slab("trim", at - wide / 2 - .1, at + wide / 2 + .1, low - .1, low + tall + .12, .05)
        slab(glass, at - wide / 2, at + wide / 2, low, low + tall, .08)
        if shutter:
            for s in (-1, 1):
                mid = at + s * (wide * .75 + .12)
                slab(shutter, mid - wide / 4, mid + wide / 4, low, low + tall, .09)

    def windows(self, wall, u0, u1, count, low, wide=.95, tall=1.45, shutter=None, skip=()):
        gap = (u1 - u0) / count
        for i in range(count):
            if i not in skip:
                self.pane(wall, u0 + gap * (i + .5), low, wide, tall, shutter)

    def railing(self, x0, y0, x1, y1, z, tall=.95):
        length = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, round(length / .45))
        thin = .035
        for h in (tall, .16):
            self.box("trim", min(x0, x1) - thin, min(y0, y1) - thin, z + h - .05, max(x0, x1) + thin, max(y0, y1) + thin, z + h)
        for i in range(steps + 1):
            x, y = x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps
            self.box("trim", x - .02, y - .02, z, x + .02, y + .02, z + tall)

    def porch(self, x0, x1, y0, y1, floor, top, posts, rail=True, door=0.0):
        """A deck with posts along its front edge, open in front of the door."""
        self.box("deck", x0, y0, floor - .15, x1, y1, floor)
        for i in range(posts):
            x = x0 + .12 + (x1 - x0 - .24) * i / (posts - 1)
            self.box("trim", x - .08, y1 - .2, floor, x + .08, y1 - .04, top)
        if rail:
            self.railing(x0 + .1, y1 - .12, door - .8, y1 - .12, floor)
            self.railing(door + .8, y1 - .12, x1 - .1, y1 - .12, floor)

    def lean(self, roof, x0, x1, back, front, high, low):
        """A single sloping roof from the wall down to the front edge."""
        for lift in (0, .1):
            self.face(roof, (x0, back, high + lift), (x1, back, high + lift), (x1, front, low + lift), (x0, front, low + lift))
        self.box("trim", x0, front - .06, low - .1, x1, front, low + .1)

    def steps(self, x, y, top, wide=1.4):
        count = max(1, round(top / .2))
        for i in range(count):
            self.box("concrete", x - wide / 2, y + i * .3, -.4, x + wide / 2, y + (i + 1) * .3, top - (i + 1) * top / (count + 1))
