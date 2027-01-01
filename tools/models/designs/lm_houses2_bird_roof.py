"""The roof of the Birdman's House: split shingles gone grey, three dormers in front and three behind, gutters, and what stands on it."""
import math

import numpy as np

from parts import roofs, rooftop, walls
from shop.mesh import unit
from shop.solids import beam, box, floor, lathe

from .lm_houses2_bird import BACK, DEEP, FRONT, MID, PLATE, RISE, SEA, WHITE, X
from .lm_houses2_bird_porch import EAVE
from .lm_houses2_openings import Light, louvred
from .lm_houses2_worn import boarded

OVER, K, LAP = .28, RISE / (DEEP / 2), .12               # how far the eave stands out, how steep the slopes are, how thick the roof is
DORMERS, FOOT = (-3.2, 0., 3.2), 7.82                    # where the dormers stand, and how high
WIDE, TALL, CROWN = 1.34, 1.52, .54                      # a dormer: its width, its wall, its gable
GREY, LEAD = "#b0b8be", "#72767a"                        # what sixty summers have made of the wood, and of the sheets round the dormers


class Shakes(roofs.Style):
    """Split shingles: small ones on the slope that faces the street, bigger ones behind."""

    def __init__(self, fine, rough, **more):
        super().__init__("shake", tint=GREY, trim=WHITE, under=WHITE, open_=False, **more)
        self.fine, self.rough = fine, rough

    def lay(self, m, corners):
        self.how = self.fine if corners[0][1] > 0 else self.rough
        super().lay(m, corners)


def roof(m):
    style = Shakes(dict(step=.235, wide=(.12, .3), thick=.009), dict(step=.32, wide=(.17, .4), thick=.01), gutter="white", thick=LAP, age=.35)
    with m.at(0, MID, 0):
        roofs.gable(m, 2 * X, DEEP, PLATE, RISE, style, OVER, .2)
        for behind in (False, True):
            with m.at(turn=180 * behind):
                _eave(m)
                for x in DORMERS:
                    _dormer(m, x, behind)
                _years(m, behind)
    for x, y, out in ((X - .1, FRONT, (0, 1)), (-X + .1, BACK, (0, -1))):
        roofs.downpipe(m, x, y + out[1] * .03, EAVE + .1, .1, out, WHITE)


def _eave(m):
    """The boards that close the eave from below, in front of the wall."""
    y = DEEP / 2
    floor(m, "gloss", [(-X - .18, y), (X + .18, y), (X + .18, y + OVER - .02), (-X - .18, y + OVER - .02)], EAVE, flip=True, tint=WHITE)
    for s in (-1, 1):
        box(m, "gloss", (min(s * X, s * (X + .2)), y - .35, EAVE - .02), (max(s * X, s * (X + .2)), y + OVER, EAVE + .2), bevel=.006, tint=WHITE)


def height(y):
    """How high the shingles lie so far from the middle of the house."""
    return PLATE + LAP + RISE - K * abs(y)


def _years(m, behind):
    """What else one finds on a slope that falls to +y: a mend that hasn't gone grey yet, moss where the dormers keep the sun off, pipes behind, and in front
    what the doves have dropped."""
    slope, at = math.degrees(math.atan(K)), lambda x, far: m.at(x, far, height(far))
    for x, far, rows, long in ((-4.1, 2.2, 2, .9), (-3.9, 1.73, 1, .5)) if behind else ((4.05, 3.4, 2, 1.45), (4.3, 2.93, 2, .8)):
        up = far - .235 * rows * math.cos(math.radians(slope))
        corners = [(x + long, far), (x, far), (x, up), (x + long, up)]
        roofs.cover(m, "shake", [(a, b, height(b) + .024) for a, b in corners], "#d9c9ab", step=.235, wide=(.12, .3), thick=.009, age=0)
    for x in DORMERS:
        for side in (-1, 1):
            with at(x + side * (WIDE / 2 + m.rnd(.2, .3)), m.rnd(3.1, 3.5)):
                rooftop.streak(m, slope, "shake", "moss", m.rnd(.5, .8), m.rnd(1.1, 1.7), .8 if behind else .55)
        with at(x + m.rnd(-.3, .3), 4.2):
            rooftop.streak(m, slope, "shake", "drip", m.rnd(.5, .9), .95, .6)
    if behind:
        for x, far, high, r in ((-4.75, 1.5, .55, .055), (1.6, .9, .42, .04)):
            with at(x, far):
                _pipe(m, high, r), rooftop.streak(m, slope, "shake", "drip", r * 6, 1., .7)
    else:
        with at(4.4, .55):
            rooftop.mess(m, 1.2, .8, slope, "shake", 1.1)


