"""Palms and bicycles for the Old Coast Guard Offices: date palms with the stumps of a hundred old leaves on them, thin young ones in round brick planters, a conch to
stand on a roof."""
import math

import numpy as np

from parts import plants
from parts.wear import stain
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import Model, net_normals, unit
from shop.outline import area
from shop.solids import beam, box, lathe, plate, rod, tube

from .lm_brick_guard_plan import IRON


def trunk(m, way, r, tint, seg=10, stuff="palmbark"):
    """A smooth stem along way, r thick at each of its places."""
    a, way = np.linspace(0, 2 * np.pi, seg + 1), np.asarray(way)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
    out = np.asarray(r, float)[:, None]
    p = np.asarray(way)[:, None] + np.stack([out * np.cos(a), out * np.sin(a), np.zeros((len(way), seg + 1))], -1)
    m.grid(stuff, p, net_normals(p), np.stack(np.broadcast_arrays(run[:, None] + m.slide()[0], a * .85 / 2 / np.pi), -1), tint=light(tint))          # once round


def stumps(m, way, r, pitch=.16, points=8):
    """What the saw left of the old leaves: ring over ring of stubs that stand out at their tips, each ring set half a stub round from the last. 32 triangles a ring."""
    t, count = np.linspace(0, 1, len(way)), int(way[-1][2] / pitch)
    a = np.linspace(0, 2 * np.pi, points * 2 + 1)
    tip = np.where(np.arange(points * 2 + 1) % 2, 1., 0.)
    for k in range(count):
        at = [np.array([np.interp((k + up) / count, t, np.asarray(way)[:, j]) for j in range(3)]) for up in (0, 1.1)]
        thick, turn = np.interp(k / count, t, r), a + k * np.pi / points
        out = np.stack([np.cos(turn), np.sin(turn), np.zeros_like(a)], -1)
        high = (tip * m.rnd(.05, .08) + m.dice.uniform(-.012, .012, len(a)) * (np.arange(len(a)) < points * 2))[:, None] * (0, 0, 1)
        net = np.stack([at[0] + out * thick * .96, at[1] + out * (thick + .022 + .034 * tip[:, None]) + high])
        shade = np.stack([np.full(len(a), .3), .72 + .28 * tip])[..., None] * light(m.pick(("#cdb79c", "#bba58b", "#d6c1a5")))
        m.grid("bare", net, np.stack([unit(out - (0, 0, .35))] * 2), None, tint=shade.reshape(-1, 3))
        if at[1][2] < 7.8:                                                   # below the crown one can look down on them, from the roof too: they have tops
            top = np.stack([net[1], at[1] + out * thick * .9 + (0, 0, .05)])
            m.grid("bare", top, np.broadcast_to((0., 0, 1), top.shape), None, tint="#a08c74")


def crown(m, top, leaves, long, low, droop, dead=.5):
    """A head of long feathers round a place: the youngest stand up, the oldest hang to low (1 is level with the youngest, -1 straight down)."""
    for k in range(leaves):
        around, up = k * 2.39996, 1 - (1 - low) * (k + .5) / leaves
        out = np.array([math.cos(around) * math.cos(up * 1.3), math.sin(around) * math.cos(up * 1.3), math.sin(up * 1.3)])
        size = long * m.rnd(.84, 1.1) * (1 if up > -.3 else .85)
        dry = up < low + .25 and m.chance(dead)
        plants.frond(m, top + unit(out) * .16, out + (0, 0, .25), size, size * .36, m.rnd(.8, 1.2) * droop, m.rnd(.62, 1.), dry=dry, plain=k % 3 != 0)


def datepalm(m, high, lean=0., leaves=52):
    """An old date palm with its round dark head, leaning in from the sea wind. 3,000 triangles."""
    t = np.linspace(0, 1, 12)
    way = np.stack([lean * t ** 1.6, .12 * np.sin(t * 2.2), high * t], -1)
    r = .16 + .09 * np.exp(-t * 7) + .05 * t ** 3
    trunk(m, way, r, "#6f6153"), stumps(m, way, r)
    lathe(m, "bare", [(0, -.5), (.2, -.35), (.27, -.1), (.2, .15), (0, .3)], *way[-1], 9, limit=70, tint="#6a5233")
    crown(m, way[-1], leaves, 2.7, -.55, 1.15)
    stain(m, "mud", 0, 0, 1.3, 1.2, .8, .006, flat=True)


