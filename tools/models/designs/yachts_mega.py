"""Force Majeure: what a lawyer buys with other people's disasters. Her navy hull, the platform, the after deck, the main house and the foredeck with
its pool; the two decks above are in yachts_mega_top.py and the things that only she has in yachts_mega_things.py.

People stand on her after deck at z = 2.6, about (1.5, -18) and (-1.6, -16): from y = -22 to -13.5 it stays open in the middle.
"""
import numpy as np

from parts import cloth, gardens, hulls, hulls_more, marine, marine_more, pools, resort
from shop import letters
from shop.outline import rounded
from shop.solids import box

from . import yachts_form as form
from . import yachts_mega_things as own
from . import yachts_mega_top as top
from . import yachts_things as things

DECK, TWO = 2.6, 5.2                                     # 2.6 m from deck to deck, as on real ones; at 3.3 she looked like a model of a smaller yacht
NAVY, GOLD, PAD, WHITE = "#22355a", "#c9a45a", "#d9cdb4", form.WHITE
AFT = -12.6
HOUSE = form.Shell([(2.4, 3.75, 3.6, AFT, 10.9, 7.6), (3.4, 3.72, 3.56, AFT, 10.2, 7.3), (5.04, 3.62, 3.4, AFT, 7.9, 6.4)], 8, 9, 13, 2.6)


def yacht(m):
    h = form.launch(m, "yacht", 47.2, 9.5, .4, NAVY, "#6d2a24", WHITE, age=.15, free=3., up=1.75, aft=0., low=.12, draught=2.4, rocker=.9, rake=6.2, tip=-.9, wall=(.38, .62), camber=.03,
                    thick=.16, flare=1., rub=(.07, .1, .12), cap=(.3, .06), boot=(.16, .34, .3), trim="gloss", wood=form.WOOD, nose=.09, tuck=.3)
    sides(m, h), platform(m, h), after(m, h), house(m), foredeck(m, h)
    top.upper(m)
    gear(m, h), hulls_more.sterngear(m, h, at=.14)


def sides(m, h):
    """Long windows of the cabins low in the navy, a white knuckle that runs out forward, round ports, her name in gold, steel lips where anchors go."""
    form.line(m, h, .75, .07, .1, WHITE)
    slot = lambda a, b: [(a, 1.3), (b - .25, 1.3), (b, 2.0), (a + .25, 2.0)]
    form.glaze(m, h, [slot(a, a + 2.1) for a in (-8.6, -6.3, -4.)], corner=.1, room="suite", tone=.55, rim="#c9ccca", wide=.03)
    form.glaze(m, h, [slot(a, a + 2.1) for a in (.6, 2.9, 5.2)], corner=.1, room="suite", tone=.5, rim="#c9ccca", wide=.03)
    for left in (False, True):
        way = -1 if left else 1
        for y in (9.2, 10.4, 11.6, 12.8, 15.2, 16.4):
            with h.on(m, y, 1.72 + .03 * (y - 9), left):
                form.port(m, 0, 0, .2, "silver", room="lamp")
        with h.sheet(m, left=left) as s:
            letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("FORCE MAJEURE", "roman", .42, space=.12), way * -14.2, 1.75))], -.016)
            letters.flat(s, "gloss", [("#e6c67e", letters.moved(letters.lay("FORCE MAJEURE", "roman", .5, space=.16), way * 15.6, 2.72))], -.016)
            for k in range(9):
                box(s, "smoked", (way * (-19.3 - .22 * k) - .07, -.012, 1.5), (way * (-19.3 - .22 * k) + .07, .0, 2.05), 0, hide="f", tint=form.GLASS)
    form.streaks(m, h, [(-19.5, 1.45, .3, .9), (17.9, 2.9, .3, 1.5), (-10.2, 2.3, .2, 1.2), (8.2, 2.5, .2, 1.3)], .25)


