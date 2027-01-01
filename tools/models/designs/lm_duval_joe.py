"""Soggy Joe's from the street: white-painted brick between red brick piers on a corner, a word of the name in every bay with neon bent along its letters,
louvred doors folded back all along both streets. The awning is in lm_duval_joe_awning.py, the bar itself in lm_duval_joe_hall.py, the roof and the yard
in lm_duval_joe_yard.py.

The main street runs along +y and the side street along +x. In a wall's frame u runs left to right as you stand before it: along the front from the corner,
along the side street from the yard to the corner.
"""
import numpy as np

from parts import fittings, fountains
from parts.arcades import Segment
from parts.doors import field
from parts.walls import reveals, slab
from parts.wear import band, free, patches, stain
from shop import letters as writing
from shop.letters import lay, moved, shapes
from shop.solids import beam, box, floor, panel, plate, sweep, tube

from .lm_duval_bits import OUT, case, coat, follow, lit, louvred, tall

SIDE, WEST, FRONT, YARD, EDGE = 9.6, -9.6, 9., -10.9, 11.          # the walls on the two streets and the alley, where the yard ends, the kerb
PAVE, FLOOR, FOOT, TOP, ROOF, DEEP = .09, .17, 1.04, 6.15, 5.72, .3
WHITE, BLACK, DARK, RED = "#e9e6dc", "#25272b", "#1f2b27", "#f6bfa6"


def bays(long, count, pier):
    """Left and right of every bay between piers of one width, the first and the last of them at the ends."""
    step = (long - pier) / count
    return [(k * step + pier, (k + 1) * step) for k in range(count)]


PIER, NARROW = .78, .62
MAIN, LANE = bays(SIDE - WEST, 3, PIER), bays(FRONT - YARD, 5, NARROW)
BACK = YARD + LANE[0][1]                                            # the bar is four bays of the side street deep; the fifth is the wall of its yard
DOORS = [a + 1.02 + 1.62 for a, _ in MAIN]                          # the middles of the three doorways on the main street
GATES = [(a + b) / 2 for a, b in LANE]


def outside(m):
    """Both street fronts, the blind wall on the alley, the back, and the black band that ties them together at the top."""
    main_street(m)
    side_street(m)
    with m.along((WEST, FRONT), (WEST, BACK)):
        alley_side(m, FRONT - BACK)
    with m.along((WEST, BACK), (SIDE, BACK)):
        skin(m, SIDE - WEST, TOP, (), .9, much=.2, busy=[(0, 3.6, 15, 5.7)])
        for word, x, wide, left in (("HIELO", 8.6, 4.5, .87), ("ICE", 13.1, 2.2, .8)):                    # what was sold here before beer
            writing.flat(m, "wallpaint", [("#7e96a3", moved(lay(word, "slab", fit=(wide, 1.15)), x, 4.75))], -.0055, fade=left)
    crown(m)


def skin(m, long, high, holes, age, x0=0., left=.8, much=0., busy=(), gaps=None):
    """Brick under many coats of white, black as high as a man's waist, with what the rain has done to it. Every hole that reaches below the waist runs down to the ground.
    left: how much of the last coat is still on; much: how much of all the coats is gone down to the red, but not where the wall is busy; gaps: the holes' true outlines."""
    shape = slab(long, high - FOOT, FOOT) + (x0, 0)
    panel(m, "whitebrick", shape, holes, cut=1.1, tint=WHITE)
    coat(m, shape, [slab(h[2] - h[0], h[3] - h[1], h[1]) + (h[0], 0) for h in holes] if gaps is None else gaps, left, WHITE)
    for a, b in free(x0, x0 + long, [(h[0], h[2]) for h in holes if h[1] < FOOT]):
        box(m, "whitebrick", (a - .004, -.03, -.6), (b + .004, DEEP, FOOT), bevel=.008, cut=.9, hide="fb", tint=BLACK)
        band(m, "splash", a, b, PAVE, .5, .5, y=-.031)
        stain(m, "drip", float(np.clip(m.rnd(a, b), min(a + .25, (a + b) / 2), max(b - .25, (a + b) / 2))), FOOT, min(.5, b - a), .8, .4, -.031)
    band(m, "streaks", x0, x0 + long, high, 1.5, .3 + age * .5, holes=holes)
    for _ in range(round(long * age * .6)):                            # down from the nails of the gutter board
        stain(m, "rustrun", x0 + m.rnd(.3, long - .3), high + .02, m.rnd(.12, .3), m.rnd(.3, .8), m.rnd(.4, .8), -.001)
    if much:
        patches(m, "spall", x0, x0 + long, FOOT, high - .02, much, holes=[*holes, *busy], cut=.5, big=1.)


