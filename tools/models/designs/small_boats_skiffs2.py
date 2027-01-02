"""Four more skiffs of Islas del Sol: one being mended, the pearl diver's, the lamp fisher's, and one that nobody has bailed out for a year."""
import math

import numpy as np

from parts import animals, beach, birds, hulls_more, lamps, marine_more, shells, wear
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_marks as marks
from .small_boats_skiffs import floor_of


def mended(m):
    """Somebody's father built her and somebody's son is putting her right: two raw planks, red lead in every seam, a clamp left on overnight."""
    h = hulls_more.skiff(m, 6.4, 1.78, paint="#7d9a5c", inside="#a98b62", trims="#8a6a45", bare=(1, False), age=1., thwarts=(.3, .68), up=.44, aft=.08, stern=.42, stern_low=.34, rake=.85, low=.46, mid=.47)
    marks.old_coat(m, h, "#dcd3b8", .5, low=.3)
    new_planks(m, h), red_lead(m, h), marks.quarters(m, h, "#8a6a45")
    marks.tin_patch(m, h, -1.75, .5, .4, .2, True, -5, "steel", "#b04a33")
    z = floor_of(h)
    clamp(m, h, .85)
    with m.at(.1, -.35, z):
        lathe(m, "zinc", [(0, 0), (.085, 0), (.085, .17), (.09, .175), (.08, .175), (.08, .13)], seg=10), lathe(m, "gloss", [(.08, .135), (0, .135)], seg=10, tint="#a8412c")
        rod(m, "bare", (.03, .0, .1), (.12, .02, .3), .011, 5)
    lumber(m, h, z)
    marine_more.oar(m, (.5, -2.0, .62), (.26, .9, .6), blade="#dcd3b8"), marine_more.oar(m, (.38, -2.1, .62), (.12, .8, .64), blade="#a8412c")
    marks.bailer(m, -.22, -1.3, z, 40)
    marks.painter(m, h)


def new_planks(m, h):
    """A raw plank that runs from her shoulder to the stem, with its nails, over the old one on the port side."""
    for left, row, a, b in ((True, (2.52, 2.74), -.35, 2.75), (False, (2.27, 2.49), -2.2, .4)):
        y = np.linspace(a, b, 10)
        s = np.interp(y, h.net[32, :, 1], np.linspace(0, 1, len(h.net[32]) - 1 + 1) ** .8)
        p = h.skin_at(s, row) + np.array([[(.036, 0, 0)], [(.03, 0, 0)]]).reshape(2, 1, 3)
        with m.at(mirror=left):
            m.grid("freshply", p, uv=p[..., 1:])
            edge = np.stack([p[0] - (.034, 0, 0), p[0]])
            m.grid("freshply", edge), m.grid("freshply", np.stack([p[1], p[1] - (.028, 0, 0)]))
            m.quads("freshply", [np.stack([edge[0, k], p[0, k], p[1, k], p[1, k] - (.028, 0, 0)])[::way] for k, way in ((0, 1), (-1, -1))])
            for k in (0, 1, 4, 5, 8, 9):
                for t in (.25, .75):
                    c = p[0, k] * (1 - t) + p[1, k] * t + (.002, .03 if k < 9 else -.03, 0)
                    m.quads("rust", [[c + (0, i * .007, j * .007) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]])


def red_lead(m, h):
    """Red lead brushed along the seams and over the worst places, in a hurry."""
    for s, way in marks.both(h, m):
        raw = ((.19, -2.9, -.6, .1), (.18, .5, 1.9, .09), (.33, -2.5, -1.3, .08)) if way > 0 else ((.19, -2.7, .9, .1), (.43, -2.8, -1.1, .09), (.33, 1.0, 2.1, .07))
        for z, a, b, v in raw:
            marks.brushed(s, way, a, b, z, v, "#a04530")


def clamp(m, h, y):
    """A carpenter's clamp that holds the new plank to the rail."""
    x, z = h.rail(y)
    with m.at(-x, y, z):
        box(m, "iron", (-.1, -.018, -.2), (-.075, .018, .07), .004, tint="#2f5b94"), box(m, "iron", (-.1, -.018, .045), (.12, .018, .07), .004, tint="#2f5b94"), box(m, "iron", (.095, -.018, -.1), (.12, .018, .07), .004, tint="#2f5b94")
        rod(m, "zinc", (.18, 0, -.08), (.04, 0, -.08), .01, 6), rod(m, "zinc", (.17, -.07, -.08), (.17, .07, -.08), .006, 5)


