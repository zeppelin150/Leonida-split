"""The landing stage of Hacienda Tapia: a causeway of cut stone at the shore, sixty metres of planks on piles, and at the end a wide head with the harbour master's
little house, where the yacht ties up. The sea is at 0."""
import numpy as np

from parts import cloth, docks, fittings, fountains, furniture, furniture_light, gardens, household, lamps, marine, marine_more, mouldings, orders, resort, roofs, roofs_more, stone, wear
from parts.birds import pelican
from parts.doors import Door
from shop.order import model
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, plate, post, rod

from .hacienda_plan import BLUE, EAVE, FAR, GOLD, IRON, NEAR, PALE, Louvred, dado, outside

HALF, LONG, DECK = 2.5, 31., 1.3                              # half the pier's width and length, and the height of its boards
WIDE, BACK = 13., 25.                                        # half the width of its head, and where that begins
SHORE = (-38., -27.)                                         # where the stone causeway runs
TEAK, CHEST = "#a98a66", "#c08f5c"


@model("cayo_hacienda_pier_01", dirt=1.)
def pier(m, n):
    causeway(m)
    legs(m)
    deck(m)
    sides(m)
    head(m)
    house(m)
    life(m)


# the shore end -------------------------------------------------------------------------------------------------------

def causeway(m):
    """A causeway of squared blocks with the sea's mark on it, a balustrade down each side and a gate pier with a lamp at each corner."""
    y0, y1, x = *SHORE, HALF + .6
    for a, b in (((x, y0), (x, y1)), ((x, y1), (-x, y1)), ((-x, y1), (-x, y0)), ((-x, y0), (x, y0))):
        long = abs(a[0] - b[0]) + abs(a[1] - b[1])
        with m.along(a, b):
            courses(m, long)
            docks.tideline(m, 0, long, y=-.045)
            for u in np.arange(1.2, long - .5, 2.3):
                wear.stain(m, "drip", u + m.rnd(-.4, .4), 1.08, m.rnd(.5, 1.1), m.rnd(.4, .8), .6, y=-.05)
    ring = oblong(2 * x, y1 - y0, 0, (y0 + y1) / 2)
    mouldings.moulding(m, ring, [(0, 0), (.6, .1, "round"), (1, .3), (1, .85), (.85, 1), (-4, 1), (-4, .7)], 1.09, .221, .08, closed=True, tint=PALE, joint=0, vary=.05)
    i = .3
    floor(m, "stone", oblong(2 * x - 2 * i, y1 - y0 - 2 * i, 0, (y0 + y1) / 2), DECK, cut=1.3, tint=PALE)
    floor(m, "saltillo", oblong(3.6, y1 - y0 - 1.4, 0, (y0 + y1) / 2), DECK + .006, cut=1.3)
    for s in (-1, 1):
        stone.balustrade(m, [(s * (x - .22), y0 + .55), (s * (x - .22), y1 - .45)], .86, .3, 3.4, ends=False, z=DECK + .01, wide=.26, plain=True, tint=PALE)
        box(m, "stone", (s * (x - .22) - .084, y0 + .55, DECK + .1), (s * (x - .22) + .084, y1 - .5, DECK + .2), bevel=.006, hide="bfk", tint=PALE)        # a sill round the balusters' feet
        for y in (y0 + .3, y1 - .3):
            orders.pedestal(m, s * (x - .25), y, DECK, DECK + 1.25, .52, out=.05, base=.16, cap=.14, tint=PALE)
            lamps.onion_lantern(m, s * (x - .25), y, DECK + 1.25, 0, 1.35, tint=IRON, lights=y > y0 + 1)


def courses(m, long, high=.52):
    """Big squared blocks in courses from the sea bed up."""
    q = []
    for k, z in enumerate(np.arange(-2., 1.07, high)):
        cuts = np.unique(np.clip(np.arange(-.55 * (k % 2), long + 1.1, 1.1), 0, long))
        top = min(z + high, 1.1)
        q += [[(a + .006, z + .006), (b - .006, z + .006), (b - .006, top - .006), (a + .006, top - .006)] for a, b in zip(cuts, cuts[1:])]
    m.quads("stone", [[(0, 0, -2), (long, 0, -2), (long, 0, 1.1), (0, 0, 1.1)]], tint="#75695a")
    mouldings.stones(m, np.array(q), .04, .018, tint="#b9a988", vary=.1)


