"""What lies about the houses for two families: by the front doors, in the yards, on the walls. The houses themselves are in neighbours_duplex.py.

The functions that take (m, long) draw in the frame of half a front wall: the window is about 2.5 and the door about 5.0 along it, and outside is -y.
"""
import numpy as np

from parts import animals, beach, cloth, fittings, furniture_light, games, gardens, household, household_more, lamps, props, rooftop, signs_more, street, trades, wear, wheels, yard_fences
from parts.signs import lettered
from parts.site import boarded_up, mattress
from shop import letters as writing
from shop.letters import lay
from shop.solids import beam, box, lathe, rod, tube

from .neighbours import PINE

LAMP = 2.15


def porch_light(m, x=4.25, tint="white", cage=False):
    lamps.bulkhead(m, x, 0, LAMP, cage=cage, plain=True, tint=tint)


# the feud ---------------------------------------------------------------------------------------------------

def her_front(m, long):
    """The tidy half: a box of geraniums, a brass number, a mat that says nothing."""
    porch_light(m), fittings.house_number(m, 5.75, 0, 1.75, "20 A", .15, tint="#8a6a2c", kind="bare")
    with m.at(2.5, -.02, .93):
        gardens.window_box(m, 1.8, "geranium", "#f4efe2")


def the_other_front(m, long):
    """The other half: a rusty number, a fish, a board that is meant for next door."""
    porch_light(m, cage=True), fittings.house_number(m, 5.75, 0, 1.75, "20 B", .15, tint="#5a3a2a", kind="bare")
    with m.at(.75, -.01, 1.75, lean=0):
        lettered(m, (("I CAN HEAR", "marker", "#f4efe2", 0, .1, .72, .15), ("YOUR TV", "marker", "#f4efe2", 0, -.1, .6, .17)), .86, .5, tint="#b5473c", thick=.02)


def feud(m):
    """Left: gnomes drawn up along the line, a clipped hedge. Right: the cock, a hammock, a moped in pieces, plants that grow over to annoy her."""
    for k in range(5):
        props.prop(m, "gnome", -2.1, 5.3 + .27 * k, .0, -90 + m.rnd(-12, 12), light=True)
    plants_row(m, -5.3, -2.6, 5.35)
    furniture_light.chair(m, -5.6, 5.45, .0, 0, "#f4efe2", "garden", pad="#b5473c"), household.door_mat(m, -6.6, 5.35, .12), household.broom(m, -7.6, 5.28, .0, 0, 10, straw=True)
    with m.along((4.8, 5.), (-1.6, 5.)):
        sofa_outside(m)
    animals.hen(m, .9, 6.3, 0, 50, "pecking", "barred"), animals.cock(m, -1.6, 6.05, 2.23, 60, "crowing")
    wheels.moped(m, 3.9, 5.75, 0, 96, "#3f6f78", rust=.7, plain=True), props.prop(m, "toolbox", 3.1, 6.0, 0, 30, light=True)
    for x, y, what in ((.95, 5.35, "areca"), (-1.1, 5.45, "croton"), (4.4, 5.3, "aloe")):
        with m.at(x, y, 0 if what != "croton" else .12):
            gardens.potted(m, what, plain=True)
    household.door_mat(m, -.2, 5.35, .12, tint="#3f6f78"), street.wheelie_bin(m, 5.15, -3.2, .07, -88, "#3b5a46", number="20 B"), street.wheelie_bin(m, -4.35, -5.33, 0, 180, "#3b5a46", number="20 A")
    props.pile(m, ("tyre", "bucket", "crate_plastic", "drum_rust"), 3.9, -5.55, 0, 1.2, light=True)
    with m.along((-8., -5.), (4.8, -5.)):
        fittings.meter(m, 6.0, 0, 1.4, top=2.6, foot=.1, plain=True, head=False), fittings.meter(m, 6.75, 0, 1.4, top=2.6, foot=.1, plain=True, head=False)


def plants_row(m, x0, x1, y):
    """Plants in a row with a stone before each, all the same height, because she measures."""
    for x in np.arange(x0, x1, .55):
        with m.at(x, y):
            gardens.potted(m, "periwinkle", plain=True)


def sofa_outside(m):
    """A sofa out of doors under the window, facing the street."""
    with m.at(2.5, -.5, 0, turn=180):
        furniture_light.sofa(m, 0, 0, .0, 1.9, 0, "#d9683f", "bare", pillows=("#e0b32f",))


# the barber -------------------------------------------------------------------------------------------------

