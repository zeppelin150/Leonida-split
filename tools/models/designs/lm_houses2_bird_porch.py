"""The porches of the Birdman's House: posts, beams, floors, rails, steps, what carries them, and the tall shutters that hang from the upper posts.

Front and back are drawn by the same functions, the back after half a turn: front is then how far out the posts stand, wall where the porch ends.
"""
import math

from parts import arcades, porch
from parts.wear import stain
from parts.windows import shutter
from shop.solids import box, floor, post, sweep

from .lm_houses2_bird import BACK, DARK, FLOOR, FRONT, GREY, POSTS, REAR, ROOM, SEA, THICK, UPPER, WALL, WHITE, X
from .lm_houses2_things import lattice, onion_lantern, wall_lantern

BEAM, CEILING = 3.66, 3.8                                 # the underside of the beam over the lower posts, and of the boards behind it
HEAD, EAVE = 6.48, 6.6                                    # the same for the upper porch, and where the eave's underside is
RAIL = .86


def porches(m):
    for turn, front, wall in ((0, FRONT, WALL), (180, -BACK, -REAR)):
        with m.at(turn=turn):
            lower(m, front, wall, turn > 0)
            upper(m, front, wall)
            corner_trim(m, front)
    belt(m)
    for side in (1, -1):
        footing(m, *(((X, BACK), (X, FRONT)) if side > 0 else ((-X, FRONT), (-X, BACK))), [.2, 1.9, 3.6, 5.6, 7.6, 9.9], .155, False)
        end_steps(m, side)
    footing(m, (X, FRONT), (-X, FRONT), [X - x for x in (5.64, 3.72, 1.14, -1.14, -3.72, -5.64)])
    footing(m, (-X, BACK), (X, BACK), [X - x for x in (5.64, 3.72, 1.14, -1.14, -3.72, -5.64)], .17)
    front_steps(m)
    front_shutters(m)
    lamps(m)


# posts and beams ------------------------------------------------------------------------------------------------

def square_post(m, x, y, z0, z1, w=THICK, plinth=.4, fine=True):
    """As plain as the captain's purse allowed: a block with its top edge planed off, a square shaft, two flat boards for a cap."""
    look, h, g = dict(tint=WHITE, vary=.025), w / 2, .034
    box(m, "gloss", (x - h - g, y - h - g, z0), (x + h + g, y + h + g, z0 + plinth), bevel=.01 * fine, hide="bt", **look)
    ring = [(x + h, y - h, z0 + plinth), (x + h, y + h, z0 + plinth), (x - h, y + h, z0 + plinth), (x - h, y - h, z0 + plinth)]
    sweep(m, "gloss", [(g, -.006), (g, 0), (0, .05)], ring, closed=True, ring_closed=False, limit=20, **look)
    box(m, "gloss", (x - h, y - h, z0 + plinth), (x + h, y + h, z1), bevel=.012 * fine, hide="bt", **look)
    for a, b, out in ((.1, .05, .022), (.05, 0, .045)):
        box(m, "gloss", (x - h - out, y - h - out, z1 - a), (x + h + out, y + h + out, z1 - b), bevel=.008 * fine, **look)


def lower(m, front, wall, plain):
    """The porch downstairs: real boards in front, painted joints behind."""
    if plain:
        arcades.boarded(m, -X, wall, X, front + .05, FLOOR, GREY, .15, "gloss", "y", up=True)
        box(m, "gloss", (-X, front + .03, FLOOR - .037), (X, front + .05, FLOOR - .002), bevel=0, hide="k", tint=GREY)
    else:
        porch.deck(m, -X, wall, X, front + .05, FLOOR, "y", "gloss", GREY, .13, .036, joists=False)
    for flip in (False, True):                            # the joints are dark, and so is the hollow under the boards
        floor(m, "dark", [(-X, wall), (X, wall), (X, front), (-X, front)], FLOOR - .06 - .01 * flip, flip=flip, cut=3.)
    for s in (-1, 1):
        box(m, "gloss", (s * X - .03 * (s > 0), wall, FLOOR - .27), (s * X + .03 * (s < 0), front, FLOOR - .037), bevel=.006, tint=WHITE)
        box(m, "gloss", (min(s * X, s * (X - .3)), wall, BEAM), (max(s * X, s * (X - .3)), front - .3, UPPER - .06), bevel=.008, hide="tfk", tint=WHITE)
        porch.rail(m, (s * POSTS[0], front - THICK - .02, FLOOR), (s * POSTS[0], wall + .05, FLOOR), high=RAIL, tint=WHITE)
    box(m, "gloss", (-X, front - .03, FLOOR - .27), (X, front, FLOOR - .037), bevel=.006, tint=WHITE)
    box(m, "gloss", (-X, front - .3, BEAM), (X, front, UPPER - .06), bevel=.008, hide="t", tint=WHITE)
    for x in POSTS:
        for s in (-1, 1):
            square_post(m, s * x, front - THICK / 2, FLOOR, BEAM, fine=not plain)
    for a, b in ((POSTS[0], POSTS[1]), (POSTS[1], POSTS[2])):
        for s in (-1, 1):
            porch.rail(m, (s * (a - THICK / 2), front - THICK / 2, FLOOR), (s * (b + THICK / 2), front - THICK / 2, FLOOR), high=RAIL, tint=WHITE)
    arcades.boarded(m, -X + .3, wall, X - .3, front - .3, CEILING, "haint", .14)


