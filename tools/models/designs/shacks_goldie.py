"""GOLDIE'S: the tidy one. Its gable looks down the alley over a real porch, the trim is white, the pies are under glass and even the roof says what there is."""
import math

import numpy as np

from parts import fittings, furniture, gardens, porch, props, rooftop, roofs, wheels, windows
from parts.doors import Door
from parts.windows import Window
from shop.letters import flat, lay, moved, raised
from shop.outline import clip
from shop.solids import beam, box, lathe, panel, plate, rod

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, deck, step, wall

HALF, BACK, TOP, RISE, LINE = 3.62, -3.2, 2.72, 1.62, 3.72          # LINE is where the porch posts stand
POSTS = (-3.56, -1.3, 1.95, 3.56)
WALL, TRIM, DARK = "#ecc95a", "white", "#1f5a43"


def draw(m):
    deck(m, -HALF, HALF, BACK, rim="white", age=.15, tint="#c9dccb")
    step(m, .33, 2.9, tint="#c9dccb")
    shell(m)
    front(m)
    roof(m)
    the_porch(m)
    gable(m)
    on_the_deck(m)
    behind(m)


def shell(m):
    """Fresh yellow boards, white at the corners, a window with flowers on each side."""
    look = dict(clad="lap", tint=WALL, trim=TRIM, age=.12)
    flowers = dict(shutters="louvre", shade=DARK, pitch=.07, trim=TRIM)
    for a, b, x in (((HALF, BACK), (HALF, FRONT), 2.1), ((-HALF, FRONT), (-HALF, BACK), 2.3)):
        wall(m, a, b, TOP, things=[(x, .9, Window(.95, 1.15, "sash", **flowers))], **look)
        with m.along(a, b), m.at(x, -.03, FLOOR + .84):
            gardens.window_box(m, 1.1, "geranium", DARK, plain=True)
    wall(m, (-HALF, BACK), (HALF, BACK), TOP, top=[(HALF, TOP + RISE)], things=[(3.3, 1.05, Window(.9, .8, "sash", trim=TRIM)), (5.3, 0, Door(.86, 2., "panel", DARK, trim=TRIM))], **look)


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    hx, dx = HALF - MIDDLE, HALF - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.fridge, -2.5, -1.8, dict(tint="white")), (oven, -1.65, -.75), (kitchen.shelf, -.6, .7, dict(rows=(kitchen.plates, kitchen.tins, kitchen.plates), stuff="gloss", tint="white")), (clock, .8, 1.15), (kitchen.fryer, 1.25, 2.5, dict(baskets=2))],
              wall="#dfeee6", dado="white", trim=TRIM, top=("marble", "#eef0ea"), legs="brace", lamps=(kitchen.pendants(-1.3, 0, 1.3, tint=DARK),), goods=(_counter,),
              flap=lambda m: windows.awning(m, w + .1, .62, .26, "#d9a520", "white", stripe=.2, valance=.16, z=h + .1))
    wall(m, (HALF, FRONT), (-HALF, FRONT), TOP, things=[(hx, SILL, u), (dx, 0, Door(1.08, 2.04, "glass", DARK, trim=TRIM))], clad="lap", tint=WALL, trim=TRIM, age=.1)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        things.chalk_menu(m, 6.9, 1.82, .5, 1.1, "GOOD DAY", (("KEY LIME PIE", "5"), ("CHOWDER", "7"), ("FRITTERS", "7"), ("SNAPPER", "15"), ("ICED TEA", "3"), ("COLD BEER", "4")), frame="gloss", tint=TRIM, font="hand", slate="#1d4536")


def _counter(m):
    things.spread(m, [(-1.9, things.napkins), (-1.55, things.sauces), (-.95, pie), (-.35, pie), (.3, things.bell), (.8, things.limes, dict(bowl="white", n=9)), (1.35, things.cup, dict(tint="white", straw=DARK)), (1.9, flowers)])


