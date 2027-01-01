"""Sixteen more wide rooms, for shops, places to eat, clinics, workshops and smart houses. They have a page of their own, four across and four down.

parts/rooms.py says what they are called and where each one goes, pictures/stage.py how a set stands.
"""
import math

import numpy as np

from parts import cloth as cloths, furniture, marine_more, props, signs
from parts.rooms import HALLS, chair, cloth, fan, frame, lamp, menu, pendant, row, sheet, shelves, sofa, stool, table, tee
from shop import stuffs
from shop.solids import beam, box, lathe, rod, tube

from .halls_things import (SWEETS, ball, barber_chair, cabinet, cigar_box, clock, fridge, goblet, mirror, painting, pastries, pool_of_light, post, showcase, surfboard,
                           tank, till, trinket, waiting, wetsuit)
from .stage import album, plant, shell, strips
from .tools import save

ALONE = True
WARM = (1., .8, .58)
for thing, light in dict(sea=(.16, .62, .72), foam=(.85, 1.2, 1.2), sky=(.95, 1.25, 1.4), sand=(1.1, .9, .62)).items():
    stuffs.add("set_" + thing, None, gain=1., rough=1., dirt=0., glow=light)          # what one sees through a house that is open at the back
for thing, light in dict(pink=(1.3, .16, .6), blue=(.14, .3, 1.5), aqua=(.06, .95, .95), orange=(1.4, .42, .06), green=(.05, .95, .3)).items():
    stuffs.add("set_" + thing, None, gain=1., rough=.6, dirt=0., glow=light)          # tubes of light, weak enough to keep their colour


# to buy -------------------------------------------------------------------------------------------------------

def grocer(m):
    """Tins to the ceiling, cold drinks in lit cases, fruit in front."""
    shell(m, "butter", "checker", None, 8, 5.5, 2.7, "teal")
    strips(m, (-2.4, 0, 2.4), (1.4, 3., 4.6), 2.68)
    shelves(m, -3.75, -.3, .1, 2.35, 5.1, (("carton",), ("jar", "carton"), ("jar",), ("carton", "jar", "bottle"), ("bottle",)), .35, "ply", "white", seg=10)
    for x, head in ((-.1, "red"), (.92, "royal"), (1.94, "teal"), (2.96, "red")):
        fridge(m, x, 4.75, .96, head)
    shelves(m, -1.5, 1.2, .05, 1.2, 2.7, (("carton",), ("jar", "carton"), ("carton", "bottle")), .5, "gloss", "white", seg=10)
    row(m, -1.4, 1.1, 2.85, 1.22, ("jar",), .22, 12)
    cabinet(m, 1.85, 3.2, 1.7, 1., .5, "teal", "varnish", 3)
    till(m, 2.2, 1.9, 1.)
    row(m, 2.75, 3.15, 1.85, 1., ("jar", "carton"), .25, 12)
    for x, goods in ((-1.95, ("orange", "lime", "red")), (.15, ("yellow", "green", "#c65a2a"))):
        furniture.market_table(m, x, .75, 0, 1.9, .8, 180, goods=goods)
    for x in (-2.9, -2.6, -2.3):
        with m.at(x, 1.6, 2.1):
            rod(m, "plastic", (0, 0, 0), (0, 0, .5), .004, 5)
            for a in np.linspace(0, 2 * np.pi, 9)[:-1]:
                tube(m, "gloss", [(.02 * math.cos(a), .02 * math.sin(a), 0), (.09 * math.cos(a), .09 * math.sin(a), -.08), (.07 * math.cos(a), .07 * math.sin(a), -.2)], .017, 7, tint="yellow", vary=.06)


def pharmacy(m):
    """White shelves of small boxes, a glass counter, a green cross."""
    shell(m, "white", "tiles", "white", 8, 5.2, 2.7)
    strips(m, (-2.4, 0, 2.4), (1.2, 2.7, 4.2), 2.68)
    for x0, x1 in ((-3.7, -1.1), (1.1, 3.7)):
        shelves(m, x0, x1, .3, 2.3, 4.85, (("carton",), ("carton", "jar"), ("jar", "carton"), ("carton",), ("jar",), ("carton",)), .3, "gloss", "white", seg=10)
    for a, b, c, d, y in ((-.16, .16, 1.35, 2.35, 5.02), (-.5, .5, 1.69, 2.01, 5.014)):
        box(m, "set_green", (a, y, c), (b, 5.14, d), bevel=.02)
    box(m, "gloss", (-.68, 5.12, 1.2), (.68, 5.19, 2.5), bevel=.02, tint="white")
    showcase(m, -2.6, 1.2, 3., 1., .5, "white", "gloss", "set_cold", lambda m, x, y, z: row(m, x - .05, x + .05, y, z, ("carton",), .16, 10, 0))
    cabinet(m, 1.25, 2.9, 3., 1., .5, "aqua", "smooth", 3)
    till(m, 1.7, 3.2, 1.)
    row(m, 2.2, 2.85, 3.2, 1., ("jar",), .22, 12)
    lathe(m, "chrome", [(.2, 0), (.2, .02), (.02, .04), (.02, 1.7)], -3.1, 1.5, 0, 18, tint="silver")          # a stand of sunglasses
    for z in np.arange(.75, 1.7, .16):
        for a in np.arange(0, 2 * np.pi, .7):
            with m.at(-3.1, 1.5, z, turn=math.degrees(a)):
                box(m, "plastic", (-.07, -.2, 0), (.07, -.19, .045), bevel=.012, tint=m.pick(("charcoal", "brick", "navy", "mustard")))
    waiting(m, 2.9, 1.5, 2, "seafoam", 205)
    plant(m, 3.5, 2.4, 0, 1.2, pot="white")


