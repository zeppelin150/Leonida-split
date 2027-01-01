"""The street side of the Haggerty mansion: white pickets, the iron arch with its lamp, boards on scrolled arms, the menu in its case, and at the corner a
kiosk for tourist information that is mostly shut."""
import math

import numpy as np

from parts import fittings, porch, screens, signs_more, windows
from parts.mouldings import blocks
from parts.shopfront import shutter
from parts.walls import slab
from parts.wear import stain
from shop import letters
from shop.solids import beam, box, lathe, panel, plate, rod, sweep, tube

from .lm_houses1_haggerty_porch import AXIS, WHITE
from .lm_houses1_haggerty_roof import TILES, tent

STREET, SIDE, WEST, REAR = 8.72, 10.68, -10.68, -8.7          # the outer faces of the fences
KIOSK = (9.62, 8.66, 2., 1.8)                                   # the middle of its front, how wide and how deep it is
GATE = (AXIS + 1.02, AXIS - 1.02)
HIGH = 1.02


def street(m):
    fences(m)
    gate(m)
    with m.at(KIOSK[0], KIOSK[1], 0, turn=180):
        kiosk(m, *KIOSK[2:])
    board(m, GATE[1] - 1.75, STREET - .42, 180)
    board(m, SIDE - .35, 2.6, 90)
    menu(m, GATE[0] + .62, STREET - .08)
    with m.at(3.345, STREET + .012, .9, turn=180):
        banner(m)


# fence --------------------------------------------------------------------------------------------------------

def fences(m):
    """Along the street up to the gate and the kiosk, and down both sides of the lot."""
    x0 = KIOSK[0] - KIOSK[2] / 2
    for a, b, close in (((x0, STREET), (GATE[0] + .16, STREET), True), ((GATE[1] - .16, STREET), (WEST, STREET), True), ((SIDE, -1.5), (SIDE, KIOSK[1] - KIOSK[3]), True),
                        ((SIDE, REAR), (SIDE, -1.5), False), ((WEST, STREET), (WEST, REAR), False)):
        pickets(m, a, b, close)


def pickets(m, a, b, near=True):
    """White pickets between a flat cap rail and a foot rail, and a capped post every two metres. 150 triangles a metre, 90 where few people come near."""
    long, gap, wide = math.dist(a, b), .118 if near else .15, .062 if near else .085
    bays = max(1, round(long / 2.05))
    with m.along(a, b):
        for k in range(bays):
            x0, x1 = long * k / bays + .06, long * (k + 1) / bays - .06
            n = round((x1 - x0) / gap)
            x = x0 + (np.arange(n) + .5) * (x1 - x0) / n
            lean = m.dice.normal(0, .003, n)
            blocks(m, "gloss", np.stack([x - wide / 2, lean + .02, 0 * x + .1], -1), np.stack([x + wide / 2, lean + .042, 0 * x + HIGH - .08], -1), "klrf", WHITE)
            for y, z, w, t in ((.045, HIGH - .02, .1, .036), (.032, HIGH - .078, .05, .086), (.032, .19, .055, .08)):
                beam(m, "gloss", (x0, y, z), (x1, y, z), w, t, bevel=.005 if near and w == .1 else 0, end="none", tint=WHITE, vary=.03)
        for k in range(bays + 1):
            _post(m, np.clip(long * k / bays, .065, long - .065), .055, HIGH + .1, near)


def _post(m, x, y, z, near=True, half=.065):
    """A square post with a flat cap and a low pyramid on it."""
    box(m, "gloss", (x - half, y - half, -.6), (x + half, y + half, z), bevel=.006 if near else 0, hide="tb", tint=WHITE)
    box(m, "gloss", (x - half - .025, y - half - .025, z), (x + half + .025, y + half + .025, z + .03), bevel=0, tint=WHITE)
    porch.plate_cap(m, x, y, z + .03, 2 * half + .01, WHITE, .05)


