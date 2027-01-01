"""The lobster boat of the Keys: a high flared bow, a small house forward, and traps wherever there is deck to stand them on.

Her after deck is at 1.0, where the man at the pot hauler stands (.9, -1.0).
"""
import math

from parts import birds, cloth, fittings, hulls, hulls_more, lamps, marine, marine_more, wear
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

from . import small_boats_gear as gear
from . import small_boats_marks as marks

DECK, HOUSE, ROOF = 1., (.46, 2.53), 3.02
BLUE, CORAL, CREAM = "#7ba3ad", "#bf5d45", "#e6dfc9"


def lobster(m):
    """Miss Coral. Repainted by her owner every other spring; her engine is older than he is."""
    h = hulls.hull(m, "lobster", paint=BLUE, bottom="#6b2f2a", stripe=CREAM, sheer=CREAM, trims=CORAL, age=.85, free=1.5, up=1.02, aft=.06, wall=(.5, .36), well=(DECK, 2.6), band=.2, deck_tint="#9a9c94", boot=(.12, .22, .2), fine_low=2.8, flare=.45, mid=.42)
    marks.taffrail(m, h, CORAL)
    hulls.scuppers(m, h, 5, .9)
    hulls_more.name(m, h, "MISS CORAL", "KEY LENTO", ink="#2b3c52", font="slab", high=.25, at=.235, drop=.62)
    marks.number(m, h, "LN 2280", -.6, "#2b3c52", "slab", .17, .66)
    cabin(m, h), cuddy(m, h), foredeck(m, h)
    hauler(m, h), stack(m), stern(m, h), stains(m, h)
    hulls_more.fenders(m, h, (-3.9, -2.3, 1.42), low=.6, r=.2, plain=False)
    hulls_more.sterngear(m, h)


def cabin(m, h):
    """The wheelhouse, its roof carried aft over the man who hauls; aerials, lamps, and what hangs on its walls."""
    y = sum(HOUSE) / 2
    marine.wheelhouse(m, 0, y, DECK, 2.36, HOUSE[1] - HOUSE[0], ROOF - DECK, .22, CREAM, CORAL, "#dcd8cb", aft=1.1)
    box(m, "paint", (-1.1, HOUSE[0] + .05, DECK - .01), (1.1, HOUSE[1] - .05, DECK + .02), .004, tint="#8b7a62")
    top = ROOF + .13
    marine.mast(m, 0, 1.35, top - .03, 1.85, .035, .8, [(1.05, -.4, top), (-1.05, -.4, top)], "#d9d6ca")
    marine.whip(m, -.95, .2, top, 2.5, 5), marine.whip(m, .98, .9, top, 2.0, -6), marine.radar(m, .45, 1.95, top, .9)
    marine.dome(m, -.5, 1.9, top, .2), marine.light(m, 1.17, 1.6, top - .02, "green"), marine.light(m, -1.17, 1.6, top - .02, "red")
    lamps.floodlight(m, 0, -.62, ROOF - .02, .22, 40, 0)
    for x, tint in ((-.7, "orange"), (-.35, "#d9a441")):
        gear.buoy(m, x, .55 + .2 * (x < -.5), top + .09, tint)
    marks.coil(m, .55, .35, top + .01, .24, 4)
    with m.along((1.18, HOUSE[0]), (1.18, HOUSE[1]), DECK):
        marine.lifebuoy(m, 1.45, .48, -.02, .27, plain=True)
    with m.along((-1.18, HOUSE[1]), (-1.18, HOUSE[0]), DECK):
        fittings.conduit(m, ((1.9, 0, 1.95), (1.9, 0, .2)), .018, straps=.7)
        marine_more.hank(m, .5, .86, -.03, .5, 4, .014, "#d9a441")
    for x, kind, tint in ((-.72, "trousers", "#dd9a2e"), (-.35, "shirt", "#c9b489")):
        with m.at(x, -.56, ROOF - .14):
            cloth.garment(m, kind, tint=tint)
    exhaust(m, -1.0, .2)
    inside(m)