def dive(m):
    """Boards against the wall, wetsuits on a rail, air tanks in a row, a diver's flag."""
    shell(m, "#bfe0e2", "varnish", "sand", 8, 5.2, 2.7, "navy")
    strips(m, (-2.2, .6, 2.6), (1.6, 3.6), 2.68)
    for k, (tint, line) in enumerate((("white", "coral"), ("yellow", "navy"), ("aqua", "white"), ("white", "teal"), ("coral", "butter"))):
        surfboard(m, -3.35 + k * .58, 5., 2.15 - .1 * (k % 3), tint, line, m.rnd(-3, 3))
    box(m, "gloss", (.05, 5.12, 1.5), (1.45, 5.18, 2.4), bevel=.008, tint="red")
    m.quads("gloss", [[(.05, 5.115, 2.26), (1.31, 5.115, 1.5), (1.45, 5.115, 1.64), (.19, 5.115, 2.4)]], tint="white")
    shelves(m, 1.8, 3.7, .1, 2.3, 4.85, (("carton",), ("shirts",), ("carton", "jar"), ("shirts",)), .33, "ply", "white", seg=10)
    for k in range(7):
        tank(m, .1 + k * .24, 4.7, ("yellow", "yellow", "silver", "navy")[k % 4])
    rod(m, "chrome", (-2.9, 2.5, 1.75), (-.7, 2.5, 1.75), .016, 10)
    for x in (-2.88, -.72):
        rod(m, "chrome", (x, 2.5, 0), (x, 2.5, 1.75), .016, 10)
    for k, x in enumerate(np.arange(-2.72, -.8, .31)):
        ink = ("charcoal", "navy", "charcoal", "slate")[k % 4]
        wetsuit(m, x, 2.5, 1.62, ink, m.pick(("royal", "orange", "aqua", "lime", "red")))
    showcase(m, .5, 2.9, 2.4, .98, .5, "navy", "gloss", "set_cold", trinket)
    till(m, 2.4, 2.6, .98)
    for x, tint in ((-.2, "orange"), (3.15, "aqua")):
        tee(m, x, 1.1, 1.3, tint, 1.3)
    row(m, .7, 1.9, 2.6, .98, ("carton", "jar"), .2, 12)


def jewels(m):
    """Lit glass on dark velvet, small lamps, a mirror."""
    shell(m, "#22313f", "marble", "bone", 8, 5., 2.8, "gold", "#2c3a47")
    for x in (-2.7, 0, 2.7):
        box(m, "varnish", (x - .95, 4.7, .9), (x + .95, 4.98, 2.35), bevel=.01)
        sheet(m, "set_lit", x - .87, x + .87, .98, 2.27, 4.695, "cream")
        for z in (1.05, 1.5, 1.95):
            box(m, "brass", (x - .87, 4.55, z - .01), (x + .87, 4.7, z + .005), bevel=0, tint="gold")
            for at in np.arange(x - .72, x + .8, .24):
                lathe(m, "canvas", [(.05, 0), (.03, .05), (.05, .13), (.075, .19), (.03, .23), (.028, .28), (0, .29)], at, 4.62, z, 12, tint=m.pick(("navy", "#14202b", "plum")))
                tube(m, "brass", [(at + .055 * math.cos(a), 4.56 + .01 * math.sin(a), z + .17 + .05 * math.sin(a)) for a in np.linspace(-np.pi, 0, 9)], .006, 6, tint="gold")
    for x0, x1, y in ((-3.3, -1.1, 2.5), (-.9, .9, 3.3), (1.1, 3.3, 2.5)):
        showcase(m, x0, x1, y, 1., .55, goods=trinket)
    for x in (-2.2, 0, 2.2):
        lathe(m, "brass", [(.03, 0), (.16, .04), (.17, .07), (.03, .16), (0, .2)], x, 2.3, 2.1, 20, tint="gold")
        lathe(m, "set_bulb", [(0, -.03), (.06, -.02), (.12, .03)], x, 2.3, 2.1, 20)
        rod(m, "brass", (x, 2.3, 2.3), (x, 2.3, 2.8), .006, 6, tint="gold")
        m.bulbs.append((x, 2.3, 2.05, 26, WARM))
    sofa(m, -2.2, 1.2, 1.3, "plum", 180, "gold")
    till(m, .4, 3.5, 1.)
    plant(m, 3.1, 1.3, 0, 1.2, pot="gold")


