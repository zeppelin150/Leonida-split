"""What one sees through the glass: desks where bags are weighed, ropes, rows of seats, the board of departures, a café, palms in tubs, and the old mail plane
that flew here before there was a road to anywhere, hung from the roof.
"""
import math

import numpy as np

from parts import plants_more, street
from parts.resort import luggage_cart, suitcase
from shop.solids import beam, box, lathe, rod

from .airport_plan import CORAL, FLOOR, SUN, TEAL, WHITE, vault, words

AIRLINES = (("PELÍCANO AIR", "#c9543f"), ("VUELA SOL", "#dca63a"), ("ISLAS AIR", "#2f6fa0"), ("MANGLAR", "#4d8a57"))
FLIGHTS = (("ISLAS DEL SOL", "08:40", "EMBARCA"), ("VICE CITY", "09:15", "A TIEMPO"), ("LA PERLA", "10:05", "DEMORADO"), ("CAYO HUESO", "11:30", "A TIEMPO"), ("PORT GELLHORN", "12:20", "A TIEMPO"),
           ("PUERTO ROSA", "13:45", "CANCELADO"))
INK = "#f2ecd9"


def inside(m):
    with m.at(0, 0, FLOOR + .006):
        for k, (name, paint) in enumerate(AIRLINES):
            desks(m, -17.2 + k * 3.1, name, paint)
        ropes(m)
        seats(m)
        cafe(m)
        tubs(m)
        travellers_things(m)
    board(m)
    hangings(m)
    mail_plane(m)


def desks(m, x, name, paint):
    """Two desks of one airline before its wall, a scale and a belt between them."""
    with m.at(x + 1.45, -5.2):
        box(m, "gloss", (-1.45, -2.2, 0), (1.45, -2.05, 2.9), bevel=.01, hide="b", cut=2, tint=WHITE)
        box(m, "gloss", (-1.45, -2.05, 2.3), (1.45, -1.93, 2.9), bevel=.01, cut=2, tint=paint)
        with m.along((1.45, -1.93), (-1.45, -1.93)):
            words(m, name, "block", (2.3, .3), 1.45, 2.6, INK, -.005)
        with m.along((-1.45, -2.2), (1.45, -2.2)):
            words(m, name, "block", (2.3, .4), 1.45, 2.2, paint, -.005)
        for s in (-1, 1):
            box(m, "plastic", (s * .98 - .42, -.35, 0), (s * .98 + .42, .3, 1.02), bevel=.012, hide="b", tint=paint)
            box(m, "plastic", (s * .98 - .46, -.4, 1.02), (s * .98 + .46, .36, 1.07), bevel=.01, tint="#a9774a")
            box(m, "plastic", (s * .98 - .24, -.12, 1.2), (s * .98 + .22, -.07, 1.5), bevel=.01, tint="#2c2f31")
            beam(m, "plastic", (s * .98, -.1, 1.07), (s * .98, -.1, 1.2), .06, .05, bevel=0, tint="#2c2f31")
        box(m, "steel", (-.5, -1.6, 0), (.5, .5, .24), bevel=.01, hide="b", tint="#9aa09e")
        m.quads("rubber", [[(-.44, -1.6, .245), (.44, -1.6, .245), (.44, .44, .245), (-.44, .44, .245)]], tint="#333536")


def ropes(m):
    """The way to the desks, back and forth between ropes."""
    for y, a, b in ((-3.2, -16.8, -7.2), (-2.1, -15.8, -5.6)):
        xs = np.linspace(a, b, 6)
        street.queue_rope(m, [(x, y, 0) for x in xs], tint="#8a2f2a", metal="silver")


def seats(m):
    """Rows of shells on a beam, back to back, in the coral of 1957 with a few that were replaced in grey."""
    for x in (4.9, 8.6, 12.3):
        for y in (-1.6, -5.0):
            for s in (-1, 1):
                with m.at(x, y + s * .06, turn=0 if s > 0 else 180):
                    for k in range(5):
                        seat(m, (k - 2) * .6, CORAL if m.chance(.82) else "#8d9392")
            beam(m, "steel", (x - 1.55, y, .36), (x + 1.55, y, .36), .07, .07, bevel=0, tint="#55595a")
            for u in (-1.1, 1.1):
                beam(m, "steel", (x + u, y, .02), (x + u, y, .36), .05, .05, (0, 1, 0), 0, tint="#55595a"), box(m, "steel", (x + u - .03, y - .5, 0), (x + u + .03, y + .5, .04), bevel=0, tint="#55595a")


