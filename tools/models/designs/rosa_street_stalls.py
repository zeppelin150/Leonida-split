"""The six stalls of Isla Rosa's markets. They stand in a row with their backs to one another, so each has its own shape against the sky.

    stall          it is made of                              its sign and its joke                             what moves one to stop
    1 fruit        crooked poles, an orange tarpaulin         MANGO DE HOY, and yesterday's at half price       sloping trays, hanging plantains
    2 fish         posts, a tiled counter, rusted tin         LO QUE HAY: whatever there is                     ice, rows of fish, a cat
    3 cloth        a great umbrella, trestles, pipe rails     a mended umbrella; the shirts of a team           numbers on the shirts, folded cloth in piles
    4 pots         a handcart with a frame on it              DOÑA LATA                                         everything hangs and shines
    5 remedies     a bicycle trailer with steps               TODO SE CURA (menos el amor)                      candles, bottles, herbs; the bicycle beside it
    6 telephones   the sawn-off end of a shipping container   CARGA 1, SUERTE 2                                 lit screens, strings of lottery tickets
"""
import numpy as np

from parts import animals, cloth, props
from parts.furniture import umbrella
from parts.marine_more import fishbox
from parts.wear import stain
from parts.yard_more import tyres
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_goods as goods
from . import rosa_street_roofs as tops
from . import rosa_street_stalls2 as more
from . import shacks_fruit as fruit
from . import shacks_things as things

LOW = -.3


@model("sol_market_stall_{:02d}", range(1, 7), dirt=1.)
def market_stall(m, n):
    """One of six trades."""
    (mangoes, fish, shirts, more.pans, more.remedies, more.telephones)[n - 1](m)


def trestle(m, x0, x1, y0, y1, z, legs=(0., 1.), tint="tan", top="ply", thick=.03, spread=.1):
    """A board on crossed legs."""
    for t in legs:
        x = x0 + .12 + (x1 - x0 - .24) * t
        for s in (-1, 1):
            beam(m, "bare", (x + .025 * s, (y0 + y1) / 2 + s * ((y1 - y0) / 2 + spread * .3), -.12), (x + .025 * s, (y0 + y1) / 2 - s * (y1 - y0) * .42, z - .01), .045, .06, bevel=0, tint=tint, vary=.1)
    box(m, top, (x0, y0, z - thick), (x1, y1, z), bevel=0, tint=tint if top != "paint" else None)


# 1: fruit ----------------------------------------------------------------------------------------------------------

def mangoes(m):
    """Poles out of the hedge, and the whole garden on three sloping trays."""
    spots = ((-1.36, 1.06, 2.06), (1.38, 1.04, 2.14), (1.34, -1.08, 2.36), (-1.38, -1.06, 2.4))
    for x, y, z in spots:
        bits.pole(m, (x + m.rnd(-.05, .05), y, LOW), (x, y, z), .05, .06, m.pick(("tan", "sand", "#9a8468")), knots=2)
    bits.pole(m, (-1.5, 1.05, 2.0), (1.5, 1.03, 2.08), .034, .03, "sand", knots=1, taper=.9), bits.pole(m, (-1.5, -1.07, 2.34), (1.48, -1.08, 2.3), .034, .03, "tan", knots=1, taper=.9)
    for x, y, z in ((-1.37, 1.06, 2.02), (1.37, 1.04, 2.07)):
        bits.lashing(m, (x, y, z), .06, 3)
    corners = [(-1.58, 1.3, 2.0), (1.56, 1.28, 2.07), (1.5, -1.2, 2.36), (-1.54, -1.18, 2.42)]
    tops.awning(m, corners, .17, "#d9813a", ties=[(x, y, z - .18) for x, y, z in spots], patch=("aloha", "teal"))
    _trays(m), _hanging_fruit(m), _round_the_fruit(m)
    tops.bulb(m, .0, .3, 1.96, .2, to=(1.34, -1.05, 2.05))


