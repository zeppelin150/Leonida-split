"""The forty stalls of the straw market: a table with a cloth, a screen behind it that is hung on both sides, and one of nine trades. They stand in four rows with
a way of five metres between them, and where no stall is somebody plaits, drums or sleeps.
"""
import numpy as np

from parts import animals, cloth, furniture_light, shells, signs, trades
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

from .sol_trade_goods import RAFFIA, STRAWS, kit

FLOOR, TOP = .15, .84
CLOTHS = (("aloha", "#2f8f8c"), ("gingham", None), ("madras", None), ("palms", "#c8603a"), ("flowers", None), ("roses", "#e8d5a4"), ("bluecheck", None), ("aloha", "#c8453a"), ("plain", "#e0a52e"))
PAINTS = ("#2f8f8c", "#f0e6cf", "#e07a5a", "#e0b23c", "#5b8fb0", "#f0e6cf", "#c8607c")
NAMES = ("Doña Inés", "Mamá Rosa", "Tía Queta", "Las Hermanas Pratt", "Yolanda 2", "La Original", "La Otra Original", "Miss Eulalia", "Nena", "Abuela Chu")
SPOTS = [(cx + dx, y) for y in (10., 3.4, -3.4, -10.) for cx in (-18, 0, 18) for dx in (-6.1, -2.05, 2.05, 6.1)]
FREE = {(-18 + 2.05, -3.4): "weaver", (18 - 2.05, 3.4): "drummers", (-2.05, -10.): "bales", (18 + 6.1, -10.): "empty", (2.05, 3.4): "coffee", (-18 - 6.1, 3.4): "dominoes", (18 - 6.1, -3.4): "sheeted"}


