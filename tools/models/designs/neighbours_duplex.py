"""The block houses for two families, built by the dozen in 1956: concrete block, glass slats, two front doors, a roof for the car. They all began alike, and
no two are now: one is a feud with a line down the middle, one a barber's, one still has the last storm in it, one belongs to five children.

The walls run from x = -8 to 4.8 and y = -5 to 5, the floor lies at .15 and the walls end at 2.94; the doors are at x = -6.6 and -.2, as in the stand-in.
The car stands at (6.35, .4), under the roof on the right. What lies about them is in neighbours_duplex_life.py.
"""
import math

import numpy as np

from parts import fittings, roofs, roofs_small, rooftop, screens, wear, windows
from parts.doors import Door
from parts.screens import breeze
from parts.site import boarded_up
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, plate, rod

from . import neighbours_duplex_life as life
from .neighbours import Look, plinth, wall, yard

GROUND, HEAD, WEST, MID, EAST, DEEP = .15, 2.94, -8., -1.6, 4.8, 5.


class Glass:
    """The windows of a house: how they are made, and what hangs on them."""

    def __init__(self, trim, style="jalousie", case="band", sash="white", extra=None, behind=None):
        self.trim, self.style, self.case, self.sash, self.extra, self.behind = trim, style, case, sash, extra, behind

    def __call__(self, w=1.9, h=1.15, extra=None, room="home", style=None):
        room = self.behind if self.behind and w > 1.6 else room
        panes = (2, 1) if w > 1.3 else (1, 1)
        return Window(w, h, style or self.style, panes=panes, trim=self.trim, sash=self.sash, case=self.case, wide=.08, room=room, extra=extra or self.extra, age=.6)


def base(m, yard="#c9c4b6", path="#bcb7a9"):
    """The slab of the house, the one for the car with its oil, a step before each door."""
    plinth(m, WEST - .06, -DEEP - .06, EAST + .06, DEEP + .06, GROUND, tint=yard), plinth(m, EAST + .05, -4.2, 8., 4.7, .07, tint=path)
    for mid in (-4.8, 1.6):
        plinth(m, mid - 2.6, DEEP - .2, mid - 1., 6., .12, tint=path)
    for k in range(4):
        wear.stain(m, "blot", 6.4 + m.rnd(-.6, .6), .4 + m.rnd(-1.4, 1.4), m.rnd(.3, .7), m.rnd(.3, .6), .8, y=.072 + .001 * k, flat=True)


def front(m, left, right, glass, doors, things=(None, None), extras=(None, None), low=.1):
    """The side to the street: for each family a door and a wide window. left and right are their Looks, glass their windows."""
    for k, x0, mid, way in ((1, EAST, 2.3, -.2), (0, MID, -4.1, -6.6)):
        seen = [(x0 - mid, .8, glass[k](extra=extras[k])), (x0 - way, 0, doors[k])]
        wall(m, (x0, DEEP), (x0 - 6.4, DEEP), (left, right)[k], seen, z=GROUND, low=low, high=HEAD, more=things[k])


SIZES = dict(wide=(.9, 1.5, 1.05), plain=(.9, 1.1, 1.), cooled=(.9, 1.1, 1.), bath=(1.35, .6, .65))          # a window at the back: how high up, how wide, how high


def back(m, left, right, glass, plans, things=None):
    """The side to the yard. plans tells for each half where its kitchen door is, from the middle of the half, and its windows as (place, a name in SIZES):
    twelve families have moved walls in there since 1956, and no two backs are alike."""
    for look, pane, x0, x1, (door, lights) in ((left, glass[0], WEST, MID, plans[0]), (right, glass[1], MID, EAST, plans[1])):
        seen = [(3.2 + x, SIZES[what][0], pane(*SIZES[what][1:], windows.cooler if what == "cooled" else None)) for x, what in lights]
        seen.append((3.2 + door, 0, Door(.85, 2., "louvre", look.trim, trim=look.trim, case="band", plain=True)))
        wall(m, (x0, -DEEP), (x1, -DEEP), look, seen, z=GROUND, low=.1, high=HEAD, more=things)


