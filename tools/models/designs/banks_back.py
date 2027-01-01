"""The side of an offshore bank that is not on its brochure: garage and barrier, service door, bins, transformer, generator, where people smoke.

Things on a wall are in its own frame (x along, z up, outside is -y); things on the ground stand at x, y with their front to +y.
"""
import numpy as np

from parts import fittings, props, rooftop, signs_more, steel_more, yard_more
from parts.modern import bars
from shop.colour import tint as light
from shop.solids import beam, box, lathe, rod, tube

from .banks_shell import reveal, script


def garage(m, x, w=3.2, h=2.6, tint="silver", stuff="concrete", wall="stone", deep=.35, y=0., open_=0., text="NO ESTACIONAR"):
    """A garage door set back in its opening (cut the hole x - w/2 .. x + w/2, 0 .. h yourself): roller, striped jambs, a mirror, a lamp that turns yellow."""
    hole = (x - w / 2, 0, x + w / 2, h)
    reveal(m, hole, y, y + deep, stuff, wall, "lrt")
    steel_more.roller(m, x, 0, w, h, y + deep, open_, tint, hood=False, plain=True, age=.4)
    for s in (-1, 1):
        for k in range(5):
            a = x + s * (w / 2 + .01)
            bars(m, "steel", [(min(a, a + s * .09), k * .22, max(a, a + s * .09), (k + 1) * .22)], y - .03, y, "", tint=("yellow", "black")[k % 2])
    if text:
        script(m, text, .16, x, h - .55, y + deep - .07, "heavy", "#8a2f28")
    lathe(m, "lamp", [(.05, 0), (.055, .05), (.03, .1), (0, .11)], x + w / 2 + .3, y - .1, h + .02, seg=9)
    box(m, "steel", (x + w / 2 + .22, y - .18, h - .03), (x + w / 2 + .38, y, h + .02), .005, 2., tint="charcoal")


def keypad(m, x, y, z=.05, turn=0., tint="charcoal"):
    """A post with a card reader, leaning a little where cars have brushed it."""
    with m.at(x, y, z, turn, lean=m.rnd(-4, 4)):
        box(m, "steel", (-.05, -.05, 0), (.05, .05, 1.05), .006, 1., "b", tint=tint)
        box(m, "steel", (-.11, -.07, 1.05), (.11, .08, 1.38), .01, 2., tint="silver")
        with m.at(0, .08, 0, turn=180):
            bars(m, "plastic", [(-.07, 1.2, .07, 1.33)], -.006, 0, "lrtb", tint="black")
            bars(m, "plastic", [(.03, 1.1, .05, 1.12)], -.008, 0, "lrtb", tint="#ff5a3c")


def service(m, x, tint="slate", lamp="white", y=0., w=.95, number=None, lit=True):
    """A steel door on a wall, with its lamp, its bell and a warning. It sits in the wall's face: no hole is needed. One lamp a yard is enough: lit=False
    hangs a dead one."""
    steel_more.steel_door(m, x, 0, w, 2.08, y, tint, sign=False, age=.35)
    if lit:
        fittings.bulkhead(m, x, y, 2.42, tint=lamp, cage=False)
    else:
        with m.at(x, y, 2.42, tip=90):
            lathe(m, "plastic", [(.11, 0), (.11, .035), (.09, .07), (.055, .1), (0, .112)], seg=12, tint="#b5ae9a")
    fittings.doorbell(m, x + w / 2 + .2, y, 1.2)
    if number:
        script(m, number, .17, x, 1.66, y - .052, "heavy", "chalk")


