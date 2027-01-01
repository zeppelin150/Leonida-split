"""Home-made submarines: fibreglass laid by hand over ribs of timber, painted with a roller in the colour of the sea. One goes by with its deck awash, the other lies open.

Her body is a net of rings from stern to bow. What sticks out is where everybody's model of her has it: the little wheelhouse a third of the way from the
stern, pipes for air behind it, a hatch before the middle.
"""
import math

import numpy as np

from parts import fittings, marine_more, wear
from shop import letters
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import unit
from shop.outline import oblong
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import wrecks_loot as loot
from .wrecks_growth import reef, shaggy
from .wrecks_skin import Look, drowned, skin, soft

SKIN = "foam"          # glass cloth and resin, rolled flat by hand: dull, with every lump of the mould in it
SEA, DEEP, RESIN, GREEN = "#4d7080", "#33505f", "#9c9468", "#56706a"
LINES = [(0., .34, -.06, -.62), (.06, .62, .07, -.95), (.18, .98, .17, -1.24), (.36, 1.22, .22, -1.34), (.55, 1.24, .22, -1.34), (.72, 1.06, .21, -1.28), (.86, .68, .2, -1.06), (.95, .24, .23, -.6), (1., -.06, .3, .04)]


def lines(s):
    """Half her width, the height of her deck and of her keel at share s of her length, stern to bow."""
    at, *rest = np.array(LINES).T
    return [np.maximum(np.interp(s, at, v) * .5 + np.interp(np.clip(s - .03, 0, 1), at, v) * .25 + np.interp(np.clip(s + .03, 0, 1), at, v) * .25, low) for v, low in zip(rest, (.02, -9, -9))]


def body(long=16., s0=0., s1=1., rings=40, cols=34):
    """Her skin: full sides with a soft edge where deck and side meet, and a V below."""
    s = np.linspace(s0, s1, rings)
    wide, top, keel = lines(s)
    a = np.linspace(-math.pi, math.pi, cols + 1)          # the join lies along the keel
    c, h = np.sin(a), np.cos(a)
    out, high = np.sign(c) * np.abs(c) ** .72, np.sign(h) * np.abs(h) ** .8
    mid = -.16 + .2 * s ** 4
    z = np.where(high[None] > 0, mid[:, None] + high[None] * (top - mid)[:, None], mid[:, None] + high[None] * (mid - keel)[:, None])
    narrow = 1 - .3 * np.clip(-high, 0, 1) ** 1.4
    net = np.stack([wide[:, None] * (out * narrow)[None], np.broadcast_to(((s - .5) * long)[:, None], z.shape), z], -1)
    shut = lambda ring, off: [ring.mean(0) + (ring - ring.mean(0)) * k + (0, off * d, 0) for k, d in ((.02, .1), (.6, .07))]
    return np.array([*(shut(net[0], -1) if s0 == 0 else []), *net, *(shut(net[-1], 1)[::-1] if s1 == 1 else [])])


def deck_at(y, x=0., long=16.):
    """The height of her deck."""
    net = body(long)
    ring = net[int(np.abs(net[:, 0, 1] - y).argmin())]
    up = ring[ring[:, 2] > -.17]
    k = np.argsort(up[:, 0])
    return float(np.interp(x, up[k, 0], up[k, 2]))


def rolled(p):
    """Her paint: three leftovers of blue and green put on with a roller, thin over the resin, weed-stained at the waterline."""
    lay = lambda rgb, paint, much: rgb + (light(paint) - rgb) * np.clip(much, 0, 1)[:, None]
    rgb = np.repeat(np.reshape(light(SEA), (1, 3)), len(p), 0)
    rgb = lay(rgb, GREEN, soft(noise(p * (1, .5, 1), 1.5, 3), .5, .62))
    rgb = lay(rgb, DEEP, soft(noise(p * (1, .6, 1), 1.9, 8), .52, .6))
    rgb = lay(rgb, RESIN, soft(noise(p, .5, 5), .74, .84) * .7)
    rgb = lay(rgb, "#55603f", soft(-p[:, 2], .02, .3) * .55)
    return rgb


