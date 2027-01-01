"""Fences for yards and bases: chain-link under barbed wire, its gates, steel pales, concrete planks, corrugated hoarding, strands of barbed wire and coils of razor wire.

A fence runs along points on the ground, (x, y) or (x, y, z). Walk it with the yard on your left and its arms, signs and spikes face out, as with m.along.
"""
import math

import numpy as np

from pictures.damage import spot
from shop import stuffs
from shop.colour import shade
from shop.mesh import Model, unit
from shop.solids import beam, box, distinct, lathe, rod, tube

from .fittings import bend, hang, spaced
from .steel import CONCRETE, bar
from .steel_more import _padlock, mark, sheeting
from .wear import band

stuffs.add("atlas_wire", "damage", 1., gain=1.1, metal=.6, dirt=.4, alpha="MASK", two=True)  # barbed wire and razor tape, cut out


def _path(points, close=False):
    p = np.array([(*q, 0.)[:3] for q in points], float)
    return np.concatenate([p, p[:1]]) if close else p


def _outward(p, close=False):
    """Which way is out at every point of a path, longer at the corners so that what hangs there stays parallel to the fence."""
    way = unit(np.diff(p, axis=0) * (1, 1, 0))
    out = np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1)
    first, last = (out[-1:], out[:1]) if close else (out[:1], out[-1:])
    both = np.concatenate([first, out]) + np.concatenate([out, last])
    return both * 2 / np.maximum((both * both).sum(1, keepdims=True), .6)


# wire ---------------------------------------------------------------------------------------------------------

def barbed(m, points=((-2, 0, 1), (2, 0, 1)), sag=.02, tint="#a29a8f", thread=True):
    """A strand of barbed wire through points. 10 triangles a length, 4 without the thread that keeps it in sight from far off."""
    (_, v0, _, v1), slide = spot("barbed"), m.rnd(0, 9)
    for a, b in zip(points, points[1:]):
        line = hang(a, b, sag + .01 * m.rnd(-1, 1), 2 if sag > .03 else 1)
        for p, q in zip(line, line[1:]):
            way, long = unit(q - p), math.dist(p, q) / 1.6
            up = unit(np.cross(np.cross(way, (0, 0, 1) if abs(way[2]) < .9 else (1, 0, 0)), way)) * .025
            uv = [(slide, v0 + .002), (slide + long, v0 + .002), (slide + long, v1 - .002), (slide, v1 - .002)]
            for e in (up, np.cross(way, up)):
                m.quads("atlas_wire", [[p - e, q - e, q + e, p + e]], uv, tint=tint)
            slide += long
        if thread:
            tube(m, "steel", line, .0024, 3, end="none", tint="grey")


def razor(m, points=((-2, 0, 0), (2, 0, 0)), r=.3, loops=4.5, tint="#a3a6a6", plain=False):
    """A coil of razor wire laid along points, its loops leaning against each other, resting on z. loops for each metre. 90 triangles a metre, plain 40."""
    p, (_, v0, _, v1) = _path(points), spot("razor")
    run = np.append(0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)))
    seg, count = (7, loops * .65) if plain else (10, loops)
    turns = max(2, round(run[-1] * count))
    t = np.arange(turns * seg + 1) / seg
    lean = np.sin(t * 2 * math.pi) * np.where(np.floor(t * 2) % 4 < 2, 1, -1) * r * .42
    size = r * np.interp(t, np.arange(turns + 1), m.dice.uniform(.88, 1.06, turns + 1))
    s = np.clip(t / turns * run[-1] + lean, 0, run[-1])
    mid = np.stack([np.interp(s, run, p[:, k]) for k in range(3)], -1)
    way = unit(np.stack([np.interp(s, (run[:-1] + run[1:]) / 2, np.diff(p[:, k]) / np.diff(run)) for k in range(3)], -1))
    side, a = unit(np.cross(way, (0, 0, 1.))), t * 2 * math.pi
    out = side * np.cos(a)[:, None] + np.array([0, 0, 1.]) * np.sin(a)[:, None]
    line = mid + out * size[:, None] + np.array([0, 0, 1.]) * (r * .96)
    wide = unit(way * .8 + out * np.where(np.floor(t) % 2, .6, -.6)[:, None]) * .036
    u = np.append(0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))) / 2.24
    uv = np.stack([np.stack([u, np.full(len(u), v)], -1) for v in (v1 - .002, v0 + .002)])
    m.grid("atlas_wire", np.stack([line + wide, line - wide]), unit(np.stack([out, out]) + (0, 0, .3)), uv, tint=tint)


