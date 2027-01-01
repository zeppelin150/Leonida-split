"""The roofs of the clapboard houses: shapes that the shared parts don't give, with boards along their edges that cost less, and what lies on them.

A slope is a plane's corners, counter-clockwise seen from outside, its eave first. All of these give their slopes back, for what comes on top.
"""
import math
from contextlib import contextmanager

import numpy as np

from parts import rooftop, roofs, roofs_more
from parts.wear import band, patches, stain
from shop.mesh import unit
from shop.outline import span
from shop.solids import beam, lathe, sweep, tube

from . import houses_worn as worn
from .houses_light import corner, rafters
from .houses_shell import EDGE, FRONT, lapped, sides, wall


# what covers a slope -------------------------------------------------------------------------------------------

def lay(m, style, slope):
    """A slope's sheets or shingles, and its rust."""
    with no_rust(m):
        style.lay(m, slope)
    if style.age > .15 and style.finish in ("seam", "crimp"):
        rusted(m, slope, style.age)


@contextmanager
def no_rust(m):
    """While this lasts sheets come without the rust that the shared roofs give them: beside a valley, where a slope gets wider on its way up, theirs runs on
    into the loft."""
    put = m.put
    m.put = lambda stuff, *shape, **look: None if stuff == "rustspots" else put(stuff, *shape, **look)
    try:
        yield
    finally:
        del m.put


def rusted(m, slope, age):
    """Rust where the sea air finds it: along the eave, where water stands behind the laps, on a few sheets that were cheaper than the rest, and in runs
    below a nail here and there. It stops at every edge."""
    with roofs.laid(m, slope) as flat, m.at(tip=-90):
        (left, _), (right, high) = flat.min(0), flat.max(0)
        off = _beyond(flat)
        patches(m, "rustspots", left + .03, right - .03, .01, min(high - .02, .3 + .45 * age), age * .5, holes=off, cut=.5, low=age)
        for _ in range(round((right - left) * high * age * .05 + m.rnd(0, .6))):
            x, tall = m.rnd(left + .1, right - .8), m.rnd(.3, .6) * high
            foot = m.rnd(.05, high - tall - .05)
            patches(m, "rustspots", x, x + .62, foot, foot + tall, .2 + .45 * age, holes=off, cut=.31, low=.5, big=.5)
        for _ in range(round((right - left) * age * .5) if high > 1.2 else 0):
            _run_of_rust(m, flat, high, age)


def _run_of_rust(m, flat, high, age):
    """What one nail has let run down the sheet below it."""
    tall = m.rnd(.35, .8)
    top = m.rnd(tall + .05, high - .1)
    (a, b), (c, d) = (span(flat, v) or (0, 0) for v in (top, top - tall))
    left, right = max(a, c) + .12, min(b, d) - .12
    if right > left:
        stain(m, "rustrun", m.rnd(left, right), top, m.rnd(.12, .22), tall, .35 + .4 * age, -.0068)


def _beyond(flat, step=.5):
    """Blocks over everything in a slope's square that is not the slope."""
    (x0, y0), (x1, y1), out = flat.min(0), flat.max(0), []
    for y in np.arange(y0, y1, step):
        ends = np.array([span(flat, np.clip(v, y0 + 1e-4, y1 - 1e-4)) for v in (y, y + step)])
        a, b = ends[:, 0].max() + .02, ends[:, 1].min() - .02
        out += [(x0 - 1, y - .01, a, y + step + .01), (b, y - .01, x1 + 1, y + step + .01)]
    return out


# shapes --------------------------------------------------------------------------------------------------------

def put_up(m, style, planes, hips=(), rakes=(), high=.19):
    """A roof from planes. Each plane's corners run counter-clockwise seen from outside, its eave first.

    hips are (plane, plane, from, to): what covers the line where two planes meet, a ridge too. rakes are (from, to, way out): boards up an open end.
    The boards along eaves and rakes have fewer edges than the shared roofs give them.
    """
    for p in planes:
        lay(m, style, p)
        _eave(m, style, p[0], p[1], high)
    for j, k, a, b in hips:
        if a[2] < b[2]:                                                       # over the corner of two eaves its square end would stick out on either side
            a = np.asarray(a, float) + unit(np.subtract(b, a)) * .11
        roofs.cap(m, style.finish, a, b, roofs.normal(planes[j]), roofs.normal(planes[k]), style.tint)
    for a, b, out in rakes:
        _rake(m, style, a, b, out, high)
    return planes


