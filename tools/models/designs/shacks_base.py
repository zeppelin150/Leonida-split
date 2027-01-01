"""What the eight fry shacks share: the measures of the lot, the deck they stand on, walls of every kind, and the boards they are patched together from."""
import math

import numpy as np

from parts import gardens, porch, roofs, walls
from parts.shopfront import Opening
from parts.wear import free, weathered
from shop.colour import to_eye
from shop.solids import beam, box, panel, plate

FLOOR, LOW, FRONT, EDGE, HALF = .35, -.5, 1.2, 4., 4.      # the deck's top; how deep its piers go; the front wall; the deck's front edge; half the lot
SILL, HATCH, MIDDLE = 1., (4.48, 1.25), -.64               # the counter above the floor; the hatch, wide and high; its middle
DOOR = 2.96                                                # the middle of the door

THING = Opening                                            # anything that fills a hole: a size, the function that draws it, and that function's own words


# the deck -----------------------------------------------------------------------------------------------------

def deck(m, x0=-3.85, x1=3.85, back=-4., run="y", tint=None, rim="dock", age=.5, piers="block"):
    """The floor over the whole lot: boards before the shack, which stands from x0 to x1 and back to `back`, a strip along its sides and what is left
    behind it. rim is the paint of the board round its edge, piers what holds it up."""
    porch.deck(m, -HALF, FRONT - .05, HALF, EDGE, FLOOR, run, tint=tint, age=age, edge=False, wide=.16)
    if back > -3.85:
        porch.deck(m, -HALF, -HALF, HALF, back + .05, FLOOR, "x", tint=tint, age=age, joists=False, wide=.16)
    for a, b in ((-HALF, x0 + .04), (x1 - .04, HALF)):
        if b - a > .09:
            start = back + .054 if back > -3.85 else back                       # not under the boards behind the shack
            beam(m, "dock", ((a + b) / 2, start, FLOOR - .018), ((a + b) / 2, FRONT - .05, FLOOR - .018), b - a, .035, hide="s", tint=tint, vary=.06)
    ring = [(HALF, EDGE), (-HALF, EDGE), (-HALF, -HALF), (HALF, -HALF)]
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        with m.along(a, b):
            _edge(m, 8., rim, piers, .6 if k == 0 else .3)


def _edge(m, wide, rim, piers, weeds):
    """One side of the deck from the ground up: piers, the dark behind them, and the board nailed along the ends of the floor."""
    stuff, tint = ("dock", None) if rim == "dock" else ("paint", rim)
    joint = m.rnd(.35, .65) * wide
    for a, b in ((0, joint - .003), (joint + .003, wide)):
        beam(m, stuff, (a, .012, FLOOR - .14), (b, .012, FLOOR - .14 + m.rnd(-.006, .006)), .034, .2, bevel=.004, cut=1.6, hide="b", tint=tint, vary=.07)
    if rim != "dock":
        spots = [m.rnd(.3, wide - .3) for _ in range(3)]
        _scuffs(m, 0, wide, lambda x: .36 - .4 * min(1, min(abs(x - at) for at in spots)))
    _piers(m, wide, piers)
    dark = [(.5, .5, -.1), (wide - .5, .5, -.1), (wide - .5, .5, FLOOR - .04), (.5, .5, FLOOR - .04)]
    m.quads("dark", [dark, dark[::-1]], tint=(.12, .11, .1))                # its back too: one looks down on it through the joints of the floor
    gardens.weeds(m, wide, weeds, plain=True)


def _piers(m, wide, piers):
    """What the edge stands on: posts, or blocks two high."""
    for x in np.linspace(.2, wide - .46, 5):                                # the next side's first one stands at the corner
        if piers == "post":
            beam(m, "dark", (x, .1, LOW), (x, .1, FLOOR - .05), .15, .15, bevel=.01, end="none", tint="grey")
        else:
            box(m, piers, (x - .2, .04, LOW), (x + .2, .24, .1), bevel=0, hide="b", tint="silver")          # one sees their backs through the joints of the floor
            box(m, piers, (x - .19, .05, .106), (x + .19, .23, FLOOR - .05), bevel=0, hide="bt", tint="grey")


