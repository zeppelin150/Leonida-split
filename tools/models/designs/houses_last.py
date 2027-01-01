"""The last clapboard houses of Islas del Sol: the ninth, a pilot's, the tenth, an old family's, and the twelfth, which is half painted. The eleventh is in houses_block.py."""

import numpy as np

from parts import cloth, fittings, gardens, household_more, marine_more, plants, porch, props, rooftop, roofs, signs, stone, walls
from shop.order import model
from shop.outline import clip
from shop.solids import beam, box, lathe

from .cottages import cooler
from .houses_life import bell, dinghy, garden, gas, lie, mended, pots, service, sidelight, telescope, trestle, vane
from .houses_light import boards, corner, leaf, rafters
from .houses_openings import bare_bulb, ghosts, lantern
from .houses_own import cabin_door, name_boards, rain_chain, rug
from .houses_porch import Veranda, painted_steps, stoop
from .houses_roofs import bell_porch, ell, gutter, hipped, lean_to, on_slope, rained, round_porch
from .houses_shell import EDGE, FLOOR, FOOT, FRONT, Look, arcade, ceiling, lapped, piers, plinth, sides, skirt, solid, strip, wall
from .houses_yard import bougainvillea, gravel, old_palm

LINE = EDGE - .14                                                        # where the porch posts stand
LIME, ROSE, BERRY = "#b9d79c", "#e6bdb1", "#c0476c"                      # the twelfth house: what it is being painted, what it was, and its shutters


@model("sol_clapboard_house_{:02d}", (9,), dirt=.5)
def pilot(m, n):
    """A low hip with a glazed lookout on its ridge, round columns, and a porch roof that sweeps out like a bell. A harbour pilot keeps it like his boat."""
    look = Look("#fffbf0", shade="#2f5288", door="#a62f2a", age=.03, rise=.15, high=3.95)
    ring = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -4.3), (5.5, -4.3)]
    solid(m, ring[:2] + [(-5.5, -6.), (5.5, -6.)], "whitebrick", "white", 3.9)
    navy = dict(sash=look.shade)
    tall, shut, plain = look.win(.9, 1.8, "panel", **navy), look.far(.95, 1.65, "panel", **navy), look.far(.95, 1.65, **navy)
    wall(m, look, ring[0], ring[1], [(1.3, .5, tall), (3.4, .5, tall), (5.5, 0, look.way_in(1.05, 2.25, "flush", tint="#4a2a19", extra=cabin_door)), (7.6, .5, tall), (9.7, .5, tall)])
    wall(m, look, ring[1], ring[2], [(1.5, .6, plain), (4.05, .6, plain), (6.6, .6, plain)])
    wall(m, look, ring[3], ring[0], [(1.5, .6, shut), (4.05, .6, shut), (6.6, .6, shut)])
    strip(m, look, ring[2], ring[3], 3.42, look.high)
    tin = roofs.Style("seam", tint="#86a3b8", under="white", open_=False, age=.2, how=dict(gap=.66))
    with m.at(0, -.25):
        slopes = hipped(m, tin, 11, 8.1, look.high, 1.65, .45)
        rafters(m, slopes[:2] + slopes[3:], .45)
        rained(m, slopes, .4), rooftop.spread(m, slopes[1], "seam", ["vent", "vent"]), rooftop.spread(m, slopes[3], "seam", ["vent"])
        _lookout(m, look, tin)
    lean_to(m, look, tin, (-5.5, 5.5, -4.3, -6.), 2.95, 3.5, _sun_room(look))
    _bell_porch(m, look, tin)
    _the_pilots_things(m)
    _his_back_garden(m)


def _sun_room(look):
    """The windows of the long room at the back: left end, back, right end."""
    light = look.far(1.3, 1.3, style="slider", panes=(2, 1), sash=look.shade)
    return [(.85, .88, light)], [(x, .88, light) for x in (1.05, 2.65, 4.25, 5.85, 7.45)] + [(9.3, 0, look.out_back())], [(.85, .88, light)]


