"""What burns at the end of a barricade and behind the sacks of a toll post, each made of what its keepers had: a drum, the inside of a washing machine, a
stove for a school's desks, a grill for the night's fish, a basket of strap iron. All stand as high as the drum that the plan has there."""
import math

import numpy as np

from parts import lamps, military, props
from parts.fittings import bend, hoop
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_round as rounds

EMBER = "#ff7a2a"


def fire(m, x, y, kind="drum", planks=5, turn=0., tint="#6d4a3a"):
    """One fire on the ground at x, y. kind: drum, tub, stove, grill or basket."""
    with m.at(x, y, 0, turn=turn):
        KINDS[kind](m, planks, tint)
    military.scorch(m, x, y, 1.1, .9, .006, .7, flat=True)


def wood(m, z, reach, planks, top):
    """Half-burnt boards on end, and embers between their feet. z is where the fire lies, reach how far it is to the wall."""
    for k in range(planks):
        a = k * 2.4 + .5
        q = reach * .55 * np.array([math.cos(a), math.sin(a)])
        beam(m, "bare", (*q, z + .01), (*(-q * m.rnd(.3, 1.5)), top + m.rnd(-.1, .16)), m.rnd(.05, .1), .025, None, 0, tint="#3a322c" if k % 2 else "#8a7a66")
    embers(m, z, reach)


def embers(m, z, reach, n=7, flat=None):
    """Glowing lumps. flat lays them along x so far instead of in a ring."""
    for k in range(n):
        a, r = k * 2.4, reach * (.25 + .5 * (k % 3) / 2)
        x, y = (r * math.cos(a), r * math.sin(a)) if flat is None else (flat * (2 * (k + .5) / n - 1), reach * .5 * (-1) ** k)
        with m.at(x, y, z, turn=m.rnd(0, 90), tip=m.rnd(-20, 20)):
            box(m, "neon" if k % 2 else "rust", (-.035, -.025, 0), (.035, .025, m.rnd(.025, .05)), .006, tint=EMBER if k % 2 else "#4a3a32")


def ash(m, z, r, seg=12):
    """The bed of ash."""
    lathe(m, "sand", [(r, .0), (r * .5, .03), (0, .045)], z=z, seg=seg, tint="#77716a")


def _drum(m, planks, tint):
    """A drum with holes punched round its foot for air."""
    rounds.drum(m, 0, 0, 0, tint, "empty", .9)
    for k in range(9):
        with m.at(turn=k * 40 + m.rnd(-5, 5)), m.at(0, -.2945, .16 + .07 * (k % 2)):
            w = m.rnd(.016, .026)
            plate(m, "iron", oblong(2 * w, 3 * w), .002, back=False, tint="#120f0d")
    ash(m, .55, .28), wood(m, .59, .27, planks, 1.08)


def _tub(m, planks, tint):
    """The drum out of a washing machine on two hollow blocks: bright steel gone blue and brown, full of holes that glow."""
    for y in (-.13, .13):
        box(m, "cement", (-.22, y - .09, 0), (.22, y + .09, .2), .01, tint="#cfcdc6", vary=.05)
    r, low, top = .27, .2, .86
    lathe(m, "chrome", [(0, low), (r - .05, low), (r, low + .05), (r, .5), (r + .008, .52), (r, .54), (r, top - .05), (r - .04, top), (r - .048, top - .006), (r - .012, top - .06), (r - .012, .5)], seg=24, limit=35, tint="#a79b8c")
    for k in range(3):
        z0, z1 = ((.24, .32), (.34, .48), (.56, .7))[k]
        a = (np.arange(18) + .5 * (k % 2)) * math.tau / 18
        for t in a:
            n, way = np.array([math.cos(t), math.sin(t), 0]), np.array([-math.sin(t), math.cos(t), 0]) * .009
            p = n * (r + .0015) * (1, 1, 0)
            m.quads("iron" if k != 1 else "led", [[p - way + (0, 0, z) for z in (z0, z1)][::-1] + [p + way + (0, 0, z) for z in (z0, z1)]], tint="#1a1512" if k != 1 else "#d8581e")
    ash(m, .56, r - .013), wood(m, .6, .24, planks, 1.08)


