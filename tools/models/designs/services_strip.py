"""The three roadside strips of shops: where their walls and doors stand, as in strip_shops of kit_services.py, and what all three share.

Walls stand from y = -5.4 to 5.4, the walk in front of them is .12 high and reaches y = 7.6, and the doors of the four shops lie in the middle of four equal
bays. 01 is of the sixties: a folded roof over the walk, breeze blocks, a satellite of steel. 02 is of the eighties: pink arches, clay tiles, glass blocks. 03 is four
old wooden fronts under one tin porch, with a fishing float as big as a car. Their fronts are in files of their own, their backs here.
"""
import numpy as np

from parts import fittings, gardens, household, household_more, machines, props, rooftop, signs_more, steel_more, street, wear, yard_more
from parts.lamps import bulkhead
from parts.shopfront import front
from parts.walls import render, reveals
from shop.solids import beam, box, rod

from .services_bits import carton, hamper, shell

HALF, WALL, EDGE, WALK = 12.5, 5.4, 7.6, .12
BAY = 2 * HALF / 4
SHOPS = [BAY * (k + .5) for k in range(4)]          # their middles along the front wall, left to right as the street sees them
WIDE, TALL = 5.5, 2.55                              # a shop front
AWAY, ASIDE = 3.45, 2.5                             # how far a back door moves to lie at the other end of its bay, and how far the rest makes room


def along_front(m):
    return m.along((HALF, WALL), (-HALF, WALL))


def along_back(m):
    return m.along((-HALF, -WALL), (HALF, -WALL))


def sides(m):
    """The frames of both end walls, with which one it is: 1 at the left as the street sees it, -1 at the right."""
    for s, a, b in ((1, (HALF, -WALL), (HALF, WALL)), (-1, (-HALF, WALL), (-HALF, -WALL))):
        with m.along(a, b):
            yield s


def front_wall(m, look, top, stuff="stucco"):
    """The wall the four shop fronts stand in."""
    gap = WIDE / 2 + .004
    holes = [(x - gap, WALK, x + gap, WALK + TALL + .004) for x in SHOPS]
    m.still = True
    render(m, [(0, -.4), (2 * HALF, -.4), (2 * HALF, top), (0, top)], holes, look.wall, stuff, look.age)
    m.still = False
    reveals(m, holes, .14, stuff, look.wall)
    wear.band(m, "splash", 0, 2 * HALF, WALK, .5, .6, 0, holes)


def fronts(m, trades):
    """One shop front for each of four trades: what front() takes, or a function that draws it."""
    for x, trade in zip(SHOPS, trades):
        with m.at(x, 0, WALK):
            if callable(trade):
                trade(m)
            else:
                front(m, WIDE, TALL, **trade), seams(m, WIDE, TALL, trade["trim"], trade.get("double"))


def seams(m, wide, tall, trim, double, transom=.42):
    """Posts behind the joints of a shop front: without them one looks at the backs of the linings between the door and the windows."""
    half = .85 if double else .475
    for x in (-half, half, .008 - wide / 2, wide / 2 - .008) + ((0,) if double else ()):
        slim = .03 if abs(x) < wide / 2 - .1 else .012
        box(m, "gloss", (x - slim, .1, 0), (x + slim, .17, tall), 0, hide="fb", tint=trim)
    lath(m, wide, tall, trim, transom)


def lath(m, wide, tall, trim, transom=.42):
    """A thin strip over the line where the ceiling of a display and the frame of its window share one plane, which would flicker."""
    top = tall - transom - .035
    box(m, "gloss", (-wide / 2 + .07, .012, top - .012), (wide / 2 - .07, .12, top + .002), 0, hide="t", tint=trim)


