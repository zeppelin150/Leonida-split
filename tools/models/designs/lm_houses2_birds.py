"""The birds of the Birdman's House. None of them is alive: he saws them out of driftwood, paints them and puts them where he saw the real one sit.

Each stands on its feet at 0, 0, 0 and looks to +y. Bodies are turned along a bent line, wings and tails are thin boards. 120 to 300 triangles.
"""
import math

import numpy as np

from shop.mesh import unit
from shop.solids import lathe, plate, rod, tube

def body(m, line, tint, seg=8):
    """A smooth lump along points (y, z, radius): breast, back, neck or bill."""
    q = np.array(line, float)
    p, r, a = np.stack([0 * q[:, 0], q[:, 0], q[:, 1]], -1), np.maximum(q[:, 2], .0015), np.arange(seg) * 2 * np.pi / seg
    tube(m, "gloss", p, r, seg, end="none", tint=tint, vary=.03)
    for k, way in ((0, unit(p[0] - p[1])), (-1, unit(p[-1] - p[-2]))):          # its ends, closed here because the tube would throw dice for them
        if r[k] > .008 and seg % 2 == 0:
            ring = p[k] + r[k] * np.stack([np.cos(a), way[2] * np.sin(a), -way[1] * np.sin(a)], -1)
            m.put("gloss", ring, [(0, j, j + 1) for j in range(1, seg - 1)], np.repeat([way], seg, 0), ring[:, :2], tint=tint)


def eye(m, y, z, out, r=.008, tint="black"):
    for s in (-1, 1):
        with m.at(s * (out - r * .6), y, z, lean=90 * s):
            lathe(m, "gloss", [(r, 0), (r * .7, r * .6), (0, r * .8)], seg=6, limit=90, tint=tint)


def wings(m, outline, out, tint, lean=8., thick=.014, tip=None, close=12.):
    """A folded wing on each side, a board glued to the body: outline in y (towards the tail is negative) and z, out is how far its middle is from the bird's.
    It closes in on the back by lean degrees and on the tail by close."""
    y0, z0 = np.mean(outline, 0)
    for s in (-1, 1):
        side = lambda line: [(s * (y - y0), z - z0) for y, z in line][::s]
        with m.at(s * out, y0, z0, turn=-s * close), m.facing((0, 0, 0), (0, s, 0), (-s, 0, 0)), m.at(tip=-lean):       # its front looks away from the bird
            plate(m, "gloss", side(outline), thick, y=-thick, limit=60, tint=tint, vary=.04)
            if tip:
                plate(m, "gloss", side(tip[1]), .006, y=-thick - .006, limit=60, back=False, tint=tip[0])


def legs(m, x, y, top, tint, r=.007, foot=.07, back=0.):
    for s in (-1, 1):
        rod(m, "gloss", (s * x, y, 0), (s * x, y + back, top), r, 5, end="none", tint=tint)
        for a in (-28, 0, 28, 180):
            far = foot * (.5 if a == 180 else 1)
            rod(m, "gloss", (s * x, y, .006), (s * x + far * math.sin(math.radians(a)), y + far * math.cos(math.radians(a)), .004), r * .7, 4, end="none", tint=tint)


def wader(m, high=1.2, tint="#eceae0", bill="yellow", feet="black", long=.15, bend=0., wing=None, plume=False, head=None):
    """A heron, an egret, an ibis, a spoonbill or a flamingo, high metres to its crown. bend curves the bill down; long is the bill."""
    k, hip = high / 1.2, high * .44
    legs(m, .045 * k, 0, hip + .06 * k, feet, .0085 * k, .1 * k)
    body(m, [(-.30 * k, hip - .03 * k, .012), (-.24 * k, hip + .01 * k, .04 * k), (-.12 * k, hip + .07 * k, .085 * k), (.02 * k, hip + .13 * k, .1 * k), (.13 * k, hip + .2 * k, .075 * k), (.18 * k, hip + .28 * k, .04 * k)], tint)
    neck = [(.16, .24, .05), (.21, .34, .032), (.19, .45, .026), (.12, .54, .025), (.1, .62, .025), (.14, .69, .03), (.2, .715, .036), (.25, .7, .024), (.27, .695, .016)]
    body(m, [(y * k, hip + z * k, r * k) for y, z, r in neck], head or tint)
    top, far = hip + .695 * k, long * k
    drop = [(.26 * k, top, .015 * k), (.26 * k + far * .5, top - bend * far * .25 - .01 * k, .011 * k), (.26 * k + far, top - bend * far - .02 * k, .003)]
    body(m, drop, bill, 6)
    eye(m, .205 * k, hip + .725 * k, .033 * k, .007 * k)
    out = [(.1 * k, hip + .2 * k), (.02 * k, hip + .22 * k), (-.16 * k, hip + .13 * k), (-.37 * k, hip - .06 * k), (-.3 * k, hip - .06 * k), (-.1 * k, hip + .0 * k), (.06 * k, hip + .08 * k)]
    wings(m, out, .085 * k, wing or tint, 6)
    if plume:
        body(m, [(.17 * k, hip + .745 * k, .01), (.06 * k, hip + .74 * k, .007), (-.03 * k, hip + .69 * k, .002)], "slate", 5)


