"""Vessels that come and go: cargo ships, the salvage barge, and what the smugglers use. Bow toward +Y."""
import math

from kit_ships import block, hull
from kit_tapia import limb

BOXES = [(.55, .12, .08), (.08, .22, .42), (.10, .36, .24), (.70, .38, .06), (.45, .46, .44), (.62, .58, .50), (.24, .10, .30), (.72, .70, .66)]
SEABLUE, RUSTY, HATCH, FUNNEL = (.09, .16, .20), (.42, .14, .07), (.20, .34, .26), (.80, .30, .05)
WRAP, TAPE = (.86, .86, .80), (.34, .26, .12)


def stacks(b, w, y0, y1, deck, tiers, seed):
    """Containers in bays across the deck, uneven on top."""
    rows, long = max(3, int((w - 2) / 2.5)), 12.4
    bays = int((y1 - y0) / (long + 1.2))
    for bay in range(bays):
        y = y0 + bay * (long + 1.2)
        for row in range(rows):
            high = max(1, tiers - (seed * 7 + bay * 5 + row * 3) % 3 - (1 if row in (0, rows - 1) and bay % 2 else 0))
            x = -rows * 1.25 + row * 2.5
            for t in range(high):
                b.box(BOXES[(bay * 3 + row * 5 + t * 7 + seed) % 8], x + .03, y, deck + t * 2.6, x + 2.47, y + long, deck + t * 2.6 + 2.55)


def island(b, w, y0, y1, deck, floors, wings=True):
    """The house: cabins in floors, with a bridge as wide as the ship on top."""
    for f in range(floors):
        block(b, w * .82, y0, y1, deck + f * 3.0, deck + f * 3.0 + 2.95)
    top = deck + floors * 3.0
    b.box("hull", -w / 2 if wings else -w * .41, y1 - 5.5, top, w / 2 if wings else w * .41, y1 + .6, top + 3.0)
    b.box("glass", -w / 2 + .3 if wings else -w * .4, y1 + .6, top + 1.1, w / 2 - .3 if wings else w * .4, y1 + .68, top + 2.3)
    b.box("cone", -1.6, y1 - 4, top + 3.0, 1.6, y1 - 1, top + 3.5)
    b.tube("metal", 0, y1 - 2.5, top + 3.5, top + 11, .3, .12, 6)
    b.box("metal", -2.2, y1 - 2.6, top + 7, 2.2, y1 - 2.4, top + 7.25)
    for s in (1, -1):
        b.box("cone", *sorted((s * w * .42, s * w * .5))[:1], y0 + 1, deck + 4, sorted((s * w * .42, s * w * .5))[1], y0 + 7, deck + 6.4)


def funnel(b, w, y, deck, high, paint=FUNNEL):
    b.box("hull", -w * .3, y - 5, deck, w * .3, y + 5, deck + high * .55)
    b.box(paint, -2.6, y - 3.4, deck + high * .55, 2.6, y + 2.4, deck + high, "rubber")
    for x in (-1.2, 1.2):
        b.tube("rubber", x, y - .5, deck + high, deck + high + 2, .5, .5, 8)


def container_aft(b, w, d, h, n):
    """A big box ship with everything at the stern."""
    deck = 9.5
    hull(b, w, d, -4, deck, SEABLUE, "hull", .92, 2.2)
    b.box(RUSTY, -w * .36, -d / 2 + 2, -4.1, w * .36, d * .3, -.2)
    house = -d / 2 + 24
    island(b, w, house, house + 13, deck, 8)
    funnel(b, w, -d / 2 + 13, deck, 27)
    stacks(b, w, house + 16, d * .37, deck + .6, 6, n)
    foredeck(b, w, d, deck)


