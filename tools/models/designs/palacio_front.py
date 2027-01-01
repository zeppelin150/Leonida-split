"""What stands at the foot of the Palacio del Sol: the round lobby under its dome, the roof where the cars draw up, two basins with leaping dolphins, and a row of shops behind
arches on either side."""
import math

import numpy as np

from parts.mouldings import blocks
from parts.plants import bush
from parts.plants_more import royal
from shop.letters import lay, moved, raised
from shop.outline import fill
from shop.solids import lathe

from .palacio_ground import awning, backdoor, bay, front, grille, service
from .palacio_house import arcade, deck, plain
from .palacio_kit import DEEP, GOLD, TURQUOISE, WHITE, arched, bars, belt, handrail, parapet, stamp, strip
from .palacio_sea import dolphin, dome, scallop, seahorse
from .palacio_terrace import clipped
from .palacio_tower import BLOCKS, BLUSH, FOOT, ROSE

MIDDLE, R = (0., 8.6), 9.5                                 # the lobby
SHOPS, WALK, EDGE, LID = 34., 14.5, 20., 5.4               # the shops begin there; their windows, the arches before them, the terrace over them


def lobby(m):
    """A round hall with tall windows, its dome seen between the towers, and the low house that joins them behind it."""
    (x, y), n = MIDDLE, 9
    a = np.linspace(0, math.pi, n + 1)
    at, step = np.column_stack([x + R * np.cos(a), y + R * np.sin(a)]), 2 * R * math.sin(math.pi / n / 2)
    k = arched(step, 8.6, 1.2, 5.6, door=False)
    for j, (p, q) in enumerate(zip(at, at[1:])):
        with m.along(p, q):
            front(m, step, FOOT, [(step / 2, 2.7, 3.9, ("living", "gallery", "dining")[j % 3], j in (3, 4, 5))], BLUSH)
            stamp(m, k, [(step / 2, 0, FOOT + .1)], BLUSH, open_=0)
            blocks(m, "smooth", [(-.32, -.3, 0), (-.4, -.38, 0), (-.4, -.38, 12.9)], [(.32, .1, 12.9), (.4, .1, .6), (.4, .1, 13.3)], "klrt", WHITE)
            m.quads("smooth", [[(-.4, -.38, 12.9), (-.4, .1, 12.9), (.4, .1, 12.9), (.4, -.38, 12.9)]], tint=WHITE)
    lathe(m, "smooth", [(R * .982, FOOT - .1), (R + .35, FOOT), (R + .35, FOOT + .25), (R * .982, FOOT + .3)], x, y, 0, 36, limit=40, first=0, sweep=180, tint=WHITE)          # back to the flat walls
    lathe(m, "stucco", [(R, 13.6), (R, 14.3)], x, y, 0, 36, tint=BLUSH)
    dome(m, x, y, 14.2, R * 1.02, 8.4, tip=4.2, seg=40, ribs=20, drum=1., rows=10)
    for s in (1, -1):
        with m.along(*(((10, 12.5), (8.6, 12.5)) if s > 0 else ((-8.6, 12.5), (-10, 12.5)))):
            plain(m, 1.4, FOOT, 14, ROSE)
        with m.along(*(((10, -11), (10, -12.5)) if s > 0 else ((-10, -12.5), (-10, -11)))):
            plain(m, 1.5, -.8, FOOT, ROSE)
    lathe(m, "stucco", [(R, 11.5), (R, 13.6)], x, y, 0, 18, first=180, sweep=180, tint=BLUSH)
    with m.along((-10, -11.), (10, -11.)):                       # behind, the ballroom with its five arches
        front(m, 20, 3.9, [(4 * c + 2, 2.9, 3.1, "dining", c == 2) for c in range(5)], BLUSH)
        stamp(m, arched(4., 7.6, 1.45, 4.6, .5), [(4 * c + 2, 0, 3.9) for c in range(5)], BLUSH, open_=0)
        belt(m, [(0, 0), (20, 0)], 11., .55, .4, "cornice")
    deck(m, -10, -11, 10, 10, 11.5), parapet(m, [(-10, -11), (10, -11)], 11.5, 1., paint=BLUSH, closed=False)


