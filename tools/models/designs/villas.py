"""The villas of Islas del Sol, eight of them: rich people's houses over the beaches, the front to the street and a pool to the sea.

Each lot is 20 m wide by 24 deep: the floor at .3, the upper one at 3.7, the front door in the middle, the pool behind between y = -10.4 and -5.8. All stand on a
terrace whose walls go down three metres, because the hills fall away under them. What they share is in villas_shell.py (walls, windows, roofs, lamps), villas_ground.py
(terrace, pools, beds), villas_gardens.py (palms, planted beds, climbers, ways in) and villas_things.py (what stands about), and by the way a house is built in
villas_timber.py, villas_masonry.py, villas_glass.py, villas_bends.py (round walls), villas_airfield.py (the pilot's toys) and villas_ruin.py (neglect). This file draws the
first; the others have one each: villas_plantation, _spanish, _modern, _coral, _deco, _sixties and _old.

    01 the old Bermudian house   columns two floors high, a stepped white roof, a moon gate      pale blue, white, navy     kept by a housekeeper of forty years
    02 the plantation house      galleries all round with fretwork, a belvedere                  pink, white, bottle green  dressed for a wedding
    03 the tile maker's house    a square tower, arches, an iron balcony, a tiled stair          limewash, ochre, cobalt    clay tiles and blue ones everywhere
    04 number 21                 a white box that hangs over the terrace, slabs, timber screens  white, teak, black         nothing out of place
    05 the diver's house         two stone pavilions under thatch, big louvred doors             coral, timber, turquoise   full of what the sea gave him
    06 the captain's house       round corners, portholes, a stair tower, ship's rails           mint, ivory, signal red    a liner run aground
    07 the pilot's house         a folded roof over glass, pierced blocks, a rubble chimney      cream, orange, turquoise   nothing changed since 1962
    08 the heirs' house          two wings and a double loggia, clay tiles, blue shutters        yellow, blue               shut up, and the garden has come in
"""
import math

import numpy as np

from parts import arcades, furniture, gardens, mouldings, planting, roofs, stone, tops
from parts.doors import Arch
from parts.wear import band, stain
from shop.order import model
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, sweep

from .villas_gardens import climbing, planted, trees
from .villas_ground import bed, fig, hedge, oblong_pool, pool_in, pool_lamps, pot, retaining, rose, way_up
from .villas_shell import (EAVE, EDGE, FLOOR, HALF, LOT, SEA, UPPER, Glazed, arched, block, capped, column, corner_stones, downpipe, flags, front_door, gather, hipped, lantern, ledge, row,
                           sides, style, wall, words)
from .villas_things import bins, chair, chimney, cooler, drum, gas, mast, meters, sunbed, table, telescope

HAINT = "#bcdcec"                                                # the blue of a porch ceiling, which no wasp will build on
RIM = .28                                                        # how wide the coping of the terrace is: floors begin inside it


@model("sol_villa_{:02d}", (1,), dirt=.5)
def bermudian(m, n):
    """Shipping money, three generations old. The roof is whitewashed every spring, for it catches the drinking water, and nothing has been added since."""
    blue, white, navy = "#b4cfe2", "#f2f0ea", "#27405f"
    retaining(m, "ashlar", "#eee9dc", coping="#ece4d2", age=.4, weeps=3.)
    fig(m, LOT[3], LOT[0], [(3.5, -3, 5., 2.9, .8), (16, -2.6, 3.2, 2.5, .7)]), fig(m, LOT[1], LOT[2], [(9, -3, 4., 2.6, .6)])
    _walls(m, blue, white, navy)
    _great_porch(m, white, navy)
    _loggia(m, white)
    white_roof = style("stepped", white, white, age=.2)
    _watermarks(m, hipped(m, white_roof, -7.7, -.4, 7.7, 11.65, EAVE, 2.75, .45))
    chimney(m, 8.15, 4.6, .2, 10.65, .8, 1.15, blue, trim=white, steps=((4.9, .0, .55), (5.25, 0, .4), (5.6, 0, .25), (5.95, 0, .12)))
    _rain_catch(m, white)
    chimney(m, -5.9, 4.9, 8., 10.65, .7, 1.1, blue, trim=white)
    _kitchen_wing(m, blue, white, navy, white_roof)
    _moon_gate(m, blue, white, navy)
    _terrace(m, white, navy)
    _buttery(m, blue, white, navy)
    _garden(m)
    gather(m, varnish=("gloss", None))


