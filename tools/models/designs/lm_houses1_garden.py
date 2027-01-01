"""The writer's garden: an old brick wall with the sign on it, the ticket kiosk at its end, a path, hedges, and everything that grows there by itself."""
import math
from types import SimpleNamespace

import numpy as np

from parts import animals, fittings, gardens, plants, roofs, screens, walls
from parts.doors import Door
from parts.mouldings import coping
from parts.rooms import pendant
from parts.wear import stain
from parts.windows import casing
from shop import letters
from shop.solids import beam, box, floor, panel, rod

from .lm_houses1_gallery import FRONT, GREEN, TERRACE, X, Y
from .lm_houses1_things import bricks, flags
from .lm_houses1_trees import cordia, palm

STREET, THICK, HIGH = 7.86, .3, 1.3                            # the outer face of the garden wall, its thickness and height
GATE = (1.8, -.6)                                              # the way in, straight before the door
SIDE, REAR, KIOSK = 8.86, -7.9, -7.02                          # the garden's other edges, and where the wall ends at the kiosk
LAWN = .05
EARTH = "#8f7a68"


def garden(m):
    ground(m)
    street_wall(m)
    sign(m)
    with m.at(-7.925, STREET, 0, turn=180):
        kiosk(m)
    planting(m)
    company(m)


def ground(m):
    """Grass, mulch and paving, held in by a kerb, so that the garden is a little higher than the street and can stand on uneven land."""
    kerb = [(SIDE, 5.), (SIDE, REAR), (-SIDE, REAR), (-SIDE, STREET - 1.7)]
    for a, b, off in zip(kerb[::-1], kerb[::-1][1:], (.004, .162, .004)):          # the one behind ends at the sides of the other two
        with m.along(a, b):
            box(m, "concrete", (off, 0, -.6), (math.dist(a, b) - off, .16, LAWN + .09), bevel=.02, cut=1.4, hide="b", tint="#aaa496")
    edge, nose = X + .1, Y + .2
    floor(m, "soil", [(-SIDE, -7.15), (-edge, -7.15), (-edge, STREET - .2), (-SIDE, STREET - .2)], LAWN, tint=EARTH)
    floor(m, "lawn", [(-edge, nose), (-.95, nose), (-.95, STREET - .2), (-edge, STREET - .2)], LAWN)
    floor(m, "soil", [(edge, -5.9), (SIDE, -5.9), (SIDE, STREET - .2), (edge, STREET - .2)], LAWN, tint=EARTH)
    floor(m, "soil", [(2.15, nose), (edge, nose), (edge, STREET - .2), (2.15, STREET - .2)], LAWN, tint=EARTH)
    flags(m, -.95, 6.1, 2.15, STREET + .02, .07, ("#b4afa6", "#aaa59d", "#bbb5a8"), "concrete", (.8, 1.05), (.9, 1.5))
    box(m, "concrete", (-.95, STREET - .02, -.6), (2.15, STREET + .04, .06), bevel=.01, hide="k", tint="#9f998c")
    flags(m, -8.5, 5.55, -7.35, 6.28, .07, ("#b4afa6", "#aaa59d", "#bbb5a8"), "concrete", (.34, .4), (.5, .62))
    floor(m, "brickfloor", [(-edge, -7.15), (SIDE, -7.15), (SIDE, -5.8), (-edge, -5.8)], LAWN + .012)
    floor(m, "soil", [(-SIDE, REAR), (SIDE, REAR), (SIDE, -7.15), (-SIDE, -7.15)], LAWN, tint=EARTH)


# the wall -----------------------------------------------------------------------------------------------------

