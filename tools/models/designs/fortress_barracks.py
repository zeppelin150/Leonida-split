"""The two barracks inside the wall. They were poured from one drawing and lived in by two kinds of men.

North has a sergeant: his paint is straight, his beds are square, his roof is under a net. South had a sergeant. Its porch stands on oil drums because the concrete
ran out, half of it is painted in what was left over from the boss's pool house, and its water tank is a beer can.

One room in front (y -.8 to 2.15) is open to walk into through two doors; a third opening is a long slit to shoot out of. Behind it lie the store and the
washroom, which stay shut. Walls are drawn from outside, x from left to right, so the left door is at 1.5 and the window at 6.6."""
import numpy as np

from parts import fittings, lamps, steel, steel_more, walls, windows
from parts.wear import band, patches, stain
from parts.windows import Window
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from . import fortress_rooms as rooms
from . import fortress_walls as w
from . import fortress_yard as yard

HALF, FRONT, INSIDE, PART, BACK = 7.5, 2.4, 2.15, -.8, -4.2          # half the length; the front wall's two faces; the wall between room and store; the back wall
FLOOR, CEIL, ROOF, EDGE = .1, 3.2, 3.45, 4.2
DOORS = ((1.5, FLOOR, 2.6, 2.3), (12.7, FLOOR, 13.8, 2.3))
SLIT = (6.6, 1.1, 9.3, 2.2)
POSTS = [-7.3 + 3.65 * k for k in range(5)]
LOOK = {
    1: dict(low="#63705a", high="#cdc4a6", split=1.15, skin="concrete", steel="#4f5b4c", inner=("#8a967f", "#dcd6c2"), age=.3, number="N", name="NORTE"),
    2: dict(low="#659a94", high="#cfa392", split=1.72, skin="block", steel="#a9683f", inner=("#c9b27a", "#d8cdb0"), age=.75, number="S", name="SUR"),
}


def barracks(m, n):
    look = LOOK[n]
    m.under = "spallraw"
    shell(m, look)
    inside_out(m, look)
    slab(m, n)
    for k, x in enumerate(POSTS):
        (square_post if n == 1 else drum_post)(m, x, k)
    doors(m, n, look)
    back(m, n, look)
    (rooms.north if n == 1 else rooms.south)(m)
    (yard.north if n == 1 else yard.south)(m)


# walls --------------------------------------------------------------------------------------------------------

def between(holes, z0, z1):
    """The parts of the openings that lie between two heights."""
    return [(p, max(q, z0), r, min(s, z1)) for p, q, r, s in holes if q < z1 and s > z0]


def outer(m, a, b, look, holes=()):
    """One wall from outside in two paints, the lower one darker, over a foot of old coral stone."""
    long = float(np.hypot(*np.subtract(b, a)))
    with m.along(a, b):
        for z0, z1, tint in ((.34, look["split"], look["low"]), (look["split"], CEIL, look["high"])):
            panel(m, look["skin"], [(0, z0), (long, z0), (long, z1), (0, z1)], between(holes, z0, z1), 0, .7, tint=tint)
        w.coral(m, [(0, .02), (long, .02)], .52, -.18, [(p - .02, q - .5, r + .02, .6) for p, q, r, s in holes if q < .3], plain=long > 14 and not holes)
        box(m, "form", (0, -.04, .3), (long, .1, .36), .01, hide="f", tint=w.CAST) if not holes else ledge(m, long, holes)
        if len(holes) == 3:
            walls.reveals(m, holes, FRONT - INSIDE, "concrete", look["high"])
        weathered(m, look, long, holes)


def ledge(m, long, holes):
    """The course on top of the coral foot, which stops at the doors."""
    stops = [0.] + [v for p, q, r, s in sorted(holes) if q < .3 for v in (p, r)] + [long]
    for a, b in zip(stops[::2], stops[1::2]):
        box(m, "form", (a, -.04, .3), (b, .1, .36), .01, hide="f", tint=w.CAST)


def weathered(m, look, long, holes):
    """Paint off in patches where it was laid on damp, streaks from the slab, splash from the ground."""
    age = look["age"]
    w.raw(m, .1, long - .1, .4, CEIL - .1, -.003, .25 + .35 * age, holes)
    patches(m, "wallpaint", .1, long - .1, .4, look["split"], .2 + age * .5, tint=look["high"], holes=holes, big=.8, low=.4) if age > .5 else None
    band(m, "streaks", .02, long - .02, CEIL, 1.3, .35 + .4 * age, 0, holes), band(m, "splash", .02, long - .02, .36, .6, .5 + .3 * age, 0, holes)


