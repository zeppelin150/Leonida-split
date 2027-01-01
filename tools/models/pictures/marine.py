"""Four sets for things in the sea: planked hulls, welded plating, teak decks, and what grows between high and low water."""
import numpy as np

from .fine import bumps
from .grime import _noise
from .tools import eye, light, neutral, one, save, soften

RUST = np.array([.30, .125, .045], np.float32)          # as light, not as seen


def _lay(c, colour, how):
    return c * (1 - how[..., None]) + np.asarray(colour, np.float32) * how[..., None]


def _slopes(height, scan, strength):
    """Bumps of our own on top of a scan's."""
    n = bumps(height, strength)
    if scan is not None:
        n[..., :2] = np.clip(n[..., :2] + scan[..., :2] - .5, 0, 1)
    return n


def _runs(shape, spots, long, wide, dice):
    """Thin runs down from each spot, as (row, column)."""
    h, w = shape
    a = np.zeros(shape, np.float32)
    for y, x in spots:
        down = int(dice.uniform(.35, 1) * long)
        rows = np.arange(down)
        sway = np.cumsum(dice.normal(0, .12, down))
        for off in range(-int(wide * 3), int(wide * 3) + 1):
            a[(y + rows) % h, (x + off + sway).astype(int) % w] += np.exp(-(off / wide) ** 2) * (1 - rows / down) ** 1.3
    return np.clip(a, 0, 1)


