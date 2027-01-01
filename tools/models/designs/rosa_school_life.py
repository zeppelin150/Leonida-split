"""What people have brought to the Escuela de La Cancha, and what the children had painted on it before: the murals, the name, the clinic, the queue of water cans, washing,
bedding over the rails, a bell that still says when it is noon, and a green cross on the roof so that nobody drops anything on it."""
import math

import numpy as np

from parts import barroom, cloth, fittings, furniture_light, gardens, household, kitchen, props, rooftop, signs, signs_more, site, wear, wheels
from parts.drawings import drawing
from shop import letters
from shop.outline import arc, circle
from shop.solids import beam, box, floor, lathe, plate, rod, tube

HALF, FRONT, EDGE, UP, ROOF = 22., 4., 6., 3.5, 7.0
GREEN, INK, CHALK = "#3f8a5c", "#2c3f5c", "#e9e6da"
SEA, SKY, SUN = "#5f97a8", "#a9cbd0", "#e2ab45"


def name(m):
    """On the parapet in the middle, in letters that a sign painter did once and the caretaker has done every year since."""
    with m.along((5.3, EDGE - .05), (.15, EDGE - .05)):
        written(m, "ESCUELA", 2.575, UP + .49, 4.3, .62, "#c9705a")
    with m.along((-.15, EDGE - .05), (-5.3, EDGE - .05)):
        written(m, "DE LA CANCHA", 2.575, UP + .49, 4.5, .62, INK)


def written(m, text, x, z, wide, high, paint):
    words = letters.lay(text, "heavy", fit=(wide, high), fine=.02)
    letters.flat(m, "wallpaint", [("#d8cdb4", letters.moved(words, x + .03, z - .03)), (paint, letters.moved(words, x, z))], -.006, fade=.97)


def green_cross(m, over):
    """Painted on the vault in the middle, and on two more the day after the helicopters came back."""
    for x0, size in ((2.725, 4.2), (-13.625, 3.2), (13.625, 3.2)):
        h, t = size / 2, size * .16
        xs = np.linspace(-h, h, 9)
        field = [[np.array([(x0 + a, -h), (x0 + b, -h), (x0 + b, h), (x0 + a, h)])] for a, b in zip(xs, xs[1:])]
        arms = [(a, b, size * .38 if abs(a + b) / 2 < t else t) for a, b in zip(np.linspace(-size * .38, size * .38, 9), np.linspace(-size * .38, size * .38, 9)[1:])]
        cross = [[np.array([(x0 + a, -y), (x0 + b, -y), (x0 + b, y), (x0 + a, y)])] for a, b, y in arms]
        letters.flat(m, "wallpaint", [("#f4f2ea", field), (GREEN, cross)], over=over, fade=.96)


# the murals ---------------------------------------------------------------------------------------------------

def ends(m):
    with m.along((HALF, -6.), (HALF, FRONT)):
        island(m)
        fittings.downpipe(m, 9.6, 0, .1, 6.6, out=.12, tint=CHALK, plain=True)
    with m.along((-HALF, FRONT), (-HALF, -6.)):
        football(m)
        fittings.meter(m, .6, 0, 1.6, 3.2, plain=True, head=False)