def gate(m, high=1.72, rise=.78):
    """Two stout posts, and over them an arch of iron scrolls from which the old street lamp hangs."""
    for x in GATE:
        s = np.sign(x - AXIS)
        with m.at(x + .06 * s, STREET - .14, 0):
            for half, a, b in ((.17, -.6, .2), (.14, .2, high), (.185, high, high + .05), (.165, high + .05, high + .09)):
                box(m, "gloss", (-half, -half, a), (half, half, b), bevel=.008, hide="b" if a < high else "", tint=WHITE)
            porch.plate_cap(m, 0, 0, high + .09, .31, WHITE, .16)
            for turn in (0, 180):                               # a sunk panel in front and behind
                with m.at(turn=turn):
                    for x0, x1, a, b in ((-.1, -.07, .32, 1.6), (.07, .1, .32, 1.6), (-.07, .07, .32, .35), (-.07, .07, 1.57, 1.6)):
                        box(m, "gloss", (x0, -.15, a), (x1, -.139, b), bevel=0, hide="f", tint=WHITE)
    with m.at(AXIS, STREET - .14, high + .1, turn=180):
        half = 1.08
        bow = lambda grow: [(x, 0, z) for x, z in np.stack([(half + grow) * np.cos(np.linspace(0, math.pi, 15)), (rise + grow) * np.sin(np.linspace(0, math.pi, 15))], -1)]
        for grow in (0, .24):
            tube(m, "iron", bow(grow), .014, 6, tint="black")
        for t in np.linspace(14, 166, 7):
            a = math.radians(t)
            with m.at((half + .12) * math.cos(a), 0, (rise + .12) * math.sin(a), lean=t - 90):
                screens.scroll(m, 0, 0, .36, "S", t > 90, True, r=.007)
        rod(m, "iron", (0, 0, rise), (0, 0, rise - .2), .008, 6, tint="black")
        lamp(m, 0, 0, rise - .2)


def lamp(m, x, y, z, w=.15, h=.3):
    """A four-sided street lamp hanging from a ring at z: iron frame, pale glass, a little roof."""
    with m.at(x, y, z - h - .16):
        for sx in (-1, 1):
            for sy in (-1, 1):
                beam(m, "iron", (sx * w * .55, sy * w * .55, 0), (sx * w * .9, sy * w * .9, h), .014, .014, bevel=0, end="none", tint="black")
        c = [np.array([(-s, -s), (s, -s), (s, s), (-s, s)]) * w for s in (.53, .88)]
        m.quads("lamp", [[(*c[0][k], .01), (*c[0][(k + 1) % 4], .01), (*c[1][(k + 1) % 4], h), (*c[1][k], h)] for k in range(4)], tint="#f2e3b6")
        for k in range(4):                                       # a cross of thin iron in every pane
            a, b, p, q = c[0][k], c[0][(k + 1) % 4], c[1][k], c[1][(k + 1) % 4]
            beam(m, "iron", (*(a + b) / 2, .01), (*(p + q) / 2, h), .009, .009, bevel=0, end="none", tint="black")
            beam(m, "iron", (*(a + (p - a) * .6), h * .6), (*(b + (q - b) * .6), h * .6), .009, .009, bevel=0, end="none", tint="black")
        box(m, "iron", (-w * .6, -w * .6, -.02), (w * .6, w * .6, .012), bevel=.003, tint="black")
        box(m, "iron", (-w, -w, h), (w, w, h + .02), bevel=.003, tint="black")
        porch.plate_cap(m, 0, 0, h + .02, w * 1.8, "black", .1)
        lathe(m, "iron", [(.012, 0), (.022, .02), (0, .05)], 0, 0, h + .11, 7, tint="black")


# signs --------------------------------------------------------------------------------------------------------

def board(m, x, y, turn):
    """A white steel post with a scrolled arm, and the name on a white board under it. turn is the way one reads it."""
    with m.at(x, y, 0, turn=turn - 180):
        rod(m, "steel", (0, 0, -.6), (0, 0, 3.72), .055, 10, tint="#dfe1de")
        lathe(m, "steel", [(.06, 0), (.085, .02), (.06, .05), (.075, .1), (0, .17)], 0, 0, 3.7, 10, limit=60, tint="#dfe1de")
        arm(m, -.05, -1.3, 3.05)
        with m.at(-.72, 0, 3.04, turn=m.rnd(-4, 4), lean=m.rnd(-2, 2)):
            name(m, 1.04, .46, .17)


def arm(m, a, b, z):
    """Wrought iron from a post at a out to b: a bar with a scroll standing on it, a stay from its end back to the post, and a knob at every end."""
    beam(m, "iron", (a, 0, z), (b, 0, z), .03, .016, up=(0, -1, 0), bevel=0, tint="black")
    beam(m, "iron", (a, 0, z - .08), (a, 0, z + .56), .03, .016, up=(0, -1, 0), bevel=0, tint="black")
    line = [(a + (b - a) * t, 0, z + .5 * (1 - t) ** 1.5 + .03) for t in np.linspace(0, .94, 7)]
    tube(m, "iron", line, .009, 5, tint="black")
    for x, high, flip in ((.2, .34, False), (.5, .2, True), (.7, .13, False)):
        screens.scroll(m, a + (b - a) * x, z + high * .5 + .015, high, "C" if high > .3 else "S", flip, r=.008)
    for p in ((b - .02, 0, z), (a, 0, z + .58), (a, 0, z - .1)):
        lathe(m, "iron", [(0, -.03), (.03, -.01), (.03, .01), (0, .03)], *p, 7, limit=60, tint="black")


