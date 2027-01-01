"""Small things that tell who lives in a villa or drinks at a club: a name on a board, tins behind a newlyweds' boat, a telescope, a table for cleaning fish,
loudspeakers, a garland, a toilet with flowers in it.

Things on walls are in the wall's frame (out is -y); things that stand look to +y unless they say otherwise.
"""
import math

import numpy as np

from parts import fittings, gardens
from shop import letters
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import rounded
from shop.solids import beam, box, lathe, plate, rod, tube


def nameplate(m, text, w=.8, h=.26, x=0., z=1.7, y=-.03, tint="teal", ink="white", font="script", trim=None, cords=0., both=False, stuff="gloss"):
    """A board with a painted name, its middle at x, z. cords hangs it by two ropes that long; both paints its back as well. About 50 triangles a letter."""
    words = letters.lay(text, font, fit=(w * .84, h * .64))
    far = .02 if both else .01                                              # how far back it reaches: as far as in front if its back is seen too
    with m.at(x, y, z):
        if trim:
            plate(m, stuff, rounded(w + .05, h + .05, .06, 2), .024, y=-.012, back=True, tint=trim)
        plate(m, stuff, rounded(w, h, .045, 2), .02 + far, y=-.02, back=both or not trim, tint=tint)
        for turn in (0, 180) if both else (0,):
            with m.at(turn=turn):
                letters.flat(m, "paint", [(ink, words)], -.0235)
        for s in (-1, 1) if cords else ():
            rod(m, "rope", (s * w * .36, 0, h / 2 - .02), (s * w * .36, 0, h / 2 + cords), .008, 5, end="none", tint="cream")


def tins(m, a, n=5, long=.55, tint="silver"):
    """Empty tins on cords, as they are tied behind the newlyweds. They hang from a."""
    a = np.asarray(a, float)
    for k in range(n):
        way, drop = (k - (n - 1) / 2) * .11, long * m.rnd(.6, 1.)
        b = a + (way, -.03 * (k % 2), -drop)
        rod(m, "rope", a + (way * .15, 0, 0), b, .004, 4, end="none", tint="cream")
        with m.at(*b, turn=m.rnd(0, 180), tip=m.rnd(-25, 25)):
            lathe(m, "chrome", [(0, -.11), (.036, -.11), (.036, 0), (0, 0)], seg=8, limit=50, tint=m.pick((tint, "gold", "coral", "aqua")))


def garland(m, a, b, sag=.25, gap=.085, paints=("magenta", "white", "coral"), r=.045, leaf="green"):
    """Flowers threaded on a cord between two points, as they are hung over a door. 20 triangles a flower."""
    for k, p in enumerate(fittings.spaced(fittings.hang(a, b, sag, 9), gap)):
        with m.at(*p, turn=m.rnd(-40, 40), tip=m.rnd(-25, 40), lean=m.rnd(0, 90)):
            flower(m, r * m.rnd(.8, 1.2), leaf if k % 4 == 3 else paints[k % len(paints)])


def flower(m, r, tint):
    """Five petals looking to -y, seen from both sides."""
    a = np.arange(10) * math.pi / 5
    far = np.where(np.arange(10) % 2 == 0, r, r * .55)
    ring = np.column_stack([far * np.cos(a), np.where(np.arange(10) % 2 == 0, -.03, -.012), far * np.sin(a)])
    fan = np.array([(0, 1 + j, 1 + (j + 1) % 10) for j in range(10)])
    for side in (1, -1):
        m.put("paint", np.concatenate([[(0, .01, 0)], ring]), fan[:, ::side], np.repeat([(0, -1. * side, 0)], 11, 0), tint=tint, vary=.1)


def suitcase(m, x, y, z, turn=0., w=.46, h=.66, d=.26, tint="teal", out=0.):
    """A hard case on wheels, its ribs, its two handles; out is how far the long one is pulled up. 190 triangles."""
    with m.at(x, y, z, turn):
        box(m, "plastic", (-w / 2, -d / 2, .05), (w / 2, d / 2, .05 + h), bevel=.03, tint=tint)
        for s in (-1, 1):
            for k in (-.3, 0, .3):
                y0, y1 = sorted((s * (d / 2 - .002), s * (d / 2 + .009)))
                box(m, "plastic", (k * w - .022, y0, .1), (k * w + .022, y1, h), bevel=0, hide="f" if s < 0 else "k", tint=tint)
        for sx in (-1, 1):
            for sy in (-1, 1):
                with m.at(sx * (w / 2 - .06), sy * (d / 2 - .05), .028, lean=90):
                    lathe(m, "plastic", [(0, -.014), (.028, -.014), (.028, .014), (0, .014)], seg=6, limit=50, tint="charcoal")
        top = .05 + h
        tube(m, "plastic", [(-.07, 0, top - .01), (-.06, 0, top + .035), (.06, 0, top + .035), (.07, 0, top - .01)], .011, 4, tint="charcoal")
        if out:
            tube(m, "plastic", [(-.1, d / 2 - .04, top - .01), (-.1, d / 2 - .04, top + out), (.1, d / 2 - .04, top + out), (.1, d / 2 - .04, top - .01)], .01, 4, tint="charcoal")