# chain-link ---------------------------------------------------------------------------------------------------

def chainlink(m, points=((-6, 0), (6, 0)), high=2.2, gap=3., barbs=3, arms=1, gates=(), bent=.15, rail=True, signs=.15, close=False, tint=None, stuff="duct", plain=False):
    """A chain-link fence on steel posts: collars of concrete, top rail, strands of barbed wire on slanting arms, a bay pushed in here and there, a sign now and then.
    60 triangles a metre, plain 17. arms: 1 leans them out, -1 in, 0 upright. close joins its end to its start.

    gates: (which length of the path, metres along it to the gate's middle, width, degrees open).
    """
    p = _path(points, close)
    runs = _runs(p, gates)
    for k, run in enumerate(runs):
        ends, met = (True, True) if gates or not close else (False, False), close and k == len(runs) - 1          # where the last one ends the first one has its post
        _fence_run(m, run, ends, high, gap, barbs, arms, bent, rail, signs, dict(tint=tint, stuff=stuff), plain, met)
    for k, at, wide, open_ in gates:
        way = unit(p[k + 1] - p[k])
        a, b = (p[k] + way * (at + side * wide / 2) for side in (-1, 1))
        gate(m, a, b, high, open_, tint=tint, stuff=stuff, barbs=min(barbs, 2), plain=plain, posts=[_lonely(q, runs) for q in (a, b)])


def _lonely(q, runs):
    """Whether none of these lines ends at a point."""
    return all(math.dist(q, run[end]) > .01 for run in runs for end in (0, -1))


def _spare(m):
    """A model for what is there already: nobody sees it, but the chances are thrown all the same, so that whatever is drawn later stays as it was."""
    spare = Model("spare")
    spare.dice = m.dice
    return spare


def _runs(p, gates):
    """The path cut at its gates."""
    runs, now = [], [p[0]]
    for k, (a, b) in enumerate(zip(p, p[1:])):
        way = unit(b - a)
        for _, at, wide, _ in sorted(g for g in gates if g[0] == k):
            runs.append(now + [a + way * (at - wide / 2)])
            now = [a + way * (at + wide / 2)]
        now.append(b)
    return [distinct(r) for r in runs + [now] if np.linalg.norm(np.diff(r, axis=0), axis=1).sum() > .1]


def _fence_run(m, run, ends, high, gap, barbs, arms, bent, rail, signs, look, plain, met):
    posts = np.array(spaced(run, gap))
    out, tops = _outward(posts, not ends[0]), []
    for q, o, into in zip(posts, out, [m] * (len(posts) - 1) + [_spare(m) if met else m]):
        thick = np.linalg.norm(run - q, axis=1).min() < .01
        lean = np.array([m.rnd(-.02, .02), m.rnd(-.02, .02), 0]) * (not thick)
        tops.append(_post(into, q, o, high, thick, lean, arms if barbs else None, look, plain))
    for k, (a, b) in enumerate(zip(posts, posts[1:])):
        pushed = m.rnd(.15, .45) * m.pick((-1, 1)) * m.chance(bent) * (not plain)
        _bay(m, a, b, out[k], high, rail, pushed, look, plain)
        if m.chance(signs) and not pushed:
            _plate(m, a, b, high)
    foot, tip = np.swapaxes(np.array(tops), 0, 1)
    for j in range(barbs):
        barbed(m, foot + (tip - foot) * (j + 1) / barbs, .02, thread=not plain)


def _plate(m, a, b, high, w=.5):
    """A warning on the wire between two posts."""
    with m.along(a[:2], b[:2], (a[2] + b[2]) / 2):
        x, z = math.dist(a, b) / 2 + m.rnd(-.4, .4), high * .62
        box(m, "steel", (x - w / 2 - .01, -.046, z - .16), (x + w / 2 + .01, -.04, z + .16), 0, tint="white"), mark(m, "danger", x, z, w, y=-.046)


