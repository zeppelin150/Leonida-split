"""What people plant round a building and what comes up by itself: pots, boxes, baskets, beds, spiky things, weeds, dead leaves and seaweed.

Pots and single plants stand at the frame's origin. What belongs to a wall (weeds, bed, window_box) is drawn in the wall's own frame: x along,
outside is -y, z up. plain=True gives a light form for models with many copies. Bushes, climbers and palms are in plants.py.
"""
import numpy as np

from parts import plants, plants_more
from parts.clinging import fig, moss, orchid, seaweed, weedy  # noqa: F401 (they were drawn here before and are still asked for here)
from parts.names import Names
from parts.plants import UP, _arch, _net, _ring, cards, stalk
from shop import solids
from shop.colour import shade, tint as paint
from shop.mesh import unit


# spiky and leafy plants ---------------------------------------------------------------------------------------

SPIKY = Names("spiky plants", {                                                      # cell, leaves, how wide one is for its length, steepest and flattest rise, droop, fold
    "agave": ("agave", 26, .25, 3.2, .2, .25, .5), "aloe": ("aloe", 20, .17, 3., .35, -.5, .6), "snake": ("sword", 17, .1, 9., 3.2, .12, .35),
    "ti": ("ti", 18, .24, 2.6, .25, .9, .35), "bromeliad": ("ti", 20, .17, 1.8, .35, 1.3, .6), "yucca": ("agave", 34, .09, 4., -.25, .35, .4),
})


def spiky(m, kind="agave", wide=1., trunk=0., plain=False):
    """A rosette of stiff leaves: agave, aloe, snake, ti, bromeliad or yucca, wide metres across, on a bare trunk if wanted.

    270 to 540 triangles, 80 to 160 if plain.
    """
    name, count, slim, steep, flat, droop, fold = SPIKY[kind]
    count = int(count * .6) if plain else count
    if trunk:
        stalk(m, "bark", [(0, 0, -.05), (m.rnd(-.04, .04), m.rnd(-.04, .04), trunk * .6), (0, 0, trunk)], .018 + .03 * wide, .9, 6)
    far = np.linspace(0, 1, count)                                                            # from the newest leaf in the middle to the oldest outside
    a = np.arange(count) * 2.4 + m.dice.normal(0, .12, count)
    out = np.stack([np.cos(a), np.sin(a), np.zeros(count)], -1)
    way = unit(out + UP * (steep * (1 - far) ** 1.5 + flat)[:, None])
    long = wide * .55 * (.62 + .38 * np.sin(np.pi * (far * .75 + .2))) * m.dice.uniform(.9, 1.08, count)
    root = out * (.02 + .05 * far[:, None]) * wide + UP * (trunk + .005)
    cards(m, name, root, way, UP * 1. - out * .9, long * (1.5 if kind == "snake" else 1), wide=long * slim * (1.5 if plain else 1), droop=droop * m.dice.uniform(.5, 1.5, count), fold=fold,
          rows=2 if plain else 4, tone=.78 + .22 * far, rise=(.5, 1), centre=(0, 0, trunk - wide * .3), bent=.25)


def fern(m, wide=.9, fronds=46, plain=False):
    """A sword fern: young fronds standing up in the middle, old ones arching over all round and hanging. About 460 triangles, 110 if plain."""
    count = int(fronds * .4) if plain else fronds
    out, far = _ring(m, count, .6), m.dice.permutation(count) / count
    long = wide * (.5 + .22 * far) * m.dice.uniform(.8, 1.1, count)
    cards(m, "fern", out * (.01 + .03 * far[:, None]), out + UP * (3.4 - 2.9 * far)[:, None], UP - out * .3, long, wide=long * (.5 if plain else .36),
          droop=1. + far * 1.1, rows=3 if plain else 5, tone=.68 + .32 * far, rise=(.5, 1), centre=(0, 0, -wide * .3), bent=.4)


def leafy(m, name="monstera", high=.7, leaves=12, size=.38, spread=1., plain=False, wall=None):
    """Big leaves, each on its own stalk out of one foot: monstera, heart (elephant's ear), striped (calathea) or round. wall: the way to a wall it stands at, as
    (x, y), or to both in a corner; no leaf grows there, and they all look away from it. 30 triangles a leaf, 20 if plain."""
    for way in _ring(m, leaves) if wall is None else _free(_ring(m, leaves), wall):
        long = size * m.rnd(.72, 1.1)
        p, head, top = _arch((0, 0, 0), unit(way * spread + UP * m.rnd(.9, 2.8)), high * m.rnd(.55, 1.), m.rnd(.2, .7), 3 if plain else 4)
        stalk(m, "stem", p, .006 + .006 * high, .6, 3, .8)
        lean = unit(way - UP * m.rnd(-.2, 1.1))                                                # the tips hang and the faces look outwards
        cards(m, name, [p[-1] - lean * long * .08], [lean], [UP + way], [long], droop=m.rnd(.2, .8), fold=-.22,
              rows=2 if plain else 3, tone=m.rnd(.72, 1), rise=(.85, 1), centre=(0, 0, 0), bent=.3)


