"""The gate. One pier is the old one of coral stone, with the king's arms chiselled off; a truck took the other, and it was cast again in concrete. The leaves are cut
from the side of a ship that was broken up on Isla Rosa: her name was La Paciencia, and the cut goes through the middle of it."""
import math

import numpy as np

from parts import fittings, household, lamps, props, steel, steel_more, yard_more
from parts.wear import band, stain
from shop.letters import flat, lay, moved, raised
from shop.solids import beam, box, floor, lathe, plate, rod, sweep, tube

from . import fights_round as rounds
from . import fortress_walls as w

HALF, INNER, DEEP, TOP = 6.5, 4.3, .8, 5.8          # the piers: outer and inner side, half their depth, where the coping begins
LEAF, LOW, HIGH = 4.2, .1, 3.6
SWING = math.radians(62)
SHIP, BOOT, BOTTOM = "#3a6a8c", "#ded7c3", "#8f4334"          # her side, the white line, what was under water
WATER = 1.15


def gate(m):
    old_pier(m)
    new_pier(m)
    for s in (1, -1):
        leaf(m, s)
    bridge(m)
    landing(m)
    threshold(m)
    on_the_piers(m)
    yard_side(m)


# piers --------------------------------------------------------------------------------------------------------

def faces(x0, x1):
    """The four walls of a pier, each as its two ends, seen from outside from left to right: front, left end, back, right end."""
    d = DEEP
    return [((x1, d), (x0, d)), ((x0, d), (x0, -d)), ((x0, -d), (x1, -d)), ((x1, -d), (x1, d))]


def coping(m, x0, x1, tint, stuff="stone"):
    """A slab with a weathered top and a groove under its edge where the rain lets go."""
    x, d = (x0 + x1) / 2, DEEP + .2
    half = (x1 - x0) / 2 + .2
    ring = [(half, d), (-half, d), (-half, -d), (half, -d)]
    with m.at(x, 0, TOP):
        sweep(m, stuff, [(-.3, 0), (-.05, 0), (-.05, .03), (-.02, .03), (-.02, 0), (0, .01), (.0, .2), (-.03, .24), (-.45, .3)], [(*p, 0) for p in ring], closed=True, ring_closed=False, tint=tint)
        floor(m, stuff, [(half - .44, d - .44), (-half + .44, d - .44), (-half + .44, -d + .44), (half - .44, -d + .44)], .298, tint=tint)


def old_pier(m):
    """Coral stone from the ground to the coping, squared blocks at its corners, and over the lamp a stone that somebody took a chisel to."""
    x0, x1 = INNER, HALF
    ring = [(x1 - .04, DEEP - .04), (x0 + .04, DEEP - .04), (x0 + .04, -DEEP + .04), (x1 - .04, -DEEP + .04)]
    w.coral(m, ring, TOP + .25, -.25, closed=True)
    box(m, "coral", (x0 + .05, -DEEP + .05, -2.), (x1 - .05, DEEP - .05, -.2), 0, hide="t")
    for k, (x, y) in enumerate(ring):
        quoins(m, x, y, 1 if x > 5 else -1, 1 if y > 0 else -1, k)
    with m.along((x1, DEEP), (x0, DEEP)):
        arms(m, 1.1, 4.25)
        w.weather(m, 2.2, TOP, -.004, age=.7)
        number(m, 1.1, 2.2)
        old_iron(m, .42)
    with m.along((x0, -DEEP), (x1, -DEEP)):
        w.weather(m, 2.2, TOP, -.004, age=.7)
        with m.at(.98, -.05, 2.62, lean=1.5):
            box(m, "steel", (-.62, -.03, -.3), (.62, -.018, .3), .004, tint="#d9d1bc"), fittings.bolts(m, [(a, -.03, b) for a in (-.56, .56) for b in (-.24, .24)], (0, -1, 0), .012)
            flat(m, "gloss", [(w.RED, moved(lay("APAGA|EL MOTOR", "block", fit=(1., .44), fine=.05), 0, 0))], -.0315), w.rusty(m, -.6, .6, -.28, .28, .22, -.03)
    coping(m, x0, x1, "#b5a98f")
    with m.at((x0 + x1) / 2, 0, TOP + .28):
        box(m, "stone", (-.34, -.34, 0), (.34, .34, .16), .03, tint="#b9ae95")
        lathe(m, "stone", [(.16, .16), (.13, .2), (.13, .24), (.2, .3), (.3, .42), (.335, .56), (.3, .7), (.2, .81), (0, .86)], seg=18, limit=50, tint="#aca089")
        stain(m, "moss", 0, 1.2, .1, .1, .1)


