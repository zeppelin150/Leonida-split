"""What stands in and about the cruise hall: desks with queues drawn up for two thousand people and nobody in them, two lanes of security, seats, a garden under the
middle shell, offices; outside the taxi rank, trolleys, beds of flowers, and on the sea side the ramp to a gangway that somebody has chained off.
"""
import math

import numpy as np

from parts import cars, furniture, household, lamps, planting, plants_more, props, shopfront, signs, signs_more, smart, steel, street, wear, wheels
from shop.letters import flat, lay, moved
from shop.outline import clip
from shop.solids import beam, box, lathe, panel, rod, tube

from .sol_trade_goods import kit

WHITE, CORAL, SEA, STEEL, DARK, SUN = "#f4f1ea", "#e0573f", "#1f7f8a", "#c9ccca", "#2b3236", "#e8b53a"


def everything(m, z):
    with m.at(0, 0, z):
        _inlay(m), _desks(m), _queue(m), _security(m), _seats(m), _garden(m), _offices(m), _overhead(m), _mural(m), _lost(m)
        _rank(m), _trolleys(m), _beds(m), _sea_side(m), _odds(m)


def _word(m, text, x, z, w, h, y=0., tint=WHITE, font="heavy"):
    """A line of letters cut out of film and stuck on."""
    flat(m, "paint", [(tint, moved(lay(text, font, h, (w, h)), x, z))], y - .003)


# inside -------------------------------------------------------------------------------------------------------

def _inlay(m):
    """Two strips let into the floor, sea green for those who leave and coral for those who arrive: whoever follows his own never has to ask."""
    for tint, k, line in (("#3f9c9b", 0, [(-12.9, 7.1), (-12.9, 4.2), (-4.3, 4.2), (-4.3, -5.4), (-11.8, -5.4), (-11.8, -8.5)]), ("#dd7a62", 1, [(12.9, -8.5), (12.9, -5.2), (4.2, -5.2), (4.2, 4.6), (11.9, 4.6), (11.9, 7.1)])):
        for (x0, y0), (x1, y1) in zip(line, line[1:]):
            a, b, c, d = min(x0, x1) - .15, max(x0, x1) + .15, min(y0, y1) - .15, max(y0, y1) + .15
            up = .003 + .0015 * (x0 == x1)
            n = max(2, round(max(b - a, d - c) / 1.5))
            x, y = (np.linspace(a, b, n), (c, d)) if b - a > d - c else ((a, b), np.linspace(c, d, n))
            m.grid("gloss", np.array([[(u, v, up) for u in x] for v in y]), tint=tint, vary=.03)


def _desk(m):
    """One place to check in, its front to +y: a white counter with a coral foot, a screen with its back to you, a scale for bags beside it."""
    box(m, "smooth", (-1.1, -.35, .1), (.55, .35, 1.06), bevel=.01, tint=WHITE)
    box(m, "smooth", (-1.06, -.31, 0), (.51, .31, .1), bevel=0, hide="tb", tint=DARK), box(m, "gloss", (-1.08, .35, .5), (.53, .362, .66), bevel=0, hide="k", tint=CORAL)
    box(m, "gloss", (-1.15, -.4, 1.06), (.6, .42, 1.1), bevel=.01, tint=SEA)
    box(m, "plastic", (-.62, -.1, 1.28), (-.12, -.06, 1.6), bevel=.008, tint=DARK), box(m, "plastic", (-.42, -.1, 1.1), (-.32, -.06, 1.28), bevel=0, tint=DARK)
    m.quads("led", [[(-.59, -.103, 1.31), (-.15, -.103, 1.31), (-.15, -.103, 1.57), (-.59, -.103, 1.57)]], tint="#9fd6ff")
    box(m, "steel", (.66, -.5, 0), (1.24, .5, .28), bevel=.01, tint=STEEL), box(m, "rubber", (.69, -.47, .28), (1.21, .47, .3), bevel=0, hide="b", tint=DARK)
    box(m, "plastic", (.66, .38, .28), (.72, .44, 1.0), bevel=0, tint=DARK), box(m, "led", (.62, .44, 1.), (.8, .46, 1.1), bevel=0, tint="#ff6a4a")


