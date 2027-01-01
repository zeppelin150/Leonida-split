"""The hatch of a fry shack and the kitchen you look into: a shelf to lean on, a flap held open, and along the back wall whatever that cook has.

Everything here is drawn about the middle of the hatch's foot, in its wall's frame: x along, out is -y, and the top of the counter is z = 0.
"""
import math
from types import SimpleNamespace

import numpy as np

from parts import rooms, walls, windows
from shop.colour import shade
from shop.solids import beam, box, lathe, panel, rod, tube

REACH, DEEP, LOW, HIGH = .36, 1.9, -1., 1.62          # how much wider than its hatch the kitchen is on each side; how deep; its floor and its ceiling
OUT = (0, -1, 0)
GLASS, TINS = ("#3d2410", "#3d2410", "#23402a", "#c8d0c8", "#7a1f16", "#d08a2a", "#e9e1c8"), ("red", "mustard", "royal", "green", "chalk", "orange", "teal")


def hatch(m, w, h, back=(), wall="haint", dado=None, trim="white", top=("varnish", None), out=.56, legs="brace", leg=None, flap=None, lamps=(), goods=(), high=HIGH):
    """A serving hatch and its kitchen. back is what stands along the far wall as (function, from, to, its words); lamps are functions that hang a light;
    flap draws whatever keeps the sun off; goods draw what stands on the counter; legs: brace, post or none; high is the ceiling, for a low roof."""
    windows.casing(m, SimpleNamespace(w=w, h=h, wide=.09, trim=trim, hood=None), sill=False)
    with m.at(0, -.027):                                                   # the hole lined from before its boards to behind the plaster, a hair under their edge
        walls.reveals(m, [(-w / 2, 0, w / 2, h - .0015)], .131, "gloss", trim, "lrt")
    _room(m, w / 2 + REACH, wall, dado, high)
    panel(m, "smooth", [(-w / 2 - REACH, LOW), (w / 2 + REACH, LOW), (w / 2 + REACH, high), (-w / 2 - REACH, high)], [(-w / 2, 0, w / 2, h)], .1, 9., flip=True, tint=shade(wall, .7))
    _shelf(m, w, top, out, legs, leg or trim)
    with m.at(0, DEEP):
        for what, a, b, *words in back:
            what(m, a, b, **(words[0] if words else {}))
    for draw in (flap, *lamps, *goods):
        if draw:
            draw(m)


def _room(m, half, wall, dado, high):
    """Three walls, a floor and a ceiling, darker the further they are from the light."""
    a, b, y, rows = -half, half, .1, [(LOW, .1, dado or shade(wall, .7)), (.1, high, wall)]
    for z0, z1, tint in rows:
        m.quads("smooth", [[(a, DEEP, z0), (b, DEEP, z0), (b, DEEP, z1), (a, DEEP, z1)], [(a, y, z0), (a, DEEP, z0), (a, DEEP, z1), (a, y, z1)],
                           [(b, DEEP, z0), (b, y, z0), (b, y, z1), (b, DEEP, z1)]], tint=tint)
    m.quads("ply", [[(a, y, high), (a, DEEP, high), (b, DEEP, high), (b, y, high)]], tint=shade(wall, .8))
    m.quads("concrete", [[(a, y, LOW + .004), (b, y, LOW + .004), (b, DEEP, LOW + .004), (a, DEEP, LOW + .004)]], tint="grey")
    for x in np.linspace(a + .5, b - .5, 4):
        beam(m, "bare", (x, y, high - .05), (x, DEEP, high - .05), .05, .1, bevel=0, hide="t", tint="tan")