def lumber(m, h, z):
    """What is left of the new wood, laid along the thwarts, shavings under it."""
    for k, (x, a, b) in enumerate(((-.3, -2.3, 1.9), (-.14, -2.0, 1.7), (-.24, -1.9, 2.1))):
        up = .6 + .024 * (k == 2)
        beam(m, "freshply", (x, a, up), (x + .05, b, up + .04), .14, .022, bevel=.002, vary=.08)
    for _ in range(9):
        x, y = m.rnd(-.4, .4), m.rnd(-.9, .9)
        with m.at(x, y, z + .004, turn=m.rnd(0, 360)):
            m.both("freshply", [[(-.06, -.014, .0), (-.02, -.014, .03), (.03, -.014, .024), (.06, -.014, .0)], [(-.06, .014, .0), (-.02, .014, .03), (.03, .014, .024), (.06, .014, .0)]], thick=.002)


# the pearl diver ------------------------------------------------------------------------------------------------

def diver(m):
    """Pulmón goes out to the oyster beds: long and low, the air pump amidships, eighty metres of yellow hose, and a ladder to climb back by."""
    h = hulls_more.skiff(m, 6.4, 1.75, aft=.03, paint="#ddd9cb", inside="#6fa3b5", trims="#a8463a", strakes=3, age=.8, thwarts=(.17, .6), free=.58, up=.24, rake=.45, stern=.84, stern_low=.78, mid=.5)
    marks.old_coat(m, h, "#4f86a6", .4, low=.5)
    marks.band(m, h, "#a8463a", .11, .1), marks.quarters(m, h, "#a8463a")
    marks.called(m, h, "PULMÓN", "", ink="#a53a30", font="western", high=.14, at=.2, drop=.25, split=(("PUL", "MÓN"),))
    foredeck(m, h)
    z = floor_of(h)
    pump(m, .02, -.25, z)
    y, top = 2.05, h.rail(2.05)[1]
    marks.coil(m, 0, y - .05, top + .02, .27, 5, "#dfb748", .016, "plastic", 4, 11, .8), marks.coil(m, .1, .95, z, .3, 4, "#dfb748", .016, "plastic", 4, 11, 1.5)
    tube(m, "plastic", [(.2, -.05, z + .3), (.38, .25, z + .1), (.4, .7, z + .03)], .016, 5, tint="#dfb748")
    basket(m, -.3, -1.25, z), basket(m, .28, -1.35, z, 40)
    for k, (x, v, t) in enumerate(((-.38, -1.25, 20), (-.2, -1.3, 120), (.25, -1.32, 250), (.35, -1.4, 80), (-.3, -1.15, 200))):
        shells.conch(m, x, v, z + .22 + .02 * (k % 2), t, .2, fine=0)
    ladder(m, h, .55)
    marine_more.outboard(m, 0, -3.2, .62, tint="#a53a30", band="#ddd9cb", turn=-8)
    with m.at(-.1, -2.1, h.skin_at([.17], [2.56])[0, 0, 2] + .08, turn=170, tip=-90):
        beach.fins(m, 0, 0, 0, tint="#3f9fa0")
    marks.can(m, .3, -2.75, floor_of(h, .08), 70, "#dcae45")
    marks.painter(m, h)


def foredeck(m, h):
    """Boards across her bow, to stand on and to keep the hose dry."""
    for a in np.linspace(1.5, 2.66, 9):
        b = a + .135
        q = [(-h.rail(a)[0] + .04, a), (h.rail(a)[0] - .04, a), (h.rail(b)[0] - .04, b), (.04 - h.rail(b)[0], b)]
        z0, z1 = h.rail(a)[1] + .012, h.rail(b)[1] + .012
        m.quads("paint", [[(*q[0], z0), (*q[1], z0), (*q[2], z1), (*q[3], z1)]], uv=[[(p[0], p[1]) for p in q]], tint="#a9a08a", vary=.09)
    w, z = h.rail(1.5)
    box(m, "paint", (-w + .04, 1.485, z - .1), (w - .04, 1.5, z + .012), .003, tint="#a53a30")
    wear.stain(m, "mud", 0, 2.0, .9, .8, .6, h.rail(2.)[1] + .016, flat=True)