def shell(m, look):
    """The four outer walls, the front one with its doors and its slit, and what is under them."""
    outer(m, (HALF, FRONT), (-HALF, FRONT), look, (*DOORS, SLIT))
    outer(m, (-HALF, FRONT), (-HALF, BACK), look), outer(m, (HALF, BACK), (HALF, FRONT), look)
    outer(m, (-HALF, BACK), (HALF, BACK), look, [(HALF + x - .5, 1.3, HALF + x + .5, 2.1) for x in (-5.6, -2.8, 0, 2.8, 5.6)])
    footing(m), porch_floor(m)


def footing(m):
    """What goes down into the ground under the four walls."""
    for a, b in (((HALF, FRONT), (-HALF, FRONT)), ((-HALF, FRONT), (-HALF, BACK)), ((-HALF, BACK), (HALF, BACK)), ((HALF, BACK), (HALF, FRONT))):
        with m.along(a, b):
            panel(m, "cement", [(0, -1.), (abs(a[0] - b[0]) + abs(a[1] - b[1]), -1.), (abs(a[0] - b[0]) + abs(a[1] - b[1]), -.1), (0, -.1)], (), .03, 2., tint="#b9b2a4")


def porch_floor(m):
    """One floor for room and porch, cast in three pieces, its edge a step above the yard."""
    with m.along((HALF, EDGE), (-HALF, EDGE)):
        box(m, "cement", (0, 0, -1.), (15., .3, FLOOR), .015, hide="fb", cut=.8, tint="#c9c2b4"), band(m, "splash", .05, 14.95, -.3, .4, .6)
    for s in (-1, 1):
        with m.along(*(((-HALF, EDGE - .3), (-HALF, FRONT)) if s < 0 else ((HALF, FRONT), (HALF, EDGE - .3)))):
            box(m, "cement", (0, 0, -1.), (EDGE - FRONT - .3, .3, FLOOR), .015, hide="fblr", tint="#c9c2b4")
    for x in (HALF, 2.5, -2.5):
        floor(m, "cement", [(x - 5., PART), (x, PART), (x, EDGE - .012), (x - 5., EDGE - .012)], FLOOR - .002, cut=.9, tint=m.pick(("#d6cfc1", "#ddd6c8", "#cdc6b8")))
    for x0, _, x1, _ in DOORS:
        stain(m, "mud", HALF - (x0 + x1) / 2, 2.6, 1.3, 1.9, .6, FLOOR, flat=True)


def inside_out(m, look):
    """The room from within: two paints again, a ceiling with the marks of the boards it was poured on."""
    low, high = look["inner"]
    sides = (((-HALF, INSIDE), (HALF, INSIDE), [(HALF * 2 - c, b, HALF * 2 - a, d) for a, b, c, d in (*DOORS, SLIT)]), ((-HALF + .25, PART), (-HALF + .25, INSIDE), ()),
             ((HALF, PART), (-HALF, PART), ()), ((HALF - .25, INSIDE), (HALF - .25, PART), ()))
    for a, b, holes in sides:
        long = float(np.hypot(*np.subtract(b, a)))
        with m.along(a, b):
            for z0, z1, tint in ((FLOOR, 1.2, low), (1.2, CEIL, high)):
                panel(m, "smooth", [(0, z0), (long, z0), (long, z1), (0, z1)], between(holes, z0, z1), 0, .8, tint=tint)
            band(m, "splash", .02, long - .02, FLOOR, .5, .5, 0, holes), band(m, "streaks", .02, long - .02, CEIL, .9, .3, 0, holes)
    for x in (-4.2, 1.6):
        lamps.tube_light(m, x, .9, CEIL, 1.25, plain=True)
    fittings.conduit(m, [(-4.2, .9, CEIL - .01), (1.6, .9, CEIL - .01)], .012, straps=2)


