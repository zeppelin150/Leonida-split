"""The two wings of pink render, two storeys each: windows in white boxes with fins against the sun, a wall of little tiles with the fish of the reef on one side
of the hall, a car hire counter and a stair behind pierced blocks on the other. Each wall is drawn in its own frame, from 0 at its left end."""
import numpy as np

from parts import fittings, lamps, machines, modern, screens, signs_more, walls, wear
from shop.solids import box, panel

from .airport_mosaic import mosaic
from .airport_plan import CORAL, DEEP, FLOOR, HALF, HALL, PINK, SUN, TEAL, WHITE, members, outward, words

LONG, TOP = HALF - HALL, 7.62
SPOTS = [.6 + (LONG - 1.2) / 6 * (k + .5) for k in range(6)]
W, H, LOWER, UPPER = 2.6, 2., 1., 4.43          # the windows of the stand-in, and where its two rows begin
WORK = ("work", "office", "desks", "work", "counter", "blind")


def hole(x, z, w=W, h=H):
    return x - w / 2, z, x + w / 2, z + h


def skin(m, long, holes, age=.3):
    """Render over a foot of cut coral stone."""
    m.under = "spall"
    walls.render(m, [(0, FLOOR), (long, FLOOR), (long, TOP), (0, TOP)], holes, tint=PINK, age=age, cut=1.5)
    stops = [0.] + sorted(v for h in holes if h[1] < .7 for v in (h[0], h[2])) + [long]
    for a, b in zip(stops[::2], stops[1::2]):
        box(m, "coral", (a, -.07, FLOOR), (b, .0, .66), bevel=.012, cut=1.6, hide="fb", tint="#d9cfba")
        box(m, "stone", (a, -.1, .66), (b, .0, .74), bevel=.015, cut=3, hide="f", tint="#d8d0be")
    wear.band(m, "streaks", 0, long, TOP - .02, 1.6, .6, holes=holes)
    wear.band(m, "splash", 0, long, FLOOR, .7, .5, y=-.071, holes=holes)


def glazed(m, x, z, room, tint="#54605f", plain=False):
    """One window: reveal, a metal frame in three parts, the room behind."""
    walls.reveals(m, [hole(x, z)], .2, "stucco", WHITE)
    a, b, c, d = hole(x, z)
    lights = modern.sash(m, a, b, c, d, .13, "steel", tint, 2 if plain else 3, .055, .05, () if plain else (b + 1.42,))
    modern.look_in(m, lights, (a, b, c, d), .165, room, .5)


def boxed(m, x0, x1, z, fin=None):
    """The upper row: one long white box standing out round all its windows, deeper on the front, where fins in the paint fin stand before the glass."""
    xs = [x for x in SPOTS if x0 < x < x1]
    a, b, out = xs[0] - 1.72, xs[-1] + 1.72, .62 if fin else .3
    for z0, z1 in ((z - .2, z - .04), (z + H + .05, z + H + .2)):
        box(m, "stucco", (a, -out, z0), (b, 0, z1), bevel=.012, hide="f", cut=1.8, tint=WHITE)
    for x in [a + .07, *[(p + q) / 2 for p, q in zip(xs, xs[1:])], b - .07]:
        box(m, "stucco", (x - .07, -out + .02, z - .05), (x + .07, 0, z + H + .06), bevel=.008, hide="ftb", tint=WHITE)
    if fin:
        fins(m, xs, out, z, fin)
    wear.band(m, "streaks", a + .05, b - .05, z - .05, .16, .7, y=-out - .001)
    wear.band(m, "streaks", a + .1, b - .1, z - .2, 1.1, .75)


def fins(m, xs, out, z, paint):
    """Five blades before every window, which turn the sun of the afternoon away."""
    for x in xs:
        for d in (-.87, -.43, 0, .43, .87):
            box(m, "gloss", (x + d - .02, -out + .05, z - .05), (x + d + .02, -.24, z + H + .06), bevel=0, hide="tb", tint=paint, vary=.05)


def hooded(m, x, z):
    """A lower window: a white band round it, a thin slab over it, a sill that drips."""
    a, b, c, d = hole(x, z)
    members(m, "stucco", [(a - .14, b, a, d + .14), (c, b, c + .14, d + .14)], -.045, 0, "fb", tint=WHITE)
    members(m, "stucco", [(a, d, c, d + .14)], -.045, 0, "f", tint=WHITE)
    box(m, "stucco", (a - .22, -.11, b - .1), (c + .22, .0, b), bevel=.012, hide="f", tint=WHITE)
    box(m, "stucco", (a - .3, -.72, d + .14), (c + .3, 0, d + .25), bevel=.015, hide="f", tint=WHITE)
    for s in (a, c):
        wear.stain(m, "drip", s, b - .1, .24, .9, .7, y=-.002)


