"""The Conch House: two floors behind two verandas, its gable to the street, built in 1889 for a wrecking captain who wanted to see the reef from his own roof.
So it has a lantern on the ridge, glass on all four sides, and the light falls through it into the middle of the house. Somebody has lately done it up
without taking anything away: pink boards, white trim, dark green shutters, new tin.

Here are its plan, its walls and its roof; the verandas are in owned_conch_porch.py, the rooms in owned_conch_hall.py and owned_conch_up.py.
"""
import math

import numpy as np

from parts import fittings, household, lamps, plants, plants_more, planting, porch, porch_more, roofs, rooftop, street as road, tin, tops, walls, wear, windows
from parts.arched import Arched
from parts.doors import Door
from parts.windows import Window
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from . import owned_conch_hall, owned_conch_porch, owned_conch_up, owned_rooms as own
from .owned_conch_plan import BACK, CORAL, FLOOR, FRONT, GREEN, HAINT, HALF, LANTERN, PINK, RISE, SHELL, SILL, TIN, TOP, UP, WHITE

def sash(w=.94, h=1.8, panes=(2, 2), shutters="louvre", **rest):
    """One of the tall windows, which one sees through from both sides."""
    return Window(w, h, "sash", panes, trim=WHITE, shutters=shutters, shade=GREEN, pitch=rest.pop("pitch", .09), deep=.17, through=True, age=.12, wide=.11, **rest)


def entrance():
    """The front door under its fanlight, with a strip of glass on either side, standing open."""
    return Arched(1.94, 2.68, "door", "flat", .3, wall=None, case="wood", wide=.15, trim=WHITE, sash=WHITE, tint=CORAL, style="panel", leaves=1, side=.33, ajar=96, deep=.19, through=True, age=.1, rays=5, inner=("smooth", "#e6e0d0"))


def things():
    """Every opening: (x or y, height of its foot, what it is) for each wall."""
    low, high, small = FLOOR + .62, UP + .55, dict(w=.86, h=1.25, panes=(2, 2))
    front = [(x, z, sash()) for z in (low, high) for x in (-5.07, -2.54, 2.54, 5.07)]
    front += [(0., FLOOR, entrance()), (0., UP, Door(1.2, 2.14, "glass", GREEN, double=True, ajar=88., trim=WHITE, deep=.17, lining=.2, through=True, step=False, age=.1))]
    left = [(y, z, sash(plain=True)) for z, ys in ((low, (4.5, 1.7, -2.6)), (high, (4.5, 1.7, -3.3))) for y in ys] + [(-7.2, UP + 1.15, sash(.8, 1.05, (2, 1), plain=True)), (-6.2, low + .25, sash(plain=True, h=1.55))]
    right = [(y, z, sash(plain=True)) for z, ys in ((low, (4.9, 2.6, -7.2)), (high, (4.5, 2.2, -7.2))) for y in ys] + [(-1.9, 3.5, sash(1.1, 2.2, (3, 3), None, plain=True))]
    back = [(-3.3, FLOOR + 1.12, sash(1.3, 1.2, (3, 2), None)), (4.4, low, sash(plain=True)), (4., high, sash(plain=True)), (.1, high, sash(plain=True)), (-4., UP + 1.15, sash(.8, 1.05, (2, 1), plain=True)),
            (-.72, FLOOR, Door(.92, 2.1, "glass", GREEN, trim=WHITE, deep=.17, lining=.2, through=True, step=False, age=.15, transom=.3))]
    return dict(front=front, left=left, right=right, back=back)


def house(m):
    openings = things()
    feet(m)
    for side in ("front", "left", "back", "right"):
        wall(m, side, openings[side])
    with own.tin_is(m, "owned_plates"):
        roof(m), lantern(m), owned_conch_porch.cover(m)
    owned_conch_porch.verandas(m)
    owned_conch_hall.rooms(m, openings)
    owned_conch_up.rooms(m, openings)
    yard(m)


# walls --------------------------------------------------------------------------------------------------------

def taken(side, spots):
    """What the boards of a wall leave open; an arched head is taken out in steps."""
    out = []
    for u, z, thing in spots:
        at = SHELL.spot(side, u)
        out += thing.holes(at, z) if isinstance(thing, Arched) else [thing.hole(at, z)]
    return out


