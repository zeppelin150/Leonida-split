"""The two towers of St. Saul's, and the square posts, scallops and louvres that all of the church wears."""

from parts import roofs_more, walls, wear
from shop.solids import beam, box, floor, panel, plate, sweep

from .lm_churches import Folded, cross

WHITE, OXBLOOD, SHADE = "#f3f1ea", "#6e2f2a", "#dedbd0"


def post(m, x, y, z0, z1, w=.5, cap=.13):
    """A square post with a wide flat cap in two steps, as high as anybody cared to carry it."""
    h, t = w / 2, cap * .6
    box(m, "smooth", (x - h, y - h, z0), (x + h, y + h, z1 - 1.6 * t), bevel=.012, hide="b", tint=WHITE)
    for k, out in enumerate((.055, .12)):
        box(m, "smooth", (x - h - out, y - h - out, z1 - t * (1.6 - k * .6)), (x + h + out, y + h + out, z1 - t * (1 - k)), bevel=.01, tint=WHITE)


def scallops(m, x0, x1, z, each=.4, out=.08, high=.34):
    """A band under a parapet whose lower edge is cut into small folded arches. z is their feet."""
    n = max(1, round((x1 - x0) / each))
    w, line = (x1 - x0) / n, []
    for k in range(n):
        a = x0 + k * w
        line += [(a, 0), (a + .05, 0), (a + .05, high * .42), (a + w * .34, high * .62), (a + w / 2, high * .68), (a + w * .66, high * .62), (a + w - .05, high * .42), (a + w - .05, 0)]
    line += [(x1, 0), (x1, high), (x0, high)]
    plate(m, "smooth", [(x, z + h) for x, h in line], out, y=-out, back=False, tint=WHITE)
    box(m, "smooth", (x0, -out - .05, z + high), (x1, 0, z + high + .09), bevel=.008, hide="f", tint=WHITE)


def louvred(w, h, rise=None, pitch=.12, deep=.16):
    return Folded(w, h, rise, kind="slats", wall=("smooth", WHITE), shade=OXBLOOD, pitch=pitch, deep=deep)


def rail(m, x0, x1, z, high=.62, y=0., gap=.27):
    """Square balusters between two rails."""
    n = max(1, int((x1 - x0) / gap))
    for k in range(n):
        x = x0 + (k + .5) * (x1 - x0) / n
        box(m, "smooth", (x - .05, y - .05, z), (x + .05, y + .05, z + high), bevel=0, hide="tb", tint=WHITE)
    box(m, "smooth", (x0, y - .12, z + high), (x1, y + .12, z + high + .11), bevel=.01, tint=WHITE)
    box(m, "smooth", (x0, y - .1, z - .03), (x1, y + .1, z + .08), bevel=0, tint=WHITE)


def _sides(x, y, w):
    h = w / 2
    ring = [(x + h, y + h), (x - h, y + h), (x - h, y - h), (x + h, y - h)]
    return list(zip(ring, ring[1:] + ring[:1]))


def side(m, outline, things):
    walls.render(m, outline, [u.hole(x, z) for x, z, u in things], WHITE, "smooth", age=.12)
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m)


# the tall one -----------------------------------------------------------------------------------------------------------

def _posts(m, x, y, out, top, *size):
    """One at every corner of a tower."""
    for p, q in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        post(m, x + p * out, y + q * out, -.6, top, *size)


def corner_tower(m, x, y, w=4.2):
    """Five storeys: shutters, shutters, three louvres, a balcony with three pairs of little ones, the bells; then a balustrade and a small white spire."""
    three, top = (1.14, 2.1, 3.06), 15.
    for k, (a, b) in enumerate(_sides(x, y, w)):
        inside = k in (1, 2)
        with m.along(a, b):
            things = [] if inside else [(u, z, louvred(.66, h, 0.02)) for z, h in ((1.0, 2.1), (3.6, 1.8)) for u in three]
            things += [(u, 6.2, louvred(.66, 2.5)) for u in three] * (k != 2)
            things += [(u, 11.75, louvred(.95, 2.75)) for u in (1.38, 2.82)]
            side(m, [(0, -.6), (w, -.6), (w, top), (w / 2, top + .85), (0, top)], things)
            _tiers(m, w, inside)
    _posts(m, x, y, w / 2 - .24, 16.3, .62, .16)
    h = w / 2 - .3
    floor(m, "membrane", [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], top - .35, tint="#c9c9c4")
    for a, b in _sides(x, y, w - .6):                                      # the parapet from within
        with m.along(b, a):
            panel(m, "smooth", [(0, top - .35), (w - .6, top - .35), (w - .6, top), (w / 2 - .3, top + .85), (0, top)], tint=WHITE)
    with m.at(x, y, top - .35):
        _lantern(m)