def pie(m, x, y):
    """A key lime pie under a glass dome, two slices gone."""
    lathe(m, "smooth", [(.05, 0), (.03, .02), (.03, .07), (.15, .085), (.15, .095), (0, .095)], x, y, .002, 12, limit=50, tint="white")
    lathe(m, "smooth", [(.105, .1), (.125, .135), (.115, .135), (.11, .128), (0, .128)], x, y, .002, 12, limit=50, sweep=285, tint="#c98d45")
    lathe(m, "smooth", [(.108, .129), (.108, .142), (0, .15)], x, y, .002, 12, limit=50, sweep=285, tint="#f2ecc4")
    for turn in (0, 285):                                                       # where the knife went
        with m.at(x, y, .002, turn=turn):
            panel(m, "smooth", [(0, .1), (.106, .1), (.122, .132), (.108, .142), (0, .15)], (), 0, 9., upright=True, flip=turn > 0, tint="#e6e29a")
    lathe(m, "glass", [(.145, .1), (.145, .2), (.1, .26), (.02, .28), (.02, .3), (0, .305)], x, y, .002, 12, limit=60, tint="#dfeeea", fade=.3)


def flowers(m, x, y):
    """Yellow daisies in a milk jug."""
    lathe(m, "smooth", [(.04, 0), (.055, .04), (.05, .11), (.035, .14), (.045, .17), (.04, .17), (.03, .14), (0, .1)], x, y, .002, 9, limit=60, tint="white")
    for k in range(7):
        a, far = k * 2.4, .035 + .05 * (k % 3) / 2
        tip = (x + far * 1.7 * math.cos(a), y + far * 1.7 * math.sin(a), .29 + .03 * (k % 3))
        rod(m, "smooth", (x + .01 * math.cos(a), y, .1), tip, .004, 3, end="none", tint="green")
        lathe(m, "smooth", [(0, -.006), (.036, .008), (.014, .012), (0, .022)], *tip, 7, limit=100, tint="#f0c62e")


def oven(m, x0, x1):
    """A white stove with a pie behind its window and a kettle on top."""
    low = kitchen.LOW
    box(m, "gloss", (x0, -.62, low), (x1, -.02, -.1), bevel=.02, hide="bf", tint="white")
    box(m, "gloss", (x0, -.1, -.1), (x1, -.02, .2), bevel=.015, hide="bf", tint="white")
    mid = (x0 + x1) / 2
    for x in (mid - .2, mid + .2):
        lathe(m, "iron", [(.1, 0), (.1, .012), (.04, .012), (0, .006)], x, -.36, -.1, 10, tint="charcoal")
    lathe(m, "chrome", [(.1, 0), (.115, .03), (.09, .13), (.03, .16), (.02, .19), (0, .195)], mid + .2, -.36, -.085, 10, limit=60, tint="silver")
    for k in range(5):
        with m.at(x0 + .12 + k * .17, -.105, .08, tip=90):
            lathe(m, "chrome", [(.022, 0), (.02, .02), (0, .022)], 0, 0, 0, 7, tint="silver")
    for z, tint, words in ((.62, DARK, "BE NICE"), (.95, "#d9a520", "PIE HELPS")):
        box(m, "gloss", (x0 + .05, -.03, z - .12), (x1 - .05, -.006, z + .12), bevel=.006, hide="f", tint=tint)
        box(m, "smooth", (x0 + .1, -.034, z - .08), (x1 - .1, -.03, z + .08), bevel=0, hide="f", tint="chalk")
        flat(m, "smooth", [(DARK, moved(lay(words, "hand", fit=(.52, .09), fine=.04), mid, z))], -.0365)


def clock(m, x0, x1, z=1.02):
    """A round clock, always ten past lunch."""
    with m.at((x0 + x1) / 2, -.006, z, tip=90):
        r = (x1 - x0) / 2
        lathe(m, "gloss", [(r, 0), (r, .04), (r * .88, .045), (r * .86, .03)], 0, 0, 0, 18, limit=60, tint=DARK)
        lathe(m, "smooth", [(r * .87, .03), (0, .03)], 0, 0, 0, 18, tint="white")
        for turn, long in ((200, .6), (62, .78)):
            with m.at(0, 0, .034, turn=turn):
                box(m, "smooth", (-.006, 0, 0), (.006, r * long, .003), bevel=0, hide="b", tint="black")


