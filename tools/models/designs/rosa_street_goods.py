"""What Isla Rosa sells and eats: fish and what else comes out of the nets, chickens, bottles, candles, herbs, tins, telephones. Small kits, stamped many times."""
import math

import numpy as np

from parts.fittings import hoop
from parts.leaves import cards
from shop.colour import shade
from shop.colour import tint as light
from shop.mesh import Model, net_normals
from shop.solids import box, lathe, rod, tube

FISH = {  # long, high and thick as parts of that, then back, flank, belly, fin
    "snapper": (.42, .33, .15, "#a8382c", "#d9685a", "#eab9ac", "#b8483a"), "grunt": (.27, .34, .15, "#a68a3c", "#d8bd62", "#ece0b8", "#c9a13a"),
    "jack": (.5, .28, .13, "#3f5a66", "#9fb0b0", "#dfe3dc", "#c8a83c"), "parrot": (.38, .36, .16, "#2f7f8a", "#58aea4", "#c98a8a", "#d9708a"),
    "sardine": (.19, .2, .11, "#3d5566", "#aebcc0", "#dfe4e2", "#8a9698"), "barracuda": (.85, .13, .1, "#5a6a66", "#a9b5ae", "#dfe2d8", "#55625f"),
    "smoked": (.34, .3, .1, "#5a3418", "#8f5a26", "#a8742f", "#4a2a14"),
}


def fishkit(m, kind, both=False):
    """A fish lying on its side along x, its head at -x. 64 triangles; both=True has its other side too, for one that hangs."""
    long, high, thick, back, flank, belly, fin = FISH[kind]
    kit = Model("fish", int(m.dice.integers(1 << 30)))
    s = np.array([0, .07, .2, .38, .6, .8, .9])
    deep = np.array([.12, .55, .9, 1., .72, .3, .2]) * high * long / 2
    fat = np.array([.1, .6, 1., .95, .6, .22, .1]) * thick * long / 2
    around = np.linspace(0, math.pi, 5)
    rest = thick * long / 2 * .8
    sides = (1, -1) if both else (1,)
    for side in sides:
        p = np.stack([np.stack([(s - .5) * long, -np.cos(a) * deep, side * np.sin(a) * fat + rest], -1) for a in around])
        tones = np.stack([light(c) for c in (belly, belly, flank, back, back)])[:, None] * (1 - .25 * (s < .08))[None, :, None]
        tones = np.broadcast_to(tones, (5, 7, 3)).reshape(-1, 3).copy()
        p, tones = (p, tones) if side > 0 else (p[:, ::-1], tones.reshape(5, 7, 3)[:, ::-1].reshape(-1, 3))
        kit.grid("gloss", p, net_normals(p), None, tint=tones)
    _fins(kit, long, high, rest, fin, sides)
    for side in sides:
        x, y, z = -.385 * long, .07 * high * long, rest + side * fat[1] * 1.1
        kit.quads("gloss", [[(x - .012 * long, y - .016 * long, z), (x + .016 * long, y - .016 * long, z), (x + .016 * long, y + .016 * long, z), (x - .012 * long, y + .016 * long, z)][::side]], tint="black")
    return kit


def _fins(kit, long, high, rest, tint, sides):
    """Tail and back fin, flat as paper."""
    tail = [(.38 * long, -.02 * long), (.56 * long, -.17 * long), (.5 * long, 0), (.56 * long, .17 * long), (.38 * long, .02 * long)]
    top = [(-.15 * long, high * long * .44), (.2 * long, high * long * .32), (.08 * long, high * long * .68), (-.1 * long, high * long * .64)]
    for flat in (tail, top):
        q = np.array([(a, b, rest) for a, b in flat])
        t = np.array([(0, k, k + 1) for k in range(1, len(q) - 1)])
        for way in sides:
            kit.put("gloss", q + (0, 0, .0001 * way), t[:, ::way], np.repeat([[0., 0, way]], len(q), 0), tint=tint)


