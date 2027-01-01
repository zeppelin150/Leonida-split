"""The clapboard family houses of Islas del Sol, twelve of them: raised floors, deep porches, tall windows and shutters in one strong colour.

Each lot is 11 m wide by 12 deep. The floor is at .7, the front wall 2.2 m behind the front of the lot, the door in its middle with the steps before it.
What they are made of is in houses_shell.py, the porches in houses_porch.py, and the people's own things in houses_life.py.
"""
from parts import cloth, fittings, furniture, gardens, marine_more, porch, props, rooftop, roofs, roofs_more, walls
from shop.order import model
from shop.solids import beam, box

from .cottages import cooler
from .houses_life import bicycle, border, garden, gas, hose_reel, lie, mended, pots, rag_line, service, trellis, washing_post, water_tank, wreath
from .houses_light import boards, rafters
from .houses_openings import awned, bare_bulb, globe, lantern, nailed_up, one_left, tin_over
from .houses_own import birdcage, greenhouse, mural, rug, scarecrow, welcome
from .houses_porch import Veranda, behind_mesh, flight, painted_steps, screened, stoop, sunburst
from .houses_roofs import bull_nose, hipped, lean_to, loose_sheet, rained, round_porch, strew, tarpaulin, winged
from .houses_seats import kitchen_chair
from .houses_shell import EDGE, FLOOR, FOOT, FRONT, Look, ceiling, halves, piers, skirt, solid, strip, wall
from .houses_yard import dug, little_tree, skiff, wigwam

LINE = EDGE - .14                                                        # where the porch posts stand


@model("sol_clapboard_house_{:02d}", (1,), dirt=.6)
def under_one_hip(m, n):
    """One great hip over house and porch, as ships' carpenters built them. A grandmother's, and the best kept house in the street."""
    look = Look("#fbd6cb", shade="#2b8683", door="#a8322c", age=.3, rise=.15, high=3.72, wind=(-1, -.5))
    ring = [(5.5, FRONT), (-5.5, FRONT), (-5.5, -6.), (1.4, -6.), (1.4, -4.1), (5.5, -4.1)]
    piers(m, ring)
    for a, b in ((ring[1], ring[2]), (ring[2], ring[3]), (ring[5], ring[0])):
        skirt(m, a, b)
    tall, shut, small = look.win(.85, 1.8), look.far(.95, 1.7, "bahama"), look.far(.65, .85, panes=(1, 1))
    wall(m, look, ring[0], ring[1], [(1.25, .5, tall), (3.4, .5, tall), (5.5, 0, look.way_in(1., 2.15, transom=.32)), (7.6, .5, tall), (9.75, .5, tall)])
    wall(m, look, ring[1], ring[2], [(1.7, .6, look.far(.95, 1.7)), (4.9, .6, look.far(.95, 1.5, extra=cooler)), (8., 1.2, small)])
    wall(m, look, ring[2], ring[3], [(1.2, 1.2, small), (4.4, .95, look.far(1.35, 1.15, style="slider"))])
    wall(m, look, ring[3], ring[4])
    wall(m, look, ring[4], ring[5], [(1.15, 0, look.out_back()), (3., .6, look.far(.85, 1.5))])
    wall(m, look, ring[5], ring[0], [(1.3, .6, shut), (3.95, .6, shut), (6.6, .6, shut)])
    red = roofs.Style("paleshingle", tint="#a8624f", under="haint", open_=False, age=.6, how=dict(step=.325))
    with m.at(0, -.07):
        slopes = hipped(m, red, 11, 11.86, look.high, 2.72, .5)
        rafters(m, slopes, .5)
        rained(m, slopes, .75, .1, (.97,), .0125), rooftop.spread(m, slopes[0], "shingle", ["vent"]), rooftop.spread(m, slopes[1], "shingle", ["vent", "mess"])
        for s in (1, -1):
            with m.at(0, s * .43):
                roofs_more.finial(m, look.high + 2.78, "urn", look.shade, 1.45, "gloss")                    # turned by her grandfather, who built boats
    _round_her_porch(m, look)
    _grandmother(m, look)
    _her_kitchen_door(m, ring)