def _walls(m, blue, white, navy):
    """Five windows across, two rows of them, the door in the middle; glass doors to the terrace behind."""
    ring = block(-7.7, -.4, 7.7, 9.)
    front, left, back, right = sides(ring)
    low, high = Glazed(1.15, 2.3, two=True, panes=(3, 4), shut=navy, trim=white), Glazed(1.1, 1.8, two=True, panes=(3, 4), shut=navy, trim=white)
    way_in = Arch(1.8, 3.02, None, "stucco", blue, .24, None, 14, lambda m, u: (front_door("#dfb545", white)(m, u), stone.archring(.26, .06, "plain", tint=white)(m, u)))
    across = (1.93, 4.78, 10.62, 13.47)
    wall(m, *front, row(across, .62, low) + [(7.7, FLOOR, way_in)] + row(across, 4.35, high) + [(7.7, UPPER, Glazed(1.3, 2.35, panes=(2, 4), kick=.5, shut=navy, trim=white))], tint=blue, age=.15)
    wall(m, *left, row((1.95, 4.7, 7.45), 4.35, high) + [(1., .9, Glazed(.8, 1.5, two=True, panes=(2, 4), trim=white))], tint=blue, age=.25)
    wall(m, *right, [(x, z, u) for x in (1.93, 7.47) for z, u in ((.62, low), (4.35, high))], tint=blue, age=.2)
    out = arched(1.5, 2.75, blue, white, .12, leaves=2, panes=(2, 4), kick=.45)
    upper = Glazed(1.35, 2.3, panes=(2, 4), kick=.45, trim=white)
    wall(m, *back, row((4.7, 7.7, 10.7), FLOOR, out) + row((1.87, 13.53), .62, low) + row((4.7, 7.7, 10.7), UPPER, upper) + row((1.87, 13.53), 4.35, high), tint=blue, age=.3)
    corner_stones(m, ring, FLOOR, EAVE - .1, tint=white)
    for (a, b), x in ((back, .3), (back, 15.1), (right, 9.15)):
        with m.along(a, b):
            downpipe(m, x, FLOOR, EAVE - .02, .04, white, reach=.3)
    ledge(m, ring, UPPER - .2, .16, .05, white)


def _watermarks(m, slopes):
    """What the rain has drawn on the whitewash since the spring: grey lines down every slope, and lichen where it waits behind the ridges of mortar. The steps are a hand's
    breadth apart and a thumb high, so a sheet of dirt can lie over them."""
    with m.at(0, 5.625, turn=90):
        for corners, much in zip(slopes, (.95, .8, .55, .95)):   # the front has had its new coat already
            with roofs.laid(m, corners) as flat, m.at(0, 0, .042, tip=-90):
                for top, high in ((6.6, 1.9), (4.9, 2.5), (2.6, 2.)):
                    a, b = tops.span(flat, top)
                    if b - a > .8:
                        band(m, "streaks", a + .15, b - .15, top, high, much * m.rnd(.8, 1.1))
                a, b = tops.span(flat, 1.5)
                for x in np.arange(a + .6, b - .6, 1.1):
                    stain(m, m.pick(("moss", "blot", "moss")), x + m.rnd(-.3, .3), m.rnd(1., 1.7), m.rnd(.7, 1.3), m.rnd(.35, .7), much * m.rnd(.5, 1.))


def _rain_catch(m, white):
    """Low ridges of mortar that lead the rain down the roof to the pipes of the cistern, a hatch for the man who whitewashes it, and a rod for the lightning."""
    k, low = 2.75 / 6.025, EAVE + .01
    at = lambda x, y: (x, y, low + (7.7 - abs(x)) * k if abs(x) > abs(y - 5.625) + 1.675 else low + (6.025 - abs(y - 5.625)) * k)
    for a, b in ((at(-7.2, 11.3), at(7.3, 11.75)), (at(7.2, -.1), at(-7.5, -.5)), (at(7.3, -.2), at(7.75, 11.6)), (at(-7.3, 11.4), at(-7.75, -.3))):
        beam(m, "stone", (a[0], a[1], a[2] + .05), (b[0], b[1], b[2] + .05), .16, .13, bevel=.02, cut=4., hide="b", tint=white)
    with m.at(2.2, 1.9, at(2.2, 1.9)[2], tip=math.degrees(math.atan(k))):
        box(m, "stone", (-.45, -.45, -.1), (.45, .45, .16), bevel=.02, hide="b", tint=white), box(m, "gloss", (-.38, -.38, .16), (.38, .38, .2), bevel=.01, hide="b", tint="silver")
    lathe(m, "steel", [(.05, 0), (.016, .1), (.016, .62), (.05, .66), (.05, .74), (.012, .78), (0, 1.)], 1.2, 5.6, 9.93, 7, limit=60, tint="charcoal")


