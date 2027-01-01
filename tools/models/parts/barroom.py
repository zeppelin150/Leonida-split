"""Bars and music: what stands on a bar and behind it, drinks, a jukebox, a bell, a fish on the wall; loudspeakers, a microphone, a drummer's kit, a steel pan, congas, a piano,
a DJ's table, a ball of mirrors, lamps for a stage.

Things stand at x, y, z with their front to +y, where the guests are. Only back_bar, bell and marlin belong on a wall, in its own frame (m.along). Stools, chairs and
round tables are in furniture_light, barrels and guitars in household_more, other rows of bottles and glasses in rooms, lamps for a ceiling in lamps.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.letters import flat, lay, moved, size_of
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from . import yard_more
from .lamps import glow
from .rooms import row

OUT, WARM = (0., -1., 0.), "#ffd9a0"


# on the bar and behind it -----------------------------------------------------------------------------------

def taps(m, x=0., y=0., z=0., turn=0., tints=("royal", "white", "yellow"), metal="chrome", tint="silver"):
    """A beer tower on a bar, with a handle in its own paint for every tap; whoever pulls them stands at -y. 90 triangles and 80 a tap."""
    half = .085 * len(tints)
    with m.at(x, y, z, turn):
        lathe(m, metal, [(.07, 0), (.07, .012), (.036, .03), (.036, .3)], seg=10, limit=50, tint=tint)
        rod(m, metal, (-half, 0, .33), (half, 0, .33), .042, 10, tint=tint)
        box(m, "steel", (-half, -.21, 0), (half, -.06, .014), bevel=0, hide="b", tint="silver")
        for k, paint in enumerate(tints):
            c = (k - (len(tints) - 1) / 2) * .17
            tube(m, metal, [(c, -.03, .33), (c, -.1, .33), (c, -.115, .25)], .012, 5, tint=tint)
            lathe(m, "gloss", [(.01, -.01), (.022, .13), (.016, .16), (0, .165)], c, -.09, .345, 7, limit=60, tint=paint)


def back_bar(m, x0=-1., x1=1., z0=1., z1=2.2, y=0., rows=3, deep=.26, stuff="varnish", tint=None, back=("chrome", "#aebcc2"), lit=True, kinds=("spirit",)):
    """Shelves of bottles on the wall behind a bar, its back a mirror, with a strip of light under each board that only glows and costs no lamp. back is a stuff and its
    paint, kinds as in rooms.row. 220 triangles a metre for each row. It is shut behind, for a bar in the open."""
    step = (z1 - z0) / rows
    m.quads(back[0], [[(x0, y - .012, z0), (x1, y - .012, z0), (x1, y - .012, z1), (x0, y - .012, z1)]], tint=back[1])
    m.quads(stuff, [[(x1 - .02, y, z0 - .014), (x0 + .02, y, z0 - .014), (x0 + .02, y, z1 + .014), (x1 - .02, y, z1 + .014)]], tint=tint)
    for u in (x0, x1):
        box(m, stuff, (u - .02, y - deep - .01, z0 - .03), (u + .02, y, z1 + .03), bevel=.004, hide="", tint=tint)
    for k in range(rows + 1):
        v = z0 + k * step
        box(m, stuff, (x0 + .02, y - deep, v - .014), (x1 - .02, y, v + .014), bevel=0, hide="flr", tint=tint)
        if k and lit:
            box(m, "led", (x0 + .05, y - .06, v - .03), (x1 - .05, y - .035, v - .014), bevel=0, hide="tlr", tint=WARM)
        if k < rows:
            row(m, x0 + .05, x1 - .05, y - deep + .1, v + .014, kinds, min(step - .07, .33))


def slush(m, x=0., y=0., z=0., turn=0., tints=("#e8324b", "#2f74d6", "#f5a623")):
    """A machine that turns coloured ice, a tub for each flavour, its taps to +y. 100 triangles a tub and 60 more."""
    w = .11 * len(tints)
    with m.at(x, y, z, turn):
        box(m, "steel", (-w, -.22, 0), (w, .2, .3), bevel=.008, hide="b", tint="silver")
        box(m, "steel", (.02 - w, .2, 0), (w - .02, .34, .03), bevel=0, hide="bk", tint="silver")
        for k, paint in enumerate(tints):
            c = .11 + .22 * k - w
            box(m, "gloss", (c - .085, -.18, .3), (c + .085, .2, .58), bevel=.02, cut=9, hide="bt", tint=paint)
            box(m, "gloss", (c - .092, -.19, .58), (c + .092, .21, .62), bevel=.01, cut=9, hide="", tint="white")
            rod(m, "plastic", (c, .23, .27), (c, .23, .37), .018, 6, tint="black")


def drink(m, x=0., y=0., z=0., tint="coral", tall=.14, straw="white", fruit=None):
    """A glass with something cold in it; straw and fruit, a slice on its rim, are paints or None. 40 triangles, with both 80."""
    lathe(m, "smooth", [(.026, 0), (.036, tall), (.03, tall), (0, tall * .94)], x, y, z, 8, limit=50, tint=tint)
    if straw:
        rod(m, "plastic", (x, y, z + tall * .8), (x + .03, y + .02, z + tall + .07), .0035, 4, end="none", tint=straw)
    if fruit:
        with m.at(x - .034, y, z + tall, turn=90, tip=90):
            lathe(m, "plastic", [(0, -.003), (.024, -.003), (.024, .003), (0, .003)], seg=7, limit=50, tint=fruit)


def drinks(m, spots, z=0., tints=("coral", "yellow", "aqua", "lime", "#7a3b1c")):
    """A drink at each (x, y), no two alike. 60 triangles each."""
    for k, (x, y) in enumerate(spots):
        drink(m, x, y, z, tints[k % len(tints)], m.rnd(.1, .17), m.pick(("white", "red", "yellow", None)), m.pick((None, "orange", "lime")))


def cups(m, x=0., y=0., z=0., n=5, spread=.5, tint="#d8333f", inside="white"):
    """Paper cups left about x, y, some of them fallen over. 50 triangles each."""
    for _ in range(n):
        down = m.chance(.5)
        with m.at(x + m.rnd(-spread, spread), y + m.rnd(-spread, spread), z + .036 * down, turn=m.rnd(0, 360), tip=86 * down):
            lathe(m, "plastic", [(0, .001), (.028, .001), (.041, .11)], seg=8, limit=50, tint=tint)
            lathe(m, "plastic", [(.041, .11), (.026, .02), (0, .02)], seg=8, limit=50, tint=inside)


def confetti(m, x0=-1., y0=-1., x1=1., y1=1., z=0., n=70, tints=("pink", "yellow", "aqua", "white", "orange"), size=.035, stuff="gloss"):
    """What lies on a floor in the morning, thicker towards the middle: paper, or petals under a tree when they are larger. 2 triangles each."""
    at = np.stack([m.dice.normal((a + b) / 2, (b - a) / 4, n).clip(a, b) for a, b in ((x0, x1), (y0, y1))], -1)
    a = m.dice.uniform(0, 2 * math.pi, n)[:, None] + np.arange(4) * math.pi / 2
    r = m.dice.uniform(.6, 1.3, n)[:, None] * size / 2 * np.array([1.2, .7, 1.2, .7])
    high = z + .004 + np.arange(n)[:, None] % 5 * .0012 + np.array([0, 1, 0, 1]) * m.dice.uniform(0, .25, (n, 1)) * size      # each a little folded
    spots = np.stack([at[:, :1] + r * np.cos(a), at[:, 1:] + r * np.sin(a), high], -1)
    m.quads(stuff, spots, tint=np.repeat(np.array([light(t) for t in tints])[m.dice.integers(0, len(tints), n)], 4, 0))


def jukebox(m, x=0., y=0., z=0., turn=0., tint="red", shine="orange", w=.82, h=1.5, d=.5, lights=False):
    """A jukebox with its bow of light round a window of records. It only glows unless lights. 450 triangles."""
    bow = lambda r, out, foot: [(-r * w, out, foot), *[(-r * w * math.cos(a), out, h - w / 2 + r * w * math.sin(a)) for a in np.linspace(0, math.pi, 9)], (r * w, out, foot)]
    glass, paint = glow(lights, shine)
    with m.at(x, y, z, turn + 180):
        plate(m, "gloss", [(u, v) for u, _, v in bow(.5, 0, 0)][::-1], d, y=-d, back=True, tint=tint)
        for r, stuff, hue, fat in ((.44, "chrome", "silver", .022), (.37, glass, paint, .03), (.3, "chrome", "silver", .016)):
            tube(m, stuff, bow(r, -d - .006, .2), fat, 5, end="none", tint=hue)
        box(m, "led", (-.2, -d - .012, .72), (.2, -d, h - .34), bevel=0, hide="f", tint=WARM)
        for k in range(4):
            box(m, "smooth", (-.18 + .092 * k, -d - .016, .76), (-.1 + .092 * k, -d - .012, h - .38), bevel=0, hide="fblrt", tint=("cream", "navy", "coral", "cream")[k])
        box(m, "chrome", (-.24, -d - .07, .6), (.24, -d, .66), bevel=.01, hide="f", tint="silver")
        for k in range(5):
            box(m, "chrome", (-.2 + .09 * k, -d - .016, .12), (-.15 + .09 * k, -d, .54), bevel=0, hide="f", tint="silver")


def drum_table(m, x=0., y=0., z=0., turn=0., tint="royal", top="varnish", r=.46, plain=False):
    """An oil drum with a round of boards bolted on it, to stand at with a glass. 470 triangles, plain 170."""
    with m.at(x, y, z, turn):
        yard_more.drum(m, tint=tint, plain=plain)
        half, edge = lambda v: math.sqrt(r * r - v * v), np.linspace(-.97 * r, .97 * r, 6)
        with m.at(0, 0, .935, tip=-90):
            for a, b in zip(edge + .002, edge[1:] - .002):
                side = [(half(v), v) for v in ((a, (a + b) / 2, b))]
                plate(m, top, side + [(-u, v) for u, v in side[::-1]], .035, back=True, vary=.08)


def bell(m, x=0., z=2., y=0., size=1., rope=True):
    """A brass bell on its iron arm, rung when somebody gives a tip, or for the last orders. 260 triangles."""
    with m.at(x, y, z, size=size):
        beam(m, "iron", (0, 0, .03), (0, -.17, .03), .025, .02, bevel=0, tint="black"), beam(m, "iron", (0, 0, -.1), (0, -.12, .024), .02, .015, bevel=0, end="none", tint="black")
        box(m, "iron", (-.03, -.012, -.13), (.03, 0, .06), bevel=.003, tint="black")                             # closed behind: it often hangs on a thin post
        lathe(m, "brass", [(.088, -.165), (.095, -.16), (.07, -.13), (.058, -.09), (.048, -.03), (.03, -.004), (0, 0)], 0, -.14, .02, 10, limit=50, tint="gold")
        lathe(m, "brass", [(0, -.03), (.036, -.045), (.055, -.11), (.088, -.165)], 0, -.14, .02, 10, limit=60, tint="#8a6a34")
        if rope:
            rod(m, "rope", (0, -.14, -.08), (.004, -.142, -.34), .009, 4), lathe(m, "rope", [(0, -.03), (.02, -.01), (.018, .01), (0, .02)], .004, -.142, -.34, 6, limit=90)


BLUE = ("#173a5e", "#5f86a0", "#cfd3cc")


def marlin(m, x=0., z=2.2, y=0., long=2.4, left=False, tints=BLUE, fins="#1d4a78"):
    """A big fish on a wall, its bill to +x, or to -x with left. tints: back, side and belly. 370 triangles."""
    t = np.array([0, .05, .12, .22, .34, .46, .58, .7, .8, .88, 1.])
    tall = np.array([.005, .03, .06, .088, .1, .105, .098, .078, .055, .035, .018]) * .82
    spine = np.stack([.24 - t * .74, .05 * np.sin(t * math.pi * 1.1)], -1)
    edge = lambda u, s=1.: np.array([np.interp(u, t, spine[:, 0]), np.interp(u, t, spine[:, 1] + s * .93 * tall)])
    with m.at(x, y - .065 * long, z, size=long, mirror=left):
        _round_fish(m, spine, tall, np.maximum(tall * .55, .004), tints)
        rod(m, "gloss", (.22, 0, .002), (.52, 0, .052), .0062, 5, taper=.25, tint="#2a3c48")
        sail = [edge(u) for u in (.15, .3, .45, .6, .74)] + [edge(.74) + (0, .016), edge(.55) + (.006, .03), edge(.36) + (-.017, .046), edge(.2) + (-.03, .14)]
        tail = np.array([(.016, .009), (-.053, .156), (-.094, .175), (-.046, .03), (-.04, 0), (-.046, -.03), (-.088, -.162), (-.05, -.144), (.016, -.009)]) + spine[-1]
        low = np.array([(0, 0), (-.053, -.057), (-.063, -.053), (-.043, .003)]) + edge(.66, -.8)
        for shape, fat in ((np.array(sail)[::-1], .006), (tail, .007), (low, .005)):
            plate(m, "gloss", shape, fat, y=-fat / 2, back=True, tint=fins)
        for s in (-1, 1):
            plate(m, "gloss", np.array([(0, 0), (-.113, -.093), (-.1, -.1), (.013, -.017)]) + edge(.22, -.3), .004, y=s * .05 - .002, back=True, tint=fins)
        with m.at(spine[2, 0] + .01, -.0265, spine[2, 1] + .008, tip=90):
            lathe(m, "gloss", [(.0125, -.004), (.011, .003), (0, .004)], seg=7, tint="butter"), lathe(m, "gloss", [(.006, .003), (0, .0062)], seg=5, tint="black")
        for u in (.24, .68):
            at = edge(u, 0)
            box(m, "varnish", (at[0] - .011, 0, at[1] - .02), (at[0] + .011, .065, at[1] + .02), bevel=0)


def _round_fish(m, spine, tall, wide, tints, seg=10):
    """A body drawn through ellipses along spine (x, z), its back, sides and belly each in their own paint."""
    a = np.linspace(0, 2 * math.pi, seg + 1)
    back, side, belly = (light(t) for t in tints)
    share = np.clip(np.cos(a) * 1.6, -1, 1)[:, None]
    tone = np.where(share > 0, side + (back - side) * share, side + (belly - side) * -share)
    p = np.stack([np.repeat(spine[:, :1], seg + 1, 1), wide[:, None] * np.sin(a)[None], spine[:, 1:] + tall[:, None] * np.cos(a)[None]], -1)
    m.grid("gloss", p, tint=np.tile(tone, (len(spine), 1)))
    m.put("gloss", p[0, :-1], [(0, k + 1, k) for k in range(1, seg - 1)], tint=tone[:-1])


# music ------------------------------------------------------------------------------------------------------

def speaker(m, x=0., y=0., z=0., turn=0., w=.5, h=.9, d=.44, tint="charcoal", cones=("#3a3a3c", "#3a3a3c"), ring="black"):
    """A loudspeaker box: a big cone, a small one, a grip on either side. 280 triangles."""
    with m.at(x, y, z, turn + 180):
        box(m, "gloss", (-w / 2, -d / 2, 0), (w / 2, d / 2, h), bevel=.012, tint=tint)
        for s in (-1, 1):
            box(m, "plastic", (s * (w / 2 + .004) - .005, -.06, h * .62), (s * (w / 2 + .004) + .005, .06, h * .7), bevel=0, hide="l" if s > 0 else "r", tint="black")
        for v, r, paint, seg in ((h * .34, min(w, h * .6) * .42, cones[0], 14), (h * .8, min(w * .2, h * .12), cones[1], 10)):
            with m.at(0, -d / 2, v, tip=90):
                lathe(m, "gloss", [(r * 1.1, 0), (r * 1.06, .022), (r * .92, .022)], seg=seg, limit=50, tint=ring)
                lathe(m, "plastic", [(r * .92, .022), (r * .36, .003), (r * .3, .012), (0, .018)], seg=seg, limit=35, tint=paint)


def speakers(m, x=0., y=0., z=0., turn=0., n=2, tint="black", cones=("#3a3a3c", "#3a3a3c"), w=.62, h=.74, wire=True):
    """Loudspeakers piled up for a dance, each a little smaller and none quite straight, and the wire that feeds them, on the floor behind. 310 triangles each."""
    with m.at(x, y, z, turn):
        for k in range(n):
            speaker(m, m.rnd(-.03, .03) * bool(k), 0, k * (h + .002), m.rnd(-5, 5), w - .05 * k, h, .48, tint, cones[::-1] if k % 2 else cones)
        if wire:
            tube(m, "rubber", [(-.1, -.24, .3), (-.16, -.33, .06), (-.4, -.42, .012), (-.95, -.3, .009)], .008, 4, end="none", tint="black")


def amp(m, x=0., y=0., z=0., turn=0., w=.62, h=.56, d=.28, tint="#1b1b1d", grille="#55564f"):
    """A guitar player's amplifier: a cloth front under a row of knobs, a handle on top. 130 triangles."""
    with m.at(x, y, z, turn + 180):
        box(m, "plastic", (-w / 2, -d / 2, .015), (w / 2, d / 2, h), bevel=.012, tint=tint)
        for stuff, low, top, paint in (("canvas", .06, h - .13, grille), ("chrome", h - .1, h - .04, "grey")):
            m.quads(stuff, [[(.04 - w / 2, -d / 2 - .003, low), (w / 2 - .04, -d / 2 - .003, low), (w / 2 - .04, -d / 2 - .003, top), (.04 - w / 2, -d / 2 - .003, top)]], tint=paint)
        for k in range(6):
            box(m, "plastic", ((k - 2.5) * w * .13 - .01, -d / 2 - .018, h - .08), ((k - 2.5) * w * .13 + .01, -d / 2, h - .06), bevel=0, hide="f", tint="bone")
        tube(m, "rubber", [(-.11, 0, h - .004), (-.09, 0, h + .035), (.09, 0, h + .035), (.11, 0, h - .004)], .011, 5, end="none", tint="black")