def street_wall(m, tiled):
    """What one sees from the road."""
    upper, lower, age = (SPOTS[2:], SPOTS[2:], .34) if tiled else (SPOTS[:5], SPOTS[:2], .26)
    hire, stair = (8.0, FLOOR, 18.3, 3.1), (18.75, .74, 21.85, 7.0)
    windows(m, upper, lower, [] if tiled else [hire, stair], age, WORK)
    boxed(m, upper[0] - 1, upper[-1] + 1, UPPER, CORAL if tiled else "#e6dfcf")
    if tiled:
        mosaic(m, .78, 1.02, 6.8, 5.6)
        for x in (2.5, 5.9):
            lamps.gooseneck(m, x, 0, 7.05, .6, .17, TEAL, plain=True)
    else:
        car_hire(m, hire)
        stairwell(m, stair)
    service_bits(m, tiled)


def windows(m, upper, lower, doors, age, rooms, plain=False):
    """The wall itself with its two rows of windows, and the rooms behind them in turn."""
    skin(m, LONG, [hole(x, UPPER) for x in upper] + [hole(x, LOWER) for x in lower] + list(doors), age)
    for z, row in ((UPPER, upper), (LOWER, lower)):
        for k, x in enumerate(row):
            glazed(m, x, z, rooms[k if z == UPPER else -k - 1], plain=plain)
    for x in lower:
        hooded(m, x, LOWER)


def car_hire(m, at):
    """Two firms side by side that rent out the same cars."""
    a, b, c, d = at
    walls.reveals(m, [at], .3, "stucco", WHITE)
    with m.at(0, .26, FLOOR):
        for x0, x1, room, paint in ((a, a + 5.1, "counter", "#2c5f8a"), (a + 5.2, c, "office", "#c0562f")):
            xs = np.linspace(x0, x1, 5)
            members(m, "steel", [(x - .035, 0, x + .035, d - b) for x in xs] + [(x0, 0, x1, .3)], -.03, .05, "fb", tint="#5b6464")
            members(m, "steel", [(x0, 2.3, x1, 2.38)], -.03, .05, "f", tint="#5b6464")
            modern.look_in(m, [(p + .035, .3, q - .035, 2.3) for p, q in zip(xs, xs[1:])], (x0, 0, x1, d - b), .0, room, 0)
            m.quads("gloss", [[(x0, -.032, 2.38), (x1, -.032, 2.38), (x1, -.032, d - b), (x0, -.032, d - b)]], tint=paint)
            k = 2
            members(m, "steel", [(xs[k] + .1, .95, xs[k] + .14, 1.35)], -.08, -.05, tint="silver")
    box(m, "stucco", (a + 5.08, .1, b), (a + 5.22, .32, d), bevel=0, hide="tb", tint=WHITE)
    for x0, x1, text, paint in ((a + .2, a + 4.9, "ISLA RENT A CAR", "#2c5f8a"), (a + 5.5, c - .2, "AUTOS DON CHEPE", "#c0562f")):
        box(m, "gloss", (x0, -.16, d + .1), (x1, -.02, d + .72), bevel=.015, hide="f", tint=paint)
        words(m, text, "heavy" if "ISLA" in text else "slab", (x1 - x0 - .6, .36), (x0 + x1) / 2, d + .41, "#f4ecd8", -.166)


def stairwell(m, at):
    """Pierced blocks from the foot to the head of a stair: light and air, and no rain to speak of."""
    a, b, c, d = at
    members(m, "stucco", [(a - .16, b, a, d + .16), (c, b, c + .16, d + .16), (a, d, c, d + .16)], -.08, 0, "f", tint=WHITE)
    screens.breeze(m, c - a, d - b, a, b, "star", .39, tint="#efe2c8", y=.06, plain=True, back=False)
    panel(m, "dark", [(a, b), (c, b), (c, d), (a, d)], y=.5, cut=3, tint="#8b8a80")
    walls.reveals(m, [at], .5, "stucco", "#d9cfba")


def service_bits(m, tiled):
    """Cameras, a bell, the boxes of the telephone company, notices."""
    x = .35 if not tiled else LONG - .4
    fittings.downpipe(m, x, 0, .12, TOP + .1, .06, .1, WHITE, plain=True)
    fittings.conduit(m, [(x + .25, 0, TOP - .2), (x + .25, 0, 3.6), (x + .25, 0, 1.5)], .018)
    box(m, "steel", (x + .1, -.14, 1.0), (x + .42, 0, 1.5), bevel=.01, hide="f", tint="#aeb1ab")


