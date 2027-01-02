"""Brinewell Fortuna, three years old and 300 metres long: bridge a third of the way from the bow, funnel far aft, a white shield at the stem that parts the wind."""
import numpy as np

from parts.drawings import drawing
from shop import letters

from . import freighters_bits as bits
from . import freighters_deck as deck
from . import freighters_house as house
from . import freighters_hull as hulls
from . import freighters_load as load
from . import freighters_stow as stow

FIRMS = (0, 0, 0, 0, 1, 4, 5, 5, 2, 7)
WINGS = 24.                      # half her beam: whoever brings her alongside has to look straight down her side
LASHED = 2.3                     # between two bays there is a bridge to lash them from, and so 14.5 m from one bay to the next, as measured on a real ship of this size


def ship(m, c):
    h = hulls.hull(m, c)
    sides(m, h, c)
    cargo(m, h, c)
    tower(m, h, c)
    engines(m, h, c)
    bow(m, h, c)


def sides(m, h, c):
    hulls.owner(m, h, "BRINEWELL", -27, 5.6, 5.9, font="heavy", space=.3)
    hulls.marks(m, h, c)
    hulls.patch(m, h, 62, 6.4, 7, 2.4, "#464b51", False)
    hulls.patch(m, h, -96, 5.5, 10, 3, "#33373c", True)
    hulls.drains(m, h, 9, -130, 110)
    hulls.scraped(m, h, -120, 60, 4, 1.8, 6)
    hulls.side_rail(m, h, -149.3, 106)
    hulls.stern_rail(m, h)


def cargo(m, h, c):
    after = stow.line(h, -143.8, 4, (5, 6, 6, 5), {0: [(0, .1, 1), (.4, .6, 1)], 1: [(.75, 1, 1)], 2: [(.2, .5, 1)], 3: [(.6, .9, 2)]}, LASHED)
    middle = stow.line(h, -71, 8, (6, 7, 7, 7, 7, 7, 6, 7), {0: [(.5, 1, 1)], 1: [(0, .3, 1)], 2: [(.45, .8, 1)], 5: [(.1, .4, 2), (.85, 1, 1)], 6: [(.3, .5, 1)], 7: [(.6, .95, 1)]}, LASHED)
    fore = stow.line(h, 63, 4, (5, 5, 4, 3), {0: [(.3, .7, 1)], 1: [(0, .25, 1)], 2: [(.35, .65, 1)]}, LASHED)
    for k in (3, 4):
        middle[k].high[-3:] = 4
    for k, (bays, holds) in enumerate(((after, ("HOLD 9", "HOLD 8")), (middle, ("HOLD 7", "HOLD 4")), (fore, ("HOLD 3", "HOLD 1")))):
        stow.run_of(m, h, bays, c, holds)
        stow.boxes(m, bays, FIRMS, .62, age=.3, cold=((7, 4, 11), (6, 9, 13)) if k == 1 else ())
        stow.rods(m, bays, 3)
    at = middle[3]
    load.yacht(m, at.x(at.n - 2), (at.y1 + middle[4].y0) / 2, at.z + 4 * stow.HIGH)
    for a, b, bay in ((-143, -92, after[0]), (-71, 36, middle[0]), (63, 90, fore[2])):
        deck.pipes(m, h, a, b, bay.half - 2.2, tint="#8f9a9c")


def tower(m, h, c):
    """The house: one smooth slab of nine decks, the line's blue running up its edges, and a bridge as wide as the ship."""
    z, half, y0, y1, floors = h.deck(54), c.house_half, 48., 59., 9
    house.storeys(m, c, y0, y1, half, z, 0, floors, lambda side, k: _lights(side, 2 * half, y1 - y0, k))
    top = z + floors * 3
    _paint(m, c, half, y0, y1, z, top)
    house.zigzag(m, c, 0, y0, z, floors)
    house.bridge(m, c, y1 - 5.5, y1 + .6, 0, top + .1, WINGS)
    for s in (-1, 1):
        house.sidelight(m, s, s * WINGS, y1 - 2, top - .25)
        bits.sticks(m, "steel", [(s * (WINGS - .5), y, top - .1) for y in (y1 - .8, y1 - 4.4)], [(s * half, y, top - 8.5) for y in (y1 - .8, y1 - 4.4)], .24, c.house, 4)
        x = s * (half + 2.)
        house.lifeboat(m, x, y0 + 5.4, z + 4.2, s, 8.2)
        lo, hi = sorted((s * half, s * (half + 2.9)))
        house.ledge(m, lo, y0 + .4, hi, y0 + 10.6, z + 3, c.decks_up, "fk" + ("r" if s > 0 else "l"), c.house)
        with m.along((half, y0), (half, y1), z) if s > 0 else m.along((-half, y1), (-half, y0), z):
            bits.door(m, 2.1 if s > 0 else 8.9, 0, c.house, lit=True, leaf=c.trim)
    roof = top + .1 + 2.9 + .22
    house.monkey(m, c, -11, y1 - 5.2, 11, y1 + .4, roof)
    house.clutter(m, -half + 1, y0 + 1, half - 5, y0 + 5.4, top + .1, c.house)
    house.tower(m, c, 0, y1 - 3, roof, 6.4, ("#2d6389", "white", "#2d6389"), 3.4)
    bits.rail(m, [(-half + .2, y0 + 6.2, top + .1), (-half + .2, y0 + .2, top + .1), (half - .2, y0 + .2, top + .1), (half - .2, y0 + 6.2, top + .1)], tint=c.house)


