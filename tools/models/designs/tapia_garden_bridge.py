"""The footbridge over the channels of Hacienda Tapia's moat: one low arch of cut stone under a balustrade, a lion on its keystone, a lantern on each of its four piers."""
import numpy as np

from parts import lamps, mouldings, orders, planting, stone, wear
from shop.order import model
from shop.solids import box, sweep

from .hacienda_plan import IRON, PALE

HALF, WIDE, RISE, LIFT, THICK = 8.5, 1.5, 1.25, .06, .5          # half its length and width, how high it goes, the height of its ends, and how thick it is
DARK = "#a39377"


@model("cayo_hacienda_footbridge_01", dirt=1.1)
def footbridge(m, n):
    way(m)
    for s in (-1, 1):
        flank(m, s)
        rail(m, s)
        butts(m, s)
    ends(m)
    green(m)


def deck(y):
    """How high one walks at a place along the bridge, as in the plan of the island."""
    return LIFT + RISE * (1 - (np.asarray(y, float) / HALF) ** 2)


def strip(m, stuff, x0, x1, ys, lift, flip=False, **look):
    """A strip along the bridge from x0 to x1, lift over the walk; flip looks down."""
    far = np.concatenate([[0], np.cumsum(np.hypot(np.diff(ys), np.diff(deck(ys))))])
    net = np.stack([np.column_stack([np.full(len(ys), x), ys, deck(ys) + lift]) for x in (x1, x0)])
    uv = np.stack([np.column_stack([np.full(len(ys), x), far]) for x in (x1, x0)])
    m.grid(stuff, net[::-1] if flip else net, None, uv[::-1] if flip else uv, **look)


def way(m):
    """Clay tiles between borders of stone, a raised stone across every stride and a half so that nobody slips, and the vault below."""
    ys = np.linspace(-HALF, HALF, 31)
    strip(m, "saltillo", -.912, .912, ys, 0)
    for a, b in ((-1.36, -.91), (.91, 1.36)):
        strip(m, "stone", a, b, ys, .0012, tint=PALE)             # no higher, or one sees in under its edge
    strip(m, "stone", -WIDE, WIDE, np.linspace(-HALF, HALF, 32), -THICK - .012, True, tint=DARK)
    for y in np.arange(-7.5, 7.6, 1.25):
        z, tilt = float(deck(y)), float(np.degrees(np.arctan(-2 * RISE * y / HALF ** 2)))
        with m.at(0, y, z, tip=tilt):
            box(m, "stone", (-.93, -.075, -.03), (.93, .075, .014), bevel=.006, hide="b", tint=PALE, vary=.05, cut=1.)
    for y in (-3.4, -1.1, 1.6, 3.7):
        with m.at(0, y, float(deck(y)) + .006, tip=float(np.degrees(np.arctan(-2 * RISE * y / HALF ** 2)))):
            wear.stain(m, "blot", m.rnd(-.4, .4), 0, 1., 1.3, .28, flat=True)


# its sides -----------------------------------------------------------------------------------------------------------

def flank(m, s, count=31):
    """Arch stones in two tones, the middle one a keystone with a lion's head; a moulding over them under the balustrade."""
    with m.along((s * WIDE, -s * HALF), (s * WIDE, s * HALF)):
        x = np.linspace(0, 2 * HALF, count + 1)
        top = deck(x - HALF)
        out = np.where(np.arange(count) % 2, .035, .05)
        q = np.stack([np.stack([x[:-1], top[:-1] - THICK - .012], -1), np.stack([x[1:], top[1:] - THICK - .012], -1), np.stack([x[1:], top[1:] - .05], -1), np.stack([x[:-1], top[:-1] - .05], -1)], 1)
        q[:, :, 0] += np.array([.003, -.003, -.003, .003])
        mouldings.stones(m, q, out, .014, tint=PALE, vary=.09)
        m.grid("stone", [np.column_stack([x, 0 * x - .01, top + lift]) for lift in (-THICK - .012, 0)], tint="#8f8068")
        mid, high = HALF, float(deck(0))
        mouldings.stones(m, np.array([[(mid - .19, high - THICK - .1), (mid + .19, high - THICK - .1), (mid + .25, high - .03), (mid - .25, high - .03)]]), .14, .02, tint=PALE)
        box(m, "stone", (mid - .19, 0, high - THICK - .1), (mid + .19, .14, high - THICK), bevel=0, hide="t", tint=PALE)          # the keystone hangs a hand under the vault
        mouldings.carved(m, "mask", mid, high - .28, .42, y=-.14, bulge=.07, tint=PALE)
        for k in (4, 8, 11, 19, 23, 27):
            wear.stain(m, "drip", x[k] + m.rnd(-.2, .2), top[k] - .06, m.rnd(.5, 1.), .42, .55, y=-.052)
        for k in (2, 6, 24, 29):
            wear.stain(m, "moss", x[k], top[k] - .3, 1.1, .26, .6, y=-.053)
    line = [(s * (WIDE - .16), y, z) for y, z in zip(s * np.linspace(-HALF, HALF, 25), deck(np.linspace(-HALF, HALF, 25)))]
    sweep(m, "stone", [(.16, -.1), (.22, -.085), (.25, -.03), (.26, .0), (.26, .03), (.23, .05), (-.0, .05)], line, smooth=True, ring_closed=False, limit=50, tint=PALE, vary=.03)