def seat(m, x, paint):
    line = np.array([(.02, .84), (.06, .5), (.12, .43), (.32, .41), (.52, .44), (.56, .41)])
    along = np.gradient(line, axis=0)
    back = line + np.stack([-along[:, 1], along[:, 0]], -1) / np.linalg.norm(along, axis=1)[:, None] * -.022
    loop = np.concatenate([line, back[::-1], line[:1]])
    m.grid("plastic", [[(x + u * .27, y, z + .025 * u * u) for u in (1, 0, -1)] for y, z in loop[::-1]], tint=paint)
    for u in (-1, 1):
        q = [[(x + u * .27, *p, ) for p in four] for four in zip(line, back, back[1:], line[1:])]
        m.quads("plastic", [[(a, b, c + .025) for a, b, c in four][::u] for four in q], tint=paint)


def cafe(m):
    """A round bar with stools under a hat of white, its name round the edge: coffee before the early plane."""
    with m.at(15.2, -7.6):
        lathe(m, "plastic", [(1.72, 0), (1.72, .96)], seg=20, tint=TEAL)
        lathe(m, "plastic", [(1.72, .955), (1.92, .96), (1.9, 1.0), (1.1, 1.0)], seg=20, tint="#a9774a"), lathe(m, "gloss", [(1.1, 1.0), (1.1, 0)], seg=20, tint=WHITE)
        lathe(m, "gloss", [(.0, 2.52), (2.1, 2.52), (2.16, 2.56), (2.16, 2.96), (2.1, 3.0), (0, 3.1)], seg=20, tint=WHITE)
        lathe(m, "gloss", [(.34, 0), (.34, 2.52)], seg=10, tint=SUN)
        for k in range(9):
            a = math.radians(40 * k + 8)
            lathe(m, "steel", [(.17, 0), (.03, .03), (.03, .7), (.17, .72)], 2.4 * math.cos(a), 2.4 * math.sin(a), seg=7, tint="silver")
            lathe(m, "gloss", [(0, .715), (.19, .72), (.19, .78), (0, .8)], 2.4 * math.cos(a), 2.4 * math.sin(a), seg=8, tint=CORAL)
        for turn in (0, 180):
            with m.at(turn=turn):
                with m.along((.9, 2.03), (-.9, 2.03)):
                    words(m, "CAFÉ VOLANTE", "slab", (1.5, .24), .9, 2.76, TEAL, -.0)


def tubs(m):
    for k, (x, y) in enumerate(((-17.6, 6.), (17.4, 7.2), (-4.6, 5.6), (4.6, 5.6), (-5.2, -8.6), (17.9, -3.2), (-18.2, -9.4))):
        lathe(m, "stone", [(.36, 0), (.46, .1), (.52, .62), (.46, .62), (.42, .54), (0, .54)], x, y, seg=12, limit=50, tint=(WHITE, "#d9a58e")[k % 2])
        plants_more.royal(m, 2.6 + .25 * (k % 3), 8, 1.25, .06, x=x, y=y, z=.5, turn=50 * k, plain=True)


def travellers_things(m):
    """Cases in a row before the desks, whose owners hold their places that way, a cart, one trolley that nobody brought back."""
    for k, (x, y, paint) in enumerate(((-13.9, -3.9, "#2f5d7c"), (-13.2, -3.8, "#a23b32"), (-10.4, -4.0, "#34383a"), (-9.9, -3.9, "#a9814f"), (7.0, -2.6, "#4b4a55"), (11., -6.1, "#a23b32"), (2.6, 7.6, "#2f5d7c"))):
        suitcase(m, x, y, 0, 25 * k, tint=paint, h=(.66, .55, .74)[k % 3])
    luggage_cart(m, -7.2, 8.9, 0, 24, tint="silver", carpet="#54544f"), luggage_cart(m, 13.9, 8.6, 0, 80, cases=(), tint="silver", carpet="#54544f")


def board(m):
    """The departures, read from both sides."""
    for turn in (0, 180):
        with m.at(0, 1.5, 3.7, turn), m.along((3.2, .16), (-3.2, .16)):
            box(m, "plastic", (0, 0, 0), (6.4, .16, 2.3), bevel=.01, cut=2.2, tint="#1a1f21")
            words(m, "SALIDAS · DEPARTURES", "block", (4.2, .2), 3.2, 2.08, "#e5b23c", -.006, "led", .08)
            for k, (place, time, how) in enumerate(FLIGHTS):
                z = 1.73 - .3 * k
                for text, x, wide, paint in ((time, .8, .8, "#f2ead6"), (place, 2.75, 2.1, "#e5b23c"), (how, 5.2, 1.4, "#e0604a" if how[0] in "DC" else "#8fd08a")):
                    words(m, text, "typed", (wide, .17), x, z, paint, -.006, "led", .1)
    for s in (-1, 1):
        rod(m, "steel", (s * 2.8, 1.5, 6.0), (s * 2.8, 1.5, 11.7), .02, 5, end="none", tint=WHITE)