def ends(m, left, right, glass, rise=0., things=(None, None)):
    """The two ends, the right one under the roof for the car with a door to the kitchen."""
    wall(m, (WEST, DEEP), (WEST, -DEEP), left, [(2.6, .9, glass[0](1.1, 1.)), (7.4, .9, glass[0](1.1, 1.))], z=GROUND, low=.1, high=HEAD, rise=rise, more=things[0])
    wall(m, (EAST, -DEEP), (EAST, DEEP), right, [(7.3, 0, Door(.85, 2., "glass", right.trim, trim=right.trim, case="band", plain=True)), (3.2, 1.2, glass[1](.8, .7))], z=GROUND, low=.1, high=HEAD, rise=rise, more=things[1])


def meters(m, x, y=0., tags=("A", "B")):
    """Two meters side by side, for two families, with one pipe down to the ground."""
    for k, tag in enumerate(tags):
        fittings.meter(m, x + .42 * k, y, 1.35, top=2.5, foot=.1, plain=True, head=False)


def carport(m, tint, posts, under="#e9e4d6", slab=True):
    """The roof for the car: a thin slab, or tin on beams, on two pipes."""
    if slab:
        box(m, "concrete", (EAST, -4.3, 2.59), (8., 4.75, 2.74), bevel=.01, cut=1.2, hide="l", tint=under)
        for a, b in (((8.02, 4.77), (EAST, 4.77)), ((8.02, -4.32), (8.02, 4.77)), ((EAST, -4.32), (8.02, -4.32))):
            with m.along(a, b):
                box(m, "gloss", (0, -.02, 2.56), (math.dist(a, b), .02, 2.76), bevel=.004, cut=1.5, tint=tint)
    else:
        for y in (-3.9, .2, 4.3):
            beam(m, "gloss", (EAST, y, 2.53), (8., y, 2.5), .09, .15, bevel=.006, tint=under)
        for x in np.linspace(5.2, 7.9, 4):
            beam(m, "gloss", (x, -4.25, 2.62), (x, 4.7, 2.62), .05, .07, bevel=0, cut=3., tint=under)
        roofs.cover(m, "corrugated", [(8.12, -4.35, 2.66), (8.12, 4.8, 2.66), (EAST + .01, 4.8, 2.76), (EAST + .01, -4.35, 2.76)], tint, age=.7, plain=True, under=True)
    for y in (-3.9, 4.3):
        posts(m, 7.9, y)


def pipes(tint):
    return lambda m, x, y: (rod(m, "steel", (x, y, .0), (x, y, 2.6), .045, 10, tint=tint), box(m, "steel", (x - .1, y - .1, .07), (x + .1, y + .1, .085), bevel=.002, tint=tint))


def veed(tint):
    """A pair of pipes spread like a V, which is how one knew in 1956 that a house was new."""
    return lambda m, x, y: [rod(m, "steel", (x, y, .0), (x, y + s * .55, 2.6), .032, 8, tint=tint) for s in (-1, 1)]


# the feud ---------------------------------------------------------------------------------------------------

PINK, MINT = "#e7a79b", "#8fc3b4"


