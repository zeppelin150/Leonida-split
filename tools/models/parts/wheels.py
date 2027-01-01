"""Things on wheels that people push and pedal: a bicycle, a moped, a hand cart, a wheelbarrow, a boat trailer, a shopping trolley.

Each stands on z = 0 with its middle at the origin and rolls along x, front at +x. Only the boat trailer lies along y, its tongue to +y like the bows of the hulls.
"""
import functools
import math

import numpy as np

from shop.colour import mix, shade
from shop.mesh import Model, unit
from shop.solids import beam, box, lathe, rod, tube

from .bodies import flow
from .cloth import sheet
from .fittings import loop
from .household import crate


# wheels -------------------------------------------------------------------------------------------------------

def _on_axle(m, x, y, z):
    """The frame of a wheel: z along its axle, towards -y."""
    return m.facing((x, y, z), (1, 0, 0), (0, 0, 1))


def spoked(m, x=0., y=0., z=.33, r=.33, fat=.025, spokes=14, metal="chrome", tint="silver", rubber="black", plain=False):
    """A bicycle wheel, its axle along y. 270 triangles, or 140 with plain=True. fat is half the width of its tyre."""
    with _on_axle(m, x, y, z):
        if plain:
            lathe(m, "rubber", [(r - fat * 2.2, -fat * .6), (r - fat * .6, -fat), (r - fat * .6, fat), (r - fat * 2.2, fat * .6), (r - fat * 2.2, -fat * .6)], seg=14, limit=200, tint=rubber)
        else:
            lathe(m, "rubber", [(r - fat * 1.9, -fat * .55), (r - fat * .9, -fat), (r, 0), (r - fat * .9, fat), (r - fat * 1.9, fat * .55)], seg=18, limit=200, tint=rubber)
            lathe(m, metal, [(r - fat * 1.8, fat * .56), (r - fat * 2.6, 0), (r - fat * 1.8, -fat * .56)], seg=18, limit=30, tint=tint)
        _spokes(m, 6 if plain else spokes, .018, r - fat * 2.2, .0032 if plain else .0022, tint)
        rod(m, metal, (0, 0, -.045), (0, 0, .045), .019, 5 if plain else 7, tint=tint)


def _spokes(m, n, inner, outer, half, tint):
    """Flat wires from a hub to a rim, leaning to one side and the other in turn."""
    a = np.arange(n) * 2 * math.pi / n + .1
    way, across = np.stack([np.cos(a), np.sin(a), 0 * a], -1), np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * half
    hub, rim = way * inner + np.array((0, 0, 1)) * (np.where(np.arange(n) % 2, -1, 1) * .03)[:, None], way * outer
    m.quads("spoke", np.stack([hub - across, rim - across, rim + across, hub + across], 1), tint=tint)


def _guard(m, x, z, r, a, b, wide, tint, stuff="tin", n=6):
    """A mudguard round a wheel from one angle to another, a little hollow. 4 triangles for each of its n pieces."""
    t = np.radians(np.linspace(a, b, n + 1))
    rim = lambda k, y: np.stack([x + (r + k) * np.cos(t), 0 * t + y, z + (r + k) * np.sin(t)], -1)
    m.grid(stuff, np.stack([rim(-.014, -wide), rim(0, 0), rim(-.014, wide)], 1), tint=tint)


# a bicycle ----------------------------------------------------------------------------------------------------

FRAMES = {  # each kind's tubes that lie in the middle: points and half thickness
    "cruiser": (([(-.07, .3), (.1, .33), (.29, .46), (.415, .63)], .0175), ([(.395, .75), (.14, .745), (-.19, .635)], .016), ([(.405, .69), (.14, .66), (-.16, .52)], .012)),
    "step": (([(-.07, .3), (.1, .31), (.28, .45), (.41, .655)], .0185), ([(-.14, .46), (.02, .43), (.2, .5), (.4, .715)], .0145)),
}

STAYS = {"cruiser": [(-.185, .016, .635), (-.37, .042, .55), (-.54, .05, .33)], "step": [(-.15, .016, .5), (-.54, .05, .33)]}           # from the saddle to the back wheel