def _round_her_porch(m, look):
    """Turned posts, sawn brackets and a comb of slats across the front; square posts at the kitchen door."""
    posts = (5.34, 3.2, .95, -.95, -3.2, -5.34)
    ceiling(m, -5.4, FRONT, 5.4, LINE, 3.58), ceiling(m, 1.4, -5.86, 5.4, -4.1, 3.58)
    Veranda([(5.34, FRONT), *[(x, LINE) for x in posts], (-5.34, FRONT)], 3.36, gaps=(3,), comb=(2, 3, 4), accent=look.shade, age=look.age).draw(m)
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#a7b3aa", worn=(.5, .8))
    flight(m, 1.94, 0, EDGE, "#a7b3aa")
    Veranda([(1.4, -5.86), (2.75, -5.86), (5.34, -5.86), (5.34, -4.1)], 3.36, "square", .11, gaps=(0,), bracket="brace", size=.3, age=look.age).draw(m)
    boards(m, 1.4, -6., 5.5, -4.1, FLOOR, tint="#a7b3aa", worn=(.6, 9))
    porch.steps(m, 1.1, FLOOR, 2.07, -6., turn=180)


def _grandmother(m, look):
    """She is out there every afternoon: the swing behind a screen of green, her rocker, her ferns, the flowers by the steps."""
    with m.along((-5.4, LINE - .1), (-5.4, FRONT + .1)):
        trellis(m, .93, 1.8, 3.25, "vine", look.trim, .85, plain=True)
    furniture.porch_swing(m, -4.2, 4.85, FLOOR, 2.86, 1.35, turn=90, tint="white", pad="#2b8683", pillows=(("plain", "coral"),), links=False)
    lie(m, "rocker", 2.3, 4.45, turn=14), lie(m, "cat", 3.1, 4.6, turn=-40)
    for x in (4.27, 2.07, -2.07):
        gardens.hanging_basket(m, x, LINE, 3.3, plain=True)
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        fittings.house_number(m, 6.34, 0, FLOOR + 1.45, "27", .1, kind="tile"), wreath(m, 5.5, FLOOR + 1.55)
        for x in (4.66, 6.34):
            lantern(m, x, FLOOR + 1.95)
    rug(m, 0, 4.22, FLOOR, ("#b8483d", "#efe3c4", "#4a9189", "#efe3c4", "#d99a3c"))
    pots(m, [("geranium", 1.35, 5.6), ("fern", -1.4, 5.55), ("snake", 1.1, 4.1, "glazed", "teal")])
    for side in (1, -1):
        border(m, (side * 3.25 + 2.15, EDGE + .05), (side * 3.25 - 2.15, EDGE + .05), .62)
    garden(m, [("croton", 1.5, 6.4, .7), ("hibiscus", 2.5, 6.4, .95, True), ("ixora", 3.45, 6.4, .65), ("croton", 4.3, 6.35, .8), ("areca", 5.1, 6.15, 1.8),
               ("ixora", -1.5, 6.4, .6), ("croton", -2.3, 6.4, .8), ("hibiscus", -3.3, 6.4, 1.), ("periwinkle", -4.1, 6.45, .4), ("croton", -4.8, 6.35, .9)])
    garden(m, [("ti", 5.95, 2.1, .7), ("fern", 6., -.4, .55), ("croton", 6., -2.9, .8), ("ti", -6., -1., .7), ("fern", -5.95, 2.6, .5)])


def _her_kitchen_door(m, ring):
    """Gas, hose and broom, herbs in tins on the steps, and the bird, who says good morning to everybody who comes this way."""
    with m.along(ring[2], ring[3]):
        gas(m, 6.35, tint="#7fa6bd", tall=False), trellis(m, 2.1, 1.15, 2.2, plain=True)
        with m.at(4.4, -.24):
            _herbs(m)
    with m.along(ring[1], ring[2]):
        service(m, 3.3, 1.9, 3.5)
    hose_reel(m, 3.4, -6.45)
    birdcage(m, 4.05, -5.35, 3.58)
    kitchen_chair(m, 4.5, -4.7, 200, "haint"), fittings.door_mat(m, 2.55, -4.45, FLOOR), bare_bulb(m, 3.4, -5.1, 3.58)
    pots(m, [("grass", 1.66, -5.75, "tin"), ("geranium", 2.95, -6.35, "tin")], FLOOR)


