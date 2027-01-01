"""What stands round the Second National Bank. To the street: a gilded pig on a marble block, a clock on an arm, its name in bronze, flags, a bench. Behind: the staff's yard with
a car under a sheet, bins, an empty safe and a sign from the years when there was no other bank."""
import math

import numpy as np

from parts.gardens import potted, weeds
from parts.plants import fanpalm
from parts.props import hang, prop
from parts.signs import board, raised
from parts.signs_more import flag, notice
from parts.wear import stain
from shop import letters
from shop.solids import beam, box, floor, lathe, rod, tube

from .lm_brick_bank_plan import BACK, BELT, CREAM_STONE, END, FLOOR, FRONT, IRON, RED, RIGHT, TAIL, X
from .lm_brick_bank_things import pig, sheeted_car
from .lm_brick_bank_walls import grille
from .lm_brick_work import COURSE, block, streetlamp


def street(m):
    with m.along(*RIGHT):
        raised(m, "SECOND NATIONAL BANK", .36, 6.5, (BELT + FLOOR) / 2 - .01, "slab", "gold", "#5d4420", deep=.04, off=.03, rust=.0)
        hang(m, "camera", .3, 3.35, light=True)
    with m.along(*FRONT):
        clock(m, .1, 4.95)
        for x, kind in ((1.72, "flag_sol"), (12.1, "flag_hueso")):
            flag(m, kind, .85, x, 0, 2.66, 1.9)          # below the balcony's teeth, above everybody's head
        hang(m, "camera", 9.35, 2.95, light=True), notice(m, "camera", 7.1, 1.75), night_safe(m, 11.72)
    with m.at(5.9, 8.72, 0, turn=180 - 12):
        pig(m)
    streetlamp(m, 3.55, 8.8, light=False), streetlamp(m, 8.88, -2.2, 90)
    bench(m, 1.2, 8.25)
    for x in (-4.12, -6.75):                                 # clear of the cash machine and the staff's door
        with m.at(x, 8.25):
            potted(m, "agave" if x < -5 else "croton", "concrete", .46, .44)
    with m.at(4.55, 8.55, 0, turn=180 + 14):
        board(m, "LOANS TODAY:|PERHAPS", .7, .8, None, "hand", "cream", "bottle", "frame", "umber", solid=False, hold="posts", lift=.22, age=.3)


# the pig --------------------------------------------------------------------------------------------------------------------

# on the wall ------------------------------------------------------------------------------------------------------------------

def clock(m, x, z, r=.46, out=.95):
    """A clock with two faces on an iron arm, which tells the time to both ends of the street."""
    with m.at(x, -out, z, turn=-90):
        for s in (1, -1):
            with m.facing((0, 0, 0), (s, 0, 0), (0, 0, 1)):
                dial(m, r)
        lathe_ring(m, r)
    beam(m, "iron", (x, -.02, z + r + .16), (x, -out - .05, z + r + .16), .045, .05, bevel=.006, tint=IRON)
    rod(m, "iron", (x, -out, z + r), (x, -out, z + r + .16), .02, 7, tint=IRON)
    rod(m, "iron", (x, -.02, z - .1), (x, -out + r * .8, z + r + .13), .016, 6, tint=IRON)
    for a, b, k in ((.0, .32, 1), (.34, .52, -1)):
        t = np.linspace(.3, 5.2, 14)
        mid = (a + b) / 2 + .05
        tube(m, "iron", [(x, -mid + (b - a) * .5 * (1 - s / 7) * math.cos(s), z + r + .0 - (b - a) * .42 * (1 - s / 7) * math.sin(s) * k) for s in t], .011, 5, tint=IRON)
    box(m, "iron", (x - .06, -.03, z - .16), (x + .06, 0, z + r + .24), bevel=.006, hide="f", tint=IRON)


def lathe_ring(m, r):
    with m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
        lathe(m, "gloss", [(r, -.084), (r, -.1), (r + .05, -.1), (r + .065, -.06), (r + .045, 0), (r + .065, .06), (r + .05, .1), (r, .1), (r, .084)], seg=24, limit=50, tint="bottle")


