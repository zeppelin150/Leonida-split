"""The decks above Force Majeure's saloon: the guests' deck with the bridge in front and a table laid astern, and the sun deck, which is where the
parties are: hot tub, glowing bar, a pair of turntables under a mirror ball, and the mast over it all."""
import numpy as np

from parts import barroom, beach, cloth, gardens, marine, marine_more
from parts.glasswalls import bars
from shop.outline import rounded, wound
from shop.solids import box

from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_mega_bridge as wheel
from . import yachts_mega_house as rooms
from . import yachts_mega_things as own
from . import yachts_things as things
from .yachts_mega_plan import BACK, BRIDGE, CARPET, CREAM, DIM, GOLD, LANDING, LOFT, NAVY, PAD, RED, ROOF, THREE, TWO, WHITE


def upper(m):
    guests(m), bridge(m), terrace(m), sun(m), party(m), blade(m)


def two():
    """The guests' deck: round in front, narrower astern, where a stair comes up on either side."""
    q = form.nose(4.12, 4.15, -15.2, 11.2, 8.4, 6, 12)
    return np.concatenate([q, [(-2.92, -15.2), (-2.92, -19.0), (-2.5, -19.6), (2.5, -19.6), (2.92, -19.0), (2.92, -15.2)]])


def three():
    """The sun deck, cut out to port astern for its stair."""
    q = form.nose(3.5, 3.45, -15.5, 6.6, 5.6, 5, 11)
    q = q[(q[:, 0] > 0) | (q[:, 1] > -10.8)]
    return np.concatenate([q, [(-3.5, -10.7), (-2.42, -10.7), (-2.42, -15.5)]])


def guests(m):
    form.deck(m, two(), TWO, .3, teak=.16), rooms.brow(m, two(), TWO - .3)
    q = form.nose(3.98, 4.0, -15.1, 10.9, 8.2, 9, 12)
    for part in _gated(q):
        head = form.parapet(m, part, TWO, TWO + .2 + .62 * np.clip((part[:, 1] + 9) / 12, 0, 1) ** 1.3, .1, .06, WHITE)
        form.capping(m, head), marine.railing(m, head, .5, 0, 1.6, .018)
    rim = [(2.82, -15.1), (2.82, -18.9), (2.4, -19.45), (-2.4, -19.45), (-2.82, -18.9), (-2.82, -15.1)]
    marine.railing(m, [(x, v, TWO) for x, v in rim[::-1]], .98, 3, 1.1, .018)
    landing(m)
    with m.at(-.1, 8.75, TWO):                                   # a bench and pads in front of the bridge, over the pool
        marine.slab(m, "gelcoat", rounded(3.4, 1.8, .7, 6), .34, .34, .05, tint=WHITE)
        marine_more.pad(m, rounded(3.2, 1.6, .65, 6), .46, .12, PAD, .7, NAVY)


def _gated(q):
    """The line of the coaming in two parts, with the gate to the foredeck between them."""
    front = np.nonzero((q[:, 0] > 0) & (q[:, 1] > 2.7))[0]
    a, b = (np.array([x, np.interp(-x, -q[front, 0], q[front, 1])]) for x in (LANDING[1], LANDING[0]))
    k = np.arange(len(q)) > front[-1]
    return np.concatenate([q[~k & (q[:, 0] > a[0] + .05)], [a]]), np.concatenate([[b], q[(q[:, 0] < b[0] - .05) & (k | (q[:, 1] > 2.7))]])


def landing(m):
    """The corner of deck outside the gate, from which the stair goes down to the pool."""
    x0, x1, y = LANDING
    q = two()
    front = q[(q[:, 0] > .5) & (q[:, 1] > 2.9)]
    x = np.linspace(x1, x0, 6)
    edge = np.column_stack([x, np.interp(-x, -front[:, 0], front[:, 1]) - .26])
    rim = wound(np.concatenate([edge, [(x0, y), (x1, y)]]))
    marine.slab(m, "gelcoat", rim, TWO - .022, .2, .02, tint=WHITE), marine.slab(m, "teak", rim, TWO + .008, .03, .004)
    marine.railing(m, [(x1 - .03, edge[0, 1] + .1, TWO + .008), (x1 - .03, y - .03, TWO + .008)], .98, 3, 1.1, .018)


