"""The flybridge of Dolce Debito: the brow in her paint and the black coaming on it, a second helm, sofa, table, bar and sunbed, and the black wing of a hard top on two raked arches."""
import numpy as np

from parts import helms_more, marine
from shop.outline import rounded
from shop.solids import box, lathe, rod

from . import owned_things as made
from . import sport_62_house as house
from . import sport_62_things as things
from . import yachts_form as form
from . import yachts_inside as inside
from .sport_62_plan import BAND, BLACK, CROWN, DECK, FENCE, FLY, LOFT, LOOK, NAVY, OAK, OUTER, PAINT, RECESS, RIM, ROOF, SAND, SPLIT, STAIR, TOPS

X0, X1 = STAIR[0] - .4, STAIR[0] + .42          # the opening the stair comes up through
OPEN = [(X0, STAIR[2] - .2), (X1, STAIR[2] - .2), (X1, RECESS + .02), (X0, RECESS + .02)]
END, LOWEST = -7.2, TOPS[0][1]
HELM = (.6, -.7)


def upper(m):
    deck(m), coaming(m), rails(m), lounge(m), roof(m), mast(m)
    helms_more.station(m, 2, *HELM, FLY + .004, -.76, .68, name="Flybridge helm", what=(("engine", 7), ("chart", 16), ("radar", 16)), places=2, wide=.56, look=LOOK)


def deck(m):
    """Teak on the flybridge, the opening for the stair, the underside with its lamps."""
    house.soffit(m, OPEN)
    floor = FENCE.inner(FLY, -.03)
    floor = np.column_stack([floor[:, 0], np.maximum(floor[:, 1], END)])
    inside.level(m, "teak", floor, FLY, holes=[OPEN])
    for a, b in zip(OPEN, OPEN[1:] + OPEN[:1]):
        m.quads("gelcoat", [[(*b, LOFT), (*a, LOFT), (*a, FLY), (*b, FLY)]], tint=BAND)


def coaming(m):
    """Brow and coaming, closed aft, a dark wind glass round the front of it."""
    FENCE.skin(m, PAINT, top=SPLIT), FENCE.skin(m, BAND, low=SPLIT, top=TOPS)
    FENCE.lining(m, BAND, low=[(-9., FLY), (9., FLY)], top=TOPS), FENCE.edge(m, TOPS, BAND)
    z = np.linspace(LOFT, LOWEST, 9)
    row = RIM._rows(z)[:, 0]
    k = np.array([-1, -.97, -.5, 0, .5, .97, 1.])
    m.grid("gelcoat", np.stack([row[:, :1] * k, np.repeat(row[:, 1:2], 7, 1) - .05 * (1 - k ** 2) * np.clip((z[:, None] - LOFT) * 4, 0, 1), np.repeat(z[:, None], 7, 1)], -1), tint=BAND)
    w, y = float(row[-1, 0]), float(row[-1, 1])
    m.quads("gelcoat", [[(w, END, FLY), (-w, END, FLY), (-w, END, LOWEST), (w, END, LOWEST)]], tint=BAND)
    m.grid("gelcoat", np.stack([np.column_stack([w * k, y - .05 * (1 - k ** 2), 0 * k + LOWEST]), np.column_stack([w * k, 0 * k + END, 0 * k + LOWEST])]), tint=BAND)
    screen(m)


def screen(m):
    """Glass that grows out of the coaming amidships and stands a hand higher at the helm, leaning forward, under a steel pipe."""
    y = np.linspace(-4., 1.2, 16)
    foot = np.interp(y, *np.transpose(TOPS))
    s = np.concatenate([-FENCE.side(y, foot), FENCE.side(y, foot)[::-1]])
    low = np.r_[foot, foot[::-1]]
    keep = np.r_[True, np.abs(np.diff(s)) > 1e-4]
    s, low, run = s[keep], low[keep], np.r_[y, y[::-1]][keep]
    high = .33 * np.clip((run + 4.) / 1.6, .02, 1) ** .7
    p, n = FENCE.spot(s, low, .05)
    flat = n * (1, 1, 0)
    flat /= np.linalg.norm(flat, axis=1)[:, None]
    head = p + flat * high[:, None] * .3 + high[:, None] * (0, 0, 1)
    m.grid("glass", np.stack([p, head])[:, ::-1], tint=OUTER[0], fade=.72), m.grid("glass", np.stack([p, head]) - flat * .008, tint=(.5, .58, .6), fade=.14)
    marine.pipe(m, head, .013, bend=0.)


