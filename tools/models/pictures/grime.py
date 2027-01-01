"""Pictures we paint ourselves: the marks dirt leaves. Needs Pillow and scipy."""
import numpy as np

from .tools import save, soften, spread


def _noise(h, w, size, seed, wrap=True):
    """Lumps from 0 to 1. size is how many pixels across they are, as (down, across)."""
    from scipy.ndimage import gaussian_filter
    a = np.random.default_rng(seed).random((h, w)).astype(np.float32)
    a = gaussian_filter(a, size, mode="wrap" if wrap else "nearest")
    return spread(a)


def _lumps(h, w, sizes, seed, wrap=True):
    """Noise of several sizes at once, the larger the stronger, as dirt has it."""
    a = sum(.62 ** k * (_noise(h, w, s, seed + k, wrap) - .5) for k, s in enumerate(sizes))
    return spread(a)


def _ramp(a, low, high):
    k = np.clip((a - low) / (high - low), 0, 1)
    return k * k * (3 - 2 * k)


def _thick(a, most=.9):
    """Layers of dirt never quite cover: the more there are, the less each one adds."""
    return most * (1 - np.exp(-np.maximum(a, 0) / most))


def _tone(amount, thin, dense):
    """Dirt is darker where there is more of it."""
    return np.array(thin, np.float32) + (np.array(dense, np.float32) - thin) * np.clip(amount, 0, 1)[..., None]


# bands ------------------------------------------------------------------------------------------------------------

def _streaks(h=640, w=4096, seed=3):
    """Dark runs from a top edge. Each starts a little lower or higher than the next, so that the band has no hard line on top, and ends where it likes."""
    lanes = .4 * _noise(1, w, (0, 6), seed) + .3 * _noise(1, w, (0, 22), seed + 7) + .3 * _noise(1, w, (0, 90), seed + 1)
    lanes = spread(lanes)
    long = .1 + .9 * lanes ** 2.4
    down = np.linspace(0, 1, h, dtype=np.float32)[:, None] - .035 * _noise(1, w, (0, 4), seed + 3) - .02 * _noise(1, w, (0, 30), seed + 4)
    a = _ramp(down, 0, .05) * np.clip(1 - down / long, 0, 1) ** 1.25 * (.3 + .7 * lanes)
    threads = _noise(h, w, (70, 2.2), seed + 2)
    a *= .4 + .75 * threads * (.6 + .4 * _noise(h, w, (26, 7), seed + 5))
    film = .22 * np.clip(1 - down / (.1 + .35 * _noise(1, w, (0, 150), seed + 6)), 0, 1) * _ramp(down, 0, .05)
    return _thick(a * 1.5 + film), _tone(a * 1.3, (.235, .215, .17), (.1, .095, .075))


def _splash(h=384, w=4096, seed=9):
    """Mud thrown up from the ground by rain: dense at the foot, in plumes above it, with a few drops that flew further."""
    up = np.linspace(1, 0, h, dtype=np.float32)[:, None]
    edge = .3 + .45 * _noise(1, w, (0, 70), seed) + .2 * _noise(1, w, (0, 20), seed + 1) + .1 * _noise(1, w, (0, 5), seed + 4)
    a = np.clip(1 - up / edge, 0, 1) ** 1.35 * (.35 + .85 * _lumps(h, w, ((34, 40), (11, 12), (4, 4), (1.6, 1.6)), seed + 2))
    drops = _ramp(_noise(h, w, (2.2, 1.8), seed + 3), .988, .995) * np.clip(1.25 - up / edge, 0, 1)
    return _thick(a * 1.25 + .6 * drops), _tone(a + .6 * drops, (.42, .365, .28), (.24, .2, .145))


# cells ------------------------------------------------------------------------------------------------------------

def _round(h, w):
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32)
    return np.sqrt(x * x + y * y), x, y


def _blob(h, w, seed, rough=.5, soft=.5):
    """How deep each point lies in a ragged blot, 0 at its rim."""
    far = _round(h, w)[0]
    lump = _lumps(h, w, ((h / 9, w / 4.5), (h / 22, w / 11), (h / 60, w / 30), (h / 170, w / 85)), seed, False)
    return np.clip((.94 - far - rough * (lump - .15)) / soft, 0, 1)


def _run(h, w, seed, lanes=3, wide=.05, thin=(.2, .19, .15), dense=(.06, .06, .045)):
    """Water or rust running down from the top middle: a few lanes that wander and braid, each made of threads."""
    dice = np.random.default_rng(seed)
    y, x = np.mgrid[0:1:h * 1j, -1:1:w * 1j].astype(np.float32)
    a = np.zeros((h, w), np.float32)
    for k in range(lanes):
        at, long, sway = dice.uniform(-.42, .42), dice.uniform(.45, 1), dice.uniform(-.05, .05)
        mid = at * (.5 + .5 * _ramp(y, 0, .45)) + sway * np.sin(y * dice.uniform(4, 9) + k)
        a += dice.uniform(.5, 1) * np.exp(-((x - mid) / (wide * dice.uniform(.5, 1.3) * (1 + .8 * y))) ** 2) * np.clip(1 - y / long, 0, 1) ** .8
    a *= .25 + 1.1 * _noise(h, w, (60, 2.4), seed + 5, False) * (.5 + .5 * _noise(h, w, (22, 9), seed + 6, False))
    a += .55 * np.exp(-(x / .3) ** 2 - (y / .05) ** 2) * _lumps(h, w, ((14, 14), (5, 5)), seed + 7, False)
    a *= _ramp(y, 0, .012)
    return _thick(a * 2.1, .95), _tone(a * 1.2, thin, dense)


