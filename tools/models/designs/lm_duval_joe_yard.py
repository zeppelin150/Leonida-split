"""Over Soggy Joe's and behind it. On the roof: coolers, the kitchen's flue, a steel mast with two message boards, a flag, and the chairs where the staff
watch the street. Behind, in a yard that opens on the side street: the kitchen under a tin roof, the cold room, kegs, bins, and a letter of the old sign."""
import numpy as np

from parts import fittings, props, roofs, rooftop, rooms, signs_more, steel_more, yard_fences
from parts.wear import band, stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.outline import rounded
from shop.solids import beam, box, floor, lathe, panel, plate, rod, tube

from .lm_duval_bits import OUT, gas
from .lm_duval_joe import BACK, EDGE, FRONT, PAVE, ROOF, SIDE, TOP, WEST, WHITE, YARD

GROUND, LEFT, TIN = .03, -EDGE, "#a9aca6"                           # the yard's concrete, the alley's far side, old galvanised sheet
KITCHEN = (.8, 5.6, 2.5, 2.42, 3.05)                                # along the back wall from, to, how far out, how high at the eave and at the wall
MAST = (-.3, 6.1)


# the roof ---------------------------------------------------------------------------------------------------------------

def roof(m):
    """Felt and everything that has been carried up to it since."""
    x0, x1, y0, y1 = WEST + .3, SIDE - .3, BACK + .3, FRONT - .3
    roofs.cover(m, "tar", [(x0, y0, ROOF), (x1, y0, ROOF), (x1, y1, ROOF), (x0, y1, ROOF)], "#9a968c")
    with m.at(0, 0, ROOF):
        coolers(m)
        for x, y, w, d in ((-6.8, 5.6, 2.2, 1.3), (6.2, 2.4, 1.6, 1.1), (-1.2, -5.9, 1.9, 1.)):
            rooftop.puddle(m, x, y, 0, w, d, wet=x > 0)
        for x, y, turn in ((5., 6.9, 20), (-3.6, -2.9, 70), (7.6, -1.2, -10), (-7.7, 1.6, 5)):
            with m.at(x, y, 0, turn=turn):
                rooftop.patch(m, "tar", m.rnd(.9, 1.7), m.rnd(.7, 1.2), on="tar")
        for x, y in ((8.4, 8.), (-8.3, 7.7), (3., 7.9)):
            with m.at(x, y, 0):
                rooftop.mess(m, 1.5, 1., on="tar")
        with m.at(*MAST, 0):
            mast(m)
        signs_more.flag(m, "flag_hueso", .95, -8.3, 7.5, 0, 4., mast=True, wind=.75)
        watchers(m)


def coolers(m):
    """Two big ones for the bar, two small ones for the shop, and the pipes that join them on blocks of wood."""
    for x, y, turn in ((-3.6, 1.3, 0), (4.9, -2.2, 90)):
        with m.at(x, y, 0, turn=turn):
            rooftop.packaged(m)
    for x in (-7.9, -6.7):
        with m.at(x, -.4, 0, turn=m.rnd(-4, 4)):
            rooftop.condenser(m)
    for x, y, h in ((7.9, 5.1, .45), (1.1, -5.2, .55), (-.9, 3.7, .35), (-8.4, 3.9, .4)):
        with m.at(x, y, 0):
            rooftop.vent(m, h, on="tar")
    with m.at(7.3, -5.6, 0, turn=90):
        rooftop.hatch(m, ajar=62)
    with m.at(.9, .2, 0):
        rooftop.skylight(m, 1.1, 1.6, on="tar", dome=True)
    for k, line in enumerate(([(-2.5, 1.5), (3.4, 1.5), (3.4, -2.4), (4.2, -2.4)], [(-6.3, -.5), (-4.1, -.5), (-4.1, .7)], [(3.55, -2.3), (3.55, -6.4)])):
        rod_line(m, line, .09 + .02 * k)
    with m.at(-6.4, BACK + 1.1, 0):
        rooftop.stack(m, "mushroom", 1.35, .24, on="tar", greasy=.95)
    with m.at(-8.6, BACK + .9, 0):
        rooftop.aerial(m, 1.9, on="tar")