@model("cayo_ls_block_duplex_{:02d}", (1,), dirt=.9)
def feud(m, n):
    """Two sisters who haven't spoken since 1994. Each painted her own half, roof and all, and the line between them runs over the wall, the roof and the step."""
    left, right = Look(PINK, "#f4efe2", "block", .3, .25, corner=0), Look(MINT, "#d9683f", "block", .8, .9, corner=0)
    glass = Glass("#f4efe2", "sash"), Glass("#d9683f")
    base(m)
    front(m, left, right, glass, (Door(.95, 2.05, "glass", "#b5473c", trim="#f4efe2", case="band"), Door(.95, 2.05, "panel", "#2f6f78", trim="#d9683f", case="band")),
          (life.her_front, life.the_other_front), (lambda m, u: windows.awning(m, u.w + .3, .75, .4, "#b5473c", "cream", z=u.h + .22), None))
    back(m, left, right, glass, ((-.8, ((-2.2, "wide"), (.35, "bath"), (1.85, "cooled"))), (.55, ((-.7, "cooled"), (1.9, "plain"))))), ends(m, left, right, glass, .98)
    for x, style in ((-5.05, roofs.Style("crimp", tint="#b5604e", trim="#f4efe2", under="#efe9da", age=.35, plain=True)), (1.85, roofs.Style("corrugated", tint="#8fa9a0", trim="#d9683f", under="#cfd8cc", age=.9, how=dict(plain=True), plain=True))):
        with m.at(x):
            slopes = roofs.gable(m, 6.3, 2 * DEEP, HEAD, .98, style, over=.55, rake=.2)          # the corners it gives are in this frame, so what stands on it is drawn in here too
            rooftop.stand(m, slopes[0], "vent", 1.2, 2., on=style.finish)
            rooftop.stand(m, slopes[1], "turbine" if x < 0 else "vent", -1., 2.2, on=style.finish)
    party_wall(m), carport(m, "#d9683f", pipes("#d9683f"))
    life.feud(m)


def party_wall(m):
    """The wall between them goes up through the roof, because each of them wanted it higher; and on the ground it goes on as a screen."""
    top = lambda y: HEAD + .36 + .98 * (1 - abs(y) / DEEP)
    outline = [(-5.7, 2.7), (5.7, 2.7), (5.7, top(5.7)), (0, top(0)), (-5.7, top(5.7))]
    for x, tint in ((MID + .11, MINT), (MID, PINK)):
        with m.along((x, 0), (x, 1)):
            plate(m, "block", outline, .11, tint=tint)
    for s in (-1, 1):
        beam(m, "concrete", (MID, s * 5.75, top(5.75) + .02), (MID, 0, top(0) + .02), .3, .07, up=(0, 0, 1), bevel=.01, cut=1.5, tint="#d8d2c2")
    for s, tint, turn in ((1, MINT, 90), (-1, PINK, -90)):
        with m.at(MID + .1 * s, 5.72, 0, turn=turn):
            box(m, "block", (-.7, 0, -.2), (.7, .1, .55), bevel=0, hide="f", tint=tint)
    with m.at(MID + .07, 5.72, 0, turn=90):
        breeze(m, 1.36, 1.6, -.68, .55, "circles", .34, .14, tint="#efe9da", plain=True)
    box(m, "concrete", (MID - .15, 5., 2.15), (MID + .15, 6.38, 2.23), bevel=.01, tint="#d8d2c2"), box(m, "block", (MID - .14, 6.34, -.2), (MID + .14, 6.54, 2.3), bevel=.01, tint="#d8d2c2")


# the barber -------------------------------------------------------------------------------------------------

@model("cayo_ls_block_duplex_{:02d}", (2,), dirt=.6)
def barber(m, n):
    """Butter and turquoise under a flat roof: a barber lives on the left and cuts hair on his own porch. The quiet one of the four: he sweeps twice a day."""
    look, sea = Look("#ead9a0", "#2f8f96", "stucco", .25, corner=0), "#2f8f96"
    glass = Glass("#f2ecd9", sash=sea)
    base(m, "#d8d2c0", "#cfc8b6")
    shop = Glass("#f2ecd9", sash=sea, style="fixed", behind="barber")
    front(m, look, look, (shop, glass), (Door(.95, 2.05, "glass", sea, trim="#f2ecd9", case="band"), Door(.95, 2.05, "panel", sea, trim="#f2ecd9", case="band")), (life.barber_wall, life.quiet_wall))
    back(m, look, look, (glass, glass), ((-.55, ((-1.9, "plain"), (.7, "cooled"))), (-.9, ((-2.1, "bath"), (.9, "wide"))))), ends(m, look, look, (glass, glass))
    flat_roof(m, sea), carport(m, sea, veed("#f2ecd9")), belt(m, sea)
    with m.along((8., -4.25), (EAST, -4.25)):
        box(m, "block", (.3, 0, -.3), (3.2, .14, .35), bevel=.01, hide="b", tint="#ead9a0"), screens.breeze(m, 2.9, 1.74, .3, .35, "diamonds", .29, .14, tint="#f2ecd9", plain=True)
    life.barber(m)