def _free(ways, wall):
    """Ways round the compass, those that lead into a wall thrown back from it, and a little further out."""
    for w in np.reshape(wall, (-1, 2)):
        w = unit(np.array([*w, 0.]))
        into = ways @ w
        ways = unit(ways - w * (into + np.abs(into) * .8 + .25)[:, None])
    return ways


HEADS = {"geranium": ("redhead", .15, .55, .54), "periwinkle": ("pinwheel", .055, .15, 1.)}   # cell, radius, depth, and how much of the picture to keep


def tuft(m, name="grass", spots=((0, 0, 0),), size=.3, ways=4, lean=.45, wall=False, both=False, heads=None, low=True):
    """Low plants of one cell on many spots at once: each is ways cards standing round its foot and leaning outwards. wall keeps them on the -y side.

    grass, tuft, straw, weed, dock, arrow, geranium, oats and reeds are whole plants in the picture. 4 triangles a card, 8 with both, which bends it.
    heads, for geranium and periwinkle: round flowers of their own, 6 triangles each, where the painted ones would go flat; if not told, as both.
    low: they take the light as the ground does they stand on, or they would be black on a lawn whose sun is behind them; False for what stands high and
    round. Grass stays darker than a lawn in full sun: there, blades() has its colour.
    """
    spots = np.asarray(spots, float).reshape(-1, 3)
    count, stiff = len(spots), not both and not wall                                          # two flat cards back to back cost as much as one that bends
    size = np.repeat(np.broadcast_to(size, count), ways) * m.dice.uniform(.75, 1.15, count * ways)
    turn = np.tile(np.arange(ways) / ways, count)
    a = (turn * np.pi * .9 - np.pi * .95 if wall else turn * 2 * np.pi) + np.repeat(m.dice.uniform(0, 0 if wall else 6.3, count), ways) + m.dice.normal(0, .25, count * ways)
    out = np.stack([np.cos(a), np.sin(a), np.zeros(len(a))], -1)
    foot = np.repeat(spots, ways, 0)
    lean = lean * m.dice.uniform(.3, 1.5, len(a))[:, None]
    head, r, deep, keep = HEADS.get(name if (both if heads is None else heads) else "", ("", 0, 0, 1.))
    below, bent, dark = (3, .8, .62) if low else (size[:, None] * .5, .6, .42)
    cards(m, name, foot + out * size[:, None] * .05 - UP * .01, UP + out * lean, out, size * keep, droop=m.dice.uniform(-.05, .5, len(a)), rows=2 - stiff,
          tone=m.dice.uniform(.8, 1, len(a)), rise=(dark, 1.), centre=foot - UP * below, bent=bent, part=(0, keep), both=both or stiff)
    if head:
        up = UP * (.9 - .7 * m.dice.random(len(a))[:, None]) + out * .8
        plants.blooms(m, head, foot + unit(UP + out * .45) * size[:, None] * m.dice.uniform(.64, .84, (len(a), 1)), up, r * size, deep)


def reeds(m, wide=1.5, deep=.6, high=1.6, kind="reeds", plain=False):
    """A stand of reeds, or sea oats with kind "oats", along x about the origin. About 210 triangles a square metre, 35 if plain."""
    count = max(3, int(wide * deep * (5 if plain else 9)))
    spots = np.stack([m.dice.uniform(-.5, .5, count) * wide, m.dice.uniform(-.5, .5, count) * deep, np.zeros(count)], -1)
    tuft(m, kind, spots, high * m.dice.uniform(.7, 1, count), 2 if plain else 3, .16, both=not plain, low=False)


def blades(m, spots, size=.15, each=10, tint="white", dry=.18, on=None):
    """Bunches of single blades on a lawn in the sun, in its own stuff "mown" and lit as it is: cards of grass stay too dark beside it. 2 triangles a blade.
    spots: x and y of each bunch, and z if the ground isn't level, or on: its height as a function of x and y, for whole arrays. tint: the lawn's paint.
    dry: how many of the blades have gone yellow."""
    spots, z, up = _land(on, spots)
    n = len(spots) * each
    a, lean = m.dice.uniform(0, 2 * np.pi, n), m.dice.uniform(.15, .95, (n, 1))
    out, side = np.stack([np.cos(a), np.sin(a), 0 * a], -1), np.stack([-np.sin(a), np.cos(a), 0 * a], -1) * .014
    root, up = np.repeat(np.column_stack([spots, z - .015]), each, 0) + out * m.dice.uniform(.01, .07, (n, 1)), np.repeat(up, each, 0)
    long = size * np.repeat(m.dice.uniform(.6, 1.35, len(spots)), each)[:, None] * m.dice.uniform(.6, 1.1, (n, 1))
    p = np.stack([root - side, root + side, root + unit(up + out * lean) * long], 1)
    flat = unit(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]))
    old, light = m.dice.random((n, 1)) < dry, m.dice.uniform(.62, 1., (n, 1))
    tone = np.repeat(np.where(old, paint("#d6c684"), paint(tint)) * light, 3, 0)
    for turned, flat in (((0, 1, 2), flat), ((1, 0, 2), -flat)):
        lit = unit(up - flat * np.minimum((up * flat).sum(1, keepdims=True) - .12, 0))         # as near to the ground's own light as the side it looks to allows
        m.put("mown", p.reshape(-1, 3), np.arange(n)[:, None] * 3 + np.array(turned), np.repeat(lit, 3, 0), tint=tone)


