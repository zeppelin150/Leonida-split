"""Behind the Oldish House: the cookhouse, apart so that only it would burn, with its chimney and bread oven, a hand pump, the woodpile, the back steps,
the cabbage palm, and the hatch in the roof."""
import math

import numpy as np

from parts import birds, fences, gardens, household, masonry, planting, plants_more, porch, props, roofs, roofs_small, walls
from parts.doors import Door
from parts.fittings import loop
from parts.windows import Window
from shop.outline import oblong
from shop.solids import beam, box, floor, lathe, panel, plate, post, rod, tube

from .lm_houses3 import TRIM, ground, lettered

CX0, CX1, CFRONT, CBACK, CTOP, CRISE, CFLOOR = -2.5, 1.5, -3.95, -6.15, 2.5, 1.15, .22          # the cookhouse: its ends, front, back, walls, gable and floor
GREY, SILVER = "#f4f1ea", "#cfcbc0"


def yard(m, house):
    """Swept sand behind a picket fence, a brick path from door to door."""
    x0, x1, back, high = house
    ground(m, (-4.4, -6.45), (4.4, back + .1), .03, "sand", "#e2d8c4", cut=1.6)
    cookhouse(m)
    porch_more_stoop(m, x0 + 3.1, back, high)
    masonry.brickwalk(m, (x0 + 2.55, CFRONT + .02, x0 + 3.65, back - 1.0), .05, "running", plain=False)
    pump(m, 2.75, -3.5)
    woodpile(m, 2.9, -6.0)
    fire(m, 3.2, -4.75)
    with m.at(-3.5, -5.5, 0):          # in the corner, clear of the way from the gate to the cookhouse
        plants_more.cabbage(m, 5.3, (.2, .15), 24, 1.1, .15, 6)
    for x, y, turn, paint in ((-.9, -2.7, 40, "barred"), (2.3, -2.4, 200, "white")):
        birds.hen(m, x, y, .03, turn, "pecking" if x > 0 else "standing", paint)
    fences.gate(m, (x0 - 4.35) / 2 - .02, back + .1, .02, 180, w=.9, high=1., tint="#dfddd2", plain=True, ajar=24)
    with m.at((x0 - 4.35) / 2 - .02, back + .145, .78, turn=180):
        lettered(m, oblong(.62, .2), [("COOKHOUSE", "roman", "#26352f", 0, .035, .5, .07), ("mind the hens", "script", "#8d3a30", 0, -.05, .42, .065)], "#eceadf", thick=.016, age=.2, back=True)
    planting.thicket(m, [(x0 - .02, back + .4), (x0 - .02, 3.2), (x0 - .85, 3.0), (x0 - .95, back + .6)], "show", .85, (0,), .8, plain=True)
    masonry.edging(m, [(x0 - .1, 3.25), (x0 - .9, 3.05), (x0 - 1.0, back + .5)], "tooth")
    for pts in ([(-4.35, back + .05), (-4.35, -6.4), (CX0 - .1, -6.4)], [(CX1 + .9, -6.4), (4.35, -6.4), (4.35, back + .1)]):
        fences.pickets(m, pts, "point", 1., tint="#dfddd2", poor=.06, age=.5)
    with m.along((x0, back), (x1, back)):
        gardens.weeds(m, 7., .35, plain=True)


def porch_more_stoop(m, x, back, high):
    """Three boards and a landing at the kitchen door, and a tin bowl for the cats."""
    porch.deck(m, x - .6, back - .8, x + .6, back, high, run="x", tint="#aaa79d", age=.7)
    for dx in (-.52, .52):
        post(m, "bare", x + dx, back - .74, -.5, high - .04, .1, tint=GREY)
    porch.steps(m, 1.1, high - .03, x, back - .8, .0, 180, tint="#aaa79d", going=.24, riser=.17)
    lathe(m, "zinc", [(0, 0), (.06, 0), (.1, .05), (.092, .05), (.055, .012), (0, .012)], x + .42, back - .2, high, 10, limit=40)


# the cookhouse -----------------------------------------------------------------------------------------------------

