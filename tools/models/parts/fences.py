"""Fences for front yards and back yards: pickets, boards side by side, level boards, ropes between pilings, the gates and arbours that go with them, and iron
railings on a low wall.

A fence runs along points on the ground, (x, y) or (x, y, z); where the ground falls its rails fall with it and its boards stay upright. Walk it with the
yard on your left and its face is to the street, as with m.along. Chain-link, steel and concrete are in yard_fences.py, rails for porches in porch.py.
"""
import math

import numpy as np

from shop.colour import tint as light, to_eye
from shop.mesh import Model
from shop.outline import fill, oblong
from shop.solids import beam, box, lathe, plate, sweep, tube

from .fountains import finial
from .mouldings import blocks
from .porch import lattice
from .screens import scroll

# The heads of pickets, from the shoulder to the top of the right half: how far out, as a share of half the width, and how far down, as a share of the width.
HEADS = dict(flat=[(1, 0)], point=[(1, .72), (0, 0)], dog=[(1, .3), (.42, 0)], round=[(1, .5), (.81, .2), (.42, .04)], gothic=[(1, 1.05), (.72, .52), (0, 0)],
             spear=[(1, 1.5), (.5, 1.28), (.92, .72), (0, 0)], spade=[(1, 1.35), (.4, 1.2), (.4, 1.), (1, .72), (.62, .2), (0, 0)])
LIGHT = dict(round="dog", gothic="point", spear="point", spade="point")          # what stands for them in the light form
CAPS = dict(pyramid=(.03, .055), flat=(.03, 0.), ball=(.03, 0.), plain=(0., 0.))          # how thick a post's cap is, how high the point on it
POSTS = {None: (0., 0., 0.), "plain": (.092, -.06, .1)}          # how far behind, how much above the pickets, how thick; those with a cap are as in the next line
CAPPED = (0., .07, .13)
NEW_WOOD = dict(bare="#fff1d9", dock="#fff1d9")                  # on painted boards "#e6d3b0" looks the same


def _path(points, close):
    path = np.array([(*p, 0.)[:3] for p in points], float)
    return np.concatenate([path, path[:1]]) if close else path


def _bays(m, points, close, bay, half=0., ends=True):
    """Walks along a fence bay by bay, in the frame of each stretch: gives where a bay begins and ends between posts that are 2 half thick, and where it has to bring
    posts itself. ends tells whether it has a post of its own at the first and the last point; if not, it runs up to what stands there."""
    (head, tail), path, stop = np.broadcast_to(close or ends, 2).tolist(), _path(points, close), 0
    long = [math.dist(a[:2], b[:2]) for a, b in zip(path, path[1:])]
    count = [max(1, round(v / bay)) for v in long]
    stands = [head] + [True] * (sum(count) - 1) + [tail]                     # whether there is a post at each stop
    for a, b, v, n in zip(path, path[1:], long, count):
        with m.along(a, b, a[2]):
            m.turned = m.turned @ np.array([[1, 0, 0], [0, 1, 0], [(b[2] - a[2]) / v, 0, 1]])          # level things go along with the ground, upright ones stay so
            for k in range(n):
                p, q, left, right = v * k / n, v * (k + 1) / n, stands[stop], stands[stop + 1]
                yield p + half * left, q - half * right, [p] * (stop == 0 and left and not close) + [q] * right
                stop += 1


def _slack(m, poor):
    """A bay of a neglected fence hangs a few degrees to the front or the back."""
    return m.at(tip=float(m.dice.normal(0, 4.5)) * poor)


