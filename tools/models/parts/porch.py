"""Porches, decks, railings, brackets, lattice, steps and the piers under them."""
import functools
import math

import numpy as np

from shop.colour import tint as light
from shop.outline import arc, circle, grow, oblong
from shop.solids import beam, box, lathe, plate, post, rod, tube

from .mouldings import blocks
from .names import Names
from .wear import stain


def deck(m, x0, y0, x1, y1, z, run="y", stuff="dock", tint=None, wide=.14, thick=.035, gap=.006, edge=True, joists=True, age=.4):
    """Boards with real gaps, their tops at z. run is the way they lie. joists shows the timbers they rest on."""
    lay = run == "y"
    a0, a1, b0, b1 = (x0, x1, y0, y1) if lay else (y0, y1, x0, x1)
    count = max(1, round((a1 - a0) / wide))
    step = (a1 - a0) / count
    for k in range(count):
        c, lift = a0 + (k + .5) * step, m.dice.normal(0, .0015) - (m.rnd(0, .006) if m.chance(age * .2) else 0)
        for p, q in _lengths(m, b0, b1):
            ends = [(c, v, z - thick / 2 + lift) if lay else (v, c, z - thick / 2 + lift) for v in (p, q)]
            beam(m, stuff, *ends, step - gap, thick, up=(0, 0, 1), bevel=.004, cut=2.3, hide="s", tint=tint, vary=.07)
    if joists:
        _joists(m, x0, y0, x1, y1, z - thick, lay, stuff, edge, tint)


def _lengths(m, b0, b1):
    """Where one row of boards starts and ends: two boards over five metres, their outer ends never quite in line."""
    joint = [b0, b1] if b1 - b0 < 5 else [b0, m.rnd(b0 + 1.2, b1 - 1.2), b1]
    for p, q in zip(joint, joint[1:]):
        yield p + (.002 if p > b0 else -m.rnd(0, .008)), q - (.002 if q < b1 else -m.rnd(0, .008))


def _joists(m, x0, y0, x1, y1, z, lay, stuff, edge, tint):
    """The timbers under a deck. Their rim shows, and has the paint of the boards; the others are grey."""
    a0, a1, b0, b1 = (y0, y1, x0, x1) if lay else (x0, x1, y0, y1)
    spot = lambda b, a: (b, a, z - .07) if lay else (a, b, z - .07)
    stops = np.linspace(a0 + .03, a1 - .03, max(2, round((a1 - a0) / .75) + 1))
    short = .01 if edge else .005                              # their ends stop inside the rim, the maker's own too, or they would flicker in its face
    p, q = b0 + short, b1 - short
    rim = (edge and tint) or "grey"
    for c, paint in zip(stops, [rim] + ["grey"] * (len(stops) - 2) + [rim]):
        beam(m, stuff, spot(p, c), spot(q, c), .045, .14, bevel=0, cut=2.5, tint=paint, vary=.05)
    for c in (b0 + .02, b1 - .02) if edge else ():
        beam(m, stuff, spot(c, a0), spot(c, a1), .04, .142, bevel=.003, cut=2.5, tint=tint, vary=.05)


def pier(m, x, y, z0, z1, w=.4, stuff="block", tint="white", cap=True):
    """A masonry pier under a porch or a house."""
    box(m, stuff, (x - w / 2, y - w / 2, z0), (x + w / 2, y + w / 2, z1 - (.05 if cap else 0)), bevel=.008, hide="b" + ("t" if cap else ""), tint=tint)
    if cap:
        box(m, "concrete", (x - w / 2 - .03, y - w / 2 - .03, z1 - .05), (x + w / 2 + .03, y + w / 2 + .03, z1), bevel=.01, tint=tint)


def column(m, x, y, z0, z1, style="square", w=.12, tint="white"):
    """A porch post. style: square, chamfer (corners cut off between blocks), boxed, turned, round, pipe, log."""
    POSTS[style](m, x, y, z0, z1, w, tint)


def _square(m, x, y, z0, z1, w, tint):
    post(m, "gloss", x, y, z0, z1, w, bevel=.008, tint=tint, vary=.03)


