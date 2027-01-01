"""The roof of the Old Coast Guard Offices, sheets of painted tin under round ventilators, and the gable behind, where the coal once went in."""
import math

import numpy as np

from parts import roofs, rooftop
from parts.doors import Door
from parts.fittings import bulkhead, conduit, meter, vent
from parts.props import hang
from parts.shopfront import shutter
from parts.signs_more import notice, painted
from parts.wear import band, stain
from shop.colour import tint as light
from shop.finish import noise
from shop.solids import beam, box, lathe

from .lm_brick_guard_plan import BACK, BAND, BATTER, EAVE, FLARE, LONG, MID, PEAK, PITCH, RED, TAN, TIN, WHITE, XL, XR, YB, YF, under_roof
from .lm_brick_guard_front import beyond_all
from .lm_brick_guard_sides import boarded
from .lm_brick_guard_skin import coat, film, lumps, near
from .lm_brick_work import Round, dark, face, gaps, slab, wall

OUT, RAKE = .46, .2                                          # how far the roof goes beyond the long walls, and beyond the gables


# the roof -----------------------------------------------------------------------------------------------------------------

def roof(m):
    """Two slopes of standing seams, a ridge, pale boards along the gables, and a gutter at either side."""
    x0, x1, mid = XL - OUT, XR + OUT, (XL + XR) / 2
    y0, y1, low, top = YB - RAKE, YF + RAKE, EAVE - OUT * PITCH + .1, PEAK + .1
    right = [(x1, y0, low), (x1, y1, low), (mid, y1, top), (mid, y0, top)]
    left = [(x0, y1, low), (x0, y0, low), (mid, y0, top), (mid, y1, top)]
    for plane in (right, left):
        roofs.cover(m, "seam", plane, TIN, age=.55)
        roofs.fascia(m, plane[0], plane[1], .16, tint=WHITE, gutter=True)
    roofs.cap(m, "seam", (mid, y0, top), (mid, y1, top), roofs.normal(left), roofs.normal(right), TIN, wide=.26)
    for y, s in ((y1, 1), (y0, -1)):
        for x in (x0, x1):
            a, b = np.array([x, y - s * .02, low - .07]), np.array([mid, y - s * .02, top - .07])
            beam(m, "gloss", a, b, .2, .045, up=(0, s, 0), bevel=.006, cut=2., tint=WHITE)
            beam(m, "seam", a + (0, s * .01, .105), b + (0, s * .01, .105), .03, .1, up=(0, s, 0), bevel=0, cut=2., tint=TIN)
        soffit(m, y, s, (x0, mid, x1), (low, top))
    for s, x, wall_ in ((1, x1, XR), (-1, x0, XL)):
        a, b = YB + .02, YF - .02                         # the corners belong to the boards under the gables
        q = [(x, a, low - .03), (x, b, low - .03), (wall_ + s * .2, b, low + .08), (wall_ + s * .2, a, low + .08)]
        m.quads("paint", [q[::-s]], tint="#a9a79c")
    for plane, sign in ((right, 1), (left, -1)):
        on_slope(m, sign, mid, y0, low, top)
    lantern(m, mid, YB + 2.1, top)


def soffit(m, y, s, xs, zs):
    """What one sees from below where the roof goes out over the gable."""
    (x0, mid, x1), (low, top) = xs, zs
    inner = YF - .02 if s > 0 else YB + .02
    for x in (x0, x1):
        q = [(x, y, low - .03), (mid, y, top - .03), (mid, inner, top - .03), (x, inner, low - .03)]
        n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
        m.quads("paint", [q if n[2] < 0 else q[::-1]], tint="#a9a79c")


def on_slope(m, sign, mid, y0, low, top):
    """Squat round ventilators in a row below the ridge, two skylights, and a pipe or two. sign is which way the slope looks."""
    run, steep = MID + OUT, math.degrees(math.atan(PITCH))
    with m.at(mid, 0, top, turn=-90 * sign):
        spot = lambda along, up: (-sign * along, run - up, (up - run) * (top - low) / run)          # along the ridge to the front, and up from the eave
        for x in (-4.4, -1.5, 1.4) if sign > 0 else (-2.6, .2, 2.4):
            with m.at(*spot(x, run - 1.9)):
                drum(m, .27, .78)
        for x, y in ((-2.9, 4.6), (.9, 4.6)):
            with m.at(*spot(x, y)):
                rooftop.skylight(m, 1.1, 1.5, steep, "seam", "slate")
        for x, y, kind in ((-5., 2.6, "vent"), (2.6, 6.8, "vent"), (-3.9, 7.2, "stack")):
            with m.at(*spot(x, y)):
                rooftop.vent(m, .45, .05, steep, "seam") if kind == "vent" else rooftop.stack(m, "cowl", .7, .1, steep, "seam")