def _herbs(m):
    """A plank on two blocks under the kitchen window, with what she puts in the pot."""
    for x in (-.55, .55):
        box(m, "cinder", (x - .1, -.16, -.05), (x + .1, .14, .4), bevel=0, hide="b")
    beam(m, "dock", (-.85, -.01, .42), (.85, -.01, .42), .26, .04, up=(0, 0, 1), bevel=.003)
    pots(m, [("grass", -.6, 0, "tin"), ("geranium", -.2, 0, "clay"), ("fern", .2, -.01, "tin"), ("aloe", .6, 0, "clay")], .44)


@model("sol_clapboard_house_{:02d}", (2,), dirt=.8)
def portico(m, n):
    """A tall gabled portico in the middle and a lower porch on either side of it. The teacher's: her girls' bicycle and the blackboard on the porch."""
    look = Look("#d0e8d8", shade="#cf6a52", door="#2f4f80", age=.45, rise=.14, high=4.05, wind=(1, -.4))
    solid(m, [(5.5, FRONT), (-5.5, FRONT), (-5.5, -6.), (1.6, -6.), (1.6, -4.2), (5.5, -4.2)], "block", "chalk")
    shut, small = look.far(.95, 1.7, "board"), look.far(.65, .85, panes=(1, 1))
    wide = look.win(1.2, 1.85, "board", panes=(3, 1))
    wall(m, look, (5.5, FRONT), (-5.5, FRONT), [(1.95, .5, wide), (5.5, 0, look.way_in(1.25, 2.15, "glass", double=True, transom=.35)), (9.05, .5, wide)])
    wall(m, look, (-5.5, FRONT), (-5.5, -4.2), [(1.45, .6, shut), (6.55, .6, shut)])
    wall(m, look, (-5.5, -4.2), (5.5, -4.2), [(8.3, 0, look.out_back()), (9.9, 1.15, small)], gone=[(.05, .5, 7.05, 3.4)])
    wall(m, look, (5.5, -4.2), (5.5, FRONT), [(1.5, .6, shut), (3.9, .6, shut), (6.3, .6, shut)])
    tin = roofs.Style("crimp", tint="#6c7b7e", under="haint", open_=False, age=.45)
    lean_to(m, look, tin, (-5.5, 1.6, -4.2, -6.), 2.95, 3.55, ([(.9, 1., small)], [(1.6, .95, look.far(.7, 1., panes=(1, 1))), (4.6, .9, look.far(1.5, 1.1, style="slider"))], ()))
    with m.at(0, -.2):
        slopes, small = winged(m, tin, 11, 8., look.high, 2.15, ((0, 3.6, 2.15),))
        rafters(m, slopes[1:], .42)
        rained(m, slopes + small, .48), rooftop.spread(m, slopes[3], "crimp", ["vent"]), rooftop.spread(m, slopes[1], "crimp", ["dish", "vent"])
    _portico(m, look, tin)
    _teacher(m)
    _behind_the_school_books(m, look)


def _portico(m, look, tin):
    """Four tall posts under the gable, and the two low porches that lean on them."""
    with m.along((1.84, EDGE - .05), (-1.84, EDGE - .05)):
        walls.siding(m, [(0, 3.97), (3.68, 3.97), (1.84, 4.98)], tint=look.body, rise=look.rise, age=0)
        fittings.vent(m, 1.84, 0, 4.36, .5, .5, "round")
    ceiling(m, -1.75, FRONT, 1.75, EDGE - .1, 3.97)
    Veranda([(1.68, FRONT), (1.68, LINE), (1.02, LINE), (-1.02, LINE), (-1.68, LINE), (-1.68, FRONT)], 3.76, "chamfer", .15, "chinese", gaps=(0, 2, 4), bracket="curve",
            size=.5, bare=(0, 4), beam_tint=look.shade, age=look.age).draw(m)
    for s in (1, -1):
        line = [(5.34, FRONT), (5.34, LINE), (3.5, LINE), (1.76, LINE)]
        Veranda(line if s > 0 else [(-x, y) for x, y in line[::-1]], 2.98, "chamfer", .13, "chinese", bracket="curve", size=.42, beam_tint=look.shade, top_rail=look.shade, age=look.age).draw(m)
        with m.at(s * 3.68, (FRONT + EDGE) / 2):
            rafters(m, roofs.shed(m, 3.5, EDGE - FRONT, 3.14, 3.66, tin, over=.26, side=.12), .26, hips=False)
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, tint="#9cafa9", worn=(.7, 1.))
    painted_steps(m, 1.85, 0, EDGE, "#9cafa9")


