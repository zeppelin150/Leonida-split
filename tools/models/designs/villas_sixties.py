"""The seventh villa of Islas del Sol: a pilot's house of 1962 under a folded roof, glass up into its gables, with pierced blocks, a rubble chimney and a runway to the front door."""
import math

import numpy as np

from parts import furniture, gardens, rooftop, steel
from parts.modern import bars
from parts.mouldings import blocks
from shop.colour import tint as light
from shop.order import model
from shop.solids import beam, box, floor, lathe, plate, rod, sweep, tube

from .villas_airfield import barrel, burst, chevrons, kettle, letterbox, stack, windsock, woodpile, yard_door
from .villas_gardens import planted, sloped, trees
from .villas_glass import INK, battens, clear_of, fire_bowl, glass_wall, jointed, laid_flat, slab
from .villas_ground import bed, boulder, fig, grow, pool_in, pool_lamps, retaining, rose, trough, turf
from .villas_rooms import gable
from .villas_shell import EDGE, FLOOR, HALF, LOT, SEA, UPPER, block, gather, mottled, wall, words
from .villas_things import bins, chair, cooler, drum, gas, meters, rags, ring, round_chair, stool, sunbed, table

CREAM, TANGERINE, MUSTARD, WALNUT, CHALK, LAGOON = "#efe5cf", "#e8702a", "#dfa52e", "#d2935f", "#f7f3ea", "#2f9c97"
BAY, FRONT, REAR, RIM = 3.5, 7.6, -1.6, .28                      # one fold of the roof, the glass towards the street and towards the sea
END, VALLEY, PEAK, THICK = 2.5 * BAY, 6.3, 8.5, .2


@model("sol_villa_{:02d}", (7,), dirt=.5)
def zulu_time(m, n):
    """He flew the night mail for thirty years. The house was the newest thing on the island in 1962, and he has never seen a reason to change it."""
    retaining(m, "block", CREAM, coping=CHALK, age=.6, weeps=3.4, rust=True)
    fig(m, LOT[3], LOT[0], [(4., -3, 5., 2.6, .8)]), fig(m, LOT[2], LOT[3], [(13.6, -3, 4.4, 2.9, .75)])
    _roof(m), _on_the_roof(m), _struts(m), _front(m), _back(m), _ends(m), _route(m), _by_the_chimney(m), _floor(m), _runway(m), _garden(m), _pool(m), _pit(m), _wing(m), _works(m)
    mottled(m, "stucco", .16, 1.9)
    gather(m, "dock", plastic=("gloss", None), varnish=("dock", None), bare=("dock", None), gravel=("stucco", "#8f8b82"), paint=("gloss", None), seam=("steel", None), tread=("steel", None))


# the house --------------------------------------------------------------------------------------------------------------

def _folds():
    """The roof's lines from -x to +x: where each lies, how high, and whether it is a ridge. Its two edges hang on past the last valley."""
    x = [-END - .3, *(np.arange(-4, 5) * BAY / 2), END + .3]
    z = [PEAK if k % 2 else VALLEY for k in range(11)]
    z[0] = z[-1] = VALLEY - .3 * (PEAK - VALLEY) / (BAY / 2)
    return x, z, [k % 2 == 1 for k in range(11)]


def _roof(m):
    """Ten slabs leaning on one another like a sheet of folded paper. Every ridge runs out further than the valleys beside it. White on top, and orange underneath."""
    x, z, high = _folds()
    ends = [(-5.1, 10.7) if k else (-4.2, 9.7) for k in high]
    top, low, rims = [], [], []
    for k in range(10):
        (a, b), (p, q), (e, f) = (x[k], x[k + 1]), (z[k], z[k + 1]), (ends[k], ends[k + 1])
        cut = np.linspace(0, 1, 7)
        ya, yb = e[0] + (e[1] - e[0]) * cut, f[0] + (f[1] - f[0]) * cut
        top += [[(a, ya[i], p), (b, yb[i], q), (b, yb[i + 1], q), (a, ya[i + 1], p)] for i in range(6)]
        low += [[(b, yb[i], q - THICK), (a, ya[i], p - THICK), (a, ya[i + 1], p - THICK), (b, yb[i + 1], q - THICK)] for i in range(6)]
        rims += [[(b, f[1], q - THICK), (a, e[1], p - THICK), (a, e[1], p), (b, f[1], q)], [(a, e[0], p - THICK), (b, f[0], q - THICK), (b, f[0], q), (a, e[0], p)]]
    for s, k in ((-1, 0), (1, 10)):
        a, b = (ends[k] if s > 0 else ends[k][::-1])
        rims.append([(x[k], a, z[k] - THICK), (x[k], b, z[k] - THICK), (x[k], b, z[k]), (x[k], a, z[k])])
    m.quads("stucco", top, tint=CHALK), m.quads("stucco", low, tint=TANGERINE), m.quads("stucco", rims, tint="white")
    for k in range(2, 10, 2):
        _silted(m, x[k], *ends[k])


def _silted(m, x, y0, y1):
    """What the rain leaves in a valley of the roof."""
    rise = .16 * (PEAK - VALLEY) / (BAY / 2)
    for s in (-1, 1):
        edge = [(x, y0 + .02, VALLEY + .006), (x + .16 * s, y0 - .05, VALLEY + rise + .006), (x + .16 * s, y1 + .05, VALLEY + rise + .006), (x, y1 - .02, VALLEY + .006)]
        m.quads("stucco", [edge[::s]], tint="#a59f8f")
    with m.at(x, 0, VALLEY + .09):
        gardens.litter(m, -.1, y0 + .3, .1, y1 - .3, 1.8, "fallen needles oak rust", plain=True)