def barber_wall(m, long):
    """His sign, his prices, a mirror by the door, and the pole that says it in every language."""
    signs_more.painted(m, "BARBER", 2.5, 2.42, .3, "motel", "#2f8f96", left=1.)
    lamps.bulkhead(m, 4.1, 0, 2.3, cage=False, plain=True)
    with m.at(6.05, -.01, 1.5):
        lettered(m, (("CUT 15", "hand", "#f2ecd9", 0, .2, .4, .12), ("FADE 20", "hand", "#f2ecd9", 0, .02, .42, .12), ("SHAVE 10", "hand", "#f2ecd9", 0, -.16, .44, .12)), .56, .7, tint="#2b3436", rim="#c98a3c", thick=.02)
    pole(m, 4.25, 1.35)
    with m.at(1.0, -.012, 1.35):
        box(m, "varnish", (-.32, -.03, -.45), (.32, .012, .45), bevel=.008, hide="f", tint="#8a5a34"), box(m, "chrome", (-.27, -.034, -.4), (.27, -.03, .4), bevel=0, hide="f")


def pole(m, x, z):
    """Red, white and blue going up in a glass tube between two caps."""
    with m.at(x, -.13, z):
        t = np.linspace(0, 1, 13)
        for k, tint in enumerate(("#b5342c", "#f0ece0", "#2f5f9e", "#f0ece0")):
            strip = [[(.062 * np.cos(2 * np.pi * (1.6 * u + (k + s) / 4)), .062 * np.sin(2 * np.pi * (1.6 * u + (k + s) / 4)), .55 * u) for s in (0, .5, 1)] for u in t]
            m.grid("gloss", strip, tint=tint)
        for z0 in (-.09, .55):
            lathe(m, "chrome", [(0, z0), (.075, z0), (.085, z0 + .03), (.075, z0 + .09), (0, z0 + .12)], seg=12)
        box(m, "chrome", (-.02, .05, -.05), (.02, .13, 0), bevel=0), box(m, "chrome", (-.02, .05, .57), (.02, .13, .62), bevel=0)


def quiet_wall(m, long):
    porch_light(m), fittings.house_number(m, 5.8, 0, 1.7, "34", .2, tint="#2f8f96", kind="bare")
    with m.at(2.5, -.02, .93):
        gardens.window_box(m, 1.8, "periwinkle", "#2f8f96", plain=True)


def barber(m):
    """The chair on the porch, one for whoever waits, a radio, a cabinet; on the right only plants, clipped."""
    chequered(m)
    trades.barber_chair(m, -4.1, 6.0, .12, 25, "#a53a30")
    props.prop(m, "crate_chest", -5.35, 5.35, .12, 0, light=True), props.prop(m, "radio", -5.35, 5.35, .583, 12, light=True)
    for x, t in ((-2.3, 14), (-2.95, -8)):
        furniture_light.chair(m, x, 5.4, .12, t, "#2f8f96", "garden")
    household.broom(m, -7.35, 5.3, .12, 0, 9), household.door_mat(m, -6.6, 5.35, .12), household.door_mat(m, -.2, 5.35, .12)
    for x in (.95, 1.75, 2.55, 3.35, 4.15):
        with m.at(x, 5.4):
            gardens.potted(m, "aloe" if x in (1.75, 3.35) else "croton", plain=True)
    with m.at(4.75, 5.6):
        signs_more.sandwich(m, lines=(("OPEN", "butter"), ("WALK IN", "chalk"), ("NO POLITICS", "chalk")), turn=180)
    wheels.bicycle(m, 5.3, -2.3, .07, 88, "#a53a30", plain=True, basket="wicker"), street.wheelie_bin(m, 4.15, -5.33, 0, 176, "#3b5a46", number="34")
    furniture_light.round_table(m, -3.2, -5.75, 0, .34, .72, "#f2ecd9", things=2), furniture_light.chair(m, -3.85, -5.75, 0, -90, "#2f8f96", "slats"), furniture_light.chair(m, -2.55, -5.7, 0, 96, "#2f8f96", "slats")
    with m.along((-8., -5.), (4.8, -5.)):
        fittings.meter(m, 6.0, 0, 1.4, top=2.6, foot=.1, plain=True, head=False), fittings.meter(m, 6.75, 0, 1.4, top=2.6, foot=.1, plain=True, head=False)


