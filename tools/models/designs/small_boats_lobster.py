"""The lobster boat of the Keys: forty feet, high at the bow and low aft, so that a trap comes over the rail without lifting. Her house is as wide as leaves a foot's
breadth to walk on either side, its roof runs on over the man at the hauler, and behind him the deck is stacked with traps.

Heights over the sea: her sole .42, the rail aft .92, the roof 2.85. The man at the pot hauler stands on the sole at (.9, -1.0).
"""
import math

import numpy as np

from parts import birds, cloth, hulls, hulls_more, lamps, marine, marine_more, wear
from shop import letters
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

SOLE, SILL, ROOF = .42, 1.06, 2.72                       # what one stands on, where the walls of her house begin, and the underside of her roof
WIDE, HOUSE, AFT = 1.5, (0., 2.75), 1.9                 # half the house's width, where it starts and ends, how far its roof runs on behind it
BLUE, CORAL, CREAM = "#7ba3ad", "#bf5d45", "#e6dfc9"
TRAP = .81, .61, .41                                    # the lath trap of the Keys: 32 by 24 by 16 inches
HEAPS = ((2, 3, 3, 3, 2), (3, 4, 4, 3, 2), (3, 4, 4, 3, 1), (2, 3, 2, 2, 0))          # how many traps stand on each other: port to starboard, each from aft forward


def lobster(m):
    """Miss Coral. Repainted by her owner every other spring; her engine is older than he is."""
    h = hulls.hull(m, "lobster", long=11.9, wide=4.1, paint=BLUE, bottom="#6b2f2a", stripe=CREAM, sheer=CREAM, trims=CORAL, age=.6, free=.92, up=.95, aft=.03, low=.2, draught=.75,
                   wall=(.5, .3), well=(SOLE, 2.83), band=.13, deck_tint="#9a9c94", boot=(.05, .13, .14), rub=(.05, .075, .17), flare=.9, cap=(.16, .04))
    marks.taffrail(m, h, CORAL)
    hulls.scuppers(m, h, 5, .6)
    hulls_more.name(m, h, "MISS CORAL", "KEY LENTO", ink="#2b3c52", font="slab", high=.2, at=.27, drop=.42)
    marks.number(m, h, "LN 2280", 1.05, "#2b3c52", "slab", .1, .33)
    cabin(m, h), walkways(m, h), cuddy(m, h), foredeck(m, h)
    hauler(m, h), timbers(m, h), bench(m), stack(m), stern(m, h), stains(m, h)
    hulls_more.sterngear(m, h)


# the house ----------------------------------------------------------------------------------------------------

def cabin(m, h):
    """The wheelhouse: it stands on the side decks, not on the sole, or its front corners would come out through her bow. Open behind, windows all round, those in front in three planes."""
    a, b, (y0, y1) = WIDE, .74, HOUSE
    q = np.array([(-a, y0), (a, y0), (a, y1 - .48), (b, y1), (-b, y1), (-a, y1 - .48)])
    row = (.42, 1.24)
    side, cheek, front = [(*row, .05, .95, 2)], [(*row, .08, .92, 1)], [(*row, .035, .965, 2)]
    top = marine.house(m, q, SILL, ROOF - SILL, {1: .05, 5: .05, 2: .22, 3: .28, 4: .22}, {0: None, 1: side, 2: cheek, 3: front, 4: cheek, 5: side}, CREAM, "paint", "glass", "charcoal", .045, .022, .07)
    skirt(m, h, q), lining(m, h)
    over = top - [(0, AFT), (0, AFT), (0, 0), (0, 0), (0, 0), (0, 0)]
    marine.roof(m, over, ROOF, .1, .16, .08, .05, "#dcd8cb", CORAL, "paint", .6)
    for s in (-1, 1):                                                                             # what carries the roof behind the house
        rod(m, "paint", (s * (a - .1), y0 - AFT + .06, SOLE), (s * (a - .12), y0 - AFT + .06, ROOF), .024, 8, tint=CORAL)
        beam(m, "paint", (s * (a - .035), y0 + .04, SOLE), (s * (a - .085), y0 + .04, ROOF), .07, .07, tint=CREAM)
        tube(m, "chrome", [(s * (a - .02), y0 - AFT + .25, ROOF + .09), (s * (a - .02), y0 - AFT + .3, ROOF + .15), (s * (a - .02), y1 - .75, ROOF + .15), (s * (a - .02), y1 - .7, ROOF + .09)], .012, 5, tint="silver")
    aloft(m), inside(m), exhaust(m, -1.18, .28)
    for x, kind, tint in ((-.95, "trousers", "#dd9a2e"), (-.5, "shirt", "#c9b489")):
        with m.at(x, y0 - .02, ROOF - .05):
            cloth.garment(m, kind, tint=tint)