def cookhouse(m):
    """Boards that were never painted under old shakes; a stone chimney as wide as the wall that carries it, and an oven on its back."""
    wide, deep = CX1 - CX0, CFRONT - CBACK
    look = dict(tint=GREY, stuff="bare", age=0., vary=.12)
    low = CFLOOR - .1
    front = [(1.05, 1.05, Window(.7, .8, "casement", panes=(1, 2), trim="#8fa3b3", shutters="board", shade="#58717c", case="wood", room="shade", age=.9, plain=True)),
             (2.55, CFLOOR, Door(.86, 1.9, "plank", "#58717c", trim="#8fa3b3", ajar=62, room="kitchen", age=.9))]
    for a, b, things, rise in (((CX1, CFRONT), (CX0, CFRONT), front, 0), ((CX0, CFRONT), (CX0, CBACK), [(1.1, 1.1, Window(.55, .6, trim="#8fa3b3", room="shade", age=.9, plain=True))], CRISE),
                               ((CX0, CBACK), (CX1, CBACK), [(1.4, 1.1, Window(.6, .7, trim="#8fa3b3", shutters="board", shade="#58717c", room="shade", plain=True))], 0),
                               ((CX1, CBACK), (CX1, CFRONT), (), CRISE)):
        long = math.dist(a, b)
        shape = walls.gable(long, CTOP - low, CRISE, low) if rise else walls.slab(long, CTOP - low, low)
        with m.along(a, b):
            walls.siding(m, shape, [u.hole(x, z) for x, z, u in things], rise=.17, proud=.026, **look)
            for x, z, u in things:
                with m.at(x, 0, z):
                    u.draw(m)
            for x, side in ((0, 1), (long, -1)):
                walls.corner(m, x, low, CTOP, .11, .03, SILVER, .9, side)
            masonry.rubble(m, long, .7, -.6, plain=True)
            panel(m, "bare", walls.slab(long, CTOP - low, low), [u.hole(x, z) for x, z, u in things if isinstance(u, Door)], .125, 1.2, flip=True, tint="#8d8272")
    with m.at((CX0 + CX1) / 2, (CFRONT + CBACK) / 2):
        roofs.gable(m, wide, deep, CTOP, CRISE, roofs.Style("shake", tint="#efe9df", trim=SILVER, under=SILVER, age=.8), over=.24, rake=.2)
    hearth(m)
    chimney(m)
    with m.along((CX1, CFRONT), (CX0, CFRONT)):
        roofs_small.drain(m, 0, wide, CTOP - .02, over=.26, foot=.5, tint="#8f8b80", plain=True)
        hung(m)


def hearth(m):
    """What one sees through the open door: soot-brown boards, a brick floor, and the hearth in the end wall with its crane and its pots."""
    a, b, c, d, z = CX0 + .13, CX1 - .13, CBACK + .13, CFRONT - .13, CFLOOR
    floor(m, "brickfloor", [(a, c), (b, c), (b, d + .05), (a, d + .05)], z + .004, tint="#c9b8a4")          # in under the boards, as far as the door's sill
    floor(m, "bare", [(a, c), (b, c), (b, d), (a, d)], CTOP - .02, flip=True, tint="#5d5348")
    y = (CFRONT + CBACK) / 2
    with m.along((b, d), (b, c)):
        u = d - y
        masonry.bricks(m, d - c, 1.15, z, holes=[(u - .5, z, u + .5, z + .8)], plain=True)
        m.quads("dark", [[(u - .5, -.004, z), (u + .5, -.004, z), (u + .5, -.004, z + 1.02), (u - .5, -.004, z + 1.02)]], tint="black")
    for dy, high in ((-.1, .1), (.08, .1), (0, .2)):          # a fire laid and never lit, and the pot over it
        rod(m, "bare", (b - .1, y + dy - .24, z + high - .03), (b - .13, y + dy + .24, z + high), .045, 6, tint="#8f7d66")
    rod(m, "iron", (b - .17, y, z + .5), (b - .17, y, z + 1.1), .008, 4, end="none", tint="black")
    lathe(m, "iron", [(0, .28), (.12, .3), (.16, .38), (.14, .48), (.15, .5), (0, .49)], b - .17, y, z, 11, limit=40, tint="#2a2724")
    beam(m, "bare", (b - .1, y - .9, z + 1.2), (b - .1, y + .9, z + 1.2), .2, .09, tint="#7d6c56")
    for dy, r in ((-.5, .1), (-.15, .07), (.3, .12)):
        lathe(m, "iron", [(0, 0), (r, .02), (r * 1.1, .1), (r * .9, .17), (0, .18)], b - .1, y + dy, z + 1.245, 9, limit=50, tint="#2a2724")


