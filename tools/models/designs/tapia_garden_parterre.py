"""The formal garden before Hacienda Tapia: four beds edged with box round a clipped cypress. Two of them carry the family's T in red on white, for the guests who come by helicopter."""
import numpy as np

from parts import gardens, lamps, mouldings
from shop.order import model
from shop.outline import arc, circle, oblong
from shop.solids import box, floor, lathe, rod, sweep

from .hacienda_green import ball
from .hacienda_plan import BLUE, GOLD, IRON, PALE
from .tapia_garden_green import bedding, blossoms, boxrow, spiral

X, Y = 11.15, 7.65                                       # the middle of the hedge that goes round it
GAP, ROUND = 1.5, 3.45                                   # half a way in; how far from the middle the beds stop
BED = (1.8, 1.8, 10.2, 6.7)                              # one bed, in the quarter where x and y are positive
MIDDLE = (6.2, 4.25)                                     # where its pattern has its middle
GROUND, GRAVEL, MARL = .06, "#dcc7a0", "#f1ebdf"        # how high the paths lie; crushed shell on them, and white marl between the scrolls


@model("cayo_hacienda_parterre_01", dirt=.6)
def parterre(m, n):
    ground(m)
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        bed(m, sx, sy, sx * sy > 0)
    hedge(m)
    middle(m)
    lights(m)
    basket(m)
    for x, y, w, d in ((-9.9, -7.1, 3.5, .5), (10.55, 4.6, .5, 3.), (4.4, 7.08, 3., .5), (-10.55, 3.4, .5, 2.4)):
        with m.at(x, y, GROUND):
            gardens.litter(m, -w / 2, -d / 2, w / 2, d / 2, .5, "fallen petals", plain=True)


def ground(m):
    """Raked gravel inside a stone edge."""
    floor(m, "grit", oblong(23.7, 16.7), GROUND, cut=1.5, tint=GRAVEL)
    ring = [(12, -8.5), (12, 8.5), (-12, 8.5), (-12, -8.5)]
    sweep(m, "stone", [(0, -.26), (0, .01), (-.02, .03), (-.2, .03), (-.22, -.02)], [(x, y, GROUND) for x, y in ring], closed=True, ring_closed=False, tint=PALE, vary=.04)


# the four beds ----------------------------------------------------------------------------------------------------

def outline(sx, sy, by=0.):
    """A bed's edge, counter-clockwise: an oblong whose inner corner gives way to the round in the middle."""
    x0, y0, x1, y1 = (v + s * by for v, s in zip(BED, (1, 1, -1, -1)))
    r = ROUND + by
    p = np.concatenate([[(x1, y0), (x1, y1), (x0, y1)], arc(r, np.degrees(np.arccos(x0 / r)), np.degrees(np.arcsin(y0 / r)), 7)]) * (sx, sy)
    return p if sx * sy > 0 else p[::-1]


def within(sx, sy, by):
    """Tells of places, counted from the middle of a bed, whether they are in it and at least by from its edge."""
    def inside(x, y):
        u, v = x * sx + MIDDLE[0], y * sy + MIDDLE[1]
        return (u > BED[0] + by) & (u < BED[2] - by) & (v > BED[1] + by) & (v < BED[3] - by) & (np.hypot(u, v) > ROUND + by)
    return inside


def bed(m, sx, sy, letter):
    """One of the four: a stone edge, a hedge, and inside it the pattern."""
    sweep(m, "stone", [(.05, -.1), (.05, .07), (.035, .085), (-.05, .085), (-.06, .0)], [(x, y, GROUND) for x, y in outline(sx, sy)], closed=True, ring_closed=False, tint=PALE, vary=.05, cut=2.)
    boxrow(m, outline(sx, sy, .27), .42, .36, GROUND + .03, closed=True, each=5)
    with m.at(sx * MIDDLE[0], sy * MIDDLE[1], GROUND):
        (monogram if letter else scrolls)(m, sx, sy)


