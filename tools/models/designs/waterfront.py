"""The waterfront of Cayo Hueso: what the promenade, the plaza, the two piers and the party need. Each model has a file of its own, waterfront_*.py; here is what
they share.

coffee   01 a tiled, round-cornered ventanita whose cup steams in neon; 02 a plank hut with swings for stools and a paper cup that has tipped over on its roof
truck    a step van painted as a night sky, with a moon that holds the sandwich
gym      an old ice house with a bowed roof, a glass front, a giant barbell over it
dance    a floor of lit glass under a ring of truss and a ball of mirrors
stage    a stage whose back wall is the sun going down
pagoda   three tin roofs over a round bar, fish hung in the lowest
raft     a thatched bar on drums, its bell, its dollar bills
rose     a compass cut out of stone and brass
cruise   a concrete pier with a glass hall
mile     the long timber pier
"""
import math

import numpy as np

from shop.letters import flat, lay, moved, raised
from shop.outline import arc
from shop.solids import beam, box, lathe, rod, sweep, tube

ENDS = (-1, 1)


def street(m, y, x=0., z=0.):
    """A frame for what faces the front at y: there x runs to the right as one sees it from the street, and outside is -y."""
    return m.along((x, y), (x - 1, y), z)


def rounded_front(half, back, front, r=.45, steps=5):
    """A plan with two round corners in front, counter-clockwise from its right back corner."""
    return [(half, back), *arc(r, 0, 90, steps, half - r, front - r), *arc(r, 90, 180, steps, r - half, front - r), (-half, back)]


def skirt(m, stuff, path, z0, z1, closed=False, out=0., **look):
    """A wall's face along a line that may bend; the building is on its left. It starts and ends in its picture where the line does, so that tiles run on."""
    sweep(m, stuff, [(out, z0), (out, z1)], [(x, y, 0) for x, y in path], closed=closed, smooth=True, ring_closed=False, **look)


def words(m, text, font, fit, x, z, ink, y=-.004, stuff="gloss", fine=.03, turn=0., arch=0.):
    """Painted words, as large as fits, their middle at x, z on a wall at y."""
    flat(m, stuff, [(ink, moved(lay(text, font, fit=fit, fine=fine, arch=arch), x, z, turn))], y)


def solid_words(m, text, font, fit, x, z, tint, edge, deep=.05, y=0., back=True, soft=.004, fine=.03, arch=0.):
    """The same cut out of thick board."""
    raised(m, "gloss", moved(lay(text, font, fit=fit, fine=fine, arch=arch), x, z), deep, y, tint=tint, edge=edge, back=back, soft=soft)


def striped(m, x0, x1, top, foot, n=9, tints=("green", "white"), drop=.16, sag=.04, scallop=True):
    """A striped awning from the line top to the line foot, each (y, z), hanging a little between its frame, with a valance cut round under its edge."""
    wide, way = (x1 - x0) / n, 1 if top[0] < foot[0] else -1
    v = np.linspace(0, 1, 5)
    fall = np.stack([foot[0] + (top[0] - foot[0]) * v, foot[1] + (top[1] - foot[1]) * v - sag * np.sin(math.pi * v)], -1)
    t = np.linspace(0, math.pi, 7 if scallop else 2)
    round_ = .55 + .45 * np.sin(t) if scallop else 1 + 0 * t
    for k in range(n):
        a, b, paint = x0 + k * wide, x0 + (k + 1) * wide, tints[k % len(tints)]
        m.both("canvas", [[(b, y, z), (a, y, z)][::way] for y, z in fall], tint=paint, under=paint)
        low = [((a + b) / 2 + wide / 2 * math.cos(u), foot[0] + way * .012, foot[1] - drop * r) for u, r in zip(t, round_)]
        m.both("canvas", [low[::way], [(x, foot[0], foot[1]) for x, _, _ in low][::way]], tint=paint, under=paint)


def stool(m, x, y, z=0., high=.74, tint="red", metal="chrome", pad="plastic", foot=.19, ring=True):
    """A café's round stool on one leg, bolted down, its cushion piped in chrome. 130 triangles."""
    with m.at(x, y, z):
        lathe(m, metal, [(foot, 0), (foot, .012), (.05, .03), (.028, .06), (.028, high - .1), (.06, high - .07)], seg=10, limit=45, tint="silver")
        lathe(m, metal, [(.165, high - .075), (.178, high - .06), (.178, high - .035), (.17, high - .03)], seg=14, limit=60, tint="silver")
        lathe(m, pad, [(.168, high - .034), (.17, high - .012), (.13, high), (0, high + .004)], seg=14, limit=60, tint=tint)
        if ring:
            hoop = np.linspace(0, math.tau, 11)
            tube(m, metal, np.stack([.15 * np.cos(hoop), .15 * np.sin(hoop), 0 * hoop + .25], -1), .009, 4, end="none", tint="silver")
            rod(m, metal, (-.15, 0, .25), (.15, 0, .25), .007, 4, end="none", tint="silver")


