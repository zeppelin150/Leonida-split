"""Household things, continued from household.py: a fridge, a washing machine, a sewing machine, a beer keg, a guitar, a telescope, sandals, and what stands about
where somebody builds, pots plants or clears up after the storm.

Each stands on z = 0 with its middle at the origin and its front to +y. What hangs on a wall says so and is drawn in the wall's own frame: x along, z up,
outside is -y.
"""
import math

import numpy as np

from shop import letters
from shop.solids import beam, box, lathe, plate, rod, tube

from . import gardens, wear
from .cloth import sheet
from .fittings import bend, hoop, lifted
from .household import bottles

PINE = "#d6b885"                                      # timber straight from the yard


# machines -----------------------------------------------------------------------------------------------------

def fridge(m, x=0., y=0., z=0., turn=0., tint="cream", ajar=0., food=True, notes=3, rust=.35):
    """A round-shouldered fridge older than its owner, .66 wide and 1.5 high. 250 triangles. ajar opens the big door by so many degrees: 350, and 750 with food on
    its shelves. notes are stuck to its doors; rust from 0 to 1 eats it from the foot up."""
    with m.at(x, y, z, turn=turn):
        box(m, "dark", (-.28, -.26, 0), (.28, .2, .06), bevel=0, hide="t", tint="black")
        if ajar:
            _cold(m, tint, food)
        else:
            box(m, "enamel", (-.33, -.31, .05), (.33, .245, 1.5), bevel=.05, tint=tint)
        for low, high, grip, open_ in ((.08, 1.06, .74, ajar), (1.075, 1.475, 1.14, 0)):
            with m.at(-.322, .25, 0, turn=open_):                                          # a door, about its hinges
                box(m, "enamel", (0, 0, low), (.644, .062, high), bevel=.028, tint=tint)
                box(m, "chrome", (.55, .062, grip), (.585, .1, grip + .2), bevel=.01, hide="k", tint="silver")
                _stuck(m, int(round(notes * (high - low))), high)
                _rusted(m, (.644, .0635), (0, .0635), low + .03, min(high - .03, .6), rust)
                if open_:
                    _door_racks(m, low, high)
        for a, b in (((.331, -.27), (.331, .2)), ((-.331, .2), (-.331, -.27))):
            _rusted(m, a, b, .1, .8, rust)


def _rusted(m, a, b, low, high, much):
    if much and high > low:
        with m.along(a, b):
            wear.patches(m, "rustspots", .04, math.dist(a, b) - .04, low, high, much, low=.7)


def _stuck(m, n, top):
    """Notes and postcards on a door, under nothing in particular."""
    for k in range(n):
        u, v, a = m.rnd(.08, .4), m.rnd(top - .33, top - .1), m.rnd(-.12, .12)
        w, h = m.pick(((.1, .07), (.07, .1), (.075, .075), (.05, .05)))
        q = np.array([(w, 0), (0, 0), (0, h), (w, h)]) @ [(math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))] + (u, v)
        m.quads("paint", [[(p, .0635 + .0008 * k, s) for p, s in q]], tint=m.pick(("chalk", "butter", "sky", "pink", "white", "seafoam")))


def _cold(m, tint, food):
    """The inside: a white box with wire shelves, and what somebody left on them."""
    box(m, "enamel", (-.33, -.31, .05), (.33, .245, 1.5), bevel=.02, hide="f", tint=tint)
    lo, hi = np.array([-.285, -.25, .13]), np.array([.285, .245, 1.05])
    corner = lambda s: np.where([int(c) for c in s], hi, lo)
    m.quads("enamel", [[corner(c) for c in f.split()] for f in ("100 000 001 101", "000 010 011 001", "110 100 101 111", "000 100 110 010", "101 001 011 111")], tint="white")
    edge = [(-.31, .07), (.31, .07), (.31, 1.48), (-.31, 1.48)], [(-.285, .13), (.285, .13), (.285, 1.05), (-.285, 1.05)]
    m.quads("enamel", [[(u, .245, v) for u, v in (edge[0][k], edge[1][k], edge[1][k - 3], edge[0][k - 3])] for k in range(4)], tint=tint)
    for high in (.42, .66, .87):
        m.quads("wires", [[(-.285, -.25, high), (.285, -.25, high), (.285, .17, high), (-.285, .17, high)]], tint="silver"), rod(m, "chrome", (-.285, .17, high), (.285, .17, high), .005, 4, end="none", tint="silver")
    box(m, "milky", (-.275, -.2, .14), (.275, .19, .36), bevel=0, hide="bk", tint="seafoam", fade=.75)
    if food:
        _groceries(m)