def _great_porch(m, white, navy):
    """Six columns as high as the house, a chequered floor, a small iron balcony over the door."""
    flags(m, -7.72, 9., 7.72, EDGE - RIM, size=(.68, .68), tint="#eeeae0", second="#8b9fb2", bond=0, vary=.05)
    way_up(m, 4.4, tint="#efe9dc", splay=.14)
    spots = (7.3, 4.35, 1.6, -1.6, -4.35, -7.3)
    for x in spots:
        column(m, x, 11.35, FLOOR, 6.72, .27, white, seg=16)
    for s in (1, -1):
        mouldings.blocks(m, "stone", [(s * 7.3 - .2, 9., FLOOR)], [(s * 7.3 + .2, 9.1, 6.72)], "flr", white)
    beam = [(-.24, 0), (.24, 0), (.24, .2), (.27, .2), (.27, .4), (.36, .5), (.36, .58), (-.24, .58)]
    sweep(m, "stone", beam, [(7.3, 9., 6.72), (7.3, 11.35, 6.72), (-7.3, 11.35, 6.72), (-7.3, 9., 6.72)], cut=3., limit=50, tint=white)
    arcades.boarded(m, -7.1, 9., 7.1, 11.15, 7.06, HAINT, .28)
    with m.along((1.5, 9.), (-1.5, 9.)):
        box(m, "stone", (-.1, -1.05, UPPER - .202), (3.1, 0, UPPER - .03), bevel=.02, hide="f", tint=white)
        mouldings.consoles(m, (.2, 2.8), UPPER - .2, .85, h=.36, out=.7, w=.16, tint=white)
    for a, b in (((1.52, 9.), (1.52, 9.98)), ((1.52, 9.98), (-1.52, 9.98)), ((-1.52, 9.98), (-1.52, 9.))):
        arcades.ironrail(m, a, b, UPPER - .04, .95, navy, .13)
    with m.along((7.7, 9.), (-7.7, 9.)):
        for x in (-1.42, 1.42):
            lantern(m, 7.7 + x, -.02, 2.2, 1.2)
    lantern(m, 0, 10.3, 5.15, 1.7, hung=1.4)
    for x in (3., -3.):
        pot(m, x, 11.3, "buttonwood", 1.05, "bowl", .74, .6, "white")
    for x0, x1 in ((4.8, 6.85), (-6.85, -4.8)):                  # periwinkles in long stone troughs, where the steps do not come up
        bed(m, x0, 11.14, x1, 11.56, .34, tint=white, edge=.06)
        gardens.tuft(m, "periwinkle", [(x, 11.35 + m.rnd(-.06, .06), FLOOR + .22) for x in np.linspace(x0 + .2, x1 - .2, 8)], .5, 4)
    for x, turn in ((6.35, 14), (5.15, -12)):
        chair(m, x, 9.75, turn, "white", navy)
    drum(m, 5.75, 9.75, .26, .5, white)
    flags(m, 7.72, 9., HALF - RIM, EDGE - RIM, size=(.68, .68), tint="#eeeae0", vary=.05), flags(m, RIM - HALF, 7.4, -7.72, 8.6, tint="#d9cfb8")


