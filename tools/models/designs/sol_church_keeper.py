"""The keeper's side of Candy Light: a butter-yellow cottage with a limewashed roof that drinks the rain, a yard full of what he grows, and his bees, who live in five small lighthouses with
red and white rooms. Their honey is sold from a shelf at the gate with a tin for the money."""
import math

import numpy as np

from parts import doors, fittings, furniture_light, gardens, household, lamps, masonry, plants_more, porch, roofs, signs, walls, wear, windows
from shop.solids import beam, box, floor, lathe, panel, rod

CHERRY, WHITE, BUTTER, GREEN = "#c8201f", "#f4f1e8", "#efcf74", "#24503f"
X0, X1, Y0, Y1, FRONT = -2.25, 4.25, 3.3, 8.9, 10.3             # the cottage's ends, its back and front walls, and the edge of its porch
FLOOR, TOP, RIDGE = .5, 2.75, 4.62
MID, DOOR = (Y0 + Y1) / 2, .2                                   # where its ridge runs, and the middle of its door
RISE = (RIDGE - TOP) / (MID - Y0)


def draw(m):
    cottage(m)
    roof(m)
    chimney(m)
    veranda(m)
    yard(m)
    bees(m)
    store(m)


def cottage(m):
    """Blocks of soft reef stone under so many coats of yellow that the corners have gone round."""
    m.under = "spallraw"
    look = dict(trim="white", case="band", shutters="louvre", shade=GREEN, room="home")
    win = lambda shut="", plain=True: windows.Window(.9, 1.2, "sash", (2, 2), shut=shut, plain=plain, pitch=.07, **look)
    door = doors.Door(.95, 2.05, tint="#3f7a63", trim="white")
    sides = (((X1, Y1), (X0, Y1), [(1.3, .78, win("", False)), (X1 - DOOR, .06, door), (5.45, .78, win("", False))], 0), ((X0, Y1), (X0, Y0), [(1.25, .78, win("l")), (4.35, .78, win("r"))], RIDGE - TOP),
             ((X0, Y0), (X1, Y0), [(5.2, .78, win("lr"))], 0), ((X1, Y0), (X1, Y1), [(1.5, .78, win()), (4.1, .78, win("r"))], RIDGE - TOP))
    for a, b, things, rise in sides:
        far = math.dist(a, b)
        with m.along(a, b):
            shape = [(0, -.5), (far, -.5), (far, TOP + .09), (far / 2, TOP + .09 + rise), (0, TOP + .09)] if rise else [(0, -.5), (far, -.5), (far, TOP + .09), (0, TOP + .09)]
            walls.render(m, shape, [u.hole(x, FLOOR + z) for x, z, u in things], BUTTER, "smooth", .55)
            for x, z, u in things:
                with m.at(x, 0, FLOOR + z):
                    u.draw(m)
            box(m, "smooth", (-.05, -.05, -.5), (far + .05, 0, FLOOR - .04), bevel=.02, hide="fb", tint="#e9e1cd")
            if rise and a[0] > 0:
                fittings.vent(m, far / 2, 0, TOP + 1.05, .4, .4, "louvre", GREEN)


