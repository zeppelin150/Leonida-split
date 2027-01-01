"""Playa Papi, the third beach club: a roof folded like paper in pink and yellow with the name and two neon flamingos standing on it, striped cabanas, a DJ,
a fence of painted surfboards, a floor in every colour the shop had, and last night's confetti."""
import math

import numpy as np

from parts import furniture, gardens, plants, props, roofs_more, rooftop, shopfront, signs, signs_more
from parts.doors import Door
from parts.windows import Window
from shop.colour import tint as light
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from . import lagoon_club as club
from . import lagoon_craft as craft
from . import lagoon_papi as papi
from . import lagoon_things as things
from .lagoon_club import BAR, BLOCK, D, FEET, FLOOR, LIE, LONG, SHADE, SPOTS, TOP, W
from .lagoon_papi import AQUA, ORANGE, PINK, WHITE, YELLOW

FOLDS = np.linspace(-9.147, 9.147, 15)                         # where the roof over the bar bends, and how high: up at its ends, down where its posts stand
HIGH, LOW, BACK, NOSE, RISE = 4.3, 3.5, -2.37, 6.3, .42        # its ridges and valleys at the back, its back and front edge, and how much higher the front is


@model("sol_beach_club_{:02d}", (3,), dirt=1.)
def playa_papi(m, n):
    """Everything in pink, yellow and aqua, all of it faded by one summer more than the owner admits."""
    ground(m), kitchen(m), canopy(m), bar(m), name(m), music(m), beach(m), left(m), roof(m), yard(m)


def over(x, y):
    """The top of the folded roof at a spot."""
    return float(np.interp(x, FOLDS, [HIGH, LOW] * 7 + [HIGH])) + RISE * (y - BACK) / (NOSE - BACK)


def ground(m):
    """Tiles like a draughts board where people dance, a boardwalk painted plank by plank where they lie, a yellow kerb."""
    club.base(m, "stucco", PINK, ("concrete", YELLOW), wide=.3, age=.8)
    xs, ys = np.linspace(-W + .3, W - .3, 29), np.linspace(-2.4, 4.45, 8)
    for odd, paint in ((0, "#f3a9c4"), (1, "#f7ecd8")):
        tiles = [[(a, c, FLOOR), (b, c, FLOOR), (b, d, FLOOR), (a, d, FLOOR)] for i, (a, b) in enumerate(zip(xs, xs[1:])) for j, (c, d) in enumerate(zip(ys, ys[1:])) if (i + j) % 2 == odd]
        m.quads("tiles", np.array(tiles), tint=paint, vary=.05)
    edges, rows = np.linspace(-W + .3, W - .3, 97), np.linspace(4.45, D - .3, 5)
    q = np.array([[(a + .004, c, FLOOR), (b - .004, c, FLOOR), (b - .004, d, FLOOR), (a + .004, d, FLOOR)] for a, b in zip(edges, edges[1:]) for c, d in zip(rows, rows[1:])])
    paints = np.array([light(m.pick((PINK, YELLOW, AQUA, WHITE, WHITE, ORANGE))) * .75 + light(WHITE) * .25 for _ in range(96)])
    m.quads("paint", q, q[..., (1, 0)], tint=np.repeat(paints, 16, 0))
    floor(m, "dark", [(-W + .3, 4.45), (W - .3, 4.45), (W - .3, D - .3), (-W + .3, D - .3)], FLOOR - .01, cut=5)
    floor(m, "concrete", [(-W + .3, -D + .3), (W - .3, -D + .3), (W - .3, -2.4), (-W + .3, -2.4)], FLOOR, cut=2., tint="#d9cfc0")
    club.flight(m, -1.2, 1.2, "concrete", YELLOW), club.flight(m, -3.2, -1.1, "concrete", "stone", -D, -1)


# the kitchen ---------------------------------------------------------------------------------------------------------

