"""The dive boat that takes sixteen people to the reef twice a day, and the buoy she ties up to there.

Her deck is at 1.1. The five who work on her stand at (.3, 2.6), (-.9, -1.5), (.9, -2.4), (-.9, -3.6) and (0, -5.4): the two gangways and the stern stay clear.
"""
import math

import numpy as np

from parts import beach, birds, cloth, docks, fittings, hulls, hulls_more, household, lamps, marine, marine_more, resort, wear
from shop import letters
from shop.outline import rounded
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

DECK, TOP = 1.1, 2.98
WHITE, BLUE, YELLOW, TEAL = "#e9e6da", "#1f4e79", "#f0b429", "#2f8f94"
SHELL = np.array([(-1.24, .26), (1.24, .26), (1.07, 3.34), (-1.07, 3.34)])                          # the cabin, wall 0 aft
TANKS = ("#f0b429", "#d9d8d0", "#f0b429", "#c8452f", "#8fa4ab", "#f0b429", "#3f6f9c", "#d9d8d0")


def boat(m):
    """Manta Mae: white over navy, a ray on either bow, a canvas top, and everything on her either wet or drying."""
    h = hulls.hull(m, "motor", 13., 4., WHITE, "#3a3f52", BLUE, TEAL, BLUE, .7, free=1.5, up=.75, aft=.02, mid=.45, fine=3.4, fine_low=3., flare=.6, well=(DECK, 3.5), band=.16, boot=(.1, .22, .2), deck_tint="#cfd6d4", cap=(.16, .04))
    hulls.scuppers(m, h, 5, .6), marks.taffrail(m, h, BLUE, "gelcoat"), lining(m, h)
    hulls_more.name(m, h, "MANTA MAE", "KEY LENTO", ink=BLUE, font="heavy", high=.25, at=.0645, drop=.5)
    marks.number(m, h, "LN 5127 DV", -2.2, BLUE, "heavy", .17, .52)
    rays(m, h), cabin(m), top(m), canopy(m, h)
    racks(m), benches(m, h), step(m, h), foredeck(m, h)
    suits(m), worn(m, h)
    hulls_more.fenders(m, h, (-5.2, -3.1, -.75), "sausage", .75, .13, tint="white")


MANTA = ((0, .3), (.05, .31), (.09, .43), (.15, .42), (.15, .29), (.34, .2), (.66, .1), (.95, .13), (1.16, .27), (1.02, .0), (.74, -.17), (.42, -.27), (.17, -.37), (.06, -.43), (.02, -.55), (0, -.56))    # the right half: nose, horn, wing, tail root


def lining(m, h):
    """A plain board inside her stern, over the seam between the lining of her sides and that of her transom."""
    x, y, z = h.net[-1, 0]
    box(m, "gelcoat", (-x + .12, y + .17, DECK + .002), (x - .12, y + .215, z + .03), .004, hide="b", tint="#dcd8c8")


def rays(m, h):
    """A manta painted on each bow as one sees her from above, wings along the boat so that the flare can't fold them, and bubbles behind her."""
    wing = np.array([*MANTA, *((-a, b) for a, b in MANTA[-2:0:-1])])
    patch = np.array([(.06, .16), (.3, .1), (.52, .07), (.36, -.03), (.13, -.08)])
    for s, way in marks.both(h, m):
        k = math.radians(-24 * way)
        place = lambda q: np.asarray(q) @ np.array([[math.cos(k), math.sin(k)], [-math.sin(k), math.cos(k)]]) * .8 + (way * 3.5, 1.25)
        tail = np.array([(.02, -.5), (.05, -.72), (.13, -.95), (.27, -1.12), (.25, -1.14), (.1, -.97), (.015, -.73), (-.02, -.5)]) * (-way, 1)
        for outline, y, tint in ((tail, marks.PROUD, BLUE), (wing, marks.PROUD - .001, BLUE), (patch, marks.PROUD - .0025, "#7fb0bd"), (patch * (-1, 1), marks.PROUD - .0025, "#7fb0bd")):
            q = place(outline)
            marks.spot(s, "paint", q[::-1] if _clockwise(q) else q, y, tint=tint)
        for x, z in ((-.12, .3), (.12, .3)):
            marks.spot(s, "paint", place([(x + .025 * math.cos(a), z + .025 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]]), marks.PROUD - .003, tint="#dfe6e2")
        for dx, dz, r in ((-1.2, .26, .06), (-1.38, .13, .04), (-1.52, .3, .05), (-1.7, .18, .03)):
            a = np.linspace(0, 2 * math.pi, 11)[:-1]
            marks.spot(s, "paint", np.stack([way * (3.5 + dx) + r * np.cos(a), 1.3 + dz + r * np.sin(a)], -1), tint=TEAL)