def _lookout(m, look, tin, w=1.75, foot=5.15, sill=5.82, high=.6):
    """The glazed room astride the ridge, from which his wife watched for him, and a ship for a weather vane."""
    h, pane = w / 2, look.far(w - .44, high, style="slider", panes=(3, 1), sash=look.shade, wide=.085)
    for a, b in sides([(h, h), (-h, h), (-h, -h), (h, -h)]):
        with m.along(a, b):
            walls.siding(m, [(0, foot), (w, foot), (w, sill + high + .25), (0, sill + high + .25)], [pane.hole(w / 2, sill)], tint=look.body, rise=.13, age=.1)
            with m.at(w / 2, 0, sill):
                pane.draw(m)
            for x, side in ((0, 1), (w, -1)):
                corner(m, x, foot, sill + high + .2, side, look.trim, .1, .09)
    top = hipped(m, tin, w, w, sill + high + .2, .42, .2)
    with m.at(0, 0, top[0][2][2] + .03):
        vane(m, "ship", .4, .48)


def _bell_porch(m, look, tin):
    """Round columns on a whitewashed foot, a ship's rail with an oiled hand rail, and the curved roof over them."""
    bell_porch(m, tin, 5.82, 2.46, 3.82, 3.12, 3.05)
    posts = [(x, LINE) for x in (5.34, 3.2, 1.07, -1.07, -3.2, -5.34)]
    Veranda([(5.34, FRONT), *posts, (-5.34, FRONT)], 2.9, "round", .2, "ship", bracket=None, gaps=(3,), pier=("whitebrick", "white"), skirt=None, top_rail="#8a5a36", age=look.age).draw(m)
    plinth(m, "whitebrick", "white", vents=3.6)
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.09)
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#9db0bb", age=.2, worn=(0, 0))
    porch.steps(m, 1.9, FLOOR, 0, EDGE, solid=True, stuff="whitebrick", tint="white")


def _the_pilots_things(m):
    """A telescope for the ships, a bell for dinner, the side lamps of his first boat, and the islands' flag."""
    telescope(m, 4.35, 5.25, turn=-24), lie(m, "rocker", 3.35, 4.55, turn=18, tint=None), lie(m, "cat", 2.35, 4.35, turn=150)
    lie(m, "bench", -3.4, 4.3, tint="#c8905a")
    for s, tint in ((-1, "red"), (1, "#3fae62")):
        sidelight(m, s * 1.07, LINE + .1, FLOOR + 1.62, 180, tint)
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        bell(m, 4.62, FLOOR + 1.78), fittings.house_number(m, 6.38, 0, FLOOR + 1.55, "3", .15, back="navy", tint="white"), props.hang(m, "lifering", 8.65, FLOOR + 1.45, light=True)
        fittings.bulkhead(m, 6.38, 0, FLOOR + 2., tint="gold", cage=False)
    with m.at(3.2, LINE + .1, 2.35, turn=225):                                             # to be seen from the street as well
        cloth.flag(m, 0, 0, 0, "sun", .72, 1.45)
    rug(m, 0, 4.22, FLOOR, ("#2f5288", "#f2ecdc", "#2f5288", "#f2ecdc", "#2f5288"))
    pots(m, [("agave", 1.5, 5.45, "bowl", "chalk"), ("agave", -4.9, 5.4, "bowl", "chalk")])
    for s in (1, -1):
        gravel(m, (s * 3.35 + 2.05, 5.99), (s * 3.35 - 2.05, 5.99), .95)
        garden(m, [("agave", s * x, 6.45, size, k == 0) for k, (x, size) in enumerate(((1.9, .5), (3.3, .42), (4.75, .55)))], .04)


