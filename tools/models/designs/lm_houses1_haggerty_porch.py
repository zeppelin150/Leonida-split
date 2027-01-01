"""The plan of the Haggerty mansion, and the two floors of veranda across its front: slender posts that carry flat arches, scrolls as long as an arm under
the eaves, and upstairs a rail sawn so that the gaps between its boards make three rows of diamonds.

Lines that go round the house run from its +x side over the front to its -x side, so that what stands out from them stands out into the garden.
"""
import math

import numpy as np

from parts import porch
from parts.mouldings import tones
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, sweep

from .lm_houses1_queen_porch import decking, entablature

X0, X1, FRONT, BACK = -7., 5., .8, -6.6                        # the walls of the house
LINE = 3.1                                                      # where the posts stand
FLOOR, UPPER, EAVE = .5, 4., 7.45                               # its two floors, and the upper edge of the roof at the eaves
CAP, BEAM, SOFFIT = 6.36, 6.62, 7.28                            # upstairs: the caps of the posts, the beam they carry, the boards under the eaves
POSTS = tuple(X1 - .1 - 2.36 * k for k in range(6))             # six posts, five bays
MIDDLES = tuple((a + b) / 2 for a, b in zip(POSTS, POSTS[1:]))   # the middles of the bays, and of the openings behind them
AXIS = MIDDLES[2]                                               # the middle of the house
OVER = .62                                                      # how far the eaves hang over

WHITE, POST, BOARDS, BAND = "#ebebe6", "#e6e9ea", "#b2bfcb", "#c9d4db"
INK, HAINT, PLANK, TIN = "#3a4045", "#dbe8ea", "#a7a69f", "#dcdcd6"


def porch_line(out=0., deep=0.):
    """The line of the posts, so much further out, ending so deep in the wall."""
    return [(X1 - .1 + out, FRONT - deep), (X1 - .1 + out, LINE + out), (X0 + .1 - out, LINE + out), (X0 + .1 - out, FRONT - deep)]


def verandas(m):
    floors(m)
    foot(m)
    upper(m)
    lower(m)


# floors -------------------------------------------------------------------------------------------------------

def floors(m):
    """Grey boards to walk on, pale blue ones overhead, a blue band and a white nosing along the edge."""
    out = .12
    edge = lambda far: [(X0 + .1 - far, FRONT), (X1 - .1 + far, FRONT), (X1 - .1 + far, LINE + far), (X0 + .1 - far, LINE + far)]
    for z, ceiling in ((FLOOR, 3.58), (UPPER, BEAM + .2)):
        decking(m, edge(out), z, .11, PLANK)
        decking(m, edge(0), ceiling, .14, HAINT, True)
    nose = [(-.01, -.075), (.05, -.065), (.07, -.045), (.07, -.01), (.055, .0), (-.01, .003)]
    for z in (FLOOR, UPPER):
        sweep(m, "gloss", nose, [(*p, z) for p in porch_line(out)], ring_closed=False, limit=50, cut=2., caps="all", tint=WHITE)
    band = [(-.02, 0), (.02, 0), (.02, .28), (-.02, .28)]
    sweep(m, "gloss", band, [(*p, UPPER - .345) for p in porch_line(out)], ring_closed=False, cut=1.5, tint=BAND)
    sweep(m, "gloss", band, [(*p, FLOOR - .345) for p in porch_line(out - .02)], ring_closed=False, cut=1.5, tint=BAND)


