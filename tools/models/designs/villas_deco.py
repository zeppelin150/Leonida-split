"""The sixth villa of Islas del Sol: a liner's captain came ashore for good and had his ship built again in render, with round corners, portholes, a bridge and a funnel."""
import math

import numpy as np

from parts import furniture, planting, signs                  # signs brings the neon
from parts.modern import bars
from parts.mouldings import blocks
from parts.rooms import cell, pane
from parts.wear import stain, wrap
from shop import letters
from shop.order import model
from shop.outline import arc, circle
from shop.solids import beam, box, floor, lathe, rod, sweep, tube

from .villas_bends import Way, bent, brow, parapet, reveal, ribbon, round_arc, ship_rail, skirt
from .villas_gardens import trees
from .villas_glass import clear_of, downlights, jointed, laid_flat
from .villas_ground import BED, drains, fig, grow, pool_in, pool_lamps, splashed, stadium, turf
from .villas_shell import EDGE, FLOOR, FOOT, HALF, SEA, UPPER, downpipe, gather, words
from .villas_things import bins, chair, cooler, drum, gas, meters, porthole_ring, rags, ring, stool, sunbed, telescope
from .villas_timber import flight

MINT, IVORY, RED, DEEP, SAND = "#b9e2d2", "#fbf4e4", "#e2523a", "#4f9c8f", "#f0e6d2"
HULL = Way([(0, 7.4), (-9.2, 7.4, 3.2), (-9.2, -2.6, 3.2), (8.6, -2.6, 1.6), (8.6, 7.4, 3.), (0, 7.4)])                 # the ground floor
DECK = Way([(0, 7.4), (-4.4, 7.4, 1.6), (-4.4, -2.6, 1.6), (8.6, -2.6, 1.6), (8.6, 7.4, 3.), (0, 7.4)])                 # the floor over it
AFT = Way([(-2.75, 7.4), (-9.2, 7.4, 3.2), (-9.2, -2.6, 3.2), (-2.75, -2.6)])                                           # the open deck on the lower part
BRIDGE = Way([(4.2, 4.2), (1.6, 4.2, .6), (1.6, -1.2, 2.2), (6.6, -1.2, 2.2), (6.6, 4.2, .6), (4.2, 4.2)])
LAND = Way([(0, EDGE), (-HALF, EDGE, 1.2), (-HALF, SEA, 2.6), (HALF, SEA, 2.6), (HALF, EDGE, 1.2), (0, EDGE)])
ROOF, TOWER, BELOW, ABOVE = 7., (0., 7.5), (FLOOR, 3.4), (UPPER, UPPER + 3.1)          # the last two: floor and ceiling of the rooms
NEON = [name for name in signs.NEONS if name == "aqua"][0]


@model("sol_villa_{:02d}", (6,), dirt=.4)
def matilde(m, n):
    """Forty years on the bridge of the MATILDE. When she was broken up he kept the bell, a propeller and the habit of looking at the horizon."""
    _land(m)
    _hull(m)
    above = _upper(m)
    _aft(m), _tower(m), _canopy(m), _bay(m), _bridge(m), _funnel(m), _dressed(m), _street(m), _terrace(m), _band_shell(m), _service(m), _weather(m, above)
    gather(m, "dock", "brass", plastic=("gloss", None), bare=("dock", None), varnish=("dock", None))


def shape(way, out=0.):
    """A closed way's corners once round, for a floor inside it."""
    return way.line(out=out)[:-1]


# the ground it stands on ------------------------------------------------------------------------------------------------

def _land(m):
    """A terrace wall with round corners and three grooves run right round it, like the streaks of speed on everything that year."""
    bent(m, LAND, FOOT, FLOOR - .14, tint=SAND, stripes=[(z, z + .07, DEEP if k == 1 else "#c9bda4") for k, z in enumerate((-.35, -.56, -.77))])
    sweep(m, "stone", [(0, 0), (.07, 0), (.07, .12), (.045, .15), (-.28, .15), (-.28, .09)], [(*p, FLOOR - .15) for p in shape(LAND)], closed=True, smooth=True, cut=9., limit=50, tint=IVORY)
    for a, b in (((8.8, EDGE), (-8.8, EDGE)), ((-HALF, 10.8), (-HALF, -9.4)), ((-7.4, SEA), (7.4, SEA)), ((HALF, -9.4), (HALF, 10.8))):
        splashed(m, a, b, .4)
        with m.along(a, b):
            drains(m, math.dist(a, b), FLOOR - .5, 3.2, True, .5, "moss")
    with m.along((-HALF, SEA), (HALF, SEA)):                     # the pool's engine room has windows too
        for x in (5.2, 6.5, 7.8):
            port(m, x, -1.55, .3)
    fig(m, (HALF, SEA), (HALF, EDGE), [(15.4, -3, 4.6, 2.9, .75)]), fig(m, (-HALF, EDGE), (-HALF, SEA), [(3.6, -3, 3.6, 2.3, .7)])
    near, rim = -5.8, .28
    for corners in ([(0, EDGE - rim), (rim - HALF, EDGE - rim, .92), (rim - HALF, near), (HALF - rim, near), (HALF - rim, EDGE - rim, .92), (0, EDGE - rim)],
                    [(-5.8, near), (rim - HALF, near), (rim - HALF, SEA + rim, 2.32), (-5.8, SEA + rim), (-5.8, near)], [(HALF - rim, near), (4.2, near), (4.2, SEA + rim), (HALF - rim, SEA + rim, 2.32), (HALF - rim, near)]):
        floor(m, "stone", shape(Way(corners)), FLOOR, cut=3., tint=IVORY)
    checks(m, -9.7, -5.4, 9.7, -2.7, .6, "#e9b09c"), checks(m, -1.8, 9., 1.8, 11.7, .45, DEEP)
    jointed(m, -9.6, 7.5, 9.6, 11.7, FLOOR, [(-2.4, 7., 2.4, 11.8), (4.3, 8.5, 8.1, 11.7)], (1.2, 1.05), IVORY, "#b5a988", bare=True)
    jointed(m, -9.3, -11.4, 9.3, -5.4, FLOOR, [(-5.9, -10.5, 4.3, -5.8)], (1.2, 1.2), IVORY, "#b5a988", bare=True)


