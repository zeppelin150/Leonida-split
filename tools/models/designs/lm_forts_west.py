"""Fort West Martini: five gun rooms under scalloped brick, the arches of three more with the sky in them, and the wall on the beach that has come down in steps.

The street is at +y. From there, left to right: the orchid room, a room walled up long ago, the gardeners' room, the way in, the club's room, and the ruin.
"""
import math

import numpy as np

from parts import plants, wear
from shop.finish import noise
from shop.mesh import net_normals
from shop.outline import lines
from shop.solids import box, floor

from . import lm_forts_west_garden as garden
from . import lm_forts_west_life as life
from .lm_forts_ground import haze
from .lm_forts_brick import Arch, Kiln, core, face, lay, lining, mend, missing, net, opening, ragged, roots, runs, scattered, skinned, voussoirs, wash

OLD = ("#8a4a3c", "#8a4a3c", "#96564a", "#7c4136", "#7c4136", "#a8695a", "#5d3a34", "#b98a78")
K = Kiln("#e6d9f2", paints=OLD, mortar="#cfc4ac", salt=.55, damp=.45)
HALF, FRONT, BACK, INNER = 17.5, 12., -13.2, 6.9          # half the front, the faces of front and beach wall, the garden side of the gun rooms
BAY, THICK = 5., .55
DOOR = Arch(3.5, 1.45, 1.25, 16)                            # the arch of every gun room, to the street and to the garden
VAULT = Arch(4.1, 2.1, 1.1, 14)
SCALLOP = Arch(BAY, 3.1, .95, 10)                          # the crest over each
PALE = "#c6c4bb"


def fort(m):
    front(m)
    rooms(m)
    roofs(m)
    ruin(m)
    beach_wall(m)
    side_wall(m)
    garden.ground(m)
    garden.terrace(m)
    garden.pond(m)
    garden.gazebo(m)
    garden.green(m)
    life.street(m)
    life.orchid_room(m)
    life.club(m)
    life.yard(m)
    garden.knot(m)


def bays(count=5):
    """The middles of the standing rooms along the front, seen from the street from left to right."""
    return [BAY * (j + .5) for j in range(count)]


def scalloped(m, things, y=0., flip=False, count=5, holes=()):
    """A face whose top goes up and down over the rooms like a row of waves."""
    long = BAY * count
    face(m, K, [(0, -.6), (long, -.6), (long, SCALLOP.spring), (0, SCALLOP.spring)], things, holes, y, flip=flip)
    for x in bays(count):
        bow = SCALLOP.bow() + (x, 0)
        low = np.stack([bow[:, 0], np.full(len(bow), SCALLOP.spring)], -1)
        i, n = np.arange(len(bow) - 1), len(bow)
        lay(m, K, np.concatenate([low, bow]), np.concatenate([np.stack([i, i + n, i + n + 1], -1), np.stack([i, i + n + 1, i + 1], -1)]), y, flip)


def front(m):
    """The wall to the street, its crest a band of bricks on end that grey lichen has settled on."""
    way = [(x, 0., DOOR) for x in bays()]
    with m.along((HALF, FRONT), (HALF - 5 * BAY, FRONT)):
        scalloped(m, way)
        scalloped(m, way, THICK, True)
        clear = [b for x in bays() for b in DOOR.boxes(x)]
        for j, x in enumerate(bays()):
            opening(m, K, DOOR, x, 0, 0, THICK, (.23, .23), gone=.01)
            crest(m, x, THICK)
            if j % 2:
                runs(m, x - 2.4, x + 2.4, SCALLOP.spring + .3, 3, clear, size=(.5, 1.1))
        for j, y in ((1, .2), (4, .16)):
            infill(m, j, y)
        for x0, x1, z1 in ((0, 8.4, 3.), (12., 19.5, 2.9)):
            wash(m, x0, x1, 0, z1, .3, clear=clear)
        haze(m, .1, 24.9, .02, 2.8, .26, clear=clear, drift=23)
        mend(m, K, 10.02, .55, .9, 9), mend(m, K, 24.2, 1.7, .7, 6, "#d9c2b4")
        missing(m, K, scattered(m, .3, 24.7, .4, 3., 26, clear))
        wear.band(m, "splash", 0, 25, 0, .5, .5, holes=clear)


