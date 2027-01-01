"""The water's edge: piles with the sea's mark on them, braces, plank walks, piers, floating docks, seawalls, ladders, boat lifts.

The sea is at z = 0 unless water= says otherwise. Ropes, fenders, traps and boxes are in marine_more.py, and finished decks for houses in porch.py.
"""
from contextlib import contextmanager

import numpy as np

from shop.mesh import Pile, unit
from shop.outline import oblong
from shop.solids import beam, box, lathe, panel, rod, tube

from . import wear
from .fittings import bolts
from .hulls import _keep
from .marine import line, pipe, pod, slab, trim

LOW, HIGH = -.6, .9                 # how far below and above the water the picture atlas_tide reaches
TIMBER = ("dock", "dock", "bare")
IRON = "#a08478"                     # old bolts and straps: rust gone brown


# what the sea leaves ------------------------------------------------------------------------------------------

def growth(m, x=0., y=0., r=.16, water=0., high=HIGH, square=False, rough=.01, plain=False, strength=1., way=None):
    """The tide band round a pile: weed under water, then barnacles, then black slime. It closes on the pile at its head and its foot, so r must be the pile's own.
    144 triangles, plain 48. r is half the width of a square pile.

    way: points (x, y, z) from the foot up, when the pile is not straight. r may be points (z, r) from the foot up, when it is not as thick everywhere.
    """
    light = plain or square
    k = np.linspace(0, 1, 2 if light else 5)
    rows = np.concatenate([[0], k[:-1], [.82, 1]])
    z = (water + LOW + (high - LOW) * rows)[:, None]
    thick, body = _girth(r, z, light, square)
    seg = body.shape[1] - 1
    a, lumps = np.linspace(0, 2 * np.pi, seg + 1) - np.pi / 4, m.dice.uniform(0, rough, (len(k), seg + 1)) * (k[:, None] < .8)
    lumps[:, -1] = lumps[:, 0]
    out = np.concatenate([body[:1] * .9, body[1:-2] + .005 + lumps[:-1], body[-2:-1] + .001, body[-1:] * .9])          # slime is no crust: it lies close
    x, y = (x, y) if way is None else (np.interp(z, *np.transpose(way)[[2, c]]) for c in (0, 1))
    p = np.stack([x + out * np.cos(a), y + out * np.sin(a), np.broadcast_to(z, out.shape)], -1)
    n = None if square else np.broadcast_to(np.stack([np.cos(a), np.sin(a), 0 * a], -1), p.shape)
    u = m.rnd() + np.abs(np.linspace(-1, 1, seg + 1)) * thick[1] * (2. if square else np.pi / 2)        # there and back, so no seam shows
    m.grid("atlas_tide", p, n, np.stack(np.broadcast_arrays(u, .004 + .992 * rows[:, None]), -1), fade=strength)


def _girth(r, z, light, square):
    """How thick a pile is at heights z, and corners round it there: r is half its width, one number or points (z, r) from the foot up."""
    thick = np.interp(z, *np.transpose(r)) if np.ndim(r) else np.full(z.shape, r)
    seg = 8 if light else 12 if thick.max() < .25 else 20
    return thick, thick * (np.where(np.arange(seg + 1) % 2, 1., 2 ** .5) if square else np.full(seg + 1, 1 / np.cos(np.pi / seg)))


def tideline(m, x0=0., x1=3., water=0., high=HIGH, y=0., strength=1., folds=None):
    """The same band along a wall, in the wall's frame, higher in some places than in others. 4 triangles a metre. folds: corners (x, y) the wall runs through."""
    way = _before(np.asarray(folds, float)) if folds is not None else np.column_stack([np.linspace(x0, x1, max(2, int((x1 - x0) / .9) + 1)), np.full(max(2, int((x1 - x0) / .9) + 1), y - .005)])
    k, along = np.array([0, .5, 1.])[:, None], np.append(0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1)))
    knots = np.arange(0, along[-1] + 1.4, 1.3)
    tops = np.interp(along, knots, water + LOW + (high - LOW) * m.dice.uniform(.84, 1.06, len(knots)))
    p = np.stack(np.broadcast_arrays(way[:, 0], way[:, 1], water + LOW + (tops - water - LOW) * k), -1)
    m.grid("atlas_tide", p, None if folds is not None else np.broadcast_to((0., -1, 0), p.shape), np.stack(np.broadcast_arrays(m.rnd() + along / 2.3, .004 + .992 * k), -1), fade=strength)


