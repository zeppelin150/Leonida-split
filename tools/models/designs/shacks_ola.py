"""LA OLA: a boatman sawed his boat in half and turned the back half over. Its bottom is the roof, its stern looks down the alley, rudder in the air.

The hull is lofted board by board from `half_hull`; everything under it is an ordinary wall. The door has a lean-to of its own beside the boat.
"""
import math

import numpy as np

from parts import animals, cloth, marine_more, props, roofs
from parts.doors import Door
from parts.windows import Window
from shop.letters import flat, lay, moved, raised, shapes
from shop.outline import clip
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from . import shacks_fruit as fruit
from . import shacks_kitchen as kitchen
from . import shacks_shells as shells
from . import shacks_things as things
from .shacks_base import DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, boards, curve, deck, step, wall

LEFT, RIGHT, BACK, EAVE = 3.85, -3.45, -3.05, 2.58
SHEER, STERN, CUT, KEEL = 2.95, 1.62, -3.3, -.76                  # the gunwales, which lie on the walls; the transom; where the saw went through; the keel's place
HULL = ("turquoise", "white", "white", "white", "navy", "oxblood", "oxblood", "oxblood", "oxblood")
WATER, CORAL, MENU = "#2e9fa3", "#ee6346", (("CONCH SALAD", "9"), ("DORADO", "13"), ("TOSTONES", "4"), ("CAMARONES", "12"), ("CEVICHE", "10"), ("CERVEZA", "4"), ("COCO FRIO", "5"))


def draw(m):
    deck(m, RIGHT, LEFT, BACK, run="x", age=.7, rim=WATER)
    step(m, .8, 2.)
    shell(m)
    front(m)
    boat(m)
    transom(m)
    stern_gear(m)
    lean_to(m)
    on_the_deck(m)
    behind(m)


# the boat -----------------------------------------------------------------------------------------------------

def half_hull(t, n):
    """One side of the hull, t from 0 at the transom to 1 at the cut: n + 1 places from the gunwale over the bilge to the keel, as (out, up)."""
    swell, a = math.sin(t * math.pi / 2), np.linspace(0, math.pi / 2, n + 1)
    return np.stack([(2.44 + .42 * swell) * np.cos(a) ** .7, (1.2 + .32 * swell) * np.sin(a) ** .84], -1)


def boat(m, spans=7):
    """Nine lapped boards a side, each standing proud of the next, painted as they were when this was under water."""
    n, ts = len(HULL), np.linspace(1, 0, spans + 1)
    net = np.stack([half_hull(t, n) for t in ts], 1)                                        # board, station, (out, up)
    way = np.gradient(net, axis=0)
    out = np.stack([way[..., 1], -way[..., 0]], -1)
    out /= np.linalg.norm(out, axis=-1)[..., None]
    for side in (1, -1):
        place = lambda p: np.stack([KEEL + side * p[..., 0], np.broadcast_to(CUT + (STERN - CUT) * (1 - ts), p.shape[:-1]), SHEER + p[..., 1]], -1)[:, ::side]
        for k, paint in enumerate(HULL):
            foot, head, inner = net[k] + out[k] * .03, net[k + 1] + out[k + 1] * .006, net[k] - out[k] * .01
            m.grid("paint", place(np.stack([foot, head])), None, tint=paint, vary=.05)
            m.grid("paint", place(np.stack([inner, foot])), None, tint=paint)
            if m.chance(.75):
                bare = place(np.stack([foot, head]) + np.stack([out[k], out[k + 1]]) * .0018)
                fade = np.clip(m.dice.normal(.5, .09, bare.shape[:2]), 0, .78)
                m.grid("chips", bare, None, np.stack([bare[..., 1] + k, bare[..., 2] * 1.1], -1), fade=fade.ravel())
        rail = net[0] + out[0] * .035
        tube(m, "gloss", place(rail[None])[0], .05, 6, tint="navy")
    ring = np.concatenate([[(KEEL + s * x, CUT + (STERN - CUT) * (1 - t)) for t, (x, _) in zip(ts[::s], net[0][::s])] for s in (1, -1)])
    floor(m, "dark", ring, SHEER - .012, flip=True)
    spine = net[-1][:, 1]
    beam(m, "paint", (KEEL, CUT, SHEER + spine[0] + .05), (KEEL, STERN, SHEER + spine[-1] + .05), .11, .14, bevel=.01, tint="oxblood")


