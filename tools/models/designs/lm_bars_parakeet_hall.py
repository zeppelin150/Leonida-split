"""Inside the Green Parakeet: a square bar in the middle of one room, chairs with long legs all round it, a stage in the corner, a pool table, and overhead a parachute."""
import numpy as np

from parts import barroom, lamps, props, signs, signs_more, wheels
from parts.shopfront import counter
from shop.solids import beam, box, floor, lathe, rod

from . import lm_bars_bits as bits
from .lm_bars_bits import sized
from .lm_bars_parakeet import BACK, EAVE, FACE, FLOOR, FRONT, GREEN, HEAD, LEDGE, SIDE, W
from .lm_bars_parakeet_things import highchair, parachute, pool_table, trophies

X, Y0, Y1 = W - .2, BACK + .15, FRONT - .2
BAR = (-1.9, -1.5, 2.5, 1.9)                                     # the ring of the bar, its outer edge


def hall(m):
    shell(m), island(m), stage(m), corners(m), overhead(m)


def shell(m):
    """Worn boards, white walls gone to honey, green below, and the openings all round."""
    holes = {"f": [(W - b, FLOOR if k == "door" else LEDGE, W - a, HEAD) for a, b, k in FACE],
             "r": [(BACK + a, FLOOR if k == "door" else LEDGE, BACK + b, HEAD) for a, b, k in SIDE[1:]], "k": [(1.4, FLOOR, 2.6, 2.3)]}
    floor(m, "bare", [(-X, Y0), (X, Y0), (X, Y1 + .2), (-X, Y1 + .2)], FLOOR - .004, cut=1.2, tint="#b8946c")
    bits.room(m, -X, Y0, X, Y1, FLOOR, EAVE - .05, "#cfc096", holes, stuff="paint", dado=GREEN, smoke=.7)
    bits.dropped(m, ("blot", "mud", "oil"), 14, -5, -3, 5, 5.5, FLOOR, (.4, 1.3), (.3, .6))
    for x, y in ((3.9, 3.6), (-3.1, 3.6), (3.9, -1.9), (-3.1, -1.9)):
        beam(m, "paint", (x, y, FLOOR), (x, y, 3.5), .17, .17, bevel=.012, tint="white")
        beam(m, "gloss", (x, y, FLOOR), (x, y, 1.1), .2, .2, bevel=.012, tint=GREEN)
        for z in (1.4, 1.75, 2.1, 2.45):
            with m.at(x, y + .0815, z, turn=180):
                signs_more.notice(m, m.pick(("poster_music", "lost_parrot", "poster_domino", "newspaper", "plate_sol", "private")), 0, 0, .146, hold="stuck")


def seats(a, b, c, d):
    """Where the high chairs stand, round all four sides of the bar."""
    long, short = np.arange(a + .35, c, .72), np.arange(b + .45, d, .72)
    return [(x, y, t) for y, t in ((d + .48, 180), (b - .48, 0)) for x in long] + [(x, y, t) for x, t in ((c + .48, 90), (a - .48, -90)) for y in short]


def island(m):
    """Four sides of varnish with the barman shut in."""
    a, b, c, d = BAR
    counter(m, ((c, d), (a, d), (a, b), (c, b)), 1.08, .6, "boards", "#8a4426", "varnish", trim="#5d2c1a", closed=True)
    chairs = seats(a, b, c, d)
    bits.kits(m, highchair, *[(x + m.rnd(-.06, .06), y, FLOOR, t + m.rnd(-16, 16)) for x, y, t in chairs])
    with m.at(0, 0, FLOOR):
        for x, t in ((1.2, 0), (-.7, 0)):
            barroom.taps(m, x, d - .32, .95, tints=("royal", "yellow", "red", "white", "orange", "green"))
        barroom.drinks(m, [(m.rnd(a, c), d - .1) for _ in range(5)] + [(c - .1, m.rnd(b, d)) for _ in range(3)], .945, tints=("#d9a13a", "#d9a13a", "coral", "lime"))
        barroom.cups(m, .3, d - .3, .945, 4)
        barroom.bell(m, a + .1, 2.2, d - .1)
        for s, y in ((0, .55), (180, -.1)):                          # a wall of bottles to both sides, back to back
            with m.at(.3, y, 0, turn=s + 180):
                barroom.back_bar(m, -.9, .9, 1.0, 1.9, y=0, rows=3)
        box(m, "varnish", (-.62, -.1, .97), (1.22, .55, 1.9), bevel=0, hide="bt", tint="#5d3a26")
        box(m, "varnish", (-.65, -.1, 0), (1.25, .55, .97), bevel=.01, hide="b", tint="#5d3a26")
        box(m, "varnish", (-.7, -.12, 1.9), (1.3, .57, 1.96), bevel=.008, tint="#5d3a26")
        lathe(m, "gloss", [(0, 0), (.16, .0), (.2, .1), (.17, .34), (.12, .46), (.1, .52), (0, .54)], .3, .22, 1.96, 12, limit=60, tint="#c9a77a")          # a head with a hat on it: nobody asks
        lathe(m, "wicker", [(.11, .436), (.3, .395), (.3, .4), (.14, .44), (.12, .58), (0, .6)], .3, .22, 1.96, 12, limit=60)
    for y, turn in ((d - .02, 180), (b + .02, 0)):
        with m.at(.3, y, 2.66, turn=turn):
            signs.lettered(m, [("A BIRD IN THE HAND CAN'T HOLD A GLASS", "western", "#d9b64a", 0, 0, 3.7, .2)], 4.0, .34, tint="#3a4a3c", rim="#d9b64a", age=.5, back=True)
            for u in (-1.8, 1.8):
                rod(m, "iron", (u, .0, .17), (u, .0, .8), .005, 4, end="none", tint="black")


