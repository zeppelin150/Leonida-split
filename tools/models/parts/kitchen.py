"""What is cooked, hung up and washed up: pots, bowls, a tub and a can, a board and knives; fish, a chicken for the grill, bananas; herbs, garlic and chillies on strings; a scale and
candles. For kitchens one sees into, market stalls, smoke houses, camps and yards.

Each stands on z with its middle at x, y, or hangs from the point it is given. Pots have sixteen sides, because they stand on stoves at eye height. Mangoes,
plantains and other fruit are in market, bottles in household and rooms, a barbecue in furniture, a range with its pans in hatches.
"""
import math

import numpy as np

from shop.colour import shade
from shop.colour import tint as light
from shop.mesh import Model, net_normals
from shop.solids import box, lathe, rod, tube

from . import household, market  # noqa: F401 (household brings the stuff foam)
from .fittings import hoop, lifted
from .leaves import cards

TIN, SOOT = "#c9cbc8", "#2a2724"

# long, how high and how thick as parts of that, then the paints of back, flank, belly and fins
FISH = {
    "snapper": (.42, .33, .15, "#a8382c", "#d9685a", "#eab9ac", "#b8483a"), "grunt": (.27, .34, .15, "#a68a3c", "#d8bd62", "#ece0b8", "#c9a13a"),
    "jack": (.5, .28, .13, "#3f5a66", "#9fb0b0", "#dfe3dc", "#c8a83c"), "parrot": (.38, .36, .16, "#2f7f8a", "#58aea4", "#c98a8a", "#d9708a"),
    "sardine": (.19, .2, .11, "#3d5566", "#aebcc0", "#dfe4e2", "#8a9698"), "barracuda": (.85, .13, .1, "#5a6a66", "#a9b5ae", "#dfe2d8", "#55625f"),
    "smoked": (.34, .3, .1, "#5a3418", "#8f5a26", "#a8742f", "#4a2a14"),
}


# vessels --------------------------------------------------------------------------------------------------------

def pot(m, x=0., y=0., z=0., turn=0., r=.2, h=.2, tint=TIN, soot=.5, lid=False, full=None, ears=True, seg=16):
    """A cooking pot with two ears, black from below by as much as soot says. 220 triangles, with its lid on 290. full: the paint of what is in it."""
    with m.at(x, y, z, turn):
        lathe(m, "steel", [(r * .86, 0), (r * .97, h * .14), (r, h * .3)], seg=seg, limit=60, tint=shade(tint, 1 - .85 * soot))
        lathe(m, "steel", [(r, h * .3), (r, h), (r * .955, h + .005)], seg=seg, limit=50, tint=shade(tint, 1 - .4 * soot))
        if lid:
            lathe(m, "steel", [(r * 1.03, h + .005), (r * .85, h + .03), (.02, h + .05), (.026, h + .075), (0, h + .08)], seg=seg, limit=50, tint=shade(tint, 1.04))
        else:
            lathe(m, "steel", [(r * .955, h + .005), (r * .95, h * .7)], seg=seg, tint=shade(tint, .6))
            lathe(m, "smooth" if full else "steel", [(r * .955, h * .74), (0, h * .76)], seg=seg, limit=70, tint=full or SOOT)
        for s in (-1, 1) if ears else ():
            tube(m, "steel", [(s * r * .98, -.05, h * .8), (s * (r + .045), -.035, h * .84), (s * (r + .045), .035, h * .84), (s * r * .98, .05, h * .8)], .007, 4, end="none", tint=shade(tint, .7))


def ladle(m, x=0., y=0., z=0., turn=0., long=.42, lean=35., tint="silver"):
    """A ladle that leans in a pot, its bowl at x, y, z. 33 triangles."""
    with m.at(x, y, z, turn=turn, lean=lean):
        rod(m, "steel", (0, 0, 0), (0, 0, long), .007, 4, tint=tint)
        lathe(m, "tin", [(0, -.04), (.035, -.02), (.045, .01)], seg=7, limit=70, tint=tint)


