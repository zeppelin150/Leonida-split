"""A single-engined high-wing plane on floats. The nose points to +Y and the floats sit at the waterline."""
from kit_airport import fin, fuselage, propeller, slab_wing

STRIPES = [(.86, .30, .42), (.08, .52, .56), (.92, .60, .12), (.10, .24, .52)]


def seaplane(b, w, d, h, n):
    stripe, back, front, high = STRIPES[n % 4], -d * .5, d * .36, h * .52
    fuselage(b, .82, back, front, high)
    for s in (1, -1):
        b.box(stripe, s * .80 - .05, back + 1.6, high - .12, s * .80 + .05, front - .6, high + .10)
        for y in (-1.6, -.4, .8, 2.0):
            b.box("glass", s * .79 - .06, y, high + .18, s * .79 + .06, y + .8, high + .62)
        floating(b, s * 1.5, d, high)
        slab_wing(b, "hull", s * .3, s * w / 2, 1.9, 1.5, -.7, -.6, high + 1.02, high + 1.12)
        slab_wing(b, stripe, s * (w / 2 - 1.3), s * w / 2, 1.62, 1.5, -.62, -.6, high + 1.13, high + 1.15, .05)
        slab_wing(b, "hull", s * .1, s * 2.7, 1.2, .9, back + .5, back + .6, high + .3, high + .35)
        b.face("metal", (s * .8, .1, high - .3), (s * .8, .35, high - .3), (s * w * .27, .1, high + 1.0), (s * w * .27, -.15, high + 1.0))
    b.box("glass", -.62, front - 2.0, high + .40, .62, front - 1.0, high + .92)
    fin(b, stripe, back, back + 1.9, 1.7, 1.0, high + .5, h - .1)
    propeller(b, 0, front + .22, high, 1.25)


def floating(b, x, d, high):
    """One float with its struts and a little water rudder."""
    y0, y1 = -d * .36, d * .42
    for a, c, low, wide in ((y0, y0 + 1.6, .12, .30), (y0 + 1.6, y1 - 1.7, -.22, .42), (y1 - 1.7, y1, -.05, .30)):
        b.box("hull", x - wide, a, low, x + wide, c, .58)
    b.face("hull", (x - .30, y1, .58), (x + .30, y1, .58), (x, y1 + .75, .48))
    b.face("hull", (x - .30, y1, -.05), (x, y1 + .75, .48), (x + .30, y1, -.05))
    b.box("metal", x - .04, y0 - .35, -.35, x + .04, y0, .35)
    for y in (-1.5, 1.5):
        inner = .55 if x > 0 else -.55
        b.face("metal", (x, y, .55), (x, y + .16, .55), (inner, y + .16, high - .62), (inner, y, high - .62))