def _eave(m, style, a, b, high):
    """The board along an eave and the strip of metal that drips over it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    drop, out = np.array([0, 0, high / 2 + .004]), unit(np.cross(b - a, (0, 0, 1.)))
    beam(m, "gloss", a - drop, b - drop, .028, high, bevel=.004, cut=3, tint=style.trim, vary=.03)
    worn.board(m, a - drop + out * .014, b - drop + out * .014, out, high - .012, style.age, .15 + .4 * style.age, 1.)
    beam(m, "seam", a + out * .02, b + out * .02, .05, .012, bevel=0, cut=3, tint="silver")


def _rake(m, style, a, b, out, high):
    """The board up a slope's open end, with a strip of flashing over it. out is the way that end looks."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), np.array([*out, 0.])
    way = unit(b - a)
    up = unit(np.array([0, 0, 1.]) - way * way[2])
    lap = out * (.016 if a[0] + a[1] > b[0] + b[1] else .012)                # of two boards that meet at the top, one goes over the other
    board, strip = lap - up * (high / 2 + .002), lap - out * .032 + up * .0115
    beam(m, "gloss", a + board - way * .02, b + board + way * .004, .03, high, up=up, bevel=.004, cut=3, tint=style.trim, vary=.03)
    worn.board(m, a + board + out * .015, b + board + out * .015, out, high - .012, style.age, .15 + .4 * style.age, 1.)
    beam(m, "seam", a + strip, b + strip, .1, .035, up=up, bevel=0, cut=3, tint=style.tint if style.finish in ("seam", "crimp") else "silver")


def hipped(m, style, w, d, z, rise, over=.45):
    """Four slopes over a house w by d whose walls end at z: front, left, back, right. The ridge runs the long way; on a square they meet in a point."""
    k, x, y = rise / (min(w, d) / 2), w / 2 + over, d / 2 + over
    low, top, h, g = z + style.thick - over * k, z + style.thick + rise, max(w - d, 0) / 2, max(d - w, 0) / 2
    a, b, c, e = (x, y, low), (-x, y, low), (-x, -y, low), (x, -y, low)
    if w == d:
        t, hips = (0, 0, top), [(0, 1, b, (0, 0, top)), (1, 2, c, (0, 0, top)), (2, 3, e, (0, 0, top)), (3, 0, a, (0, 0, top))]
        planes = [[a, b, t], [b, c, t], [c, e, t], [e, a, t]]
    elif w > d:
        r, l = (h, 0, top), (-h, 0, top)
        planes, hips = [[a, b, l, r], [b, c, l], [c, e, r, l], [e, a, r]], [(0, 1, b, l), (1, 2, c, l), (2, 3, e, r), (3, 0, a, r), (0, 2, l, r)]
    else:
        f, r = (0, g, top), (0, -g, top)
        planes, hips = [[a, b, f], [b, c, r, f], [c, e, r], [e, a, f, r]], [(0, 1, b, f), (1, 2, c, r), (2, 3, e, r), (3, 0, a, f), (1, 3, r, f)]
    return put_up(m, style, planes, hips)


def ell(m, style, w, d, z, rise, wing, out, over=.45, rake=.35):
    """The roof of an L: a hip over a house w by d whose walls end at z, and a gable that runs forward from its left end, in line with the house's side.

    wing is how wide that part is, out how far its front wall stands before the house's. All slopes are equally steep, and w is more than d.
    """
    k, e, f, h, g = rise / (d / 2), w / 2 + over, d / 2 + over, (w - d) / 2, wing / 2 + over
    low, top, tip = z + style.thick - over * k, z + style.thick + rise, d / 2 + out + rake
    a, b, c, r, l = (e, f, low), (-e, -f, low), (e, -f, low), (h, 0, top), (-h, 0, top)
    v, p, u = (2 * g - e, f, low), (g - e, f - g, low + g * k), (-e, f - g, low)               # a valley goes from v up to p, where the gable's ridge ends
    n, s, t = (-e, tip, low), (2 * g - e, tip, low), (g - e, tip, low + g * k)
    planes = [[a, v, p, l, r], [u, b, l, p], [b, c, r, l], [c, a, r], [n, u, p, t], [v, s, t, p]]
    hips = [(0, 3, a, r), (0, 1, p, l), (1, 2, b, l), (2, 3, c, r), (0, 2, l, r), (4, 5, p, t)]
    put_up(m, style, planes, hips, [(n, t, (0, 1)), (s, t, (0, 1))])
    roofs_more.valley(m, v, p, roofs.normal(planes[0]), roofs.normal(planes[5]), style.finish, tint=style.tint)
    return planes


