"""Simple stand-in vehicles: nose toward +Y, wheels on the ground."""
import math

# body top, roof underside y range at the belt, at the roof, and what is behind the cab
SHAPES = {"sedan": (.92, (-1.75, 1.0), (-1.05, .15), None), "compact": (.92, (-1.9, .95), (-1.6, .15), None), "suv": (1.08, (-2.3, 1.05), (-2.1, .35), None),
          "patrol": (1.12, (-2.35, 1.05), (-2.2, .45), None), "pickup": (1.05, (-.35, 1.35), (-.15, .6), "bed"), "van": (1.15, (-2.6, 1.95), (-2.55, 1.05), None)}


def wheel(b, x, y, r, wide):
    ring = [(y + r * math.cos(i * math.tau / 10), r + r * math.sin(i * math.tau / 10)) for i in range(10)]
    for (ay, az), (cy, cz) in zip(ring, ring[1:] + ring[:1]):
        b.face("rubber", (x - wide / 2, ay, az), (x + wide / 2, ay, az), (x + wide / 2, cy, cz), (x - wide / 2, cy, cz))
    for side in (-wide / 2, wide / 2):
        b.face("rubber", *[(x + side, p, q) for p, q in ring])
        b.face("metal", *[(x + side * 1.04, y + (p - y) * .55, r + (q - r) * .55) for p, q in ring])


def wheels(b, w, front, back, r=.34):
    for x in (-w / 2 + .12, w / 2 - .12):
        for y in (front, back):
            wheel(b, x, y, r, .24)


def body(b, w, d, top, paint):
    """Sloped nose and tail, slightly narrower at the ends."""
    rows = [(-d / 2, .88, .45, top * .9), (-d / 2 + .35, 1, .28, top), (d * .18, 1, .28, top), (d / 2 - .3, .97, .28, top * .84), (d / 2, .86, .42, top * .68)]
    for (y0, k0, lo0, hi0), (y1, k1, lo1, hi1) in zip(rows, rows[1:]):
        a, c = w / 2 * k0, w / 2 * k1
        b.face(paint, (-a, y0, hi0), (a, y0, hi0), (c, y1, hi1), (-c, y1, hi1))
        for s in (-1, 1):
            b.face(paint, (s * a, y0, lo0), (s * c, y1, lo1), (s * c, y1, hi1), (s * a, y0, hi0))
        b.face("rubber", (-a, y0, lo0), (a, y0, lo0), (c, y1, lo1), (-c, y1, lo1))
    for (y, k, lo, hi), light, sign in ((rows[0], "reddoor", -1), (rows[-1], "hull", 1)):
        a = w / 2 * k
        b.face(paint, (-a, y, lo), (a, y, lo), (a, y, hi), (-a, y, hi))
        for s in (-1, 1):
            b.box(light, *sorted((s * a * .95, s * a * .6))[:1], min(y, y + sign * .03), hi - .24, max(s * a * .95, s * a * .6), max(y, y + sign * .03), hi - .06)
        b.box("rubber", -a, min(y, y + sign * .07), lo - .02, a, max(y, y + sign * .07), lo + .14)


def cabin(b, w, belt, low, high, roof, paint):
    """Glass all round with a painted roof."""
    a, c = w / 2 * .94, w / 2 * .76
    base = [(-a, low[0], belt), (a, low[0], belt), (a, low[1], belt), (-a, low[1], belt)]
    lid = [(-c, high[0], roof), (c, high[0], roof), (c, high[1], roof), (-c, high[1], roof)]
    for i in range(4):
        j = (i + 1) % 4
        b.face("glass", base[i], base[j], lid[j], lid[i])
    b.face(paint, *lid)
    for x, k in ((-1, 0), (1, 1)):
        for y0, y1 in ((low[0], high[0]), (low[1], high[1]), (sum(low) / 2, sum(high) / 2)):
            b.face(paint, (x * (a + .015), y0 - .05, belt), (x * (a + .015), y0 + .05, belt), (x * (c + .015), y1 + .05, roof), (x * (c + .015), y1 - .05, roof))