def _teacher(m):
    """The children did their sums out here, and left the bicycle where they jumped off it. The yard is swept every morning; one hibiscus stands in it."""
    bicycle(m, 2.35, 6.35, 0, turn=8, tint="#c9a22e", size=.78, tip=-9)
    lie(m, "chalkboard", 3.9, 4.3, turn=-16), kitchen_chair(m, 2.9, 4.75, 150, "#6fa3c4"), kitchen_chair(m, 4.6, 5., 205, "#d9b04a")
    lie(m, "bench", -3.5, 4.25), lie(m, "ball", -2.2, 5.4)
    furniture.hammock(m, (-5.25, 4.3, 2.6), (-2., 5.2, 2.6), low=.75 + FLOOR, wide=1., tint="#cf6a52", pillow=None)
    globe(m, 0, 4.9, 3.97, .75, .13, "black"), bare_bulb(m, 3.5, 4.9, 3.5, .5)
    with m.along((5.5, FRONT), (-5.5, FRONT)):
        fittings.house_number(m, 4.5, 0, FLOOR + 1.6, "8", .2, "#c9512f", "bare")
    with m.along((-5.5, FRONT), (-5.5, -4.2)):
        mural(m, 4., FLOOR + .28, .14)
    welcome(m, "HOLA", 0, 4.18, FLOOR), pots(m, [("croton", 1.28, 5.22), ("croton", -1.3, 5.28)])
    little_tree(m, -4.3, 6.22, "frangipani", 2.7, 2.05), garden(m, [("oleander", 5.94, -3.3, .8), ("fern", 5.95, 2.9, .5)])


def _behind_the_school_books(m, look):
    """The school garden: a greenhouse of old windows, a bed that her class has dug, and what they put up to keep the birds off it."""
    stoop(m, 3.2, -4.2, 1.4, 1.05, tint="#adbbb6")
    dug(m, (-5.4, -6.02), (-3.55, -6.02), .95, 2), scarecrow(m, -4.5, -6.62, 8)
    with m.along((1.6, -6.), (1.6, -4.2)):
        gas(m, .6, tint="#b5483a", tall=False), fittings.bulkhead(m, 1.1, 0, FLOOR + 1.9, cage=False)
    with m.along((-5.5, -6.), (1.6, -6.)):
        greenhouse(m, 3.02), mended(m, 5.6, 6.5, .78, 2, look.rise)
    with m.along((5.5, -4.2), (5.5, FRONT)):
        service(m, 2.74, 1.75, 3.7)
    lie(m, "crate_plastic", 4.7, -4.7, 0, 20), lie(m, "ball", 4.75, -4.72, .25), hose_reel(m, 5., -5.3)


