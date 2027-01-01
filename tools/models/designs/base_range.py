"""The banks of sand round Merryweather's range: the big one behind the targets, eaten by bullets until it has hollows, and the two long low ones beside the
lanes. All of them have two faces that people see. The roof over the firing line is in base_shelter.py."""
import numpy as np

from parts import military, gardens
from parts.rocks import clouds
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, post, rod, tube

from . import base_bits as bits
from . import fights_round as rounds
from .base_bits import FIRE, PALE, STEEL, WARN

LANES = (-15., -9., -3., 3., 9., 15.)          # where the shelter's benches stand; 1 is at the shooters' left, which is this bank's right
SAND, DAMP, TIMBER = "#ddd8cb", "#9a8f7c", "#efe7d9"


def bank(m, w, d, h, pits=(), step=.5, seed=3, rows=(14, 6)):
    """A bank of sand along x whose crest lies a little behind the middle and whose ends run out. pits are (x, height, how wide, how deep) on its front: bullets
    have dug them, damp sand shows inside and what flew out lies in a fan below. Gives back a function for the height of the sand at a place."""
    xs = _spaced(np.r_[np.linspace(-w / 2, w / 2, round(w / step) + 1), [x + k * step * .45 for x, *_ in pits for k in (-2, -1, 0, 1, 2)]], step * .36)
    ys = np.r_[np.linspace(d / 2, d * .07, rows[0]), np.linspace(-d * .12, -d / 2, rows[1])]

    def height(x, y):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
        z = np.interp(y, [-d / 2, -d * .12, d * .06, d / 2], [-.4, h, h, -.4])
        out = np.clip((w / 2 - np.abs(x)) / 1.6, 0, 1) ** .7          # the ends
        lumps = clouds(np.stack([x.ravel(), y.ravel(), np.zeros(x.size)], -1), (4.5, 2.2, 1.), seed).reshape(x.shape)
        z = -.4 + (z + .4) * out + lumps * .16 * np.clip((z + .4) / 1.2, 0, 1)
        for px, pz, wide, deep in pits:
            far = np.hypot((x - px) / wide, (y - _at(d, h, pz)) / (wide * .8))
            heap = np.exp(-((x - px) / wide) ** 2 * 1.4 - ((y - _at(d, h, pz) - wide * 1.05) / (wide * .5)) ** 2)          # what flew out, lying below
            z = z - deep * np.exp(-far ** 2 * 2.2) + deep * .16 * np.exp(-(far - 1.25) ** 2 * 7) + deep * .3 * heap * (wide > .6)
        return z

    net = np.stack(np.broadcast_arrays(xs[None, ::-1], ys[:, None]), -1)
    p = np.concatenate([net, height(net[..., 0], net[..., 1])[..., None]], -1)
    e, x, y = .1, net[..., 0], net[..., 1]
    lean = np.stack([height(x - e, y) - height(x + e, y), height(x, y - e) - height(x, y + e), np.full(x.shape, 2 * e)], -1)
    way = np.sqrt(np.diff(p[..., 1], axis=0) ** 2 + np.diff(p[..., 2], axis=0) ** 2)
    down = np.concatenate([0 * way[:1], np.cumsum(way, 0)])          # measured along the slope, so that the picture isn't drawn out in the steep places
    down = down - down[rows[0] - 1]
    m.grid("sand", p, lean / np.linalg.norm(lean, axis=-1, keepdims=True), np.stack([x, -down], -1), tint=_shade(p, pits, d, h).reshape(-1, 3))
    for s in (-1, 1):          # below the ends, should the ground fall away there
        edge = p[:, 0 if s > 0 else -1]
        m.grid("sand", np.stack([edge - (0, 0, .3), edge] if s < 0 else [edge[::-1] - (0, 0, .3), edge[::-1]]), tint=DAMP)
    return height


def _spaced(xs, least):
    """Places along a line in order, without those that come closer than least to the one before: slivers between two columns show as creases."""
    out = []
    for x in np.sort(xs):
        if not out or x - out[-1] > least:
            out.append(x)
    return np.array(out)


def _at(d, h, z):
    """How far out the plain front of a bank is at a height."""
    return np.interp(z, [-.4, h], [d / 2, d * .06])


