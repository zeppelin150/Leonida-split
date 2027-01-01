"""The Southernmost-ish Point: a concrete buoy that never floated, painted so many times that the letters have grown fat. Everybody has to hug it for the picture, so the paint is
gone where arms go round it and old coats look out from underneath. The back, which nobody photographs, is where the painter keeps his accounts."""
import math

import numpy as np

from parts import birds, shells
from parts.wear import patches, stain
from shop.letters import flat, lay, moved, shapes, spin
from shop.solids import box, rod, tube

TOP, SEG = .3, 32                                                       # the pad it stands on, and into how many faces its skin is cut
BLACK, RED, YELLOW, WHITE, GOLD = "#23262b", "#b3282d", "#e6b32a", "#e9e5d8", "#d6a553"
LINE = [(0, 1.15), (.06, 1.17), (.44, 1.2), (.98, 1.2), (1.46, 1.17), (1.9, 1.1), (2.55, .955), (3., .84), (3.3, .755), (3.4, .7), (3.47, .6), (3.52, .44), (3.55, .24), (3.56, 0)]
BANDS = [(0., .44, BLACK), (.44, .485, WHITE), (.485, .99, RED), (.99, 1.035, WHITE), (1.035, 1.475, YELLOW), (1.475, 1.52, WHITE), (1.52, 2.55, BLACK), (2.55, 2.6, WHITE), (2.6, 3.56, RED)]
OLD = {BLACK: ("#5f2322", "#3b5668", "#8e8a80"), RED: ("#d8b06a", "#e2ddd0", "#7c1f22"), YELLOW: ("#efe6cd", "#c77b2c", "#2c2f33"), WHITE: ("#b9b2a2",)}
BARE = "#a29c90"


def radius(z):
    return np.interp(z, *np.transpose(LINE))


def wrapped(r, lift):
    """Flat shapes laid round the buoy: across is measured along a circle of radius r, 0 is the front, where the photographer stands."""
    def over(q):
        a, z = q[:, 0] / r, q[:, 1]
        k, e = radius(z), .01
        slope = (radius(z + e) - radius(z - e)) / (2 * e)
        n = np.stack([-np.sin(a), np.cos(a), -slope], -1)
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        return np.stack([-np.sin(a) * k, np.cos(a) * k, z + TOP], -1) + n * lift, n
    return over


def around(m, layers, z0, z1, lift=.003):
    """Paint laid round the buoy between two heights, cut along the faces of its skin."""
    r = float(radius((z0 + z1) / 2))
    nets = [[(r * a, z0 - .1), (r * a, z1 + .1)] for a in np.linspace(-math.pi, math.pi, SEG + 1)] + [[(-9, z), (9, z)] for z, _ in LINE if z0 < z < z1]
    flat(m, "steel", layers, over=wrapped(r, lift), cuts=nets)


def skin(m):
    """The concrete itself in its bands. The white lines stand a little proud: everybody who has tried to paint a straight one here has made it thicker."""
    a = np.linspace(-math.pi, math.pi, SEG + 1)
    for z0, z1, paint in BANDS:
        zs, out = np.array([z0, *[z for z, _ in LINE if z0 < z < z1], z1]), None
        if paint == WHITE:
            zs, out = np.array([z0 - .008, (z0 + z1) / 2, z1 + .008]), (0, .009, 0)
        z, way = np.meshgrid(zs, a, indexing="ij")
        p, n = wrapped(1., 0. if out is None else np.repeat(out, SEG + 1)[:, None])(np.stack([way.ravel(), z.ravel()], -1))
        m.grid("steel", p.reshape(*z.shape, 3), n.reshape(*z.shape, 3), np.stack([way * 1.1, z], -1), tint=paint)


