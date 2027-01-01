"""The Vandenbilt: a tramp steamer that carried a rich family's household to its winter home and broke in two on the way. Her stern stands on the sand, her bow lies over on
its side; one swims in at the break, through the holds and out by the hatches.

She is one hull, drawn twice: y runs from her stern at -36 to her stem at 36, z from her keel. What lies about is in wrecks_ship_gear.py.
"""
import math

import numpy as np

from parts import marine_more
from shop.colour import tint as light
from shop.finish import noise
from shop.outline import oblong
from shop.solids import beam, rod, sweep

from . import wrecks_ship_gear as gear
from .wrecks_growth import reef, shaggy
from .wrecks_skin import Look, drowned, skin, soft

OLD = "steel"          # painted once, all rust now
LONG, WIDE, DEEP = 72., 13., 7.4
HATCHES = ((-13.5, 3.2, 3.), (6.2, 3.6, 3.2), (17.4, 3.4, 2.9))          # middle, half their length, half their width
STEEL, BOTTOM, CREAM, OCHRE = "#4d5a5a", "#7a3a2c", "#cfc6ac", "#c08a34"


def deck(y):
    """How high her deck is, climbing to both ends."""
    s = np.asarray(y, float) / LONG + .5
    return DEEP + 1.5 * np.clip((s - .55) / .45, 0, 1) ** 2 + .7 * np.clip((.25 - s) / .25, 0, 1) ** 2


def half_width(y, z):
    """Half her width at y and height z."""
    s, up = np.asarray(y, float) / LONG + .5, np.clip(np.asarray(z, float) / deck(y), 0, 1.3)
    fore, aft = np.clip((s - .64) / .36, 0, 1), np.clip((.2 - s) / .2, 0, 1)
    high = (1 - fore ** 2.5) * (1 - .42 * aft ** 2.6)
    low = (1 - fore ** 1.5) * (1 - .95 * aft ** 1.5)
    part = low + (high - low) * np.clip(up, 0, 1) ** .8
    turn = (1 - (1 - np.clip(up / .22, 0, 1)) ** 2.6) ** (1 / 2.6)
    return WIDE / 2 * np.maximum(part, .012) * (turn * .32 + .68 * np.clip(turn + .02, 0, 1))


def side(y0, y1, step=1.05, rail=.9):
    """Her shell from rail to rail round the keel, as a net of frames."""
    ys = np.linspace(y0, y1, int((y1 - y0) / step) + 1)
    up = np.array([0, .004, .03, .08, .15, .24, .36, .49, .62, .75, .88, 1.])
    out = []
    for y in ys:
        z = np.append(up * deck(y), deck(y) + rail)
        x = half_width(y, z)
        x[0] = 0
        lean = 2.3 * np.clip(y / 36, 0, 1) ** 6 * (z / DEEP - .5)
        right = np.stack([x, y + lean, z], -1)
        out.append(np.concatenate([right[::-1], (right * (-1, 1, 1))[1:]]))
    return np.array(out)


def painted(p):
    """Red below, grey above, a pale line between, with her plates' laps a little darker."""
    rgb = np.where((p[:, 2] < 3.1)[:, None], light(BOTTOM), light(STEEL))
    return np.where(((p[:, 2] > 3.1) & (p[:, 2] < 3.5))[:, None], light("#a8a48f"), rgb) * 1.


SHELL = Look("plates", painted, worn=.4, crust=.47, lump=.13, thick=.07, bare=OLD, bare_tint="#6b4a3a", rust="#84543c", curl=.5, width=.55, scrap=2.5, patch=3., seed=1.)
PLATE = Look("plates", "#6e6a5c", worn=.62, crust=.5, lump=.11, thick=.05, bare=OLD, bare_tint="#6b4a3a", rust="#84543c", curl=.4, width=.5, scrap=1.5, patch=2.4, seed=2.)
WALL = Look("plates", CREAM, worn=.46, crust=.38, lump=.08, thick=.05, bare=OLD, bare_tint="#6b4a3a", rust="#84543c", curl=.2, width=.3, scrap=.8, patch=1.7, seed=3.)


# her two halves ------------------------------------------------------------------------------------------------------------------

def freighter(m):
    faces = []
    with m.at(0, 0, .55, lean=31):
        faces += bow(m)
    with m.at(0, 0, -.75, lean=-7):
        faces += stern(m)
    with drowned(m, .45, .05, seed=8, patch=1.5, large=.6) as s:
        gear.fallen_mast(s)
        gear.household(s)
        gear.scattered(s)
    gear.sand(m)
    dress(m, faces)