def transom(m):
    """The flat stern: six boards, the old name upside down where she always had it, and the new one the right way up over it."""
    half = half_hull(0, 14)
    line = np.concatenate([half * (-1, 1), half[-2::-1]])[::-1] + (0, SHEER)
    with m.along((KEEL, STERN), (KEEL - 1, STERN)):
        for k in range(6):
            z0, z1 = SHEER + 1.2 * k / 6, SHEER + 1.2 * (k + 1) / 6
            board = clip(np.array([(-9, z0 + .002), (9, z0 + .002), (9, z1 - .002), (-9, z1 - .002)]), line)
            plate(m, "paint", board, .05, y=-.05 - m.rnd(0, .003), tint="white", vary=.05)
        rim = np.stack([line[:, 0], np.full(len(line), -.03), line[:, 1]], -1)
        tube(m, "gloss", rim, .045, 6, tint="turquoise")
        beam(m, "gloss", (-2.44, -.04, SHEER - .01), (2.44, -.04, SHEER - .01), .07, .09, bevel=.01, tint="navy")
        for text, x in (("MARGOT", 1.02), ("KEY HUESO", -1.02)):          # from outside, her name begins at the right now
            flat(m, "wallpaint", [("slate", moved(lay(text, "roman", fit=(1.05, .15), fine=.03), x, SHEER + .9, 180))], -.0548, fade=.9)
        flat(m, "paint", [(paint, [[(q * (-s * .82, .66) + (s * 1.66, SHEER + .05))[::-s] for q in word] for s in (-1, 1) for word in letters]) for paint, letters in shapes(WAVE)], -.055)
        new = lay("LA OLA", "marker", fit=(2.5, .66), space=.03, fine=.02)
        flat(m, "paint", [("turquoise", moved(new, .05, SHEER + .39))], -.0575)
        raised(m, "gloss", moved(new, 0, SHEER + .43), .04, -.0575, "navy", edge="#142135", loose=.6)
        for s, glow in ((-1, "#3cff7a"), (1, "#ff3a2c")):                # her running lights, red to port and green to starboard, upside down like her
            with m.at(s * 2.16, -.07, SHEER + .2):
                box(m, "brass", (-.06, -.05, -.09), (.06, 0, .09), bevel=.01, tint="gold")
                lathe(m, "lamp", [(0, -.05), (.045, -.05), (.05, 0), (.045, .05), (0, .05)], 0, -.07, 0, 8, limit=60, tint=glow)


def stern_gear(m):
    """Keel, propeller and rudder, all standing in the air now."""
    top = SHEER + 1.52
    with m.at(KEEL, 0, 0, turn=90):                                       # here x runs towards the alley, and y away to the left of whoever looks from it
        plate(m, "paint", [(-1.9, top - .06), (1.05, top - .24), (1.12, top + .2), (.5, top + .24)], .08, y=-.04, tint="oxblood", vary=.05)
        blade = curve([(1.72, SHEER + .78), (2.0, SHEER + .95), (2.22, top + .05), (2.2, top + .46), (1.9, top + .58), (1.72, top + .5)], 14)
        plate(m, "paint", np.concatenate([blade, [(1.72, SHEER + .78)]])[:-1], .06, y=-.03, tint="oxblood", vary=.05)
        for z in (SHEER + .98, SHEER + 1.14):
            box(m, "brass", (1.6, -.045, z - .03), (1.84, .045, z + .03), bevel=.006, tint="gold")
        beam(m, "paint", (1.66, 0, SHEER + .8), (1.66, 0, top + .1), .07, .07, bevel=.01, tint="oxblood")
    with m.at(KEEL, 1.24, top + .0):
        rod(m, "brass", (0, -.14, 0), (0, .2, 0), .035, 8, tint="gold")
        for k in range(3):
            with m.at(lean=k * 120 + 20), m.at(0, .1, 0, turn=28):
                plate(m, "brass", curve([(-.03, .02), (-.11, .14), (-.08, .28), (.04, .31), (.1, .2), (.04, .02)], 10), .014, y=-.007, tint="gold")


