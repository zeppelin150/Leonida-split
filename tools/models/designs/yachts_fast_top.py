"""The upper deck of No Refunds: helm, sofas, a bar, sun pads, and the black top that stands over them on swept legs."""
import numpy as np

from parts import barroom, beach, marine, marine_more
from shop.outline import rounded
from shop.solids import box, lathe

from . import yachts_form as form
from . import yachts_things as things

FLY, ROOF = 4.55, 6.5
BLACK, PAD, WHITE = "#25282b", "#b9532a", form.WHITE


def outline():
    """Her upper deck: round in front, cut out to starboard aft where the stair comes up."""
    q = form.nose(2.62, 2.35, -9.7, 3.7, 3.4)
    k = len(q) // 2
    stair = [(1.42, -7.5), (2.62, -7.5)]
    return np.concatenate([stair, q[1:k], q[k:], [(1.42, -9.7)]])


def upper(m):
    form.deck(m, outline(), FLY, .17, teak=.16)
    walls(m), helm(m), lounge(m), roof(m), aft(m)
    form.wing(m, 2.36, [(-6.9, 2.5), (-5.9, 2.5), (-5.6, 4.4), (-8.6, 4.4), (-7.9, 4.1), (-7.1, 3.3)], .1, WHITE)      # what carries the overhang


