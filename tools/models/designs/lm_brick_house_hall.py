"""Doors under half-round lights, and the entrance hall of the Old Costume House as far as one sees into it from the steps."""
import math

import numpy as np

from parts.doors import Door
from parts.mouldings import moulding
from parts.rooms import cell, pane, pendant
from parts.signs_more import notice
from shop.outline import lines
from shop.solids import beam, box, lathe, tube

from .lm_brick_house_dolls import gown, tailcoat
from .lm_brick_plan import BF, FLOOR, OLIVE, SASH
from .lm_brick_work import follow, plate, up

WIDE, DEEP, HIGH = 3.1, 4.6, 3.95          # half the hall's width, how far it goes back, and how high it is
GATE, GATE_SPRING = 2.3, up(34)            # the front door: how wide its arch is, and where the arch starts
WALL, WOOD = "#6f9182", "#8a5a38"
COVE = [(0, 0), (.12, .08), (.3, .45), (.78, .74), (1, .8), (1, 1)]          # the cornice


def doorway(open_=False, style="glass", tint=SASH, room="lobby"):
    """What fills a round-headed doorway: a frame, a beam where the arch starts, a fan of glass over it and two leaves."""
    def draw(m, u):
        y, half, top = u.deep - .1, u.w / 2, u.spring
        follow(m, u, u.clay, [(0., y), (-.114, y), (-.114, y + .1)], OLIVE, stuff="gloss")
        beam(m, "gloss", (-half + .05, y + .03, top), (half - .05, y + .03, top), .15, .12, up=(0, -1, 0), bevel=.01, end="none", tint=OLIVE)
        fan(m, u, y + .05, room)
        wide, high = u.w - .22, top - .08
        door = Door(wide, high, style, tint, double=True, ajar=84. if open_ else 0., knob="pull" if style == "glass" else "brass", step=False, case="none", trim=OLIVE, deep=.1,
                    through=open_, room=room)
        with m.at(0, y, .02):
            door.draw(m)
    return draw


def fan(m, u, y, room):
    """The half-round light: one sheet of glass, a ring and five bars running to the middle."""
    half, top = u.w / 2 - .11, u.spring + .07
    follow(m, u, u.clay, [(-.11, y - .02), (-.16, y - .02), (-.16, y + .02)], SASH, legs=False, stuff="gloss")
    pane(m, cell(m, room), -half, top, half, u.h - .1, (-half, top - 1., half, u.h), y + .012, .7)
    c = np.array([0, y - .005, top])
    for a in np.radians(np.linspace(0, 180, 7)[1:-1]):
        way = np.array([np.cos(a), 0, np.sin(a)])
        beam(m, "gloss", c + way * .2, c + way * (half - .03), .035, .025, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint=SASH)
    lathe_half(m, c, .22)


def lathe_half(m, c, r):
    a = np.linspace(0, np.pi, 9)
    for r0, r1 in ((r - .04, r), (0, .05)):
        net = [[c + (q * np.cos(k), -.014, q * np.sin(k)) for k in a[::-1]] for q in (r0, r1)]
        m.grid("gloss", net, tint=SASH)


# the hall ------------------------------------------------------------------------------------------------------------------

def hall(m):
    """Chequered floor, panelled walls, a ticket desk, and a gown on a round step under a lamp."""
    y0, y1, low, high = BF - .28, BF - .28 - DEEP, FLOOR, FLOOR + HIGH
    shell(m, y0, y1, low, high)
    with m.at(.0, y1 + 1.25, low):
        for r, z0, z1 in ((1., 0, .16), (.96, .16, .2)):
            lathe(m, "varnish", [(r, z0), (r, z1 - .02), (r - .02, z1), (0, z1)], seg=28, tint=WOOD)
        with m.at(0, 0, .2, turn=180 + 24):
            gown(m, "coral", "cream", "teal", fine=.42)
        ropes(m, 1.25)
    with m.at(-2.15, y1 + 1.1, low, turn=180 - 30):
        tailcoat(m, "#3a2433", fine=.35, arms=False)
    desk(m, 2.2, y0 - 1.7, low)
    pendant(m, 0, y1 + 2.5, high, 1.05, .26, "cream")
    with m.along((WIDE, y1), (-WIDE, y1), low):
        for x, piece in ((1.1, "poster_regatta"), (2 * WIDE - 1.1, "poster_music")):
            notice(m, piece, x, 2.05, .78, "frame")
        drapes(m)


def drapes(m):
    """Red curtains held back on either side of the gown."""
    for s in (-1, 1):
        t = np.linspace(0, 1, 15)[::s]
        net = [[(WIDE + s * (.55 + .62 * k - .42 * (1 - k) * tie), -.05 - .035 * (1 + np.sin(k * 30)), z) for k in t] for z, tie in ((.06, 0), (.7, -.15), (1.15, -.55), (1.7, -.1), (2.4, .7), (3.1, 1.25))]
        m.grid("canvas", net, tint="oxblood")
    box(m, "gloss", (WIDE - 1.3, -.16, 3.06), (WIDE + 1.3, 0, 3.24), bevel=.02, tint="gold")


def shell(m, y0, y1, low, high):
    """Its floor, walls and ceiling, seen from inside."""
    xs, ys = lines(-WIDE, WIDE, 1.3), lines(y1, y0, 1.2)
    m.grid("checker", [[(x, y, low + .012) for x in xs] for y in ys], None, [[(x, y) for x in xs] for y in ys])
    m.grid("smooth", [[(x, y, high) for x in xs[::-1]] for y in ys], tint="cream")
    for a, b in (((WIDE, y0), (WIDE, y1)), ((WIDE, y1), (-WIDE, y1)), ((-WIDE, y1), (-WIDE, y0))):
        with m.along(a, b, low):
            panelled(m, math.dist(a, b))
    with m.along((-WIDE, y0), (WIDE, y0), low):
        way_out(m)