def _groceries(m):
    """Milk, beer, a bowl under a plate, two boxes of something and half a melon."""
    bottles(m, -.14, 0, .663, n=2, wide=.18, deep=.1, light=True)
    box(m, "paint", (.1, -.06, .663), (.19, .03, .84), bevel=0, hide="b", tint="white"), box(m, "paint", (.099, -.061, .72), (.191, .031, .78), bevel=0, hide="tb", tint="royal")
    lathe(m, "gloss", [(.05, 0), (.1, .07), (.105, .07), (.105, .08), (0, .085)], .12, .02, .423, 9, limit=50, tint="sky")
    for lo, size, paint in (((-.24, -.1, .423), (.17, .12, .06), "butter"), ((-.22, -.09, .483), (.12, .09, .045), "coral"), ((.02, -.12, .873), (.2, .16, .05), "aqua")):
        box(m, "plastic", lo, np.add(lo, size), bevel=0, hide="b", tint=paint)
    lathe(m, "gloss", [(.03, 0), (.075, .03), (.09, .08)], -.15, .0, .873, 9, limit=60, tint="green"), lathe(m, "gloss", [(.09, .08), (0, .0801)], -.15, .0, .873, 9, tint="red")


def _door_racks(m, low, high):
    """The inner side of an open door and its two racks."""
    box(m, "enamel", (.04, -.02, low + .04), (.604, 0, high - .04), bevel=0, hide="f", tint="white")
    for at in (low + .1, low + .48):
        box(m, "enamel", (.06, -.1, at), (.584, -.092, at + .07), bevel=0, tint="white"), box(m, "enamel", (.06, -.1, at), (.584, -.02, at + .008), bevel=0, hide="f", tint="white")


def fridge_door(m, text=None, x=0., z=1.5, w=.62, h=1.1, tint="seafoam", ink="navy", font="marker", lean=0., rust=.35):
    """The door of a fridge hung up for a sign, its handle still on, in a wall's own frame; x, z is its middle. 90 triangles and about 14 a letter."""
    with m.at(x, 0, z, lean=lean):
        box(m, "enamel", (-w / 2, -.085, -h / 2), (w / 2, -.02, h / 2), bevel=.026, tint=tint), box(m, "chrome", (w / 2 - .085, -.122, -.1), (w / 2 - .05, -.085, .14), bevel=.01, hide="f", tint="silver")
        if text:
            letters.flat(m, "paint", [(ink, letters.moved(letters.lay(text, font, fit=(w * .72, h * .62), fine=.08), -.03, .02))], y=-.0875)
        if rust:
            with m.at(0, -.0865, 0):
                wear.patches(m, "rustspots", -w / 2 + .03, w / 2 - .03, -h / 2 + .03, -h / 2 + .32, rust, low=.6)


def washer(m, x=0., y=0., z=0., turn=0., tint="white", kind="top", rust=.3, hose=True):
    """A washing machine, .68 wide, on a back porch or in a launderette. 320 triangles, 250 without its hose. kind: top (a lid, and dials at the back) or front (a round door)."""
    with m.at(x, y, z, turn=turn):
        box(m, "dark", (-.3, -.3, 0), (.3, .28, .05), bevel=0, hide="tb", tint="black"), box(m, "enamel", (-.34, -.33, .04), (.34, .33, .92), bevel=.018, tint=tint)
        (_lid_and_dials if kind == "top" else _porthole)(m)
        _rusted(m, (.34, .3315), (-.34, .3315), .06, .5, rust * .7)
        if hose:
            tube(m, "rubber", bend([(-.2, -.32, .2), (-.3, -.42, .32), (-.44, -.4, .05), (-.72, -.22, .02)], .1), .018, 5, tint="grey")


def _lid_and_dials(m):
    box(m, "enamel", (-.34, -.33, .9), (.34, -.2, 1.07), bevel=.014, hide="b", tint="silver"), box(m, "enamel", (-.28, -.17, .92), (.28, .29, .938), bevel=.006, hide="b", tint="chalk")
    for k, r in ((-.2, .038), (.02, .026), (.2, .038)):
        with m.facing((k, -.2, .985), (-1, 0, 0), (0, 0, 1)):
            lathe(m, "plastic", [(0, .03), (r * .8, .03), (r, 0)][::-1], seg=9, limit=50, tint="charcoal")


