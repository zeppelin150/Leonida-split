"""Plant: storage tanks standing, lying and round, a water tower, pipes with their flanges, valves and stands.

Each stands at the origin on the ground, or takes points. Stairs, ladders and railings come from steel.py.
"""
import math

import numpy as np

from pictures.damage import spot
from shop import letters, stuffs
from shop.mesh import unit
from shop.solids import beam, box, distinct, frame, lathe, plate, rod, tube

from . import steel
from .fittings import bend, spaced
from .steel import CONCRETE, bar, foot, nuts
from .steel_more import BLOOMS, askew, mark
from .wear import STREAKS

stuffs.add("plates", "plates", 6.)                                            # welded plate, as on a ship's side: see hulls.py


# tanks --------------------------------------------------------------------------------------------------------

def _side(a, r, seg):
    """How far from its middle a tank's side is at angle a: it is a ring of flat plates, and whatever lies on it has to follow them."""
    half = math.pi / seg
    return r * math.cos(half) / np.cos(a % (2 * half) - half)


def _corners(a0, a1, seg):
    """Angles from a0 to a1 with every corner of the ring among them."""
    a = np.arange(math.ceil(a0 * seg / 2 / math.pi), a1 * seg / 2 / math.pi) * 2 * math.pi / seg
    return np.r_[a0, a[(a > a0 + .002) & (a < a1 - .002)], a1]


def _round_sheet(m, stuff, r, rows, a0, a1, uv, fade=None, tint=None, seg=40):
    """A layer on a tank's side from angle a0 to a1 (radians), standing r from its middle; rows are heights. seg: how many plates make the tank round."""
    a = _corners(a0, a1, seg * max(1, round(2 * math.pi * r / seg / .5)))
    z = np.asarray(rows, float)[:, None] * np.ones(len(a))
    n = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    flat = np.stack([np.broadcast_to(a * r, z.shape), z], -1)
    look = {} if fade is None else dict(fade=np.asarray(fade(flat), float).ravel())
    m.grid(stuff, n * _side(a, r, seg)[:, None] + np.stack([0 * z, 0 * z, z], -1), np.broadcast_to(n, (*z.shape, 3)), uv(flat), tint=tint, **look)


def round_mark(m, name, r, z0, z1, a, wide, fade=1., cut=0., seg=40, soft=False):
    """A mark from the shared picture (BLOOMS and steel_more's names) on a tank's side, from z0 up to z1, its middle at angle a. cut leaves out so much of its foot, for one
    that stands on the ground; anywhere else soft lets its foot fade away instead of ending in a straight edge. 2 triangles for each plate of the tank it covers, soft 4."""
    (u0, v0, u1, v1), half = spot(name), wide / 2 / r
    v0 += (v1 - v0) * cut
    _round_sheet(m, "atlas_damage", r, (z0, z0 + .2 * (z1 - z0), z1) if soft else (z0, z1), a - half, a + half,
                 lambda q: np.stack([u0 + ((q[..., 0] / r - a) / half + 1) / 2 * (u1 - u0), v0 + (q[..., 1] - z0) / (z1 - z0) * (v1 - v0)], -1),
                 lambda q: fade * (1 - soft * np.isclose(q[..., 1], z0)), seg=seg)


def aged(m, r, h, z, age, seg=40):
    """What weather does to a tank of radius r from z up to h: streaks from its rim, rust about its foot, and splashes. 12 triangles for each of seg plates and 2 a splash."""
    slide, band_ = m.rnd(), STREAKS
    _round_sheet(m, "atlas_grime", r + .006, (h - min(3.2, h * .45), h), 0, 2 * math.pi,
                 lambda q: np.stack([slide + q[..., 0] / 13, band_[0] + .004 + (band_[1] - band_[0] - .008) * np.array([[0], [1]]) * np.ones(q.shape[1])], -1),
                 lambda q: np.full(q.shape[:2], age), seg=seg)
    for a in m.dice.uniform(0, 2 * math.pi, round(r * 3.2 * age)):
        round_mark(m, m.pick(BLOOMS), r + .005, z, z + m.rnd(.7, 1.7), a, m.rnd(.6, 1.6), m.rnd(.5, .95), .42, seg)
    lumps = m.dice.uniform(0, .47, 400)
    _round_sheet(m, "rustspots", r + .009, (z, z + .5, z + 1.5), 0, 2 * math.pi, askew(m),
                 lambda q: .5 / (1 - np.minimum(lumps[:q.shape[1]] * np.array([[1.], [.55], [0]]) * (.5 + age), .49)), seg=seg)