# the house under it -------------------------------------------------------------------------------------------

def shell(m):
    look = dict(tint=WATER, trim="white", age=.55)
    wall(m, (LEFT, BACK), (LEFT, FRONT), EAVE, things=[(1.2, 1.05, Window(.5, .5, "fixed", trim="white"))], **look)
    wall(m, (RIGHT, FRONT), (RIGHT, BACK), SHEER, **look)
    wall(m, (RIGHT, BACK), (LEFT, BACK), SHEER, EAVE, top=[(5.4, SHEER - .03)], things=[(6.1, 0, Door(.84, 2., "plank", "white", trim="navy"))], **look)
    for a, b, long, lift in (((LEFT, BACK), (LEFT, FRONT), 4.25, 0), ((RIGHT, FRONT), (RIGHT, BACK), 4.25, 0)):
        with m.along(a, b):
            waves(m, .12, long - .12, FLOOR + .02, .82)
    box(m, "paint", (RIGHT - .05, BACK - .02, SHEER - .03), (KEEL - 2.2, FRONT + .05, SHEER - .008), bevel=.004, tint="white")          # she is narrower at the stern than the house is
    sawn_end(m)


def sawn_end(m):
    """Where the saw went through: boarded up with what was left of her, the rib they sawed along, and what people ask about her most."""
    half, t = half_hull(1, 30), np.linspace(-1, 1, 27)
    x = half[0, 0] * (t + np.sin(t * math.pi / 2)) / 2                     # narrower boards towards the ends, where the hull falls away steeply
    left = (("bare", "white"), ("paint", "#e9e4d6"), ("paint", "#9fc9bd"), ("paint", "#d5d0c4"), ("paint", "#e9e4d6"), ("paint", "#dcc98f"))
    with m.along((KEEL - 2.9, CUT), (KEEL + 2.9, CUT)):
        behind_ = np.concatenate([half[::3] * (-.99, .99), half[-4::-3] * (.99, .99)])[::-1] + (2.9, SHEER)
        panel(m, "dark", behind_, [], .004, 9., upright=True, tint="charcoal")                        # one doesn't look into her through the joints
        boards(m, np.stack([x + 2.9, SHEER + .02 + np.interp(-np.abs(x), -half[:, 0], half[:, 1])], -1), SHEER - .011, [], lambda a: m.pick(left), age=.6)
        for text, wide, z in (("HER OTHER HALF", 3.1, 1.02), ("IS STILL FISHING", 3.7, .5)):
            flat(m, "wallpaint", [("navy", moved(lay(text, "marker", fit=(wide, .4), fine=.03), 2.9, SHEER + z, 1.5))], -.0275, fade=.985)
        rib = np.concatenate([half[::2] * (-1, 1), half[-3::-2]])
        tube(m, "bare", np.stack([rib[:, 0] + 2.9, np.full(len(rib), -.03), SHEER + rib[:, 1] + .01], -1), .05, 5, tint="tan")


def waves(m, x0, x1, z, size):
    """A row of breaking waves painted along the foot of a wall."""
    n = max(1, round((x1 - x0) / size / .86))
    long = (x1 - x0) / n
    for k in range(n):
        for j, (paint, letters) in enumerate(shapes(WAVE)):
            at = [[np.stack([x0 + (k + .5 + q[:, 0]) * long, z + q[:, 1] * size], -1) for q in word] for word in letters]
            flat(m, "wallpaint", [(paint, at)], -.0245 - .0012 * j, fade=.93)


