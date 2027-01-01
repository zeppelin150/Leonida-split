"""The pearl divers' houses three to five: a hull for a roof, a house of other people's signs, and one that the storm left half of."""
import math

import numpy as np

from parts import birds, cloth, fittings, furniture_light, household, hulls_more, marine_more, porch, props, rooftop, roofs
from parts.doors import Door
from parts.windows import Window
from shop import letters
from shop.mesh import net_normals
from shop.order import model
from shop.solids import beam, box, lathe, rod

from . import pearl_base as base
from . import pearl_shells as shells
from . import pearl_work as work
from .pearl_base import BACK, EDGE, FLOOR, FRONT, GROUND, UNDER
from .pearl_roofs import lean, pitched, put, tied, tin, underside
from .pearl_walls import Doorway, Hatch, leaf, wall


@model("sol_pearl_diver_house_{:02d}", (3,), dirt=1.1, ground=0.)
def quilla(m, n):
    """La Quilla. The Estrella carried four brothers for thirty years. Nobody had the heart to burn her, so she was rolled over and became the roof."""
    half, high, end = 1.9, 2.66, -2.35
    base.stand(m, mended=((1, 2),), square=((0, 1), (3, 1)), braces=(("back", 0), ("back", 2), ("right", 0)))
    base.platform(m)
    base.porch_floor(m, tint="silver")
    porch.deck(m, -4.3, BACK - .04, half, end, FLOOR, "x", joists=False, wide=.23, age=.9)
    porch.deck(m, -4.3, end, -half, FRONT - .055, FLOOR, "x", joists=False, wide=.23, age=.9)
    base.stair(m, tint="silver", hand="rope")
    estrella(m, high)
    gold = dict(trim="oxblood", age=.6)
    wall(m, (half, FRONT), (-half, FRONT), [(0, high + .25), (2 * half, high + .25)], [(None, None, None, None, "up", "mustard")],
         [(1.05, .9, Window(1.05, 1.15, "casement", trim="oxblood", plain=True, shade="cream")), (2.85, 0, Door(.9, 2.04, "panel", "oxblood", trim="oxblood", plain=True))], **gold)
    wall(m, (-half, FRONT), (-half, end), [(0, high), (FRONT - end, high)], [(None, 3.2, None, None, "up", "mustard"), (3.2, None, None, None, "raw", None)],
         [(4.2, .9, Hatch(.9, .9, "pair", "oxblood"))], ends=(0, 1), **gold)
    _behind(m, -half, end, FLOOR + high)
    wall(m, (-half, end), (half, end), [(0, high + .1), (2 * half - .3, high + .1), (2 * half - .12, 2.52), (2 * half, 2.52)], [(None, 1.9, None, None, "raw", None), (1.9, None, None, None, "up", "mustard")],
         [(1.1, 0, Door(.85, 1.95, "plank", "sky", trim="oxblood", plain=True)), (2.8, 1., Hatch(.8, .8, "top", "oxblood", "oxblood"))], ends=(0, 1), **gold)
    aisle(m, half, end)
    loft(m, half)
    lean(m, -half - .1, half + .1, FRONT + .02, EDGE - .1, 2.5, 2.24, tin("#b9bcb4", mix=(("rust", None, .5),)), (-half, .3, half), .3, tint="silver")
    base.rails(m, "net")
    base.rails(m, "poles", [((-4.18, FRONT), (-4.18, BACK + .1)), ((-4.18, BACK + .1), (-.1, BACK + .1))], tint="silver")
    quilla_things(m, half, end)
    quilla_below(m)


def _behind(m, x, y, top):
    """What one sees of the port wall from the back: a strip behind its corner board, and its inner face and its top where they stand out beside the narrowing hull."""
    far, low = y + 1.5, FLOOR - .05
    m.quads("bare", [[(x - .034, y - .014, low), (x + .01, y - .014, low), (x + .01, y - .014, top), (x - .034, y - .014, top)],
                     [(x + .002, y, top - .3), (x + .002, far, top - .3), (x + .002, far, top), (x + .002, y, top)],
                     [(x - .024, y, top), (x + .002, y, top), (x + .002, far, top), (x - .024, far, top)]], tint="#f2eee6")