def alley_side(m, long):
    """The side nobody was meant to look at: windows of the ice house that stood here first, long since walled up, and white paint that lets go of the brick."""
    shut = [(x - .6, 1.5, x + .6, 3.3) for x in (2.15, 5.9, 9.95, 14.5)]
    skin(m, long, TOP, shut, .5, left=.76, much=.24, busy=[(2.3, 4.1, 10.1, 5.4)])
    for k, (x0, z0, x1, z1) in enumerate(shut):
        new = k == 2                                                   # this one came later, and nobody has painted it since
        reveals(m, [(x0, z0, x1, z1)], .07, "whitebrick", WHITE)
        panel(m, "redbrick" if new else "whitebrick", slab(x1 - x0, z1 - z0, z0) + (x0, 0), y=.07, cut=.9, tint="#e9c9b8" if new else WHITE)
        if not new:
            coat(m, slab(x1 - x0, z1 - z0, z0) + (x0, 0), left=.68, tint=WHITE, y=.0684)
        box(m, "concrete", (x0 - .1, -.06, z0 - .13), (x1 + .1, .01, z0), bevel=.012, hide="f", tint="#d8d3c6"), box(m, "concrete", (x0 - .14, -.025, z1 - .002), (x1 + .14, .01, z1 + .2), bevel=.008, hide="f", tint="#d8d3c6")
        for x in (x0 - .04, x1 + .04):
            stain(m, "drip", x, z0 - .06, .2, m.rnd(.3, .42), .7)


# the piers and the band ---------------------------------------------------------------------------------------------

def pier(m, a, b, top=TOP, back=.4, urn=.0, plain=False):
    """A brick pier standing out of the wall from a to b: a black foot, and over the black band a block that carries an urn. 250 triangles and the urn."""
    box(m, "whitebrick", (a - .012, -.125, -.6), (b + .012, back, FOOT + .02), bevel=.01, cut=.9, hide="b", tint=BLACK)
    box(m, "brick", (a, -.11, FOOT + .02), (b, back, top + .02), bevel=.008, cut=.7, hide="b", tint=RED)          # from the roof one sees the strip of its top that the board leaves bare
    with m.at((a + b) / 2, -.112, 0):
        half = (b - a) / 2
        band(m, "streaks", -half, half, top, 1.1, .7), band(m, "splash", -half, half, PAVE, .6, .6, y=-.014)
    if urn:
        block(m, a, b, top + .2, back, urn, plain)


def block(m, a, b, z, back, urn, plain=False, high=.4):
    """What stands on the black band over a pier: a few courses of brick, a wider one, and a white urn with ribs."""
    for grow, z0, z1 in ((0., z, z + high), (.045, z + high * .55, z + high * .76), (.02, z + high, z + high + .05)):
        box(m, "brick", (a + .02 - grow, -.09 - grow, z0), (b - .02 + grow, back - .05 + grow, z1), bevel=.008, hide="b" if not grow else "", tint=RED)
    fountains.urn(m, (a + b) / 2, (back - .14) / 2, z + high + .05, urn, tint=WHITE, band_="egg", plain=plain)


