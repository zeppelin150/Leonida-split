"""What lies and grows in the yards of the clapboard houses. No two front yards are alike: a flower bed, a hedge, gravel, tyres, beans, a boat, or nothing."""
import math

import numpy as np

from parts import furniture, plants, plants_more, yard_more
from parts.fittings import bend
from shop.solids import beam, box, lathe, rod, tube

from .houses_life import dinghy, plant


def tyre(m, x, y, tint, what, size=.6, r=.34):
    """A painted tyre full of earth, and what grows in it."""
    yard_more.tyres(m, 1, x, y, -.02, r, .2, [tint])
    lathe(m, "soil", [(r * .64, .13), (0, .15)], x, y, 0, 8, limit=60)
    plant(m, what, x, y, size, z=.11)


def oil_drum(m, x, y, turn=0., r=.29, half=.44, high=.84):
    """A barbecue out of an oil drum cut in half, its lid up: 750 triangles. The shared one is open along its cut edges, and its chimney stands in the lid."""
    with m.at(x, y, 0, turn=turn):
        _half_drum(m, r, half, high, 0, 0, -90), _half_drum(m, r, half, high + .012, -r, 78, 90)
        furniture.timber(m, [((-half, c, high - .005), (half, c, high - .005), .03, .03) for c in (r, -r)], stuff="steel", tint="charcoal", bevel=0,
                         both=[((half - .1, c * .3, high - .1), (half - .1, -c * .3, 0), .03, .03) for c in (-1, 1)] + [((half - .1, -.2, .18), (half - .1, .2, .18), .03, .03)])
        for c in np.arange(-.4, .41, .05):
            rod(m, "chrome", (c, -r, high - .012), (c, r, high - .012), .0035, 3, end="none", tint="silver")
        m.grid("rubber", [[(j * (half - .02), i * .24, high - .13 + .03 * math.sin(i * 9 + j * 17) * math.cos(j * 23)) for j in np.linspace(-1, 1, 9)] for i in np.linspace(-1, 1, 5)])
        tube(m, "rust", bend([(half - .02, -.05, high - .11), (half + .1, -.05, high - .11), (half + .1, -.05, high + .68)], .05), .04, 8)
        for k in (.05, .15):
            beam(m, "dock", (-half, r + k, high - .03), (half, r + k, high - .03), .085, .02, up=(0, 0, 1), bevel=0)


def _half_drum(m, r, half, z, y, tip, first):
    """Half the drum with its two ribs, black inside and closed along the cut. first 90 is the lid, with a handle on its edge."""
    lid = first > 0
    ribs = [(r + d, c) for s in (-.15, .15) for c, d in ((s - .02, 0), (s, .014), (s + .02, 0))]
    with m.at(0, y, z, tip=tip):
        with m.at(0, r * lid, 0, lean=90):
            lathe(m, "rust", [(0, -half), (r, -half), *ribs, (r, half), (0, half)], seg=10, first=first, sweep=180)
            lathe(m, "rust", [(0, half - .008), (r - .008, half - .008), (r - .008, .008 - half), (0, .008 - half)], seg=10, first=first, sweep=180, tint="charcoal")
        low, top, end = r * (lid - 1), r * (lid + 1), half - .004
        for a, b, wide in (((-end, low), (-end, top), .014), ((end, low), (end, top), .014), *([((-end, low), (end, low), .036), ((-end, top), (end, top), .036)] if lid else [])):
            beam(m, "rust", (*a, .001), (*b, .001), wide, .012, up=(0, 0, 1), bevel=0, tint="charcoal")
        if lid:
            beam(m, "varnish", (-.14, top + .03, .02), (.14, top + .03, .02), .03, .03, bevel=0)


def little_tree(m, x, y, kind="hibiscus", high=2.6, wide=2., plain=False):
    """A shrub that was let grow into a tree."""
    plants_more.tree(m, kind, high, wide, x=x, y=y, turn=m.rnd(0, 360), plain=plain)