def _chamfer(m, x, y, z0, z1, w, tint):
    c, look = w * .2, dict(tint=tint, vary=.02)
    low, top = z0 + min(1.0, (z1 - z0) * .36), z1 - .35
    post(m, "gloss", x, y, z0, low, w, bevel=.006, **look)
    post(m, "gloss", x, y, top, z1, w, bevel=.006, **look)
    post(m, "gloss", x, y, low - .002, top + .002, w * .96, bevel=c, end="none", **look)
    box(m, "gloss", (x - w / 2 - .02, y - w / 2 - .02, z0), (x + w / 2 + .02, y + w / 2 + .02, z0 + .12), bevel=.006, hide="b", tint=tint)


def _boxed(m, x, y, z0, z1, w, tint):
    """A boxed column with a base and a cap."""
    look = dict(tint=tint)
    box(m, "gloss", (x - w / 2, y - w / 2, z0), (x + w / 2, y + w / 2, z1), bevel=.006, hide="tb", **look)
    for a, b, g in ((z0, z0 + .16, .03), (z0 + .16, z0 + .19, .018), (z1 - .1, z1, .035), (z1 - .135, z1 - .1, .018), (z1 - .34, z1 - .31, .012)):
        box(m, "gloss", (x - w / 2 - g, y - w / 2 - g, a), (x + w / 2 + g, y + w / 2 + g, b), bevel=.005, **look)


def _turned(m, x, y, z0, z1, w, tint):
    r, low, top = w / 2, z0 + min(.95, (z1 - z0) * .34), z1 - .38
    post(m, "gloss", x, y, z0, low, w, bevel=.006, tint=tint)
    post(m, "gloss", x, y, top, z1, w, bevel=.006, tint=tint)
    h = top - low
    shape = [(r, 0), (r, .01), (r * .72, .03), (r * .95, .05), (r * .95, .075), (r * .62, .11), (r * .78, .2), (r * .92, h * .35), (r * .8, h * .6),
             (r * .6, h - .2), (r * .9, h - .15), (r * .9, h - .12), (r * .66, h - .09), (r, h - .03), (r, h)]
    lathe(m, "gloss", shape, x, y, low, 12, tint=tint)


def _round(m, x, y, z0, z1, w, tint, stuff="gloss"):
    """A round column with a swelling shaft, on a square foot."""
    r, h = w / 2, z1 - z0
    box(m, stuff, (x - r * 1.35, y - r * 1.35, z0), (x + r * 1.35, y + r * 1.35, z0 + .07), bevel=.006, tint=tint)
    box(m, stuff, (x - r * 1.3, y - r * 1.3, z1 - .06), (x + r * 1.3, y + r * 1.3, z1), bevel=.006, tint=tint)
    shape = [(r * 1.25, .07)] + [(r * (1.12 + .13 * math.cos(a)), .105 + .035 * math.sin(a)) for a in np.linspace(-1.2, 1.5, 5)] + [(r, .16), (r * 1.01, h * .33), (r * .84, h - .2),
             (r * .92, h - .19), (r * .92, h - .165), (r * .84, h - .16), (r * .84, h - .12), (r * 1.15, h - .06)]
    lathe(m, stuff, shape, x, y, z0, 20, tint=tint)


def _pipe(m, x, y, z0, z1, w, tint):
    rod(m, "steel", (x, y, z0), (x, y, z1), w / 2, 10, tint=tint)
    box(m, "steel", (x - w, y - w, z0), (x + w, y + w, z0 + .012), bevel=.002, tint=tint)


def _log(m, x, y, z0, z1, w, tint):
    pts = [(x + m.dice.normal(0, .012), y + m.dice.normal(0, .012), z) for z in np.linspace(z0, z1, 6)]
    tube(m, "dark", pts, np.linspace(w * .55, w * .44, 6), 9, tint=None if tint == "white" else tint, vary=.06)


POSTS = dict(square=_square, chamfer=_chamfer, boxed=_boxed, turned=_turned, round=_round, pipe=_pipe, log=_log)


# railings -----------------------------------------------------------------------------------------------------

