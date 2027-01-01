"""The late delivery: a freighter of the forties that crossed at night with its lights off and came down a mile short. She lies in water one can stand in, back broken behind the
wing, half her load still aboard. La Puntual, the punctual one, it says by her cockpit.

Zero is the sand, the sea stands 3.24 over it.
"""
import math

import numpy as np

from parts import birds, drawings, fittings, wear
from shop.colour import tint as light
from shop.finish import noise
from shop.letters import flat, lay, moved
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, tube

from . import reef_lights_birds as shags, wrecks_air as air, wrecks_loot as loot
from .wrecks_growth import reef, shaggy
from .wrecks_skin import Look, drowned, lifted, skin, soft
from .wrecks_subs import drift

SEA = 3.24
SHAPE = np.array([(-12.5, .2, 2.15), (-11.6, .5, 2.05), (-10, .86, 1.95), (-7, 1.34, 1.7), (-4, 1.64, 1.55), (-2, 1.7, 1.5), (7, 1.7, 1.5), (8.6, 1.62, 1.5), (9.8, 1.38, 1.42), (10.7, 1.02, 1.3), (11.25, .6, 1.2), (11.5, .22, 1.16)])
TAIL = dict(x=.35, y=-.55, z=-.28, turn=8, lean=9, tip=-2)          # how her after part lies
PRIMER, METAL = air.PRIMER, "#a8aeac"


def shape(y, a):
    """Her round body, a little taller over the cockpit."""
    r, mid = (np.interp(y, SHAPE[:, 0], SHAPE[:, k]) for k in (1, 2))
    hump = .34 * soft(np.array(y), 6.6, 7.8) * (1 - soft(np.array(y), 8.6, 9.9)) * np.clip(np.sin(a), 0, 1) ** 2
    return np.cos(a) * r, mid + np.sin(a) * r + hump


def paint(p):
    """Bare metal, white over the windows, a green stripe that was once an airline's, black where oil ran."""
    rgb = np.repeat(np.reshape(light(METAL), (1, 3)), len(p), 0)
    r, mid = (np.interp(p[:, 1], SHAPE[:, 0], SHAPE[:, k]) for k in (1, 2))
    up = (p[:, 2] - mid) / r
    rgb = np.where((up > .507)[:, None], light("#d4d5cb"), rgb * (.8 + .3 * noise(p, 1.3, 3))[:, None])
    rgb = np.where(((up > .38) & (up < .507))[:, None], light("#2f7a6a"), rgb)
    return rgb + (light("#5f6549") - rgb) * ((.25 + .6 * soft(noise(p * (1, 1, .5), .9, 9), .35, .75)) * (1 - soft(p[:, 2], 2.3, 3.)))[:, None]


def bare(p):
    return np.repeat(np.reshape(light(METAL), (1, 3)), len(p), 0) * (.8 + .35 * noise(p, 1.5, 3))[:, None]


LOOK = dict(rust="#8a8474", bare_tint="#9aa09c", worn=.34, crust=.46, lump=.07, thick=.022, curl=.3, width=.35, scrap=.35, patch=1.6, picture=2.2, tide=SEA - .55, inner="steel", inner_tint=PRIMER)
BODY, WING = Look("plates", paint, seed=2., **LOOK), Look("plates", bare, seed=4., **{**LOOK, "crust": .36, "curl": .2, "thick": .01})


def rudder(p):
    """Green, and a red rudder behind six tenths of her fin."""
    t = (p[:, 2] - 2.4) / 4.5
    return np.where(((-8.6 - 2.3 * t - p[:, 1]) / (3.4 - 2.1 * t) > .6)[:, None], light("#b8402e"), light("#2f7a6a")) * 1.


FIN = Look("plates", rudder, seed=6., **{**LOOK, "thick": .01})
PORTS = [(y, 1.98) for y in (6.2, 4.7, .0, -3.9, -5.2, -6.5)]


def torn(p, seed, share):
    return (1 - share) * 1.5 - (noise(p, 1.9, seed) * .7 + noise(p, .6, seed + 1) * .3) * 1.75