def rails(m):
    """Round her after deck and round the head of the stair."""
    q = [(s * (RIM.half(y, 4.8) - .05), y, float(np.interp(y, *np.transpose(TOPS)))) for s, y in ((1, -3.9), (1, -5.4), (1, -6.9), (-1, -6.9), (-1, -5.4), (-1, -3.9))]
    q = [*q[:3], (q[2][0] - .25, -7.26, LOWEST), (q[3][0] + .25, -7.26, LOWEST), *q[3:]]
    marine.railing(m, q, .5, 1, 1.2, .014)
    marine.railing(m, [(X0 - .05, RECESS - .02, FLY), (X0 - .05, OPEN[0][1] - .04, FLY), (X1 + .04, OPEN[0][1] - .04, FLY)], .9, 2, .8, .014)
    form.light(m, 0, -7.5, 4.74)
    m.rig(lights=[dict(what="nav", at=(0, -7.5, 4.8), tint="#f4f0e2")])


def lounge(m):
    """Sofa and table to port, the bar to starboard between stair and helm, a sunbed aft, a low seat beside the helm."""
    form.settee(m, (-1.02, -4.2), (-1.02, -1.3), FLY + .004, .74, SAND, BAND, back=.34, cut=.97, pillows=((.3, NAVY), (.72, "white"), (2.5, NAVY)))
    form.settee(m, (-.3, -4.24), (-1.72, -4.24), FLY + .004, .62, SAND, BAND, back=.34)
    with m.at(-.52, -2.6, FLY + .004):
        for y in (-.35, .35):
            lathe(m, "chrome", [(0, 0), (.14, 0), (.14, .012), (.035, .03), (.035, .66)], 0, y, seg=12, limit=50, tint="silver")
        marine.slab(m, "varnish", rounded(.66, 1.35, .08, 3), .7, .04, .01, tint=OAK)
    things.bowl_of(m, -.5, -2.5, FLY + .705, "orange"), things.glasses(m, [(-.35, -2.1), (-.6, -3.)], FLY + .705)
    with m.along((1.82, -1.62), (1.82, -2.62), FLY + .004):          # a bar with a sink, ice under it
        hole = (.55, -.44, .87, -.16)
        things.carcass(m, 1., .56)
        made.cupboards(m, 0, 1., .56, high=.88, tint=BAND, knobs="chrome", panels=False, width=.5)
        made.top(m, 0, 1., .6, .88, "varnish", OAK, hole=hole), made.sink(m, hole, .915, tint="#b9bdbd", stuff="steel", tap="chrome", tall=.24)
    z = FLY + .004
    box(m, "gelcoat", (-1.66, -6.94, z), (.42, -5.05, z + .26), .04, hide="b", tint=BAND)
    for a, b in ((-1.64, -.63), (-.61, .4)):
        box(m, "canvas", (a, -6.9, z + .26), (b, -5.5, z + .38), .045, hide="b", tint=SAND)
        with m.at((a + b) / 2, -5.5, z + .33, tip=24):
            box(m, "canvas", ((a - b) / 2, 0, -.05), ((b - a) / 2, .48, .07), .045, tint=SAND)
    box(m, "gelcoat", (-1.45, -.35, z), (-.4, .3, z + .3), .05, hide="b", tint=BAND), box(m, "canvas", (-1.43, -.33, z + .3), (-.42, .28, z + .42), .045, hide="b", tint=SAND)


