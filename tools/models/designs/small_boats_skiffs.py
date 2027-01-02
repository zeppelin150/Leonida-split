"""Two working skiffs of Islas del Sol: the net fisher's, and the one that carries people and fruit across the harbour."""
import math

import numpy as np

from parts import cloth, hulls_more, market, marine_more, wear
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_marks as marks


def floor_of(h, s=.5):
    """The top of her bottom boards at station s."""
    return max(float(h.skin_at([s], [2.])[0, 0, 2]) + .02, .012) + .066


def netter(m):
    """El Gorrión. The net is half in and half over her side, as he left it at dawn; her stem was split on the reef and is held by a tin plate."""
    h = hulls_more.skiff(m, 6.4, 1.85, free=.54, aft=.03, paint="#5b9a99", inside="#bfb08c", trims="#b97d45", bare=(2, True), age=.95, thwarts=(.2, .47, .76))
    marks.old_coat(m, h, "#c4745c", .5, low=.55)
    marks.band(m, h, "#e0d9c4", .05, .06), marks.quarters(m, h, "#b97d45")
    marks.eyes(m, h, 2.2, .56, .1, lid="#a53a30")
    marks.called(m, h, "EL GORRIÓN", "PTO. ROSA", ink="#efe6cf", font="marker", high=.13, at=.13, drop=.15, split=(("EL", "GORRIÓN"), ("PTO.", "ROSA")))
    mended_stem(m, h)
    marks.net_heap(m, -.66, .62, -1.45, .0, .1, .74, "#4f8a6a", rows=(8, 9))
    over_side(m, h, -1.2, -.15, "#4f8a6a")
    marine_more.outboard(m, 0, -3.2, .62, tint="#33363a", band="#a53a30", tilt=52, turn=5)
    marks.can(m, .3, -2.62, floor_of(h, .1), 20, "#a53a30")
    tube(m, "rubber", [(.24, -2.62, .36), (.1, -2.85, .5), (.03, -3.1, .74)], .009, 4)
    marks.pail(m, -.24, .75, floor_of(h), "#e4dfd0", "#8fa0a0")
    marine_more.fishbox(m, .15, 1.1, floor_of(h, .7), .6, .4, .26, 8, "#3b6ea0")
    marine_more.oar(m, (.5, -.1, .6), (.1, 2.3, .74), blade="#c8803a"), marine_more.oar(m, (-.6, .3, .58), (-.34, 2.35, .76), blade="#c8803a")
    marks.painter(m, h)


def mended_stem(m, h):
    """A new piece let into the foot of her stem, and a tin plate bent round the cut."""
    stem = h.skin_at([1.], np.linspace(2.02, 2.5, 5))[:, 0] * (0, 1, 1)
    for a, b in zip(stem, stem[1:]):
        beam(m, "freshply", a + (0, .035, 0), b + (0, .035, 0), .085, .06, up=(0, 1, 0), bevel=.004, vary=0)
    for s in (-1, 1):
        marks.tin_patch(m, h, 2.72, .36, .26, .17, s < 0, 14 * s)


def over_side(m, h, y0, y1, tint, drop=.62):
    """The part of the net that hangs over her starboard rail into the water."""
    y = np.linspace(y0, y1, 9)
    hang = drop * (.72 + .28 * np.sin(y * 7 + 1)) * np.sin(np.linspace(.35, math.pi - .35, 9)) ** .5
    rail = np.array([h.rail(v) for v in y])
    rows = [(-.56, -.06), (-.36, -.04), (-.14, -.005), (-.05, .018), (.035, .02)]                              # from the heap, up to the rail and over it
    for lift in (0., .014):
        net = [np.stack([rail[:, 0] + a + lift, y, rail[:, 1] + b + lift], -1) for a, b in rows]
        net += [np.stack([h.out(y, np.maximum(rail[:, 1] - k * hang, .02)) + .05 + lift + .015 * np.sin(y * 23), y + .03 * k * np.sin(y * 9), rail[:, 1] - k * hang], -1) for k in (.35, .7, 1.)]
        net = np.array(net)[::-1]
        m.grid("net", net, uv=np.stack([net[..., 1], net[..., 2] + .4 * net[..., 0]], -1) * 1.15 + lift * 9, tint=tint, vary=.06)
    foot = net[0] - (0, 0, .01)
    tube(m, "rope", foot, .009, 4)
    for k in (1, 3, 5, 7):
        with m.at(*foot[k], turn=m.rnd(-20, 20), tip=80):
            lathe(m, "plastic", [(0, -.07), (.045, -.05), (.056, 0), (.045, .05), (0, .07)], seg=7, limit=80, tint=m.pick(("orange", "white")), vary=.1)


# the harbour taxi -----------------------------------------------------------------------------------------------

def taxi(m):
    """La Prisa carries six people or as much fruit across the harbour, whichever comes first, under an awning of two beach umbrellas' worth of cloth."""
    h = hulls_more.skiff(m, 6.4, 1.9, free=.55, aft=.03, paint="#d8b05c", inside="#9dbdb2", trims="#4a6f9c", strakes=5, thwarts=(.2, .36, .52, .68), age=.7, up=.3, rake=.75)
    marks.band(m, h, "#a8493a", .07, .045), marks.quarters(m, h, "#4a6f9c")
    marks.called(m, h, "LA PRISA", "", ink="#26374f", font="heavy", high=.19, at=.19, drop=.16)
    awning(m, h)
    longtail(m, h)
    z = floor_of(h, .6)
    market.picking_crate(m, -.28, .62, z, 4, .46, .36, .27, kind="red", ends="#2f7f7a"), market.picking_crate(m, .27, .6, z, -6, .46, .36, .27, kind="lime", ends="#a53a30")
    for x, y, turn, tint in ((-.16, 1.62, 80, "#c9b489"), (.14, 1.72, 100, "#b99f74"), (.0, 1.68, 90, "#d3c3a0")):
        cloth.sack(m, x, y, z + (.17 if x == 0 else 0), .58, .34, .19, turn, tint)
    marks.can(m, -.3, -2.45, floor_of(h, .12), 80, "#3b6ea0")
    for s in (-1, 1):
        fender(m, h, s, .55), fender(m, h, s, -1.55)
    marks.painter(m, h)


