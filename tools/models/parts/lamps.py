"""Lamps: on walls, on arms, under ceilings, on posts and on strings, neon tube along a line, and the porch fan with its lamp.

After dark the walkthrough puts a real light at every lamp, and a model may have fourteen of them. Each lamp here makes one, however many bulbs or arms it has; what glows
within 2.2 m counts as one light together. A string of bulbs makes one for every three metres, neon tube up to one for every two. Give lights=False to those that nobody
stands under: their glass still glows, but it lights nothing round it and isn't counted. Wall lamps sit at x, z in a wall's own frame (m.along), its face at y and outside towards -y.
Hanging ones take the point they hang from, standing ones the one they stand on. age is how much rust has run down the wall: 0 for lamps on beams or indoors.
"""
import math

import numpy as np

from shop.colour import tint as light, to_eye
from shop.outline import rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from .fittings import bend, chain, hang, hoop, loop, _off, _weep

WARM, PALE = np.array((.8, .62, .38)), "#eceee2"          # what a bulb and a white tube have of red, green and blue when they only glow
PARTY = ("red", "butter", "green", "blue", "orange")


def glow(lights, tint=None):
    """Stuff and tint for the glass of a lamp: lamp lights what is round it after dark, led only shines itself. For lamps of your own."""
    return ("lamp", tint) if lights else ("led", tuple(to_eye(light(tint) * WARM)))


def _few(points, plain, *keep):
    """The outline of a turned piece, or for its light form only the points numbered in keep."""
    return [points[k] for k in keep] if plain else points


# on a wall ----------------------------------------------------------------------------------------------------

def bulb(m, x=0., y=0., z=0., r=.03, cord=0., tint="black", plain=False, lights=True):
    """A bare bulb in its holder, hanging by a cord so long from x, y, z. 55 triangles and its cord 12; plain 27."""
    stuff, paint = glow(lights)
    if cord:
        tube(m, "rubber", hang((x, y, z), (x, y, z - cord), 0, 2), .003, 3, end="none", tint=tint)
    lathe(m, "plastic", [(r * (.34 if plain else .44), -r * 1.6), (.018, -.008), (0, 0)], x, y, z - cord, 4 if plain else 6, limit=60, tint=tint)     # meets the glass
    lathe(m, stuff, [(0, -r * 3.9), (r * .72, -r * 3.5), (r, -r * 2.8), (r * .4, -r * 1.5)][::2 if plain else 1] + [(r * .3, -r * 1.5)] * plain, x, y, z - cord, 5 if plain else 7, limit=100, tint=paint)


def gooseneck(m, x=0., y=0., z=2.6, reach=.42, r=.16, tint="bottle", age=0., plain=False, lights=True):
    """A barn lamp on a bent arm, over doors and signs. z is where it is screwed on; its shade ends a little lower. 470 triangles, plain 150."""
    t, h, seg = np.linspace(0, 1, 6 if plain else 10)[:, None], r * .6, 9 if plain else 14
    with _off(m, x, y, z):
        lathe(m, "steel", _few([(.055, 0), (.055, .01), (.03, .026), (0, .028)], plain, 0, 3), seg=seg - 2, tint=tint)
    arm = (1 - t) ** 3 * (0, -.02, 0) + 3 * t * (1 - t) ** 2 * (0, -.06, .42) + 3 * t ** 2 * (1 - t) * (0, -reach, .42) + t ** 3 * (0, -reach, .06)
    tube(m, "steel", arm + (x, y, z), .011, 4 if plain else 7, tint=tint), _weep(m, x, y, z - .04, .09, .4, age)
    with m.at(x, y - reach, z + .07):                               # the shade, and its white inside
        lathe(m, "steel", _few([(r, -h - .06), (r, -h - .05), (r * .9, -h * .7 - .045), (r * .6, -h * .3 - .045), (.034, -.045), (.03, 0), (0, .004)], plain, 0, 2, 4, 6), seg=seg, limit=45, tint=tint)
        lathe(m, "steel", _few([(0, -.055), (r * .58, -h * .3 - .055), (r * .87, -h * .7 - .055), (r, -h - .06)], plain, 0, 2, 3), seg=seg, limit=60, tint="white")
        bulb(m, z=-.05, r=r * .2, plain=plain, lights=lights)


