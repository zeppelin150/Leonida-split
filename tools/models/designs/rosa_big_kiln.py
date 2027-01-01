"""The third smokehouse: a brick kiln older than anybody's grandfather. It burned coral into lime until the cement boats came; now it smokes fish. A square room, and over it a brick
hood that narrows to a stack, so that the smoke hangs among the fish before it finds the way out. Cracked, strapped with ship's iron, and a fig has moved in."""
import math

import numpy as np

from parts import animals, barroom, gardens, household, kitchen, lamps, masonry, plants_more, roofs, rooftop, signs, signs_more, walls, wear
from parts.doors import Arch
from shop import letters
from shop.outline import arc, circle
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from .rosa_big_bits import embers, ground, limewash, racks, rising, sooty, thick, woodpile

LEFT, RIGHT, DEEP = -3.4, 2.35, 2.95          # the room's ends and half its depth: the lean-to has the rest of the lot
TOP, NECK, HEAD = 2.7, 5.1, 5.7            # where the walls end, the hood ends and the stack ends
MID, THROAT = (LEFT + RIGHT) / 2, .68         # the middle of the room, and half the width of the stack
ROSE = "#d08f88"


def kiln(m):
    m.under = "spallbrick"
    with sooty(m, rising(3.1, 1.1, .55, .25)):
        room(m)
    with sooty(m, rising(5.5, 2.3, .82, .4)):
        hood(m), stack(m)
    cowl(m)
    front(m), shrine(m)
    ground(m, LEFT + .3, -DEEP + .3, RIGHT - .3, DEEP + .1)
    racks(m, LEFT + .35, RIGHT - .35, (1.7, .5, -.9), (2.62,), 7), racks(m, LEFT + .5, RIGHT - .5, (1.1, -.2), (3.3,), 6)
    embers(m, -.1, -.3, .03), embers(m, -1.9, .6, .03, .42, 9)
    lean_to(m), behind(m), fig(m), in_front(m)


# brick --------------------------------------------------------------------------------------------------------

def room(m):
    """Four thick walls that lean out a little at the foot, whitewashed rose once a year until the year nobody did."""
    for k, (a, b, holes) in enumerate((((RIGHT, DEEP), (LEFT, DEEP), [(RIGHT - .7, 0, RIGHT + .7, 2.)]), ((LEFT, DEEP), (LEFT, -DEEP), []),
                        ((LEFT, -DEEP), (RIGHT, -DEEP), [(3.9, .0, 4.6, .8)]), ((RIGHT, -DEEP), (RIGHT, DEEP), []))):
        long, e = math.dist(a, b), .003 * (k % 2)          # courses that meet at a corner lie a hair apart
        thick(m, a, b, walls.slab(long, TOP + 1, -1), holes, "oldbrick", None, "#a3988a", .34, reveal=b != (LEFT, DEEP))
        with m.along(a, b):
            m.still = True
            for x0, x1 in wear.free(0, long, [(h[0] - .22, h[2] + .22) for h in holes]):
                limewash(m, x0, x1, .0, 2.5, ROSE, .62)
            m.still = False
            box(m, "oldbrick", (-.08, -.08, TOP - .2 + e), (long + .018 - e, .02, TOP - .1 + e), bevel=.008, hide="f"), box(m, "oldbrick", (-.14, -.14, TOP - .1 + e), (long + .018 - e, .02, TOP + .01 + e), bevel=.008, hide="f")
            for x0, x1 in wear.free(-.1, long + .018, [(h[0], h[2]) for h in holes]):
                box(m, "oldbrick", (x0, -.1, -1), (x1, .02, .16 + e), bevel=.02, hide="f")
            wear.band(m, "splash", 0, long, .16, .6, .8, holes=holes)