# birds ---------------------------------------------------------------------------------------------------------------

# for a man who fishes and looks at the stars -------------------------------------------------------------------------

def telescope(m, x=0., y=0., z=0., turn=0., up=24., tint="white"):
    """A short telescope on a wooden tripod, looking to +y and up. 230 triangles."""
    with m.at(x, y, z, turn):
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            rod(m, "varnish", (.42 * c, .42 * s, 0), (.05 * c, .05 * s, 1.12), .018, 6, tint="tan")
        lathe(m, "iron", [(0, 1.08), (.06, 1.08), (.06, 1.14), (.03, 1.16), (.03, 1.24), (0, 1.24)], seg=9, limit=50, tint="black")
        with m.at(0, 0, 1.28, tip=-90 + up):
            lathe(m, "gloss", [(.0, -.42), (.045, -.42), (.045, -.3), (.065, -.28), (.065, .42), (.082, .43), (.082, .6), (.07, .6), (.06, .5), (0, .5)], seg=12, limit=45, tint=tint)
            rod(m, "iron", (0, .0, -.42), (0, .09, -.47), .016, 6, tint="black")


def fish_table(m, x=0., y=0., z=0., turn=0., w=1.15, tint="white", fish=2):
    """A bench for cleaning fish with a raised edge, a board, a knife, a hose tap and what was caught. The man stands on its +y side. 400 triangles."""
    with m.at(x, y, z, turn):
        for sx in (-1, 1):
            for sy in (-.2, .2):
                beam(m, "gloss", (sx * (w / 2 - .06), sy, 0), (sx * (w / 2 - .06), sy, .86), .07, .07, up=(0, 1, 0), bevel=.005, tint=tint)
        box(m, "gloss", (-w / 2, -.3, .84), (w / 2, .28, .89), bevel=.006, tint=tint)
        box(m, "gloss", (-w / 2, -.32, .84), (w / 2, -.29, 1.02), bevel=.004, hide="b", tint=tint)
        box(m, "plastic", (-.3, -.2, .89), (.28, .16, .915), bevel=.006, hide="b", tint="aqua")
        for k in range(fish):
            caught(m, -.12 + .24 * k, -.02 + .03 * k, .93, 80 + 14 * k, .46, m.pick(("#9fb4b8", "#b9a07e", "#c8786a")))
        box(m, "steel", (.34, -.04, .892), (.52, -.015, .9), bevel=0, hide="b", tint="silver")
        box(m, "varnish", (.52, -.05, .89), (.63, -.008, .912), bevel=.004, hide="b", tint="brown")
        pail(m, -.42, .0, 0, "white")


def caught(m, x, y, z, turn=0., long=.5, tint="silver"):
    """A fish lying on its side. 90 triangles."""
    with m.at(x, y, z, turn):
        s = np.linspace(0, 1, 7)
        half = np.array([.02, .1, .135, .13, .09, .035, .03]) * long
        rows = []
        for side, lift in ((-1, 0), (-.6, .7), (0, 1.), (.6, .7), (1, 0)):
            rows.append(np.column_stack([(s - .5) * long, side * half, lift * half * .42 - .01]))
        pale = np.array([(1.15, 1.15, 1.1), (1.05, 1.05, 1.02), (.95, .95, .95), (.72, .74, .76), (.55, .58, .62)])
        m.grid("gloss", np.stack(rows), tint=np.repeat((light(tint) * pale)[:, None], 7, 1).reshape(-1, 3).clip(0, 1))
        tail = [(.5 * long, -.01), (.66 * long, -.13 * long), (.62 * long, 0), (.66 * long, .13 * long), (.5 * long, .01)]
        with m.at(0, 0, .004, tip=-90):
            plate(m, "gloss", [(a, b) for a, b in tail], .008, y=-.004, tint=tint)


def speaker(m, x=0., y=0., z=0., turn=0., w=.5, h=.9, tint="charcoal", cone="grey", ring=None):
    """A loudspeaker box looking to +y: a big cone, a small one, a handle on each side. 260 triangles."""
    with m.at(x, y, z, turn + 180):
        box(m, "gloss", (-w / 2, -.22, 0), (w / 2, .22, h), bevel=.012, tint=tint)
        for zc, r in ((h * .34, min(w, h * .6) * .42), (h * .78, w * .2)):
            with m.at(0, -.222, zc, tip=90):
                lathe(m, "gloss", [(r * 1.08, 0), (r * 1.06, .03), (r * .94, .032)], seg=16, limit=50, tint=ring or "black")
                lathe(m, "plastic", [(r * .94, .032), (r * .4, .004), (r * .34, .016), (0, .024)], seg=16, limit=50, tint=cone)          # all of it before the box, whose front is whole


