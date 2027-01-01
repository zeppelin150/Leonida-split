"""What was painted high up on the two white walls of the hall in 1957: on one side a map of everywhere one could fly to, on the other a clock between two advertisements."""
import math

import numpy as np

from parts import wear
from parts.drawings import drawing
from shop.letters import flat, lay, moved
from shop.outline import circle, oblong
from shop.solids import box, lathe

from .airport_plan import CORAL, DEEP, HALL, SUN, TEAL, WHITE

INK, SEA, SHOAL, LAND, SAND = "#234a55", "#7fb9ba", "#a3cfc8", "#e6c98a", "#f1e4bf"
HOME = (5.6, 2.25)
# the places on the board of departures: where they lie on the map, how large, where the name stands beside them
PLACES = (("ISLAS DEL SOL", 10.9, 1.35, 1.5, .5, 0, -.52), ("LA PERLA", 8.5, .95, .5, .3, 0, -.36), ("PUERTO ROSA", 12.5, 2.5, .6, .36, 0, -.4), ("CAYO HUESO", *HOME, .62, .2, -.35, .34))


def pictures(m):
    with m.along((-HALL + .01, -DEEP), (-HALL + .01, DEEP)):
        chart(m, 4.9, 4.25, 14.2, 4.3)
    with m.along((HALL - .01, DEEP), (HALL - .01, -DEEP)):
        advertisement(m, 5.2, 4.3, "spoonbill", ("VUELE A LAS ISLAS", "40 MINUTOS · $9.50"), "#f0d9a8", CORAL)
        clock(m, 12., 6.6)
        advertisement(m, 15.6, 4.3, "marlin", ("PESCA MAYOR", "CAYO HUESO · MAYO-AGOSTO"), "#bcd9d2", TEAL)


def framed(m, x, z, w, h, ground, rim):
    """A field of paint on plaster a little proud of the wall, in a thin frame."""
    box(m, "stucco", (x - .09, -.05, z - .09), (x + w + .09, 0, z + h + .09), bevel=.01, hide="f", cut=2.4, tint=rim)
    box(m, "smooth", (x, -.056, z), (x + w, -.05, z + h), bevel=0, hide="f", cut=1.6, tint=ground)
    wear.band(m, "streaks", x + .05, x + w - .05, z + h, 1.4, .3, y=-.064)


def blob(m, x, z, w, h, n=16):
    """The outline of an island, x, z its middle."""
    a, r = np.arange(n) * 2 * math.pi / n, 1 + m.dice.uniform(-.2, .2, n)
    r = (r + np.roll(r, 1)) / 2
    return np.stack([x + w / 2 * r * np.cos(a), z + h / 2 * r * np.sin(a)], -1)


def route(a, b, lift):
    """Short dashes along a bow from a to b."""
    a, b = np.array(a), np.array(b)
    n = round(math.dist(a, b) / .27)
    t = (np.arange(n) + .5) / n
    line = lambda t: a + (b - a) * np.reshape(t, (-1, 1)) + np.stack([0 * t, lift * np.sin(t * math.pi)], -1)
    dashes = []
    for p, q in zip(line(t - .28 / n), line(t + .28 / n)):
        side = np.array([p[1] - q[1], q[0] - p[0]])
        side = side / np.linalg.norm(side) * .022
        dashes.append(np.array([p - side, q - side, q + side, p + side]))
    return dashes


def chart(m, x, z, w, h):
    """The sea, the mainland coming down from above, the string of keys that hangs from it, and red lines from here to everywhere."""
    framed(m, x, z, w, h, SEA, SUN)
    main = np.array([(1.2, h - .05), (1.9, 3.7), (3.2, 3.75), (4.4, 3.1), (5.9, 3.45), (7.6, 2.95), (8.5, 3.15), (8.9, 3.6), (8.8, h - .05)])
    keys = [blob(m, 8.3 - 2.3 * t, 2.72 - .42 * t ** .6 + m.rnd(-.03, .03), .34, .13, 9) for t in np.linspace(0, .86, 7)]
    isles = [blob(m, a, b, c, d) for _, a, b, c, d, _, _ in PLACES] + [blob(m, 11.9, .95, .5, .22), blob(m, 9.95, 1.1, .42, .16), blob(m, 12.9, 1.9, .3, .15)]
    wide = lambda q: (q - q.mean(0)) * 1.28 + q.mean(0)
    layers = [(SHOAL, [[wide(q)] for q in isles + keys]), (LAND, [[main]]), (SAND, [[q] for q in isles + keys]), *flights(), *figures()]
    layers = [(paint, [[np.asarray(q) + (x, z) for q in word] for word in letters]) for paint, letters in layers]
    flat(m, "smooth", layers, -.06, vary=.02)


