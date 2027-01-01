"""What the smokehouses of Isla Rosa have in common: soot that grows towards the roof, thick walls with a dark room inside, racks of fish, embers, split logs."""
import math
from contextlib import contextmanager

import numpy as np

from parts import walls
from shop.colour import tint as to_light
from shop.mesh import Model, unit
from shop.outline import circle
from shop.solids import beam, box, floor, panel, rod

SHINES = ("lamp", "neon", "led", "glass", "atlas_rooms", "atlas_halls", "atlas_grime")


# soot ---------------------------------------------------------------------------------------------------------

@contextmanager
def sooty(m, left):
    """Everything drawn in here loses light afterwards: left(p) says for points p of the model how much of it stays, one number for each point or one each for
    red, green and blue."""
    before = {name: len(pile.c) for name, pile in m.piles.items()}
    yield
    for name, pile in m.piles.items():
        if name not in SHINES:
            for p, c in zip(pile.p[before.get(name, 0):], pile.c[before.get(name, 0):]):
                if len(p):
                    c[:, :3] *= np.asarray(left(p)).reshape(len(p), -1)


def rising(top, deep, most=.85, wander=.35):
    """Soot that thickens upwards: none below top - deep, most of the light gone at top. Its lower edge wanders, as smoke has no ruler."""
    def left(p):
        wave = np.sin(p[:, 0] * 2.1 + .7) * np.sin(p[:, 1] * 1.7 + 1.9) + .5 * np.sin(p[:, 0] * 4.7 + p[:, 1] * 3.9)
        t = np.clip((p[:, 2] - top + deep + wander * wave) / deep, 0, 1)
        return 1 - most * t * t * (3 - 2 * t)
    return left


# walls and the room behind them -------------------------------------------------------------------------------

def thick(m, a, b, shape, holes=(), stuff="cinder", tint=None, inside="#a3988a", deep=.22, age=.4, gone=(), reveal=True):
    """A wall from a to b seen from both sides, its stones running on over the whole of it. gone are places nobody sees from outside."""
    long = math.dist(a, b)
    with m.along(a, b):
        m.still = True
        walls.render(m, shape, [*holes, *gone], tint, stuff, age, cut=.5)
        m.still = False
        inner = np.clip(np.asarray(shape, float), (deep, .03), (long - deep, 99))
        top = float(np.max(np.asarray(shape, float)[:, 1]))
        with sooty(m, rising(top + .3, 3.2, .93, .3)):
            panel(m, stuff, inner, holes, deep, .8, flip=True, tint=inside)
        for hole in holes if reveal else ():
            walls.reveals(m, [hole], deep, stuff, tint, sides="lrt" if hole[1] < .1 else "lrtb")


def limewash(m, x0, x1, z0, z1, tint, fade=.8):
    """Thin paint on block, its upper edge as a brush leaves it. It holds well in some places and hardly in others, and its picture
    lies askew, so that the worn spots never stand in a row."""
    xs = np.linspace(x0, x1, max(2, round((x1 - x0) / .35)) + 1)
    top = z1 + np.array([m.rnd(-.035, .035) for _ in xs])
    rows = np.stack([np.stack([xs, xs * 0 - .004, z0 + (top - z0) * t], -1) for t in (0, .5, 1)])
    calm = .5 + .5 * np.sin(xs * 1.1 + m.rnd(0, math.tau)) * np.sin(xs * .43 + m.rnd(0, math.tau))
    left = np.stack([fade * (.58 + .4 * calm), fade + (1 - fade) * (calm * 1.3 - .3), fade + (1 - fade) * .8 * calm])
    a = m.rnd(.5, 1.)
    askew = rows[..., (0, 2)] @ np.array([(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))]) * .8 + m.slide()
    m.grid("wallpaint", rows, np.broadcast_to((0., -1, 0), rows.shape), askew, tint=tint, fade=left.ravel())