def _trays(m):
    """Three sloping trays on trestles, and a shelf behind them for what rolls."""
    for x in (-1.28, 1.28):
        beam(m, "bare", (x, .05, .78), (x, 1.12, .42), .05, .07, bevel=0, tint="tan")
        beam(m, "bare", (x, .12, LOW), (x, .12, .78), .05, .07, bevel=0, tint="tan"), beam(m, "bare", (x, 1.05, LOW), (x, 1.05, .45), .05, .07, bevel=0, tint="tan")
    for y, z in ((.2, .71), (1.02, .42)):
        beam(m, "bare", (-1.36, y, z), (1.36, y, z), .05, .06, bevel=0, tint="sand")
    for x, kind, w in ((-.92, "red", .8), (-.04, "green", .84), (.86, "papaya", .86)):
        fruit.tray(m, x, .62, .64, w, .86, kind, 20, .06)
    beam(m, "dock", (-1.42, -.06, .86), (1.42, -.04, .86), .3, .035, bevel=.004, cut=.6, tint="sand")
    for x in (-1.28, 1.28):
        beam(m, "bare", (x, -.06, LOW), (x, -.06, .845), .05, .06, bevel=0, tint="tan")
    for k in range(6):
        fruit.pineapple(m, -1.26 + .15 * k, -.02 - .1 * (k % 2), .88, .95)
    lathe(m, "wicker", [(.13, 0), (.19, .09), (.18, .1), (.12, .03), (0, .03)], .02, -.05, .88, 10, limit=60)
    for k in range(9):
        things.fruit(m, .02 + .1 * np.cos(k * 2.4) * (k > 0), -.05 + .1 * np.sin(k * 2.4) * (k > 0), .93 + .05 * (k < 4), .042, ("#8fb13c", "#a9c24a")[k % 2], 6)
    with m.at(.62, -.05, .88):                                       # half a watermelon, and its knife
        lathe(m, "gloss", [(0, 0), (.1, .03), (.14, .1), (.145, .14)], 0, 0, 0, 12, limit=60, tint="#3f6a35"), lathe(m, "gloss", [(.145, .14), (.125, .142), (.12, .143), (0, .145)], seg=12, limit=60, tint="#c9433a")
        things.fruit(m, .33, .0, .0, .12, "#3f6a35", 9, 1.25)
    fruit.card(m, -.92, 1.0, .66, "mango", "2"), fruit.card(m, .06, .97, .67, "de ayer", "1", "#d9e4d0"), fruit.card(m, .98, 1.0, .66, "papaya", "3", "#f6ecd4", ("bottle", "red"))


def _hanging_fruit(m):
    """Plantains, the scale and the sign, all from one pole."""
    for x, n, paint in ((-1.1, 5, "#9db544"), (-.72, 4, "#d9b83c"), (1.1, 5, "#9db544")):
        goods.bananas(m, x, .98, 2.02 + .03 * x, n, 1.05, paint)
    goods.scale(m, .5, 1.03, 2.03, "#3f7f8a", .24)
    with m.along((1.3, 1.07), (-1.3, 1.07)), m.at(1.45, -.05, 0):
        bits.placard(m, 0, 1.84, 1.25, .27, (("MANGO DE HOY", .17, "#b3372c", "slab"),), "#f2d15a", -1.5, 0, "paint")
        for s in (-.5, .5):
            rod(m, "rope", (s, 0, 1.97), (s, .04, 2.06), .005, 4, end="none")


def _round_the_fruit(m):
    """Green coconuts in a heap with the blade that opens them, crates under the trays and behind, a seat, and a bedspread at the back against the sun."""
    spots = [(-1.22, 1.3, .1), (-.97, 1.33, .1), (-.74, 1.25, .1), (-1.13, 1.1, .1), (-.87, 1.11, .1), (-1.07, 1.23, .26), (-.86, 1.21, .25), (-.47, 1.38, .1)]
    ready = fruit.kits(m, "coconut", 4)
    m.place(ready[0], [(x, y, z - .108, m.rnd(0, 360), m.rnd(.9, 1.05)) for x, y, z in spots[::2]], vary=.1), m.place(ready[1], [(x, y, z - .108, m.rnd(0, 360), m.rnd(.9, 1.05)) for x, y, z in spots[1::2]], vary=.1)
    fruit.crate(m, .95, .55, 0, 4, kind="avocado"), fruit.crate(m, .3, .5, 0, -6, kind="lime"), fruit.crate(m, -.55, .45, 0, 3)
    fruit.crate(m, -1.05, -.82, 0, 12), fruit.crate(m, -1.03, -.84, .28, -5, kind="red"), fruit.upturned(m, .15, -1.02, 0, 8, ends="#3f7f8a")
    cloth.cushion(m, .15, -1.02, .35, .4, .34, .06, "roses", None, 8, plain=True)
    with m.at(.72, -1.09, 2.27):
        cloth.sheet(m, cloth.over(m, 1.1, 1.5, .12, .035, 6, 9, .05)[::-1], "quilt")
    goods.radio(m, 1.2, -.05, .88, 200, "#3f5f94")
    bits.basin(m, 1.1, -.72, 0, .2, .16, "#3f9f95", "#7f9aa0")
    for x, y, t in ((.5, 1.32, 20), (-.4, 1.25, 80), (.1, 1.2, 140)):
        with m.at(x, y, .006, turn=t):
            m.quads("foam", [[(-.06, -.02, 0), (.05, -.03, 0), (.07, .01, .012), (-.05, .03, 0)]], tint="#8fa04a")


