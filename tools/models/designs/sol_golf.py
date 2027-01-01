"""Palm Grove, the six short holes of Isla Paraíso: the three greens that its holes share, each used twice. The club house is in sol_golf_club.py, the sights of the other cays
in sol_golf_pigs.py, sol_golf_conchs.py and sol_golf_road.py.

Golfers are set down within five metres of a green's middle, .45 above the land, so the putting surface lies at .42 there and nothing but the flag stands on it.

            shape                        sand                                     what one sees from afar       seat             tee markers
    1       a kidney                     two shallow ones, a sea grape's shade    the sea grape, land crabs     slatted bench    conchs
    2       long, on the slant, high     a deep one shored up with sleepers       the sleepers, the ship's bell a slab of coral  painted coconuts
    3       round, a step across it      four small pots on a string              the scarecrow in a club shirt a boat's transom net floats
"""
import math

import numpy as np

from parts import furniture_light, plants, plants_more
from parts.leaves import cards
from shop.order import model
from shop.solids import beam, box

from . import sol_golf_things as things
from .sol_golf_ground import Bunker, Land, away, ground, sand, tufts


def _grape():
    """The first: nearly flat, sand before it and behind it."""
    return Land([(11, 0), (10.4, 5.4), (6.6, 8.6), (-.5, 8.8), (-7, 8.7), (-10.4, 5), (-11, -1), (-9.8, -6), (-4.6, -8.6), (2, -8.5), (7.6, -8.2), (10.6, -4.6)],
                [(7, 1), (5.4, 4.8), (1, 5), (-3, 4), (-6.2, 4.4), (-7.7, 1), (-6.2, -3.4), (-1.6, -4.7), (2, -3.7), (5.4, -4.2)],
                [Bunker([(-2.4, 7), (-4.6, 7.7), (-7.3, 7.4), (-8.3, 6.2), (-6.4, 5.7), (-4.2, 5.7)], lip=.14, face=-80, more=.16),
                 Bunker([(9.4, 2), (8.3, .6), (8.1, -1.6), (8.6, -3.6), (10, -3), (10.2, -.4)], lip=.1, face=180, more=.22)],
                humps=[(-8.6, -4.4, 3.4, .85), (-5.5, 8.4, 2.4, .25), (10, -5.4, 2.6, .5)], tiers=[(-5.4, .5, 4., .1)], tee=(5.1, -6.6, 6, 3.2, 1.9), cup=(-1.1, 2.3), stripes=(28, 1.15),
                worn=[(7.3, 5.5, 1.), (8.6, 4.4, .7), (5.4, -5.3, .8)])


def _sleepers():
    """The second: stands over its bunker like a quay."""
    return Land([(11, -.5), (10.7, 5.4), (7, 8.7), (0, 8.8), (-6.6, 8.6), (-10.6, 6), (-11.2, 0), (-10.5, -5.4), (-6, -8.5), (1, -8.7), (7.5, -8.4), (10.4, -5)],
                [(8, 3.6), (5.4, 6), (1, 4.9), (-3, 4.8), (-5.8, 3.4), (-6.4, .4), (-6.3, -3), (-4.6, -5.4), (-1, -5.4), (2, -4.2), (5.4, -3.6), (8, -.6)],
                [Bunker([(-7.3, 3.6), (-7.2, .6), (-7.2, -2.6), (-7.6, -4.9), (-9.4, -4.7), (-10.1, -2), (-10.2, 1.6), (-9.2, 4.4)], floor=.12, lip=.05, face=0, more=.55, rake=.15),
                 Bunker([(6.4, -6.9), (4.6, -5.8), (2.9, -6.4), (3, -7.5), (4.8, -7.8)], lip=.16, face=95, more=.2)],
                humps=[(1.5, 8., 3., .55), (-1.5, -7.6, 2.4, .3)], tiers=[(6.3, 2.5, 3.5, .12)], tee=(7.9, 7., -24, 2.6, 1.7), cup=(1.9, -1.2), stripes=(-52, 1.2),
                worn=[(-3.2, 6.7, 1.), (-1.5, 6.8, .7), (9.3, -2.2, .7), (6.6, 7.4, .6)])


