"""The Southernmost-ish house: a pastel Queen Anne of painted brick, with a pointed tower at one corner, gables and dormers on all sides and an iron
walk on top from which one can nearly see the end of the road. Its plan and its porches are in lm_houses1_queen_porch.py, the roofs' tin in
lm_houses1_tin.py, the garden in lm_houses1_queen_garden.py."""
import math

import numpy as np

from parts import cloth, fittings, gardens, rooftop, walls
from parts.mouldings import consoles, course, dentils, moulding
from parts.windows import cooler
from shop import letters
from shop.order import model
from shop.solids import beam, floor, lathe, panel, plate, rod

from .lm_houses1_openings import Arched
from .lm_houses1_queen_back import back
from .lm_houses1_queen_garden import garden
from .lm_houses1_queen_porch import (BACK, BRICK, BUFF, CREAM, DOOR, EAVE, FLOOR, FRONT, HIGH, LOW, OXBLOOD, PEACH, REST, TEAL, TIN, TOWER, TX, TY, UPPER, X0, X1,
                                     fine_brick, globe, octagon, porches)
from .lm_houses1_things import cheap, step_rail
from .lm_houses1_tin import dormer, gable, hipped, spire, sunrise

BELT, OVER, STEEP = 4.68, .46, .8                               # where the red belt runs, how far the eaves hang over, how steep the main roof is
BAY, BUMP = (-5., -1.2), .55                                    # the two bays at the sides: from where to where, and how far they stand out
TOP = 10.9                                                      # where the tower's roof starts


@model("cayo_southernmost_ish_house", dirt=.3, soil=.4)
def southernmost(m, n):
    """Kept as a guest house: washed every spring, but the sun has had the colours, and a towel always hangs over the rail upstairs."""
    body(m)
    tower(m)
    roof(m)
    porches(m)
    entrance(m)
    back(m)
    garden(m)
    fine_brick(m)


# walls --------------------------------------------------------------------------------------------------------

def window(m, w=.95, h=1.95, brick=PEACH, extra=None, plain=False, room=("sheer", "drapes", "gap", "halfblind", "shade")):
    """A sash under a flat arch, turquoise round it, with a painted hood."""
    return Arched(w, h, "sash", rise=.16, wall=(BRICK, brick), rim=TEAL, key=False, room=m.pick(room), extra=extra or hood, age=.15, steps=8, plain=plain)


def hood(m, u, high=.15, out=.06):
    """A raised band over an arch with an ear at each end and a keystone."""
    inner, outer, x = u.line(.055), u.line(.055 + high), u.w / 2 + .055
    z = u.spring - .13
    shape = np.concatenate([outer, [(-x - high - .04, u.spring), (-x - high - .04, z), (-x, z)], inner[::-1], [(x, z), (x + high + .04, z), (x + high + .04, u.spring)]])
    plate(m, "gloss", shape, out, y=-out, back=False, limit=45, tint=TEAL, vary=.03)
    top = u.h + .055
    plate(m, "gloss", [(-.06, top - .05), (.06, top - .05), (.095, top + high + .05), (-.095, top + high + .05)], out + .03, y=-out - .03, back=False, tint=CREAM)


def side(m, a, b, low=(), high=(), foot=-.6):
    """One face of the house: a cream foot, peach brick up to the red belt, buff brick above it. low and high list what opens on the two floors."""
    long = math.dist(a, b)
    low, high = ([(x, z, u(m) if callable(u) else u) for x, z, u in things] for things in (low, high))
    with m.along(a, b):
        panel(m, "ashlar", [(0, foot), (long, foot), (long, FLOOR - .12), (0, FLOOR - .12)], cut=1.2, tint=CREAM)
        for paint, z0, z1, things in ((PEACH, FLOOR - .12, BELT, low), (BUFF, BELT, EAVE - .36, high)):
            walls.render(m, walls.slab(long, z1 - z0, z0), [u.hole(x, z) for x, z, u in things], tint=paint, stuff=BRICK, age=.12)
            for x, z, u in things:
                with m.at(x, 0, z):
                    u.draw(m)