def flaked(m, z0, z1, paint):
    """What has come off a band: an older coat, and in the worst of it the bare concrete. Most where arms go round it, along its edges and at the foot."""
    a, zs = np.linspace(-math.pi, math.pi, SEG + 1), np.linspace(z0 + .012, z1 - .012, max(3, round((z1 - z0) / .2) + 1))
    zs = np.unique(np.concatenate([zs, [z for z, _ in LINE if z0 + .05 < z < z1 - .05]]))
    z, way = np.meshgrid(zs, a, indexing="ij")
    arms = np.exp(-((np.abs(way) - .95) / .3) ** 2) * np.exp(-((z - 1.25) / .7) ** 2)
    foot, edge = np.exp(-z / .16), np.minimum(z - z0, z1 - z) < .03
    for k, old in enumerate(OLD[paint][:2] + (BARE,)):
        lumps = m.dice.random(z.shape)
        lumps[:, -1] = lumps[:, 0]
        much = .13 + .24 * lumps ** 2 + .34 * arms + .3 * foot + .1 * edge + .2 * (lumps > .93) - (0, .06, .1)[k]
        p, n = wrapped(1., .002 + .0012 * k)(np.stack([way.ravel(), z.ravel()], -1))
        uv = np.stack([way * 1.1, z], -1) * 1.7 + m.dice.uniform(0, 5, 2)
        peeled(m, p.reshape(*z.shape, 3), n, uv, old, much)


def peeled(m, p, n, uv, tint, much):
    """A net of old paint, without the cells in which nothing of it would show."""
    i, j = np.nonzero(np.max([much[:-1, :-1], much[1:, :-1], much[:-1, 1:], much[1:, 1:]], 0) > .38)
    wide = p.shape[1]
    a = i * wide + j
    t = np.concatenate([np.stack([a, a + 1, a + wide + 1], -1), np.stack([a, a + wide + 1, a + wide], -1)])
    used, back = np.unique(t, return_inverse=True)
    if len(used):
        m.put("wallpaint", p.reshape(-1, 3)[used], back.reshape(-1, 3), np.reshape(n, (-1, 3))[used], np.reshape(uv, (-1, 2))[used], tint=tint, fade=np.clip(much, 0, .75).ravel()[used])


def words(m, z0, z1, layers):
    around(m, layers, z0, z1, .0058)


def line(text, font, wide, high, z, x=0., fine=.15):
    return moved(lay(text, font, fit=(wide, high), fine=fine), x, z)


def buoy(m):
    skin(m)
    for z0, z1, paint in BANDS:
        if paint != WHITE:
            flaked(m, z0, min(z1, 3.4), paint)
    words(m, 0., .44, [(GOLD, line("CAYO HUESO", "roman", 1.2, .13, .3)), (GOLD, line("Home of the Second Sunset", "script", 1.5, .12, .13, fine=.04))])
    words(m, .485, .99, [(WHITE, line("CONTINENTALLY", "carved", 1.6, .19, .86)), (WHITE, line("SPEAKING", "carved", 1.1, .19, .615))])
    words(m, 1.035, 1.475, [(BLACK, line("POINT", "block", 1.3, .31, 1.255))])
    words(m, 1.52, 2.55, [(WHITE, line("SOUTHERNMOST", "block", 1.5, .3, 1.715, -.2)), (YELLOW, moved(lay("-ISH", "marker", fit=(.48, .3), fine=.15), .82, 1.74, 8)),
                          (GOLD, line("90 Miles to", "script", .9, .2, 2.34)), (GOLD, line("SOMEWHERE ELSE", "roman", 1.15, .125, 2.08))])
    words(m, 2.6, 3.28, emblem())
    accounts(m)
    drips(m)


