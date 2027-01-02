"""More for boats and docks: engines, steering gear, anchors, seats and awnings, fenders, ropes, winches, nets, traps and floats, fish boxes, rafts, oars, a dinghy.

+y is towards the bow. Small things stand on x, y, z; anchors, tyres and hanks of rope hang on a wall in its own frame, out is -y.
"""
import numpy as np

from shop import colour
from shop.mesh import Model, unit
from shop.outline import circle, grow, oblong, rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from .fittings import loop
from .marine import bent, dome, helm, house, light, line, pipe, pod, pulley, radar, slab, soft_corners, trim, whip, windscreen
from .rowboats import dinghy  # noqa: F401 (it is called as marine_more. too)


# engines and steering -----------------------------------------------------------------------------------------

def propeller(m, x=0., y=0., z=0., r=.16, blades=3, stuff="chrome", tint="mustard"):
    """A propeller whose shaft runs fore and aft, its boss pointing astern. 240 triangles."""
    with m.at(x, y, z, tip=90):
        lathe(m, stuff, [(0, -r * .3), (r * .2, -r * .3), (r * .24, 0), (r * .16, r * .3), (0, r * .42)], seg=8, tint=tint)
        k, u = np.linspace(0, 1, 5), np.linspace(-1, 1, 4)
        out = r * (.2 + .8 * k)
        wide, pitch = r * .42 * np.sin(np.pi * (.16 + .8 * k)) ** .7, np.radians(68 - 42 * k)
        p = np.stack([np.stack([np.sqrt(np.maximum(out ** 2 - (wide * v * np.cos(pitch)) ** 2, 0)), wide * v * np.cos(pitch), wide * v * np.sin(pitch)], -1) for v in u], 1)
        for b in range(blades):
            with m.at(turn=360 / blades * b):
                m.grid(stuff, np.concatenate([p[:, ::-1], p - .004 * (k < 1)[:, None, None] * (0, 0, 1), p[:, -1:]], 1), tint=tint)


def rudder(m, x=0., y=0., z=0., high=.9, long=.55, thick=.05, tint="oxblood", stuff="steel", angle=0.):
    """A rudder hung on its stock, whose foot is at x, y, z; the blade goes aft of it. 80 triangles."""
    with m.at(x, y, z, turn=angle):
        rings = [(0, thick / 2, long * .42, -long * .28), (high * .5, thick / 2, long * .5, -long * .3), (high, thick / 2, long * .5, -long * .3)]
        pod(m, stuff, rings, 10, tint=tint)
        rod(m, stuff, (0, 0, high), (0, 0, high * 1.45), thick * .8, 8, tint=tint)


def outboard(m, x=0., y=0., z=.5, big=False, tint=None, band="silver", tilt=0., turn=0.):
    """An outboard motor clamped to a transom whose top is at x, y, z; it hangs off astern (-y). Small ones have a tiller (890 triangles), big ones a tall cowl (1,100)."""
    tint = tint or ("white" if big else m.pick(("charcoal", "navy", "slate")))
    with m.at(x, y, z, turn=turn, size=1.75 if big else 1.):
        box(m, "steel", (-.1, -.05, -.16), (.1, .0, .02), .01, tint="charcoal")
        for s in (-1, 1):
            box(m, "steel", (s * .07 - .016, -.02, -.02), (s * .07 + .016, .075, .025), .005, tint="charcoal")
            rod(m, "chrome", (s * .07, .05, -.1), (s * .07, .13, -.1), .009, 5, tint="silver")
        with m.at(0, -.06, 0, tip=-tilt):
            _motor(m, big, tint, band, tint if big else "charcoal")


def _cowl(m, big, tint, band, leg):
    """The motor's cover. A big one has a cap that stands clear of the body, with a dark slot that opens towards the back to let the air in."""
    if not big:
        pod(m, "gelcoat", [(.02, .09, .13, -.13, 3), (.06, .115, .17, -.14, 3), (.12, .12, .18, -.145, 3)], 12, tint=leg)
        pod(m, "gelcoat", [(.12, .12, .18, -.145, 3), (.155, .125, .187, -.145, 3)], 12, False, tint=band)
        return pod(m, "gelcoat", [(.155, .125, .187, -.145, 3), (.24, .12, .18, -.15, 3.2), (.31, .112, .17, -.155, 3), (.35, .09, .14, -.16, 2.8), (.365, .05, .08, -.165, 2.5)], 12, tint=tint)
    pod(m, "gelcoat", [(.02, .1, .15, -.17, 3), (.05, .135, .2, -.185, 3), (.1, .15, .214, -.19, 3.2)], 18, tint="charcoal")
    low, top = (.125, .16, .225, -.19, 3.3, -.03), (.15, .161, .226, -.19, 3.35, -.06)                                                          # the band, which slopes
    for rings, paint in (([(.1, .149, .213, -.19, 3.2), low], tint), ([low, top], band), ([top, (.255, .16, .224, -.19, 3.4), (.28, .15, .214, -.19, 3.4), (.281, .13, .195, -.19, 3.4)], tint)):
        pod(m, "gelcoat", rings, 18, False, tint=paint)
    pod(m, "plastic", [(.279, .138, .202, -.19, 3.4), (.35, .138, .202, -.19, 3.4)], 18, False, tint="black")
    pod(m, "gelcoat", [(.302, .158, .226, -.19, 3.4, -.05), (.314, .166, .234, -.19, 3.4, -.05), (.366, .158, .226, -.186, 3.3, 0.), (.4, .135, .195, -.18, 3., .05), (.413, .08, .13, -.17, 2.6, .07)], 18, tint=tint)
    return None