def mic(m, x=0., y=0., z=0., turn=0., high=1.5, wire=True):
    """A microphone on a stand with a round foot, its lead dropped on the boards. Whoever sings stands at -y. 180 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "iron", [(.14, 0), (.14, .012), (.02, .03)], seg=10, limit=50, tint="black"), rod(m, "chrome", (0, 0, .02), (0, 0, high), .01, 5, tint="silver")
        rod(m, "plastic", (0, .03, high - .03), (0, -.1, high + .05), .013, 6, tint="black")
        with m.at(0, -.1, high + .05, tip=60):
            lathe(m, "iron", [(.014, -.01), (.027, .02), (.024, .045), (0, .06)], seg=8, limit=80, tint="slate")
        if wire:
            t = np.linspace(0, 1, 9)
            tube(m, "rubber", np.stack([.02 + .3 * np.sin(t * 7) * t, .1 + .8 * t, 0 * t + .009], -1), .006, 4, end="none", tint="black")


def _drum(m, r, deep, tint, seg=12):
    """One drum standing at z, hoops of chrome round its two skins."""
    lathe(m, "gloss", [(r, .035), (r, deep - .035)], seg=seg, tint=tint)
    lathe(m, "chrome", [(0, .004), (r + .009, .004), (r, .035)], seg=seg, limit=50, tint="silver")
    lathe(m, "chrome", [(r, deep - .035), (r + .009, deep), (r - .006, deep)], seg=seg, limit=50, tint="silver")
    lathe(m, "smooth", [(r - .006, deep), (0, deep - .007)], seg=seg, limit=90, tint="bone")


def cymbal(m, x=0., y=0., z=0., high=1.1, r=.2, lean=12.):
    """A cymbal on its tripod. 80 triangles."""
    with m.at(x, y, z):
        rod(m, "chrome", (0, 0, .1), (0, 0, high + .03), .009, 4, tint="silver")
        _legs(m, "chrome", (0, 0), .22, 0, .3, .007, 3, "silver")
        with m.at(0, 0, high, lean=lean, tip=8):
            lathe(m, "brass", [(r, 0), (.05, .018), (0, .034)], seg=12, limit=60, tint="gold"), lathe(m, "brass", [(0, .012), (r, 0)], seg=12, limit=60, tint="#a98a3c")


def drum_kit(m, x=0., y=0., z=0., turn=0., tint="oxblood", name=None, ink=None):
    """A drummer's kit: the big drum with the band's name on its skin, four more, three cymbals, the stool. 1,000 triangles and 17 a letter."""
    with m.at(x, y, z, turn + 180):
        with m.at(0, -.28, .3, tip=90):
            _drum(m, .28, .42, tint, 16)
        if name:
            word = lay(name, "marker", fit=(.42, .16), fine=.05)
            flat(m, "smooth", [(ink or tint, moved(word, 0, .3))], -.7025)
        for u, v, r, deep, foot, lean in ((-.2, -.35, .15, .2, .64, 9), (.18, -.35, .16, .22, .64, -9), (.52, .05, .2, .38, .2, 0), (-.5, .05, .17, .14, .56, 0)):
            with m.at(u, v, foot, lean=lean, tip=-8 if lean else 0):
                _drum(m, r, deep, tint)
        for u, r, top in ((.52, .2, .5), (-.5, .17, .6)):
            _legs(m, "chrome", (u, .05), r + .03, r + .012, top, .008, 3, "silver")
        cymbal(m, -.72, -.3, 0, 1.15), cymbal(m, .7, -.35, 0, 1.25, .24, -14), cymbal(m, -.85, .12, 0, .85, .17, 0)
        lathe(m, "plastic", [(0, .42), (.17, .42), (.18, .47), (.16, .51), (0, .52)], 0, .45, 0, 10, limit=60, tint="black")
        _legs(m, "chrome", (0, .45), .2, .03, .43, .012, 4, "silver")


def steel_pan(m, x=0., y=0., z=0., turn=0., tint="royal", high=.95, r=.29, deep=.22):
    """An oil drum's end hammered into an instrument, on its stand, the sticks laid on it. A deep pan (.5) plays low. 420 triangles."""
    with m.at(x, y, z, turn), m.at(0, 0, high, tip=12):
        lathe(m, "gloss", [(r, -deep), (r, -.02)], seg=14, tint=tint), lathe(m, "gloss", [(0, -.15), (r, -deep)], seg=14, limit=90, tint="#26282b")
        lathe(m, "chrome", [(r, -.022), (r + .012, -.016), (r + .008, .004), (r - .012, 0)], seg=14, limit=60, tint="silver")
        bowl = lambda q: -.13 * (1 - (q / r) ** 2)
        lathe(m, "chrome", [(r - .012, 0), *[(q, bowl(q)) for q in (r * .72, r * .4, 0)]], seg=14, limit=90, tint="#b9bec1")
        for k in range(11):
            q, a, s = (r * .74, k * .8976, .062) if k < 7 else (r * .34, k * 1.571, .05)
            with m.at(q * math.cos(a), q * math.sin(a), bowl(q) + .0035, turn=math.degrees(a) - 90, tip=math.degrees(math.atan(.26 * q / r ** 2))):
                lathe(m, "chrome", [(s, 0), (0, .002)], seg=8, limit=80, tint="#7d868c")
        for s in (-1, 1):
            rod(m, "varnish", (s * .03, -r - .03, .014), (s * .07, r * .9, .016), .007, 4, tint="#c9985a"), lathe(m, "rubber", [(0, -.016), (.014, 0), (0, .016)], s * .07, r * .9, .016, 5, limit=90, tint="red")
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            tube(m, "chrome", [(s * (r + .03), 0, high + .03), (s * (r + .03), 0, .4), (s * (r + .05), 0, .02)], .012, 5, tint="silver")
            rod(m, "chrome", (s * (r + .05), -.26, .012), (s * (r + .05), .26, .012), .012, 5, tint="silver")
        rod(m, "chrome", (-r - .035, 0, .3), (r + .035, 0, .3), .01, 5, end="none", tint="silver")