def rod_line(m, points, z, r=.028):
    """A pipe lying across a roof on offcuts of timber."""
    tube(m, "zinc", fittings.bend([(x, y, z) for x, y in points], .12), r, 7, tint="silver")
    for (x, y), (u, v) in zip(points, points[1:]):
        for s in np.arange(.5, float(np.hypot(u - x, v - y)), 1.6) / float(np.hypot(u - x, v - y)):
            px, py, along = x + (u - x) * s, y + (v - y) * s, abs(u - x) > abs(v - y)
            box(m, "dock", (px - (.05 if along else .16), py - (.16 if along else .05), 0), (px + (.05 if along else .16), py + (.16 if along else .05), z - r), bevel=.006, hide="b")


def mast(m, high=4.35):
    """Four legs that lean together, rungs between them, a star of bulbs on top, and two boards whose letters are changed for every season."""
    foot, top = np.array([.78, .5]), np.array([.1, .1])
    leg = lambda s, t, z: (np.array([s, t]) * (foot + (top - foot) * z / high)).tolist() + [z]
    ways = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for s, t in ways:
        beam(m, "iron", leg(s, t, 0), leg(s, t, high), .06, .06, bevel=0, tint="black")
        box(m, "concrete", (s * foot[0] - .14, t * foot[1] - .14, 0), (s * foot[0] + .14, t * foot[1] + .14, .06), bevel=.008, hide="b")
    for k, z in enumerate((.55, 1.25, 1.95, 2.6, 3.2, 3.75)):
        for (a, b), (c, d) in zip(ways, ways[1:] + ways[:1]):
            rod(m, "iron", leg(a, b, z), leg(c, d, z), .016, 5, end="none", tint="black")
        rod(m, "iron", leg(-1, -1, z), leg(1, -1, z + .6 - .05 * k), .012, 4, end="none", tint="black")
    for s in (-1, 1):
        rod(m, "zinc", (s * .1, .1, high - .5), (s * 3.3, 1.9, .55), .008, 5, tint="grey")
        rod(m, "zinc", (s * .1, -.1, high - .5), (s * 1.9, -3.2, .05), .008, 5, tint="grey")
    with m.at(0, 0, high + .02, turn=180):
        star(m, .33)
    with m.at(0, .5, 0, turn=180):
        boards(m)


def star(m, r):
    """A five-pointed star of bent pipe with bulbs along it. It was for Christmas."""
    a = np.radians(90 + np.arange(10) * 36)
    far = np.where(np.arange(10) % 2, .42, 1.) * r
    line = np.stack([np.cos(a) * far, np.sin(a) * far], -1)
    gas(m, [line], "zinc", 0., .012, .01, seg=5)
    for p, q in zip(line, np.roll(line, -1, 0)):
        for s in (0., .5):
            x, z = p + (q - p) * s
            lathe(m, "led", [(0, -.03), (.024, -.005), (.018, .022), (0, .028)], x, -.03, z, 6, limit=100, tint="#ffd27a")


def boards(m):
    """Two white boards that hang one under the other. Somebody was short of letters."""
    for z, lines in ((2.1, (("KEELBILL", "heavy", 1.05, .17, .76, "bottle"), ("Welcome", "roman", 1.5, .36, .33, "charcoal"))),
                     (.95, (("Spring", "roman", 1.3, .36, .76, "charcoal"), ("Breakage", "roman", 1.62, .36, .3, "charcoal")))):
        box(m, "steel", (-.98, -.09, z), (.98, 0, z + 1.06), bevel=.006, tint="#e6e4dc", vary=.03)
        for v in (z, z + 1.06):
            beam(m, "zinc", (-1., -.045, v), (1., -.045, v), .05, .11, up=OUT, bevel=.006, tint="silver")
        for text, font, wide, high, at, ink in lines:
            word = moved(lay(text, font, fit=(wide, high)), 0, z + at)
            writing.flat(m, "wallpaint", [(ink, grown(word, .012))], -.0945, fade=.95)
        for x in (-.7, .1, .75):
            stain(m, "rustrun", x + m.rnd(-.1, .1), z + 1.05, .14, m.rnd(.4, .8), .8, -.094)
    for s in (-.7, .7):
        rod(m, "iron", (s, -.03, .3), (s, -.03, 3.2), .022, 6, tint="black")


