"""The blank walls of Casino Monte Sol, for its back and its sides."""
from parts import arcades
from parts.walls import render, slab
from parts.wear import band
from shop.solids import box, panel

from .resort_casino_plan import CROWN, GROUND, SAND, TRIM, WET


def wall(m, long, holes=(), top=None, x0=0.):
    """A blank stretch in its own frame: pale sand, and below it the sand that the sea has wetted."""
    top = top or CROWN
    render(m, slab(long - x0, top - 1.35, 1.35) + (x0, 0), holes, tint=SAND, age=.12, cut=1.6)
    panel(m, "coral", slab(long - x0, 1.52, -.15) + (x0, 0), [h for h in holes if h[1] < 1.3], y=-.05, cut=1.6, tint=WET)
    for a, b in arcades.between(long, sorted((h[0], h[2]) for h in holes if h[1] < 1.3)):
        a = max(a, x0)
        if b - a > .1:
            box(m, "smooth", (a, -.12, 1.33), (b, .0, 1.5), bevel=.03, hide="f", cut=3., tint=TRIM)
    band(m, "splash", x0, long, GROUND, .8, .7, y=-.053, holes=holes)
