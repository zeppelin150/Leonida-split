"""What stands on the deck of Fort San Telmo: nine guns on ships' trucks, one of them facing the wrong way on purpose, the well, and the man who sells kites and is never at his rack."""
import functools
import math

import numpy as np

from parts import birds, fittings, gardens, household, signs
from shop.mesh import Model
from shop.solids import beam, box, lathe, plate, rod, tube

from .lm_forts_guns import SLIM, balls
from .sol_fort_telmo import DECK, OXIDE, PALE, PORTS, RING, THIN, TOP, TRIM, scale, sides

IRON, TRUCK = "#3a3d3b", "#8c3d2c"
AXIS = .93                                              # how high the gun's middle is over the deck
KITES = (("#d8442f", "#f2c230"), ("#2f79b8", "#f4efe2"), ("#f08a24", "#274a7a"), ("#3c9a6a", "#f2c230"), ("#c23a78", "#f4efe2"))


def draw(m):
    with m.at(0, 0, DECK):
        for k, (x, y, turn) in enumerate(stations()):
            m.place(_kit(), [(x, y, .0, turn + m.rnd(-4, 4) * (k != 4))], shift=False, vary=.06)
            if k % 3 == 1:
                balls(m, x + 1.9 * math.cos(math.radians(turn)), y + 1.9 * math.sin(math.radians(turn)), 0., 3, .1, turn, IRON)
        wrong(m)
        well(m)
        rack(m)
        furnace(m)
        loose(m)


@functools.lru_cache(None)
def _kit():
    """A gun on four wooden wheels with its muzzle to -y and its breech tackle slack. The middle of its front axle is the origin."""
    m = Model("telmo gun", 5)
    with m.at(0, .42, AXIS, tip=88.5):
        lathe(m, "iron", SLIM, seg=14, limit=35, tint=IRON)
        for s in (-1, 1):
            rod(m, "iron", (s * .26, .0, .15), (s * .46, .0, .15), .07, 8, tint=IRON)
    for s in (-1, 1):
        q = [(-.55, .24), (1.5, .24), (1.5, .42), (1.2, .42), (1.2, .56), (.9, .56), (.9, .7), (.6, .7), (.6, AXIS - .08), (.36, AXIS - .02), (-.3, AXIS - .1), (-.55, .6)]
        with m.at(s * .4, 0, 0, turn=90):
            plate(m, "paint", q, .11, y=-.055, tint=TRUCK)
        for y, r in ((-.3, .24), (1.15, .2)):
            rod(m, "bare", (s * .5, y, r), (s * .64, y, r), r, 14, tint="#8a6f52"), rod(m, "iron", (s * .63, y, r), (s * .67, y, r), .05, 6, tint="black")
        a = np.radians(np.linspace(20, 160, 5))
        tube(m, "iron", [(s * .4, .27 + .1 * math.cos(t), AXIS - .05 + .1 * math.sin(t)) for t in a], .02, 4, tint="black")
        tube(m, "rope", [(s * .28, 1.75, AXIS - .1), (s * .7, 1.5, .25), (s * .85, .6, .04), (s * .72, -.5, .1), (s * .6, -1.0, .42)], .022, 5)
    for y, r in ((-.3, .24), (1.15, .2)):
        beam(m, "paint", (-.52, y, r), (.52, y, r), .14, .16, bevel=0, tint=TRUCK)
    beam(m, "bare", (0, .75, .62), (0, 1.5, .62), .2, .1, bevel=.01, tint="#8a6f52")
    box(m, "bare", (-.42, 1.0, .44), (.42, 1.14, .57), bevel=.01, tint="#8a6f52")
    return m


def stations():
    """Where the guns stand: square to their port with the muzzle in it. The one in the bow fires over the wall."""
    out = []
    for k, (a, b) in enumerate(sides()):
        a1, b1 = a * scale(TOP - .16), b * scale(TOP - .16)
        way = (b1 - a1) / math.dist(a1, b1)
        into = np.array([-way[1], way[0]])
        deep = (a * THIN - a1) @ into
        for s in PORTS.get(k, ()):
            p = a1 + way * (s - .15) + into * (deep + .62)
            out.append((*p, math.degrees(math.atan2(way[1], way[0]))))
    return [p for i, p in enumerate(out) if i != 5]                        # the sixth has been turned round: see wrong()