def _stove(m, planks, tint):
    """A drum with a door cut in it and a pipe let into its lid: it cooks, and it eats desks."""
    rounds.drum(m, 0, 0, 0, tint, None, .8)
    with m.at(0, 0, 0, turn=180):
        box(m, "iron", (-.13, -.296, .2), (.13, -.2, .46), 0, tint="#0f0d0c"), box(m, "neon", (-.11, -.299, .215), (.11, -.297, .25), 0, tint=EMBER)
        for x in (-.145, .145):
            box(m, "iron", (x - .012, -.305, .18), (x + .012, -.27, .48), .003, tint="#4a3a30")
        with m.at(.15, -.3, .2, turn=-105):
            box(m, "steel", (0, -.008, 0), (.25, .0, .26), .003, tint=tint), rod(m, "iron", (.2, -.03, .1), (.2, -.03, .17), .009, 6, tint="#2b2724")
        for k in range(2):
            beam(m, "varnish", (-.05 + .09 * k, -.18, .24), (-.1 + .12 * k, -.72, .22 - .1 * k), .06, .03, None, 0, tint="#a08058")
    tube(m, "rust", bend([(-.1, .08, .84), (-.1, .08, 1.34), (-.1, .3, 1.5)], .09, 3), .06, 10, tint="#b09a88")
    lathe(m, "rust", [(.1, .862), (.1, .872), (.06, .89)], -.1, .08, 0, seg=12, tint="#8d7464")
    with m.at(.11, -.07, .862):                                                             # the pot that is always on
        lathe(m, "zinc", [(0, 0), (.1, 0), (.11, .015), (.11, .13), (.118, .135), (.06, .165), (.015, .17), (.015, .19), (0, .19)], seg=14, limit=40, tint="#8d8a84")
        for s in (1, -1):
            hoop(m, (s * .118, 0, .095), (0, 1, 0), .022, .005, "iron", 7, "#3a3530")


def _grill(m, planks, tint):
    """Half a drum on legs of pipe, charcoal in it, bars out of an oven over that, and two fish which nobody has turned."""
    a = np.linspace(math.pi, math.tau, 11)
    outer = np.stack([.29 * np.cos(a), .76 + .29 * np.sin(a)], -1)
    for s in (1, -1):
        net = np.array([[(x, c * (1 if s > 0 else .985), z + .004 * (s < 0)) for c, z in outer] for x in (-.44, .44)])
        m.grid("steel", net if s > 0 else net[::-1], tint=tint)
    for x, back in ((-.44, True), (.44, True)):
        with m.at(x, 0, 0, turn=90):
            plate(m, "steel", outer[::-1], .008, tint=tint, back=back)
    _legs(m)
    box(m, "iron", (-.43, -.235, .6), (.43, .235, .63), 0, tint="#2a2522"), embers(m, .63, .2, 17, .4)
    for x in np.linspace(-.4, .4, 15):
        rod(m, "iron", (x, -.285, .775), (x, .285, .775), .004, 4, end="none", tint="#6b665e")
    fish(m, -.16, 74), fish(m, .1, 82)
    for k in range(planks):
        beam(m, "bare", (-.3 + .1 * k, -.32, .03), (-.1 + .12 * k, .3, .03 + .03 * k), .06, .025, None, 0, tint="#8a7a66")


def _legs(m):
    """A rim of pipe along both sides, and four legs that stand apart."""
    for s in (1, -1):
        tube(m, "steel", [(-.46, s * .29, .76), (.46, s * .29, .76)], .012, 6, tint="#6b5a4e")
        for x in (-.34, .34):
            rod(m, "steel", (x, s * .2, .56), (x * 1.1, s * .3, 0), .016, 7, tint="#57534c")