def drum(m, r, h):
    """A ventilator: a short pipe under a wider pan, grey with weather."""
    look = dict(seg=16, limit=45, tint="#a8aeac")
    lathe(m, "zinc", [(r * 1.25, -.18), (r * 1.25, .1), (r * .82, .16), (r * .8, h * .62)], **look)
    lathe(m, "zinc", [(r * .8, h * .62), (r * 1.3, h * .66), (r * 1.32, h * .9), (r * 1.2, h * .97), (0, h)], **look)


def lantern(m, x, y, z, w=2.1, d=2.3, h=1.):
    """A shingled box astride the ridge that the wireless men built, with their dish still on it."""
    low = z - w / 2 * PITCH - .1
    c = [(x + w / 2, y + d / 2), (x - w / 2, y + d / 2), (x - w / 2, y - d / 2), (x + w / 2, y - d / 2)]
    for a, b in zip(c, c[1:] + c[:1]):
        corners = [(*a, low), (*b, low), (*b, z + h), (*a, z + h)]
        roofs.cover(m, "shingle", corners, "#9fb0b6", age=.7)
    for cx, cy in c:
        box(m, "paint", (cx - .06, cy - .06, low), (cx + .06, cy + .06, z + h), bevel=.006, hide="bt", tint=WHITE)
    box(m, "seam", (x - w / 2 - .14, y - d / 2 - .14, z + h), (x + w / 2 + .14, y + d / 2 + .14, z + h + .1), bevel=.012, tint=TIN)
    with m.along((x + w / 2, y + d / 2), (x - w / 2, y + d / 2)):
        square_light(m, w / 2, z + .14, .9, .62)
    with m.along((x + w / 2, y - d / 2), (x + w / 2, y + d / 2)), m.at(.6, -.02, z + .25):
        rooftop.dish(m, .36, aim=-30, wall=True, tint="chalk")


def square_light(m, x, z, w, h):
    """A little window that has been painted over from inside."""
    box(m, "paint", (x - w / 2, -.05, z), (x + w / 2, -.012, z + h), bevel=.006, hide="f", tint=WHITE)
    a, b, low, top = x - w / 2 + .07, x + w / 2 - .07, z + .07, z + h - .07
    m.quads("gloss", [[(a, -.053, low), (b, -.053, low), (b, -.053, top), (a, -.053, top)]], tint="#39464c")


# the gable behind -----------------------------------------------------------------------------------------------------------------

def back(m):
    """Yellow brick to the top: the coal doors, now a roller shutter, a steel door, two windows nailed shut, and letters a hundred years old."""
    with m.along(*BACK):
        great = Round(3.4, 3.7, 1.1, ((.4, 0.),), None, .3, 20, rolled, TAN, feet=False)
        small = lambda f: Round(1.5, 2.3, .75, ((.3, 0.),), None, .3, 12, f, TAN)
        door = Round(1.1, 2.2, .12, ((.24, 0.),), None, .22, 4, service, TAN, feet=False)
        things = [(MID, .05, great), (3.2, 1.3, small(boarded)), (18., 1.3, small(boarded)), (6.3, .2, door)]
        wall(m, TAN, slab(LONG, -.6, 5.4), things)
        face(m, RED, [(0, 5.4), (LONG, 5.4), (LONG, EAVE + .08), (MID, PEAK + .08), (0, EAVE + .08)])
        for s, x in ((-1, 0), (1, LONG)):
            face(m, TAN, [(x, 0), (x + s * FLARE, 0), (x, BATTER)][::s]), face(m, TAN, slab(FLARE, -.6, 0, min(x, x + s * FLARE)))
        relics(m, things)
        painted(m, "NAVAL STORES", MID, 6.35, .72, "block", "cream", left=.76), painted(m, "COAL   ROPE   PAINT", MID, 5.62, .3, "block", "cream", left=.72)
        band(m, "streaks", 4.5, LONG - 4.5, under_roof(4.5) + .1, 1.6, .5), band(m, "splash", 0, LONG, 0, 1., .9, holes=gaps(things))
        for x, z, u in things[1:3]:
            box(m, "stone", (x - .95, -.07, z - .12), (x + .95, .2, z + .026), bevel=.012, hide="f", tint=BAND)
            stain(m, "drip", x + m.rnd(-.5, .5), z - .1, .5, m.rnd(.6, 1.1), .7)
        services(m)