WAVE = ("navy 0 0 0 0 100 0 100 0 100 14 100 14 88 30 75 53 58 67 38 69 24 59 19 45 26 35 26 35 32 47 42 51 51 45 53 34 46 23 28 15 0 14 0 14;"
        "white 100 14 100 14 88 30 75 53 58 67 38 69 24 59 19 45 26 35 26 35 30 49 36 58 46 61 58 58 68 47 78 27 92 12 92 12;"
        "sky 62 8 62 8 90 8 90 8 78 20 70 36 62 46 62 46 64 30")


def front(m):
    hx, dx = LEFT - MIDDLE, LEFT - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.doorway, -2.45, -1.75, dict(paint=("white", "turquoise", "navy"))), (kitchen.pans, -1.55, -.55), (kitchen.fryer, -.4, .9, dict(hood="#a8a59a")), (kitchen.shelf, 1.1, 2.5, dict(rows=(kitchen.bottles, kitchen.tins, kitchen.plates), stuff="varnish"))],
              wall="#f3c3ae", dado=WATER, trim="white", top=("varnish", None), lamps=(kitchen.pendants(-1.4, .2, 1.7, tint="gold", r=.13),), goods=(_counter,), flap=_flap)
    door = Door(1.08, 2.04, "plank", CORAL, trim="white")
    wall(m, (LEFT, FRONT), (RIGHT, FRONT), EAVE, SHEER, top=[(LEFT - 1.88, SHEER - .04)], things=[(hx, SILL, u), (dx, 0, door)], tint=WATER, trim="white", age=.4)
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        waves(m, hx - w / 2 - .05, hx + w / 2 + .05, FLOOR + .02, .74)
        with m.at(dx, -.075, FLOOR + 1.52, tip=90):                      # her old porthole, let into the door
            lathe(m, "brass", [(.19, -.03), (.19, .02), (.14, .03), (.135, .0)], 0, 0, 0, 18, limit=50, tint="gold")
            lathe(m, "glass", [(.14, .006), (0, .006)], 0, 0, 0, 14, tint="#31505a")
        surfboard(m, 7.0, FLOOR + .03)


def _flap(m):
    """Her old hatch boards, hung under the stern and held up by two oars."""
    w, h = HATCH
    kitchen.raised(m, w, h, 86, kitchen.boarded(w, h - .1, lambda a: "#b98a52", "white", age=.3, wide=.3), props="none")
    for s in (-1, 1):
        marine_more.oar(m, (s * (w / 2 - .12), -.46, .0), (s * (w / 2 - .02), -1.2, h + .55), tint="tan", blade="turquoise")


def _counter(m):
    things.spread(m, [(-1.95, things.beer), (-1.5, things.boat, dict(turn=25, tint="turquoise")), (-1., things.sauces, dict(inks=("red", "#5f7a2a", "#e0a92c"))), (-.35, things.limes, dict(bowl="white")), (.3, things.board, dict(turn=6)),
                      (.95, things.cup, dict(tint="turquoise")), (1.5, things.eggs), (2., things.napkins)])


def surfboard(m, x, z):
    """A board that met a reef, with the menu on it."""
    long = 2.12
    t = np.linspace(0, 1, 15)
    half = .27 * np.sin(np.pi * t ** .86) ** .55
    line = np.concatenate([np.stack([half, t * long], -1), np.stack([-half, t * long], -1)[-2:0:-1]])
    with m.at(x, -.1, z, tip=3, lean=-1.5):
        plate(m, "gelcoat", line, .05, y=-.05, limit=50, tint="#f0e6c8")
        flat(m, "paint", [("coral", [[line * (.84, .96) + (0, .042), (line * (.76, .945) + (0, .058))[::-1]]])], -.0525)
        box(m, "varnish", (-.006, -.053, .1), (.006, -.05, long - .1), bevel=0, hide="f")
        with m.at(0, -.0545, 0):
            things.written(m, MENU, .36, 1.72, .06, .17, "marker", "navy", "red", y=0, stuff="paint")