def side_deck(h, y):
    """How high the narrow decks beside the house lie."""
    return h.rail(y)[1] - .05


def skirt(m, h, q):
    """What closes her house down to the decks it stands on, which climb towards the bow while its walls begin level."""
    way = np.concatenate([q[k] + (q[(k + 1) % 6] - q[k]) * np.linspace(0, 1, 7)[:, None] for k in range(1, 6)])
    low = [min(side_deck(h, y), h.deck(HOUSE[1] + .1) if y > HOUSE[1] - .4 else 9) - .02 for _, y in way]
    net = np.stack([np.insert(way, 2, low, 1), np.insert(way, 2, SILL + .004, 1)])
    run = np.append(0, np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1)))
    m.grid("paint", net, uv=np.stack(np.broadcast_arrays(run, net[..., 2]), -1), tint=CREAM)


def lining(m, h):
    """Her house below the side decks, seen only from within: a floor, and sides that follow the hull."""
    ys = np.linspace(HOUSE[0] + .07, HOUSE[1] + .05, 8)
    foot = np.minimum(WIDE - .06, [h.out(y, SOLE + .02) - h.thick - .03 for y in ys])
    rows = np.stack([np.stack([x, ys, z], -1) for x, z in ((foot, np.full(8, SOLE)), (np.full(8, WIDE - .06), [side_deck(h, y) for y in ys]))])
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("paint", rows[::-1], uv=rows[::-1, :, 1:], tint="#c4bda8")
    floor = np.stack([np.stack([x, ys, np.full(8, SOLE + .008)], -1) for x in (-foot, foot)], 1)
    m.grid("paint", floor, np.broadcast_to((0., 0, 1), floor.shape), floor[..., (1, 0)], tint="#8b7a62")


def aloft(m):
    """On the roof: mast and lamps, the scanner, aerials eight feet long, floats, and the board with her buoy colours and trap number, which the law wants to read from the air."""
    top = ROOF + .12
    marine.mast(m, 0, 1.35, top - .03, 1.7, .03, .7, [(1.2, -.3, top), (-1.2, -.3, top)], "#d9d6ca")
    marine.whip(m, -1.3, .15, top, 2.45, 5), marine.whip(m, 1.3, .6, top, 2.45, -6)
    marine.dome(m, -.55, 2.05, top, .23), marine.light(m, 1.42, 1.9, top - .03, "green"), marine.light(m, -1.42, 1.9, top - .03, "red")
    for x in (-.9, .9):
        lamps.floodlight(m, x, HOUSE[0] - AFT + .04, ROOF - .02, .17, 40, 0)
    for x, y, tint in ((-.85, -.9, "orange"), (-.5, -1.1, "#d9a441"), (-.72, -.62, "white")):
        gear.buoy(m, x, y, top + .07, tint)
    marks.coil(m, .7, -.9, top, .22, 4)
    colours(m, .25, .1, top)


def disc(m, r, high=.0):
    """Her buoy's colours as the law wants them shown: a round of orange in a black line with a white band across."""
    for k, (size, tint) in enumerate(((r, "#23272b"), (r * .93, "orange"))):
        lathe(m, "paint", [(size, .002 + .0015 * k), (0, .002 + .0015 * k)], 0, 0, high, 24, tint=tint)
    box(m, "paint", (-r * .92, -r * .28, high + .004), (r * .92, r * .28, high + .0055), 0, tint="white")


