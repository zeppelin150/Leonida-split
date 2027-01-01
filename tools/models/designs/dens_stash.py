"""The stash house: an old two-storey Conch house with its gable to the street, which has not been painted for twenty years, and which somebody has lately been
spending money on. The padlock is new, the camera is new, there are four meters where the neighbours have one, and a silver pipe as thick as a man comes out of a
bedroom window and goes up past the roof. The lab itself is in dens_lab.py.
"""
import math

import numpy as np

from parts import cloth, fittings, gardens, lamps, porch, props, rooftop, roofs, signs_more, street, walls, wear, windows
from parts.signs import lettered
from parts.household import coolbox, gas_bottles, pail
from parts.doors import Door
from parts.windows import Window
from shop.letters import lay, moved, raised
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from . import dens_lab

HALF, BACK, FRONT, EDGE = 6., -8.5, 5.9, 8.46
FLOOR, MID, TOP, RISE, SILL = .6, 3.7, 6.6, 1.9, .3
PAINT, TRIM, RUST = "#a3ac92", "#b5ae9b", "#a5664a"          # what is left of a green, of a white, and the roof


def house(m):
    m.under = "chips"
    feet(m)
    sides = [(HALF, BACK), (HALF, FRONT), (-HALF, FRONT), (-HALF, BACK)]
    wall(m, sides[1], sides[2], front_things(), ((10.6, 5.2, 1.5, 1.1), (1.1, 6.5, 1.2, .7), (4.2, 4.15, 1.5, .35), (8.2, .75, 1.6, .4)), RISE, door=True)
    wall(m, sides[2], sides[3], side_things(1), ((1.5, 4.9, 1.9, 1.5), (5.2, 2.7, 2.4, .8), (10.6, .8, 2.6, .6), (13.2, 4.3, 1.3, 1.7), (8.6, 5.9, 1.6, .5)))          # the side of the weather
    wall(m, sides[0], sides[1], side_things(2), ((5.4, .9, 2.2, .5), (13.1, 5.6, 1.3, .9)))
    wall(m, sides[3], sides[0], back_things(), ((10.9, 1.4, 1.1, 1.1), (4.6, 3.3, 2.2, .6), (7.4, 7., 1.9, .8)), RISE)
    roof(m), veranda(m), on_the_porch(m), the_duct(m), at_the_back(m), along_the_sides(m)
    dens_lab.lab(m)


# the walls ----------------------------------------------------------------------------------------------------

def nailed(count=5, tint="#b59c78", sheet=False):
    """Boards, or one sheet of ply, over a window, put up from outside in a hurry."""
    def draw(m, u):
        if sheet:
            box(m, "freshply", (-u.w / 2 - .09, -.055, -.06), (u.w / 2 + .09, -.035, u.h + .08), bevel=.003, tint="#cbb793")
            return [wear.stain(m, "drip", m.rnd(-.3, .3), u.h, .5, 1., .5, y=-.057)]
        for k in range(count):
            z, a = u.h * (k + .4) / count, m.rnd(-.035, .035)
            beam(m, "bare", (-u.w / 2 - .12, -.055, z - a), (u.w / 2 + m.rnd(.08, .16), -.055, z + a), m.rnd(.13, .17), .022, up=(0, -1, 0), bevel=.003, tint=tint, vary=.12)
    return draw


def sash(room="dark", extra=None, **rest):
    """One of the old windows: tall, narrow, two sashes, whatever is behind it kept from the street."""
    return Window(.86, 1.5, "sash", (2, 1), trim=TRIM, sash="#b9b4a4", room=room, age=.95, extra=extra, **rest)


def front_things():
    """(along, up from the ground, what): the front as one looks at it."""
    shut = dict(shutters="louvre", shade="#50695c", pitch=.06)
    return [(1.9, 1.3, sash("papered")), (3.05, 1.3, sash("papered", nailed(4))), (8.95, 1.3, sash("dark", nailed(sheet=True))), (10.1, 1.3, sash("papered")),
            (2.4, 4.4, sash("papered", **shut)), (9.6, 4.4, sash("dark", hole_for_duct)), (6., 3.85, Door(.95, 2.1, "louvre", "#50695c", trim=TRIM, double=True, step=False, room="dark", age=.95))]


