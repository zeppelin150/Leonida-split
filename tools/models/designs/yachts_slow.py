"""Doña Paciencia: a wooden motor yacht of the sixties, and the two old people who sold their house to live on her. Hull, stern, cockpit and foredeck are here; the lower house and
its saloon in yachts_slow_house.py, the boat deck and her rig in yachts_slow_top.py, the wheelhouse in yachts_slow_bridge.py, her heights and paints in yachts_slow_plan.py.

The people on her stand in the cockpit at z = 1.95: (.8, -9.5), (-1, -8.5), (.2, -7) and, in the fire, at x = -.8 and .8 from y = -9.5 to -6.5. That floor stays clear.
"""
import numpy as np

from parts import animals, cloth, furniture_light, gardens, household, hulls, hulls_more, marine, marine_more, resort, wear
from shop import letters
from shop.solids import beam, box, lathe, rod

from . import yachts_form as form
from . import yachts_slow_house as house
from . import yachts_slow_top as top
from . import yachts_things as things
from .yachts_slow_plan import BRASS, CREAM, DECK, FLY, GATE, GOLD, GREEN, LOFT, OXIDE, STAIR, STEP, STERN, WOOD

GONE = [(-14., DECK), (STERN, DECK), (STERN, 3.2), (-14., 3.2)]


def yacht(m):
    h = form.launch(m, "shrimp", 26., 6.2, .5, GREEN, OXIDE, CREAM, CREAM, WOOD, .5, gates=True, gone=(GONE,), well=(DECK, STEP), free=2.42, up=1.5, aft=.28, low=.31, draught=2.4,
                    rocker=.8, wall=(.45, .97), camber=.05, stern=.8, stern_low=.62, tuck=.55, rake=2.6, tip=.35, flare=.75, deck_stuff="teak", deck_tint=None, plank=1., trim="gloss",
                    skeg=0, ribbed=0, scuppers=6, band=.3, cap=(.26, .07), rub=(.08, .12, .42), boot=(.12, .3, .25))
    ports(m, h), stern(m, h), sole(m, h), transom(m, h)
    house.outside(m), house.saloon(m), cockpit(m, h), foredeck(m, h)
    top.upper(m)
    marks(m, h)


def ports(m, h):
    """Seven round ports of brass in each side, each with its green tear."""
    for left in (False, True):
        for y in (-7.6, -5.1, -2.6, -.1, 2.4, 4.9, 7.2):
            with h.on(m, y, 1.2 + .013 * max(0, y) ** 1.5, left):
                form.port(m, 0, 0, .15, room=m.pick(("lamp", "sheer", "floral", "gap")))


# the stern ----------------------------------------------------------------------------------------------------

def stern(m, h):
    """A slatted platform on iron brackets, steps from it to the gate, a ladder down into the water, her name carved and gilded."""
    for k in range(11):
        box(m, "teak", (-1.95, -14.34 + .145 * k, .4), (2.25, -14.21 + .145 * k, .45), .006)
    box(m, "dark", (-1.93, -14.33, .405), (2.23, -12.78, .438), 0)          # a sheet under the slats: the game's collision leaves out what is so narrow
    for x in (-1.5, -.5, .5, 1.5):
        box(m, "steel", (x - .03, -14.3, .33), (x + .03, -12.5, .4), .004, tint="charcoal")
        rod(m, "steel", (x, -13.9, .33), (x, -12.6, -.2), .025, 6, tint="charcoal")
    x, n = sum(GATE) / 2, 7
    for k in range(1, n):                                         # open treads, so that one can come at them from the side as well
        y, z = -14.16 + .235 * (k - 1), .45 + (DECK - .45) * k / n
        box(m, "teak", (x - .44, y, z - .04), (x + .44, y + .26 + .08 * (k == n - 1), z), 0)
    beam(m, "dark", (x, -14.17, .44), (x, -12.58, 1.89), .84, .02, up=(0, -1, 1), bevel=0, tint="#8a6242")          # the board behind them; where the collision loses a tread, one still climbs that
    for s in (-1, 1):
        rod(m, "steel", (x + .4 * s, -14.1, .44), (x + .4 * s, -12.72, 1.86), .03, 6, tint="charcoal")
    marine.pipe(m, [(2.24, -14.1, .7), (2.24, -14.1, 1.5), (2.24, -12.75, 2.85), (2.24, -12.62, 2.85)], .017, "brass", tint=BRASS)
    marine.ladder(m, (-1.3, -14.38, -.8), (-1.3, -14.38, .5), .42, hooks=.3, tint="silver")
    with h.sheet(m, stern=True) as s:
        for words, font, high, z, ink in (("DOÑA PACIENCIA", "carved", .28, 1.68, GOLD), ("MARINA DEL SOL", "roman", .15, 1.28, CREAM)):
            letters.flat(s, "gloss", [(ink, letters.moved(letters.lay(words, font, high, fit=(2.7, high)), -.25, z))], -.011)
    form.stern_lamp(m, h, 2.08, .4, WOOD)
    cloth.flag(m, -.9, -12.95, 2.72, "sun", .8, 2.0)