def checks(m, x0, y0, x1, y1, step, tint, clear=(), z=FLOOR + .003):
    """Every other tile of a chequered floor. 2 triangles a tile."""
    xs, ys = (np.linspace(a, b, round((b - a) / step) + 1) for a, b in ((x0, x1), (y0, y1)))
    r = np.array([(a, b, c, d) for i, (a, c) in enumerate(zip(xs, xs[1:])) for j, (b, d) in enumerate(zip(ys, ys[1:])) if (i + j) % 2])
    laid_flat(m, "stone", clear_of(r, clear), z, tint=tint, vary=.05)


# the house --------------------------------------------------------------------------------------------------------------

def _hull(m):
    """The ground floor: a window that runs round the bow, another round the stern, three portholes to the street."""
    at = HULL.near
    bow, stern, door = (at(8.6, 2.7), 1.1, at(2.6, 7.4), 2.7), (at(-9.2, 1.4), 1.1, at(-4.7, -2.6), 2.7), (at(8.6, -.3), FLOOR + .012, at(8.6, .65), 2.4)
    bent(m, HULL, FLOOR, UPPER, (bow, stern, door), MINT, [(FLOOR, .66, DEEP)])
    for (a, z0, b, z1), plan in ((bow, [("dining", 10, 0), ("living", 3, 0)]), (stern, [("cigars", 11, 0)])):          # astern his charts, a box for each sea
        ribbon(m, HULL, a, b, z0, z1, plan, BELOW, IVORY, IVORY), brow(m, HULL, a - .35, b + .35, z1 + .14, .6, tint=IVORY)
    ribbon(m, HULL, door[0], door[2], FLOOR + .012, 2.4, [("dining", 1, .8)], BELOW, RED, IVORY, 1, foot=1.1)
    with m.along((0, 7.4), (-9.2, 7.4)):
        for x in (3., 4.3, 5.6):
            port(m, x, 2.05)
    with m.along((-9.2, -2.6), (8.6, -2.6)):
        for x, z in ((6.4, 1.5), (7.6, 2.4)):
            port(m, x, z, .27)
    _registry(m)


def _registry(m):
    """Her name and her port, painted round the stern as the law asks of a ship, over the numbers that say how deep she lies, and two windows of the crew's."""
    for text, s, z, size, step in (("MATILDE", HULL.near(-8.1, 6.6), 3.12, .62, .58), ("PUERTO ROSA", HULL.near(-8.35, 6.35), 2.56, .27, .3)):
        for k, sign in enumerate(text):
            if sign != " ":
                _on_hull(m, sign, s + k * step, z, size, "#245c55")
    for k, sign in enumerate(("20", "18", "16", "14", "12")):
        _on_hull(m, sign, HULL.near(-7.1, 7.2), 2.3 - .3 * k, .15, IVORY)
    with m.along((-9.2, 4.2), (-9.2, 1.4)):
        for x in (.35, 1.65):
            port(m, x, 1.85, .27)


def _on_hull(m, text, s, z, size, paint):
    """A few letters flat on the house's skin, turned with it where it bends."""
    p, out = HULL.at(s)
    with m.at(*p, 0, turn=math.degrees(math.atan2(out[1], out[0])) + 90):
        words(m, text, 0, z, size, "block", paint, -.02)


def _upper(m):
    """The floor over it, set back from the stern. One slab runs right round it over the windows, and three red lines run round the parapet."""
    at = DECK.near
    bow, side, back = (at(8.6, 2.3), 4.6, at(2.6, 7.4), 6.), (at(-2.5, 7.4), 4.6, at(-4.4, 4.3), 6.), (at(.5, -2.6), UPPER + .03, at(5.5, -2.6), 6.)
    door = (at(-4.4, 2.6), UPPER + .03, at(-4.4, 1.5), 6.)
    bent(m, DECK, UPPER, ROOF + .5, (bow, side, back, door), MINT, [(z, z + .07, RED) for z in (6.82, 6.99, 7.16)])
    for (a, z0, b, z1), plan, rows, foot in ((bow, [("suite", 10, 0), ("cigars", 3, .02)], 2, .06), (side, [("living", 11, .3)], 2, .06), (back, [("suite", 5, .1)], 3, .1),
                                             (door, [("suite", 2, 0)], 2, .6)):
        ribbon(m, DECK, a, b, z0, z1, plan, ABOVE, IVORY, IVORY, rows, foot=foot)
    brow(m, DECK, at(-1.5, 7.4), at(1.5, 7.4), 6.12, .5, tint=IVORY)
    parapet(m, DECK, ROOF + .5, .5, tint=IVORY, caps="")
    floor(m, "stone", shape(DECK, -.1), ROOF, cut=3., tint="#cfc8b8")
    with m.along((-4.4, -2.6), (8.6, -2.6)):
        for x in (2.6, 11.3):
            port(m, x, 5.3, .27)
    with m.along((8.6, -2.6), (8.6, 7.4)):
        port(m, 2.8, 5.3, .27)
    return bow, side, back, door