def _before(way, out=.005):
    """The corners of a folded wall moved a little out of it, square to both folds that meet there."""
    d = unit(np.diff(way, axis=0))
    n = np.stack([d[:, 1], -d[:, 0]], -1)
    a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
    return way + (a + b) * out / np.maximum(1 + (a * b).sum(1), .3)[:, None]


@contextmanager
def weedy(m, water=0., high=HIGH, strength=1.):
    """Whatever is drawn inside gets the same weed, barnacles and slime, level with the sea however it leans: for wrecks, rocks and odd shapes.

        with docks.weedy(m): stone.boulder(m)

    It costs as many triangles again as the thing has between the tides.
    """
    old = {stuff: pile.count for stuff, pile in m.piles.items()}
    yield m
    for stuff in [k for k in m.piles if not k.startswith("atlas_")]:
        p, n, *_, t = m.piles[stuff].whole()
        a, t = np.concatenate([p, n], 1), t[t.min(1) >= old.get(stuff, 0)]
        a, t = _keep(a, t, a[:, 2] - water - LOW)
        a, t = _keep(a, t, water + high - a[:, 2])
        looks = np.abs(a[:, 3:6])[t].mean(1)
        for across, k in ((1, 0), (0, 1)):                                                # faces that look along x take their picture along y
            used, q = np.unique(t[(looks[:, k] >= looks[:, across]) & (looks[:, 2] < .8)], return_inverse=True)
            b, paint = a[used], np.ones((len(used), 4)) * (1, 1, 1, strength)
            uv = np.stack([b[:, across] / 2 + m.rnd(), .004 + .992 * (b[:, 2] - water - LOW) / (high - LOW)], -1)
            m.piles.setdefault("atlas_tide", Pile()).add(b[:, :3] + b[:, 3:6] * .005, b[:, 3:6], uv, paint, q.reshape(-1, 3))


# piles and timbers --------------------------------------------------------------------------------------------

def pile(m, x=0., y=0., z0=-3., z1=2., r=.15, kind="timber", water=0., cap=None, band=True, plain=False, tint=None, stuff=None):
    """A pile with the sea's mark on it. 220 triangles, plain 100, its weed among them, a cap 50 to 70, a rope 310. Kinds: timber (a pole, a little crooked), concrete (round), square, steel. cap: cone, iron, rope."""
    seg = 7 if plain else 10
    way = _shaft(m, kind, x, y, z0, z1, r, water, seg, stuff, tint)
    if band:
        growth(m, x, y, r * 1.02, water, min(HIGH * m.rnd(.86, 1.08), z1 - water), kind == "square", plain=plain, way=way)
    if cap == "rope":
        lashing(m, x, y, z1 - .16, r)
    elif cap:
        rows = [(.8, -.07), (1.1, -.07), (1.1, -.02), (.2, r * .8), (0, r * .84)] if cap == "cone" else [(.8, -.1), (1.04, -.1), (1.06, .006), (0, .02)]
        sides, wide, more = {"timber": (seg, 1., 0.), "square": (4, 2 ** .5, .004)}.get(kind, (seg + 4, 1., .006))                 # as many sides as the shaft has, or its corners look out
        with m.at(x, y, z1, turn=45 * (kind == "square")):
            lathe(m, "plastic" if cap == "cone" else "rust", [(a * r * wide + more * (a > 1), b) for a, b in rows], seg=sides, tint="white" if cap == "cone" else IRON)


def _shaft(m, kind, x, y, z0, z1, r, water, seg, stuff, tint):
    """The pile itself: a pole, a cast post, or a pipe with a painted sleeve over the part that rusts. Gives back the points a pole runs through."""
    wood = m.pick(TIMBER)
    stuff, look = stuff or {"timber": wood, "steel": "rust"}.get(kind, "cement"), dict(tint=tint, vary=.06)
    if kind == "timber":
        bow = m.dice.normal(0, r * .14, 2)
        way = [(x, y, z0), (x + bow[0], y + bow[1], z0 * .4 + z1 * .6), (x, y, z1 - .02), (x, y, z1)]
        tube(m, stuff, way, np.array([1.06, 1., .97, .82]) * r, seg, **look)
        return way
    if kind == "square":
        beam(m, stuff, (x, y, z0), (x, y, z1), r * 2, r * 2, up=(0, 1, 0), bevel=.03, **look)
    else:
        lathe(m, stuff, [(r, z0), (r, water + .9), (r, z1 - .02), (r - .02, z1), (0, z1)], x, y, seg=seg + 4, **look)
    if kind == "steel":
        lathe(m, "steel", [(r + .004, water + .9), (r + .004, z1 - .03)], x, y, seg=seg + 4, tint="charcoal")


