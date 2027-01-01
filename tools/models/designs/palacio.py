"""The Palacio del Sol: the largest hotel on the island, built in one rush of money and never doubted since. Two towers the colour of the inside of a shell step down to both
sides, domes on every corner, and between them, over an arch one could sail through, the golden sun comes up out of the sea. Guests only ever see the front; behind it
stand the lorries, and high on the left side two men in a cradle have been washing windows since the day it opened."""
import numpy as np

from parts.mouldings import blocks
from parts.rooftop import condenser, packaged
from shop.order import model

from .palacio_front import basin, behind, lobby, planting, porch, shops
from .palacio_house import Rooms, deck
from .palacio_kit import GOLD, TURQUOISE, WHITE, kit, stamp
from .palacio_terrace import bathers, dining, gardens, parterre, promenade, yard
from .palacio_tower import BLOCKS, FOOT, HIGH, TOP, bridge, tower

SAME = {"gloss": "smooth", "plastic": "smooth", "concrete": "smooth", "stone": "smooth", "tiles": "smooth", "chrome": "steel", "zinc": "steel", "gravel": "travertine", "paving": "travertine", "pooltiles": "travertine",
        "varnish": "smooth", "dark": "smooth", "bare": "smooth", "paint": "smooth", "soil": "smooth", "rubber": "smooth", "atlas_cloths": "canvas", "duct": "steel", "sheet": "steel", "iron": "steel", "atlas_roof": "steel", "palmbark": "smooth"}


@model("sol_palacio_del_sol_01", dirt=.4, rays=10)
def palace(m, n):
    rooms = Rooms(accent=TURQUOISE, out=1.3, leaf="ivy", plain=True)
    tower(m, rooms, 1), tower(m, rooms, -1), bridge(m, rooms)
    lobby(m), porch(m)
    for s in (1, -1):
        basin(m, s), shops(m, s)
    behind(m), planting(m)
    terraces(m), machines(m), cradle(m), parterre(m), yard(m), promenade(m, 1), promenade(m, -1)
    fewer(m)


def terraces(m):
    """What the guests have on each step of the house: a pool on one, a garden on the next, tables under sunshades on the lowest."""
    for s in (1, -1):
        (b0, b1), (c0, c1), (d0, d1), (e0, e1) = ((s * b[0], s * b[1]) for b in BLOCKS[1:])
        gardens(m, b0, b1, BLOCKS[1][3], TOP[1], s) if s > 0 else bathers(m, b0, b1, BLOCKS[1][3], TOP[1], s)
        bathers(m, c0, c1, BLOCKS[2][3], TOP[2], s) if s > 0 else gardens(m, c0, c1, BLOCKS[2][3], TOP[2], s)
        gardens(m, d0, d1, BLOCKS[3][3], TOP[3], s), dining(m, e0, e1, BLOCKS[4][3], TOP[4], s)


def machines(m):
    """Cold air for a thousand rooms, behind the pavilions on the highest roofs and along the back of the lower ones."""
    for s in (1, -1):
        for x, y, z in ((14.5, -9.4, TOP[0]), (18.3, -9.8, TOP[0]), (24, -9.8, TOP[0]), (28.2, -9.6, TOP[0]), (36, -8.6, TOP[1]), (53.5, -7.8, TOP[2])):
            with m.at(s * x, y, z + .03, turn=m.pick((0, 90, 180))):
                (packaged if x in (18.3, 24, 36) else condenser)(m)
        deck(m, min(s * 12, s * 30), -11.4, max(s * 12, s * 30), -7.6, TOP[0] + .02, tint="#cfc6b8")


def cradle(m):
    """Two men's work place: a cradle on four ropes before the eleventh floor, a bucket, a squeegee, and a long wet stripe where they have been."""
    x0, _, floors, y, _, row, _ = BLOCKS[1]
    w = 18 / len(row)
    z, top, a, b = FOOT + 10.35 * HIGH, TOP[1] + 1.9, -(x0 + w * 1.1), -(x0 + w * 2.9)
    a, b, y = min(a, b), max(a, b), y + 2.1
    blocks(m, "steel", [(a, y - .35, z), (a, y + .31, z + .45), (a, y + .31, z + .95), (a, y - .35, z + .95)], [(b, y + .35, z + .08), (b, y + .35, z + .5), (b, y + .35, z + 1.), (b, y - .31, z + 1.)], "klrftb", "#e3b23a")
    posts = np.linspace(a, b, 5)
    blocks(m, "steel", [(p - .02, v - .02, z) for p in posts for v in (y - .33, y + .33)], [(p + .02, v + .02, z + 1.) for p in posts for v in (y - .33, y + .33)], "klrf", "#e3b23a")
    for p in (a + .3, b - .3):
        blocks(m, "steel", [(p - .012, y - .012, z + 1.), (p - .05, y - 3.6, top)], [(p + .012, y + .012, top), (p + .05, y + .1, top + .12)], "klrftb", "#8e918c")
        blocks(m, "steel", [(p - .3, y - 3.9, TOP[1]), (p - .05, y - 3.1, TOP[1])], [(p + .3, y - 3.3, TOP[1] + .7), (p + .05, y - 3., top)], "klrft", "#8e918c")
    k = kit("bucket")
    blocks(k, "smooth", [(-.16, -.16, 0)], [(.16, .16, .32)], "klrft", "#3f7fb0")
    stamp(m, k, [(a + 1.2, y, z + .08), (b - .9, y + .1, z + .08)])
    blocks(m, "smooth", [(a + 2., y - .1, z + .08), (a + 1.7, y - .14, z + 1.0)], [(a + 2.04, y - .06, z + 1.6), (a + 2.34, y - .02, z + 1.05)], "klrftb", GOLD)
    blocks(m, "canvas", [(b - 2., y + .36, z + .1)], [(b - .6, y + .37, z + .9)], "klrftb", WHITE)


def fewer(m):
    """A house this size must be quick to draw: what the shared parts made of rare stuffs is made over into the sixteen it has already."""
    for old, new in SAME.items():
        if old in m.piles:
            p, way, uv, c, t = m.piles.pop(old).whole()
            if len(p):
                m.put(new, p, t, way, uv, tint=c[:, :3], fade=c[:, 3])