def inside(m):
    """What a man keeps within reach of her wheel: a stool, the radio over the glass, a thermos, charts, a gaff along the roof, one lamp."""
    with m.at(.42, .95, DECK + .02):
        lathe(m, "steel", [(.2, 0), (.2, .02), (.035, .04), (.035, .62), (.1, .64)], seg=9, tint="silver"), lathe(m, "canvas", [(0, .64), (.19, .64), (.2, .68), (.18, .74), (0, .75)], seg=12, limit=50, tint=CORAL)
    box(m, "plastic", (-.1, 2.08, ROOF - .26), (.3, 2.28, ROOF - .1), .01, tint="charcoal"), tube(m, "rubber", [(-.05, 2.08, ROOF - .2), (-.12, 2.0, ROOF - .45), (-.2, 2.05, ROOF - .3)], .008, 4)
    box(m, "paint", (-.95, 1.75, DECK + .02), (-.35, 2.28, DECK + .78), .01, tint="#8d9a8c"), box(m, "canvas", (-.9, 1.8, DECK + .78), (-.45, 2.2, DECK + .79), 0, tint="cream")
    lathe(m, "gloss", [(0, 0), (.045, 0), (.045, .2), (.035, .23), (.035, .28), (0, .29)], -.42, 1.84, DECK + .78, 9, limit=50, tint="#3f7560")
    rod(m, "bare", (.9, .55, ROOF - .07), (.9, 2.2, ROOF - .12), .014, 5), rod(m, "zinc", (.9, 2.2, ROOF - .12), (.95, 2.3, ROOF - .2), .007, 4)
    with m.at(-.3, 1.2, ROOF - .005, tip=90):
        lamps.bulkhead(m, 0, 0, 0, .09, plain=True, cage=False, back="white")



def exhaust(m, x, y):
    """Her engine breathes out through the roof and has painted it black."""
    lathe(m, "rust", [(.06, 1.0), (.06, 3.55), (.075, 3.56), (.075, 3.6), (.055, 3.6), (.05, 3.3), (0, 3.3)], x, y, 0, 9, limit=60)
    lathe(m, "zinc", [(.1, 2.6), (.1, 3.25), (.085, 3.25), (.085, 2.6), (.1, 2.6)], x, y, 0, 9)
    wear.stain(m, "soot", x + .2, y - .1, 1., .9, .9, ROOF + .125, flat=True)


def cuddy(m, h):
    """The low cabin under her foredeck: two bunks and a stove, with ports in its sides and a hatch in its roof."""
    z = h.deck(2.7) - .06
    q = hulls.room(h, 2.56, 4.35, gap=.34, steps=3)
    top = marine.house(m, q, z, .48, .07, {}, CREAM, "paint", soft=.16)
    marine.roof(m, top, z + .48, .05, thick=.05, crown=.07, tint="#dcd8cb", edge=CORAL, stuff="paint", age=.9)
    marine.hatch(m, 0, 3.3, z + .58, .6, .6, .08, CREAM, glass=True)
    for s in (-1, 1):
        for y in (2.95, 3.5):
            a, b = (hulls.room(h, 2.56, 4.35, gap=.34, steps=3)[k] for k in (1, 2))
            x = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) - .03
            with m.along((x, y - s), (x, y + s)) if s > 0 else m.along((-x, y + 1), (-x, y - 1)):
                marine.porthole(m, 1, z + .25, .1, y=-.005)


def foredeck(m, h):
    """Anchor on its roller, chain, a samson post with turns of rope, cleats, and a rail of pipe at the stem."""
    y = h.net[-1, -1, 1]
    z, top = h.deck(5.), h.net[-1, -1, 2] + h.cap[1] * h.by
    box(m, "paint", (-.13, y - .36, top - .01), (.13, y - .03, top + .014), .004, tint=CORAL)
    box(m, "steel", (-.09, y - .5, top + .014), (.09, y + .18, top + .06), .01, tint="silver")
    with m.at(0, y - .42, top + .11, tip=86):                                                     # drawn up home: ring aft, flukes out over the stem
        marine_more.anchor(m, 0, 0, 0, .8)
    marine_more.chain(m, [(0, y - .42, top + .1), (0, y - .56, top + .05), (0, 4.75, z + .36), (.03, 4.6, z + .05)], .06)
    beam(m, "bare", (0, 4.55, z - .2), (0, 4.55, z + .46), .13, .13, bevel=.02, tint="tan"), rod(m, "iron", (-.17, 4.55, z + .33), (.17, 4.55, z + .33), .018, 6, tint="charcoal")
    marks.coil(m, -.42, 4.52, z + .01, .17, 4, thick=.014)
    for s in (-1, 1):
        for v in (3.9, -4.9):
            x, up = h.rail(v)
            marine.cleat(m, s * (x - .03), v, up + .045, .28, 90 - 14 * s * (v > 0), "silver")
    way = hulls.loop(h, -.05, .05)
    bow = way[(way[:, 1] > 3.3)]
    marine.railing(m, bow, .42, 0, 1., .014, tint="silver")


