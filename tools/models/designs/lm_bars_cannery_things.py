"""What swims, rusts and stands about at the Turtle Cannery: turtles small and large, a boiler with its stack, two pressure cookers, a flywheel, tins of soup."""
import math

import numpy as np

from parts import fittings, masonry
from parts.wear import stain
from shop import letters as writing
from shop.colour import tint as light
from shop.solids import beam, box, lathe, rod, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import body, fin

IRON = "#6b4a38"


# turtles ---------------------------------------------------------------------------------------------------------------

def turtle(m, shell="#6f6a3a", seam="#2f3320", skin="#8a8f5a", seg=26, stroke=18.):
    """A green turtle one metre long, its belly near 0 and its head to +x. The shell carries its plates, thirteen and a rim as on the real one. 900 triangles."""
    plates(m, light(shell), light(seam), seg)
    a = np.linspace(0, 2 * np.pi, seg + 1)
    low = np.stack([.5 * np.cos(a) * (1 + .05 * np.cos(a)), .4 * np.sin(a), 0 * a + .0533], -1)          # up to the rim of the shell
    m.put("gloss", low[:-1], [(0, k + 1, k) for k in range(1, seg - 1)], np.repeat([[0, 0, -1.]], seg, 0), low[:-1, :2], tint="#d6c68c")
    spots = light(skin)
    body(m, "gloss", [(.36, .06, .06, .09), (.48, .08, .065, .07), (.56, .1, .085, .075), (.64, .1, .08, .068), (.71, .085, .05, .045), (.735, .08, .02, .02)],
         lambda t, up, _: spots * (1.25 if up < -.2 else .8 + .3 * math.sin(t * 31 + up * 9)), 10)
    for s in (-1, 1):
        lathe_eye(m, .645, s * .062, .125, s)
        flipper(m, s, skin, s * (stroke if np.isscalar(stroke) else stroke[s < 0]))
        with m.at(-.4, s * .2, .05, turn=-s * 148):
            paddle(m, [(0, -.06), (.14, -.08), (.24, -.03), (.26, .03), (.12, .07), (0, .05)], skin)
    with m.at(-.44, 0, .05):
        paddle(m, [(0, -.04), (-.12, 0), (0, .04)][::-1], skin)


def lathe_eye(m, x, y, z, s):
    with m.at(x, y, z, tip=-s * 80):
        lathe(m, "gloss", [(.018, -.01), (.014, .008), (0, .012)], seg=7, limit=90, tint="black")


def flipper(m, s, skin, sweep):
    """A long front flipper, swept back at the wrist."""
    line = [(0, -.08), (.2, -.1), (.38, -.06), (.54, .06), (.66, .24), (.64, .27), (.52, .17), (.36, .09), (.18, .1), (0, .09)]
    with m.at(.28, s * .22, .06, turn=sweep + s * 62, tip=s * 8):
        paddle(m, line if s > 0 else [(x, -y) for x, y in line][::-1], skin)


def paddle(m, line, skin):
    """A flat limb lying level, scaled in two shades."""
    with m.at(tip=-90):
        fin(m, line, skin, thick=.03)
        edge = np.array(line)
        inner = edge * (.9, .62) + edge.mean(0) * (.1, .38)
        if len(edge) == 10:                                          # a swept one: each point a fifth of the way to the one across from it, or the patch would stand out over the bend
            inner = edge + (edge[::-1] - edge) * .2
            inner[4:6] += (inner[[3, 6]] - inner[4:6]) * .3
        writing.flat(m, "gloss", [("#5f6a3c", [[inner]])], -.0165)


def plates(m, shell, seam, seg):
    """The back: a dome whose corners follow the seams between its plates."""
    rings = np.array([0, .17, .2, .42, .46, .5, .74, .78, .84, .97, 1.])
    a = np.linspace(0, 2 * np.pi, seg + 1)
    r, t = np.meshgrid(rings, a, indexing="ij")
    x, y = .5 * r * np.cos(t) * (1 + .05 * np.cos(t)), .4 * r * np.sin(t)
    z = .05 + .2 * np.sqrt(np.clip(1 - r ** 2.2, 0, 1)) + .008 * np.cos(r * 20)
    dark = np.isin(np.round(r, 2), (.2, .46, .78)).astype(float)
    spoke = ((np.arange(seg + 1) % 4 == 0)[None] & (r > .2) & (r < .8)) | ((np.arange(seg + 1) % 2 == 0)[None] & (r >= .78))
    mix = np.clip(dark * .8 + spoke * .6, 0, .85)[..., None]
    sun = (1.25 - .5 * r + .18 * np.sin(t * 5 + r * 9))[..., None]
    m.grid("gloss", np.stack([x, y, z], -1)[:, ::-1], tint=(shell * sun * (1 - mix) + seam * mix)[:, ::-1].reshape(-1, 3))