# the roof and its porch ---------------------------------------------------------------------------------------

def roof(m):
    long = LINE + .1 - BACK
    with m.at(0, (LINE + .1 + BACK) / 2, turn=90):
        slopes = roofs.gable(m, long, 2 * HALF, TOP, RISE, roofs.Style("crimp", tint="#aebcb4", trim=TRIM, under="haint", age=.3, open_=False), over=.32, rake=.3)
        _for_the_sky(m, slopes[0])
        rooftop.spread(m, slopes[0], "crimp", ["vent"], avoid=[(3.8, 2.1, 5., 2.9)])
        rooftop.spread(m, slopes[1], "crimp", ["heater", "stack"])
    with m.at(0, LINE + .1, TOP + RISE + .12):
        rooftop.vane(m, "fish", h=.62, size=.55, tint="#c9962a")


def _for_the_sky(m, slope):
    """What she sells, in letters a pilot can read. Her brother did this too."""
    with roofs.laid(m, slope), m.at(3.8, 2.1, .0145, tip=-90):
        flat(m, "wallpaint", [(DARK, lay("PIE", "slab", fit=(4.6, 2.5), fine=.03))], 0, fade=.95)


def the_porch(m):
    """White posts, a beam, pickets with flowers on them, a lamp, and the sky-blue boards overhead."""
    m.quads("paint", [[(-HALF, FRONT, TOP - .02), (HALF, FRONT, TOP - .02), (HALF, LINE, TOP - .02), (-HALF, LINE, TOP - .02)][::-1]], tint="haint")
    for x in POSTS:
        porch.column(m, x, LINE, FLOOR, TOP - .2, "turned", .13, tint=TRIM)
        for way in (-1, 1):
            if abs(x + way * .4) < 3.6:
                porch.bracket(m, x + way * .06, LINE, TOP - .2, (way, 0), .36, "curve", tint=TRIM)
    beam(m, "gloss", (-HALF - .05, LINE, TOP - .1), (HALF + .05, LINE, TOP - .1), .12, .2, bevel=.008, tint=TRIM)
    for x in (-HALF + .06, HALF - .06):
        beam(m, "gloss", (x, FRONT, TOP - .1), (x, LINE, TOP - .1), .1, .2, bevel=.006, tint=TRIM)
    for a, b in ((0, 1), (2, 3)):
        porch.rail(m, (POSTS[a] + .07, LINE, FLOOR), (POSTS[b] - .07, LINE, FLOOR), "picket", .88, tint=TRIM, top=DARK)
    things.party_lights(m, [(HALF - .1, LINE - .2, TOP - .24), (.3, LINE - .2, TOP - .2), (-HALF + .1, LINE - .2, TOP - .24)], .16, ("#ffd59a",), .46)
    for x in (-2.43, .33, 2.75):
        gardens.hanging_basket(m, x, LINE - .02, TOP - .2, "geranium" if x != .33 else "fern", .3, .36, plain=True)


def gable(m):
    """The gable over the porch: dark boards, the name in gold, and a scalloped edge that took her brother all winter."""
    with m.along((HALF, LINE), (-HALF, LINE)):
        mid = HALF
        plate(m, "gloss", [(.05, TOP), (2 * HALF - .05, TOP), (mid, TOP + RISE - .03)], .03, y=-.0, tint=DARK)
        face = np.array([(.1, TOP + .01), (2 * HALF - .1, TOP + .01), (mid, TOP + RISE - .06)])
        for k in range(-5, 6):
            a = [math.radians(90 + 16 * k + s * 3.6) for s in (-1, 1)]
            ray = clip(np.array([(mid, TOP + .01), *[(mid + 9 * math.cos(t), TOP + .01 + 9 * math.sin(t)) for t in a]]), face)
            m.put("gloss", np.stack([ray[:, 0], np.full(len(ray), -.0035), ray[:, 1]], -1), [(0, j, j + 1) for j in range(1, len(ray) - 1)], np.repeat([[0, -1., 0]], len(ray), 0), ray, tint="#2f7a58")
        words = lay("Goldie's", "lobster", fit=(4.1, .84), fine=.018)
        flat(m, "gloss", [("#123a2b", moved(words, mid + .04, TOP + .5))], -.011)
        raised(m, "gloss", moved(words, mid, TOP + .55), .05, -.012, "#e0a92c", edge="#8a5f16")
        for s in (-1, 1):
            _scallops(m, mid, s)