def lean_to(m):
    """A bit of tin over the door, tucked in under the boat."""
    tin = roofs.Style("crimp", tint="#c4beb0", trim="white", under="haint", age=.8, open_=False)
    with m.at((LEFT + 1.75) / 2, (FRONT + .35 + BACK) / 2, turn=-90):
        roofs.shed(m, FRONT + .35 - BACK, LEFT - 1.75, EAVE, SHEER - .05, tin, over=.16, side=.15)


# around it ----------------------------------------------------------------------------------------------------

def keg(m, paint):
    """A beer keg with a round of rope sewn on it to sit on."""
    lathe(m, "chrome", [(.14, 0), (.165, .01), (.165, .06), (.18, .1), (.18, .24), (.19, .26), (.18, .28), (.18, .42), (.19, .44), (.18, .46), (.165, .6), (.165, .65), (.14, .66)], seg=12, limit=40, tint="silver")
    for r, z, hole in ((.15, .675, .12), (.1, .69, .07), (.045, .695, 0)):
        lathe(m, "rope", [(r + .03, z - .03), (r + .036, z), (r + .02, z + .025), (hole, z + .02)], seg=12, limit=60, tint=paint)


def on_the_deck(m):
    for x in (-2.56, -1.28, 0, 1.28):
        with m.at(x, 2.3 + m.rnd(-.05, .05), FLOOR):
            keg(m, m.pick(("sand", CORAL)))
    stops = (-3.85, -2.85, -1.85, -.85)
    for x in stops:                                                         # a rope rail on sawn-off piles
        lathe(m, "dock", [(.085, -.3), (.08, .78), (.07, .84), (0, .85)], x, 3.86, FLOOR, 8, limit=50)
        lathe(m, "rope", [(.076, .6), (.1, .62), (.1, .7), (.076, .72)], x, 3.86, FLOOR, 8, limit=60)
    for a, b in zip(stops, stops[1:]):
        for z in (.66, .36):
            t = np.linspace(0, 1, 7)
            tube(m, "rope", np.stack([a + (b - a) * t, np.full(7, 3.78), FLOOR + z - .2 * t * (1 - t)], -1), .016, 5, end="none")
    things.hurricane(m, stops[0], 3.86, FLOOR + 1.17, CORAL), things.hurricane(m, stops[3], 3.86, FLOOR + 1.17, WATER)
    animals.gull(m, stops[2], 3.86, FLOOR + .845, 155)
    props.prop(m, "barrel", -3.1, 2.85, FLOOR, 120, light=True)                   # the light one has a tear in its skin on one side
    lathe(m, "varnish", [(0, 0), (.44, 0), (.45, .015), (.44, .035), (0, .035)], -3.1, 2.85, FLOOR + props.top("barrel"), 16, limit=50)
    with m.at(-3.1, 2.85, FLOOR + props.top("barrel") + .035):
        things.boat(m, .03, -.17, 15, "turquoise"), things.beer(m, -.16, .06), things.beer(m, -.05, .2, "#23402a")
        with m.at(.22, .1, .0, turn=12):
            shells.conch(m, .22)
    for x, y, t in ((-3.45, 2.1, 12), (-2.35, 3.1, 75)):
        fruit.upturned(m, x, y, FLOOR, t, h=.42)
    marine_more.fishbox(m, 2.02, 1.62, FLOOR, turn=4, tint="turquoise", ice=True)