# machines ------------------------------------------------------------------------------------------------------------------------

def rivets(m, x, r, y, z, n=14):
    """A ring of rivets round a lying drum."""
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    for t in a:
        box(m, "rust", (x - .012, y + r * math.cos(t) - .012, z + r * math.sin(t) - .012), (x + .012, y + r * math.cos(t) + .012, z + r * math.sin(t) + .012), bevel=0, tint="#5a4034")


def boiler(m, x, y, z, turn=0., top=6.9):
    """A riveted boiler on a brick hearth, its fire door open on forty years of cold ash, its stack held by wires above the roof. 1,300 triangles."""
    with m.at(x, y, z, turn=turn):
        masonry.bricks(m, ((-1.0, -.55), (1.0, -.55), (1.0, .55), (-1.0, .55)), .5, 0., closed=True, plain=True)
        box(m, "concrete", (-1.05, -.6, .49), (1.05, .6, .55), bevel=.01, hide="b", tint="#857a6c")
        with m.at(-1.1, 0, 1.15, lean=90):
            lathe(m, "rust", [(0, -.1), (.35, -.07), (.58, .0), (.6, .03), (.6, 2.17), (.58, 2.2), (.35, 2.27), (0, 2.3)], seg=20, limit=30)
        for u in (-1.02, -.35, .35, 1.0):
            a = np.linspace(0, 2 * np.pi, 19)
            fittings.loop(m, "rust", np.stack([0 * a + u, .604 * np.cos(a), 1.15 + .604 * np.sin(a)], -1), .016, 4, tint=IRON)
            rivets(m, u + .05, .605, 0, 1.15)
        box(m, "iron", (1.13, -.24, .86), (1.2, .24, 1.3), bevel=.01, tint="black")
        with m.at(1.2, -.24, .88, turn=112):
            box(m, "rust", (-.02, -.03, 0), (.44, .0, .4), bevel=.008), lathe(m, "iron", [(0, 0), (.03, .01), (.0, .04)], .36, -.02, .2, 6)
        tube(m, "rust", [(-.72, 0, 1.7), (-.72, 0, 2.3), (-.72, 0, top - z - .5)], .16, 12, end="none")
        for h in (2.6, 3.7, 4.8):
            if h + z < top - .4:
                lathe(m, "rust", [(.165, -.03), (.18, -.02), (.18, .02), (.165, .03)], -.72, 0, h, 12, limit=50, tint=IRON)
        lathe(m, "rust", [(.14, -.5), (.16, -.5), (.16, -.06), (.2, -.05), (.2, 0), (.15, 0), (.13, -.4)], -.72, 0, top - z, 12, limit=50), lathe(m, "iron", [(.3, .1), (.02, .3), (0, .31)], -.72, 0, top - z, 12, limit=60, tint="#4a3a32"), lathe(m, "iron", [(0, .11), (.3, .1)], -.72, 0, top - z, 12, tint="#2a2320")
        for t in (0, 2.1, 4.2):
            rod(m, "iron", (-.72 + .2 * math.cos(t), .2 * math.sin(t), top - z), (-.72 + .2 * math.cos(t), .2 * math.sin(t), top - z + .15), .01, 4, end="none", tint=IRON)
        gauge(m, .5, -.61, 1.55), tube(m, "rust", [(.3, 0, 1.74), (.3, 0, 2.05), (.3, .9, 2.05), (.3, 1.3, 2.05)], .045, 8)


