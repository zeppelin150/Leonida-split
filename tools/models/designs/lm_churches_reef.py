"""Our Lady of the Reef, the basilica of 1905: twin silver spires over a front of cream blocks, a long nave with louvred doors under round windows, and a garden where
people light candles in a grotto of reef rock. The porch and the front things are in lm_churches_reef_porch.py, the grotto and the garden in lm_churches_reef_garden.py.

The church stands a little to the left of its lot as one faces it, so that the garden has room on the other side.
"""
import numpy as np

from parts import fittings, modern, lamps, rooftop, roofs, roofs_more, wear
from parts.arched import Arched
from parts.doors import Arch, Door
from parts.mouldings import blocks, cornice, moulding, trace
from parts.windows import Window
from shop.order import model
from shop.solids import beam, box, floor, panel, sweep

from .lm_churches import AMBER, SEA, Stained, coursed, cross, leadlight, robed
from .lm_churches_reef_garden import garden
from .lm_churches_reef_porch import front_things, porch

CX = 1.9                                                   # where the middle of the church stands on the lot
WALL, TRIM, TIN = "#d8caa0", "#e8e4d8", "#9fa9af"
BASE, LOW = .5, -.6                                        # where the courses begin, how deep the foundations go
FACADE, FRONT, TOWER, BACK = 17., 17.4, 13.1, -18.9          # along y: the middle front, the towers' front and back, the back wall
INNER, OUTER, NAVE = 3.2, 7.5, 6.3                         # along x: the towers' two sides, the nave's wall
EAVE, RIDGE = 7.32, 11.75
STEP = (RIDGE - EAVE - .03) / NAVE


def up(k):
    """The height of the top of so many pairs of courses, one tall and one low."""
    return BASE + .62 * k


@model("cayo_our_lady_of_the_reef", dirt=.55, soil="#8d8a74")
def our_lady(m, n):
    """The third church on the spot, and the one that stayed: cast of the island's own rock after the second had burnt."""
    with m.at(CX):
        for s in (-1, 1):
            tower(m, s)
            nave_side(m, s)
        facade(m)
        back_wall(m)
        nave_roof(m)
        porch(m, FACADE, WALL, TRIM)
        front_things(m)
    garden(m)


# walls ---------------------------------------------------------------------------------------------------------------

