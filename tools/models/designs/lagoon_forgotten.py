"""The fifth villa over the lagoon. The resort shut it after a storm and never came back to it. Its roof has sunk, one window is boarded up and the pool has
turned green, and the caretaker has lived in it ever since: a tin kitchen at the side, a hammock, crawfish kept under a net where the guests used to swim."""
import math

import numpy as np

from parts import animals, cloth, docks, fittings, furniture, gardens, marine_more, props, roofs, rooftop, signs_more, walls
from parts.doors import Door
from parts.wear import band, stain
from parts.windows import Window
from pictures.signs import drawing
from shop import letters
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, panel, plate, post, rod, tube

from . import lagoon_deck as deck
from . import lagoon_rooms as rooms
from . import lagoon_roofs as tops
from . import lagoon_things as things
from .lagoon_deck import BACK, DECK, DEEP, FRONT, HALF, WIDE

PINK, MINT, GREY = "#e9aba0", "#a9d6c2", "#e2e3df"
HIGH, RISE, MID = 2.85, 2.9, (BACK + FRONT) / 2
ROOF = tops.Sunk(FRONT - BACK, 2 * HALF, DECK + HIGH, RISE, .72, .5, .42)       # along x in a frame turned by a quarter, in which the right side is -y


@model("sol_overwater_villa_{:02d}", (5,), ground=None, tide=.45, dirt=1.7)
def forgotten(m, n):
    """Faded pink, mint that flakes, the resort's own advertisement roped over the hole in the roof, new leaf beside old, leaning piles."""
    piles(m)
    deck.edging(m, tint=GREY), deck.under(m)
    deck.boards(m, tint=GREY, age=.95, wide=.19), mends(m)
    deck.plunge(m, 0, coping="concrete", tint="#b9b3a2", band="green", inside="dark", wet="#7f8c2a", level=.3, pale="#a8a594", dress=for_sale)
    deck.steps(m, tint=GREY)
    with m.at(0, MID, 0, turn=90):
        ROOF.draw(m, (-1, -.8, 1.2, .3, .74), "#ced3d6")
        ROOF.patch(m, -1, 2.3, 4.0, .08, .52), ROOF.patch(m, 1, -3.6, -1.9, .3, .75)
        ROOF.banner(m, -1, -1.5, .84, advertisement(), 2.7, 3.7, 187)
        with m.at(3.1, .0, ROOF.top - .25):
            rooftop.aerial(m, 1.5, 0., guys=False)
    shell(m), bedroom(m), kitchen(m), front(m), stern(m), rails(m)


def for_sale(m, hull, low):
    """The tub of the pool: cracked, rusty and green, with a drain he has let into it, and in red paint, for whoever comes by boat, what swims in there."""
    for a, b in deck.sides(hull):
        long = math.dist(a, b)
        with m.along(a, b):
            band(m, "streaks", 0, long, -.1, 1., .9)
            band(m, "splash", 0, long, low, .34, .9, -.002, tint="#9fb07a")
            for x, kind in ((long * .12, "rustrun"), (long * .9, "drip"), (long * .52, "moss")):
                stain(m, kind, x, -.16, .5, .9, .9, -.004)
    (a, b) = deck.sides(hull)[1]
    with m.along(a, b):
        words = letters.lay("HAY LANGOSTA", "marker", fit=(2.9, .32), fine=.04)
        letters.flat(m, "paint", [("oxblood", letters.moved(words, 1.72, low + .36, 1.5))], -.013)
        rod(m, "rust", (3.2, .02, low + .62), (3.2, -.16, low + .6), .04, 8, tint="#9a6f58")
        stain(m, "moss", 3.2, low + .58, .2, .5, 1., -.012)


def advertisement():
    """RESERVE YA, the largest cloth they left behind. It lies upside down, for nobody here means to book."""
    line = [oblong(2.5, 3.5), oblong(2.38, 3.38)[::-1]]
    sun = [(paint, letters.moved(q, 0, .5, size=1.15)) for paint, q in drawing("sun")]
    words = letters.moved(letters.lay("¡RESERVE|YA!", "heavy", fit=(2.2, 1.15), fine=.03), 0, -.18)
    stars = [[star(.17, x, -1.2)] for x in (-.84, -.42, 0, .42, .84)]
    return [("#3f9690", [[oblong(2.7, 3.7)]]), ("cream", [line]), *sun, ("cream", words), ("mustard", stars)]