def ground(m, x0, y0, x1, y1, z=.03, stuff="cement", tint="#6b6257"):
    """A floor that ash and fat have made dark."""
    floor(m, stuff, [(x1, y1), (x0, y1), (x0, y0), (x1, y0)][::-1], z, cut=1.3, tint=tint)


FISH = np.array([(0, .011, .011, .010), (.06, .013, .014, .012), (.17, .03, .034, .024), (.34, .048, .056, .036), (.54, .055, .068, .041), (.72, .052, .064, .038),
                 (.775, .051, .062, .037), (.79, .049, .06, .036), (.9, .04, .047, .029), (.985, .014, .02, .012), (1., .001, .004, .001)])          # how far down, then how far out: back, belly, cheek
SMOKED = ("#22140b", "#4e2d14", "#85521f", "#b58a4c", "#85521f", "#4e2d14")          # from the back round one flank to the belly and up the other

FLESH = ("#3a1c0c", "#7c4a1c", "#8c5a24", "#3a1c0c", "#33200f", "#33200f", "#3a1c0c")


def kingfish(m, split=False, long=.82, plain=False):
    """A kit of one kingfish hanging by its tail from 0, 0, 0, head down and seen from both sides, its back towards +x: 150 triangles. split is opened along its back and spread
    flat, plain is for the rows behind the first and has a third of the triangles."""
    kit = Model("kingfish", int(m.dice.integers(1 << 30)))
    line = FISH[[0, 2, 4, 6, 8, 10]] if plain else FISH
    a = np.linspace(0, math.tau, 7)
    way, across = np.cos(a), np.sin(a) * (.3 if split else 1)
    out = np.where(way > 0, line[:, 1:2], line[:, 2:3]) * way * (1.75 if split else 1)
    net = np.stack([out, line[:, 3:] * across, np.repeat(-line[:, :1] * long, 7, 1)], -1)
    kit.grid("smooth", net[::-1], None, None, tint=_hide(line, split)[::-1].reshape(-1, 3))
    _fins(kit, split, plain)
    if not (split or plain):
        for y, turn in ((-.0262, 1), (.0262, -1)):
            eye = circle(.0085, 6, .012, -.9 * long + .012)
            kit.quads("smooth", [[(x, y, z) for x, z in q][::turn] for q in (eye[:4], eye[[0, 3, 4, 5]])], tint="#17110d")
    return kit


def _hide(line, split):
    """The colours of a smoked fish at every corner. One that is split shows its flesh, with the line of its spine, to one side and its skin to the other."""
    shade = np.where(np.abs(line[:, 0] - .79) < .003, .3, np.where(line[:, 0] > .78, .62, 1.))          # the gill, and a head darker than the rest
    if split:
        shade = shade * np.where(np.arange(len(line)) % 2, .8, 1.)
    skin = np.stack([to_light(c) for c in (FLESH if split else (*SMOKED, SMOKED[0]))])
    return skin[None] * shade[:, None, None]


def _fins(kit, split, plain):
    """Its tail, over the pole, and the fins on its back and belly, seen from both sides."""
    fins = [[(-.008, -.02), (.008, -.02), (.08, .1), (0, .045)], [(-.008, -.02), (0, .045), (-.08, .1), (-.008, -.01)]]
    if not split:
        fins += [[(.085, -.25), (.055, -.17), (.03, -.2), (.04, -.3)], [(-.055, -.14), (-.085, -.2), (-.045, -.25), (-.033, -.17)]][:2 - plain]
    for y, turn in ((-.00005, 1), (.00005, -1)):
        kit.quads("smooth", [[(x, y, z) for x, z in q][::turn] for q in fins], tint="#4a2c16")


