"""The ground floor of the Conch House: one long room from the front door to the back, white boards and a dark floor, with the stair along its right side.

In front the sofa, the records and a piano; in the middle a table for six and a wall of books; then a pair of low bookcases with posts on them, as these houses
have between parlour and dining room, and behind those the kitchen and the corner where the deck is worked on (owned_conch_kitchen.py).
"""
import math

import numpy as np

from parts import barroom, cloth, furniture, furniture_light, gardens, lamps, porch, porch_more, rooms as glimpses, signs_more
from parts.arched import Arched
from parts.household_more import guitar
from parts.mouldings import blocks
from shop.solids import beam, box, lathe, plate, rod

from . import owned_conch_kitchen, owned_rooms as own
from .owned_conch_plan import CEIL, FLOOR, SHELL, UP, WELL, WHITE

WALLS, TRIM, OAK, PINE = "#e6e0d0", "#efebe0", "#dfae7c", "#cf9c6c"
X0, X1, Y0, Y1 = SHELL.ins
PARTING = -4.75                                                # where the parlour ends and the kitchen begins


def rooms(m, openings):
    shell(m, openings), sills(m), stair(m), colonnade(m)
    with m.at(0, 0, FLOOR):
        parlour(m), music(m), library(m), dining(m), entry(m)
    owned_conch_kitchen.kitchen(m)


def shell(m, openings):
    """Floor boards, a boarded ceiling on white beams, and four walls of upright boards."""
    porch_more.decking(m, (X0, Y0, X1, Y1), FLOOR, .125, stuff="teak", tint=OAK, rim=0, vary=.09)
    for part in around_the_well():
        porch_more.ceiling(m, part, CEIL, .4, .03, tint=WHITE)
    for y in np.arange(-7.6, 6.4, 2.02):
        far = WELL[0] - .02 if WELL[1] < y < WELL[3] else X1
        box(m, "gloss", (X0, y - .07, CEIL - .17), (far, y + .07, CEIL), bevel=.008, cut=3., hide="lrt" if far == X1 else "lt", tint=TRIM)
    for side in ("front", "left", "back", "right"):
        wall(m, side, openings[side])
    for y0, y1 in ((WELL[1], -2.55), (-1.25, WELL[3])):          # beside the tall window, where one sees the wall between the two storeys
        m.quads("smooth", [[(X1, y1, CEIL - .02), (X1, y0, CEIL - .02), (X1, y0, UP + .02), (X1, y1, UP + .02)]], tint=WALLS)


def wall(m, side, things):
    """One of the four walls with its windows; that beside the stair also leaves room for the tall window, whose foot is on this floor and its head on the next."""
    low = [v for v in things if v[1] < 3.]
    tall = [(a, b, c, min(d, CEIL + .2)) for a, b, c, d in SHELL.holes(side, [v for v in things if 3. < v[1] < UP], True)]
    holes = SHELL.holes(side, low, True)
    a, b = SHELL.line(side, True)
    broken = sorted(SHELL.spot("right", WELL[k], True) for k in (1, 3)) if side == "right" else ()
    with m.along(a, b):
        own.boarded(m, math.dist(a, b), FLOOR, CEIL, holes + tall, WALLS, .24, trim=TRIM, broken=broken)
        for hole, (_, z, w) in zip(holes, low):
            dressed(m, hole, w, z > FLOOR + .1, side == "front")


def dressed(m, hole, thing, window, curtained):
    """Boards, and where they belong curtains, round one opening."""
    own.casing(m, hole, TRIM, sill=window)
    if window and curtained:
        own.curtains(m, hole, FLOOR)
    if isinstance(thing, Arched):
        spandrel(m, hole, thing)


def spandrel(m, hole, door):
    """The two corners between the arch of the front door and its square casing, as the room sees them."""
    a, b, c, d = hole
    arch = door.line(-.003) + ((a + c) / 2, b)          # a hair over the door's own lining, which ends before it
    plate(m, "smooth", np.concatenate([arch[::-1], [(c + .01, d + .02), (a - .01, d + .02)]]), .036, y=-.014, tint=TRIM)


def sills(m):
    """What one steps over in the three doorways: a worn board from the floor of the room to that of the veranda."""
    for x, y0, y1, half, z in ((0, Y1 - .03, Y1 + .24, .68, FLOOR), (0, Y1 - .03, Y1 + .24, .6, UP), (-.72, Y0 - .24, Y0 + .03, .46, FLOOR)):
        box(m, "teak", (x - half, y0, z - .1), (x + half, y1, z + .012), bevel=.006, tint=OAK)