def _weather(m, above):
    """What salt does to a ship, on land as well: rust under every stanchion and porthole, black water under every rim and sill, a tide mark round the foot. above: the
    windows of the upper floor, which stay clear."""
    side, tower = (HULL.near(8.6, -.42), HULL.near(8.6, .77)), round_arc(1.75, -90, 270, *TOWER, 26)
    strip = tower.near(.72, 9.1), tower.near(-.72, 9.1)
    for way, a, b, z, high, much in ((AFT, 0., None, 4.2, 1.25, .62), (tower, 0., strip[0], 9.06, 2.2, .5), (tower, strip[1], None, 9.06, 2.2, .5), *((DECK, a, b, 4.56, .8, .55) for a, z0, b, _ in above if z0 > 4.5)):
        wrap(m, "streaks", way.line(a, b), z, high, much)
    wrap(m, "streaks", shape(DECK), ROOF + .5, 1.05, .6, closed=True)
    for a, b in ((0., side[0]), (side[1], None)):
        wrap(m, "splash", HULL.line(a, b), FLOOR, .62, .6)
    _runs(m, above)
    with m.along((-4.4, -2.6), (8.6, -2.6)):
        downpipe(m, .9, UPPER + .02, ROOF, tint=MINT)
    with m.along((8.6, -2.6), (8.6, 7.4)):
        downpipe(m, 1.75, FLOOR, ROOF, tint=MINT)


def _runs(m, above):
    """Single runs of rust and black water, each from a bolt or a crack of its own, at uneven distances round the ship and the land it lies on."""
    for way, z, what, gap, high, holes in ((AFT, 4.2, "rustrun", 1.5, .95, ()), (DECK, 6.1, "drip", 2.3, 1.1, above), (LAND, FLOOR - .15, "rustrun", 2.4, 1.3, ())):
        for s in np.arange(.8, way.long - .6, gap):
            s += m.rnd(-.4, .4)
            if m.chance(.62) and all(s < a - .2 or s > b + .2 for a, _, b, _ in holes):
                p, out = way.at(s)
                with m.at(*p, 0, turn=math.degrees(math.atan2(out[1], out[0])) + 90):
                    stain(m, what, 0, z, m.rnd(.2, .42), high * m.rnd(.6, 1.1), m.rnd(.55, .9), -.012)


def port(m, x, z, r=.34, ring_="white"):
    """A ship's round window in a wall's frame, with a lid of its own against the rain, and what has run out of its bolts. 212 triangles."""
    with m.at(x, 0, z):
        stain(m, "rustrun", m.rnd(-.08, .08), .03 - r, m.rnd(.3, .5), m.rnd(.55, 1.1), m.rnd(.5, .85), -.004)
        with m.at(tip=90):
            lathe(m, "gloss", [(r, .004), (r * .6, .016), (0, .02)], seg=14, limit=60, tint="#26424a")
        porthole_ring(m, 0, 0, r, tint=ring_, stuff="gloss", seg=16)
        line = [(p[0], 0, p[1]) for p in arc(r + .1, 0, 180, 8)]
        sweep(m, "stucco", [(0, 0), (.035, 0), (.035, .16), (0, .17)], line, up=(0, -1, 0), smooth=True, cut=9., limit=50, tint=IVORY)


def _aft(m):
    """The open deck over the stern: planks, a shuffleboard court, two long chairs, and the umbrella from the first-class pool."""
    floor(m, "dock", AFT.line(out=-.1), UPPER + .02, cut=3., tint="#e2c9a2")
    bent(m, AFT, UPPER, 4.2, tint=MINT, stripes=[(3.94, 4.01, RED)]), parapet(m, AFT, 4.2, .5, tint=IVORY), ship_rail(m, AFT, 4.24, .62, 2, out=-.07)
    shuffleboard(m, -7.5, 2.3, UPPER + .024)
    for y in (5.7, 4.7):
        sunbed(m, -5.6, y, 90, RED, "white", stuff="dock", z=UPPER + .02, pillow=IVORY)
    furniture.umbrella(m, -5.9, -.6, UPPER, 1.5, 2.5, "round", (RED, IVORY), plain=True)
    for x, y, t in ((-5.1, -.9, 70), (-6.8, -.4, -100)):
        chair(m, x, y, t, IVORY, RED, UPPER + .02)
    ring(m, -9.34, 2.4, 4.5, .3, .07, RED, IVORY, 90, 90)


def shuffleboard(m, x, y, z, wide=1.5, long=7.):
    """The game of every crossing: two triangles of numbers painted on the deck, head to head, a cue and a few discs left lying. 130 triangles."""
    at = lambda u, v: (x + u * wide / 2, y + v * long / 2, z)
    lines = [((-1, v), (1, v)) for v in (-1, -.8, 0, .8, 1)] + [((s, -1), (s, 1)) for s in (-1, 1)]
    for v in (-1, 1):
        lines += [((-1, .8 * v), (0, .3 * v)), ((1, .8 * v), (0, .3 * v)), ((0, .8 * v), (0, .5 * v)), ((-.6, .6 * v), (.6, .6 * v))]
    for a, b in lines:
        p, q = np.array(at(*a)), np.array(at(*b))
        side = np.array([-(q - p)[1], (q - p)[0], 0]) / np.linalg.norm(q - p) * .025
        m.quads("gloss", [[p - side, q - side, q + side, p + side]], tint="white")
    for k, (u, v, paint) in enumerate(((.2, .7, RED), (-.3, .5, RED), (.5, .9, "#23282b"), (-.1, -.1, "#23282b"), (.35, .55, "#23282b"))):
        lathe(m, "gloss", [(.08, 0), (.08, .022), (0, .024)], *at(u, v), 9, limit=50, tint=paint)
    beam(m, "gloss", at(.95, .3), at(1.05, .85), .025, .025, bevel=0, tint=RED)


# the tower ----------------------------------------------------------------------------------------------------------------