def _on_the_roof(m):
    """An aerial, the pipes of the kitchens and bathrooms, and a patch where a coconut came down in 1987."""
    slope = (PEAK - VALLEY) / (BAY / 2)
    with m.at(1.1, 5.8, VALLEY + slope * .6):
        rooftop.aerial(m)
    for x, y in ((4.3, -.4), (-2.9, 2.6), (-2.5, 2.6), (6.1, 3.4)):
        z = VALLEY + slope * min(abs(x - v) for v in np.arange(-5, 6, 2) * BAY / 2)
        lathe(m, "steel", [(.07, -.1), (.07, .5), (.11, .52), (.11, .6), (0, .64)], x, y, z, 8, limit=50, tint="silver"), lathe(m, "stucco", [(.2, -.16), (.08, .12)], x, y, z, 8, tint="#8d8879")
    for x, y0, y1, a, b, paint in ((7., -4.1, -3., .5, 1.1, "#e4ded0"), (2.9, 4.6, 5.5, .3, 1.2, "#d6cfbd"), (-6.1, 6.2, 7.9, .4, .9, "#e9dfc6")):
        q = [(x + s, y, VALLEY + slope * min(abs(x + s - v) for v in np.arange(-5, 6, 2) * BAY / 2) + .008) for s, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
        m.quads("stucco", [q], tint=paint)
    x, z, high = _folds()
    for k in range(10):                                          # where the sheets of roofing overlap
        for y in np.arange(-3.4, 9.6, 1.9) + m.rnd(-.2, .2):
            m.quads("stucco", [[(x[k], y, z[k] + .005), (x[k + 1], y, z[k + 1] + .005), (x[k + 1], y + .03, z[k + 1] + .005), (x[k], y + .03, z[k] + .005)]], tint="#c9c3b4")
    _air_marks(m, x[10], z[10])


def _air_marks(m, x, z, paint="#e9834a"):
    """What he painted on the two outer slopes to find his own roof from the air: its name, and beside the chimney the way to the nearest runway. 600 triangles."""
    lean = math.degrees(math.atan2(x - (END - BAY / 2), PEAK - z))
    with m.along((x, -3.3), (x, 8.8), z), m.at(0, 0, 0, tip=-lean):
        words(m, "ZULU TIME", 6.05, 1.62, 1.9, "retro", paint, -.016, fit=10.6)
    with m.along((-x, 1.7), (-x, -3.6), z), m.at(0, 0, 0, tip=-lean):
        words(m, "MIRADOR", 2.65, 2.2, 1.1, "retro", paint, -.016, fit=5.)
        m.put("gloss", [(px, -.016, pz) for px, pz in ((.2, .74), (3.4, .74), (3.4, .36), (5.1, .92), (3.4, 1.48), (3.4, 1.1), (.2, 1.1))], [(0, 1, 5), (0, 5, 6), (2, 3, 4)], tint=paint)


def _struts(m):
    """Thin steel legs, two to a shoe, that go up to the valleys: with the folds over them they make a row of diamonds."""
    for y in (9.35, -3.95):
        for x in (-2 * BAY, -BAY, BAY, 2 * BAY):
            lathe(m, "stone", [(.3, 0), (.24, .1), (.12, .13), (0, .13)], x, y, FLOOR, 8, limit=40, tint=CHALK)
            for s in (-1, 1):
                rod(m, "steel", (x + .05 * s, y, FLOOR + .08), (x + s * BAY / 2, y, VALLEY - THICK + .04), .055, 7, end="none", tint=CHALK)


def _front(m):
    """From left to right: stars, a studio behind a balcony, the hall from floor to gable with the door in it, another studio, the wall with the name."""
    with m.along((END, FRONT), (-END, FRONT)):
        _posts(m, [0, 1, 2, 3, 4, 5])
        for k in range(1, 5):
            peak(m, k * BAY, k * BAY + BAY)
        for k, room, paints, drawn in ((1, ("suite", .28), (MUSTARD, CHALK, TANGERINE), ()), (3, ("cigars", .02), (CHALK, TANGERINE, CHALK), ()), (4, ("suite", 0), (TANGERINE, CHALK, MUSTARD), ((.9, 3),))):
            _glass(m, k, UPPER + .03, room, (4.5,), paints, drawn)
        _hall(m, 2 * BAY)
        _glass(m, 3, FLOOR, ("gallery", 0))
        _studio(m, BAY)
    wall(m, (-BAY * 1.5, FRONT), (-END, FRONT), z1=UPPER - .3, tint="#f3dcc0", stuff="rubble", age=.3)
    wall(m, (END, FRONT), (BAY * 1.5, FRONT), z1=8.2, tint="#a79b84", age=.5, top=[(BAY, VALLEY - .15), (BAY / 2, PEAK - .15), (0, VALLEY - .15)])
    _clocks(m)
    with m.along((END, 8.5), (BAY * 1.5, 8.5)):
        stars(m, .114, .414, BAY - .114, 6.026, .47, .12, tint=CHALK, back=True)
        bars(m, "stucco", [(0, FLOOR, .12, 6.1), (BAY - .12, FLOOR, BAY, 6.1)], -.03, .16, "b", tint=CREAM), bars(m, "stucco", [(.12, FLOOR, BAY - .12, .42), (.12, 6.02, BAY - .12, 6.1)], -.03, .16, "", tint=CREAM)
    wall(m, (END, FRONT), (END, 8.34), z1=6.1, tint=CREAM), wall(m, (BAY * 1.5, 8.34), (BAY * 1.5, FRONT), z1=6.1, tint=CREAM)
    for x, a, b in ((END - .03, 8.34, FRONT), (BAY * 1.5 + .03, FRONT, 8.34)):      # and what one sees of them through the stars
        m.quads("stucco", [[(x, a, FLOOR), (x, b, FLOOR), (x, b, 6.1), (x, a, 6.1)]], tint="#a79b84")
    for x0, x1 in ((BAY / 2, BAY * 1.5 - .02), (-END, -BAY / 2)):
        slab(m, block(x0, FRONT - .02, x1, 8.85), UPPER, .3, CHALK, "stucco", "#f0e6d2", "stone", "#cdc4b2")
        panel_rail(m, [(x1 - .06, FRONT + .04), (x1 - .06, 8.78), (x0 + .06, 8.78), (x0 + .06, FRONT + .04)], UPPER)


def _posts(m, at, band=2, z1=VALLEY - THICK):
    """The uprights in the glass under each valley, and the edge of the floor between the storeys over so many bays from each end."""
    bars(m, "steel", [(max(.045, k * BAY - .07), FLOOR, min(5 * BAY - .045, k * BAY + .07), z1) for k in at], -.02, .16, tint=INK)
    bars(m, "steel", [(a, z, b, z1) for a, b, z in ((0, .05, UPPER if band == 2 else FLOOR), (5 * BAY - .05, 5 * BAY, UPPER))], -.005, .002, "tb", tint=INK)
    bars(m, "stucco", [(.045, UPPER - .32, band * BAY, UPPER + .04), ((5 - band) * BAY, UPPER - .32, 5 * BAY - .045, UPPER + .04)], -.005, .1, "lr", tint=CHALK)


def _glass(m, k, z0, room, cross=(), paints=(), drawn=()):
    """One bay of glass between two posts, three sheets wide, looking into a room, which is a picture and where in it one starts. paints fills the lower lights with panels, drawn
    lists the curtains. Upstairs the ceiling goes up into the fold."""
    a, b, count = k * BAY + .07, k * BAY + BAY - .07, 3
    top, storey = (UPPER - .3, (FLOOR, UPPER - .3)) if z0 < 1 else (VALLEY - THICK, (UPPER, UPPER + 2.9))
    glass_wall(m, a, b, z0, top, count, [(room[0], count, room[1])], .1, INK, cross, storey, curtains=drawn, linen=MUSTARD)
    step = (b - a) / count
    bars(m, "gloss", [(a + j * step + .03, z0 + .03, a + j * step + step - .03, cross[0] - .03) for j, paint in enumerate(paints) if paint], .02, .08, tint=np.repeat(np.array([light(p) for p in paints if p] * 5), 4, 0) if paints else None)


def peak(m, x0, x1, z0=VALLEY - THICK, z1=PEAK - THICK, y=.09):
    """The three-cornered glass under one fold, in a wall's frame, with its frame and uprights."""
    gable(m, x0, x1, z0, z1, y, "#ff9a48", "#ff9a48")          # his orange, paler, or it would be brown in there
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    bars(m, "steel", [(mid + d - .03, z0, mid + d + .03, z0 + (1 - abs(d) / half) * (z1 - z0)) for d in (-half * .5, 0, half * .5)] + [(x0, z0 - .04, x1, z0 + .05)], y - .1, y, tint=INK)
    for x in (x0, x1):
        beam(m, "steel", (x, y - .06, z0 + .0), (mid, y - .06, z1 + .0), .1, .09, bevel=0, cut=9., end="none", tint=INK)


def _hall(m, x):
    """The middle bay is glass from the floor to the roof, the lamp of burst glass hanging before it. One looks through the house to the sea, and up at his posters. An orange door."""
    glass_wall(m, x + .07, x + BAY - .07, FLOOR, 3.58, 3, [("living", 3, .46)], .1, INK, (2.62,))
    glass_wall(m, x + .07, x + BAY - .07, 3.58, VALLEY - THICK, 3, [("gallery", 3, .46)], .1, INK, storey=(3.1, 6.2), handle=False)
    a, b = x + BAY / 2 - .56, x + BAY / 2 + .56
    bars(m, "gloss", [(a, FLOOR + .02, b, 2.58)], -.02, .08, "b", tint=TANGERINE)
    for k in range(4):                                           # four little windows that climb across it
        bars(m, "gloss", [(a + .16 + .21 * k, 1.3 + .2 * k, a + .32 + .21 * k, 1.46 + .2 * k)], -.03, -.02, tint="#2b2622"), bars(m, "lamp", [(a + .18 + .21 * k, 1.32 + .2 * k, a + .3 + .21 * k, 1.44 + .2 * k)], -.034, -.03, "lrtb", tint="#f4c98a")
    bars(m, "steel", [(b - .16, 1., b - .12, 1.7)], -.08, -.02, tint="gold")
    for s in (x + .55, x + BAY - .55):
        drum(m, s, -.55, .26, .5, MUSTARD, z=FLOOR, glasses=0)
    with m.at(x + BAY / 2, -1.25, 5.25):
        burst(m, .2, .72)


def _studio(m, x):
    """Beside the door: walnut boards, a strip of window under the balcony, a bench with cushions."""
    m.quads("dock", [[(x, .1, FLOOR), (x + BAY, .1, FLOOR), (x + BAY, .1, 3.4), (x, .1, 3.4)]], tint="#3b2a1e")
    battens(m, x + .08, x + BAY - .08, FLOOR, 2.55, .145, .115, .05, .03, WALNUT, "dock", rails=False)
    glass_wall(m, x + .07, x + BAY - .07, 2.55, 3.4, 4, [("living", 4, 0)], .1, INK, storey=(FLOOR, 3.4), handle=False)
    box(m, "stone", (x + .5, -.62, FLOOR + .3), (x + BAY - .5, -.12, FLOOR + .4), bevel=.01, tint=CHALK), blocks(m, "steel", [(x + s, -.5, FLOOR) for s in (.75, BAY - .8)], [(x + s + .05, -.25, FLOOR + .3) for s in (.75, BAY - .8)], "klrf", INK)
    q = [[(x + .56 + .6 * k, -.6, FLOOR + .46), (x + 1.14 + .6 * k, -.6, FLOOR + .46), (x + 1.14 + .6 * k, -.14, FLOOR + .46), (x + .56 + .6 * k, -.14, FLOOR + .46)] for k in range(4)]
    for k, top in enumerate(q):
        box(m, "gloss", (top[0][0], top[0][1], FLOOR + .4), (top[2][0], top[2][1], FLOOR + .48), bevel=.02, tint=(TANGERINE, CREAM, MUSTARD, CREAM)[k])


def _clocks(m):
    """The name of the house in letters off a hangar, and over it the three times he lives by."""
    with m.along((-BAY * 1.5, FRONT), (-END, FRONT)):
        words(m, "ZULU TIME", BAY / 2, 1.5, .36, "retro", CHALK, -.05, fit=2.7), words(m, "ZULU TIME", BAY / 2 + .015, 1.485, .36, "retro", "#3a2f27", -.03, fit=2.7)
        for k, (name, hour, minute) in enumerate((("SOL", 128, 260), ("MIRADOR", 158, 260), ("ZULU", 278, 260))):
            with m.at(.75 + k * 1., 0, 2.5):
                with m.at(tip=90):
                    lathe(m, "gloss", [(.27, 0), (.27, .05), (.235, .06), (.235, .045), (0, .046)], seg=18, limit=40, tint=CHALK if k < 2 else TANGERINE), lathe(m, "gloss", [(.235, .05), (0, .052)], seg=18, tint=CHALK)
                for a, far, wide in ((hour, .13, .03), (minute, .2, .018)):
                    a = math.radians(a)
                    beam(m, "gloss", (0, -.058, 0), (far * math.sin(a), -.058, far * math.cos(a)), wide, .006, up=(0, -1, 0), bevel=0, cut=9., end="none", tint="#221f1c")
                words(m, name, 0, -.4, .1, "plain", CHALK, -.05)


def stars(m, x0, z0, x1, z1, size=.45, deep=.1, y=0., tint=CHALK, inner=.17, back=False):
    """A screen of pierced blocks, a four-pointed star cut through each, in a wall's frame. The shared ones have 120 triangles a block and more, these 24, with their back 32."""
    cols, rows = max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size))
    a, b, c = (x1 - x0) / cols, (z1 - z0) / rows, inner
    i, j = (v.ravel() for v in np.meshgrid(np.arange(cols), np.arange(rows)))
    star = np.array([(0, .5), (c, c), (.5, 0), (c, -c), (0, -.5), (-c, -c), (-.5, 0), (-c, c)])
    corner = np.array([(.5, .5), (.5, -.5), (-.5, -.5), (-.5, .5)])
    flat = np.concatenate([np.stack([star[2 * k + 1], corner[k], star[2 * k]]) for k in range(4)] + [np.stack([star[2 * k + 1], star[(2 * k + 2) % 8], corner[k]]) for k in range(4)])
    front = np.column_stack([flat[:, 0] * a, np.zeros(24), flat[:, 1] * b])
    p, q = star * (a, b), np.roll(star, -1, 0) * (a, b)
    sides = np.stack([np.column_stack([r[:, 0], np.full(8, d), r[:, 1]]) for r, d in ((q, 0), (p, 0), (p, deep), (q, deep))], 1)[:, [0, 1, 2, 0, 2, 3]].reshape(-1, 3)
    one = np.vstack([front, sides] + ([front[::-1] + (0, deep, 0)] if back else []))
    at = np.stack([x0 + (i + .5) * a, np.full(len(i), y), z0 + (j + .5) * b], -1)          # all in one plane, or one would see into the joints
    warm = m.dice.normal(0, .02, (len(at), 1, 1)) * (1, 0, -1)
    paint = light(tint) * (1 + warm + m.dice.normal(0, .05, (len(at), 1, 1)))
    m.put("stucco", (at[:, None] + one).reshape(-1, 3), np.arange(len(at) * len(one)).reshape(-1, 3), tint=np.broadcast_to(paint, (len(at), len(one), 3)).reshape(-1, 3))
    m.quads("stucco", [[(x0, y + deep, z0), (x0, y, z0), (x0, y, z1), (x0, y + deep, z1)], [(x1, y, z0), (x1, y + deep, z0), (x1, y + deep, z1), (x1, y, z1)]], tint=tint)