def _motor(m, big, tint, band, leg):
    """The cover, the leg with its fin plate, the gear case, the skeg and the propeller."""
    _cowl(m, big, tint, band, leg)
    skin = "gelcoat" if big else "steel"
    rod(m, "steel", (0, 0, -.15), (0, 0, .03), .034, 7, tint="charcoal")
    pod(m, skin, [(-.52, .018, .075, -.12), (-.3, .024, .085, -.12), (-.08, .05, .1, -.12), (.03, .07, .11, -.12)], 10, False, tint=leg)
    slab(m, skin, [(-.07, -.3), (.07, -.3), (.075, -.12), (.03, -.01), (-.03, -.01), (-.075, -.12)], -.47, .012, .003, tint=leg)
    with m.at(0, -.13, -.6, tip=90):
        lathe(m, skin, [(0, -.17), (.022, -.15), (.04, -.07), (.042, .04), (.03, .12)], seg=8, tint=leg)
    pod(m, skin, [(-.6, .018, .07, -.12), (-.5, .016, .075, -.12)], 8, False, tint=leg)
    with m.facing((.006, 0, 0), (0, 1, 0), (-1, 0, 0)):
        plate(m, skin, [(-.2, -.63), (-.06, -.63), (-.14, -.76), (-.19, -.76)], .012, tint=leg)
    propeller(m, 0, -.26, -.6, .115, tint="silver" if big else "charcoal", stuff="chrome" if big else "steel")
    if not big:
        tube(m, "steel", [(0, .0, .07), (.01, .2, .1), (.02, .36, .12)], .014, 6, tint="charcoal")
        rod(m, "rubber", (.02, .35, .12), (.03, .5, .135), .019, 7)
        pod(m, "plastic", [(.2, .02, .012, -.335), (.23, .02, .012, -.335)], 6, tint="black")


# at anchor ----------------------------------------------------------------------------------------------------

def anchor(m, x=0., y=0., z=0., size=.8, kind="stock", tint="rust", stands=False):
    """An anchor hanging by its ring from x, y, z, flat to the wall behind it. 200 triangles. Kinds: stock (the old sort), ship (stockless). With stands=True
    z is the ground under it: to lean it on a wall, call it inside m.at(x, y, z, tip=12)."""
    stuff, look = ("rust", {"tint": "#b39c8e"}) if tint == "rust" else ("steel", {"tint": tint})
    arms, fat, out = {"stock": ([(-.36, -.66), (-.27, -.84), (0, -.97), (.27, -.84), (.36, -.66)], [.016, .035, .05, .035, .016], -.03),
                      "ship": ([(-.3, -.5), (-.27, -.86), (0, -.95), (.27, -.86), (.3, -.5)], [.02, .07, .09, .07, .02], -.13)}[kind]
    with m.at(x, y, z + (size if stands else 0), size=size):
        turn = np.linspace(0, 2 * np.pi, 9)
        loop(m, stuff, np.stack([np.cos(turn) * .07, 0 * turn, np.sin(turn) * .07 - .07], -1), .014, 5, **look)
        beam(m, stuff, (0, 0, -.12), (0, 0, -.95), .07, .05, taper=1.3, **look)
        if kind == "stock":
            rod(m, stuff, (-.42, 0, -.24), (.42, 0, -.24), .022, 6, **look)
        tube(m, stuff, [(a, (out + .01) * abs(a) / .3, b) for a, b in arms], fat, 7, **look)
        for s in (-1, 1):
            plate(m, stuff, [(s * .31, -.86), (s * .41, -.68), (s * .38, -.56), (s * .23, -.72)][::s], .035, y=out, **look)


def chain(m, points, link=.07, tint="rust"):
    """An anchor chain of fat links through points. 36 triangles a link, 18 links a metre at .07; fittings.chain() is for thin ones."""
    q = np.asarray(points, float)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    kit, a = Model("link", 1), np.linspace(0, 2 * np.pi, 7)
    loop(kit, "rust" if tint == "rust" else "zinc", np.stack([np.cos(a) * link * .5, np.sin(a) * link * .3, 0 * a], -1), link * .11, 3, tint=None if tint == "rust" else tint)
    for k, s in enumerate(np.arange(link * .4, far[-1], link * .78)):
        p, r = (np.array([np.interp(v, far, q[:, j]) for j in range(3)]) for v in (s - link * .3, s + link * .3))
        way = unit(r - p)
        side = unit(np.cross(way, (0, .05, 1.) if abs(way[2]) < .9 else (0, 1., 0)))
        with m.facing((p + r) / 2, way, side if k % 2 else np.cross(way, side)):
            m.place(kit, [(0, 0, 0)])


