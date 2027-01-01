"""The rooms over the arcades, and the galleries, terraces and balconies that they look out from.

Everything is drawn in the frame of shops_shell.street: x from 0 at the left to 10, z up from the ground, the face of the house at y = 0.
"""
import math

import numpy as np

from parts import gardens, plants, porch, roofs_more, walls, windows
from parts.mouldings import consoles, moulding
from parts.signs_more import notice
from parts.wear import stain
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel

from parts.arcades import balusters, boarded, ironrail, splats, turned
from .shops_goods import chair, table, tinlamp
from .shops_lanes import fins
from .shops_openings import jalousie
from .shops_shell import DECK, EAVE, FRONT, HALF, WALL, opened, skin, street

WIDE = 2 * HALF


def sheet(x0, x1, z0=DECK, z1=EAVE):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def flush(m, look, piers=()):
    """Rooms that reach out over the walk, their windows in the face of the house; between them flat piers, where a house has money to show."""
    with street(m):
        opened(m, look, sheet(0, WIDE), look.front, sound=look.sound)
        if piers:
            _piers(m, piers, look)


def _piers(m, xs, look, low=4.56, top=6.94, w=.34):
    """Flat piers on a course at the height of the sills, which carry the cornice. 100 triangles each."""
    box(m, "stone", (.3, -.05, low), (WIDE - .3, .01, low + .08), bevel=0, hide="f", cut=2.5, tint=look.trim)
    for x in xs:
        box(m, "stucco", (x - w / 2, -.055, low + .08), (x + w / 2, .01, top), bevel=.008, hide="ftb", cut=1.2, tint=look.trim)
        for a, b, more in ((low + .08, low + .26, .03), (low + .26, low + .31, .015), (top - .3, top - .26, .015), (top - .14, top - .07, .02), (top - .07, top, .045)):
            box(m, "stone", (x - w / 2 - more, -.055 - more, a), (x + w / 2 + more, .01, b), bevel=.006 if more > .025 else 0, hide="f", tint=look.trim)


def balconies(m, look, xs=(), out=.55, wide=1.7):
    """The same, with a small iron balcony before some of its doors."""
    flush(m, look)
    with street(m):
        for x in xs:
            box(m, "stone", (x - wide / 2, -out, DECK + .02), (x + wide / 2, .02, DECK + .16), bevel=.02, hide="f", tint=look.trim)
            with m.at(x - wide / 2 + .24):
                consoles(m, wide - .48, DECK + .022, wide * .7, w=.14, h=.34, out=out * .75, plain=True, tint=look.trim)
            a, b, c, d = (x - wide / 2 + .04, .0), (x - wide / 2 + .04, .05 - out), (x + wide / 2 - .04, .05 - out), (x + wide / 2 - .04, .0)
            for p, q in ((a, b), (b, c), (c, d)):
                ironrail(m, p, q, DECK + .16, .9, look.iron)


def decking(m, x0, x1, back, tint, edge, stuff="dock"):
    """A gallery's floor from back to the front line, and the board that hides its timbers. x0 and x1 run from 0 at the house's -x end to 10."""
    boarded(m, x0 - HALF, back - .08, x1 - HALF, FRONT - .02, DECK, tint, .16, stuff, "y", up=True)
    for a, b in (((x0 - HALF, FRONT - .02), (x1 - HALF, FRONT - .02)), ((x0 - HALF, WALL), (x0 - HALF, FRONT - .04)), ((x1 - HALF, WALL), (x1 - HALF, FRONT - .04))):
        beam(m, "gloss", (*a, DECK - .155), (*b, DECK - .155), .04, .31, bevel=.008, cut=2.5, tint=edge)
        short = .035 if a[0] == b[0] else 0          # the edging of the sides stops at that of the front
        beam(m, "gloss", (*a, DECK + .005), (b[0], b[1] - short, DECK + .005), .11, .03, bevel=.006, cut=2.5, tint=edge)