def wall(m, a, b, top, things=(), low=BASE, foot=True, hide=()):
    """Courses from a to b, left to right from outside, with what stands in them: (along, sill, opening)."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b):
        holes = [u.hole(x, z) for x, z, u in things]
        coursed(m, [(0, low), (long, low), (long, top), (0, top)], holes + list(hide), WALL)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
        if foot:
            panel(m, "stone", [(0, LOW), (long, LOW), (long, BASE), (0, BASE)], tint="#b9ae8e")
            wear.band(m, "splash", 0, long, LOW + .5, .9, .5, y=-.034)


def pier(m, x0, x1, z1, out=.14, z0=BASE, slope=.34):
    """A flat buttress of the same blocks, its head sloping back into the wall."""
    with m.at(0, -out, 0):
        coursed(m, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], tint=WALL, long=1.3)
    m.quads("stone", [[(x0, 0, z0), (x0, -out, z0), (x0, -out, z1), (x0, 0, z1)], [(x1, -out, z0), (x1, 0, z0), (x1, 0, z1), (x1, -out, z1)]], tint=WALL)
    box(m, "stone", (x0 - .05, -out - .06, z0 - .55), (x1 + .05, .01, z0 - .004), hide="b", tint="#b9ae8e")
    m.quads("stone", [[(x0 - .03, -out - .07, z1 - .01), (x1 + .03, -out - .07, z1 - .01), (x1 + .03, 0, z1 + slope), (x0 - .03, 0, z1 + slope)]], tint="#cabd98")
    box(m, "stone", (x0 - .03, -out - .07, z1 - .07), (x1 + .03, 0, z1 - .01), bevel=0, hide="f", tint="#cabd98")
    for s, x in ((1, x0 - .03), (-1, x1 + .03)):
        m.put("stone", [(x, -out - .07, z1 - .01), (x, 0, z1 - .01), (x, 0, z1 + slope)], [(0, 2, 1) if s > 0 else (0, 1, 2)], tint=WALL)
    for a, b in ((x0 - .03, 0),) * (x0 < 0) + ((4.3, x1 + .03),) * (x1 > 4.3 and out > .1 and z1 > up(15)):                     # a head that reaches past the corner of a tower shows its back
        m.quads("stone", [[(b, 0, z1 - .07), (a, 0, z1 - .07), (a, 0, z1 + slope), (b, 0, z1 + slope)]], tint=WALL)


def sash(w=1.05, colours=AMBER, h=2.48):
    return Stained(w, h, kind="sash", wall=("stone", WALL), wide=.17, trim=TRIM, panes=(2, 3), colours=colours, pane=.18, plain=True, age=.5)


def louvre(w=1.25, h=2.48, pitch=.085):
    return Arched(w, h, "blind", wall=("stone", WALL), wide=.17, trim=TRIM, shade="white", shutters="louvre", pitch=pitch, plain=True, age=.6)


def leaves(h=3.1, w=1.24):
    return Door(w, h, "louvre", "#e3e0d4", double=True, plain=True, step=False, knob="pull", trim=TRIM)


# the towers -----------------------------------------------------------------------------------------------------------

def tower(m, s):
    """Two stages, the upper one a hand narrower, louvred belfries on all four sides, a cornice and the spire."""
    x0, x1 = sorted((s * INNER, s * OUTER))
    a, b = up(17), up(24)
    front = [(2.15, BASE, leaves(3.72, 1.3)), (2.15, up(8), sash(1.2, h=3.1))]
    wall(m, (x1, FRONT), (x0, FRONT), a, front)
    outer = ((x1, TOWER), (x1, FRONT)) if s > 0 else ((x0, FRONT), (x0, TOWER))
    wall(m, *outer, a, [(2.15, BASE, leaves(3.72, 1.3)), (2.15, up(8), sash(1.2, h=3.1))])
    for p, q in (((x1, FRONT), (x0, FRONT)), outer):
        first, last = p == (s * OUTER, FRONT), q == (s * OUTER, FRONT)
        with m.along(p, q):
            pier(m, -.14 * first, .62, up(15.69)), pier(m, 3.68, 4.3 + .14 * last, up(15.69))
            for k in range(2):
                box(m, "concrete", (1.35 - .1 * k, -.34 - .3 * k, -.5), (2.95 + .1 * k, 0, .49 - .23 * k), bevel=.01, hide="bf", tint="#b4aa92")
            moulding(m, [(.62, 0), (3.68, 0)], "string", up(7) - .06, .2, .11, tint=TRIM, face=.03)
            hood(m, 2.15, up(8), 1.2, 3.1)
    _behind(m, s, x0, x1, a)
    _belfry(m, x0 + .17, x1 - .17, TOWER + .17, FRONT - .17, a, b)
    with m.at((x0 + x1) / 2, (FRONT + TOWER) / 2, b + .38):
        _spire(m, s)


def hood(m, x, z, w, h):
    """A raised moulding over a round head, standing on two small blocks."""
    spring, r = z + h - w / 2, w / 2 + .3
    line = [(x - r * np.cos(t), -.03, spring + r * np.sin(t)) for t in np.linspace(0, np.pi, 13)]
    sweep(m, "stone", trace("string", .1, .13), line, up=(0, -1, 0), smooth=True, limit=50, tint=TRIM)
    for k in (-1, 1):
        box(m, "stone", (x + k * r - .1, -.16, spring - .2), (x + k * r + .1, 0, spring + .02), hide="f", tint=TRIM)


def _behind(m, s, x0, x1, top):
    """The sides of a tower that look at the roof and the narrow one beside the middle front."""
    inner = ((x0, FRONT), (x0, TOWER)) if s > 0 else ((x1, TOWER), (x1, FRONT))
    gap, first = FRONT - FACADE, 0 if s > 0 else FACADE - TOWER
    with m.along(*inner):
        coursed(m, [(first, BASE), (first + gap, BASE), (first + gap, top), (first, top)], tint=WALL)
        rest = (gap, 4.3) if s > 0 else (0, 4.3 - gap)
        coursed(m, [(rest[0], 9.1), (rest[1], 9.1), (rest[1], top), (rest[0], top)], tint=WALL)
    with m.along((x0, TOWER), (x1, TOWER)):
        coursed(m, [(0, 6.7), (4.3, 6.7), (4.3, top), (0, top)], tint=WALL)
        edge = (4.3 - (OUTER - NAVE), 4.3) if s > 0 else (0, OUTER - NAVE)
        coursed(m, [(edge[0], LOW), (edge[1], LOW), (edge[1], 6.7), (edge[0], 6.7)], tint=WALL)


def _belfry(m, x0, x1, y0, y1, low, top):
    ring = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        long = float(np.hypot(q[0] - p[0], q[1] - p[1]))
        with m.along(p, q):
            u = louvre(1.3, 2.48, .13)
            coursed(m, [(0, low), (long, low), (long, top), (0, top)], [u.hole(long / 2, up(18))], WALL)
            with m.at(long / 2, 0, up(18)):
                u.draw(m)
            hood(m, long / 2, up(18), 1.3, 2.48)
            m.quads("stone", [[(-.2, -.2, low - .01), (long + .2, -.2, low - .01), (long + .03, -.03, low + .2), (-.03, -.03, low + .2)], [(-.2, 0, low - .01), (long + .2, 0, low - .01), (long + .2, -.2, low - .01), (-.2, -.2, low - .01)]], tint="#c3b692")
    cornice(m, [*ring], top - .02, .42, .34, closed=True, tint=WALL, age=.7)
    floor(m, "concrete", [(x0 - .3, y0 - .3), (x1 + .3, y0 - .3), (x1 + .3, y1 + .3), (x0 - .3, y1 + .3)], top + .385, tint="#a9a28c")
    for x in (x0 - .08, x1 + .08):
        for y in (y0 - .08, y1 + .08):
            box(m, "stone", (x - .17, y - .17, top + .36), (x + .17, y + .17, top + .58), tint="#8f8873")


def _spire(m, s):
    """Eight sides of sheet silver, a gilded ball and a cross. The lightning in 1909 took the top of the left one; its last metre is newer."""
    roofs_more.spire(m, 1.62, 8.3, 8, "seam", "#cdd2d4", trim="#aeb3b4", over=.1, knob=None, plain=True)
    for z, r in ((3.1, 1.15), (6.2, .48)):
        ring = [(r * np.cos(a), r * np.sin(a), z) for a in np.radians(np.arange(8) * 45 + 22.5)]
        sweep(m, "zinc", [(0, -.03), (.03, -.03), (.03, .03), (0, .03)], ring, closed=True, tint="#d5d8d8")
    with m.at(0, 0, 8.3):
        cross(m, 1.35, .075, .62, .64, tint="#cfd2d0")
        roofs_more.finial(m, -.02, "ball", size=.7)
    fittings.cable(m, (.2, .2, 8.2), (1.5, .7, .1), 0, .009, "#8a5a36")


# the middle ------------------------------------------------------------------------------------------------------------

def facade(m):
    """Between the towers: three windows, she herself in the middle one, and a gable with a louvred eye."""
    wide, top, rise = 2 * INNER, up(18), 1.8
    side = sash(1.1)
    eye, tall = louvre(.95, 1.55), Arch(1.25, 4.03, None, "stone", WALL, .75, steps=12)
    things = [(1.25, up(8), side), (wide - 1.25, up(8), sash(1.1)), (wide / 2, up(8), tall), (wide / 2, up(17) - .2, eye)]
    with m.along((INNER, FACADE), (-INNER, FACADE)):
        holes = [u.hole(x, z) for x, z, u in things]
        coursed(m, [(0, up(7)), (wide, up(7)), (wide, top), (0, top)], holes, WALL)
        coursed(m, [(.75, top), (wide - .75, top), (wide / 2, top + rise)], holes, WALL)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)
                if u is not eye:
                    _brow(m, u)
        hood(m, wide / 2, up(17) - .2, .95, 1.55)
        with m.at(wide / 2, 0, up(8)):
            _her_window(m, tall)
        panel(m, "stucco", [(0, LOW), (wide, LOW), (wide, up(7)), (0, up(7))], [(wide / 2 - 1.1, BASE - .05, wide / 2 + 1.1, 3.45)], tint="#cfc096")
        _gable(m, wide, top, rise)
    with m.along((-INNER, FACADE - .45), (INNER, FACADE - .45)):                     # the back of the gable over the roof
        panel(m, "stucco", [(0, 9.3), (wide, 9.3), (wide, top), (0, top)], [(wide / 2 - .7, 9.2, wide / 2 + .7, up(8) + 4.05)], tint="#b9ad8d")
        panel(m, "stucco", [(.75, top), (wide - .75, top), (wide / 2, top + rise)], tint="#b9ad8d")
        x, z = wide / 2, top + rise                                                      # between the backs of the two copings, below the foot of the cross
        m.quads("stone", [[(x - .22, -.0185, z - .12), (x + .22, -.0185, z - .12), (x + .22, -.0185, z + .25), (x - .22, -.0185, z + .25)]], tint="#b3a889")


def _brow(m, u):
    r, spring = u.w / 2 + .17, u.h - u.w / 2
    line = [(-r * np.cos(t), -.03, spring + r * np.sin(t)) for t in np.linspace(0, np.pi, 13)]
    sweep(m, "stone", trace("string", .09, .1), line, up=(0, -1, 0), smooth=True, limit=50, tint=TRIM)


def _her_window(m, u):
    """A deep niche with dark blue glass at its back, and Our Lady in painted plaster standing on the sill."""
    half, y = u.w / 2, .7
    ring = [(-half, 0), *u.line()[::-1], (half, 0)]
    sweep(m, "gloss", [(0, -.01), (.17, -.01), (.17, .05), (0, .05)], [(x, 0, z) for x, z in ring], up=(0, -1, 0), limit=50, tint=TRIM)
    leadlight(m, -half, 0, half, u.h, (-half, 0, half, u.h), SEA, y, .25, 1.9)
    for z in (1.35, 2.7):
        beam(m, "gloss", (-half, y - .03, z), (half, y - .03, z), .05, .05, tint=TRIM)
    box(m, "stone", (-half - .22, -.16, -.14), (half + .22, y, 0), tint=TRIM)
    box(m, "stone", (-.34, .12, 0), (.34, .66, .42), tint="#d9d4c4")
    with m.at(0, .4, .42):
        robed(m, 2.05, robe="#e9e5da", mantle="#6f9cc4", skin="#dcb89a", seg=20)
    wear.stain(m, "drip", -half, -.14, .3, 1.3, .5, y=-.035), wear.stain(m, "drip", half, -.14, .34, 1., .5, y=-.035)


def _gable(m, wide, top, rise):
    """The moulded edge that runs level, climbs to the point and comes down again, teeth under it all the way, and the cross of stone."""
    line = np.array([(-.02, top), (.75, top), (wide / 2, top + rise), (wide - .75, top), (wide + .02, top)])
    sweep(m, "stone", trace("cornice", .34, .36) + (-.02, -.02), [(x, 0, z) for x, z in line], limit=50, caps="all", tint=WALL)
    for k, ((a, p), (b, q)) in enumerate(zip(line, line[1:])):
        long, slant, deep = np.hypot(b - a, q - p), np.degrees(np.arctan2(p - q, b - a)), .47 + .0015 * (k % 2)          # their backs run over one another where two meet
        xs = np.arange(.1, long - .1, .19)
        with m.at(a, 0, p, lean=slant):
            blocks(m, "stone", [(x, -.13, -.1) for x in xs], [(x + .1, -.02, .05) for x in xs], "klrbt", WALL)
            m.quads("stone", [[(0, .02, .32), (long, .02, .32), (long, deep, .32), (0, deep, .32)]], tint="#b3a889")
            m.quads("stone", [[(long, deep, .32), (long, deep, 0), (0, deep, 0), (0, deep, .32)]], tint="#b3a889")
    for s, x, out in ((-1, 0, -.02), (1, wide, wide + .02)):          # its two ends, which one sees where the towers step back
        line = [(x, .45, up(17)), (x, .45, top), (out, .45, top + .001), (out, .47, top + .002), (out, .47, top + .32)]
        m.quads("stone", [[(a, 0, p), (a, c, p), (b, d, q), (b, 0, q)][::s] for (a, c, p), (b, d, q) in zip(line, line[1:])], tint="#b3a889")
    box(m, "stone", (wide / 2 - .2, -.1, top + rise + .2), (wide / 2 + .2, .4, top + rise + .55), tint=TRIM)
    with m.at(wide / 2, .15, top + rise + .5):
        cross(m, .95, .13, .7, .62, "stone", TRIM, flare=.045)


# the nave ---------------------------------------------------------------------------------------------------------------

def nave_side(m, s):
    """Eight bays of louvred doors, each with its round window over it, and two of the sacristy with windows in two rows."""
    a, b = ((NAVE, BACK), (NAVE, TOWER)) if s > 0 else ((-NAVE, TOWER), (-NAVE, BACK))
    long, bay = TOWER - BACK, 3.2
    at = lambda k: (k + .5) * bay if s < 0 else long - (k + .5) * bay
    things = []
    for k in range(8):
        things += [(at(k), BASE, leaves()), (at(k), up(5) + .36, sash(1.14, h=2.12, colours=SEA if k % 3 == 1 else AMBER))]
    for k in (8, 9):
        things += [(at(k), z, Window(1., 1.68, panes=(1, 2), plain=True, room="home", trim=TRIM, case="band", hood=None)) for z in (up(1), up(7) - .19)]
    wall(m, a, b, EAVE - .1, things)
    with m.along(a, b):
        _side_trim(m, s, long, bay, at)


def _side_trim(m, s, long, bay, at):
    """Buttresses between the bays, the moulding under the eaves, pipes, and a stone sill for every door."""
    for k in range(11):
        x = min(max(k * bay, .26), long - .26)
        pier(m, x - .25, x + .25, up(9.69), .13, slope=.2)
    moulding(m, long, "cap", EAVE - .52, .3, .22, tint=WALL, face=.03)
    for k in range(0, 10, 2):
        x = at(k) + bay / 2 * (1 if s > 0 else -1)
        fittings.downpipe(m, min(max(x, .7), long - .7), -.16, .1, EAVE - .1, out=.3, tint="#d5ccb0", plain=True)
    for k in range(8):
        box(m, "concrete", (at(k) - .78, -.16, BASE - .12), (at(k) + .78, 0, BASE - .004), bevel=.008, hide="f", tint="#b4aa92")


def back_wall(m):
    """The sacristy's end: windows in two rows, and the door the priest uses."""
    wide = 2 * NAVE
    w = lambda: Window(1., 1.68, panes=(1, 2), plain=True, room="home", trim=TRIM, case="band", hood=None)
    things = [(x, up(7) - .19, w()) for x in (1.6, 4.8, 7.9, 11.)] + [(1.6, up(1), w()), (11., up(1), w()), (4.8, up(1), Window(1., 1.2, panes=(1, 1), plain=True, room="office", trim=TRIM, case="band", hood=None)),
                                                                   (7.9, BASE, Door(1., 2.2, "panel", "#5d2a24", transom=.4, trim=TRIM, step=False))]
    wall(m, (-NAVE, BACK), (NAVE, BACK), EAVE - .1, things)
    with m.along((-NAVE, BACK), (NAVE, BACK)):
        for x in (.26, 3.2, 6.35, 9.45, wide - .26):
            pier(m, x - .25, x + .25, up(9.69), .13, slope=.2)
        moulding(m, wide, "cap", EAVE - .5185, .3, .22, tint=WALL, face=.0315)          # a hair higher than those along the sides, which it meets at the corners
        fittings.meter(m, 9.95, -.05, 1.5, top=4.2, tint="silver", plain=True)
        lamps.bulkhead(m, 8.75, -.05, 2.5, plain=True)
        fittings.conduit(m, [(8.75, -.05, 2.6), (8.75, -.05, 4.4), (9.95, -.05, 4.4)])
        for x in (5.6, 2.45):
            modern.aircon(m, x, 3.3, -.03)
        roof = [(7.1, -1.05, 3.28), (8.7, -1.05, 3.28), (8.7, -.03, 3.62), (7.1, -.03, 3.62)]            # a sheet of tin over the door
        roofs.cover(m, "corrugated", roof, "#b9bdb8", plain=True, under=True)
        for x in (7.25, 8.55):
            beam(m, "gloss", (x, -.03, 3.582), (x, -1.0, 3.262), .05, .07, tint=TRIM), beam(m, "gloss", (x, -.03, 2.85), (x, -.85, 3.27), .05, .05, tint=TRIM)
        beam(m, "gloss", (7.1, -1., 3.25), (8.7, -1., 3.25), .05, .09, tint=TRIM)