def lashing(m, x=0., y=0., z=1., r=.15, turns=4, thick=.014, tint=None):
    """Turns of rope round a pile with the end hanging. 75 triangles a turn."""
    a = np.linspace(0, 2 * np.pi * turns, turns * 9 + 1)
    far, first = r + thick * .8, m.rnd(0, 6)
    p = np.stack([x + far * np.cos(a + first), y + far * np.sin(a + first), z + a / (2 * np.pi) * thick * 2.05], -1)
    out = np.array([np.cos(first), np.sin(first), 0]) * thick
    tube(m, "rope", np.concatenate([[p[0] + out - (0, 0, .3), p[0] + out * 1.5 - (0, 0, .15)], p]), thick, 4, tint=tint)


def bolt(m, p, way, r=.02, plain=False):
    """A washer and nut standing on p, looking along way. 44 triangles, plain 18."""
    if plain:
        bolts(m, [p], way, r * 1.4, "rust", IRON, True)
        return
    p, way = np.asarray(p, float), unit(np.asarray(way, float))
    rod(m, "rust", p, p + way * .006, r * 1.7, 7, tint=IRON)
    rod(m, "rust", p, p + way * .022, r, 6, tint=IRON)


def brace(m, a, b, wide=.2, thick=.05, out=(0, -1, 0), stuff=None, tint=None, plain=False, water=None):
    """A plank bolted across two piles, laid on the side that out looks to. 130 triangles, plain 50. water: how high the sea stands, under which nobody sees a bolt."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), unit(np.asarray(out, float))
    way = unit(b - a)
    beam(m, stuff or m.pick(TIMBER), a - way * m.rnd(.08, .2), b + way * m.rnd(.08, .2), thick, wide, up=np.cross(out, way), bevel=.004 * (not plain), cut=2., vary=.1, tint=tint)
    for p in (a, b):
        if water is None or p[2] > water:
            bolt(m, p + out * thick / 2, out, plain=plain)


def trestle(m, wide=2.4, z=1.1, low=-3., piles=2, r=.14, kind="timber", water=0., tall=(), cross=True, over=.25, plain=False, size=.24):
    """One frame of a pier, across x: piles, a cap under z, crossed braces. 1,000 triangles, plain 450. tall: {number of a pile: how high it runs on up}."""
    xs, tall, hard, end = np.linspace(-wide / 2, wide / 2, piles), dict(tall), kind in ("concrete", "square"), wide / 2 + over + r
    for k, x in enumerate(xs):
        pile(m, x, 0, low, tall.get(k, z - size * hard), r, kind, water, plain=plain)
    if hard:
        _cast_cap(m, end, z, size, r, plain)
        return
    _split_cap(m, xs, end, z - size / 2, size, r, plain)
    for a, b in zip(xs, xs[1:]) if cross and z - water > .7 else ():
        _cross(m, a, b, r + .03, water + .25, z - size - .1, 1 if plain else 2)


def _split_cap(m, xs, end, z, size, r, plain):
    """Two timbers bolted to the piles, one on each side of them."""
    for s in (-1, 1):
        beam(m, m.pick(TIMBER), (-end, s * (r + .035), z), (end, s * (r + .035), z), .07, size, vary=.08)
        for x in xs if not plain else ():
            bolt(m, (x, s * (r + .07), z), (0, s, 0))


def _cast_cap(m, end, z, size, r, plain):
    """A concrete beam over the piles, stained down both sides."""
    beam(m, "cement", (-end, 0, z - size / 2), (end, 0, z - size / 2), r * 2.6, size, bevel=.02)
    for s in (0, 180) if not plain else ():
        with m.at(turn=s):
            for x in np.linspace(-end, end, 4)[1:-1]:
                wear.stain(m, m.pick(("drip", "moss", "blot")), x + m.rnd(-.4, .4), z - .01, m.rnd(.3, .9), size - .03, .9, y=-r * 1.3)


def _cross(m, a, b, y, low, high, count):
    """Braces between the piles at a and b, one on each side, crossing."""
    brace(m, (a, -y, low), (b, -y, high), .16)
    if count > 1:
        brace(m, (b, y, low), (a, y, high), .16, out=(0, 1, 0))


def stilts(m, x0=-4., y0=-3., x1=4., y1=3., z=1.6, low=-5., every=2.6, r=.16, kind="timber", water=0., plain=False):
    """What an over-water house stands on: rows of braced piles and the joists that carry its floor, whose underside is z. 120 triangles a square metre, plain 55."""
    wide, rows = x1 - x0 - 2 * r - .5, np.linspace(y0 + .35, y1 - .35, max(2, round((y1 - y0 - .7) / every) + 1))
    for k, y in enumerate(rows):
        with m.at((x0 + x1) / 2, y):
            trestle(m, wide, z - .2, low, max(2, round(wide / every) + 1), r, kind, water, cross=k % 2 == 0, plain=plain)
    for x in np.linspace(x0 + .05, x1 - .05, max(3, round((x1 - x0) / 1.1) + 1)):
        beam(m, "dock", (x, y0, z - .1), (x, y1, z - .1), .07, .2, cut=3., vary=.08)


def planks(m, x0, y0, x1, y1, z=1.1, wide=.15, gap=.012, thick=.045, age=.6, joists=2, stuff="dock", plain=False, ends=.03):
    """A plank walk: boards across x laid along y, none quite alike, with their nails; some sprung, split or gone. z is the top. 220 triangles a metre, plain 85."""
    step, tones = wide + gap, (None, None, "silver", "grey", None) if age > .2 else (None,)
    for k in range(int((y1 - y0 + gap) / step)):
        y, luck = y0 + step * (k + .5) - gap / 2, m.rnd()
        a, b, lift = x0 + m.rnd(-ends, ends), x1 + m.rnd(-ends, ends), z + m.rnd(-.004, .004)
        kind, tone = "bare" if m.chance(.12) else stuff, m.pick(tones)
        if luck < .012 * age and k > 1:
            continue
        if luck < .035 * age:
            _broken(m, a, b, y, z, wide, thick, kind)
            continue
        sprung = m.rnd(0, .025) * (luck > 1 - .05 * age)
        beam(m, kind, (a, y, lift - thick / 2), (b, y + m.rnd(-.004, .004), lift - thick / 2 + sprung), wide, thick, bevel=.007 * (not plain), cut=9., tint=tone, vary=.1)
        if not plain:
            _nails(m, np.linspace(x0 + .12, x1 - .12, joists), y, lift + .0015, wide)


def _nails(m, xs, y, z, wide, r=.007):
    spots = [(x + m.rnd(-.01, .01), y + s * wide * .28) for x in xs for s in (-1, 1)]
    m.quads("rust", [[(x + u * r, v + w * r, z) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for x, v in spots], tint="charcoal")


def _broken(m, a, b, y, z, wide, thick, kind):
    """A board snapped off: what is left of both ends, with splintered tips."""
    at, w = m.rnd(.3, .6), wide / 2
    for p, q, s in ((a, a + (b - a) * at, 1), (b, b - (b - a) * (.8 - at), -1)):
        tip = [(p, y - w), (q - s * m.rnd(0, .12), y - w), (q + s * .02, y - w * .4), (q - s * .09, y + w * .1), (q + s * m.rnd(0, .1), y + w * .6), (q - s * .1, y + w), (p, y + w)]
        slab(m, kind, tip[::s], z - m.rnd(0, .01), thick, .006, vary=.1)


def pier(m, long=9., wide=2., z=1.1, low=-3., every=3., r=.13, kind="timber", water=0., tall=.85, swag=True, plain=False, age=.6):
    """A plank pier from y = 0 to y = long: trestles, joists, boards, and posts that stand tall above the deck. 850 triangles a metre, plain 490.

    swag hangs rope between the posts; (-1,) only along the left side, when boats lie on the other.
    """
    stops, out, deep, tops = np.linspace(.3, long - .3, max(2, int(round(long / every)) + 1)), wide / 2 + r * .7, .2, []
    for k, y in enumerate(stops):
        high = _posts(m, k, len(stops), z, tall * (kind == "timber"))
        with m.at(0, y):
            trestle(m, out * 2, z - .045 - deep, low, 2, r, kind, water, high, over=.1, plain=plain)
        tops += [((s * 2 - 1) * out, y, h) for s, h in high.items()]
    for x in np.linspace(-wide / 2 + .1, wide / 2 - .1, 2 + (wide >= 2.6) * (1 + int(wide / 4))):
        beam(m, "dock", (x, 0, z - .045 - deep / 2), (x, long, z - .045 - deep / 2), .07, deep, cut=3., bevel=.004 * (not plain))
    planks(m, -wide / 2, 0, wide / 2, long, z, age=age, plain=plain)
    for s in (-1, 1) if swag is True else swag or ():
        _swag(m, sorted((p for p in tops if p[0] * s > 0), key=lambda p: p[1]), s, r)


def _posts(m, k, count, z, tall):
    """Which piles of trestle k run on above the deck, and how high: both at the ends of the pier, one or the other in between."""
    both = k in (0, count - 1)
    return {s: z + tall * m.rnd(.85, 1.1) for s in (0, 1) if tall > 0 and (both or k % 2 == s)}


def _swag(m, posts, s, r):
    """Rope from post to post along one side, a few turns round each."""
    for a, b in zip(posts, posts[1:]):
        line(m, np.subtract(a, (s * r, 0, .18)), np.subtract(b, (s * r, 0, .18)), .016, .1 * (b[1] - a[1]))
    for p in posts:
        lashing(m, p[0], p[1], p[2] - .22, r, 3)


# floating things ----------------------------------------------------------------------------------------------

def floating(m, wide=2., long=6., z=.42, kind="barrels", tint="blue", hoops=(), water=0.):
    """A floating dock: boards on a frame over barrels or foam, a rubber edge round it. hoops: (x, y) of the piles it rides up and down. 3,000 triangles."""
    edge = np.insert(oblong(wide, long), 2, z - .04, 1)
    planks(m, -wide / 2, -long / 2, wide / 2, long / 2, z, age=.3)
    trim(m, "dark", [(-.05, -.2), (.03, -.2), (.03, -.02), (-.05, -.02)], edge, closed=True)
    trim(m, "rubber", [(.03, -.15), (.075, -.13), (.09, -.1), (.075, -.07), (.03, -.05)], edge, closed=True)
    for y in np.arange(-long / 2 + .7, long / 2 - .3, 1.5):
        for x in (-wide / 2 + .36, wide / 2 - .36):
            if kind == "barrels":
                with m.at(x, y, water + .02, tip=90):
                    lathe(m, "plastic", [(0, -.44), (.27, -.44), (.29, -.4), (.29, -.16), (.3, -.14), (.3, .14), (.29, .16), (.29, .4), (.27, .44), (0, .44)], seg=10, tint=tint)
            else:
                box(m, "concrete", (x - .32, y - .7, water - .3), (x + .32, y + .7, z - .22), .03, tint="bone")
    for x, y in hoops:
        tube(m, "zinc", [(x + .25 * np.cos(a), y + .25 * np.sin(a), z + .05) for a in np.linspace(0, 2 * np.pi, 13)], .022, 6, end="none")
        for e in (-.18, .18):
            beam(m, "zinc", (np.sign(x) * (wide / 2 - .15), y + e, z + .03), (x, y + e, z + .05), .05, .05)


def gangway(m, a=(0, 0, 1.3), b=(0, 4, .45), wide=1., high=1., tint="silver"):
    """An aluminium ramp from a down to b: ribbed tread, trussed sides. 610 triangles for four metres."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long, way, up = np.linalg.norm(b - a), unit(b - a), np.array([0, 0, high])
    side, k = unit(np.cross(way, (0, 0, 1))), np.linspace(0, 1, max(3, int(np.linalg.norm(b - a) / 1.1)) + 1)
    for s in (-1, 1):
        p, q = (v + side * s * wide / 2 for v in (a, b))
        pipe(m, [p, p + up, q + up, q], .024, "steel", .12, 6, tint)
        beam(m, "steel", p, q, .05, .12, tint=tint)
        for e, f in zip(k, k[1:]):
            over = min(f, 1 - .13 / long)                                                         # the last ones end before the rail bends down
            rod(m, "steel", p + (q - p) * e, p + up + (q - p) * over, .013, 5, end="none", tint=tint)
            rod(m, "steel", p + (q - p) * f, p + up + (q - p) * over, .016, 5, end="none", tint=tint)
    with m.facing(a, side, way):
        slab(m, "tread", oblong(wide, long, 0, long / 2), .03, .03, .004, tint="grey")
        for h in np.arange(.16, long, .32):
            beam(m, "steel", (-wide / 2 + .05, h, .038), (wide / 2 - .05, h, .038), .025, .016, bevel=0, end="none", hide="b", tint=tint)
        ends = np.array([[(wide / 2 - .05, h - .0125, .029), (wide / 2 - .05, h + .0125, .029), (wide / 2 - .05, h + .0125, .046), (wide / 2 - .05, h - .0125, .046)] for h in np.arange(.16, long, .32)])
        m.quads("steel", np.concatenate([ends, (ends * (-1, 1, 1))[:, ::-1]]), tint=tint)


