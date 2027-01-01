"""The Iron Conch. Until the war the town's ice was made here; one still reads HIELO on the side, under the paint of whoever had it since. The five bays where the
carts were loaded are glazed now, and the sign is a barbell with the name hung on it.

Front at y = 10, glass x -12 to 8, the door 9 to 11.4, as in kit_waterfront.py. Those who lift outside stand at y 11.2 to 13.4, so nothing of ours is there.
In the frame of the front x runs the other way: the door is on the left.
"""
import math

import numpy as np

from parts import fittings, lamps, modern, rooftop, signs_more, steel, steel_more, street as streets, walls, yard_more
from parts.roofs import cover
from parts.wear import band, patches, stain
from pictures.signs import drawing
from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import circle, oblong
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from . import waterfront_iron as iron
from .waterfront import ENDS, solid_words, street, words

HALF, DEEP, BACK, EAVE, CROWN = 12.8, 9.75, -8.95, 5.75, 7.25          # of the walls and the vault over them
MINT, CREAM, RED, DARK, TAN = "#a9c8b8", "#efe3c4", "#b5402a", "#27313a", "#d8c9a4"
LONG = DEEP - BACK
BAYS, DOOR = [(-7.85 + 4 * k, -4.15 + 4 * k) for k in range(5)], (-11.4, -9.0)
SILL, LINTEL, ROOM = .45, 3.75, 9.2          # the glass, and how deep the hall behind it is


@model("cayo_gym_01", dirt=.9)
def gym(m, n):
    _front(m)
    _sign(m)
    _sides(m)
    _rear(m)
    _vault(m)
    _hall(m)
    _machines(m)
    _outside(m)
    _roof_things(m)


def bow(x, low=EAVE, high=CROWN, half=HALF):
    """How high the vault is at x."""
    return low + (high - low) * (1 - (x / half) ** 2)


# the front ------------------------------------------------------------------------------------------------------

def _gable(up, half=HALF + .2, inset=1.6):
    """An end wall in two outlines: what is square, and the bow over the vault on top of it."""
    line = [(x, bow(x, EAVE + up, CROWN + up)) for x in np.linspace(half - inset, inset - half, 15)]
    top = EAVE + up - .1
    return [(-half, 0), (half, 0), (half, top), (-half, top)], [(inset - half, top), (half - inset, top), *line]


def _front(m):
    holes = [(a, SILL, b, LINTEL) for a, b in BAYS] + [(DOOR[0], .05, DOOR[1], 2.75)]
    with street(m, 10):
        square, over = _gable(.55)
        walls.render(m, square, holes, tint=CREAM, age=.45), walls.render(m, over, tint=CREAM, age=.45)
        with m.along((square[1][0], .3), (square[0][0], .3)):
            panel(m, "stucco", [(26 - (x + 13), z) for x, z in over][::-1], tint=CREAM, cut=2), panel(m, "stucco", [(0, EAVE - .2), (26, EAVE - .2), (26, EAVE + .45), (0, EAVE + .45)], tint=CREAM, cut=2)
        _coping(m)
        m.quads("stucco", [[(-13, 0, EAVE + .448), (13, 0, EAVE + .448), (13, .3, EAVE + .448), (-13, .3, EAVE + .448)]], tint=CREAM)
        (e, low), (_, top) = over[1:3]                            # the two ends of the bow
        m.quads("stucco", [[(e, 0, low), (e, .3, low), (e, .3, top), (e, 0, top)], [(-e, .3, low), (-e, 0, low), (-e, 0, top), (-e, .3, top)]], tint=CREAM)
        box(m, "stucco", (-8.04, 0, SILL), (-7.849, .25, LINTEL), bevel=0, hide="k", tint=CREAM)
        for s in ENDS:
            box(m, "stucco", (s * 12.85 - .15, 0, 0), (s * 12.85 + .15, .297, EAVE + .44), bevel=0, hide="bk", tint=CREAM, cut=3)
        for a, _, b, _ in holes[:5]:
            _bay(m, a, b)
        _door(m)
        for a, b in ((-13.0, -11.6), (-8.8, -8.05), (12.05, 13.0), *[(p[1] + .2, q[0] - .2) for p, q in zip(BAYS, BAYS[1:])]):
            _pier(m, a, b)
        for a, b in ((-13.06, DOOR[0] - .15), (DOOR[1] + .15, 13.06)):
            box(m, "stone", (a, -.06, -.3), (b, 0, .3), bevel=.012, tint="#5b605f", cut=2)
        band(m, "streaks", -12.9, 12.9, EAVE + .4, .8, .6), band(m, "splash", -12.9, 12.9, .3, .5, .5, holes=holes)
        words(m, "ICE & COLD STORAGE  1931", "carved", (7.2, .34), 0, 7.2, shade_of(CREAM), -.006, "wallpaint")
        for x, w in ((-4.9, 1.8), (7.6, 1.3)):
            patches(m, "spall", x - w / 2, x + w / 2, 4.05, 4.6, .5, 0, cut=.4)


