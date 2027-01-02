"""The cutter's houses: a narrow one along the middle of the flight deck's level, a broad tower across her whole width that carries the bridge, a pilothouse with a
view all round on top of it, the funnel behind, and a plated mast that carries everything she hears and sees with. Heights and places from HAER DC-71, sheets 7 and 9."""
import numpy as np

from parts import games, lamps, machines, marine, marine_more, signs_more, steel, steel_more, wear
from shop import letters
from shop.outline import fill, rounded, wound
from shop.solids import box, lathe, rod, tube

from . import yachts_cutter_things as own
from . import yachts_form as form
from . import yachts_things as things

MAIN, ONE, TWO, BRIDGE, ROOF = 2.66, 5.07, 7.58, 10.0, 12.35            # decks over the sea; the pilothouse's roof
WHITE, GREY, RED, BLUE, INK, DECK = own.WHITE, own.GREY, own.RED, own.BLUE, "#22303c", "#6f7a7c"
AFT = np.array([(-2.24, -5.2), (2.24, -5.2), (2.24, 8.5), (-2.24, 8.5)])
FORE = np.array([(-3.45, 8.4), (3.45, 8.4), (3.45, 14.9), (2.8, 15.9), (-2.8, 15.9), (-3.45, 14.9)])
TOWER = np.array([(-4.95, 8.5), (4.95, 8.5), (4.95, 10.6), (3.5, 11.75), (1.3, 12.35), (-1.3, 12.35), (-3.5, 11.75), (-4.95, 10.6)])
LEAN = .5                                                                # so much narrower is the tower's head, on either side
UPPER = np.array([(-2.32, -.35), (2.32, -.35), (2.32, 8.6), (-2.32, 8.6)])
WINGS = [(4.45, 6.5), (4.45, 9.95), (3.6, 10.6), (2.3, 11.2), (.8, 11.65), (-.8, 11.65), (-2.3, 11.2), (-3.6, 10.6), (-4.45, 9.95), (-4.45, 6.5)]
PILOT = np.array([(-2.29, 4.77), (2.29, 4.77), (2.29, 9.5), (1.75, 10.2), (.62, 10.72), (-.62, 10.72), (-1.75, 10.2), (-2.29, 9.5)])
STEEL = "cutterside"


def houses(m, h):
    lower(m), tower(m), upper(m), bridge(m), pilothouse(m), inside(m), roof(m), funnel(m), mast(m), boats(m), ends(m)


def pane(m, x, z, w=.52, high=.72, rooms=("work", "work", "dark")):
    """A window in a steel wall's frame, its middle at x and its foot at z: round corners, a white frame, something behind the glass."""
    form.window(m, x - w / 2, z, x + w / 2, z + high, m.pick(rooms), (.2, .8), .5, rim="#3b4348", y=-.012, wide=.045)
    shape = np.insert(rounded(w + .17, high + .17, .12, 3, x, z + high / 2), 1, 0., 1)
    marine.trim(m, "steel", [(-.035, -.005), (.035, -.005), (.035, .025), (-.035, .025)], shape, closed=True, up=(0, -1, 0), sharp=60, tint=WHITE)
    wear.stain(m, "rustrun", x + m.rnd(-.2, .2), z - .1, m.rnd(.05, .1), m.rnd(.3, .7), .5)


def lamp(m, x, z):
    lamps.bulkhead(m, x, 0, z, .1, lights=False, age=.5)


def sides(m, a, z):
    """The two long walls of a house, one after the other, in their own frames: a is the corner of the starboard one that lies aft, and how long it is."""
    (x, y), long = a
    for s in (1, -1):
        frame = m.along((x, y), (x, y + long), z) if s > 0 else m.along((-x, y + long), (-x, y), z)
        with frame:
            yield s, (lambda v: v - y) if s > 0 else (lambda v: y + long - v)