@model("sol_clapboard_house_{:02d}", (3,), dirt=.8)
def two_gables(m, n):
    """Two gabled rooms come forward on either side of a small porch. Two sisters' house: one likes blue and beans, the other peach and flowers, and each
    has painted up to the exact middle."""
    blue = Look("#a3cfe8", shade="#e0993a", age=.4, rise=.14, high=3.85)
    peach = Look("#fbcba4", shade="#2e7f80", age=.4, rise=.14, high=3.85)
    ring = [(5.5, FRONT), (5.3, FRONT), (5.3, 5.82), (1.9, 5.82), (1.9, FRONT), (-1.9, FRONT), (-1.9, 5.82), (-5.3, 5.82), (-5.3, FRONT), (-5.5, FRONT),
            (-5.5, -6.), (-1.7, -6.), (-1.7, -4.3), (1.7, -4.3), (1.7, -6.), (5.5, -6.)]
    solid(m, ring, "oldbrick", "clean")
    small, tall = blue.far(.65, .85, panes=(1, 1)), blue.far(.95, 1.65)
    shut, shade = peach.far(.95, 1.65, "bahama"), blue.far(.95, 1.65, extra=awned)
    wall(m, blue, ring[4], ring[5], [(.78, .55, blue.win(.7, 1.7, None)), (1.9, 0, blue.way_in(1., 2.25, "louvre")), (3.02, .55, blue.win(.7, 1.7, None))],
         coat=halves(blue.body, peach.body))
    _sister(m, blue, 1, awned), _sister(m, peach, -1)
    wall(m, peach, ring[9], ring[10], [(2., .6, shut), (4.9, .6, shut), (7.8, .6, tall)], rise=2.5)
    wall(m, blue, ring[15], ring[0], [(1.9, .6, tall), (4.9, .6, shade), (7.8, .6, shade)], rise=2.5)
    wall(m, peach, ring[10], ring[11], [(1.9, .9, peach.far(1.3, 1.15, style="slider"))]), wall(m, blue, ring[14], ring[15], [(1.9, 1.2, small)])
    wall(m, peach, ring[11], ring[12]), wall(m, blue, ring[13], ring[14])
    wall(m, blue, ring[12], ring[13], [(1.1, 0, blue.out_back()), (2.6, .7, blue.far(.8, 1.3))], coat=halves(peach.body, blue.body))
    for x in (-5.4, 5.4):                                                # the hand's breadth by which the two rooms are narrower than the house
        beam(m, "paint", (x, FRONT - .005, FOOT - .05), (x, FRONT - .005, blue.high + .1), .23, .05, up=(0, 1, 0), bevel=.005, cut=2, tint="white")
    tin = roofs.Style("seam", tint="#b7c3c8", under="white", open_=False, age=.42, how=dict(gap=.62))
    with m.at(0, -1.1):
        slopes, small = winged(m, tin, 11, 9.8, blue.high, 2.5, ((-3.6, 3.4, 2.02), (3.6, 3.4, 2.02)), "gable")
        rafters(m, slopes[1:], .42, hips=False)
        rained(m, slopes + small, .38), strew(m, slopes[1], "seam", ["heater", "vent"]), rooftop.spread(m, slopes[0], "seam", ["vent"], avoid=[(0, 0, 12, 3.3)])
    _between_the_gables(m, blue.shade, peach.shade)
    _sisters(m)
    _elder(m), _younger(m)
    _back_porch(m, blue, ring)


def _sister(m, look, s, over=None):
    """One of the two rooms, its front window wide and its gable boarded upright with a fan of slats in it. over is an awning for its side window, if she
    has one; the other has a shutter."""
    a, b = (5.3 if s > 0 else -1.9), (1.9 if s > 0 else -5.3)
    wall(m, look, (a, 5.82), (b, 5.82), [(1.7, .65, look.win(1.5, 1.6, None, panes=(4, 1), hood="peak"))], rise=.87)
    for x, y0, y1 in ((a, FRONT, 5.82), (b, 5.82, FRONT)):
        side = look.far(.7, 1.6) if abs(x) < 2 else look.far(.8, 1.65, extra=over) if over else look.far(.8, 1.65, "bahama")
        wall(m, look, (x, y0), (x, y1), [(1.01, .65 if abs(x) < 2 else .6, side)])
    with m.along((a, 5.82), (b, 5.82)):
        walls.planks(m, [(.16, 3.72), (3.24, 3.72), (1.7, 4.5)], tint=look.trim, wide=.16, thick=.028, age=.3)
        sunburst(m, 1.7, 3.8, .5, look.shade)
        with m.at(1.7, 0, FLOOR + .56):
            gardens.window_box(m, 1.5, "geranium" if s > 0 else "periwinkle", look.shade, plain=True)


def _between_the_gables(m, left, right):
    """The small porch, which they share: two round posts on brick, and a roof in two colours that curls over at its edge."""
    Veranda([(1.9, LINE), (.95, LINE), (-.95, LINE), (-1.9, LINE)], 3.02, "round", .17, "rays", bracket=None, gaps=(1,), knee=.95, pier=("oldbrick", "clean"), beam_tint="white",
            accent="white", age=.4).draw(m)
    bull_nose(m, roofs.Style("seam", (left, right), "white", "white"), 1.862, 2.42, 3.74, 3.2)
    boards(m, -1.9, FRONT, 1.9, EDGE, FLOOR, tint="#b3b5ae", worn=(.7, .9))
    porch.steps(m, 1.7, FLOOR, 0, EDGE, solid=True, stuff="oldbrick")


