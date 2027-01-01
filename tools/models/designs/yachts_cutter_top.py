"""The cutter's houses: a broad one forward with the bridge on it, a narrow one aft between the boats with the funnel and a hangar door, and a mast that
carries everything she hears and sees with."""
import numpy as np

from parts import games, lamps, machines, marine, marine_more, signs_more, steel, steel_more, wear
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, rod, tube

from . import yachts_cutter_things as own
from . import yachts_form as form
from . import yachts_mega_things as mega
from . import yachts_things as things

LOW, TWO, THREE = 3.42, 6.1, 8.95
WHITE, GREY, RED, BLUE, INK, DECK = own.WHITE, own.GREY, own.RED, own.BLUE, "#22303c", "#6f7a7c"
FORE = np.array([(-3.7, .2), (3.7, .2), (3.7, 6.6), (2.6, 8.3), (-2.6, 8.3), (-3.7, 6.6)])
AFT = np.array([(-2.55, -9.4), (2.55, -9.4), (2.55, .25), (-2.55, .25)])
BRIDGE = np.array([(-3.1, -2.0), (3.1, -2.0), (3.1, 5.0), (2.0, 6.5), (-2.0, 6.5), (-3.1, 5.0)])


def houses(m):
    lower(m), ends(m), upper_deck(m), bridge(m), funnel(m), mast(m), boats(m)


def lower(m):
    """Plain white plate with ports, doors, pipes and what hangs on a ship's walls."""
    marine.house(m, FORE, LOW - .12, TWO - LOW + .12, 0, {0: [], 1: [], 2: [], 3: [], 4: [], 5: []}, WHITE, "steel", edge=.04)
    marine.house(m, AFT, LOW - .12, TWO - LOW + .12, 0, {0: [], 1: [], 2: None, 3: []}, WHITE, "steel", edge=.04)
    for s in (-1, 1):
        for a, b, ports, door in (((3.7, .2), (3.7, 6.6), (2.4, 3.5, 4.6, 5.7), 1.1), ((2.55, -9.4), (2.55, .2), (2.2, 4.6, 6.0), 8.5)):
            far = b[1] - a[1]
            with m.along(a, b, LOW) if s > 0 else m.along((-b[0], b[1]), (-a[0], a[1]), LOW):
                f = (lambda x: x) if s > 0 else (lambda x, far=far: far - x)
                for x in ports:
                    form.port(m, f(x), 1.62, .17, WHITE, "steel", m.pick(("lamp", "office", "gap", "dark"))), wear.stain(m, "rustrun", f(x), 1.45, .2, .8, .5)
                own.door(m, f(door))
                own.hosebox(m, f(door + (.95 if door < 2 else -.95)), .55)
                _pipes(m, far), _weep(m, far), _louvre(m, f(3.4 if door > 2 else 2.95), .55)
                _louvre(m, f(5.3 if door > 2 else 5.15), .55)


def ends(m):
    """The house's front with its door, and the hangar's after wall, where the crew has put up a hoop."""
    with m.along((2.6, 8.3), (-2.6, 8.3), LOW):
        for x in (1.1, 4.1):
            form.port(m, x, 1.75, .17, WHITE, "steel", "lamp")
        own.door(m, 2.6), marine.lifebuoy(m, 1.85, 1.2, 0, .32)
        lamps.floodlight(m, 2.6, -.02, 2.35, .3, 30)
        marine_more.hank(m, 4.55, 1.5, 0, .6)
    with m.along((-2.55, -9.4), (2.55, -9.4), LOW):
        steel_more.roller(m, 2.1, 0, 2.5, 2.2, tint=WHITE, rail=GREY, age=.3, dents=.25)
        own.door(m, 4.25), marine.lifebuoy(m, .42, 1.25, 0, .32)
        lamps.floodlight(m, 3.5, -.02, 2.5, .3, 40)
        games.hoop_board(m, 2.1, 2.72, -.05, w=.95)
        letters.flat(m, "paint", [(RED, letters.moved(letters.lay("KEEP CLEAR", "block", .14), 4.25, 2.14))], -.012)


def _pipes(m, far):
    """A pipe along the wall near its head, a cable tray under it, a lamp."""
    marine.pipe(m, [(.1, -.06, 2.42), (far - .1, -.06, 2.42)], .035, "steel", tint=WHITE), marine.pipe(m, [(.1, -.05, 2.3), (far - .1, -.05, 2.3)], .02, "steel", tint=RED)
    lamps.bulkhead(m, far * .47, 0, 2.12, .1, lights=far > 7, age=.5)