_round_mark, _aged = round_mark, aged          # what they were called before others asked for them


def written(m, text, r, z, high=1., turn=0., tint="navy", font="heavy", off=.007, seg=40):
    """Words painted round a tank of radius r, their middle at height z, facing the front until turned. seg: how many plates make the tank round. 60 triangles a letter."""
    painted(m, [(tint, letters.lay(text, font, high, fine=.03))], r, z, turn, off, seg)


def painted(m, layers, r, z, turn=0., off=.007, seg=40, stuff="steel"):
    """Flat drawings bent round a tank of radius r: a company's sign, a flag, a big number. layers as letters.flat takes them, [(paint, outlines), ...], later ones on top; in
    them 0, 0 is the spot at height z that faces the front until turned. Lay a big round shape fine enough, a point every .3 m, or it cuts into the tank."""
    points, mid = np.concatenate([q for _, drawn in layers for word in drawn for q in word]), math.radians(90 + turn)
    wide, high = np.abs(points).max(0) + (0, .01)

    def over(q):
        a = mid + q[:, 0] / r
        n = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        return n * (_side(a, r, seg) + off)[:, None] + np.stack([0 * a, 0 * a, z + q[:, 1]], -1), n
    letters.flat(m, stuff, layers, cuts=[np.array([(x, -high), (x, high)]) for x in (_corners(mid - wide / r, mid + wide / r, seg)[1:-1] - mid) * r], over=over)


def round_stair(m, r=5.4, h=9., first=0., hand=1, wide=.75, riser=.21, tint="charcoal", rail="yellow", plain=False):
    """Stairs that climb round a tank of radius r from the ground to h, on brackets, their outer side railed. first is the angle in degrees where they start, hand 1 goes round
    to the left. 93 triangles a step, plain 46. Gives back the angle where they arrive."""
    n = round(h / riser)
    step, a0, far = .25 / (r + wide * .55) * hand, math.radians(first), r + .08 + wide
    a, z = a0 + step * np.arange(n + 1), h * np.arange(n + 1) / n
    ring = lambda d, up, k=slice(None): np.stack([d * np.cos(a[k]), d * np.sin(a[k]), z[k] + up], -1)
    for d in (r + .08, far):
        for s in (1, -1):
            net = np.stack([ring(d, -.17), ring(d + .004 * s, .03)])                                                # both skins meet at the foot, which shuts it
            uv, way = np.stack([np.broadcast_to(a * d, (2, n + 1)), net[..., 2]], -1), s * hand
            m.grid("steel", net[:, ::way], uv=uv[:, ::way], tint=tint)
        m.grid("steel", np.stack([ring(d - .004 * hand, .03), ring(d + .004 * hand, .03)])[:, ::-1], tint=tint)
    for k in range(1, n + 1):
        with m.at(0, 0, z[k], turn=math.degrees(a[k] - step * .5) - 90):
            with m.at(0, r + .08 + wide / 2, 0, turn=90 * hand):
                with m.at(0, .14):
                    steel.tread(m, wide + .004, .27, tint, True, ends=True)
        if k % 5 == 0 and not plain:
            way = np.array([math.cos(a[k]), math.sin(a[k]), 0])
            beam(m, "steel", way * r + (0, 0, z[k] - .55), way * far + (0, 0, z[k] - .12), .05, .05, None, 0, 9., "none", tint=tint)
    steel.guard(m, ring(far + .03, 0, np.r_[0:n:3 if plain else 1, n]), 1.02, r=.02, tint=rail, toe=0, plain=True, gap=1.1, feet=False)
    return math.degrees(a[-1])


