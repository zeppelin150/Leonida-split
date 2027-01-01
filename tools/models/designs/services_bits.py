"""What the services files share: small rooms behind open doors, heaps of boxes, strips of old concrete."""
import numpy as np

from parts import yard_more
from shop.solids import box, floor, lathe

CARD = ("#c9a877", "#bf9c69", "#d3b485", "#b38f5f", "#dccaa6")          # what removal men pack things in


def shell(m, half, y0, y1, high, tint="#b5b0a3", stuff="block", ground="cement", z=.02, door=None):
    """The inside of a small room open to -y: three walls, a floor, a ceiling. half is half its width, door half the width of the way in, if that is narrower."""
    a, b, c, d = (-half, y0), (half, y0), (half, y1), (-half, y1)
    up = lambda p, q: [(*p, z), (*q, z), (*q, high), (*p, high)]
    m.quads(stuff, [up(c, b), up(a, d), up(d, c)], tint=tint)
    if door:
        m.quads(stuff, [up((-door, y0), a), up(b, (door, y0))], tint=tint)
    floor(m, ground, [a, b, c, d], z + .008)
    floor(m, stuff, [a, b, c, d], high, flip=True, tint=tint)


def box_heap(m, x0, y0, x1, y1, high, z=.03, much=.8):
    """Cartons stacked against the back of a room from x0 to x1, lower towards the door at y0. 12 triangles each and 2 for its tape."""
    y = y1
    while y > y0 + .35:
        deep, x = m.rnd(.42, .6), x0
        top = high * (.45 + .55 * (y - y0) / (y1 - y0))
        while x < x1 - .3:
            wide, at = min(m.rnd(.38, .75), x1 - x), z
            while at < z + top - .15 and (at == z or m.chance(much + .15)):
                tall = m.rnd(.28, .5)
                carton(m, x, y - deep, at, x + wide - .02, y - .02, at + tall)
                at += tall + .003
            x += wide
        y -= deep


def carton(m, x0, y0, z0, x1, y1, z1, hung=False):
    """A removal carton with a strip of tape over its top and down its front. hung: one sees it from below. Board is drawn as tinted concrete, which has no grain."""
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, z0, turn=m.rnd(-4, 4)):
        a, b, h = (x1 - x0) / 2, (y1 - y0) / 2, z1 - z0
        box(m, "concrete", (-a, -b, 0), (a, b, h), 0, hide="" if hung else "b", tint=m.pick(CARD), vary=.08)
        t, y, top = .03, -b - .0008, h + .0008
        m.quads("plastic", [[(-t, y, h * .55), (t, y, h * .55), (t, y, top), (-t, y, top)], [(-t, y, top), (t, y, top), (t, b, top), (-t, b, top)]], tint="#8f6d42")


def ground_strip(m, half, y0, y1, age, z=.05, low=-.35):
    """Old concrete along a wall from y0 to y1, its edge going down into the ground."""
    yard_more.slab(m, 2 * half, y1 - y0, z, 0, (y0 + y1) / 2, 3., cracked=age, stained=0)
    for (ax, ay), (bx, by) in (((half, y1), (-half, y1)), ((half, y0), (half, y1)), ((-half, y1), (-half, y0))):
        with m.along((ax, ay), (bx, by)):
            long = float(np.hypot(bx - ax, by - ay))
            line = ((-.008, low), (-.008, z - .06), (.003, z - .037))          # clear of the slabs, whose edges run a little askew, then in to the dirt in the joints
            m.quads("concrete", [[(0, a, b), (long, a, b), (long, c, d), (0, c, d)] for (a, b), (c, d) in zip(line, line[1:])], tint="#a8a296")


def stripe(m, x0, z0, x1, z1, tint, y=-.004, stuff="paint", piece=2.):
    """A painted band on a wall, in lengths short enough for dirt to lie on."""
    xs = np.linspace(x0, x1, max(1, round((x1 - x0) / piece)) + 1)
    m.quads(stuff, [[(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)] for a, b in zip(xs, xs[1:])], tint=tint)
    rim = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    m.quads(stuff, [[(a[0], .001, a[2]), (b[0], .001, b[2]), b, a] for a, b in zip(rim, rim[1:] + rim[:1])], tint=tint)          # or one looks behind it at a corner


def hasp(m, x, y, z):
    """A slide bolt with a padlock on a door whose face is at y. 30 triangles."""
    box(m, "steel", (x - .11, y - .022, z - .022), (x + .07, y, z + .022), 0, hide="f", tint="silver"), box(m, "steel", (x - .03, y - .05, z - .085), (x + .03, y - .02, z - .012), 0, tint="#b08d3c")
    box(m, "steel", (x - .55, y - .05, z - .012), (x - .37, y - .03, z + .012), 0, tint="charcoal")


def ball(m, stuff, at, r, rows=6, seg=10, **look):
    """A ball about a point."""
    a = np.linspace(-np.pi / 2, np.pi / 2, rows + 1)
    with m.at(*map(float, at)):
        lathe(m, stuff, [(max(float(np.cos(t)) * r, 0), float(np.sin(t)) * r) for t in a], seg=seg, **look)


def hamper(m, x, y, z, turn=0., tint="#d8dedf"):
    """A plastic laundry basket heaped with somebody's washing."""
    with m.at(x, y, z, turn=turn):
        box(m, "plastic", (-.3, -.2, .004), (.3, .2, .26), .03, hide="b", tint=tint)
        lathe(m, "canvas", [(.27, .0), (.2, .1), (.09, .15), (0, .16)], 0, 0, .22, seg=8, tint=m.pick(("#c9785e", "#8fb3b8", "#e8e2d2")))
