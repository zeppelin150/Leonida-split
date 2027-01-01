"""What twelve households put on two galleries, under the building and on its back wall. See neighbours_flats.py.

A gallery is 1.6 m deep: things stand against the wall (y about 5.5) or hang on the rail (y = 6.92), and in the pink form nothing stands in the way of the men who
run along the lower one at y = 6.1.
"""
import numpy as np

from parts import animals, cloth, fittings, furniture_light, gardens, household, household_more, lamps, props, rooftop, signs_more, street, wheels, windows
from parts.signs import lettered
from parts.site import boarded_up
from shop import letters as writing
from shop.letters import lay
from shop.solids import box, floor, panel, rod

LOW, HIGH, WALL, RAIL = 3.7, 7.5, 5.3, 6.92


def in_window(raided, storey, k):
    """What is in a front window: a cooler, plywood, bars, or nothing."""
    if raided and (storey, k) in ((0, 1), (1, 3)):
        return lambda m, u: boarded_up(m, 0, 0, u.w, u.h, -.05, kind="ply" if storey else "planks")
    if (k + 2 * storey) % 4 == 1:
        return windows.cooler
    return windows.bars("#5f7f7c" if raided else "#f0ece0") if raided and storey == 0 or (k + storey) % 5 == 4 else None


def door(k):
    """Where the door of flat k is along the gallery; its window is two metres further right."""
    return -16.3 + 6 * k


def along_wall(m, items, near=.3):
    """Furnishes a gallery: items are (x, z, what draws it there); each stands with its back to the wall, those of the lower gallery `near` from it."""
    for x, z, draw in items:
        with m.at(x, WALL + (near if z == LOW else .3), z):
            draw(m)


def chair(tint, kind="garden", turn=0):
    return lambda m: furniture_light.chair(m, 0, .05, 0, turn, tint, kind)


def plant(name):
    return lambda m: gardens.potted(m, name, plain=True)


def thing(name, turn=0, **look):
    return lambda m: props.prop(m, name, 0, 0, 0, turn, light=True, **look)


def bike(tint, **look):
    return lambda m: wheels.bicycle(m, 0, .02, 0, 3, tint, plain=True, lean=9., **look)


def mint(m):
    """Everybody is at home."""
    mats = ("#b5623f", "#3f6f78", "#a8a294", "#8a6a4a")
    for k in range(6):
        for z in (LOW, HIGH):
            household.door_mat(m, door(k), WALL + .32, z, tint=mats[(k + int(z)) % 4])
    along_wall(m, [
        (-15.0, LOW, chair("#d9765c")), (-13.5, LOW, plant("areca")), (-9.2, LOW, bike("#2f7f86")), (-7.3, LOW, plant("geranium")), (-3.1, LOW, chair("#f0ece0", "slats", 20)), (-2.2, LOW, thing("crate_plastic", 10)),
        (-1.2, LOW, chair("#e0b32f", "slats", -18)), (1., LOW, plant("aloe")), (3.2, LOW, lambda m: household.coolbox(m, 0, 0, 0, 8, "#3f5f8a")), (4.2, LOW, chair("#3f5f8a", "folding")), (9.2, LOW, plant("hibiscus")), (10.6, LOW, thing("gnome")),
        (12.5, LOW, lambda m: household.broom(m, 0, -.02, 0, 0, 10)), (15.2, LOW, bike("#d9765c", size=.72)), (17.2, LOW, plant("croton")),
        (-17.3, HIGH, plant("croton")), (-14.4, HIGH, lambda m: furniture_light.bench(m, 0, .05, 0, 1.4, 0, "#8a6a4a")), (-9., HIGH, plant("geranium")), (-8.3, HIGH, plant("aloe")), (-7.5, HIGH, plant("geranium")), (-3.4, HIGH, chair("#d9765c", "folding", 15)),
        (-2., HIGH, lambda m: household_more.washer(m, 0, .05, 0, 180, rust=.4)), (3., HIGH, thing("drum_plastic")), (4.4, HIGH, bike("#e0b32f", basket="wicker")), (8.8, HIGH, lambda m: furniture_light.round_table(m, 0, .1, 0, .3, .6, "#f0ece0", things=2)),
        (9.6, HIGH, chair("#2f7f86", "garden", -20)), (14.6, HIGH, thing("binbag")), (16.2, HIGH, plant("areca"))])
    cloth.washing(m, (-11.7, 6.72, HIGH + 2.05), (-6.1, 6.72, HIGH + 2.05), what=("sheet", "shirt", "towel", "trousers", "shirt", "dress"), full=.9)
    cloth.washing(m, (.2, 6.72, LOW + 2.1), (5.7, 6.72, LOW + 2.1), what=("shirt", "towel", "shorts", "sheet", "shirt"), full=.85)
    for x, z in ((-4.5, HIGH), (7.5, LOW), (13.3, HIGH)):
        over_rail(m, x, z, m.pick(("#d9765c", "#e0b32f", "#3f5f8a")))
    animals.cat(m, -13.9, 6.3, LOW, 30, "sitting", "ginger")
    letterboxes(m, 14.9, 7.2, "#2f7f86"), signs_on_posts(m, "CONCH COURT", "#d9765c"), bins(m)
    for k, (x, y) in enumerate(((13.0, -5.8), (13.0, -5.1))):
        wheels.bicycle(m, x - .4, y, 0, 4, ("#3f5f8a", "#8fbf3f")[k], plain=True)
    furniture_light.table(m, 12.9, 3.9, 0, 1.4, .7, .72, 90, "#d8d3c4"), props.prop(m, "crate_plastic", 12.8, 2.5, 0, 20, light=True)


