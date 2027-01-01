"""What the gun rooms of Fort Zachary show: the stores, the map table, the sick bay, the gunners' tools, powder, chairs for the ghost walk, and the cats."""
import numpy as np

from parts import animals, furniture_light, lamps, signs
from parts.props import prop
from shop.solids import beam, box, lathe, post, rod, tube

from .lm_forts_guns import balls
from .lm_forts_zach_plan import FLOOR, LEFT, RISING, SEA, SLANT

NAVY, OAK = "#2b3a55", "#8a715a"


def draw(m):
    """Each room is drawn about the middle of its floor, its arch to the yard at y = -2.4."""
    for side, count, rooms in ((SEA, 8, {0: tools, 2: stores, 3: cats, 5: maps, 7: shot}), (SLANT, 3, {1: powder}), (LEFT, 4, {0: shot, 3: sickbay}), (RISING, 3, {0: talk, 2: powder})):
        with side.yard(m, FLOOR):
            for j, (x, _) in enumerate(side.mids(count)):
                if j in rooms:
                    with m.at(x, 2.4, 0):
                        rooms[j](m)
    with SEA.yard(m, FLOOR):
        mids = [x for x, _ in SEA.mids(8)]
        for x, t in ((mids[1], "1"), (mids[4], "4"), (mids[6], "6")):
            with m.at(x + 2.2, 0, 1.55):
                signs.lettered(m, [("ROOM " + t, "stencil", "white", 0, 0, .4, .1)], .5, .2, tint=NAVY, age=.4)


