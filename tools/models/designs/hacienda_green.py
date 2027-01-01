"""What grows at Hacienda Tapia: clipped trees and orange trees, bouquets, bougainvillea on the walls and hedges at their foot."""
import numpy as np

from parts import plants
from shop.mesh import unit
from shop.solids import box, lathe

from .hacienda_plan import BACK, BLUE, COURT, EDGE, HALF, INNER, MID, PALE

CLAY = "#b9694a"


def pot(m, x, y, z, r=.3, h=.55, tint=CLAY):
    """A clay pot r wide at its rim, full of earth."""
    line = [(.66 * r, 0), (.7 * r, .03 * h), (.93 * r, .72 * h), (.95 * r, .78 * h), (1.06 * r, .8 * h), (1.08 * r, .97 * h), (1.02 * r, h), (.9 * r, h), (.86 * r, .9 * h)]
    with m.at(x, y, z, turn=m.rnd(0, 90)):
        lathe(m, "stucco", line, seg=18, limit=35, tint=tint)
        lathe(m, "stucco", [(.87 * r, .91 * h), (0, .95 * h)], seg=18, tint="#3d2c20")


def clipped(m, x, y, z):
    """A little tree cut into two balls, in a clay pot."""
    pot(m, x, y, z, .31, .56)
    with m.at(x, y, z + .52):
        plants.stalk(m, "bark", [(0, 0, 0), (.01, 0, .5), (0, .01, 1.7)], .03, .6)
        for up, r in ((.72, .4), (1.55, .29)):
            with m.at(0, 0, up):
                ball(m, r)