def nave_roof(m):
    """Stamped tin in two long slopes and a hip at the back, tucked in between the towers."""
    e, high = NAVE + .45, lambda x: RIDGE - STEP * abs(x)
    back, turn = BACK - .45, BACK + NAVE
    p = lambda x, y: (x, y, high(x))
    sides = [[p(e, back), p(e, TOWER), p(0, TOWER), p(0, turn)], [p(-e, TOWER), p(-e, back), p(0, turn), p(0, TOWER)]]
    gaps = [[p(INNER, TOWER), p(INNER, FACADE - .3), p(0, FACADE - .3), p(0, TOWER)], [p(-INNER, FACADE - .3), p(-INNER, TOWER), p(0, TOWER), p(0, FACADE - .3)]]
    end = [p(-e, back), p(e, back), p(0, turn)]
    look = dict(tint=TIN, plain=True, age=.35)
    for q in (*sides, *gaps, end):
        roofs.cover(m, "tin", q, **look)
    right, left, behind = (roofs.normal(q) for q in (*sides, end))
    roofs.cap(m, "seam", p(0, turn), p(0, FACADE - .3), left, right, TIN)
    roofs.cap(m, "seam", p(e, back), p(0, turn), behind, right, TIN), roofs.cap(m, "seam", p(-e, back), p(0, turn), left, behind, TIN)
    roofs.eaves(m, [p(-e, TOWER), p(-e, back), p(e, back), p(e, TOWER)], .2, tint=TRIM, gutter=TRIM, closed=False, plain=True)
    z = EAVE - .32
    for x0, y0, x1, y1 in ((NAVE - .1, back, e, TOWER), (-e, back, -NAVE + .1, TOWER), (-NAVE + .1, back, NAVE - .1, BACK + .1)):
        floor(m, "paint", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, flip=True, cut=3., tint=TRIM)
    rooftop.spread(m, sides[0], "tin", ["vent", "patch", "patch"])
    rooftop.spread(m, sides[1], "tin", ["vent", "patch"])
