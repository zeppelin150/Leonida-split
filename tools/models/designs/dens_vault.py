"""The strong room of Banco Guardia: a round hole in a steel wall, the door that belongs in it standing open, and what is behind it."""
import math

import numpy as np

from parts.cloth import sack
from shop.solids import box, floor, lathe, panel, rod, tube

from .dens_front import GOLD

HOLE = (3.6, 1.55, 1.42)          # the middle of the round hole in the house's x and z, and its radius. It is cut off level at the floor, a metre wide there
LOW, HIGH, WALL, BACK = .2, 5., -6.3, -9.65
STEEL, DARK = "#a9b0b2", "#6d7476"


def portal(m, mid, square, ring):
    """The steel wall round the hole, as thick as an arm is long, with its stepped seat and the hinge. Drawn in the frame of the oxblood wall."""
    x0, z0, x1, z1 = square
    _, z, r = HOLE
    outline = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    low = math.acos((z - LOW) / r)
    a = np.linspace(-math.pi / 2 + low, 1.5 * math.pi - low, 44)
    around = [(mid + r * math.cos(t), z + r * math.sin(t)) for t in a]
    for side, y in ((1, -.12), (-1, .5)):
        fan(m, outline, around, y, side)
    for q, s in zip(zip(around, around[1:]), around):          # the seat, in two steps
        (ax, az), (bx, bz) = q
        m.quads("steel", [[(ax, -.12, az), (bx, -.12, bz), (bx, .5, bz), (ax, .5, az)]], tint=STEEL)
    box(m, "tread", (mid - .7, -.45, LOW), (mid + .7, .5, LOW + .012), bevel=0, hide="b", tint="#7b8184")
    for (a0, b0), (a1, b1) in (((x0, z0), (x0, z1)), ((x1, z1), (x1, z0))):
        m.quads("steel", [[(a0, 0, b0), (a0, -.12, b0), (a1, -.12, b1), (a1, 0, b1)]], tint=DARK)
    m.quads("steel", [[(x0, -.12, z1), (x1, -.12, z1), (x1, 0, z1), (x0, 0, z1)]], tint=DARK)
    with m.facing((mid, -.12, z), (1, 0, 0), (0, 0, 1)):
        for k in range(28):
            t = -math.pi / 2 + low + .12 + (2 * math.pi - 2 * low - .24) * k / 27
            lathe(m, "steel", [(.034, 0), (.034, .012), (.015, .024), (0, .026)], (r + .13) * math.cos(t), (r + .13) * math.sin(t), seg=7, limit=50, tint="#cdd3d4")
    hinge(m, mid - r - .2, z)


def fan(m, outline, around, y, side):
    """A flat sheet with a round hole that is open at the foot: every piece runs from the hole to the edge of the sheet."""
    x0, z0, x1, z1 = outline[0][0], outline[0][1], outline[2][0], outline[2][1]
    mid, z = (x0 + x1) / 2, HOLE[1]

    def rim(p):
        dx, dz = p[0] - mid, p[1] - z
        t = min((((x1 if dx > 0 else x0) - mid) / dx) if abs(dx) > 1e-6 else 9e9, (((z1 if dz > 0 else z0) - z) / dz) if abs(dz) > 1e-6 else 9e9)
        return mid + dx * t, z + dz * t
    corners = [(x1, z1), (x0, z1), (x1, z0), (x0, z0)]
    flat = []
    for p, q in zip(around, around[1:]):
        a, b = rim(p), rim(q)
        flat.append([p, a, b, q])
        if abs(a[0] - b[0]) > 1e-6 and abs(a[1] - b[1]) > 1e-6:          # the edge turns a corner here
            c = min(corners, key=lambda c: math.dist(c, a) + math.dist(c, b))
            flat.append([a, c, b, b])
    for quad in flat:
        q = [(x, y, v) for x, v in (quad if quad[2] != quad[3] else quad[:3])][::side]
        m.put("steel", q, [(0, 1, 2), (0, 2, 3)][:len(q) - 2], [(0, -side, 0.)] * len(q), tint=STEEL)


def hinge(m, x, z):
    """Two arms as thick as a leg on a post of steel."""
    rod(m, "steel", (x, -.25, z - .95), (x, -.25, z + .95), .085, 12, tint="#c3c9ca")
    for s in (-.55, .55):
        box(m, "steel", (x - .12, -.36, z + s - .14), (x + .18, -.1, z + s + .14), bevel=.03, tint=DARK)
        lathe(m, "brass", [(.1, z + s - .15), (.11, z + s - .13), (.11, z + s + .13), (.1, z + s + .15)], x, -.25, seg=12, tint=GOLD)