def gallery(m):
    """White walls, large canvases, a fish on a plinth."""
    shell(m, "white", "concrete", "bone", 9, 5.6, 2.9)
    for k, (x, w, h) in enumerate(((-3.1, 1.3, 1.5), (-1.25, 1.7, 1.25), (1., 1.9, 1.4), (3.05, 1.2, 1.6))):
        painting(m, x, 1.6, w, h, 5.55, k)
        pool_of_light(m, x, 4.3, 2.8, tip=-32, power=34, colour=(1., .93, .84))
    beam(m, "gloss", (-4, 4.3, 2.86), (4, 4.3, 2.86), .05, .04, tint="charcoal")
    for x, h in ((-2.1, 1.05), (2.2, .95)):
        box(m, "smooth", (x - .2, 1.9, 0), (x + .2, 2.3, h), bevel=.006, tint="white")
    t = np.linspace(0, 1, 15)
    with m.at(-2.1, 2.1, 1.3, lean=-18):
        m.grid("brass", np.stack([[(.34 - .68 * s, .07 * math.sin(a) * math.sin(np.pi * s) ** .8, .13 * math.cos(a) * math.sin(np.pi * s) ** .8) for a in np.linspace(0, 2 * np.pi, 17)] for s in t]), tint="gold")
        m.put("brass", [(-.28, 0, 0), (-.5, 0, .17), (-.43, 0, 0), (-.5, 0, -.17)], [(0, 2, 1), (0, 3, 2)], np.repeat([[0, -1., 0]], 4, 0), np.zeros((4, 2)), tint="gold")
    for k, (r, ink) in enumerate(((.2, "coral"), (.15, "teal"), (.1, "mustard"))):
        lathe(m, "gloss", [(0, 0)] + [(r * math.sin(a), r - r * math.cos(a)) for a in np.linspace(.2, np.pi, 12)], 2.2, 2.1, .95 + (0, .38, .66)[k], 22, tint=ink)
    box(m, "varnish", (-.75, 2.6, .36), (.75, 3., .44), bevel=.01)
    for x in (-.6, .6):
        box(m, "chrome", (x - .03, 2.65, 0), (x + .03, 2.95, .36), bevel=0, tint="charcoal")
    strips(m, (-2.6, 0, 2.6), (1.4,), 2.88)


def _humidor(m):
    """Cedar shelves along the back wall, full of boxes."""
    for x0, x1 in ((-3.7, -1.3), (-1.2, 1.2), (1.3, 3.7)):
        for x in (x0, x1):
            box(m, "varnish", (x - .015, 4.65, .1), (x + .015, 4.95, 2.4), bevel=.003)
        for k in range(8):
            box(m, "varnish", (x0, 4.65, .09 + k * .32), (x1, 4.95, .11 + k * .32), bevel=.003)
            for x in np.arange(x0 + .14, x1 - .1, .212) if k < 7 else ():
                for lift in range(m.pick((2, 3, 3, 4))):
                    cigar_box(m, x + m.rnd(-.008, .008), 4.76, .112 + k * .32 + lift * .064)


def cigars(m):
    """Boxes to the ceiling, a roller's table with leaf on it, a leather chair."""
    shell(m, "#7a5230", "varnish", None, 8, 5., 2.7, "brown", "#5d4630")
    _humidor(m)
    showcase(m, .9, 3.2, 2.7, 1., .55, goods=cigar_box)
    till(m, 2.8, 2.9, 1.)
    table(m, -1.5, 2.2, 1.7, .75, .76)
    for k in range(7):
        with m.at(-2.2 + k * .11, 2.2 + m.rnd(-.15, .1), .765 + k * .004, turn=m.rnd(-50, 50)):
            box(m, "canvas", (-.13, -.07, 0), (.13, .07, .004), bevel=0, tint=m.pick(("#6b4a24", "#7d5a2c", "#5b3d1e")))
    for k in range(9):
        rod(m, "canvas", (-1.25 + k * .035, 2.0, .785), (-1.25 + k * .035, 2.18, .785), .012, 8, tint="#5f3f20")
    chair(m, -1.5, 2.95, 0)
    for x in np.arange(-2.9, -.2, .33):
        lathe(m, "canvas", [(.01, 0), (.1, -.14), (.085, -.34), (.03, -.5), (0, -.52)][::-1], x, 3.4, 2.45, 9, tint=m.pick(("#8a6632", "#71501f", "#9a7a3c")), vary=.1)
    rod(m, "varnish", (-3.1, 3.4, 2.47), (0, 3.4, 2.47), .014, 7)
    sofa(m, 2.6, 1.35, 1.2, "#6a3a22", 165, "mustard")
    lamp(m, 3.3, 1.9, .55, .6, "bottle", .2, "set_lit")
    box(m, "varnish", (3.1, 1.7, 0), (3.5, 2.1, .55), bevel=.01)
    fan(m, .1, 2.4, 2.35, .7, 20, .35)
    m.bulbs += [(3.3, 1.9, 1.1, 22), (-1.5, 2.2, 2.2, 45), (1.9, 3., 2.3, 55), (-2.2, 3.9, 2.5, 45), (.2, 3.9, 2.5, 45), (2.5, 3.9, 2.5, 45)]


# to eat and drink ---------------------------------------------------------------------------------------------

