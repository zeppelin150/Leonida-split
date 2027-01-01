"""The two rows of latrines on Isla Rosa. Everybody knows which door to avoid.

    row                 made of                                          what one remembers
    1 the hired ones    seven moulded cabins, five of one firm, a green    the one that is nailed shut, the one left open with its light on, a ball on a roof,
                        one of another and an orange one of a third        a plank walk over the mud, the drum with soap on a string
    2 the built ones    ply, two house doors, a shower curtain, a tarp     they lean on one another; tin and tarpaulin roof, pipes through it, hearts sawn
                        for a door, all on pallets                         in the doors, a jerrycan that tips with the foot
"""
import math

import numpy as np

from parts import cloth, props
from parts.fittings import bulkhead, hang
from parts.wear import band, patches, stain
from parts.yard_more import drum
from shop.colour import mix, shade
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from . import rosa_street_bits as bits
from . import rosa_street_roofs as tops
from .rosa_street_cook import old_door

LOW = -.08


@model("sol_latrines_{:02d}", range(1, 3), dirt=1.2)
def latrines(m, n):
    """One of two rows."""
    (hired, built)[n - 1](m)


# 1: the hired ones ---------------------------------------------------------------------------------------------------

def hired(m):
    """Seven cabins that came by barge for a week, three years ago."""
    row = (("#3f74a8", "shut", "1"), ("#4a7dae", "ajar", "2"), ("#3f74a8", "shut", "3"), ("#3f8f5f", "busy", "4"), ("#5a87ad", "nailed", "5"), ("#3f74a8", "shut", "6"), ("#d9762f", "busy", ""))
    for k, (tint, door, number) in enumerate(row):
        with m.at(-3.78 + 1.14 * k, -.14 + m.rnd(-.03, .03), m.rnd(-.01, .01), turn=m.rnd(-1.2, 1.2), lean=(0, .8, -.5, 1.1, -1.4, .4, 0)[k]):
            _cabin(m, tint, door, number, k)
    _walk(m), _wash_drum(m, 4.05, .05)
    props.prop(m, "ball", -1.3, -.3, 2.36, tint="#e8e0d2", light=True)


def _cabin(m, tint, door, number, k):
    """A moulded cabin 1.08 wide, 1.1 deep and 2.3 high, its front to +y. 900 triangles."""
    w, d, h = .54, .55, 2.16
    pale = mix(tint, "#c9d3d6", .18 + .1 * (k % 3))
    for s in (-.34, .34):
        beam(m, "bare", (s, -d - .05, .0), (s, d + .06, .0), .09, .1, bevel=0, tint="tan")
    box(m, "plastic", (-w - .01, -d - .01, .05), (w + .01, d + .03, .15), bevel=.012, tint="charcoal")
    _sides(m, w, d, h, tint, pale, k)
    with m.along((w, d), (-w, d)):
        box(m, "plastic", (.03, -.03, h - .13), (2 * w - .03, .03, h), bevel=.01, tint=shade(tint, .85)), box(m, "plastic", (.03, -.03, .15), (2 * w - .03, .03, .2), bevel=.006, tint=shade(tint, .7))
        for a, b in ((.03, .12), (2 * w - .12, 2 * w - .03)):
            box(m, "plastic", (a, -.03, .2), (b, .03, h - .13), bevel=.008, hide="bt", tint=shade(tint, .85))
        with m.at(.13, -.012, .21, turn=-48 if door == "ajar" else 0):
            _leaf(m, 2 * w - .26, h - .35, pale, door, number, k)
        if door == "ajar":
            _inside(m, w, d, h, tint)
        else:
            m.quads("plastic", [[(.1, .03, .2), (2 * w - .1, .03, .2), (2 * w - .1, .03, h - .1), (.1, .03, h - .1)]], tint="#20282c")
        if door == "nailed":
            _shut_for_good(m)
        band(m, "splash", 0, 2 * w, .1, .4, .75, -.052, [(.12, 0, 2 * w - .12, 1.)] if door == "ajar" else ())
    _dome(m, w, d, h, k)
    if k in BEHIND:
        with m.along((-w, -d), (w, -d)):
            BEHIND[k](m, w)


