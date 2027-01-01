"""The workers' flats on posts: twelve front doors on two open galleries, and the cars of those who live there underneath.

One building in two forms. The mint one (raised_flats_02) is lived in; the pink one (raised_flats_raid_01) is where the raid happens, and there one goes up
both stairs, along the lower gallery and into the two flats in the middle that somebody knocked into one. Its rooms are in neighbours_raid.py, everything that
stands about on the galleries in neighbours_flats_life.py. As in the stand-in the lower floor lies at 3.7 and the upper at 7.5, the walls run from y = -7 to 5.3,
and a stair comes down at x = -17. The stand-in forgot how one gets to the upper floor: here a steel stair goes up the right end of the building.
"""
import math

import numpy as np

from parts import fittings, lamps, roofs, rooftop, signs_more, wear, windows
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, floor, rod

from . import neighbours_flats_life as life
from . import neighbours_raid as raid
from .neighbours import Look, cast_stair, concrete_posts, drains, pipe_rail, wall, yard

LONG, BACK, FRONT, EDGE = 18., -7., 5.3, 7.          # half its length, its back wall, its front wall, the edge of the galleries
DECKS, HEADS = (3.7, 7.5), (7.3, 11.)          # the two floors, and where the walls above each of them end
PILLARS = [-17.88 + 5.96 * i for i in range(7)]


class Flats:
    """How the building is dressed in one of its forms."""

    def __init__(self, look, band, rail, post, roof, doors, name, raided=False):
        self.look, self.band, self.rail, self.post, self.roof, self.doors, self.name, self.raided = look, band, rail, post, roof, doors, name, raided


@model("cayo_ls_raised_flats_{:02d}", (2,), dirt=1.)
def mint_flats(m, n):
    """Mint, with white pipes along the galleries and a coral laundry underneath: twelve doors, and behind each somebody who cooks, mends nets or cleans rooms."""
    look = Look("#a9cdbd", "#f0ece0", "stucco", .55, corner=0)
    block = Flats(look, "#d9765c", lambda m, a, b: pipe_rail(m, a, b, "#f0ece0", 1., 1.49, 4, .02), "#f0ece0",
                  roofs.Style("crimp", tint="#c9cdc6", trim="#f0ece0", under="#dfe3da", age=.6, plain=True), ("#d9765c", "#2f7f86", "#e0b32f", "#f0ece0", "#3f5f8a", "#d9765c"), "CONCH COURT")
    building(m, block), laundry(m), life.mint(m)


@model("cayo_ls_raised_flats_raid_{:02d}", (1,), dirt=1.5)
def pink_flats(m, n):
    """Pink once. Half the tenants have gone since the two flats in the middle changed hands, and the ones who stayed look the other way."""
    look = Look("#dba79a", "#e9dfcb", "stucco", 1., corner=0)
    block = Flats(look, "#8f4a3f", lambda m, a, b: bar_rail(m, a, b, "#5f7f7c"), "#5f7f7c",
                  roofs.Style("corrugated", tint="#a8765f", trim="#e9dfcb", under="#cfc3ad", age=1., how=dict(plain=True), plain=True), ("#5f7f7c", "#8a6a4a", "#5f7f7c", "#b9a98a", "#5f7f7c", "#6f4a40"), "PELICAN COURT", True)
    building(m, block), raid.rooms(m), life.pink(m)


def building(m, block):
    """All that both forms have."""
    concrete_posts(m, (-6.6, 0, 6.6), [-17.6 + 5.867 * i for i in range(7)], top=3.05, wide=.46, tint="#cdc8ba")
    slabs(m, block), fronts(m, block), backs(m, block), ends(m, block), roof(m, block), galleries(m, block), stairs(m, block), parking(m)


# slabs and walls ----------------------------------------------------------------------------------------------

def slabs(m, block):
    """The deck on its beams, and the gallery of the upper floor; a belt of paint along their edges, and rust under it where the iron shows."""
    for y in (-6.6, 0, 6.6):
        box(m, "concrete", (-LONG, y - .2, 3.0), (LONG, y + .2, 3.42), bevel=.02, cut=2., hide="t", tint="#cdc8ba")
    for i in range(7):
        x = -17.6 + 5.867 * i
        for a, b in ((-6.4, -.2), (.2, 6.4)):
            box(m, "concrete", (x - .17, a, 3.1), (x + .17, b, 3.42), bevel=.015, cut=2., hide="tfk", tint="#cdc8ba")
    box(m, "concrete", (-LONG + .015, BACK + .015, 3.4), (LONG - .015, EDGE, 3.7), bevel=.012, cut=1.3, tint="#c3beb0"), box(m, "concrete", (-LONG, FRONT - .1, 7.3), (LONG, EDGE, 7.5), bevel=.012, cut=1.3, hide="k", tint="#d5d0c2")
    for z, high in ((3.4, .3), (7.3, .2)):
        for a, b in (((LONG, EDGE), (-LONG, EDGE)), ((-LONG, EDGE), (-LONG, FRONT)), ((LONG, FRONT), (LONG, EDGE))):
            with m.along(a, b):
                long = math.dist(a, b)
                box(m, "stucco", (-.01, -.012, z + .03), (long + .01, 0, z + high - .03), bevel=.003, cut=2., tint=block.band)
                for x in np.arange(1.2, long, 4.4):
                    wear.stain(m, "rustrun", x + m.rnd(-.8, .8), z + high - .03, m.rnd(.4, .9), high - .02, .8, y=-.014)