def container_fwd(b, w, d, h, n):
    """The newer kind: bridge a third of the way back from the bow, engines and funnel near the stern."""
    deck = 10.5
    hull(b, w, d, -4.5, deck, (.13, .13, .15), "cone", .94, 2.2)
    b.box(RUSTY, -w * .36, -d / 2 + 2, -4.6, w * .36, d * .3, -.2)
    house = d * .16
    island(b, w, house, house + 12, deck, 11)
    funnel(b, w, -d * .26, deck, 30, SEABLUE)
    stacks(b, w, -d / 2 + 5, -d * .26 - 7, deck + .6, 6, n + 1)
    stacks(b, w, -d * .26 + 7, house - 2, deck + .6, 7, n + 2)
    stacks(b, w, house + 15, d * .39, deck + .6, 5, n + 3)
    foredeck(b, w, d, deck)


def feeder_fwd(b, w, d, h, n):
    """A small box ship steered from right up in the bow, with a clear deck behind."""
    deck = 5.5
    hull(b, w, d, -3, deck, (.32, .07, .05), "hull", .94, 2.6)
    house = d * .29
    island(b, w * .92, house, house + 10, deck, 5, False)
    funnel(b, w, -d / 2 + 9, deck, 13, SEABLUE)
    stacks(b, w, -d / 2 + 17, house - 2, deck + .4, 4, n + 4)


def foredeck(b, w, d, deck):
    b.tube("metal", 0, d * .43, deck + 2, deck + 13, .35, .15, 6)
    for s in (1, -1):
        b.tube("rust", s * w * .12, d * .42, deck + 1.5, deck + 3, .9, .9, 8)


def cargo_m(b, w, d, h, n):
    """A general cargo ship: hatches, three deck cranes, house aft."""
    deck = 6.5
    hull(b, w, d, -3.5, deck, (.07, .16, .12), "hull", .92, 2.0)
    house = -d / 2 + 14
    island(b, w, house, house + 11, deck, 5)
    funnel(b, w, -d / 2 + 8, deck, 17)
    for k in range(4):
        y = house + 16 + k * (d * .62 / 4)
        b.box(HATCH, -w * .32, y, deck, w * .32, y + d * .62 / 4 - 5, deck + 1.7)
        if k < 3:
            deck_crane(b, 0, y + d * .62 / 4 - 2.5, deck, 12, 17, (n + k) % 2 * .35 - .2)
    foredeck(b, w, d, deck)


def deck_crane(b, x, y, z, tall, reach, turn):
    b.tube("yellowfish", x, y, z, z + tall, 1.2, 1.0, 8)
    b.box("yellowfish", x - 1.6, y - 1.6, z + tall, x + 1.6, y + 1.6, z + tall + 2.6)
    tip = (x + math.sin(turn) * reach, y + math.cos(turn) * reach, z + tall + 4)
    limb(b, "yellowfish", (x, y, z + tall + 1), tip, .5, .25, 4)
    limb(b, "rubber", (x, y, z + tall + 6), tip, .06, .06, 3)
    b.box("yellowfish", x - .2, y - .2, z + tall + 2.6, x + .2, y + .2, z + tall + 6)


def coaster(b, w, d, h, n):
    """The little one: one long hatch, a crane amidships and a tired white house at the back."""
    deck = 3.2
    hull(b, w, d, -2, deck, ((.08, .12, .30), (.26, .26, .24), (.40, .09, .06))[n % 3], "hull", .9, 2.0)
    island(b, w * .9, -d / 2 + 4, -d / 2 + 12, deck, 2, False)
    b.tube(FUNNEL, 0, -d / 2 + 4.5, deck + 6, deck + 11, .9, .8, 8)
    b.box(HATCH, -w * .3, -d / 2 + 15, deck, w * .3, d * .3, deck + 1.3)
    deck_crane(b, 0, d * .02, deck + 1.3, 6, 11, .2)
    for k in range(4 if n % 2 else 0):
        b.box(BOXES[(n + k * 3) % 8], -w * .28, -d / 2 + 17 + k * 6.6, deck + 1.3, w * .28, -d / 2 + 23 + k * 6.6, deck + 3.8)


