"""The landing place of Hacienda Tapia: a round of concrete painted the red of its roofs, worn bare where the skids come down."""
import numpy as np

from parts import fittings, household, signs_more, wear, yard_more
from parts.lamps import glow
from shop.colour import tint as light
from shop.order import model
from shop.outline import circle
from shop.solids import box, lathe, sweep

from .hacienda_plan import BLUE, GOLD

R, TOP, PAINT = 10., .18, 8.9                               # the slab and its height, and how far out the paint goes
RED, BARE, WHITE = "#a35a40", "#b4ab9b", "#e9e4d8"


@model("cayo_hacienda_helipad_01", dirt=.9)
def helipad(m, n):
    edge = circle(R, 48)
    sweep(m, "concrete", [(0, -.3), (0, TOP - .03), (-.03, TOP), (-.5, TOP)], [(x, y, 0) for x, y in edge], closed=True, ring_closed=False, smooth=True, limit=50, tint=BARE)
    band(m, "concrete", PAINT, R - .5, 0, BARE)
    field(m)
    band(m, "steel", PAINT - .62, PAINT, .003, WHITE), band(m, "steel", PAINT - .8, PAINT - .7, .003, BLUE)
    band(m, "steel", 3.95, 4.15, .003, GOLD)
    letter(m)
    worn(m)
    joints(m)
    lights(m)
    firepoint(m)


def field(m, seg=48):
    """The red, bleached by the sun in clouds and blown thin in the middle, where the wind of the blades carries the sand."""
    far, t = np.array([8.9, 7.9, 6.8, 5.6, 4.4, 3.2, 2., 1., 0]), np.linspace(0, 2 * np.pi, seg + 1)
    net = np.stack([np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + TOP]) for r in far])
    x, y = net[..., 0], net[..., 1]
    pale = .2 + .17 * np.sin(x * .9 + 1.3 * np.sin(y * .7)) + .14 * np.sin(y * 1.1 - x * .4 + 2) + .3 * np.exp(-((np.hypot(x, y) - 2.6) / 1.5) ** 2)
    pale = np.clip(pale, 0, .75)[..., None]
    m.grid("concrete", net, None, net[..., :2], tint=(light(RED) * (1 - pale) + light(BARE) * pale).reshape(-1, 3))


def band(m, stuff, a, b, up, tint, seg=48):
    """A flat ring from a to b."""
    t = np.linspace(0, 2 * np.pi, seg + 1)
    net = np.stack([np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + TOP + up]) for r in (b, a)])
    m.grid(stuff, net, None, net[..., :2], tint=tint)


def letter(m):
    """The H, white with a blue shadow at its edge, and under it how much the slab will bear."""
    bars = ((-1.9, -2.6, -1.1, 2.6), (1.1, -2.6, 1.9, 2.6), (-1.1, -.4, 1.1, .4))
    for up, grow, tint in ((.002, .1, BLUE), (.005, 0, WHITE)):
        for k, (x0, y0, x1, y1) in enumerate(bars):
            gx = grow * (1 if k < 2 else -1)
            m.quads("steel", [[(x0 - gx, y0 - grow, TOP + up), (x1 + gx, y0 - grow, TOP + up), (x1 + gx, y1 + grow, TOP + up), (x0 - gx, y1 + grow, TOP + up)]], tint=tint)
    with m.at(0, -5.9, TOP + .004, tip=-90):
        signs_more.painted(m, "3 T", 0, .5, 1., ink=WHITE, left=.88)


def worn(m):
    """Paint rubbed off down to the pale slab where skids land, black scuffs across it, oil and spilled fuel."""
    with m.at(0, 0, TOP + .007, tip=-90):
        for s in (-1, 1):
            for x, y, w, h in ((1.5, 1.1, .5, 1.5), (1.25, -1.3, .42, 1.1), (1.62, -2.3, .36, .6)):
                flake(m, s * x + m.rnd(-.1, .1), y + m.rnd(-.25, .25), w, h)
        for x, y, w, h in ((.2, .1, .8, .3), (3.1, -2.2, .7, .4), (-4.6, 1.9, .9, .5), (-2.9, 4.4, .6, .35), (5.9, 1.2, .5, .6), (1.4, -4.8, .7, .4)):
            flake(m, x, y, w, h)
    for s in (-1, 1):
        for k in range(7):
            wear.stain(m, "soot", s * 1.35 + m.rnd(-.4, .4), m.rnd(-1.8, 1.4), .2, m.rnd(2., 3.8), .95, TOP + .011 + .0008 * k, flat=True)
    yard_more.oil(m, .3, .9, TOP + .018, 1.1, .7), yard_more.oil(m, -3.2, -4.6, TOP + .018, .7, .5)
    for a, far, size in ((40, 6.6, 2.6), (170, 7.2, 3.), (255, 6., 2.4), (320, 8., 2.)):
        a = np.radians(a)
        wear.stain(m, "blot", far * np.cos(a), far * np.sin(a), size, size * .7, .3, TOP + .009, flat=True)


