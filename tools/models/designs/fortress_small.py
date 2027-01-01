"""The small pieces that stand several times over: the stair to the wall walk and the alarm post. Eight of one and four of the other, so nothing on them belongs
to one place only."""
import numpy as np

from parts import fittings, household, lamps
from parts.wear import band, stain
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_round as rounds
from . import fortress_walls as w

WIDE, LONG, HIGH, STEPS = 1.6, 4.2, 2.9, 15
SIDE, BROKEN = .775, {4: 1, 11: -1}          # where the cheeks under the treads are; the treads with a corner gone, and on which side


def stair(m):
    """Cast in place on a waist of concrete, from y -2.1 at the ground to 2.1 at the ledge: treads that stand over it by two fingers, angles on their edges where
    boots have left any, and what one is supposed to do written where one climbs."""
    run, rise = LONG / STEPS, HIGH / STEPS
    for k in range(STEPS):
        y, z = -LONG / 2 + k * run, rise * (k + 1)
        tint = ("#d9d3c6", "#c9c2b3", "#d4cdc0", "#dcd6ca")[(k * 7 + k // 3) % 4]
        if k in BROKEN:
            chipped(m, y, z, run, tint, BROKEN[k])
        else:
            whole(m, y, z, run, tint)
            look = dict(tint=w.YELLOW if k % 3 else "#8b6a42", vary=.14)
            beam(m, "steel", (-WIDE / 2 + .08, y - .004, z + .002), (WIDE / 2 - .08, y - .004, z + .002), .05, .008, None, .002, **look)
            beam(m, "steel", (-WIDE / 2 + .08, y - .029, z - .018), (WIDE / 2 - .08, y - .029, z - .018), .008, .042, None, 0, **look)
        m.quads("cement", [[(-SIDE, y, z - rise - .005), (SIDE, y, z - rise - .005), (SIDE, y, z - .05), (-SIDE, y, z - .05)]], tint=tint)
        if k < 9:
            stain(m, "mud", .1 * (-1) ** k, y + run * .5, .95, .24, .75 - .07 * k, z + .007, flat=True)
    for k, word in zip((8, 7, 6, 5), ("DE", "UNO", "EN", "UNO")):
        with m.at(0, -LONG / 2 + k * run, rise * k + .066):
            w.stencil(m, word, 0, .002, (.62, .1), w.CREAM, .003, fade=.97)
    waist(m, run, rise)
    under(m)
    for s in (-1, 1):
        rail(m, s)


def whole(m, y, z, run, tint):
    """A tread nobody has broken yet."""
    box(m, "cement", (-WIDE / 2, y - .025, z - .065), (WIDE / 2, y + run + (.01 if z < HIGH - .01 else 0), z), .012, cut=.8, tint=tint)


def chipped(m, y, z, run, tint, s):
    """A tread that lost a corner to something dropped down the stairs, with the bars showing where it broke."""
    line = [(-.8, -run - .01), (.8, -run - .01), (.8, -.075), (.765, -.05), (.72, -.055), (.66, -.01), (.58, .004), (.5, .025), (-.8, .025)]
    line = [(a * s, b) for a, b in line][::s]
    with m.at(0, y, z - .065, tip=90):
        plate(m, "cement", line, .065, y=0, tint=tint)
    a, b = sorted((s * .42, s * SIDE))                                        # what it lay on, which shows where the corner is gone
    m.quads("cement", [[(a, y, z - .05), (b, y, z - .05), (b, y + .1, z - .05), (a, y + .1, z - .05)]], tint="#a8a194")
    w.bars(m, [(s * .6, y + .02, z - .03), (s * .7, y + .05, z - .035)], (s * .7, -.7, -.1), (.05, .1), .5, .006)


def waist(m, run, rise):
    """What the treads lie on, its sides with the marks of the boards, its underside dark with damp: one pair of stepped cheeks, so that no joint shows."""
    a, b = -LONG / 2 + 3 * run, LONG / 2
    low = lambda y: -1. if y < a - 1e-6 else .22 + (HIGH - .42 - .22) * (y - a) / (b - a)
    for s in (-1, 1):
        x, q = s * SIDE, []
        for k in range(STEPS):
            y0, y1, top = -LONG / 2 + k * run, -LONG / 2 + (k + 1) * run, rise * (k + 1) - .05
            q.append([(x, y0, low(y0)), (x, y1, low(y1) if k != 2 else -1.), (x, y1, top), (x, y0, top)][::s])
        m.quads("form", q, tint=w.CAST)
        wet(m, x, a, b, rise / run)
    x = SIDE
    m.quads("form", [[(-x, y0, z0), (-x, y1, z1), (x, y1, z1), (x, y0, z0)] for (y0, z0), (y1, z1) in (((a, -1.), (a, .22)), ((a, .22), (b, HIGH - .42)))], tint="#b9b2a4")
    m.quads("cement", [[(-x, -b, -1.), (x, -b, -1.), (x, -b, 0), (-x, -b, 0)]], tint="#cec7b8")
    m.quads("form", [[(x, b, HIGH - .42), (-x, b, HIGH - .42), (-x, b, HIGH - .05), (x, b, HIGH - .05)]], tint=w.CAST)


def wet(m, x, a, b, steep):
    """What has run down one cheek: mud from the yard, rust under the posts of the rail, damp under the treads."""
    at = lambda y: y + b if x > 0 else b - y
    with m.along(*(((x, -b), (x, b)) if x > 0 else ((x, b), (x, -b)))):
        band(m, "splash", *sorted((at(-b + .02), at(a - .02))), 0, .4, .7)
        for y in (-.55, .75, 1.7):
            stain(m, "rustrun", at(y), (y + b) * steep + .02, .16, .42, .55)
        for y, r in ((-.1, .5), (1.25, .6)):
            stain(m, "drip", at(y), (y + b) * steep, r, .5, .6)


def under(m):
    """A pier of old stone carries the upper half. The dry corner beside it is where the sand for fires is kept."""
    w.coral(m, [(.5, 1.32), (-.5, 1.32), (-.5, .9), (.5, .9)], 2.04, -.1, closed=True, size=(.36, .26))
    box(m, "coral", (-.48, .92, -1.), (.48, 1.3, -.05), 0, hide="t")
    household.pail(m, .3, .55, 0, 30, w.RED, full="sand"), household.pail(m, -.12, .62, 0, 200, w.RED, full="sand")
    rounds.bags(m, [(0, 1.62, .0), (.05, 1.62, .165)], [4, -3], much=1)


def rail(m, s):
    """Welded pipe along one side of the steps, each post on a plate bolted to its tread, a hand higher than is comfortable."""
    run, rise, x, look = LONG / STEPS, HIGH / STEPS, s * (WIDE / 2 - .07), dict(tint="#8f8049")
    posts = [(x, -LONG / 2 + (k + .5) * run, rise * (k + 1)) for k in (0, 5, 10, 14)]
    at = lambda y, up: (x, y, (y + LONG / 2 + run / 2) * rise / run + up)
    lo, hi = posts[0][1], posts[-1][1]
    tube(m, "steel", fittings.bend([(*posts[0][:2], rise), at(lo, 1.02), at(hi, 1.0)], .1), .022, 8, **look)
    tube(m, "steel", [at(lo, .52), at(hi, .5)], .016, 6, **look)
    for p in posts:
        if p is not posts[0]:
            rod(m, "steel", p, np.add(p, (0, 0, 1.0)), .02, 7, **look)
        box(m, "steel", np.subtract(p, (.05, .05, 0)), np.add(p, (.05, .05, .01)), .002, tint="#6a5a3c")
        fittings.bolts(m, [np.add(p, (c, d, .01)) for c, d in ((-.034, -.034), (.034, .034))], (0, 0, 1), .009, plain=True)


# alarm --------------------------------------------------------------------------------------------------------

def alarm(m):
    """A lamp post that lost its lamp. Two horns look both ways along the wall, a red light turns above them, and at the height of a hand there is the box that
    everybody here has been told to run to."""
    box(m, "concrete", (-.3, -.3, -.5), (.3, .3, .1), .02, tint="#c6bfb1"), box(m, "steel", (-.17, -.17, .1), (.17, .17, .122), .003, tint=w.GREY)
    fittings.bolts(m, [(a, b, .122) for a in (-.13, .13) for b in (-.13, .13)], (0, 0, 1), .016)
    lathe(m, "steel", [(.1, .12), (.1, .3), (.075, .34), (.062, 3.2), (.05, 5.98), (.06, 6.), (0, 6.0)], seg=12, limit=40, tint="#8b9490")
    thick = lambda z: .0762 - .013 * (z - .34) / 2.86          # the mast tapers; the paint follows it a hair outside
    for z, tint in ((2.25, w.RED), (2.45, w.CREAM), (2.65, w.RED)):
        lathe(m, "steel", [(thick(z), z), (thick(z + .2), z + .2)], seg=12, tint=tint)
    for k in range(7):
        rod(m, "iron", (0, 0, 3.1 + .34 * k), ((-1) ** k * .2, 0, 3.1 + .34 * k), .012, 6, tint="#5d625e")
    horns(m)
    call_box(m)
    with m.at(0, .05, 0, turn=180):          # a lamp, so that the box is found at night
        lamps.gooseneck(m, 0, 0, 2.06, .34, .13, w.GREEN, age=.6)
    worn(m)
    lathe(m, "steel", [(0, 5.975), (.1, 5.975), (.1, 6.004), (0, 6.004)], seg=12, tint=w.GREY)
    lamps.beacon(m, 0, 0, 6.0, .085)
    with m.at(0, -.13, 1.45, turn=180):
        box(m, "steel", (-.13, -.07, -.2), (.13, .05, .2), .006, tint=w.GREY), w.stencil(m, "24 V", 0, .0, (.14, .05), w.BLACK, -.071)
        tube(m, "rubber", [(0, -.03, -.2), (0, -.05, -.5), (0, -.02, -1.1), (.0, .02, -1.4)], .013, 6, tint="#2b2a28")
    rod(m, "zinc", (.02, -.085, 1.65), (.02, -.07, 5.3), .011, 6)
    with m.at(0, -.0605, 0):
        stain(m, "rustrun", 0, 5.25, .1, .9, .6)


def worn(m):
    """Yellow and black at the height of a bumper, rust below the rungs, and what rain leaves on the block."""
    thick = lambda z: .0768 - .013 * (z - .34) / 2.86          # a hair more than the pole at that height
    for k in range(4):
        z = .4 + .1 * k
        lathe(m, "steel", [(thick(z), z), (thick(z + .1), z + .1)], seg=12, tint=(w.YELLOW, w.BLACK)[k % 2], vary=.05)
    for k in range(4):
        with m.at(turn=90 + 180 * (k % 2)):
            stain(m, "rustrun", 0, 3.1 + .34 * k, .09, .6, .75, -.064)
    stain(m, "mud", 0, 0, .58, .5, .6, .104, flat=True)


def horns(m):
    """Two siren horns, each on its driver and its bracket, and a loudspeaker for the boss's own voice."""
    for s in (1, -1):
        with m.at(0, 0, 5.4, lean=90 * s):
            lathe(m, "steel", [(0, .1), (.085, .1), (.09, .12), (.09, .24), (.05, .27), (.055, .34), (.09, .42), (.16, .5), (.255, .55), (.268, .552), (.25, .562), (.15, .512), (.08, .44), (.04, .36), (0, .35)], seg=18, limit=40, tint="#c7c3b2")
            rod(m, "iron", (0, 0, .29), (0, 0, .46), .035, 8, tint="#6a6258")
        box(m, "iron", (min(0, s * .2), -.03, 5.27), (max(0, s * .2), .03, 5.29), .003, tint="#5d625e")
    with m.at(0, .06, 4.85, tip=-96):
        lathe(m, "steel", [(0, -.02), (.05, -.02), (.055, .06), (.05, .09), (.09, .15), (.15, .2), (.157, .203), (.143, .207), (.08, .16), (.035, .11), (0, .1)], seg=14, limit=40, tint="#9aa39a")


def call_box(m):
    """The red box: a yellow face, a red button as large as a fist under a flap, what to do, a pane for the key that somebody broke long ago."""
    with m.at(0, .06, .9, turn=180):
        # seen from the front: the wall frame looks to +y here
        box(m, "steel", (-.24, -.24, 0), (.24, 0, .7), .012, tint="#b0281f"), box(m, "steel", (-.27, -.28, .7), (.27, .0, .73), .005, tint="#8f241d")
        box(m, "steel", (-.215, -.246, .03), (.215, -.239, .67), .003, tint="#b8342a")
        box(m, "steel", (-.14, -.252, .235), (.14, -.245, .505), .003, tint=w.YELLOW)
        with m.at(0, -.252, .37, tip=90):
            lathe(m, "steel", [(.085, 0), (.085, .012), (.06, .014), (.06, .02)], seg=18, tint=w.BLACK), lathe(m, "gloss", [(.056, .01), (.056, .034), (.045, .046), (0, .05)], seg=18, limit=50, tint="#c9231b")
        flat(m, "gloss", [(w.CREAM, moved(lay("ALARMA", "block", fit=(.38, .085)), 0, .585)), (w.CREAM, moved(lay("PRIMERO PULSA|DESPUES CORRE", "block", fit=(.34, .1), fine=.12), 0, .175))], -.2475)
        for z in (.12, .58):
            rod(m, "iron", (-.225, -.25, z - .04), (-.225, -.25, z + .04), .012, 6, tint="#4a2a24")
        with m.at(0, -.2475, 0):
            w.rusty(m, -.21, .21, .035, .11, .3)
    for z in (1.0, 1.5):
        box(m, "iron", (-.1, .02, z), (.1, .07, z + .04), .003, tint="#5d625e")