def bicycle(m, x=0., y=0., z=0., turn=0., tint="teal", kind="cruiser", lean=7., stand=True, basket=None, rack=None, rust=0., flat=False, seat="umber", size=1., plain=False):
    """A beach bicycle along x, front at +x, 1.8 m long. 1,300 triangles, or 640 with plain=True. kind: cruiser with a swooping frame, or step to step through. It
    leans over to its +y side: 7 degrees on its stand; against a wall stand=False and lean=10 or -10. basket: wicker or wire, on the bars; rack: True or
    crate, over the back wheel. rust from 0 to 1 eats chrome and paint; flat lets the air out of the front tyre. size .7 is a child's."""
    with m.at(x, y, z, turn=turn, size=size), m.at(z=-.018 * flat, tip=-lean, lean=1.9 * flat):
        paint = mix(tint, "#6b4a35", rust * .55) if rust else tint
        metal = functools.partial(_bare, m, rust)
        _roll(m, metal, flat, plain, paint), _frame(m, kind, paint, plain), _steer(m, metal, seat, plain), _saddle(m, metal, seat, plain)
        extras = (_drive, not plain, paint), (_kickstand, stand, lean), (_rack, rack, rack), (_basket, basket, basket)
        for draw, wanted, what in extras:
            if wanted:
                draw(m, metal, what)


def _bare(m, rust):
    """What a piece of bright metal is made of by now."""
    return dict(stuff="rust", tint=None) if rust and m.chance(rust) else dict(stuff="chrome", tint="silver")


def _kickstand(m, metal, lean):
    rod(m, a=(-.13, .035, .28), b=(-.19, .24, .012 + math.tan(math.radians(lean)) * .24), r=.009, seg=5, **metal())


def _roll(m, metal, flat, plain, paint):
    """Both wheels with their mudguards."""
    for x in (-.54, .56):
        kit, look = Model("wheel", 1), metal()
        spoked(kit, z=0., metal=look["stuff"], tint=look["tint"], plain=plain)
        for stuff, pile in kit.piles.items():
            p, n, uv, c, t = pile.whole()
            if flat and x > 0 and stuff == "rubber":                                       # it stands on its rim, the tyre squeezed out beside it
                low = np.clip(-.27 - p[:, 2], 0, None)
                p = np.stack([p[:, 0], p[:, 1] * (1 + low * 16), np.maximum(p[:, 2], -.292)], -1)
            m.put(stuff, p + (x, 0, .33), t, n, uv, tint=c[:, :3])
        if not plain:
            _guard(m, x, .33, .352, *((62, 200) if x < 0 else (20, 150)), .032, paint)


def _frame(m, kind, paint, plain):
    seg, look = 4 if plain else 5, dict(tint=paint)
    lines = [([(x, 0, z) for x, z in points], r) for points, r in FRAMES[kind][:3 - plain]] + [([(-.07, 0, .3), (-.2, 0, .7)], .0155)]
    for s in (-1, 1):
        lines += [([(-.07, s * .03, .3), (-.54, s * .05, .33)], .0095), ([(x, s * y, z) for x, y, z in STAYS[kind]], .0085), ([(.43, s * .036, .6), (.475, s * .046, .47), (.56, s * .05, .33)], .0115)]
    for points, r in lines:
        tube(m, "enamel", points if plain or len(points) < 3 else flow(points, len(points) + 1), r, seg, **look)
    rod(m, "enamel", (.43, 0, .59), (.385, 0, .79), .021, seg + 1, tint=paint), rod(m, "enamel", (-.07, -.04, .3), (-.07, .04, .3), .025, seg + 1, tint=paint)
    box(m, "enamel", (.405, -.05, .59), (.452, .05, .612), bevel=0, tint=paint)


def _steer(m, metal, seat, plain):
    """Wide bars swept back to the rider, and their grips."""
    look, half = metal(), [(.07, .33, .978), (.2, .34, 1.), (.33, .24, 1.02), (.372, .08, .93)]
    rod(m, a=(.385, 0, .78), b=(.365, 0, .93), r=.0135, seg=5, **look)
    tube(m, points=[(x, -y, z) for x, y, z in half] + half[::-1], r=.011, seg=4 if plain else 5, end="none", **look)
    for s in (-1, 1):
        rod(m, "plastic", (.2, s * .34, 1.), (.065, s * .3295, .977), .0165, 5 if plain else 6, tint=seat)


def _saddle(m, metal, tint, plain):
    """A broad saddle on its post and springs."""
    rod(m, a=(-.2, 0, .69), b=(-.222, 0, .87), r=.0125, seg=5, end="none", **metal())
    x, w, z = np.array([(-.15, .055, .93), (-.125, .1, .94), (-.06, .112, .927), (.02, .07, .915), (.09, .028, .913), (.13, .015, .905)]).T
    across, drop = np.array([1, .86, .45, -.45, -.86, -1]), np.array([.05, .012, 0, 0, .012, .05])
    if plain:
        x, w, z, across, drop = x[[0, 2, 5]], w[[0, 2, 5]], z[[0, 2, 5]], across[[0, 1, 4, 5]], drop[[0, 1, 4, 5]]
    top = np.stack(np.broadcast_arrays((x - .2)[:, None], w[:, None] * across, z[:, None] - drop * (.4 + 5 * w[:, None])), -1)
    m.grid("plastic", top, tint=tint)
    m.grid("rubber", np.stack([top[:, -1], top[:, 0]], 1), tint="charcoal")
    ends, half = (top[0], top[-1][::-1]), len(across) // 2
    m.quads("plastic", [[e[k], e[-1 - k], e[-2 - k], e[k + 1]] for e in ends for k in range(half - 1)], tint=tint)
    for s in (-1, 1) if not plain else ():
        rod(m, a=(-.315, s * .05, .835), b=(-.32, s * .055, .9), r=.016, seg=6, **metal())
        rod(m, a=(-.222, 0, .86), b=(-.315, s * .05, .84), r=.006, seg=4, end="none", **metal())


