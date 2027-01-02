"""Force Majeure: what a lawyer buys with other people's disasters. Her navy hull, the platform, the after deck and the foredeck with its pool. Her heights are in
yachts_mega_plan.py, the main house in yachts_mega_house.py and the saloon in yachts_mega_saloon.py, the bridge in yachts_mega_bridge.py, the decks above in yachts_mega_top.py.

People stand on her after deck at z = 2.2, about (1.5, -18) and (-1.6, -16): from y = -22 to -15 it stays open in the middle.
"""
import numpy as np

from parts import cloth, gardens, hulls, hulls_more, marine, pools, resort
from shop import letters
from shop.outline import rounded, wound
from shop.solids import box, plate

from . import yachts_form as form
from . import yachts_mega_house as rooms
from . import yachts_mega_things as own
from . import yachts_mega_top as top
from . import yachts_things as things
from .yachts_mega_plan import DECK, GOLD, HOUSE, LANDING, NAVY, PAD, RED, SHUT, STAIR, STEP, STERN, TWO, WHITE

GATE = (2.46, 3.53)                                              # the ways through her transom, metres from the middle
GONE = [(-24., DECK), (-22.22, DECK), (-22.22, 3.4), (-24., 3.4)]


def yacht(m):
    h = form.launch(m, "yacht", 47.2, 9.5, .4, NAVY, "#6d2a24", WHITE, age=.15, gates=True, gone=(GONE,), well=(DECK, STEP), free=3., up=1.75, aft=0., low=.12, draught=2.4, rocker=.9,
                    rake=6.2, tip=-.9, wall=(.38, .62), camber=.03, thick=.16, flare=1., rub=(.07, .1, .12), cap=(.3, .06), boot=(.16, .34, .3), trim="gloss", wood=form.WOOD, nose=.09, tuck=.3)
    sides(m, h), sole(m, h), transom(m, h), platform(m, h), after(m)
    rooms.house(m), foredeck(m, h)
    top.upper(m)
    gear(m, h), hulls_more.sterngear(m, h, at=.14)


def sides(m, h):
    """Long windows of the cabins low in the navy, a white knuckle that runs out forward, round ports, her name in gold, steel lips where anchors go."""
    form.line(m, h, .95, .07, .1, WHITE, stern=False)
    slot = lambda a, b: [(a, 1.1), (b - .25, 1.1), (b, 1.75), (a + .25, 1.75)]
    form.glaze(m, h, [slot(a, a + 2.1) for a in (-8.6, -6.3, -4.)], corner=.1, room="suite", tone=.55, rim="#c9ccca", wide=.03)
    form.glaze(m, h, [slot(a, a + 2.1) for a in (.6, 2.9, 5.2)], corner=.1, room="suite", tone=.5, rim="#c9ccca", wide=.03)
    for left in (False, True):
        way = -1 if left else 1
        for y in (9.2, 10.4, 11.6, 12.8, 15.2, 16.4):
            with h.on(m, y, 1.6 + .03 * (y - 9), left):
                form.port(m, 0, 0, .2, "silver", room="lamp")
        with h.sheet(m, left=left) as s:
            letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("FORCE MAJEURE", "roman", .42, space=.12), way * -14.2, 1.45))], -.016)
            letters.flat(s, "gloss", [("#e6c67e", letters.moved(letters.lay("FORCE MAJEURE", "roman", .5, space=.16), way * 15.6, 2.52))], -.016)
            for k in range(9):
                box(s, "smoked", (way * (-19.3 - .22 * k) - .07, -.012, 1.3), (way * (-19.3 - .22 * k) + .07, .0, 1.8), 0, hide="f", tint=form.GLASS)
    form.streaks(m, h, [(-19.5, 1.25, .3, .9), (17.9, 2.9, .3, 1.5), (-10.2, 2.3, .2, 1.2), (8.2, 2.5, .2, 1.3)], .25)


# the main deck ------------------------------------------------------------------------------------------------