def wheelie(m, x, y, z=.05, turn=0., tint="#3b5a46", lid=None, open_=0.):
    """A wheeled bin: a tapering body with a rim, a sloping lid, a bar to pull it by. 130 triangles."""
    with m.at(x, y, z, turn):
        lo, hi = np.array([(-.22, -.24), (.22, -.24), (.22, .2), (-.22, .2)]), np.array([(-.28, -.34), (.28, -.34), (.28, .32), (-.28, .32)])
        rows = np.stack([np.column_stack([q, np.full(4, v)]) for q, v in ((lo, .06), (hi, .96), (hi * 1.05, .96), (hi * 1.05, 1.01))])
        net = np.concatenate([rows, rows[:, :1]], 1)
        faces = [[net[i, j], net[i, j + 1], net[i + 1, j + 1], net[i + 1, j]] for i in range(3) for j in range(4)]
        m.quads("plastic", faces, tint=tint)
        m.quads("soil", [[(-.294, -.357, 1.009), (.294, -.357, 1.009), (.294, .336, 1.009), (-.294, .336, 1.009)]], tint="#6d675c")       # full to the brim
        with m.at(0, -.34, 1.01, tip=open_):
            box(m, "plastic", (-.3, 0, 0), (.3, .7, .05), .015, 1., tint=lid or tint)
        for s in (-1, 1):
            with m.at(s * .25, -.27, .1, lean=90):
                lathe(m, "rubber", [(0, -.03), (.1, -.03), (.1, .03), (0, .03)], seg=10, tint="black")
        rod(m, "plastic", (-.24, -.39, .98), (.24, -.39, .98), .016, 6, tint="black")


def binstore(m, n=3, w=None, tint="#8d7f6a", high=1.5, tints=("#3b5a46", "#3b5a46", "#2f5b94", "#8a3a30"), cap="stone"):
    """Wheeled bins behind three low walls, open to +y, about the middle of its back at y = 0. One of them won't shut."""
    w = w or n * .74 + .5
    for lo, hi in (((-w / 2 - .12, 0, 0), (w / 2 + .12, .12, high)), ((-w / 2 - .12, .12, 0), (-w / 2, 1.15, high)), ((w / 2, .12, 0), (w / 2 + .12, 1.15, high))):
        box(m, "concrete", lo, hi, .012, 1., "b", tint=tint)
        box(m, "concrete", (lo[0] - .03, lo[1] - .03, hi[2]), (hi[0] + .03, hi[1] + .03, hi[2] + .05), .01, 2., tint=cap)
    for k in range(n):
        wheelie(m, (k - (n - 1) / 2) * .74 + m.rnd(-.03, .03), .62 + m.rnd(-.05, .12), .05, m.rnd(-7, 7), tints[k % len(tints)], open_=(0, 24, 0, 9)[k % 4])
    props.prop(m, "binbag", w / 2 + .5, .75, .05, m.rnd(0, 90), light=True)
    props.prop(m, "carton", -w / 2 - .45, .5, .05, 12, light=True)


def chute(m, x, z0, z1, y=-.95, tint="#e2b022"):
    """A builder's rubbish chute down a wall, in the wall's own frame: plastic buckets without a bottom, each hung in the one above, from a bar across a window at z1.
    60 triangles a bucket."""
    n, sway = max(2, round((z1 - z0) / .92)), m.rnd(.05, .09)
    for k in range(n):
        z = z1 - k * (z1 - z0) / n
        with m.at(x + sway * np.sin(k * .9), y + .05 * np.cos(k * .7), z, 0, m.rnd(-2, 2), m.rnd(-2, 2)):
            lathe(m, "plastic", [(.2, -1.08), (.28, -.05), (.305, -.04), (.305, 0)] + [(.17, -.06)] * (k > 0), seg=10, tint=tint)
            if k in (0, n - 1):                                             # only here can one look inside
                lathe(m, "plastic", [(.28, -.01), (.19, -1.075)], seg=10, tint="#8a6a1c")
    for s in (-1, 1):
        rod(m, "iron", (x + s * .31, y, z1 - .02), (x + s * .31, y, z0 + .3), .009, 4, 99., tint="grey")
        rod(m, "steel", (x + s * .31, y - .1, z1 + .28), (x + s * .31, .3, z1 + .28), .024, 6, tint="orange")
        rod(m, "iron", (x + s * .31, y, z1 + .28), (x + s * .31, y, z1 - .03), .012, 4, tint="grey")
    rod(m, "steel", (x - .5, y, z1 + .28), (x + .5, y, z1 + .28), .024, 6, tint="orange")
    sheet = [(x - .42, .1, z1 + .2), (x - .3, y + .1, z1 - .04), (x + .3, y + .1, z1 - .04), (x + .42, .1, z1 + .2)]
    m.quads("ply", [sheet, [(a, b, c - .018) for a, b, c in sheet[::-1]]], tint="#b59a6c")       # the board it slides down on