def _drive(m, metal, paint):
    """Cranks, pedals, chain and its guard, on the right as on every bicycle."""
    a = np.linspace(0, 2 * math.pi, 13)[:-1]
    ring = np.stack([-.07 + .088 * np.cos(a), 0 * a - .05, .3 + .088 * np.sin(a)], -1)
    m.put("spoke", ring, np.array([(0, k, k + 1) for k in range(1, 11)]), tint="silver")
    high, low = [(-.57, .37), (-.35, .405), (-.1, .425), (.01, .385), (.035, .3)], [(-.57, .3), (-.35, .34), (-.1, .36), (-.02, .33), (.0, .29)]
    m.grid("tin", np.array([[(x, -.064, z) for x, z in row] for row in (low, high)]), tint=shade(paint, .85))
    m.quads("tin", [[(-.545, -.05, .288), (-.07, -.05, .212), (-.07, -.05, .224), (-.545, -.05, .3)]], tint="black")
    for s in (-1, 1):
        foot = np.array((-.07 - s * .135, s * .078, .3 + s * .09))
        rod(m, a=(-.07, s * .066, .3), b=foot, r=.0085, seg=4, **metal())
        box(m, "rubber", foot + (-.045, -.04 + s * .05, -.012), foot + (.045, .04 + s * .05, .012), bevel=0, tint="charcoal")
    box(m, "plastic", (-.893, -.03, .4), (-.876, .03, .445), bevel=0, tint="red")


def _rack(m, metal, what):
    look = dict(end="none", seg=4, r=.0055, **metal())
    for s in (-1, 1):
        rod(m, a=(-.25, s * .065, .722), b=(-.78, s * .065, .722), **dict(look, end="flat")), rod(m, a=(-.7, s * .065, .722), b=(-.545, s * .062, .35), **look)
    for x in (-.28, -.44, -.6, -.76):
        rod(m, a=(x, -.065, .722), b=(x, .065, .722), **look)
    if what == "crate":
        crate(m, -.53, 0, .728, 0, .4, .3, .24, lid=False)


BASKETS = {"wicker": dict(stuff="wicker", tint=None), "wire": dict(stuff="wires", tint="silver")}


def _basket(m, metal, kind):
    """A basket before the bars, wider at its brim, seen into from above."""
    low, top = (np.array([(x0, -y, z), (x1, -y, z), (x1, y, z), (x0, y, z)]) for x0, x1, y, z in ((.45, .63, .12, .79), (.41, .71, .165, 1.01)))
    thin, mid = np.array((.985, .985, 1)), np.array((.55, 0, 0))
    faces = [np.array([low[k], low[k - 3], top[k - 3], top[k]]) for k in range(4)] + [low[::-1]]
    if kind == "wicker":                                                                    # wire is seen through, wicker needs a face inside as well
        faces += [((q - mid) * thin + mid + (0, 0, .004 * (k == 4)))[::-1] for k, q in enumerate(faces)]
    m.quads(q=faces, **BASKETS[kind])
    r, look = (.006, metal()) if kind == "wire" else (.011, dict(stuff="wicker", tint="sand"))
    loop(m, points=top, r=r, seg=4, **look)


# a barrow and a cart ------------------------------------------------------------------------------------------

def rolling(m, x=0., y=0., z=.19, r=.19, fat=.045, hub="silver", plain=False):
    """A small wheel with a rubber tyre on a pressed steel hub, its axle along y. 220 triangles, or 100 with plain=True."""
    edge = [(.62, .7), (.86, 1), (1, 0)] if plain else [(.6, .78), (.92, .96), (1, .5)]
    dish = [(0, .72), (.68, .72)] if plain else [(0, .9), (.48, .45), (.68, .75)]
    ring = [(r * a, -fat * b) for a, b in edge] + [(r * a, fat * b) for a, b in edge[::-1][plain:]]
    with _on_axle(m, x, y, z):
        lathe(m, "rubber", ring, seg=10 if plain else 14, limit=50, tint="black")
        for s in (-1, 1):
            lathe(m, "steel", [(r * a, s * fat * b) for a, b in dish][::-s], seg=10 if plain else 14, limit=30, tint=hub)