def number(m, x, z):
    """Spray paint does not hold on coral, so the number of this stretch of wall is on a plate, hung from three of its four bolts."""
    with m.at(x, -.06, z, lean=-3):
        box(m, "steel", (-.42, -.016, -.34), (.42, 0, .34), .004, tint="#ded5bd"), fittings.bolts(m, [(a, -.016, b) for a, b in ((-.37, .29), (.37, .29), (.37, -.29))], (0, -1, 0), .013)
        w.stencil(m, "03", 0, 0, (.6, .48), w.BLACK, -.016, fade=.97), w.rusty(m, -.41, .41, -.33, .33, .3, -.0165), band(m, "streaks", -.41, .41, .33, .5, .6, -.0162)
    stain(m, "rustwide", x + .2, z - .33, .5, 1., .5, -.03)


def quoins(m, x, y, sx, sy, k):
    """Squared corner stones, long and short in turn."""
    z, n = -.22, 0
    while z < TOP - .1:
        h = min(.37 + .03 * ((n * 7 + k) % 3), TOP - z)
        a, b = (.52, .3) if (n + k) % 2 else (.3, .5)
        lo = (x + sx * .052 - (a if sx > 0 else 0), y + sy * .052 - (b if sy > 0 else 0), z + .006)
        box(m, "stone", lo, np.add(lo, (a, b, h - .012)), .018, tint=("#cabfa8", "#bbae95", "#d6ccb6", "#a99f8b")[(n + 2 * k) % 4], vary=.06)
        z, n = z + h, n + 1


def arms(m, x, z):
    """The king's arms, or what a chisel left of them: a sunk field in a moulded frame, a shield with its quarters hacked flat, the year still there."""
    frame = [(0, 0), (0, .045), (.03, .06), (.07, .03), (.09, .03), (.09, 0)]
    with m.at(x, -.045, z):
        plate(m, "stone", [(-.5, -.08), (.5, -.08), (.5, 1.18), (-.5, 1.18)], .05, y=-.01, tint="#b3a78e")
        for (a, b), (c, d) in (((-.5, -.08), (.5, -.08)), ((.5, -.08), (.5, 1.18)), ((.5, 1.18), (-.5, 1.18)), ((-.5, 1.18), (-.5, -.08))):
            beam(m, "stone", (a, -.03, b), (c, -.03, d), .09, .07, (0, -1, 0), .02, tint="#c3b89e")
        shield = [(0, .2)] + [(.29 * math.sin(t), .5 - .3 * math.cos(t)) for t in (.5, .9, 1.3)] + [(.31, .86), (-.31, .86)] + [(-.29 * math.sin(t), .5 - .3 * math.cos(t)) for t in (1.3, .9, .5)]
        plate(m, "stone", shield, .05, y=-.06, tint="#bfb49a")
        for a, b in ((-.15, .68), (.16, .44)):          # two quarters that the chisel missed: a tower and a bar
            box(m, "stone", (a - .07, -.078, b - .1), (a + .07, -.058, b + .06), .008, tint="#c9bea5")
        for t in (-.06, 0, .06):
            box(m, "stone", (-.15 + t - .016, -.078, .74), (-.15 + t + .016, -.058, .785), .004, tint="#c9bea5")
        raised(m, "stone", moved(lay("1741", "slab", fit=(.5, .14)), 0, .05), .016, -.012, tint="#cfc4ab")
        for k in range(9):          # where the chisel bit
            a, b = m.rnd(-.24, .24), m.rnd(.34, .8)
            box(m, "stone", (a - .03, -.0605, b - .012), (a + .03, -.061, b + .012), 0, tint="#8f846f")
        lathe(m, "stone", [(.0, 0), (.24, 0), (.26, .05), (.2, .1), (0, .1)], 0, -.02, .9, seg=14, sweep=180, first=180, tint="#bfb49a")
    stain(m, "drip", x, z - .1, .9, 1.2, .7, -.004)


def old_iron(m, x):
    """A ring for a horse and the pin of a gate that hung here two hundred years before this one."""
    with m.at(x, -.05, 1.35):
        rod(m, "iron", (0, .02, .1), (0, -.06, .1), .028, 8, tint="#4a3a30")
        fittings.loop(m, "iron", [(.1 * math.sin(t), -.05, .1 * math.cos(t)) for t in np.linspace(0, math.tau, 13)[:-1]], .013, 6, tint="#54402f")
    stain(m, "rustrun", x, 1.3, .2, .9, .6, -.05)


