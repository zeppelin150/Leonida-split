"""The four classrooms of the Escuela de La Cancha whose doors stand open: one to sleep in, the kitchen, one where a teacher goes on with the lesson, and one that three families
have divided with sheets. Each is drawn in its own frame: x from -3.2 to 3.2, y from -5.86 to 3.86 (the door is there), z from its floor."""
import math

import numpy as np

from parts import cloth, furniture_light, household, kitchen, lamps, props, rooms, signs_more, site, walls
from shop import letters
from shop.solids import beam, box, floor, panel, rod

WIDE, Y0, Y1, HIGH = 3.2, -5.86, 3.86, 3.26
BLANKETS = (("plain", "#a5473c", "#e8dcc0"), ("plain", "#4f7f8c", None), ("gingham", "#c98a3a", None), ("plain", "#8a5a7a", None), ("plain", "#3f5f88", "#dfe3de"), ("roses", "#d9c9a8", None))


def room(m, x, z, kind):
    with m.at(x, 0, z):
        box_of(m, x, *dict(cook=("saltillo", "#ffffff"), family=("concrete", "#d9c6a4")).get(kind, ("checker", "#d8c8a8")))
        dict(sleep=sleep, cook=cook, lesson=lesson, family=family)[kind](m)


def box_of(m, x, ground, tone):
    """Floor, ceiling and four walls seen from inside, the lower part of them in the paint that schools are given."""
    floor(m, ground, [(-WIDE, Y0), (WIDE, Y0), (WIDE, Y1), (-WIDE, Y1)], .03, cut=3., tint=tone), floor(m, "smooth", [(-WIDE, Y0), (WIDE, Y0), (WIDE, Y1), (-WIDE, Y1)], HIGH, cut=3., flip=True, tint="#e6e3d8")
    front = [(WIDE + 1.5, 0, WIDE + 2.5, 2.12), (WIDE - 2., 1.1, WIDE + .6, 2.3)]
    spots = [-21.4 + 42.8 * (k + .5) / 12 - x for k in range(12)]
    back = [(q - 1 + WIDE, 1.1, q + 1 + WIDE, 2.3) for q in spots if abs(q) < WIDE - 1]
    for a, b, holes, y, flip in (((WIDE, 4.), (-WIDE, 4.), front, .14, True), ((-WIDE, -6.), (WIDE, -6.), back, .14, True), ((-WIDE, Y0 - .01), (-WIDE, Y1 + .01), (), 0, False), ((WIDE, Y1 + .01), (WIDE, Y0 - .01), (), 0, False)):
        with m.along(a, b):
            two_paints(m, math.dist(a, b), [(max(h[0], .01), *h[1:]) for h in holes], y, flip)
            for hole in holes:
                lining(m, *hole)
    lamps.bulb(m, 0, -.8, HIGH, cord=.7)
    for y in (-3.2, 1.6):
        beam(m, "smooth", (-WIDE, y, HIGH - .14), (WIDE, y, HIGH - .14), .25, .28, bevel=0, cut=9, end="none", tint="#dedbd0")


def two_paints(m, long, holes, y, flip):
    """One wall, the lower part in oil paint that can be wiped."""
    for z0, z1, tint in ((.03, 1.25, "#7fa39c"), (1.25, HIGH, "#e2dcc6")):
        cut = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes if h[1] < z1 and h[3] > z0]
        panel(m, "smooth", walls.slab(long, z1 - z0, z0), cut, y, 2., flip=flip, tint=tint)


def lining(m, x0, z0, x1, z1):
    """Boards round an opening on the room's side, which also close the gap between the outer wall and the inner one."""
    foot = z0 if z0 > .5 else .03
    if z0 < .5:          # a hair behind the faces of the door's own frame
        x0, x1, z1 = x0 - .003, x1 + .003, z1 + .003
    for a, b in (((x0 - (.07 if x0 > .1 else .13), foot), (x0, z1)), ((x1, foot), (x1 + .07, z1)), ((x0 - .07, z1), (x1 + .07, z1 + .07))) + ((((x0 - .1, z0 - .05), (x1 + .1, z0)),) if z0 > .5 else ()):
        box(m, "smooth", (a[0], .1185, a[1]), (b[0], .175, b[1]), bevel=0, tint="#d9d5c8")