def _shade(p, pits, d, h):
    """Paler where it is dry and trodden, darker in patches, brown inside the pits."""
    x, y = p[..., 0], p[..., 1]
    much = .5 + .5 * clouds(np.stack([x.ravel(), y.ravel(), np.zeros(x.size)], -1), 3., 9).reshape(x.shape)
    for px, pz, wide, _ in pits:
        much = np.maximum(much * 1., min(1.9, 1. + wide * .8) * np.exp(-(((x - px) / wide) ** 2 + ((y - _at(d, h, pz)) / (wide * .8)) ** 2) * 1.6))
    return light(SAND) * (1.12 - .25 * much[..., None]) + (light(DAMP) - light(SAND)) * np.clip(much[..., None] - .75, 0, 1)


def growth(m, height, spots, size=.5):
    """Grass and sea oats where nobody shoots: on the crest and down the back, and in tufts at the foot."""
    for name, much in (("oats", 1.7), ("grass", 1.1), ("straw", 1.3)):
        here = [(x, y, float(height(x, y)) - .03) for x, y, kind in spots if kind == name]
        if here:
            gardens.tuft(m, name, here, size * much, ways=4, lean=.35)


def scattered(m, w, y0, y1, n, kinds=("grass", "straw", "straw", "oats")):
    """Places for plants, in families of three to five."""
    out = []
    for _ in range(n):
        x, y, kind = m.rnd(-w / 2 + 1.5, w / 2 - 1.5), m.rnd(y0, y1), m.pick(kinds)
        out += [(x + m.dice.normal(0, .32), float(np.clip(y + m.dice.normal(0, .2), y0, y1)), kind) for _ in range(int(m.dice.integers(3, 6)))]
    return out


def sleepers(m, x0, x1, y, z0, high, eaten=()):
    """A low wall of old railway timbers between steel posts along x, which holds the foot of a bank. Near the places in eaten its top is shot to splinters."""
    rows = round(high / .2)
    stops = np.linspace(x0, x1, max(1, round((x1 - x0) / 2.9)) + 1)
    for a, b in zip(stops, stops[1:]):
        hit = any(a < e < b for e in eaten)
        for k in range(rows):
            z, short = z0 + k * .2, m.rnd(.5, 1.1) * (hit and k == rows - 1)
            tint = m.pick((TIMBER, "#ddd2c0", "#c9bda8", "#fbf6ec"))
            box(m, "bare", (a + .01, y - .11 + m.rnd(-.012, .012), z - .3 * (k == 0)), (b - .01 - short, y + .11, z + .193), .012, 2., tint=tint)
            if short:
                splinters(m, b - .01 - short, y, z, tint)
    for x in stops:
        for s in (-1, 1):
            box(m, "steel", (x - .06, y + s * .13 - .008, z0 - .3), (x + .06, y + s * .13 + .008, z0 + rows * .2 + .06), 0, 2., tint="#75675a")
        box(m, "steel", (x - .006, y - .13, z0 - .3), (x + .006, y + .13, z0 + rows * .2 + .06), 0, 2., tint="#75675a")


def splinters(m, x, y, z, tint):
    """The end of a beam that has been shot through: pale wood, in points."""
    for k in range(4):
        q = y - .11 + .22 * (k + .5) / 4
        beam(m, "bare", (x - .03, q, z + .09), (x + m.rnd(.08, .3), q + m.rnd(-.02, .02), z + m.rnd(.04, .14)), .05, .17, None, 0, tint="#d3bd94", taper=.25)


def holes(m, x, z, w, h, n, y=0.):
    """Small holes with a dark middle through paper, board or wood, in the frame of a wall."""
    spots = [np.array((x + float(np.clip(m.dice.normal(0, w / 4), -w / 2, w / 2)), z + float(np.clip(m.dice.normal(0, h / 4), -h / 2, h / 2)))) for _ in range(n)]
    flat(m, "dark", [("#1d1a17", [[circle(m.rnd(.012, .02), 6) + s] for s in spots])], y)


# the big bank -------------------------------------------------------------------------------------------------

@model("cayo_mw_range_berm_01", dirt=.6)
def berm(m, n):
    """Forty-four metres of sand behind the targets. Under every number is the hollow that its lane has dug."""
    pits = [(x + m.rnd(-.4, .4), m.rnd(1.5, 2.1), m.rnd(1., 1.5), m.rnd(.42, .68)) for x in LANES]
    pits += [(x + m.rnd(-2.2, 2.2), m.rnd(1.1, 3.3), m.rnd(.3, .5), m.rnd(.16, .3)) for x in LANES for _ in range(6)]
    height = bank(m, 44, 9, 4.5, pits, rows=(18, 6))
    sleepers(m, -18.85, 18.85, 3.78, -.2, 1., eaten=[x + .3 for x in LANES[::2]] + [9.6])
    growth(m, height, scattered(m, 44, -4.2, -.9, 34) + scattered(m, 41, -.4, .2, 9, ("oats", "oats", "grass")))
    for k, x in enumerate(reversed(LANES)):
        number(m, height, x, k + 1), frame(m, x, k)
    gongs(m), red_flag(m, height), leftovers(m, height), steps(m, height)


