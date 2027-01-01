"""What El Colonial is made of: its windows, floor by floor, with their yellow awnings; balconies of turned stone; quoins; eaves."""
import math

import numpy as np

from parts import tops
from parts.arched import Arched
from parts.mouldings import blocks, console, moulding, run, stones_of, trace
from parts.walls import render, slab
from parts.wear import band, patches, stain
from parts.windows import Window
from shop.outline import fill
from shop.solids import box, floor, lathe

from .resort_hotel_plan import FLOORS, GREEN, ROSE, SASH, TILE, TRIM, YELLOW

ROOMS = ("hotel", "suite", "hotel", "living", "hotel")


def wall(m, long, z0, z1, units=(), tint=ROSE, age=.3, cut=3.2, x0=0.):
    """A rendered wall in its own frame, from x0 to long, with its openings: units are (x, z, unit)."""
    holes = [u.hole(x, z) for x, z, u in units]
    render(m, slab(long - x0, z1 - z0, z0) + (x0, 0), holes, tint=tint, age=0, cut=cut)
    if age and z1 - z0 > 8:                                             # what has fallen off it, mostly low down where the salt climbs
        patches(m, "spall", x0, long, z0, z0 + 6, age * .5, holes=holes, low=age * .5, big=1., cut=.8)
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)
    return holes


def rows(xs, floors, up, make):
    """The same window, made anew each time, over every x on each of these floors, up metres over its boards."""
    return [(x, FLOORS[f] + up, make()) for f in floors for x in xs]


def two_ends(m, long, z0, z1):
    """Corner stones at both ends of a wall."""
    quoins(m, 0, z0, z1, 1), quoins(m, long, z0, z1, -1)


def sills(m, xs, z, w=1.2):
    for x in xs:
        sill(m, x, z, w)


def ledge(m, x0, x1, z, h, out, kind="string", ends=False):
    """A moulding along a wall. Most of a mile of them: without ends it is swept in long pieces, which the ready one doesn't do."""
    if ends:
        moulding(m, [(x0, 0), (x1, 0)], kind, z=z, h=h, out=out, stuff="smooth", tint=TRIM, joint=0, steps=1, ends=True)
    else:
        shape = trace(kind, out, h, 1)
        run(m, "smooth", shape, stones_of(m, [(x0, 0), (x1, 0)], z, False, 0), tint=TRIM, vary=0, cut=4.6)
        flat, t = fill(shape)
        for x, s in ((x0, 1), (x1, -1)):                                  # closed where it stops at a corner
            m.put("smooth", [(x, -far, z + up) for far, up in flat], t[:, ::s], tint=TRIM)


# openings -----------------------------------------------------------------------------------------------------------------------

def french(w=1.45, h=2.5, room="suite", key=True):
    """The tall windows of the first floor, which are doors."""
    return Arched(w, h, "french", wall=("stucco", ROSE), trim=TRIM, sash=SASH, wide=.16, key=key, room=room, plain=True, panes=(1, 3), rays=3)


def tall(w=1.45, h=2.5, room="hotel"):
    """The same seen from the street, at half the price: glass to the floor under a round head."""
    return Arched(w, h, "light", wall=("stucco", ROSE), trim=TRIM, sash=SASH, wide=.15, room=room, plain=True, panes=(2, 4))


def sash(m, w=1.2, h=1.85):
    """An ordinary room's window."""
    return Window(w, h, "sash", panes=(2, 1), trim=TRIM, sash=SASH, case="band", wide=.15, room=m.pick(ROOMS), plain=True)


def shutters(m, x, z, w=1.2, h=1.85):
    """Two green leaves, open; here and there one has sunk on its hinge. 40 triangles."""
    for s in (-1, 1):
        half = w / 4 + .02
        with m.at(x + s * (w / 2 + .17 + half), 0, z, lean=m.rnd(-2.5, 2.5) if m.chance(.15) else 0):
            box(m, "gloss", (-half, -.075, 0), (half, -.02, h), bevel=0, hide="f", tint=GREEN, vary=.05)
            rows = np.linspace(.12, h - .12, 7)
            m.quads("gloss", [[(.06 - half, -.077, a + .05), (half - .06, -.077, a + .05), (half - .06, -.077, b - .05), (.06 - half, -.077, b - .05)] for a, b in zip(rows, rows[1:])], tint="#2f5750")