def torn(p, seed, big=2.7, share=.2):
    """Where the sea has eaten her plates: metres from a hole."""
    return (1 - share) * 1.9 - (noise(p, big, seed) * .7 + noise(p, big * .28, seed + 1) * .3) * 2.1


def broken(p, at, way, seed):
    """Metres from the line where she broke; way is 1 if the rest of her lies towards the bow."""
    return (p[:, 1] - at) * way + 3.2 * (noise(p, 2.6, seed) - .5) + 1.1 * (noise(p, .7, seed + 1) - .5)


def bow(m):
    holes = lambda p: np.minimum(torn(p, 13, share=.2), broken(p, .8, 1, 4))
    faces = [skin(m, side(-1, 36), SHELL, holes), floor(m, -1, 27.4, HATCHES[1:], lambda p: np.minimum(torn(p, 23, 2.2, .25), broken(p, 1.4, 1, 4)))]
    faces += forecastle(m)
    for y, door in ((12., 2.2), (23.2, -1.6)):
        faces.append(bulkhead(m, y, door))
    frames(m, 1.4, 34, 41)
    with drowned(m, .42, .05, seed=6, patch=1.5, large=.6) as s:
        for hatch in HATCHES[1:]:
            coaming(s, *hatch)
        gear.bow_gear(s)
    return faces


def stern(m):
    holes = lambda p: np.minimum(torn(p, 31, share=.17), broken(p, -5.2, -1, 7))
    faces = [skin(m, side(-36, -3.6), SHELL, holes), floor(m, -35.5, -3.6, HATCHES[:1], lambda p: np.minimum(torn(p, 37, 2.2, .2), broken(p, -5.6, -1, 7)))]
    faces += [bulkhead(m, -18.6, 1.9), transom(m), *house(m)]
    frames(m, -34.5, -5.8, 44)
    with drowned(m, .42, .05, seed=7, patch=1.5, large=.6) as s:
        coaming(s, *HATCHES[0])
        gear.engine_room(s)
        gear.stern_gear(s)
    return faces


def floor(m, y0, y1, hatches, eaten, lift=0.):
    """Deck plating with its hatches left open."""
    ys = np.linspace(y0, y1, int((y1 - y0) / 1.05) + 1)
    wide = half_width(ys, deck(ys)) * .995
    x = np.linspace(-1, 1, 13)
    net = np.stack([wide[:, None] * x, np.broadcast_to(ys[:, None], (len(ys), 13)), deck(ys)[:, None] + lift + .12 * (1 - x ** 2)], -1)

    def holes(p):
        left = eaten(p)
        for y, long, out in hatches:
            left = np.minimum(left, np.maximum(np.abs(p[:, 0]) - out, np.abs(p[:, 1] - y) - long))
        return left
    return skin(m, net, PLATE, holes, refine=1)


def forecastle(m):
    """The raised deck at the bow and the wall that closes it, its door gone."""
    ys = np.linspace(27.4, 36.6, 10)
    x = np.linspace(-1, 1, 9)
    wide = half_width(np.minimum(ys, 35.9), deck(ys)) * .99
    top = np.stack([wide[:, None] * x, np.broadcast_to(ys[:, None] + .9 * (ys[:, None] > 35), (10, 9)), np.broadcast_to(deck(ys)[:, None] + .95, (10, 9))], -1)
    faces = [skin(m, top, PLATE, lambda p: torn(p, 29, 1.8, .18))]
    return faces


def bulkhead(m, y, door):
    """A wall across her with a hole to swim through, 1.3 wide and 2.1 high."""
    z = np.linspace(.15, float(deck(y)) - .05, 9)
    x = np.linspace(-1, 1, 13)
    net = np.stack([half_width(y, z)[:, None] * .985 * x, np.full((9, 13), float(y)), np.broadcast_to(z[:, None], (9, 13))], -1)

    def holes(p):
        way = np.maximum(np.abs(p[:, 0] - door) - .7, np.abs(p[:, 2] - 2.6) - 1.15)
        return np.minimum(torn(p, 51 + y, 1.9, .22), way)
    return skin(m, net, PLATE, holes, refine=1)