def winged(m, style, w, d, z, rise, wings, main="hip", over=.42):
    """The shared roof with gables running out of its front slope, each (middle in x, width, how far its walls stand out). Gives the slopes of the main roof
    and those of the wings."""
    with no_rust(m):
        planes = roofs_more.winged(m, w, d, z, rise, style, wings, main, over=over)
    k, f, small = rise / (d / 2), d / 2 + over, []
    low = z + style.thick - over * k
    for x, wide, out in wings:
        half, tip = wide / 2 + over, f + out
        up = min(half * k, rise + over * k - .02)
        back, top = f - up / k, low + up
        small += [[(x + half, f, low), (x + half, tip, low), (x, tip, top), (x, back, top)], [(x - half, tip, low), (x - half, f, low), (x, back, top), (x, tip, top)]]
    for p in planes + small:
        rusted(m, p, style.age)
    return planes, small


def gabled(m, style, half, front, back, z, rise, over=.45, rake=.4):
    """Two slopes with their gables to the street and the yard: the walls stand at x = half either way, from y = back to y = front, and end at z."""
    eave, top, e, y1, y0 = z + style.thick - over * rise / half, z + style.thick + rise, half + over, front + rake, back - rake
    planes = [[(e, y0, eave), (e, y1, eave), (0, y1, top), (0, y0, top)], [(-e, y1, eave), (-e, y0, eave), (0, y0, top), (0, y1, top)]]
    rakes = [((s * e, y, eave), (0, y, top), (0, out)) for s in (1, -1) for y, out in ((y1, 1), (y0, -1))]
    return put_up(m, style, planes, [(0, 1, (0, y0, top), (0, y1, top))], rakes, .2)


def clipped(m, style, half, front, back, z, rise, clip=.42, over=.45, rake=.4, both=True):
    """A gable roof whose ridge runs along y, with the points of its gables cut off by small slopes of their own.

    The walls stand at x = half either way, from y = back to y = front, and end at z. clip is the share of the rise that is cut off.
    """
    k = rise / half
    eave, top, e = z + style.thick - over * k, z + style.thick + rise, half + over
    cut, y1, y0, x = z + style.thick + rise * (1 - clip), front + rake, back - rake, half * clip             # x: how far out from the middle the cut starts
    deep = rise * clip / (k * 1.15)                                                           # how far back along the ridge it reaches
    f, b = (0, y1 - deep, top), (0, y0 + deep if both else y0, top)
    planes = [[(e, y0, eave), (e, y1, eave), (x, y1, cut), f, b] + [(x, y0, cut)] * both,
              [(-e, y1, eave), (-e, y0, eave)] + [(-x, y0, cut)] * both + [b, f, (-x, y1, cut)], [(x, y1, cut), (-x, y1, cut), f]]
    hips = [(0, 2, (x, y1, cut), f), (1, 2, (-x, y1, cut), f), (0, 1, b, f)]
    if both:
        planes.append([(-x, y0, cut), (x, y0, cut), b])
        hips += [(0, 3, (x, y0, cut), b), (1, 3, (-x, y0, cut), b)]
    inner = (x, cut) if both else (0, top)
    rakes = [((s * e, y1, eave), (s * x, y1, cut), (0, 1)) for s in (1, -1)] + [((s * e, y0, eave), (s * inner[0], y0, inner[1]), (0, -1)) for s in (1, -1)]
    return put_up(m, style, planes, hips, rakes, .2)