def congas(m, x=0., y=0., z=0., turn=0., tints=("oxblood", "mustard"), high=.76, r=.15):
    """Tall drums of staves with a skin and its tuning rods, side by side, each a little larger than the last. 170 triangles a drum."""
    with m.at(x, y, z, turn):
        for k, tint in enumerate(tints):
            q, h, at = r * (1 + .08 * k), high, (k - (len(tints) - 1) / 2) * r * 2.5
            lathe(m, "gloss", [(q * .72, 0), (q * 1.02, h * .45), (q * 1.06, h * .62), (q * .9, h * .97)], at, 0, 0, 10, limit=50, tint=tint)
            lathe(m, "chrome", [(q * .9, h * .9), (q * 1.01, h * .905), (q * 1.01, h * .955)], at, 0, 0, 10, limit=50, tint="silver")
            lathe(m, "canvas", [(q * 1.01, h * .955), (q * .93, h + .004), (0, h + .004)], at, 0, 0, 10, limit=50, tint="bone")
            for a in np.arange(6) * math.pi / 3 + .2:
                c, s = math.cos(a) * q, math.sin(a) * q
                rod(m, "chrome", (at + c * 1.07, s * 1.07, h * .66), (at + c * 1.03, s * 1.03, h * .91), .006, 3, end="none", tint="silver")