def lower(m):
    """The houses on the flight deck's level: officers' cabins aft between the boats, the captain's forward."""
    marine.house(m, AFT, ONE - .06, TWO - ONE + .06, 0, {0: [], 1: [], 2: None, 3: []}, WHITE, STEEL, edge=.04)
    marine.house(m, FORE, ONE - .06, TWO + .28 - ONE, {2: .1, 3: .1, 4: .1}, {0: None, 1: [], 2: [], 3: [], 4: [], 5: []}, WHITE, STEEL, edge=.04)
    for s, at in sides(m, ((2.24, -5.2), 13.7), ONE):
        own.door(m, at(-1.9), .1), own.door(m, at(7.1), .1), _louvre(m, at(1.1), .7, .9, 1.1), _louvre(m, at(4.9), 1.2)
        own.hosebox(m, at(-.9), .5), _pipes(m, 13.7), _weep(m, 13.7)
        for y in (.0, 2.6):
            pane(m, at(y), 1.25)
    for s, at in sides(m, ((3.45, 11.3), 3.6), ONE):
        pane(m, at(13.3), 1.2), lamp(m, at(14.3), 2.2), _weep(m, 3.6)
        with m.at(at(12.2), 0, 0):
            marine.ladder(m, (0, -.1, .1), (0, -.1, TWO + .35 - ONE), .4, tint="white", stuff="steel", hooks=.7)
    with m.along((2.8, 15.9), (-2.8, 15.9), ONE):
        for x in (1.5, 4.1):
            pane(m, x, 1.25)
        marine.lifebuoy(m, 2.8, 1.5, -.03, .36), lamps.floodlight(m, 2.8, -.02, 2.3, .28, 30)


def _skin(z):
    """Half the tower's width at a height."""
    return 4.95 - LEAN * (z - ONE) / (BRIDGE - ONE)


def tower(m):
    """Plates from the ship's side to the bridge, drawn in towards the top; behind them on either side a bracket that runs out under the wing."""
    marine.house(m, TOWER, ONE - .06, BRIDGE - ONE - .06, {1: LEAN, 7: LEAN, 2: .25, 6: .25, 3: .1, 5: .1, 4: .1}, {k: [] for k in range(8)}, WHITE, STEEL, edge=.03)
    curve = wound(marine.soft_corners(np.array([(8.55, 5.4), (8.55, 9.9), (6.4, 9.9), (6.6, 9.45), (7.7, 8.7)]), (0, 0, 0, .1, 1.2), 5))
    for s in (-1, 1):
        q, t = fill(curve)
        for off, way in ((0., 1), (-.09, -1)):
            p = np.stack([s * (_skin(q[:, 1]) + off), q[:, 0], q[:, 1]], -1)
            m.put("steel", p, t[:, ::s * way], np.tile((s * way * 1., 0, 0), (len(p), 1)), q, tint=WHITE)
        rim = np.stack([s * (_skin(curve[:, 1]) - .045), curve[:, 0], curve[:, 1]], -1)
        marine.trim(m, "steel", [(-.01, -.07), (.03, -.07), (.03, .07), (-.01, .07)], rim, closed=True, up=(s, 0, 0), sharp=40, tint=WHITE)
    for s, at in sides(m, ((4.97, 8.5), 2.1), ONE):
        with m.at(0, 0, 0, tip=np.degrees(np.arctan(LEAN / (BRIDGE - ONE)))):
            own.door(m, at(9.5), .12)
            form.port(m, at(9.6), 3.9, .17, WHITE, "steel", "lamp")
    with m.along((-4.95, 8.5), (4.95, 8.5), ONE):
        for x in (1.3, 8.6):
            own.door(m, x, .1), lamp(m, x + (.8 if x < 5 else -.8), 2.1)
    for a, b in (((3.5, 11.75), (1.3, 12.35)), ((-1.3, 12.35), (-3.5, 11.75))):
        with m.along(a, b, TWO + .3):
            form.port(m, 1.14, 1.35, .17, WHITE, "steel", "lamp")