def gallery(m, look, xs=(-4.84, -2.9, -.98, .98, 2.9, 4.84), style="chamfer", rail="iron", top=6.5, wide=.14, blinds=(), ceiling=True, reach=.42, kind="curve",
            frieze=False):
    """A deep veranda along the whole front: a wall of doors, a floor of boards, posts over those below, a railing, and louvred blinds where the sun gets in."""
    with street(m, look.back):
        opened(m, look, sheet(0, WIDE), look.front, kind=look.upskin)
    y = FRONT - .12
    decking(m, 0, WIDE, look.back, look.deck, look.edge)
    for x in xs:
        POSTS.get(style, porch.column)(m, x, y, DECK, top, style, wide, look.trim)
        for way in (-1, 1):
            if abs(x + way * .5) < HALF:
                porch.bracket(m, x + way * wide / 2, y, top, (way, 0), reach, kind, look.brackets, .04)
    half = HALF - .1
    _onposts(m, look, half, y, top, frieze)
    posts = [(-x, y) for x in xs]
    for a, b in [*zip(posts, posts[1:]), ((half, look.back), (half, y)), ((-half, y), (-half, look.back))]:
        RAILS[rail](m, a, b, look)
    for k in blinds:
        a, b = posts[k], posts[k + 1]
        louvred_blind(m, (a[0] - wide / 2, y), (b[0] + wide / 2, y), top, .95, look.shut)
    if ceiling:
        boarded(m, -half, look.back, half, y, top + .2, look.sky, .2)


def _onposts(m, look, half, y, top, frieze):
    """The timbers on the heads of a gallery's posts, and with frieze the boards from there to the underside of the roof."""
    for a, b in (((half + .065, y), (-half - .065, y)), ((half, look.back), (half, y - .065)), ((-half, y - .065), (-half, look.back))):
        beam(m, "gloss", (*a, top + .11), (*b, top + .11), .13, .22, bevel=.01, cut=2.5, tint=look.trim)
    if frieze:
        for a, b in (((half + .034, y), (-half - .034, y)), ((half, look.back), (half, y - .034)), ((-half, y - .034), (-half, look.back))):
            beam(m, "paint", (*a, (top + .2 + EAVE + .05) / 2), (*b, (top + .2 + EAVE + .05) / 2), .07, EAVE - top - .15, bevel=0, cut=2.5, tint=look.sky)


POSTS = dict(turned=lambda m, x, y, z0, z1, style, wide, tint: turned(m, x, y, z0, z1, wide + .03, tint, .38))
RAILS = dict(iron=lambda m, a, b, look: ironrail(m, a, b, DECK, .95, look.iron), splat=lambda m, a, b, look: splats(m, a, b, DECK, .95, look.rail, look.trim),
             cross=lambda m, a, b, look: porch.rail(m, (*a, DECK), (*b, DECK), "cross", .95, look.rail, top=look.trim))


def louvred_blind(m, a, b, z, high, tint):
    """A panel of slats that hangs between two posts from z down."""
    long = math.dist(a, b)
    with m.along(a, b, z - high):
        for p, q in (((0, .03), (long, .03)), ((0, high - .03), (long, high - .03)), ((.03, 0), (.03, high)), ((long - .03, 0), (long - .03, high)), ((long / 2, 0), (long / 2, high))):
            beam(m, "gloss", (p[0], 0, p[1]), (q[0], 0, q[1]), .06, .035, up=(0, -1, 0), bevel=0, tint=tint)
        for x0, x1 in ((.055, long / 2 - .025), (long / 2 + .025, long - .055)):
            windows.slats(m, x0, x1, .06, high - .06, tint, .075, 0, .05, back=True)


