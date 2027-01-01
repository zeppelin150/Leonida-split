"""What only one of the clapboard houses has: a cabin door, a bird in a cage, a school's greenhouse and the scarecrow beside it, name boards of wrecks, a chain for the rain to
run down, a tap on its pipe, what lies before the door, and a picture that children painted on a wall."""
import math

import numpy as np

from parts import cloth, gardens, signs
from parts.fittings import bend
from parts.wear import stain
from shop.outline import clip
from shop.solids import beam, box, lathe, rod, tube

from .houses_light import seal
from .houses_shell import FOOT


def _round(r, z, n=10):
    return [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, n + 1)]


def cabin_door(m, u):
    """For a flush front door's extra: what makes a ship's cabin door of it, varnished boards, a porthole in a brass rim and a brass plate where feet kick."""
    seal(m, u)
    w, face, many = u.w / 2, u.deep * .55 - .03, 7
    for k in range(many):
        x = (k + .5) * 2 * w / many - w
        beam(m, "varnish", (x, face + .006, .022), (x, face + .006, u.tall - .006), 2 * w / many - .005, .012, up=(0, -1, 0), bevel=0, cut=3, hide="b", tint="#c98a58", vary=.1)
    with m.at(0, face, 1.64, tip=90):
        lathe(m, "smooth", [(.15, .004), (0, .004)], seg=14, limit=50, tint="#1f2c33")
        lathe(m, "brass", [(.195, 0), (.195, .014), (.172, .024), (.15, .02), (.145, .004)], seg=14, limit=50, tint="gold")
        for a in np.linspace(0, 2 * math.pi, 7)[:-1]:
            lathe(m, "brass", [(.011, .012), (.009, .03), (0, .032)], .176 * math.cos(a), .176 * math.sin(a), 0, 5, limit=50, tint="gold")
    box(m, "brass", (.06 - w, face - .004, .06), (w - .06, face + .002, .27), bevel=0, hide="b", tint="gold")


def birdcage(m, x, y, z, drop=.55, r=.18, high=.34):
    """A domed cage on a chain from a porch ceiling at z, and the green bird in it: 360 triangles."""
    wire = dict(end="none", tint="white")
    with m.at(x, y, z - drop - r - high, turn=m.rnd(0, 360)):
        lathe(m, "gloss", [(0, -.01), (r + .012, -.01), (r + .016, .05), (r - .005, .05), (r - .005, .012), (0, .012)], seg=10, limit=50, tint="white")
        rod(m, "steel", (0, 0, high + r), (0, 0, high + r + drop), .006, 4, end="none", tint="silver")
        for k in range(10):
            c, s = r * math.cos(k * .628), r * math.sin(k * .628)
            tube(m, "steel", [(c, s, .04), (c, s, high), (c * .7, s * .7, high + r * .72), (0, 0, high + r)], .004, 3, **wire)
        for up in (.2, high):
            tube(m, "steel", _round(r, up), .0045, 3, **wire)
        rod(m, "bare", (-r, 0, .17), (r, 0, .17), .007, 4, end="none")
        with m.at(.02, 0, .25, tip=-14):
            lathe(m, "plastic", [(0, -.14), (.014, -.1), (.034, -.01), (.033, .035), (.027, .075), (0, .1)], seg=7, limit=80, tint="#6da544")
        lathe(m, "plastic", [(0, -.012), (.011, 0), (0, .012)], .02, .045, .315, 5, limit=80, tint="yellow")


def _sash(m, w, h, panes=2, tint="white", lean=0.):
    """An old window, thirty years out of a wall, its foot at the origin and its face to -y: 74 triangles."""
    with m.at(lean=lean):
        for a, b, wide in (((-w / 2 + .03, 0), (-w / 2 + .03, h), .06), ((w / 2 - .03, 0), (w / 2 - .03, h), .06), ((-w / 2 + .06, .035), (w / 2 - .06, .035), .07), ((-w / 2 + .06, h - .03), (w / 2 - .06, h - .03), .06)):
            beam(m, "gloss", (a[0], 0, a[1]), (b[0], 0, b[1]), wide, .035, up=(0, 1, 0), bevel=0, hide="", tint=tint, vary=.08)
        for k in range(1, panes):
            beam(m, "gloss", (-w / 2 + .06, -.002, h * k / panes), (w / 2 - .06, -.002, h * k / panes), .026, .024, up=(0, 1, 0), bevel=0, end="none", tint=tint)
        m.quads("glass", [[(-w / 2 + .05, .004, .05), (w / 2 - .05, .004, .05), (w / 2 - .05, .004, h - .05), (-w / 2 + .05, .004, h - .05)]], tint=(.6, .72, .66), fade=.34)


