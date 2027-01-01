"""The lagoon pool of the Palacio del Sol, where the children are: sand that runs into the water, an island with a slide that winds round a little tower, a bar one swims to,
and a bridge that everybody jumps from, though a sign forbids it."""
import math

import numpy as np

from parts.beach import beach_ball, inflatable, lilo, shower, swim_ring
from parts.furniture import lifeguard_chair, lounger, umbrella
from parts.mouldings import blocks
from parts.plants_more import palm
from parts.pools import pool_ladder
from parts.resort import torch
from parts.thatch import thatch
from shop.letters import lay, moved, raised
from shop.order import model
from shop.solids import lathe, rod

from .palacio_kit import CORAL, GOLD, TURQUOISE, WHITE
from .palacio_sea import dolphin, dome, scallop, seahorse
from .palacio_water import DECK, FLOOR, STONE, WATER, Lagoon, basin, beach, deck, hedges, jet, planter, span, stones, under_water

ISLE, BAR = (7.68, 0.), (-10.9, 0.)


@model("sol_lagoon_pool_01", dirt=.35, rays=20)
def lagoon(m, n):
    pool = Lagoon(8)
    basin(m, pool, lambda x, y: np.clip((x + 9) / 20, 0, 1) * np.clip(1.25 - np.hypot(x - ISLE[0], y) / 24, 0, 1) + .15)
    stones(m, pool, gaps=((16.6, 21.6),)), deck(m, pool, paints=("#f0a888", "#f6ead6", "#f6ead6", "#8fcfc4", "#f6ead6")), beach(m, pool, 16.4, 21.8)
    under_water(m, pool, [t for t in range(0, 30, 2) if not 16 <= t <= 22]), sun_below(m), island(m), slide(m), bar(m)
    x, y, _ = pool.at(6.1, -.2)
    span(m, (x, y + .3), (ISLE[0] - .3, 3.2), rise=.95, z1=.72)
    beds(m, pool), round_about(m, pool), toys(m), hedges(m, pool, ((6., 8.7), (10.2, 13.1), (25.6, 29.4)), .7)


def island(m):
    """A heap of smooth rocks with sand on top, two palms, and water that falls between the stones."""
    x, y = ISLE
    a = np.linspace(0, math.tau, 31)
    r = 1 + .05 * np.sin(a * 5) + .035 * np.sin(a * 9 + 1)
    r[-1] = r[0]
    ring = lambda far, z: np.column_stack([x + far * r * np.cos(a), y + far * r * np.sin(a), np.full(31, z)])
    m.grid("sand", np.stack([ring(3.5, .58), ring(3.0, .70), ring(1.5, .76), ring(.01, .78)]), tint="#f1ddb9")
    for k in range(26):
        t, big = math.tau * k / 26 + m.rnd(-.05, .05), m.rnd(.55, .95)
        _rock(m, x + 3.75 * math.cos(t), y + 3.75 * math.sin(t), FLOOR, big, m.rnd(.62, .95))
    for t, big, high in ((3.5, 1.25, 1.75), (3.95, 1.0, 1.35), (3.1, .95, 1.2), (.35, .9, 1.1)):
        _rock(m, x + 2.5 * math.cos(t), y + 2.5 * math.sin(t), .5, big, high)
    for d in (-.18, .0, .18):                                    # the waterfall
        jet(m, (x - 2.75 + d * .3, y - 1.15 + d), (x - 4.3, y - 1.9 + d * 1.5), 1.95, 1.75, WATER, .14)
    palm(m, 3.7, (.9, .5), long=2.1, x=x + 1.9, y=y + 1.9, z=.6, plain=True), palm(m, 3.4, (1.1, -.5), long=2., x=x + 2.3, y=y - 1.5, z=.6, plain=True)