def kitchen(m):
    """Pink with aqua lines round it like a fifties diner; toilets on the left behind two birds, a shutter on the right where the DJ keeps his boxes."""
    hatch = shopfront.Opening(2.6, 1.15, shopfront.hatch, deep=.8, tint=AQUA, trim=WHITE, inside="butter", top="steel", lamps=2, steel=True)
    store = shopfront.Opening(2.4, 2.05, shopfront.shutter, drop=1., tint="#f3b3cb", hood=.24)
    wc = lambda tint: Door(.95, 2.05, "louvre", tint, trim=WHITE, hood=None, room="dark", knob="lever")
    club.wall(m, *club.side("front"), [(3.0, .02, store), (17.9, 1.0, hatch), (20.6, 0, wc(YELLOW)), (22.1, 0, wc(AQUA))], tint=PINK, age=.5)
    club.wall(m, *club.side("right"), tint=PINK, age=.65)
    club.wall(m, *club.side("left"), [(1.2, 1.55, Window(.8, .6, "jalousie", (1, 1), trim=WHITE, hood=None, room="dark"))], tint=PINK, age=.65)
    for name_ in ("front", "left", "right"):
        a, b = club.side(name_)
        with m.along(a, b):
            for z, tint in ((2.72, AQUA), (2.86, WHITE), (3.0, AQUA)):
                box(m, "gloss", (0, -.03, z), (math.dist(a, b), 0, z + .07), bevel=0, cut=2.5, hide="f", tint=tint)
    with m.along(*club.side("front")):
        panel(m, "dark", [(1.8, FLOOR), (4.2, FLOOR), (4.2, FLOOR + 2.1), (1.8, FLOOR + 2.1)], y=.004, cut=9)          # one can't bump into slats as narrow as these
        behind_bar(m)
        things.nameplate(m, "ELLAS", .7, .22, 20.6, FLOOR + 2.2, tint=WHITE, ink=PINK, font="retro"), things.nameplate(m, "ELLOS", .7, .22, 22.1, FLOOR + 2.2, tint=WHITE, ink=PINK, font="retro")
    with m.along(*club.side("right")):
        signs_more.mural(m, "parrot", 1.0, 1.7, 1.75, .92), signs_more.mural(m, "palm", 2.55, 1.68, 1.9, .92), signs_more.mural(m, "sun", 4.15, 1.72, 1.6, .92)
    pylon(m)


def behind_bar(m):
    """The wall behind the bar: aqua tiles, two lit cases of bottles, a word in neon between them."""
    panel(m, "tiles", [(6.6, 1.3), (16.3, 1.3), (16.3, 2.68), (6.6, 2.68)], y=-.008, cut=1.3, tint="#9fe0dc")
    for a in (6.9, 13.2):
        club.case(m, a, a + 2.8, 1.52, 2.58, 3, WHITE, "#f7b7cf")
    club.cabinets(m, 6.6, 16.3, YELLOW, ("steel", "silver"), 10)
    signs.neon(m, "¡dale!", .52, "pink", "tubescript", 11.45, 2.1, panel=None)


def pylon(m):
    """A fin of concrete at the corner by the music, as the old hotels have: aqua wings, yellow blades, BAR down its front."""
    x0, x1, y0, y1, top = 10.75, 11.9, -3.3, -2.05, 7.6
    box(m, "stucco", (x0, y0, FLOOR), (x1, y1, top), bevel=.03, cut=1.1, hide="b", tint=PINK)
    for a, b in ((x0 - .2, x0), (x1, x1 + .2)):
        box(m, "stucco", (a, y0 + .25, FLOOR), (b, y1 - .2, top - 1.1), bevel=.03, cut=1.3, hide="b", tint=AQUA)
    for x, high in ((x0 + .06, top + .25), (x1 - .06, top + .25)):
        box(m, "gloss", (x - .045, y0 + .1, 3.5), (x + .045, y1 + .22, high), bevel=.012, cut=1.5, tint=YELLOW)
    box(m, "gloss", ((x0 + x1) / 2 - .05, y0 + .1, top - .1), ((x0 + x1) / 2 + .05, y1 + .1, top + .7), bevel=.012, tint=YELLOW)
    with m.along((x1, y1), (x0, y1)):
        for k, letter in enumerate("BAR"):
            with m.at((x1 - x0) / 2, 0, 6.85 - 1.03 * k):
                papi.big_letter(m, letter, .8, (YELLOW, WHITE, AQUA)[k])


