"""The eleventh of the houses of Islas del Sol, the only one of concrete block. The man who built it had been away for thirty years and had seen other towns."""
import math

import numpy as np

from parts import fittings, gardens, lamps, porch, roofs, rooftop, screens, stone, walls, windows
from shop.order import model
from shop.solids import beam, box, floor, rod

from .houses_life import flamingo, garden, gas, hose_reel, lie, pots, service
from .houses_openings import awned, slab_over
from .houses_own import tap
from .houses_roofs import heater_lining
from .houses_shell import EDGE, FLOOR, FRONT, LOW, Look, sides

LINE, TOP = EDGE - .14, 3.9                                              # where the porch's piers stand, and the top of the walls
CORNERS = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -6.), (5.5, -6.)]


@model("sol_clapboard_house_{:02d}", (11,), dirt=.5)
def came_home(m, n):
    """Painted block with white quoins, a hipped roof of pale barrel tile, flat canopies on iron trellis, pierced blocks along the porch and striped awnings."""
    look = Look("#f0a48c", shade="#1f7f7c", age=.1)
    big, striped, slats = look.far(1.9, 1.4, style="slider", panes=(3, 1), extra=windows.bars("white", .19)), look.far(1.25, 1.3, style="slider", panes=(2, 1), extra=awned), look.far(.7, .85, style="jalousie")
    browed = look.far(1.25, 1.3, style="slider", panes=(2, 1), extra=slab_over)
    _wall(m, look, 0, [(2.5, .8, big), (5.5, 0, look.way_in(1.15, 2.25, "glass")), (8.5, .8, big)])
    _wall(m, look, 1, [(2., .85, browed), (4.9, 1.25, slats), (7.8, .85, browed)])
    barred = [look.far(1.5, 1.25, style="slider", extra=windows.bars("white", .17)) for _ in range(2)]
    _wall(m, look, 2, [(1.7, .85, barred[0]), (4.2, 1.25, slats), (6.2, 0, look.out_back()), (8.9, .85, barred[1])])
    _wall(m, look, 3, [(2., .85, striped), (4.9, .85, look.far(1., 1.3, style="jalousie")), (7.8, .85, striped)])
    for k, (x, y) in enumerate(CORNERS):
        with m.at(x, y, 0, turn=(180, -90, 0, 90)[k]):
            stone.quoins(m, 0, .62, TOP - .12, 1, .62, .36, .41, .035, plain=k in (1, 2), stuff="stucco", tint="white")
    with m.at(0, -1.1):
        roofs.hip(m, 11, 9.8, TOP, 2.1, roofs.Style("paletile", "#e2b9a0", under="white", open_=False, age=.45), over=.5)
    _canopies(m, look)
    _porch(m, look)
    _proud_of_it(m, look)
    _behind(m, look)


def _wall(m, look, k, things):
    """One wall of painted block, its foot standing out a little in the colour of the shutters, and a white band under the eaves."""
    a, b = sides(CORNERS)[k]
    wide = math.dist(a, b)
    with m.along(a, b):
        walls.render(m, walls.slab(wide, TOP - .6, .6), [u.hole(x, FLOOR + up) for x, up, u in things], tint=look.body, stuff="block", age=look.age)
        for x, up, u in things:
            with m.at(x, 0, FLOOR + up):
                u.draw(m)
        with m.at(-.035, -.035):
            walls.render(m, walls.slab(wide + .07, .62 - LOW, LOW), tint=look.shade, stuff="stucco", age=.2)
        m.quads("stucco", [[(-.035, -.035, .62), (wide + .035, -.035, .62), (wide + .035, 0, .62), (-.035, 0, .62)]], tint=look.shade)
        beam(m, "stucco", (0, -.02, TOP - .06), (wide, -.02, TOP - .06), .05, .13, bevel=0, cut=3, tint="white")


def _slab(m, outline, low, thick, edge):
    """A canopy cast in one piece, its edge painted. outline runs counter-clockwise from above."""
    floor(m, "smooth", outline, low + thick, tint="white"), floor(m, "smooth", outline, low, flip=True, tint="white")
    for z0, z1, tint in ((low, low + thick * .45, edge), (low + thick * .45, low + thick, "white")):
        m.quads("stucco", [[(*a, z0), (*b, z0), (*b, z1), (*a, z1)] for a, b in zip(outline, np.roll(outline, -1, 0))], tint=tint)


