"""The third villa over the lagoon, whose guest fishes all day and looks at the stars at night: lapped boards, a shake roof cut off level for a lookout with a
telescope and a harbour light, a stair up to it, and an open corner by the door full of his tackle."""
import math

import numpy as np

from parts import animals, docks, fittings, furniture, gardens, marine_more, porch, props, signs
from parts.doors import Door
from parts.roofs import Style
from parts.windows import Window
from shop.mesh import unit
from shop.order import model
from shop.outline import rounded
from shop.solids import beam, box, lathe, panel, plate, post, rod

from . import lagoon_craft as craft
from . import lagoon_deck as deck
from . import lagoon_rooms as rooms
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_deck import BACK, DECK, DEEP, FRONT, HALF, WIDE

WALL, TRIM, STRONG = "seafoam", "white", "coral"
NOOK = (1.25, 2.55)                                            # the open corner at the front right begins here
EAVES, UP = (-HALF - .3, BACK - 1., HALF + .75, FRONT + .8, 4.02), (-1.72, -1.1, 1.72, 2.6, 5.98)      # the roof's two edges; short where the stair goes up
STAND = 6.06                                                   # the lookout's floor
LAND = (.1, .95)                                               # where the stair's landing crosses the roof, in y
HIGH, LOW = 2.75, 2.58                                         # the walls, and the left one under its short eave


@model("sol_overwater_villa_{:02d}", (3,), ground=None, tide=.35, dirt=1.)
def lookout(m, n):
    """Sea green boards under grey shakes, a white crossed rail high up, a red and white light; rods, traps and a bench for cleaning fish."""
    deck.stand(m, "square", .15, tall={(2, 4): 2.6, (0, 0): 2.35}), braced(m)
    deck.edging(m), deck.under(m)
    deck.boards(m, wide=.2, age=.55), deck.boards(m, [(*NOOK, HALF, FRONT, "x")], wide=.2, age=.55)
    deck.plunge(m, 0, coping="varnish", tint=rooms.WOOD, band="seafoam", inside="pooltiles", wet="teal", pale="umber", dress=barge)
    deck.steps(m), deck.banister(m, kind="timber", tint="white")
    shell(m), crown(m), stair(m), bedroom(m)
    entrance(m), nook(m), service(m), stern(m), rails(m)


def braced(m):
    """Slanting timbers bolted to the outer piles, as a harbour's are."""
    for x in (deck.COLS[0], deck.COLS[2]):
        for a, b in zip(deck.ROWS, deck.ROWS[1:]):
            s = math.copysign(1, x)
            strut(m, (x + s * .17, a, -.1), (x + s * .17, b, 1.15), (s, 0, 0))
    for a, b in zip(deck.COLS, deck.COLS[1:]):
        strut(m, (b, deck.ROWS[-1] + .17, -.1), (a, deck.ROWS[-1] + .17, 1.15), (0, 1, 0))


def strut(m, low, high, out):
    """A plank across two piles, on the side that out looks to. Its lower bolt is under water, so only the upper one is drawn."""
    low, high, out = (np.array(v, float) for v in (low, high, out))
    way = unit(high - low)
    beam(m, m.pick(docks.TIMBER), low - way * m.rnd(.08, .2), high + way * m.rnd(.08, .2), .05, .16, up=np.cross(out, way), cut=2., vary=.1)
    fittings.bolts(m, [high + out * .025], out, .03, "rust", docks.IRON, plain=True)


def barge(m, hull, low):
    """The tub of the pool planked and tarred like an old lighter, with two tyres on ropes where his skiff lies alongside."""
    for a, b in deck.sides(hull):
        long = math.dist(a, b)
        with m.along(a, b):
            for z in np.arange(low, -.1, .206):
                box(m, "dock", (-.04, -.04 - m.rnd(0, .008), z), (long + .04, 0, z + .196), bevel=0, cut=4, tint="#8a7562", vary=.16)
            for x, far in ((.4, .62), (1.78, .7)) if long > 3 else ():
                marine_more.fender(m, (x, -.05, -.06), -far, "tyre", .13, plain=True)


def window(w=.95, h=1.25, room="sheer", **more):
    """A white sash window of this house."""
    return Window(w, h, "sash", (2, 2), trim=TRIM, room=room, **more)


