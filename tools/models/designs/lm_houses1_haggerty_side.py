"""What the Haggerty mansion has round the back: the open shed of the raw bar along the side street, the kitchen under its tin lean-to with a flue as tall as the
house, and a yard full of kegs, crates and table linen."""
import math

import numpy as np

from parts import fittings, porch, props, rooftop, rooms, roofs, shopfront, walls
from parts.doors import Door
from parts.mouldings import blocks
from parts.windows import Window
from shop import letters
from shop.solids import beam, box, floor, lathe, panel, rod

from .lm_houses1_haggerty_bar import counter_back, table
from .lm_houses1_haggerty_porch import BACK, BOARDS, FLOOR, FRONT, WHITE, X0, X1
from .lm_houses1_haggerty_roof import BAY, LAP, TILES, seamed, tent
from .lm_houses1_haggerty_street import REAR, WEST

SHED = ((6.75, -8.05), (10.3, -2.25))                           # the posts of the raw bar: two corners
HEAD = 2.55                                                     # the underside of its beams
KITCHEN = ((-6.5, -8.4), (.7, BACK))
LOW, PITCH = 2.5, .34                                           # how high the kitchen's outer wall is, and the slope of its roof
SHEET, SEA, PIPE, YARD = "#d9d4c4", "#2c4f86", "#b3aea4", .05


def sides(m):
    raw_bar(m)
    kitchen(m)
    flue(m, -2.2, -7.62)
    yard(m)


# the raw bar ----------------------------------------------------------------------------------------------------

def raw_bar(m):
    """White posts under a cream tin roof, a wall at the back with the counter before it, lamps along the street."""
    (x0, y0), (x1, y1) = SHED
    ends = np.linspace(y0, y1, 4)
    for x in (x0, x1):
        for y in ends:
            box(m, "gloss", (x - .07, y - .07, -.1), (x + .07, y + .07, HEAD), bevel=.007, hide="tb", tint=WHITE)
            for a, b in ((HEAD - .16, HEAD - .1), (YARD, .2)):
                box(m, "gloss", (x - .1, y - .1, a), (x + .1, y + .1, b), bevel=0, hide="" if a > 1 else "b", tint=WHITE)
    for a, b in (((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0))):
        beam(m, "gloss", (*a, HEAD + .11), (*b, HEAD + .11), .12, .22, bevel=.008, cut=3., tint=WHITE)
    for y, way in zip((ends[0], ends[1], ends[1], ends[2], ends[2], ends[3]), (1, -1, 1, -1, 1, -1)):
        porch.bracket(m, x1, y + .07 * way, HEAD, (0, way), .34, "curve", WHITE)
    tent(m, TILES, (x0 - .45, y0 - .45), (x1 + .45, y1 + .45), HEAD + .42, .42, .2, lambda q, p: seamed(q, p, SHEET))
    for y in (ends[:-1] + ends[1:]) / 2:
        rooms.pendant(m, x1 + .25, y, 2.28, .28, .15, WHITE, seg=9)
    with m.along((x1, y0 + .055), (x0, y0 + .055)):
        oysters(m, x1 - x0)
    with m.along((x0, y0 + .04), (x1, y0 + .04)):               # the side towards the lane
        floats(m, 2.25, 1.35)
        with m.at(x1 / 2 - x0 / 2, -.032, 2.06, lean=1.5):
            letters.flat(m, "paint", [(SEA, letters.lay("OYSTERS", "slab", fit=(2.3, .4), fine=.08))], 0)
        with m.at(.95, -.032, 1.42):                             # and which way to go for them
            arrow = [(-.55, 0), (-.3, -.17), (-.3, -.06), (.5, -.06), (.5, .06), (-.3, .06), (-.3, .17)]
            m.put("paint", [(x, 0, z) for x, z in arrow], [(0, 1, 6), (2, 3, 4), (2, 4, 5)], np.broadcast_to((0., -1, 0), (7, 3)), arrow, tint="#a8443c")
    table(m, 9.1, -3.5, YARD, (70, 190, 310))
    table(m, 7.9, -5.1, YARD, (20, 150))


