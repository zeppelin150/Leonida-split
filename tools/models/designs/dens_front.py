"""The street front of Banco Guardia, whole or shot to pieces (see dens_hurt.py). An old cigar maker's house in Little Cuba: cream render, a salmon foot and band,
green shutters, an iron balcony, and the brass that the bank put on it.

Everything stands in the wall's own frame: x from 0 at its left end as seen from the street to 18, z up, outside is -y. The openings of the ground floor stay
empty: the glass is models of its own, which can be smashed.
"""
import math

import numpy as np

from parts import cloth, fittings, gardens, lamps, military, mouldings, orders, rooftop, signs, stone, street, wear
from parts.screens import railing
from parts.walls import reveals
from parts.windows import Window
from shop import letters
from shop.solids import box, floor, panel, plate, sweep

from .dens_hurt import THICK, WIDE, Shot, Whole, brickwork, niche, rendered_end, skin
from .dens_shot import fallen, loose_letters, ragged_reveals, wrecked_balcony, wrecked_window

CREAM, SALMON, TRIM, GREEN, GOLD = "#e7dab0", "#cc8a76", "#ece3ca", "#2d6f5c", "#b09a6c"
SILL, HEAD, LINTEL = .7, 4.2, 3.4
PANES = tuple((9 - b, SILL, 9 - a, HEAD) for a, b in ((4.9, 8.), (1.5, 4.6), (-4.6, -1.5), (-8., -4.9)))
DOOR = (7.85, 0., 10.15, LINTEL)
FIELD = "#37705f"          # the green field behind the brass letters
UPPER, TALL = 6.02, 2.6
ABOVE = tuple(9 - k * 3.4 for k in range(-2, 3))[::-1]          # the middles of the shuttered windows, from the left
LEDGE, OUT, SLAB = 5.95, 1.3, .17                                # the balcony: its floor, how far it stands out, how thick it is
BROKEN = (9 + 3.4, 9 - 3.4, 9 - 6.8)          # the windows that lose their glass and one leaf of their shutters


def street_front(m, hurt):
    wall = Shot() if hurt else Whole()
    m.under = "spallbrick"
    with m.along((9, 10), (-9, 10)):
        masonry(m, wall)
        ground(m, wall), upstairs(m, wall), crown(m, wall)
        if hurt:
            wrecked_balcony(m, balcony, guard), fallen(m, wall)
        else:
            balcony(m, .4, WIDE - .4)
            for a, b in zip(RAILS, RAILS[1:]):
                guard(m, a, b)
            guard_ends(m, (.4, WIDE - .4)), on_the_balcony(m)
        names(m, wall), fixtures(m, wall)


ZONES = ((.02, SILL, SALMON), (SILL, 4.3, CREAM), (4.3, 4.8, SALMON), (4.8, 10.92, CREAM))          # from, to, paint


# the wall -----------------------------------------------------------------------------------------------------

def masonry(m, wall):
    """The wall itself: its render in three colours, its openings, and both its faces."""
    upper = [(x - .75, UPPER, x + .75, UPPER + TALL) for x in ABOVE]
    (hurt_masonry if wall.hurt else whole_masonry)(m, wall, upper)
    for x, s in ((0, 1), (WIDE, -1)):          # its two ends, which the side walls of the house meet. Near a hole the brick shows there
        for a in np.arange(.02, 10.7, .34):
            if rendered_end(wall, x, a + .17):
                u = x - .002 * s * wall.hurt          # a hair in front of the brick
                m.quads("stucco", [[(u, THICK, a), (u, 0, a), (u, 0, a + .34), (u, THICK, a + .34)][::s]], tint=SALMON if a < SILL - .24 or 4.2 < a < 4.7 else CREAM)


def whole_masonry(m, wall, upper):
    """The wall as the bank paints it each spring."""
    holes = [*PANES, DOOR, *upper]
    for z0, z1, tint in ZONES:
        mine = [(h[0], max(h[1], z0), h[2], min(h[3], z1)) for h in holes if h[1] < z1 and h[3] > z0]
        panel(m, "stucco", [(0, z0), (WIDE, z0), (WIDE, z1), (0, z1)], mine, 0, .8, tint=tint)
    panel(m, "smooth", [(0, .02), (WIDE, .02), (WIDE, 10.9), (0, 10.9)], [*PANES, DOOR], THICK, 1.2, flip=True, tint="cream")
    reveals(m, [*PANES, (DOOR[0], .004, *DOOR[2:])], THICK, "stucco", CREAM, "lrtb")          # the doorway's foot lies a hair over the ground
    worn(m, holes)