def pelican(m, size=1., tint="#8b8276", head="#e9dfbf"):
    """A brown pelican on a post, its bill resting on its breast, .75 high."""
    with m.at(size=size):
        for s in (-1, 1):
            lathe(m, "gloss", [(.035, 0), (.012, .02), (.012, .1)], s * .05, .02, 0, 6, tint="charcoal")
        body(m, [(-.3, .1, .01), (-.24, .14, .05), (-.12, .2, .12), (.02, .27, .145), (.1, .34, .1), (.12, .42, .055)], tint)
        body(m, [(.1, .38, .07), (.07, .48, .045), (.03, .56, .04), (.03, .64, .042), (.07, .7, .05), (.13, .71, .046), (.17, .69, .03), (.185, .682, .003)], head)
        body(m, [(.15, .69, .03), (.2, .58, .036), (.23, .45, .03), (.25, .33, .008)], "#b98d4b", 6)
        eye(m, .11, .725, .042, .008)
        wings(m, [(.13, .33), (.06, .4), (-.1, .33), (-.34, .1), (-.24, .08), (-.05, .12), (.1, .2)], .128, "#6f675e", 8, tip=("#4d4740", [(-.1, .2), (-.33, .1), (-.24, .085), (-.1, .11)]))


def parrot(m, tint="green", wing="blue", breast=None, size=1., tail=.3):
    """A parrot or a macaw on a perch at 0: its tail hangs down behind, so its feet are on the perch and not on the ground."""
    with m.at(size=size):
        body(m, [(-.1, -.02, .012), (-.075, .03, .04), (-.02, .1, .062), (.02, .17, .055), (.03, .22, .045), (.05, .255, .012)], breast or tint)
        body(m, [(.01, .165, .02), (.025, .2, .046), (.04, .25, .05), (.065, .28, .045), (.09, .28, .03), (.1, .28, .006)], tint)
        body(m, [(.085, .285, .024), (.115, .27, .02), (.122, .24, .004), (.123, .235, 0)], "charcoal", 6)
        eye(m, .075, .285, .04, .007, "white")
        wings(m, [(.05, .2), (.0, .23), (-.07, .12), (-.14, -.06), (-.09, -.06), (.0, .05), (.04, .12)], .058, wing, 6, .01)
        for s, lean in ((-1, -5), (1, 5), (0, 0)):
            with m.at(0, -.09 + .004 * (s + 2), .0, turn=180, tip=28, lean=lean):
                plate(m, "gloss", [(-.018, -tail), (.018, -tail), (.022, .03), (-.022, .03)], .008, tint=wing if s else tint)


def dove(m, tint="#7f8789", cap="#e6e3d8", size=1.):
    """The pigeon of these islands, grey with a white cap."""
    with m.at(size=size):
        legs(m, .025, 0, .06, "oxblood", .005, .03)
        body(m, [(-.17, .05, .012), (-.1, .075, .035), (-.02, .1, .058), (.05, .13, .05), (.07, .17, .032), (.075, .2, .03), (.095, .215, .026), (.115, .21, .012)], tint)
        body(m, [(.06, .222, .012), (.085, .232, .02), (.11, .222, .01)], cap, 6)
        body(m, [(.11, .208, .009), (.15, .2, .002)], "mustard", 5)
        wings(m, [(.06, .13), (.0, .15), (-.1, .1), (-.22, .035), (-.12, .045), (.02, .07)], .047, "#6d7577", 8, .008)


def gull(m, span=1.1, tint="#eceae2", tip="#3a3d40", bend=.16):
    """A bird on the wing, to hang from a thread: its middle at 0."""
    body(m, [(-.22, .0, .01), (-.12, .0, .035), (.0, 0, .05), (.1, .01, .038), (.16, .025, .03), (.2, .03, .014), (.25, .02, .003)], tint)
    half = span / 2
    for s in (-1, 1):
        pts = np.array([(.03, .09, 0), (half * .5, .12, bend), (half, -.03, bend * .55), (half * .5, .0, bend), (.03, -.09, 0)]) * (s, 1, 1)
        for a, b, c, d, paint in ((0, 1, 3, 4, tint), (1, 2, 2, 3, tip)):
            _sheet(m, [pts[a], pts[b], pts[c], pts[d]] if b != 2 else [pts[a], pts[b], pts[b] * .999, pts[d]], paint)
    _sheet(m, [(-.07, -.34, .0), (.07, -.34, .0), (.03, -.17, .0), (-.03, -.17, .0)], tint)


def _sheet(m, corners, tint, thick=.0012):
    """A thin flat piece that one sees from above and from below. It has no edge, so its two sides have to lie close together."""
    q = np.array(corners)
    q = q if np.cross(q[1] - q[0], q[3] - q[0])[2] > 0 else q[::-1]
    m.quads("gloss", [q + (0, 0, thick), q[::-1]], tint=tint)


def roost(m, spots, paints=("#7f8789", "#8b9294", "#747b7e")):
    """Doves side by side at (x, y, z, turn)."""
    for x, y, z, turn in spots:
        with m.at(x, y, z, turn=turn + m.rnd(-25, 25)):
            dove(m, m.pick(paints), size=m.rnd(.95, 1.15))
