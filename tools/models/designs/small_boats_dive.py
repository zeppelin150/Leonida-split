"""The dive boat that takes sixteen people to the reef twice a day, and the buoy she ties up to there.

Forty-six feet: a cabin of glass forward, a hard roof over it and half of the working deck on swept pillars, on it an upper deck with a second wheel and a canopy; racks of
tanks with a seat before them down both sides, an aisle two metres wide, a gap in her transom and a platform with three ladders. Heights over the sea: her deck .9, the rail aft
1.5, the roof 3.0, the upper canopy 5.1.
The five who work on her stand at (.3, 2.6), (-.9, -1.5), (.9, -2.4), (-.9, -3.6) and (0, -5.4): the two gangways and the stern stay clear.
"""
import math

import numpy as np

from parts import beach, birds, cloth, docks, fittings, hulls, hulls_more, household, lamps, marine, marine_more, resort, wear
from shop import letters
from shop.outline import rounded
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

DECK, TOP, UPPER, SHADE = .9, 2.88, 3.02, 4.98          # what one stands on, the underside of the roof, the upper deck on it, the underside of the canopy up there
SIDE, BACK, FRONT = 1.72, .5, 4.1                       # the cabin: half its width, where it starts and ends
ROOF_AFT, ROOF_HALF = -3.7, 1.98
WHITE, BLUE, YELLOW, TEAL = "#e9e6da", "#1f4e79", "#f0b429", "#2f8f94"
TANKS = ("#f0b429", "#d9d8d0", "#f0b429", "#c8452f", "#8fa4ab", "#f0b429", "#3f6f9c", "#d9d8d0")


def boat(m):
    """Manta Mae: white over navy, a ray on either bow, and everything on her either wet or drying."""
    h = hulls.hull(m, "motor", 14., 4.8, WHITE, "#3a3f52", BLUE, TEAL, BLUE, .55, free=1.3, up=.82, aft=.02, low=.4, mid=.45, fine=3.4, fine_low=3., flare=.65, well=(DECK, 4.2), band=.14, boot=(.08, .2, .2),
                   deck_tint="#cfd6d4", cap=(.15, .035), rub=(.045, .07, .1), draught=.95, rake=2.1, wall=(.5, .3), scuppers=0)
    hulls.scuppers(m, h, 4, .5), lining(m, h)
    hulls_more.lettering(m, h, "MANTA MAE", 1.1, .66, .24, BLUE, "heavy")
    marks.number(m, h, "LN 5127 DV", -1.55, BLUE, "heavy", .14, .5)
    rays(m, h), cabin(m, h), roof(m), pillars(m, h), upper(m), canopy(m), aloft(m)
    racks(m), benches(m, h), transom(m, h), step(m, h), foredeck(m, h)
    suits(m), worn(m, h), lights_below(m, h)
    hulls_more.fenders(m, h, (-5.4, -3.1, -.6), "sausage", .7, .13, tint="white")


MANTA = ((0, .3), (.05, .31), (.09, .43), (.15, .42), (.15, .29), (.34, .2), (.66, .1), (.95, .13), (1.16, .27), (1.02, .0), (.74, -.17), (.42, -.27), (.17, -.37), (.06, -.43), (.02, -.55), (0, -.56))    # the right half: nose, horn, wing, tail root


def lining(m, h):
    """A plain board inside her stern on either side of the gap, over the seam between the lining of her sides and that of her transom."""
    x, y, z = h.net[-1, 0]
    for s in (-1, 1):
        box(m, "gelcoat", (min(s * .52, s * (x - .12)), y + .17, DECK + .002), (max(s * .52, s * (x - .12)), y + .215, z + .03), .004, hide="b", tint="#dcd8c8")


