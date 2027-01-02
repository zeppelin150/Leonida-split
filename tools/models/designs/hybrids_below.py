"""Below decks in a hybrid cruiser: the stair down between locker and helm, a lobby, the owner's cabin in the bow with a glass hatch over the bed, the bathroom to starboard, and the door
of the guests' cabin, which stays shut."""
import numpy as np

from parts import lamps, marine, openings
from shop.outline import grow
from shop.solids import box, lathe, plate, rod, tube

from . import hybrids_ports as ports
from . import yachts_form as form
from . import yachts_inside as inside
from .hybrids_plan import CREAM, TREAD, WHITE, boards, upright
from .hybrids_ports import side

DOOR, MORE = .8, .15                            # the doors below, and by how much the lobby is wider than the stair, to port


def cabins(m, h, p):
    a, b = p.off + p.stair[0], p.off + p.stair[1]
    mid = (a + b) / 2
    form.steps(m, (mid, p.land, p.low), (mid, p.top, p.sole), b - a - .1, CREAM, "teak", rise=1.45 / 7)
    for k in range(1, 7):                                           # a strip where each tread meets the next riser; nobody bumps into canvas, so it can't hide the treads from the collision
        y, z = p.land - k * TREAD, p.low + k * 1.45 / 7
        box(m, "canvas", (a + .06, y - .01, z - .01), (b - .06, y + .012, z + .012), .003, hide="bk", tint=CREAM)
    for s in (a + .012, b - .012):
        tube(m, "chrome", [(s, p.top + .1, p.sole - .05), (s, p.land - .1, p.low + .85)], .012, 8, tint="silver")
    _lobby(m, h, p, a, b), _bath(m, h, p, b), _cabin(m, h, p, a - MORE, b)


def _lobby(m, h, p, a, b):
    fore, face = p.land + .006, a - .004                             # both walls under the locker reach up behind its faces, so that no light comes between them
    upright(m, "gloss", [(face, p.top - .01), (face, fore)], p.low, p.sole + .02, tint=p.oak), upright(m, "gloss", [(face, fore), (a - MORE, fore)], p.low, p.sole + .02, tint=p.oak)
    a = a - MORE
    _foot_of_her_side(m, h, p, a, b)
    edge = max(a, .1 - p.sun[1])                                     # so far to port the raised part under the sunbed reaches
    upright(m, "gloss", [(a, p.land), (a, p.sun[0] - .03)], _clear(h, p, a, p.land, p.sun[0]), p.sill - .05, tint=p.oak), upright(m, "gloss", [(a, p.sun[0] - .03), (a, p.bulk)], _clear(h, p, a, p.sun[0], p.bulk), p.under if edge > a else p.trunk, tint=p.oak)
    upright(m, "gloss", [(b, p.land), (b, p.top)], p.low, p.sole, tint=p.oak)
    y, high = p.sun[0] - .03, p.sill - .06                          # the ceiling lies higher under the shelf behind the windscreen: that is where one's head comes down the stair
    for x, y0, y1, z in ((a - .01, p.land - .01, y, high), (edge - .01, y, p.bulk, p.trunk)):
        inside.level(m, "satin", [(x, y0), (b + .06, y0), (b + .06, y1), (x, y1)], z, down=True, tint="#f6f3ea")
    if edge > a:
        inside.level(m, "satin", [(a, y), (edge, y), (edge, p.bulk), (a, p.bulk)], p.under, down=True, tint="#f6f3ea"), upright(m, "satin", [(edge, y), (edge, p.bulk)], p.under, p.trunk, tint="#f6f3ea")
        upright(m, "satin", [(a, y), (edge, y)], p.under, p.trunk, tint="#f6f3ea")
    upright(m, "satin", [(a - .01, y), (b + .06, y)], p.trunk, high, tint="#f6f3ea"), upright(m, "gloss", [(b, p.bulk), (b, p.land)], p.trunk - .002, high, tint=p.oak)
    lamps.downlights(m, (((a + b) / 2, p.bulk - .4, p.trunk),), .06)
    m.rig(lights=[dict(what="cabin", at=((a + b) / 2, p.bulk - .4, p.trunk - .05), tint="#ffe2b8")])
    with m.along((a, p.land), (a, p.bulk), p.low):                  # the guests' cabin, shut
        x = (p.bulk - p.land - .66) / 2
        box(m, "gloss", (x - .04, -.018, 0), (x + .7, 0, 1.94), .003, hide="fb", tint=WHITE), box(m, "gloss", (x, -.03, .01), (x + .66, 0, 1.9), .004, hide="fb", tint="#b98f5e")
        rod(m, "chrome", (x + .58, -.03, 1.), (x + .58, -.075, 1.), .01, 8, tint="silver"), rod(m, "chrome", (x + .588, -.075, 1.), (x + .46, -.075, 1.), .009, 8, tint="silver")