def strung_fish(m, a, b, n=6, kind="smoked", sag=.05):
    """Split fish hung by their tails along a wire, in the smoke."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "iron", a, b, .004, 4, end="none", tint="black")
    kit = fishkit(m, kind, True)
    for k in range(n):
        x, y, z = a + (b - a) * (k + .5 + m.rnd(-.15, .15)) / n
        with m.at(x, y, z - .5 * FISH[kind][0], turn=m.rnd(50, 130), lean=-90 + m.rnd(-6, 6)):
            with m.at(0, 0, -.8 * FISH[kind][2] * FISH[kind][0] / 2):
                m.place(kit, [(0, 0, 0)], vary=.1)


def chicken(m, x, y, z, turn=0., tint="#a8652a"):
    """Half a chicken opened flat on the grill, breast, thigh and wing, black where the bars have been. 130 triangles."""
    a, t = np.meshgrid(np.linspace(0, 2 * math.pi, 11), np.linspace(0, 1, 5))
    p = m.dice.uniform(0, 6, 2)
    far = 1 + .2 * np.cos(2 * a + .6) + .1 * np.sin(3 * a + p[0])
    net = np.stack([.088 * (1 - t ** 2.2) * far * np.cos(a), .058 * (1 - t ** 2.2) * far * np.sin(a), .046 * t ** .6 * (1 + .22 * np.sin(a * 2 + p[1]) * (1 - t))], -1)
    net[:, -1] = net[:, 0]
    burnt = np.clip(.42 + .6 * t + .22 * np.sin(net[..., 0] * 190) + m.dice.normal(0, .08, t.shape), .2, 1.1)
    burnt[:, -1] = burnt[:, 0]
    with m.at(x, y, z, turn=turn, size=m.rnd(.95, 1.12)):
        m.grid("gloss", net, None, None, tint=(light(tint) * burnt[..., None]).reshape(-1, 3))
        tube(m, "gloss", [(.05, .035, .02), (.095, .062, .024), (.125, .05, .018)], (.028, .025, .011), 6, tint=tint), rod(m, "smooth", (.12, .052, .018), (.155, .035, .016), .007, 4, tint="cream")
        tube(m, "gloss", [(-.04, .045, .018), (-.07, .075, .02), (-.03, .09, .012)], (.016, .013, .007), 5, tint="#7a4218")


def bottle(m, x, y, z, h=.24, r=.032, glass="#7a4a1c", cap="red", label=None, seg=7):
    """A bottle with a cap and perhaps a label. 60 triangles."""
    lathe(m, "bottleglass", [(0, 0), (r, 0), (r, h * .56), (r * .4, h * .74), (r * .36, h * .94)], x, y, z, seg, limit=60, tint=glass)
    lathe(m, "gloss", [(r * .46, h * .92), (r * .46, h), (0, h)], x, y, z, 5, limit=60, tint=cap)
    if label:
        lathe(m, "smooth", [(r * 1.03, h * .14), (r * 1.03, h * .44)], x, y, z, seg, limit=60, tint=label)


def crate(m, x, y, z, turn=0., tint="#c8443a", full=True, w=.44, d=.3, h=.25):
    """A beer crate of moulded plastic, its bottles' necks showing. 60 triangles and 24 a bottle."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            box(m, "plastic", (-w / 2, s * (d / 2 - .01) - .01, 0), (w / 2, s * (d / 2 - .01) + .01, h), bevel=0, tint=tint), box(m, "plastic", (s * (w / 2 - .01) - .01, -d / 2 + .02, 0), (s * (w / 2 - .01) + .01, d / 2 - .02, h * .62), bevel=0, tint=tint)
            box(m, "plastic", (s * (w / 2 - .01) - .01, -d / 2 + .02, h * .84), (s * (w / 2 - .01) + .01, d / 2 - .02, h), bevel=0, tint=tint)
        m.quads("plastic", [[(-w / 2, -d / 2, .03), (w / 2, -d / 2, .03), (w / 2, d / 2, .03), (-w / 2, d / 2, .03)]], tint="#3a1512")
        for i, j in np.ndindex(4, 3) if full else ():
            lathe(m, "bottleglass", [(.03, .12), (.03, .15), (.012, .2), (.012, .255), (0, .255)], (i - 1.5) * .1, (j - 1) * .09, .0, 5, limit=70, tint=("#6a4018", "#3a6a3a")[(i + j) % 5 == 0])


def fish_shower(m, kits, x, y, z, w, d, step, top, tip=0., turn=90., loose=8.):
    """Fish laid in rows over a slope w by d, each row lapping the one before it like tiles."""
    with m.at(x, y, z, tip=tip):
        for j in range(max(1, round(d / step[1]))):
            for i in range(max(1, round(w / step[0]))):
                a, b = (i + .5) * step[0] - w / 2, (j + .5) * step[1] - d / 2
                m.place(kits[j % len(kits)] if top else m.pick(kits), [(a + m.rnd(-.01, .01), b + m.rnd(-.01, .01), .012 * ((i + j) % 2) + m.rnd(0, .006), turn + m.rnd(-loose, loose), m.rnd(.9, 1.06))], vary=.07)


# what stands on a stall -------------------------------------------------------------------------------------------