def _scallops(m, mid, s, n=15):
    """Round tongues sawn along the underside of a gable board."""
    k = RISE / HALF
    a, b = np.array([HALF + .24, TOP - .24 * k]), np.array([.05, TOP + RISE - .02])
    way = (b - a) / n
    down = np.array([way[1], -way[0]]) / np.linalg.norm(way)
    down = down if down[1] < 0 else -down
    line = [b, a]
    for j in range(n):
        for t in np.linspace(0, math.pi, 6)[:-1]:
            line.append(a + way * (j + .5 - .5 * math.cos(t)) + down * (.07 + .1 * math.sin(t)))
    line.append(b + down * .07)
    out = np.array([(mid + s * x, z) for x, z in line])
    plate(m, "gloss", out if s < 0 else out[::-1], .02, y=-.345, limit=30, tint=TRIM)


# the deck and the back ----------------------------------------------------------------------------------------

def on_the_deck(m):
    for x in (-2.56, -1.28, 0, 1.28):
        with m.at(x, 2.25, FLOOR):
            stool(m)
    furniture.cafe_table(m, -2.85, 2.95, FLOOR, r=.36, tint="white", cover="gingham")
    for x, y, t in ((-3.3, 2.5, 50), (-2.3, 3.28, -125)):
        props.prop(m, "chair_white", x, y, FLOOR, turn=t, light=True)
    with m.at(-2.85, 2.95, FLOOR + .76):
        flowers(m, .05, .05), things.cup(m, -.14, .05, "white", DARK)
    with m.at(3.15, 3.3, FLOOR):
        gardens.potted(m, "croton", plain=True)
    with m.at(1.95, 1.62, FLOOR):
        gardens.potted(m, "geranium", plain=True)
    fittings.door_mat(m, DOOR, 1.72, FLOOR)


def stool(m):
    """A chrome stool with a round yellow seat."""
    lathe(m, "chrome", [(.19, 0), (.19, .012), (.06, .04), (.026, .07), (.026, .66)], seg=12, limit=50, tint="silver")
    lathe(m, "chrome", [(.15, .24), (.165, .25), (.15, .26), (.135, .25), (.15, .24)], seg=12, limit=90, tint="silver")
    for k in range(3):
        rod(m, "chrome", (0, 0, .25), (.15 * math.cos(k * 2.094), .15 * math.sin(k * 2.094), .25), .008, 4, end="none", tint="silver")
    lathe(m, "chrome", [(.03, .63), (.17, .655), (.178, .69)], seg=14, limit=50, tint="silver")
    lathe(m, "plastic", [(.178, .688), (.186, .705), (.17, .735), (.1, .75), (0, .752)], seg=14, limit=60, tint="#e0a92c")