# ropes --------------------------------------------------------------------------------------------------------

def coil(m, x=0., y=0., z=0., r=.24, turns=4, layers=2, thick=.014, tint=None):
    """A rope coiled down flat, a little untidy, with its end lying out. 600 triangles."""
    a = np.linspace(0, 2 * np.pi * turns * layers, turns * layers * 9)
    k = a / a[-1]
    sway = np.abs((k * layers) % 2 - 1) if layers > 1 else k
    far = r * (1 - .55 * sway) * (1 + .03 * np.sin(a * .37 + m.rnd(0, 6)))
    p = np.stack([x + far * np.cos(a) + .012 * np.sin(a * .21), y + far * np.sin(a), z + thick * (1 + 1.5 * np.floor(k * layers * .999))], -1)
    way = m.rnd(0, 6.3)
    tail = p[0] + np.array([(.1 + .09 * np.cos(way + s * 2), -s, 0) for s in (.42, .32, .22, .11)])
    tube(m, "rope", np.concatenate([tail, p]), thick, 4, tint=tint)


def hank(m, x=0., z=1., y=0., long=.55, turns=5, thick=.012, tint=None):
    """A rope hung up in loops from a peg at x, z on a wall; out is -y. 480 triangles."""
    rod(m, "zinc", (x, y, z), (x, y - .1, z + .02), .012, 6)
    a = np.linspace(0, 2 * np.pi * turns, turns * 10 + 1)
    wide, drop = .09 + .02 * np.sin(a * .3), long * (.5 + .04 * np.sin(a * .41 + 1))
    tube(m, "rope", np.stack([x + wide * np.sin(a), y - .05 - .03 * np.cos(a * .5), z + .01 - drop + drop * np.cos(a)], -1), thick, 4, tint=tint)
    lathe(m, "rope", [(0, -.05), (.05, -.05), (.06, 0), (.05, .05), (0, .05)], x, y - .05, z - long * .3, seg=7, tint=tint)


TYRE = [(.58, -.3), (.6, -.42), (.78, -.5), (.93, -.43), (.99, -.3), (1., -.17), (.965, -.16), (.965, -.11), (1., -.1), (1., .1), (.965, .11), (.965, .16), (1., .17), (.99, .3), (.93, .43), (.78, .5),
        (.6, .42), (.58, .3), (.86, .3), (.9, 0), (.86, -.3), (.58, -.3)]          # across its tread and round its inside: shares of its radius and its width


def _tyre(m, x, y, z, r, plain):
    """An old tyre flat against the wall behind it, r thick; gives back its radius."""
    side, seg, tint = ([(.58, -.48), (1., -.34), (1., .34), (.58, .48), (.58, -.48)], 12, None) if plain else (TYRE, 26, "#57544f")
    with m.at(x, y - r * .55, z, tip=90):
        lathe(m, "rubber", np.array(side) * (r * 2.2, r), seg=seg, limit=50, tint=tint)
    return r * 2.2


def fender(m, top=(0, 0, 1.), low=.25, kind="sausage", r=.11, long=.55, tint="white", band="navy", plain=False, out=0.):
    """A fender hung by a rope from top, its middle at height low and out further than top. 200 triangles, a tyre 1,100; plain 140, a tyre 100: a pier carries it by the dozen.
    Kinds: sausage, ball, tyre (flat to the wall behind it, out is -y)."""
    x, y = top[0], top[1] - out
    half, seg = long / 2 if kind == "sausage" else r, 8 if plain else 12
    if kind == "tyre":
        half = _tyre(m, x, y, low, r, plain)
    else:
        a = np.radians([-90, -60, -30, 0, 0, 30, 60, 90] if kind == "sausage" else [-90, -60, -30, 0, 30, 60, 90])
        up = np.repeat([-1, 1], 4) * (half - r) if kind == "sausage" else 0
        lathe(m, "plastic", np.column_stack([r * np.cos(a), low + up + r * np.sin(a)]), x, y, seg=seg, limit=60, tint=tint)
        for s in (-1, 1):
            rod(m, "plastic", (x, y, low + s * (half - .03)), (x, y, low + s * (half + .05)), r * .3, 7, tint=band)
    line(m, (x, y, low + half), top, .008)


