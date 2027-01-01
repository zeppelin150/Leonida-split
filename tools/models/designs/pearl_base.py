"""What the pearl divers' houses stand on: posts that go down into ground, mud or sea, the floor over the work place, the stair, and the low
platform of planks on which the oysters are opened. The same house stands on dry sand and over the shallows, so everything below rests on that platform.

Measures as in kit_rosa_shore.py: the floor at 2.5, the porch along the front, the stair down from x -3.5. People stand at the tables at (-1.9, -1) and (2.2, .9)
and on the porch between x -2.6 and 2.6.
"""
import math

import numpy as np

from parts import arcades, docks, fittings, porch, wear
from parts.fittings import hang
from shop.solids import beam, post, rod, tube

FLOOR, FRONT, EDGE, BACK, LOW = 2.5, 3., 4.7, -4.6, -3.          # the floor, the front wall, the porch's edge, the back wall, and how far down the posts go
SIDE, STAIR, GROUND = 4.2, -3.5, .03                             # half the house's width; the middle of the stair; the top of the planks under the house
ACROSS, DEEP = (-4.1, -1.37, 1.37, 4.1), (-4.48, -.75, 4.5)
UNDER = FLOOR - .385                                             # the underside of the bearers: nothing below hangs higher


def stand(m, wood="bare", r=.105, tint=None, mended=(), square=(), braces=(("back", 0), ("back", 2), ("left", 0), ("right", 1))):
    """Posts, bearers, joists and the floor seen from below. mended are posts (column, row) with a splint lashed on, square those that are sawn timber.
    braces are (side, bay) of the long planks nailed across."""
    for i, x in enumerate(ACROSS):
        for j, y in enumerate(DEEP):
            if (i, j) in square:
                post(m, wood, x, y, LOW, UNDER, .17, bevel=.012, tint=tint, vary=.1)
            else:
                docks.pile(m, x, y, LOW, UNDER, r * m.rnd(.92, 1.1), band=False, plain=True, tint=tint, stuff=wood)
            docks.growth(m, x, y, .115, -.42, .8, plain=True)
            if (i, j) in mended:
                splint(m, x, y)
    for y in DEEP:
        beam(m, wood, (-4.36, y, FLOOR - .285), (4.36, y, FLOOR - .285), .13, .2, bevel=.008, cut=3., tint=tint, vary=.08)
    bays = np.linspace(-4.1, 4.1, 12)
    for x in bays:
        beam(m, wood, (x, -4.68, FLOOR - .11), (x, 4.66, FLOOR - .11), .065, .15, bevel=0, cut=3., hide="t", tint=tint, vary=.12)
    lid(m, wood, bays - .0325, bays + .0325, -4.68, -4.58, FLOOR - .0352, tint)                     # their ends stand out at the back
    arcades.boarded(m, -4.19, -4.59, 4.19, FRONT - .05, FLOOR - .057, None, .24, "dock", "x")       # lower than any board of a deck or a wall's foot
    for side, bay in braces:
        brace(m, side, bay)


def lid(m, stuff, left, right, y0, y1, z, tint=None):
    """Level faces that look up, each from left to right and from y0 to y1."""
    m.quads(stuff, [[(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)] for a, b in zip(left, right)], tint=tint)


def splint(m, x, y):
    """A post that has rotted at the foot, with another one lashed to it."""
    dx = -math.copysign(.19, x)
    rod(m, "bare", (x + dx, y + .03, LOW), (x + dx * .95, y, 1.5), .075, 7, tint="silver", vary=.06)
    for z in (.45, 1.2):
        with m.at(x + dx * .5, y):
            tube(m, "rope", [(.2 * math.cos(a), .125 * math.sin(a), z + a * .012) for a in np.linspace(0, 6 * math.pi, 31)], .014, 4)


def brace(m, side, bay):
    """A long plank nailed across one bay of a side, from the head of one post to the knee of the next."""
    if side == "back":
        a, b = (ACROSS[bay], DEEP[0] - .13, 1.95), (ACROSS[bay + 1], DEEP[0] - .13, .5)
    else:
        x = ACROSS[0] - .13 if side == "left" else ACROSS[3] + .13
        a, b = (x, DEEP[bay], 1.95), (x, DEEP[bay + 1], .5)
    beam(m, "dock", a, b, .035, .16, up=(0, 0, 1), bevel=.004, cut=3., vary=.1)


def porch_floor(m, x0=-4.3, x1=4.3, y0=FRONT - .05, y1=EDGE, run="y", tint=None, age=.7, wide=.22, rim=None):
    """The boards one walks on, over the joists, and the board along their edge."""
    porch.deck(m, x0, y0, x1, y1, FLOOR, run, tint=tint, wide=wide, joists=False, age=age)
    for a, b in (((x0 + .03, y1 - .035), (x1 - .03, y1 - .035)), ((x0 + .03, y0), (x0 + .03, y1 - .06)), ((x1 - .03, y0), (x1 - .03, y1 - .06))):
        beam(m, "paint" if rim else "dock", (*a, FLOOR - .115), (*b, FLOOR - .115), .035, .15, bevel=.004, cut=2.4, tint=rim, vary=.06)


