"""The verandas of the Cigar Baron's House: turned posts and sawn brackets to the street, plain square posts round the court, turned balusters everywhere."""
import math

import numpy as np

from parts import arcades, porch
from parts.wear import stain
from shop.mesh import Model
from shop.outline import circle
from shop.solids import beam, box, lathe, plate

from .lm_houses2_cigar import BACK, FLOOR, FRONT, GREY, HX, INB, INF, INX, LOW, MINT, PB, PF, PX, TRIM, UPPER
from .lm_houses2_cigar_roof import EAVE, FALL, WIDE
from .lm_houses2_things import lattice

LINE, EDGE, POSTS = 9.05, 9.22, (3.98, 1.33)              # where the veranda's posts stand, where its floor ends
BEAM, HEAD = 4.02, 7.12                                   # the undersides of its two beams
RAIL = .86
SAWN = np.array([(0, 0), (0, -.29), (.03, -.33), (.08, -.335), (.12, -.29), (.115, -.235), (.15, -.21), (.175, -.25), (.235, -.255), (.27, -.205), (.245, -.16), (.27, -.12),
                 (.31, -.13), (.37, -.165), (.43, -.13), (.4, -.085), (.44, -.055), (.5, -.07), (.56, -.035), (.52, 0)])


def porches(m):
    veranda(m)
    steps(m)
    balcony(m)
    galleries(m)
    footing(m)


# what they are made of --------------------------------------------------------------------------------------------

def turned_post(m, x, y, z0, z1, foot=RAIL + .08, w=.17, head=.42):
    """Square as high as the rail, then turned, then square again where the brackets sit. 300 triangles."""
    h, look = w / 2, dict(tint=TRIM, vary=.03)
    box(m, "gloss", (x - h, y - h, z0), (x + h, y + h, z0 + foot), bevel=.01, hide="bt", **look)
    lathe(m, "gloss", [(h * 1.15, 0), (h * 1.43, 0), (h * .8, .07)], x, y, z0 + foot, 4, first=45, limit=30, **look)
    a, b = z0 + foot + .03, z1 - head
    line = [(.66, 0), (1., .025), (1., .045), (.6, .065), (.88, .1), (.62, .13), (.76, .17), (.64, .84), (.9, .87), (.56, .895), (.96, .93), (.62, .955), (.9, 1)]
    lathe(m, "gloss", [(h * r, a + (b - a) * t) for r, t in line], x, y, 0, 9, limit=42, **look)
    box(m, "gloss", (x - h, y - h, b), (x + h, y + h, z1), bevel=.008, hide="t", **look)
    box(m, "gloss", (x - h - .025, y - h - .025, b + .05), (x + h + .025, y + h + .025, b + .085), bevel=.006, **look)


SPINDLES = dict(near=(6, [(.029, 0), (.016, .13), (.038, .3), (.014, .66), (.03, .78), (.018, .86), (.022, 1)]),      # sides, then thickness and height
                above=(5, [(.028, 0), (.038, .3), (.014, .66), (.031, .8), (.022, 1)]), court=(5, [(.022, 0), (.036, .3), (.014, .7), (.022, 1)]))


def rail(m, a, b, high=RAIL, gap=.163, kind="near"):
    """A rail on turned balusters from a to b (x, y, z of the floor). 72 triangles a baluster where one can touch it, 40 above, 30 in the court."""
    a, b = np.array(a, float), np.array(b, float)
    for z, w, t in ((high - .02, .1, .04), (high - .07, .045, .06), (.12, .055, .06)):
        beam(m, "gloss", a + (0, 0, z), b + (0, 0, z), w, t, bevel=.006 if z > .8 else 0, cut=1.6, tint=TRIM, vary=.03)
    low, h = .15, high - .25
    (sides, line), kit = SPINDLES[kind], Model("baluster", 3)
    lathe(kit, "gloss", [(r, h * t) for r, t in line], seg=sides, limit=80, tint=TRIM)
    n = max(1, round(math.dist(a, b) / gap))
    m.place(kit, [(*(a + (b - a) * (k + .5) / n + (0, 0, low)), m.rnd(0, 60)) for k in range(n)], vary=.03)


