"""The first smokehouse: a block box under tin. Two cousins run it for the boats at the fish hall, and the day's catch has outgrown the house: three drums smoke in front of it."""
import numpy as np

from parts import animals, fittings, gardens, household, household_more, kitchen, lamps, roofs, signs_more, site, walls, wear, yard_more
from parts.rooftop import tyre
from shop import letters
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube

from .rosa_big_bits import FISH, embers, ground, limewash, racks, rising, sooty, thick, woodpile

HALF, DEEP, TOP, PEAK = 3.5, 3., 4.2, 1.5          # half the width and depth, where the walls end, how far the ridge stands over them
DOOR = (2.8, .0, 4.2, 2.)                          # along the front wall, seen from outside


def block(m):
    with sooty(m, rising(TOP - .25, 1.5, .88, .3)):
        shell(m)
    front(m)
    ground(m, -HALF + .2, -DEEP + .2, HALF - .2, DEEP + .02)
    racks(m, -HALF + .2, HALF - .2, (1.9, .2, -1.6), (2.72,), 7)
    racks(m, -1.9, 1.9, (2.45,), (2.36,), 5)
    racks(m, -HALF + .2, HALF - .2, (1.1,), (3.5,), 7)
    embers(m, .25, -.2, .03), embers(m, -1.9, .9, .03, .45, 10)
    roof(m)
    leaf(m)
    for k, (x, paint, high) in enumerate(((-1.35, "#3f6f86", 4.75), (-2.45, "#b06a35", 5.25), (-3.3, "#8f9a8c", 4.4))):
        smoker(m, x, DEEP + .62, paint, high, k)
    left_end(m), right_end(m), behind(m), in_front(m)


# the house ----------------------------------------------------------------------------------------------------

def shell(m):
    """Four walls of bare block, the gable ends closed up to the ridge."""
    low, flat = -1., walls.slab(2 * HALF, TOP + 1, -1)
    peak = walls.gable(2 * DEEP, TOP - low, PEAK, low)
    thick(m, (HALF, DEEP), (-HALF, DEEP), flat, [DOOR])
    thick(m, (-HALF, DEEP), (-HALF, -DEEP), peak)
    thick(m, (-HALF, -DEEP), (HALF, -DEEP), flat, [(4.9, .9, 5.7, 1.5)])
    thick(m, (HALF, -DEEP), (HALF, DEEP), peak)


def front(m):
    """A limewash foot that somebody began and didn't finish, the name over the door, and a concrete lintel."""
    with m.along((HALF, DEEP), (-HALF, DEEP)):
        m.still = True
        for x0, x1, z in ((.0, 2.8, 1.25), (4.2, 5.75, 1.25)):
            limewash(m, x0, x1, 0, z, "aqua")
        m.still = False
        box(m, "concrete", (2.5, -.02, 2.003), (4.5, .24, 2.22), bevel=.01, tint="#a9a498")
        signs_more.painted(m, "EL HUMO", 2.5, 3.12, .62, "slab", "#f0e7c8", left=.97, shadow="red")
        signs_more.painted(m, "PRIMOS ROLDÁN", 2.5, 2.52, .25, "block", "#7d241d", left=.98)
        lamps.bulkhead(m, 4.75, 0, 2.3, tint="yellow", age=.7)
        signs_more.chalkboard(m, (("HOY", "butter"), ("sierra | 6", "chalk"), ("dorado | 7", "chalk"), ("bonito | 4", "chalk"), ("hasta las 3", "#e5a08a")), 1.25, 1.62, .74, .92, -.02)