def seams(m, long=16., at=(.13, .27, .42, .56, .7, .84), keep=None):
    """Where one length of cloth laps over the next: a band that stands out a little, its resin run down in tears."""
    net = body(long, rings=161)[2:-2]
    for s in at:
        k = int(s * 160)
        ring = net[k - 1:k + 2]
        if keep is not None and not keep(ring[1]).all():
            continue
        n = unit(ring - (0, ring[1, 0, 1], -.4)) * (1, .2, 1)
        m.grid(SKIN, ring + n * np.array([.004, .014, .004])[:, None, None], tint=np.clip(rolled(ring.reshape(-1, 3)) * m.rnd(1.15, 1.35), 0, 1))


# the one that is under way ---------------------------------------------------------------------------------------------------------

def afloat(m, n):
    """Loaded, her deck a hand above the sea."""
    m.grid(SKIN, body(rings=52, cols=40), tint=rolled(body(rings=52, cols=40).reshape(-1, 3)))
    seams(m)
    wheelhouse(m)
    chine(m)
    air(m)
    hatch(m)
    below(m)
    deck_things(m)


def chine(m, long=16., s0=.05, s1=.97, sides=(-1, 1)):
    """Half a water pipe glassed on along each side, rope through eyes above it to hang on to."""
    s = np.linspace(s0, s1, 26)
    wide = lines(s)[0]
    y = (s - .5) * long
    for side in sides:
        tube(m, SKIN, np.stack([side * (wide + .008), y, -.13 + .2 * s ** 4], -1), .042, 7, tint=DEEP)
        spots = [(side * (np.interp(v, y, wide) * .9), v, deck_at(v, side * np.interp(v, y, wide) * .9, long) + .05) for v in np.linspace(y[3], y[-3], 9)]
        for a, b in zip(spots, spots[1:]):
            fittings.hoop(m, a, (0, 1, 0), .03, .006, "iron", 6, "silver")
            fittings.rope(m, fittings.hang(a, b, .015, 5), .009, 5, tint="#a79a70")


def wheelhouse(m, glass=True):
    """Room for one head and two shoulders, its windows out of an old car, its lid the door of a washing machine."""
    def ring(z, x, y0, y1, r=.16, n=5):
        corners = [(x - r, y1 - r, 0), (-x + r, y1 - r, 90), (-x + r, y0 + r, 180), (x - r, y0 + r, 270)]
        q = [(cx + r * math.cos(math.radians(a + 90 * k / (n - 1))), cy + r * math.sin(math.radians(a + 90 * k / (n - 1))), z) for cx, cy, a in corners for k in range(n)]
        return np.array([*q, q[0]])
    rows = [ring(.06, .74, -3.98, -.86, .3), ring(.2, .64, -3.72, -1.02, .24), ring(.36, .585, -3.58, -1.16), ring(.5, .565, -3.54, -1.24), ring(.8, .5, -3.44, -1.44), ring(.9, .45, -3.36, -1.56), ring(.95, .32, -3.2, -1.75, .14)]
    net = np.array(rows)
    m.grid(SKIN, net, tint=rolled(net.reshape(-1, 3) * 1.3))
    top = net[-1]
    m.put(SKIN, np.concatenate([top, top.mean(0, keepdims=True) + (0, 0, .015)]), [(k, k + 1, len(top)) for k in range(len(top) - 1)], np.tile((0., 0, 1), (len(top) + 1, 1)), tint=SEA)
    foot = net[0]
    m.put("dark", np.concatenate([foot, foot.mean(0, keepdims=True)]), [(k + 1, k, len(foot)) for k in range(len(foot) - 1)], np.tile((0., 0, -1), (len(foot) + 1, 1)))          # one sees it through her torn deck
    if glass:
        lights(m)
    drum_door(m, 0, -2.86, .955)
    for side in (-1, 1):
        tube(m, "iron", fittings.bend([(side * .34, -1.95, .95), (side * .34, -1.95, 1.03), (side * .34, -2.35, 1.03), (side * .34, -2.35, .95)], .03, 3), .011, 6, tint="rust")
    for side in (1, -1):
        with m.at(side * .668, -2.4, .2, turn=90 * side):
            with m.at(tip=-17):
                letters.flat(m, "paint", [("#d07a3e", letters.moved(letters.lay("LA INVISIBLE", "hand", .14), 0, .075))], -.012)