def behind(m):
    """Traps, an outboard on its stand that will be mended any day now, and her anchor."""
    for x, z, t in ((-2.9, 0, 4), (-2.02, 0, -5), (-2.5, .43, 8), (-1.14, 0, 3)):
        marine_more.trap(m, x, -3.6, FLOOR + z, turn=t, plain=True)
    with m.at(.55, -3.5, FLOOR):
        for s in (-1, 1):
            beam(m, "bare", (s * .3, -.28, 0), (s * .22, 0, .86), .06, .05, bevel=.004, tint="tan"), beam(m, "bare", (s * .3, .28, 0), (s * .22, 0, .86), .06, .05, bevel=.004, tint="tan")
        beam(m, "bare", (-.36, 0, .84), (.36, 0, .84), .06, .16, bevel=.005, tint="tan")
        marine_more.outboard(m, 0, 0, .9, tint="navy")
    with m.along((RIGHT, BACK), (LEFT, BACK)):
        for x, y, paint in ((2.95, -.07, "#f2c230"), (3.32, -.085, "#f2c230"), (3.62, -.07, CORAL)):
            oilskin(m, x, y, FLOOR + 1.72, paint)
        beam(m, "bare", (2.7, -.035, FLOOR + 1.75), (3.9, -.035, FLOOR + 1.75), .1, .025, up=(0, -1, 0), bevel=.004, tint="tan")
    anchor(m, 1.55, BACK - .34, FLOOR)
    props.prop(m, "bucket", 1.02, -3.72, FLOOR, turn=20, light=True)
    with m.along((RIGHT, FRONT), (RIGHT, BACK)):
        with m.at(.85, -.05, 2.05, tip=90):
            _ring(m)
        for k, paint in enumerate(("orange", "white", "red", "butter", "orange", "sky")):
            lathe(m, "plastic", [(0, -.14), (.05, -.12), (.07, -.02), (.05, .1), (0, .13)], 1.75 + .17 * (k % 3), -.1, 2.2 - .32 * (k // 3) - .05 * (k % 3), 8, limit=60, tint=paint)
        cloth.netting(m, (2.5, -.06, 2.3), (4., -.06, 2.25), 1.15, .05, .03, floats=None)


def anchor(m, x, y, z, high=1.34):
    """The anchor that came with her, leant on the wall. Nobody has moved it since."""
    iron = dict(tint="#7d5a48", vary=.12)
    with m.at(x, y, z, tip=-11, lean=7):
        rod(m, "rust", (0, 0, .07), (0, 0, high), .034, 7, taper=.75, **iron)
        tube(m, "rust", curve([(-.46, 0, .5), (-.34, 0, .24), (0, 0, .05), (.34, 0, .24), (.46, 0, .5)], 9), .034, 6, **iron)
        for s in (-1, 1):
            with m.at(s * .41, 0, .4, lean=s * 27):
                plate(m, "rust", [(-.014, -.15), (.014, -.15), (.014, .15), (-.014, .15)], .22, y=-.11, **iron)
            lathe(m, "rust", [(0, -.045), (.045, 0), (0, .045)], s * .5, 0, high - .16, 7, limit=80, **iron)
        rod(m, "rust", (-.5, 0, high - .16), (.5, 0, high - .16), .024, 6, **iron)
        a = np.linspace(0, 2 * math.pi, 10)
        tube(m, "rust", np.stack([.085 * np.sin(a), 0 * a, high + .07 - .085 * np.cos(a)], -1), .014, 5, end="none", **iron)


def oilskin(m, x, y, z, paint):
    """A yellow coat on a nail, stiff with salt."""
    shape = [(-.16, -.02), (-.25, -.5), (-.17, -.52), (-.155, -.3), (-.17, -.92), (0, -.95), (.17, -.9), (.155, -.3), (.18, -.5), (.25, -.47), (.16, -.02), (.05, .03), (-.05, .03)]
    with m.at(x, y, z, lean=m.rnd(-3, 3)):
        plate(m, "gelcoat", shape, .05, y=-.03, limit=60, tint=paint)
        beam(m, "gelcoat", (0, -.034, 0), (0, -.034, -.93), .03, .008, up=(0, -1, 0), bevel=0, hide="b", tint=paint, vary=.1)


def _ring(m, r=.34, fat=.075):
    """A lifebuoy, turned in four quarters so that they meet."""
    body = [(r + fat * math.cos(t), fat * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)]
    for k in range(4):
        lathe(m, "gelcoat", body, seg=5, limit=80, first=90 * k, sweep=90, tint=("white", "red")[k % 2])
