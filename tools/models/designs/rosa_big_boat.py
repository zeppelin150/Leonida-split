"""The second smokehouse: tarred boards under a fishing smack. The Milagros came ashore in a storm, keel up over the nets, and her owner built the walls under her where she lay.
She lies along x, her stern to the left of whoever stands in front of the door and her bow to the right. u runs from 0 at her stern to 1 at her stem, t up her side from the rail
(which is at the bottom now) to the keel (which is the ridge)."""
import functools
import math

import numpy as np

from parts import animals, beach, birds, doors, fittings, gardens, household, household_more, lamps, marine_more, rooftop, walls, wear
from shop import letters
from shop.colour import tint as light
from shop.solids import beam, box, panel, plate, rod, sweep

from .rosa_big_bits import embers, ground, kingfish, racks, rising, sooty, woodpile
from .rosa_big_smoke import monitor

STERN, LONG, HALF = 3.55, 7.65, 3.15          # where her transom is, how long and how wide she is
RIBS, STRAKES = 27, 13
PAINT = ["#6f3a31"] + ["#6b8d99"] * 5 + ["#cfc8b4"] + ["#8c5040"] * 6          # rail, topsides, the white line, and the red she wore under water
TAR = "#6a625a"


def boat(m):
    with sooty(m, rising(3.05, 1.5, .4, .2)):
        house(m)
    with sooty(m, lambda p: 1 - .72 * np.exp(-((p[:, 0] - .35 + .3 * np.sin(p[:, 2] * 3)) / 1.7) ** 2) * np.clip((p[:, 2] - 3.6) / 1.5, 0, 1)):          # the louvres have tarred her along the keel
        smack(m)
        inside(m)
    timbers(m)
    transom(m)
    with m.at(.35):
        monitor(m, 2.7, .9, 5.38, 5.98, "#54786f", "#7d8f8b", 6)
    stable_door(m)
    under_the_rail(m), at_her_bow(m), at_her_stern(m), behind(m)
    birds.pelican(m, *ridge(.9), 200)


# her lines ----------------------------------------------------------------------------------------------------

def half(u):
    """How wide her rail is there, from the middle out."""
    fore, aft = np.clip((u - .5) / .5, 0, 1), np.clip((.42 - u) / .42, 0, 1)
    return .05 + (HALF - .05) * (1 - fore ** 2.5) ** .85 * (1 - .2 * aft ** 2)


def rail(u):
    """How high her rail lies."""
    fore, aft = np.clip((u - .5) / .5, 0, 1), np.clip((.5 - u) / .5, 0, 1)
    return 2.52 - .5 * fore ** 2 - .1 * aft ** 2


def keel(u):
    return rail(u) + 3.02 * np.sqrt(1 - np.clip((u - .45) / .55, 0, 1) ** 3.4) - .18 * np.clip((.4 - u) / .4, 0, 1) ** 2