def winch(m, x=0., y=0., z=0., wide=1.2, r=.24, drums=2, tint="green"):
    """A deck winch: drums wound with wire between cheeks, gypsy heads at the ends, a gearbox and a brake. 800 triangles."""
    with m.at(x, y, z):
        box(m, "steel", (-wide / 2, -r * .9, 0), (wide / 2, r * .9, .07), .01, tint=tint)
        with m.at(0, 0, r + .14, lean=90):
            step = wide / drums
            for k in range(drums):
                at = -wide / 2 + step * (k + .5)
                w = step * .34
                lathe(m, "steel", [(0, at - w - .02), (r, at - w - .02), (r, at - w), (r * .5, at - w), (r * .5, at + w), (r, at + w), (r, at + w + .02), (0, at + w + .02)], seg=14, tint=tint)
                lathe(m, "rope", [(r * .74, at - w + .004), (r * .78, at), (r * .74, at + w - .004)], seg=14, tint="grey")
            lathe(m, "steel", [(0, -wide / 2 - .22), (.1, -wide / 2 - .22), (.065, -wide / 2 - .12), (.09, -wide / 2 - .02), (.05, wide / 2), (.05, wide / 2 + .04), (.09, wide / 2 + .04), (.065, wide / 2 + .13), (.1, wide / 2 + .22), (0, wide / 2 + .22)], seg=10, tint="silver")
        for s in (-1, 0, 1):
            beam(m, "steel", (s * wide / 2, 0, .05), (s * wide / 2, 0, r + .2), .05, r * .9, up=(0, 1, 0), tint=tint)
        box(m, "steel", (-wide * .2, r * .8, .05), (wide * .2, r * 2, .4), .02, tint="grey")
        rod(m, "steel", (wide * .4, -r, .1), (wide * .44, -r * 1.3, r * 2.6), .012, 5, tint="red")


def davit(m, x=0., y=0., z=0., high=1.6, reach=1.1, r=.045, tint="white", turn=0., fall=.5):
    """A bent crane arm with a block and hook, swung out towards +x. 270 triangles."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "steel", [(0, 0), (r * 2.4, 0), (r * 2.4, .02), (r * 1.4, .03), (r * 1.4, .3), (r * .7, .325)], seg=8, tint=tint)
        pipe(m, [(0, 0, .2), (0, 0, high), (reach, 0, high + .12)], r, "steel", .5, 8, tint)
        pulley(m, reach - .04, 0, high + .1)
        line(m, (reach - .04, 0, high - .1), (reach - .04, 0, high - .1 - fall), .005)
        box(m, "steel", (-.1, -.07, high * .4), (-r, .07, high * .4 + .16), .01, tint="grey")


def bitts(m, x=0., y=0., z=0., high=.42, r=.07, tint="charcoal", turn=0.):
    """A pair of bollards on one plate. 220 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-r * 4.4, -r * 1.6, 0), (r * 4.4, r * 1.6, .025), .005, tint=tint)
        for s in (-1, 1):
            lathe(m, "steel", [(r, .02), (r, high * .84), (r * 1.3, high * .86), (r * 1.3, high * .96), (r, high), (0, high)], s * r * 2.5, 0, 0, seg=10, tint=tint)


def fairlead(m, x=0., y=0., z=0., wide=.2, turn=0., tint="silver"):
    """A closed chock that a mooring rope runs through. 190 triangles."""
    with m.at(x, y, z + wide * .32, turn=turn):
        trim(m, "chrome", circle(wide * .09, 6), np.insert(rounded(wide, wide * .6, wide * .28, 3), 1, 0, 1), closed=True, up=(0, 1, 0), sharp=70, tint=tint)


# traps and boxes ----------------------------------------------------------------------------------------------

def trap(m, x=0., y=0., z=0., wide=.8, long=.6, high=.42, turn=0., tint=None, plain=False):
    """A slatted lobster trap with its funnel on top. 330 triangles; plain 260, its slats laid on a dark block, for stacks."""
    with m.at(x, y, z, turn=turn):
        look, n = dict(bevel=0., vary=.1, tint=tint), 3 if plain else 4
        side = dict(end="none" if plain else "flat", **look)
        tuck, sunk, thin = .01 * (not plain), .002 * (not plain), .0014 * plain                       # open ends lie behind the next slat
        for s in (-1, 1):
            for k in range(n):
                h, w = high * (k + .5) / n, high / n * .74
                beam(m, "dock", (-wide / 2, s * (long / 2 - .008), h), (wide / 2, s * (long / 2 - .008), h), .016, w, **side)
                beam(m, "dock", (s * (wide / 2 - .008), tuck - long / 2, h - sunk), (s * (wide / 2 - .008), long / 2 - tuck, h - sunk), .016, w - thin, **side)
        for k in range(5):
            at = (k - 2) / 5 * long
            for a, b in ((-wide / 2, -wide * .14), (wide * .14, wide / 2)) if k in (1, 2, 3) else ((-wide / 2, wide / 2),):
                beam(m, "dock", (a, at, high), (b, at, high), long * .15, .016, **look)
        if plain:
            lathe(m, "plastic", [(.11, high - .022), (.143, high + .012), (.14, high + .012), (.11, high - .022), (0, high - .022)], seg=8, tint="charcoal")
            box(m, "rubber", (-wide / 2 + .016, -long / 2 + .016, .01), (wide / 2 - .016, long / 2 - .016, high - .03), 0)          # in a heap one looks up at it
        else:
            lathe(m, "plastic", [(.131, high + .012), (.098, high - .12)], seg=8, tint="charcoal")      # the inside of the funnel, then the outside
            lathe(m, "plastic", [(.1, high - .12), (.131, high + .012)], seg=8, tint="charcoal")
            box(m, "cement", (-wide / 2 + .03, -long / 2 + .03, 0), (wide / 2 - .03, long / 2 - .03, .05), 0, hide="b")