# 2: fish -----------------------------------------------------------------------------------------------------------

def fish(m):
    """A counter of ply with a tray of ice in it, and a roof of whatever tin there was. She sells what the boats brought."""
    paint = "#4fa79d"
    for x in (-1.36, 1.36):
        beam(m, "paint", (x, -1.1, LOW), (x, -1.1, 2.3), .08, .08, bevel=.005, cut=.6, tint=paint), beam(m, "paint", (x, 1.08, LOW), (x, 1.08, 1.98), .08, .08, bevel=.005, cut=.6, tint=paint)
        beam(m, "bare", (x, -1.3, 2.36), (x, 1.34, 1.97), .05, .08, bevel=0, tint="tan")
    for y in (-1.1, 0, 1.1):
        beam(m, "bare", (-1.5, y, 2.395 - .148 * (y + 1.3)), (1.5, y, 2.395 - .148 * (y + 1.3)), .05, .05, bevel=0, tint="tan")
    slope = [(1.58, 1.42, 2.03), (-1.58, 1.42, 2.03), (-1.58, -1.36, 2.44), (1.58, -1.36, 2.44)]
    tops.tin(m, slope, mix=(("rust", None, .4), ("seam", "#4f9a94", .25), ("duct", "#8f8c84", .25)), age=.8)
    tops.loads(m, slope, (("block", .6, 2.3), ("board", 2.1, .9)))
    _ice(m), _under_the_tin(m), _behind_the_fish(m)