def _patched(m, w):
    """A kick went through it, or a goat; ply over the hole, screwed on."""
    box(m, "freshply", (.22, -.042, .34), (.86, -.027, .98), bevel=0)
    for x in (.26, .82):
        for z in (.38, .94):
            box(m, "iron", (x - .012, -.046, z - .012), (x + .012, -.041, z + .012), bevel=0, tint="charcoal")
    bits.words(m, "no mires", .54, .68, .5, .13, "#b3372c", "marker", -.0425, turn=5)


def _wall_of_words(m, w):
    """The side nobody watches, so the side people write on."""
    bits.words(m, "LUZ + AGUA = YA", .54, 1.44, .84, .15, "#f2ead6", "marker", -.0275, "wallpaint", 3)
    bits.words(m, "Yoli y Beto", .54, .66, .8, .13, "#d9487a", "script", -.0275, "wallpaint", -6)


def _emptied(m, w):
    """Where the tanker couples on: a cap as wide as a hand on a stub of pipe, and what ran down from it."""
    with m.at(.54, -.02, .34, tip=90):
        lathe(m, "plastic", [(.11, 0), (.11, .07), (.13, .07), (.13, .12), (.06, .135), (0, .135)], seg=12, limit=45, tint="#c8443a")
    stain(m, "drip", .54, .3, .5, .2, .9, -.028)


BEHIND = {1: _patched, 2: _wall_of_words, 4: _emptied}


def _sides(m, w, d, h, tint, pale, k):
    """Back and sides. A side a hand's width from the next cabin is plain: nobody sees its waves. Only the cabin that is ajar shows the inside of its sides."""
    for a, b, seen in (((-w, d), (-w, -d), k == 0), ((-w, -d), (w, -d), True), ((w, -d), (w, d), k == 6)):
        with m.along(a, b):
            if seen:
                _moulded(m, math.dist(a, b), .15, h, pale)
            else:
                box(m, "plastic", (0, -.02, .15), (2 * d, 0, h), bevel=0, hide="bt" if k == 1 else "btf", tint=pale)
    for x, y in ((-w, -d), (-w, d), (w, -d), (w, d)):
        lathe(m, "plastic", [(.045, .14), (.045, h + .01)], x * .96, y * .96, 0, 8, limit=60, tint=shade(tint, .85))


def _shut_for_good(m):
    """Two planks across a door, and a word of advice."""
    beam(m, "dock", (.02, -.07, 1.5), (1.06, -.07, 1.18), .15, .025, up=(0, -1, 0), bevel=.003), beam(m, "dock", (.03, -.095, 1.14), (1.05, -.095, 1.46), .13, .025, up=(0, -1, 0), bevel=.003)
    bits.placard(m, .54, .72, .46, .3, (("NO,", .11, "#b3372c", "heavy"), ("gracias", .09, "#b3372c", "marker")), lean=-5, y=-.065)


def _moulded(m, long, z0, z1, tint):
    """A side blown in a mould: shallow upright waves, a belt round its middle, louvres near the top."""
    n = max(3, round(long / .22))
    line = [(0., 0.)]
    for j in range(n):
        line += [((j + .16) * long / n, 0), ((j + .28) * long / n, -.022), ((j + .72) * long / n, -.022), ((j + .84) * long / n, 0)]
    line += [(long, 0.)]
    for a, b in ((z0, 1.028), (1.092, 1.748)):                          # a little way up behind the belts
        m.grid("plastic", np.array([[(x, y, z) for x, y in line] for z in (a, b)]), tint=tint)
    box(m, "plastic", (0, -.026, 1.02), (long, 0, 1.1), bevel=.006, tint=shade(tint, .9)), box(m, "plastic", (0, -.026, 1.74), (long, 0, 1.8), bevel=.006, tint=shade(tint, .9))
    box(m, "plastic", (0, -.026, 2.06), (long, 0, z1), bevel=.006, tint=shade(tint, .9))
    m.quads("plastic", [[(0, 0, 1.79), (long, 0, 1.79), (long, 0, 2.07), (0, 0, 2.07)]], tint="#1c2428")
    for z in np.arange(1.83, 2.05, .055):
        slat = np.array([(.05, -.03, z - .02), (long - .05, -.03, z - .02), (long - .05, -.004, z + .024), (.05, -.004, z + .024)])
        m.quads("plastic", [slat, slat[::-1] - (0, 0, .0001)], tint=tint)                       # one stands below them and sees their backs
    patches(m, "chips", .05, long - .05, .3, 1.7, .25, -.026, mix(tint, "#e8ecec", .5), low=.5), stain(m, "drip", m.rnd(.2, long - .2), 1.75, .3, .8, .6, -.026)