def crown(m):
    """The black gutter board round the top, and the inner side of the parapet behind it."""
    line = [(-.303, 0), (.125, 0), (.125, .045), (.15, .06), (.15, .15), (.175, .165), (.175, .2), (-.303, .215)]
    path = [(SIDE, BACK), (SIDE, FRONT), (WEST, FRONT), (WEST, BACK)]
    sweep(m, "seam", line, [(x, y, TOP) for x, y in path], closed=True, cut=1.1, tint=BLACK, vary=.02)
    for a, b in zip(path, path[1:] + path[:1]):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            panel(m, "stucco", slab(long - .6, TOP - ROOF, ROOF) + (.3, 0), y=.3, flip=True, cut=1.2, tint="chalk")
            band(m, "streaks", 0, long, TOP + .05, .9, .55, y=-.002)
            patches(m, "rustspots", 0, long, TOP + .05, TOP + .2, .38, y=-.178, cut=.35)


# the main street ------------------------------------------------------------------------------------------------------

def main_street(m):
    """Three bays. The name stands over the awning, and under it every strip of wall says what is to be had inside."""
    w, h = 3.24, 3.42
    with m.along((SIDE, FRONT), (WEST, FRONT)):
        holes = [(x - w / 2, -.6, x + w / 2, h) for x in DOORS]
        skin(m, SIDE - WEST, TOP, holes, .35, left=.86)
        pier(m, -.11, PIER, back=NARROW, urn=.7)
        for a, b in zip([b for _, b in MAIN], [a for a, _ in MAIN[1:]] + [SIDE - WEST + .006]):
            pier(m, a, b, urn=.7)
        for x, word in zip(DOORS, ("SOGGY", "JOE'S", "BAR")):
            lit(m, word, x + .05, 5.13, .9, fat=.072, ink="#7d1d1a", left=.99, fit=(4.5, .9), space=.18, r=.008)
        for x, fold in zip(DOORS, (84, 78, -152)):
            with m.at(x, 0, 0):
                doorway(m, w, h, fold)
        said(m)


def said(m):
    """The strips of wall between doors and piers: a word written downwards on each, Joe himself on one, menus in their cases on the piers."""
    (a, b), (c, d), (e, f) = MAIN
    for x, text in ((a + .6, "ENTERTAINMENT"), (b - .62, "PIÑA COLADAS"), (c + .55, "DRAFT BEER"), (d - .6, "COCKTAILS"), (f - .55, "ENTERTAINMENT")):
        tall(m, text, x, FOOT + .1, 3.3, .25, font="block", left=.96)
    joe(m, e + .53, FOOT + .06)
    for (x, _), piece in zip(MAIN[1:], ("bar_menu", "poster_music")):
        case(m, piece, x - PIER / 2, 1.34, y=-.11, stuff="gloss", tint="#a8702c")
    case(m, "catch_menu", f + PIER / 2, 1.34, y=-.11, stuff="gloss", tint="#a8702c")