def flights():
    """The red lines from here to everywhere, the towns they go to, and their names."""
    lines = [d for name, a, b, *_ in PLACES[:3] for d in route(HOME, (a, b), -.28)] + route(HOME, (8.25, 3.45), .22) + route(HOME, (2.7, 3.95), .3)
    towns = [circle(.075, 8, a, b) for _, a, b, *_ in PLACES] + [circle(.075, 8, 8.25, 3.45), circle(.075, 8, 2.7, 3.95)]
    names = [moved(lay(text, "block", fit=(2.2, .2), fine=.06), a + u, b + v) for text, a, b, _, _, u, v in PLACES]
    names += [moved(lay("VICE CITY", "block", fit=(1.4, .2), fine=.06), 7.2, 3.62), moved(lay("PORT GELLHORN", "block", fit=(1.5, .2), fine=.06), 3.9, 3.98)]
    return [(CORAL, [[d] for d in lines]), ("#8f2f26", [[t] for t in towns])] + [(INK, letters) for letters in names]


def figures():
    """A fish and a ship to fill the sea, a rose of the winds, and the title in a band."""
    ship, fish = (drawing(name, {"#2d6a8a": SEA, "#4f93b0": SHOAL} if name == "ship" else None) for name in ("ship", "marlin"))
    rose = [np.array([(0, .62), (.1, .1), (-.1, .1)]) @ np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))]) + (13.15, 3.5) for a in np.arange(4) * math.pi / 2]
    return [(p, moved(q, 2.1, .95, size=1.5)) for p, q in ship] + [(p, moved(q, 7., .3, size=1.1)) for p, q in fish] + [
        (WHITE, [[circle(.44, 20, 13.15, 3.5)]]), (TEAL, [[q[::-1]] for q in rose]), (TEAL, [[oblong(4.6, .5, 11.0 - .3, 3.95)]]),
        ("#f2ecd9", moved(lay("LAS RUTAS DEL AIRE", "block", fit=(4.1, .3), fine=.05), 10.7, 3.95))]


def advertisement(m, x, z, picture, text, ground, paint, w=3.2, h=4.2):
    """A tall bill of two words and a beast."""
    framed(m, x, z, w, h, ground, WHITE)
    layers = [("#e9a94c", [[circle(1.12, 24, x + w / 2, z + 2.55)]]), (paint, [[oblong(w, .95, x + w / 2, z + .475)]])]
    layers += [(p, moved(q, x + w / 2, z + 1.05, size=2.5)) for p, q in drawing(picture)]
    layers += [("#f6efdc", moved(lay(text[0], "block", fit=(w - .4, .38), fine=.05), x + w / 2, z + .62)), ("#f6efdc", moved(lay(text[1], "block", fit=(w - .8, .18), fine=.07), x + w / 2, z + .22))]
    flat(m, "smooth", layers, -.06, vary=.02)


def clock(m, x, z, r=.95):
    """A clock as tall as a child. It has shown ten past ten for as long as anybody remembers."""
    with m.at(x, 0, z), m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
        lathe(m, "plastic", [(0, .1), (r - .07, .1), (r - .07, .13), (r, .13), (r, 0)][::-1], seg=36, limit=40, tint=TEAL)
        lathe(m, "smooth", [(r - .08, .104), (0, .104)], seg=36, tint="#f4efe0")
    marks = [oblong(.05 if k % 3 else .09, .16, 0, r * .8) @ np.array([(math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))]) + (x, z) for k, a in enumerate(np.arange(12) * math.pi / 6)]
    hands = []
    for a, long, wide in ((-math.radians(55), .5, .08), (math.radians(60), .74, .055)):
        q = np.array([(-wide / 2, -.12), (wide / 2, -.12), (wide / 3, long), (-wide / 3, long)])
        hands.append(q @ np.array([(math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a))]) + (x, z))
    flat(m, "plastic", [(INK, [[q] for q in marks + [circle(.06, 10, x, z)]]), (CORAL, [[q] for q in hands])], -.108)