def greenhouse(m, x, w=1.5, deep=.78, high=1.5, back=1.98):
    """A lean-to of old windows against a wall, in the wall's own frame, its middle at x: seedlings in tins on a plank. No two windows are quite the same white."""
    paints, sill = ("#ece6d6", "#b9cdbf", "#e3dcc8", "#d9b9a4"), .34
    with m.at(x):
        for a, b in (((-w / 2, -deep), (w / 2, -deep)), ((w / 2, -deep), (w / 2, 0)), ((-w / 2, 0), (-w / 2, -deep))):
            for row in range(2):
                beam(m, "bare", (*a, -.1 + .22 * row + .11), (*b, -.1 + .22 * row + .11), .028, .215, bevel=0, cut=2, vary=.14)
        tall, open_ = high - sill, math.radians(17)
        for k in range(3):                                                     # the front, one of them propped open on a stick
            far, down = (tall * math.sin(open_), tall * math.cos(open_)) if k == 1 else (0, tall)
            with m.at(-w / 2 + w * (k + .5) / 3, -deep - far, high - down, tip=-17 * (k == 1)):
                _sash(m, w / 3 - .012, tall, 3, paints[k])
        rod(m, "bare", (.1, -deep + .01, sill + .02), (.1, -deep - .31, sill + .1), .01, 4)
        for s, paint in ((-1, paints[3]), (1, paints[1])):
            with m.at(s * w / 2, -deep / 2, sill, turn=90 * s):
                _sash(m, deep - .04, high - sill, 3, paint)
            gable = [(s * (w / 2 - .016), y, z) for y, z in ((-deep, high), (0, high), (0, back - .01))]
            m.put("paint", gable, [(0, 1, 2)[::s]], tint=paint), m.put("paint", np.subtract(gable, (s * .02, 0, 0)), [(0, 1, 2)[::-s]], tint=paint)
            beam(m, "paint", (s * (w / 2 - .026), -deep, high), (s * (w / 2 - .026), 0, back - .01), .028, .016, up=(0, 0, 1), bevel=0, end="none", tint=paint)
        slant = math.degrees(math.atan2(back - high, deep))
        for k in range(3):
            with m.at(-w / 2 + w * (k + .5) / 3, -deep - .07, high - .01, tip=slant - 90):
                _sash(m, w / 3 - .008, math.hypot(back - high, deep) + .08, 2, paints[(k + 1) % 3])
        beam(m, "dock", (-w / 2 + .05, -.36, .62), (w / 2 - .05, -.36, .62), .4, .03, up=(0, 0, 1), bevel=0)
        for k, what in enumerate(("geranium", "arrow", "weed", "arrow")):
            at = -w / 2 + .24 + .34 * k
            lathe(m, "tin", [(.07, .64), (.075, .78), (0, .76)], at, -.36, 0, 8, limit=50, tint=("red", "silver", "yellow", "silver")[k])
            gardens.tuft(m, what, [(at, -.36, .76)], .3, 3, .4)


def scarecrow(m, x, y, turn=0.):
    """It wears a school shirt and somebody's hat, and it frightens nobody: 420 triangles."""
    with m.at(x, y, 0, turn=turn, lean=2.5):
        beam(m, "dock", (0, .03, -.3), (0, .03, 1.62), .05, .05, up=(0, 1, 0), bevel=0), rod(m, "bare", (-.56, 0, 1.33), (.56, .02, 1.36), .016, 5)
        for s in (-1, 1):
            gardens.tuft(m, "straw", [(s * .5, 0, 1.25)], .2, 3, .5)
        cloth.washing(m, (-.46, -.005, 1.34), (.46, -.005, 1.34), 0., (("shirt", "plain", "white"),), 1., order=True)
        lathe(m, "canvas", [(0, 1.4), (.05, 1.42), (.105, 1.52), (.11, 1.6), (.07, 1.69), (0, 1.71)], 0, 0, 0, 9, limit=80, tint="#d9c39a")
        lathe(m, "wicker", [(.27, 1.63), (.125, 1.655), (.11, 1.76), (0, 1.78)], .01, .01, 0, 11, limit=60, tint="sand"), lathe(m, "wicker", [(.12, 1.65), (.27, 1.63)], .01, .01, 0, 11, limit=60, tint="tan")
        for s in (-1, 1):
            box(m, "plastic", (s * .045 - .012, -.113, 1.575), (s * .045 + .012, -.095, 1.6), bevel=0, tint="black")
        beam(m, "plastic", (-.045, -.104, 1.5), (.045, -.104, 1.505), .006, .012, bevel=0, tint="oxblood")