def _tower(m):
    """The stair: a round tower with a strip of glass bricks up its front between two fins that stand out over its head."""
    x, y = TOWER
    way = round_arc(1.75, -90, 270, x, y, 26)
    strip, door = (way.near(.52, 9.2), 3.3, way.near(-.52, 9.2), 8.9), (way.near(.76, 9.1), FLOOR, way.near(-.76, 9.1), 2.62)
    bent(m, way, FLOOR, 9.5, (strip, door), IVORY, [(FLOOR, .66, DEEP), *[(z, z + .07, RED) for z in (9.1, 9.24)]])
    glass_bricks(m, way, *strip)
    for s in (strip[0] - .1, strip[2] + .1):
        p, out = way.at(s)
        with m.at(*p, 0, turn=math.degrees(math.atan2(out[1], out[0])) + 90):
            box(m, "stucco", (-.06, -.24, 3.), (.06, .1, 10.05), bevel=.03, cut=3., tint=MINT)
    lathe(m, "stucco", [(1.75, 9.5), (1.84, 9.5), (1.84, 9.62), (1.36, 9.66), (1.36, 9.86), (.86, 9.9), (.86, 10.06), (0, 10.12)], x, y, 0, 24, limit=40, tint=IVORY)
    lathe(m, "gloss", [(.05, 10.1), (.03, 10.9), (.06, 10.93), (.06, 10.98), (0, 11.)], x, y, 0, 8, limit=60, tint="white"), beam(m, "gloss", (x - .6, y, 10.62), (x + .6, y, 10.62), .03, .03, bevel=0, tint="white")
    _door(m, way, door)


def glass_bricks(m, way, s0, z0, s1, z1, size=.2, deep=.05):
    """A strip of glass bricks that follows a round wall, every brick a little greener or paler than the next. 4 triangles a brick."""
    marks, rows = np.linspace(s0, s1, max(2, round((s1 - s0) / size)) + 1), np.linspace(z0, z1, round((z1 - z0) / size) + 1)
    front, back = (np.array([p + n * off for p, n in map(way.at, marks)]) for off in (0., -deep))
    reveal(m, front, back, z0, z1, IVORY)
    for a, b in zip(back, back[1:]):
        with m.along(a, b):
            w = math.dist(a, b)
            m.quads("stucco", [[(0, 0, z0), (w, 0, z0), (w, 0, z1), (0, 0, z1)]], tint="#8fa39c")
            for lo, hi in zip(rows, rows[1:]):
                m.quads("gloss", [[(.012, -.02, lo + .012), (w - .012, -.02, lo + .012), (w - .012, -.02, hi - .012), (.012, -.02, hi - .012)]], tint=m.pick(("#cfeae2", "#b9ddd4", "#dff4ee", "#a8d2c8", "#c6e6f0")), vary=.06)


def _door(m, way, hole):
    """Two red leaves with a porthole each and three bright bars from edge to edge, glass over them."""
    marks = way.marks(hole[0], hole[2])
    front = np.array([way.at(s)[0] for s in marks])
    back = np.column_stack([front[:, 0], np.full(len(front), 8.92)])
    reveal(m, front, back, FLOOR + .012, hole[3], RED)
    a, b = back[0], back[-1]
    with m.along(a, b):
        w, top = math.dist(a, b), 2.3
        pane(m, cell(m, "living"), 0, top, w, hole[3], (-.9, FLOOR, 5.3, FLOOR + 3.1), 0, .95), bars(m, "gloss", [(0, top, w, top + .06)], -.05, 0, "lr", tint=IVORY)
        bars(m, "gloss", [(.01, FLOOR + .02, w / 2 - .006, top), (w / 2 + .006, FLOOR + .02, w - .01, top)], -.04, 0, tint=RED)
        bars(m, "steel", [(.05, z, w / 2 - .05, z + .025) for z in (.8, .88, .96)] + [(w / 2 + .05, z, w - .05, z + .025) for z in (.8, .88, .96)], -.052, -.04, tint="silver")
        for s in (-1, 1):
            with m.at(w / 2 + s * .36, -.04, 1.85, tip=90):
                lathe(m, "gloss", [(.15, .004), (0, .01)], seg=12, tint="#26424a"), lathe(m, "steel", [(.2, 0), (.19, .02), (.15, .02)], seg=12, limit=50, tint="silver")
            tube(m, "steel", [(w / 2 + s * .07, -.04, 1.1), (w / 2 + s * .07, -.1, 1.14), (w / 2 + s * .07, -.1, 1.52), (w / 2 + s * .07, -.04, 1.56)], .014, 6, tint="silver")


def _canopy(m):
    """A round slab over the steps with the ship's name standing on its edge, and a line of light along it."""
    y, r = 8.6, 2.3
    lathe(m, "stucco", [(0, 2.76), (r - .08, 2.76), (r, 2.8), (r, 2.94), (r - .06, 3.), (0, 3.04)], 0, y, 0, 30, limit=40, tint=IVORY)
    tube(m, f"neon_{NEON}", [(*p, 2.87) for p in arc(r + .018, 24, 156, 14, 0, y)], .008, 5, end="none")      # a thin one: its light grows with the glass
    for s in (-1, 1):
        rod(m, "gloss", (1.3 * s, 10.3, FLOOR), (1.3 * s, 10.3, 2.77), .055, 10, end="none", tint=RED), lathe(m, "gloss", [(.12, 0), (.12, .03), (.07, .06)], 1.3 * s, 10.3, FLOOR, 10, limit=50, tint="white")
    downlights(m, [(0, 10.1, 2.76), (-.9, 9.7, 2.76), (.9, 9.7, 2.76)])
    with m.along((1.6, 10.28), (-1.6, 10.28)):
        with m.at(1.6, 0, 3.4):
            letters.raised(m, "gloss", letters.lay("MATILDE", "plain", .46, 2.8, .04), .07, .035, RED, "white", 0., back=True)
        bars(m, "steel", [(.2, 3.1, 3., 3.13), *[(x, 2.98, x + .03, 3.1) for x in (.5, 1.585, 2.67)]], -.02, .01, tint="silver")


