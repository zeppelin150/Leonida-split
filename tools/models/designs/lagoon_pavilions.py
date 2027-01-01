"""The second villa over the lagoon: two small houses with pointed thatches set corner to corner, and a court under slats between them. A family has it: the
children sleep by the boardwalk, their parents by the sea, and a yellow slide goes from the deck into the water."""
import math

import numpy as np

from parts import animals, cloth, fittings, furniture, gardens, marine_more, props, signs_more
from parts.doors import Door
from parts.wear import free
from parts.windows import Window
from shop import letters
from shop.order import model
from shop.solids import beam, box, lathe, panel, post

from . import lagoon_craft as craft
from . import lagoon_deck as deck
from . import lagoon_rooms as rooms
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_deck import BACK, DECK, DEEP, FRONT, HALF, WIDE

SMALL = (-HALF, 1.55, -.72, FRONT)                             # the children's house: left, back, right and front
LARGE = (-.62, BACK, HALF, 1.)                                 # their parents'
SHADE, BOARDS = "turquoise", "#f6e8cf"


@model("sol_overwater_villa_{:02d}", (2,), ground=None, tide=.35, dirt=.8)
def pavilions(m, n):
    """White boards, turquoise louvres, a yellow door in a slatted screen; a slide, a duck to ride on, small life jackets by the door."""
    deck.stand(m, "concrete", .15, "white", tall={(0, 0): 2.5, (0, 1): 3.9})
    deck.edging(m, tint=BOARDS), deck.under(m, SMALL), deck.under(m, LARGE)
    deck.boards(m, tint=BOARDS, age=.25, wide=.21)
    deck.boards(m, [(SMALL[2], LARGE[3], HALF, FRONT, "x"), (-HALF, BACK, LARGE[0], SMALL[1], "y")], tint=BOARDS, age=.25, wide=.21)
    deck.plunge(m, 0, coping="tiles", tint="white", band="turquoise", wet="turquoise", shell="paint", pale=SHADE, dress=submarine)
    deck.steps(m, tint=BOARDS), deck.banister(m, kind="timber", tint="white")
    for (x0, y0, x1, y1), z, rise, over, straw in ((SMALL, 4.7, 2.35, .52, "#f6ecd2"), (LARGE, 4.85, 2.9, .58, None)):      # the small one was done later
        tops.pointed(m, (x0, y0, x1, y1), z, rise, over, tint=straw)
        with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0):
            knob(m, z + rise + .2)
    small_house(m), large_house(m), court(m), front(m), play(m), rails(m)


def knob(m, z):
    """An upturned clay pot on the point of a thatch, which keeps the rain out of it."""
    lathe(m, "terracotta", [(0, -.1), (.3, -.12), (.27, .06), (.2, .2), (.12, .26), (.13, .31), (.05, .4), (0, .41)], 0, 0, z, 12, limit=45)


def submarine(m, hull, low):
    """What the children see in the tub of the pool: red below, a white line, brass portholes, a rudder and a screw astern."""
    for k, (a, b) in enumerate(deck.sides(hull)):
        long = math.dist(a, b)
        with m.along(a, b):
            for z0, z1, paint in ((low, low + .3, "coral"), (low + .3, low + .36, "white")):
                x0, x1 = -.004 * (k > 0), long + .004 * (k < 2)          # round its two corners towards the sea
                panel(m, "paint", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y=-.004, cut=9, tint=paint)
            for x in ((long / 2,), (long * .13, long / 2, long * .87), (long / 2,))[k]:          # clear of the rods it hangs by
                with m.at(x, -.002, low + .7, tip=90):
                    lathe(m, "brass", [(.17, 0), (.17, .02), (.145, .035), (.115, .03), (.115, .004)], seg=10, tint="gold")
                    craft.disc(m, "gelcoat", .117, .006, 10, tint="navy")
    back = hull.min(0)[0]
    with m.at(back - .1, 0, low + .22, turn=-90):
        marine_more.propeller(m, r=.2, stuff="brass", tint="gold")
    for z in (low + .02, low + .44):
        box(m, "paint", (back - .46, -.03, z - .02), (back, .03, z + .02), bevel=0, hide="r", tint=SHADE)
    box(m, "paint", (back - .46, -.02, low - .06), (back - .24, .02, low + .52), bevel=.006, tint="yellow")