def _his_back_garden(m):
    """The dinghy keel up on two blocks, its oars on the wall, the gas painted to match, a line for the dishcloths."""
    dinghy(m, -2.35, -6.57, .3, 2)
    for x in (-3.3, -1.4):
        box(m, "cinder", (x - .1, -6.95, -.05), (x + .1, -6.2, .29), bevel=0, hide="b")
    stoop(m, 3.8, -6., 1.3, .95, tint="#9db0bb", turn=-90., age=.2)
    with m.along((-5.5, -6.), (5.5, -6.)):
        gas(m, 7.25, cage=True), marine_more.oar(m, (8.32, -.42, 0), (8.38, -.05, 2.3)), marine_more.oar(m, (8.52, -.38, 0), (8.48, -.05, 2.28))
    with m.along((-5.5, FRONT), (-5.5, -4.3)):
        service(m, 2.75, 1.8, 3.75), name_boards(m, (("ESPERANZA", 5.33, 2.72), ("CORMORANT", 5.31, 2.42), ("VIENTO SUR", 5.34, 2.12)))
    gutter(m, [(-5.7, -6.26, 2.966), (5.7, -6.26, 2.966)], [(5.3, -6.34, 2.85), (5.3, -6.34, 2.7), (5.3, -6.05, 2.45), (5.3, -6.05, -.1)]), rain_chain(m, -5.5, -6.33, 2.85)
    with m.along((5.5, -6.), (5.5, FRONT)):
        props.hang(m, "hose", 4.54, .93, light=True)
    garden(m, [("aloe", 2.5, -6.35, .4), ("ixora", -5.98, -5.1, .75), ("ixora", -5.95, .9, .65), ("aloe", -5.9, -.2, .36), ("aloe", -5.9, 2.3, .34)])


@model("sol_clapboard_house_{:02d}", (10,), dirt=1.)
def old_family(m, n):
    """A steep hip, and a flatter roof round three sides of it over galleries on coral arches. The oldest house in the street, and it has a name."""
    look = Look("#f4dfa2", shade="#2f6a52", age=.5, rise=.185, high=4.05, pitch=.08)
    slim, shut, small = look.win(.74, 1.98, pitch=.1), look.far(.9, 1.5, "bahama"), look.far(.65, .85, panes=(1, 1))
    side, plain = look.far(.74, 1.98, "louvre", pitch=.1), look.far(.74, 1.98)
    wall(m, look, (4.2, FRONT), (-4.2, FRONT), [(.98, .32, slim), (2.6, .32, slim), (4.2, 0, look.way_in(1.1, 2.15, "panel", transom=.3)), (5.8, .32, slim), (7.42, .32, slim)])
    wall(m, look, (-4.2, FRONT), (-4.2, -1.9), [(1.5, .32, plain), (4., .32, plain)]), wall(m, look, (4.2, -1.9), (4.2, FRONT), [(1.7, .32, side), (4.2, .32, side)])
    wall(m, look, (-4.2, -6.), (4.2, -6.), [(1.5, .7, shut), (4.3, 0, look.out_back(style="plank")), (6.6, .7, shut)])
    for s in (1, -1):
        _cabinet(m, look, s, shut if s > 0 else look.far(.9, 1.5, "louvre"), small)
    tin = roofs.Style("seam", tint="#c78c70", under="white", open_=False, age=.6, how=dict(gap=.9))
    with m.at(0, -1.1):
        slopes = hipped(m, tin, 8.4, 9.8, look.high, 2.5, .36)
        rafters(m, slopes, .36, gap=2.)
        gutter(m, slopes[2], [(3.35, -5.33, 3.86), (3.35, -5.33, 3.66), (3.35, -4.98, 3.3), (3.35, -4.98, 1.)])                 # into the cistern
        rained(m, slopes, .65, .2), rooftop.spread(m, slopes[3], "seam", ["patch"], avoid=[(3.85, 3.3, 1.4, 1.5)]), rooftop.spread(m, slopes[1], "seam", ["vent", "mess"])
        with on_slope(m, slopes[3], 3.85, 3.3) as steep:
            rooftop.chimney(m, .62, .5, 1.5, steep, "seam")
    low = round_porch(m, tin, [(5.88, -6.24), (5.88, 6.26), (-5.88, 6.26), (-5.88, -6.24)], [(4.2, -6.24), (4.2, FRONT), (-4.2, FRONT), (-4.2, -6.24)], 3.12, 3.72)
    rafters(m, low, .36, gap=1.3)
    _galleries(m, look)
    _old_things(m)
    _cistern(m)