def rail(m, a, b, style="picket", high=.95, tint="white", lift=.1, top=None, z=None, plain=False):
    """A railing between two posts, from a to b (x, y, z at the floor). style, with triangles a metre: picket 115, turned 640, sawn 740, notched 255, vase 185, diamonds 415,
    cross 105, plank 90, lattice 155, iron 360, cable 30. plain makes the two dear ones lighter: turned 330, sawn 470. More of them are in porch_more."""
    a, b = (np.array([*p, z or 0.][:3], float) for p in (a, b))
    if style in ("iron", "cable"):
        return RAILS[style](m, a, b, high, tint, lift)
    run = (b - a) / np.linalg.norm(b - a)
    look = dict(tint=top or tint, vary=.03)
    up = np.array([0, 0, 1.])
    beam(m, "gloss", a + up * (high - .018), b + up * (high - .018), .09, .036, bevel=.008, **look)
    beam(m, "gloss", a + up * (high - .066), b + up * (high - .066), .04, .06, bevel=.004, hide="t", **look)
    beam(m, "gloss", a + up * (lift + .03), b + up * (lift + .03), .045, .06, bevel=.006, **look)
    sunk = .025 * abs(run[2]) / max(.1, math.hypot(run[0], run[1]))             # on a slope the uprights have to reach further into the rails
    RAILS[PLAIN.get(style, style) if plain else style](m, a, b, lift + .06 - sunk, high - .096 + sunk, tint, run)
    return None


def _spots(a, b, gap):
    long = float(np.linalg.norm(b - a))
    n = max(1, round(long / gap))
    return [a + (b - a) * (k + .5) / n for k in range(n)], long / n


def _picket(m, a, b, low, top, tint, run):
    for p in _spots(a, b, .115)[0]:
        beam(m, "gloss", p + (0, 0, low - .005), p + (0, 0, top + .005), .034, .034, up=run, bevel=0, end="none", cut=2, tint=tint, vary=.03)


TURNED = ((1, 0), (1, .11), (.55, .16), (1.15, .37), (.6, .75), (.95, .81), (.55, .86), (1, .9), (1, 1))          # a baluster: how thick, how high


def _baluster(m, a, b, low, top, tint, run):
    for p in _spots(a, b, .16)[0]:
        turned(m, *p[:2], p[2] + low, top - low, tint)


def _light_baluster(m, a, b, low, top, tint, run):
    for p in _spots(a, b, .175)[0]:
        turned(m, *p[:2], p[2] + low, top - low, tint, plain=True)


def turned(m, x, y, z, high, tint="white", r=.027, plain=False):
    """One turned baluster, standing at x, y, z. 96 triangles, 50 if plain. Its ends are open: they stand in the rails."""
    shape = [TURNED[k] for k in (0, 2, 3, 4, 6, 8)] if plain else TURNED
    lathe(m, "gloss", np.array(shape) * (r, high), x, y, z, 5 if plain else 6, limit=60, tint=tint, vary=.03)


def _sawn(m, a, b, low, top, tint, run):
    """Flat boards sawn to a pattern, as on old Conch houses."""
    h, pts = top - low, _spots(a, b, .15)
    w = pts[1] * .48
    half = [(w, 0), (w, h * .16), (w * .45, h * .24), (w * .95, h * .38), (w * .95, h * .5), (w * .35, h * .66), (w * .8, h * .82), (w, h * .88), (w, h)]
    shape = np.array(half + [(-x, y) for x, y in half[::-1]])
    turn = math.degrees(math.atan2(run[1], run[0]))
    hole = circle(w * .36, 8, 0, h * .44)
    for p in pts[0]:
        with m.at(*p[:2], p[2] + low, turn=turn):
            plate(m, "gloss", shape, .02, [hole], y=-.01, tint=tint, vary=.03)


CUTS = dict(          # boards sawn to a pattern along both edges: how far apart they stand, how much of that they fill, and the pattern: how wide, how high
    plainly=(.15, .96, ((1, 0), (1, .16), (.45, .24), (.95, .38), (.95, .5), (.35, .66), (.8, .82), (1, .88), (1, 1))),
    notched=(.225, .55, ((1, 0), (1, .2), (.42, .35), (1, .5), (.42, .65), (1, .8), (1, 1))),
    vase=(.225, .55, ((.92, 0), (.5, .15), (1.08, .42), (.42, .82), (.95, 1))),
    diamonds=(.13, .97, ((1, 0), (.3, 1 / 6), (1, 1 / 3), (.3, .5), (1, 2 / 3), (.3, 5 / 6), (1, 1))))


