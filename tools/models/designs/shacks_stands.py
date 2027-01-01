"""Four conch stands beside the road, each a counter a metre high, a roof against the sun and a heap of empty shells as tall as the trade is old.

1 MISS PEARL      palm thatch on crooked trunks, planks on two painted drums, pearls round her name
2 TITO'S CONCH    circus-striped tin, lobster traps for legs, a tower of cool boxes
3 LULU            the front half of a skiff for a counter, a sail on two oars, CONCH on five flags
4 EL CONCHERO     a green and cream hand cart under a striped barrel of canvas, a shell on top
"""
import math

import numpy as np

from parts import animals, cloth, props, rooms, roofs, roofs_more, yard_more
from shop.letters import flat, lay, moved, raised
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from . import shacks_fruit as fruit
from . import shacks_shells as shells
from . import shacks_things as things
from .shacks_base import curve, sheet

LOW, TOP = -.5, 1.                                  # how deep the posts go, and the top of every counter
TRUNK = "#d8cdb8"


@model("sol_conch_stand_{:02d}", range(1, 5), dirt=1.)
def conch_stand(m, n):
    (pearl, tito, lulu, conchero)[n - 1](m)


def street(m, y):
    """A frame for what faces the road at y: x runs from left to right there, against the lot's own."""
    return m.along((0, y), (-1, y))


def work(m, x, y):
    """The work itself: a conch half out of its shell, and the hammer."""
    with m.at(x, y, TOP + .002, turn=25):
        shells.conch(m, .24)
    with m.at(x - .02, y - .2, TOP + .014, turn=35):
        rod(m, "varnish", (-.13, 0, 0), (.13, 0, 0), .012, 5, tint="tan"), box(m, "iron", (.1, -.05, -.014), (.14, .05, .02), bevel=.004, tint="charcoal")


def planks(m, x0, x1, y0, y1, n=3, top=TOP, thick=.045, stuff="bare", tints=("sand",)):
    """A counter of boards, each a little longer or shorter than the next."""
    wide = (y1 - y0) / n
    for k in range(n):
        box(m, stuff, (x0 - m.rnd(0, .05), y0 + k * wide + .004, top - thick - m.rnd(0, .004)), (x1 + m.rnd(0, .05), y0 + (k + 1) * wide - .004, top), bevel=.006, cut=1.1, tint=tints[k % len(tints)], vary=.07)


# 1 ------------------------------------------------------------------------------------------------------------

def pearl(m):
    coral, aqua = "#ef7f6c", "#4fb3ad"
    for x, y, bow in ((-1.55, 1.3, .07), (1.55, 1.28, -.06), (1.5, -1.3, .05), (-1.52, -1.32, -.08)):
        tube(m, "palmbark", [(x, y, LOW), (x + bow * .4, y, .3), (x + bow, y, 1.2), (x, y, 2.2)], (.085, .08, .07, .06), 8, tint=TRUNK, vary=.07)
        lathe(m, "rope", [(.064, 2.0), (.078, 2.03), (.064, 2.06), (.078, 2.09), (.062, 2.12)], x + bow * .1, y, 0, 7, limit=90)
    for y in (1.3, -1.31):
        rod(m, "palmbark", (-1.85, y, 2.16), (1.85, y, 2.13), .05, 7, tint=TRUNK)
    roofs_more.thatch(m, 3.2, 2.7, 2.14, .92, "hip", over=.42)
    for x, paint in ((-1.2, coral), (1.2, aqua)):
        yard_more.drum(m, x, 1.16, 0, tint=paint, turn=70)
        beam(m, "bare", (x, .84, .915), (x, 1.5, .915), .09, .07, bevel=.005, tint="tan")
    planks(m, -1.7, 1.7, .84, 1.52, 3)
    with street(m, 1.53):
        for k in range(9):                                                            # a skirt of boards between the drums
            a, paint = -.86 + k * .192, (coral, "#f6e9d2")[k % 2]
            box(m, "paint", (a + .003, -.02 - m.rnd(0, .004), .2 + m.rnd(0, .03)), (a + .189, 0, .93), bevel=0, tint=paint, vary=.06)
        flat(m, "wallpaint", [("navy", moved(lay("CONCH", "carved", fit=(1.45, .32), fine=.025), 0, .6))], -.0255, fade=1.)
    _pearl_sign(m, aqua)
    with m.at(z=TOP):
        things.spread(m, [(-1.35, things.limes, dict(bowl=coral)), (-.85, things.greens), (1.05, things.hot), (1.5, things.tips)], 1.1)
        things.board(m, .25, 1.06, 184, .5, .32, top="varnish", tint=None), things.knives(m, .68, .98, 12)
    work(m, -.3, 1.15)
    with street(m, 1.32), m.at(-1.52, -.1, 0):
        things.plank_menu(m, 0, 1.72, (("SALAD", "9"), ("FRITTERS", "7"), ("CRACKED", "12")), .58, .15, ("#f6e9d2", coral, aqua), ("navy", "#f6e9d2", "navy"), out=.0)
    shells.heap(m, 2.02, -.1, 0, .95, 1.5, .36, 11, old=.6, husks=9)
    for s in (-1, 1):                                                                 # the way to her counter, edged with the prettiest
        shells.along(m, (s * 1.0, 1.95, 0), (s * 1.62, 2.85, 0), 4, .22, 90 + s * 35, 0)
    for x, y, t, paint in ((-.95, -.95, 4, coral), (-.2, -1.05, -5, "royal")):
        fruit.upturned(m, x, y, 0, t), props.coolbox(m, x, y, .345, t + 4, paint)
    _necklaces(m, -.95, .0, 1.34, 2.0, coral)
    _behind_her(m, coral)
    with m.at(.95, -.1, 0, turn=20):
        rooms.stool(m, 0, 0, .66, tint=aqua)
    props.prop(m, "bucket", 1.25, .45, 0, turn=30, light=True), props.prop(m, "jug", .8, -1.15, 0, turn=75, light=True)
    rooms.pendant(m, .3, .7, 1.98, .28, .14, aqua, seg=12)