def _pots():
    """The third: round, a step across it, and little pits round its foot like beads."""
    pot = lambda x, y, r, face: Bunker([(x + r * k * math.cos(a), y + r * k * math.sin(a)) for a, k in zip(np.arange(7) * math.tau / 7, (1, 1.08, .94, 1.05, .97, 1.1, .95))], lip=.17, face=face, more=.34, rake=.15)
    return Land([(11, .6), (10, 5.6), (5.8, 8.6), (-1, 8.9), (-7.4, 8.2), (-10.7, 4.4), (-11.1, -1.4), (-9.8, -6.4), (-4.8, -8.9), (2, -8.7), (8, -8.2), (10.7, -4.4)],
                [(7.2, 1.4), (5.5, 5.2), (1, 6.3), (-4, 5.4), (-6.7, 2.2), (-6.4, -2.4), (-3.9, -4.9), (1, -5.3), (5.2, -4.2), (7.2, -1.6)],
                [pot(-9.2, -1.4, 1.2, 10), pot(-7.9, -5.1, 1.25, 35), pot(-4.3, -7.2, 1.2, 65), pot(9.1, -1.1, 1.25, 180)],
                humps=[(-7.4, 6.2, 2.9, .6), (7.2, 7., 2.3, .25)], tiers=[(5.2, 4., 4.4, .17)], tee=(-2.7, 7.55, 5, 3., 1.5), cup=(.6, 2.6), stripes=(84, 1.1),
                worn=[(4.9, -6.5, 1.), (2.7, -6.8, .7), (-4.6, 7., .7), (-6.9, 5.3, .6)])


@model("sol_golf_green_{:02d}", (1, 2, 3), dirt=.35, ground=None)
def green(m, n):
    """One of the three greens: the ground, the sand, the grass nobody mows, and what stands about."""
    land = (_grape, _sleepers, _pots)[n - 1]()
    ground(m, land)
    (_first, _second, _third)[n - 1](m, land)


def _first(m, land):
    """Nobody has the heart to cut the sea grape, and the land crabs have been given stakes of their own."""
    a, b = land.bunkers
    sand(m, land, a), sand(m, land, b, steps=[(9.1, -1.9), (9.35, -1.3), (9.1, -.7), (9.4, -.15)])
    things.flagstick(m, land, "#c8433a", "#f3ead2", 35)
    for x, y, r, s in ((-8.7, -4.3, 1.5, 2.7), (-7.6, -5.2, 1.3, 2.2), (-9.2, -3., 1.1, 1.7)):
        plants_more.shrub(m, "seagrape", s, r * 1.5, x=x, y=y, z=land.on(x, y) - .05, plain=s < 2)
    for x, y, w, h in ((-8.2, -4.9, 1.5, 1.25), (-8.9, -3.7, 1.2, .95)):
        with m.at(x, y, land.on(x, y) - .3):
            plants.bush(m, "seagrape", w, h, plain=True)
    _fallen(m, land, -8., -4., 2.6, 34)
    furniture_light.bench(m, 8., 6., land.on(8, 6) - .02, 1.5, 125, GREEN)
    things.mapboard(m, land, 6.1, 7.5, land.on(6.1, 7.5), 155, line="Los cangrejos|tienen preferencia"), things.washer(m, 9.1, 4.5, land.on(9.1, 4.5), 110, "#c8433a")
    things.markers(m, land, "conch", 6, 5.1, -6.5)
    things.stakes(m, land, [(-9.6, 1.2), (-9., 2.5), (-9.9, 2.6), (.6, 7.4)])
    things.rake(m, (-3.2, 8.5, land.on(-3.2, 8.5) + .04), (-1.5, 7.5, land.on(-1.5, 7.5) + .07))
    _balls(m, land, [(-.1, 1.2), (-2.6, 1.7), (3.9, -1.7)]), things.ball(m, 9.5, .2, .19)
    tufts(m, land, 110, clear=[(8, 6, 1.1), (6.1, 7.5, .8), (9.1, 4.5, .6)], tall=[(9.7, -5.2, 1.1, 9), (-6, -7.6, .9, 7)])


