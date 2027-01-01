"""The fourth villa over the lagoon, for somebody with money and a quiet mind: dark boards, a door in an alcove of oiled wood, and a roof that flies up towards
the sea on raking orange posts, with a corner of glass under it."""
import math

import numpy as np

from parts import animals, cloth, fittings, gardens, household_more, roofs, rooftop
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.outline import circle, oblong
from shop.solids import beam, box, floor, lathe, rod

from . import lagoon_craft as craft
from . import lagoon_deck as deck
from . import lagoon_rooms as rooms
from .lagoon_deck import BACK, DECK, DEEP, FRONT, HALF, WIDE

DARK, OIL, SPOT = "#4a5054", "#d19a63", "orange"               # the boards, the wood, the one strong colour
LOW, RISE, LIP = 4.66, .19, 6.25                               # the roof's underside at its front edge, how fast it climbs, and where that edge is
PLAN = ((4.75, LIP), (-4.75, LIP), (-4.95, -5.35), (5.35, -6.35))
TEAK = "#eccfa4"
CHAIR = (3.98, -5.3)                                           # where the hanging chair is
WALL, NICHE, SPLIT = 2.84, (.95, 4.75), -.4                    # the walls' height; the alcove's half width and its back; where the bedroom ends
EDGE, FEET = 4.58, 4.84                                        # how far out the outer beams lie, and the posts under them stand: in line with the rail, clear of the walk


def under(x, y):
    """The roof's underside over a spot."""
    return LOW + (LIP - y) * RISE


@model("sol_overwater_villa_{:02d}", (4,), ground=None, tide=.35, dirt=.35)
def flying(m, n):
    """Tidy: a daybed with a cat on it, a chair hung from a beam, a dark pool in a tub of steel, a bath behind glass, panels on the roof."""
    deck.stand(m, "steel", .15, "slate", timber="steel", stain="charcoal")
    deck.edging(m, "steel", "charcoal"), deck.under(m)
    deck.boards(m, tint=TEAK, age=.05, wide=.16), deck.boards(m, [(-NICHE[0], NICHE[1], NICHE[0], FRONT, "x")], tint=TEAK, age=.05, wide=.16)
    deck.plunge(m, 0, coping="stone", tint="charcoal", band="charcoal", wet="teal", shell="steel", pale="charcoal", dress=ribbed)
    deck.steps(m, tint=TEAK, side="charcoal", steel=True), deck.banister(m, kind="chrome")
    roof(m), beams(m), shell(m), screens(m), alcove(m), bedroom(m), terrace(m), outlook(m), approach(m)
    p, q = WIDE - .1, DEEP - .1
    deck.cable_rail(m, [[(-1.15, q), (-3., q), (-p, q)] + [(-p, y) for y in (4.3, 2.1, -.1, -2.3, -4.2)], [(1.15, q), (3., q), (p, q)] + [(p, y) for y in (4.3, 2.1, -.1, -2.3, -4.5, -q)] + [(3.75, -q)]])


def ribbed(m, hull, low):
    """Flat ribs of steel round the tub of the pool, and a line of light in its foot that lies on the water at night."""
    for a, b in deck.sides(hull):
        long = math.dist(a, b)
        with m.along(a, b):
            for x in np.linspace(.03, long - .03, round(long / .5) + 1):
                box(m, "steel", (x - .02, -.06, low), (x + .02, 0, -.06), bevel=0, hide="ft", cut=3, tint="charcoal")
            box(m, "steel", (-.06, -.075, low - .03), (long + .06, 0, low), bevel=0, hide="f", cut=4, tint="charcoal")
            box(m, "led", (0, -.07, low - .045), (long, -.03, low - .03), bevel=0, hide="t", cut=4, tint="#ffd9a0")


def roof(m):
    """Standing seams over a soffit of oiled boards, a dark steel edge, two rows of panels, a skylight over the bath."""
    top, low = [np.array([(x, y, under(x, y) + up) for x, y in PLAN]) for up in (.17, 0.)]
    roofs.cover(m, "seam", top, "#5c666c", age=.1)
    with roofs.laid(m, low) as flat:
        floor(m, "varnish", flat, 0, cut=1.1, flip=True, tint=OIL)
    for a, b in zip(low, np.roll(low, -1, 0)):
        beam(m, "steel", a + (0, 0, .09), b + (0, 0, .09), .05, .25, bevel=.004, cut=2.4, tint="charcoal")
    steep = math.degrees(math.atan(RISE))
    with m.at(-1.9, 2.6, under(0, 2.6) + .172):
        rooftop.solar(m, 3, 2, steep, "seam")
    with m.at(2.3, -1.9, under(0, -1.9) + .172):
        rooftop.skylight(m, 1.1, 1.5, steep, "seam")
    rod(m, "steel", (3.3, 2.9, under(0, 2.9)), (3.3, 2.9, under(0, 2.9) + .6), .05, 9, tint="charcoal")