def traps(m, x=0., y=0., z=0., across=3, along=3, up=3, turn=0., loose=True):
    """Lobster traps stacked as boats and docks carry them, a few askew. 260 triangles each. loose throws floats and a coil of rope on top."""
    kits = [Model("trap", k) for k in range(3)]
    for k, kit in enumerate(kits):
        trap(kit, plain=True, tint=(None, "silver", "sand")[k])
    with m.at(x, y, z, turn=turn):
        tops = np.zeros((across, along))
        for c, i, j in np.ndindex(up, across, along):
            if c < up - 1 or not m.chance(.25):
                m.place(m.pick(kits), [((i - (across - 1) / 2) * .83 + m.rnd(-.01, .01), (j - (along - 1) / 2) * .63 + m.rnd(-.01, .01), c * .445, m.rnd(-1.6, 1.6) + 180 * m.chance(.5), 1.)])
                tops[i, j] = c * .445 + .43
        if loose:
            for _ in range(2 * across):
                trap_float(m, *_lying(tops, (m.rnd(-.4, .4) * across * .8, m.rnd(-.4, .4) * along * .6), .13 + m.rnd(0, .03)), lie=True)
            coil(m, *_lying(tops, (0, 0), .2), .2, 3, 1)


def _lying(tops, at, r):
    """Where a thing r wide comes to lie about the place at, on stacks of traps so high: clear of their edges, unless they are all alike."""
    size, step = np.array(tops.shape), np.array([.83, .63])
    k = np.clip(np.round(at / step + (size - 1) / 2), 0, size - 1).astype(int)
    mid, room = (k - (size - 1) / 2) * step, step / 2 - r * (np.ptp(tops) > 0)
    return *np.clip(at, mid - room, mid + room), tops[tuple(k)]


def trap_float(m, x=0., y=0., z=0., r=.075, lie=False, tint=None, band=None):
    """A trap float in its owner's two colours. 70 triangles. lie=True lays it on its side, any way round."""
    tint, band = tint or m.pick(("orange", "white", "yellow", "lime", "pink")), band or m.pick(("navy", "red", "white", "black"))
    with m.at(x, y, z + r * lie, turn=m.rnd(0, 360), tip=90 * lie):
        for a, b, tone in ((0, 3, tint), (2, 4, band), (3, 7, tint)):
            lathe(m, "plastic", [(0, 0), (r * .8, r * .1), (r, r * .8), (r, r * 2.2), (r * .9, r * 2.9), (r * .5, r * 3.5), (0, r * 3.6)][a:b], seg=7, tint=tone)


def trawl(m, x=0., y=0., z=6., low=1.2, r=.45, tint="#7f9c8c", floats=True, heavy=0.):
    """A net hauled up to dry: tied in with rope twice, bunched folds inside and loose mesh outside, flaring at the foot, with its floats. 900 triangles.
    heavy=1 lets it hang as wet twine does: bellied out of line, flatter than it is wide, its mouth torn and uneven. (At 0 it is as straight as a closed parasol.)"""
    if heavy:
        kit, bend = Model("trawl", int(m.dice.integers(1 << 30))), _heavy(m, z, low, r, heavy)
        trawl(kit, 0., 0., z, low, r, tint, False)
        for stuff, pile in kit.piles.items():
            p, n, uv, c, t = pile.whole()
            m.put(stuff, bend(p) + (x, y, 0), t, n, uv, tint=c[:, :3], fade=c[:, 3])
        rod(m, "rope", (x, y, z - .1), (x, y, z + .12), .05, 7)
    else:
        bend = lambda p: p
        _straight(m, x, y, z, low, r, tint)
    for t in np.linspace(0, 2 * np.pi, 9)[:-1] if floats else ():
        at = bend(np.array([[r * np.cos(t), r * np.sin(t), z + (low - z) * .94 + m.rnd(-.06, .06)]]))[0]
        lathe(m, "plastic", [(0, -.05), (.045, -.03), (.045, .03), (0, .05)], x + at[0], y + at[1], at[2], seg=6, tint=m.pick(("orange", "white", "orange")))