def new_pier(m):
    """What a truck left of the other pier is its foot. The rest was cast in an afternoon, in three pours and from two lots of cement."""
    x0, x1 = -HALF, -INNER
    ring = [(x1 - .07, DEEP - .07), (x0 + .07, DEEP - .07), (x0 + .07, -DEEP + .07), (x1 - .07, -DEEP + .07)]
    w.coral(m, ring, 2.5, -.25, closed=True)
    box(m, "coral", (x0 + .08, -DEEP + .08, -2.), (x1 - .08, DEEP - .08, -.2), 0, hide="t")
    for n, ((a, b), feet) in enumerate(zip(faces(x0, x1), ((1.35, .9, 1.7, 2.1), (1.9, 1.5), (1.2, 1.8, 1.45), (2.1, 1.25)))):
        side = .071 * (n % 2)          # the end walls stop behind the front and the back one
        long = math.dist(a, b) - 2 * side
        with m.along(a, b), m.at(side):
            w.jacket(m, long, TOP, feet, .07, .07)
            w.ties(m, long, 2.2, TOP, 0., rusty=.55)
            band(m, "streaks", .01, long - .01, TOP, 1.6, .55), band(m, "splash", .1, long - .1, 0, .6, .6, .03)
            if n in (0, 2):
                w.raw(m, .1, long - .1, 2.2, TOP - .2, much=.3)
                for x, low in ((0, feet[0]), (long - .075, feet[-1])):          # its slabs reach past the corner, where one sees their backs
                    m.quads("form", [[(x + .075, .0699, low), (x, .0699, low), (x, .0699, TOP), (x + .075, .0699, TOP)]], tint=w.CAST)
    with m.along((x1, DEEP), (x0, DEEP)):
        w.stencil(m, "04", 1.1, 2.55, (.62, .5), w.BLACK)
        w.bars(m, [(.38, -.01, 1.33), (.9, -.01, .92), (1.3, -.02, 1.68)], (.1, -.5, -.7), (.16, .3), .4)
        intercom(m, .36, 1.42)
        shaved(m)
    with m.along((x0, -DEEP), (x1, -DEEP)):
        w.stencil(m, "CIERRA.|TAMBIEN TU.", 1.32, 2.55, (1.1, .4), w.BLACK)
    coping(m, x0, x1, "#c9c2b4", "concrete")


def shaved(m):
    """Yellow and black at the height of a bumper, which did not help, and the paint that bumpers left on it."""
    z0, z1 = .55, .8
    for k in range(9):
        a = 1.05 + k * .125
        m.quads("wallpaint", [[(a, .024, z0), (min(a + .125, 2.16), .024, z0), (min(a + .125, 2.16), .024, z1), (a, .024, z1)]], tint=(w.YELLOW, w.BLACK)[k % 2], fade=.66)
    stain(m, "soot", 1.7, .8, .9, .3, .5, .02)