def launderette(m, trim="white", machine="#f7fbfb"):
    """Plate glass from wall to wall, and behind it two rows of washing machines, one still running, a table to fold on, somebody's basket."""
    with m.at(0, .1, 0):
        shell(m, WIDE / 2, .0, 2.9, TALL, "#f2f3ea", "smooth", "checker", 0)
    glazing(m, trim)
    m.quads("gloss", [[(-WIDE / 2, 2.985, 2.02), (WIDE / 2, 2.985, 2.02), (WIDE / 2, 2.985, 2.3), (-WIDE / 2, 2.985, 2.3)]], tint="#e06a3a")
    for k in range(6):
        x = -2.35 + .74 * k + .95 * (k > 2)
        with m.at(x, 2.6, 0):
            household_more.washer(m, 0, 0, 0, 180, machine, "front", .1, hose=False)
        with m.at(x, 2.68, .93):
            box(m, "enamel", (-.34, -.3, .0), (.34, .3, .96), 0, hide="bf", tint=machine)
            rod(m, "chrome", (0, -.3, .5), (0, -.325, .5), .23, 12, tint="silver"), rod(m, "dark", (0, -.31, .5), (0, -.33, .5), .18, 12, tint="#1b2226")
    box(m, "gloss", (-2.2, 1.0, .8), (-.75, 1.6, .85), 0, tint="#e06a3a")
    for x in (-2.1, -.85):
        beam(m, "chrome", (x, 1.3, 0), (x, 1.3, .8), .05, .4, tint="silver")
    hamper(m, -1.1, 1.3, .85, 20), household.folded(m, -1.75, 1.3, .852, 4, 4)
    for k in range(3):
        props.prop(m, "chair_plastic", 1. + .62 * k, .75, 0, 180, light=True, tint=("coral", "aqua", "yellow")[k])
    fittings.tube_light(m, 0, 1.5, TALL - .02, 2.4, plain=True)


def glazing(m, trim, foot=.34, door=.95):
    """Aluminium and real glass, for a shop one looks deep into: panes each side of a door that stands open."""
    head, half = TALL - .45, door / 2
    bar = lambda a, b, w=.06: beam(m, "steel", (a[0], .07, a[1]), (b[0], .07, b[1]), w, .1, up=(0, -1, 0), tint=trim, cut=3.)
    bar((-WIDE / 2, TALL - .03), (WIDE / 2, TALL - .03)), bar((-WIDE / 2, head), (WIDE / 2, head))
    for s in (-1, 1):
        xs = np.linspace(s * half, s * WIDE / 2, 3)
        for x in xs:
            bar((x - s * .03 * (x == xs[-1]) + s * .03 * (x == xs[0]), 0), (x - s * .03 * (x == xs[-1]) + s * .03 * (x == xs[0]), TALL))
        a, b = sorted((xs[0], xs[-1]))
        box(m, "paint", (a, .03, 0), (b, .11, foot), 0, hide="b", tint="#d9633a")
        bar((a, foot), (b, foot))
        m.quads("glass", [[(a, .07, z0), (b, .07, z0), (b, .07, z1), (a, .07, z1)] for z0, z1 in ((foot, head), (head, TALL))], tint=(.55, .68, .68), fade=.2)
    m.quads("glass", [[(-half, .07, head), (half, .07, head), (half, .07, TALL), (-half, .07, TALL)]], tint=(.55, .68, .68), fade=.2)
    with m.at(-half + .03, .08, .02, turn=-78):          # the leaf, pushed open inwards
        for a, b in (((.03, 0), (.03, head - .05)), ((door - .09, 0), (door - .09, head - .05)), ((0, .08), (door - .06, .08)), ((0, head - .08), (door - .06, head - .08))):
            beam(m, "steel", (a[0], 0, a[1]), (b[0], 0, b[1]), .06, .04, up=(0, -1, 0), tint=trim)
        m.both("glass", np.array([[(.06, 0, .11), (door - .12, 0, .11)], [(.06, 0, head - .11), (door - .12, 0, head - .11)]]), tint=(.55, .68, .68), fade=.2)


# behind the shops ------------------------------------------------------------------------------------------------------