def _ice(m):
    """The counter: a face with painted waves, a tray that leans to the street, ice, and the catch by kinds."""
    box(m, "gloss", (-1.4, .1, .1), (1.4, 1.02, .66), bevel=.006, hide="t", tint="#e9e4d2"), box(m, "gloss", (-1.4, .1, .655), (1.4, .16, .8), bevel=.004, hide="b", tint="#e9e4d2")
    m.quads("ply", [[(-1.4, .1, .655), (1.4, .1, .655), (1.4, 1.02, .655), (-1.4, 1.02, .655)]])
    box(m, "cinder", (-1.34, .2, LOW), (1.34, .95, .1), bevel=0, hide="bt", tint="#8f8a80")
    with m.along((1.4, 1.02), (-1.4, 1.02)):
        for row, ink in ((.15, "#2f6f8a"), (.23, "#4fa79d")):
            t = np.linspace(.03, 2.77, 57)
            wave = .035 * np.abs(np.sin(t * 7 + row * 20))
            m.grid("wallpaint", np.stack([np.stack([t, 0 * t - .003 - row * .01, 0 * t + .11 + (row - .15)], -1), np.stack([t, 0 * t - .003 - row * .01, row + wave], -1)]), tint=ink)
        bits.words(m, "LO QUE HAY", 1.4, .405, 2.0, .16, "#b3372c", "slab", -.008)
    with m.at(0, .56, .74, tip=-14):
        for a, b in (((-1.44, -.52, -.09), (1.44, -.48, .07)), ((-1.44, .48, -.09), (1.44, .52, .05)), ((-1.44, -.48, -.09), (-1.4, .48, .07)), ((1.4, -.48, -.09), (1.44, .48, .07))):
            box(m, "zinc", a, b, bevel=.003)
        m.quads("zinc", [[(-1.44, .5, -.085), (1.44, .5, -.085), (1.44, -.5, -.085), (-1.44, -.5, -.085)]])
        x, y = np.meshgrid(np.linspace(-1.4, 1.4, 49), np.linspace(-.48, .48, 18))
        rough = m.dice.normal(0, .011, x.shape)
        m.grid("foam", np.stack([x + m.dice.normal(0, .008, x.shape), y + m.dice.normal(0, .008, x.shape), .0 + rough], -1), tint="#dfeaec", vary=.06)
        kits = {k: [goods.fishkit(m, k) for _ in range(2)] for k in ("snapper", "jack", "parrot", "sardine", "grunt")}
        goods.fish_shower(m, kits["snapper"], -1.06, .02, .012, .6, .84, (.13, .28), False)
        goods.fish_shower(m, kits["parrot"], -.5, .2, .012, .42, .4, (.13, .3), False), goods.fish_shower(m, kits["grunt"], -.5, -.25, .012, .44, .36, (.1, .2), False)
        goods.fish_shower(m, kits["jack"], .08, .02, .012, .6, .84, (.14, .36), False, turn=78)
        for k in range(44):
            a, b = m.rnd(-.24, .24), m.rnd(-.22, .2)
            m.place(kits["sardine"][k % 2], [(.72 + a, .18 + b, .012 + .06 * max(0, 1 - (a * a + b * b) * 22) + .0008 * k, m.rnd(-35, 35) + 60)], vary=.1)
        m.place(goods.fishkit(m, "barracuda"), [(.82, -.31, .015, 4), (.84, -.2, .02, -3, .85)])
        for s in (-1, 1):                                                 # cheeks, so that one doesn't look in under the tray
            box(m, "gloss", (s * 1.38 - .015, -.47, -.3), (s * 1.38 + .015, .46, -.085), bevel=0, tint="#e9e4d2")
        for k in range(5):
            _lobster(m, 1.18 + .07 * (k % 2), -.16 + .14 * k, .02, -100 + 12 * (k % 3))
        fruit.card(m, -1.06, .5, .06, "pargo", "6", tip=14), fruit.card(m, .74, .5, .06, "sardina", "1", "#d9e4d0", tip=14), fruit.card(m, .06, .5, .06, "fresco?", "casi", "#f2d15a", tip=14)


def _lobster(m, x, y, z, turn):
    """A spiny lobster: a jointed tail, a shell, and two long feelers. 110 triangles."""
    with m.at(x, y, z, turn=turn):
        tube(m, "gloss", [(-.15, 0, .02), (-.1, 0, .03), (-.02, 0, .035), (.06, 0, .04), (.11, 0, .03)], (.012, .028, .034, .04, .018), 6, tint="#a8502c", vary=.1)
        m.quads("gloss", [[(-.13, -.02, .016), (-.13, .02, .016), (-.21, .05, .01), (-.21, -.05, .01)]], tint="#8a3a22")
        for s in (-1, 1):
            tube(m, "gloss", [(.1, s * .012, .04), (.2, s * .05, .07), (.3, s * .05, .03)], (.006, .004, .002), 3, tint="#8a3a22")
            for k in range(3):
                rod(m, "gloss", (.05 - .035 * k, s * .03, .03), (.07 - .06 * k, s * .09, .006), .004, 3, end="none", tint="#c98a3a")


def _under_the_tin(m):
    """What hangs under the roof, and the board along its edge."""
    goods.scale(m, .45, .3, 2.1, "#b3372c", .34, goods.fishkit(m, "grunt"))
    goods.strung_fish(m, (-1.3, -1.02, 2.12), (-.1, -1.02, 2.1), 6, "jack")
    tops.bulb(m, -.5, .35, 2.1, .32, to=(-1.36, -1.1, 2.25))
    with m.along((1.4, 1.14), (-1.4, 1.14)):
        beam(m, "paint", (.1, -.0, 1.86), (2.7, 0, 1.86), .17, .022, up=(0, -1, 0), bevel=.003, cut=.6, tint="#f2d15a")
        bits.words(m, "PESCAO FRESCO (HOY)", 1.4, 1.86, 2.3, .105, "navy", "slab", -.014)