def cafe(m):
    """A counter with chrome stools, a steel coffee machine, menus in chalk, red seats."""
    shell(m, "#8fd0c4", "checker", None, 8, 5.3, 2.7, "white")
    cabinet(m, -3.4, 1.9, 4.75, .92, .5, "white", "smooth", 10)
    cabinet(m, -3.1, 1.6, 3.3, 1.05, .55, "coral", "smooth", 1)
    rod(m, "chrome", (-3.1, 3.24, .2), (1.6, 3.24, .2), .02, 10)
    for x in np.arange(-2.7, 1.5, .78):
        stool(m, x, 2.85, .74, "chrome", "red")
    box(m, "chrome", (-2.3, 4.8, .92), (-1.3, 5.2, 1.38), bevel=.03, tint="silver")
    for x in (-2.05, -1.55):
        rod(m, "chrome", (x, 4.8, 1.16), (x, 4.66, 1.12), .02, 9, tint="charcoal")
        lathe(m, "gloss", [(.03, 0), (.04, .07), (.03, .07), (0, .01)], x, 4.72, .92, 12, tint="white")
    row(m, -2.25, -1.35, 5., 1.38, ("cups",), .2, 14)
    row(m, -3.3, -2.45, 4.95, .92, ("jar", "cups"), .3, 14), row(m, -1.1, .3, 4.95, .92, ("bottle", "cups", "jar"), .3, 14)
    for x in (-3.3, -2., -.7):
        menu(m, x, 5.28, 1.55, 1.15, .78)
    pastries(m, .3, 1.55, 3.34, 1.05)
    for x in (-2.4, -.9, .6):
        pendant(m, x, 3.3, 1.95, .6, .17, "red", seg=22)
        m.bulbs.append((x, 3.3, 1.9, 16))
    for s, x in ((1, 2.35), (-1, 3.65)):
        with m.at(x, 3.2, 0, turn=90 * s):
            box(m, "canvas", (-.6, -.3, 0), (.6, .25, .46), bevel=.05, tint="red")
            box(m, "canvas", (-.6, .1, .44), (.6, .28, 1.05), bevel=.05, tint="red")
    table(m, 3., 3.2, .6, 1., .74, "gloss", "white")
    for x, turn in ((-2.3, 10), (1.3, -15)):
        furniture.cafe_table(m, x, 1.2, 0, .36, .74, "white", "charcoal")
        chair(m, x - .6, 1.25, 90 + turn, "gloss", "teal"), chair(m, x + .6, 1.15, turn - 90, "gloss", "teal")
        row(m, x - .12, x + .1, 1.2, .74, ("jar",), .22, 14)
    strips(m, (-1.5, 1.5), (1.6,), 2.68)


def _tubs(m):
    """Two rows of steel tubs, each heaped with its own colour."""
    for row_, y in enumerate((3.05, 3.4)):
        for k, x in enumerate(np.arange(-2.3, 1.8, .36)):
            with m.at(x, y, .9 + .1 * row_, tip=-14):
                box(m, "chrome", (-.16, -.15, -.05), (.16, .15, 0), bevel=.01, tint="silver")
                u, v = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9))
                z = .07 * (1 - u ** 4) * (1 - v ** 4) + .006 * m.dice.normal(0, 1, u.shape)
                m.grid("smooth", np.stack([.15 * u, .14 * v, z], -1), tint=SWEETS[(k * 2 + row_ * 5) % 9])


def _cone(m):
    """The cone by the door: three scoops, as tall as a child."""
    with m.at(2.45, 2.3, .12):
        lathe(m, "gloss", [(.02, 0), (.3, .95), (.33, 1.), (.28, 1.02)], seg=28, tint="#d9994e")
        for r, z, ink in ((.33, 1.05, "pink"), (.28, 1.42, "#e9f4ec"), (.22, 1.72, "#7a4b30")):
            lathe(m, "gloss", [(r * math.sin(a) * (1 + .05 * math.cos(9 * a)), z + r * .8 * (1 - math.cos(a)) - r * .35) for a in np.linspace(.3, np.pi, 14)], seg=28, tint=ink)


def icecream(m):
    """Pink and cream stripes, tubs in every colour behind glass, a cone as tall as a child."""
    shell(m, "pink", "checker", None, 8, 5., 2.7, "white")
    for k, x in enumerate(np.arange(-4, 4, .4)):
        if k % 2:
            sheet(m, "smooth", x, x + .4, .14, 2.62, 4.985, "cream")
    box(m, "gloss", (-2.6, 2.9, 0), (1.9, 3.7, .84), bevel=.03, tint="aqua")
    box(m, "gloss", (-2.64, 2.86, .06), (1.94, 2.9, .16), bevel=0, tint="white")
    sheet(m, "set_cold", -2.5, 1.8, .86, 1.26, 3.66, "white")
    _tubs(m)
    for a, b in ((-2.6, -2.56), (1.86, 1.9)):
        box(m, "chrome", (a, 2.9, .84), (b, 3.7, 1.3), bevel=.004, tint="silver")
    box(m, "chrome", (-2.6, 3.2, 1.28), (1.9, 3.7, 1.32), bevel=.006, tint="silver")
    for x in np.arange(-2.3, -1.2, .16):
        lathe(m, "smooth", [(.0, 0), (.035, .14), (.04, .15), (.03, .14)], x, 3.5, 1.32, 12, tint="#d9a35c")
    for x in (-3.5, 2.2):
        menu(m, x, 4.97, 1.35, 1.1, .95)
    _cone(m)
    for x, tint in ((-2.5, "aqua"), (.4, "butter")):
        furniture.cafe_table(m, x, 1.25, 0, .36, .74, "white", "white")
        for s in (-1, 1):
            stool(m, x + s * .58, 1.3, .46, "chrome", tint)
    for x in (-2, -.4, 1.2):
        pendant(m, x, 3.2, 2., .5, .16, "white", seg=22)
        m.bulbs.append((x, 3.2, 1.95, 16))
    strips(m, (-2.2, 0, 2.2), (1.5,), 2.68)


