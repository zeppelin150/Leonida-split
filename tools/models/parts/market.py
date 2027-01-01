"""What a market stall sells: fruit in every shade of ripe, sloping trays and picking crates full of it, price cards, pineapples, stems of plantains, seedlings.

Fruit in a heap shows only its upper side, so that is all there is of it: 21 triangles each, with the blush painted on corner by corner. A kind is a name in
KINDS, or any paint for something round in that colour. Trays and cards face +y.
"""
import math

import numpy as np

from shop.colour import PAINTS
from shop.colour import tint as light
from shop.letters import flat, lay, moved, size_of
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

from . import cloth
from .fittings import lifted
from .plants import cards

# What it is: how long, wide and high in metres, how many sides, then its paints: the body, the cheek the sun was on, the side by the stem
KINDS = {
    "red": (.15, .108, .1, 7, "#eda024", "#c2301f", "#a9a93a"), "gold": (.145, .1, .095, 7, "#f4b92c", "#ef8b1f", "#dcc24a"),        # mangoes
    "green": (.155, .11, .1, 7, "#86a33c", "#b9503a", "#5f8a35"), "papaya": (.29, .135, .125, 8, "#e0a632", "#e8882c", "#7f9a3c"),
    "avocado": (.16, .1, .095, 7, "#4f7f2e", "#6c9a3a", "#3c6527"), "coconut": (.22, .2, .19, 7, "#7a9a45", "#a9a04c", "#8d7a4a"),
    "lime": (.078, .07, .066, 5, "#8fb13c", "#a9c24a", "#6f9634"), "lemon": (.1, .07, .066, 6, "#f0cf3c", "#f6dc62", "#c9b43c"),
    "passion": (.078, .075, .07, 5, "#6a3247", "#874a5c", "#55293a"), "orange": (.09, .088, .084, 6, "#ee8a22", "#f2a13a", "#c98a34"),
    "tomato": (.088, .086, .07, 6, "#cf3422", "#dc5230", "#8f9a3a"), "apple": (.082, .08, .075, 6, "#b5272a", "#d5803a", "#c9a24a"),
    "onion": (.084, .08, .07, 6, "#c98a45", "#ddab6a", "#a87a4a"), "potato": (.11, .075, .06, 6, "#b0875a", "#c29c70", "#94704a"),
}
NAMES = {"mango": "red", "mangoes": "red", "limes": "lime", "lemons": "lemon", "oranges": "orange", "papayas": "papaya", "avocados": "avocado", "coconuts": "coconut", "tomatoes": "tomato",
         "apples": "apple", "onions": "onion", "potatoes": "potato"}                                                       # what one is tempted to write


def known(kind):
    """What KINDS says of a kind, or something the size of an orange in the paint that was named."""
    kind = NAMES.get(kind, kind)
    if kind in KINDS:
        return KINDS[kind]
    try:
        paint = light(kind)
    except ValueError:
        raise ValueError(f"no fruit and no paint called {kind!r}; there are {', '.join(KINDS)}, and any paint") from None
    return (*KINDS["orange"][:4], kind, tuple(np.minimum(paint * 1.15, 1)), tuple(paint * .8))


def kits(m, kind="red", n=4, fine=1):
    """n models of one fruit, each with its blush on another side, for m.place: 21 triangles, fine=0 10. fine=2 goes down to where they lie, for single ones,
    at 35."""
    return [_fruit(m, *known(kind), fine) for _ in range(n)]


def _fruit(m, long, wide, high, seg, body, cheek, stem, fine):
    """Rings of corners from below up to a point on top, or up to a flat top if it is not fine; wider at the side away from the stem."""
    seg = seg if fine else 4
    kit, a, k = Model("fruit", int(m.dice.integers(1 << 30))), (np.arange(seg) + .5) * 2 * math.pi / seg, np.arange(seg)
    up = np.radians(([-15, 46], [-20, 40], [-62, -12, 42])[fine])[:, None]
    ring = np.stack([np.cos(up) * np.cos(a), np.cos(up) * np.sin(a), np.sin(up) * np.ones(seg)], -1).reshape(-1, 3) * (1. if fine else 1.16)
    ball, on, top = np.concatenate([ring, [(0, 0, 1)]]), (k + 1) % seg, seg * (len(up) - 1)
    p = ball * (long / 2, wide / 2, high / 2) * np.stack([np.ones(len(ball)), 1 + .16 * ball[:, 0], np.ones(len(ball))], -1) + (0, 0, high / 2)
    t = [q for s in range(0, top, seg) for q in (np.stack([s + k, s + on, s + seg + on], -1), np.stack([s + k, s + seg + on, s + seg + k], -1))]
    way, n = m.rnd(-1.2, 1.2), ball / (long, wide, high)
    sun = np.clip(.35 + .9 * (ball @ (math.cos(way) * .5, math.sin(way) * .8, .45)), 0, 1)[:, None]
    near = np.clip(-1.3 * ball[:, :1] - .25, 0, 1)
    tone = ((light(body) * (1 - sun) + light(cheek) * sun) * (1 - near) + light(stem) * near) * np.where(ball[:, 2:] < 0, .6 if fine > 1 else .42, 1.)
    lid = np.stack([top + k, top + on, np.full(seg, top + seg)], -1) if fine else np.array([(4, 5, 6), (4, 6, 7)])
    kit.put("smooth", p, np.concatenate([*t, lid]), n / np.linalg.norm(n, axis=1, keepdims=True), p[:, :2] * 3, tint=tone)
    return kit                                                                                       # anything shinier draws a bright line round each of them