def monogram(m, sx, sy):
    """A T of red flowers between low hedges on white marl, in an oval of box, and round that a field of red. It reads from the front."""
    a, b, t = 1.9, 1.6, np.linspace(0, 2 * np.pi, 27)[:-1]
    rows = within(sx, sy, .34)

    def field(x, y):
        return rows(x, y) & ((x / (a + .2)) ** 2 + (y / (b + .2)) ** 2 > 1)
    bedding(m, oblong(7.5, 4.1), lambda x, y: "yellowflower" if (abs(x) - 2.85) ** 2 + y ** 2 < .34 else "redflower", .03, .24, each=86, size=.14, inside=field)
    boxrow(m, np.stack([a * np.cos(t), b * np.sin(t)], -1), .38, .2, .03, closed=True, each=5, low=True, step=.5)
    floor(m, "grit", np.stack([a * np.cos(t), b * np.sin(t)], -1), .045, cut=.9, tint=MARL)
    half = [(.27, 1.12), (.27, -.32), (.98, -.32), (.98, -1.0)]                         # the letter's right side from its foot up: its head is away from the front
    letter = np.array([(-x, y) for x, y in half] + [(x, y) for x, y in half[::-1]])
    boxrow(m, letter, .27, .13, .04, closed=True, each=0, low=True, step=.5)
    for x0, y0, x1, y1 in ((-.27, -.36, .27, 1.1), (-.96, -.98, .96, -.34)):
        bedding(m, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], lambda x, y: "redflower", .04, .24, .3, each=130, size=.13)


def scrolls(m, sx, sy):
    """Embroidery: scrolls of low box on white marl, with flowers in their eyes and a clipped ball where they part."""
    inside = within(sx, sy, .44)
    floor(m, "grit", oblong(7.5, 4.), .04, cut=1.25, tint=MARL)
    low = dict(high=.26, deep=.17, z=.03, each=3, low=True, step=.5)
    for u in (-1, 1):
        for v in (-1, 1):
            boxrow(m, [(.3 * u, .1 * v), (.5 * u, .55 * v), *(curl(1.42, .98, .66, 170, -330) * (u, v))], **low)
            posy(m, (1.42 * u, .98 * v), .24, "redflower")
            if inside(3.05 * u, 1.3 * v):
                posy(m, (3.05 * u, .88 * v), .22, "redflower")
        pair = [curl(3.05, .88, .58, 180, -250)[::-1] * (u, 1), curl(3.05, .88, .58, 180, -250) * (u, -1)]
        line = np.concatenate([[q for q in half if inside(*q)] for half in pair])
        boxrow(m, line, **low)
        posy(m, (1.82 * u, 0), .3, "yellowflower"), posy(m, (3.0 * u, 0), .2, "yellowflower")
    for v in (-1, 1):
        posy(m, (0, 1.25 * v), .34, "pinkflower")
    with m.at(0, 0, .28):
        ball(m, .36, many=130, seg=13)


def curl(x, y, r, a, b, steps=19):
    """A scroll's spiral about x, y, from r wide at a degrees to a third of that at b."""
    t = np.linspace(0, 1, steps)
    w, far = np.radians(a + (b - a) * t), r * (1 - .38 * t)
    return np.stack([x + far * np.cos(w), y + far * np.sin(w)], -1)


def posy(m, at, r, name, share=.74):
    """A round cushion of leaves with flowers of one colour in it and white ones round them."""
    with m.at(*at, .03):
        lathe(m, "leaves", [(r, 0), (r * 1.02, .1), (r * .8, .2), (r * .4, .25), (0, .26)], seg=11, limit=80, tint="#c4cbb8")
        k = np.arange(int(90 * r * r * 3.1 + 5)) + .5
        far, a = r * np.sqrt(k / len(k)) * 1.02, k * 2.39996
        for tint, on in ((name, far < r * share), ("whitehead", far >= r * share)):
            blossoms(m, tint, np.stack([far * np.cos(a), far * np.sin(a), .29 - .14 * (far / r) ** 3], -1)[on])


# round them and between them --------------------------------------------------------------------------------------

