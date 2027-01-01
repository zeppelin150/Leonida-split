"""The room of Captain Terry's: dark boards, a bar across the back, a tree that was there first, a stone over somebody in the floor, and sixty years of business
cards, number plates and underwear between the beams."""
import math

import numpy as np

from parts import barroom, fittings, lamps, props, signs_more
from parts.plants_more import trunk
from parts.shopfront import counter
from parts.wear import stain
from shop import letters as writing
from shop.mesh import unit
from shop.outline import grow
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from . import lm_bars_bits as bits
from .lm_bars_bits import sized
from .lm_bars_terry import CEIL, DOOR, FLOOR, FRONT, LEFT, SIDE_DOOR, TALL, BACK

X0, X1, Y0, Y1 = TALL + .08, LEFT - .16, -1.9, FRONT - .14
TREE = (2.35, 1.5)
BAR = .85                                                        # the y of its front
REGULARS = ("DOT", "BIG LOU", "SKIP", "REV", "MARGE", "NO. 7", "OTTO")


def hall(m):
    """Everything one sees from either door."""
    shell(m), ceiling(m), bar(m), tree(m), tables(m), on_walls(m), stone(m)


def shell(m):
    """Floor, walls and posts. The boards are worn pale from the door to the bar."""
    mid, w, h = LEFT - DOOR[0], DOOR[1], DOOR[2]
    side, sw, sh = BACK + SIDE_DOOR[0], SIDE_DOOR[1], SIDE_DOOR[2]
    holes = {"f": [(mid - w / 2, FLOOR, mid + w / 2, h)], "r": [(side - sw / 2, FLOOR, side + sw / 2, sh)]}
    floor(m, "bare", [(X0, Y0), (X1, Y0), (X1, Y1 + .1), (X0, Y1 + .1)], FLOOR - .004, cut=1.2, tint="#a88a66")
    bits.room(m, X0, Y0, X1, Y1, FLOOR, CEIL, "#463726", holes, stuff="paint", dado="#33261c", smoke=.9)
    bits.dropped(m, ("blot", "mud", "oil"), 14, X0 + .5, BAR + .4, X1 - .5, Y1 - .4, FLOOR, (.4, 1.3), (.3, .6))
    for x, y in ((-1.4, 3.6), (4.2, 3.6), (-1.4, 6.6)):
        beam(m, "varnish", (x, y, FLOOR), (x, y, CEIL - .2), .17, .17, bevel=.02, tint="#4a3322")
        for z in (1.2, 1.55, 1.95):
            signs_more.notice(m, m.pick(("open", "closed", "warning", "danger")), x, z, .128, hold="stuck", y=y - .0815)


def ceiling(m):
    """Beams, boards, and what is pinned, nailed or thrown up there."""
    floor(m, "dark", [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)], CEIL, cut=1.4, flip=True, tint="#6a5440")
    for k, y in enumerate(np.arange(-1.1, 8.5, 1.35)):
        beam(m, "dark", (X0, y, CEIL - .1), (X1, y, CEIL - .1), .13, .2, bevel=.006, tint="#54402f")
        for x in np.arange(X0 + .25, X1 - .2, .36) * (y > .2):
            if x and m.chance(.88):
                with m.at(x + m.rnd(-.03, .03), y + .0615, CEIL - .1, turn=180):
                    signs_more.notice(m, m.pick(("plate_leonida", "plate_sol", "plate_taxi", "plate_boat", "plate_sol")), 0, m.rnd(-.01, .01), m.rnd(.27, .33), hold="stuck")
    bits.cards(m, X0 + .1, .2, X1 - .1, Y1 - .05, CEIL, 1500, wide=.13)
    bits.laundry(m, (X0 + .1, 7.35, 2.78), (X1 - .2, 6.9, 2.78), 26)
    bits.laundry(m, (X0 + .1, 2.6, 2.74), (1.9, 2.4, 2.74), 17)
    for x, y in ((1.0, 5.4), (-2.3, 5.2)):
        lamps.ceiling_fan(m, x, y, CEIL, drop=.3, r=.58, tint="#4a3526", light=False, plain=True)
    for x, y, lit in ((1.2, 7.7, 1), (-.9, 2.1, 1), (3.9, 4.4, 1), (-2.6, 2.1, 0), (.6, 2.1, 0), (-2.6, 7.3, 0)):
        rod(m, "iron", (x, y, 2.3), (x, y, CEIL), .006, 4, end="none", tint="black")
        lathe(m, "gloss", [(0, .125), (.05, .12), (.165, -.005), (.17, .0), (.06, .13), (.03, .16)], x, y, 2.16, 12, limit=80, tint=m.pick(("bottle", "oxblood", "mustard")))
        lamps.bulb(m, x, y, 2.18, .035, lights=bool(lit))


