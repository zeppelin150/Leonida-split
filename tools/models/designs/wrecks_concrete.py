"""The Sapphire Hope: built of concrete when steel was short, sold for a dollar, anchored off the islands in 1926 as a warehouse for rum and a bar for whoever could row, and
put aground by the storm that same year. The sea has been at her since. Now people swim out, climb her and jump.

Her zero is the level of the sea; she lies on sand five metres under it. y runs from her stern at -43 to her bow.
"""
import numpy as np

from parts import birds, cloth, docks, fittings, gardens, marine, marine_more, rooms, wear, yard_more
from parts.beach import inflatable
from shop.colour import tint as light
from shop.finish import noise
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod, tube

from . import reef_lights_birds as shags
from .wrecks_concrete_wear import aged
from .wrecks_loot import drum
from .wrecks_growth import reef, shaggy
from .wrecks_skin import Look, bars, drowned, skin, soft, stump
from .wrecks_subs import drift

BED, DECK, THICK = -5., 4.35, .24
RIBS = [-43 + k * 3.909 for k in range(1, 22)]
GAPS = {1: (2, 7, 12, 17), -1: (3, 8, 13, 18)}          # bays whose wall is gone, by side: ways in for swimmers
HOUSE = (-36.1, -24.1)


def half(y):
    """Half her width at y."""
    t = np.asarray(y, float) / 43
    return 7.5 * (1 - np.clip(t - .45, 0, None) ** 2 * 2.6 - np.clip(-t - .8, 0, None) * 1.2)


def plan(step=1.25):
    """Her outline from the middle of her stern round by starboard: points (x, y)."""
    y = np.arange(-42.2, 42.01, step)
    right = np.column_stack([half(y), y])
    a = np.radians(np.linspace(0, 90, 6))
    bow = np.column_stack([half(42.) * np.cos(a), 42 + 1. * np.sin(a)])[1:]
    stern = np.array([(0, -43.1), (1.9, -43.1), (3.8, -43.05), (5.2, -42.9)])
    one = np.concatenate([stern, right, bow])
    return np.concatenate([one, (one * (-1, 1))[-2:0:-1], one[:1]])


PLAN = plan()
FAR = np.append(0, np.cumsum(np.linalg.norm(np.diff(PLAN, axis=0), axis=1)))


def crest(p):
    """How high her wall still stands at some points, above the sea."""
    side = np.where(p[:, 0] > 0, 1, -1)
    bay = (p[:, 1] + 43) / 3.909
    tall = 14 * (.64 + .19 * np.sin(np.round(bay) * 2.3 + side)) - 5 + 1.6 * (noise(p * (1, 1, 0), .9, 3) - .5) + .7 * (noise(p * (1, 1, 0), .3, 4) - .5)
    bow = soft(p[:, 1], 32, 37)
    house = soft(p[:, 1], HOUSE[0] - 2, HOUSE[0]) * (1 - soft(p[:, 1], HOUSE[1], HOUSE[1] + 2))
    return np.maximum.reduce([tall, bow * (5.6 + .8 * noise(p, .8, 5)), house * 5.2])


def gone(p):
    """Metres from a hole in her side."""
    side = np.where(p[:, 0] > 0, 1, -1)
    left = crest(p) - p[:, 2]
    rag = 1.1 * (noise(p, 1.1, 6) - .5) + .5 * (noise(p, .35, 7) - .5)
    for s, bays in GAPS.items():
        for k in bays:
            way = np.abs(p[:, 1] - (RIBS[0] + (k - .5) * 3.909)) - 1.65 + .25 * np.clip(-p[:, 2] - 2.5, 0, 9)
            left = np.where(side == s, np.minimum(left, way + rag), left)
    worn = (noise(p, 1.7, 8) * .7 + noise(p, .5, 9) * .3) * 2.2 - 1.
    for s, y, _ in NAMES:          # the letters that are left have a wall to stand on
        near = (side == s) & (np.abs(p[:, 1] - y) < 3.6) & (np.abs(p[:, 2] - 3.) < 1.2)
        left, worn = np.where(near, np.maximum(left, .6), left), np.where(near, np.maximum(worn, .6), worn)
    hawse = np.hypot(np.abs(p[:, 1]) - 39.4, p[:, 2] - 2.7) - .36
    left = np.where(p[:, 1] > 30, np.minimum(left, hawse), left)
    return np.minimum(left, 1.6 - np.clip(worn, .2, 9) * 1.15 + .3)