def fish(m, at, turn):
    """A snapper as long as a forearm, charred along its side."""
    x = np.array([-.2, -.15, -.05, .05, .13, .17])
    high, a = np.array([.02, .05, .075, .065, .03, .022]), np.linspace(0, math.tau, 9)
    net = np.array([np.stack([0 * a + p, h * np.cos(a), .32 * h * np.sin(a)], -1) for p, h in zip(x, high)])
    with m.at(at, 0, .8, turn=turn):
        m.grid("plastic", net, tint="#a8604a")
        m.both("plastic", np.array([[(.165, -.02, 0), (.165, .02, 0)], [(.24, -.065, .004), (.24, .065, .004)]]), thick=.0005, tint="#8f4a3a")          # thin, for one leans right over it


def _basket(m, planks, tint):
    """A watchman's brazier: strap iron bent round three hoops, on three legs."""
    for z, r in ((.34, .19), (.6, .24), (.88, .29)):
        hoop(m, (0, 0, z), (0, 0, 1), r, .012, "iron", 18, "#4a3f37")
    for k in range(14):
        a = math.tau * k / 14
        q = np.array([math.cos(a), math.sin(a), 0])
        beam(m, "rust", q * .185 + (0, 0, .33), q * .3 + (0, 0, .93), .024, .006, q, 0, tint="#8d7464")
    for k in range(3):
        a = math.tau * (k + .2) / 3
        q = np.array([math.cos(a), math.sin(a), 0])
        tube(m, "iron", [q * .25 + (0, 0, .6), q * .2 + (0, 0, .34), q * .33], .014, 6, tint="#4a3f37")
    lathe(m, "iron", [(0, .345), (.185, .345), (.185, .36), (0, .36)], seg=14, tint="#2a2522")
    for k in range(3):
        with m.at(turn=k * 62, z=.36 + .05 * k):
            beam(m, "bare", (-.19 - .02 * k, 0, .03), (.19 + .02 * k, 0, .05), .07, .06, None, 0, tint="#2f2925")
    embers(m, .5, .2, 9), wood(m, .48, .2, planks, 1.06)


KINDS = dict(drum=_drum, tub=_tub, stove=_stove, grill=_grill, basket=_basket)


# lights on a drum, where nothing burns ----------------------------------------------------------------------------------------

def warning(m, x, y, tint, kind="lantern"):
    """A drum full of water or concrete with a light on it: a storm lantern with a red glass, or the head of a traffic light on a car battery."""
    rounds.drum(m, x, y, 0, tint, "water" if kind == "lantern" else None, .7)
    if kind == "lantern":
        beam(m, "dock", (x - .36, y - .02, .895), (x + .36, y + .03, .895), .16, .03, None, .004), lamps.hurricane(m, x + .02, y, .912, 20, "red")
        return
    with m.at(x, y, .865, turn=-14):
        signal(m)
        props.prop(m, "ammo_box", -.14, -.16, 0, 80)


def signal(m):
    """The head of the crossing's traffic light, upright on its broken bracket; only the amber still answers the battery."""
    with m.at(.06, .03, 0, lean=7):
        box(m, "plastic", (-.14, -.09, 0), (.14, .08, .74), .025, tint="#3a4038")
        for z, paint, on in ((.62, "#4a1f1b", False), (.37, "#ffae3a", True), (.13, "#1f3a2b", False)):
            with m.at(0, .08, z, tip=-90):
                lathe(m, "neon" if on else "plastic", [(.092, .0), (.06, .018), (0, .024)], seg=16, limit=70, tint=paint)
                tube(m, "plastic", [(.1 * math.cos(t), .1 * math.sin(t), .006) for t in np.linspace(0, math.tau, 17)], .008, 4, end="none", tint="#2b2f29")
            a = np.linspace(.15, math.pi - .15, 9)
            net = np.stack([np.stack([.1 * np.cos(a), 0 * a + y, z + .1 * np.sin(a)], -1) for y in (.08, .24)])
            m.both("plastic", net, thick=.001, tint="#2b2f29")
    tube(m, "rubber", [(.1, -.05, .05), (.16, -.2, .03), (-.02, -.22, .1), (-.1, -.18, .12)], .008, 5, tint="#a33a2c")
