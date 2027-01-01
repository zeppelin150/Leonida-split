"""What stands in the lanes between the arcaded shops and their neighbours: a thing of its own for each, so that no two long walls tell the same story.

All of it is drawn in the frame of a wall, x along it, outside is -y, and keeps within an arm's length of it.
"""
import numpy as np

from parts import gardens, plants
from parts.mouldings import moulding
from parts.wear import stain
from shop.outline import circle
from shop.solids import beam, box, lathe, plate


def ladder(m, x0, x1, z, out=.11, high=.36, tint="#e2d3b4"):
    """A long ladder on two hooks, where it hangs until somebody paints the gutters. 150 triangles."""
    for v in (0, high):
        beam(m, "dock", (x0, -out, z + v), (x1, -out, z + v), .06, .05, up=(0, -1, 0), bevel=0, cut=2., tint=tint, vary=.08)
    for x in np.arange(x0 + .2, x1 - .1, .31):
        beam(m, "dock", (x, -out, z), (x, -out, z + high), .035, .03, up=(0, -1, 0), bevel=0, end="none", tint=tint, vary=.1)
    for x in (x0 + .7, x1 - .7):
        beam(m, "iron", (x, 0, z - .045), (x, -out - .09, z - .045), .03, .025, bevel=0, tint="charcoal"), beam(m, "iron", (x, -out - .08, z - .05), (x, -out - .08, z + .09), .03, .02, up=(0, -1, 0), bevel=0, tint="charcoal")


def mats(m, x, n=3):
    """Rolls of matting stood against the wall because the store is full. 45 triangles each."""
    for k in range(n):
        high, r = m.rnd(1.15, 1.75), m.rnd(.075, .105)
        with m.at(x + k * .25, -.32, 0, tip=-8, lean=m.rnd(-5, 5)):
            lathe(m, "wicker", [(r, 0), (r, high), (r * .35, high - .015), (0, high - .015)], seg=7, limit=40, tint=m.pick(("#c9b67c", "#b79f63", "#d8c894")), vary=.08)
            for z in (.2, high - .2):
                lathe(m, "rope", [(r + .006, z), (r + .006, z + .03)], seg=7, tint="#8a7350")


def breast(m, x, wide=1.5, out=.42, high=2., top=8.25, slim=.6, eave=7.05, tone="#f0d9c8", stuff="brick"):
    """The back of a baker's oven, built out through the wall, and its chimney going up past the eave. 170 triangles."""
    a, b = wide / 2, slim / 2
    plate(m, stuff, np.array([(-a, -.25), (a, -.25), (a, high), (b, high + .7), (b, eave), (-b, eave), (-b, high + .7), (-a, high)]) + (x, 0), out, y=-out, back=False, tint=tone)
    box(m, stuff, (x - b, -out, eave), (x + b, .06, top - .01), bevel=0, hide="bt", cut=1., tint=tone)
    for z, grow in ((top - .3, .035), (top - .12, .06)):
        box(m, stuff, (x - b - grow, -out - grow, z), (x + b + grow, .06 + grow, z + .12), bevel=0, tint=tone)
    for s in (-.14, .14):
        lathe(m, "terracotta", [(.1, 0), (.085, .3), (.11, .31), (.11, .36), (.07, .36), (.07, .2), (0, .2)], x + s, -out / 2 + .03, top, 8, limit=50)
    box(m, "iron", (x - .24, -out - .03, .34), (x + .24, -out, .74), bevel=.008, hide="f", tint="charcoal"), beam(m, "iron", (x + .12, -out - .06, .5), (x + .12, -out - .06, .62), .02, .03, bevel=0, tint="slate")
    stain(m, "soot", x, .95, 1., .9, .9, -out), stain(m, "soot", x, 6.2, .55, 1.4, .8, -out), stain(m, "moss", x - a * .5, .35, .8, .7, .7, -out)


def logs(m, x0, x1, rows=4, r=.08, deep=.36):
    """Firewood for the oven, sawn to one length and stacked. 15 triangles a log."""
    for k in range(rows):
        for x in np.arange(x0 + r * (1 + k % 2), x1 - r * (k % 2), 2 * r + .004):
            fat, far, first = r * m.rnd(.86, 1.), deep + m.rnd(-.03, .03), m.rnd(0, 60)
            with m.at(x, -.02, r + k * r * 1.72, tip=90, turn=m.rnd(-3, 3)):
                lathe(m, "bare", [(fat, 0), (fat, far)], seg=6, first=first, limit=70, tint="#9a7d62", vary=.12)
                lathe(m, "ply", [(fat, far), (0, far + .002)], seg=6, first=first, limit=70, tint=m.pick(("#e8cfa4", "#d9b886", "#c9a673")))


