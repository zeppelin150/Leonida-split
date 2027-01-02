"""The lower house of Doña Paciencia: cream boards over a varnished plinth, brass round every window, and the saloon two people live in, with its galley. One walks in through the
double door aft, which stands open, and up the middle to the galley; the door in the bulkhead leads to their cabin and stays shut.

Port: a settee with a table, a sideboard. Starboard: a rocking chair, books, the galley.
"""
import numpy as np

from parts import barroom, furniture, furniture_light, gardens, lamps, marine, resort, rooms as glimpses, walls
from shop import letters
from shop.solids import box, lathe, plate, rod

from . import owned_rooms as own, owned_things as made
from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_slow_things as things
from .yachts_slow_plan import AFT, BRASS, CEIL, CREAM, DECK, GREEN, HOUSE, LINEN, LOFT, OXIDE, PANEL, PANES, WALL, WOOD

F, WIDE = DECK + .012, 1.945                                      # her floor lies on the sole; half the room's width between the panels
OUTER, INNER, RIM = ((.05, .062, .066), .6), ((.75, .82, .8), .06), "#b98a3c"
DOOR = (-.53, DECK - .002, .53, 3.93)
AFTER = [(s * 1.57 - .34, 2.86, s * 1.57 + .34, 3.66) for s in (-1, 1)]                     # the windows beside the door
corners = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]


class Saloon(inside.House):
    """Her house with a lining that ends at the bulkhead."""

    def boards(self, m, tint):
        for way in (1, -1):
            loop = self.ring(corners(AFT + .01, DECK - .01, WALL + .03, LOFT + .005), way)
            self._lay(m, "gloss", loop, [h for h in self.holes if h[0, 0] * way > 0], self.thick, -1, tint=tint)


ROOM = Saloon(HOUSE, sides=[marine.soft_corners(np.array(corners(*p)), .08, 2) for p in PANES], cut=.5)


# the house ----------------------------------------------------------------------------------------------------

def outside(m):
    ROOM.skin(m, CREAM, "paint"), ROOM.boards(m, PANEL), ROOM.reveals(m, PANEL, RIM, "gloss"), ROOM.panes(m, OUTER, INNER)
    for left in (False, True):
        way = -1 if left else 1
        with HOUSE.sheet(m, left=left) as s:
            for p in PANES:
                rim(s, (marine.soft_corners(np.array(corners(*p)), .08, 3) * (way, 1))[::way])
    with form.lamps_on(m, .7):                                    # their cabin's curtains are drawn
        for y, room in ((.75, "sheer"), (2.2, "drapes")):
            form.glaze(m, HOUSE, [corners(y - .5, 2.86, y + .5, 3.7)], room=room, rim=RIM, tone=1.5, corner=.08, wide=.045, proud=.01)
        form.glaze(m, HOUSE, [corners(a - .46, 2.9, a + .46, 3.7) for a in (-2.2, -1.1, 0, 1.1, 2.2)], front=True, room="drapes", tone=1.5, rim=RIM, corner=.08, wide=.045, proud=.016, cut=.3)
    form.streaks(m, HOUSE, [(y + d, 2.82, .12, .4) for y in (-5.05, -2.15, .75) for d in (-.46, .46)], .4)
    for z, high, out in ((2.13, .5, .012), (2.4, .05, .02), (3.82, .05, .02)):
        line = HOUSE.rim(z)
        marine.trim(m, "gloss", [(-.05, -high / 2), (out, -high / 2), (out, high / 2), (-.05, high / 2)], np.insert(line, 2, z, 1), tint=WOOD)
    with m.at(0, AFT, 0):
        after(m)


def rim(s, q):
    """A flat band of brass round a window, on a sheet or in a wall's frame."""
    marine.trim(s, "steel", [(-.045, -.005), (.005, -.005), (.005, .006), (-.004, .012), (-.045, .01)], np.insert(q, 1, -.002, 1), closed=True, up=(0, -1, 0), sharp=60, tint=RIM)


