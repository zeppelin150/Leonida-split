"""What the great arch of the Old Coast Guard Offices holds now: a dark metal shop front with its doors open, and behind it the first hall of the market, as far as one sees in."""
import math

import numpy as np

from parts.cloth import garment
from parts.doors import Door
from parts.fittings import ceiling_fan
from parts.rooms import cell, hat, pane, pendant, slice_of
from parts.signs_more import notice
from parts.windows import awning
from pictures.signs import place
from shop import letters
from shop.outline import fill, lines
from shop.solids import beam, box, floor, lathe, rod

from .lm_brick_guard_palms import shark
from .lm_brick_guard_plan import IRON, LIME, WHITE
from .lm_brick_work import face, follow, slab

HALF, FAR, HIGH, DOOR = 3.5, 6.6, 4.9, .96                   # half the hall's width, how deep and how high it is, half the width of its doors
DYES = ("coral", "teal", "yellow", "cream", "navy", "aqua", "pink", "oxblood", "lime")
CARDS = ("poster_marlin", "poster_regatta", "poster_music", "poster_crab", "map", "poster_domino")


def market(m, u):
    """Fills the arch: the front first, then the hall."""
    y, bar = .4, 2.42
    metal = dict(up=(0, -1, 0), bevel=.005, cut=9., end="none", tint=IRON)
    follow(m, u, u.clay, [(0, y), (-.08, y), (-.08, y + .09), (0, y + .09)], IRON, stuff="gloss")
    for x in (-2.25, -DOOR - .034, DOOR + .034, 2.25):          # the door's own lining is hidden in these and in the bar
        top = u.spring + u.rise * math.sqrt(max(0, 1 - (x / (u.w / 2)) ** 2))
        beam(m, "gloss", (x, y + .045, 0), (x, y + .045, top - .03), .075, .09, **metal)
    for z, half in ((bar, u.w / 2 - .05), (3.45, 2.02)):
        beam(m, "gloss", (-half, y + .045, z), (half, y + .045, z), .09, .09, **metal)
    for s in (-1, 1):
        a, b = sorted((s * (DOOR + .07), s * 2.22))
        box(m, "gloss", (a, y + .02, 0), (b, y + .07, .32), bevel=.006, hide="lrb", tint=IRON)
        glass(m, [(a, .32), (b, .32), (b, bar - .04), (a, bar - .04)], y + .05)
    glass(m, [(u.w / 2 - .06, bar), *[(x, z) for x, z in u.edge(-.07) if z > bar + .02], (.06 - u.w / 2, bar)], y + .05)
    with m.at(0, y, .0):
        Door(2 * DOOR, bar - .041, "glass", IRON, double=True, ajar=82., knob="pull", step=False, case="none", trim=IRON, deep=.065, through=True).draw(m)
    words(m, y + .04)
    u.back(m)
    with m.at(0, u.deep, 0):
        hall(m, u)


def glass(m, shape, y):
    """Clear glass of any outline."""
    pts, t = fill(np.array(shape, float))
    m.put("glass", np.insert(pts, 1, y, axis=1), t, np.repeat([(0., -1, 0)], len(pts), 0), pts, tint=(.55, .68, .68), fade=.16)


def words(m, y):
    """What is stuck on the glass over the doors and beside them."""
    for text, font, high, z, ink in (("HARBOR MARKET", "slab", .23, 3.72, "gold"), ("35 SHOPS. 31 SELL T-SHIRTS", "block", .12, 2.58, "white")):
        q = [(ink, letters.moved(letters.lay(text, font, high), 0, z))]
        letters.flat(m, "gloss", q, y)
        with m.at(0, y, turn=180, mirror=True):              # the same letters from inside, back to front
            letters.flat(m, "gloss", q, -.0004)
    for piece, x, z, w in (("open", -1.62, 1.55, .5), ("camera", 1.25, .62, .2), ("poster_music", 1.72, 1.35, .62)):
        with m.at(0, y - .004):
            notice(m, piece, x, z, w, "stuck", lean=0)
            a, b = w / 2 - .0005, w * place(piece)[2] / place(piece)[1] / 2 - .0005          # its other side, a little smaller, or that one's back shows at the edge
            m.quads("paint", [[(x + a, -.0042, z - b), (x - a, -.0042, z - b), (x - a, -.0042, z + b), (x + a, -.0042, z + b)]], tint="#d8d4c8")


