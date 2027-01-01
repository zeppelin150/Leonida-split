"""The streets and yards of Isla Rosa: washing lines and the white sheet on a pole. Its stalls, cook sheds, latrines and soup kitchen are in the files beside
this one (rosa_street_*.py).

    line            what holds it up                      what hangs on it                          what stands under it
    1 laundress     two T-posts, a forked prop            a hotel's sheets, towels, pillowcases     zinc tub with its board, two baskets
    2 mother        crossed poles at both ends            a team's pink kit, a row of nappies       a red plastic bowl, a ball, a child's chair
    3 carpets       pipes in drums full of concrete       rugs on a low bar, work clothes above     beater, broom, a stool with the radio
"""
import math

import numpy as np

from parts import cloth, furniture_light, gardens, props
from parts.fittings import hoop
from parts.military import sandbags
from parts.wear import patches, stain
from parts.yard_more import drum, tyres
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_goods as goods

LOW = -.4          # how deep posts go: yards slope


@model("sol_washing_line_{:02d}", range(1, 4), dirt=.9)
def washing_line(m, n):
    """One of three yards."""
    (laundress, team, carpets)[n - 1](m)


# 1: she washes for the hotel in town -----------------------------------------------------------------------------

def laundress(m):
    """Three full lines of somebody else's linen, so heavy that the middle one needs a pole under it."""
    for s, lean in ((-1, .07), (1, -.02)):
        _tee(m, s * 3.08, lean, 2.0)
    band = {"stripes": "ends", "second": "blue"}
    towels = [("towel", "plain", "white", 1., band)] * 3 + [("sheet", "roses", None)] + [("towel", "plain", "white", 1., band)] * 2 + [("towel", "plain", "pink", 1., band)]
    stained = ("clean", "white", "#ecd6d2", "#e3b3b2", None, "#dd9fa2", "#ecd0cc", "clean")          # the red shirt went in with the hotel's pillowcases
    cases = [("case", "plain", p, 1.1) if p else ("shirt", "tee", "#98262a") for p in stained]
    bits.washing(m, (-3.02, .78, 2.04), (3.08, .78, 2.05), .15, cases, edge=.4)
    top = 1.99
    bits.washing(m, (-3.02, 0, 2.03), (.15, .02, top), .1, [("sheet", "plain", "white"), ("sheet", "plain", "haint")], edge=.1)
    bits.washing(m, (.15, .02, top), (3.08, 0, 2.05), .09, [("sheet", "plain", "clean"), ("cloth", "plain", "white", .9)], edge=.2)
    bits.washing(m, (-3.02, -.78, 2.04), (3.08, -.78, 2.05), .17, towels, edge=.25)
    foot = (.42, .34, LOW * .1)
    bits.pole(m, foot, (.15, .02, top - .03), .024, .02, "sand", knots=1, taper=.8)
    for s in (-1, 1):
        rod(m, "bare", (.15, .02, top - .05), (.15 + s * .035, .02, top + .07), .01, 5, tint="sand")
    _washplace(m)
    _ironed(m)


def _tee(m, x, lean, top):
    """An old house beam on end with an arm across it, held by two struts and a few nails; the arm has split and is bound with wire."""
    turn = 1 if x > 0 else -1
    beam(m, "dock", (x + lean, 0, LOW), (x, 0, top + .1), .1, .11, bevel=.008, cut=.5, vary=.08)
    with m.at(x, 0, top, lean=math.degrees(math.atan(-lean / (top - LOW)))):                 # what is left of the house's paint
        for side in (0, 180):
            with m.at(turn=side):
                patches(m, "chips", -.045, .045, .15 - top, -.5, .75, -.0565, "seafoam", cut=.3)
    beam(m, "dock", (x + turn * .07, -.98, top + .01 - lean * .4), (x + turn * .07, .97, top + .04 + lean * .4), .05, .09, bevel=.006, cut=.5, vary=.1)
    for s in (-1, 1):
        beam(m, "bare", (x + turn * .068, s * .05, top - .42), (x + turn * .068, s * .5, top), .035, .06, bevel=0, tint="tan")
        bits.lashing(m, (x + turn * .07, s * .78, top + .025 + s * .32 * lean), .056, 4, "grey", up=(0, 1, 0))