def around_the_well():
    """A storey's floor in three pieces that leave the stair open."""
    a, b, c, d = WELL
    return [(X0, Y0, a, Y1), (a, Y0, X1, b), (a, d, X1, Y1)]


# the stair ----------------------------------------------------------------------------------------------------

def stair(m, n=17):
    """Dark treads, risers in blue and white tiles from the days of the Havana ferry, turned balusters, and a cupboard underneath."""
    x0, y1, x1, y0 = WELL
    going, high = (y0 - y1) / n, (UP - FLOOR) / n
    for k in range(n):
        y, z = y0 - k * going, FLOOR + (k + 1) * high
        m.quads("azulejo", [[(x1, y, z - high), (x0 + .03, y, z - high), (x0 + .03, y, z - .03), (x1, y, z - .03)]], uv=[[(.3 * k, 0), (.3 * k + x1 - x0, 0), (.3 * k + x1 - x0, .15), (.3 * k, .15)]])
        box(m, "teak", (x0 - .03, y - going - .005, z - .035), (x1, y + .03, z), bevel=.008, hide="r", tint=OAK)
        for part in (.25, .75):
            porch.turned(m, x0 + .03, y - going * part, z, .8 + high * (part - .25) * .9, TRIM, .019, plain=True)
    way = np.array([0, -going, high]) / math.hypot(going, high)
    a, b = np.array([x0 + .03, y0 + .02, FLOOR + high + .78]), np.array([x0 + .03, y1, UP + .88])
    beam(m, "teak", a, b, .06, .055, bevel=.014, cut=2., tint="#6d4630")
    beam(m, "gloss", (x0 + .004, y0 - .02, FLOOR + .1), (x0 + .004, y1 + .1, UP - .2), .04, .28, bevel=.004, cut=2., tint=TRIM)
    newel(m, x0 + .03, y0 + .07, FLOOR, 1.16), newel(m, x0 + .03, y1 - .04, UP, 1.08)
    under(m, x0 + .02, y0, y1, high / going)
    for lo, hi in (((x0 - .024, y1, CEIL - .03), (x0 + .015, y0, UP - .004)), ((x0, y0, CEIL - .03), (x1, y0 + .03, UP - .004)), ((x0, y1 - .03, CEIL - .02), (x1, y1, UP - .03))):
        box(m, "gloss", lo, hi, bevel=.004, cut=3., tint=TRIM)


def newel(m, x, y, z, high):
    box(m, "teak", (x - .055, y - .055, z), (x + .055, y + .055, z + high), bevel=.01, tint="#6d4630"), box(m, "teak", (x - .07, y - .07, z + high), (x + .07, y + .07, z + high + .03), bevel=.008, tint="#6d4630")
    lathe(m, "teak", [(.02, 0), (.055, .035), (.06, .07), (.035, .115), (0, .125)], x, y, z + high + .03, 10, tint="#6d4630")


def under(m, x, y0, y1, k):
    """Boards under the flight, a little door in them for the brooms, and the sloping soffit one sees from the kitchen."""
    foot, top = y0 - .05, lambda y: FLOOR + (y0 - y) * k - .03
    ys = np.linspace(foot, y1, 42)
    for a, b in zip(ys, ys[1:]):
        m.quads("paint", [[(x, a - .002, FLOOR), (x, b + .002, FLOOR), (x, b + .002, top(b)), (x, a - .002, top(a))]], tint=TRIM, vary=.03)
    m.quads("dark", [[(x + .006, y0, FLOOR), (x + .006, y1, FLOOR), (x + .006, y1, top(y1)), (x + .006, y0, top(y0))]])
    m.quads("paint", [[(x, y1, FLOOR), (X1, y1, FLOOR), (X1, y1, CEIL), (x, y1, CEIL)], [(X1, y1 + .01, FLOOR), (x, y1 + .01, FLOOR), (x, y1 + .01, CEIL), (X1, y1 + .01, CEIL)]], tint=WALLS)
    with m.along((x, y0), (x, y1)):
        for s, high in ((3.3, 1.55), (4.45, 2.1)):
            a, b = s - .36, s + .36
            blocks(m, "gloss", [(a - .06, -.02, FLOOR), (b, -.02, FLOOR), (a - .06, -.022, FLOOR + high)], [(a, 0, FLOOR + high), (b + .06, 0, FLOOR + high), (b + .06, 0, FLOOR + high + .06)], "klrtb", TRIM, .01)
            blocks(m, "gloss", [(a + .08, -.012, FLOOR + c) for c in (.12, high * .5 + .05)], [(b - .08, 0, FLOOR + c) for c in (high * .5 - .05, high - .1)], "klrtb", TRIM, .01)
            lathe_knob(m, b - .05, FLOOR + high * .5)


