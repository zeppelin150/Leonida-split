"""The canopy over the casino's drive: a red band with running bulbs, a ceiling of gold coffers, and on top of it the red sign that one reads from the bridge, with the sun
coming up behind it."""
import math

import numpy as np

from parts import lamps, smart
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.solids import beam, box, floor, panel, plate, rod, sweep

from .resort_casino_plan import DECK, FRONT, GOLD, RED, SOFFIT, WINGS
from .resort_kit import along, bulbs

LOW = 8.3                                                               # the top of its side parts
WARM = ("#ffe6ad", "#ffb44a", "#ffd27a")
SIGN_Y = 24.6


def middle_edge():
    """The front edge of its high part, from left to right as one stands in the street: a shallow bow."""
    x = np.linspace(WINGS, -WINGS, 15)
    return [(WINGS, FRONT)] + [(v, 24.9 + 1.75 * math.cos(v / WINGS * math.pi / 2)) for v in x] + [(-WINGS, FRONT)]


def wing_edge(s):
    """The edge of a side part, in scallops like a beach umbrella's."""
    line = []
    for k in range(4):
        x0, x1 = WINGS + 4.9 * k, WINGS + 4.9 * (k + 1)
        line += [(x0 + (x1 - x0) * t, 23. + .55 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)[:-1]]
    line = [(s * x, y) for x, y in line + [(WINGS + 19.6, 23.)]]
    line += [(s * (WINGS + 19.6), FRONT)]
    return line[::-1] if s > 0 else line


def canopy(m):
    edge(m, middle_edge(), SOFFIT, DECK, True)
    for s in (-1, 1):
        edge(m, wing_edge(s), SOFFIT, LOW, False)
        wing(m, s)
    middle(m)
    sign(m)
    sunburst(m)


def edge(m, path, z0, z1, great):
    """Gilt mouldings above and below a red band, and bulbs along it in two rows."""
    line = [(x, y, 0) for x, y in path]
    gilt = dict(ring_closed=False, cut=3., tint=GOLD, caps="" if great else "all")          # the low parts end in the open, past the corner of the house
    sweep(m, "brass", [(-.25, z0), (.1, z0), (.14, z0 + .05), (.14, z0 + .12), (.04, z0 + .2)], line, **gilt)
    sweep(m, "gloss", [(.04, z0 + .2), (.04, z1 - .2)], line, ring_closed=False, cut=3., tint=RED)
    sweep(m, "brass", [(.04, z1 - .2), (.16, z1 - .12), (.16, z1 - .03), (.1, z1), (-.6, z1)], line, **gilt)
    points = along(path, .42)
    way = np.gradient(points, axis=0)
    out = np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1)
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    for z in ((z0 + .38, z1 - .38) if great else (z0 + .35,)):
        bulbs(m, np.column_stack([points + out[:, :2] * .04, np.full(len(points), z)]), out, .065, WARM)


def soffit(m, outline, z, tint, holes=()):
    floor(m, "gloss", outline, z, holes, cut=2.5, flip=True, tint=tint)


def middle(m):
    """Coffers of gold under the high part, each with a lamp, and its roof."""
    path = middle_edge()
    soffit(m, path, SOFFIT + .02, "#7d1620", [(-14.4, 18.5, 14.4, 24.3)])
    smart.coffers(m, -14.4, 18.5, 14.4, 24.3, SOFFIT + .36, 1.45, .34, .2, "gloss", "#f2e6c8", "#c9952f", lamps=1, lights=False)
    for a, b in zip(((-14.4, 18.5), (14.4, 18.5), (14.4, 24.3), (-14.4, 24.3)), ((14.4, 18.5), (14.4, 24.3), (-14.4, 24.3), (-14.4, 18.5))):
        with m.along(b, a):
            long = math.dist(a, b)
            m.quads("gloss", [[(0, 0, SOFFIT + .02), (long, 0, SOFFIT + .02), (long, 0, SOFFIT + .36), (0, 0, SOFFIT + .36)]], tint="#f2e6c8")
    for x in (-7.5, 0, 7.5):
        lamps.chandelier(m, x, 20.4, SOFFIT + .1, 1.25, 8, .95, GOLD)
    floor(m, "membrane", path, DECK - .01, cut=3., tint="#cfc9ba")
    rim = [(x, y) for x, y in path[1:-1]]
    points = along(rim, .62)
    bulbs(m, np.column_stack([points[:, 0] * .985, points[:, 1] - .28, np.full(len(points), SOFFIT + .018)]), (0, 0, -1), .07, WARM)
    for s in (-1, 1):                                                   # the step between the high part and the low ones
        with m.along(*(((s * WINGS, FRONT), (s * WINGS, 25.)) if s > 0 else ((s * WINGS, 25.), (s * WINGS, FRONT)))):
            band(m, "streaks", 0, 7, DECK - .2, .25, .4)