def sun_below(m):
    """A laughing sun of small tiles on the floor: one sees it from the balconies, and swims over its nose."""
    a = np.linspace(0, math.tau, 33)
    def flat(r, z, tint, x=0., y=0.):
        m.put("smooth", [(x, y, z), *np.column_stack([x + r * np.cos(a), y + r * np.sin(a), np.full(33, z)])], [(0, j, j + 1) for j in range(1, 33)], tint=tint)
    with m.at(-2.2, -7.2, FLOOR, turn=8):
        for k in range(16):
            t, far, half = math.tau * k / 16, 3.9 if k % 2 else 3.2, .12
            m.put("smooth", [(2.15 * math.cos(t - half), 2.15 * math.sin(t - half), .012), (far * math.cos(t + .06), far * math.sin(t + .06), .012), (2.15 * math.cos(t + half), 2.15 * math.sin(t + half), .012)], [(0, 1, 2)], tint="#c93a00" if k % 2 else "#f09400")
        flat(2.0, .016, "#f0a000")
        for s in (-1, 1):
            flat(.24, .026, "#2a0f08", s * .68, .5), flat(.3, .021, "#c42a00", s * 1.15, -.35)
        t = np.radians(np.linspace(205, 335, 13))
        m.grid("smooth", [np.column_stack([r * np.cos(t), r * np.sin(t) + .15, np.full(13, .026)]) for r in (1.36, 1.1)], tint="#2a0f08")


def _rock(m, x, y, z, r, high):
    """A boulder worn smooth. 84 triangles."""
    n = 9
    a = np.linspace(0, math.tau, n + 1)
    lump = 1 + m.dice.normal(0, .09, (4, n + 1))
    lump[:, -1] = lump[:, 0]
    net = np.stack([np.column_stack([x + r * f * k * np.cos(a), y + r * f * k * np.sin(a), z + high * np.full(n + 1, h) * (1 if h in (0, 1) else k.mean())]) for (f, h), k in zip(((1., 0), (1.02, .45), (.72, .84), (.02, 1.)), lump)])
    m.grid("stone", net, tint=m.pick(("#cdb894", "#d8c6a6", "#bfa987")))


def _helix(t):
    """The line of the slide: from the little tower once and a quarter round it, and out into the water."""
    a = math.radians(95) + 7.9 * t
    far = 1.55 + 1.5 * np.clip(t * 4, 0, 1) + 1.55 * np.clip((t - .70) / .3, 0, 1) ** 1.3
    return np.column_stack([ISLE[0] + far * np.cos(a), ISLE[1] + far * np.sin(a), 3.12 - 2.72 * t ** .92])


def slide(m):
    """The tower under its dome, steps that climb round it inside, and the chute, yellow without and white within."""
    x, y = ISLE
    t = np.linspace(0, 1, 46)
    p = _helix(t)
    way = np.gradient(p, axis=0)
    side = np.column_stack([way[:, 1], -way[:, 0], np.zeros(46)])
    side = side / np.linalg.norm(side, axis=1)[:, None]          # away from the tower
    arc = [(.46 * math.sin(b), .50 - .50 * math.cos(b)) for b in np.radians(np.linspace(-100, 100, 9))]
    net = np.stack([p + side * s + (0, 0, h) for s, h in arc], 1)
    m.both("gloss", net, tint="#fbf3df", under="#f2b632", thick=.03)
    for k in (0, -1):
        edge = np.stack([p + side * arc[k][0] * .985 + (0, 0, arc[k][1] - .06), p + side * arc[k][0] * 1.10 + (0, 0, arc[k][1] + .0), p + side * arc[k][0] + (0, 0, arc[k][1] + .05), p + side * arc[k][0] * .985 + (0, 0, arc[k][1] - .06)], 1)
        m.both("gloss", edge, tint=CORAL)
    for j, far in ((0, -.02), (-1, .02)):                         # its two ends, rolled over
        t0 = way[j] / np.linalg.norm(way[j])
        m.both("gloss", np.stack([[p[j] + t0 * far + side[j] * s * f + (0, 0, h * f - .035) for s, h in arc] for f in (.97, 1.09)]), tint=CORAL)
    for j in range(7, 44, 6):
        rod(m, "steel", (*p[j, :2], .1), (*p[j, :2], p[j, 2] + .02), .05, 7, tint=WHITE)
    _tower(m, x, y)