def porch(m):
    """The roof before the door: its front bent like a bow, the name in gold letters on it, a shell and two sea horses over that, on four bundles of columns."""
    x = np.linspace(-13.5, 13.5, 19)
    bow = lambda d: np.column_stack([x[::-1], 27.2 + d + 2.2 * np.cos(x / 13.5 * math.pi / 2)])
    low, high, back = 6.1, 7.5, 16.
    line = bow(0)
    rim = np.vstack([(13.5, back), line, (-13.5, back)])
    p, t = fill([*rim])
    for z, turn in ((high, 1), (low, -1)):
        m.put("smooth", np.column_stack([p, np.full(len(p), z)]), t[:, ::turn], np.repeat([(0, 0, float(turn))], len(p), 0), tint="#f3e7d6" if turn > 0 else WHITE)
    strip(m, "stucco", rim, low, high, BLUSH)
    for x0, x1 in ((-13.5, -5.5), (5.5, 13.5)):                  # its back, either side of the round hall
        strip(m, "stucco", [(x0, back), (x1, back)], low, high, BLUSH)
    belt(m, rim, high - .4, .4, .35, "cornice"), belt(m, rim, low - .02, .2, .1, "string")
    strip(m, "led", bow(.02), low + .13, low + .18, "#ffe2ad"), _name(m, line, (low + high) / 2 - .02)
    for s in (-1, 1):
        for cx, cy in ((11.9, 26.6), (4.9, 28.3), (11.9, 19.)):
            _bundle(m, s * cx, cy, low)
        with m.at(s * 9.2, 27.6, high - .02, turn=90 - s * 62):
            blocks(m, "stucco", [(-.8, -.8, 0)], [(.8, .8, .7)], "klrft", ROSE), seahorse(m, z=.7, high=4.3, seg=10)
        with m.at(s * 5.4, 28.2, high - .03, turn=180):
            scallop(m, 0, 0, 1.5, 0, .26, 9, BLUSH, GOLD, rows=4, back=True)
    with m.at(0, 28.9, high - .03, turn=180):
        scallop(m, 0, 0, 3.0, 0, .24, 15, WHITE, GOLD, rows=6, back=True)
    for cx, cy in ((-8.4, 23), (0, 23.4), (8.4, 23)):            # coffers that glow
        blocks(m, "smooth", [(cx - 3.2, cy - 2.6, low - .22), (cx - 3.2, cy + 2.35, low - .22), (cx - 3.2, cy - 2.35, low - .22), (cx + 2.95, cy - 2.35, low - .22)],
               [(cx + 3.2, cy - 2.35, low), (cx + 3.2, cy + 2.6, low), (cx - 2.95, cy + 2.35, low), (cx + 3.2, cy + 2.35, low)], "klrfb", BLUSH)
        blocks(m, "led", [(cx - 2.9, cy - 2.3, low - .05), (cx - 2.9, cy + 2.2, low - .05)], [(cx + 2.9, cy - 2.2, low - .01), (cx + 2.9, cy + 2.3, low - .01)], "klrfb", "#ffe2ad")
        lathe(m, "brass", [(.5, low - .6), (.55, low - .62), (.5, low - .55), (.05, low - .5), (.05, low)], cx, cy, 0, 14, tint=GOLD)
        lathe(m, "lamp", [(0, low - .95), (.36, low - .85), (.5, low - .6)], cx, cy, 0, 14, tint="#ffe7bd")
    deck(m, -13.5, 17.4, 13.5, 30.6, .02, tint="#e7cdb8")
    blocks(m, "smooth", [(-8., 17.2, -.5), (-7.4, 17.2, .16)], [(8., 19.6, .16), (7.4, 19.1, .3)], "klrft", "#f1e6d6")
    _arrivals(m), _tiled_sun(m, 0, 22.6, high + .012)