def _necklaces(m, x0, x1, y, z, paint):
    """What she strings when nobody comes: beads on a stick under the thatch."""
    rod(m, "bare", (x0 - .1, y, z), (x1 + .1, y, z), .011, 5, tint=TRUNK)
    for s in (x0 - .04, x1 + .04):
        rod(m, "rope", (s, y, z), (s, y, z + .2), .005, 3, end="none")
    for k, x in enumerate(np.linspace(x0, x1, 5)):
        a, long = np.linspace(0, math.pi, 15), m.rnd(.3, .46)
        line = np.stack([x + .05 * np.cos(a) * (1 + .35 * np.sin(a)), y + .012 * np.cos(a), z + .012 - long * np.sin(a) ** .8], -1)
        tube(m, "gloss", line, .006 + .008 * (np.arange(15) % 2), 4, end="none", tint=("#f6efe4", paint, "#f2c4ba", "#2b2a30", "#f6efe4")[k])
        if k % 2 == 0:
            lathe(m, "gloss", [(0, -.05), (.02, -.02), (.008, 0)], x, y, z + .01 - long, 6, limit=90, tint="#f2a79c")


def _behind_her(m, paint):
    """A reed mat let down against the sun, a shelf with her radio and her pickles, and boards to stand on."""
    net = np.array([[(1.44 - 1.36 * u, -1.27 - .05 * math.sin(math.pi * v), 2.06 - 1.0 * v) for u in (1, .5, 0)] for v in (1, .7, .35, 0)])
    sheet(m, "wicker", net, "straw")
    for v in (.06, .94):
        x = 1.44 - 1.36 * v
        m.quads("canvas", [[(x + .05, -1.262, 1.1), (x - .05, -1.262, 1.1), (x - .05, -1.262, 2.05), (x + .05, -1.262, 2.05)]], tint=paint)
    rod(m, "wicker", (.06, -1.28, 1.05), (1.47, -1.28, 1.05), .045, 7, tint="straw")
    planks(m, .1, 1.35, -1.16, -.82, 2, .74, .035)
    for x in (.24, 1.2):
        fruit.upturned(m, x, -.98, 0, 92), box(m, "cinder", (x - .18, -1.16, .345), (x + .18, -.84, .705), bevel=.008, hide="b", tint="silver")
    props.prop(m, "radio", .42, -1.0, .74, turn=12, light=True)
    for k, ink in enumerate(("#c8321e", "#e0a92c", "#7f9a3c")):
        lathe(m, "glass", [(.05, 0), (.056, .02), (.056, .13), (.04, .15)], .8 + .16 * k, -.98, .742, 8, limit=60, tint="#dfe8e4", fade=.35)
        lathe(m, "smooth", [(.046, .012), (.046, .115), (0, .118)], .8 + .16 * k, -.98, .742, 7, limit=60, tint=ink), lathe(m, "gloss", [(.045, .15), (.045, .175), (0, .178)], .8 + .16 * k, -.98, .742, 8, limit=50, tint=paint)
    for k in range(5):
        box(m, "bare", (-.95 - m.rnd(0, .06), .02 + k * .14, 0), (.75 + m.rnd(0, .06), .145 + k * .14, .035 + m.rnd(0, .006)), bevel=0, hide="b", tint="tan", vary=.1)


def _pearl_sign(m, paint):
    """Her name on a board with pearls round it, in front of the thatch."""
    w, h = 2.7, .46
    with street(m, 1.93), m.at(0, 0, 2.22, lean=1.2):
        line = curve([(-w / 2, -h / 2), (0, -h / 2 - .05), (w / 2, -h / 2), (w / 2 + .1, 0), (w / 2, h / 2), (0, h / 2 + .06), (-w / 2, h / 2), (-w / 2 - .1, 0), (-w / 2, -h / 2)], 33)[:-1]
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0, append=line[:1]), axis=1))])
        plate(m, "paint", line, .035, y=-.035, tint=paint)
        words = lay("MISS PEARL", "carved", fit=(2.3, .3), fine=.02)
        flat(m, "paint", [("navy", moved(words, .012, -.012)), ("cream", words)], -.0385)
        for at in np.arange(24) / 24 * run[-1]:
            x, z = (np.interp(at, run, np.append(line[:, k], line[0, k])) for k in (0, 1))
            with m.facing((x * .965, -.036, z * .9), (1, 0, 0), (0, 0, 1)):
                lathe(m, "gloss", [(.033, 0), (.026, .019), (0, .03)], seg=8, limit=100, tint="white")
        for x in (-.95, .95):
            beam(m, "bare", (x, .02, -.35), (x, .02, .2), .05, .035, up=(0, 1, 0), bevel=.003, tint="tan"), beam(m, "bare", (x, .02, -.12), (x, .63, -.1), .045, .045, bevel=.003, tint="tan")