def vault(m):
    """The open door, and the room: boxes on two walls, a cage of shelves with the money, bags, and a trolley the robbers began to load."""
    x, z, r = HOLE
    with m.at(x + r + .2, WALL + .25, z, turn=14):
        leaf(m, r)
    x0, x1 = -.8, 8.65
    floor(m, "tread", [(x0, BACK), (x1, BACK), (x1, WALL - .5), (x0, WALL - .5)], LOW, cut=1.6, tint="#8b8f90")
    with m.along((x0, BACK), (x0, WALL - .5)):
        safes(m, .12, 2.8)
    with m.along((x1, BACK), (x0, BACK)):
        safes(m, .1, 5.2), safes(m, 5.3, 9.3)
        panel(m, "concrete", [(0, 2.6), (x1 - x0, 2.6), (x1 - x0, HIGH), (0, HIGH)], tint="#9d9b94", cut=1.5)
    with m.along((x1, WALL - .5), (x1, BACK)):
        panel(m, "concrete", [(0, LOW), (2.85, LOW), (2.85, HIGH), (0, HIGH)], tint="#9d9b94", cut=1.5)
    with m.along((x0, BACK), (x0, WALL - .5)):
        panel(m, "concrete", [(0, 2.6), (2.85, 2.6), (2.85, HIGH), (0, HIGH)], tint="#9d9b94", cut=1.5)
    for a, b in ((x0, x - 1.9), (x + 1.9, x1)):
        m.quads("concrete", [[(a, WALL - .5, LOW), (b, WALL - .5, LOW), (b, WALL - .5, HIGH), (a, WALL - .5, HIGH)]], tint="#9d9b94")
    m.quads("concrete", [[(x - 1.9, WALL - .5, 3.5), (x + 1.9, WALL - .5, 3.5), (x + 1.9, WALL - .5, HIGH), (x - 1.9, WALL - .5, HIGH)]], tint="#9d9b94")
    box(m, "steel", (x0, BACK, LOW), (x0 + .07, BACK + .07, 2.6), bevel=0, hide="lktb", tint="#3b3f41")          # the post where the two walls of boxes meet
    shelf(m, 7.4, -9.05), loot(m, 3.1, -8.2)
    box(m, "led", (2.2, -8.3, 4.1), (5., -8.1, 4.14), bevel=0, tint="#eaf4ff"), box(m, "steel", (2.1, -8.35, 4.14), (5.1, -8.05, 4.2), bevel=.01, tint=DARK)
    for px in (2.3, 4.9):
        rod(m, "steel", (px, -8.2, 4.18), (px, -8.2, HIGH), .008, 5, end="none", tint=DARK)


def leaf(m, r):
    """The door itself, swung open: its middle r + .2 to the right of the hinge, its inner face with the bolts turned to the hall."""
    with m.facing((r + .2, 0, 0), (-1, 0, 0), (0, 0, 1)):
        lathe(m, "steel", [(0, -.2), (r * .7, -.2), (r - .06, -.16), (r + .05, -.1), (r + .05, .02), (r - .03, .05), (r - .05, .17), (r - .11, .2), (r - .11, .3), (r - .2, .33), (r - .24, .3), (0, .3)], seg=40, limit=40, tint=STEEL)
        for k in range(16):
            a = k * math.pi / 8
            c, s = math.cos(a), math.sin(a)
            rod(m, "chrome", (c * (r - .4), s * (r - .4), .36), (c * (r - .03), s * (r - .03), .25), .036, 8, tint="#dfe4e5")
        lathe(m, "brass", [(.98, .3), (.98, .335), (.9, .345), (.9, .3)], seg=32, limit=50, tint=GOLD)
        lathe(m, "glass", [(.9, .34), (0, .34)], seg=24, tint=(.5, .6, .6), fade=.2)
        lathe(m, "brass", [(.17, .3), (.17, .37), (.1, .38), (.1, .41), (0, .41)], seg=16, limit=40, tint=GOLD)          # the works under glass: one big wheel, four bars, four locks
        for k in range(24):
            a = k * math.pi / 12
            box(m, "brass", (.3 * math.cos(a) - .02, .3 * math.sin(a) - .02, .3), (.3 * math.cos(a) + .02, .3 * math.sin(a) + .02, .33), bevel=0, hide="b", tint=GOLD)
        lathe(m, "brass", [(.3, .3), (.3, .332), (0, .332)], seg=28, limit=40, tint="#a8833a")
        for k in range(8):
            c, s = math.cos(k * math.pi / 4), math.sin(k * math.pi / 4)
            rod(m, "steel", (.16 * c, .16 * s, .335), (.88 * c, .88 * s, .335), .02, 6, tint="#dfe4e5")
            if k % 2:
                box(m, "steel", (.62 * c - .09, .62 * s - .09, .3), (.62 * c + .09, .62 * s + .09, .36), bevel=.01, hide="b", tint=DARK)
    with m.facing((r + .2, 0, 0), (1, 0, 0), (0, 0, 1)):          # the outer side, for who walks round it
        a = np.linspace(0, 2 * math.pi, 21)
        tube(m, "brass", [(.34 * math.cos(t), .34 * math.sin(t), .42) for t in a], .02, 6, tint=GOLD), rod(m, "brass", (0, 0, .2), (0, 0, .44), .04, 9, tint=GOLD)
        for t in np.arange(0, 6.28, 1.2566):
            rod(m, "brass", (0, 0, .41), (.42 * math.cos(t), .42 * math.sin(t), .42), .014, 5, tint=GOLD)
    for s in (-.55, .55):
        box(m, "steel", (0, -.16, s - .09), (.75, -.02, s + .09), bevel=.02, tint=DARK)