def door_mat(m, x, y, w=.74, d=.45):
    """A mat on the porch, with an underside for those who look up at it through the joints of the boards."""
    fittings.door_mat(m, x, y, FLOOR)
    m.quads("rubber", [[(x - w / 2, y - d / 2, FLOOR), (x - w / 2, y + d / 2, FLOOR), (x + w / 2, y + d / 2, FLOOR), (x + w / 2, y - d / 2, FLOOR)]], tint="umber")


def platform(m, x0=-4.28, x1=4.28, y0=-4.4, y1=2.5, run="x", tint="#fff1da", wide=.22):
    """Planks laid over whatever is down there, sand, mud or water, to work on. Water and mud have been carried over them, most of it round the tables."""
    arcades.boarded(m, x0, y0, x1, y1, GROUND, tint, wide, "dock", run, up=True)
    for kind, x, y, w, h in (("mud", -1.9, -.9, 1.9, .9), ("mud", 2.2, .8, 1.9, .9), ("blot", m.rnd(-.6, .8), m.rnd(-2., 1.), 1.5, 1.2), ("moss", x0 + .5, m.rnd(-3., 0), .9, 2.2),
                             ("moss", x1 - .5, m.rnd(-3., 0), .9, 2.2), ("mud", STAIR + .3, y1 - .6, 1.2, 1.1), ("blot", m.rnd(-3., 2.8), -3.6, 1.6, 1.3)):
        wear.stain(m, kind, x, y, w, h, m.rnd(.4, .65), GROUND + .002, flat=True)
    for (ax, ay), (bx, by) in zip(((x0, y1), (x1, y1), (x1, y0), (x0, y0)), ((x1, y1), (x1, y0), (x0, y0), (x0, y1))):
        beam(m, "dock", (ax, ay, GROUND - .1), (bx, by, GROUND - .1), .05, .19, bevel=.004, cut=3., tint="silver", vary=.08)


def stair(m, tint=None, going=.2, wide=.95, risers=None, hand="poles", rails=None):
    """The flight from the porch down to the front, a couple of treads longer than needed for ground that falls away. risers: paints for the edges of the
    treads, by turns. hand: poles, rope or None."""
    n = math.ceil(FLOOR / .23)
    rise, far = FLOOR / n, n + 2
    with m.at(STAIR, EDGE):
        for s in (-1, 1):
            x = s * (wide / 2 - .03)
            beam(m, "dock", (x, -.02, FLOOR - .13), (x, far * going, FLOOR - .13 - far * rise), .05, .2, bevel=.004, cut=2., tint=tint, vary=.08)
        for k in range(1, far):
            z, slip = FLOOR - k * rise, m.dice.normal(0, .006, 2)
            beam(m, "dock", (-wide / 2 - .03, k * going - .05 + slip[0], z - .02), (wide / 2 + .03, k * going - .05 + slip[1], z - .02), .24, .04, bevel=.005, cut=2., tint=tint, vary=.14)
            if risers and k < n + 1:
                _edge_paint(m, wide / 2 + .02, k * going + .071 + slip, z, risers[k % len(risers)])
        if hand:
            _banister(m, wide, n * going, hand, rails or tint)


def _edge_paint(m, half, ys, z, paint):
    """The paint on the front edge of a tread, a hair before it and closed above and below. ys: where that edge runs on the left and on the right."""
    (a, b), low, top, deep = ys, z - .0345, z - .0055, .003
    m.quads("paint", [[(half, b, low), (-half, a, low), (-half, a, top), (half, b, top)], [(half, b, top), (-half, a, top), (-half, a - deep, top), (half, b - deep, top)],
                      [(half, b - deep, low), (-half, a - deep, low), (-half, a, low), (half, b, low)]], tint=paint, vary=.1)


def _banister(m, wide, long, hand, tint):
    """A pole up each side of the stair, on posts of its own, or a rope."""
    for s in (-1, 1):
        x = s * (wide / 2 + .05)
        for y, z0, z1 in ((.06, FLOOR - .3, FLOOR + 1.), (long - .06, -.5, 1.02), (long * .5, FLOOR * .5 - .28, FLOOR * .5 + .95)):
            beam(m, "bare", (x, y, z0), (x, y + m.rnd(-.02, .02), z1), .065, .065, up=(0, 1, 0), bevel=.005, cut=3., tint=tint, vary=.08)
        a, b = (x, .0, FLOOR + .93), (x, long + .02, .95)
        if hand == "rope":
            tube(m, "rope", hang(a, b, .1, 8), .02, 5)
        else:
            rod(m, "bare", a, b, .032, 7, tint=tint, vary=.06)


# railings ---------------------------------------------------------------------------------------------------------

def rails(m, kind, runs=None, **look):
    """The railing round the porch, open where the stair is. runs are (a, b) as x, y."""
    for a, b in runs or (((STAIR + .55, EDGE - .1), (4.18, EDGE - .1)), ((-4.18, EDGE - .1), (STAIR - .55, EDGE - .1)), ((-4.18, FRONT + .03), (-4.18, EDGE - .14)),
                         ((4.18, EDGE - .14), (4.18, FRONT + .03))):
        KINDS[kind](m, np.array(a, float), np.array(b, float), **look)