def _post(m, q, o, high, thick, lean, arms, look, plain):
    """One post with its collar, its cap and its arm. Gives the arm's foot and tip."""
    r, top = .045 if thick else .03, q + lean + (0, 0, high + .03)
    with m.at(*q):
        seg = 5 if plain else 8
        lathe(m, look["stuff"], [(r, -.1), (r, high), (r * 1.2, high + .01), (r * 1.1, high + .05), (0, high + .07)][::2 if plain else 1], seg=seg, limit=50, tint=look["tint"], vary=.04)
        if not plain:
            lathe(m, "cement", [(r * 3.6, -.08), (r * 3.2, .025), (0, .05)], seg=7, limit=30, vary=.06)
    if arms is None:
        return top, top
    tip = top + o * arms * .27 + (0, 0, .28 if arms else .4)
    bar(m, top - (0, 0, .05), tip, "flat" if plain else "l", .035, .035, .005, end="none", tint=look["tint"] or "silver", stuff=look["stuff"])
    return top + (tip - top) * .1, tip


def _bay(m, a, b, out, high, rail, pushed, look, plain):
    """The wire between two posts, its top rail, and the wire along its foot."""
    k = np.linspace(0, 1, 7)[:, None]
    dip = np.sin(k * math.pi) ** 2
    top = a + (b - a) * k + (0, 0, high - .02) + dip * (out * pushed * .55 - (0, 0, abs(pushed) * .45))
    if not pushed:
        m.quads("mesh", [[a + out * .034 + (0, 0, .04), b + out * .034 + (0, 0, .04), b + out * .034 + (0, 0, high), a + out * .034 + (0, 0, high)]])
        top = top[[0, -1]]
    else:
        v = np.linspace(0, 1, 6)[:, None, None]
        low = a + (b - a) * k + (0, 0, .04) + dip * (out * pushed * 1.2 + (0, 0, abs(pushed) * .9))
        net = low * (1 - v) + top * v + out * .034 + np.sin(v * math.pi) * dip * out * pushed
        m.grid("mesh", net, uv=np.stack([np.broadcast_to(k[:, 0] * math.dist(a, b), net.shape[:2]), np.broadcast_to(v[..., 0] * high, net.shape[:2])], -1))
    if rail:
        tube(m, look["stuff"], top, .021, 4 if plain else 6, end="none", tint=look["tint"])
    if not plain:
        tube(m, "steel", [a + out * .034 + (0, 0, .07), b + out * .034 + (0, 0, .07)], .003, 3, end="none", tint="silver")


def gate(m, a=(-2.5, 0), b=(2.5, 0), high=2.2, open=0., leaves=2, barbs=2, tint=None, stuff="duct", lock=True, plain=False, posts=(True, True)):
    """A pair of swinging gates (or one) between two points: pipe frames with a brace, chain-link, hinges, a wheel, a drop bolt, a chain and padlock when shut.
    1,000 triangles the pair, plain 400. open in degrees, outwards. posts: which of its two it brings along, False where a fence's own ends there."""
    a, b = _path((a, b))
    look, long = dict(tint=tint, stuff=stuff), math.dist(a[:2], b[:2])
    with m.along(a[:2], b[:2], a[2]):
        for x, own in zip((0, long), posts):
            _post(m if own else _spare(m), np.array([x, 0, 0.]), np.array([0, -1., 0]), high + .1, True, 0, None, look, plain)
        for k in range(leaves):
            with m.at(k * long, 0, 0, mirror=bool(k)), m.at(.07, 0, 0, turn=-open):
                _gate_leaf(m, long / leaves - .09, high, barbs, look, plain)
        if lock and open < 2 and not plain:
            x = long / leaves if leaves == 2 else long - .1
            t = np.linspace(0, 2 * math.pi, 11)
            tube(m, "steel", np.stack([x + .09 * np.cos(t), -.05 * np.sin(t), 1.05 + .03 * np.sin(t * 2)], -1), .012, 4, end="none", tint="charcoal"), _padlock(m, x + .02, -.06, 1.0)


