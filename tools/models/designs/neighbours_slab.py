"""Two small things of the neighbourhood: the slab that is left when a trailer has gone, and the door of the flat in the raid."""
import numpy as np

from parts import fittings, gardens, household, props, resort, steel_more, wear
from parts.signs import lettered
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

WIDE, LONG, TOP = 2.5, 7., .12          # half the slab, and its upper face


# the slab -----------------------------------------------------------------------------------------------------

@model("cayo_ls_empty_slab_{:02d}", (1,), dirt=1.3)
def empty_slab(m, n):
    """The storm took the trailer in one piece. The bathroom floor is still there, a door mat, two steps that lead up to nothing, and on the post a number."""
    cast(m), bathroom(m), stubs(m), steps(m), post(m), left_behind(m)
    gardens.tuft(m, "weed", [(x, y, TOP - .02) for x, y in ((-.9, 3.), (.5, 2.2), (1.4, 1.6), (-1.7, -2.6), (-.4, -1.9), (1.8, -2.2), (2.1, 5.9))], .3)
    gardens.tuft(m, "grass", [(s * 2.55, y, 0) for s, y in ((1, -5.6), (1, -2.1), (1, 3.4), (-1, -1.2), (-1, 4.4), (-1, 6.1), (1, 6.3))], .38), gardens.tuft(m, "straw", [(-1.2, 7.05, 0), (.9, 7.06, 0), (-.2, -7.05, 0), (2.0, -7.04, 0)], .34)


def cast(m):
    """The slab, in four fields that have settled each at its own angle, with cracks where they broke, and a darker shape where the trailer kept the rain off."""
    for k, (x0, y0, x1, y1) in enumerate(((-WIDE, 2.6, WIDE, LONG), (-WIDE, -2.3, .4, 2.57), (.43, -2.3, WIDE, 2.57), (-WIDE, -LONG, WIDE, -2.33))):
        with m.at((x0 + x1) / 2, (y0 + y1) / 2, 0, tip=(.06, -.1, .12, -.05)[k], lean=(.1, .15, -.2, -.1)[k]):
            w, d = (x1 - x0) / 2, (y1 - y0) / 2
            box(m, "concrete", (-w, -d, -.5), (w, d, TOP + (0, .006, -.02, 0)[k]), bevel=.018, cut=.7, hide="b", tint=("#c3beb0", "#b9b4a6", "#c0bbac", "#bfbaac")[k])
    for name, x, y, w, turn in (("crack1", -.9, 4.4, 1.9, 20), ("crack1", 1.2, -4.6, 1.8, 130), ("crack2", -1.5, .4, .7, 60)):
        with m.at(x, y, TOP + .018, turn=turn, tip=-90):
            steel_more.mark(m, name, 0, 0, w, w * (1. if name == "crack1" else 2.2), tint="#4a463f")
    for line in (((-2.5, 4.9), (-1.5, 4.6), (-.9, 4.75), (-.1, 4.2), (.8, 4.3), (1.5, 3.7), (2.5, 3.6)), ((.1, 4.25), (.2, 5.3), (-.1, 6.1), (.05, 7.)), ((2.5, -4.4), (1.3, -4.1), (.6, -4.4), (-.1, -3.9), (-.3, -3.2), (-.2, -2.33))):
        crack(m, line)
    for x, y, w, d, what in ((1.3, 5.2, 1.6, 1.1, "blot"), (-.6, -5.3, 1.8, 1.3, "moss"), (1.5, -.9, .8, 1.5, "blot"), (-1.6, 5.9, 1.1, .8, "rustrun"), (-1.4, -.6, 1., .8, "moss")):
        wear.stain(m, what, x, y, w, d, .9, y=TOP + .012, flat=True)


def crack(m, line):
    """A crack wide enough to lose a coin in, in the colour of the earth under it; it wanders, and comes to nothing at its ends."""
    for _ in range(2):          # each piece breaks aside in its middle
        mids = [((a + c) / 2 + m.rnd(-.13, .13) * (d - b), (b + d) / 2 + m.rnd(-.13, .13) * (c - a)) for (a, b), (c, d) in zip(line, line[1:])]
        line = [p for pair in zip(line, mids) for p in pair] + [line[-1]]
    p = np.array(line)
    way = np.gradient(p, axis=0)
    side = np.column_stack([-way[:, 1], way[:, 0]]) / np.linalg.norm(way, axis=1)[:, None]
    wide = np.array([.002, *(m.rnd(.004, .017) for _ in line[2:]), .002])[:, None]
    m.grid("soil", [[(x, y, TOP + .014) for x, y in row] for row in (p - side * wide, p + side * wide)], tint="#5a5044")