def _sisters(m):
    """Coffee at ten and at four, every day, each on her own side."""
    for x, turn, tint in ((1.3, 20, "#e0993a"), (-1.32, -20, "#2e7f80")):
        kitchen_chair(m, x, 4.35, turn, tint)
    furniture.cafe_table(m, -1.4, 5.15, FLOOR, r=.27, tint="white"), lie(m, "cat", 1.4, 5.3, turn=70)
    globe(m, 0, 4.7, 3.48, .28, .1)
    for s, tint in ((1, "#e0993a"), (-1, "#2e7f80")):
        fittings.door_mat(m, s * .28, 4.15, FLOOR, .5, .44, tint, "umber")


def _elder(m):
    """Beans, and two rows of something lower, dug over every spring."""
    dug(m, (5.3, 5.84), (1.15, 5.84), 1.25, 3)
    for x in (4.75, 3.35, 1.95):
        wigwam(m, x, 6.72)
    garden(m, [("heart", 5.9, 1.3, .7), ("arrow", 5.95, -.6, .5), ("arrow", 5.95, -1.3, .45)]), water_tank(m, 5.95, -4.9, .3, "#35424a", .44, 1.)


def _younger(m):
    """Flowers, and nothing one could eat."""
    border(m, (-1.15, 5.88), (-5.3, 5.88), .68, "coral")
    garden(m, [("hibiscus", -2., 6.3, .75, True), ("periwinkle", -2.75, 6.45, .5), ("geranium", -3.1, 6.35, .5, True), ("ixora", -3.8, 6.3, .7), ("periwinkle", -4.4, 6.45, .5), ("croton", -5., 6.25, 1.),
               ("croton", -6., -.6, .8)])
    with m.along((-5.5, FRONT), (-5.5, -6.)):
        trellis(m, 3.0, .95, 2.3, "pink", plain=True)


def _back_porch(m, look, ring):
    """Between the two back rooms, closed with mesh against the mosquitoes: the washing tub, the gas and the line that goes from her corner to hers."""
    boards(m, -1.7, -6., 1.7, -4.3, FLOOR, tint="#b3b5ae", worn=(.6, 9)), ceiling(m, -1.7, -5.95, 1.7, -4.3, 3.45)
    beam(m, "gloss", (-1.7, -5.92, 3.52), (1.7, -5.92, 3.52), .12, .7, bevel=.006, cut=3, tint=look.trim), beam(m, "paint", (-1.7, -5.97, .56), (1.7, -5.97, .56), .04, .25, bevel=.005, cut=3, tint=look.trim)
    for a, b, door in ((-1.7, -.5, None), (-.5, .5, look.shade), (.5, 1.7, None)):
        with m.along((a, -5.92), (b, -5.92), FLOOR):
            screened(m, b - a, 2.5, look.trim, door=door, ends=not door)
    porch.steps(m, 1., FLOOR, 0, -6., turn=180), bare_bulb(m, 0, -5.1, 3.45)
    pots(m, [("aloe", -.75, -6.3), ("grass", -1.05, -6.3)], 0)
    with m.along(ring[14], ring[15]):
        gas(m, .5), service(m, 3.4, 1.8, 3.6)
    with m.along(ring[10], ring[11]):
        mended(m, 1.2, 2.3, .78, 1, look.rise)
    washing_post(m, -5.2, -6.7)
    rag_line(m, (-5.2, -6.7, 2.05), (1.75, -6.05, 2.6), ("dress", "case", "towel"), .2, .55)


