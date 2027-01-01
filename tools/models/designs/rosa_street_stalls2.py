"""Stalls four to six: what goes on wheels, and the end of a container. The table of all six is in rosa_street_stalls.py."""
import math

import numpy as np

from parts import cloth, props
from parts.fittings import hang, hoop, tube_light
from parts.rooftop import solar
from parts.signs_more import notice
from parts.wheels import bicycle, hand_cart
from shop.colour import shade
from shop.solids import beam, box, lathe, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_goods as goods
from . import rosa_street_roofs as tops
from . import shacks_fruit as fruit
from .rosa_street_container import shell

LOW = -.3


# 4: pots, pans and batteries ---------------------------------------------------------------------------------------

def pans(m):
    """Doña Lata pushes her shop down from the landing each morning. What can hang, hangs; one hears her before one sees her."""
    with m.at(-.1, .45, 0):
        hand_cart(m, 0, 0, 0, 0, "#b8452f", "#f2c84a", sides=False)
    poles = ((-.84, .1), (.66, .1), (.66, .84), (-.84, .84))
    for x, y in poles:
        rod(m, "bare", (x, y, .58), (x, y, 2.13 - .17 * (y > .5)), .022, 6, tint="sand")
    for y, z in ((.1, 2.11), (.84, 1.95)):
        rod(m, "bare", (-1.3, y, z), (1.25, y, z), .02, 6, tint="tan")
    for x in (-1.24, 1.18):
        rod(m, "bare", (x, 1.24, 1.88), (x, -.95, 2.35), .018, 6, tint="tan"), rod(m, "bare", (x, -.92, LOW), (x, -.92, 2.36), .024, 6, tint="sand")
    tops.awning(m, [(-1.42, 1.3, 1.95), (1.36, 1.3, 1.95), (1.36, -1.02, 2.42), (-1.42, -1.02, 2.42)], .05, None, "madras", n=8, edge=11.)
    _hung_pans(m), _on_the_cart(m), _round_the_cart(m)
    tops.bulb(m, .1, .0, 2.08, .22, to=(1.18, -.9, 2.25))


def pan(m, r, tint, handle=True, deep=.05):
    """A frying pan hanging by its handle, its inside to +y. 190 triangles."""
    with m.at(0, .0, -.2 * handle - r, tip=-90, lean=0):
        lathe(m, "steel", [(0, -deep), (r * .8, -deep), (r, 0), (r * .96, 0), (r * .77, -deep + .008), (0, -deep + .008)], seg=17, limit=45, tint=tint)
    if handle:
        beam(m, "iron", (0, 0, -.22), (0, 0, 0), .024, .008, up=(0, 1, 0), bevel=0, tint="charcoal")