def wing(m, s):
    """A low part: white boards with a lamp between the palms, and a roof."""
    path = wing_edge(s)
    a, b = sorted((s * WINGS, s * (WINGS + 19.6)))
    strip = [(a, FRONT), (b, FRONT), (b, 23.), (a, 23.)]
    smart.soffit(m, a, FRONT, b, 23., SOFFIT + .02, stuff="gloss", tint="#f4ead2", lamps=2.45, cut=2.5, lights=False)
    floor(m, "membrane", strip, LOW - .01, cut=3., tint="#d5cfc0")
    x0, x1 = sorted((s * 34., s * (WINGS + 19.64)))                      # its back, where it reaches past the corner of the house
    m.quads("gloss", [[(x0, FRONT + .006, SOFFIT), (x1, FRONT + .006, SOFFIT), (x1, FRONT + .006, LOW), (x0, FRONT + .006, LOW)]], tint=RED)          # behind the ends of the mouldings
    for k in range(4):                                                  # the half moons beyond it
        x0, x1 = sorted((s * (WINGS + 4.9 * k), s * (WINGS + 4.9 * (k + 1))))
        t = np.linspace(0, 1, 9)
        moon = np.column_stack([x1 + (x0 - x1) * t, 22.99 + .55 * np.sin(np.pi * t)])
        floor(m, "gloss", moon, SOFFIT + .021, cut=9., flip=True, tint="#7d1620"), floor(m, "membrane", moon, LOW - .011, cut=9., tint="#d5cfc0")
    for _ in range(3):
        stain(m, "blot", m.rnd(a + 2, b - 2), m.rnd(19, 22), 2., 1.2, .5, LOW, flat=True)


# the sign -----------------------------------------------------------------------------------------------------------------------

def sign_shape(by=0.):
    """A board whose top swells over the middle like a hill."""
    x = np.linspace(1, -1, 25)
    top = [(15 * v, 12.95 + 1.9 * math.cos(math.pi / 2 * v)) for v in x]
    return np.array([(-15 - by, DECK + .1 - by), (15 + by, DECK + .1 - by)] + [(a * (1 + by / 15), c + by) for a, c in top])