def transom(m):
    """Her round stern, closed down to where the rudder begins."""
    z = np.linspace(2.4, float(deck(-36)) + .9, 9)
    x = np.linspace(-1, 1, 11)
    net = np.stack([half_width(-36., z)[:, None] * x, -36 - .55 * (1 - x ** 2) * np.linspace(.2, 1.3, 9)[:, None], np.broadcast_to(z[:, None], (9, 11))], -1)
    return skin(m, net, SHELL, lambda p: torn(p, 47, 1.6, .15), refine=1)


def _deck_beam(m, y, sunk):
    """One beam across her, in two pieces where a hatch lies in its way; sunk is how far one end has come down."""
    w, top = float(half_width(y, deck(y))) - .2, float(deck(y)) - .2
    open_ = any(abs(y - h) < long + .2 for h, long, _ in HATCHES)
    for a, b in [(-w, -3.3), (3.3, w)] if open_ else [(-w, w)]:
        if b - a > .5:
            beam(m, OLD, (a, y, top), (b, y, top - sunk), .1, .26, tint="#70503f", cut=2.5, bevel=0, vary=.1)


def frames(m, y0, y1, seed, step=1.55):
    """Her ribs, some of them short, and the beams that carry her deck."""
    spare = m.dice.random((99, 3))
    for k, y in enumerate(np.arange(y0, y1, step)):
        z = np.array([.1, .5, 1.2, 2.3, 3.8, 5.4, float(deck(y)) - .15]) * 1.
        for way in (-1, 1):
            n = 7 if spare[k, 0] < .8 else 5
            ahead = 2.3 * np.clip(y / 36, 0, 1) ** 6 * (z / DEEP - .5)          # they rake with the shell, or they would stand out of it
            q = np.stack([way * np.clip(half_width(y, z) - .24, .05, 9), y + ahead, z], -1)[:n]
            sweep(m, OLD, oblong(.2, .09), q, up=(0, 1, 0), cut=2.5, caps="all", tint=m.pick(("#7d5644", "#5f4539", "#8c6650")), vary=.1)
        if spare[k, 1] < .88:
            _deck_beam(m, y, .5 if spare[k, 2] < .12 else 0)
    for x in (-3.3, 3.3):
        beam(m, OLD, (x, y0, 3.9), (x, y1 - 6, 3.9), .16, .22, tint="#604538", cut=3., bevel=0)


def coaming(m, y, long, wide):
    """The steel edge round a hatch, and a few of the boards that closed it."""
    z = float(deck(y))
    for a, b in (((-wide, y - long), (wide, y - long)), ((wide, y - long), (wide, y + long)), ((wide, y + long), (-wide, y + long)), ((-wide, y + long), (-wide, y - long))):
        beam(m, OLD, (*a, z + .42), (*b, z + .42), .09, .95, tint="#7a5644", cut=1.6, vary=.1)
        beam(m, OLD, (*a, z + .9), (*b, z + .9), .24, .08, tint="#69493a", cut=3., bevel=0)
    for k, turn in ((1, 4), (2, -7), (4, 12)):
        with m.at(0, y - long + k * 1.25, z + .95, turn=turn):
            beam(m, OLD, (-wide - .1, 0, 0), (wide + .1, 0, 0), .12, .3, tint="#73533f", cut=2., bevel=0)
    with m.at(-wide * .4, y + long * .55, z + 1.12, turn=5):
        for k in range(4):
            beam(m, "dock", (-1.4, k * .27, 0), (1.5 - .3 * k, k * .28, m.rnd(-.02, .03)), .25, .07, tint="#8f846c", vary=.12)


# the house on her stern -----------------------------------------------------------------------------------------------------------

def wall(m, a, b, z0, z1, gaps, seed, look=WALL):
    """One side of a deckhouse, outside on the right of the way from a to b, with its windows and doors: (along, sill, half width, height)."""
    a, b = np.array(a, float), np.array(b, float)
    long = np.linalg.norm(b - a)
    u, v = np.linspace(0, long, max(3, int(long / .85))), np.linspace(z0, z1, 5)
    net = np.stack([np.broadcast_to(a[0] + (b - a)[0] * u / long, (5, len(u))), np.broadcast_to(a[1] + (b - a)[1] * u / long, (5, len(u))), np.broadcast_to(v[:, None], (5, len(u)))], -1)
    way = (b - a) / long

    def holes(p):
        along = (p[:, :2] - a) @ way
        left = torn(p, seed, 1.5, .13)
        for x, sill, half, high in gaps:
            left = np.minimum(left, np.maximum(np.abs(along - x) - half, np.abs(p[:, 2] - sill - high / 2) - high / 2))
        return left
    return skin(m, net, look, holes, refine=1)