def _shelf(m, w, top, out, legs, tint):
    """The counter: a thick board inside and out, worn pale along its edge, and what carries it."""
    stuff, paint = top
    box(m, stuff, (-w / 2 - .09, -out, -.05), (w / 2 + .09, -.028, .004), bevel=.012, cut=1.1, tint=paint)
    box(m, stuff, (-w / 2, -.04, -.052), (w / 2, .42, .002), bevel=.004, cut=1.5, hide="lr", tint=paint)
    for x in np.linspace(-w / 2 + .1, w / 2 - .1, 4) if legs != "none" else ():
        if legs == "brace":
            beam(m, "gloss", (x, -.03, -.5), (x, -out + .05, -.025), .06, .06, bevel=.005, end="none", tint=tint)
            beam(m, "gloss", (x, -.025, -.56), (x, -.025, -.05), .07, .045, up=OUT, bevel=.004, tint=tint)
        else:
            beam(m, "gloss", (x, -out + .06, LOW), (x, -out + .06, -.05), .07, .07, up=OUT, bevel=.006, end="none", tint=tint)


# flaps --------------------------------------------------------------------------------------------------------

def raised(m, w, h, up, draw, props="stick", n=3):
    """Something hinged along the head of the hatch and held up `up` degrees: draw(m) draws it hanging shut, its outside to -y, its top at 0.
    props: stick, from the shelf's outer edge; chain, from the wall above; none."""
    with m.at(0, -.05, h + .05, tip=-up):
        draw(m)
    a = math.radians(up)
    reach = np.array([-.05 - math.sin(a) * (h - .12), h + .03 - math.cos(a) * (h - .12)])
    for x in np.linspace(-w / 2 + .12, w / 2 - .12, n):
        if props == "stick":
            beam(m, "bare", (x, -.05, h * .2), (x + m.rnd(-.03, .03), *reach), .032, .032, bevel=.003, tint="tan", vary=.1)
        elif props == "chain":
            rod(m, "zinc", (x, -.02, h + .95), (x, *reach), .008, 5, end="none", tint="silver")


def boarded(w, h, paint, under="cream", age=.5, wide=.2):
    """A flap of upright boards, painted as paint(place from its left) says, with battens across its inside."""
    def draw(m):
        n = round(w / wide)
        for k in range(n):
            a, b = (-w / 2 + w * (k + e) / n for e in (.012, .988))
            box(m, "paint", (a, -.02 - m.rnd(0, .003), -h - m.rnd(0, .012)), (b, 0, 0), bevel=0, tint=paint((a + b) / 2 + w / 2), vary=.07)
            if m.chance(age):
                m.quads("chips", [[(a, -.0245, -h), (b, -.0245, -h), (b, -.0245, 0), (a, -.0245, 0)]], np.array([(0, 0), (0, b - a), (h, b - a), (h, 0)]) + m.dice.uniform(0, 5, 2),
                        fade=np.clip(m.dice.uniform(.46, .7, 4), 0, 1))
        m.quads("dark", [[(-w / 2, .001, -h), (w / 2, .001, -h), (w / 2, .001, 0), (-w / 2, .001, 0)]], tint=(.1, .09, .08))          # in the joints
        panel(m, "paint", [(-w / 2, -h), (w / 2, -h), (w / 2, 0), (-w / 2, 0)], y=.002, flip=True, upright=True, tint=under)
        for z in (-h + .1, -h / 2, -.1):
            beam(m, "paint", (-w / 2 + .03, .014, z), (w / 2 - .03, .014, z), .09, .024, up=(0, 1, 0), bevel=.003, tint=under, vary=.05)
    return draw


# along the back wall: each from x0 to x1, standing out towards -y ---------------------------------------------

def bottles(m, x0, x1, y, z, high=.27, tints=GLASS, gaps=.12, labels=True):
    """Bottles side by side, each with its label. 60 triangles each, 36 without one."""
    x = x0
    while x < x1 - .07:
        r, h = m.rnd(.034, .043), high * m.rnd(.8, 1.05)
        if not m.chance(gaps):
            at = x + r, y + m.rnd(-.02, .02), z
            lathe(m, "plastic", [(r, 0), (r, h * .55), (r * .34, h * .74), (r * .34, h), (0, h)], *at, 6, limit=60, tint=m.pick(tints))
            if labels:
                lathe(m, "smooth", [(r * 1.06, h * .16), (r * 1.06, h * .44)], *at, 6, limit=60, tint=m.pick(TINS))
        x += 2 * r + m.rnd(.01, .035)