def star(r, x, z):
    """Five points round x, z."""
    a = np.radians(90 + 36 * np.arange(10))
    return np.column_stack([x + r * np.cos(a) * np.where(np.arange(10) % 2, .42, 1), z + r * np.sin(a) * np.where(np.arange(10) % 2, .42, 1)])


def piles(m):
    """Timber ones, two out of true, one that has been given a collar of concrete and one that has rotted through and hangs."""
    deck.stand(m, tint=GREY, tall={(2, 1): 3.5, (2, 0): 3.6}, gone=((0, 4), (2, 3), (0, 1)), stain=GREY)
    for (i, j), (dx, dy) in (((0, 4), (-.1, .13)), ((2, 3), (.1, -.06))):
        x, y = deck.COLS[i], deck.ROWS[j]
        with m.at(x + dx, y + dy, 0, lean=-math.degrees(math.atan(dx / 1.44)), tip=math.degrees(math.atan(dy / 1.44))):
            docks.pile(m, 0, 0, deck.LOW, 1.5, .15, "timber", deck.SEA, tint=GREY)
    x, y = deck.COLS[0], deck.ROWS[1]
    docks.pile(m, x, y, deck.LOW, 1.44, .15, "timber", deck.SEA, tint=GREY)
    lathe(m, "concrete", [(0, -1.5), (.36, -1.5), (.33, -.3), (.3, .9), (.12, .964)], x, y, 0, 10, limit=50, tint="#b5b0a4")


def mends(m):
    """New boards in the old deck, a sheet of ply, and a gap by the edge where one is missing."""
    for x0, x1, y in ((-2.9, -1.1, 6.05), (-3.0, -1.3, 5.84), (3.9, 4.95, -4.9)):
        beam(m, "bare", (x0, y, DECK + .012), (x1, y, DECK + .012), .17, .03, bevel=0, tint="#f0d9ae")
    box(m, "ply", (1.5, 5.62, DECK), (2.9, 6.35, DECK + .014), bevel=0, hide="b", tint="#d9c9a8")
    for x in (1.58, 2.82):
        for y in (5.7, 6.27):
            rod(m, "iron", (x, y, DECK + .01), (x, y, DECK + .02), .012, 5, tint="rust")
    beam(m, "bare", (2.1, tread(2), 1.4 - .72 + .03), (3.75, tread(2) + .03, 1.4 - .72 + .03), .25, .04, bevel=0, tint="#f0d9ae")


def tread(k):
    """The middle of one of the steps into the sea."""
    return deck.tread_at(k)[0] + .15


class Gap:
    """Where boards have come off a wall: a dark hollow, the ends of two laths across."""

    def __init__(self, w, h):
        self.w, self.h = w, h

    def hole(self, x, z):
        return (x - self.w / 2, z, x + self.w / 2, z + self.h)

    def draw(self, m):
        w, h = self.w / 2, self.h
        panel(m, "dark", [(-w, 0), (w, 0), (w, h), (-w, h)], y=.12, tint="black")
        ring = np.array([(-w, 0, 0), (-w, 0, h), (w, 0, h), (w, 0, 0), (-w, 0, 0)])
        m.grid("dark", [ring + (0, .12, 0), ring], tint="grey")
        for z in (self.h * .3, self.h * .75):
            beam(m, "bare", (-w - .05, .05, z), (w + .05, .05, z + .02), .05, .03, up=(0, -1, 0), bevel=0, tint=GREY)
        mid = -w + min(.17, w)                                          # what is left of the boards, broken off above and below
        for x0, x1, a, b, c in ((-w, mid, .3, .36, .2), (mid, w, .1, .05, .16)):
            plate(m, "paint", np.array([(x0, h - a * h), ((x0 + x1) / 2, h - b * h), (x1 - .004, h - c * h), (x1 - .004, h), (x0, h)]), .018, y=-.004, tint=PINK)
        plate(m, "paint", np.array([(mid, 0), (w, 0), (w, h * .2), ((mid + w) / 2, h * .13), (mid, h * .24)]), .018, y=-.004, tint=PINK)