def _behind_the_fish(m):
    """The board where they are cleaned, the boxes that go back to the boats, the hose, and the one who waits."""
    trestle(m, -1.42, -.62, -.95, -.38, .84, tint="#bfb8a4")
    with m.at(-1.02, -.66, .84, turn=0):
        box(m, "plastic", (-.3, -.2, 0), (.3, .2, .03), bevel=.005, tint="#e6e2d6"), stain(m, "blot", .05, .2, .4, .34, .8, .032, "#9a4a3c", flat=True)
        m.place(goods.fishkit(m, "snapper"), [(-.05, .02, .032, 12)]), rod(m, "varnish", (.16, -.08, .045), (.26, -.12, .045), .012, 5)
        m.quads("chrome", [[(.16, -.065, .046), (-.06, .0, .046), (-.02, -.045, .046), (.16, -.095, .046)]])
    fishbox(m, .98, -.62, 0, tint="#c8443a", ice=True), fishbox(m, .98, -.62, .29, .75, .45, .28, 4, "#3f6f9f", ice=True)
    m.place(goods.fishkit(m, "jack"), [(.85, -.6, .54, 30), (1.08, -.66, .545, -20)])
    fishbox(m, .9, -1.1, 0, tint="#e0b040"), props.prop(m, "stool_white", -.35, -1.0, 0, 20, tint="#4fa79d", light=True)
    bits.basin(m, -1.15, -.75, 0, .22, .2, "#2f3f4a", "#7a3a34")
    animals.cat(m, 1.08, 1.34, 0, 200, "sitting", "ginger")
    stain(m, "blot", 0, 1.35, 2.2, .6, .6, .006, tint="#5f6a66", flat=True)


# 3: cloth and shirts ------------------------------------------------------------------------------------------------

def shirts(m):
    """One umbrella that was made for a beach and mended with what she sells, a table heaped with cloth, and the shirts of a team that has yet to win."""
    with m.at(.05, .02, 0, lean=3):
        umbrella(m, 0, 0, 0, 1.5, 2.45, "round", ("#d9487a", "#f2c84a"), foot=False, plain=False)
    m.still = True
    tyres(m, 2, .05, .02, 0, .3, .17, seg=12), lathe(m, "concrete", [(.16, .28), (.05, .31), (0, .31)], .05, .02, 0, 10, limit=60)
    m.still = False
    _cloth_table(m), _rails(m), _behind_the_cloth(m)


def _cloth_table(m):
    """Cloth by the yard in piles, each pile leaning its own way, and a wire basket of socks."""
    trestle(m, -1.1, 1.1, .32, 1.08, .74, (0., .5, 1.))
    with m.at(0, .7, 0):
        cloth.tablecloth(m, 2.2, .76, .742, .42, "palms", "#2f7f78")
    piles = ((-.82, ("flowers", "gingham", "madras", "aloha", "roses")), (-.28, ("aloha", "plain", "bluecheck", "palms")), (.28, ("roses", "aloha", "plain", "madras", "flowers", "gingham")))
    paints = ("coral", "mustard", "#3f7fb5", "#8f3a6a", "seafoam", "#d98a3a")
    for x, kinds in piles:
        z = .752
        for k, what in enumerate(kinds * 2 if x < .2 else kinds):
            t = m.rnd(.045, .075)
            goods.bolt(m, x + m.rnd(-.02, .02), .84 + m.rnd(-.02, .02), z, .48, .34, t, what, paints[(k + int(x * 10)) % 6], m.rnd(-5, 5))
            z += t
    with m.at(.8, .82, .755, tip=-16):                                # the shirts of the team, folded, on a tray
        box(m, "ply", (-.24, -.2, 0), (.24, .2, .02), bevel=0)
        for k, (tint, number) in enumerate((("pink", "7"), ("#3f8f7a", "10"), ("#f2c84a", "9"))):
            with m.at(.0, .0, .02 + .05 * k, turn=(-6, 5, -2)[k]):
                box(m, "smooth", (-.17, -.15, 0), (.17, .17, .048), bevel=.014, hide="b", tint=tint)
                if k == 2:
                    with m.at(0, 0, .049, tip=-90), m.at(turn=180):
                        bits.words(m, number, 0, .01, .2, .2, "navy", "block", -.002)
    fruit.card(m, -.28, 1.05, .8, "la vara", "4"), fruit.card(m, .82, 1.07, .82, "camiseta", "8", "#f2d15a")