def _tiers(m, w, inside):
    """The bands between the storeys, the balcony, and the folded line over the bells."""
    a, b = .5, w - .5
    for z in (() if inside else (.72, 3.3, 5.75)):
        box(m, "smooth", (a, -.07, z), (b, 0, z + .14), bevel=.008, hide="f", tint=WHITE)
    for z0, z1, out in ((8.95, 9.15, .1), (9.15, 9.4, .26)):
        box(m, "smooth", (a, -out, z0), (b, 0, z1), bevel=.01, hide="f", tint=WHITE)
    with m.at(0, -.26):                                                                  # the balcony, blind but for three pairs of small openings
        things = [(u + k, 9.85, louvred(.3, .72, pitch=.1, deep=.12)) for u in (1.2, 2.1, 3.0) for k in (-.2, .2)]
        side(m, [(a, 9.4), (b, 9.4), (b, 11.0), (a, 11.0)], things)
    m.quads("smooth", [[(a, 0, 9.4), (a, -.26, 9.4), (a, -.26, 11), (a, 0, 11)], [(b, -.26, 9.4), (b, 0, 9.4), (b, 0, 11), (b, -.26, 11)]], tint=WHITE)
    scallops(m, a, b, 10.62, .32, .34, .28)
    box(m, "smooth", (a, -.4, 11.0), (b, 0, 11.12), bevel=.01, hide="f", tint=WHITE)
    mid, line = w / 2, [(.56, 14.25), (1.38, 14.95), (2.1, 14.35), (2.82, 14.95), (3.64, 14.25)]
    sweep(m, "smooth", [(-.05, -.01), (.06, -.01), (.06, .1), (-.05, .1)], [(x, 0, z) for x, z in line], up=(0, -1, 0), caps="all", limit=10, tint=WHITE)
    for p, q in (((0, 15.0), (mid, 15.87)), ((mid, 15.87), (w, 15.0))):
        beam(m, "smooth", (p[0], .13, p[1]), (q[0], .13, q[1]), .52, .13, up=(0, 0, 1), bevel=.01, tint=WHITE)
    wear.stain(m, "drip", .9, 9.4, .3, 1., .4, y=-.01), wear.stain(m, "drip", 3.3, 5.75, .25, .9, .4, y=-.01)


def _lantern(m, w=2.5, high=2.0):
    for a, b in _sides(0, 0, w):
        with m.along(a, b):
            side(m, [(0, 0), (w, 0), (w, high), (0, high)], [(x, .75, louvred(.36, .85, pitch=.11, deep=.1)) for x in (.7, 1.25, 1.8)])
            scallops(m, .1, w - .1, high - .34, .29, .07, .22)
            rail(m, .2, w - .2, high + .06, .34, -.02, .2)
    for p in (-1, 1):
        for q in (-1, 1):
            post(m, p * (w / 2 - .05), q * (w / 2 - .05), 0, high + .72, .34, .1)
    with m.at(0, 0, high):
        roofs_more.spire(m, 1.16, 3.1, 4, "seam", "#eceae2", trim=WHITE, over=.04, knob=None, plain=True)
    with m.at(0, 0, high + 3.0):
        roofs_more.finial(m, 0, "ball", size=.8, tint="#e9e7df")
        cross(m, 1.5, .09, .62, .68, "smooth", "#f0eee6", flare=.02)


# the short one ------------------------------------------------------------------------------------------------------------

def small_tower(m, x, y, w=3.5, top=10.):
    """Its brother, who stopped growing: three storeys and a balustrade between four posts."""
    three = (.98, 1.75, 2.52)
    for k, (a, b) in enumerate(_sides(x, y, w)):
        with m.along(a, b):
            things = [] if k == 3 else [(u, 1.1, louvred(.56, 2.1, .02)) for u in three]
            things += [(u, 4.5, louvred(.56, 2.5)) for u in three] * (k < 2)
            things += [(u + d, 8.0, louvred(.3, .78, pitch=.1, deep=.12)) for u in three for d in (-.17, .17)]
            side(m, [(0, -.6), (w, -.6), (w, top - .35), (0, top - .35)], things)
            for z in (.8, 4.05, 7.55):
                box(m, "smooth", (.4, -.07, z), (w - .4, 0, z + .14), bevel=.008, hide="f", tint=WHITE)
            scallops(m, .45, w - .45, 9.15, .33)
            rail(m, .5, w - .5, top - .33, .58, .1, .24)
            wear.stain(m, "drip", .8, 7.5, .25, 1., .4, y=-.01)
    _posts(m, x, y, w / 2 - .2, 11.1, .54, .15)
    h = w / 2
    floor(m, "membrane", [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)], top - .35, tint="#c9c9c4")