def name_boards(m, spots, w=1.18, high=.24):
    """The name boards of ships that did not see the reef, dark with gold letters, in a wall's own frame: (name, x, z). A pilot is given them, or takes them."""
    for name, x, z in spots:
        signs.planks(m, (name,), w, high, x, z, ("#2b3a44",), ("slab",), ("#d2a94c",), age=.35)


def rain_chain(m, x, y, top, low=.34):
    """Copper cups on a chain, down which a roof's rain runs into a stone bowl: 330 triangles."""
    count = round((top - low) / .24)
    rod(m, "rust", (x, y, low), (x, y, top), .005, 4, end="none")
    for k in range(count):
        lathe(m, "brass", [(.012, -.05), (.048, .04), (.043, .04), (.012, -.03)], x, y, top - .1 - (top - low - .1) * k / count, 7, limit=60, tint="#a5633f")
    lathe(m, "concrete", [(.2, 0), (.27, .1), (.3, .26), (.25, .26), (.2, .2), (0, .2)], x, y, 0, 12, limit=40, tint="chalk")
    lathe(m, "glass", [(.245, .235), (0, .236)], x, y, 0, 12, tint=(.2, .3, .32), fade=.8)


def tap(m, x, z, y=-.05, side=.34):
    """A brass tap on its pipe, which comes up out of the ground side metres to the left of it, in the wall's own frame."""
    tube(m, "steel", bend([(x - side, y, -.3), (x - side, y, z - .03), (x, y, z - .03)], .05), .013, 6, tint="silver")
    for up in (.3 * z, .8 * z):
        beam(m, "steel", (x - side - .035, y / 2, up), (x - side + .035, y / 2, up), .07, .02, up=(0, 0, 1), bevel=0, tint="silver")
    tube(m, "brass", [(x, y, z - .03), (x, y - .09, z - .03), (x, y - .12, z - .09)], .013, 6, tint="gold"), rod(m, "brass", (x, y - .05, z - .02), (x, y - .05, z + .03), .008, 5, tint="gold")
    beam(m, "brass", (x - .04, y - .05, z + .035), (x + .04, y - .05, z + .035), .014, .01, bevel=0, tint="gold")


def rug(m, x, y, z, tints, w=.94, d=.58, stuff="canvas"):
    """An oval rug on a floor at z, plaited from rags or from rope, one colour inside the next: 36 triangles each, and 36 for its edge."""
    a = np.linspace(0, 2 * math.pi, 19)
    steps = np.linspace(0, 1, len(tints) + 1)
    with m.at(x, y, z, turn=m.rnd(-6, 6)):
        for k, tint in enumerate(tints):
            rows = [(-.03, .001)] * (k == 0) + [(steps[k], .015), (steps[k + 1], .017)]
            net = [[((1 - .64 * s) * w / 2 * math.cos(t), (1 - s) * d / 2 * math.sin(t), up) for t in a] for s, up in rows]
            m.grid(stuff, net, uv=[[(t * .36, s * d / 2) for t in a] for s, _ in rows], tint=tint)


def welcome(m, word, x, y, z, w=.84, d=.5, tint="#c2a673"):
    """A mat with a word on it, to be read by whoever comes up the steps: 45 triangles a letter."""
    with m.at(x, y, z, turn=180 + m.rnd(-4, 4)), m.at(tip=-90):
        signs.lettered(m, ((word, "hand", "#33291f", 0, 0, w - .18, d - .22),), w, d, tint=tint, thick=.014, stuff="canvas")