def _tiled_sun(m, x, y, z, r=4.1):
    """A sun laid in tiles on the roof of the porch: a thousand balconies look down on it."""
    a = np.linspace(0, 2 * math.pi, 33)
    ring = lambda far, up: np.column_stack([x + far * np.cos(a), y + far * np.sin(a), np.full(33, z + up)])
    for outer, inner, up, paint in ((r, r * .93, 0, GOLD), (r * .9, r * .40, 0, TURQUOISE), (r * .38, .01, .004, GOLD)):
        m.grid("smooth", np.stack([ring(outer, up), ring(inner, up)]), tint=paint)
    for k in range(16):
        t, far, half = math.tau * k / 16, r * (.86 if k % 2 else .7), .13
        m.put("smooth", [(x + d * math.cos(v), y + d * math.sin(v), z + .008) for d, v in ((r * .42, t - half), (far, t), (r * .42, t + half))], [(0, 1, 2)], np.repeat([(0, 0, 1.)], 3, 0), tint=WHITE if k % 2 else "#f0c04a")


def _name(m, line, z):
    """PALACIO DEL SOL along the bent front, each letter set on the curve."""
    letters = moved(lay("PALACIO DEL SOL", "roman", .92), 0, 0)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    for word in letters:
        mid = sum((q[:, 0].min() + q[:, 0].max()) / 2 for q in word) / len(word)
        s = far[-1] / 2 + mid
        k = min(np.searchsorted(far, s) - 1, len(line) - 2)
        a, b = line[k], line[k + 1]
        with m.along(a, b, z):
            raised(m, "brass", [[q - (mid - (s - far[k]), 0) for q in word]], .14, -.05, GOLD, soft=0)
            whole = np.vstack(word)
            centre = (whole.min(0) + whole.max(0)) / 2           # the same letter a little larger behind it glows, so that the name can be read at night
            raised(m, "led", [[centre + (q - centre) * (1.13, 1.09) - (mid - (s - far[k]), 0) for q in word]], .03, -.005, "#ffe0a0", soft=0)


def _bundle(m, x, y, high):
    """Four slim columns on one foot, a gilded ring of leaves at their heads."""
    blocks(m, "smooth", [(x - .72, y - .72, 0), (x - .8, y - .8, high - .35)], [(x + .72, y + .72, .75), (x + .8, y + .8, high)], "klrftb", WHITE)
    for a in (-.38, .38):
        for b in (-.38, .38):
            lathe(m, "stucco", [(.27, .75), (.27, .9), (.21, 1.), (.2, high - 1.1)], x + a, y + b, 0, 9, limit=50, tint=BLUSH)
            lathe(m, "brass", [(.2, high - 1.1), (.26, high - 1.02), (.22, high - .95), (.4, high - .34)], x + a, y + b, 0, 9, limit=50, tint=GOLD)


def _arrivals(m):
    """Two gilded trolleys piled with luggage, a rope before the doors, and the porters' desk under an umbrella of its own."""
    for x, y, turn in ((4.9, 20.9, 14), (-7.1, 21.4, 78)):
        with m.at(x, y, .02, turn=turn):
            blocks(m, "smooth", [(-.6, -.32, .16)], [(.6, .32, .24)], "klrftb", "#8f2f35")
            for a in (-.57, .57):
                blocks(m, "brass", [(a - .02, -.3, .24), (a - .02, .26, .24), (a - .02, -.3, 1.78)], [(a + .02, -.26, 1.8), (a + .02, .3, 1.8), (a + .02, .3, 1.84)], "klrft", GOLD)
            blocks(m, "brass", [(-.57, -.02, 1.82), (-.55, -.3, .05), (.45, -.3, .05), (-.55, .2, .05), (.45, .2, .05)], [(.57, .02, 1.86), (-.45, -.2, .16), (.55, -.2, .16), (-.45, .3, .16), (.55, .3, .16)], "klrftb", GOLD)
            for a, b, c, d, h, paint in ((-.5, .02, -.26, .24, .62, "#3f6f73"), (.06, .5, -.22, .22, .5, "#b98a5a"), (-.44, .1, -.2, .2, .92, "#d9c9a8"), (.12, .44, -.16, .2, .82, "#c96a55")):
                blocks(m, "smooth", [(a, c, .24 if h < .7 else .63 if a < 0 else .51)], [(b, d, h)], "klrft", paint)
    _ropes(m)


