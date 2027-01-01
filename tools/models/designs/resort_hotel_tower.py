"""The tower of El Colonial: the doors to the garden, a window as high as the stairs in a frame of carved stone, the lift's dial, as large as a cart's wheel, the name, and on top a
loggia under tiles. The dial has stood between the third floor and the fourth since the night the lift did."""
import math

import numpy as np

from parts import arcades, furniture_light, household_more, lamps, mouldings, street, tops
from parts.arched import Arched
from parts.orders import column
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.solids import beam, box, floor, lathe, panel, plate

from .resort_hotel_kit import attic, awning, eaves, french, ledge, quoins, rail, rows, sash, sill, sills, tall, two_ends, wall
from .resort_hotel_plan import BRASS, DECK, EAVE, FLOORS, INK, LOGGIA, LOGGIA_TOP, MAIN, ROSY, TILE, TOWER, TOWER_BACK, TOWER_X, TRIM, WALK

LONG, TOP = 2 * TOWER_X, 28.
DIAL = 15.1


def tower(m):
    with m.along((TOWER_X, TOWER), (-TOWER_X, TOWER)):
        front(m)
    for s in (-1, 1):
        with m.along(*(((TOWER_X, TOWER_BACK), (TOWER_X, TOWER)) if s > 0 else ((-TOWER_X, TOWER), (-TOWER_X, TOWER_BACK)))):
            flank(m, s)
    with m.along((-TOWER_X, TOWER_BACK), (TOWER_X, TOWER_BACK)):
        wall(m, LONG, EAVE, TOP, [(x, TOP - 2.9, attic()) for x in (4., 8.28, 12.5)], ROSY, .3)
        eaves(m, 0, LONG, TOP + .1)
    belvedere(m)


def front(m):
    xs = (2.75, LONG / 2, LONG - 2.75)
    units = [(xs[0], WALK, french(1.9, 3., "lobby", False)), (xs[2], WALK, french(1.9, 3., "lobby", False)), (xs[1], WALK, Arched(3.4, 3.4, "door", wall=("stucco", ROSY), trim=TRIM, style="glass", tint="#7a4a2c", side=.55, key=True, room="lobby"))]
    units += [(x, FLOORS[0] + .04, tall(room="suite")) for x in (xs[0], xs[2])] + [(xs[1], FLOORS[0] + .04, french(1.9, 2.75, "club"))]
    units += [(xs[1], 8.75, Arched(2.3, 4.1, "light", wall=("stucco", ROSY), trim=TRIM, sash=TRIM, wide=.2, room="lobby", panes=(4, 5), rays=5, plain=True))]
    five = (2.75, 5.5, LONG / 2, LONG - 5.5, LONG - 2.75)
    units += rows(xs[::2], (1, 2, 3), .72, lambda: sash(m)) + rows(five, (5,), .75, lambda: attic(1.15, 2.))
    units += [(LONG / 2 + d, 24.6, attic(.95, 1.9)) for d in (-5.5, -3.3, -1.1, 1.1, 3.3, 5.5)]
    holes = wall(m, LONG, WALK, TOP, units, ROSY, .28)
    for f in (1, 2, 3):
        sills(m, xs[::2], FLOORS[f] + .72)
        for x in xs[::2]:
            awning(m, x, FLOORS[f] + 2.62, faded=f == 2)
    sills(m, five, FLOORS[5] + .75, 1.15)
    for z, h, out in ((FLOORS[1] - .12, .22, .1), (19.45, .26, .16), (23.75, .3, .18)):
        ledge(m, 0, LONG, z, h, out)
    box(m, "smooth", (1., -.1, 24.2), (LONG - 1., 0, 24.594), bevel=.02, hide="f", cut=3., tint=TRIM)
    two_ends(m, LONG, DECK + .1, TOP - .8)
    eaves(m, 0, LONG, TOP + .1)
    frame(m, LONG / 2)
    with m.at(LONG / 2, 0, DIAL):
        dial(m)
    name(m)
    band(m, "splash", 0, LONG, DECK, .7, .5, holes=holes)