def platform(m, h):
    """The bathing platform with lights under it, a stair up either side, between them the garage door with her name and port in brass."""
    form.deck(m, rounded(7.6, 3.4, .5, 5, 0, -23.95), .56, .24, teak=.12)
    box(m, "gelcoat", (-3.3, -25.0, .02), (3.3, -22.6, .34), .08, hide="t", tint=NAVY)
    for s in (-1, 1):
        form.steps(m, (s * 3.0, -24.95, .56), (s * 3.0, -22.95, 3.05), 1.0, rise=.2)
        marine.pipe(m, [(s * 2.44, -24.9, .56), (s * 2.44, -24.8, 1.6), (s * 2.44, -23.1, 3.9), (s * 2.44, -22.7, 3.9), (s * 2.44, -22.65, 3.05)], .024)
        box(m, "teak", (s * 3.0 - .5, -22.95, DECK), (s * 3.0 + .5, -22.5, DECK + .22), .02)
        marine.cleat(m, s * 3.3, -25.3, .56, .36, 0)
        m.quads("led", [[(s * 1.9 - 1.1, -25.66, .38), (s * 1.9 + 1.1, -25.66, .38), (s * 1.9 + 1.1, -25.66, .43), (s * 1.9 - 1.1, -25.66, .43)]], tint="#4fb9ff")
    form.quarters(m, h, [(-25.35, .4), (-25.2, .8), (-24.75, 1.2), (-23.9, 2.3), (-23.0, 3.05)], 3.535, NAVY, .3, .13)
    form.stern_lamp(m, h, 2.66, .7, out=.05)
    with h.sheet(m, stern=True) as s:
        box(s, "gelcoat", (-3.42, -.06, 2.71), (3.42, 0, 2.995), .02, hide="f", tint=WHITE)
        for a, b, c, d in ((-2.0, .8, 2.0, .83), (-2.0, 2.6, 2.0, 2.63), (-2., .8, -1.97, 2.63), (1.97, .8, 2., 2.63)):
            s.quads("rubber", [[(a, -.008, b), (c, -.008, b), (c, -.008, d), (a, -.008, d)]], tint="#0d1420")
        letters.flat(s, "gloss", [(GOLD, letters.moved(letters.lay("FORCE MAJEURE", "roman", .36, space=.1, fit=(3.5, .36)), 0, 2.0)), (GOLD, letters.moved(letters.lay("ISLAS DEL SOL", "roman", .2, space=.14), 0, 1.55))], -.014)
    marine.ladder(m, (.8, -25.68, -.8), (.8, -25.68, .6), .45, hooks=.4)
    resort.towel_rolls(m, -1.6, -23.9, .56, 0, 8, .5, ("white", "navy")), things.shoes(m, 1.5, -24.9, .57, 5)
    things.scooter(m, .45, -24.6, .57, 92, NAVY, "#e9e7e0", GOLD)


def after(m, h):
    """Seats round the stern and along the glass, the middle left free to dance; two bays in tubs; lamps in a wooden ceiling."""
    for a, b in (((2.3, -21.6), (.05, -21.6)), ((-.05, -21.6), (-2.3, -21.6))):
        form.settee(m, a, b, DECK, .75, PAD, back=.36, pillows=((.35, NAVY), (1.9, "#8f2f2c")))
    for s in (-1, 1):
        form.settee(m, *(((-3.05, -14.9), (-3.05, -13.9)) if s < 0 else ((3.05, -13.9), (3.05, -14.9))), DECK, .6, PAD, back=.36)
        with m.at(s * 3.3, -13.1, DECK):
            gardens.potted(m, "areca", "glazed", .5, tint=NAVY)
        with m.at(s * 1.2, -20.8, DECK):
            marine.pod(m, "gelcoat", [(0, .28, .28, 0, 2), (.05, .07, .07, 0, 2), (.42, .07, .07, 0, 2), (.46, .2, .2, 0, 2)], 14, tint=WHITE)
            marine.slab(m, "marble", rounded(1.1, .66, .3, 5), .5, .035, .01)
    own.glasses(m, [(1.0, -20.8), (1.35, -20.7), (-1.1, -20.9), (-1.4, -20.7)], DECK + .5)
    resort.wine_cooler(m, 1.2, -20.95, DECK + .5, glasses=0)
    own.fountain(m, 2.15, -13.15, DECK)
    form.soffit(m, -2.5, -19.3, 2.5, -12.9, TWO - .194, [(x, y, y == -15.8) for x in (-1.5, 1.5) for y in (-18.4, -15.8, -13.5)], 12)
    for s in (-1, 1):                                            # columns where the upper deck hangs out farthest
        marine.pipe(m, [(s * 2.72, -19.3, DECK - .05), (s * 2.72, -19.3, TWO - .15)], .055, tint="silver")
        form.steps(m, (s * 3.42, -19.1, DECK), (s * 3.42, -15.3, TWO), .92, rise=.21, closed=False)
        form.banister(m, (s * 3.42, -18.9, DECK + .15), (s * 3.42, -15.4, TWO), -s * .5), form.banister(m, (s * 3.42, -18.9, DECK + .15), (s * 3.42, -15.4, TWO), s * .5)


def house(m):
    saloon(m), doors(m)
    form.streaks(m, HOUSE, [(y, 3.02, .2, .4) for y in (-7.0, -2.2, 3.1)], .18)
    for s in (-1, 1):
        form.handrail(m, [(s * (HOUSE.half(y, 2.98) + .08), y, 2.98) for y in np.linspace(-12.2, 5., 9)], .018, 1.9, off=(-s * .08, 0, 0))


