"""Small stand-in props for streets and yards."""
import math

from kit_pier import bar_stool, bar_table, lime_parasol  # noqa: F401  drawn by name
from kit_vehicles import wheel


def cone(b, n):
    b.box("cone", -.2, -.2, 0, .2, .2, .05)
    b.tube("cone", 0, 0, .05, .72, .15, .03, 8)
    b.tube("hull", 0, 0, .34, .5, .1, .067, 8)


def road_barrier(b, n):
    for z in (.45, .85):
        for i in range(6):
            b.box("cone" if i % 2 else "hull", -.9 + i * .3, -.04, z, -.6 + i * .3, .04, z + .22)
    for x in (-.75, .75):
        b.box("metal", x - .04, -.3, 0, x + .04, .3, .06)
        b.box("metal", x - .03, -.03, .06, x + .03, .03, 1.1)


def bin(b, n):
    paint = ("tactical", "metal", "mailblue", "rubber", "tactical")[n % 5]
    b.box(paint, -.3, -.33, .08, .3, .33, 1.0)
    b.box("rubber", -.33, -.36, 1.0, .33, .38, 1.08)
    b.box("rubber", -.28, -.4, 0, .28, -.28, .2)


def dumpster(b, n):
    b.box("tactical" if n % 2 else "mailblue", -1, -.7, .15, 1, .7, 1.25)
    b.face("rubber", (-1.05, -.75, 1.45), (1.05, -.75, 1.45), (1.05, .75, 1.27), (-1.05, .75, 1.27))


def bench(b, n):
    for y in (-.2, 0, .2):
        b.box("wood", -.85, y - .07, .42, .85, y + .07, .47)
    for z in (.6, .78):
        b.box("wood", -.85, -.32, z, .85, -.27, z + .13)
    for x in (-.7, .7):
        b.box("metal", x - .04, -.3, 0, x + .04, .25, .42)
        b.box("metal", x - .03, -.32, .4, x + .03, -.27, .9)


def newsbox(b, n):
    b.box("sign", -.24, -.2, .35, .24, .2, 1.1)
    b.box("glass", -.19, .2, .65, .19, .21, 1.02)
    b.box("metal", -.08, -.08, 0, .08, .08, .35)


def mailbox(b, n):
    b.box("mailblue", -.27, -.25, .22, .27, .25, 1.1)
    b.box("mailblue", -.27, -.18, 1.1, .27, .18, 1.25)
    for x in (-.2, .2):
        b.box("mailblue", x - .04, -.2, 0, x + .04, .2, .22)


def home_mailbox(b, n):
    b.box("wood", -.05, -.05, -.2, .05, .05, 1.0)
    b.box(("hull", "rubber", "awning", "sign", "shutter")[n % 5], -.1, -.25, 1.0, .1, .27, 1.25)


def hydrant(b, n):
    b.tube("cone" if n % 2 else "reddoor", 0, 0, 0, .6, .12, .11, 8)
    b.tube("hull", 0, 0, .6, .75, .13, .04, 8)
    b.box("metal", -.22, -.05, .38, .22, .05, .48)


def stop_sign(b, n):
    b.box("metal", -.03, -.03, -.3, .03, .03, 2.2)
    for paint, r, y in (("hull", .4, .035), ("reddoor", .36, .045)):
        b.face(paint, *[(r * math.cos(math.tau * (i + .5) / 8), y, 2.4 + r * math.sin(math.tau * (i + .5) / 8)) for i in range(8)])
    b.face("metal", *[(.4 * math.cos(math.tau * (i + .5) / 8), .02, 2.4 + .4 * math.sin(math.tau * (i + .5) / 8)) for i in range(8)])
    b.box("hull", -.22, .046, 2.35, .22, .05, 2.45)


