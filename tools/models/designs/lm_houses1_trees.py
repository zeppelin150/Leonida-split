"""The trees of the three grand houses: coconut palms that lean, a stout old date palm, and the orange-flowered cordia in front of the writer's gallery.
Every one of them stands at the frame's origin. The cabbage palms come from parts/plants_more.py."""
import math

import numpy as np

from parts import plants
from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import lathe, tube

GOLDEN = 2.39996                                                 # the turn from one leaf to the next, in radians


def _ring(k, up):
    """A way round the compass and up, for the k-th leaf of a crown."""
    a = k * GOLDEN
    return np.array([math.cos(a), math.sin(a), up])


def _trunk(m, line, wide, paints, seg, run, knobs=None):
    """A bark skin round a line, as wide as told at each of its points. paints: a light value for each point. knobs: how far, as a share of the width, every
    second corner stands out and its neighbours lie back at each point, which draws the net of scars that old leaves leave behind."""
    way = unit(np.gradient(line, axis=0))
    side = unit(np.cross((0, 1., 0), way))
    ahead, a = np.cross(way, side), np.linspace(0, 2 * math.pi, seg + 1)
    n = np.cos(a)[None, :, None] * side[:, None] + np.sin(a)[None, :, None] * ahead[:, None]
    knob = (0. if knobs is None else np.asarray(knobs)[:, None]) * (-1.) ** (np.arange(len(line))[:, None] + np.arange(seg + 1)[None])
    uv = np.stack(np.broadcast_arrays(run[:, None] + m.slide()[0], np.linspace(0, .85, seg + 1)[None]), -1)          # the picture goes round once
    net = line[:, None] + n * (wide[:, None] * (1 + knob))[..., None]
    m.grid("palmbark", net, n if knobs is None else None, uv, tint=(paints[:, None] * (1 + 2.2 * knob[..., None])).reshape(-1, 3))


def palm(m, high=8., lean=(.5, .4), leaves=18, r=.155, long=2.5):
    """A tall coconut palm: a grey trunk that leans and straightens up again, ringed by the leaves it has dropped, its crown, two dead leaves and a bunch of
    nuts. About 1,250 triangles."""
    t = np.linspace(0, 1, 21) ** 1.5                            # the rings lie closer where one stands beside them
    line = np.stack([lean[0] * np.sin(t * 1.9) + .1 * np.sin(t * 5), lean[1] * np.sin(t * 1.9), t * (high + .15) - .15], -1)
    wide = r * (1.15 * np.exp(-t * 16) + 1 - .45 * t) * (1 + .035 * (-1) ** np.arange(21))
    damp = np.exp(-t * high / .7)[:, None]
    tone = light("#c6beb0") * (1 + .08 * (-1.) ** np.arange(21) * m.dice.uniform(.5, 1.2, 21))[:, None]
    _trunk(m, line, wide, tone * (1 - damp) + light("#8a826c") * damp, 8, t * high)
    top, neck = line[-1], wide[-1]
    lathe(m, "bare", [(neck, -.34), (neck * 1.55, -.06), (.05, .22), (0, .3)], top[0], top[1], top[2], 8, limit=80, tint="#8d8452")
    for k in range(leaves + 2):
        turn, old = k * 2.4 + m.rnd(-.2, .2), k >= leaves
        up = -.35 if old else 2.2 * (1 - k / leaves) ** 1.3 + .1
        out = np.array([math.cos(turn), math.sin(turn), up])
        plants.frond(m, top + out * (.1, .1, .02), out, long * m.rnd(.85, 1.05) * (.8 if old else 1), long * .34, 2. if old else m.rnd(1.2, 1.7), m.rnd(.78, 1.), dry=old)
    for k in range(5):
        x, y = top[0] + .2 * math.cos(k * 1.3), top[1] + .2 * math.sin(k * 1.3)
        lathe(m, "leaves", [(0, -.13), (.09, -.06), (.1, .02), (0, .1)], x, y, top[2] - .12, 7, limit=80, tint="#a8a05c")


def date_palm(m, high=5.2, r=.27, leaves=46, long=2.7):
    """An old Canary date palm: a trunk as thick as a barrel in a net of leaf scars, swelling under a dense round head of stiff feathers, with orange fruit
    stalks among them. About 2,100 triangles."""
    z = np.concatenate([[-.1], np.linspace(.08, high - .75, 18), np.linspace(high - .6, high - .05, 5)])
    swell = np.exp(-((z - high + .3) / .34) ** 2)
    wide = r * (1 + .55 * np.exp(-z.clip(0) / .22) + .5 * swell)
    green = swell[:, None] * .8
    tone = (light("#a3947c") * (1 - green) + light("#8d7a4e") * green) * m.dice.uniform(.86, 1.08, (len(z), 1))
    _trunk(m, np.stack([.05 * np.sin(z * .6), 0 * z, z], -1), wide, tone, 14, z, .045 + .05 * swell)
    top = np.array([.05 * math.sin(high * .6), 0, high])
    lathe(m, "bare", [(r * 1.3, -.12), (r * 1.1, .1), (0, .4)], *top, 9, limit=90, tint="#8d7a4e")
    for k in range(leaves):
        age = k / leaves
        up = 2.6 * (1 - age) ** 1.5 - .42 * age
        way, size = _ring(k, up), long * m.rnd(.9, 1.06) * (.8 + .2 * min(1., age * 4))
        flat = way * (1, 1, 0)
        plants.cards(m, "frond", [top + flat * .16 - (0, 0, .2 * age)], [way], [(0, 0, 1.2) - flat * .4], [size], wide=size * .29, droop=m.rnd(.5, .85) + .45 * age, fold=-.5, rows=4,
                     tone=m.rnd(.78, 1.), rise=(.62, 1.), tint=(.86, .95, .9), centre=top - (0, 0, 1.6), bent=.3, both=age < .7)
    for k in range(7):                                          # fruit on its stalks, and two leaves about to fall
        way = _ring(k * 1.3 + 1, .35)
        plants.cards(m, "dryfrond", [top + way * .2], [way], [(0, 0, 1)], [1.25 if k < 5 else long * .9], wide=.34 if k < 5 else .7, droop=2.1, fold=-.5, rows=3,
                     tint=(1., .7, .3) if k < 5 else None, both=True)