def island(m):
    """Isla Rosa as the fourth year saw it: the sun with a face, the boats larger than the houses, everybody hand in hand along the shore."""
    wave = lambda z, h, k: [[np.array([(.3, .35)] + [(9.2, .35)] + [(x, z + h * math.sin(x * k)) for x in np.linspace(9.2, .3, 50)])]]
    hill = [[np.array([(3.6, 3.52)] + [(3.6 + 5.6 * t, 3.52 + 1.35 * math.sin(math.pi * t) ** .8 + .12 * math.sin(t * 17)) for t in np.linspace(1, 0, 24)])]]
    rays = [[np.array([(1.9 + math.cos(a - .09) * .72, 5.2 + math.sin(a - .09) * .72), (1.9 + math.cos(a + .09) * .72, 5.2 + math.sin(a + .09) * .72), (1.9 + math.cos(a) * 1.15, 5.2 + math.sin(a) * 1.15)])] for a in np.arange(0, math.tau, math.tau / 13)]
    smile = [[np.concatenate([arc(.33, 200, 340, 8, 1.9, 5.25), arc(.27, 340, 200, 8, 1.9, 5.25)])]]
    sky = [[np.array([(.3, .35), (9.2, .35), (9.2, 6.3), (.3, 6.3)])]]
    layers = [(SKY, sky), (SUN, rays + [[circle(.62, 22, 1.9, 5.2)]]), ("#8a4a34", smile + [[circle(.05, 8, 1.7, 5.35)], [circle(.05, 8, 2.1, 5.35)]]), ("#7fa35a", hill)]
    layers += [(paint, house) for k, x in enumerate((4.75, 5.65, 6.6, 7.5)) for paint, house in cottage(x, 4.05 + .25 * (k % 2), k)]
    layers += [(SEA, wave(3.0, .1, 3.1)), ("#3f7f94", wave(2.3, .08, 3.9)), ("#e5cf9c", wave(1.05, .05, 1.7))]
    letters.flat(m, "wallpaint", layers, -.005, fade=.95)
    for picture, x, z, size in (("sail", 2.5, 2.15, 1.1), ("sail", 6.6, 2.5, .75), ("fish", 4.7, 1.65, .8), ("turtle", 7.9, 1.6, 1.), ("palm", 8.5, 4.0, 1.7), ("pelican", 3.9, 5.0, .9)):
        letters.flat(m, "wallpaint", [(p, letters.moved(q, x, z, size=size)) for p, q in drawing(picture)], -.009, fade=.95)
    people(m, [(.8 + .82 * k, .42) for k in range(11)])
    with m.at(5.2, 0, 6.02):
        letters.flat(m, "wallpaint", [(INK, letters.lay("MI ISLA  -  4 B", "hand", .34, fine=.04))], -.009, fade=.95)
    wear.patches(m, "chips", .3, 9.2, .4, 6.2, .22, -.0115, big=.8), wear.band(m, "streaks", .3, 9.2, 6.4, 1.2, .5, -.0125)


def cottage(x, z, k):
    """A house as children draw it: a square, a triangle, a door, and smoke."""
    wall = [[np.array([(x - .3, z), (x + .3, z), (x + .3, z + .45), (x - .3, z + .45)])]]
    return [(("#d98a6a", "#e9d08a", "#c98aa0", "#efe6d2")[k], wall), ("#a5473c", [[np.array([(x - .4, z + .45), (x + .4, z + .45), (x, z + .85)])]]), (INK, [[np.array([(x - .08, z), (x + .08, z), (x + .08, z + .26), (x - .08, z + .26)])]])]


def people(m, spots):
    """Nineteen in the class; eleven fitted."""
    for k, (x, z) in enumerate(spots):
        tall, skin = .78 + .12 * ((k * 7) % 3), ("#8a5a3a", "#b98058", "#6b4630", "#d0a078")[k % 4]
        dress = [[np.array([(x - .19, z + .28), (x + .19, z + .28), (x + .07, z + tall * .74), (x - .07, z + tall * .74)])]]
        legs = [[np.array([(x + s * .08 - .025, z), (x + s * .08 + .025, z), (x + s * .07 + .025, z + .3), (x + s * .07 - .025, z + .3)])] for s in (-1, 1)]
        arms = [[np.array([(x + .05, z + .5), (x + .44, z + .56), (x + .44, z + .61), (x + .05, z + .56)])], [np.array([(x - .38, z + .56), (x - .05, z + .5), (x - .05, z + .56), (x - .38, z + .61)])]]
        letters.flat(m, "wallpaint", [(skin, legs + arms), (("#c9705a", "#d8b262", "#f0ece0", "#8ba573", "#bf8193", INK)[k % 6], dress), (skin, [[circle(.115, 10, x, z + tall * .86)]]),
                                      ("#33241c", [[arc(.125, 0, 180, 7, x, z + tall * .88)]])], -.0095, fade=.96)