# timber ----------------------------------------------------------------------------------------------------------------

def legs(m):
    """Trestles of thick piles; near the shore they all run on up through the deck, farther out every second pair does, to carry a lamp."""
    for k, y in enumerate(np.arange(-26, 25, 5.)):
        top = 2.35 if k % 2 else 2.1 if y < -5 else None
        with m.at(0, y, 0):
            docks.trestle(m, 4.6, DECK - .15, -9, 2, .16, tall={0: top, 1: top} if top else {}, over=.0, plain=True)
            if top:
                post_head(m, -2.3, top, k % 2, False), post_head(m, 2.3, top, k % 2, k in (3, 7))
    for s in (-1, 1):
        for y in (-26, -21, -16, -11):
            swag(m, s * 2.3, y)
    under_head(m)


def post_head(m, x, top, lamp, real):
    """A zinc cap on a post, pointed, or flat with a lantern standing on it."""
    lathe(m, "zinc", [(.15, -.07), (.185, -.07), (.19, 0), *([(.08, .05), (0, .05)] if lamp else [(0, .07)])], x, 0, top, 10, limit=40, tint="#7c8a84")
    if lamp:
        lamps.onion_lantern(m, x, 0, top + .04, 0, 1., tint=IRON, plain=True, lights=real)
        docks.lashing(m, x, 0, DECK + .2, .16, 2)


def swag(m, x, y):
    """A rope from one post to the next, where no boat lies."""
    t = np.linspace(0, 1, 8)
    fittings.rope(m, np.column_stack([np.full(8, x), y + .16 + 4.68 * t, 1.95 - .42 * (1 - (2 * t - 1) ** 2)]), .022, 5)
    for end in (0, 5):
        docks.lashing(m, x, y + end, 1.9, .165, 2, .018)


def under_head(m):
    """Two rows of piles and their beams under the wide end; those along its front stand up over the deck for big ropes."""
    for x in np.arange(-12, 13, 4.):
        docks.pile(m, x, 26.2, -9, DECK - .17, .16, plain=True)
        docks.pile(m, x, 30.6, -9, 2.2 if abs(x) > 1 else DECK - .17, .16, plain=True, cap="iron" if abs(x) > 1 else None)
    for y in (26, 26.4, 30.4, 30.8):
        beam(m, "bare", (-WIDE, y, DECK - .28), (WIDE, y, DECK - .28), .08, .22, tint="#8d7558")
    for x in (-10, -6, 6, 10):                                                # from pile to pile
        docks.brace(m, (x - 1.9, 30.6 - .24, .2), (x + 1.9, 30.6 - .24, DECK - .3), .16, out=(0, -1, 0))


def deck(m):
    """Boards across the pier; on the head they run the other way; a plank on edge closes every side."""
    boards(m, -HALF, SHORE[1] + .02, HALF, BACK)
    with m.at(0, (BACK + LONG) / 2, 0, turn=90):
        boards(m, -3, -WIDE, 3, WIDE)
    t = .07
    for x0, y0, x1, y1 in ((HALF, SHORE[1], HALF + t, BACK), (-HALF - t, SHORE[1], -HALF, BACK), (HALF, BACK - t, WIDE, BACK), (-WIDE, BACK - t, -HALF, BACK),
                           (WIDE, BACK - t, WIDE + t, LONG + t), (-WIDE - t, BACK - t, -WIDE, LONG + t), (-WIDE, LONG, WIDE, LONG + t)):
        box(m, "bare", (x0, y0, DECK - .3), (x1, y1, DECK + .01), cut=2.5, bevel=.012, tint=TEAK)
    for s in (-1, 1):
        for y in np.arange(-25.5, 20, 5.):
            curb(m, (s * 2.38, y), (s * 2.38, y + 4.1))
        for x in (3.2, 7.6):
            curb(m, (s * x, 25.14), (s * (x + 3.2), 25.14))
    for x in (-11.5, -7.5, 4.5, 8.5):
        curb(m, (x, 30.86), (x + 3, 30.86))


