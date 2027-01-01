"""Clutter that stands on roofs and hangs on walls.
What stands on a roof is drawn upright at 0, 0, 0, where the roof falls away to +y at slope degrees; on is its covering, which decides how the
foot is kept dry (rooftop_foot.py). What hangs on a wall is drawn like a window: x along, z up, outside is -y. spread() strews a sensible handful over a
slope, stand() puts one thing where you want it. Chimneys are in chimneys.py."""
import math

import numpy as np

from shop.colour import shade as darker
from shop.mesh import unit
from shop.outline import circle, clip, oblong
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import roofs
from .chimneys import chimney
from .fittings import bend, conduit
from .names import Names
from .rooftop_foot import HIGH, LIES, boot, disc as _disc, seal as _seal, sides as _sides, stick, streak
from .rooftop_mends import mess, patch, puddle          # noqa: F401  puddle is looked for here
from .sheets import LEAD
from .tops import VANES, vane          # noqa: F401  they stood here once, and people look for them here
from .walls import aside
from .wear import stain


# pipes and stacks ---------------------------------------------------------------------------------------------

def vent(m, h=.4, r=.045, slope=0., on="seam", tint=None, fall=9.):
    """A plumbing vent: a pipe through the roof with a boot round its foot and a drip mark below it. 160 triangles."""
    _seal(m, r * 6, r * 6.5, slope, on)
    stuff = "plastic" if tint else m.pick(("plastic", "duct", "iron"))
    with m.at(lean=m.rnd(-2.5, 2.5)):
        boot(m, r, slope, on)
        lathe(m, stuff, [(r, -.06), (r, h), (r * .8, h), (r * .8, h - .03)], seg=9, tint=tint or dict(plastic="chalk", duct=None, iron="charcoal")[stuff])
        _disc(m, r * .8, h - .03, 9)
    streak(m, slope, on, m.pick(("drip", "rustrun", "drip")), r * 5, m.rnd(.5, 1.2), .6, fall)


STACKS = Names("stacks", dict(      # what sits on a stack of radius 1 whose top is at 0: (radius, height)
    cowl=((0, 1.), (1.72, .68), (1.76, .78), (.3, 1.72), (0, 1.8)), drum=((1, -1.1), (1.75, -.8), (1.75, 1.3), (1.35, 1.6), (1.35, 2.6), (1.5, 2.7), (1.5, 2.95), (0, 3.3)),
    mushroom=((1, -.75), (2.3, -.6), (2.5, -.5), (2.48, -.2), (2.3, .25), (1.85, .7), (1.2, 1.), (.95, 1.06), (.9, 1.4), (.7, 1.5), (0, 1.52))))


def stack(m, kind="cowl", h=1.1, r=.15, slope=0., on="seam", tint=None, greasy=.7, fall=9.):
    """A kitchen's exhaust on a metal curb. kind: cowl (a hat on straps), drum (fat drums), mushroom (a spun fan), elbow (bent over). 470 to 600 triangles."""
    look, stuff, low, top, c = dict(seg=14, tint=tint), "seam" if tint else "duct", -r * 1.7 * math.tan(math.radians(slope)), HIGH.get(on, .02) + .16, r * 1.7
    _seal(m, r * 4.6, r * 4.6, slope, on)
    box(m, stuff, (-c, -c, low), (c, c, top), hide="b", tint=tint), box(m, stuff, (-c - .02, -c - .02, top - .05), (c + .02, c + .02, top + .015), tint=tint)
    lathe(m, stuff, [(r, top), (r, h)], **look)
    for z in np.arange(top + .12, h - .1, .5):
        lathe(m, stuff, [(r, z - .02), (r + .009, z - .012), (r + .009, z + .012), (r, z + .02)], **look)
    if kind == "elbow":
        path = np.array([(0, r * 1.3 * (1 - math.cos(a)), h - .01 + r * 1.3 * math.sin(a)) for a in np.linspace(0, 2.3, 7)])
        tube(m, stuff, path, r * 1.04, 14, tint=tint), _mouth(m, path[-1], unit(path[-1] - path[-2]), r * .97)
    else:
        lathe(m, stuff, np.array(STACKS[kind]) * r + (0, h), limit=40, **look)
    for x, y in circle(r * 1.02, 4, first=20) if kind == "cowl" else ():
        beam(m, stuff, (x, y, h - .1), (x * 1.1, y * 1.1, h + r * .8), .03, .004, up=(x, y, 0), bevel=0, tint=tint)
    _disc(m, r, h - .001, 14), streak(m, slope, on, "oil" if greasy > .5 else "soot", r * 5, m.rnd(1., 1.8), greasy, fall)