def _gate_leaf(m, w, high, barbs, look, plain):
    """One leaf, hinged at x = 0."""
    lo, hi, pipe, seg = .1, high - .02, dict(tint=look["tint"], vary=.04), 4 if plain else 7
    tube(m, look["stuff"], bend([(w / 2, 0, lo), (w, 0, lo), (w, 0, hi), (0, 0, hi), (0, 0, lo), (w / 2, 0, lo)], .05, 2), .024, seg, end="none", **pipe)
    for p, q in (((0, 0, high * .52), (w, 0, high * .52)), ((0, 0, lo), (w, 0, high * .52))):
        tube(m, look["stuff"], [p, q], .018, seg, end="none", **pipe)
    m.quads("mesh", [[(0, -.02, lo), (w, -.02, lo), (w, -.02, hi), (0, -.02, hi)]])
    for z in (.3, high - .35):
        box(m, "steel", (-.07, -.035, z), (.03, .035, z + .06), 0, tint="charcoal")
    if barbs:
        for x in (.02, w / 2, w - .02):
            tube(m, look["stuff"], [(x, 0, hi), (x, 0, hi + .36)], .012, 4, tint=look["tint"])
        for j in range(barbs):
            barbed(m, [(0, 0, hi + .34 * (j + 1) / barbs), (w, 0, hi + .34 * (j + 1) / barbs)], thread=not plain)
    if not plain:
        rod(m, "steel", (w - .06, -.035, .02), (w - .06, -.035, .95), .011, 6, tint="charcoal")
        with m.at(w - .22, 0, .085, turn=90, tip=90):
            lathe(m, "rubber", [(0, -.025), (.085, -.025), (.085, .025), (0, .025)], seg=10)


# solid ones ---------------------------------------------------------------------------------------------------

def palisade(m, points=((-4, 0), (4, 0)), high=2.1, gap=2.75, step=.155, tint=None, stuff="duct", bent=.04, close=False, plain=False):
    """A fence of steel pales, each split into three points at the top, on two rails. 110 triangles a metre, plain 47. bent: the share of pales knocked askew."""
    p, look = _path(points, close), dict(tint=tint, vary=.04)
    for a, b in zip(p, p[1:]):
        long = math.dist(a, b)
        with m.along(a[:2], b[:2], a[2]):
            for x in np.linspace(0, long, max(1, math.ceil(long / gap)) + 1):
                bar(m, (x, .09, -.1), (x, .09, high - .1), "box" if plain else "i", .1, .07, up=(0, 1, 0), tint=tint or "silver", stuff=stuff)
            for z in (.35, high - .45):
                beam(m, stuff, (0, .03, z), (long, .03, z), .05, .05, None, 0, 9., "none", **look)
            x = np.arange(step / 2, long, step)
            q, t = _pale(high, plain)
            tilt = np.where(m.dice.random(len(x)) < bent, m.dice.normal(0, .12, len(x)), m.dice.normal(0, .004, len(x)))[:, None]
            up = np.broadcast_to(q[:, 2], (len(x), len(q)))
            at = np.stack([q[:, 0] + x[:, None] + (up - .35) * tilt, np.broadcast_to(q[:, 1], up.shape) + np.abs(tilt) * (up - .35) * .8, up], -1)
            m.put(stuff, at.reshape(-1, 3), (t[None] + np.arange(len(x))[:, None, None] * len(q)).reshape(-1, 3), tint=tint)


def _pale(high, plain):
    """One pale's points and triangles: a shallow fold with a flat back, its top cut into three spikes."""
    w, z = .034, high - .13
    if plain:
        p = [(-w, 0, .08), (w, 0, .08), (w, 0, z), (-w, 0, z), (0, 0, high)]
        t = [(0, 1, 2), (0, 2, 3), (3, 2, 4)]
        return np.array(p + [(x, y + .00002, z) for x, y, z in p]), np.array(t + [(a + 5, c + 5, b + 5) for a, b, c in t])          # so thin that no look gets in between
    p = [(-w, 0, .08), (0, -.02, .08), (w, 0, .08), (-w, 0, z), (0, -.02, z), (w, 0, z),
         (-w * 1.35, -.012, high - .03), (0, -.03, high), (w * 1.35, -.012, high - .03), (-w * .45, -.011, z), (w * .45, -.011, z)]
    t = [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (0, 3, 5), (0, 5, 2), (3, 4, 5), (3, 9, 6), (9, 10, 7), (10, 5, 8)]
    return np.array(p + [(x, y + .001, z) for x, y, z in p]), np.array(t + [(b + 11, a + 11, c + 11) for a, b, c in t[-3:]])