def slant(long, right):
    """The top edge of a wall that ends at one of the left corners, where the roof is lower for its short eave, from right to left. right: the corner is its right end."""
    top = [(0, DECK + LOW), (.26, DECK + HIGH), (long, DECK + HIGH)]
    return [(long - x, z) for x, z in top] if right else top[::-1]


def shell(m):
    """Lapped boards all round, leaving the corner by the door open, and glass to the sea."""
    x, y = NOOK
    look = dict(high=HIGH, tint=WALL, trim=TRIM, lap=True, age=.2)
    way_in = Door(.98, 2.12, "panel", STRONG, trim=TRIM, hood=None, room="lamp")
    rooms.boarded(m, (x, FRONT), (-HALF, FRONT), [(x, 0, way_in), (x + 2.35, .8, window(1.05, 1.3, "drapes", shutters="board", shade=STRONG))], crown=slant(x + HALF, True), **look)
    rooms.boarded(m, (HALF, y), (x, y), [], ends="none", **look)
    rooms.boarded(m, (x, y), (x, FRONT), [(1.45, .8, window(.9, 1.1))], ends="right", **look)
    rooms.boarded(m, (HALF, BACK), (HALF, y), [(4.9, .8, window())], spots=2, **look)
    rooms.boarded(m, (-HALF, FRONT), (-HALF, BACK), [(4.9, .8, window())], spots=2, **{**look, "high": LOW})
    rooms.boarded(m, (3.06, BACK), (HALF, BACK), [], ends="right", **look)
    rooms.boarded(m, (-HALF, BACK), (-3.06, BACK), [], ends="left", crown=slant(HALF - 3.06, False), **look)
    rooms.glazing(m, (-3.06, BACK), (3.06, BACK), leaves=5, slid={3: -1.}, high=4.02, wood="gloss", tint=TRIM, bars=(.34, .67), stile=.085)
    with m.along((-HALF, BACK), (HALF, BACK)):
        rooms.flanks(m, 2 * HALF, .73, "paint", "white")
    with m.along((-3.06, BACK), (3.06, BACK)):
        for y, flip in ((0, False), (.03, True)):
            panel(m, "paint", [(0, 4.1), (6.12, 4.1), (6.12, 4.36), (0, 4.36)], y=y, flip=flip, tint=TRIM)
        m.quads("paint", [[(x + .1, .03, 4.05), (x, .03, 4.05), (x, .03, 4.36), (x + .1, .03, 4.36)] for x in (-.1, 6.12)], tint=TRIM)          # on behind the boards beside the glass
    post(m, "paint", HALF - .03, y + .012, DECK, DECK + HIGH, .13, .05, tint=TRIM)          # closes the end of the long wall towards the open corner
    post(m, "gloss", HALF - .07, FRONT - .07, DECK, 4.2, .14, tint=TRIM)
    beam(m, "gloss", (x, FRONT - .07, 4.2), (HALF, FRONT - .07, 4.2), .12, .2, bevel=.006, tint=TRIM), beam(m, "gloss", (HALF - .07, y, 4.2), (HALF - .07, FRONT, 4.2), .12, .2, bevel=.006, tint=TRIM)
    tops.ceiling(m, [(x, y), (HALF, y), (HALF, FRONT), (x, FRONT)], 4.3, "paint", "haint")
    with m.along((HALF, BACK), (HALF, y)):                                  # a pair of oars crossed over a lifebelt on the long blank wall
        for s in (-1, 1):
            craft.paddle(m, (2.3 - s * .92, -.055 + s * .022, DECK + .8), (2.3 + s * .92, -.055 + s * .022, DECK + 2.05), "white", STRONG, both=False)
        props.hang(m, "lifering", 2.3, DECK + 1.44, y=-.07, light=True)