def dial(m, r, hours=10, minutes=9):
    """One face: pale glass, twelve strokes, two hands, a name."""
    lathe(m, "lamp", [(r, .085), (r * .96, .09), (0, .092)], seg=24, tint="#e9e2cc")
    for k in range(12):
        a = k * math.pi / 6
        c, s = math.cos(a), math.sin(a)
        wide = .018 if k % 3 == 0 else .009
        p = [(c * u - s * v, s * u + c * v, .0945) for u, v in ((r * .78, -wide), (r * .92, -wide), (r * .92, wide), (r * .78, wide))]
        m.quads("paint", [p], tint="black")
    for turn, long, wide in ((90 - 30 * (hours + minutes / 60), r * .52, .022), (90 - 6 * minutes, r * .8, .014)):
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        m.quads("paint", [[(c * u - s * v, s * u + c * v, .098) for u, v in ((-.06, -wide), (long, -wide * .5), (long, wide * .5), (-.06, wide))]], tint="black")
    lathe(m, "brass", [(.03, .092), (.03, .105), (0, .11)], seg=10, tint="gold")


def night_safe(m, x):
    """A brass hatch for the day's takings, with a handle, and a plate that says what it is."""
    box(m, "brass", (x - .2, -.05, 1.2), (x + .2, 0, 1.56), bevel=.012, hide="f", tint="#b08a4e")
    box(m, "brass", (x - .15, -.07, 1.26), (x + .15, -.05, 1.46), bevel=.01, hide="f", tint="gold")
    rod(m, "chrome", (x - .07, -.1, 1.3), (x + .07, -.1, 1.3), .01, 6)
    letters.flat(m, "paint", [("black", letters.moved(letters.lay("NIGHT SAFE", "block", fit=(.3, .05)), x, 1.505))], -.053)


def bench(m, x, y):
    """An iron and timber bench with its back to the wall."""
    for s in (-.72, .72):
        for a, b in (((s, .2, 0), (s, .2, .44)), ((s, -.2, 0), (s, -.26, .88)), ((s, .22, .42), (s, -.22, .42)), ((s, .22, .64), (s, -.24, .66)), ((s, .22, .42), (s, .22, .65))):
            beam(m, "iron", np.add(a, (x, y, 0)), np.add(b, (x, y, 0)), .045, .03, bevel=.005, tint=IRON)
    for v, z, up in ((.17, .455, (0, 0, 1)), (.05, .46, (0, 0, 1)), (-.07, .46, (0, 0, 1)), (-.19, .455, (0, 0, 1)), (-.215, .6, (0, 1, .1)), (-.223, .72, (0, 1, .1)), (-.231, .84, (0, 1, .1))):
        beam(m, "varnish", (x - .85, y + v, z), (x + .85, y + v, z), .1, .03, up=up, bevel=.006, tint="bottle")


# the yard -----------------------------------------------------------------------------------------------------------------------

