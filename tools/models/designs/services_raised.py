"""Two shops on stilts, as in raised_shop of kit_services.py: the floor 3.55 m up, a deck along the street with a stair at its right end, cars in the shade below.

01 sells swimwear and souvenirs under a pair of sunglasses three metres wide. 02 is a tattoo parlour with a heron of neon on its roof. What both stand on is here; each has a
file of its own for the rest.
"""
import numpy as np

from parts import porch, wear
from shop.solids import beam, box, floor

FLOOR, FRONT, BACK, SIDE = 3.55, 4., -6.6, 6.2          # the deck's upper face, and where the walls of the shop stand
EDGE, END = 7., 6.5                                     # the deck
POSTS = [(x, y) for x in (-6.1, -2.03, 2.03, 6.1) for y in (-6.6, 0., 6.6)]
STAIR = 5.6


def base(m, wood, foot, rail, style):
    """Posts into the ground, beams, joists, the boards of the deck, a railing along its edge, the stair. wood paints the posts, foot what the water has reached of them."""
    for x, y in POSTS:
        box(m, "paint", (x - .2, y - .2, 1.1), (x + .2, y + .2, 3.0), .012, cut=2., hide="b", tint=wood)
        box(m, "concrete", (x - .225, y - .225, -1.), (x + .225, y + .225, 1.1), .015, cut=2., hide="b", tint=foot)
        with m.at(x, y):
            for turn in (0, 90, 180, 270):
                with m.at(turn=turn):
                    wear.stain(m, m.pick(("drip", "blot")), 0, m.rnd(.7, 1.05), .4, m.rnd(.5, .9), .8, -.229)
    timbers(m, wood)
    porch.deck(m, -END, FRONT - .02, END, EDGE, FLOOR, "y", "dock", None, .17, .035, .008, False, False, .6)
    for a, b in (((-END, EDGE), (-END, -7.)), ((-END, -7.), (END, -7.)), ((END, -7.), (END, EDGE)), ((END, EDGE), (-END, EDGE))):
        beam(m, "gloss", (*a, FLOOR - .15), (*b, FLOOR - .15), .05, .24, cut=2., tint=rail)
    for a, b, last in (((-6.4, 6.9), (4.78, 6.9), True), ((-6.4, FRONT + .05), (-6.4, 6.9), False), ((6.42, 6.9), (6.42, FRONT + .05), True)):
        railing(m, a, b, rail, style, last)
    porch.steps(m, 1.4, FLOOR, STAIR, EDGE + .02, 0, going=.27, riser=.255, rails="plank" if style == "cable" else style, rail_tint=rail, plain=True)
    with m.at(STAIR, EDGE + 13 * .27 + .1, 0):
        box(m, "concrete", (-.85, -.3, -.3), (.85, .4, .05), .02, hide="b", tint="#aaa498")


def timbers(m, wood):
    """Beams on the posts, joists across them, and a ceiling of boards under the shop, grey from the exhausts of those who park there."""
    for y in (-6.6, 0., 6.6):
        beam(m, "paint", (-END + .1, y, 3.07), (END - .1, y, 3.07), .22, .2, cut=2.5, tint=wood)
    for x in np.arange(-6.2, 6.3, .88):
        beam(m, "bare", (x, -6.95, 3.25), (x, EDGE - .04, 3.25), .07, .16, bevel=0, cut=4., tint="#9a9184")
    floor(m, "dock", [(-END, -7.), (END, -7.), (END, FRONT), (-END, FRONT)], 3.34, flip=True, cut=2., tint="#b9b0a2")
    floor(m, "dock", [(-END, -7.), (END, -7.), (END, FRONT), (-END, FRONT)], FLOOR - .04, cut=2., tint="#b9b0a2")
    floor(m, "dock", [(-END + .03, 3.), (END - .03, 3.), (END - .03, FRONT), (-END + .03, FRONT)], 3.332, flip=True, cut=2., tint="#b9b0a2")
    beam(m, "bare", (-END + .03, FRONT + .01, 3.44), (END - .03, FRONT + .01, 3.44), .03, .2, bevel=0, cut=3., tint="#9a9184")


def railing(m, a, b, tint, style, last=True):
    """A railing with a post every two metres or so. last=False where its last post is the first of the next one."""
    a, b = np.array(a), np.array(b)
    n = max(1, round(float(np.hypot(*(b - a))) / 2.1))
    at = [a + (b - a) * k / n for k in range(n + 1)]
    for p in at if last else at[:-1]:
        box(m, "gloss", (p[0] - .045, p[1] - .045, FLOOR - .2), (p[0] + .045, p[1] + .045, FLOOR + 1.03), .006, tint=tint)
    for p, q in zip(at, at[1:]):
        way = (q - p) / np.hypot(*(q - p)) * .045
        porch.rail(m, (*(p + way), FLOOR), (*(q - way), FLOOR), style, .98, tint)


def store(m, draw, paint, trim):
    """The locked room under the back of the shop, where the stock waits for the season. draw: what draws its walls."""
    x0, x1, y0, y1 = -5.88, -2.3, -6.36, -3.
    for a, b in (((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        with m.along(a, b):
            long = float(np.hypot(a[0] - b[0], a[1] - b[1]))
            draw(m, [(0, -.3), (long, -.3), (long, 3.3), (0, 3.3)], [], paint, age=.7)
            wear.band(m, "splash", 0, long, .03, .8, .9, -.03)
            for x in (.05, long - .05):
                box(m, "gloss", (x - .062, -.072, 0), (x + .062, .03, 3.25), 0, hide="b", tint=trim)
    return x0, x1, y0, y1