def panel_rail(m, path, z, high=1., gap=1.1, paints=(MUSTARD, None, CHALK, None, TANGERINE, None, None, LAGOON, None), y=0.):
    """A steel rail whose bays are filled by turns with coloured sheets and with wires. 45 triangles a bay."""
    k = 0
    for leg, (a, b) in enumerate(zip(path, path[1:])):
        long = math.dist(a, b)
        count = max(1, round(long / gap))
        with m.along(a, b, z):
            xs = np.linspace(0, long, count + 1)
            blocks(m, "steel", [(x - .018, -.018, 0) for x in xs[leg > 0:]], [(x + .018, .018, high) for x in xs[leg > 0:]], "klrf", CHALK), beam(m, "steel", (-.02, 0, high), (long + .02, 0, high), .06, .035, bevel=0, cut=9., tint=CHALK)
            for p, q in zip(xs, xs[1:]):
                k, paint = k + 1, paints[k % len(paints)]
                if paint and q - p > .6:
                    blocks(m, "gloss", [(p + .06, -.01, .1)], [(q - .06, .01, high - .1)], "kftblr", paint)
                else:
                    blocks(m, "steel", [(p, -.006, h) for h in (.2, .45, .7)], [(q, .006, h + .014) for h in (.2, .45, .7)], "kftb", CHALK)