# Joe as a sign painter who owed him money saw him: a sou'wester, a nose, a moustache, a mug, and water running off all of it
JOE = ("black/! 8 99 92 99 92 82 64 82 54 76 54 82 8 82; cream/! 10 97.6 90 97.6 90 83.4 63.4 83.4 55.4 78.6 55.4 83.4 10 83.4;"
       "sky 2 2 2 2 20 5 50 4 84 6 98 2 98 2 80 -1 50 0 20 -1; white 20 2 44 3 70 2.4 44 1.2;"
       "navy 30 30 30 30 27 14 30 5 30 5 45 5 45 5 46 22 46 22 50 24 54 22 54 22 56 5 56 5 71 5 71 5 73 14 70 30 70 30;"
       "black 24 7 24 7 46 7 46 7 46 2 46 2 22 2 22 2; black 55 7 55 7 76 7 76 7 78 2 78 2 55 2 55 2;"
       "white 28 30 28 30 22 40 26 52 50 56 74 52 78 40 72 30 72 30 50 27; royal 22.6 42 24 46 50 49 76 46 77.4 42 50 45; royal 24.6 34 23 37.6 50 40.6 77 37.6 75.4 34 50 37;"
       "white 27 52 27 52 14 46 8 38 14 34 14 34 24 40 32 46; conch 10 39 16 37 15 31 8 32; white 73 52 73 52 86 46 94 52 88 56 88 56 82 53 76 56;"
       "butter/! 84 52 98 52 97 66 85 66; white 83 65 82 69 88 71 95 71 100 69 99 65 91 66; conch 84 58 90 60 91 55 86 53;"
       "conch 34 54 32 63 50 70 68 63 66 54 50 50; coral 42 62 50 65.4 58 62 56 57.4 50 56 44 57.4; brown 34 56 42 58.4 50 57 58 58.4 66 56 60 53 50 55 40 53;"
       "white/o 41 64.4 2.6 10; white/o 59 64.4 2.6 10; black/o 41.8 64 1.1 8; black/o 58.2 64 1.1 8;"
       "yellow 22 65 22 65 34 70 36 77 50 80.6 64 77 66 70 78 65 78 65 64 65.4 50 69 36 65.4; mustard 34 70 34 70 50 73.4 66 70 66 70 65 72 50 75.4 35 72;"
       "sky 18 60 16.6 57 18 55 19.4 57; sky 81 60 79.6 57 81 55 82.4 57; sky 12 29 10.6 26 12 24 13.4 26; sky 50 54 48.6 51 50 49 51.4 51; sky 90 46 88.6 43 90 41 91.4 43")


def joe(m, x, z, wide=.94, high=2.05):
    """The man himself, painted on the wall, telling you how it is."""
    figure = [(p, [[q * (wide, high) for q in word] for word in letters]) for p, letters in shapes(JOE)]
    words = [("black", moved(lay(text, "hand", fit=(.7, .11)), 0, high * v)) for text, v in (("YOU CAN'T GET DRY", .95), ("AT SOGGY JOE'S", .877))]
    writing.flat(m, "wallpaint", [(p, moved(q, x, z)) for p, q in figure + words], -.0055, fade=.97)


def doorway(m, w, h, fold, head=2.44, side=.5):
    """A wide white frame with a narrow dark light on either side, a row of panes over it, and louvred leaves folded back two and two. fold is how far in the
    leaves are turned; below 0 they stand open to the street. 3,000 triangles."""
    half, y, post = w / 2, .13, w / 2 - side + .045
    box(m, "concrete", (-half, -.3, -.6), (half, DEEP, FLOOR), bevel=.012, hide="b")
    box(m, "concrete", (-half - .01, -.312, .02), (half + .01, -.2, FLOOR + .005), bevel=.008, hide="bf", tint="yellow")
    patches(m, "chips", -half, half, .02, FLOOR, .35, y=-.314, tint="grey", cut=.3)
    reveals(m, [(-half, FLOOR, half, h)], DEEP, "gloss", WHITE, sides="lrt")
    look = dict(up=OUT, bevel=.006, tint=WHITE, cut=2.)
    for s in (-1, 1):
        for x in (s * (half - .045), s * post):
            beam(m, "gloss", (x, y, FLOOR), (x, y, head + .1), .09, .12, **look)
        _sidelight(m, *sorted((s * (half - .09), s * (post + .045))), head, y)
        leaves(m, s, post - .05, head, y, fold)
    beam(m, "gloss", (-half, y - .01, head + .08), (half, y - .01, head + .08), .17, .15, **look)
    _transom(m, half, head + .165, h, y)