def body(m):
    """The five faces that show, two of them with a bay, and the mouldings that run round them all."""
    a = 4.5
    side(m, (a, FRONT), (X0, FRONT), below(a - 2.55, a + 3., a + 5.5) + [(a - DOOR, FLOOR + .02, front_door())],
         above(a - 2.5, a + 5.5) + [(a - DOOR, UPPER + .02, french(1.1, 2.5, BUFF, "lamp")), (a + 3., UPPER + .55, window(m, .95, 1.85, BUFF, extra=cooled))])
    side(m, (X0, BACK), (X1, BACK), below(6.2, 10.5) + [(8.4, FLOOR + .02, french(.95, 2.3, room="kitchen"))], above(1.5, 3.4, 9.9) + [(7.4, UPPER + .02, french(1.1, 2.5, BUFF, "lamp"))])
    (b0, b1), twins = BAY, (1.15, 2.65)
    left = [(X0, FRONT), (X0, b1), (X0 - BUMP, b1), (X0 - BUMP, b0), (X0, b0), (X0, BACK)]
    for (p, q), at in zip(zip(left, left[1:]), ((1.4,), (), twins, (), ())):
        side(m, p, q, below(*at), above(*at))
    right = [(X1, BACK), (X1, b0), (X1 + BUMP, b0), (X1 + BUMP, b1), (X1, b1), (X1, 1.15)]
    for k, (p, q) in enumerate(zip(right, right[1:])):
        last, at = k == 4, twins if k == 2 else ()
        side(m, p, q, [(1.2, FLOOR + .02, french(.95, 2.45))] if last else below(*at), above(.75) if last else above(*at))
    _round_about(m)


def below(*at):
    """Windows of the ground floor, for side()."""
    return [(x, FLOOR + .55, window) for x in at]


def above(*at):
    """Windows upstairs, a hand lower and too far up for their small edges to show."""
    return [(x, UPPER + .55, lambda m: window(m, .95, 1.85, BUFF, plain=True)) for x in at]


def french(w, h, brick=PEACH, room="home"):
    """A glazed pair of doors onto a porch."""
    return Arched(w, h, "french", rise=.16, wall=(BRICK, brick), rim=TEAL, key=False, sill=0, room=room, extra=hood, steps=8)


def _round_about(m):
    """What runs round the walls: a water table, the red belt, and under the eaves a cream board, teeth and brackets."""
    b0, b1 = BAY
    left = [(X1, BACK), (X1, b0), (X1 + BUMP, b0), (X1 + BUMP, b1), (X1, b1), (X1, 1.12)]
    right = [(X0, FRONT), (X0, b1), (X0 - BUMP, b1), (X0 - BUMP, b0), (X0, b0), (X0, BACK), (X1, BACK)]
    line = right + left[1:]
    moulding(m, line, "sill", FLOOR - .16, .13, .08, stuff="gloss", tint=CREAM, steps=1)
    course(m, line, BELT - .02, .2, .05, "band", stuff=BRICK, tint=OXBLOOD, age=.1)
    moulding(m, line, "string", BELT + .18, .09, .07, stuff="gloss", tint=CREAM, steps=1)
    whole = [(4.5, HIGH), (X0, HIGH)] + line[1:]
    z = EAVE - .36
    moulding(m, whole, "band", z - .3, .3, .03, stuff="gloss", tint=CREAM, steps=1)
    moulding(m, whole, "cornice", z, .36, .42, stuff="gloss", tint=TEAL, steps=1, ends=True)
    dentils(m, whole, z + .12, .08, .09, .075, .05, .11, stuff="gloss", tint=CREAM)
    consoles(m, whole, z + .19, 1.35, w=.12, h=.34, out=.32, y=.002, stuff="gloss", tint=TEAL)          # a hair into the wall, clear of the cornice's own back


def cooled(m, u):
    """The one guest who couldn't sleep: an air conditioner in the lower sash."""
    hood(m, u)
    cooler(m, u)


def front_door():
    """Two dark red leaves under a wide flat arch."""
    return Arched(1.7, 2.62, "door", rise=.42, wall=(BRICK, PEACH), frame=OXBLOOD, rim=TEAL, sill=0, key=False, room="lamp", extra=stained, steps=12)


def stained(m, u):
    """The hood of the front door, and the coloured panes in the light over it."""
    hood(m, u)
    half, high, a = u.w / 2 - .07, u.h - u.spring, np.radians(np.linspace(0, 180, 6))
    for k, paint in enumerate(("#a8342c", "#cf9630", "#2f7f6d", "#cf9630", "#a8342c")):
        s = np.linspace(a[k] + .06, a[k + 1] - .06, 4)
        net = np.array([np.stack([half * far * np.cos(s), 0 * s + .1, u.spring + .03 + high * far * .9 * np.sin(s)], -1) for far in (.95, .56)])
        m.grid("bottleglass", net, np.broadcast_to((0., -1, 0), net.shape), net[..., (0, 2)], tint=paint)


# tower --------------------------------------------------------------------------------------------------------

