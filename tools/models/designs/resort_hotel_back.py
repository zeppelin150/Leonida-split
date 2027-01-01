"""The back of El Colonial, which has never had its picture taken: seven floors of small windows, pipes of five plumbers, an iron stair, a name from before the war, the kitchen."""
import numpy as np

from parts import arcades, furniture_light, gardens, household, lamps, machines, props, resort, rooftop, signs_more, wheels
from parts.mouldings import blocks
from parts.steel_more import roller, steel_door
from parts.wear import band, patches, stain
from parts.windows import Window
from shop.solids import beam, box, floor, rod

from .resort_hotel_kit import boarded, cooler, eaves, ledge, two_ends, wall
from .resort_hotel_plan import BASE, DECK, EAVE, FLOORS, HALF, REAR, SASH, TRIM

LONG, BAYS, PAINT, CREAM = 2 * HALF, 25, "#5c6b66", "#e3cda6"
STAIR = 12                                                              # the bay the iron stair climbs past


def plain_sash(m, k):
    small = k % 5 == 2
    return Window(.75 if small else 1.1, 1.1 if small else 1.75, "sash", panes=(1, 1) if small else (2, 1), trim=TRIM, sash=SASH, case="none", room="home" if small else "hotel", plain=True)


def back(m):
    with m.along((-HALF, REAR), (HALF, REAR)):
        step = LONG / BAYS
        xs = (np.arange(BAYS) + .5) * step
        kinds, units = openings(m, xs)
        low = [u for u in units if u[1] < DECK - 1]                      # pink stops where the guests stop looking: below, it is what was left in the shed
        holes = wall(m, LONG, DECK - .1, EAVE, [u for u in units if u[1] > DECK - 1], "#dba49d", .0, 3.2)
        holes += wall(m, LONG, BASE, DECK - .1, low, CREAM, .5, 3.2)
        patches(m, "spall", 0, LONG, BASE, DECK - .2, .2, holes=holes, low=.3, big=1., cut=1.)
        sills_low(m, low)
        hang(m, kinds)
        ledge(m, 0, LONG, DECK - .18, .22, .1), ledge(m, 0, LONG, FLOORS[5] - .24, .22, .12)
        eaves(m, 0, LONG, EAVE, holes)
        two_ends(m, LONG, BASE + .9, FLOORS[5] - .26)
        for k, tint in enumerate(("#eed0a9", "#e9c9bb")):
            patches(m, "spall", 1, LONG - 1, 6, 21, .2, y=-.0035 * (k + 1), tint=tint, holes=holes, cut=2.2, big=1.)
        band(m, "splash", 0, LONG, BASE, 1.6, .7, holes=holes)
        ghost(m, step), pipes(m, step), stair(m, xs[STAIR]), service(m, xs), baths(m, xs), shelter(m, xs)


def openings(m, xs):
    """Every window of the back: which bays are bathrooms (k, x, how high their sills are), and all of them as the wall wants them."""
    kinds = [(k, x, 1.3 if k % 5 == 2 else .72) for k, x in enumerate(xs)]
    units = [(x, FLOORS[f] + up, plain_sash(m, k)) for f in range(5) for k, x, up in kinds]
    units += [(x, FLOORS[5] + .62, Window(1., 1.35, "sash", panes=(2, 1), trim=TRIM, sash=SASH, case="none", room="hotel", plain=True)) for x in xs]
    units += [(x, BASE + 1.3, Window(1.5, 1.5, "fixed", panes=(3, 2), trim=TRIM, sash=SASH, case="none", room="kitchen", plain=True)) for x in xs[[0, 3, 4, 5, 8, 12, 17, 19, 20, 21, 23]]]
    return kinds, units


def sills_low(m, units):
    """Under the kitchens' windows, and bars before every second one."""
    for k, (x, z, _) in enumerate(units):
        box(m, "smooth", (x - .9, -.12, z - .1), (x + .9, 0, z + .004), bevel=0, hide="f", tint="#d9cbb6")
        stain(m, "drip", x + .4, z - .1, 1.1, .9, .6)
        if k % 2:
            xs = np.linspace(x - .72, x + .72, 11)
            blocks(m, "iron", [(v - .01, -.07, z) for v in xs], [(v + .01, -.05, z + 1.5) for v in xs], "klr", PAINT)
            blocks(m, "iron", [(x - .8, -.075, z + h) for h in (.3, 1.15)], [(x + .8, -.045, z + h + .04) for h in (.3, 1.15)], "ktb", PAINT)