def _pipe(m, high, r):
    """A soil pipe in a collar of lead. The one in rooftop has a plate of bright tin, which on old shingles looks like a hole in the roof."""
    lathe(m, "seam", [(r * 3.4, -.14), (r * 3., .05), (r * 1.2, .12), (r * 1.02, .13)], seg=9, limit=50, tint=LEAD)
    lathe(m, "iron", [(r, -.05), (r, high), (r * .8, high), (r * .78, high - .04), (0, high - .04)], seg=9, limit=50, tint="#565b5c")


# the dormers ----------------------------------------------------------------------------------------------------

def _dormer(m, x, plain):
    """A pointed dormer with louvred shutters that are wider than its own front. It looks out to -y; the slope passes through its foot."""
    w, far, room = WIDE / 2, TALL / K, m.pick(("sheer", "dark", "gap", "lamp"))
    window = Light(.84, 1.2, louvred(SEA, .09 if plain else .07), room, WHITE, wide=.075, age=.3)
    with m.at(x, (height(0) - FOOT) / K, FOOT, turn=180):
        with m.at(-w, 0, 0):
            walls.siding(m, walls.gable(WIDE, TALL, CROWN), [window.hole(w, .2)], tint=WHITE, age=.12, cut=2.)
            for at, side in ((0, 1), (WIDE, -1)):
                walls.corner(m, at, -.05, TALL, .07, tint=WHITE, side=side)
        with m.at(0, 0, .2):
            window.draw(m)
        for a, b, tri in (((w, 0), (w, far), [(0, 0), (far, far * K), (0, TALL)]), ((-w, far), (-w, 0), [(far, 0), (far, TALL), (0, far * K)])):
            with m.along(a, b):
                boarded(m, tri, (), WHITE, .7, 2.)
        for s in (-1, 1):
            beam(m, "seam", (s * (w + .02), -.01, .012 - .01 * K), (s * (w + .02), far, TALL + .012), .07, .05, up=(0, -K, 1), bevel=0, tint=LEAD)
        box(m, "gloss", (-w, -.035, -.08), (w, .01, .15), hide="b", tint=WHITE)
        with m.at(tip=math.degrees(math.atan(K))):
            box(m, "seam", (-w - .05, -.13, .002), (w + .05, .02, .04), bevel=.004, tint=LEAD)
        _little_roof(m, w + .13, TALL - .13 * CROWN / w + .05, TALL + CROWN + .05)


def _little_roof(m, half, low, top, front=-.2):
    """Two small slopes that run back into the big one, with a strip of lead where they meet it."""
    how = dict(step=.27, wide=(.14, .32), thick=.009)
    style = Shakes(how, how, thick=.05, age=.3)
    back = lambda z: z / K
    for s in (-1, 1):
        p = [(s * half, front, low), (s * half, back(low), low), (0, back(top), top), (0, front, top)]
        p = p if s > 0 else [p[1], p[0], p[3], p[2]]
        style.lay(m, p)
        roofs.fascia(m, p[0], p[1], .12, tint=WHITE, **style.edge)
        a, b = np.array([s * half, back(low), low]), np.array([0, back(top), top])
        up, way = roofs.normal(p), unit(b - a)
        out = np.cross(way, up) * (1 if s > 0 else -1)
        out *= np.sign(out[0] * s)
        main = unit([0, -K, 1.])
        flat = np.cross(way, main)
        flat *= np.sign(flat[0] * s)
        for side, n, lift in ((flat, main, .034), (-out, up, .036)):
            foot = a + (b - a) * .05                              # it ends before the eave does, or its corner stands in the air
            q = np.array([foot + n * lift, b + n * lift, b + n * lift + side * .01, foot + n * lift + side * .08])
            q = q if np.cross(q[1] - q[0], q[2] - q[0]) @ n > 0 else q[::-1]
            m.quads("seam", [q], tint=LEAD)
        _edge_board(m, (s * half, front, low), (0, front, top), s)
    roofs.cap(m, "shake", (0, back(top), top), (0, front - .02, top), *(unit([s * (top - low) / half, 0, 1]) for s in (-1, 1)), GREY)


def _edge_board(m, a, b, side):
    """The white board up the slanting edge of a little gable, and the strip of metal over it."""
    a, b = np.array(a), np.array(b)
    way = unit(b - a)
    up = unit(np.array([0, 0, 1.]) - way * way[2])
    beam(m, "gloss", a - up * .06 - way * .02, b - up * .06 + (0, -.002 * side, 0), .03, .13, up=up, bevel=.004, tint=WHITE, vary=.03)
    beam(m, "seam", a + up * .012, b + up * .012, .08, .028, up=up, bevel=0, tint="silver")