def _washplace(m):
    """Her tub on two blocks with the ridged board in it, the soap, and what is waiting."""
    for s in (-1, 1):
        box(m, "cinder", (-1.15 + s * .2 - .1, .32, 0), (-1.15 + s * .2 + .1, .72, .2), bevel=.004)
    bits.tub(m, -1.15, .52, .2, .36, .27)
    with m.at(-1.1, .68, .27, tip=-16):                     # the board
        for s in (-1, 1):
            beam(m, "bare", (s * .15, 0, 0), (s * .15, 0, .6), .03, .03, bevel=0, tint="sand")
        box(m, "bare", (-.14, -.012, .44), (.14, .012, .58), bevel=.003, tint="sand")
        ridge = np.array([[(x, .007 * (-1) ** k, .06 + .38 * k / 13) for x in (-.14, .14)] for k in range(14)])
        m.grid("zinc", ridge, None, ridge[..., (0, 2)]), m.grid("zinc", ridge[:, ::-1], None, ridge[..., (0, 2)])
    box(m, "smooth", (-.72, .42, 0), (-.5, .62, .16), bevel=.01, tint="#4f7fb0"), box(m, "smooth", (-.66, .47, .16), (-.55, .56, .2), bevel=.012, tint="butter")
    bits.pegbasket(m, 1.15, .62, .3, .3, ("white", "haint", "white"))
    bits.pegbasket(m, -2.1, -.45, .26, .26, ("clean", "white"), 40)
    stain(m, "mud", -1.1, .4, 1.9, 1.3, .55, .004, flat=True)


def _ironed(m):
    """What is done already: the hotel's sheets folded on one of its own boxes, and the iron that did them."""
    with m.at(2.2, .62, 0, turn=-9):
        box(m, "bare", (-.29, -.19, 0), (.29, .19, .4), bevel=.006, hide="b", tint="sand")
        with m.along((.29, .19), (-.29, .19)):
            bits.words(m, "HOTEL", .29, .2, .4, .11, "navy", "heavy")
        for k, paint in enumerate(("white", "haint")):
            goods.bolt(m, .08 - .01 * k, 0, .4 + .06 * k, .36, .3, .06, "plain", paint)
        with m.at(-.2, -.02, .44, turn=12):
            with m.at(tip=-90):
                plate(m, "iron", [(-.045, -.08), (.045, -.08), (.05, 0), (.03, .06), (0, .1), (-.03, .06), (-.05, 0)], .039, back=False, tint="charcoal")
            tube(m, "varnish", [(0, -.065, -.004), (0, -.07, .06), (0, .035, .06), (0, .045, -.004)], .01, 5, tint="brown")


# 2: eleven boys and a baby ------------------------------------------------------------------------------------------

def team(m):
    """The kit of the pitch on La Cancha, pink as the island's name, the day after the match; and behind it what the baby needs."""
    ends = [_shears(m, -2.95, .02, 2.08, 9), _shears(m, 2.95, -.02, 2.14, -14)]
    shirts = [bits.numbered(k, "#d9587f", "#f2ead6") for k in ("7", "10", "4", "9", "2")]
    shorts, both = ("shorts", "plain", "navy"), (bits.socks("#d9587f", "navy"), None, None)
    kit = [(shirts[0], None, None), shorts, (shirts[1], None, None), both, (shirts[2], None, None), shorts, (shirts[3], None, None), both, shorts, (shirts[4], None, None)]
    bits.washing(m, ends[0] + (0, .62, 0), ends[1] + (0, .6, .02), .2, kit, edge=.24)
    nappies = [("case", "plain", p, .82) for p in ("clean", "white", "clean", "clean", "white", "clean", "white")]
    small = [("shirt", "madras", None, .56), ("dress", "flowers", None, .6), ("shirt", "tee", "yellow", .5)]
    bits.washing(m, ends[0] + (.03, -.02, .03), ends[1] + (-.02, .0, .02), .22, nappies + small, edge=.2)
    bits.washing(m, ends[0] + (0, -.64, -.02), ends[1] + (0, -.62, -.01), .18,
                 [("trousers", "jeans", "blue"), ("sheet", "flowers", None), ("trousers", "jeans", "sand"), ("dress", "gingham", None), ("cloth", "bluecheck", None), ("shirt", "aloha", "teal")], edge=.24)
    _yardlife(m)