@model("sol_clapboard_house_{:02d}", (4,), dirt=1.2)
def round_two_sides(m, n):
    """A porch round two sides of a house that stands to one side of its lot. The old man goes out for crayfish and lets the paint look after itself."""
    look = Look("#cddfc6", trim="cream", shade="#96504a", door="#6f93a8", age=1., rise=.15, high=4.12, wind=(1, .8))
    ring = [(3.3, FRONT), (-5.5, FRONT), (-5.5, -6.), (5.5, -6.), (5.5, -3.1), (3.3, -3.1)]
    piers(m, ring, "coral", None)
    tall, bare, small, plain = look.win(.9, 1.8), look.win(.9, 1.8, None), look.far(.65, .85, panes=(1, 1)), look.far(.95, 1.6)
    wall(m, look, ring[0], ring[1], [(1.2, .5, tall), (3.3, 0, look.way_in(1., 2.1, "screen", extra=behind_mesh)), (5.5, .5, look.win(.9, 1.8, None, extra=one_left)),
                                     (7.65, .5, look.win(.9, 1.8, None, extra=nailed_up))])
    wall(m, look, ring[1], ring[2], [(1.6, .6, look.far(.95, 1.6, extra=tin_over)), (4.8, .6, plain), (7.9, .6, plain)])
    wall(m, look, ring[2], (3.3, -6.), [(1.5, 1.2, small), (4.2, .9, look.far(1.3, 1.15, style="slider")), (7.2, 0, look.out_back(style="plank"))])
    wall(m, look, ring[5], ring[0], [(1.7, .5, bare), (5.1, .5, bare)])
    strip(m, look, (3.3, -6.), (3.3, -3.1), 3.55, 4.12)
    _closed_in(m, ring)
    tin = roofs.Style("crimp", tint="#8f8676", trim="cream", under="grey", open_=False, age=.95)
    with m.at(-1.1, -1.1):
        slopes = hipped(m, tin, 8.8, 9.8, look.high, 2.42, .42)
        rafters(m, slopes, .42, "cream")
        rained(m, slopes, .9, .25), rooftop.spread(m, slopes[3], "crimp", ["vent", "patch"], avoid=[(4.9, .2, 3.4, 2.4)]), rooftop.spread(m, slopes[0], "crimp", ["vent", "patch", "aerial"])
        rooftop.spread(m, slopes[1], "crimp", ["patch", "mess"]), tarpaulin(m, slopes[3], 5.2, .5)
    low = round_porch(m, tin, [(5.78, -6.2), (5.78, 6.26), (-5.72, 6.26)], [(3.3, -6.2), (3.3, FRONT), (-5.72, FRONT)], 3.18, 3.78)
    rafters(m, low, 2.6, "grey", 1.05, short=0), beam(m, "paint", (5.78, 6.26, 3.085), (3.3, FRONT, 3.685), .07, .14, bevel=0, tint="grey"), loose_sheet(m, low[1], 2.75, slid=1.12)
    _old_porch(m, look)
    _crayfish(m)
    _his_yard(m, ring)


def _closed_in(m, ring):
    """The end of the porch that somebody closed in for a bathroom, with what boards he could get."""
    other = Look("#d5cba8", trim="cream", age=.75, rise=.18, high=3.1)                # boards of 20 cm and more lose the shade under their laps
    wall(m, other, (3.3, -6.), ring[3], [(1.1, 1.15, other.far(.6, .7, panes=(1, 1)))], high=3.62, end=3.08, ends=(False, True))
    wall(m, other, ring[3], ring[4], [(1.45, .95, other.far(1.1, 1.05, style="slider"))], high=3.08)
    wall(m, other, ring[4], ring[5], [(1.15, 0, other.out_back(.8, 1.98, "plank", tint="#7c9a8e"))], high=3.08, end=3.62)


def _old_porch(m, look):
    """Turned posts, one of them gone and a length of timber in its place, and balusters that have dropped out."""
    line = [(5.34, -3.1), (5.34, -.85), (5.34, 1.4), (5.34, 3.62), (5.34, LINE), (3.1, LINE), (.95, LINE), (-.95, LINE), (-3.15, LINE), (-5.34, LINE), (-5.34, FRONT)]
    Veranda(line, 2.98, gaps=(6,), skirt=None, pier=("coral", None), tint="cream", accent=look.shade, beam_tint=look.shade, odd=(2, 8), lost={1: (3, 4, 9), 4: (6,), 5: (2, 11), 7: (8, 9, 10), 8: (1,)}, age=look.age).draw(m)
    boards(m, -5.5, FRONT, 5.5, EDGE, FLOOR, age=.95), boards(m, 3.3, -3.1, 5.5, FRONT, FLOOR, "x", age=.95)
    box(m, "ply", (1.25, 4.5, FLOOR), (2.45, 5.35, FLOOR + .018), bevel=0, hide="b")
    porch.steps(m, 1.7, FLOOR, 0, EDGE)