def pump(m, x, y, z):
    """A paint sprayer's compressor: a red tank with an engine on top, which breathes for the man below."""
    with m.at(x, y, z + .2, turn=90):
        with m.at(0, 0, 0, lean=90):
            lathe(m, "steel", [(0, -.42), (.08, -.41), (.15, -.36), (.16, -.3), (.16, .3), (.15, .36), (.08, .41), (0, .42)], seg=12, limit=50, tint="#b0392c")
        for s in (-.26, .26):
            box(m, "steel", (s - .02, -.15, -.19), (s + .02, .15, -.05), .004, tint="charcoal")
        box(m, "steel", (-.34, -.1, .155), (.34, .1, .175), .004, tint="charcoal")
        box(m, "iron", (-.3, -.09, .175), (-.06, .09, .36), .025, tint="grey"), box(m, "steel", (-.32, -.1, .36), (-.06, .1, .45), .03, tint="#dcae45")
        box(m, "iron", (.12, -.06, .175), (.26, .06, .3), .01, tint="charcoal")
        for k in range(4):
            box(m, "iron", (.1, -.08, .3 + k * .028), (.28, .08, .312 + k * .028), .003, tint="silver")
        with m.at(.19, -.1, .29, tip=90):
            lathe(m, "iron", [(.1, .03), (.1, 0), (.125, .0), (.125, .03), (.1, .03)], seg=12, tint="charcoal"), lathe(m, "iron", [(0, .01), (.03, .0), (.03, .03), (0, .03)], seg=8, tint="charcoal")
        for a in (0, 90):
            with m.at(.19, -.115, .29, lean=a):
                box(m, "iron", (-.11, -.005, -.01), (.11, .005, .01), 0, tint="charcoal")
        tube(m, "rust", [(-.06, .07, .3), (.02, .13, .3), (.04, .13, .5)], .016, 6)
    wear.stain(m, "oil", x, y, .7, .6, .8, z + .003, flat=True)