def _loggia(m, white):
    """A low porch behind, with a balcony all along its top."""
    ring = [(-5.55, -.4), (-5.55, -2.95), (5.55, -2.95), (5.55, -.4)]
    for x in np.linspace(-5.35, 5.35, 6):
        column(m, x, -2.75, FLOOR, 3.18, .15, white, seg=10)
    beam = [(-.3, 0), (.0, 0), (.0, .26), (.07, .32), (.07, .46), (-.3, .46)]
    sweep(m, "stone", beam, [(*p, 3.18) for p in ring], cut=3., limit=50, tint=white)
    arcades.boarded(m, -5.3, -2.7, 5.3, -.4, 3.4, HAINT, .3)
    flags(m, -5.24, -2.64, 5.24, -.4, UPPER - .06, (.5, .5), "#e9dfc9")
    m.quads("stone", [[(-5.3, -2.67, UPPER - .072), (5.3, -2.67, UPPER - .072), (5.3, -.38, UPPER - .072), (-5.3, -.38, UPPER - .072)]], tint="#7d7568")          # under the finger left open along the kerb
    arcades.balusters(m, [(x + .14 * (x < 0) - .14 * (x > 0), y + .14 * (y < -1)) for x, y in ring], UPPER - .08, .84, .33, 2.75, white)
    for x in (-2.1, 2.1):
        with m.along((-7.7, -.4), (7.7, -.4)):
            lantern(m, 7.7 + x, -.02, 2.2, 1.05)
    table(m, 2.3, -1.65, 1.5, .8, stuff="gloss", tint="white")
    for k, (x, turn) in enumerate(((1.9, 0), (2.75, 0), (1.85, 180), (2.7, 176))):
        chair(m, x, -1.65 - .62 * (1 if turn == 0 else -1), turn, "white", "#27405f")


def _kitchen_wing(m, blue, white, navy, roof):
    """One floor at the side for the kitchen, with its own door, and behind it the coolers, the gas and the bins."""
    out, y0, y1, foot, head = -9.74, 1.4, 7.4, 3.05, 4.15
    small, fall = Glazed(.9, 1.25, two=True, panes=(2, 4), trim=white, shut=navy), (head - foot) / 2.25
    wall(m, (out, y1), (out, y0), [(1.5, 1.2, small), (4.5, 1.2, small)], z1=3.14, tint=blue, age=.3)
    low, high = foot + .3, foot + .3 + fall * 2.04
    door = Glazed(.95, 2.15, leaves=1, panes=(2, 2), kick=1., trim=white, sash=navy)
    wall(m, (-7.7, y1), (out, y1), [(1., 1.2, small)], top=[(2.04, low), (0, high)], tint=blue, age=.2)
    wall(m, (out, y0), (-7.7, y0), [(1.1, FLOOR, door)], top=[(2.04, high), (0, low)], tint=blue, age=.3)
    with m.along((-7.7, y1), (out, y1)):
        capped(m, [(0, high), (2.04, low)], tint=white), box(m, "stone", (1.99, -.055, low - .42), (2.3, .25, low + .1), bevel=.015, tint=white)
    with m.along((out, y0), (-7.7, y0)):
        capped(m, [(0, low), (2.04, high)], tint=white), box(m, "stone", (-.26, -.055, low - .42), (.05, .25, low + .1), bevel=.015, tint=white)
    tops.slope(m, roof, [(-9.95, y1 - .1, foot), (-9.95, y0 + .1, foot), (-7.7, y0 + .1, head), (-7.7, y1 - .1, head)], .25)
    flags(m, RIM - HALF, -.4, -7.7, y0, FLOOR + .015, tint="#d9cfb8")
    cooler(m, -9.24, -.05), cooler(m, -9.24, -1.1), gas(m, -8., 1.1, 1), bins(m, -9.38, -1.95, -90, ("bottle", "navy"))
    with m.along((-7.7, 1.4), (-7.7, -.4)):
        meters(m, .62)
    with m.along((out, y1), (out, y0)):                          # fig has crept up between the windows from the wall below
        for x, wide, high, cover in ((-.02, 6.05, .95, .9), (2.52, .95, 2.8, .9)):
            with m.at(x, -.012, FLOOR):
                gardens.fig(m, wide, high, cover, True)