def after(m):
    """The after end: varnished boards, two windows, the two leaves of the door hooked back, the bell, a lamp, a flower box."""
    half = [HOUSE.half(AFT, z) - .004 for z in (DECK - .005, LOFT)]
    whole = [(-half[0], DECK - .005), (half[0], DECK - .005), (half[1], LOFT), (-half[1], LOFT)]
    plate(m, "gloss", whole, .1, [corners(-.556, DECK - .002, .556, 3.945), *(corners(*q) for q in AFTER)], tint=PANEL)
    walls.planks(m, whole, [(-.556, DECK - .002, .556, 3.945), *AFTER], WOOD, .15, .014, stuff="gloss", age=0, vary=.07, cut=3.)
    for q in AFTER:
        with m.at(0, -.014, 0):
            rim(m, np.array(corners(*q)))
        inside.glass(m, [(x, .04, z) for x, z in corners(*q)], OUTER, INNER)
    for a, b, c, d in ((-.58, DECK, -.53, 3.96), (.53, DECK, .58, 3.96), (-.53, 3.93, .53, 3.96)):
        box(m, "gloss", (a, -.035, b), (c, .125, d), 0, tint="#7b4a26")
    for s in (-1, 1):
        leaf(m, s), box(m, "gloss", (min(s * 1.99, s * 2.066), -.024, DECK), (max(s * 1.99, s * 2.066), .06, LOFT), .01, hide="b", tint="#8f5730")
    barroom.bell(m, 1.15, 3.5, -.02, .75), lamps.bulkhead(m, 1.57, -.02, 3.83, .08)
    with m.at(1.57, -.03, 2.72):
        gardens.window_box(m, .66, tint=GREEN, plain=True)


def leaf(m, s, high=1.95, wide=.52):
    """One half of the door, opened right round against the wall: panel below, glass above, a brass handle."""
    with m.at(s * .6, -.045, F, turn=-7 if s > 0 else 187):
        for a, b, c, d in ((0, 0, .075, high), (wide - .075, 0, wide, high), (.075, high - .08, wide - .075, high), (.075, 0, wide - .075, .12), (.075, .74, wide - .075, .84)):
            box(m, "gloss", (a, -.02, b + .008), (c, .02, d + .008), .004, tint="#8f5730")
        box(m, "gloss", (.07, -.01, .12), (wide - .07, .01, .76), 0, tint=WOOD)
        inside.glass(m, [(x, -.007, z) for x, z in corners(.075, .845, wide - .075, high - .075)], OUTER, INNER)
        for out in (-1, 1):
            with m.facing((wide - .04, out * .02, 1.), (out * -1., 0, 0), (0, 0, 1)):
                lathe(m, "brass", [(.014, 0), (.012, .03), (.026, .036), (.026, .055), (0, .062)], seg=8, tint=BRASS)


# the room -----------------------------------------------------------------------------------------------------

def saloon(m):
    floor = corners(-2., AFT + .05, 2., WALL + .02)
    inside.level(m, "teak", floor, F, tint="#d9b58a"), inside.level(m, "gloss", floor, CEIL, down=True, tint="#f3ecd8")
    for y in (-4.32, -2.87, -1.42, 0.):                           # the beams that carry the boat deck
        box(m, "gloss", (-1.97, y - .045, CEIL - .05), (1.97, y + .045, CEIL + .004), .008, hide="tlr", tint=PANEL)
    lamps.downlights(m, ((.95, -.75, CEIL), (.15, -4.9, CEIL)), .08, "gold")
    with m.along((-WIDE, AFT), (-WIDE, WALL)):
        side(m, [(a - AFT, b, c - AFT, d) for a, b, c, d in PANES]), sideboard(m)
    with m.along((WIDE, WALL), (WIDE, AFT)):
        side(m, [(WALL - c, b, WALL - a, d) for a, b, c, d in PANES], "#c9503e", True), galley(m), library(m)
    bulkhead(m), corner(m), chair(m)
    with m.along((WIDE, AFT + .1), (-WIDE, AFT + .1)):            # beside the door, seen from within
        things.gallery(m, [(.5 + d, 3.28 + e, .2, .15, draw) for d, e, draw in ((2.93, -.62, things.house),)])
        for x in (1.28, 2.72):
            box(m, "gloss", (x - .1, -.03, 3.5), (x + .1, 0, 3.56), .004, hide="f", tint="#5b341d")
        for x, k in ((1.23, 0), (1.33, 1), (2.72, 2)):
            rod(m, "brass", (x, -.03, 3.53), (x, -.08, 3.54), .007, 5, tint=BRASS)
        with m.at(2.72, -.1, 3.55, tip=-72):
            glimpses.hat(m, 0, 0, -.06, "straw", 14)
        own.strips(m, [(0, WIDE - .575), (WIDE + .575, 2 * WIDE)], .016, F, F + .1, "#8f5730")