def leaf(m):
    """The door stands open against a stone: planks on two ledges and a brace, lined with tin against the heat."""
    beam(m, "dark", (.76, DEEP + .06, 0), (.76, DEEP + .06, 2.0), .1, .1, bevel=.006)
    with m.at(.75, DEEP + .07, .05, turn=86):
        for k in range(7):
            beam(m, "paint", (.1 + k * .185, 0, m.rnd(0, .03)), (.1 + k * .185, 0, 1.94), .178, .034, up=(0, -1, 0), bevel=.005, tint="yellow", vary=.09)
        for z in (.28, 1.6):
            beam(m, "paint", (.03, -.034, z), (1.28, -.034, z), .13, .03, up=(0, -1, 0), tint="yellow", vary=.06)
        beam(m, "paint", (.1, -.03, .36), (1.2, -.03, 1.52), .11, .026, up=(0, -1, 0), tint="yellow")
        m.both("zinc", np.stack([np.stack([np.linspace(.06, 1.26, 5), np.full(5, .024), np.full(5, z)], -1) for z in (1.9, 1., .1)]), thick=.003, tint="#6f6a60")
        for z in (.28, 1.6):
            beam(m, "iron", (-.06, -.053, z), (.62, -.053, z), .045, .008, up=(0, -1, 0), bevel=0, tint="charcoal")
        rod(m, "iron", (1.14, -.05, .95), (1.14, -.05, 1.2), .011, 6, tint="charcoal")
        wear.stain(m, "blot", .9, 1.3, .6, .7, .5, -.02)
    gardens.stone(m, (.7, DEEP + 1.3, .08), .14, "stone", "#8c8578")


# the roof -----------------------------------------------------------------------------------------------------

def roof(m):
    """Tin of three ages, and along the ridge the louvres that let the smoke out, whose tar has run down both slopes."""
    tin = roofs.Style("corrugated", tint="#77787a", trim="#6d675c", under="#3a342d", age=.8, how=dict(plain=True, ragged=.035, mix=(("rust", None, .26), ("duct", "#8f8c84", .26), ("seam", "haint", .08), ("seam", "oxblood", .07))))
    slopes = roofs.gable(m, 2 * HALF, 2 * DEEP, TOP, PEAK, tin, over=.34, rake=.3, back=roofs.Style("corrugated", tint="#8c7a68", trim="#6d675c", under="#3a342d", age=.9, how=dict(plain=True)))
    ceiling(m)
    for s, corners in zip((1, -1), slopes):
        with roofs.laid(m, corners) as flat:
            long, up = flat[1, 0], flat[2, 1]
            for x, y in ((1.5, 2.3), (4.5, .9)) if s > 0 else ():          # tyres, so that the wind doesn't try the sheets one by one
                with m.at(x, y, .03, turn=m.rnd(0, 90)):
                    tyre(m, plain=True)
            for k in range(6):
                x, h = long / 2 + (k - 2.5) * .66 + m.rnd(-.15, .15), m.rnd(1.1, 2.6)
                wear.stain(m, "drip", x, up - .5 - h / 2, m.rnd(.5, .9), h, .95, .028, tint="#15110d", flat=True)
    monitor(m, 3.5, .95, 5.28, 5.98)


def ceiling(m):
    """What one sees looking up from the door: the black underside of the boards and the rafters across it."""
    for s in (1, -1):
        m.quads("dark", [[(-s * 3.45, s * 2.97, TOP - .04), (s * 3.45, s * 2.97, TOP - .04), (s * 3.45, 0, TOP + 1.44), (-s * 3.45, 0, TOP + 1.44)]], tint="#8b8074")
        for k in range(7):
            x = -3. + k
            beam(m, "dark", (x, s * 2.8, TOP - .04), (x, 0, TOP + 1.36), .06, .12, bevel=0, end="none", tint="#4d463f")


def monitor(m, long, deep, z0, z1, tint="#4b4137", roof_="#8f6a4a", slats=5):
    """A louvred box along a ridge with a little roof of its own."""
    a, b = long / 2, deep / 2
    for x in (-a, -a / 3, a / 3, a):
        for y in (-b, b):
            beam(m, "dark", (x, y, z0 - .3), (x, y, z1), .08, .08, bevel=0, end="none")
    m.quads("dark", [[(x - .04, y + .04, z0 - .3), (x + .04, y + .04, z0 - .3), (x + .04, y - .04, z0 - .3), (x - .04, y - .04, z0 - .3)] for x in (-a, -a / 3, a / 3, a) for y in (-b, b)])          # their feet, which one sees from the fire
    for k in range(slats):
        z = z0 + .06 + (z1 - z0 - .08) * k / (slats - 1)
        for s in (-1, 1):
            beam(m, "dark", (-a, s * b, z), (a, s * b, z), .15, .018, up=(0, s * .75, 1), bevel=0, tint=tint, vary=.14)
            beam(m, "dark", (s * a, -b, z), (s * a, b, z), .15, .018, up=(s * .75, 0, 1), bevel=0, tint=tint, vary=.14)
    box(m, "dark", (-a + .13, -b + .13, z0 + .1), (a - .13, b - .13, z1 - .02), bevel=0, tint="#14110e")
    roofs.gable(m, long, deep, z1 - .1, .26, roofs.Style("corrugated", tint=roof_, trim="#5d5348", under="#2b2520", age=.9, open_=False, plain=True, how=dict(plain=True)), over=.24, rake=.2)