def baths(m, xs):
    """Three of the hundred and twenty, torn out when the sixth floor got showers; the cooks grow their parsley in one."""
    for k, (d, y, t) in enumerate(((-1.5, -.72, 3), (.6, -.8, -4), (2.6, -1.1, 78))):
        with m.at(xs[13] + d, y, BASE, turn=t):
            resort.bathtub(m, 0, 0, 0, 0, tint=("#ece4d2", "#d9cfbd", "#dfe3dc")[k], feet="#4a4f4d" if k else None, tap=False)
            stain(m, "rustwide", 0, 0, 1.5, .9, .5, .004, flat=True)
            if k == 0:
                floor(m, "soil", [(.68 * np.cos(a), .27 * np.sin(a)) for a in np.linspace(0, np.pi * 2, 15)[:-1]], .5)
                gardens.tuft(m, "fern", [(d, .05 * (-1) ** j, .5) for j, d in enumerate((-.5, -.25, 0, .25, .5))], .4), gardens.tuft(m, "weed", [(-.1, 0, .5), (.35, .1, .5)], .45)


def shelter(m, xs):
    """Tin over the staff's bicycles."""
    x0, x1, z = xs[15] - .9, xs[16] + 1.3, BASE
    with m.at(0, 0, z):
        for x in (x0 + .1, (x0 + x1) / 2, x1 - .1):
            rod(m, "iron", (x, -1.62, 0), (x, -1.62, 2.12), .035, 6, tint=PAINT), beam(m, "iron", (x, -1.66, 2.16), (x, 0, 2.5), .05, .07, bevel=0, tint=PAINT)
        beam(m, "iron", (x0, -1.62, 2.14), (x1, -1.62, 2.14), .05, .07, bevel=0, tint=PAINT)
        m.both("seam", [[(x, y, h) for x in np.linspace(x0 - .15, x1 + .15, 5)] for y, h in ((-1.8, 2.19), (-.9, 2.375), (0, 2.56))], thick=.004, tint="#a7aaa1", under="#8c8e86")
        lamps.tube_light(m, (x0 + x1) / 2, -.9, 2.3, 1.2, plain=True)
        for k, (d, t, paint) in enumerate(((.9, 92, "#3f6f66"), (1.7, 86, "#a3262c"), (3.3, 95, "#c9a46a"), (4.2, 88, "navy"))):
            wheels.bicycle(m, x0 + d, -.98, 0, t, tint=paint, kind=("cruiser", "step")[k % 2], basket="wire" if k == 1 else None, rust=.6, plain=True)


def hang(m, kinds):
    """Sills under all its windows, and what the kitchens and the newspapers have hung out of some."""
    for k, x, up in kinds:
        for f in range(5):
            low(m, x, FLOORS[f] + up, .75 if up > 1 else 1.1)
            if up < 1 and abs(k - STAIR) > 1:
                extra(m, x, FLOORS[f] + up, f, k)
        low(m, x, FLOORS[5] + .62, 1.)


def low(m, x, z, w):
    box(m, "smooth", (x - w / 2 - .1, -.1, z - .09), (x + w / 2 + .1, 0, z + .004), bevel=0, hide="f", tint="#d9cbb6")
    if m.chance(.35):
        stain(m, "drip", x, z - .1, m.rnd(.7, 1.4), m.rnd(.6, 1.3), m.rnd(.4, .7))


def extra(m, x, z, f, k):
    if (f, k) in ((2, 3), (4, 19)):
        boarded(m, x, z, 1.1, 1.75)
    elif m.chance(.2):
        cooler(m, x, z)
    elif m.chance(.03):
        with m.at(x + 1., 0, z + .3):
            rooftop.dish(m, .4, m.rnd(-30, 30), 40, wall=True, tint="#d9d6cc")


def ghost(m, step):
    """Two hundred rooms, a hundred and twenty baths, painted when that was worth saying."""
    signs_more.painted(m, "GRAN HOTEL EL COLONIAL", 19.4 * step, 4.08, .8, "roman", "#743a35", fit=(25, .8), left=.84, y=-.003, second="200 rooms  -  120 baths")


def pipes(m, step):
    """Drains between every other window, and what runs across to meet them."""
    for k in (1, 3, 6, 8, 10, 15, 18, 20, 23):
        x, fat = k * step, .055 + .02 * (k % 2)
        rod(m, "iron", (x, -.1, BASE), (x, -.1, EAVE - .9), fat, 6, end="none", tint="#a8837a" if k % 3 else PAINT)
        for z in np.arange(3.4, EAVE - 1, 3.):
            blocks(m, "iron", [(x - fat - .03, -.12 - fat, z)], [(x + fat + .03, 0, z + .07)], "klrtb", PAINT)
            if (k + int(z)) % 2:
                side = 1 if k % 4 else -1
                rod(m, "iron", (x, -.1, z + .3), (x + side * 1.1, -.1, z + .42), fat * .7, 5, end="none", tint="#a8837a")
        stain(m, "rustrun", x, m.rnd(8, 20), .5, 2.4, .6)