# the roof over the bar -----------------------------------------------------------------------------------------------

def canopy(m):
    """Fourteen folds, held by yellow posts that open like a V, a pink tube along the zigzag in front, bulbs under it."""
    papi.folded(m, FOLDS, [HIGH if k % 2 == 0 else LOW for k in range(15)], BACK, NOSE, RISE)
    step = FOLDS[1] - FOLDS[0]
    for x in FOLDS[1::6]:
        for s in (-1, 1):
            rod(m, "gloss", (x + s * .03, FEET, FLOOR), (x + s * step * .96, FEET, over(x + s * step, FEET) - .16), .055, 8, end="none", tint=YELLOW)
        lathe(m, "gloss", [(.0, 0), (.17, 0), (.17, .02), (.09, .05), (.07, .2), (0, .22)], x, FEET, FLOOR, 10, limit=50, tint=YELLOW)
    zigzag(m)
    for k, x in enumerate(FOLDS[2:-1:2]):
        lathe(m, "lamp" if k in (1, 4) else "led", [(0, -.14), (.06, -.1), (.065, -.06), (.03, 0)], x, 1.9, over(x, 1.9) - .09, 8, limit=80, tint="#ffe2b0")


def zigzag(m):
    """The pink tube along the roof's edge. It only glows: the name and the flamingos above it light the sand."""
    with m.along((FOLDS[-1], NOSE), (FOLDS[0], NOSE)):
        zig = np.array([(FOLDS[-1] - x, over(x, NOSE) - .05) for x in FOLDS[::-1]])
        for line in (zig[:8], zig[7:]):
            tube(m, "led", np.column_stack([line[:, 0], np.full(len(line), -.05), line[:, 1]]), .022, 6, tint="#ff4f9a")
        for x, z in zig:
            rod(m, "iron", (x, 0, z), (x, -.05, z), .012, 5, tint="black")


def name(m):
    """PLAYA PAPI on the front of the folded roof, a flamingo at each end."""
    with m.at(0, NOSE - .35, 5.42, turn=180):
        papi.big_name(m, "PLAYA PAPI", (9.4, 1.15), [(x, over(x, NOSE - .35) - 5.44) for x in FOLDS[4:-3:2]])
    for s in (-1, 1):
        with m.at(s * 6.6, NOSE - .3, over(6.53, NOSE - .3) - .02, turn=180, mirror=s < 0):
            papi.neon_flamingo(m, 2.5)


# the bar -------------------------------------------------------------------------------------------------------------