def _cut(m, a, b, low, top, tint, run, style):
    gap, share, half = CUTS[style]
    spots, pitch = _spots(a, b, gap)
    cut_boards(m, np.array(spots) + (0, 0, low), run, np.array(half) * (pitch * share / 2, top - low), tint)


def cut_boards(m, spots, run, half, tint="white", thick=.02, stuff="gloss", vary=.03):
    """Upright boards, sawn alike along both edges, in the line that runs the way run: spots are the middles of their feet, half one edge as (out from the middle, up).
    8 triangles a board for every step of the edge, all four sides, without the ends."""
    spots, (u, v) = np.asarray(spots, float), np.asarray(half, float).T
    way = np.array([*run[:2], 0]) / math.hypot(*run[:2])
    out = np.array([way[1], -way[0], 0]) * thick / 2
    at = lambda s, t: spots[:, None] + s * u[:, None] * way + t * out + v[:, None] * (0, 0, 1)
    corners = [at(s, t) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    faces = np.stack([np.stack([p[:, :-1], q[:, :-1], q[:, 1:], p[:, 1:]], 2) for p, q in zip(corners, corners[1:] + corners[:1])], 1)          # boards x sides x steps x 4
    tone = light(tint) * (1 + m.dice.normal(0, vary, (len(spots), 1)))
    flat = faces.reshape(-1, 3)
    m.quads(stuff, flat, np.stack([flat[:, 2], flat @ (way + out / thick * 2)], -1) + m.dice.uniform(0, 5, 2), tint=np.repeat(tone, 16 * (len(u) - 1), 0))


def _cross(m, a, b, low, top, tint, run):
    """Square panels with an X in each."""
    n = max(1, round(float(np.linalg.norm(b - a)) / (top - low) / 1.15))
    for k in range(n):
        p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        for s, e, thick in ((low, top, .035), (top, low, .032)):                   # one is thinner, or their faces would flicker where they cross
            beam(m, "gloss", p + (0, 0, s), q + (0, 0, e), thick, .04, bevel=.003, end="none", tint=tint, vary=.03)
        if k:
            beam(m, "gloss", p + (0, 0, low), p + (0, 0, top), .04, .04, up=run, bevel=.003, end="none", tint=tint)


def _lattice_rail(m, a, b, low, top, tint, run):
    long = math.dist(a[:2], b[:2])
    with m.along(a, b, a[2]):
        m.turned = m.turned @ np.array([[1, 0, 0], [0, 1, 0], [(b[2] - a[2]) / long, 0, 1]])          # the laths go along with a slope
        lattice(m, 0, low, long, top, tint=tint, y=0)


def _plank_rail(m, a, b, low, top, tint, run):
    for z in np.linspace(low + .07, top - .07, max(1, round((top - low) / .24))):
        beam(m, "paint", a + (0, 0, z), b + (0, 0, z), .025, .13, bevel=.004, tint=tint, vary=.05)


def _iron(m, a, b, high, tint, lift):
    """Square iron bars between flat rails."""
    up = np.array([0, 0, 1.])
    run = (b - a) / np.linalg.norm(b - a)
    beam(m, "iron", a + up * high, b + up * high, .045, .012, bevel=.002, tint=tint)
    beam(m, "iron", a + up * lift, b + up * lift, .035, .01, bevel=0, tint=tint)
    beam(m, "iron", a + up * (high - .11), b + up * (high - .11), .035, .01, bevel=0, tint=tint)
    for k, p in enumerate(_spots(a, b, .12)[0]):
        beam(m, "iron", p + up * lift, p + up * high, .014, .014, up=run, bevel=0, end="none", cut=2, tint=tint)
        if k % 2:
            ring = [p + up * (high - .055) + run * .03 * math.cos(t) + up * .03 * math.sin(t) for t in np.linspace(0, 2 * math.pi, 9)]
            for c, d in zip(ring, ring[1:]):
                beam(m, "iron", c, d, .008, .012, bevel=0, end="none", tint=tint)


def _cable(m, a, b, high, tint, lift):
    up = np.array([0, 0, 1.])
    beam(m, "varnish", a + up * (high - .02), b + up * (high - .02), .1, .04, bevel=.006)
    for z in np.linspace(lift, high - .12, 8):
        rod(m, "chrome", a + up * z, b + up * z, .004, 4, end="none", tint="silver")


RAILS = Names("rails", dict(picket=_picket, turned=_baluster, sawn=_sawn, cross=_cross, lattice=_lattice_rail, plank=_plank_rail, iron=_iron, cable=_cable, light=_light_baluster,
             **{style: functools.partial(_cut, style=style) for style in CUTS}))
PLAIN = dict(turned="light", sawn="plainly")


def lattice(m, x0, z0, x1, z1, tint="white", y=0., gap=.11, wide=.035, square=False, frame=False, stuff="gloss"):
    """Crossed laths in a wall's frame: x along, z up. square lays them level and upright instead of slanting."""
    for layer, way in ((0, 1), (1, -1)):
        for p, q in (_upright if square else _slanting)(x1 - x0, z1 - z0, gap, way):
            _lath(m, (x0 + p[0], z0 + p[1]), (x0 + q[0], z0 + q[1]), y - .004 + layer * .009, wide, tint, stuff)
            if not frame:
                _lath_ends(m, (x0 + p[0], z0 + p[1]), (x0 + q[0], z0 + q[1]), y - .004 + layer * .009, wide, tint, stuff)
    if frame:
        for p, q in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))):
            beam(m, stuff, (p[0], y - .008, p[1]), (q[0], y - .008, q[1]), .07, .03, up=(0, -1, 0), bevel=.003, tint=tint)


