"""The saloon of a hybrid cruiser, all on one level: galley aft to port under the window to the cockpit, sofa and table, sideboard, the helm to starboard beside its door, the head of the
stair to the cabins. Drawn in the house's own frame, off metres to port of the boat's."""
import numpy as np

from parts import helms_more, marine, resort
from shop import letters
from shop.solids import box, lathe, rod, tube

from . import owned_rooms as own
from . import owned_things as made
from . import yachts_form as form
from . import yachts_inside as inside
from .hybrids_plan import INK, STEEL, WHITE, boards

STONE = "#e7e2d6"


def saloon(m, p):
    with m.at(p.off):
        _floor(m, p), _ceiling(m, p), _shelf(m, p), _galley(m, p), _lounge(m, p), _sideboard(m, p), _helm(m, p)


def _floor(m, p):
    w, (a, b) = p.wall + .03, p.stair
    boards(m, [(-w, p.aft + .04), (w, p.aft + .04), (w, p.land), (b, p.land), (b, p.top), (a, p.top), (a, p.land), (-w, p.land)], p.sole + .003, p.floor)
    box(m, "chrome", (a, p.top - .02, p.sole - .01), (b, p.top + .004, p.sole + .006), .002, tint=STEEL)


def _ceiling(m, p):
    """Smooth panels with pale wood between them, round lamps, a quiet line of light along both sides."""
    room, z = inside.House(p.house), p.ceil - .006
    y = np.linspace(p.aft + .5, p.edge + .1, 4 if p.fly else 3)
    spots = [(s * .62 * p.wall, v, s * (-1) ** k > 0) for k, v in enumerate(y) for s in (-1, 1)]
    inside.ceiling(m, np.maximum(room.inner(p.ceil - .02, -.03), (-9, p.aft + .03)), z, spots, [(.14, "led", "#ffdcae")], "#f6f3ea", "satin")
    m.rig(lights=[dict(what="cabin", at=(x, v, z - .05), tint="#ffe2b8") for x, v, on in spots if on])
    for v in (y[:-1] + y[1:]) / 2:
        box(m, "gloss", (-p.wall, v - .035, z - .012), (p.wall, v + .035, z + .004), 0, hide="t", tint=p.oak)


def _shelf(m, p):
    """What lies under the windscreen, over the cabins' stair, and the locker beside that."""
    z, (a, b) = p.sill - .035, p.stair
    q = inside.House(p.house).inner(z, -.04)
    q = q[q[:, 1] > p.land]
    w = p.wall + .03
    q = np.concatenate([[(w, p.land)], q, [(-w, p.land)]])
    inside.level(m, "hide", q, z, tint="#4a4d4c")
    box(m, "gloss", (a - .01, p.land - .025, z - .045), (b + .01, p.land + .01, z + .012), .004, tint=p.oak)
    y = p.top + .46
    box(m, "gloss", (-w, y, p.sole), (a - .002, p.land + .01, z + .004), .006, tint=p.oak)
    for k in range(2):
        u, v = p.sole + .08 + .42 * k, p.sole + .46 + .42 * k
        box(m, "gloss", (a - .004, y + .05, u), (a + .008, p.land - .05, v), .003, hide="l", tint=p.oak), rod(m, "chrome", (a + .012, y + .3, v - .05), (a + .012, p.land - .3, v - .05), .006, 6, tint="silver")
    x = (a - p.wall) / 2
    with m.at(x, y, 0):
        own.framed(m, 0, p.sole + .665, .34, .26, lambda m, w, h: _bill(m) if not p.fly else _motto(m), "gloss", INK, "#f4f1e8", .018)
    if p.fly:
        own.vase(m, x, y + .5, z, .34, .08, p.second)
    else:
        resort.fruit_bowl(m, x, y + .4, z, "lime", 7, .15)
    rod(m, "chrome", (b - .03, p.top + .03, p.sole), (b - .03, p.top + .03, p.sole + .85), .016, 10, tint="silver")
    tube(m, "chrome", [(b - .03, p.top + .03, p.sole + .85), (b - .03, p.edge - .04, p.sole + .85), (b - .03, p.edge - .04, p.sole)], .016, 10, tint="silver")