def name(m, w, h, drop):
    """The board itself, painted on both sides, on two chains."""
    for x in (-w * .38, w * .38):
        rod(m, "iron", (x, 0, 0), (x, 0, -drop - .01), .006, 5, end="none", tint="black")
    with m.at(0, 0, -drop - h / 2):
        box(m, "gloss", (-w / 2, -.018, -h / 2), (w / 2, .018, h / 2), bevel=.006, tint="black")
        for side in (0, 180):
            with m.at(turn=side):
                box(m, "gloss", (-w / 2 + .022, -.022, -h / 2 + .022), (w / 2 - .022, -.018, h / 2 - .022), bevel=0, hide="f", tint="#ecebe4")
                for text, font, up, wide, high in (("HAGGERTY", "carved", .05, .84, .17), ("MANSION", "carved", -.1, .42, .075)):
                    words = letters.lay(text, font, fit=(w * wide, high), fine=.1)
                    letters.flat(m, "paint", [("black", [[q + (0, up) for q in word] for word in words])], -.0235)
                stain(m, "drip", -.2, h / 2 - .02, .3, h * .8, .35, -.0245)


def menu(m, x, y):
    """Today's prices behind glass, on a post by the gate."""
    with m.at(x, y, 0, turn=180):
        for s in (-1, 1):
            box(m, "gloss", (s * .3 - .035, .04, -.1), (s * .3 + .035, .11, 1.95), bevel=.006, hide="b", tint=WHITE)
        box(m, "gloss", (-.4, -.03, 1.95), (.4, .17, 1.99), bevel=.008, tint=WHITE)
        with m.at(0, .04, 0):
            signs_more.notice(m, "bar_menu", 0, 1.5, .5, "frame")


def banner(m, w=1.84, h=.56):
    """Blue cloth tied tight between two posts of the fence, its edges pulled in between the corners. The middle of its upper edge is at 0."""
    u, v = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(-1, 0, 4))
    bow = 1 - (2 * u) ** 2
    net = np.stack([u * w * (1 - .02 * (1 - (2 * v + 1) ** 2)), .004 * np.sin(u * 23 + v * 4), v * h + .022 * bow * (2 * v + 1) * -1], -1)
    m.grid("canvas", net, None, np.stack([u * w, v * h], -1), tint="#274a8c")
    for text, font, z, size, paint in (("LIVE MUSIC", "slab", -.22, (w * .84, .2), "#f1eee4"), ("every night he shows up", "small", -.43, (w * .7, .075), "#e8c04f")):
        words = letters.lay(text, font, fit=size, fine=.1)
        letters.flat(m, "paint", [(paint, [[q + (0, z) for q in word] for word in words])], -.0075)
    for x in (-1, 1):
        for z, to in ((-.012, .03), (.012 - h, -h - .03)):
            rod(m, "rope", (x * (w / 2 - .02), -.004, z), (x * (w / 2 + .09), .012, to), .005, 4, end="none")


# the kiosk -----------------------------------------------------------------------------------------------------

def kiosk(m, w, d, h=2.22):
    """White boards, a shelf all round to lean on, a roller shutter to the street and louvres to the side."""
    sides = (((-w / 2, 0), (w / 2, 0)), ((w / 2, 0), (w / 2, d)), ((w / 2, d), (-w / 2, d)), ((-w / 2, d), (-w / 2, 0)))
    for k, (a, b) in enumerate(sides):
        long, open_ = math.dist(a, b), k in (0, 3)
        with m.along(a, b):
            hole = (.27, 1.06, long - .27, 2.06)
            box(m, "concrete", (-.017, -.02, -.6), (long + .017, .1, .2), bevel=.01, hide="bf", tint="#8b8f8c")
            panel(m, "gloss", slab(long, h - .2, .2), [hole] if k == 0 else (), cut=.9, tint=WHITE)
            for x in (0, long):
                s = 1 if x == 0 else -1
                box(m, "gloss", (min(x, x + .17 * s), -.026, .2), (max(x, x + .17 * s), 0, h - .02), bevel=.004, hide="bf", tint=WHITE)
            if open_:
                _dressed(m, long, hole, k == 0)
            elif k == 2:
                _door(m, long / 2)
            stain(m, "drip", long * .3, 1., .3, .7, .4, -.004)
    _desk(m, w, d)
    tent(m, TILES, (-w / 2 - .42, -.42), (w / 2 + .42, d + .42), h + .22, .42, .24)