def bracket(m, x, y, z, turn, size=1.):
    """A scroll sawn out of an inch board, in the corner between a post and the beam at z. 130 triangles."""
    with m.at(x, y, z, turn=turn, size=size):
        plate(m, "gloss", SAWN[::-1], .034, [circle(.05, 8, .1, -.1), circle(.03, 7, .235, -.062)], y=-.017, limit=60, tint=TRIM, vary=.03)


# to the street ----------------------------------------------------------------------------------------------------

def veranda(m):
    for z, under, foot in ((FLOOR, BEAM, .94), (UPPER, HEAD, RAIL + .08)):
        for x in (*POSTS, *(-v for v in POSTS)):
            turned_post(m, x, LINE, z, under, RAIL + .08 if abs(x) > 2 else foot)
            for way in (-1, 1):
                if abs(x + way * .3) < POSTS[0]:
                    bracket(m, x + way * .085, LINE, under, 0 if way > 0 else 180)
        for s in (-1, 1):
            _end(m, s, z, under)
    rail(m, (POSTS[1] - .08, LINE, UPPER), (.08 - POSTS[1], LINE, UPPER), kind="above")
    _deck_below(m, POSTS[0] + .12)
    _deck_above(m, POSTS[0] + .12)
    _beams(m, POSTS[0] + .12)


def _end(m, s, z, under):
    """The post against the wall, and the rails at one end of the veranda."""
    x = s * POSTS[0]
    turned_post(m, x, FRONT + .1, z, under)
    bracket(m, x, LINE - .085, under, -90), bracket(m, x, FRONT + .19, under, 90)
    kind = "near" if z < 1 else "above"
    rail(m, (x, FRONT + .18, z), (x, LINE - .08, z), kind=kind)
    rail(m, (x - s * .08, LINE, z), (s * (POSTS[1] + .08), LINE, z), kind=kind)


def _deck_below(m, w):
    """Grey boards with gaps, and the dark under them."""
    porch.deck(m, -w, FRONT, w, EDGE, FLOOR, "y", "gloss", GREY, .125, .036, joists=False)
    for way, z in ((1, FLOOR - .05), (-1, FLOOR - .056)):    # from above, and from between the piers
        m.quads("dark", [[(-w, FRONT, z), (w, FRONT, z), (w, EDGE - .1, z), (-w, EDGE - .1, z)][::way]], tint="umber")


def _deck_above(m, w):
    """Grey above, and below it the mint that is supposed to keep wasps away."""
    arcades.boarded(m, -w, FRONT, w, LINE + .07, UPPER, GREY, .125, "gloss", "y", up=True)
    arcades.boarded(m, -w, FRONT, w, LINE, UPPER - .05, MINT, .14, run="x")
    for x in np.linspace(-w + .3, w - .3, 13):
        beam(m, "gloss", (x, FRONT, UPPER - .13), (x, LINE - .07, UPPER - .13), .05, .15, bevel=0, hide="t", end="none", tint=MINT)
    box(m, "gloss", (-w - .02, LINE + .07, UPPER - .05), (w + .02, EDGE, UPPER - .002), bevel=.006, tint=TRIM)