def bathroom(m):
    """Pink and white tiles in a corner, a third of them gone, with the collar of the closet in the middle and a strip of the wall's foot."""
    size = .16
    with m.at(-2.3, -6.4, TOP + .008):
        for i in range(12):
            for j in range(13):
                if m.chance(.97 - .06 * max(i - 5, 0) - .05 * max(j - 6, 0)):
                    x, y = size * i, size * j
                    m.quads("gloss", [[(x, y, .012), (x + size - .008, y, .012), (x + size - .008, y + size - .008, .012), (x, y + size - .008, .012)]], tint=("#e6a6a0", "#ece7da")[(i + j) % 2], vary=.07)
        m.quads("cement", [[(-.05, -.05, .008), (1.75, -.05, .008), (1.6, 1.8, .008), (-.05, 2.0, .008)]], tint="#8f8a7d")
        beam(m, "bare", (-.06, -.04, .03), (-.06, 1.7, .03), .05, .05, bevel=.004, tint="#a39a88"), beam(m, "bare", (-.06, -.07, .03), (1.3, -.07, .03), .05, .05, bevel=.004, tint="#a39a88")
    resort.bathtub(m, -1.3, -4.15, TOP + .02, 14, 1.55, .74, .52, "#dba39b", tap=False), closet(m)


def closet(m, tint="#dba39b"):
    """The closet, still bolted to its collar, its tank gone and its lid up. Nobody has asked for it."""
    with m.at(-1.75, -5.9, TOP + .02, turn=8):
        lathe(m, "gloss", [(.105, 0), (.1, .1), (.13, .24), (.185, .36), (.195, .395), (.15, .395), (.11, .28), (0, .25)], 0, .06, 0, 14, tint=tint)
        box(m, "gloss", (-.1, -.2, 0), (.1, -.02, .36), bevel=.03, hide="b", tint=tint), box(m, "gloss", (-.19, -.24, .36), (.19, -.1, .4), bevel=.015, tint=tint)
        with m.at(0, -.13, .41, tip=8):
            box(m, "plastic", (-.18, -.02, 0), (.18, .005, .42), bevel=.02, tint="#e9e4d4")
        lathe(m, "dark", [(.115, .29), (0, .285)], 0, .06, 0, 12, tint="#3a4a48")


def stubs(m):
    """Pipes cut off above the floor, a bent cable, the bolts that held the chassis, and the straps the wind pulled through."""
    for x, y, r, h, tint in ((-1.1, -5.6, .05, .22, "#d9d6cc"), (-.85, -5.55, .02, .34, "#b87a4a"), (-.75, -5.5, .02, .28, "#b87a4a"), (-1.9, -3.5, .04, .16, "#d9d6cc"), (1.2, 4.9, .05, .12, "#3a3a38")):
        rod(m, "plastic" if r > .03 else "iron", (x, y, 0), (x + .01, y, TOP + h), r, 8, tint=tint)
        if r > .03:
            lathe(m, "dark", [(r * .8, TOP + h + .001), (0, TOP + h + .001)], x + .01, y, 0, 8)
    tube(m, "rubber", [(1.9, -5.9, TOP - .05), (1.9, -5.88, TOP + .3), (1.8, -5.7, TOP + .42), (1.6, -5.5, TOP + .2), (1.45, -5.45, TOP + .03), (1.1, -5.5, TOP + .02)], .014, 5, tint="black")
    fittings.bolts(m, [(s * 2.1, y, TOP + .01) for s in (-1, 1) for y in (-5.2, -2.9, 2.9, 5.4)], (0, 0, 1), .03, plain=True)
    for s, y in ((-1, -5.2), (1, 2.9), (1, 5.4)):
        strap = [(2.1, 0, .012), (1.98, .03, .05), (1.94, .05, .26), (2.02, .06, .42), (2.18, .09, .47), (2.34, .14, .38), (2.42, .2, .2), (2.5, .28, .05)]          # a band of steel, torn off and curled over
        m.both("zinc", [[(s * x, y + a - .045, TOP + z), (s * x, y + a + .045, TOP + z + .012)] for x, a, z in strap], tint="#a5a29a")


def steps(m):
    """Two cast steps with a rail on one side, and the mat where one wiped one's feet."""
    box(m, "concrete", (WIDE + .01, 0, -.3), (3.4, 1.2, .5), bevel=.018, cut=.6, hide="b", tint="#c6c1b2"), box(m, "concrete", (3.4, 0, -.3), (3.7, 1.2, .25), bevel=.018, cut=.6, hide="b", tint="#bdb8a9")
    tube(m, "steel", [(3.55, .08, .25), (3.55, .08, 1.1), (3.4, .08, 1.36), (2.62, .08, 1.42), (2.62, .08, .5)], .02, 7, tint="#e9e6dc"), tube(m, "steel", [(3.55, .08, .7), (3.4, .08, .92), (2.62, .08, .96)], .014, 6, tint="#e9e6dc")
    household.door_mat(m, 2.95, .68, .5, turn=88)
    with m.along((3.701, .2), (3.701, 1.)):
        wear.band(m, "splash", 0, .9, 0, .22, .9)


