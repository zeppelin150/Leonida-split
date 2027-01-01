"""What the birdman has put about: houses for the wild ones on every post, a tall one that is his own house over again, a cage of white wire for the
parrots, his workbench, his easel, and the boards that tell you all about it."""
import math

import numpy as np

from parts import furniture, gardens, props, signs, signs_more
from parts.fittings import loop
from parts.mouldings import blocks
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, post, rod, tube

from . import lm_houses2_birds as birds
from .lm_houses2_bird import BACK, DARK, FLOOR, FRONT, POSTS, REAR, SEA, UPPER, WHITE, X
from .lm_houses2_bird_porch import CEILING, RAIL
from .lm_houses2_things import crate

HOMES = [("butter", "red", "white"), ("aqua", "white", "coral"), ("conch", "silver", "teal"), ("white", "royal", "yellow"), ("seafoam", "oxblood", "cream"),
         ("coral", "chalk", "navy"), ("sky", "green", "white"), ("mustard", "teal", "cream")]


def bird_house(m, k, w=.24, d=.24, h=.25):
    """A little house for a wren on top of a post: painted boards, a round door, a perch, a tin roof. No two alike. 130 triangles."""
    wall, lid, trim = HOMES[k % len(HOMES)]
    h, rise = h * (1 + .22 * (k % 3)), (.13, .2, .08)[k % 3]
    front = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (0, h + rise), (-w / 2, h)]
    box(m, "gloss", (-w * .72, -d * .72, -.025), (w * .72, d * .72, 0), bevel=.004, tint=trim)
    plate(m, "gloss", front, d, y=-d / 2, tint=wall)
    holes = [(0, h * .62, .034)] if k % 2 else [(-.055, h * .45, .026), (.055, h * .45, .026), (0, h * .9, .026)]
    for x, z, r in holes:
        plate(m, "gloss", circle(r + .012, 9, x, z), .006, y=-d / 2 - .006, back=False, tint=trim)
        plate(m, "dark", circle(r, 9, x, z), .003, y=-d / 2 - .009, back=False, tint="black")
        rod(m, "gloss", (x, -d / 2 - .07, z - r - .02), (x, -d / 2, z - r - .02), .006, 5, tint=trim)
    for s in (-1, 1):
        beam(m, "seam", (s * (w / 2 + .05), 0, h - .05 * rise / (w / 2)), (0, 0, h + rise + .008), d + .11, .012, up=(s * rise, 0, w / 2), bevel=.002, tint=lid)


def martin_house(m, high=3.9):
    """His own house, a tenth as large, with a round door for every window: twelve martins live in it, on a pole that no cat can climb."""
    post(m, "gloss", 0, 0, -.5, high, .11, bevel=.01, tint=WHITE)
    lathe(m, "duct", [(.06, -.02), (.24, -.02), (.07, .16)], 0, 0, high * .48, 12)
    for s in (-1, 1):
        beam(m, "gloss", (s * .34, 0, high - .01), (s * .05, 0, high - .36), .04, .04, tint=WHITE)
    w, d, h = .96, .7, .5
    with m.at(0, 0, high):
        box(m, "gloss", (-w / 2 - .06, -d / 2 - .1, 0), (w / 2 + .06, d / 2 + .1, .035), bevel=.006, tint="#9aa19f")
        for turn in (0, 90):
            a, b = (w - .008, d - .008) if not turn else (d, w)
            with m.at(turn=turn):
                shape = [(-a / 2, .035), (a / 2, .035), (a / 2, .035 + h), (-a / 2, .035 + h)] if not turn else [(-a / 2, .035), (a / 2, .035), (a / 2, .035 + h), (0, h + .34), (-a / 2, .035 + h)]
                plate(m, "gloss", shape, b, y=-b / 2, tint=WHITE)
        _martin_front(m, w, d, h)
        for s in (-1, 1):
            beam(m, "bare", (0, s * (d / 2 + .09), h - .03), (0, 0, h + .36), w + .14, .018, up=(0, s * .4, .4), bevel=.003, tint="#a9aaa6", cut=.4)
            for x in (-.28, 0, .28):
                with m.at(x, s * .22, h + .1, turn=180 if s > 0 else 0):
                    plate(m, "gloss", [(-.06, 0), (.06, 0), (.06, .11), (0, .17), (-.06, .11)], .15, y=-.05, tint=WHITE)
                    plate(m, "dark", circle(.022, 8, 0, .07), .003, y=-.053, back=False, tint="black")
                    for q in (-1, 1):
                        beam(m, "bare", (q * .08, .03, .095), (0, .03, .182), .17, .012, up=(q, 0, 1), bevel=0, tint="#a9aaa6")