def bar(m):
    """Yellow panels, a pink top, eleven stools in three colours, slush, lemons, buckets of ice with bottles in them, and what people left."""
    x0, y0, x1, y1 = BAR
    with m.at(0, 0, FLOOR):
        shopfront.counter(m, ((x1, y1), (x0, y1)), 1.1, .7, "panel", YELLOW, "dark", AQUA, rail=True, stock=False)
    box(m, "gloss", (x0 - .1, y1 - .74, FLOOR + 1.1), (x1 + .1, y1 + .24, FLOOR + 1.13), bevel=.012, cut=1.5, hide="b", tint=PINK)
    box(m, "gloss", (x0, y0, FLOOR), (x1, y0 + .55, FLOOR + .86), bevel=0, hide="bt", tint=AQUA)
    box(m, "steel", (x0 - .02, y0 - .02, FLOOR + .86), (x1 + .02, y0 + .57, FLOOR + .9), bevel=.005, tint="silver")
    for k in range(11):
        club.stool(m, -5.5 + 1.1 * k + m.rnd(-.07, .07), y1 + .62 + m.rnd(-.06, .1), .77, (PINK, AQUA, WHITE)[k % 3], WHITE)
    top = FLOOR + 1.13
    papi.slush(m, 4.6, y1 - .3, top), papi.slush(m, -4.2, y1 - .3, top, ("#3bb54a", "#f5a623")), club.taps(m, 1.9, y1 - .4, top, (PINK, YELLOW, AQUA))
    club.fruit(m, -2.4, y1 - .35, top, "lime", bowl=WHITE), club.fruit(m, .6, y1 - .4, top, "orange", bowl=PINK)
    club.drinks(m, [(x, y1 - .02 + .05 * (k % 2)) for k, x in enumerate((-5.4, -5.2, -3.3, -1.6, -1.35, .0, 1.2, 2.9, 3.1, 5.6))], top, ("coral", "aqua", "yellow", "magenta", "lime"))
    club.spirits(m, -5.9, 5.9, y0 + .2, FLOOR + .9, .3, .22, round_=True)
    papi.cups(m, .9, y1 - .1, top, 4, .2)


# the music -----------------------------------------------------------------------------------------------------------

def music(m):
    """The DJ's corner: a stage with a sun on its front, two stacks of speakers, lamps and a mirror ball on a lattice, confetti as far as people danced."""
    x, y = 11.35, .35
    box(m, "gloss", (x - 2.2, y - 1.5, FLOOR), (x + 2.2, y + 1.15, FLOOR + .22), bevel=.01, cut=1.2, hide="b", tint=AQUA)
    with m.at(x, y + .45, FLOOR + .22):
        papi.decks(m)
    with m.at(0, 0, .22):
        for s in (-1, 1):
            papi.stacks(m, x + s * 1.75, y + .45, s * -8, (YELLOW, PINK) if s > 0 else (PINK, YELLOW))
    for s in (-1, 1):
        papi.truss(m, (x + s * 2.05, y - .95, FLOOR + .22), (x + s * 2.05, y - .95, 4.0))
    papi.truss(m, (x - 2.15, y - .95, 4.1), (x + 2.15, y - .95, 4.1))
    for k, colour in enumerate(("pink", "white", "pink", "white")):
        papi.spotlight(m, x - 1.5 + k, y - .8, 3.85, colour, 42, 14 * (k - 1.5))
    papi.mirror_ball(m, x, y - .95, 3.2, .34, .5)
    papi.confetti(m, 8.2, 1.9, 13.4, 5.4, 90), papi.cups(m, 9.3, 3.0, FLOOR, 5, .7)
    club.bulbs(m, ((x + 2.05, y - .95, 4.1), (13.3, 5.2, 3.2), (9.1, 6.0, over(9.1, 6.0) - .1)), .25, .6)
    rod(m, "gloss", (13.3, 5.2, FLOOR), (13.3, 5.2, 3.25), .03, 7, tint=WHITE)


# the beach side ------------------------------------------------------------------------------------------------------