def pickets(m, points=((-4, 0), (4, 0)), style="point", high=1.02, tint="white", gap=.115, wide=.068, bay=2.2, posts="pyramid", dip=0., age=.3, poor=0.,
            stuff="gloss", close=False, ends=True, plain=False):
    """A white picket fence along points, with capped posts. 165 triangles a metre, 75 plain for streets of them.

    style is the head: point, round, dog (corners cut off), gothic, spear, spade, flat; or cap for square pickets under a broad cap rail. gap is from one picket to
    the next. posts: pyramid, ball or flat stand between the bays with a cap of that kind; plain ones stand behind and are not seen from the street; None leaves
    them out. ends=(True, False) leaves out the last one, because a gate or a wall stands there. dip lets the heads sink between the posts like a hanging rope,
    below 0 they rise. age is the share of pickets that lose paint; poor is how many lean, are broken off or gone: .1 wants a little care, .5 nobody has lived
    here for years.
    """
    look, (y, over, thick) = dict(tint=tint, stuff=stuff, plain=plain), POSTS.get(posts, CAPPED)
    half, draw = thick / 2 * (y == 0), _capped if style == "cap" else _nailed
    for p, q, at in _bays(m, points, close, bay, half, ends if posts else False):
        held = (p > 0, any(x > q for x in at)) if half else ()          # with no post there a fence begins at 0 and ends at q
        with _slack(m, poor):
            draw(m, p, q, high, dip, held, dict(style=style, gap=gap, wide=wide, age=age, poor=poor), look)
        for x in at if posts else ():
            fencepost(m, x, y, high + over, thick, posts, leans=m.dice.normal(0, 3.5 * poor, 2), **look)


def _spread(x0, x1, gap):
    """Middles of things about gap apart between x0 and x1."""
    n = max(1, round((x1 - x0) / gap))
    return x0 + (np.arange(n) + .5) * (x1 - x0) / n


def _nailed(m, x0, x1, high, dip, held, how, look):
    """Pickets nailed to the front of two rails, or three where they are tall."""
    x = _spread(x0, x1, how.pop("gap"))
    _rails(m, x0, x1, [(.02, z, .04, .08) for z in np.linspace(.27, high - .2 - max(dip, 0), 2 if high < 1.3 else 3)], held, look)
    pales(m, x, high - dip * np.sin(np.pi * (x - x0) / (x1 - x0)), y=-.0095, **how, **look)


def _capped(m, x0, x1, high, dip, held, how, look):
    """Square pickets between a foot rail and a broad cap rail that one could lean on."""
    x = _spread(x0, x1, how["gap"])
    _rails(m, x0, x1, ((0, high - .018, .105, .036), (0, high - .075, .05, .08), (0, .19, .055, .08)), held, look)
    pales(m, x, high - .06, .1, .004, "flat", how["wide"], .022, 0., age=how["age"], poor=how["poor"], **look)


def _rails(m, x0, x1, bars, held, look):
    """Level bars from post to post, each (y, z, wide, thick). held: whether a post hides their left end and their right; where there are no posts at all it is empty."""
    lap, rim = .025 if held else 0., look["plain"]
    for y, z, w, t in bars:
        beam(m, look["stuff"], (x0 - lap, y, z), (x1 + lap, y, z), w, t, bevel=.006 if w > .1 and not rim else 0, cut=3., end="none" if held else "flat", tint=look["tint"], vary=.03)
        for x, r in [v for v, hidden in zip(((x0 - lap, -w / 2), (x1 + lap, w / 2)), held) if not hidden]:
            m.quads(look["stuff"], [[(x, y - r, z - t / 2), (x, y + r, z - t / 2), (x, y + r, z + t / 2), (x, y - r, z + t / 2)]], tint=look["tint"])