def rays(m, h):
    """A manta painted on each bow as one sees her from above, wings along the boat so that the flare can't fold them, and bubbles behind her."""
    wing = np.array([*MANTA, *((-a, b) for a, b in MANTA[-2:0:-1])])
    patch = np.array([(.06, .16), (.3, .1), (.52, .07), (.36, -.03), (.13, -.08)])
    for s, way in marks.both(h, m):
        k = math.radians(-24 * way)
        place = lambda q: np.asarray(q) @ np.array([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]]) * .76 + (way * 3.9, 1.12)
        tail = np.array([(.02, -.5), (.05, -.72), (.13, -.95), (.27, -1.12), (.25, -1.14), (.1, -.97), (.015, -.73), (-.02, -.5)]) * (-way, 1)
        for outline, y, tint in ((tail, marks.PROUD, BLUE), (wing, marks.PROUD - .001, BLUE), (patch, marks.PROUD - .0025, "#7fb0bd"), (patch * (-1, 1), marks.PROUD - .0025, "#7fb0bd")):
            q = place(outline)
            marks.spot(s, "paint", q[::-1] if _clockwise(q) else q, y, tint=tint)
        for x, z in ((-.12, .3), (.12, .3)):
            marks.spot(s, "paint", place([(x + .025 * math.cos(a), z + .025 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]), marks.PROUD - .003, tint="#dfe6e2")
        for dx, dz, r in ((-1.2, .26, .06), (-1.38, .13, .04), (-1.52, .3, .05), (-1.7, .18, .03)):
            a = np.linspace(0, 2 * math.pi, 11)[:-1]
            marks.spot(s, "paint", np.stack([way * (3.9 + dx) + r * np.cos(a), 1.15 + dz + r * np.sin(a)], -1), tint=TEAL)


def _clockwise(q):
    return (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0


def cabin(m, h):
    """Her cabin: as wide as the side decks leave room, open at the back, glass all round, in front in three planes; a helm with two screens, a board with today's dives, a
    first-aid box, the oxygen."""
    a, b, foot = SIDE, .95, 1.5
    q = np.array([(-a, BACK), (a, BACK), (a, FRONT - .75), (b, FRONT), (-b, FRONT), (-a, FRONT - .75)])
    row = (.34, 1.06)
    up = marine.house(m, q, foot, TOP - foot, {1: .05, 5: .05, 2: .42, 3: .6, 4: .42}, {0: None, 1: [(*row, .05, .95, 3)], 2: [(*row, .07, .93, 1)], 3: [(*row, .03, .97, 2)], 4: [(*row, .07, .93, 1)], 5: [(*row, .05, .95, 3)]},
                      WHITE, "gelcoat", "glass", "charcoal", .05, .04, .08)
    below(m, h, q, foot)
    for s in (-1, 1):
        beam(m, "gelcoat", (s * (a - .05), BACK + .05, DECK), (s * (a - .1), BACK + .05, TOP), .1, .1, tint=WHITE)
    marine.helm(m, .7, 2.85, DECK, 1.1, WHITE, 2)
    box(m, "gelcoat", (-1.35, 2.7, DECK + .002), (-.3, 3.3, DECK + .9), .03, hide="b", tint=WHITE), box(m, "canvas", (-1.25, 2.8, DECK + .9), (-.6, 3.2, DECK + .912), 0, tint="#e7dcb8")
    box(m, "gelcoat", (-1.6, .75, DECK + .002), (-1.15, 2.5, DECK + .42), .03, hide="b", tint=WHITE), marine_more.pad(m, rounded(.45, 1.7, .06, 2), DECK + .53, .11, BLUE, .5, YELLOW, x=-1.38, y=1.62)
    with m.at(1.45, 1.2, DECK + .002):
        gear_oxygen(m)
    with m.along((a, BACK), (a, FRONT - .75), DECK):
        marine.lifebuoy(m, .55, 1.1, -.01, .3)
    return up


def below(m, h, q, foot):
    """The cabin from its window sills down to the side decks, which climb towards the bow."""
    way = np.concatenate([q[k] + (q[(k + 1) % 6] - q[k]) * np.linspace(0, 1, 7)[:, None] for k in range(1, 6)])
    side_deck = lambda y: h.rail(y)[1] - .1
    low = [min(side_deck(y) - .03, h.deck(4.25) - .03 if y > FRONT - .8 else 9, foot - .01) for _, y in way]
    net, run = np.stack([np.insert(way, 2, low, 1), np.insert(way, 2, foot + .004, 1)]), np.append(0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1)))
    m.grid("gelcoat", net, uv=np.stack(np.broadcast_arrays(run, net[..., 2]), -1), tint=WHITE)
    into = np.sign(way - (0, 1.5)) * (-.05, 0) - np.outer(way[:, 1] > FRONT - .3, (0, .05))                     # the same seen from inside
    net = net[:, ::-1] + np.insert(into, 2, 0, 1)[::-1]
    m.grid("gelcoat", net, uv=np.stack(np.broadcast_arrays(run[::-1], net[..., 2]), -1), tint="#dcd8c8")
    beside(m, h, side_deck)


def beside(m, h, side_deck):
    """The narrow decks beside her cabin, and what shows of her hull in it."""
    ys = np.linspace(BACK, 4.22, 9)
    up = np.array([side_deck(y) for y in ys])
    out, floor = np.array([h.out(y, z) - h.thick * .6 for y, z in zip(ys, up)]), np.minimum(SIDE - .06, [h.out(y, DECK + .02) - h.thick - .03 for y in ys])
    for port in (False, True):
        with m.at(mirror=port):
            net = np.stack([np.stack([x, ys, up], -1) for x in (out, np.full(9, SIDE - .05))])
            m.grid("gelcoat", net, np.broadcast_to((0., 0, 1), net.shape), net[..., (1, 0)], tint="#cfd6d4")
            net = np.stack([np.stack([x, ys, z], -1) for x, z in ((np.full(9, SIDE - .06), up), (floor, np.full(9, DECK)))])
            m.grid("gelcoat", net, uv=net[..., 1:], tint="#dcd8c8")
            m.quads("gelcoat", [[(SIDE - .05, BACK, DECK), (out[0] - .1, BACK, DECK), (out[0], BACK, up[0]), (SIDE - .05, BACK, up[0])]], tint=WHITE)