def _tower(m, x, y):
    lathe(m, "stucco", [(.85, .5), (.85, 2.95)], x, y, 0, 16, tint=CORAL), lathe(m, "smooth", [(.85, 2.9), (1.35, 3.02), (1.35, 3.16), (0, 3.16)], x, y, 0, 20, limit=40, tint=WHITE)
    for k in range(13):                                          # steps in a screw round the tower's foot
        with m.at(x, y, 0, turn=-150 + k * 21):
            blocks(m, "smooth", [(.82, -.24, .72 + .185 * k)], [(1.62, .24, .82 + .185 * k)], "klrftb", TURQUOISE if k % 2 else WHITE)
            rod(m, "steel", (1.55, 0, .8 + .185 * k), (1.55, 0, 1.7 + .185 * k), .018, 5, tint=WHITE)
    for k in range(6):
        t0 = math.radians(60 * k + 35)
        lathe(m, "smooth", [(.07, 3.16), (.055, 3.3), (.055, 4.55), (.09, 4.63)], x + 1.12 * math.cos(t0), y + 1.12 * math.sin(t0), 0, 7, tint=WHITE)
    rail = [math.radians(d) for d in np.linspace(125, 390, 14)]
    for a, b in zip(rail, rail[1:]):
        for z in (3.55, 3.95):
            rod(m, "steel", (x + 1.2 * math.cos(a), y + 1.2 * math.sin(a), z), (x + 1.2 * math.cos(b), y + 1.2 * math.sin(b), z), .02, 5, end="none", tint=GOLD)
    lathe(m, "smooth", [(0, 4.62), (1.25, 4.62)], x, y, 0, 18, tint=WHITE)          # the ceiling runs into the underside of the dome's cornice
    lathe(m, "lamp", [(0, 4.42), (.12, 4.5), (.12, 4.62)], x, y, 0, 10, tint="#ffe0a8")
    with m.at(x, y, 4.61, size=.74):
        dome(m, 0, 0, 0, 1.58, .84, tip=.2, seg=18, ribs=9, drum=.2, rows=6)
    with m.at(x, y, 0, turn=180), m.at(0, -.85, 0):
        scallop(m, 0, 2.05, .6, -.01, .22, 9, WHITE, GOLD, rows=4)


def bar(m):
    """Under a roof of palm leaves, stools that stand in the water round three sides of the counter."""
    x, y = BAR
    with m.at(x, y, 0):
        thatch(m, 7.6, 3.5, 2.85, 1.6, over=.75, plain=True)
        blocks(m, "stone", [(-3.3, -1.5, FLOOR)], [(3.3, 1.5, .42)], "klrft", "#e6d3b3")
        for a in (-3.7, 0., 3.7):
            for b in (-1.7, 1.7):
                rod(m, "paint", (a, b, FLOOR), (a, b, 2.95), .085, 8, end="none", tint="#b98d5f")
        for lo, hi in (((-3.2, 1.0, .42), (3.2, 1.35, 1.28)), ((-3.2, -1.35, .42), (3.2, -1.0, 1.28)), ((-3.2, -1.0, .42), (-2.85, 1.0, 1.28))):
            blocks(m, "stucco", [lo], [hi], "klrf", "#f4e6cf")
        for lo, hi in (((-3.45, .9, 1.28), (3.35, 1.62, 1.36)), ((-3.45, -1.62, 1.28), (3.35, -.9, 1.36)), ((-3.45, -.9, 1.28), (-2.75, .9, 1.36))):
            blocks(m, "varnish", [lo], [hi], "klrftb", "#c98d52")
        _fronts(m), _bottles(m)
        for a in (-2.4, 2.4):
            lathe(m, "lamp", [(0, 2.12), (.12, 2.2), (.1, 2.38), (0, 2.42)], a, 0, 0, 9, tint="#ffd79a"), rod(m, "steel", (a, 0, 2.4), (a, 0, 3.6), .008, 4, tint="charcoal")


def _fronts(m):
    """Both long sides: waves in blue tile, stools before them, the name on the eaves."""
    for turn in (0, 180):
        with m.at(turn=turn):
            at = np.linspace(-3.15, 3.15, 37)
            top = .72 + .16 * np.abs(np.sin(at * 2.4))
            m.grid("smooth", np.stack([np.column_stack([at, np.full(37, -1.356), np.full(37, .44)]), np.column_stack([at, np.full(37, -1.356), top])]), tint=TURQUOISE)
            for a in np.linspace(-2.7, 2.7, 6):
                _stool(m, a, -2.05)
            with m.at(0, -2.66, 2.30):
                blocks(m, "paint", [(-1.5, .0, -.26)], [(1.5, .05, .3)], "klrftb", "#8a5f38"), raised(m, "gloss", lay("LA CONCHA", "motel", .36), .03, 0, "#ffe9c2", soft=0)
                blocks(m, "steel", [(a - .012, .02, .28) for a in (-1.2, 1.2)], [(a + .012, .044, .75) for a in (-1.2, 1.2)], "klrf", "charcoal")
    for b in (-.6, .6):
        _stool(m, -4.0, b)