def _ropes(m):
    for s in (-1, 1):
        for k in range(3):
            lathe(m, "brass", [(.16, 0), (.16, .03), (.03, .06), (.03, .9), (.055, .95), (0, 1.02)], s * 3.4, 19.9 + k * 1.3, .02, 9, limit=50, tint=GOLD)
        blocks(m, "canvas", [(s * 3.4 - .02, 19.9 + k * 1.3 + .04, .68) for k in range(2)], [(s * 3.4 + .02, 21.2 + k * 1.3 - .04, .76) for k in range(2)], "klrftb", "#8f2f35")


def basin(m, s):
    """A half-moon of water with a scallop in its middle, out of which a sea horse rises, and three dolphins that leap round it."""
    cx, cy, a = s * 24.2, 15.2, np.linspace(0, math.pi, 25)
    ring = lambda r, d=0.: np.column_stack([cx + (r + .0) * np.cos(a), cy - d + r * 1.28 * np.sin(a)])
    at = lambda q, z: np.column_stack([q, np.full(len(q), z)])
    outer, inner = np.vstack([ring(9.0, .0), ]), ring(8.45)
    for stuff, p, q, paint in (("stucco", at(outer, -.6), at(outer, .55), ROSE), ("smooth", at(outer, .55), at(outer * 1, .62), WHITE), ("smooth", at(outer, .62), at(inner, .62), WHITE), ("smooth", at(inner, .62), at(inner, .1), TURQUOISE)):
        m.grid(stuff, np.stack([p, q]), tint=paint)
    blocks(m, "stucco", [(cx - 9, cy - .5, -.6)], [(cx + 9, cy, .55)], "klrft", ROSE), blocks(m, "smooth", [(cx - 9.05, cy - .55, .55)], [(cx + 9.05, cy + .06, .63)], "klrftb", WHITE)
    fan = np.array([(cx, cy), *inner])
    tri = [(0, j, j + 1) for j in range(1, len(inner))]
    m.put("smooth", at(fan, .1), tri, np.repeat([(0, 0, 1.)], len(fan), 0), fan, tint=[*[(.13, .45, .50)], *[(.38, .74, .74)] * len(inner)])
    m.put("water", at(fan, .46), tri, np.repeat([(0, 0, 1.)], len(fan), 0), fan, tint="#7fd6d4", fade=.6)
    y = cy + 5.
    lathe(m, "smooth", [(1.5, .1), (1.5, .8), (1.1, 1.), (.8, 1.7), (1.3, 2.1), (2.7, 2.5), (2.85, 2.7), (2.6, 2.66), (0, 2.3)], cx, y, 0, 24, limit=40, tint=WHITE)
    lathe(m, "water", [(2.55, 2.6), (0, 2.6)], cx, y, 0, 24, tint="#a9e2df")
    seahorse(m, cx, y, 2.3, 4.2, 180 if s > 0 else 0, seg=10)
    for t, d, tip in ((18, 5.6, 8), (90, 6.0, 0), (162, 5.6, 8)):
        px, py = cx + d * math.cos(math.radians(t)), cy + 1.1 * d * math.sin(math.radians(t)) + .6
        lathe(m, "smooth", [(.8, .1), (.55, .5), (.2, 1.0), (.14, 1.6)], px, py, 0, 10, tint="#cfe6e2"), dolphin(m, px, py, 1.55, t + 62, tip, 2.7)
    for t in np.radians(np.linspace(14, 166, 9)):                # jets that fall inwards
        _jet(m, (cx + 8.1 * math.cos(t), cy + 10.3 * math.sin(t)), (cx + 3.3 * math.cos(t), y + 3.3 * math.sin(t)), 2.3)
    for k in range(8):
        t = math.radians(45 * k)
        _jet(m, (cx + 2.6 * math.cos(t), y + 2.6 * math.sin(t)), (cx + 3.9 * math.cos(t), y + 3.9 * math.sin(t)), 2.75, 2.7)
    for t in (30, 150):
        lathe(m, "lamp", [(.16, .3), (.12, .4), (0, .44)], cx + 5 * math.cos(math.radians(t)), cy + 7 * math.sin(math.radians(t)), 0, 8, tint="#d9fff6")