def arc(h, x, z, off=0.):
    """Points on her transom at x and z, off metres before it; less than 0 is inside."""
    x, z = np.broadcast_arrays(np.asarray(x, float), z)
    return h.press(x.ravel(), z.ravel(), np.full(x.size, float(off)), stern=True)[0].reshape(*x.shape, 3)


def half(h, z):
    """Half the width of her transom at z, up to where its corner begins to turn."""
    edge = h.net[:, 0]
    return np.interp(z, edge[:, 2], edge[:, 0]) - h.corner


def sole(m, h):
    """Teak from the gate to the step of the foredeck, and the board its after edge ends on."""
    rim, x = np.roll(hulls.room(h, STERN, STEP, DECK, -.015, 20), -1, 0), half(h, DECK) - .02
    form.planks(m, np.concatenate([rim, arc(h, np.linspace(-x, x, 11), DECK, -.05)[:, :2]]), DECK)
    marine.trim(m, "gloss", [(-.14, -.05), (.035, -.05), (.035, .0), (.02, .012), (-.14, .006)], arc(h, np.linspace(-x - .03, x + .03, 13), DECK), tint=WOOD)


def transom(m, h):
    """Her transom over the deck: as high as the rail from the port quarter to the gate, a post at each quarter and one at the gate."""
    top, k = h.rail(STERN)[1], np.linspace(0, 1, 11)
    across = lambda z: -half(h, z) + (GATE[0] + half(h, z)) * k
    rows = np.array([DECK - .004, 2.2, top - h.band, top])
    out, in_ = (np.stack([arc(h, across(z), z, off) for z in rows]) for off in (0., -.15))
    m.grid("strakes", out[:3], tint=GREEN), m.grid("strakes", out[2:], tint=CREAM), m.grid("strakes", in_[:, ::-1], tint=GREEN)
    for drop, shape in ((0., [(-.13, 0), (.13, 0), (.13, .046), (.106, .07), (-.106, .07), (-.13, .046)]), (.42, [(-.01, -.06), (.05, -.06), (.08, -.012), (.08, .024), (.04, .06), (-.01, .06)])):
        marine.trim(m, "gloss", shape, arc(h, across(top - drop), top - drop, 0. if drop else -.075), tint=WOOD)
    box(m, "gloss", (GATE[0] - .05, -13.0, DECK - .02), (GATE[0] + .03, -12.7, top + .1), .012, hide="b", tint=WOOD)
    for s in (-1, 1):                                             # her quarters, painted as her sides are
        for stuff, tint, z0, z1, e in (("strakes", GREEN, DECK - .02, top - h.band, 0), ("strakes", CREAM, top - h.band, top, 0), ("gloss", WOOD, top - .004, top + .074, .03)):
            box(m, stuff, (min(s * (GATE[1] + .02 - e), s * (2.47 + e)), -12.58 - e, z0), (max(s * (GATE[1] + .02 - e), s * (2.47 + e)), -12.3 + e, z1), .012, hide="b", tint=tint)
    for drop, high, out, tint in ((.42, .12, .08, WOOD), (.93, .05, .03, CREAM)):          # the strakes run on to the quarters
        way, shape = hulls.loop(h, drop), [(-.01, -high / 2), (out * .6, -high / 2), (out, -high * .1), (out, high * .2), (out * .5, high / 2), (-.01, high / 2)]
        for part in (way[:2], way[-7:-5]):
            marine.trim(m, "gloss", shape, part, tint=tint)


def marks(m, h):
    """Her name on both bows, older green where she has rubbed along quays, fenders, rails."""
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left, hang=True) as s:
            letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("DOÑA PACIENCIA", "carved", .2), way * 8.7, -.69))], -.012)
        with h.sheet(m, left=left) as s:
            for y, z, w, v in ((-9.3, 1.75, .5, 1.2), (-3.9, 1.4, .35, .9), (1.1, 1.2, .4, .8), (6.2, 1.8, .5, 1.3), (10.1, 2.3, .4, 1.5)):
                wear.stain(s, s.pick(("rustwide", "drip", "drip")), way * y + s.rnd(-.1, .1), z, w, v, .5)
            for y in (-8.6, -3.85, 1.2):                         # where the fenders rub she is down to the wood
                wear.patches(s, "chips", way * y - .8, way * y + .8, .6, 1.5, .3, cut=.2, runs_on="lrtb")
            wear.patches(s, "chips", *sorted((way * 9.2, way * 12.3)), .35, 1.1, .26, low=.5, cut=.2, runs_on="lrt")
    hulls_more.fenders(m, h, (-8.6, -3.85, 1.2), "ball", .95, .23, tint="#d9762c")
    way = hulls.loop(h, -.06, .13)
    stem = int(np.argmax(way[:, 1]))
    start = int(np.argmax(way[:, 1] > -5.6))
    marine.railing(m, way[start:2 * stem - start + 1], .62, 1, 1.5, .017, top="rail")
    form.line(m, h, .93, .03, .05, CREAM, "gloss", stern=False)