def basin(m, x=0., y=0., z=0., turn=0., r=.2, h=.09, tint="red", full=None, tip=0., stuff="plastic"):
    """A washing-up bowl, a dish, an enamel basin (stuff="gloss"). 140 triangles. full: the paint of what is in it; tip=75 leans it on a wall:
    its rim stays on z, its foot looks to +y."""
    with m.at(x, y, z + lifted(tip, (r * .64, 0), (r * 1.04, h)), turn=turn, tip=tip):
        lathe(m, stuff, [(0, .004), (r * .64, 0), (r * .96, h * .94), (r * 1.04, h), (r * .95, h), (r * .6, .012), (0, .012)], seg=14, limit=50, tint=tint)
        if full:
            lathe(m, "smooth", [(r * .88, h * .8), (0, h * .86)], seg=14, limit=70, tint=full)


def wash_tub(m, x=0., y=0., z=0., turn=0., r=.34, h=.26, tint=None, suds=True):
    """A zinc tub with a rolled rim and two handles, suds on its grey water or none. 300 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "zinc", [(r * .8, 0), (r * .98, h - .01), (r * 1.04, h + .004), (r * .97, h + .014), (r * .9, h * .6)], seg=14, limit=40, tint=tint)
        lathe(m, "smooth", [(r * .96, h * .74), (0, h * .74)], seg=14, limit=70, tint="#a9b7ba")
        for k in range(7 if suds else 0):
            a, far, size = k * 2.4, r * .27 * math.sqrt(k), m.rnd(.06, .11)
            lathe(m, "foam", [(size, 0), (size * .75, size * .45), (0, size * .6)], far * math.cos(a), far * math.sin(a), h * .73, 6, limit=80, tint="clean")
        for s in (-1, 1):
            tube(m, "iron", [(s * r * .96, -.07, h * .78), (s * (r * .98 + .05), -.05, h * .86), (s * (r * .98 + .05), .05, h * .86), (s * r * .96, .07, h * .78)], .007, 4, end="none", tint="grey")


def jerrycan(m, x=0., y=0., z=0., turn=0., tint="yellow", cap="black", size=1., tip=0.):
    """A plastic can for water or fuel in any paint, its handle and its cap on top, .35 x .17 x .47. 160 triangles. tip=90 lays it down."""
    with m.at(x, y, z + size * lifted(tip, (.082, 0), (.082, .36), (.037, .455)), turn, tip, size=size):
        box(m, "plastic", (-.17, -.082, 0), (.17, .082, .36), bevel=.022, cut=9, hide="t", tint=tint)
        ring = lambda u0, u1, v, z: [(u0, -v, z), (u1, -v, z), (u1, v, z), (u0, v, z), (u0, -v, z)]          # its shoulders, higher under the cap
        net = np.array([ring(-.148, .148, .06, .36), ring(-.13, .135, .045, .4)])
        net[1][[0, 3, 4], 2] = .385
        m.grid("plastic", net, tint=tint), m.quads("plastic", [net[1][:4]], tint=tint)
        tube(m, "plastic", [(-.115, 0, .37), (-.1, 0, .445), (-.03, 0, .462), (.035, 0, .44), (.045, 0, .385)], .017, 6, end="none", tint=tint)
        lathe(m, "plastic", [(.03, 0), (.03, .03)], .095, 0, .395, 8, tint=tint), lathe(m, "plastic", [(.037, .024), (.037, .052), (.03, .058), (0, .058)], .095, 0, .395, 8, limit=50, tint=cap)
        for s in (-1, 1):                                          # the panels pressed into its sides
            for a, b in ((-.11, .11), (.11, -.11)):
                line, lift = np.array([(a, .07), (b, .29)]), np.array([0, .083 * s, 0])
                side = np.array([.0085, .0085 * np.sign(a)])
                q = [(*(line[0] - side), 0), (*(line[0] + side), 0), (*(line[1] + side), 0), (*(line[1] - side), 0)]
                q = np.array([(u, 0, v) for u, v, _ in q]) + lift
                flat = np.cross(q[1] - q[0], q[2] - q[0])[1] * s > 0
                m.quads("plastic", [q if flat else q[::-1]], tint=shade(tint, .8))


# from the net ---------------------------------------------------------------------------------------------------

def _fish(m, kind, both=False):
    """A fish lying on its side along x, its head at -x; both=True has its other side too, for one that hangs."""
    long, high, thick, back, flank, belly, fin = FISH[kind]
    kit = Model("fish", int(m.dice.integers(1 << 30)))
    s = np.array([0, .07, .2, .38, .6, .8, .9])
    deep, fat = np.array([.12, .55, .9, 1., .72, .3, .2]) * high * long / 2, np.array([.1, .6, 1., .95, .6, .22, .1]) * thick * long / 2
    around, rest, sides = np.linspace(0, math.pi, 5), thick * long * .4, (1, -1) if both else (1,)
    for side in sides:
        p = np.stack([np.stack([(s - .5) * long, -np.cos(a) * deep, side * np.sin(a) * fat + rest], -1) for a in around])
        tones = np.stack([light(c) for c in (belly, belly, flank, back, back)])[:, None] * (1 - .25 * (s < .08))[None, :, None]
        kit.grid("gloss", p[:, ::side], net_normals(p[:, ::side]), None, tint=tones[:, ::side].reshape(-1, 3))
        u, v, w = -.385 * long, .07 * high * long, rest + side * fat[1] * 1.1
        eye = [(-.012, -.016), (.016, -.016), (.016, .016), (-.012, .016)][::side]
        kit.quads("gloss", [[(u + a * long, v + b * long, w) for a, b in eye]], tint="black")
    _fins(kit, long, high, rest, fin, sides)
    return kit


def _fins(kit, long, high, rest, tint, sides):
    """Tail and back fin, flat as paper."""
    tail = [(.38, -.02), (.56, -.17), (.5, 0), (.56, .17), (.38, .02)]
    top = [(-.15, high * .44), (.2, high * .32), (.08, high * .68), (-.1, high * .64)]
    for flat in (tail, top):
        q = np.array([(a * long, b * long, rest) for a, b in flat])
        t = np.array([(0, k, k + 1) for k in range(1, len(q) - 1)])
        for way in sides:
            kit.put("gloss", q + (0, 0, .002 * (len(sides) < 2)), t[:, ::way], np.repeat([[0., 0, way]], len(q), 0), tint=tint)


def fish(m, spots=((0, 0, 0, 0),), kind="snapper"):
    """Fish lying on their sides at spots (x, y, z, turn), heads to -x before they are turned. kind: snapper, grunt, jack, parrot, sardine, barracuda, smoked.
    55 triangles each."""
    m.place(_fish(m, kind), spots, vary=.06)


def fish_tray(m, x=0., y=0., z=0., turn=0., w=.8, d=.55, kinds=("snapper", "grunt", "jack"), ice=True, tint="white", slope=8.):
    """A tray of ice with a row of each kind of fish on it, heads to one side; its front, the lower edge, to +y. 60 triangles and 55 a fish."""
    with m.at(x, y, z, turn, tip=-slope):
        box(m, "plastic", (-w / 2, -d / 2, 0), (w / 2, d / 2, .07), bevel=0, hide="t", tint=tint)
        u, v = np.meshgrid(np.linspace(-.5, .5, 7), np.linspace(-.5, .5, 5))
        inside = (np.abs(u) < .5) & (np.abs(v) < .5)                # its edge is the rim of the tray
        m.grid("foam" if ice else "gloss", np.stack([u * w, v * d, .07 + inside * (.018 * m.dice.random(u.shape) - .008 if ice else -.03)], -1), tint="#eef4f4" if ice else tint)
        for k, kind in enumerate(kinds):
            long, high, lane = FISH[kind][0], FISH[kind][1] * FISH[kind][0], w / len(kinds)
            n = max(1, int((d - .06) / (high * .62)))
            size = min(1., lane / long / 1.02)
            fish(m, [((k + .5) * lane - w / 2, (j - (n - 1) / 2) * high * .62, .07 + .012 * (j % 2), 180 + m.rnd(-7, 7), size * m.rnd(.92, 1.)) for j in range(n)], kind)


def hung_fish(m, a=(-1., 0, 1.9), b=(1., 0, 1.9), n=7, kind="smoked"):
    """Fish hung by their tails along a wire from a to b, as in a smoke house. 110 triangles each."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "iron", a, b, .004, 4, end="none", tint="black")
    kit, (long, _, thick) = _fish(m, kind, True), FISH[kind][:3]
    for k in range(n):
        x, y, z = a + (b - a) * (k + .5 + m.rnd(-.15, .15)) / n
        with m.at(x, y, z - .5 * long, turn=m.rnd(50, 130), lean=-90 + m.rnd(-6, 6)), m.at(0, 0, -thick * long * .4):
            m.place(kit, [(0, 0, 0)], vary=.1)


