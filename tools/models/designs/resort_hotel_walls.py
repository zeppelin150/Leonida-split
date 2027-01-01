"""El Colonial's walls: the front between the wings, the wings with a loggia each under the roof, their ends, and everything that two thousand reporters have hung on them."""
import numpy as np

from parts import arcades, lamps, rooftop
from parts.orders import column
from parts.wear import band, patches, stain
from parts.windows import Window
from shop.solids import box, floor

from .resort_hotel_kit import attic, awning, balcony, boarded, cooler, eaves, guard, ledge, quoins, rail, rows, sash, shutters, sill, sills, square_floor, tall, two_ends, wall
from .resort_hotel_plan import BASE, DECK, EAVE, FLOORS, GREEN, HALF, INNER, MAIN, REAR, ROSE, ROSY, TOWER_X, TRIM, WALK, WING

OLDER = ("#eed0a9", "#c9776f", "#f0c3b8")


def walls(m):
    for s in (-1, 1):
        ends = ((INNER, TOWER_X) if s > 0 else (-TOWER_X, -INNER))
        with m.along((ends[0], MAIN), (ends[1], MAIN)):
            main_front(m, INNER - TOWER_X, s)
        outer, inner = s * HALF, s * INNER
        with m.along((max(outer, inner), WING), (min(outer, inner), WING)):
            wing_front(m, HALF - INNER, s)
        with m.along(*(((INNER, WING), (INNER, MAIN)) if s > 0 else ((-INNER, MAIN), (-INNER, WING)))):
            cheek(m, WING - MAIN, s)
        with m.along(*(((HALF, REAR), (HALF, WING)) if s > 0 else ((-HALF, WING), (-HALF, REAR)))):
            end(m, WING - REAR, s)


def dress(m, x, z, f, shade=0):
    """What hangs at one window of floor f: an awning, shutters, a cooler."""
    sill(m, x, z)
    if shade > 1:
        shutters(m, x, z)
    elif shade:
        awning(m, x, z + 1.9, faded=m.chance(.3))
    elif m.chance(.12):
        cooler(m, x, z)


def main_front(m, long, s):
    """Six bays a side over the garden: doors to it, then rooms, the sun kept out of two floors by canvas and of two by shutters."""
    xs, units = (np.arange(6) + .5) * long / 6, []
    units += [(x, WALK, tall(1.9, 3., ("lobby", "dining", "club")[k % 3])) for k, x in enumerate(xs)]
    units += [(x, FLOORS[0] + .04, tall(room="hotel" if k % 3 else "suite")) for k, x in enumerate(xs)]
    units += rows(xs, (1, 2, 3, 4), .72, lambda: sash(m)) + rows(xs, (5,), .55, attic)
    holes = wall(m, long, WALK, EAVE, units, ROSE, .3)
    for f in (1, 2, 3, 4):
        for k, x in enumerate(xs):
            dress(m, x, FLOORS[f] + .72, f, 2 if f in (3, 4) else not m.chance(.12))
    sills(m, xs, FLOORS[5] + .55, 1.)
    if s < 0:
        boarded(m, xs[2], FLOORS[3] + .72)
    for z in (FLOORS[1] - .12, FLOORS[5] - .1):
        ledge(m, 0, long, z, .22, .1)
    eaves(m, 0, long, EAVE, holes)
    wash(m, long, holes)


def wash(m, long, holes, z0=6., z1=EAVE - 1):
    """Older coats of paint where the last one has let go."""
    for k, tint in enumerate(OLDER[:2]):
        patches(m, "spall", .2, long - .2, z0, z1, .1, y=-.0035 * (k + 1), tint=tint, holes=holes, cut=2., big=.8)


