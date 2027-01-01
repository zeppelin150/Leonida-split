"""Fort East Martini: a square tower in a ring of low vaulted galleries, a museum since the veterans dug the sand out of it.

The galleries open to the yard; the back is breached, and a round bastion stands at one corner of it. The walls keep the holes the bricklayers' scaffold stood in.
"""
import math

import numpy as np

from parts import wear
from shop.outline import clip, grow
from shop.solids import beam, box, floor, post

from . import lm_forts_east_street as street
from . import lm_forts_east_tower as tower
from . import lm_forts_east_yard as yard
from .lm_forts_brick import core, face, inside, jamb, lining, mend, missing, net, ragged, runs, scattered, voussoirs, wash
from .lm_forts_cells import funnel, loophole, room
from .lm_forts_ground import clumps, haze, rained
from .lm_forts_west import loose_arch
from .lm_forts_east_plan import BREACH, CORNERS, DECK, DRUM, FLOOR, FRONT, K, LEFT, RIGHT, ROOM, SIDES, TIMBER, TOP, BACK

COUNT = {id(FRONT): 7, id(LEFT): 6, id(BACK): 7, id(RIGHT): 6}


def fort(m):
    for side in SIDES:
        rooms(m, side), outside(m, side), yard_face(m, side)
    entry(m)
    breach(m)
    bastion(m)
    decks(m)
    tower.draw(m)
    street.draw(m)
    yard.draw(m)


def standing(side):
    """The numbers of the rooms that still have their vaults, along the face to the yard."""
    return [j for j in range(COUNT[id(side)]) if not (side is BACK and j in BREACH)]


def rooms(m, side):
    n = COUNT[id(side)]
    half, there = side.inner / n / 2, standing(side)
    with side.yard(m, FLOOR):
        for j in there:
            if side is FRONT and j == 3:
                continue
            ways = "l" * (j - 1 in there) + "r" * (j + 1 in there)
            with m.at(side.mids(n)[j][0], 0, 0):
                room(m, K, ROOM, half, ways, (.2, .2), port=not (side is FRONT and j < 3), gone=.008)


def span(side):
    """The stretches of a side that stand to their full height, along its outer wall."""
    if side is not BACK:
        return [(0, side.long)]
    a, b = breach_ends()
    return [(0, a), (b, side.long)]


def breach_ends():
    """Where the breach begins and ends along the back, going round the fort."""
    wide = BACK.inner / COUNT[id(BACK)]
    return BACK.first + BACK.inner - wide * (BREACH[-1] + 1), BACK.first + BACK.inner - wide * BREACH[0]


def openings(side):
    """Where the windows of a wall are, and the hole of its door; the front has one door, and no windows to the right of it, where the signs hang."""
    mids = [x for _, x in side.mids(COUNT[id(side)])]
    if side is FRONT:
        return mids[4:], [(mids[3] - .85, FLOOR, mids[3] + .85, FLOOR + 2.35)]
    return [mids[j] for j in standing(side)], []


def between(side):
    """Where a pair of slits for muskets stands between two windows; not where a board hangs, nor on the front."""
    mids = [side.mids(COUNT[id(side)])[j][1] for j in standing(side)] if side is not FRONT else []
    return [(a + b) / 2 for j, (a, b) in enumerate(zip(mids, mids[1:])) if a - b < 5 and not (side is LEFT and j % 2 == 0)]


def slits(m, side):
    """Draws those pairs in the wall's own frame and gives back the holes they need."""
    places = [(x + d - .1, 1.25, x + d + .1, 2.35) for x in between(side) for d in (-.24, .24)]
    for q in places:
        loophole(m, *q)
    return places