def _scuffs(m, x0, x1, much, y=-.0076):
    """Paint gone from the board round the edge, most along its top, where shoes, crates and chair legs catch it. much says how badly at each place."""
    xs = np.linspace(x0, x1, max(2, round((x1 - x0) / .4)) + 1)
    top = np.array([min(.97, .5 + much(x) + m.rnd(-.07, .09)) for x in xs])
    low, slide = top - m.dice.uniform(.02, .2, len(xs)), m.dice.uniform(0, 5, 2)
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        q = np.array([(a, FLOOR - .236), (b, FLOOR - .236), (b, FLOOR - .05), (a, FLOOR - .05)])
        m.quads("chips", [np.insert(q, 1, y, 1)], q + slide, fade=(low[k], low[k + 1], top[k + 1], top[k]))


def step(m, x, w=1.5, kind="boards", tint=None, scuffs=True):
    """The one step up from the alley: a box of boards, or a row of blocks. Beside it the paint of the edge is kicked away."""
    if kind == "blocks":
        for k in range(round(w / .42)):
            box(m, "block", (x - w / 2 + k * .42, EDGE + .01 + m.rnd(0, .02), -.1), (x - w / 2 + k * .42 + .4, EDGE + .27, .17 + m.rnd(-.005, .005)), bevel=.01, hide="b", tint="silver")
    else:
        porch.steps(m, w, FLOOR, x, EDGE + .02, 0, stuff="dock", tint=tint, going=.26)
    if scuffs:
        with m.along((HALF, EDGE), (-HALF, EDGE)):
            _scuffs(m, max(.1, HALF - x - w / 2 - 1.3), min(7.9, HALF - x + w / 2 + 1.3), lambda at: .42 - .36 * max(0, abs(at - HALF + x) - w / 2) / 1.3, -.0092)


# walls --------------------------------------------------------------------------------------------------------

def boards(m, tops, foot, holes, paint, wide=.2, age=.5, loose=0., **how):
    """Upright boards whose tops follow a line of corners (x, z) from left to right, which a wall of one piece cannot. paint is a function of the
    place along the wall, giving a paint, or a stuff and a paint. back=True closes them behind, for a front that stands up past its roof. loose: how unequal their widths are.
    Returns where their joints are, for whoever paints on them: paint across a joint hangs in the air."""
    tops = np.asarray(tops, float)
    stops = _joints(tops, wide)
    free_ends = ~np.isin(stops.round(6), tops[:, 0].round(6))
    stops = stops + free_ends * m.dice.uniform(-.5, .5, len(stops)) * wide * loose
    for a, b in zip(stops, stops[1:]):
        look = paint((a + b) / 2)
        extra = dict(how, stuff=look[0]) if isinstance(look, tuple) else how
        for p, q in _beside(a, b, holes):
            met = [(h[1], h[3]) for h in holes if h[0] < q - .01 and h[2] > p + .01]
            _upright(m, p + .0025, q - .0025, np.interp((p + 1e-4, q - 1e-4), *tops.T), foot, met, look[-1] if isinstance(look, tuple) else look, age, **extra)
    return stops


def _beside(a, b, holes):
    """A board that runs into the side of a door or a window is sawn there, so that it stays whole beside it."""
    stops = [a, *sorted({x for h in holes for x in (h[0], h[2]) if a + .012 < x < b - .012}), b]
    return zip(stops, stops[1:])


def _joints(tops, wide):
    """Where one board ends and the next begins, always at the corners of the top."""
    runs = [np.linspace(a, b, max(1, round((b - a) / wide)) + 1)[:-1] for a, b in zip(tops[:, 0], tops[1:, 0]) if b - a > 1e-6]
    return np.concatenate(runs + [tops[-1:, 0]])


def _upright(m, a, b, ends, foot, met, paint, age, thick=.022, stuff="paint", back=False, y=0.):
    """One board from a to b, in as many pieces as the holes it meets leave of it. ends are the heights of its two top corners."""
    out, tone, top = y - thick - m.rnd(0, .003), tuple(to_eye(weathered(m, paint, .06))), min(ends)
    pieces = free(foot - m.rnd(0, .012), top, met)
    for p, q in pieces:
        left, right = ends if q == top else (q, q)
        plate(m, stuff, [(a, p), (b, p), (b, right), (a, left)], thick, y=out, back=back, tint=tone)
    if pieces and m.chance(age):
        _foot_gone(m, a, b, foot, pieces[0][1], out, age)