def herbs(m, x0, x1, z, rows=2, step=.64):
    """Planks on brackets with what goes into the syrup: mint, rue, oregano, in whatever held earth. 60 triangles a pot."""
    for k in range(rows):
        v = z + step * k
        box(m, "dock", (x0, -.3, v), (x1, -.03, v + .035), bevel=0, cut=1.6, tint="#a9937a")
        for x in (x0 + .25, (x0 + x1) / 2, x1 - .25):
            beam(m, "iron", (x, 0, v - .22), (x, -.25, v - .01), .03, .02, bevel=0, tint="charcoal")
        for x in np.arange(x0 + .18, x1 - .1, .36):
            if m.chance(.12):
                continue
            r, high, x = m.rnd(.075, .105), m.rnd(.13, .2), x + m.rnd(-.04, .04)
            stuff, tint = m.pick((("terracotta", None), ("terracotta", None), ("gloss", "white"), ("gloss", "royal"), ("gloss", "mustard"), ("zinc", "silver")))
            lathe(m, stuff, [(r * .72, 0), (r, high), (r * .86, high - .012)], x, -.16, v + .035, 7, limit=40, tint=tint)
            lathe(m, "soil", [(r * .88, high - .02), (0, high - .01)], x, -.16, v + .035, 7, tint="#a89a86")
            gardens.tuft(m, m.pick(("weed", "tuft", "dock", "geranium", "weed")), [(x, -.16, v + .02 + high)], m.rnd(.2, .34), 4, .5, heads=False)
        for f in (.27, .7):
            stain(m, "drip", x0 + (x1 - x0) * f + m.rnd(-.15, .15), v, .5, m.rnd(.6, .9), .6)


def jasmine(m, x, wide, high, cover=.9):
    """A jasmine that was a cutting when the house was built: leaves, and over them its flowers. 60 triangles a square metre."""
    with m.at(x, 0, .02):
        plants.climber(m, wide, high, "ivy", cover, .14, plain=True), plants.climber(m, wide, high, "white", cover * .96, .2, plain=True)
    moulding(m, [(x - .1, 0), (x - .1, -.36), (x + wide + .1, -.36), (x + wide + .1, 0)], "foot", 0, .32, .03, tint="stone", joint=0, steps=1)
    m.quads("soil", [[(x - .1, -.36, .312), (x + wide + .1, -.36, .312), (x + wide + .1, 0, .312), (x - .1, 0, .312)]], tint="#a89a86")


# what coolers show of themselves ----------------------------------------------------------------------------------------------

def fins(m, x0, x1, z0, z1, y, tint="white"):
    """What a cooler breathes through: bars over the dark. 30 triangles. rooftop.stick has a picture of them, which would be one more stuff for every house."""
    n = round((z1 - z0) / .036)
    m.quads("dark", [[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], tint="black")
    for z in z0 + (np.arange(n) + .5) * (z1 - z0) / n:
        m.quads("seam", [[(x0, y - .002, z - .006), (x1, y - .002, z - .006), (x1, y - .002, z + .006), (x0, y - .002, z + .006)]], tint=tint)


def guard(m, x, z, r, y, tint="white"):
    """A cooler's fan: the dark it turns in, and the wires in front of that. 110 triangles."""
    m.put("dark", [(p, y, q) for p, q in circle(r, 14, x, z)], [(0, k, k + 1) for k in range(1, 13)], tint="black")
    for k, wide in ((.97, .014), (.72, .008), (.47, .008)):
        out, in_ = circle(r * k, 14, x, z), circle(r * k - wide, 14, x, z)
        m.quads("seam", [[(p[0], y - .003, p[1]) for p in (in_[a - 1], out[a - 1], out[a], in_[a])] for a in range(14)], tint=tint)
    m.put("seam", [(p, y - .004, q) for p, q in circle(r * .2, 8, x, z)], [(0, k, k + 1) for k in range(1, 7)], tint=tint)