def _second(m, land):
    """Sleepers from the old sugar railway hold up the green, and a bell tells those on the tee that it is clear."""
    a, b = land.bunkers
    sand(m, land, a, steps=[(-9.2, 2.9), (-8.9, 2.3), (-9., 1.7), (-8.6, 1.3)]), sand(m, land, b)
    _shored(m, land, a)
    things.flagstick(m, land, "#e9b93c", "#2c5a45", 130)
    things.bell(m, 9.6, -3.2, land.on(9.6, -3.2), 70)
    things.stonebench(m, -3.4, 7.5, land.on(-3.4, 7.5) - .02, 176), things.mapboard(m, land, -5.9, 7.5, land.on(-5.9, 7.5), 200, line="Toque la campana|al salir", tint="#31506f")
    things.washer(m, -1.7, 7.5, land.on(-1.7, 7.5), 170, "#31506f", "yellow"), things.markers(m, land, "coconut", -24, 7.9, 7.)
    things.rake(m, (-10.5, -3.6, land.on(-10.5, -3.6) + .05), (-10.7, -1.4, land.on(-10.7, -1.4) + .07))
    _balls(m, land, [(2.6, -.4), (-3.1, 1.2)]), things.ball(m, -8.5, 1.15, .2), things.bucket(m, 6.1, 7.6, land.on(6.1, 7.6))
    for x, y, w, n in ((1.6, 8., 1.7, 11), (2.9, 7.7, 1.1, 8), (.5, 8.2, 1.2, 9)):
        with m.at(x, y, land.on(x, y) - .1):
            plants.fanpalm(m, w, n, plain=True)
    tufts(m, land, 90, clear=[(-3.4, 7.5, 1.1), (-5.9, 7.5, .7), (-1.7, 7.5, .5), (9.6, -3.2, .9), (6.1, 7.6, .4)], tall=[(9.6, -5.6, 1., 6), (-9.5, 5.9, 1., 9), (-6.9, -7.4, .9, 7)])


def _shored(m, land, bunker):
    """The steep side of the deep bunker: railway sleepers set on end, no two sawn off alike, and the three that were left over."""
    way = bunker.loop - bunker.middle
    angle = np.degrees(np.arctan2(way[:, 1], way[:, 0] * 3.2))
    line = bunker.loop[np.argsort(angle)][np.sort(angle).searchsorted(-66):np.sort(angle).searchsorted(66)]
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    for s in np.arange(.11, run[-1], .232):
        x, y = (np.interp(s, run, line[:, k]) for k in (0, 1))
        u, v = (np.interp(s + .1, run, line[:, k]) - np.interp(s - .1, run, line[:, k]) for k in (0, 1))
        with m.at(x - .07, y, 0, turn=math.degrees(math.atan2(v, u)), lean=m.rnd(-1.5, 1.5)):
            box(m, "dock", (-.112, -.06, .02), (.112, .07, land.on(x, y) + m.rnd(.03, .13)), bevel=.012, cut=3., tint=m.pick(("#c9bda8", "#a89a86", "#d8cfbf", "#8f8272")))
    for k, (x, y) in enumerate(((-6.9, 6.2), (-6.7, 6.5), (-6.85, 6.33))):
        z = land.on(x, y) + .05 + .15 * (k == 2)
        beam(m, "dock", (x - 1., y - .12 * k, z), (x + 1., y + .1, z + .02), .24, .14, bevel=.012, tint="#a89a86")