def yard(m):
    """Concrete behind a low wall with iron on it, and a gate that was left open."""
    low = -X - .2
    floor(m, "concrete", [BACK[0], (low, END), (low, low), (TAIL, low), BACK[1]], .03, cut=1.3, tint="#b9b2a4")
    fence(m, (low + .02, END - .1), (low + .02, low + .02), 4)
    fence(m, (low + .02, low + .02), (-3.6, low + .02), 2, 1), fence(m, (-.2, low + .02), (TAIL + .1, low + .02), 2)
    for s, x, turn in ((1, -3.4, 70), (-1, -.4, -58)):
        with m.at(x, low + .02, .06, turn=turn if s > 0 else 180 - turn):
            with m.at(.74, 0):
                grille(m, 1.44, 1.85, 0, .14, True)
    with m.at(-5.75, -4.3, .03, turn=-47):
        sheeted_car(m)
    for x, y, turn in ((-7.9, 1.2, 80), (-7.95, .55, 97)):
        prop(m, "bin", x, y, .035, turn, light=True)
    safe(m, -2.3, -4.35)
    with m.at(-3.6, low - .2, 1.35):
        box(m, "steel", (-.19, -.02, -.3), (.19, 0, .3), bevel=.004, tint="white")
        for words, high, z, ink in (("NO|PARKING", .2, .12, "red"), ("SECOND|WARNING", .15, -.16, "black")):
            letters.flat(m, "paint", [(ink, letters.moved(letters.lay(words, "block", fit=(.32, high)), 0, z))], -.0235)
    with m.at(-8.25, -7.9, .03):
        fanpalm(m)
    with m.along(*BACK):
        with m.at(5.9, -.34, .04, tip=-13):
            box(m, "bare", (-.95, -.02, 0), (.95, .02, .8), bevel=.005, tint="#dcd5c0")
            letters.flat(m, "wallpaint", [("charcoal", letters.moved(letters.lay("THE ONLY BANK|IN TOWN", "slab", fit=(1.7, .6)), 0, .4))], -.024, fade=.94)
        stain(m, "oil", 8.3, -1.6, 1.3, 1., .5, .04, flat=True)
        for name, x, y, turn in (("carton", 9.1, -.5, 12), ("carton", 9.55, -.45, -20), ("crate_plastic", 10.9, -.42, 5), ("stepladder", 14.3, -.7, 20)):
            prop(m, name, x, y, .035, turn, light=True)
        weeds(m, 7., .4)
    with m.along((low + .15, END), (low + .15, low), .03):
        with m.at(0, .12, 0, turn=180), m.at(-11., 0, 0):
            weeds(m, 11., .5)


def fence(m, a, b, bays, first=0):
    """Brick piers with pale caps, a low wall between them and bars on it. first is 1 where another stretch has put the pier at a."""
    long = math.dist(a, b)
    with m.along(a, b):
        for k in range(first, bays + 1):
            x = long * k / bays
            block(m, RED, (x - .2, -.2, -.3), (x + .2, .2, 2.0), "klrf")
            box(m, "stone", (x - .25, -.25, 2.0), (x + .25, .25, 2.1), bevel=.02, hide="", tint=CREAM_STONE)
        for k in range(bays):
            x0, x1 = long * k / bays + .2, long * (k + 1) / bays - .2
            block(m, RED, (x0, -.11, -.3), (x1, .11, COURSE * 8), "kf")
            box(m, "stone", (x0, -.15, COURSE * 8), (x1, .15, COURSE * 8 + .07), bevel=.012, hide="lr", tint=CREAM_STONE)
            with m.at((x0 + x1) / 2, 0, COURSE * 8 + .07):
                grille(m, x1 - x0, 1.3, 0, .15, True)


def safe(m, x, y):
    """An old safe with nothing in it, its door blown off its hinge."""
    with m.at(x, y, .03, turn=24):
        for lo, hi in (((-.42, -.36, 0), (-.34, .36, 1.1)), ((.34, -.36, 0), (.42, .36, 1.1)), ((-.34, -.36, 0), (.34, .36, .08)), ((-.34, -.36, 1.02), (.34, .36, 1.1)), ((-.34, .28, .08), (.34, .36, 1.02))):
            box(m, "iron", lo, hi, bevel=.012, tint="#3d4a44")
        box(m, "dark", (-.33, .26, .09), (.33, .275, 1.01), bevel=0, tint=(.12, .11, .1))
        with m.at(-.4, -.38, .09, turn=-118, lean=4):
            box(m, "iron", (0, -.05, 0), (.68, .05, .92), bevel=.014, tint="#46554e")
            for z, r in ((.52, .07), (.3, .1)):
                with m.facing((.42, -.05, z), (1, 0, 0), (0, 0, 1)):
                    lathe(m, "brass", [(r, 0), (r, .02), (.02, .035), (.02, .06), (0, .06)], seg=10, tint="#a98550")
        stain(m, "soot", 0, -.5, 1.5, 1.3, .7, .014, flat=True)
