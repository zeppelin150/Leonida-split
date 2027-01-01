"""What stands on a coffee counter in Cayo Hueso: the machine with its levers, cups, guava pastries under glass, tins, the menu. Everything at x, y, z, guests at +y."""
import numpy as np

from parts import signs_more
from shop.solids import beam, box, lathe, rod, tube

from .waterfront import ENDS, words

PRICES = (("CAFECITO", "1"), ("COLADA", "2"), ("CORTADITO", "2"), ("CON LECHE", "3"), ("PASTELITO", "2"))


def lever_machine(m, x, y, z, tint="red", turn=0., name="CONCH"):
    """An espresso machine with two levers; whoever works it stands at -y, and the guests see its boiler and its name. 900 triangles."""
    with m.at(x, y, z, turn=turn):
        for sx in ENDS:
            for sy in ENDS:
                lathe(m, "rubber", [(.026, 0), (.02, .04)], sx * .3, sy * .17, 0, 6)
        box(m, "chrome", (-.37, -.23, .04), (.37, .21, .1), bevel=.012, tint="silver")
        box(m, "gloss", (-.34, -.02, .1), (.34, .19, .34), bevel=.02, hide="b", tint=tint)
        rod(m, "chrome", (-.35, .09, .41), (.35, .09, .41), .115, 14, tint="silver")
        for s in ENDS:
            with m.at(s * .35, .09, .41, lean=90 * s):
                lathe(m, "gloss", [(.11, -.01), (.12, -.01), (.12, .012), (.07, .03), (0, .034)], seg=14, limit=40, tint=tint)
            tube(m, "chrome", [(s * .33, -.02, .3), (s * .36, -.12, .28), (s * .35, -.15, .13)], .008, 5, tint="silver")
            _group(m, s * .15)
        box(m, "iron", (-.3, -.215, .1), (.3, -.06, .106), bevel=0, hide="b", tint="charcoal")
        for k in range(7):
            cup(m, -.27 + k * .09, .1 + m.rnd(-.01, .01), .527, small=True, tip=180)
        for a, b in (((-.34, .2, .54), (.34, .2, .54)), ((-.34, -.01, .54), (.34, -.01, .54))):
            rod(m, "chrome", a, b, .007, 5, tint="silver")
        with m.along((0, .192), (-1, .192)):
            words(m, name, "script", (.42, .12), 0, .22, "cream", -.004)
            with m.at(-.26, 0, .22, tip=90):
                lathe(m, "chrome", [(.035, 0), (.035, .012), (.028, .012), (.028, .01)], seg=10, limit=40, tint="silver"), lathe(m, "gloss", [(.028, .01), (0, .01)], seg=10, tint="white")


def _group(m, x):
    """One of the two taps with its lever up and the filter's handle sticking out."""
    lathe(m, "chrome", [(.03, .18), (.045, .2), (.045, .26), (.03, .29), (.03, .42), (.02, .43), (0, .43)], x, -.1, 0, 10, limit=45, tint="silver")
    lathe(m, "chrome", [(0, .16), (.036, .165), (.036, .19)], x, -.1, 0, 10, limit=45, tint="silver")
    rod(m, "chrome", (x, -.1, .4), (x, -.17, .66), .009, 6, tint="silver"), lathe(m, "gloss", [(0, .64), (.018, .65), (.022, .68), (.012, .72), (0, .722)], x, -.172, 0, 7, limit=60, tint="black")
    rod(m, "gloss", (x, -.12, .175), (x, -.29, .15), .015, 6, tint="black")
    box(m, "chrome", (x - .03, -.06, .2), (x + .03, .0, .27), bevel=0, hide="b", tint="silver")


def cup(m, x, y, z, tint="white", small=False, tip=0., band_=None, handle=True):
    """A coffee cup, small for a cafecito, standing on its foot, or on its head with tip=180."""
    k = .62 if small else 1.
    with m.at(x, y, z + (.085 * k if tip > 90 else 0), tip=tip, turn=m.rnd(0, 360), size=k):
        lathe(m, "gloss", [(.026, 0), (.03, .004), (.046, .05), (.05, .085), (.045, .083), (.03, .03), (0, .026)], seg=9, limit=50, tint=tint)
        if band_:
            lathe(m, "gloss", [(.0455, .046), (.0505, .07)], seg=9, tint=band_)
        if handle:
            tube(m, "gloss", [(.046, 0, .07), (.075, 0, .07), (.078, 0, .04), (.04, 0, .03)], .006, 4, end="none", tint=tint)