def crest(m, x, thick, spring=None):
    """The top of one scallop: bricks on edge across the wall, and grey stains below them."""
    s = SCALLOP
    bow = s.bow() + (x, 0)
    run = np.linspace(0, 5.4, len(bow))
    n = np.stack([(bow[:, 0] - x) / s.r, 0 * run, (bow[:, 1] - s.mid) / s.r], -1)
    net(m, K, [[(q[0], y, q[1]) for q in bow] for y in (0, thick + .006)], n, [[(y, r) for r in run] for y in (0, thick + .018)], "#b9aaa0", salt=.9)
    low = Arch(BAY, s.spring - .2, .95, 10)
    low.r, low.mid, low.half = s.r - .209, s.mid, s.half                    # the bricks lie on the true curve: they must stay below the ten straight pieces that cover them
    for side in (0, 1):
        with m.at(x, thick if side else 0, 0, turn=180 * side):
            voussoirs(m, KGREY, low, 0, 0, 0, (.2,), plain=bool(side), out=.035)


GREY = ("#8b8074", "#9a8f83", "#7a6d64", "#a2978a", "#8b5f52", "#6b625b")
KGREY = Kiln("#c9b0a6", paints=GREY, mortar="#8f887b", salt=.7, damp=.6)


def infill(m, j, y):
    """A gun room's arch walled up long ago with other bricks, two slits left for air."""
    x, late = bays()[j], Kiln(("#ab95a6", "#b8a3ac")[j > 2], "redbrick", 1., .0667, OLD, salt=.5, bloom=(.78, .64, .74))
    slits = [(x - .95, 1.1, x - .8, 1.8), (x + .8, 1.1, x + .95, 1.8)] if j == 1 else [(x - 1.5, .885, x - .55, 2.0), (x + .0, 0, x + 1.06, 2.14)]
    base = [(x - DOOR.w / 2, -.1), (x + DOOR.w / 2, -.1), (x + DOOR.w / 2, DOOR.spring), (x - DOOR.w / 2, DOOR.spring)]
    low, high = ([h for h in slits if (h[3] > DOOR.spring) == up] for up in (False, True))
    for d, flip in ((y, False), (y + .24, True)):
        face(m, late, base, holes=low + [(a, b, c, DOOR.spring) for a, b, c, _ in high], y=d, flip=flip)
        lunette(m, late, x, high, d, flip)
    for q in slits:
        cheeks(m, late, q, y)


def cheeks(m, late, q, y):
    """The four sides of a square hole through a thin wall."""
    a, b, c, d = q
    sides = (((a, a), (b, d), (1, 0, 0)), ((c, c), (b, d), (-1, 0, 0)), ((a, c), (d, d), (0, 0, -1)), ((a, c), (b, b), (0, 0, 1)))
    for (x0, x1), (z0, z1), n in sides:
        net(m, late, [[(x0, e, z0), (x1, e, z1)] for e in (y, y + .24)], n, [[(e, z0), (e + x1 - x0, z1)] for e in (0, .24)])


def lunette(m, late, x, high, y, flip):
    """The round head of a walled-up arch, above the springing, with the openings in high cut out of it."""
    bow = DOOR.bow() + (x, 0)
    stops = sorted({*bow[:, 0].round(5), *np.reshape(high, (-1, 4))[:, (0, 2)].ravel()})
    over = np.interp(stops, bow[::-1, 0], bow[::-1, 1])
    for a, b, p, q in zip(stops, stops[1:], over, over[1:]):
        foot = next((h[3] for h in high if h[0] - 1e-6 <= a and b <= h[2] + 1e-6), DOOR.spring)
        lay(m, late, [(a, foot), (b, foot), (b, max(q, foot)), (a, max(p, foot))], [(0, 1, 2), (0, 2, 3)], y, flip)