def beach_ball(m, x=0., y=0., z=0., r=.2, paints=("coral", "white", "aqua", "white", "yellow", "white")):
    """A ball of coloured gores lying at z, turned any way. 100 triangles."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    with m.at(x, y, z + r, m.rnd(0, 360), m.rnd(20, 70)):
        for k, paint in enumerate(paints):
            lathe(m, "plastic", [(r * math.cos(t) + 1e-3, r * math.sin(t)) for t in a], seg=2, limit=90, first=k * 360 / len(paints), sweep=360 / len(paints), tint=paint)


def pail(m, x=0., y=0., z=0., tint="coral", turn=0.):
    """A child's bucket with its spade beside it. 110 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, "plastic", [(.0, .0), (.075, 0), (.1, .188), (.107, .2), (.098, .2), (.0, .12)], seg=10, limit=50, tint=tint)
        fittings.hoop(m, (0, 0, .2), (0, .5, 1), .1, .004, "plastic", 10, "white")
        rod(m, "plastic", (.22, -.1, .02), (.2, .14, .02), .012, 5, tint="yellow")
        box(m, "plastic", (.18, -.22, .005), (.27, -.09, .02), bevel=.004, hide="b", tint="yellow")


def trestle(m, x=0., y=0., z=0., turn=0., long=1.7, stuff="bare", tint=None, seat=None):
    """A table with a bench on either side, its length along x. 330 triangles."""
    with m.at(x, y, z, turn):
        look = dict(bevel=0, tint=tint, vary=.08)
        for k in range(5):
            beam(m, stuff, (-long / 2, -.32 + .16 * k, .74), (long / 2, -.32 + .16 * k, .74), .15, .035, **look)
        for s in (-1, 1):
            for k in (.55, .7):
                beam(m, stuff, (-long / 2, s * k, .44), (long / 2, s * k, .44), .14, .035, **dict(look, tint=seat or tint))
            e = s * (long / 2 - .25)
            beam(m, stuff, (e, -.78, .4), (e, .78, .4), .05, .08, **look)
            beam(m, stuff, (e, -.33, .7), (e, .33, .7), .05, .07, **look)
            for t in (-1, 1):
                beam(m, stuff, (e, t * .62, 0), (e, t * .24, .7), .07, .05, up=(1, 0, 0), **look)


def wellies(m, x=0., y=0., z=0., turn=0., tint="bottle"):
    """A pair of rubber boots, their toes to +y. 130 triangles."""
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            with m.at(s * .07, .03 * s, 0, turn=s * 6):
                tube(m, "plastic", [(0, .17, .045), (0, .06, .055), (0, 0, .09), (0, -.01, .2), (0, -.01, .33)], np.array([.03, .048, .055, .052, .062]), 7, end="flat", tint=tint)


def hooks(m, spots, out=.05, tint="brass"):
    """Little hooks on a wall at (x, z)."""
    for x, z in spots:
        rod(m, "brass", (x, 0, z), (x, -out, z + .01), .006, 5, tint=tint)


def turned(a, b):
    """The heading in degrees from a to b on the ground, for things that look to +y."""
    way = unit(np.subtract(b, a)[:2])
    return math.degrees(math.atan2(-way[0], way[1]))


def planted_wc(m, x, y, z, turn=0.):
    """A hotel's toilet put out on the deck, its bowl full of earth and geraniums. It stands with its back to a wall and looks to +y. 1,000 triangles."""
    rows = [(.15, .115, 0, .0), (.135, .1, .03, 0), (.125, .09, .17, .01), (.2, .155, .3, .05), (.24, .185, .385, .06), (.24, .185, .405, .06), (.2, .145, .405, .06), (.19, .135, .33, .06)]
    a = np.linspace(0, 2 * math.pi, 17)
    with m.at(x, y, z, turn):
        m.grid("gelcoat", [np.column_stack([wide * np.cos(a), ahead + long * np.sin(a), np.full(17, high)]) for long, wide, high, ahead in rows], tint="white")
        lathe(m, "soil", [(.17, .345), (.1, .37), (0, .375)], 0, .06, 0, 10, limit=180)
        box(m, "gelcoat", (-.1, -.2, .2), (.1, -.1, .39), bevel=.02, hide="t", tint="white")
        box(m, "gelcoat", (-.19, -.33, .38), (.19, -.165, .73), bevel=.02, tint="white"), box(m, "gelcoat", (-.2, -.34, .732), (.2, -.155, .765), bevel=.01, tint="white")
        rod(m, "chrome", (-.13, -.16, .66), (-.13, -.13, .66), .012, 6), rod(m, "chrome", (-.13, -.135, .66), (-.05, -.13, .65), .007, 5)
        gardens.tuft(m, "geranium", [(-.05, .0, .36), (.06, .1, .36), (-.03, .17, .36)], .4, 4, .55, heads=True)