def boatlift(m, wide=3.8, long=4.5, high=3.4, water=0., cradle=.9, tint="silver"):
    """Four piles with beams across, motors, shafts, cables and a cradle with two bunks at height cradle. 1,700 triangles."""
    for x in (-wide / 2, wide / 2):
        for y in (-long / 2, long / 2):
            pile(m, x, y, water - 3, high - .1, .15, water=water)
        beam(m, "steel", (x, -long / 2 - .3, high), (x, long / 2 + .3, high), .12, .22, tint=tint)
        rod(m, "chrome", (x, -long / 2 - .2, high + .2), (x, long / 2 + .2, high + .2), .028, 8, tint="silver")
        box(m, "steel", (x - .14, -.25, high + .1), (x + .14, .25, high + .38), .03, tint="white")
        for y in (-long * .36, long * .36):
            rod(m, "steel", (x, y - .12, high + .2), (x, y + .12, high + .2), .05, 10, tint="charcoal")
            for s in (-.03, .03):
                rod(m, "steel", (x, y + s, high + .2), (x, y + s, cradle), .006, 4, end="none", tint="charcoal")
    for y in (-long * .36, long * .36):
        beam(m, "steel", (-wide / 2, y, cradle), (wide / 2, y, cradle), .1, .24, tint=tint)
    for s in (-1, 1):
        beam(m, "canvas", (s * wide * .2, -long * .48, cradle + .198), (s * wide * .2, long * .48, cradle + .198), .1, .16, tint="charcoal")          # a hair into the beams it lies on