def roof(m):
    """Slabs of limestone in steps, white as sugar, and the gutters that lead every drop to the tank."""
    over, e = .3, .28
    low = TOP - RISE * over + .1
    x0, x1, top = X0 - e, X1 + e, RIDGE + .1
    planes = [[(x1, Y1 + over, low), (x0, Y1 + over, low), (x0, MID, top), (x1, MID, top)], [(x0, Y0 + .02, TOP + .1), (x1, Y0 + .02, TOP + .1), (x1, MID, top), (x0, MID, top)]]
    for q in planes:
        roofs.cover(m, "stepped", q, tint="#f6f3ea", step=.34, rise=.055)
    for x, s in ((x0, -1), (x1, 1)):                                           # its thickness, seen from the ends
        q = [(x, Y1 + over, low), (x, MID, top), (x, Y0 + .02, TOP + .1)]
        for a, b in zip(q, q[1:]):
            beam(m, "smooth", (x + s * .02, a[1], a[2] - .05), (x + s * .02, b[1], b[2] - .05), .07, .24, up=(0, 0, 1), bevel=0, tint="#eae4d4")
        inner = X0 + .01 if s < 0 else X1 - .01
        for a, b in zip(q, q[1:]):
            f = [(x, a[1], a[2] - .16), (inner, a[1], a[2] - .16), (inner, b[1], b[2] - .16), (x, b[1], b[2] - .16)]
            m.quads("smooth", [f if s < 0 else f[::-1]], tint="#dcd5c4")
    box(m, "smooth", (x0, MID - .17, top - .09), (x1, MID + .17, top + .09), bevel=.03, tint="#f6f3ea")
    box(m, "smooth", (x0 + .005, Y1 + over - .07, low - .155), (x1 - .005, Y1 + over - .004, low + .01), 0, tint="#eae4d4"), box(m, "smooth", (x0 + .005, Y0 - .07, TOP - .06), (x1 - .005, Y0 + .05, TOP + .085), 0, tint="#eae4d4")
    f = [(X1, Y1 - .01, low + .05), (X0, Y1 - .01, low + .05), (x0, Y1 + over, low - .0), (x1, Y1 + over, low - .0)]
    m.quads("smooth", [f], tint="#dcd5c4")


def chimney(m):
    """Two steps of white stack against the end wall, for the one week of the year when there is a fire."""
    y = MID
    for lo, hi in (((X0 - .62, y - .6, -.4), (X0, y + .6, 1.5)), ((X0 - .5, y - .46, 1.5), (X0 + .1, y + .46, 3.2)), ((X0 - .44, y - .32, 3.2), (X0 + .2, y + .32, 5.5))):
        box(m, "smooth", lo, hi, bevel=.035, hide="b", tint="#f1ece0", vary=.02)
    for z, lo, hi, by in ((1.5, .62, .6, .03), (3.2, .5, .46, .03), (5.5, .44, .32, .06)):
        box(m, "smooth", (X0 - lo - by, y - hi - by, z - .02), (X0 + (.2 if z > 5 else 0) + by * (z > 5), y + hi + by, z + .09), bevel=.02, tint="#f6f3ea")
    for s in (-1, 1):
        lathe(m, "terracotta", [(.1, 0), (.085, .3), (.1, .32), (.06, .32), (.06, .1)], X0 - .12, y + s * .15, 5.58, 10, limit=50)
    with m.along((X0 - .44, y + .32), (X0 - .44, y - .32)):
        wear.stain(m, "soot", .32, 5.45, .5, 1.5, .7, -.002)


def veranda(m):
    """A porch no deeper than a rocking chair, its roof on four posts, and the lens of the old light as a door stop."""
    porch.deck(m, X0 + .2, Y1, X1 - .2, FRONT, FLOOR, "y", "dock", edge=True, age=.5)
    posts = (X0 + .32, DOOR - .84, DOOR + .84, X1 - .32)                              # the middle two on either side of the door
    low, high = 2.24, 2.53
    for x in posts:
        box(m, "smooth", (x - .2, FRONT - .36, -.4), (x + .2, FRONT - .03, FLOOR - .06), bevel=.02, hide="b", tint="#e9e1cd")
        porch.column(m, x, FRONT - .18, FLOOR, low - .1, "chamfer", .12, "white")
    beam(m, "gloss", (X0 + .15, FRONT - .18, low - .03), (X1 - .15, FRONT - .18, low - .03), .12, .15, bevel=.01, tint="white")
    q = [(X1 - .02, FRONT + .16, low), (X0 + .02, FRONT + .16, low), (X0 + .02, Y1 + .02, high), (X1 - .02, Y1 + .02, high)]
    roofs.cover(m, "crimp", q, tint="#c8201f", age=.55)
    under = [(a, b, c - .05) for a, b, c in q]
    m.quads("gloss", [under[::-1]], tint="haint")
    for a, b in zip(q, q[1:] + q[:1]):          # towards the house too: from beside it one sees up between the two
        m.quads("gloss", [[(*a[:2], a[2] - .05), (*b[:2], b[2] - .05), b, a]], tint="white")
    for a, b in ((X0 + .2, posts[1] - .0), (posts[2], X1 - .2)):
        for h in (.42, .8):
            beam(m, "gloss", (a, FRONT - .18, FLOOR + h), (b, FRONT - .18, FLOOR + h), .05, .05, bevel=.006, tint="white")
        beam(m, "gloss", (a + .1, FRONT - .18, FLOOR + .1), (b - .1, FRONT - .18, FLOOR + .76), .035, .035, bevel=0, tint="white"), beam(m, "gloss", (b - .1, FRONT - .18, FLOOR + .1), (a + .1, FRONT - .18, FLOOR + .76), .035, .035, bevel=0, tint="white")
    mid = (posts[1] + posts[2]) / 2
    for k in range(2):
        box(m, "stone", (mid - .85 - .08 * k, FRONT - .05 + .3 * k, -.4), (mid + .85 + .08 * k, FRONT + .3 + .3 * k, FLOOR - .17 * (k + 1)), bevel=.02, hide="b", tint="#d8cfba", vary=.05)
    furniture_light.rocker(m, X1 - 1., Y1 + .62, FLOOR, 160, "white", "coral")
    household.crate(m, X1 - 1.7, Y1 + .32, FLOOR, 8)
    with m.at(X0 + .8, Y1 + .55, FLOOR):
        gardens.potted(m, "fern", "clay", plain=True)
    household.trap_float(m, X0 + .5, FRONT - .2, 1.82, ("red", "white"), light=True)
    lamps.onion_lantern(m, mid + 1.5, Y1 + .55, high - .17, drop=.12, size=.9)