def _land(on, spots):
    """Spots on the ground as x and y, how high it is there and which way it looks. on: its height as a function of x and y, or None if the spots know it or it is level."""
    q = np.asarray(spots, float)
    q, z = q[:, :2], q[:, 2] if q.shape[1] > 2 else 0 * q[:, 0]
    if on is None:
        return q, z, np.tile(UP, (len(q), 1))
    high = lambda dx=0, dy=0: np.broadcast_to(on(q[:, 0] + dx, q[:, 1] + dy), len(q))
    return q, high(), unit(np.stack([high(-.05) - high(.05), high(0, -.05) - high(0, .05), np.full(len(q), .1)], -1))


# pots ---------------------------------------------------------------------------------------------------------

POTS = Names("pots", {                                                       # stuff, tints to pick from, and the shape: radius and height, for one as wide and as high as 1
    "clay": ("smooth", "terracotta clay", ((.34, 0), (.45, .76), (.5, .77), (.51, .99), (.46, 1.), (.43, .9))),
    "glazed": ("gloss", "teal royal mustard bottle oxblood", ((.27, 0), (.29, .04), (.44, .36), (.48, .62), (.43, .86), (.46, .95), (.45, 1.), (.4, .9))),
    "bowl": ("concrete", "bone chalk", ((.22, 0), (.24, .1), (.42, .5), (.5, .9), (.5, 1.), (.44, .99), (.41, .8))),
    "concrete": ("concrete", "silver white grey", ((.42, 0), (.47, .94), (.455, 1.), (.395, 1.), (.38, .88))),
    "tin": ("zinc", "clean", ((.455, 0), (.47, .012), (.455, .03), (.455, .95), (.475, .97), (.46, 1.), (.44, .9))),
    "bucket": ("plastic", "white", ((.38, 0), (.46, .9), (.49, .91), (.49, 1.), (.45, 1.), (.43, .86))),
    "barrel": ("dark", "tan", ((.42, 0), (.47, .5), (.48, 1.), (.43, 1.), (.42, .88))),
    "tyre": ("rubber", "charcoal charcoal white aqua coral", ((.33, .06), (.36, 0), (.44, 0), (.5, .22), (.5, .78), (.44, 1.), (.36, 1.), (.32, .9), (.31, .7))),
    "brick": ("oldbrick", "#ffd9c6 white", ((.5, 0), (.5, 1.), (.38, 1.), (.38, .84))),                # a round bed for a palm
})
RUBBER = {"charcoal": "rubber", "black": "rubber"}              # a tyre of any other colour has been painted
NATURAL = {"clay": (.34, .3), "glazed": (.42, .46), "bowl": (.6, .32), "concrete": (.42, .42), "tin": (.2, .22), "bucket": (.3, .34), "barrel": (.62, .42), "tyre": (.62, .2), "brick": (1., .34)}


def pot(m, kind="clay", wide=None, high=None, tint=None, plain=False):
    """A pot with its soil, standing on the ground; POTS has the kinds. Returns how high its soil is and how wide. 130 to 250 triangles, 90 if plain."""
    stuff, paints, shape = POTS[kind]
    tint, seg, first = tint or m.pick(paints.split()), 7 if plain else 14, m.rnd(0, 90)
    size = np.array([wide or NATURAL[kind][0], high or NATURAL[kind][1]])
    outline = np.array(shape) * size
    if kind == "barrel":
        _staves(m, stuff, outline, seg, first, tint)
    else:
        solids.lathe(m, {"rubber": RUBBER.get(tint, "plastic")}.get(stuff, stuff), outline, seg=seg, limit=50, first=first, tint=tint, vary=.08)
    inner, top = outline[-1]
    solids.lathe(m, "soil", [(inner * 1.02, top + .003), (0, top + .02 * size[0])], seg=seg, first=first, tint="#a89a86")
    if not plain and kind in DRESS:
        DRESS[kind](m, *size, tint, first)
    return top, inner * 2