def bulkhead(m, x=0., y=0., z=2.1, r=.11, tint="white", cage=True, age=0., plain=False, lights=True, back=None):
    """A round lamp close to the wall, behind a wire cage: back doors, docks, yards. 370 triangles, 150 without the cage; plain 100 and 60. On a post or a rail,
    where one sees behind it, it needs a board: back is its paint (12 more)."""
    seg, (stuff, paint) = 8 if plain else 14, glow(lights)
    _weep(m, x, y, z - r * .8, r * 1.5, .5, age)
    if back:
        box(m, "paint", (x - r * 1.15, y - .002, z - r * 1.3), (x + r * 1.15, y + .02, z + r * 1.3), bevel=0, tint=back)
    with _off(m, x, y, z):
        lathe(m, "steel", _few([(r, 0), (r, .035), (r * .9, .045), (r * .8, .045)], plain, 0, 1, 3), seg=seg, tint=tint)
        lathe(m, stuff, _few([(r * .84, .035), (r * .8, .07), (r * .55, .1), (0, .112)], plain, 0, 2, 3), seg=seg, limit=80, tint=paint)
        for turn in (0, 90) if cage else ():
            a = np.linspace(0, math.pi, 5 if plain else 9)
            with m.at(turn=turn):
                tube(m, "steel", np.stack([r * .96 * np.cos(a), 0 * a, .04 + .09 * np.sin(a)], -1), .004, 3 if plain else 4, end="none", tint=tint)
        if cage and not plain:
            hoop(m, (0, 0, .09), (0, 0, 1), r * .84, .004, "steel", 14, tint=tint)


def floodlight(m, x=0., y=0., z=3., w=.24, tilt=35., turn=0., heads=1, tint="charcoal", age=0., lights=True):
    """A floodlight on a bracket, fins on its back, looking down and out. heads=2 makes a pair. 270 triangles, 490 the pair."""
    stuff, paint = glow(lights)
    with m.at(x, y, z):
        box(m, "steel", (-.05, -.035, -.05), (.05, 0, .05), bevel=.004, tint=tint), _weep(m, 0, 0, -.045, .09, .6, age, foot=-z)
        for side in np.arange(heads) - (heads - 1) / 2:
            tube(m, "steel", bend([(0, -.03, 0), (side * w * .7, -.09, 0), (side * w * 1.5, -.13, 0)], .03), .01, 6, tint=tint)
            with m.at(side * w * 1.5, -.15, -.02, turn=turn + side * 50, tip=tilt):
                box(m, "steel", (-w / 2, -.05, -w * .36), (w / 2, .02, w * .36), bevel=.008, tint=tint), box(m, stuff, (-w * .43, -.054, -w * .29), (w * .43, -.045, w * .29), bevel=.002, hide="f", tint=paint)
                for c in np.linspace(-w * .4, w * .4, 7):
                    box(m, "steel", (c - .004, .018, -w * .32), (c + .004, .045, w * .32), bevel=0, hide="k", tint=tint)


# lanterns -----------------------------------------------------------------------------------------------------

def _lantern(m, sides, foot, top, h, tint, glass, lights):
    """A glazed lantern standing on 0, 0, 0: corner bars, rims, panes, a roof with a knob, and a flame. foot and top are its half widths."""
    a, thick, (stuff, paint) = (np.arange(sides) + .5) * 2 * math.pi / sides, top * .09, glow(lights)
    low, high = (np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], -1) for r, z in ((foot, 0), (top, h)))
    for p, q, p2, q2 in zip(low, high, np.roll(low, -1, 0), np.roll(high, -1, 0)):
        for c, d, wide in ((p, q, thick), (p, p2, thick * 1.5), (q, q2, thick * 1.5)):
            beam(m, "iron", c, d, wide, wide, bevel=0, tint=tint)
        m.quads("glass", np.array([p, p2, q2, q]) * (.97, .97, 1), tint=glass, fade=.45)
    for shape in ([(0, -.45), (.14, -.3), (foot / top * .5, -.1), (foot / top * 1.05, 0), (0, 0)],
                  [(0, h / top), (1.28, h / top), (1.24, h / top + .1), (.5, h / top + .62), (.2, h / top + .8), (.26, h / top + 1), (0, h / top + 1.15)]):
        lathe(m, "iron", np.array(shape) * top, seg=sides, first=180 / sides, limit=20, tint=tint)
    lathe(m, "plastic", [(top * .17, 0), (top * .17, h * .45), (0, h * .45)], seg=6, tint="cream")
    lathe(m, stuff, [(0, h * .46), (top * .15, h * .55), (top * .1, h * .68), (0, h * .8)], seg=6, limit=90, tint=paint)