def street_wall(m):
    """Two stretches of old brickwork and the turn of it at the corner, laid one by one where people pass, under a rough cap."""
    runs = [((SIDE, STREET), (GATE[0], STREET)), ((GATE[1], STREET), (KIOSK, STREET)), ((SIDE, 5.), (SIDE, STREET))]
    for a, b in runs:
        long = math.dist(a, b)
        with m.along(a, b):
            bricks(m, long, HIGH)
            panel(m, "concrete", [(0, -.6), (long, -.6), (long, 0), (0, 0)], tint="#a9a293")
            walls.band(m, "splash", 0, long, 0, .55, .75, -.018)
            walls.band(m, "streaks", 0, long, HIGH - .01, .7, .5, -.019)
            for x in np.arange(.6, long, 1.1):
                stain(m, m.pick(("moss", "drip", "drip")), x, HIGH - .02, m.rnd(.3, .6), m.rnd(.4, 1.), m.rnd(.2, .45), -.02)
    _inner_face(m)
    for a, b in (((GATE[0], STREET), (GATE[0], STREET - THICK)), ((GATE[1], STREET - THICK), (GATE[1], STREET))):
        with m.along(a, b):
            bricks(m, THICK, HIGH)
            panel(m, "concrete", [(0, -.6), (THICK, -.6), (THICK, 0), (0, 0)], tint="#a9a293")
    y = STREET - THICK / 2
    for path in ([(SIDE - THICK / 2, 4.97), (SIDE - THICK / 2, y), (GATE[0] - .03, y)], [(GATE[1] + .03, y), (KIOSK, y)]):
        coping(m, path, HIGH, THICK + .07, .065, "flat", stuff="concrete", tint="#b3ac9c")


def _inner_face(m):
    """The garden side of the wall: the same bricks, from a picture."""
    y, x = STREET - THICK, SIDE - THICK
    for a, b in (((GATE[0], y), (x, y)), ((KIOSK, y), (GATE[1], y)), ((x, y), (x, 5.)), ((x, 5.), (SIDE, 5.))):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "oldbrick", [(0, -.1), (long, -.1), (long, HIGH), (0, HIGH)], cut=.9)
            walls.band(m, "splash", 0, long, 0, .6, .7)


def sign(m, w=1.62, h=.84):
    """Three weathered planks in a green frame, with cream letters that somebody repaints every spring."""
    with m.at(GATE[0] + .42 + w / 2, STREET + .03, .36, turn=180):
        for k in range(3):
            z0, z1 = h * k / 3 + .002, h * (k + 1) / 3 - .002
            box(m, "dark", (-w / 2, -.03 - m.rnd(0, .004), z0), (w / 2, 0, z1), bevel=.004, hide="b", cut=.5, tint="#6a6058")
        x, z = w / 2 + .02, h + .02
        for a, b in (((-x - .035, 0, -.02), (x + .035, 0, -.02)), ((x + .035, 0, z), (-x - .035, 0, z)), ((x, 0, .015), (x, 0, h - .015)), ((-x, 0, h - .015), (-x, 0, .015))):
            beam(m, "gloss", np.add(a, (0, -.022, 0)), np.add(b, (0, -.022, 0)), .07, .05, up=(0, -1, 0), bevel=.012, tint=GREEN)
        cream, face = "#e9dfc2", -.0345
        letters.raised(m, "gloss", _put(letters.lay("The Writer's|House", "carved", fit=(w * .8, h * .43)), 0, h * .7), .016, face, cream, "#b9ab86", soft=0)
        for text, z, high in (("Open 9 to 5 daily", .3, .07), ("Adults 13   Children 6   Cats free", .17, .062)):
            letters.flat(m, "paint", [(cream, _put(letters.lay(text, "roman", fit=(w * .84, high), fine=.035), 0, h * z))], face - .003)
        for s in (-1, 1):
            flourish(m, s * w * .315, h * .595, s, cream, face - .003)


def _put(words, x, z):
    return [[q + (x, z) for q in word] for word in words]