def martin_house_at(m, x, y):
    with m.at(x, y, 0, turn=180 - 14):
        martin_house(m)


def _martin_front(m, w, d, h):
    """Two rows of round doors in front and behind, green shutters, and the six posts of the porch."""
    for turn in (0, 180):
        with m.at(turn=turn):
            y = -d / 2
            for z in (.13, .37):
                for x in np.linspace(-.36, .36, 5):
                    plate(m, "dark", circle(.032, 8, x, .035 + z), .003, y=y - .004, back=False, tint="black")
                    blocks(m, "gloss", [(x + s * .052 - .014, y - .008, z - .01) for s in (-1, 1)], [(x + s * .052 + .014, y, z + .085) for s in (-1, 1)], "klrt", DARK if z < .2 else SEA)
            box(m, "gloss", (-w / 2, y - .09, .27), (w / 2, y, .29), bevel=.003, tint=WHITE)
            blocks(m, "gloss", [(x - .011, y - .088, .035) for x in np.linspace(-w / 2 + .012, w / 2 - .012, 6)], [(x + .011, y - .066, h) for x in np.linspace(-w / 2 + .012, w / 2 - .012, 6)], "klrf", WHITE)


# the cage -------------------------------------------------------------------------------------------------------

def aviary(m, r=.74, high=1.75, sides=8, tint="#e9e8e0"):
    """An eight-sided cage of white wire with a bell for a roof, as tall as a door, and three parrots in it. 2,400 triangles."""
    at = lambda a, q=r, z=0.: (q * math.cos(a), q * math.sin(a), z)
    corners = np.arange(sides) * 2 * math.pi / sides + math.pi / sides
    lathe(m, "redbrick", [(r + .1, -.3), (r + .1, .2), (r - .02, .2), (r - .02, .15)], seg=sides, first=180 / sides, limit=30, tint="#a2a6a4")
    lathe(m, "gravel", [(r, .17), (0, .17)], seg=sides, first=180 / sides)
    for a, b in zip(corners, np.roll(corners, -1)):
        rod(m, "gloss", at(a, r, .2), at(a, r, high), .016, 6, tint=tint)
        for z, t in ((.24, .03), (.95, .02), (high, .034)):
            beam(m, "gloss", at(a, r, z), at(b, r, z), .02, t, bevel=0, end="none", tint=tint)
        p, q = np.array(at(a, r, .22)), np.array(at(b, r, .22))
        for t in np.arange(1, 6) / 6:
            rod(m, "gloss", p + (q - p) * t, p + (q - p) * t + (0, 0, high - .22), .0045, 3, end="none", tint=tint)
        line = [(1., 0), (.96, .16), (.8, .33), (.5, .47), (.22, .58), (.06, .74)]
        for way, thick in ((a, .011), (a + math.pi / sides, .005)):
            tube(m, "gloss", [at(way, r * k, high + z) for k, z in line], thick, 5 if thick > .01 else 3, end="none", tint=tint)
        for k, z in line[1:4]:
            beam(m, "gloss", at(a, r * k, high + z), at(b, r * k, high + z), .008, .008, bevel=0, end="none", tint=tint)
    lathe(m, "gloss", [(0, .67), (.1, .68), (.07, .76), (.03, .78), (.055, .84), (.05, .9), (.012, .95), (.008, 1.1), (0, 1.11)], 0, 0, high, 10, limit=60, tint=tint)
    _in_the_cage(m, r)


def _in_the_cage(m, r):
    tube(m, "bare", [(-r * .8, -.2, 1.0), (-.2, -.06, 1.12), (.25, .08, 1.08), (r * .86, .16, 1.2)], [.035, .032, .028, .02], 7)
    tube(m, "bare", [(-.1, -.02, .17), (.0, .0, .7), (.02, .03, 1.1), (-.1, .2, 1.62)], [.05, .042, .036, .018], 7)
    tube(m, "bare", [(.0, .0, .62), (.28, -.2, .72), (.5, -.34, .7)], [.03, .024, .014], 6)
    for x, y, z, turn, body, wing, size, tail in ((-.32, -.09, 1.1, 140, "red", "royal", 1.35, .42), (.4, .1, 1.12, -25, "royal", "yellow", 1.25, .42), (.36, -.25, .73, 200, "green", "red", 1., .2)):
        with m.at(x, y, z, turn=turn):
            birds.parrot(m, body, wing, size=size, tail=tail)
    props.prop(m, "pot_clay", .3, .34, .17, size=.8, light=True)