def ball(m, r, kind="button", many=420, seg=17, others=()):
    """A ball of clipped leaves: a close skin and, all over it, the small sprays the shears missed. None grow inside others, balls it has grown into: (x, y, z, r)."""
    a, b = np.linspace(0, 2 * np.pi, seg), np.radians(np.linspace(-90, 90, seg // 2 + 1))
    out = np.stack([np.cos(b)[:, None] * np.cos(a), np.cos(b)[:, None] * np.sin(a), np.repeat(np.sin(b)[:, None], len(a), 1)], -1)
    lumps = m.dice.normal(1, .03, out.shape[:2])
    lumps[:, -1] = lumps[:, 0]
    uv = np.stack(np.broadcast_arrays(a * r, (b * r)[:, None]), -1)
    m.grid("leaves", out * (r * lumps)[..., None], out, uv, tint=np.repeat((.66 + .34 * (out[..., 2] * .5 + .5)).reshape(-1, 1), 3, 1))
    k = np.arange(int(many * r)) + .5                                                       # spread as the seeds of a sunflower are
    z, turn = 1 - 1.85 * k / len(k), k * 2.39996
    d = np.stack([np.sqrt(1 - z * z) * np.cos(turn), np.sqrt(1 - z * z) * np.sin(turn), z], -1)
    for *at, far in others:
        out_ = np.linalg.norm(d * r * 1.1 - at, axis=1) > far * .95
        d, z = d[out_], z[out_]
    way = d * .75 + (0, 0, .45) + m.dice.normal(0, .35, d.shape)
    size = m.dice.uniform(.3, .46, len(d)) * r ** .5 * .55
    plants.cards(m, kind, d * r * .8, way, m.dice.normal(0, 1, d.shape), size, fold=.3, tone=.74 + .26 * (z * .5 + .5), rise=(.6, 1), centre=d * 0, bent=.6, both=True)


def orange_tree(m, x, y, high=2.1, r=.78):
    """An orange tree in a big glazed jar, trimmed but not too strictly."""
    with m.at(x, y, COURT, turn=m.rnd(0, 360)):
        jar = [(0, 0), (.3, 0), (.335, .02), (.34, .05), (.31, .08), (.4, .26), (.465, .44), (.47, .56), (.42, .66), (.45, .69), (.46, .73), (.44, .76), (.4, .76), (.385, .67)]
        lathe(m, "gloss", jar, seg=24, limit=32, tint=BLUE)
        lathe(m, "stucco", [(.392, .69), (0, .72)], seg=14, tint="#3d2c20")
        plants.stalk(m, "bark", [(0, 0, .66), (.03, .01, 1.05), (-.01, .02, 1.45), (0, 0, high)], .045, .7, seg=7)
        for turn in range(0, 360, 90):                     # the crown sits on forked boughs, not on a stick
            way = np.radians(turn + m.rnd(-25, 25))
            plants.stalk(m, "bark", [(0, .01, high - .82), (.14 * np.cos(way), .14 * np.sin(way), high - .55), (.36 * np.cos(way), .36 * np.sin(way), high - .2)], .024, .6, seg=5)
        with m.at(0, 0, high):
            crown(m, r)


def crown(m, r):
    """Clumps of leaves grown into one another, with fruit on the outside of them."""
    clumps = [(0., 0., 0., .68 * r), (m.rnd(-.06, .06), m.rnd(-.06, .06), .46 * r, .52 * r)]
    for k in range(6):
        way, out = np.radians(60 * k + m.rnd(-14, 14)), r * m.rnd(.42, .54)
        clumps.append((out * np.cos(way), out * np.sin(way), r * (m.rnd(-.3, -.08) if k % 2 else m.rnd(.02, .24)), r * m.rnd(.42, .54)))
    for j, (x, y, z, far) in enumerate(clumps):
        with m.at(x, y, z):
            ball(m, far, "glossy", 300, 13, [(a - x, b - y, c - z, r_) for a, b, c, r_ in clumps[:j] + clumps[j + 1:]])
    at, far, done = np.array([c[:3] for c in clumps]), np.array([c[3] for c in clumps]), 0
    while done < 34:
        k, d = m.dice.integers(len(clumps)), m.dice.normal(0, 1, 3) - (0, 0, .5)
        p = at[k] + unit(d) * (far[k] + .012)
        if (np.linalg.norm(at - p, axis=1) > far * .99).all():
            orange(m, p), (done := done + 1)


def orange(m, p):
    size = m.rnd(.034, .044)
    lathe(m, "smooth", [(0, -size), (size * .75, -size * .68), (size, 0), (size * .72, size * .7), (0, size * .96)], *p, 7, limit=90, tint=m.pick(("#e8891c", "#e07a14", "#eda02c")))


def bunch(m, wide=.5, high=.42, flowers=("whitehead", "pinkflower"), count=34):
    """A florist's bouquet: blossoms crowded into a dome, leaves looking out between them and a few ferns hanging over the rim."""
    with m.at(0, 0, high * .42, size=(wide * .44, wide * .44, high * .46)):
        ball(m, 1., "button", 30, 11)
    k = np.arange(count) + .5
    up, turn = 1 - 1.18 * k / count, k * 2.39996 + m.rnd(0, 6)
    d = np.stack([np.sqrt(1 - up * up) * np.cos(turn), np.sqrt(1 - up * up) * np.sin(turn), up], -1)
    out = np.array([wide / 2, wide / 2, high * .56])
    at = d * out * m.dice.uniform(.93, 1.08, (count, 1)) + (0, 0, high * .42)
    for j, name in enumerate(flowers):
        mine = np.arange(count) % len(flowers) == j
        face = unit(d[mine] + (0, 0, .25) + m.dice.normal(0, .16, (mine.sum(), 3)))
        way = unit(np.cross(face, m.dice.normal(0, 1, face.shape)))
        long = m.dice.uniform(.115, .15, mine.sum())
        plants.cards(m, name, at[mine] - way * long[:, None] / 2, way, face, long, centre=(0, 0, high * .3), bent=.35, both=True)
    few = m.dice.choice(count, count // 2, replace=False)
    plants.cards(m, "heart", at[few] * .82, d[few] + (0, 0, .1), d[few] + (0, 0, .8), m.dice.uniform(.13, .2, len(few)), droop=.5, fold=.25, tone=.85, centre=(0, 0, 0), both=True)
    for way in np.radians(np.arange(0, 360, 60) + m.rnd(0, 60)):
        plants.cards(m, "fern", [(.03 * np.cos(way), .03 * np.sin(way), high * .1)], [(np.cos(way), np.sin(way), .7)], [(-np.cos(way), -np.sin(way), 1.)], wide * .85, droop=1.5, rows=4, both=True)


# on and along the walls -----------------------------------------------------------------------------------------------

def climbers(m):
    """Bougainvillea up the side walls and over the walk."""
    for a, b, x, side, colour in (((-HALF, INNER), (-HALF, BACK), 1.1, 1, "magenta"), ((HALF, BACK), (HALF, INNER), 25.9, -1, "magenta"), ((HALF, BACK), (HALF, INNER), 9.4, 1, "orange")):
        with m.along(a, b):
            up = [(x, -.34, .05), (x - .1 * side, -.3, 1.5), (x + .1 * side, -.3, 3.), (x - .05 * side, -.32, 4.4), (x + .3 * side, -.36, 5.7), (x + 1.3 * side, -.4, 6.5), (x + 2.6 * side, -.36, 6.75)]
            plants.bougainvillea(m, path=up, colour=colour, thick=.5, hang=1., foot=False, plain=colour == "orange")
            out = [(x, -.34, 3.9), (x + 1. * side, -.36, 4.15), (x + 2.2 * side, -.34, 4.1), (x + 3.3 * side, -.3, 3.8)]
            plants.bougainvillea(m, path=out, colour=colour, thick=.4, hang=.9, foot=False, plain=True)
    corner = [(-11.15, -8.15, COURT), (-11.2, -8.1, 1.5), (-11.1, -8.1, 2.9), (-10.9, -7.9, 3.62), (-9.4, -8.1, 3.8), (-7.2, -8.3, 3.85), (-5.4, -8.2, 3.7)]
    plants.bougainvillea(m, path=corner, colour="magenta", thick=.46, hang=.8)
    arm = [(11.2, .1, COURT), (11.15, .1, 1.6), (11.1, .2, 3.1), (11., .5, 3.7), (11.1, 2.2, 3.82), (11.15, 3.6, 3.7)]
    plants.bougainvillea(m, path=arm, colour="pink", thick=.4, hang=.7)


def beds(m):
    """Clipped hedges in stone troughs along the foot of the tall wings, flowers at their ends."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            for a, b in (((HALF - .7, EDGE), (MID + .7, EDGE)), ((HALF, INNER + .5), (HALF, EDGE - .7))):
                long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
                with m.along(a, b):
                    for lo, hi, hide in (((0, -.76, -.05), (long, -.64, .46), "b"), ((0, -.64, -.05), (.12, -.14, .46), "bfk"), ((long - .12, -.64, -.05), (long, -.14, .46), "bfk")):
                        box(m, "stone", lo, hi, bevel=.02, hide=hide, tint=PALE, cut=1.5)
                    box(m, "stucco", (.12, -.64, .3), (long - .12, -.14, .4), bevel=0, hide="bfklr", tint="#3d2c20")
                    plants.hedge(m, (.95, -.39), (long - .95, -.39), 1.02, .44, "button")
                    for x in (.5, long - .5):
                        with m.at(x, -.39, .36):
                            plants.bush(m, "ixora", .78, .62, .5)