def _porthole(m):
    box(m, "enamel", (-.31, .33, .77), (.31, .336, .89), bevel=0, hide="k", tint="silver"), box(m, "plastic", (.1, .336, .79), (.28, .345, .87), bevel=0, hide="k", tint="white")
    with m.facing((0, .33, .42), (-1, 0, 0), (0, 0, 1)):
        lathe(m, "chrome", [(.215, 0), (.21, .035), (.165, .04), (.155, .01)], seg=16, limit=45, tint="silver"), lathe(m, "gloss", [(.157, .012), (.11, .035), (0, .045)], seg=16, limit=60, tint="#26323a")
    with m.facing((-.2, .336, .83), (-1, 0, 0), (0, 0, 1)):
        lathe(m, "plastic", [(.035, 0), (.03, .03), (0, .03)], seg=9, limit=50, tint="charcoal")


ARM = [(-.18, 0), (-.185, .17), (-.17, .21), (-.13, .235), (.1, .235), (.17, .225), (.2, .19), (.2, .09), (.15, .09), (.145, .16), (.12, .175), (-.07, .17), (-.105, .15), (-.115, .11), (-.1, 0)]


def sewing_machine(m, x=0., y=0., z=0., turn=0., tint="black", work="magenta"):
    """An old treadle sewing machine on its iron table, .95 wide; whoever sews sits on its +y side. 470 triangles. work: the paint of the cloth under its needle."""
    iron = dict(stuff="iron", tint="black")
    with m.at(x, y, z, turn=turn):
        box(m, "varnish", (-.47, -.22, .7), (.47, .22, .735), bevel=.006, tint="tan")
        for s in (-1, 1):
            for a, b in (((s * .36, -.18, .02), (s * .33, .16, .7)), ((s * .36, .18, .02), (s * .33, -.16, .7)), ((s * .36, -.21, .016), (s * .36, .21, .016))):
                beam(m, a=a, b=b, w=.018, t=.032, bevel=0, **iron)
        rod(m, a=(-.36, 0, .3), b=(.36, 0, .3), r=.01, seg=5, **iron), box(m, lo=(-.19, -.13, .08), hi=(.19, .15, .1), bevel=0, **iron)
        hoop(m, (-.3, 0, .33), (1, 0, 0), .15, .011, "iron", 14, "black")
        box(m, "gloss", (-.21, -.085, .735), (.25, .085, .768), bevel=.01, hide="b", tint=tint)
        with m.at(0, 0, .766):
            plate(m, "gloss", [(a, b) for a, b in ARM], .062, y=-.031, limit=50, tint=tint)
            for s in (-1, 1):                                                               # the gilding along its arm
                m.quads("brass", [[(s * .12, s * .0325, .196), (-s * .12, s * .0325, .196), (-s * .12, s * .0325, .208), (s * .12, s * .0325, .208)]], tint="gold")
            rod(m, "chrome", (.178, 0, .002), (.178, 0, .1), .006, 5, end="none", tint="silver"), rod(m, "gloss", (-.215, 0, .17), (-.18, 0, .17), .06, 12, tint=tint)
            lathe(m, "plastic", [(.02, .235), (.018, .29), (0, .292)], -.03, 0, 0, 7, limit=50, tint=work)
        across, high = zip((-.13, .784), (.02, .784), (.14, .786), (.25, .78), (.32, .752), (.44, .748), (.478, .735), (.494, .59), (.488, .43))      # over its bed, the table and the edge
        u, v = np.meshgrid(across, np.linspace(-.12, .26, 5))
        sheet(m, np.stack([u, v + .02 * np.sin(u * 9), high + .006 * np.sin(u * 16 + v * 12)], -1)[:, ::-1], "plain", work)


# on a porch ---------------------------------------------------------------------------------------------------