def _mouth(m, at, way, r):
    """The dark inside of a pipe that opens the given way, on its closed end: what stands out round it is as thick as the metal looks."""
    m.slide(1)                  # one throw of the dice, as the pipe had that stood here: what a model draws next stays as it was
    side, a = np.array([1., 0, 0]), np.arange(12) * math.pi / 6
    ring = at + way * .003 + r * (np.cos(a)[:, None] * side + np.sin(a)[:, None] * np.cross(way, side))
    m.put("dark", ring, [(0, k, k + 1) for k in range(1, 11)], np.tile(way, (12, 1)), None, tint=(.1, .1, .1))


def turbine(m, r=.17, slope=0., on="seam", tint=None, plain=False):
    """A whirlybird: a globe of bent vanes that the wind turns. 600 triangles, plain 390. Without a slope it is closed below, for one that rides on a ridge."""
    stuff, z = "seam" if tint else "duct", HIGH.get(on, .02) + .2
    _seal(m, r * 3.2, r * 3.4, slope, on, closed=not slope)
    if not slope:
        _disc(m, r * 1.15, -.1, 12, down=True)
    lathe(m, stuff, [(r * 1.15, -.1), (r * .92, z - .06), (r * .92, z), (r * 1.06, z + .01), (r * 1.06, z + .03), (r * .42, z + r * .3)], seg=12, tint=tint)
    a, count, first = np.linspace(-.95, 1.05, 4 if plain else 6), 10 if plain else 15, m.rnd(0, 6)
    dark = [(r * .78 * math.cos(t), z + r * 1.02 + r * .9 * math.sin(t)) for t in a[:-1]] + [(r * .5, z + r * 1.91)]          # right up to the cap, or one sees that from below
    lathe(m, "dark", dark, seg=9, limit=80, tint=(.16, .16, .16))
    for k in range(count):
        way, far = first + k * 2 * math.pi / count + np.stack([a * .24, a * .24 + .42], -1), np.cos(a)[:, None] * r * (1.16, .96)
        vane = np.stack([far * np.cos(way), far * np.sin(way), np.repeat((z + r * 1.05 + r * np.sin(a))[:, None], 2, 1)], -1)
        m.grid(stuff, vane, None, tint=tint)
        m.grid(stuff, vane.transpose(1, 0, 2) * (.997, .997, 1), None, tint=darker(tint or "silver", .6))      # one sees in between them. Turned this way both bend alike
    lathe(m, stuff, [(r * .62, -.012), (r * .66, 0), (r * .3, .03), (0, .04)], 0, 0, z + r * 1.92, 10, tint=tint)


# air conditioning ---------------------------------------------------------------------------------------------

def _fan(m, r, tint, deep=.05):
    """A fan in its ring behind a wire guard. It stands on 0 and blows up. 120 triangles."""
    lathe(m, "seam", [(r * 1.1, 0), (r * 1.07, deep), (r * .99, deep), (r * .97, .003)], seg=18, tint=tint), _disc(m, r * .98, .004, 14)
    for turn in m.rnd(0, 120) + np.arange(0, 360, 120):
        with m.at(0, 0, deep * .55, turn=turn, lean=12):
            m.quads("plastic", [[(.02, -.03, 0), (r * .88, -r * .3, 0), (r * .9, r * .22, 0), (.02, .04, 0)]], tint="slate")
    stick(m, "guard", [(-r, -r, deep - .004), (r, -r, deep - .004), (r, r, deep - .004), (-r, r, deep - .004)])


def condenser(m, w=.82, d=.82, h=.78, slope=0., on="tar", tint="chalk", fall=9.):
    """A box air conditioner that blows upwards, on two sleepers, its pipes going down through the roof. 450 triangles."""
    k, low = math.tan(math.radians(slope)), HIGH.get(on, .02)
    z = low + d * .42 * k + .09
    for y in (-d * .36, d * .36):
        box(m, "bare", (-w / 2 - .08, y - .05, low - y * k - .05 * k), (w / 2 + .08, y + .05, z), bevel=.008)
    box(m, "seam", (-w / 2, -d / 2, z), (w / 2, d / 2, z + h), bevel=.014, tint=tint)
    for long in _sides(m, w, d, z):
        stick(m, "fins", [(.05, -.004, .07), (long - .05, -.004, .07), (long - .05, -.004, h - .1), (.05, -.004, h - .1)])
    with m.at(0, 0, z + h):
        _fan(m, min(w, d) * .4, tint)
    for r, y, stuff, tone in ((.022, 0, "rubber", (.5, .5, .5)), (.01, .05, "brass", "terracotta")):
        tube(m, stuff, bend([(w / 2 - .02, y, z + .2), (w / 2 + .2, y, z + .2), (w / 2 + .2, y, -.1)], .07), r, 6, tint=tone)
    with m.at(w / 2 + .2, .02, 0):
        _seal(m, .2, .2, slope, on)
    streak(m, slope, on, "rustwide", w * .9, 1.2, .5, fall)


