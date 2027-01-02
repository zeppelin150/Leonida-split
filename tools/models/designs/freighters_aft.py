"""Concha Soledad, thirty years old: the old sort of box ship with her house, her bridge and her funnel at the stern. A storm threw one of her stacks over, and it still hangs there."""
import numpy as np

from . import freighters_bits as bits
from . import freighters_deck as deck
from . import freighters_house as house
from . import freighters_hull as hulls
from . import freighters_load as load
from . import freighters_stow as stow

FIRMS = (3, 3, 3, 0, 2, 4, 6, 7, 1, 5)


def ship(m, c):
    h = hulls.hull(m, c)
    sides(m, h, c)
    cargo(m, h, c)
    after(m, h, c)
    forward(m, h, c)


def sides(m, h, c):
    hulls.owner(m, h, "CONCHA SUR", -33, 4.7, 5.9, "#e8e2d2", ghost=("NORVANE", "#4a7888"))
    hulls.marks(m, h, c)
    for y, z, long, high, left in ((-62, 6.5, 13, 3.4, False), (52, 5.2, 9, 3, False), (-88, 5, 8, 4, True), (38, 7, 15, 2.6, True), (96, 7, 6, 2, True)):
        hulls.patch(m, h, y, z, long, high, m.pick(("#2f5b70", "#47788a", "#416f80")), left)
    for y, z, long, high, left in ((20, 3.6, 5, 1.6, False), (-35, 3.4, 7, 1.3, True)):
        hulls.patch(m, h, y, z, long, high, "#8a5340", left, False)
    hulls.drains(m, h, 13, -108, 96)
    hulls.scraped(m, h, -95, 70, 3.4, 1.6, 9)
    hulls.scraped(m, h, -95, 70, 7.6, .9, 5)
    hulls.side_rail(m, h, -119.4, 98, "white", gaps=((32.3, 43.8, 1),))
    load.torn_rail(m, h, 32.3, 43.8)
    hulls.stern_rail(m, h)
    hulls.shell(m, h, 98., 1.25, .3, 3., c.paint, "#c9c4b6", "white")


def cargo(m, h, c):
    tops = (6, 6, 5, 6, 5, 4, 5, 5, 4, 4, 4, 3)          # lower and lower towards the bow: the bridge has to see the sea two ship's lengths ahead
    steps = {0: [(0, .1, 1)], 2: [(.3, .6, 1)], 3: [(.9, 1, 1)], 4: [(0, .35, 1)], 5: [(.5, .8, 2), (0, .1, 1)], 7: [(.15, .5, 1)], 8: [(0, .2, 1)], 9: [(0, .3, 1), (.7, 1, 1)], 11: [(.4, .6, 1)]}
    bays = stow.line(h, -79.8, 12, tops, steps, 1.9)          # 14.1 m from one bay to the next, as on every ship of her kind
    bays[8].high[-3:] = 0
    stow.run_of(m, h, bays, c, ("HOLD 6", "HOLD 1"))
    load.fallen(m, bays[8])
    spill(m, h, bays)
    stow.boxes(m, bays, FIRMS, .55, cold=((0, 3, 8), (1, 0, 3)))
    stow.rods(m, bays)
    deck.pipes(m, h, bays[0].y0, bays[-1].y1, bays[-1].half - 2.2)
    return bays


def spill(m, h, bays):
    """Where the beach balls have rolled to: the boxes before and behind, the hatch, the walkway, and as far as the bridge wing."""
    at, top = bays[8], lambda bay, tiers: bay.z + tiers * stow.HIGH + .01
    load.balls(m, [(at.x(7), at.y0 + 7, top(at, 4), 15, 2.2, 4.5), (at.x(4), at.y0 + 8, top(at, 4), 9, 3, 4), (bays[9].x(9), bays[9].y0 + 3, top(bays[9], 3), 10, 2.3, 2.6),
                   (bays[7].x(9), bays[7].y1 - 3, top(bays[7], 5), 7, 2, 2.4), (14.3, at.y0 + 4, h.deck(30, 14.3), 8, .5, 9), (bays[2].x(8), -48, top(bays[2], 5), 3, 2, 3)])