def watchers(m):
    """A chair and two crates behind the parapet, over the G: whoever is on a break sees everything and is seen by nobody."""
    props.prop(m, "chair_white", 5.9, 7.7, .01, 8, light=True, tint="bone"), props.prop(m, "crate_plastic", 7., 7.8, .01, -14, light=True, tint="red")
    props.prop(m, "crate_plastic", 6.35, 7.45, .01, 20, light=True)
    props.bottles(m, 6.35, 7.45, .01 + props.top("crate_plastic"), 2, .2, light=True)


# the yard ------------------------------------------------------------------------------------------------------------------

def yard(m):
    """The concrete, and in the frame of the back wall what stands against it from the alley to the side street."""
    ground(m)
    with m.along((WEST, BACK), (SIDE, BACK)):
        kitchen(m)
        pipes(m)
        back_door(m, 8.7)
        cold_room(m, 11.3)
        closets(m)
        ladder(m, 17.)
    leftovers(m)
    alley(m)
    fence(m)


def ground(m):
    """Old concrete, its edges, and what has run over it for fifty years."""
    floor(m, "concrete", [(LEFT, YARD - .1), (SIDE - .2, YARD - .1), (SIDE - .2, BACK + .1), (LEFT, BACK + .1)], GROUND, cut=1.1, tint="#b9b4a8")
    floor(m, "concrete", [(LEFT, BACK + .1), (WEST + .1, BACK + .1), (WEST + .1, FRONT - .1), (LEFT, FRONT - .1)], GROUND, cut=1.1, tint="#b3ada0")
    for lo, hi, hide in (((LEFT, YARD - .1, -.6), (LEFT + .02, EDGE - .24, GROUND), "trf"), ((LEFT, YARD - .1, -.6), (SIDE - .2, YARD - .08, GROUND), "tfl")):
        box(m, "concrete", lo, hi, bevel=0, cut=1.2, hide=hide, tint="#a39d90")
    for _ in range(18):
        stain(m, m.pick(("oil", "mud", "blot", "blot")), m.rnd(-10.5, 9), m.rnd(YARD + .3, BACK - .3), m.rnd(.5, 1.7), m.rnd(.4, 1.2), m.rnd(.4, .9), GROUND, flat=True)
    rooftop.puddle(m, 2.6, YARD + .8, GROUND - .004, 1.5, .8)
    with m.at(4.3, YARD + 1.4, GROUND):
        plate_floor(m)


def plate_floor(m):
    """An iron grating over the drain that is always blocked."""
    for k in range(9):
        box(m, "iron", (-.22 + k * .052, -.2, .002), (-.196 + k * .052, .2, .014), bevel=0, hide="b", tint="charcoal")
    box(m, "iron", (-.26, -.24, .0), (.26, -.2, .018), bevel=0, hide="b", tint="charcoal"), box(m, "iron", (-.26, .2, .0), (.26, .24, .018), bevel=0, hide="b", tint="charcoal")


def kitchen(m):
    """A lean-to of painted block under a tin roof: a steel door, a window behind bars with the fryer's steam on it, and a duct that goes over the top."""
    a, b, out, low, high = KITCHEN
    wall = dict(cut=.9, tint="#efe8d4")
    for lo, hi, gable in (((a, 0), (a, -out), True), ((a, -out), (b, -out), False), ((b, -out), (b, 0), True)):
        with m.along(lo, hi):
            long = out if gable else b - a
            tops = (high, low) if lo == (a, 0) else (low, high) if gable else (low, low)
            hole = [] if gable else [(2.6, 1.05, 4.0, 1.95)]
            panel(m, "block", [(0, -.6), (long, -.6), (long, tops[1]), (0, tops[0])], hole, **wall)
            band(m, "splash", 0, long, GROUND, .6, .8), band(m, "streaks", 0, long, min(tops), .9, .7, holes=hole)
            if not gable:
                front(m, hole[0])
    with m.at((a + b) / 2, -out / 2, 0, turn=180):
        style = roofs.Style(finish="crimp", tint=TIN, trim="#d3cbb2", age=.8, open_=False, thick=.07)
        roofs.shed(m, b - a, out, low, high, style, over=.28, side=.12)
    duct(m, a + 2.4, out)


