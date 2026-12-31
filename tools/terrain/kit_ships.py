"""Ships: bow toward +Y, waterline at zero. Wrecks lie on the seabed, listing and broken."""
import math
import random

from kit_airport import fin, fuselage


def hull(b, w, d, keel, deck, paint, stripe=None, stern=.9, sheer=1.0):
    """A ship's hull: straight sides, a raked bow and a square stern."""
    half = w / 2
    plan = [(-d / 2, stern), (-d * .3, 1), (d * .22, 1), (d * .36, .72), (d * .45, .36), (d / 2, .03)]
    for (y0, k0), (y1, k1) in zip(plan, plan[1:]):
        lift0, lift1 = (sheer * max(0, y / d - .2) * 2 for y in (y0, y1))
        for s in (1, -1):
            a0, a1 = s * half * k0, s * half * k1
            b.face(paint, (a0 * .72, y0, keel), (a1 * .6, y1 * .97, keel), (a1, y1, deck + lift1), (a0, y0, deck + lift0))
            if stripe:
                b.face(stripe, (a0 * 1.004, y0, deck + lift0 - .5), (a1 * 1.004, y1, deck + lift1 - .5), (a1 * 1.004, y1, deck + lift1 - .05), (a0 * 1.004, y0, deck + lift0 - .05))
        b.face("deck", (-half * k0, y0, deck + lift0), (half * k0, y0, deck + lift0), (half * k1, y1, deck + lift1), (-half * k1, y1, deck + lift1))
        b.face(paint, (-half * k0 * .72, y0, keel), (half * k0 * .72, y0, keel), (half * k1 * .6, y1 * .97, keel), (-half * k1 * .6, y1 * .97, keel))
    b.face(paint, (-half * stern * .72, -d / 2, keel), (half * stern * .72, -d / 2, keel), (half * stern, -d / 2, deck), (-half * stern, -d / 2, deck))


def block(b, w, y0, y1, z0, z1, windows=True, paint="hull", rake=.0):
    b.box(paint, -w / 2, y0, z0, w / 2, y1, z1)
    if windows:
        mid, tall = (z0 + z1) / 2 + .1, (z1 - z0) * .36
        b.box("glass", -w / 2 - .03, y0 + .5, mid - tall / 2, w / 2 + .03, y1 - .5, mid + tall / 2)
        b.box("glass", -w / 2 + .4, y1, mid - tall / 2, w / 2 - .4, y1 + .04, mid + tall / 2)


def balconies(b, w, back, front, z):
    for k in range(30):
        y = back + 2 + (front - back - 4) * k / 29
        for s in (1, -1):
            lo, hi = sorted((s * w * .46, s * w * .49))
            b.box("trim", lo, y - .06, z, hi, y + .06, z + 2.5)


def lifeboats(b, w, d, z):
    for k in range(9):
        y = -d * .34 + k * d * .065
        for s in (1, -1):
            lo, hi = sorted((s * w * .48, s * w * .57))
            b.box("cone", lo, y, z + 1.0, hi, y + 8.5, z + 3.0)
            b.box("hull", lo, y, z + 3.0, hi, y + 8.5, z + 3.6)


def pool_deck(b, d, top):
    b.box("mailblue", -6, d * .02, top + .02, 6, d * .13, top + .12)
    for k in range(13):
        y = -d * .1 + k * 3.4
        b.box("hull", 9.4, y, top, 11, y + .7, top + .35)
        b.box("awning", -11, y + 1.7, top, -9.4, y + 2.4, top + .35)


def cruise_ship(b, w, d, h, n):
    """Twelve decks of balconies, lifeboats, a pool deck and a raked funnel."""
    hull(b, w, d, -7, 7.5, "hull", "mailblue", sheer=2.5)
    b.box("mailblue", -w / 2 * .98, -d / 2 + 1, 1.0, w / 2 * .98, d * .2, 1.9)
    decks, base = 8, 7.5
    for i in range(decks):
        z, back, front = base + i * 2.9, -d * .46 + i * .9, d * .31 - i * 1.7
        b.box("hull", -w * .46, back, z, w * .46, front, z + 2.5)
        b.box("glass", -w * .463, back + .8, z + .7, w * .463, front - .8, z + 2.1)
        b.box("trim", -w * .49, back - .6, z + 2.5, w * .49, front + .6, z + 2.9)
        if i > 1:
            balconies(b, w, back, front, z)
    top = base + decks * 2.9
    lifeboats(b, w, d, base)
    pool_deck(b, d, top)
    block(b, w * .8, d * .16, d * .24, top, top + 3.4)
    b.box("hull", -w * .56, d * .2, base + 2.9 * 5, w * .56, d * .23, base + 2.9 * 6)
    for y0, y1, z in ((-d * .32, -d * .2, 0), (-d * .31, -d * .215, 4.5)):
        b.box("mailblue" if z else "hull", -4, y0 - z * .4, top + z, 4, y1 - z * .4, top + z + 4.5)
    for x in (-2, 2):
        b.tube("rubber", x, -d * .29, top + 9, top + 11, 1.1, .9, 10)
    b.tube("hull", 0, d * .19, top + 3.4, top + 12, .3, .1, 6)
    b.tube("hull", 0, d * .14, top, top + 5, 1.0, 1.0, 8)
    b.tube("hull", 0, d * .14, top + 5, top + 7, 1.6, .6, 10)