def hauler(m, h):
    """The pot hauler: a davit with a block over her side, the wheel that grips the rope, and its levers."""
    x, z = h.rail(-.9)
    marine_more.davit(m, x - .06, -.42, z + .04, 1.2, .55, .045, CORAL, fall=.75)
    with m.at(x - .1, -.95, z + .04):
        box(m, "steel", (-.14, -.14, 0), (.12, .14, .05), .01, tint="charcoal"), rod(m, "steel", (-.02, 0, .05), (-.02, 0, .34), .06, 8, tint=CORAL)
        with m.at(-.02, 0, .42, lean=90):
            lathe(m, "chrome", [(0, -.02), (.19, -.02), (.2, .0), (.09, .035), (.09, .05), (.2, .085), (.19, .105), (0, .105)], seg=16, tint="silver")
        rod(m, "steel", (-.1, .1, .05), (-.16, .13, .5), .011, 5, tint="red"), lathe(m, "plastic", [(0, -.02), (.025, 0), (0, .025)], -.16, .13, .5, 7, tint="black")
        with m.at(.085, 0, .42, lean=90):
            lathe(m, "iron", [(.05, 0), (.045, .03), (0, .035)], seg=8, tint="charcoal")
            for k in range(6):
                lathe(m, "iron", [(.016, .0), (.016, .014), (0, .014)], .13 * math.cos(k * 1.047), .13 * math.sin(k * 1.047), 0, 6, tint="charcoal")
    tube(m, "rubber", [(x - .2, -.9, z + .1), (x - .3, -.7, DECK + .25), (x - .42, -.2, DECK + .03), (x - .6, .5, DECK + .02)], .018, 5)
    gear.barrel(m, 1.14, -.1, DECK, "#3f6f9c", "#8a6a5a")
    marks.coil(m, .25, -.55, DECK, .2, 4, "#5f9a78", .014)
    bench(m)
    with h.sheet(m) as s:                                             # every pot has been dragged up here
        wear.patches(s, "chips", -1.35, .1, .5, 1.5, .62, -.004)
        wear.stain(s, "drip", -.65, 1.45, 1.1, 1.3, .9, -.006)


def bench(m):
    """A cull table to port: the ruler, the gloves, a tote of short ones going back."""
    for y in (-1.15, -.2):
        for x in (-1.58, -1.12):
            beam(m, "steel", (x, y, DECK), (x, y, DECK + .78), .045, .045, bevel=0, tint="silver")
    box(m, "paint", (-1.64, -1.3, DECK + .78), (-1.05, -.05, DECK + .82), .008, tint="#c9c6b8"), box(m, "paint", (-1.64, -1.3, DECK + .82), (-1.61, -.05, DECK + .9), .005, tint=CORAL)
    marine_more.fishbox(m, -1.34, -.95, DECK + .82, .5, .36, .2, 90, "#d9a441")
    marine_more.fishbox(m, -1.34, -.65, DECK + .01, .8, .46, .3, 88, "#3f6f9c")
    for x, y, t in ((-1.3, -.4, 20), (-1.42, -.28, 75)):
        with m.at(x, y, DECK + .825, turn=t):
            box(m, "rubber", (-.05, -.1, 0), (.05, .05, .025), .01, tint="#d87a34"), box(m, "rubber", (.05, -.06, 0), (.085, .01, .02), .008, tint="#d87a34")
            for k in range(4):
                box(m, "rubber", (-.048 + k * .025, .04, 0), (-.028 + k * .025, .13 - .01 * abs(k - 1.5), .02), .006, tint="#d87a34")