def intercom(m, x, z):
    """A box to talk to: a slotted plate, a button that thumbs have polished, a small light, numbers, a list of who is never at home."""
    with m.at(x, 0, z):
        box(m, "steel", (-.13, -.07, -.2), (.13, 0, .2), .008, tint="#8d938e"), box(m, "steel", (-.15, -.11, .2), (.15, 0, .215), .003, tint="#8d938e")
        for k in range(6):
            box(m, "iron", (-.08, -.0725, .06 + .018 * k), (.08, -.0695, .067 + .018 * k), 0, tint="#25282a")
        for k in range(12):
            a, b = -.06 + .035 * (k % 3), -.035 * (k // 3) - .02
            box(m, "plastic", (a, -.077, b), (a + .024, -.07, b + .024), .002, tint="#d6d2c6")
        rod(m, "chrome", (.085, -.07, -.04), (.085, -.08, -.04), .02, 10), box(m, "led", (.075, -.0725, .02), (.095, -.0705, .03), 0, tint="#3fd86a")
        box(m, "plastic", (-.11, -.072, -.185), (.11, -.0698, -.14), 0, tint="#e8e2d2")
        flat(m, "gloss", [("#23252a", moved(lay("EL JEFE NO ESTA", "plain", fit=(.19, .02), fine=.2), 0, -.1625))], -.0735)
    fittings.conduit(m, [(x, 0, z + .2), (x, 0, 3.32), (.86, 0, 3.32), (.86, 0, 3.6)], .013, tint="#8f938c")
    stain(m, "rustrun", x, z - .2, .2, .8, .5)


# leaves -------------------------------------------------------------------------------------------------------

def leaf(m, s):
    """One leaf, seen from the road: x runs from its left edge to its right, the outside of the ship's plates is at -.06."""
    hinge, tip = np.array([s * INNER, 0.]), np.array([s * (INNER - math.cos(SWING) * LEAF), -math.sin(SWING) * LEAF])
    door = [(.5, LOW + .12, 1.42, 2.12)] if s < 0 else []
    with m.along(*((hinge, tip) if s > 0 else (tip, hinge))):
        skin(m, s, door), seams(m, s, door), name(m, s)
        with m.at(0, .004):
            skeleton(m, s, door)
        if door:
            wicket(m, door[0])
        else:
            tail(m)
    hinges(m, s, hinge)
    wheel(m, s, tip)


def skin(m, s, door):
    """Three paints on one sheet: the ship's side, her white line and the red she wore below it. Cut by hand, so its top edge wavers."""
    from shop.solids import panel
    cut = LEAF if s > 0 else 0
    for z0, z1, tint in ((LOW, WATER, BOTTOM), (WATER, WATER + .16, BOOT), (WATER + .16, HIGH, SHIP)):
        holes = [h for h in door if h[1] < z1]
        for y, flip, paint in ((-.06, False, tint), (-.045, True, "#77786f")):
            panel(m, "steel", [(0, z0), (LEAF, z0), (LEAF, z1), (0, z1)], holes, y, .45, flip, tint=paint, vary=.03)
    for a, b in (((0, LOW), (0, HIGH)), ((LEAF, LOW), (LEAF, HIGH)), ((0, HIGH), (LEAF, HIGH)), ((0, LOW), (LEAF, LOW))):
        rim = .05 if a[0] != b[0] or a[0] != cut else .03
        beam(m, "iron", (a[0], -.05, a[1]), (b[0], -.05, b[1]), rim, .05, (0, -1, 0), .004, tint="#5a4a3f")
    w.rusty(m, .03, LEAF - .03, LOW + .03, WATER, .6, -.06, door), w.rusty(m, .03, LEAF - .03, WATER, HIGH - .03, .2, -.06, door, .6)
    band(m, "streaks", .03, LEAF - .03, HIGH - .03, 1.5, .6, -.0605, door), band(m, "splash", .03, LEAF - .03, LOW, .55, .8, -.0605, door)


def seams(m, s, door):
    """The laps and butts of her plates with their rivets, two by two."""
    spots = laps(m, door) + butts(m, s)
    clear = lambda x, z: not any(a - .03 < x < c + .03 and b - .03 < z < d + .03 for a, b, c, d in door)
    steel.nuts(m, [p for p in spots if clear(p[0], p[2])], (0, -1, 0), .016, tint="#6f6a62")
    w.marks(m, [(m.rnd(.3, 3.9), m.rnd(1.4, 3.3)) for _ in range(9)], -.07, .11)


def laps(m, door):
    """The level seams, stopping at the small door; gives back where their rivets sit."""
    spots = []
    for z, x0 in ((.72, .2), (2.05, 0.), (2.95, .3)):
        free = [(0, LEAF)] if not door or z > door[0][3] else [(0, door[0][0] - .05), (door[0][2] + .05, LEAF)]
        for a, b in free:
            beam(m, "steel", (a, -.064, z), (b, -.064, z), .13, .008, (0, -1, 0), .002, end="none", tint=BOTTOM if z < WATER else SHIP, vary=.06)
        spots += [(x, -.068, z + dz) for dz in (-.04, .04) for x in np.arange(.07 + x0 * .1, LEAF, .135)]
    return spots


def butts(m, s):
    """The upright seams, and where their rivets sit."""
    spots = []
    for x, z0, z1 in ((1.95 + .5 * s, LOW, .66), (1.8 - .6 * s, .78, 2.), (2.35 + .4 * s, 2.11, 2.9)):
        beam(m, "steel", (x, -.0635, z0), (x, -.0635, z1), .12, .007, (0, -1, 0), .002, end="none", tint="#4b5f6d" if z0 > WATER else "#7d4234", vary=.06)
        spots += [(x + dx, -.067, z) for dx in (-.035, .035) for z in np.arange(z0 + .08, z1, .135)]
    return spots


def name(m, s):
    """Half a name on each leaf, as the torch left it, and the marks that told how deep she lay."""
    text = ("LA PAC", "IENCIA")[s < 0]
    letters = moved(lay(text, "block", fit=(3.5, .8)), LEAF - 1.79 if s > 0 else 1.79, 2.64)
    flat(m, "wallpaint", [("#ece5d2", letters)], -.0745, fade=.9)
    x = .34 if s > 0 else LEAF - .34
    for k, z in enumerate((.42, .93, 1.52, 1.86)):
        if s > 0:
            flat(m, "gloss", [("#ece5d2", moved(lay(str(2 + 2 * k), "plain", .17, fine=.05), x, z))], -.0745)
    if s > 0:
        w.stencil(m, "DESPACIO", 2.6, 1.72, (1.1, .22), w.YELLOW, -.0735)


def skeleton(m, s, door):
    """What holds the plates together, seen from the yard: a frame of channel, uprights, two braces, and a bar that drops behind both leaves."""
    look = dict(tint=w.GREEN, cut=1.2)
    for z in (.2, 1.82 if not door else 2.24, 3.5):
        steel.bar(m, (.03, 0, z), (LEAF - .03, 0, z), "u", .12, .07, .008, (0, 1, 0), **look)
    for x in (.06, 1.55, 2.85, LEAF - .06):
        steel.bar(m, (x, .0, .2), (x, .0, 3.5), "u", .1, .06, .008, (0, 1, 0), **look)
    low = 1.88 if not door else 2.3
    near, far = (.1, LEAF - .1) if s > 0 else (LEAF - .1, .1)
    steel.bar(m, (near, .035, 3.42), (far, .035, low), "l", .07, .07, .008, (0, 1, 0), **look)
    if not door:
        steel.bar(m, (near, .035, 1.76), (far, .035, .26), "l", .07, .07, .008, (0, 1, 0), **look)
    for x, z in ((near, 3.35), (far, low + .08), (1.55, 3.4), (2.85, 3.4)):
        steel.gusset(m, (x, .045, z), (1, 0, 0), (0, 1, 0), .3, .26, .01, tint=w.GREEN)
    with m.at(LEAF, 0, 0, turn=180):
        w.rusty(m, .1, LEAF - .1, .1, 1.1, .45, .044, [(LEAF - d[2], d[1], LEAF - d[0], d[3]) for d in door])


def tail(m):
    """The bar that is dropped across both leaves at night, leaning in its hooks."""
    for x in (1., 3.):
        beam(m, "iron", (x, .03, 1.1), (x, .16, 1.1), .08, .02, None, .003, tint="#4c463f"), beam(m, "iron", (x, .16, 1.09), (x, .16, 1.25), .08, .02, (0, 1, 0), .003, tint="#4c463f")
    beam(m, "dark", (.45, .1, 1.18), (LEAF - .2, .1, 1.18), .1, .14, None, .008)


def wicket(m, hole):
    """The small door in the right leaf, ajar, with a slide to look through."""
    x0, z0, x1, z1 = hole
    for a, b in (((x0, z0), (x0, z1)), ((x1, z0), (x1, z1)), ((x0, z1), (x1, z1)), ((x0, z0), (x1, z0))):
        beam(m, "steel", (a[0], -.03, a[1]), (b[0], -.03, b[1]), .06, .09, (0, -1, 0), .004, tint=w.GREY)
    wide, high = x1 - x0 - .07, z1 - z0 - .07
    with m.at(x0 + .035, -.03, z0 + .035, turn=14):
        box(m, "steel", (0, -.018, 0), (wide, .018, high), .004, tint="#a3ad98")
        w.rusty(m, .02, wide - .02, .02, high - .02, .5, -.018), band(m, "splash", .02, wide - .02, .01, .5, .8, -.0185)
        for z in (.12, high - .12):
            beam(m, "steel", (.03, -.022, z), (wide - .03, -.022, z), .07, .01, (0, -1, 0), .002, tint="#8b9683")
        for z in (.25, high - .3):
            rod(m, "iron", (-.02, -.03, z - .07), (-.02, -.03, z + .07), .02, 8, tint="#3c3833")
        box(m, "iron", (wide / 2 - .17, -.032, 1.42), (wide / 2 + .17, -.018, 1.56), .003, tint="#3c3833"), box(m, "steel", (wide / 2 - .12, -.04, 1.445), (wide / 2 + .02, -.031, 1.535), .003, tint=w.GREY)
        steel_more.steel_handle(m, wide - .12, -.018, 1.0, .12)
        w.stencil(m, "UNO POR UNO", wide / 2, 1.2, (.62, .1), w.BLACK, -.019, fade=.95)
        for k in (.35, .95):
            box(m, "iron", (.05, .018, k), (wide - .05, .03, k + .05), .003, tint=w.GREEN)


def hinges(m, s, at):
    """A post of pipe with three straps, held off the pier by plates that are bolted through it."""
    x, y = at
    rod(m, "iron", (x, y + .03, LOW), (x, y + .03, 3.8), .07, 12, tint="#54504a"), rod(m, "iron", (x, y + .03, 3.8), (x, y + .03, 3.84), .085, 12, tint="#3c3833")
    for z in (.5, 1.95, 3.35):
        box(m, "iron", (x - s * .02, y - .16, z - .13), (x + s * .05, y + .24, z + .13), .005, tint="#54504a")
        rod(m, "iron", (x, y + .03, z - .1), (x, y + .03, z + .1), .09, 12, tint="#46423c")
        fittings.bolts(m, [(x - s * .02, y + d, z + e) for d in (-.12, .2) for e in (-.08, .08)], (-s, 0, 0), .016)
    with m.along(*(((x, .8), (x, -.8)) if s < 0 else ((x, -.8), (x, .8)))):
        for z in (.4, 1.85, 3.25):
            stain(m, "rustrun", .8, z, .34, 1., .55, -.05 if s > 0 else -.004)


def wheel(m, s, tip):
    """The wheel that carries the far end of the leaf, and the groove it has worn."""
    x, y = tip + np.array([s * math.cos(SWING), math.sin(SWING)]) * .35
    with m.at(x, y, .12, turn=s * 62):
        rod(m, "iron", (0, -.03, 0), (0, .03, 0), .1, 14, tint="#4c463f"), rod(m, "iron", (0, -.06, 0), (0, .06, 0), .02, 8, tint="#8b857a")
        for d in (-.045, .045):
            beam(m, "iron", (0, d, -.03), (0, d, .2), .06, .01, (0, 1, 0), 0, tint=w.GREEN)


# over the road ------------------------------------------------------------------------------------------------

def girder(m, y, out, x0, x1, tint=w.GREY):
    """A riveted plate as high as a man's hip, which is both the beam and the cover: flanges, stiffeners, rivets. out is where it looks to."""
    lo, hi = 4.7, 5.7
    box(m, "steel", (x0, y - .012, lo + .01), (x1, y + .012, hi - .01), 0, cut=.6, tint=tint)
    for z, t in ((lo + .015, .03), (hi - .015, .03)):
        beam(m, "steel", (x0, y, z), (x1, y, z), .2, t, None, .004, tint=tint)
    for z in (lo + .06, hi - .06):
        beam(m, "steel", (x0, y + out * .02, z), (x1, y + out * .02, z), .02, .09, None, .003, tint=tint, hide="l" if out > 0 else "r")
    stops = np.linspace(x0 + .12, x1 - .12, round((x1 - x0) / 1.1) + 1)
    for x in stops:
        beam(m, "steel", (x, y + out * .045, lo + .03), (x, y + out * .045, hi - .03), .014, .07, (0, 1, 0), 0, tint=tint)
    steel.nuts(m, [(x, y + out * .03, z) for z in (lo + .06, hi - .06) for x in np.arange(x0 + .08, x1, .22)], (0, out, 0), .015, tint="#565c58")


def bridge(m):
    """The walk over the gate: two girders from a ship's deck, a grating between them, what it says to whoever comes up the road."""
    girder(m, .47, 1, -4.35, 4.35), girder(m, -.47, -1, -3.3, 4.35)
    box(m, "steel", (-4.35, -.47, 4.7), (-4.2, .46, 4.84), .004, tint=w.GREY)
    steel.grating(m, -4.35, -.45, 4.35, .45, 4.86, plain=True, frame=False, tint="#8f938f")
    for x in np.linspace(-3.9, 3.9, 8):
        beam(m, "steel", (x, -.46, 4.77), (x, .46, 4.77), .06, .1, None, 0, tint=w.GREY)
    with m.along((4.35, .482), (-4.35, .482)):
        box(m, "steel", (1.45, -.1, 4.8), (7.25, -.086, 5.62), .003, cut=.6, tint="#d9d1bc")
        flat(m, "wallpaint", [(w.RED, moved(lay("PROPIEDAD PRIVADA", "block", fit=(5.3, .36)), 4.35, 5.36)), (w.BLACK, moved(lay("SE DISPARA PRIMERO Y SE SALUDA DESPUES", "stencil", fit=(5.4, .2), fine=.05), 4.35, 4.98))], -.1055, fade=.96)
        w.rusty(m, 1.47, 7.23, 4.82, 5.6, .12, -.1, low=.5), fittings.bolts(m, [(x, -.1, z) for x in (1.53, 3.5, 5.2, 7.17) for z in (4.86, 5.56)], (0, -1, 0), .013)
        band(m, "streaks", 1.47, 7.23, 5.6, .5, .5, -.1)
        for x in (1.1, 7.6):
            stain(m, "rustwide", x, 5.6, .5, .9, .6, -.03)
    behind(m)
    bags = [(x, .36, 5.7 + .16 * r) for r, n in ((0, 6), (1, 4)) for x in (np.arange(n) - (n - 1) / 2) * .55 + .35]
    rounds.bags(m, bags, 0, much=1)
    for x in (-2.35, 2.55):
        yard_more.lamp_head(m, x, .5, 5.72, .4, 38, 12 * np.sign(x), tint="#4d534f")
    lamps.beacon(m, -3.6, .47, 5.71)
    fittings.conduit(m, [(-4.3, .5, 5.78), (-2.35, .5, 5.78)], .012, straps=9)


def behind(m):
    """The yard's side of the cover: what one reads on the way out, rust from under the flange, a plate welded over a hole."""
    with m.along((-3.3, -.482), (4.35, -.482)):
        w.stencil(m, "GRACIAS POR SU VISITA", 3.95, 5.2, (4.6, .34), w.CREAM, -.0, fade=.93)
        for x, h in ((.55, .7), (2.3, .5), (6.4, .8), (7.1, .55)):
            stain(m, "rustwide", x, 5.66, .5, h, .7, 0)
        box(m, "steel", (6.72, -.012, 4.9), (7.24, 0, 5.34), .003, tint="#7d827a"), fittings.bolts(m, [(x, -.012, z) for x in (6.78, 7.18) for z in (4.96, 5.28)], (0, -1, 0), .013)
        w.rusty(m, .1, 7.5, 4.8, 5.6, .18, 0, low=.4)


def landing(m):
    """How one gets up there: a caged ladder on the back of the new pier and a shelf of grating round its corner."""
    x0, x1, y0, y1, z = -5.55, -3.32, -1.42, -.8, 4.86
    with m.along((-HALF, -DEEP), (-INNER, -DEEP)):
        steel.caged(m, z, .42, .2, 2.3, .95, .46, 0, 0, "#a98c3c", plain=True)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1 - .04), (x1, y1 - .04)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, -.47))):
        steel.bar(m, (*a, z - .07), (*b, z - .07), "u", .12, .06, .008, tint=w.GREY)
    steel.grating(m, x0, y0, x1, y1, z, plain=True, frame=False, tint="#8f938f"), steel.grating(m, -INNER, y1, x1, -.46, z, plain=True, frame=False, tint="#8f938f")
    for x in (x0 + .3, -4.5):
        steel.bar(m, (x, -.8, z - 1.), (x, y0 + .05, z - .12), "l", .07, .07, .008, tint=w.GREY)
    steel.guard(m, [(x0, y0, z), (x1, y0, z), (x1, -.5, z)], 1.0, 2, 1.2, .02, "#a98c3c", plain=True)


