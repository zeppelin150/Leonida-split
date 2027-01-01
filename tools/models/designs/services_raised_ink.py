"""Raised shop 02, The Black Heron: a tattoo parlour. Tarred boards, a roof that lifts its chin to the street over a row of high windows, and a heron drawn in neon."""
import numpy as np

from parts import fittings, furniture_light, gardens, props, roofs, rooftop, signs, signs_more, steel_more, trades, walls, wear, wheels, yard_more
from parts.lamps import gas, string_lights
from parts.shopfront import front
from parts.windows import Window
from shop.letters import flat
from shop.order import model
from shop.solids import beam, box, plate, rod

from .services_raised import BACK, EDGE, FLOOR, FRONT, SIDE, base, store
from .services_strip import seams

TAR, CREAM, BLOOD, GREEN = "#2d3a48", "#ece2cb", "#8f2f2b", "#3f7f78"
LOW, HIGH, FOOT = 6.15, 7.25, FLOOR - .05
# the heron, in strokes of neon: x to the right, z up, its feet at 0, 0
HERON = dict(white=[[(.1, 1.62), (.0, 1.78), (-.1, 1.84), (-.24, 1.82), (-.3, 1.72), (-.24, 1.6), (-.06, 1.42), (.02, 1.26), (-.04, 1.1), (-.16, .98), (-.2, .84), (-.1, .7), (.12, .62), (.42, .64), (.8, .78)],
                    [(.8, .78), (.52, .92), (.3, 1.06), (.1, 1.1), (.02, 1.26)], [(.1, .9), (.32, .8), (.56, .8)], [(.06, .78), (.3, .7)]],
             orange=[[(-.28, 1.74), (-.5, 1.7), (-.78, 1.62)], [(-.29, 1.7), (-.5, 1.66), (-.78, 1.62)], [(.06, .62), (.04, .3), (.0, .0), (-.16, -.02)], [(.0, .0), (.14, -.02)], [(.24, .62), (.4, .42), (.16, .3)]],
             pink=[[(-.1, 1.84), (.12, 1.8), (.3, 1.68)], [(-.06, 1.8), (.14, 1.74)]])

BODY = [(-.32, 1.7), (-.26, 1.57), (-.1, 1.42), (-.05, 1.27), (-.1, 1.12), (-.22, .99), (-.26, .82), (-.14, .66), (.12, .56), (.44, .58), (.86, .75), (.84, .82), (.54, .96), (.32, 1.1), (.13, 1.15), (.08, 1.28), (.02, 1.45), (-.05, 1.58), (.1, 1.66),
        (.32, 1.64), (.16, 1.8), (-.08, 1.9), (-.26, 1.87)]
BEAK = [(-.8, 1.61), (-.3, 1.66), (-.27, 1.77)]


@model("cayo_raised_shop_{:02d}", (2,), dirt=1.15)
def ink(m, n):
    """Walk-ins until two in the morning, sailors before noon at their own risk."""
    base(m, "#5b4a3c", "#8a8477", "#3d4a52", "cable")
    street_side(m)
    flanks(m)
    rear(m)
    lid(m)
    heron(m)
    parlour(m)
    below(m)


def boards(m, outline, holes=(), tint=TAR, **how):
    walls.battened(m, outline, holes, tint, .36, .05, **how)


def edges(m, long, left, right):
    """Corner boards."""
    for x, z in ((.06, left), (long - .06, right)):
        box(m, "gloss", (x - .062, -.072, FOOT), (x + .062, .03, z), .006, hide="b", cut=2., tint=BLOOD)