def beach(m):
    """Cabanas at four of the places, in the middle two big umbrellas so that the bar can be seen; buckets of bottles, balls, sand that the wind has brought."""
    sets = {0: ((AQUA, WHITE), (.5, 0, .5, .5), YELLOW, YELLOW), 1: ((YELLOW, WHITE), (.5, .5, .5, 0), PINK, PINK), 4: ((PINK, WHITE), (.5, .5, .5, .5), YELLOW, YELLOW),
            5: ((ORANGE, WHITE), (.5, .5, 0, .5), YELLOW, AQUA)}
    for i, (paints, tied, pillow, flag) in sets.items():
        papi.cabana(m, SPOTS[i], LIE - .12, paints, tied=tied, flag=flag)
        craft.daybed(m, SPOTS[i], LIE, FLOOR, 0, 1.6, 1.95, ("gloss", WHITE), paints[0], (WHITE, pillow), .24)
    for i, tints, pad in ((2, (PINK, YELLOW), YELLOW), (3, (AQUA, WHITE), PINK)):
        furniture.umbrella(m, SPOTS[i], SHADE, FLOOR, 1.5, 2.55, "round", tints, plain=i == 2)
        for s in (-1, 1):
            furniture.lounger(m, SPOTS[i] + s * .42, LIE, FLOOR, m.rnd(-3, 3), WHITE, pad, m.pick((20, 35, 50)), plain=True)
    for i, far, paint in ((1, 1.32, PINK), (4, 1.32, AQUA), (2, 1.02, YELLOW)):
        ice_bucket(m, SPOTS[i] + far, LIE + .5, FLOOR, paint)
    things.beach_ball(m, 4.5, 9.0, FLOOR), things.beach_ball(m, -4.9, 8.6, FLOOR), club.sandals(m, -1.2, 9.1, FLOOR, 200, AQUA), club.bag(m, 3.5, 7.4, FLOOR, 20, WHITE, PINK)
    for x, y, wide in ((-9.3, 9.45, 2.6), (6.1, 9.5, 2.0), (-2.6, 9.55, 1.7), (13.2, 8.9, 1.2), (9.5, 6.3, 1.4)):
        club.blown(m, x, y, wide, wide * .34)
    pennants(m)


def pennants(m):
    """Little flags from the folded roof to white poles at the corners."""
    for a, b in (((-9.1, 6.2, 4.6), (-13.5, 9.5, 3.3)), ((9.1, 6.2, 4.6), (13.5, 9.5, 3.3)), ((-13.5, 9.5, 3.3), (-13.5, 4.9, 3.3))):
        signs_more.bunting(m, a, b, .4, (PINK, YELLOW, AQUA, WHITE, ORANGE), .22)
    for x, y in ((-13.5, 9.5), (13.5, 9.5), (-13.5, 4.9)):
        rod(m, "gloss", (x, y, FLOOR), (x, y, 3.35), .03, 7, tint=WHITE)


def ice_bucket(m, x, y, z, tint):
    """A bucket of ice with four bottles in it. 190 triangles."""
    lathe(m, "gloss", [(.14, 0), (.19, .26), (.2, .27), (.185, .262), (.17, .2), (0, .2)], x, y, z, 11, limit=50, tint=tint)
    for k in range(4):
        with m.at(x + .08 * math.cos(k * 1.6), y + .08 * math.sin(k * 1.6), z + .12, turn=k * 92, tip=12):
            lathe(m, "plastic", [(.03, 0), (.03, .14), (.012, .2), (.012, .27), (0, .27)], seg=6, limit=70, tint=m.pick(("#5a3413", "#2f5a38", "#c9d6d2")))