def beams(m):
    """Glued beams under the roof from edge to edge, and the steel that holds it up, leaning."""
    ends = {-EDGE: -5.27, -1.45: -5.6, 1.45: -5.85, EDGE: -6.13}
    for x, y in ends.items():
        a, b = (np.array([x, v, under(x, v) - .17]) for v in (LIP - .12, y))
        beam(m, "varnish", a, b, .13, .34, bevel=.006, cut=1.6, tint=OIL)
    for s, far, back in ((-1, -4.75, 1.1), (1, -5.5, 2.2)):
        for foot, tops in (((s * FEET, 2.6), (4.35, .9)), ((s * FEET, -2.0), (-.3, -3.7))):
            for y in tops:
                strut(m, (*foot, DECK), (s * EDGE, y, under(0, y) - .34))
        strut(m, (s * FEET, far + back, DECK), (s * EDGE, far, under(0, far) - .34))
    beam(m, "steel", (1.45, CHAIR[1], under(*CHAIR) - .38), (EDGE, CHAIR[1], under(*CHAIR) - .38), .08, .08, bevel=0, tint="charcoal")


def strut(m, a, b):
    """A round post with a shoe on the deck and a plate under its beam."""
    a, b = np.array(a, float), np.array(b, float)
    rod(m, "gloss", a + (0, 0, .03), b, .052, 10, tint=SPOT)
    box(m, "steel", (a[0] - .1, a[1] - .14, DECK), (a[0] + .1, a[1] + .14, DECK + .03), bevel=.004, hide="b", tint="charcoal")
    box(m, "steel", (b[0] - .08, b[1] - .16, b[2] - .015), (b[0] + .08, b[1] + .16, b[2] + .01), bevel=.004, tint="charcoal")


def shell(m):
    """Dark boards on three sides, smoked glass between them and the roof, and clear glass from deck to roof round the corner by the sea."""
    n, y = NICHE
    look = dict(high=WALL, tint=DARK, trim=DARK, wide=.13, age=0., foot=.08, ends="none")
    strip = lambda w, h, room, **more: Window(w, h, "fixed", (1, 1), trim="charcoal", room=room, hood=None, wide=.06, **more)
    rooms.boarded(m, (HALF, FRONT), (n, FRONT), [(1.75, .35, strip(.5, 2.2, "lamp")), (2.35, .35, strip(.22, 2.2, "lamp"))], **look)
    rooms.boarded(m, (-n, FRONT), (-HALF, FRONT), [], **look)
    rooms.boarded(m, (-HALF, FRONT), (-HALF, BACK), [(2.3, 1.75, strip(3.2, .55, "gap"))], **look)
    rooms.boarded(m, (HALF, SPLIT), (HALF, FRONT), [(3.1, 1.75, strip(3.6, .55, "gap"))], **look)
    top = DECK + WALL
    eaves = lambda x, y: under(x, y) + .02
    rooms.high_glass(m, (HALF, FRONT), (-HALF, FRONT), top, eaves, 6, solid="smoked")
    rooms.high_glass(m, (-HALF, FRONT), (-HALF, SPLIT), top, eaves, 5, solid="smoked"), rooms.high_glass(m, (HALF, SPLIT), (HALF, FRONT), top, eaves, 5, solid="smoked")
    rooms.high_glass(m, (-HALF, SPLIT), (-HALF, BACK), top, eaves, 3)
    steel = dict(wood="steel", tint="charcoal", stile=.05, high=4.2, head=.1)
    rooms.glazing(m, (-HALF, BACK), (HALF, BACK), leaves=6, slid={3: 1., 2: -1.}, **steel), rooms.glazing(m, (HALF, BACK), (HALF, SPLIT), leaves=3, **steel)
    rooms.high_glass(m, (-HALF, BACK), (HALF, BACK), 4.3, eaves, 6), rooms.high_glass(m, (HALF, BACK), (HALF, SPLIT), 4.3, eaves, 3)
    for s in (-1, 1):
        beam(m, "steel", (s * (HALF - .03), BACK + .04, DECK), (s * (HALF - .03), BACK + .04, under(0, BACK)), .1, .1, up=(0, 1, 0), bevel=0, tint="charcoal")