def boards(m, x0, y0, x1, y1, wide=.17, gap=.012):
    """Planks across x, all in their places: a rich man's pier is looked after. Most have gone silver, one in twelve is new and still brown."""
    for k in range(int((y1 - y0 + gap) / (wide + gap))):
        y, new = y0 + (wide + gap) * (k + .5), m.chance(.08)
        z = DECK - .0225 + m.rnd(-.004, .003)
        beam(m, "bare" if new else "dock", (x0, y, z), (x1, y + m.rnd(-.003, .003), z), wide, .045, cut=9., bevel=0, tint="#a98e70" if new else m.pick((None, None, "#cfc6b6", "#b9b2a6")), vary=.07)


def curb(m, a, b):
    """A beam on three blocks along the edge, to stop a trolley."""
    beam(m, "bare", (*a, DECK + .15), (*b, DECK + .15), .12, .11, bevel=.012, tint=TEAK)
    for t in (.08, .5, .92):
        x, y = np.array(a) + (np.array(b) - a) * t
        box(m, "bare", (x - .05, y - .05, DECK - .03), (x + .05, y + .05, DECK + .13), bevel=0, hide="tb", tint=TEAK)


def sides(m):
    """What boats need: cleats, fenders hung over the edge, iron bollards, ladders down into the water."""
    for s, ys in ((1, (7.5, 11.5, 16.5)), (-1, (-5.5, -1.5, 3.5))):
        for y in ys:
            fittings.cleat(m, s * 2.16, y - .9, DECK, .34, 90, line=abs(y) > 5)
            with m.at(s * (HALF + .09), y, 0, turn=90 if s > 0 else -90):
                marine_more.fender(m, (0, 0, DECK + .02), .55, "sausage", .12, .7, band="navy")
    for x in (-5.6, -2.4, 2.4, 5.6, 11.2):
        docks.bollard(m, x, 30.3, DECK, .46, .13, horned=abs(x) > 5)
    for x in (-10, -6, 6, 10):
        with m.at(x, LONG + .09, 0, turn=180):
            marine_more.fender(m, (0, 0, DECK + .02), .5, "tyre", .3, .5)
    for x, y, turn in ((HALF + .07, -13.5, 90), (-HALF - .07, 8.5, -90), (9.3, BACK - .07, 0)):
        with m.at(x, y, 0, turn=turn):
            docks.ladder(m, 0, 0, DECK, -1.3, tint="#8f9690")
    marine_more.coil(m, 2., 13.2, DECK, .25), marine_more.coil(m, -3.1, 30.1, DECK, .27)
    marine_more.coil(m, -1.9, -8.3, DECK, .22, 3)


# the head --------------------------------------------------------------------------------------------------------------

def head(m):
    """At the right a bench, a chart table and a big umbrella; at the yacht's gangway two urns; boxes for lines, a power post, a lifebuoy."""
    for s in (-1, 1):
        with m.at(s * 1.9, 25.75, DECK):
            orders.pedestal(m, 0, 0, 0, .5, .5, out=.045, base=.1, cap=.1, panel=False, tint=PALE)
        fountains.urn(m, s * 1.9, 25.75, DECK + .5, .62, tint=PALE, plain=True)
        with m.at(s * 1.9, 25.75, DECK + 1.02, turn=m.rnd(0, 90)):
            gardens.spiky(m, "agave", .95)
    resort.daybed(m, 10.7, 28.4, DECK, 90, 1.9, 1.5, tint=EAVE, pad="#f4efe2", cushions=("#1f4f9c", "#d9a441", "#b8402f"))
    furniture.umbrella(m, 9.1, 27., DECK, 1.7, 2.7, "round", (BLUE, "#f4efe2"), pole=None)
    for x, turn in ((8.1, 40), (8.2, 150)):
        resort.wicker_chair(m, x, 28.2 if turn < 90 else 26.4, DECK, turn, tint="#c79a64", pad="#f4efe2", pillow=GOLD)
    chest(m, 5.1, 25.62, 180), chest(m, -4.9, 25.62, 180)
    docks.pedestal(m, 4.2, 30.2, DECK, turn=180), docks.pedestal(m, -2.05, 1.4, DECK, 1., 90), docks.pedestal(m, 2.05, 14.4, DECK, 1., -90)
    flagpole(m, 12.3, 30.3)
    post(m, "bare", 3.1, 25.4, DECK, DECK + 1.5, .07, tint=TEAK)
    with m.at(3.1, 25.33, DECK):
        fittings.hook(m, 0, 0, 1.45, "coat"), marine.lifebuoy(m, 0, 1.05, -.02, .36, tint="#d8542a")