def _lit(m, sides, foot, top, h, tint, glass, lights):
    """The light form of _lantern(): its panes are one lamp."""
    stuff, paint = glow(lights, glass)
    lathe(m, stuff, [(foot * .95, 0), (top * .95, h)], seg=sides, first=180 / sides, limit=20, tint=paint)
    for a in (np.arange(sides) + .5) * 2 * math.pi / sides:
        way = np.array([math.cos(a), math.sin(a), 0])
        beam(m, "iron", way * foot * .97, way * top + (0, 0, h), top * .09, top * .09, up=way, bevel=0, end="none", tint=tint)
    for shape in ([(0, -.04), (foot * 1.06, 0), (foot * .9, .012)], [(top * .9, h), (top * 1.28, h), (top * .5, h + top * .62), (0, h + top * 1.1)]):
        lathe(m, "iron", shape, seg=sides, first=180 / sides, limit=20, tint=tint)


def coach_lantern(m, x=0., y=0., z=2., high=.3, tint="black", age=0., plain=False, lights=True):
    """A four-sided lantern on a wall plate, beside a front door. z is the middle of it. 420 triangles, plain 130."""
    with m.at(x, y, z, size=high / .3):
        box(m, "iron", (-.045, -.016, -.1), (.045, 0, .15), bevel=0 if plain else .006, hide="f", tint=tint), _weep(m, 0, 0, -.09, .08, .35, age, foot=-z)
        tube(m, "iron", bend([(0, -.01, .03), (0, -.06, .16), (0, -.14, .2), (0, -.14, .16)], .05, 1 if plain else 3), .008, 4 if plain else 6, tint=tint)
        with m.at(0, -.14, -.14):
            (_lit if plain else _lantern)(m, 4, .065, .095, .2, tint, "cream", lights)


def _arm(m, out, z, tint, age, plain):
    """The bracket of a lantern, reaching so far out of a wall, with a curl under it."""
    a, soft = np.linspace(0, 1, 6 if plain else 15), 0 if plain else .004
    box(m, "iron", (-.03, -.014, -.45), (.03, 0, .12), bevel=soft, hide="f", tint=tint), _weep(m, 0, 0, -.44, .07, .5, age, foot=-z)
    beam(m, "iron", (0, 0, 0), (0, -out - .05, 0), .016, .022, bevel=soft, tint=tint)
    tube(m, "iron", np.stack([a * 0, -out * (.06 + .8 * a ** 1.5), -.42 + .37 * np.sin(a * 2.1) ** 1.2], -1), .008, 4 if plain else 5, tint=tint)
    if not plain:
        hoop(m, (0, -out * .86, -.055), (1, 0, 0), .04, .007, "iron", 10, tint)