def hurt_masonry(m, wall, upper):
    """The wall with its holes: render, two leaves of brick, plaster."""
    lost = [h for h in upper if is_broken(h[0] + .75)]
    kept, holes = [h for h in upper if h not in lost], [*PANES, DOOR, *upper]
    eased = [(a, b + .004 * (b > 1), c, d - .004) for a, b, c, d in (*PANES, DOOR, *lost)]          # the render inside an opening lies a hair before the brick
    for z0, z1, tint in ZONES:
        skin(m, wall, [*eased, *kept], z0, min(z1, 10.9), tint, x0=-.002, x1=WIDE + .002, hem=True)
    lined = [*PANES, DOOR, *kept]
    brickwork(m, wall, holes, 10.9, .03, .25, 3, lined=lined), brickwork(m, wall, holes, 10.9, .25, THICK - .02, 8, high=.166, long=.3, through=.74, lined=lined)
    skin(m, wall, eased, .02, 10.9, "cream", THICK, .02, x0=-.002, x1=WIDE + .002, flip=True, off=1.05, step=.17, stuff="smooth", hem=True, backs=kept)
    for h in kept:
        niche(m, wall, h, .255, THICK - .017)
    ragged_reveals(m, wall, [*PANES, DOOR], 0, THICK, CREAM), ragged_reveals(m, wall, lost, 0, .032, CREAM, True), ragged_reveals(m, wall, lost, THICK - .03, THICK, "cream", True)


def is_broken(x):
    """Whether the window over x is one that the cannon took."""
    return any(abs(k - x) < .1 for k in BROKEN)


def worn(m, holes):
    """Where the weather has got at it: under the balcony's ends, at the foot, below the cornice."""
    wear.patches(m, "spallbrick", 0, WIDE, .05, 1.5, .22, holes=holes, low=.5, big=1.)
    wear.patches(m, "spallbrick", 0, WIDE, 8.7, 10.2, .16, holes=holes, big=1.)
    wear.band(m, "splash", 0, WIDE, .05, .6, .7, holes=holes)
    wear.band(m, "streaks", 0, WIDE, 10.3, 1.5, .55, holes=holes)
    wear.band(m, "streaks", 0, WIDE, 5.75, .9, .5, holes=holes)
    for x, z, h in ((3.9, 9.9, 1.5), (13.9, 9.2, 1.7), (.7, 7.4, 1.5), (17.3, 6.2, 1.3), (5.0, 5.1, .7)):
        military.cracks(m, x, z, h, y=-.004, strength=.7)
    for x, z, h in ((1.9, 9.1, 1.7), (16.6, 8.4, 1.6), (13.9, 5.3, 1.1)):
        wear.stain(m, "rustrun", x, z, .3, h, .35)


# the ground floor ---------------------------------------------------------------------------------------------

def turned(a, b):
    """The line of a ledge from a to b. At a corner of the house it goes on round it, as far as the wall is thick: there the side wall's ledge takes over."""
    return [(0, THICK)] * int(a < .05) + [(a, 0), (b, 0)] + [(WIDE, THICK)] * int(b > WIDE - .05)


def ground(m, wall):
    """Piers with flat columns between big panes, a foot with painted tiles in it, a band over all of it, and the door under its clock."""
    for z, h, out, kind, stuff, tint in ((.03, .16, .07, "base", "stone", "#a9a294"), (SILL - .1, .1, .075, "sill", "stone", TRIM), (4.22, .1, .09, "cap", "stone", TRIM), (4.78, .13, .12, "shelf", "stone", TRIM)):
        stretches = ((0, DOOR[0]), (DOOR[2], WIDE)) if z < SILL else ((0, WIDE),)
        for p, q in [v for a, b in stretches for v in wall.spans(a, b, z)]:
            mouldings.moulding(m, turned(p, q), kind, z, h, out, stuff=stuff, tint=tint, ends=True)
    door_frame(m, wall)
    for h in PANES:
        tiled(m, wall, h[0] + .12, h[2] - .12), window_frame(m, wall, h)
    piers(m, wall), over_the_door(m, wall)