def car(b, kind, w, d, h, n):
    belt, low, high, behind = SHAPES[kind]
    paint = "tactical" if kind == "patrol" else "whitepaint" if kind == "van" and n % 3 else "carpaint"
    body(b, w, d, belt, paint)
    cabin(b, w, belt, low, high, h, paint)
    wheels(b, w, d * .31, -d * .31, .4 if kind in ("pickup", "suv", "patrol") else .33)
    if behind:
        b.box("rubber", -w / 2 + .12, -d / 2 + .12, belt - .1, w / 2 - .12, low[0] - .1, belt + .02)
        for x in (-w / 2 + .05, w / 2 - .05):
            b.box(paint, x - .05, -d / 2 + .05, belt - .1, x + .05, low[0], belt + .16)
        if n % 3 == 0:
            b.box("sack", -.6, -d / 2 + .5, belt, .5, -d / 2 + 1.5, belt + .5)
        elif n % 3 == 1:
            b.box("metal", -w / 2 + .15, low[0] - .7, belt, w / 2 - .15, low[0] - .2, belt + .4)


def truck(b, w, d, h, n):
    b.box("whitepaint", -w / 2 + .1, d / 2 - 1.7, .5, w / 2 - .1, d / 2, 2.0)
    b.face("glass", (-w / 2 + .2, d / 2 + .01, 1.25), (w / 2 - .2, d / 2 + .01, 1.25), (w / 2 - .2, d / 2 + .01, 1.9), (-w / 2 + .2, d / 2 + .01, 1.9))
    b.box("whitepaint", -w / 2, -d / 2, .7, w / 2, d / 2 - 1.8, h)
    b.box("sign", -w / 2 - .02, -d / 4, 1.5, w / 2 + .02, d / 6, 2.2)
    wheels(b, w, d * .34, -d * .3, .45)


def open_jeep(b, w, d, h, n):
    body(b, w, d, .95, "carpaint")
    b.box("rubber", -w / 2 + .15, -d / 2 + .3, .93, w / 2 - .15, .5, .97)
    b.face("glass", (-w / 2 + .15, .62, .95), (w / 2 - .15, .62, .95), (w / 2 - .2, .45, 1.5), (-w / 2 + .2, .45, 1.5))
    for x in (-w / 2 + .15, w / 2 - .15):
        b.box("rubber", x - .03, -.75, .95, x + .03, -.68, h)
    b.box("rubber", -w / 2 + .12, -.75, h - .06, w / 2 - .12, -.68, h)
    for x in (-.4, .4):
        b.box("skirt", x - .25, -.45, .97, x + .25, -.1, 1.45)
    wheels(b, w, d * .31, -d * .31, .42)


def golf_cart(b, w, d, h, n):
    b.box("carpaint", -w / 2, -d / 2, .3, w / 2, -.1, .75)
    b.box("carpaint", -w / 2, d / 2 - .7, .3, w / 2, d / 2, .8)
    b.box("rubber", -w / 2, -.1, .3, w / 2, d / 2 - .7, .38)
    b.box("trim", -w / 2 + .1, -.6, .75, w / 2 - .1, -.05, .9)
    b.box("trim", -w / 2, -d / 2 + .1, h - .07, w / 2, d / 2 - .4, h)
    for x in (-w / 2 + .05, w / 2 - .05):
        for y in (-d / 2 + .15, d / 2 - .5):
            b.box("metal", x - .02, y - .02, .7, x + .02, y + .02, h - .05)
    wheels(b, w, d * .32, -d * .3, .22)


def scooter(b, w, d, h, n):
    for y in (-.62, .62):
        wheel(b, 0, y, .22, .12)
    b.box("carpaint", -.17, -.8, .32, .17, -.1, .68)
    b.box("rubber", -.15, -.75, .68, .15, -.05, .78)
    b.box("carpaint", -.17, -.1, .24, .17, .4, .32)
    b.box("carpaint", -.19, .4, .24, .19, .48, .95)
    b.box("metal", -.32, .42, .97, .32, .46, 1.02)


def boat_trailer(b, w, d, h, n):
    from kit_town import boat
    start = len(b.verts)
    boat(b, 2.9, d * .84, 2, n)
    b.verts[start:] = [(x, y - .35, z + .75) for x, y, z in b.verts[start:]]
    for x in (-.75, .75):
        b.box("metal", x - .05, -d * .4, .42, x + .05, d * .3, .52)
    b.box("metal", -.05, d * .25, .42, .05, d / 2, .52)
    b.box("metal", -.04, d / 2 - .5, 0, .04, d / 2 - .4, .45)
    wheels(b, 2.1, -.6, -1.4, .3)


def bus(b, w, d, h, n):
    b.box("whitepaint", -w / 2, -d / 2, .4, w / 2, d / 2, h)
    b.box("sign", -w / 2 - .01, -d / 2 - .01, .9, w / 2 + .01, d / 2 + .01, 1.2)
    b.box("glass", -w / 2 - .02, -d / 2 + .5, 1.5, w / 2 + .02, d / 2 - .3, 2.5)
    b.box("glass", -w / 2 + .15, d / 2, 1.2, w / 2 - .15, d / 2 + .02, 2.7)
    wheels(b, w, d * .33, -d * .28, .5)