def foot(m):
    """Brick piers under the posts, laths between them, three wide steps in the middle."""
    for x, y in [(x, LINE) for x in POSTS] + [(X1 - .1, FRONT + .1), (X0 + .1, FRONT + .1)]:
        box(m, "oldbrick", (x - .2, y - .2, -.6), (x + .2, y + .2, FLOOR - .3), bevel=.01, hide="b")
    runs = [((a - .2, LINE + .05), (b + .2, LINE + .05)) for a, b in zip(POSTS, POSTS[1:]) if a != POSTS[2]]
    for a, b in runs + [((X1 - .1, FRONT + .3), (X1 - .1, LINE - .2)), ((X0 + .1, LINE - .2), (X0 + .1, FRONT + .3))]:
        with m.along(a, b):
            porch.lattice(m, 0, .03, math.dist(a, b), FLOOR - .3, tint=WHITE, gap=.17, wide=.045)
    porch.steps(m, 2.1, FLOOR - .05, AXIS, LINE + .14, .05, stuff="gloss", tint=PLANK, going=.32, riser=.151)


# posts and what they carry --------------------------------------------------------------------------------------

def post(m, x, y, z, rail, cap, top, near=False):
    """A square foot as high as the rail, a turned shaft with a ring, a stepped cap, and a block up to the beam. near: where one can touch it."""
    with m.at(x, y, z):
        for half, a, b in ((.13, 0, .12), (.1, .12, rail), (.128, rail, rail + .05)):
            box(m, "gloss", (-half, -half, a), (half, half, b), bevel=.008 if near else .004, hide="" if a == rail else "b", tint=POST)
        lathe(m, "gloss", [(.1, rail + .05), (.1, rail + .085), (.078, rail + .13), (.068, cap - .32), (.09, cap - .3), (.09, cap - .27), (.068, cap - .25), (.08, cap - .15)],
              seg=10 if near else 8, limit=50, tint=POST)
        for half, a, b in ((.1, cap - .15, cap - .1), (.13, cap - .1, cap - .035), (.16, cap - .035, cap)):
            box(m, "gloss", (-half, -half, a), (half, half, b), tint=POST, bevel=.004 if near else 0)
        box(m, "gloss", (-.08, -.08, cap), (.08, .08, top), bevel=0, hide="tb", tint=POST)


def arch(m, x, y, z, turn, reach=.62, drop=.26):
    """Half a flat arch, sawn from a thick board: from the cap of a post at x, y up to the beam whose underside is z. turn is the way it reaches."""
    t = np.radians(np.linspace(0, 90, 7))
    bow = np.stack([.05 + (reach - .05) * (1 - np.cos(t)), -drop + (drop - .045) * np.sin(t)], -1)
    with m.at(x, y, z, turn=turn):
        plate(m, "gloss", np.concatenate([[(.07, 0), (.07, -drop)], bow + (.07, 0), [(reach + .07, 0)]]), .07, y=-.035, limit=40, tint=WHITE, vary=.02)


SCROLL = np.array([(0, 0), (0, -.64), (.045, -.66), (.085, -.62), (.085, -.54), (.11, -.45), (.18, -.37), (.28, -.315), (.38, -.28), (.46, -.235), (.5, -.16), (.49, -.07), (.46, 0)])


def scroll(m, x, y, z, turn, size=1., eyes=True):
    """A big sawn scroll against a wall, its flat top at z under the eaves, with a round eye at each end. turn is the way it looks. 110 triangles, 50 without
    the eyes."""
    with m.at(x, y, z, turn=turn, size=size):
        plate(m, "gloss", SCROLL, .12, y=-.06, limit=45, tint=WHITE, vary=.03)
        for r, a, b, n in ((.085, .395, -.15, 10), (.05, .045, -.59, 8)) if eyes else ():
            plate(m, "gloss", circle(r, n, a, b), .15, y=-.075, limit=50, tint=WHITE)


def openwork(m, a, b, z, high=.95, gap=.128, tint=WHITE):
    """A rail of flat boards from a to b, each broad and narrow by turns, under a moulded handrail; the lower rail stands on little feet. 420 triangles a metre."""
    long = math.dist(a, b)
    n = max(2, round(long / gap))
    with m.along(a, b, z):
        for lift, w, t in ((high - .022, .125, .044), (high - .065, .08, .044), (high - .105, .05, .04), (.145, .085, .07)):
            beam(m, "gloss", (0, 0, lift), (long, 0, lift), w, t, bevel=.008, cut=2., end="none", tint=tint, vary=.02)
        for x in np.linspace(.12, long - .12, max(2, round(long / .8) + 1)):
            box(m, "gloss", (x - .04, -.035, 0), (x + .04, .035, .112), bevel=0, hide="tb", tint=tint)
        _diamonds(m, (np.arange(n) + .5) * long / n, long / n, np.linspace(.18, high - .125, 7), tint)