def skip(m, x, y, z=.05, turn=0., w=3.3, d=1.65, h=1.2, tint="#2f6f9e"):
    """A skip with sloping ends, full of what an office throws out at once. About its middle. 1,300 triangles, most of them rubbish."""
    def ring(inset, a, b):
        return [[(s * (w / 2 - .5 * (1 - v) - inset), t * (d / 2 - inset), .12 + (h - .12) * v) for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1))] for v in (a, b)]
    with m.at(x, y, z, turn):
        m.grid("gloss", ring(0, 0, 1), tint=tint)
        m.grid("rust", ring(.04, .2, 1)[::-1], tint="#8a6a4a")
        m.quads("rust", [[ring(0, 0, 1)[0][k] for k in (0, 1, 2, 3)][::-1], ring(.04, .2, 1)[0][:4]], tint="#6a5a48")
        for s in (-1, 1):
            beam(m, "gloss", (-w / 2, s * d / 2, h), (w / 2, s * d / 2, h), .07, .07, tint=tint)
            beam(m, "gloss", (s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), .07, .07, tint=tint)
            for k in (-.3, 0, .3):
                box(m, "gloss", (k * w - .04, s * d / 2 - .03, .14), (k * w + .04, s * d / 2 + .03, h), 0, 2., "tb", tint=tint)
            box(m, "gloss", (s * .9 - .09, -d / 2, 0), (s * .9 + .09, d / 2, .13), 0, 2., "t", tint="charcoal")
            rod(m, "gloss", (s * (w / 2 - .5), -d / 2 - .1, .75), (s * (w / 2 - .5), d / 2 + .1, .75), .05, 8, tint="charcoal")
        heap = [[(a, b, h * .78 + .2 * np.exp(-(a * a + 3 * b * b)) + m.rnd(-.05, .06)) for a in np.linspace(-w / 2 + .1, w / 2 - .1, 9)] for b in np.linspace(-d / 2 + .05, d / 2 - .05, 5)]
        m.grid("canvas", heap, tint="#d9d4c6", vary=.08)
        props.pile(m, ["carton", "chair_school", "binbag", "carton", "crate_plastic", "binbag", "carton"], 0, 0, h * .84, w - 1., d - .5)


def transformer(m, x, y, z=.05, turn=0., w=1.9, d=1.1, h=1.55, tint="#55665a"):
    """A green transformer cabinet on its plinth: ribbed sides, two doors with louvres, a hum you can nearly hear. 420 triangles."""
    with m.at(x, y, z, turn):
        box(m, "concrete", (-w / 2 - .12, -d / 2 - .12, -.3), (w / 2 + .12, d / 2 + .12, .14), .015, 1., "b", tint="stone")
        box(m, "steel", (-w / 2, -d / 2, .14), (w / 2, d / 2, h), .012, .8, "b", tint=tint)
        box(m, "steel", (-w / 2 - .05, -d / 2 - .05, h), (w / 2 + .05, d / 2 + .06, h + .06), .012, 2., tint=tint)
        with m.at(0, d / 2, 0, turn=180):
            bars(m, "steel", [(-w / 2 + .06, .22, -.02, h - .08), (.02, .22, w / 2 - .06, h - .08)], -.018, 0, "", tint=tint, vary=.05)
            slots = [(s * w / 4 - .26, b + k * .05, s * w / 4 + .26, b + k * .05 + .02) for s in (-1, 1) for b in (.34, h - .42) for k in range(4)]
            bars(m, "paint", slots, -.021, 0, "lrtb", tint="#20251f")
            signs_more.notice(m, "danger", -w / 4, .95, .24, "stuck", y=-.02)
            tube(m, "steel", [(.08, -.02, .85), (.08, -.07, .87), (.08, -.07, 1.03), (.08, -.02, 1.05)], .011, 5, tint="silver")
        for s in (-1, 1):
            for k in range(7):
                a = -d / 2 + .12 + k * (d - .24) / 6
                box(m, "steel", (s * w / 2 if s > 0 else -w / 2 - .07, a - .012, .3), (w / 2 + .07 if s > 0 else -w / 2, a + .012, h - .2), 0, 9., "b", tint=tint)