def _stool(m, x, y):
    """A mushroom of stone that stands in the water, with a tiled seat."""
    lathe(m, "smooth", [(.16, FLOOR), (.11, .2), (.11, .62), (.21, .70), (.215, .76), (0, .775)], x, y, 0, 11, limit=50, tint=m.pick(("#f4f0e6", "#f4f0e6", CORAL)))


def _bottles(m):
    """What the barman works with: a low island with bottles on two steps, glasses, limes in a bowl."""
    blocks(m, "bare", [(-1.6, -.26, .42), (-1.45, -.16, 1.2)], [(1.6, .26, 1.2), (1.45, .16, 1.42)], "klrft", "#a9835a")
    for z, ys in ((1.2, (-.21, .21)), (1.42, (-.07, .07))):
        for y in ys:
            for x in np.linspace(-1.35, 1.35, 11):
                r, h = m.rnd(.03, .042), m.rnd(.2, .28)
                lathe(m, "gloss", [(r, z), (r, z + h * .62), (r * .36, z + h * .78), (r * .36, z + h), (0, z + h)], x + m.rnd(-.03, .03), y, 0, 6, limit=50, tint=m.pick(("#5d8a5f", "#c98a3a", "#e8ece2", "#7a3b2c", "#4f8f9a")))
    for x in (-2.2, .4, 1.9):
        lathe(m, "gloss", [(.05, 1.36), (.13, 1.44), (.12, 1.45), (0, 1.40)], x, 1.25, 0, 9, limit=50, tint="#b7cf5a")
    for x in (-1.6, -1.5, 2.6):
        lathe(m, "glass", [(.03, 1.36), (.045, 1.5), (.04, 1.5), (0, 1.38)], x, -1.25, 0, 8, limit=50, tint="#ffd9a0", fade=.6)


def beds(m, pool):
    """Loungers in yellow and coral, in twos under sunshades; the best places have been taken since seven by towels."""
    for k, t in enumerate((1.2, 3.1, 8.2, 10., 11.8, 23.4, 25.2, 27., 28.8)):
        x, y, turn = pool.at(t, 2.1)
        pads = (("yellow", CORAL), (CORAL, "yellow"), (TURQUOISE, "yellow"))[k % 3]
        with m.at(x, y, DECK, turn=turn):
            for s, pad in zip((-.85, .85), pads):
                lounger(m, s, m.rnd(-.08, .08), 0, m.rnd(-4, 4), "white", pad, up=m.pick((20, 38, 52)), towel=m.pick((None, "white", "sky", "coral")), plain=True)
            umbrella(m, 0, .75, 0, 1.45, tints=("coral", "butter") if k % 2 else ("teal", "white"), up=k != 4, plain=True)
            blocks(m, "gloss", [(-.2, -.1, 0)], [(.2, .3, .42)], "klrft", WHITE)