# what stands on the roof ------------------------------------------------------------------------------------------------

def _bridge(m):
    """Where he takes his coffee: windows all round the front, a slab like the peak of a cap, and an aerial that still turns when it blows."""
    at = BRIDGE.near
    look, door = (at(1.6, 3.55), 7.95, at(6.6, 3.55), 8.85), (at(4.1, 4.2), ROOF + .012, at(3.1, 4.2), 9.)
    bent(m, BRIDGE, ROOF, 9.2, (look, door), IVORY, [(7.55, 7.62, RED)])
    storey = ROOF, ROOF + 3.1
    ribbon(m, BRIDGE, look[0], look[2], look[1], look[3], [("living", 10, 0), ("gallery", 7, .2), ("-living", 6, 0)], storey, DEEP, IVORY, 1, .9)
    ribbon(m, BRIDGE, door[0], door[2], ROOF + .012, 9., [("living", 1, .3)], storey, RED, IVORY, 1, foot=1.1)
    brow(m, BRIDGE, 0, BRIDGE.long, 9.2, .5, .15, IVORY), floor(m, "stucco", shape(BRIDGE), 9.374, cut=3., tint=IVORY)
    lathe(m, "gloss", [(.16, 9.38), (.06, 9.5), (.05, 9.95), (0, 9.96)], 4.1, .9, 0, 8, limit=50, tint="white")
    with m.at(4.1, .9, 9.98, turn=28):
        box(m, "gloss", (-.75, -.06, 0), (.75, .06, .13), bevel=.02, tint="white"), box(m, "gloss", (-.75, -.063, .04), (.75, .063, .08), bevel=0, tint=RED)
    for x in (2.6, 5.6):                                         # two lamps to look for a pier with
        lathe(m, "gloss", [(.03, 0), (.03, .3)], x, -.9, 9.38, 6, tint="white")
        with m.at(x, -.9, 9.78, tip=98):
            lathe(m, "gloss", [(0, -.16), (.13, -.1), (.17, .1), (.15, .1), (.15, .055)], seg=12, limit=50, tint="white"), lathe(m, "gloss", [(.15, .06), (0, .05)], seg=12, tint="#dfeef0")


def _funnel(m, x=-2.1, y=.3):
    """The chimney, as he wanted it: raked, in the colours of the line. 260 triangles."""
    a = np.linspace(0, 2 * math.pi, 21)
    at = lambda z, grow_=1.: np.stack([x + .7 * grow_ * np.cos(a), y + 1.02 * grow_ * np.sin(a) + .1 * (z - ROOF), np.full(21, z)], -1)
    for z0, z1, paint, out in ((ROOF, 9., RED, 1.), (9., 9.5, IVORY, 1.), (9.5, 9.85, RED, 1.), (9.85, 10.6, "#23282b", 1.)):
        m.grid("stucco", np.stack([at(z0, out), at(z1, out)]), tint=paint)
    for z in (8.97, 9.47, 10.52):
        m.grid("stucco", np.stack([at(z, 1.), at(z, 1.045), at(z + .08, 1.045), at(z + .08, 1.)]), tint="#23282b" if z > 10 else IVORY)
    m.grid("stucco", np.stack([at(10.6, 1.), at(10.6, .9), at(10.2, .9)]), tint="#1b1e20"), m.put("stucco", at(10.3, .92)[:-1], [(0, k, k + 1) for k in range(1, 19)], tint="#111213")
    tube(m, "steel", [(x, y - 1.05, ROOF), (x, y - .78, 9.7), (x, y - .74, 10.2)], .05, 7, tint="silver"), lathe(m, "steel", [(.05, 0), (.09, .1), (.09, .26), (0, .3)], x, y - .74, 10.15, 8, limit=50, tint="gold")
    for px, py in ((-3.3, 4.6), (-3.2, -1.3)):
        cowl(m, px, py)


def cowl(m, x, y, z=ROOF, high=.75, r=.17, turn=0.):
    """A ship's ventilator: a pipe that bends over and opens like a trumpet, red inside. 170 triangles."""
    with m.at(x, y, z, turn=turn):
        line = [(0, 0), (0, high * .6), (0, high * .8), (-.05, high), (-.17, high * 1.13), (-.34, high * 1.15)]
        wide, lean = (1., 1., 1., 1.15, 1.45, 1.8), (0, 0, 10, 42, 74, 90)
        a = np.linspace(0, 2 * math.pi, 11)
        net, lining = (np.array([[(q * w * math.cos(t), p[0] + q * w * math.sin(t) * math.cos(math.radians(l)), p[1] + q * w * math.sin(t) * math.sin(math.radians(l))) for t in a]
                                 for p, w, l in zip(line, wide, lean)]) for q in (r, r * .93))
        m.grid("gloss", net, tint="white"), m.grid("gloss", lining[:2:-1], tint=RED), m.grid("gloss", np.stack([net[-1], lining[-1]]), tint="white")
        m.put("gloss", lining[3, :-1], [(0, k, k + 1) for k in range(1, 9)], tint="#5a1d14")