def emblem():
    """The yellow triangle of a republic that will get round to it: its name along three sides and a sea snail in the middle."""
    edge = np.array([(-.37, 2.64), (.37, 2.64), (0., 3.27)])
    mid = edge.mean(0) - (0, .0)
    grow = lambda k: mid + (edge - mid) * k
    snail = shapes("#f3e6cf 50 6 30 10 14 26 10 46 20 64 38 74 50 96 60 76 76 66 88 48 84 26 70 12; #e39a86/! 52 12 70 20 78 36 66 52 54 40 48 24; #c8705f 56 18 66 24 70 34 63 42 56 32;"
                   "#b98d5e/! 22 62 50 54 80 64 78 67 50 58 24 65; #b98d5e/! 32 74 50 69 68 76 66 79 50 73 34 77; #b98d5e/! 41 84 50 81 59 86 58 88 50 84 42 86; #b98d5e 18 30 14 44 20 56 17 44 22 32")
    drawn = [(paint, [[q * (.24, .27) + (0, 2.785) for q in letter] for letter in some]) for paint, some in snail]
    side = lambda text, wide, turn, at: moved(lay(text, "plain", fit=(wide, .066), fine=.17), *at, turn=turn)
    return [(BLACK, [[grow(1.07)]]), (YELLOW, [[edge]]), ("#3f97a8", [[grow(.56)]]), (BLACK, side("REPUBLIC", .42, 0, (0, 2.697))), (BLACK, side("MORE", .24, 59.6, (-.195, 2.895))),
            (BLACK, side("OR LESS", .27, -59.6, (.198, 2.89))), *drawn]


def drips(m):
    """Runs of white and red that nobody wiped off, on the side away from the street."""
    for a, z, long, tint in ((2.45, 2.555, .3, WHITE), (2.57, 2.555, .13, WHITE), (-2.2, 1.48, .2, WHITE), (-2.9, .99, .15, WHITE), (1.75, 1.48, .12, WHITE), (-2.35, 2.555, .22, WHITE)):
        r = float(radius(z))
        run = np.array([(-.03, z), (-.012, z - .03), (-.006, z - long * .7), (-.01, z - long + .012), (0, z - long), (.01, z - long + .012), (.007, z - long * .7), (.013, z - .035), (.034, z)]) + (a * r, 0)
        flat(m, "steel", [(tint, [[run]])], over=wrapped(r, .0066))


def accounts(m):
    """The years it has been painted, kept by the painter on the back in whatever was left in the tin; and an iron eye from the crane that set it down."""
    r, turn = float(radius(2.)), math.pi
    rows = [("PAINTED", "stencil", .5, .1), ("'83 '91 '98", "marker", .62, .1), ("'05 '05 again", "marker", .7, .1), ("'13 '17 (wind)", "marker", .74, .1), ("'22 (somebody's fire)", "marker", .84, .1)]
    at = lambda q: np.where(q[:, :1] * 0 == 0, q, q)
    words = [(WHITE, moved(lay(text, font, fit=(wide, high), fine=.17), .04 * (k % 2), 2.4 - .15 * k)) for k, (text, font, wide, high) in enumerate(rows)]
    back = wrapped(r, .0045)
    nets = [[(r * a, 1.4), (r * a, 2.6)] for a in np.linspace(-math.pi, math.pi, SEG + 1)[10:23]] + [[(-9, 1.9), (9, 1.9)]]
    flat(m, "steel", words, over=lambda q: back(at(q) + (turn * r, 0)), cuts=nets)
    flat(m, "steel", [(BLACK, moved(lay("BACK OF", "block", fit=(.8, .12), fine=.15), 0, 1.385)), (BLACK, moved(lay("POINT", "block", fit=(.8, .17), fine=.15), 0, 1.19)), (WHITE, moved(lay("who keeps doing this", "hand", fit=(.72, .08), fine=.17), .3, .8, 4))], over=lambda q: wrapped(1.19, .0045)(q + (turn * 1.19, 0)), cuts=[[(x, .6), (x, 1.5)] for x in np.arange(-.6, .7, .1)])
    a = np.linspace(-90, 90, 9)
    tube(m, "rust", [(.42, -1.085 - .075 * math.cos(math.radians(k)), TOP + .2 + .06 * math.sin(math.radians(k))) for k in a], .014, 6)


# the pad ----------------------------------------------------------------------------------------------------------------------