def utility_pole(b, n):
    b.tube("trunk", 0, 0, -.8, 12.8, .18, .12, 7)
    b.box("trunk", -1.2, -.06, 11.9, 1.2, .06, 12.05)
    for x in (-1, 0, 1):
        b.box("metal", x - .05, -.05, 12.05, x + .05, .05, 12.25)
    if n % 3 == 0:
        b.tube("metal", .4, 0, 10.2, 11.2, .26, sides=8)
    b.box("metal", -.03, 0, 6.6, .03, 1.9, 6.68)
    b.box("lamp", -.13, 1.45, 6.5, .13, 2.0, 6.6)


def sandwich_board(b, n):
    for s in (1, -1):
        b.face("sign" if s > 0 else "awning", (-.32, s * .28, 0), (.32, s * .28, 0), (.32, s * .03, 1), (-.32, s * .03, 1))
        b.face("hull", (-.25, s * .235, .25), (.25, s * .235, .25), (.25, s * .125, .75), (-.25, s * .125, .75))


def bicycle(b, n):
    for y in (-.52, .52):
        wheel(b, 0, y, .33, .05)
    b.box("carpaint", -.025, -.35, .55, .025, .4, .6)
    b.box("carpaint", -.025, -.05, .3, .025, 0, .6)
    b.box("rubber", -.08, -.3, .85, .08, -.05, .92)
    b.box("metal", -.02, -.2, .55, .02, -.15, .88)
    b.box("metal", -.28, .36, .95, .28, .4, .99)
    b.box("metal", -.02, .36, .55, .02, .4, .97)


def bike_rack(b, n):
    from kit_town import shifted
    for i in range(4):
        b.box("metal", -.9 + i * .6, -.3, 0, -.86 + i * .6, .3, .8)
        if (i + n) % 3:
            shifted(b, -.75 + i * .6, 0, lambda k: bicycle(k, n))


def traps(b, n):
    for i in range(3 + n % 3 * 2):
        x, y, z = (i % 3 - 1) * .55, 0, i // 3 * .42
        for lift in (0, .19, .38):
            b.box("wood", x - .25, y - .4, z + lift, x + .25, y + .4, z + lift + .04)
        b.box("rust", x - .22, y - .37, z + .04, x + .22, y + .37, z + .38)
    b.tube("cone", .9, .1, 0, .3, .16, .1, 7)
    b.tube("hull", .8, -.3, 0, .28, .15, .1, 7)


def cooler(b, n):
    b.box("mailblue" if n % 2 else "reddoor", -.35, -.2, 0, .35, .2, .32)
    b.box("hull", -.36, -.21, .32, .36, .21, .42)


def chairs(b, n):
    paint = ("hull", "shutter", "awning")[n % 3]
    for x, y in ((-.5, 0), (.45, .15)):
        b.box(paint, x - .25, y - .23, .38, x + .25, y + .23, .43)
        b.box(paint, x - .25, y - .27, .43, x + .25, y - .22, .88)
        for p in (-.22, .2):
            for q in (-.22, .18):
                b.box(paint, x + p, y + q, 0, x + p + .04, y + q + .04, .38)


def grill(b, n):
    b.box("rubber", -.42, -.25, .6, .42, .25, .95)
    b.box("metal", -.42, -.25, .95, .42, .2, 1.12)
    for x in (-.38, .34):
        for y in (-.2, .16):
            b.box("metal", x, y, 0, x + .04, y + .04, .6)
    b.tube("hull", 0, 0, .05, .45, .15, sides=8)


def outboards(b, n):
    b.box("wood", -.8, -.05, .75, .8, .05, .95)
    for x in (-.7, .7):
        b.box("wood", x - .05, -.35, 0, x + .05, .35, .08)
        b.box("wood", x - .05, -.05, 0, x + .05, .05, .75)
    for x in (-.35, .3):
        b.box(("rubber", "hull")[n % 2], x - .18, -.35, .85, x + .18, .1, 1.35)
        b.box("metal", x - .06, -.25, .2, x + .06, -.08, .85)


def tyres(b, n):
    for i in range(3 + n % 3):
        b.tube("rubber", (i % 2) * .08 + (.75 if i > 3 else 0), 0, (i % 4) * .2, (i % 4) * .2 + .19, .35, .35, 10)