def rooms(m):
    """The five rooms: a barrel vault each, brick underfoot, the walls between them pierced by a low arch where the powder went through."""
    way = Arch(1.5, 1.4, .6, 8)
    with m.along((HALF, FRONT), (HALF - 5 * BAY, FRONT)):
        deep = FRONT - INNER
        for j, x in enumerate(bays()):
            vault(m, x, deep)
            floor(m, "brickfloor", [(x - DOOR.w / 2 - .3, .01), (x + DOOR.w / 2 + .3, .01), (x + DOOR.w / 2 + .3, deep - .01), (x - DOOR.w / 2 - .3, deep - .01)], .05, tint="#cdb5a8")
            for s, open_ in ((-1, j in (1,)), (1, j in (0,))):
                room_side(m, x, s, deep, way if open_ else None)
        with m.at(0, deep, 0, turn=180), m.at(-5 * BAY):
            garden_side(m)


def room_side(m, x, s, deep, way):
    """One wall of a gun room from the front wall to the back one, with half of the arch through it if there is one."""
    a, b = ((x - 2.05, THICK), (x - 2.05, deep - THICK)) if s < 0 else ((x + 2.05, deep - THICK), (x + 2.05, THICK))
    long, things = deep - 2 * THICK, [(2.0, .05, way)] if way else []
    with m.along(a, b):
        face(m, K, [(0, 0), (long, 0), (long, VAULT.spring), (0, VAULT.spring)], things)
        for u, z, w in things:
            opening(m, K, w, u, z, 0, .45, (.2,))
            way = [(u - w.w / 2, -.02), (u + w.w / 2, -.02), (u + w.w / 2, .452), (u - w.w / 2, .452)]
            m.quads("brickfloor", [[(*q, z - .0008) for q in way]], [way], tint="#cdb5a8")                # the floor goes through under it


def vault(m, x, deep):
    """The barrel over one room, a hand wider and higher than its two arches."""
    lining(m, K, VAULT, THICK, deep - THICK, x, 0, jambs=False)


def garden_side(m):
    """The same wall as in front, towards the garden, lower and plainer, ivy on it."""
    way = [(x, 0., DOOR) for x in bays()]
    scalloped(m, way)
    scalloped(m, way, THICK, True)
    clear = [b for x in bays() for b in DOOR.boxes(x)]
    for x in bays():
        opening(m, K, DOOR, x, 0, 0, THICK, (.23,))
        crest(m, x, THICK)
    runs(m, 0, 25, SCALLOP.spring + .2, 7, clear, size=(.6, 1.3))
    missing(m, K, scattered(m, .3, 24.7, .4, 3., 18, clear))
    mend(m, K, 15., 1.2, .8, 10)


def roofs(m):
    """A pale shell of lime concrete over each vault, black along the gutters between them, and the brick of the outer side."""
    deep = FRONT - INNER
    with m.along((HALF, FRONT), (HALF - 5 * BAY, FRONT)):
        for x in bays():
            bow = Arch(BAY, SCALLOP.spring - .02, .84, 10).bow() + (x, 0)
            ys = lines(THICK - .02, deep - THICK + .02, .8)
            p = np.array([[(q[0], y, q[1]) for q in bow[::-1]] for y in ys])
            sag = np.abs(np.linspace(-1, 1, len(bow)))
            tone = np.array([.62, .6, .55])[None, None] * (1 - .55 * sag[None, :, None] ** 5) * (1.1 - .55 * np.clip(noise(p.reshape(-1, 3), .9, 5) - .45, 0, 1)).reshape(len(ys), len(bow), 1)
            m.grid("concrete", p, net_normals(p), p[..., :2], tint=tone.reshape(-1, 3))
    low = HALF - 5 * BAY
    for a, b in (((HALF, INNER), (HALF, FRONT)), ((low, FRONT), (low, INNER))):
        with m.along(a, b):
            flank(m, deep)


