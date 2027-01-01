"""One picture of sixteen cloths, for washing, curtains, cushions, rugs, sacks, tarpaulins and flags. parts/cloth.py knows where each one is.

Four rows of four cells. Those that repeat hold one tile with a few pixels of itself round the edge, so a cloth can run over it
again and again. Near-white ones are for tinting; the rest have their colours in them, a little gone in the sun.
"""
import math

import numpy as np

from .tools import eye, light, neutral, one, save, soften

CELL, EDGE, TILE = 512, 8, 496
BIG = TILE * 2          # drawn twice as large, then made smaller
CREAM, NAVY, FADED_RED = (232, 225, 207), (62, 75, 103), (178, 78, 68)


# drawing ------------------------------------------------------------------------------------------------------

def _sheet(colour):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (BIG, BIG), tuple(int(v) for v in colour))
    return img, ImageDraw.Draw(img)


def _done(img, gone=0.):
    """Half the size, with some of its colour gone: cloth dries in the sun."""
    return np.asarray(img.reduce(2), np.float32) / 255 * (1 - gone) + np.array((.84, .81, .74), np.float32) * gone


def _stamp(draw, shapes, x, y, turn, size):
    """Draws shapes (outline, colour) at a spot, and again wherever they run over an edge, so the tile repeats."""
    c, s = math.cos(turn) * size, math.sin(turn) * size
    for dx in (-BIG, 0, BIG):
        for dy in (-BIG, 0, BIG):
            if -size * 1.3 < x + dx < BIG + size * 1.3 and -size * 1.3 < y + dy < BIG + size * 1.3:
                for outline, colour in shapes:
                    p = np.asarray(outline, float)
                    q = np.stack([x + dx + p[:, 0] * c - p[:, 1] * s, y + dy + p[:, 0] * s + p[:, 1] * c], -1)
                    draw.polygon([tuple(v) for v in q], fill=tuple(int(v) for v in colour))


def _scatter(dice, across, jitter=.3):
    """Spots spread evenly but not in rows."""
    step = BIG / across
    spots = [((i + .5 + (j % 2) * .5 + dice.uniform(-jitter, jitter)) * step, (j + .5 + dice.uniform(-jitter, jitter)) * step) for j in range(across) for i in range(across)]
    return [spots[k] for k in dice.permutation(len(spots))]


def _blade(long, wide, bend=0., steps=8):
    """A leaf from 0, 0 along x."""
    t = np.linspace(0, 1, steps + 1)
    half = wide * np.sin(np.pi * t ** .8)
    mid = bend * t * t
    return np.concatenate([np.stack([t * long, mid + half], -1), np.stack([t * long, mid - half], -1)[::-1]])


def _spun(p, a, x=0., y=0.):
    c, s = math.cos(a), math.sin(a)
    return np.stack([x + p[:, 0] * c - p[:, 1] * s, y + p[:, 0] * s + p[:, 1] * c], -1)


def _grey(v):
    return (255 * v,) * 3


def _hibiscus(dark, pale, white):
    """Five ruffled petals with veins, and the long stamen."""
    out, t = [], np.linspace(-1, 1, 17)
    for k in range(5):
        a = 2 * math.pi * k / 5
        r = np.cos(t * 1.2) ** .4 * (1 + .045 * np.sin(t * 13 + k))
        edge = np.stack([r * np.cos(a + t * .7), r * np.sin(a + t * .7)], -1)
        out += [(np.concatenate([[(0, 0)], edge * 1.04]), dark), (np.concatenate([[(0, 0)], edge]), white)]
        out += [(_spun(_blade(.74 - .2 * abs(v), .014), a + v * .42), pale) for v in (-1, -.5, 0, .5, 1)]
    out += [(_spun(_blade(.42, .07), 2 * math.pi * k / 5), dark) for k in range(5)]
    stamen = _blade(.95, .035, .25)
    return out + [(stamen, white)] + [(_blade(.07, .04) + (.62 + .07 * k, .1 + .035 * k + .05 * (-1) ** k), white) for k in range(6)]