def threshold(m):
    """What the leaves shut against: a concrete sill across the way with a rail let into it, oil, and the dirt that lorries bring."""
    for k, (a, b) in enumerate(((-4.28, -1.4), (-1.38, 1.5), (1.52, 4.28))):
        box(m, "cement", (a, -.62, -.5), (b, .7, .035 + .006 * (k % 2)), .012, hide="b", cut=.8, tint=("#cfc8ba", "#bdb6a8", "#c9c2b2")[k])
    beam(m, "rust", (-4.2, -.02, .05), (4.2, -.02, .05), .05, .03, None, .003)
    stain(m, "mud", -1.7, .2, 1.4, .8, .7, .04, flat=True), stain(m, "mud", 1.9, .1, 1.6, .8, .6, .042, flat=True), stain(m, "oil", .3, .3, .7, .6, .8, .042, flat=True)


def on_the_piers(m):
    """Lamps, a camera, a light that turns, wire, and the sandbags the sentry leans on."""
    for s in (1, -1):
        with m.along((s * 5.4 + 1, DEEP), (s * 5.4 - 1, DEEP)):
            w.lamp(m, 1, 3.6, -.03 if s > 0 else 0.)
    with m.along((-INNER, DEEP), (-HALF, DEEP)):
        w.camera(m, .3, 0, 4.95, -24, 20)
        w.cable(m, [(.3, -.01, 5.0), (.3, -.01, 5.6), (-.02, -.01, 5.6)])
    with m.at(-5.4, 0, TOP + .29):
        rod(m, "steel", (0, 0, 0), (0, 0, .3), .05, 10, tint=w.GREY)
        for s in (-1, 1):
            beam(m, "steel", (s * .27, 0, .27), (s * .27, 0, .62), .05, .012, (0, 1, 0), 0, tint=w.GREY)
        beam(m, "steel", (-.28, 0, .28), (.28, 0, .28), .06, .02, None, .003, tint=w.GREY)
        with m.at(0, 0, .6, tip=-98):
            lathe(m, "steel", [(0, -.2), (.12, -.19), (.21, -.08), (.24, .1), (.25, .2), (.225, .2), (.215, .1)], seg=18, tint="#4d534f"), lathe(m, "lamp", [(.222, .17), (.12, .195), (0, .2)], seg=18, limit=80)
    w.wire(m, (4.35, -.5), (4.35, .5), TOP + .28, r=.22), w.wire(m, (4.9, .62), (6.4, .62), TOP + .27, r=.2)
    with m.at(5.45, DEEP + .22, 0):
        rounds.bags(m, [(x, 0, .165 * r) for r, xs in ((0, (-.62, -.05, .52)), (1, (-.35, .22)), (2, (-.1,))) for x in xs], [m.rnd(-6, 6) for _ in range(6)], much=1)