def _cabinet(m, look, s, shut, small):
    """One of the two small rooms that close the ends of the side galleries."""
    front, side, back = ((s * 5.5, -1.9), (s * 4.2, -1.9)), ((s * 5.5, -6.), (s * 5.5, -1.9)), ((s * 4.2, -6.), (s * 5.5, -6.))
    outer, inner = dict(high=3.16, end=3.66), dict(high=3.66, end=3.16)
    wall(m, look, *front[::s], [(.65, 0, look.out_back(.76, 2., "plank"))], **(outer if s > 0 else inner))
    wall(m, look, *side[::s], [(1.15, .7, shut), (3.1, 1.15, small)][::s], high=3.16)
    wall(m, look, *back[::s], ends=(s < 0, s > 0), **(inner if s > 0 else outer))
    strip(m, look, *((s * 4.2, y) for y in (-6., -1.9)[::s]), 3.55, look.high)


def _galleries(m, look):
    """Turned posts all round, boards sawn like fiddles in front, plain pickets down the sides, and the arches they stand on."""
    line = [(5.34, -1.9), (5.34, .85), (5.34, 3.45), (5.34, LINE), (3.3, LINE), (1.1, LINE)]
    plain = dict.fromkeys((0, 1, 2, 8, 9, 10), "picket")
    Veranda(line + [(-x, y) for x, y in line[::-1]], 2.98, rail="fiddle", rails=plain, gaps=(5,), skirt=None, pier=("coral", None), accent="white", beam_tint="white", top_rail=look.shade, age=look.age).draw(m)
    arcade(m, (5.42, -1.97), (5.42, 5.94), (1.42, 4.12, 6.67)), arcade(m, (-5.42, 5.94), (-5.42, -1.97), (1.2, 3.8, 6.5)), arcade(m, (5.42, 5.94), (-5.42, 5.94), (1.1, 3.1, 7.74, 9.74))
    solid(m, [(-5.5, -1.9), (-5.5, -6.), (5.5, -6.), (5.5, -1.9)], "coral", None, 3.9, gone=(3,))
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.17), boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#98a392", wide=.24, worn=(.8, 1.3))
    for x0, x1 in ((4.2, 5.5), (-5.5, -4.2)):
        ceiling(m, x0, -1.9, x1, FRONT, 3.17), boards(m, x0, -1.9, x1, FRONT, FLOOR, "x", "#98a392", wide=.26, worn=(.4, 2.))
    stone.steps(m, 1.9, FLOOR - .012, .22, "splayed", "wall", y=EDGE - .04, turn=180, riser=.175, splay=.1, stuff="coral", tint="clean")


def _old_things(m):
    """The name over the steps, a bougainvillea, rockers for two and a palm."""
    with m.at(0, LINE + .1, turn=180):
        signs.planks(m, ("LA CONSTANCIA",), 1.62, .24, 0, 2.7, ("white",), ("slab",), ("#2f6a52",), age=.4)
    _as_old_as_the_house(m)
    lie(m, "rocker", 2.9, 4.75, turn=20), lie(m, "rocker", 4.3, 4.9, turn=-22), lie(m, "table_cafe", 3.62, 4.45)
    with m.along((4.2, FRONT), (-4.2, FRONT)):
        for x in (3.37, 5.03):
            lantern(m, x, FLOOR + 2.05, "#2f6a52")
    gardens.hanging_basket(m, 4.3, LINE, 2.95, plain=True), gardens.hanging_basket(m, 5.34, 2.1, 2.95, plain=True)
    fittings.door_mat(m, 0, 4.2, FLOOR, 1.2, .6, "straw", "bottle"), pots(m, [("croton", 1.5, 5.15, "barrel"), ("snake", -1.5, 5.45, "glazed", "bottle"), ("fern", -4.8, 5.3)])
    old_palm(m, 4.75, 6.75)
    garden(m, [("fern", 5.2, 6.6, .55), ("fern", 4.1, 6.95, .5), ("heart", 3.5, 6.5, .6), ("fern", -4.6, 6.45, .5), ("heart", 5.95, -3.9, .65), ("fern", -5.95, .6, .5)])