def _staves(m, stuff, outline, seg, first, tint):
    """The staves of half a barrel: the grain runs up them and each has its own tone."""
    a = np.radians(first) + np.linspace(0, 2 * np.pi, seg + 1)
    ring = np.stack([np.cos(a), np.sin(a)], -1)
    for k in range(seg):
        p = np.stack([np.column_stack([ring[[k, k + 1]] * r, [z, z]]) for r, z in outline])
        uv = np.stack([np.repeat(outline[:, 1:], 2, 1), np.repeat([[0, .11]], len(outline), 0)], -1) + m.dice.uniform(0, 5, 2)
        m.grid(stuff, p, uv=uv, tint=tint, vary=.16)


def _saucer(m, wide, high, tint, first):
    """The dish under a clay pot."""
    solids.lathe(m, "smooth", [(.4 * wide, .002), (.52 * wide, .03), (.49 * wide, .033), (.335 * wide, .012)], seg=14, limit=50, tint=shade(tint, .8))


def _hoops(m, wide, high, tint, first):
    """The rusty hoops of a barrel, cornered as its staves are, or these would come through them."""
    for low in (.1, .76):
        hoop = [(np.interp(z, (0, .5, 1), (.42, .47, .48)) * wide + .004, z * high) for z in (low, low + .1)]
        solids.lathe(m, "rust", hoop + [(hoop[1][0] - .02, hoop[1][1])], seg=14, first=first)


def _label(paints, foot, head):
    """What a tin or a bucket still has on: a band of its old colour, foot and head wide at its two edges, and a wire handle hanging down. The band has the
    corners of its pot and turns in to it at the top, or one sees between the two."""
    def draw(m, wide, high, tint, first):
        solids.lathe(m, "gloss", [(foot * wide, .22 * high), (head * wide, .72 * high), (head * wide - .006, .72 * high + .001)], seg=14, first=first, tint=m.pick(paints.split()))
        a, drop, t = m.rnd(0, 6.3), m.rnd(.3, .75), np.linspace(0, np.pi, 7)[:, None]
        side = np.array([np.cos(a), np.sin(a), 0]) * wide * .47
        solids.tube(m, "steel", side * np.cos(t) + np.cross(UP, side) * np.sin(t) * (1 + .1 * drop) + UP * high * (.93 - drop * np.sin(t)), .003, 3, end="none")
    return draw


DRESS = {"clay": _saucer, "barrel": _hoops, "tin": _label("teal coral yellow royal white aqua", .462, .462), "bucket": _label("teal royal orange", .406, .451)}


# what grows in a pot: how to draw it for a pot so wide, and the pots that suit it
POTTED = Names("plants for pots", {
    "geranium": (lambda m, w, p: tuft(m, "geranium", _in_pot(m, w, 2 if p else 4), w * 1.15, 3 if p else 4, .6, both=not p), "clay tin glazed"),
    "snake": (lambda m, w, p: spiky(m, "snake", w * 2.3, plain=p), "glazed concrete tin clay"),
    "aloe": (lambda m, w, p: spiky(m, "aloe", w * 1.9, plain=p), "clay tin bowl"),
    "agave": (lambda m, w, p: spiky(m, "agave", w * 2.1, plain=p), "concrete bowl glazed"),
    "bromeliad": (lambda m, w, p: spiky(m, "bromeliad", w * 2., plain=p), "clay glazed tin"),
    "ti": (lambda m, w, p: spiky(m, "ti", w * 2.1, w * .9, plain=p), "glazed clay bucket"),
    "yucca": (lambda m, w, p: spiky(m, "yucca", w * 2.2, w * 1.6, plain=p), "concrete barrel glazed"),
    "fern": (lambda m, w, p: fern(m, w * 2.4, plain=p), "clay glazed concrete"),
    "monstera": (lambda m, w, p: leafy(m, "monstera", w * 2., 6 if p else 9, w * 1.05, 1., p), "glazed concrete clay"),
    "elephant": (lambda m, w, p: leafy(m, "heart", w * 1.8, 6 if p else 10, w, .9, p), "glazed barrel bucket"),
    "calathea": (lambda m, w, p: leafy(m, "striped", w * 1.1, 6 if p else 11, w * .9, 1.1, p), "glazed clay"),
    "arrow": (lambda m, w, p: tuft(m, "arrow", _in_pot(m, w, 2), w * 1.25, 3 if p else 5, .6, both=not p), "clay tin bucket"),
    "grass": (lambda m, w, p: tuft(m, "grass", _in_pot(m, w, 2), w * 1.7, 3 if p else 5, .4, both=not p), "concrete glazed"),
    "croton": (lambda m, w, p: plants.bush(m, "croton", w * 2., w * 2.1, plain=p), "clay concrete bucket barrel"),
    "hibiscus": (lambda m, w, p: plants.bush(m, "hibiscus", w * 2., w * 2.3, plain=p), "barrel glazed clay"),
    "bougainvillea": (lambda m, w, p: plants.bush(m, m.pick(("magenta", "orange", "pink", "white")), w * 2.1, w * 2.2, plain=p), "clay barrel"),
    "ixora": (lambda m, w, p: plants.bush(m, "ixora", w * 1.8, w * 1.6, plain=p), "clay concrete"),
    "periwinkle": (lambda m, w, p: tuft(m, "periwinkle", _in_pot(m, w, 3), w * 1., 3 if p else 4, .75, both=not p), "tyre bowl tin"),
    "areca": (lambda m, w, p: plants.areca(m, w * 4., 3, p), "glazed concrete barrel"),
    "palmetto": (lambda m, w, p: plants.fanpalm(m, w * 2.6, 11, plain=p), "clay glazed concrete barrel"),
    "orchid": (lambda m, w, p: orchid(m, .55 + w, stems=1 if p else m.pick((1, 2, 2)), plain=p), "clay tin"),
    "palm": (lambda m, w, p: plants_more.palm(m, w * 3.2, (w * .14, w * .05), 12, min(1.6, w * 2.), .05 + .02 * w, 0, 0, plain=p), "brick barrel concrete"),          # a young one
})