def travellers_palm(m, x, y, high=2., turn=-90.):
    """A young traveller's palm, whose leaves stand in one flat fan. turn is the way the fan looks: along a wall it has to stand square to it, or its leaves
    grow into the house. The heart of the trunk is closed here, which the shared one leaves open to the sky."""
    with m.at(x, y, 0, turn=turn + m.rnd(-5, 5)):
        plants.traveller(m, high, plain=True)
        lathe(m, "bare", [(.126, high * .24 - .02), (0, high * .24 + .04)], seg=6, tint="#8a7a60")


def old_palm(m, x, y, high=4.2, crown=1.35, lean=.4):
    """A coconut palm older than the house it leans over, its foot at x, y and its crown lean metres nearer the house: 900 triangles."""
    top = np.array([x - .22, y - lean, high])
    plants.stalk(m, "bark", [(x, y, -.1), (x - .03, y - .02, high * .1), (x - .12, y - lean * .1, high * .4), (x - .2, y - lean * .45, high * .75), top + (0, 0, .05)], .12, .6, 8, .95)
    for k in range(15):
        a, old = k * 2.4 + m.rnd(-.2, .2), k / 14                                                  # from the newest, upright, to those about to fall
        plants.frond(m, top, (math.cos(a), math.sin(a), 2.4 - 3. * old), crown * m.rnd(.85, 1.05), crown * .46, m.rnd(1., 1.5), m.rnd(.8, 1.), dry=k > 12)
    for a in (.5, 1.9, 3.1, 4.6):
        lathe(m, "smooth", [(0, -.12), (.08, -.04), (.075, .05), (0, .11)], top[0] + .14 * math.cos(a), top[1] + .14 * math.sin(a), high - .1, 6, limit=80, tint="#8b8a45")


def bougainvillea(m, canes, heaps, long=.36):
    """A bougainvillea that nobody has cut for years: wood as thick as an arm, bare below, and masses of it up where the sun is, some all flowers and some
    half leaves, with long shoots standing out. canes are the lines of its wood, the trunk first; heaps its masses, (x, y, z, radius). The shared one is a
    garland along a path, equally thick and equally red from end to end."""
    for k, line in enumerate(canes):
        plants.stalk(m, "bark", line, .024 if k else .055, .45, 4 if k else 6, .8)
    heaps = np.array(heaps, float)
    light, (p, d, k) = plants._gloom(heaps, dark=.42), plants_more.spread(m, heaps, long ** 2 / 2.5)
    c, much = heaps[k, :3], m.dice.uniform(.3, 1.05, len(heaps))[k]                                # each mass has its own share of flowers
    red = m.dice.random(len(p)) < much * np.clip(.85 + .6 * d[:, 2], .2, 1.3)
    for name, some in (("magenta", red), ("vine", ~red)):
        plants_more.sprays(m, name, p[some], d[some], c[some], long, light, plain=True)
    for name, share, far in (("magenta", .06, 1.5), ("vine", .09, 1.35)):
        plants_more.shoots(m, name, p, d, c, long * far, light, share)


def gravel(m, a, b, deep=.85, tint="white"):
    """White gravel along a porch from a to b, raked every morning, behind short posts with a rope through them."""
    wide = math.dist(a, b)
    with m.along(a, b):
        xs = np.linspace(0, wide, max(3, int(wide / .9) + 1))
        rows = [[(x, y, z + m.rnd(-.006, .006)) for x in xs] for y, z in ((-deep, .012), (-deep + .09, .05), (0, .055))]
        m.grid("stucco", rows, uv=np.array(rows)[..., :2] * 2.4, tint=tint)                                 # coarse render, closer up, looks like white grit
        for x in (0, wide):
            m.quads("stucco", [[(x, 0, .0), (x, -deep, .0), (x, -deep + .09, .05), (x, 0, .055)][::1 if x == 0 else -1]], tint=tint)
        spots = np.linspace(.12, wide - .12, max(2, round(wide / 1.25) + 1))
        for x in spots:
            beam(m, "gloss", (x, -deep - .07, -.2), (x, -deep - .07, .5), .1, .1, up=(0, 1, 0), bevel=.008, tint="white")
        for p, q in zip(spots, spots[1:]):
            tube(m, "rope", [(p + (q - p) * t, -deep - .07, .41 - .09 * math.sin(math.pi * t)) for t in (0, .25, .5, .75, 1)], .017, 5, end="none")


