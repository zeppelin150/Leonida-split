"""The garden inside Fort West Martini: the bank behind the beach wall with its gazebo, brick paths, a pond, and what grows over all of it."""
import math

import numpy as np

from parts import gardens, masonry, planting, plants, plants_more
from shop.mesh import Model, net_cells, unit
from shop.outline import circle, lines
from shop.solids import beam, box, lathe, plate, post, rod, tube

from .lm_forts_ground import bald, clumps, path, silver_tree, turf
from .lm_forts_brick import Arch, Kiln, face, missing, ragged, roots, scattered

K = Kiln("#e6d9f2", salt=.7, damp=.5)
HIGH = 1.75                                                    # the bank
BANK = (-11., -12.3, 9., -6.9)
STAIR, GAZEBO = (3.2, -6.9), (-.8, -9.7)
WHITE, BARK = "#e6e3da", "#b9ab96"


def ground(m):
    """Sand and thin lawn, one way from the gate to the steps and one across."""
    paths = (([(0, 6.95), (0, 5.2), (.25, 3.), (1.4, .6), (2.6, -1.4), (3.2, -3.85)], 1.9), ([(13.9, -.4), (10., -.9), (6.2, -.2), (2.2, -.6)], 1.5),
             ([(1.6, .2), (-2., -2.1), (-6.2, -3.), (-10.2, -2.6), (-13.4, -.8), (-15.6, 2.2), (-17.4, 2.9)], 1.5))
    bare = ((-13.6, -4.4, 1.5, 1.), (12.8, -5.5, 1.7, 1.3), (-9.5, 8.9, 1.3, 1.1), (4.6, 5.4, 1.3, .6))
    round_ = [(x, y, (w + d) / 2) for x, y, w, d in bare]
    for z, outline in ((.03, [(-16.9, -12.3), (16.9, -12.3), (16.9, 6.93), (-16.9, 6.93)]), (.0285, [(-17.4, 6.9), (-7.5, 6.9), (-7.5, 11.9), (-17.4, 11.9)])):
        turf(m, outline, z, paths, round_, dry=.35)
    for j, spot in enumerate(bare):
        bald(m, *spot, .036 + .0005 * j)
    for j, (points, wide) in enumerate(paths):
        way(m, points, wide, .048 + .015 * j)
    box(m, "stone", (-17.72, 1.16, -.3), (-16.95, 4.64, .1), .02, hide="b", tint="#a9a294", cut=1.2)          # the way out through an arch of the ruin
    clumps(m, [(m.rnd(-15, 15), m.rnd(-5, 5.5)) for _ in range(44)], .03, .16, ways=paths)
    with m.at(0, 0, .035):
        gardens.litter(m, -16, -6, -7, 5, .5, plain=True)
        gardens.litter(m, 6, -11, 16, -2, .5, plain=True)