def _clear(h, p, a, *ys):
    """How low a wall at x = a may reach at each y without coming out through her bottom."""
    z = np.linspace(p.low, p.low + .5, 26)
    return [float(z[np.argmax(side(h, 0 * z + y, z, .04) >= abs(a))]) for y in ys]


def _foot_of_her_side(m, h, p, a, b):
    """The lobby's floor, and to port the foot of her side where that comes in over it."""
    y = np.linspace(p.land - .05, p.bulk + .05, 7)
    z = np.linspace(p.low, p.low + .5, 9)[:, None]
    x = np.minimum(side(h, y + 0 * z, z + 0 * y, .05), abs(a) + .01)
    boards(m, [(b, y[0]), (b, y[-1]), *zip(-x[0][::-1], y[::-1])], p.low + .003, p.floor)
    if x.min() < abs(a):
        m.grid("gloss", np.stack([-x, y + 0 * z, z + 0 * y], -1), tint=p.oak)


def _partition(m, h, y, x0, low, top, aft, stuff="gloss", **look):
    """A wall across her at y, from x0 to the lining of her starboard side. aft: it is seen from aft."""
    z = np.linspace(low, top, 9)
    a, b = np.column_stack([np.full(9, x0), np.full(9, y), z]), np.column_stack([side(h, y, z), np.full(9, y), z])
    m.grid(stuff, np.stack([a, b] if aft else [b, a], 1), **look)


def _across(h, p, y, top, n=14):
    """The outline of a bulkhead at y in the frame of a wall one looks at from the bow: x is counted to port."""
    z = np.linspace(p.low - .03, p.under, n)
    x = np.minimum(np.maximum(side(h, 0 * z + y, z, .095), 1.13), side(h, 0 * z + y, z, .035))
    return [*zip(x, z), (.9, p.under), (.9, top), (-.9, top), (-.9, p.under), *zip(-x[::-1], z[::-1])]


def _cabin(m, h, p, a, b):
    """The bulkhead with its door, floor, linings with the windows, the raised ceiling under the sunbed, and the bed."""
    y0, y1 = p.bulk, p.berth[0]
    x0 = (a + b) / 2 - DOOR / 2
    with m.at(0, y0 + .04, 0, turn=180):
        gap = (-x0 - DOOR, p.low, -x0, p.low + 1.85)
        q = [(gap[0] - .03, p.low + .002), (gap[2] + .03, p.low + .002), (gap[2] + .03, gap[3] + .02), (gap[0] - .03, gap[3] + .02)]
        plate(m, "gloss", form.wound(_across(h, p, y0, p.trunk)), .04, [np.array(q)], tint=p.oak)
        openings.door(m, "door_cabin", DOOR, 1.84, gap[0], p.low, 0, to=168, label="Cabin door", tint="#b98f5e")
    y = ports.along(h, p, y0 + .03, y1)
    v = y[(y < _foot(p) + .1) | (side(h, y, p.low) > p.berth[1] - .1)]          # the floor ends where her sides meet the bed
    foot = side(h, v, p.low)
    boards(m, [*zip(foot, v), *zip(-foot[::-1], v[::-1])], p.low + .003, p.floor)
    ports.lining(m, h, p, y, v[-1])
    _partition(m, h, y1 - .02, 0, p.low + .2, p.under, True, tint=p.oak)
    with m.at(mirror=True):
        _partition(m, h, y1 - .02, 0, p.low + .2, p.under, True, tint=p.oak)
    _overhead(m, h, p, y), _bed(m, h, p, y1)