def colours(m, x, y, z):
    """Flat on the roof, to be read from the air: the disc and the number of her traps. The same, small, on both sides of the house."""
    with m.at(x, y, z + .052):
        box(m, "paint", (-.62, -.42, -.03), (.62, .36, -.004), .004, tint="#e6e2d6"), disc(m, .2)
        with m.at(0, -.4, .002, tip=-90):
            letters.flat(m, "paint", [("#23272b", letters.moved(letters.lay("X-318", "block", .17, fit=(1.0, .17)), 0, 0))], -.001)
    for s in (-1, 1):
        with m.along((WIDE, HOUSE[0]), (WIDE, HOUSE[1]), SILL) if s > 0 else m.along((-WIDE, HOUSE[1]), (-WIDE, HOUSE[0]), SILL), m.at(.75 if s > 0 else 2.0, 0, .2):
            with m.at(-.45, -.003, 0, tip=90):
                disc(m, .1)
            letters.flat(m, "paint", [("#23272b", letters.moved(letters.lay("X-318", "block", .13), .12, -.065))], -.006)


def inside(m):
    """What a man keeps within reach of her wheel: a dash with the plotter and the sounder, the radio under the roof, a stool, charts, a gaff along the beams, one lamp."""
    y = HOUSE[1]
    box(m, "paint", (-1.25, y - .62, SOLE), (.12, y - .2, SOLE + .88), .012, tint="#a9ada2"), box(m, "rubber", (-1.22, y - .6, SOLE + .88), (.1, y - .22, SOLE + .89), 0, tint="charcoal")
    box(m, "smoked", (-1.02, y - .635, SOLE + .06), (-.45, y - .615, SOLE + .8), 0, tint=(.02, .022, .025))                                  # down to the bunks
    marine.helm(m, .66, y - .82, SOLE, 1.05, "#a9ada2", 2)
    with m.at(.66, y - 1.5, SOLE + .01):
        lathe(m, "steel", [(.2, 0), (.2, .02), (.035, .04), (.035, .62), (.1, .64)], seg=9, tint="silver"), box(m, "canvas", (-.22, -.2, .64), (.22, .2, .73), .035, tint="#39434c")
        box(m, "canvas", (-.22, -.24, .74), (.22, -.17, 1.14), .03, tint="#39434c")
    box(m, "plastic", (-.2, y - .78, ROOF - .2), (.25, y - .55, ROOF - .05), .01, tint="charcoal"), tube(m, "rubber", [(-.12, y - .78, ROOF - .14), (-.2, y - .86, ROOF - .4), (-.28, y - .8, ROOF - .26)], .008, 4)
    box(m, "canvas", (-.95, y - .58, SOLE + .9), (-.4, y - .26, SOLE + .91), 0, tint="cream")
    lathe(m, "gloss", [(0, 0), (.045, 0), (.045, .2), (.035, .23), (.035, .28), (0, .29)], -1.1, y - .42, SOLE + .89, 9, limit=50, tint="#3f7560")
    rod(m, "bare", (1.05, .3, ROOF - .07), (1.05, 2., ROOF - .07), .014, 5), rod(m, "zinc", (1.05, 2., ROOF - .07), (1.1, 2.1, ROOF - .15), .007, 4)
    with m.at(0, .9, ROOF - .005, tip=90):
        lamps.bulkhead(m, 0, 0, 0, .09, plain=True, cage=False, back="white")


def exhaust(m, x, y):
    """Her engine breathes out through the roof and has painted it black."""
    lathe(m, "rust", [(.05, SOLE), (.05, ROOF + .95), (.062, ROOF + .96), (.062, ROOF + 1.), (.045, ROOF + 1.), (.04, ROOF + .7), (0, ROOF + .7)], x, y, 0, 9, limit=60)
    lathe(m, "zinc", [(.085, ROOF + .1), (.085, ROOF + .62), (.07, ROOF + .62), (.07, ROOF + .1), (.085, ROOF + .1)], x, y, 0, 9)
    wear.stain(m, "soot", x + .15, y - .1, .7, .6, .8, ROOF + .135, flat=True)


