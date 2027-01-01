"""The yard beside the Old Coast Guard Offices: brick underfoot, young palms against the buttresses, the pink stand that sells conch fritters, and what it hides behind a fence;
then the strip behind the hall where the market keeps its rubbish."""
import math

import numpy as np

from parts import rooftop, walls
from parts.fittings import gas_bottles, string_lights
from parts.furniture import picnic_table, umbrella
from parts.gardens import litter, weeds
from parts.plants import hedge
from parts.props import floats, prop, trap
from parts.shopfront import hatch
from parts.signs_more import notice, sandwich
from parts.wear import band, stain
from parts.windows import awning
from parts.yard_more import kerb, oil, pallets
from shop import letters
from shop.solids import beam, box, floor, rod

from .lm_brick_guard_palms import conch, youngpalm
from .lm_brick_guard_plan import DEEP, IRON, XL, XR, YARD, YB, YF
from .lm_brick_guard_skin import paved

W, D, H = 3.3, 2.5, 2.5                                      # the stand
PINK, ROSE = "#ef9d9c", "#d8586c"


def yard(m):
    paved(m, XR - .1, YB - 1.1, YARD, 5.9, .05, lambda x, y: .85 - np.abs(x - 10.4 + .1 * y) / 1.1)          # from the gate behind to the street
    floor(m, "cement", [(XR - .05, -.55), (10.75, .55), (10.75, 1.1), (XR - .05, .1)], .056, cut=.8, tint="#a9a396")          # where the stand got its water from
    kerb(m, [(YARD, YB - 1.1), (YARD, 6.0), (XR + .7, 6.0)], .12, .16)
    for k, (high, lean) in enumerate(((3.1, .2), (2.7, -.15), (3.3, .25))):
        with m.at(XR + 1.25, YB + DEEP / 4 * (k + 1), .05, turn=m.rnd(-30, 30)):
            youngpalm(m, high, lean)
    with m.at(12.35, 2.9, .05):
        stand(m)
    for x, y, turn, tints in ((9.5, 4.2, 8, ("#e6a3a0", "white")), (9.75, .9, -6, ("teal", "white"))):
        picnic_table(m, x, y, .05, 1.7, 90 + turn, tints)
    umbrella(m, 9.5, 4.2, .05, 1.15, 2.5, tints=("pink", "white"), foot=False)
    prop(m, "bin", 10.5, 5.4, .055, 20, light=True), prop(m, "chair_white", 8.5, 2.6, .05, 200)
    sandwich(m, "chalk_happy", "bar_menu", x=11.2, y=5.5, turn=188)
    fence(m, (XR + .05, YB + .4), (YARD, YB + .4))
    clutter(m)
    string_lights(m, [(XR + .1, 2.9, 4.5), (10.8, 3.9, 3.35)]), string_lights(m, [(XR + .1, -1.2, 4.4), (10.8, 1.9, 3.2)])


def clutter(m):
    """What collects in a yard behind a stand: ice, traps that are for sale, somebody's floats, old oil, grass in the corners."""
    with m.along((14.2, YB + 1.25), (12.6, YB + 1.25)):
        box(m, "plastic", (0, 0, .05), (1.6, .76, 1.34), bevel=.02, tint="#d9dcd8")
        notice(m, "ice_chest", .8, .7, 1.54, "stuck", lean=0)
        stain(m, "rustwide", .8, .34, 1.4, .3, .9, y=-.007)
    for k, (x, up, turn) in enumerate(((8.35, 0, 3), (9.22, 0, -4), (8.75, .44, 6), (8.9, .88, -12))):
        trap(m, x, YB + .95 + .03 * (k % 2), .05 + up, turn, light=True)
    with m.along((XR + .05, YB + .42), (YARD, YB + .42)), m.at(1.9, .09, turn=180):
        floats(m, 0, 1.85, 5, .8, light=True)
    with m.along((YARD, YB + .5), (XR + .1, YB + .5)):
        weeds(m, 3., .5, plain=True)
    with m.at(0, 0, .052):
        oil(m, 12., .9, 0, 1.5), oil(m, 11.1, -3.2, 0, .9)
        for kind, x, y, w, d in (("mud", 9.3, -3.6, 2.6, 1.9), ("moss", 13.6, -3.9, 1.7, 1.5), ("blot", 10.8, 2.6, 1.8, 1.4)):
            stain(m, kind, x, y, w, d, .8, .002, flat=True)
    with m.at(0, 0, .061):                                       # over the cement, too
        litter(m, 8.2, YB + .6, 11.5, YB + 2.2, .4, plain=True), litter(m, 7.4, -4.2, 8.8, 1.6, .5, plain=True)


# the stand -----------------------------------------------------------------------------------------------------------------------