def upper_deck(m):
    """The deck on both houses, out to the ship's side in wings beside the bridge, its rail, rafts, lockers and the ladder up."""
    fore = [(-3.14, -2.2), (3.14, -2.2), (3.14, .1), (4.45, .1), (4.45, 5.2), (3.9, 6.9), (2.75, 8.5), (-2.75, 8.5), (-3.9, 6.9), (-4.45, 5.2), (-4.45, .1), (-3.14, .1)]
    marine.slab(m, "steel", np.array(fore), TWO + .06, .12, .012, tint=DECK)
    marine.slab(m, "steel", np.array([(-2.75, -9.6), (2.75, -9.6), (2.75, -2.2), (-2.75, -2.2)]), TWO + .06, .12, .012, tint=DECK)
    z = TWO + .06
    rail = [(3.13, .16), (4.38, .16), (4.38, 5.2), (3.84, 6.85), (2.7, 8.42), (-2.7, 8.42), (-3.84, 6.85), (-4.38, 5.2), (-4.38, .16), (-3.13, .16)]
    marine.railing(m, [(*q, z) for q in rail], 1.02, 2, 1.25, .02, tint=WHITE, stuff="steel")
    marine.railing(m, [(-2.68, -2.3, z), (-2.68, -9.5, z), (2.68, -9.5, z), (2.68, -2.3, z)], 1.02, 2, 1.25, .02, tint=WHITE, stuff="steel")
    for s in (-1, 1):
        for y in (-3.4, -4.9):
            marine_more.raft(m, s * 2.3, y + .2, z, .28, 1.2, turn=90)
        with m.along((s * 4.4, 1.1), (s * 4.4, 4.9), z) if s > 0 else m.along((s * 4.4, 4.9), (s * 4.4, 1.1), z):      # cloth laced to the wing's rail, her name on it
            box(m, "canvas", (0, -.012, .06), (3.8, .012, .96), 0, tint=BLUE)
            letters.flat(m, "paint", [("white", letters.moved(letters.lay("CENTINELA", "block", .36, space=.1), 2.25, .5))], -.018), own.arms(m, .55, .46, .33, -.018)
    box(m, "steel", (-2.6, -9.2, z), (-1.6, -8.7, z + .6), .02, hide="b", tint=GREY), mega.crane(m, 2.05, -8.9, z, 92, "#d9a72a"), machines.wind_sock(m, -2.4, -8.5, z + .6, 235, 2.1)
    with m.along((-2.55, -2.9), (-2.55, -2.1), LOW):
        marine.ladder(m, (.4, -.12, 0), (.4, -.12, 2.72), .42, tint="white", stuff="steel", hooks=.5)