def lights(m):
    """Panes in rubber: two to the front, two on each side, none the size of the next."""
    def pane(a, b, c, d, out):
        q, out = np.array([a, b, c, d], float), unit(out)
        m.quads("smoked", [q + out * .012, (q + out * .0117)[[0, 3, 2, 1]]], tint="#1d2a30")
        fittings.loop(m, "rubber", [*(q + out * .014)], .014, 5, tint="#23252a")
    for side in (-1, 1):
        x = lambda z: side * (.565 - (z - .5) * .215 + .004)
        for y0, y1, lo, hi in ((-3.28, -2.5, .53, .76), (-2.36, -1.62, .52, .79)):
            q = [(x(lo), y0, lo), (x(lo), y1, lo), (x(hi), y1 - .08, hi), (x(hi), y0 + .03, hi)]
            pane(*(q if side > 0 else q[::-1]), (side, 0, .2))
    f = lambda z: -1.236 - (z - .5) * .66
    for x0, x1, hi in ((.05, .38, .77), (-.38, -.05, .74)):
        pane((x1, f(.53), .53), (x0, f(.53), .53), (x0 * 1.05, f(hi), hi), (x1 * .92, f(hi), hi), (0, 1, .6))


def drum_door(m, x, y, z):
    """The round door of a washing machine, glass and all, for a lid."""
    lathe(m, "rubber", [(.3, 0), (.3, .035), (.27, .04)], x, y, z, 22, tint="#2c2e30")
    lathe(m, "gloss", [(.285, .035), (.285, .07), (.26, .09), (.2, .085), (.19, .06)], x, y, z, 22, tint="#d6d3c6")
    lathe(m, "smoked", [(.195, .07), (.13, .12), (0, .14)], x, y, z, 18, tint="#22333a")
    box(m, "gloss", (x + .2, y - .05, z + .07), (x + .31, y + .05, z + .105), tint="#c9c5b6")
    for s in (-.07, .07):
        rod(m, "iron", (x - .33, y + s - .03, z + .055), (x - .33, y + s + .03, z + .055), .016, 6, tint="silver")


def air(m):
    """Drain pipe and elbows: two for the men, one for the diesel, wrapped where it gets hot. And a camera in a jam jar, because she sees so little."""
    for x, y, top, r, tint in ((-.3, -4.16, 1.5, .062, "#3b4a50"), (.3, -4.16, 1.46, .062, "#566a70"), (0, -5.44, 1.12, .07, "#3b3f40")):
        z = deck_at(y, x) - .02
        tube(m, "plastic", fittings.bend([(x, y, z), (x, y, top), (x, y - .3, top), (x, y - .33, top - .17)], .1, 5), r, 10, tint=tint)
        lathe(m, SKIN, [(r + .09, -.01), (r + .05, .035), (r + .008, .07), (r - .008, .072)], x, y, z + .02, 12, tint="#a79d72")
        for h in (.45, .8):
            lathe(m, "plastic", [(r - .008, 0), (r + .012, .01), (r + .012, .07), (r - .008, .08)], x, y, z + h * (top - z), 10, tint="#8d8f88")
    lathe(m, "zinc", [(.064, -.002), (.085, 0), (.092, .08), (.084, .16), (.094, .24), (.086, .33), (.064, .333)], 0, -5.44, .42, 12)
    beam(m, "paint", (-.3, -4.16, .95), (.3, -4.16, .95), .07, .045, tint="#7d7a5a")
    for x in (-.3, .3):
        fittings.loop(m, "rope", [(x + .075 * math.cos(a), -4.16 + .08 * math.sin(a), .95) for a in np.linspace(0, math.tau, 9)[:-1]], .012, 5)
    for k, (x, y, high) in enumerate(((.18, -3.86, 1.34), (-.12, -3.9, 1.5))):
        rod(m, "plastic", (x, y, .18), (x, y, high), .016, 7, tint="#c9c6b8")
        if k:
            lathe(m, SKIN, [(.02, 0), (.065, .015), (.07, .05), (.04, .09), (0, .1)], x, y, high, 12, tint="#dcd8ca")
        else:
            lathe(m, "smoked", [(.03, 0), (.045, .01), (.045, .1), (.03, .12), (0, .12)], x, y, high, 10, tint="#2a3a40")
            rod(m, "plastic", (x, y, high + .12), (x, y, high + .15), .047, 10, tint="red")
        for h in (.5, .72):
            rod(m, "plastic", (x, y, h), (x, y, h + .05), .02, 7, tint="#b98a3e")
    hang = fittings.hang((.18, -3.86, 1.3), (.1, -3.62, .9), .06, 6)
    tube(m, "rubber", hang, .007, 5, tint="black")


