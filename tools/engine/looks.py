"""Deals the looks of a model out over the places where it stands. make_room.py runs it.

A model that stands often has variants, called like it with a letter after it (tools/models/shop/mixes.py). Every place gets the look whose nearest twin is farthest off,
or one nearly as good, so that no house stands beside one like it and no street repeats itself in step. Places without a letter keep the model itself.
"""
import itertools
import zlib

import numpy as np

from shop.order import base

EDGE = .03          # metres: a place so near the border of two squares is listed in both, for the walkthrough counts with fewer digits


def deal(things, folder):
    """Gives each thing the name of the look it gets, and returns what the walkthrough reads: model -> square metre -> letter."""
    looks, places, out = _looks(folder), {}, {}
    for thing in things:
        if thing["model"].lower() in looks:
            places.setdefault(thing["model"].lower(), []).append(thing)
    for model, here in places.items():
        got = _share(np.array([t["pos"][:2] for t in here], float), len(looks[model]), np.random.default_rng(zlib.crc32(model.encode())))
        for thing, letter in zip(here, (looks[model][k] for k in got)):
            if letter:
                thing["model"] = model + letter
                out.setdefault(model, {}).update((square, letter) for square in _squares(*thing["pos"][:2]))
    return out


def _looks(folder):
    """The letters of each model that has other looks in the folder, its own first, which is none."""
    looks = {}
    for file in sorted(folder.glob("*_[b-z].glb")):
        if base(file.stem) != file.stem:
            looks.setdefault(base(file.stem), [""]).append(file.stem[-2:])
    return looks


def _share(at, count, dice):
    """Which of so many looks each place gets, one place after the other from west to east."""
    got, used = np.full(len(at), -1), np.zeros(count)
    for n in np.lexsort((at[:, 1], np.round(at[:, 0] / 30))):
        far = np.hypot(*(at - at[n]).T)
        near = np.array([min(far[got == k], default=1e6) for k in range(count)])
        good = np.flatnonzero(near > near.max() * .7)
        got[n] = dice.choice(good[used[good] <= used[good].min() + 2])
        used[got[n]] += 1
    return got


def _squares(x, y):
    return {f"{int(np.floor(x + a + .5))} {int(np.floor(y + b + .5))}" for a, b in itertools.product((-EDGE, EDGE), repeat=2)}