# 2 ------------------------------------------------------------------------------------------------------------

def tito(m):
    blue, yellow, red = "#2b5cae", "#f3b92e", "#cf3a2b"
    for x in (-1.72, 1.72):
        for y, top in ((1.38, 2.62), (-1.4, 2.14)):
            beam(m, "paint", (x, y, LOW), (x, y, top), .1, .1, bevel=.008, tint=blue, vary=.06)
        beam(m, "paint", (x, -1.5, 2.13), (x, 1.75, 2.69), .06, .12, bevel=.006, tint=blue), beam(m, "paint", (x, 1.33, 1.75), (x, .8, 2.48), .05, .07, bevel=.005, tint=blue)
    _striped_roof(m, red)
    for s in (-1, 1):
        for k in range(2):
            props.trap(m, s * 1.25 + m.rnd(-.03, .03), 1.2, .445 * k, turn=m.rnd(-4, 4) + 180 * (s > 0), light=True)
        beam(m, "bare", (s * 1.25, .88, .905), (s * 1.25, 1.52, .905), .09, .09, bevel=.005, tint="tan")
    planks(m, -1.72, 1.72, .88, 1.52, 2, stuff="paint", tints=(yellow, "#e9a81f"))
    with street(m, 1.44):
        things.poster(m, 0, .55, 1.62, .74, [("CONCH", "heavy", .2, red), ("alive this morning", "marker", .085, blue), ("5 a shell", "marker", .1, red)], "#f6ecd4", 1.5, y=-.02, stuff="paint", edge=yellow, back=True)
    _name_board(m, blue, yellow)
    for k, paint in enumerate((red, "#e8e2d2", blue, yellow)):
        props.coolbox(m, 1.25 + m.rnd(-.03, .03), -1.0, .378 * k + .145, m.rnd(-7, 7), paint, lid=("#eae4d2", red)[k == 1])
    for k, paint in enumerate((blue, "#57a08c")):
        props.coolbox(m, .48, -1.05, .378 * k + .145, m.rnd(-7, 7), paint)
    props.pallet(m, .86, -1.02, 0, 2), props.pallet(m, -.9, -.9, 0, 88)
    for y in (-.84, .2):                                                                # two pallets on end for a wall, with his gear on them
        _standing(m, -1.84, y, ("sand", "#7fa9b8")[y > 0])
    _fins(m, yellow)
    with m.at(z=TOP):
        things.spread(m, [(-1.5, things.hot), (-.95, things.limes, dict(bowl=red)), (.35, things.greens), (1.1, things.tips), (1.45, things.cup, dict(tint=blue))], 1.15)
        things.board(m, -.15, 1.08, 176, .55, .34), things.knives(m, -.56, 1.0, -8)
    work(m, .75, 1.2)
    with street(m, 1.44):
        things.chalk_menu(m, -1.45, 1.72, .5, .5, "TODAY", (("SALAD", "9"), ("SOUSE", "8"), ("BEER", "4")), lean=0)
    shells.heap(m, -2.3, -1.0, 0, .85, 1.5, .4, 11, old=.7, husks=10)
    _for_sale(m, yellow, red)
    _wetsuit(m, -.62, -1.3, 2.02)
    things.party_lights(m, [(1.72, 1.5, 2.56), (0, 1.52, 2.58), (-1.72, 1.5, 2.56)], .13, ("#ffd59a", "#ff6a4a", "#ffd59a", "#6aa8ff"), .5)
    things.plastic_chair(m, -.55, -.35, 0, -20)
    lathe(m, "zinc", [(.2, 0), (.26, .3), (.27, .31), (.25, .3), (.19, .06), (0, .05)], -1.35, 1.95, 0, 12, limit=50, tint="silver"), shells.along(m, (-1.45, 1.95, .1), (-1.25, 1.95, .1), 1, .26, 20)
    with m.at(1.95, -1.5, 0):
        rod(m, "bare", (0, 0, LOW), (.03, 0, 3.45), .025, 6, tint="tan")
        with m.at(.03, 0, 3.4, turn=170):
            cloth.flag(m, .36, 0, 0, "sun", .46)


def _for_sale(m, yellow, red):
    """The pink ones, scrubbed, on a bench by the road: these are what costs five."""
    planks(m, 1.06, 2.12, 1.96, 2.24, 1, .4, .035, "paint", (yellow,))
    for x in (1.22, 1.98):
        box(m, "cinder", (x - .1, 1.98, 0), (x + .1, 2.22, .364), bevel=.008, hide="b", tint="silver")
    for k, x in enumerate((1.22, 1.5, 1.77, 2.02)):
        with m.at(x, 2.09, .4, turn=(12, -20, 8, -12)[k]):
            shells.conch(m, (.25, .23, .26, .21)[k], 1, "#e6cba6")
    with street(m, 2.24):
        things.poster(m, -1.6, .2, .34, .24, [("5", "slab", .15, red)], "#f6ecd4", 4, y=-.012, stuff="paint", back=True)