def under_leaf(m, side):
    """What closes the gap between a side wall and the roof, which has sunk in the middle and not at the ends. side is the side of the roof, 1 or -1."""
    y = np.linspace(BACK, FRONT, 9)[::-side]
    high = ROOF.spot(side, y - MID, 1 - HALF / ROOF.d)[:, 2] - .05
    wall = lambda z, far=.03: np.column_stack([np.full(9, -side * (HALF - far)), y, np.broadcast_to(z, 9)])
    m.grid("dark", [wall(DECK + HIGH - .25), wall(high)], tint="grey"), m.grid("dark", [wall(high + .04, .05), wall(DECK + HIGH - .25, .05)], tint="grey")
    x = sorted((side * (HALF - .075), side * (HALF - .006)))
    for at, top in ((min(y), high[y.argmin()]), (max(y) - .08, high[y.argmax()])):          # and the corners, over the ends of their boards
        box(m, "dark", (x[0], at + .006, DECK + HIGH - .25), (x[1], at + .075, top + .045), bevel=0, hide="b", tint="grey")


# where the weather has got at the front, (x, z, half as wide, half as high): round the painted sun and not behind it, or one couldn't make out its face
WORN = ((1.3, 4.45, .95, .5), (2.6, 2.4, .6, .5), (5.8, 4.4, .8, .45), (4.85, 3.2, .4, .6), (3.35, 6.5, .5, .3), (7., 2.05, .5, .35))


def shell(m):
    """Pink boards that have lost half their paint, a gable with boards gone, glass to the sea with one leaf of ply."""
    look = dict(high=HIGH, tint=PINK, trim=MINT, age=.95, wide=.18, cut=.8)
    sides = {**look, "high": HIGH - .125}                                    # lower, where the roof has sunk
    apex, edge = ROOF.top - .07, DECK + HIGH + .08
    gable = [(2 * HALF, edge), (HALF, apex), (0, edge)]
    door = Door(.98, 2.1, "plank", MINT, trim=MINT, hood=None, room="dark", ajar=0)
    slats = Window(1.05, 1.2, "jalousie", (1, 1), trim=MINT, hood=None, room="drapes", age=.9)
    blind = Window(1.05, 1.2, "sash", (2, 2), trim=MINT, hood=None, room="dark", age=.9)
    rooms.boarded(m, (HALF, FRONT), (-HALF, FRONT), [(HALF, 0, door), (1.45, .8, slats), (6.15, .8, blind), (2.68, 3.15, Gap(.36, 1.0)), (5.13, 2.95, Gap(.18, .75))], crown=gable, spots=WORN, **look)
    rooms.boarded(m, (HALF, BACK), (HALF, FRONT), [(4.95, .8, Window(1., 1.15, "jalousie", (1, 1), trim=MINT, hood=None, room="sheer", age=.9)), (7.8, 1.5, Gap(.2, .9))], spots=5, **sides)
    rooms.boarded(m, (-HALF, FRONT), (-HALF, BACK), [(5.15, .8, blind)], spots=5, **sides)
    for side in (1, -1):
        under_leaf(m, side)
    for a, b in (((-HALF, BACK), (-3.14, BACK)), ((3.14, BACK), (HALF, BACK))):          # up to the frame of the glass
        rooms.boarded(m, a, b, [], ends="left" if a[0] < 0 else "right", **look)
    rooms.glazing(m, (-3.1, BACK), (3.1, BACK), leaves=4, slid={2: .82}, high=4.0, wood="gloss", tint=MINT, bars=(.4,), clear=dict(tint=(.5, .6, .56), fade=.34))
    with m.along((-HALF, BACK), (HALF, BACK)):
        over = [(0, 4.1), (2 * HALF, 4.1), *gable]
        panel(m, "dark", over, y=.03, cut=9)
        with m.at(0, -.006, 0):                                                 # the gable's boards lap over those below
            walls.planks(m, over, tint=PINK, age=0., wide=.18, cut=.9, spots=4)          # no flakes of their own: those end square and would come through the leaf
        for x, z, w, h in ((1.1, 4.9, .5, 1.2), (2.6, 5.9, .45, 1.5), (4.9, 6.0, .5, 1.7), (6.4, 5.0, .5, 1.2)):
            stain(m, "drip", x, z, w, h, .8, -.03)
        rooms.flanks(m, 2 * HALF, .7)
        box(m, "ply", (.74, -.035, DECK + .08), (2.22, -.015, 3.95), bevel=0, tint="#cdbd9c")
        beam(m, "bare", (.8, -.05, 2.3), (2.2, -.05, 3.2), .1, .025, up=(0, -1, 0), bevel=0, tint=GREY)
    for a, b in (((HALF, FRONT), (-HALF, FRONT)), ((-HALF, BACK), (HALF, BACK))):       # the gables from inside, for whoever looks down through the hole
        with m.along(a, b):
            inner = [(min(max(x, .05), 2 * HALF - .05), z) for x, z in [(0, DECK + HIGH - .1), (2 * HALF, DECK + HIGH - .1), *gable]]          # short of the side walls
            panel(m, "dark", inner, y=.14, cut=9, flip=True, tint="grey")
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        boarded_up(m), grime(m)
    floor(m, "dark", [(-HALF, BACK), (HALF, BACK), (HALF, FRONT), (-HALF, FRONT)], DECK + HIGH - .12, cut=9, tint="grey")