def side_things(which):
    """The long sides: five windows each, no two closed in the same way."""
    kinds = ([sash("papered"), sash("dark", nailed(5)), sash("papered", windows.cooler), sash("papered"), sash("sheer")], [sash("dark", nailed(sheet=True)), sash("papered"), sash("drapes"), sash("papered", nailed(3)), sash("papered", windows.cooler)])[which - 1]
    at = ((3.2, 1.3), (9.4, 1.3), (3.2, 4.4), (7.1, 4.4), (11.4, 4.4)) if which == 1 else ((3.4, 1.3), (9.2, 1.3), (3.2, 4.4), (7.1, 4.4), (11.2, 4.4))
    return [(x, z, u) for (x, z), u in zip(at, kinds)]


def back_things():
    return [(3.9, 1.3, sash("papered", nailed(6))), (8.6, .62, Door(.9, 2.05, "flush", "#7a8183", trim="#8d8f8c", case="none", step=False, knob="lever")), (2.8, 4.4, sash("drapes")), (6., 4.4, sash("papered")), (9.4, 4.4, sash("boxes"))]


def wall(m, a, b, things, bald, rise=0., door=False):
    """Lapped boards with most of their paint gone, corner boards, a board between the floors, and a sill beam on piers.
    bald: where the sun and the rain have had it down to the wood."""
    long = math.dist(a, b)
    shape = walls.gable(long, TOP - SILL, rise, SILL) if rise else [(0, SILL), (long, SILL), (long, TOP), (0, TOP)]
    holes = [u.hole(x, z) for x, z, u in things] + [(5.38, SILL, 6.62, 2.81)] * door
    with m.along(a, b):
        walls.siding(m, shape, holes, PAINT, .15, .024, age=.95, bare="#a89f92", spots=bald)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
        walls.corner(m, 0, SILL - .02, TOP, .13, .026, TRIM, side=1), walls.corner(m, long, SILL - .02, TOP, .13, .023, TRIM, side=-1)
        beam(m, "paint", (0, -.026, MID - .1), (long, -.026, MID - .1), .2, .03, up=(0, -1, 0), bevel=.005, tint=TRIM) if not door else None
        beam(m, "bare", (0, .06, SILL - .06), (long, .06, SILL - .06), .12, .2, bevel=.006, tint="#8d857a")
        wear.band(m, "splash", 0, long, SILL, .9, .7, y=-.028, holes=holes)
        gardens.weeds(m, long, (.55, .1)[door], plain=True)
        wear.band(m, "streaks", 0, long, TOP - .05, 2.1, .75, y=-.03, holes=holes)
        for x, z, u in things:          # the paint goes first where the rain drips off the sills
            wear.stain(m, "drip", x + m.rnd(-.2, .2), z - .05, .8, m.rnd(.7, 1.3), .75, y=-.031)
        if door:
            doorway(m), gable_end(m)