def slab(m, n):
    """The roof: one slab cast over everything, its edge chipped, a skin of tar with patches, and a beam from every post to the wall."""
    x, y0 = HALF + .3, BACK - .3
    box(m, "form", (-x, y0, CEIL), (x, EDGE, ROOF), .015, hide="t", cut=.8, tint=w.CAST)
    floor(m, "felt", [(-x + .01, y0 + .01), (x - .01, y0 + .01), (x - .01, EDGE - .01), (-x + .01, EDGE - .01)], ROOF, cut=1.2, tint=("#b9b4a6", "#c9beac")[n - 1])
    for a, b, tint in (((-x, y0), (x, y0), 1), ((x, y0), (x, EDGE), 1), ((x, EDGE), (-x, EDGE), 1), ((-x, EDGE), (-x, y0), 1)):
        beam(m, "form", (*(np.array(a) * .992), ROOF + .03), (*(np.array(b) * .992), ROOF + .03), .12, .07, None, .012, tint="#cfc8b8")
        with m.along(a, b):
            long = float(np.hypot(*np.subtract(b, a)))
            band(m, "streaks", .02, long - .02, ROOF, .24, .8), patches(m, "spallraw", .05, long - .05, CEIL + .01, ROOF - .01, .35)
    for q in POSTS:
        box(m, "form", (q - .13, FRONT + .002, CEIL - .22), (q + .13, EDGE - .05, CEIL + .01), .01, hide="kt", tint="#d2cbbc") if abs(q) < 7.2 else box(m, "form", (q - .1, FRONT + .002, CEIL - .22), (q + .1, EDGE - .05, CEIL + .01), .01, hide="kt", tint="#d2cbbc")
    for k in range(5):
        a, b = m.rnd(-6.5, 6.5), m.rnd(-3.6, 3.2)
        mended(m, a, b, m.rnd(.6, 1.5), m.rnd(.5, 1.), .002 * k)


def mended(m, x, y, wide, deep, lift):
    """A patch on the roof: a piece of felt, newer than the rest, in the tar that squeezed out from under it."""
    with m.at(x, y, ROOF + lift, turn=m.rnd(-12, 12)):
        rim = [(wide * a + m.rnd(-.05, .05), deep * b + m.rnd(-.05, .05)) for a, b in ((-.56, -.58), (0, -.6), (.56, -.56), (.58, 0), (.55, .58), (0, .6), (-.56, .57), (-.58, 0))]
        floor(m, "tar", rim, .003, tint="#c9c5bd"), box(m, "felt", (-wide / 2, -deep / 2, -.01), (wide / 2, deep / 2, .008), .002, hide="b", tint=m.pick(("#8f8d86", "#a8a294", "#d3cdbf")))
        stain(m, "mud", 0, 0, wide * 1.1, deep * 1.2, .5, .012, flat=True)


def square_post(m, x, k):
    """North's posts: cast square, whitewashed to the height of a knee, numbered."""
    y = EDGE - .18
    box(m, "concrete", (x - .14, y - .14, FLOOR), (x + .14, y + .14, CEIL - .2), .02, hide="b", cut=.7, tint="#cdc4a6"), box(m, "concrete", (x - .146, y - .146, FLOOR), (x + .146, y + .146, .62), .02, hide="b", tint="#e6e1d3")
    box(m, "concrete", (x - .145, y - .145, .62), (x + .145, y + .145, .7), .01, hide="tb", tint="#4f5b4c")
    with m.along((x + .14, y + .14), (x - .14, y + .14)):
        w.stencil(m, str(5 - k), .14, 1.55, (.2, .22), w.BLACK, fade=.9), band(m, "splash", .01, .27, FLOOR, .5, .6, -.006), w.raw(m, .02, .26, .8, 2.9, 0, .35)


def drum_post(m, x, k):
    """South's posts: oil drums one on another, filled with what concrete there was, each from another ship."""
    paints = (("#74483f", "#56676c", "#8c7b56"), ("#4f5f53", "#a09a89", "#74483f"), ("#56676c", "#8c7b56", "#474a48"), ("#7d6a48", "#6d4a42", "#4f5f6a"), ("#9a9484", "#4f5f53", "#7a5638"))[k]
    y, r = EDGE - .3, .285
    for j, tint in enumerate(paints):
        z, h = FLOOR + .9 * j, .9 if j < 2 else .75
        with m.at(x + m.rnd(-.012, .012), y + m.rnd(-.012, .012), z, turn=m.rnd(0, 360)):
            lathe(m, "steel", [(.06, .0), (r - .012, 0), (r, .012), (r, .03), (r - .012, .045), (r - .01, h * .33), (r + .006, h * .345), (r + .006, h * .36), (r - .01, h * .375), (r - .01, h * .64), (r + .006, h * .655), (r + .006, h * .67),
                               (r - .01, h * .685), (r - .012, h - .045), (r, h - .03), (r, h - .006), (r - .1, h)], seg=18, limit=35, tint=tint, vary=.04)
            yard.rust_round(m, r + .002, h, 1.), yard.grime_round(m, r + .004, h)
    box(m, "cement", (x - .26, y - .26, FLOOR + 2.53), (x + .26, y + .26, CEIL - .1), .02, tint="#bdb6a8")