def _diamonds(m, x, wide, z, tint, t=.011):
    """The boards of such a rail, all at once: their middles x, and the heights z where they are broad and narrow by turns."""
    half = np.where(np.arange(len(z)) % 2, .15, .488) * wide
    p = lambda s, y, k: np.stack([x[:, None] + s * half[k], np.full((len(x), len(k)), y), np.broadcast_to(z[k], (len(x), len(k)))], -1)
    low, up = np.arange(len(z) - 1), np.arange(1, len(z))
    rings = [(p(-1, -t, low), p(1, -t, low), p(1, -t, up), p(-1, -t, up)), (p(1, t, low), p(-1, t, low), p(-1, t, up), p(1, t, up)),
             (p(-1, t, low), p(-1, -t, low), p(-1, -t, up), p(-1, t, up)), (p(1, -t, low), p(1, t, low), p(1, t, up), p(1, -t, up))]
    tone = np.repeat(tones(m, tint, .03, len(x)), 4 * len(low), 0)
    for ring in rings:
        m.quads("gloss", np.stack(ring, 2), tint=tone)


# the two floors -------------------------------------------------------------------------------------------------

def bays(line=LINE):
    """Where each opening of the veranda runs from and to, and the two at its sides, which end at the house."""
    front = [((a, line), (b, line)) for a, b in zip(POSTS, POSTS[1:])]
    return [((X1 - .1, FRONT), (X1 - .1, line)), *front, ((X0 + .1, line), (X0 + .1, FRONT))]


def colonnade(m, floor, cap, beam, near):
    """Posts, half posts at the wall, and the arches between them all."""
    for x in POSTS:
        post(m, x, LINE, floor, .98, cap - floor, beam - floor, near)
    for x in (X1 - .1, X0 + .1):
        box(m, "gloss", (x - .085, FRONT - .02, floor), (x + .085, FRONT + .1, beam), bevel=.006, hide="k", tint=POST)
        box(m, "gloss", (x - .13, FRONT - .02, cap - .1), (x + .13, FRONT + .15, cap), bevel=.006, tint=POST)
    for a, b in bays():
        turn = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        for (x, y), t in ((a, turn), (b, turn + 180)):
            arch(m, x, y, beam, t)


def upper(m):
    """Upstairs: rails of diamonds, a deep white frieze, and a scroll over every post."""
    entablature(m, porch_line(), BEAM, SOFFIT - BEAM + .03, WHITE)
    colonnade(m, UPPER, CAP, BEAM, False)
    for x in POSTS:
        scroll(m, x, LINE + .11, SOFFIT, 90)
    for x, turn in ((X1 + .01, 0), (X0 - .01, 180)):
        for y in (LINE, FRONT + .1):
            scroll(m, x, y, SOFFIT, turn)
    for a, b in bays():
        way = np.subtract(b, a) / math.dist(a, b)
        openwork(m, a + way * .1, b - way * .1, UPPER)


def lower(m):
    """The ground floor is open to the garden: the same posts, plain pickets, and no rail where the steps come up."""
    entablature(m, porch_line(), 3.34, .34, WHITE)
    colonnade(m, FLOOR, 3.08, 3.34, True)
    for k, (a, b) in enumerate(bays()):
        if k != 3:
            way = np.subtract(b, a) / math.dist(a, b) * .1
            porch.rail(m, (*(a + way), FLOOR), (*(b - way), FLOOR), "picket", .92, WHITE)
