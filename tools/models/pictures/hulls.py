"""What hulls are made of: moulded gelcoat, the paint under the waterline, and the welded side of a ship.

They are nearly plain on purpose. A real hull shows what it is by how unevenly it mirrors the sky, not by marks as large as a door.
"""
import cv2
import numpy as np

from .grime import _noise
from .marine import RUST, _lay, _runs, _slopes
from .tools import eye, save, soften


def _scuffs(size, count, long, lean, dice, thick=1):
    """Thin straight marks, most of them lying down, each of its own strength. They run on over the edges."""
    a = np.zeros((size, size), np.float32)
    for _ in range(count):
        x, y = dice.integers(0, size, 2)
        far, turn = dice.uniform(.15, 1) ** 2 * long, np.radians(dice.normal(0, lean))
        end, much = (int(x + far * np.cos(turn)), int(y + far * np.sin(turn))), float(dice.uniform(.25, 1))
        for dx in (-size, 0, size):
            for dy in (-size, 0, size):
                cv2.line(a, (int(x) + dx, int(y) + dy), (end[0] + dx, end[1] + dy), much, thick, cv2.LINE_AA)
    return np.clip(a, 0, 1)


def gelcoat(size=1024):
    """Four metres of a moulded hull after some years of sun: dull where it has chalked, glossy where it was rubbed, a few scuffs a hand long. To be tinted."""
    dice = np.random.default_rng(401)
    big, mid, fine = _noise(size, size, (120, 150), 1), _noise(size, size, (30, 42), 2), _noise(size, size, (1.3, 1.3), 3)
    run = _noise(size, size, (150, 2.6), 4)                                       # where water comes down her side
    chalk = np.clip((big * .6 + mid * .4 - .52) * 2.4, 0, 1)
    scuff = _scuffs(size, 46, 42, 7, dice)
    c = np.ones((size, size, 3), np.float32) * (.93 + .025 * (big - .5) + .018 * (run - .5) + .012 * (fine - .5))[..., None]
    c *= 1 - chalk[..., None] * np.array([.012, .018, .04], np.float32)           # chalk is a little yellow
    c = _lay(c, (.30, .30, .31), scuff * .28)
    wave = _noise(size, size, (64, 88), 5) * 2.6 + _noise(size, size, (26, 30), 6) * .5          # the mould was never quite fair
    height = wave * .5 + fine * .05 - scuff * .12
    rough = np.clip(.19 + .17 * chalk + .05 * run + .3 * scuff + .03 * (fine - .5), 0, 1)
    save("gelcoat", eye(np.clip(c, 0, 1)), _slopes(height, None, .5), np.stack([np.ones_like(rough), rough, 0 * rough], -1), quality=93)


def antifoul(size=1024):
    """Two and a half metres of bottom paint: dead matt, rolled on, worn thin in places, a film of slime in streaks. To be tinted."""
    dice = np.random.default_rng(402)
    big, mid, fine = _noise(size, size, (90, 130), 11), _noise(size, size, (16, 24), 12), _noise(size, size, (1.6, 1.6), 13)
    roller = _noise(size, size, (4, 70), 14)
    slime = np.clip((_noise(size, size, (60, 7), 15) * .6 + big * .4 - .55) * 2.4, 0, 1)
    thin = np.clip((mid * .7 + fine * .3 - .9) * 12, 0, 1)
    c = np.ones((size, size, 3), np.float32) * (.74 + .1 * (big - .5) + .08 * (mid - .5) + .05 * (roller - .5) + .07 * (fine - .5))[..., None]
    c = _lay(c, (.20, .22, .14), slime * .42)
    c = _lay(c, (.93, .9, .86), thin * .3)
    scrape = _scuffs(size, 16, 130, 10, dice)
    c = _lay(c, (.9, .88, .84), scrape * .3)
    height = roller * .25 + fine * .3 - thin * .5 - scrape * .5
    rough = np.clip(.82 + .1 * (fine - .5) - .25 * slime, 0, 1)
    save("antifoul", eye(np.clip(c, 0, 1)), _slopes(soften(height, .6), None, .8), np.stack([np.ones_like(rough), rough, 0 * rough], -1))


def shipside(size=2048):
    """Twelve metres square of a ship's side: plates 2.4 m high and as long as a lorry, frames every .75 m that show as soft ribs, welds a finger wide,
    squares of newer paint, thin runs of rust a metre long at most. To be tinted."""
    dice = np.random.default_rng(403)
    px = size / 12.
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    wrap = lambda a: (a + size / 2) % size - size / 2
    row = (y * 5 / size).astype(int)
    weld = np.exp(-(wrap(y * 5 % size) / 5 / (.008 * px)) ** 2)
    for k in range(5):
        at = (k * .37 % 1) * size + dice.uniform(-40, 40)
        weld = np.maximum(weld, np.exp(-(wrap(x - at) / (.008 * px)) ** 2) * (row == k))
    weld *= .7 + .3 * _noise(size, size, (1.5, 1.5), 21)
    rib = np.abs(np.sin(np.pi * x * 16 / size)) ** .7 * (.35 + .65 * _noise(size, size, (150, 190), 22))
    knock = sum(np.exp(-(wrap(x - a) ** 2 + wrap(y - b) ** 2) / r ** 2) * r / 60 for a, b, r in zip(*dice.integers(0, size, (2, 7)), dice.uniform(24, 90, 7)))
    newer = np.zeros((size, size), np.float32)
    for _ in range(9):                                                            # painted over from a stage hung over the side
        w, h, a, b = dice.uniform(.5, 2.4) * px, dice.uniform(.35, 1.1) * px, dice.integers(size), dice.integers(size)
        edge = 5 * (_noise(1, size, (0, 30), 30 + _) - .5)
        newer = np.maximum(newer, np.clip((w / 2 - np.abs(wrap(x - a)) + edge.T) / 3, 0, 1) * np.clip((h / 2 - np.abs(wrap(y - b)) + edge) / 3, 0, 1) * dice.uniform(.4, 1))
    start = np.clip((_noise(size, size, (2, 2), 23) * .55 + _noise(size, size, (40, 50), 24) * .45 - .94 + .1 * weld) * 16, 0, 1) * (1 - newer)
    hot = np.argwhere(start > .75)
    rusty = _runs((size, size), hot[dice.integers(0, len(hot), 60)], int(1. * px), 1.3, dice)
    wash = _noise(size, size, (260, 4), 25)
    scrape = _scuffs(size, 26, 260, 4, dice, 2)
    fine = _noise(size, size, (1.4, 1.4), 26)
    tone = .84 + .05 * (wash - .5) + .05 * (_noise(size, size, (200, 260), 27) - .5) + .03 * (fine - .5) + .04 * newer
    c = np.ones((size, size, 3), np.float32) * tone[..., None]
    c = _lay(c, (.25, .24, .23), scrape * .16 + weld * .05)
    c = _lay(c, RUST * 1.3, np.clip(start * .8 + rusty * .42, 0, 1))
    height = weld * 1.5 - rib * 7. - knock * 8 + newer * .25 + fine * .1
    rough = np.clip(.42 + .1 * wash - .1 * newer + .4 * start + .14 * scrape, 0, 1)
    save("shipside", eye(np.clip(c, 0, 1)), _slopes(soften(height, .8), None, .45), np.stack([1 - .2 * weld, rough, 0 * weld], -1))


SETS = {"gelcoat": gelcoat, "antifoul": antifoul, "shipside": shipside}