# what stands round it -----------------------------------------------------------------------------------------

def smoker(m, x, y, paint, high, n):
    """A drum on a cradle of angle iron, a door cut in its belly, a stovepipe with a hat. 700 triangles."""
    r, z = .292, .98
    with sooty(m, rising(1.42, .75, .62, .12)):
        with m.at(x, y, z, lean=90):
            lathe(m, "steel", [(0, -.44), (r - .02, -.44), (r, -.43), (r, -.17), (r + .012, -.15), (r, -.13), (r, .13), (r + .012, .15), (r, .17), (r, .43), (r - .02, .44), (0, .44)], seg=16, limit=35, tint=paint, vary=.05)
        belly(m, x, y, z, r, "rustspots", (100, 250), 1.5), belly(m, x, y, z, r, "rustspots", (-60, 90), .9)
        belly(m, x, y, z, r + .009, "rust" if n == 1 else "steel", (22, 80), 1., None if n == 1 else paint, .32)
    for s in (-1, 1):
        tube(m, "iron", [(x + s * .2, y + r * .93, z + .11), (x + s * .2, y + r * 1.06, z + .05)], .014, 5, tint="charcoal")
    tube(m, "iron", [(x - .1, y + .17, z + .27), (x - .1, y + .2, z + .33), (x + .1, y + .2, z + .33), (x + .1, y + .17, z + .27)], .011, 5, tint="silver")
    for s in (-1, 1):
        for d in (-1, 1):
            beam(m, "iron", (x + s * .3, y + d * .33, -.1), (x + s * .3, y + d * .12, z - .2), .04, .04, bevel=0, tint="#5e4636")
        beam(m, "iron", (x + s * .3, y - .31, z - .28), (x + s * .3, y + .31, z - .28), .036, .03, bevel=0, tint="#5e4636")
    stovepipe(m, x + .2, y - .2, z + .15, high)


def belly(m, x, y, z, r, stuff, between, strength, tint=None, half=.42):
    """A sheet bent round a lying drum between two angles, 0 towards the street and 90 up: its rust, or the door in it."""
    rows = 13 if stuff == "rustspots" else 7          # rust lies close, so it follows the drum closely
    a, xs = np.radians(np.linspace(*between, rows)), np.linspace(half, -half, 4)
    way = np.stack([a * 0, np.cos(a), np.sin(a)], -1)[:, None] * np.ones((1, 4, 1))
    net = way * (r + .004) + (x, y, z)
    net[..., 0] = x + xs
    uv = np.stack([np.broadcast_to(xs, (rows, 4)), np.broadcast_to(a[:, None] * r, (rows, 4))], -1) + m.slide()
    if stuff == "rustspots":
        left = np.clip(m.dice.uniform(.35, .8, (7, 4)) * strength, 0, 1)
        return m.grid(stuff, net, way, uv, fade=np.stack([np.interp(np.linspace(0, 6, rows), range(7), line) for line in left.T], -1).ravel())
    m.both(stuff, net, way, uv, thick=.005, tint=tint, vary=.1)