def _in_pot(m, wide, count):
    return [(*(m.dice.normal(0, .13, 2) * wide), 0.) for _ in range(count)]


def potted(m, plant="geranium", kind=None, wide=None, high=None, tint=None, plain=False):
    """A plant in a pot; POTTED has the plants and the pots that suit each, POTS the pots. 200 to 700 triangles, a third of that if plain.

    Small bushes take 560 to 960, a palmetto 850, a young palm 1,000 and an areca 1,200.
    """
    draw, suits = POTTED[plant]
    top, across = pot(m, kind or m.pick(suits.split()), wide, high, tint, plain)
    with m.at(0, 0, top, turn=m.rnd(0, 360)):
        draw(m, max(across, .16), plain)


def window_box(m, w=1., flowers="geranium", tint="teal", trail="ivy", plain=False, back=False):
    """A planted box under a window, in the wall's frame: x about the middle, its rim at z = 0, standing out from y = 0. About 410 triangles, 170 if plain.
    back closes it on the wall's side, for one that hangs on a rail and is seen from the porch."""
    deep, high, thick, a, b = .19, .17, .018, -w / 2, w / 2
    wall, far = ("", -thick) if back else ("f", -.002)
    solids.box(m, "paint", (a, -deep, -high), (b, -deep + thick, 0), bevel=.004, tint=tint)
    for x in (a, b - thick):
        solids.box(m, "paint", (x, -deep + thick, -high), (x + thick, 0, 0), hide=wall, bevel=0, tint=tint)
    solids.box(m, "paint", (a + thick, -deep + thick, -high), (b - thick, 0, -high + thick), hide="lr" + wall, bevel=0, tint=tint)
    if back:
        solids.box(m, "paint", (a + thick, -thick, -high + thick), (b - thick, 0, 0), hide="lrb", bevel=0, tint=tint)
    solids.floor(m, "soil", [(a + thick, -deep + thick), (b - thick, -deep + thick), (b - thick, far), (a + thick, far)], -.03)
    if not plain:
        for x in (a + .14 * w, b - .14 * w):
            solids.beam(m, "iron", (x, -.006, -high - .16), (x, -deep * .86, -high - .008), .016, .01)
    count = max(2, int(w / .2))
    x = a + w * (np.arange(count) + .5) / count + m.dice.normal(0, .02, count)
    tuft(m, flowers, np.stack([x, np.full(count, -deep * .45), np.full(count, -.035)], -1), .3, 3 if plain else 4, .6, wall=True, heads=not plain)
    if trail:
        count = int(w * (6 if plain else 13))
        x = m.dice.uniform(a + .05, b - .05, count)
        over = np.stack([m.dice.normal(0, .4, count), np.full(count, -1.), m.dice.uniform(-.1, .5, count)], -1)
        cards(m, trail, np.stack([x, x * 0 - deep * .8, x * 0 - .03], -1), over, (0, -.5, 1.), m.dice.uniform(.22, .42, count), droop=m.dice.uniform(1.3, 2.3, count), rows=3,
              tone=m.dice.uniform(.75, 1, count), centre=np.stack([x, x * 0 + .1, x * 0 - .1], -1), bent=.4)


