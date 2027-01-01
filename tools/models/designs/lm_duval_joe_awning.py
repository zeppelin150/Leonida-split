"""The awning of Soggy Joe's: thirty feet of canvas that was white once, its front bowed up over each word of the name, scalloped below, with green and blue
tubes along its top edge. It hangs on iron stays from the brick piers and has been let down further than it should by every storm since.

Drawn in the frame of the front wall: u from the corner to the alley, outside is -y.
"""
import numpy as np

from parts import fittings
from parts.wear import stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.mesh import unit
from shop.solids import lathe, rod, tube

from .lm_duval_bits import gas
from .lm_duval_joe import DOORS, MAIN, PIER

CANVAS, INK, PIPE = "#a2a196", "#17342a", "#8d9188"
LEFT, RIGHT, OUT = -.3, 19.1, 1.95                                  # its two ends, and how far it reaches over the pavement
HIGH, STRAIGHT, HEM, RISE = 3.96, 3.26, 2.78, .52                   # where it meets the wall, the top and the foot of its front, how much the bows rise
HALF = 1.52                                                         # half a bow
GRIME = np.array((.6, .8, 1.05))


def awning(m):
    """Everything over the pavement, in the front wall's frame."""
    front(m)
    roof(m)
    ends(m)
    frame(m)
    tubes(m)


def top(u):
    """How high the front edge stands at u: level, and bowed over each word."""
    u = np.asarray(u, float)
    return STRAIGHT + RISE * sum(np.clip(1 - ((u - x) / HALF) ** 2, 0, 1) for x in DOORS)


def _stops(gap=.3):
    """Points along the front edge, one at the foot of every bow so that it stays sharp."""
    must = [LEFT, RIGHT, *(x + s * HALF for x in DOORS for s in (-1, 1))]
    return np.unique(np.round(np.concatenate([np.arange(LEFT, RIGHT, gap), must]), 3))


def scallops(a, b, z, wide=.3, deep=.1):
    """The lower edge of a cloth from a to b: one round flap after another."""
    count = max(1, round((b - a) / wide))
    t = np.linspace(0, np.pi, 6)
    return np.concatenate([np.stack([a + (b - a) * (k + .5 - .47 * np.cos(t)) / count, z - deep * np.sin(t) ** .7], -1) for k in range(count)])


def _swing(u, z):
    """How far the cloth of the front stands out at u, z: it ripples between its ties, and its fringe blows."""
    low = np.clip((HEM + .06 - z) / .15, 0, 1)
    return OUT + .012 * np.sin(u * 2.9) + .009 * np.sin(u * 7.3 + 1) + low * (.02 + .025 * np.sin(u * 5.1 + 2))


def _spot(q):
    return np.stack([q[:, 0], -_swing(q[:, 0], q[:, 1]), q[:, 1]], -1)


def _dirty(m):
    """How grimy the cloth is: mildew in clouds, more along the hem, runs down from the top edge."""
    a = m.dice.uniform(0, 6, 4)

    def tone(q):
        cloud = .5 + .5 * np.sin(q[:, 0] * 1.3 + a[0]) * np.sin(q[:, 1] * 6 + q[:, 0] * .7 + a[1])
        runs = np.clip(np.sin(q[:, 0] * 11 + a[2]) + np.sin(q[:, 0] * 4.7 + a[3]) - .6, 0, 1)
        hem = np.exp(-np.clip(q[:, 1] - HEM + .05, 0, 9) / .15)
        return 1 - GRIME * (.18 * cloud + .3 * runs + .42 * hem)[:, None]
    return tone


def front(m):
    """The lettered front: one cloth with the words painted into it, every letter a little faded by the sun."""
    u = _stops()
    shape = np.concatenate([scallops(LEFT, RIGHT, HEM), np.stack([u, top(u)], -1)[::-1]])
    step = np.array([(.01, 0), (0, .01)])
    way = lambda q: unit(np.cross(*(_spot(q + d) - _spot(q - d) for d in step)))
    nets = [[(x, HEM - .3), (x, HIGH)] for x in u[1:-1:2]] + [[(LEFT - .1, z), (RIGHT + .1, z)] for z in (HEM + .02, HEM + .22)]
    writing.flat(m, "canvas", [(CANVAS, [[shape]])] + words(), cuts=nets, over=lambda q: (_spot(q), way(q)), tone=_dirty(m))


def words():
    """The name under the bows; between them what it says on every awning in town, in another hand each time."""
    mid, out = HEM + .3, []
    for x, word in zip(DOORS, ("SOGGY", "JOE'S", "BAR")):
        out += grown(moved(lay(word, "roman", .4, fine=.02), x, mid + .17), .024)
    a, b, c, d = ((p + q) / 2 for p, q in zip([LEFT] + [x + HALF for x in DOORS], [x - HALF for x in DOORS] + [RIGHT]))
    out += moved(lay("Cocktails", "lobster", fit=(1.55, .25)), a, mid - .06) + moved(lay("Piña Coladas", "script", fit=(2.5, .3)), b, mid - .05)
    out += moved(lay("Soggy Joe's", "marker", fit=(1.45, .19)), c - .74, mid - .05) + moved(lay("Special", "lobster", fit=(1.3, .34)), c + .74, mid - .05)
    out += moved(lay("Draught Beer", "marker", fit=(1.6, .2)), d, mid - .05)
    return [(INK, out)]