def flat_roof(m, tint):
    """A slab that reaches out over the two porches, white on top so that the sun bounces off, with what a roof collects."""
    box(m, "concrete", (WEST - .5, -DEEP - .5, HEAD), (EAST + .3, DEEP + 1.3, HEAD + .1605), bevel=.01, cut=1.4, hide="t", tint="#f2ecd9")
    with m.at((WEST + EAST - .2) / 2, .4):
        roofs.flat(m, EAST - WEST + .8, 2 * DEEP + 1.8, HEAD + .16, .22, .14, tint, tint, "smooth", "coated")
    for x in (-7.3, -5.9, -.9, .5):          # thin pipes, in pairs, carry it at the doors
        rod(m, "steel", (x, 5.9, .1), (x, 5.9, HEAD), .025, 8, tint="#f2ecd9")
    top = HEAD + .16
    with m.at(2.6, -1.8, top):
        rooftop.condenser(m, on="tar")
    with m.at(-5.6, -2.4, top):
        rooftop.hatch(m, on="tar")
    with m.at(-2., 2.6, top):
        rooftop.aerial(m, .9, on="tar", guys=False)
    for x, y in ((-3.6, 1.), (3.8, 3.4), (-7., 3.6)):
        with m.at(x, y, top):
            rooftop.vent(m, on="tar")
    rooftop.puddle(m, -4.2, -3.3, top, 2.2, 1.1), rooftop.puddle(m, 1.2, 2.9, top, 1.3, .8)


def belt(m, tint):
    """A dark belt round the foot of the walls, where the mower throws the grass."""
    for a, b, free in (((EAST, DEEP), (WEST, DEEP), [(4.4, 5.6), (10.8, 12.)]), ((WEST, DEEP), (WEST, -DEEP), []), ((WEST, -DEEP), (EAST, -DEEP), [(2.1, 3.2), (8.15, 9.25)]), ((EAST, -DEEP), (EAST, DEEP), [(6.8, 7.8)])):
        with m.along(a, b):
            for p, q in wear.free(0, math.dist(a, b), free):
                box(m, "stucco", (p, -.02, .1), (q, 0, .5), bevel=.004, hide="f", cut=1.5, tint=tint)


# after the storm --------------------------------------------------------------------------------------------

@model("cayo_ls_block_duplex_{:02d}", (3,), dirt=1.9)
def after_the_storm(m, n):
    """The water stood at the window sills and the wind had a corner of the roof. On the left they have given up; on the right they are STILL HERE, and say so."""
    left, right = Look("#a9b7b4", "#d8d5c8", "block", 1., 1.2, 0, 1.15), Look("#a9c0c4", "#e6e1d2", "block", .8, .7, 0, 1.15)
    bare = Glass("#d8d5c8", "sash", sash="#b9b5a8")
    base(m, "#b5b0a3", "#aaa598")
    front(m, left, right, (shut_up, bare), (Door(.95, 2.05, "panel", "#7d8a86", trim="#d8d5c8", case="band", age=1.), Door(.95, 2.05, "panel", "#c9a23a", trim="#e6e1d2", case="band")), (life.given_up, life.still_here),
          (None, life.planked))
    back(m, left, right, (shut_up, bare), ((1.1, ((-1.9, "plain"), (-.2, "bath"), (2.4, "bath"))), (-.85, ((-2., "cooled"), (.2, "bath"), (2., "plain"))))), ends(m, left, right, (shut_up, bare))
    hurt_roof(m), carport(m, "#9fa6a0", life.propped, "#b5ada0", slab=False)
    life.storm(m)