def hanging_basket(m, x=0., y=0., z=2.3, plant="fern", size=.34, drop=.45, plain=False):
    """A basket of moss on three wires, hung from a hook at x, y, z. plant: fern, periwinkle, geranium, ivy or orchid. 410 to 590 triangles, 200 if plain."""
    rim = z - drop
    bowl, seg = [(0, -size * .5), (size * .3, -size * .42), (size * .46, -size * .2), (size * .5, 0), (size * .46, -.01)], 8 if plain else 12
    solids.lathe(m, "thatch", bowl, x, y, rim, seg, limit=80, tint="#8a7a52")
    solids.lathe(m, "soil", [(size * .47, -.012), (0, 0)], x, y, rim, seg, tint="#a89a86")
    for way in _ring(m, 3, 0):
        solids.tube(m, "steel", [np.array([x, y, z]), np.array([x, y, rim]) + way * size * .5], .002, 3, end="none")
    with m.at(x, y, rim - .03):
        if plant in ("fern", "orchid"):
            return fern(m, size * 2.5, plain=plain) if plant == "fern" else orchid(m, size * 2.2, stems=1, plain=plain)
        tuft(m, plant, _in_pot(m, size, 2), size * .95, 3 if plain else 4, .8, both=not plain)
        count = 6 if plain else 14
        out = _ring(m, count, .5)
        cards(m, "vine" if plant != "ivy" else "ivy", out * size * .38, out + UP * .3, UP + out * .4, size * m.dice.uniform(.9, 1.7, count), wide=size * .8,
              droop=m.dice.uniform(1.5, 2.4, count), rows=4, both=not plain, tone=m.dice.uniform(.75, 1, count), centre=(0, 0, -.1), bent=.4)


# beds ---------------------------------------------------------------------------------------------------------

def bed(m, long=3., deep=.8, edge="stones", back=("croton", "hibiscus", "ixora"), front=("periwinkle", "grass", "aloe"), high=.9, ends="lr", plain=False):
    """A flower bed at the foot of a wall, in the wall's frame: x from 0 to long, standing out to y = -deep.

    edge: stones, brick, scallop (cast concrete), timber or none; ends says which of l and r have one too. back lists the bushes along the wall
    (see plants.BUSHES), front the low ones: bush kinds, spiky kinds, or cells that tuft can stand up. About 1,800 triangles a metre, 500 if plain.
    """
    xs, ys = np.linspace(0, long, max(3, int(long / .6) + 1)), np.array([0, -.35, -.75, -1.]) * deep
    lift = np.array([.05, .11, .09, .02])
    p = np.array([[(x, y, z + m.rnd(-.012, .012)) for x in xs] for y, z in zip(ys, lift)])
    m.grid("soil", p[::-1], uv=p[::-1][..., :2] + 3.7, tint="#9a8a74")
    _edging(m, edge, long, deep, ends, plain)
    for names, y, size, step in ((back, -.38, high, .86), (front, -.8, high * .42, .42)):
        count, first = max(1, int(round(long / (step * max(size, .36) * 1.15)))) if names else 0, int(m.rnd(0, 60))
        for k in range(count):
            x = long * (k + .5) / count + m.rnd(-.06, .06)
            with m.at(float(np.clip(x, size * .4, max(size * .4, long - size * .4))), y * deep + m.rnd(-.04, .04), .07, turn=m.rnd(0, 360) * (names is front)):
                _grow(m, names[(first + k) % len(names)], size * m.rnd(.78, 1.12), plain, names is back)    # in turn, as a gardener would


def _grow(m, name, size, plain=False, against=False):
    """One plant in a bed, whatever list it comes from. against: a wall stands right behind it."""
    if name in plants.BUSHES and name != "periwinkle":
        return plants.bush(m, name, size * 1.35, size, against=against, plain=plain)
    if name in SPIKY:
        return spiky(m, name, size * 1.3, plain=plain)
    if name == "fern":
        return fern(m, size * 1.5, plain=plain)
    tuft(m, name, [(0, 0, 0), (size * .4, m.rnd(-.1, .1), 0)], size * .85, 3 if plain else 4, .6, both=not plain)


def _edging(m, kind, long, deep, ends, plain):
    """A row of something that keeps the soil in, along the front of a bed and down its ends."""
    for a, b in [((0, -deep), (long, -deep))] + [((x, 0), (x, -deep)) for side, x in (("l", 0), ("r", long)) if side in ends]:
        kerb(m, kind, a, b, plain)


def kerb(m, kind, a, b, plain=False):
    """An edge for a bed on the floor from a to b: stones, brick, scallop (cast concrete) or timber. 160 triangles a metre in stones, 27 if plain."""
    a, b = np.array([*a[:2], 0.]), np.array([*b[:2], 0.])
    far = float(np.linalg.norm(b - a))
    if kind == "timber":
        solids.beam(m, "dock", a + UP * .06, b + UP * .06, .09, .15, bevel=.008)
    elif kind in ("stones", "brick"):
        _set_stones(m, kind, a, b, far, plain)
    elif kind == "scallop":
        _scallops(m, a, b, far)