def _paint(m, c, half, y0, y1, z, top):
    """Blue edges, her line's star on both sides, and two words to her own crew."""
    for x in (-half, half):                                       # the blue edges, a hand proud of the walls
        a, b = sorted((x - np.sign(x) * 1.15, x + np.sign(x) * .09))
        bits.block(m, bits.square(a, y1 - 2.3, b, y1 + .09), z, top - z - .25, c.trim, lid=False)
    with m.along((half, y0), (half, y1), top - 7.5):
        hulls.emblem(m, "star", 3.4, 4.6, 0, -.11, swap={"#d9a53a": c.trim})
    with m.along((-half, y1), (-half, y0), top - 7.5):
        hulls.emblem(m, "star", 3.4, 7.4, 0, -.11, swap={"#d9a53a": c.trim})
    with m.along((half, y1), (-half, y1), z):                     # what every ship says to her own crew, between the two groups of windows
        letters.flat(m, "paint", [(c.trim, [word for k, words in ((6, "SAFETY"), (5, "FIRST")) for word in letters.moved(letters.lay(words, "heavy", 1.9, fine=.04), half, k * 3 + 1.5)])], -.016)


def _lights(side, wide, deep, k):
    """Windows in two groups on the front, high ones only; a strip of them on each side; aft beside the stairs."""
    if side == "front":
        return [*np.linspace(2.2, wide * .34, 3), *np.linspace(wide * .66, wide - 2.2, 3)] if k > 4 else ()
    if side == "aft":
        return (2.2, 4.6, wide - 4.6, wide - 2.2)
    spots, star = (np.linspace(1.7, deep - 3.6, 4), 4.6) if side == "right" else (np.linspace(3.6, deep - 1.7, 4), 7.4)
    return spots if k not in (6, 7) else spots[np.abs(spots - star) > 2.4]                 # none behind the star


def engines(m, h, c):
    """Her funnel and engine casing, alone between two blocks of boxes, and what little room there is at the stern."""
    z = h.deck(-78)
    deck.funnel(m, c, -78, z, 16.5, 12, 27.5, lambda m, x, high: hulls.emblem(m, "star", 3., x, high * .42, -.02, swap={"#d9a53a": "white"}))
    house.clutter(m, -10.6, -82.5, 10.6, -81.4, z + 16.6, c.house)
    for s in (-1, 1):
        bits.rungs(m, (s * 8, -83.2, z), (s * 8, -83.2, z + 17.6), .42, .33, "white")
        deck.winch(m, s * 18., -81, z, 90, 4, 2, "#56655f")
    deck.sterndeck(m, h, c, -146.9, "#56655f")
    house.ensign(m, 0, -149.2, z, 6, ("#2d6389", "white", "#2d6389"))


def bow(m, h, c):
    """The shield that carries the flare of her bow nine metres up, and the moorings that lie dry behind it."""
    edge, out = hulls.shell(m, h, 108., 8.4, .16, 15., "#eceae2", "#b9bcb6", "#2d6389", .2, 5, .34)
    q, n = hulls.bow_line(h, 108.)
    for k in range(2, len(q) - 2):
        bits.sticks(m, "steel", [q[k] - n[k] * 1.1], [edge[k] - n[k] * .3 - (0, 0, .4)], .13, "#b9bcb6", 4)
        bits.sticks(m, "steel", [q[k] - n[k] * .9 + (0, 0, 1.5)], [q[k] + (edge[k] - q[k]) * .25 - n[k] * .2], .09, "#b9bcb6", 4)
    tall = (edge - q)[:, 2:]
    for k in (.3, .55, .8):                                       # stringers along its inner side
        ring = (q + out * ((.16 * k - .34 * k * k) * tall - .24) + tall * k * (0, 0, 1))[2:-2]
        bits.sticks(m, "steel", ring[:-1], ring[1:], .11, "#b9bcb6", 4)
    hulls.cheek(m, h, 108., 8.4, .16, .34, drawing("star", {"#d9a53a": "#2d6389"}), 24., 4.4)      # her line's star on both cheeks
    deck.foredeck(m, h, c, 130, "#56655f")
    deck.foremast(m, 0, 138, h.deck(138), 14.5, "white")