def estrella(m, high):
    """The boat, keel up: her transom with her name on its head looks down on the porch, her bow hangs over the back door."""
    k = 1.7                                     # drawn smaller and blown up, which makes her planks as thick as a nine metre boat's
    long, free = 8.9, 1.62
    with m.at(0, FRONT + .42 - long / 2, FLOOR + high - .04 + free, lean=180), m.at(turn=180):
        with m.at(size=k):
            her = hulls_more.skiff(m, long / k, 4.5 / k, "sky", "#9fb0ac", "oxblood", strakes=5, thwarts=(.84,), ribs=7, age=.85, free=free / k, up=.42 / k, aft=0., low=.3, draught=.12 / k, lift=.12 / k,
                             bottom=.5, stern=.95, stern_low=.82, tip=.0, rake=1. / k, spoon=.8)
            _antifouling(m, her), _crack(m, her)
            stem = her.skin_at([1.], np.linspace(1, 3, 6))[:, 0] * (0, 1, 1) + (0, .03, 0)
            for a, b in zip(stem, stem[1:]):
                beam(m, "paint", a, b + (b - a) * .08, .055, .07, up=(1, 0, 0), bevel=0, cut=3., tint="oxblood")
        with m.at(0, -long / 2 - .005, 0):
            for text, z, size in (("ESTRELLA", 1.02, .3), ("ISLA ROSA", .58, .15)):
                letters.flat(m, "wallpaint", [("oxblood", letters.moved(letters.lay(text, "slab", size, fine=.04), 0, z))], -.024)
        beam(m, "dock", (0, -long / 2 + .1, -.15), (0, long * .34, -.15), .07, .1, bevel=.01, tint="silver")
        with m.at(0, -long / 2, 0):
            box(m, "iron", (-.03, -.09, .3), (.03, -.0, .4), bevel=.004, tint="umber"), box(m, "iron", (-.03, -.09, 1.2), (.03, -.0, 1.3), bevel=.004, tint="umber")
    for s in (-1, 1):
        for y in (2.9, .2, -2.):
            beam(m, "bare", (s * 1.97, y, FLOOR + 2.1), (s * 2.06, y, FLOOR + high - .2), .08, .08, up=(0, 1, 0), bevel=.005, tint="oxblood")


def _antifouling(m, her):
    """What makes her a boat from far off: her bottom in red lead up to the waterline, a white line along it, and a batten round her transom."""
    s = her.s[::1]
    low = None
    for side in (1, -1):
        for foot, head, paint, out in ((1.94, 2.42, "#85493a", .016), (2.42, 2.485, "#ded9cb", .019)):
            p = her.skin_at(s, np.linspace(foot, head, 4 if head - foot > .2 else 2))
            n = net_normals(p)
            n[..., 0] = np.abs(n[..., 0])
            p = p + n * out
            low = p[0] if low is None else low
            p = p * (side, 1, 1)
            p, uv = p[:, ::side], np.stack([p[..., 1], p[..., 2]], -1)[:, ::side]
            m.grid("paint", p, None, uv, tint=paint, vary=.03)
            m.grid("chips", p + net_normals(p) * .003, None, uv + m.dice.uniform(0, 5, 2), fade=m.dice.uniform(.15, .55, p[..., 0].size))
        m.grid("paint", np.stack([p[-1], (her.skin_at(s, [2.485])[0] * (side, 1, 1))[::side]]), tint="#ded9cb")          # its edge turned in to her planks
    flat = np.stack([low * (v, 1, 1) for v in (1, -1)], 1)          # and her flat bottom, from one side's edge to the other's
    m.grid("paint", flat, None, flat[..., 1::-1], tint="#85493a")
    edge = her.skin_at([0.], [2., 2.25, 2.5, 2.75, 3.])[:, 0]
    for side in (1, -1):
        for a, b in zip(edge, edge[1:]):
            beam(m, "paint", a * (side, 1, 1) + (0, -.012, 0), b * (side, 1, 1) + (0, -.012, 0), .05, .034, up=(0, 1, 0), bevel=0, cut=3., tint="oxblood")
    a, b = edge[0], edge[0] * (-1, 1, 1)
    beam(m, "paint", a + (0, -.012, 0), b + (0, -.012, 0), .05, .034, up=(0, 1, 0), bevel=0, cut=3., tint="oxblood")


def _crack(m, her):
    """Fills the crack behind the timber her thwarts rest on: from the back porch one looks up into it."""
    p = her.skin_at(np.linspace(.03, .86, 9), [2.5])[0]
    strip = np.stack([p + (-.027, 0, .0245), p + (-.012, 0, .0245)])
    for side in (1, -1):
        m.grid("paint", (strip * (side, 1, 1))[:, ::-side], tint="#9fb0ac")