def side(m, holes, hem=GREEN, stove=False):
    """One long wall: skirting, a shelf under the windows, a moulding over them, stiles between, and at every window a curtain on a brass rod."""
    long = WALL - AFT
    for z0, z1, out in ((F, F + .1, .016), (2.79, 2.835, .03), (3.74, 3.8, .022)):
        box(m, "gloss", (0, -out, z0), (long, .05, z1), .004, hide="flr", tint="#8f5730")
    for a, b, c, d in holes:
        for x in (a - .09, c + .01):
            box(m, "gloss", (x, -.014, 2.835), (x + .08, .05, 3.74), .004, hide="ftb", tint="#8f5730")
        rod(m, "brass", (a - .1, -.065, 3.72), (c + .1, -.065, 3.72), .008, 6, tint=BRASS)
        with m.at(c if stove else a, mirror=stove):               # in the galley on the side away from the flames
            things.curtain(m, -.06, .28, 2.85, 3.715, .065, hem=hem)
    for x in np.arange(.02, long, .725):
        box(m, "gloss", (x - .03, -.012, F + .1), (x + .03, .05, 2.79), .004, hide="ftb", tint="#8f5730")


def corner(m):
    """A settee along the port side with the blanket she crocheted, a table before it with the chart of where they might go next, a lamp over that."""
    a, b = (-1.345, -5.42), (-1.345, -2.5)
    form.settee(m, a, b, F, .6, OXIDE, WOOD, .4, pillows=((.3, GREEN), (2.1, "#d9a93c"), (2.55, LINEN)))
    with m.along(a, b, F):
        things.crochet(m, .62, 1.52, [(-.016, .17), (-.016, .405), (.012, .436), (.4, .436), (.436, .47), (.495, .8), (.53, .822), (.595, .822)])
    furniture_light.table(m, -.85, -3.95, F, .66, 1.25, .7, 0, WOOD, leg=.055)
    top = F + .7
    things.chart(m, -.9, -3.85, top, 96, .8, .54), things.mug(m, -.7, -4.4, top, "#3f6f9a", 30, "#3a2415"), things.mug(m, -1.05, -4.42, top, "#f0ede2", 200, "#3a2415"), things.spectacles(m, -.72, -3.5, top, 40)
    own.bowl(m, -.95, -3.42, top + .0, .1, .05, "#4f7f63", "#e0902f")
    lamps.bowl(m, -.9, -3.95, CEIL - .002, .15, .1, BRASS)