def _heap(m, stuff, x, half_x, half_y, z, high, tint=None):
    """Something loose, heaped in a box. 50 triangles."""
    u = np.linspace(-1, 1, 6)
    a, b = np.meshgrid(u, u, indexing="ij")
    top = np.clip(1 - np.maximum(np.abs(a), np.abs(b)) ** 2.5, 0, 1) * (1 + .18 * np.sin(a * 5 + b * 3))
    round_x, round_y = np.sqrt(1 - .35 * b * b), np.sqrt(1 - .35 * a * a)                      # without corners, so that it lies inside a pan without corners
    m.grid(stuff, np.stack([x + a * half_x * round_x, -b * half_y * round_y, z + top * high], -1), tint=tint)


PAN = ((-.3, .14, .437), (-.25, .2, .432), (.16, .17, .42), (.22, .11, .42)), ((-.5, .22, .655), (-.43, .33, .66), (.4, .29, .715), (.5, .19, .72))        # one side of its floor and of its rim


def wheelbarrow(m, x=0., y=0., z=0., turn=0., tint="green", load=None, nose=False, plain=False):
    """A builder's barrow along x, its wheel at +x, 1.7 m long. 510 triangles, or 300 with plain=True. load: a loose stuff to heap in it, soil, sand or gravel;
    nose=True stands it on its nose with its open side to a wall that runs along y at x."""
    with m.at(x, y, z, turn=turn), m.at(**dict(x=-.852, z=.622, lean=70) if nose else {}):
        rolling(m, .52, 0, .19, .19, .045, "silver", plain)
        low, top = (np.array([*half, *((a, -b, c) for a, b, c in half[::-1])]) for half in PAN)
        m.grid("tin", np.stack([np.concatenate([q, q[:1]])[::-1] for q in (low, top)]), tint=tint)
        m.quads("tin", [low[[0, 1, 6, 7]], low[[1, 2, 5, 6]], low[[2, 3, 4, 5]]], tint=tint)
        loop(m, "steel", top, .009, 3 if plain else 4, tint)
        _handles(m, plain)
        if load:
            _heap(m, load, -.005, .38, .255, .59, .17)


def _handles(m, plain):
    """What the pan lies on: two shafts with their wedges, the legs, and the hoop before the wheel."""
    for s in (-1, 1):
        beam(m, "bare", (.56, s * .065, .2), (-.9, s * .29, .56), .036, .036, bevel=0, tint="#b59a72"), beam(m, "bare", (.15, s * .128, .3), (.15, s * .128, .42), .024, .08, up=(1, 0, 0), bevel=0, end="none", tint="#b59a72")
        rod(m, "rubber", (-.8, s * .2745, .5355), (-.94, s * .296, .57), .027, 6, tint="black")
        tube(m, "steel", [(-.16, s * .176, .37), (-.33, s * .2, .012), (-.47, s * .222, .45)], .011, 4 if plain else 5, end="none", tint="charcoal")
    if not plain:
        rod(m, "steel", (-.288, -.193, .1), (-.288, .193, .1), .008, 5, end="none", tint="charcoal")
        tube(m, "steel", [(.5, -.085, .2), (.69, -.085, .24), (.745, -.05, .25), (.745, .05, .25), (.69, .085, .24), (.5, .085, .2)], .01, 5, end="none", tint="charcoal")


def _wooden(m, x, y, r, tint, plain):
    """A wooden wheel with an iron tyre. 290 triangles, plain 180."""
    seg, n = (12, 6) if plain else (16, 8)
    with _on_axle(m, x, y, r):
        edge = (r, .024) if plain else (r - .005, .022)
        lathe(m, "paint", [edge, (r - .06, .02), (r - .06, -.02), (edge[0], -edge[1])], seg=seg, limit=30, tint=tint)
        lathe(m, "rust", [(r - .012, -.02), (r, -.024), (r, .024), (r - .012, .02)][plain:4 - plain], seg=seg, limit=30)
        for a in np.arange(n) * 2 * math.pi / n:
            beam(m, "paint", (math.cos(a) * .05, math.sin(a) * .05, 0), (math.cos(a) * (r - .05), math.sin(a) * (r - .05), 0), .034, .024, up=(0, 0, 1), bevel=0, end="none", tint=tint)
        rod(m, "paint", (0, 0, -.07), (0, 0, .07), .062, 6 if plain else 8, tint=tint)
        if not plain:
            rod(m, "iron", (0, 0, -.085), (0, 0, .085), .022, 6, tint="charcoal")