def roof(m):
    """A black wing 4.9 m long with slats of glass in it, on two arches that lean forward and two pairs of steel posts."""
    plan = form.nose(1.55, 1.84, -5.15, -.28, 1.9, steps=10)
    plan = np.concatenate([plan, [(-1.3, -5.4), (1.3, -5.4)]])
    rows = [(ROOF + .03, -.14), (ROOF + .0, -.3), (ROOF + .09, -.03), (ROOF + .17, 0), (ROOF + .25, -.05), (ROOF + .33, -.3)]
    net = np.stack([np.column_stack([form.grow(form.wound(plan), g) if g else form.wound(plan), np.full(len(plan), z)]) for z, g in [rows[1], *rows[2:]]])
    net = np.concatenate([net, net[:, :1]], 1)
    m.grid("gelcoat", net, tint=BAND)
    low, top = net[0, :-1], net[-1, :-1]
    light = rounded(2.1, 2.9, .2, 4, 0, -2.75)
    inside.level(m, "gelcoat", low[:, :2], ROOF, holes=[light], down=True, tint="#35383b")
    inside.level(m, "gelcoat", top[:, :2], ROOF + .33, holes=[light], tint=BAND)
    m.quads("gelcoat", [[(*a, ROOF + .33), (*b, ROOF + .33), (*b, ROOF), (*a, ROOF)] for a, b in zip(light, np.roll(light, -1, 0))], tint="#35383b")
    for y in np.linspace(-4.1, -1.4, 13):
        with m.at(0, y, ROOF + .2, tip=32):
            box(m, "satin", (-1.06, -.11, -.008), (1.06, .11, .008), .002, tint=BAND)
    for s in (-1, 1):
        arch(m, s)
        for y in (-1.25, -1.5):
            foot = RIM.half(y, 4.95) - .05
            rod(m, "chrome", (s * foot, y, 4.94), (s * 1.66, y - .02, ROOF + .06), .024, 12, tint="silver")
        m.quads("led", [[(s * 1.28 - .012, -4.3, ROOF - .003), (s * 1.28 - .012, -1.2, ROOF - .003), (s * 1.28 + .012, -1.2, ROOF - .003), (s * 1.28 + .012, -4.3, ROOF - .003)]], tint="#ffe3bd")
    inside.lamps.downlights(m, [(-1.4, -3.4, ROOF - .002), (1.4, -2.4, ROOF - .002)], .05)
    m.rig(lights=[dict(what="deck", at=(x, y, ROOF - .1), tint="#ffe3bd") for x, y in ((-1.4, -3.4), (1.4, -2.4))])


def arch(m, s):
    """One raked leg of the hard top: a broad hollow blade that springs from the coaming and sweeps forward into the wing."""
    k = np.linspace(0, 1, 9)
    aft = np.column_stack([-5.45 + 1.15 * k ** .9, 4.78 + 1.74 * k])
    fore = np.column_stack([-4.35 + 1.95 * k ** 1.5, 4.86 + 1.66 * k ** .85])
    x = (RIM.half(-4.9, 4.85) - .04) * (1 - k) + 1.66 * k
    rows = []
    for t, out in ((0., 0.), (.05, .05), (.5, .075), (.95, .05), (1., 0.), (.95, -.05), (.5, -.06), (.05, -.05), (0., 0.)):
        p = aft * (1 - t) + fore * t
        rows.append(np.column_stack([s * (x + out), p]))
    m.grid("gelcoat", np.stack(rows)[:, ::-s], tint=BAND)


def mast(m):
    """Two domes side by side, the radar on a short black mast between them, whips, the lights that the rules ask for."""
    z = ROOF + .33
    for s in (-1, 1):
        marine.dome(m, s * .88, -4.25, z - .03, .34, BAND), marine.whip(m, s * 1.2, -4.85, z - .05, 2.5, s * 3, -5)
    with m.at(0, -4.5, z):
        form.wing(m, 0, [(-.35, -.03), (.3, -.03), (.12, .55), (-.18, .6)], .1, BAND, both=False)
        rod(m, "gelcoat", (0, -.1, .5), (0, -.1, 1.45), .035, 10, tint=BAND)
        box(m, "gelcoat", (-.2, -.1, .5), (.2, .5, .55), .015, tint=BAND), box(m, "gelcoat", (-.45, -.14, 1.1), (.45, -.06, 1.14), .01, tint=BAND)
        marine.radar(m, 0, .3, .55, 1.2, 18, BAND)
        form.light(m, 0, -.02, 1.14), form.light(m, 0, -.1, 1.45)
        m.rig(lights=[dict(what="nav", at=(0, .05, 1.2), tint="#f4f0e2"), dict(what="anchor", at=(0, -.1, 1.52), tint="#fffbe8")])
    with m.at(-.9, -.75, CROWN - .04):
        lathe(m, "chrome", [(.07, 0), (.07, .02), (.03, .04), (.03, .1)], seg=12, tint="silver")
        with m.at(0, -.08, .17, tip=-90):
            lathe(m, "chrome", [(0, 0), (.07, .02), (.09, .17), (.075, .17), (0, .15)], seg=14, tint="silver")