def upper(m, front, wall):
    """The porch between the corner rooms, and the two posts that stand free there."""
    arcades.boarded(m, -ROOM, wall, ROOM, front, UPPER, GREY, .13, "gloss", "y", up=True)
    arcades.boarded(m, -ROOM, wall, ROOM, front - .28, HEAD + .1, "haint", .14)
    box(m, "gloss", (-ROOM, front - .28, HEAD), (ROOM, front + .03, EAVE + .1), bevel=.008, hide="tlr", tint=WHITE)
    for s in (-1, 1):
        square_post(m, s * POSTS[2], front - .13, UPPER, HEAD, .26, .24)
        porch.rail(m, (s * ROOM, front - .13, UPPER), (s * (POSTS[2] + .13), front - .13, UPPER), high=RAIL, tint=WHITE)
    porch.rail(m, (POSTS[2] - .13, front - .13, UPPER), (-POSTS[2] + .13, front - .13, UPPER), high=RAIL, tint=WHITE)


def corner_trim(m, front):
    """Flat columns on the corners of the upper rooms, in line with the posts below them, and the board that runs over their heads."""
    look = dict(tint=WHITE, vary=.025)
    for s in (-1, 1):
        for a, b, hide in ((X - .3, X + .03, "kbt"), (ROOM - .03, ROOM + .27, "bt")):          # one sees behind the second from the porch
            x0, x1 = sorted((s * a, s * b))
            box(m, "gloss", (x0, front - .01, UPPER), (x1, front + .032, HEAD), bevel=.007, hide=hide, **look)
            box(m, "gloss", (x0 - .025, front - .01, UPPER), (x1 + .025, front + .06, UPPER + .2), bevel=.008, hide=hide[:-2], **look)
            box(m, "gloss", (x0 - .025, front - .01, HEAD - .07), (x1 + .025, front + .055, HEAD), bevel=.008, hide=hide[:-2], **look)
        x0, x1 = sorted((s * ROOM, s * X))
        box(m, "gloss", (x0, front - .01, HEAD), (x1 + .03 * (s > 0), front + .03, EAVE + .05), bevel=.006, hide="kt", **look)
        outer = sorted((s * (X - .01), s * (X + .032)))
        box(m, "gloss", (outer[0], front - .3, UPPER), (outer[1], front + .025, EAVE), bevel=.007, hide="t", **look)


def belt(m):
    """The moulding that runs round the whole house where the upper floor begins."""
    ring = [(X, BACK), (X, FRONT), (-X, FRONT), (-X, BACK)]
    sweep(m, "gloss", [(0, 0), (.02, 0), (.055, .035), (.055, .075), (.025, .1), (0, .1)], [(*p, UPPER - .1) for p in ring], closed=True, ring_closed=False, limit=30, tint=WHITE)
    for a, b in (((X, REAR), (X, WALL)), ((-X, WALL), (-X, REAR))):
        with m.along(a, b):
            box(m, "gloss", (-.02, -.03, UPPER - .34), (math.dist(a, b) + .02, 0, UPPER - .09), bevel=.006, hide="f", tint=WHITE)          # over the ends of the boards
            box(m, "gloss", (-.02, -.04, FLOOR - .27), (math.dist(a, b) + .02, 0, FLOOR), bevel=.008, hide="f", tint=WHITE)          # along the porches


def footing(m, a, b, piers, gap=.14, ends=True):
    """Brick piers under a wash of cement, and green lattice between them to keep the hens out."""
    top = FLOOR - .26
    with m.along(a, b):
        long = math.dist(a, b)
        m.quads("dark", [[(p, .3, -.6), (q, .3, -.6), (q, .3, top + .2), (p, .3, top + .2)] for p, q in zip(piers, piers[1:])], tint="umber")
        for x in piers if ends else piers[1:-1]:
            x = min(max(x, .22), long - .22)
            box(m, "whitebrick", (x - .2, .02, -.6), (x + .2, .42, top + .01), bevel=.01, hide="bt", tint="chalk")
            stain(m, "moss", x, -.1, .5, .6, .7, .015)
        for p, q in zip(piers, piers[1:]):
            lattice(m, p + .2, -.3, q - .2, top, DARK, .12, gap, flat=gap > .15)