def stores(m):
    for x, y in ((-1.2, 1.1), (-.6, 1.5), (-1.25, .4), (-.85, .8)):
        prop(m, "barrel", x, y, 0, m.rnd(0, 360), light=True)
    for j in range(7):
        beam(m, "bare", (.5 + .16 * (j % 4), -1.4, .05 + .11 * (j // 4)), (.5 + .16 * (j % 4) + m.rnd(-.05, .05), 1.6, .05 + .11 * (j // 4)), .15, .1, bevel=.005, vary=.15)
    lamps.bulb(m, 0, 0, 2.95, .035, .4)


def maps(m):
    furniture_light.table(m, 0, .2, 0, 2., 1., tint="#6a4a38")
    box(m, "paint", (-.85, -.2, .76), (.85, .6, .775), 0, tint="#d9cba8")
    for x, y, turn in ((-1.35, .2, 90), (1.35, .3, -80), (-.3, 1.15, 180)):
        furniture_light.chair(m, x, y, 0, turn, "white", "folding")
    lamps.bulb(m, 0, .2, 2.95, .035, .7)


def cats(m):
    """The family that came with the fort, and the crate that somebody cut a door in for it."""
    animals.cat(m, .9, -1.1, 0, 130), animals.cat(m, 1.3, -.5, 0, 20)
    prop(m, "crate_wood", -1., 1.2, 0, 12, light=True), prop(m, "barrel", -.1, 1.5, 0, 40, light=True)
    lathe(m, "gloss", [(0, 0), (.08, 0), (.11, .05), (.1, .05), (.07, .012), (0, .012)], .5, -.5, 0, 10, tint="#7fa3b8")


def powder(m):
    """Kegs of powder lying on a rack of oak, chocked, copper hoops on them."""
    for y in (.45, 1.35):
        beam(m, "bare", (-1.45, y, .1), (1.45, y, .1), .14, .16, bevel=.01, tint=OAK)
    for row, (z, n) in enumerate(((.45, 5), (.9, 4), (1.35, 2))):
        for j in range(n):
            keg(m, (j - (n - 1) / 2) * .55 - .27 * (row == 2), .9, z)
    with m.at(1.25, -1.1, 0, turn=-24):
        lectern(m, "THE POWDER", ("COPPER HOOPS. IRON ONE SPARKS", "ONE PIPE WAS ENOUGH"))


def keg(m, x, y, z, r=.25):
    """A keg lying with its head to the yard. 90 triangles."""
    with m.at(x, y, z, tip=90):
        lathe(m, "bare", [(0, -.36), (r * .82, -.36), (r, -.1), (r, .1), (r * .82, .36), (0, .36)], seg=10, limit=50, tint=OAK, vary=.12)
        for h in (-.24, .24):
            wide = [(r * (1 - .18 * (abs(h + d) - .1) / .26) + out, h + d) for d, out in ((-.03, .0), (-.026, .007), (.026, .007), (.03, .0))]
            lathe(m, "brass", wide, seg=10, limit=50, tint="#9a6a42")


def lectern(m, head, lines):
    """A slanting board on one post, low enough for children."""
    post(m, "paint", 0, 0, 0, .86, .08, tint="#5c4a3c")
    with m.at(0, -.06, .92, tip=-52):
        rows = [(head, "slab", "white", 0, .12, .62, .08)] + [(t, "block", "white", 0, -.02 - .09 * j, .62, .045) for j, t in enumerate(lines)]
        signs.lettered(m, rows, .74, .42, tint=NAVY, rim="white", age=.3, back=True)


def shot(m):
    """Balls of three sizes, and a grate on which they were made red hot."""
    balls(m, -.8, 1.1, 0, 3, .15), balls(m, .7, 1.2, 0, 2, .19)
    for x in np.linspace(-1.3, -.2, 7):
        beam(m, "iron", (x, -1.2, .32), (x, -.2, .32), .04, .05, bevel=0, tint="#4a3a33")
    for x in (-1.3, -.2):
        for y in (-1.15, -.25):
            post(m, "iron", x, y, 0, .3, .05, bevel=0, tint="#4a3a33")


def tools(m):
    """What a gun's crew worked with, on a rack against the side: rammer, sponge, worm and two handspikes; buckets under them."""
    for z in (.5, 1.45):
        beam(m, "bare", (-1.66, -1.1, z), (-1.66, 1.3, z), .07, .1, bevel=.006, tint="#5c4a3c")
    for k, (r, long) in enumerate(((.1, .16), (.12, .3), (.05, .2), (.03, .05), (.03, .05))):
        y, high = -.9 + .48 * k, 2.15 - .15 * (k > 2)
        rod(m, "bare", (-1.45, y, .02), (-1.57, y, high), .024, 6, tint="#b59a74")
        rod(m, "canvas" if k == 1 else "dark", (-1.57 + .0, y, high), (-1.59, y, high + long), r, 9, tint="#cfc3a8" if k == 1 else "#8a715a")
    for y in (-.5, .1, .7):
        bucket(m, -1.05, y, 0)
    with m.at(1.2, -1.2, 0, turn=-20):
        lectern(m, "A CREW OF SEVEN", ("SPONGE LOAD RAM RUN OUT", "ONE SHOT EVERY TWO MINUTES"))


def bucket(m, x, y, z, tint="#8f3a33"):
    """A fire bucket full of sand."""
    lathe(m, "gloss", [(.0, 0), (.1, 0), (.15, .27), (.158, .28), (.145, .28), (.135, .22), (0, .22)], x, y, z, 10, limit=50, tint=tint, vary=.05)
    t = np.linspace(-1, 1, 7)
    tube(m, "iron", [(x + .15 * a, y, z + .27 + .0 - .11 * (1 - a * a) ** .5) for a in t], .007, 4, end="none", tint="#2a2625")


def sickbay(m):
    """Three cots under grey blankets from the year of the fever, a basin on a stand."""
    for j, x in enumerate((-1.15, 0, 1.15)):
        for s in (-1, 1):
            beam(m, "bare", (x + s * .36, -.2, .42), (x + s * .36, 1.7, .42), .05, .07, bevel=0, tint=OAK)
            for y in (0, 1.5):
                beam(m, "bare", (x + s * .36, y - .22, 0), (x - s * .1, y + .22, .44), .045, .05, bevel=0, tint=OAK)
        box(m, "canvas", (x - .36, -.2, .42), (x + .36, 1.7, .46), .012, tint="#cfc3a8", cut=.5)
        box(m, "canvas", (x - .385, -.225, .435), (x + .38, .95 + .25 * (j == 1), .5), .02, tint=("#7d8288", "#6f6a62", "#7d8288")[j], cut=.4)
        box(m, "canvas", (x - .27, 1.3, .47), (x + .27, 1.64, .58), .045, tint="#dcd6c6")
    with m.at(1.1, -1.4, 0, turn=-20):
        lectern(m, "THE SICK BAY", ("FEVER CAME WITH THE RAINS", "NOBODY THOUGHT OF THE FLIES"))


def talk(m):
    """Chairs before a sheet, where the ghost walk begins, a lantern on a box."""
    for x in (-.8, 0, .8):
        for y in (-1.1, -.2):
            furniture_light.chair(m, x + m.rnd(-.07, .07), y, 0, m.rnd(-9, 9), "white", "folding")
    beam(m, "bare", (-1.25, 1.9, 2.1), (1.25, 1.9, 2.1), .04, .04, bevel=0, tint=OAK)
    for s in (-1, 1):
        beam(m, "bare", (s * 1.2, 1.9, 0), (s * 1.2, 1.9, 2.1), .04, .04, bevel=0, tint=OAK)
    u, v = np.meshgrid(np.linspace(-1.15, 1.15, 9), np.linspace(.35, 2.08, 5))
    p = np.stack([u, 1.87 + .03 * np.sin(7 * u) * (2.1 - v), v], -1)
    m.grid("canvas", p, None, p[..., (0, 2)], tint="#d9d6cc")
    prop(m, "crate_wood", -1.2, .9, 0, 20, light=True)
