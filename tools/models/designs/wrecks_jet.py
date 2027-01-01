"""Flight 419 of Air Manana, as it lies since the pelicans: down on its belly, leaning to the right, broken behind the wing. Everybody got out, so what one finds by torchlight is
what they left: seats, masks still hanging, cases, a bar upstairs.

Its frame is that of the jet in the air (kit_jet.py), wheels at zero, nose to +y; LIE puts it on the sand. What is inside is in wrecks_jet_cabin.py.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.finish import noise
from shop.letters import lay, moved
from shop.solids import beam, lathe, rod, tube

from . import wrecks_air as air, wrecks_jet_cabin as cabin
from .wrecks_air import DOORS, LOW, R, UP, hump_at, jumbo, middle, reach_at
from .wrecks_growth import reef, shaggy
from .wrecks_skin import Look, drowned, skin, soft
from .wrecks_subs import drift

LIE = dict(z=-2.6, tip=2., lean=5.7)
AFT = dict(x=.5, y=-.9, z=-.15, turn=3.2, lean=-2.5)          # how the after part has shifted since it broke
WHITE, BELLY, TEAL, SUN = "#d2d6d2", "#8b9294", "#15626c", "#dd7a22"
TURN = np.radians(np.sort(np.concatenate([np.linspace(270, -90, 29), [-2.6, -3.6, -9, -10, 182.6, 183.6, 189, 190]]))[::-1])
ENGINES = ((21., -5.5, UP - 2.45, 1), (11.6, 1.5, UP - 3., -1))          # the two still hanging


BANDS = ((0, 1.5, SUN), (2.3, 3.8, "#e8a93c"), (4.6, 99, TEAL))          # metres aft of the first one's edge


def banded():
    """The after body's rings, set askew as the bands are painted, with a ring on both sides of every edge: paint changes from ring to ring."""
    edges = np.array([-19.5 - e for band in BANDS for e in band[:2] if e < 9])
    at = np.array([y for y in np.arange(-35.9, -7.4, 1.) if np.abs(edges - y).min() > .35])
    at = np.sort(np.concatenate([[-36.1], at, edges - .015, edges + .015]))
    net = []
    for s in at:
        y = s + 2.4 * np.sin(TURN) * soft(s, -35.5, -25.)
        net.append(np.column_stack([jumbo(y, TURN)[0], y, jumbo(y, TURN)[1]]))
    net[0] = net[0].mean(0) + (net[0] - net[0].mean(0)) * .1
    return np.array(net)


def paint(p):
    """White above, grey below, a teal line, and behind the wing the bands of a low sun."""
    r, mid = reach_at(p[:, 1]), middle(p[:, 1])
    up = (p[:, 2] - mid) / r
    rgb = np.where((up < -.17)[:, None], light(BELLY), light(WHITE))
    rgb = np.where(((up > -.17) & (up < -.05))[:, None], light(TEAL), rgb)
    far = -p[:, 1] - 19.5 + 2.4 * up
    for a, b, tone in BANDS:
        rgb = np.where(((far > a) & (far < b))[:, None], light(tone), rgb)
    film = .2 + .5 * soft(noise(p * (1, 1, .6), 2.2, 9), .4, .8)
    return rgb + (light("#6d705c") - rgb) * (film * (.55 + .45 * (up < -.1)))[:, None]


def wing_paint(p):
    """Grey metal with its walkways, sooted behind and over the engines."""
    rgb = np.repeat(np.reshape(light("#a9afb0"), (1, 3)), len(p), 0) * (.78 + .4 * noise(p, 2.4, 3))[:, None]
    for x, y in ((11.6, -4.5), (-11.6, -4.5), (21., -11.), (-21, -9.)):
        near = soft(2.6 + 2 * noise(p, 1.5, 5) - np.hypot(p[:, 0] - x, (p[:, 1] - y) * .45), 0, 2.2)
        rgb = rgb + (light("#1f1d1b") - rgb) * near[:, None] * .9
    return rgb


SKIN = dict(rust="#85806f", bare_tint="#9aa09e", worn=.3, crust=.36, lump=.09, thick=.045, curl=.7, width=.7, scrap=1.2, patch=2.6, picture=1.35, inner="foam", inner_tint="#9a9c8c")
BODY, WING = Look("plates", paint, seed=3., **SKIN), Look("plates", wing_paint, seed=5., **{**SKIN, "curl": .4, "crust": .38, "thick": .012, "inner": "steel", "inner_tint": air.PRIMER})
FIN = Look("plates", lambda p: light(TEAL) * (.75 + .4 * noise(p, 2.2, 4))[:, None], seed=7., **{**SKIN, "thick": .014, "inner": "steel", "inner_tint": air.PRIMER})


