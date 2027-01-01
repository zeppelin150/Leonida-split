"""What is written in front of the Old Costume House: its name on the lawn, a board that says what there is today, and two long banners of cloth between iron rods, each
with a picture over the words and the words climbing it."""
import numpy as np

from parts.wear import stain
from shop import letters
from shop.mesh import unit
from shop.outline import grow, lines, oblong
from shop.solids import beam, box, lathe, rod

from .lm_brick_work import plate

IRON = "#23262a"


def name(m, w=3.7, h=1.02, lift=.42):
    """The name of the house in wooden letters on a white board between two posts. 1,900 triangles."""
    frame = dict(bevel=.008, cut=9., tint="oxblood")
    box(m, "paint", (-w / 2, -.03, lift), (w / 2, .03, lift + h), bevel=0, cut=1.3, hide="lrtb", tint="white")
    for z in (lift, lift + h):
        beam(m, "gloss", (-w / 2, 0, z), (w / 2, 0, z), .1, .07, up=(0, 0, 1), **frame)
    for s in (-1, 1):
        x = s * (w / 2 + .05)
        beam(m, "gloss", (x, 0, -.3), (x, 0, lift + h + .16), .11, .11, up=(0, 1, 0), **frame)
        lathe(m, "gloss", [(.045, 0), (.03, .02), (.055, .05), (.06, .08), (.045, .115), (0, .13)], x, 0, lift + h + .16, 10, tint="oxblood")
        stain(m, "drip", s * w * m.rnd(.2, .4), lift + h - .04, .3, .6, .35, -.03)
    letters.raised(m, "gloss", letters.moved(letters.lay("OLD COSTUME HOUSE", "slab", fit=(w - .36, .5)), 0, lift + h * .6), .035, -.03, "oxblood", "#4a1c16", soft=0)
    letters.flat(m, "gloss", [("bottle", letters.moved(letters.lay("clothes, and who wore them", "script", fit=(w * .62, .22), fine=.05), 0, lift + h * .2))], -.032)


def easel(m, w=.74, h=.96):
    """A folding board on the pavement, written on both sides."""
    for turn, text, small in ((0, "TODAY:|CORSETS", "EXHALE"), (180, "MIND|THE TRAIN", "IT IS 1891")):
        with m.at(turn=turn), m.at(0, -.25, 0, tip=-13):
            with m.at(0, 0, .16 + h / 2):
                plate(m, text, w, h, "slab", "cream", "#2c3a30", small, "butter", thick=.02, hide="")
            for s in (-1, 1):
                beam(m, "varnish", (s * (w / 2 + .012), .0, 0), (s * (w / 2 + .012), .0, h + .2), .04, .03, up=(0, 1, 0), bevel=0, tint="#8a5a34")


def banner(m, x, top, paint, ink, words, small, figure, w=1.12, h=3.05, out=.34):
    """Its upper rod hangs at top, out before the wall. 1,300 triangles."""
    shape = oblong(w, h, 0, -h / 2)
    climb = letters.moved(letters.lay(words, "slab", fit=(h * .56, w * .74), fine=.07), 0, -h * .625, turn=90)
    foot = letters.moved(letters.lay(small, "block", fit=(w * .7, .1), fine=.08), 0, .14 - h)
    layers = [(paint, [[shape]]), (ink, [[grow(shape, -.045), grow(shape, -.065)[::-1]]]), (ink, letters.moved(figure, 0, -.78)), (ink, climb), (ink, foot)]
    cuts = [[(v, .01 - h - .02), (v, .01)] for v in lines(-w / 2, w / 2, .4)[1:-1]] + [[(-w / 2 - .01, -v), (w / 2 + .01, -v)] for v in lines(0, h, .35)[1:-1]]
    phase = m.rnd(0, 6)

    def belly(q):
        """The wind stands in the middle of the cloth, and runs over it in a slow wave."""
        full = np.sin(np.pi * np.clip(-q[:, 1] / h, 0, 1))
        return np.stack([q[:, 0], -out - full * (.05 + .03 * np.sin(q[:, 1] * 3 + q[:, 0] * 2 + phase)), q[:, 1]], -1)

    def over(q):
        a, b = np.array([.004, 0]), np.array([0, .004])
        return belly(q), unit(np.cross(belly(q + a) - belly(q - a), belly(q + b) - belly(q - b)))

    with m.at(x, 0, top):
        letters.flat(m, "canvas", layers, cuts=cuts, over=over, tone=lambda q: 1 - .22 * np.exp(-(q[:, 1] + h) / .5)[:, None] - .1 * np.exp(q[:, 1] / .2)[:, None])
        for z in (.0, -h):
            bracket(m, z, w, out)


def bracket(m, z, w, out):
    """A rod with a ball at either end, on two arms from the wall."""
    rod(m, "iron", (-w / 2 - .07, -out, z), (w / 2 + .07, -out, z), .02, 7, tint=IRON)
    for s in (-1, 1):
        x = s * (w / 2 + .035)
        rod(m, "iron", (x, 0, z), (x, -out, z), .014, 6, tint=IRON)
        lathe(m, "iron", [(0, -.035), (.03, -.018), (.035, 0), (.03, .018), (0, .035)], s * (w / 2 + .09), -out, z, 8, tint=IRON)
        with m.at(x, 0, z, tip=90):
            lathe(m, "iron", [(.05, 0), (.05, .012), (0, .012)], seg=8, tint=IRON)


def hat():
    """A hat with a brim as wide as the door and most of a bird on it."""
    a = np.linspace(0, 2 * np.pi, 29)[:-1]
    brim = np.stack([.45 * np.cos(a), .085 * np.sin(a) + .05 * np.cos(a) ** 2], -1)
    crown = np.array([(-.2, .115), (.2, .115), (.185, .27), (.11, .33), (-.11, .33), (-.185, .27)])
    t = np.linspace(0, 1, 9)
    spine = np.stack([-.12 + .1 * t + .46 * t ** 2, .36 + .34 * t - .2 * t ** 2.5], -1)
    wide = (.075 * np.sin(np.pi * t ** .8) + .004)[:, None] * (-.6, 1)
    return [[brim], [crown], [np.concatenate([spine - wide, (spine + wide)[::-1]])]]


def fan():
    """An open fan, its sticks showing between the leaves."""
    out = []
    for k in range(7):
        a, b = np.radians(18 + k * 20.6), np.radians(18 + k * 20.6 + 17.5)
        mid = (a + b) / 2
        leaf = [(r * np.cos(t), r * np.sin(t)) for r, t in ((.25, a), (.5, a), (.535, mid), (.5, b), (.25, b))]
        stick = [(.03 * np.cos(mid) + s * .008 * np.sin(mid) + r * np.cos(mid), .03 * np.sin(mid) - s * .008 * np.cos(mid) + r * np.sin(mid)) for r, s in ((0, 1), (.205, 1), (.205, -1), (0, -1))]
        out += [[np.array(leaf)], [np.array(stick)]]
    return letters.moved(out, 0, .02, size=1.02)
