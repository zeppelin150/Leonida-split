"""No Refunds: the sporty yacht that is let by the day. Her hull, platform, cockpit and foredeck; house and saloon are in yachts_fast_house.py, the upper deck in
yachts_fast_top.py, her heights in yachts_fast_plan.py.

The people on her stand in the cockpit at z = 1.85: (-1.1, -10.3), (.5, -9.85), (-1.1, -9.4) and (.5, -8.95) when she catches fire (ev_yacht.gd). That floor, from the sofa at
y = -10.9 to the door at -8.4 and from x = -2.2 to 1.5, stays clear.
"""
import numpy as np

from parts import barroom, cloth, hulls, hulls_more, marine, marine_more, resort, wear
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe

from . import yachts_fast_house as house
from . import yachts_fast_top as top
from . import yachts_form as form
from . import yachts_things as things
from .yachts_fast_plan import BLACK, DECK, FLY, HOUSE, LOFT, PAD, RED, STAIR, STEP, STERN, WHITE

GATE = (1.56, 2.43)                                              # the ways through her transom, metres from the middle
GONE = [(-13., DECK), (-11.32, DECK), (-11.32, 3.), (-13., 3.)]


def yacht(m, party=True):
    """All of her. party=False leaves out what is small and lies about in the saloon: a fire does not."""
    h = form.launch(m, "yacht", 25.5, 6.2, .75, WHITE, "#2a2d33", RED, age=.35, gates=True, gone=(GONE,), well=(DECK, STEP), free=2.56, up=.5, draught=1.8, low=.08, rake=4.,
                    wall=(.5, .38), camber=.03, cols=54, flare=1., dead=(16, 48), rub=(.05, .07, .09), cap=(.22, .05), boot=(.14, .24, .25))
    sides(m, h), sole(m, h), transom(m, h), platform(m, h), cockpit(m)
    house.outside(m, party), house.saloon(m, party), foredeck(m, h)
    top.upper(m)
    gear(m, h)


def sides(m, h):
    """A knuckle and a spray rail, long black windows, portholes forward, her name, what has run down her."""
    form.line(m, h, .62, .05, .09, WHITE, stern=False), form.spray(m, h, .36)
    marine.trim(m, "gelcoat", [(.0035, -.025), (.0035, .025)], hulls.loop(h, .2)[:-5], solid=False, tint=BLACK)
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
    for y, z, w, v, much in ((-6.4, .95, 1.3, .25, .6), (3.2, 1.15, 1.1, .3, .7), (8.3, .85, 1.2, .25, .6)):
        wear.stain(s, "soot", way * y, z, w, v, much)


# decks --------------------------------------------------------------------------------------------------------

def sole(m, h):
    """Teak from the gates in her transom along both side decks, a hole in it where the house stands, and the steps up to the foredeck."""
    rim = np.roll(hulls.room(h, STERN, STEP, DECK, 0., 14), -2, 0)          # now from her starboard side forward and back along the port side
    a, b = GATE
    aft = [(-b, STERN), (-b, -11.85), (-a, -11.85), (-a, -11.6), (a, -11.6), (a, -11.85), (b, -11.85), (b, STERN)]
    k = int(np.argmin(rim[:, 1] + 99 * (rim[:, 0] > 0)))                     # the port quarter
    way = np.concatenate([np.roll(rim, -k - 1, 0), aft])
    form.planks(m, way, DECK, holes=[house.footprint(-.03, 3.2)[::-1]])
    for s in (-1, 1):
        box(m, "gelcoat", (s * a, -11.85, DECK - .3), (s * b, -11.3, DECK - .002), .02, hide="tf", tint=WHITE)
        q = [(s * (b + .006), -11.235, DECK), (s * 2.78, -11.235, DECK), (s * 2.8, -11.235, 2.58), (s * (b + .006), -11.235, 2.58)]          # the hollow between quarter and bulwark
        m.quads("gelcoat", [q[::-s]], tint=WHITE)
        _side_deck(m, h, s)


def _side_deck(m, h, s):
    """Two steps and the way forward from them, between house and bulwark; the last where the upper deck no longer hangs over one's head."""
    for y0, y1, z0, z1, low in ((.4, 1.5, 2.0, 2.0, DECK), (1.5, 2.6, 2.15, 2.15, 2.0), (2.6, STEP + .01, 2.3, h.deck(STEP, 2.3), 2.15)):
        y = np.linspace(y0, y1, max(2, int((y1 - y0) / .3) + 1))
        z = np.interp(y, (y0, y1), (z0, z1))
        out, in_ = np.array([h.out(a, b) for a, b in zip(y, z)]) - h.thick + .01, np.array([HOUSE.half(a, b) for a, b in zip(y, z)]) - .05
        out = np.maximum(out, in_ + .002)
        p = np.stack([np.column_stack([s * in_, y, z]), np.column_stack([s * out, y, z])], 1)[:, ::s]
        m.grid("teak", p, uv=p[..., (1, 0)])
        m.quads("gelcoat", [[(s * in_[0], y0, low), (s * out[0], y0, low), (s * out[0], y0, z0), (s * in_[0], y0, z0)][::s]], tint=WHITE)


