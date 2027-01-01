"""Timber, tin and cloth for the villas of Islas del Sol that live on their galleries: sawn rails and friezes, posts, brackets, outside stairs, roofs of seamed sheet, a small
pavilion, and what is hung between the posts for a feast. All of it is drawn with the few faces one sees."""
import math

import numpy as np

from parts import cloth
from parts.mouldings import blocks
from parts.roofs import laid
from parts.wear import stain, weathered
from shop.colour import to_eye
from shop.mesh import unit
from shop.outline import clip, upright
from shop.solids import beam, floor, lathe, sweep

FRETS = {  # the bars in a cell one wide and one high: x0, z0, x1, z1
    "cross": [(0, 0, 1, 1), (0, 1, 1, 0)],
    "union": [(0, 0, 1, 1), (0, 1, 1, 0), (.5, 0, .5, 1)],
    "diamond": [(0, .5, .5, 1), (.5, 1, 1, .5), (1, .5, .5, 0), (.5, 0, 0, .5)],
    "picket": [(.5, 0, .5, 1)],
    "sun": [(.5, 0, 0, .5), (.5, 0, .18, 1), (.5, 0, .5, 1), (.5, 0, .82, 1), (.5, 0, 1, .5)],
    "gate": [(.25, 0, .25, 1), (.75, 0, .75, 1), (.25, .3, .75, .3), (.25, .7, .75, .7)],
}


def laths(m, bars, y=0., deep=.03, wide=.032, tint="white", stuff="gloss", back=True, tips=False):
    """Thin sawn bars in a wall's frame, each from x0, z0 to x1, z1, their faces at y, one number or one for each. 8 triangles each, without back 6, and 4 more with
    tips, which close their ends."""
    s = np.asarray(bars, float).reshape(-1, 4)
    a, b = s[:, :2], s[:, 2:]
    way = (b - a) / np.maximum(np.linalg.norm(b - a, axis=1), 1e-6)[:, None]
    off = np.stack([-way[:, 1], way[:, 0]], -1) * wide / 2
    at = lambda p, far: np.insert(p, 1, far, 1)
    low0, low1, top0, top1 = a - off, b - off, a + off, b + off
    f, k = y, y + deep
    faces = [(at(low0, f), at(low1, f), at(top1, f), at(top0, f)), (at(top0, f), at(top1, f), at(top1, k), at(top0, k)), (at(low0, k), at(low1, k), at(low1, f), at(low0, f))]
    if back:
        faces.append((at(low1, k), at(low0, k), at(top0, k), at(top1, k)))
    q = np.concatenate([np.stack(v, 1) for v in faces])
    long = np.linalg.norm(q[:, 1] - q[:, 0], axis=1)
    slide = m.dice.uniform(0, 5, (len(q), 1, 2))
    uv = np.stack([np.stack([np.zeros(len(q)), long, long, np.zeros(len(q))], -1), np.tile([0, 0, wide, wide], (len(q), 1))], -1) + slide
    m.quads(stuff, q, uv, tint=tint, vary=.04)
    if tips:
        left, right = [at(low0, k), at(low0, f), at(top0, f), at(top0, k)], [at(low1, f), at(low1, k), at(top1, k), at(top1, f)]
        m.quads(stuff, np.concatenate([np.stack(left, 1), np.stack(right, 1)]), tint=tint)


def fret(m, a, b, z0, z1, pattern="cross", cell=.55, tint="white", frame=.05, wide=.032, cap=0., posts=False, stuff="gloss", ends=False):
    """Sawn bars in a frame from a to b (x, y), between z0 and z1: a railing when it has a cap, which is how wide its hand rail is, or the band under a gallery's beam.
    posts puts an upright between every two cells, ends closes the frame where no post hides it."""
    long = math.dist(a, b)
    count = max(1, round(long / cell))
    x, lo, hi, t = np.linspace(0, long, count + 1), z0 + frame / 2, z1 - frame / 2, .034
    bars = [(p + u * (q - p), lo + v * (hi - lo), p + r * (q - p), lo + s * (hi - lo)) for p, q in zip(x, x[1:]) for u, v, r, s in FRETS[pattern]]
    bars += [(p, lo, p, hi) for p in x[1:-1]] if posts else []
    with m.along(a, b):
        laths(m, bars, -t / 2 + .004 + .0034 * (np.arange(len(bars)) % 3), t - .012, wide, tint, stuff)       # no two bars that cross in one plane
        half = max(cap / 2, t / 2)
        o = 0 if ends else .02                                   # into the posts: where one stands askew to the rail its open end would show
        blocks(m, stuff, [(-o, -t / 2 - .006, z0), (-o, -half, z1 - frame)], [(long + o, t / 2 + .006, z0 + frame), (long + o, half, z1)], "klrftb" if ends else "kftb", tint)


