"""The outside of Banco Guardia without its street front, which is a model of its own (dens_front.py): three walls, the roof, the pavement before it. The front wall
begins at y 9.5, so everything here ends there, and its foot, its band and its cornice carry on round the corner at the same heights.

The story: the Guardias rolled cigars here until 1961. Their name still stands on the side wall, a door they bricked up shows through the render, and the bank's
caretaker keeps his pigeons on the roof.
"""
import numpy as np

from parts import fittings, gardens, lamps, military, mouldings, props, rooftop, signs_more, steel_more, stone, street, wear, windows
from parts.doors import Door
from parts.roofs import tar
from parts.windows import Window
from shop.solids import beam, box, panel, post, rod, tube

from . import dens_hall
from .dens_front import CREAM, GREEN, SALMON, SILL, TRIM

WEST, EAST, BACK = ((-9, 9.5), (-9, -10)), ((9, -10), (9, 9.5)), ((-9, -10), (9, -10))
LONG, TOP, ROOF = 19.5, 10.92, 10.4
UP = (2.625, 6.875, 11.125, 15.375)          # where the shuttered windows stand along a side, from its left end as seen from outside


def bank(m):
    m.under = "spallbrick"
    pavement(m)
    for way, things in ((WEST, west), (EAST, east)):
        with m.along(*way):
            side(m, LONG, [(x + (.5 if way is WEST else 0), 6.2, shuttered(k, way is WEST)) for k, x in enumerate(UP if way is EAST else UP[::-1])])
            things(m)
    with m.along(*BACK):
        side(m, 18., behind()), at_the_back(m)
    crown(m)
    roof(m)
    dens_hall.hall(m)
    ends(m)


def ends(m):
    """What the street wall covers: the ends of the side walls and of the floors. Through its holes one sees them."""
    look = lambda x0, z0, x1, z1: [(x1, 9.5, z0), (x0, 9.5, z0), (x0, 9.5, z1), (x1, 9.5, z1)]
    for s in (-1, 1):
        x0, x1 = sorted((s * 8.65, s * 9.))
        m.quads("oldbrick", [look(x0, z, x1, min(z + .6, TOP)) for z in np.arange(.05, TOP, .6)], tint="#e6d8cc")
    m.quads("cement", [look(x, 10.2, x + 1.73, ROOF) for x in np.arange(-8.65, 8.6, 1.73)], tint="#8d8678")


def shuttered(k, west):
    """The windows over the lane: some with a leaf or both shut, as the offices behind them are used or not."""
    return Window(1.1, 2.2, "casement", (1, 3), trim=TRIM, case="band", wide=.1, shutters="louvre", shade=GREEN, pitch=.07, room="office", age=.8, plain=k % 2 == west)


def pavement(m):
    """The concrete the house stands on, and in front the pavement with a kerb."""
    for lo, hi, hide in (((-9.4, -10.3, -.6), (9.4, 9.45, .12), "fb"), ((-9.4, 9.45, -.6), (9.4, 11.57, .11), "kb")):
        box(m, "concrete", lo, hi, bevel=.015, cut=2., hide=hide, tint="#b5ada0")
    for k, x in enumerate(np.linspace(-9.38, 9.38, 15)[:-1]):
        for j, (y0, y1) in enumerate(((9.46, 10.42), (10.43, 11.38))):
            box(m, "concrete", (x + .005, y0, .06), (x + 1.335, y1, .12), bevel=.006, hide="b", tint="#c2b9a8", vary=.06)
    for x in np.linspace(-9.38, 9.38, 11)[:-1]:
        box(m, "stone", (x + .004, 11.385, .0), (x + 1.872, 11.6, .125), bevel=.02, hide="b", tint="#aca592", vary=.06)


# the walls ----------------------------------------------------------------------------------------------------

def side(m, long, things):
    """A wall in the three colours of the front, with the same ledges, its windows, and its inner face over the roof."""
    holes = [u.hole(x, z) for x, z, u in things]
    coloured(m, long, holes)
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m)
    ledges(m, long, holes)
    m.grid("stucco", [[(x, .35, z) for x in np.linspace(long, 0, 12)] for z in (ROOF - .02, ROOF + .2, TOP)], tint="#d6cba8")
    wear.patches(m, "spallbrick", .7, long - .7, .05, 4.1, .3, holes=holes, low=.5, big=1.)
    wear.patches(m, "spallbrick", .7, long - .7, 5., 10.1, .22, holes=holes, low=.1, big=1.)
    wear.band(m, "splash", 0, long, .05, .9, .8, holes=holes), wear.band(m, "streaks", 0, long, 10.2, 2.2, .7, holes=holes)
    wear.band(m, "streaks", 0, long, 4.76, .4, .5, holes=holes)