def scale(m, x, y, z, tint="#3f7f8a", drop=.3, load=None):
    """A spring scale hanging from z, its pan on three wires, its face to +y. 260 triangles."""
    with m.at(x, y, z, turn=m.rnd(-12, 12)):
        rod(m, "iron", (0, 0, 0), (0, 0, -drop), .005, 4, end="none", tint="black")
        with m.at(0, 0, -drop - .11, tip=-90):
            lathe(m, "gloss", [(0, -.035), (.11, -.035), (.118, 0), (.11, .035), (.1, .036)], seg=14, limit=50, tint=tint), lathe(m, "smooth", [(.1, .036), (0, .037)], seg=14, tint="cream")
            m.quads("smooth", [[(-.005, -.02, .039), (.005, -.02, .039), (.035, .08, .039), (.028, .083, .039)]], tint="red")
        for a in (.5, 2.6, 4.7):
            rod(m, "iron", (0, 0, -drop - .22), (.15 * math.cos(a), .15 * math.sin(a), -drop - .5), .003, 3, end="none", tint="charcoal")
        lathe(m, "zinc", [(0, -.03), (.1, -.022), (.165, .02), (.155, .02), (.09, -.01), (0, -.016)], 0, 0, -drop - .5, 12, limit=50)
        if load:
            m.place(load, [(-.02, 0, -drop - .505, 20)])


def candle(m, x, y, z, tint="red", h=.19, lit=False, tall=False):
    """A candle in a tall glass with a saint on it that nobody knows, or a plain one. 60 triangles."""
    r = .022 if tall else .031
    lathe(m, "gloss" if not tall else "smooth", [(r * .95, 0), (r, h * .1), (r, h), (r * .8, h), (r * .7, h * .9), (0, h * .9)], x, y, z, 7, limit=60, tint=tint, vary=.06)
    if not tall:
        a = np.radians((-64.3, -64.3, -12.9, 38.6, 38.6))             # the glass has seven sides, and its label lies close on two of them, its edges turned in
        far = r * np.array((.97, 1.03, 1.03, 1.03, .97))
        ring = lambda t: np.stack([x + far * np.sin(a), y + far * np.cos(a), 0 * a + z + h * t], -1)
        m.grid("smooth", np.stack([ring(.22), ring(.78)])[:, ::-1], tint="#f2e4bd")
    if lit:
        lathe(m, "led", [(0, 0), (.007, .012), (0, .038)], x, y, z + h * .92, 5, limit=90, tint="#ffcf6a")


def phone(m, x, y, z, turn=0., tint="black", on=None, tip=0., cracked=False):
    """A telephone lying on its back. 20 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        box(m, "gloss", (-.036, -.075, 0), (.036, .075, .01), bevel=0, hide="" if tip else "b", tint=tint)
        m.quads("led" if on else "gloss", [[(-.031, -.066, .0125), (.031, -.066, .0125), (.031, .066, .0125), (-.031, .066, .0125)]], tint=on or "#10161c")
        for a, b, c in ((-.03, .02, .05), (-.01, -.05, .03), (.0, .02, -.06)) if cracked else ():
            m.quads("smooth", [[(a, b, .0135), (a + .002, b, .0135), (.022, c, .0135), (.02, c, .0135)]], tint="silver")


def herbs(m, x, y, z, what="glossy", tint=None, long=.42, wide=.13, ways=5):
    """A bunch of herbs hung by its stalks, heads down: cards of leaves all round, tied with cord. what is a plant of parts.leaves. 90 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 360), lean=m.rnd(-4, 4)):
        rod(m, "rope", (0, 0, .02), (0, 0, -.04), .004, 3, end="none", tint="sand")
        lathe(m, "thatch", [(.02, -.15), (.014, -.09), (.03, -.02), (0, -.02)], seg=6, limit=80, tint="#b5a865"), hoop(m, (0, 0, -.09), (0, 0, 1), .017, .005, "rope", 5, "sand")
        a = np.arange(ways) * 2 * math.pi / ways + m.dice.normal(0, .15, ways)
        out = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        cards(m, what, out * .006 - (0, 0, .11), out * (.16 + .3 * wide) - (0, 0, 1), out, long * m.dice.uniform(.85, 1.1, ways), 2.2 * wide, droop=.25, rows=2, tone=m.dice.uniform(.85, 1, ways),
              centre=(0, 0, -.1), bent=.8, tint=np.tile(light(tint), (ways, 1)), both=True)


def battery(m, x, y, z, turn=0., tint="#b3372c", size=1.):
    """A car battery that gives a house its light. 60 triangles."""
    with m.at(x, y, z, turn=turn, size=size):
        box(m, "plastic", (-.12, -.085, 0), (.12, .085, .16), bevel=.006, hide="b", tint="#23262a"), box(m, "plastic", (-.125, -.09, .16), (.125, .09, .19), bevel=.004, hide="b", tint=tint)
        for s in (-1, 1):
            lathe(m, "zinc", [(.012, 0), (.01, .025), (0, .025)], s * .085, .04, .19, 6, limit=60)
        m.quads("smooth", [[(.08, .0865, .03), (-.08, .0865, .03), (-.08, .0865, .13), (.08, .0865, .13)]], tint=tint)