# decks --------------------------------------------------------------------------------------------------------

def cockpit(m, h):
    """Posts under the boat deck, a bench along the stern, two cane chairs, a game of dominoes nobody has finished."""
    for s in (-1, 1):
        for y in (-9.45, -7.7)[s < 0:]:
            lathe(m, "gloss", [(.06, 0), (.06, .5), (.045, .54), (.06, .6), (.036, .75), (.05, 1.4), (.04, 1.46), (.055, 1.5), (.055, LOFT - DECK + .03), (0, LOFT - DECK + .03)], s * 2.48, y, DECK - .02, 9, tint=WOOD)
    form.settee(m, (1.0, -11.2), (-1.75, -11.2), DECK, .6, "#d8cba6", WOOD, .36, pillows=((.4, OXIDE), (1.4, GREEN), (2.5, OXIDE)))
    furniture_light.round_table(m, -.1, -10.75, DECK, .36, .62, WOOD, things=2)
    resort.wicker_chair(m, -1.15, -10.3, DECK, -60, "#cfae78", GREEN, CREAM)
    resort.fruit_bowl(m, -.05, -10.7, DECK + .64, "lemon", 5, .12)
    animals.cat(m, 1.5, -6.75, DECK + .01, 120)
    for x, y, kind in ((2.58, -8.6, "fern"), (-2.6, -8.3, "agave"), (1.42, -6.2, "geranium")):          # clear of both ways forward
        with m.at(x, y, DECK + .01):
            gardens.potted(m, kind, plain=kind == "fern")
    x, wide, y0, y1 = STAIR
    form.steps(m, (x, y0, DECK), (x, y1, FLY), wide, WOOD, closed=False, rise=.215)
    box(m, "teak", (x - wide / 2 + .03, y1 - .19, FLY - .245), (x + wide / 2 - .03, y1 + .3, FLY - .207), 0)          # the last tread runs on under the deck's edge, or the game's collision misses it
    form.banister(m, (x, y0 + .15, DECK + .1), (x, y1 - .05, FLY - .05), wide / 2 + .03)
    form.soffit(m, -1.45, -9.4, 2.1, -6.0, LOFT - .002, [(.3, -7.8, 1)], 12, CREAM)


def foredeck(m, h):
    """A skylight in a varnished frame, a mooring post, traps, a hose, and the anchor gear, rusty."""
    z = h.deck(6.6)
    for k in (-1, 1):
        with m.at(0, 6.9, z + .42, lean=24 * k):
            box(m, "gloss", (0 if k > 0 else -.62, -.75, -.05), (.62 if k > 0 else 0, .75, 0), .01, tint=WOOD)
            for v in (-.38, .36):
                m.quads("smoked", [[(a, b, .004) for a, b in ((.06 * k, v - .3), (.56 * k, v - .3), (.56 * k, v + .3), (.06 * k, v + .3))][::k]], tint=(.08, .1, .1))
    box(m, "gloss", (-.56, 6.2, z - .05), (.56, 7.6, z + .2), .02, hide="b", tint=WOOD)
    for s in (-1, 1):
        with m.along((-.56, 6.2 + .7 - s * .701), (.56, 6.2 + .7 - s * .701), z) if s > 0 else m.along((.56, 7.601), (-.56, 7.601), z):
            form.plate(m, "gloss", [(0, .15), (1.12, .15), (.56, .41)], .03, tint=WOOD)
    marine_more.trap(m, 1.25, 8.3, h.deck(8.3, 1.2), turn=20), marine_more.trap_float(m, 1.2, 8.3, h.deck(8.3) + .5, lie=True)
    marine_more.coil(m, -1.1, 8.2, h.deck(8.2, 1.1) + .01, .3, 5, 2, .018)
    box(m, "gloss", (-.11, 9.2, h.deck(9.2) - .05), (.11, 9.42, h.deck(9.2) + .62), .03, hide="b", tint=WOOD)
    rod(m, "brass", (-.25, 9.31, h.deck(9.2) + .42), (.25, 9.31, h.deck(9.2) + .42), .025, 8)
    things.bow_gear(m, h, 10.6, .8)
    side, z = h.rail(8.9)                                        # the washing hangs along the port rail, out of the way of whoever goes to the anchor
    rod(m, "gloss", (.52 - side, 8.9, h.deck(8.9, side - .5) - .02), (.52 - side, 8.9, z + 1.95), .035, 7, taper=.7, tint=WOOD)
    cloth.washing(m, (-1.91, 4.8, FLY + .84), (.52 - side, 8.88, z + 1.9), .16, (("dress", "roses", None), ("trousers", "plain", "#5d6f86"), ("shirt", "plain", "#e9e2cf"), ("towel", "plain", "#d9a93c"), "shorts"), .95, order=True)
    things.moor(m, h, (-10.6, -4.6, 4.3), None)
    marine.hatch(m, 0, 8.25, h.deck(8.25) - .02, .7, .7, tint=CREAM)
    household.coolbox(m, 0, 5.87, h.deck(5.87), 0)
