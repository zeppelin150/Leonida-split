"""The party at Hacienda Tapia: orange trees round the fountain, lamps strung over the court, tables, and a bar against the back wall.

Nothing here may stand where a guest does; their places are in tools/terrain (manor_places.py), and the lists below keep clear of them.
"""
import numpy as np

from parts import cloth, fittings, props
from shop.mesh import unit
from shop.solids import box, lathe

from .hacienda_green import orange_tree
from .hacienda_plan import BACK, BLUE, COURT, DEEP, GOLD, SIDE

TREES = ((-8.2, 2.2), (8.2, 2.2), (-8.2, -6.2), (8.2, -6.2))
TABLES = ((-8.9, -2., 20), (8.9, -2., 65))
HOOKS = (5.6, 2.8, -.4, -3.6, -6.8)                      # where the strings of lamps are tied, from side to side
BAR = (5.0, BACK + DEEP + .5)


def party(m):
    for x, y in TREES:
        orange_tree(m, x, y)
    for x, y, turn in TABLES:
        props.seats(m, x, y, COURT, turn, "cafe", 3, 0.)
        glasses(m, [(x + .08, y - .06), (x - .1, y + .07)], COURT + props.top("table_cafe", .1, .1))
    strings(m)
    with m.at(*BAR, COURT):
        bar(m)


def strings(m):
    """Bulbs on cables from wall to wall, high enough to dance under."""
    edge, z = SIDE - .05, 6.84
    points = [(edge * (-1) ** (k + 1), y, z) for k, y in enumerate(HOOKS)]
    fittings.string_lights(m, points, .045, .62, r=.036, plain=True)
    for x, y, _ in points:
        with m.along((x, -np.sign(x)), (x, np.sign(x))):
            fittings.hook(m, 1 + y * np.sign(x), 0, z, "eye")


def bar(m, w=1.75, d=.62, h=.96):
    """A table under a white cloth, with what the guests drink."""
    box(m, "varnish", (-w / 2, -d / 2, h - .05), (w / 2, d / 2, h), bevel=0, hide="k", tint="#4a3324")
    skirt(m, w, d, h)
    box(m, "gloss", (-w * .36, -d / 2 - .012, h + .002), (w * .36, d / 2 + .012, h + .014), bevel=.003, hide="b", tint=BLUE)
    top = h + .016
    cooler(m, -.5, .03, top), cooler(m, .52, .06, top)
    glasses(m, [(-.2 + .085 * i + .02 * (j % 2), -.17 + .085 * j) for i in range(6) for j in range(3)], top)
    for k, x in enumerate((-.78, -.7, .76, .82)):
        wine(m, x, .12 - .09 * (k % 2), top)
    lathe(m, "gloss", [(0, 0), (.06, 0), (.07, .012), (.15, .07), (.165, .09), (.155, .09), (.06, .03), (0, .026)], .02, .2, top, 16, tint=GOLD)
    for k in range(11):
        a, r = 2.4 * k, .026 * np.sqrt(k)
        lathe(m, "smooth", [(0, -.026), (.022, -.016), (.027, 0), (.022, .016), (0, .027)], .02 + r * np.cos(a), .2 + r * np.sin(a), top + .09 - .09 * r, 6, limit=90, tint=m.pick(("#9bb13a", "#87a232", "#d8c23c")))


def skirt(m, w, d, h, r=.03, folds=22):
    """A white cloth over a table and down to the floor on all sides, falling in folds."""
    a = np.radians(np.arange(-90, 270, 30))
    corner = np.sign(np.cos(a + .1)) * (w / 2 - r), np.sign(np.sin(a + .1)) * (d / 2 - r)
    ring = np.stack([corner[0] + r * np.cos(a), corner[1] + r * np.sin(a)], -1)
    ring = np.concatenate([ring, ring[:1]])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
    s = np.linspace(0, far[-1], folds * 5 + 1)
    line = np.stack([np.interp(s, far, ring[:, k]) for k in (0, 1)], -1)
    along = np.roll(line[:-1], -1, 0) - np.roll(line[:-1], 1, 0)
    out = unit(np.stack([along[:, 1], -along[:, 0]], -1))
    out = np.concatenate([out, out[:1]])
    turn = s / far[-1] * 2 * np.pi
    wave = .5 + .5 * np.cos(folds * turn) + .3 * np.cos(3 * turn + 1)
    drop = np.array([0, .03, .15, .42, .72, 1.])[:, None]
    flat = line[None] + out[None] * (.004 + drop ** .6 * (.01 + .05 * wave[None]))[..., None]
    cloth.sheet(m, np.concatenate([flat, np.repeat((h + .006 - drop * (h - .01))[..., None], len(s), 1)], -1), "plain", "white")
    y, x = np.meshgrid(np.linspace(d / 2, -d / 2, 4), np.linspace(-w / 2, w / 2, 7), indexing="ij")
    cloth.sheet(m, np.stack([x, y, np.full(x.shape, h + .006)], -1), "plain", "white")


def cooler(m, x, y, z):
    """A silver bucket of ice with two bottles leaning in it."""
    lathe(m, "chrome", [(0, .006), (.075, .006), (.08, 0), (.088, .01), (.112, .2), (.122, .206), (.122, .216), (.106, .216), (.1, .17), (0, .17)], x, y, z, 18, limit=40, tint="#d9dadd")
    for side in (-1, 1):
        with m.at(x + side * .035, y, z + .05, lean=side * 14, tip=m.rnd(-8, 8)):
            wine(m, 0, 0, 0, "#16301d", .36)
    for k in range(16):
        a, r = 2.4 * k, .024 * np.sqrt(k + .5)
        with m.at(x + r * np.cos(a), y + r * np.sin(a), z + .185 + m.rnd(0, .02), turn=m.rnd(0, 90), tip=m.rnd(0, 60)):
            box(m, "glass", (-.014, -.014, -.014), (.014, .014, .014), bevel=0, tint="clean", fade=.6)


def wine(m, x, y, z, tint=None, high=.31):
    """A bottle with a gilded neck and a pale label."""
    r = high * .125
    lathe(m, "bottleglass", [(0, 0), (r * .95, 0), (r, .01), (r, high * .55), (r * .8, high * .68), (r * .36, high * .8), (r * .34, high * .84)], x, y, z, 10, limit=50, tint=tint or m.pick(("#1c3a1e", "#3a1f0c", "#c9b27c")))
    lathe(m, "smooth", [(r * 1.03, high * .16), (r * 1.03, high * .46)], x, y, z, 10, tint="#e9dfc6")
    lathe(m, "gloss", [(r * .38, high * .8), (r * .36, high * .97), (r * .44, high * .975), (r * .42, high), (0, high)], x, y, z, 8, limit=50, tint=GOLD)


def glasses(m, spots, z):
    """Stemmed glasses, some of them with wine in."""
    for x, y in spots:
        lathe(m, "glass", [(.034, 0), (.03, .004), (.005, .012), (.004, .085), (.02, .1), (.033, .135), (.03, .195)], x, y, z, 8, limit=50, tint="clean", fade=.34)
        if m.chance(.6):
            lathe(m, "smooth", [(.017, .1), (.03, .132), (.0305, .145), (0, .146)], x, y, z, 7, limit=50, tint=m.pick(("#d9b85c", "#e3cb84", "#7c1a2a")))