def spanish_lantern(m, x=0., y=0., z=3.5, drop=.8, size=1., bracket=0., tint="black", age=0., plain=False, lights=True):
    """A wrought-iron lantern, 50 cm tall at size 1, on a chain so long from x, y, z or (with drop=.25) from an arm reaching bracket out of a wall. 1,270 triangles; plain, on a rod, 120, its arm 60."""
    with m.at(x, y, z):
        if bracket:
            _arm(m, bracket, z, tint, age, plain)
        if plain:
            rod(m, "iron", (0, -bracket, -drop - .05 * size), (0, -bracket, 0), .007, 4, end="none", tint=tint)
        else:
            chain(m, (0, -bracket, -.012), (0, -bracket, -drop), r=.0045 * max(size, .8) ** .5, tint=tint)
        with m.at(0, -bracket, -drop - .5 * size, size=size):
            (_lit if plain else _lantern)(m, 6, .1, .15, .31, tint, "mustard", lights)
            straps = (((.105, 0, .1), (.137, 0, .31), .006, 1), ((.122, -.062, .17), (.122, .062, .17), .008, 1), ((.16, 0, .31), (.215, 0, .4), .035, .1))     # and leaves round the roof
            for k in range(0 if plain else 18):
                with m.at(turn=60 * (k // 3)):
                    beam(m, "iron", *straps[k % 3][:3], .007, bevel=0, taper=straps[k % 3][3], tint=tint)


def onion_lantern(m, x=0., y=0., z=2.6, drop=.4, size=1., bracket=0., tint="#2b2620", plain=False, lights=True):
    """A round glass in a cage of wire, as ships carried them, 36 cm tall at size 1: on a rod so long from x, y, z, on an arm reaching bracket out of a wall, or with
    drop=0 standing there on a short neck, for gate posts. 360 triangles, plain 150."""
    seg, sides = 8 if plain else 9, 3 if plain else 4
    with m.at(x, y - bracket, z):
        if bracket:
            box(m, "iron", (-.035, bracket - .014, -drop - .3 * size), (.035, bracket, -drop + .06), bevel=0 if plain else .004, hide="f", tint=tint), _weep(m, 0, bracket, -drop - .3 * size, .08, .5, .5, foot=-z)
            tube(m, "iron", bend([(0, bracket, -drop - .2 * size), (0, bracket * .4, -drop - .05 * size), (0, bracket * .1, -drop + .08), (0, 0, -drop + .08), (0, 0, -drop - .01)], .04, 1), .009, sides + 1, end="none", tint=tint)
        elif drop:
            lathe(m, "iron", _few([(0, -.035), (.05, -.03), (.06, 0)], plain, 0, 2), seg=seg, limit=50, tint=tint), rod(m, "iron", (0, 0, -drop - .01), (0, 0, -.03), .008, 4, end="none", tint=tint)
        else:
            lathe(m, "iron", _few([(.07, 0), (.07, .015), (.03, .03), (.03, .1)], plain, 0, 1, 3), seg=seg, limit=40, tint=tint)
        with m.at(z=-drop - .36 * size if drop or bracket else .09, size=size):
            _onion(m, tint, seg, plain, lights)


def _onion(m, tint, seg, plain, lights):
    """That lantern itself, standing on 0, .36 high."""
    stuff, paint = glow(lights)
    lathe(m, "iron", _few([(0, 0), (.085, 0), (.085, .012), (.06, .022), (.066, .08)], plain, 0, 1, 3, 4), seg=seg, limit=40, tint=tint)
    lathe(m, stuff, _few([(.0655, .078), (.1, .118), (.118, .165), (.105, .21), (.058, .25)], plain, 0, 2, 4), seg=seg, limit=80, tint=paint)
    lathe(m, "iron", _few([(.07, .245), (.07, .262), (.046, .285), (.05, .315), (.014, .36), (0, .36)], plain, 0, 2, 5), seg=seg, limit=40, tint=tint)
    wires = 3 if plain else 4
    for a in np.arange(wires) * 2 * math.pi / wires:
        line = [(r * math.cos(a), r * math.sin(a), h) for r, h in ((.068, .07), (.127, .12), (.134, .19), (.07, .256))]
        tube(m, "iron", _few(line, plain, 0, 2, 3), .0045, 3, end="none", tint=tint)
    if not plain:
        loop(m, "iron", [(.137 * math.cos(a), .137 * math.sin(a), .16) for a in np.linspace(0, 2 * math.pi, 9)], .0045, 3, tint)


def hurricane(m, x=0., y=0., z=0., turn=0., tint="red", hung=False, lights=True):
    """A storm lantern, 33 cm tall with its handle up: on tables and steps, or with hung on a hook at z. 240 triangles."""
    stuff, paint = glow(lights, "#ffe9c4")
    with m.at(x, y, z - .33 * hung, turn=turn):
        lathe(m, "gloss", [(0, 0), (.062, 0), (.07, .02), (.066, .05), (.03, .062), (0, .062)], seg=9, limit=50, tint=tint)
        lathe(m, stuff, [(.028, .06), (.046, .105), (.028, .172)], seg=8, limit=80, tint=paint)
        lathe(m, "gloss", [(0, .166), (.036, .168), (.04, .182), (.026, .2), (.03, .225), (0, .235)], seg=9, limit=50, tint=tint)
        for s in (-1, 1):
            tube(m, "gloss", [(s * .06, 0, .03), (s * .072, 0, .1), (s * .066, 0, .18), (s * .02, 0, .215)], .005, 3, end="none", tint=tint)
        tube(m, "iron", [(-.068, 0, .17), (-.045, 0, .28), (0, 0, .33), (.045, 0, .28), (.068, 0, .17)], .0035, 3, end="none", tint="silver")


# under ceilings -----------------------------------------------------------------------------------------------

def tube_light(m, x=0., y=0., z=2.6, long=1.2, turn=0., plain=False, lights=True):
    """A fluorescent tube on its batten, its top at z: porches, bars, workshops. 140 triangles, plain 30."""
    stuff, paint, half = *(("lamp", None) if lights else ("led", PALE)), long / 2
    with m.at(x, y, z, turn=turn):
        if plain:
            box(m, "steel", (-half, -.03, -.045), (half, .03, 0), bevel=0, tint="white")
            return rod(m, stuff, (.035 - half, 0, -.055), (half - .035, 0, -.055), .014, 6, tint=paint)
        box(m, "steel", (-half, -.03, -.045), (half, .03, 0), bevel=.004, tint="white")
        for s in (-1, 1):
            box(m, "plastic", (s * (half - .03) - .012, -.018, -.095), (s * (half - .03) + .012, .018, -.045), bevel=.002, hide="t", tint="white")
        rod(m, stuff, (-half + .035, 0, -.076), (half - .035, 0, -.076), .014, 6, end="none", tint=paint)


def globe(m, x=0., y=0., z=2.5, r=.13, out=.3, drop=0., tint="gold", glass="#f3ead2", lights=True):
    """A ball of milk glass, its middle at z, on a brass arm that reaches out of a wall, or with drop so far under a ceiling. 140 triangles."""
    (stuff, paint), a = glow(lights, glass), np.linspace(-math.pi / 2, math.pi * .42, 6)
    with m.at(x, y - out * (not drop), z):
        lathe(m, stuff, [(max(0., r * math.cos(v)), r * math.sin(v)) for v in a], seg=9, limit=90, tint=paint)
        lathe(m, "brass", [(r * .42, r * .84), (r * .3, r * 1.15), (0, r * 1.2)], seg=7, tint=tint)
        if drop:
            rod(m, "brass", (0, 0, r * 1.1), (0, 0, drop - .02), .009, 5, end="none", tint=tint), lathe(m, "brass", [(0, drop - .035), (.055, drop - .02), (.06, drop)], seg=8, tint=tint)
        else:
            tube(m, "brass", [(0, 0, r * 1.1), (0, 0, r * 1.7), (0, out * .3, r * 1.95), (0, out, r * 1.5)], .01, 5, end="none", tint=tint)
            box(m, "brass", (-.04, out - .02, r * 1.5 - .07), (.04, out, r * 1.5 + .07), bevel=0, hide="f", tint=tint)


def bowl(m, x=0., y=0., z=2.7, r=.17, drop=.13, tint="gold", glass="#f3ead2", lights=True):
    """An opal bowl under the ceiling at z of a porch or a hall, so far below it. 150 triangles."""
    stuff, paint = glow(lights, glass)
    lathe(m, stuff, [(0, -drop - r * .8), (r * .55, -drop - r * .72), (r * .9, -drop - r * .45), (r, -drop - r * .12), (r * .9, -drop + .01), (r * .15, -drop + .015)], x, y, z, 12, limit=80, tint=paint)
    lathe(m, "brass", [(.03, -drop), (.03, -.05), (.09, -.03), (.09, 0)], x, y, z, 7, tint=tint)


def downlights(m, spots=((0, 0, 2.7),), r=.07, tint="silver", lights=True):
    """Small round lamps let into a ceiling, at each x, y, z of it, and open above, where the ceiling is. 12 triangles each."""
    stuff, paint = glow(lights, "#fff3da")
    a = np.arange(8) * math.pi / 4
    for spot in spots:
        for what, paint_, wide, low in (("steel", tint, r * 1.45, .006), (stuff, paint, r, .011)):
            m.put(what, np.stack([wide * np.cos(a), wide * np.sin(a), 0 * a - low], -1) + spot, [(0, k + 1, k) for k in range(1, 7)], tint=paint_)


def chandelier(m, x=0., y=0., z=3.2, drop=.7, arms=5, r=.28, tint="black", glass="#ffe6b0", lights=True):
    """An iron lamp for bars, halls and churches: a turned stem so far under the ceiling, arms that swing out and up, a glass tulip on each. 720 triangles with five arms."""
    stuff, paint = glow(lights, glass)
    with m.at(x, y, z - drop):
        rod(m, "iron", (0, 0, .34), (0, 0, drop), .007, 4, end="none", tint=tint), lathe(m, "iron", [(0, drop - .05), (.07, drop - .03), (.07, drop)], seg=8, tint=tint)
        lathe(m, "iron", [(0, -.2), (.03, -.15), (.014, -.1), (.05, -.03), (.055, .03), (.02, .09), (.016, .26), (.04, .3), (0, .36)], seg=8, tint=tint)
        t = np.linspace(0, 1, 7)
        for k in range(arms):
            with m.at(turn=360 / arms * k):
                tube(m, "iron", np.stack([.02 + (r - .02) * t, 0 * t, .03 * t - .14 * np.sin(t * math.pi * .9)], -1), .008, 4, end="none", tint=tint)
                lathe(m, "iron", [(0, -.02), (.014, -.01), (.034, .024)], r, seg=6, limit=60, tint=tint)
                lathe(m, stuff, [(.024, .014), (.045, .05), (.05, .09), (.032, .14), (0, .15)], r, seg=7, limit=80, tint=paint)


def ceiling_fan(m, x=0., y=0., z=2.7, drop=.28, r=.62, blades=5, tint="white", wood="gloss", light=True, plain=False, lights=True):
    """A porch fan on its rod, hanging from the ceiling at z. wood="varnish" leaves its blades unpainted, light=False takes the lamp away. 530 triangles, plain 150."""
    seg, paint = 9 if plain else 14, None if wood != "gloss" else tint
    with m.at(x, y, z, turn=m.rnd(0, 72)):
        lathe(m, "steel", _few([(.01, -.062), (.06, -.035), (.07, 0)], plain, 0, 2), seg=seg - 2, limit=50, tint=tint), rod(m, "steel", (0, 0, -drop), (0, 0, -.05), .012, seg // 2 - 1, end="none", tint=tint)
        lathe(m, "steel", _few([(0, -drop - .15), (.07, -drop - .145), (.115, -drop - .1), (.115, -drop - .04), (.075, -drop), (.012, -drop + .03)], plain, 0, 2, 3, 5), seg=seg, limit=50, tint=tint)
        for k in range(blades):
            with m.at(turn=360 / blades * k):
                if plain:
                    beam(m, wood, (.1, 0, -drop - .075), (r, 0, -drop - .065), .13, .008, up=(0, -.2, 1), bevel=0, tint=paint)
                    continue
                beam(m, "brass", (.09, 0, -drop - .075), (.22, 0, -drop - .07), .05, .006, bevel=0, tint="gold")
                with m.at((r + .2) / 2, 0, -drop - .065, tip=79):
                    plate(m, wood, rounded(r - .2, .13, .05, 2), .008, y=-.004, tint=paint)
        if light:
            stuff, paint = glow(lights)
            lathe(m, stuff, _few([(0, -drop - .235), (.05, -drop - .225), (.075, -drop - .19), (.06, -drop - .138)], plain, 0, 2, 3), seg=seg - 2, limit=80, tint=paint)


# on strings and posts -----------------------------------------------------------------------------------------

def string_lights(m, points=((-2, 0, 2.6), (2, 0, 2.6)), sag=.22, gap=.38, tint="black", r=.024, plain=False, lights=True):
    """Bulbs on a black cable slung from point to point. sag is for four metres; longer runs sink more. 170 triangles a metre, plain 100."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        line = hang(a, b, sag * (long / 4) ** 1.5, max(6, int(long * 3)))
        tube(m, "rubber", line, .005, 4, end="none", tint=tint)
        for t in (np.arange(max(1, round(long / gap))) + .5) / max(1, round(long / gap)) * (len(line) - 1):
            spot = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
            with m.at(*spot, tip=m.rnd(-9, 9), lean=m.rnd(-9, 9)):
                bulb(m, r=r, tint=tint, plain=plain, lights=lights)


def party_lights(m, points=((-2, 0, 2.6), (2, 0, 2.6)), sag=.22, gap=.42, tints=PARTY, r=.028, lights=True):
    """Coloured bulbs on a black wire slung from point to point. sag is for four metres, as in string_lights: 13 m of it sink 1.3 m. 30 triangles a bulb, 100 a metre."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        line = hang(a, b, sag * (long / 4) ** 1.5, max(4, round(long / gap) + 1))
        tube(m, "rubber", line, .006, 3, end="none", tint="black")
        for k, spot in enumerate((line[1:] + line[:-1]) / 2):
            lathe(m, "neon" if lights else "led", [(0, -r * 2.9), (r * .9, -r * 2.1), (r, -r * 1.2), (r * .45, -r * .2), (0, r * .4)], *spot, 5, limit=100, tint=tints[k % len(tints)])


def lamp_post(m, x=0., y=0., z=0., turn=0., high=3.86, tint="black", glass="#f0e7cf", lean=0., lights=True):
    """A town's cast-iron lamp post: a foot like a vase, a bar for the ladder, a lantern of four panes. 410 triangles."""
    stuff, paint = glow(lights, glass)
    with m.at(x, y, z, turn=turn, lean=lean):
        lathe(m, "iron", [(.19, 0), (.19, .05), (.15, .09), (.16, .16), (.11, .32), (.085, .56), (.1, .6), (.07, .67), (.052, 1.2), (.04, high - 1.26), (.06, high - 1.2), (.042, high - 1.13), (.05, high - .96), (.02, high - .91)], seg=9, tint=tint)
        rod(m, "iron", (0, -.24, high - 1.3), (0, .24, high - 1.3), .013, 5, tint=tint)
        with m.at(z=high - 3.86):
            _square(m, "iron", [(.03, 2.88), (.1, 2.94), (.115, 2.98), (.1, 2.99)], tint), _square(m, stuff, [(.1, 2.985), (.165, 3.38)], paint)
            for a in (45, 135, 225, 315):
                way = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]) * 1.414
                rod(m, "iron", way * .102 + (0, 0, 2.98), way * .168 + (0, 0, 3.38), .01, 4, end="none", tint=tint)
            _square(m, "iron", [(0, 3.37), (.21, 3.365), (.215, 3.39), (.13, 3.47), (.075, 3.56), (.07, 3.6), (.085, 3.62), (.03, 3.68)], tint), lathe(m, "iron", [(.02, 3.66), (.035, 3.7), (.012, 3.75), (.018, 3.78), (0, 3.86)], seg=6, tint=tint)


def _square(m, stuff, rows, tint):
    """A thing with four like sides, from rows of half its width and the height. 8 triangles for every step."""
    ring = np.array([(1, -1, 0), (1, 1, 0), (-1, 1, 0), (-1, -1, 0)], float)
    at = [ring * r + (0, 0, z) for r, z in rows]
    m.quads(stuff, [[a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]] for a, b in zip(at, at[1:]) for k in range(4)], tint=tint)