def back_wall(m, look, top, kinds, draw=None, turned=(0, 0, 0, 0)):
    """The back: a steel door for every shop, a small high window or a louvre, meters, and under them what each of the trades puts out. kinds names four of BACKS,
    left to right as one sees them from behind, which is the other way round from the street. draw: what draws its face, if that isn't stucco.
    turned: a 1 for every shop whose door lies at the other end, so that the three strips don't show the same back."""
    doors = [(x - .5, WALK, x + .5, WALK + 2.1) for x in (BAY * k + 1.3 + AWAY * t for k, t in enumerate(turned))]
    panes = [(x, 1.95, x + 1.2, 2.55) for x in (BAY * k + 3.1 - ASIDE * t for k, t in enumerate(turned))]
    m.still = True
    (draw or render)(m, [(0, -.4), (2 * HALF, -.4), (2 * HALF, top), (0, top)], panes[::2], look.back, age=look.age)
    m.still = False
    with m.at(0, -.022 if draw else 0, 0):          # boards stand out from the wall
        reveals(m, panes[::2], .122, "smooth", look.back)
    for k, (kind, t) in enumerate(zip(kinds, turned)):
        back_bay(m, look, k, kind, t, top, draw is None)
    wear.band(m, "streaks", 0, 2 * HALF, top - .1, 1.3, .8, 0, panes), wear.band(m, "splash", 0, 2 * HALF, .03, .7, .9, 0, doors)
    for x in (.3, HALF, 2 * HALF - .3):
        fittings.downpipe(m, x, 0, .05, top - .25, .045, .12, "silver", True)
        wear.stain(m, "blot", min(max(x + .1, .5), 2 * HALF - .5), .9, 1., .9, .7)
    gardens.weeds(m, 2 * HALF, .3, plain=True)


def back_bay(m, look, k, kind, t, top, named):
    """What one shop has behind it: its door at one end, and at the other its window and its rubbish, under its name if the wall can be painted on."""
    with m.at(BAY * k + AWAY * t, 0, 0):
        back_door(m, look, k, top)
    with m.at(BAY * k - ASIDE * t, 0, 0):
        (high_window if k % 2 == 0 else vent_grille)(m)
        if named:
            signs_more.painted(m, look.names[3 - k], 3.9, 1.5, .2, ink=look.ink, fit=(1.7, .2), left=.97)
        BACKS[kind](m)


def back_door(m, look, k, top):
    """A shop's own way out: door, step, meter and lamp."""
    steel_more.steel_door(m, 1.3, WALK, 1., 2.1, tint=look.doors[k], hand=1 if k % 2 else -1, sign=k == 2)
    box(m, "concrete", (.55, -.9, -.3), (2.05, 0, WALK - .01), .015, hide="b", tint="#a8a296")
    fittings.meter(m, 2.45, 0, 1.55, top=top - .2, plain=True, head=False)
    bulkhead(m, 1.3, 0, 2.55, plain=True, tint="silver", lights=k in (0, 2))


def high_window(m):
    """A window too high to climb through, with bars, wired glass painted over from inside."""
    with m.at(3.7, .1, 1.95):
        m.quads("smooth", [[(-.66, 0, -.06), (.66, 0, -.06), (.66, 0, .66), (-.66, 0, .66)]], tint="#7d8d8c")
        for x in (-.6, 0, .6):
            beam(m, "gloss", (x, -.02, 0), (x, -.02, .6), .05, .03, up=(0, -1, 0), tint="chalk")
    for z in (2.05, 2.25, 2.45):
        rod(m, "iron", (3.04, -.03, z), (4.36, -.03, z), .012, 5, tint="charcoal")


def vent_grille(m):
    machines.louvres(m, 3.1, 1.95, 4.3, 2.55, -.104, "silver")
    wear.stain(m, "soot", 3.7, 2.1, 1.5, 1.2, .8, -.001)


def wash(m):
    """Lint and steam: three dryers blow out of the wall, and the pail is under the one that drips."""
    for k in range(3):
        x = 2.95 + .62 * k
        rod(m, "duct", (x, 0, .75), (x, -.16, .75), .09, 10, tint="silver")
        wear.stain(m, "blot", x, .95, .5, .9, .5, tint="#d9d6cc")
    household.pail(m, 3.55, -.3, .0, tint="aqua")
    machines.sack_truck(m, 5.2, -.4, 0, 180, "aqua", load=("#dfe6e2", "#cfd9dd"))


def kitchen(m):
    """Grease, flour and the cook's hour off: a drum for old oil, sacks, a game of dominoes on a crate."""
    with m.at(4.9, -.45, 0):
        yard_more.drum(m, 0, 0, 0, "#3a3f42")
    wear.stain(m, "drip", 4.9, 1.3, .9, 1.3, .9), yard_more.oil(m, 4.8, -.8, .024, .7)
    for x, turn in ((2.95, 8), (3.9, -14)):
        props.prop(m, "crate_plastic", x, -.42, 0, turn, light=True, tint="red")
    props.prop(m, "crate_wood", 3.42, -.5, 0, 3, light=True)
    household.bottles(m, 3.4, -.45, .36, 2, .2, light=True)
    with m.at(3.1, 0, 1.5):
        rooftop.split(m, 2.2, .6, wall=True, drop=.3)
    street.wheelie_bin(m, 5.75, -.42, 0, 180, lid="#8a3a30", ajar=22)