def crown(m):
    """The roof, the lookout on it with its rail, the telescope, a chair, and the light on its striped post."""
    tops.cut_hip(m, EAVES, UP, Style("shake", "#dce0de", TRIM, "haint", how=dict(step=.34, wide=(.19, .41), thick=.014)))
    x0, y0, x1, y1, _ = UP
    box(m, "gloss", (x0 - .1, y0 - .1, STAND - .24), (x1 + .1, y1 + .1, STAND - .036), bevel=.008, tint=TRIM)          # its top shows between the boards
    porch.deck(m, x0 - .12, y0 - .12, x1 + .12, y1 + .12, STAND, "x", "dock", None, .2, joists=False, age=.5)
    a, b = (x0 + .02, y0 + .02), (x1 - .02, y1 - .02)
    for p, q in (((b[0], b[1]), (a[0], b[1])), ((a[0], b[1]), (a[0], LAND[1])), ((a[0], LAND[0]), a), (a, (b[0], a[1])), ((b[0], a[1]), b)):
        porch.rail(m, (*p, STAND), (*q, STAND), "cross", .92, TRIM)
    for p in (a, b, (a[0], b[1]), (b[0], a[1]), (a[0], LAND[0]), (a[0], LAND[1])):
        post(m, "gloss", *p, STAND - .1, STAND + 1.04, .1, bevel=0, tint=TRIM), porch.plate_cap(m, *p, STAND + 1.04, .1, STRONG, .04, plain=True)
    things.telescope(m, .45, -.35, STAND, 160, 28)
    furniture.adirondack(m, -.75, .0, STAND, 185, STRONG)
    with m.at(1.1, 2.0, STAND):
        light(m)
    animals.gull(m, b[0], a[1], STAND + 1.08, 200)


def light(m, high=2.35, bands=6):
    """A harbour light: a post in red and white bands, a lantern with a tin hat."""
    step = high / bands
    for k in range(bands):
        lathe(m, "gloss", [(.085, k * step), (.085, (k + 1) * step)], seg=9, limit=60, tint=(STRONG, "white")[k % 2])
    lathe(m, "gloss", [(.17, high), (.19, high + .03), (.17, high + .06), (.0, high + .06)], seg=9, limit=50, tint="white")
    lathe(m, "gloss", [(.0, high - .01), (.17, high)], seg=9, limit=50, tint="white")
    lathe(m, "lamp", [(.1, high + .06), (.115, high + .14), (.1, high + .31), (0, high + .33)], seg=8, limit=70)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        rod(m, "gloss", (.15 * math.cos(a), .15 * math.sin(a), high + .05), (.15 * math.cos(a), .15 * math.sin(a), high + .35), .01, 5, end="none", tint="white")
    lathe(m, "gloss", [(.21, high + .33), (.2, high + .35), (.05, high + .48), (.03, high + .55), (0, high + .56)], seg=9, limit=50, tint=STRONG)
    lathe(m, "gloss", [(0, high + .329), (.21, high + .33)], seg=9, limit=50, tint=STRONG)


def stair(m):
    """Up the left side and over the roof to the lookout. It stands on two posts of its own."""
    x0, x1, going = -WIDE + .06, -WIDE + .78, .2
    n = 22
    rise, y0 = (STAND - DECK) / n, LAND[1]
    for k in range(1, n):
        y, z = y0 + going * (k - .5), STAND - rise * k
        beam(m, "dock", (x0 + .04, y, z - .02), (x1 - .04, y, z - .02), going + .02, .04, bevel=0, vary=.07)
    foot = y0 + going * n
    for x in (x0 + .02, x1 - .02):
        beam(m, "gloss", (x, y0 - .02, STAND - .13), (x, foot, DECK - .04), .045, .24, bevel=.005, cut=2, tint=TRIM)
        beam(m, "gloss", (x, y0, STAND + .92), (x, foot - .1, DECK + 1.0), .07, .045, bevel=.006, cut=2, tint=TRIM)
        for t in (.0, .33, .66, .97):
            y, z = y0 + (foot - .1 - y0) * t, STAND + (DECK - STAND) * t
            post(m, "gloss", x, y + .03, z - .12, z + .95, .06, bevel=.005, tint=TRIM)
    for y in LAND:
        beam(m, "gloss", (x0, y, STAND - .12), (UP[0], y, STAND - .12), .05, .2, bevel=.005, tint=TRIM)
        post(m, "gloss", x0 + .05, y, DECK, STAND - .05, .1, tint=TRIM)
    porch.deck(m, x0 - .02, LAND[0] - .04, UP[0] - .1, LAND[1] + .04, STAND, "y", "dock", None, .2, joists=False, age=.5)
    p, q = (x0 + .02, LAND[0], STAND), (UP[0], LAND[0], STAND)
    porch.rail(m, p, q, "cross", .92, TRIM), porch.rail(m, (x1, LAND[1], STAND), (UP[0], LAND[1], STAND), "cross", .92, TRIM)
    porch.rail(m, (x0 + .02, LAND[1], STAND), p, "cross", .92, TRIM)


