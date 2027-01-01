"""The juice man's cart. It took four people to tip it over, wheels to the enemy, and nobody has picked up the oranges."""
import math

import numpy as np

from parts import cloth, household_more, market, props, yard_more
from pictures.signs import drawing
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds

PINK, CREAM, MINT, WOOD = "#c8596a", "#e6dbc2", "#7fae98", "#a58b66"


def street(m):
    """All of it, from the left to the right."""
    with m.at(-2.75, .1, 0, turn=-3):
        cart(m)
    shop(m), kitchen(m), ends(m)
    at = [(-3.9 + 3.6 * m.rnd(0, 1), .95 + 1.2 * m.rnd(0, 1) ** 2, 0, m.rnd(0, 360)) for _ in range(74)]
    market.fruit(m, at[:48], "orange"), market.fruit(m, at[48:], "lime"), market.fruit(m, [(1.2, 1.1, 0, 30), (.6, 1.5, 0, 80), (-.2, 1.9, 0, 10)], "papaya")
    for x, y, turn in ((-2.0, 1.5, 20), (-.75, 1.25, 140), (.25, 1.0, 250), (-3.3, 1.75, 80)):
        with m.at(x, y, .07, turn=turn, tip=88):
            market.pineapple(m), rod(m, "bare", (0, 0, -.002), (0, 0, .03), .044, 7, tint="#b9853a")
    spilt(m, -1.1, 1.75, .2, 30, "orange", 72), spilt(m, .45, -1.45, .28, 8, "red", 180), market.picking_crate(m, -3.7, -1.55, 0, 100, kind="lime", tint="sand")
    heap.scraps(m, -4.6, 2, .9, 2, 22, (PINK, CREAM, WOOD))


def spilt(m, x, y, z, turn, kind, tip):
    """A crate that fell over: the feet of its ends show, and are closed here."""
    with m.at(x, y, z, turn=turn, tip=tip):
        market.picking_crate(m, kind=kind, tint="sand")
        m.quads("bare", [[(-.24, s * .18, .186) for s in (-1, 1)] + [(.24, s * .18, .186) for s in (1, -1)]], tint="#4a4033")
        m.quads("bare", [[(-.24, s * .18, .187) for s in (1, -1)] + [(.24, s * .18, .187) for s in (-1, 1)]], tint="#1c1610")          # what is dark under the fruit ends 2 mm before the boards
        for s in (-1, 1):
            box(m, "bare", (s * .241 - .01, -.181, -.005), (s * .241 + .01, .181, .002), 0, tint="sand")


def cart(m):
    """On its side: the bed upright for a wall, its underside and its two great wheels to the street, the roof with its stripes fallen over the back."""
    long, high = 1.55, 1.12
    for k in range(6):                                                                       # the boards of the bed, seen from below and above
        beam(m, "paint", (-long, 0, .1 + .19 * k), (long, 0, .1 + .19 * k), .182, .03, (0, 1, 0), .004, tint=MINT, vary=.1)
    for x in (-1.2, 0, 1.2):
        beam(m, "paint", (x, .055, .02), (x, .055, high + .02), .08, .08, (0, 1, 0), .005, tint=CREAM)
    for z in (.16, high - .16):
        beam(m, "paint", (-long - .05, .12, z), (long + .05, .12, z), .07, .06, (0, 1, 0), .005, tint=CREAM)
    rod(m, "iron", (.25, .36, -.0), (.25, .36, 1.28), .024, 8, tint="#4a423a")
    for z in (.16, high - .16):
        beam(m, "iron", (.25, .1, z), (.25, .38, z), .05, .05, None, 0, tint="#4a423a")
    big_wheel(m, .25, .36, .07), big_wheel(m, .25, .36, 1.22)
    for z in (.2, high - .2):                                                                # the shafts
        beam(m, "paint", (-long, .1, z), (-long - .72, .03, z - .02), .055, .065, None, .01, tint=CREAM)
    counter(m, long, high), canopy(m, long, high)