def street_side(m):
    """A red shop front, flash sheets in frames on both sides of it, and five high windows that stay lit."""
    with m.along((SIDE, FRONT), (-SIDE, FRONT)):
        gap, top = 2.304, FLOOR + 2.404
        high = [(x - .8, 6.35, x + .8, 6.95) for x in np.linspace(1.5, 2 * SIDE - 1.5, 5)]
        boards(m, [(0, FOOT), (2 * SIDE, FOOT), (2 * SIDE, HIGH), (0, HIGH)], [(SIDE - gap, FLOOR, SIDE + gap, top), *high], age=.35)
        with m.at(0, -.054, 0):
            walls.reveals(m, [(SIDE - gap, FLOOR - .012, SIDE + gap, top)], .2, "gloss", BLOOD)          # its sill lower than any board of the porch
            for a, b in (((SIDE - gap - .05, FLOOR), (SIDE - gap - .05, top + .1)), ((SIDE + gap + .05, FLOOR), (SIDE + gap + .05, top + .1)), ((SIDE - gap, top + .05), (SIDE + gap, top + .05))):
                beam(m, "gloss", (a[0], -.01, a[1]), (b[0], -.01, b[1]), .1, .03, up=(0, -1, 0), cut=2., tint=BLOOD)
        with m.at(SIDE, 0, FLOOR):
            front(m, 4.6, 2.4, room="barber", trim=BLOOD, riser=.55, base="panel", tint=BLOOD, cards=("open", "poster_music"), transom=.3), seams(m, 4.6, 2.4, BLOOD, False, .3)
            with m.at(1.45, -.02, 1.55):
                signs.neon(m, "TATTOO", .24, "red", z=0, panel=None, lights=True)
        for x0, z0, x1, z1 in high:
            with m.at((x0 + x1) / 2, 0, z0):
                Window(x1 - x0, z1 - z0, "fixed", (3, 1), BLOOD, plain=True, room="glow").draw(m)
        flash(m)
        edges(m, 2 * SIDE, HIGH, HIGH)
        wear.band(m, "streaks", .2, 2 * SIDE - .2, 6.3, .5, .5, -.03)
    with m.along((4.7, EDGE - .05), (-6.4, EDGE - .05)), m.at(4.75, 0, FLOOR + .52):          # the name, along the railing, where the street reads it
        signs.lettered(m, [("THE BLACK HERON", "heavy", CREAM, 0, .09, 5.5, .5), ("tattoos by Dolores & sons", "script", "#e7a14c", 0, -.27, 3.6, .2)], 6.1, .88, tint=BLOOD, rim="#e7a14c", age=.3, back=True)


def flash(m):
    """The sheets that customers choose from: six drawings in frames."""
    for k, (x, z, picture) in enumerate(((.75, 1.75, "anchor"), (1.5, 1.72, "parrot"), (2.3, 1.76, "turtle"), (10.1, 1.74, "marlin"), (10.9, 1.77, "sun"), (11.65, 1.73, "crab"))):
        with m.at(x, -.052, FLOOR + z, lean=m.rnd(-2, 2)):
            box(m, "gloss", (-.29, -.03, -.36), (.29, .0, .36), .006, hide="f", tint=("#1b1b1d", "#c9a24a")[k % 2])
            box(m, "paint", (-.25, -.033, -.32), (.25, -.02, .32), 0, hide="f", tint=CREAM)
            signs_more.mural(m, picture, 0, 0, .42, 1., y=-.035)


def flanks(m):
    """Long sides under a slope: a wave three metres high towards the town, windows painted shut on the other."""
    long = FRONT - BACK
    for s, a, b, left, right in ((1, (SIDE, BACK), (SIDE, FRONT), LOW, HIGH), (-1, (-SIDE, FRONT), (-SIDE, BACK), HIGH, LOW)):
        with m.along(a, b):
            things = [(x, Window(.8, 1.1, "slider", trim=BLOOD, plain=True, room="dark")) for x in ((1.3,) if s > 0 else (2., 5., 8.))]
            boards(m, [(0, FOOT), (long, FOOT), (long, right), (0, left)], [u.hole(x, FLOOR + 1.) for x, u in things], GREEN if s > 0 else TAR, age=.5)
            for x, u in things:
                with m.at(x, 0, FLOOR + 1.):
                    u.draw(m)
            edges(m, long, left, right)
            wear.band(m, "streaks", 0, long, LOW, .9, .7, -.03)
            if s > 0:
                wave(m, 6.3, FLOOR + .1)
            else:
                rooftop.split(m, 9.6, FLOOR + 1.1, drop=.8)