HEAPS = ((2, 3, 3, 2), (3, 3, 2, 1), (1, 2, 2, 1))                                        # how many traps stand on each other: port to starboard, each from aft forward


def stack(m):
    """Traps four rows deep and up to three high, so that she looks loaded from any side, with lines and floats on top."""
    kits = [Model("trap", k) for k in range(3)]
    for kit, tint in zip(kits, (None, "silver", "sand")):
        marine_more.trap(kit, plain=True, tint=tint)
    for i, heap in enumerate(HEAPS):
        for j, high in enumerate(heap):
            x, y = -.88 + .84 * i, -4.5 + .645 * j
            for c in range(high):
                m.place(m.pick(kits), [(x + m.rnd(-.03, .03), y + m.rnd(-.02, .02), DECK + c * .445, m.rnd(-4, 4) + 180 * m.chance(.5), 1.)])
            for _ in range((0, 2, 1, 2)[(i + j) % 4]):
                gear.buoy(m, x + m.rnd(-.22, .22), y + m.rnd(-.14, .14), DECK + high * .445 + .085, m.pick(("orange", "white", "#d9a441")))
    gear.trap_line(m, [(-1.25, -3.85, DECK + 1.36), (-.9, -3.5, DECK + 1.37), (-.1, -3.9, DECK + 1.36)])
    marks.net_heap(m, .5, 1.15, -3.55, -2.95, DECK + .88, .22, "#4b7a86", n=2, ropes=2, rows=(7, 7))


def stern(m, h):
    """Behind the traps: the lazarette hatch, a hose, a scrubbing brush, cleats and a pelican who waits for bait."""
    marine.hatch(m, 0, -5.15, DECK, .7, .5, .07, "#c9c6b8", stuff="steel")
    marks.coil(m, 1.05, -5.1, DECK, .22, 4, "#5f9a78", .014)
    x, z = h.rail(-5.2)
    birds.pelican(m, -x + .08, -5.0, z + .05, 250)
    birds.gull(m, .5, 1.1, ROOF + .15, 150)
    marks.splat(m, -x + .3, -5.0, DECK + .008, .4, .5), marks.splat(m, -x + .5, -4.85, DECK + .008, .2, .3)
    gear.whitewash(m, .5, .85, ROOF + .14, 3, .25)
    with h.sheet(m, stern=True) as s:
        for kind, a, w, v, much in (("soot", -.75, .5, .7, .9), ("drip", .6, .5, .8, .8), ("rustrun", .95, .2, .8, .8), ("drip", -.2, .7, .6, .6)):
            wear.stain(s, kind, a, 1.35 if kind != "soot" else .8, w, v, much, -.006)


def stains(m, h):
    """Rust from every bolt that carries something, oil and bait on the deck."""
    for s, way in marks.both(h, m):
        for y, z, w, v in ((3.9, 2.1, .18, .9), (-4.9, 1.45, .2, .8), (4.7, 2.3, .16, 1.1), (-2.6, 1.2, .14, .7), (2.1, 1.5, .12, .8)):
            wear.stain(s, "rustrun", y * way + m.rnd(-.05, .05), z, w, v, .75, -.006)
        for y in (-5., -3.4, -1.8, -.2, 1.4, 3., 4.5):
            wear.stain(s, "drip", y * way, h.rail(y)[1] - .28, 1.7, .95, .85, -.005)
            wear.stain(s, "rustrun", y * way + m.rnd(-.7, .7), h.rail(y)[1] - m.rnd(.28, .5), m.rnd(.1, .2), m.rnd(.5, .9), .85, -.008)
        wear.patches(s, "chips", *sorted((-5.4 * way, 4.2 * way)), .25, 1.1, .35, -.004, low=.5)
    for kind, x, y, w, v, much in (("oil", .6, -.7, 1.1, .8, .8), ("blot", -.4, -1.1, 1.3, 1., .9), ("mud", .2, .1, 1.5, .9, .7), ("blot", 1.3, -2.6, .6, 1.8, .9), ("moss", -1.45, -3.5, .5, 2.8, .8), ("moss", 1.5, -4.2, .4, 1.7, .9)):
        wear.stain(m, kind, x, y, w, v, much, DECK + .024 if y > HOUSE[0] else DECK + .003, flat=True)