def cruise_pier(b, w, d, h, n):
    """A concrete pier with fenders, bollards and a boarding shed."""
    b.box("concrete", -w / 2, -d / 2, 1.1, w / 2, d / 2, 2.0)
    for i in range(14):
        y = -d / 2 + 3 + (d - 6) * i / 13
        for x in (-w / 2 + 1.2, w / 2 - 1.2):
            b.tube("concrete", x, y, -9, 1.1, .55, sides=8)
            b.tube("rubber", x + (.9 if x > 0 else -.9), y, 1.9, 2.5, .22, .3, 8)
    b.box("wall", -4, -d * .1, 2.0, 4, d * .25, 6.0, "flatroof")
    b.box("glass", -4.05, -d * .1 + 1, 3.0, 4.05, d * .25 - 1, 5.0)
    b.box("awning", -5.5, -d * .1 - 6, 5.2, 5.5, -d * .1, 5.4)


def mega_yacht(b, w, d, h, n):
    hull(b, w, d, -2.4, 3.2, "tactical" if n % 2 else "hull", sheer=1.6)
    for i, (y0, y1, k) in enumerate(((-d * .36, d * .2, .84), (-d * .28, d * .1, .74), (-d * .16, d * .02, .6))):
        z = 3.2 + i * 2.7
        block(b, w * k, y0, y1, z, z + 2.4)
        b.box("hull", -w * k * .56, y0 - 2.4, z + 2.4, w * k * .56, y1 + 1.6, z + 2.7)
    b.tube("hull", 0, -d * .08, 11.3, h, .25, .08, 6)
    b.tube("hull", 0, -d * .05, 11.3, 12.4, .8, .8, 8)
    b.box("mailblue", -1.6, d * .24, 3.75, 1.6, d * .32, 3.9)
    b.box("wood", -w * .4, -d / 2 - 1.6, .3, w * .4, -d / 2, .55)


def yacht(b, w, d, h, n):
    hull(b, w, d, -1.5, 2.0, "hull", "mailblue" if n % 2 else "reddoor", sheer=1.2)
    block(b, w * .76, -d * .3, d * .16, 2.0, 4.3)
    b.box("hull", -w * .44, -d * .36, 4.3, w * .44, d * .19, 4.55)
    block(b, w * .55, -d * .14, d * .04, 4.55, 6.3)
    b.box("hull", -w * .33, -d * .2, 6.3, w * .33, d * .06, 6.5)
    b.tube("hull", 0, -d * .08, 6.5, h, .12, .04, 5)
    b.box("wood", -w * .38, -d / 2 - 1, .25, w * .38, -d / 2, .45)
    if n == 9:
        burn(b)


def burn(b):
    """Gutted by fire: black above the deck, sooty below it."""
    for i, face in enumerate(b.faces):
        middle = sum(b.verts[v][2] for v in face) / len(face)
        b.paints[i] = "rubber" if b.paints[i] in ("glass", "wood") else "tactical" if middle > 1.7 else "dirty"


def sailboat(b, w, d, h, n):
    hull(b, w, d, -1.2, 1.1, "hull", "mailblue" if n % 2 else None, stern=.6, sheer=.5)
    b.box("hull", -w * .26, -d * .16, 1.1, w * .26, d * .16, 1.8)
    b.tube("metal", 0, d * .06, 1.1, h, .1, .06, 6)
    b.tube("trim", 0, d * .02, 2.6, 2.65, .1, .1, 5)
    b.box("mailblue" if n % 3 else "hull", -.16, -d * .4, 2.5, .16, d * .05, 2.85)
    for x, y in ((0, d / 2 - .3), (0, -d / 2 + .2)):
        b.face("metal", (x - .015, y, 1.4), (x + .015, y, 1.4), (.015, d * .06, h - .2), (-.015, d * .06, h - .2))