def unit(m, block, k, storey):
    """A flat's door and window as things in the front wall: the door at 2.3 from the left end of its bay as one looks at it, the window at .3 past it."""
    x, tint = -16.3 + 6 * k, block.doors[(k + 2 * storey) % 6]
    style = ("panel", "flush", "panel", "louvre", "panel", "flush")[(k * 5 + storey) % 6]
    glass = Window(1.6, 1.2, ("jalousie", "slider", "jalousie")[(k + storey) % 3], panes=(2, 1), trim=block.look.trim, sash="#d9d6ca", case="band", wide=.08, plain=(k + storey) % 2 == 1, age=.7, extra=life.in_window(block.raided, storey, k))
    return [(LONG - x, 0, Door(.95, 2.05, style, tint, trim=block.look.trim, case="band", wide=.08, step=False, plain=True, age=.7)), (LONG - x - 2., .9, glass)]


def fronts(m, block):
    """The two long walls on the galleries. In the raided form the two middle flats below are one: a door that is hung by the game and two windows one sees through."""
    for storey, (z, head) in enumerate(zip(DECKS, HEADS)):
        bays = [k for k in range(6) if not (block.raided and storey == 0 and k in (2, 3))]
        things = [t for k in reversed(bays) for t in unit(m, block, k, storey)]
        if len(bays) < 6:
            things += raid.openings(block.look.trim)
        wall(m, (LONG, FRONT), (-LONG, FRONT), block.look, things, z=z, low=z, high=head, more=lambda m, long, storey=storey, bays=bays: doorbells(m, block, storey, bays))


def doorbells(m, block, storey, bays):
    """A number and a lamp by every door, a belt of paint along the foot."""
    z = DECKS[storey]
    for k in bays:
        x = LONG + 16.3 - 6 * k
        fittings.house_number(m, x + .78, 0, z + 1.62, f"{storey + 1}0{k + 1}", .13, tint="#3a3a38", kind="bare")
        lamps.bulkhead(m, x + .78, 0, z + 2.05, cage=False, plain=True, age=.5, lights=(k + storey) % 2 == 0)
    free = [(LONG + 15.78 - 6 * k, LONG + 16.82 - 6 * k) for k in reversed(bays)] + ([(LONG - .62, LONG + .62)] if len(bays) < 6 else [])
    for a, b in wear.free(0, 2 * LONG, sorted(free)):
        box(m, "stucco", (a, -.008, z), (b, 0, z + .32), bevel=.002, cut=2., hide="f", tint=block.band)


def backs(m, block):
    """The long wall at the back: twelve windows on each floor, coolers in some, all the pipes, a cable for every flat."""
    for storey, (z, head) in enumerate(zip((3.7, 7.5), (7.5, 11.))):
        mine = block.raided and storey == 0
        things = [back_window(block, i, storey) for i in range(12) if not (mine and 3 < i < 8)]
        wall(m, (-LONG, BACK), (LONG, BACK), block.look, things + (raid.back_openings(block.look.trim) if mine else []), z=z, low=z - .05 * (storey == 0), high=head)
    with m.along((-LONG, BACK), (LONG, BACK)):
        life.behind(m, block)