def streetlamp(m, x=0., y=0., z=0., turn=0., tint=None, light=True, lights=True):
    """The scanned lamp post "lamppost" of props.py, 3.9 m tall, whose lantern is only painted on, with panes that shine laid over it. 490 triangles, in full 1,800."""
    from .props import prop
    stuff, paint = glow(lights, "#ffe6b0")
    half = lambda v: .116 + (v - 3.25) * .227          # the lantern opens out upwards
    with m.at(x, y, z, turn=turn):
        prop(m, "lamppost", 0, 0, tint=tint, light=light)
        for side in range(4):
            with m.at(turn=90 * side):
                m.quads(stuff, [[(s * (half(v) - .01), -half(v) - .003, v) for s, v in ((-1, 3.15), (1, 3.15), (1, 3.52), (-1, 3.52))]], tint=paint)


def path_light(m, x=0., y=0., z=0., high=.8, r=.055, tint="charcoal", lights=True):
    """A round light as high as a knee beside a path, as hotels and villas have them: a post, a ring of glass, a lid. 110 triangles."""
    stuff, paint = glow(lights, "#fff3da")
    lathe(m, "steel", [(r * 1.5, 0), (r * 1.5, .02), (r, .025), (r, high - .16), (r * .75, high - .16)], x, y, z, 8, tint=tint)
    lathe(m, stuff, [(r * .8, high - .16), (r * .8, high - .05)], x, y, z, 8, tint=paint), lathe(m, "steel", [(0, high - .05), (r * 1.25, high - .05), (r * 1.2, high - .02), (0, high)], x, y, z, 8, tint=tint)