def hedge(m):
    """The tall hedge round it all, open in the middle of each side between two blocks with balls on them."""
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        line = np.array([(X, GAP + .5), (X, Y), (GAP + .5, Y)]) * (sx, sy)
        boxrow(m, line if sx * sy > 0 else line[::-1], .7, .5, GROUND - .02, each=9)
        for x, y in ((X, GAP + .16), (GAP + .16, Y)):
            x, y = x * sx, y * sy
            boxrow(m, [(x, y - .34), (x, y + .34)], .88, .68, GROUND - .02, each=34, step=.3)
            with m.at(x, y, 1.14):
                ball(m, .28, many=110, seg=13)


def middle(m):
    """Cut stone underfoot, two steps with blue tiles on their fronts, and the cypress in a blue jar with a gilded rim."""
    wedges(m, 1.3, 3.05)
    for r, low, high in ((1.5, GROUND - .1, .28), (1.02, .26, .5)):
        ring = circle(r, 8, first=22.5)
        front = [(a, b) for a, b in zip(ring, np.roll(ring, -1, 0))]
        for a, b in front:
            with m.along(a, b):
                m.quads("azulejoband" if low > 0 else "stone", [[(0, 0, low), (np.linalg.norm(b - a), 0, low), (np.linalg.norm(b - a), 0, high - .05), (0, 0, high - .05)]], tint=None if low > 0 else PALE)
        mouldings.moulding(m, ring, [(-4, 0), (.6, 0), (1, .3), (1, .8), (.7, 1), (-5, 1)], high - .06, .06, .05, closed=True, tint=PALE, joint=0, steps=1)
    floor(m, "stone", circle(1.4, 8, first=22.5), .276, cut=9., tint=PALE)
    with m.at(0, 0, .44):
        posy(m, (0, 0), .9, "pinkflower", .55)
    jar = [(.24, 0), (.27, .02), (.26, .06), (.36, .24), (.4, .36), (.38, .44), (.36, .47)]
    with m.at(0, 0, .5):
        lathe(m, "gloss", jar, seg=22, limit=40, tint=BLUE)
        lathe(m, "gloss", [(.36, .47), (.42, .485), (.425, .52), (.39, .53), (.34, .51)], seg=22, limit=50, tint=GOLD)
        lathe(m, "soil", [(.37, .512), (0, .53)], seg=12)
        with m.at(0, 0, .49):
            spiral(m, 1.4, .41)


def wedges(m, r0, r1, seg=40):
    """Stones cut to a round, in two rings, pale and grey by turns."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for p, q, long in ((r0, 2.55, 2), (2.55, r1, 1)):
        for k in range(0, seg, long):
            spots = [[(r * np.cos(t), r * np.sin(t), GROUND + .012) for t, r in ((a[j], p), (a[j], q), (a[j + 1], q), (a[j + 1], p))] for j in range(k, k + long)]
            m.quads("stone", spots, tint="#9a917f" if long == 2 and k % 4 else PALE, vary=.06)


def lights(m):
    """Low lamps of the same iron as the lanterns on the house, where the four ways meet the round."""
    for k, turn in enumerate((22, 68, 112, 158, 202, 248, 292, 338)):
        if k % 2 == 0:
            x, y = 3.22 * np.cos(np.radians(turn + 23)), 3.22 * np.sin(np.radians(turn + 23))
            lamps.path_light(m, x, y, GROUND, .55, .06, IRON, lights=k % 4 == 0)


def basket(m):
    """The gardener is never far: his basket of clippings by the hedge, the shears on top."""
    with m.at(10.55, 2.2, GROUND, turn=24):
        lathe(m, "wicker", [(0, .01), (.17, .01), (.24, .22), (.255, .235), (.235, .235), (.2, .1)], seg=12, limit=50, tint="#c9a877")
        gardens.tuft(m, "button", [(.0, .0, .1), (.08, .06, .12), (-.07, .05, .1), (.02, -.09, .1)], .24, 3, 1.3)
        for s in (-1, 1):
            rod(m, "steel", (s * .03, -.28, .27), (-s * .012, .06, .285), .011, 5, tint="#7a3a22")
            box(m, "chrome", (-s * .012 - .016, .06, .282), (-s * .012 + .016, .3, .288), bevel=0, tint="silver")