def walkways(m, h):
    """The narrow decks beside her house, a hand under the rail, and the steps that end them."""
    ys = np.linspace(HOUSE[0], HOUSE[1] + .06, 8)
    up = np.array([side_deck(h, y) for y in ys])
    out = np.array([h.out(y, z) - h.thick * .6 for y, z in zip(ys, up)])
    for port in (False, True):
        with m.at(mirror=port):
            net = np.stack([np.stack([x, ys, up], -1) for x in (out, np.full(8, WIDE - .05))])
            m.grid("paint", net, np.broadcast_to((0., 0, 1), net.shape), net[..., (1, 0)], tint="#9a9c94")
            a, b, z = WIDE - .05, out[0], up[0]
            m.quads("paint", [[(a, ys[0], SOLE), (b - .09, ys[0], SOLE), (b, ys[0], z), (a, ys[0], z)]], tint=CREAM)


def cuddy(m, h):
    """The low cabin under her foredeck: two bunks and a stove, with ports in its sides and a hatch in its roof."""
    y0, y1 = HOUSE[1] + .02, 4.75
    z = h.deck(3.) - .06
    way = hulls.room(h, y0, y1, gap=.36, steps=3)
    top = marine.house(m, way, z, .44, .07, {}, CREAM, "paint", soft=.14)
    marine.roof(m, top, z + .44, .04, thick=.045, crown=.06, tint="#dcd8cb", edge=CORAL, stuff="paint", age=.5)
    marine.hatch(m, 0, 3.7, z + .53, .56, .56, .07, CREAM, glass=True)
    a, b = way[1], way[2]
    for s in (-1, 1):
        for y in (3.15, 3.75):
            x = np.interp(y, way[1:5, 1], way[1:5, 0]) - .03
            with m.along((x, y - s), (x, y + s)) if s > 0 else m.along((-x, y + 1), (-x, y - 1)):
                marine.porthole(m, 1, z + .22, .09, y=-.005)


def foredeck(m, h):
    """Anchor on its roller, chain, a samson post with turns of rope, cleats, and a rail of pipe round the bow."""
    y = h.net[-1, -1, 1]
    z, top = h.deck(5.2), h.net[-1, -1, 2] + h.cap[1] * h.by
    box(m, "paint", (-.12, y - .36, top - .01), (.12, y - .03, top + .014), .004, tint=CORAL)
    box(m, "steel", (-.08, y - .5, top + .014), (.08, y + .16, top + .05), .01, tint="silver")
    with m.at(0, y - .42, top + .1, tip=86):                                                     # drawn up home: ring aft, flukes out over the stem
        marine_more.anchor(m, 0, 0, 0, .72)
    marine_more.chain(m, [(0, y - .42, top + .09), (0, y - .56, top + .04), (0, 5.0, z + .33), (.03, 4.9, z + .05)], .05)
    beam(m, "bare", (0, 4.95, z - .2), (0, 4.95, z + .42), .12, .12, bevel=.02, tint="tan"), rod(m, "iron", (-.16, 4.95, z + .3), (.16, 4.95, z + .3), .016, 6, tint="charcoal")
    marks.coil(m, -.36, 4.95, z + .01, .15, 4, thick=.014)
    for s in (-1, 1):
        for v in (4.2, -5.2):
            x, up = h.rail(v)
            marine.cleat(m, s * (x - .03), v, up + .04, .25, 90 - 14 * s * (v > 0), "silver")
    way = hulls.loop(h, -.05, .05)
    marine.railing(m, way[way[:, 1] > 2.9], .62, 1, 1.05, .0125, tint="silver")


# the work deck ------------------------------------------------------------------------------------------------