def _as_old_as_the_house(m):
    """The bougainvillea: two bare trunks wound round each other beside the post, a great head of it over the eave, most of it towards the corner, arms along
    the gutter both ways and up the roof, and two that hang down before the porch."""
    trunk = [(-3.52, 6.4, -.05), (-3.4, 6.3, .7), (-3.52, 6.2, 1.5), (-3.38, 6.16, 2.3), (-3.44, 6.24, 3.), (-3.35, 6.0, 3.5)]
    other = [(-3.36, 6.44, -.05), (-3.52, 6.33, .6), (-3.38, 6.2, 1.3), (-3.5, 6.13, 2.1), (-3.38, 6.3, 2.8), (-3.9, 6.1, 3.4)]
    arms = [(-3.9, 6.1, 3.4), (-4.5, 6.15, 3.3), (-5.15, 6.24, 3.22)], [(-3.35, 6., 3.5), (-2.6, 6.05, 3.42), (-1.5, 6.2, 3.26)]
    low = [(-3.38, 6.28, 1.78, .16), (-3.54, 6.26, 2.42, .24)]
    head = [(-3.4, 6.02, 3.42, .5), (-4.02, 6.02, 3.42, .44), (-4.6, 6.1, 3.3, .32), (-5.12, 6.2, 3.22, .2), (-2.78, 5.98, 3.44, .38), (-2.24, 6.1, 3.34, .25), (-1.62, 6.2, 3.27, .17)]
    back, hanging = [(-3.1, 5.35, 3.56, .36), (-3.8, 5.3, 3.56, .3), (-3.45, 4.75, 3.62, .2)], [(-3.98, 6.4, 2.96, .28), (-4.06, 6.42, 2.56, .19), (-2.7, 6.4, 2.98, .22), (-4.66, 6.4, 2.95, .17)]
    bougainvillea(m, [trunk, other, *arms], low + head + back + hanging)


def _cistern(m):
    """The cistern of coral stone under its boards, steps of the same at the back door, a barrel and the meter."""
    with m.along((1.7, -6.9), (3.5, -6.9)):
        walls.render(m, walls.slab(1.8, 1.5, -.5), stuff="coral", age=.7)
    for a, b in (((3.5, -6.9), (3.5, -6.)), ((1.7, -6.), (1.7, -6.9))):
        with m.along(a, b):
            walls.render(m, walls.slab(.9, 1.5, -.5), stuff="coral", age=.7)
    for k in range(5):
        beam(m, "dock", (1.64, -6.84 + .18 * k, 1.021), (3.56, -6.84 + .18 * k, 1.021), .17, .05, up=(0, 0, 1), bevel=.004, cut=2, vary=.1)
    porch.steps(m, 1.2, FLOOR, .1, -6., turn=180, solid=True, stuff="coral")
    with m.along((-5.5, -1.9), (-5.5, -6.)):
        service(m, 2.15, 1.8, 2.95)
    lie(m, "barrel", -5.1, -6.35, 0), garden(m, [("heart", 4.6, -6.35, .6), ("aloe", -2.95, -6.35, .42)])