def _wetsuit(m, x, y, z):
    """His wetsuit, short in arm and leg, hung up to drip; the spear it goes with leans beside it."""
    half = [(.03, .0), (.1, -.03), (.2, -.07), (.33, -.3), (.25, -.36), (.16, -.2), (.15, -.45), (.19, -.66), (.21, -.98), (.08, -1.0), (.0, -.72)]
    with m.along((x + 1, y), (x, y)), m.at(1, 0, z, lean=2):
        plate(m, "plastic", [(a, b) for a, b in half] + [(-a, b) for a, b in half[-2::-1]], .03, back=True, tint="#33383f")
        for s in (-1, 1):
            plate(m, "plastic", [(s * .1, -.16), (s * .15, -.45), (s * .186, -.66), (s * .2, -.9), (s * .12, -.66), (s * .08, -.4)][::s], .034, y=-.002, back=True, tint="#2f66b8")
        tube(m, "iron", [(-.16, .015, -.04), (0, .015, .03), (.16, .015, -.04)], .008, 4, tint="silver"), tube(m, "iron", [(0, .015, .03), (.01, .015, .1), (.03, .015, .13)], .005, 4, tint="silver")
    rod(m, "varnish", (x - 1.02, y + .1, 0), (x - 1.1, y - .1, 2.1), .012, 5, tint="tan")


def _name_board(m, blue, yellow):
    """The name along the edge of the roof, stayed from behind."""
    with street(m, 1.95), m.at(0, 0, 2.94, tip=-6):
        box(m, "paint", (-1.5, -.03, -.28), (1.5, 0, .28), bevel=.005, tint=blue)
        for z in (-.25, .25):
            box(m, "gloss", (-1.5, -.045, z - .03), (1.5, -.024, z + .03), bevel=.004, hide="f", tint=yellow)
        words = lay("TITO'S CONCH", "slab", fit=(2.66, .34), fine=.018)
        flat(m, "paint", [("navy", moved(words, .025, -.02))], -.0325), raised(m, "gloss", words, .03, -.0325, "white", edge=yellow, loose=1.)
        for x in (-1.2, 1.2):
            beam(m, "bare", (x, .02, -.45), (x, .02, .24), .06, .04, up=(0, 1, 0), bevel=.003, tint="tan"), beam(m, "bare", (x, .04, .12), (x, .62, -.34), .04, .04, bevel=.003, tint="tan")


def _striped_roof(m, red):
    """Sheets of tin, one red, one white, as on a circus tent."""
    y0, z0, y1, z1, n = 1.95, 2.79, -1.72, 2.15, 6
    for k in range(n):
        a, b = 2.1 - 4.2 * k / n, 2.1 - 4.2 * (k + 1) / n
        p = [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)]
        with roofs.laid(m, p) as net:
            roofs.corrugated(m, net, (red, "#f4ecdc")[k % 2], pitch=.1, stuff="seam", ragged=.02, age=.5)
    under = np.array([(2.095, y0, z0), (-2.095, y0, z0), (-2.095, y1, z1), (2.095, y1, z1)]) - (0, 0, .018)
    m.quads("bare", [under[::-1], under + (0, 0, .004)], tint="tan")
    for y in (y0 - .03, .9, -.2, y1 + .04):
        z = z1 + (z0 - z1) * (y - y1) / (y0 - y1) - .05
        beam(m, "bare", (-2.08, y, z), (2.08, y, z), .05, .06, bevel=.004, tint="tan", vary=.08)
    for x in (-2.1, 2.1):
        beam(m, "paint", (x, y0, z0 - .016), (x, y1, z1 - .016), .03, .1, bevel=.004, tint=red)
    for y, z in ((y0 + .01, z0 - .032), (y1 - .012, z1 - .03)):
        beam(m, "paint", (-2.1, y, z), (2.1, y, z), .03, .08, bevel=.004, tint=red)


def _standing(m, x, y, paint):
    """A pallet on its end along the side of the stand."""
    for v in (-.44, 0, .44):
        beam(m, "bare", (x, y + v, .02), (x, y + v, 1.24), .09, .09, bevel=0, tint="tan", vary=.1)
    for k in range(7):
        for s in (-1, 1)[k % 2:]:
            z = .08 + k * .18
            box(m, "bare", (x + s * .056 - .011, y - .5, z), (x + s * .056 + .011, y + .5, z + .1), bevel=0, tint=paint, vary=.1)


def _fins(m, paint):
    """His flippers, mask and net bag, on a nail."""
    with m.along((-1.94, 1), (-1.94, -1)):
        for k, x in enumerate((.62, .84)):
            with m.at(x, -.03, .98, lean=5 - 10 * k):
                plate(m, "plastic", [(-.05, .3), (-.06, .1), (-.1, -.34), (.1, -.36), (.06, .1), (.05, .3)], .02, y=-.02, tint=paint)
                box(m, "plastic", (-.05, -.07, .16), (.05, 0, .36), bevel=.02, tint="charcoal")
        with m.at(1.2, -.05, 1.02, tip=90):
            tube(m, "rubber", [(.1 * math.cos(a), .06 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 11)], .022, 5, tint="royal")
        m.quads("glass", [[(1.1, -.05, .96), (1.3, -.05, .96), (1.3, -.05, 1.08), (1.1, -.05, 1.08)]], tint="#8fb8bd")


# 3 ------------------------------------------------------------------------------------------------------------

BOW, CUT = -2.25, 1.62                                # where her stem is and where the saw went through