def cordia(m, high=6.9, wide=4.8, flowers=46, shy=0.):
    """The tree that flowers orange all year: a pale trunk that gives off one limb after another above a man's height, with leaves only towards their ends, so
    that one sees the house through it. shy: how much shorter its limbs are towards -y, where the house stands. About 2,800 triangles."""
    bark, heaps = dict(end="none", tint="#b3a895"), []
    leader = np.array([(0, 0, -.15), (-.05, .03, .6), (.06, -.04, 1.5), (-.04, .05, 2.6), (.1, 0, 3.9), (.02, .12, high - 1.15)])
    tube(m, "bark", [tuple(p) for p in leader], (.21, .15, .135, .1, .07, .035), 8, **bark)
    heaps.append((*(leader[-1] + (0, 0, .3)), .85))
    for k, (foot, turn, far, tall) in enumerate(((1.35, 25, 1., .6), (1.75, 205, 1., .66), (2.3, 110, .82, .74), (2.5, 300, .86, .6), (3.3, 250, .6, .92), (3.5, 60, .62, .88))):
        a = math.radians(turn) + m.rnd(-.15, .15)
        out = np.array([math.cos(a), math.sin(a), 0])
        start = np.array([np.interp(foot, leader[:, 2], leader[:, j]) for j in (0, 1)] + [foot])
        reach, thick = out * wide * .36 * far * (1 - shy * max(0., -out[1])), .088 - .011 * k
        knee, tip = start + reach * .42 + (0, 0, (high * tall - foot) * .42), start + reach + (0, 0, high * tall - foot - .5)
        tube(m, "bark", [tuple(start), tuple(start + reach * .16 + (0, 0, .24)), tuple(knee), tuple(tip)], (thick, thick * .85, thick * .7, thick * .35), 6, **bark)
        for j in (0, 1)[:2 if k < 4 else 1]:
            b = a + (-.75, .75)[j] + m.rnd(-.2, .2)
            end = tip + np.array([math.cos(b), math.sin(b), 0]) * m.rnd(.35, .6) + (0, 0, m.rnd(.1, .5))
            tube(m, "bark", [tuple(knee + (tip - knee) * .5), tuple((knee + tip) / 4 + end / 2 + (0, 0, .05)), tuple(end)], (.03, .022, .01), 4, **bark)
            heaps.append((*end, m.rnd(.62, .86)))
    _foliage(m, np.array(heaps), high, flowers)


def _foliage(m, heaps, high, flowers, each=17):
    """Loose balls of leaves at the ends of the twigs, dark inside, with heads of orange flowers all over their outsides."""
    k, i = np.repeat(np.arange(len(heaps)), each), np.tile(np.arange(each), len(heaps))
    up = 1 - 1.7 * (i + .5) / each
    a = i * GOLDEN + np.repeat(m.dice.uniform(0, 6.3, len(heaps)), each)
    d = np.stack([np.cos(a) * np.sqrt(1 - up ** 2), np.sin(a) * np.sqrt(1 - up ** 2), up], -1)
    middle, r = heaps[k, :3], heaps[k, 3]
    p = middle + d * (r * m.dice.uniform(.4, 1.1, len(k)))[:, None] * (1, 1, .74)
    way = unit(d * .9 + (0, 0, .25) + m.dice.normal(0, .4, d.shape))
    size = m.dice.uniform(.55, .85, len(k))
    tone = .6 + .4 * np.clip((p[:, 2] - high * .5) / (high * .42), 0, 1)
    for name, mine in (("hibiscus", i % 3 == 0), ("glossy", i % 3 == 1), ("vine", i % 3 == 2)):
        plants.cards(m, name, p[mine] - way[mine] * size[mine][:, None] * .5, way[mine], d[mine] + (0, 0, .5), size[mine], droop=m.dice.uniform(.2, .8, mine.sum()), fold=-.45,
                     tone=tone[mine], rise=(.72, 1.), centre=middle[mine] - (0, 0, .3), bent=.6, both=True)
    far = np.flatnonzero((up > -.35) & (np.linalg.norm(p - middle, axis=1) > r * .6))
    pick = m.dice.choice(far, min(flowers, len(far)), replace=False)
    for shift in ((0, 0, 0), (.11, .04, -.04), (-.05, .1, -.06)):
        plants.blooms(m, "ixora", p[pick] + way[pick] * size[pick][:, None] * .35 + shift, d[pick] + (0, 0, .15), m.dice.uniform(.07, .115, len(pick)), .8)