def upper(m):
    """The deck on those houses, its rails, lockers and rafts, and the house on it with the radio gear and the fans."""
    z = TWO + .04
    marine.slab(m, "nonskid", np.array([(-2.45, -5.4), (2.45, -5.4), (2.45, 8.6), (-2.45, 8.6)]), z, .1, .012, tint=DECK)
    marine.slab(m, "nonskid", marine.soft_corners(np.array([(-3.6, 11.), (3.6, 11.), (3.6, 15.), (2.9, 16.05), (-2.9, 16.05), (-3.6, 15.)]), (0, 0, .3, .3, .3, .3), 2), TWO + .3, .1, .012, tint=DECK)
    marine.railing(m, [(-2.38, -.5, z), (-2.38, -5.3, z), (2.38, -5.3, z), (2.38, -.5, z)], 1.02, 2, 1.3, .02, tint=WHITE, stuff="steel")
    marine.railing(m, [(3.5, 11.9, TWO + .3), (3.5, 14.95, TWO + .3), (2.85, 15.93, TWO + .3), (-2.85, 15.93, TWO + .3), (-3.5, 14.95, TWO + .3), (-3.5, 11.9, TWO + .3)], 1.02, 2, 1.3, .02, tint=WHITE, stuff="steel")
    marine.house(m, UPPER, z - .02, BRIDGE - z - .05, 0, {0: [], 1: [], 2: None, 3: []}, WHITE, STEEL, edge=.03)
    for s, at in sides(m, ((2.32, -.35), 8.9), z):
        _louvre(m, at(1.1), .5, 1.3, 1.5), own.door(m, at(4.4), .1), pane(m, at(6.2), 1.2), _weep(m, 6.), lamp(m, at(3.4), 2.05)
        box(m, "steel", (at(-3.3) - .75, -.62, .05), (at(-3.3) + .75, -.12, .95), .03, hide="b", tint=WHITE)
    for s in (-1, 1):                                                              # what they left up here
        box(m, "steel", (s * 1.5 - .35, 13.2, TWO + .3), (s * 1.5 + .35, 13.8, TWO + .85), .03, hide="b", tint=RED if s > 0 else GREY)
    marine.pipe(m, [(0, 15.4, TWO + .3), (0, 15.4, TWO + 1.9)], .03, "steel", tint=WHITE), tube(m, "steel", [(.16 * np.cos(a), 15.4, TWO + 2.06 + .16 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)], .02, 5, tint="charcoal")
    with m.along((-2.32, -.35), (2.32, -.35), z):
        marine.ladder(m, (.5, -.12, 0), (.5, -.12, BRIDGE - z), .42, tint="white", stuff="steel", hooks=.9), _louvre(m, 2.3, .6, 1.2, 1.2)


def bridge(m):
    """The bridge deck: narrow aft, out to her full width in two wings, a breast-high bulwark round them, rails behind."""
    way = [(-2.34, -.6), (2.34, -.6), (2.34, 2.), *WINGS, (-2.34, 2.)]
    marine.slab(m, "nonskid", form.grow(np.array(way), -.035), BRIDGE, .12, .012, tint=DECK)
    edge = np.array([(4.42, 6.5), *marine.soft_corners(np.array(WINGS)[:, :2] * (1, 1), (0, .25, .1, .1, .1, .1, .1, .1, .25, 0), 3)[1:-1], (-4.42, 6.5)])
    foot = BRIDGE - .12
    out = np.insert(edge, 2, foot, 1), np.insert(edge, 2, BRIDGE + 1.34, 1)
    run = np.append(0, np.cumsum(np.linalg.norm(np.diff(edge, axis=0), axis=1)))
    uv = lambda p: np.stack([np.broadcast_to(run, p.shape[:2]), p[..., 2]], -1)
    net = np.stack(out)
    m.grid(STEEL, net, uv=uv(net), tint=WHITE)
    grown = form.grow(np.array([*edge, (-4.42, 6.4), (4.42, 6.4)]), -.06)[:len(edge)]
    net = np.stack([np.insert(grown, 2, BRIDGE, 1), np.insert(grown, 2, BRIDGE + 1.34, 1)])
    m.grid("steel", net[:, ::-1], uv=uv(net)[:, ::-1], tint=WHITE)
    marine.trim(m, "steel", [(-.05, 0), (.06, 0), (.07, .025), (.05, .05), (-.05, .05)], np.insert((edge + grown) / 2, 2, BRIDGE + 1.33, 1), tint=WHITE)
    for k, way_ in ((0, 1), (-1, -1)):                                                 # the after ends of the bulwark
        q = [(*edge[k], foot), (*grown[k], foot), (*grown[k], BRIDGE + 1.34), (*edge[k], BRIDGE + 1.34)]
        m.quads("steel", [q[::-way_]], tint=WHITE)
    for s in (-1, 1):
        path = [(s * 4.4, 6.42, BRIDGE), (s * 2.28, 1.98, BRIDGE), (s * 2.28, -.52, BRIDGE), (s * .25, -.52, BRIDGE)] if s > 0 else [(-4.4, 6.42, BRIDGE), (-2.28, 1.98, BRIDGE), (-2.28, -.52, BRIDGE), (-2.1, -.52, BRIDGE)]
        marine.railing(m, path, 1.05, 2, 1.25, .02, tint=WHITE, stuff="steel")
        marine.whip(m, s * 4.25, 10.5, BRIDGE + 1.3, 9.4, 1.), box(m, "steel", (s * 4.25 - .13, 10.35, BRIDGE + .85), (s * 4.25 + .13, 10.62, BRIDGE + 1.3), .02, tint=GREY)
        _searchlight(m, s * 4.05, 7.2, BRIDGE + .2, -70 * s, .8)
        lathe(m, "steel", [(.14, 0), (.1, .05), (.1, 1.15), (.19, 1.2), (.19, 1.34), (.1, 1.42), (0, 1.43)], s * 3.6, 9.3, BRIDGE, 12, tint=GREY)
        form.light(m, s * 4.3, 7.0, BRIDGE - .1, "green" if s > 0 else "red")
        with m.along((4.5, 6.9), (4.5, 9.6), BRIDGE) if s > 0 else m.along((-4.5, 9.6), (-4.5, 6.9), BRIDGE):     # her name on cloth, laced to the wing
            box(m, "canvas", (.1, -.03, .2), (2.6, -.01, 1.0), 0, tint=BLUE)
            letters.flat(m, "paint", [("white", letters.moved(letters.lay("CENTINELA", "block", .26, space=.08), 1.55, .48))], -.036), own.arms(m, .42, .6, .24, -.036)