def aisle(m, half, end):
    """The closed room along her starboard side."""
    wall(m, (4.2, FRONT), (half, FRONT), [(0, 2.03), (4.2 - half, 2.55)], [(None, None, None, None, "batten", "#9db3b1")], [(1.1, 1., Hatch(.9, .85, "top", "mustard", "oxblood", "coral"))], trim="oxblood", ends=(1, 0), age=.8)
    wall(m, (4.2, BACK), (4.2, FRONT), [(0, 2.03), (7.6, 2.03)], [(None, 2.6, None, None, "tin", None), (2.6, 5., None, None, "raw", None), (5., None, None, None, "batten", "#9db3b1")],
         [(3.8, 1., Hatch(.85, .8, "pair", "mustard", "oxblood")), (6.3, .95, Hatch(.7, .8, "left", "oxblood"))], age=.8)
    wall(m, (half, BACK), (4.2, BACK), [(0, 2.55), (4.2 - half, 2.03)], [(None, None, None, 1., "drum", ("#c9a23c", "#d6d0bf", "#4c7d5c")), (None, None, 1., None, "raw", None)], [(1.2, 1.1, Hatch(.6, .6, None, bars=2))], age=.8, strips=False)
    wall(m, (half, end), (half, BACK), [(0, 2.57), (end - BACK, 2.57)], [(None, None, None, None, "raw", None)], ends=(0, 1))
    with m.at(turn=-90):
        p = lean(m, -EDGE, -BACK, half - .02, 4.16, 2.56, 2.06, tin(None, mix=(("rust", None, .4), ("seam", "mustard", .1))), (-EDGE + .1,), .3, tint="silver")
        put(m, p, [("rock", .2, .3), ("rock", .55, .2), ("block", .8, .3), ("vent", .66, .55)])


def loft(m, half):
    """The open side, where nets are mended and somebody is always asleep."""
    with m.at(turn=90):
        p = lean(m, BACK, EDGE, half - .02, 4.16, 2.56, 2.08, tin("#a9aaa4", mix=(("rust", None, .35), ("seam", "#85837a", .2))), (BACK + .1, -2., .6, FRONT, EDGE - .1), .3, tint="silver")
        put(m, p, [("rock", .15, .25), ("rock", .62, .3), ("patch", .4, .55)])
    furniture_light.hammock(m, (-3.9, -3.9, FLOOR + 1.7), (-2.3, .3, FLOOR + 1.75), FLOOR + .5, 1.2, "oxblood", "cream")
    work.hung_net(m, (-4.0, .8, FLOOR + 2.), (-4.0, 2.9, FLOOR + 2.), 1.5, "#b08a5a", ("sky", "orange"))
    work.netpile(m, -3.1, 1.5, FLOOR, .6, .42, "#b08a5a", ("sky", "orange"))