def oysters(m, w):
    """The back wall of the shed seen from its tables: boards, a name in paint, and a counter of rippled tin with a bed of ice on it."""
    for turn, x in ((0, 0), (180, w)):
        with m.at(x, 0, 0, turn=turn):
            walls.siding(m, walls.slab(w, HEAD + .1), (), WHITE, LAP, age=.35, cut=2.)
    for text, font, z, size in (("RAW BAR", "slab", 2.02, (2.5, .42)), ("shucked while you wait", "script", 1.6, (2.3, .2))):
        with m.at(w / 2, -.03, z):
            letters.flat(m, "paint", [(SEA, letters.lay(text, font, fit=size, fine=.07))], 0)
    shopfront.counter(m, ((.4, -1.2), (w - .4, -1.2)), 1.06, .5, "iron", "sky", "varnish", stock=False)
    counter_back(m, .4, w - .4, -1.2)
    for x in (.4, w - .4):                                      # the ends of the rippled sheet
        box(m, "gloss", (x - .025, -1.26, .02), (x + .025, -1.18, 1.), bevel=.004, hide="b", tint=WHITE)
    for x in (1., 2.3):
        rooms.stool(m, x, -1.72, .76, "wood")
    box(m, "steel", (.8, -1.12, 1.06), (2., -.78, 1.14), bevel=.006, hide="b")
    x, y = np.meshgrid(np.linspace(.82, 1.98, 9), np.linspace(-1.1, -.8, 4))
    heap = np.pad(m.dice.uniform(.01, .05, (2, 7)), 1, constant_values=-.02)
    m.grid("smooth", np.stack([x, y, 1.14 + heap], -1), None, tint="#e8f0f2")
    for k in range(7):
        lathe(m, "stone", [(.038, 0), (.03, .012), (0, .006)], .92 + .16 * k, -.95 + m.rnd(-.09, .09), 1.175, 6, tint=m.pick(("#9a9a94", "#b9b6ac", "#7f807c")))


def floats(m, x, z):
    """Trap floats on nails, each in the colours of its boat. Whoever can't pay for his oysters leaves one, and nobody has ever come back for his."""
    for k, (low, top) in enumerate((("#cf5f2c", "#ece6d6"), ("#dcb23a", "#2c5f96"), ("#ece6d6", "#a8352e"), ("#3f7654", "#dcb23a"), ("#ece6d6", "#2b2d30"), ("#b9dbe0", "#cf5f2c"))):
        with m.at(x + .215 * k, -.066, z - .16 * (k % 2) + m.rnd(-.05, .05), lean=m.rnd(-9, 9)):
            lathe(m, "gloss", [(0, 0), (.05, .025), (.06, .15)], seg=7, limit=70, tint=low)
            lathe(m, "gloss", [(.06, .15), (.053, .25), (.02, .3), (0, .3)], seg=7, limit=70, tint=top)
            rod(m, "bare", (0, 0, -.17), (0, 0, .01), .012, 4, end="none")
            rod(m, "rope", (0, 0, .29), (0, .05, .42), .006, 3, end="none")


# the kitchen ------------------------------------------------------------------------------------------------------