def post(m):
    """The post with the meter, whose cable ends in the air, and the number in case anybody writes."""
    x, y = -2.72, -4.6
    box(m, "dock", (x - .07, y - .07, -.4), (x + .07, y + .07, 1.72), bevel=.008, tint="#a39a88")
    with m.at(x, y - .07):
        box(m, "steel", (-.14, -.12, .98), (.14, 0, 1.44), bevel=.01, tint="#a9ada8"), meter_glass(m), tube(m, "zinc", [(0, -.06, .98), (0, -.06, .3), (.02, -.05, -.2)], .022, 6), tube(m, "rubber", [(.05, -.06, 1.44), (.06, -.07, 1.74), (.2, -.05, 1.86), (.34, .03, 1.62)], .012, 5, tint="black")
    with m.along((x, y + .5), (x, y - .5)), m.at(.5, -.072, 1.6):
        lettered(m, (("14", "slab", "#f2ecd9", 0, 0, .15, .13),), .24, .19, tint="#2f6f78", thick=.012, back=True)


def meter_glass(m):
    """The glass of the meter."""
    with m.facing((0, -.12, 1.27), (1, 0, 0), (0, 0, 1)):
        lathe(m, "glass", [(.085, 0), (.085, .05), (.06, .075), (0, .08)], seg=14, tint="#9fb0ae"), lathe(m, "steel", [(.1, 0), (.1, .016), (.086, .018)], seg=14, tint="#8d9193")


def left_behind(m):
    """What the tide brought back: a garden chair in the middle of it, a tyre, a few boards of the porch, and a sign that it is all for sale."""
    props.prop(m, "chair_plastic", 1.35, .3, TOP + .01, 130, tint="#e6e2d6", light=True), props.prop(m, "tyre", -1.6, 2.3, TOP + .012, 20, light=True)
    for k, (a, b) in enumerate((((-.9, 5.6), (1., 6.2)), ((-.6, 6.2), (1.1, 5.5)), ((-.2, 5.2), (.3, 6.6)))):
        beam(m, "bare", (*a, TOP + .03 + .024 * k), (*b, TOP + .03 + .024 * k), .13, .022, bevel=.002, tint=("#8fb3b8", None, "#8fb3b8")[k])
    with m.at(1.9, 6.75, 0, turn=6, tip=3):
        for s in (-.34, .34):
            box(m, "bare", (s - .03, -.02, -.3), (s + .03, .02, 1.15), bevel=.003, tint="#c3b190")
        with m.along((.45, .024), (-.45, .024)), m.at(.45, 0, .86):
            lettered(m, (("FOR SALE", "block", "#f2ecd9", 0, .1, .78, .2), ("OCEAN BREEZE INCLUDED", "hand", "#f2ecd9", 0, -.12, .8, .1)), .92, .54, tint="#a53a30", thick=.018, back=True)


# the door -----------------------------------------------------------------------------------------------------

LEAF, FOOT, HEAD, THICK = 1.08, .02, 2.12, .03


@model("cayo_flat_door_{:02d}", (1,), dirt=1.2)
def flat_door(m, n):
    """The door the raid comes through, hung at x = 0 and shut along +x, its outer side to +y: teal over older brown, a spy hole, three locks too many for so
    little a flat, and low down the marks of everybody who kicked before they knocked."""
    box(m, "paint", (.0, -THICK, FOOT), (LEAF, THICK, HEAD), bevel=.005, cut=1., tint="#4f7f80")
    for turn, x in ((180, LEAF), (0, 0)):
        with m.at(x, 0, 0, turn=turn), m.at(0, -THICK):
            face(m, turn == 180)


def face(m, outside):
    """One side of it, in the frame of a wall; from outside the hinges are on the right."""
    hinge = LEAF if outside else 0.
    edge = LEAF - hinge
    way = 1 if edge == 0 else -1
    mouldings(m)
    reach = sorted((edge + way * .02, edge + way * .42))          # the paint has gone where hands and boots go: round the locks, and low down
    plate = [(.02, FOOT, LEAF - .02, FOOT + .166)] * outside          # outside a plate covers the foot: nothing flakes under it
    wear.patches(m, "chips", *reach, .72, 1.58, .62 if outside else .3, y=-.001, tint="#6b4a34", cut=.14, runs_on="lrtb")
    wear.patches(m, "chips", .02, LEAF - .02, FOOT + .02, .62, .34, y=-.001, tint="#6b4a34", cut=.18, low=.8, runs_on="t", holes=plate)
    wear.band(m, "splash", 0, LEAF, FOOT, .5, .9, y=-.002)
    knob = edge + way * .1
    with m.facing((knob, 0, 1.03), (1, 0, 0), (0, 0, 1)):
        lathe(m, "brass", [(.034, 0), (.032, .008), (.013, .012), (.012, .035), (.027, .045), (.031, .06), (.024, .075), (0, .08)], seg=9, tint="gold")
    for z in (1.17, 1.3) if outside else (1.17,):
        with m.facing((knob, 0, z), (1, 0, 0), (0, 0, 1)):
            lathe(m, "brass" if z < 1.2 else "chrome", [(.03, 0), (.028, .012), (.014, .014), (0, .014)], seg=9, tint="gold" if z < 1.2 else "#8d9193"), box(m, "dark", (-.003, -.011, .0145), (.003, .011, .0155), bevel=0, hide="b")
    outer(m, edge, way) if outside else inner(m, edge, way)


