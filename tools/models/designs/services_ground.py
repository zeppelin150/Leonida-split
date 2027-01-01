"""What the yards stand on: a slab of concrete, or a skin of old asphalt that has been dug up and closed again more than once."""
import numpy as np

from parts import gardens, wear, yard_more
from shop.colour import tint as light

TOP = .08          # how high the ground of a yard lies over the land
GROUND = "concrete"          # tinted dark and laid without joints: tar is nearly black, and gravel is brown


def ground(m, half, deep, cracked, tint, piece=3.):
    """A slab with what years have spilled on it, its edges going into the ground, weeds in its joints."""
    spots = yard_more.slab(m, 2 * half, 2 * deep, TOP, 0, 0, piece, tint, cracked, .25, "concrete")
    edges(m, half, deep, "concrete", tint, .035)
    for x, y, r in spots[::4]:
        if abs(x) > 3.5 or y < 0:
            with m.at(x, y, TOP):
                gardens.tuft(m, m.pick(("grass", "grass", "fern")), [(0, 0, 0)], max(.2, r * 1.4), 3)


def edges(m, half, deep, stuff, tint, low=0.):
    """The sides of the slab, down into the earth."""
    for a, b in (((half, deep), (-half, deep)), ((-half, deep), (-half, -deep)), ((-half, -deep), (half, -deep)), ((half, -deep), (half, deep))):
        with m.along(a, b):
            long = float(np.hypot(a[0] - b[0], a[1] - b[1]))
            m.quads(stuff, [[(0, 0, -.5), (long, 0, -.5), (long, 0, TOP - low), (0, 0, TOP - low)]], tint=tint)


def asphalt(m, half, deep, tint="#75736f", cracks=20):
    """Asphalt gone grey in the sun, darker where oil and tyres have been, with closed trenches, and cracks that the weeds have found. 20 triangles a crack."""
    nx, ny = round(2 * half / 1.5), round(2 * deep / 1.5)
    x, y = np.meshgrid(np.linspace(-half, half, nx + 1), np.linspace(-deep, deep, ny + 1))
    slow = m.dice.uniform(-1, 1, (ny // 3 + 2, nx // 3 + 2))
    grain = slow[np.ix_(np.arange(ny + 1) // 3, np.arange(nx + 1) // 3)] * .1 + m.dice.uniform(-.05, .05, x.shape)
    m.grid(GROUND, np.stack([x, y, np.full(x.shape, TOP)], -1), uv=np.stack([x, y], -1), tint=(light(tint) * (1 + grain)[..., None]).reshape(-1, 3))
    edges(m, half, deep, GROUND, tint)
    for a, b, wide, shade in (((-half, -.6), (3.2, .5), .8, "#5c5b59"), ((3.2, .5), (3.9, deep), .8, "#605f5c"), ((6.1, 1.), (9.4, 1.3), 2.1, "#87857f"), ((-5.6, 5.6), (-2.9, 5.5), 1.9, "#686662"), ((10.4, -1.2), (13.6, -1.3), 1.5, "#5a5957")):
        mend(m, a, b, wide, shade)
    for _ in range(cracks):
        crack(m, m.rnd(-half + 1, half - 1), m.rnd(-1.5, deep - 1), m.rnd(2., 5.), m.rnd(0, 360))
    for _ in range(9):
        wear.stain(m, m.pick(("blot", "soot", "mud")), m.rnd(-half + 2, half - 2), m.rnd(-deep + 2, deep - 2), m.rnd(1.5, 3.6), m.rnd(1., 2.2), m.rnd(.3, .6), TOP + .003, flat=True)


def mend(m, a, b, wide, tint):
    """A trench or a hole that was filled with another year's asphalt, its rim sealed with tar."""
    a, b = np.array(a), np.array(b)
    way = (b - a) / np.hypot(*(b - a))
    side = np.array([-way[1], way[0]])
    for grow, z, shade in ((.05, .0018, "#3c3b3a"), (0., .0036, tint)):
        p = [a - way * grow - side * (wide / 2 + grow), b + way * grow - side * (wide / 2 + grow), b + way * grow + side * (wide / 2 + grow), a - way * grow + side * (wide / 2 + grow)]
        m.quads(GROUND, [[(*q, TOP + z) for q in p]], tint=shade)


def crack(m, x, y, long, turn):
    """A crack that wanders, wide in its middle and closed at both ends, with grass in it if it has been there long enough."""
    n = max(5, round(long / .45))
    way, line = np.radians(turn), [(x, y)]
    for _ in range(n):
        way += m.rnd(-.5, .5)
        line.append((line[-1][0] + .45 * np.cos(way), line[-1][1] + .45 * np.sin(way)))
    line = np.array(line)
    step = np.gradient(line, axis=0)
    side = np.c_[-step[:, 1], step[:, 0]] / np.hypot(*step.T)[:, None] * (.004 + .016 * np.sin(np.linspace(0, np.pi, n + 1)))[:, None]
    net = np.stack([np.c_[line - side, np.full(n + 1, TOP + .0055)], np.c_[line + side, np.full(n + 1, TOP + .0055)]])
    m.grid("soil", net, tint="#4a443a")
    for k in range(1, n, 2) if m.chance(.6) else ():
        with m.at(*line[k], TOP):
            gardens.tuft(m, m.pick(("grass", "grass", "dock")), [(0, 0, 0)], m.rnd(.12, .26), 3)