def _foot_gone(m, a, b, low, top, y, age):
    """The paint a board has lost from its foot up."""
    high = min(top - low, m.rnd(.3, 1.1))
    m.quads("chips", [[(a, y - .0015, low), (b, y - .0015, low), (b, y - .0015, low + high), (a, y - .0015, low + high)]],
            np.array([(0, 0), (0, b - a), (high, b - a), (high, 0)]) + m.dice.uniform(0, 5, 2), fade=(.55 + age * m.rnd(0, .4), .55 + age * m.rnd(0, .4), .46, .46))


def backed(m, shape, holes=(), tint=None, age=.5, **how):
    """Upright boards, and the dark behind them, so that nobody looks through the joints."""
    panel(m, "dark", shape, holes, -.002, 9., upright=True, tint=(.1, .09, .08))
    walls.planks(m, shape, holes, tint, age=age, **how)


CLAD = dict(      # what a wall can be covered with
    lap=lambda m, shape, holes, tint, age, **how: walls.siding(m, shape, holes, tint, how.pop("rise", .14), .022, age=age, **how),
    plank=backed,
    batten=lambda m, shape, holes, tint, age, **how: walls.planks(m, shape, holes, tint, how.pop("wide", .3), age=age, batten=.05, **how),
    render=lambda m, shape, holes, tint, age, **how: walls.render(m, shape, holes, tint, how.pop("stuff", "stucco"), age, **how))


def cut(u, x, z):
    """The hole a window, a door or a hatch needs, 2 mm higher than itself: the wall's edge and the foot of its head board may not lie in one plane."""
    x0, z0, x1, z1 = u.hole(x, z)
    return x0, z0, x1, z1 + .002


def wall(m, a, b, left, right=None, things=(), clad="plank", tint="red", trim="white", age=.6, top=(), gone=(), foot=FLOOR - .03, corners=(1, 1), **how):
    """One wall from a to b, left to right from outside; left and right are the heights of its ends, top the corners of its top edge between them, from
    right to left. things are (along, up from the floor, what fills the hole); gone is what something else hides."""
    wide, right = math.dist(a, b), left if right is None else right
    shape = [(0, foot), (wide, foot), (wide, right), *top, (0, left)]
    with m.along(a, b):
        CLAD[clad](m, shape, [cut(u, x, FLOOR + up) for x, up, u in things] + list(gone), tint, age, **how)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        for x, side, z in ((0, 1, left), (wide, -1, right))[1 - corners[0]:1 + corners[1]]:
            walls.corner(m, x, foot, z, .1, tint=trim, side=side, age=age)


def lean(m, x0, x1, back, low, high, style, over=.25, side=.2, front=None):
    """One slope over a shack from its front wall down to its back wall. Gives its corners as they lie on the lot, the eave at the back first."""
    front = FRONT if front is None else front
    with m.at((x0 + x1) / 2, (front + back) / 2, turn=180):
        slope = roofs.shed(m, x1 - x0, front - back, low, high, style, over, side)[0]
    return [((x0 + x1) / 2 - x, (front + back) / 2 - y, z) for x, y, z in slope]


def sheet(m, stuff, net, top, under=None, thick=.006):
    """A bent sheet with two sides and an edge: net[i][j] as for m.grid, its upper side in one paint and the other in another."""
    net = np.asarray(net, float)
    n = np.cross(np.gradient(net, axis=1), np.gradient(net, axis=0))
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    low, (rows, cols) = net - n * thick, net.shape[:2]
    a = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)).ravel()
    t = np.concatenate([np.stack([a, a + 1, a + cols + 1], -1), np.stack([a, a + cols + 1, a + cols], -1)])      # both sides folded along the same lines
    m.put(stuff, net.reshape(-1, 3), t, n.reshape(-1, 3), tint=top, vary=.08)
    m.put(stuff, low.reshape(-1, 3), t[:, ::-1], -n.reshape(-1, 3), tint=under or top, vary=.06)
    ring = lambda p: np.concatenate([p[0], p[1:, -1], p[-1, -2::-1], p[-2::-1, 0]])
    a, b = ring(net), ring(low)
    m.quads(stuff, np.stack([b[:-1], b[1:], a[1:], a[:-1]], 1), tint=under or top)


def curve(points, n=18):
    """n places along a smooth line through all of these points."""
    p = np.asarray(points, float)
    at = np.linspace(0, len(p) - 1, n)
    i = np.minimum(at.astype(int), len(p) - 2)
    f = (at - i)[:, None]
    a, b, c, d = (p[np.clip(i + k, 0, len(p) - 1)] for k in (-1, 0, 1, 2))
    return b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