def faces():
    """The four slopes of the hood: each as the frame along its foot, how wide it is below and above, and how far its top leans in."""
    e = .02
    for (ax, ay), (bx, by), lean in (((RIGHT + e, DEEP + e), (LEFT - e, DEEP + e), DEEP - THROAT), ((LEFT - e, DEEP + e), (LEFT - e, -DEEP - e), MID - THROAT - LEFT),
                                     ((LEFT - e, -DEEP - e), (RIGHT + e, -DEEP - e), DEEP - THROAT), ((RIGHT + e, -DEEP - e), (RIGHT + e, DEEP + e), MID - THROAT - LEFT)):
        yield (ax, ay), (bx, by), lean + e


def swell(t):
    """The hood's outline: how far it has leaned in, and how high it is, at t from its foot to its neck. Upright at first, like a beehive."""
    return .12 * t + .88 * t ** 1.9, t ** .9


def hood(m):
    """Four sides of brick that close over the room, strapped with flat iron where they have begun to open."""
    steps = np.linspace(0, 1, 10)
    run = np.concatenate([[0], np.cumsum(np.hypot(*(np.diff([f(steps) for f in (lambda t: swell(t)[0] * 2.3, lambda t: swell(t)[1] * (NECK - TOP))], axis=1))))])
    for a, b, lean in faces():
        long, half = math.dist(a, b), THROAT                            # each side as narrow above as its neighbours lean in, so that they meet along the corners
        with m.along(a, b, TOP):
            net = np.array([[(x, lean * swell(t)[0], (NECK - TOP) * swell(t)[1]) for x in np.linspace((long / 2 - half) * swell(t)[0], long - (long / 2 - half) * swell(t)[0], 9)] for t in steps])
            uv = np.stack([net[..., 0], np.broadcast_to(run[:, None], net.shape[:2])], -1)
            tone = np.clip(1 + .1 * np.sin(net[..., 0] * 2.3 + run[:, None] * 3.1) + m.dice.normal(0, .06, net.shape[:2]), .6, 1.2)
            m.grid("oldbrick", net, None, uv, tint=np.repeat(tone.reshape(-1, 1), 3, 1))
            m.grid("oldbrick", net[:, ::-1] + (0, .335, -.1), None, uv[:, ::-1], tint="#a3988a")
            for k in (2, 4, 6):
                strap(m, net[k], m.chance(.6))
            crack(m, net, uv)


def strap(m, line, weeps):
    """Flat iron round the hood, bolted through."""
    a, b = line[0] - (.02, .025, 0), line[-1] + (.02, -.025, 0)
    beam(m, "rust", a, b, .03, .075, bevel=.003, cut=2)
    for s in (-1, 1):
        x = (a[0] + b[0]) / 2 + s * .09
        rod(m, "iron", (x, a[1], a[2]), (x, a[1] - .035, a[2]), .024, 6, tint="rust")
    if weeps:
        wear.stain(m, "rustrun", (a[0] + b[0]) / 2 + m.rnd(-.8, .8), a[2] - .02, .3, .34, .7, a[1] - .01)


def crack(m, net, uv):
    """Places where the face of the bricks has gone, along one wandering line."""
    i, j = np.arange(0, 8), 2 + int(m.rnd(0, 4))
    part = net[i[0]:i[-1] + 1, j:j + 3] - (0, .012, 0)
    m.grid("spallraw", part, None, uv[i[0]:i[-1] + 1, j:j + 3], fade=np.clip(m.dice.normal(.52, .12, part.shape[:2]), 0, .9).ravel(), tint="#c9a08c")


def stack(m):
    """The neck: two courses that stand out, as masons do so that it is seen to be finished."""
    t = THROAT
    for a, b in (((MID + t, t), (MID - t, t)), ((MID - t, t), (MID - t, -t)), ((MID - t, -t), (MID + t, -t)), ((MID + t, -t), (MID + t, t))):
        with m.along(a, b):
            m.still = True
            panel(m, "oldbrick", walls.slab(2 * t, HEAD - NECK + .1, NECK - .05), (), 0, .4), panel(m, "oldbrick", walls.slab(2 * t, HEAD - NECK + .1, NECK - .05), (), .15, .8, flip=True, tint="#57504a")
            m.still = False
    for z, out in ((NECK + .02, .07), (HEAD - .12, .08), (HEAD - .02, .13)):
        for s in (-1, 1):
            box(m, "oldbrick", (MID - t - out, s * t - (out if s < 0 else .17), z), (MID + t + out, s * t + (out if s > 0 else .17), z + .1), bevel=.008)
            box(m, "oldbrick", (MID + s * t - (out - .002 if s < 0 else .17), .004 - t, z + .003), (MID + s * t + (out - .002 if s > 0 else .17), t - .004, z + .097), bevel=.008)