def split(m, x=0., z=0., w=.82, h=.56, d=.3, tint="white", wall=True, drop=1.2):
    """A split air conditioner's outdoor half with its foot at x, z: on brackets on a wall, or standing on feet. drop is how far the box
    round its pipes runs down the wall, before they go through it; never into the ground. 490 triangles."""
    back, side, drop = -.07, w * .33, _hung(m, x, z, drop)
    with m.at(x, 0, z):
        box(m, "seam", (-w / 2, back - d, 0), (w / 2, back, h), bevel=.014, tint=tint)
        with m.facing((-w * .14, back - d, h * .5), (1, 0, 0), (0, 0, 1)):
            _fan(m, h * .4, tint, .02)
        for k in range(5):
            box(m, "seam", (w * .29, back - d - .005, h * (.2 + .13 * k)), (w * .46, back - d + .003, h * (.2 + .13 * k) + .014), bevel=0, hide="f", tint="slate")
        for s in (-side, side):
            if wall:
                for a, b, t in (((s, 0, -.02), (s, back - d, -.02), .035), ((s, -.01, -.3), (s, back - d * .8, -.03), .025), ((s, -.01, -.34), (s, -.01, .05), .033)):
                    beam(m, "iron", a, b, t, t * .8, bevel=0, tint="white")
            else:
                box(m, "rubber", (s - .04, back - d - .03, -.06), (s + .04, back + .03, 0))
        tube(m, "rubber", bend([(w / 2 - .01, back - d * .5, h * .25), (w / 2 + .11, back - d * .5, h * .25), (w / 2 + .11, -.035, h * .25), (w / 2 + .11, -.035, 0)], .05), .024, 6, tint="chalk")
        box(m, "plastic", (w / 2 + .07, -.068, -drop if wall else -.06), (w / 2 + .15, 0, h * .12), hide="f", tint="chalk")
        if wall and drop > .15:
            _into(m, w / 2 + .11, -drop)
        if wall:
            stain(m, "rustrun", -w * .2, -.02, .34, m.rnd(.7, 1.3), .5), stain(m, "drip", w * .25, -.02, .3, m.rnd(.7, 1.4), .6, -.002)


def _hung(m, x, z, drop):
    """How far its pipes may run down without going into the ground. At 0 a unit is drawn for itself, to be hung up later."""
    foot = (m.turned @ (x, 0, z) + m.moved)[2]
    return drop if foot < .1 or drop < foot - .21 else max(foot - .3, .06)


def _into(m, x, z):
    """Where the pipes from a unit go through the wall: a box over the hole, and the thin hose out of it that drips."""
    with aside(m):
        box(m, "plastic", (x - .062, -.083, z - .1), (x + .062, 0, z + .02), bevel=0, tint="chalk")
        tube(m, "plastic", [(x + .02, -.05, z - .09), (x + .02, -.055, z - .2), (x + .03, -.1, z - .27)], .009, 4, tint="chalk")
        stain(m, "drip", x + .03, z - .1, .16, .7, .5)


def packaged(m, w=2., d=1.2, h=1., tint="chalk", on="tar"):
    """A shop's big roof unit on its curb, with coils, a fan and a hooded intake. For flat roofs. Its rust runs over the roof behind it (-y); on=None leaves
    that away, at a roof's edge or on a bracket. 580 triangles."""
    box(m, "seam", (-w / 2 + .06, -d / 2 + .06, 0), (w / 2 - .06, d / 2 - .06, .2), tint=LEAD)
    box(m, "seam", (-w / 2, -d / 2, .2), (w / 2, d / 2, .2 + h), bevel=.014, tint=tint)
    for long in _sides(m, w, d, .2):
        for a, b in ((.06, .48), (.52, .7), (.72, .94)) if long == w else ((.1, .9),):
            box(m, "seam", (long * a, -.012, .08), (long * b, .01, h - .08), bevel=.004, hide="f", tint=tint)
        if long == w:
            stick(m, "fins", [(w * .08, -.016, .11), (w * .46, -.016, .11), (w * .46, -.016, h - .11), (w * .08, -.016, h - .11)])
    with m.at(w * .24, 0, .2 + h):
        _fan(m, d * .36, tint, .07)
    sweep(m, "seam", [(0, 0), (.34, 0), (.34, .05), (0, h * .5)], [(-w / 2, d * .36, .2 + h * .36), (-w / 2, -d * .36, .2 + h * .36)], tint=tint)
    if on:
        stain(m, "rustwide", m.rnd(-.2, .2), d * .55, w * .7, d * .5, .5, LIES.get(on, .01), flat=True)


# water and sun ------------------------------------------------------------------------------------------------