def post(m, x, y, z0, z1, w=.13, tint="white", stuff="gloss", turned=False, rail=.98, seg=7):
    """A gallery's post with a foot and a moulded head: square, 32 triangles, or turned between two square blocks, 160."""
    half = w / 2
    lo, hi = [(x - half - .025, y - half - .025, z0), (x - half - .022, y - half - .022, z1 - .09)], [(x + half + .025, y + half + .025, z0 + .2), (x + half + .022, y + half + .022, z1)]
    if not turned:
        blocks(m, stuff, [(x - half, y - half, z0)], [(x + half, y + half, z1)], "klrf", tint), blocks(m, stuff, lo, hi, "klrftb", tint)
        return
    low, top = z0 + rail, z1 - .5
    blocks(m, stuff, [(x - half, y - half, z0), (x - half, y - half, top)], [(x + half, y + half, low), (x + half, y + half, z1)], "klrftb", tint), blocks(m, stuff, lo, hi, "klrftb", tint)
    tall = top - low
    line = [(.7, 0), (.95, .05), (.62, .11), (.86, .3), (.8, .55), (.56, .84), (.95, .9), (.62, .95), (.7, 1)]
    lathe(m, stuff, [(r * half, low + t * tall) for r, t in line], x, y, 0, seg, limit=60, tint=tint)


BRACKETS = {
    "scroll": [(1, 0), (1, -.1), (.8, -.13), (.66, -.3), (.42, -.3), (.3, -.52), (.3, -.7), (.13, -.78), (.1, -1), (0, -1)],
    "fan": [(1, 0), (1, -.08), (.72, -.16), (.5, -.3), (.3, -.5), (.16, -.72), (.08, -1), (0, -1)],
}


def bracket(m, x, y, z, out, size=.42, kind="scroll", tint="white", thick=.045, stuff="gloss"):
    """A sawn bracket in the corner between a post at x, y and a beam whose underside is at z, reaching the way out points. 32 triangles."""
    way = unit(np.array([*out, 0.], float))
    side = np.array([way[1], -way[0], 0]) * thick / 2
    edge = np.array(BRACKETS[kind]) * size
    p = np.array([x, y, z]) + edge[:, :1] * way + edge[:, 1:] * (0, 0, 1.)
    corner = np.tile([x, y, z], (len(p) - 1, 1)).astype(float)
    a, b = p[:-1], p[1:]
    for s, order in ((side, (0, 2, 1)), (-side, (0, 1, 2))):
        tri = np.stack([(corner, a, b)[k] + s for k in order], 1)
        m.put(stuff, tri, np.arange(len(tri) * 3).reshape(-1, 3), None, None, tint=tint)
    a, b = np.vstack([a, b[-1:]]), np.vstack([b, corner[:1]])
    m.quads(stuff, np.stack([a + side, a - side, b - side, b + side], 1)[:, ::-1], tint=tint)


def gallery(m, a, b, z0, z1, at, rail="union", frieze="cross", tint="white", open_=(), turned=False, w=.13, ends=(True, True), high=.95, band=.3, brackets=.42, cap=.09, cell=.55, kind="scroll", sawn=1.05):
    """One side of a gallery from a to b (x, y), outside to the right, between its floor at z0 and the underside of its beam at z1. at: how far from a its posts
    stand. open_ counts the bays without a rail. A band of sawn work and brackets hang under the beam; sawn is how wide its cells are against their height."""
    p, q = np.asarray(a, float), np.asarray(b, float)
    way = (q - p) / np.linalg.norm(q - p)
    spots = [p + way * s for s in at]
    for s in spots[not ends[0]:len(spots) - (not ends[1])]:      # a post at a corner belongs to one of the two sides that meet there
        post(m, *s, z0, z1, w, tint, turned=turned)
    beside = [0] * (not ends[0]) + [len(spots) - 2] * (not ends[1])          # bays that run past the other side's post, which doesn't hide the ends of their rails
    for k, (s, t) in enumerate(zip(spots, spots[1:])):
        s, t = s + way * w / 2, t - way * w / 2
        if rail and k not in open_:
            fret(m, s, t, z0 + .1, z0 + high, rail, cell, tint, cap=cap, ends=k in beside)
        if frieze:
            fret(m, s, t, z1 - band, z1, frieze, band * sawn, tint, frame=.035, wide=.022, ends=k in beside)
        if brackets:
            for o, d in ((s, way), (t, -way)):
                bracket(m, *o, z1 - band * bool(frieze), d, min(brackets, math.dist(s, t) * .42), kind, tint)


