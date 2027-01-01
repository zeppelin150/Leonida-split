"""The small light at the end of the mole on Isla Rosa: an iron tube in four bands on a round foot of concrete. The fishermen have put a saint at its foot, and a cormorant has the roof."""
import math

import numpy as np

from parts import docks, fittings, household, signs, wear
from parts.bends import girdle
from parts.rooftop_foot import stick
from shop.order import model
from shop.solids import beam, box, lathe, plate, rod, tube

from .lm_churches import robed
from .sol_church_candy import CHERRY, GREEN, IRON, WHITE, scar

FOOT = [(1.5, -.6), (1.48, -.1), (1.42, .44), (1.36, .5), (0, .5)]
TUBE = [(.5, .62), (6.3, .38)]                      # height and half width, low and high


@model("sol_jetty_light_01", dirt=.5, soil="#a79a80")
def jetty(m, n):
    """Green one way, red the other, number 4 on the chart, and repaired by whoever needs it next."""
    with m.at(turn=180):
        foot(m)
        shaft(m)
        battery(m)
        ladder(m)
        lamp(m)
        shrine(m)
        gear(m)


def at(z):
    return float(np.interp(z, *np.array(TUBE).T))


def foot(m):
    """Cast in three pours that do not quite agree, weed on the side the swell comes from."""
    for (r0, z0), (r1, z1) in zip(FOOT[:-1], FOOT[1:]):
        lathe(m, "cement", [(r0, z0), (r1, z1)], seg=20, limit=30, first=-45, tint="#cfc8b8")
    lathe(m, "cement", [(1.5, -1.6), (1.5, -.6)], seg=20, first=-45, tint="#8f8a7c")
    docks.growth(m, 0, 0, 1.5 * math.cos(math.pi / 20) + .003, high=.22, rough=.03)
    girdle(m, [(-.6, 1.505), (-.1, 1.485), (.44, 1.425)], "streaks", .42, .75, .8)
    for k in range(6):
        t = 60 * k + m.rnd(-15, 15)
        wear.splat(m, 1.05 * math.cos(math.radians(t)), 1.05 * math.sin(math.radians(t)), .5, m.rnd(.3, .6), m.rnd(.25, .5))
    for t in (20, 140, 260):
        with m.at(turn=t):
            rod(m, "iron", (0, -1.2, .48), (0, -1.2, .6), .03, 6, tint="#6a4433"), fittings.loop(m, "rust", [(.1 * math.cos(u), -1.2 - .03, .56 + .1 * math.sin(u) - .06) for u in np.linspace(0, math.tau, 10)[:-1]], .016, 5)


def shaft(m):
    """Plates rolled in the yard that builds the ferries: a flange and eight bolts at each joint, a door for the batteries, hoops to climb by."""
    edge = np.linspace(.5, 6.3, 5)
    for k, (z0, z1) in enumerate(zip(edge, edge[1:])):
        lathe(m, "steel", [(at(z0), z0), (at(z1), z1)], seg=24, tint=CHERRY if k % 2 else WHITE)
        lathe(m, "steel", [(at(z0) + .0, z0 - .03), (at(z0) + .07, z0 - .03), (at(z0) + .07, z0 + .03), (at(z0), z0 + .03)], seg=24, limit=40, tint=CHERRY if k % 2 else WHITE)
        for j in range(8):
            a = math.tau * (j + .5) / 8
            rod(m, "iron", ((at(z0) + .045) * math.cos(a), (at(z0) + .045) * math.sin(a), z0 - .05), ((at(z0) + .045) * math.cos(a), (at(z0) + .045) * math.sin(a), z0 + .055), .016, 4, tint="#7a5a48")
        rusted(m, k, z0, z1)
    with m.at(0, -at(3.9), 3.95):
        plate(m, "steel", [(-.29, -.33), (.29, -.33), (.29, .33), (-.29, .33)], .014, y=-.05, tint=WHITE)
        with m.at(0, -.05, 0):
            signs.lettered(m, [("4", "block", GREEN, 0, 0, .4, .46)], .56, .64, tint=WHITE, rim=GREEN, thick=.012, back=True)


def rusted(m, k, z0, z1):
    """What the salt has done to one of its four lengths."""
    for s in range(4):
        t, w, h = 90 * s + 25 * k + m.rnd(-15, 15), m.rnd(.1, .24), m.rnd(.35, 1.2)
        scar(m, t, z1 - .03, w * 1.5, h * .8, "#c99f86" if not k % 2 else "#8f3324", .62, reach=at, fine=4, off=.004)                    # the stain round it
        scar(m, t, z1 - .032, w, h, m.pick(("#9a5a3a", "#a9694a", "#7f4630")), .72, reach=at, fine=4)
    for s in range(3):                                              # paint gone where boats' fenders and hooks have found it
        scar(m, 120 * s + 50 * k + m.rnd(-30, 30), z0 + m.rnd(.5, 1.1), m.rnd(.15, .35), m.rnd(.2, .45), "#8a5040" if k % 2 else "#a98c76", .8, reach=at, fine=4)


