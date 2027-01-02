"""The upper deck of No Refunds: a low raked coaming that goes on from her windscreen, helm, sofas, a bar, sun pads, and the black top that stands over them on swept legs."""
import numpy as np

from parts import barroom, beach, marine, marine_more
from shop.outline import rounded
from shop.solids import box, lathe

from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_things as things
from .yachts_fast_plan import BLACK, FLY, LOFT, PAD, RIM, ROOF, STAIR, WHITE

END, EDGE, CUT = -10.8, 2.5, 1.5                 # the after end of the deck, half its width there, and where it is cut out for the stair
TOPS = [(-8.5, 4.42), (-6.5, 4.5), (-3., 4.6), (0., 4.66), (9., 4.66)]          # the head of the coaming, from aft to bow


def upper(m):
    deck(m), coaming(m), rails(m)
    with m.at(0, -1.4, 0):
        helm(m), lounge(m)
    roof(m), aft(m)


def deck(m):
    """Her upper deck: pointed like the house in front, cut out to starboard aft where the stair comes up."""
    way = lambda z, gap: np.concatenate([[(CUT, END + gap), (CUT, -8.5)], q := form.grow(RIM.rim(z), -gap) if gap else RIM.rim(z), [(-EDGE, END + gap)]])
    low, top = way(LOFT, .004), way(FLY, .02)
    inside.level(m, "gelcoat", low, LOFT, down=True, tint=WHITE)
    inside.level(m, "gelcoat", top, FLY, tint=WHITE)
    form.planks(m, form.grow(top, -.1), FLY + .004)
    edge = [(-EDGE, -8.5), (-EDGE, END), (CUT, END), (CUT, -8.5), (RIM.half(-8.5, FLY), -8.5)]
    for a, b in zip(edge, edge[1:]):
        with m.along(a, b, LOFT):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            box(m, "gelcoat", (-.01, -.012, -.004), (long + .01, .03, FLY - LOFT + .008), .01, hide="f", tint=WHITE)


def coaming(m):
    """A low wall with a dark screen on its front, both in one line with the windscreen under them."""
    wall = inside.House(RIM, thick=.1)
    wall.skin(m, WHITE, top=TOPS, deep=-.012), wall.lining(m, WHITE, low=[(-8.5, FLY), (9., FLY)], top=TOPS)
    wall.edge(m, TOPS, WHITE, a=-.012), lip(m, wall)
    painted(m, wall)
    for s in (-1, 1):                                            # its after ends
        q = [(s * (RIM.half(-8.5, z) + off), -8.495, z) for z, off in ((LOFT, .012), (4.42, .012), (4.42, -.1), (LOFT, -.1))]
        m.quads("gelcoat", [q[::s]], tint=WHITE)
    y = np.linspace(-2.6, 3.2, 12)
    foot = np.interp(y, *np.transpose(TOPS))
    head = foot + .27 * np.clip((y + 2.6) / 2.4, 0, 1) ** .8
    s = np.concatenate([-wall.side(y, foot), wall.side(y, foot)[::-1]])
    high = np.stack([np.r_[v, v[::-1]] for v in (foot, head)])
    p, n = zip(*(wall.spot(s, z, .05) for z in high))
    m.grid("smoked", np.stack(p)[:, ::-1], tint=form.GLASS), m.grid("smoked", np.stack([a - b * .008 for a, b in zip(p, n)]), tint=form.GLASS)
    marine.pipe(m, p[1][1:-1], .01)
    for side, kind in ((1, "green"), (-1, "red")):
        form.light(m, side * 2.2, 1.0, 4.68, kind)


def lip(m, wall):
    """A level strip under the foot of the coaming that closes it against the soffit, all round her."""
    far = wall.side([-8.5], LOFT)[0]
    p, n = wall.spot(np.linspace(-far, far, 70), LOFT, -.013)
    low, in_ = p * (1, 1, 0) + (0, 0, LOFT - .001), n * (1, 1, 0) / np.linalg.norm(n[:, :2], axis=1, keepdims=True) * .06
    m.grid("gelcoat", np.stack([p, low, low - in_]), tint=WHITE)