def tank(m, r=5.4, h=10.5, tint="white", band=None, name="4", stair=True, first=200., hand=1, age=.6, rail="yellow", pad=.3, seg=40, plain=False, ink="navy"):
    """An upright storage tank on a ring of concrete: welded courses, hoops, a railed roof with its vents, a manhole, and stairs winding up it from first degrees.
    10,300 triangles, 5,000 without the stairs, plain 470. h is the top of its side. Run pipes to it with pipe_run()."""
    seg = 24 if plain else seg
    _body(m, r, h, tint, pad, seg, plain)
    if band:
        _band(m, r, h * .45, h * .52, band, seg, age * (not plain))
    if name:
        written(m, name, r, h * .8, min(h * .17, r * .5), 0, ink, seg=seg)
    if plain:
        return
    aged(m, r, h - .1, pad, age, seg), _roof_gear(m, r, h, tint, rail), _manhole(m, r, 120, pad + .75, tint)
    if stair:
        end = round_stair(m, r, h, first, hand, rail=rail)
        with m.at(0, 0, h, turn=end - 90 + 7 * hand):
            steel.grating(m, -.55, r - .35, .55, r + .84, .02, plain=True, tint="silver")
            steel.guard(m, [(hand * .55, r + .84, .02), (-hand * .55, r + .84, .02)][:: -1], 1.05, tint=rail, plain=True, feet=False, toe=0)


def _body(m, r, h, tint, pad, seg, plain):
    """The bare tank on its ring of concrete: courses of plate, a roof that falls to the edge, and the hoops."""
    lathe(m, "concrete", [(r + .45, -.3), (r + .45, pad - .05), (r + .4, pad), (r - .1, pad)], seg=seg, tint=CONCRETE)
    lathe(m, "plates", [(r, z) for z in np.linspace(pad, h, 2 if plain else max(3, round(h / 2.2)))], seg=seg, tint=tint)
    lathe(m, "plates", [(r - .02, h - .03), (r + .07, h), (r * .5, h + r * .07), (0, h + r * .1)], seg=seg, limit=60, tint=tint)
    for z, out, tall in ((h - .04, .07, .08),) if plain else ((pad + .02, .09, .03), (h * .36, .035, .07), (h * .68, .035, .07), (h - .05, .07, .09)):
        lathe(m, "steel", [(r - .01, z - tall / 2), (r + out, z - tall / 2), (r + out, z + tall / 2), (r - .01, z + tall / 2)], seg=seg, limit=20, tint=tint)


def _band(m, r, z0, z1, tint, seg, age):
    """A painted band round a tank, streaked and chipped like the rest of it."""
    lathe(m, "seam", [(r, z0), (r + .006, z0), (r + .006, z1), (r, z1)], seg=seg, tint=tint)          # shut above and below, or one sees daylight under it
    if age:
        slide, lumps, (v0, v1) = m.rnd(), m.dice.uniform(0, .4, 400), STREAKS
        _round_sheet(m, "atlas_grime", r + .013, (z0 - .5, z1), 0, 2 * math.pi,
                     lambda q: np.stack([slide + q[..., 0] / 8, np.array([[v0 + .004], [v1 - .004]]) * np.ones(q.shape[1])], -1), lambda q: np.full(q.shape[:2], age), seg=seg)
        _round_sheet(m, "rustspots", r + .01, (z0, z1), 0, 2 * math.pi, askew(m), lambda q: .5 / (1 - lumps[:q.shape[1]] * np.array([[1.], [.3]]) * age), seg=seg)


def nozzle(m, r=5.4, z=.75, turn=90., size=.13, far=.4, tint="white", pipe="silver"):
    """Where a pipe leaves the side of a tank of radius r: a plate welded round the hole, a stub and its flange. Start pipe_run() at its end, r + far from the middle. 340 triangles."""
    with m.at(turn=turn - 90), m.at(0, r, z, tip=-90):
        lathe(m, "steel", [(size * 2.2, -.08), (size * 2.2, .012), (size, .014)], seg=18, limit=25, tint=tint)
        lathe(m, "steel", [(size * 1.16, 0), (size, size * .25), (size, far + .02), (0, far + .02)], seg=12, limit=60, tint=tint)        # shut, for one that has no pipe
        flange(m, (0, 0, far), (0, 0, 1), size, pipe)