def hangings(m):
    """Yellow signs across the hall, and lamps like drums of paper under the trusses; only four of them burn."""
    for x, text in ((-11.2, "FACTURACIÓN · CHECK-IN"), (11.2, "PUERTAS 1-4 · GATES")):
        for turn in (0, 180):
            with m.at(x, 7.7, 4.4, turn), m.along((2.2, .07), (-2.2, .07)):
                box(m, "gloss", (0, 0, 0), (4.4, .07, .6), bevel=.005, cut=2.2, tint=SUN)
                words(m, text, "block", (4., .26), 2.2, .3, "#23282a", -.005)
        for s in (-1, 1):
            rod(m, "steel", (x + s * 1.9, 7.7, 5.0), (x + s * 1.9, 7.7, vault(x) - .1), .012, 4, end="none", tint=WHITE)
    for k, (x, y) in enumerate((x, y) for x in (-14.5, -6.5, 6.5, 14.5) for y in (-7.2, 7.2)):
        lathe(m, "gloss", [(.5, 7.1), (.55, 7.1), (.55, 7.62), (.1, 7.7), (.0, 7.7)], x, y, seg=14, tint=WHITE)
        lathe(m, "lamp" if k in (1, 2, 5, 6) else "led", [(0, 7.104), (.52, 7.104)], x, y, seg=14, tint="#fff0d2" if k in (1, 2, 5, 6) else "#efe3c8")
        rod(m, "steel", (x, y, 7.7), (x, y, 10.4), .012, 4, end="none", tint="#55595a")


def mail_plane(m):
    """A little high-winged seaplane of 1931, cream and coral, banking over the seats on four wires."""
    with m.at(12.6, 4.2, 8.35, turn=128, tip=5, lean=9):
        spine = ((2.9, .1, .1), (2.75, .36, .1), (2.2, .46, .06), (1., .52, .08), (-.6, .44, .1), (-2.4, .2, .22), (-3.3, .06, .34))
        ring = [(math.sin(a), math.cos(a) * 1.15) for a in np.linspace(0, 2 * math.pi, 13)]
        net = np.array([[(r * u, y, z + r * v) for u, v in ring] for y, r, z in spine[::-1]])
        m.grid("gloss", net, tint="#ece2c8")
        lathe_nose(m)
        surface(m, (0, .75, .66), 4.5, 1.25, .13, CORAL)
        surface(m, (0, -3.0, .42), 1.45, .62, .05, CORAL)
        m.both("gloss", [[(0, -3.5, .3), (0, -3.5, 1.3)], [(0, -2.6, .34), (0, -3.0, 1.25)]], thick=.04, under=CORAL, tint=CORAL)
        for s in (-1, 1):
            rod(m, "gloss", (s * .4, .9, -.2), (s * 2.5, .8, .62), .035, 6, tint="#ece2c8")
            floats(m, s)
            rod(m, "steel", (s * 2.8, .6, .7), (s * 2.5, .4, 2.3), .008, 4, end="none", tint="#8a8f90")
            box(m, "dark", (s * .44 - .05, .7, .2), (s * .44 + .05, 1.7, .5), bevel=0, tint="#3f5a63")
        box(m, "dark", (-.3, 1.75, .36), (.3, 2.05, .6), bevel=.02, tint="#3f5a63")


def lathe_nose(m):
    """The propeller, its boss, and two cylinders that look out of the cowling."""
    with m.at(0, 2.92, .1, turn=0, tip=-90):
        lathe(m, "gloss", [(.16, 0), (.12, .14), (0, .24)], seg=10, tint=CORAL)
        for turn in (30, 210):
            with m.at(turn=turn):
                box(m, "varnish", (.05, -.07, .08), (1.0, .07, .11), bevel=.01, tint="#8a5a34")


def surface(m, at, half, deep, thick, paint):
    """A wing with a round leading edge, drawn from tip to tip."""
    x0, y0, z0 = at
    shape = [(-deep / 2, 0), (deep * .2, thick * .8), (deep * .42, thick * .6), (deep / 2, 0), (deep * .4, -thick * .35), (-deep / 2, -.004)]
    tips = [(-half, .45), (-half * .9, .85), (-half * .5, 1), (half * .5, 1), (half * .9, .85), (half, .45)]
    net = np.array([[(x0 + x, y0 + u * w, z0 + v * w + abs(x) * .03) for u, v in shape] for x, w in tips])
    m.grid("gloss", net[::-1], tint=paint)


def floats(m, s):
    spine = ((2.5, .03, -1.0), (2.1, .2, -1.1), (.9, .26, -1.15), (-.5, .2, -1.12), (-1.6, .05, -1.0))
    ring = [(math.sin(a), math.cos(a)) for a in np.linspace(0, 2 * math.pi, 9)]
    m.grid("gloss", np.array([[(s * .95 + r * u, y, z + r * v) for u, v in ring] for y, r, z in spine[::-1]]), tint=CORAL)
    for y in (1.5, 0):
        rod(m, "gloss", (s * .95, y, -.95), (s * .3, y, -.3), .03, 5, tint="#ece2c8")