def _sidelight(m, a, b, head, y):
    """A panel, and above it a slit of dark glass in a white board."""
    mid, slit = (a + b) / 2, .085
    hole = (mid - slit, 1.02, mid + slit, head - .22)
    panel(m, "gloss", slab(b - a, head - FLOOR, FLOOR) + (a, 0), [hole], y=y, cut=1.5, tint=WHITE)
    panel(m, "gloss", slab(b - a, head - FLOOR, FLOOR) + (a, 0), [hole], y=y + .03, cut=1.5, flip=True, tint=WHITE)
    m.quads("glass", [[(hole[0], y + .015, hole[1]), (hole[2], y + .015, hole[1]), (hole[2], y + .015, hole[3]), (hole[0], y + .015, hole[3])]], tint=(.05, .07, .07), fade=.82)
    with m.at(0, y, 0):
        reveals(m, [hole], .03, "gloss", WHITE)
    with m.at(0, y - .004, 0):
        field(m, _Paint(WHITE), a + .05, FLOOR + .12, b - .05, .88)
    for u0, v0, u1, v1 in ((hole[0], hole[1], hole[2], hole[1]), (hole[0], hole[3], hole[2], hole[3]), (hole[0], hole[1], hole[0], hole[3]), (hole[2], hole[1], hole[2], hole[3])):
        beam(m, "gloss", (u0, y - .004, v0), (u1, y - .004, v1), .03, .02, up=OUT, bevel=.004, tint=WHITE)


class _Paint:
    """What a panel wants to know of the door it is in."""
    def __init__(self, tint):
        self.tint = tint


def leaves(m, s, hinge, head, y, fold):
    """Two louvred leaves on the side s of a doorway, hinged to each other: folded into the room like a fan, or flat back against the wall outside."""
    wide, high = hinge / 2 - .01, head - FLOOR - .05
    with m.at(s * hinge, y, FLOOR + .025, turn=-s * fold, mirror=s > 0):
        louvred(m, wide, high, WHITE)
        if fold > 0:
            with m.at(wide + .012, .05, 0, turn=180 - m.rnd(5, 12)):
                louvred(m, wide, high, WHITE)


def _transom(m, half, z0, z1, y):
    """Dark painted lights over a doorway, with the lamps and the tubes of the bar showing through."""
    look = dict(up=OUT, bevel=.004, tint=DARK)
    for z in (z0 + .03, z1 - .03):
        beam(m, "gloss", (-half, y, z), (half, y, z), .06, .07, **look)
    for x in np.linspace(-half + .03, half - .03, 5):
        beam(m, "gloss", (x, y, z0), (x, y, z1), .05, .06, **look)
    m.quads("glass", [[(-half, y, z0), (half, y, z0), (half, y, z1), (-half, y, z1)]], tint=(.06, .1, .09), fade=.72)


# the side street --------------------------------------------------------------------------------------------------------

ARCH = dict(w=2.3, h=3.32, spring=2.78)


def side_street(m):
    """Five flat arches with black fanlights. Three stand open to the bar, one is the store's, and the last leads through a lower wall into the yard."""
    u = [Segment(stuff="whitebrick", tint=WHITE, deep=DEEP + .001, steps=10, **ARCH) for _ in LANE]
    holes, step, half = [a.hole(x, 0) for a, x in zip(u, GATES)], LANE[0][1], ARCH["w"] / 2
    arches = [np.concatenate([[(half, 0)], a.line(0.), [(-half, 0)]]) + (x, 0) for a, x in zip(u, GATES)]
    with m.along((SIDE, YARD), (SIDE, FRONT)):
        skin(m, FRONT - BACK, TOP, holes[1:], .6, step, gaps=arches[1:], much=.1, busy=[(x - 1.5, 4.4, x + 1.5, 5.5) for x in GATES[1:]])
        skin(m, step, 4.15, holes[:1], .9, left=.72, gaps=arches[:1], much=.25)
        for k, (a, x) in enumerate(zip(u, GATES)):
            with m.at(x, 0, 0):
                a.draw(m)
                gate(m, a, (0, 0, 118, 104, 97)[k], both=k != 1)
        for k in range(1, 5):
            pier(m, k * step - .006 * (k == 1), k * step + NARROW, back=.62 if k == 1 else .41, urn=.62, plain=k < 3)
        low_end(m)
        over_the_gates(m)