def round_about(m, pool):
    """What stands on the deck: palms in round beds, the lifeguard over his tower's shade, showers, the hut with the towels, a mushroom that rains on the little ones."""
    for t, out, rx, ry, tree in ((2.1, 3.3, 1.5, 1.1, 3.9), (9.1, 3.4, 1.7, 1.1, 3.7), (13.6, 2.9, 1.3, 1.1, 4.0), (24.3, 3.4, 1.4, 1.0, 3.6), (29.7, 3.2, 1.2, 1.1, 0)):
        x, y, turn = pool.spot(t, out, ry + .07)
        planter(m, x, y, rx, ry, turn=turn, tree=tree, paint="#f3d6c8")
    x, y, turn = pool.at(22.6, 1.5)
    lifeguard_chair(m, x, y, DECK, turn + 180, 2.1)
    for t in (14.9, 15.5):
        x, y, turn = pool.at(t, 1.5)
        shower(m, x, y, DECK, turn, board=("coral", "white", "bands"))
    hut(m, *pool.spot(5., 2.4, 1.5)), mushroom(m, 15.6, -7.6), mushroom(m, 18.6, -4.4, .8)
    for t in (4., 12.7, 26.1):
        x, y, turn = pool.at(t, .05)
        pool_ladder(m, x, y, STONE, turn + 180, deep=.3, steps=1)
    for t, turned in ((17.1, 30), (21.3, -30)):
        x, y, turn = pool.at(t, .6)
        _rock(m, x, y, .1, .7, .75), _rock(m, x + .7, y + .5, .05, .5, .5)
    for t, out in ((16.3, 1.5), (18.3, 3.1), (20.2, 3.1), (21.9, 1.4)):
        x, y, turn = pool.at(t, out)
        torch(m, x, y, DECK)
    x, y, turn = pool.at(7.6, .9)
    with m.at(x, y, DECK, turn=turn):                            # a dolphin that spouts into the deep end
        blocks(m, "smooth", [(-.55, -.45, 0)], [(.55, .45, .62)], "klrft", CORAL), dolphin(m, 0, 0, .95, -90, 18, 2.1)
    a = np.array((x, y)) - 1.0 * np.array((-math.sin(math.radians(turn)), math.cos(math.radians(turn))))
    b = a - 1.9 * np.array((-math.sin(math.radians(turn)), math.cos(math.radians(turn))))
    jet(m, a, b, 1.75, 1.15, WATER, .08)


def hut(m, x, y, turn):
    """Towels against a deposit: a little house in two blues with a flap, shelves full of white rolls, and the rules, which are many."""
    with m.at(x, y, DECK, turn=turn):
        for lo, hi in (((-1.5, .0, 0), (-1.38, 1.5, 2.2)), ((1.38, .0, 0), (1.5, 1.5, 2.2)), ((-1.38, 1.4, 0), (1.38, 1.5, 2.2)), ((-1.38, .0, 0), (1.38, .1, .95))):
            blocks(m, "stucco", [lo], [hi], "klrft", TURQUOISE)
        blocks(m, "gloss", [(-1.6, -.25, .95), (-1.75, -.9, 2.2), (-1.38, 1.0, 1.3), (-1.38, 1.0, 1.72)], [(1.6, .2, 1.02), (1.75, 1.7, 2.32), (1.38, 1.4, 1.34), (1.38, 1.4, 1.76)], "klrftb", WHITE)
        for z in (1.02, 1.34, 1.76):
            for a in np.linspace(-1.2, 1.2, 8):
                with m.at(a, 1.02, z + .12, tip=90):
                    lathe(m, "canvas", [(0, 0), (.12, 0), (.12, .34)][::1], 0, 0, -.34, 7, limit=50, tint=m.pick((WHITE, WHITE, CORAL, "#f0c04a")))
        raised(m, "gloss", moved(lay("TOALLAS", "motel", .3), 0, 2.26), .03, -.9, CORAL, soft=0, back=True)
        scallop(m, 0, 2.34, .62, -.6, .24, 9, WHITE, GOLD, rows=4, back=True)
        with m.at(0, 1.5, 0, turn=180):                          # its back, which everybody sees who comes from the house
            scallop(m, 0, .42, 1.1, 0, .2, 13, WHITE, GOLD, rows=5), raised(m, "gloss", moved(lay("PISCINA", "motel", .26), 0, 1.84), .03, 0, "#fff3dc", soft=0)
        lathe(m, "lamp", [(0, 2.04), (.11, 2.08), (.11, 2.2)], 0, .6, 0, 10, tint="#ffe0a8")
        with m.at(2.1, .3, 0):
            lathe(m, "plastic", [(.34, 0), (.4, .7), (.42, .72), (.36, .7), (.3, .5), (0, .55)], seg=12, limit=50, tint="#f4f0e6")
    with m.at(x, y, DECK, turn=turn + 8), m.at(-2.6, -.3, 0):
        blocks(m, "gloss", [(-.04, 0, 0), (-.45, -.03, 1.15)], [(.04, .05, 1.2), (.45, 0, 2.0)], "klrftb", WHITE)
        for k, (word, tint) in enumerate((("NO CORRER", "#c0392b"), ("NO SALTAR", "#c0392b"), ("DEL PUENTE", "#c0392b"))):
            raised(m, "gloss", moved(lay(word, "plain", .14, fine=.05), 0, 1.82 - k * .24), .006, -.03, tint, soft=0)
        with m.at(0, .0, 0, turn=180):
            raised(m, "gloss", moved(lay("LAGUNA", "motel", .2, fit=(.8, .2)), 0, 1.72), .006, 0, TURQUOISE, soft=0), scallop(m, 0, 1.22, .34, 0, .15, 9, CORAL, None, rows=3)
    with m.at(x, y, DECK, turn=turn), m.at(-1.95, .55, 0):        # what was lost and is to be had again: rings on a post
        lathe(m, "gloss", [(.26, 0), (.26, .04), (.035, .07), (.035, 1.15), (.06, 1.2), (0, 1.24)], seg=9, limit=50, tint=WHITE)
        for k, tints in enumerate((("coral", "white"), ("yellow", "white"), ("teal", "white"))):
            swim_ring(m, .05 - .05 * (k % 2), .03 * k, .15 + .19 * k, 40 * k, .40, tints=tints)