def chequered(m):
    """The barber's floor, laid in black and cream, between the two steps."""
    box(m, "concrete", (-5.75, 5.0, -.3), (-1.65, 6.46, .1), bevel=.015, hide="b", tint="#d8d2c0")
    for i in range(8):
        for j in range(2):
            x, y = -5.6 + .48 * i, 5.45 + .48 * j
            m.quads("gloss", [[(x, y, .104), (x + .46, y, .104), (x + .46, y + .46, .104), (x, y + .46, .104)]], tint="#33393a" if (i + j) % 2 else "#e9e2cf", vary=.06)


# after the storm --------------------------------------------------------------------------------------------

def given_up(m, long):
    """The half that nobody came back to: a cross on the door, as the searchers left it, and a notice."""
    with m.at(5., -.06, 1.2):
        for s in (-1, 1):
            beam(m, "paint", (-.3, 0, -.36 * s), (.3, 0, .36 * s), .055, .004, up=(0, -1, 0), bevel=0, tint="#c8502a")
    signs_more.notice(m, "notice", 5.75, 1.6, .26, hold="paper", y=-.01)
    with m.at(2.5, -.076, 1.55):
        letters(m, "AT MY SISTER'S", 1.6, .18, "#3a3a38")


def letters(m, text, wide, high, tint):
    """Words sprayed on plywood."""
    writing.flat(m, "paint", [(tint, lay(text, "marker", fit=(wide, high), fine=.05))], y=0.)


def still_here(m, long):
    porch_light(m, cage=True), fittings.house_number(m, 5.75, 0, 1.75, "8", .18, tint="#3a3a38", kind="bare")


def planked(m, u):
    """Plywood, with what they sprayed on it for the helicopter."""
    boarded_up(m, 0, 0, u.w + .02, u.h + .02, -.05, kind="ply")
    with m.at(0, -.076, u.h / 2 + .02):
        letters(m, "STILL HERE", 1.75, .5, "#b5342c")


def propped(m, x, y):
    """A post of the carport: one pipe still stands, for the other two lengths of timber do."""
    if y > 0:
        for s in (-.07, .07):
            beam(m, "bare", (x + s, y - .5 * (s > 0), .05), (x + s, y, 2.46), .05, .1, up=(0, 1, 0), bevel=0, tint=PINE)
    else:
        rod(m, "steel", (x, y, .0), (x, y, 2.5), .045, 10, tint="#9fa6a0")


def tarpaulin(m, slopes):
    """Over the front left corner of the roof, laid on both slopes and over the hip between them, with laths nailed along it."""
    eave = [np.array(p, float) for p in slopes[0]]
    low, high = eave[1], eave[2]
    along, side = (eave[0] - low) / np.linalg.norm(eave[0] - low), np.array([0, -1., 0])
    hip = high - low
    n = np.cross(hip, along)
    n = n / np.linalg.norm(n) * np.sign(n[2])
    left = np.cross(side, hip)
    left = left / np.linalg.norm(left) * np.sign(left[2])
    for way, out, far in ((along, n, 5.2), (side, left, 3.6)):
        sheet_on(m, lambda v: low + hip * v, way, out, lambda v: min(far, 9. * (1 - v)))


def sheet_on(m, foot, way, out, far):
    """The tarpaulin on one of the slopes: foot tells where the hip is at a height v, and far how wide the sheet is there."""
    rows = [[foot(v) + (way * far(v) * u + out * (.05 + .022 * m.rnd(-1, 1) * (u < 1)) if u else np.array([0, 0, .075])) for u in np.linspace(0, 1, 8)] for v in np.linspace(-.02, .78, 7)]
    cloth.sheet(m, rows[::-1], "tarp", "#7f9a7c")
    for v in (.12, .4, .7):
        a = foot(v) + out * .085
        beam(m, "bare", a + way * .15, a + way * (far(v) - .1), .05, .025, up=out, bevel=0, cut=3., tint=PINE)
    for u, v in ((.95, .05), (.97, .3), (.95, .55), (.5, .03), (.5, .35)):
        x, y, z = foot(v) + way * far(v) * u + out * .09
        with m.at(x, y, z, turn=m.rnd(0, 90)):
            cloth.sack(m, tint="#b9ab88", plain=True) if v < .5 else rooftop.tyre(m, plain=True)