def louvred(w=1., h=1.2, room="sheer", panes=(1, 2), **more):
    """A casement between turquoise louvres."""
    return Window(w, h, "casement", panes, trim="white", hood=None, shutters="louvre", shade=SHADE, room=room, pitch=.062, **more)


def small_house(m):
    """The children's: two windows to the boardwalk, one to the side, a door to the shaded deck behind."""
    inner = Door(.86, 2.1, "louvre", SHADE, trim="white", hood=None, room="dark")
    parts = dict(front=[(1.54, .86, louvred(1.15, 1.2, "floral", (2, 2)))], left=[(1.95, .86, louvred(1., 1.2))], back=[(1.9, 0, inner)], right=[(3.05, .95, Window(.8, 1.05, "casement", (1, 2), hood=None, room="sheer"))])
    for side, put in parts.items():
        rooms.boarded(m, *rooms.side_of(SMALL, side), put, high=3.12 if side in ("left", "right") else 3.01, wide=.16, age=.3, spots=1 + (side == "left"))      # the roof is less steep at its ends
    with m.along(*rooms.side_of(SMALL, "back")):
        fittings.bulkhead(m, .8, -.02, DECK + 2.1, .11, plain=True)
        cloth.towel(m, .65, -.07, DECK + 1.35, 0, .5, .8, .7, tint="coral", second="white", stripes="across")


def large_house(m):
    """The parents': a wall of glass to the sea, their bed behind it, a window and a door to the court."""
    door = Door(1.5, 2.15, "glass", SHADE, double=True, trim="white", hood=None, room="lamp")
    rooms.boarded(m, *rooms.side_of(LARGE, "front"), [(1.35, 0, door)], high=3.28, wide=.16, age=.3)
    rooms.boarded(m, *rooms.side_of(LARGE, "right"), [(4.25, .86, louvred(1.0, 1.2))], high=3.28, wide=.16, age=.3, spots=2)
    rooms.boarded(m, *rooms.side_of(LARGE, "left"), [], high=3.28, wide=.16, age=.3, spots=2)
    with m.along(*rooms.side_of(LARGE, "left")):
        signs_more.mural(m, "turtle", 3.1, DECK + 1.5, 1.7, .97, y=-.022)
    x0, y0, x1, _ = LARGE
    rooms.glazing(m, (x0, y0), (x1, y0), leaves=4, slid={1: -1.}, high=4.05, wood="gloss", tint="white", bars=(.3,))
    with m.along((x0, y0), (x1, y0)):
        for y, flip in ((.03, False), (.06, True)):
            panel(m, "paint", [(0, 4.1), (x1 - x0, 4.1), (x1 - x0, 4.9), (0, 4.9)], y=y, flip=flip, tint="white")
        for x in (.06, x1 - x0 - .06):
            beam(m, "paint", (x, .02, DECK), (x, .02, 4.85), .14, .12, up=(0, -1, 0), bevel=.006, tint="white")
    rooms.chamber(m, x0 + .06, x1 - .06, y0, -.5, 2.62, ("smooth", "white"), ("paint", "seafoam"), "bare", "#fff0d6")
    rooms.sleeping(m, (x0 + x1) / 2 + .1, -.5, 1.7, ("quilt", "aqua"), throw="yellow", lamps="yellow", stand=("gloss", "white"), rug=("ragrug", None), pillows=("yellow", "coral"))
    rooms.paper_lamp(m, 1.7, -2.2, 3.6, .22, .6, "white")
    rooms.hangings(m, [(x0 + .42, y0 + .26, 0), (x1 - .4, y0 + .26, 0)], tint="white", second="aqua", stripes="down")