def tins(m, x0, x1, y, z, high=.26, gaps=.1):
    """Tins, packets and boxes with their labels."""
    x = x0
    while x < x1 - .1:
        w, h = m.rnd(.09, .2), high * m.rnd(.5, 1.)
        if not m.chance(gaps):
            box(m, "smooth", (x, y - .09, z), (x + w, y + .08, z + h), bevel=0, hide="bf", tint=m.pick(TINS), vary=.1)
            m.quads("smooth", [[(x + w * .14, y - .093, z + h * .3), (x + w * .86, y - .093, z + h * .3), (x + w * .86, y - .093, z + h * .74), (x + w * .14, y - .093, z + h * .74)]], tint="chalk", vary=.1)
        x += w + m.rnd(.005, .05)


def plates(m, x0, x1, y, z, high=.2, gaps=0.):
    """Piles of enamel plates and bowls."""
    for x in np.arange(x0 + .13, x1 - .1, .27):
        h = high * m.rnd(.4, 1.)
        lathe(m, "smooth", [(.08, 0), (.12, .015), (.12, h), (.1, h), (0, h - .02)], x, y, z, 9, limit=60, tint=m.pick(("white", "haint", "butter")))


def shelf(m, x0, x1, rows=(bottles, tins, bottles), low=.05, high=1.35, deep=.24, stuff="ply", tint=None):
    """Boards on brackets along the wall with what the kitchen needs on them."""
    step = (high - low) / len(rows)
    for k, what in enumerate(rows):
        z = low + k * step
        box(m, stuff, (x0, -deep, z - .025), (x1, -.005, z), bevel=.004, hide="f", tint=tint)
        for x in (x0 + .08, x1 - .1):
            box(m, stuff, (x, -deep + .03, z - .14), (x + .025, -.005, z - .026), bevel=0, hide="ft", tint=tint)
        what(m, x0 + .03, x1 - .02, -deep / 2, z + .001, min(step - .08, .29))


def fryer(m, x0, x1, hood="silver", baskets=2, high=HIGH):
    """Two basins of hot oil, their baskets hung up to drip, a steel wall behind them and a hood above."""
    m.quads("tiles", [[(x0, -.006, LOW), (x1, -.006, LOW), (x1, -.006, 1.), (x0, -.006, 1.)]], tint="white")
    wide = (x1 - x0) / baskets
    for k in range(baskets):
        a = x0 + k * wide
        box(m, "steel", (a + .015, -.66, LOW), (a + wide - .015, -.02, -.16), bevel=.012, hide="bf", tint="silver")
        box(m, "steel", (a + .015, -.1, -.16), (a + wide - .015, -.02, .2), bevel=.008, hide="bf", tint="silver")
        m.quads("glass", [[(a + .07, -.6, -.155), (a + wide - .07, -.6, -.155), (a + wide - .07, -.15, -.155), (a + .07, -.15, -.155)]], tint="#6b3d10")
        _basket(m, a + wide / 2, -.16 - .1 * (k % 2), .03, wide * .6, k % 2)
        rod(m, "plastic", (a + wide * .3, -.665, -.36), (a + wide * .3, -.69, -.36), .025, 8, tint="red")
    _hood(m, x0 - .06, x1 + .06, hood, high)