def dug(m, a, b, deep=1.2, rows=3, what=("dock", "grass", "arrow"), step=.42):
    """A kitchen bed along a porch from a to b, dug over in ridges with something green on each."""
    wide, ridge = math.dist(a, b), deep / rows
    with m.along(a, b):
        xs = [0, *np.linspace(.12, wide - .12, max(3, int(wide / .8) + 1)), wide]                     # its ends run out into the ground
        line = [(-deep - .12, -.01)] + [(-deep + ridge * (k / 2 + .25), (.12, .035)[k % 2] + m.rnd(-.01, .01)) for k in range(2 * rows - 1)] + [(0, .04)]
        net = [[(x + m.rnd(-.02, .02), y, z + m.rnd(-.014, .014) if 0 < x < wide else -.02) for x in xs] for y, z in line]
        m.grid("soil", net, uv=np.array(net)[..., :2], tint="#a08a6c")
        for k in range(rows):
            for x in np.arange(.2, wide - .1, step):
                if m.chance(.88):
                    plant(m, what[k % len(what)], x + m.rnd(-.05, .05), -deep + ridge * (k + .25), m.rnd(.24, .36), z=.1)


def wigwam(m, x, y, high=1.85, r=.36):
    """Five canes tied at the top with beans climbing up them: 150 triangles."""
    with m.at(x, y, 0, turn=m.rnd(0, 360)):
        for k in range(5):
            a, lean = k * 1.257, m.rnd(.04, .09)
            rod(m, "bare", (r * math.cos(a), r * math.sin(a), -.05), (-lean * math.cos(a), -lean * math.sin(a), high + m.rnd(0, .2)), .011, 4, end="none", tint="sand")
        for k in range(3):
            with m.at(turn=120 * k), m.at(-.38, -r * .8, .05, tip=-9):
                plants.climber(m, .76, high * m.rnd(.72, .9), "vine", .9, .1, plain=True)


def skiff(m, x, y, turn=0., long=3.6, wide=1.38, deep=.56, up=.34, tint="#8fc1b5", bottom="#8f4238"):
    """The boat that will be ready for the season, right way up on two blocks: her thwarts are in, and one plank is new."""
    half = lambda t: wide / 2 * (.8 + .2 * math.sin(t / .4 * math.pi / 2) if t < .4 else 1 - .97 * ((t - .4) / .6) ** 2.3)
    with m.at(x, y, 0, turn=turn):
        with m.at(0, 0, up + deep):
            with m.at(tip=180):
                dinghy(m, 0, 0, 0, 0, long, wide, deep, tint, bottom)
            for t in (.2, .5, .76):
                wide_there = min(half(t - .04), half(t + .04)) * .94
                beam(m, "bare", (long * (t - .5), -wide_there, -.15), (long * (t - .5), wide_there, -.15), .24, .03, up=(0, 0, 1), bevel=0, cut=3, vary=.1)
            _ends(m, half, long, deep)
        for s in (-1, 1):
            box(m, "cinder", (s * long * .24 - .1, -.34, -.1), (s * long * .24 + .1, .34, up + .06), bevel=0, hide="b")


def _ends(m, half, long, deep):
    """Her stern seen from inside, the board that shuts off her bow, and the little deck behind it. half gives how wide she is from stern (0) to bow (1)."""
    ribs = ((-1, 0), (-.95, .42), (-.62, .84), (0, 1), (.62, .84), (.95, .42), (1, 0))
    for t, way in ((.01, 1), (.845, -1)):
        ring = [(long * (t - .5), a * half(t) * .98, -b * deep * .98 * (1 - .22 * (2 * t - 1) ** 2)) for a, b in ribs][::way]
        m.put("varnish", ring, [(0, k, k + 1) for k in range(1, 6)], uv=[(y, z) for _, y, z in ring])
    deck = [(long * (t - .5), s * half(t), -.012) for s, ts in ((-1, (.84, .9, .95)), (1, (.997, .95, .9, .84))) for t in ts]
    m.put("bare", deck, [(0, k, k + 1) for k in range(1, 6)], uv=[(x, y) for x, y, _ in deck])
    beam(m, "bare", deck[0], deck[-1], .05, .03, up=(0, 0, 1), bevel=0)