def piano(m, x=0., y=0., z=0., turn=0., tint="#4a2c1c", stool=True, music=True, stuff="varnish"):
    """An upright piano, its keys to +y, a round stool before it; stuff="gloss" for a painted one, white in a hotel. 600 triangles."""
    with m.at(x, y, z, turn + 180):
        for lo, hi in (((-.74, -.06, 0), (.74, .3, .62)), ((-.74, .0, .62), (.74, .3, 1.2)), ((-.78, -.04, 1.2), (.78, .32, 1.24)), ((-.74, -.32, .58), (-.66, 0, .8)),
                       ((.66, -.32, .58), (.74, 0, .8)), ((-.66, -.32, .58), (.66, -.04, .66))):
            box(m, stuff, lo, hi, bevel=.008, cut=9, hide="" if lo[2] else "b", tint=tint)
        for s in (-1, 1):
            beam(m, stuff, (s * .7, -.27, 0), (s * .7, -.27, .58), .07, .07, bevel=.006, tint=tint)
        _keys(m)
        if music:
            m.quads("smooth", [[(s * .17 - .15, -.1, .84), (s * .17 + .15, -.1, .84), (s * .17 + .15, -.012, 1.12), (s * .17 - .15, -.012, 1.12)] for s in (-1, 1)], tint="#efe8d4")
            beam(m, stuff, (-.36, -.07, .83), (.36, -.07, .83), .1, .014, bevel=0, tint=tint)
        if stool:
            lathe(m, stuff, [(0, .47), (.17, .47), (.18, .49), (.165, .515), (0, .52)], 0, -.72, 0, 10, limit=50, tint=tint)
            _legs(m, stuff, (0, -.72), .17, .06, .48, .017, 5, tint)