def bedroom(m):
    """White boards, the bed along the wall so that he sees the water from his pillow, a chart, rods over the head."""
    rooms.chamber(m, -HALF + .06, HALF - .06, BACK, -.4, 2.62, ("paint", "white"), ("paint", "haint"), "bare", "#fff0d6")
    with m.at(-HALF + .06, -2.1, 0, turn=90):
        rooms.sleeping(m, 0, 0, 1.55, ("bluecheck", None), throw="coral", lamps="navy", stand=("gloss", "white"), rug=("kilim", "sky"), pillows=("coral", "navy"))
    with m.along((-HALF + .06, -.4), (HALF - .06, -.4)):
        rooms.framed(m, 4.3, 3.25, 1.5, 1., "map")
        props.hang(m, "lifering", 6.3, 3.3, light=True)
    rooms.paper_lamp(m, 1.2, -2.1, 3.65, .2, .6, "#e9dcc2")


def entrance(m):
    """A mat, a ship's lamp, boots on the step, a clock and a weather glass beside the door; planks over to the boardwalk, and the name on the rail next to them."""
    x = NOOK[0]
    with m.along((x, FRONT), (-HALF, FRONT)):
        fittings.bulkhead(m, x + .74, -.03, DECK + 1.82, .1, "gold")
        weather_glass(m, x - .91, DECK + 1.6)
    with m.at(2.02, DEEP - .1, 0, turn=180):
        things.nameplate(m, "El Faro", 1.45, .38, 0, DECK + .52, y=-.06, tint="navy", ink="white", trim="white", font="slab")
    things.wellies(m, -.74, FRONT + .16, DECK, 5)
    fittings.door_mat(m, 0, FRONT + .36, DECK, tint="straw")
    for k in range(7):
        beam(m, "dock", (-.9, DEEP + .11 + k * .2, DECK + .02), (.9, DEEP + .11 + k * .2, DECK + .02), .19, .04, bevel=0, vary=.08)
    for s in (-1, 1):
        beam(m, "dock", (s * .7, DEEP - .2, DECK - .06), (s * .7, DEEP + 1.36, DECK - .06), .08, .12, bevel=0)
    with m.at(-2.0, FRONT + .42, DECK):
        gardens.potted(m, "aloe", "bucket", .34, tint="white")
    with m.at(0, FRONT, 0, turn=180):
        signs.cutout(m, "marlin", -2.5, 3.5, 1.8)


def weather_glass(m, x, z):
    """A ship's clock over a barometer, brass on a varnished board. 190 triangles."""
    plate(m, "varnish", rounded(.24, .5, .1, 3, x, z), .02, y=-.045, back=False, tint=rooms.WOOD)
    for up, hands in ((.115, ((40, .05), (150, .035))), (-.115, ((-50, .055),))):
        with m.at(x, -.045, z + up, tip=90):
            lathe(m, "brass", [(.095, 0), (.095, .03), (.08, .038), (.074, .022)], seg=12, limit=50, tint="gold")
            craft.disc(m, "gloss", .076, .023, 12, tint="cream")
            for turn, far in hands:
                with m.at(turn=turn):
                    box(m, "gloss", (-.004, -.012, .024), (.004, far, .027), bevel=0, hide="b", tint="black")


def nook(m):
    """His corner: rods on the wall, a motor on a trestle, traps, floats, oars, the cool box and a stool."""
    x, y = NOOK
    with m.along((HALF, y), (x, y)):
        for z in (DECK + .5, DECK + 1.9):
            beam(m, "gloss", (.35, -.05, z), (1.75, -.05, z), .09, .05, up=(0, -1, 0), bevel=.005, tint=TRIM)
        for k in range(4):
            with m.at(.52 + .34 * k, -.11, DECK + .1, lean=m.rnd(-2, 2)):
                rod(m, "plastic", (0, 0, 0), (0, 0, .42), .014, 6, tint="charcoal"), rod(m, "plastic", (0, 0, .42), (0, 0, 2.3), .008, 5, taper=.4, tint=m.pick(("navy", "coral", "white", "teal")))
                lathe(m, "chrome", [(.0, -.03), (.04, -.03), (.04, .03), (0, .03)], 0, -.04, .5, 8, limit=50, tint="silver")
        props.floats(m, 2.2, DECK + 2.15, 4, .4, light=True)
    with m.along((x, y), (x, FRONT)):
        marine_more.oar(m, (.35, -.1, DECK), (.5, -.06, DECK + 2.1), "sand", STRONG), marine_more.oar(m, (.55, -.1, DECK), (.62, -.06, DECK + 2.1), "sand", STRONG)
        marine_more.hank(m, 2.5, DECK + 1.65)
    marine_more.trap(m, 3.25, 4.95, DECK, turn=8), marine_more.trap(m, 3.2, 4.9, DECK + .43, turn=-5)
    with m.at(1.95, 3.35, 0):
        for s in (-1, 1):
            for t in (-1, 1):
                beam(m, "bare", (s * .42, t * .22, DECK), (s * .42, 0, DECK + .74), .07, .05, bevel=0)
        beam(m, "bare", (-.55, 0, DECK + .76), (.55, 0, DECK + .76), .12, .08, bevel=.005)
        marine_more.outboard(m, 0, .02, DECK + .74, tint="white", turn=180)
    props.coolbox(m, 3.3, 3.25, DECK, 12)
    rooms.paper_lamp(m, 2.5, 4.1, 3.86, .13, .32, "#f3ead0")