def pad(m):
    """A square of concrete under black paint, trodden through on the side where the queue steps up, with a bronze plate in front for those who read."""
    w = 1.47
    box(m, "concrete", (-w, -w, -.6), (w, w, TOP), bevel=.035, cut=.5, hide="b", tint="#45474a")
    foot = np.array([(-w - .02, -w - .02, -.6), (w + .02, w + .02, .035)])
    box(m, "concrete", *foot, bevel=.02, cut=.8, hide="b", tint="#8f8b82")
    for a, b in (((w, w), (-w, w)), ((-w, w), (-w, -w)), ((-w, -w), (w, -w)), ((w, -w), (w, w))):
        with m.along(a, b):
            patches(m, "chips", .03, 2 * w - .03, .06, TOP - .02, .5, tint="#a8a296", cut=.28, big=.5)
    worn(m, w)
    feet(m)
    plate(m, w)


def worn(m, w):
    """Where the black has been walked off the top: most in front, where people stand to be photographed, and along the edges, where they step up."""
    s = np.linspace(.035 - w, w - .035, 15)
    x, y = np.meshgrid(s, s)
    lumps, rim = m.dice.random(x.shape), np.maximum(np.abs(x), np.abs(y)) > w - .1
    for k, (tint, less) in enumerate((("#77756f", 0), ("#a8a195", .08))):
        much = .12 + .25 * lumps ** 2 + .22 * (y > .95) * (np.abs(x) < 1.1) + .2 * rim - less
        peeled(m, np.stack([x, y, 0 * x + TOP + .002 + .001 * k], -1), np.broadcast_to([0, 0, 1.], (*x.shape, 3)), np.stack([x, y], -1) * 1.3 + 2 * k, tint, much)
    for _ in range(7):
        stain(m, m.pick(("blot", "oil", "mud")), m.pick((-1, 1)) * m.rnd(.9, 1.2), m.pick((-1, 1)) * m.rnd(.95, 1.25), m.rnd(.25, .5), m.rnd(.2, .4), m.rnd(.3, .6), TOP + .002, flat=True)


def feet(m):
    """Two yellow footprints on the pad and a word for those who still don't know where to stand."""
    sole = np.array([(-.035, 0), (.03, 0), (.045, .09), (.05, .17), (.03, .235), (-.02, .25), (-.05, .2), (-.045, .1)])
    up = lambda q: (np.insert(q, 2, TOP + .0045, 1), np.repeat([[0, 0, 1.]], len(q), 0))
    flat(m, "paint", [(YELLOW, [[((sole * (s, 1)) @ spin(math.radians(-s * 9)) + (-.98 + s * .075, 1.05))[::s]] for s in (-1, 1)])], over=up)
    flat(m, "paint", [(YELLOW, moved(lay("HUG HERE", "stencil", fit=(.42, .07), fine=.17), .98, -1.4))], over=lambda q: (np.stack([-q[:, 0] - 0., -q[:, 1], np.full(len(q), TOP + .0045)], -1), np.repeat([[0, 0, 1.]], len(q), 0)))


def plate(m, w):
    """Bronze, set in the front of the pad by the harbour board, who wanted it said."""
    with m.along((w, w), (-w, w)):
        box(m, "brass", (w - .56, -.016, .05), (w + .56, 0, .268), bevel=.005, hide="f", tint="#6f5631")
        rows = [("THE REAL SOUTHERNMOST POINT IS BEHIND THE NAVY'S FENCE.", .96, .026), ("THE ONE BEHIND THAT IS UNDER WATER. THIS ONE HAS PARKING.", .96, .026), ("CAYO HUESO HARBOUR BOARD, 1983", .5, .022)]
        flat(m, "brass", [("#d9b878", moved(lay(text, "plain", fit=(wide, high), fine=.3), w, .222 - .056 * k)) for k, (text, wide, high) in enumerate(rows)], -.0175)
        for x in (w - .53, w + .53):
            for z in (.078, .24):
                rod(m, "brass", (x, -.014, z), (x, -.022, z), .008, 6, tint="#c9a05a")
        stain(m, "rustrun", w - .2, .05, .3, .22, .35)


