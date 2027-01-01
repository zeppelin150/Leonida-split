"""Iron for the Instituto: the long railing of its balcony, the lace round its gates, lamps on chains. Every pattern is drawn once as a kit and set down again and
again, since the smith did the same."""
import numpy as np

from shop.mesh import Model
from shop.solids import box, lathe, rod, sweep, tube

INK = "#1b1c1e"


def coil(x, z, r, first, turns, n=7, tip=.3):
    """Flat points of a scroll that winds in round x, z: from r at the angle first to a third of it. turns below 0 wind the other way."""
    t = np.linspace(0, 1, n)
    a, out = np.radians(first + 360 * turns * t), r * (1 - (1 - tip) * t)
    return np.stack([x + out * np.cos(a), z + out * np.sin(a)], -1)


def line(m, points, r=.008, seg=3, y=0., tint=INK):
    """A bar bent along flat points in front of a wall. 6 triangles a piece."""
    p = np.asarray(points, float)
    tube(m, "iron", np.stack([p[:, 0], np.full(len(p), y), p[:, 1]], -1), r, seg, end="none", tint=tint)


def ring(m, x, z, r, bar=.007, n=6, y=0.):
    """A little hoop. 36 triangles."""
    a = np.linspace(0, 2 * np.pi, n + 1)
    line(m, np.stack([x + r * np.cos(a), z + r * np.sin(a)], -1), bar, y=y)


# the railing --------------------------------------------------------------------------------------------------------

def knob(m, x, z, r=.026):
    """A cast bead on a bar. 8 triangles."""
    p = np.array([(x - r, 0, z), (x + r, 0, z), (x, -r, z), (x, r, z), (x, 0, z - r), (x, 0, z + r)])
    m.put("iron", p, np.array([(0, 2, 5), (2, 1, 5), (1, 3, 5), (3, 0, 5), (2, 0, 4), (1, 2, 4), (3, 1, 4), (0, 3, 4)]), None, None, tint=INK)


def pattern(step, low=.18, high=.8, top=.985):
    """One repeat: a lens whose bows cross at its tips and run on to the rails, beside it a tall slot in a frame, between them bars with a knob at either end that roll up
    over and under the slot, and on top a chain of long diamonds with a ring where they meet, and beads below. 310 triangles."""
    kit, half, mid, tall, over = Model("railing", 7), step / 2, (low + high) / 2, (high - low) / 2, (high + top) / 2
    t, slot, side = np.linspace(-1.5, 1.5, 5), tall - .13, half - .112
    roll = coil(.056 - side, tall - .068, .056, 180, -1.05, 6)
    bar = np.concatenate([roll[::-1], roll * (1, -1)])
    for s in (-1, 1):
        line(kit, np.stack([s * .07 * (1 - t ** 2 * .8), mid + t * tall / 1.5], -1), .0145)
        line(kit, bar * (s, 1) + (half, mid), .0145)
        line(kit, [(.029, over + s * .009), (half, over + s * (top - over - .01)), (step - .029, over + s * .009)], .013)
        for z in (-slot, slot):
            knob(kit, half + s * side, mid + z * .8)
    line(kit, np.array([(-.078, -slot), (.078, -slot), (.078, slot), (-.078, slot), (-.078, -slot)]) + (half, mid), .0155)
    ring(kit, 0, over, .036, .014, n=5)
    for k in range(3):                                                 # a row of beads between the two rails at the foot
        knob(kit, (k + .5) * step / 3, low - .055, .032)
    return kit