def wrong(m):
    """The gun nearest the stair has looked at the customs house since the tax on rum. Nobody will say who turned it."""
    x, y = 23 * THIN - 4.1, -11.2
    m.place(_kit(), [(x, y, 0., -12)], shift=False)
    with m.at(x + 1.5, y - .9, 0, turn=-12):
        rod(m, "iron", (0, .02, 0), (0, .02, .95), .02, 6, tint="black")
        with m.at(0, 0, 1.05, tip=-25):
            signs.lettered(m, [("NOT A MISTAKE", "block", "cream", 0, .07, .6, .1), ("the customs house is that way", "script", "cream", 0, -.08, .6, .09)], .72, .36, tint="#27405c", rim="cream", back=True)


def well(m):
    """The mouth of the cistern under the yard: a ring of stone grooved by ropes, an iron arch, a bucket."""
    with m.at(0, 6.):
        lathe(m, "stone", [(1.5, .0), (1.5, .14), (1.12, .16), (1.08, .2), (1.02, .78), (1.14, .84), (1.14, .98), (.78, .98), (.74, .4), (.74, .1)], seg=18, limit=40, tint=PALE)
        lathe(m, "water", [(.75, .3), (0, .3)], seg=18, tint="#20403c"), lathe(m, "dark", [(.75, .12), (0, .12)], seg=18, tint="black")
        arch = [(-.98, 0, .95), (-.98, 0, 2.1), (-.7, 0, 2.55), (0, 0, 2.75), (.7, 0, 2.55), (.98, 0, 2.1), (.98, 0, .95)]
        tube(m, "iron", fittings.bend(arch, .2), .032, 6, tint="#2b302e")
        fittings.hoop(m, (0, 0, 2.5), (1, 0, 0), .13, .025, "iron", 12, "black"), rod(m, "iron", (0, 0, 2.62), (0, 0, 2.75), .015, 5, tint="black")
        tube(m, "rope", [(.0, -.13, 2.5), (.0, -.14, 1.6), (.02, -.5, 1.02), (.1, -1.15, .8), (.2, -1.22, .3), (.35, -1.35, .02)], .016, 5)
        household.pail(m, .55, -1.5, .0, 20, "#7d858a")
        for s, t in ((-1, 30), (1, 205)):
            with m.at(s * 2.6, .6, 0, turn=t):
                box(m, "stone", (-.8, -.24, .36), (.8, .24, .48), bevel=.02, tint=TRIM)
                for x in (-.55, .55):
                    box(m, "stone", (x - .12, -.2, 0), (x + .12, .2, .36), bevel=.02, hide="bt", tint=TRIM)


def kite(m, size, paints, tail=6, wave=0.):
    """A diamond of two paints on crossed canes, flat in x and z, with a tail of bows."""
    w, h, k = size * .5, size * .75, size * .22
    q = np.array([(0, 0, -h), (w, 0, k), (0, 0, h * .62), (-w, 0, k), (0, -.02 * size, k)])
    for i, paint in zip(range(4), (paints[0], paints[1], paints[0], paints[1])):
        t = [(i, (i + 1) % 4, 4)]
        m.put("canvas", q, t, tint=paint)
    rod(m, "bare", (0, .012, -h), (0, .012, h * .62), .008 * size, 4, tint="#c8ad80"), rod(m, "bare", (-w, .012, k), (w, .012, k), .008 * size, 4, tint="#c8ad80")
    line = [(wave * math.sin(j * 1.1) * .18 * size, .02 * j, -h - .2 * size * j) for j in range(tail + 1)]
    tube(m, "rope", line, .006, 3)
    for j, p in enumerate(line[1:]):
        m.put("canvas", [(p[0] - .09 * size, p[1], p[2] + .05 * size), (p[0] - .09 * size, p[1], p[2] - .05 * size), p, (p[0] + .09 * size, p[1], p[2] + .05 * size), (p[0] + .09 * size, p[1], p[2] - .05 * size)],
              [(0, 1, 2), (2, 4, 3)], tint=paints[j % 2])


