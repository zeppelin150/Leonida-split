"""The fence of the Millionaire's House: iron that came by ship, its points gilded, on a low wall of the stone that the house stands on. White posts with
lamps hold the gate, and the two at the corners carry pineapples, for welcome."""
import numpy as np

from parts import fountains, screens
from parts.mouldings import blocks, walk
from shop.mesh import Model
from shop.outline import oblong
from shop.solids import box, lathe, sweep

from .lm_houses2_rich import TRIM
from .lm_houses2_rich_porch import LOOK, level, newel
from .lm_houses2_rich_things import GOLD, ball

GATE, SIDE, END = 8.72, 1.15, 1.6                         # the line it stands on, half the gate, and how far it goes back along the sides
OUT, WALL, TOP = 9.78, .36, 1.14                          # how far out it stands there; the height of its wall and of its upper rail
IRON = "#26323f"


def fence(m):
    for s in (1, -1):
        way = [(s * OUT, END), (s * OUT, GATE), (s * (SIDE + .14), GATE)]
        way = way if s > 0 else way[::-1]                   # counter-clockwise, so that the right hand is outside
        sweep(m, "ashlar", [(.1, -.3), (.1, WALL - .06), (-.1, WALL - .06), (-.1, -.1)], level(way, 0), ring_closed=False, caps="all", cut=2.4, tint="#d8d2c2")
        sweep(m, "stone", [(.09, WALL - .062), (.135, WALL - .06), (.135, WALL - .02), (.11, WALL), (-.11, WALL), (-.135, WALL - .02), (-.135, WALL - .06), (-.09, WALL - .062)],
              level(way, 0), ring_closed=False, caps="all", limit=30, cut=2.4, tint="#e2dccd")
        for z in (WALL + .09, TOP):
            sweep(m, "iron", oblong(.036, .012), level(way, z), cut=5., tint=IRON)
        _pales(m, walk(way), s)
        newel(m, s * SIDE, GATE - .03, 1.32, .26)
        lathe(m, "brass", [(.09, 0), (.09, .02), (.03, .04), (.03, .1), (.07, .13), (.075, .15)], s * SIDE, GATE - .03, 1.63, 12, limit=50, tint=GOLD)
        ball(m, s * SIDE, GATE - .03, 1.93, .17, 90)
        corner_post(m, s * OUT, GATE)
        with m.at(s * (SIDE - .14), GATE - .05, 0, turn=s * 84, mirror=s > 0):
            _leaf(m)


def _pales(m, way, s, gap=.138):
    """Square bars with a gilded spear on each, and every couple of metres a stouter one with a ball."""
    pale, stout = Model("pale", 3), Model("stout", 3)
    blocks(pale, "iron", [(-.0085, -.0085, WALL - .01)], [(.0085, .0085, TOP + .09)], "klrf", IRON)
    lathe(pale, "brass", [(.011, TOP + .09), (.025, TOP + .125), (0, TOP + .22)], seg=4, first=45, limit=20, tint=GOLD)
    blocks(stout, "iron", [(-.018, -.018, WALL - .01)], [(.018, .018, TOP + .12)], "klrft", IRON)
    lathe(stout, "brass", [(.012, TOP + .12), (.034, TOP + .155), (.012, TOP + .19), (0, TOP + .2)], seg=7, limit=70, tint=GOLD)
    corner = GATE - END if s > 0 else OUT - SIDE - .14      # where the post with the pineapple stands
    count = round(way.long / gap)
    for k in range(count):
        v = (k + .5) * way.long / count
        if abs(v - corner) > .2:
            m.place(stout if k % 16 == 8 or k == 0 and s > 0 or k == count - 1 and s < 0 else pale, [(*way.at(v)[:2], 0, way.turn(v))], vary=.04)


def corner_post(m, x, y, high=1.2, w=.29):
    """A white post round the corner of the wall, with a pineapple on it."""
    h = w / 2
    box(m, "gloss", (x - h, y - h, -.2), (x + h, y + h, high), bevel=.008, hide="b", **LOOK)
    for out, a, b in ((.02, -.2, .2), (.02, high - .14, high - .11), (.035, high - .03, high + .02)):
        box(m, "gloss", (x - h - out, y - h - out, a), (x + h + out, y + h + out, b), bevel=.006, hide="b" if a < 0 else "", **LOOK)
    fountains.finial(m, x, y, high + .02, .24, "pine", "gloss", TRIM)


def _leaf(m, w=.96):
    """Half the gate, hung at x = 0: it rises towards the middle, and has two scrolls at its foot. 560 triangles."""
    top = lambda x: 1.14 + .26 * (1 - (1 - x / w) ** 2)
    x = np.linspace(0, w, 8)
    for a, t in ((0, .032), (w, .026)):
        blocks(m, "iron", [(a - t / 2, -t / 2, .07)], [(a + t / 2, t / 2, top(a) + .03)], "klrfbt", IRON)
    for z in (.1, .5):
        blocks(m, "iron", [(0, -.011, z - .016)], [(w, .011, z + .016)], "kftb", IRON)
    sweep(m, "iron", oblong(.03, .024), np.stack([x, 0 * x, top(x)], -1), smooth=True, caps=False, tint=IRON)
    for a in x[1:-1]:
        blocks(m, "iron", [(a - .008, -.008, .51)], [(a + .008, .008, top(a) + .07)], "klrf", IRON)
        lathe(m, "brass", [(.011, 0), (.024, .035), (0, .12)], a, 0, top(a) + .07, 4, first=45, limit=20, tint=GOLD)
    for s in (-1, 1):
        screens.scroll(m, w / 2 + s * .22, .3, .36, "C", flip=s > 0, r=.006, tint=IRON, count=17)
    lathe(m, "iron", [(0, -.012), (.05, -.008), (.05, .008), (0, .012)], w / 2, 0, .3, 9, limit=40, tint=IRON)
    box(m, "brass", (w - .05, -.03, .78), (w + .01, .03, .9), bevel=.004, tint=GOLD)
