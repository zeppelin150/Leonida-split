"""Sheds: portal frames, whole sheds, roller, steel and hangar doors, a hoist.

Wall things stand in a wall's own frame (m.along): x along it, z up, its face at y and outside towards -y. The ribbed sheets come from steel_sheets.py and can be called from
here too; bars, stairs and railings come from steel.py, tanks and pipes from steel_tanks.py.
"""
import itertools
import math

import numpy as np

from shop.mesh import unit
from shop.outline import creased, fill
from shop.solids import beam, box, lathe, rod, tube

from . import roofs
from .fittings import bend, chain
from .steel import CONCRETE, bar, foot, gusset, nuts
from .steel_sheets import (BLOOMS, SHEETS, _dented, _knocked, _knocks, _sheet, askew, flashing, mark, on_ribs, ribbed,  # noqa: F401 (others look for them here)
                           sheeting, weathered)
from .walls import aside
from .wear import free, stain


# whole sheds --------------------------------------------------------------------------------------------------

def frames(m, w=10., d=12., h=4., rise=1.1, bays=3, tint="oxblood", purlins=4, girts=(1.3, 2.7), braced=True, size=.24, plain=False, pads=True, gaps=()):
    """A shed's bones: portals of I-beams across x, one every bay along y, purlins and girts between them, crossed rods in the first bay. 3,100 triangles for three bays,
    plain 580. pads=False stands it on a floor. gaps are the openings in its long sides, as (1 right or -1 left, from y, to y, height): no post or girt runs across them."""
    ys = np.linspace(-d / 2 + .15, d / 2 - .15, bays + 1)
    for y, s in itertools.product(ys, (-1, 1)):
        _half_portal(m, s, y, w, h, rise, size, tint, plain, .16 * pads, _over(gaps, s, y, size * .3))
    for s in (-1, 1):
        ours = [g[1:] for g in gaps if g[0] == s]
        _rails(m, s, ys, w, h, rise, purlins, girts, plain, ours)
        if braced and not plain:
            _brace(m, s * (w / 2 - .146), ys, ours, h)
        for a, b, top in ours:                                                                  # what the sheets round an opening are screwed to
            for p, q in (((a - .03, 0), (a - .03, top + .04)), ((b + .03, 0), (b + .03, top + .04)), ((a - .06, top + .07), (b + .06, top + .07))):
                beam(m, "duct", (s * (w / 2 - .08), *p), (s * (w / 2 - .08), *q), .14, .06, (1, 0, 0), 0, 9., tint="silver")


def _over(gaps, s, y, near):
    """How high a post at y on side s has to begin to stand clear of the openings there."""
    return max((top + .1 for side, a, b, top in gaps if side == s and a - near < y < b + near), default=0)


def _brace(m, x, ys, gaps, h):
    """Crossed rods in the first bay without an opening, clear of the girts."""
    for p, q in [(p, q) for p, q in zip(ys, ys[1:]) if all(b < p or a > q for a, b, _ in gaps)][:1]:
        for a, b in (((p, .3), (q, h - .3)), ((q, .3), (p, h - .3))):
            rod(m, "steel", (x, *a), (x, *b), .012, 5, 9., "none", tint="charcoal")


def _rails(m, s, ys, w, h, rise, purlins, girts, plain, gaps=()):
    """What the sheets of one side are screwed to: purlins on its rafters and girts on its posts, from end to end of the shed."""
    kind, tilt, look = "flat" if plain else "u", math.degrees(math.atan2(rise, w / 2)), dict(w=.05, t=.005, tint="silver", stuff="duct", end="none" if plain else "flat", cut=9.)
    for k in np.linspace(.06, .97, purlins):
        with m.at(s * (w / 2) * (1 - k), 0, h + rise * k - .04, lean=tilt * s):
            bar(m, (0, ys[0] - .15, 0), (0, ys[-1] + .15, 0), kind, .14, **look)
    for z in girts:
        for a, b in free(ys[0] - .15, ys[-1] + .15, [(a, b) for a, b, top in gaps if top > z - .07]):
            bar(m, (s * (w / 2 - .08), a, z), (s * (w / 2 - .08), b, z), kind, .14, **look)