def crown(m):
    """The cornice and the coping in one piece round three sides, so that they turn the two back corners as a mason would turn them."""
    with m.along(*BACK):
        mouldings.cornice(m, [(0, LONG), (0, 0), (18, 0), (18, LONG)], 10.22, .42, .42, tint=TRIM, age=.7, steps=1)
        mouldings.coping(m, [(.175, LONG), (.175, .175), (17.825, .175), (17.825, LONG)], TOP, .47, .1, "flat", tint="#d8cfb8")


def coloured(m, long, holes):
    """The render in its three colours, cut out for the openings."""
    for z0, z1, tint in ((.05, SILL, SALMON), (SILL, 4.3, CREAM), (4.3, 4.8, SALMON), (4.8, TOP, CREAM)):
        mine = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes if h[1] < z1 and h[3] > z0]
        panel(m, "stucco", [(0, z0), (long, z0), (long, z1), (0, z1)], mine, 0, 1.1, tint=tint)


def ledges(m, long, holes):
    """The front's ledges carried on, each stopping short of an opening in its way."""
    for z, h, out, kind in ((.03, .16, .07, "base"), (SILL - .1, .1, .075, "sill"), (4.22, .1, .09, "cap"), (4.78, .13, .12, "shelf")):
        for a, b in wear.free(0, long, [(o[0] - .1, o[2] + .1) for o in holes if o[1] - .1 < z + h and o[3] > z]):
            mouldings.moulding(m, [(a, 0), (b, 0)], kind, z, h, out, tint="#a9a294" if z < .1 else TRIM, joint=2.2, ends=True)


def west(m):
    """The side that the sun gets in the evening: the old factory's name, and the door its workers used, bricked up since."""
    signs_more.painted(m, "TABACOS|GUARDIA", 9.9, 2.62, .72, "slab", "#7b3f35", second="hechos a mano desde 1911", left=.8, field="#d9c592")
    bricked_up(m, 16.8)
    cable_run(m, [(0, 4.95), (19.2, 4.95)], 3)
    for x, z in ((3.1, 2.6), (14.6, 2.6)):
        fittings.vent(m, x, 0, z, .7, .42, "grille")
    lamps.gooseneck(m, 9.9, 0, 4.55, .6, .17, GREEN)
    street.camera(m, .5, 0, 4.1, "box", turn=-60)
    for x, z, h in ((6.2, 4.1, 2.1), (13.2, 9.6, 2.)):
        military.cracks(m, x, z - h / 2, h, y=-.006, strength=.8)
    gardens.weeds(m, LONG, .3, plain=True)
    rooftop.split(m, 18.6, 5.15)


def bricked_up(m, x, w=1.15, h=2.5):
    """A doorway closed with bricks that nobody rendered, under its old lintel."""
    box(m, "oldbrick", (x - w / 2, -.004, .12), (x + w / 2, .05, h), bevel=0, hide="flrtb", tint="#e6d8cc")
    for s in (-1, 1):
        box(m, "stone", (x + s * (w / 2 + .09) - .09, -.045, .1), (x + s * (w / 2 + .09) + .09, .01, h), bevel=.015, hide="f", tint="#cabf9f")
    box(m, "stone", (x - w / 2 - .25, -.06, h), (x + w / 2 + .25, .01, h + .24), bevel=.02, hide="f", tint="#cabf9f")
    wear.stain(m, "drip", x, h, 1.2, 1.1, .7, y=-.05)


def cable_run(m, line, count):
    """Cables clipped along the wall, every one put up by somebody else."""
    for k in range(count):
        pts = [(x, -.02 - .008 * k, z + .035 * k - m.rnd(0, .03)) for (a, b), (c, d) in zip(line, line[1:]) for x, z in zip(np.linspace(a, c, 9), np.linspace(b, d, 9) - np.tile([0, .03], 5)[:9])]
        tube(m, "rubber", pts, .009, 4, end="none", tint="#d8d2c2" if k == 1 else "#3a3835")


