"""What is left of the street front of Banco Guardia when the armoured car has done with it: the balcony torn in two, windows without glass, letters hanging off
their bars, and everything that fell on the pavement. In the street wall's own frame, as in dens_front.py."""
import math

import numpy as np

from parts import military, ruins, wear
from parts.mouldings import blocks
from parts.windows import shutter
from shop import letters
from shop.solids import beam, box, plate, rod, tube

from .dens_hurt import CRATERS, pieces, sooted

LEDGE, OUT, SLAB = 5.95, 1.3, .17
OPEN = [(1., .7, 4.1, 4.2), (4.4, .7, 7.5, 4.2), (10.5, .7, 13.6, 4.2), (13.9, .7, 17., 4.2), (7.85, 0, 10.15, 3.4)] + [(9 + k * 3.4 - 1.5, 6, 9 + k * 3.4 + 1.5, 9.2) for k in range(-2, 3)]
IRON, RUSTY, DUST = "#20211f", "#7a4a30", "#b9ab98"


def ragged_reveals(m, wall, holes, y0, y1, tint, foot=False):
    """The sides of the openings from y0 to y1, rendered wherever no hole has come near. foot: their lower edge too, where no sill covers it."""
    for x0, z0, x1, z1 in holes:
        for (a, b), (c, d), s in [((x0, z0), (x0, z1), 1), ((x1, z0), (x1, z1), -1), ((x0, z1), (x1, z1), 1)] + [((x0, z0), (x1, z0), -1)] * foot:
            n = pieces(0, math.dist((a, b), (c, d)))
            p = np.array([(a + (c - a) * k / n, b + (d - b) * k / n) for k in range(n + 1)])
            q = np.array([[(p[k][0], y0, p[k][1]), (p[k][0], y1, p[k][1]), (p[k + 1][0], y1, p[k + 1][1]), (p[k + 1][0], y0, p[k + 1][1])][::s]
                          for k in range(n) if wall.ok(*p[k], 1.1) and wall.ok(*p[k + 1], 1.1)]).reshape(-1, 4, 3) - (0, 0, .004 * s * (a != c))          # a hair before the brick
            m.quads("stucco", q, tint=sooted(wall, q, tint))
            _backs(m, wall, q, y0, y1, tint)


def _backs(m, wall, q, y0, y1, tint, deep=.032):
    """Near a hole the brick beside an opening is bare, and its render stands out past it, in front and behind: there one sees it from its other side."""
    q = q[[bool(wall.near(p[0, 0], p[0, 2]) < 1.35) for p in q]]
    for a, b in ((y0, min(y0 + deep, y1)), (max(y1 - deep, y0), y1))[:1 + (y1 - y0 > deep)]:
        back = np.stack([q[..., 0], np.where(np.isclose(q[..., 1], y0), a, b), q[..., 2]], -1)[:, ::-1]
        m.quads("stucco", back, tint=sooted(wall, back, tint))


# the balcony --------------------------------------------------------------------------------------------------

def slab_piece(m, outline, top=0., thick=SLAB, tint="#bdb29c", stuff="concrete"):
    """A level slab broken to an outline (x, y), its top at that height."""
    with m.at(0, 0, top, tip=-90):
        plate(m, stuff, outline, thick, tint=tint, limit=20)


def torn(m, x0, x1, n=7, much=.16):
    """A ragged line across the balcony, from the wall outwards, between x0 and x1."""
    return [(m.rnd(x0, x1), -OUT * k / n) for k in range(n + 1)]