def pales(m, x, top, low=.06, ragged=.015, style="point", wide=.068, thick=.019, y=0., tint="white", stuff="gloss", vary=.04, age=.3, poor=0., plain=False):
    """Upright boards with sawn heads in a wall's own frame, all at once: x are their middles, top how high they reach. 14 triangles each with a point, 6 plain."""
    x = np.atleast_1d(np.asarray(x, float))
    n = len(x)
    chance = lambda share: m.dice.random(n) < share
    foot, top = low + m.dice.uniform(-ragged, ragged, n), np.broadcast_to(top, n) + m.dice.normal(0, .003 + .008 * poor, n)
    lean = m.dice.normal(0, 1, n) * np.where(chance(poor * .5), .03 + .05 * poor, .004)
    broken, here = chance(poor * .14), ~chance(poor * .25)
    top = np.where(broken, foot + (top - foot) * m.dice.uniform(.35, .85, n), top)
    line = _head(LIGHT.get(style, style) if plain else style)
    z = np.where(np.isnan(line[:, 1]), foot[:, None], top[:, None] - np.nan_to_num(line[:, 1]) * wide)
    z[:, 2:] += broken[:, None] * m.dice.uniform(-.07, .02, (n, len(line) - 2))                                # a splintered end
    flat = np.stack([x[:, None] + line[:, 0] * wide / 2 + lean[:, None] * z, z], -1)
    tone = (tint if isinstance(tint, np.ndarray) else light(tint)) * np.maximum(.3, 1 + m.dice.normal(0, vary + .04 * poor, (n, 1)))
    deep = y + (np.arange(n) % 3 - 1)[:, None] * .0025                                                         # neighbours that lean on one another are not in one plane
    if here.any():
        thick = .00002 if plain else thick                                                                     # so thin that no look gets in between, where the sides are open
        _boards(m, stuff, flat[here], line, deep[here], thick, tone[here], plain)
        for side in (-1, 1) if stuff in ("gloss", "paint") and age else ():
            _peeled(m, flat[here], deep[here] + side * (thick / 2 + .001), side, age)


def _head(style):
    """The outline of a picket, counter-clockwise from its left foot: how far out, and how far below the top (nothing for the two that stand on the ground)."""
    half = HEADS[style]
    return np.array([(-1, np.nan), (1, np.nan), *half, *[(-u, v) for u, v in half[::-1] if u]], float)


def _boards(m, stuff, flat, line, y, thick, tone, plain):
    """Boards all of one outline: flat is boards x corners x (x, z), line that outline. Front and back, and the sawn edges unless plain."""
    n, k = flat.shape[:2]
    at = lambda v, side: np.stack([v[..., 0], np.broadcast_to(y + side * thick / 2, v.shape[:2]), v[..., 1]], -1)
    _, t = fill(np.stack([line[:, 0], np.where(np.isnan(line[:, 1]), -9., -line[:, 1])], -1))
    t, grain = t[None] + np.arange(n)[:, None, None] * k, (flat - flat[:, :1])[..., ::-1] + m.dice.uniform(0, 5, (n, 1, 2))
    for side in (-1, 1):
        m.put(stuff, at(flat, side), t[:, :, ::-side], np.tile((0., side, 0), (n * k, 1)), grain, tint=np.repeat(tone, k, 0))
    if not plain:
        p, q = flat[:, 1:], flat[:, [*range(2, k), 0]]                       # every edge but the one in the grass
        m.quads(stuff, np.stack([at(p, -1), at(p, 1), at(q, 1), at(q, -1)], 2), tint=np.repeat(tone, 4 * (k - 1), 0))


def _peeled(m, flat, y, side, age):
    """Paint lost from the foot of some of the boards, where the grass keeps them wet."""
    some = m.dice.random(len(flat)) < age * .6
    gone, y = flat[some], y[some]
    if len(gone):
        share = m.dice.uniform(.25, .9, (len(gone), 1)) * min(1., .5 + age)
        a, b = gone[:, 0], gone[:, 1]
        q = np.stack([a, b, b + (gone[:, 2] - b) * share, a + (gone[:, -1] - a) * share], 1)[:, ::-side]
        q = q + (q[:, [1, 0, 3, 2]] - q) * .025                              # a hair narrower than the board, or its edge shows from the far side
        uv = (q - q[:, :1])[..., ::-1] + m.dice.uniform(0, 5, (len(gone), 1, 2))
        wet = np.array([.66, .66, .46, .46])[::-side]
        worn = np.tile(wet, len(gone)) + np.repeat(m.dice.uniform(0, .45, len(gone)), 4) * age * (np.tile(wet, len(gone)) > .5)          # none at its end
        m.quads("chips", np.stack([q[..., 0], np.broadcast_to(y, q.shape[:2]), q[..., 1]], -1), uv, fade=worn)