def dining(m):
    """White cloths, glasses, candles, a wall of bottles."""
    shell(m, "#8a2f2a", "varnish", None, 9, 6., 2.9, "brown", "#d9c9a8")
    shelves(m, -1.7, 1.7, .2, 2.4, 5.7, (("bottle",),) * 7, .28, "varnish", seg=12)
    sheet(m, "set_amber", -1.68, 1.68, .22, 2.38, 5.97, "white")
    for x, kind in ((-3.1, 0), (3.1, 3)):
        painting(m, x, 1.65, 1.5, 1.05, 5.97, kind, "gold")
    for x, y, turn in ((-2.3, 1.5, 20), (0, 2.5, 65), (2.2, 1.4, 35), (-2.5, 4., 10), (2.6, 4., 50)):
        with m.at(x, y, 0, turn=turn):
            lathe(m, "canvas", [(.44, .12), (.455, .4), (.47, .72), (.465, .755), (0, .76)], seg=40, tint="white")
            for k in range(4):
                with m.at(turn=k * 90):
                    chair(m, 0, .74, 0)
                    goblet(m, .12, .25, .76)
                    lathe(m, "smooth", [(.12, .006), (.13, .018), (.08, .012), (0, .01)], 0, .31, .76, 20, tint="white")
            lathe(m, "set_bulb", [(.0, 0), (.012, .02), (0, .05)], 0, 0, .86, 8)
            lathe(m, "smooth", [(.018, 0), (.018, .1), (0, .1)], 0, 0, .76, 10, tint="cream")
        m.bulbs.append((x, y, 2.1, 20, WARM))
    for x in (-1.15, 1.15):
        pendant(m, x, 3.3, 2.05, .8, .2, "gold", seg=24)
        m.bulbs.append((x, 3.3, 2., 30, WARM))
    plant(m, -3.9, 2.6, 0, 1.5, pot="gold"), plant(m, 3.9, 2.9, 0, 1.5, pot="gold")


def _decks(m):
    """The desk for the records, with squares of coloured light in its front."""
    box(m, "gloss", (-1.1, 4.5, 0), (1.1, 5.1, 1.1), bevel=.02, tint="charcoal")
    for k in range(5):
        for j in range(3):
            box(m, "set_" + m.pick(("pink", "blue", "aqua", "orange")), (-.98 + k * .4, 4.485, .18 + j * .29), (-.66 + k * .4, 4.5, .4 + j * .29), bevel=0)
    for x in (-.55, .55):
        lathe(m, "plastic", [(.17, 0), (.17, .03), (0, .035)], x, 4.8, 1.1, 24, tint="black")
    box(m, "plastic", (-.2, 4.65, 1.1), (.2, 4.95, 1.17), bevel=.01, tint="slate")


def club(m):
    """Coloured light, a mirror ball, a desk for the records, high tables."""
    shell(m, "#2a2038", "marble", "slate", 9, 6., 3., "charcoal", "#1d1826")
    with m.at(0, 5.95, 0):
        signs.neon(m, "NOCHE", .5, "orange", "tube", 0., 2.15, panel=None)
        m.piles["set_orange"] = m.piles.pop("neon_orange")
        for k, ink in enumerate(("aqua", "blue", "pink")):
            line = [(x, -.05, 1.35 - .14 * k + .07 * math.sin(x * 3.2 + k)) for x in np.linspace(-3.8, 3.8, 60)]
            tube(m, "set_" + ink, line, .016, 7)
    _decks(m)
    for x in (-2., 2.):
        for z in (0, .75):
            box(m, "plastic", (x - .35, 4.8, z), (x + .35, 5.3, z + .72), bevel=.02, tint="black")
            with m.facing((x, 4.795, z + .36), (1, 0, 0), (0, 0, 1)):
                lathe(m, "plastic", [(.28, 0), (.28, .015), (.24, .02), (.1, -.02), (0, -.005)], seg=24, tint="slate")
    ball(m, .9, 3.1, 2.35, .25)
    for x, y, tint in ((-2.4, 1.5, "pink"), (-.5, 2.1, "aqua"), (2., 1.5, "orange")):
        lathe(m, "chrome", [(.24, 0), (.24, .02), (.03, .05), (.03, 1.02), (.33, 1.03), (.34, 1.05), (.33, 1.07), (0, 1.07)], x, y, 0, 26, tint="silver")
        for s in (-1, 1):
            stool(m, x + s * .52, y + .05, .76, "chrome", tint)
        row(m, x - .14, x + .16, y, 1.07, ("bottle", "jar"), .24, 14)
    for x, paint in ((-3., (1., .15, .5)), (-1.2, (.2, .45, 1.)), (.8, (.1, .9, .9)), (2.8, (1., .4, .1))):
        pool_of_light(m, x, 3.4, 2.9, tip=-15, power=130, colour=paint)
        m.bulbs.append((x * .9, 5.2, 2.7, 90, paint))
    sofa(m, 3.4, 3.2, 1.6, "plum", -70, "pink"), sofa(m, -3.5, 3.4, 1.6, "plum", 70, "aqua")


# to wait and be served ----------------------------------------------------------------------------------------