def painted(m, wall):
    """Two lines of paint along the coaming that make her look lower than she is."""
    s = np.linspace(wall.side([1.6], 4.15)[0], wall.side([-8.4], 4.15)[0], 34)
    for z0, z1, paint in ((4.1, 4.16, BLACK), (4.19, 4.205, PAD)):
        a, b = (wall.spot(s, np.full(34, z), -.021) for z in (z0, z1))
        for port in (False, True):
            with m.at(mirror=port):
                m.grid("gelcoat", np.stack([a[0], b[0]])[:, ::-1], n=np.stack([a[1], b[1]])[:, ::-1], tint=paint)


def rails(m):
    """A chrome rail on the coaming where it is low, and round the after deck; the stair's head stays open."""
    wall = inside.House(RIM)
    y = np.linspace(-8.4, -2.8, 9)
    z = np.interp(y, *np.transpose(TOPS))
    p = wall.spot(wall.side(y, z), z, .045)[0]
    for s in (-1, 1):
        marine.railing(m, p * (s, 1, 1), .4, 0, 1.4, .014)
    a, b = CUT - .08, EDGE - .1
    marine.railing(m, [(a, -8.55, FLY), (a, END + .1, FLY), (-b, END + .1, FLY), (-b, -8.5, FLY)], .92, 2, 1.1, .015)


def helm(m):
    """Two seats at a wide stand with a dark panel, behind the screen."""
    with m.at(.55, 1.15, FLY):
        box(m, "gelcoat", (-.95, 0, 0), (.95, .75, .68), .08, hide="b", tint=WHITE)
        marine.helm(m, .3, .06, -.1, .9, BLACK, 2, stand=False)
        with m.at(0, .05, .68, tip=24):
            box(m, "gelcoat", (-.85, 0, -.02), (.85, .6, .05), .02, tint=BLACK)
            for x in (-.42, .05, .5):
                m.quads("led", [[(x - .19, .12, .054), (x + .19, .12, .054), (x + .19, .42, .054), (x - .19, .42, .054)]], tint="#1d5f78")
    for x in (.3, 1.05):
        things.captain(m, x, .35, FLY, PAD)
    box(m, "gelcoat", (-1.3, 2.3, FLY), (1.3, 3.2, FLY + .16), .04, hide="b", tint=WHITE)          # a sun pad in the nose
    box(m, "canvas", (-1.26, 2.34, FLY + .16), (1.26, 3.16, FLY + .26), .045, hide="b", tint=PAD, vary=.03)


def lounge(m):
    """A corner sofa to port, its table, and the bar behind the helm."""
    form.settee(m, (-1.6, -3.4), (-1.6, 1.0), FLY, .62, PAD, back=.34, pillows=((.5, BLACK), (3.3, "white")))
    form.settee(m, (-1.5, 1.05), (-.5, 1.05), FLY, .6, PAD, back=.34)
    with m.at(-.85, -1.1, FLY):
        marine.pod(m, "gelcoat", [(0, .2, .3, 0, 4), (.04, .08, .12, 0, 3), (.5, .08, .12, 0, 3)], 10, tint=WHITE)
        marine.slab(m, "gloss", rounded(.7, 1.5, .1, 3), .55, .04, .01, tint=form.WOOD)
        barroom.drinks(m, [(.1, .5), (-.15, .2), (.12, -.3), (-.2, -.55)], .55), things.cans(m, [(.2, .1), (.05, -.1), (-.1, -.15), (.16, -.6)], .55)
    box(m, "gelcoat", (.85, -2.6, FLY), (2.0, -1.95, FLY + .98), .05, hide="b", tint=WHITE)
    marine.slab(m, "travertine", rounded(1.3, .85, .08, 2, 1.42, -2.3), FLY + 1.02, .045, .012, tint="#8f8a84")
    barroom.taps(m, 1.15, -2.2, FLY + 1.02, 180, ("#b9532a", "white"))
    barroom.slush(m, 1.72, -2.2, FLY + 1.02, 180)