def blackboard(m, lines, pictures=()):
    """The long board on the wall to the right as one comes in, with what was written on it last. lines: (words, x, z, high, paint)."""
    with m.along((-WIDE, Y0), (-WIDE, Y1)), m.at(4.4, 0, 0):
        box(m, "varnish", (-2., -.035, .95), (2., 0, 2.35), bevel=.008, hide="f"), box(m, "smooth", (-1.94, -.038, 1.01), (1.94, -.03, 2.29), bevel=0, hide="f", tint="#2f4a40"), box(m, "varnish", (-1.9, -.11, .93), (1.9, -.03, .96), bevel=.004)
        for text, x, z, high, paint in lines:
            letters.flat(m, "paint", [(paint, letters.moved(letters.lay(text, "hand", high, fine=.05), x, z))], -.041)
        for layers in pictures:
            letters.flat(m, "paint", layers, -.041)
        for k in range(3):
            rod(m, "smooth", (-.6 + .2 * k, -.07, .97), (-.53 + .2 * k, -.075, .97), .006, 5, tint=("#f2efe6", "#e7c95a", "#d98a8a")[k])


def bed(m, x, y, turn, k, made=True):
    """A mattress on the floor, a pillow, and a blanket folded back or left as it fell."""
    what, tint, second = BLANKETS[k % len(BLANKETS)]
    with m.at(x, y, .055, turn=turn):
        site.mattress(m, 0, 0, 0, lying=True, plain=True, stripe=("#7f97a8", "#a87f7f")[k % 2])
        cloth.cushion(m, -.72, 0, .17, .36, .55, .12, tint=("white", "#d9c9b0", "#b9c9d0")[k % 3], plain=True, turn=m.rnd(-9, 9))
        with m.at(.28 if made else .5, 0, .0, turn=0 if made else 14):
            wave = m.rnd(0, 6)
            cloth.laid(m, 1.3 if made else .9, 1.1, lambda u, v: np.where(np.abs(v) < .46, .185 + .02 * np.sin(u * 7 + wave) * np.sin(v * 9 + wave), .06), what, tint, 7, 12, **(dict(second=second, stripes="down") if second else {}))


def desks(m, spots, chairs=True):
    """School desks standing where the spots say: (x, y, turn). Each has its chair behind it."""
    for x, y, turn in spots:
        with m.at(x, y, .03, turn=turn):
            props.prop(m, "desk_school", light=True)
            if chairs:
                props.prop(m, "chair_school", 0, .52, 0, 180 + m.rnd(-12, 12), light=True)


def stacked(m, x, y, n=3, turn=0.):
    """Desks that are in the way, one head down on the other against the wall."""
    for k in range(n):
        with m.at(x + .66 * k, y, .03, turn=turn):
            props.prop(m, "desk_school", light=True)
            props.prop(m, "desk_school", 0, .02, 1.52, m.rnd(-4, 4), light=True, tip=180)


def drawings(m, x0, x1, z, n):
    """Children's drawings pinned to a wall, in its frame."""
    for k in range(n):
        x, tint = x0 + (x1 - x0) * (k + .5) / n, m.pick(("#f4efe0", "#efe6cf", "#e8ece6"))
        with m.at(x, -.006, z + m.rnd(-.08, .08), lean=m.rnd(-7, 7)):
            sun, sea, hull = [np.array([(.09 + .03 * math.cos(a), .06 + .03 * math.sin(a)) for a in np.linspace(0, math.tau, 8)[:-1]])], [np.array([(-.15, -.1), (.15, -.1), (.15, -.04), (0, -.06), (-.15, -.03)])], [np.array([(-.07, -.05), (.05, -.05), (.08, 0), (-.1, 0)])]
            paper = [np.array([(-.17, -.12), (.17, -.12), (.17, .12), (-.17, .12)])]
            letters.flat(m, "smooth", [(tint, [paper]), ("#e2a93a", [sun]), (m.pick(("#4f86a8", "#7fa35a", "#3f6f8c")), [sea]), (m.pick(("#c4513c", "#8a5a9a", "#3b4a5c")), [hull])])