def roof(m):
    """The cloth from the front edge up to the wall, tight over its pipes and slack between them."""
    u, t = _stops(.25), np.linspace(0, 1, 6)[:, None]
    slack = .035 * np.sin(np.pi * t) * (1 - np.cos((u - LEFT) * 2 * np.pi / 1.6))
    z = top(u) * (1 - t) + HIGH * t - slack
    y = -_swing(u, top(u)) * (1 - t) + .01 * t
    p = np.stack(np.broadcast_arrays(u[None], y, z), -1)
    grime = _dirty(m)
    dull = np.concatenate([grime(np.stack([u + 3 * k, np.full(len(u), 3.3 + .2 * k)], -1)) for k in range(len(t))])
    from shop.colour import tint
    m.grid("canvas", p, None, np.stack(np.broadcast_arrays(u[None], t * 2.1), -1), tint=np.clip(1 - (1 - dull) * 1.5, .3, 1) * tint(CANVAS) * .94)


def ends(m):
    """The two ends, which come down like the front and carry the name round the corner."""
    for x, turn, text in ((LEFT, -90, "SOGGY JOE'S BAR"), (RIGHT, 90, "OPEN LATE")):
        with m.at(x, 0 if turn < 0 else -OUT, 0, turn=turn):
            high, low = (HIGH, STRAIGHT) if turn < 0 else (STRAIGHT, HIGH)
            shape = np.concatenate([scallops(0, OUT, HEM), [(OUT, low), (0, high)]])
            letters = moved(lay(text, "roman", fit=(OUT - .35, .3)), OUT / 2, HEM + .26)
            writing.flat(m, "canvas", [(CANVAS, [[shape]]), (INK, grown(letters, .008))], tone=_dirty(m), cuts=[[(-.1, HEM + .05), (OUT + .1, HEM + .05)]])


def frame(m):
    """The pipes under the cloth, the stays that hold them to the piers, and the lamps somebody has hung among them."""
    u = _stops(.5)
    tube(m, "zinc", np.stack([u, 0 * u - OUT + .035, top(u) - .03], -1), .019, 6, tint=PIPE)
    rod(m, "zinc", (LEFT + .02, -OUT + .04, HEM + .05), (RIGHT - .02, -OUT + .04, HEM + .05), .017, 6, tint=PIPE)
    for x in np.linspace(LEFT + .05, RIGHT - .05, 13):
        rod(m, "zinc", (x, -OUT + .035, float(top(x)) - .03), (x, -.01, HIGH - .05), .016, 6, end="none", tint=PIPE)
        rod(m, "zinc", (x, -OUT + .04, HEM + .05), (x, -OUT + .035, float(top(x)) - .03), .013, 5, end="none", tint=PIPE)
    piers = [PIER / 2 - .1] + [a - PIER / 2 for a, _ in MAIN[1:]] + [MAIN[-1][1] + PIER / 2]
    for x in piers:
        for way, z in ((-.9, 4.62), (-1.25, 4.42)):
            a, b = (x, -.11, z), (x + way * (x > 1) + .25 * (x < 1), -OUT + .03, STRAIGHT + .02)
            rod(m, "iron", a, b, .013, 6, tint="#4a4c4b")
            fittings.hoop(m, (x, -.12, z), (0, 1, 0), .035, .009, "iron", 8, "black")
            stain(m, "rustrun", x, z, .12, .7, .9, -.112)
    for x in np.linspace(1.1, 17.9, 7):
        rod(m, "iron", (x, -1.0, 3.55), (x, -1.0, 3.16), .006, 5, end="none", tint="black")
        lathe(m, "iron", [(.085, .1), (.05, .15), (.0, .17)], x, -1., 3., 8, tint="black")
        lathe(m, "led", [(0, -.02), (.05, 0), (.078, .05), (.085, .1)], x, -1., 3., 8, limit=90, tint="#ffc97e")


def tubes(m):
    """Green glass along the level stretches of the front edge, blue-white over the bows."""
    stops = [LEFT] + [x + s * HALF for x in DOORS for s in (-1, 1)] + [RIGHT]
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        u = np.linspace(a + .03, b - .03, 9 if k % 2 else 3)
        gas(m, [np.stack([u, top(u) + .012], -1)], "blue" if k % 2 else "green", -OUT - .05, .013, .05, closed=False)
    with m.at(LEFT, 0, 0, turn=-90):
        gas(m, [np.array([(.08, HIGH - .06), (OUT, STRAIGHT + .012)]), np.array([(.05, HEM + .04), (OUT - .03, HEM + .04)])], "green", -.04, .013, closed=False)