def cowl(m):
    """Slats and a tin hat on the stack."""
    with m.at(MID):
        for x in (-.55, .55):
            for y in (-.55, .55):
                beam(m, "dark", (x, y, HEAD - .1), (x, y, HEAD + .36), .07, .07, bevel=0)
        for z in (.1, .2, .3):
            for s in (-1, 1):
                beam(m, "dark", (-.56, s * .56, HEAD + z), (.56, s * .56, HEAD + z), .12, .016, up=(0, s * .75, 1), bevel=0, tint="#4b4137", vary=.14)
                beam(m, "dark", (s * .56, -.56, HEAD + z), (s * .56, .56, HEAD + z), .12, .016, up=(s * .75, 0, 1), bevel=0, tint="#4b4137", vary=.14)
        floor(m, "dark", [(-.66, -.66), (.66, -.66), (.66, .66), (-.66, .66)], HEAD + .1, tint="#14110e"), floor(m, "dark", [(-.66, -.66), (.66, -.66), (.66, .66), (-.66, .66)], HEAD - .1, flip=True, tint="#2a2420")
        with m.at(0, 0, 0, turn=45):
            lathe(m, "rust", [(0, HEAD + .34), (1.1, HEAD + .33), (1.1, HEAD + .36), (.06, HEAD + .74), (0, HEAD + .8)], seg=4, limit=20)


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    """The mouth of the kiln: an arch of bricks on edge, the year on its stone, and the iron-bound door that came from the lighthouse store."""
    with m.along((RIGHT, DEEP), (LEFT, DEEP)):
        m.still = True
        mouth = Arch(1.4, 2., spring=1.62, stuff="oldbrick", tint=None, deep=.34, steps=10)
        with m.at(RIGHT, 0, 0):
            mouth.draw(m)
        m.still = False
        with m.at(RIGHT, 0, 0):
            masonry.brickhead(m, mouth, .24, out=.05)
        plate(m, "stone", [(RIGHT - .14, 1.96), (RIGHT + .14, 1.96), (RIGHT + .19, 2.34), (RIGHT - .19, 2.34)], .1, y=-.09, tint="bone")
        with m.at(RIGHT, -.092, 2.15):
            letters.flat(m, "paint", [("#5a5248", letters.lay("1911", "carved", .1, fine=.05))])
        for x in (1.05, 4.7):          # the plates of the rods that hold the two long walls together
            tie(m, x, 2.3)
        lamps.bulkhead(m, 3.35, 0, 2.3, tint="bottle", age=.8), barroom.bell(m, 1.35, 1.75, size=.9)
    beam(m, "dark", (.74, DEEP + .07, 0), (.74, DEEP + .07, 1.66), .1, .1, bevel=.006)
    with m.at(.75, DEEP + .1, .05, turn=88):
        round_ = arc(1, 90, 0, 5) * (1.24, .3) + (.06, 1.58)
        for k in range(7):
            x = .15 + k * .178
            left, right = (float(np.interp(x + s * .085, round_[:, 0], round_[:, 1])) for s in (-1, 1))
            foot = m.rnd(0, .02)
            plate(m, "paint", [(x - .085, foot), (x + .085, foot), (x + .085, right), (x - .085, left)], .05, y=-.025, tint="#4f6f58", vary=.1)
        for z in (.35, 1.3):
            beam(m, "rust", (-.03, -.032, z), (1.2, -.032, z), .07, .012, up=(0, -1, 0), bevel=0), beam(m, "rust", (.06, .032, z), (1.2, .032, z), .07, .012, up=(0, -1, 0), bevel=0)
        tube(m, "iron", [(1.1, -.04, .98), (1.14, -.09, .93), (1.1, -.09, .86), (1.06, -.09, .93), (1.1, -.04, .98)], .011, 5, tint="charcoal")