def mouldings(m):
    """Two frames of thin strip: this door was once a good one."""
    for z0, z1 in ((.22, .92), (1.16, 1.98)):
        for a, b, c, d in ((.14, z0, .94, z0 + .025), (.14, z1 - .025, .94, z1), (.14, z0 + .025, .165, z1 - .025), (.915, z0 + .025, .94, z1 - .025)):
            box(m, "paint", (a, -.011, b), (c, 0, d), bevel=0, hide="f", cut=9., tint="#44706f")


def outer(m, edge, way):
    """Number, spy hole, a hasp from the time when it was padlocked, and the kicks."""
    fittings.house_number(m, LEAF / 2, 0, 1.72, "104", .13, tint="#c9a04a", kind="bare")
    with m.facing((LEAF / 2, 0, 1.52), (1, 0, 0), (0, 0, 1)):
        lathe(m, "brass", [(.014, 0), (.013, .006), (.007, .007)], seg=9, tint="gold"), lathe(m, "dark", [(.008, .0065), (0, .0065)], seg=8)
    box(m, "zinc", (edge + way * .09 - .09, -.008, 1.42), (edge + way * .09 + .09, 0, 1.47), bevel=.002, hide="f")
    for k, (x, z, w) in enumerate(((.62, .55, .3), (.45, .4, .26), (.7, .36, .24), (.52, .85, .2))):
        wear.stain(m, "blot", x, z, w, w * .75, .95, y=-.006 - .001 * k, tint="#2b2622")
    for k, (z, far) in enumerate(((.96, .2), (1.09, .27), (1.23, .16))):          # the wood has split from the lock
        m.quads("dark", [[(edge + way * a, -.0075, z + b) for a, b in ((.005, -.006), (far, .01 * (k - 1)), (far, .01 * (k - 1) + .002), (.005, .007))][::way]], tint="#2b2018")
    for x, z, turn in ((.5, .62, 12), (.66, .47, -18), (.36, .36, 30)):
        boot(m, x, z, turn)
    box(m, "zinc", (.02, -.004, FOOT + .01), (LEAF - .02, 0, FOOT + .17), bevel=.001, hide="f", tint="#8d9193")


def boot(m, x, z, turn):
    """The print of a sole: five bars, a waist, a heel."""
    rows = [(.0, .032, .05), (.062, .05, .022), (.09, .055, .022), (.118, .056, .022), (.146, .052, .022), (.174, .04, .03)]
    with m.at(x, -.012, z, lean=turn):
        m.quads("paint", [[(-w, 0, a), (w, 0, a), (w, 0, a + h), (-w, 0, a + h)] for a, w, h in rows], tint="#1f1c1a")


def inner(m, edge, way):
    """A bolt above, a chain, a plank that was screwed on after the last time, and the note they never read."""
    box(m, "canvas", (edge + way * .5 - .1, -.0125, 1.5), (edge + way * .5 + .1, -.011, 1.76), bevel=0, hide="f", tint="#e9e2c4"), box(m, "gloss", (edge + way * .5 - .1, -.0135, 1.7), (edge + way * .5 + .1, -.0127, 1.76), bevel=0, hide="f", tint="#b5342c")
    box(m, "bare", (.1, -.022, .98 - .06), (LEAF - .3, 0, .98 + .06), bevel=.003, hide="f", tint="#c3b190")
    for z in (1.6, .3):
        box(m, "steel", (edge + way * .11 - .08, -.012, z - .02), (edge + way * .11 + .08, 0, z + .02), bevel=.002, hide="f", tint="#8d9193"), rod(m, "chrome", (edge + way * .2, -.018, z), (edge + way * .01, -.018, z), .007, 6)
    tube(m, "chrome", [(edge + way * .05, -.01, 1.45), (edge + way * .1, -.014, 1.37), (edge + way * .17, -.014, 1.36), (edge + way * .24, -.01, 1.44)], .005, 4)