def openings(p):
    """Her windows, the cockpit's panes and the cargo door."""
    left = np.full(len(p), 9.)
    for y, z in PORTS:
        left = np.minimum(left, np.hypot(p[:, 1] - y, p[:, 2] - z) - .19 + 9 * (np.abs(p[:, 0]) < .8))
    door = np.maximum(np.abs(p[:, 1] - 2.1) - 1.1, np.abs(p[:, 2] - 1.66) - 1.02) + 9 * (p[:, 0] < 0)
    u = np.abs(p[:, 0])
    pane = np.maximum(np.abs(p[:, 2] - 2.62 + .2 * (p[:, 1] - 8.7)) - .25, np.maximum(8.1 - p[:, 1], p[:, 1] - 9.9))
    bars = np.minimum(np.abs(u - .03) - .035, np.abs(p[:, 1] - 8.85) - .05 + .6 * (u < .7))
    return np.minimum(np.minimum(left, door), np.maximum(pane, -bars))


def punctual(m):
    faces = front(m)
    with m.at(**TAIL):
        faces += rear(m)
    with drowned(m, .44, .03, seed=9, patch=.7, large=.4) as s:
        engines(s), cockpit(s), cargo(s), loose(s)
    words(m)
    for x, y, r, high in ((2.1, 6.5, 2., .5), (-2., 3.5, 2.2, .55), (-1.9, -1.2, 1.8, .4), (1.9, -7.5, 1.9, .5), (-.9, -10.6, 1.5, .4), (-12.5, -.5, 2.6, .35), (-7.5, 1.5, 2.2, .3), (0, 10.6, 1.5, .4)):
        drift(m, x, y, r, high)
    dry(m)
    wet = lambda p: (p[:, 2] < 2.5) & (p[:, 2] > .15) & ~((p[:, 1] > 4.6) & (p[:, 1] < 8.8) & (np.abs(p[:, 0]) < 1.9) & (p[:, 2] > .8))          # the writing stays free
    reef(m, faces, 44, wet, .9, .65, ("fan", "rod", "fan"), .1), reef(m, faces, 50, wet, .5, .4, ("fan", "fan", "rod"), .16)
    shaggy(m, faces, 220, .55, wet), shaggy(m, faces, 60, .4, lambda p: np.abs(p[:, 2] - 2.9) < .5, "gutweed")


def left_in_front(p):
    """Metres from a hole in her fore part."""
    end = p[:, 1] + 1.2 + 1.1 * (noise(p, 1.2, 7) - .5) + .5 * (noise(p, .4, 8) - .5)
    return np.minimum(end, torn(p, 11, .24) + 9 * (p[:, 1] > 8))


def front(m):
    ys = np.concatenate([np.arange(-2.2, 7.8, .76), [8.25, 8.8, 9.3, 9.8, 10.25, 10.7, 11., 11.25, 11.45, 11.52]])
    net = air.body(ys, shape)
    net[-1] = net[-1].mean(0) + (net[-1] - net[-1].mean(0)) * .1
    out = [skin(m, net, BODY, left_in_front, uv=air.sheets(net, 1.7), neat=openings)]
    air.hoops(m, np.arange(-1.2, 8.4, .96), shape, .05, (.1, .03), PRIMER)
    planks(m, -1.3, 7.4, 1.35)
    for s, tip_z in ((1, 2.35), (-1, .28)):
        out.append(wing(m, s, tip_z))
    frames(m, net, left_in_front)
    for y in (-1.6, 1.):
        air.wires(m, [(x, -1.1, z, -1) for x, z in ((-.9, 2.7), (-.3, 3.), (.5, 2.95), (1.1, 2.5))], 1.3) if y < 0 else None
    return out