def _upright(w, h, gap, way):
    """Laths that stand (way 1) or lie (way -1) across a field w by h."""
    n = round((w if way > 0 else h) / gap)
    return [((w * k / n, 0), (w * k / n, h)) if way > 0 else ((0, h * k / n), (w, h * k / n)) for k in range(1, n)]


def _slanting(w, h, gap, way):
    """Laths at 45 degrees across a field w by h, leaning one way or the other."""
    out = []
    for c in np.arange(gap * math.sqrt(2) / 2, w + h, gap * math.sqrt(2)):
        p, q = (max(0, c - h), min(h, c)), (min(w, c), max(0, c - w))
        out.append((p, q) if way > 0 else ((w - p[0], p[1]), (w - q[0], q[1])))
    return out


def _lath(m, p, q, y, wide, tint, stuff="gloss"):
    beam(m, stuff, (p[0], y, p[1]), (q[0], y, q[1]), wide, .008, up=(0, -1, 0), bevel=0, cut=3, end="none", tint=tint, vary=.05)


def _lath_ends(m, p, q, y, wide, tint, stuff):
    """Both ends of a lath, which show where no frame covers them. 4 triangles."""
    way = np.subtract(q, p) / math.dist(p, q)
    for (x, z), (u, v) in ((p, -way), (q, way)):
        m.quads(stuff, [[(x + s * v * wide / 2, y + t * .004, z - s * u * wide / 2) for s, t in ((-1, 1), (-1, -1), (1, -1), (1, 1))]], tint=tint)


# brackets and trim --------------------------------------------------------------------------------------------

def bracket(m, x, y, z, out, size=.45, style="scroll", tint="white", thick=.04):
    """A sawn bracket in the corner under a beam: its upright edge at x, y; z is the underside. out is the way it reaches (x, y)."""
    turn = math.degrees(math.atan2(out[1], out[0]))
    shape, holes = BRACKETS[style](size)
    with m.at(x, y, z, turn=turn):
        plate(m, "gloss", np.asarray(shape), thick, [np.asarray(h) for h in holes], y=-thick / 2, limit=30, tint=tint, vary=.02)


def _curve(s):
    bow = arc(s * .88, 180, 90, 8, s, -s)
    return np.concatenate([[(0, 0), (0, -s)], [(s * .12, -s)], bow[1:-1], [(s, -s * .12), (s, 0)]]), ()


def _scroll(s):
    bow = arc(s * .8, 180, 90, 7, s * .98, -s * .98)
    lobe = arc(s * .11, 50, 215, 6, s * .42, -s * .44)[::-1]          # a bite out of the bow
    shape = np.concatenate([[(0, 0), (0, -s), (s * .1, -s * 1.04), (s * .18, -s * .98)], bow[1:3], lobe, bow[5:-1], [(s * .98, -s * .18), (s * 1.04, -s * .1), (s, 0)]])
    return shape, (circle(s * .1, 9, s * .19, -s * .19),)