def _rails(m):
    """Two rails of water pipe, one each side, so that the stall is a room of shirts."""
    teams = ((("7", "pink", "navy"), ("10", "#3f8f7a", "cream"), ("9", "#f2c84a", "navy"), ("5", "pink", "navy")), (("11", "#3f7fb5", "cream"), ("3", "#f2c84a", "navy"), ("8", "#b3372c", "cream"), ("1", "charcoal", "#f2c84a")))
    for s, shirts_ in zip((-1, 1), teams):
        x = s * 1.34
        for y in (-.8, .68):
            rod(m, "zinc", (x, y, 0), (x, y, 1.74), .018, 6), rod(m, "zinc", (x - .2, y, .02), (x + .14, y, .02), .018, 6)
        rod(m, "zinc", (x, -.86, 1.74), (x, 1.12, 1.74), .018, 6)
        for k, (number, tint, ink) in enumerate(shirts_):
            y = (1.05, .44, .05, -.34)[k]                                 # the first hangs before the pipe and looks at the street
            tube(m, "iron", [(x, y, 1.75), (x + .02, y, 1.77), (x + .03, y, 1.73), (x, y, 1.68)], .004, 4, end="none", tint="black")
            with m.at(x, y, 1.665, turn=90 + s * (30 if k else 78) + m.rnd(-8, 8)):
                bits.numbered(number, tint, ink, k % 4)(m), rod(m, "bare", (-.2, 0, -.02), (.2, 0, -.02), .008, 4, tint="tan")


def _behind_the_cloth(m):
    """Lengths of cloth hung behind her to be seen from the road, rolls in a drum, sacks that were her suitcase."""
    for x in (-1.05, .98):
        rod(m, "zinc", (x, -1.12, LOW), (x, -1.12, 1.76), .02, 6)
    rod(m, "zinc", (-1.2, -1.12, 1.76), (1.15, -1.12, 1.76), .018, 6)
    for x, w, what, tint, low in ((-.72, .62, "flowers", None, 1.25), (.0, .7, "aloha", "#c8443a", 1.1), (.66, .5, "madras", None, 1.38)):
        with m.at(x, -1.12, 1.76):
            cloth.sheet(m, cloth.over(m, w, low, .25, .02, 6, 9, .05)[::-1], what, tint)
    props.prop(m, "stool_white", -.55, -.55, 0, 15, tint="#c8443a", light=True)
    with m.at(.62, -.62, 0):
        lathe(m, "wicker", [(.16, 0), (.2, .38), (.18, .38), (.15, .03), (0, .03)], seg=10, limit=60)
        for k, (tint, high) in enumerate((("coral", .95), ("mustard", .82), ("#3f7fb5", .9), ("seafoam", .75), ("#8f3a6a", .86))):
            a = k * 1.256
            rod(m, "smooth", (.06 * np.cos(a), .06 * np.sin(a), .04), (.13 * np.cos(a), .13 * np.sin(a), high), .038, 8, tint=tint)
    for k in range(12):                                                # sandals in pairs on a mat before the table
        with m.at(-.95 + .17 * (k // 2) + .035 * (k % 2), 1.3 + .02 * (k // 2 % 2), .012, turn=90 + m.rnd(-7, 7) * (1 + k % 2)):
            tint = ("#d9487a", "#3f7fb5", "#f2c84a", "#3f9f78", "#e07a3a", "charcoal")[k // 2]
            tube(m, "foam", [(-.12, 0, .01), (-.03, .0, .008), (.06, 0, .012), (.12, 0, .012)], (.026, .024, .036, .02), 6, tint=tint), tube(m, "plastic", [(-.02, -.035, .02), (.05, 0, .05), (-.02, .035, .02)], .007, 4, tint="white")
    m.quads("wicker", [[(-1.08, 1.13, .008), (.04, 1.13, .008), (.04, 1.47, .008), (-1.08, 1.47, .008)]], tint="sand")
    tops.bulb(m, .05, .42, 1.96, .22, to=(.07, .03, 2.1))
    bits.crumple(m, -.2, -.82, 0, .24, .2, "#3f7fb5", "madras"), bits.sack(m, .98, -.8, 0, .44, .5, "#c9b894")