def gear_oxygen(m):
    """The green bottle every dive boat must carry, in its bracket."""
    lathe(m, "gloss", [(0, 0), (.07, .0), (.08, .02), (.08, .5), (.05, .58), (.025, .6), (.025, .66), (0, .66)], 0, 0, 0, 10, limit=50, tint="#2f8a4e")
    lathe(m, "gloss", [(.0815, .2), (.0815, .34)], 0, 0, 0, 10, tint="white")


def roof(m):
    """The hard roof from the brow over her windows to the last tank, white and rounded at its edges, lamps under it: on top one walks."""
    y0, y1 = ROOF_AFT, FRONT - .25
    q = np.array([(-ROOF_HALF, y0), (ROOF_HALF, y0), (ROOF_HALF, y1 - 1.15), (1.2, y1 + .12), (-1.2, y1 + .12), (-ROOF_HALF, y1 - 1.15)])
    marine.slab(m, "gelcoat", marine.soft_corners(q, .3, 4), UPPER, UPPER - TOP, .05, .03, tint=WHITE)
    marine.trim(m, "gelcoat", [(0, 0), (.02, .0), (.02, .035), (0, .035)], np.insert(marine.soft_corners(q, .3, 4), 2, TOP + .03, 1), closed=True, tint=TEAL)
    for x, y in ((-.9, -.4), (.9, -.4), (-.9, -2.9), (.9, -2.9)):
        with m.at(x, y, TOP - .004, tip=90):
            lamps.bulkhead(m, 0, 0, 0, .08, plain=True, cage=False, back="white")
    for x in (-.8, .8):
        lamps.floodlight(m, x, y0 - .02, TOP + .05, .2, 42)
    gear.whitewash(m, .6, 3.2, UPPER + .035, 3, .3), birds.gull(m, -.5, 3.3, UPPER + .035, 210)


def pillars(m, h):
    """What carries the roof behind the cabin: a swept wing at either quarter, and a pipe on each side amidships."""
    for s in (-1, 1):
        x, z = h.rail(-2.7)
        side = np.array([(-3.1, z + .02), (-2.4, z + .02), (-2.45, z + .6), (-2.8, TOP - .3), (-3.3, TOP + .01), (-3.55, TOP + .01), (-3.4, TOP - .25), (-3.1, z + .75)])
        for face, way in ((0., 1), (-.07, -1)):
            p = np.stack([np.interp(side[:, 1], (z, TOP), (s * (x - .1), s * (ROOF_HALF - .12))) + s * face, side[:, 0], side[:, 1]], -1)
            m.quads("gelcoat", [[p[a], p[b], p[c], p[d]][::way * s] for a, b, c, d in ((0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5))], tint=WHITE)
        ring = np.stack([np.interp(side[:, 1], (z, TOP), (s * (x - .1), s * (ROOF_HALF - .12))) - s * .035, side[:, 0], side[:, 1]], -1)
        tube(m, "gelcoat", np.append(ring, ring[:1], 0), .038, 6, tint=WHITE)
        x, z = h.rail(-.9)
        rod(m, "chrome", (s * (x - .1), -.9, z + .03), (s * (ROOF_HALF - .12), -.9, TOP), .024, 8, tint="silver"), lathe(m, "chrome", [(.05, 0), (.05, .012), (.026, .03)], s * (x - .1), -.9, z + .03, 8, tint="silver")


def upper(m):
    """The upper deck: a second wheel behind a low screen, yellow seats, rails all round, a hatch and the ladder that comes up through it."""
    z = UPPER + .03
    q = np.array([(-1.15, 1.55), (1.15, 1.55), (1.15, 2.2), (.75, 2.75), (-.75, 2.75), (-1.15, 2.2)])
    marine.coaming(m, q, z, .78, -.1, .07, WHITE, None, .34, 3, .12), marine.helm(m, .35, 1.95, z, .9, WHITE, 1)
    for x, w in ((.35, .55), (-.6, .55)):
        box(m, "gelcoat", (x - w / 2, 1.0, z), (x + w / 2, 1.42, z + .42), .03, tint=WHITE), marine_more.pad(m, rounded(w, .46, .05, 2), z + .53, .1, YELLOW, .5, None, x=x, y=1.22)
        box(m, "canvas", (x - w / 2, .98, z + .6), (x + w / 2, 1.06, z + 1.02), .03, tint=YELLOW)
    for s in (-1, 1):
        box(m, "gelcoat", (min(s * 1.3, s * 1.72), -2.5, z), (max(s * 1.3, s * 1.72), -.2, z + .4), .03, tint=WHITE), marine_more.pad(m, rounded(.44, 2.3, .05, 2), z + .5, .1, YELLOW, .55, None, x=s * 1.51, y=-1.35)
    way = [(1.25, 2.55), (1.84, 1.7), (1.84, ROOF_AFT + .15), (-.35, ROOF_AFT + .15)]
    marine.railing(m, [(*p, z) for p in way], 1.0, 2, 1.25, .016, tint="silver")
    marine.railing(m, [(*p, z) for p in ((-1.1, ROOF_AFT + .15), (-1.84, ROOF_AFT + .15), (-1.84, 1.7), (-1.25, 2.55))], 1.0, 2, 1.25, .016, tint="silver")
    marine.ladder(m, (-.72, ROOF_AFT - .62, DECK), (-.72, ROOF_AFT + .05, UPPER), .46, .29, .02, hooks=.95)
    with m.along((1.84, -3.4), (1.84, -2.6), z):
        marine.lifebuoy(m, .5, .5, -.05, .34)
    gear.basket(m, 1.4, -3.0, z, "#3d6a92")