def _keys(m):
    """The white keys as one board with their joints drawn on it, the black ones a little higher."""
    box(m, "plastic", (-.66, -.3, .66), (.66, -.06, .7), bevel=0, hide="blr", tint="#ece6d4")
    at, black = -.66 + 1.32 / 52 * np.arange(1, 52), [k for k in range(1, 52) if k % 7 not in (2, 5)]
    for places, half, near, up, paint in ((at, .0009, -.298, .7012, "#8d8674"), (at[np.array(black) - 1], .0075, -.215, .71, "#1b1a1a")):
        m.quads("plastic", [[(u - half, near, up), (u + half, near, up), (u + half, -.06, up), (u - half, -.06, up)] for u in places], tint=paint)


def _legs(m, stuff, at, wide, narrow, high, r, seg, tint):
    """Three legs about a point, wide apart on the floor."""
    for a in (.5, 2.6, 4.7):
        c, s = math.cos(a), math.sin(a)
        rod(m, stuff, (at[0] + wide * c, at[1] + wide * s, r * .5), (at[0] + narrow * c, at[1] + narrow * s, high), r, seg, end="none", tint=tint)


def decks(m, x=0., y=0., z=0., turn=0., w=2.1, high=1.05, tint="magenta", rays=("yellow", "orange"), sun="white", label="orange"):
    """A DJ's table: two turntables, a mixer and a laptop on a box with a sun going down painted on its front, or plain with rays=None. 490 triangles."""
    with m.at(x, y, z, turn + 180):
        box(m, "gloss", (-w / 2, -.38, 0), (w / 2, .38, high), bevel=.012, cut=9, hide="b", tint=tint)
        if rays:
            _sundown(m, w, high, rays, sun)
    with m.at(x, y, z + high, turn):
        for s in (-1, 1):
            with m.at(s * min(.5, max(.42, w / 2 - .25)), 0, 0):
                box(m, "gloss", (-.23, -.19, 0), (.23, .19, .08), bevel=.008, cut=9, hide="b" if w > 1.46 else "", tint="charcoal")
                lathe(m, "gloss", [(.165, .08), (.165, .1), (.05, .102)], -.04, 0, 0, 14, limit=40, tint="black"), lathe(m, "gloss", [(.05, .102), (0, .104)], -.04, 0, 0, 10, tint=label)
                tube(m, "chrome", [(.18, -.14, .115), (.16, .02, .12), (.05, .08, .112)], .007, 4, tint="silver")
        box(m, "gloss", (-.18, -.19, 0), (.18, .19, .1), bevel=.008, cut=9, hide="b", tint="charcoal")
        for k in range(8):
            box(m, "gloss", (-.145 + .08 * (k % 4), -.12 + .11 * (k // 4), .1), (-.115 + .08 * (k % 4), -.09 + .11 * (k // 4), .125), bevel=0, hide="b", tint=("pink", "aqua", "yellow", "white")[k % 4])
        with m.at(0, .29, 0, tip=14):
            box(m, "gloss", (-.17, 0, .004), (.17, .012, .25), bevel=0, tint="silver")
            m.quads("led", [[(.155, -.002, .02), (-.155, -.002, .02), (-.155, -.002, .235), (.155, -.002, .235)][::-1]], tint="#6f9fd8")


def _sundown(m, w, high, rays, sun):
    """Half a sun on the lower edge of a board, its rays to all sides, one colour and the other."""
    a = np.linspace(0, math.pi, 12)
    reach = np.minimum((w / 2 - .03) / np.maximum(np.abs(np.cos(a)), 1e-6), (high - .1) / np.maximum(np.sin(a), 1e-6))
    edge = np.stack([reach * np.cos(a), 0 * a - .385, .05 + reach * np.sin(a)], -1)
    for k in range(11):
        m.put("gloss", [(0, -.385, .05), edge[k + 1], edge[k]][::-1], [(0, 1, 2)], np.repeat([OUT], 3, 0), tint=rays[k % 2])
    plate(m, "gloss", [(.34 * math.cos(t), .05 + .34 * math.sin(t)) for t in a], .02, y=-.4, tint=sun)


def mirror_ball(m, x=0., y=0., z=3., r=.28, drop=.5):
    """A ball of little mirrors on a wire drop long, its middle at z. 260 triangles."""
    a, b = np.linspace(0, 2 * math.pi, 15), np.linspace(-math.pi / 2, math.pi / 2, 10)
    p = np.stack([np.stack([r * math.cos(t) * np.cos(a), r * math.cos(t) * np.sin(a), np.full(15, r * math.sin(t))], -1) for t in b]) + (x, y, z)
    faces = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], 2).reshape(-1, 4, 3)
    m.quads("chrome", faces, tint=np.repeat(light("white") * m.dice.uniform(.35, 1, (len(faces), 1)), 4, 0))
    rod(m, "steel", (x, y, z + r), (x, y, z + r + drop), .006, 4, end="none", tint="charcoal")


def spotlight(m, x=0., y=0., z=3., turn=0., tint="pink", tip=35., lights=True):
    """A stage lamp hung under a bar at z, shining down and tip degrees to +y. lights=False only glows: for all but one or two in a row. 120 triangles."""
    stuff, paint = glow(lights, tint)
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            beam(m, "steel", (s * .1, 0, -.2), (s * .1, 0, -.02), .03, .008, up=(1, 0, 0), bevel=0, tint="charcoal")
        box(m, "steel", (-.104, -.015, -.024), (.104, .015, -.014), bevel=0, tint="charcoal")
        with m.at(0, 0, -.2, tip=tip - 180):
            lathe(m, "steel", [(0, -.14), (.07, -.13), (.085, -.1), (.085, .12), (.1, .17), (.084, .13)], seg=9, limit=50, tint="charcoal")
            lathe(m, stuff, [(.084, .131), (0, .14)], seg=9, limit=80, tint=paint)