def _half_portal(m, s, y, w, h, rise, size, tint, plain, pad, over=0):
    """One post with its rafter, a plate at the knee. Over an opening it stands on the frame of that."""
    e, knee, kind = s * (w / 2 - size / 2), np.array([0, y, h + rise]), "box" if plain else "i"
    bar(m, (e, y, over), (e, y, h), kind, size, size * .6, up=(1, 0, 0), tint=tint)
    bar(m, (e, y, h - size * .4), knee - (0, 0, size * .4), kind, size, size * .6 - .004, tint=tint)          # no wider than the post it runs into
    if not plain and not over:
        foot(m, e - s * .03, y, 0, size * 1.35, pad, tint)
    if not plain:
        gusset(m, (e - s * .24, y, h - .22 - size * .4), (1, 0, 0), (0, -1, 0), .42, .42, .02, tint=tint, spots=())


SHED_DOORS = (("front", -1.6, 3.6, 3.4, "roller"), ("front", 2.6, .96, 2.1, "door"))


def shed(m, w=10., d=14., h=4.2, rise=1.2, kind="rib", tint="sky", roof="seam", roof_tint="silver", trim="white", openings=SHED_DOORS, bays=3, bones="oxblood", kerb=.25, lights=5,
         age=.5, gutters=True, plain=False, **how):
    """A whole steel shed, its gable to the front: bones, walls on a concrete kerb, doors, roof with sheets that let light in (every lights-th), corner trim, gutters. 28,000
    triangles, 21,000 without its bones, plain 6,700. openings: (side, x from the middle as you look at it, width, height, roller, door, hangar or hole). bones=None leaves the frame
    out, when it is shut."""
    corners = np.array([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)])
    inside = "ribs" if bones and not plain else "flat"
    for side, a, b in zip(("front", "left", "back", "right"), corners, np.roll(corners, -1, 0)):
        long = math.dist(a, b)
        ours = [(long / 2 + x - wide / 2, 0, long / 2 + x + wide / 2, high, what) for s, x, wide, high, what in openings if s == side]
        with m.along(a, b):
            sheeting(m, 0, long, kerb - .012, [(0, h), (long / 2, h + rise * (side in "frontback")), (long, h)], kind, ours, 0, tint, age=age, back=inside, plain=plain, **how)
            _foot_and_doors(m, long, ours, kerb, trim, age, plain)
    if bones:
        frames(m, w - .04, d - .04, h, rise, bays, bones, plain=plain, pads=False, gaps=_side_gaps(openings))
    _shed_roof(m, w / 2, d / 2, h + .04, rise / (w / 2), roof, roof_tint, trim, lights, age, plain, gutters)
    for c in corners - np.sign(corners) * .0085:
        box(m, "seam", (*(c - .0575), kerb - .02), (*(c + .0575), h), .006, 1.5, tint=trim)


def _side_gaps(openings):
    """A shed's openings in its long sides, the way frames takes them."""
    s = dict(left=-1, right=1)
    return [(s[side], s[side] * x - wide / 2, s[side] * x + wide / 2, high) for side, x, wide, high, _ in openings if side in s]


def _foot_and_doors(m, long, ours, kerb, trim, age, plain):
    """The kerb a shed's wall stands on, between its openings, and what fills those. The corner of two walls belongs to the one that begins there; beside an opening the kerb
    stands a hair before the trim of the sheets."""
    for p, q in free(0, long, [(o[0], o[2]) for o in ours]):
        box(m, "concrete", (p + .003 if p else -.02, -.02, -.1), (q - .003 if q < long else long - .18, .18, kerb), .008, 2., tint=CONCRETE)
    for o in ours:
        _opening(m, *o, trim, age, plain)


def _opening(m, x0, z0, x1, z1, what, trim, age, plain):
    """What fills one opening of a shed."""
    x, w = (x0 + x1) / 2, x1 - x0
    if what == "roller":
        roller(m, x, 0, w - .16, z1 - .05, age=age, plain=plain)
    elif what == "door":
        steel_door(m, x, .02, w - .09, z1 - .09, age=age)
    elif what == "hangar":
        hangar_doors(m, w, z1, x=x, age=age)
    else:
        for a, b in (((x0, 0), (x0, z1)), ((x0, z1), (x1, z1)), ((x1, z1), (x1, 0))):
            beam(m, "seam", (a[0], -.01, a[1]), (b[0], -.01, b[1]), .09, .09, (0, 1, 0), .004, tint=trim)