def _bill(m):
    """The power company's last letter to the man who wired half the islands."""
    for text, x, z, high, tint in (("LEONIDA POWER", -.02, .085, .016, "#2c5f8a"), ("FINAL BILL", 0, .045, .014, INK), ("$0.00", 0, -.015, .05, "#2f7d4f"), ("PAID BY THE SUN", 0, -.08, .012, INK)):
        letters.flat(m, "smooth", [(tint, letters.moved(letters.lay(text, "plain", high), x, z))], -.014)


def _motto(m):
    for text, z, high, tint in (("THIS BOAT IS A", .07, .016, INK), ("SAFE SPACE", .02, .036, "#35617a"), ("LIFE JACKETS ARE", -.04, .013, INK), ("UNDER THE SOFA", -.07, .013, INK)):
        letters.flat(m, "smooth", [(tint, letters.moved(letters.lay(text, "plain", high), 0, z))], -.014)


# the galley ---------------------------------------------------------------------------------------------------

def _galley(m, p):
    """A run of cupboards along the port side with sink, hob and oven, turning the corner under the window to the cockpit."""
    y0, long = p.aft + .1, 2.05 if p.fly else 1.72
    with m.along((-p.wall, y0), (-p.wall, y0 + long), p.sole):
        made.cupboards(m, 0, long, .58, tint=p.oak, knobs="chrome", panels=False, width=.5, drawers=(1,))
        hole = (long - .62, -.46, long - .2, -.14)
        made.top(m, 0, long, .61, .88, "marble", STONE, hole=hole), made.sink(m, hole, .915, tint=STEEL, stuff="steel", tap="chrome", tall=.26)
        x = .62
        box(m, "gloss", (x + .02, -.52, .913), (x + .5, -.14, .921), .003, hide="b", tint=INK)
        for u, v, r in ((.15, -.23, .07), (.37, -.23, .085), (.15, -.42, .085), (.37, -.42, .06)):
            lathe(m, "led", [(r, .0012), (r - .004, .0016)], x + u, v, .921, 20, tint="#4b2420")
        box(m, "gloss", (x, -.602, .2), (x + .5, -.58, .8), .004, hide="f", tint=INK), rod(m, "chrome", (x + .05, -.64, .72), (x + .45, -.64, .72), .009, 8, tint="silver")
        for u in (.05, .45):
            rod(m, "chrome", (x + u, -.64, .72), (x + u, -.6, .72), .006, 6, tint="silver")
        _coffee(m, .28, -.24, .915)
        for k, tint in enumerate((p.accent, p.second, WHITE)):
            lathe(m, "gloss", [(0, 0), (.045, 0), (.048, .02), (.048, .13 - .02 * k), (.04, .135 - .02 * k), (0, .14 - .02 * k)], long - .1, -.12 - .11 * k, .915, 16, tint=tint)
    w = p.galley[1] + .05 + p.wall - .58
    if w > .25:
        with m.along((p.galley[1] + .05, y0), (.58 - p.wall, y0), p.sole):
            made.cupboards(m, 0, w, .58, tint=p.oak, knobs="chrome", panels=False, width=.5), made.top(m, 0, w - .032, .61, .88, "marble", STONE)
    resort.fruit_bowl(m, p.galley[0] + .2, y0 + .2, p.sole + .915, "orange", 6, .12)


def _coffee(m, x, y, z):
    with m.at(x, y, z):
        box(m, "gloss", (-.12, -.16, 0), (.12, .16, .34), .02, hide="b", tint="#2a2d2f"), box(m, "satin", (-.1, -.17, .03), (.1, -.1, .22), .008, tint=INK)
        box(m, "chrome", (-.1, -.2, 0), (.1, -.15, .025), .004, tint=STEEL), rod(m, "chrome", (0, -.19, .2), (0, -.1, .2), .016, 10, tint="silver"), box(m, "led", (-.03, -.162, .27), (.03, -.16, .285), 0, tint="#9fe0c0")


def mug(m, x, y, z, tint):
    lathe(m, "gloss", [(0, 0), (.036, 0), (.041, .01), (.041, .09), (.036, .09), (.035, .02), (0, .018)], x, y, z, 16, tint=tint)
    tube(m, "gloss", [(x + .04, y, z + .075), (x + .068, y, z + .068), (x + .068, y, z + .032), (x + .04, y, z + .022)], .006, 6, tint=tint)