def stair(m, x):
    """The iron stair: a landing a floor, a flight to the one below, left and right by turns, and the last one pulled up."""
    half, out = 2.5, 1.2
    for f, z in enumerate(FLOORS):
        box(m, "iron", (x - half, -out, z - .06), (x + half, -.02, z), bevel=0, hide="f", tint=PAINT)
        arcades.ironrail(m, (x - half, -out), (x + half, -out), z, .95, PAINT, gap=.34, bay=9)
        for e in (x - half, x + half):
            arcades.ironrail(m, (e, -out + .04), (e, 0), z, .95, PAINT, gap=.34, bay=9)
            beam(m, "iron", (e, -out + .05, z - .06), (e, 0, z - 1.), .05, .05, bevel=0, tint=PAINT)
        if f:
            a, b = (x - 1.6, x + 1.6) if f % 2 else (x + 1.6, x - 1.6)
            flight(m, a, b, -.66, FLOORS[f - 1], z)
        stain(m, "rustrun", x + half * (-1) ** f, z - .1, .5, 1.9, .7)


def flight(m, a, b, y, z0, z1):
    for s in (-.34, .34):
        beam(m, "iron", (a, y + s, z0 + .08), (b, y + s, z1 - .05), .03, .2, bevel=0, cut=9., tint=PAINT)
        beam(m, "iron", (a, y + s, z0 + .95), (b, y + s, z1 + .9), .026, .03, bevel=0, cut=9., tint=PAINT)
    t = (np.arange(13) + .5) / 13
    xs, zs = a + (b - a) * t, z0 + (z1 - z0) * t
    blocks(m, "iron", [(x - .13, y - .33, z - .012) for x, z in zip(xs, zs)], [(x + .13, y + .33, z + .012) for x, z in zip(xs, zs)], "tblr", PAINT)


def service(m, xs):
    """The kitchen's door, the laundry's, the lift's machine, the bins, the cooks."""
    z = BASE
    for k, paint in ((6, "#5b7a70"), (11, "#7b6a5c"), (18, "#5b7a70")):
        box(m, "smooth", (xs[k] - .75, -.06, z), (xs[k] + .75, 0, z + 2.5), bevel=.02, hide="bf", tint="#d9cbb6")
        steel_door(m, xs[k], z, 1.1, 2.15, y=-.065, tint=paint)
        lamps.bulkhead(m, xs[k], 0, z + 2.85, .13, "white", plain=True, lights=k == 6)
    roller(m, xs[14], z, 3., 3., -.1, open=0, tint="#a9a79d")
    box(m, "smooth", (xs[14] - 1.8, -.36, z + 3.), (xs[14] + 1.8, 0, z + 3.4), bevel=.02, hide="f", tint="#d9cbb6")
    machines.generator(m, xs[22], -1.05, z, 180, stack=3.2), machines.transformer(m, xs[1], -1.05, z, 180)
    machines.louvres(m, xs[10] - 1.2, z + .7, xs[10] + .9, z + 2.5, -.02, "#8c8e86")
    for k, x in enumerate((xs[8] - .9, xs[8] + .5, xs[9] + .3)):
        props.bins(m, x, -.7, z, light=True) if k == 0 else household.crate(m, x, -.6, z)
    for x, t in ((xs[6] - 1.7, 150), (xs[6] + 1.6, 215)):
        furniture_light.chair(m, x, -1., z, t, "white", "shell")
    household.gas_bottles(m, xs[5], -.03, z, 4, plain=True, tint="#b9c4bd")
    box(m, "seam", (xs[7] - .35, -.75, z + 2.4), (xs[7] + .35, -.12, EAVE + .9), bevel=.01, cut=3., tint="#a9aba6")
    box(m, "seam", (xs[7] - .5, -.9, z + 1.7), (xs[7] + .5, 0, z + 2.5), bevel=.02, tint="#a9aba6")
    for h in np.arange(4., EAVE, 2.4):
        box(m, "seam", (xs[7] - .39, -.79, h), (xs[7] + .39, 0, h + .07), bevel=0, hide="f", tint="#8c8e8a")
    stain(m, "oil", xs[7], 9., .66, 3.6, .6, -.795)