def _canopies(m, look):
    """Two low canopies with a round corner each, and a higher one over the steps on two banded piers."""
    a = np.radians(np.linspace(0, 90, 7))
    for s in (1, -1):
        bend = [(5.05 + .75 * math.cos(t), 5.5 + .75 * math.sin(t)) for t in a]
        _slab(m, np.array([(s * x, y) for x, y in [(1.5, FRONT), (5.8, FRONT), *bend, (1.5, 6.25)][::s]]), 3.04, .17, look.shade)
        box(m, "stucco", (s * 1.3 - .195, LINE - .195, FLOOR), (s * 1.3 + .195, LINE + .195, 3.41), bevel=0, hide="tb", tint="white")
        for k in range(7):
            box(m, "stucco", (s * 1.3 - .21, LINE - .21, FLOOR + .388 * k + (k > 0) * .012), (s * 1.3 + .21, LINE + .21, FLOOR + .388 * (k + 1)), bevel=.014, tint="white", vary=.02)
    _slab(m, np.array([(1.85, FRONT), (1.85, 6.42), (-1.85, 6.42), (-1.85, FRONT)]), 3.416, .2, look.shade)
    for z in (3.3, 3.36):
        beam(m, "stucco", (1.53, 6.1, z), (-1.53, 6.1, z), .035, .03, bevel=0, tint=look.shade)


def _porch(m, look):
    """Low brick piers with iron trellis on them, pierced blocks between, and a floor of red tiles."""
    for a, b in (((5.42, FRONT), (5.42, 5.96)), ((5.42, 5.96), (-5.42, 5.96)), ((-5.42, 5.96), (-5.42, FRONT))):
        with m.along(a, b):
            walls.render(m, walls.slab(math.dist(a, b), FLOOR - LOW - .1, LOW), tint=look.shade, stuff="stucco", age=.2)
    box(m, "concrete", (-5.5, FRONT, FLOOR - .1), (5.5, EDGE + .02, FLOOR - .004), bevel=0, hide="k", tint="white"), floor(m, "terracotta", [(-5.45, FRONT), (5.45, FRONT), (5.45, EDGE - .04), (-5.45, EDGE - .04)], FLOOR)
    for s in (1, -1):
        for x in (5.32, 3.32):
            box(m, "whitebrick", (s * x - .18, LINE - .18, FLOOR), (s * x + .18, LINE + .18, FLOOR + .9), bevel=.008, hide="b", tint="white")
            box(m, "concrete", (s * x - .22, LINE - .22, FLOOR + .9), (s * x + .22, LINE + .22, FLOOR + .97), bevel=.012, tint=look.shade)
            _trellis(m, s * x, LINE, FLOOR + .97, 3.05)
        for a, b in (((5.32, FRONT), (5.32, LINE - .18)), ((5.14, LINE), (3.5, LINE)), ((3.14, LINE), (1.51, LINE))):
            _pierced(m, look, *([a, b] if s > 0 else [(-x, y) for x, y in (b, a)]))
    porch.steps(m, 2.1, FLOOR, 0, EDGE, solid=True, stuff="terracotta", tint="clean")


def _pierced(m, look, a, b):
    """Pierced blocks from one pier to the next, under a coping."""
    wide = math.dist(a, b)
    with m.along(a, b, FLOOR):
        screens.breeze(m, wide, .74, 0, .0, "circles", .37, .1, -.05, "white")
        box(m, "concrete", (-.01, -.1, .74), (wide + .01, .1, .81), bevel=.01, tint=look.shade)


def _trellis(m, x, y, z0, z1, wide=.3):
    """A porch support of two pipes with a rod going to and fro between them."""
    for s in (-1, 1):
        rod(m, "steel", (x + s * wide / 2, y, z0), (x + s * wide / 2, y, z1), .019, 7, end="none", tint="white")
    at = np.linspace(z0, z1, 8)
    for k, (a, b) in enumerate(zip(at, at[1:])):
        s = 1 if k % 2 else -1
        rod(m, "steel", (x + s * wide / 2, y, a), (x - s * wide / 2, y, b), .011, 5, end="none", tint="white")