def all_of_them(m, ready):
    """Front rows look to the street, back rows to the yard, so that there is a face on every way."""
    trade = (hats, bags, mats, baskets, shirts, conchs, dolls, drums, bags, hats, charms)
    extra = dict(weaver=weaver, drummers=drummers, bales=bales, empty=empty, coffee=coffee, dominoes=dominoes, sheeted=sheeted)
    conch = [kit(m, shells.conch, size=.2 + .03 * k, fine=0) for k in range(3)]
    for k, (x, y) in enumerate(SPOTS):
        with m.at(x + m.rnd(-.08, .08), y + m.rnd(-.12, .12), FLOOR, turn=(0 if y > 0 else 180) + m.rnd(-2.5, 2.5)):
            if (x, y) in FREE:
                extra[FREE[x, y]](m, ready)
                continue
            _frame(m, k)
            trade[(k * 3 + k // 12) % len(trade)](m, ready, k, conch)
            _back(m, ready, k)
            if k % 3 == 0:
                _keeper(m, k)


def _frame(m, k):
    """Table, cloth and screen, in this woman's paint. A name over some of them."""
    paint, (what, tint) = PAINTS[k % 7], CLOTHS[k * 4 % 9]
    _cloth(m, what, tint)
    for x in (-1.5, 1.5):
        beam(m, "paint", (x, -.5, 0), (x, -.5, 2.42), .06, .06, bevel=0, cut=3, tint=paint), beam(m, "paint", (x, -.5, 2.0), (x, .28, 2.34), .04, .05, bevel=0, tint=paint)
    for z in (1.02, 2.4):
        beam(m, "paint", (-1.56, -.5, z), (1.56, -.5, z), .05, .05, bevel=0, cut=4, tint=paint)
    beam(m, "paint", (-1.56, .28, 2.36), (1.56, .28, 2.36), .05, .05, bevel=0, cut=4, tint=paint)
    screen, tone = ("paint", paint) if k % 2 else ("canvas", ("#e9dcc0", "#d9c49a", "#c9d6cf")[k % 3])
    box(m, screen, (-1.48, -.508, 1.04), (1.48, -.492, 2.38), bevel=0, cut=1.1, hide="lrtb", tint=tone)
    box(m, "ply", (-1.42, -.46, TOP + .01), (1.42, -.16, TOP + .24), bevel=0, cut=3, hide="b", tint="#b9a78c")
    if k % 5 == 1:
        with m.along((.95, .31), (-.95, .31), 2.38), m.at(.95, 0, .05):
            signs.lettered(m, [(NAMES[k // 2 % 10], "script" if k % 2 else "lobster", "#f6ecd4", 0, 0, 1.6, .2)], 1.9, .3, tint=RAFFIA[k % 8], thick=.025, back=True)


def _cloth(m, what, tint):
    """A cloth to the floor, or nearly: its top, and a skirt in folds that hangs lower at the corners. 150 triangles, a third of what parts/cloth would take."""
    x, y = np.meshgrid(np.linspace(-1.5, 1.5, 9), (.48, -.44), indexing="xy")
    cloth.sheet(m, np.stack([x, y, x * 0 + TOP + .006], -1)[:, ::-1][::-1, ::-1], what, tint)
    edge = [(-1.5, -.44), (-1.5, .02), *[(-1.5 + 3 * k / 14, .48) for k in range(15)], (1.5, .02), (1.5, -.44)]
    out = np.array([(-1, 0), (-1, 0), (-.8, .8), *[(0, 1)] * 13, (.8, .8), (1, 0), (1, 0)], float)
    fold = .5 + .5 * np.sin(np.arange(19) * 2.3 + m.rnd(0, 6))
    hem = .1 - .07 * (np.abs(out).sum(1) > 1.2) + .03 * fold
    rows = [np.column_stack([np.array(edge) + out * (.008 + t * (.05 + .07 * fold[:, None])), TOP + .006 - t * (TOP - hem)]) for t in (0, .45, 1)]
    cloth.sheet(m, np.array(rows)[:, ::-1], what, tint)


def _hang(m, ready, kinds, rows, n=6, y=-.49, jitter=.03, size=1.):
    """A row of things on the screen at each height, now and then one sold."""
    for z in rows:
        ready.put(m, kinds, [(x + m.rnd(-jitter, jitter), y, z + m.rnd(-.02, .02), 0, size) for x in np.linspace(-1.25, 1.25, n) if m.chance(.93)])


def _stand(m, ready, kinds, n, y, z, size=1., wide=1.3, turn=15):
    ready.put(m, kinds, [(x + m.rnd(-.03, .03), y + m.rnd(-.02, .02), z, m.rnd(-turn, turn), size) for x in np.linspace(-wide, wide, n) if m.chance(.94)])


def hats(m, ready, k, conch):
    _hang(m, ready, ready.hung_hats, (1.38, 1.84), 5, size=1.25), _hang(m, ready, ready.fans, (2.22,), 7, size=.8)
    _stand(m, ready, ready.hat_piles, 3, .22, TOP + .01, wide=1.15), _stand(m, ready, ready.hats, 2, .24, TOP + .01, wide=.57)
    _stand(m, ready, ready.hats, 4, -.3, TOP + .25)


def bags(m, ready, k, conch):
    ready.put(m, ready.bags, [(x, -.36, 1.57, m.rnd(-6, 6), 1.25) for x in np.linspace(-1.2, 1.2, 5)])
    rod(m, "bare", (-1.5, -.36, 2.085), (1.5, -.36, 2.085), .012, 5, tint="tan")
    _stand(m, ready, ready.bags, 4, .2, TOP + .01, 1.3), _stand(m, ready, ready.hats, 3, -.3, TOP + .25)


def mats(m, ready, k, conch):
    m.place(ready.mats[k % 3], [(-.98, -.49, 2.34)]), m.place(ready.mats[(k + 1) % 3], [(0, -.49, 2.36)]), m.place(ready.mats[(k + 2) % 3], [(.98, -.49, 2.35)])
    _stand(m, ready, ready.hats, 4, .25, TOP + .01, wide=1.2)
    for j in range(7):                                                                 # rolled ones, standing in a hamper without its lid
        a = j * 2.4
        with m.at(1.72 + .07 * np.cos(a), .3 + .07 * np.sin(a), .05, tip=m.rnd(-6, 6), lean=m.rnd(-6, 6)):
            lathe(m, "wicker", [(.035, 0), (.035, 1.0 + .03 * j), (0, 1.0 + .03 * j)], seg=6, limit=60, tint=(STRAWS + RAFFIA)[j])
    lathe(m, "wicker", [(.15, 0), (.19, .5), (.17, .5), (.1, .3)], 1.72, .3, 0, seg=10, limit=60, tint=RAFFIA[k % 8])
    ready.put(m, ready.fans, [(x, .315, 2.1, 0, 1) for x in np.linspace(-1.3, 1.3, 7)])


def baskets(m, ready, k, conch):
    _stand(m, ready, ready.baskets, 5, .2, TOP + .01, 1.1), _stand(m, ready, ready.baskets, 5, -.3, TOP + .25)
    ready.put(m, ready.hampers, [(-1.75, .2, 0, 0, 1.15), (-1.72, -.28, 0, 0, .95), (1.78, .1, 0, 0, 1.3)])
    _hang(m, ready, ready.baskets[1:2] + ready.fans, (1.95,), 7)
    with m.at(0, .3, 2.3):
        for x in (-1.1, -.45, .3, 1.0):
            m.place(ready.baskets[k % 2 * 2], [(x, 0, -.56, m.rnd(0, 90), .95)])
            rod(m, "rope", (x, 0, -.02), (x, 0, -.24), .006, 3, end="none")


def shirts(m, ready, k, conch):
    tints = ("white", "#f2c84a", "#3f9f9a", "#e07a5a", "#f0a9b8", "#4f86b6", "white")
    for j, x in enumerate(np.linspace(-1.2, 1.2, 7)):
        with m.at(x, -.36 if j % 2 else -.3, 2.36):
            cloth.garment(m, "shirt" if (j + k) % 3 else "dress", ("aloha", "plain", "palms")[(j + k) % 3], tints[(j + k) % 7], take=j % 4)
    rod(m, "bare", (-1.5, -.33, 2.37), (1.5, -.33, 2.37), .012, 5, tint="tan")
    for j, x in enumerate(np.linspace(-1.2, 1.2, 6)):
        cloth.folded(m, x, .2, TOP + .01, .32, .4, 3 + (j * 7 + k) % 4, tints[j:] + tints[:j], ("plain", "aloha"), turn=180 + m.rnd(-5, 5), plain=True)
    _stand(m, ready, ready.hats, 4, -.3, TOP + .25)


def conchs(m, ready, k, conch):
    _stand(m, ready, conch, 7, .3, TOP + .01, turn=40), _stand(m, ready, ready.baskets, 3, .02, TOP + .01, .9, turn=40), _stand(m, ready, ready.turtles, 5, -.3, TOP + .25, 1.1)
    trades.necklaces(m, (-1.4, .3, 2.3), (1.4, .3, 2.3), 3, long=.45)
    _hang(m, ready, ready.fans, (1.9,), 5), _hang(m, ready, ready.hung_hats, (1.45,), 4)


def dolls(m, ready, k, conch):
    _stand(m, ready, ready.dolls, 7, -.3, TOP + .25, 1.35), _stand(m, ready, ready.dolls, 6, .06, TOP + .01, 1.15), _stand(m, ready, ready.turtles, 5, .34, TOP + .01, 1.)
    _hang(m, ready, ready.hung_hats, (1.95,), 5), _hang(m, ready, ready.fans, (1.55,), 6)


def drums(m, ready, k, conch):
    ready.put(m, ready.drums, [(-1.72, .32, 0, 0, 1.5), (-1.75, -.25, 0, 30, 1.25), (1.72, .25, 0, 60, 1.6)])
    _stand(m, ready, ready.drums[:3], 4, .1, TOP + .01, 1.25), _stand(m, ready, ready.shakers, 5, .38, TOP + .01, 1.2, turn=40), _stand(m, ready, ready.drums[:2], 3, -.3, TOP + .25)
    m.place(ready.mats[k % 3], [(-.6, -.49, 2.3, 0, 1.0)]), _hang(m, ready, ready.hung_hats[:3], (1.9,), 3)


def charms(m, ready, k, conch):
    """Shakers, fans, turtles, and necklaces on a rail: what fits in hand luggage."""
    trades.necklaces(m, (-1.4, .3, 2.3), (1.4, .3, 2.3), 3, long=.45)
    _stand(m, ready, ready.shakers, 6, .33, TOP + .01, 1.2, turn=30), _stand(m, ready, ready.turtles, 6, .08, TOP + .01, 1.1), _stand(m, ready, ready.dolls, 5, -.3, TOP + .25, 1.15)
    _hang(m, ready, ready.fans, (1.45,), 7), _hang(m, ready, ready.hung_hats, (1.95,), 6, size=1.1)


def _back(m, ready, k):
    """What hangs on the other side of the screen, for those who walk behind, and the boxes the goods came in."""
    with m.at(0, -1., 0, turn=180), m.at(0, -.49 + .0, 0):
        if k % 4 == 0:
            m.place(ready.mats[k % 3], [(-.9, .0, 2.3), (.9, .0, 2.32)])
            _hang(m, ready, ready.fans, (1.8,), 1, 0)
        elif k % 4 == 1:
            _hang(m, ready, ready.hung_hats, (1.9,), 2, 0, size=1.4), _hang(m, ready, ready.fans, (1.42,), 5, 0)
        elif k % 4 == 2:
            m.place(ready.mats[(k + 1) % 3], [(-.95, 0, 2.3)]), _hang(m, ready, ready.hung_hats, (1.6,), 2, 0, size=1.4)
        else:
            m.place(ready.mats[(k + 1) % 3], [(0, .0, 2.3)]), ready.put(m, ready.fans, [(x, 0, z, 0, 1) for x in (-1.1, 1.1) for z in (1.4, 2.0)])
    for j in range(k % 3):
        s = -1 if k % 2 else 1
        box(m, "canvas", (s * (.9 - .5 * j) - .22, -.44, 0), (s * (.9 - .5 * j) + .22, -.08, .34), bevel=.01, hide="b", tint=("#b39468", "#a98a62")[j % 2])


def _keeper(m, k):
    """Where she sits when nobody looks: a chair at the end of the table, a cushion, a flask."""
    s = -1 if k % 2 else 1
    furniture_light.chair(m, s * 1.95, -.75, 0, m.rnd(-30, 30) + 180 * (k % 2), PAINTS[(k + 2) % 7], ("folding", "slats", "garden")[k // 3 % 3], pad=None)


def weaver(m, ready):
    """No table: a low stool, a heap of split leaf, and the hat she began this morning."""
    furniture_light.chair(m, 0, -.4, 0, 10, "#2f8f8c", "slats")
    furniture_light.stool(m, .9, .1, 0, .45, 0, "#e0b23c")
    with m.at(.9, .1, .45):
        m.place(ready.hats[2], [(0, 0, .01)])
    for j in range(46):                                                                # leaf in strips, just as it was thrown down
        a, r = m.rnd(0, 6.28), m.rnd(.3, 1.1)
        x, y = -.3 + .5 * np.cos(a) * r, .45 + .3 * np.sin(a) * r
        t, u = np.array([np.cos(a * 3), np.sin(a * 3)]), m.rnd(.25, .5)
        line = [(x - t[0] * u, y - t[1] * u, .01), (x, y, .05 + .1 * (1.2 - r)), (x + t[0] * u, y + t[1] * u, .012)]
        side = np.array([-t[1], t[0], 0]) * .018
        m.both("canvas", [[np.array(q) - side for q in line], [np.array(q) + side for q in line]], tint=m.pick(STRAWS + ("#a9b36a",)), vary=.1)
    for x, z, t in ((-1.3, 0, 0), (-1.0, 0, 8)):
        with m.at(x, -.5, .13, tip=90, turn=t):
            lathe(m, "thatch", [(.1, -.6), (.14, -.3), (.07, 0), (.14, .3), (.12, .62)], seg=9, limit=70), lathe(m, "rope", [(.075, -.03), (.08, 0), (.075, .03)], seg=9, limit=70)
    m.place(ready.baskets[3], [(-.95, .55, 0, 0, 1.3)]), m.place(ready.hampers[1], [(1.5, -.5, 0)])
    animals.cat(m, 1.5, .55, 0, 200, "curled", "ginger")


def drummers(m, ready):
    """Three drums and three crates, which is all the band there is before noon."""
    for x, y, t, s in ((-.8, .2, 0, 1.5), (0, .45, 0, 1.25), (.75, .15, 0, 1.65)):
        m.place(ready.drums[int(x + 2)], [(x, y, 0, t, s)])
        box(m, "bare", (x - .22, y - .75, 0), (x + .22, y - .4, .4), bevel=.008, hide="b", tint="#c9a46a")
    with m.at(1.4, .5, 0):
        m.place(ready.hats[0], [(0, 0, .0, 0, 1)])                                     # for coins
        lathe(m, "wicker", [(.16, .0), (.19, .1), (.17, .1), (.12, .02), (0, .02)], .5, 0, 0, seg=10, limit=60)


def bales(m, ready):
    """What came this morning and isn't priced yet."""
    for x, y, t in ((-.9, -.1, 8), (0, -.2, -5), (.85, 0, 12)):
        trades.bale(m, x, y, .004, t, .8, .55, .5)
    trades.bale(m, -.4, -.15, .505, 20, .8, .55, .45), m.place(ready.hat_piles[2], [(.5, -.1, .5)]), m.place(ready.hampers[2], [(-1.6, .2, 0, 0, 1.2)])
    ready.put(m, ready.baskets, [(1.6, .3, 0, 0, 1.3), (1.62, .28, .2, 40, 1.15), (1.6, .3, .38, 80, 1.)])


def empty(m, ready):
    """A table turned on its face, and a card that says she is back at four."""
    box(m, "paint", (-1.4, -.2, 0), (1.4, -.15, .85), bevel=.006, hide="b", tint="#5b8fb0")
    for x in (-1.3, 1.3):
        beam(m, "paint", (x, -.2, .1), (x, -.95, .1), .05, .05, bevel=0, tint="#5b8fb0"), beam(m, "paint", (x, -.2, .78), (x, -.95, .78), .05, .05, bevel=0, tint="#5b8fb0")
    with m.along((.5, -.13), (-.5, -.13)), m.at(.5, 0, .5):
        signs.lettered(m, [("VUELVO A LAS 4", "marker", "#33363a", 0, 0, .62, .14)], .7, .26, tint="#f6ecd4", thick=.01)


def coffee(m, ready):
    """The one counter where nobody haggles: an urn, a tower of cups, and coconuts for those who don't drink coffee."""
    for lo, hi, tone in (((-1.3, -.3, 0), (1.3, .35, .96), "#f0e6cf"), ((-1.38, -.36, .96), (1.38, .43, 1.02), "#8f3a2c"), ((-1.3, .352, .12), (1.3, .358, .5), "#2f9a94")):
        box(m, "gloss", lo, hi, bevel=.012, cut=1.4, hide="b", tint=tone)
    lathe(m, "steel", [(.15, 1.02), (.17, 1.05), (.17, 1.5), (.13, 1.56), (.02, 1.58), (.02, 1.62), (0, 1.63)], -.8, 0, 0, seg=12, limit=40)
    rod(m, "brass", (-.8, .17, 1.16), (-.8, .25, 1.15), .014, 5)
    for j in range(5):
        top = 1.22 + .05 * j
        lathe(m, "gloss", [(.03, 1.02), (.045, top), (.041, top), (.03, top - .08), (0, top - .08)], -.45 + .1 * j, .1 - .03 * (j % 2), 0, seg=7, limit=50, tint="#f6ecd4")
    for j in range(9):
        x, y = .45 + .2 * (j % 3) + .05 * (j // 6), -.12 + .18 * (j % 6 // 3) + .08 * (j // 6)
        lathe(m, "plastic", [(.04, 0), (.088, .05), (.098, .1), (.08, .16), (.035, .2), (0, .205)], x, y, 1.02 + .15 * (j // 6), seg=9, limit=70, tint=m.pick(("#7f9a3f", "#a2a24a", "#6f8a3a")), vary=.06)
    for x in (-1.28, 1.28):
        beam(m, "gloss", (x, -.28, 1.0), (x, -.28, 2.6), .06, .06, bevel=0, tint="#8f3a2c")
    with m.along((1.3, -.24), (-1.3, -.24)), m.at(1.3, 0, 2.35):
        signs.lettered(m, [("CAFÉ · COCO FRÍO", "lobster", "#f6ecd4", 0, 0, 2.3, .32)], 2.66, .5, tint="#8f3a2c", rim="#f2d15a", back=True)
    for x in (-.8, 0, .8):
        furniture_light.stool(m, x, .85, 0, .68, 0, "#e0b23c")


def dominoes(m, ready):
    """Four husbands, one table. The game began in 1987."""
    box(m, "paint", (-.42, -.42, .7), (.42, .42, .74), bevel=.01, tint="#2f6f4a")
    for x in (-.36, .36):
        for y in (-.36, .36):
            beam(m, "paint", (x, y, 0), (x, y, .7), .05, .05, bevel=0, tint="#5a3a24")
    at = [(-.25 + .062 * j, .02 * (j % 3), 90 * (j % 4 == 0)) for j in range(9)] + [(.27, -.12 - .06 * j, 90) for j in range(3)]
    for x, y, t in at:
        with m.at(x, y, .741, turn=t):
            box(m, "gloss", (-.026, -.013, 0), (.026, .013, .009), bevel=0, hide="b", tint="#f6f0e0")
    for x, y, t, tone in ((0, .8, 180, "#c8453a"), (0, -.85, 5, "#f0e6cf"), (.85, .1, 95, "#2f8f8c")):
        furniture_light.chair(m, x, y, 0, t, tone, "folding")
    box(m, "ply", (-1.0, -.2, 0), (-.68, .2, .42), bevel=.008, hide="b", tint="#c8a070")
    m.place(ready.hats[0], [(-.84, 0, .42, 30, 1)])


def sheeted(m, ready):
    """Mamá Rosa's sister is at a wedding in another town, and her table is asleep under a sheet."""
    under = lambda x, y: np.where((np.abs(x) < 1.45) & (np.abs(y) < .45), .85 + .3 * np.exp(-((x - .5) / .5) ** 2) * (np.abs(y) < .3) + .22 * np.exp(-((x + .8) / .35) ** 2), 0)
    cloth.laid(m, 3.7, 1.9, under, "gingham", None, 16)
    for x, y in ((-1.5, .75), (0, .8), (1.5, .75)):
        box(m, "stone", (x - .12, y - .07, .012), (x + .1, y + .07, .12), bevel=.02, hide="b")