def chest(m, x, y, turn, w=1.4, d=.58, h=.56):
    """A teak chest for lines and life jackets: boards between corner posts, a lid that stands over them, brass on it."""
    with m.at(x, y, DECK, turn=turn):
        box(m, "bare", (-w / 2 + .03, -d / 2 + .03, .05), (w / 2 - .03, d / 2 - .03, h), bevel=0, hide="b", tint="#4a3526")
        for k in range(4):
            z = .06 + .122 * k
            for a, b, c, e in ((-w / 2 + .02, w / 2 - .02, -d / 2 + .012, "f"), (-w / 2 + .02, w / 2 - .02, d / 2 - .032, "k")):
                box(m, "bare", (a, c, z), (b, c + .02, z + .114), bevel=0, hide=e, tint=CHEST, vary=.09)
            for a, e in ((-w / 2 + .012, "r"), (w / 2 - .032, "l")):
                box(m, "bare", (a, -d / 2 + .02, z), (a + .02, d / 2 - .02, z + .114), bevel=0, hide=e, tint=CHEST, vary=.09)
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(m, "bare", (sx * (w / 2 - .03) - .035, sy * (d / 2 - .03) - .035, 0), (sx * (w / 2 - .03) + .035, sy * (d / 2 - .03) + .035, h), bevel=.006, hide="bt", tint=CHEST)
        for k in range(4):
            y0 = -d / 2 - .03 + (d + .06) / 4 * k
            box(m, "bare", (-w / 2 - .035, y0, h), (w / 2 + .035, y0 + (d + .06) / 4 - .005, h + .035), bevel=.004, tint=CHEST, vary=.08)
        box(m, "brass", (-.05, -d / 2 - .034, h - .09), (.05, -d / 2 + .0, h + .02), bevel=.004, tint=GOLD)


def flagpole(m, x, y):
    """A white pole with a gilded ball and the islands' flag on it."""
    rod(m, "gloss", (x, y, DECK), (x, y, DECK + 4.6), .035, 8, tint="white"), lathe(m, "brass", [(0, -.05), (.05, 0), (0, .05)], x, y, DECK + 4.66, 9, limit=80, tint=GOLD)
    lathe(m, "steel", [(.1, 0), (.1, .02), (.045, .04), (.045, .2)], x, y, DECK, 8, limit=40, tint="silver")
    with m.at(x, y, 0, turn=12):
        cloth.flag(m, .62, 0, DECK + 4.5, "sun", .72)