# the hall --------------------------------------------------------------------------------------------------------------

def hall(m, u):
    """Brick underfoot, whitewashed walls, dark boards overhead, and two more shops at the far end."""
    xs, ys = lines(-HALF, HALF, 1.4), lines(0, FAR, 1.4)
    floor(m, "brickfloor", [(-HALF, -.6), (HALF, -.6), (HALF, FAR), (-HALF, FAR)], .012, cut=1.4, tint="#c9a795")
    m.grid("paint", [[(x, y, HIGH) for x in xs[::-1]] for y in ys], tint="#5d574d")
    for a, b in (((-HALF, FAR), (HALF, FAR)), ((-HALF, 0), (-HALF, FAR)), ((HALF, FAR), (HALF, 0))):
        with m.along(a, b):
            face(m, LIME, slab(math.dist(a, b), 0, HIGH), cut=1.6)
    half = u.w / 2
    for a, b in ((-HALF, -half), (half, HALF)):
        face(m, LIME, slab(b - a, 0, HIGH, a), flip=True)
    face(m, LIME, slab(u.w, u.h, HIGH, -half), flip=True)
    fittings(m)


def fittings(m):
    """Beams, the two shops at the end, goods along the walls, lamps, a fan, two racks of cards and the shark."""
    for y in np.arange(.9, FAR, 1.5):
        beam(m, "bare", (-HALF, y, HIGH - .12), (HALF, y, HIGH - .12), .16, .22, bevel=.01, end="none", tint="#6b6153")
    for x, text, tint, room, part in ((-1.72, "T-SHIRTS", "teal", "shop", (0, 1)), (1.72, "MORE T-SHIRTS", "oxblood", "dive", (.2, .89))):
        with m.at(x, FAR):
            stall(m, text, tint, slice_of(cell(m, room), *part))
    over_the_door(m)
    for s in (-1, 1):
        with m.along((s * HALF, FAR), (s * HALF, 0)) if s > 0 else m.along((s * HALF, 0), (s * HALF, FAR)):
            shirts(m, .5 if s < 0 else FAR - 2.9), goods(m, 3.1 if s < 0 else .5)
        pendant(m, s * 1.9, 1.3, HIGH - .1, 1.1, .22, "bottle"), pendant(m, s * 1.9, 4.2, HIGH - .1, 1.1, .22, "bottle", lit=False)
    ceiling_fan(m, 0, 4.6, HIGH - .1, .8, .75, tint="white", light=False)
    spinner(m, -1.55, 1.15, .012), spinner(m, 1.6, 1.3, .012)


def stall(m, text, tint, place):
    """A lit shop at the end of the hall: a painted front round one wide picture of a shop, its name over it, an awning."""
    half, top = 1.5, 2.5
    for a, b in (((-half, 0), (-half, 3.1)), ((half, 0), (half, 3.1))):
        beam(m, "gloss", (a[0], -.05, a[1]), (b[0], -.05, b[1]), .18, .1, up=(0, -1, 0), bevel=.01, hide="b", tint=tint)
    box(m, "gloss", (-half, -.106, top), (half, 0, 3.106), bevel=.01, hide="f", tint=tint), box(m, "gloss", (-half, -.06, 0), (half, 0, .45), bevel=.01, hide="f", tint=tint)
    pane(m, place, -half + .09, .45, half - .09, top, (-half, .3, half, top), -.012, 1.)
    letters.flat(m, "gloss", [("cream", letters.moved(letters.lay(text, "slab", fit=(2.5, .3)), 0, 2.82))], -.11)
    awning(m, 2.7, .6, .3, tint, "cream", .22, .14, z=top + .02, y=-.1)