def _back(m):
    """Glass on both floors from end to end, and a long balcony to have breakfast on."""
    with m.along((-END, REAR), (END, REAR)):
        _posts(m, [0, 1, 2, 3, 4, 5], 2.5)
        for k, room in enumerate((("cigars", .02), ("living", 0), ("gallery", .46), ("dining", .2))):
            _glass(m, k, FLOOR, room)
        up = (("suite", .18), (CHALK, MUSTARD, CHALK), ()), (("living", 0), (), ((2, 3),)), (("gallery", 0), (TANGERINE, CHALK, TANGERINE), ()), (("living", .46), (), ((0, 1.3),)), (("-suite", .1), (CHALK, MUSTARD, CHALK), ())
        for k, (room, paints, drawn) in enumerate(up):
            _glass(m, k, UPPER + .03, room, (4.5,) if paints else (), paints, drawn), peak(m, k * BAY, k * BAY + BAY)
    wall(m, (BAY * 1.5, REAR), (END, REAR), z1=3.4, tint=MUSTARD, age=.3)
    slab(m, block(-END, -3.25, END, REAR + .02), UPPER, .3, CHALK, "stucco", "#f0e6d2", "stone", "#cdc4b2")
    panel_rail(m, [(-END + .06, REAR - .05), (-END + .06, -3.18), (-2.2, -3.18)], UPPER), panel_rail(m, [(-1.05, -3.18), (END - .06, -3.18), (END - .06, REAR - .05)], UPPER)
    for x, paint in ((-5.2, TANGERINE), (-3.9, MUSTARD), (1.2, CHALK), (2.5, TANGERINE)):
        round_chair(m, x, -2.3, m.rnd(150, 210), paint, UPPER)
    drum(m, -4.55, -2.5, .25, .45, CHALK, z=UPPER), drum(m, 1.85, -2.5, .25, .45, CHALK, z=UPPER)
    with m.at(-1.62, -4., FLOOR):                                # where no leg of the roof comes down through it
        steel.spiral(m, UPPER - FLOOR, .74, 450, TANGERINE, CHALK, first=0.)