def back_window(block, i, storey):
    """One of the windows at the back, as a thing in that wall; some have a cooler."""
    if i % 2 != (i // 2 + storey) % 2:          # every flat has a bedroom and a bathroom there, and not all the same way round
        return 1.5 + 3 * i, 1.45, Window(.6, .62, "jalousie", trim=block.look.trim, sash="#d9d6ca", case="band", wide=.07, room="dark", plain=True, age=.9)
    extra = windows.cooler if (i * 7 + storey * 3) % 5 < 3 else None
    return 1.5 + 3 * i, .9, Window(1.3, 1.2, "slider" if i % 3 else "jalousie", panes=(1, 2) if i % 3 == 2 else (1, 1), trim=block.look.trim, sash="#d9d6ca", case="band", wide=.07, plain=True, age=.7, extra=extra)


def ends(m, block):
    """The two blank ends: on the left the name of the place, as large as it will go."""
    for a, b, more in (((-LONG, FRONT), (-LONG, BACK), lambda m, long: named(m, block, long)), ((LONG, BACK), (LONG, FRONT), None)):
        wall(m, a, b, block.look, [(3.2, 4.8, Window(.8, .8, "jalousie", trim=block.look.trim, sash="#d9d6ca", case="band", wide=.07, plain=True))] if more is None else [], z=DECKS[0], low=3.65, high=11., more=more)
        with m.along(a, b):
            box(m, "stucco", (0, -.012, 7.3), (math.dist(a, b), 0, 7.5), bevel=.003, cut=2., hide="f", tint=block.band)


def named(m, block, long):
    """The name painted on the end wall, with one of our own birds or shells under it."""
    one, two = block.name.split()
    signs_more.painted(m, one, long / 2, 9.7, .85, "motel", block.band, fit=7., left=.85 if block.raided else .95)
    signs_more.painted(m, two, long / 2, 8.2, .6, "motel", block.band, fit=4.6, left=.84 if block.raided else .95)
    signs_more.mural(m, "pelican" if block.raided else "turtle", long / 2, 5.45, 2.9, left=.86 if block.raided else .92)


def roof(m, block):
    """A hipped roof over everything, galleries too, and what stands on it."""
    with m.at(0, 0):
        slopes = roofs.hip(m, 2 * LONG, 2 * EDGE, 11., 1.9, block.roof, over=.7)
    floor(m, "paint", [(-LONG, FRONT - .05), (LONG, FRONT - .05), (LONG, EDGE - .03), (-LONG, EDGE - .03)], 10.985, flip=True, cut=3., tint="#e6e2d4")
    for k, (s, x, back, what) in enumerate(((0, -11., 2., "vent"), (0, -2., 3.2, "turbine"), (0, 8., 2.2, "vent"), (2, -9., 2.4, "vent"), (2, 3., 3., "turbine"), (2, 11., 2.2, "vent"), (0, 12.5, 3.4, "dish"), (0, -6., 4., "dish"))):
        rooftop.stand(m, slopes[s], what, x, back, on=block.roof.finish)


# galleries and stairs -----------------------------------------------------------------------------------------

def galleries(m, block):
    """Posts and rails on both floors, open where a stair arrives."""
    line = 6.92
    for storey, (z, head) in enumerate(((3.7, 7.3), (7.5, 11.))):
        for x in PILLARS:
            box(m, "steel", (x - .05, 6.81, z), (x + .05, 6.91, head), bevel=.006, cut=2., hide="tb", tint=block.post), box(m, "steel", (x - .1, 6.76, z), (x + .1, 6.96, z + .014), bevel=0, hide="b", tint=block.post)
        gaps = [(-17.78, -16.24)] + [(16.24, 17.78)] * block.raided if storey == 0 else []
        for a, b in wear.free(-LONG + .06, LONG - .06, gaps):
            if b - a > .2:
                block.rail(m, (a, line, z), (b, line, z))
        for x in (-LONG + .06, LONG - .06):
            if not (storey and x > 0):          # there the stair from the yard comes up
                block.rail(m, (x, FRONT + .06, z), (x, line, z))
        wear_of_feet(m, z)


def wear_of_feet(m, z):
    """A path worn along the gallery, and water that stands by the rail."""
    for x in np.arange(-16., 17., 4.):
        wear.stain(m, "blot", x + m.rnd(-1, 1), 6.5, m.rnd(1., 2.), m.rnd(.4, .7), .5, y=z + .002, flat=True)


def bar_rail(m, a, b, tint):
    """A rail of square bars, one of them in twenty bent or gone."""
    a, b = np.array(a, float), np.array(b, float)
    for z in (.1, 1.):
        beam(m, "steel", a + (0, 0, z), b + (0, 0, z), .035, .035, bevel=0, cut=3., tint=tint)
    n = max(2, round(math.dist(a, b) / .15))
    for k in range(n + 1):
        if k % 10 and m.chance(.96):
            p = a + (b - a) * k / n
            beam(m, "steel", p + (0, 0, .1), p + (0, 0, 1.), .016, .016, up=(0, 1, 0), bevel=0, cut=9., end="none", tint=tint)
    for k in range(0, n + 1, 10):
        p = a + (b - a) * k / n
        beam(m, "steel", p, p + (0, 0, 1.02), .039, .039, up=(0, 1, 0), bevel=0, cut=3., tint=tint)          # a hair stouter than the rails, whose faces it would share


def stairs(m, block):
    """Down to the street from the lower gallery, and the steel stair up the right end to the upper one."""
    for x, wide in ((-17., 1.5), (17., 1.5)) if block.raided else ((-17., 1.4),):
        cast_stair(m, x, EDGE, 3.7, wide, tint=block.post, steel=block.post), box(m, "concrete", (x - .9, 10.5, -.3), (x + .9, 11.3, .03), bevel=.01, hide="b", tint="#b9b5a9")
    with m.at(18.55, 5.9, 0, turn=180):
        with m.at(0, 0, 3.75):
            cast_stair(m, 0, 0, 3.75, .95, rails=(-1, 1), tint=block.post, steel=block.post, low=0.)
        box(m, "concrete", (-.45, 3.7, 3.6), (.45, 4.8, 3.765), bevel=.01, tint="#c9c5ba")
        cast_stair(m, 0, 4.75, 3.75, .95, rails=(-1, 1), tint=block.post, steel=block.post)
        for x in (-.46, .46):
            for y in (3.8, 4.7):
                rod(m, "steel", (x, y, -.2), (x, y, 3.6), .05, 8, tint=block.post)
            pipe_rail(m, (x, 3.78, 3.76), (x, 4.75, 3.76), block.post, .9)
    box(m, "concrete", (17.99, 5.86, 7.3), (19.08, EDGE - .005, 7.498), bevel=.01, tint="#c9c5ba")
    for a, b, r in (((19.02, 5.9), (19.02, 6.95), .022), ((19.02, 6.95), (18.02, 6.95), .0235)):          # both have a post at the corner, one inside the other
        pipe_rail(m, (*a, 7.5), (*b, 7.5), block.post, .95, r=r)
    rod(m, "steel", (19.0, 6.9, -.2), (19.0, 6.9, 7.3), .05, 8, cut=2.5, tint=block.post), box(m, "concrete", (18.85, 6.75, -.2), (19.15, 7.05, .06), bevel=.01, hide="b", tint="#b9b5a9")
    beam(m, "steel", (18.0, 6.88, 7.24), (19.05, 6.88, 7.24), .06, .1, bevel=0, tint=block.post)


def parking(m):
    """Tar that frays into the sand, lines, a number before every place, a stop for the wheels, oil."""
    yard(m, "concrete", -18.9, -7.9, 19.6, 8.3, "#77746d", step=1.9, ragged=.7)
    for bay in range(6):
        x = -17.6 + 5.867 * bay
        for y in (3.4, -3.3):
            s = 1 if y > 0 else -1
            m.quads("paint", [[(x + dx - .05, y - 2.2, .044), (x + dx + .05, y - 2.2, .044), (x + dx + .05, y + 2.2, .044), (x + dx - .05, y + 2.2, .044)] for dx in (.32, 2.93, 5.55)], tint="#dedacd")
            for n in (0, 1) if bay < 5 or y > 0 else ():
                wear.stain(m, "blot", x + 1.6 + 2.65 * n + m.rnd(-.3, .3), y - .7 * s, m.rnd(.5, 1.), m.rnd(.5, .9), .8, y=.042 + .002 * n, flat=True)
                box(m, "concrete", (x + .9 + 2.65 * n, .75 * s - .08, 0), (x + 2.3 + 2.65 * n, .75 * s + .08, .14), bevel=.02, cut=2., hide="b", tint="#d8d3c4")
    for x in (-8.8, 8.8):
        lamps.tube_light(m, x, 2.2, 3.4, 1.2, plain=True)
    drains(m, [(-17.2, .35, .06), (-5.5, -6.2, .06), (.4, -6.2, .06), (6.2, -6.2, .06), (12.1, -6.2, .06)], top=3.4)


# the laundry --------------------------------------------------------------------------------------------------

def laundry(m):
    """Coral, under the right end: an opening to the front, three machines, one of which works, a table to fold on."""
    look, x0, x1, y0, y1 = Look("#d9765c", "#f0ece0", "block", .7, .4, corner=0), 14., 17.35, -6., 4.3
    wall(m, (x1, y1), (x0, y1), look, [], z=0, low=2.45, high=3.4, more=lambda m, long: signs_more.painted(m, "LAUNDRY", long / 2, 2.75, .36, "motel", "#f0ece0", left=.95))
    for a, b in ((0, .45), (2.9, 3.35)):
        wall(m, (x1 - a, y1), (x1 - b, y1), look, [], z=0, low=-.3, high=2.45)
    for x in (x0 + .445, x1 - .445):          # the sides of the opening, and what carries the wall over it
        box(m, "block", (x - .005, y1 - .15, -.3), (x + .005, y1 - .001, 2.45), bevel=0, hide="bt", tint="#d9765c")
    box(m, "concrete", (x0 + .44, y1 - .15, 2.44), (x1 - .44, y1 - .001, 2.46), bevel=0, tint="#c9c5ba")
    for a, b in (((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        wall(m, a, b, look, [(5., 1.4, Window(1., .7, "jalousie", trim="#f0ece0", case="band", plain=True))] if a[0] == b[0] else [], z=0, low=-.3, high=3.4)
    life.machines(m, x0 + .14, x1 - .14, y1 - .14)