def roof(m):
    """A thin black blade over helm and sofas: two broad legs swept forward, two struts in front; above it the mast with domes, radar and whips."""
    marine.slab(m, "gelcoat", form.nose(2.06, 1.85, -5.4, .35, 2.2), ROOF + .15, .17, .07, .05, under=True, tint=BLACK)
    marine.slab(m, "smoked", rounded(1.5, 1.5, .25, 4, 0, -1.7), ROOF + .203, .015, .004, under=False, tint=form.GLASS)          # a hair above the crown of the roof
    form.wing(m, 2.1, [(-7.5, FLY + .02), (-5.9, FLY + .02), (-3.3, ROOF + .09), (-5.15, ROOF + .09)], .14, BLACK)
    for s in (-1, 1):
        form.strut(m, (s * 2.0, .55, 4.66), (s * 1.6, -.75, ROOF + .02), .05, .12, BLACK)
        m.quads("led", [[(s * 1.2 - .03, -4.8, ROOF - .024), (s * 1.2 - .03, -.5, ROOF - .024), (s * 1.2 + .03, -.5, ROOF - .024), (s * 1.2 + .03, -4.8, ROOF - .024)]], tint="#ffd9a0")
    with m.at(0, -3.4, ROOF + .15):
        form.wing(m, .0, [(-1.3, 0), (.5, 0), (-.5, .9), (-1.25, .9)], .1, BLACK, both=False)
        marine.slab(m, "gelcoat", rounded(2.6, .5, .12, 2, 0, -.9), .94, .07, .02, tint=BLACK)
        marine.mast(m, 0, -.9, .9, 1.0, .03, .5, tint="white")
        for s in (-1, 1):
            marine.dome(m, s * .95, -.9, .93, .28)
        marine.radar(m, 0, -.35, .52, 1.25, 24)
    for s, high in ((-1, 2.05), (1, 1.9)):
        marine.whip(m, s * 1.55, -4.9, ROOF + .1, high, 9)
    form.soffit(m, -1.05, -4.7, 1.05, -.55, ROOF - .022, [(-.7, -3.0, 1), (.7, -3.0, 0), (0, -1.0, 0)], 5)
    _searchlight(m, -.9, -.2, ROOF + .19)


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
    """Sun pads behind the sofas, and what was blown up and never went home. The way from the stair's head stays free."""
    box(m, "gelcoat", (-1.94, -10.4, FLY), (.1, -7.2, FLY + .3), .05, hide="b", tint=WHITE)
    for x0, x1 in ((-1.9, -.94), (-.9, .06)):
        box(m, "canvas", (x0, -10.36, FLY + .3), (x1, -8.0, FLY + .42), .045, hide="b", tint=PAD, vary=.03)
        with m.at((x0 + x1) / 2, -7.98, FLY + .36, tip=32):
            box(m, "canvas", (x0 / 2 - x1 / 2, 0, -.06), (x1 / 2 - x0 / 2, .8, .06), .045, tint=PAD, vary=.03)
    things.towel(m, -1.4, -9.3, FLY + .425, 4, "#e9c94e", "white")
    beach.swim_ring(m, .78, -10.1, FLY + .01, 20, .5, .16), beach.beach_ball(m, .9, -10.15, FLY + .14, .24)
    beach.lilo(m, .72, -8.9, FLY + .02, 8, tints=("pink", "white"))
    barroom.speaker(m, -2.05, -6.6, FLY, 100, .45, .8)
    marine_more.raft(m, 2.0, STAIR[3] + 3.9, FLY + .02, .26, .95, turn=90)