def gable_end(m, x=HALF):
    """Under the ridge: a slatted opening for the attic, a fan that was sawn with love in 1905 and has lost three of its rays, and wasps' mud."""
    z = 7.05
    box(m, "gloss", (x - .48, -.05, z - .07), (x + .48, 0, z), bevel=.006, hide="f", tint=TRIM), box(m, "dark", (x - .36, -.03, z), (x + .36, -.005, z + .72), bevel=0, hide="f")
    for s in (-1, 1):
        box(m, "gloss", (x + s * .4 - .05, -.045, z), (x + s * .4 + .05, 0, z + .76), bevel=.006, hide="f", tint=TRIM)
    box(m, "gloss", (x - .48, -.055, z + .72), (x + .48, 0, z + .82), bevel=.006, hide="f", tint=TRIM), windows.slats(m, x - .36, x + .36, z + .01, z + .72, "#50695c", .075, y=-.02)
    for k, a in enumerate(np.radians(np.arange(15, 166, 15))):
        if k not in (2, 3, 8):
            beam(m, "gloss", (x + .2 * math.cos(a), -.05, TOP + 1.37 + .1 * math.sin(a)), (x + 1.15 * math.cos(a), -.05, TOP + 1.37 + .36 * math.sin(a)), .05, .025, up=(0, -1, 0), bevel=.004, tint=TRIM)
    beam(m, "gloss", (x - 1.5, -.05, TOP + 1.34), (x + 1.5, -.05, TOP + 1.34), .1, .04, up=(0, -1, 0), bevel=.005, tint=TRIM)
    box(m, "paint", (x - .36, -.06, 6.66), (x + .36, -.02, 6.94), bevel=.008, hide="f", tint="#50695c")          # the year, cut out of boards, on a board of its own
    raised(m, "gloss", moved(lay("1905", "slab", .19, space=.06), x, 6.8), .016, -.06, TRIM)


def doorway(m, x=6.):
    """The frame that the steel door hangs in, as deep as the wall."""
    for s in (-1, 1):
        box(m, "paint", (x + s * .59 - .03, -.03, FLOOR), (x + s * .59 + .03, .262, 2.745), bevel=.004, tint=TRIM), box(m, "gloss", (x + s * .68 - .07, -.035, FLOOR), (x + s * .68 + .07, -.0, 2.78), bevel=.006, hide="f", tint=TRIM)
    box(m, "paint", (x - .62, -.03, 2.745), (x + .62, .262, 2.81), bevel=.004, tint=TRIM), box(m, "gloss", (x - .8, -.05, 2.78), (x + .8, 0, 2.94), bevel=.006, hide="f", tint=TRIM)
    box(m, "tread", (x - .6, -.06, FLOOR - .02), (x + .6, .26, FLOOR + .012), bevel=0)


def feet(m):
    """Piers of block and the dark between them, with lattice that the cats have been through."""
    for x in np.linspace(-HALF + .2, HALF - .2, 5):
        for y in (BACK + .2, -5., -1.4, 2.2, FRONT - .2):
            porch.pier(m, x, y, -.6, SILL - .12, .36, "block", "#b5b0a4", cap=False)
    floor(m, "dark", [(HALF, BACK), (HALF, FRONT), (-HALF, FRONT), (-HALF, BACK)][::-1], SILL + .1, flip=True)


# the roof -----------------------------------------------------------------------------------------------------

def roof(m):
    """Crimped tin gone brown, with new sheets where the worst was."""
    with m.at(0, (FRONT + BACK) / 2, turn=90):
        slopes = roofs.gable(m, FRONT - BACK, 2 * HALF, TOP, RISE, roofs.Style("crimp", tint=RUST, trim=TRIM, under="#8f9a8c", age=.95), over=.45, rake=.4)
        rooftop.spread(m, slopes[0], "crimp", ["patch", "patch", "stack", "mess"], top=8.5), rooftop.spread(m, slopes[1], "crimp", ["patch", "vent", "patch"], top=8.5)