def _brace(s):
    t = s * .2
    return [(0, -s), (t * .9, -s), (s, -t * .9), (s, 0), (s - t, 0), (0, -s + t)], ()


BRACKETS = dict(curve=_curve, scroll=_scroll, brace=_brace)


def frieze(m, a, b, z, high=.28, gap=.13, tint="white"):
    """A spindle band under a porch beam, between two posts."""
    a, b = np.array([*a[:2], z]), np.array([*b[:2], z])
    for d in (0, -high):
        beam(m, "gloss", a + (0, 0, d - .02), b + (0, 0, d - .02), .05, .04, bevel=.004, tint=tint)
    r = .014
    for p in _spots(a, b, gap)[0]:
        lathe(m, "gloss", [(r * .6, 0), (r * .6, high * .2), (r * 1.3, high * .4), (r * 1.3, high * .5), (r * .6, high * .7), (r * .6, high)], p[0], p[1], z - high, 6, tint=tint)


# steps --------------------------------------------------------------------------------------------------------

def steps(m, w, rise, x=0., y=0., z=0., turn=0., stuff="dock", tint=None, going=.28, riser=.18, rails=None, rail_tint="white", solid=False, closed=True, inset=.13, plain=False,
          worn=0.):
    """A flight going down towards +y from a landing edge at x, y whose floor is z + rise. Five risers: 350 triangles (500 if over 1.3 m wide), rails 500. solid makes it masonry, open
    behind, where the house stands: 210.

    The strings stand inset metres in from the ends of the treads, clear of the piers beside a gap as wide as the steps. plain has square edges and one board to a
    tread: 150, rails 310, and a whole storey of 25 risers with rails 2,100 instead of 3,700. worn is for painted steps, 0 to 1: how much of the paint the feet have
    taken off the middle of the treads, 12 triangles each.
    """
    n = max(1, math.ceil(rise / riser - 1e-6))
    high = rise / n
    with m.at(x, y, z, turn=turn):
        if solid:
            _masonry(m, w, rise, n, high, going, stuff, tint)
        elif plain and n > 1:
            _plain_flight(m, w, rise, n, high, going, stuff, tint, closed, inset)
        else:
            _treads(m, w, rise, n, high, going, stuff, tint, closed)
            _strings(m, w, rise, n, high, going, stuff, tint, inset)
        if worn and not solid:
            _trodden(m, w, [(k * going + c, rise - (k + 1) * high) for k in range(n - 1) for c in (.07, .212)], worn)
        if rails:
            _handrails(m, w, rise, n, high, going, rails, rail_tint, plain)


def _masonry(m, w, rise, n, high, going, stuff, tint):
    for k in range(n):
        box(m, stuff, (-w / 2, k * going - .01 if k else 0, -.15), (w / 2, (k + 1) * going, rise - k * high), bevel=.012, hide="bk", tint=tint)


def _treads(m, w, rise, n, high, going, stuff, tint, closed):
    """Two boards to a tread, and a thin one behind them if closed."""
    for k in range(n - 1):
        top, back = rise - (k + 1) * high, k * going
        for c in (back + .07, back + .212):
            beam(m, stuff, (-w / 2, c, top - .018), (w / 2, c, top - .018), .136, .036, bevel=.005, tint=tint, vary=.06)
        if closed:                                                  # from behind this tread up into the one above, whose nose hangs over it
            y, z = back - BEHIND * (k > 0), top + high / 2 - .029
            beam(m, stuff, (-w / 2 + .02, y, z), (w / 2 - .02, y, z), .02, high - .002, bevel=0, tint=tint, vary=.05)


def _trodden(m, w, boards, worn):
    """Bare wood in the middle of the treads' boards, each given as its middle and its top, mostly where the feet land, and ragged at both ends."""
    for k, (y, z) in enumerate(boards):
        half = w * m.dice.uniform(.2, .26 + .18 * worn)
        x = m.dice.normal(0, .04 * w) + np.array([-half, -half / 2, half / 2, half])
        net = np.stack([np.stack([x, np.full(4, y + s * .06), np.full(4, z + .004)], -1) for s in (-1, 1)])
        much = np.pad(.45 + worn * m.dice.uniform(.35, .6, (2, 2)) + .08 * (k % 2), ((0, 0), (1, 1)), constant_values=.4)
        m.grid("chips", net, uv=net[..., :2] + m.dice.uniform(0, 5, 2), fade=much.ravel())