def over_rail(m, x, z, tint):
    """A rug that hangs over the rail to air."""
    rows = [[(x + u, RAIL + y, z + h) for u in np.linspace(-.5, .5, 5)] for y, h in ((-.06, .45), (-.045, .75), (-.02, 1.015), (.02, 1.02), (.05, .8), (.055, .2))]
    cloth.sheet(m, [r[::-1] for r in rows][::-1], "plain", tint, "#f0ece0", "ends")


def pink(m):
    """Few are at home: what stands on the lower gallery stands close to the wall, and most of it was left there."""
    for k in (0, 1, 2, 4, 5):
        household.door_mat(m, door(k), WALL + .3, HIGH, d=.4)
    along_wall(m, [
        (-14.7, LOW, thing("crate_plastic", 90)), (-9.1, LOW, thing("binbag", 30)), (-8.6, LOW, thing("binbag", 80)), (-7.7, LOW, thing("crate_plastic", 6)), (-1.4, LOW, thing("bucket")), (5.3, LOW, thing("crate_plastic", 3)), (14.5, HIGH, thing("drum_rust")), (-5.2, HIGH, chair("#b9a98a", "slats", 0)),
        (9.3, LOW, plant("aloe")), (14.9, LOW, thing("binbag", 10)),
        (-17.3, HIGH, plant("areca")), (-14.3, HIGH, chair("#5f7f7c", "folding")), (-9., HIGH, bike("#8a4a3f", rust=.9)), (-3.3, HIGH, lambda m: household_more.fridge(m, 0, .1, 0, 0, "cream", notes=0, rust=.8)), (-2.3, HIGH, thing("tv", 20)),
        (3., HIGH, lambda m: furniture_light.sofa(m, 0, .12, 0, 1.9, 0, "#7a6f5a", "bare", deep=.7)), (8.9, HIGH, plant("croton")), (9.8, HIGH, chair("#e0b32f", "garden")), (15.4, HIGH, thing("crate_plastic", 5))], .22)
    cloth.washing(m, (6.2, 6.72, HIGH + 2.05), (11.7, 6.72, HIGH + 2.05), what=("shirt", "towel", "trousers", "shirt"), full=.7)
    over_rail(m, -11., HIGH, "#8f4a3f"), fan_light(m), sprayed(m)
    letterboxes(m, -14.6, 7.2, "#8a8478", torn=True), signs_on_posts(m, "PELICAN COURT", "#8f4a3f"), bins(m, "#4c5358")
    props.pile(m, ("tyre", "crate_wood", "drum_plastic", "carton", "tub"), 15.6, -4.2, 0, 1.8, light=True), household_more.wreckage(m, 15.2, .8, 0, 30, 1.8, 10, ("#dba79a", "white", None), 1)


def fan_light(m):
    """Under the upper gallery by the door of the raid: a tube that flickers."""
    lamps.tube_light(m, 0, 6.2, 7.29, 1.2, plain=True)


def sprayed(m):
    """Words on the ground floor's beams and on the wall: nobody here calls the police."""
    for x, z, text, wide, tint in ((6.7, LOW + 1.5, "NO", .8, "#2b2a28"), (-5.6, LOW + 1.95, "RATS", .9, "#a5302a")):
        with m.along((x + .7, WALL), (x - .7, WALL)), m.at(.7, -.006, z):
            writing.flat(m, "paint", [(tint, lay(text, "marker", fit=(wide, .4), fine=.05))], y=0.)