def _dressed(m):
    """Every flag in the locker, from the mast down to the stern rail, as for the first day of a voyage."""
    a, b = np.array([0, 7.5, 10.86]), np.array([-9.12, 2.2, 4.95])
    at = lambda t: a + (b - a) * t - (0, 0, 2.2 * t * (1 - t))
    tube(m, "steel", [at(t) for t in np.linspace(0, 1, 13)], .008, 4, end="none", tint="charcoal")
    paints = ((RED, IVORY), ("#f2c230", "#23406e"), (IVORY, "#23406e"), ("#23406e", IVORY), (RED, "#f2c230"), (IVORY, RED), ("#23406e", "#f2c230"))
    for k, t in enumerate(np.linspace(.08, .93, 22)):
        p, q, (one, two) = at(t), at(t + .028), paints[int(m.rnd(0, 6.99))]
        down, sway = np.array([0, 0, -.42]), np.array([m.rnd(-.06, .06), m.rnd(-.1, .1), 0])
        for lo, hi, paint in ((0, .5, one), (.5, 1, two)) if k % 2 else ((0, 1, one),):
            c = [p + (down + sway) * lo, p + (down + sway) * hi, q + (down + sway) * hi, q + (down + sway) * lo]
            rags(m, c, paint)


# the street side --------------------------------------------------------------------------------------------------------

def _street(m):
    """Round steps, a bed that follows the bow, and the propeller he had sent after him by rail."""
    for k, z in enumerate((.165, .03, -.11, -.25)):
        lathe(m, "stone", [(1.9 + .3 * k, FOOT + .05), (1.9 + .3 * k, z - .02), (1.88 + .3 * k, z), (0, z)], 0, 10.55, 0, 18, limit=40, first=20, sweep=140, tint=IVORY)
    planted(m, HULL, HULL.near(8.6, 3.1), HULL.near(2.4, 7.4), 1., ("croton 2 glossy 1", "ti agave", "periwinkle geranium"), .7, free=False)
    low = Way([(8.72, 7.1), (8.72, 10.72, 1.), (2.9, 10.72)])
    planted(m, low, 0, low.long, .94, ("hibiscus 3 schefflera 1", "leafy areca", "fern periwinkle"), .85)
    low = Way([(-3., 10.72), (-8.72, 10.72, 1.), (-8.72, 6.6)])
    planted(m, low, 0, low.long, .94, ("oleander 2 button 1 glossy 1", "areca leafy", "geranium arrow"), .8)
    trees(m, ("christmas", 9.1, 10.6, 5.2, 0), ("christmas", 8.5, 11.2, 4.1, 70), ("christmas", -9., 9.9, 5.6, 200), ("christmas", -8.2, 11.2, 4.5, 120), z=FLOOR + .1)
    rose(m, 6.2, 9.55, .98)
    x, y = -5.6, 9.1
    lathe(m, "stone", [(1.32, 0), (1.32, .24), (1.3, .26), (1.18, .26), (1.18, .16)], x, y, FLOOR, 24, limit=40, tint=IVORY), lathe(m, "stucco", [(1.2, .17), (0, .22)], x, y, FLOOR, 16, tint="#6a5440")
    turf(m, "periwinkle", x - .8, y - .8, x + .8, y + .8, 22, .3, FLOOR + .18)
    lathe(m, "stone", [(.42, .1), (.42, .5), (.34, .56), (.3, .95), (0, .95)], x, y, FLOOR, 16, limit=40, tint=SAND)
    propeller(m, x, y, FLOOR + 1.95)
    for s in (-1, 1):
        mooring(m, 2.35 * s, 11.35)
        with m.at(1.55 * s, 9.35, FLOOR):
            lathe(m, "stone", [(.3, 0), (.34, .05), (.34, .5), (.38, .54), (.38, .6), (.3, .6), (.28, .52)], seg=16, limit=40, tint=RED), lathe(m, "stucco", [(.3, .54), (0, .56)], seg=10, tint="#6a5440")
        grow(m, ("snake", 1.55 * s, 9.35, .95), z=FLOOR + .56, full=(0,))


def planted(m, way, s0, s1, wide, mix, high, free=True):
    """A bed that runs along a way with its kerb, grown full. free is one that stands by itself, the others lean on the house."""
    skirt(m, way, s0, s1, wide, .24, tint=IVORY, free=free)
    ends = [way.at(s) for s in way.marks(s0, s1, 1.2)]
    near, far = ([tuple(p + n * off) for p, n in ends] for off in (.1, wide - .1))
    with m.at(0, 0, FLOOR + .17):
        planting.thicket(m, far + near[::-1], mix, high, ground=None, plain=True, dense=1.15)


def _island(m, x, y, r):
    """A round bed in the floor by the pool, three palms in it: the only shade he allows."""
    ring = circle(r, 16, x, y)
    lathe(m, "stone", [(r + .1, 0), (r + .1, .2), (r + .08, .22), (r - .02, .22), (r - .02, .12)], x, y, FLOOR, 24, limit=40, tint=IVORY), floor(m, "soil", ring, FLOOR + .13, cut=2.)
    with m.at(0, 0, FLOOR + .14):
        planting.thicket(m, ring, ("croton 2 hibiscus 2 glossy 1", "ti", "periwinkle fern"), .55, ground=None, plain=True)
    trees(m, ("coconut", x - .1, y + .1, 7.9, 290), ("christmas", x + .6, y + .35, 4.3, 0), ("christmas", x + .2, y - .6, 5., 0), z=FLOOR + .1)


def rose(m, x, y, r, z=FLOOR + .003):
    """A compass rose laid into the floor. 130 triangles."""
    at = lambda far, a: (x + far * math.sin(math.radians(a)), y + far * math.cos(math.radians(a)))
    for k in range(8):                                           # the four long points lie over the four short ones
        far, high, paints = (r * .68, z, ("#e9b09c", IVORY)) if k % 2 else (r, z + .002, (DEEP, "#f0cf9a"))
        for s, paint in zip((-1, 1), paints):
            p = [(x, y), at(r * .25, 45 * k + 22.5 * s), at(far, 45 * k)]
            m.put("stone", [(*q, high) for q in p], [(0, 1, 2) if s > 0 else (0, 2, 1)], np.tile((0, 0, 1.), (3, 1)), tint=paint)
    for out, wide, paint in ((1.12, .05, RED), (1.24, .03, DEEP)):
        lathe(m, "stone", [(r * out + wide, 0), (r * out, 0)], x, y, z, 28, tint=paint)