def _overhead(m, h, p, y):
    """The ceiling: low at the sides, raised in the middle, with a hatch of glass."""
    rim = grow(p.raised.rim(p.trunk - .1), -.1)
    k, y0 = len(rim) // 2, p.bulk + .05
    wide = float(np.interp(y0, rim[:k + 1, 1], rim[:k + 1, 0]))
    cut = np.array([(wide, y0), *rim[rim[:, 1] > y0 + .02], (-wide, y0)])
    edge = side(h, y, p.under, .05)
    inside.level(m, "satin", [*zip(edge, y), *zip(-edge[::-1], y[::-1])], p.under, [cut], down=True, tint="#f6f3ea")
    loop = np.concatenate([cut, cut[:1]])
    upright(m, "satin", loop[::-1], p.under, p.trunk, tint="#f6f3ea"), inside.level(m, "satin", cut, p.trunk, down=True, tint="#f6f3ea")
    v = rim[k, 1] - .45
    m.quads("led", [[(-.2, v - .2, p.trunk - .004), (-.2, v + .2, p.trunk - .004), (.2, v + .2, p.trunk - .004), (.2, v - .2, p.trunk - .004)]], tint="#8fa9b0")
    spots = [(-.5, p.bulk + .45), (.5, p.bulk + .45)]
    lamps.downlights(m, [(*q, p.trunk) for q in spots[:1]], .06), lamps.downlights(m, [(*q, p.trunk) for q in spots[1:]], .05, lights=False)
    m.rig(lights=[dict(what="cabin", at=(*q, p.trunk - .05), tint="#ffe2b8") for q in spots])


def _foot(p):
    """Where the bed begins."""
    return max(p.bulk + .82, p.berth[0] - 2.)


def _bed(m, h, p, y1):
    """A wide bed that narrows with the bow, its head forward, drawers under its foot."""
    z, wide = p.low + .5, p.berth[1]
    y0 = _foot(p)
    y = np.linspace(y0, y1 - .06, 6)
    x = np.minimum(wide, side(h, y, z, .12))
    base = np.array([*zip(x, y), *zip(-x[::-1], y[::-1])])
    marine.slab(m, "gloss", base, z - .1, .05, .01, tint=p.oak)
    v = np.linspace(y0, y1, 24)                                     # down to the floor only as far forward as her bottom leaves room
    v = v[(side(h, v, p.low) > wide * .7) | (v < y0 + .15)]
    w = np.minimum(wide, side(h, v, p.low, .12)) - .004
    marine.slab(m, "gloss", np.array([*zip(w, v), *zip(-w[::-1], v[::-1])]), z - .14, z - .14 - p.low, .004, tint=p.oak)
    marine.slab(m, "canvas", grow(base, -.015), z + .08, .17, .05, .01, under=False, tint="#f2efe8")
    k = 4
    cover = np.array([*zip(x[:k] + .012, y[:k] - .012), *zip(-x[:k][::-1] - .012, y[:k][::-1] - .012)])
    marine.slab(m, "canvas", cover, z + .115, .2, .05, .012, under=False, tint=p.cloth), marine.slab(m, "canvas", cover[[0, 1, -2, -1]] + (0, .1), z + .135, .15, .04, .01, under=False, tint=p.accent)
    for s in (-1, 1):
        box(m, "gloss", (min(s * .04, s * (wide - .06)), y0 - .016, p.low + .08), (max(s * .04, s * (wide - .06)), y0 + .005, z - .14), .003, hide="f", tint=p.oak)
        rod(m, "chrome", (s * wide * .35, y0 - .04, z - .2), (s * wide * .65, y0 - .04, z - .2), .006, 6, tint="silver")
        with m.at(s * x[-2] * .5, y1 - .42, z + .19, tip=30):
            box(m, "canvas", (-x[-2] * .47, -.2, -.07), (x[-2] * .47, .2, .07), .065, tint="white")
        lathe(m, "lamp" if s > 0 else "led", [(.02, -.05), (.045, .04)], s * x[-1] * .8, y1 - .09, z + .62, 12, tint="#ffe3b6")


# the bathroom -------------------------------------------------------------------------------------------------