def _desks(m):
    """Six of them in a row under one long box with their numbers; only number three was ever busy."""
    xs = [-17.2 + 2.6 * k for k in range(6)]
    m.place(kit(m, _desk), [(x, -3.4, 0) for x in xs])
    for k in (1, 2, 5):
        props.prop(m, "stool_steel", xs[k] - .4, -4.3, 0, turn=180 + m.rnd(-40, 40), light=True)
    a, b = xs[0] - 1.3, xs[-1] + 1.4
    box(m, "smooth", (a, -3.75, 2.62), (b, -3.35, 3.22), bevel=.02, cut=3, tint=WHITE), box(m, "gloss", (a + .03, -3.35, 2.65), (b - .03, -3.33, 2.73), bevel=0, hide="k", cut=3, tint=CORAL)
    for x in np.linspace(a + .1, b - .1, 4):
        box(m, "gloss", (x - .05, -3.62, 0), (x + .05, -3.5, 2.62), bevel=0, hide="tb", tint=WHITE)
    with m.at(0, -3.35, 0, turn=180):
        for k, x in enumerate(xs):
            with m.at(-x + .3, 0, 2.96):
                box(m, "gloss", (-.2, -.012, -.2), (.2, 0, .2), bevel=0, hide="f", tint=SEA if k != 2 else CORAL), _word(m, str(k + 1), 0, 0, .3, .28, -.012)
        _word(m, "FACTURACIÓN", 8.6 - 2.6, 2.95, 1.55, .2, 0, SEA), _word(m, "CHECK-IN", 8.6 + 2.6, 2.95, 1.55, .2, 0, SEA), _word(m, "¡ BUEN VIAJE !", 8.6 + 5.2, 2.95, 1.55, .2, 0, CORAL)


def _queue(m):
    """Belts from post to post that send one person forty metres back and forth."""
    def post(m):
        lathe(m, "steel", [(.17, 0), (.17, .02), (.03, .05), (.03, .96), (.04, .97), (.04, 1.03), (0, 1.03)], seg=8, tint=DARK)
    rows, xs, spots, belts = np.array([-1.5, -.2, 1.1, 2.4]), np.linspace(-16.5, -5.5, 7), [], []
    for j, y in enumerate(rows):
        row = [x for k, x in enumerate(xs) if k != (0 if j % 2 else 6)]
        spots += [(x, y, 0, 0, 1.) for x in row]
        belts += [((a, y), (b, y)) for a, b in zip(row, row[1:])]
    m.place(kit(m, post), spots)
    for (x0, y0), (x1, y1) in belts:
        s = np.linspace(0, 1, 5)
        mid = np.stack([x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, .97 - .05 * 4 * s * (1 - s)], -1)
        m.both("canvas", np.array([mid - (0, 0, .03), mid + (0, 0, .03)]), thick=.003, tint=CORAL)


def _security(m):
    """A glass screen across the hall and two ways through it: an arch for people, a belt through a box with rubber flaps for what they carry."""
    with m.at(0, -2., 0, turn=180):
        for a, b in ((-18.5, -14.9), (-8.5, -3.6)):
            with m.at(a, 0, 0):
                smart.glassfront(m, b - a, 2.5, transom=2.4, metal="gloss", tint=WHITE, glass="#a9d3cf")
    for x in (6.9 + 2.9, 6.9 + 6.1):
        with m.at(x, -2., 0):
            _belt(m), _arch(m, -1.55)
    for x, y, t in ((9.0, -3.6, 160), (12.2, -.2, 20)):
        props.prop(m, "stool_steel", x, y, 0, turn=t, light=True)
    with m.at(11.4, -2.3, 0):
        box(m, "gloss", (-3.2, -.1, 2.62), (3.2, .1, 3.1), bevel=.01, cut=3, tint=SEA)
        for x in (-3.1, 3.1):
            box(m, "gloss", (x - .05, -.05, 0), (x + .05, .05, 2.62), bevel=0, hide="tb", tint=WHITE)
        with m.at(0, .1, 0, turn=180):
            _word(m, "CONTROL · SECURITY", 0, 2.86, 4.6, .24)
        with m.at(0, -.1, 0):
            _word(m, "BIENVENIDOS", 0, 2.86, 4.6, .24)


def _belt(m):
    for y0, y1 in ((-2.4, -.85), (.85, 2.4)):
        box(m, "steel", (-.42, y0, .62), (.42, y1, .74), bevel=.01, tint=STEEL)
        for y in np.linspace(y0 + .1, y1 - .1, 9):
            rod(m, "steel", (-.36, y, .75), (.36, y, .75), .03, 6, tint="#9aa0a0")
        for x in (-.36, .36):
            for y in (y0 + .1, y1 - .1):
                box(m, "steel", (x - .03, y - .03, 0), (x + .03, y + .03, .62), bevel=0, hide="tb", tint=STEEL)
    box(m, "smooth", (-.55, -.85, .1), (.55, .85, 1.5), bevel=.03, hide="b", tint="#dfe3e2"), box(m, "gloss", (-.56, -.6, 1.16), (.56, .6, 1.24), bevel=0, tint=SEA)
    for s in (-1, 1):
        with m.at(0, s * .852, 0, turn=0 if s < 0 else 180):
            panel(m, "dark", [(-.4, .72), (.4, .72), (.4, 1.22), (-.4, 1.22)], y=-.002, tint="#15181a")
            for k in range(6):
                box(m, "rubber", (-.39 + .13 * k, -.016 - .004 * (k % 2), .78), (-.27 + .13 * k, -.01, 1.22), bevel=0, hide="f", tint="#30363a")
    for y, tint in ((1.9, "#8d949a"), (1.3, "#8d949a"), (-1.7, "#8d949a")):
        box(m, "plastic", (-.24, y - .18, .78), (.24, y + .18, .88), bevel=.02, tint=tint)
    box(m, "canvas", (-.15, 1.78, .88), (.16, 2.02, 1.06), bevel=.05, tint=SUN)