def front(m, hole):
    """Door and window of the kitchen."""
    x0, z0, x1, z1 = hole
    steel_more.steel_door(m, 1.15, GROUND + .08, .95, 2.05, tint="#7d8a86", age=.7)
    box(m, "concrete", (.55, -.42, GROUND - .1), (1.75, 0, GROUND + .08), bevel=.01, hide="b")
    with m.at(1.15, 0, 2.28):
        fittings.bulkhead(m, .75, 0, 0, tint="white", age=.8)
    for lo, hi, hide in (((x0, .004, z0 - .05), (x1, .16, z0), ""), ((x0, .004, z1), (x1, .16, z1 + .05), ""), ((x0 - .05, .004, z0), (x0, .16, z1), ""), ((x1, .004, z0), (x1 + .05, .16, z1), "")):
        box(m, "block", lo, hi, bevel=0, hide="f" + hide, tint="#d3cbb2")
    rooms.pane(m, rooms.seen(m, "kitchen", x1 - x0), x0, z0, x1, z1, hole, .12)
    for x in np.linspace(x0 + .06, x1 - .06, 9):
        rod(m, "iron", (x, .03, z0), (x, .03, z1), .009, 5, end="none", tint="black")
    for z in (z0 + .22, z1 - .22):
        beam(m, "iron", (x0, .03, z), (x1, .03, z), .03, .008, up=OUT, bevel=0, end="none", tint="black")
    box(m, "concrete", (x0 - .1, -.07, z0 - .09), (x1 + .1, .02, z0 - .02), bevel=.01, hide="f", tint="#d3cbb2")


def duct(m, x, out):
    """The square flue of the fryer: out of the tin, up the wall and over the parapet to its fan, fat at every joint."""
    half, look = .2, dict(tint="silver", vary=.05)
    box(m, "duct", (x - half, -1.25, 2.6), (x + half, -.85, 3.42), bevel=.005, **look)
    box(m, "duct", (x - half, -1.25, 3.42), (x + half, -.06, 3.82), bevel=.005, **look)
    box(m, "duct", (x - half, -.46, 3.82), (x + half, -.06, TOP + .32), bevel=.005, cut=1., **look)
    box(m, "duct", (x - half, -.46, TOP + .32), (x + half, 1.3, TOP + .7), bevel=.005, cut=1., **look)
    for z in (4.5, 5.4):
        box(m, "duct", (x - half - .025, -.485, z), (x + half + .025, -.035, z + .05), bevel=.004, **look)
    for z, w in ((3.4, .5), (4.5, .4), (TOP + .3, .55)):
        stain(m, "rustrun", x + m.rnd(-.06, .06), z, w * .7, .9, .8, -.487 if z > 4 else -1.256)
    stain(m, "soot", x, 3.9, 1.5, 2.2, .7, -.003)


def pipes(m):
    """Rain and waste coming down the wall, the meter, and cables nobody has dared to take out."""
    for x in (.3, 14.6):
        fittings.downpipe(m, x, 0, GROUND + .05, TOP - .25, out=.16, tint="#8c8f88")
    fittings.meter(m, 15.9, 0, 1.6, 4.3, tint="silver", age=.8)
    fittings.conduit(m, [(16.25, 0, 1.3), (16.25, 0, 3.5), (13.4, 0, 3.5), (13.4, 0, 5.1)], tint="silver", boxes=(0, 2), straps=1.6)
    fittings.cable(m, (9.6, -.04, 2.9), (15.7, -.04, 4.2), .25, lines=2, n=8)
    fittings.gas_bottles(m, 6.78, -.1, GROUND, 2)


def back_door(m, x):
    """Where the staff come out to smoke: a steel door on two steps, a lamp, a notice, kegs waiting for the brewery's man."""
    box(m, "concrete", (x - .75, -.95, -.1), (x + .75, 0, .2), bevel=.015, hide="bf", tint="#aaa496"), box(m, "concrete", (x - .75, -1.25, -.1), (x + .75, -.95, .12), bevel=.015, hide="bf", tint="#aaa496")
    steel_more.steel_door(m, x, .2, .95, 2.08, tint="#4d5f58", sign=False, age=.8)
    fittings.bulkhead(m, x, 0, 2.62, tint="white", age=.7)
    signs_more.notice(m, "private", x + .95, 1.62, .42, "plate")
    for s in (-.21, .21):
        beam(m, "bare", (x - 1.06 + s, -.62, GROUND), (x - 1.06 + s, -.04, GROUND + 2.5), .03, .075, bevel=0, tint="#d9b27c")
    for t in np.linspace(.09, .95, 9):
        rod(m, "bare", (x - 1.27, .58 * t - .62, GROUND + 2.5 * t), (x - .85, .58 * t - .62, GROUND + 2.5 * t), .017, 5, end="none", tint="#e0bd8a")
    for k, (u, v, z) in enumerate(((1.3, -.3, 0), (1.74, -.34, 0), (1.5, -.72, 0), (2.02, -.74, 0), (1.52, -.34, .58))):
        with m.at(x + u, v, GROUND + z, turn=m.rnd(0, 360)):
            keg(m, ("silver", "silver", "grey")[k % 3])