def rail(m, path, z, high=.86, gap=.44, piers=2.6, wide=.2, ends=True):
    """A balustrade for upper floors: what arcades.balusters draws, in a third of the triangles."""
    closed = path[0] == path[-1]
    for k, (a, b) in enumerate(zip(path, path[1:])):
        long, first = math.dist(a, b), bool(k) or closed                # the pier at a corner belongs to the side that comes to it, and the rails stop inside it
        last = k < len(path) - 2 or closed
        stops = np.linspace(0, long, max(1, round(long / piers)) + 1)
        with m.along(a, b, z):
            for h0, h1, w in ((0, .1, wide * .8), (high - .1, high, wide)):
                box(m, "smooth", (wide * .52 * first, -w / 2, h0), (long - wide * .52 * last, w / 2, h1), bevel=0, hide="lr", cut=4., tint=TRIM)
            for x in stops[first:] if ends else stops[1:-1]:
                box(m, "smooth", (x - wide * .55, -wide * .55, 0), (x + wide * .55, wide * .55, high + .05), bevel=0, hide="b", tint=TRIM)
            for p, q in zip(stops, stops[1:]):
                n = max(1, round((q - p - wide) / gap))
                for x in p + wide / 2 + (np.arange(n) + .5) * (q - p - wide) / n:
                    lathe(m, "smooth", [(.05, .1), (.085, .36 * high), (.04, high - .1)], x, 0, 0, 5, limit=80, tint=TRIM)


def attic(w=1., h=1.65):
    """The small arched ones under the eaves."""
    return Arched(w, h, "sash", wall=("stucco", ROSE), trim=TRIM, sash=SASH, wide=.14, room="hotel", plain=True, panes=(2, 2))


def sill(m, x, z, w=1.2):
    """A sill, and what the rain has done below it. 10 triangles."""
    box(m, "smooth", (x - w / 2 - .2, -.16, z - .11), (x + w / 2 + .2, 0, z + .004), bevel=0, hide="f", tint=TRIM)
    if m.chance(.5):
        stain(m, "drip", x + m.rnd(-.3, .3), z - .11, m.rnd(.7, 1.5), m.rnd(.5, 1.1), m.rnd(.3, .6))