def saloon(m):
    """The main saloon: glass from knee to ceiling between white ribs, a different room behind each; the owner's own windows look over the pool."""
    HOUSE.draw(m)
    z0, z1 = 3.05, 4.8
    lean = lambda y: y - .32
    for (a, b), room in zip(((-12.2, -7.2), (-6.9, -2.4), (-2.1, 3.0)), ("living", "dining", "club")):
        cuts = np.linspace(a, b, 3)
        with form.lamps_on(m, .8):
            form.glaze(m, HOUSE, [[(u + .05, z0), (v - .05, z0), (lean(v) - .05, z1), (lean(u) + .05, z1)] for u, v in zip(cuts, cuts[1:])], room=room, tone=.72, corner=.06, wide=.03)
    wide = lambda a, b: [(a, 3.6), (b, 3.6), (b * .93, 4.74), (a * .93, 4.74)]
    form.glaze(m, HOUSE, [wide(a, a + 1.8) for a in (-4.75, -2.85, -.95)] + [wide(a, a + 1.8) for a in (1., 2.95)], front=True, room="suite", tone=.6, corner=.08, wide=.035, proud=.016, cut=.35)


def doors(m):
    """Glass doors over the width of the house, two of them on rails, with handles of gilt."""
    with form.lamps_on(m, .8), m.along((-3.75, AFT), (3.75, AFT), DECK):
        for k, (a, b) in enumerate(((.55, 1.95), (1.95, 3.75), (3.75, 5.55), (5.55, 6.95))):
            form.window(m, a + .052 * (k == 2), .05, b, 2.14, "living", (k / 4, (k + 1) / 4), .8, "#c9ccca", -.05 - .05 * (k in (1, 2)), .05)
        box(m, "gelcoat", (.35, -.16, 2.17), (7.15, 0, 2.36), .03, hide="f", tint=NAVY)
        for x in (3.68, 3.82):
            box(m, "brass", (x - .015, -.16, .7), (x + .015, -.13, 1.7), .005, tint=GOLD)


def foredeck(m, h):
    """The pool, raised so that it can be a pool at all, beds beside it, the tender under her sheet with the crane that lifts her, the anchor gear."""
    z = h.deck(13.4)
    with m.at(0, 13.45, h.deck(15.1) - .03):
        pools.raised_pool(m, rounded(2.7, 3.3, .7, 5), .3, rim=.28, coping="marble", tint="#eee9df", band=NAVY, wall="gelcoat", paint=WHITE, plain=True)
    for s in (-1, 1):
        box(m, "teak", (s * .5 - .45, 11.0, z - .05), (s * .5 + .45, 11.5, z + .2), .02, hide="b")
        own.lounger(m, s * 2.38, 11.9, h.deck(11.9, 2.4) + .01, 180 - s * 8, PAD, NAVY if s > 0 else None)
    things.towel(m, 2.1, 14.6, h.deck(14.6, 2.1) + .01, 8, "white", "navy", .6, 1.3)
    things.rib(m, 0, 18.3, h.deck(18.2) + .12, 0, 3.3, cover=NAVY)
    for v in (17.3, 19.1):
        box(m, "gelcoat", (-.5, v - .06, h.deck(v) - .05), (.5, v + .06, h.deck(v) + .25), .02, hide="b", tint=WHITE)
    own.crane(m, 1.55, 16.5, h.deck(16.5, 1.6), 100)
    things.bow_gear(m, h, 21.4)
    tip, top = h.net[-1, -1, 1], h.net[-1, -1, 2]                # the rail's two ends meet under a plate at the stem
    marine.slab(m, "gloss", [(.05, tip + .1), (-.05, tip + .1), (-.3, tip - .55), (.3, tip - .55)], top + .072, .03, .008, tint=form.WOOD)
    marine.hatch(m, -1.3, 16.4, h.deck(16.4, 1.3), .7, .7, glass=True)


def gear(m, h):
    """Rails, cleats with their ropes, fenders, her ensign astern and a pennant at the bow."""
    way = hulls.loop(h, -.04, .15)
    stem = int(np.argmax(way[:, 1]))
    marine.railing(m, way[:2 * stem + 1], .78, 2, 1.7, .018, out=.04)
    things.moor(m, h, (-20.6, -11.5, 2.2, 14.6))
    hulls_more.fenders(m, h, (-17.2, -11.4, -.9, 8.6), "sausage", 1.1, .2, tint=NAVY)
    cloth.flag(m, 0, -23.12, 3.02, "sun", 1.0, 2.3)
    marine.whip(m, 0, 23.2, h.rail(23)[1], 1.6, 0)