def piers(m, wall):
    """Flat columns between the panes, and a panel of stone at each end, as far as they still hang on anything."""
    for x, w in ((4.25, .26), (13.75, .26), (7.675, .29), (10.325, .29)):
        if wall.ok(x, 2.4, 1.5):
            orders.pilaster(m, x, SILL if abs(x - 9) > 2 else .2, 4.22, w, .07, flutes=3, tint=TRIM)
            if wall.hurt:                                            # one of them stands free at its head
                m.quads("stone", [[(x + p, .0185, z0), (x - p, .0185, z0), (x - p, .0185, z1), (x + p, .0185, z1)] for p, z0, z1 in ((w / 2, 3., 4.2), (w * .66, 4.187, 4.215))], tint=TRIM)
    for x in (.5, WIDE - .5):
        if wall.ok(x, 2.4, 1.2):
            stone_panel(m, x, 2.45, .62, 3.)


def tiled(m, wall, x0, x1, z0=.24, z1=.56):
    """Blue and white tiles let into the foot under a window, in a moulded frame."""
    for a, b in wall.spans(x0, x1, .4, 1.1):
        box(m, "stone", (a, -.022, z0), (b, .01, z1), bevel=.005, hide="f", tint=TRIM)
        m.quads("azulejoband", [[(a + .035, -.025, z0 + .035), (b - .035, -.025, z0 + .035), (b - .035, -.025, z1 - .035), (a + .035, -.025, z1 - .035)]],
                [(a, 0), (b, 0), (b, .3), (a, .3)], tint="#d8d4c8")


def window_frame(m, wall, h):
    """What stays when the glass goes: a sill of marble, a moulded edge, and the brass bed the glass sits in, .27 back from the face."""
    x0, z0, x1, z1 = h
    for a, b in wall.spans(x0, x1, z0, .95):
        box(m, "marble", (a, -.06, z0 - .02), (b, THICK + .05, z0 + .018), bevel=.008, tint="#d9d3c4")
    if wall.hurt:
        return
    for x, s in ((x0, 1), (x1, -1)):
        box(m, "brass", (min(x, x + s * .03), .2, z0 + .018), (max(x, x + s * .03), .34, z1), bevel=.004, hide="tb", tint=GOLD)
        out = x - s * .0015          # a hair into the jamb, whose back lies in the plane of this edge
        box(m, "gloss", (min(out, x + s * .05), .0, z0 + .018), (max(out, x + s * .05), .05, z1), bevel=.01, hide="tb", tint=TRIM)
    box(m, "brass", (x0, .2, z1 - .03), (x1, .34, z1), bevel=.004, hide="lrt", tint=GOLD)
    box(m, "gloss", (x0, 0, z1 - .05), (x1, .05, z1), bevel=.01, hide="lrt", tint=TRIM)


def door_frame(m, wall):
    """The bronze the doors hang in. It takes up what the leaves leave of the opening."""
    x0, _, x1, z = DOOR
    for a, b in ((x0, x0 + .055), (x1 - .055, x1)):
        if wall.ok((a + b) / 2, 1.4, 1.1):
            box(m, "brass", (a, .2, .02), (b, .34, z - .05 if wall.ok(a, 3.2) else 1.9), bevel=.004, hide="b", tint=GOLD)
    if not wall.hurt:
        box(m, "brass", (x0, .2, z - .085), (x1, .34, z), bevel=.004, hide="lrt", tint=GOLD)


def stone_panel(m, x, z, w, h):
    """A raised field on a bare pier, with a smaller one sunk in it."""
    box(m, "stone", (x - w / 2, -.03, z - h / 2), (x + w / 2, .01, z + h / 2), bevel=.012, hide="fk", tint=TRIM)
    mouldings.sunk(m, x - w / 2 + .01, z - h / 2 + .01, x + w / 2 - .01, z + h / 2 - .01, .07, .02, y=-.03, tint=TRIM)


def over_the_door(m, wall):
    """A lintel on two brackets, and the clock that is right twice a day."""
    if not wall.ok(9, 3.85):
        return
    box(m, "stone", (DOOR[0] - .05, -.03, LINTEL - .0015), (DOOR[2] + .05, .02, LINTEL + .1), bevel=.01, hide="f", tint=TRIM)
    clock(m, 9, 3.86, .29)
    for s in (-1, 1):
        mouldings.carved(m, "swag", 9 + s * .72, 3.86, .6, .3, y=-.01, tint=TRIM)