def sign(m):
    """CASINO in letters as tall as a man on his brother's shoulders, and the name under it in pink tubes."""
    with m.along((0, SIGN_Y), (-1, SIGN_Y)):
        plate(m, "brass", sign_shape(.28), .5, y=.06, tint=GOLD)
        plate(m, "gloss", sign_shape(), .14, y=-.055, tint=RED)
        rim = along(np.vstack([sign_shape(.14), sign_shape(.14)[:1]]), .4)[:-1]
        bulbs(m, np.stack([rim[:, 0], np.full(len(rim), .05), rim[:, 1]], -1), (0, -1, 0), .1, WARM)
        word = lay("CASINO", "motel", fit=(20.5, 2.65), space=.1)
        word = moved(word, 0, 12.32)
        writing.raised(m, "brass", grown(word, .1), .16, -.06, tint=GOLD, edge="#a8741f", soft=.02)
        writing.flat(m, "led", [("#ffdc94", grown(word, -.02))], -.225)
        for letter in word:
            lights = [along(np.vstack([q, q[:1]]), .36)[:-1] for q in grown([letter], -.16)[0]]
            p = np.concatenate(lights)
            bulbs(m, np.stack([p[:, 0], np.full(len(p), -.226), p[:, 1]], -1), (0, -1, 0), .055, ("#fffaf0",))
        name = moved(lay("Monte Sol", "lobster", fit=(6.6, 1.3)), 0, 10.2)
        writing.raised(m, "gloss", grown(name, .07), .08, -.06, tint="#7d1620", edge="#5a0f18", soft=0)
        writing.flat(m, "led", [("#ff9fc4", name)], -.145)
        for s in (-1, 1):                                               # two troughs of lamps on the canopy's edge, for the red
            box(m, "steel", (s * 8 - 1.2, -1.3, DECK), (s * 8 + 1.2, -1.02, DECK + .2), bevel=0, tint="charcoal")
            m.quads("lamp", [[(s * 8 - 1.1, -1.28, DECK + .202), (s * 8 + 1.1, -1.28, DECK + .202), (s * 8 + 1.1, -1.04, DECK + .202), (s * 8 - 1.1, -1.04, DECK + .202)]], tint="#ffe2b0")
        for s in (-1, 1):
            lamps.gas(m, [np.array([(s * 4.4, 9.75 + .22 * k), (s * (12.6 - .9 * k), 9.75 + .22 * k)]) for k in range(3)], "yellow", -.09, .022, lights=False)
        band(m, "streaks", -14.6, 14.6, 13., 2.2, .35, y=-.063)
        back_of_sign(m)


def back_of_sign(m):
    """What one sees from the roof: bare sheet, angle iron, and stays down to the canopy."""
    with m.at(0, .565, 0):
        q = sign_shape(.25)
        panel(m, "steel", q, flip=True, cut=3., tint="#8e8f8a")
    for x in np.linspace(-13.5, 13.5, 10):
        beam(m, "iron", (x, .64, DECK), (x, .64, 13.), .1, .08, bevel=0, tint="#6d6f6c")
        beam(m, "iron", (x, .64, 12.4), (x, 3.4, DECK), .08, .06, bevel=0, tint="#6d6f6c")
    for z in (9.6, 11.9):
        beam(m, "iron", (-14.4, .72, z), (14.4, .72, z), .08, .06, bevel=0, cut=9., tint="#6d6f6c")


def sunburst(m):
    """The sun that comes up behind the sign: rays of gold and rays of light by turns."""
    with m.along((0, SIGN_Y - .75), (-1, SIGN_Y - .75)):
        z, n = 12.9, 21
        for k in range(n):
            a = math.pi * (k + .5) / n
            far = (6.6, 5.2, 5.9)[k % 3] * (1 + .12 * abs(math.cos(a)))
            wide = .5 * math.pi / n
            ray = [(r * math.cos(v), z + r * math.sin(v)) for r, v in ((2.2, a - wide * .8), (far * .93, a - wide * .62), (far, a), (far * .93, a + wide * .62), (2.2, a + wide * .8))]
            plate(m, "gloss" if k % 2 else "brass", ray, .07, y=.03 * (k % 2), limit=20, tint="#fff0cf" if k % 2 else GOLD)
            tip = along([(3.1 * math.cos(a), 0, z + 3.1 * math.sin(a)), (far * .95 * math.cos(a), 0, z + far * .95 * math.sin(a))], .36)
            bulbs(m, tip + (0, .03 * (k % 2) - .002, 0), (0, -1, 0), .06, WARM)
        for x in (-3.5, 0, 3.5):
            beam(m, "iron", (x, .16, DECK), (x, .16, 16.6), .12, .1, bevel=0, tint="#6d6f6c")
            rod(m, "iron", (x, .2, 16.), (x, 4.4, DECK), .05, 5, tint="#6d6f6c")