def gauge(m, x, y, z, r=.09):
    """A dial that says forty pounds and has said so since the last whistle."""
    with m.at(x, y, z, tip=90):
        lathe(m, "brass", [(0, -.03), (r, -.03), (r + .01, 0), (r, .02), (r - .012, .022), (r - .012, .015)], seg=14, limit=50, tint="gold"), lathe(m, "gloss", [(r - .01, .016), (0, .017)], seg=14, tint="bone")
        box(m, "gloss", (-.005, -.01, .018), (.005, r * .75, .021), bevel=0, hide="b", tint="black")


def retort(m, x, y, z, turn=0., ajar=0.):
    """A pressure cooker for four hundred tins: a pot as high as a man's chest, a domed lid on a hinge, eight screws, a dial. 700 triangles."""
    with m.at(x, y, z, turn=turn):
        for t in np.linspace(.5, 5.2, 3):
            beam(m, "iron", (.42 * math.cos(t), .42 * math.sin(t), 0), (.42 * math.cos(t), .42 * math.sin(t), .3), .08, .08, bevel=0, tint="black")
        lathe(m, "rust", [(0, .2), (.3, .22), (.48, .32), (.5, .36), (.5, 1.2), (.57, 1.2), (.57, 1.26), (.46, 1.26), (.46, .5), (0, .45)], seg=18, limit=40)
        for h in (.55, .9):
            lathe(m, "iron", [(.5, h - .03), (.512, h - .025), (.512, h + .025), (.5, h + .03)], seg=18, limit=50, tint=IRON)
        with m.at(0, .57, 1.27, tip=ajar):
            with m.at(0, -.57, 0):
                lathe(m, "rust", [(0, .0), (.57, .0), (.57, .05), (.5, .06), (.38, .16), (.2, .22), (0, .24)], seg=18, limit=30)
                tube(m, "iron", [(-.12, 0, .22), (-.1, 0, .33), (.1, 0, .33), (.12, 0, .22)], .018, 6, tint="black")
        for t in np.linspace(0, 2 * np.pi, 9)[:-1]:
            box(m, "iron", (.545 * math.cos(t) - .03, .545 * math.sin(t) - .03, 1.1), (.545 * math.cos(t) + .03, .545 * math.sin(t) + .03, 1.31 if not ajar else 1.2), bevel=.006, tint=IRON)
        gauge(m, .0, -.52, 1.02, .075)
        stain(m, "rustrun", 0, .95, .4, .7, .7, -.515)


def flywheel(m, x, y, z, turn=0., r=.75):
    """The wheel of the steam engine that drove the belts, in flaking green. 600 triangles."""
    with m.at(x, y, z, turn=turn):
        a = np.linspace(0, 2 * np.pi, 29)
        box(m, "concrete", (-.5, -.35, 0), (.5, .35, .3), bevel=.02, hide="b", tint="#8b8377")
        for s in (-.22, .22):
            beam(m, "iron", (0, s, .28), (0, s, r + .1), .16, .07, bevel=.006, tint="#3f5f4d")
        rod(m, "steel", (0, -.34, r + .06), (0, .6, r + .06), .04, 8, tint="grey")
        for w in (-.05, .05):
            fittings.loop(m, "iron", np.stack([r * np.cos(a), 0 * a + w, r + .06 + r * np.sin(a)], -1), .045, 6, tint="#3f5f4d")
        for t in np.linspace(0, 2 * np.pi, 7)[:-1]:
            beam(m, "iron", (0, 0, r + .06), (r * math.cos(t), 0, r + .06 + r * math.sin(t)), .06, .05, up=(0, 1, 0), bevel=0, tint="#3f5f4d")


# shelves ---------------------------------------------------------------------------------------------------------------------------

def tins(m, x0, x1, y, z, up=3, step=.115):
    """Green turtle soup, by the pyramid. 50 triangles a tin."""
    n = int((x1 - x0) / step)
    for k in range(up):
        for j in range(n - k):
            x = x0 + (j + .5 + k * .5) * step
            lathe(m, "duct", [(.05, .1), (.0535, .116), (0, .112)], x, y, z + k * .118, 7, limit=60, tint="silver"), lathe(m, "duct", [(0, 0)] * (k > 0) + [(.054, 0), (.05, .0165)], x, y, z + k * .118, 7, limit=60, tint="silver")
            lathe(m, "smooth", [(.0505, .014), (.0505, .102)], x, y, z + k * .118, 7, tint=("#2f6b4a", "#c9a13a", "#2f6b4a")[k % 3])