def hatch(m, y0=.32, y1=1.6):
    """Where the load goes in: a lid of plywood and glass cloth on a raised frame, strapped down, with a lock nobody will need."""
    z = deck_at((y0 + y1) / 2) - .02
    for lo, hi, grow, tint in ((z - .04, z + .05, .05, DEEP), (z + .05, z + .12, 0., "#6a8288")):
        box(m, SKIN, (-.58 - grow, y0 - grow, lo), (.58 + grow, y1 + grow, hi), bevel=.022, tint=tint)
    sweep(m, "rubber", oblong(.03, .024), [(-.59, y0 - .01, z + .055), (.59, y0 - .01, z + .055), (.59, y1 + .01, z + .055), (-.59, y1 + .01, z + .055)], closed=True, tint="#202224")
    for y in (y0 + .32, y1 - .32):
        band = [(-.72, y, z - .01), (-.6, y, z + .125), (.6, y, z + .125), (.72, y, z - .01)]
        sweep(m, "canvas", oblong(.05, .008), band, tint="#c97a2c")
        box(m, "iron", (.3, y - .035, z + .125), (.42, y + .035, z + .15), tint="silver")
    for x in (-.3, .3):
        tube(m, "iron", fittings.bend([(x - .07, y0 + .1, z + .115), (x - .07, y0 + .1, z + .165), (x + .07, y0 + .1, z + .165), (x + .07, y0 + .1, z + .115)], .02, 3), .009, 6, tint="silver")


def below(m, long=16.):
    """What one sees from under her: copper pipes along the keel that cool the diesel, the shaft, a bronze propeller, a rudder of plate, a strip of keel."""
    y = np.linspace(-5.6, 4.8, 15)
    _, _, keel = lines(y / long + .5)
    beam(m, SKIN, (0, -6.3, -1.13), (0, 5.6, -1.3), .09, .2, bevel=.02, tint=DEEP)
    for side in (-1, 1):
        tube(m, "brass", np.stack([side * np.full(15, .36), y, keel + .1], -1), .028, 7, tint="#9a6b48")
        for k in range(1, 15, 3):
            box(m, "iron", (side * .36 - .05, y[k] - .02, keel[k] + .06), (side * .36 + .05, y[k] + .02, keel[k] + .2), bevel=0, tint="rust")
    rod(m, "steel", (0, -5.6, -.98), (0, -7.55, -.98), .035, 8, tint="silver")
    beam(m, "steel", (0, -7.15, -.45), (0, -7.15, -.95), .05, .12, up=(0, 1, 0), tint="#7c8480")
    marine_more.propeller(m, 0, -7.62, -.98, .31, 4)
    marine_more.rudder(m, 0, -7.95, -1.3, .78, .46, .05, DEEP)
    for side in (-1, 1):
        box(m, "zinc", (side * .2 - .06, -5.4, -1.19), (side * .2 + .06, -5.1, -1.14))


