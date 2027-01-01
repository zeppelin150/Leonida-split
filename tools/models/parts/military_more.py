"""Tents, flag and loudspeaker poles, the obstacles of an assault course, two guns on mounts, a whole gun post, and a barricade thrown across a street.

Metres, standing at x, y on z, fronts to +y. Sandbags, wire, nets, towers and marks are in military.py. The guns are outlines of no make in solid metal, scenery like the
rest: nothing on them moves or works.
"""
import math

import numpy as np

from shop.colour import shade
from shop.colour import tint as light
from shop.mesh import net_normals, unit
from shop.solids import beam, box, lathe, rod, tube

from . import yard_more
from .fittings import bend, hang, hoop
from .military import _guy, camonet, crates, knife_rest, sandbag_ring, sandbag_wall
from .signs_more import place
from .steel import CONCRETE, foot, nuts
from .steel_more import sheeting
from .wear import stain
from .yard_fences import barbed, razor

OLIVE, TAN = "#73725a", "#b9a780"


# tents --------------------------------------------------------------------------------------------------------

def _skin(m, corner, along, up, bows, sag, tint, rows=5, cols=4, seams=0):
    """One side of a tent: cloth from corner, so far along and so far up, tight over its bows (their places, 0 to 1), hanging in between and creased towards the ropes that
    pull at the foot of each. seams: how many run up each bay. Gives back its net."""
    corner, along, up = (np.asarray(v, float) for v in (corner, along, up))
    long, tall, out = np.linalg.norm(along), np.linalg.norm(up), unit(np.cross(along, up))
    u = np.unique(np.round(np.concatenate([np.linspace(a, b, cols + 1) for a, b in zip(bows, bows[1:])] + [[0, 1]]), 5))
    k = np.clip(np.searchsorted(bows, u + 1e-4, "right") - 1, 0, len(bows) - 2)
    loose = np.sin(math.pi * np.clip((u - np.take(bows, k)) / (np.take(bows, k + 1) - np.take(bows, k)), 0, 1)) * (1 + m.dice.normal(0, .12, len(u)))
    v = np.linspace(0, 1, rows + 1)[:, None]
    dip = np.sin(math.pi * (.05 + .95 * v)) * loose * (1 + m.dice.normal(0, .1, (rows + 1, len(u))))
    crease = sum(np.sin(np.arctan2(v * tall, (u - b) * long) * 9 + 2 * b) * np.exp(-(r := np.hypot((u - b) * long, v * tall)) / .8) * np.minimum(1, r / .3) for b in bows)
    p = corner + up * v[..., None] + along * u[None, :, None] + out * (.03 * crease - sag * dip)[..., None]
    p[..., 2] -= sag * .35 * loose * (up[2] < .8 * tall or up[2] > 2.)
    tone = (1.08 - .2 * np.clip(dip, 0, 1.2) + .2 * crease) * (1 + m.dice.normal(0, .05, len(u))) * (1 + m.dice.normal(0, .03, p.shape[:2]))
    mud = (np.clip(1 - v * tall / .55, 0, 1) * m.dice.uniform(.25, .9, len(u)) * (corner[2] < .2))[..., None]     # what the rain throws up
    n = unit(net_normals(p) + along / long * m.dice.normal(0, .13, len(u))[:, None])                 # folds too shallow to be worth corners of their own
    m.grid("canvas", p, n, np.stack(np.broadcast_arrays(u * long, v * tall), -1) + m.dice.uniform(0, 5, 2),
           tint=(light(tint) * tone[..., None] * (1 - mud) + light("#a08c6c") * mud).reshape(-1, 3))
    if seams:
        _sewn(m, p, along / long * .03, out, tint, cols // seams, round(long * .25))
    return p


def _sewn(m, p, side, out, tint, every, patches_):
    """Seams up the cloth, and patches sewn on here and there."""
    rows, many = p.shape[0] - 1, p.shape[1]
    for c in range(0, many, every):
        way = side * (1 if c < many - 1 else -1)
        m.grid("canvas", np.stack([p[:, c], p[:, c] + way], 1)[:, :: 1 if c < many - 1 else -1] + out * .007, tint=shade(tint, .8))
    for _ in range(patches_):
        a, b = int(m.dice.integers(1, rows - 1)), int(m.dice.integers(1, many - 2))
        q = np.array([p[a, b], p[a, b + 1], p[a + 1, b + 1], p[a + 1, b]])
        m.quads("canvas", [q.mean(0) + (q - q.mean(0)) * .7 + out * .012], tint=shade(tint, m.pick((.78, 1.2))))


def _tent(m, w, d, h, wall, bays, tint, sag, doors, rolled, plain):
    """The cloth of a tent, its ridge along y: a roof with a hanging edge and seams over the bows, side walls (or their rolls), both ends with flaps drawn aside."""
    e, over, trim, fine = w / 2 + .1, .12, shade(tint, .8), (2, 2) if plain else (7, 8)
    low, bows = wall - .1 * (h - wall) / (w / 2), np.linspace(over, d + over, bays + 1) / (d + 2 * over)
    for s in (1, -1):
        p = _skin(m, (s * e, -s * (d / 2 + over), low), (0, s * (d + 2 * over), 0), (-s * e, 0, h - low), bows, sag, tint, *fine, 0 if plain else 2)
        drop = .17 + .02 * (np.arange(p.shape[1]) % 2)
        m.grid("canvas", np.stack([p[0] - np.stack([-s * .012 + 0 * drop, 0 * drop, drop], -1), p[0]]), tint=trim)
        for k in range(bays):
            y = -s * d / 2 + s * d * k / bays
            if (s, k) in rolled:
                _roll(m, (s * (w / 2 - .03), y, wall - .27), (s * (w / 2 - .03), y + s * d / bays, wall - .27), tint)
            else:
                _skin(m, (s * w / 2, y, 0), (0, s * d / bays, 0), (0, 0, wall), (0, 1), sag * .5, tint, 2 if plain else 4, fine[1] // 2)
                m.quads("canvas", [[(s * (w / 2 + .22), y, .012), (s * (w / 2 + .22), y + s * d / bays, .012), (s * w / 2, y + s * d / bays, .05), (s * w / 2, y, .05)]], tint=trim)
    for s, open_ in zip((1, -1), doors):
        for k in (1, -1):
            _flap(m, s, k, w, d, h, wall, open_, tint, plain)


def _roll(m, a, b, tint):
    """A tent's side rolled up and tied under its eave."""
    line = hang(a, b, .05, 4)
    tube(m, "canvas", line, [.075, .09, .08, .09, .075], 7, tint=tint)
    for t in (.15, .5, .85):
        hoop(m, line[0] + (line[-1] - line[0]) * t - (0, 0, .2 * t * (1 - t)), np.subtract(b, a), .093, .008, "canvas", 7, shade(tint, .7))


def _flap(m, s, k, w, d, h, wall, open_, tint, plain):
    """Half of a tent's end: hung from the slope, its inner edge drawn aside and tied."""
    z = np.r_[np.linspace(0, wall, 3 if plain else 4), np.linspace(wall, h, 3 if plain else 5)[1:]]
    far = np.minimum(w / 2, w / 2 * (h - z) / (h - wall))
    near = np.minimum(open_ / 2 * (1 - (z / h) ** 1.7), far * .97)
    t = np.linspace(0, 1, 4 if plain else 6)
    x = near[:, None] + (far - near)[:, None] * t
    y = d / 2 + (open_ > 0) * .05 * (1 - t) ** 2 * np.sin(z * 2.6)[:, None] + .022 * np.sin(t * 15 + 1)[None] * np.sin(math.pi * np.clip(z / h, 0, 1))[:, None]
    p = np.stack([k * x, s * y, np.broadcast_to(z[:, None], x.shape)], -1)
    p_ = p if s * k < 0 else p[:, ::-1]
    n = net_normals(p_)
    n[np.linalg.norm(n, axis=-1) < .5] = 0, s, 0                                                   # all corners meet at the ridge
    m.grid("canvas", p_, n, tint=tint)
    if open_ and not plain:
        tube(m, "canvas", p[:-1, 0] + (0, s * .02, 0), .045, 5, end="none", tint=shade(tint, .92)), hoop(m, p[2, 0] + (0, s * .02, 0), (0, 0, 1), .052, .01, "rope", 6, None)


def _ropes(m, w, d, h, wall, bays, reach, plain):
    """Guy ropes: one from each bow to both sides, two from each end of the ridge."""
    low = wall - .1 * (h - wall) / (w / 2)
    for s in (1, -1):
        for k in range(bays + 1):
            y = d * k / bays - d / 2
            _guy(m, (s * (w / 2 + .1), y, low), np.array([s * reach, (k == bays) * .5 - (k == 0) * .5, -low]), plain)
        for c in (-1, 1):
            _guy(m, (0, s * (d / 2 + .1), h - .03), np.array([c * 1.3, s * (reach + .7), .03 - h]), plain)


def ridge_tent(m, w=3.2, d=4.6, h=2.25, wall=.55, x=0., y=0., z=0., turn=0., tint=OLIVE, open=1.1, back=0., guys=True, plain=False):
    """A ridge tent on two poles, sagging, its flaps drawn aside by open metres in front and back metres behind. 1,550 triangles, plain 420."""
    with m.at(x, y, z, turn):
        _tent(m, w, d, h, wall, 2, tint, .11, (open, back), (), plain)
        for s in (1, -1):
            rod(m, "dark", (0, s * (d / 2 - .08), -.05), (0, s * (d / 2 - .08), h - .05), .03, 5 if plain else 7)
        rod(m, "dark", (0, -d / 2, h - .09), (0, d / 2, h - .09), .028, 5 if plain else 7)
        m.quads("canvas", [[(-w / 2, -d / 2, .025), (w / 2, -d / 2, .025), (w / 2, d / 2, .025), (-w / 2, d / 2, .025)]], tint=shade(tint, .55))
        if guys:
            _ropes(m, w, d, h, wall, 2, .9, plain)


def frame_tent(m, w=5.4, d=8.4, h=3., wall=1.8, bays=3, x=0., y=0., z=0., turn=0., tint=OLIVE, open=1.6, back=0., rolled=((1, 1),), guys=True, plain=False, poles=("duct", None)):
    """A big tent on a steel frame. rolled: which parts of its sides are rolled up, as (1 right or -1 left, number of the bay). 2,350 triangles, plain 820.
    poles: what its frame is made of, and its paint. Bare duct mirrors the sky and looks blue in the shade; ("paint", "sage") and the like don't."""
    with m.at(x, y, z, turn):
        _tent(m, w, d, h, wall, bays, tint, .09, (open, back), rolled, plain)
        seg, e = 4 if plain else 6, w / 2 - .09
        for c in np.linspace(-d / 2 + .05, d / 2 - .05, bays + 1):
            tube(m, poles[0], [(-e, c, 0), (-e, c, wall - .1), (0, c, h - .1), (e, c, wall - .1), (e, c, 0)], .024, seg, end="none", tint=poles[1])
        for a, b in ((-e, wall - .13), (0, h - .14), (e, wall - .13)):
            rod(m, poles[0], (a, -d / 2 + .05, b), (a, d / 2 - .05, b), .02, seg, tint=poles[1])
        m.quads("canvas", [[(-w / 2, -d / 2, .025), (w / 2, -d / 2, .025), (w / 2, d / 2, .025), (-w / 2, d / 2, .025)]], tint=shade(tint, .55))
        if guys:
            _ropes(m, w, d, h, wall, bays, 1.2, plain)


# poles --------------------------------------------------------------------------------------------------------

def flagpole(m, high=9., kind="flag_sol", size=1.5, x=0., y=0., z=0., turn=0., tint="white", stones=True, wind=.55, plain=False):
    """A flagpole for a parade ground: steps of concrete, whitewashed stones round them, halyard and cleat, a flag so high from the signs picture (None leaves the pole bare).
    790 triangles, plain 230. Small flags on walls are in signs_more.flag."""
    seg = 7 if plain else 12
    with m.at(x, y, z, turn):
        lathe(m, "concrete", [(.75, -.1), (.75, .14), (.72, .17), (.45, .17), (.45, .32), (.42, .35), (0, .35)], seg=seg, limit=30, tint=CONCRETE)
        lathe(m, "gloss", [(.085, .34), (.085, .7), (.065, .74), (.038, high)], seg=6 if plain else 9, limit=40, tint=tint)
        lathe(m, "gloss", [(.055, high), (.055, high + .03), (.03, high + .05), (.075, high + .1), (.075, high + .15), (0, high + .2)], seg=7, limit=100, tint="gold")
        for k in range(0 if plain or not stones else 11):
            a, r = k / 11 * 2 * math.pi, m.rnd(.13, .18)
            lathe(m, "stone", [(r, -.05), (r * 1.05, .07), (r * .6, .17), (0, .19)], 1.25 * math.cos(a), 1.25 * math.sin(a), 0, 5, limit=70, first=m.rnd(0, 90), tint="white", vary=.05)
        if not plain:
            for s in (-.02, .02):
                tube(m, "rope", [(s, .078, 1.25), (s, .075, high * .6), (s, .065, high - .03)], .006, 3, end="none", tint="chalk")
            box(m, "iron", (-.02, .06, 1.1), (.02, .1, 1.3), .004, tint="charcoal")
        if kind:
            _flag(m, kind, size, high - .15, wind, plain)


def _flag(m, kind, high, top, wind, plain):
    """A flag flying from a pole, its top edge at top."""
    (u0, v0, u1, v1), wide, tall, stuff = place(kind)
    t, s = np.meshgrid(np.linspace(0, 1, 5 if plain else 8), np.linspace(0, 1, 8 if plain else 15), indexing="ij")
    sink, a = math.radians(62 * (1 - wind)), m.rnd(0, 6)
    fly = np.array([math.cos(sink), 0, -math.sin(sink)])
    wave = high * s ** .7 * (.1 * np.sin(s * 9 - t * 1.6 + a) + .05 * np.sin(s * 17 + t * 2.5))
    p = np.array([.06, 0, top]) - np.array([0, 0, 1.]) * (t * high)[..., None] + fly * (s * high * wide / tall * .96)[..., None] + np.array([0, 1., 0]) * wave[..., None]
    m.grid(stuff, p, net_normals(p), np.stack([u0 + (u1 - u0) * s, v1 - (v1 - v0) * t], -1))


def speakers(m, h=5.2, n=3, x=0., y=0., z=0., turn=0., tint="grey", lamp=False, plain=False):
    """A post with horn loudspeakers at its head, the first to the front, their cable and a box. 840 triangles for three, plain 470."""
    seg = 7 if plain else 11
    with m.at(x, y, z, turn):
        rod(m, "dark", (0, 0, -.2), (0, 0, h), .09, 6 if plain else 9, 1.5, taper=.75)
        for k in range(n):
            with m.at(0, 0, h - .22 - .1 * (k // 2), turn=k * 360 / n + m.rnd(-8, 8) * (k > 0)), m.at(0, .13, 0, tip=-98):
                lathe(m, "steel", [(0, -.06), (.075, -.05), (.075, .07), (.045, .09), (.06, .2),
                                     (.115, .31), (.205, .4), (.21, .415), (.195, .41), (.1, .31), (0, .2)], seg=seg, limit=50, tint=tint)
                box(m, "steel", (-.03, -.03, -.13), (.03, .03, -.04), 0, tint="charcoal")
        if not plain:
            tube(m, "rubber", bend([(.04, .09, h - .5), (.05, .1, 2.2), (.05, .1, 1.45)], .05, 2), .011, 4, end="none", tint="black")
            box(m, "steel", (-.1, .075, 1.1), (.13, .2, 1.45), .006, tint=tint), hoop(m, (0, 0, 2.2), (0, 0, 1), .1, .008, "iron", 8, "silver")
            stain(m, "rustrun", 0, 1.1, .16, .5, .6, y=-.1)
        if lamp:
            yard_more.lamp_head(m, 0, .1, h - .9, .3, 35, plain=plain)


# an assault course --------------------------------------------------------------------------------------------

def _goal(m, wide, high, struts=1.6, r=.11, plain=False):
    """Two posts with a round beam over them, each propped fore and aft, strapped and bolted."""
    seg = 6 if plain else 9
    rod(m, "bare", (-wide / 2 - .35, 0, high), (wide / 2 + .35, 0, high), r, seg, 1.5)
    for s in (-1, 1):
        rod(m, "bare", (s * wide / 2, 0, -.3), (s * wide / 2, 0, high), r, seg, 1.5)
        for t in (-1, 1) if struts else ():
            rod(m, "bare", (s * wide / 2, t * struts, -.15), (s * wide / 2, t * .06, high * .72), r * .72, seg, 1.5)
        for t in (-1, 1) if not plain else ():
            box(m, "steel", (s * wide / 2 - .04, t * (r + .004) - .006, high - .35), (s * wide / 2 + .04, t * (r + .004) + .006, high + r * .8), 0, tint="charcoal")
            nuts(m, [(s * wide / 2, t * (r + .01), high - c) for c in (.05, .28)], (0, t, 0), .016)


def _pit(m, wide, long, plain):
    """Sand raked up inside a frame of sleepers."""
    x, y = wide / 2, long / 2
    for a, b in (((-x - .1, -y), (x + .1, -y)), ((x, .1 - y), (x, y - .1)), ((x + .1, y), (-x - .1, y)), ((-x, y - .1), (-x, .1 - y))):          # two run through at the corners
        beam(m, "dark", (*a, .07), (*b, .07), .2, .24, None, 0 if plain else .012, 1.5)
    nx, ny = max(3, round(wide / .8)), max(3, round(long / .8))
    u, v = np.meshgrid(np.linspace(-.5, .5, nx + 1), np.linspace(-.5, .5, ny + 1))
    inside = (np.abs(u) < .49) & (np.abs(v) < .49)
    m.grid("sand", np.stack([u * wide, v * long, .07 + inside * m.dice.uniform(-.03, .07, u.shape)], -1))


def _climbing(m, x, y, top, low=.35, knots=.55, r=.017):
    """A rope to climb, knotted, hanging from top."""
    sway = m.rnd(-.05, .05)
    tube(m, "rope", [(x, y, top), (x + sway * .5, y, (top + low) / 2), (x + sway, y, low)], r, 5)
    for z in np.arange(low + .03, top - .3, knots):
        lathe(m, "rope", [(0, -.045), (r * 2.3, 0), (0, .045)], x + sway * (top - z) / (top - low), y, z, 6, limit=90)


def climb_wall(m, wide=3.6, high=2.8, ropes=2, x=0., y=0., z=0., turn=0., tint=None, plain=False):
    """A wall of planks to get over, ropes down its face, posts propped behind, mud where boots have been. 1,000 triangles. Lower than 2 m it has no ropes: a row of those makes hurdles."""
    with m.at(x, y, z, turn):
        n = round(high / .2)
        for k in range(n):
            a, b = m.rnd(-.02, .02), m.rnd(-.008, .008)
            box(m, "bare", (-wide / 2 + a, -.02 + b, k * high / n + .004), (wide / 2 + a, .025 + b, (k + 1) * high / n - .004), 0, 1.4, tint=tint, vary=.08)
        rod(m, "bare", (-wide / 2 - .1, 0, high + .03), (wide / 2 + .1, 0, high + .03), .065, 8, 1.5)
        for c in np.linspace(-wide / 2 + .2, wide / 2 - .2, max(2, round(wide / 1.6))):
            rod(m, "bare", (c, -.12, -.3), (c, -.12, high - .03), .085, 7, 1.5), rod(m, "bare", (c, -high * .5, -.15), (c, -.16, high * .7), .065, 7, 1.5)
            nuts(m, [] if plain else [(c, .028, h) for h in np.arange(.3, high, .6)], (0, 1, 0), .014)
        for k in range(ropes if high > 2 else 0):
            c = (k + .5 - ropes / 2) * wide / ropes
            _climbing(m, c, .1, high + .1, .4), tube(m, "rope", bend([(c, .1, high + .09), (c, 0, high + .12), (c, -.1, high - .15)], .05, 2), .017, 5)
        with m.at(0, .03, 0, turn=180):
            for _ in range(int(wide * .8)):
                stain(m, m.pick(("mud", "blot", "soot")), m.rnd(-.4, .4) * wide, m.rnd(.5, high * .8), m.rnd(.4, .9), m.rnd(.4, .7), .7)


def balance(m, n=3, long=4., high=.6, x=0., y=0., z=0., turn=0., plain=False):
    """Beams to balance along, end to end in a zigzag towards the front, on short crossed legs. 165 triangles each."""
    with m.at(x, y, z, turn):
        a = np.array([0, -n * long * .42, 0.])
        for k in range(n):
            b = a + long * np.array([math.sin(.55) * (1 if k % 2 else -1), math.cos(.55), 0])
            way = unit(b - a)
            side = np.array([-way[1], way[0], 0])
            rod(m, "bare", a + (0, 0, high), b - way * .14 + (0, 0, high), .1, 6 if plain else 9, 1.5)
            for t in (.1, .88):
                at = a + (b - a) * t
                for s in (-1, 1):
                    rod(m, "bare", at + side * s * .32 + way * s * .05 - (0, 0, .15), at - side * s * .14 + way * s * .05 + (0, 0, high + .12), .05, 5 if plain else 7)
            a = b


def rope_climb(m, wide=6., high=5., ropes=5, x=0., y=0., z=0., turn=0., pit=True, plain=False):
    """A beam on posts hung with knotted ropes over a pit of sand. 1,800 triangles, plain 880."""
    with m.at(x, y, z, turn):
        _goal(m, wide, high, plain=plain)
        for c in (np.arange(ropes) + .5) / ropes * (wide - .6) - (wide - .6) / 2:
            _climbing(m, c, 0, high - .08, knots=.55 if not plain else 1.2)
            if not plain:
                hoop(m, (c, 0, high), (1, 0, 0), .125, .012, "rope", 8, None)
        if pit:
            _pit(m, wide - .4, 2.6, plain)


def cargo_net(m, wide=5., high=4.5, slope=1.5, mesh=.34, x=0., y=0., z=0., turn=0., pit=True, plain=False):
    """A scrambling net of thick rope from a beam down to a log that lies slope metres in front. 2,100 triangles, plain 1,000."""
    with m.at(x, y, z, turn):
        _goal(m, wide, high, plain=plain)
        rod(m, "bare", (-wide / 2, slope, .12), (wide / 2, slope, .12), .12, 7, 1.5)
        gap, span = mesh * (1.7 if plain else 1), wide - .5
        x_, t = np.linspace(-span / 2, span / 2, round(span / gap) + 1), np.linspace(0, 1, 5 if plain else 7)
        a = m.dice.uniform(0, 6, 2)
        def sheet(u, v):
            slack = np.sin(math.pi * v)
            return np.stack([u * (1 - .06 * slack), slope * (1 - v) + .11 + .02 * np.sin(u * 2 + a[0]) - .18 * slack, .2 + (high - .15) * v + .03 * np.sin(u * 3.1 + a[1] + v * 7) * slack], -1)
        for u in x_:
            tube(m, "rope", sheet(np.full(len(t), u), t), .014, 3, end="none")
        for v in np.linspace(0, 1, round(math.hypot(high, slope) / gap) + 1):
            tube(m, "rope", sheet(x_[::2], np.full(len(x_[::2]), v)) + (0, .012, 0), .014, 3, end="none")
        if pit:
            with m.at(0, .6):
                _pit(m, wide - .4, 3.2, plain)


def tunnels(m, n=3, r=.5, long=3.4, x=0., y=0., z=0., turn=0., tint=None, plain=False):
    """Concrete pipes to crawl through, side by side, sunk a little and banked with sand. 210 triangles each, plain 140."""
    seg, t = 10 if plain else 16, .07
    with m.at(x, y, z, turn):
        for k in range(n):
            with m.at((k - (n - 1) / 2) * (r * 2 + .32), m.rnd(-.08, .08), r - .08, tip=-90), m.at(z=-long / 2, turn=m.rnd(0, 90)):
                lathe(m, "cement", [(r, 0), (r + t, 0), (r + t, long - .2), (r + t * 1.7, long - .18), (r + t * 1.7, long), (r, long)], seg=seg, limit=30, tint=tint)
                lathe(m, "cement", [(r, long), (r, 0)], seg=seg, limit=30, tint="#a59f92")
        for k in range(n + 1):
            c = (k - n / 2) * (r * 2 + .32)
            wide = lambda a: a * (.22 + .58 * (k in (0, n)) * (a * (k - n / 2) > 0))                         # the last ones run out to the side
            net = np.array([[(c + wide(a), b * long * .47, max(-.03, h * m.rnd(.8, 1.15) * r)) for a in (-1, 0, 1)] for b, h in ((-1, -.1), (-.8, .8), (0, 1.), (.8, .8), (1, -.1))])
            net[:, (0, 2), 2] = np.minimum(net[:, (0, 2), 2], r * .25)
            m.grid("sand", net)


def crawl(m, wide=3.6, long=7., high=.46, gap=1.15, x=0., y=0., z=0., turn=0., plain=False):
    """Barbed wire strung low over the ground on stakes, lengthwise, across and crosswise, with a strip of sand below. 630 triangles, plain 440."""
    n = max(2, round(long / gap))
    spot = np.array([[((i / 2 - .5) * wide, (j / n - .5) * long, high + .03 * math.sin(i * 7 + j * 3)) for i in range(3)] for j in range(n + 1)])
    with m.at(x, y, z, turn):
        for a in np.concatenate([spot[:, 0], spot[:, 2], spot[::2, 1]]):
            beam(m, "dock", (a[0], a[1], -.1), (a[0] + m.rnd(-.03, .03), a[1] + m.rnd(-.03, .03), high + .07), .07, .07, None, 0)
        for line in (*spot, *np.swapaxes(spot, 0, 1)):                                                # across, then lengthwise, then crosswise
            barbed(m, line, .025, thread=not plain)
        for i in (0, 1):
            barbed(m, [spot[j, i + (i + j) % 2] for j in range(n + 1)], .03, thread=False)
        _sand(m, wide + .6, long + .8)


def _sand(m, wide, long):
    """The sand under a crawl, trodden uneven but for its edges."""
    rise = lambda a, b: .015 + m.rnd(0, .05) * (0 < a < 1 and 0 < b < 6)
    m.grid("sand", np.array([[((a - .5) * wide, (b / 6 - .5) * long, rise(a, b)) for a in np.linspace(0, 1, 5)] for b in range(7)]))


def tyre_run(m, n=12, r=.42, x=0., y=0., z=0., turn=0.):
    """Two rows of tyres laid flat to run through, from the back to the front. 120 triangles each."""
    with m.at(x, y, z, turn):
        for k in range(n):
            yard_more.tyres(m, 1, (k % 2 - .5) * r * 2.02 + m.rnd(-.03, .03), (k - n / 2) * r * 1.02, 0, r * m.rnd(.94, 1.04), .2, loose=.05)


# guns, as scenery ---------------------------------------------------------------------------------------------

def _mount(m, kind, h, tint):
    """What a gun stands on: a tripod, or a post bolted to a truck's bed."""
    if kind == "tripod":
        for a, far in ((65, .62), (115, .62), (270, .95)):
            end = np.array([math.cos(math.radians(a)) * far, math.sin(math.radians(a)) * far, .015])
            rod(m, "steel", end * (.12, .12, 0) + (0, 0, h - .05), end, .024, 7, tint=tint), lathe(m, "steel", [(0, 0), (.07, 0), (.06, .02), (0, .022)], *end[:2], 0, 8, tint=tint)
        c = -.114 - .836 * (h * .48 - .05) / (h - .065)                                            # where the back leg is at that height
        rod(m, "steel", (-.2, c, h * .52), (.2, c, h * .52), .014, 6, tint=tint)
        lathe(m, "steel", [(0, h - .16), (.055, h - .14), (.07, h - .05), (.045, h - .02), (.04, h + .03), (0, h + .03)], seg=9, tint=tint)
    else:
        lathe(m, "steel", [(.055, .02), (.05, h - .1), (.07, h - .09), (.07, h - .02), (.03, h), (.03, h + .03), (0, h + .03)], seg=9, limit=30, tint=tint), foot(m, 0, 0, 0, .34, 0, tint)
        for a in range(0, 360, 90):
            with m.at(turn=a):
                m.put("steel", [(a_, b, c) for b in (-.004, .004) for a_, c in ((.05, .03), (.16, .03), (.05, .2))], [(0, 1, 2), (3, 5, 4), (1, 4, 5), (1, 5, 2)], tint=tint)


def machine_gun(m, x=0., y=0., z=0., turn=0., mount="tripod", axis=1.12, aim=(0., 4.), tint="gunmetal", tin=True, shield=False):
    """A heavy machine gun of no make, its barrel to the front at axis high: body, jacket, grips, sights, a tin with its belt. mount: tripod or post. shield stands a steel plate
    before it. aim: degrees aside and up. 1,000 triangles."""
    look = dict(tint=tint)
    with m.at(x, y, z, turn):
        _mount(m, mount, axis - .1, "army" if mount == "tripod" else "charcoal")
        with m.at(0, 0, axis, turn=aim[0], tip=aim[1]):
            box(m, "steel", (-.045, -.5, -.06), (.045, .14, .07), .008, **look), box(m, "steel", (-.038, -.4, .07), (.038, .12, .098), .008, **look)
            box(m, "steel", (-.085, -.1, .0), (.085, .05, .055), .006, **look), box(m, "steel", (-.055, -.3, -.11), (.055, .2, -.06), .006, tint="army")
            for s in (-1, 1):
                rod(m, "dark", (s * .075, -.6, -.06), (s * .075, -.6, .065), .016, 7), beam(m, "steel", (s * .075, -.6, .0), (s * .03, -.49, .0), .014, .03, None, 0, **look)
            with m.at(tip=-90):
                lathe(m, "steel", [(.034, .14), (.034, .46), (.026, .48), (.018, .48), (.0155, 1.16), (.025, 1.17), (.027, 1.26), (.012, 1.27), (.01, 1.2)], seg=9, limit=30, **look)
            for k in range(6):
                for s in (-1, 1):
                    m.quads("iron", [[(s * .0352, b + k * .045, c) for b, c in ((.18, -.008), (.205, -.008), (.205, .008), (.18, .008))][::s]], tint="black")
            box(m, "steel", (-.008, .4, .03), (.008, .42, .09), 0, **look), box(m, "steel", (-.02, -.36, .098), (.02, -.34, .15), 0, **look)
            rod(m, "steel", (.045, -.25, .02), (.12, -.25, .02), .01, 6, **look)
            if tin:
                _belt(m)
            if shield:
                for s in (-1, 1):
                    with m.at(s * .05, .2, 0, turn=s * -14):
                        box(m, "steel", (min(0, s * .42), 0, -.34), (max(0, s * .42), .008, .36), 0, .5, tint="army")


def _belt(m):
    """An ammunition tin on the left of a gun, and the belt going up into it."""
    box(m, "steel", (-.3, -.17, -.19), (-.13, .13, .0), .008, tint="army"), box(m, "steel", (-.135, -.08, -.1), (-.05, .05, -.085), 0, tint="army")
    t = np.linspace(0, 1, 9)
    line = np.stack([-.2 + .12 * t, 0 * t, .0 + .1 * np.sin(math.pi * (.1 + .75 * t)) - .03 * t], -1)
    for p in line:
        rod(m, "brass", p + (0, -.075, 0), p + (0, .03, 0), .0085, 5, tint="gold")
        rod(m, "brass", p + (0, .03, 0), p + (0, .058, 0), .006, 4, tint="rust")


def recoilless(m, x=0., y=0., z=0., turn=0., mount="tripod", axis=1.2, aim=(0., 3.), long=2.7, tint="olive"):
    """A long recoilless tube of no make, open at both ends, a flared vent behind: its barrel to the front at axis high, with a sight, hand wheels and a thin tube on top.
    1,000 triangles."""
    look, far = dict(tint=tint), long * .62
    with m.at(x, y, z, turn):
        _mount(m, mount, axis - .13, "army" if mount == "tripod" else "charcoal")
        with m.at(0, 0, axis, turn=aim[0], tip=aim[1]):
            with m.at(tip=-90):
                back = far - long
                lathe(m, "steel", [(.105, back), (.11, back + .01), (.06, back + .2), (.092, back + .23), (.092, back + .72),
                                     (.066, back + .86), (.06, far - .09), (.074, far - .08), (.074, far), (.052, far), (.05, far - .3)],
                      seg=12, limit=25, **look)
                for inside in ([(.045, back + .2), (.105, back)], [(.051, far - .28), (0, far - .28)], [(0, back + .17), (.06, back + .17)]):
                    lathe(m, "iron", inside, seg=12, tint="black")
                for c in (back + .3, back + .62):
                    hoop(m, (0, 0, c), (0, 0, 1), .094, .012, "steel", 10, "charcoal")
            box(m, "steel", (-.05, -.2, -.12), (.05, .22, -.055), .008, tint="army")
            rod(m, "steel", (0, -.1, .085), (0, .95, .085), .014, 6, tint="charcoal")
            for c in (0, .7):
                box(m, "steel", (-.018, c, .055), (.018, c + .05, .09), 0, **look)
            box(m, "steel", (-.2, -.14, .03), (-.1, .04, .14), .008, tint="charcoal"), rod(m, "rubber", (-.15, -.24, .09), (-.15, -.12, .09), .028, 8)
            beam(m, "steel", (-.11, -.05, .02), (-.05, -.05, .0), .04, .03, None, 0, **look)
            for at, way in (((.1, -.1, -.09), (1, 0, 0)), ((0, -.3, -.1), (0, 1, 0))):
                hoop(m, at, way, .07, .008, "steel", 10, "charcoal"), rod(m, "steel", np.array(at) - np.array(way) * .05, np.array(at) + np.array(way) * .02, .012, 6, tint="charcoal")


def gun_post(m, r=1.7, gun="machine", x=0., y=0., z=0., turn=0., net=True, wire=True, stores=True, plain=False):
    """A whole post: a ring of sandbags with a gun in its slot, a net over it, wire in front, crates behind. gun: machine, recoilless or None. 11,900 triangles, plain 6,900."""
    with m.at(x, y, z, turn):
        sandbag_ring(m, r, 1.06, sill=.72, plain=plain)
        if gun:
            (machine_gun if gun == "machine" else recoilless)(m, 0, r * .38, 0, aim=(m.rnd(-9, 9), 3.))
        if net:
            camonet(m, r * 4.1, r * 3.5, 2.7, 1.66, 0, -.25, plain=plain)
        if wire:
            razor(m, [(-r * 2.1, r + 2.1, 0), (0, r + 2.5, 0), (r * 2.1, r + 2.1, 0)], .36, plain=plain), knife_rest(m, x=r * 2.1 + 1.9, y=r + 1.3, turn=-28, plain=plain)
        if stores:
            crates(m, 2, 2, 2, r + 1.25, -1., turn=84, open=not plain)


# a street that is held ----------------------------------------------------------------------------------------

def barricade(m, a=(-4., 0.), b=(4., 0.), wire=True, bags=True, rough=1., plain=False):
    """A barricade across a street from a to b, its outside on the right as you walk: drums filled with concrete, cable reels, tyres, pallets on edge, roofing sheets propped
    between them, planks over all, a few courses of sandbags before it and wire on top. 930 triangles a metre, plain 540."""
    with m.along(a, b):
        long, at, last = math.dist(a, b), .1, None
        while at < long - .5:
            last = m.pick([k for k in PILES if k != last])
            at += PILES[last](m, at, rough, plain)
        for c in np.arange(.5, long - 1.2, 2.3):
            beam(m, "dock", (c, .1, .93), (c + m.rnd(1.6, 2.4), .15, .97 + m.rnd(0, .08)), .2, .045, None, 0, 1.3, vary=.08)
        if bags:
            sandbag_wall(m, ((.1, -.95), (long - .1, -.95)), .5, worn=.5, plain=plain)
        if wire:
            razor(m, [(0, -.1, .95), (long / 2, .05, 1.05), (long, -.1, .95)], .27, plain=plain)


def _two_drums(m, at, rough, plain):
    for k in range(2):
        yard_more.drum(m, at + .32 + .62 * k, m.rnd(-.05, .1), 0, fill="concrete" if m.chance(.7) else None, turn=m.rnd(0, 360), plain=plain)
    return 1.28


def _a_reel(m, at, rough, plain):
    yard_more.reel(m, at + .62, 0, 0, .62, .6, turn=90 + m.rnd(-10, 10), cable=None, plain=plain)
    return 1.28


def _some_tyres(m, at, rough, plain):
    yard_more.tyres(m, 5, at + .36, .05, 0, loose=.05, seg=8 if plain else 12), yard_more.tyres(m, 4, at + 1.03, -.05, 0, loose=.05, seg=8 if plain else 12)
    return 1.4


def _sheets(m, at, rough, plain):
    for k in range(2):
        with m.at(at + .75 * k, .05 - .06 * k, 0, tip=-9 - 5 * k, lean=m.rnd(-5, 5) * rough):
            sheeting(m, 0, .95, .0, m.rnd(1.35, 1.9), "wave", tint=m.pick(("silver", "aqua", "#b9a58c")), age=.9, dents=1., screws=0, back="ribs", plain=plain)
    rod(m, "dock", (at + .3, .9, -.05), (at + .5, .3, 1.2), .04, 6), rod(m, "dock", (at + 1.3, .95, -.05), (at + 1.2, .3, 1.15), .04, 6)
    return 1.6


def _pallet_up(m, at, rough, plain):
    with m.at(at + .64, .2, .02, tip=78, turn=m.rnd(-5, 5)):
        yard_more.pallets(m, 2, 0, .42, 0, loose=5 * rough, plain=plain)
    return 1.3


PILES = dict(drums=_two_drums, reel=_a_reel, tyres=_some_tyres, sheets=_sheets, pallets=_pallet_up)