def way_out(m):
    """The wall one came in by, as the hall sees it: panels on both sides of the open door, and a case of dark wood up to the cornice that hides the door's own frame.
    The green over the door stands a little forward, before the half-round light."""
    half, top = GATE / 2 - .114, GATE_SPRING - .06
    side = WIDE - half - .06
    for x in (0, 2 * WIDE - side):
        with m.at(x):
            panelled(m, side)
    m.grid("smooth", [[(x, -.024, z) for x in (side, 2 * WIDE - side)] for z in lines(top, HIGH, 1.)], tint=WALL)
    with m.at(side):
        moulding(m, 2 * (WIDE - side), COVE, HIGH - .2, .2, .14, joint=0, stuff="smooth", tint="cream")
    for s in (-1, 1):
        x0, x1 = sorted((WIDE + s * half, WIDE + s * (half + .18)))
        box(m, "varnish", (x0, -.055, 0), (x1, .04, HIGH - .17), bevel=.014, hide="tbf", tint=WOOD)
    box(m, "varnish", (WIDE - half, -.05, top - .006), (WIDE + half, .04, top + .18), bevel=.014, hide="lrf", tint=WOOD)
    with m.at(WIDE, -.024, top + .5):
        plate(m, "MIND YOUR TRAIN", 1.3, .2, ink="gold", tint="#3f271a", stuff="varnish")


def panelled(m, long):
    """One wall: dark panels to the height of a chair, green above them, a cornice. Its mouldings are simple ones, as it is seen from the door."""
    for z0, z1, stuff, tint, y in ((0, 1.15, "varnish", WOOD, 0.), (1.07, HIGH, "smooth", WALL, .03)):
        m.grid(stuff, [[(x, y, z) for x in lines(-y, long + y, 1.1)] for z in lines(z0, z1, 1.)], tint=tint)          # the deeper one runs on into the corners
    count = round(long / .62)
    for k in range(count):
        x = (k + .5) * long / count
        raised(m, x - .22, .24, x + .22, 1.)
    for kind, z, high, out, stuff, tint in (([(1, 0), (1, .75), (0, 1)], 0, .18, .03, "varnish", WOOD), ([(0, 0), (1, .5), (1, 1), (0, 1)], 1.12, .07, .05, "varnish", WOOD), (COVE, HIGH - .2, .2, .14, "smooth", "cream")):
        moulding(m, long, kind, z, high, out, joint=0, stuff=stuff, tint=tint)
    m.quads("smooth", [[(0, .03, HIGH - .199), (long + .03, .03, HIGH - .199), (long + .03, 0, HIGH - .199), (0, 0, HIGH - .199)]], tint=WALL)          # behind the foot of the cornice


def raised(m, x0, z0, x1, z1, out=.014):
    """A panel that stands out of the wood with sloping edges: 10 triangles."""
    a = np.array([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)])
    b = np.array([(x0 + .02, -out, z0 + .02), (x1 - .02, -out, z0 + .02), (x1 - .02, -out, z1 - .02), (x0 + .02, -out, z1 - .02)])
    m.quads("varnish", [b, *([a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for k in range(4))], tint=WOOD)


def ropes(m, r):
    """Four brass posts and a red rope, so that nobody treads on the hem."""
    spots = [(r * np.cos(a), r * np.sin(a)) for a in np.radians((200, 250, 290, 340)) * -1]
    for x, y in spots:
        lathe(m, "brass", [(.13, 0), (.13, .015), (.03, .04), (.018, .06), (.018, .86), (.032, .88), (.032, .92), (0, .95)], x, y, 0, 12, tint="gold")
    for (ax, ay), (bx, by) in zip(spots, spots[1:]):
        t = np.linspace(0, 1, 8)
        tube(m, "canvas", np.stack([ax + (bx - ax) * t, ay + (by - ay) * t, .84 - .22 * np.sin(np.pi * t)], -1), .016, 6, tint="oxblood")


def desk(m, x, y, z):
    """Where the tickets are sold: panels, a top of dark wood, a till, a lamp and a stand of cards."""
    from parts.rooms import lamp, row
    with m.at(x, y, z):
        box(m, "varnish", (-.5, -.95, 0), (.5, .95, .98), bevel=.01, tint=WOOD)
        for k in (-1, 0, 1):
            box(m, "varnish", (-.53, k * .6 - .25, .15), (-.5, k * .6 + .25, .8), bevel=.012, hide="r", tint="#7d5232")
        box(m, "varnish", (-.6, -1.05, .98), (.56, 1.05, 1.03), bevel=.012, tint="#3f271a")
        box(m, "iron", (-.1, -.55, 1.03), (.3, -.15, 1.25), bevel=.03, tint="#3c3f42")
        box(m, "brass", (-.02, -.5, 1.25), (.22, -.2, 1.42), bevel=.03, tint="gold")
        lamp(m, -.2, .7, 1.03, .5, "bottle")
        row(m, -.35, .3, .35, 1.03, ("book", "carton"), .22)
    with m.at(x - .53, y, z + .5, turn=-90):
        plate(m, "TICKETS", .9, .26, "slab", "gold", "bottle")


def front_notices(m):
    """Beside the front door, in the wall's frame: when it is open, and what it costs."""
    for x, text, small in ((-1.95, "OPEN DAILY", "10 TO 5"), (1.95, "ADMISSION 12", "IN COSTUME 6")):
        with m.at(x, 0, FLOOR + up(25)):
            plate(m, text, .95, .56, "slab", "oxblood", "cream", small)