def beacon(m, x=0., y=0., z=0., r=.07, tint="red", lights=True):
    """A lamp that warns: red or yellow glass under a cap, on masts, barriers, harbour piles and holes in the road. 100 triangles."""
    lathe(m, "iron", [(0, 0), (r * 1.15, 0), (r * 1.15, r * .3), (r * .7, r * .35)], x, y, z, 7, tint="black")
    lathe(m, "neon" if lights else "led", [(r * .8, r * .3), (r, r * .9), (r * .85, r * 1.9)], x, y, z, 7, limit=70, tint=tint), lathe(m, "iron", [(r * .84, r * 1.87), (r * 1.05, r * 1.85), (r * .5, r * 2.3), (0, r * 2.4)], x, y, z, 7, tint="black")


def gas(m, lines, colour="red", y=-.05, r=.011, closed=False, seg=5, lights=True):
    """Neon tube along lines of (x, z) in front of a wall, closed ones coming home again: round a window, along an eave, in any shape. colour: red, orange, yellow,
    pink, blue, aqua, green, white or a paint. After dark the light of each line comes from its middle: lights=False suits one that runs round a
    window. 10 triangles for each piece of a line."""
    from .signs import NEONS
    hue = tuple(to_eye(NEONS[colour])) if colour in NEONS else colour
    for line in lines:
        q = np.asarray(line, float)
        q, stuff = np.concatenate([q, q[:1]]) if closed else q, "neon" if lights else "led"
        q = np.stack([q[:, 0], 0 * q[:, 0] + y, q[:, 1]], -1)
        loop(m, stuff, q, r, seg, hue) if closed else tube(m, stuff, q, r, seg, tint=hue)