def walls(m):
    """The side of the upper deck, low aft and high in front, a dark screen on its front, a chrome rail where it ends."""
    q = form.nose(2.5, 2.2, -7.4, 3.2, 3.1, 7, 10)
    y = q[:, 1]
    tops = FLY + .3 + .45 * np.clip((y + 7.4) / 8, 0, 1) ** 1.2
    head = form.parapet(m, q, FLY, tops, .09, .07, WHITE, cap=WHITE)
    k = np.nonzero(y > -.6)[0]
    form.screen(m, head[k], .42, .5)
    low = np.nonzero(y < -1.5)[0]
    for part in (low[low < len(q) // 2], low[low > len(q) // 2]):
        marine.railing(m, head[part], .42, 0, 1.4, .014)
    marine.railing(m, [(1.36, -7.45, FLY), (1.36, -9.6, FLY), (-2.45, -9.6, FLY), (-2.5, -7.4, FLY)], .92, 2, 1.1, .015)
    for s, kind in ((1, "green"), (-1, "red")):
        form.light(m, s * 2.2, 2.3, FLY + .02, kind)


def helm(m):
    """Two seats at a wide stand with a dark panel."""
    with m.at(.55, 1.15, FLY):
        box(m, "gelcoat", (-.95, 0, 0), (.95, .75, .82), .08, hide="b", tint=WHITE)
        marine.helm(m, .3, .06, 0, .9, BLACK, 2, stand=False)
        with m.at(0, .05, .82, tip=24):
            box(m, "gelcoat", (-.85, 0, -.02), (.85, .6, .05), .02, tint=BLACK)
            for x in (-.42, .05, .5):
                m.quads("led", [[(x - .19, .12, .054), (x + .19, .12, .054), (x + .19, .42, .054), (x - .19, .42, .054)]], tint="#1d5f78")
    for x in (.3, 1.05):
        things.captain(m, x, .45, FLY, PAD)


def lounge(m):
    """A corner sofa to port, its table, and the bar behind the helm with two stools."""
    form.settee(m, (-1.6, -3.4), (-1.6, 1.0), FLY, .62, PAD, back=.34, pillows=((.5, BLACK), (3.3, "white")))
    form.settee(m, (-1.5, 1.05), (-.35, 1.05), FLY, .6, PAD, back=.34)
    with m.at(-.85, -1.1, FLY):
        marine.pod(m, "gelcoat", [(0, .2, .3, 0, 4), (.04, .08, .12, 0, 3), (.5, .08, .12, 0, 3)], 10, tint=WHITE)
        marine.slab(m, "gloss", rounded(.7, 1.5, .1, 3), .55, .04, .01, tint=form.WOOD)
        barroom.drinks(m, [(.1, .5), (-.15, .2), (.12, -.3), (-.2, -.55)], .55), things.cans(m, [(.2, .1), (.05, -.1), (-.1, -.15), (.16, -.6)], .55)
    box(m, "gelcoat", (.75, -2.6, FLY), (2.0, -1.95, FLY + .98), .05, hide="b", tint=WHITE)
    marine.slab(m, "travertine", rounded(1.45, .85, .08, 2, 1.36, -2.3), FLY + 1.02, .045, .012, tint="#8f8a84")
    barroom.taps(m, 1.1, -2.2, FLY + 1.02, 180, ("#b9532a", "white"))
    barroom.slush(m, 1.72, -2.2, FLY + 1.02, 180)


def roof(m):
    """A thin black blade over helm and sofas: two broad legs swept forward, two struts in front; above it the mast with domes, radar and whips."""
    marine.slab(m, "gelcoat", form.nose(2.06, 1.9, -5.2, 2.0, 2.2), ROOF + .15, .17, .07, .05, under=True, tint=BLACK)
    marine.slab(m, "smoked", rounded(1.5, 1.6, .25, 4, 0, -.2), ROOF + .203, .015, .004, under=False, tint=form.GLASS)          # a hair above the crown of the roof
    form.wing(m, 2.1, [(-7.3, FLY + .02), (-5.7, FLY + .02), (-3.1, ROOF + .09), (-4.95, ROOF + .09)], .14, BLACK)
    for s in (-1, 1):
        form.strut(m, (s * 1.95, 1.6, FLY + .7), (s * 1.72, .6, ROOF + .02), .05, .12, BLACK)
        m.quads("led", [[(s * 1.2 - .03, -4.6, ROOF - .024), (s * 1.2 - .03, 1., ROOF - .024), (s * 1.2 + .03, 1., ROOF - .024), (s * 1.2 + .03, -4.6, ROOF - .024)]], tint="#ffd9a0")
    with m.at(0, -3.2, ROOF + .15):
        form.wing(m, .0, [(-1.3, 0), (.5, 0), (-.5, 1.1), (-1.25, 1.1)], .1, BLACK, both=False)
        marine.slab(m, "gelcoat", rounded(2.6, .5, .12, 2, 0, -.9), 1.14, .07, .02, tint=BLACK)
        marine.mast(m, 0, -.9, 1.1, 1.1, .03, .5, tint="white")
        for s in (-1, 1):
            marine.dome(m, s * .95, -.9, 1.13, .28)
        marine.radar(m, 0, -.35, .62, 1.25, 24)
    for s, high in ((-1, 2.3), (1, 2.1)):
        marine.whip(m, s * 1.55, -4.7, ROOF + .1, high, 9)
    form.soffit(m, -1.05, -4.5, 1.05, .9, ROOF - .022, [(-.7, -2.2, 1), (.7, -2.2, 0), (0, .4, 0)], 5)
    _searchlight(m, -.9, 1.3, ROOF + .19)


def _searchlight(m, x, y, z):
    """A searchlight and a pair of horns on the black top."""
    with m.at(x, y, z):
        lathe(m, "chrome", [(.07, 0), (.07, .02), (.03, .04), (.03, .12)], seg=8, tint="silver")
        with m.at(0, -.1, .2, tip=-90):
            lathe(m, "chrome", [(0, 0), (.08, .02), (.1, .2), (.085, .2), (0, .17)], seg=10, tint="silver")
    for d in (.35, .5):
        with m.at(x + d, y - .1, z + .05, tip=-90):
            lathe(m, "chrome", [(0, 0), (.02, .0), (.022, .3), (.06, .42), (.02, .3), (0, .29)], seg=8, tint="silver")


def aft(m):
    """Sun pads behind the sofas, and what was blown up and never went home."""
    box(m, "gelcoat", (-1.84, -9.3, FLY), (.2, -6.0, FLY + .3), .05, hide="b", tint=WHITE)
    for x0, x1 in ((-1.8, -.84), (-.8, .16)):
        box(m, "canvas", (x0, -9.26, FLY + .3), (x1, -6.9, FLY + .42), .045, hide="b", tint=PAD, vary=.03)
        with m.at((x0 + x1) / 2, -6.88, FLY + .36, tip=32):
            box(m, "canvas", (x0 / 2 - x1 / 2, 0, -.06), (x1 / 2 - x0 / 2, .85, .06), .045, tint=PAD, vary=.03)
    things.towel(m, -1.3, -8.2, FLY + .425, 4, "#e9c94e", "white")
    beach.swim_ring(m, .75, -8.7, FLY + .01, 20, .5, .16), beach.beach_ball(m, .9, -8.75, FLY + .14, .24)
    beach.lilo(m, .75, -7.1, FLY + .02, 8, tints=("pink", "white"))
    barroom.speaker(m, -2.05, -5.55, FLY, 100, .45, .8)
    marine_more.raft(m, 1.95, -5.9, FLY + .02, .26, .95, turn=90)