def _hung_pans(m):
    """Two rails of them: behind what is large, in front what is small enough to see past."""
    tins = ("silver", "#c9ccc8", "#b3372c", "silver", "#3f6f9f", bits.SOOT, "#e0b040")
    for k in range(7):
        r = .1 + .025 * (k * 3 % 4)
        with m.at(-1.14 + .37 * k, .81, 1.93, turn=m.rnd(-25, 25), lean=m.rnd(-4, 4)):
            pan(m, r, tins[k], k % 3 != 1, .05 + .02 * (k % 3))
    for k in range(6):
        with m.at(-1.1 + .42 * k, .1, 2.09, turn=m.rnd(-20, 20)):
            rod(m, "rope", (0, 0, 0), (0, 0, -.1), .004, 3, end="none")
            if k % 2:
                with m.at(0, .03, -.28, tip=-86):
                    bits.pot(m, 0, 0, 0, .15 + .02 * (k == 3), .17, ("silver", "#c9ccc8")[k // 2 % 2], 0, ears=True, seg=16)
            else:
                with m.at(0, 0, -.1):
                    pan(m, .19 - .02 * (k == 2), ("#d9dcd8", "#3f8f7a", "#c9ccc8")[k // 2], False, .09)
    for k in range(9):                                                  # ladles and graters on a string between the poles
        x = -.72 + .165 * k
        rod(m, "steel", (x, .88, 1.6), (x + m.rnd(-.01, .01), .88, 1.36), .006, 4, tint="silver")
        lathe(m, "steel", [(0, -.03), (.03, -.012), (.035, .01), (.03, .01), (0, -.02)], x, .895, 1.35, 7, limit=60, tint=("silver", "#b3372c")[k % 4 == 1])
    tube(m, "rope", hang((-.84, .86, 1.64), (.66, .86, 1.64), .035, 8), .004, 4, end="none")


def _on_the_cart(m):
    """Nests of pots with their lids on, tin plates in piles, batteries, torches and the radio that tries them out."""
    with m.at(-.1, .45, .662):
        for x, y, r, n in ((-.55, -.14, .17, 3), (-.16, -.16, .15, 2), (.2, -.15, .13, 3)):
            z = 0
            for k in range(n):
                rr = r * (1 - .14 * k)
                bits.pot(m, x, y, z, rr, rr * .95, ("silver", "#c9ccc8", "#b9c4c8")[k], 0, lid=k == n - 1, seg=11)
                z += rr * .98
        for k in range(6):
            lathe(m, "gloss", [(0, 0), (.08, 0), (.12, .02), (.115, .024), (0, .008)], -.58, .2, .02 * k, 11, limit=45, tint=("#e9e4d6", "#e9e4d6", "#3f6f9f")[k % 3])
            lathe(m, "gloss", [(0, 0), (.05, 0), (.075, .035), (.07, .035), (0, .01)], -.3, .22, .018 * k, 9, limit=45, tint=("#b3372c", "#e9e4d6")[k % 2])
        for k, paint in enumerate(("#b3372c", "#3f6f9f", "#b3372c")):
            goods.battery(m, .0 + .27 * k, .2, 0, m.rnd(-6, 6), paint)
        goods.radio(m, .57, -.12, 0, -14, "#e0b040", .3, .17)
        for k in range(6):
            goods.torch(m, .44 + .01 * k, -.06 + .0 * k + .065 * (k - 3) + .13, .0, 180 + m.rnd(-10, 10), ("red", "#3f6f9f", "yellow")[k % 3]) if k > 3 else None
    with m.along((.85, 1.0), (-1.05, 1.0)):
        beam(m, "paint", (.06, 0, .52), (1.84, 0, .52), .2, .02, up=(0, -1, 0), bevel=.003, cut=.6, tint="#f2d15a")
        bits.words(m, "DOÑA LATA", .95, .52, 1.3, .14, "#b3372c", "slab", -.0125)
        for x in (.2, 1.7):                                               # iron straps from the bed down to it
            beam(m, "iron", (x, .018, .44), (x, .018, .64), .04, .008, up=(0, 1, 0), bevel=0, tint="charcoal"), rod(m, "iron", (x, .02, .63), (x, .28, .63), .009, 4, tint="charcoal")


def _broomhead(m, tint, cord):
    """Palm straw bound flat round a stick, standing on its handle: a fan, thicker in the middle, its end cut uneven. 60 triangles."""
    s, t = np.meshgrid(np.linspace(-1, 1, 6), np.linspace(0, 1, 4))
    wide, thick = .022 + .1 * t ** .8, .02 + .012 * t
    high = .3 * t + .035 * (t > .9) * np.array([-.6, .5, -.1, .8, .1, -.7])
    front = np.stack([s * wide, -thick * np.sqrt(1.02 - s * s), high], -1)
    m.grid("thatch", front, tint=tint), m.grid("thatch", (front * (1, -1, 1))[:, ::-1], tint=shade(tint, .85))
    m.grid("foam", np.stack([front[-1], front[-1] * (1, -1, 1)]), tint=shade(tint, .55))
    for z in (.04, .11):
        box(m, "rope", (-.024 - .28 * z, -.027, z - .006), (.024 + .28 * z, .027, z + .006), bevel=0, tint=cord)


def _round_the_cart(m):
    """Towers of plastic bowls and buckets on both sides, a cloth on the ground with everything for a shave, and brooms."""
    paints = ("#d9487a", "#3f7fb5", "#f2c84a", "#3f9f78", "#e07a3a")
    for x, y, r, n, first in ((-1.2, .95, .24, 9, 0), (-1.2, .42, .2, 6, 2), (1.12, .98, .26, 7, 3)):
        for k in range(n):
            top = x + m.rnd(-.008, .008), y + m.rnd(-.008, .008), .034 * k
            lathe(m, "plastic", [(r * .66, 0), (r * .94, .1), (r, .105), (r * .84, .096)], *top, 12, limit=60, tint=paints[(first + k) % 5])
        lathe(m, "plastic", [(r * .86, .097), (r * .62, .012), (0, .012)], *top, 12, limit=60, tint=paints[(first + n - 1) % 5])          # the inside of the uppermost
    for k in range(4):                                                  # buckets lying in one another
        with m.at(1.16, .2 - .13 * k, .145, tip=-90):
            lathe(m, "zinc" if k % 2 else "plastic", [(0, 0), (.1, 0), (.14, .24), (.146, .245), (.13, .24), (.1, .015), (0, .015)], seg=11, limit=60, tint=paints[k] if not k % 2 else None)
    with m.at(.95, -.62, 0):
        lathe(m, "steel", [(0, 0), (.15, 0), (.16, .36), (.15, .36), (.14, .05), (0, .05)], seg=10, limit=60, tint="#3f6f9f")
        for k in range(5):
            a = k * 1.256
            with m.at(.07 * math.cos(a), .07 * math.sin(a), .1, turn=math.degrees(a), lean=6):
                rod(m, "bare", (0, 0, 0), (0, 0, 1.0), .012, 5, tint=("#3f9f78", "sand", "#d9487a")[k % 3])
                with m.at(0, 0, .96, turn=m.rnd(0, 180)):
                    _broomhead(m, ("#d9b25a", "#c9a860", "#e0c070")[k % 3], ("red", "#3f6f9f")[k % 2])
    props.prop(m, "stool_white", -.62, -.78, 0, 20, tint="#3f7fb5", light=True), bits.sack(m, -1.05, -.72, 0, .42, .56, "#c9b894")
    bits.basin(m, -.98, -.2, 0, .24, .18, "#e9e4d6")
    with m.at(-1.24, -.92, 0), m.at(0, 0, 1.25):                          # a string of padlocks and sponges on the back pole
        for k in range(5):
            box(m, "foam", (.03, -.04, -.1 * k), (.1, .04, -.1 * k + .07), bevel=.01, tint=paints[k])


# 5: remedies -------------------------------------------------------------------------------------------------------

def remedies(m):
    """A trailer made of a bed, pulled by a bicycle. Three steps of bottles and candles, and a cure for everything but one."""
    for s in (-1, 1):
        with m.at(-.3 + s * .83, .3, .31, lean=90):
            lathe(m, "rubber", [(.29, -.018), (.31, 0), (.29, .018), (.275, 0), (.29, -.018)], seg=16, limit=70, tint="black"), lathe(m, "chrome", [(.262, -.008), (.276, -.008), (.276, .008), (.262, .008), (.262, -.008)], seg=16, limit=70)
            for k in range(8):
                rod(m, "chrome", (0, 0, 0), (.265 * math.cos(k * .785), .265 * math.sin(k * .785), 0), .003, 3, end="none")
            lathe(m, "chrome", [(0, -.04), (.02, -.04), (.02, .04), (0, .04)], seg=6, limit=60)
    rod(m, "steel", (-1.15, .3, .31), (.55, .3, .31), .014, 6, tint="charcoal")
    box(m, "paint", (-1.08, -.12, .36), (.48, .82, .42), bevel=.006, cut=.5, tint="#8f3a6a")
    for x in (-1.06, .46):
        for y in (-.1, .8):
            beam(m, "paint", (x, y, .0 if y > 0 else .05), (x, y, .36), .04, .04, bevel=0, tint="#8f3a6a")
    steps = ((.52, .82, .62), (.24, .52, .86), (-.1, .24, 1.1))
    for y0, y1, z in steps:
        box(m, "paint", (-1.08, y0, .42), (.48, y1, z), bevel=.005, cut=.6, hide="b", tint="#3f9f95"), box(m, "paint", (-1.1, y1 - .012, z), (.5, y1 + .012, z + .045), bevel=.003, tint="#f2c84a")
    _bamboo(m), _bottles(m), _saint(m), _beside_it(m)


HERBS = (("twiggy", "#dfe6c4", .36, .1), ("periwinkle", None, .32, .11), ("straw", "#fff0c8", .4, .09), ("button", "#cfd8b0", .34, .1), ("white", "#f4ead0", .3, .1),
         ("glossy", "#e8eec8", .38, .1), ("fern", "#f0f0c0", .42, .05))


def _bamboo(m):
    """A striped bedsheet on canes, with herbs to dry along both edges."""
    spots = ((-1.25, .95, 2.05), (.62, .95, 2.05), (.62, -.95, 2.35), (-1.25, -.95, 2.35))
    for x, y, z in spots:
        bits.pole(m, (x, y, LOW), (x, y, z), .024, .03, "#c9b06a", "smooth", 6, 0, .8)
    for a, b in ((0, 1), (3, 2), (0, 3), (1, 2)):
        (x0, y0, z0), (x1, y1, z1) = spots[a], spots[b]
        way = np.array([x1 - x0, y1 - y0, z1 - z0]) * .08
        rod(m, "smooth", np.array([x0, y0, z0 - .03]) - way, np.array([x1, y1, z1 - .03]) + way, .018, 6, tint="#c9b06a")
    u, v = np.meshgrid(np.linspace(0, 1, 17), np.linspace(0, 1, 9))
    x, y = -1.42 + 2.2 * u, -1.1 + 2.25 * v
    z = 2.42 - .36 * v - .07 * np.sin(np.pi * np.clip((v - .07) / .86, 0, 1)) * np.sin(np.pi * u)
    net = np.stack([x, y, z], -1)
    drop = net[-1] + np.stack([0 * u[0], .03 + 0 * u[0], -.2 - .05 * (np.arange(17) % 2)], -1)
    cloth.sheet(m, np.concatenate([net, drop[None]]), "plain", "#d9487a", "cream", "down")
    for k in range(7):
        what, tint, long, wide = HERBS[k]
        goods.herbs(m, -1.08 + .25 * k, .93, 1.99, what, tint, long, wide)
    for k in range(4):
        what, tint, long, wide = HERBS[(k * 3 + 1) % 7]
        goods.herbs(m, -1.24, .55 - .38 * k, 2.1 + .05 * k, what, tint, long * 1.15, wide * 1.1)


def _bottles(m):
    """Three steps: candles in front, bottles behind them, jars and bundles on top."""
    wax = ("#b3372c", "#f0e6c8", "#3f7fb5", "#e0b040", "#4f8a5a", "#8f3a6a", "#f0e6c8", "charcoal")
    for k in range(17):
        goods.candle(m, -1.0 + .09 * k, .74 + .02 * (k % 2), .62, wax[(k * 3) % 8], .17 + .02 * (k % 3 == 0), k in (4, 11))
    for k in range(13):
        goods.candle(m, -.98 + .1 * k, .62, .62, wax[(k * 5 + 2) % 8], .24, False, True)
    glass = ("#7a4a1c", "#3a6a3a", "#c9b26a", "#8f2f2a", "#3f6f8f", "#d9d2b8")
    for k in range(15):
        goods.bottle(m, -1.0 + .1 * k, .42 + .03 * (k % 2), .86, .2 + .035 * (k * 7 % 4), .03 + .006 * (k % 3), glass[(k * 5) % 6], ("red", "cream", "black")[k % 3], ("cream", None, "#f2c84a")[k % 3], 6)
    for k in range(7):
        x = -.95 + .14 * k
        lathe(m, "gloss", [(.05, 0), (.055, .02), (.055, .13), (.045, .15)], x, .1, 1.1, 8, limit=60, tint=("#8a6a3a", "#6a7a3a", "#a8442c", "#d9b25a", "#4a3a2a", "#7a8a5a", "#b06a8a")[k])
        lathe(m, "bare", [(.05, .15), (.05, .18), (0, .18)], x, .1, 1.1, 8, limit=60, tint="tan")
    for k in range(4):
        with m.at(-.92 + .17 * k, -.03, 1.1, turn=m.rnd(-20, 20)):
            tube(m, "bare", [(-.06, 0, .03), (.06, .01, .03)], .028, 6, tint=("#8a6a45", "#6a5a3a")[k % 2]), rod(m, "foam", (-.008, 0, .03), (.008, 0, .03), .031, 6, tint="red")
    with m.along((-1.08, -.12), (.48, -.12)):                          # her side: what people brought back, and a towel
        notice(m, "lost_parrot", .4, .78, .26), notice(m, "poster_domino", .8, .82, .3), notice(m, "notice", 1.2, .74, .24)
    fruit.card(m, -.75, .69, .84, "amor", "no hay", w=.25), fruit.card(m, .2, .69, .84, "suegras", "3", "#f2d15a", w=.25)


def _saint(m):
    """A little shrine in a fish box: a lady in blue whom nobody can name, with a light at her feet."""
    with m.at(.3, .07, 1.1):
        for a, b in (((-.14, -.1, 0), (-.125, .08, .36)), ((.125, -.1, 0), (.14, .08, .36)), ((-.14, -.115, 0), (.14, -.1, .36)), ((-.16, -.12, .36), (.16, .1, .378))):
            box(m, "paint", a, b, bevel=.002, tint="#3f6f9f")
        lathe(m, "gloss", [(.05, 0), (.06, .03), (.045, .12), (.05, .17), (.03, .205), (.034, .235), (.02, .265), (0, .27)], 0, 0, .0, 8, limit=70, tint="#4f8fc0"), lathe(m, "smooth", [(.0, -.026), (.021, 0), (0, .027)], 0, .024, .232, 8, limit=90, tint="#d9a47a")
        box(m, "smooth", (-.02, .03, .03), (.02, .056, .185), bevel=.006, tint="#f0e6d0"), lathe(m, "smooth", [(0, -.016), (.014, 0), (0, .022)], 0, .06, .155, 6, limit=90, tint="#d9a47a")
        hoop(m, (0, -.012, .245), (0, 1, 0), .052, .005, "brass", 14, "gold")
        for k in range(5):
            lathe(m, "foam", [(0, 0), (.02, .012), (0, .03)], -.09 + .045 * k, .06, 0, 5, limit=90, tint=("#e0487a", "#f2c84a", "#f0e6c8")[k % 3])
        lathe(m, "led", [(0, .0), (.009, .012), (0, .04)], .07, .03, .03, 5, limit=90, tint="#ffcf6a")
    with m.along((.48, .825), (-1.08, .825)):
        bits.words(m, "TODO SE CURA", .78, .52, 1.4, .12, "cream", "slab", -.003)
    with m.along((.5, .96), (-1.1, .96)), m.at(.8, -.02, 0):
        bits.placard(m, 0, .2, .85, .17, (("menos el amor", .09, "#8f3a6a", "script"),), "#f4ead2", 2)
        for s in (-.35, .35):
            rod(m, "rope", (s, .006, .26), (s, .1, .4), .004, 3, end="none")


def _beside_it(m):
    """The bicycle that pulls it, her chair, and sacks of roots behind."""
    bicycle(m, 1.18, .12, 0, 92, "#3f9f95", "step", 7, True, basket="wicker", rack=True, rust=.3, plain=True)
    bits.sack(m, -.95, -.72, 0, .42, .5, "#b9a27a", spill="#7a5a36"), bits.sack(m, -.52, -.86, 0, .38, .4, "#c9b894", spill="#5f7a45")
    props.prop(m, "chair_plastic", .45, -.75, 0, -20, light=True, tint="white")
    tops.hurricane(m, -.1, .2, 2.16, "#b3372c")


# 6: telephones -----------------------------------------------------------------------------------------------------

def telephones(m):
    """Two metres of a container that somebody cut off with a grinder. The doors are folded back for a wall to sell from, the sun on the roof charges what it can."""
    paint, half, front, back, top = "#d9a13a", 1.2, .42, -1.12, 2.38
    shell(m, paint, half, front, back, top)
    _inside_the_box(m, half, back, top), _glass_counter(m), _flap(m, half, front, top)


def _inside_the_box(m, half, back, top):
    """Shelves of boxed telephones to the left, chargers on a board to the right, a bedsheet for a back door."""
    for z in (1.15, 1.45, 1.75):
        box(m, "ply", (-half + .07, back + .08, z - .02), (-.3, back + .3, z), bevel=0, tint="tan")
        for k in range(7):
            h = .15 + .03 * (k * 5 % 3)
            box(m, "smooth", (-half + .11 + .115 * k, back + .1, z), (-half + .205 + .115 * k, back + .24, z + h), bevel=0, hide="b", tint=("#e9e4d6", "#3f6f9f", "charcoal", "#b3372c", "#e9e4d6", "#3f9f78")[(k + int(z * 10)) % 6], vary=.06)
    with m.along((half - .07, .34), (half - .07, back + .15)):
        box(m, "ply", (.02, -.02, .95), (1.2, 0, 1.95), bevel=0, tint="sand")
        for k in range(18):
            _charger(m, .12 + .19 * (k % 6), 1.86 - .32 * (k // 6))
    with m.at(.62, back - .02, 0):
        cloth.drape(m, .95, 1.98, 1.3, .0, 1, "aloha", "teal", plain=True)


def _charger(m, x, z):
    """A plug and its curled lead on a nail."""
    box(m, "gloss", (x - .02, -.05, z - .03), (x + .02, -.022, z + .03), bevel=0, tint="clean")
    tube(m, "rubber", [(x, -.035, z - .03), (x + .03, -.035, z - .12), (x, -.035, z - .2), (x - .03, -.035, z - .12), (x - .005, -.035, z - .05)], .004, 3, end="none", tint=m.pick(("white", "black", "#d9487a")))


def _glass_counter(m):
    """A show case out of a shop that closed: telephones in rows on two shelves, some of them awake."""
    x0, x1, y0, y1 = -1.12, 1.12, .46, .98
    box(m, "paint", (x0, y0, .1), (x1, y1, .5), bevel=.004, cut=.6, hide="b", tint="#3f74a8"), box(m, "cinder", (x0 + .1, y0 + .06, LOW), (x1 - .1, y1 - .06, .1), bevel=0, hide="bt")
    for z in (.51, .74):
        box(m, "smooth", (x0 + .02, y0 + .004, z - .014), (x1 - .02, y1 - .016, z), bevel=0, tint="#8a3346")
    for x in (x0, x1 - .03):
        for y in (y0, y1 - .03):
            box(m, "chrome", (x, y, .5), (x + .03, y + .03, .96), bevel=0, hide="bt")
    for a, b in (((x0, y0, .95), (x1, y0 + .03, .98)), ((x0, y1 - .03, .95), (x1, y1, .98)), ((x0, y0, .95), (x0 + .03, y1, .98)), ((x1 - .03, y0, .95), (x1, y1, .98))):
        box(m, "chrome", a, b, bevel=0)
    for q, fade in (([(x1 - .03, y1 - .01, .5), (x0 + .03, y1 - .01, .5), (x0 + .03, y1 - .01, .95), (x1 - .03, y1 - .01, .95)], .1), ([(x0 + .03, y0 + .03, .975), (x1 - .03, y0 + .03, .975), (x1 - .03, y1 - .03, .975), (x0 + .03, y1 - .03, .975)], .14)):
        m.quads("glass", [q], fade=fade)
    with m.along((x1, y1), (x0, y1)):
        bits.words(m, "SE ARREGLA (CASI TODO)", 1.12, .3, 2.0, .14, "#f2d15a", "block", -.004)
    _phones(m, x0, (y0 + y1) / 2 + .1)


def _phones(m, x0, y):
    """Two dozen in the case, three on top that are being mended, a tin for screws and the radio."""
    awake = ("#6fc0e0", "#e08ab0", "#9fe08a", "#f2d15a")
    for k in range(24):
        row, j = k // 12, k % 12
        on = awake[k % 4] if (k * 5) % 7 < 2 else None
        goods.phone(m, x0 + .16 + .175 * j, y, .545 + .23 * row, m.rnd(-4, 4), ("black", "silver", "#b3372c", "#3f6f9f")[(k * 3) % 4], on, -22, k in (5, 17))
    for k, (x, t) in enumerate(((-.55, 14), (-.42, -20), (-.3, 8))):
        goods.phone(m, x, .68, .98, t, ("black", "silver", "#d9487a")[k], "#6fc0e0" if k == 1 else None, 0, k == 0)
    bits.basin(m, .55, .72, .98, .11, .06, "#b3372c", "#6a6a6a"), goods.radio(m, .88, .66, .98, -10, "charcoal", .26, .15)


def _flap(m, half, front, top):
    """The cut sheet props up as a canopy, and the tickets hang from it: everybody buys a number with their minutes."""
    with m.at(0, front, top - .02, tip=-13):
        x = np.linspace(-half, half, 41)
        wave = .012 * np.sign(np.sin(x * 2 * np.pi / .24)) * np.minimum(1, 3 * np.abs(np.sin(x * 2 * np.pi / .24)))
        rows = [np.stack([x, 0 * x + y, wave + .015], -1) for y in (-.014, .72)]          # its upper edge in the rim of the roof
        m.both("seam", np.stack(rows), thick=.004, under=shade("#d9a13a", .6), rim=False, tint="#d9a13a")
        edge = np.concatenate([rows[0][-1:], rows[1][::-1], rows[0][:1]])          # the three edges one sees
        m.grid("seam", np.stack([edge - (0, 0, .004), edge]), tint="#d9a13a")
        for s in (-1, 1):
            rod(m, "iron", (s * (half - .06), .68, 0), (s * (half - .02), .03, -.52), .01, 5, tint="charcoal")
        rod(m, "zinc", (-half, .7, 0), (half, .7, 0), .014, 6)
    edge = top - .02 - .7 * math.tan(math.radians(13))
    with m.along((half, front + .72), (-half, front + .72)):
        beam(m, "paint", (.1, 0, edge - .14), (2 * half - .1, 0, edge - .14), .22, .018, up=(0, -1, 0), bevel=.003, cut=.6, tint="#3f5f94")
        bits.words(m, "CARGA 1 · SUERTE 2", half, edge - .14, 2.05, .13, "#f2d15a", "slab", -.0115)
        beam(m, "led", (.14, -.006, edge - .27), (2 * half - .14, -.006, edge - .27), .012, .012, bevel=0, tint="#8fd0ff")
    for k in range(13):                                                # strips of tickets, pegged to a wire
        x, n = -1.05 + .175 * k, 2 + (k * 5) % 4
        with m.at(x, front + .69, edge - .27, turn=180 + m.rnd(-14, 14)):
            for j in range(n):
                paint = ("#f0a8b8", "#a8d0b0", "#f2dc8a", "#a8c0e0")[(k + j // 2) % 4]
                for s in (1, -1):
                    m.quads("smooth", [[(-.05, 0, -.085 * (j + 1) + .004), (.05, 0, -.085 * (j + 1) + .004), (.05, 0, -.085 * j), (-.05, 0, -.085 * j)][::s]], tint=paint)
                m.quads("smooth", [[(-.035, -.0025, -.085 * j - .05), (.02, -.0025, -.085 * j - .05), (.02, -.0025, -.085 * j - .025), (-.035, -.0025, -.085 * j - .025)]], tint="navy")
    tube_light(m, .1, -.1, top - .1, 1.2)
    for s in (-1, 1):                                                  # cold drinks, because people wait
        goods.crate(m, s * .28 - .75, -.2, .03, 90, "#b3372c", s > 0, .4, .28)
    with m.at(.1, -.5, top + .06, turn=180):
        solar(m, 1, 1, 0, "tar", 12)