def screens(m):
    """Sliding screens of oiled slats on a steel track: one before the corner of the front, one round it on the side, half over the long window."""
    for a, b, x0, x1 in (((HALF, FRONT), (NICHE[0], FRONT), .05, 1.36), ((HALF, SPLIT), (HALF, FRONT), 3.72, 5.1)):
        with m.along(a, b):
            beam(m, "steel", (.02, -.06, DECK + 2.74), (math.dist(a, b) - .02, -.06, DECK + 2.74), .07, .1, up=(0, -1, 0), bevel=0, cut=9, tint="charcoal")
            for z in (DECK + .16, DECK + 1.4, DECK + 2.6):
                beam(m, "steel", (x0, -.07, z), (x1, -.07, z), .05, .03, up=(0, -1, 0), bevel=0, cut=9, tint="charcoal")
            for x in np.arange(x0, x1 - .04, .084):
                box(m, "varnish", (x, -.125, DECK + .06), (x + .05, -.086, DECK + 2.68), bevel=0, hide="fb", tint=OIL)


def alcove(m):
    """A niche lined with oiled wood, an orange door that turns on a pin, a narrow light beside it, a line of light overhead."""
    n, y = NICHE
    look = dict(high=2.6, tint=OIL, trim=OIL, wide=.1, age=0., foot=0, ends="none", stuff="varnish")
    door = Door(1.1, 2.35, "flush", SPOT, trim="charcoal", wide=.05, hood=None, knob="pull", step=False)
    side = Window(.34, 2.35, "fixed", (1, 1), trim="charcoal", wide=.05, hood=None, room="lamp")
    rooms.boarded(m, (n, y), (-n, y), [(.78, 0, door), (1.62, 0, side)], **look)
    rooms.boarded(m, (n, FRONT), (n, y), [], **look), rooms.boarded(m, (-n, y), (-n, FRONT), [], **look)
    box(m, "varnish", (-n, y, DECK + 2.58), (n, FRONT + .01, DECK + WALL), bevel=0, hide="tlr", tint=OIL)
    box(m, "steel", (-n, y - .06, DECK - .01), (n, y + .05, DECK + .016), bevel=0, hide="b", tint="charcoal")
    box(m, "lamp", (-.6, y + .34, DECK + 2.565), (.6, y + .37, DECK + 2.585), bevel=0, hide="t")
    with m.along((-n, FRONT), (-HALF, FRONT)):
        with m.at(1.42, -.03, DECK + 1.95):
            letters.raised(m, "chrome", letters.lay("MAREA", "plain", .22, space=.14), .025, 0, "silver", soft=0)


def bedroom(m):
    """Behind the glass: a wall of dark linen and slats, a white bed with an orange blanket, a bath that looks at the sea, a lamp like a moon."""
    floor(m, "stone", [(-HALF, BACK), (HALF, BACK), (HALF, SPLIT + .1), (-HALF, SPLIT + .1)], DECK - .012, cut=1.5, tint="#d8d4cc")
    for a, b, stuff, tint, high in (((-HALF + .05, BACK), (-HALF + .05, SPLIT), "smooth", "#d9cfc0", WALL), ((-HALF, SPLIT), (HALF, SPLIT), "smooth", "#cfc4b2", 4.4)):
        rooms.plain_wall(m, a, b, high, stuff, tint)
    with m.along((-HALF, SPLIT), (HALF, SPLIT)):
        for x in np.arange(1.0, 5.2, .14):
            box(m, "varnish", (x, -.06, DECK), (x + .07, -.0, DECK + 2.5), bevel=0, hide="fb", tint=OIL)
    rooms.sleeping(m, -.7, SPLIT - .07, 1.8, ("plain", "white"), throw=SPOT, lamps="charcoal", stand=("varnish", OIL), rug=("plain", "#b9b2a6"), pillows=(SPOT, "slate"))
    craft.bath(m, 2.65, -2.2, DECK, 90), picture(m)
    rooms.paper_lamp(m, 2.6, -1.9, 4.35, .3, 1.0, "white")
    rooms.hangings(m, [(-HALF + .45, BACK + .3, 0)], high=2.5, tint="#d9d2c4")


def picture(m):
    """Over the bath a large canvas with a low sun on it."""
    with m.along((-HALF, SPLIT), (HALF, SPLIT)):
        with m.at(6.35, -.03, 3.45):
            box(m, "canvas", (-.75, -.03, -.75), (.75, .02, .75), bevel=.006, hide="f", tint="#efe6d6")
            sea = oblong(1.5, .55, 0, -.475)
            letters.flat(m, "paint", [("charcoal", [[sea]]), (SPOT, [[circle(.34, 20, .18, .02)]]), ("#efe6d6", [[oblong(1.5, .03, 0, -.33)]]), ("slate", [[oblong(1.5, .05, 0, -.55)]])], -.034)


