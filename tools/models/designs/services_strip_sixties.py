"""Strip 01, of 1962: the walk lies under a concrete roof folded like paper, on posts that open like compasses; breeze blocks at both ends, a steel satellite over it."""
from types import SimpleNamespace

import numpy as np

from parts import gardens, props, roofs, screens, signs_more, street, walls, wear, wheels
from parts.lamps import glow
from shop.letters import flat, lay
from shop.order import model
from shop.solids import beam, box, floor, rod

from .services_bits import ball, ground_strip, hamper, stripe
from .services_strip import EDGE, HALF, SHOPS, WALK, WALL, along_back, along_front, back_wall, front_wall, fronts, launderette, on_the_roof, sides

TOP, ROOF = 4.95, 4.45
LOOK = SimpleNamespace(wall="#e9e6dc", back="#d9d3c2", age=.5, ink="#8a5a3a", doors=("#3f8d92", "#3f8d92", "#8b8f8d", "#b8532c"),
                       names=("BUBBLES", "NINE LIVES", "TIP TOP NAILS", "LUNA PIZZA"))
SIGNS = (("BUBBLES", "coin laundry", "#2b8f97", "#f6efd9", "tube"), ("NINE LIVES PAWN", "gold, tools, guitars", "#e8b33b", "#2a2622", "heavy"),
         ("TIP TOP NAILS", "walk in", "#f0dfd6", "#c2407a", "script"), ("LUNA PIZZA", "by the slice", "#c4431f", "#f6efd9", "heavy"))
FOLDS, LOW, HIGH, LIP = 8, 2.98, 3.56, .13


@model("cayo_strip_shops_{:02d}", (1,), dirt=1.)
def sixties(m, n):
    """A launderette one sees right through, a pawnbroker behind bars, nails, and pizza by the slice."""
    with along_front(m):
        front_wall(m, LOOK, ROOF)
        trades_ = (launderette, dict(room="shop", goods=("radio", "watch", "necklace", "jar"), trim="#3a3f42", metal=True, riser=.62, base="brick", tint="#c9a06a"),
                   dict(room="barber", trim="#e98aa8", goods=("bottle", "vase", "bottle"), riser=.3, base="tiles", tint="aqua"), dict(room="cafe", trim="#c4431f", riser=.72, base="tiles", tint="white", cards=("open", "poster_music")))
        fronts(m, trades_)
        names(m)
        bars(m, SHOPS[1])
    with along_back(m):
        back_wall(m, LOOK, ROOF, ("kitchen", "breather", "guarded", "wash"))
    for side in sides(m):
        end_wall(m, side)
    roofs.flat(m, 2 * HALF, 2 * WALL, ROOF, TOP - ROOF, .2, LOOK.wall, "#3f8d92", "stucco", "tar")
    on_the_roof(m, ROOF, stacks=((-9.2, -3.4, "mushroom"), (9.4, -3.6, "cowl")))
    folded(m)
    walk(m)
    for x in (-HALF + .12, HALF - .12):
        with m.along((x, EDGE - .35), (x, WALL)) if x < 0 else m.along((x, WALL), (x, EDGE - .35)):
            screens.breeze(m, 1.85, 2.4, .925, WALK, "wide", .31, .1, tint="#e9e2cf", plain=True)
    satellite(m, -3.1, 4.4, TOP)
    life(m)


def names(m):
    """A lit box over each shop, its plastic gone yellow, and a word in script under the name."""
    for x, (name, small, field, ink, font) in zip(SHOPS, SIGNS):
        with m.at(x, -.02, 4.44):
            box(m, "steel", (-2.72, -.2, -.42), (2.72, .02, .42), .01, hide="f", tint="#4a4f52")
            m.quads("paint", [[(a, -.204, -.38), (a + .87, -.204, -.38), (a + .87, -.204, .38), (a, -.204, .38)] for a in np.arange(6) * .895 - 2.685], tint=field)
            with m.at(0, 0, .08):
                flat(m, "gloss", [(ink, lay(name, font, fit=(4.6, .42)))], y=-.209)
            with m.at(0, 0, -.28):
                flat(m, "gloss", [(ink, lay(small, "script", fit=(2., .15), fine=.06))], y=-.209)
            wear.band(m, "streaks", -2.7, 2.7, .4, .6, .6, -.212)


def bars(m, x):
    """Folding steel in front of the pawnbroker's windows by day as well."""
    for s in (-1, 1):
        for k in range(9):
            a = x + s * (.62 + .24 * k)
            rod(m, "iron", (a, -.045, WALK + .66), (a, -.045, WALK + 2.1), .009, 5, tint="charcoal")
        for z in (WALK + .68, WALK + 1.4, WALK + 2.08):
            beam(m, "iron", (x + s * .56, -.045, z), (x + s * 2.62, -.045, z), .03, .012, tint="charcoal")


