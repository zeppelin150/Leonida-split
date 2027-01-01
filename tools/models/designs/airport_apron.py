"""The little train that brings the bags: a tug and two carts, parked on the apron where the belts come out. Everything stands on the ground, x along the train."""
import math

from parts.resort import suitcase
from shop.solids import beam, box, lathe, rod

from .airport_plan import CORAL, SUN, TEAL

GREY, CASES = "#5d6867", ("#2f3234", "#35506b", "#6d3630", "#54544f", "#8a7453", "#23262a")


def train(m):
    tug(m, 0)
    for k in range(2):
        cart(m, 3.25 + k * 3.05, (5, 3)[k])


def wheel(m, x, y, r, wide):
    """Its axle lies across, and only the outer side has a hub to look at."""
    s = 1 if y > 0 else -1
    with m.at(x, y, r, tip=-90 * s):
        lathe(m, "rubber", [(0, -wide / 2), (r * .9, -wide / 2), (r, -wide * .3), (r, wide * .3), (r * .9, wide / 2), (r * .55, wide / 2)], seg=14, limit=40, tint="#333435")
        lathe(m, "gloss", [(r * .55, wide / 2), (r * .5, wide * .3), (r * .15, wide * .3), (r * .12, wide * .5), (0, wide * .5)], seg=12, limit=40, tint="#d9d5c8")


def tug(m, x):
    """A low yellow tractor, its iron nose to -x, a seat, a wheel, a lamp that turns."""
    with m.at(x):
        box(m, "gloss", (-1.25, -.62, .3), (1.15, .62, .68), bevel=.05, cut=1, tint=SUN)
        box(m, "gloss", (-1.2, -.5, .68), (-.35, .5, .98), bevel=.07, tint=SUN)
        box(m, "steel", (-1.36, -.66, .22), (-1.24, .66, .56), bevel=.02, tint=GREY)
        box(m, "gloss", (.55, -.6, .68), (1.15, .6, .84), bevel=.03, tint=SUN)
        box(m, "rubber", (.2, -.35, .7), (.7, .35, .86), bevel=.05, tint="#2f3233"), box(m, "rubber", (.62, -.35, .86), (.74, .35, 1.25), bevel=.04, tint="#2f3233")
        rod(m, "steel", (-.36, 0, .95), (-.14, 0, 1.16), .025, 6, tint=GREY)
        with m.at(-.13, 0, 1.17, tip=0, lean=-42):
            for k in range(10):
                a, b = math.pi / 5 * k, math.pi / 5 * (k + 1)
                rod(m, "rubber", (.2 * math.cos(a), .2 * math.sin(a), 0), (.2 * math.cos(b), .2 * math.sin(b), 0), .016, 5, end="none", tint="#2f3233")
            beam(m, "steel", (-.2, 0, 0), (.2, 0, 0), .03, .015, bevel=0, tint=GREY), beam(m, "steel", (0, -.2, 0), (0, .2, 0), .03, .015, bevel=0, tint=GREY)
        for s in (-1, 1):
            wheel(m, -.8, s * .58, .24, .18), wheel(m, .72, s * .6, .3, .2)
            box(m, "led", (-1.215, s * .36 - .07, .78), (-1.195, s * .36 + .07, .88), bevel=0, tint="#f3ead0")
        rod(m, "steel", (1.0, .5, .84), (1.0, .5, 1.5), .02, 6, tint=GREY), lathe(m, "gloss", [(.06, 1.5), (.065, 1.6), (.02, 1.64)], 1.0, .5, seg=8, tint="#d8832a")


def cart(m, x, load):
    """A cart with a roof on four posts, a curtain rolled up, and cases thrown in."""
    with m.at(x):
        box(m, "steel", (-1.2, -.72, .42), (1.2, .72, .54), bevel=.015, cut=1.3, tint=GREY)
        box(m, "seam", (-1.28, -.8, 1.78), (1.28, .8, 1.84), bevel=.015, cut=1.3, tint=TEAL)
        for s in (-1, 1):
            for u in (-1.15, 1.15):
                beam(m, "steel", (u, s * .68, .54), (u, s * .68, 1.78), .05, .05, (0, 1, 0), 0, tint="#aeb3ae")
            for u in (-.78, .78):
                wheel(m, u, s * .56, .21, .14)
            rod(m, "canvas", (-1.15, s * .74, 1.7), (1.15, s * .74, 1.7), .06, 7, tint=CORAL)
        for z in (.9, 1.3):
            for u in (-1.15, 1.15):
                beam(m, "steel", (u, -.68, z), (u, .68, z), .03, .04, bevel=0, tint="#aeb3ae")
        rod(m, "steel", (-1.2, 0, .46), (-1.85, 0, .42), .03, 6, tint=GREY)
        for k in range(load):
            with m.at(-.85 + .42 * k, m.rnd(-.15, .15), .55, turn=90 + m.rnd(-14, 14)):
                suitcase(m, 0, 0, 0, tint=CASES[(k + load) % 6], h=m.rnd(.58, .63))
        for k in range(load - 2):
            with m.at(-.5 + .6 * k, .25, 1.36, turn=m.rnd(-12, 12), tip=90):
                suitcase(m, 0, -.1, 0, tint=CASES[(k + 2) % 6], h=.5, d=.2)