def frame(m, x):
    """Carved stone round the high window: twisted columns on brackets, a broken gable, a shell, swags, the mask of somebody's mother-in-law."""
    for s in (-1, 1):
        px = x + s * 1.85
        mouldings.console(m, px, 8.0, .46, .62, .44, stuff="smooth", tint=TRIM)
        box(m, "smooth", (px - .3, -.5, 8.6), (px + .3, 0, 8.8), bevel=.03, hide="f", tint=TRIM)
        column(m, px, -.24, 8.8, 12.05, "twisted", .17, tint=TRIM, stuff="smooth", plain=True)
        box(m, "smooth", (px - .34, -.54, 12.05), (px + .34, 0, 12.4), bevel=.04, hide="f", tint=TRIM)
        arc = [(px + s * .34 - s * 2.0 * t, 12.4 + 1.15 * math.sin(t * math.pi / 2) ** 1.3) for t in np.linspace(0, 1, 9)]
        line = arc + [(a, z + .3) for a, z in arc[::-1]]
        plate(m, "smooth", line if s < 0 else line[::-1], .5, y=-.5, limit=40, tint=TRIM)
        mouldings.carved(m, "volute", px - s * 1.1, 13.55, .5, flip=s < 0, y=-.5, bulge=.08, tint="bone")
        mouldings.carved(m, "swag", x + s * .75, 8.35, 1.3, y=-.03, bulge=.06, tint="bone")
        stain(m, "drip", px, 8., .9, 2.3, .6)
    mouldings.carved(m, "shell", x, 13.05, 1.05, y=-.12, bulge=.2, tint="bone")
    box(m, "smooth", (x - 1.5, -.3, 8.58), (x + 1.5, 0, 8.76), bevel=.03, hide="f", tint=TRIM)
    mouldings.carved(m, "mask", x, 8.25, .62, y=-.1, bulge=.12, tint="bone")


def dial(m, r=1.55):
    """The lift's dial: half a wheel of brass and enamel, eight marks, a hand as long as an oar."""
    a = np.radians(np.linspace(0, 180, 25))
    half = lambda far, foot=-.42: np.array([(far, foot)] + [(far * math.cos(v), far * math.sin(v)) for v in a] + [(-far, foot)])[::-1]
    plate(m, "brass", half(r + .24, -.56)[::-1], .2, y=-.2, limit=40, tint=BRASS)
    panel(m, "led", half(r + .06)[::-1], y=-.206, cut=9., tint="#fbe9c2")
    marks = ("PB", "1", "2", "3", "4", "5", "6")
    for k, mark in enumerate(marks):
        v = math.radians(168 - 26 * k)
        writing.flat(m, "gloss", [(INK, moved(lay(mark, "roman", .36), 1.24 * math.cos(v) * r / 1.55, 1.24 * math.sin(v) * r / 1.55))], -.212)
    for k in range(13):
        v = math.radians(168 - 13 * k)
        beam(m, "brass", (.86 * math.cos(v), -.212, .86 * math.sin(v)), (.98 * math.cos(v), -.212, .98 * math.sin(v)), .03, .01, up=(0, 1, 0), bevel=0, tint=BRASS)
    v = math.radians(168 - 26 * 3.45)                                   # between three and four
    beam(m, "gloss", (-.34 * math.cos(v), -.27, -.34 * math.sin(v)), (1.02 * math.cos(v), -.27, 1.02 * math.sin(v)), .13, .03, up=(0, 1, 0), bevel=0, taper=.25, tint="#a3262c")
    with m.at(0, -.2, 0, tip=90):
        lathe(m, "brass", [(.2, 0), (.19, .07), (.1, .12), (0, .13)], seg=12, limit=60, tint=BRASS)
    writing.flat(m, "gloss", [(INK, moved(lay("ASCENSOR", "roman", fit=(1.7, .2)), 0, -.24))], -.212)
    stain(m, "rustrun", .9, -.56, .5, 1.4, .6), stain(m, "rustrun", -1.1, -.56, .4, 1., .5)


def name(m):
    """The name in letters of iron, a pale glow behind each after dark."""
    word = moved(lay("EL COLONIAL", "roman", fit=(13.6, 1.5)), LONG / 2, 18.35)
    writing.flat(m, "led", [("#ffe9bd", grown(word, .05))], -.008)
    writing.raised(m, "gloss", word, .12, -.09, tint=INK, edge="#1b322d", loose=.3)
    for letter in word[::2]:
        x = float(np.mean(letter[0][:, 0]))
        stain(m, "rustrun", x, 17.6, .5, m.rnd(.6, 1.3), .5)


def flank(m, s):
    """The tower's sides, over the roof of the long house."""
    long = TOWER - TOWER_BACK
    near = (lambda y: y - TOWER_BACK) if s > 0 else (lambda y: TOWER - y)
    units = [(near(6.5), FLOORS[f] + .72, sash(m)) for f in (1, 2, 3, 4)] + [(near(y), 24.9 if y < 5 else 24.6, attic(.95, 1.7)) for y in (6.3, 3.6, .9)]
    wall(m, long, DECK, TOP, units, ROSY, .25)
    for f in (1, 2, 3, 4):
        sill(m, near(6.5), FLOORS[f] + .72)
    a, b = sorted((near(MAIN), near(TOWER)))
    wall(m, b, WALK, DECK, (), ROSY, .2, x0=a)
    mid = (a + b) / 2
    street.poster_case(m, x=mid, z=WALK + .8, w=.95, h=1.45, lit=False), lamps.coach_lantern(m, mid, 0, WALK + 3.1, .55, "black", plain=True, lights=False)
    eaves(m, 0, long, TOP + .1)
    quoins(m, near(TOWER), DECK + .1, TOP - .8, -1 if s > 0 else 1)
    for z in (19.45, 23.75):
        ledge(m, 0, long, z, .28, .16)