def wing_front(m, long, s):
    """Four bays, a long balcony on the second floor and a short one on the fourth, and under the roof a loggia."""
    xs, units = (np.arange(4) + .5) * long / 4, []
    units += [(x, WALK, tall(1.9, 3.2, "dining" if s > 0 else "club")) for x in xs]
    units += rows(xs, (0,), .2, tall) + rows(xs, (2, 4), .72, lambda: sash(m))
    units += rows(xs[1:3], (1, 3), .04, lambda: tall(1.3, 2.3)) + rows(xs[::3], (1, 3), .72, lambda: sash(m))
    holes = wall(m, long, BASE, FLOORS[5], units, ROSY, .3)
    for x in xs:
        guard(m, x, FLOORS[0] + .2), awning(m, x, WALK + 3.25, 2.5, 1.2, .9), awning(m, x, FLOORS[0] + 2.75, 1.84)
        box(m, "smooth", (x - .95, -.2, FLOORS[0] + .08), (x + .95, 0, FLOORS[0] + .194), bevel=0, hide="f", tint=TRIM)
    for f, k, shade in ((1, 0, 1), (1, 3, 1), (2, 0, 1), (2, 1, 0), (2, 2, 0), (2, 3, 1), (3, 0, 1), (3, 3, 1), (4, 0, 2), (4, 1, 2), (4, 2, 2), (4, 3, 2)):
        dress(m, xs[k], FLOORS[f] + .72, f, shade)
    balcony(m, xs[1] - 1.3, xs[2] + 1.3, FLOORS[1]), balcony(m, xs[1] - 1.3, xs[2] + 1.3, FLOORS[3])
    for k in (1, 2):
        awning(m, xs[k], FLOORS[1] + 2.45, 1.8, .9), awning(m, xs[k], FLOORS[3] + 2.45, 1.8, .9, faded=1)
    ledge(m, 0, long, DECK - .18, .26, .12), ledge(m, 0, long, FLOORS[5] - .24, .26, .14)
    two_ends(m, long, BASE + .9, FLOORS[5] - .26)
    for z, h in ((FLOORS[5] - .26, 2.2), (DECK - .2, 1.)):
        band(m, "streaks", 0, long, z, h, .55, holes=holes)
    foot(m, long, holes)
    loggia(m, long, s)
    wash(m, long, holes, z1=FLOORS[5] - .4)


def foot(m, long, holes):
    """A dado of coral stone."""
    low = [h for h in holes if h[1] < 1.4]
    for a, b in arcades.between(long, sorted((h[0] - .17, h[2] + .17) for h in low)):
        if b - a > .05:
            box(m, "coral", (a, -.07, BASE - .6), (b, 0, BASE + .8), bevel=.02, hide="fb", cut=1.5, tint="#d8c4a2")
    band(m, "splash", 0, long, BASE, .78, .6, y=-.073, holes=[(a - .2, BASE - .1, c + .2, d) for a, b, c, d in low])


def loggia(m, long, s):
    """Six arches on columns under the eaves, a deep green ceiling behind, and doors to the six dearest rooms."""
    z, n, deep = FLOORS[5], 6, 1.9
    openings = arcades.bays(long, [1] * n, .34, .62)
    with m.at(.015, 0, 0):
        arcades.arches(m, long - .03, EAVE, [(a - .015, b - .015) for a, b in openings], z + 1.55, rise=.86, deep=.34, tint=ROSY, inside=ROSY, band_=(.12, .04, "smooth", TRIM), age=.2, steps=8)
    for k, (a, b) in enumerate(arcades.between(long, openings)):
        if k in (0, n):
            box(m, "stucco", (max(a, .015), 0, z - .02), (min(b, long - .015), .34, z + 1.552), bevel=0, hide="bt", tint=ROSY)
        else:
            column(m, (a + b) / 2, .17, z + .02, z + 1.57, "tuscan", .125, tint=TRIM, stuff="smooth", plain=True)
    for a, b in openings:
        rail(m, [(a - .02, .17), (b + .02, .17)], z, .78, .44, 9., .16, ends=False)
    square_floor(m, "terracotta", 0, 0, long, deep, z + .004, cut=3.)
    floor(m, "paint", [(0, .3), (long, .3), (long, deep), (0, deep)], EAVE - .08, cut=3., flip=True, tint="#6f9a8c")
    with m.at(0, deep, 0):
        doors = [((a + b) / 2, z + .02, Window(1.1, 2.2, "casement", panes=(1, 3), trim=TRIM, sash=GREEN, case="band", room="suite", plain=True)) for a, b in openings]
        wall(m, long, z, EAVE, doors, "#eab0a6", 0, 2.)
    for x, flip in ((.34, False), (long - .34, True)):
        m.quads("stucco", [[(x, 0, z), (x, deep, z), (x, deep, EAVE), (x, 0, EAVE)][::-1 if flip else 1]], tint=ROSY)
    eaves(m, 0, long, EAVE, [(a, z, b, z + 2.45) for a, b in openings])