TANKS = Names("tanks", dict(       # stuff, tint, side and top as (radius, height) of a tank 1 by 1, hoops, how many staves
    poly=("plastic", "black", ((.97, 0), (1, .03), (1, .2), (.965, .23), (1, .26), (1, .46), (.965, .49), (1, .52), (1, .72), (.965, .75), (1, .78), (.98, .84), (.5, .97), (.3, .98), (.3, 1.02), (0, 1.03)), (), 0),
    steel=("rust", None, ((1, 0), (1, .96), (1.03, .97), (1.03, .995), (.98, 1), (0, 1.06)), ((1, .33), (1, .66)), 0),
    wood=("dark", "#c9b296", ((.9, .97), (1.09, .975), (1.1, .99), (0, 1.35)), ((1.017, .08), (1.011, .22), (1.005, .38), (.998, .56), (.99, .76)), 20)))


def tank(m, kind="poly", r=.6, h=1.2, stand=.8, tint=None, on="tar"):
    """A water tank on a frame. kind: poly (ribbed plastic), steel (gone to rust), wood (staves, hoops and a pointed hat). 840 to 1,190 triangles."""
    stuff, tone, shape, hoops, staves = TANKS[kind]
    c, ring, tone = circle(r * 1.05, 4, first=45), circle(r, 20), tint or tone
    for k, (p, q) in enumerate(zip(c, np.roll(c, -1, 0))):
        beam(m, "iron", (*p * 1.06, 0), (*p, stand - .09), .06, .06, tint="slate"), box(m, "cement", (*(p * 1.06 - .11), 0), (*(p * 1.06 + .11), HIGH.get(on, .01) + .05), bevel=0)
        beam(m, "iron", (*p, stand - .07), (*q, stand - .07), .05, .09, bevel=0, tint="slate")
        if stand > .5 and k % 2:
            beam(m, "iron", (*p * 1.05, .12), (*q, stand - .16), .03, .008, bevel=0, tint="slate")
    for x in np.linspace(-r * .9, r * .9, 7):
        box(m, "dock", (x - r * .14, -r * 1.05, stand - .025), (x + r * .14, r * 1.05, stand + .015), bevel=0)
    with m.at(0, 0, stand + .018):
        lathe(m, stuff, np.array(shape) * (r, h), seg=18, limit=50, tint=tone)
        _disc(m, r * .98, .004, 12, stuff, tone, down=True)
        for a, b in zip(ring[:staves], np.roll(ring, -1, 0)):
            m.quads("bare", [[(*a * 1.02, 0), (*b * 1.02, 0), (*b * .98, h), (*a * .98, h)]], [[(0, 0), (0, .19), (h, .19), (h, 0)]] + m.dice.uniform(0, 5, 2), tint=tone, vary=.1)
        for out, z in np.array(hoops).reshape(-1, 2) * (r, h):
            lathe(m, "iron", [(out, z - .018), (out + .009, z - .016), (out + .009, z + .016), (out, z + .018)], seg=max(18, staves), limit=30, tint="rust")
    for a, z in ((20, stand + .1), (-25, stand + h * .8)):
        x, y = math.cos(math.radians(a)), math.sin(math.radians(a))
        tube(m, "plastic", bend([(x * r * .97, y * r * .97, z), (x * (r + .16), y * (r + .16), z), (x * (r + .16), y * (r + .16), -.02)], .06), .02, 6, tint="chalk")