# going up -------------------------------------------------------------------------------------------------------

def end_steps(m, side):
    """A landing as wide as the end door, and steps that run down from it along the wall, so that one can still walk past the house: towards the street on the
    sunny side, into the wild garden on the other."""
    y, far, out, top = (WALL + REAR) / 2, .85, 1.02, FLOOR - .03
    with m.at(side * X, y, 0, turn=-90 * side):              # the steps go down to its left now
        porch.deck(m, -far, .03, far, out, top, "x", "gloss", GREY, .11, .036, joists=False)
        box(m, "gloss", (-far + .01, out - .045, top - .21), (far - .01, out - .012, top - .038), bevel=.005, tint=WHITE)
        box(m, "gloss", (far - .045, .0, top - .21), (far - .012, out - .045, top - .038), bevel=.005, hide="f", tint=WHITE)
        for s in (-1, 1):
            porch.pier(m, s * .66, out - .2, -.6, top - .21, .28, "whitebrick", "chalk", cap=False)
            post(m, "gloss", s * (far - .05), out - .05, top - .2, top + .93, .09, bevel=.006, tint=WHITE), porch.plate_cap(m, s * (far - .05), out - .05, top + .93, .09, WHITE)
        porch.steps(m, out - .1, top, -far, out / 2 + .03, 0, 90, "gloss", GREY, .27, .175, rails="picket", rail_tint=WHITE)
        porch.rail(m, (-far + .1, out - .05, top), (far - .1, out - .05, top), high=.9, tint=WHITE)
        porch.rail(m, (far - .05, out - .1, top), (far - .05, .05, top), high=.9, tint=WHITE)


def front_steps(m):
    for y, turn, wide in ((FRONT + .05, 0, 1.72), (BACK - .05, 180, 1.72)):
        porch.steps(m, wide, FLOOR, 0, y, 0, turn, "gloss", GREY, .29, .175, rails="picket", rail_tint=WHITE)


# the shutters ---------------------------------------------------------------------------------------------------

def folding(m, x, way, wide, open_, fold, tint=SEA):
    """Two louvred leaves hinged to each other, and the first of them to a post. way 1: shut, they would reach to the right of x, -1 to the left."""
    high, look = HEAD - UPPER - RAIL - .05, dict(both=True, pitch=.068)
    with m.at(x, -.035, RAIL + .03, turn=-way * open_, mirror=way < 0):
        shutter(m, wide, high, tint, "louvre", **look)
        for z in (.18, high - .18):
            box(m, "iron", (-.02, -.04, z - .04), (.03, .008, z + .04), bevel=0, tint="black")
        with m.at(wide + .006, 0, 0, turn=fold):
            shutter(m, wide, high, tint, "louvre", **look)


def front_shutters(m):
    """One sees this house from far off by these: tall sea-green leaves that stand out from the upper posts at every angle the wind has left them."""
    left, mid, right = (X - ROOM + .02, X - 1.17), (X - .87, X + .87), (X + 1.17, X + ROOM - .02)
    with m.along((X, FRONT), (-X, FRONT), UPPER):
        for x, way, wide, open_, fold in ((left[0], 1, .5, 104, -152), (left[1], -1, .5, 96, 74), (mid[0], 1, .4, 88, -160), (mid[1], -1, .4, 118, -148),
                                          (right[0], 1, .5, 62, 100), (right[1], -1, .5, 92, -158)):
            folding(m, x, way, wide, open_, fold)
    with m.along((-X, BACK), (X, BACK), UPPER):
        for x, way, wide, open_, fold in ((left[0], 1, .5, 98, -160), (right[1], -1, .5, 110, -140)):
            folding(m, x, way, wide, open_, fold)


def lamps(m):
    """Ships' lanterns: over the front door, upstairs, over the kitchen steps, and beside the doors at the ends."""
    onion_lantern(m, 0, (FRONT + WALL) / 2, CEILING, .42)
    onion_lantern(m, 0, (FRONT + WALL) / 2, HEAD + .1, .3, .85, links=False)
    onion_lantern(m, 0, (BACK + REAR) / 2, CEILING, .42, .85, links=False)
    for a, b in (((X, REAR), (X, WALL)), ((-X, WALL), (-X, REAR))):
        with m.along(a, b, FLOOR):
            wall_lantern(m, (WALL - REAR) / 2 - .92, 1.7)