def cheek(m, long, s):
    """A wing's short side towards the garden."""
    xs, units = (np.arange(2) + .5) * long / 2, []
    units += rows(xs, range(1, 5), .72, lambda: sash(m)) + rows(xs, (0,), .2, lambda: tall(1.3, 2.3)) + rows(xs, (5,), .55, lambda: sash(m, 1., 1.5))
    holes = wall(m, long, BASE, EAVE, units, ROSE, .25)
    for f in range(1, 5):
        for x in xs:
            dress(m, x, FLOORS[f] + .72, f, f in (1, 2))
    for x in xs:
        sill(m, x, FLOORS[5] + .55, 1.), guard(m, x, FLOORS[0] + .2, 1.35)
    ledge(m, 0, long, FLOORS[1] - .12, .22, .1), ledge(m, 0, long, FLOORS[5] - .24, .26, .14)
    eaves(m, 0, long, EAVE, holes)
    quoins(m, 0 if s > 0 else long, DECK + .1, FLOORS[5] - .26, 1 if s > 0 else -1)
    band(m, "splash", 0, long, DECK, .7, .5, holes=holes)


def dish(m, x, z):
    with m.at(x, 0, z):
        rooftop.dish(m, .42, m.rnd(-30, 30), 40, wall=True, tint="#d9d6cc")


def side_dress(m, xs):
    """What hangs at the windows of a short end, the ones left and right of its balconies."""
    for x, k in zip(xs, (1, 2, 3, 3, 2, 1)):
        for f in (0, 1):
            dress(m, x, FLOORS[f] + .72, f, k > 1 and m.chance(.85))
        dress(m, x, FLOORS[2] + .72, 2), dress(m, x, FLOORS[3] + .72, 3), dress(m, x, FLOORS[4] + .72, 4, 2 * (k == 2))


def end(m, long, s):
    """The short ends of the house, seven bays: a stack of balconies in the middle, and a dish on a bracket wherever a newspaper has had a room."""
    xs, units = (np.arange(7) + .5) * long / 7, []
    rest = np.delete(xs, 3)
    units += [(x, WALK + .5, sash(m, 1.5, 2.3)) for x in rest] + [(xs[3], WALK - .28, tall(1.9, 3.2, "lobby"))]
    units += rows(xs[3:4], range(5), .04, lambda: tall(1.3, 2.3)) + rows(rest, range(5), .72, lambda: sash(m)) + rows(xs, (5,), .55, lambda: sash(m, 1., 1.5))
    holes = wall(m, long, BASE, EAVE, units, ROSE, .35)
    side_dress(m, rest)
    for f in (0, 2, 4):
        balcony(m, xs[3] - 1.2, xs[3] + 1.2, FLOORS[f], .95)
    for f in (1, 3):
        guard(m, xs[3], FLOORS[f] + .04, 1.35)
    sills(m, xs, FLOORS[5] + .55, 1.), sills(m, rest, WALK + .5, 1.5)
    awning(m, xs[3], WALK + 3.05, 2.6, 1.3, .95), lamps.coach_lantern(m, xs[3] + 1.5, 0, WALK + 1.9, .5, "black", plain=True)
    ledge(m, 0, long, DECK - .18, .26, .12), ledge(m, 0, long, FLOORS[5] - .24, .26, .14)
    two_ends(m, long, BASE + .9, FLOORS[5] - .26)
    band(m, "streaks", 0, long, FLOORS[5] - .26, 2.4, .6, holes=holes), foot(m, long, holes), eaves(m, 0, long, EAVE, holes), wash(m, long, holes)
    dish(m, xs[1] + 1.15, FLOORS[3] + 1.1), dish(m, xs[4] + 1.15, FLOORS[4] + 1.1)
    stain(m, "rustrun", xs[1] + 1.1, FLOORS[3] + .9, .4, 2., .6)