def railing(m, path, z=0., step=.5, high=1.02):
    """The railing of the balcony along a path walked with the open air on the right hand, a square post where it turns. 640 triangles a metre."""
    for a, b in zip(path, path[1:]):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b, z):
            for v, h, w in ((high - .02, .045, .07), (.8, .024, .036), (.18, .024, .036), (.07, .03, .045)):
                box(m, "iron", (0, -w / 2, v - h / 2), (long, w / 2, v + h / 2), bevel=.004 if h > .04 else 0, cut=3., hide="lr", tint=INK)
            count = max(1, round(long / step))
            if long > .6:
                kit = pattern(long / count)
                m.place(kit, [(k * long / count, 0, 0) for k in range(count)], vary=.05)
            for x in np.arange(.9, long - .4, 1.5):
                rod(m, "iron", (x, 0, 0), (x, 0, .07), .02, 4, end="none", tint=INK)


def post(m, x, y, z, high=1.16, w=.125):
    """A cast post with a plinth and a cap like a small roof. 90 triangles."""
    with m.at(x, y, z):
        for grow, z0, z1 in ((.02, 0, .12), (0, .12, high - .1), (.012, high - .16, high - .13), (.03, high - .1, high - .06)):
            box(m, "iron", (-w / 2 - grow, -w / 2 - grow, z0), (w / 2 + grow, w / 2 + grow, z1), bevel=.004, hide="" if z0 else "b", tint=INK)
        lathe(m, "iron", [(w * .72, high - .06), (w * .3, high - .005), (0, high)], seg=4, first=45, limit=20, tint=INK)


# gates -----------------------------------------------------------------------------------------------------------------

def lace(m, a, b, wide=.15, y=0.):
    """A border of S scrolls between two flat bars from a to b, both flat points; the border lies left of the way. 75 triangles a scroll."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = float(np.linalg.norm(b - a))
    way = (b - a) / long
    side = np.array([-way[1], way[0]])
    spot = lambda u, v: a + way * u + side * v
    for v in (0, wide):
        line(m, [spot(0, v), spot(long, v)], .011, 4, y)
    count = max(1, round(long / .265))
    step = long / count
    for k in range(count):
        s = 1 if k % 2 else -1
        q = np.concatenate([coil(-.055, .0, .05, 0, -.8, 5)[::-1], coil(.055, 0, .05, 180, -.8, 5)]) * (1, s)
        mid = (k + .5) * step
        line(m, [spot(mid + u, wide / 2 + v) for u, v in q], .007, y=y)


def lantern(m, x, y, top, z, arms=4, r=.24):
    """A black lamp on a chain: a turned stem, arms that swing out and up, a bulb in a glass tulip on each. 560 triangles with four arms."""
    rod(m, "iron", (x, y, z + .34), (x, y, top), .007, 4, end="none", tint=INK)
    lathe(m, "iron", [(0, -.2), (.03, -.15), (.014, -.1), (.05, -.03), (.055, .03), (.02, .09), (.016, .26), (.04, .3), (0, .36)], x, y, z, 8, tint=INK)
    lathe(m, "iron", [(0, top - .05), (.07, top - .03), (.07, top)], x, y, 0, 8, tint=INK)
    for k in range(arms):
        a = np.pi * 2 * k / arms + .5
        way = np.array([np.cos(a), np.sin(a), 0])
        t = np.linspace(0, 1, 7)
        arm = np.array([x, y, z]) + way * (r * t)[:, None] + np.stack([t * 0, t * 0, -.14 * np.sin(t * np.pi * .9) + .03 * t], -1)
        tube(m, "iron", arm, .008, 4, end="none", tint=INK)
        p = arm[-1]
        lathe(m, "iron", [(0, -.003), (.012, 0), (.03, .02), (.018, .021)], p[0], p[1], p[2], 6, tint=INK)
        lathe(m, "lamp", [(.02, .02), (.045, .05), (.05, .09), (.032, .14), (0, .15)], p[0], p[1], p[2], 7, tint="#ffe6b0")


def band(m, points, wide=.06, thick=.006, tint=INK):
    """A flat hoop along points in space."""
    sweep(m, "iron", [(0, -wide / 2), (thick, -wide / 2), (thick, wide / 2), (0, wide / 2)], points, closed=True, tint=tint)