NAMES = ((1, 33.2, "SAPPHIRE"), (-1, 33.2, "HOPE"))
WRITTEN = ((1, 29, 37.4, 2, 4), (-1, 30, 36.4, 2, 4), (-1, -36, -24.4, 1.7, 3.6), (1, -33.4, -27, 2.3, 3.8), (1, 18.7, 22.9, 1.4, 2.7))          # side, from, to, bottom, top of what is painted on her


def weather(p):
    """Old concrete: pale above, streaked with rust and damp, darker where the tide comes and goes, green below."""
    q = p * (1, 1, .12)
    rgb = light("#e2e8e8") * (.72 + .5 * noise(p, 2.6, 21))[:, None]
    streak = soft(noise(q, .42, 22), .6, .8)[:, None]
    rgb = rgb + (light("#8c5a3c") - rgb) * streak * .38
    rgb = rgb + (light("#4f4d44") - rgb) * (soft(noise(q, .3, 23), .55, .8) * .5)[:, None]
    tide = (soft(p[:, 2], -.5, 0) * (1 - soft(p[:, 2] + .5 * noise(p, .5, 24), .95, 1.6)))[:, None]
    rgb = rgb + (light("#5a5646") - rgb) * tide * .6
    return rgb + (light("#6e7350") - rgb) * (1 - soft(p[:, 2], -.9, -.1))[:, None] * .7


WALL = Look("form", weather, bare="cement", bare_tint=lambda p: weather(p) * (.9, .82, .72), worn=.3, rust="#a08a70", bleed=.45, crust=.56, lump=.12, thick=THICK, curl=.05, width=.25, scrap=1.2, patch=2.6, seed=1., tide=-.5, inner="cement",
            inner_tint="#b3a894")
SLAB = Look("cement", "#b3aa98", rust="#9c8c76", bare="concrete", bare_tint="#8f8674", worn=.4, crust=.4, lump=.05, thick=THICK, curl=.04, width=.25, scrap=1.2, patch=1.6, seed=2., tide=-.5, inner="form", inner_tint="#a89e8c")


def hope(m):
    with docks.weedy(m):          # weed, barnacles and slime between the tides
        faces = [hull(m)]
        ribs(m)
        faces += decks(m)
    faces += house(m)
    with drowned(m, .55, .05, seed=5, large=.5) as s:
        cellar(s)
    heap(m)
    with m.at(0, 0, BED):
        sand(m)
    names(m)
    aged(m, side, lambda s, p: gone(side(s, p)[0]), WRITTEN, lambda s, y: crest(side(s, np.column_stack([y, 0 * y]))[0]))
    visitors(m), flock(m)
    below = lambda p: p[:, 2] < -1.1
    reef(m, faces, 90, below, .9, .75)
    shaggy(m, faces, 220, .7, lambda p: p[:, 2] < -.2)
    shaggy(m, faces, 90, .5, lambda p: np.abs(p[:, 2]) < .5, "gutweed")


def hull(m):
    z = np.array([BED - .1, -3.9, -2.6, -1.5, -.4, .2, .8, 1.5, 2.6, 4., 4.03, 4.36, 4.4, 5.4, 6.4, 7.3])
    left = soft(noise(np.column_stack([PLAN, 0 * FAR]), 2.4, 15), .3, .46)          # a strake runs round her at deck height; here and there it has broken off
    out = (1 - .07 * np.clip((-z - 1) / 4, 0, 1) ** 2)[:, None] + .018 * np.isin(np.arange(16), (10, 11))[:, None] * left
    net = np.stack([PLAN[None, :, 0] * out, np.broadcast_to(PLAN[None, :, 1], (16, len(PLAN))), np.broadcast_to(z[:, None], (16, len(PLAN)))], -1)
    bars(m, net, gone, .62, reach=1.3)
    return skin(m, net, WALL, gone)