def terrace(m, look, out=1.95):
    """The upper storey set back to leave a terrace over the walk, with a balustrade round it."""
    with street(m, look.back):
        opened(m, look, sheet(0, WIDE), look.front)
    e = HALF - .01
    floor(m, look.tiles, [(-e, look.back), (e, look.back), (e, FRONT - .01), (-e, FRONT - .01)], DECK + .03, cut=.9, tint=look.tilestint)
    path = [(HALF - .2, look.back + .1), (HALF - .2, FRONT - .2), (-HALF + .2, FRONT - .2), (-HALF + .2, look.back + .1)]
    balusters(m, path, DECK + .02, .86, .385, 2.45, look.trim)
    for a, b in (((HALF, look.back), (HALF, FRONT - .1)), ((HALF, FRONT), (-HALF, FRONT)), ((-HALF, FRONT - .1), (-HALF, look.back))):
        with m.along(a, b):          # a kerb behind the moulding, whose back would show from above
            box(m, "stone", (0, 0, DECK), (math.dist(a, b), .1, DECK + .12), bevel=0, cut=2.5, hide="lrbk", tint=look.trim)


def turret(m, look, x=3.75, y=5.75, r=1.74, top=7.5, rise=2.15, name=(4.6, 4., 8.2, 4.95)):
    """The house with a round room on its corner, eight sides of it, under a pointed roof of its own. name is where the letters stand in front of the wall."""
    with street(m):
        skin(m, look, sheet(HALF - x, WIDE), [u.hole(a, z) for a, z, u in look.front], calm=(name,))
        for a, z, u in look.front:
            with m.at(a, 0, z):
                u.draw(m)
    ring = circle(r / math.cos(math.pi / 8), 8, x, y, 22.5)
    for z0, z1, k in ((3.5, 3.66, .8), (3.66, 3.8, .88), (3.8, DECK + .02, .96)):          # the steps that carry it out of the wall
        low = _stepped(x, y, r, k)
        moulding(m, [tuple(p) for p in low], "cap", z0, z1 - z0, .1, True, tint=look.trim, joint=0, steps=1)
        floor(m, "stucco", low, z0, cut=3., flip=True, tint=look.trim)
    _turretwalls(m, look, ring, top)
    line = [tuple(p) for p in ring]
    moulding(m, line, "string", DECK - .02, .2, .07, True, tint=look.trim, joint=0, steps=1)
    moulding(m, line, "cornice", top - .22, .24, .16, True, tint=look.trim, joint=0, steps=1)
    with m.at(x, y, top):
        roofs_more.spire(m, r, rise, 8, "seam", look.tin, look.trim, over=.26, flare=.5, gap=.5)


def _stepped(x, y, r, k):
    """One of the steps below it, k as large as the room: eight sides, but the one over the house's corner stays where the corner is, or that would come up
    through them like a spike."""
    low = circle(r / math.cos(math.pi / 8), 8, x, y, 22.5)
    low = (low - (x, y)) * k + (x, y)
    far = HALF - x + FRONT - y + .05          # how far x and y together lie out there
    low[0], low[1] = (x + k * r, y + far - k * r), (x + far - k * r, y + k * r)
    return low


def _turretwalls(m, look, ring, top):
    """Its eight sides, with the windows of look.bay in those one sees from the street; the others begin above the house's roof."""
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, 0))):
        unit, long = look.bay.get(k), math.dist(a, b)
        with m.along(a, b):
            if k in look.bay:
                skin(m, look, sheet(0, long, DECK, top), [unit.hole(long / 2, 4.85)] if unit else [])
            else:          # no dirt on these: what the roof leaves of them is a hand's breadth
                panel(m, "stucco", sheet(0, long, EAVE, top), tint=look.body)
            if unit:
                with m.at(long / 2, 0, 4.85):
                    unit.draw(m)