def _shed_roof(m, e, r, z, k, kind, tint, trim, lights, age, plain, gutters, over=.18):
    """Both slopes, the cap on the ridge, boards up the gables and gutters with their pipes."""
    low, top, planes = z - over * k, z + e * k, []
    for s in (1, -1):
        p = [(s * (e + over), -s * (r + .1), low), (s * (e + over), s * (r + .1), low), (0, s * (r + .1), top), (0, -s * (r + .1), top)]
        planes.append(p)
        with roofs.laid(m, p) as flat, m.at(tip=-90):
            every = range(2, 99, lights) if lights else ()
            sheeting(m, 0, flat[1, 0], 0, flat[2, 1], kind, tint=tint, age=age * .7, dents=0, lights=every, screws=0, back="flat", plain=plain)
            if not gutters:                                                                # the ends of the ribs, or one would look in there from the ground
                comb, t = fill([(0, .004), *ribbed(kind, 0, flat[1, 0]) - (0, .003), (flat[1, 0], .004)])
                m.put("seam", np.insert(comb, 2, 0, 1), t[np.ptp(comb[t, 1], 1) > 0, ::-1], np.full((len(comb), 3), (0, 0, -1.)), tint=tint)      # without slivers in its foot
        for end in (-1, 1):
            a, b = np.array([(s * (e + over), end * (r + .1), low), (0, end * (r + .1), top)]) + (0, end * (.01 + .0015 * s), -.03)
            beam(m, "seam", a, b + unit(b - a) * .1 * k, .05, .2, None, .005, 1.5, tint=trim)                   # they cross at the ridge, or a notch would stay open
        if gutters:
            roofs.fascia(m, p[0], p[1], .14, tint=trim, gutter=trim, stuff="seam")
            for end in (-1, 1):
                roofs.downpipe(m, s * (e + .03), end * (r - .4), low - .05, 0, (s, 0), trim)
    beam(m, "seam", (0, -r - .08, top - .02), (0, r + .08, top - .02), .16, .05, None, 0, 3., tint="silver")       # closes the joint, and the cap lies over it
    roofs.cap(m, "seam", (0, -r - .12, top + .007), (0, r + .12, top + .007), roofs.normal(planes[0]), roofs.normal(planes[1]), tint)


# doors --------------------------------------------------------------------------------------------------------

def roller(m, x=0., z=0., w=3., h=3.2, y=0., open=0., tint="silver", kind="slat", hood=True, age=.5, dents=.6, rail="grey", plain=False):
    """A roller door in front of an opening w by h whose sill's middle is at x, z: guides, curtain, drum box, handles and padlock. open is how far it is up, 0 to 1.
    kind: slat (1,550 triangles at 3 by 3.2, plain 350) or sheet (the broad ribs of a lock-up, 1,000, plain 260)."""
    with m.at(x, y, z):
        for s in (-1, 1):
            bar(m, (s * (w / 2 + .125), -.053, 0), (s * (w / 2 + .125), -.053, h + .1), "u", .09, .075, .005, up=(0, 1, 0), roll=90 + 90 * s, tint=rail)          # the curtain runs between its lips
        if hood:
            box(m, "seam", (-w / 2 - .12, -.34, h - .02), (w / 2 + .12, -.004, h + .36), .012, tint=rail)
        low = open * (h - .16)
        knocks = [] if plain else [(m.rnd(-w / 2, w / 2), low + m.rnd(.2, 1.4), m.rnd(.25, .6), m.rnd(.02, .05)) for _ in range(int(w * dents + m.rnd()))]
        _curtain(m, w + .14, low, h, kind, tint, knocks, plain)
        beam(m, "steel", (-w / 2, -.055, low + .03), (w / 2, -.055, low + .03), .045, .06, None, 0, 1.5, tint=rail)
        if not plain:
            _roller_things(m, w, h, low, rail, open < .1, age)