def slabs(m, points=((-5, 0), (5, 0)), high=2., gap=2.5, tint=CONCRETE, stuff="concrete", fallen=.06, age=.6, spikes=False, close=False, plain=False):
    """A fence of concrete planks dropped between slotted posts, streaked and stained, a top plank gone here and there. 60 triangles a metre, plain 43.
    spikes sets angle irons on the posts with three strands of barbed wire."""
    p = _path(points, close)
    for k, (a, b) in enumerate(zip(p, p[1:])):
        long = math.dist(a, b)
        xs, planks = np.linspace(0, long, max(1, math.ceil(long / gap - .01)) + 1), max(2, round(high / .42))
        with m.along(a[:2], b[:2], a[2]):
            for x in xs:
                box(m, stuff, (x - .065, -.06, -.15), (x + .065, .09, high + .05 - .003 * k), 0 if plain else .012, 1.2, tint=tint, vary=.05)          # two stand at a corner
            for x0, x1 in zip(xs, xs[1:]):
                short = m.chance(fallen)
                for k in range(planks - short):
                    y, z = m.rnd(-.005, .005), high * k / planks
                    box(m, stuff, (x0 + .05, y - .02, z - .02 * (k == 0)), (x1 - .05, y + .035, z + high / planks - .008), 0, 1.3, hide="lr", tint=tint, vary=.06)
                top = high * (planks - short) / planks - .02                                       # a tongue in the joints, or daylight would show through them
                m.quads(stuff, [[(x0, .003, 0), (x1, .003, 0), (x1, .003, top), (x0, .003, top)], [(x1, .012, 0), (x0, .012, 0), (x0, .012, top), (x1, .012, top)]], tint=shade(tint, .5))
            if age:
                band(m, "streaks", .07, long - .07, high - .01, high * .55, age, -.028), band(m, "splash", .07, long - .07, 0, .45, age, -.03)
            if spikes:
                _spikes(m, xs, high, plain)


def _spikes(m, xs, high, plain):
    """Angle irons leaning out from the tops of posts, and the wire on them."""
    for x in xs:
        bar(m, (x, 0, high - .1), (x, 0, high + .1), "l", .04, t=.005, end="none"), bar(m, (x, 0, high + .1), (x, -.26, high + .36), "l", .04, t=.005)
    for j in (.35, .68, 1):
        barbed(m, [(x, -.26 * j, high + .1 + .26 * j) for x in xs], thread=not plain)


def hoarding(m, points=((-5, 0), (5, 0)), high=2.3, kinds=("wave", "rib"), tints=("silver", "sky", "silver", "#b9a58c", "aqua"), sheet=1.8, lean=3., age=.9, posts=True, close=False, plain=True):
    """A hoarding of second-hand corrugated sheets, no two alike, on timber posts and rails: 170 triangles a metre, or 800 with plain=False (dents and rust for close up)."""
    p = _path(points, close)
    for a, b in zip(p, p[1:]):
        long, x = math.dist(a, b), 0.
        with m.along(a[:2], b[:2], a[2]):
            while x < long - .2:
                w, h, kind = min(sheet * m.rnd(.7, 1.15), long - x), high * m.rnd(.9, 1.06), m.pick(kinds)
                with m.at(x, -.012 * m.rnd(0, 1.5), m.rnd(-.02, .03), lean=m.dice.normal(0, lean * .3), tip=abs(m.dice.normal(0, lean * .3))):
                    sheeting(m, 0, w + .05, 0, h, kind, tint=m.pick(tints), age=age, dents=1., screws=0, back="ribs", plain=plain)
                x += w
            for x in np.arange(.15, long, 2.) if posts else ():
                beam(m, "dock", (x, .14, -.2), (x + m.rnd(-.04, .04), .14, high * .97), .09, .09, None, 0, 1.3, vary=.08)
            for z in (high * .25, high * .82) if posts else ():
                beam(m, "dock", (0, .075, z), (long, .075, z + m.rnd(-.04, .04)), .04, .09, None, 0, 2.5, vary=.08)
