"""No Refunds: the sporty yacht that is let by the day. Her hull, platform, cockpit and saloon; the upper deck is in yachts_fast_top.py.

The people on her stand at z = 2.3: (.8, -9.5), (-1, -8.5), (.2, -7) and, in the fire, at x = -.8 and .8 from y = -9.5 to -6.5. That floor stays clear.
"""
import numpy as np

from parts import barroom, cloth, hulls, hulls_more, marine, marine_more, resort, wear
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe

from . import yachts_fast_top as top
from . import yachts_form as form
from . import yachts_things as things

DECK, FLY, AFT = 2.3, 4.55, -6.0
BLACK, PAD, RED, WHITE = "#25282b", "#b9532a", "#c8392b", form.WHITE
HOUSE = form.Shell([(2.2, 2.3, 2.16, AFT, 7.0, 4.6), (2.95, 2.28, 2.12, AFT, 6.1, 4.3), (3.75, 2.2, 2.02, AFT, 4.3, 3.6), (4.42, 2.1, 1.9, AFT, 2.7, 2.9)])


def yacht(m):
    h = form.launch(m, "yacht", 25.5, 6.2, .75, WHITE, "#2a2d33", RED, age=.35, free=2.56, up=.5, draught=1.8, low=.08, rake=4., wall=(.27, .36), camber=.03, cols=54, flare=1.,
                    dead=(16, 48), rub=(.05, .07, .09), cap=(.22, .05), boot=(.14, .24, .25))
    sides(m, h), platform(m, h), cockpit(m)
    saloon(m), foredeck(m, h)
    top.upper(m)
    gear(m, h)


def sides(m, h):
    """A knuckle and a spray rail, long black windows, portholes forward, her name, what has run down her."""
    form.line(m, h, .62, .05, .09, WHITE), form.spray(m, h, .36)
    form.pinstripe(m, h, .2, .05, BLACK)
    blade = lambda a, b: [(a, 1.05), (b - .5, 1.05), (b, 1.58), (a + .5, 1.58)]
    for a, room in ((-4.6, "suite"), (-2.2, "suite"), (.2, "blind")):
        form.glaze(m, h, [blade(a, a + 2.3)], corner=.07, room=room, tone=.36)
    for y in (4.2, 5.6, 7.):
        form.glaze(m, h, [[(y - .28, 1.42), (y + .18, 1.42), (y + .3, 1.72), (y - .16, 1.72)]], corner=.08, room="sheer", tone=.42)
    form.streaks(m, h, [(-4.2, 1.02, .2, .7), (-.1, 1.02, .16, .8), (4.1, 1.38, .14, .7), (-9., 2.0, .25, 1.), (7., 1.7, .2, .9)])
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            letters.flat(s, "paint", [(BLACK, letters.moved(letters.lay("NO REFUNDS", "motel", .34), way * -7.4, 1.14))], -.006)
            for k, (y, wide) in enumerate(((8.5, .5), (9.3, .34), (9.9, .2), (10.35, .1))):   # speed, in paint
                q = [(way * (y + lean * .9), -.0035, z) for lean, z in ((0, .9 + .06 * k), (1.35, 2.5))]
                s.quads("gelcoat", [[q[0], (q[0][0] + way * wide, -.0035, q[0][2]), (q[1][0] + way * wide, -.0035, 2.5), q[1]][::way]], tint=PAD)
            letters.flat(s, "paint", [(PAD, letters.moved(letters.lay("BY THE DAY  BY THE HOUR  CASH", "plain", .13, space=.12), way * -7.4, .8))], -.006)
            for k in range(7):                                   # the engine room breathes through slots behind her name
                box(s, "smoked", (way * (-10.3 - .17 * k) - .05, -.008, 1.2), (way * (-10.3 - .17 * k) + .05, .0, 1.62 - .035 * k), 0, hide="f", tint=form.GLASS)
            used(s, way)
        for y in (-9.0, -8.7):                                   # her exhausts, just clear of the water
            with h.on(m, y, .58, left), m.at(tip=90):
                lathe(m, "chrome", [(.1, -.02), (.1, .05), (.08, .055), (.075, .0), (0, .0)], seg=12, tint="silver")


def used(s, way):
    """Forty hirings a month: soot over the exhausts, black scuffs where she is put alongside by people who never did it before."""
    wear.stain(s, "soot", way * -9.2, 1.3, 2.2, .8, .6)
    for y, z, w, v, much in ((-11., 2.05, .9, .3, .7), (-6.4, .95, 1.3, .25, .6), (3.2, 1.15, 1.1, .3, .7), (8.3, .85, 1.2, .25, .6)):
        wear.stain(s, "soot", way * y, z, w, v, much)