BEHIND = .011          # how far the board between two treads stands back from the nose of the upper one


def _strings(m, w, rise, n, high, going, stuff, tint, inset):
    """Two boards sawn to the shape of the treads and cut off plumb at the foot, in the ground."""
    saw = [(y * going - BEHIND * (y > 0), rise - (k + 1) * high - .036) for k in range(n - 1) for y in (k, k + 1)]
    if saw:
        low = max(-.1, saw[0][1] - .24)
        foot = (low + .1) * going / high                           # where the lower edge, as steep as the flight, meets the ground
        edge = [(0, low)] + [(foot, -.1)] * (foot > .01) + [(saw[-1][0], -.1)] + saw[::-1]
        for s in (-1, 1):
            with m.at(s * (w / 2 - inset), turn=90):
                plate(m, stuff, edge, .045, y=-.0225, tint=tint, vary=.05)
    for _ in range(2 if saw else 4):                               # two posts stood here once. Finished models keep the chances that come after them
        m.dice.uniform(0, 5, 2), m.dice.normal(0, 1, 12)


def _plain_flight(m, w, rise, n, high, going, stuff, tint, closed, inset):
    """The same flight for a back stair or a far side: square edges and one board to a tread. 32 triangles a tread with its strings."""
    at, h = np.arange(n - 1), w / 2
    top, back = rise - (at + 1) * high, at * going
    spread = lambda x0, x1, y0, y1, z0, z1: [np.stack(np.broadcast_arrays(*c), -1).astype(float) for c in ((x0, y0, z0), (x1, y1, z1))]
    blocks(m, stuff, *spread(-h, h, back + .002, back + going, top - .036, top), "klrftb", tint, .06)
    if closed:
        behind = back - BEHIND * (at > 0)
        blocks(m, stuff, *spread(.02 - h, h - .02, behind - .01, behind + .01, top - .028, top + high - .03), "klrftb", tint, .05)
    for s in (-1, 1):
        _plain_string(m, s * (h - max(inset, .03)), np.append(back, (n - 1) * going), np.append(top, 0), high / going, stuff, tint, closed)


def _plain_string(m, x, y, top, slope, stuff, tint, closed):
    """A board under the treads, without the edges that the treads hide."""
    low = np.maximum(-.1, max(-.1, top[0] - .276) - y * slope)          # its lower edge, as steep as the flight, and the ground
    a, b, last = x - .0225, x + .0225, len(y) - 1
    sides = [[(v, y[k], low[k]), (v, y[k + 1], low[k + 1]), (v, y[k + 1], top[k] - .036), (v, y[k], top[k] - .036)][::way] for v, way in ((a, -1), (b, 1)) for k in range(last)]
    under = [[(a, p, u), (a, q, v), (b, q, v), (b, p, u)] for p, q, u, v in zip(y, y[1:], low, low[1:])] + [[(a, 0, low[0]), (b, 0, low[0]), (b, 0, top[0] - .036), (a, 0, top[0] - .036)]]
    feet = [*(top[1:-1] - .036), low[last]]
    cuts = [[(b, y[k], feet[k - 1]), (a, y[k], feet[k - 1]), (a, y[k], top[k - 1] - .036), (b, y[k], top[k - 1] - .036)] for k in (range(last, last + 1) if closed else range(1, last + 1))]
    m.quads(stuff, sides + under + cuts, tint=tint)          # cuts: between the treads, where no board behind them hides it, and at the foot