def outside(m, side):
    """A blank wall with small windows in heavy dark frames, rows of scaffold holes, salt and mended places."""
    sill, (lit, door) = ROOM.port[2], openings(side)
    with side.outside(m):
        holes = [(x - ROOM.port[0] / 2, FLOOR + sill, x + ROOM.port[0] / 2, FLOOR + sill + ROOM.port[1]) for x in lit] + door
        holes += slits(m, side)
        for a, b in span(side):
            face(m, K, [(a, -.6), (b, -.6), (b, TOP), (a, TOP)], holes=[q for q in holes if a < q[0] < b], cut=1.1)
            wear.band(m, "splash", a, b, 0, .55, .7, holes=door)
            haze(m, a + .1, b - .1, .02, TOP - .4, .27, clear=holes, drift=7)
        for x in lit:
            with m.at(x, 0, FLOOR):
                window(m, m.chance(.3))
            runs(m, x - 1., x + 1., FLOOR + sill - .2, 1, size=(.5, 1.1), strength=.6)
        weathered(m, side.long, [*holes, *gap(side)], [(a - .3, b - .3, c + .3, d + .3) for a, b, c, d in holes] + gap(side))


def weathered(m, long, clear, keep):
    """Rain marks, old whitewash, the holes the scaffold stood in, and two mended places, none of them where a window is."""
    runs(m, 0, long, TOP - .05, round(long / 3), clear, size=(.7, 1.7), strength=.7)
    wash(m, .5, long - .5, .1, 2.2, .22, clear=clear, tint="#cbb9b0")
    poles = [(x + m.rnd(-.12, .12), z) for z in (.95, 2.25, 3.55) for x in np.arange(.8 + .5 * (z == 2.25), long - .4, 1.55)]
    missing(m, K, [p for p in poles if not inside(*p, keep)], w=.13)
    missing(m, K, scattered(m, .3, long - .3, .4, TOP - .3, 16, keep))
    for _ in range(2):
        x = m.rnd(2, long - 3)
        if not any(a - 1.4 < x < c + .2 for a, _, c, _ in keep):
            mend(m, K, x, m.rnd(.5, 2.4), m.rnd(.8, 1.4), round(m.rnd(8, 16)), m.pick(["#c6b2ca", "#a48fab"]))


def gap(side):
    return [(breach_ends()[0], -1, breach_ends()[1], 9)] if side is BACK else []


def window(m, glazed):
    """A square window in a frame of black timber, iron bars in it, one pane boarded up now and then."""
    w, h, sill = ROOM.port
    for lo, hi in (((-w / 2 - .2, -.05, sill - .17), (w / 2 + .2, .12, sill + .02)), ((-w / 2 - .26, -.07, sill + h - .02), (w / 2 + .26, .12, sill + h + .2)),
                   ((-w / 2 - .17, -.04, sill + .02), (-w / 2 + .02, .12, sill + h - .02)), ((w / 2 - .02, -.04, sill + .02), (w / 2 + .17, .12, sill + h - .02))):
        box(m, "bare", lo, hi, .012, tint=TIMBER, vary=.1)
    tw, th, tz = w * .55, h * .72, sill + h * .14
    funnel(m, (w, h, sill), (tw, th, tz), .02, .481, "#4b3a35")
    if glazed:
        box(m, "bare", (-w / 2, .14, sill), (w / 2, .17, sill + h), 0, tint="#5f554b")
    for x in (-.2, 0, .2):
        beam(m, "iron", (x, .07, sill), (x, .07, sill + h), .022, .022, bevel=0, cut=9, end="none", tint="#2a2625")
    beam(m, "iron", (-w / 2, .075, sill + h / 2), (w / 2, .075, sill + h / 2), .03, .012, bevel=0, cut=9, end="none", tint="#2a2625")


def yard_face(m, side):
    """The face to the yard with the arches of the rooms, two courses of brick that stand out under the roof."""
    n, there = COUNT[id(side)], standing(side)
    with side.yard(m):
        pitch = side.inner / n
        for run in ([there] if side is not BACK else [there[:BREACH[0]], there[BREACH[0]:]]):
            a, b = run[0] * pitch, (run[-1] + 1) * pitch
            things = [(pitch * (j + .5), FLOOR, ROOM.arch) for j in run]
            face(m, K, [(a, -.1), (b, -.1), (b, DECK + .12), (a, DECK + .12)], things, cut=1.1)
            clear = [q for x, z, c in things for q in c.boxes(x, z)]
            runs(m, a, b, DECK, round((b - a) / 3), clear, size=(.6, 1.3))
            wear.band(m, "splash", a, b, 0, .5, .7, holes=clear)
            missing(m, K, scattered(m, a + .2, b - .2, .3, DECK - .2, round((b - a) * .9), clear))
            shut = "f" + "l" * (run[0] == 0) + "r" * (run[-1] == n - 1)                       # at the breach one sees their ends
            for k in range(2):
                box(m, K.stuff, (a, -.045 * (k + 1), DECK - .3 + k * K.course), (b, .0, DECK - .3 + (k + 1) * K.course), 0, hide=shut, tint="#a5848f", cut=1.5)
        if side is LEFT:
            stair(m, pitch * 4.95)