def hauler(m, h):
    """The pot hauler: a davit with a block over her side, the wheel that grips the rope, and its levers."""
    x, z = h.rail(-.9)
    marine_more.davit(m, x - .06, -.42, z + .03, 1.15, .5, .038, CORAL, fall=.7)
    with m.at(x - .1, -.95, z + .03):
        box(m, "steel", (-.12, -.12, 0), (.1, .12, .05), .01, tint="charcoal"), rod(m, "steel", (-.02, 0, .05), (-.02, 0, .32), .05, 8, tint=CORAL)
        with m.at(-.02, 0, .4, lean=90):
            lathe(m, "chrome", [(0, -.02), (.17, -.02), (.18, .0), (.08, .035), (.08, .05), (.18, .085), (.17, .105), (0, .105)], seg=16, tint="silver")
        rod(m, "steel", (-.1, .1, .05), (-.16, .13, .45), .01, 5, tint="red"), lathe(m, "plastic", [(0, -.02), (.022, 0), (0, .022)], -.16, .13, .45, 7, tint="black")
        with m.at(.07, 0, .4, lean=90):
            lathe(m, "iron", [(.05, 0), (.045, .03), (0, .035)], seg=8, tint="charcoal")
            for k in range(6):
                lathe(m, "iron", [(.014, .0), (.014, .014), (0, .014)], .12 * math.cos(k * 1.047), .12 * math.sin(k * 1.047), 0, 6, tint="charcoal")
    tube(m, "rubber", [(x - .2, -.9, z + .1), (x - .3, -.7, SOLE + .25), (x - .42, -.2, SOLE + .03), (x - .6, .4, SOLE + .02)], .016, 5)
    gear.barrel(m, 1.2, -1.75, SOLE, "#3f6f9c", "#8a6a5a")
    marks.coil(m, .25, -.75, SOLE, .2, 4, "#5f9a78", .014)
    with h.sheet(m) as s:                                             # every pot has been dragged up here, over a sheet of steel
        box(s, "steel", (-1.75, -.012, .1), (.15, -.002, .7), .003, hide="f", tint="#8f9692")
        wear.patches(s, "chips", -1.3, -.1, .3, .72, .5, -.004, cut=.16)
        wear.stain(s, "drip", -.7, .74, .8, .55, .7, -.006)


def timbers(m, h):
    """Two rough boards along either rail and more over the stern, on which the traps slide."""
    for s in (-1, 1):
        ys = np.linspace(-5.6, -.1, 7)
        for off in (.03, .15):
            for a, b in zip(ys, ys[1:]):
                beam(m, "bare", *((s * (h.rail(y)[0] - off), y, h.rail(y)[1] + .062) for y in (a, b)), .075, .045, bevel=.008, end="none", tint="#8a7458")
    y, z = h.ends[0] + .1, h.rail(h.ends[0])[1] + .062
    beam(m, "bare", (-h.rail(y)[0] + .2, y, z), (h.rail(y)[0] - .2, y, z), .09, .045, bevel=.008, tint="#8a7458")


def bench(m):
    """A cull table to port: the ruler, the gloves, a tote of short ones going back."""
    for y in (-1.55, -.3):
        for x in (-1.72, -1.28):
            beam(m, "steel", (x, y, SOLE), (x, y, SOLE + .82), .04, .04, bevel=0, tint="silver")
    box(m, "paint", (-1.77, -1.65, SOLE + .82), (-1.2, -.2, SOLE + .86), .008, tint="#c9c6b8"), box(m, "paint", (-1.77, -1.65, SOLE + .86), (-1.74, -.2, SOLE + .94), .005, tint=CORAL)
    marine_more.fishbox(m, -1.48, -1.25, SOLE + .86, .5, .36, .2, 90, "#d9a441")
    marine_more.fishbox(m, -1.48, -.95, SOLE + .01, .8, .46, .3, 88, "#3f6f9c")
    for x, y, t in ((-1.44, -.6, 20), (-1.56, -.45, 75)):
        with m.at(x, y, SOLE + .865, turn=t):
            box(m, "rubber", (-.05, -.1, 0), (.05, .05, .025), .01, tint="#d87a34"), box(m, "rubber", (.05, -.06, 0), (.085, .01, .02), .008, tint="#d87a34")
            for k in range(4):
                box(m, "rubber", (-.048 + k * .025, .04, 0), (-.028 + k * .025, .13 - .01 * abs(k - 1.5), .02), .006, tint="#d87a34")