def propeller(m, x, y, z, r=1.05, blades=4, tint="#8d7443"):
    """A liner's bronze screw set up as a monument, facing the street, on a post behind its boss. 590 triangles."""
    with m.at(x, y, z, turn=14):
        box(m, "gloss", (-.09, -.4, -1.05), (.09, -.22, .1), bevel=.012, tint="#23282b")
    with m.at(x, y, z, turn=14), m.at(tip=-90):
        lathe(m, "brass", [(0, -.34), (.2, -.3), (.24, -.05), (.22, .18), (.1, .4), (0, .44)], seg=14, limit=40, tint=tint)
        t, s = np.meshgrid(.5 - .5 * np.cos(np.linspace(.2, 1, 8) * math.pi), np.linspace(-1, 1, 5), indexing="ij")
        wide = np.maximum(.13 * (1 - t), .44 * np.sqrt(np.clip(1 - ((t - .56) / .445) ** 2, .002, 1)))     # round like a clover leaf, narrow at its foot
        far, lean = .16 + (r - .16) * t, np.radians(62 - 34 * t)
        net = np.stack([s * wide * np.cos(lean) + .2 * t ** 2, far * np.cos(s * wide * .5), s * wide * np.sin(lean)], -1)
        for k in range(blades):
            with m.at(turn=360 / blades * k + 20):
                m.grid("brass", net, tint=tint, vary=.05), m.grid("brass", (net - ((1 - s ** 2) * (1 - t ** 9))[..., None] * (0, 0, .04)).transpose(1, 0, 2), tint=tint, vary=.05)


def mooring(m, x, y, tint="#23282b"):
    """A bollard ships were tied up to. 110 triangles."""
    lathe(m, "gloss", [(.24, 0), (.24, .05), (.14, .1), (.13, .42), (.21, .48), (.22, .56), (.14, .62), (0, .64)], x, y, FLOOR, 12, limit=45, tint=tint), lathe(m, "gloss", [(.222, .5), (.226, .55)], x, y, FLOOR, 12, tint=IVORY)


# the side by the sea ----------------------------------------------------------------------------------------------------

def _bay(m):
    """The saloon: a round bay of glass under a round balcony, and a companion ladder down to the pool."""
    x, y = 3., -1.
    way = round_arc(3., 212.2, 327.8, x, y, 10)
    ribbon(m, way, 0, way.long, FLOOR + .012, 3.4, [("living", 10, 0)], BELOW, IVORY, IVORY, 4, foot=.12), bent(m, way, 3.4, UPPER, tint=MINT)
    blocks(m, "gloss", [(x - .065, -2.72, FLOOR + .01) for x in (.535, 5.465)], [(x + .065, -2.59, 3.4) for x in (.535, 5.465)], "klr", IVORY)          # posts where it meets the wall
    lathe(m, "stucco", [(0, 3.5), (3.72, 3.5), (3.8, 3.55), (3.8, 3.68), (3.74, 3.74), (0, 3.74)], x, y, 0, 24, limit=40, first=180, tint=IVORY, sweep=180)
    box(m, "stucco", (-.3, -3.62, 3.54), (.9, -2.5, 3.735), bevel=.01, tint=IVORY)
    ship_rail(m, round_arc(3.7, 222, 334, x, y, 14), 3.74, 1., 4, post=1.45)
    flight(m, (-4.2, -3.6), (-.28, -3.6), FLOOR, 3.735, .9, "white", "dock", None, .95, rise=.2)
    drum(m, 4.4, -3.4, .32, .7, IVORY, z=3.74), chair(m, 3.8, -3.9, -60, IVORY, RED, 3.74), chair(m, 5.1, -3.1, 110, IVORY, RED, 3.74), telescope(m, 2., -4., 175, 3.74)
    downlights(m, [(2., -2.9, 3.5), (4., -2.9, 3.5)])


def _terrace(m):
    """A pool with round ends to swim lengths in, long chairs in a row, and a rail he still leans on at six in the morning."""
    pool_in(m, stadium(9., 3.9, -.8, -8.1), -5.8, SEA + .28, 4.2, -5.8, "stone", IVORY, tint="#dff2ec", band=DEEP, deep=("#2f9fb8", "#c9f5ec"))
    pool_lamps(m, [(-2.8, -6.17, 180), (1.2, -6.17, 180)])
    for y in (-7.4, -8.1, -8.8):
        m.quads("pooltiles", [[(-4.2, y - .09, BED + .004), (2.4, y - .09, BED + .004), (2.4, y + .09, BED + .004), (-4.2, y + .09, BED + .004)]], tint=DEEP)
    furniture.pool_ladder(m, 2.1, -6.2, FLOOR, 180), furniture.diving_board(m, -5.5, -8.1, FLOOR, -90, tint="white", grit=RED)
    for x, t in ((-3.1, 176), (-1.8, 183), (-.5, 179)):
        sunbed(m, x, -4.95, t, IVORY, "white", RED if x != -1.8 else None, stuff="dock", pillow=RED)
    furniture.umbrella(m, -7.6, -5.1, FLOOR, 1.5, 2.5, "round", (RED, IVORY), plain=True), drum(m, -7.6, -5.1, .5, .72, IVORY)
    for a in (20, 140, 265):
        chair(m, -7.6 + .95 * math.cos(math.radians(a)), -5.1 + .95 * math.sin(math.radians(a)), a + 90, IVORY, RED)
    ship_rail(m, LAND, FLOOR, 1.02, 4, post=1.9, s0=LAND.near(-HALF, -4.), s1=LAND.near(HALF, -3.6), out=-.13)
    _island(m, -7.9, -9.4, 1.15)
    for x, y, t in ((-4.6, -11.98, 0), (2.6, -11.98, 0)):
        ring(m, x, y, FLOOR + .62, .32, .075, RED, IVORY, t, 90)