def fencepost(m, x=0., y=0., high=1.1, wide=.13, cap="pyramid", tint="white", stuff="gloss", plain=False, leans=(0., 0.)):
    """A square post with a cap, standing in the ground. cap: pyramid, ball, flat, plain. 64 triangles, 24 plain, a ball 126 more."""
    h, (slab, rise) = wide / 2, CAPS[cap]
    with m.at(x, y, 0, tip=float(leans[0]), lean=float(leans[1])):
        beam(m, stuff, (0, 0, -.3), (0, 0, high), wide, wide, up=(0, 1, 0), bevel=0 if plain else .006, cut=3., end="none" if slab else "flat", tint=tint)
        if slab:
            box(m, stuff, (-h - .022, -h - .022, high), (h + .022, h + .022, high + slab), bevel=0 if plain else .005, tint=tint)
        if rise:
            r, z = h + .008, high + slab
            m.put(stuff, [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z), (0, 0, z + rise * wide / .13)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint=tint)
        if cap == "ball":
            r = wide * .46
            line = [(r * .8, 0), (r * .42, r * .3), (r * .5, r * .5), (r * .9, r * .9), (r, r * 1.35), (r * .87, r * 1.85), (r * .5, r * 2.2), (0, r * 2.32)]
            lathe(m, stuff, line, 0, 0, high + slab, 7 if plain else 10, limit=50, tint=tint)


# back yards -------------------------------------------------------------------------------------------------------

def boarded(m, points=((-4, 0), (4, 0)), kind="dog", high=1.8, tint=None, stuff="bare", wide=.14, bay=2.4, age=.4, poor=.08, mended=.04, close=False, ends=True,
            plain=False):
    """A back-yard fence of boards side by side, silver grey unless painted. 165 triangles a metre, 75 plain.

    kind: dog (corners cut off) or flat boards standing edge to edge; shadow, boards on both faces by turns, which looks the same from both sides; lattice, lower
    boards with crossed laths above (225); level, boards lying from post to post (70). mended is the share of boards that are new; poor and ends as for pickets.
    """
    look = dict(stuff=stuff, tint=tint or "#ffffff", plain=plain)
    for p, q, at in _bays(m, points, close, bay, 0., ends):
        with _slack(m, poor):
            BOARDED[kind](m, p, q, high, wide, dict(age=age, poor=poor, mended=mended), look)
        for x in at:
            fencepost(m, x, .084, high - .05 if kind in ("dog", "flat", "shadow") else high, .09, "plain", leans=m.dice.normal(0, 3 * poor, 2), **look)


def _mixed(m, n, look, mended):
    """A paint or a wood for each of so many boards: here and there one that was put in lately."""
    return np.where(m.dice.random((n, 1)) < mended, light(NEW_WOOD.get(look["stuff"], "#e6d3b0")), light(look["tint"]))


def _upright(head, both=False, top=0.):
    """Boards standing on three rails: on the street side, or by turns on both."""
    def draw(m, x0, x1, high, wide, how, look):
        high, hangs = high - top, dict(age=how["age"], poor=how["poor"], stuff=look["stuff"], plain=look["plain"], vary=.07)
        _rails(m, x0, x1, [(.02, z, .04, .09) for z in (.28, high * .55, high - .2)], (), look)
        gap = wide * 1.7 if both else wide + .005
        x = _spread(x0, x1, gap)
        pales(m, x, high, .05, .02, head, wide, y=-.0095, tint=_mixed(m, len(x), look, how["mended"]), **hangs)
        if both:
            x = x[:-1] + np.diff(x) / 2
            pales(m, x, high, .05, .02, head, wide, y=.0495, tint=_mixed(m, len(x), look, how["mended"]), **hangs)
    return draw


