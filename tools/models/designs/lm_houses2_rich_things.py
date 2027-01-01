"""What stands and hangs about the Millionaire's House: opal lamps, white wicker, a gramophone, the mast on its roof, and the kitchen door with the lime pies."""
import math

import numpy as np

from parts import cloth, fittings, gardens, plants, roofs, windows
from parts.mouldings import walk
from shop.mesh import unit
from shop.outline import circle, clip, rounded
from shop.solids import beam, box, lathe, rod, tube

from .lm_houses2_rich import BACK, CEILING, COPPER, FLOOR, FRONT, GREY, HAINT, HEAD, MAHOGANY, MID, NAVY, RX, STONE, TRIM, UPPER, WX, flat
from .lm_houses2_rich_porch import BEAM, LINE, LOOK, baluster, newel, run
from .lm_houses2_rich_roof import DB, DECK, DF, DX
from .lm_houses2_things import lettered

CANE, GOLD = "#f1ede2", "gold"
TOP = DECK + .19                                          # the boards of the platform on the roof


def things(m):
    lights(m)
    below(m)
    above(m)
    kitchen(m)
    shades(m)
    mast(m)
    lookout(m)


# lamps ----------------------------------------------------------------------------------------------------------------

def globe(m, x, y, z, drop=.55, r=.15):
    """A ball of opal glass on a brass rod: he made his own electricity before the town had any. 190 triangles."""
    lathe(m, "brass", [(0, -.045), (.03, -.04), (.07, -.012), (.075, 0)], x, y, z, 12, limit=50, tint=GOLD)
    rod(m, "brass", (x, y, z - .04), (x, y, z - drop + .03), .011, 6, end="none", tint=GOLD)
    lathe(m, "brass", [(.075, -.012), (.085, 0), (.06, .03), (.02, .05), (.0, .052)], x, y, z - drop, 12, limit=50, tint=GOLD)
    ball(m, x, y, z - drop - r * .88, r)


def ball(m, x, y, z, r, top=68):
    """Opal glass up to an angle of top; what holds it covers the rest, unless it stands on a post, where 90 closes it."""
    a = np.radians(np.linspace(-90, top, 9))
    lathe(m, "lamp", [(r * math.cos(t), r * math.sin(t)) for t in a], x, y, z, 14, limit=80)


def lights(m):
    """Three under the lower floor, one above the door upstairs."""
    for x, y, z, drop, r in ((0, 5.05, CEILING, .24, .17), (5.35, 4.95, CEILING, .55, .15), (-5.35, 4.95, CEILING, .55, .15), (0, 4.95, HEAD, .6, .15)):
        globe(m, x, y, z, drop, r)


# the verandas ---------------------------------------------------------------------------------------------------------

def wicker_chair(m, x, y, z, turn, pad=NAVY):
    """A round armchair of white cane with a cushion to sit on and one behind the back. 480 triangles."""
    a = np.radians(np.linspace(-128, 128, 13))
    top = .6 + .3 * np.clip(np.cos(a * .9), 0, 1) ** 1.3
    at = lambda r, h: np.stack([r * np.sin(a), -r * np.cos(a), np.broadcast_to(h, a.shape)], -1)
    with m.at(x, y, z, turn=turn):
        lathe(m, "wicker", [(.27, .0), (.3, .07), (.325, .38), (.3, .4), (0, .4)], seg=14, limit=50, tint=CANE)
        m.grid("wicker", np.array([at(.325, .38), at(.345, .5), at(.385, top)]), tint=CANE)
        m.grid("wicker", np.array([at(.3, .39)[::-1], at(.35, top)[::-1]]), tint=CANE)
        for k in (0, -1):                                  # the ends of the arms
            elbow, foot, heel, inner, outer = (at(r, h)[k] for r, h in ((.345, .5), (.325, .38), (.3, .38), (.35, top), (.385, top)))
            for q in ([elbow, foot, heel, inner], [elbow, inner, outer]):
                flat(m, "wicker", q if k else q[::-1], tint=CANE)
        tube(m, "wicker", at(.367, top + .008), .026, 5, tint=CANE)
        cloth.cushion(m, 0, .02, .39, .54, .54, .13, tint=pad, plain=True, soft=.3, pinch=.03)
        with m.at(0, -.2, .5, tip=72):
            cloth.cushion(m, 0, .17, -.06, .42, .36, .12, "plain", "white" if pad == NAVY else NAVY, plain=True)


