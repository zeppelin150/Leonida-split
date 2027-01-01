"""Everything green on one picture: sprays, fronds, blades, flowers, weeds, dead leaves and bark. And a clipped hedge that tiles.

Every plant grows up from the middle of the bottom edge of its cell; hanging ones are turned over by the part that uses them. CELLS says
where each lies, PAINT what is in it. cuttings.py cuts and lays leaves, growth.py has the painters of whole plants.
"""
import zlib

import numpy as np

from .cuttings import along, bough, curve, dyed, leaves, one_of, paper, spill, stamp, stroke
from .growth import GREY, agave, aloe, banana, bloom, clump, creeper, faded, fan, frond, gutweed, hand, head, monstera, moss, oats, reeds, rod, rosette, scatter, strip, sword, ti, wrack
from .tools import eye, save

SIZE, UNIT = 4096, 64
ROWS = (                                                       # from the top down: how high, then each cell and how wide, in units
    (24, "banana 7 torn 6 frond 10 dryfrond 6 fern 4 moss 6 oats 8 reeds 8 bark 2 cane 2 trunk 3 stem 2"),
    (8, "button 8 twiggy 8 glossy 8 hibiscus 8 croton 8 seagrape 8 oleander 8 vine 8"),
    (8, "magenta 8 pink 8 orange 8 white 8 ivy 8 geranium 8 periwinkle 8 schefflera 8"),
    (8, "monstera 8 arrow 8 weed 8 dock 8 hemp 8 grass 8 tuft 8 straw 8"),
    (12, "fig 16 fan 10 agave 3 aloe 2 sword 2 ti 3 wrack 8 strip/gutweed 16 redflower/pinkflower/yellowflower 4"),
    (4, "ixora 4 redhead 4 daisy 4 pinwheel 4 puff 4 striped 4 round 4 heart 4 crotonleaf 4 beech 4 oak 4 rust 4 fallen 4 petals 4 needles 4 whitehead 4"),
)


