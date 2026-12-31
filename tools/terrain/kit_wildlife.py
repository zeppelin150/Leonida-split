"""Simple animals, nose toward +Y. Fish, birds and mammals are lofted from a few rings."""
import math


def loft(b, rows, paint, belly=None, sides=8):
    """A body through rings of (y, half width, half height, z)."""
    ring = [(math.cos(math.tau * i / sides), math.sin(math.tau * i / sides)) for i in range(sides)]
    for (y0, w0, h0, z0), (y1, w1, h1, z1) in zip(rows, rows[1:]):
        for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
            low = belly and az + cz < -.4
            b.face(belly if low else paint, (ax * w0, y0, z0 + az * h0), (cx * w0, y0, z0 + cz * h0), (cx * w1, y1, z1 + cz * h1), (ax * w1, y1, z1 + az * h1))


def leaf(b, paint, *points):
    b.face(paint, *points)


def fish(b, size, tall, paint, stripe, tail=1.0):
    """A side-flattened fish with fins and a forked tail."""
    s = size
    loft(b, [(-s * .42, s * .02, s * .05, 0), (-s * .2, s * .07, tall * .6, 0), (s * .1, s * .1, tall, 0), (s * .34, s * .07, tall * .62, 0), (s * .5, s * .01, s * .02, 0)], paint, "hull", 6)
    for k in (1, -1):
        leaf(b, stripe, (0, -s * .38, 0), (0, -s * .66, k * tall * 1.1 * tail), (0, -s * .54, 0))
    leaf(b, stripe, (0, s * .2, tall * .8), (0, -s * .22, tall * 1.45), (0, -s * .24, tall * .5))
    leaf(b, stripe, (0, 0, -tall * .8), (0, -s * .22, -tall * 1.3), (0, -s * .24, -tall * .5))
    for k in (1, -1):
        b.box("rubber", min(k * s * .06, k * s * .085), s * .32, tall * .12, max(k * s * .06, k * s * .085), s * .36, tall * .3)


FISH = {"yellowtail": (.45, .09, "hull", "yellowfish"), "grunt": (.34, .09, "yellowfish", "bluefish"), "damselfish": (.2, .07, "bluefish", "yellowfish"), "parrotfish": (.6, .15, "tealfish", "pinkfish"),
        "herring": (.22, .04, "metal", "metal"), "grouper": (1.7, .38, "wood", "dirty"), "barracuda": (1.3, .1, "metal", "tactical")}


def shark(b, size, paint, hammer=False):
    s = size
    loft(b, [(-s * .46, s * .012, s * .03, 0), (-s * .25, s * .045, s * .05, 0), (s * .08, s * .085, s * .085, 0), (s * .32, s * .07, s * .06, 0), (s * .48, s * .02, s * .015, 0)], paint, "hull", 8)
    leaf(b, paint, (0, s * .1, s * .07), (0, -s * .04, s * .21), (0, -s * .06, s * .06))
    leaf(b, paint, (0, -s * .42, 0), (0, -s * .6, s * .19), (0, -s * .46, s * .01))
    leaf(b, paint, (0, -s * .42, 0), (0, -s * .54, -s * .09), (0, -s * .46, 0))
    for k in (1, -1):
        leaf(b, paint, (k * s * .07, s * .16, -s * .02), (k * s * .27, -s * .02, -s * .06), (k * s * .07, s * .02, -s * .02))
    if hammer:
        b.box(paint, -s * .15, s * .43, -s * .015, s * .15, s * .49, s * .02)