def _proud_of_it(m, look):
    """Balls of cast stone at the steps, dominoes on the porch, flowers in a brick trough, and flamingos, because she likes them."""
    for s in (1, -1):
        box(m, "stucco", (s * 1.32 - .2, EDGE + .04, -.3), (s * 1.32 + .2, EDGE + .62, .62), bevel=.012, hide="b", tint="white")
        stone.finial(m, s * 1.32, EDGE + .33, .62, .5, "ball", stuff="concrete", tint="white")
        x0, x1 = (1.72, 5.45) if s > 0 else (-5.45, -1.72)
        box(m, "whitebrick", (x0, EDGE + .03, -.3), (x1, EDGE + .58, .4), bevel=.01, hide="b", tint="white")
        m.quads("soil", [[(x0 + .08, 6.09, .405), (x1 - .08, 6.09, .405), (x1 - .08, 6.52, .405), (x0 + .08, 6.52, .405)]])
    garden(m, [("ti", 2.05, 6.3, .7), ("geranium", 2.7, 6.3, .5, True), ("croton", 3.35, 6.3, .5), ("geranium", 4.05, 6.3, .5), ("ti", 4.65, 6.3, .8), ("croton", 5.15, 6.3, .5), ("croton", -2.1, 6.3, .5),
               ("geranium", -2.75, 6.3, .5, True), ("ti", -3.4, 6.3, .7), ("croton", -4., 6.3, .5), ("geranium", -4.55, 6.3, .5), ("ti", -5.1, 6.3, .8)], .4)
    lie(m, "table_cafe", -3.5, 4.75)
    for x, y, turn in ((-4.15, 4.8, 90), (-2.85, 4.7, -80), (-3.45, 5.35, 178)):
        lie(m, "chair_blue", x, y, turn=turn, tint=look.shade)
    lie(m, "rocker", 3.5, 4.6, turn=12, tint="white"), fittings.door_mat(m, 0, 4.17, FLOOR, 1.1, .56, "bone", look.shade), pots(m, [("fern", 1.95, 4.15, "glazed", "teal"), ("snake", 5.05, 4.2, "concrete")])
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        for x in (4.45, 6.55):
            lamps.bulkhead(m, x, 0, FLOOR + 1.9, tint="white", cage=False, lights=False)
    lamps.bowl(m, 0, 5.05, 3.418, tint="silver")                        # the light itself is here: so close to the wall it would only show up every joint
    with m.at(-1.3, LINE + .212, turn=180):
        fittings.house_number(m, 0, 0, FLOOR + 1.76, "84", .12, kind="tile")
    gardens.hanging_basket(m, 2.4, 5.5, 3.02, plain=True), gardens.hanging_basket(m, -2.4, 5.5, 3.02, plain=True)
    flamingo(m, 3.6, 7.2, 200), flamingo(m, 3.05, 7.05, 165, True), flamingo(m, 4.5, 7.1, 130), lie(m, "gnome", -3.9, 7., 0, 185)
    garden(m, [("fanpalm", -5.9, 3.4, .92)])


def _behind(m, look):
    """The sink where she washes, the cold machine, the sun's hot water and the gas, each on a slab of its own."""
    with m.at(.7, -6.):
        _slab(m, np.array([(-.8, 0), (-.8, -.75), (.8, -.75), (.8, 0)]), 3.05, .1, look.shade)
    box(m, "concrete", (.0, -6.95, -.4), (1.4, -6., FLOOR - .01), bevel=.012, hide="b", tint="chalk")
    porch.steps(m, .95, FLOOR - .01, 1.4, -6.48, turn=-90, solid=True, stuff="concrete", tint="chalk")
    with m.at(-2.75, -6.62):
        box(m, "concrete", (-.55, -.5, -.1), (.55, .45, .06), bevel=.01, tint="chalk"), rooftop.condenser(m, .8, .8, .74, on="tar", tint="white")
    with m.at(-1.25, -6.):                                               # a washing sink of cast concrete, with its rubbing board
        for x in (-.38, .3):
            box(m, "concrete", (x, -.5, 0), (x + .08, -.04, .7), bevel=0, hide="b")
        box(m, "concrete", (-.45, -.56, .7), (.45, -.02, .78), bevel=.01)
        for p, q in (((-.45, -.56), (.45, -.5)), ((-.45, -.08), (.45, -.02)), ((-.45, -.5), (-.39, -.08)), ((.39, -.5), (.45, -.08)), ((0, -.5), (.05, -.08))):
            box(m, "concrete", (*p, .78), (*q, .95), bevel=0, hide="b")
        tap(m, -.18, 1.24)
    with m.at(-1.5, -3.85, 5.03, turn=180):
        rooftop.heater(m, slope=21.), heater_lining(m, 21.)
    for x in (-2.06, -.94):                                              # two cast blocks and two legs carry it over the steps
        box(m, "concrete", (x - .09, -4.68, 4.7), (x + .09, -4.48, 4.84), bevel=0, hide="b", tint="white"), beam(m, "iron", (x, -3.05, 5.3), (x, -3.05, 5.56), .05, .05, bevel=0, tint="silver")
    with m.along((-5.5, -6.), (5.5, -6.)):
        gas(m, 10.2, 2)
    with m.along((5.5, -6.), (5.5, FRONT)):
        service(m, 3.6, 1.7, 3.7)
    with m.along((-5.5, FRONT), (-5.5, -6.)):
        with m.at(3.5, 0, 3.2):
            rooftop.dish(m, wall=True)
    hose_reel(m, 3.2, -6.5), garden(m, [("heart", -4.9, -6.35, .6)])