def _ends(m):
    """The short sides: painted block below, above it a pattern of panels and glass that he drew himself on the back of a flight plan."""
    for a, b, row in (((END, REAR), (END, FRONT), "mgwoggwm"), ((-END, FRONT), (-END, REAR), "og....wg")):
        wall(m, a, b, z1=UPPER - .3, tint=CREAM, stuff="block", age=.5)
        with m.along(a, b):
            bars(m, "stucco", [(0, UPPER - .3, 9.2, UPPER)], -.04, 0, tint=CHALK), bars(m, "stucco", [(.01, UPPER - .02, 9.19, UPPER - .001)], 0, .13, "lrb", tint=CHALK)
            step = 9.2 / len(row)
            bars(m, "steel", [(max(.006, k * step - .035), UPPER, min(9.194, k * step + .035), VALLEY - THICK) for k in range(len(row) + 1)], -.03, .1, "tb", tint=INK)
            for k, what in enumerate(row):
                x0, x1 = k * step + .035, k * step + step - .035
                if what == "g":
                    glass_wall(m, x0, x1, UPPER, VALLEY - THICK, 1, [("suite", 1, x0 / 9.2 * .8)], .1, INK, (4.5,), (UPPER, UPPER + 2.9))
                else:
                    bars(m, "gloss", [(x0, UPPER, x1, VALLEY - THICK)], .02, .1, "tblr", tint={"m": MUSTARD, "w": CHALK, "o": TANGERINE, ".": CHALK}[what])


def _route(m):
    """On the blank wall he painted the night mail: six fields, the legs between them, and the machine on its way home."""
    stops = [("SOL", .9, 1.25), ("ALT", 2.3, 2.5), ("NAV", 3.75, 1.6), ("PTO", 5.2, 2.7), ("MIR", 6.7, 1.75), ("ZUL", 8.2, 2.6)]
    with m.along((END, REAR), (END, FRONT)):
        for k, (name, x, z) in enumerate(stops):
            for r, paint, y in ((.25, CHALK, -.006), (.19, (TANGERINE, LAGOON, MUSTARD)[k % 3], -.009)):
                _painted(m, [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]], y, paint)
            words(m, name, x, z - .47, .31, "stencil", "#4d4a44", -.007)
        for (_, *here), (_, *there) in zip(stops, stops[1:]):
            _dashes(m, np.array(here), np.array(there))
        with m.at(6.28, 0, 2.72, lean=34, size=1.42):              # body, both wings, the tail
            for piece in ([(-.34, .03), (-.3, -.05), (.3, -.05), (.42, 0), (.3, .06)], [(.02, .0), (-.12, -.42), (-.02, -.42), (.18, .0)], [(.18, .0), (-.02, .42), (-.12, .42), (.02, .0)],
                          [(-.18, .0), (-.33, .17), (-.4, .17), (-.3, .0)], [(-.3, .0), (-.4, -.17), (-.33, -.17), (-.18, .0)]):
                _painted(m, piece, -.008, TANGERINE)
    for y in np.arange(-1.3, 7.3, .62):                          # what comes up at a wall's foot where nobody hoes
        if m.chance(.6):
            turf(m, "grass", 8.78, y, 8.9, y + m.rnd(.1, .5), 3, m.rnd(.12, .3), FLOOR)