def stovepipe(m, x, y, z, high):
    """Lengths of pipe pushed into each other, strapped to the wall, with a tin hat."""
    rod(m, "duct", (x, y, z), (x, y, high + .04), .065, 9, 1.2, tint="#8a8075")
    for h in np.arange(1.9, high - .2, .9):
        rod(m, "duct", (x, y, h), (x, y, h + .05), .072, 9, tint="#5d554b")
    lathe(m, "duct", [(0, .09), (.15, .06), (.155, .07), (0, .2)], x, y, high, 10, limit=30, tint="#6c6257")
    for s in (-1, 1):
        beam(m, "iron", (x + s * .055, y, high - .05), (x + s * .07, y, high + .1), .015, .006, bevel=0, tint="charcoal")
    beam(m, "iron", (x, y, 3.3), (x, DEEP, 3.3), .03, .008, bevel=0, tint="charcoal")


def left_end(m):
    """The gable on the viewer's left, where they gut and split: a slab on blocks under a slope of milky sheet, a board of hooks, knives and floats."""
    with m.along((HALF, -DEEP), (HALF, DEEP)):
        vents(m, 3., 4.55)
        wear.band(m, "streaks", 2., 4., 4.3, 1.9, .9, tint="#15110d")
        for x in (1.1, 2.9):
            site.blocks(m, x, -.36, 0, 90, 1, 4, 1, 0)
        box(m, "form", (.75, -.72, .8), (3.25, -.04, .88), bevel=.012, tint="#b9b2a4")
        wear.stain(m, "blot", 1.9, -.4, 1.2, .5, .7, .88, tint="#7a2f24", flat=True)
        kitchen.fish(m, [(1.2 + k * .2, -.4, .885, 84 + m.rnd(-8, 8)) for k in range(5)], "barracuda")
        kitchen.basin(m, 2.85, -.4, .88, tint="royal", full="#a8a094")
        for x in (.7, 3.3):
            beam(m, "dock", (x, -.85, -.4), (x, -.85, 2.15), .09, .09, bevel=.005)
        beam(m, "dock", (.6, -.85, 2.15), (3.4, -.85, 2.15), .08, .1, bevel=.005)
        beam(m, "dock", (.6, -.03, 2.5), (3.4, -.03, 2.5), .06, .08, bevel=.005)
        roofs.cover(m, "milky", [(.45, -1.02, 2.17), (3.55, -1.02, 2.17), (3.55, -.01, 2.58), (.45, -.01, 2.58)], tint="#cfdcae", fade=.72, plain=True)
        fittings.meter(m, 4.9, 0, 1.55, 4.1, head=False, age=.9)
        wear.stain(m, "moss", 4.1, .9, 1.4, .9, .5), wear.stain(m, "blot", 1.9, 1.25, 1.9, .5, .5, tint="#4a2a22")
        for k in range(4):
            fittings.hook(m, 1.2 + k * .4, 0, 1.75, age=.6)
            knife(m, 1.2 + k * .4, 1.72, .17 + .04 * (k % 3))


def painted_fish(m, x, z, long):
    """What they sell, painted on the wall by the cousin who can draw: a kingfish swimming towards the street, with its lateral line and a red shadow like the letters'."""
    way, back, belly = FISH[:, 0], FISH[:, 1], FISH[:, 2]
    line = lambda up, low: np.concatenate([np.stack([way, up], -1), np.stack([way, low], -1)[::-1]])
    tail, fin = [(.02, 0), (-.1, .1), (-.07, 0), (-.1, -.1)], [(.3, .05), (.16, .034), (.17, .085)]
    body = [[line(back, -belly)], [np.array(tail)], [np.array(fin)], [np.array(fin[::-1]) * (1, -1)]]
    dark, side = [[line(back, back * .25)]], [[line(back * .02 + .004, back * .02 - .002)]]
    gill = [[np.array([(.785, .04), (.8, 0), (.785, -.05), (.775, -.05), (.79, 0), (.775, .04)])]]
    at = lambda q, slip=0.: letters.moved([[p * (-1, 1.15) for p in ring] for ring in q], x + long / 2 + slip, z - slip, size=long)
    letters.flat(m, "wallpaint", [("red", at(body, .05)), ("#f0e7c8", at(body)), ("#54788c", at(dark)), ("#54788c", at(side + gill)), ("#26303a", at([[circle(.012, 10, .9, .006)]]))], -.006, fade=.94)