# walls --------------------------------------------------------------------------------------------------------

def seawall(m, a=(0, 0), b=(9, 0), top=1.3, low=-1.5, kind="concrete", water=0., age=.7, bay=2.4, cap=.42, closed=False):
    """A seawall from a to b, the water on the right of that way. Kinds: concrete panels (80 triangles a metre), timber bulkhead (360), steel sheet piling (70).
    closed: with a back and ends, for a wall that stands clear of the land or ends where one sees it, 8 triangles a metre more."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    draw, y = {"concrete": (_panels, 0.), "timber": (_bulkhead, -.045), "sheet": (_sheeting, -.2)}[kind]
    with m.along(a, b):
        folds = draw(m, long, low, top - .22, water, bay, age, **dict(hide="") if closed and kind == "timber" else {})
        tideline(m, 0, long, water, min(HIGH, top - .3 - water), y, folds=folds)
        if kind == "timber":
            beam(m, "dock", (0, -.08, top - .1), (long, -.08, top - .1), .42, .09, cut=1.6, vary=.06)
            return
        out = .22 if kind == "sheet" else .1
        if closed:
            _closed(m, kind, long, low, top - .22, cap - out - .06, folds)
        for x in np.arange(0, long - .01, bay * 2):
            e = min(x + bay * 2, long + .012 * closed) - .012
            trim(m, "cement", [(out - .03, top - .22), (out, top - .19), (out, top - .03), (out - .03, top), (out - cap + .03, top), (out - cap, top - .03), (out - cap, top - .22)], [(v, 0, 0) for v in np.linspace(x, e, 5)], vary=.05)
        _aged(m, folds if kind == "sheet" else None, long, top, out, bay, age)


def _aged(m, folds, long, top, out, bay, age):
    """What runs down a seawall and the edge of its cap. Steel sheets have it only where a fold lies out, for a mark doesn't bend."""
    if folds is None:
        wear.band(m, "streaks", 0, long, top - .22, .7, .8 * age)
    def mark_(kinds, x, z, wide, high, fade, y):
        kind, at, w = m.pick(kinds), x + m.rnd(-.5, .5), m.rnd(*wide)
        wear.stain(m, kind, min(max(at, w / 2), max(long - w / 2, w / 2)), z, w, m.rnd(*high), fade, y=y)                          # whole on the wall, however near its end
    for x in np.arange(bay * .5, long, bay * .8):
        mark_(("drip", "rustwide", "moss", "blot"), x, top - .02, (.2, .6), (.16, .2), .8 * age, -out - .002)
        if folds is None:
            mark_(("drip", "moss", "blot"), x, top - .22, (.3, .9), (.5, .9), .9 * age, -.002)
    for p, q in zip(folds[1::4], folds[2::4]) if folds is not None else ():
        if m.chance(.7):
            wear.stain(m, m.pick(("drip", "rustrun", "moss")), (p[0] + q[0]) / 2, top - .22, (q[0] - p[0]) * .96, m.rnd(.4, 1.), .9 * age, y=-.204)


