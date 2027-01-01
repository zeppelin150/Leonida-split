"""The grand doors of Hacienda Tapia: cobalt leaves with gilded carving. They swing, so a leaf is a model of its own."""
import numpy as np

from shop.order import model
from shop.outline import oblong
from shop.solids import box, lathe, rod, sweep, tube

WIDE, TALL, HALF = 1.77, 3.8, .05                                    # kit_tapia.py door_leaf: hinge at the origin, shut along +x
STILE, FOOT = .17, .02
OPENINGS = ((.27, 1.13), (1.37, 2.53), (2.77, 3.6))                  # the three panels, from the bottom
COBALT, DEEP, GILT = "#1b4893", "#153a78", "#d9ae58"
BEAD = [(-.014, 0), (.05, 0), (.05, .01), (.04, .022), (.026, .03), (.012, .024), (.004, .012), (-.014, .009)]


@model("cayo_hacienda_door_01", dirt=.6, ground=None)
def leaf(m, n):
    """Both faces are alike, because both are seen: the doors stand open half the time."""
    frame(m)
    for turned in (False, True):
        with m.at(WIDE if turned else 0, 0, 0, turn=180 if turned else 0):
            face(m)
            pull(m, WIDE - .1 if not turned else .1)
    for z in (.42, 1.95, 3.45):
        hinge(m, z)


def frame(m):
    look = dict(tint=COBALT, vary=.02, bevel=.006, cut=.2)               # cut fine, or the shade beside the mouldings spreads over the whole rail
    for x0, x1 in ((0, STILE), (WIDE - STILE, WIDE)):
        box(m, "gloss", (x0, -HALF, FOOT), (x1, HALF, TALL), **look)
    stops = [FOOT, *(v for o in OPENINGS for v in o), TALL]
    for z0, z1 in zip(stops[::2], stops[1::2]):
        box(m, "gloss", (STILE, -HALF + .002, z0), (WIDE - STILE, HALF - .002, z1), hide="lr", **look)


def face(m):
    """One side: three sunk panels in gilded frames, a kick plate and rows of studs."""
    x0, x1 = STILE, WIDE - STILE
    mid = (x0 + x1) / 2
    for (z0, z1), fill in zip(OPENINGS, (lozenge, medal, shell)):
        m.quads("gloss", [[(x0, -.012, z0), (x1, -.012, z0), (x1, -.012, z1), (x0, -.012, z1)]], tint=DEEP)
        gilt(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], -HALF + .002)
        with m.at(mid, -.012, (z0 + z1) / 2):
            fill(m, x1 - x0 - .15, z1 - z0 - .15)
    for z in (.145, 1.25, 2.65, 3.7):
        for k in range(9):
            stud(m, x0 + .06 + (x1 - x0 - .12) * k / 8, z)
    for x in (STILE / 2, WIDE - STILE / 2):
        for z in np.linspace(.3, 3.5, 13):
            if not (x > 1 and .8 < z < 1.75):
                stud(m, x, z, .014)


def gilt(m, corners, y, size=1.):
    """A gilded moulding round an opening, seen from -y. corners go counter-clockwise, as (x, z)."""
    sweep(m, "brass", np.array(BEAD) * size, [(x, y, z) for x, z in corners], up=(0, -1, 0), closed=True, cut=3, tint=GILT, vary=.02)


def field(m, w, h, out=.02, lip=.05):
    """The raised middle of a panel."""
    a, b = oblong(w, h), oblong(w - lip * 2, h - lip * 2)
    low, top = (np.stack([p[:, 0], np.full(4, -y), p[:, 1]], -1) for p, y in ((a, .001), (b, out)))
    m.quads("gloss", [[low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]] for k in range(4)] + [top], tint=COBALT, vary=.02)
    return out


def lozenge(m, w, h):
    """A diamond-cut point in a gilded diamond, with a leaf in each corner."""
    out, a, b = field(m, w, h), w * .36, h * .36
    gilt(m, [(0, -b), (a, 0), (0, b), (-a, 0)], -out, .7)
    tip = (0, -out - .045, 0)
    ring = [(0, -out, -b + .02), (a - .025, -out, 0), (0, -out, b - .02), (-a + .025, -out, 0)]
    for k in range(4):
        m.put("gloss", [ring[k], ring[(k + 1) % 4], tip], [(0, 1, 2)], tint=COBALT, vary=.03)
    with m.at(0, -out - .03):
        flower(m, .075, 8, .03, False)
    corners(m, w, h, out, .12)


def medal(m, w, h):
    """An oval frame with a carved rose in it."""
    out, a, b = field(m, w, h), w * .36, h * .36
    s = np.linspace(0, 2 * np.pi, 29)[:-1]
    sweep(m, "brass", np.array(BEAD) * .8, [(a * np.cos(k), -out, b * np.sin(k)) for k in s], up=(0, -1, 0), closed=True, smooth=True, cut=3, tint=GILT)
    with m.at(0, -out):
        flower(m, min(a, b) * .8, 12, .05)
        for sign in (1, -1):
            with m.at(0, 0, sign * (b - .09), lean=0 if sign > 0 else 180):
                spray(m, .13)
    corners(m, w, h, out, .17)


def shell(m, w, h):
    """A scallop over a small garland."""
    out = field(m, w, h)
    with m.at(0, -out, -h * .2):
        fan(m, min(w * .36, h * .58), 9, .045)
        with m.at(0, -.012, -.0):
            flower(m, .075, 8, .035, False)
        for s in (1, -1):
            with m.at(s * .09, 0, -.03, lean=s * 100):
                spray(m, .3)
    corners(m, w, h, out, .12)