def shade_of(tint):
    return "#a89c7c" if tint == CREAM else "#6f8f80"


def _coping(m):
    """Cast caps along the top of the front, and a moulding under the bow."""
    square, over = _gable(.55)
    for line in (over[1:] + over[:1], [square[2], over[1]], [over[0], square[3]]):
        for a, b in zip(line, line[1:]):
            beam(m, "stone", (a[0], .15, a[1] + .03), (b[0], .15, b[1] + .03), .42, .1, bevel=.015, tint="#cfc3a2")
    box(m, "stucco", (-13.0, -.07, 4.02), (13.0, 0, 4.14), bevel=.02, hide="f", tint=RED)
    for s in ENDS:
        box(m, "stucco", (s * 12.2 - .8, -.06, 4.14), (s * 12.2 + .8, 0, EAVE + .1), bevel=.012, hide="fb", tint=CREAM)


def _pier(m, a, b):
    """A pilaster between two bays, striped at its foot where the carts came by."""
    box(m, "stucco", (a, -.09, .3), (b, 0, 4.02), bevel=.015, hide="fb", tint=CREAM)
    for k in range(4):
        box(m, "gloss", (a - .004, -.096, .32 + k * .22), (b + .004, 0, .43 + k * .22), bevel=0, hide="f", tint=RED)


def _bay(m, a, b):
    """Steel sashes as in an old workshop, a hopper open in some, the sill worn by elbows."""
    for x in (a - .015, b + .015):
        box(m, "stucco", (x - .015, 0, SILL), (x + .015, .27, LINTEL), bevel=0, hide="tbk", tint=CREAM)
    box(m, "stucco", (a, 0, LINTEL), (b, .27, LINTEL + .03), bevel=0, hide="lrk", tint=CREAM)
    box(m, "stone", (a - .06, -.1, SILL - .09), (b + .06, .24, SILL), bevel=.012, tint="#cfc3a2")
    with m.at(0, .235, turn=180):
        modern.sash(m, -b, SILL, -a, LINTEL, 0, "gloss", DARK, 4, .05, .06, (1.45, 2.95))
    lights = modern.sash(m, a, SILL, b, LINTEL, .12, "gloss", DARK, 4, .05, .06, (1.45, 2.95))
    for x0, z0, x1, z1 in lights:
        m.quads("glass", [[(x0, .15, z0), (x1, .15, z0), (x1, .15, z1), (x0, .15, z1)]], tint="#3c5150", fade=.16)