def _crayfish(m):
    """Traps, floats and a net over the rail: half the boat lives on the porch."""
    marine_more.traps(m, 4.35, -2.2, FLOOR, 2, 1, 2, turn=90)
    cloth.netting(m, (-1.2, LINE, FLOOR + .99), (-2.95, LINE, FLOOR + .99), .6, .4, floats=None)
    furniture.hammock(m, (-5.2, 4., 2.55), (-3.3, 5.75, 2.5), low=.7 + FLOOR, wide=1., tint="#a8573f", pillow=None)
    with m.along((3.3, FRONT), (-5.5, FRONT)):
        props.floats(m, 4.45, FLOOR + 1.9, 7, .5, light=True)
    bare_bulb(m, 1.3, 4.9, 3.49, .45, .05)
    with m.along((3.3, -3.1), (3.3, FRONT)):
        props.hang(m, "lifejacket", 3.4, FLOOR + 1.6, light=True)
    marine_more.oar(m, (3.42, .55, FLOOR), (3.36, .85, FLOOR + 2.25)), marine_more.oar(m, (3.45, .35, FLOOR), (3.36, .4, FLOOR + 2.2))
    lie(m, "boots", 1.1, 4.15, turn=20), kitchen_chair(m, 2., 4.9, -165, "#9db0a6"), lie(m, "drum_plastic", 4.9, 5.35), props.coolbox(m, 3.9, 4.4, FLOOR, 96, tint="red")
    props.coil(m, 4.3, .6, FLOOR, .28)


def _his_yard(m, ring):
    """What is under the porch and behind the house, and the weeds that have come up round all of it."""
    stoop(m, 1.7, -6., 1.3, 1., turn=90.)
    with m.along(ring[2], (3.3, -6.)):
        mended(m, 5.2, 6.5, 1.42, 3, .15)
    with m.along(ring[1], ring[2]):
        service(m, 3.1, 1.8, 3.8), mended(m, .9, 2.4, .56, 2, .15)
    lie(m, "tyre", -2.4, 5.2, 0), lie(m, "barrel", 5.9, -5.3, 0), props.pallet(m, -4.1, 5.2, .02, 8)
    _his_motor(m)
    skiff(m, 3.55, 6.74, 4)
    garden(m, [("seagrape", -4.95, 6.45, 1.05), ("weed", -3.6, 6.3, .5), ("dock", -2., 6.25, .5), ("weed", 1.3, 6.4, .45), ("grass", 2.3, 6.35, .5), ("weed", 4., 6.95, .45),
               ("dock", 5.7, 6.4, .55), ("grass", 3., 7.2, .4),
               ("weed", 5.9, 3.1, .55), ("grass", 5.85, .9, .5), ("dock", 5.9, -1.4, .5), ("seagrape", 6., -3.6, .85), ("weed", -5.85, 1.7, .5), ("buttonwood", -5.98, -1.6, .9), ("weed", -5.9, -4.3, .5),
               ("dock", -1.2, -6.25, .5), ("heart", 4.2, -6.3, .65)])


def _his_motor(m):
    """The outboard on its stand behind the house, where it has been since it stopped, the fish boxes, and the floats that wash up."""
    for x in (-3.15, -2.25):
        for s in (1, -1):
            beam(m, "dock", (x, -6.5 + s * .3, -.05), (x, -6.5 + s * .05, .92), .05, .09, up=(1, 0, 0), bevel=0)
    beam(m, "dock", (-3.3, -6.5, .86), (-2.1, -6.5, .86), .05, .24, bevel=.004)
    marine_more.outboard(m, -2.7, -6.53, .99, tint="sand", band="oxblood", turn=180)
    for k, (x, turn, tint) in enumerate(((-4.3, 4, "blue"), (-4.32, -7, "blue"), (-4.27, 11, "chalk"))):
        marine_more.fishbox(m, x, -6.4, .285 * k, turn=turn, tint=tint)
    with m.along((-5.5, -6.), (3.3, -6.)):
        props.floats(m, 2.65, 2.35, 9, .8, light=True)