def _arch(m, x):
    for s in (-1, 1):
        box(m, "smooth", (x + s * .5 - .07, -.3, 0), (x + s * .5 + .07, .3, 2.1), bevel=.02, hide="b", tint="#dfe3e2")
        box(m, "gloss", (x + s * .5 - .045, .3, .2), (x + s * .5 + .045, .306, 1.9), bevel=0, hide="k", tint=SEA)
    box(m, "smooth", (x - .57, -.3, 2.1), (x + .57, .3, 2.34), bevel=.02, tint="#dfe3e2"), box(m, "led", (x - .2, .3, 2.17), (x + .2, .306, 2.26), bevel=0, hide="k", tint="#5cf08a")
    box(m, "rubber", (x - .43, -.9, 0), (x + .43, .9, .012), bevel=0, hide="b", tint=DARK)


def _seat_row(m, tint=SEA):
    """Five shells on one beam, front to +y."""
    beam(m, "steel", (-1.4, 0, .36), (1.4, 0, .36), .06, .06, bevel=0, tint=STEEL)
    for x in (-1., 1.):
        beam(m, "steel", (x, 0, .05), (x, 0, .36), .06, .06, bevel=0, tint=STEEL), beam(m, "steel", (x, -.3, .03), (x, .3, .03), .06, .06, bevel=0, tint=STEEL)
    for k in range(5):
        x = -1.12 + .56 * k
        line = [(.27, .4), (.2, .44), (-.16, .41), (-.24, .5), (-.36, .88)]
        m.both("plastic", np.array([[(x - .25, y, z), (x + .25, y, z)] for y, z in line][::-1])[:, ::-1], thick=.006, tint=tint)
        for s in (-.25, .25):
            tube(m, "plastic", [(x + s, y, z) for y, z in line], .013, 4, end="none", tint=tint)


def _seats(m):
    """Seats in two blocks before the town's window, a cool box somebody forgot, machines with cold drinks along the wall."""
    teal, warm = kit(m, _seat_row), kit(m, _seat_row, CORAL)
    m.place(teal, [(x, y, 0, t) for x in (22.3, 26.2) for y, t in ((4.9, 180), (3.9, 0), (1.5, 180), (.5, 0))] + [(-7.5, 5.8, 0, 180)])
    m.place(warm, [(x, y, 0, t) for x in (22.3, 26.2) for y, t in ((-1.9, 180),)])
    household.coolbox(m, 23.9, 2.7, 0, turn=20, tint="royal"), furniture.cool_box(m, 24.5, -3., 0, tint=CORAL)
    for k, y in enumerate((-5.9, -4.8, -3.7)):
        with m.at(30.38, y, 0, turn=90):
            _machine(m, ("vending", "vending", "ice_chest")[k], (CORAL, "#2f6fae", WHITE)[k])


def _machine(m, piece, tint):
    """A cooler for drinks, its back to the wall at y = 0 and its lit front to +y."""
    box(m, "gloss", (-.5, 0, .04), (.5, .72, 1.86), bevel=.02, hide="bk", tint=tint)
    with m.at(0, .724, 0, turn=180):
        signs_more.notice(m, piece, 0, 1.0, .72)
        m.quads("led", [[(-.44, -.004, 1.62), (.44, -.004, 1.62), (.44, -.004, 1.8), (-.44, -.004, 1.8)]], tint="#cfeeff"), _word(m, "FRÍO FRÍO", 0, 1.71, .7, .1, -.006, CORAL)


def _garden(m):
    """Under the crown's light a round bed with a palm that has outgrown every plan, and a bench all round it."""
    with m.at(0, -3.9, 0):
        ring = [(1.5 * math.cos(a), 1.5 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]]
        lathe(m, "smooth", [(1.72, .0), (1.72, .1), (1.66, .12), (1.66, .42), (2.1, .44), (2.1, .5), (1.5, .5), (1.5, .4)], seg=32, limit=30, tint=WHITE)
        lathe(m, "gloss", [(2.105, .445), (2.105, .495)], seg=32, limit=30, tint=CORAL)
        with m.at(0, 0, .4):
            planting.thicket(m, ring, "shade", high=.8, dense=.7, plain=True)
            plants_more.royal(m, 5.2, 11, 2., .15, x=.1, y=0, plain=False)