# the yard --------------------------------------------------------------------------------------------------------------------

EDGE = (-6.6, -5.3, 6.6, 10.2)
GATE = -4.3


def yard(m):
    """A low white wall with a round coping, a path of broken shell from the gate to the step and on to the tower, a sea grape that has leaned on the wall for sixty years."""
    x0, y0, x1, y1 = EDGE
    runs = (((GATE - .8, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (X1 - .1, y1)), ((X0 + .1, y1), (GATE + .8, y1)))
    for a, b in runs:
        far = math.dist(a, b)
        with m.along(a, b):
            wall(m, far)
    posts(m)
    masonry.flags(m, (GATE - .55, .2, GATE + .55, y1 + .15), .035, plain=True, bed="#d9cfb9", paints=("#e2d9c3", "#d5cab0", "#c9bea6", "#ded3bd"))
    _shell(m)
    _honey(m, 5.45, y1 + .02)
    plants(m)


def wall(m, far):
    """A length of it, both faces, the round top, and its two ends."""
    for y, turn in ((0, 0), (.28, 180)):
        with m.at(0 if not turn else far, y, turn=turn):
            panel(m, "smooth", [(0, -.4), (far, -.4), (far, .78), (0, .78)], cut=1.3, tint=WHITE)
            wear.band(m, "splash", .02, far - .02, 0, .5, .7), wear.band(m, "streaks", .02, far - .02, .78, .45, .5)
            wear.patches(m, "spallraw", .1, far - .1, .05, .7, .14, -.002, cut=.6, low=.3)
    a_ = np.linspace(0, np.pi, 6)
    net = np.array([[(x, .14 - .2 * math.cos(t), .78 + .11 * math.sin(t)) for x in np.linspace(0, far, max(2, round(far / 1.5)))] for t in a_])
    m.grid("smooth", net, tint="#f6f3ea", vary=.02)
    m.quads("smooth", [[(0, .0, .775), (far, .0, .775), (far, -.06, .78), (0, -.06, .78)][::-1]], tint=WHITE)
    m.quads("smooth", [[(0, .28, .78), (0, .34, .78), (far, .34, .78), (far, .28, .78)]], tint=WHITE)
    end = np.concatenate([[(.14, .78), (0., .78), (0., -.4), (.28, -.4), (.28, .78)], [(.14 + .2 * math.cos(t), .78 + .11 * math.sin(t)) for t in a_], [(0., .78)]])
    for x, way in ((0, -1), (far, 1)):
        m.put("smooth", [(x, y, h) for y, h in end], [(0, k, k + 1)[::way] for k in range(1, len(end) - 1)], tint=WHITE)


def posts(m):
    """A block at each corner, and the two at the gate with a small Candy Light on either."""
    x0, y0, x1, y1 = EDGE
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        x, y = x - math.copysign(.14, x), y - math.copysign(.14, y)
        box(m, "smooth", (x - .2, y - .2, -.4), (x + .2, y + .2, .93), bevel=.03, hide="b", tint=WHITE), lathe(m, "smooth", [(.34, .92), (.34, .97), (.1, 1.08), (0, 1.1)], x, y, seg=4, limit=20, first=45, tint="#f6f3ea")
    for s in (-1, 1):
        x = GATE + s * .84
        box(m, "smooth", (x - .24, y1 - .4, -.4), (x + .24, y1 + .1, 1.2), bevel=.03, hide="b", tint=WHITE), box(m, "smooth", (x - .3, y1 - .46, 1.2), (x + .3, y1 + .16, 1.3), bevel=.02, tint="#f6f3ea")
        _hive_lamp(m, x, y1 - .15, 1.3, .62)


def plants(m):
    """What lives on shell, salt and the water from the washing-up."""
    y1 = EDGE[3]
    plants_more.tree(m, "seagrape", 3.2, 3.2, x=-4.3, y=-3.5, plain=True)
    for kind, x, y, s in (("croton", 5.7, 9.3, .9), ("hibiscus", -2.95, 9.5, 1.), ("croton", -5.95, 5.6, .9), ("hibiscus", 1.2, -4.5, 1.)):
        plants_more.shrub(m, kind, s * 1.1, s, x=x, y=y, plain=True)
    gardens.tuft(m, "grass", [(m.rnd(-6.2, 6.2), y, 0) for y in (-4.9, -4.7, -4.9, 9.9)] + [(s * 6.2, m.rnd(-4, 10), 0) for s in (-1, 1, -1, 1, -1, 1)], .32)
    gardens.tuft(m, "periwinkle", [(x, y1 + .2, 0) for x in (-1.9, -1.4, -.9, 3.3, 3.8, -6.1, -3.)] + [(-5.1, y, 0) for y in (6.6, 7.1, 3.4)], .28)
    with m.at(-5.85, 8.9, 0):
        gardens.spiky(m, "agave", 1.4, plain=True)


def _shell(m):
    """Broken shell from the beach, raked on Saturdays: it is light to walk on at night and nobody comes over it quietly."""
    x0, y0, x1, y1 = EDGE
    floor(m, "grit", [(x0 + .2, y0 + .2), (x1 - .2, y0 + .2), (x1 - .2, y1 - .1), (x0 + .2, y1 - .1)], .012, cut=2., tint="#e3d8c0")


def _hive_lamp(m, x, y, z, size):
    """A finial in the shape of the tower: the gatepost's, a third of a beehive."""
    with m.at(x, y, z, size=size):
        lathe(m, "smooth", [(.17, 0), (.15, .3)], seg=10, limit=40, tint=CHERRY), lathe(m, "smooth", [(.15, .3), (.13, .6)], seg=10, limit=40, tint=WHITE)
        lathe(m, "smooth", [(.13, .6), (.19, .62), (.19, .67), (.09, .67), (.09, .82), (.14, .83), (.02, 1.), (0, 1.03)], seg=10, limit=40, tint=CHERRY)


def _honey(m, x, y):
    """A shelf on the wall by the gate: seven jars, a tin with a slit, and a price that trusts you."""
    with m.at(x, y, 0, turn=180):
        box(m, "bare", (-.62, -.3, .86), (.62, .02, .9), bevel=.006, tint="#d9c19c")
        for s in (-.5, .5):
            beam(m, "bare", (s, -.02, .6), (s, -.26, .85), .04, .04, bevel=0, tint="#d9c19c")
        for k, a in enumerate(np.linspace(-.52, .28, 7)):
            lathe(m, "gloss", [(.0, 0), (.038, 0), (.04, .1), (.032, .115)], a, -.16 - .05 * (k % 2), .9, 9, limit=40, tint=("#c9801e", "#b56a14", "#d9982e")[k % 3]), lathe(m, "gloss", [(.036, .115), (.036, .135), (0, .14)], a, -.16 - .05 * (k % 2), .9, 9, limit=40, tint=CHERRY)
        box(m, "steel", (.4, -.24, .9), (.55, -.1, 1.04), bevel=.008, tint=GREEN), box(m, "dark", (.44, -.18, 1.035), (.51, -.165, 1.043), 0, tint="black")
        with m.at(0, -.0, 1.38):
            signs.lettered(m, [("HONEY", "slab", CHERRY, 0, .09, .8, .2), ("five a jar, be honest", "script", GREEN, 0, -.12, .84, .1)], 1.04, .5, tint="#f3e6bd", rim=CHERRY, back=True, age=.15)
        for s in (-.4, .4):
            rod(m, "bare", (s, .03, .7), (s, .03, 1.5), .022, 5, tint="#d9c19c")


def bees(m):
    """Five hives along the sunny wall, each a small Candy Light: rooms in red and white by turns, a gallery, a lantern and a red cap."""
    for k, y in enumerate((-1.7, .1, 1.9, 3.7, 5.5)):
        with m.at(5.55, y, 0, turn=90 + m.rnd(-5, 5), lean=m.rnd(-1.5, 1.5)):
            _hive(m, 4 + (k in (1, 3)) + (k == 3), k % 2)
    with m.at(4.95, 7.2, 0, turn=30):                                       # his smoker and hat on a stool
        furniture_light.stool(m, 0, 0, 0, .5, tint="bottle")
        lathe(m, "zinc", [(0, 0), (.06, 0), (.06, .17), (.02, .25), (.012, .25)], -.05, .02, .5, 10, limit=40), box(m, "bare", (.02, -.05, .54), (.09, .09, .68), bevel=.006, tint="#8a5a3a")


def _hive(m, rooms, first):
    for x in (-.2, .2):
        for y in (-.2, .2):
            box(m, "bare", (x - .035, y - .035, 0), (x + .035, y + .035, .3), 0, hide="b", tint="#b9a581")
    box(m, "bare", (-.3, -.42, .3), (.3, .28, .345), bevel=.006, tint="#c8ad80")
    z = .345
    for k in range(rooms):
        w = .262 - .012 * k
        box(m, "paint", (-w, -w, z + .004), (w, w, z + .236), bevel=.008, tint=CHERRY if (k + first) % 2 else WHITE, vary=.03)
        if k == 0:
            box(m, "dark", (-.15, -w - .004, z + .01), (.15, -w + .02, z + .035), 0, tint="black")
        else:
            box(m, "dark", (-.055, -w - .003, z + .15), (.055, -w + .02, z + .18), 0, tint="black")
        z += .24
    box(m, "paint", (-.3, -.3, z), (.3, .3, z + .04), bevel=.006, tint=WHITE)
    for x in (-.28, .28):
        for y in (-.28, .28):
            rod(m, "steel", (x, y, z + .04), (x, y, z + .15), .007, 4, tint=CHERRY)
    for a, b in (((-.28, -.28), (.28, -.28)), ((.28, -.28), (.28, .28)), ((.28, .28), (-.28, .28)), ((-.28, .28), (-.28, -.28))):
        rod(m, "steel", (*a, z + .15), (*b, z + .15), .007, 4, tint=CHERRY)
    box(m, "paint", (-.12, -.12, z + .04), (.12, .12, z + .24), bevel=.006, tint="#f2d27a")
    lathe(m, "paint", [(.02, z + .24), (.24, z + .235), (.24, z + .25), (.03, z + .42), (.03, z + .46), (0, z + .48)], seg=4, limit=20, first=45, tint=CHERRY)


def store(m):
    """The oil store, round-roofed so that it would blow upwards: now it keeps eleven empty tins and the bosun's chair."""
    with m.at(4.5, -3.6, 0, turn=180 - 90):
        w, d, h = 1.15, 1.3, 1.75
        t = np.linspace(0, np.pi, 13)
        arch = [(w * math.cos(a), h + .75 * math.sin(a)) for a in t]
        for y, turn in ((-d, 0), (d, 180)):
            with m.at(0, y, turn=turn):
                panel(m, "smooth", [(-w, -.4), (w, -.4), *arch[:-1], (-w, h)], [(-.46, 0, .46, 1.75)] if not turn else (), cut=.8, tint=WHITE)
                wear.band(m, "splash", -w, w, 0, .5, .7, holes=[(-.46, 0, .46, 1.75)] if not turn else ())
                if not turn:
                    _red_door(m)
        for x, turn in ((-w, 270), (w, 90)):
            with m.at(x, 0, turn=turn):
                panel(m, "smooth", [(-d, -.4), (d, -.4), (d, h), (-d, h)], cut=.8, tint=WHITE), wear.band(m, "splash", -d, d, 0, .6, .7)
        _vault(m, t, w, d, h)
    for k, (x, y, z) in enumerate(((3., -2.9, 0), (3.02, -3.2, 0), (2.97, -3.5, 0), (2.7, -3.05, 0), (2.72, -3.36, 0), (3., -3.05, .24), (3., -3.35, .24), (2.86, -3.2, .48))):
        _tin(m, x, y, z)


def _red_door(m):
    box(m, "paint", (-.47, .06, .005), (.47, .12, 1.77), bevel=.01, hide="f", tint=CHERRY)
    for z in (.35, 1.4):
        beam(m, "iron", (-.44, .05, z), (.3, .05, z), .07, .02, up=(0, -1, 0), bevel=0, tint="black")
    for lo, hi in (((-.6, -.06, 0), (-.45, .14, 1.752)), ((.45, -.06, 0), (.6, .14, 1.752)), ((-.6, -.06, 1.75), (.6, .14, 1.9))):
        box(m, "stone", lo, hi, bevel=.015, hide="f", tint="#d8cfba")


def _vault(m, t, w, d, h):
    """Its round roof, a hand thick, which stands out a little at both ends."""
    out = np.array([[((w + .07) * math.cos(a), y, h - .04 + .84 * math.sin(a)) for a in t] for y in (d + .1, -d - .1)])
    m.grid("smooth", out, tint="#f6f3ea")
    for y, s in ((-d - .1, 1), (d + .1, -1)):
        for a, b in zip(t, t[1:]):
            f = [(w * math.cos(a), y, h + .75 * math.sin(a)), ((w + .07) * math.cos(a), y, h - .04 + .84 * math.sin(a)), ((w + .07) * math.cos(b), y, h - .04 + .84 * math.sin(b)), (w * math.cos(b), y, h + .75 * math.sin(b))]
            m.quads("smooth", [f if s > 0 else f[::-1]], tint=WHITE)
        m.grid("smooth", np.array([[(w * math.cos(a), v, h + .75 * math.sin(a)) for a in t] for v in sorted((y, y + .11 * s))]), tint=WHITE)
    _vault_eaves(m, w, d, h)


def _vault_eaves(m, w, d, h):
    """The underside of that roof, where it stands out past the walls."""
    for s in (-1, 1):
        a, b = sorted((s * (w - .01), s * (w + .07)))
        floor(m, "smooth", [(a, -d - .1), (b, -d - .1), (b, d + .1), (a, d + .1)], h - .04, flip=True, tint=WHITE)
        for y, out in ((-d - .1, -1), (d + .1, 1)):                           # and its two feet at either end
            m.quads("smooth", [[(s * w, y, h - .04), (s * w, y - out * .1, h - .04), (s * w, y - out * .1, h), (s * w, y, h)][::s * out]], tint=WHITE)
            m.put("smooth", [(s * w, y, h - .04), (s * (w + .07), y, h - .04), (s * w, y, h)], [(0, 1, 2)[::-s * out]], tint=WHITE)


def _tin(m, x, y, z):
    lathe(m, "steel", [(.13, 0), (.135, .01), (.13, .02), (.13, .21), (.137, .22), (.137, .235), (.12, .235), (.11, .225), (0, .225)], x, y, z, 12, limit=40, tint="#c3c6c4", vary=.1)
    lathe(m, "gloss", [(.133, .05), (.133, .17)], x, y, z, 12, tint=CHERRY), lathe(m, "gloss", [(.11, .228), (0, .229)], x, y, z, 12, tint=CHERRY)