# openings -----------------------------------------------------------------------------------------------------

def leaf(m, wide, high, tint, text=None, ink=w.CREAM):
    """A steel door flat against a wall, its hinges at x = 0: a frame of angle, a plate, a slide to look through, two bolts."""
    box(m, "steel", (0, -.07, 0), (wide, -.02, high), .005, tint=tint)
    for a, b in (((.04, .05), (wide - .04, .05)), ((.04, high - .05), (wide - .04, high - .05)), ((.05, .05), (.05, high - .05)), ((wide - .05, .05), (wide - .05, high - .05)), ((.05, high * .5), (wide - .05, high * .5))):
        beam(m, "steel", (a[0], -.078, a[1]), (b[0], -.078, b[1]), .07, .018, (0, -1, 0), .003, tint=tint, vary=.06)
    box(m, "iron", (wide / 2 - .15, -.09, high - .52), (wide / 2 + .15, -.066, high - .4), .003, tint="#3b3d3c"), box(m, "steel", (wide / 2 - .15, -.1, high - .5), (wide / 2, -.089, high - .42), .002, tint="#77786f")
    for z in (.5, 1.5):
        rod(m, "iron", (wide - .28, -.1, z), (wide + .03, -.1, z), .014, 7, tint="#77786f"), box(m, "iron", (wide - .24, -.112, z - .03), (wide - .12, -.07, z + .03), .003, tint="#4c463f")
        rod(m, "iron", (0, -.03, z - .09), (0, -.03, z + .09), .02, 8, tint="#4c463f")
    w.rusty(m, .09, wide - .09, .1, high * .48, .5, -.07), w.rusty(m, .09, wide - .09, high * .53, high - .09, .25, -.07), band(m, "splash", .01, wide - .01, 0, .5, .6, -.0705)
    if text:
        w.stencil(m, text, wide / 2, high * .68, (wide * .6, .2), ink, -.071, fade=.9)


def doors(m, n, look):
    """Both doors stand open, folded back flat on the wall, and a plate to drop over the slit."""
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        for k, (x0, z0, x1, z1) in enumerate(DOORS):
            for a, b in (((x0, z0), (x0, z1)), ((x1, z0), (x1, z1)), ((x0, z1), (x1, z1))):
                steel.bar(m, (a[0], -.01, a[1]), (b[0], -.01, b[1]), "flat", .09, .05, up=(1, 0, 0) if a[0] == b[0] else None, tint=look["steel"])
            box(m, "steel", (x0, -.06, FLOOR - .01), (x1, .24, FLOOR + .008), .003, hide="b", tint="#77786f")
            with m.at(x0 - .03, 0, z0 + .02, mirror=True) if k == 0 else m.at(x1 + .03, 0, z0 + .02):
                leaf(m, 1.06, 2.16, look["steel"])
        if n == 2:
            w.stencil(m, "TOCA|O NO", 14.4, 1.55, (.62, .4), w.CREAM, -.08, font="marker", fade=.96), w.stencil(m, "CERRADO|POR FIESTA", .94, 1.5, (.7, .32), w.CREAM, -.08, font="marker", fade=.96)
        else:
            w.stencil(m, "1", 14.37, 1.55, (.5, .34), w.CREAM, -.08, fade=.95), w.stencil(m, "2", .94, 1.55, (.5, .34), w.CREAM, -.08, fade=.95)
        (flap if n == 1 else slide)(m, look)


def flap(m, look):
    """North's slit: a heavy flap hung from the top and held out by two stays, with a second slit in it for when it is down."""
    x0, z0, x1, z1 = SLIT
    with m.at(0, -.02, z1 + .06, tip=-76):
        holes = [(x0 + .5, -.66, x0 + 1.15, -.54), (x1 - 1.15, -.66, x1 - .5, -.54)]
        for y, flip in ((-.02, False), (.0, True)):
            panel(m, "steel", [(x0 - .08, -1.12), (x1 + .08, -1.12), (x1 + .08, 0), (x0 - .08, 0)], holes, y, .6, flip, tint=look["steel"])
        for a, b in (((x0 - .08, -1.12), (x1 + .08, -1.12)), ((x0 - .08, 0), (x1 + .08, 0)), ((x0 - .08, -1.12), (x0 - .08, 0)), ((x1 + .08, -1.12), (x1 + .08, 0)), ((7.95, -1.12), (7.95, 0))):
            beam(m, "steel", (a[0], -.01, a[1]), (b[0], -.01, b[1]), .05, .045, (0, -1, 0), .004, tint=look["steel"])
        for p, q, r, s in holes:
            m.quads("steel", [[(p, -.02, q), (p, 0, q), (p, 0, s), (p, -.02, s)], [(r, 0, q), (r, -.02, q), (r, -.02, s), (r, 0, s)]], tint="#77786f")
            for z in (q, s):
                beam(m, "steel", (p - .03, -.01, z), (r + .03, -.01, z), .03, .035, (0, -1, 0), 0, tint="#77786f")
        w.rusty(m, x0, x1, -1.1, -.03, .3, -.02, holes)
    for x in (x0 + .05, x1 - .05):
        rod(m, "iron", (x, -.02, z1 - .55), (x, -1.0, 2.0), .012, 7, tint="#77786f")


