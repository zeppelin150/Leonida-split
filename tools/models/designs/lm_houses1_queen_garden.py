"""The garden of the Southernmost-ish house: a cream wall with pointed posts, white gate piers with balls, the sign, a fountain, palms, and tiled steps."""
import math

import numpy as np

from parts import animals, fittings, fountains, gardens, plants, screens, stone
from parts.mouldings import coping
from shop import letters
from shop.outline import rounded
from shop.solids import beam, box, floor, lathe, panel, plate

from .lm_houses1_queen_porch import BACK, CREAM, DOOR, FLOOR, LOW, OXBLOOD, RED, TEAL, WIDE, ball
from .lm_houses1_tin import sunrise
from .lm_houses1_trees import date_palm, palm

STREET, SIDE, HIGH, THICK = 8.72, 9.56, .98, .26               # the outer face of the garden wall, the lot's sides, the wall's height and thickness
GATE = (DOOR + 1.02, DOOR - 1.02)                               # the way in
CORNER = 4.5                                                     # from here to the corner the wall is low and carries a rail
WALL, LAWN, EARTH = "#e0cfa2", .05, "#8f7a68"


def garden(m):
    ground(m)
    flight(m)
    street_wall(m)
    gate(m)
    sign(m)
    by_the_gate(m)
    planting(m)
    with m.at(8.05, 7.1, LAWN):
        fountains.fountain(m, r=.95, h=1.75, tiers=2, wall=.42, seg=20, plain=True, tint="white")
    animals.iguana(m, 2.45, STREET - THICK / 2, HIGH + .07, 98)      # the one guest who never pays


def ground(m):
    """Grass and beds in front, crushed shell down both sides of the house, a brick path from the gate."""
    floor(m, "lawn", [(-SIDE, 1.2), (SIDE, 1.2), (SIDE, STREET - .1), (-SIDE, STREET - .1)], LAWN, cut=3., tint="#dccfb6")
    floor(m, "sand", [(-SIDE, BACK + .1), (SIDE, BACK + .1), (SIDE, 1.1), (-SIDE, 1.1)], LAWN, cut=3., tint="#ece4d4")
    for a, b in ((-SIDE, -7.), (5., SIDE)):
        box(m, "brickfloor", (a, 1.1, -.05), (b, 1.2, LAWN + .035), bevel=.006, hide="b")
    floor(m, "brickfloor", [(DOOR - 1.35, LOW), (DOOR + 1.35, LOW), (DOOR + 1.35, STREET), (DOOR - 1.35, STREET)], .07)
    for a, b in (((SIDE, -8.86), (SIDE, STREET)), ((-SIDE, STREET), (-SIDE, -8.86)), ((SIDE, STREET), (-SIDE, STREET)), ((-SIDE, -8.86), (SIDE, -8.86))):
        with m.along(a, b):
            panel(m, "concrete", [(0, -.6), (math.dist(a, b), -.6), (math.dist(a, b), .05), (0, .05)], y=.004, cut=2., tint="#b5ae9c")


# steps ---------------------------------------------------------------------------------------------------------

def flight(m, going=.33):
    """Five steps of clay tiles with blue and white ones up their fronts, between red walls that swing out at the foot."""
    y0, n = LOW + .114, 5
    high, half = (FLOOR - .07) / n, lambda y: WIDE / 2 - .16 + .5 * max(0., (y - y0) / (n * going)) ** 2
    for k in range(1, n):
        y, top = y0 + (k - 1) * going, FLOOR - k * high
        w, far = half(y), half(y + going)
        m.quads("saltillo", [[(DOOR + w, y, top), (DOOR + far, y + going - .02, top), (DOOR - far, y + going - .02, top), (DOOR - w, y, top)]])
        box(m, "saltillo", (DOOR - far, y + going - .02, top - .03), (DOOR + far, y + going + .025, top), bevel=.008, hide="k")
    for k in range(n):
        y, top = y0 + k * going, FLOOR - (k + 1) * high
        w = half(y)
        with m.along((DOOR + w, y), (DOOR - w, y)):
            panel(m, "azulejo", [(0, top), (2 * w, top), (2 * w, top + high - .025), (0, top + high - .025)], cut=.6)
    ys = np.linspace(y0 - .02, y0 + n * going - .1, 9)
    for s in (-1, 1):
        cheek(m, np.array([(DOOR + s * (half(y) + .1), y) for y in ys]), FLOOR + .32, .42, s)