def clock(m, x, z, r):
    """A brass clock with a white face."""
    from shop.solids import beam, lathe
    with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "brass", [(r, 0), (r, .07), (r - .03, .09), (r - .05, .06)], seg=24, limit=40, tint=GOLD)
        lathe(m, "gloss", [(r - .045, .062), (0, .063)], seg=24, tint="#f2ead6")
        for k in range(12):
            a = math.radians(30 * k)
            p = [(math.sin(a) * v, math.cos(a) * v, .068) for v in (r * .62, r * .74)]
            beam(m, "gloss", *p, .018 if k % 3 == 0 else .01, .006, up=(0, 0, 1), bevel=0, end="none", tint="black")
        for a, far, w in ((math.radians(312), .42, .02), (math.radians(54), .62, .014)):
            beam(m, "gloss", (-math.sin(a) * .03, -math.cos(a) * .03, .074), (math.sin(a) * r * far, math.cos(a) * r * far, .074), w, .008, up=(0, 0, 1), bevel=0, tint="black")


# upstairs -----------------------------------------------------------------------------------------------------

def upstairs(m, wall):
    """Five tall windows onto the balcony, each between louvred shutters and under a hood on brackets."""
    for x in ABOVE:
        with m.at(x, 0, UPPER):
            (wrecked_window(m, wall, x, UPPER, TALL, GREEN) if wall.hurt and is_broken(x) else tall_window(m, wall, x))
        for a, b in wall.spans(x - .98, x + .98, 9.05, 1.05):
            mouldings.moulding(m, [(a, 0), (b, 0)], "shelf", UPPER + TALL + .46, .16, .24, tint=TRIM, ends=True, joint=0)
        for s in (-1, 1):
            if wall.ok(x + s * .84, 8.95):
                mouldings.console(m, x + s * .84, UPPER + TALL + .46, .11, .3, .18, tint=TRIM)


def tall_window(m, wall, x):
    """One of them with everything still in it."""
    pane = Window(1.5, TALL, "casement", (1, 4), trim=TRIM, sash="#f0ebdd", case="band", wide=.12, shutters="louvre", shade=GREEN, pitch=.07 if wall.hurt else .055, room="office", age=.7, deep=.16)
    pane.draw(m)
    if wall.ok(x, 8.95):
        mouldings.carved(m, "shell", 0, TALL + .3, .42, .22, tint=TRIM)
    if wall.hurt:          # one sees it from inside through the holes
        box(m, "ply", (-.85, .2, -.28), (.85, .26, TALL + .1), bevel=0, tint="#b7a48a"), box(m, "stone", (-.8, .02, -.07), (.8, .2, -.006), bevel=0, tint="#a39c8c")
        for s in (-1, 1):
            box(m, "bare", (s * .785 - .03, .04, -.006), (s * .785 + .03, .2, TALL + .04), bevel=0, tint="#8d7a62")


def crown(m, wall):
    """Corner stones, a cornice with teeth, and the edge of the roof."""
    if wall.hurt:
        stones_left(m, wall)
    else:
        for x, s in ((0, 1), (WIDE, -1)):
            stone.quoins(m, x, 4.95, 10.28, s, .62, .4, .44, .05, tint=TRIM)
    for a, b in wall.spans(0, WIDE, 10.45, 1.02):
        mouldings.cornice(m, turned(a, b), 10.22, .42, .42, tint=TRIM, age=.6)
    for a, b in wall.spans(0, WIDE, 10.9, 1.):
        mouldings.coping(m, [(a, THICK / 2), (b, THICK / 2)], 10.9, .62, .1, "flat", tint="#d8cfb8")


def stones_left(m, wall):
    """The corner stones that are still there."""
    for z in (5.2, 6.1, 7., 7.9, 8.8, 9.7):
        for x in (.25, WIDE - .25):
            if wall.ok(x, z, 1.15) and wall.ok(x, z + .4, 1.15):
                box(m, "stone", (x - .25, -.05, z), (x + .25, .01, z + .42), bevel=.012, hide="f", tint=TRIM)