def line(m, a, b, pieces):
    """A cord from wall to wall with sheets over it, which makes two rooms of one. pieces: (share of the way, width, drop, pattern, paint)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rod(m, "rope", a, b, .006, 4, 2.)
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for t, w, drop, what, tint in pieces:
        cloth.towel(m, *(a + (b - a) * t), way, w, drop, drop * .35, .012, what=what, tint=tint, stripes=None)


# the four -----------------------------------------------------------------------------------------------------

def sleep(m):
    """Eleven people sleep here. The list of whose turn it is to sweep is on the board."""
    for k, (x, y, turn) in enumerate(((2.1, 2.3, 180), (-2.1, 1.1, 0), (-2.1, -.2, 0), (-2.1, -1.5, 0), (2.1, 1.0, 180), (2.1, -.3, 180), (2.1, -1.6, 180), (.1, -4.9, 0), (2.2, -4.9, 180))):
        bed(m, x, y, turn, k, made=k % 3 != 1)
    blackboard(m, (("FAMILIAS", -1.15, 2.08, .16, "#f2efe6"), ("Batista 5", -1.2, 1.8, .11, "#f2efe6"), ("Marrero 3", -1.2, 1.6, .11, "#f2efe6"), ("Ayala 3", -1.25, 1.4, .11, "#e7c95a"),
                   ("BARRER", .9, 2.08, .16, "#e7c95a"), ("lunes: Nelson", .9, 1.8, .11, "#f2efe6"), ("martes: Chela", .9, 1.6, .11, "#f2efe6"), ("sin luz después de 10", .9, 1.25, .1, "#d98a8a")))
    stacked(m, -2.4, -5.4, 2)
    for x, y, turn, tint in ((1.2, 3.35, 20, "#8a5a3a"), (1.1, -3.2, -12, "#3f5f88")):
        props.prop(m, "crate_chest", x, y, .03, turn, .6, light=True)
    with m.along((WIDE, Y1), (WIDE, Y0)):
        drawings(m, 2., 5.5, 1.75, 6)
    line(m, (-WIDE, -2.9, 2.25), (WIDE, -3.1, 2.25), ((.2, 1.6, 1.5, "plain", "#4f7f8c"), (.62, 1.3, 1.3, "plain", "#c98a6a")))
    props.prop(m, "ball", .2, .6, .03, light=True)


def cook(m):
    """A hundred and forty plates a day from two rings of gas."""
    for x in (-1.6, .5):
        props.prop(m, "table_long", x, -2.2, .03, 0, light=True)
    for x, y, r, full in ((-2.1, -2.2, .24, "#e9dfc0"), (-1.3, -2.1, .2, "#8a3f2a"), (.1, -2.3, .22, None)):
        kitchen.pot(m, x, y, .8, m.rnd(0, 90), r, r * 1.05, full=full, soot=.9, seg=12)
    for k in range(3):
        for j in range(4):
            box(m, "gloss", (.7 + k * .26 - .1, -2.35, .8 + .018 * j), (.7 + k * .26 + .1, -2.13, .812 + .018 * j), bevel=0, tint=("white", "#e8d9a8", "#b9d0d0")[j % 3])
    for k, (x, tint) in enumerate(((-2.7, "#e4e2da"), (-2.3, "#5b7f92"))):
        props.prop(m, "gas", x, -.6, .03, 0, tint=tint, light=True)
    sacks(m)
    for k in range(7):
        kitchen.jerrycan(m, 2.9, 1.2 - .42 * k, .03, 90 + m.rnd(-8, 8), tint=("yellow", "sky", "white", "yellow", "red", "sky", "yellow")[k])
    for k in range(3):
        household.plastic_crate(m, -2.7, -3.6, .03 + .25 * k, m.rnd(-6, 6), ("red", "royal", "#3b7f58")[k])
    blackboard(m, (("HOY", 0, 2.1, .17, "#e7c95a"), ("arroz con pescado", 0, 1.82, .15, "#f2efe6"), ("140 PLATOS", 0, 1.53, .17, "#d98a8a"), ("primero los niños", 0, 1.22, .13, "#f2efe6")))
    props.prop(m, "chair_plastic", .4, -.9, .03, 160, light=True, tint="white"), props.prop(m, "chair_plastic", -1.4, -3.4, .03, 20, light=True, tint="sky")


def sacks(m):
    """Rice from the boat with the green stripe."""
    for k, (x, y, z) in enumerate(((2.3, -4.9, 0), (2.35, -4.3, 0), (1.6, -5., 0), (2.3, -4.65, .18), (1.9, -4.9, .2), (2.2, -4.7, .38))):
        cloth.sack(m, x, y, .03 + z, .72, .46, .2, m.rnd(-12, 12) + 90 * (k % 2), "#ded6c2", plain=True)


def chalked(a, b, wide=.014):
    """One stroke of chalk from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    side = np.array((a[1] - b[1], b[0] - a[0])) / np.linalg.norm(b - a) * wide / 2
    return np.array([a - side, b - side, b + side, a + side])