def _frame_top(m, k, y):
    """How high a frame still stands: every fourth carries a beam, some of the rest broke off low."""
    if m.chance(.3) and k % 4 != 1 and not HOUSE[0] - 1 < y < HOUSE[1] + 1:
        return m.rnd(-1.2, 2.6)
    return 4.1 if k % 4 == 1 else m.rnd(3.4, 4.9)


def ribs(m):
    """Her frames, standing where the walls have gone, and the beams across her."""
    for k, y in enumerate(RIBS, 1):
        x = float(half(y)) - THICK - .3
        for s in (-1, 1):
            top = _frame_top(m, k, y)
            stump(m, (s * (x + .02), y, BED), (s * (x + .02), y, top), .6, .46, iron=.9 if top != 4.1 else 0, tint=m.pick(("#a79e8d", "#b5ab98", "#988f7f")))
            beam(m, "cement", (s * (x - .1), y, BED + 1.1), (s * (x - 1.5), y, BED + .1), .4, .5, tint="#8d8a72", bevel=0)
        if k % 4 == 1 or y < HOUSE[1] + 1:
            reach, low, iron, rough = (2.4, 3.5, 1.2, .25) if k == 17 else (.02, 3.88, 0, 0)          # one of them broke in the middle
            for s in (-1, 1):
                stump(m, (s * (x + .1), y, 3.88), (s * reach, y, low), .46, .74, iron=iron, tint="#ada391", rough=rough)


def slab(m, net, holes, gap=.6):
    bars(m, net, holes, gap, reach=1., inside=.12)
    return skin(m, net, SLAB, holes, refine=1)


def level(y0, y1, z, step=1.1):
    """A net over her whole width between two frames."""
    ys, x = np.linspace(y0, y1, max(3, int((y1 - y0) / step) + 1)), np.linspace(-1, 1, 13)
    return np.stack([(half(ys) - THICK)[:, None] * x, np.broadcast_to(ys[:, None], (len(ys), 13)), np.full((len(ys), 13), float(z))], -1)


def decks(m):
    """What is left of her deck: the bow, a strip by the house, one bay in the middle, and the piece that fell in and makes a way up out of the water."""
    def eaten(a, b, seed):
        return lambda p: np.minimum(np.minimum(p[:, 1] - a, b - p[:, 1]) + 1.5 * (noise(p, 1.3, seed) - .5), 1.25 - 1.9 * np.clip(noise(p, 1.8, seed + 1) - .25, 0, 1))
    out = [slab(m, level(a - .6, b + .6, DECK), eaten(a, b, seed)) for a, b, seed in ((26.8, 41.6, 31), (7.5, 19.9, 34), (HOUSE[0] - 5.8, -18.6, 37))]
    u, v = np.meshgrid(np.linspace(-3.2, 3.1, 9), np.linspace(0, 1, 14))
    ramp = np.stack([u + .5 * v, 8. - 13.8 * v, DECK - .05 - 7.5 * v + .1 * np.sin(v * 9) + .05 * u], -1)
    edge = lambda p: 2.9 - np.abs(p[:, 0] - .3) + 1.2 * (noise(p, 1., 41) - .5)
    return out + [slab(m, ramp, edge)]