def _painted(m, outline, y, paint):
    """A bulging shape painted on a wall, its corners counter-clockwise as one looks at it."""
    m.put("stucco", [(x, y, z) for x, z in outline], [(0, k, k + 1) for k in range(1, len(outline) - 1)], tint=paint)


def _dashes(m, a, b):
    """A broken line from one field to the next, curved as it is on an airline's map."""
    way, t = b - a, np.linspace(.1, .9, 13)[:, None]
    p = a + way * t + np.array([-way[1], way[0]]) * .5 * t * (1 - t) * (1 if b[1] > a[1] else -1)
    for (x, z), (u, v) in zip(p[::2], p[1::2]):
        beam(m, "stucco", (x, -.006, z), (u, -.006, v), .075, .004, up=(0, -1, 0), bevel=0, cut=9., end="none", hide="b", tint="#4d4a44")


def _by_the_chimney(m):
    """The chimney, the wood for it on the side of the street, and on the sunny side of its stones the only wet corner of his garden, where the gutter of the roof runs out."""
    stack(m), woodpile(m, 2.5 * -BAY, 5.0, 7.3)
    planted(m, -9.71, -1.5, -END, 1.06, ("croton 1 glossy 2 schefflera 1", "banana banana areca leafy", "fern arrow"), 1.15, "rf", CHALK, standing=1.1)


# the ground ---------------------------------------------------------------------------------------------------------------

def _floor(m):
    """Squares of concrete with grass between them."""
    sloped(m, 3., long=1.7, drop=.52, stuff="stone", tint="#55534f", side_tint=CHALK), chevrons(m, EDGE, .52, 1.7)
    floor(m, "stone", [(RIM - HALF, -5.), (HALF - RIM, -5.), (HALF - RIM, EDGE - RIM), (RIM - HALF, EDGE - RIM)], FLOOR, cut=3., tint="#cfc6b4")
    grass = dict(joint="#6f8046", bare=True, wide=.07)
    jointed(m, 1.8, 7.7, 9.7, 11.7, FLOOR, [(2.1, 9.7, 9.5, 11.6)], (1.1, 1.), "#cfc6b4", **grass), jointed(m, -9.7, 7.7, -1.8, 11.7, FLOOR, [(-9.5, 9.7, -2.1, 11.6)], (1.1, 1.), "#cfc6b4", **grass)
    jointed(m, -9.7, -11.7, 9.7, -1.7, FLOOR, [(-6.4, -10.95, 6.4, -5.5), (-1.9, -7.9, 1.9, -4.1)], (1.1, 1.1), "#cfc6b4", **grass)
    spots = np.column_stack([np.round(m.dice.uniform(-8, 8, 46)) * 1.14, m.dice.uniform(-11.6, -2., 46)])
    for x, y in spots[(np.abs(spots[:, 1] + 8.2) > 2.8) | (np.abs(spots[:, 0]) > 6.5)][:22]:
        turf(m, "grass", x - .04, y - .2, x + .04, y + .2, 3, .13, FLOOR)


def _runway(m):
    """Runway two seven, which ends at his front door: the threshold, the number, the line down the middle and the lights along its edge."""
    laid_flat(m, "stone", np.array([(-1.5, 7.8, 1.5, EDGE - RIM)]), FLOOR + .004, tint="#55534f")
    paint = [(-1.28 + .36 * k, 10.75, -1.06 + .36 * k, 11.5) for k in range(3)] + [(1.06 - .36 * k, 10.75, 1.28 - .36 * k, 11.5) for k in range(3)] + [(-.05, 8.15, .05, 8.55), (-.05, 8.85, .05, 9.25)]
    laid_flat(m, "stone", clear_of(np.array(paint), ()), FLOOR + .008, tint=CHALK, vary=.04)
    with m.at(0, 10.05, FLOOR, turn=180, tip=-90):
        words(m, "27", 0, 0, .78, "plain", CHALK, -.009)
    for y in (8.3, 9.9, 11.4):
        for s in (-1, 1):
            lathe(m, "steel", [(.09, 0), (.09, .05), (.06, .07)], 1.66 * s, y, FLOOR, 8, limit=50, tint=MUSTARD)
            lathe(m, "lamp" if y != 9.9 else "gloss", [(.055, .07), (.05, .13), (0, .16)], 1.66 * s, y, FLOOR, 8, limit=80, tint="#5f8fe8")