def transom(m, h):
    """What is left of her transom between the two gates: a low block that carries the sofa's back, a rail on it, and posts at the gates."""
    edge, wide, k = h.net[:, 0], GATE[0] - .04, np.linspace(-1, 1, 9)
    face = lambda z, off: np.column_stack([wide * k, np.interp(z, edge[:, 2], edge[:, 1]) - h.corner - h.tuck * (1 - (wide * k / (np.interp(z, edge[:, 2], edge[:, 0]) - h.corner)) ** 2) + off,
                                           np.full(9, z)])
    out, in_ = (np.stack([face(z, off) for z in np.linspace(DECK - .002, h.rail(-11.4)[1], 4)]) for off in (0., .16))
    m.grid("gelcoat", out, tint=WHITE), m.grid("gelcoat", in_[:, ::-1], tint=WHITE)
    for j, flip in ((0, -1), (-1, 1)):
        m.grid("gelcoat", np.stack([out[:, j], in_[:, j]], 1)[:, ::flip], tint=WHITE)
    a, c = .11, .032
    marine.trim(m, "gelcoat", [(-a, 0), (a, 0), (a, c), (a - .018, .05), (.018 - a, .05), (-a, c)], (out[-1] + in_[-1]) / 2, tint=WHITE)
    for s in (-1, 1):
        marine.pipe(m, [(s * wide, -11.6, 2.58), (s * wide, -11.6, 2.9), (s * (wide - .5), -11.62, 2.9), (s * (wide - .5), -11.62, 2.58)], .016)


def platform(m, h):
    """The bathing platform, a stair up either side of it, the garage door between them with her name, and a scooter."""
    form.deck(m, rounded(5.3, 2.75, .35, 4, 0, -13.1), .5, .2, teak=.1)
    box(m, "gelcoat", (-2.2, -13.9, .05), (2.2, -12.0, .32), .05, hide="t", tint=WHITE)
    for s in (-1, 1):
        form.steps(m, (s * 1.995, -13.7, .5), (s * 1.995, -11.84, DECK), .8, rise=.2)
        marine.pipe(m, [(s * 1.5, -13.65, .5), (s * 1.5, -13.55, 1.4), (s * 1.5, -12.25, 2.35), (s * 1.5, -11.95, 2.35), (s * 1.5, -11.9, 1.6)], .02)
        marine.cleat(m, s * 2.3, -14.2, .5, .26, 0)
    form.quarters(m, h, [(-14.05, .34), (-13.95, .66), (-13.55, 1.05), (-12.7, 2.15), (-12.15, 2.62)], 2.435, WHITE)
    form.stern_lamp(m, h, 2.34)
    with h.sheet(m, stern=True) as s:
        for a, b, c, d in ((-1.42, .72, 1.42, .74), (-1.42, 2.28, 1.42, 2.3), (-1.42, .72, -1.4, 2.3), (1.4, .72, 1.42, 2.3)):
            s.quads("rubber", [[(a, -.004, b), (c, -.004, b), (c, -.004, d), (a, -.004, d)]], tint="#3a3d40")
        letters.flat(s, "paint", [(BLACK, letters.moved(letters.lay("NO REFUNDS", "motel", .25), 0, 1.72)), (RED, letters.moved(letters.lay("CAYO HUESO", "plain", .16, space=.2), 0, 1.42))], -.008)
    things.scooter(m, .1, -13.1, .505, 90)
    m.quads("led", [[(s * 1.3 - .5, -14.478, .38), (s * 1.3 + .5, -14.478, .38), (s * 1.3 + .5, -14.478, .41), (s * 1.3 - .5, -14.478, .41)] for s in (-1, 1)], tint="#37b7ff")
    marine.ladder(m, (.9, -14.46, -.75), (.9, -14.46, .54), .4, hooks=.35)
    things.shoes(m, -.95, -14.15, .51)