def pilothouse(m):
    """Windows all round, each in its own frame with white steel between, a door on either side, wipers, a brow."""
    sill, head = 1.3, 2.14
    one = lambda a, b: (sill, head, a, b, 1)
    side = [one(.245, .385), one(.775, .895)]
    walls = {0: [one(.08, .22), one(.78, .92)], 1: side, 7: [one(1 - f[3], 1 - f[2]) for f in side], 2: [one(.14, .86)], 6: [one(.14, .86)], 3: [one(.09, .91)], 5: [one(.09, .91)], 4: [one(.08, .92)]}
    marine.house(m, PILOT, BRIDGE, ROOF - BRIDGE, 0, walls, WHITE, "steel", "glass", INK, .06, .03, .09, floor=("tread", "charcoal"))
    for s, at in sides(m, ((2.29, 4.77), 4.73), BRIDGE):
        own.door(m, at(7.66), .08, WHITE, h=1.85, w=.66), pane(m, at(7.66), 1.25, .34, .5, ("work",))
        marine.lifebuoy(m, at(5.35), 1.25, -.03, .34)
    for a, b in zip(PILOT[2:6], PILOT[3:7]):
        with m.along(a, b, BRIDGE):
            far = float(np.hypot(*(b - a)))
            marine.pipe(m, [(far * .5, -.05, 2.2), (far * .38, -.06, 1.45)], .011, "steel", tint="black")
    with m.along(PILOT[0], PILOT[1], BRIDGE):
        own.hosebox(m, 1.5, .4)


def inside(m):
    """What one sees through the glass: a desk of screens along the front, a wheel no bigger than a plate, two chairs, a chart table, a lamp."""
    z = BRIDGE + .01
    box(m, "gloss", (-1.45, 9.25, z), (1.45, 9.85, z + .95), .04, hide="b", tint="#59646a")
    for k, tint in enumerate(("#1d5f78", "#2c7a4a", "#8a6a1e", "#1d5f78")):
        with m.at(-1.05 + .7 * k, 9.45, z + .96, tip=22):
            box(m, "gloss", (-.28, 0, 0), (.28, .04, .34), .01, tint="charcoal"), m.quads("led", [[(-.25, -.004, .04), (.25, -.004, .04), (.25, -.004, .3), (-.25, -.004, .3)]], tint=tint)
    marine.helm(m, 0, 9.2, z, .9, "#59646a", stand=False)
    m.quads("lamp", [[(-.3, 7.3, ROOF - .05), (-.3, 7.5, ROOF - .05), (.3, 7.5, ROOF - .05), (.3, 7.3, ROOF - .05)]], tint="#ffd9b0")
    for x in (-1.35, 1.35):
        things.captain(m, x, 8.5, z, "#2b3a4a", WHITE)
    box(m, "gloss", (-2.2, 5.2, z), (-1.5, 7.1, z + .95), .02, hide="b", tint=form.WOOD), box(m, "canvas", (-2.15, 5.4, z + .95), (-1.6, 6.9, z + .958), 0, tint="#dfe6d8")
    box(m, "gloss", (.9, 4.9, z), (2.2, 5.5, z + 1.7), .02, hide="b", tint="#59646a")
    m.quads("led", [[(1.0, 5.505, z + 1.1 + .2 * k), (2.1, 5.505, z + 1.1 + .2 * k), (2.1, 5.505, z + 1.16 + .2 * k), (1.0, 5.505, z + 1.16 + .2 * k)][::-1] for k in range(3)], tint="#58c48a")