def heater(m, slope=0., on="seam", tint="white", w=1.25, long=1.9):
    """A solar water heater: a dark glazed panel, its tank along the top. It leans at 25 degrees or lies along a steeper roof. 400 triangles."""
    tilt, h = max(25, slope), long / 2
    rise = math.sin(math.radians(tilt - slope)) * h
    with m.at(tip=-slope), m.at(0, 0, HIGH.get(on, .02) + .05 + rise, tip=slope - tilt):
        box(m, "seam", (-w / 2, -h, 0), (w / 2, h, .08), hide="t", tint="silver")
        rims = [[(x * (w / 2 - a), y * (h - a), z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, z in ((.02, .06), (.02, .084), (.004, .084), (0, .07))]
        m.quads("seam", [(p[k - 1], q[k - 1], q[k], p[k]) for p, q in zip(rims, rims[1:]) for k in range(4)], tint="silver")      # its frame holds the glass, and is seen through it
        m.quads("gloss", [[(-w / 2, -h, .062), (w / 2, -h, .062), (w / 2, h, .062), (-w / 2, h, .062)]], tint="#14171b")
        for x in np.linspace(-w / 2 + .1, w / 2 - .1, 8):
            m.quads("brass", [[(x - .008, -h, .067), (x + .008, -h, .067), (x + .008, h, .067), (x - .008, h, .067)]], tint="brick")
        m.quads("glass", [[(-w / 2, -h, .08), (w / 2, -h, .08), (w / 2, h, .08), (-w / 2, h, .08)]], tint=(.2, .27, .33), fade=.24)
        for s in (-1, 1):
            tube(m, "rubber", bend([(s * w * .44, .05 - h, .1), (s * w * .44, -h - .07, .12), (s * w * .44, -h - .15, .2)], .05), .018, 6, tint="charcoal")
            for y in (-h * .84, h * .84) if tilt > slope else ():
                with m.at(s * w * .45, y, 0, tip=tilt - slope):
                    beam(m, "iron", (0, 0, 0), (0, 0, -rise * (1 - y / h) - .05), .04, .04, bevel=0, tint="silver")
        with m.at(-w / 2 - .12, -h - .19, .27, lean=90):
            lathe(m, "seam", [(0, -.03), (.16, 0), (.23, .04), (.23, w + .2), (.16, w + .24), (0, w + .27)], seg=16, limit=60, tint=tint)


def solar(m, cols=3, rows=2, slope=0., on="seam", tilt=None):
    """Solar panels 1.65 by 1 m, cols across and rows up the roof about 0, 0: on rails along a slope, or leaning where it is flat. 82 triangles a panel."""
    lean, gap = (tilt or 14, 1.55) if slope < 5 else (tilt or slope, 1.02)
    for j in range(rows):
        y = (j - (rows - 1) / 2) * gap
        with m.at(tip=-slope), m.at(0, y, HIGH.get(on, .02) + .05 + .5 * math.sin(math.radians(lean - slope)), tip=slope - lean):
            for s in (-.3, .3):
                beam(m, "duct", (-cols * .84, s, -.02), (cols * .84, s, -.02), .04, .04, bevel=0)
                for x in np.linspace(-cols * .8, cols * .8, cols + 1):
                    beam(m, "duct", (x, s, -.04), (x, s, -.09 - (.5 - s) * math.sin(math.radians(lean - slope)) * 1.02), .04, .03, bevel=0)
            for k in range(cols):
                x = (k - (cols - 1) / 2) * 1.67
                box(m, "seam", (x - .825, -.5, 0), (x + .825, .5, .029), bevel=0, tint="silver")
                stick(m, "solar", [(x + .825, .5, .035), (x - .825, .5, .035), (x - .825, -.5, .035), (x + .825, -.5, .035)], tint=(m.rnd(.85, 1.05),) * 3)


# signals, smoke and weather -----------------------------------------------------------------------------------

def dish(m, r=.36, aim=25., up=38., wall=False, tint="slate", slope=0., on="shingle"):
    """A satellite dish on a bent mast: on a roof, or with wall=True on a wall. aim turns it, up lifts it. 440 triangles."""
    foot, top = ((0, -.01, 0), (0, -.3, .34)) if wall else ((0, 0, HIGH.get(on, .02)), (0, .1, .55))
    with m.at(tip=90 if wall else -slope):
        box(m, "iron", (-.09, -.09, 0), (.09, .09, .012 if wall else HIGH.get(on, .02) + .012), bevel=.003, hide="b", tint=tint)
    tube(m, "iron", bend([foot, (0, top[1], foot[2] + .1) if wall else (0, 0, .3), top], .12), .021, 7, tint=tint)
    with m.at(*top, turn=aim + 180 * wall, tip=up - 90):
        box(m, "iron", (-.04, -.06, -.02), (.04, .06, .08), tint=tint)
        with m.at(0, 0, .09):
            line = [(k * r, .2 * k * k * r) for k in (0, .35, .7, 1)]
            lathe(m, "steel", np.concatenate([np.subtract(line, (0, .012)), line[::-1]]), seg=18, limit=60, tint=tint)
            beam(m, "iron", (0, r * .9, .02), (0, r * .62, r * 1.05), .025, .02, bevel=0, tint=tint)
            box(m, "plastic", (-.035, r * .42, r * 1.0), (.035, r * .7, r * 1.16), bevel=.01, tint="chalk")
    if wall:
        stain(m, "rustrun", 0, -.07, .2, m.rnd(.5, 1.1), .6)


def aerial(m, h=2.2, slope=0., on="shingle", guys=True):
    """An old television aerial on its mast, a little bent, held by three wires. 290 triangles."""
    _seal(m, .2, .2, slope, on, closed=True)
    look, k = dict(tint="silver", vary=.05), math.tan(math.radians(slope))
    with m.at(lean=m.rnd(-2, 2), tip=m.rnd(-1, 2), turn=m.rnd(0, 360)):
        rod(m, "duct", (0, 0, -.05), (0, 0, h), .02, 7)
        for z, long, wide, count, turn in ((h - .1, 1.25, .78, 9, 0), (h - .62, .8, 1.2, 5, 72)):
            with m.at(0, 0, z, turn=turn):
                beam(m, "duct", (0, -long * .5, 0), (0, long * .5, 0), .022, .022, bevel=0, **look)
                for t in np.linspace(-.48, .48, count):
                    half = wide * (.5 - .32 * (t + .5)) + m.rnd(-.02, .02)
                    beam(m, "duct", (-half, long * t, .012), (half, long * t, .012 + m.rnd(-.03, .01)), .011, .011, bevel=0, **look)
    for x, y in circle(h * .36, 3, first=90) if guys else ():
        rod(m, "iron", (0, 0, h * .62), (x, y, -y * k + .02), .003, 3, end="none", tint="silver")


def lightning(m, h=.9, slope=0., on="shingle"):
    """A lightning rod with a glass ball, and its cable going off down the roof. 130 triangles."""
    with m.at(0, 0, HIGH.get(on, .02)):
        lathe(m, "brass", [(.05, -.05), (.05, .01), (.014, .05), (.01, .06), (.007, h - .1), (0, h)], seg=7, limit=50, tint="#8f6a4a")
        lathe(m, "chrome", [(.012, h * .5 - .045), (.045, h * .5), (.012, h * .5 + .045)], seg=9, limit=100, tint="aqua")
        k = math.tan(math.radians(slope))
        tube(m, "brass", [(0, .03, .03), (.02, .12, .01 - .12 * k), (.05, .5, .01 - .5 * k), (.04, 1.1, .01 - 1.1 * k)], .006, 4, tint="#5f6f5c")


# on walls and roofs alike -------------------------------------------------------------------------------------

LADDERS = Names("ladders", dict(     # stuff, tint, rail, rung, how far its rails are off the wall, how far out its foot is for each metre up, how it leans
    steel=("steel", "yellow", (.03, .05), .012, -.16, 0, 0), wood=("bare", None, (.035, .08), .017, 0, -.27, -14.5)))


def ladder(m, h=3.2, w=.42, kind="steel", over=.9, tint=None):
    """A ladder up a wall from its foot. kind: steel (bolted on, its rails going over the parapet), wood (leaning). 3 m: 470 triangles, 250 in wood."""
    stuff, tone, rail, rung, y, foot, tip = LADDERS[kind]
    look = dict(tint=tint or tone)
    with m.at(0, foot * h, 0, tip=tip):
        for s in (-w / 2, w / 2):
            path = [(s, y, .25), (s, y, h + over), (s, .45, h + over), (s, .45, h + .02)] if y and over else [(s, y, 0), (s, y, h * 1.05)]
            for a, b in zip(path, path[1:]):
                beam(m, stuff, a, b, *rail, up=(0, 0, 1) if a[2] == b[2] else (0, -1, 0), **look)
            for z in np.arange(.5, h * (y < 0), 1.3):          # brackets, where it stands off the wall
                beam(m, stuff, (s, y, z), (s, 0, z), .04, .008, bevel=0, **look)
        for z in np.arange(.35, h + .06, .29):
            rod(m, stuff, (-w / 2, y, z), (w / 2, y, z), rung, 6, end="none", **look)


def runs(m, points=((0, 0, 0), (0, 0, 2.2), (1.6, 0, 2.2)), count=3, gap=.05):
    """Conduits and a loose cable side by side along a wall, through points in x and z. 130 triangles a metre."""
    p = np.asarray(points, float)
    way = unit(np.diff(p, axis=0))
    side = np.cross(way, (0, -1, 0))
    off = np.array([side[0]] + [(a + b) / max(1 + a @ b, .3) for a, b in zip(side, side[1:])] + [side[-1]])
    for k in range(count):
        line = p + off * gap * (k - (count - 1) / 2)
        if k == count - 1 and count > 1:
            tube(m, "rubber", bend(line - (0, .012, 0), .09) + m.dice.normal(0, .006, (1, 3)) * (1, 0, 1), .008, 5, tint="black")
        else:
            conduit(m, line, (.014, .011)[k % 2], ("silver", "slate")[k % 2], straps=1.1)


def tyre(m, x=0., y=0., z=0., r=.31, wide=.18, turn=0., plain=False):
    """An old tyre lying flat. 280 triangles, plain 110."""
    p = [(.6, 0), (.62, -.34), (.8, -.5), (.94, -.45), (1, -.24), (.975, 0), (1, .24), (.94, .45), (.8, .5), (.62, .34), (.6, 0)]
    p = [(.6, 0), (.8, -.5), (1, -.25), (1, .25), (.8, .5), (.6, 0)] if plain else p
    with m.at(x, y, z + wide / 2, turn=turn):
        lathe(m, "rubber", np.array(p) * (r, wide), seg=11 if plain else 14, limit=50, vary=.1)


# openings, and strewing it all about --------------------------------------------------------------------------

def hatch(m, w=.85, d=.85, slope=0., on="tar", tint="silver", ajar=0.):
    """A hatch: a curb, and a lid that ajar props open by so many degrees. 220 triangles."""
    with m.at(tip=-slope):
        h = HIGH.get(on, .02) + .2
        box(m, "seam", (-w / 2 - .1, -d / 2 - .1, 0), (w / 2 + .1, d / 2 + .1, h - .192), bevel=.002, hide="b", tint=LEAD), box(m, "seam", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), hide="b", tint=tint)
        m.quads("dark", [[(-w * .44, -d * .44, h + .003), (w * .44, -d * .44, h + .003), (w * .44, d * .44, h + .003), (-w * .44, d * .44, h + .003)]], tint=(.1, .1, .1))
        with m.at(0, -d / 2 - .03, h + .006, tip=ajar):
            box(m, "seam", (-w / 2 - .03, 0, 0), (w / 2 + .03, d + .06, .06), bevel=.01, tint=tint)
            tube(m, "iron", bend([(-.09, d * .9, .055), (-.09, d * .9, .1), (.09, d * .9, .1), (.09, d * .9, .055)], .03), .009, 5, end="none", tint="charcoal")


def skylight(m, w=.8, d=1.2, slope=0., on="shingle", tint="charcoal", dome=False):
    """A skylight on its curb: flat glass, or with dome a bubble of old plastic. 90 triangles, 160 with the bubble."""
    with m.at(tip=-slope):
        h = HIGH.get(on, .02) + .11
        box(m, "seam", (-w / 2 - .1, -d / 2 - .1, 0), (w / 2 + .1, d / 2 + .12, h - .1), bevel=.002, hide="b", tint=LEAD), box(m, "seam", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), bevel=.012, hide="b", tint=tint)
        u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 7))
        net = lambda z: np.stack([u * (w / 2 - .05), v * (d / 2 - .05), z + 0 * u], -1)
        m.grid("dark", net(h + .003)[::6, ::6], None, tint=(.42, .52, .6))
        m.grid("glass", net(h + .012 + .15 * (1 - u ** 4) * (1 - v ** 4)) if dome else net(h + .01)[::6, ::6], None, tint="chalk" if dome else (.6, .7, .75), fade=.5 if dome else .3)