def kitchen(m):
    """A lean-to against the back of the house: boards gone grey with steam, a window that is never quite shut, a steel door."""
    (x0, y0), (x1, y1) = KITCHEN
    deep, foot, top = y1 - y0, FLOOR - .2, LOW + PITCH * (y1 - y0)
    boards(m, (x0, y1), (x0, y0), [(0, foot), (deep, foot), (deep, LOW), (0, top)])
    boards(m, (x1, y0), (x1, y1), [(0, foot), (deep, foot), (deep, top), (0, LOW)])
    boards(m, (x0, y0), (x1, y0), walls.slab(x1 - x0, LOW - foot, foot), [(1.6, 1.3, Window(1.15, .9, "jalousie", trim=WHITE, room="kitchen")),
                                                                            (4.9, foot, Door(.95, 2.02, "flush", tint="#aeb4b4", trim=WHITE, hood=None))])
    z = lambda y: LOW + .09 + PITCH * (y - y0)
    plane = [(x0 - .22, y0 - .34, z(y0 - .34)), (x1 + .22, y0 - .34, z(y0 - .34)), (x1 + .22, y1, z(y1)), (x0 - .22, y1, z(y1))]
    seamed(m, plane, SHEET, True)
    roofs.fascia(m, plane[0], plane[1], .16, tint=WHITE, gutter=WHITE)
    beam(m, "seam", np.add(plane[0], (0, -.004, -.003)), np.add(plane[1], (0, -.004, -.003)), .03, .012, bevel=0, end="none", tint=SHEET)          # over the crack between the two
    for a, b in ((plane[0], plane[3]), (plane[1], plane[2])):
        beam(m, "gloss", np.add(a, (0, 0, -.07)), np.add(b, (0, 0, -.07)), .04, .16, bevel=.005, tint=WHITE)
    beam(m, "seam", (x0 - .2, y1 - .02, z(y1) + .05), (x1 + .2, y1 - .02, z(y1) + .05), .1, .14, bevel=0, tint=SHEET)
    with m.along((x0, y0), (x1, y0)):
        fittings.bulkhead(m, 5.75, 0, 2.05, cage=False)
        box(m, "concrete", (4.2, -.8, -.6), (5.6, .02, foot - .02), bevel=.015, hide="b", tint="#b0aba0")


def boards(m, a, b, shape, things=()):
    """One wall of the kitchen with what opens in it."""
    long, holes = math.dist(a, b), [u.hole(x, z) for x, z, u in things]
    with m.along(a, b):
        panel(m, "concrete", [(0, -.6), (long, -.6), (long, shape[0][1]), (0, shape[0][1])], tint="#a9a498")
        walls.siding(m, shape, holes, BOARDS, LAP, age=.5, cut=1.6)
        for x, side in ((0, 1), (long, -1)):
            walls.corner(m, x, shape[0][1], min(p[1] for p in shape[2:]), .1, .028, WHITE, .5, side)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
        walls.band(m, "splash", 0, long, shape[0][1], .6, .7, -.022, holes)


def flue(m, x, y, r=.19, top=8.75):
    """The cooker's flue: galvanised pipe in lengths, held off the house by irons, up past the gutter to a hat."""
    foot = LOW + .09 + PITCH * (y - KITCHEN[0][1])
    box(m, "steel", (x - .3, y - .3, foot - .15), (x + .3, y + .3, foot + .28), bevel=.01, hide="b", tint=PIPE)
    line = [(r, foot + .28)]
    for z in np.arange(foot + 1.3, top - .3, 1.15):
        line += [(r, z - .03), (r + .018, z - .03), (r + .018, z + .03), (r, z + .03)]
    lathe(m, "steel", line + [(r, top), (r - .02, top), (r - .02, top - .3)], x, y, 0, 12, limit=50, tint=PIPE)
    lathe(m, "steel", [(r + .15, top + .16), (r + .15, top + .19), (0, top + .36)], x, y, 0, 12, limit=50, tint=PIPE)
    lathe(m, "steel", [(0, top + .24), (r + .15, top + .16)], x, y, 0, 12, tint=PIPE)
    for a in np.radians((45, 135, 225, 315)):
        rod(m, "steel", (x + r * math.cos(a), y + r * math.sin(a), top - .1), (x + (r + .03) * math.cos(a), y + (r + .03) * math.sin(a), top + .18), .008, 4, end="none")
    for z in (4.3, 6.2):
        for s in (-1, 1):
            beam(m, "steel", (x + s * r, y + .08, z), (x + s * .34, BACK, z), .03, .03, bevel=0, tint="silver")


# the yard ---------------------------------------------------------------------------------------------------------

