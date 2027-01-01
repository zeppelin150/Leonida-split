"""The Drowned Governor. He stood on a square that the sea wasn't supposed to reach; now he stands eight metres down with both arms up, as he was cast, calling for order.
Divers say he is calling for help, and one of them has lent him a mask.

The man himself is in wrecks_governor_man.py.
"""
import math

import numpy as np

from parts import crests
from parts.orders import pedestal
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.mesh import Model
from shop.solids import box, lathe, tube

from .sol_state_sculpt import put
from .wrecks_governor_man import PIECES, shape
from .wrecks_growth import reef, shaggy
from .wrecks_skin import drowned
from .wrecks_subs import drift

SIZE, FOOT = 2.6, 1.42


def governor(m):
    loose = Model(m.name, 1)
    with m.at(0, 0, -.1, turn=8, tip=4, lean=-3):
        with drowned(m, .47, .025, mute=1., seed=2., patch=.8, large=.04, loose=loose) as s:
            plinth(s)
        with drowned(m, .44, .05, mute=1., seed=6., patch=.9, loose=loose) as s:
            with s.at(0, 0, FOOT, size=SIZE):
                for name in PIECES:
                    with s.at(0, .02, 1.69, turn=10, tip=9) if name == "head" else s.at():
                        put(s, "steel", shape(name))
        with m.at(0, 0, FOOT, size=SIZE), m.at(0, .02, 1.69, turn=10, tip=9):
            lent(m)
        plaque(m)
    p, *_, t = loose.piles["karst"].whole()
    faces = [(p, t, np.ones(len(p)))]          # things grow where the crust is, in groups, and leave his bronze to be seen
    for x, y, r, high in ((-1.5, -1.2, 1.5, .42), (1.4, -1.6, 1.2, .3), (1.5, 1.1, 1.3, .35), (-1.2, 1.7, 1., .22)):
        drift(m, x, y, r, high)
    fallen(m)
    off = lambda p: (p[:, 2] < 5.7) & (np.linalg.norm(p - (.1, .55, 5.6), axis=1) > .95) & ~((p[:, 1] > 1) & (np.abs(p[:, 0]) < .9) & (p[:, 2] < 1.4))          # his hands, his face and his plaque stay free
    reef(m, faces, 46, lambda p: off(p) & (p[:, 2] > .3), .5, .55, ("fan", "rod", "fan"), .25)
    reef(m, faces, 30, lambda p: off(p) & (p[:, 2] > .2), .3, .32, ("fan", "head", "rod"), .3)
    shaggy(m, faces, 110, .45, lambda p: off(p) & (p[:, 2] > 1.))


def plinth(m):
    """Two steps and a die of cut stone, out of true since the ground went."""
    stone = "#cfc8b4"
    for half, z0, z1 in ((2.1, -.5, .16), (1.72, .1, .4)):
        cuts = np.array((-1, -.3, .36, 1)) * half
        for a, b in zip(cuts, cuts[1:]):
            for lo, hi in ((-half, 0), (0, half)):
                box(m, "stone", (a + .004, lo + .004, z0), (b - .004, hi - .004, z1 + m.rnd(-.02, .02)), .03, hide="b", cut=.5, tint=stone, vary=.08)
    pedestal(m, 0, 0, .38, 1.36, 2.3, out=.14, base=.24, cap=.2, panel=False, tint=stone)
    box(m, "steel", (-.85, -.85, 1.34), (.85, .85, FOOT + .012), .02, hide="b", cut=.4, tint="#4f7a6a")


def plaque(m):
    with m.at(0, 1.16, 0, turn=180):
        box(m, "steel", (-.8, -.05, .56), (.8, .02, 1.16), .015, hide="f", tint="#4a6e60")
        crests.relief(m, "crown", -.58, .97, .22, -.05, tint="#7fae98", high=.02) if "crown" in getattr(crests, "PICTURES", ()) else None
        flat(m, "gloss", [("#cfe0c8", moved(lay("GOVERNOR OF THE ISLANDS|1771 - 1779|THE SEA WOULD NOT DARE", "roman", fit=(1.42, .46), fine=.04), 0, .86))], -.054)


def lent(m):
    """A mask somebody put on him, with its strap over the wig and the snorkel up: newer than he is by two hundred and fifty years."""
    ring = [(.066 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .6, .122 - .03 * abs(math.cos(a)) ** 2, -.004 + .036 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .6) for a in np.linspace(0, math.tau, 21)]
    tube(m, "rubber", ring, .0085, 6, end="none", tint="#e8a021")
    inner = np.array(ring) * (.9, 1, .9) + (0, .002, 0)
    mid = np.array((0, .124, -.004))
    m.both("glass", np.stack([inner, np.repeat(mid[None], len(inner), 0) * (1, 1, 1)]), tint="#3f6a78", fade=.5)
    skirt = np.array(ring)
    m.both("rubber", np.stack([skirt, skirt * (1.02, .0, 1.05) + (0, .066, 0)]), thick=.0002, tint="#26292b")          # he is 2.6 times as tall as a man, and so is every gap
    for s in (-1, 1):
        strap = [(s * .068, .1, -.002), (s * .1, .05, .012), (s * .122, -.01, .02), (s * .1, -.09, .034), (0, -.132, .05)]
        m.both("rubber", np.array([[np.array(p) + (0, 0, h) for p in strap] for h in (-.011, .011)]), thick=.0002, tint="#26292b")
    tube(m, "plastic", [(.02, .118, -.072), (.07, .115, -.088), (.104, .08, -.05), (.118, .05, .06), (.11, .025, .2)], .0095, 7, tint="#e8a021")
    tube(m, "plastic", [(.1105, .0265, .19), (.109, .022, .225)], .0115, 7, tint="#e0502f")


def fallen(m):
    """His hat and a length of railing lie by him."""
    with drowned(m, .5, .03, patch=.6) as s:
        with s.at(1.75, 1.35, .18, turn=30, tip=14, size=SIZE):
            turn = np.linspace(0, math.tau, 25)
            rows = ((.0, .1, 0.), (.07, .1, 0.), (.09, .08, 0.), (.095, .0, 0.), (.17, -.005, .5), (.2, .05, 1.), (.19, .1, 1.2))
            net = np.array([[(r * math.cos(a) * (1 - .12 * w * math.cos(3 * a)), r * math.sin(a) * (1 - .12 * w * math.cos(3 * a)), z) for a in turn] for r, z, w in rows])
            s.both("steel", net[::-1], thick=.008, tint="#5d8f7c")
        lathe(s, "steel", [(0, 0), (.1, 0), (.1, .05), (.045, .08), (.04, .6), (.09, .66), (.05, .72), (0, .8)], -1.9, .9, .0, 8, tint="#5f5248")
        tube(s, "steel", [(-1.9, .9, .6), (-1.95, .2, .3), (-2.05, -.5, .08)], .03, 6, tint="#5f5248")