def pergola(m, look, x0=.2, x1=5.3, z=6.5):
    """Posts and poles over half of the terrace, and the passion fruit that has taken them: what hangs down there is tomorrow's juice."""
    y0, y1 = look.back, FRONT - .2
    a, b = HALF - x0, HALF - x1
    for x in (a - .02, (a + b) / 2, b):
        post_ = (x, y1)
        beam(m, "gloss", (*post_, DECK + .9), (*post_, z), .11, .11, up=(0, 1, 0), bevel=0, tint=look.trim)
    for y in (y1, y0 + .06):
        beam(m, "gloss", (b - .25, y, z + .07), (a + .2, y, z + .07), .08, .15, bevel=0, cut=3., tint=look.trim)
    for x in np.linspace(b, a, 9):
        beam(m, "gloss", (x, y0, z + .2), (x, y1 + .32, z + .2), .05, .11, bevel=0, tint=look.trim, vary=.04)
    for path, thick, hang, foot in (([(a - .1, y1 - .12, DECK), (a - .06, y1 - .06, 5.3), (a - .1, y1 + .05, z + .3), (a - 1.6, y1 + .16, z + .42), (a - 3.2, y1 + .1, z + .34), (b + .6, y1, z + .3)], .42, 1., True),
                                    ([(a - .1, y1, z + .3), (a - .5, y0 + 1.1, z + .36), (a - 1.3, y0 + .5, z + .36)], .36, .8, False)):
        plants.bougainvillea(m, path=path, colour="ivy", green=.6, thick=thick, hang=hang, foot=foot, plain=True)
    _juice(m, (b, y1 - .55, z - .3), (a + .2, y1 + .55, z + .14))


def _juice(m, low, high, count=13):
    """Passion fruit in a vine that has been drawn between the corners low and high: each hangs from the lowest leaf thereabouts, or it
    would float, or nobody would see it."""
    piles = [pile.whole() for stuff, pile in m.piles.items() if "lea" in stuff]
    leaves = np.concatenate([p[t].mean(1) for p, _, _, _, t in piles])
    leaves = leaves[((leaves > low) & (leaves < high)).all(1)]
    for x in np.linspace(low[0], high[0], count + 2)[1:-1]:
        near = leaves[abs(leaves[:, 0] - x) < .25]
        if not len(near):
            continue
        x, y, z = near[near[:, 2].argmin()]
        lathe(m, "smooth", [(0, -.052), (.036, -.022), (.036, .02), (0, .046)], x, y, z - .06, 5, limit=90, tint=m.pick(("yellow", "#d8902f", "#e8c347", "#8f9a3c")))


def garden(m, look, awnings=(5, 8.1), **how):
    """A terrace with a pergola at one end, awnings over the other doors, and plants in everything that holds earth."""
    terrace(m, look)
    pergola(m, look, **how)
    with street(m, look.back):
        for x in awnings:
            windows.awning(m, 1.75, .95, .55, "white", look.shut, x=x, z=6.72)
    for x, y, plant in ((-.4, FRONT - .55, "areca"), (-2.5, FRONT - .6, "hibiscus"), (-4.4, FRONT - .6, "fern"), (2.1, look.back + .4, "croton")):
        with m.at(x, y, DECK + .03):
            gardens.potted(m, plant, plain=True)
    table(m, -3.3, 5.9, DECK + .03), chair(m, -3.9, 5.9, DECK + .03, 80), chair(m, -2.7, 5.95, DECK + .03, -95), tinlamp(m, 2.2, 5.75, 5.95, .5, tint=look.shut)