def _clockwise(q):
    return (q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]).sum() < 0


def cabin(m):
    """Her cabin: open at the back, glass all round, a helm with two screens, a board with today's dives, a first-aid box, the oxygen."""
    high, row = TOP - DECK, (.92, 1.66)
    up = marine.house(m, SHELL, DECK, high, {2: .34, 1: .08, 3: .08}, {0: None, 1: [(*row, .08, .9, 3)], 2: [(*row, .05, .95, 3)], 3: [(*row, .1, .92, 3)]}, WHITE, "gelcoat", "glass", BLUE, .05, .05, .07)
    for a, b in ((1, 2), (2, 3), (3, 0)):
        beam(m, "gelcoat", *([*(SHELL[k] + (up[k] - SHELL[k]) * .42), DECK + high * .42] for k in (a, b)), .03, .12, tint=TEAL)
    for s in (-1, 1):
        beam(m, "gelcoat", (s * 1.19, .3, DECK), (s * 1.13, .3, TOP), .09, .1, tint=WHITE)
    beam(m, "gelcoat", (-1.16, .3, TOP - .09), (1.16, .3, TOP - .09), .08, .18, tint=WHITE)
    marine.helm(m, .3, 2.98, DECK, 1.0, WHITE, 2)
    box(m, "gelcoat", (-1.0, 2.35, DECK + .002), (-.35, 3.2, DECK + .82), .03, hide="b", tint=WHITE), box(m, "canvas", (-.95, 2.45, DECK + .82), (-.45, 2.9, DECK + .832), 0, tint="#e7dcb8")
    box(m, "gelcoat", (-1.12, .5, DECK + .002), (-.72, 2.1, DECK + .42), .03, hide="b", tint=WHITE), marine_more.pad(m, rounded(.4, 1.58, .06, 2), DECK + .53, .11, BLUE, .5, YELLOW, x=-.92, y=1.3)
    with m.at(.98, 1.1, DECK + .002):
        gear_oxygen(m)
    with m.along((1.2268, .5), (1.131, 2.2), DECK):
        wear.band(m, "splash", .0, 1.7, .02, .4, .8, -.003)
        marine.lifebuoy(m, 1.0, .5, -.012, .3)


def gear_oxygen(m):
    """The green bottle every dive boat must carry, in its bracket."""
    lathe(m, "gloss", [(0, 0), (.07, .0), (.08, .02), (.08, .5), (.05, .58), (.025, .6), (.025, .66), (0, .66)], 0, 0, 0, 10, limit=50, tint="#2f8a4e")
    lathe(m, "gloss", [(.0815, .2), (.0815, .34)], 0, 0, 0, 10, tint="white")


def top(m):
    """The cabin's roof and what stands on it: the mast with the flag every captain must steer round, radar, a raft, whips, a hailer."""
    marine.roof(m, SHELL + np.array([(0, 0), (0, 0), (-.06, -.3), (.06, -.3)]), TOP, .16, .2, .08, .06, WHITE, TEAL, "gelcoat", .6)
    z = TOP + .11
    marine.mast(m, 0, .72, z, 2.25, .035, .9, [(1.1, .35, z), (-1.1, .35, z), (0, 3.0, z)], "white")
    flag(m, .04, .72, z + 1.05, 1.1, .82)
    marine.dome(m, -.62, 1.7, z, .24), marine.radar(m, .5, 2.35, z, 1.0, 20), marine_more.raft(m, .55, 1.35, z - .03, .25, .95)
    marine.whip(m, -1.15, 1.2, z - .03, 2.4, -7), marine.whip(m, 1.12, 2.3, z - .03, 1.9, 8)
    marine.light(m, 1.14, 2.7, z - .03, "green"), marine.light(m, -1.14, 2.7, z - .03, "red")
    lamps.floodlight(m, .5, .12, TOP - .02, .22, 42), lamps.floodlight(m, -.5, .12, TOP - .02, .22, 42)
    birds.gull(m, -.25, 2.7, z + .03, 210), gear.whitewash(m, -.2, 2.2, z + .05, 3, .2)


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