def keg(m, x=0., y=0., z=0., turn=0., tint="#8d9193", band=None, tap=False):
    """A steel beer keg, .41 across and .59 high. 380 triangles. band: a paint for the ring round its middle; tap=True leaves the pump and its hose on, 100 more."""
    with m.at(x, y, z, turn=turn):
        lathe(m, "chrome", [(0, .02), (.172, 0), (.19, .02), (.178, .07), (.2, .12), (.2, .2), (.209, .215), (.2, .23), (.2, .36), (.209, .375), (.2, .39), (.2, .47), (.178, .52), (.19, .585), (.177, .583), (.168, .535), (0, .535)],
              seg=12, limit=40, first=15, tint=tint)
        for a in (0, 180):                                                                  # one carries it by these
            with m.at(turn=a):
                m.quads("dark", [[(-.036, -.1766, .538), (.036, -.1766, .538), (.036, -.1813, .564), (-.036, -.1813, .564)]], tint="black")
        if band:
            lathe(m, "gloss", [(.202, .245), (.202, .345)], seg=12, first=15, tint=band)
        lathe(m, "brass", [(.032, .53), (.032, .56), (0, .56)], seg=7, limit=50, tint="silver")
        if tap:
            rod(m, "chrome", (0, 0, .56), (0, 0, .78), .022, 7, tint="silver"), rod(m, "plastic", (-.06, 0, .79), (.06, 0, .79), .014, 6, tint="black")
            tube(m, "rubber", bend([(.02, 0, .6), (.16, .02, .66), (.25, .06, .45), (.24, .1, .2)], .08), .008, 4, tint="black")


BELLY = [(.06, 0), (.13, .022), (.178, .07), (.19, .13), (.172, .19), (.132, .245), (.125, .29), (.143, .35), (.136, .41), (.09, .46), (.03, .475)]          # half a guitar's outline


def guitar(m, x=0., y=0., z=0., turn=0., tip=12., tint="#c9985a", sides="#6b3f22", size=1.):
    """A flat-top guitar standing on its end, its face to +y, leaning back by tip degrees so that its head is .2 behind it; 1 m high. 250 triangles."""
    body = [*BELLY, *((-a, b) for a, b in BELLY[::-1])]
    with m.at(x, y, z, turn=turn + 180, size=size), m.at(z=.044 * math.sin(math.radians(abs(tip))), tip=-tip):
        plate(m, "gloss", body, .002, y=-.05, edge="gloss", back=False, limit=50, tint=tint), plate(m, "gloss", body, .092, y=-.048, limit=50, tint=sides)
        for off, r, paint in ((.0015, .05, "#3a2417"), (.003, .041, "black")):              # the rose, and the dark in it
            a = np.linspace(0, 2 * math.pi, 11)[:-1]
            m.put("paint", np.stack([r * np.cos(a), 0 * a - .05 - off, .31 + r * np.sin(a)], -1), np.array([(0, k, k + 1) for k in range(1, 9)]), tint=paint)
        m.put("plastic", np.array([(.03, 0, .262), (.07, 0, .2), (.098, 0, .225), (.085, 0, .28), (.05, 0, .315)]) - (0, .052, 0), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)]), tint="#2b1a12")
        box(m, "varnish", (-.06, -.06, .13), (.06, -.05, .152), bevel=0, hide="f", tint="umber")
        box(m, "varnish", (-.024, -.062, .352), (.024, -.036, .84), bevel=0, tint="umber"), beam(m, "varnish", (0, -.045, .83), (0, -.025, 1.), .07, .016, up=(0, -1, 0), bevel=0, tint="umber")
        for k in (.87, .91, .95):
            rod(m, "chrome", (-.052, -.0415 + (k - .83) * .118, k), (.052, -.0415 + (k - .83) * .118, k), .006, 4, tint="silver")
        for k in np.linspace(-.016, .016, 6):                                               # strings: seen when the light is right
            m.quads("spoke", [[(k * 1.3 - .0007, -.0655, .14), (k * 1.3 + .0007, -.0655, .14), (k + .0007, -.0655, .84), (k - .0007, -.0655, .84)]], tint="silver")