def the_duct(m, x=-3.6, z=5.15):
    """Out of the window on the right, round two bends, up past the eave and the roof, with a fan box on the way. Shiny, strapped to the gable with whatever there was."""
    y = FRONT + .46
    line = [(x, FRONT - .05, z), (x, FRONT + .2, z), (x, y - .06, z + .07), (x, y, z + .3)] + [(x, y, z + .3 + .2 * k) for k in range(1, 15)]
    tube(m, "chrome", line, np.array([.2, .2, .2, .2] + [.2 if k % 2 else .212 for k in range(1, 15)]), 14, tint="#dfe3e4")
    top = z + 3.1
    lathe(m, "chrome", [(.2, top - .05), (.33, top), (.33, top + .22), (.2, top + .34), (0, top + .36)], x, y, seg=16, tint="#cfd4d5"), lathe(m, "dark", [(.3, top + .01), (.2, top + .01)], x, y, seg=16)
    box(m, "steel", (x - .3, y - .26, z + .55), (x + .3, y + .3, z + 1.1), bevel=.015, tint="#9aa2a4"), box(m, "plastic", (x - .08, y + .3, z + .7), (x + .08, y + .36, z + .95), bevel=.01, tint="#d8b32e")
    fittings.cable(m, (x - .08, y + .33, z + .7), (x - .5, FRONT + .03, z - .3), .15)
    for h in (6.05, 6.95, 7.7):
        wall_y = FRONT + .02
        if h < 7.3:
            for s in (-1, 1):
                rod(m, "zinc", (x + s * .22, wall_y, h), (x + s * .22, y, h), .012, 5, end="none")
        lathe(m, "zinc", [(.216, h - .025), (.222, h), (.216, h + .025)], x, y, seg=14, limit=70)
    for s in (-1, 1):          # wires to the roof, or the first storm has it
        rod(m, "iron", (x, y, 7.9), (x + s * 1.1, FRONT - .9, 7.1 + (1. if s > 0 else -.25)), .004, 4, end="none", tint="#4a4a48")


def hole_for_duct(m, u):
    """Ply over the window with a round hole sawn in it and foam squeezed round the pipe."""
    z = 5.15 - 4.4
    plate(m, "freshply", [(-.52, -.06), (.52, -.06), (.52, u.h + .08), (-.52, u.h + .08)], .02, y=-.055, tint="#cbb793")
    lathe_ring(m, 0, z)


def lathe_ring(m, x, z):
    """Yellow foam that has swollen out of a gap and gone hard."""
    a = np.linspace(0, 2 * math.pi, 19)
    r = .225 + np.append(m.dice.uniform(-.012, .018, 18), 0)
    r[-1] = r[0]
    wide = np.append(m.dice.uniform(.03, .055, 18), 0)
    wide[-1] = wide[0]
    tube(m, "smooth", np.stack([x + r * np.cos(a), 0 * a - .065, z + r * np.sin(a)], -1), wide, 6, end="none", tint="#d6b463")


# the porch ----------------------------------------------------------------------------------------------------

def veranda(m):
    """Five posts, a rail with gaps in it, a lean roof, steps of concrete."""
    porch.deck(m, -HALF, FRONT + .02, HALF, EDGE, FLOOR, tint="#9a938a", age=.95)
    xs = (-5.85, -3., -1.02, 1.02, 3., 5.85)
    for x in xs:
        porch.pier(m, x, EDGE - .2, -.6, FLOOR - .2, .34, "block", "#b5b0a4", cap=False)
        porch.column(m, x, EDGE - .14, FLOOR, 3.18, "chamfer", .13, TRIM)
    beam(m, "paint", (-HALF, EDGE - .14, 3.27), (HALF, EDGE - .14, 3.27), .12, .18, bevel=.006, tint=TRIM)
    with m.at(0, (FRONT + EDGE) / 2):
        roofs.shed(m, 2 * HALF, EDGE - FRONT, 3.36, 3.72, roofs.Style("crimp", tint="#b07a58", trim=TRIM, under="haint", age=.95), over=.2, side=.2)
    porch.rail(m, (xs[0], EDGE - .14, FLOOR), (xs[1], EDGE - .14, FLOOR), "sawn", .9, TRIM), porch.rail(m, (xs[3], EDGE - .14, FLOOR), (xs[4], EDGE - .14, FLOOR), "sawn", .9, TRIM)
    for a, b in ((xs[1], xs[2]), (xs[4], xs[5])):          # here only the top rail is left, and a board somebody put across
        beam(m, "paint", (a, EDGE - .14, FLOOR + .88), (b, EDGE - .14, FLOOR + .88), .08, .05, bevel=.005, tint=TRIM), beam(m, "bare", (a, EDGE - .09, FLOOR + .3), (b, EDGE - .09, FLOOR + .52), .02, .14, bevel=.004, tint="#b59c78")
    for s in (-1, 1):
        porch.rail(m, (s * (HALF - .14), EDGE - .14, FLOOR), (s * (HALF - .14), FRONT + .05, FLOOR), "sawn", .9, TRIM)
    porch.steps(m, 1.6, FLOOR + .1, 0, EDGE, -.1, 0, stuff="cement", tint="#b3aca0", solid=True)
    porch.skirt(m, (HALF, EDGE - .05), (1., EDGE - .05), 0., FLOOR - .05, "slats", "#8d9683", .9), porch.skirt(m, (-1., EDGE - .05), (-HALF, EDGE - .05), 0., FLOOR - .05, "slats", "#8d9683", .9)