def rear(m):
    ys = np.concatenate([[-12.58], np.arange(-12.45, -2.4, .74)])
    net = air.body(ys, shape)
    net[0] = net[0].mean(0) + (net[0] - net[0].mean(0)) * .1
    end = lambda p: -2.9 - p[:, 1] + 1.1 * (noise(p, 1.2, 17) - .5) + .5 * (noise(p, .4, 18) - .5)
    holes = lambda p: np.minimum(end(p), torn(p, 21, .27) + 9 * (p[:, 1] < -11))
    out = [skin(m, net, BODY, holes, uv=air.sheets(net, 1.7), neat=openings)]
    air.hoops(m, np.arange(-11.4, -3.2, 1.), shape, .05, (.1, .03), PRIMER)
    planks(m, -9., -3.3, 1.2)
    for s in (1, -1):
        tail = air.wing((s * .3, -9.5, 2.25), (s * 5.3, -10.6, 2.45), 2.3, 1.1, .1, 9, 7)
        out.append(skin(m, tail, WING, lambda p, s=s: np.minimum(torn(p, 31 + s, .2), np.where((p[:, 0] * s > 3.7) & (s < 0), 3.9 - p[:, 0] * s + 1.2 * (noise(p, .6, 3) - .5), 9)), refine=1))
        air.spars(m, tail, ribs=6, tint=PRIMER)
    fin = air.wing((0, -8.6, 2.4), (0, -10.9, 6.9), 3.4, 1.3, .1, 10, 7)
    out.append(skin(m, air.wing((0, -8.6, 2.4), (0, -10.9, 6.9), 3.4, 1.3, .1, 10, 7, (.6,)), FIN, lambda p: torn(p, 41, .16), refine=1))
    air.spars(m, fin, ribs=6, tint=PRIMER)
    frames(m, net, holes)
    air.wires(m, [(x, -3.3, z, 1) for x, z in ((-.9, 2.6), (.1, 3.), (.9, 2.7))], 1.2)
    return out


def frames(m, net, holes):
    """Rims for the windows that lie in this part of her."""
    for y, z in PORTS:
        if net[0, 0, 1] < y < net[-1, 0, 1]:
            r, mid = (np.interp(y, SHAPE[:, 0], SHAPE[:, k]) for k in (1, 2))
            x = math.sqrt(max(r * r - (z - mid) ** 2, .01)) + .012
            for s in (-1, 1):
                at, out = np.array((s * x, y, z)), unit(np.array((s * x, 0, z - mid)))
                far = holes(at[None])[0]
                off, grown = lifted(m, at, out, far, BODY)
                if far > .24 and grown < .08:          # else there is no skin to hold it, or none to be seen
                    air.window(m, at + out * off, out, .4, .4)


def planks(m, y0, y1, wide):
    """Her floor, laid across, a few of the boards gone."""
    for k, y in enumerate(np.arange(y0, y1, .3)):
        if k % 7 != 4 or k % 3 == 0:
            r, mid = (np.interp(y, SHAPE[:, 0], SHAPE[:, j]) for j in (1, 2))
            w = min(wide, math.sqrt(max(r * r - (mid - .72) ** 2, .04)) - .07)
            beam(m, "dock", (-w, y + .14, .68), (w + m.rnd(-.15, 0), y + .14, .68 + m.rnd(-.01, .01)), .27, .05, bevel=0, tint="#8b806a", vary=.12)


def wing(m, s, tip_z):
    """One of her wings; the right one is high enough at its tip to sit on, the left one is in the sand."""
    net = air.wing((s * 1.25, 2.4, .72), (s * 16.35, .9, tip_z), 4.5, 1.9, .13, 24, 9)
    cut_ = (lambda p: np.where(s < 0, 15.2 + p[:, 0] + 1.6 * (noise(p, .8, 5) - .5), 9.))
    flap = lambda p: np.where((p[:, 1] < -1.15) & (np.abs(p[:, 0] * s - 4.6) < 2.1), -1., 9.)          # a flap has dropped off
    out = skin(m, net, WING, lambda p: np.minimum(np.minimum(torn(p, 51 + s, .2), cut_(p)), flap(p)))
    air.spars(m, net, ribs=15, tint=PRIMER, t1=.97 if s > 0 else .88)
    return out


# engines, cockpit, cargo ----------------------------------------------------------------------------------------------------------------

def engines(m):
    for s, z in ((1, 1.22), (-1, .98)):
        with m.at(s * 5.2, 3.75, z, tip=-90 + 4 * s, lean=3 * s):
            lathe(m, "steel", [(0, -2.75), (.5, -2.6), (.66, -1.6), (.72, -.75), (.7, -.36), (0, -.36)], seg=18, tint=METAL)
            if s > 0:
                lathe(m, "steel", [(.72, -.72), (.78, -.6), (.78, .12), (.72, .22), (.66, .2), (.68, .1), (.7, -.6)], seg=18, tint="#2f7a6a")
            air.radial(m, .62, 3, 1.05, 1.)
        rod(m, "rust", (s * 5.62, 2.2, z - .5), (s * 5.7, 1., z - .62), .09, 9)
    with m.at(-6.9, 5.3, .32, turn=35, tip=78, lean=14):          # the cowling of the left one came off
        lathe(m, "steel", [(.72, 0), (.79, .1), (.79, .84), (.72, .95), (.66, .92), (.7, .8), (.7, .04), (.72, 0)], seg=18, tint="#2f7a6a")
    for s in (-1, 1):
        with m.at(s * 5.2, 2.1, .42, lean=90):
            lathe(m, "rubber", [(.16, -.13), (.4, -.16), (.5, -.08), (.5, .08), (.4, .16), (.16, .13)], seg=16)
            lathe(m, "steel", [(0, -.1), (.17, -.125), (.17, .125), (0, .1)], seg=12, tint="#7d8080")