def fruit(m, spots, kind="red"):
    """Single fruit where spots says, each (x, y, z, turn): rolled off a stall, on a sill, in a bowl. 35 triangles each."""
    m.place(kits(m, kind, 1, 2)[0], [(x, y, z, turn) for x, y, z, turn in spots], vary=.07)


def heap(m, w, d, kind="red", top=None, loose=20., step=None, skip=None, n=4, fine=1):
    """A layer of fruit over w by d about the frame's origin, every other row moved by half a fruit. top(u, v) is how high it lies, for u and v from -1 to 1;
    skip(u, v) says where there is none. 21 triangles each, 10 with fine=0."""
    (long, wide, *_), top = known(kind), top or (lambda u, v: .05 * (1 - u ** 4) * (1 - v ** 4))
    step = step or (long * .96, wide * .96)
    ready, rows = kits(m, kind, n, fine), max(1, round(d / step[1]))
    for j in range(rows):
        many = max(1, round(w / step[0] - .5 * (j % 2)))
        for i in range(many):
            x, y = ((i + .5) / many - .5) * w * (1 - .5 * (j % 2) * step[0] / w), ((j + .5) / rows - .5) * d
            u, v = 2 * x / w, 2 * y / d
            if not (skip and skip(u, v)):
                m.place(m.pick(ready), [(x + m.rnd(-.1, .1) * step[0], y + m.rnd(-.1, .1) * step[1], top(u, v) + m.rnd(-.008, .008), m.rnd(-loose, loose) + 180 * m.chance(.5), m.rnd(.92, 1.08))], vary=.07)


def _under(m, w, d, z, kind, dark):
    """What one sees between the fruit: a dark face in the same colour."""
    m.quads("smooth", [[(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)]], tint=tuple(light(known(kind)[4]) * dark))


def tray(m, x=0., y=0., z=0., w=.58, d=.6, kind="red", slope=20., turn=0., tint="sand", high=.05, loose=22., plain=False):
    """A shallow box of old boards that leans towards +y, heaped with one kind of fruit; x, y, z is the middle of its floor. 90 triangles, and 21 for each
    fruit, or 50 and 10 with plain=True: 24 mangoes, 36 oranges or 60 limes lie in one of .6 by .6 m."""
    with m.at(x, y, z, turn=turn, tip=-slope):
        box(m, "bare", (.02 - w / 2, -d / 2, -.018), (w / 2 - .02, d / 2, 0), bevel=0, hide="lrkft", tint="tan")
        for s in (-1, 1):
            box(m, "bare", (s * (w / 2 - .01) - .01, -d / 2, -.018), (s * (w / 2 - .01) + .01, d / 2, .085 + m.rnd(0, .01)), bevel=0, cut=2, hide="kf", tint=tint, vary=.1)
            box(m, "bare", (-w / 2 - .01, s * (d / 2 + .01) - .01, -.018), (w / 2 + .01, s * (d / 2 + .01) + .01, .1 + m.rnd(0, .015)), bevel=.004 * (s > 0 and not plain), cut=2, tint=tint, vary=.1)
        _under(m, w - .036, d, .04, kind, .4)
        heap(m, w - .04, d - .02, kind, lambda u, v: .022 + high * (1 - u ** 4) * (1 - v ** 4), loose, fine=1 - plain)