def sole(m, h):
    """Teak from the gates in her transom along both side decks and under the house, its edge let into her sides."""
    rim = np.roll(hulls.room(h, STERN, STEP, DECK, -.03, 40), -2, 0)          # now from her starboard side forward and back along the port side
    a, b = GATE
    aft = [(-b, STERN), (-b, -22.95), (-a, -22.95), (-a, -22.6), (a, -22.6), (a, -22.95), (b, -22.95), (b, STERN)]
    k = int(np.argmin(rim[:, 1] + 99 * (rim[:, 0] > 0)))                     # the port quarter
    form.planks(m, np.concatenate([np.roll(rim, -k - 1, 0), aft]), DECK)
    for s in (-1, 1):
        box(m, "gelcoat", (s * a, -22.95, DECK - .3), (s * b, -22.2, DECK - .002), .02, hide="tf", tint=WHITE)
        in_, y, top = s * (b + .008), STERN + .005, 3.048                   # closes the hollow between quarter and bulwark: its face, its cheek, its head
        m.both("gelcoat", [[(in_, y, DECK), (s * 4.24, y, DECK)], [(in_, y, top), (s * 4.33, y, top)]], tint=NAVY)
        m.both("gelcoat", [[(in_, y, DECK), (in_, y - .25, DECK)], [(in_, y, top), (in_, y - .25, top)]], tint=NAVY)
        m.both("gelcoat", [[(in_, y, top), (s * 4.3, y, top)], [(in_, y - .2, top), (s * 4.22, y - .2, top)]], tint=NAVY)
        _side_door(m, h, s)


def _side_door(m, h, s):
    """The side decks end at a shut door: from here forward the guests' deck hangs too low to stand under, and one goes over it instead, by the stairs aft."""
    y, top = SHUT, TWO - .29
    edge = [(HOUSE.half(y, z) - .03, z) for z in (top, 3.3, DECK - .01)] + [(h.out(y, z) - h.thick + .02, z) for z in (DECK - .01, 2.8, h.rail(y)[1])] + [(4.06, TWO - .44), (3.94, TWO - .44), (3.72, top)]
    with m.at(0, y, 0):
        with m.at(mirror=s < 0):
            plate(m, "gelcoat", wound(edge), .05, tint=WHITE)
            box(m, "gelcoat", (3.52, -.03, DECK + .1), (4.14, 0, 4.12), .012, hide="b", tint=WHITE)
            for a, b, c, d in ((3.49, DECK + .07, 3.5, 4.14), (4.16, DECK + .07, 4.17, 4.14), (3.49, 4.14, 4.17, 4.15)):
                box(m, "rubber", (a, -.008, b), (c, 0, d), 0, hide="b", tint="#22262a")
            marine.pipe(m, [(4.05, -.03, 3.1), (4.05, -.085, 3.1), (4.05, -.085, 3.4), (4.05, -.03, 3.4)], .012)
        box(m, "gloss", (s * 3.8 - .2, -.036, 3.62), (s * 3.8 + .2, -.03, 3.86), 0, hide="b", tint=NAVY)
        letters.flat(m, "smooth", [(GOLD, letters.moved(letters.lay("CREW ONLY|POOL: UP AND OVER", "plain", fit=(.34, .15), fine=.06), s * 3.8, 3.74))], -.038)


def transom(m, h):
    """What is left of her transom over the deck, between the two gates: a low wall that carries the sofa's back, varnished wood on it."""
    edge, wide, k = h.net[:, 0], GATE[0] - .04, np.linspace(-1, 1, 11)
    face = lambda z, off: np.column_stack([wide * k, np.interp(z, edge[:, 2], edge[:, 1]) - h.corner - h.tuck * (1 - (wide * k / (np.interp(z, edge[:, 2], edge[:, 0]) - h.corner)) ** 2) + off,
                                           np.full(11, z)])
    out, in_ = (np.stack([face(z, off) for z in np.linspace(DECK - .002, h.rail(-22.)[1], 4)]) for off in (0., .16))
    m.grid("gelcoat", out, tint=NAVY), m.grid("gelcoat", in_[:, ::-1], tint=WHITE)
    for j, flip in ((0, -1), (-1, 1)):
        m.grid("gelcoat", np.stack([out[:, j], in_[:, j]], 1)[:, ::flip], tint=NAVY)
    a, c = .15, .039
    marine.trim(m, "gloss", [(-a, 0), (a, 0), (a, c), (a - .021, .06), (.021 - a, .06), (-a, c)], (out[-1] + in_[-1]) / 2, tint=form.WOOD)


