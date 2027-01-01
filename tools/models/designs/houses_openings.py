"""What goes over and round the openings of the clapboard houses: hoods, awnings, what is nailed over a broken window, a bay, and the lamps by the doors.

The first few are for a window's extra: function(m, window), called in that window's own frame.
"""
import math

import numpy as np

from parts import windows
from shop.solids import beam, box, lathe, rod, tube

from .houses_light import bracket, corner, leaf
from .houses_roofs import put_up
from .houses_shell import FOOT, lapped


def eyebrow(m, u):
    """A little roof of three lapped boards on two brackets, which keeps the rain off a window that stands open."""
    half, top, fall = u.w / 2 + .28, u.h + .46, .5
    for k in range(3):
        y, z = -.08 - .155 * k, top - (.08 + .155 * k) * fall - .01 * k
        beam(m, "paint", (-half, y, z), (half, y, z), .2, .028, up=(0, -fall, 1), bevel=0, cut=3, tint=u.shade, vary=.06)
    for s in (-1, 1):
        beam(m, "gloss", (s * (half - .03), 0, top - .085), (s * (half - .03), -.49, top - .085 - .49 * fall), .035, .1, bevel=0, tint=u.trim)          # what the boards are nailed to
        bracket(m, s * (half - .12), -.01, top - .09, (0, -1, 0), .36, "scroll", u.trim)
    beam(m, "gloss", (-half + .02, -.012, top - .06), (half - .02, -.012, top - .06), .03, .09, up=(0, 0, 1), bevel=0, cut=3, tint=u.trim)


def awned(m, u):
    """An awning of striped canvas."""
    windows.awning(m, u.w + .34, .72, .46, u.shade, "white", .2, .12, 0., z=u.h + .2, y=-.01)


def slab_over(m, u):
    """A thin slab of concrete cast over a window of a block house, its edge painted."""
    half, z = u.w / 2 + .2, u.h + .17
    box(m, "stucco", (-half, -.42, z), (half, .0, z + .09), bevel=.006, hide="f", tint="white")
    box(m, "stucco", (-half - .004, -.425, z + .02), (half + .004, -.41, z + .07), bevel=0, hide="f", tint=u.shade)


def one_left(m, u):
    """One of its shutters is gone; the other hangs by the lower hinge."""
    with m.at(u.w / 2 + u.wide + .05, -.05, .02, turn=-5, lean=8):
        leaf(m, u.w / 2 + .01, u.h - .02, u.shade, u.pitch * 1.2, False)
    for z in (.3, u.h - .3):
        box(m, "iron", (-u.w / 2 - u.wide + .01, -.055, z - .03), (-u.w / 2 - u.wide + .05, -.03, z + .03), bevel=0, hide="f", tint="rust")


def nailed_up(m, u):
    """Boards nailed across a window for the last storm but one, or because the glass has gone."""
    half, z, y = u.w / 2 + .09, .06, -.06
    while z < u.h - .05:
        wide, y = m.rnd(.13, .2), -.064 if y == -.06 else -.06
        beam(m, "bare", (-half - m.rnd(0, .07), y, z + wide / 2 + m.rnd(-.02, .02)), (half + m.rnd(0, .07), y, z + wide / 2 + m.rnd(-.03, .03)), wide - .012, .022, up=(0, -1, 0), bevel=0, cut=2,
             vary=.16)
        z += wide + (.1 if m.chance(.15) else 0)


def tin_over(m, u):
    """A sheet of old roofing screwed over a window that nobody looks out of any more, and the lath that holds it."""
    half, high = u.w / 2 + .17, u.h + .2
    xs = np.linspace(-half, half, 41)
    wave = -.074 + .015 * np.cos((xs + half) / (2 * half) * round(2 * half / .132) * 2 * math.pi)
    lean = m.rnd(-.03, .03)
    m.grid("seam", [[(x, y, z + x * lean) for x, y in zip(xs, wave)] for z in (-.13, high)], tint="#a8aaa2", vary=.04)
    back = wave + .003 * (abs(xs) < half - .001)                     # front and back meet at the sheet's two edges
    m.grid("seam", [[(x, y, z + x * lean) for x, y in zip(xs[::-1], back[::-1])] for z in (-.13, high)], tint="#77746c", vary=.04)
    for z in (.16, high - .22):
        beam(m, "bare", (-half - .03, -.097, z), (half + .03, -.097, z + m.rnd(-.03, .03)), .06, .022, up=(0, -1, 0), bevel=0, cut=3, vary=.1)


def ghosts(tint, rise):
    """For a window whose shutters are down for painting: the old colour they kept from the sun, on the boards at either side. rise is a board's height."""
    def draw(m, u):
        foot, wide = FOOT - m.moved[2], u.w / 2 + .01
        for s in (-1, 1):
            x0, x1 = sorted((s * (u.w / 2 + u.wide), s * (u.w / 2 + u.wide + wide)))
            low = foot + rise * math.floor(-foot / rise)
            while low < u.h:
                a, b = max(low, .012), min(low + rise, u.h - .008)
                ya, yb = (-.024 + .016 * (z - low) / rise for z in (a, b))
                if b > a:
                    m.quads("paint", [[(x0, ya, a), (x1, ya, a), (x1, yb, b), (x0, yb, b)]], tint=tint, vary=.05)
                low += rise
    return draw