def stand(m):
    """A box of white boards with pink corners and a hatch to the street; its name on the roof and a conch on top of that."""
    c = [(W / 2, D / 2), (-W / 2, D / 2), (-W / 2, -D / 2), (W / 2, -D / 2)]
    box(m, "concrete", (-W / 2 - .12, -D / 2 - .12, -.3), (W / 2 + .12, D / 2 + .12, .1), bevel=.02, hide="b", tint="#b3ab9b")
    with m.along(c[0], c[1]):
        opening = (W / 2 - 1.15, 1.06, W / 2 + 1.15, 2.1)
        boards(m, W, [opening])
        (a, low, b, top), y = opening, .03          # its inner side, for who stands at the stove
        m.quads("bare", [[(q, y, r), (p, y, r), (p, y, s), (q, y, s)] for p, r, q, s in ((0, .1, W, low), (0, top, W, H - .02), (0, low, a, top), (b, low, W, top))], tint="#8d8674")
        with m.at(W / 2, 0, 1.06):
            hatch(m, 2.3, 1.04, .9, .45, 76, ROSE, "pink", "cream", "varnish", lamps=2)
            with m.at(0, -.045, 1.12, tip=-76):
                box(m, "gloss", (-1.175, -.024, -1.104), (1.175, .03, -1.089), bevel=0, tint=PINK)          # along the flap's edge, where one would see between its two skins
                m.quads("gloss", [[(q, .004, -1.09), (p, .004, -1.09), (p, .004, 0), (q, .004, 0)] for p, q in ((-1.1755, -1.16), (1.16, 1.1755))], tint="pink")          # and along its two ends
        frames(m, W, 3, .98), words(m)
        awning(m, W + .3, 1.15, .42, "pink", "white", .2, .18, x=W / 2, z=H + .06, y=-.02)
    for k in (1, 2, 3):
        long = math.dist(c[k], c[(k + 1) % 4])
        with m.along(c[k], c[(k + 1) % 4]):
            boards(m, long, [])
            frames(m, long, 2, .98)
            side(m, k, long)
    for x, y in c:
        box(m, "gloss", (x - .07, y - .07, .1), (x + .07, y + .07, H), bevel=.01, hide="bt", tint=PINK)
    box(m, "seam", (-W / 2 - .16, -D / 2 - .16, H - .005), (W / 2 + .16, D / 2 + .1, H + .09), bevel=.014, tint="#a8b3b4")          # the boards run up into it
    roof(m)


def boards(m, long, holes):
    walls.siding(m, walls.slab(long, H - .05, .1), holes, "#e9e5da", .15, age=.45)
    band(m, "splash", 0, long, .1, .5, .8, y=-.025)


def frames(m, long, n, top):
    """A pink rail, and posts below it that make panels of the boards."""
    for z in (.17, top):
        beam(m, "gloss", (0, -.03, z), (long, -.03, z), .11, .03, up=(0, -1, 0), bevel=.005, end="none", hide="b", tint=PINK)
    for x in np.linspace(0, long, n + 1)[1:-1]:
        beam(m, "gloss", (x, -.03, .2), (x, -.03, top - .04), .1, .028, up=(0, -1, 0), bevel=.005, end="none", hide="b", tint=PINK)


def words(m):
    """What the boards below the counter say."""
    for text, x, z, size, ink in (("3% CONCH", .58, .42, (.85, .23), ROSE), ("97% FRITTER", 1.65, .4, (.92, .2), "#1f6a6c"), ("SORRY", 2.72, .42, (.62, .22), ROSE)):
        letters.flat(m, "paint", [(ink, letters.moved(letters.lay(text, "marker", fit=size), x, z))], -.028)


def side(m, k, long):
    """A braced door towards the hall, pipes and gas behind, the price list towards the street corner."""
    if k == 1:
        box(m, "paint", (.55, -.06, .14), (1.6, -.02, 2.05), bevel=.008, hide="b", tint="#a9b7bb")
        for a, b, out in (((.62, .2), (1.53, 1.06), .064), ((.62, 1.06), (1.53, .2), .067), ((.62, 1.14), (1.53, 1.98), .064), ((.62, 1.98), (1.53, 1.14), .067), ((.6, 1.1), (1.55, 1.1), .07)):
            beam(m, "paint", (a[0], -out, a[1]), (b[0], -out, b[1]), .09, .02, up=(0, -1, 0), bevel=0, hide="b", tint="#dfe3e0")
        box(m, "iron", (1.44, -.1, 1.14), (1.5, -.06, 1.24), bevel=.005, hide="f", tint=IRON)
    elif k == 2:
        gas_bottles(m, .8, -.35, 0, 2), prop(m, "drum_plastic", 2.3, -.4, .006, 0, tint="sky")
        rod(m, "zinc", (1.9, -.05, .1), (1.9, -.05, H), .03, 7)
    else:
        awning(m, 1.9, .5, .28, "pink", "white", .2, .14, x=long / 2, z=2.35, y=-.02)
        notice(m, "bar_menu", long / 2 - .36, 1.55, .6, "frame", "#ef9d9c", y=-.03), notice(m, "chalk_specials", long / 2 + .4, 1.5, .6, "frame", "#ef9d9c", y=-.03)