# the loggia on top ----------------------------------------------------------------------------------------------------------------

def belvedere(m):
    """Arches on four sides with balusters between them, twin columns, a floor of red tiles, and the best view in the islands, for those who take the stairs."""
    x, y0, y1, out = TOWER_X + .1, TOWER_BACK - .1, TOWER + .1, .55
    low = [(x + out, y0 - out), (x + out, y1 + out), (-x - out, y1 + out), (-x - out, y0 - out)]
    mouldings.moulding(m, low, "cornice", z=TOP, h=LOGGIA - TOP, out=.22, closed=True, stuff="smooth", tint=TRIM, joint=0, steps=1)
    floor(m, "terracotta", low, LOGGIA - .002, cut=2.5), floor(m, "smooth", low, TOP + .01, cut=3., flip=True, tint=TRIM)
    rail(m, [low[0], low[1], low[2], low[3], low[0]], LOGGIA, .9, .38, 2.9)
    for a, b, n in ((low[1], low[2], 5), (low[3], low[0], 5), (low[0], low[1], 3), (low[2], low[3], 3)):
        a, b = (np.array(p) * (1, 1) - np.sign(np.array(p) - (0, 2.5)) * 1.0 for p in (a, b))
        with m.along(tuple(a), tuple(b)):
            side(m, float(np.hypot(*(b - a))), n, .51 if n == 3 else 0)
    inner = np.array(low) - np.sign(np.array(low) - (0, 2.5)) * 1.05
    floor(m, "paint", inner, LOGGIA_TOP - .06, cut=3., flip=True, tint="#6f9a8c")
    with m.at(0, (TOWER + TOWER_BACK) / 2, 0, turn=90):
        w, d = TOWER - TOWER_BACK - .7, LONG - .7
        planes = tops.hip(m, w, -d / 2, d / 2, LOGGIA_TOP, 3.1, TILE, .85)
        tops.under_eaves(m, planes, 3.1 / (w / 2), .85, TRIM)
    for s in (-1, 1):
        lathe(m, "gloss", [(.36, -.2), (.3, .1), (.12, .25), (.1, .5), (.24, .7), (.26, .9), (.1, 1.1), (.05, 1.5), (0, 2.1)], s * 2.6, 2.5, LOGGIA_TOP + 3.25, 10, limit=60, tint="#6fa08c")
    company(m)


def side(m, long, n, inset):
    """One side of it; inset keeps the short ones clear of the corners of the long ones."""
    z = LOGGIA
    openings = arcades.bays(long, [1] * n, .5, 1.1)
    with m.at(inset, 0, 0):
        arcades.arches(m, long - 2 * inset, LOGGIA_TOP, [(a - inset, b - inset) for a, b in openings], z + 2.35, deep=.5, tint=ROSY, inside=ROSY, band_=(.14, .05, "smooth", TRIM), age=.15, steps=8)
    for k, (a, b) in enumerate(arcades.between(long, openings)):
        if k in (0, n):
            box(m, "stucco", (a + inset * (not k), 0, z), (b - inset * (k > 0), .5, z + 2.37), bevel=0, hide="bt", tint=ROSY)
            box(m, "smooth", (a + .03 + inset * (not k), -.05, z + 2.2), (b - .03 - inset * (k > 0), .55, z + 2.38), bevel=0, tint=TRIM)
        else:
            column(m, (a + b) / 2, .25, z, z + 2.37, "tuscan", .17, tint=TRIM, stuff="smooth", plain=True)
    ledge(m, 0, long, LOGGIA_TOP - .36, .36, .25, "cornice")


def company(m):
    """What the watchers of ships have left up here."""
    with m.at(0, 0, LOGGIA):
        lamps.spanish_lantern(m, 0, 2.5, LOGGIA_TOP - LOGGIA - .1, .9, 1.9, plain=True)
        household_more.telescope(m, 5.6, 6.6, 0, 20, 8)
        for x, y, t in ((4.6, 5.4, 160), (-3.4, 5.9, 185), (-4.6, 5.6, 215)):
            furniture_light.chair(m, x, y, 0, t, "white")
        furniture_light.round_table(m, -4., 6.5, 0, .38, things=4)