def bridge(m):
    """Cabins aft behind a shut glass wall, the bridge forward behind one band of black glass that leans far back; a way past it on either side, and a door into it to starboard."""
    BRIDGE.skin(m, WHITE)
    lobby(m)
    z0, z1 = 5.3, 6.9
    for (a, b), room in zip(((-9.2, -5.4), (-5.1, -1.3)), ("suite", "dining")):
        cuts = np.linspace(a, b, 3)
        with form.lamps_on(m, .7 if room == "suite" else .8):
            form.glaze(m, LOFT, [[(u + .05, z0), (v - .05, z0), (v - .3, z1), (u - .2, z1)] for u, v in zip(cuts, cuts[1:])], room=room, tone=.66, corner=.06, wide=.028)
    for s, kind in ((1, "green"), (-1, "red")):
        form.light(m, s * 3.35, 4.1, THREE - .01, kind)
    form.streaks(m, LOFT, [(-5.2, 5.26, .2, .4), (-1.1, 5.26, .2, .4)], .2)
    wheel.bridge(m)


def lobby(m):
    """The way in from the terrace, shut: four sheets of dark glass and close behind them linen curtains, drawn, with the lamps between the two."""
    x, z0, z1, deep = 2.3, TWO + .02, TWO + 2.16, .5
    inside.end_wall(m, BRIDGE, BACK, (-x, z0, x, z1), tint=WHITE)
    edge = LOFT.net[:, 0] * (1, 0, 1) + (0, BACK - .002, 0)
    for s in (-1, 1):                                            # closes the corner between that wall and the skin
        m.grid("gelcoat", np.stack([edge * (s, 1, 1) + (s * off, 0, 0) for off in (-.03, .001)][::s], 1), tint=WHITE)
    with m.at(0, BACK, 0):
        cuts = (-x, -1.02, 0, 1.02, x)
        w = .045
        bars(m, "steel", [(-x, z1 - w, x, z1), (-x, z0, x, z0 + w)] + [(max(-x, c - w), z0 + w, min(x, c + w), z1 - w) for c in cuts], 0, .07, back=True, tint="#2a2724")
        for a, b in zip(cuts, cuts[1:]):
            inside.glass(m, [(a, .02, z0), (b, .02, z0), (b, .02, z1), (a, .02, z1)], outer=DIM)
        for s in (-1, 1):
            box(m, "brass", (s * .1 - .01, -.05, z0 + .8), (s * .1 + .01, -.02, z0 + 1.3), .004, tint=GOLD)
            m.quads("gelcoat", [[(s * x, .08, z0 - .02), (s * x, deep, z0 - .02), (s * x, deep, z1 + .02), (s * x, .08, z1 + .02)][::-s]], tint=CREAM)
        m.quads("gelcoat", [[(-x, deep, z0 - .02), (x, deep, z0 - .02), (x, deep, z1 + .02), (-x, deep, z1 + .02)]], tint=CREAM)
        inside.level(m, "canvas", [(-x, .08), (x, .08), (x, deep), (-x, deep)], z0 - .008, tint=CARPET)
        inside.ceiling(m, [(-x, .08), (x, .08), (x, deep), (-x, deep)], z1 + .01, stuff="gelcoat")
        m.quads("lamp", [[(-2.1, .13, z1 + .004), (-2.1, .2, z1 + .004), (2.1, .2, z1 + .004), (2.1, .13, z1 + .004)]], tint="#ffe2b0")
        for k in range(4):
            with m.at(-x + x / 4 + x / 2 * k, .36, z0):
                cloth.drape(m, x / 2 + .03, z1 - z0, 1.9, tint="#e4d8bf", plain=True)