def end_wall(m, side):
    """A stripe of turquoise and orange that runs round the corner, a sun of 1962 at one end, an old painted advertisement at the other."""
    walls.render(m, [(0, -.4), (2 * WALL, -.4), (2 * WALL, ROOF), (0, ROOF)], [], LOOK.wall, "stucco", .6)
    stripe(m, 0, .9, 2 * WALL, 1.16, "#3f8d92"), stripe(m, 0, 1.2, 2 * WALL, 1.3, "#d9633a")
    wear.band(m, "streaks", 0, 2 * WALL, TOP - .1, 1.6, .8), wear.band(m, "splash", 0, 2 * WALL, .03, .8, .9)
    if side > 0:
        signs_more.painted(m, "LUNA PIZZA", WALL, 3.3, .8, "heavy", "#c4431f", fit=(6.6, .85), left=.95, second="whole pies until they run out")
    else:
        signs_more.painted(m, "COIN LAUNDRY", WALL, 3.4, .8, "block", "#2b8f97", fit=(7.4, .9), left=.95, second="open till midnight")
        props.hang(m, "powerbox", 9.6, 1.7, light=True)
    signs_more.posted(m, 2.2, 1.75, 2., 1.2, 4)
    gardens.weeds(m, 2 * WALL, .35, plain=True)


# the folded roof ----------------------------------------------------------------------------------------------------------

def crease(n=FOLDS):
    """Where the roof over the walk is creased, as x and z, low and high by turns."""
    return [(x, HIGH if k % 2 else LOW) for k, x in enumerate(np.linspace(-HALF - .35, HALF + .35, 2 * n + 1))]


def stubs(m):
    """Both ends of the roof ride on short posts, which stand on the breeze blocks."""
    for x in (.12 - HALF, HALF - .12):
        for y in (WALL + .5, EDGE - .6):
            rod(m, "gloss", (x, y, WALK + 2.38), (x, y, LOW + .02), .038, 8, tint="#f3efe4"), rod(m, "steel", (x, y, WALK + 2.4), (x, y, WALK + 2.42), .09, 8, tint="charcoal")


def folded(m):
    """The roof over the walk: one thin slab folded eight times, its edge white, the undersides turquoise and orange by turns."""
    line, y0, y1 = crease(), WALL - .01, EDGE + .1
    for k, ((a, za), (b, zb)) in enumerate(zip(line, line[1:])):
        m.quads("smooth", [[(a, y0, za), (b, y0, zb), (b, y1, zb), (a, y1, za)]], tint="#d7d2c4")
        m.quads("smooth", [[(b, y0, zb - LIP), (a, y0, za - LIP), (a, y1, za - LIP), (b, y1, zb - LIP)]], tint=("#3f9fa6", "#f0ece0")[k % 2])
        m.quads("paint", [[(b, y1, zb - LIP), (a, y1, za - LIP), (a, y1, za), (b, y1, zb)]], tint="#f3efe4")
    for (a, za), (b, zb) in (line[:2], line[-2:]):          # its rear edge, where it reaches past the building
        m.quads("paint", [[(a, y0, za - LIP), (b, y0, zb - LIP), (b, y0, zb), (a, y0, za)]], tint="#f3efe4")
    for s in (-1, 1):
        x, z = line[0 if s < 0 else -1]
        m.quads("paint", [[(x, y0, z - LIP), (x, y1, z - LIP), (x, y1, z), (x, y0, z)][::s]], tint="#f3efe4")
    for x, z in line[4:-1:4]:          # between the shops, never in front of a door
        compass(m, x, z - LIP)
    stubs(m)
    for k, (x, z) in enumerate(line[1::2]):
        stuff, paint = glow(k % 2 == 0)
        rod(m, "steel", (x, 6.5, z - LIP), (x, 6.5, z - LIP - .34), .008, 4, tint="silver")
        ball(m, stuff, (x, 6.5, z - LIP - .42), .11, 6, 10, tint=paint)
    for x, z in line[2:-1:2]:          # every valley drains through a spout, and has done so for sixty years
        rod(m, "iron", (x, y1 - .02, z + .03), (x, y1 + .14, z + .01), .03, 7, tint="rust")


def compass(m, x, z):
    """A post of two steel legs that spread from one block: they hold a valley of the roof between them."""
    box(m, "concrete", (x - .17, EDGE - .42, WALK - .02), (x + .17, EDGE - .08, WALK + .16), .015, hide="b")
    for s in (-1, 1):
        rod(m, "gloss", (x + s * .03, EDGE - .25, WALK + .15), (x + s * .62, EDGE - .25, z + .2), .038, 8, tint="#f3efe4")
    box(m, "gloss", (x - .1, EDGE - .31, WALK + .15), (x + .1, EDGE - .19, WALK + .3), .01, tint="#d9633a")