def _roller_things(m, w, h, low, rail, shut, age):
    """Bolts up the guides, two handles, a padlock on a shut door, rust and stains."""
    for s in (-1, 1):
        nuts(m, [(s * (w / 2 + .07), -.096, c) for c in np.arange(.25, h, .8)], (0, -1, 0), .012), steel_handle(m, s * w * .24, -.08, low + .12)
    if shut:
        _padlock(m, w / 2 - .12, -.075, low + .2)
    if age:
        x, high = np.linspace(-w / 2, w / 2, max(3, round(w / .5))), min(low + 1., h)
        net = np.stack([np.stack([x, 0 * x - .069, 0 * x + z], -1) for z in (low, high)])
        fade = np.concatenate([.5 / (1 - m.dice.uniform(.1, .45, len(x)) * age), np.full(len(x), .5)])
        m.grid("rustspots", net, np.broadcast_to((0, -1., 0), net.shape), net[..., [0, 2]] + m.dice.uniform(0, 5, 2), fade=fade)
        for _ in range(int(w * 1.3) if h - low > .8 else 0):                                                     # a curtain that is nearly up has no room for them
            stain(m, m.pick(("drip", "blot", "soot")), m.rnd(-w / 2 + .3, w / 2 - .3), m.rnd(low + .8, h), m.rnd(.3, .6), m.rnd(.5, .8), age * .7, -.07)


def _curtain(m, w, low, h, kind, tint, knocks, plain):
    """The part of a roller door that rolls up: slats or ribs across, from low to h, seen from both sides."""
    gap, shape = (.075, ((0, 0), (.2, .8), (.5, 1), (.8, .8))) if kind == "slat" else (.16, ((0, 0), (.12, 1), (.5, 1), (.62, 0)))
    gap, (at, up) = gap * (2 if plain else 1), np.array(shape).T
    z = (np.arange(math.ceil((h - low) / gap) + 1)[:, None] + at).ravel() * gap + low
    p, n, _, gaps = creased(np.column_stack([z, -np.resize(up, len(z)) * .014])[z < h + gap], False, 50. if kind == "slat" else 20.)
    x = np.linspace(-w / 2, w / 2, 2 if plain else max(3, round(w / .7)))
    u, v = np.meshgrid(x, p[:, 0], indexing="ij")
    d, dx, dz = _knocked(u, v, knocks)
    net, way = np.stack([u, p[:, 1] - .05 + d, v], -1), np.stack([dx, 0 * u - 1, n[:, 0] / np.maximum(-n[:, 1], .2) + dz], -1)
    m.grid("seam", net[::-1], unit(way[::-1]), net[::-1][..., [0, 2]], drop=gaps, tint=tint)
    y = -.044 + max([k[3] for k in knocks], default=0)
    top = p[-1, 0]
    back = np.array([[(w / 2, y, low), (-w / 2, y, low)], [(w / 2, y, top), (-w / 2, y, top)]])
    m.grid("seam", back, np.broadcast_to((0, 1., 0), (2, 2, 3)), back[..., [0, 2]], tint="grey")
    _rim(m, w / 2, low, top, y)


def _rim(m, e, low, top, y):
    """Shuts a curtain whose back is at y: along its head, and where dents push that back past the bar at its foot or out of the guides, there as well."""
    faces = [[(-e, -.064, top), (e, -.064, top), (e, y, top), (-e, y, top)]]
    if y > -.0325:
        faces.append([(-e, y, low), (e, y, low), (e, -.0325, low), (-e, -.0325, low)])
    if y > -.012:
        faces += [[(s * e, y, low), (s * e, -.012, low), (s * e, -.012, top), (s * e, y, top)][::-s] for s in (-1, 1)]
    m.quads("seam", faces, tint="grey")


def steel_handle(m, x=0., y=0., z=1., w=.14, tint="charcoal"):
    """A bar to pull by, along x, standing off a face that looks to -y. 70 triangles."""
    tube(m, "steel", bend([(x - w / 2, y + .02, z), (x - w / 2, y - .035, z), (x + w / 2, y - .035, z), (x + w / 2, y + .02, z)], .02, 2), .008, 5, end="none", tint=tint)