def pastry_case(m, x, y, z, wide=.72, tint="white", trim="silver"):
    """Guava pastries and croquettes on two trays under a lid of glass; the guests look in at +y. 900 triangles."""
    with m.at(x, y, z):
        box(m, "varnish", (-wide / 2, -.2, 0), (wide / 2, .2, .035), bevel=.005)
        for s, high in ((-1, 0), (1, .0)):
            box(m, "smooth", (s * wide / 4 - wide * .22, -.17, .035), (s * wide / 4 + wide * .22, .17, .045), bevel=0, hide="b", tint="white")
        for i in range(4):
            for j in range(3):
                _pastelito(m, -wide / 4 + (i - 1.5) * .077, (j - 1) * .1, .046)
        for i in range(4):
            for j in range(4):
                with m.at(wide / 4 + (i - 1.5) * .075, (j - 1.5) * .078, .063, turn=m.rnd(-14, 14), tip=90):
                    lathe(m, "foam", [(0, -.032), (.014, -.028), (.017, 0), (.014, .028), (0, .032)], seg=6, limit=80, tint="#a8642a", vary=.12)
        glass = dict(tint="#dfeae6", fade=.2)
        a, h = wide / 2 - .01, .27
        m.quads("glass", [[(a, .19, .035), (-a, .19, .035), (-a, .15, h), (a, .15, h)], [(a, .15, h), (-a, .15, h), (-a, -.19, h), (a, -.19, h)],
                          [(a, -.19, .035), (a, .19, .035), (a, .15, h), (a, -.19, h)], [(-a, .19, .035), (-a, -.19, .035), (-a, -.19, h), (-a, .15, h)]], **glass)
        for s in ENDS:
            tube(m, "chrome", [(s * a, .19, .035), (s * a, .15, h), (s * a, -.19, h), (s * a, -.19, .035)], .007, 4, tint=trim)
        for p, q in (((.15, h), (.15, h)), ((-.19, h), (-.19, h))):
            rod(m, "chrome", (-a, *p), (a, *q), .007, 4, tint=trim)
        lathe(m, "gloss", [(.008, 0), (.008, .02), (.018, .03), (0, .045)], 0, 0, h, 7, limit=60, tint="red")


def _pastelito(m, x, y, z):
    """A puff of pastry with guava at its seam, a triangle or a round one."""
    with m.at(x, y, z, turn=m.rnd(-10, 10)):
        three = m.chance(.6)
        lathe(m, "foam", [(.036, 0), (.042, .012), (.03, .027), (0, .031)], seg=3 if three else 8, limit=50, first=90, tint="#c98a3c", vary=.1)
        lathe(m, "gloss", [(.0405, .009), (.0405, .014)], seg=3 if three else 8, first=90, tint="#8e2230")


def tins(m, x0, x1, y, z, tints=("red", "gold", "bottle"), r=.055, high=.17):
    """Tins of coffee side by side, a label round each."""
    for k, x in enumerate(np.arange(x0 + r, x1 - r + .001, 2 * r + .012)):
        paint = tints[k % len(tints)]
        lathe(m, "gloss", [(r, 0), (r, high), (r - .006, high + .004), (0, high + .004)], x, y, z, 10, limit=50, tint=paint)
        lathe(m, "gloss", [(r + .001, high * .25), (r + .001, high * .72)], x, y, z, 10, tint="cream")


def menu_boards(m, x, top, w=.95, high=.165, tints=("cream", "green"), inks=("green", "cream"), font="marker", rows=PRICES):
    """What there is and what it costs, a board for each, in a wall's frame."""
    signs_more.plank_menu(m, rows, x, top, w, high, 0., tints, inks, font)