def big_wheel(m, x, y, z, r=.56):
    """A wooden wheel with twelve turned spokes and an iron tyre, lying level. 800 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 30)):
        a = np.linspace(0, math.tau, 25)
        for rr, w, h, stuff, tint in ((r - .03, .055, .05, "paint", "#b5443a"), (r, .012, .05, "iron", "#5b4b40")):
            ring = np.stack([rr * np.cos(a), rr * np.sin(a), 0 * a], -1)
            for p, q in zip(ring, ring[1:]):
                beam(m, stuff, p, q, w, h, (0, 0, 1), 0, tint=tint, hide="")
        for k in range(12):
            t = math.tau * k / 12
            rod(m, "paint", (.07 * math.cos(t), .07 * math.sin(t), 0), ((r - .05) * math.cos(t), (r - .05) * math.sin(t), 0), .016, 6, taper=0.81, tint=CREAM, end="none")
        rod(m, "paint", (0, 0, -.09), (0, 0, .09), .075, 10, taper=0.8, tint="#b5443a"), rod(m, "iron", (0, 0, .08), (0, 0, .12), .035, 8, tint="#4a423a")


def counter(m, long, high):
    """The sides of the cart, which now stick out behind like shelves, and the painted front panel that came loose."""
    for z, w in ((.03, .42), (high + .01, .36)):
        box(m, "paint", (-long, -w, z), (long, -.02, z + .025), .004, tint=PINK, vary=.05)
    for s in (-1, 1):
        box(m, "paint", (min(s * long, s * (long - .025)), -.4, .05), (max(s * long, s * (long - .025)), -.02, high), .004, tint=PINK, vary=.05)
    for x in (-.5, .55):
        box(m, "paint", (x, -.34, .05), (x + .02, -.02, high), .003, tint=CREAM)
    with m.at(-1.95, .62, 0, turn=188, tip=-16):
        box(m, "paint", (-.75, 0, 0), (.75, .025, .66), .004, tint=CREAM)
        flat(m, "gloss", [("#b5443a", moved(lay("JUGOS", "lobster", fit=(.78, .32)), -.25, .36)), ("#3f6f55", moved(lay("FRÍOS · FRÍOS", "hand", fit=(.7, .1)), -.25, .12))], -.004)
        fruit = [(paint, moved(shape, .48, .23, size=.42)) for paint, shape in drawing("pineapple")]
        flat(m, "gloss", fruit, -.0075), m.dice.uniform(0, 5, 2 * len(fruit) - 2)          # as many throws as when they were laid one by one


def canopy(m, long, high):
    """Two of the four posts broke. The awning hangs over the upright bed and down behind, where it makes some shade."""
    for x, tilt in ((-long + .05, .1), (long - .05, -.05)):
        rod(m, "paint", (x, -.1, high - .05), (x + tilt, -1.4, high - .3 + .3 * tilt), .022, 7, tint=CREAM)
    rod(m, "paint", (-.4, -.9, .03), (.9, -1.35, .03), .022, 7, tint=CREAM)
    u, v = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 15))
    path = np.array([(.3, .62), (.24, .95), (.16, 1.19), (-.02, 1.235), (-.5, 1.19), (-1.0, 1.06), (-1.42, .97), (-1.62, .55), (-1.68, .2)])
    s = np.linspace(0, 1, len(path))
    y, z = np.interp(v, s, path[:, 0]), np.interp(v, s, path[:, 1])
    folds = np.sin(u * 9 + 1.5 * np.sin(v * 3)) * .035 * (.4 + np.abs(v - .35) * 1.6)
    sag = .2 * (1 - u * u) * np.clip(np.sin(math.pi * np.clip((v - .52) / .36, 0, 1)), 0, 1)
    low = v < .2
    net = np.stack([u * (long + .02) * (1 - .06 * v) - .1 * v, y + folds * (v > .7) + folds * low + .01, z - sag + folds * .5 * ~low - .25 * low * (.2 - v) * np.sin(u * 5)], -1)
    cloth.sheet(m, net, "plain", PINK, CREAM, stripes="down")


def shop(m):
    """What he sold from, stacked at the cart's ends."""
    for x, y, z, turn, kind in ((-4.75, .2, 0, 4, "orange"), (-4.72, .15, .285, -6, None), (-4.78, -.35, 0, 94, "lime"), (-4.75, .2, .57, 12, None)):
        market.picking_crate(m, x, y, z, turn, kind=kind, tint=m.pick(("sand", "#b9a27c")))
    props.prop(m, "gas", -4.35, -.55, 0, tint="#b9c2c4", light=True), rounds.bags(m, [(-5.05, .7, 0), (-5.1, .2, .0), (-5.07, .5, .18)], turn=4)
    props.prop(m, "stool_white", -3.0, -1.9, 0, 30, light=True), props.prop(m, "crate_plastic", -2.2, -1.5, 0, 12, tint="#c9502a", light=True)


def kitchen(m):
    """Right of the gap: a fridge on its back, a washing machine, a mattress with its stripes, and the words on the fridge's own door."""
    with m.at(1.62, .05, .31, turn=88, tip=90):
        household_more.fridge(m, 0, 0, -.75, tint="#9fc4b4", rust=.7, notes=2), box(m, "iron", (-.325, -.3, -.765), (.325, .315, -.7), 0, tint="#4a443c")
    household_more.washer(m, 2.93, -.02, 0, 174, rust=.6, hose=False), props.prop(m, "gas_small", .62, -.15, 0, light=True)
    with m.at(1.55, .72, 0, turn=179, tip=-17):
        box(m, "enamel", (-.78, 0, 0), (.78, .05, .62), .02, tint="#e0d9c6")
        heap.patches(m, "rustspots", -.75, .75, .02, .15, .5, y=-.003, cut=.3), heap.patches(m, "rustspots", -.75, .75, .51, .6, .45, y=-.003, cut=.3), heap.painted(m, "HOY NO HAY PASO", 0, .33, (1.4, .3), "#a8332b", y=-.007)
    with m.at(3.7, 1.02, 0, turn=178, tip=-24):
        heap.mattress(m, 1.4, 1.85)


def ends(m):
    """The shoulder on the right: drums filled with concrete, tyres on them, a plank to lean a rifle on."""
    for k, x in enumerate((4.0, 4.66, 5.28)):
        rounds.drum(m, x, -.1 + .04 * k, 0, tint=("#3f6f63", "#b0452c", "#c9a23a")[k], fill="concrete", rusty=.6)
    beam(m, "dock", (3.75, -.3, .9), (5.45, -.28, .9), .2, .045, None, .005), rounds.bags(m, [(4.1, -.02, .88), (4.95, .02, .88)], turn=3)
    with m.at(3.3, -.55, 0, turn=-14):
        yard_more.pallets(m, 3)
    fires.fire(m, 5.2, 1.8, "tub", 4), props.prop(m, "chair_plastic", 2.1, -1.5, 0, 200, light=True)
