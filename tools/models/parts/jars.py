"""What stands and hangs in a courtyard: big-bellied clay jars, lemon and orange trees clipped round, pots in iron rings on a white wall.

What grows in them is known to gardens.POTTED by name. Flower pots and window boxes are in gardens, stone urns in fountains and tops.
"""
import math

import numpy as np

from shop.solids import box, lathe

from . import plants
from .fittings import hoop
from .gardens import POTTED
from .leaves import stalk

CLAY = "#c8714a"
BELLY = [(.42, 0), (.5, .02), (.82, .2), (1, .46), (.9, .72), (.62, .88), (.6, .92), (.74, .96), (.74, 1), (.56, 1), (.5, .9)]
THIN = [(.45, 0), (.84, .2), (1, .46), (.9, .72), (.6, .9), (.74, .97), (.58, 1), (.5, .9)]
ROUND, LONG = ((0, -1), (.78, -.62), (1, 0), (.78, .62), (0, .95)), ((0, -1.75), (.34, -1.35), (.95, -.5), (.95, .45), (.4, 1.25), (0, 1.45))
CITRUS = {"lemon": (("#eec63a", "#e6d24c", "#cfca4c"), .031, LONG), "orange": (("#e8862e", "#d9742a", "#e59a38"), .038, ROUND), "lime": (("#9fb83e", "#86a837", "#b5bf4a"), .027, ROUND)}      # its paints, how thick a fruit is, and its shape


def jar(m, x=0., y=0., z=0., turn=0., r=.32, high=.85, tint=CLAY, plant=None, glaze=None, fallen=False, lush=1., stuff="stone", plain=False):
    """A big-bellied clay jar for oil or water, in a courtyard or beside a door. 230 triangles, plain 140, and what grows in it. plant: any of
    gardens.POTTED (geranium, aloe, agave, fern, croton, bougainvillea, palmetto, palm and more), as big as in a pot with the same mouth, or lush times that. glaze: a
    shining paint that has run over its neck and shoulders; fallen lays it on its side, its mouth to +x."""
    with m.at(x, y, z + r * .97 * fallen, turn), m.at(-high * .46 * fallen, lean=86 * fallen):
        _clay(m, [(0, 0)] * fallen + [(r * a, high * b) for a, b in (THIN if plain else BELLY)], 9 if plain else 11, tint, glaze, stuff)
        lathe(m, "soil" if plant else "smooth", [(r * .51, high * .9), (0, high * .9)], seg=9 if plain else 11, tint="#a89a86" if plant else "#1d1511")
        if plant:
            with m.at(0, 0, high * .9):
                POTTED[plant][0](m, r * lush, plain)


def _clay(m, line, seg, tint, glaze, stuff):
    """The jar itself; its glaze begins where it is no longer at its widest."""
    neck = max(range(len(line)), key=lambda k: line[k][0]) + 1 if glaze else len(line) - 1
    lathe(m, stuff, line[:neck + 1], seg=seg, limit=50, tint=tint, vary=.08)
    if glaze:
        lathe(m, "gloss", line[neck:], seg=seg, limit=50, tint=glaze)