def picking_crate(m, x=0., y=0., z=0., turn=0., w=.5, d=.36, h=.28, kind=None, tint="sand", ends=None, tip=0., over=False):
    """An old slatted crate, its ends solid and painted in ends, full of fruit if kind says which. 100 triangles, and 21 for each fruit. over stands it on its
    head, to sit on or to put things on; tip leans it forward or back on its edge."""
    with m.at(x, y, z + (lifted(tip, (d / 2 + .01, -h), (d / 2 + .01, 0)) if over and tip else h * over + lifted(tip, (d / 2 + .01, 0), (d / 2 + .01, h))), turn=turn, tip=tip, lean=180 * over):
        box(m, "bare", (-w / 2, -d / 2, .003), (w / 2, d / 2, .02), bevel=0, tint="tan")
        for s in (-1, 1):
            box(m, "bare", (s * (w / 2 - .009) - .009, -d / 2, .02), (s * (w / 2 - .009) + .009, d / 2, h), bevel=0, hide="b", tint=ends or tint, vary=.08)
            for up in np.linspace(.055, .055 + .851 * (h - .07), min(3, 1 + int(.851 * (h - .07) / .066))):
                beam(m, "bare", (-w / 2, s * (d / 2 + .005), up), (w / 2, s * (d / 2 + .005), up), .01, .068, bevel=0, tint=tint, vary=.12)
        if kind:
            _under(m, w - .034, d, h * .68, kind, .22)
            heap(m, w - .04, d - .02, kind, lambda u, v: h * .7 + .05 * (1 - u ** 4) * (1 - v ** 4), n=3)


def card(m, x=0., y=0., z=0., words="MANGO", price="2", tint="#f6ecd4", inks=("navy", "red"), w=.27, h=.2, turn=0., tip=0.):
    """A price on a stick, lettered by hand, its foot at z; the stick goes .2 m further down. 30 triangles, and 17 a letter.
    price="" for words alone."""
    with m.at(x, y, z, turn=180 + turn, tip=tip, lean=m.rnd(-5, 5)):
        box(m, "bare", (-.011, .004, -.2), (.011, .016, h * .8), bevel=0, hide="b", tint="tan")
        box(m, "paint", (-w / 2, -.008, 0), (w / 2, .004, h), bevel=0, tint=tint)
        for text, high, at, ink in ((words, h * .24, h * .77, inks[0]), (price, h * .44, h * .34, inks[1])):
            if not str(text or "").strip():
                continue
            word = lay(str(text), "marker", high, fine=.045)
            flat(m, "paint", [(ink, moved(word, 0, at, m.rnd(-2, 2), min(1., (w - .04) / size_of(word)[0])))], -.0115)