def _door(m):
    """Two leaves of steel and glass under a little roof, with the hours and the one rule of the house."""
    a, b = DOOR
    for x in (a, b):
        box(m, "stucco", (x - .04, .02, .05), (x + .04, .3, 2.75), bevel=0, hide="tb", tint=RED)
    m.quads("stucco", [ [(a, 0, 2.75), (a, .3, 2.75), (b, .3, 2.75), (b, 0, 2.75)]], tint=RED)
    for x0, x1 in ((a, (a + b) / 2), ((a + b) / 2, b)):
        for x in (x0, x1 - .09):
            box(m, "gloss", (x, .1, .06), (x + .09, .17, 2.75), bevel=.006, tint=RED)
        for z0, z1 in ((.06, .3), (1.0, 1.1), (2.62, 2.75)):
            box(m, "gloss", (x0 + .09, .1, z0), (x1 - .09, .17, z1), bevel=.006, tint=RED)
        for z0, z1 in ((.3, 1.0), (1.1, 2.62)):
            m.quads("glass", [[(x0 + .09, .14, z0), (x1 - .09, .14, z0), (x1 - .09, .14, z1), (x0 + .09, .14, z1)]], tint="#3c5150", fade=.2)
        iron.dumbbell(m, (a + b) / 2 + (.2 if x0 > a else -.2), .05, 1.3, 1.5, "charcoal")
        box(m, "gloss", ((x0 + x1) / 2 - .26, .1365, 1.44), ((x0 + x1) / 2 + .26, .1395, 1.6), bevel=0, tint=DARK)
        words(m, "TIRE" if x0 > a else "EMPUJE", "plain", (.4, .09), (x0 + x1) / 2, 1.52, CREAM, .135)
    box(m, "stone", (a - .15, -.5, -.3), (b + .15, .3, .05), bevel=.015, tint="#8b908c")
    box(m, "gloss", (a - .25, -1.15, 2.95), (b + .25, 0, 3.07), bevel=.02, tint=RED)
    for x in (a - .1, b + .1):
        rod(m, "steel", (x, -1.05, 3.05), (x, 0, 3.75), .014, 6, tint="charcoal")
    words(m, "5 AM · 11 PM", "plain", (1.5, .2), (a + b) / 2, 3.4, DARK, -.004)
    lamps.tube_light(m, (a + b) / 2, -.5, 2.95, 1.2, plain=True)


def _sign(m):
    """A barbell eighteen metres long, bolted to the wall, with the name threaded on it."""
    z, y = 5.2, 10.34
    with m.at(0, y, z):
        rod(m, "steel", (-11.7, 0, 0), (11.7, 0, 0), .085, 12, 6, tint="silver")
        for s in ENDS:
            at = s * 8.95
            for r, thick, paint in ((.98, .3, RED), (.98, .3, DARK), (.72, .24, "#d9a22e"), (.46, .2, CREAM)):
                with m.at(at + s * thick / 2, 0, 0):
                    _plate(m, r, thick, paint)
                at += s * (thick + .03)
            with m.at(s * 11.15, 0, 0, lean=90 * s):
                lathe(m, "chrome", [(.14, 0), (.15, .02), (.15, .12), (.1, .14)], seg=14, limit=45, tint="silver")
        for x in (-8.4, 0, 8.4):
            box(m, "iron", (x - .06, -.34, -.06), (x + .06, 0, .06), bevel=.005, hide="k", tint="charcoal"), box(m, "iron", (x - .2, -.34, -.3), (x + .2, -.31, .3), bevel=.006, tint="charcoal")
    with street(m, y + .02, 0, z):
        solid_words(m, "IRON CONCH", "slab", (16.2, 1.2), 0, .0, CREAM, RED, .22, .06, soft=.012)
    with street(m, 10):
        for x in (-5.4, 0, 5.4):
            lamps.gooseneck(m, x, -.0, 6.55, 1.1, .22, DARK, lights=x == 0)


def _plate(m, r, thick, tint):
    iron.disc(m, 0, r, thick, tint, 30, .24)


# the rest of the walls ------------------------------------------------------------------------------------------