def hand_cart(m, x=0., y=0., z=0., turn=0., tint="teal", wheels="red", sides=True, wood=None, plain=False):
    """A cart to push to market, front at +x: two big wooden wheels, a bed of boards 1.5 x .76 at .66, two shafts and props to rest on. 1,020 triangles, or 670 with
    plain=True. sides=False leaves the slatted sides off. wood is a stuff for the bed in place of paint."""
    board, look = wood or "paint", dict(bevel=0, vary=.07, tint=None if wood else tint)
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            _wooden(m, .08, s * .5, .38, wheels, plain)
            beam(m, board, (.75, s * .3, .6), (-.8, s * .3, .6), .05, .09, **look), beam(m, board, (-.78, s * .3, .605), (-1.45, s * .27, .8), .042, .05, **look)
            beam(m, board, (-.62, s * .27, .56), (-.66, s * .27, 0), .05, .04, **look)
        rod(m, "iron", (.08, -.46, .38), (.08, .46, .38), .018, 6, end="none", tint="charcoal"), beam(m, board, (.08, -.36, .47), (.08, .36, .47), .07, .17, **look)
        rod(m, "varnish", (-1.43, -.3, .795), (-1.43, .3, .795), .018, 6)
        for k in range(5):
            beam(m, board, (-.75, (k - 2) * .152, .6525), (.75, (k - 2) * .152, .6525), .146, .018, **look)
        if sides:
            _slatted(m, board, look, plain)


def _slatted(m, board, look, plain):
    """The sides of a cart: posts at the corners and two rails all round."""
    for a, b in ((-.735, -.36), (.735, -.36), (.735, .36), (-.735, .36)):
        beam(m, board, (a, b, .6), (a, b, .98), .04, .04, **look)
    for high in (.82,) if plain else (.76, .9):
        for s in (-1, 1):
            beam(m, board, (-.77, s * .39, high), (.77, s * .39, high), .018, .09, **look), beam(m, board, (s * .765, -.38, high), (s * .765, .38, high), .018, .09, **look)


# a trolley from the supermarket -------------------------------------------------------------------------------

def trolley(m, x=0., y=0., z=0., turn=0., tint="red", rust=0., lie=False):
    """A wire shopping trolley, front at +x, 1 m long. 430 triangles. rust from 0 to 1 eats its chrome; lie=True leaves it on its side in the grass."""
    with m.at(x, y, z, turn=turn), m.at(**dict(z=.2385, tip=88.2) if lie else {}):
        metal = functools.partial(_bare, m, rust)
        low, top = np.array([(-.34, -.2, .5), (.36, -.155, .55), (.36, .155, .55), (-.34, .2, .5)]), np.array([(-.44, -.265, 1.), (.5, -.205, .9), (.5, .205, .9), (-.44, .265, 1.)])
        wire = dict(stuff="wires", tint="rust" if rust > .6 else "silver")
        m.quads(q=[[low[k], low[k - 3], top[k - 3], top[k]] for k in range(4)] + [low[::-1]], **wire)
        m.quads(q=[[(-.3, -.19, .2), (.34, -.15, .17), (.34, .15, .17), (-.3, .19, .2)], [(-.18, -.235, .72), (-.18, .235, .72), (-.24, .25, .975), (-.24, -.25, .975)]], **wire)
        for ring in (low, top):
            loop(m, points=ring, r=.0065, seg=4, **metal())
        for s in (-1, 1):
            tube(m, points=[(-.5, s * .25, 1.03), (-.43, s * .262, .99), (-.37, s * .225, .5), (-.4, s * .225, .17), (-.3, s * .215, .135), (.38, s * .165, .125)], r=.011, seg=5, **metal())
            rod(m, a=(.37, s * .16, .13), b=(.35, s * .155, .55), r=.007, seg=4, end="none", **metal())
            _castor(m, -.36, s * .22), _castor(m, .35, s * .16)
        rod(m, "plastic", (-.5, -.27, 1.03), (-.5, .27, 1.03), .016, 7, tint=tint), box(m, "plastic", (-.415, -.235, .87), (-.4, .235, .99), bevel=0, tint=tint)


def _castor(m, x, y, r=.055, high=.125):
    """A little wheel in its fork under trolleys and boxes, its foot at 0. 48 triangles."""
    box(m, "steel", (x - .03, y - .017, r), (x + .03, y + .017, high), bevel=0, tint="grey")
    with _on_axle(m, x - .014, y, r):
        lathe(m, "rubber", [(0, -.012), (r, -.012), (r, .012), (0, .012)], seg=9, limit=40, tint="charcoal")


# a trailer for a boat -----------------------------------------------------------------------------------------

