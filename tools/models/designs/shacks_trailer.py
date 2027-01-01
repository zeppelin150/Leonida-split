"""The back half of an old pickup, cut off behind the cab and made into a trailer, heaped with mangoes."""
import math

import numpy as np

from parts import wear
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, rod, tube

from . import shacks_fruit as fruit

HALF, LONG, BED, RAIL = .68, 1.02, .62, 1.06            # half as wide as the bed is inside, half as long; its floor and its rails above the ground


def trailer(m, x, y, turn=0., paint="#4f9f9c", second="#f2e6c9", words="3 FOR 5"):
    """It stands with its tailgate to +y, the hitch behind. About 5,300 triangles, 3,000 of them mangoes."""
    with m.at(x, y, 0, turn=turn):
        _bed(m, paint)
        _gate(m, paint, second, words)
        for s in (-1, 1):
            _fender(m, s, paint)
            _wheel(m, s, second)
        _below(m)
        _load(m)


def _bed(m, paint):
    """Sides of pressed steel with a rolled rail and pockets for stakes, and the higher panel that was behind the cab."""
    for s in (-1, 1):
        box(m, "steel", (s * HALF - .012, -LONG, BED - .05), (s * HALF + .012, LONG, RAIL - .01), bevel=0, tint=paint)
        tube(m, "steel", [(s * (HALF + .016), -LONG, RAIL), (s * (HALF + .016), LONG, RAIL)], .03, 7, tint=paint)
        beam(m, "steel", (s * (HALF + .016), -LONG, BED - .03), (s * (HALF + .016), LONG, BED - .03), .04, .05, bevel=.006, tint=paint)
        for y in (-.78, 0., .78):
            box(m, "steel", (s * (HALF + .024) - .016, y - .035, BED - .03), (s * (HALF + .024) + .016, y + .035, RAIL - .01), bevel=.008, hide="b", tint=paint)
        with m.along((HALF + .014, -LONG), (HALF + .014, LONG)) if s > 0 else m.along((-HALF - .014, LONG), (-HALF - .014, -LONG)):
            wear.patches(m, "rustspots", .05, 2 * LONG - .05, BED, RAIL - .05, .5, y=-.004, low=.3, big=.3)
    box(m, "steel", (-HALF, -LONG - .024, BED - .05), (HALF, -LONG, RAIL + .1), bevel=.008, tint=paint)
    for z in (.72, .86, 1.0):
        beam(m, "steel", (-HALF + .06, -LONG - .026, z), (HALF - .06, -LONG - .026, z), .012, .045, bevel=.004, tint=paint)


def _gate(m, paint, second, words):
    """The tailgate, shut, with what was pressed into it painted over and a better word put on."""
    with m.along((HALF, LONG), (-HALF, LONG)), m.at(HALF, 0, 0):
        box(m, "steel", (-HALF + .03, -.03, BED - .03), (HALF - .03, 0, RAIL - .015), bevel=.01, tint=paint)
        line = [(-HALF + .09, BED + .03), (HALF - .09, BED + .03), (HALF - .09, RAIL - .07), (-HALF + .09, RAIL - .07)]
        for a, b in zip(line, line[1:] + line[:1]):
            rod(m, "steel", (a[0], -.03, a[1]), (b[0], -.03, b[1]), .009, 5, end="none", tint=paint)
        words = moved(lay(words, "slab", fit=(1.02, .22), space=.1, fine=.025), 0, (BED + RAIL - .04) / 2)
        flat(m, "gloss", [(second, words)], -.0365, fade=.97)
        wear.patches(m, "rustspots", -HALF + .05, HALF - .05, BED - .02, BED + .16, .45, y=-.033, low=.2, big=.25)
        for s in (-1, 1):
            tube(m, "iron", [(s * (HALF - .02), -.05, RAIL - .04), (s * (HALF - .1), -.055, RAIL - .07), (s * (HALF - .16), -.045, RAIL - .1)], .008, 5, tint="silver")
            with m.at(s * (HALF + .15), -.02, .74, tip=90):                                   # round lamps on stalks, one of them without its glass
                lathe(m, "chrome", [(0, -.06), (.03, -.058), (.055, -.03), (.06, .012), (.05, .02)], seg=10, limit=50, tint="silver")
                lathe(m, "plastic", [(.052, .014), (.04, .03), (0, .036)], seg=10, limit=60, tint="red" if s < 0 else "#3a1210")
            rod(m, "iron", (s * HALF, 0, .74), (s * (HALF + .13), .02, .74), .01, 5, end="none", tint="charcoal")
        with m.at(0, -.13, .46):                                                              # a plank for a bumper, and the plate
            box(m, "paint", (-.84, -.02, -.075), (.84, .025, .075), bevel=.008, tint=second)
            flat(m, "paint", [("red", lay("HONK IF HUNGRY", "marker", fit=(1.1, .085), fine=.04))], -.0235)
            for x in (-.42, .42):
                box(m, "iron", (x - .03, .025, -.04), (x + .03, .16, .02), bevel=0, hide="f", tint="charcoal")
                box(m, "iron", (x * 1.72 - .012, -.027, -.012), (x * 1.72 + .012, -.02, .012), bevel=0, hide="f", tint="rust")