def on_the_porch(m):
    """Where the lookout sits all night: a bench out of a van, his cool box, his tins, and a screen that shows him the street."""
    with m.at(3.1, 6.55, FLOOR, turn=4):
        van_seat(m)
    coolbox(m, 4.35, 6.5, FLOOR, 12, "#3f6f8f"), pail(m, 1.72, 7.1, FLOOR, 0, "#4d4f50")
    for k in range(9):
        lathe(m, "chrome", [(.03, 0), (.033, .01), (.033, .11), (.026, .122), (0, .12)], 1.7 + m.rnd(-.3, .4), 7.1 + m.rnd(-.35, .4), FLOOR, 8, tint=m.pick(("#b33a2c", "#d8d4c8", "#2f5f8a", "#c9a23a")))
    props.prop(m, "radio", 4.3, 6.52, FLOOR + .4, 190), props.prop(m, "fan", 5.2, 6.4, FLOOR, 130, light=True)
    gas_bottles(m, -5.2, 6.25, FLOOR, 3, cage=False, tint="#c9c5b8"), props.pile(m, ["sack_cement", "drum_plastic", "jerrycan", "bucket"], -3.6, 6.35, FLOOR, 1.5, .6)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        street.camera(m, 7.25, 0, 3.05, "box", turn=-25), street.camera(m, .5, 0, 3.0, "dome"), lamps.bulkhead(m, 4.95, 0, 2.55, age=.6)
        street.intercom(m, 7.0, 0, 1.75), signs_more.notice(m, "no_parking", 4.3, 2.1, .36, hold="plate")
        fittings.conduit(m, ((7.25, 0, 3.05), (7.25, 0, 3.3), (11.7, 0, 3.3)), .01)
    with m.at(0, EDGE - .05, FLOOR + .62, turn=180), m.at(3.05, 0, 0, lean=3):
        box(m, "bare", (-.3685, -.004, -.2085), (.3685, .016, .2085), bevel=0, tint="#a39a8a")
        lettered(m, (("PROPIEDAD", "block", "#b3261e", 0, .09, .6, .12), ("PRIVADA", "block", "#b3261e", 0, -.08, .6, .15)), .74, .42, tint="#e9e4d4", age=.5)


def van_seat(m):
    """A bench seat that was unbolted from a van: three cushions of ribbed vinyl, one split, belts hanging down, on its own steel frame."""
    for s in (-.72, 0, .72):
        box(m, "canvas", (s - .34, -.28, .26), (s + .34, .3, .44), bevel=.05, tint="#94714f", vary=.05)
        with m.at(s, -.3, .42, tip=14):
            box(m, "canvas", (-.34, -.09, 0), (.34, .07, .62), bevel=.05, tint="#94714f", vary=.05), box(m, "canvas", (-.14, -.08, .64), (.14, .04, .82), bevel=.04, tint="#7d5f42")
    for x in (-.9, .9):
        for y in (-.2, .22):
            rod(m, "steel", (x, y, 0), (x * .96, y, .28), .02, 6, tint="#4c4f50")
        rod(m, "steel", (x, -.25, .03), (x, .28, .03), .02, 6, tint="#4c4f50")
    for x in (-.37, .36):
        tube(m, "canvas", [(x, -.24, .5), (x + .02, .1, .47), (x + .06, .33, .4), (x + .05, .36, .1)], .016, 4, tint="#2b2b2b")
    box(m, "canvas", (.5, .05, .438), (.86, .12, .447), bevel=0, tint="#d8c48a")          # the split, and the foam in it