def house(m):
    """The bar: one storey over her stern, its windows empty, one corner of the roof hanging by its iron."""
    (y0, y1), x, out = HOUSE, 5.7, []
    for a, b, gaps in (((x, y0), (x, y1), ((2.2, 1.25, .7, 1.15), (5.2, 1.25, .7, 1.15), (8.2, 1.25, .7, 1.15), (10.6, .1, .6, 2.25))), ((x, y1), (-x, y1), ((2.7, 1.15, .75, 1.5), (5.7, .1, .7, 2.5), (8.7, 1.15, .75, 1.5))),
                       ((-x, y1), (-x, y0), ((1.4, .1, .6, 2.25), (5, 1.1, 1.9, 1.2), (10, 1.25, .7, 1.15))), ((-x, y0), (x, y0), ((3, 1.25, .7, 1.15), (8, 1.25, .7, 1.15)))):
        out.append(wall(m, np.array(a, float), np.array(b, float), gaps))
    u, v = np.meshgrid(np.linspace(-x - .5, x + .5, 12), np.linspace(y0 - .5, y1 + .9, 13))
    sag = soft(u, 2, 6.2) * soft(-v, 29.5, 36.6)
    top = np.stack([u, v, 7.75 - 1.5 * sag], -1)
    eaten = lambda p: np.minimum(1.3 - 2.1 * np.clip(noise(p, 1.9, 51) - .3, 0, 1), np.minimum(x + .45 - np.abs(p[:, 0]), np.minimum(p[:, 1] - y0 + .45, y1 + .85 - p[:, 1])) + .5 * (noise(p, .6, 52) - .5) + .12)
    out.append(slab(m, top, eaten))
    box(m, "varnish", (-4.9, -31.4, DECK), (-4.2, -26.4, DECK + 1.05), tint="#8f7a60", bevel=.02)          # the counter still stands at its hatch
    beam(m, "varnish", (-4.5, -31.6, DECK + 1.08), (-4.5, -26.2, DECK + 1.08), .95, .07, tint="#a58a68")
    for k in range(7):
        rooms.bottle(m, -4.6 + m.rnd(-.25, .25), -31 + k * .7, DECK + 1.115)
    return out


def wall(m, a, b, gaps):
    long = np.linalg.norm(b - a)
    way, u, v = (b - a) / long, np.linspace(.012, long - .012, int(long / .8) + 1), np.linspace(DECK - .1, 7.7, 6)
    net = np.stack([np.broadcast_to(a[0] + way[0] * u, (6, len(u))), np.broadcast_to(a[1] + way[1] * u, (6, len(u))), np.broadcast_to(v[:, None], (6, len(u)))], -1)

    def holes(p):
        along = (p[:, :2] - a) @ way
        left = 1.5 - 1.9 * np.clip(noise(p, 1.5, 61) - .25, 0, 1)
        for x, sill, wide, high in gaps:
            left = np.minimum(left, np.maximum(np.abs(along - x) - wide, np.abs(p[:, 2] - DECK - sill - high / 2) - high / 2) + .12 * noise(p, .25, 62) - .05)
        return left
    bars(m, net, holes, .6, reach=.5, share=.4)
    return skin(m, net, WALL, holes)


# paint --------------------------------------------------------------------------------------------------------------------------------

def on_side(y0, s, size=1.):
    """Where flat writing goes on her curved side, its middle at y0."""
    k = np.interp(y0, PLAN[4:72, 1], FAR[4:72])

    def over(q):
        far = k + q[:, 0] * s
        x, y = (np.interp(far, FAR, PLAN[:, j]) for j in (0, 1))
        ahead = np.stack([np.interp(far + .2, FAR, PLAN[:, j]) - np.interp(far - .2, FAR, PLAN[:, j]) for j in (0, 1)], -1)
        n = np.column_stack([ahead[:, 1], -ahead[:, 0], np.zeros(len(far))]) * (s, 1, 1)
        n /= np.linalg.norm(n, axis=1)[:, None]
        return np.column_stack([x * s, y, q[:, 1]]) + n * .03, n
    return over


def side(s, p, off=0.):
    """Places on her side, given as y and height: points off it by so much, and which way it looks there."""
    y, line = np.asarray(p, float)[:, 0], PLAN[4:72]
    x, slope = np.interp(y, line[:, 1], line[:, 0]), (np.interp(y + .2, line[:, 1], line[:, 0]) - np.interp(y - .2, line[:, 1], line[:, 0])) / .4
    n = np.column_stack([np.ones(len(y)), -slope, 0 * y]) / np.sqrt(1 + slope ** 2)[:, None] * (s, 1, 1)
    return np.column_stack([x * s, y, np.asarray(p, float)[:, 1]]) + n * off, n