def torn(p, seed, share, big=3.4):
    return (1 - share) * 2.6 - (noise(p, big, seed) * .7 + noise(p, big * .3, seed + 1) * .3) * 3.1


def openings(p):
    """The doors, all open, both panes of the cockpit, and the windows in cabin.OUT."""
    left, out = np.full(len(p), 9.), np.abs(p[:, 0])
    for a, b in DOORS:
        left = np.minimum(left, np.maximum(np.abs(p[:, 1] - (a + b) / 2) - .78, np.abs(p[:, 2] - UP + .06) - 1.1) + 9 * (out < 1.9))
    top = p[:, 2] - middle(p[:, 1]) - .58 * reach_at(p[:, 1])
    left = np.minimum(left, np.maximum(np.maximum(np.abs(p[:, 1] - 29.35) - .95, np.abs(out - .9) - .8), -top))
    for k, (y, z) in enumerate(cabin.PANES):
        if k in cabin.OUT:
            left = np.minimum(left, np.maximum(np.abs(p[:, 1] - y) - .17, np.abs(p[:, 2] - z) - .25) + 9 * (out < 1.5))
    return left


def whole(p):
    """Metres from any tear in the forward part's skin; its doors and windows are in openings()."""
    end = p[:, 1] + 8.5 + 2. * (noise(p, 2.2, 17) - .5) + .8 * (noise(p, .7, 18) - .5)
    crack = np.abs(p[:, 1] - 16.6 - .8 * np.sin(p[:, 0] * 1.7) + .5 * noise(p, .8, 4)) - .75 * soft(p[:, 2], UP + .8, UP + 4.) + .25          # it cracked over the forward cabin too
    sound = 9 * (np.abs(p[:, 2] - UP - 2.) < .9) * ((p[:, 1] > 1.5) & (p[:, 1] < 13.5))          # its name can still be read
    return np.minimum(end, np.minimum(crack, torn(p, 11, .2) + 9 * (p[:, 1] > 27)) + sound)


def whole_aft(p):
    end = -10.9 - p[:, 1] + 2. * (noise(p, 2.2, 27) - .5) + .8 * (noise(p, .7, 28) - .5)
    return np.minimum(end, torn(p, 23, .24) + 9 * (p[:, 1] < -33))


def flight(m):
    faces = []
    with m.at(**LIE):
        faces += forward(m)
        with m.at(**AFT):
            faces += aft(m)
        with drowned(m, .36, .03, mute=.85, seed=4, patch=1., large=.35) as s:
            for x, y, z, side in ENGINES:
                with s.at(x * side, y, z):
                    engine(s, side)
            cabin.forward(s)
            with s.at(**AFT):
                cabin.aft(s)
        for side in (-1, 1):
            name(m, side)
    with drowned(m, .44, .04, mute=.85, seed=6, patch=.9) as s:
        cabin.strewn(s)
        for x, y, turn, tip in ((-17., -17., 45, 5), (16., 15., -72, -6)):
            with s.at(x, y, .95, turn=turn, tip=tip, lean=24):
                engine(s, 0)
    with m.at(-29, -11.5, .55, turn=12, lean=-4):          # the left wing's tip
        tip = air.wing((3.9, 4.6, .1), (-4., 1.2, -.1), 6.4, 3.8, .07, 12, 9)
        faces.append(skin(m, tip, WING, lambda p: np.minimum(torn(p, 61, .2), 3.4 - p[:, 0] + 2 * (noise(p, 1.2, 5) - .5)), refine=1))
        air.spars(m, tip, ribs=7)
    for x, y, r, high in ((3.4, 14, 3.6, .9), (-3.6, 20, 3., .6), (3., -24, 3.4, .8), (-3.2, -5, 3.4, .7), (24, -12, 3.6, .5), (-16.2, -17.5, 2.2, .5), (16.6, 14, 2., .45), (-27, -9, 3.6, .4), (.4, 26.5, 4.3, 1.25), (-19, -4, 3., .35)):
        drift(m, x, y, r, high)
    low = lambda p: p[:, 2] > .3
    reef(m, faces, 60, low, 1.9, 1., ("fan", "rod", "fan"), .12), reef(m, faces, 70, low, .8, .5, ("fan", "fan", "rod"), .15)
    shaggy(m, faces, 260, .7, low)