def keg(m, tint="silver"):
    """A half-barrel of beer: a rolled rim at either end, two ribs, the fitting on top. 200 triangles."""
    line = [(.15, .03), (.19, .0), (.19, .06), (.2, .1), (.2, .19), (.21, .21), (.2, .23), (.2, .35), (.21, .37), (.2, .39), (.2, .48), (.19, .52), (.192, .58), (.17, .57), (.17, .5), (.0, .52)]
    lathe(m, "steel", line, seg=10, limit=38, tint=tint, vary=.05), lathe(m, "brass", [(.035, .52), (.035, .555), (0, .555)], seg=8, tint="gold")


def cold_room(m, x, w=2.5, d=1.75, h=2.35):
    """A white box that hums: panels with caps of steel, a door with a handle like a ship's, stickers, a cooler on its lid."""
    with m.at(x, -d, 0):
        box(m, "steel", (0, 0, GROUND), (w, d, h), bevel=.02, cut=1.3, hide="bf", tint="#dcdcd4")
        for z in (GROUND + .05, h - .04):
            box(m, "zinc", (-.015, -.015, z - .05), (w + .015, d, z + .05), bevel=0, hide="f", tint="silver")
        for u in (.84, 1.68):
            box(m, "rubber", (u - .008, -.002, .1), (u + .008, .02, h - .1), bevel=0, hide="f", tint="slate")
        box(m, "steel", (1.0, -.07, .14), (1.95, 0, 2.1), bevel=.02, hide="f", tint="#e4e4dc")
        beam(m, "chrome", (1.12, -.12, .95), (1.12, -.12, 1.25), .05, .04, up=OUT, bevel=.008, tint="silver"), box(m, "chrome", (1.06, -.11, 1.02), (1.3, -.07, 1.16), bevel=.01, tint="silver")
        for v in (.5, 1.75):
            box(m, "chrome", (1.86, -.1, v - .08), (2.06, -.05, v + .08), bevel=.008, tint="silver")
        for piece, u, v, size in (("beer_ad", .42, 1.5, .42), ("tag_b", .45, .8, .6), ("scraps", 2.22, 1.2, .4)):
            signs_more.notice(m, piece, u, v, size, "stuck", y=-.004)
        band(m, "splash", 0, w, GROUND, .5, .8, y=-.018)
        for u in (.3, 1.4, 2.2):
            stain(m, "rustrun", u, h - .09, .12, .8, .8, -.004)
    with m.at(x + .8, -d / 2 - .1, h - .02):
        rooftop.condenser(m, .8, .7, .7, on="seam")
    props.prop(m, "carton", x + 1.9, -d + .4, h + .004, 12, light=True), props.prop(m, "crate_plastic", x + 1.95, -.5, h + .004, 80, light=True)


def closets(m):
    """Three small windows high up, louvred, where the closets are, and the pipe that airs them."""
    for x in (14.95, 16.95, 18.3):
        fittings.vent(m, x, 0, 3.0, .6, .5, "louvre", "#c9c5b8", .9)
    rod(m, "iron", (17.6, -.09, GROUND), (17.6, -.09, TOP + 1.1), .05, 8, tint="#6a6d68")
    for z in (.4, 2.2, 4.1, 5.7):
        fittings.hoop(m, (17.6, -.09, z), (0, 0, 1), .058, .012, "iron", 8, "charcoal")
    stain(m, "rustrun", 17.6, 4.1, .2, 1.3, .8)


def ladder(m, x):
    """Up to the hatch, if you know where the key is."""
    with m.at(x, 0, 2.3):
        rooftop.ladder(m, TOP - 2.05, over=.9, tint="#7a7d78")