def pallets(b, n):
    for i in range(2 + n % 4):
        z = i * .15
        for y in (-.5, 0, .5):
            b.box("wood", -.6, y - .05, z, .6, y + .05, z + .1)
        b.box("wood", -.6, -.6, z + .1, .6, .6, z + .13)


def laundry(b, n):
    for x in (-1.7, 1.7):
        b.box("metal", x - .03, -.03, -.3, x + .03, .03, 2.0)
        b.box("metal", x - .03, -.5, 1.95, x + .03, .5, 2.0)
    for y in (-.4, .4):
        b.box("hull", -1.7, y - .008, 1.94, 1.7, y + .008, 1.955)
        for i in range(4):
            x = -1.45 + i * .75 + (n % 3) * .06
            b.face(("hull", "awning", "sign", "shutter", "mailblue")[(i + n + int(y > 0)) % 5], (x, y, 1.0 + (i % 2) * .3), (x + .5, y, 1.0 + (i % 2) * .3), (x + .5, y, 1.94), (x, y, 1.94))


def ice_box(b, n):
    b.box("hull", -1.34, -.48, 0, 1.34, .48, 1.95)
    b.box("mailblue", -1.2, .48, 1.5, 1.2, .5, 1.85)
    for x in (-.62, .62):
        b.box("metal", x - .55, .48, .2, x + .55, .5, 1.4)


def chicken(b, n):
    b.tube("rust" if n % 2 else "sack", 0, 0, .14, .32, .07, .1, 6)
    b.box("rust", -.05, -.22, .26, .05, -.06, .42)
    b.box("rust" if n % 2 else "sack", -.035, .06, .28, .035, .12, .44)
    b.box("reddoor", -.012, .06, .43, .012, .13, .5)
    for x in (-.03, .03):
        b.box("cone", x - .008, -.01, 0, x + .008, .01, .15)


def cafe_table(b, n):
    """A small table, chairs, and usually a parasol."""
    b.tube("hull", 0, 0, .68, .72, .42, .42, 10)
    b.tube("metal", 0, 0, 0, .68, .05, sides=6)
    paint = ("wood", "hull", "metal")[n % 3]
    for i in range(2 + n % 3):
        a = i * math.tau / (2 + n % 3) + .5
        x, y = math.cos(a) * .72, math.sin(a) * .72
        b.box(paint, x - .19, y - .19, .4, x + .19, y + .19, .45)
        b.box(paint, *sorted((x + math.cos(a) * .15, x + math.cos(a) * .2))[:1], y - .19, .45, max(x + math.cos(a) * .15, x + math.cos(a) * .2) + .03, y + .19, .85)
        for p in (-.16, .14):
            for q in (-.16, .14):
                b.box(paint, x + p, y + q, 0, x + p + .03, y + q + .03, .4)
    if n % 4:
        b.tube("metal", 0, 0, .7, 2.35, .025, sides=5)
        for i in range(8):
            a, c = i * math.tau / 8, (i + 1) * math.tau / 8
            b.face("awning" if i % 2 else "hull", (math.cos(a) * 1.2, math.sin(a) * 1.2, 2.05), (math.cos(c) * 1.2, math.sin(c) * 1.2, 2.05), (0, 0, 2.45))


def picnic_table(b, n):
    b.box("wood", -.9, -.38, .7, .9, .38, .76)
    for y in (-.72, .72):
        b.box("wood", -.9, y - .14, .42, .9, y + .14, .47)
    for x in (-.6, .6):
        b.box("wood", x - .05, -.75, .3, x + .05, .75, .38)
        b.box("wood", x - .05, -.3, 0, x + .05, .3, .7)