def number(m, height, x, n):
    """A square board on two posts just under the crest, its number a metre high, and what bad shots have done to it."""
    y, lean = .98, m.rnd(-2.5, 2.5)
    with m.at(x, y, float(height(x, y)) - .05, turn=180, lean=lean):
        for s in (-1, 1):
            post(m, "bare", s * .36, .05, -.4, 1.1, .08, tint=TIMBER, bevel=.006, end="t")
        box(m, "bare", (-.52, -.012, .12), (.52, .012, 1.12), .004, 1., tint="#d8ccb0")
        box(m, "gloss", (-.5, -.016, .14), (.5, -.012, 1.1), 0, 1., hide="f", tint=PALE)
        flat(m, "gloss", [("#2a2c28", moved(lay(str(n), "stencil", fit=(.7, .76)), 0, .62))], -.019)
        holes(m, .1, .5, .8, .8, int(m.dice.integers(3, 10)), -.021)
        if n == 4:          # the board that somebody mended
            box(m, "bare", (.08, -.034, .2), (.5, -.018, .36), 0, tint="#cbb48c")


def frame(m, x, k):
    """A target frame at the foot of the bank: two laths, a sheet of paper on card, as much as the last course has left of it."""
    with m.at(x + m.rnd(-.15, .15), 4.12, -.05, turn=180, lean=m.rnd(-2, 2), tip=m.rnd(-4, 4)):
        for s in (-1, 1):
            post(m, "bare", s * .45, 0, -.35, 1.85, .05, .04, tint="#c4b08a", bevel=0, end="t")
        for z in (.72, 1.8):
            beam(m, "bare", (-.48, -.03, z), (.48, -.03, z), .05, .02, (0, -1, 0), 0, tint="#c4b08a")
        outline = torn(m, k)
        for turn_, shade_ in ((0, "#e6dcc2"), (180, "#b99f74")):
            with m.at(turn=turn_):
                plate(m, "paint", outline if not turn_ else [(-a, b) for a, b in outline[::-1]], .002, y=-.045 if not turn_ else .038, tint=shade_)
        figure(m, k)
        holes(m, 0, 1.28, .5, .7, 14 + 4 * (k % 3), -.05)


def torn(m, k):
    """The outline of a sheet of paper, one corner or its lower edge in rags."""
    if k % 3 == 1:
        ragged = [(.4, .98), (.27, 1.06), (.2, .9), (.06, 1.03), (-.02, .86), (-.15, 1.), (-.24, .82), (-.4, .9)]
    elif k % 3 == 2:
        ragged = [(.4, 1.2), (.28, 1.02), (.3, .88), (.12, .78), (-.4, .76)]
    else:
        ragged = [(.4, .76), (-.4, .76)]
    return (ragged + [(-.4, 1.82), (.4, 1.82)])[::-1]


def figure(m, k):
    """A man without a face and the rings that count; on the shooters' favourite sheet he has been given a tie and a job."""
    head, trunk = circle(.12, 14) * (.85, 1.1) + (0, 1.62), np.array([(-.07, 1.52), (-.27, 1.44), (-.3, 1.24), (.3, 1.24), (.27, 1.44), (.07, 1.52)])
    flat(m, "paint", [("#3b4038", [[head], [trunk]])], -.0475)
    rings = [(PALE, [[circle(r, 18) + (0, 1.36)]]) for r in (.115,)] + [(FIRE, [[circle(.05, 12) + (0, 1.36)]])]
    flat(m, "paint", rings, -.0482)
    if k in (1, 4):
        flat(m, "paint", [(FIRE, moved(lay("HR" if k == 1 else "AUDIT", "marker", fit=(.34, .11)), 0, 1.72 if k == 1 else 1.75))], -.0486)