def _set_stones(m, kind, a, b, far, plain):
    """Round stones, or bricks leaning on each other, from a to b."""
    step = {"stones": .19, "brick": .105}[kind] * (1.6 if plain else 1)
    for k in range(int(far / step)):
        q = a + (b - a) * (k + .5) * step / far
        if kind == "stones":
            stone(m, q + (m.rnd(-.02, .02), m.rnd(-.02, .02), .045), step * m.rnd(.5, .68), plain=plain)
            continue
        with m.at(*q, turn=np.degrees(np.arctan2(*(b - a)[:2][::-1])), tip=0):
            solids.beam(m, "brick", (-.06, 0, -.03), (.05, 0, .12), .1, .06, bevel=.003, tint=m.pick(("#f0e2d6", "#ddc9ba", "#cbb4a6")), vary=.12)


def _scallops(m, a, b, far):
    """Cast concrete edging with a wavy top, in pieces that no longer stand quite straight."""
    count = max(1, int(round(far / .6)))
    w = far / count
    top = [(w * t, .13 + .035 * abs(np.sin(3 * np.pi * t))) for t in np.linspace(1, 0, 19)]
    for k in range(count):
        q = a + (b - a) * k / count
        with m.at(*q, turn=np.degrees(np.arctan2(*(b - a)[:2][::-1])) + m.rnd(-1.5, 1.5), tip=m.rnd(-5, 5), lean=m.rnd(-1.5, 1.5)):
            solids.plate(m, "concrete", [(.004, -.06), (w - .004, -.06)] + [(min(max(x, .004), w - .004), z) for x, z in top], .05, y=-.025, tint=m.pick(("white", "chalk", "silver")))


def stone(m, at, r, stuff="coral", tint="bone", plain=False):
    """A lump of rock about r in radius, no two alike. 30 triangles, 12 if plain."""
    rows, seg = (3, 4) if plain else (5, 5)
    a, b = np.meshgrid(np.linspace(0, 2 * np.pi, seg + 1), np.linspace(-np.pi / 2, np.pi / 2, rows))
    far, turn = m.dice.uniform(.72, 1.12, a.shape), m.rnd(0, 6.3)
    shape, slip = np.array([m.rnd(.85, 1.25), m.rnd(.8, 1.1), m.rnd(.62, .85)]) * r, m.rnd(0, 5)
    if plain:
        return _lump(m, stuff, np.asarray(at, float), far, turn, shape, slip, tint)
    far[:, -1], far[0], far[-1] = far[:, 0], far[0, 0], far[-1, 0]
    d = np.stack([np.cos(b) * np.cos(a + turn), np.cos(b) * np.sin(a + turn), np.sin(b)], -1)
    p, t = (np.asarray(at, float) + d * far[..., None] * shape).reshape(-1, 3), _net(rows - 1, seg + 1, 1)
    t = t[np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) > 1e-9]     # at the poles half of them have no size
    m.put(stuff, p, t, unit(d / shape), np.stack([a * r, b * r], -1) + slip, tint=tint, vary=.1)


def _lump(m, stuff, at, far, turn, shape, slip, tint):
    """A stone of four corners below and four above, turned by half a side: a double pyramid is four triangles less and looks like a spike. Its foot is never
    quite level, or those of two that touch would lie in one plane."""
    a = turn + np.arange(4) * np.pi / 2 + (far[2, :4] - .92) * 1.5
    ring = lambda a, wide, z: at + shape * np.stack([np.cos(a) * wide, np.sin(a) * wide, np.broadcast_to(z, 4)], -1)
    p = np.concatenate([ring(a, far[1, :4], far[1, :4] * .25 - .83), ring(a + np.pi / 4, far[0, :4] * .74, .2 + .48 * far[2, :4])])
    t = np.array([(2, 1, 0), (3, 2, 0), (4, 5, 6), (4, 6, 7)] + [f for k in range(4) for n in [(k + 1) % 4] for f in ((k, n, k + 4), (n, n + 4, k + 4))])
    q = p[t]
    flat, along = unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]))[:, None], unit(q[:, 1] - q[:, 0])[:, None]
    uv = np.stack([(q * along).sum(-1), (q * np.cross(flat, along)).sum(-1)], -1) + slip
    m.put(stuff, q, np.arange(36).reshape(-1, 3), unit(flat + .8 * unit((q - at) / shape)), uv, tint=tint, vary=.1)


# what comes up by itself --------------------------------------------------------------------------------------

WILD = {"weed": (.3, .26), "tuft": (.26, .2), "dock": (.12, .3), "grass": (.14, .3), "straw": (.1, .26), "fern": (.08, .3)}   # how common and how big