def tower(m):
    """Eight sides of peach brick from the porch floor to a bracketed eave, windows on three floors of it, and a red point with white ribs."""
    c = octagon(TOWER)
    rows = {0: (1.5, 2., (0, 1, 2, 3, 7)), 1: (5.58, 1.7, (0, 1, 2, 3, 7)), 2: (8.82, 1.3, (0, 1, 2, 3, 6, 7))}
    for k in range(8):
        a, b = c[k - 1], c[k]
        long, low = math.dist(a, b), FLOOR - .1
        things = [(z, window(m, .62, h, plain=row > 0)) for row, (z, h, faces) in rows.items() if k in faces]
        with m.along(a, b):
            walls.render(m, walls.slab(long, TOP - low, low), [u.hole(long / 2, z) for z, u in things], tint=PEACH, stuff=BRICK, age=.1)
            for z, u in things:
                with m.at(long / 2, 0, z):
                    u.draw(m)
    _crown(m, [tuple(p) for p in c])


def _crown(m, ring):
    """The bands round the tower, and its eave and point."""
    for z, h, out, kind, paint in ((7.78, .2, .05, "band", OXBLOOD), (8.55, .14, .08, "string", TEAL), (TOP - .62, .1, .05, "string", CREAM), (TOP - .5, .26, .03, "band", TEAL)):
        moulding(m, ring, kind, z, h, out, True, stuff="gloss", tint=paint, steps=1, joint=0)
    moulding(m, ring, "cornice", TOP - .25, .27, .34, True, stuff="gloss", tint=TEAL, steps=1, joint=0)
    consoles(m, ring, TOP - .12, .62, True, w=.09, h=.3, out=.26, y=0, stuff="gloss", tint=CREAM)
    with m.at(TX, TY, TOP):
        spire(m, TIN, TOWER, 3.1)
        edge, under = ([(x - TX, y - TY) for x, y in octagon(TOWER + far)] for far in (.42, .44))
        floor(m, "gloss", under, -.05, flip=True, tint=TEAL)
        moulding(m, edge, "band", -.08, .1, .025, True, stuff="gloss", tint=TEAL, steps=1, joint=0)


# roof ---------------------------------------------------------------------------------------------------------

def roof(m):
    """A red hill with a flat top, gables over the porch and the bays, dormers between them, and on top the iron walk."""
    lo, hi = (X0 - OVER, BACK - OVER), (X1 + OVER, HIGH + OVER)
    t = hipped(m, TIN, lo, hi, EAVE, 3.75, 3.75 * STEEP)
    attic = lambda w=.8, h=1.05: Arched(w, h, "sash", wall=(BRICK, BUFF), rim=TEAL, key=False, room="dark", plain=True)
    with m.at(-4.2, hi[1], EAVE, turn=180):
        gable(m, TIN, 2.6, 2.55, .42, STEEP, window=attic(), sill=.42)
    for s in (-1, 1):
        with m.at(lo[0] if s < 0 else hi[0], sum(BAY) / 2, EAVE, turn=90 * s):
            gable(m, TIN, 2.3, 2.3, .62, STEEP, window=attic(.7, .95), sill=.4)
    for x, y, turn, back_ in ((1.15, hi[1], 180, 1.), (lo[0], .26, -90, .95), (-1., lo[1], 0, .95)):
        way = np.array([math.sin(math.radians(turn)), -math.cos(math.radians(turn))])          # the way it looks
        with m.at(*(np.array([x, y]) - way * back_), EAVE + STEEP * back_, turn=turn):
            pane = lambda: Arched(.6, 1.08, "sash", rise=.01, wall=("gloss", TEAL), rim=None, sill=0, key=False, room=m.pick(("sheer", "halfblind")), plain=True)
            dormer(m, TIN, 1.66, 1.42, STEEP, [(-.35, .08, pane()), (.35, .08, pane())], .78, crown=lambda q: sunrise(q, CREAM))
    _eaves(m, lo, hi)
    for x, y, w, d, h in ((3.1, -.9, .8, .6, 3.3), (-5.2, -5.2 + .9, .6, .5, 3.2)):
        with m.at(x, y, EAVE + .8):
            rooftop.chimney(m, w, d, h, kind="pots", stuff=BRICK, tint=CREAM if x > 0 else PEACH)
    _walk(m, t)