def halved(m, look, x=4.95, top=6.56, wide=.16):
    """One half of the rooms reaches out over the walk, the other stands back behind a gallery of its own."""
    with street(m):
        opened(m, look, sheet(0, x), [t for t in look.front if t[0] < x], age=look.age * .5, sound=look.sound)
    with m.along((HALF - x, FRONT), (HALF - x, look.back)):
        skin(m, look, sheet(0, FRONT - look.back))
    with street(m, look.back):
        opened(m, look, sheet(x, WIDE), [t for t in look.front if t[0] > x], tint=look.inner)
    boarded(m, -HALF, look.back - .08, HALF - x, FRONT - .02, DECK, look.deck, .16, "dock", "y", up=True)
    for a, b in (((HALF - x, FRONT - .02), (-HALF, FRONT - .02)), ((-HALF + .02, FRONT - .04), (-HALF + .02, look.back))):          # what its boards end against
        beam(m, "paint", (*a, DECK + .0535), (*b, DECK + .0535), .04, .137, bevel=0, cut=3., end="none", hide="b", tint=look.trim)
    y, far = FRONT - .12, -HALF + .1
    for px in (HALF - x - .1, -2.45, far + .06):
        porch.column(m, px, y, DECK, top, "chamfer", wide, look.trim)
    for (x0, y0), b, in_ in (((HALF - x, y), (far - .07, y), 0), ((far, y), (far, look.back), 1)):          # the side's start where the front's end
        beam(m, "gloss", (x0, y0 - .07 * in_, top + .12), (*b, top + .12), .14, .24, bevel=.01, cut=2.5, tint=look.trim)
        beam(m, "paint", (x0, y0 - .04 * in_, (top + .2 + EAVE + .05) / 2), (*b, (top + .2 + EAVE + .05) / 2), .08, EAVE - top - .15, bevel=0, cut=2.5, end="flat", tint=look.trim)
    for a, b in (((HALF - x - .1, y), (-2.45, y)), ((-2.45, y), (far + .06, y)), ((far, y), (far, look.back))):
        RAILS["cross"](m, a, b, look)
    boarded(m, far, look.back, HALF - x, y, top + .22, look.sky, .2)
    with street(m):
        look.mural(m)


def closed_in(m, look, top=6.62, wide=.2):
    """A gallery that has been closed in bay by bay as the family grew: blocks with holes first, then glass slats, then whatever a storm had left over."""
    with street(m, look.back):
        opened(m, look, sheet(0, WIDE), look.front, tint=look.inner)
    decking(m, 0, WIDE, look.back, "grey", "chalk", "concrete")
    stops = (.1, 2.5, 4.95, 7.45, 9.9)
    y = FRONT - .12
    for x in stops:
        box(m, "concrete", (HALF - x - wide / 2, y - wide / 2, DECK), (HALF - x + wide / 2, y + wide / 2, top), bevel=.012, hide="tb", cut=1.2, tint=look.posts)
    for a, b in (((HALF, y), (-HALF, y)), ((HALF - .1, look.back), (HALF - .1, y - .1)), ((-HALF + .1, y - .1), (-HALF + .1, look.back))):
        beam(m, "concrete", (*a, (top + EAVE) / 2), (*b, (top + EAVE) / 2), .2, EAVE - top, bevel=.01, cut=1.6, end="flat", tint=look.trim)
    boarded(m, -HALF + .1, look.back, HALF - .1, y, top + .12, "chalk", .24)
    with street(m, FRONT - .16):
        for (a, b), fill in zip(zip(stops, stops[1:]), (_pierced, _slatted, _patched, None)):
            if fill:
                fill(m, a + wide / 2, b - wide / 2, top, look)
    with m.along((HALF - .1, look.back), (HALF - .1, y)):
        _pierced(m, 0, y - look.back - .1, top, look)
    for a, b in (((HALF - stops[3] - .1, y), (HALF - stops[4] + .1, y)), ((-HALF + .1, y - .1), (-HALF + .1, look.back))):
        ironrail(m, a, b, DECK, .95, look.iron)