def football(m):
    """The other end is the goal, whatever the notice says."""
    w, h = 3.4, 2.3
    frame = [[np.array([(5 - w, .1), (5 - w + .12, .1), (5 - w + .12, h), (5 - w, h)])], [np.array([(5 + w - .12, .1), (5 + w, .1), (5 + w, h), (5 + w - .12, h)])], [np.array([(5 - w, h), (5 + w, h), (5 + w, h + .12), (5 - w, h + .12)])]]
    letters.flat(m, "wallpaint", [("#f6f3ea", frame)], -.005, fade=.93)
    marks = [[circle(m.rnd(.09, .13), 9, m.rnd(1.9, 8.1), m.rnd(.4, 3.1))] for _ in range(34)]
    letters.flat(m, "wallpaint", [("#a2937c", marks[:20]), ("#8d8069", marks[20:])], -.0065, fade=.55)
    signs_more.painted(m, "PROHIBIDO|JUGAR PELOTA", 5., 4.3, .42, "block", "#a5473c", left=.9)
    for k in range(13):          # what the third year did with its hands
        hand(m, 1. + .66 * k, 5.45 + .12 * math.sin(k * 1.7), ("#c9705a", SUN, SEA, "#8ba573", "#bf8193")[k % 5], m.rnd(-16, 16))


def hand(m, x, z, paint, turn):
    """A hand dipped in paint and pressed on the wall."""
    palm = [[circle(.1, 9, 0, 0) * (.9, 1.1)]]
    fingers = [[np.array([(math.cos(a - .13) * .06, math.sin(a - .13) * .06), (math.cos(a + .0) * .06 + .02, math.sin(a) * .06), (math.cos(a) * r + .018, math.sin(a) * r), (math.cos(a) * r - .018, math.sin(a) * r + .01)])] for a, r in ((.35, .19), (1.15, .25), (1.5, .27), (1.85, .255), (2.2, .22))]
    letters.flat(m, "wallpaint", [(paint, letters.moved(palm + fingers, x, z, turn, 1.35))], -.006, fade=.9)


# the ground floor ---------------------------------------------------------------------------------------------

def ground(m):
    clinic(m), water(m), kitchen_door(m), notices(m), bell(m)
    hopscotch(m)
    with m.at(10.1, 4.55, .03):
        props.prop(m, "desk_school", 0, 0, 0, 4, light=True), props.prop(m, "desk_school", .66, .04, 0, -3, light=True)
        props.prop(m, "desk_school", .3, .05, 1.52, 6, light=True, tip=180), props.prop(m, "chair_school", 1.4, .1, 0, 30, light=True)
    shoes(m, 8.5, 4.3, 6)
    washing(m, (16.5, 5.5), (21.65, 5.5), 2.45, (("sheet", "roses", "pink"), ("shirt", "tee", "white"), ("towel", "plain", "mustard"), ("sheet", "plain", "sky")))
    wheels.bicycle(m, 3.4, 4.62, .03, 176, "#3f6f8c", rust=.7, lean=8, plain=True, size=.8)
    props.prop(m, "ball", 5.2, 7.3, 0, light=True)
    for x in (6.1, 6.7):
        props.prop(m, "chair_plastic", x, 4.6, .03, m.rnd(-20, 20), light=True, tint=("white", "sky")[x > 6.5])


def clinic(m):
    """The last room is the clinic now: a cross over its door, a bench for those who wait, a list."""
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        x = HALF - 16.333 + 2.
        with m.at(x + 1.05, 0, 1.75):
            plate(m, "gloss", [(-.34, -.34), (.34, -.34), (.34, .34), (-.34, .34)], .025, y=-.025, tint="white"), cross(m, 0, 0, .27, -.03)
        with m.at(x + 1.86, 0, 1.7):
            signs.lettered(m, (("CLÍNICA", "block", GREEN, 0, .1, .6, .17), ("hoy: dra. Inés", "hand", INK, 0, -.1, .6, .11)), .72, .44, rim=GREEN, thick=.02)
    with m.at(16.333 - 2., 5.2, 3.28):          # and one that hangs in the gallery, which is the one that people see
        box(m, "plastic", (-.06, -.36, -.78), (.06, .36, -.06), bevel=.01, tint="#f2f0e8")
        for s in (-1, 1):
            with m.along((s * .06, -s * .5), (s * .06, s * .5)):
                cross(m, .5, -.42, .28, -.004, "led")
            rod(m, "iron", (0, s * .25, -.06), (0, s * .25, .02), .008, 4, tint="charcoal")
    furniture_light.bench(m, 16.6, 4.45, .03, 2., 0, "#8a9a8c", back=False), furniture_light.bench(m, 18.9, 4.45, .03, 1.6, 0, "#8a9a8c", back=False)