def platform(m, h):
    """The bathing platform with lights under it, a stair up either side, between them the garage door with her name and port in brass."""
    z = .7
    form.deck(m, rounded(7.6, 3.4, .5, 5, 0, -23.95), z, .26, teak=.12)
    box(m, "gelcoat", (-3.3, -25.0, .04), (3.3, -22.6, .46), .08, hide="t", tint=NAVY)
    for s in (-1, 1):
        form.steps(m, (s * 3.0, -24.95, z), (s * 3.0, -22.94, DECK), 1.0, rise=.2)
        marine.pipe(m, [(s * 2.44, -24.9, z), (s * 2.44, -24.8, 1.7), (s * 2.44, -23.25, 3.32), (s * 2.44, -22.72, 3.32), (s * 2.44, -22.68, 2.9)], .024)
        marine.cleat(m, s * 3.3, -25.3, z, .36, 0)
        m.quads("led", [[(s * 1.9 - 1.1, -25.66, .5), (s * 1.9 + 1.1, -25.66, .5), (s * 1.9 + 1.1, -25.66, .55), (s * 1.9 - 1.1, -25.66, .55)]], tint="#4fb9ff")
    form.quarters(m, h, [(-25.35, .4), (-25.2, .8), (-24.75, 1.2), (-23.9, 2.3), (-23.0, 3.05)], 3.535, NAVY, .3)
    form.stern_lamp(m, h, 2.62, .7, out=.05)
    with h.sheet(m, stern=True) as s:
        for a, b, c, d in ((-2.0, .8, 2.0, .83), (-2.0, 2.5, 2.0, 2.53), (-2., .8, -1.97, 2.53), (1.97, .8, 2., 2.53)):
            s.quads("rubber", [[(a, -.008, b), (c, -.008, b), (c, -.008, d), (a, -.008, d)]], tint="#0d1420")
        letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("FORCE MAJEURE", "roman", .36, space=.1, fit=(3.5, .36)), 0, 1.95)),
                                  (GOLD, letters.moved(letters.lay("ISLAS DEL SOL", "roman", .2, space=.14), 0, 1.5))], -.014)
    marine.ladder(m, (.8, -25.68, -.66), (.8, -25.68, .74), .45, hooks=.4)
    resort.towel_rolls(m, -1.6, -23.9, z, 0, 8, .5, ("white", "navy")), things.shoes(m, 1.5, -24.9, z + .01, 5)
    things.scooter(m, .45, -24.6, z + .01, 92, NAVY, "#e9e7e0", GOLD)


def after(m):
    """Seats round the stern, the middle left free to dance; two bays in tubs beside the glass; lamps in a wooden ceiling."""
    for a, b in (((2.3, -21.5), (.05, -21.5)), ((-.05, -21.5), (-2.3, -21.5))):
        form.settee(m, a, b, DECK, .75, PAD, back=.36, pillows=((.35, NAVY), (1.9, RED)))
    for s in (-1, 1):
        with m.at(s * 3.35, -14.5, DECK):
            gardens.potted(m, "areca", "glazed", .5, tint=NAVY)
        with m.at(s * 1.2, -20.7, DECK):
            marine.pod(m, "gelcoat", [(0, .28, .28, 0, 2), (.05, .07, .07, 0, 2), (.42, .07, .07, 0, 2), (.46, .2, .2, 0, 2)], 14, tint=WHITE)
            marine.slab(m, "marble", rounded(1.1, .66, .3, 5), .5, .035, .01)
    own.glasses(m, [(1.0, -20.7), (1.35, -20.6), (-1.1, -20.8), (-1.4, -20.6)], DECK + .5)
    resort.wine_cooler(m, 1.2, -20.85, DECK + .5, glasses=0)
    own.fountain(m, 2.2, -14.62, DECK)
    form.soffit(m, -2.5, -19.3, 2.5, -14.12, TWO - .294, [(0, -16.8, 1)] + [(x, y, 0) for x in (-1.5, 1.5) for y in (-18.6, -14.9)], 12)
    x, wide, y0, y1 = STAIR
    tread = TWO - (TWO - DECK) / 12
    for s in (-1, 1):                                            # columns where the upper deck hangs out farthest
        marine.pipe(m, [(s * 2.72, -19.3, DECK - .05), (s * 2.72, -19.3, TWO - .25)], .055, tint="silver")
        form.steps(m, (s * x, y0, DECK), (s * x, y1, TWO), wide, rise=.21, closed=False)
        box(m, "teak", (s * x - wide / 2 + .03, y1 - .19, tread - .03), (s * x + wide / 2 - .03, y1 + .3, tread + .008), 0)          # the last tread runs on under the deck's edge for the game's collision
        for side in (-.5, .5):
            form.banister(m, (s * x, y0 + .2, DECK + .15), (s * x, y1 - .1, TWO), side)