def coconut(m, high, lean=(-1.8, 0.), leaves=22, reach=3.9):
    """A tall coconut palm: a thin grey stem that bends up to the light, feathers of that reach, a handful of nuts. 950 triangles."""
    t = np.linspace(0, 1, 11)
    way = np.stack([lean[0] * t ** .7 + .25 * np.sin(t * 5), lean[1] * t, high * t - .1 * (1 - t)], -1)
    trunk(m, np.vstack([way, way[-1] + (0, 0, .07)]), [*(.1 + .035 * (1 - t) + .13 * np.exp(-t * 14)), .004], "#b9ad98", 8)
    for k in range(5):
        a = k * 1.35
        lathe(m, "gloss", [(0, -.15), (.1, -.09), (.12, .0), (.07, .1), (0, .13)], *(way[-1] + (.2 * math.cos(a), .2 * math.sin(a), -.14 - .06 * (k % 2))), 6, limit=80, tint=m.pick(("#7c8a3a", "#9a8a3e", "#8a6a35")))
    crown(m, way[-1], leaves, reach, -.55, 1.25, .35)


def youngpalm(m, high, lean=0.):
    """A thin grey palm in a round planter of bricks. 900 triangles."""
    t = np.linspace(0, 1, 9)
    way = np.stack([lean * t ** 1.5, .05 * np.sin(t * 3), .2 + (high - .2) * t], -1)
    trunk(m, way, .075 + .05 * np.exp(-t * 6), "#c2baa9")
    trunk(m, way[-1] + np.array([(0, 0, 0), (lean * .03, 0, .28), (lean * .06, 0, .5), (lean * .07, 0, .62)]), [.07, .075, .04, .003], "#a3b35c", stuff="gloss")          # it ends in a shoot that is still shut
    crown(m, way[-1] + (0, 0, .5), 12, 1.55, -.05, 1.5, 0.)
    lathe(m, "oldbrick", [(.5, -.3), (.5, .34), (.38, .34), (.38, .2)], seg=14, limit=40, tint="#ffd9c6")
    lathe(m, "soil", [(.4, .24), (0, .27)], seg=12)


# a bicycle ---------------------------------------------------------------------------------------------------------------------

def _wheel():
    """A wheel lying flat: a tyre round a bright rim, a hub, and sixteen spokes that lean in turn to either end of it."""
    kit = Model("wheel", 3)
    lathe(kit, "rubber", [(.322, -.016), (.345, -.012), (.35, 0), (.345, .012), (.322, .016)], seg=18, limit=80)
    lathe(kit, "chrome", [(.322, .016), (.306, 0), (.322, -.016)], seg=18, limit=80)
    rod(kit, "chrome", (0, 0, -.055), (0, 0, .055), .017, 6)
    for k in range(16):
        a, h = k * math.pi / 8, .035 * (-1) ** k
        (x, y), s, c = (.31 * math.cos(a), .31 * math.sin(a)), .0025 * math.sin(a), .0025 * math.cos(a)
        p, q = (x + s, y - c, 0), (x - s, y + c, 0)
        kit.put("chrome", [p, q, (0, 0, h)], [(0, 1, 2)], tint="silver"), kit.put("chrome", [q, p, (0, 0, h)], [(0, 1, 2)], tint="silver")
    return kit


