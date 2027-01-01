"""SKY JUICE: a lime-green bar behind a thatched shelter, where the music comes from. Coconuts, condensed milk and gin; the sign is a cloud in neon."""
import numpy as np

from parts import plants, props, rooftop, roofs, roofs_more, signs_more, yard_more
from parts.doors import Door
from parts.windows import Window
from shop.letters import flat, grown, inside, lay, moved, shapes, size_of, strokes
from shop.mesh import Model
from shop.solids import beam, box, lathe, plate, rod, tube

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, curve, deck, lean, step, wall

HALF, BACK, LIME, LOUD, TRUNK = 3.72, -2.9, "#a9c52f", "#c33b80", "#d8cdb8"


def draw(m):
    deck(m, -HALF, HALF, BACK, rim=LOUD, age=.6)
    step(m, .1, 1.7, "blocks")
    shell(m)
    front(m)
    lean(m, -HALF, HALF, BACK, 2.46, 2.74, roofs.Style("crimp", tint="#b9b6a4", trim=LOUD, under="white", age=.7, open_=False), over=.22, front=FRONT - .2)
    shelter(m)
    cloud(m)
    on_the_deck(m)
    behind(m)


def shell(m):
    """Lime boards with a magenta foot; a coconut as tall as a man on one side, last month's posters on the other."""
    look = dict(tint=LIME, trim=LOUD, age=.5)
    wall(m, (HALF, BACK), (HALF, FRONT), 2.5, 2.8, **look)
    wall(m, (-HALF, FRONT), (-HALF, BACK), 2.8, 2.5, **look)
    wall(m, (-HALF, BACK), (HALF, BACK), 2.5, things=[(1.5, 1., Window(1.3, .6, "jalousie", trim=LOUD)), (5.6, 0, Door(.86, 2., "flush", LOUD, trim="white"))], **look)
    with m.along((HALF, BACK), (HALF, FRONT)), m.at(2.05, -.0245, FLOOR + .1):
        for k, (paint, letters) in enumerate(shapes(COCONUT)):
            flat(m, "wallpaint", [(paint, moved(letters, size=2.1))], -.0012 * k, fade=.95)
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        signs_more.posted(m, 2.05, 1.5, 3.1, 1.35, 6, pieces=("poster_music", "lost_parrot", "poster_domino", "poster_crab", "poster_regatta", "poster_marlin"), y=-.024)


COCONUT = ("orange/* 50 44 18 50 40 0;"                                                          # the sun behind it
           "green 50 2 24 7 10 28 12 50 30 62 50 64 70 62 88 50 90 28 76 7;olive 50 2 62 4 76 14 84 32 80 50 70 58 70 58 78 40 74 22 64 9;"
           "white 22 55 32 62 50 65 68 62 78 55 68 49 50 47 32 49;cream 29 55 38 59 50 60 62 59 71 55 62 52 50 51 38 52;"
           "red/! 56 54 60 54 74 92 88 95 87 99 71 96;magenta/! 20 78 52 86 50 92 42 97 32 98 23 94 18 86;white/! 36 58 38 58 36 82 34 82;"
           "white/! 26 79 31 81 32 98 28 96;white/! 40 83 45 84 44 96 39 98")


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    hx, dx = HALF - MIDDLE, HALF - DOOR
    w, h = HATCH
    drinks = dict(rows=(kitchen.bottles, kitchen.bottles, kitchen.bottles), stuff="gloss", tint="white", high=1.12)
    u = THING(w, h, kitchen.hatch, back=[(kitchen.shelf, -2.5, -1.25, drinks), (kitchen.fridge, -1.1, -.3, dict(lit=True, tint=LOUD)), (kitchen.chalk, -.1, .7, dict(high=1.05)), (kitchen.fryer, .9, 1.7, dict(baskets=1, high=1.19)), (kitchen.pans, 1.85, 2.5, dict(z=1.))],
              wall="#f0a07a", dado=LOUD, trim="white", top=("gloss", "yellow"), legs="post", leg="white", lamps=(kitchen.pendants(-1.5, 0, 1.5, z=.84, drop=.34, tint="yellow", r=.14),), goods=(_counter,), flap=_blind, high=1.19)
    wall(m, (HALF, FRONT), (-HALF, FRONT), 2.8, things=[(hx, SILL, u), (dx, 0, THING(1.08, 2.04, _beads))], tint=LIME, trim=LOUD, age=.4)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        words = lay("SKY JUICE|CONCH|FRITTERS|SNAPPER|COLD BEER|MUSIC", "marker", fit=(.62, 1.5), lead=1.75, fine=.03)
        edge = [(-.37, -.86), (-.1, -.88), (.35, -.85), (.375, -.2), (.36, .84), (.08, .87), (-.36, .85), (-.38, .1)]
        flat(m, "wallpaint", [("#f4efdc", [[np.array(edge) + (7.02, 1.62)]])], -.0245, fade=.96)         # a white patch, for those across the alley
        flat(m, "paint", [(LOUD, moved(words, 7.02, 1.62))], -.0257)