def weeds(m, long=3., much=.5, kinds=None, size=1., plain=False):
    """Weeds along a wall's foot, in its frame: x from 0 to long, just outside y = 0. They come in bunches. much runs from 0 to 1.

    About 90 triangles a metre at much = .5, 35 if plain.
    """
    count = int(long * much * (8 if plain else 14)) + 1
    wave, first = m.rnd(1.6, 2.6), m.rnd(0, 6)
    x = m.dice.uniform(0, long, count * 3)
    x = x[np.argsort(-np.sin(x * wave + first) - .6 * np.sin(x * wave * 2.7 + first) + m.dice.normal(0, .8, len(x)))[:count]]
    names = kinds or list(WILD)
    odds = np.array([WILD.get(n, (.2, .25))[0] for n in names])
    which = m.dice.choice(len(names), count, p=odds / odds.sum())
    for k, name in enumerate(names):
        mine = x[which == k]
        if len(mine):
            big = WILD.get(name, (.2, .25))[1] * size * m.dice.uniform(.45, 1.2, len(mine))
            tuft(m, name, np.stack([mine, -.02 - m.dice.random(len(mine)) ** 2 * .12, mine * 0], -1), big, 2 if plain else 3, .5, wall=True)


def cracks(m, x0=-1.5, y0=-1.5, x1=1.5, y1=1.5, slab=.9, much=.5, lines=None, plain=False):
    """Grass and weeds in the joints of paving, lying in the floor at z = 0: between slabs of that size, or along lines given as pairs of points.

    About 120 triangles a square metre at much = .5, 40 if plain.
    """
    for a, b in np.asarray(joints(x0, y0, x1, y1, slab) if lines is None else lines, float):
        count = int(np.linalg.norm(b - a) * much * (5 if plain else 11) * m.rnd(.4, 1.6))
        t = np.clip(m.dice.normal(m.rnd(.1, .9), .3, count), 0, 1)[:, None]
        spots, flat = np.column_stack([a + (b - a) * t, np.zeros(count)]), m.dice.random(count) < .3
        for name, mine, big in (("tuft", ~flat, .14), ("weed", flat, .13)):
            if mine.any():
                tuft(m, name, spots[mine], big * m.dice.uniform(.5, 1.3, mine.sum()), 2 if plain else 3, .8)


def joints(x0, y0, x1, y1, slab):
    """The lines between square slabs over a floor, as pairs of points."""
    return [((x, y0), (x, y1)) for x in np.arange(x0 + slab, x1 - .05, slab)] + [((x0, y), (x1, y)) for y in np.arange(y0 + slab, y1 - .05, slab)]


def litter(m, x0=-1., y0=-1., x1=1., y1=1., much=.5, kinds="fallen fallen needles beech oak rust", heaped=None, plain=False, on=None):
    """Dead leaves lying on the floor at z = 0: a yard, a step, or a roof if the frame is turned to its slope.

    heaped names the side the wind has swept them to: l, r, f (towards +y) or b. petals is one of the kinds. on: for ground that isn't level, its height as
    a function of x and y, for whole arrays. About 30 triangles a square metre at much = .5, 12 if plain.
    """
    names, size = np.array(kinds.split()), np.array([x1 - x0, y1 - y0])
    count = max(3, int(size.prod() * much * (12 if plain else 30)))
    at = m.dice.random((count, 2))
    if heaped:
        axis, far = {"l": (0, 0), "r": (0, 1), "b": (1, 0), "f": (1, 1)}[heaped]
        at[:, axis] = np.abs(far - at[:, axis] ** 3)
    which = m.dice.choice(names, count)
    for name in sorted(set(kinds.split())):
        if (which == name).any():
            _lie(m, name, at[which == name] * size + (x0, y0), on)


def _lie(m, name, spots, on=None):
    """Leaves of one cell flat on the floor at these spots. Single ones curl up; fallen, needles and petals are cards of many and lie close."""
    count, many = len(spots), name in ("fallen", "needles", "petals")
    a, size = m.dice.uniform(0, 6.3, count), (.25 if many else .09) * m.dice.uniform(.7, 1.2, count)
    curl = m.dice.normal(0, .1, (count, 1)) * (not many)
    layer = m.dice.integers(0, 5, count)
    for k in range(1, count * many):          # two in one layer that cover one another would flicker
        taken = layer[:k][np.hypot(*(spots[:k] - spots[k]).T) < (size[:k] + size[k]) * .62]
        layer[k] = next((j for j in (layer[k] + np.arange(7)) % 7 if j not in taken), layer[k])
    high = .004 + dict(needles=.0017, petals=.0017).get(name, 0) + .0035 * layer + size * .1 * (not many)
    _, z, up = _land(on, spots)
    way = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    way = way - up * (way * up).sum(1, keepdims=True) + up * curl
    root = np.column_stack([spots, z]) + up * high[:, None] - way * size[:, None] / 2
    cards(m, name, root, way, up + m.dice.normal(0, .01 if many else .1, (count, 3)), size, droop=-m.dice.uniform(0, .4, count) * (not many), tone=m.dice.uniform(.75, 1, count))