def names(m):
    """Her name on both bows, what the bar had painted on her side, and what visitors add."""
    cuts = [[(v, -9), (v, 9)] for v in np.arange(-12, 12.1, .6)]
    def sound(y, s, much):
        """Paint only where there is a wall under it."""
        place = on_side(y, s)
        return lambda q: np.clip(much(q), 0, 1) * (gone(place(q)[0]) > .12)
    left = lambda q: .8 + .16 * noise(np.column_stack([q, q[:, 0]]), .9, 71)
    for s, y, words in NAMES:
        flat(m, "wallpaint", [("#2f4a5c", moved(lay(words, "block", 1.15, fine=.02), 0, 3.))], cuts=cuts, over=on_side(y, s), fade=sound(y, s, left))
    for s, y, z, words, font, high, ink in ((-1, -30.2, 2.9, "LAST BAR BEFORE THE MAINLAND", "slab", .62, "#8a3326"), (-1, -30.2, 1.9, "ROW UP. DRINK UP. ROW BACK.", "script", .62, "#39464a"), (1, -30.2, 2.5, "KIKI + BO", "script", 1.25, "#d85a8a"),
                                              (1, 20.8, 1.6, "JUMP!", "heavy", .95, "#e8d23a")):
        flat(m, "wallpaint", [(ink, moved(lay(words, font, high, fine=.03), 0, z))], cuts=cuts, over=on_side(y, s), fade=sound(y, s, left))
    with m.at(0, HOUSE[1] + .03, 0, turn=180):
        flat(m, "wallpaint", [("#8a3326", moved(lay("RUM", "heavy", .5), 0, 7.2))], fade=.88)


# what is in her ------------------------------------------------------------------------------------------------------------------------

def cellar(m):
    """The cargo: barrels, crates of bottles, and blocks of her own."""
    for x, y, turn, tip in ((-3.6, -14, 20, 90), (-2.7, -13.1, 60, 90), (-4.1, -12.4, 0, 0), (2.6, -16.2, 100, 90), (3.5, -15.3, 130, 90), (-1.9, 13.6, 40, 90), (-2.7, 14.6, 10, 0), (3.1, 24.2, 75, 90), (.9, -20.6, 15, 90)):
        cask(m, x, y, BED + (.42 if tip else .1), turn, tip)
    from parts import household
    for k, (x, y, turn) in enumerate(((-4.4, -17.6, 12), (-3.6, -17.9, -8), (-4.1, -17.7, 30), (3.4, 12.2, 40), (2.2, -11, 70), (4.3, 25.6, 15))):
        household.crate(m, x, y, BED + .12 + (.34 if k == 2 else 0), turn, lid=k % 3 != 0)
    for _ in range(26):
        x, y = m.pick(((-3.8, -16.6), (2.4, -12.4), (3.2, 13.4)))
        with m.at(x + m.rnd(-1.2, 1.2), y + m.rnd(-1.2, 1.2), BED + .17, turn=m.rnd(0, 360), tip=90):
            rooms.bottle(m, 0, 0, 0, tint=m.pick(("#3f6a4a", "#6a4a24", "#8fb0a0")))


def cask(m, x, y, z, turn, tip):
    """A rum barrel, hooped."""
    from shop.solids import lathe
    with m.at(x, y, z, turn=turn, tip=tip):
        lathe(m, "varnish", [(0, 0), (.3, 0), (.3, .02), (.39, .3), (.4, .48), (.39, .66), (.3, .94), (.3, .96), (0, .96)], seg=14, tint="#8a745a")
        for h, r in ((.08, .33), (.3, .398), (.66, .398), (.88, .33)):
            lathe(m, "rust", [(r - .01, h - .035), (r + .008, h - .035), (r + .008, h + .035), (r - .01, h + .035)], seg=14)


def heap(m):
    """Blocks fallen from every gap."""
    for s, k in [(s, k) for s, bays in GAPS.items() for k in bays]:
        y = RIBS[0] + (k - .5) * 3.909
        x = s * float(half(y))
        for _ in range(3):
            block(m, x + s * m.rnd(-.6, 2.), y + m.rnd(-1.9, 1.9), m.rnd(.4, 1.))


