"""Sets we draw ourselves, or half ourselves: pool water, insect screen and hand-made clay tiles."""
import numpy as np

from .tools import EYE, eye, light, one, packed, save, soften, spread

TURN = 2 * np.pi


def _swell(size, seed=5, count=26):
    """Crossing waves that fit the picture a whole number of times, so it tiles. Heights from 0 to 1."""
    dice = np.random.default_rng(seed)
    y, x = np.mgrid[0:1:size * 1j, 0:1:size * 1j].astype(np.float32)
    h = np.zeros((size, size), np.float32)
    for _ in range(count):
        a, b = dice.integers(-9, 10, 2)
        if a or b:
            h += np.sin(TURN * (a * x + b * y + dice.random()) + .9 * np.sin(TURN * (b * x - a * y) / max(abs(a), abs(b)) * 2)) / np.hypot(a, b) ** .9
    return (h - h.min()) / np.ptp(h)


def bumps(h, strength):
    """Heights to a picture of slopes, wrapping round the edges."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * strength
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def ripple(size=1024):
    """Water in a pool or a fountain: light gathers in a net of bright lines, and the tint comes from the model."""
    h = _swell(size)
    net = np.clip(1 - np.abs(soften(_swell(size, 8), 2) - .5) * 9, 0, 1) ** 3 * .6 + np.clip(1 - np.abs(soften(_swell(size, 21), 2) - .5) * 11, 0, 1) ** 3 * .5
    bright = np.clip(.72 + .5 * net, 0, 1)
    c = eye(np.repeat(bright[..., None], 3, -1).astype(np.float32))
    save("ripple", c, bumps(h, size / 60), np.full((64, 64, 3), (1, .6, 0), np.float32), np.clip(.62 + .3 * net, 0, 1))


def screen(size=256):
    """Insect screen: fine wire, mostly holes, a few of them torn or clogged."""
    k = np.abs(np.modf(np.arange(size) / size * 32)[0] - .5) < .16
    wire = (k[:, None] | k[None, :]).astype(np.float32)
    dust = spread(soften(np.random.default_rng(3).random((size, size)).astype(np.float32), 9))
    alpha = np.clip(.42 * wire + .14 + .16 * dust, 0, 1)
    c = np.full((size, size, 3), (.30, .31, .30), np.float32) * (.8 + .3 * dust[..., None])
    save("screen", c, np.full((16, 16, 3), (.5, .5, 1), np.float32), np.full((16, 16, 3), (1, .7, 0), np.float32), alpha)


CLAYS = ("#dcb07c", "#d39a63", "#c9854f", "#bd7344", "#ad6240", "#c98e6b", "#d7a783", "#b66f4e")


def _paint(code):
    return light(np.array([int(code[k:k + 2], 16) for k in (1, 3, 5)], np.float32) / 255)


def saltillo(size=2048, n=9):
    """Hand-made clay floor tiles. Joints, pits and scratches are a scan's, but here every tile is fired its own shade, from straw to burnt
    orange, cloudy inside, and lies a hair's breadth out of level, so that a whole yard of them never looks like one flat colour."""
    dice, scan = np.random.default_rng(4), "terracotta_floor_tiles"
    lum, high, bump = light(one(scan, "Color", size)) @ EYE.astype(np.float32), one(scan, "Displacement", size), one(scan, "NormalGL", size)
    at = np.minimum(np.arange(size) * n // size, n - 1)
    row, col = np.meshgrid(at, at, indexing="ij")
    clays = np.stack([_paint(c) for c in CLAYS])
    clays = clays * .74 + clays.mean(0) * .26
    first = dice.permutation(np.resize(np.arange(len(CLAYS)), n * n)).reshape(n, n)
    second = (first + dice.integers(1, len(CLAYS), (n, n))) % len(CLAYS)
    cloud = soften(dice.normal(0, 1, (size, size)).astype(np.float32), size / 46) + .6 * soften(dice.normal(0, 1, (size, size)).astype(np.float32), size / 120)
    cloud /= cloud.std()
    y, x = np.mgrid[0:size, 0:size]
    cloud = cloud[(y + dice.integers(0, size, (n, n))[row, col]) % size, (x + dice.integers(0, size, (n, n))[row, col]) % size]      # no cloud runs on into the next tile
    mix = np.clip(.3 + .24 * cloud, 0, .8)[..., None]
    c = clays[first[row, col]] * (1 - mix) + clays[second[row, col]] * mix
    c = c * dice.uniform(.86, 1.1, (n, n))[row, col][..., None]
    fine = np.clip(lum / np.maximum(soften(lum, size / 60), 1e-4), .35, 1.35)[..., None]
    c = c * fine ** .75
    step = size / n
    line = np.minimum(np.abs((x + step / 2) % step - step / 2), np.abs((y + step / 2) % step - step / 2))
    joint = np.clip((.47 - soften(high, 1.)) / .07, 0, 1) * np.clip(1.6 - line / (size * .0055), 0, 1)
    c = c * (1 - joint[..., None]) + _paint("#a79a86") * (.75 + .25 * fine) * joint[..., None]
    tilt = np.stack([dice.uniform(-.014, .014, (n, n))[row, col], dice.uniform(-.014, .014, (n, n))[row, col], np.zeros((size, size))], -1)
    save("saltillo", eye(c.astype(np.float32)), np.clip(bump + tilt * (1 - joint[..., None]), 0, 1), packed(scan, size, (.5, .9)))


SETS = {"ripple": ripple, "screen": screen, "saltillo": saltillo}