def telescope(m, x=0., y=0., z=0., turn=0., tint="#a98646", grip="#4a3022", aim=10., high=1.3):
    """A telescope on a wooden tripod, looking along +y and up by aim degrees. 300 triangles. Brass with a leather grip; for a modern one tint="white", grip="navy"."""
    with m.at(x, y, z, turn=turn):
        for a in np.radians((90, 210, 330)):
            beam(m, "varnish", (.36 * math.cos(a), .36 * math.sin(a), 0), (.04 * math.cos(a), .04 * math.sin(a), high - .14), .034, .024, bevel=0, cut=9.)
        lathe(m, "iron", [(0, high - .17), (.055, high - .17), (.055, high - .1), (.02, high - .09), (.02, high - .02)], seg=7, limit=50, tint="black")
        with m.at(0, 0, high, tip=-90 + aim):
            stuff = "enamel" if tint == "white" else "brass"
            lathe(m, stuff, [(0, -.45), (.03, -.45), (.028, -.41), (.021, -.4), (.024, -.1), (.034, -.1), (.034, -.05)], seg=9, limit=35, tint=tint)
            lathe(m, "plastic", [(.0325, -.05), (.041, -.05), (.043, .5)], seg=9, limit=35, tint=grip)
            lathe(m, stuff, [(.043, .5), (.051, .5), (.051, .6), (.044, .6), (.04, .56)], seg=9, limit=35, tint=tint), lathe(m, "gloss", [(.042, .565), (0, .57)], seg=9, tint="#1c2830")


SOLE = np.array([(-.022, -.13), (.022, -.13), (.034, -.1), (.031, -.03), (.044, .055), (.032, .112), (-.004, .131), (-.036, .105), (-.044, .05), (-.03, -.03), (-.034, -.1)])      # a right foot
THONG = np.array([(-.043, -.01, .018), (-.03, .03, .042), (-.003, .07, .034), (.027, .03, .042), (.043, -.01, .018)])


def sandals(m, x=0., y=0., z=0., turn=0., tint="teal", sole="#6d5a4b", n=1):
    """Sandals kicked off by a door, n pairs side by side, their toes to +y. 80 triangles a pair."""
    for k in range(n):
        with m.at(x, y, z, turn=turn), m.at(x=(k - (n - 1) / 2) * .3 + m.rnd(-.03, .03), y=m.rnd(-.05, .05), turn=m.rnd(-20, 20), size=m.rnd(.85, 1.08)):
            for s in (-1, 1):
                with m.at(s * .065 + m.rnd(-.015, .015), m.rnd(-.06, .06), .002, turn=m.rnd(-14, 14)):
                    line = (SOLE * (s, 1))[::s]
                    low, top = (np.column_stack([line, np.full(len(line), h)]) for h in (0, .02))
                    m.put("plastic", top, np.array([(0, k, k + 1) for k in range(1, len(top) - 1)]), tint=sole)
                    m.quads("plastic", [[low[i - 1], low[i], top[i], top[i - 1]] for i in range(len(line))], tint=sole)
                    strap = THONG * (s, 1, 1)
                    m.grid("tin", np.stack([strap - (0, .009, 0), strap + (0, .009, 0)]), tint=tint)


# where somebody works -----------------------------------------------------------------------------------------

def sawhorses(m, x=0., y=0., z=0., turn=0., long=2.1, planks=1, saw=True, tint=PINE):
    """Two trestles of new timber along x with planks across them, .75 high, and a handsaw left on top. 240 triangles."""
    look = dict(bevel=0, cut=9., tint=tint)
    with m.at(x, y, z, turn=turn):
        for s in (-long * .28, long * .28):
            beam(m, "paint", (s, -.4, .665), (s, .4, .665), .09, .09, **look)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                beam(m, "paint", (s + a * .2, b * .37, 0), (s + a * .045, b * .3, .69), .035, .08, up=(0, 1, 0), **look)
            for b in (-1, 1):
                beam(m, "paint", (s - .13, b * .345, .33), (s + .13, b * .345, .33), .02, .07, **look)
        for k in range(planks):
            at, slip = (k - (planks - 1) / 2) * .21, m.rnd(-.06, .06)
            beam(m, "paint", (slip - long / 2, at + .02, .73), (slip + long / 2, at - .02, .73), .19, .038, vary=.1, **look)
        if saw:
            _handsaw(m, .05, .0, .7525)


GRIP = [(-.02, -.065), (.02, -.05), (.03, -.02), (.02, .03), (.035, .06), (.0, .075), (-.075, .06), (-.1, .0), (-.085, -.06)]       # the handle of a saw and the hole in it
HOLD = [(-.065, -.035), (-.03, -.04), (-.02, -.01), (-.03, .03), (-.06, .035), (-.072, .0)]