def boarded_up(m):
    """Ply over the window the storm took, with the villa's number on it, and over the door what the caretaker wants known."""
    with m.at(6.15, -.06, DECK + 1.42, lean=-2):
        box(m, "ply", (-.72, -.02, -.78), (.7, 0, .74), bevel=0, hide="f", tint="#cdbd9c")
        letters.flat(m, "paint", [("oxblood", letters.lay("5", "stencil", .8))], -.0225)
    with m.at(HALF, 0, DECK + 2.48, lean=1.6):
        things.nameplate(m, "aquí vive gente", 1.7, .31, 0, .02, tint="butter", ink="oxblood", font="marker", stuff="paint")
    m.under = "chips"                                                       # where the sun has flaked off there is wood, not block
    signs_more.mural(m, "sun", HALF + .1, DECK + 3.72, 1.6, .86, y=-.022)


def grime(m):
    """What ran down from the eaves and the sills, and the green that climbs up from the deck."""
    holes = [(3.2, DECK, 4.4, DECK + 2.3), (.85, 2.3, 2.1, 3.7), (5.4, 2.2, 6.9, 3.8)]
    band(m, "splash", .1, 7.5, DECK + .12, .6, .8, -.024, holes)
    for x, z, w, h in ((.95, 2.36, .25, .7), (1.95, 2.36, .25, .6), (.5, 4.5, .5, 1.5), (7.1, 4.5, .5, 1.4), (5.13, 4.53, .36, .8), (2.24, 5.4, .45, 1.7)):
        stain(m, "drip", x, z, w, h, .8, -.024)
    for x in (.5, 7.0):
        stain(m, "moss", x, 3.0, .7, 1.35, .7, -.024)


def bedroom(m):
    """Behind the glass: his bed under an old quilt, a crate for a table, a bulb, yesterday's shirt."""
    rooms.chamber(m, -HALF + .06, HALF - .06, BACK, -.5, 2.5, ("smooth", "#d8c3b0"), ("paint", "#9fc4b4"), "bare", "#cfc0a6", ("ply", None))
    rooms.sleeping(m, .5, -.5, 1.4, ("quilt", None), lamps="oxblood", stand=("bare", "#b59a72"), rug=("ragrug", None), pillows=("mustard",))
    cloth.washing(m, (-3.5, -2.0, 3.55), (-1.3, -.7, 3.6), .12, ("shirt", "trousers", "shirt"), .9)
    rooms.hangings(m, [(-1.1, BACK + .25, 0)], 2.3, "#cbb98f", wide=.5)
    bulb(m, 1.6, -2.3, 3.5, .65)