def _roof_gear(m, r, h, tint, rail):
    """A railing round the roof's edge, a vent in the middle, hatches, a gauge."""
    a = np.linspace(0, 2 * math.pi, 29)[:-1]
    steel.guard(m, np.stack([(r - .06) * np.cos(a), (r - .06) * np.sin(a), 0 * a + h + .02], -1), 1.02, tint=rail, toe=0, plain=True, gap=1.9, feet=False, close=True)
    lathe(m, "steel", [(.2, 0), (.2, .35), (.42, .36), (.4, .5), (0, .6)], 0, 0, h + r * .095, 12, limit=40, tint=tint)
    for turn, far, size in ((40, .62, .34), (75, .8, .24), (250, .7, .3)):
        x, y, z = r * far * math.cos(math.radians(turn)), r * far * math.sin(math.radians(turn)), h + r * .1 * (1 - far)
        lathe(m, "steel", [(size, -.05), (size, .16), (size * 1.2, .16), (size * 1.2, .2), (0, .22)], x, y, z, 12, limit=30, tint=tint)


def _manhole(m, r, turn, z, tint):
    """A bolted plate low on a tank's side."""
    with m.at(turn=turn - 90), m.at(0, r, z, tip=-90):
        lathe(m, "steel", [(.33, -.1), (.33, .1), (.43, .1), (.43, .135), (.4, .14), (.4, .17), (0, .175)], seg=16, limit=25, tint=tint)
        nuts(m, [(.415 * math.cos(a), .415 * math.sin(a), .139) for a in np.linspace(0, 6.28, 13)[:-1]], r=.018)


def lying(m, r=1.05, long=4.4, tint="white", up=.7, legs="saddle", gear=True, sign=True, age=.6, seg=18, ladder=True, ink=None):
    """A tank lying along x on two saddles (or steel legs), with a manhole, a vent, a filler, a level glass, a ladder and a platform. Its underside is at up. 4,400 triangles,
    760 without the gear and the ladder. ink: the paint of the warning on its side, white if left out, which a white tank hides."""
    z = up + r
    with m.at(0, 0, z, lean=90):
        ends = [(r * c, -long / 2 - r * .28 * s) for c, s in ((0, 1), (.45, .9), (.8, .62), (.97, .25))]
        lathe(m, "plates", [*ends, (r, -long / 2), (r, 0), (r, long / 2), *[(a, -b) for a, b in ends[::-1]]], seg=seg, limit=50, tint=tint)
        for c in (-.5, 0, .5):
            lathe(m, "steel", [(r - .01, c * long - .02), (r + .012, c * long - .02), (r + .012, c * long + .02), (r - .01, c * long + .02)], seg=seg, limit=20, tint=tint)
        for s in (-1, 1) if age else ():
            slide, top = m.rnd(), lambda q: np.stack([slide + q[..., 1] / 5, np.interp(np.abs(q[..., 0] / r - math.pi), (.2, 1.9), (STREAKS[1] - .004, STREAKS[0] + .004))], -1)
            _round_sheet(m, "atlas_grime", r + .006, (-long / 2 + .03, -.03), math.pi + .2 - 2.1 * (s < 0), math.pi + 1.9 - 2.1 * (s < 0), top, lambda q: np.full(q.shape[:2], age), seg=seg)
            _round_sheet(m, "atlas_grime", r + .006, (.03, long / 2 - .03), math.pi + .2 - 2.1 * (s < 0), math.pi + 1.9 - 2.1 * (s < 0), top, lambda q: np.full(q.shape[:2], age), seg=seg)
    for s in (-1, 1):
        _saddle(m, s * long * .3, r, z, legs)
        with m.at(turn=90 - 90 * s):
            mark(m, "stencil", long * .25, z + .05, .8, y=-r - .004, tint=ink, fade=float(bool(sign)))
    if gear:
        _fittings(m, r, long, z, tint)
    if ladder:
        with m.at(-long * .22, r + .1, 0, turn=180):
            steel.caged(m, z + r * .8, out=.12, over=.9, cage=False, tie=9.)
            steel.guard(m, [(.3, -.1, z + r * .84), (1., -.1, z + r * .84), (1., .9, z + r * .84)], .95, tint="yellow", plain=True, feet=False)
            steel.grating(m, -.35, -.1, 1., .75, z + r * .84, plain=True)


def _saddle(m, x, r, z, legs):
    """What a lying tank rests in: a curved block of concrete, or a pair of steel legs with a plate."""
    if legs == "saddle":
        a = np.linspace(-.72, .72, 7)
        top = [(r * math.sin(t), z - r * math.cos(t) + .01) for t in a]
        with m.at(x - .12, 0, 0, turn=-90):
            plate(m, "concrete", [(-r * .78, -.1), (r * .78, -.1), *top[::-1]], .24, tint=CONCRETE)
        return
    for s in (-1, 1):
        bar(m, (x, s * r * .62, 0), (x, s * r * .62, z - r * .72), "i", .14, .12, up=(1, 0, 0), tint="slate"), foot(m, x, s * r * .62, 0, .22, .12, "slate")
    beam(m, "steel", (x, -r * .7, z - r * .74), (x, r * .7, z - r * .74), .14, .12, None, 0, tint="slate")