def terrace(m):
    """Astern on the guests' deck: the table under the overhang, the piano under the stars."""
    own.table(m, .35, -12.5, TWO, 90, 3.1, 3)
    own.grand(m, .75, -17.1, TWO, 205)
    form.settee(m, (-2.15, -18.9), (-2.15, -16.6), TWO, .5, PAD, back=.34, pillows=((.4, NAVY), (1.8, RED)))
    form.soffit(m, -1.9, -15.2, 3.1, -10.0, THREE - .194, [(.35, -11.4, 0), (.35, -13.6, 1), (2.6, -14.6, 0)], 11)
    form.steps(m, (-2.96, -14.55, TWO), (-2.96, -10.75, THREE), .9, rise=.213, closed=False)
    form.banister(m, (-2.96, -14.4, TWO + .12), (-2.96, -10.85, THREE), .5), form.banister(m, (-2.96, -14.4, TWO + .12), (-2.96, -10.85, THREE), -.5)
    step = THREE - (THREE - TWO) / 12
    box(m, "teak", (-3.38, -10.94, step - .03), (-2.54, -10.45, step + .008), 0)          # as on the stairs below
    with m.at(2.4, -10.2, TWO):
        gardens.potted(m, "fern", "glazed", .42, tint=NAVY, plain=True)
    form.wing(m, 2.4, [(-15.2, TWO + .02), (-14.2, TWO + .02), (-12.6, THREE - .17), (-14.8, THREE - .17)], .12, WHITE, both=False)