def forward(m):
    """From the break to the nose, with both wings."""
    ys = np.concatenate([np.arange(-10.2, 25.6, 1.), [26.2, 27.1, 28., 28.8, 29.5, 30.2, 30.9, 31.5, 31.9, 32.05]])
    net = air.body(ys, jumbo, TURN)
    net[-1] = net[-1].mean(0) + (net[-1] - net[-1].mean(0)) * .05
    out = [skin(m, net, BODY, whole, uv=air.sheets(net, R), neat=openings)]
    air.hoops(m, np.arange(-8., 27.5, 1.3), jumbo, .1, (.14, .04), air.PRIMER, lambda y, k: any(abs(y - (a + b) / 2) < .9 for a, b in DOORS) and k in (2, 3, 8, 9))
    cabin.panes(m, BODY, whole, -8.4, 31)
    out += wing(m, 1, 30.)
    out += wing(m, -1, 22.)
    return out


def aft(m):
    """Behind the break: the last cabin, the tail."""
    net = banded()
    out = [skin(m, net, BODY, whole_aft, uv=air.sheets(net, R), neat=openings)]
    air.hoops(m, np.arange(-33.5, -11.4, 1.3), jumbo, .1, (.14, .04), air.PRIMER, lambda y, k: abs(y + 13.4) < .9 and k in (2, 3, 8, 9))
    cabin.panes(m, BODY, whole_aft, -19, -11.4)
    for s in (1, -1):
        net = air.wing((s * .6, -27.5, UP + 2.), (s * 11., -34, UP + 2.9), 7.3, 3., .09, 12, 9)
        out.append(skin(m, net, WING, lambda p, s=s: np.minimum(torn(p, 33 + s, .2), np.where(s < 0, 9.3 + p[:, 0] + 1.6 * (noise(p, 1., 3) - .5), 9)), refine=1))
        air.spars(m, net, ribs=8)
    fin = air.wing((0, -23.5, UP + 2.4), (0, -33.2, UP + 13.6), 10.8, 4.6, .085, 16, 9)
    out.append(skin(m, fin, FIN, lambda p: torn(p, 43, .13) + 4 * ((np.hypot(p[:, 1] + 31.4, p[:, 2] - UP - 8.4) < 2.6) | ((np.abs(p[:, 1] + 34.5) < 2.2) & (np.abs(p[:, 2] - UP - 11.7) < 1.2)))))
    air.spars(m, fin, ribs=11)
    for s in (-1, 1):
        with m.at(-s * .05, -31.4, 0, turn=90 * s):
            cuts = [[(-4, z), (4, z)] for z in np.arange(UP + 6, UP + 13.5, .5)] + [[(x, 8), (x, 20)] for x in np.arange(-5, 5.1, .5)]
            sun = [[np.array([(2. * math.cos(a), UP + 8.4 + 2. * math.sin(a)) for a in np.linspace(0, math.tau, 29)[:-1]])]]
            bars = [[np.array([(-2.1, z), (2.1, z), (2.1, z + h), (-2.1, z + h)])] for z, h in ((UP + 7.9, .14), (UP + 7.45, .2), (UP + 6.95, .28))]
            air.written(m, [(SUN, sun), (TEAL, bars), ("#e6e4d8", moved(lay("419", "block", 1.35), -3.1 * s, UP + 11.7))], cuts, 1.4, .012, look=FIN)
    return out


def wing(m, s, tip):
    """One wing. The right one is whole to its winglet; the left broke outside the outer engine's place."""
    share = (tip - 2.6) / 27.4
    net = air.wing((s * 2.3, 9., UP - 1.75), (s * tip, 9 - 22 * share, UP - 1.75 + 2. * share), 14.5, 14.5 - 10.5 * share, .075, 24 if s > 0 else 18, 10)
    rag = lambda p: np.where(s < 0, tip - .9 + p[:, 0] + 3. * (noise(p, 1.7, 5) - .5) + .9 * (noise(p, .5, 6) - .5), 9.)
    flap = lambda p: np.where((np.abs(p[:, 0]) > 5) & (np.abs(p[:, 0]) < 9.6) & (p[:, 1] < -3.9 - .1 * np.abs(p[:, 0])), -1., 9.) if s > 0 else np.full(len(p), 9.)
    out = [skin(m, net, WING, lambda p: np.minimum(np.minimum(torn(p, 51 + s, .2), rag(p)), flap(p)), refine=1 if s > 0 else 2)]
    air.spars(m, net, (.16, .42, .66), 16 if s > 0 else 12, t1=.97 if s > 0 else .93)
    if s > 0:
        let = air.wing((tip - .05, -13., UP + .3), (tip + .35, -14.4, UP + 2.9), 3.4, 1.4, .07, 7, 7)
        out.append(skin(m, let, FIN, lambda p: torn(p, 71, .1), refine=1))
    return out