def platform(m, h):
    """The bathing platform, a stair up either side of it, the garage door between them with her name, and a scooter."""
    form.deck(m, rounded(5.3, 2.75, .35, 4, 0, -13.1), .46, .2, teak=.1)
    box(m, "gelcoat", (-2.2, -13.9, .05), (2.2, -12.0, .28), .05, hide="t", tint=WHITE)
    for s in (-1, 1):
        form.steps(m, (s * 2.0, -13.75, .46), (s * 2.0, -12.02, 2.6), .8)
        marine.pipe(m, [(s * 1.56, -13.7, .5), (s * 1.56, -13.6, 1.45), (s * 1.56, -12.2, 3.2), (s * 1.56, -11.9, 3.2), (s * 1.56, -11.85, 2.6)], .02)
        marine.cleat(m, s * 2.3, -14.2, .46, .26, 0)
    form.quarters(m, h, [(-14.05, .3), (-13.95, .62), (-13.55, 1.05), (-12.7, 2.15), (-12.15, 2.62)], 2.435, WHITE)
    form.stern_lamp(m, h, 2.34)
    with h.sheet(m, stern=True) as s:
        for a, b, c, d in ((-1.42, .72, 1.42, .74), (-1.42, 2.28, 1.42, 2.3), (-1.42, .72, -1.4, 2.3), (1.4, .72, 1.42, 2.3)):
            s.quads("rubber", [[(a, -.004, b), (c, -.004, b), (c, -.004, d), (a, -.004, d)]], tint="#3a3d40")
        letters.flat(s, "paint", [(BLACK, letters.moved(letters.lay("NO REFUNDS", "motel", .25), 0, 1.72)), (RED, letters.moved(letters.lay("CAYO HUESO", "plain", .16, space=.2), 0, 1.42))], -.008)
    things.scooter(m, .1, -13.2, .47, 90)
    m.quads("led", [[(s * 1.3 - .5, -14.478, .34), (s * 1.3 + .5, -14.478, .34), (s * 1.3 + .5, -14.478, .37), (s * 1.3 - .5, -14.478, .37)] for s in (-1, 1)], tint="#37b7ff")
    marine.ladder(m, (.9, -14.46, -.75), (.9, -14.46, .5), .4, hooks=.35)
    things.shoes(m, -1.2, -14.05, .47)


def cockpit(m):
    """A sofa along the stern, its table with last night's bottles, a bar against the port side, the stair to the upper deck to starboard."""
    form.settee(m, (1.5, -10.6), (-1.5, -10.6), DECK, .7, PAD, back=.4, pillows=((.3, "white"), (1.15, BLACK), (2.6, "white")))
    with m.at(-.15, -10.2, DECK):
        marine.pod(m, "gelcoat", [(0, .24, .2, 0, 4), (.04, .1, .1, 0, 3), (.5, .1, .1, 0, 3), (.55, .3, .2, 0, 4)], 12, tint=WHITE)
        marine.slab(m, "gloss", rounded(1.35, .6, .1, 3), .6, .04, .01, tint=form.WOOD)
        resort.wine_cooler(m, .35, .02, .6, glasses=2), barroom.drinks(m, [(-.1, .12), (-.45, -.1), (-.3, .14)], .6)
        things.cans(m, [(.02, -.18), (-.14, -.12), (.1, -.1), (-.5, .15)], .6)
    box(m, "gelcoat", (-2.58, -8.1, DECK), (-2.0, -6.3, DECK + .95), .04, hide="b", tint=WHITE)
    marine.slab(m, "travertine", rounded(.68, 1.9, .06, 2, -2.28, -7.2), DECK + .99, .04, .01, tint="#8f8a84")
    for v in (-7.95, -7.35, -6.75):
        box(m, "gloss", (-2.02, v, DECK + .1), (-1.985, v + .54, DECK + .86), .008, hide="l", tint=form.WOOD)
    barroom.cups(m, -2.3, -7.6, DECK + .99, 3, .2, PAD), resort.fruit_bowl(m, -2.3, -6.8, DECK + .99, "lime", 6, .14)
    resort.towel_rolls(m, -2.25, -7.1, DECK + .99, 90, 5, .4, ("white", PAD))
    form.steps(m, (1.86, -9.75, DECK), (1.86, -7.55, FLY), .68, closed=False)
    form.banister(m, (1.86, -9.6, DECK + .1), (1.86, -7.6, FLY - .05), -.38)
    form.soffit(m, -2.0, -9.3, 1.2, -6.2, FLY - .172, [(-1.5, -8.7, 0), (.7, -8.7, 1), (-1.5, -6.8, 1), (.7, -6.8, 0)])