def _garden(m):
    """A dry garden on broken brick, as in the magazine: agaves, yuccas, a few good stones, nothing to water."""
    letterbox(m, -1.95, 11.35, 205)
    for s, kinds in ((1, (("yucca", 8.6, 10.9, 1.3), ("agave", 7.3, 10.3, 1.1), ("snake", 6.4, 11.1, 1.), ("traveller", 5., 10.8, .72), ("aloe", 5.9, 10.3, 1.), ("agave", 3.9, 10.9, .9), ("snake", 3.1, 10.3, .9), ("aloe", 2.7, 11.1, .9), ("aloe", 7.9, 11.2, .8))),
                     (-1, (("yucca", 3.2, 10.8, 1.1), ("agave", 4.3, 10.4, 1.), ("aloe", 5.1, 11., 1.), ("snake", 5.8, 10.4, 1.), ("bismarck", 8.2, 10.7, .8), ("agave", 6.7, 11., .8), ("aloe", 2.6, 10.3, .8)))):
        bed(m, min(2.1 * s, 9.5 * s), 9.7, max(2.1 * s, 9.5 * s), 11.6, .18, "block", CHALK, .14)
        floor(m, "stucco", [(min(2.2 * s, 9.4 * s), 9.8), (max(2.2 * s, 9.4 * s), 9.8), (max(2.2 * s, 9.4 * s), 11.5), (min(2.2 * s, 9.4 * s), 11.5)], FLOOR + .15, cut=1., tint="#b9683f")
        grow(m, *[(kind, x * s, y, size) for kind, x, y, size in kinds], z=FLOOR + .14, full=(1, 2, 5))
        for x, y, r in ((7.9, 10.2, .34), (4.5, 10.4, .42), (3.4, 11.2, .24), (6.9, 11.3, .2)):
            boulder(m, x * s + .2, y, r, FLOOR + .05, .85, "#a79b8a", .07)
        for x, y, r in ((6.1, 10.9, .2), (3.6, 10.15, .16), (8.9, 10.2, .18)):
            barrel(m, x * s, y, FLOOR + .15, r)
    trees(m, ("cabbage", 9.05, 11.25, 5.7, 20), ("cabbage", 8.3, 10.3, 3.9, 200), ("cabbage", -9.1, 11.2, 4.6, 100), z=FLOOR + .1)


# the side by the sea ----------------------------------------------------------------------------------------------------

def boomerang(steps=13):
    """The pool's outline: a boomerang whose hollow holds the round seat."""
    t = np.linspace(-1, 1, steps)
    line, r = np.stack([4.75 * t, -9.45 + 2.15 * t ** 2], -1), .98 + .36 * t ** 2
    way = np.stack([np.full(steps, 4.75), 4.3 * t], -1)
    way /= np.linalg.norm(way, axis=1)[:, None]
    left = np.stack([-way[:, 1], way[:, 0]], -1)
    turn = np.linspace(0, math.pi, 9)[1:-1, None]
    cap = lambda k, s: line[k] + r[k] * (-left[k] * s * np.cos(turn) + way[k] * s * np.sin(turn))
    return np.vstack([line - left * r[:, None], cap(-1, 1), (line + left * r[:, None])[::-1], cap(0, -1)])


def _pool(m):
    """A pool like a boomerang, which was the fashion, and a rail with coloured sheets in it."""
    pool_in(m, boomerang(), RIM - HALF, SEA + RIM, HALF - RIM, -5., "stone", "#cfc6b4", tint=CHALK, band=LAGOON)
    pool_lamps(m, [(-4.4, -6.15, 200), (4.4, -6.15, 160)]), rose(m, 0, -9.45, .86, (CHALK, TANGERINE), 12, .2, hoop=False)
    furniture.pool_ladder(m, -6.3, -7.3, FLOOR, -90)
    panel_rail(m, [(9.86, -4.9), (9.86, -11.86), (-9.86, -11.86), (-9.86, -2.)], FLOOR, 1.02)
    for x, y, t in ((7.1, -7.1, 100), (7.1, -8.4, 92)):
        sunbed(m, x + .7, y, t, MUSTARD if y > -8 else CREAM, CHALK, TANGERINE if y > -8 else None, pillow=TANGERINE)
    planted(m, -9.72, -11.72, -7.2, -10.85, ("button 1 glossy 1 seagrape 1", "agave yucca", "straw grass"), .8, "", CHALK)
    trees(m, ("cabbage", -9., -10.95, 6.6, 60), ("cabbage", -8.1, -11.2, 4.7, 200), ("cabbage", 9.1, -9.9, 4.2, 0))
    windsock(m, 9.3, -11.3), ring(m, -3.1, -8.2, FLOOR - .03, .4, .1, TANGERINE, CHALK, tip=6)
    furniture.umbrella(m, 5.9, -11.05, FLOOR, 1.35, 2.5, "round", (MUSTARD, CHALK), plain=True), kettle(m, -5.3, -11.1)
    for x, kinds in ((-6.4, ("snake",) * 4), (-1.75, ("fan", "fan")), (2.75, ("snake",) * 4)):
        trough(m, x, REAR - .55, kinds, .85, 1.7, .42, .46, CHALK, full=False)
    drum(m, -7.75, -2.75, .25, .45, CHALK, z=FLOOR), round_chair(m, -8.35, -3.1, 130, MUSTARD), round_chair(m, -7.1, -2.75, 245, TANGERINE)
    table(m, 4.83, -3.2, 2.1, .95, .74, "gloss", CHALK), drum(m, 4.83, -3.2, .12, .3, TANGERINE, z=FLOOR + .74, glasses=0)
    for x, y, t in ((4.28, -4.05, 0), (5.4, -4.05, 8), (4.25, -2.35, 180), (5.4, -2.4, 172)):
        chair(m, x, y, t, CHALK, TANGERINE if y < -4 else MUSTARD)