def lathe_knob(m, x, z):
    with m.at(x, -.012, z, tip=90):
        lathe(m, "brass", [(.014, 0), (.01, .02), (.02, .035), (0, .045)], seg=8, tint="gold")


def colonnade(m):
    """Two low bookcases with a pair of posts on each, and the beam they carry."""
    for a, b in ((X0, X0 + 1.75), (3.1, 4.72)):
        box(m, "gloss", (a, PARTING - .17, FLOOR), (b, PARTING + .17, FLOOR + .08), bevel=.005, hide="b", tint=TRIM), box(m, "teak", (a - .0, PARTING - .21, FLOOR + 1.04), (b + .03, PARTING + .21, FLOOR + 1.08), bevel=.008, tint=OAK)
        for s, turn in ((1, 180), (-1, 0)):
            with m.at((a + b) / 2, PARTING, FLOOR, turn=turn):
                w = (b - a) / 2
                for z in own.bookcase(m, -w + .012, w - .012, .08, 1.0, .17, 2, tint=TRIM):
                    own.books(m, -w + .05, w - m.rnd(.1, .5), -.02, z, .3)
        for x in (a + .16, b - .16):
            porch.column(m, x, PARTING, FLOOR + 1.08, CEIL - .2, "turned", .13, TRIM)
    box(m, "gloss", (X0, PARTING - .12, CEIL - .24), (WELL[0] - .03, PARTING + .12, CEIL), bevel=.01, cut=2.5, hide="t", tint=TRIM)
    for x, way in ((X0 + 1.75 - .09, 1), (3.1 + .09, -1)):
        porch.bracket(m, x, PARTING, CEIL - .24, (way, 0), .5, "scroll", TRIM)


# where one sits -----------------------------------------------------------------------------------------------

def parlour(m):
    """A deep sofa with its back to the porch, a chair of cracked leather, the records, and a marlin nobody in this house has caught."""
    furniture.rug(m, -3.2, 3.9, 0, 3.6, 2.5, 0, "kilim")
    furniture.sofa(m, -2.7, 5.55, 0, 2.5, 180, "#8fa9a0", ("coral", "mustard"))
    cloth.towel(m, -3.55, 5.9, .74, 180, .6, .38, .3, .05, "quilt", "white")
    furniture_light.table(m, -2.7, 3.95, 0, 1.25, .65, .42, 0, PINE, "teak")
    with m.at(-2.7, 3.95, .42):
        own.bowl(m, .3, .05, 0, .16, .07, "#2f6b66", ("#d9a441", "#c7c24a", "#d9743c")), stack(m, -.35, .05, 0)
        glimpses.cups(m, .05, -.18, 0, .09, 8)
    armchair(m, -5.35, 4.75, -62, "#7a4a30"), armchair(m, -5.35, 2.85, -110, "#7a4a30")
    own.standard_lamp(m, -5.75, 5.95, 0, 1.6)
    with m.along(*SHELL.line("left", True)):          # x = y + 9.3
        cabinet(m, 12.42, 1.3)
        own.framed(m, 12.42, 1.95, .62, .8, own.bird, tint="#3a2f28")
    with m.along(*SHELL.line("front", True)):
        own.framed(m, 2.6, 1.95, .5, .66, own.leafy, "gloss", "#2f2f2f")
    with m.at(-.95, 6.3):
        gardens.potted(m, "areca", "glazed", tint="sky", plain=True)


def stack(m, x, y, z, n=4):
    """Books lying on each other."""
    for k in range(n):
        with m.at(x, y, z + .035 * k, turn=m.rnd(-14, 14)):
            box(m, "smooth", (-.13, -.1, 0), (.13, .1, .033), bevel=0, tint=m.pick(("#33506a", "#c9b98f", "#a9583c", "#e0d8c2", "#3d5b46")))


def armchair(m, x, y, turn, tint):
    """A club chair: fat arms, a loose cushion, short turned feet."""
    with m.at(x, y, 0, turn=turn):
        for lo, hi in (((-.42, -.4, .12), (.42, .4, .3)), ((-.42, -.44, .3), (.42, -.24, .86)), ((-.46, -.4, .3), (-.28, .42, .6)), ((.28, -.4, .3), (.46, .42, .6))):
            box(m, "canvas", lo, hi, bevel=.06, tint=tint)
        cloth.cushion(m, 0, .09, .29, .58, .64, .17, tint=tint, soft=.2, pinch=.01)
        for a in (-.36, .36):
            for b in (-.34, .32):
                lathe(m, "teak", [(.025, 0), (.035, .12)], a, b, 0, 7, tint="#3c2a1e")