def battery(m):
    """The door to its batteries, towards the land, and their cable up to the lamp."""
    with m.at(0, -at(1.3), .85, turn=0):                                      # the battery door, to the land
        box(m, "steel", (-.2, -.03, 0), (.2, .12, .75), bevel=.02, hide="f", tint=WHITE), box(m, "iron", (.12, -.055, .34), (.16, -.03, .46), bevel=.005, tint="black")
        for z in (.12, .58):
            rod(m, "iron", (-.2, -.035, z), (-.2, -.035, z + .09), .016, 6, tint="black")
    for z0, z1 in ((1.62, 4.25), (4.3, 6.24)):                                # its cable, up to the lamp
        t = math.radians(43)                                                 # clear of the two boards
        tube(m, "rubber", [((at(z) + o) * math.sin(t), -(at(z) + o) * math.cos(t), z) for z, o in ((z0, .0), (z0 + .05, .09), (z1, .09), (z1 + .04, .0))], .014, 5, tint="#2a2c2c")


def ladder(m):
    """Straight up past the edge of the gallery, with a stay to the plates at three heights, each longer than the one below."""
    out = -.9
    with m.at(turn=90):
        for s in (-.16, .16):
            tube(m, "steel", [(s, out, .5), (s, out, 7.05), (s, out + .05, 7.17), (s, -.74, 7.18)], .018, 6, tint=WHITE)
        for z in np.arange(.8, 6.6, .3):
            rod(m, "steel", (-.16, out, z), (.16, out, z), .012, 4, tint=WHITE)
        for z in (1.5, 3.3, 5.1):
            for s in (-.16, .16):
                rod(m, "steel", (s, out, z), (s * .8, -at(z) + .03, z), .014, 5, tint=WHITE)


def lamp(m):
    """A plate with a rail, a green glass in a cage, a red hat, and the panel that has kept it going since the cable was stolen."""
    lathe(m, "steel", [(.3, 6.2), (.42, 6.22), (.78, 6.33), (.8, 6.35), (.8, 6.45), (0, 6.45)], seg=24, limit=40, tint=WHITE)
    for h in (.35, .68):
        lathe(m, "steel", [(.74, h), (.755, h - .015), (.77, h), (.755, h + .015), (.74, h)], z=6.45, seg=18, limit=100, tint=CHERRY)
    for k in range(8):
        a = math.tau * (k + .5) / 8
        if k != 1:
            rod(m, "steel", (.755 * math.cos(a), .755 * math.sin(a), 6.45), (.755 * math.cos(a), .755 * math.sin(a), 7.13), .012, 4, tint=CHERRY)
    lathe(m, "iron", [(.3, 6.45), (.3, 6.55), (.36, 6.57), (.36, 6.6), (0, 6.6)], seg=16, limit=40, tint=IRON)
    lathe(m, "glass", [(.31, 6.6), (.335, 6.72), (.335, 7.1), (.31, 7.24)], seg=16, limit=40, tint="#4fae86", fade=.5)
    lathe(m, "led", [(.0, 6.66), (.13, 6.7), (.15, 6.9), (.13, 7.1), (0, 7.14)], seg=12, limit=80, tint="#4dffa6")
    lathe(m, "lamp", [(0, 7.14), (.03, 7.15), (.03, 7.19), (0, 7.2)], seg=6, limit=80)
    for z in (6.76, 6.92, 7.08):
        lathe(m, "glass", [(.16, z - .05), (.25, z), (.16, z + .05)], seg=10, limit=20, tint="#8fd0b0", fade=.5)
    for k in range(8):
        a = math.tau * k / 8
        rod(m, "iron", (.35 * math.cos(a), .35 * math.sin(a), 6.58), (.35 * math.cos(a), .35 * math.sin(a), 7.28), .012, 5, tint=IRON)
    lathe(m, "steel", [(.02, 7.26), (.3, 7.25), (.5, 7.24)], seg=20, limit=35, tint=WHITE)
    lathe(m, "steel", [(.5, 7.24), (.52, 7.27), (.5, 7.31), (.2, 7.68), (.1, 7.76), (.1, 7.84), (.05, 7.9), (0, 7.9)], seg=20, limit=35, tint=CHERRY)
    with m.at(-.78, 0, 7.05, turn=270):
        beam(m, "steel", (0, .02, -.55), (0, -.28, -.15), .04, .04, bevel=0, tint="silver")
        with m.at(0, -.3, -.1, tip=40):
            box(m, "steel", (-.36, -.02, -.28), (.36, .02, .28), bevel=.005, tint="silver")
            stick(m, "solar", [(-.34, -.025, -.26), (.34, -.025, -.26), (.34, -.025, .26), (-.34, -.025, .26)])
    with m.at(0, 0, 7.9):
        cormorant(m)
    hat = lambda z: float(np.interp(z, (7.31, 7.68), (.5, .2)))                                       # what the lodger has done to the paint
    for t in (150, 176, 320):
        scar(m, t, 7.69, m.rnd(.05, .09), m.rnd(.16, .36), "#ddd6c6", .95, reach=hat, fine=4)