def _pierced(m, x0, x1, top, look, low=.0, gap=.31):
    """Blocks with a hole in each, laid as a screen, and a wall of plain ones below: seen whole from both sides. 8 triangles a stroke."""
    sill = DECK + .75
    box(m, "stucco", (x0, -.06, DECK), (x1, .06, sill), bevel=0, hide="lrb", cut=1., tint=look.ground or look.body)
    nx, nz = max(1, round((x1 - x0) / gap)), max(1, round((top - sill) / gap))
    for k in range(nx + 1):
        x = x0 + (x1 - x0) * k / nx
        beam(m, "concrete", (x, 0, sill), (x, 0, top), .035, .09, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=look.posts)
    for k in range(nz + 1):
        z = sill + (top - sill) * k / nz
        beam(m, "concrete", (x0, 0, z), (x1, 0, z), .035, .088, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=look.posts)
    p, q = (x1 - x0) / nx, (top - sill) / nz
    for i in range(nx):          # a leaf of concrete across each hole, this way and that
        for j in range(nz):
            a, b = (x0 + i * p, sill + j * q), (x0 + (i + 1) * p, sill + (j + 1) * q)
            a, b = (a, b) if (i + j) % 2 else ((a[0], b[1]), (b[0], a[1]))
            beam(m, "concrete", (a[0], 0, a[1]), (b[0], 0, b[1]), .03, .05, up=(0, -1, 0), bevel=0, cut=9., end="none", tint=look.posts)


def _slatted(m, x0, x1, top, look):
    """A low wall and three windows of glass slats, one of them mended with a board."""
    low, third = DECK + .95, (x1 - x0) / 3
    units = [(x0 + third * (k + .5), low + .03, jalousie(third - .07, top - low - .1)) for k in range(3)]
    walls.render(m, [(x0, DECK), (x1, DECK), (x1, top), (x0, top)], [u.hole(x, z) for x, z, u in units], "turquoise", "smooth", .8, cut=1.)
    for x, z, u in units:
        with m.at(x, 0, z):
            u.draw(m)
    beam(m, "concrete", (x0, -.03, low), (x1, -.03, low), .05, .1, bevel=.006, tint="chalk")
    m.quads("stucco", [[(x1, .145, DECK), (x0, .145, DECK), (x0, .145, top), (x1, .145, top)], [(x0, .145, DECK), (x0, 0, DECK), (x0, 0, top), (x0, .145, top)], [(x1, 0, DECK), (x1, .145, DECK), (x1, .145, top), (x1, 0, top)]], tint=look.inner)          # from within


def _patched(m, x0, x1, top, look):
    """Plywood, a sheet of tin and a cooler through a hole that was cut for it."""
    half = (x0 + x1) / 2
    for a, b, z0, z1, stuff, tint in ((x0, half, DECK, top, "freshply", "#cfc8ba"), (half, x1, DECK, DECK + 1.5, "freshply", "#b3ab9c"), (half, x1, DECK + 1.5, top, "freshply", "#a3bcc0")):
        box(m, stuff, (a + .004, -.01, z0), (b - .004, .012, z1), bevel=0, cut=1.2, tint=tint)
    for x in (x0 + .03, half, x1 - .03):
        beam(m, "bare", (x, -.03, DECK), (x, -.03, top), .07, .035, up=(0, -1, 0), bevel=.004, tint="#9c8768")
    beam(m, "bare", (x0, -.03, DECK + 1.5), (x1, -.03, DECK + 1.5), .07, .035, up=(0, -1, 0), bevel=.004, tint="#9c8768")
    with m.at((half + x1) / 2, 0, DECK + 1.72):
        box(m, "seam", (-.3, -.34, 0), (.3, .02, .42), bevel=.014, hide="f", tint="chalk")
        fins(m, -.25, .25, .05, .37, -.343, "chalk")
        stain(m, "rustrun", 0, -.02, .5, 1.4, .9, -.014)
    notice(m, "tag_d", (x0 + half) / 2, DECK + 1.2, .9, hold="stuck", y=-.014)


UPPERS = dict(garden=garden, halved=halved, closed=closed_in, flush=flush, balconies=balconies, gallery=gallery, terrace=terrace, turret=turret)


def upper(m, look):
    UPPERS[look.upper](m, look, **look.upperhow)
    if look.life:
        look.life(m, look)