def names(m, wall):
    """The bank's name in brass on two rails under the balcony, and the old house's in render over the windows."""
    fascia(m, wall)
    if not wall.hurt:
        brass_letters(m, letters.moved(letters.lay("BANCO GUARDIA", "carved", .475, space=.05), 9, 5.32))
        signs.raised(m, "CASA GUARDIA", .42, 9, 9.72, "slab", SALMON, "#a96a58", rust=0, deep=.04, off=.0)
        return
    loose_letters(m)


def fascia(m, wall, x0=5.74, x1=12.26, z0=4.96, z1=5.68):
    """The field behind the bank's name, in the green of the shutters, in a narrow frame: brass alone would be lost in the balcony's shade."""
    if wall.hurt:
        skin(m, wall, [], z0, z1, FIELD, y=-.005, thick=.004, stuff="paint", x0=x0, x1=x1, off=1.2)
    else:
        m.quads("paint", [[(a, -.005, z0), (b, -.005, z0), (b, -.005, z1), (a, -.005, z1)] for a, b in zip(np.linspace(x0, x1, 8), np.linspace(x0, x1, 8)[1:])], tint=FIELD)
    for z in (z0, z1):
        for a, b in wall.spans(x0, x1, z, 1.2):
            box(m, "gloss", (a - .03, -.03, z - .03), (b + .03, 0, z + .03), bevel=.008, hide="f", tint=TRIM)
    for x in (x0, x1):
        if wall.ok(x, 5.3, 1.2):
            box(m, "gloss", (x - .03, -.028, z0), (x + .03, 0, z1), bevel=.008, hide="ftb", tint=TRIM)


def brass_letters(m, drawn):
    """Solid letters of brass, standing off the wall on two flat bars."""
    letters.raised(m, "gloss", drawn, .05, -.055, "#e9c260", "#9a7430")
    for z in (5.2, 5.46):
        box(m, "brass", (5.9, -.055, z), (12.1, -.04, z + .03), bevel=0, tint="#8a6a2c")


# the balcony --------------------------------------------------------------------------------------------------

RAILS = (.4, 3.27, 6.13, 9., 11.87, 14.73, WIDE - .4)


def balcony(m, x0, x1, brackets=(.62, 2.45, 4.25, 5.6, 12.4, 13.75, 15.55, WIDE - .62)):
    """A slab with a moulded edge on iron joists, and under its ends brackets of stone. Its floor is tiled."""
    low = LEDGE - SLAB
    box(m, "smooth", (x0, -OUT, low), (x1, -.002, LEDGE - .012), bevel=.01, hide="t" if x0 > 1 else "ft", tint="#e2d8bf")
    floor(m, "terracotta", [(x0 + .02, -OUT + .05), (x1 - .02, -OUT + .05), (x1 - .02, 0), (x0 + .02, 0)], LEDGE, tint="#cfc4b4")
    if x0 > 1:          # where the wall is gone one sees the ends of it all from behind
        m.quads("terracotta", [[(x1 - .02, 0, LEDGE - .02), (x0 + .02, 0, LEDGE - .02), (x0 + .02, 0, LEDGE), (x1 - .02, 0, LEDGE)]], tint="#a89b8a")
    edge = [(-.02, -.0015), (.03, -.0015), (.03, .05), (.06, .09), (.06, .14), (.045, .18), (-.05, .18), (-.05, .165)]          # it grips the slab from below and comes down on its tiles
    sweep(m, "stone", edge, [(x0, 0, low), (x0, -OUT, low), (x1, -OUT, low), (x1, 0, low)], ring_closed=False, tint=TRIM)
    for k in range(int((x1 - x0) / .95)):
        x = x0 + .5 + k * .95
        box(m, "iron", (x - .03, -OUT + .08, low - .07), (x + .03, 0, low + .002), bevel=0, hide="t" if x0 > 1 else "tf", tint="#4a3a30")
    for x in brackets:
        if x0 <= x <= x1:
            mouldings.console(m, x, low, .2, .48, .98, leaf=True, tint=TRIM)
    wear.band(m, "streaks", x0, x1, LEDGE - .03, .16, .6, y=-OUT - .062)


def guard(m, a, b):
    """One length of the iron rail, with its knot of scrolls."""
    railing(m, [(a, -OUT + .07), (b, -OUT + .07)], 1.02, LEDGE, gap=.125, tint="#20211f", panel=1.5)