def shut_up(w=1.9, h=1.15, extra=None, room="home", style=None):
    """A window closed with a sheet of plywood before the wind came."""
    return Window(w, h, "fixed", trim="#d8d5c8", sash="#8f8b80", case="band", wide=.08, room="dark", plain=True, extra=lambda m, u: boarded_up(m, 0, .0, u.w + .02, u.h + .02, -.05, kind="ply"))


def hurt_roof(m):
    """Hipped, in brown shingle; over the corner that the wind took lies a tarpaulin, once green, held down by laths, sandbags and a tyre."""
    with m.at((WEST + EAST) / 2, 0):
        slopes = roofs.hip(m, EAST - WEST, 2 * DEEP, HEAD, 1.15, roofs.Style("shingle", tint="#8d8377", trim="#d8d5c8", under="#b9b2a2", age=.9, plain=True), over=.6)
        roofs_small.rained(m, [slopes[0], slopes[2]], "shingle", .6, .5), life.tarpaulin(m, slopes), rooftop.stand(m, slopes[2], "vent", 2., 2., on="shingle"), rooftop.stand(m, slopes[0], "vent", -2., 3.2, on="shingle")


# the children -----------------------------------------------------------------------------------------------

@model("cayo_ls_block_duplex_{:02d}", (4,), dirt=1.)
def children(m, n):
    """Coral, with five children in the one half and their grandmother in the other. The goal is painted on the end wall, which is why no window there has glass."""
    look = Look("#e08a6a", "#f1e9d6", "block", .5, .35, corner=0)
    glass = Glass("#f1e9d6", "slider")
    base(m)
    front(m, look, look, (glass, glass), (Door(.95, 2.05, "panel", "#3f7fa8", trim="#f1e9d6", case="band"), Door(.95, 2.05, "louvre", "#f1e9d6", trim="#f1e9d6", case="band")), (life.chalked, life.grandmother), (None, windows.bars("#f1e9d6")))
    back(m, look, look, (glass, glass), ((.0, ((-2.1, "cooled"), (1.9, "plain"))), (-.75, ((-1.9, "bath"), (1.3, "wide"))))), ends(m, look, look, (barred, glass), 1., (life.goal, None))
    with m.at((WEST + EAST) / 2, 0):
        slopes = roofs.gable(m, EAST - WEST, 2 * DEEP, HEAD, 1., roofs.Style("shingle", tint="#d6d0c2", trim="#f1e9d6", under="#efe6d2", age=.6, plain=True), over=.6, rake=.35)
        for s, x, back_, what in ((0, -3.5, 2.6, "vent"), (0, 2.2, 1.6, "patch"), (1, 3.1, 2.4, "vent"), (1, -2., 2.8, "turbine")):
            rooftop.stand(m, slopes[s], what, x, back_, on="shingle")
        roofs_small.rained(m, slopes[:2], "shingle", .55, .4), roofs_small.reshingled(m, slopes[1], 7.5, 1.1, 2.4, 7, "#b9a58c", plain=True)
    with m.at(1.25, DEEP):          # grandmother's porch, and the roof over the tubs behind
        roofs_small.patio(m, 4.4, 1.35, 2.72, 2.46, "corrugated", "#d8cdb9", "#f1e9d6", plain=True)
    with m.at(-4.7, -DEEP, turn=180):
        roofs_small.patio(m, 3.2, 1.05, 2.72, 2.5, "milky", wood="bare", over=.2, plain=True)
    carport(m, "#f1e9d6", pipes("#f1e9d6"), "#efe6d2"), life.children(m)


def barred(w=1.9, h=1.15, extra=None, room="home", style=None):
    return Window(w, h, "jalousie", trim="#f1e9d6", sash="#b9b5a8", case="band", wide=.08, room="dark", extra=windows.bars("#8d8a80"), age=.8)