def _pit(m, x=0., y=-5.95):
    """A round seat in the hollow of the pool, cushions all round and a fire in the middle: the best conversations on the island, between 1962 and now."""
    with m.at(x, y, FLOOR):
        lathe(m, "block", [(1.78, 0), (1.78, .74), (1.6, .74), (1.6, .36), (.98, .36), (1.02, 0)], seg=26, limit=30, first=122, sweep=296, tint=CHALK)
        for a in (122, 58):
            a = math.radians(a)
            e, n = np.array([math.cos(a), math.sin(a), 0]), np.array([0, 0, 1.])
            q = [[e * r + n * z for r, z in c] for c in ([(1.02, 0), (1.78, 0), (1.78, .36), (.98, .36)], [(1.6, .36), (1.78, .36), (1.78, .74), (1.6, .74)])]
            m.quads("block", q if math.cos(a) < 0 else [c[::-1] for c in q], tint=CHALK)
        for k in range(7):
            _round_cushion(m, math.radians(124 + 41.9 * k), math.radians(124 + 41.9 * k + 40.6), (TANGERINE, CREAM, MUSTARD)[k % 3])
        fire_bowl(m, 0, 0, 0, .46, "#6a655c")


def _round_cushion(m, a, b, tint):
    """A seat and a back cushion cut to the curve of a round bench."""
    t = np.linspace(a, b, 5)
    line = [(1., .37), (.98, .44), (1.02, .5), (1.46, .5), (1.52, .88), (1.6, .9), (1.61, .74)]
    net = np.array([[(r * math.cos(u), r * math.sin(u), z) for u in t] for r, z in line])
    rags(m, np.stack([net[:-1, :-1], net[1:, :-1], net[1:, 1:], net[:-1, 1:]], 2).reshape(-1, 4, 3), tint)
    for k in (0, -1):
        p = net[:, k]
        rags(m, [[p[0], p[1], p[2], p[3]], [p[3], p[4], p[5], p[6]]], tint)


def _wing(m):
    """The bar is a wing of the last machine he flew, and its fin holds up the shower."""
    with m.at(-7.9, -8.7, FLOOR, turn=90):
        for x in (-1.05, 1.05):
            lathe(m, "steel", [(.29, 0), (.29, .28), (.3, .3), (.29, .32), (.29, .6), (.3, .62), (.29, .64), (.29, .92)], x, 0, 0, 14, limit=30, tint=TANGERINE)
        foil = [(-.52, .93), (-.3, .9), (.1, .9), (.5, .955), (.1, 1.03), (-.25, 1.05), (-.47, 1.01)]
        sweep(m, "steel", foil, [(1.95, 0, 0), (-1.9, 0, 0)], up=(0, 0, 1), caps="all", cut=2., limit=40, tint="#c3c6c4")
        top = [(-.462, 1.016), (-.25, 1.054), (.1, 1.034), (.492, .961)]
        for x, wide in ((-1.55, .34), (-1.15, .08)):
            m.quads("steel", [[(x, a, u), (x + wide, a, u), (x + wide, b, v), (x, b, v)] for (a, u), (b, v) in zip(top, top[1:])], tint=TANGERINE)
        for x, paint in ((-1.2, TANGERINE), (-.1, CHALK), (1., MUSTARD)):
            stool(m, x, -.95, paint, .74, CHALK)
        table(m, 1.2, .75, 1.1, .5, .8, "gloss", CHALK, z=0)
        for k in range(6):
            lathe(m, "gloss", [(.038, 0), (.038, .17), (.013, .23), (.013, .29), (0, .29)], .85 + .14 * k, .75, .8, 6, limit=60, tint=m.pick(("bottle", "#c8862e", "#7a1f1a", "#dfeee6", "gold", "#2f6f8b")))
    with m.at(-9.55, -5.5, FLOOR, turn=90):
        plate(m, "steel", [(-.95, 0), (.75, 0), (.72, .9), (.5, 2.5), (-.12, 2.5), (-.5, 1.1)], .1, tint="#c3c6c4")
        m.quads("steel", [[(-.38, -.006, 1.5), (.63, -.006, 1.5), (.6, -.006, 1.75), (-.3, -.006, 1.75)], [(-.25, -.006, 1.9), (.58, -.006, 1.9), (.565, -.006, 2.), (-.22, -.006, 2.)]], tint=TANGERINE)
        words(m, "XB 27", .05, .95, .26, "stencil", INK, -.008)
        tube(m, "steel", [(.2, -.04, .7), (.2, -.04, 2.3), (.2, -.12, 2.36), (.2, -.5, 2.36)], .016, 6, tint=INK), lathe(m, "steel", [(0, 2.3), (.12, 2.3), (.12, 2.315), (.03, 2.34)], .2, -.5, 0, 12, tint=INK)
        box(m, "dock", (-.35, -1., 0), (.75, -.06, .04), bevel=.006, hide="b", tint=WALNUT)


def _works(m):
    """Behind pierced blocks: the machines, the bins, the gas, the meter and the door to the kitchen. Wide enough for two legs of the roof to come down inside it."""
    for a, b, long, high in (((6.1, -4.35), (8.66, -4.35), 2.56, 2.23), ((6.15, REAR - .02), (6.15, -4.25), 2.63, 2.225)):
        with m.along(a, b):
            stars(m, 0, FLOOR + .1, long, 2.15, .45, .1, tint=CHALK, back=True)
            blocks(m, "stucco", [(-.04, -.03, FLOOR), (-.04, -.03, 2.15)], [(long + (.04 if high == 2.23 else -.035), .13, FLOOR + .1), (long + (.04 if high == 2.23 else -.035), .13, high)], "klrftb", CREAM)
    cooler(m, 7.95, -3.7, 0), cooler(m, 6.66, -3.42, 0, size=.6), bins(m, 7.14, -2.05, -90, ("#3f6a4a", "charcoal"), lid="charcoal"), gas(m, 6.48, -2.5, 1, MUSTARD)
    with m.along((BAY * 1.5, REAR), (END, REAR)):
        meters(m, 1.85, top=3.4), yard_door(m, 2.5)