def bulb(m, x, y, z, drop):
    """A bare bulb on its flex."""
    rod(m, "plastic", (x, y, z), (x, y, z + drop), .005, 4, end="none", tint="black")
    lathe(m, "plastic", [(.0, .0), (.022, 0), (.022, .05), (0, .05)], x, y, z - .01, 7, limit=50, tint="black")
    lathe(m, "lamp", [(0, -.1), (.03, -.08), (.036, -.05), (.016, 0)], x, y, z, 8, limit=80)


def kitchen(m):
    """A lean-to of rusted tin on the left: a stove on a plank, gas, water in a drum, pans on nails, a windbreak of a sheet stood on end."""
    y0, y1, x = .9, 4.7, -HALF
    tin = np.array([(-5.2, y1 + .12, 3.4), (-5.2, y0 - .12, 3.4), (x + .01, y0 - .12, 3.98), (x + .01, y1 + .12, 3.98)])
    roofs.cover(m, "corrugated", tin, None, pitch=.13, long=2.2, stuff="rust", mix=(("duct", "#c3bfb4", .3),), age=.8, under="#a8988a")
    beam(m, "bare", (tin[0][0] - .008, y0 - .1, 3.348), (tin[0][0] - .008, y1 + .1, 3.348), .05, .09, bevel=0, tint=GREY)
    for y in (y0 + .05, (y0 + y1) / 2, y1 - .05):
        post(m, "bare", -4.93, y, DECK, 3.42, .08, bevel=0, tint=GREY), beam(m, "bare", (-5.14, y, 3.36), (x, y, 3.9), .05, .08, bevel=0, tint=GREY)
    beam(m, "bare", (-4.93, y0, 3.38), (-4.93, y1, 3.38), .06, .09, bevel=0, tint=GREY)
    for y in (y0 - .13, y1 + .13):                                   # a batten nailed along the cut edge of the tin
        beam(m, "bare", (-5.2, y, 3.405), (x, y, 3.981), .03, .08, bevel=0, tint=GREY)
    with m.at(-4.86, 3.3, 3.568, 90, tip=-22.4):                    # the tin is warm
        animals.iguana(m, 0, 0, 0, 24, "orange", .9)
    with m.along((-4.93, y0), (x, y0)):
        plate(m, "rust", np.array([(0, DECK + .05), (1.12, DECK + .05), (1.12, 3.5), (0, 3.15)]), .012, y=-.012, tint="#b0826a")
    with m.along((x, FRONT), (x, BACK)):
        for k, z in enumerate((DECK + .84, DECK + 1.62)):
            box(m, "bare", (1.5, -.5 + .22 * k, z - .035), (3.6, 0, z), bevel=0, tint="#c9b48c")
        for s in (1.56, 3.54):
            beam(m, "bare", (s, -.44, DECK), (s, -.44, DECK + .81), .06, .06, bevel=0, tint=GREY)
        stove(m, 2.2, -.26, DECK + .84)
        rooms.rooms.row(m, 1.6, 3.5, -.14, DECK + 1.62, ("jar", "bottle", "carton", "cups"), .24, 8, .35)
        fittings.gas_bottles(m, 3.0, -.25, DECK, 1, .62, False, "orange")
    props.prop(m, "drum_plastic", -4.3, 4.35, DECK, 20, light=True)
    bulb(m, -4.35, 2.6, 3.15, .45)


def stove(m, x, y, z):
    """Two rings on a tin box, a pan on one and a pot with a dented lid on the other. 220 triangles."""
    box(m, "gloss", (x - .32, y - .18, z), (x + .32, y + .16, z + .09), bevel=.006, hide="b", tint="#8fa6a0")
    lathe(m, "iron", [(0, z + .1), (.12, z + .1), (.14, z + .15), (.13, z + .15), (.11, z + .11), (0, z + .11)], x - .16, y, 0, 12, limit=50, tint="charcoal")
    rod(m, "iron", (x - .16, y - .13, z + .145), (x - .2, y - .36, z + .165), .01, 5, tint="charcoal")
    lathe(m, "chrome", [(0, z + .1), (.11, z + .1), (.115, z + .26), (.12, z + .265), (.02, z + .295), (.02, z + .32), (0, z + .32)], x + .16, y, 0, 12, limit=50, tint="silver")