def bar(m):
    """Varnish on old hatch covers, taps, stools with owners, and a wall of bottles with the only mirror in the house."""
    counter(m, ((1.45, Y0), (1.45, BAR), (X0, BAR)), 1.08, .58, "boards", "#5a2f22", "varnish", trim="#3a211a")
    with m.at(0, 0, FLOOR):
        barroom.taps(m, .1, BAR - .28, .98, tints=("royal", "yellow", "red", "white"))
        barroom.drinks(m, [(1.2, BAR - .12), (-.9, BAR - .1), (-2.3, BAR - .15), (-.35, BAR - .08)], .97)
        barroom.bell(m, 1.45, 2.1, BAR - .5)
    for k, name in enumerate(REGULARS):
        bits.perch(m, 1.0 - k * .66, BAR + .46 + m.rnd(-.05, .09), FLOOR, name if k != 3 else "REV.", m.pick(("oxblood", "bottle", "navy", "mustard", "#7a5535")), "cream", turn=m.rnd(0, 90))
    bits.perch(m, 1.95, -.6, FLOOR, "RESERVED", "black", "red")
    with m.along((1.3, Y0), (X0, Y0)):
        barroom.back_bar(m, .25, 4.6, 1.15, 2.25, y=-.02, rows=3)
        box(m, "varnish", (.2, -.5, FLOOR), (4.65, 0, 1.02), bevel=.01, hide="bf", tint="#5a3d2a")
        for x in (1.0, 1.9, 2.8, 3.7):
            box(m, "gloss", (x - .36, -.512, .3), (x + .36, -.5, .92), bevel=.006, hide="f", tint="#49231b")
        box(m, "steel", (.3, -.44, 1.02), (.75, -.1, 1.4), bevel=.01, tint="#a98a4a")          # the till, older than the man behind it
        box(m, "smooth", (.34, -.452, 1.24), (.71, -.44, 1.36), bevel=0, hide="f", tint="bone")
        signs_more.painted(m, "ICE 5 · GIN 4 · BOTH 8", 2.4, 2.46, .22, "western", "#d9b64a", fit=3.6, left=.9, y=-.02)
    with m.along((X1, Y0), (1.5, Y0)):                               # left of the bar, behind the tree: the two doors nobody may mix up
        for x, word in ((1.0, "GULLS"), (2.5, "BUOYS")):
            plain_door(m, x, word)


def plain_door(m, x, word):
    """A door of a washroom, with what is painted on it."""
    with m.at(x - .4, -.03, FLOOR):
        bits.boarded(m, .8, 2.02, "#6e2f24", 5, back=False)
        writing.flat(m, "gloss", [("bone", sized(word, .6, .13, "western", .4, 1.52))], -.024)


def tree(m):
    """It was here before the roof was. A trunk as thick as a barrel made of roots that grew together, and the iron ring that holds the beer bell."""
    x, y = TREE
    z = np.array([-.15, .1, .5, 1.1, 1.8, 2.5, 3.2, 3.9, 4.6])
    line = np.stack([x + .10 * np.sin(z * .9), y + .09 * np.sin(z * .7 + 1), z], -1)
    trunk(m, line, np.array([.62, .5, .38, .33, .31, .32, .33, .34, .3]), "#a3927c", 14, .0, .07, "bark")
    way, a = unit(line[-1] - line[-2]), np.arange(14) * np.pi / 7          # its head between the limbs, over the roof, closed along the edge that trunk() leaves
    side = unit(np.cross((0, 1., 0), way))
    rim = line[-1] + (np.cos(a)[:, None] * side + np.sin(a)[:, None] * np.cross(way, side)) * (.3 + .021 * (-1.) ** np.arange(14))[:, None]
    m.put("bark", [*rim, line[-1] + (0, 0, .09)], [(j, (j + 1) % 14, 14) for j in range(14)], tint="#a3927c")
    for k in range(9):
        a = k * 2.399
        c, s, r = math.cos(a), math.sin(a), m.rnd(.3, .36)
        q = [(x + c * r * (1.9 - .9 * min(1, t * 2.2)) + .1 * math.sin(h * .9), y + s * r * (1.9 - .9 * min(1, t * 2.2)) + .05, h) for t, h in zip(np.linspace(0, 1, 6), (.08, .3, .8, 1.6, 2.5, 3.4))]
        tube(m, "bark", q, np.linspace(.09, .035, 6) * m.rnd(.7, 1.2), 6, end="none", tint=m.pick(("#9d8b74", "#8b7a65", "#b0a08a")))
    with m.at(x, y, 0):
        ring = np.linspace(0, 2 * np.pi, 15)
        fittings.loop(m, "iron", np.stack([.1 + .4 * np.cos(ring), .05 + .4 * np.sin(ring), 1.9 + 0 * ring], -1), .012, 5, tint="black")
        for a in np.linspace(.2, 2.9, 6):
            with m.at(.1 + .375 * math.cos(a), .05 + .375 * math.sin(a), 1.55 + .28 * math.sin(a * 5), turn=math.degrees(a) + 90):
                pasted(m, m.pick(("lost_parrot", "private", "poster_music", "for_rent", "notice")), .2, m.rnd(-1.6, 1.6))