def round_table(m, x, y, z, r=.36, high=.7):
    lathe(m, "wicker", [(.2, 0), (.22, .03), (.12, .2), (.1, .42), (.3, high - .05), (r, high - .03)], x, y, z, 14, limit=50, tint=CANE)
    lathe(m, "gloss", [(r * .6, high - .032), (r + .012, high - .03), (r + .015, high - .022), (r + .015, high - .004), (r + .005, high), (0, high)], x, y, z, 18, limit=40, tint=TRIM)


def glass(m, x, y, z, what="#dfe39a"):
    lathe(m, "gloss", [(.026, 0), (.034, .085), (0, .086)], x, y, z, 8, limit=50, tint=what)
    lathe(m, "glass", [(.029, 0), (.039, .125)], x, y, z, 8, limit=50, tint=(.8, .9, .9), fade=.35)


def pie(m, x, y, z, cut=False):
    """A lime pie in its tin: a crimped crust, pale custard, and cream round the edge. One has a slice out of it already. 190 triangles."""
    turn, sweep_ = m.rnd(0, 360), 310 if cut else 360
    lathe(m, "duct", [(.1, 0), (.134, .034)], x, y, z, 14, limit=50)
    crust = [(.13, .03), (.149, .035), (.15, .044), (.14, .054), (.122, .049)]
    if cut:
        lathe(m, "duct", [(.134, .034), (.1, .004), (0, .005)], x, y, z, 14, limit=50)
        for a, way in ((turn, 1), (turn + sweep_, -1)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            flat(m, "bare", [(x + c * r, y + s * r, z + h) for r, h in [(0, .006), (.1, .006), *crust, (0, .051)]][::way], tint="#e3d79a")
    for stuff, line, tint in (("bare", crust, "#d19a58"), ("gloss", [(.124, .047), (.06, .05), (0, .051)], "#dfe59b")):
        lathe(m, stuff, line, x, y, z, 14, limit=70, first=turn, sweep=sweep_, tint=tint)
    for k in range(7 if cut else 8):
        t = math.radians(turn + 20 + k * 42)
        lathe(m, "gloss", [(.022, 0), (.02, .012), (.008, .022), (0, .028)], x + .092 * math.cos(t), y + .092 * math.sin(t), z + .047, 6, limit=80, tint="#fbf8ee")


def gramophone(m, x, y, z, turn):
    """The horn is as big as a dustbin lid, and he owned one record."""
    with m.at(x, y, z, turn=turn):
        box(m, "varnish", (-.22, -.22, 0), (.22, .22, .05), bevel=.01, tint=MAHOGANY), box(m, "varnish", (-.2, -.2, .05), (.2, .2, .2), bevel=.006, tint=MAHOGANY)
        box(m, "varnish", (-.215, -.215, .2), (.215, .215, .225), bevel=.006, tint=MAHOGANY)
        lathe(m, "gloss", [(0, .24), (.15, .24), (.15, .247), (.045, .248)], 0, .02, 0, 16, limit=50, tint="black"), lathe(m, "gloss", [(.046, .249), (0, .249)], 0, .02, 0, 10, tint="red")
        tube(m, "brass", [(0, -.24, .1), (0, -.26, .36), (0, -.2, .46), (.02, -.05, .44), (.05, .03, .27)], .014, 6, tint=GOLD)
        with m.at(0, -.2, .44, tip=-52):
            line = [(.016, 0), (.022, .14), (.045, .3), (.095, .43), (.19, .53), (.3, .575)]
            lathe(m, "brass", line, seg=16, limit=80, tint=GOLD)
            lathe(m, "gloss", [(r - .006 * (h < .57), h + .002 * (h < .57)) for r, h in line[:0:-1]], seg=16, limit=80, tint=NAVY)


def tub(m, x, y, z, draw, w=.46, high=.46):
    """A white box for a little tree, with a panel in each side, balls on its corners, and four feet."""
    h = w / 2
    with m.at(x, y, z):
        box(m, "gloss", (-h, -h, .05), (h, h, high), bevel=.008, tint=TRIM, hide="b")
        for s in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            px, py = s[0] * (h - .01), s[1] * (h - .01)
            box(m, "gloss", (px - .035, py - .035, 0), (px + .035, py + .035, high + .03), bevel=.006, hide="b", tint=TRIM)
            lathe(m, "gloss", [(.014, 0), (.032, .025), (.03, .05), (0, .068)], px, py, high + .03, 7, limit=80, tint=TRIM)
        for k in range(4):
            with m.at(turn=90 * k), m.at(0, -h, 0):
                box(m, "gloss", (-h + .07, -.012, .13), (h - .07, .0, high - .07), bevel=.008, hide="f", tint=NAVY)
        flat(m, "soil", [(-h + .02, -h + .02, high + .002), (h - .02, -h + .02, high + .002), (h - .02, h - .02, high + .002), (-h + .02, h - .02, high + .002)], tint="#a89a86")
        with m.at(0, 0, high, turn=m.rnd(0, 360)):
            draw()


def topiary(m, high=1.25, r=.3):
    """A bare stem under a clipped ball."""
    rod(m, "bare", (0, 0, 0), (.01, 0, high - r), .022, 6, tint="#9a8a72")
    a = np.radians(np.linspace(-90, 90, 9))
    lathe(m, "leaves", np.stack([r * np.cos(a), high + r * np.sin(a)], -1), seg=12, limit=90, tint=(.82, .82, .82))
    out = unit(m.dice.normal(0, 1, (26, 3)))
    plants.cards(m, "button", (0, 0, high) + out * r * .9, unit(out + (0, 0, .5)), out + m.dice.normal(0, .5, out.shape), .13, fold=.3, tone=.9, centre=(0, 0, high), part=(.42, 1))


def below(m):
    """Two clipped trees beside the door, tea and pie in the round corner, music in the other, ferns between the columns."""
    for s in (1, -1):
        tub(m, s * 1.98, 4.22, FLOOR, lambda: topiary(m))
    with m.at(6.95, 4.75, FLOOR):
        round_table(m, 0, 0, 0), pie(m, -.1, .05, .7, cut=True), glass(m, .2, .1, .7), glass(m, .12, -.2, .7)
        wicker_chair(m, -.85, .05, 0, -78), wicker_chair(m, .6, -.72, 0, 42)
    with m.at(-6.9, 4.65, FLOOR):
        round_table(m, 0, 0, 0, .32, .62), gramophone(m, 0, 0, .62, 12)
        wicker_chair(m, .95, -.05, 0, 70)
    for x in (-5.4, -3.25, 3.25, 5.4):
        gardens.hanging_basket(m, x, FRONT + LINE - .05, BEAM, "fern", .34, .34, plain=True)
    with m.at(0, FRONT + .5, FLOOR):
        fittings.door_mat(m, 0, 0, .002, 1.2, .6, tint=NAVY, edge="#1f2f47")
    with m.along((WX, FRONT), (-WX, FRONT), FLOOR):
        fittings.doorbell(m, WX + 1.3, -.1, 1.25)
        lettered(m, *_plate(WX - 1.45, 1.75))


def _plate(x, z):
    """A brass plate on the flat column beside the door."""
    return rounded(.2, .15, .012, 2) + (x, z), [("1905", "roman", "#4b3413", x, z, .14, .07)], GOLD


def above(m):
    """A long chair, a bucket with a bottle in it, and the towel of somebody who has gone to look for a second glass."""
    with m.at(0, 0, UPPER):
        wicker_chair(m, 7.15, 4.9, 0, -48), wicker_chair(m, -6.1, 5.0, 0, 20, "white"), wicker_chair(m, -4.9, 4.9, 0, -24, "white")
        round_table(m, -5.5, 5.25, 0, .28, .55), glass(m, -5.45, 5.3, .55, "#efd9a0")
        with m.at(6.45, 5.25, 0):
            bucket(m)
        cloth.towel(m, 3.2, FRONT + LINE, .9, 0, .6, .6, .4, .04, tint="white", second=NAVY)
        for x in (-3.25, 3.25):
            gardens.hanging_basket(m, x, FRONT + LINE - .05, HEAD - .28 - UPPER, "fern", .32, .3, plain=True)


def bucket(m):
    """Champagne on ice, on a stand of its own."""
    lathe(m, "chrome", [(.15, 0), (.15, .012), (.03, .03), (.02, .06), (.02, .46), (.05, .5), (.085, .5), (.11, .7), (.118, .7), (.118, .71), (.1, .7), (.095, .66), (0, .66)], seg=14, limit=45)
    with m.at(.02, 0, .56, lean=16):
        lathe(m, "gloss", [(.042, 0), (.042, .17), (.016, .24), (.015, .28)], seg=9, limit=50, tint="#24402c"), lathe(m, "gloss", [(.0165, .245), (.018, .31), (0, .315)], seg=8, limit=50, tint=GOLD)


# the kitchen door -----------------------------------------------------------------------------------------------------

def kitchen(m):
    """A landing on the sunny side with a copper roof, steps that come down towards the street, and three pies on the sill."""
    with m.at(RX, -4.95, 0, turn=-90):                     # its front is +y now, the street on the left at -x
        a, b, out = -1.3, 1.7, 1.08
        box(m, "ashlar", (a, .0, -.6), (b, out - .05, STONE - .02), bevel=.01, hide="bt", tint="#d8d2c2")
        m.quads("dark", [[(a, 0, FLOOR - .062), (b, 0, FLOOR - .062), (b, out - .05, FLOOR - .062), (a, out - .05, FLOOR - .062)]], tint="black")          # below the joints of the boards
        xs = np.linspace(a - .03, b + .03, 25)
        for x0, x1 in zip(xs, xs[1:]):
            box(m, "gloss", (x0 + .002, 0, FLOOR - .06), (x1 - .002, out, FLOOR - .02), bevel=0, hide="bk" + "l" * int(x0 > xs[0]) + "r" * int(x1 < xs[-1]), tint=GREY, vary=.05)
        box(m, "gloss", (a - .02, out - .04, STONE - .02), (b + .02, out - .015, FLOOR - .06), bevel=.004, hide="t", **LOOK)
        for x in (a - .0, b - .025):
            box(m, "gloss", (x, .02, STONE - .02), (x + .025, out - .04, FLOOR - .06), bevel=.004, hide="kft", **LOOK)
        for k in range(5):
            x, z = a - .29 * k, FLOOR - .17 - .15 * k
            box(m, "stone", (x - .29, .06, -.3), (x, out - .06, z), bevel=.012, hide="bk", tint="#d9d4c8")
        _kitchen_rail(m, a, b, out)
        _kitchen_roof(m, a - .12, b + .12, out + .14)
        _sill(m, .0)


def _kitchen_rail(m, a, b, out):
    kit, y = baluster(.65, False), out - .09
    for line, cuts in (([(b - .07, y), (a + .07, y)], (.1, .1)), ([(b - .07, .03), (b - .07, y)], (.0, .1))):
        way = walk(line)
        run(m, way, cuts[0], way.long - cuts[1], FLOOR - .02, kit, .16)
    for x in (a + .07, b - .07):
        box(m, "gloss", (x - .06, y - .06, FLOOR - .02), (x + .06, y + .06, 3.3), bevel=.008, hide="bt", **LOOK)
        for z, w in ((FLOOR + .92, .08), (3.12, .085)):
            box(m, "gloss", (x - w, y - w, z), (x + w, y + w, z + .05), bevel=.006, **LOOK)
    p, q = np.array((a + .02, y, FLOOR + .86)), np.array((a - 1.46, y, FLOOR + .08))
    beam(m, "gloss", p, q, .07, .05, bevel=.006, **LOOK)
    for t in (.33, .66):
        x, z = p[0] + (q[0] - p[0]) * t, p[2] + (q[2] - p[2]) * t
        beam(m, "gloss", (x, y, z), (x, y, z - .84), .035, .035, bevel=0, end="none", **LOOK)
    newel(m, a - 1.5, y, FLOOR + .1, .14, -.2)


def _kitchen_roof(m, a, b, out, z=3.3, rise=.42):
    """A little lean-to roof, pale blue below."""
    edge, top = z + .16, z + .16 + rise
    roofs.cover(m, "seam", [(b, out, edge), (a, out, edge), (a, 0, top), (b, 0, top)], COPPER, age=.1, gap=.42, plain=True)
    flat(m, "gloss", [(a + .02, 0, z + .1), (a + .02, out - .004, z + .1), (b - .02, out - .004, z + .1), (b - .02, 0, z + .1)], tint=HAINT)
    box(m, "gloss", (a + .02, out - .16, z), (b - .02, out - .06, z + .14), bevel=.008, **LOOK)
    box(m, "gloss", (a - .02, out - .01, edge - .13), (b + .02, out + .02, edge - .005), bevel=.005, **LOOK)
    for x, s in ((a, -1), (b, 1)):
        box(m, "gloss", (min(x, x - s * .03), .0, z), (max(x, x - s * .03), out - .005, z + .14), bevel=.005, hide="k", **LOOK)
        for depth, way in ((.002, s), (-.031, -s)):        # the three-cornered board over it, from outside and from below
            q = [(x + s * depth, y, h) for y, h in ((0, z + .13), (out - .01, z + .13), (out - .01, edge - .002), (0, top - .002))]
            m.quads("gloss", [q[::way]], tint=TRIM)
        beam(m, "seam", (x + s * .004, out + .012, edge + .004), (x + s * .004, -.0, top + .006), .03, .04, up=(0, rise, out), bevel=0, tint=COPPER)
    globe(m, (a + b) / 2 + .55, .45, z + .1, .24, .1)


def _sill(m, x):
    """A wide shelf under the kitchen window, a checked cloth on it, and the pies out to cool. Everybody in town knows at what time."""
    z = FLOOR + .93
    with m.at(turn=180):                                   # the wall's own frame again
        box(m, "gloss", (x - .05, -.36, z), (x + 1.25, -.02, z + .035), bevel=.008, **LOOK)
        for k in (.1, 1.1):
            windows.bracket(m, (x + k, 0, z - .3), (x + k, -.3, z), .012, NAVY)
        cloth.sheet(m, [[(x + .02 + 1.16 * u, y, h) for u in np.linspace(0, 1, 7)] for y, h in ((-.372, z - .16), (-.368, z + .039), (-.2, z + .041), (-.05, z + .041))], "gingham", "royal")
        for k in range(3):
            pie(m, x + .24 + k * .37, -.19, z + .043, cut=k == 1)


def shades(m):
    """Striped canvas over the windows that get the sun."""
    for s, windows_ in ((1, ((4.8, UPPER + .42 + 1.9), (1.7, UPPER + .42 + 1.9), (4.8, FLOOR + .42 + 2.1))), (-1, ((1.5, UPPER + .42 + 1.9), (4.6, UPPER + .42 + 1.9)))):
        a, b = ((RX, BACK), (RX, MID)) if s > 0 else ((-RX, MID), (-RX, BACK))
        with m.along(a, b):
            for x, z in windows_:
                windows.awning(m, 1.34, .85, .62, NAVY, "#f4f1e8", .168, .17, x=x, z=z + .06, y=-.09)


# on the roof ----------------------------------------------------------------------------------------------------------

DISC = circle(.24, 10, .5, .5)
SIGNALS = {                                               # the flags that ships speak with: paints over each other, as shapes in a square
    "L": (("#1d1d1f", ((0, 0), (1, 0), (1, 1), (0, 1))), ("#f0c93a", ((0, .5), (.5, .5), (.5, 1), (0, 1))), ("#f0c93a", ((.5, 0), (1, 0), (1, .5), (.5, .5)))),
    "I": (("#f0c93a", ((0, 0), (1, 0), (1, 1), (0, 1))), ("#1d1d1f", DISC)),
    "M": (("#234a94", ((0, 0), (1, 0), (1, 1), (0, 1))), ("#f4f1e8", ((0, 0), (.14, 0), (1, .86), (1, 1), (.86, 1), (0, .14))), ("#f4f1e8", ((.86, 0), (1, 0), (1, .14), (.14, 1), (0, 1), (0, .86)))),
    "E": (("#b8322c", ((0, 0), (1, 0), (1, .5), (0, .5))), ("#234a94", ((0, .5), (1, .5), (1, 1), (0, 1)))),
    "P": (("#234a94", ((0, 0), (1, 0), (1, 1), (0, 1))), ("#f4f1e8", ((.3, .3), (.7, .3), (.7, .7), (.3, .7)))),
}


def hoisted(m, at, pieces, wide, high, wind=(-.84, .54), wave=.045):
    """A flag flying from at, its upper corner on the rope. pieces: (paint, shape); the first is the cloth, the others are sewn on to both its sides."""
    wind, side = np.array([*wind, 0.]), np.array([-wind[1], wind[0], 0.])
    turn, sag = m.rnd(0, 6), m.rnd(.04, .1)

    def spot(u, v, lift):
        bow = wave * math.sin(u * 5.2 + turn) * u ** .6
        return np.array(at) + wind * u * wide + side * (bow + lift) + (0, 0, (v - 1) * high - sag * u * u * wide + .02 * math.sin(u * 7 + turn))
    for k, (paint, shape) in enumerate(pieces):
        for u0 in (0, .25, .5, .75):
            part = clip(np.array(shape, float), np.array([(u0, 0), (u0 + .25, 0), (u0 + .25, 1), (u0, 1)]))
            if len(part) > 2:
                for way in (1, -1)[:1 if not k else 2]:
                    flat(m, "canvas", [spot(u, v, way * .003 * k) for u, v in part[::-way]], tint=paint)


def star(r=.3, x=.5, y=.5, shape=.66):
    """Five points, drawn narrower because the flag is longer than it is high."""
    a = np.radians(90 + 36 * np.arange(10))
    s = np.where(np.arange(10) % 2, r * .4, r)
    return np.stack([x + s * np.cos(a) * shape, y + s * np.sin(a)], -1)


def mast(m, high=3.05, yard=1.25):
    """A mast with a yard, as on his ships, stayed to the corners of the platform. His star flies at the top; the signal flags under the yard say LIME PIE."""
    x, y, top = 0., -.9, TOP + high
    lathe(m, "gloss", [(.13, 0), (.13, .05), (.065, .08), (.06, high * .6), (.035, high), (0, high + .005)], x, y, TOP, 10, limit=50, tint=TRIM)
    lathe(m, "brass", [(.02, 0), (.05, .03), (.055, .06), (.04, .095), (0, .11)], x, y, top, 9, limit=80, tint=GOLD)
    z = TOP + high * .66
    for s in (-1, 1):
        rod(m, "varnish", (x, y - .07, z), (x + s * yard, y - .07, z), .032, 7, tint=MAHOGANY)
    lathe(m, "brass", [(.03, -.05), (.08, -.05), (.09, 0), (.08, .05), (.03, .05)], x, y, z, 9, limit=60, tint=GOLD)
    for s in (-1, 1):
        for e in (DB, DF):
            rod(m, "iron", (s * (DX - .02), e, TOP + .95), (x, y, top - .35), .006, 4, end="none", tint="charcoal")
        a, b = np.array((s * yard * .94, y, z - .04)), np.array((s * (DX - .1), y, TOP + .9))
        rod(m, "iron", a, b, .005, 4, end="none", tint="#d8cfb8")
    rays, hub = star(), (.5, .5)
    points = [("#f7f4ea", np.array([hub, rays[k - 1], rays[k], rays[(k + 1) % 10]])) for k in range(0, 10, 2)]
    hoisted(m, (x, y, top - .06), [(NAVY, ((0, 0), (1, 0), (1, 1), (0, 1))), *points], 1.15, .74)
    for word, s in (("LIME", 1), ("PIE", -1)):
        a, b = np.array((s * yard * .94, y, z - .06)), np.array((s * (DX - .1), y, TOP + .9))
        for k, letter in enumerate(word):
            hoisted(m, a + (b - a) * (.02 + .25 * k), SIGNALS[letter], .32, .25, wave=.03)


def lookout(m):
    """A hatch to come up by, the compass of his first ship, and a long chair."""
    with m.at(-1.35, -1.85, TOP):
        box(m, "gloss", (-.5, -.5, 0), (.5, .5, .42), bevel=.01, hide="b", tint=TRIM)
        for k in range(5):
            box(m, "varnish", (-.56 + k * .225, -.56, .42), (-.56 + k * .225 + .22, .56, .465), bevel=.006, tint=MAHOGANY)
        box(m, "brass", (-.1, .56, .435), (.1, .58, .455), bevel=0, tint=GOLD)
    with m.at(1.45, .45, TOP):
        lathe(m, "varnish", [(.19, 0), (.19, .05), (.12, .1), (.105, .5), (.13, .78), (.17, .82), (.17, .86), (.15, .86)], seg=12, limit=45, tint=MAHOGANY)
        lathe(m, "brass", [(.16, .86), (.165, .95), (.14, 1.05), (.07, 1.12), (.02, 1.135), (.02, 1.16), (0, 1.17)], seg=14, limit=50, tint=GOLD)
        for s, paint in ((-1, "#8f2f28"), (1, "#2f6a4a")):
            lathe(m, "gloss", [(0, -.075), (.055, -.05), (.075, 0), (.055, .05), (0, .075)], s * .25, 0, .84, 9, limit=80, tint=paint)
            rod(m, "brass", (s * .1, 0, .84), (s * .18, 0, .84), .015, 6, tint=GOLD)
    wicker_chair(m, 1.3, -1.75, TOP, -55), wicker_chair(m, .35, -2.05, TOP, -10)