def _desk(m, w, d):
    """The shelf on the two sides that people lean on, on little brackets."""
    sweep(m, "gloss", [(0, -.045), (.24, -.045), (.25, -.03), (.25, -.01), (.235, 0), (0, 0)], [(-w / 2, d, 1.02), (-w / 2, 0, 1.02), (w / 2, 0, 1.02)], limit=50, tint=WHITE)
    for x in (-w / 2 + .25, 0, w / 2 - .25):
        porch.bracket(m, x, 0, .975, (0, -1), .17, "curve", WHITE, .03)
    for y in (.35, d - .35):
        porch.bracket(m, -w / 2, y, .975, (-1, 0), .17, "curve", WHITE, .03)


def _dressed(m, long, hole, front):
    """What closes an opening of the kiosk, and the panelled foot under it: the shutter and the blue sign, or three leaves of louvres."""
    x0, z0, x1, z1 = hole
    for a, b, c, d in ((.24, .3, long - .24, .36), (.24, .82, long - .24, .88), (.24, .36, .3, .82), (long - .3, .36, long - .24, .82)):
        box(m, "gloss", (a, -.02, b), (c, 0, d), bevel=0, hide="f", tint=WHITE)
    if not front:
        leaf = (x1 - x0) / 3
        for k in range(3):
            with m.at(x0 + k * leaf + .006, -.004, z0):
                windows.shutter(m, leaf - .012, z1 - z0, WHITE, "louvre", .2, pitch=.06)
        fittings.bolts(m, [(x0 + leaf, -.04, z0 + .5)], r=.016, stuff="brass")
        return
    with m.at((x0 + x1) / 2, 0, z0):
        shutter(m, x1 - x0, z1 - z0, 1., WHITE, .2, lock=True)
    m.quads("dark", [[(x0, .09, z0), (x1, .09, z0), (x1, .09, z1), (x0, .09, z1)]])                     # what one sees between its slats
    windows.awning(m, x1 - x0 + .1, .6, .3, "#cfcbc0", "#cfcbc0", valance=.1, x=(x0 + x1) / 2, z=z1 + .1)
    for x in (x0 - .05, x1 + .05):                              # the corners of its pipe, which the part leaves open
        box(m, "zinc", (x - .016, -.596, z1 - .216), (x + .016, -.564, z1 - .184), bevel=0)
    _blue_sign(m, long / 2, .6)


def _door(m, x, w=.78, h=1.84):
    """The narrow door at the back: four panels, strap hinges, and a padlock with the key on a nail beside it."""
    a = x - w / 2
    lo = [(a - .07, 0), (a + w, 0), (a - .07, h), (a, 0), (a + w - .1, 0), (a + w / 2 - .05, .1), (a, 0), (a, .86), (a, h - .1)]
    hi = [(a, h), (a + w + .07, h), (a + w + .07, h + .09), (a + .1, h), (a + w, h), (a + w / 2 + .05, h - .1), (a + w, .16), (a + w, .96), (a + w, h)]
    out = [-.035] * 3 + [-.022] * 3 + [-.021] * 3
    blocks(m, "gloss", [(p[0], y, .2 + p[1]) for p, y in zip(lo, out)], [(p[0], 0, .2 + p[1]) for p in hi], "klrtb", "#dcdbd3", .03)
    blocks(m, "iron", [(a - .03, -.028, z) for z in (.5, 1.8)], [(a + .34, -.02, z + .035) for z in (.5, 1.8)], "klrtb", "black")
    blocks(m, "brass", [(a + w - .08, -.05, 1.14)], [(a + w - .025, -.022, 1.2)], "klrtb", "gold")
    blocks(m, "steel", [(a + w - .07, -.04, 1.2)], [(a + w - .035, -.028, 1.235)], "klrt", "silver")


def _blue_sign(m, x, z, w=.72, h=.4):
    """Navy with a yellow wave down one side, like the town's own, which it is not."""
    t = np.linspace(0, 1, 13)
    wave = lambda off: np.stack([w / 2 - .07 + off + .014 * np.sin(t * 6 * math.pi), (t - .5) * h], -1)
    with m.at(x, -.022, z, lean=.8):
        plate(m, "gloss", [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .01, back=False, tint="navy")
        a, b = wave(0), wave(.03)
        net = np.stack([np.c_[a[:, 0], 0 * t - .0125, a[:, 1]], np.c_[b[:, 0], 0 * t - .0125, b[:, 1]]], 1)
        m.grid("paint", net, np.broadcast_to((0., -1, 0), net.shape), net[..., (0, 2)], tint="yellow")
        for text, font, up, high, paint in (("TOURIST", "heavy", .1, .085, "white"), ("INFO", "heavy", -.01, .12, "white"), ("we make most of it up", "plain", -.13, .035, "yellow")):
            words = letters.lay(text, font, fit=(w * .72, high), fine=.05)
            letters.flat(m, "paint", [(paint, [[q + (-.04, up) for q in word] for word in words])], -.0125)