def _basket(m, x, y, z, w, full):
    """A wire basket on a long handle; a full one is heaped with fritters."""
    for lo, hi in (((x - w / 2, y - .3), (x - w / 2 + .008, y)), ((x + w / 2 - .008, y - .3), (x + w / 2, y)), ((x - w / 2, y - .3), (x + w / 2, y - .292))):
        box(m, "steel", (*lo, z), (*hi, z + .13), bevel=0, tint="#7d7a70")
    rod(m, "chrome", (x, y - .3, z + .12), (x, y - .58, z + .2), .008, 5, end="none", tint="silver")
    rod(m, "plastic", (x, y - .52, z + .182), (x, y - .66, z + .222), .016, 6, tint="black")
    for _ in range(9 if full else 0):
        fritter(m, x + m.rnd(-.4, .4) * w, y - m.rnd(.05, .26), z + .1 + m.rnd(0, .04), .035)


def fritter(m, x, y, z, r=.024):
    """A ball of conch batter, fried brown. 20 triangles."""
    lathe(m, "smooth", [(r * .75, 0), (r, r * .55), (r * .6, r * 1.2), (0, r * 1.3)], x, y, z, 5, limit=100, tint=m.pick(("#b06a22", "#9a5519", "#c07f33")))


def _hood(m, x0, x1, tint, high, deep=.72):
    """A steel hood with a lit tube under its lip."""
    z = high - .64
    top, a, b, low, in0, in1, out = z + .42, x0 + .18, x1 - .18, z + .081, x0 + .003, x1 - .003, .003 - deep          # its slopes start inside the lip
    box(m, "steel", (x0, -deep, z), (x1, -.004, z + .09), bevel=.006, hide="f", tint=tint)
    m.quads("steel", [[(in0, out, low), (in1, out, low), (b, -.3, top), (a, -.3, top)], [(in0, 0, low), (in0, out, low), (a, -.3, top), (a, 0, top)], [(in1, out, low), (in1, 0, low), (b, 0, top), (b, -.3, top)]], tint=tint)
    box(m, "steel", (a, -.3, top), (b, -.004, high), bevel=0, hide="fbt", tint=tint)
    rod(m, "lamp", (x0 + .12, -deep + .1, z - .02), (x1 - .12, -deep + .1, z - .02), .016, 6, tint="white")


def fridge(m, x0, x1, tint="white", lit=False):
    """An old fridge with round shoulders and things stuck to its door; lit has a glass door and rows of cold bottles."""
    if lit:
        box(m, "gloss", (x0, -.58, LOW), (x1, -.02, 1.2), bevel=.02, hide="bf", tint=tint)
        m.quads("lamp", [[(x0 + .05, -.583, -.75), (x1 - .05, -.583, -.75), (x1 - .05, -.583, .9), (x0 + .05, -.583, .9)]], tint="#cfe4ea")
        for z in (-.34, .0, .34, .66):
            bottles(m, x0 + .07, x1 - .05, -.62, z, .24, ("#3d2410", "#23402a", "#d08a2a", "#b03a2a"), .05, False)
            box(m, "chrome", (x0 + .05, -.68, z - .012), (x1 - .05, -.58, z), bevel=0, hide="f", tint="silver")
        m.quads("smooth", [[(x0 + .05, -.584, .94), (x1 - .05, -.584, .94), (x1 - .05, -.584, 1.15), (x0 + .05, -.584, 1.15)]], tint="red")
        return
    for a, b in ((LOW + .06, .22), (.235, .74)):
        box(m, "gloss", (x0, -.62, a), (x1, -.02, b), bevel=.035, hide="bf", tint=tint)
        rod(m, "chrome", (x1 - .07, -.65, b - .3), (x1 - .07, -.65, b - .1), .014, 6, tint="silver")
    for _ in range(5):
        x, z = m.rnd(x0 + .08, x1 - .2), m.rnd(-.3, .6)
        rooms.sheet(m, "smooth", x, x + m.rnd(.06, .13), z, z + m.rnd(.06, .14), -.624, m.pick(("butter", "chalk", "pink", "aqua")))
    tins(m, x0 + .05, x1 - .05, -.3, .745, .3)