def bicycle(m, tint, basket=False):
    """A bicycle along x, its front wheel at the right. 1,000 triangles."""
    back, fore, crank, seat, neck = (-.52, 0, .35), (.55, 0, .35), (-.06, 0, .31), (-.2, 0, .82), (.38, 0, .86)
    for x, _, z in (back, fore):
        with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
            m.place(_wheel(), [(0, 0, 0)])
    for a, b, r in ((crank, seat, .017), (crank, neck, .02), (seat, neck, .017), ((.4, 0, .8), (.35, 0, 1.0), .016), (seat, (-.23, 0, .93), .013)):
        rod(m, "gloss", a, b, r, 6, tint=tint)
    for s in (-1, 1):                                        # a leg on either side of each wheel
        for (x0, _, z0), (x1, _, z1), near in ((fore, (.4, 0, .8), .034), (back, seat, .016), (back, crank, .03)):
            rod(m, "gloss", (x0, s * .05, z0), (x1, s * near, z1), .0095, 5, tint=tint)
        x = -.06 + .075 * s
        beam(m, "iron", (-.06, s * .065, .31), (x, s * .065, .31 + .15 * s), .022, .012, up=(0, 1, 0), bevel=0, tint=IRON)
        box(m, "rubber", (x - .05, s * .12 - .05, .3 + .15 * s), (x + .05, s * .12 + .05, .32 + .15 * s), bevel=0, tint="black")
        rod(m, "rubber", (.21, s * .293, .992), (.14, s * .35, .975), .016, 6, tint="black")
    rod(m, "gloss", (.4, -.04, .8), (.4, .04, .8), .014, 6, tint=tint)
    beam(m, "gloss", (.03, -.056, .335), (-.5, -.056, .36), .006, .055, bevel=0, tint=tint)          # what keeps the chain off one's trousers
    tube(m, "chrome", [(.2, -.3, .99), (.3, -.24, 1.02), (.36, 0, 1.0), (.3, .24, 1.02), (.2, .3, .99)], .012, 5)
    box(m, "rubber", (-.37, -.075, .93), (-.12, .075, .98), bevel=.025, tint="black")
    if basket:
        _basket(m)


def _basket(m):
    """Four sides and a floor of wicker, seen from inside and out."""
    for by, way in ((0, 1), (.006, -1)):
        x0, x1, y = .42 + by, .68 - by, .17 - by
        c = [(x0, -y), (x1, -y), (x1, y), (x0, y)]
        sides = [[(*a, .8), (*b, .8), (*b, 1.02), (*a, 1.02)][::way] for a, b in zip(c, c[1:] + c[:1])]
        m.quads("wicker", sides + [[(*p, .8 + by) for p in c][::-way]], tint="tan")
    out, inner = ([(.42 + by, by - .17), (.68 - by, by - .17), (.68 - by, .17 - by), (.42 + by, .17 - by)] for by in (0, .006))
    m.quads("wicker", [[(*out[j], 1.02), (*out[k], 1.02), (*inner[k], 1.02), (*inner[j], 1.02)] for j, k in ((0, 1), (1, 2), (2, 3), (3, 0))], tint="tan")          # its rim


# a shark ----------------------------------------------------------------------------------------------------------------------------

def shark(m, long=2.4):
    """A plastic shark along x with its nose at the left: blue above, white below, a grin that was painted on by hand. 750 triangles."""
    t, a = np.concatenate([[-.015], np.linspace(0, 1, 15), [1.01]]), np.linspace(0, 2 * np.pi, 13)
    fat = .135 * np.sin(np.pi * np.clip(t * .93 + .03, 0, 1) ** .62) + .012
    fat[[0, -1]] = .002
    ring = np.stack([np.cos(a) * .82, np.sin(a)], -1)
    p = np.stack([np.repeat(t[:, None] - .5, 13, 1), fat[:, None] * ring[:, 0], fat[:, None] * ring[:, 1] + .02 * np.sin(t * 3)[:, None]], -1) * long
    white = (np.sin(a) < -.3 + .25 * np.cos(t[:, None] * 5)) * 1.
    tone = white[..., None] * light("#e9e7df") + (1 - white[..., None]) * light("#3f7fa6")
    _sheet(m, p, p.mean(1, keepdims=True) + np.zeros_like(p), tone, False)
    with m.at(size=long):
        for shape in ([(-.1, .1), (.08, .1), (.1, .25), (.06, .27)], [(.4, .02), (.47, .02), (.57, .2), (.53, .21)], [(.41, .03), (.48, .0), (.55, -.13), (.52, -.13)],
                      [(.24, .07), (.3, .06), (.33, .11), (.31, .12)]):
            _fin(m, shape, 0)
        for s in (-1, 1):
            with m.at(-.16, s * .07, -.06, lean=0, tip=s * 62):
                _fin(m, [(0, 0), (.13, 0), (.2, -.22), (.16, -.23)], 0)
            lathe(m, "gloss", [(0, -.016), (.014, -.008), (.016, 0), (.014, .008), (0, .016)], -.37, s * .072, .045, 7, tint="white")
            box(m, "gloss", (-.376, s * .088 - .004, .038), (-.364, s * .088 + .004, .05), bevel=0, tint="black")
        for k in range(9):
            b = math.radians(-58 + 14.5 * k)
            x, y = -.33 - .055 * math.cos(b), .07 * math.sin(b)
            box(m, "gloss", (x - .008, y - .006, -.085 + .012 * abs(math.sin(b))), (x + .008, y + .006, -.055), bevel=0, hide="t", tint="white")