def _stakes(m, a, b, gap=1.35, tint=None, high=.98, wide=.07, stuff="bare"):
    """Uprights from a to b; gives back where they stand."""
    spots = [a + (b - a) * t for t in np.linspace(0, 1, max(1, round(math.dist(a, b) / gap)) + 1)]
    for x, y in spots:
        if _taken(m, x, y):                       # two runs share the post at their corner
            continue
        beam(m, stuff, (x, y, FLOOR - .2), (x + m.rnd(-.01, .01), y, FLOOR + high), wide, wide, up=(0, 1, 0), bevel=.005, cut=3., tint=tint, vary=.08)
    return spots


def _taken(m, x, y):
    """Whether this house already has a post of a railing at this place; if not, it has now."""
    at = m.turned @ np.array([x, y, 0.]) + m.moved
    old = vars(m).setdefault("stakes", [])
    if any(math.dist(at, p) < .055 for p in old):
        return True
    old.append(at)
    return False


def poles(m, a, b, tint=None, heights=(.48, .93)):
    """Round poles nailed to uprights."""
    _stakes(m, a, b, tint=tint)
    for z in heights:
        rod(m, "bare", (*a, FLOOR + z), (*b, FLOOR + z + m.rnd(-.02, .02)), .034, 7, tint=tint, vary=.08)


def boards(m, a, b, tints=(None,), heights=(.22, .55, .9), high=.15):
    """Level boards from several other things."""
    _stakes(m, a, b, tint="silver")
    for k, z in enumerate(heights):
        tint = tints[k % len(tints)]
        beam(m, "paint" if tint else "bare", (*a, FLOOR + z), (*b, FLOOR + z + m.rnd(-.015, .015)), .025, high, bevel=.003, cut=1.6, tint=tint, vary=.1)


def sticks(m, a, b, tint=None, tints=(None,), gap=.15):
    """Driftwood and laths side by side, no two as long."""
    _stakes(m, a, b, 2.2, tint)
    for z in (.18, .84):
        beam(m, "bare", (*a, FLOOR + z), (*b, FLOOR + z), .035, .07, bevel=.003, cut=3., tint=tint, vary=.06)
    way = (b - a) / max(math.dist(a, b), 1e-6)
    out = np.array([way[1], -way[0]]) * .03
    for s in np.arange(.1, math.dist(a, b) - .05, gap):
        x, y = a + way * s + out
        lean, paint = m.rnd(-.03, .03), m.pick(tints)
        beam(m, "paint" if paint else "bare", (x, y, FLOOR + m.rnd(.04, .1)), (x + way[0] * lean, y + way[1] * lean, FLOOR + m.rnd(.9, 1.08)), .055, .02, up=(-way[1], way[0], 0), bevel=0, cut=3., tint=paint, vary=.14)


def netted(m, a, b, tint=None, net="#8fae9c"):
    """A pole along the top and old fishing net laced under it."""
    poles(m, a, b, tint, (.1, .93))
    n = max(3, round(math.dist(a, b) / .35))
    s, t = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(.92, .1, 4))
    way = np.array([(b - a)[1], -(b - a)[0]]) / max(math.dist(a, b), 1e-6)
    sag = .05 * np.sin(s * n * 1.9) * np.sin(t * 3.)
    p = np.stack([a[0] + (b - a)[0] * s + way[0] * sag, a[1] + (b - a)[1] * s + way[1] * sag, FLOOR + t - .03 * np.abs(np.sin(s * n))], -1)
    m.grid("net", p[::-1], None, np.stack([s * math.dist(a, b), t], -1)[::-1] * 1.4, tint=net)


def crossed(m, a, b, tint="white", top=None):
    """Painted crosses between posts: the one railing here that a carpenter made."""
    spots = _stakes(m, a, b, 1.15, tint, .95, .08, "gloss")
    for p, q in zip(spots, spots[1:]):
        beam(m, "gloss", (*p, FLOOR + .14), (*q, FLOOR + .84), .03, .045, bevel=0, cut=3., tint=tint, vary=.03)
        beam(m, "gloss", (*p, FLOOR + .84), (*q, FLOOR + .14), .026, .045, bevel=0, cut=3., tint=tint, vary=.03)
    for z, t, w in ((.11, .05, .05), (.93, .05, .1)):
        beam(m, "gloss", (*a, FLOOR + z), (*b, FLOOR + z), w, t, bevel=.006, cut=2.4, tint=top or tint)


def roped(m, a, b, tint=None, lines=(.35, .64, .93)):
    """Rope between stakes, with a float here and there to keep a child's eye on it."""
    spots = _stakes(m, a, b, 1.25, tint, 1.02, .085)
    for p, q in zip(spots, spots[1:]):
        for z in lines:
            tube(m, "rope", hang((*p, FLOOR + z), (*q, FLOOR + z), .05, 5), .016, 5, end="none")


KINDS = dict(poles=poles, boards=boards, sticks=sticks, net=netted, cross=crossed, rope=roped)
