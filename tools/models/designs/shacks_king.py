"""CONCH KING, the first fry shack: a striped front sawn into a crown, a giant conch for its jewel, a gold throne to be photographed on.

Behind the show it is a red board kitchen with a tar roof, and under its back window lies the heap of shells that window has thrown out.
"""
import numpy as np

from parts import cloth, fittings, props, rooftop, roofs, rooms, yard_more
from parts.doors import Door
from parts.windows import Window
from shop.letters import flat, lay, moved, raised, shapes
from shop.solids import beam, box, lathe, panel, plate, rod, tube

from . import shacks_fruit as fruit
from . import shacks_kitchen as kitchen
from . import shacks_shells as shells
from . import shacks_things as things
from .shacks_base import DOOR, EDGE, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, boards, cut, deck, lean, step, wall

OUT = (0, -1, 0)
HALF, BACK = 3.75, -3.3
CROWN = [(0, 4.2), (.95, 3.62), (1.85, 4.6), (2.8, 3.9), (3.75, 4.9), (4.7, 3.9), (5.65, 4.6), (6.55, 3.62), (7.5, 4.2)]

# A conch as a sign painter does it, its mouth to the right: brown rim, tan back, pink lip, dark slit, and a crown because of the name.
CONCH = ("#6e4026 40 100 40 100 36 93 31 93 31 93 32 87 23 88 23 88 26 79 13 81 13 81 18 71 2 69 2 69 10 58 12 42 20 24 32 9 42 0 42 0 52 3 56 12 56 12 72 17 88 32 97 52 99 72 97 86 92 94 92 94 80 88 68 87 60 90 52 88 46 94;"
         "tan 40 95 40 95 38 89 34 89 34 89 35 83 28 83 28 83 29 76 20 76 20 76 22 68 10 65 10 65 15 56 16 42 23 26 33 13 41 5 41 5 47 10 47 30 49 52 54 70 60 84 52 84 46 89;"
         "#f0998f 53 8 53 8 70 21 85 35 93 53 95 71 93 83 90 89 90 89 80 83 68 82 61 80 55 66 51 50 50 30;"
         "#8f1f2a 53 13 53 13 58 26 63 44 69 60 78 75 78 75 67 75 58 62 54 46 52 28;"
         "#fbd9cf 72 30 72 30 82 43 88 58 89 76 89 76 84 62 78 47;"
         "#9a643a 16 60 16 60 27 64 39 66 51 61 51 61 39 63 28 60; #9a643a 18 42 18 42 28 46 38 47 47 44 47 44 38 43 28 41; #9a643a 25 26 25 26 33 30 40 31 46 29 46 29 40 27 33 25;"
         "#9a643a 23 74 23 74 33 74 47 79 47 79 34 71; #f6ead2 22 54 22 54 28 56 31 51 25 49; #f6ead2 24 37 24 37 30 39 33 34 28 33;"
         "gold/! 25 92 17 113 29 105 39 119 48 105 60 112 55 91 40 88; red/o 39 97 3.4 8; cream/o 17 114 3 7; cream/o 39 121 3.4 7; cream/o 61 113 3 7")


def stripe(a):
    """What a board of the front is painted, by where it stands along it."""
    return "red" if int(a / .5) % 2 == 0 else "cream"


def draw(m):
    deck(m, -HALF, HALF, BACK, tint=None, rim="royal", age=.55)
    step(m, 1.3, 2.2)
    shell(m)
    front(m)
    crown(m)
    _on_the_roof(m, lean(m, -HALF, HALF, BACK, 2.6, 3.08, roofs.Style("tar", "charcoal", "cream", age=.6, open_=False), front=FRONT - .3))
    for x in (-1.28, -2.56, 0, 1.28):
        with m.at(x, 2.3 + m.rnd(-.06, .06), FLOOR):
            _stool(m)
    on_the_deck(m)
    behind(m)