def _beams(m, w):
    """Three rows of them: under each floor, and under the roof. Above that a thin wall closes the gap up to the slope."""
    for z0, z1, out, over in ((FLOOR - .24, FLOOR - .037, EDGE - .035, 0), (BEAM, UPPER - .036, LINE + .07, .04), (HEAD, HEAD + .2, LINE + .07, 0)):
        box(m, "gloss", (.14 - w, out - .14, z0), (w - .14, out, z1), bevel=.008, hide="lr", tint=TRIM)
        for s in (-1, 1):                                   # the beams at the ends take the corners, so that nothing is open under the post
            x0, x1 = sorted((s * (w + over / 2), s * (w - .14)))
            box(m, "gloss", (x0, FRONT, z0), (x1, out, z1 + over), bevel=.008, hide="k", tint=TRIM)
    high, x = EAVE - (LINE - 7.41) * FALL - .05, WIDE - .25
    for s, way in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        q = [(s * x + .008 * way, y, z) for y, z in ((FRONT, HEAD + .19), (LINE, HEAD + .19), (LINE, high), (FRONT, EAVE - .05))]
        m.quads("gloss", [q[::way]], tint=TRIM)


def steps(m):
    porch.steps(m, 2.3, FLOOR, 0, EDGE, 0, 0, "cement", "#b9b4aa", .28, .15, solid=True)
    for s in (-1, 1):
        box(m, "cement", (s * 1.28 - .12, EDGE, -.1), (s * 1.28 + .12, EDGE + .5, FLOOR - .1), bevel=.02, hide="b", tint="#c4bfb4")


def footing(m):
    """White lattice under the veranda, brick piers, and a board along the foot of the walls."""
    w = POSTS[0] + .12
    runs = [((HX, FRONT), (w, FRONT), 0), ((w, FRONT), (w, EDGE - .06), 1), ((w, EDGE - .06), (1.42, EDGE - .06), 1), ((-1.42, EDGE - .06), (-w, EDGE - .06), 1), ((-w, EDGE - .06), (-w, FRONT), 1),
            ((-w, FRONT), (-HX, FRONT), 0), ((-HX, FRONT), (-HX, BACK), 0), ((-HX, BACK), (HX, BACK), 0), ((HX, BACK), (HX, FRONT), 0)]
    inside = ((.2, -.2), (-.2, .2), (.2, 0), (0, .2), (.2, -.2), (-.2, .2), (.2, .2), (.2, .2), (.2, .2))      # how far short of its ends the dark behind each run stops
    for k, (a, b, veranda_) in enumerate(runs):
        long, top = math.dist(a, b), FLOOR - .24 if veranda_ else LOW
        with m.along(a, b):
            stops = np.linspace(inside[k][0], long - inside[k][1], 5)
            m.quads("dark", [[(x, .2, -.6), (u, .2, -.6), (u, .2, top + .06), (x, .2, top + .06)] for x, u in zip(stops, stops[1:])], tint="umber")
            lattice(m, 0, -.06, long, top, TRIM, .07, .115, .03, flat=True)
            if not veranda_:
                box(m, "gloss", (.05, -.03, LOW - .06), (long + .03, .05, LOW + .1), bevel=.008, hide="f", tint=TRIM)      # each turns the corner for the next
            for x in np.linspace(.2, long - .2, max(2, round(long / 2.6) + 1))[k != 3:]:      # the pier at each corner belongs to the wall before it
                box(m, "whitebrick", (x - .2, .01, -.6), (x + .2, .3, top + .01), bevel=.01, hide="b", tint="#cfc8ba")
                stain(m, "moss", x, -.1, .38, .45, .6, .012)


# the balcony in the sun -------------------------------------------------------------------------------------------