def flight(m, a, b, z0, z1, wide=1.1, tint="white", tread="varnish", tread_tint=None, rail=.95, sides=(0, 1), rise=.185):
    """An outside stair of timber that climbs from a, at z0, to b, at z1, seen from its outer side: two strings, open treads, hand rails with a bar on every step.
    It is wide metres deep behind the line from a to b. 32 triangles a step."""
    long, tall = math.dist(a, b), z1 - z0
    count = round(tall / rise)
    going, up = long / (count - 1), tall / count
    with m.along(a, b, z0):
        k = np.arange(count - 1)[:, None]
        blocks(m, tread, np.hstack([k * going - .02, 0 * k + .05, (k + 1) * up - .045]), np.hstack([(k + 1) * going + .02, 0 * k + wide - .05, (k + 1) * up]), "klrftb", tread_tint or tint)
        for y in (.025, wide - .025):
            beam(m, "gloss", (-.1, y, -.0), (long, y, tall - .16), .05, .27, bevel=0, cut=3., tint=tint)
        for s in sides:
            y = .03 if s == 0 else wide - .03
            x = (np.arange(count - 1) + .5) * going
            z = (x / going + .5) * up
            laths(m, np.stack([x, z, x, z + rail], -1), y - .015, .03, .03, tint)
            beam(m, "gloss", (0, y, up + rail), (long, y, tall + rail), .08, .05, bevel=0, cut=9., tint=tint)
            blocks(m, "gloss", [(-.06, y - .055, 0), (long - .05, y - .055, tall - .3)], [(.05, y + .055, rail + .32), (long + .06, y + .055, tall + rail + .12)], "klrftb", tint)


def _rusty(m, flat, age):
    """Streaks of rust down a slope, none of them past its edges."""
    x0, x1 = flat[:, 0].min(), flat[:, 0].max()
    for _ in range(round((x1 - x0) * age * .6 * (age > .2))):
        x, wide = m.rnd(x0 + .4, x1 - .4), m.rnd(.25, .6)
        (a, b), (c, d) = upright(flat, x - wide / 2), upright(flat, x + wide / 2)
        foot, top = max(a, c) + .03, min(b, d) - m.rnd(.03, .4)
        if top - foot > .5:
            long = min(top - foot, m.rnd(.8, 2.2))
            stain(m, m.pick(("rustwide", "rustrun", "drip")), x, top - long / 2, wide, long, .5 * age + .2, .012, flat=True)


def tin(m, corners, tint="silver", gap=.52, high=.035, age=.4, under=None, lip="white", deep=.15, over=.5, stuff="steel", rakes=""):
    """A slope of seamed sheet, its corners as roofs.cover wants them: the eave first, left to right from outside. Every pan has faded in its own way. With lip a
    board closes its eave, deep high, and its underside is drawn for the last over metres. rakes puts a board up its left (l) or right (r) edge too.
    8 triangles a seam and 6 a pan."""
    with laid(m, corners) as flat:
        (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
        at = np.linspace(x0, x1, max(1, round((x1 - x0) / gap)) + 1)
        for a, b in zip(at, at[1:]):
            floor(m, stuff, clip(np.array([(a, y0 - 1), (b, y0 - 1), (b, y1 + 1), (a, y1 + 1)]), flat), 0, (), 2.2, tint=tuple(to_eye(weathered(m, tint, .03 + age * .08))))
        rows = []
        for x in np.clip(at, x0 + .02, x1 - .02):
            a, b = upright(flat, x)
            if b - a > .05:
                rows += [[(x - .016, a, 0), (x - .006, a, high), (x - .006, b, high), (x - .016, b, 0)], [(x + .006, a, high), (x + .016, a, 0), (x + .016, b, 0), (x + .006, b, high)],
                         [(x - .006, a, high), (x + .006, a, high), (x + .006, b, high), (x - .006, b, high)], [(x - .016, a, 0), (x + .016, a, 0), (x + .006, a, high), (x - .006, a, high)]]
        q = np.array(rows)
        m.quads(stuff, q, q[..., :2], tint=tint)
        _rusty(m, flat, age)
        if under:
            foot = clip(np.array([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x1 + 1, y0 + over), (x0 - 1, y0 + over)]), flat)
            floor(m, "gloss", foot, -.03, cut=4., flip=True, tint=under)
    if lip:
        a, b = np.asarray(corners[0], float), np.asarray(corners[1], float)
        edges = [(a, b)] + [(np.asarray(corners[-1], float), a)] * ("l" in rakes) + [(b, np.asarray(corners[2], float))] * ("r" in rakes)
        for p, q in edges:
            beam(m, "gloss", p - (0, 0, deep / 2 - .01), q - (0, 0, deep / 2 - .01), .03, deep, bevel=0, cut=5., tint=lip)