def front(m):
    """By the door: a bench of a plank on two crates with the cat on it, plants in a tin, a bucket and the toilet out of the suite, a hen."""
    props.prop(m, "crate_wood", 1.25, FRONT + .34, DECK, 4, .7), props.prop(m, "crate_wood", 2.55, FRONT + .34, DECK, -6, .7)
    beam(m, "bare", (.95, FRONT + .34, DECK + .42), (2.9, FRONT + .34, DECK + .42), .27, .04, bevel=.004, tint=GREY)
    animals.cat(m, 1.95, FRONT + .36, DECK + .44, 4, "stretched", "ginger"), animals.hen(m, -2.95, FRONT + .5, DECK, 215, "pecking", "brown")
    things.planted_wc(m, -2.12, FRONT + .4, DECK, -9)
    for x, plant, pot, wide in ((-.95, "croton", "tin", .3), (-1.45, "aloe", "bucket", .32)):
        with m.at(x, FRONT + .36, DECK):
            gardens.potted(m, plant, pot, wide)
    for k in range(3):
        beam(m, "bare" if k == 1 else "dock", (-.5 + k * .36, DEEP - .15, DECK + .025), (-.52 + k * .38, DEEP + deck.OUT + (.02, .16, .07)[k], DECK + .025), .3, .045, bevel=0, tint="#f0d9ae" if k == 1 else GREY)
    beam(m, "bare", (-.72, DEEP + .74, DECK - .02), (.5, DEEP + .68, DECK - .02), .09, .045, bevel=0, tint=GREY)
    bulb(m, .75, FRONT + .2, DECK + 2.3, .35)


def stern(m):
    """The back: a hammock between two piles, half a drum to grill on, traps, a net with crawfish over the pool, a radio on a crate."""
    furniture.hammock(m, (4.62, deck.ROWS[0] + .12, DECK + 1.55), (4.62, deck.ROWS[1] - .12, DECK + 1.5), DECK + .55, .98, "mustard", "teal", "plain", None)
    grill(m, .35, -5.9)
    marine_more.trap(m, -3.5, -4.15, DECK, turn=5), marine_more.trap(m, -3.45, -4.12, DECK + .43, turn=-9), marine_more.trap(m, -2.5, -4.2, DECK, turn=-14)
    netted(m)
    props.prop(m, "crate_plastic", 1.55, -4.55, DECK, 20), props.prop(m, "radio", 1.55, -4.55, DECK + props.top("crate_plastic"), 200)
    props.prop(m, "chair_plastic", .75, -4.7, DECK, 155)
    docks.ladder(m, -.4, -DEEP, DECK, -.6, .4, .12, .7, "#9a7a66")
    animals.pelican(m, deck.COLS[2], deck.ROWS[0], 3.6, 110)


def grill(m, x, y):
    """Half an oil drum on four legs of pipe with a grid over it and two fish on that. 260 triangles."""
    a = np.radians(np.linspace(360, 180, 9))
    half = np.column_stack([.27 * np.cos(a), .27 * np.sin(a)])
    with m.at(x, y, DECK + .78):
        skin = np.stack([np.column_stack([np.full(9, s), half]) for s in (-.42, .42)], 1)
        m.grid("rust", skin, tint="#8c6a58"), m.grid("rust", skin[::-1] * (.985, .98, .98), tint="charcoal")
        for turn in (-90, 90):
            with m.at(turn=turn):
                for y_, flip in ((-.42, False), (-.415, True)):
                    panel(m, "rust", half[::-1], y=y_, flip=flip, tint="charcoal" if flip else "#8c6a58")
    for sx in (-1, 1):
        for sy in (-1, 1):
            rod(m, "rust", (x + sx * .36, y + sy * .2, DECK), (x + sx * .3, y + sy * .2, DECK + .66), .018, 6, tint="#8c6a58")
    for s in (-1, 1):                                                # the rolled rim
        rod(m, "rust", (x - .42, y + s * .267, DECK + .78), (x + .42, y + s * .267, DECK + .78), .009, 5, tint="#8c6a58")
        rod(m, "rust", (x + s * .4175, y - .267, DECK + .78), (x + s * .4175, y + .267, DECK + .78), .009, 5, tint="#8c6a58")
    for t in np.linspace(-.24, .24, 8):
        rod(m, "iron", (x - .43, y + t, DECK + .79), (x + .43, y + t, DECK + .79), .006, 4, end="none", tint="charcoal")
    things.caught(m, x - .12, y, DECK + .815, 84, .36, "#8a6f52"), things.caught(m, x + .12, y + .02, DECK + .815, 97, .33, "#8a6f52")


