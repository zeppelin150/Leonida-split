"""The flybridge of the 56 ft hybrid: a second helm, a sofa with a table, a bar, two sunbeds, and over it a black hard top of solar panels on two white arches and two posts of steel. One
comes up by the stair in the cockpit."""
import numpy as np

from parts import helms_more, marine, marine_more, resort
from shop.solids import beam, box, lathe, rod

from . import hybrids_house as house
from . import yachts_form as form
from . import yachts_inside as inside
from .hybrids_plan import INK, WHITE
from .hybrids_saloon import mug

HALF, FRONT = 2.02, .38                          # half the deck's width inside its rails, and how far forward it goes
SHADE = (1.78, -4.35, .32, 5.79)                 # the hard top: half its width, from, to, its underside


def upper(m, p):
    _stair(m, p), _deck(m, p), _coaming(m, p), _rails(m, p), _seats(m, p), _top(m, p)
    helms_more.station(m, 2, .55, -.78, p.fly, -.8, .86, deep=.78, name="Flybridge helm", engines=2, what=(("chart", 16), ("radar", 16)), without=("autopilot",), places=2, wide=.56)


def _stair(m, p):
    """Ten risers from the cockpit: open treads of teak between two white cheeks, a handrail to port. The treads reach under one another, so that the collision finds them all."""
    (x0, _), _, (x1, y1), _ = p.well
    x, n, run = (x0 + x1) / 2, 10, p.run
    rise, w = (p.fly - p.sole) / n, (x1 - x0) / 2 - .09
    for k in range(1, n):
        y, z = y1 - run + (k - 1) * run / (n - 1), p.sole + k * rise
        box(m, "teak", (x - w, y - .015, z - .035), (x + w, y + .275, z), .004)
    for s in (-1, 1):
        beam(m, "gelcoat", (x + s * (w + .025), y1 - run - .02, p.sole + .06), (x + s * (w + .025), y1 - .06, p.fly - .16), .045, .2, bevel=.01, end="flat", tint=WHITE)
    form.banister(m, (x, y1 - run + .1, p.sole + .1), (x, y1 - .1, p.fly - .05), -w - .05)


def _deck(m, p):
    """Teak as far as the roof under it is flat, its after corners cut like those of the roof."""
    half, aft = p.roof[0] - .25, p.roof[1] + .25
    row = form.nose(half, HALF - .1, aft, FRONT, 1.1)[1:-1]
    inside.level(m, "teak", np.array([(half - .16, aft), (half, aft + .16), *row, (-half, aft + .16), (.16 - half, aft)]), p.fly + .002, [form.wound(p.well)])


def _coaming(m, p):
    """A low white wall round the front and both sides, and a dark glass on it against the wind."""
    row = form.nose(HALF + .06, HALF - .02, -3.5, FRONT + .08, 1.15, 8, 12)
    far = np.linspace(0, 1, len(row))
    edge = np.minimum(far, 1 - far)
    tops = p.fly + .18 + .34 * np.clip(edge / .12, 0, 1) ** .8
    head = form.parapet(m, row, p.fly - .08, tops, .07, .05, WHITE)
    cut = (edge > .17)
    form.screen(m, head[cut], .36, .35)


def _rails(m, p):
    w, a = HALF + .04, -6.8
    marine.railing(m, [(-w, -3.3, p.fly), (-w, a, p.fly), (w, a, p.fly), (w, -3.3, p.fly)], .86, 2, 1.2, .015)
    (x0, y0), _, (x1, y1), _ = p.well
    marine.railing(m, [(x0 - .03, y1 - .05, p.fly), (x0 - .03, y0 - .04, p.fly), (x1 + .03, y0 - .04, p.fly), (x1 + .03, y1 - .05, p.fly)], .86, 1, .9, .014)