def chicken(m, x=0., y=0., z=0., turn=0., tint="#a8652a"):
    """Half a chicken opened flat for the grill, dark where the bars have been: breast, leg and wing. 240 triangles."""
    with m.at(x, y, z, turn=turn, size=m.rnd(.95, 1.12)):
        _meat(m, (-.01, 0, 0), .1, .066, .05, 0., tint, 13, 6), _meat(m, (.085, .045, 0), .058, .04, .042, 35., tint, 9, 4), _meat(m, (-.05, .068, 0), .045, .02, .026, -28., shade(tint, .8), 7, 3)
        rod(m, "smooth", (.115, .068, .017), (.155, .098, .014), .0065, 5, tint="#e9dcc0"), lathe(m, "smooth", [(.0095, -.004), (.011, .004), (0, .009)], .155, .098, .012, 5, limit=80, tint="#e9dcc0")


def _meat(m, at, long, wide, high, turn, tint, n, rows):
    """A round piece of roast, its skin darker at the foot and in stripes."""
    a, t = np.meshgrid(np.linspace(0, 2 * math.pi, n), np.linspace(0, 1, rows))
    far = (1 + .1 * np.cos(2 * a + m.rnd(0, 6)) + .05 * np.sin(3 * a)) * np.sqrt(np.clip(1 - (t * 1.02 - .02) ** 2, 0, 1)) * (.9 + .1 * np.minimum(1, t * 4))
    net = np.stack([long * far * np.cos(a), wide * far * np.sin(a), high * np.sin(t * math.pi / 2)], -1)
    burnt = np.clip(.5 + .62 * t + .2 * np.sin(net[..., 0] * 190) + m.dice.normal(0, .05, t.shape), .25, 1.1)
    net[:, -1], burnt[:, -1], net[-1] = net[:, 0], burnt[:, 0], net[-1, 0] * (0, 0, 1)
    with m.at(*at, turn=turn):
        m.grid("smooth", net, None, None, tint=(light(tint) * burnt[..., None]).reshape(-1, 3))