def leftovers(m):
    """Bins, bags, cartons, crates of empties, and the S of the sign before this one, leaning on the cold room."""
    with m.at(0, 0, GROUND):
        for x, y, turn, tint in ((6.9, YARD + .62, 8, "#3b5a4a"), (7.75, YARD + .6, -5, "#3b5a4a"), (5.9, YARD + .66, 3, "#4a4d50")):
            with m.at(x, y, 0, turn=turn + 180):
                wheelie(m, tint)
        props.pile(m, ["binbag", "binbag", "carton", "binbag", "carton"], 4.75, YARD + .75, wide=1.3, deep=.9, light=True)
        for k, (x, y, z, turn) in enumerate(((7.6, BACK - .45, .003, 3), (7.6, BACK - .45, .306, -4), (7.58, BACK - .47, .609, 6), (8.25, BACK - .5, .003, -8), (8.27, BACK - .48, .306, 2))):
            props.prop(m, "crate_plastic", x, y, z, turn, tint=("red", "yellow", "royal")[k % 3], light=True)
        props.prop(m, "drum", -3.63, BACK - .5, .003, 40, light=True, tint="#56604a")
        stain(m, "oil", -3.5, BACK - .9, 1.6, 1.3, .9, .004, flat=True)
        props.prop(m, "handtruck", -.9, BACK - 1.55, 0, 160, light=True)
        props.pallet(m, -5.75, YARD + 1.0, 0, 12), props.pallet(m, -5.7, YARD + .95, .14, -3), props.prop(m, "carton", -5.6, YARD + .95, .29, 25, light=True)
        props.pail(m, -4.3, BACK - 3.1, 0, 20, full="slate"), props.broom(m, -3.75, BACK - 2.25, 0, 97, 9.5)
        for x, y, turn in ((-.3, YARD + 1.35, 200), (-1.25, YARD + 1.1, 150)):
            props.prop(m, "crate_plastic", x, y, .003, turn, light=True, tint="red")
        props.prop(m, "cat", 1.9, BACK - 2.45, .003, 210, light=True)
    with m.along((WEST, BACK), (SIDE, BACK)):
        with m.at(13.1, -1.95, GROUND, turn=-6, tip=-13):
            writing.raised(m, "gloss", grown(lay("S", "roman", 1.25, fine=.02), .05), .12, 0, tint="oxblood", edge="bone", back=True)


def wheelie(m, tint, high=1.06):
    """A bin on two wheels, its back to +y and its lid not quite shut. 300 triangles."""
    rows = [np.c_[rounded(w, d, .05, 3) + (0, at), np.full(len(rounded(w, d, .05, 3)), z)] for w, d, at, z in ((.44, .46, .03, .05), (.52, .56, .02, .5), (.58, .68, 0, high - .09), (.62, .72, 0, high - .09), (.62, .72, 0, high - .03))]
    rows = np.array([np.concatenate([q, q[:1]]) for q in rows])
    m.grid("plastic", rows, None, None, tint=tint, vary=.03)
    floor(m, "plastic", rounded(.62, .72, .05, 3), high - .032, cut=9., tint=tint)
    with m.at(0, .36, high - .05, tip=-m.rnd(3, 9)):
        box(m, "plastic", (-.32, -.78, 0), (.32, 0, .05), bevel=.02, tint=tint), box(m, "plastic", (-.2, -.84, 0), (.2, -.76, .03), bevel=.008, tint=tint)
        rod(m, "plastic", (-.3, .05, 0), (.3, .05, 0), .016, 6, tint=tint)
    for s in (-1, 1):
        rod(m, "rubber", (s * .25, .3, .1), (s * .31, .3, .1), .1, 10, tint="charcoal")


def alley(m):
    """Between the bar and its neighbour: a picket gate with a bottle on it, coolers on brackets, and a wall that once had something to say."""
    with m.along((WEST, FRONT - .25), (LEFT, FRONT - .25)):
        pickets(m, 1.4)
    with m.along((WEST, FRONT), (WEST, BACK)):
        signs_more.painted(m, "SOGGY JOE'S", 6.2, 4.75, .95, "western", "#6f4038", (7.4, 1.), left=.88)
        for x, z in ((3.4, 2.5), (11.4, 2.5), (12.7, 2.5)):
            rooftop.split(m, x, z, drop=z - .25)
        fittings.conduit(m, [(1.2, 0, .5), (1.2, 0, 3.6), (10.2, 0, 3.6), (10.2, 0, 5.4)], tint="silver", boxes=(0, 2), straps=2.2)
        fittings.downpipe(m, 8.3, 0, GROUND + .05, TOP - .25, out=.16, tint="#8c8f88")
    with m.at(0, 0, GROUND):
        props.prop(m, "stepladder", -10.5, 2.1, 0, 80, light=True), props.prop(m, "bin_rusty", -10.45, 4.3, .003, 15, light=True)
        props.pile(m, ["carton", "carton", "tyre"], -10.45, -3.2, wide=.9, deep=1.3, light=True)