# round the house ----------------------------------------------------------------------------------------------

def along_the_sides(m):
    """Meters, more cable than a house needs, coolers that never stop, and what was carried out of the kitchen when the vats came."""
    with m.along((HALF, BACK), (HALF, FRONT)):
        for k in range(4):
            fittings.meter(m, 12.2 + .5 * k, 0, 1.75, top=3.9, foot=.1, plain=k > 0)
        for x in (5.2, 6.3):
            rooftop.split(m, x, 2.3)
        rooftop.runs(m, ((5.3, 0, 2.3), (5.3, 0, .7), (1.2, 0, .7)), 4), fittings.vent(m, 7.6, 0, 1.1, .6, .6, "louvre", "#8d9294", .8)
        for x, z in ((3.4, 3.45), (9.2, 3.45), (11.2, 6.45)):
            wear.stain(m, "soot", x, z, 1.1, .5, .5, y=-.03)
    with m.along((-HALF, FRONT), (-HALF, BACK)):
        fittings.tap_and_hose(m, 1.2, 0, .8), fittings.downpipe(m, 14.1, 0, .1, 6.5, out=.4, tint=TRIM)
        for k, x in enumerate((6.1, 6.95)):
            street.wheelie_bin(m, x, -.55, 0, 4 - 9 * k, ajar=40. * (1 - k))
        for k in range(5):
            props.prop(m, "binbag", 7.7 + .5 * k, -.45 - m.rnd(0, .2), 0, m.rnd(0, 360), light=True)
        with m.at(4.9, -.045, 0):
            gardens.fig(m, 3.2, 5.2, .75, plain=True)
        for x, z in ((3.2, 3.45), (9.4, 3.45)):
            wear.stain(m, "soot", x, z, 1.1, .5, .5, y=-.03)


def at_the_back(m):
    """Steps to a steel door, and drums under a tarpaulin that is a little too short."""
    with m.along((-HALF, BACK), (HALF, BACK)):
        porch.steps(m, 1.2, FLOOR + .1, 8.6, 0, -.1, 180, stuff="cement", tint="#b3aca0", solid=True)
        a, b, c, d = Door(.9, 2.05, "flush", case="none", step=False).hole(8.6, .62)          # the steel frame that came with the door, over the ends of the boards
        for lo, hi in (((a - .06, -.05, b), (a + .008, .01, d + .06)), ((c - .008, -.05, b), (c + .06, .01, d + .06)), ((a + .008, -.05, d - .008), (c - .008, .01, d + .06))):
            box(m, "steel", lo, hi, bevel=.005, hide="f", tint="#7c7f7d")
        nose, z = -.032, b + .004          # its sill, bent down over the boards' edge, or one looks down under the floor
        m.quads("steel", [[(a, nose, z), (c, nose, z), (c, .14, z), (a, .14, z)], [(a, nose, z - .025), (c, nose, z - .025), (c, nose, z), (a, nose, z)]], tint="#7c7f7d")
        lamps.floodlight(m, 8.6, 0, 3.15, heads=2), street.camera(m, 9.6, 0, 3.1, "box", turn=30)
        fittings.conduit(m, ((9.6, 0, 3.1), (9.6, 0, 3.4), (11.6, 0, 3.4)), .01)
        for k in range(5):
            dens_lab.drum(m, 1.1 + .6 * (k % 3) + .3 * (k // 3), -.45 - .55 * (k // 3), 0, "#2f5f93")
        cover = [[(.7 + 1.9 * u, -1.3 + 1.15 * v, .93 + .035 * math.sin(u * 7 + v * 5) - .5 * max(0, abs(u - .5) - .42) * 6 * .5 - .45 * max(0, .25 - v)) for u in np.linspace(0, 1, 13)] for v in np.linspace(0, 1, 9)]
        m.both("canvas", cover, tint="#5c6a52")