def spots(m, flat, sizes, edge=.2, taken=()):
    """Places on a plane for things of these sizes (across, up the slope), clear of each other and of the edges; None for what finds no room."""
    p, full, out = np.asarray(flat, float), [tuple(t) for t in taken], []
    way = np.roll(p, -1, 0) - p
    for w, h in sizes:
        out.append(None)
        for x, y in m.dice.uniform(p.min(0), p.max(0), (80, 2)):
            c = oblong(w + 2 * edge, h + 2 * edge, x, y)[:, None] - p
            if (way[:, 0] * c[..., 1] >= way[:, 1] * c[..., 0]).all() and not any(abs(x - s) < (w + u) / 2 + .1 and abs(y - t) < (h + v) / 2 + .1 for s, t, u, v in full):
                out[-1] = (float(x), float(y))
                full.append((x, y, w, h))
                break
    return out


# How to draw each thing, and the room it needs across and up the slope.
# The things by name, with a little luck in them, and the room each needs on a roof. Whatever a function takes may be told here too.
KIT = Names("things for a roof", dict(vent=(vent, .4, .45), turbine=(turbine, .7, .75), condenser=(condenser, 1.5, 1.1), hatch=(hatch, 1.1, 1.1), skylight=(skylight, 1.1, 1.5), aerial=(aerial, 1.7, 1.7), mess=(mess, 1.5, 1.2),
           stack=(lambda m, kind=None, h=None, **at: stack(m, kind or m.pick(tuple(STACKS) + ("elbow",)), h or m.rnd(.8, 1.3), **at), .9, 1.),
           packaged=(lambda m, slope=0., **at: packaged(m, **at), 2.7, 1.5), heater=(lambda m, long=1.5, **at: heater(m, long=long, **at), 1.7, 2.2),
           tank=(lambda m, slope=0., kind=None, **at: tank(m, kind or m.pick(("poly", "steel")), **at), 1.7, 1.7), solar=(lambda m, cols=2, rows=1, **at: solar(m, cols, rows, **at), 3.5, 1.3),
           dish=(lambda m, aim=None, **at: dish(m, aim=m.rnd(-50, 50) if aim is None else aim, **at), .9, 1.1),
           chimney=(lambda m, kind=None, **at: chimney(m, kind=kind or ("tiles" if "tile" in at["on"] else "pots"), **at), 1.1, 1.),
           patch=(lambda m, kind=None, w=None, h=None, **at: patch(m, kind or MENDS.get(at["on"], "metal"), w or m.rnd(.5, 1.1), h or m.rnd(.45, .9), **at), 1.2, 1.)))