def _mural(m):
    """The whole east wall, painted by a school in the year the hall opened: a sun going down behind three sails, and a sea in six paints."""
    with m.along((30.37, 7.2), (30.37, -8.6)):
        long, top = 15.8, 4.7
        wave = lambda z, h, n, shift: [(0, .9), (long, .9), *[(x, z + h * math.sin(n * x + shift)) for x in np.linspace(long, 0, 33)]]
        disc = lambda x, z, r: [(x + r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 41)[:-1]]
        shape = lambda *p: [[np.array(q, float) for q in p]]
        layers = [("#f3c98b", shape([(0, .9), (long, .9), (long, top), (0, top)])), ("#f0a868", shape(wave(2.9, .1, .5, 1))), ("#f8e0a6", shape(disc(6.2, 2.7, 1.75))), (CORAL, shape(disc(6.2, 2.7, 1.45)))]
        for x, z, k in ((10.4, 2.2, 1.), (12.6, 2.3, .62), (2.2, 2.3, .55)):
            layers += [(WHITE, shape([(x + .08 * k, z + .1), (x + 1.25 * k, z + .1), (x + .7 * k, z + 1.1 * k), (x + .08 * k, z + 2.3 * k)])), ("#f2b53f", shape([(x - .85 * k, z + .1), (x - .05 * k, z + .1), (x - .05 * k, z + 2. * k)])),
                       ("#8a2f3c", shape([(x - .9 * k, z), (x - .6 * k, z - .3 * k), (x + .9 * k, z - .3 * k), (x + 1.3 * k, z)]))]
        for k, tint in enumerate(("#3fa7a0", "#8fd0c0", "#2b8f98", "#1f7f8a", "#f4f1ea", "#17606f", "#124a5a")):
            layers.append((tint, shape(wave(2.25 - .2 * k - .06 * (k == 5), .07 + .012 * k, 1.2 + .25 * k, k * 1.9))))
        flat(m, "wallpaint", layers, -.004, [[(x, .9), (x, top)] for x in np.arange(1.5, long, 1.5)], vary=.02)
        box(m, "gloss", (0, -.02, .78), (long, 0, .9), bevel=0, hide="f", cut=3, tint=CORAL)
        _word(m, "ESCUELA PRIMARIA CAPITANA · 1994", long - 2.2, 1.02, 3.4, .11, -.03)


def _offices(m):
    """A flat box under the last shell but for the roof: customs, money, the lost suitcases."""
    west, side, back, front, high = -30.38, -20., -8.6, 2.5, 3.3
    with m.along((side, front), (west, front)):
        long, fronts = side - west, ((2.6, "ADUANA", "office", "CUSTOMS"), (7.7, "CAMBIO", "office", "MONEY · LOST & FOUND"))
        panel(m, "smooth", [(0, 0), (long, 0), (long, high), (0, high)], [(c - 2.2, 0, c + 2.2, 2.55) for c, *_ in fronts], tint=WHITE)
        for c, word, room, low in fronts:
            with m.at(c, 0, 0):
                shopfront.front(m, 4.4, 2.55, .5, room=room, metal=True, trim="silver", tint=WHITE, cards=(), lights=False)
            _word(m, word, c, 2.96, 2., .3, 0, SEA), _word(m, low, c, 2.68, 2., .1, 0, DARK, "block")
        box(m, "gloss", (0, -.03, high - .1), (long, 0, high), bevel=0, hide="f", cut=3, tint=CORAL)
    with m.along((side, back), (side, front)):
        long = front - back
        panel(m, "smooth", [(0, 0), (long, 0), (long, high), (0, high)], tint=WHITE), box(m, "gloss", (0, -.03, high - .1), (long, 0, high), bevel=0, hide="f", cut=3, tint=CORAL)
        for x, piece in ((2., "map"), (4.2, "poster_regatta"), (5.3, "poster_music"), (6.4, "poster_marlin")):
            signs_more.notice(m, piece, x, 1.6, 1.3 if piece == "map" else .8, hold="frame")
        for x, word in ((8.2, "BAÑOS"), (9.9, "PRIVADO")):
            box(m, "gloss", (x - .5, -.03, 0), (x + .5, 0, 2.15), bevel=0, hide="f", tint=SEA), _word(m, word, x, 1.6, .6, .12, -.03)
            rod(m, "steel", (x + .36, -.07, .9), (x + .36, -.07, 1.2), .012, 6, tint=STEEL)
        signs_more.posted(m, 10.2, 2.7, .9, .5, 2)
    m.quads("smooth", [[(west, back, high), (side, back, high), (side, front, high), (west, front, high)]], tint="#dcd8cd")
    with m.along((west, back), (side, back)):
        panel(m, "smooth", [(0, 0), (side - west, 0), (side - west, high), (0, high)], tint=WHITE), _chart(m, side - west, high)
    props.pile(m, ["carton", "carton", "tote", "crate_plastic"], -24., -3.5, high + .01, 2.)


def _shape(*parts):
    return [[np.array(q, float) for q in parts]]