def pineapple(m, x=0., y=0., z=0., size=1., turn=None):
    """A pineapple standing up, .32 m high, or lying if the frame lies. 110 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 90) if turn is None else turn, lean=m.rnd(-6, 6), size=size):
        lathe(m, "plastic", [(0, 0), (.04, 0), (.064, .035), (.068, .1), (.056, .165), (.02, .195), (0, .2)], seg=7, limit=70, tint=m.pick(("#d99a2c", "#c98a2c", "#b6963a")), vary=.1)
        for k in range(9):
            a, out, high = k * 2.4, .03 + .009 * k, .19 - .012 * k
            side = np.array([-math.sin(a), math.cos(a), 0]) * .016
            foot, tip = np.array([math.cos(a) * .012, math.sin(a) * .012, .18]), np.array([math.cos(a) * (.02 + out), math.sin(a) * (.02 + out), .19 + high])
            for s in (1, -1):
                m.quads("plastic", [[foot - s * side, foot + s * side, tip + s * side * .15, tip - s * side * .15]], tint=("#5f8a4a", "#4b7a45")[k % 2])


def plantains(m, x=0., y=0., z=0., tiers=4, size=1., tint="#9db544", turn=None):
    """A stem of plantains hung by its foot from x, y, z, every hand curling up; tint "#e3bd3a" makes bananas. 150 triangles a hand, .16 m each.
    kitchen.bananas is a rounder and fuller one for a place where one stands before it."""
    way = np.cumsum([(.004, 0)] + [(c * math.cos(b), c * math.sin(b)) for b, c in ((-.35, .055), (.6, .062), (1.45, .085))], 0)        # a finger leaves the stem outwards and curls up
    with m.at(x, y, z, turn=m.rnd(0, 360) if turn is None else turn, size=size):
        rod(m, "rope", (0, 0, 0), (0, 0, -.16), .006, 4, end="none")
        tube(m, "bare", [(0, 0, -.14), (.01, 0, -.3 - .16 * tiers), (.03, 0, -.46 - .16 * tiers)], (.024, .018, .01), 5, tint="#7d8a4a")
        for k, i in ((k, i) for k in range(tiers) for i in range(6)):                                             # a hand is a double row round two thirds of the stem
            a, low, far = k * 2.4 + (i - 2.5) * .66 + .06 * math.sin(5 * k + 9 * i), -.31 - .16 * k + .06 * (i % 2), .84 if i % 2 else 1.
            stem = .0625 * (-.14 - low) / (1 + tiers)                                                             # it hangs a little askew
            tube(m, "plastic", np.column_stack([stem + math.cos(a) * far * way[:, 0], math.sin(a) * far * way[:, 0], low + way[:, 1]]), (.011, .03, .029, .001), 4, end="none", tint=tint, vary=.14)


def seedling(m, x=0., y=0., z=0., high=.5, wide=.15, pot=None, turn=None):
    """A young tree in a tin or a nursery pot, high above its rim; pot is the paint of its pot. 60 triangles."""
    paint, stuff = (pot, "gloss") if pot else m.pick((("#2b2a28", "rubber"), ("#2b2a28", "rubber"), ("#b9543a", "smooth"), ("#c9c4b4", "zinc"), ("#4f7f8a", "steel")))
    with m.at(x, y, z, turn=m.rnd(0, 360) if turn is None else turn, lean=m.rnd(-3, 3)):
        lathe(m, stuff, [(.36 * wide, 0), (.5 * wide, .95 * wide), (.43 * wide, .95 * wide), (.42 * wide, .84 * wide)], seg=6, limit=60, tint=paint, vary=.1)
        lathe(m, "soil", [(.43 * wide, .85 * wide), (0, .88 * wide)], seg=6, limit=60, tint="#a89a86")
        rod(m, "bare", (0, 0, .8 * wide), (.01, .01, .62 * high), .006, 3, end="none", tint="#7d6a4a")
        a = np.arange(4) * 1.57
        side = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        cards(m, "schefflera", side * .01 + (0, 0, .55 * wide), side * .42 + (0, 0, 1.), side, high * m.dice.uniform(.75, 1.05, 4), droop=-.45, rows=2, tone=m.rnd(.95, 1.25), centre=(0, 0, high * .3))


def stall(m, x=0., y=0., z=0., turn=0., w=1.9, d=.8, goods=("red", "lime", "gold"), skirt="bluecheck", tint=None, prices=(), plain=False):
    """A market table: boards on two trestles, a skirt round its front, a tray for each kind in goods. 200 triangles and 500 to 1,000 a tray, or 250 to 670 with
    plain=True. prices: (words, price) for a card behind each tray."""
    with m.at(x, y, z, turn=turn):
        for k in range(3):
            box(m, "dock", (-w / 2 + m.rnd(-.02, .01), (k - 1.5) * d / 3 + .004, .75), (w / 2 + m.rnd(-.01, .02), (k - .5) * d / 3 - .004, .778), bevel=.004 * (k == 2), cut=2, tint=tint, vary=.08)
        for s in (-1, 1):
            a = s * (w / 2 - .25)
            for c in (-1, 1):
                beam(m, "dock", (a, c * .1, .75), (a, c * .36, 0), .04, .06, up=(1, 0, 0), bevel=0, hide="", tint=tint)
            beam(m, "dock", (a, -.27, .3), (a, .27, .3), .05, .03, bevel=0, tint=tint)
        if skirt:
            t = np.linspace(0, 1, round(w / .12) + 1)
            cloth.sheet(m, [[(w * (.5 - c), d / 2 + .03 + (.008 + .025 * k) * (-1) ** i, .786 - .35 * k) for i, c in enumerate(t)] for k in range(3)], skirt)
        for k, kind in enumerate(goods):
            at = (k - (len(goods) - 1) / 2) * w / len(goods)
            tray(m, at, .02, .86, w / len(goods) - .05, .6, kind, 13., plain=plain)
            if k < len(prices):
                card(m, at, -.33, 1.1, *prices[k])


def skin(m, w, d, paint, size=.088):
    """A tray of fruit as one knobbly skin: every fruit a raised square of it that smooth shading makes round, each in its own shade and a little out of line.
    18 triangles a fruit. paint is any paint, or a kind that is not the name of a paint, like papaya."""
    kind = KINDS.get(NAMES.get(paint, paint))
    paint, size = (kind[4], max(size, kind[1])) if kind and paint not in PAINTS else (paint, size)
    rows, cols = round(d / size), round(w / size)
    i, j = np.meshgrid(np.arange(3 * rows + 1), np.arange(3 * cols + 1), indexing="ij")
    top = ((i % 3 > 0) & (j % 3 > 0))[..., None]
    own = m.dice.normal(0, 1, (rows + 1, cols + 1, 4))[i // 3, j // 3]
    u, v = (i + .3 * np.array((0, -1, 1))[i % 3]) / i.max() * 2 - 1, (j + .3 * np.array((0, -1, 1))[j % 3]) / j.max() * 2 - 1
    p = np.stack([v * w / 2, u * d / 2, .035 * (1 - u ** 4) * (1 - v ** 4)], -1) + top * (own[..., :3] * (.006, .006, .007) + (0, 0, size * .55))
    m.grid("plastic", p, tint=(light(paint) * np.where(top, 1.02 + .13 * own[..., 3:], .4)).reshape(-1, 3))