def stage(m):
    """A corner of planks with a kit, two amplifiers and a cloth that says who they think they are."""
    x0, x1, y0, y1 = -X, -3.5, 2.2, Y1
    box(m, "dark", (x0, y0, FLOOR), (x1, y1, FLOOR + .22), bevel=.01, hide="b", tint="#4b3a2c")
    with m.at(0, 0, FLOOR + .22):
        barroom.drum_kit(m, -5.05, 3.55, 0, turn=-90, tint="#1f6f5a", name="LOOSE TIDES")
        barroom.amp(m, -5.6, 5.1, 0, turn=-70), barroom.amp(m, -5.6, 2.45, 0, turn=-100)
        barroom.mic(m, -3.95, 3.6, 0, turn=-90), barroom.mic(m, -3.95, 4.9, 0, turn=-60)
        barroom.speaker(m, -3.9, 5.55, 0, turn=-90)
    with m.along((x0 + .01, y0 - .6), (x0 + .01, y1)):                   # seen from the room
        signs_more.banner(m, "LIVE TILL THE POLICE SAY", 2.9, .6, 1.9, 2.65, tint="#e8dfc4", ink=GREEN, edge=GREEN, pictures=("parrot", "parrot"))


def corners(m):
    """The pool table, the trophies, darts, flags, a machine that swallows money, and pictures up to the cloth."""
    with m.at(0, 0, FLOOR):
        pool_table(m, 4.75, -2.15, 0, turn=90)
        barroom.jukebox(m, -5.6, -.3, 0, turn=-90, tint="bottle")
        props.prop(m, "barrel", -5.6, -2.8, 0)
    with m.along((X, Y0), (-X, Y0)):
        trophies(m, 4.9, 7.4, -.24, 2.45), signs_more.posted(m, 6.2, 1.75, 2.2, 1.0, 6, y=-.01)
        neon(m, 9.3, 2.3)
        signs_more.flag(m, "flag_pig", .7, x=10.6, y=-.05, z=2.5)
        props.hang(m, "dartboard", 11.3, 1.75, -.02), signs_more.posted(m, 1.6, 1.8, 1.8, 1.1, 5, y=-.01)
    with m.along((-X, Y0), (-X, 1.6)):
        signs_more.posted(m, 2.0, 1.9, 2.4, 1.2, 7, y=-.01)
    for x, y in ((5.2, 4.3), (4.9, 2.6)):
        bits.pedestal(m, x, y, FLOOR, .36, 1.05)
        bits.kits(m, highchair, (x - .6, y, FLOOR, -90), (x + .1, y + .58, FLOOR, 175))


def neon(m, x, z):
    """A beer nobody brews any more, in red glass."""
    box(m, "gloss", (x - .5, -.05, z - .22), (x + .5, 0, z + .22), bevel=.01, hide="f", tint="#191a1c")
    lamps.gas(m, [np.concatenate([q[0], q[0][:1]]) for q in sized("SOL", .7, .28, "tube", x, z)], "red", -.07, .012)


def overhead(m):
    """The parachute, four fans, a bicycle that someone rode in, and the lamps over the bar."""
    parachute(m, -X, Y0, X, Y1)
    for x, y in ((3.1, 2.9), (-2.6, 2.6), (3.0, -2.2), (-2.6, -2.2)):
        lamps.ceiling_fan(m, x, y, 3.5, drop=.75, r=.6, tint="#5a2f20", light=False, plain=True)
    wheels.bicycle(m, .9, 3.7, 2.62, turn=14, tint="red", kind="cruiser", lean=0, stand=False, plain=True)
    for s in (-.6, .6):
        rod(m, "iron", (.9 + s, 3.7 + s * .25, 3.1), (.9 + s, 3.7 + s * .25, 3.9), .005, 4, end="none", tint="black")
    for x, y, lit in ((-1.2, 1.5, 1), (1.8, 1.5, 1), (-1.2, -1.1, 1), (1.8, -1.1, 0), (4.75, -2.15, 1)):
        rod(m, "iron", (x, y, 2.4), (x, y, 3.6), .006, 4, end="none", tint="black")
        lathe(m, "gloss", [(0, .125), (.05, .12), (.165, -.005), (.17, .0), (.06, .13), (.03, .16)], x, y, 2.3, 12, limit=80, tint=GREEN)
        lamps.bulb(m, x, y, 2.31, .035, lights=bool(lit))