def wall(m, side, spots):
    a, b = SHELL.line(side)
    long, ends = math.dist(a, b), side in ("front", "back")
    shape = walls.gable(long, TOP - SILL, RISE, SILL) if ends else [(0, SILL), (long, SILL), (long, TOP), (0, TOP)]
    holes = taken(side, spots)
    with m.along(a, b):
        walls.siding(m, shape, holes, PINK, .16, .022, age=.1, vary=.03, cut=2.2)
        for u, z, thing in spots:
            with m.at(SHELL.spot(side, u), 0, z):
                thing.draw(m)
        for x, way in ((0, 1), (long, -1)):
            walls.corner(m, x, SILL - .02, TOP, .15, .028, WHITE, side=way)
        for z, high, out in ((SILL - .02, .16, .034), (UP - .2, .2, .03)):
            beam(m, "gloss", (0, -out / 2, z + high / 2), (long, -out / 2, z + high / 2), high, out, up=(0, -1, 0), bevel=.006, cut=4., tint=WHITE) if side != "front" else None
        wear.band(m, "splash", 0, long, SILL, .8, .35, y=-.026, holes=holes)
        wear.band(m, "streaks", 0, long, TOP - .05, 1.3, .3, y=-.028, holes=holes)
        if ends:
            gable_end(m, long / 2, side == "front")


def gable_end(m, x, front):
    """What is in the top of a gable: a louvred half round under a fan of rays at the front, a plain louvre at the back."""
    z = TOP + 1.0
    if front:
        attic = Arched(1.15, 1.05, "blind", wall=None, case="wood", wide=.12, trim=WHITE, shutters="louvre", shade=GREEN, age=.1, plain=True)
        with m.at(x, -.02, z):
            box(m, "dark", (-.5, -.0, .0), (.5, .01, .5), bevel=0, hide="f"), attic.draw(m)
    else:
        fittings.vent(m, x, 0, z + .5, .9, .8, "louvre", WHITE, .2)