def letterboxes(m, x, y, tint, torn=False):
    """Twelve small doors in a steel case on two legs, a number on each; in the pink house some hang open and one has gone."""
    with m.at(x, y):
        for s in (-.5, .5):
            box(m, "steel", (s - .03, -.03, -.2), (s + .03, .03, .95), bevel=.003, tint=tint)
        box(m, "steel", (-.62, -.17, .9), (.62, .16, 1.72), bevel=.008, tint=tint), box(m, "steel", (-.67, -.2, 1.72), (.67, .23, 1.75), bevel=.005, tint=tint)
        for k in range(12):
            a, z = -.6 + .2 * (k % 6), .95 + .38 * (1 - k // 6)
            with m.at(a + .01, .165, z, turn=m.rnd(20, 70) if torn and k % 5 == 2 else 0):
                box(m, "steel", (0, 0, 0), (.18, .012, .34), bevel=.002, tint="#c9c9c2"), box(m, "dark", (.03, .0125, .25), (.15, .014, .27), bevel=0), box(m, "brass", (.145, .012, .15), (.16, .018, .18), bevel=0)
        if torn:
            m.quads("paint", [[(-.2, .5, .042), (.0, .45, .042), (.05, .73, .042), (-.15, .78, .042)], [(.3, .3, .042), (.5, .35, .042), (.45, .6, .042), (.26, .56, .042)]], tint="#e6e2d6")


def signs_on_posts(m, name, tint):
    """The name on the edge of the deck over the way in, and who may park."""
    with m.at(-9., 7.02, 3.55):
        with m.along((2.6, 0), (-2.6, 0)), m.at(2.6):
            lettered(m, ((name, "motel", "#f0ece0", 0, 0, 4.2, .42),), 4.8, .62, tint=tint, rim="#f0ece0", thick=.05, back=True)
    for x in (-17.6 + 5.867 * 1, -17.6 + 5.867 * 4):
        with m.along((x + .3, 6.83), (x - .3, 6.83)):
            signs_more.notice(m, "no_parking", .3, 1.9, .3, hold="plate", y=-.004)


def bins(m, tint="#3b5a46"):
    """A row of bins by the lane."""
    for k in range(4):
        street.wheelie_bin(m, 12.45 + .02 * (k % 2), .9 - .72 * k if k < 2 else -2.9 - .72 * (k - 2), 0, 90 + m.rnd(-8, 8), tint if k % 3 else "#2f5b94", ajar=(4, 30, 4, 12)[k])


def behind(m, block):
    """The back wall: twelve meters in two rows, pipes and cables, coolers, dishes, and the long rust under all of it."""
    for k in range(4):
        x = (5.9, 11.9, 24.1, 30.1)[k]
        for z in (4.4, 8.2):
            rod(m, "plastic", (x, -.07, 3.3), (x, -.07, z + 2.2), .045, 7, cut=2.5, tint="#cfcabd")
    for k in range(3):
        fittings.meter(m, 17.4 + .6 * k, 0, 4.75, top=7.2, foot=3.6, plain=True, head=False)
    for x, z in ((2.9, 7.75), (14.9, 7.75), (20.9, 7.75), (27., 4.0), (33., 7.75)):
        if not (block.raided and abs(x - 18) < 6 and z < 7):
            with m.at(x):
                rooftop.split(m, 0, z, drop=.5)
    for x, z in ((8.9, 9.9), (26.9, 9.7), (32.9, 6.3)):
        with m.at(x, -.02, z):
            rooftop.dish(m, .34, wall=True)
    rooftop.runs(m, ((1.2, 0, 3.8), (1.2, 0, 10.6), (34.8, 0, 10.6)), 2)


def machines(m, x0, x1, y):
    """Inside the laundry, as one sees it from the yard: white tiles, three machines, a tube of light, a table, a notice nobody reads."""
    y0, top = y - 3.2, 2.95
    for a, b in (((x0, y), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y))):
        with m.along(b, a):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            panel(m, "stucco", [(0, 1.5), (long, 1.5), (long, top), (0, top)], tint="#e9e4d4"), panel(m, "gloss", [(0, 0), (long, 0), (long, 1.5), (0, 1.5)], tint="#dfe6e0")
    floor(m, "concrete", [(x0, y0), (x1, y0), (x1, y + .2), (x0, y + .2)], .04, tint="#b9b5a9"), floor(m, "stucco", [(x0, y0), (x1, y0), (x1, y + .1), (x0, y + .1)], top, flip=True, tint="#e9e4d4")
    for k in range(3):
        household_more.washer(m, x0 + .6 + .8 * k, y0 + .45, .04, 0, kind="front" if k else "top", rust=.3)
    furniture_light.table(m, x1 - .45, y - 1.1, .04, 1.7, .7, .86, 90, "#f0ece0"), household.folded(m, x1 - .45, y - .7, .9, 90, 3), props.prop(m, "crate_plastic", x0 + .45, y - .9, .04, 84, tint="#3f5f8a", light=True)
    lamps.tube_light(m, (x0 + x1) / 2, y - 1.5, top, 1.2, plain=True)