def _leaf(m, w, h, tint, door, number, k):
    """A door in the wall's frame, its hinge at 0: two sunken fields, a latch that says red or green, a number, and what people wrote."""
    dark = shade(tint, .8)
    box(m, "plastic", (0, -.03, 0), (w, .012, h), bevel=.01, tint=tint)
    for z0, z1 in ((.1, .8), (.98, 1.46)):
        box(m, "plastic", (.08, -.042, z0), (w - .08, -.03, z1), bevel=.008, hide="f", tint=dark), m.quads("plastic", [[(.13, -.046, z0 + .05), (w - .13, -.046, z0 + .05), (w - .13, -.046, z1 - .05), (.13, -.046, z1 - .05)]], tint=tint)
    for z in np.arange(1.56, 1.76, .045):
        box(m, "plastic", (.14, -.04, z), (w - .14, -.03, z + .016), bevel=0, tint="#1c2428")
    for z in (.2, .85, 1.55):
        rod(m, "plastic", (.0, -.04, z - .06), (.0, -.04, z + .06), .02, 7, tint="charcoal")
    with m.at(w - .07, -.03, .9, tip=90):
        lathe(m, "plastic", [(.038, 0), (.036, .014), (0, .016)], seg=12, limit=50, tint="charcoal")
        m.quads("gloss", [[(-.022, -.012, .0165), (.022, -.012, .0165), (.022, .012, .0165), (-.022, .012, .0165)]], tint="#3fae5a" if door in ("shut", "ajar") else "#c8342c")
    beam(m, "plastic", (w - .13, -.055, .8), (w - .07, -.055, .8), .02, .03, bevel=.004, tint="charcoal")
    if number:
        bits.words(m, number, .2, 1.36, .12, .12, "clean", "block", -.049, fade=1.)
    said = {0: ("aqui estuvo Pepe", "navy"), 2: ("trae papel", "#b3372c"), 3: ("VIP", "#f2dc8a"), 5: ("canta si esta ocupado", "navy")}.get(k)
    if said:
        bits.words(m, said[0], w * .5, 1.12, w - .28, .1 if len(said[0]) > 5 else .2, said[1], "marker", -.0495, turn=m.rnd(-7, 7))
    stain(m, "blot", w * .7, 1.0, .3, .4, .5, -.048), patches(m, "chips", .03, w - .03, .02, .6, .5, -.0485, "#d9dfe0", low=.9)