def sand(m):
    """Washed in and out of her."""
    for s, k in [(s, k) for s, bays in GAPS.items() for k in bays]:
        y = RIBS[0] + (k - .5) * 3.909
        drift(m, s * (float(half(y)) + .8), y, 2.4, .5, "#cbbd98")
    for y in (-38, -12, 2, 16, 31):
        drift(m, m.rnd(-1, 1), y, 3.6, .45, "#cbbd98")
    for y in np.arange(-40, 40, 7.):
        for s in (-1, 1):
            drift(m, s * (float(half(y)) + .5), y + m.rnd(-2, 2), 2.6, .55, "#cbbd98")


def block(m, x, y, size):
    """A lump of wall with its iron, lying as it fell."""
    with m.at(x, y, BED + size * .18, turn=m.rnd(0, 360), tip=m.rnd(-25, 25), lean=m.rnd(-25, 25)):
        u, v = np.meshgrid(np.linspace(-size, size, 7), np.linspace(-size, size, 7))
        net = np.stack([u, v, .03 * np.sin(u * 4)], -1)
        seed = m.rnd(0, 50)
        edge = lambda p: size * .8 - np.abs(p[:, :2]).max(1) + size * .8 * (noise(p, size * .8, seed) - .5)
        bars(m, net, edge, .4, reach=.5)
        skin(m, net, Look("cement", "#8f8a72", crust=.62, worn=.2, lump=.08, thick=.24, curl=0, width=.1, scrap=.02, seed=seed, inner="cement", inner_tint="#8f8a72"), edge, refine=0)


# who comes ----------------------------------------------------------------------------------------------------------------------------

def visitors(m):
    """A ladder somebody lashed together, a rope to swing from, things left on deck."""
    x = float(half(10.5)) + .12
    for s, y in ((1, 10.2), (-1, 30.4)):
        x = s * (float(half(y)) + .22)
        marine.ladder(m, (x + s * .3, y, -1.4), (x - s * .1, y, DECK + .95), .46, .3, .032, "bare", "#b39a78", (0, 1, 0))
        for z in (.4, 2.6, 4.5):
            for d in (-.23, .23):
                fittings.loop(m, "rope", [(x + s * .1 + .06 * np.cos(a), y + d + .05 * np.sin(a), z + .01 * a) for a in np.linspace(0, 6.28, 7)[:-1]], .014, 4, tint="#4f7fb0")
    rod(m, "rust", (-5.2, 12.2, DECK), (-9.1, 12.6, 8.2), .07, 8)
    tube(m, "rope", [(-9., 12.6, 8.1), (-9.05, 12.6, 4.), (-9.02, 12.65, 1.25)], .022, 6, tint="#c8b890")
    with m.at(-9.02, 12.65, .98, tip=90, turn=20):
        yard_more.tyres(m, 1)
    line = fittings.hang((7.4, 1.5, 2.2), (6.9, 20, 1.2), 1.3, 18)
    tube(m, "rope", np.array(line), .02, 5, tint="#4f7fb0")
    for k, tint in ((4, "#e0572f"), (8, "#e8e4d8"), (12, "#e0572f")):
        with m.at(*line[k]):
            rod(m, "plastic", (0, -.16, 0), (0, .16, 0), .085, 10, tint=tint)
    cloth.dropped(m, 2.6, 33.4, DECK + .02, .8, 1.6, tint="coral", turn=24, crumpled=.1, stripes="ends", second="white", n=10)
    cloth.dropped(m, .9, 31.9, DECK + .02, .8, 1.6, tint="aqua", turn=-10, crumpled=.12, stripes="ends", second="white", n=10)
    with m.at(-.9, 34, DECK, turn=30):
        box(m, "plastic", (-.3, -.19, 0), (.3, .19, .34), bevel=.03, tint="#d8442f")
        box(m, "plastic", (-.32, -.21, .34), (.32, .21, .42), bevel=.02, tint="#ece8dc")
    for px, py in ((-.2, 33.3), (.1, 33.1), (-1.6, 33.4), (1.9, 31.4)):
        rooms.bottle(m, px, py, DECK + .01, .2, tint="#7a4a1e")
    inflatable(m, 8.3, 22.4, .02, 40, "flamingo")
    tube(m, "rope", [(8.1, 22.1, .3), (7.6, 21.3, .1), (6.9, 19.9, 1.3)], .012, 4, tint="white")
    for s in (-1, 1):
        x = s * float(half(39.4))
        marine_more.chain(m, [(x - s * .5, 39.4, 2.75), (x, 39.4, 2.5), (x + s * .28, 39.3, 2.), (x + s * .3, 39.2, .2), (x + s * .3, 39.1, -2.5), (x + s * .8, 38.5, BED + .1), (x + s * 2.4, 36, BED + .1)], .25)
    rod(m, "rust", (.3, 40.6, DECK - .2), (1.3, 41.2, 8.7), .11, 9, taper=.6)
    with m.at(1.25, 41.1, 8.1, turn=70):
        from parts.signs_more import flag
        flag(m, "flag_sol", .62, 0, 0, 0, pole=.01)


