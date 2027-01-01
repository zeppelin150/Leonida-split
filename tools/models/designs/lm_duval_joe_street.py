"""What stands on the pavement round Soggy Joe's: the palm at the corner, lamp posts, paper boxes, two bins for bottles, a cabinet everybody has written on."""
import numpy as np

from parts import plants_more, signs_more
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import box, lathe, rod

from .lm_duval_bits import newsbox
from .lm_duval_joe import PAVE
from .lm_duval_joe_yard import wheelie
from .lm_duval_things import bicycle


def street(m):
    """Everything between the walls and the kerb."""
    with m.at(0, 0, PAVE):
        palm(m, 10.4, 4.75)
        lamp(m, 10.55, .95), lamp(m, 10.55, -9.9, 4)
        bicycle(m, 10.27, .55, 0, 90, "#c8503a", lean=10.)
        newsbox(m, -7.5, 10.35, tint="#b02f78", title="THE DRIP", free=True), newsbox(m, -8.15, 10.38, turn=-4, tint="#dedbd2", ink="navy", title="EL PELÍCANO")
        for x, tint, text, turn in ((3.55, "#e0a81e", "GLASS", 6), (2.85, "#2350a8", "MORE GLASS", -3)):
            with m.at(x, 10.15, 0, turn=turn + 180):
                wheelie(m, tint)
                writing.flat(m, "gloss", [("white", moved(lay(text, "heavy", fit=(.4, .1)), 0, .0))], 0., over=on_bin)
        cabinet(m, 10.5, -2.15)
        signs_more.sandwich(m, "chalk_happy", "chalk_specials", x=-2.9, y=9.75, turn=14)


def lamp(m, x, y, lean=-1.5):
    """The town's own lamp post: black cast iron with a foot like a vase, a bar for a ladder nobody has needed since 1931, and a lantern of four panes. 360 triangles."""
    with m.at(x, y, 0, lean=lean):
        lathe(m, "iron", [(.19, -.05), (.19, .05), (.15, .09), (.16, .16), (.11, .32), (.085, .56), (.1, .6), (.07, .67), (.052, 1.2), (.04, 2.6), (.06, 2.66), (.042, 2.73), (.05, 2.9), (.02, 2.95)], seg=10, tint="black")
        rod(m, "iron", (0, -.24, 2.56), (0, .24, 2.56), .013, 5, tint="black")
        square(m, "iron", [(.03, 2.88), (.1, 2.94), (.115, 2.98), (.1, 2.99)], "black")
        square(m, "gloss", [(.1, 2.985), (.165, 3.38)], "#f0e7cf")
        for a in (45, 135, 225, 315):
            c, s = np.cos(np.radians(a)) * 1.414, np.sin(np.radians(a)) * 1.414
            rod(m, "iron", (.102 * c, .102 * s, 2.98), (.168 * c, .168 * s, 3.38), .01, 4, end="none", tint="black")
        square(m, "iron", [(.15, 3.37), (.21, 3.365), (.215, 3.39), (.13, 3.47), (.075, 3.56), (.07, 3.6), (.085, 3.62), (.03, 3.68)], "black")
        lathe(m, "iron", [(.02, 3.66), (.035, 3.7), (.012, 3.75), (.018, 3.78), (0, 3.86)], seg=6, tint="black")
        box(m, "smooth", (-.06, -.13, 1.5), (.06, -.055, 1.78), bevel=.004, tint=m.pick(("#d9c24a", "#c9d3d0")))
    stain(m, "rustrun", x, y, .5, .5, .8, .003, flat=True)


def square(m, stuff, rows, tint):
    """A thing with four like sides, from rows of half its width and the height. 8 triangles for every step."""
    sides = []
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            corner = lambda r, t, z: (r * (c - t * s), r * (s + t * c), z)
            sides.append([corner(r0, -1, z0), corner(r0, 1, z0), corner(r1, 1, z1), corner(r1, -1, z1)])
    m.quads(stuff, sides, tint=tint)


def on_bin(q):
    """Lettering on the sloping face of a bin."""
    p = np.stack([q[:, 0], -.321 - .17 * q[:, 1], .84 + q[:, 1]], -1)
    return p, np.repeat([[0, -.986, -.168]], len(q), 0)


def palm(m, x, y):
    """A cabbage palm that leans out over the kerb, with a hole left for it in the bricks."""
    box(m, "concrete", (x - .42, y - .42, -.05), (x + .42, y + .42, .03), bevel=.01, hide="b", tint="#9d978b"), stain(m, "mud", x, y, .8, .8, .95, .032, flat=True)
    plants_more.cabbage(m, 5.7, (-.1, .6), 32, 1.25, .15, 8, x, y)


def cabinet(m, x, y, w=.42, d=.27, high=1.42):
    """The telephone company's cabinet on its slab, doors to the wall, its back to the street and to the people with spray cans."""
    with m.at(x, y, 0, turn=90):
        box(m, "concrete", (-w - .08, -d - .08, -.1), (w + .08, d + .08, .07), bevel=.012, hide="b")
        box(m, "steel", (-w, -d, .07), (w, d, high), bevel=.012, hide="b", tint="#a9ada8"), box(m, "steel", (-w - .03, -d - .03, high - .02), (w + .03, d + .03, high + .05), bevel=.015, tint="#a9ada8")
        for turn, pieces in ((0, (("tag_a", -.08, .95, .62), ("tag_c", .1, .45, .5))), (180, (("tag_d", 0, .7, .66), ("scraps", .15, 1.2, .3)))):
            with m.at(turn=turn):
                for piece, u, v, size in pieces:
                    signs_more.notice(m, piece, u, v, size, "stuck", y=-d - .003)
                band(m, "splash", -w, w, .07, .4, .8, y=-d - .001), stain(m, "rustrun", m.rnd(-.3, .3), high - .05, .2, .8, .8, -d - .002)
        with m.at(turn=180):
            box(m, "rubber", (-.006, -d - .003, .1), (.006, -d, high - .05), bevel=0, hide="f", tint="charcoal")
            rod(m, "chrome", (.05, -d - .03, .75), (.05, -d - .03, .87), .008, 5, tint="silver")
            for k in range(6):
                box(m, "steel", (-.3, -d - .008, .2 + k * .04), (-.1, -d, .215 + k * .04), bevel=0, hide="f", tint="#8f938e")