def ball(m, x=0., y=0., z=0., r=.15, foot=.14, tint="black", glass="#f3ead2", lights=True):
    """A ball of milk glass on an iron socket, standing at z: for a gate pier, a newel post, the end of a wall. 180 triangles."""
    (stuff, paint), a = glow(lights, glass), np.linspace(-math.pi * .36, math.pi / 2, 6)
    with m.at(x, y, z):
        lathe(m, "iron", [(r * .62, 0), (r * .62, .02), (r * .3, .045), (r * .24, foot * .7), (r * .5, foot), (r * .46, foot + .02)], seg=9, limit=50, tint=tint)
        lathe(m, stuff, [(max(0., r * math.cos(v)), foot + r * .93 + r * math.sin(v)) for v in a], seg=10, limit=90, tint=paint)


def lens(m, x=0., y=0., z=0., r=.42, h=1.1, seg=14, ribs=7, rings=(5, 7), glass="#c9dccb", tint="#b98a3c", lights=True):
    """The lens of a lighthouse, ground glass in a brass cage with its lamp inside: a plain drum round the flame, rings of prisms below it and above. 1,450 triangles, 1,100
    with rings=(3, 4) and ribs=5. r is its widest part, h its height; rings: how many prisms under and over the drum."""
    low, high = h * .24, h * .62
    with m.at(x, y, z):
        lathe(m, "brass", [(0, 0), (r * .95, 0), (r * .98, .03), (0, .035)], seg=seg, limit=40, tint=tint)
        _prisms(m, np.linspace(.04, low, rings[0] + 1), lambda t: r * (.8 + .18 * t), seg, 1, glass), _prisms(m, np.linspace(high, h * .96, rings[1] + 1), lambda t: r * math.cos(t * 1.18), seg, -1, glass)
        lathe(m, "glass", [(r, low), (r * 1.05, (low + high) / 2), (r, high)], seg=seg, limit=80, tint=glass, fade=.42)
        for v in (low, high):
            lathe(m, "brass", [(r + .004, v - .012), (r + .03, v - .012), (r + .03, v + .012), (r + .004, v + .012), (r + .004, v - .012)], seg=seg, limit=40, tint=tint)
        for a in np.arange(ribs) * 2 * math.pi / ribs:
            line = [(r * .86, .03), (r * 1.06, low), (r * 1.075, (low + high) / 2), (r * 1.06, high)] + [(r * (math.cos(t * 1.18) + .09), high + (h * .97 - high) * t) for t in (.25, .5, .75, 1.)]
            tube(m, "brass", [(u * math.cos(a), u * math.sin(a), v) for u, v in line], .01 + r * .01, 3, end="none", tint=tint)
        lathe(m, "brass", [(0, h * .95), (r * .48, h * .95), (r * .46, h), (.05, h * 1.03), (0, h * 1.06)], seg=seg, limit=50, tint=tint)
        stuff, paint = glow(lights, "#ffe9b8")
        rod(m, "brass", (0, 0, .03), (0, 0, h * .36), .03, 7, tint=tint), lathe(m, stuff, [(0, h * .36), (.05, h * .38), (.06, h * .45), (.02, h * .54), (0, h * .55)], seg=8, limit=80, tint=paint)


def _prisms(m, stops, wide, seg, way, glass):
    """Rings of glass with a sharp outer edge, each a step wider or narrower than the next: what makes a lens look like a beehive."""
    n = len(stops) - 1
    for k, (a, b) in enumerate(zip(stops, stops[1:])):
        q, gap = wide((k + .5) / n), (b - a) * .1
        lathe(m, "glass", [(q * .9, a + gap), (q * 1.07, a + gap if way < 0 else b - gap), (q * .9, b - gap if way < 0 else b)], seg=seg, limit=20, tint=glass, fade=.55)
