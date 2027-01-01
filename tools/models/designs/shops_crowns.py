"""What stands over the eaves of each shop: its gable or its parapet, its roof, and what people have put up there since."""
import math

import numpy as np

from parts import rooftop, roofs, roofs_more, walls
from parts.arcades import balusters
from parts.fittings import bulkhead
from parts.mouldings import blocks, cornice, moulding
from parts.roofs import weathered
from parts.tops import ball, curled, gablewall, hip, saddle, scrolled, slope, steps, under_eaves, vase
from parts.wear import stain
from shop import letters as writing
from shop.outline import circle, lines, span
from shop.solids import beam, box, plate, rod, sweep

from .shops_life import sundays
from .shops_openings import Slatted, jalousie
from .shops_shell import BACK, EAVE, FRONT, HALF
from .shops_signs import flower, letters, onwall, words

LENGTH = FRONT - BACK
PALE = dict(pitch=.31, row=6.3)          # tiles for a roof that many copies have


def slates(m, flat, tint=None, age=.4, step=.58):
    """Shingle for a wide roof: only every fourth course of the picture is laid as one that stands off the one below. 500 triangles for a slope ten metres wide,
    roofs.shingle has 1,900."""
    (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
    slide, faces, lips, tones = (m.rnd(0, 5), .125 * round(m.rnd(0, 15))), [], [], []
    for low in np.arange(y0, y1 - .02, step):
        top = min(low + step, y1)
        (a, b), (c, d) = (span(flat, y) or (0, 0) for y in (low + 1e-4, top - 1e-4))
        cuts = lines(0, 1, max(.02, 1.6 / max(b - a, .1)))
        for s, t in zip(cuts, cuts[1:]):
            p = [a + (b - a) * s, a + (b - a) * t, c + (d - c) * t, c + (d - c) * s]
            faces.append([(p[0], low, .016), (p[1], low, .016), (p[2], top, .001), (p[3], top, .001)])
            lips.append([(p[0], low, 0), (p[1], low, 0), (p[1], low, .016), (p[0], low, .016)])
            tones.append(weathered(m, tint, .02 + .03 * age))
    faces, lips, tone = np.array(faces), np.array(lips), np.repeat(np.array(tones), 4, 0)
    m.quads("asphalt", faces, faces[..., :2] * (1, .125 / .145) + slide, tint=tone)
    m.quads("asphalt", lips, lips[..., ::2], tint=tone * .75)


roofs.COVERS.update(wideslate=slates)
roofs.CAPS.update(wideslate="asphalt")


def middle(m, y=FRONT):
    """The street's frame with x = 0 in the middle of the house."""
    return m.along((0, y), (-HALF, y))


# gables ---------------------------------------------------------------------------------------------------------------

def scroll_gable(m, look, top=9.75, year="1874"):
    """What a merchant put up when the Dutch traded here: a scrolled gable with the year, a loft hole for the hoist, urns and a ball, and a tiled roof behind."""
    with middle(m):
        gablewall(m, scrolled(HALF, EAVE, top), EAVE, look.body, look.trim, age=look.age, things=[(0, 7.62, Slatted(.85, 1.05, look.shut, pitch=.075))])
        moulding(m, (-5, 5), "string", EAVE - .1, .2, .07, tint=look.trim, joint=0, steps=1)
        onwall(m, [(look.ink, words(year, "roman", .34, 0, 9.12))], .95)
        for s in (-1, 1):
            vase(m, s * 4.79, .15, 7.6, .72, look.trim)
        ball(m, 0, .15, top + .04, .15, look.trim)
    planes = saddle(m, 2 * HALF, BACK, FRONT - .3, EAVE, look.peak, roofs.Style("paletile", look.roof, look.trim, look.sky, open_=False, age=.5, how=PALE), .4, .3)
    rooftop.spread(m, planes[1], "paletile", look.onroof)


def stepped_gable(m, look, top=9.6, year="1891"):
    """A gable in steps before a white roof of limestone slabs, which catches the rain that the house drinks."""
    with middle(m):
        gablewall(m, steps(HALF, EAVE, top, 4, .42), EAVE, look.body, look.trim, age=look.age, wide=.16, things=[(0, 7.75, Slatted(.9, .9, look.shut, pitch=.075))])
        moulding(m, (-5, 5), "string", EAVE - .1, .2, .07, tint=look.trim, joint=0, steps=1)
        onwall(m, [(look.ink, words(year, "slab", .26, 0, 9.05))], .95)
        ball(m, 0, .15, top + .05, .13, look.trim)
    planes = saddle(m, 2 * HALF, BACK, FRONT - .3, EAVE, look.peak, roofs.Style("stepped", look.roof, look.trim, look.trim, open_=False, age=look.age), .16, .12)
    rooftop.spread(m, planes[1], "stepped", look.onroof)


def boarded_gable(m, look, over=.55, out=.62):
    """A wide gable of boards with deep eaves, the way boat sheds are roofed, over a house of stone."""
    with middle(m, FRONT - .02):
        walls.planks(m, [(-HALF, EAVE), (HALF, EAVE), (0, EAVE + look.peak)], [(-.55, 7.75, .55, 8.45)], look.boards, .36, batten=.05, age=look.age, cut=2.)
        with m.at(0, 0, 7.75):
            Slatted(1.1, .7, look.trim, pitch=.07, deep=.03).draw(m)
            for a, b in (((-.58, .735), (.58, .735)), ((-.58, -.035), (.58, -.035)), ((-.58, 0), (-.58, .7)), ((.58, 0), (.58, .7))):
                beam(m, "gloss", (a[0], -.026, a[1]), (b[0], -.026, b[1]), .09, .056, up=(0, -1, 0), bevel=0, tint=look.trim)
        beam(m, "gloss", (-HALF - .1, -.03, EAVE + .02), (HALF + .1, -.03, EAVE + .02), .2, .05, up=(0, -1, 0), bevel=.006, tint=look.trim)
        m.quads("gloss", [[(-HALF, 0, EAVE - .07), (-HALF, .11, EAVE - .07), (HALF, .11, EAVE - .07), (HALF, 0, EAVE - .07)]], tint=look.trim)          # and from under it back to the gallery's beam
        for s in (-1, 1):          # a board under the roof, where the ends of the others would show
            beam(m, "gloss", (s * HALF, -.032, EAVE - .02), (0, -.032, EAVE + look.peak - .02), .17, .05, up=(0, -1, 0), bevel=.006, cut=3., tint=look.trim)
    style = roofs.Style("crimp", look.roof, look.trim, look.sky, age=look.age)
    planes = saddle(m, 2 * HALF, BACK, FRONT + out, EAVE, look.peak, style, over, .3, whole=True)
    k = look.peak / HALF
    for s in (-1, 1):
        for x in (1.7, 3.3, HALF - .05):          # the timbers that carry the eaves out over the street
            z = EAVE + look.peak - k * x - .12
            beam(m, "gloss", (s * x, FRONT - .05, z), (s * x, FRONT + out - .05, z), .1, .14, bevel=.008, tint=look.trim)
            beam(m, "gloss", (s * x, FRONT, z - .55), (s * x, FRONT + out - .16, z - .06), .08, .08, bevel=.006, tint=look.trim)
    rooftop.spread(m, planes[1], "crimp", look.onroof)


# hips ------------------------------------------------------------------------------------------------------------------

def hipped(m, look, rise=1.9, over=.42, finish="crimp", y1=None, dormers=(), **how):
    """Four slopes over the walls, or over the gallery too where its posts carry them."""
    style = roofs.Style(finish, look.roof, look.trim, look.sky, open_=False, age=look.age, how=how)
    y1 = FRONT if y1 is None else y1
    planes = hip(m, 2 * HALF, BACK, y1, EAVE, rise, style, over)
    under_eaves(m, planes if finish == "crimp" else (), rise / HALF, over, look.sky)
    for x, y, turn, unit in dormers:
        with m.at(x, y, roofs.slope_at(y if turn else x, 2 * HALF, EAVE, rise), turn=turn):
            unit(m)
    rooftop.spread(m, max(planes, key=lambda q: q[0][0]), "shingle" if finish == "wideslate" else finish, look.onroof)
    return planes


def bullnose(m, look, rise=1.75, **how):
    """Two tiers of tin: a curled roof over the gallery and a hip over the rooms behind it."""
    curled(m, 2 * HALF + .3, look.back, FRONT + .24, 7.02, 6.62, look.roof, look.trim, 6.7, HALF - .05)
    hipped(m, look, rise, .34, y1=look.back, **how)


def notched(m, look, x=3.75, y=5.75, r=1.74, rise=1.9, over=.12):
    """Four slopes that leave room on their corner for a tower of its own."""
    e, f, b, k = HALF + over, FRONT + over, BACK - over, rise / HALF
    style = roofs.Style("wideslate", look.roof, look.trim, look.trim, open_=False, age=look.age)
    low, top = EAVE + style.thick - over * k, EAVE + style.thick + rise
    near, far = f - e, b + e          # where the ridge ends in front and behind
    xc, yc = x - r * .3, y - r * .3
    planes = [[(xc, f, low), (-e, f, low), (0, near, top), (xc, f - (e - xc), low + k * (e - xc))],
              [(e, b, low), (e, yc, low), (e - (f - yc), yc, low + k * (f - yc)), (0, near, top), (0, far, top)],
              [(-e, f, low), (-e, b, low), (0, far, top), (0, near, top)], [(-e, b, low), (e, b, low), (0, far, top)]]
    for q in planes:
        slope(m, style, q, over)
    for a, c, one, two in (((-e, f, low), (0, near, top), 0, 2), ((-e, b, low), (0, far, top), 2, 3), ((e, b, low), (0, far, top), 3, 1), ((0, near, top), (0, far, top), 1, 2),
                           (planes[0][3], (0, near, top), 1, 0)):          # the last one comes up from behind the tower
        roofs.cap(m, "shingle", a, c, roofs.normal(planes[one]), roofs.normal(planes[two]), look.roof, level=a[2] < c[2])
    rooftop.spread(m, planes[1], "shingle", look.onroof)


# parapets --------------------------------------------------------------------------------------------------------------

def clock(m, x, z, r=.5, y=0., tint="white", hands="navy"):
    """A public clock: an enamel face under a brass ring. It stopped in the last storm. 260 triangles."""
    disc = circle(r, 24, x, z)
    plate(m, "gloss", disc, .05, y=y - .05, back=False, tint=tint)
    marks = [[np.array([(-.018, .8 * r), (.018, .8 * r), (.018, .93 * r), (-.018, .93 * r)]) @ _turn(a) + (x, z)] for a in np.arange(0, 360, 30)]
    arms = [[np.array([(-.022, -.1 * r), (.022, -.1 * r), (.008, h * r), (-.008, h * r)]) @ _turn(a) + (x, z)] for a, h in ((-68, .52), (-132, .78))]
    writing.flat(m, "gloss", [(hands, marks + arms)], y - .054)
    line = [(q[0], y - .04, q[1]) for q in circle(r + .02, 24, x, z)]
    sweep(m, "brass", [(-.03, -.04), (.05, -.04), (.05, .02), (.01, .05), (-.03, .03)], line, up=(0, -1, 0), closed=True, limit=50, tint="gold")


def _turn(a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([(c, s), (-s, c)])


def attic(m, look, year="1911"):
    """A flat roof behind a parapet with a cornice, urns along the front, and in the middle a raised panel with a clock: nothing is to look like a shop here."""
    with m.at(0, (FRONT + BACK) / 2, turn=180):          # its one spout is to come out at the back, not through the cornice
        corners = roofs_more.terrace(m, 2 * HALF, LENGTH, EAVE, .78, look.body, look.trim, scuppers=1, puddles=1, age=look.age)
    ring = [(HALF, FRONT), (-HALF, FRONT), (-HALF, BACK), (HALF, BACK)]
    cornice(m, [ring[3], ring[0], ring[1], ring[2]], EAVE - .2, .34, .26, None, tint=look.trim, age=look.age, steps=1)
    with middle(m):
        xs = np.arange(-4.92, 4.9, .24)          # the blocks under it, on the side that pays for them
        blocks(m, "stone", [(x, -.1, EAVE - .19) for x in xs], [(x + .13, .01, EAVE - .035) for x in xs], "lrkb", look.trim)
        box(m, "stucco", (-1.5, -.012, EAVE + .7), (1.5, .33, 9.06), bevel=.015, cut=.8, hide="b", tint=look.body)
        moulding(m, [(-1.5, .34), (-1.5, 0), (1.5, 0), (1.5, .34)], "cornice", 9.0, .2, .14, True, tint=look.trim, joint=0, steps=1)
        m.quads("stone", [[(-1.56, -.06, 9.196), (1.56, -.06, 9.196), (1.56, .4, 9.196), (-1.56, .4, 9.196)]], tint=look.trim)
        clock(m, 0, 8.42, .46, tint="white", hands=look.ink)
        onwall(m, [(look.ink, words(year[:2], "roman", .26, -1.08, 8.42) + words(year[2:], "roman", .26, 1.08, 8.42))], .96)
        for s in (-1, 1):
            for px, h in ((4.82, .8), (1.9, .62)):
                vase(m, s * px, .16, EAVE + .8, h, look.trim)
        ball(m, 0, .17, 9.2, .14, look.trim)
    with m.at(0, (FRONT + BACK) / 2):
        rooftop.spread(m, corners[2:] + corners[:2], "tar", look.onroof)


def balustraded(m, look, rise=1.15, name="LINO Y JAZMÍN", half=2.05):
    """A balustrade with balls along the street and, set back behind it, a low tiled roof. In its middle stands a stone with the name."""
    with middle(m):
        moulding(m, [(-5, .6), (-5, 0), (5, 0), (5, .6)], "cornice", EAVE - .16, .26, .2, tint=look.trim, joint=0, steps=1)
        box(m, "stucco", (-HALF, 0, EAVE), (HALF, .36, EAVE + .2), bevel=.01, cut=1., hide="b", tint=look.body)
        box(m, "seam", (.02 - HALF, .35, EAVE - .1), (HALF - .02, .86, EAVE + .02), bevel=0, cut=2.5, hide="b", tint="silver")          # the gutter behind it
        m.quads("stone", [[(s * 4.996, y, z) for y, z in ((.35, EAVE - .1), (.6, EAVE - .1), (.6, EAVE + .092), (.35, EAVE + .092))][::-s] for s in (-1, 1)], tint=look.trim)          # the cornice, seen over that
    for s in (-1, 1):
        balusters(m, [(x, FRONT - .18) for x in sorted((s * half, s * (HALF - .18)), reverse=True)], EAVE + .2, .8, .31, 9., look.trim)
        for x in (half, HALF - .18):
            ball(m, s * x, FRONT - .18, EAVE + 1.05, .17, look.trim)
    with middle(m, FRONT - .07):
        namestone(m, look, name, EAVE + .2, half - .1)
    style = roofs.Style("paletile", look.roof, look.trim, look.sky, open_=False, age=look.age, how=dict(PALE, pitch=.54))          # nobody sees it from the street
    planes = hip(m, 2 * HALF, BACK, FRONT - .9, EAVE, rise, style, .4)
    rooftop.spread(m, max(planes, key=lambda q: q[0][0]), "paletile", look.onroof)


def namestone(m, look, name, z, half, foot=.76, rise=.5):
    """A solid piece in a balustrade with a round head: the name in letters that stand clear of it, where the sun finds them, and the flower of the house."""
    r = (half ** 2 + rise ** 2) / (2 * rise)
    head = lambda half, lift, n: [(x, z + foot + rise + lift - r + math.sqrt(r * r - x * x)) for x in np.linspace(-half, half, n)]
    gablewall(m, np.array(head(half, 0, 15)), z, look.trim, look.trim, .22, wide=.12, age=look.age)
    line = [(-half + .17, z + .1), (half - .17, z + .1), *head(half - .17, -.17, 9)[::-1]]
    sweep(m, "gloss", [(.03, 0), (.03, .014), (0, .014), (0, 0)], [(x, 0, v) for x, v in line], up=(0, -1, 0), closed=True, ring_closed=False, tint=look.ink)
    letters(m, name, .3, 0, z + .4, "roman", look.ink, deep=.05, off=.02, run=.1, fine=.06)
    plate(m, "paint", circle(.17, 18, 0, z + .83), .025, y=-.025, back=False, tint=look.shut)
    writing.flat(m, "gloss", flower(0, z + .83, .115), -.029)


def unfinished(m, look):
    """A parapet with one of its balls gone, and behind it a room of bare blocks that somebody began when the lottery paid, and roofed with what there was."""
    with m.at(0, (FRONT + BACK) / 2, turn=180):          # its spout behind: in front it would spit on the gallery
        roofs_more.terrace(m, 2 * HALF, LENGTH, EAVE, .7, look.body, look.trim, scuppers=1, puddles=2, age=.9)
    with middle(m):
        moulding(m, [(-5, .6), (-5, 0), (5, 0), (5, .6)], "string", EAVE - .12, .2, .08, tint=look.trim, joint=0, steps=1)
        for x in (-4.8, -1.6, 4.8):
            ball(m, x, .12, EAVE + .78, .19, look.trim)
        rod(m, "rust", (1.6, .12, EAVE + .7), (1.62, .1, EAVE + 1.05), .011, 5)          # what held the fourth
        stain(m, "rustrun", 1.6, EAVE + .72, .2, .8, .8, -.01)
    block_room(m, 1.1, -6.6, 4.5, -2.9), sundays(m)


def _starters(m, ring, cx, cy, top):
    """Rods that stand out of a room's corners for the floor that was to come."""
    for x, y in ring:
        sx, sy = np.sign(cx - x), np.sign(cy - y)
        for d in (-.05, .06):
            rod(m, "rust", (x + sx * .12 + d, y + sy * .1, top - .1), (x + sx * .12 + d * 1.6, y + sy * .12, top + m.rnd(.45, .7)), .008, 5)


def block_room(m, x0, y0, x1, y1, z=EAVE + .02, h=2.15):
    """Four walls of blocks without render, rods left standing for a floor that never came, a sheet of tin held down with more blocks."""
    ring = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    things = [[(1.1, .0, "door"), (2.5, .85, "window")], [], [(1.7, .9, "window")], [(1.9, .9, "window")]]
    for k, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        with m.along(a, b, z):
            put = [(x, v, jalousie(.9, 1., "dark") if kind == "window" else Slatted(.85, 1.95, "royal", leaves=1, pitch=.08)) for x, v, kind in things[k]]
            long = math.dist(a, b)
            walls.render(m, [(0, 0), (long, 0), (long, h), (0, h)], [u.hole(x, v) for x, v, u in put], "chalk", "block", .7)
            m.quads("block", [[(0, 0, h), (long, 0, h), (long - .6, .6, h), (.6, .6, h)], [(long - .6, .6, 0), (.6, .6, 0), (.6, .6, h), (long - .6, .6, h)]], tint="chalk")          # seen under the tin from higher roofs
            for x, v, u in put:
                with m.at(x, 0, v):
                    u.draw(m)
            if not k:
                bulkhead(m, 1.78, 0, 1.75, cage=False, age=.6)
    _starters(m, ring, (x0 + x1) / 2, (y0 + y1) / 2, z + h)
    with m.at((x0 + x1) / 2, (y0 + y1) / 2, z):
        roofs.shed(m, x1 - x0 - .5, y1 - y0, h + .02, h + .32, roofs.Style("corrugated", None, "grey", "grey", open_=False, thick=.03, age=.9, how=dict(pitch=.15, high=.014, mix=(("seam", "turquoise", .25), ("rust", None, .25)))), .25, .1)
        for bx, by in ((-1.1, .9), (.2, -1.), (1.1, .4)):
            box(m, "cinder", (bx - .2, by - .1, h + .2 - by * .08), (bx + .2, by + .1, h + .42 - by * .08), bevel=.006)


CROWNS = dict(bullnose=bullnose, scroll=scroll_gable, steps=stepped_gable, boards=boarded_gable, hip=hipped, notched=notched, attic=attic, balustrade=balustraded, unfinished=unfinished)


def crown(m, look):
    CROWNS[look.crown](m, look, **look.crownhow)