def flock(m):
    """Cormorants on the roof, pelicans at the bow, gulls where the walls are low, a hundred years of what they leave."""
    spots = ((-5.2, -24., 7.8, 200, False), (-3.9, -23.8, 7.8, 170, True), (-1.2, -23.9, 7.8, 185, False), (.6, -23.8, 7.8, 150, False), (2.2, -24.2, 7.8, 190, True), (-5.6, -30, 7.8, 90, False), (-5.7, -32, 7.8, 80, True))
    for x, y, z, turn, dry in spots:
        shags.cormorant(m, x, y, z, turn, dry)
    shags.fouled(m, [(x, y, .6) for x, y, *_ in spots], 7.78, n=16)
    for side, y in ((1, 37.3), (-1, 38.6), (1, 39.4)):
        birds.pelican(m, side * (float(half(y)) - .12), y, top(side, y), side * 70 + 180)
    for side, y in ((1, -3.), (1, 1.2), (-1, 5.), (-1, -16), (1, 24.5), (-1, 24.)):
        birds.gull(m, side * (float(half(y)) - .12), y, top(side, y), m.rnd(0, 360), m.pick(("laughing", "herring", "young")))
    limed(m)
    shags.fouled(m, [(1, 38, 1.5), (-2, 36, 1.5), (3, -21, 1.5), (-3, 12, 2.)], DECK + .01, n=18)
    for x, y in ((3.6, -21.2), (-4.2, 15.5), (2.9, 37.8), (-5.1, -23.4)):
        gardens.tuft(m, "straw", [(x + m.rnd(-.4, .4), y + m.rnd(-.4, .4), DECK) for _ in range(7)], .45)


def limed(m):
    """White runs down her sides, only where there is wall under them."""
    for side, s in ((1, 90), (-1, -90)):
        for y in (37.3, 39.4, -3, 1.2, 5, -16, 24.5, -26, -31):
            high, wide, long = min(top(side, y), 4.6) - .15, m.rnd(.12, .3), m.rnd(.8, 1.8)
            if high - long > 1. and gone(np.array([(side * float(half(y)), y + d, high - long * t) for t in (0, .3, .6, 1) for d in (-.2, .2)])).min() > .1:
                with m.at(side * (float(half(y)) + .004), y, 0, turn=s):
                    wear.runs(m, 0, high, wide, long, y=-.02, tint="#c4bfb0")


def top(side, y):
    """Where a bird's feet are on her wall: the lowest the edge gets under them."""
    p = np.column_stack([np.full(5, side * float(half(y))), y + np.linspace(-.15, .15, 5), np.zeros(5)])
    z = np.linspace(7.4, -1, 85)
    q = np.repeat(p, len(z), 0)
    q[:, 2] = np.tile(z, 5)
    whole = (gone(q) > 0).reshape(5, -1)
    return float(z[whole.argmax(1)].min()) + .01