def shrimp_boat(b, w, d, h, n):
    """Wheelhouse forward and long outriggers hung with nets."""
    hull(b, w, d, -1.6, 1.7, "hull", ("reddoor", "leaf", "mailblue")[n % 3], sheer=1.5)
    block(b, w * .6, d * .05, d * .26, 1.9, 4.4)
    b.box("trim", -w * .34, d * .03, 4.4, w * .34, d * .29, 4.6)
    b.tube("rust", 0, -d * .04, 1.7, h, .16, .1, 6)
    for s in (1, -1):
        b.face("rust", (s * .2, -d * .04, 3.0), (s * .2, -d * .04 + .2, 3.0), (s * w * .95, -d * .1 + .2, h - 1), (s * w * .95, -d * .1, h - 1))
        b.face("leaf", (s * .4, -d * .1, 4), (s * w * .8, -d * .12, h - 2), (s * w * .7, -d * .2, 4.5), (s * .5, -d * .2, 2.2))
    b.box("rust", -1.2, -d * .32, 1.7, 1.2, -d * .22, 2.8)


def patrol_boat(b, w, d, h, n):
    hull(b, w, d, -.8, 1.3, "hull", sheer=.7)
    b.box("reddoor", -w / 2 - .02, d * .06, .1, w / 2 + .02, d * .16, 1.28)
    block(b, w * .6, -d * .12, d * .12, 1.3, 3.3)
    b.tube("metal", 0, -d * .05, 3.3, h, .06, .04, 5)
    b.box("rubber", -w * .56, -d * .45, 1.1, w * .56, d * .25, 1.35)
    for x in (-.7, 0, .7):
        b.box("rubber", x - .22, -d / 2 - .7, -.2, x + .22, -d / 2, 1.5)


def cutter(b, w, d, h, n):
    """A coast guard cutter: white hull, orange slash, gun forward, flight deck aft."""
    hull(b, w, d, -2.2, 3.4, "hull", sheer=1.5)
    b.box("reddoor", -w / 2 - .05, d * .12, .3, w / 2 + .05, d * .19, 3.38)
    b.box("mailblue", -w / 2 - .05, d * .09, .3, w / 2 + .05, d * .11, 3.38)
    block(b, w * .78, -d * .18, d * .16, 3.4, 6.1)
    block(b, w * .66, -d * .04, d * .13, 6.1, 8.7)
    b.box("hull", -w * .4, -d * .06, 8.7, w * .4, d * .15, 8.95)
    b.tube("hull", 0, 0, 8.9, h, .35, .1, 6)
    b.box("metal", -1.7, -.15, 12.4, 1.7, .15, 12.8)
    b.box("cone", -w * .2, -d * .16, 6.1, w * .2, -d * .08, 8.6)
    b.tube("metal", 0, d * .25, 3.9, 5.4, 1.1, .8, 8)
    b.box("metal", -.1, d * .25, 4.9, .1, d * .34, 5.1)
    for s in (1, -1):
        b.box("cone", min(s * w * .4, s * w * .5), -d * .14, 4.2, max(s * w * .4, s * w * .5), -d * .04, 5.3)
        b.railing(-w * .42, s * .01 - d * .46, w * .42, s * .01 - d * .46, 3.4)


# --- under the sea ---

def lean(b, start, roll, lift=0.0, pitch=0.0):
    """Tips everything drawn since start: roll about its length, pitch end to end."""
    c, s, cp, sp = math.cos(roll), math.sin(roll), math.cos(pitch), math.sin(pitch)
    out = []
    for x, y, z in b.verts[start:]:
        x, z = x * c + z * s, -x * s + z * c
        y, z = y * cp - z * sp, y * sp + z * cp
        out.append((x, y, z + lift))
    b.verts[start:] = out


def growth(b, spots, seed):
    """Lumps of coral and weed."""
    from kit_nature import blob
    dice = random.Random(seed)
    for x, y, z in spots:
        blob(b, x, y, z, dice.uniform(.4, 1.1), .7, dice.choice(("coral1", "coral2", "coral3", "leaf4")), dice)