def saloon(m):
    """One sweep of dark glass from the cockpit round her front; glass doors aft, one of them slid open a hand."""
    HOUSE.draw(m)
    z0, z1 = 2.98, 4.1
    edges = [(-5.75, -5.55), (-3.3, -2.95), (-.85, -.5), (1.95, 1.15)]
    with form.lamps_on(m, .8):
        form.glaze(m, HOUSE, [[(a0 + .04, z0), (b0 - .04, z0 + .03), (b1 - .04, z1), (a1 + .04, z1)] for (a0, a1), (b0, b1) in zip(edges, edges[1:])], room="living", tone=.5)
    form.glaze(m, HOUSE, [[(-1.1, 3.06), (1.1, 3.06), (.98, z1), (-.98, z1)]] + [[(s * 1.2, 3.06), (s * 3.75, 3.06), (s * 3.15, z1), (s * 1.08, z1)][::s] for s in (-1, 1)], front=True, proud=.014, cut=.3)
    form.streaks(m, HOUSE, [(-3.25, 2.95, .14, .5), (1.6, 3.0, .16, .5), (-5.5, 2.95, .1, .45)], .35)
    with form.lamps_on(m, .8), m.along((-2.28, AFT), (2.28, AFT), DECK):
        form.window(m, .5, .06, 1.95, 1.9, part=(.0, .45), y=-.03), form.window(m, 1.95, .06, 3.4, 1.9, part=(.45, .9), y=-.07)
        box(m, "gelcoat", (.3, -.12, 1.93), (3.6, 0, 2.08), .02, hide="f", tint=BLACK)
        box(m, "chrome", (2.02, -.13, .8), (2.05, -.1, 1.3), .005, tint="silver")
    for s in (-1, 1):
        form.handrail(m, [(s * (HOUSE.half(y, 2.85) + .07), y, 2.85) for y in np.linspace(-5.4, 1.5, 6)], .014, off=(-s * .07, 0, 0))
    _wipers(m)


def _wipers(m):
    """A wiper parked on each front window."""
    for a in (-1.9, 0., 1.9):
        p, n = HOUSE.press(np.array([a, a + .55]), np.array([3.1, 3.72]), np.array([.03, .035]), stern=True)
        marine.pipe(m, [p[0], p[1]], .01, tint=BLACK)
        q, _ = HOUSE.press(np.array([a + .25, a + .85]), np.array([3.72, 3.7]), np.array([.028, .028]), stern=True)
        marine.pipe(m, [q[0], q[1]], .008, tint=BLACK)


def foredeck(m, h):
    """A sunken lounge before the windscreen, the great pad, the hatch and the anchor gear, and a duck the size of a car that nobody has let the air out of."""
    trunk = form.Shell([(2.6, 1.9, 1.42, 4.0, 9.6, 3.0), (3.0, 1.87, 1.38, 4.0, 9.5, 2.9), (3.34, 1.8, 1.3, 4.0, 9.3, 2.8)], 5)
    trunk.draw(m, aft=False)
    marine.slab(m, "gelcoat", trunk.rim(3.34), 3.36, .03, .012, .02, under=False, tint=WHITE)
    for y in (5.2, 6.6, 7.95):                                   # slits that light the cabins under the pad
        form.glaze(m, trunk, [[(y - .5, 2.96), (y + .42, 2.96), (y + .34, 3.16), (y - .42, 3.16)]], corner=.05, wide=.018)
    edge = form.grow(trunk.rim(3.34), -.14)
    edge = edge[(edge[:, 1] > 6.4)]
    marine_more.pad(m, edge, 3.49, .13, PAD, .62, "#8f3d1c")
    for s in (-1, 1):
        box(m, "canvas", (s * .78 - .6, 6.5, 3.48), (s * .78 + .6, 6.85, 3.62), .05, hide="b", tint=PAD)
    things.towel(m, .75, 7.7, 3.5, 6, "white", "aqua"), resort.beach_bag(m, -.9, 8.2, 3.49, 30)
    things.cans(m, [(-1.5, 8.1), (-1.44, 8.24), (-1.5, 8.4), (-1.36, 8.45)], h.deck(8.3, 1.4) + .01)
    resort.wine_cooler(m, 1.55, 7.6, h.deck(7.6, 1.55), glasses=0)
    barroom.speaker(m, -.1, 6.2, 3.37, 180, .6, .3, .25)
    things.bow_gear(m, h, 11.5)
    with m.at(0, 10.35, h.deck(10.4) + .02):
        things.duck(m, 0, 0, .0, 8, 1.55)
    marine.line(m, (.3, 11.2, h.deck(11.2) + .3), (.8, 11.9, h.deck(11.9) + .1), .01, .05)


def gear(m, h):
    """Rails, cleats, fenders, her flag, lights along the waterline."""
    way = hulls.loop(h, -.04, .12)
    start, n = int(np.argmax(way[:, 1] > -5.)), len(hulls.loop(h))
    stem = int(np.argmax(way[:, 1]))
    path = way[start:2 * stem - start + 1]
    marine.railing(m, path, .8, 1, 1.35, .015, out=.06)
    things.moor(m, h, (-10.9, -5.4, 3.5))
    hulls_more.fenders(m, h, (-9.8, -5.15, 3.3), "sausage", .8, .15, tint="white")
    marine_more.davit(m, -2.24, -8.9, FLY, 1.5, 1.25, .05, BLACK, 210, .7)
    cloth.flag(m, -.7, -9.62, FLY + .5, "skull", .7, 1.9)