def guard_ends(m, xs):
    for x in xs:
        railing(m, [(x, -OUT + .07), (x, 0)], 1.02, LEDGE, gap=.14, tint="#20211f", style="plain", posts=False)


def on_the_balcony(m):
    """The staff water their plants; the cooler for the upper floor stands where clerks used to smoke."""
    for x, kind in ((4.0, "fern"), (7.35, "croton"), (16.9, "areca")):
        with m.at(x, -.35, LEDGE):
            gardens.potted(m, kind, "clay", .4, .38, plain=True)
    with m.at(13.9, -.02, LEDGE + .02):
        rooftop.split(m, 0, 0, wall=False, drop=.3)


# what is screwed on -------------------------------------------------------------------------------------------

def cashpoint(m, x, z):
    """The cash machine, and the back of its sign, which stands out past the end of the wall."""
    street.cash_machine(m, x, -.002, z, GREEN, "CAJERO 24 H")
    m.quads("gloss", [[(x + .51, -.003, z + 2.07), (x + .48, -.003, z + 2.07), (x + .48, -.003, z + 2.4), (x + .51, -.003, z + 2.4)]], tint=GREEN)


def fixtures(m, wall):
    """Lamps, cameras, flags, the cash machine, the night safe, a plate, an alarm. Each hangs there only if its piece of wall does."""
    things = [(x, 3.4, 1.25, lambda x=x: lamps.coach_lantern(m, x, -.03, 3.3, .42, lights=True)) for x in (.5, WIDE - .5)]
    things += [(x, 3., 1.3, lambda x=x: lamps.globe(m, x, -.07, 2.95, .12, .26)) for x in (7.675, 10.325)]
    things += [(.5, 1.5, 1.25, lambda: night_safe(m, .5, 1.05)), (WIDE - .5, 1.4, 1.3, lambda: cashpoint(m, WIDE - .5, SILL - .6)),
               (10.325, 1.6, 1.5, lambda: street.intercom(m, 10.325, -.068, 1.4, slot=False, metal="brass", tint=GOLD)),
               (2.2, 4.95, 1.3, lambda: fittings.vent(m, 2.2, 0, 5.15, .42, .3, "grille", "#3a3a38")), (16.2, 5.2, 1.2, lambda: alarm(m, 16.2, 5.2))]
    for x, z, reach, draw in things:
        if wall.ok(x, z, reach):
            draw()
    if not wall.hurt:
        unhurt(m)


def unhurt(m):
    """What the first shot took off: cameras, flags, the lamps under the balcony."""
    for x, turn in ((4.95, 55), (13.05, -55)):
        street.camera(m, x, 0, 5.02, "box", turn=turn)
    for x in (7.3, 10.7):
        cloth.flag(m, x, -.01, 7.5, "stripes" if x < 9 else GREEN, 1., 1.75)
    for x in (3.3, 9., 14.7):
        lamps.bowl(m, x, -.7, LEDGE - SLAB - .07, .13, .1)


def night_safe(m, x, z):
    """A hatch of brass where shopkeepers leave their takings after hours."""
    from parts.signs import lettered
    box(m, "brass", (x - .27, -.05, z), (x + .27, .01, z + .56), bevel=.012, hide="f", tint=GOLD)
    box(m, "brass", (x - .2, -.075, z + .1), (x + .2, -.045, z + .36), bevel=.01, hide="f", tint="#a9843a")
    box(m, "iron", (x - .1, -.1, z + .15), (x + .1, -.07, z + .18), bevel=.005, tint="#2b2b2b")
    with m.at(x, -.052, z + .46):
        lettered(m, (("DEPOSITO", "roman", "#3b2c14", 0, .025, .42, .045), ("NOCTURNO", "roman", "#3b2c14", 0, -.03, .42, .045)), .46, .13, tint="#e0bd6a", thick=.006)


def alarm(m, x, z):
    """The box with the bell in it that everybody in the street has learned to sleep through."""
    box(m, "plastic", (x - .17, -.11, z - .14), (x + .17, 0, z + .18), bevel=.015, hide="f", tint="#a8332b")
    box(m, "led", (x - .04, -.13, z + .1), (x + .04, -.108, z + .14), bevel=0, hide="f", tint="#4f7bd6")