def after(m, h, c):
    """House, bridge, boats and funnel, and the mooring deck under her stern flag."""
    z, half, y0, y1 = h.deck(-90), c.house_half, -96., -83.
    house.storeys(m, c, y0, y1, half, z, 0, 3, lambda side, k: _lights(side, 2 * half, y1 - y0, k))
    house.storeys(m, c, y0 + 1.2, y1, half - 1.7, z, 3, 6, lambda side, k: _lights(side, 2 * half - 3.4, y1 - y0 - 1.2, k))
    for s in (-1, 1):
        for k in (3, 5):
            a, b = sorted((s * (half - 1.7), s * (half + .6)))
            house.ledge(m, a, y0, b, y1, z + 3 * k + .11, c.decks_up, "fk" + ("r" if s > 0 else "l"), c.house)
        x = s * 15.1
        house.lifeboat(m, x, y0 + 5.2, z + 4.3, s)
        with m.along((s * half, y0), (s * half, y1)) if s > 0 else m.along((s * half, y1), (s * half, y0)):
            bits.door(m, 2.2, z, c.house, lit=True, leaf=c.trim), bits.door(m, 10.5, z + 3, c.house)
        house.ledge(m, *sorted((s * half, s * 15.9))[:1], y0 + .6, sorted((s * half, s * 15.9))[1], y0 + 10.4, z + 3., c.decks_up, "fk" + ("r" if s > 0 else "l"), c.house)
    house.zigzag(m, c, 3.5, y0, z, 3)
    house.zigzag(m, c, -3.5, y0 + 1.2, z + 9, 3)
    top = z + 18
    house.bridge(m, c, y1 - 5.5, y1 + .6, 9.6, top, 15.9, stays=3.4, closed=False)
    roof = top + 2.9 + .22
    house.monkey(m, c, -9.3, y1 - 5.2, 9.3, y1 + .4, roof)
    house.tower(m, c, 0, y1 - 3, roof, 10.8, ("#c8612c", "white", "#2f5b94"))
    house.clutter(m, -10.6, y0 + 3.6, 10.6, y1 - 6.3, top + .1, c.house)
    deck.funnel(m, c, -107, z, 14.85, 9.6, 27., badge)
    load.sunday(m, 6.1, -107, z + 14.94, ((-4.6, -109.5, 10), (-5.9, -109.4, -5), (-7.3, -109.6, 20), (4.4, -103.4, 80)))
    load.hoop(m, -3.5, -112.06, z)
    deck.sterndeck(m, h, c, -115.2, "#4f7d57")
    house.ensign(m, 0, -119.3, z, 5.5, ("white", "#2f7f7a", "white"))


def _lights(side, wide, deep, k):
    """Where the windows are: many to the front and the sides, few aft, where the stairs climb."""
    if side == "front":
        return np.linspace(1.6, wide - 1.6, 9) if k > 3 else ()
    if side == "aft":
        return (1.8, 4.2, wide - 4.2, wide - 1.8)
    return np.linspace(1.5, deep - 1.5, 5)


def badge(m, x, high):
    """The line's sign: a white shell on a dark disc."""
    hulls.emblem(m, "conch", 2.6, x, high * .4, -.02, disc="#e8e2d2")


def forward(m, h, c):
    z = h.deck(103)
    deck.breakwater(m, 0, 90.5, h.deck(90), 3.2, 9.4, "#c9c4b6")
    deck.foredeck(m, h, c, 102, "#4f7d57")
    deck.foremast(m, 0, 108.5, z, 12, c.mast)
    hulls.stays(m, h, 98., 1.2, .3, "#c9c4b6")