def balcony(m, y=.3, half=1.25, out=.98):
    """Two posts, a floor and a rail, for the best room in the house."""
    with m.at(HX, y, 0, turn=-90):                          # its front is now +y
        arcades.boarded(m, -half, 0, half, out, UPPER, GREY, .125, "gloss", up=True)
        arcades.boarded(m, -half, 0, half, out, UPPER - .05, MINT, .14)
        box(m, "gloss", (-half, out - .1, UPPER - .26), (half, out + .02, UPPER + .008), bevel=.008, tint=TRIM)
        for s in (-1, 1):
            x0, x1 = sorted((s * half, s * (half - .1)))
            box(m, "gloss", (x0, 0, UPPER - .26), (x1, out - .1, UPPER + .008), bevel=.008, hide="kf", tint=TRIM)
            turned_post(m, s * (half - .09), out - .07, -.3, UPPER - .26, 1.2)
            turned_post(m, s * (half - .09), out - .07, UPPER, UPPER + RAIL + .42, .3, .13, .1)
            lathe(m, "gloss", [(.03, 0), (.075, .05), (.08, .1), (.05, .16), (0, .18)], s * (half - .09), out - .07, UPPER + RAIL + .42, 9, limit=60, tint=TRIM)
            rail(m, (s * (half - .09), .0, UPPER), (s * (half - .09), out - .14, UPPER), kind="above")
            bracket(m, s * (half - .09) - s * .085, out - .07, UPPER - .26, 180 if s > 0 else 0)
        rail(m, (half - .16, out - .07, UPPER), (.16 - half, out - .07, UPPER), kind="above")


# round the court --------------------------------------------------------------------------------------------------

def galleries(m):
    """Plain square posts with a moulded cap, a floor upstairs, a rail of turned balusters, and a ceiling under the eaves."""
    rows = [[(x, y) for x in (PX, 1.45, -1.45, -PX)] for y in (PF, PB)] + [[(x, PF), (x, (PF + PB) / 2), (x, PB)] for x in (PX, -PX)]
    for x, y in rows[0] + rows[1] + [rows[2][1], rows[3][1]]:
        _square(m, x, y, FLOOR - .08, UPPER - .3), _square(m, x, y, UPPER, 7.42)
    for z0, z1, out, wide in ((UPPER - .3, UPPER - .04, .08, .16), (7.42, 7.68, .08, .16), (UPPER - .05, UPPER + .006, .11, .06)):
        _ring(m, out, wide, z0, z1)
    for z, tint, up in ((UPPER, GREY, True), (UPPER - .045, TRIM, False), (7.67, MINT, False)):
        _walk(m, z, tint, up)
    for a, b in _spans(rows):
        rail(m, (*a, UPPER), (*b, UPPER), gap=.18, kind="court")


def _walk(m, z, tint, up):
    """One floor or ceiling of the gallery: two long sides, two short ones between them."""
    for x0, y0, x1, y1, across in ((-INX, PF - .06, INX, INF, True), (-INX, INB, INX, PB + .06, True), (PX - .06, PB + .06, INX, PF - .06, False), (-INX, PB + .06, -PX + .06, PF - .06, False)):
        arcades.boarded(m, x0, y0, x1, y1, z, tint, .15 if up else .17, "gloss" if up else "paint", "y" if across == up else "x", up)


def _ring(m, out, wide, z0, z1):
    """Four timbers round the opening of the court, their inner faces out metres in from the line of its posts."""
    x, y0, y1 = PX - out, PB + out, PF - out
    for a, b in (((-x - wide, y1), (x + wide, y1 + wide)), ((-x - wide, y0 - wide), (x + wide, y0)), ((x, y0), (x + wide, y1)), ((-x - wide, y0), (-x, y1))):
        box(m, "gloss", (*a, z0), (*b, z1), bevel=.006, cut=1.5, hide="kf" if b[0] - a[0] < 1 else "", tint=TRIM, vary=.02)


def _spans(rows):
    """The gaps between neighbouring posts."""
    for row in rows:
        for a, b in zip(row, row[1:]):
            a, b = np.array(a), np.array(b)
            way = (b - a) / np.linalg.norm(b - a) * .08
            yield a + way, b - way


def _square(m, x, y, z0, z1):
    h = .085 if abs(x) == PX and y in (PF, PB) else .07     # the four at the corners are stouter
    box(m, "gloss", (x - h, y - h, z0), (x + h, y + h, z1), bevel=.008, hide="bt", tint=TRIM, vary=.03)
    for a, b, out in ((.13, .09, .018), (.06, 0, .035)):
        box(m, "gloss", (x - h - out, y - h - out, z1 - a), (x + h + out, y + h + out, z1 - b), bevel=0, tint=TRIM)