def entry(m):
    """The way in: the middle room of the front, its back wall pierced by a plain square door with a beam of black timber over it."""
    a, back, deep = ROOM.arch, ROOM.deep - ROOM.wall, ROOM.deep
    with FRONT.yard(m, FLOOR), m.at(FRONT.inner / 2, 0, 0):
        voussoirs(m, K, a, 0, 0, 0, (.2, .2))
        lining(m, K, a, 0, back, jambs=False, tint=ROOM.pale, lip=(.002, 0))
        for ends in (((-a.w / 2, 0), (-a.w / 2, back)), ((a.w / 2, back), (a.w / 2, 0))):
            with m.along(*ends):
                cheek(m, back, FRONT.inner / 14 - a.w / 2)
        with m.at(0, back, 0):
            face(m, K, [(-a.w / 2, 0), (a.w / 2, 0), *a.bow()], holes=[(-.85, 0, .85, 2.35)], tint=ROOM.pale)
        floor(m, ROOM.ground, [(-a.w / 2, 0), (a.w / 2, 0), (a.w / 2, back), (-a.w / 2, back)], 0, cut=1.6, tint=ROOM.paint)
        floor(m, "stone", [(-.85, back), (.85, back), (.85, deep), (-.85, deep)], 0, tint="#a39c90")
        for s in (-1, 1):
            jamb(m, K, s * .85, -s, (back, (back + deep) / 2, deep), (0, 1.2, 2.35), ROOM.pale)
        box(m, "bare", (-1.15, back - .03, 2.35), (1.15, deep + .03, 2.6), .012, tint=TIMBER, cut=2)
        for s in (-1, 1):                                                               # its two leaves, folded back against the cheeks
            box(m, "bare", (s * .84 - .03, back + .25, .03), (s * .84 + .03, back + 1.05, 2.3), .008, tint="#473a34")
            for z in (.5, 1.75):
                box(m, "iron", (s * .8 - .012, back + .27, z), (s * .8 + .012, back + 1.03, z + .07), 0, tint="#2a2625")


def cheek(m, back, thick):
    """One side of the way in, with the low arch to the room beside it."""
    spring, mid = ROOM.arch.spring, back / 2
    face(m, K, [(0, 0), (back, 0), (back, spring), (0, spring)], [(mid, 0, ROOM.way)], tint=ROOM.pale)
    lining(m, K, ROOM.way, 0, thick + .002, mid, 0, tint=ROOM.pale)
    floor(m, ROOM.ground, [(mid - .7, -.002), (mid + .7, -.002), (mid + .7, thick), (mid - .7, thick)], 0, tint=ROOM.paint)


# what fell ------------------------------------------------------------------------------------------------------------------