def over_the_gates(m):
    """A lamp over each arch of the bar, the yard having its own, and the name once more, in plain black letters this time."""
    for x in GATES[1:]:
        fittings.gooseneck(m, x, 0, ARCH["h"] + .42, reach=.36, r=.13, tint="black", age=.5)
    for x, word in zip(GATES[1:], ("SOGGY", "JOE'S", "BAR")):
        lit(m, word, x, 4.98, .8, fat=.058, ink="#2c2e33", edge="#54565b", colour=None, fit=(2.66, .84), left=.97)


def low_end(m):
    """The pier at the end of the yard wall, and that wall's coping, which is seen from both sides."""
    pier(m, 0, NARROW, 4.15, .4)
    sweep(m, "concrete", [(-.46, 0), (.16, 0), (.16, .07), (-.15, .13), (-.46, .07)], [(-.004, 0, 4.15), (LANE[0][1], 0, 4.15)], cut=.9, tint=BLACK)
    hole = [(GATES[0] - ARCH["w"] / 2, -.6, GATES[0] + ARCH["w"] / 2, ARCH["h"])]
    panel(m, "whitebrick", slab(LANE[0][1], 4.75, -.6), hole, y=DEEP, flip=True, cut=.8, tint="#cfcabd")
    half = LANE[0][1] / 2
    with m.at(half, DEEP, 0, turn=180):
        back = [(half - hole[0][2], -.6, half - hole[0][0], hole[0][3])]
        band(m, "streaks", -half, half, 4.15, 1.4, .8, holes=back), band(m, "splash", -half, half, .02, .7, .8, holes=back)


def gate(m, u, ajar, head=2.46, side=.34, both=True):
    """What fills an arch on the side street: white louvred leaves between narrow lights, a black fanlight behind iron rays, a raised band."""
    half, y, post = u.w / 2, .16, u.w / 2 - side + .04
    look = dict(up=OUT, bevel=.006, tint=WHITE, cut=2.)
    box(m, "concrete", (-half, -.12, -.6), (half, DEEP, FLOOR - .01), bevel=.01, hide="b", tint="#b1a999")
    for s in (-1, 1):
        for x in (s * (half - .04), s * post):
            beam(m, "gloss", (x, y, FLOOR), (x, y, head + .05), .08, .1, **look)
        _sidelight(m, *sorted((s * (half - .08), s * (post + .04))), head, y)
        with m.at(s * (post - .045), y + .03 * (ajar > 0), FLOOR + .025, turn=-s * (ajar + m.rnd(-6, 6) * (ajar > 0)), mirror=s > 0):
            louvred(m, post - .05, head - FLOOR - .05, WHITE, both, .1)
    beam(m, "gloss", (-half, y - .01, head + .06), (half, y - .01, head + .06), .13, .13, **look)
    fanlight(m, u, head + .131, y)
    follow(m, lambda by: u.line(by), "smooth", [(0., .0), (.0, -.03), (.03, -.045), (.1, -.045), (.13, -.02), (.13, .0)], WHITE)
    for s in (-1, 1):
        box(m, "smooth", (s * (half + .1) - .1, -.05, u.spring - .09), (s * (half + .1) + .1, 0, u.spring + .03), bevel=.01, hide="f", tint=WHITE)