def feet(m):
    """Brick piers and white lattice between them, and the dark under the floor."""
    ring = [(HALF, BACK), (HALF, FRONT), (-HALF, FRONT), (-HALF, BACK)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if a[1] == b[1] == FRONT:
            continue
        a, b = np.array(a), np.array(b)
        n = max(2, round(math.dist(a, b) / 3.2))
        for k in range(n):
            p = np.clip(a + (b - a) * k / n, (-HALF + .2, BACK + .2), (HALF - .2, FRONT))
            porch.pier(m, *p, -.55, SILL - .02, .42, "redbrick", None, cap=False)
        porch.skirt(m, b * (.985, .985), a * (.985, .985), -.05, SILL, "level", GREEN, .1)
    floor(m, "dark", [(-HALF, BACK), (HALF, BACK), (HALF, FRONT), (-HALF, FRONT)], SILL + .05, flip=True)


# the roof -----------------------------------------------------------------------------------------------------

def slopes():
    """The two sides of the roof, each in three pieces, so that the lantern can stand in the ridge: (corners of the whole, its pieces)."""
    k, over, rake = RISE / HALF, .5, .42
    low, e, y0, y1 = TOP + .1 - over * k, HALF + over, BACK - rake, FRONT + rake
    top = TOP + .1 + RISE
    cx, cy, r = LANTERN
    at = lambda s, x, y: (s * x, y, top - x * k)
    out = []
    for s in (1, -1):
        quad = lambda x0, ya, yb, s=s: [at(s, e, ya), at(s, e, yb), at(s, x0, yb), at(s, x0, ya)][::1] if s > 0 else [at(s, e, yb), at(s, e, ya), at(s, x0, ya), at(s, x0, yb)]
        out.append((quad(0, y0, y1), [quad(0, y0, cy - r), quad(r, cy - r, cy + r), quad(0, cy + r, y1)]))
    return k, over, out


def roof(m):
    """Stamped tin shingles, a crest of little crowns along the ridge, and what a roof needs: two vents, and a hatch to get out by."""
    k, over, both = slopes()
    look = roofs.Style("tin", tint=TIN, trim=WHITE, under=HAINT, age=.3)
    for whole, pieces in both:
        for p in pieces:
            roofs.cover(m, "tin", p, TIN, age=.3)
        roofs.fascia(m, whole[0], whole[1], .2, tint=WHITE, **look.edge), roofs.tails(m, whole[0], whole[1], k, over, .75, tint=WHITE, plain=True)
        side = np.sign(whole[0][0])
        for a, b in ((whole[0], whole[3]), (whole[1], whole[2])):
            with m.at(turn=90):          # barge boards want the ridge along x
                p, q = ((y, -x, z) for x, y, z in (a, b))
                roofs.barge(m, p, q, look, np.sign(p[0]))
    n = [roofs.normal(w) for w, _ in both]
    top, r, cy = both[0][0][2][2], LANTERN[2], LANTERN[1]
    for a, b in ((BACK - .44, cy - r), (cy + r, FRONT + .44)):
        roofs.cap(m, "tin", (0, a, top), (0, b, top), n[1], n[0], TIN), tin.cresting(m, (0, a + .1, top + .03), (0, b - .1, top + .03), "crown", TIN, .17, plain=True)
    rooftop.spread(m, both[0][0], "tin", ["vent", "vent", "patch"], avoid=((8.3, 6, 3, 4),), top=9.3), rooftop.spread(m, both[1][0], "tin", ["vent", "heater"], avoid=((8.3, 6, 3, 4),), top=9.3)
    soffits(m, k)


def soffits(m, k):
    """The boards under the roof where it stands out, over the two gables and along both eaves: the tin itself has no underside."""
    for t in (-1, 1):
        p = [(t * (HALF + out), y, TOP + .065 - out * k) for out, y in ((.5, BACK - .43), (.5, FRONT + .43), (-.9, FRONT + .43), (-.9, BACK - .43))]
        m.quads("paint", [p[::-t]], tint=HAINT)
    for y0, y1 in ((BACK - .42, BACK + .2), (FRONT - .2, FRONT + .42)):
        for t in (-1, 1):
            p = [(t * (HALF + .5), y, TOP + .066 - .5 * k) for y in (y0, y1)] + [(0, y, TOP + RISE + .066) for y in (y1, y0)]
            m.quads("paint", [p[::-t]], tint=HAINT)


def lantern(m):
    """The glass lantern on the ridge: a white box with two sashes on every side, its own little hipped roof, and a ship that shows the wind."""
    cx, cy, r = LANTERN
    low, sill, top = TOP + RISE - .62, TOP + RISE + .26, TOP + RISE + .98
    ring = [(r, -r), (r, r), (-r, r), (-r, -r)]
    with m.at(cx, cy):
        for a, b in zip(ring, ring[1:] + ring[:1]):
            with m.along(a, b):
                spots = [(r * .52, Window(.68, .6, "fixed", (2, 1), trim=WHITE, through=True, deep=.06, age=.1, wide=.07, hood=None, case="none")), (r * 1.48, Window(.68, .6, "fixed", (2, 1), trim=WHITE, through=True, deep=.06, age=.1, wide=.07, hood=None, case="none"))]
                holes = [u.hole(x, sill) for x, u in spots]
                panel(m, "paint", [(0, low), (2 * r, low), (2 * r, top), (0, top)], holes, tint=WHITE, cut=.8)
                panel(m, "paint", [(.08, low - .5), (2 * r - .08, low - .5), (2 * r - .08, top), (.08, top)], holes, y=.08, tint=WHITE, cut=.8, flip=True)
                for x, u in spots:
                    with m.at(x, 0, sill):
                        u.draw(m)
                for z, high, out in ((sill - .09, .07, .05), (top - .08, .09, .03), (top + .0, .06, .07)):
                    box(m, "gloss", (-out, -out, z), (2 * r + out, 0, z + high), bevel=.006, hide="f", tint=WHITE)
                for x in (0, 2 * r):
                    box(m, "gloss", (x - .07, -.026, low), (x + .07, .004, top - .005), bevel=.005, tint=WHITE)
        planes = roofs.hip(m, 2 * r, 2 * r, top + .05, .5, roofs.Style("tin", tint=TIN, trim=WHITE, under=HAINT, age=.12, open_=False), over=.22)
        floor(m, "paint", [(-r + .08, -r + .08), (r - .08, -r + .08), (r - .08, r - .08), (-r + .08, r - .08)], top, flip=True, tint=HAINT)
        with m.at(0, 0, max(p[2] for q in planes for p in q), size=.6):
            tops.vane(m, "ship" if "ship" in getattr(tops, "VANES", ("ship",)) else "fish", tint="#3a3d3c")


# the yard -----------------------------------------------------------------------------------------------------

def yard(m):
    """A little of everything that grows by itself, pressed against the house, and behind it the steps, the bins and the tap."""
    planting.thicket(m, [(-1.5, 9.75), (-1.5, 10.75), (-6.4, 10.75), (-6.4, 9.75)], "show", 1.0, back=(3,), rim="brick")
    with m.at(5.9, 10.3):
        plants_more.bismarck(m, 2.3, .5, 13)
    planting.carpet(m, [(6.7, 9.75), (6.7, 10.9), (1.6, 10.6), (1.6, 9.75)], "fern", 1.1)
    with m.along(*SHELL.line("back")):
        porch_more.stoop(m, HALF - .72, 0, FLOOR, 0, 1.3, .75, rails=None, stuff="dock", tint="#9aa39a")
        lamps.bulkhead(m, HALF + .25, 0, 2.55, tint=WHITE)
        fittings.meter(m, 11.6, 0, 1.7, top=6.2)
        fittings.tap_and_hose(m, 9.2, 0, .95, age=.1, plain=True)
        own.tin_hood(m, HALF - .72, 3.02, 1.75, .9, TIN, "#31493f")
        windows.awning(m, 1.75, .62, .42, CORAL, "cream", x=HALF - 3.3, z=3.16, y=-.03)
        with m.at(7.05, -.03, .1):
            plants.climber(m, 1.5, 2.9, "vine", .8, lattice=GREEN, plain=True)
    gutters(m), cistern(m), sides(m)


def gutters(m):
    """A gutter under each long eave, its pipes on the corners of the back."""
    x, z = HALF + .55, TOP - .18
    for s in (-1, 1):
        rod(m, "gloss", (s * x, BACK - .38, z), (s * x, FRONT + .36, z), .058, 8, cut=4, tint=WHITE)
        foot = [(s * (HALF + .06), BACK - .1, 1.95), (s * 6.0, BACK - .7, 1.68)] if s < 0 else [(s * 6.62, BACK + .32, .12), (s * 6.85, BACK + .32, .02)]
        y = foot[0][1]
        tube(m, "gloss", [(s * x, y, z), (s * x, y, z - .16), (s * (HALF + .1), y, z - .52), (s * (HALF + .1), y, foot[0][2] + .25), *foot], .042, 7, tint=WHITE)


def cistern(m):
    """The old cistern of brick at the corner of the kitchen: rain from the roof in it, a lid of boards on it, a tap at its foot, and a pail under that."""
    with m.at(-5.75, BACK - .86):
        lathe(m, "redbrick", [(.72, -.4), (.72, 1.5)], seg=20, tint="#d9c3b6"), lathe(m, "concrete", [(.72, 1.5), (.76, 1.5), (.77, 1.53), (.77, 1.6), (.74, 1.62), (.0, 1.62)], seg=20, tint="#cfc8b8")
        for k in range(6):
            x = -.55 + .19 * k
            half = (.6 ** 2 - min(abs(x), abs(x + .17)) ** 2) ** .5
            box(m, "dock", (x, -half, 1.62), (x + .17, half, 1.66), bevel=0, hide="b", vary=.08)
        for z in (.45, 1.1):
            lathe(m, "iron", [(.722, z - .03), (.732, z - .03), (.732, z + .03), (.722, z + .03)], seg=20, tint="#6b4a3a")
        rod(m, "brass", (.68, 0, .42), (.87, 0, .42), .018, 7), rod(m, "brass", (.85, 0, .43), (.85, 0, .34), .016, 7), household.pail(m, .9, 0, 0, 0, "#3b6f86")


def sides(m):
    """A narrow strip of green along both sides, a clump of bananas where the kitchen water runs out, the machine that cools the bedrooms, and two bins."""
    planting.thicket(m, [(-6.72, -8.6), (-6.72, 6.4), (-7.15, 6.2), (-7.15, -8.5)], "shade", .7, back=(0,), dense=.65, edge=.5, plain=True)
    planting.thicket(m, [(7.15, -6.3), (7.15, 6.2), (6.72, 6.4), (6.72, -6.4)], "yard", .7, back=(2,), dense=.65, edge=.5, plain=True)
    with m.at(5.3, -9.95):
        plants.banana(m, 2.1, 3, plain=True)
    with m.along(*SHELL.line("right")):
        rooftop.split(m, 2.1, .75, drop=.5)
    road.wheelie_bin(m, 2.35, -10.0, 0, 182, "#3b5a46"), road.wheelie_bin(m, 3.05, -10.02, 0, 174, "#2f5f86")