def terrace(m):
    """The back deck: a daybed the cat has taken, a hat on it, the hanging chair, a cooler with a bottle; on the right a surfboard in its rack."""
    craft.daybed(m, .15, -5.15, DECK, 180, 1.95, 1.55, ("varnish", OIL))
    animals.cat(m, -.35, -5.35, DECK + .47, 130, "curled", "siamese")
    sunhat(m, .78, -5.4, DECK + .475)
    craft.egg_chair(m, *CHAIR, DECK, 140, under(*CHAIR) - .42 - DECK, pad=SPOT)
    box(m, "stone", (1.35, -5.3, DECK), (1.75, -4.9, DECK + .36), bevel=.01, hide="b", tint="charcoal")
    with m.at(1.5, -5.1, DECK + .36):
        craft.bucket(m)
    with m.at(2.0, -6.2, DECK, tip=90):
        craft.fins(m, SPOT)
    with m.along((HALF, SPLIT), (HALF, FRONT)):
        for z in (DECK + .45, DECK + 1.45):
            beam(m, "steel", (5.45, 0, z), (5.45, -.3, z), .04, .04, tint="charcoal")
        with m.at(5.45, -.2, DECK + 1.1, tip=90):
            craft.surfboard(m, 2.15, craft.racer("white", SPOT, "charcoal"))


def sunhat(m, x, y, z):
    """A wide straw hat put down on something."""
    with m.at(x, y, z, turn=20, tip=4):
        lathe(m, "wicker", [(.25, .02), (.24, .035), (.13, .012), (.1, .03), (.09, .12), (.05, .14), (0, .14)], seg=14, limit=60, tint="straw")
        lathe(m, "canvas", [(.103, .028), (.096, .065)], seg=14, tint=SPOT)


def outlook(m):
    """On the left: two cooling units under the long window, and between the two pairs of posts a shower for the salt, on slats so that the wall stays dry."""
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        for x in (2.35, 3.35):
            rooftop.split(m, x, DECK + .25, tint="slate", drop=.1)
        for z in (DECK + .2, DECK + 2.2):
            beam(m, "steel", (4.62, -.02, z), (5.66, -.02, z), .05, .03, up=(0, -1, 0), bevel=0, hide="b", tint="charcoal")
        for x in np.arange(4.64, 5.62, .083):
            box(m, "varnish", (x, -.07, DECK + .03), (x + .05, -.032, DECK + 2.35), bevel=0, hide="f", tint=OIL)
        with m.at(5.14, -.132, DECK):
            craft.shower(m, 2.2, "pipe")
        rod(m, "chrome", (4.68, -.13, DECK + 1.5), (4.98, -.13, DECK + 1.5), .009, 6, tint="silver")
        for x in (4.7, 4.96):
            rod(m, "chrome", (x, -.07, DECK + 1.5), (x, -.13, DECK + 1.5), .007, 5, end="none", tint="silver")
        cloth.towel(m, 4.83, -.13, DECK + 1.5, 0, .24, .72, .6, .014, tint="white", second=SPOT)


def approach(m):
    """A steel plate over to the boardwalk with a lamp on either side, and three dark pots that stand in line."""
    box(m, "steel", (-.95, DEEP - .06, DECK - .01), (.95, DEEP + deck.OUT, DECK + .03), bevel=.004, tint="charcoal")
    floor(m, "dock", [(-.9, DEEP - .02), (.9, DEEP - .02), (.9, DEEP + deck.OUT - .04), (-.9, DEEP + deck.OUT - .04)], DECK + .034, cut=1, tint=TEAK)
    for s in (-1, 1):
        beam(m, "steel", (s * .8, DEEP - .1, DECK - .06), (s * .8, DEEP + 1.34, DECK - .06), .06, .1, bevel=0, tint="charcoal")
    for s in (-1, 1):
        box(m, "steel", (s * 1.15 - .045, DEEP - .3, DECK), (s * 1.15 + .045, DEEP - .21, DECK + .62), bevel=.004, hide="b", tint="charcoal")
        box(m, "lamp", (s * 1.15 - .05, DEEP - .305, DECK + .5), (s * 1.15 + .05, DEEP - .205, DECK + .56), bevel=0, hide="tb")
    for x, plant, size in ((-3.3, "agave", .5), (-2.45, "snake", .44), (-1.6, "agave", .5)):
        with m.at(x, FRONT + .42, DECK):
            gardens.potted(m, plant, "concrete", size, tint="charcoal")
    fittings.door_mat(m, 0, FRONT - .2, DECK, tint="charcoal")
    household_more.sandals(m, -.62, FRONT - .36, DECK, 8, SPOT), household_more.sandals(m, -.72, FRONT - .02, DECK, -14, "charcoal")