@model("sol_clapboard_house_{:02d}", (12,), dirt=.9)
def half_painted(m, n):
    """An L with its gabled room flush with the porch. They inherited it, chose lime green, and have got as far as the middle of the gable."""
    old, new = Look(ROSE, "#e2dacb", "#93a59c", "#93a59c", age=.95, rise=.14, high=3.95, wind=(1, .6)), Look(LIME, "white", BERRY, age=.04, rise=.14, high=3.95)
    ring = [(5.5, FRONT), (-1.6, FRONT), (-1.6, LINE), (-5.5, LINE), (-5.5, -6.7), (-.4, -6.7), (-.4, -5.), (5.5, -5.)]
    piers(m, ring, "block", "chalk")
    for k in (2, 3, 4, 7):
        a, b = sides(ring)[k]
        skirt(m, a, b, "boards", "white" if k == 3 else old.trim)
    _painted_walls(m, old, new, ring)
    _old_walls(m, old, ring)
    tin = roofs.Style("crimp", tint="#b9b6ab", trim=old.trim, under="white", open_=False, age=.8)
    with m.at(0, -.6):
        slopes = ell(m, tin, 11, 8.8, 3.95, 2.2, 3.9, LINE - FRONT)
        rafters(m, slopes[:4], .45), rafters(m, slopes[4:], .45, hips=False)
        rained(m, slopes, .65), rooftop.spread(m, slopes[3], "crimp", ["vent", "patch", "mess"]), rooftop.spread(m, slopes[0], "crimp", ["turbine"])
    with m.at(-2.95, -5.85, turn=180):
        rafters(m, roofs.shed(m, 5.1, 1.7, 2.95, 3.5, tin, over=.26, side=.2), .26, hips=False)
    _porch_beside_the_gable(m, old, tin)
    _the_painters(m)
    _not_yet(m, old)


def _half_done(primed, done):
    """A coat for a wall that is being painted from its right end, a few boards at a time: lime green, then undercoat, then what is left of the old paint.
    primed and done tell how far along the wall the two have come, at its foot and at its top."""
    def coat(m, shape, holes, tint, rise, age):
        shape, z, top = np.array(shape), FOOT, max(p[1] for p in shape)
        while z < top - .02:
            up, t = min(z + rise * m.pick((1, 1, 2, 3)), top), (z - FOOT) / (top - FOOT)
            a, b = (np.interp(t, (0, 1), ends) + m.rnd(-.3, .3) for ends in (primed, done))
            for x0, x1, paint, worn in ((-1, a, tint, age), (a, b, "chalk", .2), (b, 99, LIME, .03)):
                part = clip(shape, np.array([(x0, z), (x1, z), (x1, up + .008), (x0, up + .008)]))
                if len(part) > 2:
                    lapped(m, part, holes, paint, rise, worn)
            z = up
    return coat


def _painted_walls(m, old, new, ring):
    """The side that is done, with its new shutters up, and the gable, where the ladder stands."""
    shut, wide = new.far(.95, 1.65, "bahama"), new.win(1.45, 1.65, None, panes=(4, 1))
    wall(m, new, ring[2], ring[3], [(2.3, .6, wide)], rise=.975, tint=old.body, age=.8, coat=_half_done((1.5, .5), (2.3, 1.2)))
    wall(m, new, ring[3], (-5.5, -5.), [(1.7, .6, shut), (4.9, .6, shut), (8.1, .6, shut)])
    wall(m, new, (-5.5, -5.), ring[4], [(.9, 1.2, new.far(.6, .7, panes=(1, 1)))], high=3.5, end=2.95, ends=(False, True))


def _old_walls(m, old, ring):
    """The walls that wait their turn: bare wood showing, boards let in and never painted, and where the shutters hung the colour the house had once."""
    marks = dict(extra=ghosts("#cd8878", old.rise))
    tall, side = old.win(.9, 1.8, None, **marks), old.far(.95, 1.65, **marks)
    wall(m, old, ring[0], ring[1], [(1.5, .5, tall), (3.5, .5, tall), (5.5, 0, old.way_in(1., 2.15, "panel", transom=.32))])
    wall(m, old, ring[1], ring[2], [(1.03, .6, old.win(.7, 1.6, None))])
    wall(m, old, ring[4], ring[5], [(1.3, 1.2, old.far(.65, .7, panes=(1, 1))), (3.5, .95, old.far(1.3, 1.1, style="slider"))], high=2.95)
    wall(m, old, ring[5], ring[6], high=2.95, end=3.5)
    wall(m, old, (-5.5, -5.), ring[7], [(6.5, 0, old.out_back()), (9., .7, old.far(.95, 1.5))], gone=[(.05, .5, 5.05, 3.4)])
    wall(m, old, ring[7], ring[0], [(1.6, .6, side), (4.4, .6, side), (7.2, .6, old.far(.95, 1.6, extra=cooler))])
    with m.along(ring[7], ring[0]):
        mended(m, 2.6, 4.2, .56, 3, .14)