def foredeck(m, h):
    """The stair down from the guests' deck, the pool, raised so that it can be a pool at all, beds to port of it, the tender under her sheet with the crane that lifts her, the anchor gear."""
    z = h.deck(13.4)
    with m.at(0, 13.45, h.deck(15.1) - .03):
        pools.raised_pool(m, rounded(2.7, 3.3, .7, 5), .3, rim=.28, coping="marble", tint="#eee9df", band=NAVY, wall="gelcoat", paint=WHITE, plain=True)
    box(m, "teak", (1.6, 13.0, z - .12), (1.98, 14.1, z + .2), .02, hide="b")          # up to the pool's rim
    for k, (x, y) in enumerate(((-2.3, 11.9), (-2.12, 14.1))):
        own.lounger(m, x, y, h.deck(y, 2.2) + .01, 185, PAD, (NAVY, None)[k])
    (x0, x1), head = LANDING[:2], LANDING[2]
    x, y = (x0 + x1) / 2, head + 1.47
    low, up = (x, y, h.deck(y, x) + .004), (x, head, TWO)
    form.steps(m, low, up, .96, rise=.21)          # six steps, each so deep that the game's collision keeps them all
    for side in (-.5, .5):
        form.banister(m, (x, y - .12, low[2] + .12), (x, head - .04, TWO), side)
    things.towel(m, 2.1, 14.6, h.deck(14.6, 2.1) + .01, 8, "white", "navy", .6, 1.3)
    things.rib(m, 0, 18.3, h.deck(18.2) + .12, 0, 3.3, cover=NAVY)
    for v in (17.3, 19.1):
        box(m, "gelcoat", (-.5, v - .06, h.deck(v) - .05), (.5, v + .06, h.deck(v) + .25), .02, hide="b", tint=WHITE)
    own.crane(m, 1.55, 16.5, h.deck(16.5, 1.6), 100)
    things.bow_gear(m, h, 21.4)
    tip, head = h.net[-1, -1, 1], h.net[-1, -1, 2]               # the rail's two ends meet under a plate at the stem
    marine.slab(m, "gloss", [(.05, tip + .1), (-.05, tip + .1), (-.3, tip - .55), (.3, tip - .55)], head + .072, .03, .008, tint=form.WOOD)
    marine.hatch(m, -1.3, 16.4, h.deck(16.4, 1.3), .7, .7, glass=True)


def gear(m, h):
    """Rails forward where her bulwark is low, cleats with their ropes, fenders, her ensign astern and a pennant at the bow."""
    way = hulls.loop(h, -.04, .15)
    start, stem = int(np.argmax(way[:, 1] > -.8)), int(np.argmax(way[:, 1]))
    marine.railing(m, way[start:2 * stem - start + 1], .62, 2, 1.7, .018, out=.04)
    things.moor(m, h, (-20.6, -11.5, 2.2, 14.6))
    hulls_more.fenders(m, h, (-18.2, -10.3, -.9, 8.6), "sausage", 1.1, .2, tint=NAVY)
    cloth.flag(m, 0, -22.6, 3.04, "sun", 1.0, 2.3)
    marine.whip(m, 0, 23.2, h.rail(23)[1], 1.6, 0)