def sun(m):
    """Glass and white round the sun deck, beds astern, the tub in front."""
    form.deck(m, three(), THREE, .2, teak=.16), rooms.brow(m, three(), THREE - .2)
    q = form.nose(3.36, 3.3, -10.6, 6.3, 5.4, 9, 11)
    y = q[:, 1]
    head = form.parapet(m, q, THREE, THREE + .24 + .5 * np.clip((y + 8) / 9, 0, 1) ** 1.3, .1, .06, WHITE)
    k = np.nonzero(y > 1.)[0]
    form.capping(m, head), form.screen(m, head[k] + (0, 0, .03), .42, .4)
    low = np.nonzero(y < .6)[0]
    for part in (low[low < len(q) // 2], low[low > len(q) // 2]):
        marine.railing(m, head[part], .6, 1, 1.5, .018)
    marine.railing(m, [(-2.36, -10.75, THREE), (-2.36, -15.36, THREE), (3.36, -15.36, THREE), (3.38, -10.6, THREE)], .98, 3, 1.1, .018)
    own.tub(m, 0, 3.6, THREE)
    for k, x in enumerate((-1.5, -.1, 1.3, 2.6)):
        own.lounger(m, x, -13.9 + .12 * (k % 2), THREE + .01, 180 + 4 * (k - 1), PAD, (None, RED, None, NAVY)[k])
    things.towel(m, -1.9, 2.2, THREE + .01, 30, "white", "navy")
    for s in (-1, 1):                                            # life rafts in their canisters, out of everybody's way
        marine_more.raft(m, s * 2.72, 3.1, THREE + .02, .27, 1.15, turn=90)


def party(m):
    """Under the top: the bar, the turntables, loudspeakers, a mirror ball, and the floor in between, with what was dropped on it."""
    own.bar(m, 1.2, .9, THREE, 0, 2.8)
    barroom.decks(m, 0, -7.6, THREE, 0, 2.2, 1.05, NAVY, None)
    for s in (-1, 1):
        barroom.speakers(m, s * 1.75, -7.75, THREE, 0, 2, wire=False)
    own.mirrors(m, 0, -3.6, ROOF - .62, .34)
    form.settee(m, (-2.45, -5.6), (-2.45, -.6), THREE, .7, PAD, back=.34, pillows=((.6, NAVY), (2.2, RED), (4.4, GOLD)))
    form.settee(m, (2.45, -2.6), (2.45, -5.9), THREE, .7, PAD, back=.34, pillows=((.5, GOLD), (2.6, NAVY)))
    for x, v in ((-1.35, -2.2), (-1.35, -4.4), (1.4, -4.4)):
        with m.at(x, v, THREE):
            marine.pod(m, "gelcoat", [(0, .2, .2, 0, 2), (.04, .05, .05, 0, 2), (.44, .05, .05, 0, 2), (.47, .16, .16, 0, 2)], 12, tint=WHITE), marine.slab(m, "marble", rounded(.6, .6, .28, 5), .5, .03, .008)
        own.glasses(m, [(x - .1, v + .1), (x + .12, v - .06), (x, v - .17)], THREE + .5)
    barroom.cups(m, .3, -3.2, THREE, 5, 1.1, RED), own.glasses(m, [(-.5, -5.2)], THREE)
    beach.beach_ball(m, -1.0, -6.3, THREE, .22)


def blade(m):
    """The hard top on two white legs swept forward, lamps in its ceiling; on it the mast, domes as big as cars, radars, whips, a light to search with."""
    marine.slab(m, "gelcoat", form.nose(2.85, 2.7, -9.6, 2.7, 3.2, 5, 10), ROOF + .2, .22, .09, .06, tint=WHITE)
    marine.slab(m, "gelcoat", form.nose(2.9, 2.75, -9.68, 2.76, 3.25, 5, 10), ROOF + .11, .05, .01, tint=NAVY)
    form.soffit(m, -2.2, -9.2, 2.2, 1.2, ROOF - .022, [(-1.2, -7.2, 1), (1.2, -7.2, 0), (-1.2, -1., 0), (1.2, -.4, 1), (0, -5.4, 0)], 9)
    form.wing(m, 2.98, [(-10.4, THREE + .02), (-8.4, THREE + .02), (-5.2, ROOF + .1), (-7.9, ROOF + .1)], .2, WHITE)
    for s in (-1, 1):
        form.strut(m, (s * 2.95, 1.6, THREE + .6), (s * 2.6, .5, ROOF + .02), .07, .2, WHITE)
        m.quads("led", [[(s * 2.45 - .03, -9., ROOF - .024), (s * 2.45 - .03, 1.2, ROOF - .024), (s * 2.45 + .03, 1.2, ROOF - .024), (s * 2.45 + .03, -9., ROOF - .024)]], tint="#ffcf96")
        marine.dome(m, s * 1.75, -5.7, ROOF + .2, .68)
        marine.whip(m, s * 2.3, -8.6, ROOF + .18, 3.2, 8)
    with m.at(0, -3.9, ROOF + .18):
        marine.pod(m, "gelcoat", [(0, .32, 1.2, 0, 3), (1.7, .22, .78, -.55, 3), (3.3, .14, .46, -1.0, 3)], 16, tint=WHITE)
        for z, wide, v in ((1.75, 2.8, -.57), (3.3, 3.5, -1.0)):
            marine.slab(m, "gelcoat", rounded(wide, .5, .15, 3, 0, v), z, .08, .03, tint=WHITE)
        for s in (-1, 1):
            marine.dome(m, s * 1.3, -1.0, 3.3, .42), form.light(m, s * .9, -.57, 1.75), marine.whip(m, s * 1.2, -.57, 1.75, 2.4, 3)
        marine.radar(m, 0, .45, 1.5, 1.8, 35), marine.radar(m, 0, -.75, 3.3, 1.25, -20)
        marine.mast(m, 0, -1.1, 3.3, 1.35, .04, .8)
    box(m, "smoked", (-1.1, .1, ROOF + .235), (1.1, 1.7, ROOF + .262), .01, hide="b", tint=form.GLASS)