def cheek(m, line, top, low, s, half=.1):
    """A low red wall beside the steps, sinking in a curve to a round post with a pot on it."""
    way = np.gradient(line, axis=0)
    out = np.stack([way[:, 1], -way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None] * half
    t = np.linspace(0, 1, len(line))
    z = low + (top - low) * (1 - t) ** 1.6
    a, b = line + out, line - out
    for foot, side in ((a, 1), (b, -1)):
        net = np.stack([np.c_[foot, 0 * z], np.c_[foot, z]])
        m.grid("stucco", net if side > 0 else net[:, ::-1], None, tint=RED)
    cap = [(-half - .03, 0), (half + .03, 0), (half + .03, .05), (half - .02, .075), (.02 - half, .075), (-half - .03, .05)]
    rail = np.stack([np.c_[line + out * u / half, z - .01 + h] for u, h in cap], 1)   # not swept: it turns and sinks at once, and its joints would gape
    for k in range(len(cap)):
        m.grid("stucco", rail[:, [(k + 1) % len(cap), k]], None, tint=OXBLOOD)
    x, y = line[-1] + (s * .05, .12)
    lathe(m, "stucco", [(.2, 0), (.2, .1), (.17, .13), (.17, low), (.21, low + .02), (.21, low + .07), (0, low + .09)], x, y, 0, 14, tint=RED)
    with m.at(x, y, low + .08):
        gardens.potted(m, "geranium", "clay", .34, .3)


# the wall ------------------------------------------------------------------------------------------------------

def street_wall(m):
    """Cream render, a flat coping, posts with tall pointed caps; at the corner a low wall with a turquoise rail in it."""
    runs = [((CORNER - .2, STREET), (GATE[0] + .25, STREET)), ((GATE[1] - .25, STREET), (-SIDE, STREET)), ((-SIDE, STREET), (-SIDE, -1.)), ((SIDE, -1.), (SIDE, 4.6))]
    for a, b in runs:
        long = math.dist(a, b)
        with m.along(a, b):
            box(m, "stucco", (0, 0, -.6), (long, THICK, HIGH), bevel=.012, cut=.9, hide="b", tint=WALL)
        way = np.subtract(b, a) / long
        into = np.array([-way[1], way[0]]) * THICK / 2
        coping(m, [tuple(np.add(a, into)), tuple(np.add(b, into))], HIGH, THICK + .08, .07, "flat", stuff="concrete", tint="#d3c9ae")
    for x, y in ((CORNER, STREET), (SIDE, STREET), (SIDE, 4.6), (-5.3, STREET), (-SIDE, STREET), (-SIDE, 3.9), (SIDE, -1.), (-SIDE, -1.)):
        post(m, x - np.sign(x) * (.13 if abs(x) == SIDE else 0), y - (.13 if y == STREET else 0))
    for a, b in (((SIDE, 4.8), (SIDE, STREET - .2)), ((SIDE - .25, STREET), (CORNER + .2, STREET))):
        long = math.dist(a, b)
        with m.along(a, b):
            box(m, "stucco", (0, 0, -.6), (long, .24, .36), bevel=.012, cut=.9, hide="b", tint=WALL)
            box(m, "concrete", (0, -.04, .36), (long, .28, .42), bevel=.012, tint="#d3c9ae")
            crossed(m, .03, long - .03, .46, 1.06, .12)


def post(m, x, y, w=.44, h=1.34):
    """A square post under a cap with a steep pyramid on it."""
    with m.at(x, y, 0):
        box(m, "stucco", (-w / 2, -w / 2, -.6), (w / 2, w / 2, h), bevel=.012, cut=.9, hide="b", tint=WALL)
        box(m, "stucco", (-w / 2 - .05, -w / 2 - .05, h), (w / 2 + .05, w / 2 + .05, h + .1), bevel=.014, tint=WALL)
        for k in range(4):
            with m.at(0, 0, h + .1, turn=90 * k):
                m.put("stucco", [(w / 2, -w / 2, 0), (w / 2, w / 2, 0), (0, 0, .62)], [(0, 1, 2)], None, [(0, 0), (w, 0), (w / 2, .66)], tint=WALL)


def crossed(m, x0, x1, z0, z1, y):
    """Turquoise iron: two rails with an X between every pair of bars, a gold rose where they cross and a spear on every bar."""
    look = dict(bevel=0, cut=9.)
    for z in (z0, z1):
        beam(m, "iron", (x0, y, z), (x1, y, z), .03, .03, tint=TEAL, **look)
    n = max(1, round((x1 - x0) / .36))
    at = np.linspace(x0, x1, n + 1)
    for k, x in enumerate(at):
        beam(m, "iron", (x, y, z0), (x, y, z1 + .066), .02, .02, end="none", tint=TEAL, **look)
        lathe(m, "iron", [(.0, 0), (.022, .03), (0, .12)], x, y, z1 + .04, 5, limit=70, tint="gold")
        if k < n:
            for a, b in ((z0, z1), (z1, z0)):
                beam(m, "iron", (x, y, a), (at[k + 1], y, b), .016, .012, up=(0, 1, 0), end="none", tint=TEAL, **look)
            with m.at((x + at[k + 1]) / 2, y, (z0 + z1) / 2, tip=90):
                lathe(m, "iron", [(.0, -.014), (.032, -.008), (.032, .008), (0, .014)], seg=7, limit=70, tint="gold")


def gate(m, high=1.5):
    """White rendered piers with balls of white glass on them that are lamps at night, and a white iron gate, half of it open into the garden."""
    for x in GATE:
        at = x + np.sign(x - DOOR) * .22
        stone.pier(m, at, STREET - .12, 0, 1.75, .44, None, courses=False, stuff="stucco", tint="#f1ede2")
        lathe(m, "gloss", [(.15, 0), (.15, .03), (.08, .06), (.08, .1)], at, STREET - .12, 1.75, 12, limit=40, tint="#f1ede2")
        ball(m, at, STREET - .12, 1.99, .165, 12)
    wide = (GATE[0] - GATE[1]) / 2 - .02
    for s, open_ in ((1, 0.), (-1, 68.)):
        with m.at(DOOR + s * (wide + .01), STREET - .1, .1, turn=180 + s * open_, mirror=s < 0):
            leaf(m, wide - .01, high)


def leaf(m, w, h):
    """One half of the gate, hinged at x = 0: close bars at the foot where dogs might get through, rings between two rails, and over them a pair of scrolls
    under a head that rises to the middle."""
    look, half = dict(bevel=0, cut=9., tint="white"), w / 2
    top = lambda x: h - .3 + .3 * math.sin(x / w * math.pi / 2)
    for x, wide, low, high in [(0, .034, 0, h - .29), (w, .034, 0, h + .01), (half, .016, .7, top(half))] + [(x, .013, .05, .58) for x in np.linspace(0, w, 10)[1:-1]]:
        beam(m, "iron", (x, 0, low), (x, 0, high), wide, wide, end="none" if wide < .03 else "flat", **look)
    for z in (.05, .58, .7):
        beam(m, "iron", (0, 0, z), (w, 0, z), .03, .016, up=(0, -1, 0), **look)
    for x in (np.arange(6) + .5) * w / 6:
        fittings.hoop(m, (x, 0, .64), (0, 1, 0), .048, .007, "iron", 9, "white")
    line = [(x, 0, top(x)) for x in np.linspace(0, w, 7)]
    for a, b in zip(line, line[1:]):
        beam(m, "iron", a, b, .03, .016, up=(0, -1, 0), **look)
    for x, high, flip in ((half * .5, top(half * .5) - .74, False), (half * 1.5, top(half * 1.5) - .74, True)):
        screens.scroll(m, x, .71 + high / 2, high, "S", flip, r=.008, tint="white")


def by_the_gate(m, x=-2.05, w=.52, h=.3):
    """An enamel plate on the wall for people with cameras."""
    with m.at(x, STREET + .012, .5, turn=180, lean=-1.2):
        plate(m, "gloss", rounded(w, h, .03) + (0, h / 2), .012, back=False, limit=50, tint="#2f5e63")
        plate(m, "gloss", rounded(w - .03, h - .03, .022) + (0, h / 2), .004, y=-.003, back=False, limit=50, tint="#efe9da")
        for text, font, z, wide, high in (("PRIVATE PORCH", "block", .195, .44, .05), ("Pictures from the street are free.", "typed", .125, .45, .032), ("So is waving.", "typed", .07, .2, .032)):
            letters.flat(m, "paint", [("#2f5e63", _put(letters.lay(text, font, fit=(wide, high), fine=.05), z))], -.0045)
        fittings.bolts(m, [(s * (w / 2 - .035), -.004, z) for s in (-1, 1) for z in (.035, h - .035)], r=.007, stuff="brass", plain=True)


# sign ---------------------------------------------------------------------------------------------------------

def sign(m, w=2.3, h=.86):
    """A board with a curved head on two turquoise posts: the name between painted suns, and what one can do about it."""
    with m.at(CORNER + .55 + w / 2, STREET - .6, 0, turn=180):
        a = np.radians(np.linspace(0, 180, 15))
        shape = np.concatenate([[(-w / 2, 0), (w / 2, 0)], np.stack([w / 2 * np.cos(a), h + .32 * np.sin(a)], -1)])
        with m.at(0, 0, 1.17):
            for grow_, y, paint in ((.07, 0, TEAL), (.035, -.02, "#c9a24e"), (0, -.03, "#eadcb9")):
                plate(m, "gloss", shape * (1 + 2 * grow_ / w, 1) + np.where(np.arange(len(shape)) < 2, -grow_, grow_)[:, None] * (0, 1), .05, y=y, back=grow_ == .07, limit=40, tint=paint)
            letters.raised(m, "gloss", _put(letters.lay("SOUTHERNMOST-ISH", "western", fit=(w * .9, .25), fine=.045), h * .93), .014, -.03, OXBLOOD, "#c9a24e", soft=0)
            letters.raised(m, "gloss", _put(letters.lay("HOUSE", "western", fit=(w * .42, .27), fine=.045), h * .55), .014, -.03, OXBLOOD, "#c9a24e", soft=0)
            letters.flat(m, "paint", [("#2f5e63", _put(letters.lay("Guest rooms  and  Museum", "roman", fit=(w * .8, .12), fine=.035), h * .22))], -.0335)
            for s in (-1, 1):
                with m.at(s * w * .355, -.03, h * .45):
                    sunrise(m, "#b9654a", .26, 7, 0)
        for x in (-w / 2 - .12, w / 2 + .12):
            box(m, "gloss", (x - .06, -.04, -.1), (x + .06, .08, 2.25), bevel=.008, tint=TEAL)
            lathe(m, "gloss", [(.05, 0), (.03, .03), (.075, .1), (.05, .17), (0, .19)], x, .02, 2.25, 10, limit=50, tint=CREAM)


def _put(words, z):
    return [[q + (0, z) for q in word] for word in words]


# what grows ---------------------------------------------------------------------------------------------------

def planting(m):
    """A hedge behind the street wall, palms, and bright leaves in the beds."""
    for a, b in (((GATE[1] - .9, STREET - .62), (-5., STREET - .62)), ((CORNER - .4, STREET - .62), (GATE[0] + .9, STREET - .62))):
        plants.hedge(m, a, b, 1.35, .55, "glossy", plain=True)
    with m.at(8.5, -3.4, LAWN):
        palm(m, 8.8, (.3, -.5))
    with m.at(-8.5, 6.5, LAWN):
        date_palm(m)
    floor(m, "soil", [(-SIDE + .3, STREET - 1.2), (GATE[1] - .6, STREET - 1.2), (GATE[1] - .6, STREET - .27), (-SIDE + .3, STREET - .27)], LAWN + .004, tint=EARTH)
    floor(m, "soil", [(CORNER - 2.6, STREET - 1.), (SIDE - .2, STREET - 1.), (SIDE - .2, STREET - .2), (CORNER - 2.6, STREET - .2)], LAWN + .004, tint=EARTH)
    for x, y, kind, wide, high, plain in ((-2.3, 5.55, "croton", 1.1, .95, False), (-4.1, 5.5, "ixora", 1.1, .8, True), (-5.7, 5.5, "croton", 1.2, 1., True), (2.35, 5.5, "ixora", 1.1, .75, False),
                                          (3.3, 6., "croton", 1.1, .95, True), (4.5, 6.25, "ixora", 1.2, .7, True), (6.5, 6.15, "croton", 1.1, .85, True), (-6.9, 5.6, "ixora", 1.1, .8, True),
                                          (8.75, 4.2, "croton", 1., 1., True), (-8.5, 1.8, "croton", 1.2, 1.1, True), (8.7, 2.4, "ixora", 1., .8, True)):
        with m.at(x, y, LAWN):
            plants.bush(m, kind, wide, high, plain=plain)
    for x, y, high, plain in ((-7.9, 3.1, 2.6, True), (-7.95, -.2, 2.9, True), (8.5, -.6, 2.7, True), (-8.15, -4.95, 2.3, True)):
        with m.at(x, y, LAWN):
            plants.areca(m, high, plain=plain)
    with m.along((-5.2, STREET - .03), (-9.3, STREET - .03)):
        plants.bougainvillea(m, path=[(0, .2, 1.0), (1.2, .1, 1.35), (2.6, .05, 1.25), (4., .1, 1.15)], thick=.34, hang=.55, foot=False, colour="magenta")
    gardens.tuft(m, "grass", [(m.rnd(-9.2, 9.2), m.rnd(6.2, 8.3), LAWN) for _ in range(26)], .2, 3)