def east(m):
    """The side of the lane where deliveries come: meters, a valve for the fire brigade, bills."""
    fittings.meter(m, 3.2, 0, 1.6, top=4.2, foot=.1), fittings.meter(m, 3.9, 0, 1.6, top=4.2, foot=.1, plain=True)
    street.fire_valves(m, 12.6, 0, 0, 2.5)
    signs_more.posted(m, 8.2, 1.75, 2.6, 1.4, 6)
    signs_more.notice(m, "no_parking", 15.2, 2.3, .5, hold="plate")
    fittings.downpipe(m, 18.9, 0, .15, 10.1, out=.3, tint="#cfc6ae", plain=True), fittings.downpipe(m, .6, 0, .15, 10.1, out=.3, tint="#cfc6ae", plain=True)
    lamps.bulkhead(m, 6.2, 0, 3.6, age=.6)
    for x, z in ((6.2, 5.2), (10.3, 5.2)):
        rooftop.split(m, x, z)
    for x, z, h in ((17.2, 3.9, 2.2), (9.1, 9.7, 1.8)):
        military.cracks(m, x, z - h / 2, h, y=-.006, strength=.8)


def behind():
    """What the back wall has: a steel door for the vans, windows with bars, old shutters above."""
    barred = dict(case="band", wide=.08, trim=TRIM, extra=windows.bars(), room="papered", age=.9)
    upper = dict(case="band", wide=.1, trim=TRIM, shade=GREEN, pitch=.08, room="poor", age=.9, plain=True)
    return [(3.1, 2., Window(1., 1.1, "casement", **barred)), (14.9, 2., Window(1., 1.1, "casement", **barred)), (7.2, .12, Door(1.1, 2.15, "flush", "#5b605e", trim="#8d8f8c", case="none", step=True, knob="lever")),
            (3.1, 6.4, Window(1.1, 1.9, shutters="louvre", **upper)), (7.2, 6.4, Window(1.1, 1.9, **upper)), (11.2, 6.4, Window(1.1, 1.9, shutters="louvre", **upper)),
            (14.9, 6.4, Window(1.1, 1.9, extra=windows.cooler, **upper))]


def at_the_back(m):
    """The bins, the lamp over the steel door, an intercom, the chair of the man who waits for the van, pipes, a ladder to the roof."""
    lamps.bulkhead(m, 7.2, 0, 2.75, age=.8), street.camera(m, 8.6, 0, 3.1, "box", turn=50), street.intercom(m, 8.05, 0, 1.35, slot=False)
    fittings.downpipe(m, .5, 0, .1, 10.1, out=.3, tint="#cfc6ae", plain=True), fittings.downpipe(m, 17.5, 0, .1, 10.1, out=.3, tint="#cfc6ae", plain=True)
    for k, x in enumerate((10.1, 10.85)):
        street.wheelie_bin(m, x, -.42, .1, 6 * k, ajar=12. * k, number=str(k + 1))
    for x, z in ((5.2, 3.1), (12.2, 5.2), (13.3, 5.2)):
        rooftop.split(m, x, z)
    rooftop.runs(m, ((9.6, 0, .2), (9.6, 0, 4.1), (12.4, 0, 4.1), (12.4, 0, 5.2)), 3)
    signs_more.notice(m, "notice", 6.2, 1.7, .32, hold="paper")
    military.cracks(m, 10.6, 8.1, 2.4, y=-.006, strength=.8)
    wear.stain(m, "soot", 5.2, 3.9, 1.2, 1.1, .4)
    gardens.fig(m, 2.4, 3.2, .7, plain=True)


# the roof -----------------------------------------------------------------------------------------------------

def roof(m):
    """Felt with puddles behind the parapet, what cools the hall, a skylight, a tank, and the caretaker's loft."""
    with m.at(0, 0, ROOF):
        tar(m, np.array([(-8.66, -9.66), (8.66, -9.66), (8.66, 9.5), (-8.66, 9.5)]), None, .6)
        for x, y, w, d in ((-3., 5.5, 2.2, 1.3), (4.8, -1.2, 1.7, 1.1), (-6., -6.5, 1.5, 1.)):
            rooftop.puddle(m, x, y, .004, w, d)
        for x, y in ((3.2, 5.2), (4.4, 5.2)):
            with m.at(x, y):
                rooftop.condenser(m)
        with m.at(-1.2, .6):
            rooftop.skylight(m, 1.6, 2.4, on="tar")
        with m.at(6.6, -7.2):
            rooftop.tank(m, "steel", .8, 1.3, .9)
        with m.at(-5.2, 1.8):
            rooftop.hatch(m, ajar=0.)
        with m.at(1.9, -5.):
            rooftop.stack(m, "mushroom", on="tar")
        with m.at(7.2, 1.2):
            rooftop.vent(m, on="tar")
        loft(m, -6.2, -5.4)