def _heavy(m, z, low, r, heavy):
    """What the weight of wet twine does to the points of a net that hangs from z down to low round 0, 0."""
    turn, seed = m.rnd(0, 6), m.dice.uniform(0, 6, 3)
    def bend(p):
        k, a = np.clip((p[:, 2] - low) / (z - low), 0, 1), np.arctan2(p[:, 1], p[:, 0])
        swing, foot = np.sin(k * np.pi) * heavy * r * .7, np.clip(1 - k * 3.2, 0, 1) * r * heavy
        return np.stack([p[:, 0] * (1 + .12 * heavy * np.sin(k * 9 + seed[0])) + swing * np.cos(turn) + .15 * r * heavy * np.sin(k * 13 + seed[1]) * (1 - k ** 8),
                         p[:, 1] * (1 - .32 * heavy) + swing * np.sin(turn), p[:, 2] - foot * (.75 * np.sin(a * 2 + seed[2]) + .4 * np.sin(a * 5 + seed[1]))], -1)
    return bend


def _straight(m, x, y, z, low, r, tint):
    """The net itself: bunched folds of cloth, mesh round them, and the ropes that tie them in."""
    k, wide = np.transpose([(0, .1), (.07, .28), (.2, .46), (.33, .25), (.45, .5), (.58, .62), (.68, .34), (.82, .78), (.94, 1.), (1, .9)])
    down, turn = (z + (low - z) * k)[::-1, None], m.rnd(0, 6) + k[::-1, None] * .8
    for stuff, size, folds, deep in (("net", 1.05, 14, .16), ("canvas", .8, 20, .44)):
        valley, loose = np.arange(folds + 1) % 2 * deep, m.dice.uniform(.8, 1.2, folds + 1)
        loose[-1] = loose[0]
        w, a = r * size * wide[::-1, None] * (1 - valley) * loose, np.linspace(0, 2 * np.pi, folds + 1) + turn
        p = np.stack([x + w * np.cos(a), y + w * np.sin(a), np.broadcast_to(down, w.shape)], -1)
        uv = np.stack(np.broadcast_arrays(a * r * 2.2, p[..., 2]), -1)
        shade = np.clip(colour.tint(tint) * (1.1 - valley[:, None] * 1.5), 0, 1)
        for c in range(folds):                                                 # fold by fold, so that each one catches the light or not
            m.grid(stuff, p[:, c:c + 2], uv=uv[:, c:c + 2], tint=np.tile(shade[c:c + 2], (len(k), 1)))
    for h, w in zip(down[[9, 6, 3], 0], r * wide[[0, 3, 6]] * 1.05):
        lathe(m, "rope", [(w, h - .05), (w + .025, h), (w, h + .05)], x, y, seg=8)


def bunched(m, a, b, tint="#4f8a6a", r=.17, lash=None):
    """A net gathered along a spar, a rail or a gunwale from a to b and tied to it at every metre or so. 90 triangles a metre."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    lash = lash or max(1, round(np.linalg.norm(b - a) / .9))
    t = np.linspace(0, 1, 3 * lash + 1)
    ties = np.abs(np.sin(t * lash * np.pi))
    wide = r * (.45 + .55 * ties) * m.dice.uniform(.85, 1.15, len(t)) * np.clip(np.minimum(t, 1 - t) * 9 + .25, 0, 1)
    way = a + (b - a) * t[:, None] - np.array([0, 0, 1]) * (.5 * wide + .05 * ties)[:, None]
    tube(m, "canvas", way, list(wide), 7, tint=tint)
    tube(m, "net", way - (0, 0, .006), list(wide + .016), 7, end="none", tint=tint)
    for k in range(1, lash):
        c, along = a + (b - a) * k / lash - (0, 0, .04), unit(b - a) * .05
        rod(m, "rope", c - along, c + along, r * .78, 8)


def raft(m, x=0., y=0., z=0., r=.3, long=1.05, tint="white", turn=0.):
    """A life raft in its canister, strapped to a cradle. 340 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-.28, .28):
            beam(m, "steel", (s * long, -r, .05), (s * long, r, .05), .06, .1, tint="grey")
        with m.at(0, 0, r + .08, lean=90):
            lathe(m, "gelcoat", [(0, -long / 2), (r * .8, -long / 2), (r, -long * .43), (r, -long * .1), (r * .95, -long * .08), (r * .95, long * .08), (r, long * .1), (r, long * .43), (r * .8, long / 2), (0, long / 2)], seg=14, tint=tint)
            for s in (-.28, .28):
                lathe(m, "canvas", [(r + .006, s * long - .03), (r + .006, s * long + .03)], seg=14, tint="charcoal")


def fishbox(m, x=0., y=0., z=0., wide=.75, long=.45, high=.28, turn=0., tint="blue", ice=False):
    """An open fish tote with a rim and hand holes. 48 triangles."""
    with m.at(x, y, z, turn=turn):
        rings = [np.insert(oblong(a, b), 2, h, 1) for a, b, h in ((wide * .9, long * .86, 0), (wide, long, high - .03), (wide + .05, long + .05, high - .03), (wide + .05, long + .05, high),
                                                                  (wide - .03, long - .03, high), (wide * .9 - .03, long * .86 - .03, .012))]
        for a, b in zip(rings, rings[1:]):
            m.quads("plastic", np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], 1), tint=tint)
        q = rings[5] + (rings[4] - rings[5]) * bool(ice) * (high * .8 - .012) / (high - .012)
        m.quads("plastic", [q], tint="white" if ice else tint), m.quads("plastic", [rings[0][::-1]], tint=tint)
        for s in (-1, 1):
            at = s * (wide * .485 + .006)
            m.quads("plastic", [[(at, s * v, h) for v, h in ((-.06, high * .6), (.06, high * .6), (.06, high * .76), (-.06, high * .76))]], tint="black")