def _beads(m, w, h):
    """No door, only beads, and the dark behind them."""
    for s in (-1, 1):
        beam(m, "gloss", (s * (w / 2 + .04), -.02, 0), (s * (w / 2 + .04), -.02, h + .1), .1, .04, up=(0, -1, 0), bevel=.005, tint="white")
    beam(m, "gloss", (-w / 2 - .1, -.022, h + .05), (w / 2 + .1, -.022, h + .05), .11, .044, up=(0, -1, 0), bevel=.005, tint="white")
    half, d = w / 2, .9
    m.quads("concrete", [[(-half, 0, 0), (half, 0, 0), (half, d, 0), (-half, d, 0)]], tint="grey")
    sides = [[(-half, d, 0), (half, d, 0), (half, d, h), (-half, d, h)], [(-half, 0, 0), (-half, d, 0), (-half, d, h), (-half, 0, h)], [(half, d, 0), (half, 0, 0), (half, 0, h), (half, d, h)], [(-half, 0, h), (-half, d, h), (half, d, h), (half, 0, h)]]
    m.quads("smooth", sides, tint="#6d2347")
    _strings(m, half, h)


def _strings(m, half, top, paints=("red", "yellow", "turquoise", "white")):
    """Beads on strings, most of them hooked back to one side by whoever came through last with both hands full."""
    for k, x in enumerate(np.arange(-half + .035, half, .068)):
        slip, foot, n = m.rnd(-.02, .02), top - m.rnd(1.84, 1.95), 9
        line = [(x, top), (x + slip, foot)]
        if x > -half * .45:
            line = [(x, top), (x * .78 + half * .2, top - .5), (half * .86 - .05 * (k % 3), top - 1.05), (half * .8 - .035 * (k % 4) + slip, foot + .05)]
        at = curve(line, n)
        tube(m, "plastic", np.insert(at, 1, .03 + .012 * (k % 2), 1), .0055 + .0085 * (np.arange(n) % 2), 4, end="none", tint=paints[(k // 2) % len(paints)], vary=.1)
    lathe(m, "rope", [(.068, 0), (.075, -.02), (.085, 0), (.075, .02), (.068, 0)], half * .86 - .05, .035, top - 1.05, 7, limit=90)


def _blind(m):
    """A cane blind, rolled up under the lintel on its cords."""
    w, h = HATCH
    with m.at(-w / 2 + .02, -.1, h + .0, lean=90):
        lathe(m, "wicker", [(0, 0), (.1, 0), (.11, w * .5), (.1, w - .04), (0, w - .04)], seg=10, limit=50, tint="straw")
    for x in np.linspace(-w / 2 + .5, w / 2 - .5, 3):
        tube(m, "rope", [(x, -.05, h + .12), (x, -.215, h + .03), (x, -.19, h - .09), (x, -.06, h - .1)], .008, 4, end="none")


def coconut(m, x, y, z, r=.1, open_=False, straw="red"):
    """A green coconut, with its top cut off and a straw in it if open_."""
    line = [(0, -r), (r * .7, -r * .78), (r, -r * .1), (r * .92, r * .5)] + ([] if open_ else [(r * .4, r * 1.02), (0, r * 1.1)])
    lathe(m, "smooth", line, x, y, z + r * .95, 8, limit=100, tint=m.pick(("#6f8f3a", "#7f9a3c", "#8d8a3a")), vary=.08)
    if open_:
        lathe(m, "smooth", [(r * .92, r * .5), (r * .6, r * .62), (r * .5, r * .5), (0, r * .42)], x, y, z + r * .95, 8, limit=100, tint="white")
        rod(m, "plastic", (x, y, z + r * 1.4), (x + .05, y + .01, z + r * 3.3), .005, 4, end="none", tint=straw)


def _juice(m, x, y):
    """A glass barrel of sky juice with a tap."""
    lathe(m, "varnish", [(.1, 0), (.1, .08), (0, .08)], x, y, .002, 8, limit=50)
    lathe(m, "smooth", [(.088, .09), (.1, .11), (.1, .27), (0, .28)], x, y, .002, 10, limit=50, tint="#efe9dc")
    lathe(m, "glass", [(.095, .085), (.108, .11), (.108, .36), (.08, .4)], x, y, .002, 10, limit=50, tint="#e8f0ee", fade=.35)
    lathe(m, "chrome", [(0, .39), (.088, .39), (.088, .42), (.02, .44), (.02, .46), (0, .46)], x, y, .002, 10, limit=50, tint="silver")
    rod(m, "chrome", (x, y - .1, .13), (x, y - .16, .125), .012, 6, tint="silver")


def _counter(m):
    things.spread(m, [(-1.9, _juice), (-1.55, _juice), (-1., lambda m, x, y: coconut(m, x, y, 0, .085, True)), (-.75, lambda m, x, y: coconut(m, x, y, 0, .09, True, "yellow")), (-.2, things.limes, dict(bowl=LOUD)), (.4, things.boat, dict(turn=18, tint=LOUD)),
                      (.9, things.beer), (1.02, things.beer, dict(tint="#23402a")), (1.5, things.napkins), (1.95, things.tips)])


# the shelter and its sign -------------------------------------------------------------------------------------

def shelter(m):
    """Palm thatch on crooked trunks, with coloured lamps and little flags from post to post."""
    with m.at(0, 2.36):
        roofs_more.thatch(m, 7.1, 2.3, 2.72, 1.62, "hip", over=.36, tint=None)
    for x, bow in ((-3.4, .1), (-1.25, -.06), (1.85, .07), (3.4, -.09)):
        tube(m, "palmbark", [(x, 3.5, FLOOR - .3), (x, 3.5, FLOOR), (x + bow, 3.48, 1.3), (x + bow * .6, 3.52, 2.1), (x, 3.5, 2.78)], (.13, .125, .1, .095, .09), 8, tint=TRUNK, vary=.06)
        for z in (2.5, 2.56, 2.62):
            lathe(m, "rope", [(.08, z), (.112, z + .025), (.08, z + .05)], x + bow * .2, 3.505, 0, 8, limit=90)
    rod(m, "palmbark", (-3.7, 3.5, 2.74), (3.7, 3.52, 2.72), .07, 7, tint=TRUNK)
    colours = (("red", "yellow", "green", "royal", "orange"), ("turquoise", "yellow", LOUD, "orange"))
    things.party_lights(m, [(-3.4, 3.42, 2.55), (-1.25, 3.4, 2.5), (1.85, 3.4, 2.5), (3.4, 3.42, 2.55)], .2, colours[0])
    things.party_lights(m, [(3.4, 3.42, 2.55), (3.6, 1.35, 2.5)], .12, colours[0])
    things.pennants(m, (-3.5, 3.9, 2.55), (-3.55, 1.3, 2.62), .16, 11, colours[1])
    things.pennants(m, (-3.1, 1.55, 2.5), (3.3, 1.55, 2.55), .2, 24, colours[1])


PUFFS = ((-2.15, .28, .34), (-1.5, .42, .5), (-.55, .55, .62), (.55, .5, .58), (1.45, .4, .5), (2.1, .28, .36))


def _outline(grow=0.):
    """The cloud: the top of six circles, and a wavy underside."""
    x = np.linspace(-2.45 - grow, 2.42 + grow, 70)
    top = np.max([b + np.sqrt(np.maximum(0, (r + grow) ** 2 - (x - a) ** 2)) * (np.abs(x - a) < r + grow) for a, b, r in PUFFS], 0)
    low = .12 - grow - .05 * np.abs(np.sin(x * 2.1))
    return np.concatenate([np.stack([x, low], -1), np.stack([x, np.maximum(top, low + .02)], -1)[-2:0:-1]])


def cloud(m):
    """The sign: a white cloud sawn out of ply, the words on it in paint and over the paint in glass."""
    with m.along((0, 3.98), (-1, 3.98)), m.at(0, 0, 2.74):
        plate(m, "gloss", _outline(), .03, y=-.03, limit=50, tint="#eef3f4")
        plate(m, "gloss", _outline(.07)[::2], .02, y=0., limit=50, tint="#3f9fc4")
        words = moved(lay("SKY JUICE", "tube", fit=(4., .52), space=.06, fine=.02), 0, .46)
        flat(m, "gloss", [("#3f9fc4", moved(grown(words, .08), .035, -.04)), (LOUD, grown(words, .07))], -.0335)
        for line in strokes(words, size_of(words)[1]):
            pipe = np.stack([line[:, 0], np.full(len(line), -.075), line[:, 1]], -1)
            tube(m, "neon_pink", np.concatenate([pipe[:1] + (0, .045, 0), pipe, pipe[-1:] + (0, .045, 0)]), .0105, 5, end="none")
        edge = _outline(-.05)[1:-1:2]
        tube(m, "neon_aqua", np.stack([edge[:, 0], np.full(len(edge), -.06), edge[:, 1]], -1), .01, 5, end="none")
        for x in (-1.6, 0, 1.6):
            beam(m, "bare", (x, .03, -.12), (x, .03, .85), .07, .05, up=(0, 1, 0), bevel=.004, tint="tan")
            beam(m, "bare", (x, .03, .0), (x, .46, .0), .06, .06, bevel=.004, tint="tan")
        for x, z, turn in ((-1.95, -.3, 8), (1.98, -.34, -10)):              # two drops of rain
            with m.at(x, 0, z, lean=turn):
                plate(m, "gloss", [(0, .2), (-.05, .07), (-.06, 0), (-.03, -.05), (.03, -.05), (.06, 0), (.05, .07)], .02, y=-.02, limit=60, tint="#3f9fc4")
                rod(m, "steel", (0, -.01, .2), (0, -.01, .42), .004, 4, end="none", tint="silver")


# the deck and the back ----------------------------------------------------------------------------------------

def on_the_deck(m):
    for x in (-2.56, -1.28, 0, 1.28):
        with m.at(x, 2.3 + m.rnd(-.05, .05), FLOOR):
            _stump(m)
    things.speakers(m, -3.42, 2.88, FLOOR, turn=152, tall=2, trim="#d6c23a")
    things.speakers(m, 3.45, 3.0, FLOOR, turn=-158, tall=1, trim="#d6c23a")
    with m.at(-2.35, 3.2, FLOOR):
        _stump(m, .32, .62)
        with m.at(0, 0, .63):
            coconut(m, .1, .08, 0, .09, True, "yellow"), things.cup(m, -.12, .05, LOUD, "white"), things.beer(m, 0, -.16)
    _coconuts(m, 1.95, 1.62)
    things.cooler(m, -3.2, 1.55, FLOOR, 3, LOUD)
    things.plastic_chair(m, -1.75, 3.35, FLOOR, -70, "yellow")


def _stump(m, r=.19, high=.7):
    """A length of palm trunk to sit on, sawn off level, with the rings its leaves left."""
    rings = [(r * k, high * z) for z, k in ((0, 1.08), (.2, .98), (.21, 1.04), (.42, .96), (.43, 1.02), (.66, .95), (.67, 1.01), (.97, .97))]
    lathe(m, "palmbark", rings, seg=11, limit=40, tint=TRUNK, vary=.08, upright=True)
    lathe(m, "bare", [(r * .97, high * .97), (r * .94, high), (0, high + .004)], seg=11, limit=40, tint="#f0dfbd", vary=.05)


def _coconuts(m, x, y):
    """A crate of coconuts with the chopping block and the machete beside it."""
    with m.at(x, y, FLOOR, turn=4):
        for z in (.06, .2, .34):
            for s in (-1, 1):
                box(m, "bare", (-.36, s * .24 - .01, z - .055), (.36, s * .24 + .01, z + .055), bevel=0, tint="tan", vary=.1)
                box(m, "bare", (s * .36 - .01, -.24, z - .055), (s * .36 + .01, .24, z + .055), bevel=0, tint="tan", vary=.1)
        kit = Model("coconut")
        coconut(kit, 0, 0, 0, .1)
        for k in range(11):
            m.place(kit, [(-.26 + .175 * (k % 4) + .09 * (k // 8), -.13 + .2 * (k // 4 % 2), .2 + .13 * (k // 8) + m.rnd(0, .03), m.rnd(0, 360))], vary=.12)
    with m.at(x - .02, y + .62, FLOOR):
        lathe(m, "bare", [(.16, 0), (.15, .36), (0, .37)], seg=9, limit=50, tint="tan")
        with m.at(.02, 0, .36, turn=30, lean=-38):
            m.quads("chrome", [[(-.002, 0, -.02), (.0, .05, -.02), (.0, .06, .34), (-.002, 0, .4)], [(.0, .05, -.02), (-.002, 0, -.02), (-.002, 0, .4), (.0, .06, .34)]], tint="silver")
            box(m, "varnish", (-.014, .005, .4), (.014, .045, .54), bevel=.004)


def _gin(m, size=.43, gap=.118):
    """The sign again for those who come by the back, in a year's empty bottles laid in plaster with their bottoms out."""
    plate(m, "stucco", _outline(.1)[::2] * size, .05, y=-.05, limit=50, back=False, tint="#f3efe2")
    x, z = np.meshgrid(np.arange(-9, 10) * gap, np.arange(0, 6) * gap * .87)
    x = x + (np.arange(6)[:, None] % 2) * gap / 2
    spots = np.stack([x.ravel(), z.ravel() + .075], -1)
    spots = np.concatenate([spots[inside(spots, [_outline(-.09) * size])], [(-.62, -.13), (-.56, -.27), (.1, -.14), (.05, -.29), (.7, -.13), (.66, -.26)]])
    for k, (u, v) in enumerate(spots):
        with m.at(u, -.05 if k < len(spots) - 6 else -.006, v, tip=90):
            paint = "#4f9fd0" if k >= len(spots) - 6 else m.pick(("#3f7a4a", "#5f9a5a", "#b9d8cf", "#7a4a1e", "#9fc9dc"))
            lathe(m, "bottleglass", [(.044, -.004), (.038, .026), (0, .012)], seg=7, limit=60, tint=paint, vary=.08)


def behind(m):
    """What keeps the music going: a generator, its can, the water on its stand; and a cloud of what has been drunk."""
    with m.along((-HALF, BACK), (HALF, BACK)), m.at(3.72, -.024, 1.72):
        _gin(m)
    props.prop(m, "generator", 1.05, -3.45, FLOOR + .005, turn=176, light=True)
    props.prop(m, "fuelcan", 1.75, -3.35, FLOOR, turn=20, light=True)
    with m.at(-3.3, -3.45, FLOOR):
        rooftop.tank(m, "poly", r=.5, h=1.1, stand=.85, tint="royal")
    things.crates(m, -1.1, -3.3, FLOOR, 2, 3, ("red", "royal"))
    yard_more.drum(m, 3.3, -3.3, FLOOR, tint=LOUD, plain=True)
    with m.at(3.3, -3.3, FLOOR + .8, size=.5):
        plants.banana(m, 2.6, 3, plain=True)