def flank(m, deep):
    """The side of the outermost room, and inside along its top a narrow strip: its rim stands a little over the roof."""
    top = SCALLOP.spring
    for ys, zs, way in ((lines(0, deep, .9), (-.6, .4, 1.4, 2.4, top), -1), ((THICK - .02, deep - THICK + .02), (top - .06, top), 1)):
        net(m, K, [[(y, 0, z) for y in ys] for z in zs], (0, way, 0), [[(y, z) for y in ys] for z in zs])
    runs(m, 0, deep, top, 3, size=(.8, 1.9))
    missing(m, K, scattered(m, .2, deep - .2, .4, 2.9, 7))
    wash(m, .2, deep - .2, 0, 2.9, .3)


def ruin(m):
    """The last two rooms of the front and the three along the side, whose vaults came down: piers of any height, and arches with the sky in them."""
    with m.along((HALF - 5 * BAY, FRONT), (-HALF, FRONT)):
        ragged(m, K, [(0, 3.3), (.5, 3.2), (.8, 1.9), (1.0, 1.5)], .6, ends="lr")
        ragged_pier(m, 4.15, 5.75, [(0, 1.5), (.3, 2.3), (.8, 2.7), (1.3, 2.5), (1.6, 1.6)])
        loose_arch(m, 2.57, (1., -1.), .6)
        ragged_pier(m, 8.9, 9.988, [(0, 1.5), (.5, 2.0), (1.088, 2.6)])
        loose_arch(m, 7.32, (1., .12), .6)
        loose_arch(m, 7.32, (-.62, -1.), .6)
    with m.along((-HALF, FRONT - .012), (-HALF, BACK)):
        ragged_pier(m, 0, 2.2, [(0, 2.7), (.9, 3.3), (1.6, 2.8), (2.2, 1.5)])
        for x, reach in ((3.95, ((1., -1.),)), (9.1, ((1., -1.),)), (14.25, ((1., .35), (-.8, -1.)))):
            for r in reach:
                loose_arch(m, x, r, .6)
        ragged_pier(m, 5.7, 7.35, [(0, 1.5), (.3, 2.8), (1., 3.1), (1.4, 2.5), (1.65, 1.5)])
        ragged_pier(m, 10.85, 12.5, [(0, 1.5), (.35, 2.6), (.9, 2.9), (1.65, 1.5)])
        with m.at(16., 0, 0):
            ragged(m, K, [(0, 1.5), (.6, 2.0), (2., 2.7), (4.3, 2.2), (6., 2.6), (8.28, 2.3)], .6, ends="lr")
            core(m, [(.8, 1.95), (2., 2.5), (4.3, 2.1), (6., 2.5), (8.1, 2.2)], .5, .22, y=.05)
            runs(m, 0, 8.2, 2.0, 4, size=(.8, 1.5))
            missing(m, K, scattered(m, .3, 8, .3, 1.8, 9))


def ragged_pier(m, x0, x1, points):
    """What is left of a pier between two arches."""
    with m.at(x0, 0, 0):
        ragged(m, K, points, .6, brick=.18)


def loose_arch(m, x, reach, thick, a=DOOR, k=K):
    """An arch with nothing on it: its bricks in front and behind, its back and its belly. reach: from where to where it still stands, 1 and -1 being its feet."""
    n = max(2, round(a.steps * (reach[0] - reach[1]) / 2))
    for back, r in enumerate((reach, (-reach[1], -reach[0]))):
        with m.at(x, thick * back, 0, turn=180 * back):
            voussoirs(m, k, a, 0, 0, 0, (.23, .23), reach=r, gone=.03)
    ys = np.array([-.002, thick + .002])                                    # out to the mortar between the bricks
    for by, s in ((0., -1), (.46, 1)):
        bow = a.bow(by, n, *reach)
        way = s * (bow - (0, a.mid)) / (a.r + by)
        run = np.linspace(0, a.half * (reach[0] - reach[1]) * (a.r + by), n + 1)
        across(m, k, bow + (x, 0), np.insert(way, 1, 0, axis=1), ys, run)
    for e, s in zip(reach, (1, -1)):
        t = e * a.half
        ends = np.array([(x + (a.r + b) * math.sin(t), a.mid + (a.r + b) * math.cos(t)) for b in (0, .46)])
        across(m, k, ends, np.array([(s * math.cos(t), 0, -s * math.sin(t))] * 2), ys, np.array([0, .46]))