def _moon_gate(m, blue, white, navy):
    """The round gate that every old house of Bermuda has: a couple who step through it hand in hand are safe for life. The house has its name from the sea."""
    with m.along((9.72, 8.9), (7.7, 8.9)):
        edge = [(0, FLOOR), (2.02, FLOOR), (2.02, 2.95), (1.55, 2.95), (1.01, 3.14), (.47, 2.95), (0, 2.95)]
        plate(m, "stucco", edge, .34, [circle(.86, 24, 1.01, 1.28)], y=0, limit=30, tint=blue)
        round_ = [(1.01 + .93 * math.cos(a), -.0, 1.28 + .93 * math.sin(a)) for a in np.radians(np.arange(24) * 15)]
        sweep(m, "stone", [(-.1, -.02), (.1, -.02), (.1, .05), (-.1, .05)], round_, up=(0, -1, 0), closed=True, cut=9., limit=50, tint=white)
        sweep(m, "stone", [(.06, 0), (.06, .09), (-.4, .09), (-.4, 0)], [(x, 0, z) for x, z in edge[2:][::-1]], cut=9., limit=50, tint=white)
        words(m, "WHITECAP", .84, 2.57, .2, "slab", navy, fit=1.24)
        climbing(m, [(1.94, -.06, FLOOR), (1.99, -.08, 1.5), (1.97, -.08, 2.7), (1.6, -.02, 3.14), (.8, -.02, 3.16)], thick=.21, share=.45, wall=False)
    way_up(m, 1.5, 8.69, tint="#efe9dc", splay=.0)
    with m.at(0, 0, FLOOR):                                      # the path to it from the street runs between two strips of green
        for x0, x1 in ((7.74, 8.0), (9.38, 9.7)):
            planting.carpet(m, [(x0, 9.1), (x1, 9.1), (x1, 11.66), (x0, 11.66)], "periwinkle", 1.8, plain=True)
    flags(m, 7.7, -.4, HALF - RIM, 9., tint="#d9cfb8")
    with m.along((7.7, -.4), (7.7, 9.)):
        climbing(m, [(3.66, -.05, FLOOR), (3.68, -.08, 1.9), (3.5, -.1, 3.2), (3.25, -.1, 4.3), (3.1, -.1, 5.6)], [(3.6, -.1, 2.9), (4.15, -.1, 3.8), (4.25, -.1, 5.)], thick=.42, share=.5, each=46)


def _terrace(m, white, navy):
    """A long pool, four beds under two square umbrellas, and a stone rail along the edge."""
    pool_in(m, oblong_pool(-6.1, -10.25, 3.7, -6.35), -HALF + RIM, SEA + RIM, HALF - RIM, -.4, "lawn", None, .1, tint="#efe8d8", band="navy", steps=(-6.1, -8.3))
    pool_lamps(m, [(-3.5, -6.36, 180), (1.2, -6.36, 180)]), rose(m, -1.2, -8.3, 1.35, ("#f4f0e2", "navy"), turn=22.5)
    with m.at(3.2, -8.9, .42, turn=-90):
        furniture.pool_ladder(m)
    for x in (-5.5, -4.5, -.5, .5):
        sunbed(m, x, -4.55, 180 + m.rnd(-3, 3), navy if abs(x) > 1 else "white", "white", "white" if x < -5 else None, pillow="white" if abs(x) > 1 else navy)
    for x in (-3.55, 1.45):
        furniture.umbrella(m, x, -4.5, FLOOR, 1.25, 2.5, "square", ("white",), plain=True), drum(m, x + .5, -5.15, tint="white")
    run = [(-9.82, -2.9), (-9.82, -11.82), (9.82, -11.82), (9.82, -2.9)]
    arcades.balusters(m, run[1:3], FLOOR, .88, .36, 3.3, white)
    dinghy(m, -7.75, -7.4, 262)
    mast(m, 5.6, -11.1, 6.4), telescope(m, 4.1, -1.9, 170, UPPER - .06), chair(m, 2.9, -1.5, 160, "white", navy, z=UPPER - .06), chair(m, 1.5, -1.5, 190, "white", navy, z=UPPER - .06)
    drum(m, 2.2, -1.75, z=UPPER - .06)