def ray(b, size, paint, spots=False):
    s = size
    for k in (1, -1):
        for lift in (.05, -.03):
            leaf(b, paint if lift > 0 else "hull", (0, s * .45, 0), (k * s * .55, 0, 0), (0, -s * .35, 0), (0, 0, lift * s * 1.6))
    b.box(paint, -.02 * s, -s * 1.3, -.01, .02 * s, -s * .3, .02)
    for i in range(9 if spots else 0):
        x, y = (i % 3 - 1) * s * .16, (i // 3 - 1) * s * .13
        b.box("hull", x - .03 * s, y - .03 * s, s * .055, x + .03 * s, y + .03 * s, s * .075)


def turtle(b, size, shell, skin, flippers=True):
    s = size
    loft(b, [(-s * .5, s * .06, s * .02, 0), (-s * .3, s * .34, s * .14, .04), (s * .05, s * .42, s * .2, .06), (s * .32, s * .3, s * .13, .04), (s * .44, s * .08, s * .04, 0)], shell, "sack", 9)
    loft(b, [(s * .4, s * .07, s * .06, 0), (s * .56, s * .1, s * .08, .03), (s * .7, s * .03, s * .03, .02)], skin, None, 6)
    for k in (1, -1):
        reach = .5 if flippers else .18
        leaf(b, skin, (k * s * .3, s * .28, 0), (k * s * (.3 + reach), s * (.05 if flippers else .24), -.02), (k * s * (.24 + reach), -s * .08 if flippers else s * .12, -.02), (k * s * .34, s * .1, 0))
        leaf(b, skin, (k * s * .2, -s * .3, 0), (k * s * .36, -s * .55, -.02), (k * s * .12, -s * .42, 0))


def manatee(b, n):
    loft(b, [(-1.5, .34, .06, 0), (-1.15, .16, .12, 0), (-.7, .36, .34, 0), (.1, .56, .52, 0), (.75, .42, .42, 0), (1.15, .24, .26, .02), (1.42, .17, .17, -.04)], "manatee", None, 10)
    loft(b, [(-1.95, .3, .03, 0), (-1.7, .46, .05, 0), (-1.4, .3, .06, 0)], "manatee", None, 8)
    for k in (1, -1):
        leaf(b, "manatee", (k * .4, .72, -.2), (k * .78, .35, -.42), (k * .62, .25, -.42), (k * .42, .5, -.26))
        b.box("rubber", min(k * .14, k * .2), 1.2, .1, max(k * .14, k * .2), 1.25, .15)


def dolphin(b, n):
    loft(b, [(-1.15, .03, .05, 0), (-.7, .13, .16, 0), (0, .25, .28, 0), (.6, .2, .22, 0), (.95, .09, .1, -.02), (1.25, .035, .035, -.05)], "manatee", "hull", 9)
    leaf(b, "manatee", (0, .1, .26), (0, -.3, .58), (0, -.28, .22))
    for k in (1, -1):
        leaf(b, "manatee", (0, -1.05, 0), (k * .36, -1.4, 0), (0, -1.22, 0))
        leaf(b, "manatee", (k * .2, .45, -.1), (k * .5, .05, -.22), (k * .22, .2, -.1))


def sea_snake(b, n):
    """Banded black and yellow, drawn in a slow S."""
    parts = 16
    line = [(math.sin(i * .75) * .09, -.75 + i * 1.5 / parts) for i in range(parts + 1)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(line, line[1:])):
        r0, r1 = (.034 * min(1, .35 + k * .2, .5 + (parts - k) * .2) for k in (i, i + 1))
        for (ax, az), (cx, cz) in (((-1, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, -1), (-1, 0))):
            b.face("yellowfish" if i % 2 else "rubber", (x0 + ax * r0, y0, az * r0), (x0 + cx * r0, y0, cz * r0), (x1 + cx * r1, y1, cz * r1), (x1 + ax * r1, y1, az * r1))


def jellyfish(b, n):
    for z0, z1, r0, r1 in ((0, .08, .2, .17), (.08, .14, .17, .02)):
        b.tube("jelly", 0, 0, z0, z1, r0, r1, 9)
    for i in range(6):
        a = i * math.tau / 6
        leaf(b, "jelly", (math.cos(a) * .12, math.sin(a) * .12, 0), (math.cos(a) * .12 + .02, math.sin(a) * .12, 0), (math.cos(a) * .08, math.sin(a) * .08, -.5))


def lobster(b, n):
    loft(b, [(-.24, .05, .02, .03), (-.05, .05, .04, .05), (.12, .06, .05, .06), (.2, .03, .03, .06)], "rust", None, 6)
    for k in (1, -1):
        leaf(b, "rust", (k * .02, .2, .07), (k * .04, .2, .07), (k * .3, .55, .25))
        for i in range(4):
            leaf(b, "rust", (k * .05, .1 - i * .06, .05), (k * .05, .08 - i * .06, .05), (k * .2, .12 - i * .08, 0))


def lizard(b, size, paint, crest=True):
    """Sprawling legs, a long tail and, for iguanas, a crest and dewlap."""
    s = size
    loft(b, [(-s * .62, .005, .005, s * .03), (-s * .2, s * .03, s * .03, s * .05), (s * .02, s * .065, s * .05, s * .075), (s * .2, s * .045, s * .04, s * .09), (s * .28, s * .045, s * .035, s * .11), (s * .38, s * .012, s * .012, s * .105)], paint, None, 7)
    for k in (1, -1):
        for y in (s * .16, -s * .04):
            leaf(b, paint, (k * s * .04, y + .02 * s, s * .08), (k * s * .16, y + s * .05, s * .06), (k * s * .17, y + s * .09, 0), (k * s * .14, y + s * .04, 0), (k * s * .04, y - .02 * s, s * .06))
    if crest:
        for i in range(8):
            y = s * (.24 - i * .055)
            leaf(b, "leaf2", (0, y, s * .115), (0, y - s * .03, s * .165), (0, y - s * .045, s * .11))
        leaf(b, "leaf2", (0, s * .3, s * .08), (0, s * .24, s * .015), (0, s * .2, s * .07))


def beast(b, long, tall, body, paint, head, ears=.1, tail=.3, belly=None):
    """A four-legged animal: long and tall in metres, body is its half thickness."""
    z = tall - body
    loft(b, [(-long * .42, body * .5, body * .6, z), (-long * .25, body, body, z), (long * .15, body * .95, body, z), (long * .32, body * .6, body * .8, z + body * .3)], paint, belly, 7)
    loft(b, [(long * .3, body * .45, body * .5, z + body * .6), (long * .42, head * .55, head * .6, tall + head * .8), (long * .55, head * .5, head * .5, tall + head * .8), (long * .72, head * .2, head * .22, tall + head * .55)], paint, None, 6)
    for k in (1, -1):
        for y in (-long * .32, long * .2):
            b.box(paint, k * body * .6 - .025, y - .03, 0, k * body * .6 + .025, y + .03, z)
        leaf(b, paint, (k * head * .3, long * .44, tall + head * 1.2), (k * head * .8, long * .42, tall + head * 1.3 + ears), (k * head * .1, long * .42, tall + head * 1.3))
    leaf(b, paint, (0, -long * .4, z + body * .4), (.03, -long * .4 - tail, z + body * .2), (-.03, -long * .4 - tail, z))


def pig(b, n):
    """A swimming pig: solid, pale or spotted, with a snout and no manners."""
    skin = ("pinkfish", "sack", "hull")[n % 3]
    loft(b, [(-.62, .06, .08, .42), (-.48, .20, .22, .42), (-.1, .27, .27, .42), (.25, .25, .25, .43), (.48, .17, .18, .47), (.66, .10, .10, .43), (.74, .07, .07, .41)], skin, None, 8)
    b.box("coral1", -.06, .73, .35, .06, .77, .47)
    for k in (1, -1):
        leaf(b, skin, (k * .07, .50, .62), (k * .20, .52, .74), (k * .13, .42, .60))
        for y in (-.38, .30):
            b.box(skin, k * .15 - .05, y - .05, 0, k * .15 + .05, y + .05, .3)
        if n % 3:
            leaf(b, "rubber", (k * .272, .05, .48), (k * .272, -.12, .52), (k * .262, -.2, .40), (k * .272, -.02, .34))


def crocodile(b, n):
    loft(b, [(-1.9, .02, .05, .08), (-1.0, .14, .12, .12), (-.4, .28, .18, .2), (.4, .3, .19, .22), (.8, .2, .13, .22), (1.1, .16, .1, .2), (1.75, .06, .05, .14)], "tactical", "sack", 8)
    for i in range(12):
        y = -1.5 + i * .2
        for k in (.06, -.06):
            leaf(b, "tactical", (k, y, .3 + min(0, y + .6) * .1), (k, y - .08, .42 + min(0, y + .6) * .12), (k, y - .14, .3 + min(0, y + .6) * .1))
    for k in (1, -1):
        for y in (-.35, .55):
            leaf(b, "tactical", (k * .22, y + .12, .2), (k * .5, y + .2, 0), (k * .46, y - .02, 0), (k * .22, y - .1, .14))


def crab(b, n):
    loft(b, [(-.06, .07, .02, .07), (0, .11, .045, .08), (.07, .07, .02, .07)], "bluefish", None, 8)
    for k in (1, -1):
        leaf(b, "cone", (k * .08, .05, .07), (k * .2, .13, .09), (k * .12, .17, .08))
        for i in range(4):
            leaf(b, "cone", (k * .09, .03 - i * .03, .08), (k * .2, .05 - i * .05, .11), (k * .24, .05 - i * .06, 0))


def spread_wing(b, s, z, k, paint, wings):
    leaf(b, paint, (k * s * .1, s * .2, z + s * .06), (k * wings * .28, s * .24, z + s * .18), (k * wings * .28, -s * .04, z + s * .16), (k * s * .1, -s * .14, z + s * .04))
    leaf(b, "rubber", (k * wings * .28, s * .24, z + s * .18), (k * wings * .5, 0, z + s * .08), (k * wings * .28, -s * .04, z + s * .16))


def folded_wing(b, s, z, k, paint):
    leaf(b, "metal" if paint == "hull" else paint, (k * s * .165, s * .14, z + s * .08), (k * s * .15, -s * .5, z + s * .03), (k * s * .17, -s * .1, z - s * .06))


def bird(b, size, paint, neck=0.0, legs=0.0, beak="cone", wings=None):
    """Standing with folded wings, or with wings spread when a span is given."""
    s, z = size, legs + size * .32
    loft(b, [(-s * .52, .01, .01, z + s * .02), (-s * .25, s * .11, s * .1, z), (s * .05, s * .16, s * .15, z), (s * .26, s * .08, s * .09, z + s * .06)], paint, "hull" if not neck else None, 7)
    top = z + s * .2 + neck
    b.tube(paint, 0, s * .24, z, top, s * .06, s * .04, 6)
    loft(b, [(s * .18, s * .05, s * .06, top), (s * .3, s * .06, s * .06, top + .01), (s * .4, .008, .008, top)], paint, None, 6)
    leaf(b, beak, (-s * .025, s * .36, top + .01), (s * .025, s * .36, top + .01), (0, s * (.62 if neck or beak == "sack" else .5), top - s * .05))
    if legs:
        for k in (1, -1):
            b.box(beak if beak != "sack" else "rubber", k * s * .06 - .008, -.01, 0, k * s * .06 + .008, .01, z)
    for k in (1, -1):
        spread_wing(b, s, z, k, paint, wings) if wings else folded_wing(b, s, z, k, paint)


BIRDS = {"flamingo": (.72, "pinkfish", .55, .62, "rubber", 1.5), "parrot": (.42, "reddoor", 0, .04, "rubber", 1.0), "heron": (.75, "bluebird", .42, .55, "yellowfish", 1.9), "ibis": (.45, "hull", .16, .2, "cone", 1.0), "spoonbill": (.6, "pinkfish", .28, .32, "sack", 1.3), "gull": (.36, "hull", 0, .08, "cone", 1.05),
         "pelican": (.95, "wood", .2, .14, "sack", 2.2), "vulture": (.65, "rubber", 0, .1, "reddoor", 1.75), "frigatebird": (.7, "rubber", 0, .05, "metal", 2.3)}


def draw(b, kind, n, flying=False):
    if kind in FISH:
        fish(b, *FISH[kind])
    elif kind in BIRDS:
        size, paint, neck, legs, beak, span = BIRDS[kind]
        bird(b, size, paint, 0 if flying and kind not in ("heron", "ibis", "spoonbill") else neck, 0 if flying else legs, beak, span if flying else None)
    else:
        OTHERS[kind](b, n)


OTHERS = {
    "shark": lambda b, n: shark(b, 1.9, "metal"), "hammerhead": lambda b, n: shark(b, 3.6, "tactical", True), "stingray": lambda b, n: ray(b, 1.0, "sack"), "eagle_ray": lambda b, n: ray(b, 1.6, "tactical", True),
    "sea_turtle": lambda b, n: turtle(b, 1.0, "wood", "leaf"), "tortoise": lambda b, n: turtle(b, .34, "wood", "sack", False), "sea_snake": sea_snake, "jellyfish": jellyfish, "lobster": lobster, "dolphin": dolphin,
    "manatee": manatee, "iguana": lambda b, n: lizard(b, 1.25, ("leaf2", "leaf", "iguana")[n % 3]), "anole": lambda b, n: lizard(b, .2, "leaf2", False), "land_crab": crab, "crocodile": crocodile,
    "key_deer": lambda b, n: beast(b, 1.0, .62, .15, "sack", .11, .12, .16, "hull"), "raccoon": lambda b, n: beast(b, .55, .28, .1, "metal", .09, .05, .28), "cat": lambda b, n: beast(b, .42, .25, .06, ("cone", "rubber", "hull")[n % 3], .06, .05, .28),
    "pig": pig, "dog": lambda b, n: beast(b, .7, .5, .1, ("sack", "wood", "hull")[n % 3], .1, .06, .25)}