def _closed(m, kind, long, low, high, back, folds):
    """The back and the ends of a seawall of panels, or the back of its steel sheets."""
    if kind == "concrete":
        panel(m, "cement", [(0, low), (long, low), (long, high), (0, high)], y=back, flip=True, cut=.8)
        m.quads("cement", [[(x, y, z) for y, z in ((back, low), (0, low), (0, high), (back, high))][::way] for x, way in ((0, 1), (long, -1))])
    elif kind == "sheet":
        p = np.stack([np.column_stack([folds[:, 0], folds[:, 1] + .014, np.full(len(folds), z)]) for z in np.linspace(low, high, 4)])
        m.quads("rust", np.stack([p[:-1, 1:], p[:-1, :-1], p[1:, :-1], p[1:, 1:]], 2).reshape(-1, 4, 3), vary=.06)
        m.quads("rust", [[(x, y + d, z) for d, z in ((.014, low), (.002, low), (.002, high), (.014, high))][::way] for (x, y), way in ((folds[0], 1), (folds[-1], -1))])


def _panels(m, long, low, high, water, bay, age):
    """Cast panels between posts, with a weep hole in each. Gives back the way the wall runs, seen from above."""
    panel(m, "cement", [(0, low), (long, low), (long, high), (0, high)], cut=.8)
    way = [(0, 0)]
    for x in np.arange(bay, long - .2, bay):
        box(m, "cement", (x - .13, -.07, low), (x + .13, .05, high), .02, cut=1., hide="tbf", vary=.06)
        way += [(x - bay / 2, 0), (x - .135, 0), (x - .135, -.07), (x + .135, -.07), (x + .135, 0)]
    for x in np.arange(bay * .5, long - .15, bay):
        z = water + .55
        wear.stain(m, "rustwide" if m.chance(.5) else "drip", x, z - .02, .28, .6, age, y=-.002)
        with m.at(x, 0, z, tip=90):
            lathe(m, "zinc", [(.05, 0), (.05, .09), (.04, .09), (.04, .07), (0, .07)], seg=9, tint="charcoal")
    wear.patches(m, "spallraw", 0, long, water + .3, high, .22 * age, tint="bone")
    return way + [(long, 0)]