def _band_shell(m, x=7.35, y=-8.6, turn=-118.):
    """The bar: three arches one inside the other, as on the front at Puerto Rosa, with a round counter in its mouth. 900 triangles with what stands on it."""
    with m.at(x, y, FLOOR, turn=turn, size=.92):
        steps = ((1.95, 0, .6, IVORY), (1.68, .6, 1.1, MINT), (1.41, 1.1, 1.6, RED), (1.14, 1.6, 2., IVORY))
        for k, (r, y0, y1, paint) in enumerate(steps):
            half_ring(m, r, r, y0, y1, paint, -1)
            if k < 3:
                half_ring(m, r, steps[k + 1][0], y1, y1, IVORY, -1)
        half_ring(m, 2.16, 1.95, 0, 0, RED, -1)
        for yy, r, way in ((2., 1.14, 1), (2.1, .42, -1)):
            p = [(u, yy, v) for u, v in arch(r)][::way]
            m.put("stucco", p, [(0, k, k + 1) for k in range(1, len(p) - 1)], tint=DEEP if way > 0 else RED)
        _shell_back(m), _bar(m)


def _shell_back(m):
    """What the sea sees of the bar: the speed lines of the house run over it, and a sun goes down between two rings."""
    half_ring(m, 2.16, 1.62, 1.15, 1.15, MINT, 1)
    for r, cuts in ((2.16, (0, .42, .54, .66, .78, 1.15)), (1.62, (1.15, 1.55, 1.67, 2.1))):
        for k, (y0, y1) in enumerate(zip(cuts, cuts[1:])):
            half_ring(m, r, r, y0, y1, (MINT, RED)[k % 2], 1)
    for k, (r0, r1) in enumerate(((1.62, 1.32), (1.32, 1.17), (1.17, .87), (.87, .72), (.72, .42))):
        half_ring(m, r0, r1, 2.1, 2.1, (MINT, RED)[k % 2], 1)


def _bar(m):
    """What stands in the mouth of the shell: a round counter with its stools, a shelf of bottles, a lamp."""
    counter = round_arc(1.35, 205, 335, 0, .75, 9)
    bent(m, counter, 0, 1.02, tint=IVORY, stripes=[(z, z + .06, RED) for z in (.66, .8, .94)])
    sweep(m, "stucco", [(-.28, 1.02), (-.28, 0)], [(*p, 0) for p in counter.line()], ring_closed=False, caps="", smooth=True, cut=9., tint=IVORY)
    for s, way in ((0., -1), (counter.long, 1)):                 # its two ends
        (p, out), high = counter.at(s), np.array((0, 0, 1.02))
        a, b = np.array((*p, 0.)), np.array((*(p - out * .28), 0.))
        m.quads("stucco", [[a, b, b + high, a + high][::way]], tint=IVORY)
    sweep(m, "dock", [(.14, 0), (.14, .05), (-.3, .05), (-.3, 0)], [(*p, 1.02) for p in counter.line()], smooth=True, ring_closed=True, caps="all", cut=9., limit=40, tint="#d9b98c")
    box(m, "dock", (-.9, 1.72, 1.3), (.9, 1.98, 1.34), bevel=0, tint="#d9b98c")
    for k in range(8):
        lathe(m, "gloss", [(.04, 0), (.04, .18), (.014, .24), (.014, .31), (0, .31)], -.75 + .21 * k, 1.84, 1.34, 6, limit=60, tint=m.pick(("bottle", "#c8862e", "#7a1f1a", "#dfeee6", "gold", "#2f6f8b")))
    lathe(m, "lamp", [(0, 0), (.1, .03), (.13, .1), (.1, .17), (0, .2)], 0, .3, 1.85, 9, limit=60, tint="#ffe0a6"), rod(m, "gloss", (0, .3, 2.03), (0, .3, 2.29), .01, 4, end="none", tint="white")
    for a in (222, 270, 318):
        stool(m, 1.85 * math.cos(math.radians(a)), .75 + 1.85 * math.sin(math.radians(a)), RED, .74, "white", 0.)


def arch(r, foot=.35, steps=14):
    """A half round on two short uprights, as (x, z) from right to left over the top."""
    return [(r, 0), *[(r * math.cos(a), foot + r * math.sin(a)) for a in np.linspace(0, math.pi, steps + 1)], (-r, 0)]


def half_ring(m, r0, r1, y0, y1, tint, way):
    """A band between two arches: way 1 shows its outer or back side, -1 its inner or front side."""
    a, b = (np.array([(x, y, z) for x, z in arch(r)]) for r, y in ((r0, y0), (r1, y1)))
    net = np.stack([a, b] if way < 0 else [b, a])
    m.grid("stucco", net, tint=tint)


def _service(m):
    """Abaft the bow window, where no passenger looks: the cold store's machine, gas, the bins, the meter."""
    cooler(m, 9.17, 1.9, 90), cooler(m, 9.17, -3.2, 90), bins(m, 9.3, -1.9, 90, ("#3a7f77", "charcoal")), gas(m, 8.84, -.75, 1, RED)
    with m.along((8.6, -2.6), (8.6, 7.4)):
        meters(m, 3.55, top=3.6)