def house(m):
    """Three storeys narrowing upward, hollow: cabins, the saloon, the bridge. Doors a diver gets through on both sides, the bridge windows without their glass."""
    faces = []
    tiers = ((5.0, -33.6, -21.2, 7.5, 10.1), (4.3, -32.4, -22.4, 10.1, 12.5), (3.7, -28.4, -22.8, 12.5, 14.7))
    for k, (x, y0, y1, z0, z1) in enumerate(tiers):
        long = y1 - y0
        ports = [(v, z0 + 1., .3, .62) for v in np.arange(1.4, long - 1, 1.9)]
        doors = [(long * .52, z0 + .05, .62, 2.05)]
        glass = [(v, z0 + .95, .48, .85) for v in np.arange(.9, 2 * x - .5, 1.22)]
        row = [g for g in ports if abs(g[0] - long * .52) > 1.1] + doors
        faces += [wall(m, (x, y0), (x, y1), z0, z1, row, 61 + k), wall(m, (-x, y1), (-x, y0), z0, z1, row, 71 + k),
                  wall(m, (x + .02, y1 + .02), (-x - .02, y1 + .02), z0, z1 - .01, glass if k else [(x * .5, z0 + 1, .3, .62), (x * 1.5, z0 + .05, .65, 2.05)], 81 + k), wall(m, (-x - .02, y0 - .02), (x + .02, y0 - .02), z0, z1 - .01, [(x, z0 + .05, .65, 2.05)], 91 + k)]
        faces.append(roof(m, x + .55, y0 - .5, y1 + .8, z1, k))
        for px, py in ((x + .4, y1 + .6), (-x - .4, y1 + .6), (x + .4, y0 - .3), (-x - .4, y0 - .3)):
            rod(m, OLD, (px, py, z0 + .1), (px, py, z1), .06, 7, tint="#70503f")
    faces.append(funnel(m))
    return faces


def roof(m, x, y0, y1, z, k):
    """The deck over one storey, with the well of its stair."""
    u, v = np.linspace(-x, x, 11), np.linspace(y0, y1, max(6, int((y1 - y0) / 1.)))
    net = np.stack([np.broadcast_to(u, (len(v), 11)), np.broadcast_to(v[:, None], (len(v), 11)), np.full((len(v), 11), z + .04)], -1)
    well = lambda p: np.maximum(np.abs(p[:, 0] + 1.2) - .7, np.abs(p[:, 1] - (y0 + y1) / 2 + 1.5) - 1.) if k < 2 else np.full(len(p), 9.)
    return skin(m, net, PLATE, lambda p: np.minimum(torn(p, 101 + k, 1.7, .16), well(p)), refine=1)


def funnel(m):
    """Her stack: ochre with a black top, rusted through on one side, the top knocked askew."""
    a = np.linspace(0, math.tau, 25)
    z = np.linspace(12.5, 16.9, 8)
    net = np.stack([np.cos(a)[None] * 1.45 * np.ones((8, 1)), np.sin(a)[None] * 1.75 - 30.3 - .12 * (z[:, None] - 12.5), np.broadcast_to(z[:, None], (8, 25)) + .3 * np.sin(a)[None] * (z[:, None] > 16.5)], -1)

    def tone(p):
        band = np.abs(p[:, 2] - 15.2) < .28
        return np.where((p[:, 2] > 15.9)[:, None], light("#35332f"), np.where(band[:, None], light("#a8392c"), light(OCHRE)))
    look = Look("plates", tone, worn=.42, crust=.34, lump=.09, thick=.05, bare=OLD, bare_tint="#6b4a3a", rust="#84543c", curl=.3, width=.35, scrap=1., patch=1.6, seed=6.)
    return skin(m, net, look, lambda p: torn(p, 111, 1.9, .2))


# what lives on her ------------------------------------------------------------------------------------------------------------------

def dress(m, faces):
    above = lambda p: p[:, 2] > .4
    reef(m, faces, 75, above, 1.5, 1.5, ("fan", "fan", "rod", "fan"), .22)
    reef(m, faces, 55, above, .9, .8, ("fan", "rod", "head"), .25)
    shaggy(m, faces, 230, .9, above)