DRIPS = dict(vent=vent, stack=stack, condenser=condenser)          # what leaves a streak below it, which has to end at the eave
MENDS = dict(tar="tar", coated="tar", shingle="shingle", paleshingle="shingle", membrane="skin")          # with what each covering is mended

TALL = dict(vent=.45, turbine=.7, stack=1.8, condenser=1.2, packaged=1.3, heater=1.2, hatch=.55, tank=2.1, dish=.95, aerial=2.2, chimney=1.75, solar=.5, skylight=.5, patch=.3)          # how high each stands

# What each covering gathers: (name, square metres of roof to one of them, the most there are).
SUITS = dict(seam=(("stack", 60, 1), ("turbine", 45, 2), ("vent", 14, 3), ("dish", 40, 1), ("patch", 30, 2), ("mess", 14, 3)), shake=(("chimney", 40, 1), ("vent", 18, 2), ("mess", 16, 2)),
             shingle=(("solar", 60, 1), ("skylight", 45, 1), ("turbine", 45, 2), ("vent", 14, 3), ("dish", 45, 1), ("patch", 40, 1), ("mess", 16, 3)), thatch=(("vent", 30, 1),),
             claytile=(("heater", 80, 1), ("chimney", 50, 1), ("vent", 18, 2), ("aerial", 45, 1), ("dish", 50, 1)),
             tar=(("packaged", 90, 1), ("tank", 70, 1), ("condenser", 16, 3), ("hatch", 50, 1), ("stack", 22, 2), ("vent", 12, 4), ("aerial", 45, 1), ("dish", 40, 1), ("patch", 16, 3), ("mess", 14, 3)))