def _shears(m, x, y, top, lean):
    """Two poles crossed near the top and bound, and a stick laid in the fork for the three lines. Gives back the place of the middle line."""
    out = 1 if x > 0 else -1
    for s in (-1, 1):
        bits.pole(m, (x + out * .02 * s, y + s * .74, LOW * .3), (x + .03 * s, y - s * .17, top + .16), .038, .035, ("tan", "sand")[s > 0], knots=2, taper=.7)
    bits.lashing(m, (x, y, top - .07), .075, 6, "orange")
    bits.pole(m, (x, y - .9, top + .015), (x, y + .92, top + .05), .028, .015, "tan", knots=0, taper=.9)
    stake = (x + out * .2, y + .35 * out, .0)
    bits.guy(m, (x, y, top), stake, .02, tint="orange")
    return np.array([x - out * .03, y, top + .0])


def _yardlife(m):
    """What lies about under the line."""
    bits.basin(m, -.9, .2, 0, .36, .17, "#c8443a", "#b9c6c9"), bits.basin(m, 1.75, .75, .0, .27, .13, "#3f7fb5", tip=0)
    bits.crumple(m, 1.75, .75, .07, .22, .13, "#d9587f"), bits.crumple(m, 1.84, .7, .13, .13, .09, "navy")
    props.prop(m, "ball", .35, .86, 0, tint="#efe6d6", light=True)
    furniture_light.chair(m, -1.75, -.1, 0, 200, "yellow", "garden", stuff="plastic")
    with m.at(-1.75, -.1, .42):
        bits.crumple(m, 0, 0, .025, .17, .1, "white")
    for k in range(5):                                      # pegs that fell
        x, y = m.rnd(-2, 2), m.rnd(-.3, .8)
        beam(m, "plastic", (x, y, .008), (x + .05, y + m.rnd(-.03, .03), .008), .012, .014, bevel=0, tint=m.pick(("red", "yellow", "sky")))


# 3: the day the carpets go out ---------------------------------------------------------------------------------------

def carpets(m):
    """Pipes set in oil drums full of concrete: one line for work clothes, and a bar that carries three rugs while the dust is beaten out of them."""
    for x, paint, turn in ((-2.9, "#3f6f63", 20), (2.92, None, 200)):
        drum(m, x, -.3, 0, paint, turn=turn, fill="concrete", rusty=.8, plain=True)
        rod(m, "zinc", (x, -.3, .8), (x + .02, -.3, 2.1), .03, 8), rod(m, "zinc", (x + .02, -.96, 2.06), (x + .02, .3, 2.1), .024, 7)
        hoop(m, (x + .02, -.3, 2.07), (0, 0, 1), .038, .012, "iron", 7, "black")
        rod(m, "zinc", (x, -.3, 1.3), (x, .55, 1.3), .024, 7), rod(m, "zinc", (x, .55, 1.33), (x * 1.02, .62, LOW * .5), .024, 7)
        hoop(m, (x, .55, 1.3), (0, 0, 1), .034, .012, "iron", 7, "black"), hoop(m, (x, -.3, 1.3), (0, 0, 1), .038, .012, "iron", 7, "black")
    rod(m, "zinc", (-3.1, .55, 1.345), (3.12, .55, 1.345), .026, 8, cut=2.)
    bits.rug_over(m, -1.95, .55, 1.345, 1.35, 1.12, .8, .036, "kilim")
    bits.rug_over(m, -.15, .55, 1.345, 1.5, 1.0, .95, .036, "ragrug")
    bits.rug_over(m, 1.72, .55, 1.345, 1.3, 1.16, .66, .036, "plain", "#a8452f", second="#e0b45a", stripes="across")
    work = [("trousers", "jeans", "navy"), ("shirt", "tee", "#3f6a8a"), ("trousers", "jeans", "charcoal"), ("shirt", "bluecheck", None), ("sheet", "quilt", None), ("trousers", "jeans", "blue"), ("shirt", "tee", "orange"), ("shorts", "jeans", "sky")]
    bits.washing(m, (-2.88, -.3, 2.1), (2.94, -.3, 2.1), .17, work, edge=.22)
    bits.washing(m, (-2.88, -.94, 2.07), (2.94, -.94, 2.07), .15, [("towel", "plain", "teal", 1., {"stripes": "down", "second": "cream"}), ("sheet", "plain", "mustard"), ("shirt", "palms", "olive"), ("cloth", "gingham", None), ("sheet", "plain", "coral")], edge=.3)
    _beating(m)