def roof(m):
    """The pilothouse's top: a brow over the front windows, rails, two searchlights, the compass, a box of flares, a whip."""
    marine.roof(m, PILOT, ROOF, .22, .22, .09, .03, WHITE, None, "steel", .6)
    z = ROOF + .1
    marine.railing(m, [(1.0, 9.9, z), (2.15, 9.3, z), (2.15, 5.1, z), (.8, 4.95, z)], .9, 1, 1.2, .018, tint=WHITE, stuff="steel")
    marine.railing(m, [(-.8, 4.95, z), (-2.15, 5.1, z), (-2.15, 9.3, z), (-1.0, 9.9, z)], .9, 1, 1.2, .018, tint=WHITE, stuff="steel")
    for s in (-1, 1):
        _searchlight(m, s * 1.45, 9.35, z, -12 * s)
    lathe(m, "steel", [(.16, 0), (.12, .05), (.12, .95), (.2, 1.0), (.2, 1.15), (.12, 1.32), (0, 1.38)], 0, 9.2, z, 14, tint=WHITE)
    box(m, "steel", (-1.9, 5.3, z), (-1.2, 5.9, z + .8), .03, hide="b", tint=GREY), marine.whip(m, 1.7, 6.4, z, 1.6, 2), marine.dome(m, 1.3, 7.6, z, .38)
    marine.pipe(m, [(0, 10.6, z - .02), (0, 10.75, z + .95)], .03, tint="white"), form.light(m, 0, 10.75, z + .95)
    _cannon(m, -.9, 7.7, z)


def _louvre(m, x, z, w=.6, high=.75):
    """A vent in a wall: a frame, slats, black behind, and what has dripped off it."""
    box(m, "steel", (x - w / 2, -.05, z), (x + w / 2, 0, z + high), .008, hide="f", tint=WHITE)
    m.quads("rubber", [[(x - w / 2 + .05, -.052, z + .05), (x + w / 2 - .05, -.052, z + .05), (x + w / 2 - .05, -.052, z + high - .05), (x - w / 2 + .05, -.052, z + high - .05)]], tint="#15181a")
    for v in np.arange(z + .08, z + high - .08, .08):
        box(m, "steel", (x - w / 2 + .03, -.09, v), (x + w / 2 - .03, -.055, v + .045), .002, tint=WHITE)
    wear.stain(m, "rustrun", x - w * .3, z, .1, .6, .5), wear.stain(m, "drip", x + w * .2, z, .2, .5, .4)


def _pipes(m, far):
    """A pipe along the wall near its head, a cable tray under it."""
    marine.pipe(m, [(.1, -.06, 2.3), (far - .1, -.06, 2.3)], .035, "steel", tint=WHITE), marine.pipe(m, [(.1, -.05, 2.18), (far - .1, -.05, 2.18)], .02, "steel", tint=RED)


def _weep(m, far):
    """What the pipes and the deck above have let run down a wall in twenty years."""
    for x in np.arange(.5, far - .3, 1.15):
        if m.chance(.7):
            wear.stain(m, m.pick(("rustrun", "drip", "drip")), x + m.rnd(-.3, .3), m.pick((2.28, 2.15)), m.rnd(.06, .16), m.rnd(.3, .9), m.rnd(.3, .6))
    wear.patches(m, "chips", .1, far - .1, .0, .3, .2, low=1.)


def _searchlight(m, x, y, z, turn, size=1.):
    with m.at(x, y, z, turn, size=size):
        lathe(m, "steel", [(.14, 0), (.14, .03), (.05, .05), (.05, 1.0)], seg=10, tint=GREY)
        with m.at(0, -.25, 1.2, tip=-84):
            lathe(m, "steel", [(0, 0), (.18, .03), (.24, .14), (.24, .5), (.2, .5), (.2, .46)], seg=18, limit=50, tint=GREY), lathe(m, "chrome", [(.22, .47), (0, .42)], seg=18, tint="silver")