def generator(m, x, y, z=.05, turn=0., w=2.6, d=1.15, h=1.5, tint="#c9a13a", stack=3.2):
    """A standby generator in its steel hood, for a bank that must never go dark: louvred ends, doors, a fuel cap, and a flue as tall as stack. 520 triangles."""
    with m.at(x, y, z, turn):
        box(m, "concrete", (-w / 2 - .15, -d / 2 - .15, -.3), (w / 2 + .15, d / 2 + .15, .12), .015, 1., "b", tint="stone")
        box(m, "steel", (-w / 2, -d / 2, .16), (w / 2, d / 2, .34), .01, 1., tint="charcoal")
        box(m, "steel", (-w / 2 + .02, -d / 2 + .02, .34), (w / 2 - .02, d / 2 - .02, h), .03, .9, "b", tint=tint)
        with m.at(0, d / 2 - .02, 0, turn=180):
            bars(m, "steel", [(a, .44, a + w / 3 - .1, h - .12) for a in (-w / 2 + .1, -w / 6 + .05, w / 6)], -.014, 0, "", tint=tint, vary=.06)
            bars(m, "paint", [(-w / 2 + .18, .6 + k * .07, -w / 6 - .08, .64 + k * .07) for k in range(8)], -.018, 0, "lrtb", tint="black")
            bars(m, "steel", [(w / 6 + .1, .9, w / 6 + .16, 1.1), (.02, .9, .08, 1.1)], -.04, -.014, "", tint="charcoal")
            signs_more.notice(m, "warning", w / 3 + .04, 1.0, .2, "stuck", y=-.016)
        for s in (-1, 1):
            with m.at(s * (w / 2 - .02), 0, 0, turn=90 * s), m.at(turn=180):
                bars(m, "paint", [(-d / 2 + .12, .5 + k * .08, d / 2 - .12, .54 + k * .08) for k in range(10)], -.006, 0, "lrtb", tint="black")
        if stack:
            tube(m, "zinc", fittings.bend([(w / 2 - .5, 0, h), (w / 2 - .5, 0, h + .35), (w / 2 - .5, -d / 2 - .1, h + .5), (w / 2 - .5, -d / 2 - .1, h + stack)], .12, 3), .07, 9)
            lathe(m, "zinc", [(.14, 0), (.1, .07), (0, .1)], w / 2 - .5, -d / 2 - .1, h + stack + .05, seg=9)


def smokers(m, x, y, z=.05, turn=0., seat="slate"):
    """Where the staff go: a bench against the wall, a bin with a tray of sand, a mug, a chair somebody took from the meeting room."""
    from .banks_street import ashes
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            box(m, "concrete", (s * .55 - .07, -.2, 0), (s * .55 + .07, .2, .4), .01, 2., "b", tint="stone")
        for k in range(3):
            beam(m, "dock", (-.8, -.15 + k * .15, .42), (.8, -.15 + k * .15, .42), .13, .04, cut=2.)
        lathe(m, "coloured", [(.03, 0), (.038, .09)], .3, .02, .44, seg=8, tint="cream")
        props.prop(m, "chair_school", 1.45, .25, 0, 155 + m.rnd(-20, 20), light=True)
        ashes(m, -1.15, .1, 0)


def louvres(m, x0, z0, x1, z1, y=0., tint="charcoal", pitch=.11, blade=.09, stuff="steel", back=True):
    """A big ventilation grille in a wall: a frame and slanting blades before the dark. 6 triangles a blade."""
    if back:
        bars(m, "paint", [(x0, z0, x1, z1)], y + .1, y + .1, "lrtb", tint="#14130f")
    bars(m, stuff, [(x0 - .05, z0 - .05, x0, z1 + .05), (x1, z0 - .05, x1 + .05, z1 + .05), (x0, z1, x1, z1 + .05), (x0, z0 - .05, x1, z0)], y - .025, y + .1, "", tint=tint)
    zs = np.arange(z0 + .02, z1 - .03, pitch)
    q = [[(x0, y - .012, z), (x1, y - .012, z), (x1, y + .07, z + blade), (x0, y + .07, z + blade)] for z in zs]
    q += [[(x0, y - .012, z - .008), (x1, y - .012, z - .008), (x1, y - .012, z), (x0, y - .012, z)] for z in zs]
    q += [[(x0, y + .07, z + blade - .008), (x1, y + .07, z + blade - .008), (x1, y - .012, z - .008), (x0, y - .012, z - .008)] for z in zs]
    m.quads(stuff, q, tint=tint, vary=.02)