def wrecked_balcony(m, balcony, guard):
    """Two thirds of it still hang on the wall. The rest has come down in front of a window: its foot stands in the rubble, its head hangs on its own bars, and its rail is
    wrapped round it."""
    balcony(m, 8.1, 17.6)
    for a, b in ((9., 11.87), (11.87, 14.73), (14.73, 17.6)):
        guard(m, a, b)
    end = torn(m, 7.45, 8.0)
    slab_piece(m, [(8.12, 0), *end, (8.12, -OUT)][::-1], LEDGE - .004, SLAB - .01)
    way = np.array([-.5, -.06, -.84])
    bars(m, end, way)
    for x, s in ((8.1, 1), (17.6, -1)):          # the moulded edge ends on a broken lump
        box(m, "concrete", (min(x - .03 * s, x + .05 * s), -OUT - .055, LEDGE - SLAB - .004), (max(x - .03 * s, x + .05 * s), -OUT + .07, LEDGE + .016), bevel=.012, tint="#bdb29c")
    with m.facing((7.35, -.12, 5.62), way, (0, -1, 0)):
        ragged = [(m.rnd(-.1, .22), .18 * k) for k in range(8)]
        foot = [(6.15 + m.rnd(-.25, .2), .18 * k) for k in range(8)]
        slab_piece(m, ragged[::-1] + foot, 0)
        slab_piece(m, [(x + .05, y + .02) for x, y in ragged[::-1]] + [(x - .6 * m.rnd(.1, 1), y + .02) for x, y in foot], .012, .012, "#c9bdae", "terracotta")
        for x in np.arange(.6, 5.9, .95):
            box(m, "iron", (x - .03, .02, -SLAB - .07), (x + .03, 1.2, -SLAB + .002), bevel=0, tint="#4a3a30")
        twisted_rail(m, 1.0, 5.6, 1.2, 1.)
    curled_rail(m)
    for x in (.62, 2.45):
        stub(m, x)


def bars(m, end, way):
    """The steel in the slab, which let go of the concrete but not of itself."""
    for k, (x, y) in enumerate(end[1:-1]):
        a = np.array([x + .25, y, LEDGE - .09])
        tip = np.array([7.35, y, 5.55]) + way * m.rnd(.0, .2)
        mid = (a + tip) / 2 + (-.18, m.rnd(-.05, .05), .12)
        tube(m, "iron", _bent([a, mid, tip]), .011, 5, tint=RUSTY)
        if k % 2:
            tube(m, "iron", _bent([a, a + (-.45, 0, .05), a + (-.6, m.rnd(-.2, .2), m.rnd(-.35, .3))]), .009, 5, tint=RUSTY)


def _bent(p, n=7):
    """A curve through three points."""
    t, (a, b, c) = np.linspace(0, 1, n)[:, None], (np.asarray(q, float) for q in p)
    return a * (1 - t) * (1 - 2 * t) + b * 4 * t * (1 - t) + c * t * (2 * t - 1)


def _rail(m, low, high, n):
    """Two flat bars along curves and the uprights between them, each a little out of true."""
    for line in (low, high):
        tube(m, "iron", line, .016, 5, tint=IRON)
    at = np.linspace(0, len(low) - 1, n)
    pick = lambda line, s: np.array([np.interp(s, range(len(line)), line[:, k]) for k in range(3)])
    for s in at:
        if m.chance(.86):
            rod(m, "iron", pick(low, s), pick(high, min(max(s + m.rnd(-.12, .12), 0), len(low) - 1)), .0075, 5, end="none", tint=IRON)


def twisted_rail(m, x0, x1, y, high):
    """The rail on the piece that hangs, pressed over by the fall."""
    x = np.linspace(x0, x1, 9)
    low = np.stack([x, 0 * x + y, 0 * x + .06], -1)
    top = np.stack([x + .25 * np.sin(x * 2), y + .45 + .3 * np.sin(x * 1.7), high * (.55 + .3 * np.cos(x * 1.3))], -1)
    _rail(m, low, top, 25)


def curled_rail(m):
    """What sticks out into the air where the balcony breaks off."""
    t = np.linspace(0, 1, 8)
    low = np.stack([9 - 1.9 * t, -OUT + .07 - .5 * t ** 2, LEDGE + .08 - .75 * t ** 2.2], -1)
    high = np.stack([9 - 1.5 * t + .1 * np.sin(t * 5), -OUT + .07 - .95 * t ** 2, LEDGE + .98 - .95 * t ** 1.8], -1)
    _rail(m, low, high, 14)