def cross(m, x, z, r, y, stuff="gloss"):
    t = r * .36
    plate(m, stuff, np.array([(-t, -r), (t, -r), (t, -t), (r, -t), (r, t), (t, t), (t, r), (-t, r), (-t, t), (-r, t), (-r, -t), (-t, -t)]) + (x, z), .008, y=y - .008, tint=GREEN)


def water(m):
    """The tap runs from six to seven. The cans stand in line for their owners from five."""
    with m.at(-13.6, 7.2, 0):
        for x in (-.55, .55):
            for y in (-.4, .4):
                box(m, "cinder", (x - .2, y - .2, -.2), (x + .2, y + .2, .42), bevel=.012)
        with m.at(0, 0, .42):
            for y in (-.45, 0, .45):
                beam(m, "dock", (-.8, y, .04), (.8, y, .04), .16, .08)
        lathe(m, "plastic", tank(), 0, 0, .5, 20, limit=40, tint="#dfe3e0")
        with m.along((.5, .76), (-.5, .76)), m.at(.5, 0, 1.25):
            letters.flat(m, "paint", [("#3f6f8c", letters.lay("AGUA", "block", .34, fine=.03))], over=lambda q: (np.stack([q[:, 0], .76 - np.sqrt(.772 ** 2 - q[:, 0] ** 2), q[:, 1]], -1), np.stack([q[:, 0] / .77, -np.sqrt(1 - (q[:, 0] / .77) ** 2), 0 * q[:, 0]], -1)))
        tube(m, "chrome", [(0, .7, .62), (0, .92, .62), (0, .96, .5)], .022, 7, tint="silver")
        rooftop.puddle(m, .1, 1.05, .012, 1.3, .8)
    for k in range(13):
        x = -12.6 + .5 * k
        kitchen.jerrycan(m, x, 7.75 + .12 * math.sin(k * 1.3), 0, 90 + m.rnd(-15, 15), tint=("yellow", "sky", "white", "yellow", "red", "#3b7f58", "yellow", "sky", "navy")[k % 9])
    household.pail(m, -6.1, 7.7, 0, 20, "#c9705a")


def tank():
    """A ribbed plastic tank from its foot to its lid."""
    line = [(0, 0), (.74, 0), (.77, .04)]
    for k in range(5):
        z = .12 + .24 * k
        line += [(.77, z), (.74, z + .03), (.74, z + .06), (.77, z + .09)]
    return line + [(.77, 1.34), (.6, 1.52), (.25, 1.58), (.25, 1.66), (0, 1.67)]


def kitchen_door(m):
    """Where the plates are handed out: a table in the gallery, the biggest pot outside over its own fire."""
    with m.at(-2.1, 5.1, .03):
        props.prop(m, "table_long", light=True, tint="#e4e0d4")
        for k in range(3):
            household.pail(m, -.6 + .5 * k, .02, .77, 0, ("#d9dcd6", "#a9c0c4", "#d9dcd6")[k])
    with m.at(-7.4, 7.3, 0):
        for a in (30, 150, 270):
            c, s = math.cos(math.radians(a)) * .34, math.sin(math.radians(a)) * .34
            box(m, "cinder", (c - .12, s - .12, -.05), (c + .12, s + .12, .3), bevel=.012, tint="#8a8379")
        kitchen.pot(m, 0, 0, .31, 20, .42, .46, soot=1., lid=True, seg=18)
        for k in range(5):
            a = 1.2 * k
            rod(m, "dark", (.1 * math.cos(a), .1 * math.sin(a), .1), (.75 * math.cos(a), .75 * math.sin(a), .05), .035, 6, tint="#4a4038")
        box(m, "led", (-.14, -.1, .04), (.14, .1, .1), bevel=.01, tint="#ff6a22")
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        signs_more.chalkboard(m, (("COMEDOR", "butter"), ("7  café y pan", "chalk"), ("12  arroz", "chalk"), ("6  lo que haya", "chalk")), HALF + 3.267 + 3.1, 1.65, .7, .95)