def _soot(h, w, seed):
    """Smoke licking up from below: thickest low in the middle, thinning in tongues."""
    a = _blob(h, w, seed, .55, 1.) * np.linspace(.45, 1.25, h, dtype=np.float32)[:, None] * (.6 + .6 * _lumps(h, w, ((60, 30), (20, 12), (6, 5)), seed + 20, False))
    return _thick(a * 1.6, .95), _tone(a, (.075, .068, .062), (.02, .018, .017))


def _blot(h, w, seed):
    """Damp that came and dried, more than once: a faint inside, and a darker rim where each tide stopped."""
    lump = _lumps(h, w, ((h / 8, w / 4), (h / 18, w / 9), (h / 45, w / 22)), seed, False)
    deep = np.clip((.92 - _round(h, w)[0] - .6 * (lump - .15)) / .8, 0, 1)
    rims = sum(s * np.exp(-np.maximum((deep - at) / out, (at - deep) / (out * .35)) ** 2) for at, out, s in ((.1, .1, .42), (.38, .12, .3)))
    a = _ramp(deep, .02, .1) * (.2 + .45 * deep + rims) * (.5 + .8 * _lumps(h, w, ((40, 34), (12, 12), (4, 4), (1.6, 1.6)), seed + 20, False))
    return _thick(a * 1.3, .8), _tone(rims * 1.4 + .3 * deep, (.27, .245, .19), (.15, .13, .095))


def _moss(h, w, seed):
    """Algae where a wall stays wet: a thin green film with cushions in it that crowd together in the middle."""
    deep = _blob(h, w, seed, .75, .75)
    grain = _lumps(h, w, ((26, 24), (11, 10), (5, 5), (2.2, 2.2)), seed + 20, False)
    tufts = _ramp(grain, .9 - .72 * deep, 1.2 - .7 * deep)
    a = .5 * deep ** .6 * (.45 + .9 * _lumps(h, w, ((50, 26), (12, 10), (4, 4)), seed + 30, False)) + .85 * tufts * _ramp(deep, 0, .15)
    return _thick(a * 1.2, .9), _tone(.3 * grain + .7 * tufts * (.35 + .65 * _noise(h, w, (4, 4), seed + 40, False)), (.27, .28, .13), (.1, .13, .05))


def _spill(h, w, seed, thin, dense, drops=9):
    """Oil or mud on the ground: a puddle with a soft rim and some splashes round it."""
    dice, (_, x, y) = np.random.default_rng(seed), _round(h, w)
    a = 1.1 * _blob(h, w, seed, .6, .5) * (.55 + .6 * _lumps(h, w, ((26, 26), (8, 8), (3, 3)), seed + 20, False))
    for _ in range(drops):
        turn, out, r = dice.uniform(0, 6.28), dice.uniform(.55, .86), dice.uniform(.012, .05)
        a = np.maximum(a, dice.uniform(.25, .7) * _ramp(1 - np.hypot(x - out * np.sin(turn), (y - out * np.cos(turn)) * .9) / r, 0, .9))
    return _thick(a * 1.3, .92), _tone(a, thin, dense)


def grime():
    """Two bands across the top, eight cells below: parts/wear.py knows where each one is."""
    size = (2048, 4096)
    alpha, colour = np.zeros(size, np.float32), np.zeros((*size, 3), np.float32)
    alpha[:640], colour[:640] = _streaks()
    alpha[640:1024], colour[640:1024] = _splash()
    h, w = 1024, 512
    fade = np.clip(np.minimum(np.linspace(0, 1, w), np.linspace(1, 0, w)) * 8, 0, 1)[None].astype(np.float32)
    rust = (.66, .35, .15), (.37, .165, .065)
    cells = [_run(h, w, 1, 7, .05), _run(h, w, 2, 12, .07, *rust), _run(h, w, 3, 3, .05, *rust), _soot(h, w, 4), _blot(h, w, 5), _moss(h, w, 6),
             _spill(h, w, 7, (.1, .09, .075), (.03, .027, .025)), _spill(h, w, 8, (.4, .33, .235), (.24, .19, .125), 16)]
    for k, (a, c) in enumerate(cells):
        alpha[1024:, k * w:(k + 1) * w], colour[1024:, k * w:(k + 1) * w] = a * fade, c
    colour *= (.85 + .3 * soften(np.random.default_rng(1).random(size).astype(np.float32), 3)[..., None] * 2 - .3)
    flat = np.full((64, 64, 3), (.5, .5, 1.), np.float32)
    save("grime", colour[::2, ::2], flat, np.full((64, 64, 3), (1, .92, 0), np.float32), alpha[::2, ::2])


SETS = {"grime": grime}