def timber(m, x, y, long=2.4, turn=0., rows=3, across=3, tint=None):
    """Boards stacked on bearers, one end never quite in line."""
    with m.at(x, y, 0, turn=turn):
        for k in range(rows * across - 1):
            at, z = (k % across - (across - 1) / 2) * .175, .14 + (k // across) * .062
            beam(m, "bare", (-long / 2 + m.rnd(-.12, .1), at, z), (long / 2 + m.rnd(-.1, .15), at, z), .162, .05, up=(0, 0, 1), bevel=0, cut=3, tint=tint, vary=.15)
        for s in (-1, 1):
            beam(m, "dock", (s * long * .32, -across * .1, .055), (s * long * .32, across * .1, .055), .1, .11, bevel=0)


def offcuts(m, x, y, wide=1.1, rows=4):
    """What the saw leaves, stacked by the door for the stove: every end another size and another shade. 11 triangles a piece."""
    with m.at(x, y):
        for row in range(rows):
            at = -wide / 2 + m.rnd(0, .05)
            while at < wide / 2 - .03 * row:
                w, back = m.rnd(.07, .17), m.rnd(-.03, .03)
                beam(m, "bare", (at + w / 2, -.19 + back, .05 + row * .082), (at + w / 2, .19 + back, .05 + row * .082), w - .008, .076, up=(0, 0, 1), bevel=0, hide="b",
                     tint=m.pick(("#d8b689", "#c99f6a", "#b98a5c", "#e0c8a2", None)), vary=.12)
                at += w


def towels(m, a, b, z, tints, wide=.6):
    """Towels over a porch rail from a to b, one for each of tints, in no great order."""
    long = math.dist(a, b)
    with m.along(a, b):
        for k, tint in enumerate(tints):
            towel(m, long * (k + .5) / len(tints) + m.rnd(-.05, .05), z, wide * m.rnd(.85, 1.1), tint)


def towel(m, x, z, wide, tint):
    """One towel over a rail along x, as a wet one hangs: deep folds that open out towards its foot, one corner lower than the other. Striped down its
    length, banded at its ends, or plain. 130 triangles, both sides."""
    kind, other = m.pick(("stripes", "bands", "bands", "plain")), m.pick(("white", "cream", "butter"))
    front, back, skew, first, waves = m.rnd(.5, .85), m.rnd(.3, .5), m.rnd(-.1, .1), m.rnd(0, 6.3), m.rnd(1.2, 2.1)
    fall = [(-.05, -front), (-.056, -front + .12), (-.06, -front * .5), (-.052, .004), (.052, .004), (.056, -back + .1), (.054, -back)]
    u = np.linspace(-.5, .5, 8)
    fold = np.sin(first + u * waves * 2 * math.pi) + .35 * np.sin(2.3 * first + u * waves * 3.1 * math.pi)
    at = np.array([[(x + s * wide * (1 - .12 * min(1, -q)) + .05 * skew * q, p * (1 + .25 * (q < -.1)) + math.copysign(.034, p) * f * min(1, -q * 2.2) * (q < 0), z + q + skew * s * (q < -.05))
                    for s, f in zip(u, fold)] for p, q in fall])
    cuts = dict(stripes=(0, 2, 5, 7), bands=(0, 1, 2, 4, 5, 6), plain=(0, 6))[kind]
    for k, (i, j) in enumerate(zip(cuts, cuts[1:])):
        m.both("canvas", at[:, i:j + 1] if kind == "stripes" else at[i:j + 1], tint=other if k % 2 else tint, vary=.02, thick=.003, rim=False)          # over the rail, where it turns twice, only a quarter of that is left