def _handsaw(m, x, y, z):
    """A handsaw lying flat, its teeth to -y."""
    with m.at(x, y, z, turn=-9):
        m.quads("chrome", [[(-.27, -.06, .008), (.27, -.03, .002), (.27, .02, .002), (-.27, .06, .008)]], tint="#a7abab")
        with m.at(-.28, 0, .02, tip=-90):
            plate(m, "varnish", [(a, -b) for a, b in GRIP[::-1]], .02, holes=[[(a, -b) for a, b in HOLD[::-1]]], limit=30, tint="tan")


def lumber(m, x=0., y=0., z=0., turn=0., rows=(4, 4, 3), long=2.6, blocks=True, tint=PINE, stuff="paint"):
    """Boards stacked along x for a job, each row a little askew, on two blocks out of the wet. 12 triangles a board; rows: how many lie in each from below.
    stuff="dock", tint=None are old ones that somebody saved."""
    foot = .14 * blocks
    with m.at(x, y, z, turn=turn):
        for s in (-.31, .31) if blocks else ():
            box(m, "cinder", (s * long - .1, -.3, 0), (s * long + .1, .3, foot), bevel=0, hide="b")
        for row, count in enumerate(rows):
            for k in range(count):
                at, slip, high = (k - (count - 1) / 2) * .15 + m.rnd(-.01, .01), m.rnd(-.12, .12), foot + .021 + .042 * row + .0015 * (k % 2)
                beam(m, stuff, (slip - long / 2, at, high), (slip + long / 2, at + m.rnd(-.015, .015), high), .138, .038, bevel=0, cut=9., tint=tint, vary=.09)