def _latticed(m, x0, x1, high, wide, how, look):
    """Lower boards, and above them a strip of crossed laths between two rails."""
    _upright("flat", top=.42)(m, x0, x1, high, wide, how, look)
    for z, w, t in ((high - .41, .075, .04), (high - .02, .1, .036)):
        beam(m, look["stuff"], (x0, .02, z), (x1, .02, z), w, t, bevel=0, cut=3., tint=look["tint"], vary=.05)
    lattice(m, x0, high - .395, x1, high - .03, look["tint"], y=.02, gap=.2 if look["plain"] else .13, wide=.034, stuff=look["stuff"])


def _level(m, x0, x1, high, wide, how, look):
    """Boards lying one over the other from post to post, a finger's breadth apart."""
    n = max(2, round((high - .08) / (wide + .012)))
    step = (high - .08) / n
    for k, tone in enumerate(_mixed(m, n, look, how["mended"])):
        drop = m.rnd(.02, .12) * m.pick((-1, 1)) if m.chance(how["poor"] * .5) else 0.
        z, y = .08 + (k + .5) * step, .028 - .0235 * (drop != 0)                                          # one that has come down hangs in front of the next
        beam(m, look["stuff"], (x0 + .002, y, z - max(drop, 0)), (x1 - .002, y, z + min(drop, 0)), .022, step - .012, bevel=0, cut=3., tint=to_eye(tone), vary=.07)


BOARDED = dict(dog=_upright("dog"), flat=_upright("flat"), shadow=_upright("dog", True), lattice=_latticed, level=_level)


# plainer ones -----------------------------------------------------------------------------------------------------

def ranch(m, points=((-5, 0), (5, 0)), high=1.15, boards=3, bay=2.4, tint="white", stuff="paint", poor=0., close=False, ends=True, plain=False):
    """Three level boards on posts, for a long frontage, a paddock or a car park. 20 triangles a metre, so light that plain changes nothing.

    poor is how many boards have dropped at one end."""
    for p, q, at in _bays(m, points, close, bay, 0., ends):
        for z in np.linspace(.32, high - .12, boards):
            drop = m.rnd(.08, .28) if m.chance(poor * .4) else 0.
            y = -.064 - .031 * (drop > 0)
            beam(m, stuff, (p + .002, y, z), (q - .002, y, z - drop), .03, .14, bevel=0, cut=3., tint=tint, vary=.06)
        for x in at:
            fencepost(m, x, 0, high + .03, .1, "plain", tint, stuff, True, m.dice.normal(0, 4 * poor, 2))


def roped(m, points=((-4, 0), (4, 0)), high=.85, gap=2., r=.1, heads=None, tint=None, sag=.16, close=False, plain=False):
    """Stumps of pilings with a rope slung from one to the next, round car parks and restaurants by the water. 60 triangles a metre, 30 plain.

    heads is a paint for their tops."""
    path = _path(points, close)
    feet = np.concatenate([a + (b - a) * np.linspace(0, 1, max(1, round(math.dist(a, b) / gap)) + 1)[:-1, None] for a, b in zip(path, path[1:])] + [path[-1:]])
    tops = feet + np.column_stack([m.dice.normal(0, .02, (len(feet), 2)), high + m.dice.normal(0, .035, len(feet))])
    for a, b in list(zip(feet, tops))[int(close):]:
        _piling(m, a, b, r * m.rnd(.88, 1.1), heads, tint, 7 if plain else 10)
    hangs = np.linspace(0, 1, 5 if plain else 8)[:, None]
    for a, b in zip(tops, tops[1:]):
        tube(m, "rope", a + (b - a) * hangs - (0, 0, 1) * (4 * hangs * (1 - hangs) * sag + high * .24), .015, 4 if plain else 5, end="none")


def _piling(m, a, b, r, head, tint, sides):
    """A stump from a on the ground up to b, and deep into the ground."""
    tube(m, "dock", [a - (b - a) * .35, b], [r * 1.06, r * .95], sides, tint=tint, vary=.08)
    if head:
        tube(m, "paint", [b - (b - a) * .17, b + (0, 0, .004)], [r * .985, r * .965], sides, tint=head, vary=.04)