def salvage_barge(b, w, d, h, n):
    """The flat-bottomed boat that carries the floating signs, with a crane where the sign goes."""
    b.box("metal", -w / 2, -d / 2, -.7, w / 2, d / 2 - 1.6, 1.0, "deck")
    b.face("metal", (-w / 2, d / 2 - 1.6, 1.0), (w / 2, d / 2 - 1.6, 1.0), (w / 2, d / 2, .5), (-w / 2, d / 2, .5))
    b.face("metal", (-w / 2, d / 2 - 1.6, -.7), (w / 2, d / 2 - 1.6, -.7), (w / 2, d / 2, .5), (-w / 2, d / 2, .5))
    b.box("hull", -1.9, -d / 2 + 1.2, 1.0, 1.9, -d / 2 + 4.8, 3.6)
    b.box("glass", -1.93, -d / 2 + 1.5, 2.2, 1.93, -d / 2 + 4.84, 3.1)
    b.box("cone", -.8, -d / 2 + 2, 3.6, .8, -d / 2 + 3, 3.9)
    for x in (-1.6, 1.6):
        b.box("rubber", x - .3, -d / 2 - .6, -.3, x + .3, -d / 2, 1.7)
    deck_crane(b, 0, 1.5, 1.0, 3.2, 9.5, 0)
    for s in (1, -1):
        for k in range(5):
            b.tube("rubber", s * w / 2, -d / 2 + 2 + k * (d - 5) / 4, .1, .8, .32, .32, 8)
    b.box("skirt", -3, d * .2, 1.0, -1.6, d * .36, 1.5)
    b.box("rust", 1.6, d * .16, 1.0, 2.8, d * .3, 1.8)


def lobster_boat(b, w, d, h, n):
    """An inshore boat: high bow, wheelhouse forward, traps stacked on a long open deck."""
    hull(b, w, d, -.6, 1.0, ("hull", (.10, .30, .32), (.62, .60, .22))[n % 3], "mailblue", sheer=1.1)
    block(b, w * .62, d * .04, d * .22, 1.0, 3.0)
    b.box("hull", -w * .36, -d * .06, 3.0, w * .36, d * .25, 3.15)
    b.tube("metal", 0, d * .12, 3.1, h, .05, .03, 5)
    for i in range(3):
        for j in range(3):
            for k in range(2 + (i + j + n) % 2):
                x, y, z = -w * .36 + i * .95, -d * .44 + j * 1.2, 1.0 + k * .4
                b.box(("wood", "yellowfish", "metal")[(i + j + k) % 3], x, y, z, x + .85, y + 1.1, z + .36)
    b.tube("cone", w * .3, -d * .02, 1.0, 1.5, .24, .24, 7)


# ---- smugglers ----

def bales(b, x0, y0, z, across, along, high, seed=0):
    """Wrapped bales in rows."""
    for i in range(across):
        for j in range(along):
            for k in range(high if (i + j + seed) % 4 else max(1, high - 1)):
                x, y, up = x0 + i * .62, y0 + j * .84, z + k * .42
                b.box(WRAP if (i + j + k + seed) % 3 else (.10, .10, .11), x, y, up, x + .58, y + .8, up + .4)
                b.box(TAPE, x + .24, y - .005, up - .005, x + .34, y + .805, up + .405)


def narco_boat(b, w, d, h, n):
    """An open race boat with four engines, fuel drums and as many bales as will fit."""
    from kit_base import gofast
    start = len(b.paints)
    gofast(b, w, d, h, n)
    b.paints[start:] = [{"hull": (.20, .24, .27), "tactical": (.12, .15, .18)}.get(p, p) for p in b.paints[start:]]
    bales(b, -.9, d * .02, .78, 3, 4, 2, n)
    for x in (-.62, 0, .62):
        b.tube("mailblue", x, -d * .36, .75, 1.65, .28, .28, 8)
    b.box("door", -1.15, -d / 2 - .6, -.2, -.8, -d / 2, 1.25)
    b.box("door", .8, -d / 2 - .6, -.2, 1.15, -d / 2, 1.25)


SUB, SUBDARK = (.20, .27, .31), (.12, .17, .20)