def potting_bench(m, x=0., y=0., z=0., turn=0., long=1.7, pots=("geranium", "aloe", "croton", "fern"), spare=5):
    """Old boards on legs at the height of a hand, .5 deep, with plants in pots on top and spare empty pots on the shelf below. 140 triangles, and 100 to 180 a plant
    and 90 a pot; see gardens.POTTED for the plants."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            for d in (-.2, .2):
                beam(m, "dock", (s * (long / 2 - .12), d, 0), (s * (long / 2 - .12), d, .845), .07, .07, bevel=0, cut=9., vary=.06)
        for high, wide in ((.86, .5), (.3, .46)):
            for k in range(4):
                beam(m, "dock", (-long / 2, (k - 1.5) * wide / 4, high), (long / 2, (k - 1.5) * wide / 4, high), wide / 4 - .006, .03, bevel=0, cut=9., vary=.08)
        for k, kind in enumerate(pots):
            with m.at((k + .5) / len(pots) * long - long / 2, m.rnd(-.1, .06), .8755):
                gardens.potted(m, kind, wide=.26, high=.22, plain=True)
        places = max(spare - spare // 4, 1)                                                 # every fourth is put into another
        for k in range(spare):
            with m.at(-long / 2 + .28 + k % places * (long - .56) / max(places - 1, 1), m.rnd(-.02, .02), .3155 + .1 * (k // places)):
                gardens.pot(m, "clay", wide=.2, high=.2, plain=True)


def wreckage(m, x=0., y=0., z=0., turn=0., wide=2., n=14, tints=("sky", "white", "sky", None), tin=2):
    """What came off a house in the storm, thrown in a heap to be burnt: old boards, some still painted, and bent sheets of roof. 260 triangles."""
    with m.at(x, y, z, turn=turn):
        for k in range(n):
            a, share, paint = k * 2.4 + m.rnd(-.4, .4), k / n, m.pick(tints)
            half = m.rnd(.3, .5) * wide * (1 - .3 * share)
            mid, slope = np.array([m.rnd(-.16, .16) * wide, m.rnd(-.12, .12) * wide, .03 + .42 * share * wide * .35]), m.rnd(-.2, .2) * share
            way = np.array([math.cos(a), math.sin(a), slope]) * half
            beam(m, "paint" if paint else "bare", mid - way, mid + way, m.rnd(.09, .15), .022, up=(m.rnd(-.25, .25) * share, m.rnd(-.25, .25) * share, 1), bevel=0, cut=9., tint=paint or "grey", vary=.1)
        for k in range(tin):
            u, v = np.meshgrid(np.linspace(-.5, .5, 13), np.linspace(-.3, .3, 3))
            net = np.stack([u * wide * .6, v, .022 * (np.arange(13) % 2) + .3 * np.abs(u) ** 1.6 + .05 * v], -1)
            with m.at(m.rnd(-.15, .15) * wide, m.rnd(-.15, .15) * wide, .16 * wide + .07 * k, turn=25 + 70 * k, tip=m.rnd(-14, 14), lean=m.rnd(-10, 10)):
                m.quads(("rustsheet", "tin")[k % 2], np.stack([net[:-1, :-1], net[:-1, 1:], net[1:, 1:], net[1:, :-1]], 2).reshape(-1, 4, 3), tint=(None, "#a4a6a3")[k % 2])


def oars(m, x=0., z=2.4, long=1.9, tilt=24., tint=PINE, blade="white", tip="red"):
    """A pair of oars crossed on a wall, in its own frame, blades up, their ends dipped in a second paint; x, z is where they cross. 160 triangles."""
    for s in (-1, 1):
        with m.at(x, -.045 - .024 * s, z, lean=s * tilt):
            rod(m, "gloss", (0, 0, -long * .55), (0, 0, long * .22), .02, 6, tint=tint), rod(m, "rubber", (0, 0, -long * .2), (0, 0, -long * .08), .025, 6, tint="umber")
            for lo, hi, half, paint in ((long * .18, long * .36, (.022, .07), blade), (long * .36, long * .45, (.07, .062), tip)):
                plate(m, "gloss", [(-half[0], lo), (half[0], lo), (half[1], hi), (-half[1], hi)], .016, y=-.008, tint=paint)
    for s in (-1, 1):
        rod(m, "varnish", (x + s * .09, .002, z - .16), (x + s * .09, -.1, z - .145), .012, 5, tint="tan")


# what gives light and talks ----------------------------------------------------------------------------------------

def battery(m, x=0., y=0., z=0., turn=0., tint="#b3372c", clips=False):
    """A car battery, as it lights a house or starts a pump; clips=True with its two cables. 120 triangles, the cables 80 more."""
    with m.at(x, y, z, turn):
        box(m, "plastic", (-.12, -.085, 0), (.12, .085, .16), .006, hide="b", tint="#23262a"), box(m, "plastic", (-.125, -.09, .16), (.125, .09, .19), .004, tint=tint)
        for s in (-1, 1):
            lathe(m, "steel", [(.012, 0), (.01, .025), (0, .025)], s * .085, .04, .19, 6, limit=60)
            if clips:
                tube(m, "plastic", [(s * .085, .04, .215), (s * .1, .14, .2), (s * .13, .2, .02), (s * .1 + .05, .34, .006), (s * .16 + .05, .5, .006)], .006, 4, tint="#d23b2c" if s > 0 else "black")
        m.quads("smooth", [[(.08, .0865, .03), (-.08, .0865, .03), (-.08, .0865, .13), (.08, .0865, .13)]], tint=tint)


def phone(m, x=0., y=0., z=0., turn=0., tint="black", on=None, tip=0., cracked=False):
    """A telephone lying on its back, its foot to -y; on is what its screen shows, a paint that glows; tip leans it on
    something. 14 triangles."""
    with m.at(x, y, z + lifted(tip, (.075, 0), (.075, .01)), turn, tip):
        box(m, "gloss", (-.036, -.075, 0), (.036, .075, .01), bevel=0, tint=tint)
        m.quads("led" if on else "gloss", [[(-.031, -.066, .0115), (.031, -.066, .0115), (.031, .066, .0115), (-.031, .066, .0115)]], tint=on or "#10161c")
        for a, b, c, d in ((-.03, .02, .02, .05), (-.01, -.05, .02, .03), (.02, -.06, 0, .02)) if cracked else ():
            m.quads("smooth", [[(a, b, .0125), (a + .002, b, .0125), (c + .002, d, .0125), (c, d, .0125)]], tint="silver")


def flashlight(m, x=0., y=0., z=0., turn=0., tint="red"):
    """An electric torch lying on its side. 80 triangles."""
    with m.at(x, y, z + .03, turn, lean=90):
        lathe(m, "gloss", [(0, -.1), (.018, -.095), (.018, .03), (.03, .05), (.03, .085), (.024, .085)], seg=8, limit=40, tint=tint), lathe(m, "chrome", [(.024, .085), (0, .07)], seg=8)