# what people leave ----------------------------------------------------------------------------------------------------------------

def tourists(m):
    """A gull who is paid in chips, a conch somebody meant to take home, a cup, sunglasses, a sandal without its brother, coins, and the lamp that lets them come at night."""
    birds.gull(m, .1, -.06, TOP + 3.55, turn=200)
    shells.conch(m, -1.24, .62, TOP, turn=-30, size=.25)
    spot(m, 1.24, 1.26)
    sandal(m, -1.28, -.95)
    cup(m, 1.3, -1.2)
    for _ in range(8):
        x, y = m.rnd(-.5, .7), m.rnd(1.24, 1.4)
        rod(m, "brass", (x, y, TOP + .001), (x, y, TOP + .005), .012, 8, tint=m.pick(("gold", "silver", "#8a5a34")))
    beads(m)


def spot(m, x, y):
    """The lamp on the pad that lets them come at night, its glass turned up at the words."""
    with m.at(x, y, TOP, turn=-44):
        box(m, "iron", (-.1, -.05, 0), (.1, .05, .03), bevel=.004, hide="b", tint="charcoal")
        for s in (-1, 1):
            box(m, "iron", (s * .105 - .008, -.02, 0), (s * .105 + .008, .02, .13), bevel=0, hide="b", tint="charcoal")
        with m.at(0, 0, .12, tip=-38):
            box(m, "iron", (-.095, -.05, -.07), (.095, .05, .07), bevel=.008, tint="charcoal")
            m.quads("lamp", [[(-.08, -.0515, -.055), (.08, -.0515, -.055), (.08, -.0515, .055), (-.08, -.0515, .055)]], tint="#fff2d8")
    tube(m, "rubber", [(x + .05, y + .05, TOP + .01), (1.4, 1.42, TOP + .012), (1.49, 1.44, TOP - .03), (1.495, 1.44, .02)], .008, 5, tint="black")


def sandal(m, x, y):
    with m.at(x, y, TOP, turn=34):
        out = np.array([(-.04, -.12), (.035, -.12), (.045, 0), (.05, .09), (.02, .14), (-.03, .135), (-.05, .07), (-.045, -.02)])
        p = np.array([[(*q, z) for q in np.vstack([out, out[:1]])] for z in (0., .022)])
        m.grid("rubber", p, tint="#2f8f96")
        m.put("rubber", np.insert(out, 2, .022, 1), [(0, k, k + 1) for k in range(1, 7)], np.repeat([[0, 0, 1.]], 8, 0), out * 3, tint="#56b7b6")
        tube(m, "rubber", [(-.045, -.01, .02), (-.04, .03, .055), (0, .08, .05), (.003, .1, .02)], .006, 5, tint="coral"), tube(m, "rubber", [(.046, -.01, .02), (.04, .03, .055), (0, .08, .05)], .006, 5, tint="coral")


def cup(m, x, y):
    """A paper cup on its side with its straw."""
    from shop.solids import lathe
    with m.at(x, y, TOP + .036, turn=-50, tip=90):
        lathe(m, "smooth", [(0, .004), (.026, 0), (.037, .12), (.039, .122), (.034, .118), (.024, .012), (0, .012)], seg=10, tint="#e8e2d2")
        rod(m, "plastic", (.01, 0, .02), (.028, .004, .19), .004, 5, tint="red")


def beads(m):
    """Two strings of carnival beads thrown over the shoulder of it, one still going round."""
    for tint, tip, z in (("#7d3fa0", .035, 3.39), ("gold", .1, 3.3)):
        a = np.linspace(0, 2 * math.pi, SEG + 1)
        zs = z + tip * np.sin(a + tip * 4)
        r = radius(zs) + .011
        tube(m, "plastic", np.stack([np.cos(a) * r, np.sin(a) * r, zs + TOP], -1), .011, 3, end="none", tint=tint)