def service(m):
    """Under the stair: what keeps its water warm, and the switch box, whose cable comes up from under the boardwalk."""
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        lathe(m, "gloss", [(0, DECK + .1), (.17, DECK + .1), (.18, DECK + .14), (.18, DECK + 1.16), (.14, DECK + 1.25), (0, DECK + 1.28)], 1.3, -.2, 0, 12, limit=50, tint="white")
        rod(m, "chrome", (1.24, -.2, DECK + 1.2), (1.24, -.2, DECK + 1.75), .014, 6), rod(m, "chrome", (1.36, -.2, DECK + 1.2), (1.36, -.2, DECK + 1.6), .014, 6)
        box(m, "steel", (.4, -.13, DECK + 1.05), (.7, 0, DECK + 1.5), bevel=.008, hide="f", tint="silver")
        box(m, "steel", (.42, -.138, DECK + 1.07), (.68, -.13, DECK + 1.48), bevel=.003, hide="f", tint="chalk")
        beam(m, "steel", (.708, -.06, DECK + 1.2), (.708, -.1, DECK + 1.33), .018, .018, tint="red")
        rod(m, "steel", (.55, -.06, DECK - .02), (.55, -.06, DECK + 1.06), .02, 6, end="none", tint="silver")


def stern(m):
    """The back deck: two chairs at the rail with four lines out, the bench where the catch is cleaned, a gull waiting for it."""
    furniture.adirondack(m, .2, -5.0, DECK, 170, STRONG), furniture.adirondack(m, 1.35, -4.9, DECK, 195, "white")
    marine_more.rods(m, .65, -DEEP + .16, DECK, 4, .5, 2.5, 180, 24)
    things.fish_table(m, 4.5, -5.6, DECK, 90, tint=TRIM)          # far enough back to leave the way round the corner of the house free
    for y, high in ((-DEEP + .1, 2.35),):
        post(m, "dock", WIDE - .1, y, DECK - .2, DECK + high, .1)
        box(m, "gloss", (WIDE - .22, y - .075, DECK + high - .32), (WIDE + .02, y - .045, DECK + high - .08), bevel=.006, tint=TRIM)
        fittings.bulkhead(m, WIDE - .1, y - .075, DECK + high - .2, .1, "gold")
    animals.pelican(m, deck.COLS[2], deck.ROWS[4], 2.6, -20), animals.gull(m, 3.9, -6.2, DECK, 30)
    with m.at(.78, -4.5, DECK):
        marine_more.fishbox(m, 0, 0, 0, .6, .4, .3, 10, "white", ice=True)


def rails(m):
    """White crossed rails to the boardwalk and along the right."""
    p, q = WIDE - .1, DEEP - .1
    for line in ([(-1.05, q), (-3., q), (-p, q)], [(p, q), (3., q), (1.05, q)], [(p, -4.2), (p, -2.1), (p, 0.), (p, 2.1), (p, 4.2), (p, q)]):
        for a, b in zip(line, line[1:]):
            porch.rail(m, (*a, DECK), (*b, DECK), "cross", .92, TRIM)
        for a in line[:len(line) - (line[0] == (p, -4.2))]:          # the last post of the long one is the corner's, drawn already
            post(m, "gloss", *a, DECK - .1, DECK + 1.02, .1, tint=TRIM)