def trailer(m, x=0., y=0., z=0., turn=0., long=5.6, wide=1.9, tint=None, rust=.3):
    """A boat trailer along y, its tongue to +y like the bows of the hulls, resting on its jack. 1,250 triangles. She lies on two carpeted bunks .62 high and .9 apart,
    her keel over rollers at .53: for a skiff take long=6.4 and draw her with m.at(0, .4, .72). long is from coupling to tail lights, 3.5 or more, wide over the wheels.
    Dull galvanised grey where tint gives no paint; rust from 0 to 1 browns it."""
    stuff, back, head, half = "steel", -long * .42, long * .58, wide / 2 - .3
    near = min(1., head - 1.6)                                       # where the frame begins to draw together
    look = dict(bevel=0, cut=9., tint=mix(tint or "silver", "#6b4a35", rust * .25), vary=.08)
    with m.at(x, y, z, turn=turn):
        beam(m, stuff, (0, head - .1, .46), (0, back + .05, .46), .08, .1, **dict(look, bevel=.006))
        for s in (-1, 1):
            tube(m, stuff, [(s * .035, head - 1.1, .46), (s * half, near, .46), (s * half, back, .46)], .045, 4, tint=look["tint"])
            _bunk(m, s * .45, back, near, stuff, look), _axle_end(m, s, half, -long * .1, wide, tint, look)
            box(m, "plastic", (s * half - .07, back - .05, .43), (s * half + .07, back - .01, .5), bevel=0, tint="red")
        for at in (near, -.35, back + .06):
            beam(m, stuff, (-half, at, .43), (half, at, .43), .06, .06, **look)
        beam(m, "iron", (-wide / 2 + .1, -long * .1, .29), (wide / 2 - .1, -long * .1, .29), .05, .05, bevel=0, end="none", tint="charcoal")
        for at in (near, back + .06):
            _roller(m, 0, at, .485)
        _winch(m, head - 1.15, stuff, look), _jack(m, head - .5, stuff, look), _coupling(m, head, rust)


def _roller(m, x, y, z, r=.045, half=.08, tint="black"):
    """A rubber keel roller on a pin along x, waisted so that she finds her middle. 42 triangles."""
    with m.facing((x, y, z), (0, 1, 0), (0, 0, 1)):
        lathe(m, "rubber", [(0, -half), (r, -half), (r * .6, 0), (r, half), (0, half)], seg=7, limit=60, tint=tint)


def _bunk(m, x, back, near, stuff, look):
    beam(m, "foam", (x, back + .01, .597), (x, near + .15, .597), .1, .046, bevel=0, cut=9., tint="charcoal")
    for at in (near, -.35, back + .06):
        beam(m, stuff, (x, at, .43), (x, at, .58), .05, .05, end="none", **look)


def _axle_end(m, s, half, y, wide, tint, look):
    """A wheel with its spring and its mudguard."""
    with m.at(s * (wide / 2 - .1), y, 0, turn=90):
        rolling(m, 0, 0, .29, .29, .08, "white" if tint else "silver")
        _guard(m, 0, .29, .35, 15, 165, .1, look["tint"])
    for a, b in ((-.4, 0), (0, .4)):
        beam(m, "iron", (s * (half + .01), y + a, .4 if a else .325), (s * (half + .01), y + b, .4 if b else .325), .05, .022, bevel=0, tint="charcoal")
    beam(m, "steel", (s * half, y, .5), (s * (wide / 2 - .03), y, .625), .05, .012, **look)


def _winch(m, y, stuff, look):
    """The post that holds her bow: a rubber stop, a drum of strap and its crank."""
    beam(m, stuff, (0, y, .5), (0, y + .1, 1.05), .06, .06, **dict(look, bevel=.006)), box(m, "rubber", (-.06, y - .14, .93), (.06, y + .06, 1.), bevel=.012, tint="charcoal")
    for s in (-1, 1):
        beam(m, "steel", (s * .05, y + .02, .74), (s * .05, y + .22, .8), .01, .09, bevel=0, tint="silver")
    rod(m, "plastic", (-.045, y + .17, .785), (.045, y + .17, .785), .038, 7, end="none", tint="yellow")
    tube(m, "chrome", [(.05, y + .17, .785), (.1, y + .17, .785), (.11, y + .3, .7)], .008, 4, tint="silver"), rod(m, "rubber", (.1, y + .3, .7), (.19, y + .3, .7), .014, 5, tint="black")