def gongs(m):
    """Between lanes three and four: three steel plates on chains, for those who like to be told."""
    y, z = 4.2, 1.62
    for x in (-1.25, 1.25):
        for s in (-1, 1):
            beam(m, "steel", (x, y + s * .28, -.35), (x, y, z), .06, .06, None, 0, tint="#75675a")
    rod(m, "steel", (-1.35, y, z), (1.35, y, z), .03, 7, tint="#75675a")
    for x, r in ((-.75, .24), (0, .18), (.68, .13)):
        tip = m.rnd(-6, 6)
        with m.at(x, y, z - .04, tip=tip):
            for s in (-1, 1):
                rod(m, "iron", (s * r * .55, 0, 0), (s * r * .55, 0, -.3), .008, 4, tint="#55504a")
            with m.at(0, 0, -.28 - r, tip=90):
                lathe(m, "steel", [(r, -.01), (r, .01), (0, .012)], seg=16, limit=40, tint="#a9a69a"), lathe(m, "steel", [(0, -.012), (r, -.01)], seg=16, limit=40, tint="#a9a69a")
            with m.at(turn=180):
                military.bullets(m, 0, -.28 - r, r * .8, r * .8, 2, on="steel", y=-.016, size=.7)


def red_flag(m, height):
    """At the end of the bank: while it flies, nobody walks behind."""
    x, y = 20.3, .2
    z = float(height(x, y))
    rod(m, "gloss", (x, y, z - .5), (x, y, 5.), .03, 7, tint=PALE)
    with m.at(x, y, 4.52, turn=12):
        long, net = 1.15, []
        for v in (-.38, .36):
            s = np.linspace(0, 1, 9)
            net.append(np.stack([.03 + s * long * .93, .09 * np.sin(s * 8) * s, v - .16 * s ** 1.5], -1))
        m.both("canvas", net, tint=FIRE, under="#8f3226")
    with m.at(-20.6, 3.1, 0, turn=168):
        for s in (-1, 1):
            post(m, "bare", s * .5, .04, -.5, 1.75, .08, tint=TIMBER, bevel=.005, end="t")
        bits.placard(m, [("LIVE FIRE", "army", FIRE, 0, .2, 1.1, .2), ("THIS BANK STOPS BULLETS", "plain", "#33372f", 0, 0, 1.1, .1), ("YOU WILL ONLY SLOW THEM", "plain", "#33372f", 0, -.16, 1.1, .1)], 0, 1.35, 1.3, .68, back=True)
        box(m, "ply", (-.64, .0, 1.02), (.64, .012, 1.68), 0, tint="#cbb995")


def leftovers(m, height):
    """Old frames thrown behind the bank, sandbags that hold its crest where it has run, a board from last year."""
    with m.at(-13.2, -4., -.1, tip=-52):
        for k in range(4):
            with m.at(.25 * k, .04 * k, 0, lean=m.rnd(-12, 12)):
                for s in (-1, 1):
                    box(m, "bare", (s * .45 - .025, -.02, 0), (s * .45 + .025, .02, 1.9), 0, tint=m.pick(("#b5a380", "#a08f70")))
                box(m, "bare", (-.48, -.035, .7), (.48, -.02, .75), 0, tint="#b5a380"), box(m, "bare", (-.48, -.035, 1.75), (.48, -.02, 1.8), 0, tint="#b5a380")
    for x0 in (-6., 6.6):
        rounds.bags(m, [(x0 + .54 * k, -.45, float(height(x0 + .54 * k, -.45)) + .02) for k in range(5)], 0, much=1)


def steps(m, height):
    """Up the back, for the man who has to change the boards: sleepers laid into the sand and a rope to pull himself up by."""
    x, n = 1.6, 17
    ys = np.linspace(-4.25, -.85, n)
    for y in ys:
        box(m, "bare", (x - .5, y - .12, float(height(x, y)) - .26), (x + .5, y + .16, float(height(x, y)) + .03), .012, 2., tint=m.pick((TIMBER, "#ddd2c0", "#c9bda8")))
    tops = [np.array((x + .62, y, float(height(x + .62, y)) + .8)) for y in ys[::4]]
    for top in tops:
        post(m, "bare", top[0], top[1], top[2] - 1.2, top[2] + .06, .07, tint=TIMBER, bevel=0, end="t")
    for a, b in zip(tops, tops[1:]):
        tube(m, "rope", [a, (a + b) / 2 - (0, 0, .09), b], .016, 5, end="none")


# the long low ones --------------------------------------------------------------------------------------------

