"""One-off shapes: church, fuel station, hangars, docks, towers, and purple stand-ins for the
real landmarks that are waiting for their own models."""
import math

from kit_homes import across, base, cottage, house, shifted
from kit_town import bar, civic, flat_block, hotel, shop, work


def church(b, w, d, h, n):
    """A nave with a square tower in front. A wide one has the parish hall beside it."""
    if w > d * 1.15:
        nave = min(w * .5, d * .95)
        hall = w - nave
        shifted(b, (nave - w) / 2, 0, lambda k: church(k, nave, d, h, n))
        shifted(b, nave / 2, -d * .1, lambda k: work(k, hall - 1, d * .8, h * .5, 1))
        return
    wall, side = h * .42, w * .36
    base(b, w * .9, d, .4)
    b.box("wall", -side, -d / 2, .3, side, d / 2 - 3.5, wall)
    b.gable("roof", "wall", -side, -d / 2, side, d / 2 - 3.5, wall, wall + 3.6, "y")
    b.box("wall", -1.7, d / 2 - 3.6, .3, 1.7, d / 2 - .3, h * .66)
    top = h * .66
    for a, c in (((-1.9, d / 2 - 3.8), (1.9, d / 2 - 3.8)), ((1.9, d / 2 - 3.8), (1.9, d / 2 - .1)), ((1.9, d / 2 - .1), (-1.9, d / 2 - .1)), ((-1.9, d / 2 - .1), (-1.9, d / 2 - 3.8))):
        b.face("roof", (*a, top), (*c, top), (0, d / 2 - 1.95, h))
    b.pane(("y", d / 2 - .3, 1), 0, .3, 1.5, 2.6, glass="door")
    for sign in (1, -1):
        b.windows(("x", sign * side, sign), -d / 2 + 1, d / 2 - 4, 4, 1.4, .8, 2.4)


def gas(b, w, d, h, n):
    shift = d / 2 - 3
    b.box("concrete", -w / 2, -d / 2, -.4, w / 2, d / 2, .08)
    b.box("wall", -w / 3, -d / 2, .08, w / 3, -d / 2 + 6, 3.8, "flatroof")
    b.windows(("y", -d / 2 + 6, 1), -w / 3, w / 3, 4, .5, 2.2, 2.2)
    b.box("trim", -w / 3, 0, h - 1, w / 3, shift + 2, h - .2)
    b.box("sign", -w / 3 - .05, 0, h - .8, w / 3 + .05, shift + 2.05, h - .45)
    for x in (-w / 5, w / 5):
        b.box("metal", x - .15, shift / 2 + .8, 0, x + .15, shift / 2 + 1.1, h - 1)
        b.box("awning", x - .4, shift / 2 - .6, .1, x + .4, shift / 2, 1.7)


def fire(b, w, d, h, n):
    flat_block(b, w, d, h)
    bays = across(w - 5, 5.8, 2)
    for i in range(bays):
        b.pane(("y", d / 2, 1), -w / 2 + (w - 5) / bays * (i + .5) + .6, .1, 4.4, 4.6, glass="reddoor")
    b.pane(("y", d / 2, 1), w / 2 - 2, .1, 1, 2.2, glass="door")
    b.box("wall2", w / 2 - 4, -d / 2, h - 1, w / 2, -d / 2 + 4, h + 4, "flatroof")