def lesson(m):
    """The one room that is still what it was, from eight until noon."""
    sums = ((-1.35, "7 x 8 = 56"), (-1.35, "7 x 9 = 63"), (-1.35, "7 x 10 = ?"))
    shore = np.array([(.5, 1.12), (.68, 1.3), (.9, 1.5), (1.2, 1.62), (1.5, 1.45), (1.75, 1.12)])
    hill = [[chalked(a, b)] for a, b in zip(shore, shore[1:])]
    water = [[chalked((.35 + .25 * k, 1.07 + .03 * (k % 2)), (.6 + .25 * k, 1.1 - .03 * (k % 2)))] for k in range(6)]
    blackboard(m, (("La isla es nuestra", -.5, 2.1, .17, "#f2efe6"), *((t, x, 1.8 - .25 * k, .14, "#f2efe6" if k < 2 else "#e7c95a") for k, (x, t) in enumerate(sums)), ("ISLA ROSA", 1.15, 1.75, .11, "#d98a8a")),
               ([("#a9c9a0", hill), ("#8fb9cc", water)],))
    desks(m, [(-.6 + 1.3 * i, 2.1 - 1.25 * j, -90 + m.rnd(-7, 7)) for j in range(5) for i in range(3) if (i, j) != (1, 3)])
    with m.at(-2.1, -4.6, .03, turn=-90):
        props.prop(m, "table_long", light=True, tint="#6f9a8a")
    with m.along((WIDE, Y1), (WIDE, Y0)):
        drawings(m, .6, 5., 1.8, 7), signs_more.notice(m, "map", 7., 1.85, 1.3)
    for k in range(4):
        site.mattress(m, 2.4, .03 + .17 * k, -4.9 + .02 * k, lying=True, plain=True)
    rooms.fan(m, 0, .4, HIGH, tint="white", wood="gloss")


def family(m):
    """Three families, a hammock for the grandfather, and desks pushed together to eat at."""
    line(m, (-.1, Y0, 2.3), (.1, 1.2, 2.3), ((.18, 1.7, 1.7, "flowers", "#d9a59a"), (.46, 1.6, 1.6, "plain", "#7f9a5a"), (.75, 1.6, 1.75, "roses", "#b9ccc8")))
    rod(m, "rope", (.1, 1.19, 2.3), (.02, 1.6, HIGH - .2), .006, 4)          # its near end is tied up to the beam
    furniture_light.hammock(m, (-WIDE + .1, 2.1, 2.0), (-WIDE + .5, -2.2, 2.0), .55, tint="#d8a24a")
    for i in range(2):
        for j in range(2):
            props.prop(m, "desk_school", 1.1 + .62 * i, 1.5 + .48 * j, .03, 180 * j, light=True)
    with m.at(1.41, 1.74, 0):
        cloth.tablecloth(m, 1.3, 1.0, .81, .2, "gingham", "#b5483a")
    for x, y, turn in ((.45, 1.75, -90), (2.4, 1.8, 90), (1.4, .8, 180)):
        props.prop(m, "chair_school", x, y, .03, turn, light=True)
    bed(m, 2.1, -1.7, 180, 1), bed(m, 2.1, -3.2, 180, 4, False), bed(m, 2.1, -4.7, 180, 2), bed(m, -2.1, -4.6, 0, 0), bed(m, -2.1, -3.3, 0, 5)
    lamps.hurricane(m, 1.5, 1.75, .83, tint="#7a2f28", lights=False)
    household.pail(m, 2.8, 3.3, .03, full="#7f9aa0")
    with m.along((WIDE, Y1), (WIDE, Y0)):
        drawings(m, 1.2, 2.8, 1.8, 3)
    blackboard(m, (("Abuelo duerme", 0, 1.9, .2, "#f2efe6"), ("shhh", .2, 1.45, .2, "#e7c95a")))