def mushroom(m, x, y, size=1.):
    """It rains from its hat, and under it stand the smallest."""
    with m.at(x, y, 0, size=size):
        lathe(m, "gloss", [(.2, FLOOR), (.13, .3), (.13, 1.9), (.3, 2.05), (1.28, 1.86), (1.34, 1.94), (1.15, 2.3), (.66, 2.58), (0, 2.68)], seg=20, limit=60, tint="#e0584a")
        for k, t in enumerate(np.radians(np.arange(0, 360, 45))):
            with m.at(.86 * math.cos(t), .86 * math.sin(t), 2.44, turn=math.degrees(t) + 90, lean=0), m.at(tip=38):
                lathe(m, "gloss", [(.17 if k % 2 else .13, .0), (.1, .03), (0, .04)], seg=9, limit=60, tint=WHITE)
        a = np.linspace(0, math.tau, 25)
        ring = lambda r, z: np.column_stack([r * np.cos(a), r * np.sin(a), np.full(25, z)])
        m.both("glass", np.stack([ring(1.42, WATER / size), ring(1.33, 1.92)]), tint="#eafafa", fade=.34)


def toys(m):
    """What floats about: a duck, rings, two airbeds, a ball nobody has missed yet."""
    inflatable(m, -2.6, 7.6, WATER - .05, 150, "duck")
    for x, y, tints in ((1.2, -9.4, ("coral", "white")), (17.4, 5.8, ("teal", "white")), (-18.3, -6.9, ("yellow", "white"))):
        swim_ring(m, x, y, WATER - .04, m.rnd(0, 90), .42, tints=tints)
    lilo(m, 13.2, 9., WATER, 35, tints=("coral", "white")), lilo(m, -3.9, -6.1, WATER, -20, tints=("aqua", "yellow"))
    beach_ball(m, 20.6, 1.4, WATER + .05, .24), beach_ball(m, -15.6, -17.9, DECK + .09, .2)
    with m.at(-17.6, -16.2, .31):                                # a castle with a moat, and the bucket it came out of
        for a, b, r, h in ((0, 0, .17, .34), (.34, .1, .11, .24), (-.3, .16, .11, .26), (.05, .36, .1, .2), (.02, -.33, .1, .22)):
            lathe(m, "sand", [(r, -.05), (r * .8, h), (0, h)], a, b, 0, 8, limit=50, tint="#dcc08f")
        lathe(m, "plastic", [(.09, 0), (.12, .2), (.105, .2), (.08, .03), (0, .03)], .75, -.2, 0, 9, limit=50, tint="#d9483b")
    for s in (-1, 1):
        x, y = -24.9, s * 3.2
        with m.at(x, y, 0):
            lathe(m, "smooth", [(.5, FLOOR), (.5, .6), (.42, .7), (.34, 1.0), (0, 1.0)], seg=12, limit=45, tint=WHITE), seahorse(m, z=.95, high=1.9, turn=-s * 20, seg=9)
        jet(m, (x + .53, y - s * .19), (x + 2.5, y - s * .9), 2.55, 2.42, WATER, .06)