def big_flat(b, w, d, h, n):
    """Supermarket, hospital or terminal: long, with bands of glass."""
    flat_block(b, w, d, h)
    floors = max(1, int(h // 4))
    for f in range(floors):
        z = f * (h - .8) / floors + 1
        count = max(4, round(w / 4.5))
        for sign in (1, -1):
            b.windows(("y", sign * d / 2, sign), -w / 2 + .5, w / 2 - .5, count, z, 3.2, 1.5)
            b.windows(("x", sign * w / 2, sign), -d / 2 + .5, d / 2 - .5, max(2, round(d / 5)), z, 3.0, 1.5)
    b.box("wall2", -4, d / 2, 0, 4, d / 2 + .5, 4.2)
    b.pane(("y", d / 2 + .5, 1), 0, .1, 4.5, 2.8)
    b.box("sign", -5, d / 2 + .02, h - 1.7, 5, d / 2 + .25, h - .5)


def hangar(b, w, d, h, n):
    """Barrel roof over an open front."""
    arcs = 10
    ring = [(-w / 2 * math.cos(math.pi * i / arcs), h * .45 + h * .55 * math.sin(math.pi * i / arcs)) for i in range(arcs + 1)]
    ring = [(-w / 2, -.4), *ring, (w / 2, -.4)]
    for (ax, az), (cx, cz) in zip(ring, ring[1:]):
        b.face("roof", (ax, -d / 2, az), (cx, -d / 2, cz), (cx, d / 2, cz), (ax, d / 2, az))
    b.face("cladding", *[(x, -d / 2 + .1, z) for x, z in ring])
    b.box("concrete", -w / 2, -d / 2, -.4, w / 2, d / 2, .06)
    for sign in (1, -1):
        lo, hi = sorted((sign * w / 2, sign * w * .36))
        b.box("cladding", lo, d / 2 - .3, 0, hi, d / 2 - .1, h * .45)


def tower(b, w, d, h, n):
    """A shaft with a glass cab on top. One that is wider than it is deep stands on a low building."""
    r = min(w, d) / 2
    if w > d * 1.5:
        flat_block(b, w, d, 4.4)
        b.windows(("y", d / 2, 1), -w / 2 + .5, w / 2 - .5, across(w, 3), 1.2, 1.4, 1.4)
    b.box("wall", -r * .55, -r * .55, -.4, r * .55, r * .55, h - 5)
    b.tube("glass", 0, 0, h - 5, h - 2, r * .75, r * .95)
    b.tube("trim", 0, 0, h - 2, h - 1.4, r, r)
    b.tube("metal", 0, 0, h - 1.4, h + 3, .12, .05, 5)


def planks(b, w, d, h, n):
    b.box("deck", -w / 2, -d / 2, .5, w / 2, d / 2, .72)
    count = max(2, round(d / 4.5))
    for i in range(count):
        y = -d / 2 + .4 + (d - .8) * i / (count - 1)
        for x in (-w / 2 + .12, w / 2 - .12):
            b.tube("wood", x, y, -4.5, 1.35, .14, sides=6)


def lifeguard(b, w, d, h, n):
    """A painted hut on stilts with a railed deck toward the sea and a ramp down the side."""
    deck, top, back = h * .3, h * .76, -d * .18
    for x in (-w * .36, w * .36):
        for y in (-d * .38, d * .38):
            b.box("wood", x - .1, y - .1, -.6, x + .1, y + .1, deck)
    b.box("deck", -w / 2, -d / 2, deck, w / 2, d / 2, deck + .15)
    b.box("awning", -w * .36, -d * .44, deck + .15, w * .36, d * .12, top)
    b.pane(("y", d * .12, 1), 0, deck + .7, w * .45, 1.2)
    b.hip("trim", -w * .4, -d * .47, w * .4, d * .3, top, h, .3)
    b.railing(-w / 2 + .1, d / 2 - .1, w / 2 - .1, d / 2 - .1, deck + .15)
    for x in (-w / 2 + .1, w / 2 - .1):
        b.railing(x, back, x, d / 2 - .1, deck + .15)


def small_block(b, w, d, h, n):
    b.box("wall", -w / 2, -d / 2, -.4, w / 2, d / 2, h * .75)
    b.gable("trim", "wall", -w / 2, -d / 2, w / 2, d / 2, h * .75, h, "y", .2)
    b.pane(("y", d / 2, 1), 0, .05, 1.1, 2.0, glass="door")


def landmark(b, w, d, h, model):
    """Purple massing in roughly the right shape until the real model arrives."""
    p = "landmark"
    if "light" in model:
        b.tube(p, 0, 0, -.5, h * .82, w * .48, w * .27, 16)
        b.tube(p, 0, 0, h * .82, h * .86, w * .4, w * .4, 16)
        b.tube("glass", 0, 0, h * .86, h * .96, w * .2, w * .2, 10)
        b.tube(p, 0, 0, h * .96, h * 1.03, w * .24, .1, 10)
    elif "fort" in model:
        fort(b, w, d, h)
    elif "saul" in model or "lady" in model:
        spires(b, w, d, h, twin="lady" in model)
    elif "lookout" in model:
        b.box(p, -w / 2, -d / 2, -.5, w / 2, d / 2, 7)
        b.box(p, w / 4 - 1.8, -1.8, 7, w / 4 + 1.8, 1.8, h)
    elif "point" in model:
        b.tube(p, 0, 0, -.3, h * .6, 1.3, 1.5, 14)
        b.tube(p, 0, 0, h * .6, h, 1.5, .3, 14)
    else:
        purple(b, next((draw for word, draw in SHAPES.items() if word in model), civic), w, d, h)


def purple(b, draw, w, d, h):
    """An ordinary building with its walls painted landmark purple."""
    draw(b, w, d, h, 1)
    swap = {"wall": "landmark", "wall2": "landmark", "awning": "landmark", "sign": "landmark2", "thatch": "landmark2", "roof": "landmark2"}
    b.paints = [swap.get(q, q) for q in b.paints]


def fort(b, w, d, h):
    t = min(w, d) * .16
    for x0, y0, x1, y1 in ((-w / 2, -d / 2, w / 2, -d / 2 + t), (-w / 2, d / 2 - t, -3, d / 2), (3, d / 2 - t, w / 2, d / 2),
                           (-w / 2, -d / 2, -w / 2 + t, d / 2), (w / 2 - t, -d / 2, w / 2, d / 2)):
        b.box("landmark", x0, y0, -.6, x1, y1, h * .7)
    if w == d:
        b.box("landmark", -8.5, -8.5, -.6, 8.5, 8.5, h)


def spires(b, w, d, h, twin):
    b.box("landmark", -w * .36, -d / 2, -.5, w * .36, d / 2 - 3, h * .45)
    b.gable("landmark", "landmark", -w * .36, -d / 2, w * .36, d / 2 - 3, h * .45, h * .68, "y")
    for x in ((-w * .3, w * .3) if twin else (w * .3,)):
        b.box("landmark", x - 2.2, d / 2 - 4.6, -.5, x + 2.2, d / 2 - .2, h * .7)
        b.tube("landmark", x, d / 2 - 2.4, h * .7, h, 2.6, .05, 8)


SHAPES = {"caracola": hotel, "marea": hotel, "joe": shop, "bank": shop, "stranded": shop, "instituto": shop, "armory": work, "cannery": work, "terry": bar,
          "parakeet": bar, "purgatory": bar, "oldish": cottage, "keeper": cottage, "writer": house, "birdman": house, "ish_house": house}
PLAIN = {"church": church, "chapel": church, "gas": gas, "fire": fire, "supermarket": big_flat, "hospital": big_flat, "hangar": hangar,
         "small_hangar": hangar, "heli_hangar": hangar, "tower": tower, "jetty": planks, "dock": planks, "finger": planks, "coastguard_jetty": planks,
         "lifeguard": lifeguard, "guardhouse": small_block, "mausoleum": small_block, "ticket_office": small_block, "boathouse": work, "boat_shop": work, "fish": work,
         "marina": civic, "marina_office": civic, "clubhouse": civic, "office": civic, "coastguard": civic}