def yard_side(m):
    """What only those inside see: the winch that opens the leaves, its box and its cable, a chair, a bucket of sand for cigarettes."""
    for s in (1, -1):
        pull(m, s)
    with m.along((INNER, -DEEP), (HALF, -DEEP)):
        box(m, "steel", (1.45, -.22, 1.15), (1.95, -.02, 1.85), .006, tint=w.YELLOW), box(m, "steel", (1.42, -.25, 1.85), (1.98, -.02, 1.875), .004, tint=w.GREY)
        for x, tint in ((1.6, "#3a7a4a"), (1.8, "#b3261e")):
            rod(m, "plastic", (x, -.22, 1.62), (x, -.245, 1.62), .035, 10, tint=tint)
        w.stencil(m, "ABRE  CIERRA", 1.7, 1.5, (.4, .07), w.BLACK, -.216, fade=1.)
        w.cable(m, [(1.7, -.03, 1.88), (1.7, -.03, 4.6), (.1, -.03, 4.6)], .014)
        w.cable(m, [(1.55, -.04, 1.15), (1.55, -.04, .1)], .014)
    props.prop(m, "chair_plastic", 5.05, -1.4, 0, 200, light=True, tint="#b8c4bd")
    household.pail(m, 5.75, -1.25, 0, 30, w.RED, full="sand")
    with m.along((-HALF, -DEEP), (-INNER, -DEEP)):
        w.cable(m, [(2.06, -.0, .08), (2.06, -.0, 4.6)], .014)
        props.hang(m, "extinguisher", 1.2, 1.3) if "extinguisher" in props.PROPS else household.extinguisher(m, 1.25, 0, 1.25)


def pull(m, s):
    """The arm that swings a leaf: a motor on the pier and a rod from it to the frame."""
    a = np.array([s * (INNER + .32), -DEEP - .16, 1.3])
    b = np.array([s * (INNER - math.cos(SWING) * 1.5), -math.sin(SWING) * 1.5, 1.3]) + (s * .12, 0, 0)
    box(m, "steel", a - (.14, .0, .16), a + (.14, .16, .16), .01, tint=w.GREY)
    tube(m, "steel", [a, a + (b - a) * .55], .045, 10, tint="#54504a"), tube(m, "chrome", [a + (b - a) * .5, b], .025, 8)
    rod(m, "iron", b - (0, 0, .08), b + (0, 0, .08), .04, 8, tint="#3c3833")