@functools.cache
def _rib(u, steps=60):
    """Her side at u as points (out, up), so many to the same length, and how long it is from rail to keel."""
    a, full = np.linspace(0, math.pi / 2, 200), .68 + .62 * np.clip((u - .45) / .55, 0, 1) ** 1.3
    p = np.stack([half(u) * np.cos(a) ** full, rail(u) + (keel(u) - rail(u)) * np.sin(a)], -1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    even = np.linspace(0, run[-1], steps + 1)
    return np.stack([np.interp(even, run, p[:, k]) for k in (0, 1)], -1), run[-1]


def side(u, t, s=1, out=0.):
    """A point of her skin and the way it faces; s is 1 for the side towards the street."""
    line, _ = _rib(round(float(u), 4))
    p = np.array([np.interp(t, np.linspace(0, 1, len(line)), line[:, k]) for k in (0, 1)])
    d = np.array([np.interp(min(t + .03, 1), np.linspace(0, 1, len(line)), line[:, k]) - np.interp(max(t - .03, 0), np.linspace(0, 1, len(line)), line[:, k]) for k in (0, 1)])
    n = np.array([d[1], -d[0]]) / max(np.hypot(*d), 1e-9)
    p = p + n * out
    return np.array([STERN - LONG * u, s * p[0], p[1]]), np.array([0, s * n[0], n[1]])


def ridge(u, over=.17):
    return STERN - LONG * u, 0., float(keel(u)) + over


def stations(count=RIBS):
    """Closer together towards the bow, where she bends most."""
    k = np.linspace(0, 1, count)
    return .25 * k + .75 * (1 - (1 - k) ** 1.8)


# the boat -----------------------------------------------------------------------------------------------------

def smack(m):
    """Her planks, every one of them standing out over the next, so that the rain runs off as it did when the sea ran along them."""
    us = stations()
    for s in (1, -1):
        runs = np.clip(m.dice.normal(.06, .16, len(us)), 0, .5)          # dark water from the ridge comes down in the same places across all her planks
        for k in range(STRAKES):
            a, b = k / STRAKES, (k + 1) / STRAKES
            rows = [[side(u, t, s, out) for u in us] for t, out in ((a, .002), (a, .03), (b + .004, .006))]
            p, n = (np.array([[q[i] for q in row] for row in rows])[:, ::s] for i in (0, 1))          # the bow is to the right on the street's side, to the left behind
            tone = light(PAINT[k]) * max(.5, 1 + m.dice.normal(0, .07)) * (1 + m.dice.normal(0, .05, (1, len(us), 1))) * (1 - runs * (.35 + .65 * k / STRAKES))[None, :, None]
            uv = np.stack(np.broadcast_arrays(p[..., 0], np.array([[0], [.03], [.34]])), -1) + m.slide()
            m.grid("paint", p[:2], np.broadcast_to((0, .3 * s, -.95), p[:2].shape), uv[:2], tint=np.broadcast_to(tone * .55, p[:2].shape).reshape(-1, 3).copy())
            m.grid("paint", p[1:], n[1:], uv[1:], tint=np.broadcast_to(tone, p[1:].shape).reshape(-1, 3).copy())
        bare(m, s)
    name(m)


def bare(m, s, spots=15):
    """Places where sun and sand have taken the paint down to the wood, each along one plank, and a few lead and tin mends."""
    for k in range(spots):
        strake, u, long = m.pick((0, 1, 3, 5, 6, 7, 10, 11)), m.rnd(.02, .8), m.rnd(.08, .2)
        patch(m, s, u, u + long, strake, "chips", fade=m.rnd(.62, .95))
    for strake, u, stuff, paint in ((1, .16, "zinc", None), (8, .2, "tar", None), (9, .62, "zinc", "#8f8a80"), (4, .1, "freshply", "#b9ab95")):
        patch(m, s, u + .05 * (s < 0), u + .05 * (s < 0) + .09, strake, stuff, .004, tint=paint)


def patch(m, s, u0, u1, strake, stuff, over=0., **look):
    """Something laid on one strake from u0 to u1."""
    a, b = (strake + .1) / STRAKES, (strake + .96) / STRAKES
    us = np.linspace(u0, min(u1, .97), 5)[::-s]
    rows = [[side(u, t, s, .029 - .024 * (t - strake / STRAKES) * STRAKES + .006 + over) for u in us] for t in (a, b)]
    p, n = (np.array([[q[i] for q in row] for row in rows])[:, ::-1] for i in (0, 1))
    uv = np.stack([p[..., 0], p[..., 2]], -1) + m.slide()
    m.both(stuff, p, n, uv, thick=over + .009, **look) if over else m.grid(stuff, p, n, uv, **look)          # a sheet nailed on has edges


def name(m):
    """Upside down, as she is. Painted near her bow on the side the street sees, along her planks and over the step from one to the next."""
    words = letters.lay("MILAGROS", "slab", .5, fine=.05)
    def over(q):
        plank = 3.5 - q[:, 1] / .345
        up = plank % 1
        out = .034 - .024 * up + .024 * np.clip((up - .94) / .06, 0, 1)
        got = [side(.635 - x / LONG, t / STRAKES, 1, far) for x, t, far in zip(q[:, 0], plank, out)]
        return np.array([g[0] for g in got]), np.array([g[1] for g in got])
    steps = [[(-3, .345 * (3.5 - t)), (3, .345 * (3.5 - t))] for t in (2.94, 3, 3.94, 4)]
    letters.flat(m, "paint", [("#efe6cc", words)], cuts=steps, over=over, vary=.02)


def inside(m):
    """Her ribs and the back of her planks, black with smoke, which one sees from the door."""
    us = np.linspace(0, .995, 14)
    for s in (1, -1):
        rows = [[side(u, t, s, -.05) for u in us] + [(side(1., t, s)[0], side(us[-1], t, s)[1])] for t in np.linspace(.0, 1, 8)]          # at the bow up to her stem
        p, n = (np.array([[q[i] for q in row] for row in rows]) for i in (0, 1))
        m.grid("dark", p[:, ::-s], -n[:, ::-s], None, tint="#6b6054")
        for u in (.12, .28, .44, .6, .76):
            rib(m, u, s)


def rib(m, u, s):
    line = [side(u, t, s, -.09)[0] for t in np.linspace(.02, .97, 6)]
    for a, b in zip(line, line[1:]):
        beam(m, "dark", a, b, .08, .09, up=(1, 0, 0), bevel=0, cut=9, end="none", tint="#7a6e60")


def timbers(m):
    """Keel, stem, and the rail she rests on."""
    path = [ridge(u, .05) for u in np.linspace(0, .5, 4)] + [ridge(u, .05) for u in (.6, .7, .78, .85, .9, .94, .97, .99)] + [(STERN - LONG - .06, 0, rail(1.) - .25)]
    sweep(m, "paint", [(.07, -.12), (.07, .1), (-.07, .1), (-.07, -.12)], path, cut=9, tint="#6e3a2c")
    for s in (1, -1):
        line = [side(u, .012, s, .035)[0] for u in stations(20)]
        lip = np.array([[side(u, 0, s, out)[0] + (0, 0, up) for u in stations(14)] for out, up in ((.02, .01), (-.16, -.03))])[:, ::-s]          # out of the rail's lower corner
        m.grid("dark", lip, np.broadcast_to((0, 0, -1.), lip.shape), None, tint="#6b6054")          # the edge of her planks, seen from under it
        sweep(m, "paint", [(.05, -.06), (.05, .05), (-.05, .05), (-.05, -.06)], line[::s], smooth=True, cut=9, tint="#5d2a24")


def transom(m):
    """Her stern, painted once by somebody who could write, with the iron the rudder hung on."""
    outline = np.array([side(0, t, 1)[0][1:] for t in np.linspace(0, 1, 12)])
    shape = np.concatenate([outline * (-1, 1), (outline * (1, 1))[:-1][::-1]])
    shape = np.concatenate([[outline[0] * (-1, 1)], [outline[0]], outline[1:], (outline[1:-1] * (-1, 1))[::-1]])
    with m.along((STERN, 0), (STERN, 1)):
        panel(m, "paint", shape, (), 0, .5, tint="#cfd0bd"), panel(m, "dark", shape, (), .06, .9, flip=True, tint="#6b6054")
        beam(m, "paint", (-outline[0, 0], .02, outline[0, 1]), (outline[0, 0], .02, outline[0, 1]), .08, .09, up=(0, -1, 0), cut=9, tint="#7a2f28")
        for z in np.arange(2.75, 5.2, .29):
            wide = np.interp(z, outline[:, 1], outline[:, 0]) - .03
            beam(m, "paint", (-wide, -.003, z), (wide, -.003, z), .016, .012, up=(0, -1, 0), bevel=0, cut=9, hide="b", tint="#55564c")
        sweep(m, "paint", [(.05, -.03), (.05, .05), (-.04, .05), (-.04, -.03)], [(y, .0, z) for y, z in np.concatenate([outline * (-1, 1), outline[:-1][::-1]])], up=(0, -1, 0), cut=9, tint="#7a2f28")
        for text, z, high in (("MILAGROS", 3.62, .42), ("PUERTO ROSA", 4.2, .25)):
            with m.at(0, -.011, z, lean=180):
                letters.flat(m, "paint", [("#26374f", letters.lay(text, "slab" if high > .3 else "block", high, fine=.04))], vary=.02)
        for z in (2.98, 4.72):          # the rudder is somebody's table now
            box(m, "iron", (-.2, -.03, z), (.2, -.006, z + .08), bevel=.004, tint="rust"), rod(m, "iron", (0, -.06, z - .03), (0, -.06, z + .13), .032, 8, tint="rust")
        wear.patches(m, "chips", -1.6, 1.6, 2.7, 4.6, .5, -.006, big=.6)
        wear.stain(m, "rustrun", .02, 3.2, .3, .7, .6, -.006), wear.stain(m, "rustrun", -.05, 4.7, .3, .9, .6, -.006)


# the house under her ------------------------------------------------------------------------------------------

def plan():
    """The corners of the walls, a hand inside her rail, from the stern along the street to the bow and back. The door's wall is straight and lies where the stand-in's does."""
    street = [(u, min(float(half(u)) - .14, 3.)) for u in (.005, .3, .6, .8, .93, .985)]
    street[1], street[2] = (.3, 3.), (.6, 3.)
    return [(STERN - .1 - (LONG - .1) * u, y, float(rail(u)) + .07) for u, y in street]


def house(m):
    """Boards set upright round her rail on a foot of beach rock, tarred every spring. What was missing has been mended with planks off other boats."""
    front = plan()
    whole = front + [(x, -y, z) for x, y, z in front[::-1]]
    for k, (a, b) in enumerate(zip(whole, whole[1:] + whole[:1])):
        long = math.dist(a[:2], b[:2])
        holes = [(a[0] - .7, 0, a[0] + .7, 2.)] if k == 1 else [(long - 2.1, .95, long - 1.3, 1.65)] if k == 11 else []
        boards(m, a, b, long, holes, odd=k in (0, 3, 8))
    ground(m, -3.3, -2.9, 3.35, 2.96)
    racks(m, -1.8, 1.8, (2.3,), (2.32,), 6), racks(m, -2.1, 3.2, (1.5, .3, -1.), (2.75,), 7), racks(m, -2., 3., (.9,), (3.5,), 7)
    embers(m, .3, -.3, .03), embers(m, 2.2, .7, .03, .42, 9)


def boards(m, a, b, long, holes, odd):
    """One stretch of wall between two corners, its top cut along her rail."""
    with m.along(a[:2], b[:2]):
        shape = np.array([(0, .22), (long, .22), (long, b[2]), (0, a[2])])
        if odd:
            walls.planks(m, shape, holes, tint="#56706c", wide=.2, stuff="paint", age=.9, vary=.16, ragged=.03)
        else:
            walls.battened(m, shape, holes, tint=TAR, stuff="dock", age=0, wide=.27, vary=.16)
        panel(m, "dark", shape + [(0, -.25), (0, -.25), (0, .02), (0, .02)], holes, .09, 1., flip=True, tint="#a3988a")
        for hole in holes:
            walls.reveals(m, [hole], .0905, "dark", "#6b6054", sides="lrt" if hole[1] < .1 else "lrtb")
            if hole[1] > .1:
                with m.at((hole[0] + hole[2]) / 2, 0, hole[1]):
                    doors.around(m, doors.Door(hole[2] - hole[0], hole[3] - hole[1], trim="#5d8296", wide=.09, through=True), sill=True)
        for x0, x1 in ([(-.06, holes[0][0] + .004), (holes[0][2] - .004, long + .06)] if holes and holes[0][1] < .1 else [(-.06, long + .06)]):
            box(m, "rubble", (x0, -.09 - m.rnd(0, .012), -1), (x1, .16, .24 + m.rnd(0, .012)), bevel=.03, cut=.8, hide="b")
        wear.band(m, "splash", 0, long, .22, .5, .8, -.018, holes=holes)
        beam(m, "dock", (0, -.02, -.0 + .3), (0, -.02, a[2]), .12, .07, up=(0, -1, 0), bevel=.005, tint=TAR)


def stable_door(m):
    """A door in two halves, the lower one on the latch, so the cats stay out and the draught can be set. Both lean open at the stone, as the stand-in has it."""
    with m.along((.7, 3.), (-.7, 3.)):
        with m.at(.7):
            doors.around(m, doors.Door(1.4, 2., trim="#c9c2ae", wide=.145, hood="cap", through=True), sill=False)
        box(m, "rubble", (-.1, -.3, -.6), (1.5, .1, .034), bevel=.02, hide="b")
    for z0, z1, turn in ((.06, .98, 84), (1.02, 1.93, 96)):
        with m.at(.76, 3.06, 0, turn=turn):
            for k in range(7):
                beam(m, "paint", (.1 + k * .183, 0, z0 + m.rnd(0, .02)), (.1 + k * .183, 0, z1), .176, .034, up=(0, -1, 0), bevel=.005, tint="coral", vary=.1)
            for y in (-.032, .032):
                for z in (z0 + .14, z1 - .14):
                    beam(m, "paint", (.03, y, z), (1.27, y, z), .11, .028, up=(0, -1, 0), tint="coral", vary=.08)
            beam(m, "iron", (-.06, -.05, z1 - .14), (.55, -.05, z1 - .14), .04, .008, up=(0, -1, 0), bevel=0, tint="rust")


# round about --------------------------------------------------------------------------------------------------

def under_the_rail(m):
    """Fish that came out this morning, cooling in the draught, and the lamp they are sold by."""
    kits = kingfish(m), kingfish(m, True)
    rod(m, "dock", (-.85, 3.28, 2.28), (-2.45, 3.13, 2.24), .022, 6)
    for k in range(6):
        t = (k + .5) / 6
        m.place(kits[k % 2], [(-.85 - 1.6 * t, 3.28 - .15 * t, 2.26, m.rnd(-25, 25), m.rnd(.85, 1.05))], shift=False)
    for x, y in ((-.87, 3.27), (-2.43, 3.14)):
        rod(m, "rope", (x, y, 2.24), (x, y - .03, 2.5), .01, 5)
    with m.along((3.4, 2.72), (1.16, 3.)):
        lamps.bulkhead(m, 1.9, -.04, 2.05, tint="white", age=.8)
        household_more.oars(m, 1.05, 1.34, 1.95, 62, blade="#d9a441", tip="#7a2f28")


def at_her_bow(m):
    """Her own anchor, and a net over the stem to dry."""
    with m.along((-1.28, 3.), (-2.6, 2.45)):
        with m.at(.95, -.12, 0, tip=9):
            marine_more.anchor(m, 0, 0, .0, 1.05, stands=True)
    marine_more.traps(m, -3.35, 2.35, 0, across=1, along=1, up=2)
    animals.cat(m, .2, 3.95, 0, 190, "stretched", "black")


def at_her_stern(m):
    """Mangrove wood under the transom, and a bench made of her own hatch."""
    with m.along((3.44, -2.4), (3.44, 2.4)):
        with m.at(.5, -.06, 0):
            woodpile(m, 2.2, 1.08, .5, (.075, .11))
        lamps.hurricane(m, 3.5, -.2, 1.75, tint="#6e7f4f", hung=True)
        fittings.hook(m, 3.5, -.02, 1.9, age=1.)
        box(m, "paint", (3.05, -.45, .36), (4.3, -.08, .42), bevel=.008, tint="#4d7f97")
        for x in (3.2, 4.1):
            box(m, "rubble", (x, -.38, -.2), (x + .2, -.12, .36), bevel=.03)


def behind(m):
    """The draught hatch, an old net hung out of the way with its glass floats, drums of brine."""
    with m.along((-1.1, -3.), (1.25, -3.)):
        beach.hung_net(m, (.1, -.1, 2.25), (2.2, -.1, 2.25), 1.1, .3, tint="#d9c9a0")
    with m.along((-2.3, -2.62), (-1.1, -3.)):          # up to the louvres, which have to be scraped twice a year
        with m.at(.6, -.2, 0):
            rooftop.ladder(m, 3.3, kind="wood")
    with m.along((1.25, -3.), (3.4, -2.6)):
        plate(m, "paint", [(.05, .9), (.85, .9), (.85, 1.7), (.05, 1.7)], .03, y=-.065, tint="#4d7f97")
    household.pail(m, .6, -3.5, 0, 10, full="#8d7a5c"), household.crate(m, -.4, -3.42, 0, 4)
    gardens.weeds(m, .1, 0)