def floats(m, x, y, z, n=7):
    """Glass and cork floats in their nets, hanging in a bunch."""
    for k in range(n):
        u, v, w = m.rnd(-.18, .18), m.rnd(-.14, .14), m.rnd(-.5, .1)
        lathe(m, "gloss", [(0, -.09), (.065, -.06), (.09, 0), (.065, .06), (0, .09)], x + u, y + v, z + w, 9, limit=60, tint=m.pick(("#4f8f7f", "#c95a43", "#7aa79a", "#d9a13a", "white")))
        rod(m, "rope", (x + u, y + v, z + w), (x + u * .2, y + v * .2, z + .45), .005, 3, end="none")


def scale(m, x, y, z, high=2.9, turn=0.):
    """A white gallows at the edge of the pens, with a chain, a sling and a dial: here they were weighed, and here the children are weighed now."""
    with m.at(x, y, z, turn=turn):
        tube(m, "steel", fittings.bend([(0, 0, -.1), (0, 0, high), (1.5, 0, high)], .18), .055, 9, tint="white")
        rod(m, "steel", (0, 0, high - .8), (.75, 0, high - .02), .03, 7, tint="white")
        for t in (0, 120, 240):
            a = math.radians(t)
            rod(m, "steel", (.38 * math.cos(a), .38 * math.sin(a), 0), (0, 0, .55), .025, 6, tint="white")
        rod(m, "iron", (1.35, 0, high - .05), (1.35, 0, high - .3), .008, 4, tint="black")
        with m.at(1.35, .0, high - .48):
            lathe_dial(m)
        fittings.chain(m, (1.35, 0, high - .66), (1.35, 0, high - 1.05), 0, .008)
        for s in (-1, 1):
            tube(m, "rope", [(1.35, 0, high - 1.05), (1.35 + s * .3, 0, high - 1.4), (1.35 + s * .28, 0, high - 1.75), (1.35, 0, high - 1.9)], .014, 5)
        a = np.linspace(-1, 1, 7)
        net = np.array([[(1.35 + u * .28, v * .24, high - 1.9 + .14 * u * u) for v in a] for u in a])
        m.both("canvas", net[::-1], tint="#b9a98a", under="#a09078")


def lathe_dial(m):
    """A round face on both sides, a hand that hangs at nothing."""
    for t in (0, 180):
        with m.at(turn=t):
            with m.at(tip=90):
                lathe(m, "gloss", [(.19, 0), (.2, .03), (.18, .05), (.172, .045)], seg=18, limit=50, tint="#b8342a"), lathe(m, "gloss", [(.175, .044), (0, .045)], seg=18, tint="white")
            for k in range(8):
                a = k * .785
                box(m, "gloss", (.14 * math.cos(a) - .008, -.0485, .14 * math.sin(a) - .008), (.14 * math.cos(a) + .008, -.0455, .14 * math.sin(a) + .008), bevel=0, hide="f", tint="black")
            box(m, "gloss", (-.006, -.05, -.13), (.006, -.0465, .02), bevel=0, hide="f", tint="red")


def soup(m, x, y, z, turn=0.):
    """A tin as tall as a child, to be photographed with. 200 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "duct", [(.42, 0), (.44, .02), (.42, .05), (.42, 1.15), (.44, 1.18), (.42, 1.2), (.4, 1.17), (0, 1.16)], seg=24, limit=50, tint="silver")
        lathe(m, "gloss", [(.424, .09), (.424, 1.11)], seg=24, tint="#2f6b4a"), lathe(m, "gloss", [(.427, .36), (.427, .86)], seg=24, tint="#e6d9b0")
        r = .431
        over = lambda q: (np.stack([r * np.sin(q[:, 0] / r), -r * np.cos(q[:, 0] / r), q[:, 1]], -1), np.stack([np.sin(q[:, 0] / r), -np.cos(q[:, 0] / r), 0 * q[:, 0]], -1))
        words = [("#b8342a", bits.sized("TURTLE", .68, .2, "western", 0, .7)), ("#2f3f2a", bits.sized("SOUP (MOCK)", .6, .1, "western", 0, .5))]
        writing.flat(m, "gloss", words, cuts=[[(u, 0), (u, 1.2)] for u in np.linspace(-.4, .4, 9)], over=over)