def citrus(m, x=0., y=0., z=0., turn=0., kind="lemon", high=1.9, wide=.95, pot="jar", tint=CLAY, fruit=11, plain=False):
    """A lemon, orange or lime tree clipped round, with its fruit. 1,400 triangles in a jar, plain 580. pot: jar, box (painted boards with a knob at each corner, tint their
    colour) or None for one that grows out of the ground at z. high is its top above z, wide its crown."""
    paints, r, shape = CITRUS[kind]
    crown, foot = high - wide * .95, {"jar": .5, "box": .46}.get(pot, 0.)
    with m.at(x, y, z, turn):
        if pot == "jar":
            jar(m, r=.3, high=.58, tint=tint, plain=plain)
        elif pot:
            _box(m, .46, .46, tint, plain)
        stalk(m, "bark", [(0, 0, foot), (.03, .01, (foot + crown) / 2), (0, 0, crown + .3 * wide)], .03 + .01 * wide, .7, seg=5 if plain else 7)
        with m.at(0, 0, crown):
            for spot in _hanging(m, lambda: plants.bush(m, "ficus", wide, wide * .95, wild=0, plain=plain), (0, 0, .5 * wide), fruit * 2 // 3 if plain else fruit, 1.5 * r):
                lathe(m, "smooth", [(r * a, r * b) for a, b in shape], *spot, 5 if plain else 6, limit=100, tint=m.pick(paints))


def _hanging(m, leaves, middle, count, deep):
    """Draws leaves and finds places for fruit all round them: deep within the outermost leaf each time, in the frame at hand."""
    was = len(m.piles["atlas_leaves"].whole()[0]) if "atlas_leaves" in m.piles else 0
    leaves()
    p = (m.piles["atlas_leaves"].whole()[0][was:] - m.moved) @ np.linalg.inv(m.turned).T - middle
    far = np.linalg.norm(p, axis=1)
    for k in range(count):
        a, up = k * 2.4 + m.rnd(-.3, .3), m.rnd(-.75, .6)
        way = np.array([math.cos(a) * math.cos(up), math.sin(a) * math.cos(up), math.sin(up)])
        near = (p @ way) > .96 * far
        if near.any():
            yield tuple(way * (np.quantile((p @ way)[near], .55) - deep) + middle)


def _box(m, w, h, tint, plain):
    """A square planter of boards between four posts, as orangeries have them."""
    a = w / 2
    box(m, "paint", (-a, -a, .05), (a, a, h - .02), 0, hide="t", tint=tint)
    m.quads("soil", [[(-a, -a, h - .025), (a, -a, h - .025), (a, a, h - .025), (-a, a, h - .025)]], tint="#a89a86")
    for s in (-1, 1):
        for t in (-1, 1):
            box(m, "paint", (s * a - .03, t * a - .03, 0), (s * a + .03, t * a + .03, h + .02), 0 if plain else .006, hide="b", tint=tint)
            lathe(m, "paint", [(.012, h + .02), (.03, h + .05), (0, h + .08)], s * a, t * a, 0, 5 if plain else 7, limit=90, tint=tint)
        box(m, "paint", (-a + .03, s * a - .015, h - .03), (a - .03, s * a + .015, h), 0, tint=tint), box(m, "paint", (s * a - .015, -a + .03, h - .03), (s * a + .015, a - .03, h), 0, tint=tint)


def wall_pots(m, spots=((0., 1.7),), y=0., plant="geranium", tints=("royal",), r=.11, ring="black", stuff="gloss", plain=False):
    """Flower pots in iron rings on a wall, in its frame: spots are the places (x, z) of their feet, y the wall's face. 210 triangles each with geraniums, plain 100.
    plant: any small one of gardens.POTTED."""
    for k, (x, z) in enumerate(spots):
        line = [(.62, 0), (1, 1.55), (1.18, 1.56), (1.18, 1.95), (.95, 1.95), (.9, 1.65)]
        with m.at(x, y - r * 1.3 - .012, z):
            lathe(m, stuff, [(0, 0)] + [(r * a, r * b) for a, b in (line[:1] + line[2:3] + line[3:] if plain else line)], seg=7 if plain else 10, limit=50, tint=tints[k % len(tints)], vary=.08)
            lathe(m, "soil", [(r * .91, r * 1.66), (0, r * 1.7)], seg=7 if plain else 10, tint="#a89a86")
            with m.at(0, 0, r * 1.68):
                POTTED[plant][0](m, r * 2.1, True)
            if not plain:
                hoop(m, (0, 0, r * 1.4), (0, 0, 1), r * 1.03, .006, "iron", 9, ring)
            box(m, "iron", (-.012, r * 1.0, r * 1.34), (.012, r * 1.3 + .012, r * 1.46), 0, hide="f", tint=ring)
