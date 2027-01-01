"""Behind the Cigar Baron's House: what is left of the factory. Its name on the boards, the lean-to where leaf still hangs to dry, and the bales that came
this morning on a cart nobody has taken back."""
import math

import numpy as np

from parts import cloth, roofs
from parts.signs_more import painted                        # noqa: F401  it teaches the shop the paint that flakes off walls
from shop import letters
from shop.outline import oblong
from shop.solids import beam, box, lathe, rod, tube

from .lm_houses2_cigar import BACK, BACK_RISE, HX, LOW
from .lm_houses2_cigar_things import hands

A, B, DEEP = -9.42, -4.95, 1.                             # the lean-to: from here to there along the wall, and how far it stands out
HIGH, EAVE, GROUND = 2.78, 2.16, .03                      # its roof at the wall and in front, and the yard
GREYWOOD, SACKING = "#a3978a", "#c8ab7e"


def behind(m):
    with m.along((A, BACK), (B, BACK)):
        shed(m, B - A)
    with m.along((-HX, BACK), (HX, BACK)):
        on_boards(m, "FÁBRICA DE TABACOS", HX - 4.05, 4.24, 9.3, .68, "#54372a", LOW, BACK_RISE)
        delivery(m)


def on_boards(m, text, x, z, wide, high, ink, foot, rise, left=.83):
    """Words painted on lapped boards long ago, their middle at x, z. Every board carries its own strip of them, and leans as the board does."""
    words = letters.moved(letters.lay(text, "slab", fit=(wide, high), fine=.05), x, z)
    every = np.concatenate([q for word in words for q in word])
    (x0, z0), (x1, z1) = every.min(0) - .02, every.max(0) + .02
    feet = foot + rise * np.arange(math.ceil((z0 - foot) / rise), math.ceil((z1 - foot) / rise))
    laps = [[oblong(x1 - x0, .009, (x0 + x1) / 2, v - .002)] for v in feet]
    out = lambda q: .0225 - .016 * ((q[:, 1] - foot) / rise % 1)
    place = lambda q: (np.stack([q[:, 0], -out(q), q[:, 1]], -1), np.repeat([[0., -1, 0]], len(q), 0))
    worn = lambda q: np.clip(left + .07 * np.sin(q[:, 0] * 1.9) * np.sin(q[:, 1] * 9 + q[:, 0]), 0, 1)
    letters.flat(m, "wallpaint", [(ink, words), ("-", laps)], fade=worn, over=place)


# the lean-to --------------------------------------------------------------------------------------------------------

def shed(m, long):
    """Old posts under wavy sheets of cement and two or three of red tin, boards at both ends, and laths of leaf: green where it was hung yesterday, brown where it is ready."""
    look, front = dict(bevel=0, end="none", tint=GREYWOOD, vary=.08), -DEEP + .06
    roof_at = lambda y: HIGH + (HIGH - EAVE) * y / DEEP     # y is negative out here
    for x in np.linspace(.06, long - .06, 4):
        beam(m, "dock", (x, front, -.2), (x + m.rnd(-.025, .025), front, EAVE - .03), .085, .085, **look)
    beam(m, "dock", (-.06, front, EAVE - .045), (long + .06, front, EAVE - .05), .06, .1, **{**look, "end": "flat"})
    for x in np.linspace(.06, long - .06, 7):
        beam(m, "dock", (x, 0, HIGH - .06), (x, -DEEP - .12, roof_at(-DEEP - .12) - .06), .05, .07, hide="t", **{**look, "end": "flat"})
    low = -DEEP - .2
    with roofs.laid(m, [(-.14, low, roof_at(low)), (long + .14, low, roof_at(low)), (long + .14, 0, HIGH), (-.14, 0, HIGH)]) as flat:
        roofs.corrugated(m, flat, "#b1a998", .1, .012, .83, stuff="cement", mix=(("paint", "#8f6044", .34), ("cement", "#938d7f", .3)), ragged=.07, age=.5, under=True)
    beam(m, "seam", (-.1, -.05, HIGH + .05), (long + .1, -.05, HIGH + .05), .11, .008, up=(0, -.55, 1), bevel=0, tint="#84817a")
    _ends(m, long, roof_at)
    _laths(m, long)


def _ends(m, long, roof_at):
    """Upright boards with gaps between them, for the draught."""
    for x in (-.012, long + .012):
        for k in range(5):
            y = -.12 - k * .182
            box(m, "bare", (x - .01, y - .075, m.rnd(.08, .22)), (x + .01, y + .075, roof_at(y) - .1), bevel=0, tint=m.pick(("#b9ac97", "#a79b89", "#c9bda8")))
        beam(m, "dock", (x, -.02, 1.05), (x, -DEEP + .1, 1.05), .05, .06, bevel=0, tint=GREYWOOD)