def strakes(size=1024, rows=8):
    """Old painted hull planking, eight strakes to the picture: seams, a few butts, bungs, cracks along the grain. To be tinted."""
    dice, wide = np.random.default_rng(31), size // rows
    scan, n = light(neutral(one("PaintedWood008A", "Color", size), contrast=1.1)), one("PaintedWood008A", "NormalGL", size)
    shift = dice.integers(0, size, rows)
    scan, n = (np.concatenate([np.roll(a, s, 1)[k * wide:(k + 1) * wide] for k, s in enumerate(shift)]) for a in (scan, n))
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    bend = (_noise(1, size, (0, 40), 5) - .5) * 3
    d = np.abs((y + bend + wide / 2) % wide - wide / 2)
    seam = np.exp(-(d / 2.1) ** 2) * (.45 + .55 * _noise(size, size, (3, 26), 6))
    near = np.exp(-d / 15)
    grain = _noise(size, size, (.8, 26), 7)
    crack = np.clip((grain - .94 + .07 * near) * 30, 0, 1)
    gone = np.clip((_noise(size, size, (2.2, 16), 8) - .99 + .13 * near) * 26, 0, 1)
    which, bung, spots = (y // wide).astype(int), np.zeros((size, size), np.float32), []
    for k in range(rows):
        at = int(dice.integers(size))
        if k in (1, 4, 6):                                                # most strakes run on without a joint, or she looks built of blocks
            seam = np.maximum(seam, .8 * np.exp(-(((x - at + size / 2) % size - size / 2) / 1.5) ** 2) * (which == k))
        for frame in range(4):
            for part in (.24, .76):
                cx, cy = int((frame + .5) * size / 4 + dice.normal(0, 5)), int((k + part) * wide + dice.normal(0, 3))
                far = np.hypot((x - cx + size / 2) % size - size / 2, y - cy)
                bung = np.maximum(bung, np.exp(-((far - 4.2) / 1.5) ** 2) * dice.uniform(.25, .9))
                if dice.random() < .3:
                    spots.append((cy, cx))
    tone = dice.uniform(.9, 1.04, rows).astype(np.float32)[which]
    c = scan * (tone * (.93 + .1 * _noise(size, size, (30, 90), 9)))[..., None]
    c = _lay(c, (.34, .30, .25), gone * .75)
    c = _lay(c, (.07, .06, .05), np.clip(seam * .85 + crack * .5 + bung * .35, 0, .9))
    c = _lay(c, RUST * 1.5, _runs((size, size), spots, 90, 1.8, dice) * .45)
    height = -seam * 1.9 - crack * .5 - bung * .6 - gone * .45 - .9 * (1 - np.sin(np.pi * ((y + .5) % wide) / wide)) ** 3
    rough = np.clip(.56 + .25 * gone + .2 * seam + .12 * crack + .1 * (_noise(size, size, (9, 40), 10) - .5), 0, 1)
    save("strakes", eye(np.clip(c, 0, 1)), _slopes(soften(height, .6), n, 1.1), np.stack([1 - .6 * seam, rough, 0 * seam], -1))


def plates(size=1024):
    """Six metres square of painted ship's side: welds, plating dished between its frames, knocks, rust where it starts. To be tinted."""
    dice = np.random.default_rng(12)
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    wrap = lambda a: (a + size / 2) % size - size / 2
    row = (y * 3 / size).astype(int)
    weld = np.exp(-(wrap(y * 3 % size) / 3 / 2.3) ** 2)
    for k in range(3):
        for at in (dice.integers(size // 2), dice.integers(size // 2) + size // 2):
            weld = np.maximum(weld, np.exp(-(wrap(x - at) / 2.3) ** 2) * (row == k))
    weld *= .7 + .3 * _noise(size, size, (1.3, 1.3), 1)
    dish = np.sin(np.pi * x * 8 / size) ** 2 * np.sin(np.pi * y * 6 / size) ** 2 * (.25 + _noise(size, size, (70, 50), 2))
    knock = sum(np.exp(-(wrap(x - a) ** 2 + wrap(y - b) ** 2) / r ** 2) * r / 40 for a, b, r in zip(*dice.integers(0, size, (2, 9)), dice.uniform(14, 46, 9)))
    worn = _noise(size, size, (3, 3), 3) * .6 + _noise(size, size, (22, 22), 4) * .4
    spot = np.clip((worn - .93 + .12 * weld) * 14, 0, 1)
    rub = np.clip((_noise(size, size, (1., 60), 5) - .96) * 22, 0, 1) * _noise(size, size, (60, 120), 6)
    streak = _noise(size, size, (160, 2.5), 7)
    c = light(neutral(one("Metal039", "Color", size), contrast=.16)) * (.8 + .17 * streak + .09 * _noise(size, size, (60, 60), 8))[..., None]
    c = _lay(c, (.22, .21, .2), rub * .35 + weld * .1)
    hot = np.argwhere(spot > .8)
    runs = _runs((size, size), hot[dice.integers(0, len(hot), 46)], 130, 1.6, dice)
    c = _lay(c, RUST * 1.35, np.clip(spot * .85 + runs * .5, 0, 1))
    height = weld * 2.2 - dish * 8 - knock * 9 - spot * .8
    save("plates", eye(np.clip(c, 0, 1)), _slopes(soften(height, .8), None, .45),
         np.stack([1 - .25 * weld, np.clip(.5 + .4 * spot + .14 * streak, 0, 1), 0 * weld], -1))


def teak(size=512, rows=12):
    """A yacht's deck, .8 m square: narrow teak strips gone a little grey, black rubber in the seams."""
    dice, wide = np.random.default_rng(8), size / rows
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    which = (y // wide).astype(int)
    off = np.abs((y + wide / 2) % wide - wide / 2)
    for k in range(0, rows, 2):                                                    # every other strip ends somewhere
        off = np.where(which == k, np.minimum(off, np.abs((x - dice.integers(size) + size / 2) % size - size / 2)), off)
    seam = np.clip(2.6 - off, 0, 1)
    tone, grey = (dice.uniform(*v, rows).astype(np.float32)[which] for v in ((.84, 1.12), (.2, .75)))
    grain = np.concatenate([np.roll(_noise(size, size, (.9, 40), 60 + k % 3), int(dice.integers(size)), 1)[int(k * wide):int((k + 1) * wide) + 1] for k in range(rows)])[:size]
    c = np.array([.47, .30, .165], np.float32) * (1 - grey[..., None]) + np.array([.43, .36, .28], np.float32) * grey[..., None]
    c = c * (tone * (.76 + .36 * grain) * (.9 + .2 * _noise(size, size, (40, 60), 63)))[..., None]
    c = _lay(c, (.018, .018, .02), seam * .96)
    height = -seam * .9 - .3 * np.clip(5 - off, 0, 3) / 3 + grain * .12
    save("teak", eye(np.clip(c, 0, 1)), _slopes(soften(height, .6), None, 1.), np.stack([1 - .4 * seam, np.clip(.66 + .12 * grain + .1 * seam, 0, 1), 0 * seam], -1))


def _barnacles(size, dice, height, shell):
    """Little cones with a hole in the top, thickest in the middle of the band."""
    crowd = _noise(size, size, (26, 26), 41)
    for _ in range(5200):
        cy, cx, r = int(dice.normal(.56, .15) * size), int(dice.integers(size)), dice.uniform(2.6, 6.8)
        if not 8 < cy < size - 8 or crowd[cy, cx] < .36 + .5 * abs(cy / size - .56):
            continue
        k = int(r + 2)
        yy, xx = np.arange(cy - k, cy + k + 1), np.arange(cx - k, cx + k + 1)
        far = np.hypot(*np.meshgrid(yy - cy, xx - cx, indexing="ij")) / r
        up = np.clip((1 - far) * 1.9, 0, 1) - .85 * (far < .3)
        here = np.ix_(yy, xx % size)
        over = up > height[here]
        height[here] = np.where(over | (far < .3), up, height[here])
        shell[here] = np.where(far < .95, np.where(far < .3, .12, dice.uniform(.55, 1.)), shell[here])


def tide(size=1024):
    """What the sea leaves on a pile, two metres round and a metre and a half high: weed, then barnacles, then black slime with a ragged top."""
    dice = np.random.default_rng(77)
    up = np.linspace(1, 0, size, dtype=np.float32)[:, None] * np.ones((1, size), np.float32)
    edge = .76 + .08 * (_noise(1, size, (0, 60), 21) - .5) + .08 * (_noise(1, size, (0, 9), 22) - .5)
    lump, fine = _noise(size, size, (9, 9), 23), _noise(size, size, (1.6, 1.6), 24)
    film = np.clip((edge + .16 - up) / .22, 0, 1)
    patchy = .5 * lump + .3 * _noise(size, size, (16, 5), 28) + .2 * fine
    clear = np.clip((film * 1.5 - patchy) * 3.2, 0, 1) * np.clip(.3 + .9 * film, 0, 1)
    black, green, brown = (np.array(v, np.float32) for v in ((.016, .018, .013), (.040, .060, .018), (.050, .042, .020)))
    c = _lay(np.broadcast_to(black, (size, size, 3)), green, np.clip((_noise(size, size, (16, 9), 25) - .45) * 2.2, 0, 1) * np.clip((.86 - up) * 4, 0, 1))
    c = _lay(c, (.13, .125, .095), np.clip((lump - .72) * 3, 0, 1) * np.clip((up - .45) * 5, 0, 1) * .5)
    strand = _noise(size, size, (40, 2.2), 26)
    weedy = np.clip((.36 + .14 * (_noise(1, size, (0, 30), 27) - .5) - up) * 9, 0, 1)
    c = _lay(c, brown + (green * 1.3 - brown) * strand[..., None] ** 2, weedy)
    height, shell = lump * .25 + fine * .12, np.zeros((size, size), np.float32)
    _barnacles(size, dice, height, shell)
    shell *= 1 - .8 * weedy
    pale = np.array([.34, .31, .245], np.float32) * (.45 + .55 * shell[..., None]) * (.75 + .5 * fine[..., None])
    c = np.where(shell[..., None] > .05, _lay(c, 0, 0 * up) * .25 + pale * .75, c) * (.7 + .6 * fine[..., None])
    height += weedy * strand * 1.2
    rough = np.clip(.42 + .45 * np.clip(up * 1.3 - .2, 0, 1) + .2 * (shell > .05), 0, 1)
    save("tide", eye(np.clip(c, 0, 1)), _slopes(soften(height, .7), None, 1.5), np.stack([.65 + .35 * np.clip(height, 0, 1), rough, 0 * up], -1), clear)


SETS = {"strakes": strakes, "plates": plates, "teak": teak, "tide": tide}