def quilla_things(m, half, end):
    """A mending stool, a lamp, the back door's tub and ladder."""
    props.prop(m, "stool_white", -2.5, 2.2, FLOOR, turn=10, light=True)
    furniture_light.chair(m, 1.2, 3.42, FLOOR, -8, "sky", "slats"), furniture_light.table(m, 3., 3.5, FLOOR, 1.1, .6, .72, tint="oxblood")
    props.prop(m, "lantern", 3.2, 3.5, FLOOR + .72, light=True), work.jar(m, 2.75, 3.45, FLOOR + .72, "geranium", "sky")
    with m.along((half, FRONT), (-half, FRONT)):
        fittings.bulkhead(m, 2.1, -.02, FLOOR + 1.9, age=.5, plain=True)
        fittings.meter(m, 3.58, -.02, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    with m.along((half, FRONT), (-half, FRONT)), m.at(1.95, 0, 0):
        work.lead(m, 0, FLOOR + 1.45)
    props.prop(m, "tub", 1.2, -3.85, FLOOR, light=True), household.broom(m, .2, end - .06, FLOOR, 180, 6), work.jar(m, -1.6, -4.3, FLOOR, "aloe", "royal")
    with m.along((-4.2, BACK), (4.2, BACK)), m.at(3.9, -.1, 0):
        rooftop.ladder(m, FLOOR, kind="wood", over=.9)


def quilla_below(m):
    """Nets and traps: the brothers fish as well."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "zinc"), work.openers(m, ax, ay, 24, bowl="mustard", by="none")
    work.table(m, bx, by, "hatch", "#6d8790"), work.openers(m, bx, by, 22, bowl="white", turn=180, by="basin")
    marine_more.traps(m, 3.1, -3.3, GROUND, 1, 1, 2, 4)
    work.hung_net(m, (-4., 2., UNDER - .05), (-4., -4.2, UNDER - .05), 1.1, "#7f9f8c", ("sky", "orange", "white"), 14, 2)
    shells.heap(m, -.3, -3., GROUND, 2., 1.5, .5, 70, .2)
    work.netpile(m, -2.9, -3.2, GROUND, .7, .5, "#7f9f8c")
    work.scale(m, -.3, 1.5, drop=.5, tint="sky"), work.bulb(m, -2., .1), work.bulb(m, 2.2, .1, drop=.42, tint="oxblood")
    for x, y in ((3.5, 1.6), (3.75, 1.15), (3.2, 1.3), (-3.6, -1.3)):
        shells.basket(m, x, y, GROUND, full=m.rnd(.6, .95))
    work.stow(m, -.9, -4., 1.4), work.stow(m, 2.9, -3.6, 1.8, n=4)
    marine_more.oar(m, (3.6, 4.2, .03), (3.95, 4.38, 2.3))
    shells.strewn(m, -3., -1.8, 3.9, 2.3, GROUND, 34, .13)


@model("sol_pearl_diver_house_{:02d}", (4,), dirt=1.1, ground=0.)
def letreros(m, n):
    """Los Letreros. He repairs outboards, and is paid in whatever is to hand; a whole street's worth of sign boards has been to hand."""
    x0, x1, front, back = -4.2, 3.4, 2.72, 1.98
    ridge, top = .9, 4.5
    base.stand(m, tint="#cdb79a", mended=((3, 1),), square=((2, 2),), braces=(("left", 1), ("back", 1), ("right", 0)))
    base.platform(m)
    base.porch_floor(m, rim="teal")
    porch.deck(m, x1, BACK - .04, 4.3, FRONT - .055, FLOOR, "x", joists=False, wide=.23, age=.9)
    base.stair(m, risers=("red", "yellow"), tint="silver")
    red = ("#b23a2c", [("MARISCOS", "#f2e4c4", .95, 2.9, 1.25, "slab", 0), ("frescos", "#e9b93c", .4, 1.5, .28, "script", 0)])
    sun = ("#e2b138", [("HELADOS", "#a8322a", .72, .5, 1.75, "slab", 0), ("a toda hora", "#2c5f78", .3, .9, .42, "script", 0)])
    sea = ("#dcd6c2", [("TEATRO", "#2c5f78", 1.1, 1., 1.25, "plain", -90), ("HOY", "#b23a2c", .5, 2., 2.25, "slab", 0)])
    wall(m, (x1, FRONT), (x0, FRONT), [(0, front), (x1 - x0, front)],
         [(None, 2.75, None, None, "sign", red), (2.75, 4.5, None, None, "sign", sea), (4.5, None, None, None, "sign", ("#e2b138", [("HELADOS", "#a8322a", .72, 6.9, 1.62, "slab", 0), ("a toda hora", "#2c5f78", .32, 6.2, .5, "script", 0)]))],
         [(1.35, .95, Window(1.1, 1.05, "casement", trim="teal", plain=True)), (3.65, 0, Door(.92, 2.04, "panel", "teal", trim="teal", plain=True)), (6., .95, Hatch(.95, .9, "top", "teal", "teal", "white"))], trim="teal", age=.7)
    left = [(0, front), (FRONT - ridge, top), (FRONT - BACK, back)]
    wall(m, (x0, FRONT), (x0, BACK), left, [(None, 4.6, None, 1.9, "drum", None), (None, None, 1.9, None, "raw", None), (4.6, None, None, 1.9, "sign", ("#2f6f6a", [("PERLAS", "#f0e6cf", .8, 6.9, 1.15, "slab", 0), ("se compran", "#e9b93c", .32, 5.9, .35, "script", 0)]))],
         [(2.1, .9, Hatch(.9, .85, "pair", "teal", "teal")), (2.1, 2.75, Hatch(.5, .55, "shut", "red", "teal"))], trim="teal", age=.8)
    wall(m, (x0, BACK), (x1, BACK), [(0, back), (x1 - x0, back)], [(None, 3.1, None, None, "sign", sun), (3.1, 5., None, None, "raw", None), (5., None, None, None, "tin", "#8fa39a")],
         [(4.05, 0, Door(.85, 1.82, "plank", "red", trim="teal", plain=True)), (6.3, .9, Hatch(.8, .75, "right", "teal"))], trim="teal", age=.8)
    wall(m, (x1, BACK), (x1, FRONT), [(7.6 - a, z) for a, z in left[::-1]], [(None, 3.4, None, None, "lap", "#b9c4b0"), (3.4, None, None, 2.3, "sign", red), (3.4, None, 2.3, None, "raw", None)],
         [(2., .9, Hatch(.95, .85, "top", "teal", "teal")), (4.3, 0, Door(.85, 1.95, "plank", "yellow", trim="teal", plain=True))], trim="teal", age=.8)
    planes = pitched(m, x0, x1, (FRONT, front), (ridge, top), (BACK, back), tin("#9fa39c", mix=(("rust", None, .35), ("seam", "#96503f", .1), ("seam", "#85837a", .2)), trim="silver"), .3)
    put(m, planes[1], [("tyre", .12, .2), ("tyre", .35, .3), ("tyre", .6, .16), ("tyre", .86, .3), ("tyre", .48, .62), ("patch", .75, .6)])
    put(m, planes[0], [("tyre", .2, .35), ("tyre", .7, .3)])
    lean(m, x0, 4.2, FRONT + .02, EDGE - .1, 2.5, 2.15, tin(None, mix=(("rust", None, .3), ("seam", "#2f6f6a", .15))), (-4.1, -2.85, .2, 4.1), .28, tint="silver")
    base.rails(m, "sticks", tints=(None, None, "red", "yellow", "teal"))
    base.rails(m, "sticks", [((4.18, FRONT), (4.18, BACK + .1)), ((4.18, BACK + .1), (x1 + .05, BACK + .1))], tints=(None, None, "red", "yellow", "teal"))
    letreros_things(m, x1)
    motors(m)


def letreros_things(m, x1):
    with m.along((x1, FRONT), (-4.2, FRONT)):
        fittings.bulkhead(m, 2.95, -.03, FLOOR + 1.95, age=.5, plain=True)
        fittings.meter(m, 7.35, -.03, FLOOR + 1.35, FLOOR + 2.3, FLOOR - .02, plain=True)
    furniture_light.bench(m, 2.1, 3.35, FLOOR, 1.4, 0, "yellow")
    props.prop(m, "tv", 3.9, 3.35, FLOOR + .0, turn=200, light=True), work.jar(m, 3.9, .6, FLOOR, "croton", "teal"), work.jar(m, 3.9, -3.9, FLOOR, "geranium", "red")
    with m.at(3.05, 1.6, FLOOR + 3.45):
        rooftop.dish(m, .4, 25, 40, wall=False, on="corrugated")
    with m.along((-4.2, BACK), (4.2, BACK)), m.at(4.05, -.1, 0):
        rooftop.ladder(m, FLOOR + .1, kind="steel", over=0, tint="#9a5a3a")


def motors(m):
    """The workshop: three outboards on a horse, one running in a drum of water, a bench with what came out of the fourth."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "door", "teal"), work.openers(m, ax, ay, 30, bowl="red", by="jars")
    work.table(m, bx, by, "planks", legs="crossed"), work.openers(m, bx, by, 30, bowl="yellow", turn=180)
    with m.at(-1.2, -3.35, GROUND):
        beam(m, "dock", (-1.5, 0, .86), (1.5, 0, .86), .06, .2, bevel=.005)
        for s in (-1, 1):
            for v in (-1, 1):
                beam(m, "bare", (s * 1.35, v * .45, 0), (s * 1.35, v * .03, .9), .07, .05, bevel=.004, tint="silver")
        for x, paint, band in ((-.9, "navy", "red"), (0, "white", "royal"), (.9, "slate", "yellow")):
            marine_more.outboard(m, x, -.03, .96, tint=paint, band=band, turn=m.rnd(-6, 6))
    props.prop(m, "drum", 1.5, -3.5, GROUND, tint="red", light=True), marine_more.outboard(m, 1.5, -3.24, .93, tint="bottle", band="white", turn=4)
    work.table(m, 3.35, -2.9, "planks", wide=1.5, deep=.7, high=.9), props.prop(m, "toolbox", 3., -2.8, .9, turn=15, light=True), props.prop(m, "fuelcan", 3.8, -2.9, .9, light=True)
    with m.at(3.4, -2.95, .92, turn=30):
        lathe(m, "iron", [(0, 0), (.13, 0), (.13, .05), (.05, .06), (.05, .09), (0, .09)], seg=10, tint="gunmetal"), rod(m, "chrome", (.18, -.1, .012), (.2, .12, .012), .012, 6)
    for x, y in ((-3.7, 1.6), (-3.8, 1.1)):
        rooftop.tyre(m, x, y, GROUND + .1, plain=True) if y > 1.5 else shells.basket(m, x, y - .2, GROUND)
    shells.heap(m, 3.4, 1.5, GROUND, 1.4, 1.2, .4, 110, .15)
    work.scale(m, -3.55, .3, drop=.5, tint="yellow"), work.bulb(m, -2., .1, tint="red"), work.bulb(m, .6, -3.1, drop=.3)
    shells.strewn(m, -3., -1.8, 3.9, 2.3, GROUND, 30, .13)
    props.prop(m, "jerrycan", -3.5, -3.1, GROUND, turn=30, light=True), props.prop(m, "fuelcan", -3.2, -3.5, GROUND, light=True), work.floats(m, -3.8, -4.3, UNDER, 5, ("red", "yellow", "white"))


@model("sol_pearl_diver_house_{:02d}", (5,), dirt=1.2, ground=0.)
def media(m, n):
    """La Media. The storm took the other half. What is left has been closed up with plywood and a sail, and the rest makes a good terrace: the blue front
    door still stands in its frame there, and everybody uses it."""
    cut, high, top, mid = -.35, 2.5, 4.15, -.8
    base.stand(m, tint="silver", mended=((1, 2), (3, 0), (3, 1)), square=((0, 0),), braces=(("back", 0), ("left", 0), ("left", 1), ("right", 0)))
    base.platform(m, x1=3.6, run="y")
    base.porch_floor(m, tint="silver", age=.95)
    porch.deck(m, cut - .05, BACK - .04, 4.25, FRONT - .055, FLOOR, "x", joists=False, wide=.23, age=1.)
    base.stair(m, tint="silver", hand="rope")
    look = dict(trim="silver", age=1.)
    wide = cut + 4.2
    wall(m, (cut, FRONT), (-4.2, FRONT), [(0, high), (wide, high)], [(None, 1.9, None, None, "lap", "chalk"), (1.9, None, None, None, "ply", None)],
         [(1., .9, Hatch(1., .95, "top", "royal", None, "coral")), (2.9, 0, Door(.85, 2., "plank", "silver", trim="silver", plain=True))], **look)
    left = [(0, high), (FRONT - mid, top), (FRONT - BACK, high)]
    wall(m, (-4.2, FRONT), (-4.2, BACK), left, [(None, 5.1, None, None, "lap", "chalk"), (5.1, None, None, None, "tin", None)], [(1.9, .9, Hatch(.9, .9, "left", "royal")), (4., .9, Hatch(.9, .9, "shut", "royal"))], **look)
    wall(m, (-4.2, BACK), (cut, BACK), [(0, high), (wide, high)], [(None, None, None, 1.1, "drum", ("#8a8f88", "#a5452f", "#8a8f88", "#3f6f9a")), (None, None, 1.1, None, "raw", None)], [(2., 1.1, Hatch(.8, .75, "pair", "royal"))], strips=False, **look)
    wall(m, (cut, BACK), (cut, FRONT), [(7.6 - a, z) for a, z in left[::-1]], [(None, 2.5, None, 2.44, "ply", None), (2.5, 5.1, None, 2.44, "ply", "#b9c4b0"), (5.1, None, None, 2.44, "raw", None), (None, None, 2.44, None, "raw", None)],
         [(3.7, 0, Doorway(.9, 2., "mustard", None, "flowers"))], **look)
    planes = pitched(m, -4.2, cut, (FRONT, high), (mid, top), (BACK, high), tin(None, mix=(("rust", None, .6),), trim="silver", age=1.), .35, .25)
    for p, shares in zip(planes, ((.18, .5, .8), (.12, .82))):          # none of them hangs before the window at the back
        tied(m, p, shares)
    skeleton(m, cut, high, top, mid)
    lean(m, -4.2, cut, FRONT + .02, EDGE - .1, 2.36, 2.05, tin(None, mix=(("rust", None, .6),)), (-4.1, -2.85, cut), .28, tint="silver")
    base.rails(m, "sticks", [((base.STAIR + .55, EDGE - .1), (4.18, EDGE - .1))], gap=.2, tints=(None, None, None, "royal"))
    base.rails(m, "rope", [((4.18, EDGE - .1), (4.18, .9)), ((4.1, BACK + .1), (cut + .1, BACK + .1)), ((-4.18, FRONT + .03), (-4.18, EDGE - .14))], tint="silver")
    terrace(m, cut, mid, top)
    media_below(m)


def skeleton(m, cut, high, top, mid):
    """What the wind left standing of the other half: posts, plates, the ridge and some of its rafters, a stretch of wall, one sheet hanging by a nail."""
    look = dict(tint="silver", vary=.14)
    for x in (1.15, 2.65, 4.12):
        for y, z in ((FRONT - .06, high), (BACK + .08, high), (mid, top - .06)):
            if (x, y) != (2.65, mid):
                beam(m, "bare", (x, y, FLOOR - .05), (x + m.rnd(-.04, .04), y, FLOOR + z), .1, .1, up=(0, 1, 0), bevel=.007, cut=2., **look)
    beam(m, "bare", (cut, FRONT - .06, FLOOR + high), (4.2, FRONT - .06, FLOOR + high - .03), .1, .1, bevel=.006, cut=2., **look)
    beam(m, "bare", (cut, BACK + .08, FLOOR + high), (2.9, BACK + .08, FLOOR + high - .02), .1, .1, bevel=.006, cut=2., **look)
    beam(m, "bare", (cut, mid, FLOOR + top + .02), (4.3, mid, FLOOR + top - .05), .07, .16, bevel=.006, cut=2., **look)
    k = (top - high) / (FRONT - mid)
    for x, front, back in ((.55, 1., .97), (1.35, 1.03, .0), (2.1, 1.02, 1.), (2.9, .62, .55), (3.6, 1.04, .0), (4.15, 1., .3)):
        for s, run in ((1, front), (-1, back)):
            if run:
                y = mid + s * (FRONT - mid + .35) * run
                beam(m, "bare", (x, mid, FLOOR + top + .05), (x + m.rnd(-.03, .03), y, FLOOR + top + .05 - k * abs(y - mid)), .055, .11, bevel=.004, cut=3., **look)
    for y in (1.9, .6):
        beam(m, "bare", (cut, y, FLOOR + top + .13 - k * abs(y - mid)), (m.pick((1.5, 2.3)), y + .02, FLOOR + top + .13 - k * abs(y - mid)), .09, .035, bevel=0, **look)
    low = FLOOR + top + .17 - k * (2.35 - mid)
    p = [(1.45, 2.35, low), (.42, 2.35, low), (.42, .33, FLOOR + top + .17 - k * (.33 - mid)), (1.45, .33, FLOOR + top + .17 - k * (.33 - mid))]
    roofs.cover(m, "corrugated", p, None, stuff="rust", pitch=.165, high=.012, sheet=1.2, long=3., age=1.)
    underside(m, p, 1.2)
    _storm_walls(m, look)
    with m.along((4.2, FRONT), (cut, FRONT)), m.at(2.35, .05, FLOOR):
        for s in (-1, 1):
            beam(m, "bare", (s * .52, 0, 0), (s * .52, 0, 2.5), .09, .09, up=(0, 1, 0), bevel=.006, cut=2., **look)
        beam(m, "bare", (-.56, 0, 2.1), (.56, 0, 2.1), .096, .09, bevel=.006, **look)
        with m.at(-.46, 0, .02, turn=-38):
            leaf(m, 0, 0, .9, 2.02, "royal")
            lathe(m, "brass", [(0, -.05), (.03, -.045), (.03, -.02), (.012, 0)], .8, -.02, 1., seg=8)


def _storm_walls(m, look):
    """The feet of the walls that went, both their faces, stretch by stretch with a board on top, and the posts that held."""
    side = [(0, 1.15, 1.15), (3.3, .8, .8), (4.1, 1.6, 1.6), (5.4, .6, .5), (7.6, 0, 0)]
    front = [(0, .5, .75), (.5, 1.3, 1.3), (1.44, 0, 0)]
    for (x, y), (u, v), steps in (((4.2, BACK), (0, 1), side), ((4.2, FRONT), (-1, 0), front)):
        for (a, high, low, *_), (b, *_) in zip(steps, steps[1:]):
            p, q, r = (x + u * a, y + v * a), (x + u * b, y + v * b), .03
            flat = dict(ends=(0, 0), strips=False, age=1.)
            wall(m, p, q, [(0, high), (b - a, low)], [(None, None, None, None, "lap" if a < 3.3 or a > 5 else "raw", "chalk" if a < 3.3 or a > 5 else None)], **flat)
            wall(m, (q[0] - r * v, q[1] + r * u), (p[0] - r * v, p[1] + r * u), [(0, low), (b - a, high)], [(None, None, None, None, "raw", "#b9b2a4")], low=FLOOR - .005, **flat)
            with m.along(p, q):
                beam(m, "bare", (0, .012, FLOOR + high), (b - a, .012, FLOOR + low), .1, .022, bevel=0, cut=2.5, **look)
                for along, top in ((.02, high), (b - a - .02, low)):
                    beam(m, "bare", (along, .012, FLOOR - .05), (along, .012, FLOOR + top + .005), .05, .1, up=(0, -1, 0), bevel=0, cut=2.5, **look)
    for x, y, z in ((4.2, BACK + .03, 1.2), (4.2, FRONT, .54), (2.76, FRONT, 1.34)):
        beam(m, "bare", (x, y, FLOOR - .05), (x, y, FLOOR + z), .13, .13, up=(0, 1, 0), bevel=.005, cut=2., **look)


def terrace(m, cut, mid, top):
    """The half without a roof: a table, washing, plants in whatever floated by, a sail for shade, and the pelican who was there first."""
    cloth.tarp(m, ((4.1, -.7, FLOOR + 3.7), (4.1, -4.4, FLOOR + 2.35), (.6, -4.4, FLOOR + 2.42), (.6, -.7, FLOOR + 3.95)), .3, "#c98a3a", "plain", 7, 5., cord="cream")
    furniture_light.table(m, 2.5, -2.6, FLOOR, 1.3, .8, .74, 8, "royal"), furniture_light.chair(m, 2.45, -3.45, FLOOR, 5, "coral"), furniture_light.chair(m, 1.5, -2.5, FLOOR, -84, "white")
    lathe(m, "zinc", [(0, .005), (.17, .01), (.2, .2), (.19, .2), (.16, .03), (0, .02)], 2.7, -2.5, FLOOR + .74, seg=12), props.prop(m, "jug", 2.2, -2.7, FLOOR + .74, light=True)
    work.line(m, (cut + .05, .9, FLOOR + 2.1), (4.1, 1.3, FLOOR + 2.05), ("sheet", "shirt", "towel", "shorts"), .2)
    for x, y, plant, paint in ((3.8, 2.6, "croton", "mustard"), (3.85, 2.1, "geranium", "coral"), (.1, 2.6, "aloe", "royal"), (3.8, -4.2, "palmetto", "white")):
        work.jar(m, x, y, FLOOR, plant, paint)
    birds.pelican(m, 3.75, mid, FLOOR + top + .04, 20)
    with m.at(3.75, mid, FLOOR + top + .04, 20):          # the soles of its feet stand out over the beam, and one looks up at them
        m.quads("plastic", [[(s * .05 + x, y, .0015) for x, y in ((0, .008), (s * .004 - .04, .101), (s * .004, .116), (s * .004 + .04, .101))] for s in (-1, 1)], tint="#3b3833")
    props.prop(m, "drum_plastic", .2, -4.2, FLOOR, tint="blue", light=True)
    with m.along((cut, FRONT), (-4.2, FRONT)):
        fittings.bulkhead(m, 2.1, -.03, FLOOR + 1.95, age=.8, plain=True)
    furniture_light.bench(m, -1.6, 3.36, FLOOR, 1.5, 0, "royal")


def media_below(m):
    """Hens, and the timber that came down, sorted and stacked to go up again some day."""
    (ax, ay), (bx, by) = work.TABLES
    work.table(m, ax, ay, "planks"), work.openers(m, ax, ay, 30, bowl="royal", by="basin")
    work.table(m, bx, by, "door", "royal", legs="crossed"), work.openers(m, bx, by, 34, bowl="coral", turn=180, by="none")
    work.coop(m, -2.9, -3.5, turn=180, wide=1.7)
    for x, y, turn, pose, kind in ((-1.5, -3., 40, "pecking", "buff"), (-.9, 1.9, 200, "standing", "barred"), (-2.9, -3.45, 90, "sitting", "white")):
        birds.hen(m, x, y, GROUND + .2 * (pose == "sitting"), turn, pose, kind)
    for k in range(7):
        beam(m, "bare", (.6 + m.rnd(-.3, .2), -3.9 + .17 * (k % 4), GROUND + .05 + .06 * (k // 4)), (3.2 + m.rnd(-.3, .3), -3.9 + .17 * (k % 4) + m.rnd(-.05, .05), GROUND + .05 + .06 * (k // 4)), .15, .05, bevel=0, tint=m.pick(("silver", None, "chalk")), vary=.15)
    work.bundle(m, 1.9, -2.9, GROUND, 2., 9, .05, 3)
    shells.heap(m, 2.9, 1.9, GROUND, 1.2, 1., .36, 90, .15)
    work.scale(m, .15, -1.9, drop=.5, tint="royal"), work.mat(m, .1, .9, 84, 1.3, 1., "#8d7f9a", 2, 5), work.bulb(m, -2., .1, tint="coral")
    for x, y in ((-3.7, 1.9), (-3.3, 2.1), (-.2, -2.6)):
        shells.basket(m, x, y, GROUND, full=m.rnd(.3, .9))
    work.floats(m, 3.8, -4.3, UNDER, 4, ("white", "orange")), work.hung_net(m, (4.05, -.7, UNDER), (4.05, -4., UNDER), .9, "#a9a08a", ("white", "orange"), 8, 3)
    shells.strewn(m, -3., -1.8, 3.4, 2.3, GROUND, 24, .13)