def _sides(m):
    """Mint plaster over block: HIELO fading out of the one towards the plaza, a crab at its exercise on the other."""
    for s in ENDS:
        a, b = ((HALF, BACK), (HALF, DEEP)) if s > 0 else ((-HALF, DEEP), (-HALF, BACK))
        with m.along(a, b):
            wall = [(0, 0), (LONG, 0), (LONG, EAVE), (0, EAVE)]
            high = [(x, 4.1, x + 1.6, 4.9) for x in (1.2, 4.4, 15.2)]
            walls.render(m, wall, high, tint=MINT, age=.6)
            for x0, z0, x1, z1 in high:
                modern.sash(m, x0, z0, x1, z1, .05, "gloss", DARK, 4, .04, .05)
                _reveal(m, x0, x1, z0, z1, .14, MINT)
                box(m, "stone", (x0 - .05, -.05, z0 - .07), (x1 + .05, .1, z0), bevel=.008, hide="f", tint="#cfc3a2")
                m.quads("plastic", [[(x0 - .15, .13, z0 - .15), (x1 + .15, .13, z0 - .15), (x1 + .15, .13, z1 + .15), (x0 - .15, .13, z1 + .15)]], tint="#22302f")
            box(m, "stone", (0, -.05, -.3), (LONG, 0, .3), bevel=.01, hide="f", tint="#5b605f", cut=2)
            band(m, "streaks", 0, LONG, EAVE, .9, .7, y=-.0, holes=high), band(m, "splash", 0, LONG, .3, .6, .6)
            for x in np.linspace(.2, LONG - .2, 6)[[0, 1, 4, 5]]:
                box(m, "stucco", (x - .2, -.08, .3), (x + .2, 0, EAVE), bevel=.012, hide="fb", tint=MINT, cut=1.5)
            (_ghost if s > 0 else _crab)(m)


def _reveal(m, x0, x1, z0, z1, deep, tint):
    """The sides and the head of a hole in the wall, as thick as the wall is."""
    m.quads("stucco", [[(x0, 0, z1), (x0, 0, z0), (x0, deep, z0), (x0, deep, z1)], [(x1, 0, z0), (x1, 0, z1), (x1, deep, z1), (x1, deep, z0)], [(x0, 0, z1), (x0, deep, z1), (x1, deep, z1), (x1, 0, z1)]], tint=tint)


def _ghost(m):
    """What the ice house had painted on its side, most of it gone."""
    m.under = "chips"
    layers = [("#2f5d7c", moved(lay("HIELO", "block", fit=(6.6, 1.7), fine=.03), 9.35, 2.5)), ("#a3492f", moved(lay("PURO · CRISTALINO · A DOMICILIO", "plain", fit=(6.9, .3), fine=.05), 9.35, 1.35))]
    signs_more._on_render(m, layers, 0, 0, .8, 0)
    fittings.downpipe(m, 2.5, 0, .1, EAVE - .1, .05), fittings.downpipe(m, 16.2, 0, .1, EAVE - .1, .05)
    stain(m, "drip", 13.2, 4.0, .6, 1.1, .6)


def _crab(m):
    """The mural the members paid for: a crab, and over it far more weight than it ought to lift."""
    signs_more.mural(m, "crab", 9.35, 1.95, 3.3, .9)
    bar = [("#39434b", [[oblong(6.6, .12, 9.35, 3.72)]])]
    for s in ENDS:
        at = 9.35 + s * 2.15
        for w, h, paint in ((.34, 1.9, RED), (.34, 1.9, "#d9a22e"), (.28, 1.3, "#2f5d7c")):
            bar.append((paint, [[oblong(w, h, at + s * w / 2, 3.72)]]))
            at += s * (w + .06)
    flat(m, "wallpaint", bar, -.007, fade=.95)
    words(m, "MÁS ABAJO", "marker", (2.6, .36), 9.35, .75, "#39434b", -.007, "wallpaint")
    fittings.downpipe(m, 2.5, 0, .1, EAVE - .1, .05), fittings.downpipe(m, 16.2, 0, .1, EAVE - .1, .05)