def vents(m, x, z):
    """Blocks laid on their sides high in the gable, so that the wall can breathe."""
    for k in range(3):
        for h in (-.07, .07):
            box(m, "iron", (x - .5 + k * .36, -.006, z + h - .05), (x - .22 + k * .36, .02, z + h + .05), bevel=0, hide="f", tint="#0d0b0a")
        box(m, "cinder", (x - .53 + k * .36, -.025, z + .12), (x - .19 + k * .36, .01, z + .16), bevel=.005, hide="f", tint="#57504a")


def knife(m, x, z, long):
    """A gutting knife on its hook, the blade ground narrow by years."""
    beam(m, "varnish", (x, -.07, z), (x, -.07, z - .11), .026, .018, up=(0, -1, 0), bevel=.003)
    plate(m, "chrome", [(x - .016, z - .11), (x - .004, z - .11 - long), (x + .016, z - .11)], .003, y=-.072, tint="silver")


def right_end(m):
    """The wood, where the stand-in has it, split and under two sheets of tin."""
    with m.along((-HALF, DEEP), (-HALF, -DEEP)):
        vents(m, 3., 4.55)
        with m.at(3.6, 0, 0):
            woodpile(m, 2., .98, .6, (.075, .11))
        for x in (3.57, 5.65):          # the two sheets of tin that keep it dry, a stone on each
            beam(m, "dock", (x, -.62, -.4), (x, -.62, 1.42), .07, .07, bevel=0)
        for x0, x1, stuff, tint in ((3.4, 4.62, "rust", None), (4.55, 5.8, "seam", "#9a8f7c")):
            net = np.array([[(x, -.86 + .86 * t, 1.38 + .3 * t + .012 * (k % 2) + .004 * (x0 > 4)) for k, x in enumerate(np.linspace(x0, x1, 13))] for t in (0, .5, 1)])
            m.both(stuff, net, thick=.006, tint=tint, under="#5d554b")
        for x in (4.1, 5.3):
            gardens.stone(m, (x, -.4, 1.58), .1, "coral", "bone", plain=True)
        signs_more.painted(m, "AHUMADO", 1.95, 2.75, .5, "slab", "#f0e7c8", left=.95, shadow="red")
        painted_fish(m, 1.85, 2.05, 2.3)
        wear.band(m, "streaks", 2., 4., 4.3, 1.9, .9, tint="#15110d")


def behind(m):
    """The draught hole with its slab, the wash tub, the tap."""
    with m.along((-HALF, -DEEP), (HALF, -DEEP)):
        box(m, "rust", (4.8, -.05, .84), (5.8, -.01, 1.62), bevel=.004, tint=None)
        for x in (4.9, 5.7):
            beam(m, "iron", (x, -.06, 1.3), (x, -.06, 1.7), .04, .012, up=(0, -1, 0), bevel=0, tint="charcoal")
        wear.stain(m, "soot", 5.3, 2.9, 1.3, 1.4, .9)
        m.still = True          # there was a window here before the smoke paid for a wall
        box(m, "redbrick", (1.5, -.012, 1.35), (2.6, 0, 2.45), bevel=0, hide="f", tint="#d8c8bc")
        m.still = False
        box(m, "concrete", (1.35, -.03, 2.45), (2.75, 0, 2.62), bevel=.01, hide="f", tint="#a9a498")
        wear.stain(m, "moss", 3.4, .7, 2.2, .7, .6, flat=True), wear.band(m, "splash", 0, 2 * HALF, 0, .5, .9)
        with m.at(1.2, -.31, 0, tip=-7):
            for k in range(3):
                rod(m, "duct", (k * .17, 0, 0), (k * .17 + .05, 0, 1.9 - .3 * k), .065, 9, tint="#a39a8c")
        with m.at(4.2, -.42, 0):
            yard_more.drum(m, 0, 0, 0, "#8d5a3a", fill="water", rusty=1.)
        with m.at(2., -.42, .33, turn=90, tip=90):          # a fridge on its back is the brine tank
            household_more.fridge(m, tint="#d8d3c2", notes=0, rust=.9)


def in_front(m):
    """A cat who knows the hours."""
    animals.cat(m, .15, DEEP + .75, 0, 200, "sitting", "ginger")
    household.pail(m, 1.5, DEEP + .5, 0, 30, full="#7d6a52")