def _on_the_roof(m, corners, falls=6.5):
    """The pipe from the fryer, the tyre that lies on every roof, and a crown painted on the tar for those who come by seaplane."""
    with roofs.laid(m, corners):
        with m.at(5.85, 1.66, 0, turn=180, tip=falls):
            rooftop.stack(m, kind="cowl", slope=falls, on="tar", fall=1.6)
        with m.at(1.65, 2.2, 0, turn=20):
            props.prop(m, "tyre", 0, 0, 0, light=True)
    shape, ball = np.array([(0, 0), (2.5, 0), (2.8, 1.5), (1.9, .85), (1.25, 1.75), (.6, .85), (-.3, 1.5)]), np.array([(np.cos(a), np.sin(a)) for a in np.arange(8) * np.pi / 4]) * .15
    with roofs.laid(m, corners) as slope, m.at(tip=-90):
        at = (slope[:, 0].mean() - 1.45, 1.05)
        band = np.array([(-.03, .2), (2.53, .2), (2.58, .46), (-.08, .46)])
        flat(m, "wallpaint", [("gold", [[shape + at]]), ("red", [[band + at]]), ("cream", [[ball + shape[k] + at] for k in (2, 4, 6)])], -.0125, fade=.9)


def shell(m):
    """Three walls of old lapped boards behind the front."""
    look = dict(clad="lap", tint="red", trim="cream", age=.75)
    wall(m, (HALF, BACK), (HALF, FRONT - .02), 2.6, 3.16, **look)
    wall(m, (-HALF, FRONT - .02), (-HALF, BACK), 3.16, 2.6, **look)
    wall(m, (-HALF, BACK), (HALF, BACK), 2.6, things=[(1.9, .95, Window(1.1, .9, shutters="bahama", shade="royal", pitch=.06)), (5.3, 0, Door(.86, 2., "plank", "royal", trim="cream"))], **look)
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        words = lay("ALL HAIL|THE CONCH", "western", fit=(3.1, 1.15), lead=1.3, fine=.035)
        flat(m, "wallpaint", [("gold", moved(words, 2.33, 1.96)), ("cream", moved(words, 2.3, 2.))], -.0265, fade=.965)
    with m.along((HALF, BACK), (HALF, FRONT)), m.at(2.3, -.0265, 1.6, lean=-9):
        drawn = [(p, moved(q, z=-.97, size=1.94)) for p, q in shapes(CONCH)]
        flat(m, "wallpaint", drawn, 0, fade=.95)


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    """The striped wall with its crown, cut for the hatch and the door, whose flap is the piece that was sawn out."""
    hx, dx = HALF - MIDDLE, HALF - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.shelf, -2.5, -.95, dict(rows=(kitchen.plates, kitchen.tins, kitchen.bottles))), (kitchen.fryer, -.8, .75), (kitchen.chalk, .95, 1.6), (kitchen.fridge, 1.75, 2.5, dict(tint="sky"))],
              wall="butter", dado="red", trim="royal", top=("varnish", None), lamps=(kitchen.pendants(-1.2, 1.2, tint="royal"),), goods=(_counter,),
              flap=lambda m: kitchen.raised(m, w, h, 97, kitchen.boarded(w, h, lambda a: stripe(a + hx - w / 2), "royal")))
    door = Door(1.1, 2.04, "plank", "gold", trim="royal")
    holes = [cut(u, hx, FLOOR + SILL), cut(door, dx, FLOOR)]
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        boards(m, CROWN, FLOOR - .03, holes, stripe, wide=.25, back=True, age=.45)
        panel(m, "dark", [(0, FLOOR - .03), (2 * HALF, FLOOR - .03), (2 * HALF, 3.1), (0, 3.1)], holes, .004, 9., upright=True, tint=(.1, .09, .08))      # behind the joints
        for x, z, what in ((hx, FLOOR + SILL, u), (dx, FLOOR, door)):
            with m.at(x, -.02, z):
                what.draw(m)
        things.plank_menu(m, 7.08, 2.62, w=.74)
        things.poster(m, 1.83, 1.95, .5, .74, (("CONCH", "western", .14, "oxblood"), ("BLOWING", "western", .1, "oxblood"), ("sunday", "script", .1, "royal"), ("LOSER FRIES", "marker", .07, "slate")), lean=-2, edge="gold")


def _counter(m):
    things.spread(m, [(-1.95, things.napkins), (-1.6, things.sauces), (-1.05, things.boat, dict(turn=20)), (-.45, things.eggs), (.1, things.cup), (.22, things.cup, dict(tint="red", straw="white")),
                      (.75, things.boat, dict(turn=-35, tint="royal")), (1.3, things.beer), (1.95, things.tips)])
    with m.at(1.66, -.02, .004, turn=160):
        shells.conch(m, .26)