def _rear(m):
    """The dock where the ice came out, its doors, and what nobody has taken to the dump."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        square, over = _gable(.0, HALF, .5)
        holes = [(15.2, .9, 18.8, 4.0), (21.2, .9, 22.2, 3.0)]
        with m.at(HALF):
            walls.render(m, over, tint=MINT, age=.75)
        splash = m.piles["atlas_grime"].p[-2]          # no ground lies under a gable: the splash along its foot stays below the bow
        splash[:, 2] = np.minimum(splash[:, 2], EAVE + .1)
        walls.render(m, [(x + HALF, z) for x, z in square], holes, tint=MINT, age=.75)
        _reveal(m, 15.2, 18.8, .9, 4.0, .14, MINT)
        m.quads("iron", [[(15.2, .14, .9), (18.8, .14, .9), (18.8, .14, 4.0), (15.2, .14, 4.0)]], tint="#1b1f20")
        _goal(m, 9.7)
        steel_more.roller(m, 17.0, .9, 3.6, 3.1, tint="#9aa6a4", age=.8, plain=True)
        for s in ENDS:
            box(m, "iron", (17 + s * 1.885 - .015, -.05, .9), (17 + s * 1.885 + .015, 0, 4.0), bevel=0, hide="fb", tint="#9aa6a4")
        box(m, "steel", (21.2, -.06, .9), (22.2, .06, .925), bevel=0, hide="b", tint="silver")
        steel_more.steel_door(m, 21.7, .9, 1.0, 2.1, tint=RED, sign=False, age=.7)
        box(m, "concrete", (14.4, -1.5, -.3), (23.0, 0, .9), bevel=.02, hide="f", tint="#a8a79f", cut=1.5)
        for x in (15.0, 17.0, 19.0):
            yard = [(x - .18, .25), (x + .18, .25), (x + .18, .8), (x - .18, .8)]
            plate(m, "rubber", yard, .1, y=-1.6, back=False)
        for k in range(4):
            box(m, "concrete", (23.0 + k * .32, -1.3, -.3), (23.32 + k * .32, -.2, .9 - (k + 1) * .18), bevel=.01, hide="fl", tint="#a8a79f")
        fittings.pipe_rail(m, ((19.4, -1.42, .9), (23.0, -1.42, .9)), 1.0, gap=1.2, tint="#d9a22e", seg=6)
        band(m, "streaks", 0, 2 * HALF, EAVE - .14, 1.1, .7, holes=holes), band(m, "splash", 0, 14.3, 0, .6, .7)
        for x, z in ((2.6, 3.4), (5.0, 3.4)):
            rooftop.split(m, x, z)
        words(m, "FÁBRICA DE HIELO", "block", (5.6, .6), 8.4, 4.7, "#7d9a8d", -.006, "wallpaint")
        fittings.meter(m, 11.6, 0, 1.6, top=5.2, plain=True, head=False)
        lamps.bulkhead(m, 20.0, 0, 3.3, plain=True)
        for x, n in ((.9, 5), (1.7, 3)):
            yard_more.tyres(m, n, x, -.5, 0)
        streets.wheelie_bin(m, 12.8, -.55, 0, 0, "#3b4f5a"), streets.wheelie_bin(m, 13.5, -.5, 0, 0, "#3b5a46")
    with m.at(-7.6, BACK - 1.3, 0, turn=80):
        iron.bench(m, 0, 0, 0, "#6b2b25", 40)
    yard_more.pallets(m, 3, -9.2, BACK - .9, 0, 4)


def _goal(m, x):
    """Two posts and a bar painted on the wall by the children of those who train, and where the ball has hit it."""
    for paint, off in (("#8a9a8c", .03), ("#f2eddc", 0)):
        flat(m, "wallpaint", [(paint, [[oblong(.1, 1.9, x + s * 1.35 + off, .98)] for s in ENDS] + [[oblong(2.8, .1, x + off, 1.97)]])], -.005 - .001 * (off == 0), fade=.88)
    marks = [(u, v, m.rnd(.1, .13)) for u, v in ((-.9, 1.5), (-.4, .6), (.2, 1.2), (.7, .5), (.95, 1.65), (.5, 1.0), (-.1, 1.7), (1.9, 1.3), (-1.9, 1.9), (.1, 2.4))]
    flat(m, "wallpaint", [("#6c7a6e", [[circle(r, 9, x + u, v)] for u, v, r in marks])], -.007, fade=.55)
    with m.at(x + 1.9, -1.0, .11):
        t = np.linspace(-math.pi / 2, math.pi / 2, 7)
        lathe(m, "plastic", list(zip(.11 * np.cos(t), .11 * np.sin(t))), seg=10, limit=70, tint="#e6dcc2")


# the roof -------------------------------------------------------------------------------------------------------

def _vault(m):
    """Sheets bent over bowstring trusses, three times patched."""
    xs = np.linspace(HALF + .25, 0, 6)
    for s in ENDS:
        for k, (a, b) in enumerate(zip(xs, xs[1:])):
            za, zb = bow(a) + .02, bow(b) + .02
            p, q = (BACK - .2, DEEP + .12) if s > 0 else (DEEP + .12, BACK - .2)
            quad = [(s * a, p, za), (s * a, q, za), (s * b, q, zb), (s * b, p, zb)]
            cover(m, "corrugated", quad, "#b9bdb6", age=.5 + .12 * ((k * 2 + (s > 0)) % 3), plain=True)
            m.quads("ply", [[(x, y, z - .03) for x, y, z in quad[::-1]], [(s * a, y, za + d) for y, d in ((p, -.03), (q, -.03), (q, .006), (p, .006))]][k * 2:], tint="#6f6a5c")
        box(m, "zinc", (s * HALF - .0 if s > 0 else s * HALF - .3, BACK - .2, EAVE - .15), (s * HALF + .3 if s > 0 else s * HALF, DEEP, EAVE - .03), bevel=.01, tint="silver", cut=3)


def _barge(m):
    """A board under the ends of the sheets at the back."""
    line = [(x, bow(x) - .06) for x in np.linspace(-HALF - .2, HALF + .2, 15)]
    for (a, za), (b, zb) in zip(line, line[1:]):
        beam(m, "gloss", (a, BACK - .12, za), (b, BACK - .12, zb), .2, .14, bevel=.006, tint="#7d9a8d")


def _roof_things(m):
    _barge(m)
    for y in (-6.5, -1.5, 3.5):
        with m.at(0, y, CROWN + .02):
            rooftop.turbine(m, .3, plain=True)
    for x, y in ((6.2, -5.0), (-6.2, -5.0)):
        with m.at(x, y, bow(x) + .1):
            for s in ENDS:
                beam(m, "iron", (s * .7, -.8, -.25), (s * .7, .8, -.25), .1, .5, bevel=0, tint="charcoal")
            box(m, "zinc", (-1.5, -1.1, -.03), (1.5, 1.1, -.002), bevel=.006, tint="grey")
            rooftop.packaged(m, 1.9, 1.3, 1.0)


# inside ---------------------------------------------------------------------------------------------------------

def _hall(m):
    """One long room: rubber floor, whitewashed block, mirrors, the old trusses, and lamps."""
    near, far = 9.72, 9.72 - ROOM
    a, b = -12.5, 12.5
    floor(m, "rubber", [(b, far), (b, near), (a, near), (a, far)], .05, tint="#3b3d40", cut=2)
    floor(m, "ply", [(4.3, far + .1), (4.3, near - 2.9), (-1.9, near - 2.9), (-1.9, far + .1)], .056, tint="#b98b58", cut=2)
    near += .2
    for p, q in (((b, near), (b, far)), ((b, far), (a, far)), ((a, far), (a, near))):
        with m.along(p, q):
            long = math.dist(p, q)
            panel(m, "block", [(0, .05), (long, .05), (long, 1.2), (0, 1.2)], tint=RED, cut=2), panel(m, "block", [(0, 1.2), (long, 1.2), (long, 5.3), (0, 5.3)], tint="#e6dfcd", cut=2)
    for s in ENDS:
        box(m, "stucco", (min(s * 12.52, s * 12.9), 9.6, .1), (max(s * 12.52, s * 12.9), 9.93, 5.2), bevel=0)
    with street(m, 9.74):
        back = [(-12.5, .05), (12.5, .05), (12.5, 5.3), (-12.5, 5.3)]
        panel(m, "stucco", back, [(p, SILL, q, LINTEL) for p, q in BAYS] + [(DOOR[0], .05, DOOR[1], 2.75)], flip=True, tint="#d9d2bf", cut=2)
    near -= .2
    m.quads("ply", [[(a, near, 5.1), (a, far, 5.1), (b, far, 5.1), (b, near, 5.1)][::-1]], tint="#4a4038")
    for x in (-8, -4, 0, 4, 8):
        steel.truss(m, (x, far, 5.05), (x, near, 5.05), .7, 7, bars="box", tint=DARK, plates=False)
    for x in (-10, -6, -2, 2, 6, 10):
        for y in (3.0, 7.0):
            lamps.tube_light(m, x, y, 4.5, 1.5, 90, plain=True, lights=y == 7.0)
    with street(m, far + .02):
        for k in range(6):
            x = -5.0 + k * 1.95
            box(m, "chrome", (x, -.03, .55), (x + 1.9, 0, 2.65), bevel=.006, hide="f", tint="#9fb4ba")
        words(m, "EL MAR NO DESCANSA", "heavy", (9.6, .8), .8, 3.5, RED, -.004)


def _machines(m):
    """From the street, left to right: the ring and its bags, the racks, benches before the mirrors, and the row that looks out at the sea."""
    far = 9.72 - ROOM
    iron.ring(m, 5.4, 6.2, 4.6, .05)
    for x, y, tint, sway in ((1.9, 7.2, "#8e2230", 3), (1.3, 5.4, "#26282c", -2), (8.9, 4.2, "#8e2230", 0)):
        iron.bag(m, x, y, 4.35, 1.3, tint, sway)
    for k, (x, y) in enumerate(((-1.0, 7.0), (-3.8, 7.0), (-9.6, 4.2))):
        iron.rack(m, x, y, 0, "#d9682b", (("red", "royal"), ("red", "red", "yellow"), ("royal", "charcoal"))[k], .05)
    iron.dumbbells(m, -6.4, .8, far + .6, .05)
    for x, up, turn in ((-5.6, 0, 8), (-3.6, 35, -5), (-1.4, 0, 3)):
        iron.bench(m, x, 2.1, turn, "#b23a2c", up, .05)
        for s in ENDS:
            iron.dumbbell(m, x + s * .34, 2.5, .13, 1.2, "charcoal", m.rnd(0, 180))
    for x in (-5.9, -7.1, -8.3):
        iron.treadmill(m, x, 8.3, 0, z=.05)
    for x in (-9.4, -10.5, -11.6):
        iron.bike(m, x, 8.3, 0, z=.05)
    _small_things(m, far)


def _small_things(m, far):
    """Bells, balls, the lockers, and the desk by the door with its jars of powder."""
    for k in range(7):
        iron.kettlebell(m, 3.6 - k * .33, 9.0, .05, ("red", "gold", "royal", "charcoal")[k % 4], 1.3 - k * .08)
    for k, paint in enumerate(("#d9a22e", "#2e6a8e", "#b23a2c")):
        lathe(m, "rubber", [(0, 0), (.12, .03), (.17, .14), (.12, .27), (0, .31)], -11.9, 3.0 + k * .45, .05, 12, limit=70, tint=paint)
    box(m, "gloss", (9.0, far + .1, .05), (12.3, far + .7, 1.95), bevel=.01, tint="#2e6a8e")
    for k in range(1, 8):
        box(m, "iron", (9.0 + k * .41, far + .7, .1), (9.02 + k * .41, far + .706, 1.9), bevel=0, hide="k", tint="#173b52")
    box(m, "varnish", (9.3, 5.6, .05), (11.9, 6.3, 1.12), bevel=.015), box(m, "terrazzo", (9.2, 5.5, 1.12), (12.0, 6.4, 1.17), bevel=.01)
    with m.at(10.6, 5.95, 1.17):
        flat_ = [(x, 0) for x in (-.9, -.6, .8)]
        for (x, y), paint in zip(flat_, ("#b23a2c", "#efe6cf", "#d9a22e")):
            lathe(m, "gloss", [(.08, 0), (.09, .02), (.09, .24), (.06, .28), (0, .28)], x, y, 0, 10, limit=45, tint=paint)


# outside --------------------------------------------------------------------------------------------------------

def _outside(m):
    """Against the front only, for the lifters need the pavement: chalk, tyres, two bells that hold the door."""
    yard_more.tyres(m, 3, -12.5, 10.55, 0, .46, .26)
    with street(m, 10):
        signs_more.chalkboard(m, (("HOY", "butter"), ("piernas", "chalk"), ("mañana", "butter"), ("más piernas", "chalk")), -8.42, 1.9, .62, .95)
        signs_more.notice(m, "open", -12.3, 1.9, .42)
    iron.kettlebell(m, 8.45, 10.35, .0, "charcoal", 1.5), iron.kettlebell(m, 8.05, 10.3, .0, "red", 1.2)