# the rest -----------------------------------------------------------------------------------------------------

def _lounge(m, p):
    """A sofa along the port side and its table on one polished foot."""
    a, b = (-1.92, p.top - .15) if p.fly else (-1.2, p.top + .26)
    x = -p.wall + .64
    form.settee(m, (x, a), (x, b), p.sole, .64, p.cloth, p.oak, .36, .44, .8, ((.3, p.accent), (b - a - .32, p.second)))
    long, y = (1.35, (a + b) / 2) if p.fly else (.78, a + .5)
    with m.at(x + .22 + .1 * bool(p.fly), y, p.sole):
        w = .31 if p.fly else .25
        top = marine.soft_corners(np.array([(-w, -long / 2), (w, -long / 2), (w, long / 2), (-w, long / 2)]), .07, 3)
        marine.slab(m, "gloss", top, .7, .035, .012, tint=p.oak)
        lathe(m, "chrome", [(.17, 0), (.17, .012), (.05, .03), (.04, .06), (.04, .62), (.1, .665)], seg=20, limit=40, tint="silver")
        mug(m, -.05, .22 * long, .7, p.accent)
        if p.fly:          # tissues, a second cup, and her notes, closed
            mug(m, .06, -.1 * long, .7, p.second), box(m, "gloss", (-.13, -.5, .7), (.1, -.27, .79), .008, hide="b", tint=p.second), box(m, "canvas", (-.05, -.4, .785), (.03, -.36, .85), .01, tint="white")
            box(m, "hide", (-.2, .02, .7), (-.02, .24, .715), .003, hide="b", tint="#7a3b2e")
        else:              # a pair of pliers he can't leave alone
            for s in (-1, 1):
                tube(m, "rubber", [(.06 + s * .012, -.28, .712), (.06 + s * .03, -.2, .712), (.06 + s * .006, -.12, .712)], .008, 6, tint="#d8432c")
            box(m, "steel", (.045, -.12, .702), (.075, -.05, .72), .004, tint=STEEL)


def _sideboard(m, p):
    """Along the starboard side: a refrigerator with a steel front, drawers, on the larger boat a second sofa. It stands clear of the pane behind which the doors slide."""
    x, y0 = p.wall - .14, p.aft + .2
    y1 = p.door[0] - .12 if not p.fly else -2.62
    with m.along((x, y1), (x, y0), p.sole):
        long = y1 - y0
        made.cupboards(m, 0, long - .6, .46, tint=p.oak, knobs="chrome", panels=False, width=.48, drawers=(0, 1)), box(m, "gloss", (long - .6, -.46, .04), (long, 0, .88), .004, hide="ft", tint=p.oak)
        box(m, "steel", (long - .58, -.475, .1), (long - .02, -.46, .86), .005, hide="f", tint="#a9adad"), rod(m, "chrome", (long - .5, -.5, .78), (long - .1, -.5, .78), .009, 8, tint="silver")
        made.top(m, 0, long, .49, .88, "marble", STONE), box(m, "gloss", (0, .0, 0), (long, .02, .96), 0, tint=p.oak), box(m, "gloss", (.06, -.02, .9), (.56, .0, 1.15), .003, tint=p.oak)
        own.books(m, .1, .5, -.2, .915, .22), resort.towel_rolls(m, long - .35, -.22, .915, 0, 3, .3, (WHITE, p.accent))
        if not p.fly:
            box(m, "canvas", (.62, -.38, .915), (.86, -.12, 1.06), .03, hide="b", tint="#7c5a3a"), tube(m, "hide", [(.66, -.25, 1.05), (.68, -.25, 1.14), (.8, -.25, 1.14), (.82, -.25, 1.05)], .009, 6, tint="#3b2a1c")          # his tool bag
    if p.fly:
        form.settee(m, (x - .6, p.door[0] - .1), (x - .6, y1 + .1), p.sole, .6, p.cloth, p.oak, .34, .44, .8, ((.3, p.second), (1.6, p.accent)))


def _helm(m, p):
    helms_more.station(m, 1, p.wheel, p.edge, p.sole, *p.dash, deep=.74, name="Helm", engines=2, what=p.screens, without=("radio",), wide=.56)