def _fittings(m, r, long, z, tint):
    """The manhole, filler, vent and level glass of a lying tank."""
    lathe(m, "steel", [(.28, -.1), (.28, .14), (.36, .14), (.36, .18), (.33, .2), (0, .22)], long * .12, 0, z + r, 14, limit=25, tint=tint)
    nuts(m, [(long * .12 + .335 * math.cos(a), .335 * math.sin(a), z + r + .18) for a in np.linspace(0, 6.28, 9)[:-1]], r=.016)
    pipe_run(m, [(-long * .36, 0, z + r - .05), (-long * .36, 0, z + r + .55), (-long * .36, .3, z + r + .55), (-long * .36, .3, z + r + .42)], .035, tint, stands=0, flanges=False)
    pipe_run(m, [(long * .4, 0, z + r - .05), (long * .4, 0, z + r + .2)], .05, "red", stands=0)
    x, low = long * .5 + r * .28, z - r * .6
    pipe_run(m, [(x - r * .08, 0, low), (x + .35, 0, low), (x + .35, 0, .3), (x + 1., 0, .3)], .045, "silver", stands=0, valves=(.55,))
    tube(m, "glass", [(long * .5 + r * .29, .3, z - r * .7), (long * .5 + r * .29, .3, z + r * .7)], .014, 6, tint="white", fade=.5)