def across(m, k, line, way, ys, run):
    """A strip of brick from ys[0] to ys[1] whose edge is a line (x, z); way is where each of its points looks, run how far along it lies."""
    p = np.array([np.insert(line, 1, y, axis=1) for y in ys])
    net(m, k, p, np.broadcast_to(way, p.shape), np.stack(np.meshgrid(ys, run, indexing="ij"), -1))


def beach_wall(m):
    """The wall on the sand: high at its left, down in two steps to the gap where the gazebo looks out, its white core showing."""
    points = [(0, 2.0), (2.5, 2.1), (3.4, 2.5), (7.8, 2.6), (8.0, 3.3), (15.3, 3.35), (15.5, 2.2), (18.2, 2.1), (18.6, 2.5), (23, 2.45), (26., 2.3), (29, 1.7), (31.5, 1.5), (35, 2.1)]
    with m.along((-HALF, BACK), (HALF, BACK)):
        ragged(m, K, points, .9, ends="lr", cut=1.)
        for part, deep, thick in (([(2.2, 2.35), (4., 2.75), (7.9, 2.75)], .75, .45), ([(18.3, 2.35), (20, 2.6), (23, 2.5), (25.8, 2.3)], .7, .35), ([(28.5, 1.8), (31, 1.55), (34.6, 1.9)], .8, .3)):
            core(m, part, deep, thick, y=.08)
        haze(m, .1, 34.9, .02, 1.9, .3, drift=22)
        runs(m, 0, 27.3, 1.9, 8, size=(.9, 1.8))
        missing(m, K, scattered(m, .4, 34.6, .5, 2., 34) + [(8.4 + 1.15 * i, 2.35) for i in range(6)])
        mend(m, K, 21.5, .2, 1.3, 12), mend(m, K, 12.2, 1.3, .7, 7, "#d9c2b4")
        wear.band(m, "splash", 0, 35, 0, .6, .8)
        for x0, x1, z1, much in ((.5, 8., 2., .5), (15.5, 25.5, 2., .5), (27., 34., 1.4, .5)):
            wash(m, x0, x1, .05, z1, much, tint="#c9b6a8")
        for spot in ((4.9, 1.45, 3.6, .9), (19.6, 1.25, 2.6, .85), (31.2, .6, 3.2, .75), (13.3, 1.9, 1.3, .8)):
            skinned(m, K, *spot)
        life.graffiti(m)


def side_wall(m):
    """The wall on the left, whole but for its top."""
    points = [(0, 2.1), (2.1, 2.2), (4.1, 2.9), (8.1, 3.), (8.5, 2.4), (12.1, 2.5), (14.1, 3.2), (19.2, 3.3)]
    with m.along((HALF, BACK + .9), (HALF, INNER)):
        ragged(m, K, points, .6, cut=1.)
        core(m, [(8.5, 2.45), (10.1, 2.65), (12.1, 2.5)], .5, .3, y=.05)
        runs(m, 4.3, 19, 2.1, 6, size=(.9, 1.7))
        haze(m, .1, 19., .02, 2., .34, drift=21)
        for a, b, high in ((2.6, 7.4, 1.5), (13.8, 18.6, 1.9)):
            wash(m, a, b, .05, high, .42, tint="#c9b6a8")
        skinned(m, K, 10.6, 1.05, 2.3, .8)
        for x, wide, high, kind in ((.5, 1.9, 2.1, "ivy"), (12.3, 1.5, 2.5, "vine")):
            with m.at(x, -.01, 0):
                plants.climber(m, wide, high, kind, .6, plain=True)
        missing(m, K, scattered(m, .4, 18.7, .4, 2.1, 20))
        mend(m, K, 6.1, .4, 1.1, 14)