def oar(m, a=(0, 0, 0), b=(0, 2.1, 0), tint=None, blade="white"):
    """An oar lying from its handle a to the tip of its blade b. 120 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, long = unit(b - a), np.linalg.norm(b - a)
    with m.facing(a, unit(np.cross(way, (0, 0, 1))), way):
        with m.at(tip=-90):
            lathe(m, "paint" if tint else "bare", [(0, 0), (.016, .004), (.017, .13), (.024, .16), (.024, long * .5), (.019, long * .74), (.008, long - .03), (0, long - .026)], seg=6, tint=tint)
        slab(m, "paint", [(-.012, long * .7), (.012, long * .7), (.065, long * .8), (.07, long * .97), (.05, long), (-.05, long), (-.07, long * .97), (-.065, long * .8)], .009, .016, .005, tint=blade)


# seats, tops and rods -----------------------------------------------------------------------------------------

def console(m, x=0., y=0., z=0., wide=1., tint="white", screens=2, seat=True, cushion="cream"):
    """An open boat's steering console: a moulded stand with the helm behind, a dark screen wrapped round its top, a door in its front and a seat before it. 1,090 triangles."""
    with m.at(x, y, z):
        helm(m, wide=wide, tint=tint, screens=screens)
        w = wide / 2 + .03
        top = house(m, [(-w, .12), (w, .12), (w - .05, .8), (-w + .05, .8)], 0, 1.12, {2: .2}, {}, tint, soft=(.03, .03, .16, .16))
        slab(m, "gelcoat", top, 1.14, .04, .012, tint=tint)
        edge, n = np.insert(grow(top, -.03), 2, 1.14, 1), len(top) // 4                  # n points to a corner; the screen starts half way along each side
        windscreen(m, [(edge[2 * n - 1] + edge[2 * n]) / 2, *edge[2 * n:], (edge[-1] + edge[0]) / 2], .42, .6)
        with m.facing((0, .8, 0), (-1, 0, 0), unit(np.array([0, -1.12, -.2]))):
            plate(m, "gelcoat", rounded(wide * .5, .5, .07, 2, 0, .78 if seat else .55), .018, y=-.018, tint=tint)
            box(m, "chrome", (wide * .19, -.035, .74), (wide * .22, -.015, .82), .004, tint="silver")
            plate(m, "plastic", oblong(wide * .3, .07, 0, .94), .006, y=-.024, tint="charcoal")
        if seat:
            box(m, "gelcoat", (-w * .72, .7, 0), (w * .72, 1.16, .4), .04, tint=tint)
            pad(m, oblong(wide * .7, .44), .5, .1, cushion, 0, y=.95)


def _across(q, v):
    """How far a flat shape reaches to the left and to the right at y = v."""
    a, b = q, np.roll(q, -1, 0)
    k = (a[:, 1] > v) != (b[:, 1] > v)
    x = a[k, 0] + (b[k, 0] - a[k, 0]) * (v - a[k, 1]) / (b[k, 1] - a[k, 1])
    return x.min(), x.max()


def pad(m, outline=None, z=.12, thick=.12, tint="white", seams=.5, piping=None, wide=1.6, long=1.9, x=0., y=0.):
    """A sun pad or seat cushion with soft edges, seams across it and piping round its rim. z is its top. 260 triangles. hulls.room() gives an outline that fits a bow."""
    with m.at(x, y):
        q = soft_corners(oblong(wide, long) if outline is None else outline, .1, 2)
        slab(m, "canvas", q, z, thick, min(.045, thick * .45), .01, under=False, tint=tint, vary=.03)
        edge = np.insert(grow(q, .002), 2, z - thick * .42, 1)
        trim(m, "canvas", circle(.008, 5), edge, closed=True, sharp=80, tint=piping or tint)
        if seams:
            for v in np.arange(q[:, 1].min() + seams, q[:, 1].max() - seams * .4, seams):
                x0, x1 = _across(q, v)
                trim(m, "canvas", [(-.011, 0), (0, .007), (.011, 0)], [(x0 + .05, v, z + .002), ((x0 + x1) / 2, v, z + .008), (x1 - .05, v, z + .002)], tint=piping or tint, caps=False)


