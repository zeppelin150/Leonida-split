"""What grows at Casa Marea's feet, and the side of it that guests are not shown: the kitchen door with its bins, and the heap of sand with which paradise is being mended."""
import math

import numpy as np

from parts import fittings, lamps, planting, plants, plants_more, props, rooftop, signs, wheels
from shop.solids import box, rod

from .lm_hotels_kit import pit
from .lm_hotels_marea_plan import ARCADE, HALF, LONG, PATIO, PAV, TURN, WIDE, mitre, spot


def green(m):
    """Beds along the wings, palms in the garden, and bougainvillea on two of the arcade's piers and along its rail."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            bed(m, 8.7, LONG - PAV - .15, -HALF - 1.35, -HALF - .1, PATIO, "show")
            bed(m, LONG - PAV + .2, LONG - .3, WIDE + .12, WIDE + 1.1, 0, "yard")
            bed(m, -1., 1.1 if s < 0 else LONG - PAV - .2, HALF + .12, HALF + 1.4, 0, "yard" if s > 0 else "shade")
        plants_more.palm(m, 9.5 + s * .7, (s * .9, -.5), leaves=17, x=s * 20.5, y=-11.3, z=PATIO, turn=30 * s, plain=True)
        plants_more.palm(m, 7.6, (-s * .5, -.8), leaves=17, x=s * 23.6, y=-9.6, z=PATIO, turn=100, plain=True)
        plants_more.royal(m, 8.8, leaves=18, x=s * 4.3, y=-11.9, z=PATIO, turn=20, plain=True)
    for x, y in ((20.5, -11.3), (23.6, -9.6), (4.3, -11.9)):
        pit(m, x, y, PATIO), pit(m, -x, y, PATIO)
    pit(m, -20.3, -6.6, PATIO, .55)
    plants_more.datepalm(m, 4.2, leaves=26, x=-20.3, y=-6.6, z=PATIO, plain=True)
    with m.at(0, 0, 0):
        climb = [(-2.3, ARCADE - .1, PATIO), (-2.35, ARCADE - .14, 2.6), (-2.5, ARCADE - .2, 4.9), (-3.6, ARCADE - .1, 5.9), (-6.2, ARCADE - .1, 5.95)]
        plants.bougainvillea(m, climb, colour="magenta", thick=.38, hang=.9, plain=True)
        climb = [(13.3, ARCADE - .1, PATIO), (13.3, ARCADE - .14, 3.), (13.2, ARCADE - .2, 4.9), (14.6, ARCADE - .1, 5.9), (17.4, ARCADE - .1, 5.95)]
        plants.bougainvillea(m, climb, colour="magenta", thick=.4, hang=.9, plain=True)


def bed(m, s0, s1, t0, t1, z, mix):
    """A bed along a wing, from s0 to s1 and t0 to t1 metres in the wing's own measure, its back to the wall."""
    near = t0 > 0
    ring = [(s0, t0), (s1, t0), (s1, t1), (s0, t1)]
    x, y = spot(0, 0)
    with m.at(x, y, z, turn=-TURN):
        planting.thicket(m, ring, mix, .8, back=(0 if near else 2,), standing=.3, rim=None if z else "stones", plain=True)


def mending(m):
    """The street side of the wing at -x, x from the bend outwards. The sign has been there for two summers."""
    (ax, ay), (bx, by) = spot(mitre(HALF), HALF), spot(LONG - PAV, HALF)
    with m.along((-ax, ay), (-bx, by)):
        kitchen(m)
        closed(m)


def kitchen(m):
    """About the kitchen door: bins, a meter, a lamp, crates, and the cold room's machines on the wall."""
    props.bins(m, 11., -.55, 0, light=True)
    fittings.meter(m, 6.75, 0, 1.5, top=3.6)
    lamps.gooseneck(m, 8.2, 0, 3.35, tint="charcoal")
    rooftop.split(m, 4.5, 2.9), rooftop.split(m, 5.6, 2.9)
    for k in range(3):
        props.prop(m, "crate_plastic", 7.1 + .03 * k, -.45, .31 * k, 8 * k, tint=("royal", "red", "yellow")[k], light=True)
    fittings.conduit(m, [(6.75, 0, 3.6), (6.75, 0, 4.45), (3.6, 0, 4.45), (3.6, 0, 4.7)], r=.02, tint="#d8cba6", boxes=(2,))


def closed(m):
    """A heap of sand, a barrow, two sacks and the red sign."""
    sand(m, 4.9, -2.1, 1.55, .95)
    wheels.wheelbarrow(m, 7.1, -2.5, 0, 160, tint="#b5452c", load="sand", plain=True)
    rod(m, "varnish", (4.6, -2.2, .5), (4.2, -2.75, 1.75), .016, 5, tint="#c9a673")
    props.prop(m, "sack_cement", 6.3, -1.1, 0, 20, light=True), props.prop(m, "sack_cement", 6.15, -1.0, .14, 75, light=True)
    with m.at(3.3, -3.2, 0):
        for s in (-.5, .5):
            box(m, "bare", (s - .035, .0, -.3), (s + .035, .05, 1.5), bevel=.004, hide="b")
        with m.at(0, 0, 1.12):
            signs.lettered(m, CLOSED, 1.25, .68, tint="#a8312a", back=True)


CLOSED = (("TEMPORARILY CLOSED", "plain", "white", 0, .21, 1.1, .12), ("WHILE PARADISE", "plain", "white", 0, .07, 1.1, .09),
          ("IS BEING PLASTERED", "plain", "white", 0, -.06, 1.1, .09), ("The Management, 2 summers ago", "hand", "#f0c9b8", 0, -.24, .9, .07))


def sand(m, x, y, r, h):
    """A heap that the rain has been at: steep where it was dug, running out flat elsewhere."""
    a, t = np.linspace(0, 2 * math.pi, 25), np.linspace(1, 0, 7)
    wob = 1 + .12 * np.sin(a * 3 + 1) + .07 * np.sin(a * 5)
    wob[-1] = wob[0]
    lumps = m.dice.uniform(.9, 1.1, (7, 25))
    lumps[:, -1] = lumps[:, 0]
    p = np.stack([x + np.outer(t, np.cos(a) * wob) * r, y + np.outer(t, np.sin(a) * wob) * r * .8, h * np.outer((1 - t) ** 1.15, np.ones(25)) * lumps - .03], -1)
    m.grid("sand", p, tint="#e8d9b8")