def _bulkhead(m, long, low, high, water, bay, age, hide="t"):
    """Upright planks behind two walers, with piles in front."""
    x = 0.
    while x < long - .05:
        w = min(m.rnd(.2, .27), long - x)
        beam(m, "dark" if m.chance(.35) else "dock", (x + w / 2, 0, low), (x + w / 2, 0, high + m.rnd(.085, .11)), w - .008, .08, up=(0, 1, 0), cut=1., hide=hide, vary=.12)
        x += w
    for z in (high - .25, min(water + .35, high - .47)):
        beam(m, "dark", (0, -.1, z), (long, -.1, z), .12, .2, cut=2., vary=.06)
        for x in np.arange(bay * .4, long, bay * .8):
            bolt(m, (x, -.16, z), (0, -1, 0), .028)
            wear.stain(m, "rustrun", x, z - .1, .14, .5, age, y=-.045)
    for x in np.arange(bay * .8, long, bay * 1.6):
        pile(m, x, -.3, low, high + m.rnd(.1, .6), .14, water=water)


def _sheeting(m, long, low, high, water, bay, age):
    """Steel sheets folded in and out. Gives back the way they run, seen from above."""
    x = np.linspace(0, long, int(long / .2) + 1)
    y = np.array([0., -.2, -.2, 0.])[np.arange(len(x)) % 4]
    p = np.stack([np.stack([x, y, np.full(len(x), z)], -1) for z in np.linspace(low, high + .012, 4)])             # up into the slanted edge of the cap
    m.quads("rust", np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], 2).reshape(-1, 4, 3), vary=.06)
    return np.column_stack([x, y - .002])


# along the edge -----------------------------------------------------------------------------------------------

def ladder(m, x=0., y=0., z=1.1, low=-.8, wide=.42, out=.14, grab=.75, tint="silver", timber=False):
    """A dock ladder down a wall or a pier's side (out is -y), its rails bent over the edge at z for your hands. 590 triangles; timber: plain posts and rungs, 180."""
    rung = ("dock", .05, .09, 0., None) if timber else ("steel", .08, .025, .004, tint)
    with m.at(x, y):
        for s in (-wide / 2, wide / 2):
            if timber:
                beam(m, "dock", (s, -out, low), (s, -out, z + .3), .05, .1, up=(0, 1, 0))
            else:
                pipe(m, [(s, -out, low), (s, -out, z + grab), (s, .3, z + grab), (s, .3, z)], .021, "steel", .17, 7, tint)
                lathe(m, "steel", [(.05, z), (.05, z + .01), (.022, z + .02)], s, .3, seg=7, tint=tint)
                rod(m, "steel", (s, -out, z - .2), (s, 0, z - .2), .016, 6, end="none", tint=tint)
            growth(m, s, -out, .06 if timber else .022, high=.5, plain=True)
        for h in np.arange(low + .12, z + .02, .29):
            beam(m, rung[0], (-wide / 2, -out, h), (wide / 2, -out, h), rung[1], rung[2], bevel=rung[3], tint=rung[4])