def flourish(m, x, z, s, tint, y, long=.2):
    """What a sign painter puts on each side of a word: one stroke that curls up at both ends, thick in the middle."""
    line = screens.curl("S", .8, 26)[:, ::-1] * (s * long, long)
    way = np.gradient(line, axis=0)
    thick = .0075 * np.sin(np.linspace(.25, math.pi - .25, len(line))) + .0015
    out = np.stack([-way[:, 1], way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None] * thick[:, None]
    net = np.stack([line - out, line + out]) + (x, z)
    net = np.stack([net[..., 0], np.full(net.shape[:2], y), net[..., 1]], -1)
    net = net if np.cross(net[0, 1] - net[0, 0], net[1, 0] - net[0, 0])[1] < 0 else net[:, ::-1]
    m.grid("paint", net, np.broadcast_to((0., -1, 0), net.shape), net[..., (0, 2)], tint=tint)


# the kiosk ----------------------------------------------------------------------------------------------------

def kiosk(m, w=1.78, d=1.55, h=2.1, rise=.5):
    """White boards and green trim, a hatch to the street, a lamp that is always lit."""
    white, sides = "#e6e3d8", (((-w / 2, 0), (w / 2, 0)), ((w / 2, 0), (w / 2, d)), ((w / 2, d), (-w / 2, d)), ((-w / 2, d), (-w / 2, 0)))
    for k, (a, b) in enumerate(sides):
        long = math.dist(a, b)
        with m.along(a, b):
            hole = [(.39, .98, long - .39, 1.78)] if k == 0 else [(long / 2 - .36, .1, long / 2 + .36, 2.02)] if k == 2 else []
            panel(m, "concrete", [(0, -.6), (long, -.6), (long, .1), (0, .1)], tint="#a9a293")
            walls.siding(m, walls.gable(long, h - .1, rise, .1) if k % 2 == 0 else walls.slab(long, h - .1, .1), hole, white, .125, age=.3)
            for x, side in ((0, 1), (long, -1)):
                walls.corner(m, x, .06, h - .02, .085, .026, GREEN, .25, side)
            if k == 0:
                _ticket_window(m, long)
            if k == 2:
                with m.at(long / 2, 0, .1):
                    Door(.72, 1.9, "plank", tint=GREEN, room="dark").draw(m)
    style = roofs.Style("seam", "#a9b2af", trim=GREEN, under=white, gutter=None, thick=.07)
    with m.at(0, d / 2, 0, turn=90):
        roofs.gable(m, d, w, h, rise, style, .24)


def _ticket_window(m, long, high=.8):
    """The hatch: a counter, a shelf of guide books behind it under a lamp, and the boards of the shutter rolled up half way."""
    w, deep = long - .78, .9
    with m.at(long / 2, 0, .98):
        casing(m, SimpleNamespace(w=w, h=high, wide=.09, trim=GREEN, hood=None), sill=False)
        walls.reveals(m, [(-w / 2, 0, w / 2, high)], .1, "gloss", GREEN)
        a, b, low, top = -w / 2 - .28, w / 2 + .28, -.5, high + .1
        m.quads("smooth", [[(a, deep, low), (b, deep, low), (b, deep, top), (a, deep, top)], [(a, .1, low), (a, deep, low), (a, deep, top), (a, .1, top)],
                           [(b, deep, low), (b, .1, low), (b, .1, top), (b, deep, top)], [(a, .1, top), (a, deep, top), (b, deep, top), (b, .1, top)]], tint="#8f8a78")
        box(m, "varnish", (-w / 2 - .14, -.3, -.05), (w / 2 + .14, -.02, 0), bevel=.01, tint="tan")
        box(m, "varnish", (-w / 2, -.03, -.05), (w / 2, .34, -.003), bevel=0, hide="lrb", tint="tan")
        for x in (-w / 2 + .05, w / 2 - .05):
            beam(m, "gloss", (x, -.02, -.36), (x, -.27, -.07), .04, .05, bevel=.004, tint=GREEN)
        for z in (.1, .42):
            box(m, "varnish", (a, deep - .2, z - .02), (b, deep, z), bevel=0, hide="lrb")
            guides(m, a + .04, b - .04, deep - .15, z)
        for k in range(5):
            box(m, "gloss", (-w / 2 + .01, .03 - .004 * (k % 2), high - .055 * (k + 1)), (w / 2 - .01, .045, high - .055 * k - .004), bevel=0, hide="f", tint="#dfdccf")
        pendant(m, .12, .5, high - .22, .3, .1, GREEN)
        guides(m, -w * .42, -w * .1, .08, 0, .17)
    with m.at(long / 2, 0, 0):
        box(m, "gloss", (-.52, -.05, 1.885), (.52, -.02, 2.085), bevel=.006, hide="f", tint=GREEN)
        letters.raised(m, "gloss", _put(letters.lay("TICKETS", "roman", fit=(.8, .12)), 0, 1.985), .01, -.05, "#e9dfc2", "#b9ab86", soft=0)
    fittings.coach_lantern(m, .1, -.03, 1.72, high=.26, tint=GREEN)


def guides(m, x0, x1, y, z, high=.22):
    """Guide books and postcards on a shelf: backs of every width, a few of them leaning. 10 triangles each."""
    x, k = x0, 0
    while x < x1:
        wide, tall, k = m.rnd(.016, .045), high * m.rnd(.7, 1.), k + 1
        with m.at(x + wide / 2, y - .003 * (k % 4), z, lean=m.pick((0, 0, 0, 0, 6))):          # no two beside each other stand equally far out
            box(m, "paint", (-wide / 2, 0, 0), (wide / 2, .13, tall), bevel=0, hide="bf", tint=m.pick(("#3d5a6b", "#8a3b32", "#d8cba6", "#4f6b4a", "#b98b3e", "#e4ded0", "#2f3640")))
        x += wide + (.09 if m.chance(.12) else .003)


# what grows ---------------------------------------------------------------------------------------------------

def planting(m):
    """The viewer's right is clipped and watered; the left and the stair's side have been left to themselves."""
    nose = Y + .28
    plants.hedge(m, (-1.5, nose + .42), (-6.5, nose + .42), 1.5, .66, "glossy", plain=True)
    at = np.stack([m.dice.uniform(-6.4, -1.6, 44), nose + .42 + .335 * np.ones(44), .5 + 1.02 * m.dice.uniform(0, 1, 44) ** .6], -1)
    plants.blooms(m, "redflower", at, np.stack([m.dice.normal(0, .3, 44), np.ones(44), m.dice.uniform(0, .6, 44)], -1), m.dice.uniform(.03, .05, 44), .4)
    plants.hedge(m, (-8.25, 5.3), (-8.25, -5.3), 1.5, .8, "glossy", plain=True)
    for x, y, high, plain in ((7.15, 5.95, 2.3, False), (7.8, 2.6, 2.1, True), (7.8, -3.3, 2.2, True)):
        with m.at(x, y, LAWN):
            plants.areca(m, high, plain=plain)
    with m.at(7.9, -.4, LAWN, turn=200):
        plants.banana(m, 2.6, 3, plain=True)
    for x, y, kind, wide, high, plain in ((5.35, 5.85, "croton", 1.25, 1.05, False), (3.75, 5.75, "croton", 1., .85, False), (8.15, 4.5, "croton", 1.1, 1., True),
                                          (6.3, 6.95, "ixora", .95, .65, False), (8.2, 1., "croton", 1., .9, True), (4.5, 7.15, "ficus", .8, .6, True), (8.2, -2.2, "croton", 1., 1., True)):
        with m.at(x, y, LAWN):
            plants.bush(m, kind, wide, high, plain=plain)
    for x, y, high in ((6., 5.6, 2.5), (4.3, 5.55, 2.1)):
        with m.at(x, y, LAWN, turn=m.rnd(0, 360)):
            plants.areca(m, high, 5, plain=True)
    _below(m)
    with m.at(8.3, -7.3, LAWN):
        palm(m, 9.2, (-.7, .85), 13, long=2.65)
    with m.at(-4.9, 6.78, LAWN):
        cordia(m, 7.1, 4.5, shy=.62)
    _over_the_wall(m)
    gardens.tuft(m, "dock", [(m.rnd(-8.5, 8.5), m.rnd(-7.8, -7.3), LAWN) for _ in range(18)], .32, 3)
    gardens.tuft(m, "periwinkle", [(m.rnd(2.4, 8.4), m.rnd(6.4, 7.4), LAWN) for _ in range(16)], .3)
    gardens.tuft(m, "grass", [(m.rnd(-8.7, -1.2), STREET - THICK - m.rnd(.03, .1), LAWN) for _ in range(22)], .22, 3)
    with m.at(0, 0, LAWN):
        gardens.litter(m, 2.3, 5.5, 8.6, 7.4, .6, plain=True)


def _over_the_wall(m):
    """What leans over the wall into the street at the corner, where nobody has cut it for a year."""
    at = np.array([(x, STREET - m.rnd(.0, .22), HIGH + m.rnd(.08, .3)) for x in np.linspace(6.9, 8.7, 12)])
    size = m.dice.uniform(.3, .48, len(at))
    way = np.stack([m.dice.normal(0, .5, len(at)), np.full(len(at), .9), m.dice.uniform(-.7, .2, len(at))], -1)
    feet = np.stack([at[:, 0] + m.dice.uniform(-.12, .12, len(at)), np.full(len(at), STREET - THICK - .1), np.full(len(at), HIGH - .2)], -1)
    _monstera(m, feet, at, way, (0, .35, 1.), size, both=True)


def _monstera(m, feet, at, way, up, size, **look):
    """Big cut leaves at these places, looking these ways, each on a stalk of its own."""
    plants.cards(m, "monstera", at, way, up, size, droop=.6, fold=-.22, rows=2, tone=m.dice.uniform(.75, 1., len(at)), rise=(.85, 1.), **look)
    for foot, p in zip(feet, at):
        plants.stalk(m, "stem", [foot + (p - foot) * (t, t, t ** .5) for t in (0, .25, .6, 1.)], .008, .6, 3, .8)


def _corner(m, many=12):
    """One in the corner of the wall. All its leaves turn away from the bricks: gardens.leafy sends them all round, and some would come out on the street."""
    a, foot, rnd = np.radians(np.linspace(130, 270, many)), np.array([8.3, 6.6, LAWN]), m.dice.uniform
    way = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    at = foot + way * rnd(.15, .5, (many, 1)) + np.stack([0 * a, 0 * a, rnd(.5, 1.1, many)], -1)
    _monstera(m, [foot] * many, at, way - np.stack([0 * a, 0 * a, rnd(-.2, 1., many)], -1), way + (0, 0, 1.), rnd(.36, .55, many))


def _below(m):
    """Big leaves and ferns in the shade of the rest."""
    _corner(m)
    for x, y, name, high, size in ((8.3, -1.9, "heart", 1.3, .55), (4.6, 6.9, "striped", .5, .32), (8.25, -4.9, "monstera", 1.1, .5)):
        with m.at(x, y, LAWN):
            gardens.leafy(m, name, high, 10, size, plain=y < 0)
    for x, y in ((2.75, 6.55), (3.1, 7.2), (5.3, 7.1), (7.4, 7.15), (8.3, 3.4), (8.3, -1.2), (7.95, -5.5), (-1.3, 6.95)):
        with m.at(x, y, LAWN):
            gardens.fern(m, m.rnd(.7, .95), 30, plain=x > 7.5)


def company(m):
    """Glazed pots by the steps, a chain to keep people off the grass, a request on a stake, and the cats."""
    for x, y, tint in ((-1.45, 6.0, "teal"), (2.6, 5.95, "#7a5a3a"), (-1.9, 6.75, None)):
        with m.at(x, y, LAWN + .01):
            gardens.potted(m, "fern" if tint else "aloe", "glazed" if tint else "clay", .62 if tint else .36, .46 if tint else .3, tint)
    posts = [(-1.1, 7.45), (-1.1, 6.5), (-2.9, 6.5)]
    for x, y in posts:
        rod(m, "iron", (x, y, -.1), (x, y, .84), .022, 8, tint=GREEN)
    for a, b in zip(posts, posts[1:]):
        fittings.chain(m, (*a, .8), (*b, .8), .18, .0145, "plastic", "#e8e6de")
    with m.at(-1.35, 7.3, LAWN, turn=168):
        request(m)
    animals.cat(m, 4.7, STREET - .15, HIGH + .064, 24, "sitting", "tuxedo")
    animals.cat(m, 2.55, FRONT + .36, TERRACE, -30, "curled", "ginger")


def request(m, w=.5, h=.34):
    """A green plate on a stake: what the house asks of its visitors."""
    beam(m, "gloss", (0, .02, -.1), (0, .02, .95), .035, .035, bevel=.003, tint=GREEN)
    box(m, "gloss", (-w / 2, -.012, .68), (w / 2, .002, .68 + h), bevel=.004, tint=GREEN)
    for text, z, high in (("LET THE|CATS SLEEP", .5, .19),):
        letters.flat(m, "paint", [("#e9dfc2", _put(letters.lay(text, "roman", fit=(w * .82, high), fine=.04), 0, .68 + h * z))], -.0155)
