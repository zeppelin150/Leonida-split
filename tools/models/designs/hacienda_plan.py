"""Hacienda Tapia's measurements and paints, and what its three files share: plastered walls, louvred windows, tiled eaves.

People stand and doors hang where kit_manor.py and kit_tapia.py put them, so floors and the hall's arches keep their places.
"""
import numpy as np

from parts import mouldings, roofs, walls
from parts.walls import reveals
from parts.windows import Window, shutter
from shop.solids import beam, panel, sweep

HALF, BACK, INNER, FACE, EDGE = 23., -20., 7., 15., 20.         # half the width; then along y: back wall, courtyard's edge, hall's front wall, front of the wings
DEEP, WALL, RISE, OVER = 9., 7.4, 2.6, .8                       # the three lower wings
WING, HIGH, HALL = 13., 11.4, .6                                # the tall wings, and the hall's floor
MID, SIDE = HALF - WING, HALF - DEEP                            # half the hall's width, and half the courtyard's
BAYS, SPAN, SPRING, CROWN = (-6.2, 0., 6.2), 3.6, 3.9, 5.7      # the hall's arches
COURT = .16                                                     # the courtyard's floor
PLASTER, PALE, EAVE, IRON, BLUE, GOLD, WOOD = "#ecc99a", "#d3c19c", "#4a3324", "#25262a", "#1b4893", "#d9ae58", "#5a3c27"

NEAR = roofs.Style("claytile", trim=EAVE, under="#6b4b34", open_=True, age=.4)                         # every tile of the eave is real
FAR = roofs.Style("claytile", trim=EAVE, under="#6b4b34", open_=True, age=.4, how=dict(real=False))    # for eaves high up


def outside(m, a, b, high, spots=(), tint=PLASTER, age=.3, holes=(), z=0.):
    """A plastered wall from a to b with things in it. spots are (along, up, thing); things know their own hole."""
    wide = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b):
        walls.render(m, walls.slab(wide, high - z, z), [u.hole(x, up) for x, up, u in spots] + list(holes), tint=tint, age=age, cut=1.)
        for x, up, u in spots:
            with m.at(x, 0, up):
                u.draw(m)


def dado(m, a, b, foot, high, holes=(), y=0., short=0., past=0.):
    """Blue and white tiles up to high, a darker row along the top, and a stone bead over them. short: how far before both ends the stone stops, where it would come
    out through the next wall. past: how far past both ends the tiles go, .012 where they meet others round a corner."""
    wide, gaps = float(np.hypot(b[0] - a[0], b[1] - a[1])), [(h[0] - .17, h[1], h[2] + .17, h[3] + .2) for h in holes]
    with m.along(a, b):
        for stuff, z0, z1 in (("azulejo", foot, high - .15), ("azulejoband", high - .15, high)):
            panel(m, stuff, [(-past, z0), (wide + past, z0), (wide + past, z1), (-past, z1)], gaps, y - .012, 1.2)
        for p, q in walls.free(short, wide - short, [(h[0], h[2]) for h in gaps]):
            mouldings.moulding(m, (p, q), "sill", high, .05, .045, tint=PALE, steps=1)
            mouldings.moulding(m, (p, q), "band", foot, .12, .03, tint=PALE, steps=1)


# windows ------------------------------------------------------------------------------------------------------

FRAME = [(.3, 0), (.3, .075), (.27, .1), (.235, .1), (.215, .075), (.195, .062), (.06, .052), (.045, .036), (-.002, .036), (-.002, -.02)]    # a window's stone frame: out from the opening, out of the wall


def framing(m, line, outline=FRAME, size=1., smooth=False, tint=PALE, cut=1.6):
    """A stone moulding round an opening. line goes up the right side and down the left as seen from outside, as (x, z)."""
    sweep(m, "stone", np.array(outline) * size, [(x, 0, z) for x, z in line], up=(0, -1, 0), smooth=smooth, limit=50, ring_closed=False, cut=cut, tint=tint, vary=.03)