def ribs(t):
    """Her shape t of the way from the cut to the stem: out and up of the gunwale, two planks' edges, the chine and the keel, and how the ends rake."""
    wide = .5 * max(0., 1 - t ** 2.7) ** .72 + .012
    sheer, keel = .93 + .42 * max(0., (t - .42) / .58) ** 1.9, .26 + .5 * max(0., t - .25) ** 2.6
    chine = keel + .17 + .2 * t ** 2
    rows = [(wide, sheer), (wide * .97, sheer + (chine - sheer) * .36), (wide * .92, sheer + (chine - sheer) * .7), (wide * .84, chine), (.012, keel)]
    return np.array(rows), np.array([0, .05, .12, .2, .34]) * t ** 3


def lulu(m):
    sea, orange = "#2f9384", "#ef8a3c"
    with m.at(0, 1.12, 0):
        _skiff(m, sea, orange)
    planks(m, -.72, CUT + .05, .62, 1.64, 4, tints=("sand", "tan"))
    with street(m, 1.62), m.at(1.12, 0, .98, lean=-4):
        box(m, "varnish", (-.5, -.05, -.1), (.5, -.01, .1), bevel=.01, tint="#8a5a34")
        flat(m, "gloss", [("cream", lay("LULU", "roman", fit=(.8, .13), space=.15, fine=.025))], -.0515)
    for x in (.95, -1.0):
        for z in (0, .2):
            box(m, "cinder", (x - .2, .92 + .01 * z, z - .02 * (z == 0)), (x + .2, 1.32, z + .19), bevel=.008, tint="silver")
    sail(m)
    with m.at(z=TOP):
        things.spread(m, [(-.45, things.hot), (.0, things.greens), (1.0, things.limes, dict(bowl="white")), (1.4, things.napkins)], 1.3)
        things.board(m, .48, 1.28, 180, .5, .32, tint="#dfe8e4"), things.knives(m, .9, .84, 5)
    work(m, .1, .9)
    shells.heap(m, -1.2, 1.12, .9, .95, .3, .34, 13, .26, old=.25, husks=9)                       # her bow is where they go, until it is full
    for x, y, t in ((-1.5, 1.95, 40), (-1.16, 2.12, 190), (-1.95, 1.72, 100), (-1.72, 2.3, 250)):
        with m.at(x, y, 0, turn=t):
            shells.conch(m, .25, 0, slot=True)
    for x, y, z in ((1.58, 1.74, 2.02), (-1.5, -1.0, 1.25)):
        things.hurricane(m, x, y, z, orange)
    tube(m, "iron", [(1.8, 1.82, 2.1), (1.66, 1.77, 2.09), (1.58, 1.74, 2.045), (1.55, 1.73, 2.06)], .008, 4)
    for x, y, t, paint in ((.9, -.9, 5, orange), (.15, -1.0, -8, "white")):
        props.coolbox(m, x, y, .0, t, paint)
    props.coolbox(m, .55, -.95, .375, 12, sea)
    animals.cat(m, 1.34, .9, TOP, 205, "sitting", "ginger")                                                  # waits for what falls off the knife
    props.prop(m, "stool_bar", -.5, .0, 0, turn=20, light=True), props.prop(m, "bucket", 1.35, .2, 0, light=True)
    for x, y, z, t in ((-1.15, -1.05, 0, 84), (-1.72, -.98, 0, 96), (-1.42, -1.0, .445, 88)):
        props.trap(m, x, y, z, turn=t, light=True)
    for k, paint in enumerate((orange, "white", "#f3c93e")):
        lathe(m, "plastic", [(0, -.13), (.05, -.1), (.07, 0), (.05, .1), (0, .13)], -1.66 - .1 * (k % 2), -1.52, 1.55 - .2 * k, 7, limit=60, tint=paint)
    with street(m, 1.9), m.at(-1.95, 0, 0, lean=-3):
        beam(m, "bare", (0, .02, LOW), (0, .02, 1.5), .06, .03, up=(0, 1, 0), bevel=.004, tint="tan")
        things.poster(m, 0, 1.12, .62, .78, [("SALAD", "marker", .1, "navy"), ("9", "marker", .13, "red"), ("XTRA HOT", "marker", .1, "navy"), ("FREE", "marker", .13, "red")], "#f6ecd4", 0, y=-.004, stuff="paint", back=True)
    with m.along((CUT + .05, .6), (CUT + .05, 1.7)), m.at(.5, -.06, .62, tip=90):
        for k in range(4):
            a = np.linspace(k * math.pi / 2, (k + 1) * math.pi / 2, 5)
            tube(m, "plastic", np.stack([.24 * np.cos(a), .24 * np.sin(a), 0 * a], -1), .055, 7, end="flat", tint=("white", orange)[k % 2])


def _strake(m, s, k, outer, inner, ts, tint, paint, inside):
    """One plank of a side: its face, standing proud of the one below, its lower edge, its back, and where the paint has gone."""
    order = slice(None) if s > 0 else slice(None, None, -1)
    foot, head = outer[k + 1].copy(), outer[k].copy()
    foot[:, 1] += s * .016 * (k < 3) * np.clip(1.15 * (1 - ts), 0, 1)
    m.grid("paint", np.stack([foot, head])[:, order], None, tint=tint, vary=.05)
    if k < 3:
        m.grid("paint", np.stack([outer[k + 1], foot])[:, order], None, tint=paint)
        m.grid("paint", np.stack([inner[k] + (0, 0, .012 * (k == 0)), inner[k + 1]])[:, order], None, tint=inside, vary=.06)          # the first runs up into the rail
    m.grid("chips", np.stack([foot, head])[:, order] + (0, s * .002, 0), None, np.stack([foot[:, ::2], head[:, ::2]])[:, order] + k, fade=np.clip(m.dice.normal(.5, .1, 2 * len(ts)), 0, .8))