def canopy(m, h):
    """A canvas top over the whole deck on tubes, its edge laced to the frame, side curtains rolled up and tied."""
    wide, y0, y1, n = 1.8, -5.46, .36, 5
    k, y = np.linspace(-1, 1, 13), np.linspace(y0, y1, 4 * n + 1)
    sag = .05 * np.abs(np.sin((y - y0) / (y1 - y0) * n * np.pi))[:, None]
    p = np.stack(np.broadcast_arrays(k * wide, y[:, None], TOP + .02 + .1 * (1 - np.abs(k) ** 2.4) - sag), -1)
    m.grid("canvas", p, tint=BLUE, vary=.02), m.grid("canvas", (p - (0, 0, .012))[:, ::-1], tint="#3d6a92")
    mended_top(m, p, tuple(np.linspace(0, 4 * n, n + 1).astype(int)[1:-1]))
    for s in (-1, 1):
        foot, head = (np.stack(np.broadcast_arrays(s * (wide + o), y, TOP + .022 - d - sag[:, 0] * (o == 0)), -1) for o, d in ((.015, .17), (0, 0)))
        foot[:, 2] += .04 * (np.arange(len(y)) % 2)                                            # a cut edge that the wind has worked on
        q = np.stack([foot, head])
        for net in (q, q[::-1] - (s * .006, 0, 0)):
            m.grid("canvas", net if s > 0 else net[:, ::-1], tint=YELLOW)
        _posts(m, h, s)
        tube(m, "steel", [(s * 1.68, y0 + .06, TOP - .05), (s * 1.68, .3, TOP - .05)], .02, 6, tint="silver")
        tube(m, "canvas", [(s * 1.72, v, TOP - .13 - .015 * (i % 2)) for i, v in enumerate(np.linspace(-5.3, -3.35, 7))], .055, 7, tint="#cfd6d4")
        for v in (-5.1, -4.3, -3.5):
            tube(m, "rope", [(s * 1.68, v, TOP - .03), (s * 1.785, v, TOP - .13), (s * 1.7, v, TOP - .2), (s * 1.66, v, TOP - .1)], .008, 4)
    for v in np.linspace(y0 + .06, y1 - .1, n + 1):
        marine.pipe(m, [(a * 1.68, v, TOP - .035 + .09 * (1 - abs(a) ** 2.4)) for a in np.linspace(-1, 1, 7)], .019, bend=0, tint="silver")


def mended_top(m, p, seams):
    """The top of her canvas, which one sees from the quay: seams over the hoops, one panel newer than the rest, a patch, salt where rain has stood, gulls."""
    up = np.array([0, 0, .004])
    for k in seams:
        a = p[k] * .7 + p[k + 1] * .3
        m.grid("canvas", np.stack([p[k] + up, a + up]), tint="#16395a")
    m.grid("canvas", p[9:12] + up * .7, tint="#2b6a9a")
    m.grid("canvas", p[2:4, 8:11] + up, tint="#7d97a5")
    for x, y, w, v, kind in ((-.5, -4.6, 1.9, .7, "blot"), (.6, -2.35, 1.6, .7, "mud"), (.2, -.3, 2.2, .6, "blot")):
        j = int(np.argmin(np.abs(p[:, 0, 1] - y)))
        i = np.argsort(np.abs(p[j, :, 0] - x))[:1][0]
        marks.splat(m, x, y, float(p[j, i, 2]) + .035, w, v, "#9fb4bd", .62)
    for x, y in ((.9, -.9), (-.9, -1.4), (-1.1, -3.4), (.3, -4.9)):
        j, i = int(np.argmin(np.abs(p[:, 0, 1] - y))), int(np.argmin(np.abs(p[0, :, 0] - x)))
        marks.splat(m, *p[j, i] + (0, 0, .012), .26, .34)


def _posts(m, h, s):
    """The tubes that carry the canvas, three a side, stepped on her rail."""
    for v in (-5.2, -3.25, -1.3):
        rail, high = h.rail(v)
        marine.pipe(m, [(s * (rail - .09), v, high + .03), (s * 1.68, v, TOP - .05)], .024, bend=0, tint="silver"), lathe(m, "chrome", [(.05, 0), (.05, .012), (.026, .03)], s * (rail - .09), v, high + .04, 8, tint="silver")