def _fender(m, side, paint, r=.45, seg=11):
    """A mudguard that swells out from the side of the bed over the wheel, its inside dark."""
    a = np.radians(np.linspace(-28, 208, seg))
    both, swell = [], 1 + .1 * np.clip(np.abs(np.degrees(a) - 90) - 70, 0, 99) / 48                        # its two ends flare away from the wheel
    for shape, tint, way in ((((HALF, r + .02), (.84, r + .02), (.925, r - .01), (.96, r - .07)), paint, side), (((HALF, r), (.84, r), (.91, r - .025), (.945, r - .07)), "#2a2623", -side)):
        net = np.array([[(side * x, -.02 + h * k * math.cos(t), .35 + h * k * math.sin(t)) for x, h in shape] for t, k in zip(a, swell)])
        m.grid("steel", net[:, ::-1] if way > 0 else net, None, None, tint=tint)
        both.append(net)
    m.grid("steel", np.stack([net[:, 0] for net in both])[::-side], tint=paint)                     # the edge of the sheet beside the bed
    for k, turned in ((0, 1), (-1, -1)):                                                          # and at either end
        a_, b_ = both[0][k], both[1][k]
        m.quads("steel", np.stack([a_[:-1], a_[1:], b_[1:], b_[:-1]], 1)[:, ::turned * side], tint=paint)
    lip = [(side * .953, -.02 + (r - .07) * k * math.cos(t), .35 + (r - .07) * k * math.sin(t)) for t, k in zip(a, swell)]
    tube(m, "steel", lip, .012, 5, tint=paint)


def _wheel(m, side, cap):
    """A bald tyre on a rusty rim with the old hub cap, standing a little flat."""
    with m.at(side * .82, -.02, .33, turn=90 * side, tip=90):
        lathe(m, "rubber", [(0, -.06), (.2, -.085), (.3, -.095), (.338, -.06), (.338, .06), (.3, .095), (.195, .07)], seg=14, limit=45, tint="charcoal")           # shut behind: one sees the far wheel from under the bed
        lathe(m, "rust", [(.205, .06), (.205, .08), (.19, .05), (.12, .03), (.11, .05), (0, .05)], seg=12, limit=40)
        lathe(m, "gloss", [(.11, .052), (.1, .075), (.05, .09), (0, .093)], seg=12, limit=60, tint=cap)


def _below(m):
    """What holds it together: two rails, an axle, the tongue, and the blocks it has stood on for years."""
    for s in (-1, 1):
        beam(m, "iron", (s * .42, -LONG, .52), (s * .42, LONG + .02, .52), .06, .1, bevel=0, tint="#4a3026")
        beam(m, "iron", (s * .38, -LONG + .1, .47), (s * .03, -LONG - .8, .47), .05, .08, bevel=0, tint="#4a3026")
        box(m, "cinder", (s * .42 - .1, .62, -.03), (s * .42 + .1, 1.0, .19), bevel=.008, hide="b", tint="silver"), box(m, "cinder", (s * .42 - .1, .66, .192), (s * .42 + .1, .98, .4), bevel=.008, hide="b", tint="grey")
        box(m, "bare", (s * .42 - .12, .7, .4), (s * .42 + .12, .9, .47), bevel=0, tint="tan")
    rod(m, "iron", (-.8, -.02, .33), (.8, -.02, .33), .035, 7, end="none", tint="#4a3026")
    box(m, "iron", (-.045, -LONG - .97, .43), (.045, -LONG - .76, .52), bevel=.01, tint="charcoal")
    rod(m, "iron", (0, -LONG - .7, -.05), (0, -LONG - .7, .62), .025, 7, tint="rust"), box(m, "bare", (-.14, -LONG - .84, -.03), (.14, -LONG - .56, .05), bevel=.006, hide="b", tint="tan")


def _load(m):
    """Mangoes from rail to rail and well above them, and a shovelful that rolled down the front."""
    w, d = 2 * HALF - .03, 2 * LONG - .03
    top = lambda u, v: BED + .3 + .33 * (1 - np.abs(u) ** 2.4) * (1 - np.abs(v) ** 3) ** .8
    u, v = np.meshgrid(np.linspace(-1, 1, 8), np.linspace(-1, 1, 10))
    net = np.stack([u * w / 2, v * d / 2, top(u, v) + .035], -1)
    m.grid("plastic", net, None, net[..., :2], tint=tuple(light("#c8621c") * .55))
    fruit.lay_in(m, fruit.kits(m, "red", 4) + fruit.kits(m, "gold", 1) + fruit.kits(m, "green", 1), w, d, (.15, .115), top, 30.)