def police_car(b, w, d, h, n):
    """Black and white with a light bar."""
    belt, low, high, _ = SHAPES["sedan"]
    body(b, w, d, belt, "rubber")
    cabin(b, w, belt, low, high, 1.45, "hull")
    b.box("hull", -w / 2 - .02, -.95, .35, w / 2 + .02, .95, belt - .02)
    b.box("mailblue", -.6, -.55, 1.45, 0, -.3, 1.6)
    b.box("reddoor", 0, -.55, 1.45, .6, -.3, 1.6)
    wheels(b, w, d * .31, -d * .31, .34)


def shuttle(b, w, d, h, n):
    b.box("hull", -w / 2, -d / 2, .4, w / 2, d / 2 - 1, h)
    b.box("hull", -w / 2 + .05, d / 2 - 1, .4, w / 2 - .05, d / 2, 1.3)
    b.box("glass", -w / 2 - .02, -d / 2 + .4, 1.35, w / 2 + .02, d / 2 - 1.2, 2.2)
    b.face("glass", (-w / 2 + .1, d / 2 - .1, 1.3), (w / 2 - .1, d / 2 - .1, 1.3), (w / 2 - .15, d / 2 - .98, 2.2), (-w / 2 + .15, d / 2 - .98, 2.2))
    b.box("sign", -w / 2 - .03, -d / 2, .85, w / 2 + .03, d / 2 - 1, 1.1)
    wheels(b, w, d * .32, -d * .28, .4)


def fuel_truck(b, w, d, h, n):
    b.box("hull", -w / 2 + .1, d / 2 - 1.9, .5, w / 2 - .1, d / 2, 2.4)
    b.box("glass", -w / 2 + .2, d / 2 - .05, 1.4, w / 2 - .2, d / 2 + .02, 2.2)
    ring = [(math.cos(math.tau * i / 12) * w * .46, 1.75 + math.sin(math.tau * i / 12) * 1.0) for i in range(12)]
    back, front = -d / 2, d / 2 - 2.2
    for (ax, az), (cx, cz) in zip(ring, ring[1:] + ring[:1]):
        b.face("trim", (ax, back, az), (cx, back, cz), (cx, front, cz), (ax, front, az))
    for y in (back, front):
        b.face("trim", *[(x, y, z) for x, z in ring])
    b.box("reddoor", -w * .47, back + 1, 1.65, w * .47, front - 1, 1.85)
    wheels(b, w, d * .34, -d * .3, .48)


def tug(b, w, d, h, n):
    b.box("cone" if n % 2 else "hull", -w / 2, -d / 2, .3, w / 2, d / 2, .95)
    b.box("rubber", -w / 2 + .2, -.7, .95, w / 2 - .2, -.1, 1.35)
    b.box("metal", -.3, .3, .95, .3, .35, 1.3)
    wheels(b, w, d * .3, -d * .3, .3)


def baggage_cart(b, w, d, h, n):
    b.box("metal", -w / 2, -d / 2 + .2, .45, w / 2, d / 2 - .3, .55)
    b.box("mailblue", -w / 2, -d / 2 + .2, h - .08, w / 2, d / 2 - .3, h)
    for x in (-w / 2 + .04, w / 2 - .04):
        for y in (-d / 2 + .25, d / 2 - .35):
            b.box("metal", x - .03, y - .03, .55, x + .03, y + .03, h - .08)
    for i in range(5):
        x, y = -.35 + i % 2 * .7, -.9 + i * .42
        b.box(("rubber", "reddoor", "tactical", "mailblue", "sack")[(i + n) % 5], x - .3, y - .2, .55, x + .3, y + .2, .95 + i % 3 * .15)
    wheels(b, w - .2, d * .28, -d * .28, .2)


OTHERS = {"truck": truck, "open_jeep": open_jeep, "golf_cart": golf_cart, "scooter": scooter, "boat_trailer": boat_trailer, "bus": bus, "police_car": police_car, "shuttle": shuttle,
          "fuel_truck": fuel_truck, "tug": tug, "baggage_cart": baggage_cart}


def draw(b, kind, size, n):
    if kind in SHAPES:
        car(b, kind, *size, n)
    else:
        OTHERS[kind](b, *size, n)