def notices(m):
    """The list of names by the middle door, and the ones who are still being looked for."""
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        x = HALF + .56
        with m.at(x, 0, 1.72):
            box(m, "varnish", (-.5, -.035, -.52), (.5, 0, .52), bevel=.006, hide="f"), box(m, "ply", (-.46, -.039, -.48), (.46, -.03, .48), bevel=0, hide="f", tint="#c9a878")
            letters.flat(m, "paint", [("#e7d9a8", letters.moved(letters.lay("SE BUSCA A", "hand", .1, fine=.05), 0, .4))], -.042)
            for k in range(12):
                u, v = -.34 + .225 * (k % 4), .2 - .27 * (k // 4)
                with m.at(u, -.043 - .001 * (k % 2), v, lean=m.rnd(-6, 6)):
                    letters.flat(m, "smooth", [(m.pick(("#f2eee2", "#efe3c4", "#dfe8e6")), [[np.array([(-.09, -.11), (.09, -.11), (.09, .11), (-.09, .11)])]]), ("#6b5a4c", [[np.array([(-.05, -.02), (.05, -.02), (.05, .09), (-.05, .09)])]]),
                                                ("#3a3a3a", [[np.array([(-.07, -.05 - .025 * j), (.07, -.05 - .025 * j), (.07, -.042 - .025 * j), (-.07, -.042 - .025 * j)])] for j in range(2)])])


def bell(m):
    """Off a ship. The smallest who can reach the cord rings it at noon."""
    with m.along((.5, EDGE - .05), (-.5, EDGE - .05)):
        barroom.bell(m, .5, 2.55, size=1.35)


def hopscotch(m):
    """Chalked on the slab in front, redrawn after every rain."""
    squares = [(0, 0), (0, 1), (-.5, 2), (.5, 2), (0, 3), (-.5, 4), (.5, 4), (0, 5)]
    lines = []
    for x, y in squares:
        a, b = np.array((x - .5, y)) * .42, np.array((x + .5, y + 1)) * .42
        t = .022
        lines += [[np.array(q)] for q in ([(a[0], a[1]), (b[0], a[1]), (b[0], a[1] + t), (a[0], a[1] + t)], [(a[0], b[1] - t), (b[0], b[1] - t), (b[0], b[1]), (a[0], b[1])],
                                          [(a[0], a[1]), (a[0] + t, a[1]), (a[0] + t, b[1]), (a[0], b[1])], [(b[0] - t, a[1]), (b[0], a[1]), (b[0], b[1]), (b[0] - t, b[1])])]
    numbers = [q for k, (x, y) in enumerate(squares) for q in letters.moved(letters.lay(str(k + 1), "hand", .2, fine=.06), x * .42, y * .42 + .21)]
    with m.at(9.9, 5., .036, turn=90):
        letters.flat(m, "wallpaint", [("#efe9da", lines), ("#d98a8a", numbers)], over=lambda q: (np.c_[q, 0 * q[:, 0]], np.tile((0, 0, 1.), (len(q), 1))), fade=.85)


def shoes(m, x, y, n):
    """Left at the door of the room where people sleep."""
    for k in range(n):
        with m.at(x + .2 * k - .1 * (k % 2), y + m.rnd(-.08, .08), .03, turn=m.rnd(-25, 25)):
            box(m, "rubber", (-.04, -.12, 0), (.04, .12, .025), bevel=.01, tint=m.pick(("#c9705a", "#3f6f8c", "#d8b262", "#4a4a48"))), box(m, "rubber", (-.042, .0, .025), (.042, .07, .05), bevel=.012, tint="#2f2f2e")


def washing(m, a, b, z, pieces, pole=None):
    """A line between two columns, or from a column to a pole that is jammed between floor and ceiling: pole is where it stands along the line and its two ends."""
    if pole:
        rod(m, "bare", (pole[0], b[1], pole[1]), (pole[0], b[1], pole[2]), .026, 6, 1.2, end="none", tint="tan")
    cloth.washing(m, (a[0], a[1], z), (b[0], b[1], z), .14, pieces, .9)


# the upper gallery --------------------------------------------------------------------------------------------

def upstairs(m):
    """Bedding over the rail where the stand-in has its sheets, washing between the columns, chairs, a garden in tins."""
    cloths = (("plain", "#c98a6a"), ("quilt", "cream"), ("plain", "#7fa9b0"), ("roses", "cream"), ("bluecheck", "white"))
    for k, (what, tint) in enumerate(cloths):
        x = -18 + 44 / 6 * k + .8 if k != 2 else -6.5          # not over the school's name
        solid = any(a < x < b for a, b in ((-16.2, -11.), (-5.3, 5.3), (11., 16.2)))
        cloth.towel(m, x, EDGE - (.12 if solid else .11), UP + (1.0 if solid else .98), 0, 1.6, .82 + .08 * (k % 2), .5, .09 if solid else .035, what, tint, stripes=None)
    washing(m, (16.4, 5.4), (20.2, 5.4), UP + 2.35, (("sheet", "plain", "white"), ("dress", "flowers", "pink"), ("shirt", "aloha", "sky"), ("case", "plain", "white")), (20.2, UP, ROOF - .19))
    washing(m, (-10.8, 5.4), (-5.5, 5.4), UP + 2.35, (("shirt", "tee", "coral"), ("trousers", "jeans", "navy"), ("sheet", "plain", "butter"), ("towel", "plain", "seafoam"), ("shorts", "plain", "sky")))
    washing(m, (-21.6, 5.3), (-16.5, 5.3), UP + 2.3, (("towel", "plain", "red"), ("sheet", "bluecheck", "white"), ("shirt", "madras", "orange")))
    for x in (1.2, 1.75, 2.35, -1.3, -1.9):          # tins with basil and peppers on the parapet
        with m.at(x, EDGE - .11, UP + .985):
            gardens.potted(m, m.pick(("fern", "geranium", "aloe")), wide=.17, high=.15, plain=True)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        with m.at(0, 0, UP):
            site.mattress(m, HALF + 6.9, .03, -.02, lean=14, plain=True), site.mattress(m, HALF + 13.6, .03, -.02, lean=12, plain=True, stripe="#a87f7f")
    for x, y, turn, tint in ((3.6, 4.7, 20, "white"), (4.3, 4.6, -15, "#3f6f8c"), (-3.9, 4.6, 5, "white"), (12.1, 4.6, -8, "#c9705a")):
        props.prop(m, "chair_plastic", x, y, UP + .01, turn, light=True, tint=tint)
    flag(m)
    with m.at(0, 0, UP - .02):
        shoes(m, -10.9, 4.3, 5)


def flag(m):
    """A sheet on a broom handle, in the bracket where the flag used to be on Mondays."""
    foot, tip = np.array((-5.45, EDGE - .05, UP + .9)), np.array((-5.45, EDGE + 1.25, UP + 2.6))
    for z in (.02, -.25):
        box(m, "iron", (-5.53, EDGE - .06, UP + .9 + z), (-5.37, EDGE + .06, UP + .96 + z), bevel=.004, tint="rust")
    rod(m, "bare", foot - (tip - foot) * .1, tip, .019, 7, 1.5, tint="tan")
    way = (tip - foot) / np.linalg.norm(tip - foot)
    net = np.array([[tip - way * (.06 + 1.1 * t) + np.array((-1.45 * s, .1 * math.sin(s * 5 + t * 2), -.18 * s - .12 * math.sin(s * 4 + t))) for s in np.linspace(0, 1, 9)] for t in np.linspace(0, 1, 6)])
    cloth.sheet(m, net, "plain", "#ece9df")


# behind -------------------------------------------------------------------------------------------------------

def behind(m):
    """The alphabet has gone along the back since the first year, one letter to a child. Rain off the vaults goes into drums. The generator runs while there is diesel. Nobody had room for the climbing frame."""
    with m.along((-HALF, -6.), (HALF, -6.)):
        for k, sign in enumerate("ABCDEFGHIJKLMNÑOPQRSTUVWXYZ"):
            letters.flat(m, "wallpaint", [(("#c9705a", INK, "#d8b262", "#8f4f63", GREEN)[k % 5], letters.moved(letters.lay(sign, "heavy", .52, fine=.06), 1.15 + 1.605 * k, UP + .42 + .05 * math.sin(k * 2.3)))], -.005, fade=.93)
        for k, up, what, tint in ((1, 1, "quilt", "cream"), (4, 1, "plain", "#c98a6a"), (10, 1, "roses", "cream"), (6, 0, "plain", "#7fa9b0"), (9, 0, "madras", "orange")):
            airing(m, bay(k), up * UP + 1., what, tint)
        for k, up in ((8, 1), (1, 0)):          # glass is not to be had any more
            box(m, "freshply", (bay(k) - .99, -.05, up * UP + 1.11), (bay(k) + .99, -.03, up * UP + 2.29), bevel=0, cut=.7)
        for k, x in enumerate(HALF + np.array([-16.35, -5.45, 5.45, 16.35])):
            lathe(m, "steel", [(0, 0), (.29, 0), (.29, .28), (.3, .3), (.29, .32), (.29, .58), (.3, .6), (.29, .62), (.29, .88), (.26, .88), (.26, .78), (0, .78)], x, -.42, 0, 14, limit=40, tint=("#5b7f92", "#8d5a3a", "#9aa39b", "#c9a23a")[k])
            wear.stain(m, "drip", x, ROOF - .2, .6, .68, .9), wear.stain(m, "moss", x, 1., .9, .9, .6)
        props.prop(m, "generator", 33.6, -.45, 0, 180)
        kitchen.jerrycan(m, 34.5, -.4, 0, 20, "red"), kitchen.jerrycan(m, 34.9, -.45, 0, -10, "red")
        rooftop.runs(m, ((33.3, 0, .4), (33.3, 0, .84), (30.5, 0, .84)), 2)
        household.gas_bottles(m, 24.6, -.05, 0, 2, plain=True, cage=False)


def bay(k):
    """The middle of a window in the back wall, counted from the left."""
    return HALF - 21.4 + 42.8 * (k + .5) / 12


def airing(m, x, z, what, tint):
    """Bedding pulled out of a window over the ledge under it."""
    line, wide = ((-.1, .022), (-.34, .022), (-.568, .022), (-.58, -.05), (-.585, -.3), (-.575, -.56)), m.rnd(1.1, 1.6)
    start = m.rnd(0, 6)
    net = np.array([[(x + wide * u, y - .018 * math.sin(u * 15 + start) * (drop < 0), z + drop + .03 * u * (drop < -.1)) for u in np.linspace(-.5, .5, 9)] for y, drop in line])
    cloth.sheet(m, net, what, tint)


def on_the_vaults(m, over):
    """Mends in the white skin of the roof, and the pipes of the wash room."""
    for x, y, w, d, stuff, tint in ((-17.9, 2.6, 1.3, 1., "membrane", "#a9a69b"), (-8.6, -3.1, .9, 1.6, "tar", "#9a968c"), (-6.9, 3.6, 1.1, .8, "membrane", "#f6f4ee"), (9.4, -2., 1.5, .9, "membrane", "#a9a69b"),
                                    (7.6, 2.9, .8, .7, "tar", "#9a968c"), (18.6, -3.6, 1., 1.3, "membrane", "#f6f4ee"), (20.1, 1.9, .8, .9, "tar", "#9a968c")):
        q = np.array([[(x + w * u, y + d * v) for u in np.linspace(-.5, .5, 7)] for v in (-.5, .5)])
        p, n = (a.reshape(2, 7, 3) for a in over(q.reshape(-1, 2)))
        m.grid(stuff, p + n * .012, n, q, tint=tint)
        edge, out = (np.concatenate([a[0], a[1, ::-1], a[:1, 0]]) for a in (p, n))          # and its edges, down to the roof
        m.quads(stuff, np.stack([edge[:-1], edge[1:], edge[1:] + out[1:] * .012, edge[:-1] + out[:-1] * .012], 1), tint=tint)
    for x, y in ((-18.5, -4.6), (-9.1, .8), (8.2, -4.4), (19.5, 4.1)):
        (foot,), _ = over(np.array([(x, y)]))
        rod(m, "plastic", foot - (0, 0, .2), foot + (0, 0, .34), .055, 8, tint="#8f928c"), rod(m, "iron", foot - (0, 0, .03), foot + (0, 0, .03), .11, 8, tint="#77756c")