def barber(m):
    """Three chairs before three mirrors, bottles, a striped pole."""
    shell(m, "#9fd3c0", "checker", None, 8, 5., 2.7, "white")
    strips(m, (-2.2, 2.2), (1.5, 3.2), 2.68)
    cabinet(m, -3.1, 3.1, 4.55, .86, .42, "white", "marble", 12)
    for k, x in enumerate((-2.1, 0, 2.1)):
        mirror(m, x, 1.6, 1.25, 1.1, 4.99, "white")
        row(m, x - .6, x + .5, 4.8, .86, ("bottle", "jar", "bottle"), .24, 14, .3)
        barber_chair(m, x + .1, 3.5, ("red", "red", "teal")[k], (12, -20, 30)[k])
    for x in (-3.55, 3.55):
        with m.at(x, 4.85, 1.25):
            for s in range(12):
                lathe(m, "gloss", [(.07, s * .05), (.07, s * .05 + .05)], seg=20, tint=("white", "red", "white", "royal")[s % 4])
            for z in (-.08, .6):
                lathe(m, "chrome", [(.0, 0), (.085, 0), (.085, .06), (.05, .08), (0, .09)], 0, 0, z, 20, tint="silver")
    waiting(m, -2.5, 1.3, 3, "mustard", 160)
    table(m, -.9, 1.2, .6, .5, .42, "gloss", "white")
    for k in range(5):
        box(m, "smooth", (-1.1, 1.05, .42 + k * .008), (-.84, 1.35, .427 + k * .008), bevel=0, tint=m.pick(("red", "navy", "butter", "aqua")))
    plant(m, 3.3, 1.5, 0, 1.3, pot="white")
    fan(m, .2, 2.2, 2.35, .7, 40, .35, "gloss", "white")


def clinic(m):
    """A desk, chairs in a row, a curtain round a bed."""
    shell(m, "#d5e6e0", "tiles", "bone", 8, 5.4, 2.7, "seafoam", door=3.)
    strips(m, (-2.4, 0, 2.4), (1.3, 2.9, 4.5), 2.68)
    sheet(m, "smooth", -4, 2.5, .0, 1.05, 5.39, "seafoam")
    cabinet(m, -1., 1.8, 3.7, 1.08, .6, "white", "smooth", 1)
    sheet(m, "gloss", -.9, 1.7, .25, .4, 3.68, "teal")
    till(m, .9, 3.9, 1.08, "white")
    row(m, -.8, .2, 3.95, 1.08, ("book",), .3, 10)
    for a, b, c, d, y in ((.3, .5, 1.5, 2.3, 5.3), (0, .8, 1.8, 2., 5.296)):
        box(m, "gloss", (a, y, c), (b, 5.36, d), bevel=.01, tint="red")
    for x, z, ink in ((-.9, 1.85, "sky"), (1.55, 1.85, "butter")):
        frame(m, x, z, .6, .8, 5.39, "gloss")
    clock(m, 2.1, 2.2, 5.39)
    for a, b in ((-3.95, -2.9), (-2.8, -1.5)):
        cloth(m, a, b, .3, 2.2, 3.6, "#7fb9c6", 7, .05, fine=(14, 8))
    rod(m, "chrome", (-4, 3.6, 2.22), (-1.4, 3.6, 2.22), .014, 8)
    box(m, "gloss", (-3.6, 4., .3), (-2., 4.9, .62), bevel=.03, tint="white")
    waiting(m, -2.2, 1.7, 4, "royal", 172), waiting(m, 2.4, 1.6, 2, "royal", 200)
    lathe(m, "plastic", [(.16, 0), (.17, .95), (.15, 1.), (.08, 1.02)], .6, 2.4, 0, 20, tint="white")
    lathe(m, "set_clear", [(.05, 1.), (.15, 1.08), (.155, 1.38), (.1, 1.46), (0, 1.47)], .6, 2.4, 0, 20, tint="sky", fade=.6)
    plant(m, 3.5, 3., 0, 1.4, pot="white")


def counter(m):
    """Three windows with a clerk's lamp at each, ropes for the queue, a clock: customs, tickets, post, police."""
    shell(m, "#d9cba6", "marble", "bone", 9, 5.6, 2.9, "brown")
    strips(m, (-2.8, 0, 2.8), (1.4, 3.1, 4.8), 2.88)
    box(m, "varnish", (-3.6, 3.6, 0), (3.6, 4.1, 1.06), bevel=.01)
    box(m, "marble", (-3.66, 3.5, 1.06), (3.66, 4.15, 1.11), bevel=.01)
    for k, x in enumerate((-2.4, 0, 2.4)):
        for s in (-1, 1):
            beam(m, "varnish", (x + s * 1.1, 3.75, 1.1), (x + s * 1.1, 3.75, 2.2), .07, .06, up=(0, -1, 0))
        beam(m, "varnish", (x - 1.13, 3.75, 2.2), (x + 1.13, 3.75, 2.2), .16, .08, up=(0, -1, 0))
        box(m, "plastic", (x - .2, 3.68, 2.3), (x + .2, 3.74, 2.56), bevel=.01, tint="charcoal")
        for j in range(k + 1):
            sheet(m, "neon_red", x - .05 * k + j * .1 - .012, x - .05 * k + j * .1 + .012, 2.36, 2.5, 3.675)
        box(m, "plastic", (x - .25, 4.3, 1.1), (x + .25, 4.33, 1.45), bevel=.006, tint="charcoal")
        lamp(m, x + .6, 3.85, 1.11, .45, "bottle", .14, "set_lit")
        box(m, "smooth", (x - .7, 3.7, 1.11), (x - .45, 4., 1.11 + m.rnd(.03, .12)), bevel=.002, tint="white")
        for s in (-.45, .45):
            box(m, "gloss", (x + s * 1.9 - .3, 3.58, .2), (x + s * 1.9 + .3, 3.6, .9), bevel=.01, tint="brown")
    shelves(m, -3.9, -1.6, .3, 2.3, 5.25, (("binder",),) * 5, .3, "ply", "tan")
    clock(m, 0, 2.3, 5.59, .25, "brown")
    for k, x in enumerate((1.9, 3.3)):
        painting(m, x, 1.75, 1., .75, 5.59, k * 3, "brown")
    spots = [(-2.4, 2.4), (-.8, 2.4), (.8, 2.4), (2.4, 2.4), (-1.6, 1.3), (1.6, 1.3)]
    for x, y in spots:
        post(m, x, y)
    for a, b in ((0, 1), (2, 3), (4, 0), (5, 3)):
        (x0, y0), (x1, y1) = spots[a], spots[b]
        tube(m, "canvas", [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, .86 - .8 * t * (1 - t)) for t in np.linspace(0, 1, 13)], .02, 8, tint="red")
    plant(m, -3.9, 2., 0, 1.5, pot="white"), plant(m, 3.9, 2., 0, 1.5, pot="white")