def narco_sub(b, w, d, h, n):
    """A homemade semi-submersible: a long low fibreglass hull awash to its deck, a tiny cockpit and pipes for air."""
    from kit_wildlife import loft
    rows = [(-d / 2, .2, .5, -.5), (-d * .42, w * .34, .62, -.55), (-d * .2, w / 2, .8, -.6), (d * .15, w / 2, .8, -.6), (d * .36, w * .36, .62, -.45), (d / 2, .12, .3, -.1)]
    ring = [(math.cos(a), math.sin(a)) for a in (k * math.tau / 10 for k in range(10))]
    for (y0, r0, t0, z0), (y1, r1, t1, z1) in zip(rows, rows[1:]):
        for (ca, sa), (cb, sb) in zip(ring, ring[1:] + ring[:1]):
            b.face(SUB if sa + sb > 0 else SUBDARK, (ca * r0, y0, z0 + sa * t0), (cb * r0, y0, z0 + sb * t0), (cb * r1, y1, z1 + sb * t1), (ca * r1, y1, z1 + sa * t1))
    b.box(SUB, -.55, -d * .22, .1, .55, -d * .08, .95)
    b.box("glass", -.5, -d * .08, .5, .5, -d * .075, .82)
    b.box("glass", -.57, -d * .2, .5, .57, -d * .1, .8)
    for x, y, top in ((-.3, -d * .26, 1.5), (.3, -d * .26, 1.5), (0, -d * .34, 1.1)):
        b.tube("rubber", x, y, .1, top, .07, .07, 6)
        b.box("rubber", x - .07, y - .3, top - .1, x + .07, y + .07, top + .04)
    b.box("metal", -.6, d * .02, .15, .6, d * .1, .26)
    assert loft


def wreck_narco_sub(b, w, d, h, n):
    """One that didn't make it: rolled on its side, split forward of the cockpit, its load all over the sand."""
    from kit_ships import growth, lean
    start = len(b.verts)
    narco_sub(b, w, d * .98, h, n)
    b.paints = [{SUB: (.17, .22, .20), SUBDARK: (.10, .13, .13)}.get(p, p) for p in b.paints]
    lean(b, start, .42, .55, -.05)
    half = len(b.verts)
    limb(b, SUBDARK, (.4, d * .2, .3), (1.5, d * .34, .3), .9, .7, 8)
    b.verts[half:] = [(x + .6, y + .4, z) for x, y, z in b.verts[half:]]
    bales(b, 1.4, 1.2, 0, 2, 3, 1, 1)
    bales(b, -2.8, 3.6, -.1, 2, 2, 1, 2)
    bales(b, 2.6, -2.4, 0, 1, 2, 1, 3)
    growth(b, [(-.6, -4, 1.0), (.8, 2, .9), (-1.2, 5, .1), (1.9, -5, 0)], n)


def bale(b, w, d, h, n):
    """One bale on its own, afloat or on a dock."""
    bales(b, -.29, -.4, -.2, 1, 1, 1, n)


def liferaft(b, w, d, h, n):
    """A round orange raft with a tent over half of it."""
    for a in range(10):
        p, q = a * math.tau / 10, (a + 1) * math.tau / 10
        limb(b, "cone", (math.cos(p) * w / 2, math.sin(p) * w / 2, .1), (math.cos(q) * w / 2, math.sin(q) * w / 2, .1), .28, .28, 6)
    b.face("rubber", *[(math.cos(a * math.tau / 10) * w / 2, math.sin(a * math.tau / 10) * w / 2, .08) for a in range(10)])
    for a in range(5):
        p, q = a * math.tau / 10, (a + 1) * math.tau / 10
        b.face("cone", (math.cos(p) * w / 2, math.sin(p) * w / 2, .3), (math.cos(q) * w / 2, math.sin(q) * w / 2, .3), (0, .1, 1.45))


def slide(b, w, d, h, n):
    """A yellow escape slide floating flat as a raft."""
    b.box("yellowfish", -w / 2, -d / 2, -.05, w / 2, d / 2, .18)
    for s in (1, -1):
        limb(b, "yellowfish", (s * w / 2, -d / 2, .2), (s * w / 2, d / 2, .2), .26, .26, 6)