def hung(m):
    """Iron pans by the door, where a hand finds them in the dark."""
    for x, r, drop in ((3.25, .13, .24), (3.52, .1, .34), (3.78, .13, .2)):
        rod(m, "iron", (x, -.01, 1.95), (x, -.05, 1.95), .006, 4, tint="black")
        beam(m, "iron", (x, -.035, 1.95), (x, -.035, 1.95 - drop), .018, .008, up=(0, -1, 0), bevel=0, tint="black")
        with m.at(x, -.03, 1.95 - drop - r * .9, tip=90):
            lathe(m, "iron", [(0, 0), (r * .86, 0), (r, .045), (r * .97, .045), (r * .84, .01), (0, .01)], seg=12, limit=40, tint="#2a2724")


def chimney(m):
    """Coral rock and lime against the end of the cookhouse, drawn in by steps, black at the top, and a whitewashed oven beside its foot."""
    x, y = CX1, (CFRONT + CBACK) / 2
    for z0, z1, w, d in ((-.6, 1.75, 1.5, .72), (2.2, 4.25, .72, .56)):
        ring = [(x + d, y - w / 2), (x + d, y + w / 2), (x - .02, y + w / 2), (x - .02, y - w / 2)]
        masonry.rubble(m, ring, z1 - z0, z0, closed=True, size=(.36, .2), plain=z0 > 0)
    lo, hi = [(x + .72, y - .75), (x + .72, y + .75), (x, y + .75), (x, y - .75)], [(x + .56, y - .36), (x + .56, y + .36), (x, y + .36), (x, y - .36)]
    for j in range(4):
        a, b, c, d = lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j]
        m.quads("stone", [[(*a, 1.75), (*b, 1.75), (*c, 2.2), (*d, 2.2)]], tint="#b4aa96")
    box(m, "stone", (x - .07, y - .43, 4.2), (x + .63, y + .43, 4.34), bevel=.02, tint="#9f9584")
    box(m, "dark", (x + .1, y - .22, 4.34), (x + .46, y + .22, 4.36), bevel=0, tint="black")
    with m.at(x + .7, y, 0):
        lathe(m, "stucco", [(.62, -.6), (.62, .7), (.6, .95), (.48, 1.22), (.26, 1.4), (0, 1.46)], seg=14, limit=60, first=-90, sweep=180, tint="#d8d3c6")
    with m.at(x + .7 + .6, y, .72, turn=90):
        box(m, "brick", (-.2, -.05, -.06), (.2, .06, 0), bevel=.006)
        plate(m, "dark", [(-.15, 0), (.15, 0), (.15, .16), (.08, .25), (-.08, .25), (-.15, .16)], .1, y=-.035, back=False, tint="black")


# things in the yard --------------------------------------------------------------------------------------------------

def pump(m, x, y):
    """A cast-iron hand pump over the cistern's stone lid, and a cask cut in half under its spout."""
    box(m, "stone", (x - .55, y - .5, -.3), (x + .55, y + .5, .14), bevel=.02, hide="b", tint="#c2b9a6")
    lathe(m, "iron", [(.13, 0), (.13, .03), (.07, .06), (.065, .55), (.1, .58), (.1, .66), (.085, .7), (.085, .98), (.1, 1.0), (.04, 1.06), (0, 1.07)], x, y, .14, 12, limit=40, tint="bottle")
    tube(m, "iron", [(x, y, .96), (x - .2, y, .98), (x - .3, y, .92), (x - .32, y, .84)], .035, 8, tint="bottle")
    tube(m, "iron", [(x + .02, y, 1.2), (x + .18, y, 1.3), (x + .42, y, 1.18), (x + .62, y, .86)], .016, 6, tint="bottle")
    rod(m, "iron", (x + .1, y, 1.1), (x + .12, y, 1.28), .014, 6, tint="bottle")
    with m.at(x - .34, y, .14):
        lathe(m, "bare", [(.2, 0), (.24, .2), (.25, .32), (.23, .32), (.22, .2), (.19, .03), (0, .03)], seg=14, limit=40, upright=True, tint="#a08e74")
        lathe(m, "rust", [(.206, .05), (.236, .05), (.24, .09), (.214, .09)], seg=14, limit=40)
        lathe(m, "water", [(0, .24), (.22, .24)], seg=14)


def woodpile(m, x, y):
    """Buttonwood for the oven, stacked between two stakes."""
    spots = [(c * .13 + .065 * (r % 2), r * .112) for r in range(6) for c in range(12 - r % 2)]
    for c, r in spots:
        fat = m.rnd(.048, .064)
        rod(m, "bare", (x - .8 + c, y - m.rnd(.2, .26), .1 + r), (x - .8 + c, y + m.rnd(.2, .26), .1 + r), fat, 6, tint=m.pick(("#a8957a", "#8f7d66", "#bba98c")), vary=.1)
    for s in (-.9, .78):
        post(m, "bare", x + s, y, -.3, .95, .07, tint=GREY)


