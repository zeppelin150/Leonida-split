"""The main house of Force Majeure: glass from knee to ceiling along the saloon, a glass wall aft with its door slid open, and forward the owner's own windows, which stay dark."""
import numpy as np

from parts import marine
from shop.outline import grow, wound
from shop.solids import box

from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_mega_saloon as saloon
from .yachts_mega_plan import AFT, CEIL, CREAM, DECK, DIM, F, HOUSE, MAIN, NAVY, WALL, WHITE

HIGH = 4.29                                                      # the head of the glass wall aft


def house(m):
    MAIN.skin(m, WHITE)
    MAIN.lining(m, CREAM, low=[(AFT, DECK), (WALL + .1, DECK), (WALL + .12, CEIL), (99., CEIL)], top=[(AFT, CEIL + .03), (99., CEIL + .03)])
    MAIN.reveals(m, CREAM)
    MAIN.panes(m, outer=DIM, joints=[((y, 2.74), (y - .2, 4.24)) for y in (-11.7, -9.9, -5.05, -3.1)])
    inside.end_wall(m, MAIN, AFT, (-2.95, DECK - .002, 2.95, HIGH), DECK - .008, 4.46, WHITE, .1)
    for s in (-1, 1):                                            # closes the corner between that wall and the skin
        q = [(s * (HOUSE.half(AFT, z) + off), AFT - .002, z) for z, off in ((DECK, -.03), (DECK, .001), (3.3, .001), (4.46, .001), (4.46, -.03), (3.3, -.03))]
        m.quads("gelcoat", [[q[k] for k in face][::s] for face in ((0, 1, 2, 5), (5, 2, 3, 4))], tint=WHITE)
    with m.at(0, AFT + .01, 0):
        inside.slider(m, -2.95, 2.95, F - .002, HIGH, (-.62, .62), posts=(-1.8, 1.8), tint="#2a2724", pull="gold", outer=DIM)
        box(m, "gelcoat", (-3.3, -.17, HIGH + .01), (3.3, -.012, HIGH + .15), .03, hide="f", tint=NAVY)
    owner(m)
    form.streaks(m, HOUSE, [(y, 2.7, .2, .4) for y in (-8.2, -7.1, -1.2)], .18)
    for s in (-1, 1):
        form.handrail(m, [(s * (HOUSE.half(y, 2.66) + .08), y, 2.66) for y in np.linspace(-13.4, -1.2, 8)], .018, 1.9, off=(-s * .08, 0, 0))
    saloon.saloon(m)


def owner(m):
    """The owner's windows over the pool and beside it, shut and dark."""
    z0, z1 = 3.45, 4.24
    cuts = np.linspace(.3, 5.5, 4)
    with form.lamps_on(m, .8):
        form.glaze(m, HOUSE, [[(u + .05, z0), (v - .05, z0), (v - .25, z1), (u - .15, z1)] for u, v in zip(cuts, cuts[1:])], room="club", tone=.72, corner=.06, wide=.03, proud=.016, cut=.35)
    wide = lambda a, b: [(a, 3.62), (b, 3.62), (b * .93, 4.28), (a * .93, 4.28)]
    form.glaze(m, HOUSE, [wide(a, a + 1.75) for a in (-4.5, -2.7, -.875, .95, 2.75)], front=True, room="suite", tone=.6, corner=.08, wide=.035, proud=.016, cut=.35)


def brow(m, outline, z, drop=.17):
    """The lip under the rim of a deck that hides its lamps and makes its edge look as deep as those of real yachts."""
    q = grow(wound(outline), -.01)
    marine.trim(m, "gelcoat", [(-.5, .004), (-.17, -drop), (-.07, -drop), (0, -drop * .55), (.006, .03)], np.insert(q, 2, z, 1), closed=True, solid=False, tint=WHITE)