class Louvred:
    """A tall window with two louvred leaves, in a stone frame under a cornice. plain is for the top row; open_ folds the leaves out of the way."""

    def __init__(self, w, h, plain=False, pitch=.08, open_=False):
        self.w, self.h, self.plain, self.pitch, self.open_ = w, h, plain, pitch, open_

    hole = Window.hole

    def draw(self, m):
        w, h = self.w, self.h
        (self.folded if self.open_ else self.shut)(m, w, h)
        size = .8 if self.plain else 1.
        framing(m, [(w / 2, 0), (w / 2, h), (-w / 2, h), (-w / 2, 0)], size=size)
        half, head = w / 2 + .3 * size, h + .3 * size
        mouldings.moulding(m, (-half - .04, half + .04), "sill", -.14, .14, .17, tint=PALE)
        mouldings.moulding(m, (-half, half), "cornice", head + (.02 if self.plain else .14), .2, .24, tint=PALE)
        if self.plain:
            return
        m.quads("stone", [[(-half, -.03, head), (half, -.03, head), (half, -.03, head + .14), (-half, -.03, head + .14)]], tint=PALE)
        for s in (-1, 1):
            mouldings.console(m, s * (half - .1), -.14, .13, .26, .13, tint=PALE)
            mouldings.console(m, s * (half + .07), head + .15, .13, .4, .18, tint=PALE)

    def shut(self, m, w, h):
        reveals(m, [(-w / 2, 0, w / 2, h)], .13, "stone", PALE)
        m.quads("paint", [[(-w / 2, .13, 0), (w / 2, .13, 0), (w / 2, .13, h), (-w / 2, .13, h)]], tint="#14110f")
        for s in (-1, 1):
            with m.at(s * w / 2, .1, .02, mirror=s > 0):
                shutter(m, w / 2 - .003, h - .035, WOOD, "louvre", pitch=self.pitch)

    def folded(self, m, w, h):
        """A lit room behind casements, the leaves swung back against the wall, no two as far."""
        Window(w, h, "casement", (1, 2 if self.plain else 3), trim=PALE, sash="#3b2a1f", case="none", deep=.16, room=m.pick(("lamp", "drapes", "gap", "glow")), age=0).draw(m)
        for s in (-1, 1):
            with m.at(s * (w / 2 - .01), -.06, .02, mirror=s > 0), m.at(turn=-m.rnd(96, 128)):
                shutter(m, w / 2 - .003, h - .035, WOOD, "louvre", both=True, pitch=self.pitch)


def railed(w=1.1, h=1.9):
    """A window of the lower wings: brown shutters folded back, and a rail of iron across its foot."""
    return Window(w, h, "casement", (1, 3), trim=PALE, sash="#3b2a1f", case="band", wide=.14, shutters="louvre", shade=WOOD, deep=.2, age=.3, extra=rail, pitch=.085)


def rail(m, u):
    """A shallow balcony of wrought iron."""
    half, out, top = u.w / 2 + .24, .3, .88
    ring = [(-half, -.02), (-half, -out), (half, -out), (half, -.02)]
    for z, w, t in ((-.06, .035, .03), (.1, .025, .012), (top, .045, .02)):
        for a, b in zip(ring, ring[1:]):
            beam(m, "iron", (*a, z), (*b, z), w, t, bevel=0, tint=IRON, vary=0)
    front = [(x, -out) for x in np.linspace(-half, half, 13)]
    for x, y in front + [(s * half, y) for s in (-1, 1) for y in (-.11, -.205)]:
        beam(m, "iron", (x, y, -.05), (x, y, top), .013, .013, up=(0, 1, 0), bevel=0, end="none", tint=IRON, vary=0)
    for x, y in front[1::2]:
        beam(m, "iron", (x, y, .44), (x, y, .52), .036, .036, up=(1, 1, 0), bevel=0, tint=IRON, vary=0)
    for s in (-1, 1):
        mouldings.console(m, s * half * .8, -.07, .03, .3, .26, stuff="iron", tint=IRON, plain=True)