def bridge(m):
    """Windows all round that lean out at the head, wipers, a brow; on top the open bridge with its own wheel, two searchlights and a water cannon."""
    rows = (1.12, 2.02)
    walls = {0: [(*rows, .1, .36, 1), (*rows, .64, .9, 1)], 1: [(*rows, .03, .97, 5)], 2: [(*rows, .05, .95, 1)], 3: [(*rows, .03, .97, 3)], 4: [(*rows, .05, .95, 1)], 5: [(*rows, .03, .97, 5)]}
    head = marine.house(m, BRIDGE, TWO + .05, 2.72, {2: -.2, 3: -.26, 4: -.2, 1: -.06, 5: -.06}, walls, WHITE, "steel", "glass", INK, .06, .04, .04, floor=("tread", "charcoal"))
    _inside(m)
    marine.roof(m, head, TWO + 2.77, .3, .15, .1, .03, DECK, WHITE, "steel", .8)
    z = TWO + .05
    with m.along((-3.1, -2.0), (3.1, -2.0), z):
        own.door(m, 3.1), marine.lifebuoy(m, 4.45, .55, 0, .3), own.hosebox(m, 1.6, .25)
    for s in (-1, 1):
        with m.along((s * 3.1, -2.), (s * 3.1, 5.), z) if s > 0 else m.along((s * 3.1, 5.), (s * 3.1, -2.), z):
            f = (lambda x: x) if s > 0 else (lambda x: 7. - x)
            box(m, "steel", (f(5.9) - .5, -.08, .35), (f(5.9) + .5, 0, .8), .01, hide="f", tint="#2c5a46" if s > 0 else "#9c3026")
        for x in (.45, 1.5):                                     # a wiper on each front window
            marine.pipe(m, [(s * x, 6.62, z + 1.25), (s * x + .3, 6.74, z + 1.95)], .012, "steel", tint="black")
        form.light(m, s * 3.4, 3.9, z + .8, "green" if s > 0 else "red")
    top = THREE + .02
    path = [(*q, top) for q in ((-1.08, -1.9), (3.05, -1.9), (3.05, 4.9), (2.05, 6.3), (-2.05, 6.3), (-3.05, 4.9), (-3.05, -1.9), (-1.95, -1.9))]
    with m.at(-1.5, -4.35, z):
        steel.stair(m, THREE - z, 2.2, .7, tint=GREY, rail=WHITE)
    marine.railing(m, path, .95, 2, 1.3, .018, tint=WHITE, stuff="steel")
    with m.at(0, 4.2, top):
        box(m, "steel", (-.9, 0, 0), (.9, .6, 1.05), .04, hide="b", tint=WHITE), marine.helm(m, 0, -.05, 0, 1.05, WHITE, stand=False)
        _windscreen(m)
    for s in (-1, 1):
        _searchlight(m, s * 2.5, 5.1, top, -20 * s)
    _cannon(m, 1.5, 2.2, top)
    marine_more.awning(m, 2.2, 1.8, 2.05, 3.5, top, "#c9c4ae", 2, .1, "white")


def _windscreen(m):
    """The helm's on the roof, with its lower edge closed: it stands a little way out from the desk."""
    foot = np.array([(.95, .1, 1.05), (.9, .62, 1.05), (0, .68, 1.05), (-.9, .62, 1.05), (-.95, .1, 1.05)])
    marine.windscreen(m, foot, .35, .3)
    thin = (foot - (0, .1, 1.05)) * (.006, .008, 0)
    m.quads("smoked", [[a - c, b - d, b + d, a + c] for a, b, c, d in zip(foot, foot[1:], thin, thin[1:])], tint="#14181a")


def _inside(m):
    """What one sees through the glass: a desk of screens along the front, a wheel no bigger than a plate, two chairs, a chart table, a lamp."""
    z = TWO + .06
    box(m, "gloss", (-1.9, 5.35, z), (1.9, 6.0, z + .95), .04, hide="b", tint="#59646a")
    for k, tint in enumerate(("#1d5f78", "#2c7a4a", "#1d5f78", "#8a6a1e", "#1d5f78")):
        x = -1.5 + .75 * k
        with m.at(x, 5.55, z + .96, tip=22):
            box(m, "gloss", (-.3, 0, 0), (.3, .04, .36), .01, tint="charcoal"), m.quads("led", [[(-.27, -.004, .04), (.27, -.004, .04), (.27, -.004, .32), (-.27, -.004, .32)]], tint=tint)
    marine.helm(m, 0, 5.3, z, .95, "#59646a", stand=False)
    m.quads("lamp", [[(-.3, 2.3, z + 2.66), (-.3, 2.5, z + 2.66), (.3, 2.5, z + 2.66), (.3, 2.3, z + 2.66)]], tint="#ffd9b0")
    for x in (-1.1, 1.1):
        things.captain(m, x, 4.5, z, "#2b3a4a", WHITE)
    box(m, "gloss", (-2.9, .2, z), (-2.2, 2.4, z + .95), .02, hide="b", tint=form.WOOD), box(m, "canvas", (-2.85, .5, z + .95), (-2.3, 2.0, z + .958), 0, tint="#dfe6d8")
    box(m, "gloss", (1.9, -1.9, z), (2.9, -1.3, z + 1.7), .02, hide="b", tint="#59646a")
    m.quads("led", [[(2.0, -1.296, z + 1.1 + .2 * k), (2.8, -1.296, z + 1.1 + .2 * k), (2.8, -1.296, z + 1.16 + .2 * k), (2.0, -1.296, z + 1.16 + .2 * k)][::-1] for k in range(3)], tint="#58c48a")