def netted(m):
    """A frame of laths with netting over the half of the pool where the crawfish are, floats on its edge."""
    x0, y0, x1, y1 = deck.POOL
    a = x0 + 1.5
    for p, q in (((x0 - .1, y0 + .05), (a, y0 + .05)), ((x0 - .1, y1 - .05), (a, y1 - .05)), ((x0 + .1, y0 - .1), (x0 + .1, y1 + .1)), ((a, y0 - .1), (a, y1 + .1))):
        beam(m, "bare", (*p, DECK + .05), (*q, DECK + .05), .06, .05, bevel=0, tint=GREY)
    u, v = np.meshgrid(np.linspace(x0 + .1, a, 6), np.linspace(y0 + .05, y1 - .05, 6))
    m.grid("net", np.stack([u, v, DECK + .05 - .04 * np.sin((u - x0) * 4) * np.sin((v - y0) * 3)], -1), uv=np.stack([u, v], -1) * 1.4, tint="bottle")
    for k in range(3):
        marine_more.trap_float(m, a + .5 + .55 * k, (y0 + y1) / 2 + .3 * math.sin(k * 2), DECK - .3, lie=True)


def rails(m):
    """What is left of the ropes, a length of pipe, two canes tied across. Some posts lean and one has gone."""
    p, q = WIDE - .1, DEEP - .1
    spots = [(-1., q), (-2.9, q), (-p, q), (-p, 5.1), (1., q), (2.9, q), (p, q), (p, 4.4), (p, 2.4), (p, .4), (p, -1.5), (-p, .2), (-p, -1.9), (-p, -4.1)]
    top = {}
    for k, (x, y) in enumerate(spots):
        dx, dy, h = m.rnd(-.07, .07), m.rnd(-.07, .07), m.rnd(.82, .96)
        tube(m, "dock", [(x, y, DECK - .2), (x + dx, y + dy, DECK + h)], np.array([.055, .045]), 7, tint=GREY, vary=.1)
        top[k] = np.array([x + dx, y + dy, DECK + h - .08])
    for a, b, sag in ((1, 2, .12), (2, 3, .2), (4, 5, .16), (7, 8, .1), (8, 9, .3), (12, 13, .14)):
        fittings.rope(m, fittings.hang(top[a], top[b], sag, 6), .013, 5, tint="#a89878")
    fittings.rope(m, [top[0], top[0] + (-.25, .0, -.35), top[0] + (-.3, .05, -.8), top[0] + (-.75, .1, -.84), top[0] + (-1.1, -.12, -.84)], .013, 5, tint="#a89878")
    rod(m, "rust", top[5] + (-.2, .0, -.02), top[6] + (.1, 0, -.05), .024, 7, tint="#9a6f58")
    for z in (0, -.4):
        rod(m, "bare", top[9] + (0, .2, z), top[10] + (0, -.25, z + .05), .022, 6, tint=tops.POLE)
    with m.at(0, top[1][1], 0, turn=180):
        with m.at(-top[1][0], -.07, top[1][2] - .22, lean=17):
            things.nameplate(m, "VILLA 5|CERRADA", .8, .42, .3, -.1, tint="white", ink="teal", font="plain")