def house(m):
    """One room of plaster under a roof of old tiles: a door to the pier, shutters to the sea, and tiles to the height of a hand."""
    x0, y0, x1, y1, high = -11., 26., -7., 29.5, 2.3
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    door = Door(.95, 2.05, "panel", tint="#1f4a86", case="band", trim=PALE, wide=.13, deep=.16, step=False)
    spots = [[(1., .95, Louvred(.8, 1.1, True)), (3., .95, Louvred(.8, 1.1, True))], [(1., 0, door), (2.72, .95, Louvred(.8, 1.1, True, open_=False))], [(2., .95, Louvred(1.1, 1.1, True))], [(1.75, .95, Louvred(.8, 1.1, True))]]
    with m.at(0, 0, DECK):
        for k, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
            outside(m, a, b, high, spots[k])
            dado(m, a, b, 0, .82, [(.45, 0, 1.55, 2.1)] if k == 1 else (), past=.012)
            with m.along(a, b):
                mouldings.moulding(m, (0, abs(a[0] - b[0]) + abs(a[1] - b[1])), "shelf", high - .2, .18, .09, tint=PALE)
        with m.along(corners[1], corners[2]):
            lamps.coach_lantern(m, 1.82, 0, 1.75)
        with m.along(corners[0], corners[1]):
            household.extinguisher(m, 2., -.03, 1.2)
    roof(m, (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 + .5, (y1 - y0) / 2 + .5, DECK + high - .02, 5.)


def roof(m, cx, cy, x, y, low, top):
    """Four slopes of barrel tiles over rafters, with a copper fish to tell the wind."""
    with m.at(cx, cy, 0):
        foot, ridge = [(x, y, low), (-x, y, low), (-x, -y, low), (x, -y, low)], x - y
        a, b = (-ridge, 0, top), (ridge, 0, top)
        planes = [[foot[0], foot[1], a, b], [foot[1], foot[2], a], [foot[2], foot[3], b, a], [foot[3], foot[0], b]]
        ways = [roofs.normal(p) for p in planes]
        for k, p in enumerate(planes):
            style = NEAR if k > 1 else FAR                                     # two of them look out to sea
            style.lay(m, p)
            roofs.fascia(m, p[0], p[1], .1, tint=EAVE, **style.edge)
        for k, end in enumerate((b, a, a, b)):
            roofs.cap(m, "claytile", foot[k], end, ways[k - 1], ways[k])
        roofs.cap(m, "claytile", a, b, ways[0], ways[2])
        for s in (-1, 1):
            for u in np.linspace(-x + .3, x - .3, 8):
                beam(m, "varnish", (u, s * (y - .05), low - .09), (u, s * (y - .55), low + .2), .07, .11, bevel=0, hide="t", tint=EAVE)
            for u in np.linspace(-y + .3, y - .3, 6):
                beam(m, "varnish", (s * (x - .05), u, low - .09), (s * (x - .55), u, low + .2), .07, .11, bevel=0, hide="t", tint=EAVE)
        roofs_more.finial(m, top + .02, "spike", size=1., tint=GOLD)
        with m.at(0, 0, top + .45, turn=35):
            plate(m, "brass", [(.36, .01), (.25, .07), (.05, .1), (-.2, .05), (-.38, .13), (-.33, 0), (-.38, -.12), (-.2, -.03), (.05, -.08), (.25, -.06)], .012, tint="#6f9a86")


def life(m):
    """A pelican on the farthest pile, rods against the rail, a bucket, crates waiting for the boat, and what the gulls leave."""
    pelican(m, 12, 30.6, 2.235, 200)
    marine_more.rods(m, 11.9, 25.5, DECK, 3, turn=90)
    for s, y in ((-1, -18.5), (1, -8.5)):                                       # somewhere to sit on the long way out
        furniture_light.bench(m, s * 1.95, y, DECK, 1.7, 90 * s, "#b98d5e", stuff="bare")
    resort.luggage_cart(m, 1.25, 19.6, DECK, 70)                                # the last guests' things, on their way to the yacht
    for x, y, turn, tint in ((-6.2, 28.95, 98, "#caa36a"), (-6.25, 28.05, 86, "#b58a52")):
        with m.at(x, y, DECK, turn=turn):
            household.crate(m, 0, 0, 0, 0, .8, .58, .46, tint)
    for k in range(16):
        x, y = (m.rnd(-2, 2), m.rnd(-24, 24)) if k < 9 else (m.rnd(-4, 12), m.rnd(26.4, 30.2))
        wear.splat(m, x, y, DECK + .007, m.rnd(.06, .16), m.rnd(.06, .16))