def bus_stop(b, n):
    """Glass shelter, bench and a flag sign."""
    b.box("trim", -1.9, -.75, 2.4, 1.9, .75, 2.52)
    b.box("glass", -1.8, -.7, .3, 1.8, -.66, 2.3)
    b.box("glass", -1.84, -.7, .3, -1.8, .4, 2.3)
    for x in (-1.8, 1.8):
        for y in (-.68, .6):
            b.box("metal", x - .04, y - .04, 0, x + .04, y + .04, 2.4)
    b.box("wood", -1.3, -.5, .43, 1.0, -.1, .49)
    for x in (-1.1, .8):
        b.box("metal", x - .04, -.45, 0, x + .04, -.15, .43)
    b.box("metal", 2.3, .5, 0, 2.36, .56, 2.8)
    b.box("mailblue", 2.05, .51, 2.2, 2.62, .55, 2.8)


def parking_meter(b, n):
    b.tube("metal", 0, 0, -.1, 1.1, .035, sides=6)
    b.box("metal", -.09, -.07, 1.1, .09, .07, 1.4)
    b.box("glass", -.06, .07, 1.22, .06, .08, 1.36)


def traffic_light(b, n):
    """A pole with an arm out over the road, the way its front faces."""
    b.tube("tactical", 0, 0, -.3, 6.2, .13, .09, 7)
    b.box("tactical", -.06, 0, 5.8, .06, 6.0, 5.92)
    for y in (3.2, 5.8):
        b.box("cone", -.2, y - .2, 4.85, .2, y + .2, 5.85)
        for z, paint in ((5.6, "reddoor"), (5.32, "cone"), (5.04, "leaf")):
            b.box(paint, -.23, y - .11, z - .1, .23, y + .11, z + .1)


def fence_panel(b, n):
    """Four metres of chain-link with a top rail."""
    for x in (-2, 2):
        b.box("metal", x - .04, -.04, -.4, x + .04, .04, 2.4)
    for z in (.1, .5, .9, 1.3, 1.7, 2.1, 2.38):
        b.box("metal", -2, -.012, z - .012, 2, .012, z + .012)
    for i in range(1, 8):
        b.box("metal", -2 + i * .5 - .008, -.008, .1, -2 + i * .5 + .008, .008, 2.38)


def windsock(b, n):
    b.tube("hull", 0, 0, -.3, 6, .08, .05, 6)
    for i in range(4):
        r0, r1 = .4 - i * .07, .33 - i * .07
        for k in range(6):
            a, c = k * math.tau / 6, (k + 1) * math.tau / 6
            b.face("hull" if i % 2 else "cone", (.1 + i * .7, r0 * math.cos(a), 5.8 + r0 * math.sin(a)), (.1 + i * .7, r0 * math.cos(c), 5.8 + r0 * math.sin(c)),
                   (.8 + i * .7, r1 * math.cos(c), 5.75 + r1 * math.sin(c)), (.8 + i * .7, r1 * math.cos(a), 5.75 + r1 * math.sin(a)))


def runway_light(b, n):
    b.tube("cone", 0, 0, -.05, .22, .1, .07, 6)
    b.tube("lamp", 0, 0, .22, .34, .08, .05, 6)


def kayaks(b, n):
    """Four kayaks on a rack."""
    for x in (-1.0, 1.0):
        b.box("wood", x - .06, -.45, 0, x + .06, .45, 2.8)
    for i, paint in enumerate(("cone", "mailblue", "sign", "leaf2")):
        y, z = 0, .35 + i * .62
        b.face(paint, (-1.6, y, z + .12), (-.5, y - .26, z), (.5, y - .26, z), (1.6, y, z + .12), (.5, y + .26, z), (-.5, y + .26, z))
        b.face(paint, (-1.6, y, z + .12), (-.5, y - .3, z + .25), (.5, y - .3, z + .25), (1.6, y, z + .12), (.5, y + .3, z + .25), (-.5, y + .3, z + .25))


def crates(b, n):
    for i in range(2 + n % 3):
        x, z = (i % 2 - .5) * .95, i // 2 * .82
        b.box("wood", x - .42, -.4, z, x + .42, .4, z + .8)
        for y in (-.42, .4):
            b.box("sack", x - .42, y, z + .3, x + .42, y + .02, z + .5)