def flake(m, x, y, w, h, count=17):
    """A bare place in the paint, its rim eaten into, and a few crumbs gone beside it; drawn lying, as the letters are."""
    for cx, cy, size, n in ((x, y, 1., count), (x + w * .75, y + h * .3, .2, 6), (x - w * .7, y - h * .45, .16, 6), (x + w * .5, y - h * .7, .13, 5)):
        t = 2 * np.pi * np.arange(n) / n
        r = m.dice.uniform(.55, 1.15, n)
        rim = np.column_stack([cx + w * size / 2 * r * np.cos(t), 0 * t, cy + h * size / 2 * r * np.sin(t)])
        m.put("concrete", np.vstack([rim, [(cx, 0, cy)]]), [(k, (k + 1) % n, n) for k in range(n)], uv=np.vstack([rim, [(cx, 0, cy)]])[:, [0, 2]], tint=m.pick((BARE, "#a89f8f", "#bdb4a3")))


def joints(m):
    """Saw cuts filled with tar, clear of the letter, and a crack that someone has poured full."""
    for c in (-5, 0, 5):
        half = np.sqrt((R - .5) ** 2 - c * c)
        for way, stop in ((0, 2.), (1, .5)):                                   # up to the blue edge of the letter
            cuts = [(-half, half)] if c else [(-half, -stop), (stop, half)]
            for a, b in cuts:
                p = [(a, c - .014), (b, c - .014), (b, c + .014), (a, c + .014)]
                p = p if way == 0 else [(-y, x) for x, y in p]
                m.quads("rubber", [[(*q, TOP + .0075) for q in p]], tint="charcoal")
    line = np.array([(5, 2.2), (5.7, 2.6), (6.2, 2.45), (7., 3.2), (7.5, 3.15), (8.3, 3.9)])
    side = np.array([.0, .016, .01, .018, .012, .0])[:, None] * (-.5, 1)
    m.grid("rubber", [np.column_stack([line + s * side, np.full(6, TOP + .0078)]) for s in (-1, 1)], tint="charcoal")


def lights(m):
    """Low lamps round the edge with green glass, rings in the slab to tie the machine to."""
    for k in range(14):
        a = 2 * np.pi * (k + .5) / 14
        stuff, paint = glow(k % 4 == 0 and k < 13, "#9fe8a8")
        x, y = 9.55 * np.cos(a), 9.55 * np.sin(a)
        lathe(m, "steel", [(.15, 0), (.15, .01), (.09, .03)], x, y, TOP, 10, limit=40, tint="#8a8b86")
        lathe(m, stuff, [(.088, .025), (.072, .08), (0, .1)], x, y, TOP, 8, limit=80, tint=paint)
        with m.at(x, y, TOP, turn=np.degrees(a)):                             # a bar over the glass, for when a skid comes down on it
            box(m, "steel", (-.1, -.01, .1), (.1, .01, .112), bevel=0, tint="#c9a23a")
            for s in (-1, 1):
                box(m, "steel", (s * .1 - .007, -.01, .02), (s * .1 + .007, .01, .112), bevel=0, hide="b", tint="#c9a23a")
    for x in (-1, 1):
        for y in (-1, 1):
            with m.at(x * 3.2, y * 3.1, TOP):
                lathe(m, "steel", [(.15, .0), (.14, .012), (.1, .012), (.09, .004), (0, .004)], seg=12, limit=40, tint="#4a4a48")
                with m.at(0, .0, .016, turn=m.rnd(0, 180), tip=m.rnd(5, 9)):
                    fittings.loop(m, "chrome", [(.07 * np.cos(t), .07 + .07 * np.sin(t), 0) for t in np.linspace(0, 2 * np.pi, 11)], .011, 5)


def firepoint(m):
    """A red chest with two extinguishers on its front and a bucket of sand, well out of the way of the blades."""
    a = np.radians(128)                                       # its front looks at the letter
    with m.at(9.35 * np.cos(a), 9.35 * np.sin(a), TOP, turn=128 - 90):
        box(m, "steel", (-.5, -.2, .05), (.5, .22, .6), bevel=.02, tint="#b3261e", cut=.4)
        box(m, "steel", (-.52, -.23, .6), (.52, .24, .65), bevel=.015, tint="#a3211b")
        for x in (-.4, .4):
            box(m, "bare", (x - .05, -.18, 0), (x + .05, .2, .05), bevel=0, hide="bt", tint="charcoal")
        for x in (-.27, .27):
            household.extinguisher(m, x, -.2, .33)
        signs_more.painted(m, "FUEGO", 0, .16, .11, y=-.2, ink=WHITE, left=1.)
        lathe(m, "steel", [(.1, 0), (.14, .26), (.145, .265), (.13, .265), (.12, .2), (0, .24)], .82, .02, 0, 12, limit=50, tint="#b3261e")