def _louvre(m, x, z, w=.6, h=.75):
    """A vent in a wall: a frame, slats, black behind, and what has dripped off it."""
    box(m, "steel", (x - w / 2, -.05, z), (x + w / 2, 0, z + h), .008, hide="f", tint=WHITE)
    m.quads("rubber", [[(x - w / 2 + .05, -.052, z + .05), (x + w / 2 - .05, -.052, z + .05), (x + w / 2 - .05, -.052, z + h - .05), (x - w / 2 + .05, -.052, z + h - .05)]], tint="#15181a")
    for v in np.arange(z + .08, z + h - .08, .08):
        box(m, "steel", (x - w / 2 + .03, -.09, v), (x + w / 2 - .03, -.055, v + .045), .002, tint=WHITE)
    wear.stain(m, "rustwide", x, z, w, .7, .5)


def _weep(m, far):
    """What the pipes and the deck above have let run down a wall in twenty years."""
    for x in np.arange(.5, far - .3, 1.05):
        if m.chance(.7):
            wear.stain(m, m.pick(("rustrun", "drip", "drip", "rustwide")), x + m.rnd(-.3, .3), m.pick((2.38, 2.25)), m.rnd(.15, .4), m.rnd(.5, 1.5), m.rnd(.3, .6))
    wear.patches(m, "chips", .1, far - .1, .0, .7, .25, low=1.)


def _searchlight(m, x, y, z, turn):
    with m.at(x, y, z, turn):
        lathe(m, "steel", [(.14, 0), (.14, .03), (.05, .05), (.05, 1.0)], seg=10, tint=GREY)
        with m.at(0, -.25, 1.2, tip=-84):
            lathe(m, "steel", [(0, 0), (.18, .03), (.24, .14), (.24, .5), (.2, .5), (.2, .46)], seg=14, limit=50, tint=GREY), lathe(m, "chrome", [(.22, .47), (0, .42)], seg=14, tint="silver")