def concrete_barrier(b, n):
    """A two-metre jersey barrier with a warning stripe."""
    for x in (-1.0, 1.0):
        b.face("concrete", (x, -.3, 0), (x, .3, 0), (x, .1, .5), (x, .08, .95), (x, -.08, .95), (x, -.1, .5))
    for s in (1, -1):
        b.face("concrete", (-1, s * .3, 0), (1, s * .3, 0), (1, s * .1, .5), (-1, s * .1, .5))
        b.face("yellowfish" if n % 2 else "concrete", (-1, s * .1, .5), (1, s * .1, .5), (1, s * .08, .95), (-1, s * .08, .95))
    b.face("concrete", (-1, -.08, .95), (1, -.08, .95), (1, .08, .95), (-1, .08, .95))


def sliding_gate(b, n):
    """An eight-metre steel gate on a track, with posts and a warning sign."""
    for x in (-4, 4):
        b.box("metal", x - .12, -.12, -.4, x + .12, .12, 2.8)
    for z in (.15, 1.25, 2.35):
        b.box("metal", -4, -.05, z, 4, .05, z + .09)
    for i in range(27):
        b.box("metal", -3.9 + i * .3 - .015, -.015, .15, -3.9 + i * .3 + .015, .015, 2.4)
    b.box("hull", -.6, .06, 1.2, .6, .08, 1.9)
    b.box("reddoor", -.6, .08, 1.65, .6, .09, 1.9)