def stub(m, x):
    """Where a bracket was: the tail of it, and the iron that held it."""
    box(m, "stone", (x - .1, -m.rnd(.12, .3), LEDGE - SLAB - .3), (x + .1, 0, LEDGE - SLAB), bevel=.03, hide="f", tint="#cfc4ac")
    tube(m, "iron", _bent([(x, 0, LEDGE - .1), (x - .05, -.4, LEDGE - .05), (x + .1, -.7, LEDGE - .4)]), .014, 5, tint=RUSTY)


# windows and letters ------------------------------------------------------------------------------------------

def wrecked_window(m, wall, x, z, h, green):
    """A tall window after the blast: what is left of its frame, teeth of glass in it, and one leaf of its shutters on its last hinge."""
    look = dict(up=(0, -1, 0), bevel=.005, tint="#d8d0bd")
    for s in (-1, 1):
        for a, b in _sticks(wall, x + s * .72, z, h):
            beam(m, "gloss", (s * .72, .12, a), (s * .72 + m.rnd(-.03, .03), .12, b), .06, .08, **look)
            _teeth(m, s, a, b)
    beam(m, "gloss", (-.7, .12, .04), (.15, .14, .05), .07, .08, **look)
    beam(m, "gloss", (-.05, .1, 1.2), (.5, -.15, .1), .06, .05, **look)
    with m.at(.82, -.05, .05, turn=14, lean=-7):
        shutter(m, .74, h - .04, green, "louvre", .8, both=True, pitch=.055)
    with m.at(-.9, -.55, .0, turn=m.rnd(-30, 30), tip=-78):
        if z + x > 14:          # only where there is a balcony for it to lie on
            shutter(m, .74, h * .7, green, "louvre", .9, both=True, pitch=.06)


def _sticks(wall, x, z, h):
    """The stretches of an upright beside which the wall still stands."""
    at = np.linspace(0, h, 14)
    on = wall.near(np.full(14, x), z + at) > .98
    edge = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return [(at[a], at[b - 1]) for a, b in zip(edge[::2], edge[1::2]) if b - a > 2]


def _teeth(m, s, a, b):
    """Broken glass standing in the putty."""
    z = np.sort(m.dice.uniform(a + .05, b - .05, 4))
    for v, w in zip(z, z[1:]):
        m.put("glass", [(s * .69, .12, v), (s * (.69 - m.rnd(.12, .4)), .12, v + m.rnd(-.1, .3)), (s * .69, .12, w)], [(0, 1, 2), (2, 1, 0)], tint=(.6, .75, .72), fade=.45)


def loose_letters(m):
    """BA CO  UAR IA. The bars they stand on are torn; the C and the O hang on the end of one."""
    drawn = letters.moved(letters.lay("BANCO GUARDIA", "carved", .475, space=.05), 9, 5.32)
    slip = {3: (-.12, -9), 4: (-.34, -21), 6: (-.07, 7), 11: (-.05, -5)}
    for k, loops in enumerate(drawn):
        if k not in (2, 5, 9):
            mid = np.concatenate(loops).mean(0)
            down, lean = slip.get(k, (0, 0))
            with m.at(mid[0], 0, mid[1] + down, lean=-lean):
                letters.raised(m, "gloss", [[q - mid for q in loops]], .05, -.055 - .04 * (down < 0), "#e9c260", "#9a7430", back=True)
    for z in (5.2, 5.46):
        tube(m, "brass", [(5.9, -.045, z), (7., -.045, z), (7.5, -.06, z - .06), (8., -.1, z - .2), (8.5, -.14, z - .5)], .012, 5, tint="#8a6a2c")
        tube(m, "brass", [(9.55, -.13, z - .25), (9.8, -.07, z - .08), (10.1, -.045, z), (11.2, -.045, z), (12.1, -.045, z)], .012, 5, tint="#8a6a2c")