def cabinet(m, x, w):
    """A low cabinet of records, the player on it, a loudspeaker at either end."""
    with m.at(x, -.24):
        box(m, "teak", (-w / 2, -.2, .14), (w / 2, .2, .18), bevel=.004, tint=PINE), box(m, "teak", (-w / 2, -.2, .6), (w / 2, .2, .64), bevel=.006, tint=PINE)
        for a in (-w / 2 + .012, 0, w / 2 - .012):
            box(m, "teak", (a - .012, -.19, .18), (a + .012, .19, .6), bevel=0, tint=PINE)
        m.quads("teak", [[(-w / 2, .18, .18), (w / 2, .18, .18), (w / 2, .18, .6), (-w / 2, .18, .6)]], tint="#6d4f35")
        for a in (-w / 2 + .03, .02):
            for k in range(int((w / 2 - .08) / .009)):
                if m.chance(.93):
                    m.quads("smooth", [[(a + .009 * k, -.15, .18), (a + .009 * k + .007, -.15, .18), (a + .009 * k + .007, -.15, .49), (a + .009 * k, -.15, .49)]], tint=m.pick(("#c9b98f", "#33506a", "#a5402c", "#2f2f33", "#e0d8c2", "#3d5b46", "#b98a34")))
            m.quads("smooth", [[(a, -.15, .49), (a + w / 2 - .09, -.15, .49), (a + w / 2 - .09, .15, .49), (a, .15, .49)]], tint="#b9ab8c")
        for a in (-w / 2 + .06, w / 2 - .06):
            for b in (-.15, .15):
                rod(m, "teak", (a, b, .14), (a * 1.03, b * 1.1, 0), .016, 6, end="none")
        own.records(m, .06, 0, .64), own.sleeve(m, -.37, .1, .64, 8, paint=1), own.sleeve(m, .46, .12, .64, -6, paint=0)
    for s in (-1, 1):
        barroom.speaker(m, x + s * (w / 2 + .2), -.2, 0, 0, .3, .72, .28, "#5b3d2a", ("#2b2b2c", "#2b2b2c"), "black")


def music(m):
    """The piano by the front windows, a guitar that gets more use than it does."""
    barroom.piano(m, 3.75, 6.32, 0, 180, "#3f2a20"), guitar(m, 5.2, 6.35, 0, 180, 12)
    armchair(m, 5.3, 3.75, 96, "#b9a88a")
    own.standard_lamp(m, 5.85, 5.0, 0, 1.5, "#d8b98c", lights=False)
    own.round_rug(m, 4.6, 4.2, 0, 1.15, ("#31544f", "#d8cfb8", "#c2694d", "#d8cfb8", "#31544f", "#c9a050"))
    with m.along(*SHELL.line("right", True)):
        signs_more.notice(m, "poster_regatta", 2.95, 1.72, .5, "frame")


def library(m):
    """A wall of books with a ladder that runs along it."""
    with m.along(*SHELL.line("left", True)):
        a, b = 9.3 - 1.85, 9.3 + 1.0
        for x0, x1 in ((a, (a + b) / 2), ((a + b) / 2, b)):
            for z in own.bookcase(m, x0, x1, .1, 2.34, .32, 6, tint=TRIM):
                lo, hi = x0 + .04, x1 - .04
                cut = m.rnd(lo + .5, hi) if m.chance(.55) else hi
                own.books(m, lo, cut, -.06, z, .29)
                if hi - cut > .3:
                    curio(m, (cut + hi) / 2, -.18, z)
        box(m, "gloss", (a - .05, -.36, 2.36), (b + .05, 0, 2.46), bevel=.012, hide="f", tint=TRIM), box(m, "gloss", (a - .02, -.33, 0), (b + .02, 0, .1), bevel=.004, hide="f", tint=TRIM)
        for s in (-.19, .19):
            beam(m, "teak", (a + .75 + s, -.82, 0), (a + .75 + s, -.36, 2.25), .05, .024, up=(0, 1, .2), tint=PINE)
        for t in np.linspace(.12, .9, 7):
            box(m, "teak", (a + .58, -.82 + .46 * t - .05, 2.25 * t), (a + .92, -.82 + .46 * t + .05, 2.25 * t + .022), bevel=0, tint=PINE)
    armchair(m, -4.75, -.1, -80, "#31544f"), furniture_light.round_table(m, -4.95, -1.0, 0, .24, .55, PINE, "teak", "black", 1)