def ball(m, r=3.2, up=1.6, legs=8, tint="white", band="red", rail="yellow", ladder=True, seg=22):
    """A round gas tank on pipe legs with crossed rods, its underside at up, a railed platform on top and a caged ladder to it. 7,700 triangles."""
    z, a = up + r, (np.arange(legs) + .5) * 2 * math.pi / legs
    t = np.linspace(-math.pi / 2, math.pi / 2, seg // 2 + 1)
    lathe(m, "plates", np.stack([r * np.cos(t), r * np.sin(t)], -1).round(6), 0, 0, z, seg, limit=60, tint=tint)
    wide, away = .08 * r, .08 * r * math.tan(math.pi / (seg // 2) / 2)                               # the band follows the flat plates of the ball, and dips into them at its edges
    lathe(m, "seam", [(r - away - .002, -wide), (r - away + .008, -wide), (r + .008, 0), (r - away + .008, wide), (r - away - .002, wide)], 0, 0, z, seg, limit=60, tint=band)
    feet = np.stack([r * .985 * np.cos(a), r * .985 * np.sin(a), 0 * a], -1)
    for p, q in zip(feet, np.roll(feet, -1, 0)):
        rod(m, "steel", p, p + (0, 0, z + .25), .15, 10, tint=tint), foot(m, *p, .46, tint="charcoal")
        for c, d in ((p, q), (q, p)):
            steel._tie(m, c + (0, 0, .5), d + (0, 0, z - .5), .035, False, dict(tint="charcoal", stuff="steel"))
    pipe_run(m, [(0, 0, up + .1), (0, 0, .5), (0, r + 1.8, .5)], .11, "silver", valves=(.8,), gap=1.6)
    lathe(m, "steel", [(.3, -.1), (.3, .25), (.38, .25), (.38, .32), (0, .34)], 0, 0, z + r, 12, limit=25, tint=tint)
    top, v = z + r + .05, np.linspace(0, 2 * math.pi, 9)[:-1] + math.pi / 8
    deck = np.stack([1.1 * np.cos(v), 1.1 * np.sin(v), 0 * v + top], -1)
    m.put("grating", deck, [(0, k, k + 1) for k in range(1, 7)], np.repeat([[0, 0, 1.]], 8, 0), deck[:, :2], tint="silver")
    steel.guard(m, np.roll(deck, -2, 0) if ladder else deck, 1.05, tint=rail, plain=True, close=not ladder, feet=False)
    if ladder:
        _way_up(m, r + .75, top, rail, tint)


def _way_up(m, y, top, rail, tint):
    """A ladder on two posts beside a round tank, and the bridge from it to the platform on top."""
    steel.walkway(m, (0, y, top), (0, 1.02, top), .76, tint=tint, rail=rail, plain=True, toe=0)
    for s in (-1, 1):
        bar(m, (s * .36, y + .05, 0), (s * .36, y + .05, top - .12), "i", .14, .12, tint=tint), foot(m, s * .36, y + .05, 0, .24)
    for z in np.arange(1.4, top, 2.2):
        beam(m, "steel", (-.36, y + .05, z), (.36, y + .05, z), .07, .07, None, 0, 9., "none", tint=tint)
    with m.at(0, y + .12, 0, turn=180):
        steel.caged(m, top, out=.16, tint=rail, over=1., plain=True, tie=2.2)


def water_tower(m, h=26., r=4.2, name="CAYO", legs=6, tint="white", ink="navy", roof=None, rail="silver", age=.6, spread=1.25, lamp=True, lights=True):
    """A water tower: a tank with a bowl for a bottom, on braced pipe legs, with a walk round its waist, a fat pipe down the middle and a ladder up one leg. h is the top of its
    roof, r the tank's radius, name goes round it. lights=False: its red lamp only glows and isn't counted among a model's lights. 9,400 triangles."""
    tall, deep = r * 1.1, r * .62
    waist = h - r * .5 - tall
    t = np.linspace(0, math.pi / 2, 7)
    lathe(m, "plates", np.stack([r * np.sin(t), -deep * np.cos(t)], -1), 0, 0, waist, 32, limit=50, tint=tint)
    lathe(m, "plates", [(r, 0), (r, tall * .5), (r, tall)], 0, 0, waist, 32, tint=tint)
    lathe(m, "plates", [(r - .02, tall - .03), (r + .12, tall), (r * .9, tall + r * .12), (r * .45, tall + r * .36), (.3, tall + r * .5)], 0, 0, waist, 32, limit=50, tint=roof or tint)
    lathe(m, "steel", [(.3, 0), (.3, .5), (.36, .52), (.1, .8), (0, .82)], 0, 0, waist + tall + r * .49, 12, limit=30, tint=tint)
    for p in steel.lattice(m, waist, r * 2 * spread, r * 2 + .1, legs, "pipe", "rod", .34, .1, tint, ratio=.95, bolted=1)[-1][1]:
        lathe(m, "steel", [(.17, -.1), (.17, .34), (0, .42)], *p, 8, limit=50, tint=tint)                             # the legs end beside the tank, capped
    lathe(m, "steel", [(.55, 0), (.55, 1.2), (.45, 1.3), (.45, waist - deep + .1)], seg=14, limit=40, tint=tint)
    _walk_round(m, r, deep, waist + .05, rail, tint)
    for s in (0, 180) if name else ():
        written(m, name, r, waist + tall * .56, tall * .42, s, ink, seg=32)
    with m.at(z=waist):
        aged(m, r, tall, 0, age, 32)
    a = math.pi / legs - math.pi / 2
    a = a + round(legs / 2) * 2 * math.pi / legs
    low, high = (np.array([d * math.cos(a), d * math.sin(a), z]) for d, z in ((r * spread + .3, 0), (r + .35, waist)))
    tip = math.degrees(math.atan2(np.hypot(*(low - high)[:2]), waist))
    with m.at(low[0], low[1], 0, turn=math.degrees(a) + 90, tip=-tip):
        steel.caged(m, waist / math.cos(math.radians(tip)) - .1, out=0, over=.9, tint=rail, plain=True, tie=99.)
    if lamp:
        lathe(m, "neon" if lights else "led", [(.07, 0), (.09, .1), (0, .2)], 0, 0, waist + tall + r * .5 + .8, 8, limit=80, tint="red")


def _walk_round(m, r, deep, z, rail, tint, wide=.9):
    """A railed walk of grating round a tank, on brackets from its bowl, which is so deep."""
    a = np.linspace(0, 2 * math.pi, 25)
    ring = lambda d, up: np.stack([d * np.cos(a), d * np.sin(a), 0 * a + z + up], -1)
    net = np.stack([ring(r, 0), ring(r + wide, 0)])
    m.grid("grating", net[:, ::-1], np.broadcast_to((0, 0, 1.), net.shape), np.stack([np.broadcast_to(a * r, (2, 25)), np.array([[0], [wide]]) * np.ones(25)], -1)[:, ::-1], tint="silver")
    lathe(m, "steel", [(r + wide, -.16), (r + wide + .02, -.16), (r + wide + .02, .1), (r + wide, .1), (r + wide, -.16)], 0, 0, z, 24, limit=20, tint=tint)
    for p, q in zip(ring(r * math.sqrt(1 - (.5 / deep) ** 2) - .05, -.55)[:-1:2], ring(r + wide, -.1)[:-1:2]):
        beam(m, "steel", p, q, .07, .07, None, 0, 9., "none", tint=tint)
    steel.guard(m, ring(r + wide, 0)[:-1], 1.1, tint=rail, plain=True, close=True, feet=False, toe=0, gap=2.)


# pipes --------------------------------------------------------------------------------------------------------

def flange(m, at, way, r=.08, tint="silver", stuff="steel", plain=False):
    """Two discs bolted together round a pipe. 210 triangles, plain 50."""
    at, way = np.asarray(at, float), unit(way)
    side = unit(np.cross(way, (.1, .2, 1) if abs(way[2]) < .9 else (1, 0, 0)))
    t, far = max(.012, r * .2), r * 1.75
    with m.facing(at, side, np.cross(way, side)):
        lathe(m, stuff, [(r, -t), (far, -t), (far, t), (r, t)], seg=8 if plain else 14, limit=20, tint=tint)
        for a in () if plain else np.arange(8) * math.pi / 4:
            x, y = r * 1.45 * math.cos(a), r * 1.45 * math.sin(a)
            rod(m, stuff, (x, y, -t - r * .17), (x, y, t + r * .17), r * .12, 5, tint="charcoal")


def valve(m, at, way, r=.08, up=(0, 0, 1), tint="silver", wheel="red", plain=False):
    """A gate valve in a pipe: its body between two flanges, the yoke, the stem and the hand wheel, which stands towards up. 800 triangles, plain 340."""
    at, way, up = np.asarray(at, float), unit(way), np.asarray(up, float)
    with m.facing(at, way, np.cross(up, way)):                     # x along the pipe, z up
        for s in (-1, 1):
            flange(m, (s * r * 1.9, 0, 0), (1, 0, 0), r, tint, plain=plain)
        with m.at(lean=90):
            lathe(m, "steel", [(r, -r * 1.9), (r * 1.35, -r * .8), (r * 1.45, 0), (r * 1.35, r * .8), (r, r * 1.9)], seg=8 if plain else 12, limit=70, tint=tint)
        bonnet = np.array([(1, 0), (1, 1.9), (1.35, 1.9), (1.35, 2.25), (.5, 2.3), (.42, 3.6), (.16, 3.65), (.16, 4.9), (0, 4.9)])
        lathe(m, "steel", bonnet * r, seg=6 if plain else 10, limit=30, tint=tint)
        a = np.linspace(0, 2 * math.pi, 9 if plain else 15)
        tube(m, "steel", np.stack([r * 1.9 * np.cos(a), r * 1.9 * np.sin(a), 0 * a + r * 4.55], -1), r * .16, 4, end="none", tint=wheel)
        for t in (0, 60, 120):
            c, s = r * 1.9 * math.cos(math.radians(t)), r * 1.9 * math.sin(math.radians(t))
            rod(m, "steel", (-c, -s, r * 4.55), (c, s, r * 4.55), r * .11, 4, end="none", tint=wheel)


def pipe_stand(m, x, y, z, r=.08, tint="slate", plain=False):
    """What holds a pipe whose middle is at z off the ground: a plate, a post, and a plate on it. 58 triangles, plain 12."""
    bar(m, (x, y, 0), (x, y, z - r - .004), "flat" if plain else "box", .07, tint=tint, up=(0, 1, 0))
    if plain:
        return
    box(m, "steel", (x - .1, y - .1, 0), (x + .1, y + .1, .012), 0, hide="b", tint=tint), nuts(m, [(x - .07, y - .07, .012), (x + .07, y + .07, .012)], r=.012)
    box(m, "steel", (x - r * 1.3, y - r * 1.3, z - r - .016), (x + r * 1.3, y + r * 1.3, z - r - .002), 0, tint=tint)


def pipe_run(m, points=((0, 0, .4), (3, 0, .4), (3, 0, 1.6), (5, 0, 1.6)), r=.08, tint="silver", stands=2.4, flanges=True, valves=(), gap=4., wheel="red", stuff="steel", plain=False):
    """A pipe through points with round bends, flanges either side of each, more every gap metres, and stands under its level parts.
    valves: where they sit, as shares of its length, 0 to 1.
    440 triangles a bend, 90 a metre; plain 100 and 17."""
    p = np.asarray(points, float)
    q, run = distinct(bend(p, r * 3.4, 2 if plain else 4)), np.append(0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)))
    tube(m, stuff, q, r, 7 if plain else 12, tint=tint)
    for k, (a, b) in enumerate(zip(p, p[1:])):
        if flanges and math.dist(a, b) > r * 9:
            _joints(m, a, b, r * (3.4 if k else 0), r * (3.4 if k < len(p) - 2 else 0), r, gap, dict(tint=tint, stuff=stuff, plain=plain), q)
        _stands(m, a, b, r, stands, plain)
    for at in np.clip(valves, .01, .99) * run[-1]:
        _valve_at(m, p, run, at, r, tint, wheel, plain)


def _first_side(line, way, mid):
    """Which way the first corner of a tube through the points of line looks in its straight length about mid, so that what lies on it can follow its flat sides."""
    ways = unit(np.gradient(line, axis=0))
    side = frame((0, 0, 0), ways[0])[1]
    for v in ways[1:1 + int(np.argmin(np.linalg.norm(line - mid, axis=1)))]:
        side = unit(side - v * (side @ v))
    return unit(side - way * (side @ way))


def _joints(m, a, b, from_, to, r, gap, look, line):
    """The flanges of a straight length from a to b of a pipe along line, and the rust about them. from_ and to: how much of its ends is already bending."""
    way, long = unit(b - a), math.dist(a, b)
    side = _first_side(line, way, (a + b) / 2)
    spots = list(spaced((a + way * (from_ + r * .8), b - way * (to + r * .8)), gap))
    half = math.dist(spots[0], spots[-1]) / max(1, len(spots) - 1) / 2 - .001                                      # no rust creeps on into that of the next flange
    for k, q in enumerate(spots):
        flange(m, q, way, r, **look)
        at = (q - a) @ way
        if not look["plain"]:
            _rusting(m, q, way, side, r, min(half if k else at - from_, m.rnd(3, 9) * r), min(half if k < len(spots) - 1 else long - to - at, m.rnd(3, 9) * r))


def _rusting(m, at, way, side, r, back, ahead):
    """Rust creeping out from under a flange, along the pipe, so far back and so far ahead. 48 triangles."""
    a, z = np.linspace(0, 2 * math.pi, 13), np.array([[-back], [0], [ahead]])
    lumps = np.append(q := m.dice.uniform(0, .46, 12), q[0]) * np.array([[0], [1], [0]])
    with m.facing(at, side, np.cross(way, side)):
        n = np.stack([np.cos(a) + 0 * z, np.sin(a) + 0 * z, 0 * z + 0 * a], -1)
        m.grid("rustspots", n * (r + .004) + np.array([0, 0, 1.]) * z[..., None], n, np.stack([a * r + 0 * z, z + 0 * a], -1) + m.dice.uniform(0, 5, 2), fade=(.5 / (1 - lumps)).ravel())


def _stands(m, a, b, r, gap, plain):
    """Stands under a pipe from a to b, if it is level and near the ground."""
    if gap and a[2] < 3 and abs(a[2] - b[2]) < .1:
        for q in spaced((a, b), gap, True):
            pipe_stand(m, *q, r, plain=plain)


def _valve_at(m, p, run, at, r, tint, wheel, plain):
    """A valve so many metres along a pipe."""
    k = min(int(np.searchsorted(run, at, "right")) - 1, len(run) - 2)
    way = unit(p[k + 1] - p[k])
    valve(m, p[k] + way * (at - run[k]), way, r, (0, 0, 1) if abs(way[2]) < .9 else (0, 1, 0), tint, wheel, plain)
    if at + 1.9 * r > run[-1] and at < run[-1] + r:                                          # the last thing on its pipe: a plate shuts it
        end = p[k] + way * (at - run[k] + 1.9 * r)
        rod(m, "steel", end, end + way * .05 * r, r * 1.03, 7 if plain else 12, tint=tint)