def pasted(m, piece, w, lean):
    """A flat sheet on a round trunk: one sees its other side past the trunk's edge."""
    signs_more.notice(m, piece, 0, 0, w, hold="stuck", lean=lean)
    _, wide, tall, _ = signs_more.place(piece)
    a, b = w / 2 - .0002, w * tall / wide / 2 - .0002          # a hair smaller, or its own back shows at the edge
    with m.at(0, -.0042, 0, lean=lean):
        m.quads("paint", [[(a, 0, -b), (-a, 0, -b), (-a, 0, b), (a, 0, b)]], tint="#d9d3c4")


def tables(m):
    """A coffin that was ordered and never collected, now seats six. The rest is ordinary."""
    with m.at(-.55, 5.35, FLOOR, turn=24):
        shape = [(-.28, -.95), (.28, -.95), (.42, .4), (.24, .95), (-.24, .95), (-.42, .4)]
        for z0, z1, by, tint in ((.5, .72, .0, "#6b3f26"), (.72, .76, .045, "#7c4b2d")):
            ring = grow(np.array(shape), by) if by else np.array(shape)
            with m.at(0, 0, z0, tip=-90):
                plate(m, "varnish", ring, z1 - z0, y=-(z1 - z0), tint=tint)
        for y in (-.6, .55):
            box(m, "dark", (-.3, y - .04, 0), (.3, y + .04, .5), bevel=.006, tint="#3b2a1e")
        for y in (-.5, .2):
            for s in (-1, 1):
                fittings.hoop(m, (s * .43, y, .6), (1, 0, 0), .05, .009, "brass", 8)
        bits.lying(m, [("#d9b64a", sized("NEVER COLLECTED", .5, .09, "carved"))], 0, .25, .763)
        barroom.drinks(m, [(-.2, -.3), (.22, -.55), (.1, .6)], .765)
    for x, y, t in ((-1.25, 5.6, -70), (.25, 5.0, 100), (-.4, 4.1, 10)):
        bits.chair(m, x, y, FLOOR, t)
    for x, y in ((4.15, 7.55), (3.9, 2.75), (-2.9, 3.7)):
        bits.pedestal(m, x, y, FLOOR)
        for k in range(2):
            a = m.rnd(0, 360)
            bits.chair(m, x - .62 * math.sin(math.radians(a + 180 * k)), y + .62 * math.cos(math.radians(a + 180 * k)), FLOOR, a + 180 * k + 180)
    barroom.jukebox(m, X0 + .36, 5.2, FLOOR, turn=-90, tint="red")
    with m.at(0, 0, FLOOR):
        props.prop(m, "barrel", X0 + .5, 7.9, 0), props.prop(m, "barrel", 4.95, 2.2, 0)
        barroom.mic(m, X0 + 1.25, 7.75, .16, turn=-150), barroom.amp(m, X0 + .9, 6.7, .16, turn=-120)
    box(m, "dark", (X0, 6.3, FLOOR), (X0 + 1.9, Y1 - .05, FLOOR + .16), bevel=.008, tint="#4f3c2b")


def on_walls(m):
    """Photographs of people holding fish, a swordfish that lost, a board with the dead on it."""
    with m.along((X0, Y0), (X0, Y1)):
        barroom.marlin(m, 5.2, 2.15, -.03, 2.3)
        signs_more.posted(m, 8.2, 1.75, 2.0, 1.1, 5)
        signs_more.chalkboard(m, (("DIED OWING", "butter"), ("CAPT. TERRY | 41.20", "chalk"), ("OTTO (TWICE) | 12", "chalk"), ("THE MAYOR | 300", "chalk")), x=3.5, z=1.75, w=.9, h=.9, y=-.02)
    with m.along((X1, Y1), (X1, Y0)):
        signs_more.posted(m, 4.9, 1.7, 1.4, 1.1, 4)


def stone(m):
    """Somebody lies under the floor, and his stone is set level with the boards: most people stand on him while they wait for a beer."""
    with m.at(1.25, 4.1, FLOOR, turn=178):
        ring = np.array([(-.36, -.55), (.36, -.55), (.36, .3), *[(.36 * math.cos(a), .3 + .28 * math.sin(a)) for a in np.linspace(.2, math.pi - .2, 7)], (-.36, .3)])
        with m.at(0, 0, .018, tip=-90):
            plate(m, "stone", ring, .03, y=0., back=False, tint="#a8a69c")
        ink = "#3c3a35"
        words = sized("E. PRUITT", .58, .12, "carved", 0, .3) + sized("ICEMAN", .4, .08, "carved", 0, .12) + sized("1829 – 1871", .46, .07, "carved", 0, -.03) + sized("KEPT", .2, .07, "script", 0, -.22) + sized("HIS COOL", .4, .1, "script", 0, -.36)
        bits.lying(m, [(ink, words)], 0, 0, .0215, stuff="paint")
        stain(m, "blot", .1, -.1, .5, .6, .5, .0245, flat=True)