def _third(m, land):
    """Gulls used to sit on this one by the dozen. Since the greenkeeper put up his brother in law they don't."""
    for k, steps in zip(land.bunkers, ((), (), [(-4.4, -7.9), (-4.2, -7.4), (-4.5, -7.)], ())):
        sand(m, land, k, steps=steps)
    things.flagstick(m, land, "#3f74a8", "#f3ead2", 205)
    things.scarecrow(m, -7.5, 6.1, land.on(-7.5, 6.1), 215)
    things.boatbench(m, 4.9, -7.5, land.on(4.9, -7.5) - .02, 8), things.mapboard(m, land, 7.5, -6.7, land.on(7.5, -6.7), 42, line="No dé de beber|al espantapájaros", tint="#8f3f38")
    things.washer(m, 2.9, -7.5, land.on(2.9, -7.5), 185, "#e9b93c", "aqua"), things.markers(m, land, "float", 5, -2.7, 7.6)
    things.rake(m, (-6.3, -7.2, land.on(-6.3, -7.2) + .06), (-5.9, -5.2, land.on(-5.9, -5.2) + .07))
    _balls(m, land, [(1.9, 3.6), (-.7, 1.), (-3.8, -1.2), (.5, 2.35)]), things.ball(m, -4.5, -6.85, .21)
    _mower(m, 9.5, 3.4, land.on(9.5, 3.4), 200)
    tufts(m, land, 100, clear=[(4.9, -7.3, 1.1), (7.5, -6.7, .7), (2.9, -7.5, .5), (-7.5, 6.1, .5), (9.5, 3.4, .9)], tall=[(-9.2, 5.3, 1., 8), (9.7, -4.6, .8, 6), (-9.6, 2.9, .7, 5), (6.9, 7.3, .9, 7)])


def _fallen(m, land, x, y, r, n):
    """Sea grape leaves lying as they fell, red and brown, on the slope under the bush."""
    a, k = m.dice.uniform(0, math.tau, n), r * m.dice.random(n) ** .5
    q = np.column_stack([x + k * np.cos(a), y + k * np.sin(a)])
    q = q[(away(q, land.edge) < -.1) & (away(q, land.fringe) > .25)]
    up, a = land.normals(q), a[:len(q), None] * 3
    cards(m, "fallen", np.column_stack([q, land.height(*q.T) + .012]), np.column_stack([np.cos(a), np.sin(a), 0 * a]), up, .2, .2, tone=m.dice.uniform(.8, 1.1, len(q)))


def _balls(m, land, spots):
    for x, y in spots:
        things.ball(m, x, y, land.on(x, y))


def _mower(m, x, y, z, turn):
    """A hand mower left where the morning got too hot: reel, rollers, grass box and a handle with a cap hung on it. 400 triangles."""
    from shop.solids import lathe, rod, tube
    with m.at(x, y, z, turn=turn):
        with m.at(0, 0, 0, lean=90):
            for a, b, r, c in ((.14, -.3, .09, "#2b2f2c"), (.1, .22, .055, "#c9a24a")):
                lathe(m, "steel", [(0, -.28), (r, -.28), (r, .28), (0, .28)], -a, -b, 0, 12, tint=c)
            for k in range(5):
                a = k * math.tau / 5
                rod(m, "steel", (-.14 + .08 * math.cos(a), .02 + .08 * math.sin(a), -.27), (-.14 + .08 * math.cos(a + .8), .02 + .08 * math.sin(a + .8), .27), .01, 4, tint="silver")
        for s in (-1, 1):
            box(m, "steel", (s * .3 - .012, -.3, .05), (s * .3 + .012, .32, .3), bevel=.008, tint="#a53a30")
            tube(m, "steel", [(s * .28, -.1, .27), (s * .26, -.75, .72), (s * .2, -1.15, .98)], .016, 6, tint="#2b2f2c")
        rod(m, "rubber", (-.24, -1.15, .98), (.24, -1.15, .98), .02, 7, tint="charcoal"), box(m, "steel", (-.29, -.12, .28), (.29, .1, .36), bevel=.02, tint="#a53a30")
        box(m, "canvas", (-.27, .33, .08), (.27, .72, .34), bevel=.03, hide="t", tint="#3f5a45"), box(m, "leaves", (-.25, .35, .1), (.25, .7, .31), bevel=.03, tint="#cfe08a")


GREEN = things.GREEN