def _cells():
    """Left, top, width and height of every cell in units. Cells stacked in one place are parted by strokes."""
    out, top = {}, 0
    for high, line in ROWS:
        words, left = line.split(), 0
        for names, wide in zip(words[::2], map(int, words[1::2])):
            pile = names.split("/")
            for k, name in enumerate(pile):
                out[name] = (left, top + k * high // len(pile), wide, high // len(pile))
            left += wide
        top += high
    return out


CELLS = _cells()


# leaves and petals in other colours ---------------------------------------------------------------------------

def bracts(colour):
    """Bougainvillea: papery hearts with darker veins, paler towards their foot."""
    def paint(rgb, vein, s, t):
        lum = rgb @ GREY
        return np.array(colour) * (np.clip(lum / lum[lum > .01].mean(), .5, 1.5) ** .7)[..., None] * (1 - .22 * vein) * (1.12 - .2 * np.clip(t, 0, 1))
    return dyed("small_heart", paint)


def petals(colour, throat):
    """Petals off the sorrel's scan, which are pink with a green foot, in any colour with a dark throat."""
    def paint(rgb, vein, s, t):
        shade = np.clip((rgb[..., 0:1] + rgb[..., 2:3]) / 1.2, .3, 1.2) ** .5
        foot = np.clip((.66 - t) * 2.3, 0, 1) ** 1.6
        return (np.array(colour) * (1 - foot) + np.array(throat) * foot) * np.where(t < .3, 1, shade)
    return dyed("petal", paint, 4)


def crotons():
    """Leathery leaves with bright veins and edges: green and gold, orange, copper and wine red."""
    def leaf(body, flush):
        def paint(rgb, vein, s, t):
            gold = np.clip(vein * 1.3 + np.clip(1 - np.abs(s) * 9, 0, 1) + np.clip((np.abs(s) - .62) * 1.5, 0, .5), 0, 1)
            return (np.array(body) * (1 - gold) + np.array(flush) * gold) * np.clip((rgb @ GREY)[..., None] * 9, .5, 1.5)
        return dyed("big", paint, 2)
    green, lemon = leaf((.035, .1, .012), (.68, .5, .02)), leaf((.1, .15, .012), (.8, .62, .03))      # seen from afar too much red turns brown
    return green + lemon + green[:1] + leaf((.045, .09, .015), (.6, .3, .03)) + leaf((.3, .03, .012), (.8, .3, .02))[:1] + leaf((.14, .014, .016), (.6, .07, .04))[:1]


def sea_grape(red=0.):
    """Round leathery leaves with red ribs; old ones turn red and orange all over."""
    def paint(rgb, vein, s, t):
        rib = np.clip(1.1 - np.abs(s) * 26, 0, 1) * (t < .93) * .8 + .3 * vein
        old = np.array((.36, .075, .02)) * (.5 + rgb[..., 1:2] * 4)
        return (rgb * np.array((1.15, 1.02, 1.1)) * (1 - red) + old * red) * (1 - rib) + np.array((.3, .085, .05)) * rib
    return dyed("leather", paint, 4)


# plants that only need a recipe -------------------------------------------------------------------------------

def bougainvillea(colour):
    """An arching spray: green below, bracts in threes crowding its ends."""
    def paint(page, dice):
        papers, wide = bracts(colour), page["deep"].shape[1]

        def blooms(x, y, turn, gloom):
            a = np.radians(turn)
            for _ in range(9):
                back, off = dice.uniform(-.1, 1) ** 2 * 190, dice.normal(0, 22)
                px, py = x - np.sin(a) * back + np.cos(a) * off, y + np.cos(a) * back + np.sin(a) * off
                if 28 < px < wide - 28 and py > 28:
                    bloom(page, dice, px, py, dice.uniform(32, 43), papers, 3, (.75, .7, .45), (.6 + .4 * gloom) * dice.uniform(.85, 1.1) * (1 + dice.normal(0, .07, 3)), .07)

        bough(page, dice, leaves("heart") + leaves("small_heart"), 64, 17, 6, 76, tips=blooms, thick=3.2, out=52)
    return paint


def hibiscus(colour, throat):
    """Five wide petals, each over the next, dark in the throat, and the long column of stamens."""
    def paint(page, dice):
        high, wide = page["deep"].shape
        five, first = petals(colour, colour), dice.uniform(0, 72)
        for k in range(5):
            stamp(page, five[k % 4], wide / 2, high / 2 + 4, first + 72 * k, 121, wide=1.42, bend=.12, tilt=dice.normal(0, .25, 2), fold=.25, tint=dice.uniform(.85, 1.06), dark=.45)
        x, y = np.meshgrid(np.arange(wide) - wide / 2, np.arange(high) - high / 2 - 4)
        inner = np.clip(1.3 - np.hypot(x, y) / (52 + 9 * np.cos(5 * (np.arctan2(x, -y) - np.radians(first)))), 0, 1)[..., None] ** 1.4
        page["rgba"][..., :3] += (np.array(throat) * page["rgba"][..., 3:] - page["rgba"][..., :3]) * inner
        line, _ = curve(wide / 2, high / 2, 32, 82, .25)
        stroke(page, line, 4, 2.6, np.array(colour) * .55 + np.array((.3, .22, .1)), dark=.6)
        for _ in range(34):
            q = line[dice.integers(4, 9)] + dice.normal(0, 7, 2)
            stroke(page, [q, q + 1], 2.4, 2, (.85, .6, .08), dark=.25)
    return paint


def single(kind, tint=1., wide=1., fill=.97):
    """One leaf as big as its cell. kind is a name, or a function that makes leaves."""
    def paint(page, dice):
        v = (leaves(kind) if isinstance(kind, str) else kind())[0]
        high, across = page["deep"].shape
        below = max(0., (v["sizes"][0][1].shape[0] - v["base"][1]) / v["long"])             # lobes that reach back past the stalk
        long = min(high * fill / (1 + below), across * .97 / (v["wide"] / v["long"] * wide))
        stamp(page, v, across / 2, high * .99 - long * below, 0, long, wide=wide, fold=.35, tint=tint, dark=0)
    return paint


def flower(kind, tint=1.):
    """One scanned flower filling its cell, seen from the front."""
    def paint(page, dice):
        v, high = leaves(kind)[0], page["deep"].shape[0]
        stamp(page, v, high / 2, high / 2, 0, high * .94 * v["long"] / max(v["sizes"][0][1].shape[:2]), fold=0, tint=tint, dark=0)
    return paint


def geraniums(page, dice):
    """A whole geranium: scalloped leaves with round red heads above them."""
    high, wide = page["deep"].shape
    rosette(page, dice, leaves("geranium")[:3], 54, .1, 168, .97, .62, wide=(.7, 1.05))
    red = petals((.72, .02, .02), (.45, .02, .02))
    for x, y in ((.24, .3), (.44, .13), (.63, .25), (.82, .33), (.36, .36)):
        stroke(page, [(wide / 2, high * .8), (wide * (x * .8 + .1), high * (y + .2)), (wide * x, high * y)], 2.8, 2.2, (.12, .16, .05))
        head(page, dice, wide * x, high * y, 32, red, 17, 5, 15)


def periwinkles(page, dice):
    """A spray of periwinkle with a flower at every tip."""
    def tip(x, y, turn, gloom):
        stamp(page, one_of(dice, leaves("pinwheel")), x, y, dice.uniform(0, 72), 30, wide=dice.uniform(.8, 1.), tint=(.7 + .3 * gloom) * np.array((1., .9, .95)), tilt=dice.normal(0, .25, 2), fold=0)
    bough(page, dice, leaves("peri"), 70, 22, 7, 76, tips=tip, pairs=True, thick=3, stem=(.12, .12, .05))


def oleander(page, dice):
    """A spray of narrow leaves with a bunch of pink flowers at each tip."""
    pink, wide = petals((.78, .16, .3), (.75, .4, .42)), page["deep"].shape[1]

    def tip(x, y, turn, gloom):
        if 46 < x < wide - 46 and y > 46:
            head(page, dice, x, y, 32, pink, 9, 5, 17, .6 + .4 * gloom)
    bough(page, dice, leaves("willow"), 128, 15, 8, 66, tips=tip, out=40, pairs=True)


def weeds(page, dice):
    """Dandelion, sorrel and a little grass, as they come up together along a wall."""
    high, wide = page["deep"].shape
    clump(page, dice, leaves("blade") + leaves("ribbon"), 14, (.35, .8), 50, .4, .25, (1, 1, .9), (.7, 1.))
    rosette(page, dice, leaves("toothed"), 15, .5, 165, .985, wide=(.8, 1.05))
    rosette(page, dice, leaves("trefoil"), 11, .075, 120, .98, .3)
    for x, y in ((.3, .22), (.56, .1), (.78, .3)):
        stroke(page, [(wide * .5, high), (wide * (.2 + x * .6), high * .6), (wide * x, high * y)], 2.6, 2., (.17, .13, .06))
        stamp(page, one_of(dice, leaves("puff")), wide * x, high * y, dice.uniform(0, 90), 27, wide=.85, fold=0, dark=.4)


def dock(page, dice):
    """A tall coarse weed with rusty spikes of seed."""
    high, wide = page["deep"].shape
    rosette(page, dice, leaves("dock"), 15, .52, 150, .985, wide=(.7, .95))
    for lean in (-16, 12, -2):
        line, ways = curve(wide / 2, high, lean, high * dice.uniform(.8, .93), np.radians(lean) * .3, 14)
        stroke(page, line, 4, 1.6, (.17, .1, .05))
        for t in np.sort(dice.uniform(.42, 1, 130)):
            x, y, _ = along(line, ways, t)
            off = dice.normal(0, 7.5 * (1.25 - t) + 1.5)
            stroke(page, [(x + off, y), (x + off * 1.25, y + 3)], 2.5, 2.2, np.array((.24, .085, .035)) * dice.uniform(.6, 1.4), dark=.3)
    rosette(page, dice, leaves("dock"), 6, .36, 130, .985, wide=(.6, .9))


def grass_tuft(page, dice):
    """A short green tuft."""
    rosette(page, dice, leaves("tuft"), 11, .55, 80, .99, tint=(1.1, 1.05, .9))
    rosette(page, dice, leaves("shoot"), 7, .82, 60, .99)


def dry_grass(page, dice):
    """A tuft gone to straw, with a little green left in it."""
    kinds = faded("straw", (.36, .25, .115), 2) + faded("ribbon", (.3, .22, .09), 4) + leaves("ribbon")[:2]
    clump(page, dice, kinds, 95, (.4, .96), 50, .5, .3, 1., (.6, 1.2))


PAINT = {                                                      # for every cell its painter and how rough it is
    "banana": (banana, .42), "torn": (lambda p, d: banana(p, d, .95, .55), .5), "frond": (frond, .45),
    "dryfrond": (lambda p, d: frond(p, d, (1.05, 1., .9), .6, 54, faded("blade", (.3, .185, .085))), .85),
    "fern": (single("fern", fill=.995), .55), "moss": (moss, .95), "oats": (oats, .7), "reeds": (reeds, .6),
    "bark": (lambda p, d: rod(p, d, (.055, .04, .028), (.19, .15, .11)), .9), "cane": (lambda p, d: rod(p, d, (.1, .13, .03), (.24, .25, .08), 13, .4), .45),
    "trunk": (lambda p, d: rod(p, d, (.075, .1, .03), (.2, .22, .08), 0, .8, .9), .6), "stem": (lambda p, d: rod(p, d, (.06, .1, .025), (.13, .18, .05), 0, .6), .5),
    "button": (lambda p, d: bough(p, d, leaves("button") + leaves("spoon"), 78, 30, 11, 82, out=54, thick=3.2), .6),
    "twiggy": (lambda p, d: bough(p, d, leaves("button"), 62, 22, 10, 74, thick=3.8, out=50, stem=(.14, .1, .07)), .65),
    "glossy": (lambda p, d: bough(p, d, leaves("leather"), 112, 24, 9, 82, out=52, thick=3.4), .4),
    "hibiscus": (lambda p, d: bough(p, d, leaves("hibiscus"), 126, 20, 7, 82, out=56, thick=3.4), .5),
    "croton": (lambda p, d: bough(p, d, crotons(), 150, 19, 8, 72, out=46, thick=4.5), .35),
    "seagrape": (lambda p, d: bough(p, d, sea_grape() * 2 + sea_grape(.9)[:2], 124, 14, 5, 76, out=66, wide=1.72, arch=0., thick=5, stem=(.13, .1, .07)), .4),
    "oleander": (oleander, .5),
    "vine": (lambda p, d: bough(p, d, leaves("heart") + leaves("small_heart")[:2], 80, 11, 7, 58, out=66, thick=3, stem=(.11, .09, .04), full=1.), .5),
    "magenta": (bougainvillea((.62, .024, .27)), .7), "pink": (bougainvillea((.8, .14, .32)), .7), "orange": (bougainvillea((.82, .17, .035)), .7), "white": (bougainvillea((.82, .8, .68)), .7),
    "ivy": (lambda p, d: bough(p, d, (leaves("ivy")[:6] + leaves("ivy_old")) * 2 + leaves("ivy")[6:], 70, 16, 9, 66, out=72, thick=3.4, stem=(.1, .085, .045)), .45),
    "geranium": (geraniums, .6), "periwinkle": (periwinkles, .45),
    "schefflera": (lambda p, d: rosette(p, d, leaves("palmate"), 24, .27, 160, .97, .72, wide=(.85, 1.)), .4),
    "monstera": (monstera, .38), "arrow": (lambda p, d: rosette(p, d, leaves("arrow"), 13, .34, 140, .97, .5), .45), "weed": (weeds, .6), "dock": (dock, .6), "hemp": (hand, .5),
    "grass": (lambda p, d: clump(p, d, leaves("ribbon") + leaves("blade"), 90, (.4, .97), 44, .42, .3, (1.05, 1.05, .9)), .6), "tuft": (grass_tuft, .65), "straw": (dry_grass, .85),
    "fig": (creeper, .55), "fan": (fan, .5), "agave": (agave, .5), "aloe": (aloe, .45), "sword": (sword, .4), "ti": (ti, .38), "wrack": (wrack, .3), "strip": (strip, .45), "gutweed": (gutweed, .35),
    "redflower": (hibiscus((.72, .018, .02), (.2, .002, .01)), .6), "pinkflower": (hibiscus((.85, .25, .36), (.5, .01, .05)), .6), "yellowflower": (hibiscus((.88, .5, .03), (.5, .03, .01)), .6),
    "ixora": (lambda p, d: head(p, d, 128, 128, 84, petals((.8, .075, .02), (.8, .2, .03)), 52, 4, 26), .6),
    "redhead": (lambda p, d: head(p, d, 128, 128, 80, petals((.74, .018, .03), (.5, .02, .03)), 30, 5, 38), .6),
    "whitehead": (lambda p, d: head(p, d, 128, 128, 78, petals((.82, .82, .74), (.6, .62, .3)), 17, 5, 42), .6),
    "daisy": (flower("daisy"), .6), "pinwheel": (flower("pinwheel", (1.2, 1.15, 1.)), .55), "puff": (flower("puff"), .8), "striped": (single("striped"), .4),
    "round": (single(sea_grape, wide=1.75), .4), "heart": (single("heart"), .4), "crotonleaf": (single(crotons), .35),
    "beech": (single("beech", .85), .85), "oak": (single("oak", .85), .85), "rust": (single(lambda: sea_grape(1.), wide=1.75), .7),
    "fallen": (lambda p, d: scatter(p, d, leaves("beech") + leaves("oak")[4:], 15, 84, (.8, .75, .7)), .9), "petals": (lambda p, d: scatter(p, d, bracts((.5, .03, .17)), 11, 46), .8),
    "needles": (lambda p, d: scatter(p, d, leaves("straw") + faded("ribbon", (.24, .16, .07), 3), 44, 170, (.75, .68, .65), .16, .35), .9),
}


def draw(name):
    """One cell as its own page. The same name always comes out the same."""
    _, _, wide, high = CELLS[name]
    page = paper(wide * UNIT, high * UNIT)
    PAINT[name][0](page, np.random.default_rng(zlib.crc32(name.encode())))
    return page


def _sunny(rgba):
    """Scans come at very different levels. A cell darker than a leaf in the sun is lifted towards it, so that all plants stand in one light."""
    leaf = rgba[..., 3] > .5
    level = float((rgba[leaf][:, :3] @ (.2126, .7152, .0722)).mean())
    rgba[..., :3] *= np.clip(.112 / max(level, 1e-3), 1, 1.5)


def foliage():
    """All cells on one sheet. Bumps are half its size and hollows a quarter, which is plenty for leaves."""
    import cv2
    rgb, clear = np.ones((SIZE, SIZE, 3), np.uint8), np.zeros((SIZE, SIZE), np.uint8)
    bumps, packed = np.zeros((SIZE // 2, SIZE // 2, 3), np.uint8), np.zeros((SIZE // 4, SIZE // 4, 3), np.uint8)
    byte = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)
    small = lambda a, k: cv2.resize(a, (a.shape[1] // k, a.shape[0] // k), interpolation=cv2.INTER_AREA)
    for name, (left, top, wide, high) in CELLS.items():
        page = draw(name)
        _sunny(page["rgba"])
        at = lambda k: np.s_[top * UNIT // k:(top + high) * UNIT // k, left * UNIT // k:(left + wide) * UNIT // k]
        a = page["rgba"][..., 3]
        rgb[at(1)], clear[at(1)] = byte(eye(spill(page["rgba"]))), byte((a - .5) * 1.5 + .53)
        n = small(spill(np.dstack([page["nrm"], a])), 2)
        bumps[at(2)] = byte(n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-3) * .5 + .5)
        deep = small(1 - (1 - page["deep"]) * a, 4)
        dull = .42 + .56 * PAINT[name][1]                                                      # duller than one leaf is: on a round bush they all face the sun at once
        packed[at(4)] = byte(np.stack([deep, np.full_like(deep, dull), np.zeros_like(deep)], -1))
    save("foliage", rgb / np.float32(255), bumps / np.float32(255), packed / np.float32(255), clear / np.float32(255))


def hedge():
    """Clipped leaves that tile: dark ones deep inside, bright ones at the face."""
    dice, size, rim = np.random.default_rng(8), 1024, 64
    page = paper(size + 2 * rim, size + 2 * rim)
    page["rgba"][:] = (.008, .014, .005, 1)
    page["nrm"][..., 2] = 1
    kinds, count = leaves("leather")[:4] + leaves("oval") + leaves("button")[:2], 4200
    again = lambda v: (0, size) if v < 2 * rim else (0, -size) if v > size - 2 * rim else (0,)      # near an edge, once more over the far one
    for j in range(count):
        x, y, near = *dice.uniform(0, size, 2), j / count
        look = dict(turn=dice.normal(0, 75), long=dice.uniform(38, 58), wide=dice.uniform(.6, 1.05), tilt=dice.normal(0, .32, 2), fold=dice.uniform(.1, .5), flip=dice.random() < .5,
                    tint=(.16 + .95 * near ** 1.6) * dice.uniform(.72, 1.22) * (1 + dice.normal(0, .06, 3)), dark=.6)
        leaf = kinds[dice.integers(len(kinds))]
        for dx, dy in [(dx, dy) for dx in again(x) for dy in again(y)]:
            stamp(page, leaf, x + dx + rim, y + dy + rim, **look)
    inner = np.s_[rim:-rim, rim:-rim]
    deep = page["deep"][inner]
    save("hedge", eye(page["rgba"][inner][..., :3]), page["nrm"][inner] * .5 + .5, np.stack([deep, np.full_like(deep, .8), np.zeros_like(deep)], -1))


SETS = {"foliage": foliage, "hedge": hedge}