def court(m):
    """Between the houses: slats overhead, a shower with a surfboard for its back, a picnic table, a banana in a pot."""
    x1, y0, y1 = HALF - .1, LARGE[3], FRONT - .08
    tops.pergola(m, -.1, y0 + .75, x1, y1, 4.02, posts=[(x1, y1), (x1, y0 + 1.1), (.78, y1)], run="y", gap=.24, tint="white", over=.16, slat=(.04, .1))
    with m.at(3.42, y0 + .42, DECK, turn=-90):
        craft.shower(m, 2.2, "board", paint=craft.rays("coral", "cream"))
    things.trestle(m, 1.9, 3.1, DECK, 90, tint="#e3c08d", seat=SHADE)
    with m.at(-.28, 1.95, DECK):
        gardens.potted(m, "monstera", "glazed", .42, tint="white")
    fittings.string_lights(m, [(-.5, 1.9, 3.75), (1.6, 5.2, 3.85), (3.55, 2., 3.8)], .22, plain=True)
    with m.along(*rooms.side_of(LARGE, "front")), m.at(3.05, -.03, DECK + 1.42):
        tides(m)


def tides(m, w=.62, h=.8):
    """A blackboard with the day's tides in chalk, and a fish that one of the children has drawn."""
    box(m, "varnish", (-w / 2, -.03, -h / 2), (w / 2, 0, h / 2), bevel=.004, hide="f", tint=rooms.WOOD)
    panel(m, "smooth", [(.03 - w / 2, .03 - h / 2), (w / 2 - .03, .03 - h / 2), (w / 2 - .03, h / 2 - .03), (.03 - w / 2, h / 2 - .03)], y=-.033, cut=9, tint="#22302b")
    for z, high, font, text, ink in ((.28, .085, "marker", "MAREAS", "yellow"), (.13, .06, "marker", "alta 7:40", "white"), (.02, .06, "marker", "baja 13:55", "white")):
        letters.flat(m, "smooth", [(ink, letters.moved(letters.lay(text, font, high, fine=.07), 0, z))], -.036)
    a = np.linspace(.35, 2 * math.pi - .35, 9)
    fish = np.column_stack([.15 * np.cos(a) - .02, -.2 + .075 * np.sin(a)])
    for ring in (np.concatenate([fish, [(.2, -.27), (.2, -.13)]]),):
        letters.flat(m, "smooth", [("coral", [[ring]])], -.036)


def front(m):
    """The screen with the door, the name of the house, life jackets in three sizes, a plank over to the boardwalk between yellow boards."""
    a, b = (HALF, FRONT), (SMALL[2], FRONT)
    door = Door(.96, 2.08, "plank", "yellow", trim="white", hood=None, room="dark", step=False)
    with m.along(a, b):
        slats(m, 0, 3.2, [(-.02 + HALF, 1.0)])
        with m.at(HALF, 0, DECK):
            door.draw(m)
        panel(m, "gloss", [(HALF - .6, DECK), (HALF + .6, DECK), (HALF + .6, DECK + 2.26), (HALF - .6, DECK + 2.26)], y=.13, flip=True, tint="yellow")
        beam(m, "paint", (HALF - .55, .045, DECK + 2.235), (HALF + .55, .045, DECK + 2.235), .09, .18, up=(0, -1, 0), bevel=0, tint="white")
        things.nameplate(m, "Pelícano", 1.25, .34, 2.2, DECK + 1.92, y=-.1, tint="white", ink=SHADE, trim="yellow")
        for k, (x, size) in enumerate(((1.0, 1.), (1.42, .82), (1.74, .66))):
            with m.at(x, -.07, DECK + 1.3, size=size):
                props.hang(m, "lifejacket", 0, 0, light=True)
        with m.at(.34, -.06, DECK + 1.5):
            craft.mask(m, "coral")
        fittings.bulkhead(m, HALF - .74, -.09, DECK + 1.95, .1, plain=True, back="white")
    fittings.door_mat(m, 0, FRONT + .5, DECK, tint="aqua")
    for k in range(7):
        beam(m, "dock", (-.69 + k * .23, DEEP - .1, DECK + .02), (-.69 + k * .23, DEEP + deck.OUT, DECK + .02), .215, .035, bevel=0, tint=BOARDS, vary=.08)
    for s in (-1, 1):
        beam(m, "gloss", (s * .83, DEEP - .2, DECK + .05), (s * .83, DEEP + deck.OUT - .01, DECK + .05), .07, .1, bevel=.01, tint="yellow")
        beam(m, "paint", (-.8, DEEP + .75 + s * .4, DECK - .03), (.8, DEEP + .75 + s * .4, DECK - .03), .1, .06, bevel=0, tint="white")