def fanlight(m, u, z0, y):
    """Black glass under an arch, seven iron rays over it and two hoops across them. 420 triangles."""
    line = u.line(-.04)
    line = line[line[:, 1] > z0]
    shape = np.concatenate([[(-u.w / 2 + .04, z0), (u.w / 2 - .04, z0)], line])
    plate(m, "gloss", np.concatenate([[(-u.w / 2, z0 - .02), (u.w / 2, z0 - .02)], u.line(0.)]), .06, holes=[shape], y=y - .02, tint=BLACK)
    writing.flat(m, "glass", [((.04, .06, .06), [[shape]])], y + .01, fade=.86)
    for a in np.radians(np.linspace(14, 166, 7)):
        way = np.array([np.cos(a), np.sin(a)])
        far = min((z1 - z0) / max(way[1], 1e-6) for z1 in (u.h - .05,))
        far = min(far, (u.w / 2 - .05) / max(abs(way[0]), 1e-6))
        end = way * far * .97 + (0, z0)
        beam(m, "iron", (way[0] * .1, y - .04, z0 + way[1] * .1), (end[0], y - .04, end[1]), .018, .01, up=OUT, bevel=0, tint="black")
    for share in (.42, .74):
        t = np.radians(np.linspace(4, 176, 11))
        tube(m, "iron", np.stack([np.cos(t) * u.w / 2 * share, 0 * t + y - .045, z0 + np.sin(t) * (u.h - z0) * share], -1), .008, 4, end="none", tint="black")


# the ground -----------------------------------------------------------------------------------------------------------------

def pavement(m):
    """Concrete slabs along the main street, red brick along the side street, and the kerb that turns the corner, its paint worn off by tyres."""
    bow = [(SIDE - .1 + 1.5 * np.cos(a), FRONT + .5 + 1.5 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 7)]
    kerb = [(EDGE, YARD - .1), *bow, (-EDGE, EDGE)]
    sweep(m, "concrete", [(-.24, -.3), (0., -.6), (0., PAVE - .03), (-.03, PAVE), (-.24, PAVE)], [(x, y, 0) for x, y in kerb], ring_closed=False, caps="all", cut=1.2, tint="#c9c6bd", vary=.04)
    corner = kerb[1:9]
    sweep(m, "concrete", [(0.004, -.02), (0.004, PAVE - .028), (-.03, PAVE + .003), (-.13, PAVE + .003)], [(x, y, 0) for x, y in corner[:-1] + [(4.2, EDGE)]], ring_closed=False, cut=.9, tint="mustard")
    inner = [(SIDE - .1 + 1.38 * np.cos(a), FRONT + .5 + 1.38 * np.sin(a)) for a in np.linspace(0, np.pi / 2, 7)]          # the slabs run in under the kerb
    floor(m, "paving", [(-EDGE, FRONT - .1), (EDGE - .12, FRONT - .1), *inner, (-EDGE, EDGE - .12)], PAVE - .002, cut=.6, tint="#bdb5a6", vary=.0)
    floor(m, "brickfloor", [(SIDE - .2, YARD - .1), (EDGE - .12, YARD - .1), (EDGE - .12, FRONT - .1), (SIDE - .2, FRONT - .1)], PAVE - .003, cut=.9, tint="#d9b8a8")
    x, top = -EDGE, PAVE - .003                                       # where the pavement is cut off: at the edge of the lot, and where it steps down to the alley
    m.quads("concrete", [[(x, EDGE - .24, .0), (x, FRONT - .1, .0), (x, FRONT - .1, top), (x, EDGE - .24, top)]] + [
        [(a, y, low), (b, y, low), (b, y, top), (a, y, top)] for a, b, y, low in ((SIDE - .2, EDGE - .24, YARD - .1, -.6), (x, WEST + .1, FRONT - .1, 0.))], tint="#a39d90")
    for _ in range(34):
        x, y = (m.rnd(-10.2, 10), m.rnd(FRONT + .2, EDGE - .5)) if m.chance(.7) else (m.rnd(SIDE + .2, EDGE - .4), m.rnd(YARD, FRONT))
        stain(m, m.pick(("blot", "oil", "mud", "blot")), x, y, m.rnd(.4, 1.5), m.rnd(.3, .9), m.rnd(.3, .8), PAVE, flat=True)
    for x in np.arange(-10.6, 9.4, 1.9):
        stain(m, "mud", x + m.rnd(-.3, .3), FRONT + .2, 2., .5, .7, PAVE + .0004, flat=True)