def canopy(m):
    """Over the upper deck a flat hard shade on raked pipes; on it the orange floats the law asks for, lashed down."""
    y0, y1, half = -1.5, 2.55, 1.45
    marine.slab(m, "gelcoat", marine.soft_corners(np.array([(-half, y0), (half, y0), (half - .1, y1), (-half + .1, y1)]), .25, 3), SHADE + .07, .07, .03, .04, tint=WHITE)
    for s in (-1, 1):
        for a, b in (((1.5, 1.75), (1.28, 2.2)), ((1.78, .9), (1.38, .4)), ((1.78, -2.0), (1.38, -1.3))):
            rod(m, "chrome", (s * a[0], a[1], UPPER + .03), (s * b[0], b[1], SHADE), .02, 8, tint="silver")
        rod(m, "chrome", (s * 1.62, -.55, UPPER + 1.05), (s * 1.38, .4, SHADE), .014, 6, tint="silver")
    z = SHADE + .1
    for k, (x, y) in enumerate(((-.72, -.75), (.72, -.7), (-.7, .55))):
        with m.at(x, y, z, turn=m.rnd(-4, 4)):
            ring = marine.soft_corners(np.array([(-.5, -.52), (.5, -.52), (.5, .52), (-.5, .52)]), .22, 4)
            tube(m, "canvas", [*np.insert(ring, 2, .13, 1), (*ring[0], .13)], .125, 8, tint="#d8602a"), tube(m, "rope", [*np.insert(ring * 1.24, 2, .1, 1), (*ring[0] * 1.24, .1)], .01, 4)
    birds.gull(m, .55, 1.5, z, 160)


def aloft(m):
    """Radar, aerials, lamps, and on its own pole the flag every captain has to steer round."""
    z = SHADE + .1
    marine.radar(m, 0, 1.75, z, 1.05, 20), marine.dome(m, .75, 2.05, z - .02, .2)
    marine.whip(m, -1.32, .9, z - .06, 2.45, -7), marine.whip(m, 1.32, .9, z - .06, 2.45, 8), marine.light(m, 0, -.2, z + .35, "white"), rod(m, "gelcoat", (0, -.2, z - .03), (0, -.2, z + .35), .02, 6, tint="white")
    rod(m, "gelcoat", (1.72, -3.3, UPPER + .03), (1.72, -3.5, UPPER + 2.75), .022, 7, tint="white")
    flag(m, 1.74, -3.48, UPPER + 1.75, 1.1, .82)
    for s, kind in ((1, "green"), (-1, "red")):
        marine.light(m, s * 1.9, 2.2, UPPER + .02, kind)


def flag(m, x, y, z, wide, high, drop=.1):
    """The red flag with its white stripe, pulled out by the wind, seen from both sides."""
    k, v = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 7))
    wave = .09 * np.sin(k * 8 + v * 1.2) * k ** .6
    p = np.stack([x + k * wide * .97, y + wave, z + v * high - k * drop - .03 * np.sin(k * 6) * (1 - v)], -1)
    u0, v0, u1, v1, _ = cloth.FLAGS["dive"]
    at = np.stack([u0 + (u1 - u0) * k, v0 + (v1 - v0) * v], -1)
    for q, a in ((p, at), ((p + (0, .006, 0))[:, ::-1], at[:, ::-1])):
        cloth.lay(m, q, cloth._quads(7, 11), a, "flags")
    for t in (0, 1):
        lathe(m, "chrome", [(0, -.03), (.014, 0), (0, .03)], x - .015, y, z + t * high * .97 + .01, 6, tint="silver")