def fender(m, h, side, y):
    """Half a moped tyre hung along her side."""
    x, top = h.rail(y)
    z = top - .22
    with h.on(m, y, z, side < 0), m.at(0, -.058, 0, tip=90):                     # flat to her planks, which lean out towards the rail
        lathe(m, "rubber", [(.1, .03), (.1, -.03), (.135, -.04), (.165, -.022), (.165, .022), (.135, .04), (.1, .03)], seg=12, limit=60)
    rod(m, "rope", (side * (x + .045), y, z + .125), (side * (x - .03), y, top + .03), .009, 4)


def awning(m, h, y=(-1.75, .95), high=1.56):
    """The cloth over her canes: sun bleached, sagging between them, patched once."""
    ys = np.linspace(*y, 4)
    canes(m, h, y, ys, high)
    t = np.linspace(math.radians(24), math.radians(156), 15)
    rows = np.linspace(y[0] - .14, y[1] + .2, 13)
    near = np.abs((rows[:, None] - ys[None])).min(1)
    wide = np.array([h.rail(float(np.clip(v, *y)))[0] for v in rows])[:, None]
    z0 = .9
    lift = (high - z0) * np.sin(t) ** .7
    net = np.stack(np.broadcast_arrays(wide * 1.07 * np.cos(t), rows[:, None], z0 + lift + .022 - near[:, None] * .07 - .03 * (np.abs(np.cos(t)) > .85) * np.sin(rows[:, None] * 13)), -1)
    shade = np.where((np.arange(14) % 2)[:, None], marks._light("#e6dcc2"), marks._light("#b5503c"))
    for k in range(14):
        m.both("canvas", net[:, k:k + 2], uv=net[:, k:k + 2, :2] * 1.2, tint=np.tile(shade[k], (26, 1)), thick=.006, under=np.tile(shade[k] * .8, (26, 1)))
    m.both("canvas", net[3:6, 3:6] + (.006, 0, .006), tint="#6f93a8", thick=.002)


def canes(m, h, y, ys, high):
    """Canes bent from rail to rail, tied to long ones, and the ropes that hold them fore and aft."""
    a = np.linspace(math.radians(8), math.radians(172), 9)
    for v in ys:
        x, z = h.rail(v)
        ring = [(x - .02, v, z - .12), (x, v, z + .22), *((x * 1.02 * math.cos(t), v, z + .3 + (high - z - .3) * math.sin(t) ** .7) for t in a), (-x, v, z + .22), (.02 - x, v, z - .12)]
        tube(m, "bare", ring, .017, 5, tint="#d2b982")
    for s in (-1, 0, 1):
        rod(m, "bare", (s * .6, y[0] - .1, high - .215 if s else high - .022), (s * .6, y[1] + .12, high - .215 if s else high - .022), .014, 5, tint="#c9b07a")
    for s in (-1, 1):
        for v in (y[0], y[1]):
            x, z = h.rail(v)
            rod(m, "rope", (s * x * .98, v, z + .32), (s * x * 1.02, v - .2 if v < 0 else v + .2, z + .03), .006, 3)


def longtail(m, h):
    """A water pump's engine on a swivel, with a shaft two metres long: island mechanics' answer to the price of outboards."""
    z = float(h.net[-1, 0, 2]) + .02
    with m.at(0, -3.2, z):
        rod(m, "rust", (0, .01, -.05), (0, .01, .14), .03, 8)
        box(m, "steel", (-.14, -.03, -.01), (.14, .07, .03), .006, tint="charcoal")
        with m.at(0, 0, .2, tip=16):
            box(m, "steel", (-.13, -.16, -.03), (.13, .46, .0), .006, tint="#2f5b94")
            box(m, "iron", (-.1, .02, 0), (.1, .24, .2), .02, tint="grey")
            for k in range(4):
                box(m, "iron", (-.135, .04, .07 + k * .035), (.135, .22, .082 + k * .035), .003, tint="silver")
            box(m, "steel", (-.14, -.03, .22), (.14, .26, .34), .035, tint="#a53a30")
            with m.at(0, .25, .11, tip=-90):
                lathe(m, "steel", [(0, -.01), (.1, -.01), (.115, .02), (.115, .07), (.07, .09), (0, .09)], seg=12, tint="#a53a30")
            tube(m, "rust", [(.1, .1, .15), (.2, .1, .15), (.21, .0, .18), (.21, -.14, .2)], .02, 6)
            tube(m, "steel", [(.08, .4, .0), (.1, .62, .12), (.1, .9, .2)], .014, 6, tint="charcoal")
            rod(m, "rubber", (.1, .88, .195), (.1, 1.06, .25), .019, 6)
            rod(m, "steel", (0, -.14, .03), (0, -.98, -.34), .022, 7, tint="silver")
            marine_more.propeller(m, 0, -1.0, -.35, .1, tint="silver", stuff="chrome")
            rod(m, "steel", (0, -.72, -.25), (0, -.95, -.47), .011, 5, tint="silver")
    with h.sheet(m, stern=True) as s:
        wear.stain(s, "oil", .1, .55, .3, .4, .8, marks.PROUD)