def stack(m):
    """Fifty traps, four abreast and up to four high, with lines and floats on top. Those that stand right inside the heap are left out."""
    kits = [Model("trap", k) for k in range(3)]
    for kit, tint in zip(kits, (None, "silver", "sand")):
        marine_more.trap(kit, 0, 0, 0, *TRAP, plain=True, tint=tint)
    tall = np.pad(np.array(HEAPS), 1)
    for i, heap in enumerate(HEAPS):
        for j, high in enumerate(heap):
            x, y = -1.26 + .84 * i, -5.25 + .635 * j
            for c in range(high):
                if c < high - 1 and min(tall[i, j + 1], tall[i + 2, j + 1], tall[i + 1, j], tall[i + 1, j + 2]) > c:
                    continue
                m.place(m.pick(kits), [(x + m.rnd(-.025, .025), y + m.rnd(-.02, .02), SOLE + c * .43, m.rnd(-3, 3) + 180 * m.chance(.5), 1.)])
            for _ in range((0, 2, 1, 2)[(i + j) % 4]):
                gear.buoy(m, x + m.rnd(-.22, .22), y + m.rnd(-.14, .14), SOLE + high * .43 + .085, m.pick(("orange", "white", "#d9a441")))
    gear.trap_line(m, [(-1.2, -4.6, SOLE + 1.32), (-.6, -4.1, SOLE + 1.74), (.5, -4.4, SOLE + 1.74), (1.3, -4.6, SOLE + 1.32)])
    marks.net_heap(m, .85, 1.5, -3.15, -2.5, SOLE + .88, .2, "#4b7a86", n=2, ropes=2, rows=(7, 7))


def stern(m, h):
    """Behind the traps: a hose, and a pelican who waits for bait."""
    marks.coil(m, 1.45, -5.55, SOLE, .2, 4, "#5f9a78", .014)
    x, z = h.rail(-5.4)
    birds.pelican(m, -x + .08, -5.3, z + .05, 250)
    birds.gull(m, .6, 1.6, ROOF + .14, 150)
    marks.splat(m, -x + .3, -5.55, SOLE + .008, .3, .35)
    gear.whitewash(m, .6, 1.4, ROOF + .135, 3, .2)
    with h.sheet(m, stern=True) as s:
        for kind, a, w, v, much in (("soot", -.75, .4, .4, .7), ("drip", .6, .4, .45, .6), ("rustrun", .95, .1, .4, .6), ("drip", -.2, .5, .4, .5)):
            wear.stain(s, kind, a, z - .2 if kind != "soot" else .5, w, v, much, -.006)


def stains(m, h):
    """Rust from every bolt that carries something, no wider than the bolt; oil and bait on the deck."""
    for s, way in marks.both(h, m):
        for y, down, w, v in ((4.2, .1, .07, .6), (-5.2, .1, .08, .45), (4.9, .12, .06, .7), (-2.4, .2, .05, .4), (2.3, .14, .05, .5)):
            wear.stain(s, "rustrun", y * way + m.rnd(-.05, .05), h.rail(y)[1] - down, w, v, .7, -.006)
        for y in np.arange(-5.2, 5., 1.15):
            wear.stain(s, "drip", y * way + m.rnd(-.2, .2), h.rail(y)[1] - .24, m.rnd(.5, .9), m.rnd(.35, .6), .55, -.005)
    for kind, x, y, w, v, much in (("oil", .6, -.9, .8, .6, .7), ("blot", -.4, -1.3, 1., .8, .7), ("mud", .2, .5, 1.3, .8, .6), ("blot", 1.3, -2.2, .5, 1.2, .7)):
        wear.stain(m, kind, x, y, w, v, much, SOLE + (.014 if y > HOUSE[0] else .003), flat=True)