def corners(m, w, h, out, size):
    """A spray of leaves growing into each corner of a panel."""
    for sx in (1, -1):
        for sz in (1, -1):
            with m.at(sx * (w / 2 - .07 - size * .6), -out, sz * (h / 2 - .07 - size * .6), lean=sx * (45 if sz > 0 else 135)):
                spray(m, size)
                with m.at(0, -.004):
                    flower(m, size * .2, 5, .02, False)


def polar(m, radius, high, seg, rings, first=0., sweep_=2 * np.pi):
    """Low carving about a middle: radius(a) is its edge, high(r, a) how far it stands out, r from 0 to 1."""
    a = np.linspace(first, first + sweep_, seg + 1)
    r = np.linspace(0, 1, rings + 1)[:, None]
    far = radius(a)[None] * r
    p = np.stack([far * np.cos(a), -high(r, a[None]), far * np.sin(a)], -1)
    m.grid("brass", p[::-1], None, tint=GILT)


def flower(m, r, petals, high, fine=True):
    """A carved rose: two rings of cupped petals, one over the other, round a boss."""
    rings = ((petals, .98, .0, .62), (max(5, petals * 2 // 3), .6, .5, 1.)) if fine else ((petals, .98, 0., .9),)
    for count, long, low, top in rings:
        for k in range(count):
            with m.at(lean=360 / count * (k + low)):
                petal(m, r * long, 4.4 * r * long / count, high * low * .55, high * top, 6 if fine else 4)
    with m.at(0, -high * .35, 0, tip=90):
        lathe(m, "brass", [(r * .2, 0), (r * .17, high * .6), (r * .09, high * .95), (0, high)], seg=8, limit=80, tint=GILT)


def petal(m, long, wide, low, high, cuts):
    """One petal lying along z from the middle of a rose: narrow foot, round end, its edges lower than its middle."""
    t, s = np.linspace(.08, 1, cuts)[:, None], np.linspace(-1, 1, 5)[None]
    w = wide / 2 * np.sqrt(np.clip(1 - ((t - .62) / .395) ** 2, .02, 1)) * (.55 + .45 * t)
    lift = low + (high - low) * (np.sin(np.clip(t * .93, 0, 1) * np.pi) ** .6 * (1 - .62 * s ** 2) - .12 * np.exp(-(s / .2) ** 2) * (t < .9))
    edge = np.where((np.abs(s) > .99) | (t > .99), 0., 1.)
    p = np.stack([w * s, -(lift * edge + .0004), np.broadcast_to(t * long, (cuts, 5))], -1)
    m.grid("brass", p, None, tint=GILT)


def fan(m, r, ribs, high):
    """A scallop shell, its hinge at the bottom."""
    wave = lambda a: np.abs(np.sin(ribs / 2 * (a - np.radians(-15)) * np.pi / np.radians(210) * 2))
    polar(m, lambda a: r * (.9 + .1 * wave(a)), lambda q, a: high * (.25 + .75 * wave(a)) * np.sin(np.clip(q, 0, 1) ** .7 * np.pi * .94), ribs * 4, 5, np.radians(-15), np.radians(210))


def leaf_of(m, long, wide, high=.022, x=0.):
    """One carved leaf lying along z from its foot at the origin, with a rib down the middle."""
    t, s = np.linspace(0, 1, 6)[:, None], np.array([[-1, -.45, 0, .45, 1]])
    w = wide / 2 * np.sin(np.clip(t, .02, .985) ** .7 * np.pi) * (1 + .13 * np.cos(t * 5 * np.pi))                       # lobed like acanthus
    lift = high * (1 - np.abs(s) ** 2.4) * (1 - .6 * np.exp(-(s / .2) ** 2)) * np.sin(np.clip(t, .05, .97) * np.pi) ** .5
    p = np.stack([x + w * s, -lift - .0005, np.broadcast_to(t * long, (6, 5))], -1)
    m.grid("brass", p, None, tint=GILT)


def spray(m, long):
    """Three leaves from one stem."""
    for turn, size in ((0, 1.), (38, .72), (-38, .72)):
        with m.at(lean=turn):
            leaf_of(m, long * size, long * size * .42)


def stud(m, x, z, r=.019):
    with m.at(x, -HALF + .001, z, tip=90):
        lathe(m, "brass", [(r, 0), (r * .75, r * .6), (0, r * .85)], seg=5, limit=80, tint=GILT)


def pull(m, x):
    """A long twisted handle between two roses."""
    for z in (1.0, 1.5):
        with m.at(x, -HALF, z):
            flower(m, .045, 6, .014, False)
        rod(m, "brass", (x, -HALF, z), (x, -.13, z), .011, 8, tint=GILT)
    s = np.linspace(0, 1, 25)
    for k in range(2):
        a = s * 6 * np.pi + k * np.pi
        tube(m, "brass", np.stack([x + .008 * np.cos(a), -.13 + .008 * np.sin(a), .95 + .6 * s], -1), .0105, 6, tint=GILT)
    for z in (.95, 1.55):
        with m.at(x, -.13, z):
            lathe(m, "brass", [(0, -.02), (.016, -.012), (.02, 0), (.016, .012), (0, .02)], seg=8, limit=80, tint=GILT)


def hinge(m, z):
    rod(m, "iron", (-.004, 0, z - .11), (-.004, 0, z + .11), .018, 8, tint="#2b2a29")
    for y in (-HALF - .004, HALF + .004):
        m.quads("iron", [q if y < 0 else q[::-1] for q in [[(0, y, z - .03), (.34, y, z - .014), (.34, y, z + .014), (0, y, z + .03)]]], tint="#2b2a29")