def crown(m):
    """What makes it a crown: gold along every edge, balls on the points, stones, the ribbon with the name, and the shell."""
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        for k, (a, b) in enumerate(zip(CROWN, CROWN[1:])):
            y = -.04 - .002 * (k % 2)                                        # every other strip laps over its neighbours
            beam(m, "gloss", (a[0], y, a[1] - .05), (b[0], y, b[1] - .05), .1, .026, up=OUT, bevel=.005, tint="gold", vary=.05)
        beam(m, "bare", (.01, .03, 3.45), (2 * HALF - .01, .03, 3.45), .09, .045, up=(0, 1, 0), bevel=0, tint="tan")
        for x, z in CROWN[::2]:
            lathe(m, "gloss", [(.03, -.06), (.05, -.03), (.03, 0), (.075, .05), (.1, .12), (.075, .19), (0, .215)], x, -.02, z, 10, limit=70, tint="gold")
        for (x, z), paint in zip(CROWN[::2], ("green", "royal", "red", "royal", "green")):
            _stone(m, min(max(x, .3), 7.2), z - .36, paint)
        for x in (1.85, 5.65):
            beam(m, "bare", (x, .05, 4.4), (x, 1.5, 3.05), .07, .07, bevel=.004, tint="tan")
        ribbon(m, 3.75, 3.68)
    with m.at(.0, FRONT + .34, 4.62, tip=-14), m.at(lean=-74), m.at(tip=-62):                    # its mouth to the alley, looking down a little
        shells.conch(m, 1.55, 2, deep="#d4605a", knobs=.09)
    for x in (-.3, .3):
        rod(m, "steel", (x, FRONT, 4.3), (x, FRONT + .3, 4.55), .02, 6, tint="charcoal")


def _stone(m, x, z, paint):
    """A jewel: a lozenge of painted wood in a gold one."""
    for size, y, tint in ((.15, -.03, "gold"), (.105, -.052, paint)):
        plate(m, "gloss", [(x, z - size * 1.35), (x + size, z), (x, z + size * 1.35), (x - size, z)], .024, y=y - .012, back=False, tint=tint)


def ribbon(m, x, z, w=6.5, h=.7):
    """A painted ribbon of boards with the name in letters as thick as your hand and lamps along its edges."""
    with m.at(x, -.075, z):
        for s in (-1, 1):
            plate(m, "gloss", [(s * a, b) for a, b in ((w / 2 - .5, -h / 2 - .16), (w / 2 + .32, -h / 2 - .16), (w / 2 + .1, -.16), (w / 2 + .32, h / 2 - .16), (w / 2 - .5, h / 2 - .16))[::s]], .03, y=.03, tint="navy")
        half = w / 2
        for k in range(3):
            a, b = -h / 2 + k * h / 3, -h / 2 + (k + 1) * h / 3 - .004
            box(m, "gloss", (-half, -.03, a), (half, 0, b), bevel=.004, cut=2.2, tint="royal", vary=.05)
        for s in (-1, 1):
            beam(m, "gloss", (-half, -.036, s * (h / 2 - .03)), (half, -.036, s * (h / 2 - .03)), .05, .016, up=OUT, bevel=.003, tint="gold")
        with m.at(0, -.03):
            _name(m)
        things.bulbs(m, [(u, s * (h / 2 - .03)) for s in (-1, 1) for u in np.linspace(-half + .15, half - .15, 12)], -.046)


def _name(m):
    words = lay("CONCH KING", "western", fit=(5.9, .44), fine=.02)
    raised(m, "gloss", words, .06, -.02, "cream", edge="oxblood", loose=.5)
    flat(m, "rustspots", [(None, words)], -.083, fade=lambda p: np.clip(.36 + m.dice.normal(0, .12, len(p)), 0, .62))


# the deck and the back ----------------------------------------------------------------------------------------

def _stool(m):
    """A sawn log with a round red seat, and a nail for your hat."""
    rooms.stool(m, 0, 0, .72, "wood", "red")


def on_the_deck(m):
    with m.at(3.42, 3.3, FLOOR, turn=28):                                     # in the corner, so that one still gets to the door
        throne(m)
    shells.along(m, (-3.85, EDGE - .16, FLOOR), (-.5, EDGE - .16, FLOOR), 6, .26, fine=0)
    yard_more.reel(m, -3.2, 3.05, FLOOR, r=.44, wide=.72, lying=True, cable=None, tint="tan", plain=True)
    with m.at(-3.2, 3.05, FLOOR + .74):
        things.boat(m, -.1, .05, 40), things.beer(m, .17, -.1), things.cup(m, .1, .2, "royal", "white")
    for x, y, t in ((-2.45, 3.1, 80), (-3.35, 2.25, 8)):
        fruit.upturned(m, x, y, FLOOR, t, h=.42)
    things.cooler(m, -2.45, 1.52, FLOOR, 4, "red")