def broken(m, style, half, front, back, z, rise, porch, over=.4, rake=.34):
    """A roof with its gables at the sides whose front slope goes on over the porch at a flatter pitch, as on the oldest houses here. The walls stand at
    x = half either way, from y = back to y = front, and end at z; porch is its eave (y, z)."""
    r, mid, k = half + rake, (front + back) / 2, rise / ((front - back) / 2)
    top, knee, foot = z + style.thick + rise, (front, z + style.thick), (back - over, z + style.thick - over * k)
    behind = [(-r, *foot), (r, *foot), (r, mid, top), (-r, mid, top)]
    upper = [(r, *knee), (-r, *knee), (-r, mid, top), (r, mid, top)]
    lower = [(r, *porch), (-r, *porch), (-r, *knee), (r, *knee)]
    lay(m, style, upper)
    ends = [(p[j], p[3 - j], (1 if p[j][0] > 0 else -1, 0)) for p in (behind, upper, lower) for j in (0, 1)]
    put_up(m, style, [lower, behind], rakes=ends)
    beam(m, "seam", (-r, knee[0], knee[1] + .02), (r, knee[0], knee[1] + .02), .2, .03, up=roofs.normal(upper) + roofs.normal(lower), bevel=.006, cut=3, tint=style.tint)
    roofs.cap(m, style.finish, (-r, mid, top), (r, mid, top), roofs.normal(upper), roofs.normal(behind), style.tint)
    return [upper, behind, lower]


def dormer(m, style, look, window, slope, w=1.4, h=1.2, rise=.56, sill=.2):
    """A window under a small gable of its own, standing up out of a roof that falls towards +y by slope a metre and passes through 0, 0, 0."""
    half, far, k, lap = w / 2, h / slope, rise / (w / 2), .14
    with m.along((half, 0), (-half, 0)):
        lapped(m, [(0, -.05), (w, -.05), (w, h), (half, h + rise), (0, h)], [window.hole(half, sill)], look.body, .13, look.age)
        with m.at(half, 0, sill):
            window.draw(m)
        for x, side in ((0, 1), (w, -1)):
            corner(m, x, -.05, h + .05, side, look.trim, look.age, .08)
    for a, b, cheek in (((half, -far), (half, 0), [(0, h), (far, 0), (far, h)]), ((-half, 0), (-half, -far), [(0, 0), (far, h), (0, h)])):
        with m.along(a, b):
            lapped(m, cheek, (), look.body, .13, look.age)
    small = roofs.Style(style.finish, style.tint, style.trim, style.under, open_=False, thick=.05, age=style.age, how=style.how)
    low, top = h + .05 - lap * k, h + .05 + rise
    planes = [[(half + lap, -low / slope, low), (half + lap, .2, low), (0, .2, top), (0, -top / slope, top)], [(-half - lap, .2, low), (-half - lap, -low / slope, low), (0, -top / slope, top), (0, .2, top)]]
    put_up(m, small, planes, [(0, 1, (0, -top / slope, top), (0, .2, top))], [((s * (half + lap), .2, low), (0, .2, top), (0, 1)) for s in (1, -1)], .15)
    for s in (1, -1):                                                         # flashing where the two roofs and the cheeks meet
        beam(m, "seam", (s * (half + .03), .06, .03 - .06 * slope), (s * (half + .03), -far, h + .03), .12, .05, up=(0, slope, 1), bevel=0, tint=style.tint)
    beam(m, "zinc", (half + .08, .07, .03 - .07 * slope), (-half - .08, .07, .03 - .07 * slope), .2, .04, up=(0, slope, 1), bevel=0)


def round_porch(m, style, outer, inner, low, high, closed=(False, False)):
    """A lean-to roof that goes round corners. outer are the corners of its eave and inner, one for one, the places on the wall where its slopes end.

    Both run left to right seen from outside. Where two of inner are the same, that slope is a triangle. closed tells whether a slope's outer end
    stands against a wall; an open one gets a board up its edge, and one across its upper end, where it runs on past the corner of the house.
    """
    eave, top = [(*p, low) for p in outer], [(*p, high) for p in inner]
    planes = []
    for a, b, c, d in zip(eave, eave[1:], top, top[1:]):
        planes.append([a, b, d] + ([c] if math.dist(c, d) > .01 else []))
    hips = [(k, k + 1, eave[k + 1], top[k + 1]) for k in range(len(planes) - 1)]
    rakes = [(eave[j], top[j], unit(np.subtract(eave[j], eave[k]))[:2]) for j, k, shut in ((0, 1, closed[0]), (-1, -2, closed[1])) if not shut]
    for a, b, out in rakes:
        b, out = np.add(b, unit((a[0] - b[0], a[1] - b[1], 0)) * .01 - (0, 0, .068)), np.array([*out, 0.])
        beam(m, "gloss", b + out * .01, b - out * .28, .05, .13, bevel=0, tint=style.trim)
    return put_up(m, style, planes, hips, rakes, .16)