def curve(points, step=.55):
    """A line through points with its bends drawn round."""
    q = np.asarray(points, float)
    q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.linspace(0, 1, max(2, round(math.dist(b, c) / step)), endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array([*out, q[-2]])


def way(m, points, wide, z=.048):
    """A path of old bricks between bricks set on edge, worn pale along its middle."""
    line = curve(points)
    go = unit(np.gradient(line, axis=0))
    side, run = np.stack([go[:, 1], -go[:, 0]], -1), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    across = np.array([-.5, -.22, .22, .5]) * wide
    p = np.array([[(*(q + s * a), z + .01 * (abs(a) < wide * .3)) for a in across] for q, s in zip(line, side)])
    tone = np.array([.55, .8, .78, .5])[None, :, None] * np.array([.95, .82, .78]) * m.dice.uniform(.8, 1.1, (len(line), 4, 1))
    t = net_cells(p)
    up = np.cross(p[0, 1] - p[0, 0], p[1, 0] - p[0, 0])[2] > 0
    m.put("brickfloor", p, t if up else t[:, ::-1], np.repeat([(0., 0, 1)], p.shape[0] * 4, 0), np.array([[(a, r) for a in across] for r in run]), tint=tone.reshape(-1, 3))
    for s in (-1, 1):
        masonry.edging(m, [tuple(q + n * s * (wide / 2 + .04)) for q, n in zip(line[1:-1], side[1:-1])][::2], "flat", .1)


def terrace(m):
    """The bank that the soldiers heaped against the sea wall, held by what is left of the tower's own wall; ten steps up."""
    x0, y0, x1, y1 = BANK
    gap = (STAIR[0] - 1.046, STAIR[0] + 1.046)
    for a, b, ends, pts in (((x1 - .01, y1), (gap[1], y1), "lr", [(0, 2.05), (1.2, 2.6), (2.1, 2.5), (3.2, 2.0), (x1 - gap[1], 1.95)]),
                      ((gap[0], y1), (x0 + .01, y1), "lr", [(0, 2.08), (2.5, 2.08), (5.4, 2.08), (7.4, 2.5), (9.2, 3.1), (11.5, 2.9), (gap[0] - x0, 2.2)]),
                      ((x0, y1 - .44), (x0, y0), "lr", [(0, 2.2), (2, 2.0), (y1 - y0, 1.95)]), ((x1, y0), (x1, y1 - .44), "lr", [(0, 2.1), (2.6, 2.1), (y1 - y0, 2.1)])):
        with m.along(a, b):
            long = math.dist(a, b)
            ragged(m, K, [*pts[:-1], (long, pts[-1][1])], .45, foot=-.1, ends=ends)
            missing(m, K, scattered(m, .2, long - .2, .3, 1.8, round(long * .8)))
    grass = [(x0 + .3, y0 - .35), (x1 - .3, y0 - .35), (x1 - .3, y1 - .2), (x0 + .3, y1 - .2)]
    turf(m, grass, HIGH, [([STAIR, (2.6, -8.6), GAZEBO], 1.)], [(5.2, -9.4, 1.8)], dry=.6)
    for x, p, q in ((x0 + .31, y1 - .2, y0 - .3), (x1 - .31, y0 - .3, y1 - .2)):             # the earth under its edge, which shows where a course has gone from the wall before it
        m.quads("soil", [[(x, p, HIGH - .45), (x, q, HIGH - .45), (x, q, HIGH), (x, p, HIGH)]], tint="#8a7a66")
    path(m, [STAIR, (2.9, -8.2), (1., -9.3)], 1.3, HIGH + .004, (True, True))
    bald(m, 5., -9.4, 1.7, 1.1, HIGH + .003)
    steps(m)


def steps(m, n=10):
    """Steps of cut stone between two cheeks of brick."""
    x, y = STAIR
    rise, going = HIGH / n, .31
    for j in range(n):
        front, last = y + going * (n - j), j == n - 1                                           # the last one runs from wall to wall and back under the grass
        wide, deep = (1.048, .204) if last else (.95, .06)
        box(m, "stone", (x - wide, front - going - deep, rise * j - .1), (x + wide, front, rise * (j + 1)), .014, hide="bk", tint="#a9a294", vary=.07)
    for s in (-1, 1):
        a, b = (x + s * 1.05, y + going * n + .1), (x + s * 1.05, y)
        with m.along(*((a, b) if s < 0 else (b, a))):
            long = going * n + .1
            ragged(m, K, [(0, .5), (.9, .8), (2., 1.5), (long, 2.0)] if s < 0 else [(0, 2.0), (1.1, 1.5), (2.2, .8), (long, .5)], .24, foot=-.1)


def pond(m, x=-6.4, y=2.1):
    """A pond the shape of a bean between lumps of coral rock, with lilies, a pipe that trickles into it and a seat beside it."""
    a = np.linspace(0, 2 * np.pi, 27)[:-1]
    shape = np.stack([(2.5 + .25 * np.cos(2 * a)) * np.cos(a), (1.55 + .38 * np.cos(a - .5)) * np.sin(a) - .35 * np.cos(2 * a)], -1)
    with m.at(x, y, 0):
        ring = np.insert(shape, 2, .17, axis=1)
        t = [(len(ring), k, (k + 1) % len(ring)) for k in range(len(ring))]
        for z, stuff, look in ((.05, "soil", dict(tint="#5c6650")), (.17, "water", dict(tint="#6d8c78", fade=.72))):
            p = np.vstack([ring, [(0, 0, 0)]]) * (1, 1, 0) + (0, 0, z)
            m.put(stuff, p, t, np.repeat([(0., 0, 1)], len(p), 0), p[:, :2], **look)
        for k, q in enumerate(shape[::1]):
            out = unit(np.append(q, 0))
            gardens.stone(m, (*(q * 1.05 + out[:2] * m.rnd(.0, .16)), .1), m.rnd(.17, .34), plain=k % 3 > 0, tint=m.pick(["bone", "#b9b09a", "#a39b86"]))
        for _ in range(17):
            b, r = m.rnd(0, 6.3), m.rnd(.15, .9)
            pad(m, r * 1.9 * math.cos(b), r * 1.1 * math.sin(b), m.rnd(.1, .19))
        for px, py in ((-1.9, -.5), (1.7, .7)):
            with m.at(px, py, .05):
                gardens.reeds(m, .7, .4, 1.3, plain=True)


def pad(m, x, y, r):
    """A lily pad with its slit; now and then a flower on it."""
    a = np.radians(np.linspace(12, 348, 9) + m.rnd(0, 360))
    p = np.array([(x, y, .182), *((x + r * math.cos(b), y + r * math.sin(b), .184 + m.rnd(0, .012)) for b in a)])
    m.put("leaves", p, [(0, k, k + 1) for k in range(1, 9)], np.repeat([(0., 0, 1)], 10, 0), tint=m.pick(["#9fc06a", "#86a85a", "#b6b46a"]))
    if m.chance(.25):
        for k in range(7):
            b = k * 2 * math.pi / 7
            tip = (x + .09 * math.cos(b), y + .09 * math.sin(b), .27)
            m.put("gloss", [(x, y, .2), (x + .05 * math.cos(b - .4), y + .05 * math.sin(b - .4), .24), tip, (x + .05 * math.cos(b + .4), y + .05 * math.sin(b + .4), .24)], [(0, 1, 2), (0, 2, 3), (0, 2, 1), (0, 3, 2)], tint="#efc9d6")


def gazebo(m, r=1.95, high=2.55):
    """Eight white posts under a tin hat, where half of the island was married."""
    x, y = GAZEBO
    corner = circle(r, 8, first=22.5)
    with m.at(x, y, HIGH):
        deck = np.vstack([circle(r + .14, 8, first=22.5), [(0, 0)]])
        for k in range(8):
            a, b = deck[k], deck[(k + 1) % 8]
            m.put("dock", [(*a, .2), (*b, .2), (0, 0, .2)], [(0, 1, 2)], tint="#d5d2c8")
            m.quads("paint", [[(*b, -.3), (*a, -.3), (*a, .2), (*b, .2)][::-1]], tint=WHITE)
        for k in range(8):
            side(m, corner[k], corner[(k + 1) % 8], high, k not in (1, 5))
        hat(m, r + .42, high + .1, 1.35)
        beam(m, "stone", (STAIR[0] - x - .6, .9, .02), (STAIR[0] - x - 1.4, .9, .02), .5, .2, tint="#aaa393")
        from parts import lamps
        lamps.onion_lantern(m, 0, 0, high + .6, .5, plain=True)


def side(m, a, b, high, rail):
    """One of its eight sides: a post, the sawn frieze with a bow under it, and a breast rail of crossed laths."""
    post(m, "paint", *a, .2, high, .11, tint=WHITE)
    for z in (.25, high - .55):
        box(m, "paint", (a[0] - .075, a[1] - .075, z), (a[0] + .075, a[1] + .075, z + .09), .006, tint=WHITE)
    with m.along(b, a):
        long = math.dist(a, b)
        beam(m, "paint", (0, 0, high + .03), (long, 0, high + .03), .14, .15, tint=WHITE)
        box(m, "paint", (.05, -.02, high - .42), (long - .05, .02, high - .37), .004, tint=WHITE)
        for j in range(1, 10):
            rod(m, "paint", (j * long / 10, 0, high - .38), (j * long / 10, 0, high - .03), .016, 5, end="none", tint=WHITE)
        bow = Arch(long - .1, high - .9, .42, 8).bow()
        plate(m, "paint", np.vstack([bow + (long / 2, 0), [(.05, high - .42), (long - .05, high - .42)]])[::-1], .03, y=-.015, tint=WHITE)
        if rail:
            for z in (.34, 1.02):
                beam(m, "paint", (.05, 0, z), (long - .05, 0, z), .06, .06, bevel=0, tint=WHITE)
            for j in range(6):
                for s in (-1, 1):
                    c = .05 + (j + .5) * (long - .1) / 6
                    beam(m, "paint", (c - s * .16, s * .01, .36), (c + s * .16, s * .01, 1.0), .035, .012, up=(0, 1, 0), bevel=0, end="none", tint=WHITE)


def hat(m, r, z, rise):
    """Its roof: eight leaves of tin with a rib on each corner, lead grey with age, and boards under it."""
    edge = circle(r, 8, first=22.5)
    for k in range(8):
        a, b = edge[k], edge[(k + 1) % 8]
        for j, (s, t) in enumerate(((1., .55), (.55, .04))):
            h = lambda w: z + rise * (1 - w) ** .92
            m.put("seam", [(*(a * s), h(s)), (*(b * s), h(s)), (*(b * t), h(t)), (*(a * t), h(t))], [(0, 1, 2), (0, 2, 3)], tint="#b3b8ba", vary=.08)
        m.put("paint", [(*a, z - .01), (*b, z - .01), (0, 0, z + rise - .12)], [(1, 0, 2)], tint="#d8d6cc")
        beam(m, "paint", (*a, z - .03), (*b, z - .03), .03, .13, bevel=0, tint=WHITE)
        tube(m, "seam", [(*(a * s), z + rise * (1 - s) ** .92 + .01) for s in (1., .55, .04)], .022, 5, end="none", tint="#9ea5a8")
        for j in range(1, 7):
            q = a + (b - a) * j / 7
            for far, order in ((1.004, (1, 0, 2)), (1.004, (0, 1, 2))):
                m.put("paint", [(*(q * far + (b - a) * .07 * s), z - .09) for s in (-1, 1)] + [(*(q * far), z - .2)], [order], tint=WHITE)
    lathe(m, "seam", [(.1, 0), (.11, .08), (.05, .14), (.09, .24), (.03, .36), (.012, .62), (0, .64)], 0, 0, z + rise - .05, 8, tint="#aab0b2")


# what grows ----------------------------------------------------------------------------------------------------------------

def green(m):
    palms(m)
    beds(m)
    fig(m)
    with m.at(-3.2, 6.9, 0, turn=0):
        plants.climber(m, 1.4, 3.3, "ivy", .7, plain=True)
    with m.along((8.2, 12.), (6.8, 12.)):
        with m.at(0, 0, 0):
            plants.climber(m, 1.4, 2.9, "vine", .7, plain=True)
    with m.at(0, 0, HIGH):
        planting.spill(m, [(-3.2, -6.72, .22), (-.2, -6.72, .22), (1.9, -6.72, .22)][::-1], long=1.1, plain=True)


def palms(m):
    plants_more.palm(m, 8.2, (1.3, -.5), 17, 2.5, x=-9.6, y=5.2)
    plants_more.palm(m, 6.9, (-.9, -.8), 15, 2.4, x=12.6, y=-3.1)
    plants_more.palm(m, 7.6, (.6, 1.1), 15, 2.4, x=-14.2, y=-8.6, plain=True)
    plants_more.cabbage(m, 5.4, x=15.9, y=13.05)
    for x, y, h in ((7.2, 2.2, 4.6), (7.9, 2.7, 5.4), (7.5, 3.1, 4.1)):
        plants_more.royal(m, h, 9, 1.6, .085, x=x, y=y, plain=True)
    plants_more.bismarck(m, 2.3, x=10.9, y=3.6)
    plants_more.datepalm(m, 2.9, 26, 1.8, .2, 0, x=-9., y=-10.2, z=HIGH, plain=True)
    silver_tree(m, 5.2, 12.9, 5.2, 5.2, 3.)
    plants_more.tree(m, "seagrape", 4.6, 4.8, x=13.4, y=-8.9)
    plants_more.tree(m, "frangipani", 3.3, 2.8, x=3.9, y=3.4, plain=True)


def beds(m):
    """Beds along the walls and round the pond, thick as such gardens are."""
    for q, mix, high, back in (([(11.5, 6.7), (16.7, 6.7), (16.7, 1.2), (14.9, 1.4), (14.3, 4.4), (11.6, 5.2)], "shade", 1.3, (0, 1)),
                               ([(-3.9, 6.6), (-1.5, 6.6), (-1.4, 3.6), (-2.6, 2.6), (-3.1, 4.4)], "show", .9, ()),
                               ([(-10.9, -6.6), (-4.6, -6.6), (-5., -4.6), (-9.6, -4.2)], "shade", 1.1, (0,)),
                               ([(-13.9, 6.7), (-10.5, 6.5), (-10.2, 8.2), (-12.2, 9.9), (-14.2, 9.4)], "show", 1.0, ()),
                               ([(-16.7, -5.), (-14.6, -5.4), (-14.9, -11.9), (-16.8, -12.1)], "wild", 1.3, (0, 3)),
                               ([(3.2, 1.2), (6.4, 1.1), (8.9, 2.), (8.6, 4.), (6.2, 4.2), (4.4, 3.)], "show", .8, ()),
                               ([(11.6, -2.4), (13.8, -1.6), (16.7, -2.), (16.7, -6.4), (14.9, -5.9), (14.4, -3.4)], "shade", 1.2, (2,)),
                               ([(4.6, -6.6), (9., -6.6), (9.2, -11.8), (11.2, -11.6), (10.9, -4.9), (5., -4.2)], "show", 1., ())):
        planting.thicket(m, q, mix, high, back, plain=True)
    with m.at(0, 0, HIGH + .01):
        planting.thicket(m, [(-10.6, -12.1), (-3.4, -12.1), (-3.9, -10.9), (-6.6, -10.7), (-7., -8.), (-10.6, -7.6)], "beach", 1.1, (0,), plain=True)
        planting.thicket(m, [(1.6, -12.1), (8.6, -12.1), (8.5, -11.2), (1.9, -11.2)], "beach", .8, (0,), plain=True)
    for x in (16.6, 14.2, 12.9, 11.3, 9.9, 8.3, 3.2, 2.1):
        clipped(m, x, 12.95)
    for x, y, kind in ((-8.9, 12.9, "seagrape"), (-11.6, 13., "wild"), (-14.6, 12.8, "silver"), (-9.9, 12.9, "jasmine")):
        plants_more.shrub(m, kind, m.rnd(1.3, 1.8), m.rnd(1.1, 1.6), x=x, y=y)


def clipped(m, x, y):
    """One of the low yellow-green bushes along the street."""
    with m.at(x, y, .1, turn=m.rnd(0, 360)):
        plants.bush(m, "schefflera", m.rnd(.95, 1.35), m.rnd(.55, .75), plain=True, tint=(1., 1., .55))


def fig(m):
    """A strangler fig that has sat down on a pier of the ruin and let its roots down both faces of it."""
    with m.along((-17.5, 12.), (-17.5, -13.2)), m.at(6.5, 0, 0):
        roots(m, 0, 3.0, 10, 1.15, r=.065, tint=BARK)
        with m.at(0, .6, 0, turn=180):
            roots(m, 0, 3.0, 10, 1.15, r=.065, tint=BARK)
        for s in (-1, 1):
            tube(m, "bark", [(0, .3, 2.95), (s * .4, .3, 3.0), (s * .9, .2, 2.75), (s * 1.25, .3, 2.72)], [.13, .1, .06, .03], 6, end="none", tint=BARK)
    plants_more.tree(m, "seagrape", 4.1, 4.9, 5., clear=1.2, r=.19, x=-17.15, y=5.5, z=2.85)


def knot(m):
    """The lump of wood on top of the pier that the fig's stems and roots grow out of: without it one looks into the open feet of the stems, which stand out past the pier."""
    lathe(m, "bark", [(0, -.34), (.26, -.31), (.43, -.19), (.49, -.05), (.45, .1), (.33, .23), (0, .29)], -17.15, 5.5, 2.85, 10, tint=BARK)
