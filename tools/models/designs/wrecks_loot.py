"""What smugglers lose: bales wrapped in plastic and tape, packets, drums, hoses, an old lorry's diesel."""
import math

import numpy as np

from parts import fittings, props
from shop.mesh import unit
from shop.solids import box, lathe, rod, tube

WRAPS = (("#8b7a58", "#d9c9a0"), ("#26282b", "#b98a3e"), ("#3b4a57", "#c9c4b4"), ("#6d6a5c", "#a8392c"))          # wrapping and tape


def pillow(half, soft=.34, rows=6, cols=10):
    """A block with puffed sides and rounded corners, as a net of corners from its foot up."""
    up, turn = np.linspace(-math.pi / 2, math.pi / 2, rows), np.linspace(0, math.tau, cols + 1)
    power = lambda v: np.sign(v) * np.abs(v) ** soft
    ring = np.stack([power(np.cos(turn)), power(np.sin(turn))], -1)
    net = [np.column_stack([ring * power(math.cos(a)) * half[:2], np.full(cols + 1, power(math.sin(a)) * half[2])]) for a in up]
    return np.array(net)


def bale(m, x=0., y=0., z=0., turn=0., tip=0., lean=0., look=0, size=1., torn=False, mark=None, edged=False):
    """A bale of .58 by .8 and .4 high, its tape round it both ways. torn: a corner has burst and its packets show. 300 triangles, torn 480.
    edged: the tape's edges go down to the wrap, for a bale along which one looks."""
    wrap, tape = WRAPS[look % len(WRAPS)]
    with m.at(x, y, z + .2 * size, turn=turn, tip=tip, lean=lean, size=size):
        net = pillow((.29, .4, .2))
        net = net + (np.sin(net * 17 + look) * .008)[..., [1, 2, 0]]
        rounds = (((net[:, 2] + net[:, 3]) / 2, (net[:, 7] + net[:, 8]) / 2, (-.05, 0, 0)), (net[:, 0].copy(), net[:, 5], (0, .045, 0)))          # the tape lies on the bale's own corners
        if torn:
            net[3:, 2:5] *= (.8, .86, .55)
        m.grid("plastic", net, tint=wrap, vary=.06)
        for one, other, wide in rounds:
            band = np.concatenate([one, other[-2::-1]]) * ((1.024, 1.02, 1.035) if torn else (1.008, 1.006, 1.02))
            if torn:          # here it hangs free and has another side
                m.both("plastic", np.array([band + wide, band - wide]), thick=.003, tint=tape)
            else:
                m.grid("plastic", np.array([band + wide, band - wide]), tint=tape)
            for edge in (band + wide, (band - wide)[::-1])[:2 * edged]:
                m.grid("plastic", np.array([edge * .975, edge]), tint=tape)
        if torn:
            for k, (u, v) in enumerate(((.1, .1), (.2, .24), (.02, .27), (.16, .12))):
                packet(m, u, v, .1 + .045 * (k == 3), turn=m.rnd(-25, 25), tip=m.rnd(-14, 14))
        if mark:
            box(m, "paint", (-.1, -.14, .199), (.1, .06, .207), bevel=0, hide="b", tint=mark)


def packet(m, x=0., y=0., z=0., turn=0., tip=0., tint=None):
    """One kilo, in clear wrap with a band of brown tape. 40 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        box(m, "plastic", (-.06, -.1, 0), (.06, .1, .045), bevel=.012, tint=tint or m.pick(("#ddd8c8", "#d4ccb4", "#c9bfa4")))
        box(m, "plastic", (-.062, -.025, .002), (.062, .025, .047), bevel=0, hide="b", tint="#9a7440")


def spill(m, spots, r=.7):
    """Packets lying as they slid out, round each spot (x, y, z, how many)."""
    for x, y, z, count in spots:
        for _ in range(count):
            a, d = m.rnd(0, math.tau), r * m.rnd(.1, 1) ** .6
            packet(m, x + math.cos(a) * d, y + math.sin(a) * d, z + m.rnd(0, .03), m.rnd(0, 360), m.rnd(-20, 20))


def stacked(m, x0, y0, z, across, along, high, gone=.15):
    """Bales in rows, packed by hand: none quite straight, some missing from the top."""
    for i in range(across):
        for j in range(along):
            for k in range(high):
                if k == high - 1 and m.chance(gone):
                    break
                bale(m, x0 + i * .6 + .29, y0 + j * .83 + .4, z + k * .4, m.rnd(-3, 3), look=int(m.rnd(0, 4)), edged=True)


def drum(m, x=0., y=0., z=0., turn=0., tip=0., tint="royal"):
    """A plastic fuel drum with its two rings and its bungs. 190 triangles."""
    with m.at(x, y, z, turn=turn, tip=tip):
        lathe(m, "plastic", [(.0, 0), (.25, 0), (.28, .03), (.28, .26), (.295, .28), (.295, .31), (.28, .33), (.28, .58), (.295, .6), (.295, .63), (.28, .65), (.28, .85), (.25, .88), (0, .87)], seg=12, tint=tint)
        for s in (-.15, .15):
            rod(m, "plastic", (s, 0, .86), (s, 0, .905), .03, 6, tint="charcoal")


def hose(m, points, r=.022, tint="#2b2d2c", stuff="rubber"):
    """A hose through points, softly."""
    tube(m, stuff, fittings.bend(points, r * 6, 3), r, 6, tint=tint)


def engine(m, x=0., y=0., z=0., turn=0., tint="#5d6b52"):
    """The diesel out of a lorry: block, rocker cover, manifold, belt wheels, filter, shaft. 700 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-.24, -.5, .12), (.24, .45, .62), bevel=.03, tint=tint)
        box(m, "steel", (-.3, -.42, 0), (.3, .38, .14), bevel=.04, tint="charcoal")
        box(m, "steel", (-.13, -.44, .62), (.13, .4, .78), bevel=.04, tint=tint)
        for k in range(4):
            tube(m, "rust", [(.13, -.33 + k * .2, .68), (.26, -.33 + k * .2, .68), (.32, -.33 + k * .2, .58)], .032, 6)
        rod(m, "rust", (.32, -.42, .56), (.32, .5, .56), .05, 8)
        for cx, cz, r in ((0, .3, .15), (.14, .56, .08), (-.16, .52, .09)):
            rod(m, "iron", (cx, .46, cz), (cx, .52, cz), r, 12, tint="charcoal")
        rod(m, "steel", (-.34, -.1, .3), (-.34, -.1, .55), .07, 9, tint="red")
        rod(m, "steel", (0, -.5, .3), (0, -.82, .3), .11, 9, tint=tint)
        for k in range(5):
            rod(m, "iron", (.0, -.34 + k * .17, .78), (.0, -.34 + k * .17, .8), .025, 6, tint="silver")
        hose(m, [(-.2, .3, .6), (-.34, .46, .7), (-.3, .7, .4)], .025)


def jugs(m, spots, tints=("red", "#d9d3c0", "royal")):
    """Fuel cans, standing or fallen over: (x, y, z, turn, tip)."""
    for k, (x, y, z, turn, tip) in enumerate(spots):
        props.prop(m, "jerrycan", x, y, z, turn=turn, tip=tip, tint=tints[k % len(tints)], light=True, stuff="plastic")


def bolts(m, spots, out, r=.014):
    """Heads of bolts."""
    for p in spots:
        rod(m, "iron", p, np.add(p, unit(out) * .012), r, 6, tint="silver")
