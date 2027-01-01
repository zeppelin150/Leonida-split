"""Templo del Agua: how wide its seven steps are, where the slides run, its colours.

Everybody who comes here climbs it, so steps, stairs and slides lie where the island's people have been told they lie."""
import math

import numpy as np

HALF, POOL, RIM, GROUND, WATER = 23., 21.8, .42, .25, .35               # the border, the lagoon, its edge, the ground round it, the water
TIERS = tuple(14.26 * (1 - k / 8.4) for k in range(7))
HIGH, TOP = 18 / 7, 18.
SHRINE, LINTEL, CAP = 3.4, 21.6, 22.2
REACH, STAIR = 19.32, 1.4
NOTCH, CUT, GROOVED, DIP = 1.46, .85, 3, 1.15                           # half as wide as a slide's groove, how far it runs in, the first step that has them, how deep
SLIDES = ((0, 0., "#f0b429", "#fbe3a0"), (90, 3.2, "#d9534a", "#f4b9ae"), (-90, -3.2, "#2aa7a0", "#b4e4df"))     # the way it looks, its bend, its paints

STONE, PALE, DEEP, MOSS = "#d9c49c", "#e9dab8", "#b79a6c", "#8d9a62"
RED, TEAL, OCHRE, GOLD = "#b4483a", "#3b9c94", "#d99a33", "#d6a133"


def slide_line(bend, n=27):
    """The middle of a slide's floor, in the frame of one that looks to +y: from the shrine down into the lagoon."""
    t = np.linspace(0, 1, n)
    return np.stack([bend * np.sin(np.pi * t), 3.2 + (REACH - 3.2) * t, .5 + (TOP + .4) * (1 - t) ** 1.35], -1)


def groove(turn, k):
    """Where a slide crosses the edge of step k, counted along that edge from its middle, in the slide's own frame: two of them bend, and their grooves with them."""
    bend = next(b for t, b, *_ in SLIDES if t == turn)
    return bend * math.sin(math.pi * (TIERS[k] - .3 - 3.2) / (REACH - 3.2))


def height(x, y):
    """How high the temple is under a point."""
    far = max(abs(x), abs(y))
    k = next((k for k in range(6, -1, -1) if far < TIERS[k] + .1), None)
    if k is None:
        return WATER
    return HIGH * (k + 1) - DIP * (k >= GROOVED and sunk(x, y, k))


def sunk(x, y, k):
    """Whether a point of step k lies in one of the slides' grooves."""
    for turn, *_ in SLIDES:
        u, v = turned(-turn)(x, y)
        if v > TIERS[k] - CUT and abs(u - groove(turn, k)) < NOTCH:
            return True
    return False


def turned(turn):
    a = math.radians(turn)
    return lambda x, y: (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))