def _cannon(m, x, y, z):
    """The water cannon that she uses on pirates and, on the last Sunday in May, on children."""
    with m.at(x, y, z, turn=15):
        lathe(m, "steel", [(.2, 0), (.2, .05), (.1, .08), (.1, .7), (.16, .72), (.16, .84), (0, .86)], seg=12, tint=RED)
        tube(m, "steel", [(0, -.35, .95), (0, .2, 1.0), (0, 1.0, 1.28), (0, 1.25, 1.37)], np.array([.1, .1, .065, .08]), 10, tint=RED)
        fit = [(.17 * np.cos(a), -.42, .95 + .17 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
        tube(m, "steel", fit, .014, 5, tint="black")


def funnel(m):
    """A square funnel whose after side leans forward, a black top, the arms on both sides, two bent pipes."""
    z, mid = TWO + .04, -2.18
    ring = lambda k, grow=0.: (k, 1.62 + grow - .055 * k, 1.58 + grow - .125 * k, mid + .083 * k, 7.)
    k = 4.72
    with m.at(0, 0, z):
        marine.pod(m, STEEL, [ring(0), ring(1.4), ring(2.8), ring(4.25)], 32, lids=False, tint=WHITE)
        marine.pod(m, "steel", [ring(4.25, -.01), ring(4.25, .012), ring(4.27, .012), ring(4.93, .012), ring(4.95, -.08), ring(4.7, -.1)], 32, lids=False, tint="#1a1b1c")
        marine.slab(m, "steel", rounded(2.6, 1.85, .3, 3, 0, mid + .083 * k), k, .03, .005, under=False, tint="#1a1b1c")
        for x in (-.55, .55):
            tube(m, "rust", [(x, -1.7, 4.6), (x, -1.7, 5.15), (x, -1.9, 5.5), (x, -2.3, 5.62), (x, -2.55, 5.62)], .2, 12), lathe(m, "steel", [(.14, 4.7), (.14, 5.2), (.24, 5.22), (.24, 5.3), (0, 5.42)], x * .9, -1.2, 0, 12, tint=GREY)
        for s in (-1, 1):
            face = lambda y, v: (s * (1.632 - .055 * v), mid + .083 * v + y, v)
            a, b = np.array(face(-.9, 2.6)), np.array(face(.9, 2.6))
            with m.along(a[:2], b[:2], 0) if s > 0 else m.along(b[:2], a[:2], 0), m.at(0, 0, 2.6, tip=3.2):
                own.arms(m, .9, 0, .62, -.02)
            with m.along(a[:2], b[:2], 0) if s > 0 else m.along(b[:2], a[:2], 0), m.at(0, 0, 4.2, tip=3.2):
                for x in (.3, 1.0, 1.5):
                    wear.stain(m, "soot", x, .0, .5, m.rnd(.6, 1.3), .6, -.016)
                wear.stain(m, "rustrun", .2, -1.4, .1, 1.4, .6, -.016)
    for s in (-1, 1):
        own.mushroom(m, s * 1.95, -4.6, z, 1.0, .28)


def mast(m):
    """A plated mast behind the pilothouse, rungs up its front; on it a platform with two radars, a pole with a yard, and a spar aft for the signal halyards."""
    ring = lambda z, half, wide, y: (z, wide, half, y, 3.)
    marine.pod(m, STEEL, [ring(BRIDGE, .95, .44, 4.0), ring(11.2, .74, .42, 4.16), ring(12.3, .6, .39, 4.3), ring(15., .5, .34, 4.1), ring(18.4, .41, .29, 3.92)], 22, lids=False, tint=WHITE)
    z = 18.45
    marine.slab(m, "steel", marine.soft_corners(np.array([(-1.25, 1.6), (1.25, 1.6), (1.25, 4.9), (.7, 5.7), (-.7, 5.7), (-1.25, 4.9)]), .15, 2), z + .1, .1, .012, tint=GREY)
    for s in (-1, 1):
        for y in (2.1, 5.1):
            form.beam(m, "steel", (s * .2, 3.95, z - .9), (s * 1.0, y, z), .08, .1, tint=WHITE, vary=0)
    marine.railing(m, [(.65, 5.62, z + .1), (1.18, 4.86, z + .1), (1.18, 1.68, z + .1), (-1.18, 1.68, z + .1), (-1.18, 4.86, z + .1), (-.65, 5.62, z + .1)], 1.05, 2, 1.1, .018, tint=WHITE, stuff="steel")
    for y, high, wide, turn in ((3.3, 1.95, 2.3, 35), (4.85, 1.35, 1.9, -25)):
        for s in (-1, 1):
            rod(m, "steel", (s * .28, y, z + .1), (s * .2, y, z + high), .035, 6, tint=WHITE)
        box(m, "steel", (-.32, y - .3, z + high - .06), (.32, y + .3, z + high), .01, tint=GREY), marine.radar(m, 0, y, z + high, wide, turn)
    for v in np.arange(BRIDGE + 1.6, 18.2, .32):
        y = np.interp(v, (12.3, 15., 18.4), (4.9, 4.6, 4.33))
        box(m, "steel", (-.2, y, v), (.2, y + .09, v + .025), .004, tint=WHITE)
    pole(m, z)
    for v, y, kind in ((13.6, 4.75, "white"), (15.5, 4.56, "white"), (17., 4.42, "red")):
        box(m, "steel", (-.16, y - .05, v), (.16, y + .45, v + .03), .006, tint=WHITE), form.light(m, 0, y + .32, v + .03, kind)
    for s in (-1, 1):
        with m.at(s * .36, 4.45, 14.7, tip=-88, turn=-s * 24):
            lathe(m, "steel", [(0, 0), (.06, .0), (.07, .12), (.1, .2), (.2, .34), (.185, .34), (.05, .18)], seg=14, limit=50, tint=GREY)
        tube(m, "steel", [(s * .2, 3.15, BRIDGE), (s * .18, 3.68, 12.3), (s * .15, 3.58, 15.), (s * .12, 3.49, 18.4)], .022, 5, tint=GREY)


def pole(m, z):
    """The thin top of her mast, the yard across it, the spar that reaches aft, flags on their way up."""
    tube(m, "steel", [(0, 2.1, z + .1), (0, 1.98, 20.6), (0, 1.84, 22.9)], np.array([.11, .09, .05]), 10, tint=WHITE)
    form.beam(m, "steel", (-1.9, 1.9, 21.9), (1.9, 1.9, 21.9), .07, .09, tint=WHITE, vary=0), form.beam(m, "steel", (0, 2.0, 19.95), (0, -.5, 20.05), .08, .1, tint=WHITE, vary=0)
    rod(m, "steel", (0, 1.75, z + .15), (0, .3, 19.98), .03, 6, tint=WHITE)
    for s in (-1, 1):
        marine.whip(m, s * 1.8, 1.9, 21.95, 1.5, 1), marine.dome(m, s * 1.1, 1.9, 21.95, .2)
        marine.line(m, (s * 1.75, 1.85, 21.85), (s * 2.25, -.4, BRIDGE + 1.), .007, stuff="steel", tint="silver")
    form.light(m, 0, 1.84, 22.88, "red"), marine.line(m, (0, -.45, 20.), (.4, -.45, BRIDGE + 1.), .007, stuff="steel", tint="silver"), marine.line(m, (0, 1.9, 22.3), (0, 31.5, 10.3), .009, stuff="steel", tint="silver")
    signs_more.bunting(m, (1.5, 1.6, 19.9), (2.2, -.3, BRIDGE + 1.2), .05, size=.42, signals=True)


def boats(m):
    """Two orange boats in cradles on either side of the house, one of them under her sheet."""
    own.boat(m, 3.75, 3.6, ONE, 1), own.boat(m, -3.75, 3.6, ONE, -1, True)


def ends(m):
    """The after wall of the houses, where the crew has put up a hoop."""
    with m.along((-2.24, -5.2), (2.24, -5.2), ONE):
        steel_more.roller(m, 1.5, 0, 2.1, 2.1, tint=WHITE, rail=GREY, age=.3, dents=.25)
        own.door(m, 3.5), marine.lifebuoy(m, .3, 1.5, 0, .32)
        lamps.floodlight(m, 2.9, -.02, 2.35, .3, 40), lamps.floodlight(m, .3, -.02, 2.35, .3, 40, lights=False)
        letters.flat(m, "paint", [(RED, letters.moved(letters.lay("KEEP CLEAR", "block", .13), 3.5, 2.1))], -.012)
    with m.along((-2.45, -5.4), (2.45, -5.4), TWO):
        games.hoop_board(m, 2.45, .55, -.05, w=.95)
    machines.wind_sock(m, 2.1, -5.1, TWO + .05, 235, 2.6)