def sideboard(m):
    """Cupboards under the windows; on them the record player, the radio, a plant and the photographs that have to lie down in a swell. In the port wall's frame."""
    a, b, high = 3.72, 5.72, .78
    with m.at(0, 0, F):
        made.cupboards(m, a, b, .42, high=high, tint=PANEL, drawers=(1,), width=.5)
        made.top(m, a - .02, b + .02, .45, high, "gloss", "#7a4526")
        rod(m, "brass", (a, -.43, high + .075), (b, -.43, high + .075), .006, 5, tint=BRASS)
        for x in (a, (a + b) / 2, b):
            rod(m, "brass", (x, -.43, high + .03), (x, -.43, high + .075), .005, 5, tint=BRASS)
        top = high + .035
        own.records(m, a + .36, -.215, top), own.sleeve(m, a + .82, -.1, top, 4, paint=1), things.wireless(m, a + 1.28, -.16, top, 6)
        for x, w, turn, draw in ((a + 1.62, .17, 14, things.pair), (a + 1.84, .14, -8, things.house)):
            with m.at(x, -.2, top, turn=turn, tip=-10):
                own.framed(m, 0, w * .5 + .015, w, w * .8, draw, "brass", BRASS, bar=.012, y=0., margin=.012), box(m, "gloss", (-w / 2 - .01, 0, .004), (w / 2 + .01, .008, w * .8 + .02), 0, tint="#5b341d")
    with m.at(b + .3, -.22, F):
        gardens.potted(m, "fern", plain=True)


def library(m):
    """Two rows of books under the starboard windows, a basket for the cat before them. In that wall's frame."""
    a, b = 3.62, 6.32
    things.shelves(m, a, b, F)
    top = F + .84 + .024
    with m.at(0, 0, top):
        with m.at(a + .55, -.14, 0):
            ship(m)
        things.binoculars(m, b - .55, -.13, 0, 20), glimpses.jar(m, b - .32, -.13, 0, .16)
    things.basket(m, a - .28 + .55, -.72, F)


def ship(m):
    """A model of a schooner he has been building since the spring; one mast is still missing."""
    box(m, "gloss", (-.15, -.03, 0), (.15, .03, .02), .004, hide="b", tint="#5b341d")
    for x in (-.07, .07):
        rod(m, "brass", (x, 0, .02), (x, 0, .06), .004, 5, tint=BRASS)
    marine.pod(m, "gloss", [(.05, .03, .06, 0, 2, 0), (.07, .04, .17, 0, 2, 0), (.09, .045, .2, .01, 2, 0)], 10, tint=GREEN)
    rod(m, "gloss", (.05, 0, .09), (.05, 0, .36), .004, 5, tint=WOOD), rod(m, "gloss", (.19, 0, .1), (.27, 0, .13), .003, 4, tint=WOOD)
    m.both("canvas", [[(.045, 0, .12), (-.1, 0, .12)], [(.045, 0, .33), (.0, 0, .31)]], tint=LINEN)


def chair(m):
    """The rocking chair from the old house and a lamp to read by; a braided rug where one comes in."""
    furniture_light.rocker(m, 1.17, -4.85, F, 62, "#7b4a26", "#4f7f63")
    own.standard_lamp(m, 1.45, -5.52, F, 1.5, "#e6c98e", "brass", r=.17)
    own.round_rug(m, .08, -4.35, F, .62, ("#7a2f26", LINEN, "#1f4b3f", "#d9a93c", "#7a2f26", LINEN))
    furniture.rug(m, .42, -1.15, F, 2.3, .78, 88, "ragrug", fringe=None)