def _jack(m, y, stuff, look):
    """What its tongue rests on: a tube with a crank on top and a small wheel below."""
    rod(m, stuff, (-.09, y, .3), (-.09, y, .8), .03, 7, tint=look["tint"]), rod(m, "steel", (-.09, y, .1), (-.09, y, .32), .022, 6, end="none", tint="silver")
    beam(m, stuff, (-.1, y, .46), (-.03, y, .46), .06, .07, **look), tube(m, "chrome", [(-.09, y, .8), (-.09, y, .84), (-.2, y, .84), (-.2, y, .9)], .008, 4, tint="silver")
    with m.at(-.09, y, 0, turn=90):
        _castor(m, .014, 0, .075, .15)


def _coupling(m, head, rust):
    """The cup that goes over the ball of a car, and its lever."""
    box(m, "rust" if rust > .5 else "steel", (-.045, head - .28, .44), (.045, head - .04, .54), bevel=.01, tint=None if rust > .5 else "charcoal")
    with m.at(0, head - .045, .43):
        lathe(m, "steel", [(.03, 0), (.048, 0), (.05, .07), (.03, .1), (0, .105)], seg=8, limit=50, tint="charcoal")
    beam(m, "steel", (0, head - .07, .55), (0, head - .24, .6), .025, .012, bevel=0, tint="silver")


# a moped ------------------------------------------------------------------------------------------------------

def _loft(m, stuff, rings, n=10, square=2.6, **look):
    """A closed shell drawn through rings (x, half its width, low, high) from front to back. square 2 is round, more is boxier."""
    a = np.radians(np.linspace(-90, 270, n + 1))
    c, s = (np.sign(v) * np.abs(v) ** (2 / square) for v in (np.cos(a), np.sin(a)))
    x, w, low, high = np.array(rings, float).T
    p = np.stack([np.broadcast_to(x, (n + 1, len(x))), w * c[:, None], (low + high) / 2 + (high - low) / 2 * s[:, None]], -1)
    m.grid(stuff, p, **look)
    for ring in (p[:-1, 0], p[:-1, -1][::-1]):
        m.put(stuff, ring, np.array([(0, k, k + 1) for k in range(1, n - 1)]), **look)


MOPED = {  # shells: half width, low and high at each x, front to back
    "body": [(-.07, .05, .28, .6), (-.13, .115, .27, .7), (-.34, .185, .26, .725), (-.62, .195, .3, .715), (-.84, .13, .42, .68), (-.95, .045, .53, .62)],
    "seat": [(-.05, .06, .66, .765), (-.1, .115, .65, .8), (-.36, .135, .68, .798), (-.43, .135, .68, .82), (-.72, .122, .65, .818), (-.8, .07, .655, .79)],
    "head": [(.5, .055, .93, 1.045), (.475, .078, .91, 1.065), (.4, .07, .925, 1.05), (.33, .03, .96, 1.02)],
}


def moped(m, x=0., y=0., z=0., turn=0., tint="aqua", seat="umber", cover=None, rust=0., plain=False):
    """A scooter of 50 cc along x, front at +x, upright on its stand, 1.8 m long. 1,200 triangles, or 610 with plain=True. cover: the paint of a dust sheet that is
    thrown over it, 580 triangles with what shows below. rust from 0 to 1 eats chrome and paint."""
    metal, paint = functools.partial(_bare, m, rust), mix(tint, "#6b4a35", rust * .5) if rust else tint
    with m.at(x, y, z, turn=turn):
        for at in (-.6, .62):
            rolling(m, at, 0, .215, .215, .05, "silver", plain or bool(cover))
        for s in (-1, 1):
            rod(m, a=(-.34, s * .09, .3), b=(-.37, s * .14, .008), r=.011, seg=5, end="none", **metal())
        if cover:
            _dust_sheet(m, cover)
        else:
            _scooter(m, paint, seat, metal, plain)


def _scooter(m, paint, seat, metal, plain):
    n = 8 if plain else 10
    _loft(m, "enamel", MOPED["body"], n, tint=paint), _loft(m, "enamel", MOPED["head"], n, tint=paint), _loft(m, "plastic", MOPED["seat"], n, 3.2, tint=seat)
    _shield(m, paint, metal, plain), _fork(m, paint, metal, plain), _bars(m, metal, plain)
    box(m, "plastic", (-.965, -.045, .55), (-.935, .045, .6), bevel=0, tint="red")
    m.quads("tin", [[(-.925, .085, .41), (-.925, -.085, .41), (-.945, -.085, .535), (-.945, .085, .535)]], tint="white")                       # its number has come off
    if not plain:
        _mirrors(m, metal)