def arch(m, wide=3.6, high=1.5, y=0., z=0., rake=.9, deep=.55, tint="white", gear=True):
    """A radar arch leaning aft, with its dome, radar, aerials and lights. 840 triangles, 280 without the gear."""
    with m.at(0, y, z):
        w, back = wide / 2, lambda h: -rake * h / high
        path = bent([(w, 0, 0), (w * .9, back(high), high), (-w * .9, back(high), high), (-w, 0, 0)], .55, 5)
        trim(m, "gelcoat", rounded(.13, deep, .06, 2), path, up=(0, 1, 0), sharp=70, tint=tint)
        if gear:
            radar(m, 0, back(high), high + .06)
            dome(m, w * .55, back(high), high + .06, .27)
            for s in (-1, 1):
                whip(m, s * w * .84, back(high) - .1, high + .02, 2.6, s * 3, 12)
            light(m, -w * .5, back(high), high + .06)


def hardtop(m, wide=1.9, long=2.3, high=2.1, y=0., z=0., foot=(1.5, 1.3), tint="white", pipes="silver", soft=False, holders=4, gear=True):
    """A centre console's top on a frame of bent pipe, braced, with rod holders along its back edge and lights under it. 1,200 triangles."""
    with m.at(0, y, z):
        slab(m, "canvas" if soft else "gelcoat", rounded(wide, long, .28, 4), high + .07, .05 if soft else .09, .02 if soft else .04, .04, tint=tint)
        for s in (-1, 1):
            a, b, t = foot[0] / 2 * s, foot[1] / 2, wide * .4 * s
            pipe(m, [(a, b, 0), (a, b * .9, high * .5), (t, long * .36, high), (t, -long * .36, high), (a, -b * .9, high * .5), (a, -b, 0)], .024, bend=.22, tint=pipes)
            pipe(m, [(a, b * .93, high * .36), (a, -b * .93, high * .62)], .017, tint=pipes)
            for v in (b, -b):
                lathe(m, "chrome", [(.05, 0), (.05, .012), (.03, .02)], a, v, 0, seg=8, tint=pipes)
        for v in (-.36, 0, .36):
            pipe(m, [(-wide * .4, v * long, high), (wide * .4, v * long, high)], .019, tint=pipes)
        for v in np.linspace(-.38, .38, holders) * wide:
            rod(m, "chrome", (v, -long / 2 + .02, high - .1), (v, -long / 2 - .09, high + .16), .024, 7, tint=pipes)
        if gear:
            radar(m, 0, 0, high + .11, .55)
            whip(m, -wide * .4, -long * .3, high + .08, 2.6, -3, 14)
            whip(m, wide * .4, -long * .3, high + .08, 2., 3, 14)
            light(m, 0, -long * .36, high + .1)


def awning(m, wide=2.4, long=2.6, high=2., y=0., z=0., tint="navy", bows=3, rise=.14, pipes="silver"):
    """A folding canvas top on bent hoops, held down by straps, two bows or more. 1,150 triangles."""
    bows = max(2, bows)
    with m.at(0, y, z):
        k, v = np.linspace(-1, 1, 9), np.linspace(-.5, .5, 2 * bows - 1)
        over = lambda f: high + rise * (1 - np.abs(k) ** 2.6) - .045 * (1 - abs((f + .5) * (bows - 1) % 1 * 2 - 1))
        p = np.stack([np.stack([k * wide / 2, np.full(9, f * long), over(f)], -1) for f in v])
        m.grid("canvas", p + (0, 0, .018), tint=tint)
        for s, e in ((-1, 0), (1, -1)):
            m.quads("canvas", [[p[i, e], p[i + 1, e], p[i + 1, e] - (0, 0, .09), p[i, e] - (0, 0, .09)] for i in range(len(p) - 1)], tint=tint)
        for f in np.linspace(-.5, .5, bows):
            pipe(m, [(-wide / 2, f * long * .12, 0), *np.stack([k * wide / 2, np.full(9, f * long), over(f) - .004], -1), (wide / 2, f * long * .12, 0)], .012, bend=.08, tint=pipes)
        for s in (-1, 1):
            for e in (-1, 1):
                line(m, (s * wide / 2, e * long / 2, high), (s * wide / 2, e * long * .62, 0), .005, tint="charcoal")


def rods(m, x=0., y=0., z=0., n=3, gap=.2, high=2.3, turn=0., lean=14.):
    """Rod holders with rods standing in them, reels and all. 110 triangles each."""
    with m.at(x, y, z, turn=turn):
        for k in range(n):
            with m.at((k - (n - 1) / 2) * gap, 0, 0, tip=lean + m.rnd(-2, 2), lean=m.rnd(-4, 4)):
                rod(m, "chrome", (0, 0, 0), (0, 0, .24), .024, 7, tint="silver")
                rod(m, "rubber", (0, 0, .2), (0, 0, .62), .015, 6)
                rod(m, "gelcoat", (0, 0, .6), (0, 0, high), .0085, 4, taper=.3, tint=m.pick(("black", "navy", "oxblood", "white")))
                with m.at(.0, -.05, .5, lean=90):
                    lathe(m, "chrome", [(0, -.04), (.03, -.04), (.045, -.035), (.045, .035), (.03, .04), (0, .04)], seg=8, tint="mustard")