@model("cayo_mw_range_side_01", dirt=.6)
def side_bank(m, n):
    """Sixty-six metres beside the lanes. Its foot is held by timber here, by tyres there, and where the money ran out by nothing."""
    pits = [(x + m.rnd(-1, 1), m.rnd(.9, 1.8), m.rnd(.3, .62), m.rnd(.14, .28)) for x in (-29, -27, -21, -20, -12, -11, -7, -5, 2, 5, 9, 15, 16, 23, 28)]
    height = bank(m, 66, 4, 2.4, pits, .9, 5, (9, 4))
    sleepers(m, -14.4, 2.9, 1.62, -.2, .8, eaten=(-10., -1.))
    sleepers(m, 8., 25.5, -1.62, -.2, .8)
    tyre_wall(m, -28.6, 11, 1.55, 1), tyre_wall(m, 13.4, 12, 1.55, 1), tyre_wall(m, -20., 9, -1.55, -1)
    dune_fence(m, height, 3.9, 12.9, -.3), dune_fence(m, height, -9.5, 4.5, -1.35), dune_fence(m, height, -26.5, -21.5, -.25)
    growth(m, height, scattered(m, 64, -1.5, -.4, 26) + scattered(m, 64, .1, 1., 15), .42)
    for k, x in enumerate((-30, -20, -10, 0, 10, 20, 30)):
        marker(m, height, x, k)
    for s in (-1, 1):
        keep_off(m, s)


def dune_fence(m, height, x0, x1, y, high=.85):
    """Slats on two wires, as they stand along every beach to catch the sand before the wind takes it: this way and that, a few gone. 110 triangles a metre."""
    for x in np.linspace(x0, x1, round((x1 - x0) / 2.4) + 1):
        z = float(height(x, y))
        post(m, "bare", x, y + .05, z - .4, z + high + .06, .07, tint=TIMBER, bevel=0, end="t")
    for x in np.arange(x0 + .05, x1, .095):
        if m.chance(.07):
            continue
        z, a, top = float(height(x, y)), m.dice.normal(0, .025), high + m.rnd(-.05, .03)
        tint = m.pick(("#e6c4ad", "#d5b09a", "#f0d5c0", "#e0d2c0"))
        beam(m, "bare", (x, y, z - .06), (x + a, y, z + top), .038, .01, (0, -1, 0), 0, end="none", tint=tint)
        m.quads("bare", [[(x + a + u * .019, y + v * .005, z + top) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], tint=tint)          # closed above, for whoever stands on a tower
    xs = np.arange(x0, x1 + .1, 1.2)
    for up in (.22, .62):
        tube(m, "iron", [(x, y + .006, float(height(x, y)) + up) for x in xs], .005, 3, end="none", tint="#6d6258")


def tyre_wall(m, x0, n, y, face):
    """Old lorry tyres stacked like bricks and rammed full of sand, a band of paint along the top one so that drivers see it."""
    r, wide = .46, .24
    for row in range(3):
        for k in range(n - row % 2):
            x = x0 + (k + .5 * (row % 2)) * 2 * r * .99
            if row == 2 and k % 5 == 3:
                continue
            with m.at(x + m.rnd(-.03, .03), y - face * .07 * row, -.06 + row * wide, turn=m.rnd(0, 360)):
                tread = m.pick(("#4f4c47", "#5b5751", "#45433f"))
                lathe(m, "iron", [(r * .62, 0)][:row] + [(r * .95, .0), (r, .05), (r, wide - .05), (r * .95, wide), (r * .66, wide - .03)], seg=12, limit=50, tint=tread)
                lathe(m, "sand", [(r * .7, wide - .03), (0, wide + .02)], seg=10, limit=60, tint=SAND)


def marker(m, height, x, k):
    """A post every ten metres with the distance on both sides."""
    z = float(height(x, 0))
    post(m, "bare", x, 0, z - .4, z + .62, .1, tint=TIMBER, bevel=.008, end="t")
    for turn in (0, 180):
        with m.at(x, 0, z + .42, turn=turn):
            box(m, "gloss", (-.2, -.066, -.16), (.2, -.052, .16), .003, tint=WARN)
            bits.lettered(m, str(10 * (k + 1)), 0, 0, (.3, .2), "#2a2c28", "stencil", y=-.069)


def keep_off(m, s):
    """At each end a board for those who would take the short way."""
    with m.at(s * 32.2, s * 1.1, 0, turn=180 if s > 0 else 0):
        post(m, "steel", 0, .03, -.4, 1.75, .05, tint=STEEL, end="t")
        bits.placard(m, [("RANGE", "army", FIRE, 0, .11, .6, .13), ("SHORT CUT CLOSED", "army", "#33372f", 0, -.02, .6, .07), ("SO WAS THE COFFIN", "plain", "#33372f", 0, -.12, .6, .06)], 0, 1.45, .76, .46, back=True)
        box(m, "steel", (-.37, .0, 1.23), (.37, .008, 1.67), 0, tint=STEEL)