def cockpit(m):
    """A sofa along the stern, a bar against the port side, the stair to the upper deck to starboard."""
    form.settee(m, (1.0, -10.95), (-1.35, -10.95), DECK, .62, PAD, back=.4, pillows=((.3, "white"), (1.05, BLACK), (2.1, "white")))
    things.cans(m, [(-.4, -11.12), (.62, -11.05)], DECK + .445)
    box(m, "gelcoat", (-2.66, -10.35, DECK), (-2.22, -9.4, DECK + .95), .04, hide="b", tint=WHITE)
    marine.slab(m, "travertine", rounded(.52, 1.05, .06, 2, -2.43, -9.875), DECK + .99, .04, .01, tint="#8f8a84")
    for v in (-10.31, -9.86):
        box(m, "gloss", (-2.24, v, DECK + .1), (-2.205, v + .42, DECK + .86), .008, hide="l", tint=form.WOOD)
    barroom.cups(m, -2.42, -10.15, DECK + .99, 3, .2, PAD), resort.fruit_bowl(m, -2.45, -9.55, DECK + .99, "lime", 6, .14)
    resort.towel_rolls(m, -2.45, -9.85, DECK + .99, 90, 4, .32, ("white", PAD))
    x, wide, y0, y1 = STAIR
    form.steps(m, (x, y0, DECK), (x, y1, FLY), wide, closed=False, rise=.21)
    step = FLY - (FLY - DECK) / 11
    box(m, "teak", (x - wide / 2 + .03, y1 - .19, step - .03), (x + wide / 2 - .03, y1 + .3, step + .008), 0)          # the last tread runs on under the deck's edge, or the game's collision misses it
    form.banister(m, (x, y0 + .15, DECK + .1), (x, y1 - .05, FLY - .05), -wide / 2 - .03)
    form.soffit(m, -2.2, -10.6, 1.35, -8.6, LOFT - .002, [(-1.4, -9.9, 0), (.6, -9.9, 1), (-1.4, -9.0, 1), (.6, -9.0, 0)], 8)
    # what carries the overhang, from the bulwark up to the deck's edge: to port clear of the house's corner, where one goes forward, to starboard clear of the stair, where that edge begins further on
    for s, way in ((-1, [(-9.65, 0), (-8.8, 0), (-8.8, 1.5), (-10.7, 1.5), (-10.4, 1.38), (-9.9, .7)]), (1, [(-9.3, 0), (-8.35, 0), (-7.45, 1.5), (-8.45, 1.5), (-8.8, .8)])):
        with m.at(s * 2.84, 0, 2.6, lean=-s * 15.5):
            form.wing(m, 0, way, .09, WHITE, both=False)


def foredeck(m, h):
    """A low sunbed before the windscreen with a step up to it and room to walk round it, the anchor gear, and a duck the size of a car that nobody has let the air out of."""
    z = 2.8
    trunk = form.Shell([(2.28, 1.42, 1.3, 4.6, 9.2, 3.5), (2.6, 1.38, 1.26, 4.6, 9.05, 3.4), (z, 1.3, 1.18, 4.6, 8.85, 3.3)], 4)
    trunk.draw(m, aft=False)
    marine.slab(m, "gelcoat", trunk.rim(z), z + .02, .03, .012, .02, under=False, tint=WHITE)
    edge = form.grow(trunk.rim(z), -.13)
    marine_more.pad(m, edge[edge[:, 1] > 6.35], z + .13, .11, PAD, .62, "#8f3d1c")
    for s in (-1, 1):
        box(m, "canvas", (s * .51 - .49, 6.4, z + .12), (s * .51 + .49, 6.72, z + .25), .05, hide="b", tint=PAD)
    things.towel(m, .5, 7.5, z + .14, 6, "white", "aqua"), resort.beach_bag(m, -.6, 7.9, z + .13, 30)
    things.cans(m, [(-1.05, 9.0), (-.98, 9.14), (-1.06, 9.3), (-.95, 9.35)], h.deck(9.15, 1.) + .01)
    low = h.deck(8.5, 1.)
    box(m, "gelcoat", (.65, 8.15, low - .05), (1.25, 8.75, low + .2), .03, hide="b", tint=WHITE), form.planks(m, rounded(.5, .5, .03, 2, .95, 8.45), low + .204)
    barroom.speaker(m, -.1, 6.12, z + .015, 180, .5, .26, .22)
    things.bow_gear(m, h, 11.5)
    with m.at(0, 10.35, h.deck(10.4) + .02):
        things.duck(m, 0, 0, .0, 8, 1.55)
    marine.line(m, (.3, 11.2, h.deck(11.2) + .3), (.8, 11.9, h.deck(11.9) + .1), .01, .05)


def gear(m, h):
    """Rails, cleats, fenders, her flag, lights along the waterline."""
    way = hulls.loop(h, -.04, .12)
    start, stem = int(np.argmax(way[:, 1] > -5.)), int(np.argmax(way[:, 1]))
    marine.railing(m, way[start:2 * stem - start + 1], .5, 1, 1.5, .015, out=.06)
    things.moor(m, h, (-10.9, -5.4, 4.2))
    hulls_more.fenders(m, h, (-9.8, -5.15, 3.3), "sausage", .8, .15, tint="white")
    marine_more.davit(m, -2.2, -10.0, FLY, 1.5, 1.25, .05, BLACK, 210, .7)
    cloth.flag(m, -.7, -10.72, FLY + .5, "skull", .7, 1.9)