# what hangs -----------------------------------------------------------------------------------------------------

def bananas(m, x=0., y=0., z=0., hands=6, size=1., tint="#9db544", gone=.04, turn=None, plain=False):
    """A whole stem of bananas hung by its foot from x, y, z: round fingers in hands that wind down the stem, the purple flower at its tip, 1 m in all; tint
    "#e3bd3a" for ripe ones. 380 triangles a hand, plain 190. gone is the share that has been sold."""
    seg, n = (4, 4) if plain else (6, 5)
    t = np.linspace(0, 1, n)
    tips = ((0, .2, .5, .7, 1), (.5, .95, 1.05, 1.05, .12)) if plain else ((0, .2, .5, .8, 1), (.5, .88, 1, .84, .1))
    bow, thick = np.radians(-38 + 118 * t), .024 * np.interp(t, *tips)          # a finger leaves the stem outwards and curls up
    way = np.cumsum(np.stack([np.cos(bow), np.sin(bow)], -1) * .062 * 3 / (n - 1), 0)
    way -= way[0]
    with m.at(x, y, z, turn=m.rnd(0, 360) if turn is None else turn, size=size):
        end = -.22 - .082 * hands
        rod(m, "rope", (0, 0, 0), (0, 0, -.14), .006, 4, end="none")
        tube(m, "bare", [(0, 0, -.1), (.01, 0, end), (.06, .01, end - .2)], (.024, .018, .01), 5, tint="#7d8a4a")
        lathe(m, "smooth", [(0, -.14), (.03, -.08), (.03, -.04), (.014, 0), (0, .003)], .064, .012, end - .18, 7, limit=90, tint="#6a2f45")
        for k in range(8 * hands):
            if m.chance(gone):
                continue
            hand, i = divmod(k, 8)                                # a hand is a double row of fingers round two thirds of the stem
            a, low, far = hand * 2.4 + (i - 3.5) * .43 + m.rnd(-.05, .05), -.25 - .082 * hand + .03 * (i % 2), (1.08 - .05 * hand) * (.84 if i % 2 else 1.)
            line = np.stack([.01 * (low + .1) / (end + .1) + math.cos(a) * (.006 + way[:, 0] * far), math.sin(a) * (.006 + way[:, 0] * far), low + way[:, 1]], -1)
            tube(m, "plastic", line, thick, seg, end="none", tint=tint, vary=.1)