def _padlock(m, x, y, z):
    """A hasp with a lock in it."""
    box(m, "steel", (x - .07, y - .005, z - .025), (x + .07, y + .03, z + .025), 0, hide="f", tint="silver")
    tube(m, "steel", [(x - .018, y - .012, z), (x - .018, y - .012, z + .03), (x, y - .012, z + .042), (x + .018, y - .012, z + .03), (x + .018, y - .012, z)], .005, 4, end="none", tint="silver")
    box(m, "brass", (x - .028, y - .026, z - .045), (x + .028, y - .002, z + .002), .004, tint="gold")


def steel_door(m, x=0., z=0., w=.95, h=2.08, y=0., tint="grey", frame="charcoal", sign=True, louvre=True, hand=1, age=.5):
    """A steel door in its frame, standing on a face at y: hinges, lever, closer, kick plate, a louvre low down, a warning sign. 520 triangles.

    It needs no hole. Its frame stands .07 out of the face and covers a hole up to w + .1 wide and h + .04 high, whose foot is at z. A wall's foot that stands out as far
    swallows the frame: leave the foot out there, or give y the foot's face. Nothing closes a larger hole behind it."""
    with m.at(x, y, z):
        e = w / 2 + .035
        for a, b in (((-e, 0), (-e, h)), ((e, 0), (e, h)), ((-e - .035, h + .035), (e + .035, h + .035))):
            beam(m, "steel", (a[0], -.039, a[1]), (b[0], -.039, b[1]), .07, .07, (0, 1, 0), .003, tint=frame)
        _stop(m, w, h, frame)
        box(m, "steel", (-w / 2 + .004, -.045, .012), (w / 2 - .004, -.005, h - .004), .003, .7, tint=tint)
        box(m, "duct", (-w / 2 + .05, -.049, .05), (w / 2 - .05, -.04, .27), 0, hide="f", tint="silver")
        for c in (.25, 1., h - .3):
            rod(m, "steel", (-hand * (w / 2), -.055, c), (-hand * (w / 2), -.055, c + .11), .012, 6, tint=frame)
        box(m, "steel", (hand * (w / 2 - .09) - .028, -.053, .95), (hand * (w / 2 - .09) + .028, -.04, 1.17), .002, hide="f", tint="silver")
        tube(m, "steel", bend([(hand * (w / 2 - .09), -.05, 1.07), (hand * (w / 2 - .09), -.1, 1.07), (hand * (w / 2 - .22), -.1, 1.07)], .025), .01, 6, tint="silver")
        box(m, "steel", (-hand * w * .1 - .12, -.1, h - .12), (-hand * w * .1 + .12, -.045, h - .06), .004, hide="f", tint="charcoal")
        for c in np.arange(.42, .72, .045) if louvre else ():
            beam(m, "steel", (-w * .26, -.053, c), (w * .26, -.053, c), .034, .003, (0, -.7, .7), 0, 9., tint=tint)
        if sign:
            mark(m, "danger", 0, 1.42, .36, .22, -.05)
        if age:
            stain(m, "rustrun", hand * (w / 2 - .09), .95, .1, .5, age, -.046), stain(m, "mud", 0, .62, w * .9, .6, age, -.05)


def _stop(m, w, h, tint):
    """The threshold under a steel door, and the strip its leaf closes against: one would look past its edges otherwise. 18 triangles."""
    a, b, z = w / 2 + .002, w / 2 - .012, h + .002
    strips = np.array([[(p, .006), (q, .006), (q, z), (p, z)] for p, q in ((-a, -b), (b, a))] + [[(-b, h - .012), (b, h - .012), (b, z), (-b, z)]])
    for y, way in ((-.0055, 1), (-.0035, -1)):
        m.quads("steel", np.insert(strips, 1, y, 2)[:, ::way], tint=tint)
    with aside(m):
        box(m, "steel", (-w / 2, -.07, 0), (w / 2, -.004, .0125), 0, 2., hide="lrb", tint="silver")