def bay(m, look, style, x, wide=2.3, out=.56, foot=1.02, top=3.02):
    """A bay of windows on two brackets under a roof of its own, in the wall's own frame, its middle at x: somewhere to sit sideways with one's feet up.
    Give the wall its place as something gone, see behind."""
    half, sill, high = wide / 2, foot + .6, top - foot - .82
    big, slim = look.far(wide - .5, high, panes=(4, 1), wide=.09), look.far(out - .2, high, panes=(1, 1), wide=.08)
    with m.at(x):
        for a, b, u, tops in (((-half, 0), (-half, -out), slim, (.25, 0)), ((-half, -out), (half, -out), big, (0, 0)), ((half, -out), (half, 0), slim, (0, .25))):
            long = math.dist(a, b)
            with m.along(a, b):
                lapped(m, [(0, foot), (long, foot), (long, top + .03 + tops[1]), (0, top + .03 + tops[0])], [u.hole(long / 2, sill)], look.body, look.rise, look.age * .7)
                with m.at(long / 2, 0, sill):
                    u.draw(m)
                beam(m, "gloss", (-.03, -.02, foot - .02), (long + .03, -.02, foot - .02), .05, .14, bevel=.005, cut=3, tint=look.trim)
                for at, side in ((0, 1), (long, -1)) if u is big else ():
                    corner(m, at, foot, top, side, look.trim, .2, .085)
        m.quads("paint", [[(-half, 0, foot), (half, 0, foot), (half, -out, foot), (-half, -out, foot)]], tint=look.trim)
        for s in (-1, 1):
            bracket(m, s * (half - .3), 0, foot - .03, (0, -1, 0), .46, "scroll", look.trim)
        e, low, up = half + .17, (-out - .2, top + .02), (0, top + .36)
        put_up(m, style, [[(-e, *low), (e, *low), (e, *up), (-e, *up)]], rakes=[((s * e, *low), (s * e, *up), (s, 0)) for s in (1, -1)], high=.1)


def behind(x, wide=2.3, foot=1.02, top=3.02):
    """The part of a wall that a bay hides."""
    return x - wide / 2 + .05, foot + .05, x + wide / 2 - .05, top


# lamps ---------------------------------------------------------------------------------------------------------
# What they have of the stuff "lamp" is what lights the porch at night, so a house needs one or two.

def lantern(m, x, z, tint="black", size=1.):
    """An iron lantern on an arm beside a front door, in the wall's own frame: 100 triangles."""
    with m.at(x, 0, z, size=size):
        box(m, "iron", (-.045, -.02, -.13), (.045, 0, .13), bevel=0, hide="f", tint=tint)
        tube(m, "iron", [(0, -.01, .07), (0, -.07, .15), (0, -.14, .15), (0, -.15, .1)], .009, 4, end="none", tint=tint)
        for stuff, shape in (("iron", [(.064, .004), (.088, 0), (.06, .045), (.018, .07), (0, .11)]), ("lamp", [(.045, -.17), (.066, .002)]), ("iron", [(0, -.205), (.05, -.19), (.054, -.168)])):
            lathe(m, stuff, shape, 0, -.15, 0, 6, limit=20, first=30, tint=None if stuff == "lamp" else tint)


def barn_lamp(m, x, z, reach=.46, tint="bottle", r=.17):
    """An enamel shade on a bent pipe, over a door or a sign, in the wall's own frame: 190 triangles."""
    with m.at(x, 0, z):
        rod(m, "steel", (0, 0, 0), (0, -.02, 0), .05, 8, tint=tint)
        tube(m, "steel", [(0, -.01, 0), (0, -.08, .17), (0, -.25, .25), (0, -reach + .05, .2), (0, -reach, .09)], .012, 5, end="none", tint=tint)
        lathe(m, "steel", [(r, -.07), (r * .93, -.03), (r * .36, .045), (.035, .09), (0, .1)], 0, -reach, 0, 10, limit=50, tint=tint)
        lathe(m, "steel", [(r * .3, .035), (r * .9, -.035), (r, -.07)], 0, -reach, 0, 10, limit=50, tint="white")
        lathe(m, "lamp", [(0, -.06), (.055, -.035), (.06, .02)], 0, -reach, 0, 8, limit=80)


def globe(m, x, y, z, drop=.35, r=.085, tint="white"):
    """A ball of milk glass hanging from a porch ceiling at z: 90 triangles."""
    with m.at(x, y, z):
        rod(m, "steel", (0, 0, -drop), (0, 0, 0), .008, 5, end="none", tint=tint), lathe(m, "steel", [(0, -.03), (.04, -.03), (.055, 0)], seg=8, limit=50, tint=tint)
        lathe(m, "steel", [(.055, -drop - .02), (.05, -drop + .02), (0, -drop + .035)], seg=8, limit=50, tint=tint)
        lathe(m, "lamp", [(0, -drop - 2 * r), (r * .72, -drop - 1.72 * r), (r, -drop - r), (r * .8, -drop - .42 * r), (.045, -drop - .01)], seg=10, limit=80)


def bare_bulb(m, x, y, z, drop=.3, r=.045):
    """A bulb on its wire, which is all the light some porches have."""
    with m.at(x, y, z):
        rod(m, "rubber", (0, 0, -drop), (0, 0, 0), .005, 4, end="none", tint="black"), lathe(m, "plastic", [(.02, -drop - .07), (.022, -drop), (0, -drop + .01)], seg=6, limit=60, tint="black")
        lathe(m, "lamp", [(0, -drop - .07 - 2.3 * r), (r, -drop - .07 - 1.3 * r), (r * .4, -drop - .07)], seg=8, limit=100)