def _porch_beside_the_gable(m, old, tin):
    """Square posts with cut edges, a rail of diamonds with a few bars gone, and a low roof that dies against the gabled room."""
    Veranda([(5.34, FRONT), (5.34, LINE), (3.25, LINE), (1.15, LINE), (-1.1, LINE), (-1.6, LINE)], 2.98, "chamfer", .14, "diamond", bracket="curve", size=.42, gaps=(3,), skirt="boards",
            tint=old.trim, accent=old.shade, age=old.age).draw(m)
    low = round_porch(m, tin, [(5.78, 6.26), (-1.6, 6.26)], [(5.78, FRONT), (-1.6, FRONT)], 3.14, 3.7, closed=(False, True))
    rafters(m, low, .26, "white", hips=False), ceiling(m, -1.6, FRONT, 5.4, LINE, 3.17, old.trim)
    beam(m, "gloss", (-1.613, LINE + .03, 3.17), (-1.613, 6.275, 3.085), .024, .15, bevel=0, tint=old.trim)            # where it reaches past the gable
    with m.along((5.36, FRONT), (5.36, LINE)):
        lapped(m, [(0, 3.16), (2.06, 3.16), (0, 3.66)], (), old.body, .14, .6)
    boards(m, -1.6, FRONT, 5.5, EDGE, FLOOR, tint="#a9a49b", age=.8, worn=(.8, 2.))
    painted_steps(m, 1.9, 0, EDGE, "#a9a49b")


def _the_painters(m):
    """The ladder against the gable, pails and a splashed sheet under it, a shutter drying on trestles, and the four colours they tried beside the door."""
    with m.along((-1.6, LINE), (-5.5, LINE)):
        with m.at(.82):
            rooftop.ladder(m, 3.5, kind="wood"), props.pail(m, .02, -.66, 1.32, 90, "#9fb4c4", full=LIME)
    _splashed(m, -2.6, 6.55)
    props.pail(m, -3.35, 6.4, .02, 40, full=LIME), props.pail(m, -1.75, 6.75, .02, 200, "#9fb4c4", full="white")
    with m.along((5.5, FRONT), (-1.6, FRONT)):
        _tried(m, 6.15, FOOT + .14 * 8)
    _under_a_sheet(m, 3.2, 4.62, 3), lie(m, "radio", .62, 6.14, .525, 190)
    trestle(m, 3.1, 6.72, 0, 4, 2.1, turn=4)
    with m.at(3.75, 6.3, .84, turn=92), m.at(tip=-90):
        leaf(m, .85, 1.5, BERRY, .1, True)


def _tried(m, x, z, rise=.14):
    """Four squares of four colours on the old boards, two boards high each; x is from the wall's left end."""
    for k, tint in enumerate(("#f0cf6c", "#8fc9c4", "#b7a2d8", LIME)):
        x0, w = x + k * .225, m.rnd(.16, .19)
        for low in (z, z + rise):
            a, b = m.rnd(-.02, .02), m.rnd(-.02, .02)
            m.quads("paint", [[(x0 + a, -.0235, low + .002), (x0 + w + b, -.0235, low + .002), (x0 + w + b, -.0075, low + rise), (x0 + a, -.0075, low + rise)]], tint=tint)