def awning(m, x, z, w=1.75, out=.85, drop=.75, faded=0.):
    """Canvas in yellow and white over a window whose head is at z: a hem that the wind has been at, and its two arms. 60 triangles."""
    n = 2 * round(w / .36) + 1
    xs, tilt = np.linspace(x - w / 2, x + w / 2, n + 1), m.rnd(-.03, .03)
    paints = ("#ecc766" if faded else YELLOW, "#fbf3df")
    for k, (a, b) in enumerate(zip(xs, xs[1:])):
        za, zb = (z + .12 - drop + tilt * (v - x) for v in (a, b))
        low = .17 * m.rnd(.85, 1.1)
        m.quads("canvas", [[(a, -out, za), (b, -out, zb), (b, -.02, z + .12), (a, -.02, z + .12)]], tint=paints[k % 2])
        m.put("canvas", [(a, -out - .004, za - .11), ((a + b) / 2, -out - .01, (za + zb) / 2 - low), (b, -out - .004, zb - .11), (b, -out, zb), (a, -out, za)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=paints[k % 2])
    for s in (-1, 1):
        e, t = x + s * w / 2, z + .12
        m.put("canvas", [(e, -.02, t), (e, -out, t - drop), (e, -out, t - drop - .11), (e, -.02, t - drop - .11)], [(0, 1, 2), (0, 2, 3)], [(s, 0, 0)] * 4, tint=paints[0])


def guard(m, x, z, w=1.5):
    """Seven bars between two rails before a French window that opens on nothing."""
    xs = np.linspace(x - w / 2, x + w / 2, 9)
    blocks(m, "iron", [(v - .009, -.13, z + .06) for v in xs], [(v + .009, -.112, z + .95) for v in xs], "klr", "#2f3b38")
    blocks(m, "iron", [(x - w / 2 - .02, -.14, z + h) for h in (.04, .95)], [(x + w / 2 + .02, -.1, z + h + .035) for h in (.04, .95)], "klrtb", "#2f3b38")
    for s in (-1, 1):
        blocks(m, "iron", [(x + s * w / 2 - .01, -.13, z + .93)], [(x + s * w / 2 + .01, 0, z + .965)], "lrtb", "#2f3b38")


def cooler(m, x, z):
    """A cooler in a window, held up by a board and a prayer: 40 triangles and a long stain."""
    box(m, "steel", (x - .33, -.42, z + .02), (x + .33, .06, z + .44), bevel=.01, tint="#cfcabb")
    m.quads("dark", [[(x - .28, -.423, z + .07), (x + .28, -.423, z + .07), (x + .28, -.423, z + .39), (x - .28, -.423, z + .39)]])
    for k in range(5):
        m.quads("steel", [[(x - .28, -.426, z + .09 + .06 * k), (x + .28, -.426, z + .09 + .06 * k), (x + .28, -.426, z + .12 + .06 * k), (x - .28, -.426, z + .12 + .06 * k)]], tint="#b9b4a4")
    stain(m, "drip", x, z - .1, .7, 2.1, .7, -.002)


def boarded(m, x, z, w=1.2, h=1.85):
    """A window that nobody has come to mend."""
    for k in range(5):
        with m.at(x + m.rnd(-.03, .03), -.05, z + .22 + .36 * k, lean=m.rnd(-4, 4)):
            box(m, "bare", (-w / 2 - .16, -.03, -.12), (w / 2 + .16, 0, .12), bevel=.004, hide="f", tint="#a98d68", vary=.1)


# stone ---------------------------------------------------------------------------------------------------------------------------

def balcony(m, x0, x1, z, out=1.05, gap=.4):
    """A slab on brackets, with balusters round its three open sides."""
    moulding(m, [(x0, 0), (x0, -out), (x1, -out), (x1, 0)], "shelf", z=z - .2, h=.2, out=.07, stuff="smooth", tint=TRIM, joint=0, steps=1)
    for stuff, by, h, look in (("terracotta", .01, z - .005, {}), ("smooth", .004, z - .194, dict(flip=True, tint=TRIM))):          # in under the moulding's slope, or one sees into it
        floor(m, stuff, [(x0 - by, -out - by), (x1 + by, -out - by), (x1 + by, 0), (x0 - by, 0)], h, cut=3., **look)
    for x in np.linspace(x0 + .25, x1 - .25, max(2, round((x1 - x0) / 1.9) + 1)):
        console(m, x, z - .76, .2, .56, out * .72, plain=True, stuff="smooth", tint=TRIM)
    rail(m, [(x0 + .1, 0), (x0 + .1, -out + .1), (x1 - .1, -out + .1), (x1 - .1, 0)], z, .86, gap, 2.4)
    for x in (x0 + .2, x1 - .2):
        stain(m, "drip", x, z - .22, .8, 1.8, .55)


def quoins(m, x, z0, z1, side, high=.62):
    """Corner stones in a wall's frame, long and short by turns, running back from its end at x to side. 10 triangles each."""
    n = round((z1 - z0) / high)
    h = (z1 - z0) / n
    over = .045 * (side > 0)                                            # of two walls that meet, one has the corner itself
    for k in range(n):
        far = .78 if k % 2 else .5
        a, b = sorted((x - over, x + side * far))
        box(m, "smooth", (a, -.045, z0 + k * h + .012), (b, 0, z0 + (k + 1) * h - .012), bevel=0, hide="f", tint=TRIM, vary=.03)


def eaves(m, x0, x1, z, holes=()):
    """A cornice under the roof and a run of blocks under it. holes: the windows close below, which its streaks leave out."""
    ledge(m, x0, x1, z - .5, .46, .3, "cornice")
    xs = np.arange(x0 + .5, x1 - .3, .92)
    blocks(m, "smooth", [(x - .09, -.2, z - .68) for x in xs], [(x + .09, 0, z - .42) for x in xs], "klrb", TRIM)
    ledge(m, x0, x1, z - .84, .12, .05)
    band(m, "streaks", x0, x1, z - .86, 1.5, .4, holes=holes)


def slopes(m, x, y0, y1, w, z, rise, over=.8):
    """A hipped roof over a wing that runs back, its boards and its rafter ends."""
    with m.at(x, 0, 0):
        planes = tops.hip(m, w, y0, y1, z, rise, TILE, over)
    return planes


def square_floor(m, stuff, x0, y0, x1, y1, z, **how):
    floor(m, stuff, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, **how)