def _skiff(m, paint, inside, spans=9):
    """The front half of a skiff: four lapped planks a side, her ribs showing where she is open, boards over the cut."""
    ts = np.linspace(0, 1, spans + 1)
    net = [ribs(t) for t in ts]
    at = lambda s, grow: np.array([[((CUT + (BOW - CUT) * t + rake), s * max(.004, p[0] + grow), p[1]) for p, rake in zip(rows, back)] for t, (rows, back) in zip(ts, net)]).transpose(1, 0, 2)
    for s in (1, -1):
        outer, inner = at(s, 0.), at(s, -.022)
        for k in range(4):
            _strake(m, s, k, outer, inner, ts, ("white", paint, paint, "#b3402f")[k], paint, inside)
        tube(m, "varnish", outer[0] + (0, 0, .012), .026, 6, tint="#a5703c")
    stem = np.array([at(1, 0)[k][-1] * (1, 0, 1) for k in range(5)])
    tube(m, "varnish", [stem[0] + (0, 0, .07), *stem[1:]], .03, 6, tint="#a5703c")
    _sawn_end(m, [np.array((p[0], p[1])) for p in net[0][0]])
    _counter(m)


def _sawn_end(m, rows):
    """A sheet of ply where she was cut in two, out to the lower edge of each plank. rows: half her width there and how high, from the top down."""
    top, *middle, keel = rows
    section = np.array([top, *[q for p in middle for q in (p + (.018, 0), p)], keel])
    with m.along((CUT, -.6), (CUT, .6)):
        plate(m, "ply", np.concatenate([section[::-1] * (-1, 1), section])[::-1] + (.6, 0), .02, y=-.02, tint="sand")


def _counter(m):
    """The boards in her, as wide as she is at their height, and at the bow above her lowest planks, which have no inner face."""
    edge = []
    for t in (0, .3, .55, .7, .8, .88, .94, .985):
        rows, rake = ribs(t)
        z = max(.7 + .05 * t, rows[3, 1] + .012)
        x, y = (np.interp(z, rows[::-1, 1], v[::-1]) for v in (CUT + (BOW - CUT) * t + rake, rows[:, 0]))
        edge.append([(x, s * max(.003, y - .012), z) for s in (-1, 1)])
    m.quads("bare", [[*p, *q[::-1]] for p, q in zip(edge, edge[1:])], tint="tan")


def sail(m):
    """An old sail for a roof, tied to two oars and two poles; five flags spell it out."""
    for x, lean in ((-1.72, -.1), (1.72, .1)):
        rod(m, "varnish", (x, 1.78, LOW), (x + lean, 1.84, 2.3), .03, 7, tint="#b98a52")
        with m.along((0, 1.84), (-1, 1.84)), m.at(-(x + lean), 0, 2.3, lean=-math.degrees(lean) / 2.6):
            plate(m, "paint", [(-.03, 0), (.03, 0), (.085, .2), (.08, .62), (-.08, .62), (-.085, .2)], .025, y=-.012, tint="#ef8a3c")
        rod(m, "bare", (x * .95, -1.45, LOW), (x * .97, -1.5, 2.05), .035, 7, tint="tan")
    cloth.tarp(m, [(-1.82, 1.84, 2.32), (1.82, 1.84, 2.32), (1.68, -1.5, 2.0), (-1.68, -1.5, 2.0)], .16, "cream", "plain", 8, 6., ties=[(-2.45, 2.5, .02), (2.45, 2.5, .02), (2.2, -2.3, .02), (-2.2, -2.3, .02)])
    with street(m, 1.9):
        line = np.stack([np.linspace(-1.8, 1.8, 16), np.zeros(16), 2.26 - .3 * (1 - np.linspace(-1, 1, 16) ** 2)], -1)
        tube(m, "rope", line, .007, 4, end="none")
        for k, letter in enumerate("CONCH"):
            x = (k - 2) * .6
            z = 2.26 - .3 * (1 - (x / 1.8) ** 2)
            paint, ink = (("#ef8a3c", "white"), ("#2f9384", "white"), ("#f3c93e", "navy"), ("#cf3a2b", "white"), ("#2b5cae", "white"))[k]
            with m.at(x, -.004, z, tip=m.rnd(-8, 4), lean=m.rnd(-3, 3) - 9 * (k - 2) / 2):
                _flag(m, paint, ink, letter)


def _flag(m, paint, ink, letter):
    """A square of sailcloth, hemmed round and folded over the line, its foot curling to the wind."""
    curl = m.rnd(.02, .07)
    net = np.array([[(u * (.24 + .008 * (i % 2)), -curl * max(0, 1 - i) * (1 + .6 * u), -.54 + .135 * i) for u in (-1, -.5, 0, .5, 1)] for i in range(5)])
    m.grid("canvas", net, None, net[..., ::2], tint=paint)
    box(m, "canvas", (-.245, -.008, -.055), (.245, .008, .012), bevel=0, tint="cream")
    flat(m, "smooth", [(ink, moved(lay(letter, "heavy", high=.3, fine=.02), 0, -.24))], -.005)