def lean_to(m, look, tin, plan, low=2.95, high=3.5, things=((), (), ())):
    """A kitchen or a bath under one low slope against the back wall. plan is its left and right end, the wall it leans on and its own back wall;
    things are what is in its three walls: left end, back, right end."""
    x0, x1, y, back = plan
    wall(m, look, (x0, y), (x0, back), things[0], high=high, end=low, ends=(x0 > -5.49, True))
    wall(m, look, (x0, back), (x1, back), things[1], high=low)
    wall(m, look, (x1, back), (x1, y), things[2], high=low, end=high, ends=(True, x1 < 5.49))
    with m.at((x0 + x1) / 2, (y + back) / 2, turn=180):
        slopes = roofs.shed(m, x1 - x0, y - back, low, high, tin, over=.26, side=.2)
        rafters(m, slopes, .26, tin.under, hips=False)
    return slopes


def curved(m, style, half, line, gap=.66):
    """A roof of sheet metal over a curve: line gives it as (y, z) from the eave up. It has a lining below and a board along either end. Where the style's
    tint is two paints, each has one half, the first that on the right of whoever looks out."""
    out = unit(np.gradient(line, axis=0))[:, ::-1] * (1, -1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])[:, None]
    ends = np.linspace(half, -half, round(2 * half / gap) + 1)
    for a, b in zip(ends, ends[1:]):
        xs, up = np.array([a, a - .012, a - .024, b]), (0, .036, 0, 0)                                  # a standing seam, then the sheet
        net = [[(x, *(p + o * k)) for x, k in zip(xs, up)] for p, o in zip(line, out)]
        tint = style.tint if isinstance(style.tint, str) else style.tint[int(a < .01)]
        m.grid("seam", net, uv=np.stack(np.broadcast_arrays(xs, run), -1) + m.dice.uniform(0, 5, 2), tint=tint, vary=.05)
        m.put("seam", [net[0][0], net[0][2], net[0][1]], [(0, 1, 2)], tint=tint)                       # the seam's open end
    m.grid("paint", [[(x, *(p - o * .05)) for x in np.linspace(-half, half, 6)] for p, o in zip(line, out)], tint=style.under)
    for s in (1, -1):
        for p, q in zip(line - out * .045, line[1:] - out[1:] * .045):
            beam(m, "gloss", (s * (half + .012), *p), (s * (half + .012), *q), .03, .13, up=(0, .3, 1), bevel=0, cut=3, tint=style.trim)


def bell_porch(m, style, half, deep, high, low, foot, gap=.66):
    """A porch roof that leaves the front wall steeply and sweeps out flat, as a bell does. foot is the height down to which its open ends are boarded."""
    t = np.linspace(1, 0, 7)
    line = np.stack([FRONT + deep * t, high - (high - low) * (1 - (1 - t) ** 2)], -1)                     # from the eave up
    curved(m, style, half, line, gap)
    beam(m, "gloss", (half, line[0][0], low - .045), (-half, line[0][0], low - .045), .03, .15, bevel=.004, cut=3, tint=style.trim)
    for x in np.linspace(half - .15, .15 - half, round(2 * half / .8) + 1):
        beam(m, "paint", (x, line[0][0] - .02, low - .1), (x, line[1][0] - .1, line[1][1] - .11), .05, .09, bevel=0, tint=style.under)
    for s in (1, -1):
        _under_the_curve(m, s, line, foot, style.trim)
        beam(m, "gloss", (s * (half + .02), FRONT, high - .068), (s * 5.44, FRONT, high - .068), .016, .13, bevel=0, tint=style.trim)     # past the corner of the house


def bull_nose(m, style, half, deep, high, low, r=.3, gap=.42):
    """A porch roof that comes down almost straight and curls over at its edge, and the rafters under it. The last one hides the eave of the gable beside it."""
    a, y = np.radians(np.linspace(0, 76, 6)), FRONT + deep
    line = np.array([(y - r + r * math.cos(t), low + r * math.sin(t)) for t in a] + [(FRONT, high)])
    curved(m, style, half, line, gap)
    beam(m, "gloss", (half, y - .03, low - .02), (-half, y - .03, low - .02), .035, .1, bevel=.004, cut=3, tint=style.trim)
    for x in np.linspace(half - .382, .382 - half, round(2 * half / .8)):
        beam(m, "paint", (x, FRONT, high - .11), (x, line[-2][0], line[-2][1] - .11), .05, .1, bevel=0, hide="t", tint=style.under)