def barrier(m, x, y, z=.05, turn=0., long=3.4, up=0., tints=("red", "white")):
    """The pole across the way to the garage."""
    yard_more.boom(m, long, up, x, y, z, turn, tints, plain=True)


def coolers(m, spots, tint="white"):
    """Outdoor halves of split coolers on a wall, each with the box round its pipes: (x, z, how far that runs down)."""
    for x, z, drop in spots:
        rooftop.split(m, x, z, tint=tint, drop=drop)


def covered(m, x, y, z=.05, turn=0., tint="#b3b7ae"):
    """A saloon under a cloth that was tailored for it, its nose along +y: folds down its sides, straps, the feet of its tyres. 1,600 triangles."""
    knots = [-2.24, -2.2, -2.05, -1.7, -1.3, -1., -.72, -.3, .1, .4, .7, 1., 1.35, 1.8, 2.05, 2.2, 2.24]
    s = np.unique(np.round(np.concatenate([knots, np.linspace(-2.1, 2.1, 43)]), 3))
    top = np.interp(s, knots, [.14, .7, .89, .95, 1.0, 1.21, 1.38, 1.43, 1.43, 1.39, 1.24, 1.04, .95, .88, .8, .62, .14])
    wide = np.interp(s, knots, [.8, .84, .9, .93, .94, .94, .94, .94, .94, .94, .94, .94, .93, .91, .87, .8, .76])
    net = np.array([_hoop(along, high, w) for along, high, w in zip(s, top, wide)])
    hang = np.clip(1 - (net[:, :, 2] - .14) / .75, 0, 1)
    wave = np.sin(s * 11.5) + .7 * np.sin(s * 25. + 1.3) + m.dice.normal(0, .25, len(s))
    net[:, :, 0] += np.sign(net[:, :, 0]) * hang * .024 * wave[:, None]
    net[:, :, 2] += np.where(hang >= 1, .03 * wave[:, None] - .03, m.dice.uniform(-.009, .009, net.shape[:2]))
    flat = np.clip(1.6 * (net[:, :, 2] / np.maximum(top, .3)[:, None]) ** 6 - .5, 0, 1) * m.dice.uniform(.35, .75, net.shape[:2])
    low = hang[..., None] * .35                                            # what the rain splashes up
    dusty = light(tint) * (1 - flat[..., None]) + light("#8d7c5e") * flat[..., None]           # two dry seasons lie on top of it
    with m.at(x, y, z, turn=turn):
        m.grid("canvas", net, tint=(dusty * (1 - low) + light("#6d5f4a") * low).reshape(-1, 3))
        for k in np.searchsorted(s, (-1.3, 1.)):                           # a strap over each end keeps it from flying off in a storm
            tube(m, "rope", net[k] * (1.01, 1, 1.004), .008, 5, tint="#4b5560")
        for a in (-1, 1):
            for b in (-1.38, 1.36):
                rod(m, "rubber", (a * .68, b, .31), (a * .86, b, .31), .31, 14, tint="charcoal")


def _hoop(along, high, w):
    """The cloth across the car at one place: doors stand upright as far as the windows, and lean in from there."""
    across, up, belt_ = (1., 1.03, 1., .93, .7, .36, 0.), (0., .4, .8, .93, 1., 1.015, 1.02), min(high, .86)
    zs = [.14 + (belt_ - .14) * u / .8 if u <= .8 else belt_ + (high - belt_) * (u - .8) / .2 for u in up]
    lean = [a - .2 * (high - belt_) / .57 * (u > .8) * (a > 0) for a, u in zip(across, up)]
    half = [(w * a, along, h) for a, h in zip(lean, zs)]
    return [(-a, b, c) for a, b, c in half] + half[-2::-1]