def storm(m):
    """Left: what was in the house, dragged out wet. Right: how they live now, with a generator, a cool box, sandbags at the door."""
    furniture_light.sofa(m, -4.5, 5.6, 0, 2., 8, "#8a7a5c", "bare"), household_more.fridge(m, -2.6, 5.7, 0, 20, "cream", notes=0, rust=.9)
    household_more.wreckage(m, -3.3, 5.75, 0, 4, 1.5, 14, ("#a9b7b4", "white", "#8f8b80", None), 2)
    with m.at(-5.6, 5.4, 0):
        wet_mattress(m)
    props.pile(m, ("chair_white", "tv", "carton", "binbag", "binbag", "drum_plastic"), -1.9, 5.7, 0, .9, .8, light=True)
    sandbags(m)
    props.prop(m, "generator", 3.6, 5.6, 0, 8, light=True), props.prop(m, "jerrycan", 4.3, 5.5, 0, 40, light=True), household.coolbox(m, 1.0, 5.5, 0, 12, "#b5342c")
    furniture_light.chair(m, 1.9, 5.75, 0, -8, "#d8d5c8", "folding"), furniture_light.chair(m, 2.7, 5.7, 0, 14, "#c9a23a", "folding")
    tube(m, "rubber", [(3.3, 5.5, .15), (2.9, 5.2, .02), (1.2, 5.15, .02), (.35, 5.05, .05), (.3, 5.02, .18)], .012, 5, tint="#c8702e")
    old_sheets(m), street.wheelie_bin(m, -7.5, -5.33, 0, 172, "#4c5358", ajar=24, number="8"), props.pile(m, ("drum_rust", "tyre", "tub", "chair_plastic"), 2.9, -5.5, 0, 1.3, .8, light=True)
    with m.along((-8., -5.), (4.8, -5.)):
        fittings.meter(m, 6.0, -.014, 1.4, top=2.6, foot=.1, plain=True, head=False)


def wet_mattress(m):
    with m.along((1., 0), (-1., 0)):
        mattress(m, 1., 0, -.0, lean=14., tint="#b5a98a")


def sandbags(m):
    """Sandbags across the step, three high, with a gap one climbs over."""
    cloth.sandbags(m, (-1.05, 6.12), (.65, 6.12), 2, 0, "#b9ab88")


def old_sheets(m):
    """Sheets of the carport's old roof, folded by the wind, against the end wall."""
    with m.along((-8., 2.2), (-8., -2.2)), m.at(0, -.55, 0, tip=-13):
        for k, (x, tint) in enumerate(((1.0, "#9fa6a0"), (2.0, "#b08a6a"), (2.7, "#8fa39a"))):
            with m.at(x, -.05 * k, 0, lean=(4, -7, 11)[k]):
                m.both("seam", [[(u, .018 * (-1) ** i + .12 * (z / 2.3) ** 3 * (k - 1), z) for i, u in enumerate(np.linspace(-.42, .42, 15))] for z in (0, .8, 1.6, 2.3)], tint=tint)


# the children -----------------------------------------------------------------------------------------------

def chalked(m, long):
    """As far up as a child of seven reaches, the wall has been drawn on."""
    porch_light(m), fittings.house_number(m, 5.8, 0, 1.75, "61", .18, tint="#3f7fa8", kind="bare")
    signs_more.mural(m, "fish", 1., .75, .75, left=.9), signs_more.mural(m, "turtle", 3.85, .62, .6, left=.85)


def grandmother(m, long):
    porch_light(m), fittings.house_number(m, 5.8, 0, 1.75, "63", .18, tint="#f1e9d6", kind="bare")


def goal(m, long):
    """A goal in white paint over the whole end of the house, and the marks of the ball."""
    for a, b in (((3.4, .15), (3.4, 2.35)), ((6.6, .15), (6.6, 2.35)), ((3.35, 2.35), (6.65, 2.35))):
        beam(m, "paint", (a[0], -.003, a[1]), (b[0], -.003, b[1]), .11, .004, up=(0, -1, 0), bevel=0, cut=.6, tint="#f4f0e4")
    for _ in range(7):
        wear.stain(m, "blot", m.rnd(3.7, 6.3), m.rnd(.6, 2.3), .24, .24, .5, y=-.006)