def roof(m):
    """The board with the name, seen from both sides, its struts, a flue, a cooler, and the conch."""
    w, low, y = 3.1, H + .2, D / 2 - .12
    with m.along((w / 2, y), (-w / 2, y)):
        box(m, "gloss", (0, -.03, low), (w, .03, low + .78), bevel=.008, tint="#f3ead2"), box(m, "gloss", (-.03, -.05, low + .74), (w + .03, .05, low + 1.12), bevel=.01, tint="#1f6a4f")
        for z in (low, low + 1.12):
            beam(m, "gloss", (-.05, 0, z), (w + .05, 0, z), .05, .13, up=(0, -1, 0), bevel=.008, tint=ROSE)
        for text, size, x, z, ink, shade, out in (("CONCH FRITTERS", (w - .3, .42), w / 2, low + .4, "red", "#f2b8a0", -.0335),
                                                  ("GENUINE", (1.05, .2), w / 2 - .95, low + .93, "cream", "#123d2d", -.0535),
                                                  ("RUBBERY", (1.05, .2), w / 2 + .97, low + .93, "cream", "#123d2d", -.0535)):
            q = letters.lay(text, "slab", fit=size)
            letters.flat(m, "gloss", [(shade, letters.moved(q, x + .014, z - .014)), (ink, letters.moved(q, x, z))], out)
        with m.at(w / 2 - .25, -.04, low + 2.16, lean=17):
            conch(m, .54)
        for x in (-.4, -.1):
            rod(m, "iron", (w / 2 + x, .05, low + 1.1), (w / 2 + x, .05, low + 1.75), .022, 6, tint="silver")
        for x in (.4, w - .4):
            rod(m, "iron", (x, .03, low + .9), (x, .95, H + .1), .018, 5, tint="silver"), rod(m, "iron", (x, .03, H + .05), (x, .03, low + .1), .025, 5, tint="silver")
    with m.at(-.9, -.55, H + .09):
        rooftop.stack(m, "cowl", .9, .11, 0, "seam")
    prop(m, "aircon", .8, -.6, H + .09, 180, light=True)


# fences and rubbish -----------------------------------------------------------------------------------------------------------------

def fence(m, a, b, high=1.95):
    """Upright planks that were turquoise once, not two of a length, on rails, with a gate nobody shuts."""
    with m.along(a, b):
        long, gate = math.dist(a, b), (3.2, 4.4)
        for x in (.06, 1.6, gate[0], gate[1], 6., long - .06):
            box(m, "bare", (x - .05, .0, -.3), (x + .05, .1, high - .05), bevel=.008, hide="b", tint="#8f8a7e")
        x = .0
        while x < long - .08:
            if not gate[0] - .02 < x < gate[1] - .05:
                plank(m, x, high)
            x += .15
        for x0, x1 in ((0, gate[0]), (gate[1], long)):
            for z in (.45, high - .45):
                beam(m, "bare", (x0 + .03, .03, z), (x1 - .03, .03, z), .09, .04, up=(0, 1, 0), bevel=0, end="none", tint="#8f8a7e")
        with m.at(gate[0] + .04, .02, 0, turn=-62):
            for k in range(8):
                plank(m, k * .14, high - .08)
            for z in (.45, high - .45):
                beam(m, "bare", (0, .03, z), (1.1, .03, z), .09, .04, up=(0, 1, 0), bevel=0, tint="#8f8a7e")
        notice(m, "private", 2.3, 1.45, .42, y=-.03)


def plank(m, x, high):
    top = high + m.rnd(-.05, .04)
    box(m, "paint", (x + .004, -.02 + m.rnd(-.004, .004), .06 + m.rnd(0, .05)), (x + .14, .008, top), bevel=0, tint=m.pick(("#7fb3ac", "#8fbcb3", "#79a9a6", "#9cc0b4")), vary=.06)


def behind(m):
    """Along the back wall: cement, bins, bottles, crates, a row of weeds; and a hedge along the side to the lane."""
    floor(m, "cement", [(XL - .5, -7.2), (XR, -7.2), (XR, YB + .1), (XL - .5, YB + .1)], .045, cut=1.4, tint="#a8a294")
    for name, x, y, turn in (("bin", -2.0, -6.5, 4), ("bin", -1.25, -6.55, -7), ("bin_rusty", -.5, -6.5, 30), ("binbag", -2.7, -6.6, 50), ("binbag", -2.45, -6.95, 120),
                             ("crate_plastic", 4.9, -6.5, 10), ("crate_chest", 5.6, -6.5, 184), ("crate_plastic", 4.95, -6.5, 22), ("tyre", 2.9, -6.15, 0),
                             ("stepladder", -13.2, -6.3, 90), ("crate_chest", -6.9, -6.5, 192)):
        prop(m, name, x, y, .05 + (.305 if (name, turn) == ("crate_plastic", 22) else 0), turn, light=True)
    gas_bottles(m, 2.1, -6.25, .045, 3)
    pallets(m, 4, -11.6, -6.6, .045, 4), oil(m, -4., -6.7, .05, 1.1)
    with m.along((XL, YB), (XR, YB)):
        for x in (.6, 4.6, 8.4, 17.2):
            with m.at(x, 0, .04):
                weeds(m, 1.6, .7)
    with m.along((XL, YF), (XL, YB)):
        hedge(m, (.75, -.64), (DEEP - .75, -.64), 1.0, .62, "button", plain=True)          # it hides the foot of the wall