def _chart(m, long, high):
    """On the back of the offices, behind the glass where the ships tie up: the two islands as the pilots draw them, with the way in dotted and a rose of winds."""
    blob = lambda x, z, a, b, k: [(x + a * (1 + .16 * math.sin(3 * t + k) + .09 * math.sin(5 * t + 2 * k)) * math.cos(t), z + b * (1 + .14 * math.sin(2 * t + k)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 31)[:-1]]
    lands = ((3., 1.75, 1.5, .62, 1.), (7.1, 1.35, 1.1, .5, 2.6), (8.9, 2.3, .22, .14, 4.))
    rings = [(tint, _shape(*[blob(x, z, a + g, b + g, k) for x, z, a, b, k in lands])) for tint, g in (("#3f9fa4", .34), ("#7cc4bb", .2), ("#f0dfae", .07), ("#7fa45c", 0))]
    way = [(.5 + .32 * k, .62 + .3 * math.sin(.42 * k)) for k in range(13)]
    dots = _shape(*[[(x - .08, z - .02), (x + .08, z - .02), (x + .08, z + .02), (x - .08, z + .02)] for x, z in way])
    rose = _shape(*[[(9.5 + r * math.cos(t - .5 * math.pi / 2 * .5), .85 + r * math.sin(t - .5 * math.pi / 2 * .5)) for t, r in zip(np.linspace(0, 2 * math.pi, 17)[:-1], (.16, .52, .16, .16) * 4)]])
    flat(m, "wallpaint", [(SEA, _shape([(.3, .3), (long - .3, .3), (long - .3, high - .25), (.3, high - .25)])), *rings, (WHITE, dots), (SUN, rose)], -.004, [[(x, 0), (x, high)] for x in np.arange(1.5, long, 1.5)], vary=.02)
    _word(m, "ISLAS DEL SOL", 6.1, 2.42, 2.7, .27, -.006), _word(m, "CAPITANA", 3., 1.72, 1.3, .17, -.006), _word(m, "YOU ARE HERE", 4.9, .95, .9, .1, -.006, SUN, "block")


def painted_end(m, shape, holes):
    """The short wall by the baggage door: the same sea as on the mural inside and half a sun coming out of it, by the same school, two summers later."""
    long = shape[1][0]
    wave = lambda z, h, n, shift: [(.15, .12), (long - .15, .12), *[(x, z + h * math.sin(n * x + shift)) for x in np.linspace(long - .15, .15, 37)]]
    disc = lambda r: clip([(10.6 + r * math.cos(a), 1.5 + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 37)[:-1]], [(0, .2), (long, .2), (long, 3.6), (0, 3.6)])
    layers = [("#f8d99a", _shape(disc(2.05))), ("#f0a868", _shape(disc(1.75))), (CORAL, _shape(disc(1.45)))]
    layers += [(tint, _shape(wave(1.95 - .3 * k, .09 + .012 * k, .9 + .2 * k, 2.1 * k + 1))) for k, tint in enumerate(("#8fd0c0", "#3fa7a0", WHITE, "#2b8f98", "#1f7f8a", "#17606f"))]
    gone = [("-", _shape(*[[(a - .1, 0), (b + .1, 0), (b + .1, high + .1), (a - .1, high + .1)] for a, low, b, high in holes]))]
    flat(m, "wallpaint", layers + gone, -.004, [[(x, .1), (x, 3.7)] for x in np.arange(1.5, long, 1.5)], vary=.02, fade=lambda q: np.clip(.99 - .5 * np.exp(-(q[:, 1] / .5) ** 2), 0, 1))


def _lost(m):
    """Before the baggage door, seen from inside: its slats, and the suitcases of a ship that sailed without them in June."""
    with m.along((-30.36, 1.), (-30.36, 4.2)):
        box(m, "seam", (0, -.03, 0), (3.2, 0, 3.1), bevel=0, hide="f", tint="#b9bbb4"), box(m, "gloss", (-.1, -.08, 3.05), (3.3, 0, 3.28), bevel=0, hide="f", tint=STEEL)
    tints = ("#b23a4a", "#3a5f8a", "#2b3236", SUN, "#3f6b4f", "#7a4a8a", "#8a5a34")
    for k in range(13):
        w, h = m.rnd(.38, .52), m.rnd(.5, .74)
        with m.at(-28.9 + .62 * (k % 5), 4.1 + .42 * (k // 5), 0, turn=m.rnd(-14, 14), tip=m.rnd(-4, 0)):
            box(m, "canvas", (-w / 2, -.13, .05), (w / 2, .13, h), bevel=.035, tint=tints[k % 7]), box(m, "rubber", (-w / 2 + .05, -.1, 0), (w / 2 - .05, .1, .05), bevel=0, hide="tb", tint=DARK)
            box(m, "steel", (-.1, -.02, h), (.1, .02, h + (.3 if k % 3 == 0 else .04)), bevel=0, hide="b", tint=DARK)


def _overhead(m):
    """Signal flags from side to side, which spell nothing, and lamps on long rods from the ribs."""
    for (x0, y0, z0), (x1, y1, z1) in (((-18.6, 5.8, 4.7), (-6.2, 5.8, 4.8)), ((6.2, 5.8, 4.8), (18.6, 5.8, 4.7)), ((-6.2, 2., 4.8), (6.2, 2., 4.8)), ((18.6, 2., 4.7), (30.4, 2., 4.6))):
        signs_more.bunting(m, (x0, y0, z0), (x1, y1, z1), .7, size=.3, signals=True)
    for k, (x, y) in enumerate([(x, y) for x in (-24.8, -14.5, -10.3, -2.6, 2.6, 10.3, 14.5, 24.8) for y in (-2., 3.6)]):
        with m.at(x, y, 4.3):
            rod(m, "steel", (0, 0, .2), (0, 0, 3.), .012, 5, tint=STEEL)
            stuff, paint = lamps.glow(k % 4 == 1, "#fff1d0")
            lathe(m, "gloss", [(.34, 0), (.3, .12), (.06, .22), (.06, .3), (0, .3)], seg=14, limit=40, tint=WHITE), lathe(m, stuff, [(0, -.005), (.34, 0)], seg=14, tint=paint)


# before the doors ---------------------------------------------------------------------------------------------

def _rank(m):
    """Where the taxis wait: a shell like the big ones, on four posts, a bench under it, prices that everybody argues about, and the one taxi that is always there."""
    with m.at(25.6, 12.7, 0):
        u, v = np.linspace(-1, 1, 13), np.linspace(-1, 1, 5)
        p = np.array([[(a * 3.1, b * (1.1 + .25 * (1 - a * a)), 2.3 + (.75 + .3 * b) * (1 - abs(a) ** 2.1)) for a in u] for b in v])
        m.both("gloss", p, thick=.05, tint=WHITE)
        for row, s in ((p[-1], 1), (p[0], -1)):
            tube(m, "gloss", row - (0, 0, .03), .045, 6, end="flat", tint=CORAL)
        for row in (p[:, 0], p[:, -1]):
            tube(m, "gloss", row - (0, 0, .025), .04, 6, end="none", tint=WHITE)
        for x in (-2.95, 2.95):
            for y in (-.9, .9):
                rod(m, "gloss", (x, y, 0), (x, y, 2.35), .045, 8, tint=WHITE), lathe(m, "steel", [(.11, 0), (.11, .02), (.05, .03)], x, y, 0, seg=8, tint=STEEL)
        for x in (-1.2, 1.2):
            furniture.bench(m, x, -.7, 0, 1.9, tint=SEA, legs="silver")
        for y, turn in ((1.36, 180), (-1.36, 0)):
            with m.at(0, y, 2.82, turn=turn):
                box(m, "gloss", (-.75, -.03, 0), (.75, .03, .5), bevel=.01, tint=SUN), _word(m, "TAXI", 0, .25, 1.2, .34, -.03, DARK)
        signs_more.sandwich(m, lines=(("TAXI", "butter"), ("CENTRO | 15", "chalk"), ("PLAYA | 25", "chalk"), ("DON'T ASK | 90", "chalk")), x=2.5, y=-.2, turn=-90)
    cars.car(m, 19.3, 13.6, 0, 88, tint=SUN, rust=.15, words="TAXI 12", ink="navy", sign="TAXI", plate="TX 12")


def _trolley(m):
    """A luggage trolley, its handle to -y; three wheels, one of which always looks the other way."""
    for s in (-1, 1):
        tube(m, "steel", [(s * .26, -.48, .98), (s * .26, -.44, .6), (s * .26, -.4, .2), (s * .22, .45, .16)], .014, 5, end="none", tint=STEEL)
        box(m, "rubber", (s * .24 - .02, -.44, 0), (s * .24 + .02, -.3, .14), bevel=0, tint=DARK)
    tube(m, "plastic", [(-.28, -.49, .99), (0, -.5, .99), (.28, -.49, .99)], .02, 6, tint=CORAL)
    box(m, "steel", (-.24, -.38, .17), (.24, .44, .19), bevel=0, tint=STEEL), box(m, "rubber", (-.02, .36, 0), (.02, .48, .12), bevel=0, tint=DARK)
    box(m, "gloss", (-.24, -.42, .5), (.24, -.405, .78), bevel=0, tint=SEA)


def _trolleys(m):
    cart = kit(m, _trolley)
    m.place(cart, [(16.6 - .24 * k, 9.1, .004 * k, -90) for k in range(9)] + [(7.6, 12.4, 0, 35), (-15.6, 9.4, 0, 200), (3.4, 4.9, 0, 60), (-9.4, 12.9, 0, 110)])
    for y in (8.72, 9.48):
        rod(m, "steel", (14.1, y, .5), (17.2, y, .5), .022, 6, tint=STEEL)
        for x in (14.1, 17.2):
            rod(m, "steel", (x, y, 0), (x, y, .5), .022, 6, tint=STEEL)
    with m.at(7.6, 12.4, .2, turn=35):                                                 # two suitcases and a straw hat that missed the ship
        box(m, "canvas", (-.2, -.34, 0), (.2, -.08, .62), bevel=.04, tint="#b23a4a"), box(m, "canvas", (-.18, -.04, 0), (.18, .2, .48), bevel=.04, tint="#3a5f8a")


def _beds(m):
    """Long white troughs between the doors, full of croton and sea grape, royal palms at the ends and where two prows meet."""
    for a, b in ((7.5, 10.1), (-10.1, -7.5), (-20.6, -15.), (-30.4, -24.4)):
        y0, y1 = 12.9, 14.2
        for lo, hi in (((a, y0), (b, y0 + .12)), ((a, y1 - .12), (b, y1)), ((a, y0 + .12), (a + .12, y1 - .12)), ((b - .12, y0 + .12), (b, y1 - .12))):
            box(m, "smooth", (*lo, 0), (*hi, .55), bevel=.012, cut=2, hide="b", tint=WHITE)
        with m.at(0, y1, 0, turn=180):
            box(m, "gloss", (-b, -.006, .34), (-a, 0, .42), bevel=0, hide="f", cut=3, tint=CORAL), wear.band(m, "splash", -b + .05, -a - .05, .01, .4, .6)
        with m.at(0, 0, .46):
            planting.thicket(m, [(a + .12, y0 + .12), (b - .12, y0 + .12), (b - .12, y1 - .12), (a + .12, y1 - .12)], "yard", high=.75, dense=.8, standing=.15, plain=True)
    for x, y, high in ((-18.6, 13.55, 6.4), (-27.4, 13.55, 7.2), (32.6, 12.6, 7.6), (-32.8, 11.6, 6.9)):
        plants_more.royal(m, high, 13, 2.3, .19, x=x, y=y, z=.3 if x in (-18.6, -27.4) else 0)
        if abs(x) > 30:
            lathe(m, "smooth", [(.75, 0), (.75, .4), (.62, .42), (.62, .3), (0, .32)], x, y, 0, seg=20, limit=40, tint=WHITE)


def _sea_side(m):
    """A ramp along the back to the gate where gangways are wheeled up; today a chain hangs across it. Hoses for ships' water, a life ring."""
    steel.walkway(m, (11.5, -11.35, .04), (22.5, -11.35, 1.25), .95, tint="#8d9492", rail="white", plain=True)
    steel.walkway(m, (22.5, -11.35, 1.25), (26.5, -11.35, 1.25), .95, rails=(1,), legs=1.2, tint="#8d9492", rail="white", ends=(1,), plain=True)
    for x in (15., 18.8, 22.4):
        for y in (-11.75, -10.95):
            rod(m, "steel", (x, y, 0), (x, y, .04 + (x - 11.5) * .11 - .1), .03, 6, tint="#8d9492")
    with m.at(24.5, -11.9, 0):
        for x in (-1.9, 1.9):
            rod(m, "gloss", (x, 0, 1.2), (x, 0, 2.3), .04, 8, tint=CORAL)
        tube(m, "plastic", [(a, 0, 2.05 - .35 * (1 - (a / 1.9) ** 2)) for a in np.linspace(-1.9, 1.9, 9)], .022, 5, tint="#d8342c")
        with m.at(0, -.02, 1.55):
            signs.lettered(m, (("PUERTA 2", "heavy", "white", 0, .06, .8, .16), ("no step, just sea", "hand", "butter", 0, -.14, .8, .1)), 1., .5, tint=SEA, back=True)
    props.prop(m, "lifering", -16.2, -11.2, .75, turn=180, light=True), rod(m, "gloss", (-16.2, -11.1, 0), (-16.2, -11.1, 1.7), .04, 8, tint=CORAL)
    for x in (-25.8, -24.4):
        props.prop(m, "barrier_plain", x, -10.9, 0, turn=180, light=True)
    furniture.bench(m, -11.5, -9.5, 0, 1.9, turn=180, tint=SEA, legs="silver"), furniture.bench(m, -4.2, -9.5, 0, 1.9, turn=180, tint=CORAL, legs="silver")
    household.coil(m, 8.8, -11., 0, .34, 6, .03, tint="#2f7f5a")
    lathe(m, "iron", [(.1, 0), (.1, .5), (.14, .52), (.14, .62), (.05, .7), (0, .7)], 8.3, -11.2, 0, seg=10, tint="#b3261e")
    with m.at(-7.8, BACKWALL, 0):
        signs_more.notice(m, "tide_table", 0, 1.5, .5, hold="frame")


BACKWALL = -8.9


def _odds(m):
    """A board with names, bins, posts against cars, someone's bicycle, the cleaner's yellow sign."""
    street.name_board(m, ("1  CHECK-IN", "2  CUSTOMS", "3  TAXI", "4  CENTRO 2 KM"), "TERMINAL", -8., 11.9, 0, 0, tint=WHITE, post=SEA, ink=SEA)
    for x in (-5.2, 5.2, 14.8, -14.8):
        props.prop(m, "bin", x, 8.2, 0, light=True)
    for x in (*np.arange(-4.5, 5, 1.5), *np.arange(11., 14.5, 1.1), *np.arange(-13.9, -10.5, 1.1)):
        lathe(m, "gloss", [(.075, 0), (.075, .8), (.05, .86), (0, .87)], x, 14.72, 0, seg=8, limit=50, tint=WHITE), lathe(m, "gloss", [(.078, .62), (.078, .72)], x, 14.72, 0, seg=8, limit=50, tint=CORAL)
    props.prop(m, "sign_wet", 2.2, 2.9, 0, turn=30), props.prop(m, "sign_wet", -3.1, 9.3, 0, turn=-20)
    wheels.bicycle(m, 31.25, 3.2, 0, turn=0, tint=SEA, basket="wicker", plain=True)


def end_wall(m, side, holes, z):
    """What hangs on a short wall and stands along it, in that wall's own frame: the baggage door and the machines, or the staff's door and portholes."""
    _baggage(m, holes[0], z) if side < 0 else _staff(m, holes[0], z)


def _baggage(m, hole, z):
    x0, low, x1, high = hole
    with m.at((x0 + x1) / 2, .1, low):
        shopfront.shutter(m, x1 - x0, high - low, 1., hood=.34, tint="silver")
    _word(m, "EQUIPAJE", (x0 + x1) / 2, 3.42, 2.4, .22, 0, SEA)
    lamps.bulkhead(m, x0 - .5, 0, 2.9, lights=True)
    for k, x in enumerate((8.4, 10.5, 12.6)):
        with m.at(x, -1.1, z):
            _cooler(m), wear.splat(m, .9, .4, .005, .9, .6, tint="#7d7a6c")
    for x in (8.4, 10.5, 12.6):
        tube(m, "steel", [(x + .4, -.62, z + .6), (x + .4, -.2, z + .6), (x + .4, -.05, z + .9), (x + .4, .05, z + 1.2)], .035, 6, tint="#d9d8d0")
    for k, tint in enumerate(("#3b5a46", "#3b5a46", "#2f5f8a")):
        street.wheelie_bin(m, .7 + .72 * k, -.5, z, 180 + m.rnd(-8, 8), tint)
    household.pallet(m, 14.6, -1.5, z, 8)
    for k in range(5):
        furniture.cool_box(m, 14.3 + .62 * (k % 2), -1.6 + .0 * k, z + .15 + .42 * (k // 2), tint=("royal", "red", "teal", "royal", "red")[k])


def _cooler(m):
    """One of three machines that keep the hall at nineteen degrees while its doors stand open."""
    box(m, "gloss", (-.85, -.45, .1), (.85, .45, 1.35), bevel=.02, hide="b", tint="#dcdad0"), box(m, "concrete", (-.95, -.55, 0), (.95, .55, .1), bevel=0, hide="b", tint="#bdb7aa")
    for x in (-.42, .42):
        lathe(m, "gloss", [(.36, 0), (.36, .08), (.31, .08), (.31, .01)], x, 0, 1.35, seg=16, tint="#b7b8b2"), lathe(m, "dark", [(.31, .012), (0, .012)], x, 0, 1.35, seg=16, tint="#1c1f20")
        for a in range(3):
            beam(m, "steel", (x - .32 * math.cos(a * 1.05), -.32 * math.sin(a * 1.05), 1.42), (x + .32 * math.cos(a * 1.05), .32 * math.sin(a * 1.05), 1.42), .012, .012, bevel=0, tint=STEEL)
    with m.at(0, -.45, 0):
        panel(m, "dark", [(-.75, .25), (.75, .25), (.75, 1.2), (-.75, 1.2)], y=-.004, tint="#2a2e2f")
        for z in np.linspace(.3, 1.15, 11):
            box(m, "gloss", (-.75, -.02, z), (.75, -.006, z + .035), bevel=0, hide="f", tint="#c9c8be")
        wear.stain(m, "rustrun", .7, .6, .2, .5, .8, y=-.022)


def _staff(m, hole, z):
    x0, low, x1, high = hole
    box(m, "gloss", (x0, .05, low), (x1, .1, high), bevel=0, tint=SEA), rod(m, "steel", (x0 + .12, .0, 1.05), (x0 + .12, .0, 1.35), .014, 6, tint=STEEL)
    _word(m, "PERSONAL", (x0 + x1) / 2, 1.85, .7, .1, .05), lamps.bulkhead(m, (x0 + x1) / 2, 0, 2.6, lights=True)
    for x in (2., 4.2, 6.4, 8.6):
        smart.roundwindow(m, x, 2.1, .62, room="office", tint="white", wide=.12)
        wear.stain(m, "rustrun", x - .5, 1.9, .2, 1., .7), wear.stain(m, "rustrun", x + .5, 1.9, .2, .8, .6)
    signs_more.posted(m, 14.4, 1.5, 1.8, 1.1, 5)
    for x in (10.6, 11.2):
        props.prop(m, "crate_plastic", x, -.45, z, turn=m.rnd(-15, 15), light=True)