def hangar_doors(m, w=16., h=5., leaves=4, open=.35, x=0., y=0., z=0., tint="sky", frame="slate", kind="rib", stripe=True, age=.5):
    """Sliding doors across an opening whose middle is at x: ribbed leaves on two tracks under a hood, with wheels, braces and a small door in one of them.
    open slides them apart, 0 to 1 (half of the opening at most). 1,650 triangles a leaf."""
    wide = w / leaves + .12
    with m.at(x, y, z):
        bar(m, (-w / 2 - .5, -.3, h + .18), (w / 2 + .5, -.3, h + .18), "i", .24, .2, tint=frame)
        box(m, "seam", (-w / 2 - .6, -.62, h + .3), (w / 2 + .6, 0, h + .36), .004, 2., tint=frame), box(m, "seam", (-w / 2 - .6, -.64, h + .02), (w / 2 + .6, -.6, h + .36), .004, 2., tint=frame)
        for k in range(leaves):
            home = -w / 2 + w / leaves * (k + .5)
            side = -1 if k < leaves / 2 else 1
            end = side * (w / 2 - wide / 2)
            track = -.18 - .24 * ((k if side < 0 else leaves - 1 - k) % 2)
            with m.at(home + (end - home) * open, track, 0):
                _leaf(m, wide, h, tint, frame, kind, age, k == leaves // 2, stripe)
        for t in (-.18, -.42):
            beam(m, "rust", (-w / 2 - .4, t, .008), (w / 2 + .4, t, .008), .05, .024, None, 0, 2.5, hide="b")


def _leaf(m, w, h, tint, frame, kind, age, door, stripe):
    """One leaf of a hangar's doors, its outer face at y = -.04."""
    hole = [(-.5, .137, .5, 2.14)] if door else []          # its sill lies inside the bar below it
    sheeting(m, -w / 2 + .03, w / 2 - .03, .14, h - .03, kind, hole, -.045, tint, age=age, dents=.35)
    for a, b in (((-1, -.01), (-1, 1)), ((1, -.01), (1, 1)), ((-1, 0), (1, 0)), ((-1, .36), (1, .36)), ((-1, .7), (1, .7)), ((-1, 1), (1, 1))):
        beam(m, "steel", (a[0] * (w / 2 - .04), .03, .1 + a[1] * (h - .17)), (b[0] * (w / 2 - .04), .03, .1 + b[1] * (h - .17)), .08, .08, (0, 1, 0), 0, 2.5, "none", tint=frame)
    rod(m, "steel", (-w / 2 + .06, .05, .36 * h), (w / 2 - .06, .05, .7 * h), .014, 5, end="none", tint=frame)
    flashing(m, [(-w / 2 - .01, h - .03), (w / 2 + .01, h - .03)], .09, frame, .118, .024)                     # as deep as the sheet with its dents
    for s in (-1, 1):
        flashing(m, [(s * (w / 2 - .03), .08), (s * (w / 2 - .03), h - .03)], .09, frame, .114, .024)
        with m.at(s * w * .36, .0, .1, tip=90):
            lathe(m, "rust", [(0, -.03), (.09, -.03), (.09, .03), (0, .03)], seg=10)
    if stripe:
        mark(m, "hazard", w / 2 - .035, 1.25, .085, .9, -.1)
    if door:
        steel_door(m, 0, .15, .9, 1.94, -.05, tint, frame, louvre=False)


def hoist(m, x=0., z=3., y=0., reach=1.2, tint="yellow"):
    """A swinging arm over a loading door, with its chain block and hook. 610 triangles."""
    with m.at(x, y, z):
        bar(m, (0, .05, 0), (0, -reach, 0), "i", .16, .09, tint=tint), rod(m, "steel", (0, 0, .62), (0, -reach * .8, .08), .014, 6, tint=tint)
        box(m, "steel", (-.07, -.02, -.14), (.07, 0, .7), 0, tint=tint), box(m, "steel", (-.08, -reach * .78 - .1, -.36), (.08, -reach * .78 + .1, -.09), .02, tint="red")
        chain(m, (0, -reach * .78, -.36), (0, -reach * .78, -1.25), r=.009), tube(m, "steel", [(.06, -reach * .78, -.3), (.06, -reach * .78, -1.5)], .005, 4, tint="black")
        a = np.linspace(-1.5, 3.4, 9)
        tube(m, "steel", np.stack([0 * a, -reach * .78 + .05 * np.cos(a), -1.36 + .05 * np.sin(a)], -1), .012, 5, tint="charcoal")