# 4 ------------------------------------------------------------------------------------------------------------

def conchero(m):
    green, cream, red, gold = "#1f5b45", "#f3e6c8", "#b93428", "#dba63a"
    _cart(m, green, cream, red, gold)
    _barrel(m, green, cream, red)
    with m.at(z=TOP):
        things.spread(m, [(-1.05, things.hot), (-.55, things.limes, dict(bowl=red)), (.55, things.greens), (1.1, things.tips)], 1.25)
        things.board(m, .0, 1.16, 178, .5, .32, top="varnish", tint=None), things.knives(m, -.9, .86, -6)
    work(m, .85, .98)
    _tub(m, 1.94, .5)
    for x in (-1.3, 1.3):                                                                    # a cloth behind for whoever does the cutting
        rod(m, "bare", (x * 1.18, -1.5, LOW), (x * 1.16, -1.52, 2.0), .03, 7, tint="tan")
    cloth.tarp(m, [(-1.45, .5, 2.28), (1.45, .5, 2.28), (1.52, -1.52, 1.96), (-1.52, -1.52, 1.96)], .1, green, "plain", 7, 8., ties=[(-1.4, .5, 2.2), (1.4, .5, 2.2), (2.1, -2.1, .02), (-2.1, -2.1, .02)])
    fruit.upturned(m, -.9, -1.05, 0, 6), props.coolbox(m, -.9, -1.05, .345, 3, red), things.crates(m, .95, -1.1, 0, 2, 8, ("green", "red"))
    rooms.stool(m, .15, -.35, .66, tint=red), props.prop(m, "barrel", -1.55, -.35, 0, 300, light=True)
    with street(m, 2.3), m.at(1.45, 0, 0, lean=3, tip=-9):                                       # a board that stands in the road
        for s in (-.24, .24):
            beam(m, "gloss", (s, 0, 0), (s, 0, .98), .05, .035, up=(0, -1, 0), bevel=.004, tint=green)
        with m.at(0, -.02, .58):
            things.poster(m, 0, .02, .56, .76, [("CONCH", "slab", .11, red), ("con limon", "script", .1, green), ("8", "slab", .2, red)], cream, 0, y=-.0, stuff="paint", edge=green, back=True)


def _tub(m, x, y, r=.5):
    """Half a rum barrel for the empties, so full that some lie beside it."""
    lathe(m, "varnish", [(r * .86, 0), (r * .95, .2), (r, .46), (r - .03, .46), (r - .05, .3), (0, .3)], x, y, 0, 14, limit=40, tint="tan")
    for z, out in ((.09, .91), (.34, .985)):
        lathe(m, "iron", [(r * out + .004, z), (r * (out + .014) + .004, z + .045)], x, y, 0, 14, limit=40, tint="charcoal")
    shells.heap(m, x, y, .44, .78, .78, .26, 15, .27, old=.45, husks=10)
    for a, b, t in ((.3, .72, 30), (-.16, .84, 160), (.42, -.62, 260)):
        with m.at(x + a, y + b, 0, turn=t):
            shells.conch(m, .25, 0, "#e2d6c2", "#f0c9bb", "#a8806f", slot=True)


def _cart(m, green, cream, red, gold):
    x0, x1, y0, y1, z0 = -1.35, 1.35, .7, 1.48, .5
    box(m, "gloss", (x0, y0, z0), (x1, y1, TOP - .05), bevel=.012, tint=green)
    box(m, "zinc", (x0 - .1, y0 - .1, TOP - .05), (x1 + .1, y1 + .1, TOP), bevel=.01, cut=1., tint="silver")
    for a, b, wide in (((x1, y1), (x0, y1), x1 - x0), ((x1, y0), (x1, y1), y1 - y0), ((x0, y1), (x0, y0), y1 - y0), ((x0, y0), (x1, y0), x1 - x0)):
        with m.along(a, b):
            spots = [(.08, wide * .32), (wide * .36, wide - .08)] if wide > 1 else [(.08, wide - .08)]
            for p, q in spots:
                box(m, "gloss", (p, -.012, z0 + .07), (q, 0, TOP - .12), bevel=.004, hide="f", tint=cream)
                line = np.array([(p + .025, z0 + .095), (q - .025, z0 + .095), (q - .025, TOP - .145), (p + .025, TOP - .145)])
                flat(m, "gloss", [(red, [[line, line[::-1] + np.array([(1, -1), (-1, -1), (-1, 1), (1, 1)]) * .012]])], -.0135)
    with street(m, y1):
        flat(m, "gloss", [(red, moved(lay("EL CONCHERO", "western", fit=(1.42, .2), fine=.02), .485, .735)), (gold, moved(lay("EL CONCHERO", "western", fit=(1.42, .2), fine=.02), .479, .741))], -.0148)
    for y in (y0 - .06, y1 + .06):                                                                # a wheel on each side, near the end that is pushed
        with m.at(.82, y, .44, tip=90):
            _wheel(m, .44, red, gold)
    rod(m, "iron", (.82, y0 - .1, .44), (.82, y1 + .1, .44), .025, 6, tint="charcoal")
    for y in (y0 + .06, y1 - .06):
        beam(m, "gloss", (-1.12, y, -.04), (-1.12, y, z0 + .02), .07, .07, bevel=.008, tint=green)
        beam(m, "gloss", (x0 + .02, y, .62), (x0 - .55, y, .74), .05, .06, bevel=.008, tint=red), rod(m, "varnish", (x0 - .5, y, .73), (x0 - .78, y, .78), .025, 7, tint="tan")
        for x in (x0 + .07, x1 - .07):
            turned = [(.03, TOP), (.045, TOP + .04), (.028, TOP + .1), (.036, TOP + .35), (.024, TOP + .42), (.024, 2.0), (.04, 2.06), (.03, 2.12), (.03, 2.2)]
            lathe(m, "gloss", turned, x, y, 0, 8, limit=50, tint=cream)
    for s in (-1, 1):
        with street(m, y1 - .03):
            things.lantern(m, s * 1.27, 1.82, gold)