def _inside(m, w, d, h, tint):
    """What an open door shows: the bench with its lid up, a roll of paper on a wire, a dim wall. In the front's frame, from its left corner."""
    x0, x1, y1 = .03, 2 * w - .03, 2 * d - .03
    inner = shade(tint, .55)
    m.quads("plastic", [[(x0, y1, .15), (x1, y1, .15), (x1, y1, h), (x0, y1, h)], [(x0, .03, .15), (x0, y1, .15), (x0, y1, h), (x0, .03, h)], [(x1, y1, .15), (x1, .03, .15), (x1, .03, h), (x1, y1, h)]], tint=inner)
    m.quads("plastic", [[(x0, y1, h - .005), (x1, y1, h - .005), (x1, 0, h - .005), (x0, 0, h - .005)]], tint="#cfcfc0")          # daylight through the roof
    m.quads("plastic", [[(x0, 0, .156), (x1, 0, .156), (x1, y1, .156), (x0, y1, .156)]], tint="#3a3f42")
    box(m, "plastic", (x0, y1 - .5, .15), (x1, y1, .6), bevel=.02, tint="#aeb6b8")
    with m.at(w, y1 - .26, .6):
        lathe(m, "gloss", [(.1, .006), (.11, .02), (.18, .02), (.19, 0)][::-1], seg=12, limit=50, tint="clean"), lathe(m, "foam", [(.11, .008), (0, .008)], seg=12, tint="black")
        with m.at(0, .18, .02, tip=78):
            lathe(m, "gloss", [(0, -.012), (.19, -.012), (.19, .012), (0, .012)], 0, .18, 0, 12, limit=50, tint="clean")
    with m.at(x1 - .03, .35, .95, lean=90, turn=90):
        lathe(m, "smooth", [(0, -.05), (.05, -.05), (.05, .05), (0, .05)], seg=9, limit=50, tint="clean")