def spike(m, x, y, sides, r, z0, z1, tint="silver", trim="white", bell=.0, first=0., stuff="steel", under=None, knob=True):
    """A pointed roof over a pavilion with so many sides, its eave r from the middle at z0 and its point at z1, a roll over each hip. bell sweeps its foot out."""
    a = np.radians(first + 360 / sides * np.arange(sides + 1))
    steps = [(1, 0), (.52, .48 - bell * .16), (.06, .94)] if bell else [(1, 0), (.06, .94)]
    net = np.array([[(x + r * s * math.cos(v), y + r * s * math.sin(v), z0 + (z1 - z0) * t) for v in a] for s, t in steps])
    for k in range(sides):
        m.grid(stuff, net[:, k:k + 2], None, net[:, k:k + 2, :2] * .7 + net[:, k:k + 2, 2:] * (0, .7), tint=tuple(to_eye(weathered(m, tint, .05))))
        way = net[::-1, k][::-1]
        sweep(m, stuff, [(.03, -.014), (0, .035), (-.03, -.014)], way, ring_closed=False, caps="", cut=9., tint=tint)
    sweep(m, "gloss", [(-.02, -.14), (.02, -.14), (.02, .01), (-.02, .01)], net[0, :-1][::1], closed=True, cut=9., limit=20, tint=trim)
    if under:
        floor(m, "gloss", net[0, :-1, :2], z0 - .02, cut=9., flip=True, tint=under)
    if knob:
        high = (z1 - z0) * .94 + z0
        lathe(m, "gloss", [(r * .07, high - .02), (r * .05, high + .08), (.09, high + .12), (.03, high + .2), (.07, high + .32), (.03, high + .42), (.012, high + .5), (0, high + .8)], x, y, 0, 8, limit=60, tint=trim)


def garland(m, a, b, drop=.28, high=.2, tint="white", folds=6):
    """White cloth slung from post to post, and a bow where it is tied. 36 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, folds + 1)[None, :, None]
    sag = 4 * t * (1 - t)
    top = a + (b - a) * t - (0, 0, drop) * sag
    low = top - (0, 0, 1.) * (.05 + high * sag)
    out = unit(np.cross(b - a, (0, 0, 1.)))
    cloth.sheet(m, np.concatenate([top, (top + low) / 2 + out * .05 * sag, low]), "plain", tint)
    for s in (-1, 1):
        q = [[a + unit(b - a) * .05 * s * k + out * .03 - np.array([0, 0, .3 * row]) for k in (.2, 1 + .6 * row)] for row in (0, 1)]
        cloth.sheet(m, q if s > 0 else [r[::-1] for r in q], "plain", tint)


def pavilion(m, x, y, r=1.7, z=.3, high=2.6, sides=8, roof="silver", tint="white", open_=(0,), turn=22.5, rail="cross", floor_tint="white", step=.16, up=1.5, bell=1., band="cross"):
    """A little summer house with so many sides: a deck, turned posts, a rail but on the sides named in open_, a band of fretwork, a bell-shaped roof. 2,300 triangles."""
    a = np.radians(turn + 360 / sides * np.arange(sides))
    ring = [(x + r * math.cos(v), y + r * math.sin(v)) for v in a]
    sweep(m, "gloss", [(-.03, 0), (.06, 0), (.06, step), (-.03, step)], [(*p, z) for p in ring], closed=True, cut=9., limit=20, tint=tint)
    floor(m, "gloss", ring, z + step + .005, cut=9., tint=floor_tint)
    top = z + step + high
    for k, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
        gallery(m, p, q, z + step, top, (0, math.dist(p, q)), rail, band, tint, (0,) if k in open_ else (), False, .1, (True, False), .9, .3, .3)
    sweep(m, "gloss", [(-.07, 0), (.07, 0), (.07, .14), (-.07, .14)], [(*p, top) for p in ring], closed=True, cut=9., limit=20, tint=tint)
    spike(m, x, y, sides, r + .38, top + .1, top + .1 + up, roof, tint, bell, turn, under="#cfe3ea")