def apron_wall(m, holes, high=None):
    """Towards the planes: no fins and more dirt. holes are the doors, high the number of an upper window that is a door instead."""
    lower = [x for x in SPOTS if all(abs(x - (a + c) / 2) > (c - a) / 2 + 1.35 for a, _, c, _ in holes)]
    windows(m, [x for k, x in enumerate(SPOTS) if k != high], lower, holes, .5, ("desks", "work", "office", "workshop", "blind", "boxes"), True)
    for a, b in ((0, LONG),) if high is None else ((0, SPOTS[high] - 1), (SPOTS[high] + 1, LONG)):
        boxed(m, a, b, UPPER)
    for x in (SPOTS[1] + .3, SPOTS[4] + .3):
        modern.aircon(m, x, 3.45, 0)


def end_wall(m, s):
    """The short side: most of it hides behind the concourse. In the open part a steel stair down from the roof, louvres, the meters, and the year."""
    q = [(HALF, -DEEP), (HALF, DEEP)] if s > 0 else [(-HALF, DEEP), (-HALF, -DEEP)]
    with m.along(*q):
        skin(m, 2 * DEEP, [], .45)
        u = (lambda y: y + DEEP) if s > 0 else (lambda y: DEEP - y)
        x = u(6.2)
        machines.louvres(m, x - 1.29, 4.61, x + 1.29, 6.19, -.13, "#d8d2c2", .16)
        members(m, "stucco", [(x - 1.5, 4.4, x - 1.3, 6.4), (x + 1.3, 4.4, x + 1.5, 6.4), (x - 1.3, 4.4, x + 1.3, 4.6), (x - 1.3, 6.2, x + 1.3, 6.4)], -.17, 0, "f", tint=WHITE)
        wear.stain(m, "rustwide", x, 4.4, 2.4, 1.6, .5)
        signs_more.painted(m, *(("1957", x, 2.9, 1.1) if s > 0 else ("CARGA AÉREA", x, 2.9, .62)), "block", TEAL, left=.84)
        for k in (0, 1, 2):
            fittings.meter(m, u(10.4) + (k - 1) * .5, 0, 1.5, 3.0, plain=True)


def wing(m, s, rear):
    """One wing, s its side of the hall: 1 stands at +x, which is the left hand of somebody who walks up to the building. rear draws its wall to the apron."""
    mid = s * (HALL + LONG / 2)
    with outward(m, DEEP, mid + LONG / 2):
        street_wall(m, s > 0)
    with outward(m, -DEEP, mid - LONG / 2):
        rear(m)
    end_wall(m, s)
    inner_wall(m, s)


def inner_wall(m, s):
    """What a wing shows to the hall: white render over tiles, three doors, a board over each."""
    q = [(HALL, DEEP), (HALL, -DEEP)] if s > 0 else [(-HALL, -DEEP), (-HALL, DEEP)]
    names = ("ADUANA · CUSTOMS", "BAÑOS · TOILETS", "EQUIPAJE · BAGS") if s > 0 else ("OFICINAS", "CAPILLA · CHAPEL", "CAFETERÍA")
    with m.along(*q):
        panel(m, "stucco", [(0, FLOOR), (2 * DEEP, FLOOR), (2 * DEEP, 9.76), (0, 9.76)], cut=2.4, tint="#f8f4ea")
        box(m, "tiles", (.62, -.03, FLOOR), (2 * DEEP - .62, 0, 1.5), bevel=0, cut=2, hide="fb", tint="#5f9c97")
        box(m, "gloss", (.62, -.05, 1.5), (2 * DEEP - .62, 0, 1.58), bevel=0, hide="f", tint=SUN)
        for k, text in enumerate(names):
            x = 5 + 7 * k
            members(m, "gloss", [(x - 1.1, FLOOR, x - 1, 2.7), (x + 1, FLOOR, x + 1.1, 2.7)], -.09, 0, "fb", tint=WHITE)
            members(m, "gloss", [(x - 1, 2.6, x + 1, 2.7)], -.09, 0, "f", tint=WHITE)
            m.quads("gloss", [[(x - 1, -.035, FLOOR), (x + 1, -.035, FLOOR), (x + 1, -.035, 2.6), (x - 1, -.035, 2.6)]], tint=(TEAL, "#8a5a3a", CORAL)[k])
            members(m, "steel", [(x - .02, FLOOR, x + .02, 2.6), (x - .9, 1.0, x - .2, 1.1), (x + .2, 1.0, x + .9, 1.1)], -.06, -.035, "f", tint="silver")
            box(m, "gloss", (x - 1.6, -.14, 2.95), (x + 1.6, 0, 3.45), bevel=.01, hide="f", tint=TEAL)
            words(m, text, "block", (2.8, .24), x, 3.2, "#f2ecd9", -.145)