def _dome(m, w, d, h, k):
    """The roof lets the light in: milky plastic gone yellow, a rim, a hat on the pipe that lets the air out."""
    u, v = np.meshgrid(np.linspace(-1, 1, 7), np.linspace(-1, 1, 5))
    rise = .15 * (1 - np.abs(u) ** 3) * (1 - np.abs(v) ** 3)
    p = np.stack([u * (w + .03), v * (d + .03), h + .02 + rise], -1)
    m.grid("plastic", p, tint=("#e6e4d6", "#dcdccb", "#ebe9dd")[k % 3], vary=.04)
    rim = [(-w - .03, -d - .03), (w + .03, -d - .03), (w + .03, d + .03), (-w - .03, d + .03)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        beam(m, "plastic", (*a, h), (*b, h), .05, .05, bevel=0, tint="#cfcec0")
    rod(m, "plastic", (-w + .13, -d + .13, .2), (-w + .13, -d + .13, h + .3), .04, 8, tint="#55595a"), lathe(m, "plastic", [(.075, 0), (.06, .05), (0, .06)], -w + .13, -d + .13, h + .32, 9, limit=50, tint="#3c4042")
    lathe(m, "plastic", [(0, 0), (.072, 0)], -w + .13, -d + .13, h + .321, 9, tint="#3c4042")


def _walk(m):
    """Duckboards over the mud before the doors, one of them a door itself."""
    for k, (x0, x1) in enumerate(((-4.3, -2.45), (-2.38, -.5), (-.42, 1.5), (1.58, 3.36))):
        with m.at((x0 + x1) / 2, .74 + m.rnd(-.03, .03), 0, turn=m.rnd(-2, 2)):
            half = (x1 - x0) / 2
            for y in (-.16, .16):
                beam(m, "bare", (-half, y, .02), (half, y, .02), .06, .07, bevel=0, tint="tan")
            if k == 2:
                box(m, "gloss", (-half, -.25, .055), (half, .25, .095), bevel=.004, tint="#9fb7a8")
                for a in (-.5, .5):
                    box(m, "gloss", (a * half - .33, -.16, .095), (a * half + .33, .16, .1), bevel=0, tint="#8aa295")
                continue
            for x in np.linspace(-half + .06, half - .06, 13):
                if not m.chance(.07):
                    beam(m, "dock", (x, -.25, .068), (x + m.rnd(-.01, .01), .25, .068), .105, .024, bevel=0, vary=.15)
    for x, y, w in ((-3.4, .95, 1.9), (-.4, .98, 2.4), (2.3, .94, 2.)):
        stain(m, "blot", x, y, w, .6, .9, .004, "#6a5a44", flat=True)


def _wash_drum(m, x, y):
    """Water, a tap, soap in a stocking so that it stays, and a lamp for those who come at night."""
    for a in (-.26, .26):
        for b in (-.24, .24):
            beam(m, "bare", (x + a, y - .2 + b, LOW), (x + a * .96, y - .2 + b * .96, .72), .06, .06, bevel=0, tint="tan")
        beam(m, "bare", (x + a, y - .46, .68), (x + a, y + .08, .68), .04, .08, bevel=0, tint="tan")
    box(m, "ply", (x - .33, y - .52, .72), (x + .33, y + .12, .75), bevel=0)
    drum(m, x, y - .2, .75, "#2f6a9e", fill="water", plain=True)
    tube(m, "brass", [(x, y + .07, .86), (x, y + .17, .87), (x, y + .19, .81)], .012, 6), rod(m, "gloss", (x - .035, y + .12, .9), (x + .035, y + .12, .9), .009, 5, tint="red")
    rod(m, "rope", (x + .2, y + .1, 1.3), (x + .2, y + .13, .98), .004, 3, end="none"), lathe(m, "foam", [(0, 0), (.03, .03), (.028, .08), (0, .1)], x + .2, y + .13, .88, 7, limit=90, tint="#e0a8b8")
    bits.basin(m, x, y + .22, .0, .25, .16, "#e9e4d6", "#8f958f"), bits.crumple(m, x - .42, y - .1, .0, .1, .08, "#c9d3d6")
    with m.along((x + .33, y + .13), (x - .33, y + .13)):
        bits.placard(m, .33, 1.18, .58, .3, (("LAVATE", .11, "#2f6a9e", "slab"), ("LAS MANOS", .08, "#2f6a9e", "slab")), lean=-2, y=-.02)
    rod(m, "zinc", (x - .4, y - .5, LOW), (x - .4, y - .5, 2.35), .03, 8), lathe(m, "zinc", [(.03, 0), (0, .01)], x - .4, y - .5, 2.35, 8)
    with m.at(x - .4, y - .47, 0, turn=180):
        bulkhead(m, 0, 0, 2.22, .1, plain=True, back="#8a8678")


# 2: the built ones ---------------------------------------------------------------------------------------------------

def built(m):
    """Five, put up in a weekend by five families, who still argue about the third. Three to the left, two to the right, a place to wash between."""
    rooms = ((-3.72, 1.06, "door"), (-2.62, 1.02, "ply"), (-1.56, 1.0, "shower"), (1.5, 1.08, "tarp"), (2.64, 1.1, "planks"))
    walls = ("#a9c0b4", None, "#d9a15a", "#8fb0c9", None)
    for k, (x, w, kind) in enumerate(rooms):
        with m.at(x, -.1, 0, turn=m.rnd(-1, 1)):
            _booth(m, w, kind, walls[k], k)
    _roofs(m), _wash_place(m), _behind(m)


def _booth(m, w, kind, tint, k):
    """One booth on its pallet: two posts at the front, sheets of ply, and whatever there was for a door."""
    a, h, back = w / 2, 2.12, -.66
    _pallet(m, a, back), _booth_walls(m, a, h, back, tint, k)
    beam(m, "bare", (-a - .05, .5, h - .03), (a + .05, .5, h - .03), .05, .07, bevel=0, tint="tan")
    with m.along((a - .035, .5), (-a + .035, .5)):
        DOORS[kind](m, w - .07, k)
    with m.at(0, back + .3, .15):                                       # the bench with its hole
        box(m, "ply", (-a + .04, -.28, 0), (a - .04, .2, .42), bevel=.004, hide="b", tint="tan"), lathe(m, "foam", [(.13, .424), (0, .424)], seg=10, tint="black")
    rod(m, "plastic", (a * .6, back - .1, .1), (a * .6, back - .1, 2.5 + .08 * (k % 2)), .045, 8, tint=("#d9d8d0", "#c9a08a")[k % 2])
    lathe(m, "plastic", [(0, 0), (.05, 0), (.052, .03), (0, .03)], a * .6, back - .1, 2.5 + .08 * (k % 2) - .001, 8, limit=50, tint="charcoal")
    for z in (.7, 1.6):                                                # straps hold the pipe to the sheet
        box(m, "iron", (a * .6 - .06, back - .15, z), (a * .6 + .06, back - .044, z + .03), bevel=0, tint="charcoal")


def _booth_walls(m, a, h, back, tint, k):
    """Four posts, and sheets nailed to the outside of them."""
    for x in (-a, a):
        beam(m, "bare", (x, .5, LOW), (x + m.rnd(-.015, .015), .5, h), .065, .065, bevel=0, tint="tan"), beam(m, "bare", (x, back, LOW), (x, back, h - .22), .06, .06, bevel=0, tint="tan")
        if x > 0 and k not in (2, 4):                                   # neighbours share a wall
            continue
        x0, x1 = (x - .05, x - .036) if x < 0 else (x + .036, x + .05)
        for y0, y1, z0, z1, paint in ((back - .03, .53, .16, 1.16, tint), (back - .03, .53, 1.18, 1.86, tint if k != 1 else "#c98a6a")):
            box(m, "ply" if paint is None else "paint", (x0, y0, z0 + m.rnd(-.02, .02)), (x1, y1, z1), bevel=0, cut=.5, tint=paint)
    stuff, paint = (("paint", "#b7a88a"), ("ply", None), ("paint", "#8a9aa0"), ("ply", None), ("paint", "#c9b38a"))[k]
    box(m, stuff, (-a + .005, back - .045, .15), (a - .005, back - .031, 1.84), bevel=0, cut=.5, tint=paint)


def _pallet(m, a, back):
    """What the booth stands on, so that the rain can pass under it."""
    for y in (back + .05, -.1, .42):
        beam(m, "bare", (-a, y, .05), (a, y, .05), .09, .09, bevel=0, tint="tan")
    for x in np.linspace(-a + .07, a - .07, 7):
        beam(m, "dock", (x, back, .108), (x, .5, .108), .12, .022, bevel=0, vary=.12)


def heart(m, x, z, size, y):
    """A heart sawn out of a door: the dark behind it."""
    t = np.linspace(0, 2 * math.pi, 15)[:-1]
    p = np.stack([x + size * .5 * np.sin(t) ** 3, 0 * t + y, z + size * (.42 * np.cos(t) - .16 * np.cos(2 * t) - .06 * np.cos(3 * t) - .03 * np.cos(4 * t))], -1)
    p = np.concatenate([p[::-1], [(x, y, z)]])
    m.put("foam", p, [(14, j, (j + 1) % 14) for j in range(14)], np.repeat([[0., -1, 0]], 15, 0), tint="#15120f")


def _house_door(m, w, k):
    """The front door of somebody who has moved."""
    with m.at(w / 2, .0, .14):
        old_door(m, 0, w - .05, 1.86, "#b8452f", None, 3)
        heart(m, 0, 1.6, .16, -.032), bits.words(m, "DAMAS", 0, 1.24, .5, .12, "cream", "slab", -.032)
    rod(m, "iron", (w - .09, -.03, 1.02), (w + .01, -.03, 1.02), .008, 5)


def _ply_door(m, w, k):
    """Ply on a Z of laths, standing ajar."""
    with m.at(.02, 0, .15, turn=-26):
        box(m, "ply", (0, -.014, 0), (w - .04, .014, 1.8), bevel=.002)
        for z in (.25, 1.5):
            beam(m, "bare", (.04, -.03, z), (w - .08, -.03, z), .08, .025, up=(0, -1, 0), bevel=0, tint="tan")
        beam(m, "bare", (.06, -.03, .3), (w - .12, -.03, 1.46), .08, .02, up=(0, -1, 0), bevel=0, tint="tan")
        heart(m, w / 2 - .02, 1.66, .15, -.0155), bits.words(m, "OCUPADO", .33, 1.24, .5, .13, "cream", "marker", -.0165, turn=4), bits.words(m, "(siempre)", .3, 1.08, .4, .1, "cream", "marker", -.0165, turn=4)
    box(m, "foam", (0, .9, .16), (w, .92, 1.9), bevel=0, tint="#2b2522")


def _shower(m, w, k):
    """A shower curtain on its own rail, too narrow for the job."""
    rod(m, "chrome", (0, 0, 1.96), (w, 0, 1.96), .012, 6)
    with m.at(w * .42, 0, 0):
        cloth.drape(m, w * .78, 1.94, 1.35, 0, 1, "flowers", None, plain=True)
    box(m, "foam", (0, .9, .16), (w, .92, 1.9), bevel=0, tint="#2b2522")


def _tarp_door(m, w, k):
    """Half a tarpaulin over a pole."""
    rod(m, "bare", (-.04, -.04, 2.0), (w + .04, -.04, 2.0), .02, 6, tint="sand")
    with m.at(w / 2, -.03, 0):
        cloth.drape(m, w * .94, 1.98, 1.05, 0, 1, "tarp", "#d9813a", plain=True)


def _plank_door(m, w, k):
    """Planks out of four different boats."""
    for j in range(6):
        x = .05 + (w - .1) * (j + .5) / 6
        beam(m, "paint", (x, 0, .16 + m.rnd(0, .03)), (x, 0, 1.93 + m.rnd(-.03, .03)), (w - .1) / 6 - .01, .022, up=(0, -1, 0), bevel=0, cut=.6, tint=("#3f6f9f", "#3f6f9f", "#d9b24a", "#4f8f86", "#4f8f86", "#c9c4b4")[j], vary=.1)
    for z in (.45, 1.55):
        beam(m, "bare", (.06, -.024, z), (w - .06, -.024, z), .09, .024, up=(0, -1, 0), bevel=0, tint="tan")
    box(m, "paint", (w / 2 - .25, -.05, 1.0), (w / 2 + .25, -.036, 1.3), bevel=0, tint="#ece4cc"), bits.words(m, "CABALLEROS", w / 2, 1.19, .44, .08, "navy", "slab", -.052), bits.words(m, "(es un decir)", w / 2, 1.07, .4, .07, "navy", "hand", -.052)
    for z in (.5, 1.5):
        box(m, "iron", (.0, -.05, z - .02), (.2, -.036, z + .02), bevel=0, tint="black")


DOORS = dict(door=_house_door, ply=_ply_door, shower=_shower, tarp=_tarp_door, planks=_plank_door)


def _roofs(m):
    """Tin on the left, falling to the back; a tarpaulin on the right, weighed down, holding last night's rain."""
    left = [(-1.0, -1.0, 1.88), (-4.34, -1.0, 1.88), (-4.34, .78, 2.26), (-1.0, .78, 2.26)]
    left = [left[1], left[0], left[3], left[2]]
    tops.tin(m, left, mix=(("rust", None, .35), ("seam", "#7d9a94", .3)), age=.7), tops.loads(m, left, (("block", .8, .5), ("tyre", 2.3, .9), ("board", 1.6, 1.5)))
    for x in (.92, 2.08, 3.22):
        beam(m, "bare", (x, -.85, 1.93), (x, .74, 2.17), .05, .06, bevel=0, tint="tan")
    tops.awning(m, [(.8, .8, 2.24), (3.36, .8, 2.24), (3.36, -.98, 1.96), (.8, -.98, 1.96)], .05, "#6f8f5a", edge=12., patch=("gingham", None))
    for x in (1.0, 2.8):
        box(m, "cinder", (x, -.8, 2.0), (x + .38, -.62, 2.17), bevel=.004)


def _wash_place(m):
    """Between them: a jerrycan on a pole that tips when one treads on a stick, gravel under it, and a mirror for those who must look well."""
    for x in (-.55, .6):
        bits.pole(m, (x, .05, LOW), (x, .05, 1.35), .035, .02, "tan", knots=1), bits.pole(m, (x - .09, .05, 1.28), (x + .1, .05, 1.46), .018, .0, "tan", seg=5, knots=0)
    bits.pole(m, (-.78, .05, 1.32), (.82, .05, 1.34), .026, .02, "sand", knots=1)
    with m.at(-.1, .05, 1.08, tip=-16):
        props.prop(m, "jerrycan", 0, 0, -.22, 90, tint="#e0c43a", light=True)
    rod(m, "rope", (-.1, .05, 1.34), (-.1, .05, 1.2), .006, 4, end="none"), tube(m, "rope", hang((-.1, .16, 1.0), (-.05, .55, .1), .03, 6), .005, 4, end="none"), bits.pole(m, (-.35, .1, .03), (.1, .66, .09), .018, .01, "tan", seg=5, knots=0)
    rod(m, "rope", (.28, .05, 1.33), (.28, .05, .98), .004, 3, end="none"), lathe(m, "foam", [(0, 0), (.03, .03), (.028, .08), (0, .1)], .28, .05, .89, 7, limit=90, tint="#8fc0d0")
    for k in range(16):
        a, far = k * 2.4, .38 * math.sqrt(k / 16)
        with m.at(-.05 + far * math.cos(a), .22 + far * math.sin(a), .0, turn=m.rnd(0, 90)):
            box(m, "stone", (-.07, -.05, -.02), (.07, .05, .05), bevel=.02, hide="b", tint="#a8a298", vary=.15)
    for z in (.5, 1.3):
        beam(m, "bare", (-1.06, -.72, z), (1.0, -.72, z + .03), .05, .08, bevel=0, tint="tan")
    with m.along((.95, -.69), (-1.02, -.69)):
        box(m, "paint", (.35, -.014, .6), (1.5, 0, 2.06), bevel=0, cut=.5, tint="#ece4cc"), box(m, "ply", (.36, .001, .61), (1.49, .012, 2.05), bevel=0), patches(m, "chips", .37, 1.48, .62, 2.0, .35, -.0145, low=.9)
        bits.words(m, "AGUA 1RO,", .92, 1.9, 1.0, .15, "#2f6a9e", "slab", -.0155), bits.words(m, "CHISME DESPUES", .92, 1.68, 1.05, .12, "#2f6a9e", "slab", -.0155)
        box(m, "varnish", (.72, -.03, .78), (1.06, -.014, 1.18), bevel=.004, tint="tan"), m.quads("chrome", [[(.745, -.035, .805), (1.035, -.035, .805), (1.035, -.035, 1.155), (.745, -.035, 1.155)]], tint="#aebfc4")
    bulkhead_at(m, -.8, -.64, 2.0)
    bits.basin(m, .55, .4, 0, .19, .14, "#d9487a", "#8f958f")


def bulkhead_at(m, x, y, z):
    """A round lamp on a post of its own, looking to +y."""
    beam(m, "bare", (x, y, .4), (x, y, z + .2), .05, .05, bevel=0, tint="tan")
    with m.at(x, y + .025, 0, turn=180):
        bulkhead(m, 0, 0, z, .09, plain=True, back="#8a8678")


def _behind(m):
    """Props against the lean, sacks of lime, a shovel, and the pipe that goes one does not ask where."""
    for x in (-3.9, -1.4, 2.9):
        beam(m, "bare", (x, -1.2, LOW), (x + m.rnd(-.1, .1), -.8, 1.62), .07, .06, bevel=0, tint="tan")
    for x, t in ((-3.05, 0), (-2.6, 12)):
        bits.sack(m, x, -1.0, 0, .4, .48, "#dedccf", t)
    rod(m, "varnish", (2.0, -1.1, .2), (2.1, -.83, 1.5), .016, 5, tint="sand")
    with m.at(2.0, -1.11, 0, tip=-12):
        m.quads("steel", [[(-.11, 0, 0), (.11, 0, 0), (.1, 0, .28), (-.1, 0, .28)], [(.11, .004, 0), (-.11, .004, 0), (-.1, .004, .28), (.1, .004, .28)]], tint="charcoal")
    rod(m, "plastic", (-4.2, -.92, .1), (3.3, -.94, .06), .055, 8, tint="#c9b8a0")
    with m.along((-4.2, -.82), (3.2, -.82)):                              # what the rain throws up against them
        for a, b in ((.0, 3.15), (5.2, 7.4)):
            band(m, "splash", a, b, .16, .5, .9, -.003)
    for x, w in ((-2.8, 2.6), (1.9, 2.4)):
        stain(m, "blot", x, .75, w, .6, .5, .004, "#6a5a44", flat=True)
