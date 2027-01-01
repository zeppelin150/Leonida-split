"""The yard of the wreckers, paved with ballast brick: what the last auction didn't sell, and the box from which it will be tried again on Saturday."""
import numpy as np

from parts import barroom, furniture_light, gardens, household, lamps, marine_more, plants_more, props, signs, signs_more, street
from shop.colour import shade
from shop.solids import beam, box, floor, lathe, rod, sweep

from .lm_churches_wreck_lady import lady
from .lm_churches_wreck_tower import DECK, GREY, boards

SHELL = "#c9c3b4"                                   # crushed shell, as it lies on every yard of the island


def yard(m):
    floor(m, "brickfloor", [(-10, 3.35), (10, 3.35), (10, 8.6), (-10, 8.6)], .04, cut=1.6, tint="#b98f7c")
    floor(m, "sand", [(-10, -8.9), (10, -8.9), (10, 3.35), (-10, 3.35)], .03, cut=2.5, tint=SHELL)
    anchors(m)
    casks(m)
    auction(m)
    lost(m)
    on_the_deck(m)
    behind(m)
    for x in (-5.4, 9.6):
        lamps.lamp_post(m, x, 7.9, .04, high=3.6)
    plants_more.cabbage(m, 5.2, x=-8.9, y=6.4, lean=(-.2, .2)), plants_more.palmetto(m, 1.5, 1.1, x=-8.8, y=6.7, plain=True)
    plants_more.palmetto(m, 1.7, 1.3, x=8.9, y=-4.4, plain=True)


def anchors(m):
    """A great one propped on its stock beside the door, and what is left of its chain."""
    with m.at(-6.7, 5.2, 2.42, turn=168, tip=-16):
        marine_more.anchor(m, 0, 0, 0, 2.5)
    for dx in (-.55, .55):
        beam(m, "dock", (-6.7 + dx, 4.5, .05), (-6.7 + dx * .2, 5.0, 1.9), .12, .12, tint="#8f8778")
    marine_more.chain(m, [(-6.68, 5.15, 2.4), (-6.3, 5.6, 1.1), (-5.9, 5.9, .1), (-5.5, 6.2, .1), (-5.8, 6.6, .1), (-6.4, 6.5, .1)], .11)
    with m.at(-6.7, 6.5, 0, turn=180):
        for x in (-.5, .5):
            box(m, "bare", (x - .04, -.03, -.2), (x + .04, .03, .9), bevel=.005, hide="b", tint=GREY)
        with m.at(0, -.03, .72):
            signs.lettered(m, [("BOWER ANCHOR, 2 TONS", "slab", "chalk", 0, .09, 1.1, .09), ("FOUND HOLDING NOTHING", "slab", "chalk", 0, -.07, 1.1, .08)], 1.25, .4, tint="#4b4338", age=.3, back=True)


def casks(m):
    """Madeira, molasses, and one that nobody has opened because of the noise."""
    for x, y in ((4.95, 4.1), (5.7, 4.05), (5.25, 4.8), (7.75, 2.3), (7.75, -.15), (7.7, .7), (-9.0, 4.2)):           # both doors of the porch stay free
        props.prop(m, "barrel", x, y, .04 if y > 3.3 else .22, turn=m.rnd(0, 360), light=True)
    props.prop(m, "barrel", 5.3, 4.35, .91, turn=40, light=True)
    with m.at(4.3, 5.75, .36, turn=62, tip=90):
        props.prop(m, "barrel", light=True)
    for x, y, t in ((6.75, -.15, 4), (6.7, .6, -8)):
        props.prop(m, "crate_wood", x, y, .22, turn=t, light=True)
    props.prop(m, "crate_chest", 6.75, -.1, .56, turn=4, light=True)
    marine_more.coil(m, 5.0, 2.75, .22, .3, 6, 3, .022)
    with m.at(6.6, 6.4):
        props.prop(m, "cannon", turn=14)


def auction(m):
    """A stage, a desk, a bell, the list, and a stool for whoever is to be sold something."""
    with m.at(2.05, 5.0, .04):
        boards(m, -1.3, -.8, 1.3, .8, .4, "#cdc4b4")
        for x in (-1.25, 1.25):
            box(m, "dock", (x - .044, -.75, -.1), (x + .044, .75, .36), bevel=0, hide="bt")
            box(m, "bare", (x - .06, -.76, .36), (x + .06, -.64, 2.5), bevel=.008, hide="b", tint=GREY)
        m.quads("dark", [[(s * 1.19, y, 0), (-s * 1.19, y, 0), (-s * 1.19, y, .35), (s * 1.19, y, .35)] for s, y in ((1, .7), (-1, .698))], tint="#1d1a17")
        for x in np.arange(-1.28, 1.2, .172):                                                     # upright boards with the dark between them
            box(m, "bare", (x, .71, -.1), (x + .15, .765 + m.rnd(0, .006), .35 - m.rnd(0, .012)), bevel=0, hide="bk", tint=shade("#a99f8c", m.rnd(.8, 1.15)))
        box(m, "dock", (1.33, -.3, -.1), (1.68, .35, .2), bevel=.01, hide="b")
        box(m, "varnish", (-.3, .05, .4), (.3, .45, 1.43), bevel=.012, hide="b", tint="#a8825c")
        with m.at(0, .25, 1.43, tip=-14):
            box(m, "varnish", (-.36, -.26, 0), (.36, .26, .05), bevel=.01, tint="#b8926a")
        with m.at(0, -.63, 2.16, turn=180):
            signs.lettered(m, [("AUCTION SATURDAY", "carved", "chalk", 0, .1, 2.3, .22), ("AS SEEN, AS FOUND, AS WET", "slab", "gold", 0, -.16, 2.0, .1)], 2.62, .6, tint="#a8332a", rim="chalk", age=.25, thick=.05, back=True)
        with m.at(-1.1, -.58, 0, turn=180):
            barroom.bell(m, 0, 1.5, 0, 1.2)
    signs_more.sandwich(m, None, None, x=-.2, y=7.6, turn=186, lines=[("WRECK ASHORE!", "yellow"), ("LOT 14: 200 LEFT BOOTS", "chalk"), ("LOT 15: A PIANO, DAMP", "chalk"), ("no questions, no returns", "sky")])
    furniture_light.bench(m, 3.4, 7.7, .04, 1.5, turn=180, tint="#6f6a5c"), furniture_light.chair(m, 1.6, 6.9, .04, 190, "#8f9a9c", "folding")