def curio(m, x, y, z):
    """What stands between the books."""
    kind = m.pick(("vase", "ship", "jar"))
    if kind == "vase":
        own.vase(m, x, y, z, .24, .07, m.pick(("teal", "coral", "sky")))
    elif kind == "jar":
        glimpses.jar(m, x, y, z, .18)
    else:
        box(m, "teak", (x - .12, y - .03, z + .01), (x + .12, y + .03, z + .05), bevel=.012, tint="#6d4630"), rod(m, "teak", (x, y, z + .04), (x, y, z + .26), .004, 4)
        for s in (-1, 1):
            m.both("canvas", [[(x + s * .01, y, z + .07), (x + s * .1, y, z + .07)][::s], [(x + s * .01, y, z + .24), (x + s * .015, y, z + .24)][::s]], tint="white")


def dining(m):
    """A long table with six chairs, no two bought together, and a lamp that was a fish trap."""
    furniture.rug(m, 1.4, .3, 0, 3.0, 2.3, 90, "burlap", "straw", fringe=None)
    furniture_light.table(m, 1.4, .3, 0, 1.9, .95, .75, 90, PINE, "teak", leg=.075)
    for x, y, turn, tint in ((.62, .85, -92, "#c65a3e"), (.6, -.2, -84, "#e9e4d6"), (2.2, .8, 88, "#2f6b66"), (2.25, -.25, 101, "#e9e4d6"), (1.4, 1.62, 178, "#d9a441"), (1.42, -1.05, 4, "#2f6b66")):
        furniture_light.chair(m, x, y, 0, turn, tint, "slats")
    with m.at(1.4, .3, .75):
        cloth.dropped(m, 0, 0, 0, .4, 1.5, "plain", "#d8cfb8", crumpled=.04, second="#2f6b66", stripes="ends")
        own.vase(m, .0, .1, .005, .24, .1, "#3a6f86", flowers)
        for x, y in ((-.28, .55), (-.28, -.5), (.28, .5)):
            own.plate(m, x, y, .004, .13, "#e9e6dc")
    with m.at(1.4, .3):
        basket_lamp(m, 1.72, CEIL - FLOOR)


def flowers(m):
    """Three branches of something red in a vase."""
    for a in (20, 130, 255):
        r = math.radians(a)
        rod(m, "plastic", (0, 0, -.1), (.1 * math.cos(r), .1 * math.sin(r), .2), .004, 4, end="none", tint="#5b7a46")
    gardens.tuft(m, "redflower", ((.05, 0, .08), (-.05, .04, .1), (0, -.06, .05)), .2, 3)


def basket_lamp(m, z, top, r=.27):
    """A cane basket turned upside down over a bulb."""
    shape = [(r * math.sqrt(1 - (t * .93) ** 2.4), .34 * t) for t in np.linspace(0, 1, 7)]
    lathe(m, "wicker", [(q + .006, z + .006 * (k == 6)) for k, (q, z) in enumerate(shape)] + [(0, .35)], 0, 0, z, 18, limit=60, tint="#c9a878")
    lathe(m, "wicker", [(0, .335), *((q - .004, z) for q, z in shape[::-1]), (shape[0][0] + .006, 0)], 0, 0, z, 18, limit=60, tint="#e8cfa0")
    rod(m, "plastic", (0, 0, z + .33), (0, 0, top), .006, 5, end="none", tint="charcoal")
    stuff, paint = lamps.glow(True, "#ffdfa6")
    lathe(m, stuff, [(0, .08), (.05, .11), (.05, .17), (0, .22)], 0, 0, z, 10, tint=paint)


def entry(m):
    """Just inside the door: a runner, a lantern, hooks with two hats, a bench for taking off one's shoes."""
    furniture.rug(m, 0, 4.5, 0, 2.9, .95, 90, "ragrug", fringe=None)
    with m.at(0, 0, CEIL - FLOOR):
        lamps.onion_lantern(m, 0, 4.9, 0, .32, .95, tint="#8a6b3a")
    with m.along(*SHELL.line("front", True)):
        box(m, "teak", (7.6, -.045, 1.62), (8.1, -.012, 1.72), bevel=.006, tint=OAK)
        for x in (7.72, 7.98):
            with m.at(x, -.1, 1.6, tip=-70):
                glimpses.hat(m, 0, 0, 0, "straw" if x < 7.8 else "#8f7a55", 14)