def behind(m):
    """Pies cooling over the herbs and the cat thinking about it, the tins on their nails, the bicycle that takes them round, the bins with their lids on."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        with m.at(3.4, -.22, FLOOR):
            box(m, "paint", (-.85, -.2, .4), (.85, .18, .44), bevel=.005, tint=TRIM)
            for x in (-.78, .78):
                box(m, "paint", (x - .03, -.17, 0), (x + .03, .16, .4), bevel=0, hide="bt", tint=TRIM)
        _cooling(m, 3.3, FLOOR + .93)
        _tins(m, .62, 2.2)
        things.poster(m, HALF - .1, TOP + .36, 2.3, .8, (("Pie is round", "lobster", .22, DARK), ("the front", "lobster", .22, DARK)), "#f6efdc", y=-.045, stuff="paint", edge="#d9a520", fine=.035)
        things.meter(m, 6.62, 1.72, 2.9)
        fittings.cable(m, (6.62, -.045, 2.89), (4.15, -.06, 3.88), .1, n=6)
        fittings.gas_bottles(m, 4.55, 0, FLOOR, n=1, cage=False)
    for k, plant in enumerate(("rosemary", "basil", "basil", "rosemary")):
        with m.at(-.92 + .33 * k, BACK - .24, FLOOR + .44):
            _herb(m, k)
    props.prop(m, "cat", .42, BACK - .25, FLOOR + .44, turn=100, light=True)
    wheels.bicycle(m, -2.5, BACK - .5, FLOOR, 180, DARK, lean=-10, stand=False, basket="wicker", rack="crate", seat="umber", plain=True)
    for x, paint in ((2.75, "green"), (3.3, "slate")):
        _bin(m, x, -3.58, paint)


def _cooling(m, x, z):
    """Three pies on a shelf under the kitchen window."""
    box(m, "paint", (x - .62, -.34, z - .03), (x + .62, -.03, z), bevel=.005, tint=TRIM)
    for s in (-.5, .5):
        beam(m, "paint", (x + s, -.03, z - .26), (x + s, -.3, z - .035), .035, .05, tint=TRIM)
    for k in range(3):
        with m.at(x + (k - 1) * .4, -.19, z, turn=m.rnd(0, 90)):
            lathe(m, "zinc", [(.1, 0), (.14, .036)], seg=12, limit=40, tint="silver")
            lathe(m, "smooth", [(.136, .034), (.146, .046), (.122, .054), (.116, .04), (0, .044)], seg=12, limit=60, tint="#cf9448")
            lathe(m, "gloss", [(.117, .045), (0, .047)], seg=12, tint=("#7d1f2c", "#c8a13a", "#7d1f2c")[k])
            for at in (-.06, 0, .06):
                long = math.sqrt(.12 ** 2 - at ** 2)
                box(m, "smooth", (-long, at - .012, .044), (long, at + .012, .054), bevel=0, hide="blr", tint="#d9a257")
                box(m, "smooth", (at - .012, -long, .044), (at + .012, long, .057), bevel=0, hide="bfk", tint="#d9a257")


def _tins(m, x, z):
    """Her pie tins, washed and hung up on nails to dry."""
    for k in range(7):
        row = k // 4
        with m.at(x + .17 * row + (k - 4 * row) * .36, -.03, z - .33 * row + m.rnd(-.012, .012), tip=84):
            lathe(m, "chrome", [(.1, 0), (.15, .032), (.132, .035), (.1, .005), (0, .005)], seg=11, limit=50, tint="silver")


def _herb(m, k):
    """A herb in a clay pot."""
    lathe(m, "terracotta", [(.06, 0), (.085, .12), (.095, .12), (.095, .15), (.08, .15), (0, .13)], seg=10, limit=60)
    for j in range(7):
        a, far = j * 2.4 + k, .035 + .03 * (j % 3)
        lathe(m, "smooth", [(0, 0), (.045, .05), (.03, .11), (0, .14)], far * math.cos(a), far * math.sin(a), .12 + .02 * (j % 3), 5, limit=120, tint=("green", "sage", "#5f8f3a")[(j + k) % 3], vary=.1)


def _bin(m, x, y, paint):
    lathe(m, "zinc", [(.2, 0), (.235, .55), (.245, .56), (.245, .58)], x, y, FLOOR, 12, limit=40, tint="silver")
    lathe(m, "zinc", [(.255, .56), (.255, .6), (.15, .66), (.03, .67), (.03, .7), (0, .7)], x, y, FLOOR, 12, limit=50, tint=paint)