def cormorant(m):
    """Wings out to dry, as it stands there every day until noon."""
    with m.at(0, 0, 0, turn=-20):
        for s in (-1, 1):
            rod(m, "plastic", (s * .04, 0, 0), (s * .035, .02, .1), .009, 4, tint="black")
        with m.at(0, .02, .1, tip=14):
            lathe(m, "plastic", [(0, -.02), (.06, .03), (.088, .12), (.08, .22), (.045, .32), (.027, .4), (.026, .47), (.036, .51), (.03, .55), (0, .57)], seg=9, limit=80, tint="#23282a")
            lathe(m, "plastic", [(.025, .42), (.0365, .51), (.03, .53)], .0, -.002, .0, 9, limit=80, tint="#4a3b30")
            rod(m, "plastic", (0, -.02, .525), (0, -.13, .535), .011, 5, taper=.4, tint="#c9a23e")
            plate(m, "plastic", [(-.05, .0), (.05, .0), (.07, -.19), (-.07, -.19)], .012, y=.06, tint="#1c2022")
            for s in (-1, 1):
                _wing(m, s)


def _wing(m, s):
    """An open wing: hollow towards the wind, its bones along the top, long feathers that end one by one."""
    top = np.array([(.05, .0, .27), (.13, -.03, .34), (.22, -.055, .345), (.32, -.045, .32), (.42, -.01, .27), (.53, .05, .2)])
    low = np.array([(.05, .02, .05), (.13, .055, .01), (.22, .07, -.01), (.32, .08, .02), (.42, .085, .06), (.53, .09, .12)])
    f = np.linspace(0, 1, 11)
    line = lambda q: np.stack([np.interp(f, np.linspace(0, 1, 6), q[:, k]) for k in range(3)], -1)
    a, b = line(top), line(low)
    b[1::2] += (b[1::2] - a[1::2]) * .2                                                # every other corner is the tip of a feather
    net = np.array([b, a * .45 + b * .55 + (0, .025, 0), a]) * (s, 1, 1)
    m.both("plastic", net if s > 0 else net[:, ::-1], thick=.006, tint="#2b3234", under="#39403f")
    for p, q in zip(top, top[1:]):
        rod(m, "plastic", tuple(p * (s, 1, 1)), tuple(q * (s, 1, 1)), .014, 5, tint="#1f2426")


# what people have brought --------------------------------------------------------------------------------------------------------

def shrine(m):
    """A little blue house on the foot with Our Lady of the wrecked in it, plastic flowers that the sun has been at, candles in beer glasses, and a name for each boat."""
    with m.at(.72, -.76, .5, turn=18):
        box(m, "smooth", (-.3, -.2, 0), (.3, .2, .12), bevel=.015, hide="b", tint="#e9e1cd")
        box(m, "smooth", (-.26, .1, .12), (.26, .17, .82), bevel=.01, tint="#4f86b5")
        for s in (-1, 1):
            box(m, "smooth", (s * .24 - .03, -.15, .12), (s * .24 + .03, .12, .8), bevel=.01, tint="#4f86b5")
            beam(m, "smooth", (s * .33, 0, .78), (0, 0, 1.03), .42, .05, up=(0, 0, 1), bevel=.01, cut=9, tint="#e9e1cd")
        m.put("smooth", [(-.26, .1, .8), (.26, .1, .8), (0, .1, 1.0), (-.26, .17, .8), (.26, .17, .8), (0, .17, 1.0)], [(0, 1, 2), (4, 3, 5)], tint="#4f86b5")
        with m.at(0, .0, .12):
            robed(m, .56, robe="#efe6d0", mantle="#2f5b94", skin="#b98a63", seg=12)
        for x, paint in ((-.17, "#c0392b"), (.16, "#e0a63a"), (.07, "#c0392b")):
            lathe(m, "led", [(.02, 0), (.024, .07), (0, .065)], x, -.14, .12, 7, limit=60, tint=paint)
        for k in range(9):
            x, y, z = m.rnd(-.33, .33), m.rnd(-.3, -.2), m.rnd(.06, .2)
            rod(m, "plastic", (x * .8, -.22, .0), (x, y, z), .005, 3, tint="#4f8a4a")
            lathe(m, "plastic", [(.0, -.015), (.035, .01), (.02, .02), (0, .012)], x, y, z, 6, limit=90, tint=m.pick(("#e58a9a", "#f0c75a", "#e9e4dc", "#d9584a")))


def gear(m):
    """A trap float on a nail, a coil of line left for a minute in March, and the harbour master's opinion."""
    household.trap_float(m, -.53, -.4, 1.35, ("yellow", "red"), light=True)
    rod(m, "iron", (-.42, -.32, 1.37), (-.56, -.42, 1.39), .008, 4, tint="#6a4433")
    household.coil(m, -.85, -.7, .5, .2, 4, .016)
    household.pail(m, -1.02, .25, .5, 40, "#d9d4c4")
    with m.at(0, -at(2.3) - .01, 2.45):
        signs.lettered(m, [("NO FISHING", "block", "cream", 0, .07, .46, .1), ("much", "script", "cream", 0, -.07, .26, .11)], .54, .36, tint=CHERRY, rim="cream", thick=.012, back=True)