def racks(m, x0, x1, ys, zs, n):
    """Poles from wall to wall, and kingfish hung from them by the tail, some whole, some split and spread."""
    near = kingfish(m), kingfish(m, True)
    far = kingfish(m, plain=True), kingfish(m, True, plain=True)
    for z in zs:
        for y in ys:
            kits = near if y == max(ys) and z == min(zs) else far
            rod(m, "dark", (x0, y, z + .03), (x1, y, z + .03), .03, 6)
            for k in range(n):
                x = x0 + (x1 - x0) * (k + .5 + m.rnd(-.2, .2)) / n
                with sooty(m, lambda p: np.full(len(p), m.rnd(.45, .9))):
                    m.place(kits[m.chance(.4)], [(x, y, z - .03, m.rnd(-35, 35) + 90 * m.chance(.3), m.rnd(.82, 1.08))], shift=False)


def embers(m, x, y, z, r=.55, coals=16, glow="#ff5a18"):
    """A fire kept low under the fish: stones round it, ash, charred ends and coals that light the room."""
    for k in range(9):
        a = math.tau * k / 9 + m.rnd(-.1, .1)
        box(m, "cinder", (x + r * math.cos(a) - .11, y + r * math.sin(a) - .09, z), (x + r * math.cos(a) + .11, y + r * math.sin(a) + .09, z + m.rnd(.12, .2)), bevel=0, tint="#5c564d", vary=.1)
    floor(m, "cement", circle(r * .95, 10, x, y), z + .05, tint="#8b867c")
    for _ in range(coals):
        a, d = m.rnd(0, math.tau), r * .7 * m.rnd() ** .5
        with m.at(x + d * math.cos(a), y + d * math.sin(a), z + .07, turn=m.rnd(0, 360), tip=m.rnd(-25, 25)):
            lit = m.chance(.45)
            box(m, "led" if lit else "dark", (-.07, -.035, -.03), (.07, .035, .03), bevel=0, tint=glow if lit else "#2a2522")
    box(m, "neon", (x - .07, y - .05, z + .05), (x + .07, y + .05, z + .1), bevel=.01, tint=glow)
    for k in range(3):
        a = 2.1 * k + m.rnd(0, .8)
        rod(m, "dark", (x + .08 * math.cos(a), y + .08 * math.sin(a), z + .16), (x + .7 * math.cos(a), y + .7 * math.sin(a), z + .08), .045, 6, tint="#4a423a")


# timber -------------------------------------------------------------------------------------------------------

def log(m, a, b, r, seg=7, bark="dark", tint=None, cut="#c9a878"):
    """A split or round log from a to b: bark round it, and pale wood where the saw went through. 24 triangles."""
    rod(m, bark, a, b, r, seg, end="none", tint=tint, vary=.12)
    a, b = np.asarray(a, float), np.asarray(b, float)
    for end, way in ((a, a - b), (b, b - a)):
        with m.facing(end, *_across(way)):
            floor(m, "bare", circle(r, seg), .0, tint=cut, vary=.1)


def _across(way):
    """Two ways square to the given one, so that x cross y points along it."""
    z = unit(way)
    x = unit(np.cross((0, 0, 1.), z)) if abs(z[2]) < .9 else np.array([1., 0, 0])
    return x, np.cross(z, x)


def woodpile(m, long=1.6, high=1.1, deep=.5, r=(.055, .095), tint=None, stakes=True):
    """Mangrove and buttonwood stacked between stakes, in the frame of a wall: x from 0 to long, standing out to y = -deep. 24 triangles a log."""
    z, row = .05, 0
    while z < high:
        x = m.rnd(.02, .1)
        while x < long - .08:
            size = m.rnd(*r)
            log(m, (x + size, -deep + m.rnd(-.06, .05), z + size), (x + size + m.rnd(-.02, .02), -.05 - m.rnd(0, .05), z + size + m.rnd(-.01, .01)), size, 6, tint=tint)
            x += size * 2 + .004
        z, row = z + sum(r) * .88, row + 1
    if stakes:
        for x in (-.03, long + .05):
            beam(m, "dock", (x, -deep * .5, -.4), (x, -deep * .5, high + .22), .07, .07, bevel=.004)