def breach(m):
    """Three rooms without a roof: the wall down to a man's waist, one rib still standing, the sea wind and grass in them."""
    a, b = breach_ends()
    with BACK.outside(m):
        with m.at(a, 0, 0):
            long = b - a
            ragged(m, K, [(0, 3.7), (.6, 3.5), (1.6, 2.3), (3., 1.3), (5.2, .9), (6.6, .9), (8.6, 1.5), (10.2, 2.6), (11.4, 3.5), (long, 3.7)], .8, ends="", cut=1.1)
            for x, s in ((0, 1), (long, -1)):                                            # the kerb of the roof ends here
                jamb(m, K, x, s, (0, .35), (DECK + .12, TOP)), jamb(m, K, x, s, (0, .03), (DECK, DECK + .12))
            core(m, [(1.5, 2.3), (3., 1.3), (5., .95)], .7, .3, y=.05), core(m, [(7., 1.1), (8.6, 1.5), (10.3, 2.6)], .7, .3, y=.05)
    wide = BACK.inner / COUNT[id(BACK)]
    with BACK.yard(m):
        x0, x1 = wide * BREACH[0], wide * (BREACH[-1] + 1)
        for x, points in ((x0 + wide, [(0, 1.6), (.35, 2.2), (.8, 1.3)]), (x1 - wide, [(0, 2.5), (.4, 2.9), (.8, 2.2)])):
            with m.at(x - .4, 0, 0):
                ragged(m, K, points, .7, brick=.2)
        rib(m, x1 - wide / 2)
        for x, s in ((x0, 1), (x1, -1)):                                                 # where the vaults broke off: the cut through the building
            ends = ((x, ROOM.deep - .02), (x, 0)) if s < 0 else ((x, 0), (x, ROOM.deep - .02))
            with m.along(*ends):
                face(m, K, [(0, -.1), (ROOM.deep - .02, -.1), (ROOM.deep - .02, DECK + .12), (0, DECK + .12)], cut=1.1, tint="#98788a")
                core(m, [(.2, DECK - .1), (2.5, DECK - .05), (4.7, DECK - .1)], .6, .3, y=-.07)
        floor(m, "sand", [(x0, 0), (x1, 0), (x1, ROOM.deep - .7), (x0, ROOM.deep - .7)], FLOOR - .02, tint="#c8b79a")
        yard.rubble(m, x0 + 1.5, 3.1, 1.5), yard.rubble(m, x1 - 1.6, 3.4, 1.2), yard.rubble(m, x0 + 6.4, 3.9, .7)


def rib(m, x):
    """One arch of a fallen vault, seen from all sides."""
    with m.at(0, 2.2, FLOOR):
        loose_arch(m, x, (1., -1.), .5, ROOM.arch, K)
        for s, c in ((-1, x - ROOM.arch.w / 2 - .46), (1, x + ROOM.arch.w / 2)):
            with m.at(c, 0, 0):
                ragged(m, K, [(0, ROOM.arch.spring + .05), (.46, ROOM.arch.spring + .05)], .5, foot=-.3, ragged_=0)


def bastion(m):
    """A round bastion at the corner, a little higher than the walls, with a ring of corbels."""
    x, y, r = DRUM
    whole = np.linspace(0, 2 * math.pi, 25)
    high, t = TOP + .55, whole[6:]
    hoop(m, t, [(r, z) for z in (-.6, .6, 1.8, 3.0, high - .55)])
    hoop(m, t, [(r + .09, high - .45), (r + .09, high)])
    hoop(m, t, [(r, high - .55), (r + .09, high - .45)], (.6, -.8))
    hoop(m, whole, [(r - .3, high), (r + .09, high)], (0, 1))
    hoop(m, whole, [(r - .3, DECK + .1), (r - .3, high)], (-1, 0))
    hoop(m, whole[:8], [(r + .09, high), (r + .09, DECK)])
    for a, s in ((whole[0], -1), (whole[7], 1)):                                                # the two ends of that, which one sees from the roofs
        out = np.array([math.cos(a), math.sin(a)])
        net(m, K, [[(*(DRUM[:2] + out * d), z) for d in (r - .02, r + .09)] for z in (DECK, high)], (-s * out[1], s * out[0], 0), [[(d, z) for d in (r - .02, r + .09)] for z in (DECK, high)])
    floor(m, "cement", np.stack([x + (r - .3) * np.cos(whole[:-1]), y + (r - .3) * np.sin(whole[:-1])], -1), DECK + .1, cut=3, tint="#a89f95")
    for a in (200, 240, 285):
        c = math.radians(a)
        with m.at(x + r * math.cos(c), y + r * math.sin(c), 1.5, turn=a + 90):
            box(m, "dark", (-.07, -.012, 0), (.07, .05, .85), 0), box(m, "stone", (-.2, -.03, .85), (.2, .05, 1.02), .01, hide="f", tint="#b3aea4")