def loft(m, x, y, w=2.3, d=1.25, h=1.7):
    """The caretaker's pigeons: a box of old shutters and boards on blocks, with wire in front, a landing board, and their opinion of the roof all round it."""
    with m.at(x, y, 0, turn=-12):
        for sx, sy, more in ((-1, -1, 0), (-1, 1, .25), (1, -1, 0), (1, 1, .25)):
            box(m, "cinder", (sx * (w / 2 - .2) - .2, sy * (d / 2 - .12) - .1, 0), (sx * (w / 2 - .2) + .2, sy * (d / 2 - .12) + .1, .2), bevel=.006, hide="b")
            post(m, "bare", sx * (w / 2 - .04), sy * (d / 2 - .04), .2, h + more, .07)
        box(m, "ply", (-w / 2, -d / 2, .2), (w / 2, d / 2, .24), bevel=.003)
        for k in range(7):          # boards of every colour round three sides
            z = .24 + k * .21
            tint = m.pick((GREEN, "#cfc6ae", SALMON, "#8a857a", "#5d87a0"))
            box(m, "paint", (-w / 2, -d / 2 - .02, z), (w / 2, -d / 2, z + .2), bevel=.003, tint=tint), box(m, "paint", (-w / 2 - .02, -d / 2, z), (-w / 2, d / 2, z + .2), bevel=.003, tint=tint)
            box(m, "paint", (w / 2, -d / 2, z), (w / 2 + .02, d / 2, z + .2), bevel=.003, tint=m.pick((GREEN, "#cfc6ae", "#8a857a")))
        m.quads("mesh", [[(w / 2, d / 2, .24), (0, d / 2, .24), (0, d / 2, h + .2), (w / 2, d / 2, h + .2)]], tint="#9a9a94")
        for z in (.75, 1.2):
            box(m, "ply", (-w / 2, -d / 2, z), (w / 2, d / 2 - .25, z + .02), bevel=0)
        for k in range(3):
            box(m, "gloss", (-w / 2 + .03 + k * .36, d / 2 - .01, .24), (-w / 2 + .36 + k * .36, d / 2 + .015, h + .2), bevel=.004, tint=(GREEN, "#cfc6ae", GREEN)[k])
        box(m, "bare", (-w / 2, d / 2 + .02, .62), (-.1, d / 2 + .34, .65), bevel=.003)
        with m.at(0, 0, h + .12, tip=10):
            m.both("zinc", [[(a, b, .012 * (i % 2)) for i, a in enumerate(np.linspace(-w / 2 - .15, w / 2 + .15, 21))] for b in np.linspace(-d / 2 - .15, d / 2 + .2, 3)], tint="#b9b3a6")
        for px, py, pz, t in ((-.9, d / 2 + .2, .65, 20), (-.5, d / 2 + .16, .65, -60), (.5, .1, .24, 80), (.8, -.2, .77, 10), (.3, -.1, 1.22, 200), (.2, 1.5, 0, 140), (1.3, 1.9, 0, -20), (-.7, 0, h + .2, 60)):
            pigeon(m, px, py, pz, t)
        rooftop.mess(m, 3., 2., on="tar", much=1.)
        props.prop(m, "sack_cement", 1.7, -.2, 0, 30, light=True), props.prop(m, "bucket", 1.5, .6, 0, light=True)


def pigeon(m, x, y, z, turn, s=1.):
    """A pigeon, good from a few metres off: body, neck, head, tail, feet. 120 triangles."""
    tone = m.pick(("#7f8790", "#9aa0a6", "#5b626b", "#d9d6cf"))
    with m.at(x, y, z + .045, turn=turn, size=s):
        tube(m, "canvas", [(0, -.13, .07), (0, -.08, .075), (0, 0, .07), (0, .07, .085), (0, .1, .13), (0, .11, .165), (0, .125, .18), (0, .15, .18)], np.array([.012, .035, .062, .055, .032, .024, .026, .006]), 7, tint=tone)
        box(m, "canvas", (-.03, -.2, .062), (.03, -.07, .072), bevel=0, tint="#3f444a")
        for sx in (-1, 1):
            rod(m, "plastic", (sx * .02, .01, -.045), (sx * .02, 0, .03), .004, 4, end="none", tint="#b5533f")
            beam(m, "canvas", (sx * .045, .05, .09), (sx * .03, -.14, .075), .012, .05, bevel=0, tint="#4a5058")