HERBS = (("oats", None), ("fern", "#cfd8a0"), ("twiggy", None), ("weed", None), ("grass", "#e0d49a"))


def herbs(m, a=(-.8, 0, 2.2), b=(.8, 0, 2.2), n=5, kinds=HERBS, long=.42):
    """Bunches of herbs hung to dry along a line from a to b, heads down, each tied with cord; kinds are (plant out of parts.leaves, tint). 90 triangles each."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    for k in range(n):
        name, tint = kinds[k % len(kinds)]
        with m.at(*(a + (b - a) * (k + .5 + m.rnd(-.12, .12)) / n), turn=m.rnd(0, 360), lean=m.rnd(-4, 4), size=m.rnd(.85, 1.1)):
            rod(m, "rope", (0, 0, .03), (0, 0, -.06), .004, 3, end="none", tint="sand"), hoop(m, (0, 0, -.09), (0, 0, 1), .019, .005, "rope", 6, "sand")
            lathe(m, "thatch", [(.022, -.17), (.015, -.09), (.03, -.03), (0, -.025)], seg=6, limit=80, tint="#b5a865")
            way = np.arange(5) * 2 * math.pi / 5 + m.dice.normal(0, .15, 5)
            out = np.stack([np.cos(way), np.sin(way), 0 * way], -1)
            cards(m, name, out * .008 - (0, 0, .1), out * .2 - (0, 0, 1), out, long * m.dice.uniform(.85, 1.1, 5), .3 * long / .42, droop=.25, rows=2, tone=m.dice.uniform(.85, 1, 5),
                  centre=(0, 0, -.1), bent=.8, tint=np.tile(light(tint), (5, 1)), both=True)


STRINGS = dict(garlic=(.036, .05, ("#efe8da", "#e6dccb", "#e9dfe0")), onion=(.04, .056, ("#c98f4a", "#a8543e", "#d9a860")), chilli=(.011, .05, ("#b3261e", "#8f1f1a", "#c9471e")))


def strings(m, spots=((0, 0, 2.),), kind="garlic", n=13):
    """Garlic, onions or chillies plaited into a string that hangs from each of spots, .6 m long with 13. kind: garlic, onion, chilli. 42 triangles a head, 32 a knot of two chillies."""
    r, step, paints = STRINGS[kind]
    for x, y, z in spots:
        with m.at(x, y, z, turn=m.rnd(0, 360)):
            rod(m, "rope", (0, 0, 0), (0, 0, -.08 - n * step * .75), .006, 4, end="none", tint="sand")
            for k in range(n * (2 if kind == "chilli" else 1)):
                a, low = k * 2.3, -.1 - k * step * (.37 if kind == "chilli" else .75)
                out = np.array([math.cos(a), math.sin(a), 0])
                if kind == "chilli":
                    tube(m, "gloss", [out * .006 + (0, 0, low), out * .03 + (0, 0, low - .02), out * .034 + (0, 0, low - .075)], (.007, r, .003), 4, end="none", tint=m.pick(paints))
                else:
                    with m.at(*(out * r * .8 + (0, 0, low)), turn=math.degrees(a), lean=m.rnd(-88, -60)):                 # its root to the eye, its neck in the plait
                        lathe(m, "smooth", [(0, -r * .85), (r * .85, -r * .55), (r, r * .05), (r * .5, r * .75), (0, r * 1.2)], seg=7, limit=100, tint=m.pick(paints))


def scale(m, x=0., y=0., z=2., turn=0., tint="#3f7f8a", drop=.3, load=None):
    """A spring scale hung from x, y, z, its dial to +y, the pan on three wires .8 below; load is a kind of fish() lying in it, or of
    market.fruit(). 210 triangles."""
    with m.at(x, y, z, turn):
        rod(m, "iron", (0, 0, 0), (0, 0, -drop), .005, 4, end="none", tint="black")
        with m.at(0, 0, -drop - .11, tip=-90):
            lathe(m, "gloss", [(0, -.035), (.112, -.035), (.118, .03), (.1, .036)], seg=14, limit=50, tint=tint), lathe(m, "smooth", [(.1, .036), (0, .037)], seg=14, tint="cream")
            m.quads("smooth", [[(-.005, -.02, .0395), (.005, -.02, .0395), (.035, .08, .0395), (.028, .083, .0395)]], tint="red")
            m.quads("smooth", [[(r * math.cos(k * math.pi / 6 + s / r), r * math.sin(k * math.pi / 6 + s / r), .038) for r, s in ((a, -.002), (.093, -.002), (.093, .002), (a, .002))]
                               for k in range(12) for a in (.07 if k % 3 == 0 else .082,)], tint="charcoal")                           # a mark for each pound
        for a in (.5, 2.6, 4.7):
            rod(m, "iron", (0, 0, -drop - .22), (.15 * math.cos(a), .15 * math.sin(a), -drop - .5), .003, 3, end="none", tint="charcoal")
        lathe(m, "zinc", [(0, -.03), (.1, -.022), (.165, .02), (.09, -.01), (0, -.016)], 0, 0, -drop - .5, 12, limit=50)
        if load:
            if load in FISH:
                fish(m, [(-.02, 0, -drop - .505, 20)], load)
            else:
                market.fruit(m, [(a, b, -drop - .512, m.rnd(0, 360)) for a, b in ((.06, .01), (-.05, .05), (-.02, -.07))], load)


def candles(m, spots=((0, 0, 0),), tints=("red", "cream", "bottle", "royal"), lit=True, h=.19):
    """Candles in tall coloured glasses, as they stand in shrines and on bar tables, at spots (x, y, z); lit ones only glow. 70 triangles each."""
    for x, y, z in spots:
        r, paint = .031, m.pick(tints)
        lathe(m, "gloss", [(r * .95, 0), (r, h), (r * .8, h), (r * .7, h * .88), (0, h * .88)], x, y, z, 7, limit=60, tint=paint, vary=.06)
        label = [(.9, .84), *((b, 1.05) for b in np.linspace(.8, -.8, 4)), (-.9, .84)]                    # its two edges run into the glass
        m.grid("smooth", [[(x + r * out * math.sin(b), y + r * out * math.cos(b), z + h * v) for b, out in label] for v in (.22, .78)], tint="#f2e4bd")
        if lit:
            lathe(m, "led", [(0, 0), (.007, .012), (0, .038)], x, y, z + h * .9, 5, limit=90, tint="#ffcf6a")


def chopping_board(m, x=0., y=0., z=0., turn=0., w=.42, d=.27, tint="white", bits=("white", "#efc9bd", "#5f8a3a"), knife=True, stuff="plastic"):
    """A chopping board with a long knife and what has been diced on it, in the paints of bits. 130 triangles. stuff="varnish" is a wooden one, bits=() an empty one."""
    with m.at(x, y, z, turn):
        box(m, stuff, (-w / 2, -d / 2, 0), (w / 2, d / 2, .022), .005, hide="b", tint=tint)
        for _ in range(8 if bits else 0):
            u, v, s = m.rnd(0, w * .4), m.rnd(-d * .34, d * .3), m.rnd(.013, .02)
            with m.at(u, v, .022, turn=m.rnd(0, 90)):
                box(m, "smooth", (0, 0, 0), (s, s, s * .8), 0, hide="b", tint=m.pick(bits))
        if knife:
            with m.at(-w * .12, -d * .05, .0235, turn=m.rnd(62, 84)):
                m.quads("chrome", [[(0, -.02, 0), (.18, -.016, 0), (.23, .014, 0), (0, .014, 0)]], tint="silver")
                box(m, "plastic", (-.12, -.012, 0), (0, .014, .018), 0, hide="b", tint="black")


def knife_block(m, x=0., y=0., z=0., turn=0., n=4, tint=None, grip="black"):
    """Knives in a wooden block that leans back from you. 80 triangles."""
    with m.at(x, y, z, turn), m.at(tip=-16):
        box(m, "varnish", (-.02 - .019 * n, -.045, .012), (.02 + .019 * n, .05, .2), .005, tint=tint)
        for k in range(n):
            u, high = .038 * (k - (n - 1) / 2), m.rnd(.085, .12)
            box(m, "plastic", (u - .008, -.014, .2), (u + .008, .014, .2 + high), 0, hide="b", tint=grip)