def cockpit(m):
    """Two seats, two yokes, a panel with its dials, all of it green with weed."""
    box(m, "steel", (-1.1, 9.25, 1.3), (1.1, 9.5, 2.2), bevel=.03, tint="#3a3f3c")
    for k in range(10):
        x, z = -.8 + .4 * (k % 5), 1.72 + .28 * (k // 5)
        with m.at(x, 9.25, z, tip=90):
            lathe(m, "steel", [(.1, 0), (.1, .025), (.085, .03), (0, .02)], seg=10, tint="#b9b7a2" if k % 3 else "#26292b")
    for x in (-.55, .55):
        air.seats(m, x, 8.1, .74, 1, tint="#6a4a34", second="#8a6a4a", arms=False, back=m.rnd(0, 12))
        rod(m, "steel", (x, 8.95, .74), (x, 8.75, 1.42), .025, 6, tint="#55595a")
        tube(m, "rubber", [(x - .17, 8.72, 1.58), (x - .17, 8.74, 1.42), (x + .17, 8.74, 1.42), (x + .17, 8.72, 1.58)], .018, 5)


def cargo(m):
    """Bales in rows forward and aft, lashed down; those that weren't went out through the break and the door, with one honest parcel."""
    loot.stacked(m, -.95, 4.3, .71, 3, 3, 2, .3)
    with m.at(**TAIL):
        loot.stacked(m, -.9, -6.2, .71, 3, 2, 3, .5)
    for k, (x, y, z, turn, tip, torn_) in enumerate(((.3, -1.6, .02, 30, 6, True), (-.9, -2.5, .02, -20, -8, False), (1.1, -2.3, .05, 75, 10, False), (-.1, -2.9, .34, 10, 14, False), (2.6, 1.6, .02, 50, 0, True), (3.2, 2.9, .0, -15, 12, False), (2.4, .1, .05, 100, -10, False),
                                                       (1.9, -2.9, .0, 15, 0, False), (-2.2, -2.2, .0, 65, 5, True), (-1.2, .6, .71, 8, 0, False), (.5, 1.4, .71, -12, 0, True), (-.3, -.5, .71, 30, 0, False))):
        loot.bale(m, x, y, z, turn, tip, look=k, torn=torn_, mark="#c8392b" if k % 4 == 1 else None)
    loot.spill(m, [(.3, -1.9, .05, 9), (2.8, 1.8, .03, 11), (-2.3, -2.3, .03, 7)], .8)
    for y in (4.9, 6.1):
        tube(m, "rope", [(-1.35, y, .74), (-1., y, 1.55), (.9, y + .1, 1.57), (1.35, y, .74)], .018, 5, tint="#a89c78")
    with m.at(3.9, .6, .0, turn=-25, tip=5):
        box(m, "freshply", (-.35, -.35, 0), (.35, .35, .6), bevel=.01, tint="#d0bd96")
        for turn in (0, 90, 180, 270):
            with m.at(turn=turn), m.at(0, -.352, 0):
                flat(m, "paint", [("#a8281c", moved(lay("URGENT", "stencil", fit=(.56, .2)), 0, .33))], -.001)


def loose(m):
    """Skin and a blade on the sand about her."""
    for x, y, w, d, turn in ((4.2, -3.6, 1.6, 1., 30), (-4.6, 5.8, 1.3, .9, 80), (-3.4, -4.8, 1.8, 1.1, -25), (8.8, 4.1, 1.2, .8, 55), (-11, 3.4, 1.4, .8, 15)):
        with m.at(x, y, -.06, turn=turn, tip=m.rnd(-5, 5), lean=m.rnd(-5, 5)):
            u, v = np.meshgrid(np.linspace(-w / 2, w / 2, 8), np.linspace(-d / 2, d / 2, 6))
            net = np.stack([u, v, .16 * np.cos(u * 1.7) + .05 * np.sin(v * 6)], -1)
            edge = lambda p, w=w, d=d, x=x: np.minimum(w / 2 - np.abs(p[:, 0]), d / 2 - np.abs(p[:, 1])) + .5 * noise(p, .6, x) - .4
            skin(m, net, Look("plates", bare, **{**LOOK, "crust": .36, "scrap": .1, "curl": .1, "width": .15}), edge, refine=1)
    with m.at(5.4, -3.4, .12, turn=100, tip=4):          # the flap
        skin(m, air.wing((-2., .3, 0), (2., .3, 0), .8, .8, .12, 8, 5), WING, lambda p: torn(p, 77, .1), refine=1)


# writing, birds -----------------------------------------------------------------------------------------------------------------------------

def words(m):
    """Her name and who carries it: a pelican with a parcel in its bill, on both sides of the nose."""
    for s in (-1, 1):
        with m.at(s * 1.16, 6.9, 0, turn=90 * s):
            cuts = [[(x, 0), (x, 4)] for x in np.arange(-1.6, 1.7, .2)] + [[(-3, z), (3, z)] for z in np.arange(1.1, 2.6, .12)]
            art = [(p, moved(q, -.62 * s, 1.0, size=.95)) for p, q in drawings.drawing("pelican")]
            air.written(m, art, cuts, .62, .006, look=BODY)
            air.written(m, [("#a8281c", moved(lay("LA PUNTUAL", "script", .27, fine=.03), .72 * s, 1.5))], cuts, .62, .007, 1., look=BODY)
    with m.at(**TAIL):
        for s in (-1, 1):
            with m.at(s * .02, -10.6, 0, turn=90 * s):
                cuts = [[(x, 2), (x, 7)] for x in np.arange(-1.6, 1.7, .25)]
                air.written(m, [("#e8e4d4", moved(lay("SOL 26", "block", .62), 0, 3.55))], cuts, .4, .006, look=FIN)


def limed(m, y):
    """White that lies on her round back near y, where there still is one. 32 triangles."""
    a, r, w = m.rnd(0, 6.3), .5 * m.rnd() ** .5, m.rnd(.2, .5)
    d, (u, v) = w * m.rnd(.6, 1.2), np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 5))
    fade = np.clip(1.035 - .8 * np.hypot(u, v) + m.dice.uniform(-.14, .14, u.shape), 0, 1)
    fade[[0, -1]] = fade[:, [0, -1]] = 0
    turn, ring = math.pi / 2 - (r * math.cos(a) + u * w / 2) / 1.7, air.ROUND[::-1]
    x, z = (np.interp(turn, ring, side) for side in shape(0., ring))
    net = np.stack([x, y + r * math.sin(a) + v * d / 2, z], -1)
    left, out, uv = left_in_front(net.reshape(-1, 3)), np.stack([np.cos(turn), 0 * turn, np.sin(turn)], -1), net[..., :2] * 3 + m.dice.uniform(0, 5, 2)
    off = np.reshape([lifted(m, p, n, max(k, 0), BODY)[0] for p, n, k in zip(net.reshape(-1, 3), out.reshape(-1, 3), left)], (5, 5, 1))
    if (left > .03).any():
        m.grid("wallpaint", net + out * (off + .013), uv=uv, tint=shags.WHITE, fade=fade.ravel() * (left > .03))


def dry(m):
    """What stands out of the sea belongs to the birds."""
    with m.at(**TAIL):
        birds.pelican(m, 0, -11.55, 6.88, 25)
        for s in (-1, 1):
            with m.at(0, -11.6, 0, turn=90 * s):
                for x in (-.35, .1, .5):
                    wear.runs(m, x, 6.7, .16, m.rnd(.7, 1.7), y=-.1)
    for y, turn, drying in ((5.6, 90, False), (4.2, -80, True), (1.4, 100, False)):
        shags.cormorant(m, 0, y, 3.2, turn, drying)
    for _ in range(10):
        limed(m, m.pick((5, 3, 1)))
    tube(m, "rubber", fittings.hang((0, 7.6, 3.45), (.2, .6, 3.25), .05, 8), .008, 4, tint="#3a3a36")
    rod(m, "steel", (0, 7.6, 3.2), (0, 7.55, 3.8), .018, 6, tint="#8a8f8c")