def pans(m, x0, x1, z=1.15):
    """A rail with what the cook uses hanging from it: pans, a ladle, a string of onions."""
    rod(m, "chrome", (x0, -.06, z), (x1, -.06, z), .01, 6, tint="silver")
    for k, x in enumerate(np.arange(x0 + .14, x1 - .1, .27)):
        r = (.13, .1, .115)[k % 3]
        if k % 4 == 3:
            for j in range(6):
                lathe(m, "smooth", [(0, -.045), (.04, -.01), (.03, .025), (0, .045)], x + .025 * (-1) ** j, -.06, z - .1 - j * .055, 6, limit=100, tint=("#c98f4a", "#a8543e")[j % 2])
            continue
        rod(m, "iron", (x, -.05, z), (x, -.05, z - .17), .009, 5, end="none", tint="charcoal")
        with m.at(x, -.02, z - .17 - r, tip=90):
            lathe(m, "iron" if k % 2 else "chrome", [(0, .02), (r * .9, .02), (r, .05), (r * .97, .05), (r * .86, .028), (0, .028)], 0, 0, 0, 12, tint="charcoal" if k % 2 else "silver")


def chalk(m, x0, x1, low=.2, high=1.3):
    """A blackboard nobody can read from here."""
    rooms.menu(m, x0, -.006, low, x1 - x0, high - low)


def doorway(m, x0, x1, paint=("red", "butter", "teal")):
    """The way to the back, with strings of beads across it and daylight behind them."""
    m.quads("lamp", [[(x0, -.005, LOW), (x1, -.005, LOW), (x1, -.005, 1.1), (x0, -.005, 1.1)]], tint="#8fa08a")
    for x in (x0 - .03, x1 + .03):
        beam(m, "paint", (x, -.02, LOW), (x, -.02, 1.16), .07, .04, up=OUT, bevel=.004, end="none", tint="white")
    beam(m, "paint", (x0 - .06, -.02, 1.15), (x1 + .06, -.02, 1.15), .09, .04, up=OUT, bevel=.004, tint="white")
    beads(m, x0, x1, 1.1, 1.9, paint, -.04)


def beads(m, x0, x1, top, long, paint=("red", "butter", "teal"), y=0., gap=.06):
    """A curtain of beads on strings, some tied back by people going through."""
    for k, x in enumerate(np.arange(x0 + gap / 2, x1, gap)):
        slip = m.rnd(-.02, .02)
        tube(m, "plastic", [(x, y, top), (x + slip * .4, y, top - long * .5), (x + slip, y + m.rnd(-.02, .02), top - long * m.rnd(.93, 1.))], .009, 4, end="none", tint=paint[(k // 2) % len(paint)], vary=.1)


# light --------------------------------------------------------------------------------------------------------

def pendants(*xs, y=.5, z=1.02, r=.15, tint="red", drop=.45):
    """Tin lamps over the counter, lit."""
    def draw(m):
        for x in xs:
            rooms.pendant(m, x, y, z, drop, r, tint, seg=12)
    return draw


def bare(x=0., y=.6, z=1.1):
    """One bulb on a wire."""
    def draw(m):
        rod(m, "plastic", (x, y, z + .1), (x + .02, y, HIGH), .005, 4, end="none", tint="charcoal")
        lathe(m, "plastic", [(.016, .05), (.02, .07), (.012, .12)], x, y, z, 7, tint="charcoal")
        lathe(m, "lamp", [(0, -.035), (.026, -.02), (.032, .005), (.016, .05)], x, y, z, 8, limit=90, tint="#ffe2ad")
    return draw


def tubes(*xs, y=.7, z=1.5, long=1.1):
    """Fluorescent tubes under the ceiling."""
    def draw(m):
        for x in xs:
            box(m, "gloss", (x - long / 2 - .04, y - .05, z + .03), (x + long / 2 + .04, y + .05, z + .08), bevel=.004, tint="white")
            rod(m, "lamp", (x - long / 2, y, z), (x + long / 2, y, z), .018, 6, tint="white")
    return draw