def _garden(m):
    """Flagstones before the house, clipped hedges round the lawn, and a row of royal palms as old as the money."""
    trees(m, ("royal", -8.8, 10.75, 7.9, 0), ("royal", -9.3, -3.6, 8.1, 70), ("royal", -9.3, -7.3, 7.3, 200), ("royal", -9.3, -11., 7.8, 130), ("royal", 9.3, 7.4, 8., 20))
    planted(m, RIM - HALF, 8.6, -7.72, EDGE - RIM, "show", .95, "r", "#ece4d2", rise=.2)
    planted(m, -7.5, -2.7, -5.75, -.42, "shade", 1., "fr", "#ece4d2"), planted(m, 5.75, -2.7, 7.5, -.42, "yard", 1., "fl", "#ece4d2")
    flags(m, -7.7, -5.5, 6.3, -.4, FLOOR + .015, tint="#dfd6c2"), flags(m, RIM - HALF, -5.5, -7.7, -.4, FLOOR + .015, tint="#d9cfb8")
    hedge(m, (-9.45, -4.1), (-9.45, -11.3), .8, .4), hedge(m, (9.45, -4.9), (9.45, -11.3), .8, .4)
    hedge(m, (9.45, 6.3), (9.45, 8.4), .95, .45), hedge(m, (9.45, -2.9), (9.45, 3.1), .95, .45)


def dinghy(m, x, y, turn=0., tint="#27405f", trim="#f2f0ea"):
    """The boat all the children learned to sail in, keel up on two trestles until the summer. 260 triangles."""
    t, a = np.linspace(0, 1, 9)[:, None], np.radians(np.linspace(-90, 90, 9))[None]
    half, deep = .62 * (1 - .22 * (1 - t) ** 2 - .94 * t ** 3.2) ** .8, .46 * (1 - .15 * t)
    net = np.stack([half * np.sin(a) * (1 + .12 * np.cos(a)), 1.35 - 2.7 * t + 0 * a, .62 + deep * np.cos(a) ** .8 + .1 * t ** 2], -1)
    with m.at(x, y, FLOOR, turn=turn):
        m.grid("gloss", net[::-1, 2:7], tint=tint), m.grid("gloss", net[::-1, :3], tint=trim), m.grid("gloss", net[::-1, 6:], tint=trim)
        m.put("gloss", [(0, 1.35, .7), *net[0]], [(0, k, k + 1) for k in range(1, 9)], tint="#dfb545"), m.put("gloss", net[-1], [(0, k + 1, k) for k in range(1, 8)], tint=trim)
        with m.at(0, 1.36, 0, turn=180):
            words(m, "WHITECAP II", 0, .82, .1, "roman", "#27405f", fit=.8)
        for p, q in zip(net[:-1, 4], net[1:, 4]):
            beam(m, "gloss", p + (0, 0, .02), q + (0, 0, .02), .035, .06, bevel=0, tint=trim)
        for k in (0, 8):
            for p, q in zip(net[:-1, k], net[1:, k]):
                beam(m, "gloss", p, q, .05, .045, bevel=0, tint="#dfb545")
        for v in (-.75, .8):
            beam(m, "gloss", (-.6, v, .58), (.6, v, .58), .07, .07, bevel=0, tint=trim)
            for s in (-1, 1):
                beam(m, "gloss", (s * .45, v, .56), (s * .55, v - .2, 0), .05, .05, bevel=0, tint=trim), beam(m, "gloss", (s * .45, v, .56), (s * .55, v + .2, 0), .05, .05, bevel=0, tint=trim)


def _buttery(m, blue, white, navy):
    """A little tower of a larder from the days before ice, its roof stepped like a pyramid. Now the towels are kept in it, and the pump."""
    x0, y0, x1, y1 = 6.55, -8., 9.05, -5.5
    ring = block(x0, y0, x1, y1)
    front, left, back, right = sides(ring)
    for a, b in (front, back, right):
        wall(m, a, b, [(1.25, 1.55, Glazed(.6, .8, leaves=1, panes=(2, 2), trim=white, shut=navy))] if b != ring[1] else [], z1=2.95, tint=blue, age=.25)
    wall(m, *left, [(1.25, FLOOR, arched(.95, 2.1, blue, white, .1, leaves=1, panes=(2, 3), kick=.9, wood=navy))], z1=2.95, tint=blue, age=.25)
    half, z = 1.25 + .16, 2.9
    with m.at((x0 + x1) / 2, (y0 + y1) / 2):
        for k in range(8):
            r, high = half * (1 - k / 8.6) - .0, .2 + .035 * k
            box(m, "stone", (-r, -r, z), (r, r, z + high), bevel=.025, hide="b" if k else "", cut=3., tint=white)
            z += high - .01
        lathe(m, "stone", [(.16, 0), (.16, .06), (.07, .1), (.14, .2), (.17, .3), (.13, .42), (0, .5)], 0, 0, z, 10, limit=50, tint=white)