def rail(m, s):
    """Turned balusters between low piers, following the arch."""
    ys = s * np.linspace(-HALF + .37, HALF - .37, 23)
    stone.balustrade(m, [(s * (WIDE - .16), y, z - .003) for y, z in zip(ys, deck(ys))], .84, .36, 3.4, ends=False, wide=.24, tint=PALE)
    bed = [(s * (WIDE - .16), y, z - .003) for y, z in zip(ys, deck(ys))]                                # the balusters stand upright under a rail that slopes: this closes what opens over their heads
    sweep(m, "stone", [(-.104, .738), (-.104, .655), (.104, .655), (.104, .738)], bed, smooth=True, caps="all", tint=PALE)
    sweep(m, "stone", [(.104, .1), (.104, .2), (-.104, .2), (-.104, .1)], bed, smooth=True, ring_closed=False, tint=PALE)


def butts(m, s):
    """A half pier at each end of a rail, over its cut face, which looks past the big one."""
    for y in (-8.27, 8.27):
        z = float(deck(y))
        box(m, "stone", (s * (WIDE - .16) - .155, y - .1, z - .06), (s * (WIDE - .16) + .155, y + .1, z + .87), bevel=.012, tint=PALE)


def ends(m):
    """Four piers with lanterns, the foot of the arch in the bank, and a worn step at each end."""
    for sy in (-1, 1):
        for sx in (-1, 1):
            orders.pedestal(m, sx * WIDE, sy * HALF, -.8, 1.16, .46, out=.05, base=.98, cap=.14, tint=PALE)
            lamps.onion_lantern(m, sx * WIDE, sy * HALF, 1.16, 0, 1.25, tint=IRON)
            with m.along((sx * WIDE - .23, sy * HALF - sy * .23), (sx * WIDE + .23, sy * HALF - sy * .23)) if sy > 0 else m.along((sx * WIDE + .23, sy * HALF - sy * .23), (sx * WIDE - .23, sy * HALF - sy * .23)):
                wear.stain(m, "drip", .23, 1.02, .36, .5, .5, y=-.004)
        lo, hi = sorted((sy * 6.55, sy * 8.62))
        box(m, "stone", (-WIDE + .02, lo, -.8), (WIDE - .02, hi, -.03), bevel=0, hide="b", tint=DARK, cut=1.2)
        lo, hi = sorted((sy * 6.55, sy * 7.2))
        box(m, "stone", (-WIDE + .02, lo, -.04), (WIDE - .02, hi, .14), bevel=0, hide="b", tint=DARK, cut=1.2)                       # up to where the vault springs
        with m.along((-sy * 1.48, sy * 6.55), (sy * 1.48, sy * 6.55)):                                                            # the face that looks at the water
            for x in (.5, 1.3, 2.3):
                wear.stain(m, "moss", x, -.1, 1., .6, .7, y=-.004)
            wear.band(m, "splash", 0, 2.96, -.8, .55, .7, -.006)
        lo, hi = sorted((sy * (HALF - .03), sy * (HALF + .3)))
        box(m, "stone", (-WIDE + .22, lo, -.6), (WIDE - .22, hi, LIFT + .004), bevel=.02, hide="b", tint=PALE, cut=1.1)


def green(m):
    """Ivy has got over the rail at one end, where the gardeners don't look."""
    ys = np.linspace(-7.9, -4.7, 6)
    planting.spill(m, [(WIDE + .02, y, z + .84) for y, z in zip(ys, deck(ys))], ("ivy",), .95, 1.15)
    ys = np.linspace(7.6, 5.6, 4)
    planting.spill(m, [(-WIDE - .05, y, z + .06) for y, z in zip(ys, deck(ys))], ("ivy", "vine"), .7, .8)
