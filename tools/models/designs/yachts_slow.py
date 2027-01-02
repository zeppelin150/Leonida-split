"""Doña Paciencia: a wooden motor yacht of the sixties, and the two old people who sold their house to live on her. Hull, cockpit, lower house and
foredeck are here, the wheelhouse, the boat deck and her rig in yachts_slow_top.py.

The people on her stand at z = 2.3: (.8, -9.5), (-1, -8.5), (.2, -7) and, in the fire, at x = -.8 and .8 from y = -9.5 to -6.5. That floor stays clear.
"""
import numpy as np

from parts import animals, barroom, cloth, furniture_light, gardens, household, hulls, hulls_more, lamps, marine, marine_more, resort, wear
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, rod

from . import yachts_form as form
from . import yachts_slow_top as top
from . import yachts_things as things

DECK, FLY, AFT = 2.3, 4.55, -5.9
GREEN, CREAM, OXIDE, WOOD, GOLD = "#1f4b3f", "#eadfc2", "#7a2f26", form.WOOD, "#d9a93c"
HOUSE = form.Shell([(2.1, 2.2, 2.08, AFT, 5.2, 2.0), (3.3, 2.17, 2.05, AFT, 5.12, 2.0), (4.42, 2.13, 2.0, AFT, 5.0, 2.0)], 6, 6, 10, 2.7)


def yacht(m):
    h = form.launch(m, "shrimp", 26., 6.2, .5, GREEN, OXIDE, CREAM, CREAM, WOOD, .5, free=2.6, up=1.35, aft=.1, low=.2, draught=2.4, rocker=.8, wall=(.2, .8), camber=.05,
                    stern=.8, stern_low=.62, tuck=.55, rake=2.6, tip=.35, flare=.75, deck_stuff="teak", deck_tint=None, plank=1., trim="gloss", skeg=0, ribbed=0, scuppers=6,
                    band=.3, cap=(.26, .07), rub=(.08, .12, .42), boot=(.12, .3, .25))
    ports(m, h), stern(m, h), house(m), cockpit(m, h), foredeck(m, h)
    top.upper(m)
    marks(m, h)


def ports(m, h):
    """Six round ports of brass in each side, each with its green tear."""
    for left in (False, True):
        for y in (-7.6, -5.1, -2.6, -.1, 2.4, 4.9, 7.2):
            with h.on(m, y, 1.37 + .012 * max(0, y) ** 1.5, left):
                form.port(m, 0, 0, .15, room=m.pick(("lamp", "sheer", "floral", "gap")))


def stern(m, h):
    """A slatted platform on iron brackets, a ladder to the rail, her name carved and gilded."""
    for k in range(9):
        box(m, "teak", (-1.9, -14.05 + .145 * k, .4), (1.9, -13.92 + .145 * k, .45), .006)
    for x in (-1.5, -.5, .5, 1.5):
        box(m, "steel", (x - .03, -14.0, .33), (x + .03, -12.5, .4), .004, tint="charcoal")
        rod(m, "steel", (x, -13.7, .33), (x, -12.6, -.2), .025, 6, tint="charcoal")
    marine.ladder(m, (1.62, -13.2, .45), (1.62, -12.92, 2.75), .46, hooks=.3, tint="silver")
    with h.sheet(m, stern=True) as s:
        for words, font, high, z, ink in (("DOÑA PACIENCIA", "carved", .28, 1.95, GOLD), ("MARINA DEL SOL", "roman", .15, 1.52, CREAM)):
            letters.flat(s, "gloss", [(ink, letters.moved(letters.lay(words, font, high, fit=(2.7, high)), -.25, z))], -.011)
    form.stern_lamp(m, h, 2.28, .4, WOOD)
    cloth.flag(m, -.9, -12.9, 2.72, "sun", .8, 2.0)


def marks(m, h):
    """Her name on both bows, older green where she has rubbed along quays, fenders, rails."""
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left, hang=True) as s:
            letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("DOÑA PACIENCIA", "carved", .2), way * 8.7, -.69))], -.012)
        with h.sheet(m, left=left) as s:
            for y, z, w, v in ((-9.3, 1.9, .5, 1.3), (-3.9, 1.5, .35, 1.), (1.1, 1.3, .4, .9), (6.2, 1.9, .5, 1.4), (10.1, 2.3, .4, 1.5)):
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