def _laths(m, long):
    """Three laths, and on each of them the leaf of three different weeks."""
    weeks = ((.04, .3, "banana", (1., .9, .55), .42), (.34, .62, "torn", (1., .72, .36), .36), (.66, .96, "beech", (1., .9, .8), .95))      # a small banana leaf has the shape
    for y, z, count in ((-DEEP + .2, 1.97, 7), (-DEEP + .2, 1.24, 7), (-.42, 2.2, 5)):
        rod(m, "bare", (0, y, z + .012), (long, y, z + .012), .014, 5, end="none", tint="#b9a98c")
        for a, b, leaf, tint, broad in weeks:
            hands(m, (a * long, y, z), (b * long, y, z), count, .6, 5, leaf, tint, cord=False, broad=broad)


# the delivery -------------------------------------------------------------------------------------------------------

def delivery(m):
    """Five bales of leaf against the wall, in the frame of the back wall, and the cart they came on."""
    for k, (x, y, z, turn) in enumerate(((16.55, -.4, 0, 4), (17.36, -.38, 0, -3), (16.98, -.37, .45, 9))):
        bale(m, x, y, GROUND + .012 + z, turn, ("LOTE 7", "", "LOTE 9")[k])
    with m.at(18.42, -.52, GROUND, turn=-6, tip=-17):
        _cart(m)
        bale(m, 0, -.27, .05, 90, "", up=True)


def bale(m, x, y, z, turn=0., mark="", w=.76, d=.5, t=.45, up=False):
    """Leaf sewn into sacking, two ropes round it, standing on end if up. 270 triangles, and 90 more with the number of its lot."""
    s, fat = (np.array(v)[:, None] for v in ((-1, -1, -.92, 0, .92, 1, 1), (0, .86, 1, 1.03, 1, .86, 0)))
    a = np.linspace(0, 2 * math.pi, 13)[None]
    across, high = (np.sign(np.round(v, 6)) * np.abs(v) ** .42 for v in (np.cos(a), np.sin(a)))
    p = np.stack([s * w / 2 * np.ones(13), fat * d / 2 * across, t / 2 + fat * t / 2 * high], -1)
    with m.at(x, y, z, turn=turn), m.at(0, 0, w / 2 if up else 0, lean=90 if up else 0), m.at(0, 0, -t / 2 if up else 0):
        at = np.stack(np.broadcast_arrays((s + 1) / 2, a / math.pi), -1)
        cloth.lay(m, p, cloth._quads(7, 13)[:, ::-1], at, "burlap", SACKING, fold=.1, vary=.1, stuff=cloth.SACK)
        for q in (-.24, .23):
            tube(m, "rope", np.stack([np.full(13, q * w), 1.035 * d / 2 * across[0], t / 2 + 1.035 * t / 2 * high[0]], -1)[::2], .011, 4, end="none")
        if mark:
            letters.flat(m, "paint", [("#2c2a28", letters.moved(letters.lay(mark, "stencil", fit=(w * .42, t * .34), fine=.06), 0, t / 2))], -d / 2 * 1.03 - .004)


def _cart(m, high=1.28, w=.2, tint="#3f6b5a"):
    """A sack truck that leans back: two bars with handles, rungs, a plate at its foot, two wheels."""
    for s in (-1, 1):
        tube(m, "iron", [(s * w, 0, .03), (s * w, 0, high - .12), (s * w, .06, high), (s * w, .17, high + .03)], .015, 6, tint=tint)
        with m.at(s * (w + .055), .1, .12, lean=90):
            lathe(m, "rubber", [(.045, -.025), (.12, -.028), (.12, .028), (.045, .025)], seg=12, limit=50, tint="charcoal")
            lathe(m, "iron", [(0, -.032), (.05, -.03), (.05, .03), (0, .032)], seg=8, limit=40, tint=tint)
        rod(m, "rubber", (s * w, .1, high + .018), (s * w, .18, high + .032), .02, 6, tint="charcoal")
    rod(m, "iron", (-w - .07, .1, .12), (w + .07, .1, .12), .01, 5, tint="silver")
    for z in (.3, .62, .94):
        rod(m, "iron", (-w, 0, z), (w, 0, z), .012, 5, end="none", tint=tint)
    box(m, "iron", (-w - .05, -.27, .02), (w + .05, .01, .032), bevel=0, tint=tint)