def left(m):
    """The far end: a fence of old boards, each painted by somebody else, a paddling pool with a flamingo in it, tables."""
    looks = [(craft.rays(PINK, YELLOW), AQUA), (craft.bands(AQUA, WHITE, ORANGE), WHITE), (craft.halves(YELLOW, PINK), YELLOW), (craft.racer(WHITE, PINK), PINK), (craft.rays(AQUA, WHITE), ORANGE),
             (craft.bands(PINK, YELLOW, AQUA), YELLOW), (craft.halves(ORANGE, AQUA), WHITE), (craft.racer(YELLOW, AQUA), AQUA)]
    for k, (paint, under) in enumerate(looks):
        long = m.rnd(2.0, 2.5)
        with m.at(-13.55, -1.9 + .66 * k, FLOOR - .08 + long / 2, turn=90 + m.rnd(-5, 5), tip=90 + m.rnd(-3, 3), lean=m.rnd(-4, 4)):
            craft.surfboard(m, long, paint, under, n=(12, 9))
    for z in (.95, 1.75):
        beam(m, "gloss", (-13.68, -2.3, z), (-13.68, 3.2, z), .09, .05, bevel=0, tint=WHITE)
    papi.pool(m, -11.3, 2.9)
    with m.at(-11.25, 2.9, FLOOR + .4, -58):
        craft.flamingo(m, .85)
    club.seated(m, -11.3, .15, 3, .38, 20, (PINK, YELLOW, AQUA), WHITE, YELLOW), club.seated(m, -8.9, 3.9, 2, .36, 75, (AQUA, PINK), WHITE, WHITE)
    for x, y, plant, tint in ((-11.85, -1.85, "areca", PINK), (9.0, 4.0, "agave", YELLOW), (-13.3, 5.6, "bromeliad", AQUA)):
        with m.at(x, y, FLOOR):
            gardens.potted(m, plant, "clay", .5, tint=tint)


# above and behind ----------------------------------------------------------------------------------------------------

def roof(m):
    """White felt with a sun painted on it for the helicopters, two coolers, a dish, kitchen flues."""
    with m.at(0, (BLOCK[1] + BLOCK[3]) / 2, 0):
        roofs_more.terrace(m, LONG, BLOCK[3] - BLOCK[1], TOP, .34, PINK, age=.8, scuppers=2, puddles=0, coping="bone", felt="#efe6da")
        for x, draw in ((-8.6, lambda: rooftop.packaged(m, 1.8, 1.1, .9)), (7.6, lambda: rooftop.stack(m, "elbow", 1.0)), (6.6, lambda: rooftop.stack(m, "cowl", 1.1)), (-6.2, lambda: rooftop.stack(m, "drum", .8))):
            with m.at(x, -.9, TOP + .01):
                draw()
        with m.at(0, -.2, TOP + .016, tip=-90):
            signs_more.mural(m, "sun", 0, 0, 4.6, .92)


def yard(m):
    """Behind: what the place sold before it was pink, posters over posters, kegs, the generator that runs the lights, the old sign's P."""
    club.behind(m, PINK, YELLOW, WHITE, at=9.6, slits=((5.9, 1.3),), gas=(7.5, "yellow"), meter=11.6, pipes=10.3, age=.85)
    with m.along(*club.side("back")):
        signs_more.painted(m, "PESCADO FRITO", 17.3, 2.36, font="block", fit=(9.4, 1.02), ink="#f4e6cf", shadow=AQUA, second="y cerveza bien fría", left=.85)
        signs_more.posted(m, 3.2, 1.75, 2.8, 1.4, 8)
        with m.at(21.4, -.26, FLOOR + .55, tip=-15, lean=8):
            papi.big_letter(m, "P", 1.1, PINK, False)
    for x, y, turn in ((13.15, -9.2, -34), (-12.95, -5.6, -76)):
        with m.at(x, y, FLOOR, turn):
            plants.traveller(m, 3.9, 13, plain=True)
            lathe(m, "gloss", [(.62, 0), (.66, .05), (.66, .3), (.6, .34), (.52, .3), (0, .26)], seg=12, limit=50, tint=(AQUA, YELLOW)[x < 0])
    for k in range(5):
        papi.keg(m, 5.1 + .46 * (k % 3), -8.75 - .44 * (k // 3))
    papi.keg(m, 5.33, -8.8, FLOOR + .585)
    props.power(m, -6.9, BLOCK[1] - .002, FLOOR + .004, 180, True)
    club.empties(m, 7.6, -8.85, 3), club.empties(m, 8.2, -8.9, 2), club.empties(m, 7.9, -9.35, 1, 40)
    for x in (10.1, 10.9):
        props.prop(m, "bin", x, -8.85, FLOOR + .004, 180, tint=(PINK, AQUA)[x > 10.5], light=True)