# what fell ----------------------------------------------------------------------------------------------------

def fallen(m, wall):
    """Brick, render and iron on the pavement, soot over the holes, cracks running on from them, and the small holes that came before the large ones."""
    for x, y, r, h, n in ((2.5, -.75, 1.05, .6, 14), (4.3, -1.15, 1.0, .46, 11), (12.4, -.8, .8, .42, 9), (15.9, -.7, .75, .4, 9), (17.3, -.4, .5, .25, 4)):
        ruins.rubble(m, x, y, .1, r, h, n, .26, "oldbrick", "#a89c90", "cement")
    bricks(m), plates(m), steel(m, wall)
    for x, z, r in CRATERS:
        a = m.rnd(-.5, .8)
        for way in (a, a + math.pi):
            u, v = x + r * 1.75 * math.cos(way), z + r * 1.75 * math.sin(way)
            if wall.ok(u, v, 1.5) and sound(u, v, .5):
                military.cracks(m, u, v, r * .9, y=-.006)
    for x, z in ((4.25, 5.2), (11.2, 5.3), (14.3, 6.9), (4., 9.2), (9.6, 9.3), (13.6, 9.6)):
        military.bullets(m, x, z, .8, .5, 1, y=-.008)


def sound(x, z, r):
    """Whether a mark so large at x, z lies on the wall and not over an opening."""
    return r < x < 18 - r and not any(a - r < x < c + r and b - r < z < d + r for a, b, c, d in OPEN)


def bricks(m):
    """Single bricks, whole and broken, as far as they rolled."""
    for _ in range(64):
        x, y = m.rnd(.3, 17.6), -abs(m.dice.normal(0, .85)) - .1
        if abs(x - 9) < 1.2 or y < -2.1:
            continue
        with m.at(x, y, .125, turn=m.rnd(0, 360), tip=m.rnd(-12, 12)):
            blocks(m, "oldbrick", [(-m.rnd(.05, .12), -.055, 0)], [(m.rnd(.03, .12), .055, .075)], "klrft", m.pick(("#c9a796", "#a87f6e", "#d9cfc4")), .1)


def plates(m):
    """Flakes of render, cream side up or grey side up."""
    for _ in range(30):
        x, y, r = m.rnd(.4, 17.5), -abs(m.dice.normal(0, .7)) - .15, m.rnd(.07, .26)
        if abs(x - 9) < 1.1 or y < -2.:
            continue
        a = np.sort(m.dice.uniform(0, 2 * math.pi, 6))
        with m.at(x, y, .128, turn=m.rnd(0, 360), tip=m.rnd(-9, 9)):
            slab_piece(m, np.stack([r * np.cos(a), r * np.sin(a)], -1) * m.rnd(.7, 1.1), .03, .028, m.pick(("#e7dab0", "#e7dab0", "#cf8c78", DUST)))


def steel(m, wall):
    """Bars that stick out of the holes, bent the way the shells went."""
    for cx, cz, r in CRATERS[1:7]:
        for a in m.dice.uniform(0, 2 * math.pi, 4):
            way = np.array([math.cos(a), 0, math.sin(a)])
            out = next((s for s in np.arange(.3, 1.5, .03) if wall.ok(cx + way[0] * r * s, cz + way[2] * r * s, .9)), None)
            if out and sound(cx + way[0] * r * out, cz + way[2] * r * out, .05):
                p = np.array([cx, .2, cz]) + way * r * (out + .05)
                inward = -way * r * m.rnd(.2, .45)
                tube(m, "iron", _bent([p, p + inward * .6, p + inward + (0, m.rnd(-.35, .3), m.rnd(-.25, .05))], 6), .009, 5, tint=RUSTY)