def wave(m, x, z):
    """A great wave over the battens: dark water, a white claw, the moon behind."""
    sea = lambda lift, y, tint: m.quads("wallpaint", [[(a, y, z), (b, y, z), (b, y, z + lift(b)), (a, y, z + lift(a))] for a, b in zip(xs, xs[1:])], tint=tint)
    xs = np.linspace(x - 3.6, x + 3.6, 37)
    t = np.linspace(0, 2 * np.pi, 21)[:-1]
    disc(m, [(x + 1.6 + .78 * np.cos(a), z + 1.9 + .78 * np.sin(a)) for a in t], -.058, "#e7a14c")
    sea(lambda a: .75 + .45 * np.sin((a - x) * 1.5 + .6) + 1.15 * np.exp(-((a - x + 1.5) / .9) ** 2), -.061, "#1f4660")
    claw = [(-2.9, .5), (-2.5, 1.3), (-1.9, 2.0), (-1.1, 2.3), (-.3, 2.15), (.2, 1.7), (.3, 1.3), (.0, 1.62), (-.15, 1.35), (-.35, 1.72), (-.55, 1.45), (-.8, 1.8), (-1.1, 1.55), (-1.4, 1.5), (-1.9, 1.2), (-2.3, .8)]
    flat(m, "wallpaint", [(CREAM, [[[(x + a, z + b) for a, b in claw][::-1]]])], y=-.064)
    sea(lambda a: .42 + .22 * np.sin((a - x) * 2.3 + 2.), -.067, "#4f93a0")


def disc(m, ring, y, tint):
    flat(m, "wallpaint", [(tint, [[ring]])], y=y)


def rear(m):
    """Nothing to sell here: a small window, pipes, a dish, and a ladder to the roof where they smoke."""
    wide = 2 * SIDE
    with m.along((-SIDE, BACK), (SIDE, BACK)):
        u = Window(.7, .6, "jalousie", trim=CREAM, plain=True, room="dark")
        boards(m, [(0, FOOT), (wide, FOOT), (wide, LOW), (0, LOW)], [u.hole(2.5, FLOOR + 1.4), u.hole(8.6, FLOOR + 1.4)], age=.7)
        for x in (2.5, 8.6):
            with m.at(x, 0, FLOOR + 1.4):
                u.draw(m)
        edges(m, wide, LOW, LOW)
        with m.at(5.6, -.05, FLOOR):
            rooftop.ladder(m, LOW - FLOOR + .2, over=.7)
        fittings.meter(m, 10.6, -.05, FLOOR + 1.3, top=LOW, foot=FLOOR - .25, plain=True, head=False), rooftop.split(m, 4., FLOOR + .4, drop=.6)
        wear.band(m, "streaks", 0, wide, LOW, 1.1, .7, -.03)
        signs_more.notice(m, "tag_c", 7.1, FLOOR + .8, 1.3, y=-.053)
        signs_more.mural(m, "skull", 1.15, FLOOR + .55, 1.25, .97, y=-.058)


def lid(m):
    """One slope of rusted tin, its high edge far out over the deck on rafters one sees."""
    deep, over = FRONT - BACK, 1.35
    rise = (HIGH - LOW) / deep
    y0, y1, half = BACK - .45, FRONT + over, SIDE + .35
    z0, z1 = LOW - .45 * rise + .17, HIGH + over * rise + .17
    roofs.cover(m, "seam", [(-half, y0, z0), (half, y0, z0), (half, y1, z1), (-half, y1, z1)], "#b06a4a", plain=True)
    tilt = np.degrees(np.arctan(rise))
    for x, y, w, tint in ((-3.9, -4.2, 2.2, "#8f9a96"), (-.6, 1.1, 1.5, "#c9a06a")):          # where it has been mended
        with m.at(x, y, z0 + (y - y0) * rise + .045, tip=tilt):
            rooftop.patch(m, w=w, h=1.5, tint=tint)
    with m.at(4.6, 1.6, z0 + (1.6 - y0) * rise + .02):
        rod(m, "iron", (0, 0, -.1), (0, 0, .75), .09, 9, tint="#77706a"), rod(m, "iron", (0, 0, .72), (0, 0, .8), .17, 9, taper=.3, tint="#8a5a42")
    under = [(-half, y1, z1 - .06), (half, y1, z1 - .06), (half, y0, z0 - .06), (-half, y0, z0 - .06)]
    m.quads("bare", [under], tint="#a98e6c")
    for x in np.linspace(-half + .1, half - .1, 9):
        beam(m, "paint", (x, y0 + .02, z0 - .11), (x, y1 - .02, z1 - .11), .07, .15, bevel=0, cut=3., tint=BLOOD)
    beam(m, "gloss", (-half, y1, z1 - .05), (half, y1, z1 - .05), .04, .28, cut=2., tint=BLOOD), beam(m, "gloss", (-half, y0, z0 - .05), (half, y0, z0 - .05), .04, .28, cut=2., tint=BLOOD)
    for s in (-1, 1):
        beam(m, "gloss", (s * half, y0, z0 - .05), (s * half, y1, z1 - .05), .04, .28, cut=2., tint=BLOOD)
    with m.at(3.6, -3.2, LOW + rise * 3.4 + .17, tip=np.degrees(np.arctan(rise))):
        rooftop.packaged(m, 1.5, 1., .7, on=None)


