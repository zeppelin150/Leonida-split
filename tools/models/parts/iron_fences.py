"""Cheap iron fences, square bars between flat rails, and the gate in them: for schools, parks, pools, car parks, clubs and barracks.

Metres; points are (x, y) or (x, y, z) on the ground. Railings with gilded points on a stone wall are in fences.py, chain-link and palisades in yard_fences.py, cast iron for
balconies in ironwork.py. Drawn inside steel_sheets.rusting(m) the rust has got at them.
"""
import math

import numpy as np

from shop.mesh import unit
from shop.solids import box, rod

from .mouldings import lay, tones

BAR, RAIL, POST = .0085, (.011, .018), .027                      # half as thick as a bar, a rail (across and up) and a post
LOW, OVER = .11, .15                                             # the lower rail above the ground, and how far the bars stand over the upper one


def fence(m, points=((-4, 0), (4, 0)), high=1.5, top="through", rails=2, gap=.13, bay=2.4, tint="charcoal", poor=0., close=False, ends=True, dig=.3, plain=False):
    """A plain iron fence: square bars between flat rails, a stouter post in every bay, no wall. 90 triangles a metre, plain 70.

    top: through (the bars stand a hand over the upper rail, cut off flat), spear (drawn out to a point, 105 a metre) or flat (the rail closes them off, 76). rails=3 puts a
    second one close under the upper one, as round a pool. points may climb: the rails go along with the ground, bars and posts stay upright. poor, from 0 to 1, is how many
    bars are lost or bent. ends tells whether it has a post of its own at the first and the last point, one answer or two; dig is how deep the posts go into the ground."""
    levels = _levels(high, top, rails)
    for a, b, stops, own in _legs(points, close, bay, ends):
        way = unit((b - a) * (1, 1, 0))
        _rails(m, a, b, way, levels, tint)
        _posts(m, a + (b - a) * own[:, None], way, high + .035, POST, dig, tint)
        for p, q in zip(stops, stops[1:]):
            n = max(1, round(math.dist(a[:2], b[:2]) * (q - p) / gap))
            _bars(m, a + (b - a) * (p + (q - p) * np.arange(1, n) / n)[:, None], way, *_reach(high, top), top, tint, poor, plain)


def gate(m, x=0., y=0., z=0., turn=0., w=1.1, high=1.5, leaves=1, ajar=0., top="through", rails=2, gap=.13, tint="charcoal", posts=True, plain=False):
    """The gate in such a fence: one leaf or two in a stouter frame, on hinges, with a lock, between two posts. 310 triangles, two leaves over three metres 500, plain 190 and 340. Faces -y.

    w is the way through: let the fences run up to w / 2 + .04 from x on either side, with ends=(True, False). ajar opens it into the yard by so many degrees."""
    with m.at(x, y, z, turn=turn):
        if posts:
            _posts(m, np.array([(-w / 2 - .04, 0, 0), (w / 2 + .04, 0, 0)]), np.array([1., 0, 0]), high + .09, .04, .4, tint)
        for right in range(leaves):
            with m.at(mirror=right > 0), m.at(.012 - w / 2, turn=ajar):
                _leaf(m, w / leaves - (.024 if leaves == 1 else .018), high, top, rails, gap, tint, plain, not right)


def _levels(high, top, rails):
    """How high the rails run: one near the ground, one at the top or a hand under it, a third close under that."""
    upper = high - (RAIL[1] if top == "flat" else OVER)
    return [LOW, upper] + [upper - .15] * (rails > 2)


def _reach(high, top):
    """From where to where the bars go: from rail to rail where the top is flat, as on a balcony, else a little through both."""
    return (LOW, high - .01) if top == "flat" else (LOW - .045, high)


def _legs(points, close, bay, ends):
    """The straight stretches of a fence: from where to where, where its bays meet from 0 to 1, and at which of these it brings a post; a corner's belongs to the stretch before it."""
    p = np.array([(*q, 0.)[:3] for q in points], float)
    p = np.concatenate([p, p[:1]]) if close else p
    head, tail = (False, True) if close else np.broadcast_to(ends, 2)
    for k, (a, b) in enumerate(zip(p, p[1:])):
        stops = np.linspace(0, 1, max(1, round(math.dist(a[:2], b[:2]) / bay)) + 1)
        own = np.ones(len(stops), bool)
        own[0], own[-1] = head and k == 0, tail or k < len(p) - 2
        yield a, b, stops, stops[own]


def _tubes(m, spots, way, ring, levels, tint, vary=.05, bent=None):
    """Upright bars at spots: a ring of corners (along way, out) at each of the levels (height over the spot, size), closed all round but not at the ends. Gives their upper rings and tones."""
    spots, out, levels = np.asarray(spots, float).reshape(-1, 3), np.array([way[1], -way[0], 0.]), np.asarray(levels, float)
    flat = ring[:, :1] * way + ring[:, 1:] * out
    p = spots[:, None, None] + levels[None, :, None, 1:] * flat[None, None] + levels[None, :, None, :1] * (0, 0, 1)          # bars x levels x corners x 3
    if bent is not None:
        share = np.sin(np.linspace(0, math.pi, len(levels)))
        p = p + bent[:, None, None] * share[None, :, None, None]
    a, b = p, np.roll(p, -1, 2)
    q = np.stack([a[:, :-1], b[:, :-1], b[:, 1:], a[:, 1:]], 3).reshape(len(p), -1, 4, 3)
    tone = tones(m, tint, vary, len(p))
    lay(m, "iron", q, tone)
    return p[:, -1], tone