# ways in ----------------------------------------------------------------------------------------------------------

def gate(m, x=0., y=0., z=0., turn=0., w=.95, high=1.02, style="point", leaves=1, ajar=0., posts="pyramid", rise=.06, tint="white", gap=.115, wide=.068, age=.3, poor=0.,
         stuff="gloss", plain=False):
    """A picket gate between two stout posts, on strap hinges and braced behind; leaves=2 closes a drive. 310 triangles, 135 plain. Faces -y, like a wall.

    w is the way through: let the fences run up to w / 2 + .17 from x on either side, without a post of their own there. ajar is how many degrees it stands open
    into the yard, rise how much higher its middle is. posts are as for pickets, None where it hangs between an arbour's: w = the arbour's wide - .08.
    gate(high=1.8, style="dog", gap=.145, wide=.14, posts="plain", rise=0, stuff="bare", tint=None) goes with a fence of boards.
    """
    look = dict(tint=tint or "#ffffff", stuff=stuff, plain=plain)
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1) if posts else ():
            fencepost(m, s * (w / 2 + .085), 0, high + (.18 if posts != "plain" else .04), .17, posts, **look)
        for right in range(leaves):
            with m.at(mirror=right > 0), m.at(.012 - w / 2, turn=ajar):
                _leaf(m, w / leaves - .02, high, rise, leaves, not right, dict(style="flat" if style == "cap" else style, gap=gap, wide=wide, age=age, poor=poor), look)


def _leaf(m, w, high, rise, leaves, latch, how, look):
    """One leaf, hinged at x = 0: pickets on two rails, a brace from the lower hinge to the far corner, straps and, on one of a pair, the latch."""
    x, low, up = _spread(0, w, how.pop("gap")), .26, high - .23
    _rails(m, 0, w, ((.02, low, .04, .075), (.02, up, .04, .075)), (), look)
    beam(m, look["stuff"], (.04, .021, low + .03), (w - .04, .021, up - .03), .034, .07, up=(0, 1, 0), bevel=0, cut=3., tint=look["tint"], vary=.03)
    pales(m, x, high + rise * np.sin(np.pi * x / w / leaves), .06, .004, y=-.0095, **how, **look)
    if not look["plain"]:
        straps = [((-.03, h - .016), (min(.3, w * .4), h + .016)) for h in (low, up)] + [((w - .1, up + .07), (w + .03, up + .095))] * latch
        blocks(m, "iron", [(a, -.0285, b) for (a, b), _ in straps], [(a, -.0188, b) for _, (a, b) in straps], "klrtbf", "black")


def arbour(m, x=0., y=0., z=0., turn=0., wide=1.35, deep=.75, high=2.2, hoop=False, tint="white", stuff="gloss", plain=False):
    """What roses climb over a garden gate: four posts, laths up both sides and slats across two sawn beams, or round a hoop. 600 triangles, 390 plain."""
    w, d = wide / 2, deep / 2
    with m.at(x, y, z, turn=turn):
        for a, b in ((-w, -d), (w, -d), (w, d), (-w, d)):
            beam(m, stuff, (a, b, -.3), (a, b, high), .08, .08, up=(0, 1, 0), bevel=0 if plain else .005, cut=3., tint=tint)
        for s in (-1, 1):
            with m.along((s * w, d * s), (s * w, -d * s)):
                lattice(m, .03, .25, deep - .03, high - .18, tint, 0, .25 if plain else .18, .032, True, stuff=stuff)
        (_hooped if hoop else _slatted)(m, w, d, high, tint, stuff, plain)


def _slatted(m, w, d, high, tint, stuff, plain):
    """Two beams with their ends sawn to a curve, and slats laid across them."""
    end, far = [(0, -.05), (.035, -.09), (.1, -.115), (.17, -.14)], w + .3
    line = [(far, 0), (-far, 0)] + [(u - far, v) for u, v in end] + [(far - u, v) for u, v in end[::-1]]
    for s in (-1, 1):
        plate(m, stuff, [(a, high + .05 + b) for a, b in line], .04, y=s * (d + .06) - .02, tint=tint)
    for a in np.linspace(.1 - far, far - .1, 7 if plain else 10):
        beam(m, stuff, (a, -d - .24, high + .07), (a, d + .24, high + .07), .035, .06, bevel=0, tint=tint, vary=.04)