def _jet(m, a, b, high, z=.5):
    """An arc of water, white where it breaks."""
    t = np.linspace(0, 1, 7)
    a, b = np.array(a), np.array(b)
    way = (b - a) / np.hypot(*(b - a))
    p = np.column_stack([a + (b - a) * t[:, None], z + (high - z) * 4 * t * (1 - t) - (z - .5) * t])
    w = np.array([-way[1], way[0], 0]) * np.linspace(.03, .10, 7)[:, None]
    m.both("glass", np.stack([p - w, p + w], 1), tint="#f2fbfb", fade=.7), m.both("glass", np.stack([p - (0, 0, .04), p + (0, 0, .05)], 1), tint="#f2fbfb", fade=.7)


NAMES = {1: ("PERLAS", "CORAL", "HELADOS", "LA CONCHA", "ALBA", "MAREAS"), -1: ("SOMBREROS", "CAFÉ SOL", "NÁCAR", "GALERÍA", "BRISA", "RON Y MIEL")}
GOODS = {1: ("jewels", "barber", "gallery", "counter", None, "icecream", "pharmacy", "grocer", "cigars", None, "shop", "living", "dive", "gallery"),
         -1: ("shop", "pharmacy", "cafe", "club", None, "jewels", "icecream", "gallery", "counter", None, "dive", "barber", "dining", "jewels")}         # what the names promise


def shops(m, s):
    """Fourteen arches, a walk behind them, and twelve shop windows; over it a terrace for the rooms on the first floor."""
    n, x0, x1 = 14, SHOPS, 90.
    long, step = x1 - x0, (x1 - x0) / 14
    a, b = ((x1, WALK), (x0, WALK)) if s > 0 else ((-x0, WALK), (-x1, WALK))
    with m.along(a, b):
        _windows(m, s, long, step)
    a, b = ((x1, EDGE), (x0, EDGE)) if s > 0 else ((-x0, EDGE), (-x1, EDGE))
    with m.along(a, b):
        arcade(m, long, LID - .1, n, .6, paint=ROSE)
        belt(m, [(0, 0), (long, 0)], LID - .1, .3, .25, "shelf"), _terrace_edge(m, long, n, step)
    _walk(m, s, x0, x1), _flanks(m, s)
    for k in range(0, n, 3):
        x = s * (x0 + step * (k + 1))
        lathe(m, "led", [(.0, LID - .8), (.16, LID - .72), (.2, LID - .5), (.1, LID - .36), (0, LID - .35)], x, 17.2, 0, 6, tint="#ffe3b0"), blocks(m, "brass", [(x - .015, 17.185, LID - .4)], [(x + .015, 17.215, LID - .12)], "klrf", GOLD)