def basket(m, x, y, z, turn=0.):
    """A wire basket with what came up today."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "mesh", [(.15, 0), (.2, .24)], seg=9, limit=60, tint="grey"), lathe(m, "zinc", [(.2, .235), (.212, .245), (.2, .255), (.19, .245), (.2, .235)], seg=9)
        lathe(m, "stone", [(.155, .02), (.185, .15), (.1, .2), (0, .21)], seg=9, tint="#8b8471")


def ladder(m, h, y):
    """Rungs on two ropes over her side."""
    x, z = h.rail(y)
    for v in (-.17, .17):
        tube(m, "rope", [(x - .3, y + v, z - .12), (x - .03, y + v, z + .03), (x + .05, y + v, z), (x + .05, y + v, -.55)], .012, 4)
    for k in range(4):
        rod(m, "bare", (x + .05, y - .22, .42 - k * .28), (x + .05, y + .22, .42 - k * .28), .021, 6, tint="tan")


# the lamp fisher ------------------------------------------------------------------------------------------------

def lamper(m):
    """La Cocuyo lights the shallows after dark and waits with a spear. Broad in the bow, so that a man can stand there."""
    h = hulls_more.skiff(m, 6.4, 1.85, free=.54, aft=.03, paint="#34506e", inside="#c98f8c", trims="#d0a23e", bare=(0, True), age=.85, thwarts=(.22, .5), up=.28, rake=.5, blunt=.62, fine=3.2, fine_low=3., nose=.03, mid=.5, stern=.78)
    marks.old_coat(m, h, "#7fa0a8", .38, low=.6)
    marks.eyes(m, h, 2.35, .55, .085, lid="#d0a23e")
    marks.called(m, h, "COCUYO", "ISLA ROSA", ink="#f0e7cf", font="retro", high=.13, at=.14, drop=.2)
    bow_board(m, h), lamp_arm(m, h), marks.quarters(m, h, "#d0a23e")
    for s, tip in ((-1, .5), (1, .62)):
        foot, rest = np.array((s * .5, 2.1, h.rail(2.1)[1] + .09)), fork(m, h, s, -2.3)
        marks.bamboo(m, foot, foot + (rest - foot) * (1.2 + .12 * tip), .032)               # from the boards at her bow through the fork and on astern
    z = floor_of(h)
    animals.dog(m, .02, .95, z, 200, "chin", "brown", .82)
    spear(m, h), marks.coil(m, -.25, -1.3, z, .19, 3)
    marine_more.fishbox(m, .2, -.75, z, .58, .4, .26, 82, "#d8d2bf")
    marks.pail(m, -.28, -2.55, floor_of(h, .1), "#4f86a6")
    lamps.hurricane(m, .32, -2.0, h.skin_at([.2], [2.56])[0, 0, 2] + .07, 30, lights=True)
    scull(m, h)
    marks.painter(m, h, side=-.15)


def bow_board(m, h):
    """Planks across her bow for the man with the spear."""
    z = h.rail(2.2)[1] + .03
    for k in range(5):
        y = 1.98 + k * .15
        x = h.rail(y)[0] - .01
        box(m, "bare", (-x, y, z + .02 * k), (x, y + .14, z + .028 + .02 * k), .004, tint=None if k != 2 else "#d0a23e", vary=.1)


def lamp_arm(m, h):
    """An iron arm over the stem with two pressure lamps and a hood that throws their light down; soot above them."""
    y, z = h.net[-1, -1, 1], h.net[-1, -1, 2]
    tube(m, "rust", [(0, y - .5, z - .2), (0, y - .46, z + .42), (0, y - .2, z + .6), (0, y + .3, z + .62)], .019, 7)
    rod(m, "rust", (0, y - .46, z + .2), (0, y - .02, z + .6), .011, 5)
    rod(m, "rust", (-.24, y + .24, z + .61), (.24, y + .24, z + .61), .012, 5)
    for s in (-1, 1):
        with m.at(s * .2, y + .24, z + .27):
            lathe(m, "zinc", [(0, .318), (.055, .3), (.147, .232), (.152, .238), (.06, .315), (.02, .335), (0, .335)], seg=10)
            lathe(m, "lamp", [(.0, .08), (.045, .09), (.055, .15), (.045, .22), (0, .23)], seg=8, limit=80)
            lathe(m, "brass", [(0, 0), (.065, 0), (.07, .03), (.06, .07), (.03, .09), (0, .09)], seg=8, tint="gold")
            for a in (0, 120, 240):
                rod(m, "zinc", (.062 * math.cos(math.radians(a)), .062 * math.sin(math.radians(a)), .07), (.062 * math.cos(math.radians(a)), .062 * math.sin(math.radians(a)), .29), .005, 3, end="none")


def fork(m, h, s, y):
    """A forked branch on the rail; returns where the cane lies in it."""
    x, z = h.rail(y)
    x = s * (x - .03)
    rod(m, "bare", (x, y, z - .1), (x, y, z + .27), .019, 6), rod(m, "bare", (x, y, z + .24), (x + .07, y, z + .4), .014, 5), rod(m, "bare", (x, y, z + .24), (x - .07, y, z + .4), .014, 5)
    return np.array((x, y, z + .295))


def spear(m, h):
    """Three prongs on a long pole, laid over the thwarts."""
    z = .63
    rod(m, "bare", (-.5, -2.5, z), (-.42, 1.5, z + .1), .016, 6, tint="tan")
    for k in (-1, 0, 1):
        rod(m, "zinc", (-.42 + k * .012, 1.45, z + .1), (-.416 + k * .05, 1.82, z + .108), .006, 4)


def scull(m, h):
    """One oar over the stern, as they scull here."""
    z = h.net[-1, 0, 2]
    marine_more.oar(m, (.16, -2.42, z + .75), (-.09, -4.12, z - .8), blade="#d0a23e")          # it lies in the notch of her transom


# the forgotten one ----------------------------------------------------------------------------------------------

LIST = 4.


def forgotten(m):
    """Her owner went to the city. The rain stands in her to the second frame, grass grows out of her seams, and a pelican has the stern."""
    with m.at(0, 0, -.015, lean=LIST):
        _left(m)


def _left(m):
    """All of her, before she leans over."""
    h = hulls_more.skiff(m, 6.4, 1.85, free=.54, aft=.03, paint="#9a9c90", inside="#8c8878", trims="#8f8672", bare=(3, False), age=1.25, thwarts=(.24, .73), up=.4)
    marks.old_coat(m, h, "#b9776f", .6, (.05, .6), .1)
    marks.old_coat(m, h, None, .6, (.1, .7), .5, stuff="chips", y=marks.PROUD - .0025)
    marks.quarters(m, h, "#8f8672"), rain(m, h), sprung(m, h), weeds(m, h)
    birds.pelican(m, .42, -2.94, h.net[-1, 0, 2] + .03, 200)
    for x, y, w in ((.35, -2.3, .3), (-.1, -1.75, .22), (.5, -2.75, .2)):
        marks.splat(m, x, y, h.skin_at([.24], [2.56])[0, 0, 2] + .083, w * 1.2, w * 1.3)
    marine_more.oar(m, (-.62, .3, .6), (.15, 1.75, .6), tint="#9c9484", blade="#9c9484")
    mess(m, h)
    marks.painter(m, h)


def rain(m, h):
    """Green water inside her, leaves on it."""
    z = .24
    y = np.linspace(-3.1, 2.5, 13)
    x = np.maximum(h.out(y, np.full(13, z)) - .024, .01)
    with m.at(0, 0, z, lean=-LIST):                                         # she leans, the water does not
        m.grid("gloss", np.stack([np.stack([v * x, y, 0 * y], -1) for v in (1, .5, 0, -.5, -1)], 0), tint="#3e4a35")
        for v in (-1, 1):
            wear.stain(m, "moss", v * .3, m.rnd(-1, 1), .7, 2.6, 1., .003, flat=True)
        for _ in range(14):
            a, b, t = m.rnd(-.5, .5), m.rnd(-2.2, 1.8), m.rnd(0, 6)
            m.quads("paint", [[(a + .05 * math.cos(t + k * 1.57) * (1 if k % 2 else .45), b + .05 * math.sin(t + k * 1.57) * (1 if k % 2 else .45), .006) for k in range(4)]], tint=m.pick(("#a8843c", "#7d5a33", "#8a8f4a")))


def sprung(m, h):
    """Planks that have let go at their ends."""
    for left, y, z, long in ((False, 1.1, .5, 1.5), (True, -1.6, .42, 1.1)):
        x = float(h.out(y, z))
        end = float(h.out(y + long, z + .07))
        gap = np.linspace(y - .1, y + long + .1, 7)
        with m.at(mirror=left):
            crack = np.stack([np.stack([h.out(gap, z + .07 * k + b) + .034, gap, 0 * gap + z + b + .05 * (gap - y) / long], -1) for k, b in ((0, -.05), (1, .07))])
            m.grid("dark", crack, tint="#3a342c")
            for row, way in ((crack[0], 1), (crack[1], -1)):                                     # its lips, back to her side
                m.grid("dark", np.stack([row - (.034, 0, 0), row])[::way], tint="#3a342c")
            m.quads("dark", [np.stack([crack[0, k] - (.034, 0, 0), crack[0, k], crack[1, k], crack[1, k] - (.034, 0, 0)])[::way] for k, way in ((0, 1), (-1, -1))], tint="#3a342c")
            beam(m, "bare", (x + .035, y, z), (end + .24, y + long, z - .03), .02, .15, bevel=.002, cut=.5, tint="#b3ab99")
            for t in (.03, .1):
                rod(m, "rust", (end + .22, y + long - t, z - .06 + t), (end + .29, y + long - t, z - .06 + t), .004, 4)


def weeds(m, h):
    """Grass in the seams where earth has gathered, inside along the frames and at the bow."""
    for s, t, side, high in ((.1, 2.35, 1, .3), (.35, 2.3, -1, .26), (.56, 2.3, 1, .34), (.82, 2.3, -1, .42), (.88, 2.3, 1, .36), (.85, 2.2, .2, .5)):
        x, y, z = h.skin_at([s], [t])[0, 0]
        for _ in range(7):
            a, r = m.rnd(0, 6.28), m.rnd(.05, .2)
            foot = np.array([side * (x - .07) + m.rnd(-.04, .04), y + m.rnd(-.09, .09), max(z, .23)])
            tip = foot + (r * math.cos(a), r * math.sin(a), high * m.rnd(.6, 1.1))
            mid = (foot + tip) / 2 + (0, 0, high * .18)
            w = np.array([-math.sin(a), math.cos(a), 0]) * .011
            m.both("canvas", np.array([[foot - w, foot + w], [mid - w, mid + w], [tip - w * .1, tip + w * .1]]), thick=.001, tint=m.pick(("#7d8a4a", "#5f7340", "#a39a5a")))


def mess(m, h):
    """What a pelican leaves on a transom."""
    with h.sheet(m, stern=True) as s:
        for x, w in ((.42, .16), (.3, .09), (-.2, .1)):
            marks.runs(s, x, .62, w, .44, marks.PROUD - .002)