def _fin(m, shape, y, thick=.014):
    shape = shape if area(shape) > 0 else shape[::-1]
    plate(m, "gloss", shape, thick, y=y - thick / 2, tint="#3a7399")


# a conch ------------------------------------------------------------------------------------------------------------------------

def conch(m, size=1.):
    """A queen conch about 2.3 times size high, its point up and its pink mouth to the viewer: a tube wound round an axis, wider with every turn, with knobs on its
    shoulder and its last edge spread like a wing. 4,000 triangles."""
    turns, n, k = 3.7, 97, 19
    t, a = np.linspace(0, 1, n)[:, None], np.linspace(0, 2 * np.pi, k)
    way, s = 2 * np.pi * turns * (1 - t), np.exp(-.8 * turns * (1 - t)) * size
    wing = np.clip((t - 1) * turns / .34 + 1, 0, 1)
    knob = np.maximum(0, np.cos(way * 8)) ** 2 * np.exp(-((a - .95) / .5) ** 2) * (1 - wing)
    far = .41 * np.cos(a) * (1 + .95 * wing ** 1.5 * (np.cos(a) > 0)) * (1 + .014 * np.cos(a * 27)) + .17 * knob
    up = np.where(np.sin(a) > 0, .42 + .38 * wing ** 2 * np.clip(np.cos(a) + .4, 0, 1), 1.05) * np.sin(a) + .15 * knob
    r, z = s * (.41 + far), s * (-1.2 + up)
    p = np.stack([r * np.cos(way), r * np.sin(way) - .25 * size * (wing * np.clip(np.cos(a), 0, 1)) ** 2, z], -1)
    mid = np.stack([s * .41 * np.cos(way), s * .41 * np.sin(way), -1.2 * s], -1)
    grain = noise(p.reshape(-1, 3) / size, .5, 4).reshape(n, k, 1)
    shell = light("#ecd2a8") * (1 - knob[..., None]) + light("#d9855d") * knob[..., None]
    _sheet(m, p, mid, shell * (1 - .35 * grain), False)
    mouth = slice(n - 17, n)
    q = mid[mouth] + (p[mouth] - mid[mouth]) * .965
    _sheet(m, q, mid[mouth], np.broadcast_to(light("#f0788c"), q.shape) * (1.05 - .5 * np.linspace(1, 0, 17)[:, None, None] ** 1.5), True)
    lip = np.stack([p[-1], q[-1]])
    _sheet(m, lip, np.broadcast_to(lip.mean((0, 1)) + (0, 9, 0), lip.shape), np.broadcast_to(light("#f6a8ae"), lip.shape), False)


def _sheet(m, p, mid, tone, inside):
    """A net of corners that looks away from its middle line, or towards it."""
    n = net_normals(p)
    if (((p - mid) * n).sum() < 0) != inside:
        p, tone, n = p[:, ::-1], tone[:, ::-1], -n[:, ::-1]
    m.grid("gloss", p, n, None, tint=tone.reshape(-1, 3))