def slide(m, look):
    """South's slit: a plate on a rail that somebody kicked once too often, with a question on it."""
    x0, z0, x1, z1 = SLIT
    steel.bar(m, (x0 - .2, -.05, z1 + .12), (x1 + 2.7, -.05, z1 + .12), "u", .08, .05, .007, tint="#4c463f")
    with m.at(x1 + .08, -.05, z0 - .05, lean=1.6):
        box(m, "steel", (0, -.03, 0), (2.45, -.012, 1.18), .004, cut=.6, tint=look["steel"])
        for x in (.3, 2.15):
            box(m, "iron", (x - .04, -.04, 1.1), (x + .04, -.01, 1.32), .003, tint="#4c463f"), rod(m, "iron", (x, -.05, 1.25), (x, .0, 1.25), .05, 10, tint="#4c463f")
        w.rusty(m, .03, 2.42, .03, 1.1, .45, -.03), w.stencil(m, "QUIEN APAGO|EL VENTILADOR?", 1.22, .62, (2., .52), w.CREAM, -.031, font="marker", fade=.98), band(m, "streaks", .02, 2.43, 1.16, .7, .6, -.0305)


def back(m, n, look):
    """Five windows high up behind shutters, the back door that is never used, pipes, a cooler, the fuse box."""
    shut = dict(style="slider", case="none", wide=.05, room="dark", deep=.12, plain=True)
    with m.along((-HALF, BACK), (HALF, BACK)):
        for k, x in enumerate((-5.6, -2.8, 0, 2.8, 5.6)):
            with m.at(HALF + x, 0, 1.3):
                Window(1., .8, extra=windows.bars("#4f5b4c" if n == 1 else "#6a4a36") if (k + n) % 3 else windows.cooler, **shut).draw(m)
            box(m, "form", (HALF + x - .6, -.1, 1.24), (HALF + x + .6, .02, 1.297), .01, tint=w.CAST), stain(m, "drip", HALF + x, 1.24, 1., .8, .6)
            if k == (0 if n == 1 else 4):
                with m.at(HALF + x - .5, -.02, 1.3), m.at(turn=-9 if k % 2 else -4):
                    box(m, "steel", (-1.0, -.035, 0), (-.03, -.01, .8), .004, tint=look["steel"]), w.rusty(m, -.98, -.05, .02, .78, .3, -.035)
        with m.at(HALF + 1.4, 0, 0):
            steel_more.steel_door(m, 0, .36, .9, 1.95, 0, look["steel"], "#4c463f", sign=False)
            box(m, "cement", (-.6, -.75, -.6), (.6, -.0, .17), .02, hide="b", tint="#c6bfb0"), box(m, "cement", (-.6, -.4, .17), (.6, 0, .35), .02, hide="b", tint="#bdb6a8")
        w.lamp(m, HALF + 1.4, 2.72, 0, "#4f5b4c"), fittings.conduit(m, [(HALF + 1.4, 0, 2.95), (HALF + 1.4, 0, 3.1), (HALF + 3.75, 0, 3.1), (HALF + 3.75, 0, 1.9)], .014)
        box(m, "steel", (HALF + 3.5, -.18, 1.25), (HALF + 4., 0, 1.95), .006, tint="#8d938e"), w.stencil(m, "380 V", HALF + 3.75, 1.6, (.36, .1), w.RED, -.181, fade=.95)
        tube(m, "plastic", fittings.bend([(HALF - .85, -.09, .0), (HALF - .85, -.09, 3.13), (HALF - .85, -.38, 3.13), (HALF - .85, -.38, 3.5), (HALF - .85, -.2, 3.55)], .08), .045, 8, tint="#c9c6bb")
        w.cable(m, [(HALF + 3.75, -.02, 1.25), (HALF + 3.75, -.02, .5), (14.95, -.02, .5)])