def _under_the_curve(m, s, line, foot, tint):
    """Upright boards from a porch beam to a curved roof, over its open end at the side s."""
    ys = np.linspace(FRONT, EDGE - .14, 11)
    tops = np.interp(ys, line[::-1, 0], line[::-1, 1]) - .05
    for x, way in ((s * 5.36, s), (s * 5.32, -s)):
        strips = [[(x, a, foot), (x, b, foot), (x, b, q), (x, a, p)][::way] for a, b, p, q in zip(ys, ys[1:], tops, tops[1:])]
        m.quads("paint", strips, tint=tint, vary=.06)


# what lies on them --------------------------------------------------------------------------------------------

def gutter(m, slope, pipe, tint="white"):
    """A gutter along the eave of a roof's plane, and the pipe that takes the rain on from it through the points given: into a tank, mostly."""
    left, right = np.asarray(slope[0], float), np.asarray(slope[1], float)
    way = unit(right - left)
    out = unit(np.cross(way, (0, 0, 1.))) * .016 - (0, 0, .035)
    sweep(m, "gloss", [(0, -.1), (.075, -.1), (.105, -.06), (.11, 0), (.1, 0), (.095, -.055), (.07, -.088), (0, -.088)], [left + way * .05 + out, right - way * .05 + out],
          limit=25, cut=3, tint=tint)
    tube(m, "gloss", pipe, .036, 6, end="none", tint=tint)


def heater_lining(m, slope=0., on="seam", long=1.9, w=1.25):
    """The inner side of the frame round the shared solar heater's glass. Without it one sees out through the frame."""
    tilt, x, y = max(25, slope), w / 2 - .003, long / 2 - .003
    with m.at(tip=-slope), m.at(0, 0, rooftop.HIGH[on] + .05 + math.sin(math.radians(tilt - slope)) * long / 2, tip=slope - tilt):
        m.quads("seam", [[(*a, .06), (*b, .06), (*b, .0795), (*a, .0795)] for a, b in sides([(-x, -y), (-x, y), (x, y), (x, -y)])], tint="silver")


@contextmanager
def on_slope(m, slope, x, y):
    """An upright frame on a roof's plane, x from the left end of its eave and y up the slope. Gives the pitch in degrees."""
    with roofs.laid(m, slope):
        up = m.turned.T @ (0, 0, 1.)
        steep = math.degrees(math.atan2(up[1], up[2]))
        with m.at(x, y, 0, turn=180, tip=steep):
            yield steep


def strew(m, slope, finish, what, **how):
    """What a roof gathers, as rooftop.spread lays it out, with the lining of a heater's frame."""
    for name, x, y in rooftop.spread(m, slope, finish, what, **how):
        if name == "heater":
            with on_slope(m, slope, x, y) as steep:
                heater_lining(m, steep, finish, 1.5)


def reshingled(m, slope, x, y, wide, rows, tint, step=.29):
    """Where a storm took the shingles and new ones were nailed on in a colour that was nearly right: rows courses from y up, ragged at both ends."""
    low, start, end = round(y / step) * step + step * np.arange(rows) - .006, x + .3 * m.dice.integers(0, 4, rows), x + wide - .3 * m.dice.integers(0, 4, rows)
    face = lambda *corners: np.stack([np.stack([at, up, np.full(rows, z)], -1) for at, up, z in corners], 1)
    with roofs.laid(m, slope):
        q = face((start, low, .017), (end, low, .017), (end, low + step, .006), (start, low + step, .006))
        m.quads("asphalt", q, q[..., :2] * (1, .125 / step) + (.37, 0), tint=tint, vary=.05)
        m.quads("asphalt", face((start, low, .004), (end, low, .004), (end, low, .017), (start, low, .017)), tint="#4a4640")


def rained(m, slopes, much=.5, moss=0., joints=(.55, .97), lies=.0085):
    """What years of rain leave on a roof's planes: soft grey patches that never line up with the sheets, and streaks from where two lengths of sheet lap
    and from the ridge. much is how dark they are; moss its chance of growing in a patch's place, near the foot. About 30 triangles a slope."""
    for slope in slopes:
        with roofs.laid(m, slope) as flat, m.at(tip=-90):
            high = flat[:, 1].max()
            for at in joints:
                _streaks(m, *(span(flat, high * at) or (0, 0)), high * at, much, lies)
            for _ in range(round(high * (flat[1, 0] - flat[0, 0]) * .11)):
                _patch(m, flat, high, much, moss, lies)