def tie(m, x, z):
    """An iron cross on the end of a tie rod."""
    for turn in (38, -38):
        with m.at(x, -.02 - .012 * (turn > 0), z, lean=turn):
            beam(m, "iron", (0, 0, -.26), (0, 0, .26), .07, .02, up=(0, -1, 0), bevel=.003, tint="rust")
    rod(m, "iron", (x, -.02, z), (x, -.075, z), .04, 6, tint="rust")
    wear.stain(m, "rustrun", x, z - .1, .25, .9, .7)


def shrine(m):
    """San Lorenzo, who was roasted and therefore minds the fire, in a niche where a damper used to be. There is always a candle, and somebody brings periwinkles."""
    with m.along((RIGHT, DEEP), (LEFT, DEEP)), m.at(3.95, 0, 1.15):
        line = np.concatenate([[(-.27, 0), (.27, 0)], arc(.27, 0, 180, 8, 0, .42), [(-.27, 0)]])
        for k in range(1, len(line) - 1):
            (x0, z0), (x1, z1) = line[k], line[k + 1]
            m.quads("smooth", [[(x0, .0, z0), (x0, -.13, z0), (x1, -.13, z1), (x1, .0, z1)]], tint="sky")
        plate(m, "smooth", line[:-1], .004, y=-.006, tint="#5f93ad")
        out = np.concatenate([[(-.37, 0), (.37, 0)], arc(.37, 0, 180, 8, 0, .42), [(-.37, 0)]])
        for (a, b), (c, d) in zip(zip(line[1:], line[2:]), zip(out[1:], out[2:])):
            m.quads("smooth", [[(*a[:1], -.13, a[1]), (c[0], -.13, c[1]), (d[0], -.13, d[1]), (b[0], -.13, b[1])], [(c[0], -.13, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -.13, d[1])]], tint="cream")
        box(m, "smooth", (-.4, -.2, -.07), (.4, 0, 0), bevel=.01, hide="f", tint="cream")
        figure(m, 0, -.065)
        kitchen.candles(m, ((-.17, -.1, 0), (.18, -.11, 0)), h=.13)
        gardens.tuft(m, "periwinkle", ((-.3, -.17, 0), (.3, -.17, 0)), .14)
        with m.at(0, -.0, -.2):
            signs.lettered(m, (("SAN LORENZO", "roman", "#26374f", 0, .03, .5, .06), ("cuida el fuego", "hand", "#8b2f28", 0, -.04, .4, .07)), .6, .17, tint="bone", thick=.015)


def figure(m, x, y):
    """A plaster saint a foot high, whose paint has been done again by several hands: a red deacon's robe over white, his arms round the gridiron, a tin halo behind him."""
    lathe(m, "smooth", [(.075, 0), (.07, .02), (.056, .1), (.05, .17), (.058, .225), (.05, .25), (.02, .268), (.02, .28)], x, y, 0, 10, limit=60, tint="#9c352d")
    lathe(m, "smooth", [(0, 0), (.085, 0), (.085, .014), (.07, .02)], x, y, -.002, 10, limit=40, tint="#e6dcc8")
    lathe(m, "smooth", [(0, -.036), (.02, -.03), (.029, -.01), (.03, .01), (.02, .03), (0, .036)], x, y - .004, .304, 8, limit=80, tint="#c08c68")
    lathe(m, "smooth", [(.031, -.012), (.035, .01), (.025, .034), (0, .042)], x, y + .006, .306, 8, limit=80, tint="#3a261a")
    for s in (-1, 1):
        tube(m, "smooth", [(x + s * .05, y, .235), (x + s * .066, y - .025, .175), (x + s * .03, y - .062, .16)], (.021, .019, .012), 6, tint="#b0443a")
    with m.at(x, y + .045, .31):
        plate(m, "brass", circle(.07, 14), .004, tint="gold")
    for k in range(4):          # the gridiron in his hands
        rod(m, "iron", (x - .03 + k * .02, y - .075, .03), (x - .03 + k * .02, y - .075, .2), .003, 4, tint="charcoal")
    for z in (.035, .195):
        rod(m, "iron", (x - .036, y - .075, z), (x + .036, y - .075, z), .0035, 4, tint="charcoal")