def _windows(m, s, long, step):
    """What the shops show, their names in brass, blinds over every other one, and two benches under shells."""
    n, goods = 14, GOODS[s]
    front(m, long, LID - .1, [(step * (k + .5), 3.1, 3.2, goods[k], k % 2 == 0) for k in range(n) if goods[k]], BLUSH)
    for k, name in zip((0, 2, 5, 7, 10, 12), NAMES[s]):
        raised(m, "brass", moved(lay(name, "roman", .34, fit=(2.9, .36), fine=.1), step * (k + .5), 3.62), .05, 0, GOLD, soft=0)
    for k in (1, 3, 6, 8, 11, 13):
        awning(m, step * (k + .5), 3.75, 3.3, 1.2, .6, paints=(TURQUOISE if k % 3 else DEEP, WHITE))
    for k in (4, 9):
        with m.at(step * (k + .5), -.5, .1):
            blocks(m, "smooth", [(-1.2, -.3, 0), (-1.2, -.3, .42)], [(-.9, .3, .42), (1.2, .3, .5)], "klrftb", WHITE), blocks(m, "smooth", [(.9, -.3, 0)], [(1.2, .3, .42)], "klrf", WHITE)
            scallop(m, 0, 1.5, 1.1, .5, .25, 9, BLUSH, GOLD, rows=4)


def _walk(m, s, x0, x1):
    """The floor and the ceiling of the walk, and an arch at each end of it."""
    for x, turn in ((x0, -s), (x1, s)):
        x += .03 if x == x0 else -.03
        far = EDGE - .62
        a, b = ((s * x, WALK), (s * x, far)) if turn > 0 else ((s * x, far), (s * x, WALK))
        with m.along(a, b):
            arcade(m, far - WALK, LID - .1, 1, .5, 2.9, paint=ROSE, pier_=1.7), strip(m, "stucco", [(0, 0), (far - WALK + .6, 0)], LID - .1, LID + .1, ROSE), blocks(m, "smooth", [(0, -.04, LID + .05)], [(far - WALK + .6, .2, LID + .32)], "klrftb", WHITE)
    lo, hi = sorted((s * x0, s * x1))
    deck(m, lo, WALK, hi, EDGE, .1), deck(m, lo, 8, hi, EDGE, LID + .1, tint="#ecd9c6")
    strip(m, "smooth", [(hi + .07, WALK), (hi + .07, EDGE + .5), (lo - .07, EDGE + .5), (lo - .07, WALK)], -.7, .1, WHITE), deck(m, lo - .07, EDGE, hi + .07, EDGE + .5, .1)
    m.quads("smooth", [[(lo + .2, WALK, LID - .12), (lo + .2, EDGE - .1, LID - .12), (hi - .2, EDGE - .1, LID - .12), (hi - .2, WALK, LID - .12)]], tint="#f6e9db")


def _flanks(m, s):
    """The sides of the shops, from their windows back to the towers, and the towers' own feet between the basins and the shops."""
    for x, turn in ((SHOPS, -s), (90., s)):
        y = BLOCKS[1][3] - 2 if x == SHOPS else BLOCKS[4][3] - 1
        with m.along(*(((s * x, y), (s * x, WALK)) if turn > 0 else ((s * x, WALK), (s * x, y)))):
            plain(m, WALK - y, -.8, LID + .1, BLUSH)
            if x > SHOPS:                                        # a shell on the bare wall one meets on coming round the corner
                scallop(m, (WALK - y) / 2, 1.5, 1.9, 0, .2, 13, WHITE, GOLD, rows=5)
    with m.along(*(((94, 8), (89.9, 8)) if s > 0 else ((-89.9, 8), (-94, 8)))):
        plain(m, 4.1, -.8, FOOT, ROSE), grille(m, 2., 1.8, 1.4, 1.2)
    _feet(m, s)