def over_the_door(m):
    """A shark. It hangs over the door, is made of plastic, and is for sale like everything else."""
    for x in (-.95, .6):
        rod(m, "iron", (x, 1.95, HIGH - .2), (x, 1.95, 3.5), .006, 4, tint="silver")
    with m.at(-.1, 1.95, 3.42, turn=4, lean=3):
        shark(m, 2.9)
    for x in (-.2, .3):
        rod(m, "iron", (x, 1.9, 3.2), (x, 1.9, 2.5), .003, 4, tint="silver")
    with m.at(.05, 1.9, 2.36, turn=-4):
        box(m, "paint", (-.34, -.006, -.17), (.34, .006, .17), bevel=.003, tint="yellow")
        letters.flat(m, "paint", [("red", letters.lay("EVERYTHING|MUST SINK", "heavy", fit=(.6, .25)))], -.0095)


def shirts(m, x, wide=2.3):
    """A rail of shirts along the wall, and a row of them pinned over it, no two of one colour."""
    for a, b in (((x, -.45, 0), (x, -.45, 1.55)), ((x + wide, -.45, 0), (x + wide, -.45, 1.55)), ((x - .02, -.45, 1.55), (x + wide + .02, -.45, 1.55))):
        rod(m, "chrome", a, b, .016, 6)
    for k in range(9):
        with m.at(x + .15 + k * (wide - .3) / 8, -.45, 1.53, turn=90 + m.rnd(-14, 14)):
            garment(m, "shirt", "plain", m.pick(("coral", "teal", "yellow", "white", "royal", "pink", "black", "orange")))
    for k in range(4):
        with m.at(x + .3 + k * .58, -.03, 2.75):
            garment(m, "shirt", "plain", m.pick(("coral", "aqua", "yellow", "white", "pink", "lime")))


def goods(m, x, wide=2.6):
    """White shelves along the wall with jars, bottles and hats."""
    for z in (.1, .62, 1.14, 1.66, 2.16):
        box(m, "paint", (x, -.36, z - .03), (x + wide, 0, z), bevel=.004, hide="f", tint=WHITE)
    for s in (0, 1):
        box(m, "paint", (x + s * wide - .02, -.37, 0), (x + s * wide + .02, 0, 2.2), bevel=.004, hide="b", tint=WHITE)
    for z in (.1, .62, 1.14, 1.66):
        stock(m, x + .06, x + wide - .06, z, .4)
    for k in range(3):
        hat(m, x + .5 + k * .8, -.19, 2.34, m.pick(("straw", "sand", "white")), 9)


def stock(m, x, end, z, high):
    """A full shelf: piles of folded shirts and packets with labels, 10 to 40 triangles each."""
    while x < end - .2:
        if m.chance(.55):
            for k in range(m.pick((3, 4, 6))):
                box(m, "canvas", (x + m.rnd(0, .01), -.33, z + k * .045), (x + .25 - m.rnd(0, .01), -.08, z + k * .045 + .042), bevel=0, hide="bf", tint=m.pick(DYES), vary=.08)
            x += .28
        else:
            w, h, tint = m.rnd(.1, .2), high * m.rnd(.5, .95), m.pick(DYES)
            box(m, "gloss", (x, -.3, z), (x + w, -.1, z + h), bevel=0, hide="bf", tint=tint, vary=.08)
            m.quads("gloss", [[(x + w * a, -.303, z + h * b) for a, b in ((.15, .3), (.85, .3), (.85, .72), (.15, .72))]], tint="cream" if tint != "cream" else "navy")
            x += w + .02


def spinner(m, x, y, z, high=1.7):
    """A rack of postcards that turns: four sides of cards on a pole."""
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, "iron", [(.24, 0), (.24, .02), (.03, .05), (.018, .07), (.018, high), (0, high + .02)], seg=10, limit=40, tint=IRON)
        cards = iter(range(99))
        for turn in range(0, 360, 90):
            with m.at(turn=turn), m.at(0, -.17):
                box(m, "iron", (-.19, 0, .62), (.19, .012, high), bevel=0, tint="#4a4d4e")
                for r in range(5):
                    for c in range(3):
                        notice(m, CARDS[(next(cards) * 5 + r) % len(CARDS)], -.12 + .12 * c, .74 + .2 * r, .1, "stuck", y=-.002, lean=m.rnd(-4, 4))