def _hooped(m, w, d, high, tint, stuff, plain):
    """Two bows from post to post and laths over them."""
    t = np.linspace(0, math.pi, 9 if plain else 15)
    bow = lambda r, y: np.stack([-r * np.cos(t), 0 * t + y, high + r * .8 * np.sin(t)], -1)
    for s in (-1, 1):
        sweep(m, stuff, [(-.02, -.035), (.02, -.035), (.02, .035), (-.02, .035)], bow(w, s * d), tint=tint)
    for k in range(1, len(t) - 1, 1 if plain else 2):
        a = bow(w + .05, 0)[k]
        beam(m, stuff, a - (0, d + .1, 0), a + (0, d + .1, 0), .07, .02, up=(-math.cos(t[k]), 0, math.sin(t[k])), bevel=0, tint=tint, vary=.04)


# iron on a low wall -----------------------------------------------------------------------------------------------

TIPS = dict(spear=[(.011, 0), (.025, .035), (0, .13)], bud=[(.011, 0), (.023, .03), (.021, .05), (0, .09)], flat=[(.016, 0), (.016, .02), (0, .03)])


def railings(m, points=((-4, 0), (4, 0)), high=1.3, wall=.4, tint="charcoal", tips="gold", style="spear", gap=.138, bay=2.2, stone="#d8d2c2", stuff="ashlar", close=False,
             ends=True, plain=False):
    """An iron fence on a low stone wall, before a government house, a church, a rich man's garden: square bars, a gilded point on each, a stouter one with a ball in
    every bay. 185 triangles a metre, plain 120.

    style is the points: spear, bud, flat; tips their paint, None for the iron's own. wall is how high the wall is, 0 for bars that stand in the ground."""
    line, iron, gilt = _path(points, False), dict(tint=tint), ("brass" if tips else "iron", dict(tint=tips or tint))
    low, deep = (wall - .01, wall - .01) if wall else (-.1, -.3)
    if wall:
        _low_wall(m, line, close, wall, stuff, stone, plain)
    for z in (wall + .09, high - .16):
        sweep(m, "iron", oblong(.036, .012), line + (0, 0, z), closed=close, cut=5., **iron)
    for p, q, at in _bays(m, points, close, bay, 0., ends):
        _iron(m, _spread(p, q, gap), .0085, low, high - .13, TIPS[style], gilt, 4, plain, **iron)
        _iron(m, at, .018, deep, high - .1, [(.012, 0), (.034, .035), (.012, .07), (0, .08)], gilt, 5 if plain else 7, plain, **iron)


def _iron(m, x, half, low, high, tip, gilt, seg, plain, **look):
    """Square bars at x from low to high, each a number or one for every bar, with a turned point on each."""
    x = np.asarray(x, float)
    if len(x):
        low, high = (np.broadcast_to(v, x.shape) for v in (low, high))
        blocks(m, "iron", np.stack([x - half, 0 * x - half, low], -1), np.stack([x + half, 0 * x + half, high], -1), "klrf" + "t" * (seg > 4), **look)
        kit = Model("tip", 3)
        lathe(kit, gilt[0], [(tip[1][0], 0), tip[-1]] if plain and seg == 4 else tip, seg=seg, first=45, limit=20 if seg == 4 else 70, **gilt[1])
        m.place(kit, np.column_stack([x, 0 * x, high]).tolist(), vary=.04)