# engines ---------------------------------------------------------------------------------------------------------------------------------

def engine(m, side):
    """A big fan in its cowl, some blades gone where the birds went in, soot behind. side 0 lies on the sand, its cowl open and without its pylon. 1,700 triangles."""
    with m.at(tip=-90):
        rows = ((.82, -1.9, 1.), (1.0, -1.5, 1.), (1.16, -1., .9), (1.27, -.3, .75), (1.33, .4, .5), (1.34, .95, .25), (1.33, 1.4, .1), (1.3, 1.9, 0), (1.22, 2.26, 0), (1.13, 2.3, 0), (1.07, 2.05, .2), (1.05, 1.2, .5), (1.05, .7, .7))
        turn = np.linspace(0, math.tau, 25)
        net = np.array([[(r * math.cos(a), r * math.sin(a), z) for a in turn] for r, z, _ in rows])
        soot = np.repeat([k for *_, k in rows], 25) * (.55 + .9 * noise(net.reshape(-1, 3), .9, 5 + side))
        tone = np.where((np.repeat([z for _, z, _ in rows], 25) > 1.85)[:, None], light("#b9bdbb"), light(WHITE))
        m.grid("plates", net, tint=np.clip(tone + (light("#1c1a18") - tone) * np.clip(soot, 0, 1)[:, None], 0, 1))
        m.grid("steel", [[(r * math.cos(a), r * math.sin(a), z) for r, z in ((.82, -1.9), (.975, -1.5), (1.07, -1.28))] for a in turn], tint="#2a2624")          # the cowl's inside behind her, folded as its outside is
        lathe(m, "steel", [(1.05, .75), (0, .74)], seg=22, tint="#2a2b2a")
        lathe(m, "steel", [(.6, -1.34), (1.04, -1.3)], seg=22, tint="#2a2624")
        lathe(m, "steel", [(0, -3.), (.34, -2.9), (.56, -2.2), (.66, -1.4)][::1], seg=14, tint="#4a423a")
        lathe(m, "steel", [(.34, 1.1), (.3, 1.4), (.17, 1.72), (0, 1.84)], seg=14, tint="#3a3f42")
        tube(m, "paint", [(.33 * (1 - t) * math.cos(9 * t), .33 * (1 - t) * math.sin(9 * t), 1.16 + .66 * t) for t in np.linspace(0, .9, 12)], .018, 4, tint="#e6e4d8")
        fan(m, side)
    if side:
        beam(m, "steel", (0, -.6, 1.1), (0, -2.4, 1.9), .26, 1.3, bevel=.05, tint="#9fa5a6")
    else:
        tube(m, "rubber", [(.3, -.4, 1.25), (.5, -.3, 1.9), (.9, .2, 1.5)], .05, 6), rod(m, "steel", (-.2, -1.2, 1.1), (-.4, -1.5, 1.85), .07, 7, tint="#77736a")


def fan(m, side):
    for k in range(20):
        if (k * 7 + side) % 9 in (0, 1, 2)[:1 + (side == 0) * 2]:
            continue
        a = k * math.tau / 20
        out, over = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
        bent = m.rnd(-.06, .06) + (.18 if k % 6 == 2 else 0)
        net = []
        for r, w, c, d in ((.3, .1, .5, 1.), (.68, .13, .75, .75), (1.02, .14, .95, .5)):
            wide, mid = over * c + np.array((0, 0, d)), out * r + over * bent * r + (0, 0, 1.15)
            thick = np.cross(wide, out) * .012
            net.append([mid - wide * w, mid + thick, mid + wide * w, mid - thick, mid - wide * w])
        m.grid("steel", np.array(net), tint="#8f9696")


def name(m, s):
    with m.at(s * 1.2, 7.5, 0, turn=90 * s):
        cuts = [[(x, 0), (x, 12)] for x in np.arange(-6, 6.1, .5)] + [[(-9, z), (9, z)] for z in np.arange(UP + 1.2, UP + 3, .16)]
        air.written(m, [(TEAL, moved(lay("AIR MA\u00d1ANA", "motel", 1.1, fine=.02), 0, UP + 1.95))], cuts, 2.2, .012, .88, look=BODY)