def _seats(m, p):
    z = p.fly
    form.settee(m, (-1.32, -2.9), (-1.32, -.62), z, .62, p.pad, WHITE, .3, .42, .76, ((.3, p.accent), (1.9, p.second)))
    form.settee(m, (-.3, -2.92), (-1.9, -2.92), z, .6, p.pad, WHITE, .3, .42, .8, ((.3, p.second),))
    with m.at(-.86, -1.85, z):
        marine.slab(m, "teak", marine.soft_corners(np.array([(-.32, -.6), (.32, -.6), (.32, .6), (-.32, .6)]), .08, 3), .62, .035, .01)
        lathe(m, "chrome", [(.16, 0), (.16, .012), (.045, .03), (.04, .56), (.09, .585)], seg=18, tint="silver"), mug(m, .05, .2, .62, p.second), mug(m, -.1, -.25, .62, p.accent)
    with m.along((1.9, -2.55), (1.9, -3.75), z):          # a bar with a sink, a grill under its lid, a small refrigerator
        box(m, "gelcoat", (0, -.5, 0), (1.2, 0, .86), .02, hide="b", tint=WHITE), box(m, "gloss", (-.01, -.52, .86), (1.21, .01, .89), .005, tint="#d9d4c8")
        box(m, "steel", (.1, -.46, .89), (.62, -.08, .98), .02, hide="b", tint="#a9adad"), rod(m, "chrome", (.2, -.49, .95), (.52, -.49, .95), .009, 8, tint="silver")
        box(m, "steel", (.66, -.515, .1), (1.14, -.5, .8), .004, hide="f", tint="#a9adad"), box(m, "gloss", (.08, -.515, .1), (.6, -.5, .8), .004, hide="f", tint=p.oak)
        resort.fruit_bowl(m, .92, -.25, .89, "lemon", 6, .12)
    for x in (-1.42, -.55):
        with m.at(x, -5.3, z):
            box(m, "gelcoat", (-.33, -.95, .06), (.33, .95, .2), .03, tint=WHITE), marine_more.pad(m, None, .3, .1, p.pad, .5, p.accent, .64, 1.86)
            with m.at(0, .72, .33, tip=16):
                box(m, "canvas", (-.26, -.15, -.02), (.26, .15, .07), .035, tint=p.accent)


def _top(m, p):
    """The hard top. Its arches rake aft, so that one sees them from far away; dome and radar stand on its after end."""
    w, y0, y1, z = SHADE
    line = marine.soft_corners(np.array([(w - .1, y0), (w, y0 + .2), (w, -.5), (w - .35, y1), (.35 - w, y1), (-w, -.5), (-w, y0 + .2), (.1 - w, y0)]), .25, 3)
    house.lid(m, line, z, ((.06, 0), (0, .02), (0, .06), (.04, .09), (.2, .12)), INK, stuff="satin")
    form.soffit(m, .3 - w, y0 + .3, w - .3, y1 - .4, z + .003, [(-.7, -1.3, 1), (.7, -2.8, 1), (.7, -1.3, 0), (-.7, -2.8, 0)], 8, "#efece4")
    m.rig(lights=[dict(what="deck", at=q, tint="#fff1d6") for q in ((-.7, -1.3, z - .05), (.7, -2.8, z - .05))])
    for k in range(3):
        for x in (-.84, .84):
            house.panel(m, x, -3.55 + 1.06 * k, z + .125, 1.6, 1.02)
    house.panel(m, 0, -.35, z + .125, 1.7, .9)
    foot = p.fly + .3
    form.wing(m, HALF + .0, [(-3.0, foot), (-1.9, foot), (-3.35, z + .03), (-4.05, z + .03)], .085, WHITE)
    for s in (-1, 1):
        rod(m, "chrome", (s * 1.62, -.35, p.fly + .4), (s * 1.62, -.45, z + .02), .026, 14, tint="silver")
        with m.at(s * (HALF + .0), 0, 0):
            q = np.array([(0, -2.72, foot + .28), (0, -2.25, foot + .28), (0, -3.3, z - .2), (0, -3.72, z - .2)])
            for o, way in ((.046, 1), (-.046, -1)):
                m.quads("smoked", [(q + (o, 0, 0))[::way]], tint=form.GLASS)
    house.mast(m, *p.mast)