def torch(m, x, y, z, turn=0., tint="red"):
    """An electric torch lying on its side."""
    with m.at(x, y, z, turn=turn):
        rod(m, "chrome", (-.08, 0, .022), (.04, 0, .022), .018, 7, tint=tint), rod(m, "gloss", (.04, 0, .03), (.085, 0, .03), .03, 8, tint="black")


def radio(m, x, y, z, turn=0., tint="#b3372c", w=.24, h=.14):
    """A transistor radio, its face to +y. 90 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-w / 2, -.03, 0), (w / 2, .03, h), bevel=.008, tint=tint)
        m.quads("grating", [[(w * .42, .0312, h * .15), (-.01, .0312, h * .15), (-.01, .0312, h * .85), (w * .42, .0312, h * .85)]], [(0, 0), (.2, 0), (.2, .2), (0, .2)], tint="silver")
        m.quads("smooth", [[(-.03, .0312, h * .55), (-w * .44, .0312, h * .55), (-w * .44, .0312, h * .82), (-.03, .0312, h * .82)]], tint="cream")
        with m.at(-w * .28, .031, h * .28, tip=-90):
            lathe(m, "chrome", [(.02, 0), (.018, .012), (0, .012)], seg=8, limit=50)
        rod(m, "chrome", (w * .45, -.02, h), (w * .1, -.02, h + .28), .003, 4)


ENDS = {"flowers": "#d9cdb6", "gingham": "#c98479", "madras": "#b8604a", "roses": "#d8c7ae", "bluecheck": "#8fa3b8"}          # patterned cloth at its cut edge


def bolt(m, x, y, z, w=.5, d=.26, t=.07, what="plain", tint="coral", turn=0.):
    """A piece of cloth folded for sale: soft, its fold to the front, and the layers to be seen at both ends. 60 triangles."""
    from parts import cloth
    with m.at(x, y, z, turn=turn):
        a, b = w / 2, d / 2
        edge = np.array([(-b, t), (b - .05, t * 1.03), (b - .012, t * .94), (b, t * .6), (b - .004, t * .25), (b - .025, .001)])
        slip = m.dice.normal(0, .004, (6, 1))
        net = np.stack([np.stack([x_ * (1 - .012 * np.arange(6) / 5) + slip[:, 0], edge[:, 0], edge[:, 1] * (1 + .05 * (x_ == 0))], -1) for x_ in (-a, 0, a)], 1)
        cloth.sheet(m, net, what, tint, fold=.05)
        plain = tint if what in cloth.TINTED else ENDS.get(what, "cream")
        for s, j in ((-1, 0), (1, 2)):
            rim = net[:, j] * (1, .998, 1)
            for k, share in enumerate((0, .33, .66)):                    # three layers, every other one in its own shade
                lo, hi = ([(rim[0, 0], y, z_ * part) for y, z_ in rim[:5, 1:]] for part in (share, share + .33))
                strip = np.array([lo, hi])
                m.grid("canvas", strip if s < 0 else strip[:, ::-1], np.broadcast_to((float(s), 0, 0), strip.shape), strip[..., 1:], tint=shade(plain, (.72, .95, .6)[k]))
        m.quads("canvas", [[(-a, -b, 0), (a, -b, 0), (a, -b, t), (-a, -b, t)]], tint=shade(plain, .8))


def bananas(m, x, y, z, hands=5, size=1., tint="#9db544", gone=.12):
    """A stem of plantains as it is cut, hung by its foot: fat fingers in close hands, thinner towards the flower; some already sold. 130 triangles a hand."""
    with m.at(x, y, z, turn=m.rnd(0, 360), size=size):
        rod(m, "rope", (0, 0, .0), (0, 0, -.14), .006, 4, end="none")
        end = -.2 - .115 * hands
        tube(m, "bare", [(0, 0, -.1), (.01, 0, end), (.05, .01, end - .16)], (.022, .017, .01), 5, tint="#7d8a4a")
        lathe(m, "smooth", [(0, -.13), (.03, -.07), (.02, 0), (0, .004)], .055, .012, end - .15, 5, limit=90, tint="#6a2f45")
        for k in range(hands):
            far, low = 1.05 - .09 * k, -.2 - .115 * k
            for i in range(7):
                if m.chance(gone if k else .4):
                    continue
                a = i * 2 * math.pi / 7 + k * .45 + m.rnd(-.06, .06)
                out = np.array([math.cos(a), math.sin(a), 0])
                line = [out * .025 + (0, 0, low), out * .085 * far + (0, 0, low - .025), out * .115 * far + (0, 0, low + .045), out * .1 * far + (0, 0, low + .115)]
                tube(m, "plastic", line, (.012, .024, .025, .008), 4, tint=tint, vary=.12)
