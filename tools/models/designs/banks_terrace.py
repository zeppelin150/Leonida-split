"""Gardens on the terraces of the offshore banks: troughs along the edge, what hangs over it, palms in boxes, and what people leave up there.

In the building's frame, z the height of the terrace floor. Paths run counter-clockwise, so that the drop is on their right hand.
"""
import math

import numpy as np

from parts import gardens, plants

from .banks_shell import belt
from .banks_street import planter

SPIKY = ("agave", "aloe", "snake", "ti", "bromeliad", "yucca")
LOW = ("grass", "tuft", "straw", "arrow", "geranium", "weed")


def trough(m, path, z, high=.7, out=.28, deep=.42, drop=.32, tint="white", stuff="smooth"):
    """A planted parapet along a path: a pale band that stands out over the wall below, earth in its top."""
    belt(m, stuff, path, z - drop, z + high, out, deep, tint, inner=high, cut=3.)
    for a, b in zip(path, path[1:]):
        w = math.dist(a, b)
        with m.along(a, b):
            m.quads("soil", [[(.3, -out + .09, z + high + .004), (w - .3, -out + .09, z + high + .004), (w - .3, deep - .09, z + high + .004), (.3, deep - .09, z + high + .004)]])


def grow(m, path, z, kinds, step=1., y=.08):
    """Plants standing in a trough along a path, one of kinds every step or so: bushes, spiky things, ferns and grasses by their names."""
    for a, b in zip(path, path[1:]):
        w = math.dist(a, b)
        with m.along(a, b):
            for k in range(n := max(1, round(w / step))):
                with m.at((k + .5) * w / n + m.rnd(-.2, .2), y, z, turn=m.rnd(0, 360), size=m.rnd(.8, 1.2)):
                    one(m, m.pick(kinds))


def one(m, kind):
    """One plant of a kind, in its cheap form."""
    if kind in SPIKY:
        gardens.spiky(m, kind, .85, plain=True)
    elif kind in LOW:
        gardens.tuft(m, kind, ((0, 0, 0), (.3, .1, 0)), .5, 5)
    elif kind == "fern":
        gardens.fern(m, 1., plain=True)
    else:
        plants.bush(m, kind, .95, .7, plain=True)


def spill(m, path, z, kinds, long=1., each=9., out=.28):
    """Shoots that hang over the edge, long in one place and short in the next. 6 triangles a shoot."""
    for a, b in zip(path, path[1:]):
        w = math.dist(a, b)
        n = int(w * each)
        x = m.dice.uniform(.05, w - .05, n)
        wave = .55 + .45 * np.sin(x * 1.1 + m.rnd(0, 6)) * np.sin(x * .37 + m.rnd(0, 6))
        which = (np.floor(x / 1.7 + m.dice.normal(0, .35, n)).astype(int) + int(m.rnd(0, 9))) % len(kinds)
        with m.along(a, b):
            for k, kind in enumerate(kinds):
                _shoots(m, kind, x[which == k], wave[which == k] * long, z, out)


def _shoots(m, kind, x, long, z, out):
    """Shoots of one kind from an edge at z: up and out, then down; and tails that lie on the face of the trough."""
    n = len(x)
    if not n:
        return
    draw = m.dice.uniform
    at = np.stack([x, draw(-out, -out + .2, n), np.full(n, z)], -1)
    way = np.stack([draw(-.5, .5, n), draw(-.9, -.4, n), draw(.1, .7, n)], -1)
    face = np.stack([draw(-.3, .3, n), draw(-.8, -.3, n), np.ones(n)], -1)
    plants.cards(m, kind, at, way, face, .45 + .5 * long * draw(.6, 1., n), droop=draw(1., 1.9, n), rows=3, tone=draw(.75, 1., n), bent=.5)
    tail = np.stack([x + draw(-.2, .2, n), -out - .03 - .004 * (np.arange(n) % 4), z - draw(0, .25, n)], -1)          # no two that lie on one another in one plane
    down = np.stack([draw(-.25, .25, n), draw(-.25, -.02, n), np.full(n, -1.)], -1)
    plants.cards(m, kind, tail, down, np.stack([draw(-.3, .3, n), np.full(n, -1.), draw(0, .5, n)], -1), (.35 + .9 * long) * draw(.6, 1., n), droop=draw(-.1, .3, n), rows=2, tone=draw(.7, .95, n), bent=.5)


def palm(m, x, y, z, kind="fan", high=1.8, box=None, turn=0.):
    """A palm in the earth at x, y, or in a square box of that width: fan (on a trunk so high), areca, traveller or banana."""
    if box:
        planter(m, x - box / 2, y - box / 2, x + box / 2, y + box / 2, z, .62, "smooth", "white", None, wall=.07)
    with m.at(x, y, z + (.5 if box else 0), turn):
        if kind == "fan":
            plants.fanpalm(m, high + 1.5, 17, trunk=high)
        else:
            getattr(plants, kind)(m, high, plain=True)
