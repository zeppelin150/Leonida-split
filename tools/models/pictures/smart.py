"""Pictures for smart and modern buildings: thin slabs of stone, polished floors, and the white skin of a flat roof. Needs Pillow and scipy."""
import numpy as np

from .grime import _lumps, _noise, _ramp
from .tools import EYE, eye, light, one, save, soften

SIDE = 2048


def _bumps(high, metres):
    """Which way a landscape of heights faces, as a picture. high is in metres, a row further down the picture lies lower on the wall."""
    step = metres / len(high) * 2
    n = np.stack([(np.roll(high, 1, 1) - np.roll(high, -1, 1)) / step, (np.roll(high, -1, 0) - np.roll(high, 1, 0)) / step, np.ones_like(high)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def _cells(wide, high, shift=0.):
    """A square cut into slabs, wide and high in parts of its side, every other course shifted along: the number of each point's slab, and how many
    pixels it lies from the nearest edge."""
    at = (np.arange(SIDE) + .5) / SIDE
    row = (at / high).astype(int)
    along = at[None] / wide + (row % 2 * shift)[:, None]
    column = np.floor(along).astype(int)
    off = np.minimum(along - column, 1 - along + column) * wide * SIDE
    up = np.minimum(at / high - row, 1 - at / high + row) * high * SIDE
    return row[:, None] * round(1 / wide) + column % round(1 / wide), np.minimum(off, up[:, None])


def _windows(scan, which, dice, flips=True):
    """A scan looked at through each slab at another place, now and then from behind, so that no two slabs show the same veins."""
    y, x = np.mgrid[:SIDE, :SIDE]
    count, size = which.max() + 1, len(scan)
    turn = np.where(dice.random(count) < .5 * flips, -1, 1)[which]
    by = dice.integers(0, size, (count, 2))[which]
    return scan[(y + by[..., 0]) % size, (x * turn + by[..., 1]) % size], turn


def travertine(seed=4):
    """Travertine in slabs of 1.2 by .6 m, cut across its layers and filled by halves, on a wall or a floor. 2.4 m square."""
    dice = np.random.default_rng(seed)
    which, edge = _cells(.5, .25, .5)
    stone, _ = _windows(light(one("Travertine004", "Color", SIDE)) @ EYE.astype(np.float32), which, dice)
    stone = np.maximum(stone / stone.mean(), 1e-3) ** .55
    shade, warm = dice.normal(1, .045, which.max() + 1)[which], dice.normal(0, .02, which.max() + 1)[which]
    beds = _noise(SIDE, SIDE, (5, 60), seed)
    pits = _ramp(_noise(SIDE, SIDE, (1.3, 4.5), seed + 1), .965, .985) * _ramp(beds, .45, .8)
    joint = 1 - _ramp(edge, 1., 2.6)
    c = np.stack([stone ** (1 + k) * (1 + t * warm) for k, t in ((-.12, .6), (0, 0), (.3, -1.6))], -1) * (.66, .565, .43) * shade[..., None]
    c *= (1 - .5 * pits - .62 * joint * (1 - pits))[..., None] * (.9 + .2 * _lumps(SIDE, SIDE, ((90, 120), (30, 40)), seed + 2))[..., None]
    high = -.0022 * soften(pits, 1) - .003 * joint - .0006 * soften(1 - _ramp(edge, 1., 6.), 1)
    o = np.stack([1 - .45 * joint - .3 * pits, np.clip(.5 + .1 * _noise(SIDE, SIDE, (40, 40), seed + 3) + .3 * pits + .3 * joint, 0, 1), np.zeros_like(joint)], -1)
    save("travertine", eye(np.clip(c, 0, 1)), _bumps(high, 2.4), o)


def terrazzo(seed=6):
    """A ground and polished floor of marble chips, poured between brass strips .9 m apart. 1.8 m square."""
    dice = np.random.default_rng(seed)
    which, edge = _cells(.5, .5)
    chips = light(one("Terrazzo012", "Color", SIDE // 4))
    c = np.stack([_windows(chips[..., k], which, np.random.default_rng(seed + 1))[0] for k in range(3)], -1)
    c = c * 1.12 * dice.normal(1, .03, 4)[which][..., None] * (.94 + .12 * _noise(SIDE, SIDE, (150, 150), seed + 2))[..., None]
    strip = 1 - _ramp(edge, 1.3, 2.3)
    c = c * (1 - strip[..., None]) + np.array((.46, .33, .15)) * strip[..., None]
    worn = _lumps(SIDE, SIDE, ((120, 120), (40, 40), (8, 8)), seed + 3)
    o = np.stack([np.ones_like(strip), np.clip(.2 + .26 * worn ** 1.5 + .12 * strip, 0, 1), strip], -1)
    save("terrazzo", eye(np.clip(c, 0, 1)), _bumps(.0004 * soften(strip, 1), 1.8), o)


def membrane(seed=8):
    """The welded white sheet on a modern flat roof: laps, patches, creases, and rings where puddles dried. 3 m square, made to be tinted."""
    dice = np.random.default_rng(seed)
    y, x = (np.mgrid[:SIDE, :SIDE] + .5) / SIDE * 3
    high, tone = np.zeros((SIDE, SIDE), np.float32), np.ones((SIDE, SIDE), np.float32)
    for k, seam in enumerate((.4, 1.9)):          # sheets a metre and a half wide, each lapping over the next
        below = (y - seam) % 3
        high += .0022 * (below < 1.5) * (k == 0)
        tone *= 1 - .1 * np.exp(-((below - .05) / .012) ** 2) - .22 * np.exp(-(np.minimum(below, 3 - below) / .004) ** 2)
    for _ in range(3):
        (a, b), (w, h) = dice.uniform(0, 3, 2), dice.uniform(.12, .34, 2)
        dx, dy = (np.abs((v - at + 1.5) % 3 - 1.5) for v, at in ((x, a), (y, b)))
        out = np.hypot(np.maximum(dx - w, 0), np.maximum(dy - h, 0))
        inside = 1 - _ramp(out, .035, .038)
        high += .002 * inside
        tone *= 1 + inside * dice.uniform(-.03, .05) - .13 * np.exp(-((out - .038) / .004) ** 2)
    wet = _lumps(SIDE, SIDE, ((210, 260), (80, 90), (26, 26)), seed + 1)
    rims = sum(s * np.exp(-np.maximum((wet - at) / .05, (at - wet) / .008) ** 2) for at, s in ((.72, .07), (.84, .08), (.92, .06)))
    dirt = .05 * _ramp(wet, .5, .85) + .08 * _ramp(wet, .84, .97) + rims + .13 * _lumps(SIDE, SIDE, ((60, 60), (12, 12), (3, 3)), seed + 2)
    high += .0016 * _ramp(_noise(SIDE, SIDE, (14, 150), seed + 3), .9, 1.) + .0003 * _noise(SIDE, SIDE, (2, 2), seed + 4)
    c = tone[..., None] * (1 - dirt[..., None] * (.9, 1., 1.25))
    o = np.stack([np.ones_like(tone), np.clip(.62 + .5 * dirt, 0, 1), np.zeros_like(tone)], -1)
    save("membrane", eye(np.clip(c * .8 / c.mean(), 0, 1)), _bumps(soften(high, .8), 3.), o)


SETS = {"travertine": travertine, "terrazzo": terrazzo, "membrane": membrane}