def throne(m):
    """A seat of driftwood painted gold, its back a fan of sticks with shells between them. Sit down and somebody takes your picture."""
    gold = dict(tint="#eab436", vary=.08)
    for x, y in ((-.3, .26), (.3, .26), (-.3, -.24), (.3, -.24)):
        tube(m, "gloss", [(x * 1.15, y * 1.2, -.02), (x, y, .24), (x * 1.06, y, .5)], (.055, .042, .05), 6, **gold)
    box(m, "gloss", (-.38, -.3, .44), (.38, .32, .51), bevel=.02, **gold)
    cloth.cushion(m, 0, .03, .51, .58, .5, .13, tint="oxblood")
    for k, a in enumerate(np.linspace(-34, 34, 7)):
        t, long = np.radians(a), 1.5 - .012 * abs(a) + .07 * (k % 2)
        tube(m, "gloss", [(.03 * a / 5, -.27, .45), (.3 * np.sin(t) + .004 * a, -.31, .45 + long * .5), (.95 * np.sin(t) * long * .62, -.38, .42 + long * np.cos(t))], (.045, .04, .018), 6, **gold)
    for s in (-1, 1):
        tube(m, "gloss", [(s * .36, -.26, .85), (s * .41, .05, .82), (s * .4, .34, .76)], (.035, .04, .05), 6, **gold)
        tube(m, "gloss", [(s * .36, .27, .5), (s * .4, .3, .78)], .035, 6, **gold)
    for x, z, size, t in ((0, 1.5, .34, 90), (-.27, 1.28, .24, 120), (.27, 1.28, .24, 60)):
        with m.at(x, -.3, z, turn=180, tip=150, lean=t - 90):
            shells.conch(m, size, 1)


def behind(m):
    """Where the work is done: what the window has thrown out, the box with the gas in it, the cleaning table, the meter."""
    shells.heap(m, -1.85, -3.64, FLOOR, 1.7, .64, .46, 18, .29, old=.5, husks=16)
    for x, y, t in ((-2.3, -4.2, 20), (-1.5, -4.28, 200), (-1.15, -4.16, 110), (-2.75, -4.27, 300)):
        with m.at(x, y, 0, turn=t):
            shells.conch(m, .28, 0, slot=True)
    for x in (1.33, 1.77):
        box(m, "block", (x - .2, -4.3 + m.rnd(0, .02), -.1), (x + .2, -4.02, .17 + m.rnd(-.006, .006)), bevel=.01, hide="b", tint="silver")
    with m.along((-HALF, BACK), (HALF, BACK)):
        things.meter(m, 4.2, 1.9, 2.6)
        _gas(m, 3.5)
        fittings.bulkhead(m, 6.15, 0, 2.3, cage=False, plain=True)
    with m.at(2.95, -3.68, FLOOR):
        box(m, "zinc", (-.62, -.24, .84), (.62, .26, .87), bevel=.006, tint="silver")
        for x in (-.56, .56):
            for y in (-.2, .22):
                beam(m, "bare", (x, y, 0), (x, y, .84), .06, .06, bevel=.004, tint="tan")
        with m.at(0, 0, .87):
            things.board(m, -.2, -.02, 8)
        with m.at(.38, .05, .87, turn=170):
            shells.conch(m, .24)
        props.pail(m, .25, -.05, 0, tint="white", full="#d9a79a")
    things.crates(m, .72, -3.66, FLOOR, 2, 4)


def _gas(m, x, w=.36):
    """The gas, shut up in a box with a louvred door, because a customer once asked what would happen."""
    with m.at(x, 0, FLOOR):
        box(m, "paint", (-w, -.44, 0), (w, 0, 1.2), bevel=.006, hide="bf", tint="royal")
        box(m, "paint", (-w + .05, -.462, .07), (w - .05, -.44, 1.12), bevel=.004, hide="f", tint="cream")
        for k in range(6):
            with m.at(0, -.462, .2 + .085 * k, tip=-35):
                box(m, "paint", (-w + .12, -.012, -.03), (w - .12, .004, .03), bevel=0, hide="f", tint="red")
        flat(m, "paint", [("oxblood", moved(lay("GAS", "western", fit=(.42, .17), fine=.05), 0, .92))], -.4645)
        with m.at(0, 0, 1.3, tip=9):
            box(m, "tar", (-w - .05, -.53, -.03), (w + .05, .0, 0), bevel=.004, tint="charcoal")