SQUARE = np.array([(-1, 1), (1, 1), (1, -1), (-1, -1)], float)          # along the fence and out of it, the way round that turns their faces outwards
WEDGE = np.array([(-1.1, .9), (1.1, .9), (0, -1.1)])                    # a light bar has three sides


def _bars(m, spots, way, low, high, top, tint, poor, plain):
    """The bars of one bay. A poor fence has lost some, and others are pushed out of line."""
    if not len(spots):
        return
    if poor:
        luck = m.dice.random(len(spots))
        bent, spots, luck = (luck > 1 - .22 * poor)[luck > .1 * poor], spots[luck > .1 * poor], None
        push = m.dice.normal(0, .07, (len(spots), 2)) @ np.array([(way[0], way[1], 0), (way[1], -way[0], 0)])
        if bent.any():
            _closed(m, *_tubes(m, spots[bent], way, SQUARE * BAR, [(z, 1) for z in np.linspace(low, high, 5)], tint, bent=push[bent]), top)
        spots = spots[~bent]
    if len(spots):
        _closed(m, *_tubes(m, spots, way, (WEDGE if plain else SQUARE) * BAR, [(low, 1), (high - (.07 if top == "spear" else 0), 1)], tint), top)


def _closed(m, ring, tone, top):
    """The upper ends of bars: nothing under a flat rail, else cut off flat or drawn out to a point."""
    k = ring.shape[1]
    if top == "spear":
        tip = ring.mean(1) + (0, 0, .07)
        p = np.stack([ring, np.roll(ring, -1, 1), np.repeat(tip[:, None], k, 1)], 2).reshape(-1, 3)
        n = np.repeat(unit(np.cross(p[1::3] - p[::3], p[2::3] - p[::3])), 3, 0)
        m.put("iron", p, np.arange(len(p)).reshape(-1, 3), n, p[:, [0, 2]] + p[:, 1:2], tint=np.repeat(tone, 3 * k, 0))
    elif top != "flat":
        p = ring.reshape(-1, 3)
        fan = np.array([(0, j, j + 1) for j in range(1, k - 1)])
        m.put("iron", p, (np.arange(len(ring))[:, None, None] * k + fan).reshape(-1, 3), np.tile((0., 0, 1), (len(p), 1)), p[:, :2], tint=np.repeat(tone, k, 0))


def _posts(m, spots, way, high, half, dig, tint):
    """Square posts, each with a cap that the rain runs off."""
    if len(spots):
        _tubes(m, spots, way, SQUARE, [(-dig, half), (high - .03, half)], tint)
        _closed(m, *_tubes(m, spots, way, SQUARE, [(high - .03, half), (high - .03, half * 1.3), (high - .015, half * 1.3), (high, .004)], tint), "through")


def _rails(m, a, b, way, levels, tint):
    """Flat rails from a to b at heights over the ground. Their ends are open and belong inside a post."""
    ring = np.array([(s * RAIL[0] * way[1], -s * RAIL[0] * way[0], t * RAIL[1]) for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))])
    low = np.array(levels)[:, None, None] * (0, 0, 1.) + ring
    p, q = a + low, b + low
    lay(m, "iron", np.stack([p, q, np.roll(q, -1, 1), np.roll(p, -1, 1)], 2), tones(m, tint, .05, len(p)))


def _leaf(m, w, high, top, rails, gap, tint, plain, locked):
    """One leaf of a gate, hinged at x = 0."""
    way, levels, n = np.array([1., 0, 0]), _levels(high, top, rails), max(2, round(w / gap))
    line = lambda x: np.column_stack([x, 0 * x, 0 * x])
    _closed(m, *_tubes(m, line(np.array([.016, w - .016])), way, SQUARE * .016, [(.05, 1), (high + .01, 1)], tint), "through")
    _rails(m, *line(np.array([.016, w - .016])), way, levels, tint)
    _bars(m, line(.016 + (w - .032) * np.arange(1, n) / n), way, *_reach(high, top), top, tint, 0., plain)
    for z in levels[:2]:
        box(m, "iron", (-.034, -.012, z - .035), (.022, .012, z + .035), 0, tint=tint)
    if locked:
        box(m, "iron", (w - .105, -.024, .9), (w - .004, .024, 1.07), 0 if plain else .004, tint=tint)
        if not plain:
            for s in (-1, 1):
                rod(m, "steel", (w - .045, s * .02, 1.), (w - .045, s * .062, 1.), .009, 5, tint="silver"), rod(m, "steel", (w - .05, s * .055, 1.), (w - .155, s * .055, 1.), .008, 5, tint="silver")