def _frond(colour, rib, pairs=15, wide=.021):
    """A palm leaf: a bent rib with narrow leaflets either side, gaps between them."""
    out = []
    for k in range(pairs):
        t = .1 + .88 * k / pairs
        for s in (-1, 1):
            leaflet = _blade(.62 * math.sin(math.pi * (t * .8 + .16)) + .08, wide, -.05 * s)
            out.append((_spun(leaflet, s * (1.2 - .75 * t) + .36 * t, t, .18 * t * t), colour))
    return out + [(_blade(1.02, .012, .18), rib)]


def _monstera(colour, rib):
    """A split leaf: a heart with bites out of its sides."""
    a = np.linspace(-math.pi, math.pi, 97)
    r = .62 * (1.05 + .5 * np.cos(a) + .12 * np.cos(2 * a))
    bite = np.clip(np.sin(a * 7.5 * np.sign(a) + .5), 0, 1) ** 6 * np.clip(np.abs(a) * 1.4 - .35, 0, 1) * (np.abs(a) < 2.7)
    r = r * (1 - .55 * bite)
    return [(np.stack([r * np.cos(a) + .3, r * np.sin(a)], -1), colour), (_blade(1.15, .018), rib)] + [(_spun(_blade(.5, .01), s * v), rib) for v in (.5, .95, 1.5) for s in (-1, 1)]


# the cloths ---------------------------------------------------------------------------------------------------

def _aloha():
    """Big pale flowers and leaves on a darker ground: tint it and it makes a shirt of any colour."""
    dice = np.random.default_rng(11)
    img, draw = _sheet(_grey(.40))
    for x, y in _scatter(dice, 4, .2):
        _stamp(draw, _monstera(_grey(.56), _grey(.44)) if dice.random() < .45 else _frond(_grey(.60), _grey(.48)), x, y, dice.uniform(0, 6.3), dice.uniform(150, 200))
    for x, y in _scatter(dice, 3, .18):
        _stamp(draw, _hibiscus(_grey(.34), _grey(.74), _grey(.95)), x, y, dice.uniform(0, 6.3), dice.uniform(88, 128))
    return _done(img, .08)


def _palms():
    """Darker fronds on a pale ground, for tinting."""
    dice = np.random.default_rng(5)
    img, draw = _sheet(_grey(.95))
    for shade, across, size in ((.72, 3, 330), (.46, 2, 420)):
        for x, y in _scatter(dice, across, .2):
            _stamp(draw, _frond(_grey(shade), _grey(shade * .8), 12, .019), x, y, dice.uniform(0, 6.3), dice.uniform(.85, 1.1) * size)
    return _done(img, .08)