def _cannon(m, x, y, z):
    """The water cannon that she uses on pirates and, on the last Sunday in May, on children."""
    with m.at(x, y, z, turn=-15):
        lathe(m, "steel", [(.2, 0), (.2, .05), (.1, .08), (.1, .7), (.16, .72), (.16, .84), (0, .86)], seg=12, tint=RED)
        tube(m, "steel", [(0, -.35, .95), (0, .2, 1.0), (0, 1.0, 1.28), (0, 1.25, 1.37)], np.array([.1, .1, .065, .08]), 10, tint=RED)
        fit = [(.17 * np.cos(a), -.42, .95 + .17 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
        tube(m, "steel", fit, .014, 5, tint="black")


def funnel(m):
    """A square funnel leaning aft, the slanted stripe on it, black where the smoke comes out; behind it a skylight and two big vents."""
    z = TWO + .06
    with m.at(0, -6.25, z):
        ring = lambda k, grow=0.: (k, 1.5 + grow - .06 * k, 1.75 + grow - .05 * k, -.16 * k, 7.)
        marine.pod(m, "steel", [ring(0), ring(1.9)], 28, lids=False, tint=WHITE), marine.pod(m, "steel", [ring(1.9, -.01), ring(1.9, .01), ring(1.92, .01), ring(2.5, .01), ring(2.52, -.08), ring(2.3, -.1)], 28, lids=False, tint="#25282a")
        marine.slab(m, "steel", rounded(2.72, 3.22, .4, 3, 0, -.38), 2.34, .03, .005, under=False, tint="#1a1b1c")
        for a, b in ((-.5, .2), (.5, .2), (0, -.9)):
            lathe(m, "rust", [(.2, 2.3), (.2, 2.85), (.17, 2.85), (.15, 2.4)], a, b - .4, 0, 11)
        for s in (-1, 1):
            face = lambda y, h: (s * (1.507 - .06 * h), y - .16 * h, h)
            for y0, wide, tint in ((-.55, 1.05, RED), (-.95, .25, BLUE)):
                q = [face(y0, .02), face(y0 + wide, .02), face(y0 + wide + .55, 1.88), face(y0 + .55, 1.88)]
                m.quads("paint", [q[::s]], tint=tint)
            with m.along((s * 1.45, -1.5), (s * 1.45, -1.1), .5) if s > 0 else m.along((s * 1.45, -1.1), (s * 1.45, -1.5), .5):
                for k in range(5):
                    box(m, "steel", (0, -.05 + .012 * k, .16 * k), (.4, .12, .16 * k + .05), .004, hide="f", tint=GREY)
    for s in (-1, 1):
        own.mushroom(m, s * 1.9, -3.1, z, 1.1, .3)


def mast(m):
    """A lattice of four legs on the bridge's roof, two stands for radars, a yard with halyards and signal flags, domes, whips, a lamp at the truck."""
    base, top = THREE + .12, 15.0
    with m.at(0, .2, base):
        steel.lattice(m, top - base, 1.7, .55, 4, "pipe", "z", .09, .045, WHITE, bolted=0)
        _sensors(m)
        with m.along((-.62, -.86), (.3, -.86)):                      # rungs up its after side
            marine.ladder(m, (.5, -.05, .1), (.5, .42, 5.4), .36, tint="white", stuff="steel")
        for z, wide, long, y in ((2.1, 1.9, 1.5, .65), (4.0, 1.5, 1.2, .5)):
            marine.slab(m, "steel", rounded(wide, long, .08, 2, 0, y), z, .07, .01, tint=GREY)
            marine.railing(m, [(wide / 2 - .05, y - long / 2 + .04, z), (wide / 2 - .05, y + long / 2 - .05, z), (.05 - wide / 2, y + long / 2 - .05, z), (.05 - wide / 2, y - long / 2 + .04, z)], .5, 1, .8, .014, tint=WHITE, stuff="steel")
        marine.radar(m, 0, .8, 2.1, 2.6, 35), marine.radar(m, 0, .6, 4.0, 1.7, -25)
        for s in (-1, 1):
            form.beam(m, "steel", (0, 0, 3.4), (s * 1.95, -.1, 3.5), .07, .09, tint=WHITE, vary=0)
            marine.dome(m, s * 1.5, -.1, 3.55, .3), marine.whip(m, s * 1.95, -.1, 3.5, 2.6, 2), lamps.floodlight(m, s * .9, .1, 3.3, .2, 50, turn=180, lights=False)
            form.light(m, s * .5, .4, 5.3, "red" if s > 0 else "white")
        marine.slab(m, "steel", rounded(1.3, 1.3, .2, 3), top - base + .03, .06, .01, tint=GREY)
        marine.dome(m, 0, -.2, top - base + .03, .5)
        lathe(m, "steel", [(.05, 0), (.04, 1.2), (.02, 1.95), (0, 1.97)], 0, .5, top - base, 8, tint=WHITE), rod(m, "steel", (-.5, .5, top - base + 1.1), (.5, .5, top - base + 1.1), .018, 5, tint=WHITE)
    for s in (-1, 1):
        marine.dome(m, s * 1.9, -1.1, base, .55)
    signs_more.bunting(m, (1.9, .05, 12.45), (2.9, -1.7, base + .9), .05, size=.34, signals=True)
    for s in (-1, 1):
        marine.line(m, (s * 1.8, .1, 12.5), (s * 2.9, -1.8, base + .9), .006, stuff="steel", tint="silver"), marine.line(m, (0, .2, 14.8), (s * 2.5, -9.4, TWO + 1.), .008, stuff="steel", tint="silver")
    marine.line(m, (0, .4, 14.8), (0, 25.1, 7.1), .009, stuff="steel", tint="silver")


def _sensors(m):
    """Small things on the mast: loudhailers, a camera under its hood, junction boxes, cables tied to a leg, a horn."""
    for s in (-1, 1):
        with m.at(s * .55, .75, 2.9, tip=-88, turn=-s * 24):
            lathe(m, "steel", [(0, 0), (.06, .0), (.07, .12), (.1, .2), (.2, .34), (.185, .34), (.05, .18)], seg=12, limit=50, tint=GREY)
        box(m, "steel", (s * .5 - .12, -.95, 1.1), (s * .5 + .12, -.8, 1.5), .01, tint=GREY)
        tube(m, "rubber", [(s * .78, -.84, 0), (s * .62, -.68, 1.9), (s * .47, -.5, 3.7), (s * .35, -.38, 5.2)], .03, 5, tint="black")
    with m.at(.62, 1.1, 2.12):
        lathe(m, "gelcoat", [(.1, 0), (.1, .12), (.17, .16), (.19, .3), (.15, .44), (0, .5)], seg=12, limit=50, tint="charcoal")


def boats(m):
    """Two orange boats on the main deck, one of them under her sheet."""
    own.boat(m, 3.68, -4.7, LOW - .08, 1), own.boat(m, -3.68, -4.7, LOW - .08, -1, True)