def pickets(m, w, high=2.25):
    """White pickets between two posts, and on them a bottle as tall as a boy, sawn out of board."""
    for x in (.066, w - .066):
        box(m, "gloss", (x - .06, .003, -.6), (x + .06, .12, high + .1), bevel=.01, hide="b", tint=WHITE)
    step = (w - .26) / 10
    for k in range(10):
        x = .13 + (k + .5) * step
        foot, top = m.rnd(.07, .11), high + m.rnd(-.015, .015)
        plate(m, "paint", [(x - step * .46, foot), (x + step * .46, foot), (x + step * .46, top - .07), (x, top), (x - step * .46, top - .07)], .022, y=-.022, tint=WHITE, vary=.05)
    for z in (.42, 1.72):
        beam(m, "paint", (.12, .03, z), (w - .12, .03, z), .1, .05, up=(0, 1, 0), bevel=.006, tint=WHITE)
    with m.at(w / 2 + .02, -.028, .3):
        bottle(m)
    band(m, "splash", .13, w - .13, PAVE, .5, .6, y=-.026)


def bottle(m, high=1.55):
    """Keelbill lager, larger than it has any right to be."""
    half = np.array([(0, 0), (.16, 0), (.185, .03), (.185, .8), (.15, .96), (.075, 1.15), (.068, 1.42), (.08, 1.43), (.08, 1.5), (0, 1.5)]) * (1.05, high / 1.5)
    line = np.concatenate([half, half[::-1][1:-1] * (-1, 1)])
    plate(m, "gloss", line, .02, y=-.02, tint="#8a5a1e")
    shine = np.array([(-.15, .08), (-.12, .08), (-.12, .8), (-.1, .95), (-.13, .93), (-.15, .8)])
    writing.flat(m, "gloss", [("#d8a24a", [[shine]]), ("cream", [[np.array([(-.185, .28), (.185, .28), (.185, .72), (-.185, .72)])]]), ("oxblood", [[np.array([(-.185, .42), (.185, .42), (.185, .58), (-.185, .58)])]]),
                              ("white", moved(lay("KEELBILL", "heavy", fit=(.33, .1)), 0, .5)), ("bottle", moved(lay("LAGER", "slab", fit=(.2, .06)), 0, .35)),
                              ("cream", [[np.array([(-.07, 1.2), (.07, 1.2), (.066, 1.34), (-.066, 1.34)])]]), ("gold", [[np.array([(-.083, 1.47), (.083, 1.47), (.083, 1.55), (-.083, 1.55)])]])], -.0215)


def fence(m):
    """Second-hand sheets between the yard and the lane behind, as far as the money went, and a chain across the rest."""
    yard_fences.hoarding(m, [(SIDE - .3, YARD - .02), (3.6, YARD - .02)][::-1], high=1.9, plain=True, age=.9)
    for x in (3.3, -.2):
        box(m, "concrete", (x - .07, YARD - .09, -.1), (x + .07, YARD + .05, 1.15), bevel=.012, hide="b", tint="yellow")
        lathe(m, "concrete", [(.2, -.1), (.2, .05), (.16, .07), (.07, .07)], x, YARD - .02, 0, 10, tint="#a39d90")
    line = fittings.hang((3.24, YARD - .02, 1.), (-.14, YARD - .02, 1.), .38, 12)
    tube(m, "iron", line, .012, 5, tint="slate")
    with m.at(1.55, YARD - .04, .62):
        _, wide, tall, _ = signs_more.place("no_parking")
        box(m, "zinc", (-.205, -.0042, -.205 * tall / wide), (.205, .0035, .205 * tall / wide), bevel=0), signs_more.notice(m, "no_parking", 0, 0, .4, "stuck", lean=0.)