def hoop(m, t, rings, look=(1, 0)):
    """A band of brick round the bastion's middle, over the angles t: rings are (radius, height), look is how far it faces outwards and how far up."""
    rows = np.array([np.stack([DRUM[0] + r * np.cos(t), DRUM[1] + r * np.sin(t), np.full(len(t), z)], -1) for r, z in rings])
    way = np.stack([look[0] * np.cos(t), look[0] * np.sin(t), np.full(len(t), float(look[1]))], -1)
    flat = rows[..., :2] if look == (0, 1) else np.array([np.stack([DRUM[2] * t, np.full(len(t), z)], -1) for _, z in rings])
    net(m, K, rows, np.broadcast_to(way, rows.shape), flat)


# the roofs -------------------------------------------------------------------------------------------------------------------

def decks(m):
    """Old cement over the vaults, a low kerb of brick round the outside, and the pale concrete boxes the army's wiring left."""
    rim = grow(CORNERS, -.35)
    for k, side in enumerate(SIDES):
        whole = np.array([rim[k], rim[(k + 1) % 4], side.ib, side.ia])
        for a, b in span(side):
            p, q = side.a + side.way * a, side.a + side.way * b
            inward = np.array([-side.way[1], side.way[0]]) * 9
            floor(m, "cement", clip(whole, np.array([p - inward, q - inward, q + inward, p + inward])), DECK + .12, cut=1.9, tint="#a89f95")
            with side.outside(m):
                kerb(m, a, b, max(a, .35), min(b, side.long - .35))
            with side.outside(m, DECK + .1215):
                rained(m, a + 2.2, b - 2.2, 1.7, 3.6, round((b - a) / 3.2))
                clumps(m, [(m.rnd(a + .6, b - .6), m.pick([.5, .55, 4.6])) for _ in range(round((b - a) / 3))], 0, .17, 4, ("straw", "grass"))
        with side.outside(m, DECK + .1):
            for j in standing(side):
                if m.chance(.72):
                    crate(m, side.mids(COUNT[id(side)])[j][1] + m.rnd(-.4, .4), 1.1, m.rnd(1.5, 2.3))


def kerb(m, a, b, lo, hi):
    """The low wall along the edge of a roof, from a to b outside and from lo to hi inside."""
    x, z = np.meshgrid(np.linspace(lo, hi, 9), (DECK + .12, TOP))
    net(m, K, np.stack([x, np.full(x.shape, .35), z], -1), (0, 1, 0), np.stack([x, z], -1))
    top = np.array([np.stack([np.linspace(*ends, 12), np.full(12, y), np.full(12, TOP)], -1) for y, ends in ((0, (a, b)), (.35, (lo, hi)))])
    net(m, K, top, (0, 0, 1), top[..., (1, 0)])


def crate(m, x, y, w):
    """A pale concrete box, its halves not quite in line."""
    for s in (-1, 1):
        box(m, "concrete", (x + (s - 1) * w / 4 + .01, y - .5 + m.rnd(-.02, .02), -.02), (x + (s + 1) * w / 4 - .01, y + .5, m.rnd(.72, .78)), .02, tint="#d6cfbd", vary=.06)


def stair(m, x1):
    """An iron stair from the yard to the roof of the galleries, along the face of the wall."""
    n, high, wide = 18, DECK + .12, 1.05
    going = .27
    for j in range(n):
        x = x1 - going * (j + 1)
        box(m, "steel", (x, -wide, high * (j + 1) / n - .04), (x + going + .02, -.1 if j < n - 1 else 0, high * (j + 1) / n), 0, tint="#4b5a55")          # the last one reaches the roof
    for y in (-wide, -.1):
        beam(m, "steel", (x1, y, .02), (x1 - going * n, y, high - .05), .04, .2, bevel=0, cut=9, tint="#3e4a47")
    for j in range(0, n + 1, 3):
        x = x1 - going * j
        post(m, "steel", x, -wide, high * j / n - .05, high * j / n + .95, .035, bevel=0, tint="#3e4a47")
    for up in (.5, .95):
        beam(m, "steel", (x1, -wide, up), (x1 - going * n, -wide, high + up), .035, .035, bevel=0, cut=9, tint="#3e4a47")