# on the porches ---------------------------------------------------------------------------------------------------

def workbench(m, x, y, z, turn=0.):
    """Where the birds come from: two trestles and a board, four of them in the making, pots of paint, chips on the floor."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            for q in (-1, 1):
                beam(m, "bare", (s * .62 + q * .0, q * .24, 0), (s * .62, q * .06, .72), .06, .035, tint="tan")
            beam(m, "bare", (s * .62, -.28, .72), (s * .62, .28, .72), .05, .07, tint="tan")
        for k in range(3):
            beam(m, "bare", (-.95, -.2 + k * .2, .775), (.95, -.2 + k * .2, .775), .19, .035, tint="#c9b594", vary=.08)
        top = .795
        with m.at(-.62, .02, top, turn=-30):
            birds.pelican(m, .62, "#b79a6e", "#c4a97c")
        with m.at(-.12, -.05, top, turn=20):
            birds.dove(m, "#c2a67b", "#c2a67b", 1.2)
        with m.at(.28, .06, top, turn=-60):
            birds.dove(m, "#7f8789", "#e6e3d8", 1.2)
        for k, paint in enumerate(("red", "yellow", "teal", "white", "royal")):
            a, b = .5 + .1 * (k % 3) + m.rnd(-.01, .01), -.12 + .13 * (k // 3) * 2 + m.rnd(-.02, .02)
            lathe(m, "duct", [(.04, 0), (.04, .1), (.035, .1), (.035, .085)], a, b, top, 9), floor(m, "gloss", circle(.036, 9, a, b), top + .088, tint=paint)
        box(m, "bare", (.12, -.26, top), (.3, -.1, top + .12), bevel=.006, tint="tan")


def easel(m, x, y, z, turn=0., picture="parrot", w=.62, h=.8):
    """A painter's easel with a canvas that is nearly done."""
    with m.at(x, y, z, turn=turn):
        for a, b in (((-.36, -.1, 0), (-.06, .06, 1.7)), ((.36, -.1, 0), (.06, .06, 1.7)), ((0, .62, 0), (0, .07, 1.6))):
            beam(m, "varnish", a, b, .035, .02, tint="tan")
        box(m, "varnish", (-.42, -.1, .72), (.42, .02, .75), bevel=.004, tint="tan")
        with m.at(0, -.052, .752, tip=-6):
            box(m, "canvas", (-w / 2, -.012, 0), (w / 2, .012, h), bevel=.003, tint="#efe9da")
            signs.cutout(m, picture, 0, h / 2, min(w, h) * .84, .004, .016)


def telescope(m, x, y, z, turn=0.):
    """A long brass glass on three legs, for the birds that won't come nearer."""
    with m.at(x, y, z, turn=turn):
        for a in (90, 210, 330):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            beam(m, "varnish", (c * .34, s * .34, 0), (c * .04, s * .04, 1.12), .035, .02)
        lathe(m, "brass", [(0, 1.1), (.05, 1.1), (.05, 1.16), (.02, 1.18), (.02, 1.26)], seg=9, tint="gold")
        way, mid = np.array([0, .93, .36]), np.array([0, 0, 1.3])
        for a, b, r in ((-.42, -.1, .024), (-.1, .22, .031), (.22, .62, .04), (.6, .64, .047), (-.45, -.41, .03)):
            rod(m, "brass" if r != .04 else "varnish", mid + way * a, mid + way * b, r, 10, tint="gold" if r != .04 else None)


def boards(m):
    """What a visitor reads before he rings: the black plate by the gate, and a board on the fence."""
    with m.at(1.62, 6.62, 0, turn=180):
        m.quads("dark", [[(-.5, -.0285, 1.16), (.5, -.0285, 1.16), (.5, -.0285, 1.74), (-.5, -.0285, 1.74)]], tint="charcoal")      # behind the seams, which are open
        signs.board(m, "THE BIRDMAN'S|HOUSE", 1.0, .58, "built by a wrecker, 1846", "slab", "gold", "#1d2420", edge="line", trim="gold", low="gold", solid=False, hold="posts", lift=1.16, age=.06)
    with m.at(-2.2, 6.9, 0, turn=180):
        signs.board(m, "CARVED BIRDS", 1.25, .34, None, "hand", "cream", SEA, edge="frame", trim=WHITE, solid=False, hold="wall", lift=.52, age=.5)