def _low_wall(m, line, close, high, stuff, tint, plain):
    """The wall under railings, with a coping that the rain runs off."""
    look = dict(closed=close, ring_closed=False, caps="" if close else "all", cut=2.4, tint=tint)
    sweep(m, stuff, [(.1, -.3), (.1, high - .05), (-.1, high - .05), (-.1, -.3)], line, **look)
    rim = [(.09, high - .052), (.135, high - .05), (.135, high - .015), (.11, high)]
    rim = rim[:2] + [(.13, high)] if plain else rim
    sweep(m, "stone", rim + [(-a, b) for a, b in rim[::-1]], line, limit=30, **look)


def irongate(m, x=0., y=0., z=0., turn=0., w=2.3, high=1.3, leaves=2, ajar=0., rise=.26, tint="charcoal", tips="gold", style="spear", piers=.46, top="ball", stone="#d8d2c2",
             stuff="ashlar", plain=False):
    """The way in through railings(): iron leaves that rise to the middle, two scrolls at the foot of each, between stone piers. 2,000 triangles, plain 600. Faces -y.

    w is the way through: let the fences run up to w / 2 + piers from x on either side, with ends=(True, False). piers is how thick they are, 0 for none, top what
    stands on them (fountains.finial: ball, pine, urn), None for nothing. ajar opens it into the yard by so many degrees."""
    gilt = "brass" if tips else "iron", dict(tint=tips or tint)
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1) if piers else ():
            _pier(m, s * (w + piers) / 2, piers, high + .3, stuff, stone, top, plain)
        for right in range(leaves):
            with m.at(mirror=right > 0), m.at(.02 - w / 2, turn=ajar):
                _iron_leaf(m, w / leaves - .03, high, rise, dict(tint=tint), gilt, TIPS[style], plain)


def _pier(m, x, w, high, stuff, tint, top, plain):
    """A stone pier beside a gate: foot, shaft, a cap in two steps and what stands on it."""
    steps = [(stuff, .03, -.3, .18, "klrft"), (stuff, 0, .18, high - .12, "klrf"), ("stone", .03, high - .12, high - .07, "klrftb"), ("stone", .06, high - .07, high, "klrftb")]
    for what, out, low, up, faces in steps:
        h = w / 2 + out
        if plain:
            blocks(m, what, (x - h, -h, low), (x + h, h, up), faces, tint)
        else:
            box(m, what, (x - h, -h, low), (x + h, h, up), bevel=.01, hide="".join(f for f in "tb" if f not in faces), tint=tint)
    if top:
        finial(m, x, 0, high, w * .8, top, "stone", tint, plain)


def _iron_leaf(m, w, high, rise, iron, gilt, tip, plain):
    """One leaf of an iron gate, hinged at x = 0."""
    head = lambda v: high - .16 + rise * (1 - (1 - v / w) ** 2)
    line, x = np.linspace(0, w, 5 if plain else 9), np.linspace(0, w, max(3, round(w / .137)) + 1)
    for a, t in ((0, .032), (w, .026)):
        blocks(m, "iron", (a - t / 2, -t / 2, .07), (a + t / 2, t / 2, head(a) + .03), "klrfbt", **iron)
    for z in (.1,) if plain else (.1, .5):
        blocks(m, "iron", (0, -.011, z - .016), (w, .011, z + .016), "kftb", **iron)
    sweep(m, "iron", oblong(.03, .024), np.stack([line, 0 * line, head(line)], -1), smooth=True, caps=False, **iron)
    _iron(m, x[1:-1], .008, .11 if plain else .51, head(x[1:-1]) + .07, tip, gilt, 4, plain, **iron)
    if not plain:
        for s in (-1, 1):
            scroll(m, w / 2 + s * w * .23, .3, .36, "C", flip=s > 0, r=.006, tint=iron["tint"], count=17)
        blocks(m, "iron", (w / 2 - .007, -.007, .11), (w / 2 + .007, .007, .49), "klrf", **iron)          # with a boss on it between the scrolls
        with m.at(w / 2, 0, .3, tip=90):
            lathe(m, "iron", [(0, -.02), (.05, -.012), (.05, .012), (0, .02)], seg=9, limit=40, **iron)
        box(m, gilt[0], (w - .05, -.03, .78), (w + .01, .03, .9), bevel=.004, **gilt[1])