def _handrails(m, w, rise, n, high, going, style, tint, plain=False):
    run, soft = (n - 1) * going + .06, 0 if plain else 1
    for s in (-1, 1):
        x = s * (w / 2 - .03)
        post(m, "gloss", x, run, -.05, high + .92, .09, bevel=.006 * soft, tint=tint)
        plate_cap(m, x, run, high + .92, .09, tint, plain=plain)
        a, b = np.array([x, .0, rise]), np.array([x, run, high])
        for lift, wide, t in ((.9, .07, .04), (.12, .04, .06)):
            beam(m, "gloss", a + (0, 0, lift), b + (0, 0, lift), wide, t, bevel=.005 * soft, tint=tint)
        for p in _spots(a, b, .13)[0]:
            beam(m, "gloss", p + (0, 0, .13), p + (0, 0, .89), .032, .032, up=(0, 1, 0), bevel=0, end="none", cut=2, tint=tint)


def plate_cap(m, x, y, z, w, tint, high=.05, plain=False):
    """A low pyramid on top of a post."""
    r = w / 2 + .012
    box(m, "gloss", (x - r, y - r, z), (x + r, y + r, z + .018), bevel=0 if plain else .004, tint=tint)
    c = [(x + a * r * .9, y + b * r * .9, z + .018) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    m.put("gloss", c + [(x, y, z + .018 + high)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], tint=tint)


def skirt(m, a, b, z0, z1, style="lattice", tint="white", age=.4):
    """Closes the gap under a floor, from a to b (left to right from outside). style, with triangles a metre: lattice 150, trellis 100 (wider), slats 70 (upright, with gaps),
    level 25 (boards laid level, with gaps), louvre 30 (the same, tilted), boards 180 (upright, close, ragged at the foot). age: here and there a board is gone."""
    with m.along(a, b):
        SKIRTS.get(style, _ragged)(m, math.dist(a[:2], b[:2]), z0, z1, tint, age)


def _crossed(m, w, z0, z1, tint, age, **how):
    lattice(m, 0, z0, w, z1, tint=tint, frame=True, **how)


def _ragged(m, w, z0, z1, tint, age):
    n = round(w / .15)
    for k in range(n):
        if m.chance(.04 * age * 2):
            continue
        x = w * (k + .5) / n
        foot = z0 - m.rnd(0, .1) * age
        beam(m, "paint", (x, -.012, foot), (x, -.012, z1), w / n - m.rnd(.004, .02), .02, up=(0, -1, 0), bevel=.002, tint=tint, vary=.07)


def _slats(m, w, z0, z1, tint, age):
    """Upright slats with the dark showing between them, nailed to a board along their heads."""
    n = max(1, round(w / .125))
    for x in (np.arange(n) + .5) * w / n:
        if not m.chance(.05 * age):
            beam(m, "paint", (x, 0, z0 + m.rnd(-.03, .01)), (x, 0, z1), .085, .018, up=(0, -1, 0), bevel=0, end="none", tint=tint, vary=.06)
    beam(m, "paint", (0, -.017, z1 - .05), (w, -.017, z1 - .05), .09, .02, up=(0, -1, 0), bevel=.003, cut=2.5, tint=tint)


def _level(m, w, z0, z1, tint, age, tilt=0.):
    """Boards laid level, or tilted like the slats of a shutter, on uprights that stand behind them."""
    n, rad = max(1, round((z1 - z0) / (.14 if not tilt else .11))), math.radians(tilt)
    for z in z1 - (np.arange(n) + .5) * (z1 - z0) / n:
        if not m.chance(.04 * age):
            beam(m, "paint", (0, 0, z), (w, 0, z), .115, .018, up=(0, -math.cos(rad), math.sin(rad)), bevel=0, cut=2.5, tint=tint, vary=.06)
    for x in np.linspace(.05, w - .05, max(2, round(w / 1.2) + 1)):
        beam(m, "paint", (x, .05 if not tilt else .07, z0 - .05), (x, .05 if not tilt else .07, z1), .07, .08, up=(0, -1, 0), bevel=0, end="none", tint=tint, vary=.06)


SKIRTS = dict(lattice=_crossed, trellis=functools.partial(_crossed, gap=.19, wide=.045), slats=_slats, level=_level, louvre=functools.partial(_level, tilt=40), boards=_ragged)


def puddle(m, x, y, z, size=.6):
    """A dark mark under a tap or a cooler."""
    stain(m, "oil", x, y, size, size, .6, z, flat=True)


def ring_of(w, d, inset=0.):
    """A rectangle's corners, counter-clockwise from above, drawn in by inset."""
    return grow(oblong(w, d), -inset)