def house(m):
    """The lower house: cream boards over a varnished plinth, windows with brass rims and a curtain in each, a glazed door aft."""
    HOUSE.draw(m, CREAM, "paint", aft=False)
    rooms = ("sheer", "floral", "lamp", "drapes", "halfblind")
    for k, y in enumerate((-4.9, -3.25, -1.6, .05, 1.7)):
        form.glaze(m, HOUSE, [[(y - .55, 3.06), (y + .55, 3.06), (y + .55, 3.98), (y - .55, 3.98)]], room=rooms[k], rim="#b98a3c", tone=.8, corner=.12, wide=.045, proud=.01)
    with form.lamps_on(m, .7):
        form.glaze(m, HOUSE, [[(a - .48, 3.1), (a + .48, 3.1), (a + .48, 3.98), (a - .48, 3.98)] for a in (-2.3, -1.15, 0, 1.15, 2.3)], front=True, room="dining", tone=.75, rim="#b98a3c", corner=.12, wide=.045, proud=.016, cut=.3)
    form.streaks(m, HOUSE, [(y + d, 3.03, .13, .5) for y in (-4.9, -1.6, 1.7) for d in (-.5, .5)], .4)
    for z, high, out in ((2.5, .5, .012), (2.98, .05, .03), (4.18, .07, .03)):
        rim = HOUSE.rim(z)
        marine.trim(m, "gloss", [(-.05, -high / 2), (out, -high / 2), (out, high / 2), (-.05, high / 2)], np.insert(rim, 2, z, 1), tint=WOOD)
    with form.lamps_on(m, .7), m.along((-2.2, AFT), (2.2, AFT), DECK):
        _back(m)


def _back(m):
    """The after end: varnished boards, a pair of glazed doors, a window with a flower box, the bell, a lamp."""
    m.quads("gloss", [[(0, .0, -.1), (4.4, .0, -.1), (4.27, .0, 2.14), (.13, .0, 2.14)], [(4.396, .03, -.1), (.004, .03, -.1), (.004, .03, 2.14), (4.396, .03, 2.14)]], tint="#3c2414")
    for k in range(22):
        box(m, "gloss", (k * .2 + .004, -.005, -.1), (k * .2 + .196, .03, 2.14), .006, hide="fb", tint=WOOD, vary=.09)
    form.window(m, 1.55, .12, 2.2, 1.86, "sheer", (.1, .5), .8, "#7b4a26", -.02, .09), form.window(m, 2.2, .12, 2.85, 1.86, "sheer", (.5, .9), .8, "#7b4a26", -.02, .09)
    form.window(m, .35, .85, 1.25, 1.75, "kitchen", (0, 1), .85, "#b98a3c", -.02, .06), form.window(m, 3.15, .85, 4.05, 1.75, "lamp", (0, 1), .85, "#b98a3c", -.02, .06)
    for x in (2.1, 2.3):
        lathe(m, "brass", [(.012, 0), (.03, .02), (.03, .05), (0, .06)], x, -.07, 1., 8)
    barroom.bell(m, 1.38, 1.62, -.03, .8)
    lamps.bulkhead(m, 2.98, -.02, 1.95, .09)
    with m.at(3.6, -.04, .72):
        gardens.window_box(m, .9, tint=GREEN, plain=True)


def cockpit(m, h):
    """Posts under the boat deck, a bench round the stern, two cane chairs, a game of dominoes nobody has finished."""
    for s in (-1, 1):
        for y in (-9.45, -7.7)[s < 0:]:
            x = h.rail(y)[0] - .3
            lathe(m, "gloss", [(.06, 0), (.06, .5), (.045, .54), (.06, .6), (.036, .75), (.05, 1.4), (.04, 1.46), (.055, 1.5), (.055, 2.1), (0, 2.1)], s * min(x, 2.45), y, DECK - .02, 9, tint=WOOD)
    form.settee(m, (1.25, -11.15), (-1.55, -11.15), DECK, .6, "#d8cba6", WOOD, .36, pillows=((.4, OXIDE), (1.4, GREEN), (2.6, OXIDE)))
    furniture_light.round_table(m, .1, -10.75, DECK, .36, .62, WOOD, things=2)
    resort.wicker_chair(m, 1.75, -10.25, DECK, 50, "#cfae78", GREEN, CREAM)
    resort.fruit_bowl(m, .15, -10.7, DECK + .64, "lemon", 5, .12)
    animals.cat(m, 1.95, -6.5, DECK + .01, 120)
    for x, y, kind in ((2.25, -7.2, "fern"), (-2.3, -6.3, "agave"), (2.3, -6.25, "geranium")):
        with m.at(x, y, DECK + .01):
            gardens.potted(m, kind, plain=kind == "fern")
    form.steps(m, (-1.9, -9.75, DECK), (-1.9, -7.55, FLY), .66, WOOD, closed=False)
    form.banister(m, (-1.9, -9.6, DECK + .1), (-1.9, -7.6, FLY - .05), .37)
    form.soffit(m, -1.4, -9.4, 2.1, -6.0, FLY - .172, [(0.3, -7.8, 1)], 12, CREAM)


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
    rod(m, "gloss", (.38 - side, 8.9, h.deck(8.9, side - .4) - .02), (.38 - side, 8.9, z + 1.95), .035, 7, taper=.7, tint=WOOD)
    cloth.washing(m, (-2.1, 4.6, 4.95), (.38 - side, 8.88, z + 1.9), .16, (("dress", "roses", None), ("trousers", "plain", "#5d6f86"), ("shirt", "plain", "#e9e2cf"), ("towel", "plain", "#d9a93c"), "shorts"), .95, order=True)
    things.moor(m, h, (-10.6, -4.6, 4.3), None)
    marine.hatch(m, 0, 8.25, h.deck(8.25) - .02, .7, .7, tint=CREAM)
    household.coolbox(m, -1.55, 5.3, h.deck(5.3, 1.5), 80)