def _beating(m):
    """What he puts down when he goes to drink something: the cane beater, a stool with the radio, a broom, the dust itself."""
    with m.at(.72, .59, 1.31, tip=6, lean=8):                                    # a beater hangs over the bar between two rugs
        rod(m, "varnish", (0, 0, -.5), (0, 0, .1), .011, 5, tint="gold")
        for r, drop in ((.1, -.62), (.06, -.6)):
            a = np.linspace(0, 2 * math.pi, 11)
            tube(m, "varnish", np.stack([r * np.cos(a), .006 * np.cos(3 * a), drop + r * 1.15 * np.sin(a)], -1), .008, 4, end="none", tint="gold")
    with m.at(2.3, .88, 0, turn=14):
        props.prop(m, "stool_white", tint="seafoam", light=True), props.prop(m, "radio", 0, 0, .58, turn=8, size=.75, light=True)
    with m.at(-2.55, -.3, 0, turn=180):
        props.broom(m, 0, 0, 0, tip=8)
    stain(m, "blot", -.3, .55, 4.8, 1.6, .28, .004, tint="sand", flat=True)


# nobody shoots here -----------------------------------------------------------------------------------------------------

@model("sol_white_flag_01", dirt=.9)
def white_flag(m, n):
    """A bed sheet nailed to a mast of two spliced poles. The mast is wired to a fence post that stands in a tyre full of concrete, and sandbags keep it there."""
    tyres(m, 1, 0, 0, -.02, .33, .21, seg=12)
    lathe(m, "concrete", [(.3, -.1), (.2, .15), (.12, .175), (0, .18)], seg=10, limit=70, tint="#a8a59c")
    beam(m, "dock", (.075, .0, .1), (.085, .0, 1.35), .075, .075, bevel=.006, cut=.6)
    bits.pole(m, (0, 0, LOW), (.01, .0, 2.7), .034, .02, "tan", knots=1, taper=.85)
    bits.pole(m, (-.045, .02, 2.2), (.0, .0, 4.58), .026, .03, "sand", knots=1, taper=.6)
    for z in (.5, 1.15):
        bits.lashing(m, (.035, 0, z), .085, 4, "grey")
    for z in (2.3, 2.6):
        bits.lashing(m, (-.02, .01, z), .058, 3, "orange")
    for x, y, z, turn, tip in ((-.46, .02, 0, 78, 0), (.43, -.1, 0, 104, 0), (-.05, -.34, .09, 4, 38)):
        sandbags(m, ((x, y, z),), turn, tip)
    _flowers(m)
    _sheet(m)


def _flowers(m):
    """Somebody was shot here all the same: geraniums in a milk tin, and a candle."""
    lathe(m, "tin", [(.05, 0), (.05, .13), (.045, .13), (.045, .1), (0, .1)], .2, .33, 0, 8, limit=60, tint="#c9ccc8")
    gardens.tuft(m, "geranium", ((.2, .33, .08),), .27, 3, .5, heads=False)
    goods.candle(m, -.08, .37, 0, "#b3372c", .19)


def _sheet(m):
    """The sheet, blown out a little, its free corner frayed; three words on it in boat paint."""
    t, s = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 13), indexing="ij")

    def skin(s, t):
        y = s * (.075 * np.sin(s * 7.4 + t * 1.8) + .035 * np.sin(s * 14 - t * 3)) + .02 * np.sin(t * 9) * s
        return np.stack([.012 + 1.5 * s - .05 * s * np.sin(t * 3.1), y, 4.46 - 1.16 * t - .2 * s ** 1.5 * (1 - .25 * t) + .012 * np.sin(s * 20) * s], -1)
    cloth.sheet(m, skin(s, t), "plain", "white", fold=.16)
    for k, z in enumerate((4.42, 4.05, 3.68, 3.33)):
        bits.lashing(m, (.005, 0, z), .033, 2, "orange")
    word = [[(q + (.75, .58)) / (1.5, 1.16) for q in letter] for letter in moved(lay("NO|DISPAREN", "marker", fit=(1.22, .74), fine=.05), .02, .02)]
    for side in (-1, 1):
        flat(m, "paint", [("navy", word)], over=lambda q, side=side: _on(skin, q, side))


def _on(skin, q, side):
    """Where the letters lie on the sheet, a hair off it on the side they are read from, and which way it looks there."""
    s, t = q[:, 0] if side < 0 else 1 - q[:, 0], 1 - q[:, 1]
    p = skin(s, t)
    n = np.cross(skin(s + .01, t) - p, skin(s, t + .01) - p)
    n = n / np.linalg.norm(n, axis=1, keepdims=True)
    n = n * np.sign(n[:, 1:2]) * side
    return p + n * .007, n