def _eaves(m, lo, hi):
    """The gutter board round the main roof and the boards under it."""
    line = [(hi[0], lo[1]), (hi[0], TY - 1.6), (hi[0], hi[1]), (lo[0], hi[1]), (lo[0], lo[1]), (hi[0], lo[1])]
    for a, b in zip(line, line[1:]):
        if a[1] < 0 or a[0] < 0 or b[0] < 0:
            beam(m, "gloss", (*a, EAVE - .06), (*b, EAVE - .06), .05, .13, bevel=.006, cut=2.5, tint=TEAL)
    deep = OVER + .08
    for a, b, c, d in ((lo[0], lo[1], hi[0], lo[1] + deep), (lo[0], hi[1] - deep, hi[0], hi[1]), (lo[0], lo[1], lo[0] + deep, hi[1]), (hi[0] - deep, lo[1], hi[0], 1.2)):
        floor(m, "paint", [(a, b), (c, b), (c, d), (a, d)], EAVE - .03 - .002 * (c - a > 5), cut=3., flip=True, tint=CREAM)


def _walk(m, t):
    """The flat top: a tin floor, an iron rail with a spike on every post, a hatch, and a telescope for guests who paid for the view."""
    z = t[0][2]
    floor(m, "seam", [p[:2] for p in t], z + .01, tint=TIN.roof)
    for a, b in zip(t, t[1:] + t[:1]):
        beam(m, "gloss", (*a[:2], z + .02), (*b[:2], z + .02), .16, .12, bevel=.01, tint=CREAM)
        step_rail(m, (*a[:2], z + .06), (*b[:2], z + .06), .88, .2)
    with m.at(-2.6, -.9, z + .012):
        rooftop.hatch(m, .8, .8, on="seam", tint=CREAM)
    with m.at(.9, -.4, z + .01, turn=30):
        telescope(m)


def telescope(m):
    """A brass seaside telescope on a cast pillar."""
    lathe(m, "iron", [(.17, 0), (.17, .03), (.06, .08), (.045, .5), (.05, .95), (.03, 1.0)], seg=10, tint=TEAL)
    a, b = np.array([0, -.22, 1.02]), np.array([0, .34, 1.14])
    rod(m, "brass", a, b, .06, 10, tint="gold")
    rod(m, "brass", b, b + (b - a) * .22, .078, 10, tint="gold")
    rod(m, "iron", a - (b - a) * .12, a, .035, 8, tint="black")


# at the door -----------------------------------------------------------------------------------------------------

def entrance(m):
    """Lanterns, a bell, a mat, and the things guests leave on a porch."""
    with m.along((4.5, FRONT), (X0, FRONT)):
        for x in (4.5 - DOOR - 1.35, 4.5 - DOOR + 1.35):
            fittings.coach_lantern(m, x, 0, FLOOR + 1.9, high=.36, tint="black")
        fittings.doorbell(m, 4.5 - DOOR + 1.08, 0, FLOOR + 1.2)
        fittings.door_mat(m, 4.5 - DOOR, -.52, FLOOR + .002, 1.15, .62, tint="#c2a878")
        with m.at(4.5 - DOOR, -.52, FLOOR + .0285, tip=-90):
            letters.flat(m, "paint", [("cream", letters.lay("WELCOME-ISH", "stencil", fit=(.86, .15), fine=.04))], 0)
    for x, z in ((-3., 3.73), (-2.8, 7.73)):
        fittings.ceiling_fan(m, x, 3.05 if z < 5 else 2.55, z, .32, .62, tint="white", wood="varnish")
    for x, y, z in ((7.02, 4.12, 3.74), (-5.9, 2.95, 3.74), (1.9, 2.5, 7.74), (-5.9, 2.5, 7.74)):
        globe(m, x, y, z)
    for x in (-2.95, -5.6, 2.35):
        gardens.hanging_basket(m, x, LOW - .02, 3.62, "fern", .36, .42, plain=True)
    for x, paint, second in ((-3.5, "coral", "white"), (-2.2, "butter", "teal")):
        cloth.towel(m, x, HIGH, UPPER + .9, front=m.rnd(.45, .62), tint=paint, second=second, r=.05)
    for x, kind in ((REST[0] + .02, "sun"), (REST[1] - .02, "conch")):
        with m.at(x, LOW + .16, 0, turn=180):
            cloth.flag(m, 0, 0, 3.05, kind, .62, 1.1)
    for x, y, z, turn, name in ((-5.6, 2.3, FLOOR, 160, "rocker"), (-3.4, 2.2, FLOOR, 200, "rocker"), (-2.6, 2.3, UPPER, 190, "chair_white"), (1.9, 2.3, FLOOR, 170, "chair_white")):
        cheap(m, name, x, y, z, turn)