# round about --------------------------------------------------------------------------------------------------

def lean_to(m):
    """Where the fire is fed from: a hole low in the wall with a cast door, husks and wood in the dry, under green tin on two poles."""
    tin = roofs.Style("crimp", tint="#6f8f73", trim="#4b5b4d", under="#57504a", age=.9, plain=True)
    with m.at((RIGHT + 3.72) / 2, 0, 0, turn=-90):
        roofs.shed(m, 4.6, 3.72 - RIGHT, 2.0, 2.42, tin, over=.1, side=.1)
    for y in (-2.1, 2.1):
        rod(m, "dock", (3.68, y, -.6), (3.68, y, 2.1), .055, 7, 1.)
    rod(m, "dock", (3.68, -2.3, 2.06), (3.68, 2.3, 2.06), .05, 7, 1.5)
    with m.along((RIGHT, -DEEP), (RIGHT, DEEP)):
        fire = (3.1, .3, 3.7, .84)
        box(m, "oldbrick", (fire[0] - .2, -.1, .16), (fire[2] + .2, .0, 1.06), bevel=.01, hide="f")
        box(m, "iron", (fire[0], -.135, fire[1]), (fire[2], -.09, fire[3]), bevel=.008, hide="f", tint="#2c2826")
        box(m, "neon", (fire[0] + .1, -.139, fire[1] + .08), (fire[2] - .1, -.13, fire[1] + .2), bevel=0, hide="f", tint="#ff5a18")
        with m.at(fire[0], -.14, fire[1], turn=-112):
            box(m, "iron", (0, -.02, 0), (.6, .02, .54), bevel=.008, tint="#57402f")
        wear.stain(m, "soot", 3.4, 1.95, 1.5, 1.2, 1.)
        with m.at(.55, -.04, 0):
            woodpile(m, 1.9, 1.05, .55)
        household.broom(m, 4.5, -.25, 0, 180, 8)
        props_husks(m, 4.6, -.6)
        with m.at(2.75, -.55, 0, turn=20):
            kitchen.wash_tub(m, suds=False)


def props_husks(m, x, y, n=26):
    """Coconut husks, which make the smoke."""
    for k in range(n):
        a, d = m.rnd(0, math.tau), .55 * m.rnd() ** .6
        with m.at(x + d * math.cos(a) * .8, y + d * math.sin(a) * .7, .06 + (.55 - d) * m.rnd(.2, .75), turn=m.rnd(0, 360), tip=m.rnd(-60, 60)):
            lathe(m, "thatch", [(0, -.1), (.075, -.05), (.085, .02), (.05, .09), (0, .11)], seg=6, limit=70, tint="#b58a58", vary=.15)


def behind(m):
    """Two buttresses, an ash hole, a ladder for scraping the stack, and the bricks that have come down so far."""
    with m.along((LEFT, -DEEP), (RIGHT, -DEEP)):
        for x in (1.1, 3.1):
            buttress(m, x)
        tie(m, 2.1, 2.3), tie(m, 5.1, 2.3)
        box(m, "rust", (3.86, -.05, .02), (4.64, .02, .84), bevel=.004)
        wear.stain(m, "soot", 4.25, 1.9, 1.3, 1.2, .9)
        with m.at(4.25, -.52, 0):
            masonry_ash(m)
        with m.at(5.3, -.1, 0):
            rooftop.ladder(m, 3.1, kind="wood")
        for _ in range(16):
            x, y = m.rnd(.2, 2.4), -m.rnd(.3, .9)
            with m.at(x, y, .04 + .06 * m.chance(.3), turn=m.rnd(0, 360), tip=m.pick((0, 0, 90))):
                box(m, "brick", (-.11, -.05, -.035), (.11, .05, .035), bevel=.006, tint=m.pick(("#ffffff", "#c9b0a6", "#e8d8d0")))
        gardens.weeds(m, 3.4, .5, plain=True)