def heron(m):
    """Two metres of bird cut out of sheet iron, drawn over in white and orange tube, on a frame bolted to the edge of the roof. By day it is black, as the name has it."""
    with m.along((-1.6, FRONT + 1.47), (-5.6, FRONT + 1.47)), m.at(2., 0, HIGH - .28, size=1.1):
        for x in (-.5, .55):
            beam(m, "steel", (x, .07, -.05), (x, .07, 1.66), .05, .05, tint="charcoal"), beam(m, "steel", (x, .09, 1.2), (x, 1.5, .5), .04, .04, tint="charcoal")
        for a in (.2, 1.1, 1.6):
            beam(m, "steel", (-.56, .05, a), (.62, .05, a), .04, .03, tint="charcoal")
        plate(m, "gloss", BODY, .02, y=-.005, tint="#14181d"), plate(m, "gloss", BEAK, .016, y=-.008, tint="#c9702a")
        for k, (colour, lines) in enumerate(HERON.items()):
            gas(m, lines, colour, -.04, .017, lights=k == 0)


def parlour(m):
    """In the heat they work outside: a barber's chair, a lamp, a radio, a sofa for those who hold hands."""
    z = FLOOR
    trades.barber_chair(m, -2.9, 5.4, z, 20, BLOOD)
    props.prop(m, "stool_steel", -2.1, 5.2, z, -30, light=True), yard_more.drum(m, -3.75, 4.95, z, "#3d4a52"), props.prop(m, "radio", -3.75, 4.95, z + .89, 12, light=True)
    furniture_light.sofa(m, 3.3, 4.55, z, 1.7, 0, "#6d4a34", "varnish", pillows=(CREAM,))
    for x, y, plant in ((-5.9, 4.5, "snake"), (1.75, 4.45, "agave")):
        with m.at(x, y, z):
            gardens.potted(m, plant, plain=True)
    string_lights(m, [(-6.2, FRONT + 1.2, 7.25), (-1.5, FRONT + 1.2, 6.9), (3.4, FRONT + 1.2, 7.25)], sag=.3, plain=True, lights=False)
    props.prop(m, "stool_white", 4.6, 4.5, z, light=True)


def below(m):
    """Two scooters, a third that lends them its parts, a bench, a board about parking that nobody has read."""
    x0, x1, y0, y1 = store(m, boards, TAR, BLOOD)
    with m.along((x1, y1), (x0, y1)), m.at(2.4, -.055):
        steel_more.steel_door(m, 0, 0, .9, 2.05, tint=GREEN), signs_more.notice(m, "danger", -1.2, 1.7, .34)
    with m.along((x1, y0), (x1, y1)):
        signs_more.posted(m, 1.7, 1.5, 2., 1.3, 4, y=-.055)
    wheels.moped(m, -4.9, 1.2, 0, 84, BLOOD, plain=True), wheels.moped(m, -5.7, 1.1, 0, 97, CREAM, rust=.5, plain=True)
    yard_more.tyres(m, 3, -5.5, -2.2, 0), yard_more.oil(m, -5., .9, .012, 1.2)
    furniture_light.bench(m, -4.9, -2.6, 0, 1.3, 0, GREEN)
    with m.along((-4.9, 6.84), (-7.3, 6.84)):
        signs.planks(m, ("WALK IN", "LIMP OUT"), 1.0, .22, 1.2, 2.2, ("oxblood", "teal"))
    fittings.tube_light(m, 0, -2.5, 3.22, 1.2, plain=True), fittings.tube_light(m, 3.9, 3.2, 3.22, 1.2, plain=True)
    rod(m, "iron", (-2.05, -4.5, 0), (-2.05, -4.5, 3.3), .05, 8, tint="#8a8477")