def _streaks(m, left, right, top, much, lies):
    """Runs of streaks side by side below top, with gaps between them."""
    for x in np.arange(left + .1, right - .7, 1.5):
        if m.chance(.6):
            band(m, "streaks", x, min(x + m.rnd(.9, 1.5), right - .05), top, min(top - .05, m.rnd(.7, 1.9)), much * m.rnd(.4, .9), -lies)


def _patch(m, flat, high, much, moss, lies):
    """One soft patch somewhere on a slope, more likely low down."""
    wide, tall = m.rnd(.9, 2.2), m.rnd(.8, 1.8)
    foot = m.dice.random() ** 1.4 * max(.1, high - tall - .2) + .04
    left, right = span(flat, min(foot + tall, high - .02)) or (0, 0)
    if right - left > wide:
        green = m.chance(moss) and foot < .9
        stain(m, "moss" if green else "soot", m.rnd(left + wide / 2, right - wide / 2), foot + tall, wide * (.5 if green else 1.), tall, much * m.rnd(.35, .8), -lies - .0015)


def stove_pipe(m, x, y, z, high=1.2, r=.075):
    """A pipe through a roof with a tin hat on it: 90 triangles. z is a little below where the roof is."""
    with m.at(x, y, z):
        lathe(m, "seam", [(r * 2.2, .12), (r * 1.1, .3), (r, .32), (r, high)], seg=8, limit=50, tint="#8f8b84")
        lathe(m, "seam", [(r * .8, high), (r * .8, high + .1)], seg=6, limit=50, tint="#3a3836")
        lathe(m, "seam", [(0, high + .1), (r * 2, high + .07), (r * 2.05, high + .08), (0, high + .2)], seg=8, limit=40, tint="#8f8b84")


def tarpaulin(m, slope, x, y, w=2.6, h=1.9, tint="royal"):
    """A sheet over the place where the rain came in, nailed down under two laths. x is from the eave's left end, y up the slope."""
    with roofs.laid(m, slope):
        across, up = np.linspace(0, w, 10), np.linspace(0, h, 6)
        rows = [[(x + u + m.rnd(-.03, .03), y + v + m.rnd(-.03, .03), .055 + .016 * math.sin(u * 7 + v * 2) + .012 * math.sin(v * 9)) for u in across] for v in up]
        m.grid("canvas", rows, uv=np.array(rows)[..., :2], tint=tint, vary=.05)
        for v in (.14, h - .14):
            beam(m, "dock", (x - .06, y + v, .1), (x + w + .07, y + v + m.rnd(-.04, .04), .1), .07, .03, up=(0, 0, 1), bevel=0, cut=3)


def loose_sheet(m, slope, x, up=.75, w=1.24, h=1.5, tint="#8f8676", slid=1.05, askew=6.):
    """Where the wind has lifted a sheet of a porch roof: the laths it was nailed to with the dark behind them, and the sheet itself, slid down until it
    hangs over the eave. x is its left edge from the eave's left end, up how far up the slope it was."""
    with roofs.laid(m, slope):
        m.quads("dark", [[(x, up, .021), (x + w, up, .021), (x + w, up + h, .021), (x, up + h, .021)]], tint="black")
        for v in (.12, .62, 1.12):
            beam(m, "bare", (x - .01, up + v, .032), (x + w + .01, up + v, .032), .075, .018, up=(0, 0, 1), bevel=0, cut=3, vary=.14)
        with m.at(x + .22, up - slid, 0, turn=-askew):
            ridges = [(k * w / 2 + d, .017 * (d == 0)) for k in range(3) for d in (-.03, 0, .03)][1:-1]
            for way, off in ((1, 0.), (-1, -.004)):                                      # the two sides of the sheet meet at its edges
                net = [[(u, v, .05 + z + lift + off * (0 < u < w and v == .3)) for u, z in ridges][::way] for v, lift in ((-.06, -.1), (.3, .012), (h, 0.))]
                m.grid("seam", net, uv=np.array(net)[..., :2], tint=tint if way > 0 else "#8a8478", vary=.03)
            with m.at(tip=-90):
                patches(m, "rustspots", .03, w - .03, .3, h - .05, .45, -.064)