def _shield(m, paint, metal, plain):
    """The floor one's feet stand on and the shield before one's knees, curled back at its edges."""
    box(m, "enamel", (-.14, -.165, .225), (.34, .165, .26), bevel=0 if plain else .012, tint=paint)
    row, half, high = np.array([(.3, .165, .255), (.37, .2, .46), (.425, .19, .7), (.45, .1, .9)]).T
    u = np.array([1, 0, -1]) if plain else np.array([1, .6, 0, -.6, -1])
    m.grid("tin", np.stack(np.broadcast_arrays(row[:, None] - .07 * u * u, half[:, None] * u, high[:, None]), -1)[::-1, ::-1], tint=paint)
    if not plain:
        edge = [(a - .07, s * (b + .002), c) for s, k in ((1, 1), (-1, -1)) for a, b, c in list(zip(row, half, high))[::k]]
        tube(m, points=edge, r=.006, seg=3, end="none", **metal())


def _fork(m, paint, metal, plain):
    """Steering column, fork and mudguard."""
    n, across = (5, [(-.016, -.066), (0, 0), (-.016, .066)]) if plain else (7, [(-.06, -.07), (-.012, -.055), (0, 0), (-.012, .055), (-.06, .07)])
    rod(m, "enamel", (.52, 0, .36), (.415, 0, .95), .034, n, end="none", tint=paint)
    t = np.radians(np.linspace(8, 165, n))
    m.grid("tin", np.stack([np.stack([.62 + (.245 + r) * np.cos(t), 0 * t + w, .215 + (.245 + r) * np.sin(t)], -1) for r, w in across], 1), tint=paint)
    for s in (-1, 1):
        rod(m, a=(.53, s * .078, .38), b=(.62, s * .07, .215), r=.014, seg=4 if plain else 5, **metal())


def _bars(m, metal, plain):
    """Bars, grips and the glass of the lamp."""
    tube(m, points=[(.38, -.28, .998), (.415, -.1, 1.), (.415, .1, 1.), (.38, .28, .998)], r=.011, seg=4 if plain else 5, end="none", **metal())
    for s in (-1, 1):
        rod(m, "rubber", (.39, s * .22, .998), (.37, s * .35, .995), .017, 5 if plain else 6, tint="charcoal")
    a = np.linspace(0, 2 * math.pi, 9)[:-1]
    m.put("milky", np.stack([0 * a + .504, .045 * np.cos(a), .9875 + .047 * np.sin(a)], -1), np.array([(0, k, k + 1) for k in range(1, 7)]), tint="white")


def _mirrors(m, metal):
    """Two round mirrors, the brake levers and the exhaust: what makes it a moped and not a toy."""
    for s in (-1, 1):
        rod(m, a=(.395, s * .2, 1.), b=(.36, s * .27, 1.15), r=.005, seg=3, end="none", **metal()), rod(m, "chrome", (.37, s * .28, 1.19), (.352, s * .28, 1.188), .048, 8, tint="silver")
        rod(m, a=(.42, s * .16, 1.), b=(.425, s * .32, .99), r=.005, seg=3, end="none", **metal())
    tube(m, "steel", [(-.3, -.1, .24), (-.4, -.17, .2), (-.5, -.2, .2)], .016, 5, tint="charcoal"), rod(m, "steel", (-.48, -.2, .2), (-.9, -.205, .255), .038, 8, tint="charcoal")


SHEET = np.array([(-1.02, 0, .58), (-.95, .12, .65), (-.75, .17, .84), (-.35, .19, .845), (-.05, .22, .835), (.12, .26, .86), (.28, .34, 1.), (.38, .36, 1.05), (.5, .3, 1.055), (.62, .17, .9),
                  (.74, .08, .66), (.84, 0, .5)]).T                                            # what holds a dust sheet up: half width and height at each x


def _dust_sheet(m, tint, n=36):
    """A sheet that hangs from the bars and the saddle, in folds that end a hand above the ground."""
    t = np.linspace(0, 2 * math.pi, n + 1)
    x, side = -.09 + .93 * np.cos(t), np.sign(np.round(np.sin(t), 6))
    half, top = np.interp(x, SHEET[0], SHEET[1]), np.interp(x, SHEET[0], SHEET[2])
    fold = np.where(np.arange(n + 1) % 2, 1, -1) * np.append(m.dice.uniform(.3, 1, n), 0)
    fold[-1] = fold[0]
    hem, rim = np.stack([-.09 + 1.02 * np.cos(t), .41 * np.sin(t)], -1), np.stack([x, side * half], -1)
    rows = [np.stack([x * .97, side * half * share, top + lift], -1) for share, lift in ((0, .012), (.65, .006), (1, -.025))]
    for share, wave in ((.35, .035), (.7, .075), (1., .1)):
        flat = (rim * (1 - share) + hem * share) * (1 + wave * fold)[:, None]
        rows.append(np.stack([flat[:, 0], flat[:, 1], (top - .025) * (1 - share) + (.2 + .035 * np.sin(t * 3 + 1)) * share], -1))
    sheet(m, np.array(rows), "plain", tint)