def racks(m):
    """Down the middle: a bench of slats with holes, sixteen tanks standing in it, vests and hoses on some of them, a few chalked with what is left."""
    for y in (-5.05, -3.6, -2.1, -.65):
        for s in (-1, 1):
            beam(m, "steel", (s * .3, y, DECK), (s * .3, y, DECK + .86), .05, .05, tint="silver")
    for z in (.32, .84):
        for s in (-1, 1):
            box(m, "gelcoat", (s * .34 - .03, -5.15, DECK + z - .04), (s * .34 + .03, -.55, DECK + z + .04), .01, tint=WHITE)
    box(m, "dock", (-.33, -5.14, DECK + .24), (.33, -.56, DECK + .29), .004, tint="tan"), box(m, "gelcoat", (-.03, -5.14, DECK + .8), (.03, -.56, DECK + .87), .01, tint=WHITE)
    for k in range(16):
        x, y = (-.17, .17)[k % 2], -.88 - .565 * (k // 2)
        tank(m, x, y, DECK + .295, TANKS[(k * 3 + k // 5) % 8])
        if k in (1, 2, 5, 8, 11, 14):
            vest(m, x, y, DECK + .295, (k % 2) * 180, (YELLOW, "#3d6a92", "#c8452f")[k % 3])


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
    """Along both sides, lockers to sit on with baskets under them, and on them what sixteen people take off."""
    for s in (-1, 1):
        for a, b in ((-5.0, -3.1), (-2.95, -1.05), (-.9, .15)):
            box(m, "gelcoat", (min(s * 1.34, s * 1.74), a, DECK + .36), (max(s * 1.34, s * 1.74), b, DECK + .42), .015, tint=WHITE)
            for v in (a + .1, b - .1):
                box(m, "gelcoat", (min(s * 1.38, s * 1.7), v - .03, DECK), (max(s * 1.38, s * 1.7), v + .03, DECK + .37), .008, hide="tb", tint=TEAL)
            crate(m, s * 1.55, (a + b) / 2 - .33, DECK + .004, YELLOW if s > 0 else "#3d6a92"), crate(m, s * 1.55, (a + b) / 2 + .33, DECK + .004, "#c9c6b8")
    z = DECK + .42
    for x, y, tint in ((1.5, -4.5, "aqua"), (1.52, -2.0, YELLOW), (-1.52, -2.55, "#c8452f"), (-1.5, -.45, "aqua")):
        with m.at(x, y, z + .002, turn=m.rnd(0, 360), tip=90):
            beach.fins(m, 0, .3, .04, tint)
    resort.towel_rolls(m, 1.53, -3.5, z, 90, 5, .36, ("#f4ead6", YELLOW, "#8cc4c4")), resort.beach_bag(m, -1.53, -3.5, z, 30, "white", BLUE, YELLOW)
    household.coolbox(m, 1.52, -.35, z, 91, BLUE), household.pail(m, -1.5, -1.45, z, 20, "#c8452f")
    beach.swim_ring(m, -1.52, -4.5, z + .1, 10, .3, .1, ("#c8452f", "white"))
    gear.barrel(m, 1.5, -5.3, DECK, "#8f9a9c", "#2c5f6e", .27, .8)                              # fresh water for masks
    for k, tint in enumerate((YELLOW, "aqua", "#c8452f")):
        with m.at(1.5 + .285 * math.cos(2.2 + k * 1.1), -5.3 + .285 * math.sin(2.2 + k * 1.1), DECK + .83, turn=2.2 * 57.3 + k * 63 + 90):
            beach.mask(m, 0, .1, -.0, tint)


def crate(m, x, y, z, tint):
    """A milk crate for somebody's things."""
    marine_more.fishbox(m, x, y, z, .5, .3, .24, 90, tint)


def suits(m):
    """Wet suits on hangers along a rail under the canvas, to starboard and to port, no two the same size."""
    for s, y0, n in ((1, -2.95, 5), (-1, -1.0, 2)):
        rod(m, "chrome", (s * 1.5, y0 - .1, TOP - .16), (s * 1.5, y0 + .36 * n, TOP - .16), .014, 6, tint="silver")
        for v in (y0 - .05, y0 + .36 * n - .05):
            tube(m, "rope", [(s * 1.5, v, TOP - .16), (s * 1.64, v, TOP - .05)], .007, 4)
        for k in range(n):
            tint = ("#3d6a92", "#c8452f", TEAL, "#7a5a8c", YELLOW, "#c8452f", TEAL)[k + (s < 0) * 5]
            with m.at(s * 1.5, y0 + .12 + .36 * k, TOP - .16, turn=m.rnd(-14, 14) + 90 * (1 - s), size=m.rnd(.84, 1.)):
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


def step(m, h):
    """The swimming step behind her, ladders on both sides of it, a gap in the rail, hand holds, and the board that says where not to stand."""
    marine.slab(m, "gelcoat", rounded(3.2, .95, .12, 3) + (0, -6.94), .26, .14, .02, tint=WHITE), marine.slab(m, "dock", rounded(2.9, .7, .05, 2) + (0, -6.95), .285, .03, .004, tint="tan")
    for s in (-1, 1):
        beam(m, "steel", (s * .9, -6.5, .0), (s * .9, -7.2, .13), .05, .09, tint="silver")
        marine.ladder(m, (s * 1.2, -7.5, -.95), (s * 1.2, -7.43, .32), .42, .27, .019, hooks=.62)
        marine.ladder(m, (s * 1.28, -6.58, .3), (s * 1.28, -6.56, h.rail(-6.4)[1] + .05), .44, .3, .02, hooks=.42)
    for s in (-1, 1):
        x = h.rail(-6.2)[0]
        marine.cleat(m, s * (x - .12), -6.0, h.rail(-6.)[1] + .05, .3, 90, "silver")
        marine.railing(m, [(s * (h.rail(v)[0] - .08), v, h.rail(v)[1] + .04) for v in (-5.35, -5.9, -6.35)][::s], .45, 1, .55, .015, tint="silver")
    marks.coil(m, -1.25, -6.85, .29, .17, 4, YELLOW, .012)


def foredeck(m, h):
    """Forward: a hatch, a pad nobody is allowed on, the anchor and its winch, and the rail round her bow."""
    marine.hatch(m, 0, 4.25, h.deck(4.25) + .02, .62, .6, .08, WHITE, glass=True)
    marine_more.winch(m, 0, 5.3, h.deck(5.3) + .02, .34, .11, 1, WHITE), marine_more.chain(m, [(0, 5.45, h.deck(5.4) + .14), (0, 6.3, h.rail(6.3)[1] + .1)], .05)
    with m.at(0, 6.2, h.net[-1, -1, 2] + .11, tip=84):
        marine_more.anchor(m, 0, 0, 0, .66)
    box(m, "steel", (-.07, 6.1, h.net[-1, -1, 2] + .03), (.07, 6.72, h.net[-1, -1, 2] + .07), .01, tint="silver")
    way = hulls.loop(h, -.07, .05)
    marine.railing(m, way[way[:, 1] > 1.2], .55, 1, 1.15, .016, tint="silver")
    marks.coil(m, .5, 4.85, h.deck(4.85) + .01, .17, 4)
    for s in (-1, 1):
        marine.cleat(m, s * (h.rail(4.6)[0] - .09), 4.6, h.rail(4.6)[1] + .05, .26, 90 - 20 * s, "silver")


def worn(m, h):
    """Salt, rubber marks, rust under her fittings, wet footprints."""
    for s, way in marks.both(h, m):
        for y in (-5.6, -4.1, -2.6, -1.1, .4, 1.9, 3.4, 4.9):
            wear.stain(s, "drip", y * way, h.rail(y)[1] - .22, 1.6, 1.1, .6, -.006)
            wear.stain(s, "rustrun", y * way + m.rnd(-.5, .5), h.rail(y)[1] - .24, m.rnd(.08, .16), m.rnd(.4, .9), .7, -.008)
        wear.patches(s, "chips", *sorted((-6.1 * way, 4.4 * way)), .25, .95, .2, -.005, low=.6)
        for y in np.arange(-5.9, 5.6, .9):                                                         # the scum line, and what the anchor chain has scraped off her bow
            wear.stain(s, m.pick(("moss", "blot", "mud")), y * way, .62 + .03 * max(y, 0), 1.1, .42, .55, -.0045, flat=False)
        wear.stain(s, "rustwide", 5.35 * way, 1.95, .5, 1.2, .8, -.007), wear.stain(s, "rustrun", 4.7 * way, 2.0, .25, 1.1, .8, -.007)
    for kind, x, y, w, v, a in (("mud", -.85, -2.5, .8, 3.6, .8), ("mud", .85, -2.8, .8, 4., .8), ("blot", 0, -5.75, 2.6, .9, .9), ("moss", 1.72, -2.8, .2, 5., .8), ("moss", -1.72, -2.8, .2, 5., .8), ("blot", .1, 1.5, 1.4, 1.8, .7)):
        wear.stain(m, kind, x, y, w, v, a, DECK + .003 + .0003 * len(kind), flat=True)
    with h.sheet(m, stern=True) as s:
        wear.stain(s, "soot", .95, .62, .5, .4, .9, -.008), wear.stain(s, "soot", -.95, .62, .5, .4, .9, -.008)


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