def racks(m):
    """Down both sides a seat, and behind it a rack where the tanks stand upright, a pair to every diver: the vests already strapped to some, crates under the seat."""
    z, n = DECK + .43, 13
    for s in (-1, 1):
        part = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
        for (a, b), lo, hi, tint in (((1.16, 1.55), z - .05, z, WHITE), ((1.55, 1.87), z - .28, z - .24, WHITE), ((1.55, 1.585), z + .24, z + .3, "#c9ccca"), ((1.835, 1.87), z + .24, z + .3, "#c9ccca")):
            box(m, "gelcoat", (part(a, b)[0], -5.75, lo), (part(a, b)[1], -.55, hi), .012, tint=tint)
        marine_more.pad(m, rounded(.37, 5.1, .05, 2), z + .065, .06, BLUE, .74, None, x=s * 1.355, y=-3.15)
        for y in np.linspace(-5.7, -.6, 7):
            box(m, "gelcoat", (part(1.2, 1.24)[0], y - .03, DECK), (part(1.2, 1.24)[1], y + .03, z - .05), .006, hide="tb", tint=TEAL), box(m, "gelcoat", (part(1.55, 1.87)[0], y - .015, DECK), (part(1.55, 1.87)[1], y + .015, z + .3), .006, hide="b", tint=WHITE)
        for k in range(n):
            y = -5.5 + 4.75 * k / (n - 1)
            if m.chance(.9):
                tank(m, s * 1.71, y, z - .235, TANKS[(k * 3 + k // 5 + (s > 0)) % 8])
                if k % 4 == 1 + (s > 0):
                    vest(m, s * 1.71, y, z - .235, 180 * (s < 0), (YELLOW, "#3d6a92", "#c8452f")[k % 3])
        for k, tint in enumerate((YELLOW, "#c9c6b8", "#3d6a92")):
            crate(m, s * 1.4, -1.4 - 1.72 * k, DECK + .004, tint)


def tank(m, x, y, z, tint):
    """One tank: a boot, a shoulder, a valve with its knob, scratches round its waist. 130 triangles."""
    lathe(m, "rubber", [(0, 0), (.094, 0), (.098, .012), (.098, .05), (.08, .052)], x, y, z, 11, limit=50)
    lathe(m, "gloss", [(.09, .045), (.09, .52), (.082, .57), (.055, .615), (.01, .642)], x, y, z, 11, limit=50, tint=tint, vary=.05)
    lathe(m, "chrome", [(.02, .63), (.022, .68), (.03, .69), (.03, .72), (0, .725)], x, y, z, 7, tint="silver")
    rod(m, "rubber", (x, y + .02, z + .695), (x, y + .075, z + .695), .019, 6), rod(m, "chrome", (x, y, z + .695), (x, y - .05, z + .695), .014, 5, tint="silver")
    lathe(m, "gloss", [(.0915, .395), (.0893, .475)], x, y, z, 11, tint="white" if m.chance(.6) else "#2c2b30")


def vest(m, x, y, z, turn, tint):
    """A buoyancy vest strapped to a tank, with its regulator hung over the top."""
    with m.at(x, y, z, turn=turn):
        box(m, "canvas", (-.19, -.17, .14), (-.085, .17, .6), .045, tint="charcoal")
        for s in (-1, 1):
            box(m, "canvas", (-.24, s * .1 - .065, .1), (-.15, s * .1 + .065, .36), .035, tint=tint)
            tube(m, "canvas", [(-.13, s * .08, .58), (-.22, s * .09, .6), (-.25, s * .1, .44), (-.22, s * .12, .3)], .02, 4, tint="charcoal")
        tube(m, "rubber", fittings.bend([(0, .03, .7), (-.1, .1, .8), (-.26, .13, .72), (-.27, .06, .44)], .07, 3), .011, 5), lathe(m, "gloss", [(0, 0), (.035, .004), (.035, .03), (0, .04)], -.27, .06, .42, 8, tint="#2c2b30")
        tube(m, "rubber", fittings.bend([(0, -.03, .7), (-.09, -.12, .78), (-.25, -.13, .66), (-.26, -.1, .3)], .07, 3), .009, 5, tint=YELLOW)


def benches(m, h):
    """What sixteen people put down: a table for cameras with its blue rinsing tub, towels, bags, fins on the deck, a barrel of fresh water."""
    box(m, "gelcoat", (-.45, -.72, DECK + .78), (.45, -.12, DECK + .82), .02, tint=WHITE)
    for x in (-.4, .4):
        for y in (-.67, -.17):
            rod(m, "chrome", (x, y, DECK), (x, y, DECK + .78), .018, 6, tint="silver")
    marine_more.fishbox(m, .16, -.42, DECK + .82, .5, .42, .24, 0, "#3d7fb0"), household.coolbox(m, 0, -.42, DECK, 91, BLUE)
    z = DECK + .5
    for x, y, tint in ((1.36, -4.4, "aqua"), (-1.36, -2.5, "#c8452f"), (1.36, -1.7, YELLOW)):
        with m.at(x, y, z + .03, turn=m.rnd(60, 120), tip=90):
            beach.fins(m, 0, .3, .04, tint)
    resort.towel_rolls(m, 1.36, -3.1, z, 90, 4, .36, ("#f4ead6", YELLOW, "#8cc4c4")), resort.beach_bag(m, -1.36, -3.8, z, 30, "white", BLUE, YELLOW)
    gear.barrel(m, 1.45, -6.1, DECK, "#8f9a9c", "#2c5f6e", .27, .8)                              # fresh water for masks
    for k, tint in enumerate((YELLOW, "aqua", "#c8452f")):
        with m.at(1.45 + .285 * math.cos(2.2 + k * 1.1), -6.1 + .285 * math.sin(2.2 + k * 1.1), DECK + .83, turn=2.2 * 57.3 + k * 63 + 90):
            beach.mask(m, 0, .1, -.0, tint)
    beach.swim_ring(m, -1.5, -6.1, DECK + .1, 10, .3, .1, ("#c8452f", "white"))


def crate(m, x, y, z, tint):
    """A milk crate for somebody's things."""
    marine_more.fishbox(m, x, y, z, .5, .3, .24, 90, tint)


def suits(m):
    """Wet suits on hangers along a rail under the canvas, to starboard and to port, no two the same size."""
    for s, y0, n in ((1, -2.3, 5), (-1, -1.0, 3)):
        rod(m, "chrome", (s * 1.62, y0 - .1, TOP - .16), (s * 1.62, y0 + .36 * n, TOP - .16), .014, 6, tint="silver")
        for v in (y0 - .05, y0 + .36 * n - .05):
            tube(m, "rope", [(s * 1.62, v, TOP - .16), (s * 1.7, v, TOP - .02)], .007, 4)
        for k in range(n):
            tint = ("#3d6a92", "#c8452f", TEAL, "#7a5a8c", YELLOW, "#c8452f", TEAL)[k + (s < 0) * 4]
            with m.at(s * 1.62, y0 + .12 + .36 * k, TOP - .16, turn=m.rnd(-14, 14) + 90 * (1 - s), size=m.rnd(.84, 1.)):
                wetsuit(m, tint)


def wetsuit(m, tint, dark="#26272b"):
    """A suit of rubber on a hanger, its arms hanging, as broad along x as its wearer: panels of another colour down its sides. 170 triangles."""
    tube(m, "chrome", [(0, 0, 0), (0, .02, -.03), (0, 0, -.07)], .005, 4, tint="silver")
    a = np.linspace(0, 2 * np.pi, 11)
    rows = np.array([(.07, .05, -.05), (.1, .055, -.1), (.21, .06, -.15), (.2, .075, -.36), (.165, .07, -.58), (.185, .075, -.76), (.17, .06, -.84)])
    p = np.stack([np.stack([w * np.cos(a), d * np.sin(a) * (1 + .1 * np.cos(3 * a)), np.full(11, z)], -1) for w, d, z in rows[::-1]])
    for c in range(10):
        m.grid("canvas", p[:, c:c + 2], tint=tint if c in (0, 4, 5, 9) else dark)
    for s in (-1, 1):
        sway = m.rnd(-.03, .03)
        tube(m, "canvas", [(s * .17, 0, -.16), (s * .235, .01, -.3), (s * .245, .03 + sway, -.5), (s * .23, .05 + sway, -.66)], [.055, .05, .042, .034], 6, tint=tint)
        tube(m, "canvas", [(s * .09, 0, -.78), (s * .095, .005, -.98), (s * .09, sway * .5, -1.18), (s * .085, sway, -1.38)], [.085, .07, .06, .045], 7, tint=dark)


def transom(m, h):
    """The door through her stern, shut, with its hinges and its latch, and her name to the left and the right of it as one reads it from the water."""
    x, top = h.net[-1, 0, 0], h.net[-1, 0, 2]
    with h.sheet(m, stern=True) as s:
        box(s, "gelcoat", (-.5, -.03, .62), (.5, -.004, top - .03), .012, tint=WHITE), box(s, "rubber", (-.515, -.008, .605), (.515, -.002, top - .02), 0, tint="charcoal")
        for z in (.78, top - .2):
            box(s, "chrome", (.42, -.045, z - .03), (.56, -.028, z + .03), .005, tint="silver")
        box(s, "chrome", (-.44, -.05, top - .24), (-.34, -.028, top - .16), .006, tint="silver")
        for words, at, high, up in (("MANTA", -1, .23, top - .36), ("MAE", 1, .23, top - .36), ("KEY", -1, .1, top - .58), ("LENTO", 1, .1, top - .58)):
            letters.flat(s, "paint", [(BLUE, letters.moved(letters.lay(words, "heavy", high, fit=(x - .85, high)), at * (x + .45) / 2, up))], -.006)


def step(m, h):
    """The platform behind her, as wide as she is nearly and two steps over the water, three ladders hanging from it, the brackets under it, ropes to hold on to."""
    y, z = h.ends[0] - .62, .52
    marine.slab(m, "gelcoat", rounded(3.9, 1.2, .16, 3) + (0, y), z, .11, .02, tint=WHITE), marine.slab(m, "dock", rounded(3.6, .94, .06, 2) + (0, y), z + .025, .03, .004, tint="tan")
    for s in (-1, 1):
        for x in (.55, 1.45):
            beam(m, "steel", (s * x, y + .62, .05), (s * x, y - .2, z - .12), .05, .08, tint="silver")
        x, up = h.rail(-6.4)
        marine.cleat(m, s * (x - .1), -6.3, up + .04, .28, 90, "silver")
        marine.railing(m, [(s * (h.rail(v)[0] - .08), v, h.rail(v)[1] + .03) for v in (-5.6, -6.15, -6.75)][::s], .42, 1, .6, .015, tint="silver")
        tube(m, "chrome", [(s * .62, h.ends[0] - .06, h.net[-1, 0, 2] + .02), (s * .62, h.ends[0] - .1, h.net[-1, 0, 2] + .42), (s * .62, h.ends[0] + .5, h.net[-1, 0, 2] + .42), (s * .62, h.ends[0] + .52, h.net[-1, 0, 2] + .03)], .016, 6, tint="silver")
    for x in (-1.35, 0., 1.35):
        marine.ladder(m, (x, y - .78, -.85), (x, y - .64, z), .44, .28, .02, hooks=.5)
    marks.coil(m, -.7, y + .1, z + .03, .17, 4, YELLOW, .012)


def lights_below(m, h):
    """Low on either side aft two square holes in white frames, where her engines breathe."""
    for s, way in marks.both(h, m):
        for y in (-3.55, -4.35):
            box(s, "gelcoat", (y * way - .2, -.02, .38), (y * way + .2, -.002, .54), .012, tint=WHITE), box(s, "rubber", (y * way - .165, -.024, .405), (y * way + .165, -.018, .515), .008, tint="black")
            wear.stain(s, "soot", y * way, .44, .5, .3, .5, -.005)


def foredeck(m, h):
    """Forward: a hatch, a pad nobody is allowed on, the anchor and its winch, and the rail round her bow."""
    marine.hatch(m, 0, 4.75, h.deck(4.75) + .02, .62, .6, .08, WHITE, glass=True)
    marine_more.winch(m, 0, 5.8, h.deck(5.8) + .02, .34, .11, 1, WHITE), marine_more.chain(m, [(0, 5.95, h.deck(5.9) + .14), (0, 6.8, h.rail(6.8)[1] + .1)], .05)
    with m.at(0, 6.7, h.net[-1, -1, 2] + .11, tip=84):
        marine_more.anchor(m, 0, 0, 0, .66)
    box(m, "steel", (-.07, 6.6, h.net[-1, -1, 2] + .03), (.07, 7.22, h.net[-1, -1, 2] + .07), .01, tint="silver")
    way = hulls.loop(h, -.07, .05)
    marine.railing(m, way[way[:, 1] > 1.9], .62, 1, 1.15, .016, tint="silver")
    marks.coil(m, .5, 5.35, h.deck(5.35) + .01, .17, 4)
    for s in (-1, 1):
        marine.cleat(m, s * (h.rail(5.1)[0] - .09), 5.1, h.rail(5.1)[1] + .05, .26, 90 - 20 * s, "silver")


def worn(m, h):
    """Salt, rubber marks, rust under her fittings, a line of scum at the water, wet footprints."""
    for s, way in marks.both(h, m):
        for y in np.arange(-6.2, 5.6, 1.3):
            wear.stain(s, "drip", y * way + m.rnd(-.2, .2), h.rail(y)[1] - .2, m.rnd(.5, .9), m.rnd(.35, .6), .45, -.006)
            wear.stain(s, "rustrun", y * way + m.rnd(-.5, .5), h.rail(y)[1] - .22, m.rnd(.03, .06), m.rnd(.2, .45), .6, -.008)
        for y in np.arange(-6.4, 6., .8):
            wear.stain(s, m.pick(("moss", "mud")), y * way, .3 + .02 * max(y, 0), .9, .16, .4, -.0045, flat=False)
        wear.stain(s, "rustrun", 5.9 * way, 2.0, .09, .8, .7, -.007)
    for kind, x, y, w, v, a in (("mud", -.85, -2.5, .8, 3.6, .6), ("mud", .85, -2.8, .8, 4., .6), ("blot", 0, -6.1, 2.2, .7, .7), ("blot", .1, 1.5, 1.4, 1.8, .5)):
        wear.stain(m, kind, x, y, w, v, a, DECK + .003 + .0003 * len(kind), flat=True)
    with h.sheet(m, stern=True) as s:
        wear.stain(s, "soot", 1.3, .5, .4, .3, .6, -.008), wear.stain(s, "soot", -1.3, .5, .4, .3, .6, -.008)


def buoy(m):
    """The buoy on the reef: a fat red float with a white band, a steel pole with the flag, weed and barnacles where the sea works on it."""
    with docks.weedy(m, high=.13):
        lathe(m, "gelcoat", [(0, -.42), (.2, -.4), (.32, -.34), (.41, -.26), (.46, -.15), (.485, -.04), (.495, .03), (.5, .1)], seg=18, limit=50, tint="#b0564a")
    lathe(m, "gelcoat", [(.5, .1), (.505, .115), (.505, .25), (.49, .265)], seg=18, limit=50, tint="#dcd8c8")
    lathe(m, "gelcoat", [(.49, .265), (.44, .4), (.3, .5), (.13, .545), (.1, .56)], seg=18, limit=50, tint="#b0564a")
    for a in (10, 130, 250):
        with m.at(turn=a):
            letters.flat(m, "paint", [("#2b2b2d", letters.moved(letters.lay("7", "heavy", .115), 0, .182))], -.5085)
    ring = [(.508 * math.cos(a), .508 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 19)]
    wear.wrap(m, "streaks", ring, .255, .15, .8, closed=True), wear.wrap(m, "splash", ring, .11, .14, .6, closed=True)
    bleached(m), flange(m)
    for k in range(9):                                                                           # weed hanging from its foot
        a = k * 2 * math.pi / 9 + m.rnd(-.2, .2)
        long, sway, r = m.rnd(.35, .8), m.rnd(-.1, .1), .38
        rag = m.dice.uniform(-.07, .07, 4)
        p = np.array([[(r * math.cos(a + d + e * t) * (1 - .25 * t) + sway * t, r * math.sin(a + d + e * t) * (1 - .25 * t) + sway * t, -.26 - long * t) for d in (-v, v)] for t, v, e in zip((1, .66, .33, 0), (.02, .08, .12, .07), rag * 4)])
        m.grid("canvas", p, tint="#4d5a2c"), m.grid("canvas", p[:, ::-1] * (.985, .985, 1), tint="#3c4a26")
    lathe(m, "iron", [(.1, .545), (.1, .58), (.045, .6), (.045, .68), (.01, .682)], seg=8, tint="charcoal")
    rod(m, "steel", (0, 0, .6), (0, 0, 2.58), .022, 8, tint="silver"), lathe(m, "plastic", [(0, -.045), (.04, 0), (0, .045)], 0, 0, 2.6, 8, tint=YELLOW)
    flag(m, .03, 0, 1.72, 1.08, .8, .07)
    for s in (-1, 1):                                                                            # eyes to tie up to, and the rope somebody left
        tube(m, "steel", [(s * .32, -.05, .47), (s * .4, -.05, .56), (s * .4, .05, .56), (s * .32, .05, .47)], .016, 5, tint="grey")
    tube(m, "rope", [(-.4, .0, .55), (-.52, .02, .42), (-.56, .05, .15), (-.62, .1, .0), (-.85, .2, -.02), (-1.05, .15, -.05)], .016, 5, tint="#d8d2bf")
    lathe(m, "iron", [(.05, -.5), (.05, -.42)], seg=6, tint="rust")
    for k in range(5):
        with m.at(0, 0, -.52 - .105 * k, turn=90 * (k % 2)):
            tube(m, "rust", [(-.035, 0, -.05), (-.035, 0, .05), (.035, 0, .05), (.035, 0, -.05), (-.035, 0, -.05)], .012, 4, end="none")
    tube(m, "rope", [(0, 0, -1.0), (.05, .02, -6.), (.0, .1, -12.), (.15, .0, -18.)], .018, 5, tint="#6f7a5a")
    birds.gull(m, -.22, .1, .5, 130)


def bleached(m):
    """The crown of the buoy: pink where the sun stands on it, white under the gull, rust below the eyes."""
    r, z = np.array([.494, .444, .304, .134]), np.array([.268, .404, .504, .549])
    for a0, a1, tint, top, n in ((0, 360, "#d99a86", .62, 19), (118, 192, "#e6e2d6", .8, 6)):
        a = np.radians(np.linspace(a0, a1, n))
        fade = np.clip(np.array([.1, .4, .62, .7])[:, None] * top / .7 + m.dice.uniform(-.22, .22, (4, n)), 0, 1)
        fade[:, -1] = fade[:, 0] if n > 9 else 0
        net = np.stack([(r[:, None] + .003) * np.cos(a), (r[:, None] + .003) * np.sin(a), np.repeat(z[:, None], n, 1)], -1) + (0, 0, .003 * (n < 9))
        m.grid("wallpaint", net, uv=net[..., :2] * 2.3 + top * 9, tint=tint, fade=fade.ravel())
    for s in (-1, 1):
        with m.along((s * .46, -s * .2), (s * .46, s * .2)), m.at(.2, .012, 0, tip=-20):
            wear.stain(m, "rustrun", 0, .44, .2, .3, 1.)


def flange(m):
    """The bolted ring that holds its two halves together, and a collar of mussels where it meets the water."""
    lathe(m, "gelcoat", [(.5, .1), (.53, .104), (.53, .118), (.5, .124)], seg=18, limit=50, tint="#a9a692")
    for a in np.radians(np.arange(15, 375, 45)):
        box(m, "rust", (.517 * math.cos(a) - .012, .517 * math.sin(a) - .012, .118), (.517 * math.cos(a) + .012, .517 * math.sin(a) + .012, .131), 0, hide="b")