def _feet(m, s):
    """The foot of the middle towers behind the basins, drawn from its other end on the other side so that the two mirror each other."""
    a, b = ((34, 12.5), (8.6, 12.5)) if s > 0 else ((-8.6, 12.5), (-34, 12.5))
    with m.along(a, b):
        front(m, 25.4, FOOT, [(x if s > 0 else 25.4 - x, 3.2, 3.9, r, False) for x, r in ((4., "dining"), (8.4, "dining"), (12.8, "club"), (17.2, "gallery"), (21.4, "living"))], ROSE)
        for x in (1.9, 6.2, 10.6, 15., 19.3):
            blocks(m, "smooth", [((x if s > 0 else 25.4 - x) - .3, -.34, 0)], [((x if s > 0 else 25.4 - x) + .3, 0, FOOT - .1)], "klr", WHITE)
        belt(m, [(0, 0), (25.4, 0)], FOOT - .46, .4, .5, "shelf")


def _terrace_edge(m, long, n, step):
    z, low = LID + .2, LID - .1
    m.quads("smooth", [[(0, 0, z), (long, 0, z), (long, .5, z), (0, .5, z)], [(long, .5, LID), (0, .5, LID), (0, .5, z), (long, .5, z)],          # the kerb all of it stands on, and its ends
                       [(0, .6, low), (0, 0, low), (0, 0, z), (0, .6, z)], [(long, 0, low), (long, .6, low), (long, .6, z), (long, 0, z)]], tint=WHITE)
    blocks(m, "smooth", [(max(0, step * k - .3), -.05, z) for k in range(n + 1)], [(min(long, step * k + .3), .5, z + 1.2) for k in range(n + 1)], "klrftb", WHITE)
    for k in range(n):
        with m.at(0, .2, z):
            bars(m, [(step * k + .3, 0), (step * (k + 1) - .3, 0)], 1.02), handrail(m, [(step * k + .3, 0), (step * (k + 1) - .3, 0)], 1.02)


def behind(m):
    """The side towards the town: kitchens and lorries at one end, rooms with doors on the garden along the rest."""
    for s in (1, -1):
        for k, (x0, x1, _, y, paint, _, _) in enumerate(BLOCKS):
            a, b = sorted((s * x0, s * x1))
            with m.along((a, -y), (b, -y)):
                if s < 0 and k >= 3:
                    _yard(m, b - a, paint, k)
                    continue
                n = round((b - a) / 4.4)
                w = (b - a) / n
                front(m, b - a, FOOT, [(w * (c + .5), 2.8, 3.1, m.pick(("living", "suite", "gallery", "dining")), c == n // 2) for c in range(n)], paint)
                awning(m, w * (n // 2 + .5), 3.9, 3.2, 1.4, paints=(TURQUOISE, WHITE))
                belt(m, [(-.02, 0), (b - a + .02, 0)], FOOT - .34, .32, .25, "shelf")


def _yard(m, long, paint, k):
    holes = [(1.6, 0, 5.2, 3.4), (7.4, 0, 11., 3.4)] if k == 3 else []
    plain(m, long, -.8, FOOT, paint, holes=holes)
    for a, _, b, h in holes:
        service(m, (a + b) / 2, b - a, h, shut=.05 if a < 5 else .6), bay(m, (a + b) / 2, b - a, h)
    backdoor(m, 13.2 if k == 3 else 3.), grille(m, 8.2 if k == 4 else 6.3, 3.6 if k == 3 else 1.3, 1.8 if k == 4 else .9, 1.)


def planting(m):
    """Royal palms along the drive and before the shops, clipped hedges between them."""
    for s in (1, -1):
        for x, y, high in ((15.2, 29.4, 11.5), (33.2, 28.6, 10.5), (43, 23.2, 9.5), (57, 23.4, 10), (71, 23.2, 9.), (85, 23.3, 9.6)):
            royal(m, high + m.rnd(-.5, .6), x=s * x, y=y, plain=True, turn=m.rnd(0, 360))
        for a, b in ((36, 50), (52, 64), (66, 78), (80, 90)):
            clipped(m, (s * a, 22.1), (s * b, 22.1), .7)
        for x in (38, 47, 53, 62, 67, 76, 81, 89):
            with m.at(s * x, 22.9, 0):
                bush(m, m.pick(("ixora", "hibiscus", "croton")), .9, .8, plain=True)