def deck_things(m):
    """What they lash on at the last moment: fuel, an anchor made of iron bar, a bucket, a towing eye."""
    with m.at(0, -6.1, deck_at(-6.1) - .005):
        loot.jugs(m, [(-.16, 0, 0, 4, 0), (.16, .03, 0, -8, 0)], ("#a8392c", "#c9c2a8"))
        for z in (.14, .3):
            fittings.loop(m, "rubber", [(-.3, -.13, z), (.3, -.1, z), (.3, .14, z), (-.3, .12, z)], .009, 5, tint="#c97a2c")
    for y, s in ((7.1, 1), (6.6, 1)):
        fittings.hoop(m, (0, y, deck_at(y) + .04), (1, 0, 0), .05, .012, "iron", 9, "silver")
    fittings.rope(m, [(0, 7.1, .31), (.14, 6.4, .25), (.05, 5.6, .24), (-.25, 5.1, .235), (-.2, 4.6, .235), (.2, 4.55, .235), (.25, 5., .235), (-.1, 5.15, .24)], .014, 6, tint="#8d9a86")
    for x, y in ((.55, -.6), (.55, 2.6), (-.55, 2.6)):
        lathe(m, "steel", [(.06, 0), (.06, .02), (.035, .03), (.035, .045), (0, .045)], x, y, deck_at(y, x) - .004, 10, tint="#b5a24a")
        wear.splat(m, x + .1, y - .1, deck_at(y, x + .1) + .004, .22, .3, tint="#3c4a4a")
    box(m, SKIN, (-.2, 2.9, deck_at(3) - .02), (.25, 3.4, deck_at(3) + .012), bevel=.01, tint="#a79d72")          # a hole that was mended


# the one that didn't make it ---------------------------------------------------------------------------------------------------------

def sunk(m, n):
    """She rolled over, and split forward of the wheelhouse; her load slid out on the sand."""
    faces = []
    with m.at(0, .1, .62, lean=24, tip=-2.5):
        faces += half(m, 0., .66, lambda p: 1.55 - p[:, 1] + .9 * (noise(p, 1.3, 2) - .5) + .35 * (noise(p, .35, 4) - .5), 17)
        inside(m, -6.4, .9)
        with drowned(m, .5, .02, seed=9, large=.4) as s:
            wheelhouse(s)
            air(s)
            chine(s, s0=.05, s1=.5)
            marine_more.propeller(s, 0, -7.62, -.98, .31, 4)
            marine_more.rudder(s, 0, -7.95, -1.3, .78, .46, .05, DEEP)
        strips(m, (-7.9, 1.2))
    with m.at(.75, 1.1, .42, turn=-14, lean=52, tip=-5):
        faces += half(m, .6, 1., lambda p: p[:, 1] - 2.15 + 1.1 * (noise(p, 1.2, 7) - .5) + .35 * (noise(p, .35, 9) - .5), 13)
        inside(m, 2.4, 6.2)
        with drowned(m, .5, .02, seed=5, large=.4) as s:
            chine(s, s0=.68, s1=.97)
            hatchless(s)
    cargo(m)
    settle(m, faces)


def half(m, s0, s1, broken, rings):
    """A part of her, with a few holes besides the break."""
    def holes(p):
        return np.minimum(broken(p), .62 - noise(p, 1.05, 31) * .8 + .18 * (noise(p, .3, 32) - .5) + .12)
    look = Look(SKIN, rolled, bare="karst", bare_tint="#8d8564", worn=.34, crust=.4, lump=.06, inner="karst", inner_tint="#7d7652", thick=.045, curl=.1, width=.22, scrap=.25, patch=1.1, seed=4., flakes=True)
    return [skin(m, body(16.3, s0, s1, rings, 22), look, holes, refine=1)]


def inside(m, y0, y1):
    """Ribs of second-hand timber, a plywood bulkhead that has come away, long battens."""
    for y in np.arange(y0, y1, .78):
        wide, top, keel = (float(v) for v in lines(y / 16 + .5))
        a = np.linspace(-2.55, 2.55 if m.chance(.75) else .8, 11)
        c, h = np.sin(a), -np.cos(a)
        ring = np.stack([np.sign(c) * np.abs(c) ** .72 * (wide - .1) * (1 - .3 * np.clip(-h, 0, 1) ** 1.4), np.full(11, y), np.where(h > 0, -.16 + h * (top + .08), -.16 + h * (-.16 - keel - .1))], -1)
        sweep(m, "dock", oblong(.05, .07), ring, up=(0, 1, 0), cut=.6, tint=m.pick(("#a39a80", "#8d7f62", "#b0a88c")), caps="all")
    for x in (-.62, .62):
        beam(m, "dock", (x, y0, -.95), (x, y1 - .2, -1.), .05, .08, tint="#978c70")