def lost(m):
    """Cargo: a chest that turned out to hold buttons, a piano full of sand, and the lady from the bow of the Ana Bolena."""
    with m.at(-.1, 4.4, .04, turn=10):
        props.prop(m, "chest")
        for _ in range(26):
            lathe(m, "brass", [(0, 0), (.028, 0), (.028, .006), (0, .006)], m.rnd(-.55, .6), m.rnd(.32, .75), 0, 6, tint=m.pick(("gold", "gold", "silver", "#c98b4a")))
    barroom.piano(m, -3.95 - .65, 4.05, .04, turn=4, tint="#6f5b48", music=False)
    gardens.tuft(m, "grass", [(-4.5, 4.05, 1.25), (-4.8, 4.0, 1.25)], .25)
    with m.at(3.95, 3.56, 2.05, turn=180):                                                      # bolted to the corner of the front, leaning out as she did at sea
        lady(m)
    for k, (x, y, name) in enumerate(((-9.2, 5.5, "crate_wood"), (-8.5, 5.4, "crate_wood"), (-8.9, 5.4, "crate_wood"))):
        props.prop(m, name, x, y, .04 + .35 * (k == 2), turn=m.rnd(-12, 12), light=True)


def on_the_deck(m):
    """A ship's wheel that steers nothing, a hoist for what comes by water, and somewhere to sit."""
    with m.at(7.2, 2.75, DECK):
        wheel(m)
    furniture_light.chair(m, 6.9, .2, DECK, -70, "#35505c", "deck"), furniture_light.chair(m, 6.8, -1.1, DECK, -100, "#8b2f26", "deck")
    props.prop(m, "barrel", 7.6, -3.6, DECK, light=True), household.coolbox(m, 7.3, -4.5, DECK, 80)
    a, b = np.array([4.55, 3.0, 5.3]), np.array([5.9, 5.2, 6.1])                       # the crane arm over the corner
    beam(m, "bare", a, b, .13, .16, tint=GREY), rod(m, "iron", a + (0, 0, 1.0), b - (.1, .16, .02), .012, 5, tint="#2c2724")
    beam(m, "bare", (4.5, 2.95, DECK), (4.5, 2.95, 6.5), .15, .15, tint=GREY)
    tip = b - (.06, .1, .1)
    rod(m, "rope", tip, tip - (0, 0, 1.1), .012, 5), lathe(m, "iron", [(0, -.1), (.07, -.06), (.07, .06), (0, .1)], *tip[:2], tip[2] - 1.15, 8, tint="#3a322b")
    sweep(m, "iron", [(-.014, -.014), (.014, -.014), (.014, .014), (-.014, .014)], [tip + (.06 * np.sin(t) * 1.3, 0, -1.37 - .08 * np.cos(t)) for t in np.linspace(-2.6, 1.6, 9)], smooth=True, tint="#3a322b")


def wheel(m, r=.55):
    """Eight spokes on a post, a brass hub, and the paint worn off where hands go."""
    box(m, "varnish", (-.13, -.02, 0), (.13, .22, 1.0), bevel=.012, hide="b", tint="#7a5a3c")
    with m.at(0, .3, .98):
        t = np.linspace(0, 2 * np.pi, 21)[:-1]
        for s, w in ((r * .78, .05), (r * .3, .045)):
            sweep(m, "varnish", [(-w / 2, -.02), (w / 2, -.02), (w / 2, .02), (-w / 2, .02)], [(s * np.cos(a), 0, s * np.sin(a)) for a in t], up=(0, 1, 0), closed=True, smooth=True, tint="#8a5f3a")
        for a in np.arange(8) * np.pi / 4:
            way = np.array([np.cos(a), 0, np.sin(a)])
            beam(m, "varnish", way * .05, way * r, .034, .034, up=(0, 1, 0), bevel=0, tint="#8a5f3a")
        rod(m, "brass", (0, -.1, 0), (0, .05, 0), .07, 8)


def behind(m):
    """Traps, a tub, bins: the side that no painter has ever set up an easel for."""
    marine_more.traps(m, 2.6, -8.15, .03, 2, 1, 3, turn=4)
    street.wheelie_bin(m, -1.6, -8.2, .03, turn=176), street.wheelie_bin(m, -2.3, -8.15, .03, turn=184, tint="#6a4a3a", ajar=20)
    for x in (-8.9, -8.2):
        props.prop(m, "drum_rust", x, -8.2, .03, turn=m.rnd(0, 360), light=True)
    with m.at(5.4, -6.9, .03):
        marine_more.coil(m, 0, 0, 0, .35, 5, 3, .025)
    marine_more.anchor(m, 7.2, -6.05, 1.5, .9)
    for x, z, t in ((8.75, .03, 0), (8.8, .38, 9)):
        props.prop(m, "crate_wood", x, 1.2, z, turn=90 + t, light=True)