def slats(m, x0, x1, doors, top=2.2):
    """Flat boards on edge one over the other with a finger's gap, on posts, left open where the doors are (middle, width)."""
    stops = [(c - w / 2 - .05, c + w / 2 + .05) for c, w in doors]
    for p, q in free(x0, HALF - SMALL[2], stops):
        for x in (p + .05, q - .05):
            beam(m, "paint", (x, .045, DECK), (x, .045, DECK + top + .08), .1, .18, up=(0, -1, 0), bevel=.006, tint="white")
        for z in np.arange(.16, top, .135):
            beam(m, "bare", (p + .02, -.055, DECK + z), (q - .02, -.055, DECK + z), .095, .022, up=(0, -1, 0), bevel=0, cut=2.4, tint="#e8c894", vary=.1)


def play(m):
    """Behind the children's house: a striped sail over the cushions, toys by the pool, washing in the wind, the duck, and the slide into the lagoon."""
    nests = [(-3.1, -.2, 10, "coral"), (-2.1, .5, -60, "yellow"), (-1.5, -.9, 40, "turquoise")]
    for x, y, turn, paint in nests:
        cloth.cushion(m, x, y, DECK + .01, .95, .95, .4, tint=paint, turn=turn, soft=1.)
    furniture.rug(m, -2.3, -.2, DECK + .003, 2.9, 2.4, 90, "plain", "white", "turquoise", "down", fringe=None)
    tops.sail(m, ((-HALF + .2, SMALL[1] - .25, 4.25), (LARGE[0] - .25, .45, 4.45), (LARGE[0] - .25, -3.3, 3.95), (deck.COLS[0] + .3, deck.ROWS[1] - .05, 4.0)), .3, "white", "coral", n=10,
              ties=((-HALF + .1, SMALL[1] - .02, 4.35), (LARGE[0], .5, 4.55), (LARGE[0], -3.35, 4.05), (*deck.COLS[:1], deck.ROWS[1], 4.05)))
    cloth.washing(m, (-WIDE + .28, deck.ROWS[1] + .1, 3.35), (-WIDE + .3, 2.9, 3.3), .2, ("shorts", "towel", "shirt", "towel", "shorts"), .95)
    with m.at(.55, -5.35, DECK, turn=150):
        craft.duck(m, .95)
    with m.at(-2.9, -5.2, DECK - .05):
        craft.hoop_of(m, .36, .1, ("coral", "white"))
    things.beach_ball(m, -1.25, -3.5, DECK), things.pail(m, -3.4, -3.3, DECK)
    craft.tower(m, 4.42, -4.3, tint="white", rail="yellow")
    craft.slide(m, 4.42, -4.7, DECK + 1.1, -8.85, .45, "yellow", "white")
    animals.pelican(m, deck.COLS[0], deck.ROWS[0], 2.51, 150)
    for x, paint in ((1.55, "white"), (2.75, "white")):
        furniture.lounger(m, x, -4.95, DECK, 180, "turquoise", paint, 30, towel="yellow" if x < 2 else None, plain=True)


def rails(m):
    """Nets all round, so that nobody small falls in."""
    p, q = WIDE - .1, DEEP - .1
    deck.net_rail(m, [[(x, q) for x in (-.95, -2.9, -p)] + [(-p, y) for y in (4.4, 2.2, 0., -2.2, -4.25)], [(.95, q), (2.9, q)] + [(p, y) for y in (q, 4.2, 2., -.2, -2.4, -3.6)]],
                  tint="white", net="aqua")
    post(m, "gloss", 1.75, -q, DECK - .1, DECK + 1., .08, tint="white")