def yard(m):
    """Concrete, two coolers, the bins, kegs waiting for the truck, and the table linen on a line."""
    floor(m, "concrete", [(WEST + .1, REAR + .1), (X1, REAR + .1), (X1, BACK), (WEST + .1, BACK)], YARD, cut=3., tint="#cfc6b3")
    porch.steps(m, 1.25, FLOOR - YARD, X0 + 8.4, BACK, YARD, turn=180, stuff="concrete", tint="#bdb6a6", solid=True)
    with m.along((X0, BACK), (X1, BACK)):
        for x in (9.85, 10.95):
            rooftop.split(m, x, YARD + .01, .9, .74, .34, tint=WHITE, wall=False)
        fittings.bulkhead(m, 9.25, 0, 2.55, cage=False)
    for name, x, y, turn in (("bin", -8.5, -7.9, 175), ("bin", -7.6, -7.8, 190), ("binbag", -9.3, -7.7, 40), ("crate_plastic", .15, -8.58, 8), ("crate_plastic", 4.1, -7.9, 12), ("carton", 4.15, -7.85, 50)):
        props.prop(m, name, x, y, YARD + (.31 if turn == 50 else .004), turn=turn, light=True)
    for x, y, z in ((2.75, -7.75, 0), (3.2, -7.95, 0), (2.95, -7.85, .6)):
        keg(m, x, y, YARD + z)
    props.broom(m, -.75, -8.55, YARD, turn=180, tip=9, tint=SEA)
    for x, y, out in ((X1, BAY[1] + .09, (1, 0)), (X1 - .35, BACK, (0, -1)), (X0, BACK + .35, (-1, 0))):
        roofs.downpipe(m, x, y, 7.25, .1, out, WHITE)
    with m.along((X0, FRONT), (X0, BACK)):
        props.hang(m, "powerbox", 5.75, 1.75, light=True)
        rod(m, "steel", (5.75, -.06, 2.), (5.75, -.06, 6.8), .018, 6, end="none", tint=PIPE)
    linen(m, (KITCHEN[1][0], -8.3, 2.3), (SHED[0][0], -7.95, 2.3))


def keg(m, x, y, z):
    lathe(m, "chrome", [(.17, 0), (.19, .02), (.17, .07), (.2, .12), (.2, .28), (.208, .3), (.2, .32), (.2, .46), (.17, .52), (.19, .57), (.17, .59), (.15, .54), (0, .54)], x, y, z, 11, limit=40, tint="#74787a")


def linen(m, a, b):
    """A line from the kitchen to the shed with last night's tablecloths and napkins folded over it, each held by two pegs."""
    line = fittings.hang(a, b, .16, 12)
    for p, q in zip(line, line[1:]):
        rod(m, "rope", p, q, .005, 3, end="none")
    way = np.subtract(b, a) / math.dist(a, b)
    for t, w, h, stuff, paint in ((.15, .95, .82, "canvas", "#e4e0d4"), (.36, .9, .74, "stripes", "#5f83b8"), (.55, .5, .46, "canvas", "#ddd9cc"), (.68, .46, .5, "canvas", "#a9503f"), (.84, .85, .8, "canvas", "#e4e0d4")):
        top = np.array(a) + (np.array(b) - a) * t - (0, 0, .64 * t * (1 - t))
        for far, side in ((h, -1), (h * .7, 1)):                # the half in front of the line, and a shorter one behind it
            u, v = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(1, 0, 4))
            fold = (.035 * np.sin(u * 19 + t * 30) + .02 * np.sin(u * 41 + side)) * v ** .7 + side * (.006 + .05 * v)
            net = top + way * (u * w * (1 - .06 * v))[..., None] + np.stack([0 * u, fold, .012 - v * far + .025 * v * np.sin(u * 7 + t * 9)], -1)
            m.grid(stuff, net, None, np.stack([u * w, v * far], -1), tint=paint)
        pegs = np.array([top + way * s * w * .44 for s in (-1, 1)])
        blocks(m, "bare", pegs + (-.006, -.014, -.04), pegs + (.006, .014, .035), "klrft", "#c9b48c")