def fire(m, x, y):
    """A kettle on three sticks, for the day in October when the society shows how soap was made."""
    for a in (20, 140, 260):
        t = math.radians(a)
        rod(m, "bare", (x + .5 * math.cos(t), y + .5 * math.sin(t), .0), (x - .04 * math.cos(t), y - .04 * math.sin(t), 1.45), .024, 6, tint=GREY)
        gardens.stone(m, (x + .32 * math.cos(t + .5), y + .32 * math.sin(t + .5), .05), .12)
    rod(m, "iron", (x, y, 1.36), (x, y, .78), .006, 4, end="none", tint="black")
    lathe(m, "iron", [(0, .32), (.14, .34), (.22, .42), (.25, .54), (.22, .66), (.24, .7), (.22, .7), (.2, .66), (0, .6)], x, y, 0, 14, limit=40, tint="#2a2724")
    arc = [(x + .23 * math.cos(t), y, .68 + .13 * math.sin(t)) for t in np.linspace(0, math.pi, 7)]
    tube(m, "iron", arc, .007, 4, end="none", tint="black")
    floor(m, "dark", [(x + .34 * math.cos(t), y + .34 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], .034, tint="#4a443c")


def anchor(m, x, y, z):
    """A kedge anchor leaning on the edge of the porch by the steps, brown with two centuries of rust."""
    with m.at(x + .35, y - .05, z, turn=180, tip=-10):
        beam(m, "rust", (0, 0, .08), (0, 0, 1.3), .07, .06, bevel=.015)
        arc = [(.5 * math.sin(t), 0, .6 - .55 * math.cos(t)) for t in np.linspace(-1.15, 1.15, 11)]
        tube(m, "rust", arc, [.026, .03, .034, .038, .042, .044, .042, .038, .034, .03, .026], 7)
        for s in (-1, 1):
            with m.at(s * .44, 0, .36, lean=s * 24, turn=90):
                plate(m, "rust", [(-.1, 0), (.1, 0), (0, .2)], .025, y=-.0125)
        beam(m, "bare", (.085, 0, .5), (.085, 0, 1.28), .06, .06, tint=GREY)          # its stock, drawn out and lashed along the shank
        for z in (.66, 1.14):
            box(m, "rope", (-.04, -.042, z), (.122, .042, z + .05), bevel=.008, tint="#b8ae98")
        ring = [(0, .07 * math.cos(t), 1.38 + .07 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)]
        loop(m, "rust", ring, .011, 5)


# on the roof ---------------------------------------------------------------------------------------------------------

def hatch(m, slope):
    """A hatch off the same wreck: a teak coaming let into the slope, its lid pushed back on two brass rails, and the black of the loft where he slept."""
    with roofs.on(m, slope, .9, 1.35) as k:
        with m.at(tip=math.degrees(math.atan(k))):
            w, d, h = .92, 1.05, .2
            for a, b in (((-w / 2, 0), (w / 2, 0)), ((w / 2, 0), (w / 2, d)), ((w / 2, d), (-w / 2, d)), ((-w / 2, d), (-w / 2, 0))):
                beam(m, "varnish", (*a, h / 2 - .02), (*b, h / 2 - .02), .07, h + .04, bevel=.01, tint="#a9774a")
            box(m, "duct", (-w / 2 - .12, -.14, .004), (w / 2 + .12, d + .12, .02), bevel=.004, hide="b")
            box(m, "dark", (-w / 2, 0, .02), (w / 2, d, .05), bevel=0, hide="b", tint="black")
            with m.at(0, .42, h + .025):          # the lid, slid up the roof
                box(m, "varnish", (-w / 2 - .06, 0, 0), (w / 2 + .06, d + .06, .05), bevel=.012, tint="#b5814f")
                for x in np.linspace(-w / 2 + .12, w / 2 - .12, 4):
                    beam(m, "varnish", (x, .03, .058), (x, d + .03, .058), .05, .022, bevel=.005, tint="#8f6238")
            for s in (-1, 1):
                rod(m, "brass", (s * (w / 2 + .04), -.05, h + .012), (s * (w / 2 + .04), d + .5, h + .012), .012, 6, tint="gold")