def children(m):
    """A pool for paddling, a tricycle, a ball in the goal's mouth, a hoop over the car, chain link along the yard; and his grandmother's chair, from which one sees it all."""
    beach.paddling_pool(m, -4.2, 5.74, 0, .72)
    props.prop(m, "ball", -9., .4, 0, size=1.1, tint="#f0ece0"), props.prop(m, "ball", 2.0, 6.75, 0, tint="#d9683f", size=.9), tricycle(m, -2.2, 6.1, 35)
    with m.along((8., 4.9), (4.8, 4.9)):
        games.hoop_board(m, 1.6, 2.75, -.1, ink="#3f7fa8", w=.95), box(m, "bare", (1.15, -.095, 2.45), (2.05, -.06, 3.05), bevel=0, tint="#b9a581")
    with m.at(1.05):
        lemonade(m)
    hopscotch(m), household_more.washer(m, -6.0, -5.4, 0, 180, rust=.4), household.pail(m, -5.55, -5.75, 0, 20, full="#9fc4cf"), props.prop(m, "crate_plastic", -3.75, -5.4, 0, 8, light=True)
    furniture_light.rocker(m, 1.2, 5.6, 0, 8, "#f1e9d6", "#3f7fa8"), household.pail(m, 1.9, 5.5, 0, 0, full="#8a7a5c"), household.door_mat(m, -.2, 5.35, .12), household.door_mat(m, -6.6, 5.35, .12)
    for x, plant in ((3., "hibiscus"), (3.8, "aloe"), (4.4, "croton")):
        with m.at(x, 5.4):
            gardens.potted(m, plant, plain=True)
    household_more.sandals(m, -7.4, 5.35, .0, 170, "#d9683f", n=3), wheels.bicycle(m, -7.0, -5.5, 0, 4, "#8fbf3f", plain=True, size=.75), street.wheelie_bin(m, 5.15, -3.2, .07, -88, "#2f5b94", number="61")
    yard_fences.chainlink(m, ((7.95, -4.45), (4.85, -4.45)), 1.25, barbs=0, signs=0, plain=True, tint="#a9aca8")
    cloth.washing(m, (4.9, -4., 1.95), (7.9, -4., 1.95), what=("shirt", "shorts", "shorts", "towel"), full=.9)
    with m.along((-8., -5.), (4.8, -5.)):
        fittings.meter(m, 6.0, 0, 1.4, top=2.6, foot=.1, plain=True, head=False), fittings.meter(m, 6.75, 0, 1.4, top=2.6, foot=.1, plain=True, head=False)


def lemonade(m):
    """Two crates, a board, a jug: business is slow."""
    for x in (2.9, 3.7):
        props.prop(m, "crate_plastic", x, 6.22, 0, 8, light=True), props.prop(m, "crate_plastic", x, 6.22, .25, -5, light=True)
    box(m, "bare", (2.55, 5.97, .5), (4.05, 6.47, .54), bevel=.004, tint="#d8c4a0"), props.prop(m, "jug", 3.0, 6.22, .54, 20, light=True)
    for k in range(4):
        lathe(m, "gloss", [(.025, 0), (.034, .1), (0, .1)], 3.3 + .1 * k, 6.22 + .04 * (k % 2), .54, 7, tint=("#e8d24a", "#f4efe2")[k % 2])
    with m.along((4., 6.5), (2.6, 6.5)), m.at(.7, 0, .28):
        lettered(m, (("LEMONADE", "hand", "#c8382c", 0, .06, 1.1, .2), ("50 CENTS EACH", "hand", "#3f7fa8", 0, -.11, 1., .1)), 1.25, .42, tint="#e8dfc4", thick=.01, back=True)


def hopscotch(m):
    """Chalked where the car stands by day."""
    for k, x in enumerate((0, 0, -.22, .22, 0, -.22, .22)):
        y = 3.9 - .42 * (0, 1, 2, 2, 3, 4, 4)[k]
        lines = [(-.2, -.21, .2, -.19), (-.2, .19, .2, .21), (-.21, -.2, -.19, .2), (.19, -.2, .21, .2)]
        m.quads("paint", [[(6.4 + x + p, y + q, .0745 + .0002 * k) for p, q in ((a, b), (c, b), (c, d), (a, d))] for a, b, c, d in lines], tint="#e9e6dc")


def tricycle(m, x, y, turn):
    """Red, its tassels gone."""
    with m.at(x, y, 0, turn=turn):
        beam(m, "gloss", (0, .28, .42), (0, -.28, .2), .04, .04, tint="#c8382c"), rod(m, "gloss", (0, .3, .13), (0, .24, .58), .014, 6, tint="#c8382c"), rod(m, "chrome", (-.17, .22, .58), (.17, .22, .58), .011, 6)
        rod(m, "chrome", (-.2, -.28, .09), (.2, -.28, .09), .01, 6), box(m, "gloss", (-.09, -.16, .31), (.09, .06, .35), bevel=.012, tint="#2b2a28")
        for a, b, r in ((0, .3, .16), (-.2, -.28, .1), (.2, -.28, .1)):
            with m.at(a, b, r), m.facing((0, 0, 0), (0, 0, 1), (1, 0, 0)):
                lathe(m, "rubber", [(0, -.012), (r * .8, -.014), (r, -.016), (r, .016), (r * .8, .014), (0, .012)], seg=14, tint="#3a3836")