# a picture on a wall -------------------------------------------------------------------------------------------

def mural(m, x, z, rise=.14, size=1.44):
    """What children painted on the wall when they were given the ends of the tins: a sun, a boat on the sea, and themselves. In the wall's own frame, its
    middle at x and its foot at z. The paint follows every board, and the rain has been at it."""
    layer = iter(range(99))

    def paint(points, tint):
        """One shape in one go of the brush: its outline wanders, and it is laid on the boards one by one, each coat over the one before."""
        q, out = np.asarray(points, float) * size + (x, z), .0007 * (1 + next(layer) % 7)
        ring = np.concatenate([a + (b - a) * np.linspace(0, 1, 3)[:2, None] for a, b in zip(q, np.roll(q, -1, 0))])
        ring = ring + m.dice.normal(0, .011, ring.shape)
        for k in range(int((ring[:, 1].min() - FOOT) // rise), int((ring[:, 1].max() - FOOT) // rise) + 1):
            low = FOOT + k * rise
            part = clip(ring, np.array([(-99, low + .003), (99, low + .003), (99, low + rise), (-99, low + rise)]))
            if len(part) > 2:
                mid = part.mean(0)
                fan = [(u, -.0225 - out + .016 * (v - low) / rise, v) for u, v in (mid, *part)]
                m.put("paint", fan, [(0, j + 1, (j + 1) % len(part) + 1) for j in range(len(part))], uv=[(u, v) for u, _, v in fan], tint=tint, vary=.05)

    _sea_and_boat(paint), _sun(paint)
    for k, (tint, skin, tall) in enumerate((("#c95f7e", "#8a5a3c", 1.), ("#7aa04e", "#6f4630", .84), ("#d9a441", "#a8744e", .92))):
        _child(paint, .36 + .3 * k, tall, tint, skin)
    for _ in range(5):
        stain(m, "drip", x + m.rnd(-1., 1.) * size, z + m.rnd(.3, 1.3) * size, .16, m.rnd(.3, .6), .5, -.0285)


def _ring(cx, cz, r, n=9):
    return [(cx + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]


def _sea_and_boat(paint):
    """Three waves, and a boat with two sails that is rather larger than the sea."""
    for a, tint in ((-1., "#4a86aa"), (-.58, "#6ba7bd"), (-.16, "#4a86aa")):                    # a wave and its two crests: paint takes no outline with a dent in it
        paint([(a, .02), (a + .5, .0), (a + .46, .14), (a + .04, .14)], tint), paint([(a + .03, .1), (a + .22, .1), (a + .05, .2)], tint)
        paint([(a + .16, .1), (a + .47, .1), (a + .31, .215)], tint)
    paint([(-.6, .24), (.0, .23), (.14, .42), (-.74, .44)], "#b9503e"), paint([(-.34, .47), (.08, .52), (-.31, 1.06)], "#efe7d2"), paint([(-.4, .47), (-.38, 1.), (-.72, .5)], "#e6d9ba")


def _sun(paint):
    """In the corner, where a sun belongs, with a beam for every child in the class."""
    paint(_ring(.62, 1.14, .15), "#e9b740")
    for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
        c, s = math.cos(a), math.sin(a)
        paint([(.62 + c * .2 - s * .025, 1.14 + s * .2 + c * .025), (.62 + c * .2 + s * .025, 1.14 + s * .2 - c * .025), (.62 + c * .31 + s * .01, 1.14 + s * .31)], "#e9b740")


def _child(paint, x, tall, tint, skin):
    """Head, frock or shirt, two arms and two legs, as far as the brush allowed."""
    for s in (-1, 1):
        paint([(x + s * .05 - .018, 0), (x + s * .05 + .018, 0), (x + s * .04 + .018, .2 * tall), (x + s * .04 - .018, .2 * tall)], skin)
        paint([(x + s * .05, .36 * tall), (x + s * .15, .3 * tall), (x + s * .16, .34 * tall), (x + s * .05, .41 * tall)][::s], skin)
    paint([(x - .1, .17 * tall), (x + .1, .17 * tall), (x + .05, .43 * tall), (x - .05, .43 * tall)], tint), paint(_ring(x, .51 * tall, .075, 7), skin)