def galley(m):
    """The galley along the starboard side, its stove and its kettle; the mugs hang in the window. In that wall's frame."""
    with m.at(.01, 0, F):
        inside.galley(m, 2.2, .62, .56, .84, 1.9, "#8fa893", "#8a5a34", knobs="brass")
        top, sink = .875, .62 + 2.2 * .58
        things.kettle(m, .62 + 2.2 * .22, -.4, top + .018, turn=35)
        lathe(m, "iron", [(0, 0), (.1, 0), (.105, .07), (.1, .07), (.095, .01), (0, .01)], .62 + 2.2 * .22, -.16, top + .018, 12, tint="#2b2d2f")
        glimpses.row(m, 1.42, 1.78, -.1, top, ("jar",), .17, 7)
        own.plate(m, 2.6, -.28, top, .13, "#f0ede2")
        for k in range(3):
            own.plate(m, 2.6, -.28, top + .012 * (k + 1), .13, ("#f0ede2", "#cfdfe0")[k % 2])
        for x, tint in ((1.5, "#f0ede2"), (1.62, "#c9503e")):
            things.mug(m, x, -.42, top, tint, 40)
        with m.at(2.66, -.5, top):
            box(m, "gloss", (-.13, -.02, 0), (.13, .12, .018), .004, hide="b", tint="#c99a58"), resort.fruit_bowl(m, 0, .04, .018, "lemon", 3, .07)
        box(m, "canvas", (.16, -.64, 1.02), (.44, -.622, 1.44), .004, tint="#d9dcd0"), box(m, "canvas", (.16, -.643, 1.08), (.44, -.621, 1.12), 0, tint="#c9503e")          # the cloth over the oven's rail
        things.hooks(m, .9, 1.55, 3.69 - F, 5, .1)
        for z in (1.02, 1.3):                                     # between the windows a rack for spice
            box(m, "gloss", (1.87, -.1, z), (2.25, 0, z + .014), .002, hide="f", tint="#7a4526"), rod(m, "brass", (1.87, -.095, z + .05), (2.25, -.095, z + .05), .004, 4, tint=BRASS)
            for k in range(6):
                lathe(m, "gloss", [(0, 0), (.022, 0), (.022, .06), (.014, .068), (.014, .085), (0, .085)], 1.91 + .06 * k, -.05, z + .014, 7, tint=("#a5402c", "#d9a93c", "#6d4a2c", "#4f7f63", "#e0d8c2")[(k + int(z * 10)) % 5])


def bulkhead(m):
    """The wall to their cabin, with its door shut, the clock and the barometer, and the photographs."""
    with m.at(0, WALL, 0):
        plate(m, "gloss", corners(-1.97, DECK - .005, 1.97, LOFT), .05, tint=PANEL)
        door = (-.42, F, .3, F + 1.93)
        walls.planks(m, corners(-1.95, F - .01, 1.95, CEIL + .004), [door], PANEL, .16, .01, stuff="gloss", age=0, vary=.05, cut=3.)
        own.casing(m, door, "#7b4a26", .06, False, .01, .02, .01)
        a, b, c, d = door
        box(m, "gloss", (a, -.006, b), (c, .0, d), 0, hide="f", tint="#8f5730")
        for z0, z1 in ((.12, .72), (.84, 1.82)):
            for x0, x1 in ((a + .07, (a + c) / 2 - .03), ((a + c) / 2 + .03, c - .07)):
                box(m, "gloss", (x0, -.02, b + z0), (x1, -.006, b + z1), .01, hide="f", tint=WOOD)
        lathe(m, "brass", [(.03, 0), (.03, .01), (.012, .014), (.012, .035)], c - .05, -.05, b + .98, 8, tint=BRASS), rod(m, "brass", (c - .05, -.05, b + 1.), (c - .17, -.05, b + 1.), .009, 6, tint=BRASS)
        with m.at((a + c) / 2, 0, b + 1.55):
            box(m, "brass", (-.13, -.027, -.035), (.13, -.02, .035), 0, hide="f", tint=BRASS), letters.flat(m, "smooth", [("#2b2118", letters.lay("SIESTA", "roman", .035, fine=.05))], -.0285)
        with m.at(0, -.011, 0):
            things.dial(m, -.72, F + 1.55, .1, ((-55, .5), (80, .8))), things.dial(m, -.72, F + 1.18, .08, ((15, .55), (48, .8)), True)
            things.gallery(m, [(-1.2, F + 1.5, .42, .32, things.pair), (-1.7, F + 1.56, .24, .3, own.leafy), (-1.22, F + 1.14, .26, .2, things.boat), (-1.66, F + 1.17, .3, .22, own.harbour),
                               (.62, F + 1.58, .3, .24, things.boat), (.62, F + 1.22, .22, .28, things.pair), (1.08, F + 1.5, .34, .26, own.harbour)])
        own.strips(m, [(-1.94, a - .06), (c + .06, 1.34)], .026, F, F + .1, "#8f5730")