def bollard(m, x=0., y=0., z=0., high=.5, r=.12, horned=False, turn=0., tint="charcoal", plain=False):
    """A waisted iron casting to tie up to, bolted down; horned has a bar through it. 390 triangles, plain 60."""
    with m.at(x, y, z, turn=turn):
        if plain:
            lathe(m, "steel", [(r * 2, 0), (r * 1.5, .05), (r * .95, high * .45), (r * 1.3, high * .88), (0, high + .01)], seg=9, tint=tint)
            rod(m, "steel", (-r * 2.1, 0, high * .7), (r * 2.1, 0, high * .7), r * .3, 4, tint=tint) if horned else None
            return
        lathe(m, "steel", [(r * 2, 0), (r * 2, .03), (r * 1.25, .06), (r, high * .3), (r * .92, high * .62), (r * 1.25, high * .8), (r * 1.32, high * .9), (r * 1.1, high), (0, high + .02)], seg=14, tint=tint)
        for a in np.radians((45, 135, 225, 315)):
            bolt(m, (r * 1.65 * np.cos(a), r * 1.65 * np.sin(a), .03), (0, 0, 1), .016)
        if horned:
            rod(m, "steel", (-r * 2.1, 0, high * .7), (r * 2.1, 0, high * .7), r * .3, 8, tint=tint)


def mooring(m, a, b, sag=None, r=.014, tint=None):
    """A mooring rope from a to b, slack in the middle, ending in a loop at b. 160 triangles. Use lashing() for the turns round a pile at a."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    line(m, a, b, r, np.linalg.norm(b - a) * .12 if sag is None else sag, tint=tint, seg=5)
    t, way = np.linspace(0, 2 * np.pi, 9), unit((b - a) * (1, 1, 0))
    side = np.array([-way[1], way[0], 0])
    tube(m, "rope", b + np.outer(.07 - .07 * np.cos(t), way) + np.outer(.05 * np.sin(t), side) + (0, 0, .006), r, 5, end="none", tint=tint)


def dockbox(m, x=0., y=0., z=0., wide=1.3, deep=.62, high=.62, turn=0., tint="white"):
    """A moulded dock box with a sloping lid and two latches. Its front looks to -y. 430 triangles."""
    with m.at(x, y, z, turn=turn):
        pod(m, "gelcoat", [(0, wide * .47, deep * .46, 0, 9), (.04, wide * .48, deep * .47, 0, 9), (high * .72, wide * .5, deep * .49, 0, 9)], 24, tint=tint)
        pod(m, "gelcoat", [(high * .72, wide * .52, deep * .52, 0, 9), (high * .8, wide * .52, deep * .52, 0, 9), (high * .97, wide * .5, deep * .45, .03, 8), (high, wide * .46, deep * .38, .04, 7)], 24, tint=tint)
        for s in (-1, 1):
            box(m, "chrome", (s * wide * .3 - .03, -deep * .53, high * .6), (s * wide * .3 + .03, -deep * .5, high * .82), .004, tint="silver")


def pedestal(m, x=0., y=0., z=0., high=1., turn=0., tint="white"):
    """A marina's power and water post, with its lamp, sockets and a cable trailing off. 350 triangles."""
    with m.at(x, y, z, turn=turn):
        pod(m, "gelcoat", [(0, .13, .11, 0, 6), (.05, .11, .09, 0, 6), (high * .8, .1, .085, 0, 6), (high * .82, .12, .1, 0, 6)], 16, tint=tint)
        pod(m, "gelcoat", [(high * .82, .085, .07, 0, 5), (high * .94, .085, .07, 0, 5)], 12, False, tint="cream")
        pod(m, "gelcoat", [(high * .94, .13, .11, 0, 6), (high, .09, .07, 0, 5)], 16, tint=tint)
        for k in (0, 1):
            box(m, "plastic", (-.05, -.115, high * (.45 + .17 * k)), (.05, -.08, high * (.45 + .17 * k) + .1), .008, tint="charcoal")
        tube(m, "rubber", [(.0, -.11, high * .5), (.03, -.2, high * .44), (.1, -.24, high * .2), (.22, -.22, .02), (.5, -.3, .015), (.75, -.1, .015)], .012, 5)