def strips(m, span):
    """Glass cloth come loose along the break, hanging in threads."""
    for _ in range(16):
        a = m.rnd(-2.6, 2.6)
        p = np.array([math.sin(a) * 1.18, span[1] + m.rnd(-.1, .5), -.5 + math.cos(a) * .72])
        line = [p, p + (m.rnd(-.1, .1), m.rnd(.1, .25), -.08), p + (m.rnd(-.15, .15), m.rnd(.2, .4), -m.rnd(.25, .5))]
        tube(m, "rope", line, [.012, .01, .004], 4, tint="#c9c4a8")


def hatchless(m):
    """The bow's deck: eye and tow rope."""
    fittings.hoop(m, (0, 7.1, deck_at(7.1) + .04), (1, 0, 0), .05, .012, "iron", 9, "silver")


def cargo(m):
    """Bales where they came to rest, one burst; the drums, the batteries and the hoses that led to them; the diesel, fallen through her side."""
    with drowned(m, .36, .02, .8, seed=14, large=.3) as s:
        for k, (x, y, z, turn, tip, lean, torn) in enumerate(((1.75, 1.7, -.03, 12, 3, 4, False), (2.5, 1.95, -.06, -28, 0, -6, True), (1.9, 2.85, -.05, 40, 4, 0, False), (2.1, 1.95, .34, 25, 6, 9, False),
                                                              (2.72, 3.1, -.1, 8, -5, 3, False), (-2.4, 4.0, -.08, 15, 4, 0, True), (-1.75, 4.4, -.12, 50, 0, 7, False), (-2.35, 4.95, -.1, -12, -6, 0, False),
                                                              (2.85, -2.0, -.06, 20, 0, 5, False), (2.75, -1.1, -.04, -35, 7, 0, False))):
            loot.bale(s, x, y, z, turn, tip, lean, look=k, torn=torn, mark="#c9382c" if k in (0, 7) else None, edged=k == 3)
        loot.stacked(s, -.35, -.65, -.4, 2, 2, 2, .3)
        loot.drum(s, -1.25, 2.55, .26, 64, 90, "royal")
        loot.drum(s, 2.35, -3.6, .25, 15, 84, "#3d6a4a")
        loot.engine(s, .1, -4.6, -.35, 4)
    with drowned(m, 0, 0, .7, seed=15) as s:          # too small for crusts of their own
        loot.spill(s, [(2.5, 1.5, .0, 7), (-2.3, 3.5, 0, 5), (1.2, 1.0, 0, 3), (2.9, .2, 0, 2)], .55)
        loot.jugs(s, [(-1.3, 3.3, .05, 20, 80), (1.25, 4.2, 0, 70, 0)])
        loot.hose(s, [(.2, .9, .3), (.5, 1.9, .12), (-.3, 2.3, .03), (-1.3, 2.0, .03), (-1.9, 2.5, .03), (-1.4, 3.1, .03)], .026, "#8b3a2c")
        loot.hose(s, [(.5, .8, .6), (.9, 1.3, .3), (1.1, 2.2, .04), (.4, 2.9, .03), (.6, 3.4, .03)], .02)
        fittings.rope(s, [(1.5, 6.6, .5), (2.2, 6.9, .05), (2.9, 6.1, .02), (2.4, 5.2, .02), (2.95, 4.5, .02)], .016, 6, tint="#8d9a86")
    for x, y, r in ((-.9, -3, 1.3), (1.2, .2, 1.1), (1.5, 5.6, 1.2), (-.4, -6.6, 1.)):
        drift(m, x, y, r)


def drift(m, x, y, r, high=.16, tint="#d9ceb2"):
    """Sand heaped against what lies there, running out to nothing. 130 triangles."""
    a = np.linspace(0, math.tau, 17)
    wild = m.dice.uniform(.85, 1.12, 16)
    wild = np.append(wild, wild[0])
    net = [[(x + math.cos(t) * r * w * s, y + math.sin(t) * r * w * s * 1.5, h * high) for t, w in zip(a, wild)] for s, h in ((1.16, -.1), (.92, .06), (.64, .36), (.34, .8), (.02, 1.))]
    m.grid("sand", net, tint=tint)


def settle(m, faces):
    """Ten years of growth: she is a small reef already."""
    clear = lambda p: p[:, 2] > .1
    reef(m, faces, 36, clear, .5, .75)
    shaggy(m, faces, 60, .3, clear)