def binbags(b, n):
    for i in range(3 + n % 3):
        x, y = (i % 3 - 1) * .5, (i // 3) * .4
        b.tube("rubber", x, y, 0, .32, .27, .24, 7)
        b.tube("rubber", x, y, .32, .5, .24, .04, 7)


def boxes(b, n):
    for i in range(3 + n % 2):
        x, z = (i % 3 - 1) * .55, (i // 3) * .42
        b.box("sack", x - .25, -.2, z, x + .24, .22, z + .4)
        b.box("trim", x - .04, -.21, z + .39, x + .03, .23, z + .405)


def potted_plant(b, n):
    b.tube(("cone", "hull", "mailblue")[n % 3], 0, 0, 0, .42, .2, .28, 9)
    for i in range(7):
        a = i * math.tau / 7
        c, s = math.cos(a), math.sin(a)
        b.face("leaf2" if i % 2 else "leaf", (-s * .05, c * .05, .4), (s * .05, -c * .05, .4), (c * .35, s * .35, 1.0 + i % 3 * .15))


def surfboards(b, n):
    for i, paint in enumerate(("mailblue", "yellowfish", "hull", "coral1")):
        x = -.75 + i * .5
        b.face(paint, *[(x + .24 * math.cos(t), -.1, 1.15 + 1.1 * math.sin(t)) for t in (math.tau * k / 10 for k in range(10))])
        b.face("hull", *[(x + .24 * math.cos(t), -.16, 1.15 + 1.1 * math.sin(t)) for t in (math.tau * k / 10 for k in range(10))])
    b.box("wood", -1.1, -.25, .7, 1.1, -.18, .8)


def vending(b, n):
    b.box(("reddoor", "mailblue", "leaf")[n % 3], -.45, -.4, 0, .45, .4, 1.85)
    b.box("glass", -.38, .4, .7, .18, .42, 1.7)
    b.box("hull", -.4, .4, .25, .4, .42, .5)


def trolley(b, n):
    for z in (.35, .6, .85):
        b.box("metal", -.27, -.42, z, .27, .42, z + .03)
    for x in (-.27, .25):
        for y in (-.4, -.1, .2, .4):
            b.box("metal", x, y, .3, x + .02, y + .02, .88)
    b.box("reddoor", -.28, -.55, .98, .28, -.51, 1.02)


def aircon(b, n):
    b.box("trim", -.45, -.35, 0, .45, .35, .8)
    b.tube("rubber", 0, 0, .8, .82, .28, sides=10)


def dish(b, n):
    b.box("metal", -.03, -.03, 0, .03, .03, 1.1)
    b.face("hull", *[(.42 * math.cos(t), .1 + .1 * math.sin(t), 1.35 + .4 * math.sin(t)) for t in (math.tau * k / 10 for k in range(10))])


def litter(b, n):
    for i in range(7):
        x, y = math.sin(i * 2.3 + n) * .8, math.cos(i * 3.1 + n) * .8
        b.box(("hull", "reddoor", "sack", "mailblue")[i % 4], x - .07, y - .05, 0, x + .07, y + .06, .04 + i % 3 * .03)


def fronds(b, n):
    """Palm leaves and coconuts nobody has picked up."""
    for i in range(3):
        a = i * 2.1 + n
        c, s = math.cos(a), math.sin(a)
        b.face("sack" if i % 2 else "leaf2", (0, 0, .05), (c * .9 - s * .22, s * .9 + c * .22, .1), (c * 2.0, s * 2.0, .03), (c * .9 + s * .22, s * .9 - c * .22, .1))
    for x, y in ((.4, .3), (-.3, .5)):
        b.tube("wood", x, y, 0, .2, .12, .08, 7)


def wreck_car(b, n):
    """A sedan on blocks with the glass gone."""
    from kit_vehicles import body
    body(b, 1.85, 4.7, .95, ("rust", "dirty", "carpaint")[n % 3])
    for x in (-.65, .65):
        for y in (.75, -.85):
            b.box("rust", x - .04, y - .04, .9, x + .04, y + .04, 1.4)
    b.box("rust", -.72, -1.0, 1.38, .72, .8, 1.45)
    for x in (-.7, .7):
        for y in (1.4, -1.4):
            b.box("concrete", x - .15, y - .2, 0, x + .15, y + .2, .3)


def buoys(b, n):
    """Lobster-pot floats strung on a post."""
    b.box("wood", -.06, -.06, -.3, .06, .06, 1.9)
    for i in range(9):
        a = i * 2.4
        x, y, z = math.cos(a) * .14, math.sin(a) * .14, .35 + i * .16
        b.tube(("cone", "yellowfish", "mailblue", "hull")[i % 4], x, y, z, z + .26, .08, .05, 6)


def pool_float(b, n):
    """A lilo with a pillow."""
    paint = ("coral1", "yellowfish", "mailblue", "pinkfish", "tealfish")[n % 5]
    for i in range(5):
        x = -.42 + i * .17
        b.box(paint if i % 2 else "hull", x, -1.05, 0, x + .165, .95, .13)
    b.box("hull", -.42, .6, .1, .43, .95, .22)


def garden_light(b, n):
    """A knee-high lamp beside a path."""
    b.tube("tactical", 0, 0, 0, .55, .04, sides=7)
    b.tube("lamp", 0, 0, .55, .68, .07, sides=7)
    b.tube("tactical", 0, 0, .68, .76, .13, .02, 7)


def planter(b, n):
    """A tiled box of agave and flowers."""
    b.box(("hull", "wall2", "concrete")[n % 3], -.7, -.7, 0, .7, .7, .6)
    b.box("earth", -.6, -.6, .6, .6, .6, .63)
    for i in range(14):
        a = i * math.tau / 14
        c, s, r = math.cos(a), math.sin(a), .35 + i % 3 * .2
        b.face(("agave", "leaf2", "flower")[(i + n) % 3], (-s * .09, c * .09, .6), (s * .09, -c * .09, .6), (c * r, s * r, 1.15 + i % 2 * .3))


def gas_pump(b, n):
    b.box("concrete", -.83, -.39, 0, .83, .39, .16)
    b.box("hull", -.5, -.28, .16, .5, .28, 1.75)
    b.box("reddoor", -.6, -.3, 2.0, .6, .3, 2.4)
    for x in (-.5, .44):
        b.box("metal", x, -.05, 1.75, x + .06, .05, 2.0)
    for sign in (1, -1):
        b.box("glass", -.36, *((.28, 1.15, .36, .3, 1.55) if sign > 0 else (-.3, 1.15, .36, -.28, 1.55)))


def draw(b, kind, n):
    globals()[kind](b, n)