def _bath(m, h, p, b):
    """Basin under a mirror, toilet, a shower behind a pane, towels. Its door swings in against the after wall."""
    y0, y1, low = p.land, p.bulk, p.low
    with m.along((b, y0), (b, y1), low):
        long, x = y1 - y0, .08
        plate(m, "gloss", [(0, 0), (long, 0), (long, p.trunk - low), (0, p.trunk - low)], .04, [[(x - .03, .001), (x + DOOR + .03, .001), (x + DOOR + .03, 1.91), (x - .03, 1.91)]], tint=p.oak)
        openings.door(m, "door_bath", DOOR, 1.88, x, 0, 0, label="Bathroom door", tint="#b98f5e")
    y = np.linspace(y0, y1, 4)
    far = side(h, y, low)
    inside.level(m, "tiles", [(b, y0), *zip(far, y), (b, y1)], low + .004, tint="#cfd3cf")
    rows = np.linspace(low, p.under, 5)
    m.grid("smooth", np.stack([np.column_stack([side(h, y, z), y, np.full(4, z)]) for z in rows])[:, ::-1], tint=WHITE)
    top = side(h, y, p.under)
    _partition(m, h, y0 + .01, b, low, p.under, False, "smooth", tint=WHITE), _partition(m, h, y1 - .002, b, low, p.under, True, "smooth", tint=WHITE), _partition(m, h, y0, b, p.sole, p.under, True, tint=p.oak)
    upright(m, "gloss", [(b - .05, y0), (p.right - .06, y0)], p.under - .01, p.sill - .03, tint=p.oak)
    inside.level(m, "satin", [(b, y0), *zip(top, y), (b, y1)], p.under - .004, down=True, tint="#f6f3ea"), lamps.downlights(m, ((b + .6, (y0 + y1) / 2, p.under - .004),), .05)
    m.rig(lights=[dict(what="cabin", at=(b + .6, (y0 + y1) / 2, p.under - .05), tint="#fff1d6")])
    _basin(m, p, b + 1.02, y1 - .004, low)
    x = float(side(h, (y0 + y1) / 2, low + .2)) - .3
    with m.at(x, y0 + .34, low):
        marine.pod(m, "gelcoat", [(0, .13, .17, 0, 3), (.18, .12, .16, 0, 3), (.34, .19, .23, 0, 2.6), (.4, .2, .24, 0, 2.6), (.43, .19, .23, 0, 2.6)], 24, tint="white")
    z = p.under - .35
    tube(m, "chrome", [(x + .1, y1 - .01, low + 1.), (x + .1, y1 - .06, low + 1.05), (x + .1, y1 - .06, z + .2), (x + .1, y1 - .2, z + .24)], .01, 8, tint="silver"), lathe(m, "chrome", [(0, .02), (.07, .0), (0, -.002)], x + .1, y1 - .22, z + .22, 18, tint="silver")


def _basin(m, p, x, y, low):
    """A counter .5 m wide on the wall towards the bow, a white bowl on it, a mirror with a line of light."""
    box(m, "gloss", (x - .28, y - .36, low + .5), (x + .28, y, low + .8), .006, hide="f", tint=p.oak), box(m, "gloss", (x - .3, y - .38, low + .8), (x + .3, y, low + .83), .004, hide="f", tint="#e7e2d6")
    lathe(m, "gelcoat", [(.13, 0), (.16, .1), (.15, .1), (.11, .025), (0, .02)], x, y - .19, low + .83, 28, tint="white")
    tube(m, "chrome", [(x, y - .03, low + .83), (x, y - .03, low + 1.06), (x, y - .14, low + 1.06), (x, y - .14, low + 1.03)], .009, 8, tint="silver")
    m.quads("chrome", [[(x - .26, y - .012, low + 1.15), (x + .26, y - .012, low + 1.15), (x + .26, y - .012, low + 1.72), (x - .26, y - .012, low + 1.72)]], [(0, 0), (.002, 0), (.002, .002), (0, .002)], tint="#c9d2d4")          # one spot of the picture all over, or it looks galvanised
    m.quads("led", [[(x - .26, y - .013, low + 1.73), (x + .26, y - .013, low + 1.73), (x + .26, y - .013, low + 1.75), (x - .26, y - .013, low + 1.75)]], tint="#fff1d6")
    lathe(m, "gloss", [(0, 0), (.03, 0), (.03, .09), (.026, .09), (.025, .01)], x + .2, y - .09, low + .83, 14, tint=p.accent)