def satellite(m, x, y, z):
    """A ball of steel with lamps on spikes, as if something had come down here in the year of the first flights. One sees it from the bridge."""
    at, n = np.array([x, y, z + .85]), 20
    beam(m, "gloss", (x, y, z - .5), (x, y, z + .7), .12, .12, tint="#d9633a")
    ball(m, "gloss", at, .26, 8, 12, tint="#e8b33b")
    for k in range(n):
        u = 1 - 2 * (k + .5) / n
        a = k * 2.39996
        way = np.array([np.sqrt(1 - u * u) * np.cos(a), np.sqrt(1 - u * u) * np.sin(a), u])
        long = (.84, .6)[k % 2]
        rod(m, "gloss", at + way * .2, at + way * long, .016, 5, tint="#f3efe4")
        ball(m, glow(False, "#ffd28a")[0], at + way * long, .065, 4, 7, tint=glow(False, ("#ffb45e", "#7fe0df")[k % 2])[1])


# the walk --------------------------------------------------------------------------------------------------------------------

def walk(m):
    """Terrazzo the colour of salmon between strips of brass, worn grey along the middle, with a red kerb where nobody may stop."""
    half = HALF + .2
    for k in range(8):
        a, b = -half + k * half / 4, -half + (k + 1) * half / 4
        floor(m, "terrazzo", [(a, WALL), (b, WALL), (b, EDGE - .16), (a, EDGE - .16)], WALK, cut=1.1, tint=("#d9a794", "#e4d8c4")[k % 2])
    with m.along((half, EDGE), (-half, EDGE)):
        box(m, "concrete", (0, 0, -.35), (2 * half, .16, WALK), .012, hide="b", cut=1.5, tint="#b5ada0")
        for a in (1.2, 9.6, 18.4):
            stripe(m, a, .0, a + 5.2, WALK - .012, "#b6402e", y=-.003)
    for s in (-1, 1):
        with m.along((half, WALL), (half, EDGE)) if s > 0 else m.along((-half, EDGE), (-half, WALL)):
            a, b = (0, EDGE - WALL - .1) if s > 0 else (.1, EDGE - WALL)          # as far as the kerb, which has ends of its own
            m.quads("concrete", [[(a, -.001, -.35), (b, -.001, -.35), (b, -.001, WALK), (a, -.001, WALK)]], tint="#b5ada0")
    for _ in range(9):
        wear.stain(m, m.pick(("blot", "soot")), m.rnd(-11, 11), m.rnd(6, 7), m.rnd(.8, 2.), m.rnd(.5, 1.), m.rnd(.2, .5), WALK + .004, flat=True)
    with m.at(0, -WALL - .55, 0, turn=180):
        ground_strip(m, HALF, -.55, .5, .7, .03)


def life(m):
    """What stands on the walk: trolleys from a market that closed, papers, a cash machine, the sheets somebody forgot."""
    with along_front(m):
        street.cash_machine(m, 6.25, -.0, WALK, "#2b8f97", "CASH"), signs_more.notice(m, "open", 12.1, 1.95, .34)
        signs_more.notice(m, "payphone", 12.5, 2.2, .3)
        for k, (t, title) in enumerate((("#d9633a", "ISLAND SUN"), ("#2b8f97", "FREE ADS"), ("#e8b33b", "HOMES"))):
            street.paper_box(m, 18.15 + .5 * k, -.32, WALK, 180, t, title, None if k else "TWO COINS")
        for k in range(3):
            props.prop(m, "chair_plastic", 1.05 + .62 * k, -.42, WALK, m.rnd(-8, 8), light=True, tint=("aqua", "coral", "aqua")[k])
        hamper(m, 2.95, -.4, WALK, 15, "aqua")
    for k in range(3):
        wheels.trolley(m, 11.4 - .32 * k, 7.0, WALK, 2, rust=.35)
    wheels.trolley(m, -12.05, -6.1, 0, 74, rust=.8)
    with m.at(-8.35, 7.2, WALK, turn=180):
        signs_more.sandwich(m, lines=(("TODAY", "butter"), ("2 SLICES + SODA", "chalk"), ("5", "coral")))
    for x in (-10.6, -7.6):
        table(m, x, 6.75)
    with m.at(-1.1, 5.85, WALK):
        gardens.potted(m, "yucca", "concrete", .5, plain=True)
    with m.at(-5.3, 5.85, WALK):
        gardens.potted(m, "croton", "concrete", .5, plain=True)


def table(m, x, y):
    """A round table on a foot and two stools, bolted down since the year they were stolen."""
    with m.at(x, y, WALK):
        rod(m, "gloss", (0, 0, .7), (0, 0, .735), .36, 14, tint="#f0ece0"), rod(m, "iron", (0, 0, 0), (0, 0, .7), .035, 7, tint="charcoal")
        for s in (-1, 1):
            rod(m, "iron", (s * .62, 0, 0), (s * .62, 0, .42), .03, 6, tint="charcoal"), rod(m, "gloss", (s * .62, 0, .42), (s * .62, 0, .47), .17, 10, tint="#c4431f")