def _rose(dice):
    """A full-blown rose: petals wrapped round each other."""
    tones = [(150, 62, 74), (196, 104, 108), (214, 138, 134), (176, 82, 92), (226, 164, 154)]
    out, a = [], np.linspace(0, 2 * math.pi, 15)[:-1]
    for k in range(11):
        r, turn = .95 - .082 * k, k * 2.4 + dice.uniform(0, .5)
        ring = np.stack([np.cos(a) * r * (1 + .05 * np.sin(5 * a + k)), np.sin(a) * r * .86], -1)
        out.append((_spun(ring, turn, .07 * math.cos(turn) * (k > 0), .07 * math.sin(turn) * (k > 0)), tones[(k * 2 + k // 3) % 5]))
    return out


def _chintz():
    """Cabbage roses on cream, as on a grandmother's curtains."""
    dice = np.random.default_rng(23)
    img, draw = _sheet((233, 224, 200))
    for x, y in _scatter(dice, 4, .2):
        for k in range(5):
            _stamp(draw, [(_blade(1., .2, .1), (112, 132, 92)), (_blade(.95, .012, .09), (160, 172, 130))], x, y, dice.uniform(0, 6.3), dice.uniform(62, 120))
        _stamp(draw, _rose(dice), x, y, dice.uniform(0, 6.3), dice.uniform(46, 74))
    for x, y in _scatter(dice, 9, .4):
        _stamp(draw, _daisy((110, 130, 168), (226, 206, 130), 5), x, y, dice.uniform(0, 6.3), dice.uniform(10, 15))
    return _done(img, .2)


def _daisy(petal, middle, count=6):
    a = np.linspace(0, 2 * math.pi, 9)[:-1]
    dot = np.stack([np.cos(a), np.sin(a)], -1)
    return [(_spun(dot * (.5, .34) + (.55, 0), 2 * math.pi * k / count), petal) for k in range(count)] + [(dot * .3, middle)]


def _ditsy():
    """Small flowers of several colours on white."""
    dice = np.random.default_rng(31)
    img, draw = _sheet((240, 236, 226))
    petals = [(186, 76, 74), (78, 112, 156), (222, 172, 72), (206, 122, 136), (116, 150, 130)]
    for x, y in _scatter(dice, 11, .25):
        turn = dice.uniform(0, 6.3)
        _stamp(draw, [(_spun(_blade(1., .2), s), (128, 150, 108)) for s in (-.5, .6)], x, y, turn, dice.uniform(28, 40))
        _stamp(draw, _daisy(petals[dice.integers(5)], (236, 204, 110), 5), x, y, turn, dice.uniform(19, 31))
    return _done(img, .2)


def _check(colour, pairs=8):
    """Gingham: white, half and full."""
    k = (np.arange(TILE) * pairs * 2 // TILE) % 2
    how = (k[:, None] + k[None]) / 2.
    return np.array(CREAM, np.float32) / 255 * (1 - how[..., None]) + np.array(colour, np.float32) / 255 * how[..., None] * .9 + .07 * how[..., None]


def _scan(name, size=TILE, fade=.25):
    """A scanned cloth with some of its colour gone."""
    from PIL import Image
    c = one(name, "Color", size)
    grey = c.mean(-1, keepdims=True)
    return np.asarray(Image.fromarray((np.clip((c * (1 - fade) + grey * fade) * .92 + .05, 0, 1) * 255).astype(np.uint8))) / 255.


def _tarp():
    """Woven plastic that has been folded small: pale lines along the folds."""
    at = np.abs(np.modf(np.arange(TILE) / TILE * 3 + .5)[0] - .5) * TILE / 3
    line = np.exp(-(at / 2.2) ** 2)
    fold = np.maximum(line[:, None], line[None])
    worn = soften(np.random.default_rng(3).random((TILE, TILE)).astype(np.float32), 5)
    worn = (worn - worn.min()) / np.ptp(worn)
    c = .80 + .05 * (worn - .5) + .14 * fold * (.4 + worn)
    return np.repeat(c[..., None], 3, -1), fold * .8 + .1 * worn


def _kilim(size=CELL):
    """A quarter of a flat-woven rug, its middle at the left bottom corner: stepped diamonds inside a border."""
    colours = np.array([(150, 62, 46), (226, 210, 176), (46, 60, 86), (196, 140, 66), (104, 50, 44), (88, 116, 112)], np.float32) / 255
    knots = 64
    y, x = np.mgrid[0:knots, 0:knots] + .5
    far = (x / knots * 1.25 + (knots - y) / knots * 1.25) * 9
    pick = np.array([1, 2, 0, 3, 0, 2, 1, 0, 5, 3, 2, 0, 4, 0, 1, 2, 3, 0, 0, 5, 1, 0, 0, 0])[np.minimum(far.astype(int), 23)]
    edge = np.maximum(x, knots - y)
    tooth = np.where((x + y) % 8 < 4, 1, 2)
    for low, what in ((48, 4), (50, tooth), (55, 1), (56, 3), (60, 2)):
        pick = np.where(edge > low, what, pick)
    step = size // knots
    c = np.repeat(np.repeat(colours[pick], step, 0), step, 1)
    thread = .93 + .1 * np.random.default_rng(8).random((size // 4, 1, 1)).repeat(4, 0) * np.ones((1, size, 1))
    return np.clip(c * thread * .86 + .09, 0, 1)


def _ragrug():
    """Strips of old clothes woven side by side."""
    dice = np.random.default_rng(17)
    colours = np.array([(182, 78, 66), (66, 92, 128), (228, 218, 196), (206, 164, 84), (108, 138, 120), (214, 150, 140), (80, 74, 82)], np.float32) / 255
    rows = np.repeat(dice.integers(0, 7, 62), 8)
    c = colours[rows][:, None].repeat(TILE, 1)
    mix = np.repeat(np.repeat(dice.random((62, 31)), 8, 0), 16, 1)[:TILE, :TILE]
    other = colours[dice.integers(0, 7, 62)][np.arange(TILE) // 8][:, None]
    return np.clip(np.where(mix[..., None] > .72, other, c) * (.86 + .14 * np.sin(np.arange(TILE) * 2 * math.pi / 8)[:, None, None] ** 2) * .86 + .09, 0, 1)


def _quilt():
    """Patchwork: pinwheels of scraps, each square quilted down."""
    dice, n = np.random.default_rng(29), 8
    colours = np.array([(182, 84, 74), (88, 118, 152), (232, 222, 200), (212, 172, 96), (126, 152, 124), (216, 160, 154), (232, 222, 200)], np.float32) / 255
    y, x = np.mgrid[0:TILE, 0:TILE] * n / TILE
    i, j = y.astype(int), x.astype(int)
    fy, fx = y - i, x - j
    half = np.where((i + j) % 2, fx > fy, fx + fy > 1).astype(int)
    scraps = dice.integers(0, 7, (n // 2, n // 2, 2))
    return (colours[scraps[i // 2, j // 2, half]] * .84 + .13) * (.94 + .06 * one("Fabric048", "Color", TILE).mean(-1, keepdims=True))


# clothes and flags: laid out whole ----------------------------------------------------------------------------

def _lines(size, strokes):
    """Seams and hems: dark lines given as (points from 0 to 1, width), softened a little."""
    from PIL import Image, ImageDraw
    img = Image.new("L", (size * 2, size * 2), 0)
    draw = ImageDraw.Draw(img)
    for points, wide in strokes:
        draw.line([(x * size * 2, y * size * 2) for x, y in points], fill=255, width=wide, joint="curve")
    return np.asarray(img.reduce(2), np.float32) / 255


def _tee():
    """A T-shirt: 92 cm across the sleeves, its shoulders at the top."""
    t = np.linspace(0, math.pi, 13)
    neck = [[(.5 - r * math.cos(a), d * math.sin(a)) for a in t] for r, d in ((.105, .085), (.125, .115))]
    sides = [[(.5 + s * .285, .0), (.5 + s * .27, .12), (.5 + s * .285, .27)] for s in (-1, 1)]
    cuffs = [[(.5 + s * .44, -.02), (.5 + s * .43, .3)] for s in (-1, 1)]
    seams = _lines(CELL, [(p, 4) for p in neck + sides + cuffs] + [([(0, .775), (1, .775)], 4)])
    return np.clip(_wrap(neutral(one("Fabric001", "Color", TILE), .86, flat=.3)) * (1 - .32 * seams[..., None]), 0, 1), seams


def _jeans():
    """Trousers: the left leg in the left half, waist at the top, 1.08 m from top to hem. Real denim, its blue mostly taken out, worn pale down the middle of each leg."""
    from PIL import Image
    scan = neutral(one("denim_fabric", "Color", CELL), .62, 1.1, flat=.4, hue=.35)[:, int(CELL * .46):int(CELL * .94)]
    half = np.asarray(Image.fromarray((scan * 255).astype(np.uint8)).resize((CELL // 2, CELL), Image.LANCZOS), np.float32) / 255
    across, down = np.linspace(0, 1, CELL // 2), np.linspace(0, 1, CELL)[:, None]
    worn = np.exp(-((across - .5) / .2) ** 2) * (np.exp(-((down - .28) / .16) ** 2) + .8 * np.exp(-((down - .55) / .07) ** 2))
    half = half * (.94 + .13 * worn[..., None])
    c = np.concatenate([half, half[:, ::-1]], 1)
    pocket = [[(.5 + s * .46, .11), (.5 + s * .36, .12), (.5 + s * .26, .045)] for s in (-1, 1)]
    strokes = [(p, 4) for p in pocket] + [([(0, .042), (1, .042)], 5), ([(.5, 0), (.5, 1)], 6), ([(.53, .04), (.53, .17), (.5, .2)], 3), ([(0, .965), (1, .965)], 4)]
    strokes += [([(x, 0), (x, .045)], 14) for x in (.12, .32, .68, .88)] + [([(x, 0), (x, 1)], 5) for x in (.015, .985)]
    seams = _lines(CELL, strokes)
    thread = np.array((.83, .66, .42), np.float32)
    return np.clip(c * (1 - .5 * seams[..., None]) + thread * .2 * seams[..., None], 0, 1), seams


def _flags():
    """The stars and stripes along the top; below it the islands' sun, the jolly roger and the diver's flag."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (CELL * 2, CELL * 2), CREAM)
    draw = ImageDraw.Draw(img)
    for k in range(0, 13, 2):
        draw.rectangle((0, k * 512 / 13, 1024, (k + 1) * 512 / 13), fill=FADED_RED)
    draw.rectangle((0, 0, 410, 7 * 512 / 13), fill=NAVY)
    for row in range(9):
        for k in range(6 - row % 2):
            _star(draw, 34 + (k + .5 * (row % 2)) * 68, 30.6 * (row + .5) + 1, 12)
    for paint, x, slot, wide in ((_sun_flag, 0, 416, 768), (_skull_flag, 416, 352, 768), (_dive_flag, 768, 256, 640)):
        small = Image.new("RGB", (wide, 512))                       # drawn in its true shape, then squeezed into its slot
        paint(ImageDraw.Draw(small), wide)
        img.paste(small.resize((slot, 512), Image.LANCZOS), (x, 512))
    return np.asarray(img.reduce(2), np.float32) / 255


def _star(draw, x, y, r):
    draw.polygon([(x + (r if k % 2 == 0 else r * .4) * math.sin(math.pi * k / 5), y - (r if k % 2 == 0 else r * .4) * math.cos(math.pi * k / 5)) for k in range(10)], fill=CREAM)


def _sun_flag(draw, w):
    """Aqua over sand with a rising sun."""
    gold, mid, low = (222, 170, 66), w / 2, 318
    draw.rectangle((0, 0, w, 512), fill=(74, 142, 146)), draw.rectangle((0, low, w, 512), fill=(226, 206, 160))
    for k in range(11):
        a = math.pi * (k + .5) / 11
        draw.polygon([(mid + r * math.cos(a + d), low - r * math.sin(a + d)) for r, d in ((140, -.075), (244, 0), (140, .075))], fill=gold)
    draw.pieslice((mid - 120, low - 120, mid + 120, low + 120), 180, 360, fill=gold)
    for k in range(3):
        draw.rectangle((0, low + 34 + k * 56, w, low + 50 + k * 56), fill=(74, 142, 146))


def _skull_flag(draw, w):
    black, bone, mx, my = (38, 37, 40), (222, 216, 202), w / 2, 190
    draw.rectangle((0, 0, w, 512), fill=black)
    for s in (-1, 1):
        draw.line([(mx - s * 190, my + 70), (mx + s * 190, my + 240)], fill=bone, width=32)
        for end, high in ((-190, 70), (190, 240)):
            for dx, dy in ((0, -20), (s * 6, 22)):
                draw.ellipse((mx + s * end + dx - 24, my + high + dy - 24, mx + s * end + dx + 24, my + high + dy + 24), fill=bone)
    draw.ellipse((mx - 112, my - 138, mx + 112, my + 76), fill=bone), draw.rounded_rectangle((mx - 64, my + 24, mx + 64, my + 128), 20, fill=bone)
    for s in (-1, 1):
        draw.ellipse((mx + s * 49 - 33, my - 52, mx + s * 49 + 33, my + 18), fill=black)
    draw.polygon([(mx, my + 20), (mx - 17, my + 52), (mx + 17, my + 52)], fill=black)
    for k in (-1, 0, 1):
        draw.rectangle((mx + k * 31 - 3, my + 82, mx + k * 31 + 3, my + 128), fill=black)


def _dive_flag(draw, w):
    draw.rectangle((0, 0, w, 512), fill=FADED_RED)
    draw.polygon([(0, 0), (w * .19, 0), (w, 512 * .76), (w, 512), (w * .81, 512), (0, 512 * .24)], fill=CREAM)


# putting them together ----------------------------------------------------------------------------------------

def _wrap(tile):
    """A tile with a little of itself round the edge: a whole cell."""
    return np.pad(tile, ((EDGE, EDGE), (EDGE, EDGE)) + ((0, 0),) * (tile.ndim - 2), mode="wrap")


def _slopes(height, strength):
    dx = np.roll(height, -1, 1) - np.roll(height, 1, 1)
    dy = np.roll(height, 1, 0) - np.roll(height, -1, 0)
    return np.stack([-dx * strength, -dy * strength], -1)


def _crumple(turn, how=2.2):
    """Creases from a scan, moved along so that no two cloths share them."""
    n = one("denmin_fabric_02", "NormalGL", TILE)[..., :2] - .5
    return np.roll(n - n.mean((0, 1)), (turn * 131, turn * 217), (0, 1)) * how


def cloths():
    """Names in order: see CELLS in parts/cloth.py."""
    tarp, folds = _tarp()
    tee, tee_seams = _tee()
    jeans, jean_seams = _jeans()
    wrapped = {0: neutral(one("Fabric001", "Color", TILE), .86, flat=.4), 3: _aloha(), 4: _palms(), 5: _chintz(), 6: _ditsy(), 7: _check((178, 62, 54)), 8: _check((70, 106, 142)),
               9: _scan("Fabric080"), 10: neutral(one("hessian_230", "Color", TILE), .66, 1.2, hue=.3), 11: tarp, 13: _ragrug(), 14: _quilt()}
    cells = {**{k: _wrap(v) for k, v in wrapped.items()}, 1: tee, 2: jeans, 12: _kilim(), 15: _flags()}
    size = CELL * 4
    colour, slope = np.zeros((size, size, 3), np.float32), np.zeros((size, size, 2), np.float32)
    rough = np.full((4, 4), .92, np.float32)
    rough[2, 3] = .5          # the tarpaulin is plastic
    fine = {10: (one("hessian_230", "NormalGL", TILE)[..., :2] - .5) * 2.5, 11: _slopes(folds, 2.) + _crumple(11, 1.2), 14: (one("Fabric048", "NormalGL", TILE)[..., :2] - .5) * 1.6}
    rows = _slopes(np.sin(np.arange(CELL) * 2 * math.pi / 8)[:, None].repeat(CELL, 1).astype(np.float32), .22)
    whole = {1: _slopes(tee_seams, .8), 2: _slopes(jean_seams, 1.2), 12: rows, 13: rows}
    for k in range(16):
        y, x = k // 4 * CELL, k % 4 * CELL
        colour[y:y + CELL, x:x + CELL] = cells[k]
        slope[y:y + CELL, x:x + CELL] = _wrap(fine.get(k, _crumple(k))) + whole.get(k, 0)
    flat = np.stack([slope[..., 0], slope[..., 1], np.ones((size, size), np.float32)], -1)
    flat /= np.linalg.norm(flat, axis=-1, keepdims=True)
    dust = soften(np.random.default_rng(2).random((size, size)).astype(np.float32), 2)
    colour = eye(light(np.clip(colour, 0, 1)) * (1 + .5 * (dust - .5))[..., None])
    mats = np.stack([np.ones((4, 4)), rough, np.zeros((4, 4))], -1).repeat(16, 0).repeat(16, 1)
    save("cloths", colour, flat * .5 + .5, mats)


SETS = {"cloths": cloths}