def wreck_freighter(b, w, d, h, n):
    """Broken in two, the stern upright and the bow on its side."""
    start = len(b.verts)
    hull(b, w, d * .52, 0, 7.5, "rust", stern=.95, sheer=2)
    b.box("rust", -w * .3, -d * .05, 7.5, w * .3, d * .02, 8.6)
    b.tube("rust", 0, d * .1, 7.5, 13, .3, .15, 6)
    b.verts[start:] = [(x, y + d * .24, z) for x, y, z in b.verts[start:]]
    lean(b, start, .55, 1.0)
    start = len(b.verts)
    b.box("rust", -w * .48, -d * .5, 0, w * .48, -d * .06, 7)
    for i in range(3):
        b.box("dirty", -w * .4 + i * .8, -d * .47, 7 + i * 2.4, w * .4 - i * .8, -d * .3 - i, 9.4 + i * 2.4)
        b.box("rubber", -w * .4 + i * .8 - .05, -d * .46, 7.7 + i * 2.4, w * .4 - i * .8 + .05, -d * .31 - i, 8.6 + i * 2.4)
    b.tube("rust", 0, -d * .4, 14, 17, 1.6, 1.4, 9)
    lean(b, start, -.12, -.8)
    dice = random.Random(n)
    growth(b, [(dice.uniform(-w * .5, w * .5), dice.uniform(-d * .5, d * .45), dice.uniform(3, 7)) for _ in range(26)], n)


def wreck_trawler(b, w, d, h, n):
    start = len(b.verts)
    shrimp_boat(b, w, d, h + 2, n)
    b.paints = [{"hull": "dirty", "glass": "rubber", "deck": "wood", "trim": "dirty"}.get(p, p) for p in b.paints]
    lean(b, start, .5, 1.3, .06)
    growth(b, [(math.sin(i * 2.1) * w * .4, -d * .4 + i * d * .1, 1.6) for i in range(9)], n)


def wreck_galleon(b, w, d, h, n):
    """Bare ribs, a keel, a leaning mast and scattered cannon."""
    b.box("wood", -.35, -d / 2, -.3, .35, d / 2, .4)
    for i in range(13):
        y = -d * .44 + i * d * .073
        reach, tall = w * .46 * math.sin(math.pi * (.16 + i / 16)), 3.6 + (i % 3) * .7 - abs(i - 6) * .1
        for s in (1, -1) if i % 5 else (1,):
            curve = [(s * reach * math.sin(t * 1.5), tall * t * t) for t in (0, .3, .6, .85, 1)]
            for (x0, z0), (x1, z1) in zip(curve, curve[1:]):
                b.face("wood", (x0, y - .16, z0), (x1, y - .16, z1), (x1, y + .16, z1), (x0, y + .16, z0))
                b.face("wood", (x0 * .93, y - .16, z0 + .1), (x1 * .93, y - .16, z1 + .1), (x1 * .93, y + .16, z1 + .1), (x0 * .93, y + .16, z0 + .1))
    start = len(b.verts)
    b.tube("wood", 0, 0, 0, 14, .32, .2, 7)
    lean(b, start, 1.05, .6, .3)
    dice = random.Random(n)
    for _ in range(9):
        x, y, a = dice.uniform(-w, w), dice.uniform(-d * .5, d * .5), dice.uniform(0, 3)
        start = len(b.verts)
        b.tube("rust", 0, 0, 0, 2.3, .24, .16, 7)
        lean(b, start, 1.5)
        b.verts[start:] = [(x + p * math.cos(a) - q * math.sin(a), y + p * math.sin(a) + q * math.cos(a), z + .3) for p, q, z in b.verts[start:]]
    b.box("wood", 1.6, -d * .3, 0, 3.0, -d * .3 + 1, .8)
    b.box("lamp", 1.7, -d * .3 + .1, .8, 2.9, -d * .3 + .9, .95)
    growth(b, [(dice.uniform(-w * .5, w * .5), dice.uniform(-d * .5, d * .5), .2) for _ in range(18)], n)


def wreck_boat(b, w, d, h, n):
    from kit_town import boat
    start = len(b.verts)
    boat(b, w, d, 2, n)
    b.paints = [{"hull": "dirty", "trim": "dirty", "glass": "rubber"}.get(p, p) for p in b.paints]
    lean(b, start, .4 + n % 3 * .3, .5)
    growth(b, [(.6, -1, .5), (-.8, 1.5, .4)], n)


def wreck_smuggler(b, w, d, h, n):
    """A small twin on its belly with bales spilling out."""
    start = len(b.verts)
    fuselage(b, .85, -d / 2, d / 2, 1.0, "dirty", 8)
    b.box("dirty", -w / 2, .2, 1.1, w * .3, 1.8, 1.25)
    fin(b, "sign", -d * .3, -d * .4, 1.8, 1, 1.4, 3.2)
    lean(b, start, .22, .1)
    for i in range(9):
        x, y = 1.2 + (i % 3) * .9, -2.5 + (i // 3) * 1.1
        b.box("sack", x, y, 0, x + .7, y + .55, .45)
    growth(b, [(-2.5, 1, 1.0), (0, -2.5, 1.2), (3, 1.4, .3)], n)