def _under_a_sheet(m, x, y, turn=0.):
    """The sofa, covered until the painting is done: one sees its back, its arms and the hollow of its seat through the cloth, which falls to the floor in folds."""
    across = [(-1.08, 0), (-.99, .5), (-.95, 1), (-.86, 1), (-.77, 1), (-.69, 1), (-.35, 1), (0, 1), (.35, 1), (.69, 1), (.77, 1), (.86, 1), (.95, 1), (.99, .5), (1.08, 0)]
    along = [(.54, 0), (.47, .5), (.43, 1), (.33, 1), (.22, 1), (.14, 1), (.04, 1), (-.2, 1), (-.42, 1), (-.46, .5), (-.56, 0)]                  # from the wall to the street
    (u, ends), (v, sides) = np.transpose(across), np.transpose(along)
    (u, v), (ends, sides) = np.meshgrid(u, v), np.meshgrid(ends, sides)
    top = np.select([v > .2, np.abs(u) > .75], [.85 - .05 * np.abs(u) ** 6, .64 - .05 * (np.abs(u) > .9)], .44 + .06 * (np.abs(u) > .6) + .07 * (v > .1))
    fall = np.minimum(ends, sides)
    out = np.stack([np.sign(u) * (1 - ends) * (.03 + .045 * np.sin(v * 17 + 1)), np.sign(v) * (1 - sides) * (.03 + .045 * np.sin(u * 14))], -1)
    net = np.dstack([np.dstack([u, v]) + out, top * fall + .012]) + m.dice.normal(0, .006, (*u.shape, 3)) * (1, 1, .9)
    with m.at(x, y, FLOOR, turn=180 + turn):
        cloth.sheet(m, net, "plain", "bone")


def _splashed(m, x, y, w=2.4, d=1.3):
    """An old sheet on the ground with paint on it."""
    at = [[(x + w * (u - .5) + m.rnd(-.06, .06), y + d * (v - .5) + m.rnd(-.06, .06), .012 + m.rnd(0, .02)) for u in np.linspace(0, 1, 6)] for v in np.linspace(1, 0, 4)]
    m.grid("canvas", at, uv=np.array(at)[..., :2], tint="bone")
    for k in range(7):
        r, tint = m.rnd(.03, .1), m.pick((LIME, LIME, "white"))
        lathe(m, "smooth", [(r, 0), (0, .002)], x + m.rnd(-.45, .45) * w, y + m.rnd(-.4, .4) * d, .036, 7, tint=tint)


def _not_yet(m, old):
    """Behind the house: the old shutters leaning where they were put down, her fridge and her washing machine for whoever wants them, and a vine on the walls
    they haven't come to."""
    stoop(m, 1.05, -5., 1.3, 1., age=.9)
    with m.along((-5.5, -6.7), (-.4, -6.7)):
        for x, wide, high in ((-.06, .98, 2.75), (2.02, .78, 1.35)):
            with m.at(x):
                plants.climber(m, wide, high, "vine", .9, .14)
        with m.at(2.4, -.1):
            gardens.weeds(m, 4.8, .7, plain=True)
    for k in range(3):
        with m.at(4.42 + .07 * k, -5.42 - .05 * k, 0, tip=-13):
            leaf(m, .95, 1.6, old.shade, .1, True)
    with m.along((-.4, -6.7), (-.4, -5.)):
        gas(m, .75, tint="#5d8fb0", tall=False)
    household_more.fridge(m, 2.24, -5.42, 0, 184, "#dfe3cf", food=False, notes=0, rust=.6), household_more.washer(m, 3.06, -5.42, 0, 175, rust=.6, hose=False)
    with m.at(2.3, -5.87, .24, turn=3, tip=-9):
        signs.lettered(m, (("GRATIS", "marker", "#2b2a28", 0, 0, .46, .16),), .6, .34, tint="#b98f5e", thick=.008)                # nobody has come for them yet
        m.quads("paint", [[(.3, 0, -.17), (-.3, 0, -.17), (-.3, 0, .17), (.3, 0, .17)]], tint="#b98f5e")
    with m.along((5.5, -5.), (5.5, FRONT)):
        service(m, 3., 1.8, 3.7)
    garden(m, [("weed", 5.9, 3., .55), ("grass", 5.9, -1.2, .5), ("seagrape", 5.95, -3.9, .8), ("hibiscus", 5.3, 6.4, 1.25, True), ("weed", 1.5, 6.3, .4)])
    bare_bulb(m, 1.9, 4.8, 3.17, .25, .05)
    lie(m, "wateringcan", -6.1, 1.75, 0, 70), lie(m, "spade", -5.72, -3.2, 0, 90, tip=-9), lie(m, "carton", 1.55, -5.5, FLOOR, 12), lie(m, "carton", 1.58, -5.48, FLOOR + .34, -9)