def safes(m, x0, x1, z0=LOW, z1=2.6):
    """A wall of numbered boxes, some forced."""
    n, rows = max(1, round((x1 - x0) / .46)), 9
    w, h = (x1 - x0) / n, (z1 - z0) / rows
    panel(m, "steel", [(x0 - .1, z0), (x1 + .1, z0), (x1 + .1, z1), (x0 - .1, z1)], tint="#3b3f41", cut=1.5)
    for k in range(n):
        for j in range(rows):
            x, z = x0 + w * k, z0 + h * j
            if m.chance(.09):
                with m.at(x + .01, -.015, z, turn=-m.rnd(40, 115)):
                    box(m, "steel", (0, -.012, .008), (w - .02, .0, h - .008), bevel=0, tint="#a3a8a2")
                continue
            box(m, "steel", (x + .008, -.016, z + .008), (x + w - .008, 0, z + h - .008), bevel=0, hide="f", tint="#a3a8a2", vary=.06)
            box(m, "brass", (x + w * .5 - .018, -.024, z + h * .35), (x + w * .5 + .018, -.016, z + h * .65), bevel=0, hide="f", tint=GOLD)


def shelf(m, x, y):
    """Shelves of wire with money on them, in blocks as the counting machine leaves it."""
    for sx in (-.9, .9):
        for sy in (-.3, .3):
            rod(m, "steel", (x + sx, y + sy, LOW), (x + sx, y + sy, 2.3), .016, 6, tint="#c3c9ca")
    for k, z in enumerate((.45, 1.05, 1.65, 2.2)):
        box(m, "steel", (x - .9, y - .3, z), (x + .9, y + .3, z + .025), bevel=0, tint="#8b9092")
        for j in range((7, 9, 5, 3)[k]):
            bundle(m, x - .74 + .18 * j, y + .1, z + .025, 90 + m.rnd(-5, 5), m.pick((2, 3, 4)))


def bundle(m, x, y, z, turn=0., high=1):
    """Notes in bands, so many high, two deep."""
    with m.at(x, y, z, turn=turn):
        for k in range(high):
            with m.at(m.rnd(-.01, .01), m.rnd(-.008, .008), .034 * k, turn=m.rnd(-4, 4)):
                box(m, "smooth", (-.078, -.033, .001), (.078, .033, .033), bevel=0, hide="b", tint=m.pick(("#a9b893", "#9fb08c", "#b3bd9a")))
                box(m, "smooth", (-.016, -.0345, .0), (.016, .0345, .0342), bevel=0, hide="b", tint=m.pick(("#f0ead8", "#d9b23c", "#b55a4a")))


def loot(m, x, y):
    """A flat trolley half loaded, canvas bags, and notes on the floor."""
    with m.at(x, y, LOW, turn=18):
        box(m, "ply", (-.6, -.36, .18), (.6, .36, .22), bevel=.006), box(m, "steel", (-.6, -.37, .16), (.6, .37, .18), bevel=0, tint=DARK)
        for sx in (-.45, .45):
            for sy in (-.28, .28):
                with m.at(sx, sy, .08, tip=90):
                    lathe(m, "rubber", [(0, -.02), (.075, -.02), (.08, 0), (.075, .02), (0, .02)], seg=10, tint="#2b2b2b")
        tube(m, "steel", [(-.62, -.3, .2), (-.72, -.3, .95), (-.72, .3, .95), (-.62, .3, .2)], .016, 7, tint="#c3c9ca")
        for k in range(18):
            bundle(m, -.42 + .18 * (k % 6), -.22 + .2 * (k // 6), .22, 90 + m.rnd(-6, 6), m.pick((2, 4, 5)))
    for k, (dx, dy, t) in enumerate(((1.3, .1, 20), (1.55, -.5, 80), (-1.3, -.6, 130))):
        sack(m, x + dx, y + dy, LOW, .55, .4, .3, t, "#cabf9f", "plain")
    for k in range(26):
        a, d = m.rnd(0, 360), m.rnd(.5, 1.7)
        with m.at(x + .5 + d * math.cos(a), y + .6 + d * .7 * math.sin(a), LOW + .003 + .0004 * k, turn=a * 50):
            m.quads("smooth", [[(-.078, -.033, 0), (.078, -.033, 0), (.078, .033, 0), (-.078, .033, 0)]], tint="#a9b893")