SUITS["coated"] = SUITS["tar"][:-1]         # white on white wouldn't show
SUITS.update(membrane=SUITS["coated"], paleshingle=SUITS["shingle"][:-1], paletile=SUITS["claytile"], stepped=SUITS["claytile"][:-1])


def stand(m, corners, draw, x=0., back=1., on="seam", **look):
    """One thing on one slope where you want it, its foot and its drips lying right, which a thing put down by hand without the roof's frame gapes at:
    stand(m, slopes[0], stack, 1.2, 2., "shingle", h=.9). corners: the slope's, as in roofs.cover, in the frame it was drawn in. draw: a function of this file that
    takes slope, or a name from KIT. x: from the middle of the eave; back: how far in from it, measured level. look goes on to it, whether function or name. For
    a flat roof use the functions as they are."""
    drips, draw = draw in DRIPS or draw in DRIPS.values(), KIT[draw][0] if isinstance(draw, str) else draw
    with roofs.on(m, corners, x, back) as k, m.at(turn=180):
        slope = math.degrees(math.atan(k))
        fall = dict(fall=back / math.cos(math.radians(slope)) - .03) if drips else {}
        return draw(m, **{"slope": slope, "on": on, **fall, **look})


def spread(m, corners, finish="seam", what=None, much=1., edge=.25, avoid=(), top=None):
    """Strews what such a roof gathers over one slope, nothing touching, nothing past the edge. corners are as in roofs.cover. what lists names
    from KIT to use instead. avoid: places to leave free, as (x, y, width, height), where x, y is the middle of each: x from the eave's left end, y up the
    slope. top: the greatest height in the model that anything may reach; what would stand higher goes further down the slope, or is left out. Gives (name, x, y)."""
    with roofs.laid(m, corners) as flat:
        up = m.turned.T @ (0, 0, 1.)
        slope, (x, y), (u, v) = math.degrees(math.atan2(up[1], up[2])), flat.T, np.roll(flat, -1, 0).T
        size = float((x * v - y * u).sum()) / 2 * much          # in square metres, whatever its outline
        names = what or [name for name, each, most in SUITS.get(finish, SUITS["seam"]) for _ in range(min(most, int(size / each + m.rnd())))]
        names = sorted(names, key=lambda name: -KIT[name][1] * KIT[name][2])           # big things first, while there is room
        done = [(name, *at) for name, at in zip(names, _places(m, flat, names, edge, avoid, top)) if at]
        for name, x, y in done:
            with m.at(x, y, 0, turn=180, tip=slope):
                KIT[name][0](m, slope=slope, on=finish, **(dict(fall=y - .03) if name in DRIPS else {}))
    return done


def _places(m, flat, names, edge, avoid, top):
    """Places as spots finds them, each on that part of the slope from which the thing doesn't reach past top."""
    if top is None:
        return spots(m, flat, [KIT[name][1:] for name in names], edge, avoid)
    out, full, rise = [], list(avoid), max(m.turned[2, 1], 1e-6)
    for name in names:
        far = np.clip((top - m.moved[2] - TALL.get(name, .1)) / rise, -99, 99) + KIT[name][2] / 2 + edge          # its middle may stand as far up as this
        room = clip(flat, [(-99, -99), (99, -99), (99, far), (-99, far)])
        out += spots(m, room, [KIT[name][1:]], edge, full) if len(room) > 2 else [None]
        full += [(*at, *KIT[name][1:]) for at in out[-1:] if at]
    return out