def rack(m):
    """Five kites on a frame of bamboo by the yard, a box of string, and the one that got away, on the mast."""
    with m.at(7.2, 4.6, 0, turn=28):
        for s in (-1, 1):
            rod(m, "bare", (s * 1.9, -.5, 0), (s * 1.75, 0, 2.3), .03, 6, tint="#c8ad80"), rod(m, "bare", (s * 1.9, .5, 0), (s * 1.75, 0, 2.3), .03, 6, tint="#c8ad80")
        rod(m, "bare", (-2.1, 0, 2.28), (2.1, 0, 2.28), .03, 6, tint="#c8ad80")
        for k, x in enumerate((-1.45, -.5, .45, 1.35)):
            with m.at(x, -.07 - .04 * (k % 2), 1.72 - .12 * (k % 2), lean=m.rnd(-9, 9)):
                kite(m, 1.0, KITES[k], 5, 1.)
        household.crate(m, 1.9, -1.0, 0, 15)
        with m.at(0, -.09, 2.52):
            signs.lettered(m, [("KITES  $6", "script", "cream", 0, 0, .9, .2)], 1.05, .32, tint=OXIDE, back=True)
    with m.at(1.15, -13.0, 11., turn=150, lean=38):
        kite(m, 2., KITES[0], 9, 1.)
    tube(m, "rope", [(.03, -13.2, 11.9), (.3, -13.1, 10.8), (.9, -13.0, 10.9)], .008, 3)


def furnace(m):
    """Where they heated the shot red: a brick oven as long as a boat, its mouth black, a tree of soot up its chimney."""
    with m.at(-8.6, 3.4, 0, turn=-64):
        box(m, "oldbrick", (-.8, -1.5, 0), (.8, 1.3, 1.05), bevel=.02, hide="b")
        t = np.linspace(0, np.pi, 9)
        net = np.array([[(.8 * math.cos(a), y, 1.05 + .5 * math.sin(a)) for a in t] for y in (-1.5, 1.3)])
        m.grid("oldbrick", net[:, ::-1])
        for y, way in ((-1.5, -1), (1.3, 1)):
            q = np.array([(0, y, 1.05), *[(.8 * math.cos(a), y, 1.05 + .5 * math.sin(a)) for a in t]])
            m.put("oldbrick", q, [(0, i, i + 1) if way < 0 else (0, i + 1, i) for i in range(1, 9)])
        box(m, "oldbrick", (-.38, .7, 1.2), (.38, 1.34, 2.5), bevel=.02, hide="b"), box(m, "stone", (-.46, .62, 2.5), (.46, 1.42, 2.62), bevel=.02, tint=PALE)
        box(m, "dark", (-.26, 0.82, 2.56), (.26, 1.22, 2.63), 0, tint="black")
        box(m, "dark", (-.3, -1.52, .35), (.3, -1.4, .95), 0, tint="black"), box(m, "stone", (-.42, -1.56, .95), (.42, -1.4, 1.1), bevel=.015, tint=PALE)
        for x in (-.16, 0, .16):
            rod(m, "iron", (x, -2., .36), (x, -1.45, .5), .025, 6, tint="#4a3b33")
        balls(m, 1.5, -1.2, 0, 3, .1, 10, "#5a4034")


def loose(m):
    """Agaves in old shot boxes, gulls on the wall, and the ridge of weeds along its foot."""
    for x, y, t in ((-5.2, 11.5, 20), (5.6, 12.2, -30)):
        with m.at(x, y, 0, turn=t):
            box(m, "bare", (-.55, -.55, 0), (.55, .55, .55), bevel=.02, hide="b", tint="#bda27a")
            box(m, "soil", (-.5, -.5, .5), (.5, .5, .56), 0, hide="b")
            with m.at(0, 0, .55):
                gardens.spiky(m, "agave", 1.3, plain=True)
    for x, y, t in ((-15.2, 7.6, 120), (1.5, 27.4, 200), (18.9, -9.9, 60)):
        birds.gull(m, x, y, TOP - DECK + .01, t)
    spots = [(q[0] + m.rnd(-.4, .4), q[1] + m.rnd(-.4, .4), 0) for a, b in zip(RING[:4], RING[1:4]) for q in np.linspace(a, b, 7)[1:-1] * THIN * .985]
    gardens.tuft(m, "grass", spots, .3)
    ring = [(x + r * math.cos(a), y + r * math.sin(a), 0) for x, y, r, n in ((0, 6., 1.6, 7), (-8.6, 3.4, 1.35, 6), (7.2, 4.6, 2.1, 5)) for a in m.dice.uniform(0, math.tau, n)]
    foot = [(*(np.array(a) * (1 - t) + np.array(b) * t) * .982, -DECK) for a, b in sides() for t in m.dice.uniform(.03, .97, 4)]
    gardens.tuft(m, "grass", foot, .36)
    gardens.tuft(m, "straw", ring, .24)