def flag(m):
    """The island's pelican, from a post of the lower porch."""
    with m.along((X, FRONT), (-X, FRONT), UPPER):
        signs_more.flag(m, "flag_hueso", .95, X + POSTS[1], -.02, -.72, 1.9, wind=.25)


# what stands on the porches ---------------------------------------------------------------------------------------

def at_home(m):
    """In front: two rockers, a picture on the easel, and birds wherever one can sit. Upstairs the glass. Behind, the bench they all come from."""
    with m.at(0, 0, FLOOR):
        for x, turn in ((2.3, 9), (4.45, -14)):
            furniture.rocking_chair(m, x, 3.4, 0, turn, "#7fb0a0")
        props.prop(m, "stool_white", 3.4, 3.3, 0, light=True)
        lathe(m, "gloss", [(.035, 0), (.042, .09), (.036, .09), (.03, .015), (0, .015)], 3.36, 3.3, .585, 10, limit=40, tint="royal")
        easel(m, -3.55, 3.45, 0, 196, "pelican")
        crate(m, -2.5, 3.0, 0, 8, .7, .42, .36, lid=True)
        for k, paint in enumerate(("red", "yellow", "teal")):
            lathe(m, "duct", [(.05, 0), (.05, .12), (.044, .12), (.044, .1), (0, .1)], -2.72 + k * .16, 3.0 + .03 * (k % 2), .375, 9, tint=paint)
        with m.at(-1.66, 3.05, 0, turn=-25):
            birds.wader(m, .98, "#9fb0b6", "mustard", "charcoal", long=.2, plume=True, wing="#7f929a")
        with m.at(1.72, 3.0, 0):
            gardens.potted(m, "snake", tint="#5c9e8c")
        box(m, "rope", (-.55, 2.72, .004), (.55, 3.28, .03), bevel=.008, tint="#a98d62")
        birds.roost(m, [(4.2, FRONT - .15, RAIL, 20), (4.55, FRONT - .15, RAIL, -30), (-4.9, FRONT - .15, RAIL, 160)])
        perch(m, 2.62, FRONT - .5, 2.35, CEILING - FLOOR)
        for x, y, z, turn in ((-2.5, 3.95, 2.3, 120), (-3.5, 3.5, 2.5, 95)):
            with m.at(x, y, z, turn=turn, lean=m.rnd(-9, 9)):
                birds.gull(m, 1.0)
            rod(m, "iron", (x, y, z + .05), (x, y, CEILING - FLOOR), .002, 3, end="none", tint="silver")
    telescope(m, -1.9, FRONT - .75, UPPER, -24)
    with m.at(2.55, FRONT - .13, UPPER + RAIL, turn=12):
        birds.pelican(m, .8)
    workbench(m, -2.9, BACK + .95, FLOOR, 180)
    for k, tone in enumerate(("#efdcb8", "#e2dccd", "#d8c8ad", "#f2dfb8")):
        beam(m, "bare", (-4.5 - .13 * k, REAR - .42 + .04 * k, FLOOR), (-4.42 - .16 * k, REAR - .05, FLOOR + 2.1 - .17 * k), .15, .03, tint=tone)
    crate(m, 3.2, REAR - .5, FLOOR, 82, .7, .5, .36, lid=True)
    with m.at(3.2, REAR - .5, FLOOR + .375, turn=150):
        birds.pelican(m, .7, "#b79a6e", "#c4a97c")
    props.prop(m, "rocker", 4.5, BACK + 1.1, FLOOR, 168, light=True)


def perch(m, x, y, z, top):
    """A macaw on a wooden ring that hangs from the ceiling at top."""
    ring = [(x + .2 * math.cos(a), y, z + .24 + .24 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)]
    loop(m, "varnish", ring, .013, 6)
    rod(m, "iron", (x, y, z + .48), (x, y, top), .004, 4, end="none", tint="black")
    with m.at(x, y, z + .01, turn=-24):
        birds.parrot(m, "royal", "#2f6fb0", "yellow", size=1.15, tail=.42)