def masonry_ash(m):
    """What has been raked out."""
    lathe(m, "cement", [(.5, 0), (.36, .1), (.16, .22), (0, .26)], seg=10, limit=70, tint="#b3aea4")


def buttress(m, x):
    """A sloped prop of brick against the long wall."""
    for s in (-.22, .22):
        q = [(x + s, 0, -1), (x + s, -.62, -1), (x + s, -.62, .9), (x + s, 0, 2.3)]
        m.quads("oldbrick", [q if s < 0 else q[::-1]])
    m.quads("oldbrick", [[(x - .22, -.62, -1), (x + .22, -.62, -1), (x + .22, -.62, .9), (x - .22, -.62, .9)], [(x - .22, -.62, .9), (x + .22, -.62, .9), (x + .22, 0, 2.3), (x - .22, 0, 2.3)]])


def fig(m):
    """A strangler fig in the crack at the hood's corner. It leans out to the light, and its roots have run down over the cornice and parted again and again on their way to the ground."""
    foot = np.array([LEFT + .5, DEEP - .3, TOP + .55])
    for x, width, way in ((-.16, .085, -.03), (.02, .1, .02), (.2, .07, .06), (.36, .04, .12)):
        root(m, [(foot[0] + x * .4, foot[1] - .05, foot[2] + .1), (foot[0] + x * .8, DEEP - .02, TOP + .2), (foot[0] + x, DEEP + .16, TOP - .02), (foot[0] + x, DEEP + .15, TOP - .2)], width, way)
    for x, y, high in ((.1, -.06, .3), (-.18, .1, .2)):
        rod(m, "bare", foot + (x * .3, y * .3, -.2), foot + (x, y, high), .1, 7, end="none", taper=.7, tint="#a59a86")
    with m.at(*(foot - (0, 0, .15)), tip=-16, lean=-12):
        plants_more.tree(m, "seagrape", 1.75, 2.5, 1.9, clear=.45, r=.07, turn=70)
        a = np.linspace(0, math.tau, 9)[:-1]          # its foot has come through the bricks, and who stands in the kiln looks up at it
        m.put("bark", np.column_stack([.097 * np.cos(a), .097 * np.sin(a), 0 * a - .079]), [(0, k + 1, k) for k in range(1, 7)], tint="#7d6f5f")
    plants_more.shrub(m, "wild", .7, .6, x=RIGHT - 1.1, y=.95, z=TOP + 1.55, plain=True)          # one of its children


def root(m, start, width, way, forks=2):
    """One root down the wall to the ground, flat against the brick, with lesser ones that leave it."""
    (x, _, z), line = start[-1], list(start)
    while z > -.15:
        z -= m.rnd(.26, .36)
        x += way + m.rnd(-.07, .07)
        line.append((x, DEEP + .02 + width * .25 + .1 * (z < .2), z))
        if forks and len(line) in (6, 8) and z > .7:
            side = m.pick((-1, 1))
            root(m, [line[-2], (x + side * .1, DEEP + .025, z - .2)], width * .5, way + side * m.rnd(.05, .12), 0)
    tube(m, "bare", line, np.linspace(width, width * .4, len(line)) * .8, 6, tint="#a59a86")


def in_front(m):
    """The dog gave up on the fish years ago and sleeps in the warm."""
    animals.dog(m, 1.55, DEEP + .6, 0, 15, "side", "tan")
    with m.along((RIGHT, DEEP), (LEFT, DEEP)):
        signs_more.sandwich(m, lines=(("PESCADO", "butter"), ("AHUMADO", "butter"), ("toca la campana", "chalk")), x=4.9, y=-.75, turn=8)
        household.plastic_crate(m, 4.05, -.45, 0, 4, "royal"), household.plastic_crate(m, 4.07, -.44, .25, -5, "red")