def board(m, stuff, lo, hi, bevel=0., **look):
    """An upright plank from corner to corner, its grain running up, which a box of the same size would lay across."""
    (x0, y0, z0), (x1, y1, z1) = lo, hi
    beam(m, stuff, ((x0 + x1) / 2, (y0 + y1) / 2, z0), ((x0 + x1) / 2, (y0 + y1) / 2, z1), x1 - x0, y1 - y0, up=(0, 1, 0), bevel=bevel, cut=9, **look)


def inner_door(m, x, wide, high, tint, trim, apron):
    """The back of a door in the wall's own frame as one sees it from behind the counter: ledges, a brace, a bolt, an apron on its nail."""
    for s in ENDS:
        board(m, "gloss", (x + s * (wide / 2 + .035) - .035, -.03, 0), (x + s * (wide / 2 + .035) + .035, 0, high + .07), .004, tint=trim)
    box(m, "gloss", (x - wide / 2, -.03, high), (x + wide / 2, 0, high + .07), bevel=.004, hide="f", tint=trim)
    for k in range(5):
        board(m, "paint", (x + wide * (k / 5 - .5) + .002, -.018, .01), (x + wide * ((k + 1) / 5 - .5) - .002, 0, high), tint=tint, vary=.07)
    for z in (.25, high - .3):
        box(m, "paint", (x - wide / 2 + .03, -.04, z), (x + wide / 2 - .03, -.018, z + .1), bevel=.003, hide="f", tint=tint)
    box(m, "iron", (x + wide / 2 - .2, -.05, 1.08), (x + wide / 2 - .02, -.018, 1.12), bevel=.003, hide="f", tint="charcoal")
    a = np.linspace(-1, 1, 7)
    m.both("canvas", [[(x + w * u, -.045 - .012 * (k % 2), z) for k, u in enumerate(a)] for w, z in ((.03, 1.66), (.09, 1.6), (.11, 1.4), (.17, 1.34), (.19, .95))], tint=apron, under=apron)
    tube(m, "canvas", [(x - .07, -.05, 1.6), (x, -.03, 1.8), (x + .07, -.05, 1.6)], .008, 4, tint=apron)


def road_case(m, x, y, z, w, d, h, turn=0., tint="charcoal", casters=True):
    """A box that loudspeakers travel in: black boards, edges and corners of aluminium, a catch, wheels."""
    with m.at(x, y, z + (.1 if casters else 0), turn=turn):
        box(m, "gloss", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), bevel=0, tint=tint)
        for a in ENDS:
            for b in ENDS:
                box(m, "steel", (a * w / 2 - .018, b * d / 2 - .018, -.004), (a * w / 2 + .004 * a + .018 * (a < 0), b * d / 2 + .004 * b + .018 * (b < 0), h + .004), bevel=0, hide="tb", tint="silver")
            for lift in (0, h * .72, h):
                box(m, "steel", (-w / 2 - .005, a * d / 2 - .012, lift - .014), (w / 2 + .005, a * d / 2 + .012, lift + .014), bevel=0, tint="silver"), box(m, "steel", (a * w / 2 - .012, -d / 2, lift - .014), (a * w / 2 + .012, d / 2, lift + .014), bevel=0, tint="silver")
            box(m, "chrome", (a * w * .28 - .04, d / 2, h * .72 - .05), (a * w * .28 + .04, d / 2 + .02, h * .72 + .05), bevel=0, hide="k", tint="silver")
            if casters:
                for b in ENDS:
                    with m.at(a * (w / 2 - .1), b * (d / 2 - .1), -.05, lean=90):
                        lathe(m, "rubber", [(0, -.02), (.05, -.02), (.05, .02), (0, .02)], seg=8, limit=45, tint="#55565a")


def napkins(m, x, y, z):
    box(m, "chrome", (x - .06, y - .05, z), (x + .06, y + .05, z + .13), bevel=.006, hide="b", tint="silver")
    for s in ENDS:
        box(m, "smooth", (x - .036, y + s * .0515 - .0015, z + .02), (x + .036, y + s * .0515 + .0015, z + .11), bevel=0, hide="k" if s > 0 else "f", tint="white")


def shaker(m, x, y, z):
    """A glass sugar pourer with its chrome spout."""
    lathe(m, "glass", [(.034, 0), (.037, .01), (.033, .12)], x, y, z, 8, limit=60, tint="#e6ece8", fade=.3)
    lathe(m, "smooth", [(.03, .006), (.03, .085), (0, .088)], x, y, z, 8, limit=60, tint="#f6efe0")
    lathe(m, "chrome", [(.036, .118), (.036, .132), (.02, .155), (.006, .17), (0, .17)], x, y, z, 8, limit=60, tint="silver")


def post_and_arms(m, x, y, z0, z1, wide, tint, arms=(), reach=.35, stuff="gloss"):
    """A squared post with a brace each way that arms names, (dx, dy), up to the beam it carries."""
    beam(m, stuff, (x, y, z0), (x, y, z1), wide, wide, up=(0, 1, 0), bevel=.01, tint=tint)
    for dx, dy in arms:
        beam(m, stuff, (x, y, z1 - reach), (x + dx * reach, y + dy * reach, z1 - .02), wide * .6, wide * .6, bevel=.006, tint=tint)