def relics(m, things):
    """What is left of three coats: limewash from the ground up, a sheet or two of render, and the cement somebody mended the corners with."""
    free = lambda x, z: np.where((beyond_all(things, x, z) > -.05) & (under_roof(x) - z > .3) & (x > .2) & (x < LONG - .2), 1., 0.)
    low = lambda x, z: free(x, z) * (.78 - .11 * z + .5 * lumps(x * .6, z, 1.7, 51, .7))
    film(m, low, (0, LONG), (0, 5.3), .3, -.004, "wallpaint", lambda x, z: light("#d8cda9") * (1 - .3 * noise(np.stack([x, x * 0, z], -1), .8, 3))[:, None])
    spots = [(20.2, 1.2, 1.3, 1.4), (1., 4., 1.4, 1.2), (15.6, 4.7, 1.6, .7), (10.2, 7.9, 1.6, .7)]
    edge = lambda x, z: np.min([beyond_all(things, x, z), under_roof(x) - z, x, LONG - x], 0)
    sheet = lambda x, z: np.minimum(near(x, z, spots) * .8 + .5 * lumps(x * .7, z, 1.1, 63, .9), 3 * edge(x, z))
    coat(m, sheet, (0, LONG), (0, PEAK), .13, -.02, "stucco", lambda x, z: light("#b1a791") * (1 - .3 * noise(np.stack([x, x * 0, z], -1), .9, 8))[:, None], .02)


def rolled(m, u):
    """A steel shutter in the old arch, a concrete ramp before it, and boards over the curve."""
    with m.at(0, u.deep - .12):
        shutter(m, u.w - .02, 2.75, 1., "slate", .34, age=.9)
    with m.at(0, u.deep - .06, 0):
        for k in range(9):
            a, b = -u.w / 2 + k * u.w / 9 + .006, -u.w / 2 + (k + 1) * u.w / 9 - .006
            far = max(abs(a), abs(b)) / (u.w / 2)
            box(m, "bare", (a, 0, 2.7), (b, .04, u.spring + u.rise * math.sqrt(max(0, 1 - far ** 2))), bevel=.004, hide="f", tint="#9a9385", vary=.1)
    dark(m, u)


def service(m, u):
    with m.at(0, u.deep - .1, .02):
        Door(u.w - .02, u.h - .12, "flush", "green", step=False, case="none", trim="green", deep=.1, knob="lever").draw(m)
        a, b, high = u.w / 2 - .011, u.w / 2 + .003, u.h - .12                 # a strip at each side, where a finger would go in between it and the bricks
        m.quads("paint", [[(p, -.001, 0), (q, -.001, 0), (q, -.001, high), (p, -.001, high)] for p, q in ((a, b), (-b, -a))], tint="green")
    dark(m, u), box(m, "concrete", (-.8, -.6, -.8), (.8, .22, .02), bevel=.02, hide="b", tint="#a8a294")


def services(m):
    """The meter, pipes, two coolers, a fan, a lamp over the door and a notice."""
    meter(m, 7.9, top=3.9)
    conduit(m, ((7.75, 0, 2.5), (7.75, 0, 4.3), (15.2, 0, 4.3), (15.2, 0, 3.2)), .016)
    for x, z in ((14.6, 2.95), (15.6, 2.95)):
        hang(m, "aircon", x, z, light=True)
    hang(m, "powerbox", 8.75, 1.5, light=True), vent(m, 4.9, 0, 4.25, .75, .6, tint="silver", age=.9)
    bulkhead(m, 6.3, z=2.95, tint="white"), notice(m, "no_parking", 13.3, 1.9)