def guarded(m):
    """More locks than the door is worth: a camera each way, a tag or two over the no parking."""
    street.camera(m, .5, 0, 2.9, "box", turn=-50), street.camera(m, 5.6, 0, 2.9, "box", turn=50)
    signs_more.notice(m, "no_parking", 4.9, 1.7, .34), signs_more.notice(m, "tag_b", 3.6, .95, 1.1)
    for k, t in enumerate(("#3a4b59", "#6f2f2a")):
        street.wheelie_bin(m, 3.2 + .72 * k, -.42, 0, 180 + 6 * k, tint=t, ajar=(0, 9)[k])
    rooftop.split(m, 5., .35, wall=False, drop=.6)


def breather(m):
    """Where the girls of the salon sit down: two chairs that do not match, an umbrella, a can full of butts, a pot that gets the rest of the tea."""
    props.prop(m, "chair_plastic", 3.1, -.5, 0, 186, light=True, tint="magenta"), props.prop(m, "stool_white", 3.85, -.5, 0, light=True)
    with m.at(4.5, -.4):
        gardens.potted(m, "geranium", "bucket", plain=True)
    with m.at(5.1, -.4):
        gardens.potted(m, "aloe", plain=True)
    rooftop.split(m, 5.3, 1.75, drop=.5)


def boxes_out(m):
    """Cartons flattened and not, waiting for a Thursday."""
    for x, y, z, w, h in ((2.9, -.55, 0, .6, .45), (3.55, -.5, 0, .5, .38), (2.98, -.52, .455, .45, .3), (4.15, -.55, 0, .7, .5)):
        carton(m, x, y, z, x + w, y + .42, z + h)
    with m.at(5.4, -.24, .5, tip=78):
        household.pallet(m)
    rooftop.split(m, 4.95, 2.0, drop=.4)


def coolers(m):
    """Kegs, crates and the machine that keeps the cold room cold."""
    with m.at(4.9, -.55, .05):
        box(m, "concrete", (-.6, -.5, -.15), (.6, .5, .0), 0, hide="b", tint="#a8a296")
        rooftop.packaged(m, 1.1, .8, .8, on=None)
    for x in (2.95, 3.4):
        household_more.keg(m, x, -.35, 0)
    for k in range(3):
        props.prop(m, "crate_plastic", 3.9, -.4, .28 * k, 4 * k, light=True, tint=("red", "yellow", "red")[k])


BACKS = dict(wash=wash, kitchen=kitchen, guarded=guarded, breather=breather, boxes=boxes_out, coolers=coolers)


# on the roof -----------------------------------------------------------------------------------------------------------

def on_the_roof(m, z, units=((-6.25, -2.2), (5., -2.2)), stacks=((9.6, -3.2, "mushroom"),), vents=6):
    """What stands on a flat roof: two big coolers on their curbs, a kitchen's stack, vents, puddles, a hatch left open."""
    for k, (x, y) in enumerate(units):
        with m.at(x, y, z + .01, turn=180 * (k % 2)):
            rooftop.packaged(m, 2., 1.25, .8, tint=("chalk", "#c9cdc4")[k % 2])
    for x, y, kind in stacks:
        with m.at(x, y, z + .01):
            rooftop.stack(m, kind, .8, on="tar")
    for k in range(vents):
        rod(m, "iron", (x := m.rnd(-11, 11), y := m.rnd(-.2, 3.2), z - .02), (x, y, z + .3), .045, 7, tint="charcoal")
    for x, y, w in ((-1.5, 1.6, 2.6), (8.3, .8, 1.9), (-9.5, 2.4, 1.6)):
        rooftop.puddle(m, x, y, z + .012, w, w * .6)
    with m.at(.9, -3.4, z + .01):
        rooftop.hatch(m, ajar=18)