def workshop(m):
    """Tools on a board, an outboard motor on its stand, drums, tyres, a strip light."""
    shell(m, "#a9aea6", "concrete", "grey", 8, 5.2, 2.9, "slate")
    strips(m, (-1.6, 1.8), (2.2, 4.2), 2.88)
    box(m, "ply", (-3.4, 5.12, 1.1), (.2, 5.17, 2.4), bevel=.004)
    for k in range(34):
        x, z, ink = -3.2 + (k % 12) * .29 + m.rnd(-.03, .03), 2.2 - (k // 12) * .42, m.pick(("silver", "silver", "red", "charcoal", "yellow"))
        long = m.rnd(.16, .32)
        beam(m, "chrome", (x, 5.1, z), (x, 5.1, z - long), .022, .014, up=(0, -1, 0), bevel=0, tint="silver")
        box(m, "plastic", (x - .02, 5.07, z - long - .1), (x + .02, 5.115, z - long), bevel=.008, tint=ink) if k % 3 else box(m, "chrome", (x - .035, 5.08, z - .04), (x + .035, 5.115, z + .02), bevel=.008, tint="silver")
    box(m, "dark", (-3.5, 4.45, .84), (.3, 5.1, .92), bevel=.008)
    for x in (-3.4, -1.6, .2):
        beam(m, "dark", (x, 4.6, 0), (x, 4.6, .84), .09, .09)
    row(m, -3.3, -1.9, 4.75, .92, ("carton", "jar"), .26, 12)
    props.prop(m, "toolbox", -1.4, 4.75, .92, 190), props.prop(m, "radio", -.1, 4.85, .92, 175)
    box(m, "steel", (-.95, 4.55, .92), (-.65, 4.8, 1.12), bevel=.02, tint="royal")
    shelves(m, 1., 3.7, .1, 2.5, 4.85, (("carton",), ("jar", "carton"), ("carton",), ("jar",)), .35, "steel", "grey", seg=10)
    with m.at(-1.5, 2.3, 0, turn=200):
        for s in (-1, 1):
            beam(m, "steel", (s * .25, .35, .04), (s * .25, -.35, .04), .05, .05, tint="orange")
            beam(m, "steel", (s * .25, 0, .04), (s * .1, 0, .95), .05, .05, tint="orange")
        beam(m, "dark", (-.3, 0, .98), (.3, 0, .98), .16, .05)
        marine_more.outboard(m, 0, .02, 1.02, True, "white", "red")
    props.prop(m, "compressor", 2.6, 2.6, 0, 60), props.prop(m, "drum", .6, 3.5, 0, 20), props.prop(m, "drum_red", 1.2, 3.2, 0, 70)
    for k in range(4):
        props.prop(m, "tyre", -3.2, 2.4, k * .18, k * 40)
    props.prop(m, "stepladder", 3.3, 1.5, 0, 210), props.prop(m, "jerrycan", .5, 1.5, 0, 150), props.prop(m, "crate_plastic", 1.3, 1.3, 0, 170, tint="royal")
    props.prop(m, "stool_steel", -.2, 3.4, 0, 190)


# smart houses and hotels --------------------------------------------------------------------------------------

def suite(m):
    """A wide bed between two lamps, seen from its foot, and a terrace door."""
    shell(m, "#d8c8ae", "varnish", "tan", 8, 5.2, 2.8, "white")
    box(m, "canvas", (-1.35, 4.95, .2), (1.35, 5.16, 1.5), bevel=.06, tint="teal")
    for x in np.arange(-1.1, 1.2, .44):
        beam(m, "canvas", (x, 4.945, .5), (x, 4.945, 1.45), .012, .01, up=(0, -1, 0), bevel=0, tint="bottle")
    furniture.bed(m, 0, 3.9, 0, 2., 180, "varnish", "plain", "white")
    for x, ink in ((-.45, "coral"), (.1, "teal"), (.55, "coral")):
        cloths.cushion(m, x, 4.45, .74, .46, .46, .14, tint=ink, tip=60)
    box(m, "canvas", (-1.02, 2.86, .52), (1.02, 3.35, .68), bevel=.05, tint="teal")
    for s in (-1, 1):
        box(m, "varnish", (s * 1.75 - .28, 4.65, 0), (s * 1.75 + .28, 5.1, .55), bevel=.01)
        lamp(m, s * 1.75, 4.85, .55, .62, "white", .2, "set_lit")
        m.bulbs.append((s * 1.75, 4.8, 1.25, 26))
    painting(m, 0, 2.05, 1.6, .75, 5.19, 0)
    box(m, "canvas", (-2.1, 1.7, 0), (2.1, 3.9, .014), bevel=.004, tint="#b9a07a")
    sofa(m, -2.7, 2.4, 1.1, "sand", 55, "coral")
    _sunny(m, 3.05, 5.2, 1.3, 2.3)
    cloth(m, 2.1, 2.5, .05, 2.5, 5.05, "white", 5, .05, fine=(14, 8)), cloth(m, 3.62, 3.95, .05, 2.5, 5.05, "white", 5, .05, fine=(14, 8))
    plant(m, -3.5, 4.4, 0, 1.7, pot="white")
    fan(m, .3, 3., 2.45, .75, 12, .35, "gloss", "white")


def living(m):
    """A long pale sofa, a large picture, books, and the sea through the far doors."""
    shell(m, "#efe8da", "marble", "white", 9, 6.2, 3., "white")
    _sunny(m, 2.3, 6.2, 3.2, 2.5, True)
    painting(m, -1.9, 1.8, 2.1, 1.25, 6.17, 1)
    shelves(m, -4.2, -3.2, .1, 2.6, 5.85, (("book",), ("jar", "book"), ("book",), ("carton", "jar"), ("book",)), .32, "varnish", seg=14)
    box(m, "canvas", (-2.9, 1.9, 0), (1.9, 4.6, .016), bevel=.005, tint="#cdbf9f")
    sofa(m, -1.2, 4.7, 2.9, "white", 0, "teal")
    sofa(m, -3.1, 3., 1.5, "white", 82, "coral")
    with m.at(1.6, 3., 0, turn=-75):
        sofa(m, 0, 0, 1., "mustard", 0, "white")
    box(m, "marble", (-1.9, 2.8, .32), (-.3, 3.5, .38), bevel=.01), box(m, "varnish", (-1.7, 2.95, 0), (-.5, 3.35, .32), bevel=.01)
    for k in range(4):
        box(m, "smooth", (-1.6, 3., .38 + k * .03), (-1.25 + k * .01, 3.25, .408 + k * .03), bevel=.003, tint=("navy", "bone", "coral", "teal")[k])
    plant(m, -.75, 3.15, .38, .4, pot="aqua")
    tube(m, "chrome", [(-2.9, 5.2, 0), (-2.9, 5.2, 1.7), (-2.75, 4.9, 2.15), (-2.3, 4.3, 2.25), (-1.95, 3.9, 2.05)], .014, 8, tint="silver")
    lathe(m, "gloss", [(.22, 0), (.2, .1), (.06, .2), (0, .21)], -1.95, 3.9, 1.86, 24, tint="charcoal")
    lathe(m, "set_bulb", [(0, .01), (.1, .03), (.16, .08)], -1.95, 3.9, 1.86, 20)
    m.bulbs.append((-1.95, 3.9, 1.8, 26))
    plant(m, 3.9, 4.6, 0, 1.9, pot="white"), plant(m, 2.7, 1.6, 0, 1.2, pot="charcoal")


def _sunny(m, x, y, wide, high, leaves=False):
    """Glass doors in the far wall with the sea behind them."""
    a, b = x - wide / 2, x + wide / 2
    for c, d, stuff in ((.02, .5, "set_sand"), (.5, .56, "set_foam"), (.56, 1.32, "set_sea"), (1.32, high, "set_sky")):
        sheet(m, stuff, a, b, c, d, y - .012, "white")
    for k in np.linspace(a, b, max(2, round(wide / .8) + 1)):
        beam(m, "gloss", (k, y - .04, 0), (k, y - .04, high), .06, .05, up=(0, -1, 0), tint="white")
    beam(m, "gloss", (a - .03, y - .04, high), (b + .03, y - .04, high), .08, .05, up=(0, -1, 0), tint="white")
    if leaves:
        for s in (.15, .8):
            with m.at(a + wide * s, y - .02, 1.9):
                for t in np.arange(0, 2 * np.pi, .8):
                    beam(m, "smooth", (0, 0, 0), (.45 * math.cos(t), 0, .3 * math.sin(t) - .1), .07, .002, up=(0, -1, 0), bevel=0, tint="#3f6b45")
            beam(m, "smooth", (a + wide * s + .1, y - .018, 0), (a + wide * s, y - .018, 1.9), .06, .002, up=(0, -1, 0), bevel=0, tint="#6b5a45")


STAGE = dict(grocer=grocer, pharmacy=pharmacy, dive=dive, jewels=jewels, gallery=gallery, cigars=cigars, cafe=cafe, icecream=icecream, dining=dining, club=club,
             barber=barber, clinic=clinic, counter=counter, workshop=workshop, suite=suite, living=living)


def halls():
    """All sixteen, four across and four down, as parts/rooms.py expects."""
    save("halls", *album([(name, STAGE[name], True, k % 4 * 1024, k // 4 * 512) for k, name in enumerate(HALLS)], 11), quality=93)


SETS = {"halls": halls}