def _hung(m, y, z):
    """What he hangs from the roof beam: nets of limes and onions, and his hat."""
    for x, paints in ((-.95, ("#8fa53a", "#9db544")), (-.62, ("#d9b27a", "#c98f4a")), (.95, ("#c23a2a", "#e07a1e"))):
        rod(m, "rope", (x, y, z), (x, y, z - .36), .006, 4, end="none", tint="tan")
        for k in range(7):
            things.fruit(m, x + .034 * math.cos(k * 2.3), y + .034 * math.sin(k * 2.3), z - .13 - .04 * k, .04, paints[k % 2], 7, 1.)
    with m.at(.62, y + .06, z - .12, tip=-70):
        lathe(m, "wicker", [(0, -.004), (.2, -.006), (.2, 0), (.1, .012), (.095, .09), (.07, .115), (0, .11)], seg=12, limit=40, tint="straw")


def _wheel(m, r, paint, line):
    """A wooden wheel with an iron tyre, its axis along z, the outside up if its frame was tipped to the road."""
    a = np.linspace(0, 2 * math.pi, 21)
    tube(m, "gloss", np.stack([(r - .035) * np.cos(a), (r - .035) * np.sin(a), 0 * a], -1), .032, 6, end="none", tint=paint)
    lathe(m, "iron", [(r - .012, .026), (r - .012, -.026), (r + .008, -.026), (r + .008, .026), (r - .012, .026)], seg=20, limit=60, tint="charcoal")
    lathe(m, "gloss", [(0, -.07), (.05, -.07), (.065, -.03), (.065, .03), (.05, .07), (.03, .085), (0, .085)], seg=10, limit=40, tint=line)
    for k in range(10):
        c, s = math.cos(k * math.pi / 5), math.sin(k * math.pi / 5)
        beam(m, "gloss", (c * .05, s * .05, 0), (c * (r - .05), s * (r - .05), 0), .03, .036, bevel=0, end="none", tint=paint)


def _tongue(m, p, q, y, z, way, paint):
    """The round end of one stripe of an awning, hanging over its edge from p to q."""
    drop = np.array([((p + q) / 2 + (q - p) / 2 * math.cos(t), y + way * .012, z - .07 - .09 * math.sin(t)) for t in np.linspace(0, math.pi, 5)] + [(p, y, z), (q, y, z)])
    m.put("canvas", drop, [(j, (j + 1) % 7, 5) for j in range(4)] + [(0, 5, 6)], np.repeat([[0, float(way), 0]], 7, 0), drop[:, ::2], tint=paint)


def _barrel(m, green, cream, red, z=2.2, rise=.42):
    """Striped canvas over hoops, with a scalloped edge, half-moon boards at its ends and the best shell he ever found on top."""
    x0, x1, mid, half = -1.62, 1.62, 1.09, .82
    a = np.linspace(0, math.pi, 10)
    arc = np.stack([mid + half * np.cos(a), z + rise * np.sin(a)], -1)
    stops = np.linspace(x0, x1, 13)
    for k, (p, q) in enumerate(zip(stops, stops[1:])):
        m.grid("canvas", np.array([[(q, *c), (p, *c)] for c in arc]), None, tint=(green, cream)[k % 2])
        for y, way in ((mid + half, 1), (mid - half, -1)):
            _tongue(m, p, q, y, z, way, (green, cream)[k % 2])
    for x in (x0 + .03, x1 - .03, 0):
        tube(m, "varnish", [(x, y, h - .02) for y, h in arc], .018, 5, end="none", tint="tan")
    for y in (mid - half, mid + half):
        beam(m, "gloss", (x0, y, z - .02), (x1, y, z - .02), .045, .06, bevel=.005, tint=red)
    for x, a_, b_ in ((x1, (x1, mid - 1), (x1, mid + 1)), (x0, (x0, mid + 1), (x0, mid - 1))):
        with m.along(a_, b_):
            moon = np.stack([1 + (half - .01) * np.cos(a), z - .05 + rise * np.sin(a)], -1)
            plate(m, "gloss", moon, .02, y=-.01, tint=cream)
            flat(m, "gloss", [(red, moved(lay("FRESCO", "slab", fit=(.9, .17), arch=.25, fine=.025), 1, z + .11))], -.0125)
    with m.at(0, mid, z + rise + .1, tip=-28, lean=-20):
        shells.conch(m, .52, 2, knobs=.08)
    rod(m, "brass", (0, mid, z + rise - .05), (0, mid, z + rise + .16), .03, 7, tint=red)
    _hung(m, mid - half + .06, z - .05)
