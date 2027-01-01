"""Homes on posts in Little Sugarloaf and on Isla Oculta, and what all the neighbours share: posts, floors seen from below, walls, ways up.

The four homes differ in plan, roof and owner: a crabber under a hipped tin roof, a green house with a tree growing through its deck, a beekeeper in
painted block, and a trailer that was lifted onto posts whole, wheels and all. They are in neighbours_homes.py and neighbours_more.py; here is what they are
made of. Floor at 3.45, door at x = 2 in the wall at y = 4.4, and the stair down from the edge at y = 6, as in kit_livestock.py. Two cars park underneath,
about (-1.9, 1) and (1, 1), and nothing may stand there.
"""
import itertools
import math

import numpy as np

from parts import fittings, gardens, porch, porch_more, walls
from parts.wear import band, stain
from shop.solids import beam, box, floor, panel, post, rod, sweep

FLOOR, TOP, HALF, BACK, FRONT, EDGE = 3.45, 6.4, 3.9, -5.9, 4.4, 6.          # a home on posts: its floor, its walls' top, half its width, and its walls
ROWS, SIDES = (-5.6, -1.87, 1.87, 5.6), (-3.6, 3.6)          # where the posts stand
PINE = "#c3b190"


class Look:
    """How a house is dressed: its paint, its trim, what its walls are covered with, and how old all that is. flood is how high the water stood."""

    def __init__(self, body, trim="white", kind="lap", age=.5, weeds=0., corner=.1, flood=0.):
        self.body, self.trim, self.kind, self.age, self.weeds, self.corner, self.flood = body, trim, kind, age, weeds, corner, flood


def clad(m, look, shape, holes):
    """What covers a wall: lapped boards, board and batten, painted block or stucco."""
    if look.kind == "lap":
        walls.siding(m, shape, holes, look.body, age=look.age, cut=1.3, spots=3)
    elif look.kind == "batten":
        walls.battened(m, shape, holes, look.body, .36, age=look.age, spots=2)
    else:
        walls.render(m, shape, holes, look.body, look.kind, look.age, cut=1.)


def wall(m, a, b, look, things=(), z=FLOOR, low=FLOOR - .05, high=TOP, end=None, rise=0., peak=.5, ends=(1, 1), more=None):
    """A wall from a to b, left to right from outside, with things (along, up from the floor z, window or door). Its covering runs from low to high, at the right
    to end; rise is what a gable adds. ends: which of its ends have a corner board. more is drawn in the wall's own frame."""
    long, end = math.dist(a, b), high if end is None else end
    shape = walls.gable(long, high - low, rise, low, peak) if rise else [(0, low), (long, low), (long, end), (0, high)]
    holes = [u.hole(x, z + up) for x, up, u in things]
    with m.along(a, b):
        (drowned if look.flood else clad)(m, look, shape, holes)
        for x, up, u in things:
            with m.at(x, 0, z + up):
                u.draw(m)
        corners(m, look, low, ((0, 1, high), (long, -1, end))[1 - ends[0]:1 + ends[1]])
        foot(m, look, long, low, holes)
        if more:
            more(m, long)
    return holes


def drowned(m, look, shape, holes):
    """A painted wall the sea stood against: up to a line as level as a table its paint is the brown of the mud, and above that line it is what it was."""
    low, long, high = shape[0][1], shape[1][0], max(z for _, z in shape)
    water = low + look.flood
    mud = mixed(look.body, "#94805c", .55)
    m.still = True          # so that the blocks run on from one to the other
    for outline, tint in (([(x, max(z, water)) for x, z in shape], look.body), ([(0, low), (long, low), (long, water), (0, water)], mud)):
        z0, z1 = outline[0][1], max(z for _, z in outline)
        panel(m, look.kind, outline, between(holes, z0, z1), 0, 1., tint=tint)
    m.still = False
    band(m, "splash", 0, long, low, .6, .9, holes=holes), band(m, "streaks", 0, long, water + .015, .3, .95, holes=holes, tint="#6b5636")
    band(m, "streaks", 0, long, high, 1.1, .7, holes=holes)


def corners(m, look, low, ends):
    """The boards at the ends of a wooden wall; ends are (along, which way the board runs from there, its top)."""
    for x, side, top in ends if look.corner else ():
        walls.corner(m, x, low - .02, top, look.corner, .024 if side > 0 else .021, look.trim, side=side)


def mixed(one, two, share):
    """A paint between two hex codes, so much of it the second."""
    parts = [[int(code[i:i + 2], 16) for i in (1, 3, 5)] for code in (one, two)]
    return "#" + "".join(f"{round(a + (b - a) * share):02x}" for a, b in zip(*parts))


def between(holes, z0, z1):
    """Those parts of the holes that lie in one strip of a wall."""
    return [(a, max(b, z0), c, min(d, z1)) for a, b, c, d in holes if b < z1 and d > z0]


def foot(m, look, long, low, holes):
    """What grows at the foot of a wall."""
    if look.weeds:
        gardens.weeds(m, long, look.weeds, plain=True)


# what a home on posts stands on -------------------------------------------------------------------------------

def concrete_posts(m, rows=ROWS, sides=SIDES, top=2.9, wide=.44, low=-1., tint="#cfcabd"):
    """Cast posts, their lower half stained by the yard and by the last flood, rust where the iron lies close."""
    for i, x in enumerate(sides):
        for j, y in enumerate(rows):
            box(m, "concrete", (x - wide / 2, y - wide / 2, low), (x + wide / 2, y + wide / 2, top), bevel=.022, cut=1., hide="b", tint=tint)
            for k, turn in enumerate((0, 90, 180, 270)):
                with m.at(x, y, 0, turn=turn), m.at(-wide / 2, -wide / 2):
                    if (i + j + k) % 3 == 0:
                        stain(m, m.pick(("rustrun", "drip", "blot")), wide * .5, m.rnd(1.6, 2.8), wide * .7, m.rnd(.7, 1.5), m.rnd(.4, .7), y=-.002)
                    band(m, "splash", 0, wide, 0, .9, .8, y=-.003)
            if m.chance(.6):
                gardens.tuft(m, m.pick(("grass", "weed", "straw")), [(x + a, y + b, 0) for a, b in ((.3, .1), (-.1, .31), (-.3, -.12))], .22)


def timber_posts(m, rows=ROWS, sides=SIDES, top=2.9, wide=.24, low=-1., tint="grey", braces=()):
    """Tarred piles squared off, and crossed braces bolted between pairs of them; braces names the bays as ((x, y), (x, y))."""
    for x in sides:
        for y in rows:
            post(m, "dock", x, y, low, top, wide, bevel=.014, tint=tint, cut=1.)
    for (x0, y0), (x1, y1) in braces:
        for k, (z0, z1) in enumerate(((.25, 2.75), (2.75, .25))):
            out = np.array([y1 - y0, x0 - x1]) / math.dist((x0, y0), (x1, y1)) * (wide / 2 + .025) * (1 - 2 * k)
            beam(m, "dock", (x0 + out[0], y0 + out[1], z0), (x1 + out[0], y1 + out[1], z1), .15, .045, up=(*out, 0), bevel=0, cut=2., tint=tint, vary=.08)
            for x, y, z in ((x0, y0, z0), (x1, y1, z1)):
                fittings.bolts(m, [(x + out[0] * 1.3, y + out[1] * 1.3, z)], (*(out / np.linalg.norm(out)), 0), .02, plain=True)


def floor_frame(m, x0=-3.95, x1=3.95, y0=-5.95, y1=5.95, stuff="paint", tint="#dcd8cb", under="#c4c0b2", girders=SIDES, gap=.62, rim="white", skip=(), hole=None, straps=True):
    """The timber under a floor as one sees it from the car: girders over the posts, joists, boards, and the rim all round. skip: sides whose rim something else
    covers, counted from the front to the left. hole: a place that stays open, as x0, y0, x1, y1."""
    for x in girders:
        beam(m, stuff, (x, y0, 3.05), (x, y1, 3.05), .2, .3, bevel=.008, cut=2.5, tint=tint)
        for y, s in itertools.product(ROWS, (-1, 1)) if straps else ():          # the irons that hold it down in a storm
            box(m, "zinc", (x + s * .1 - .004, y - .05, 2.66), (x + s * .1 + .004, y + .05, 3.16), bevel=0)
    for y in np.linspace(y0, y1, round((y1 - y0) / gap) + 1)[1:-1]:
        cut = int(bool(hole) and bool(hole[1] < y < hole[3]))
        for a, b in [(x0, hole[0]), (hole[2], x1)] if cut else [(x0, x1)]:
            beam(m, stuff, (a + .02, y, 3.27), (b - .02, y, 3.27), .05, .14, bevel=0, cut=3., end=("none", "flat")[cut], hide=("t", "")[cut], tint=tint, vary=.1)
    for a, c, b, d in around((x0, y0, x1, y1), hole):
        floor(m, stuff, [(a, c), (b, c), (b, d), (a, d)], 3.34, flip=True, cut=1.3, tint=under)
    edges(m, x0, x1, y0, y1, rim, skip, hole, stuff, tint)


def edges(m, x0, x1, y0, y1, rim, skip, hole, stuff, tint):
    """The board all round a floor, and the timbers round a hole in it."""
    if hole:
        (a, b, c, d), lift = hole, FLOOR - .04
        ring = [(a, b), (c, b), (c, d), (a, d)]
        for p, q in zip(ring, ring[1:] + ring[:1]):
            beam(m, stuff, (*p, (lift + 3.13) / 2), (*q, (lift + 3.13) / 2), .05, lift - 3.13, bevel=.004, tint=tint)
    corners = [(x1, y1), (x0, y1), (x0, y0), (x1, y0)]
    for k in (k for k in range(4) if k not in skip):
        with m.along(corners[k], corners[(k + 1) % 4]):
            box(m, "paint", (.0, -.03, 3.19), (math.dist(corners[k], corners[(k + 1) % 4]), .09, FLOOR - .006), bevel=.004, cut=1.3, tint=rim)


def around(whole, hole):
    """A floor cut into pieces round a hole in it; each is x0, y0, x1, y1."""
    if not hole:
        return [whole]
    (x0, y0, x1, y1), (a, b, c, d) = whole, hole
    return [p for p in ((x0, y0, x1, b), (x0, d, x1, y1), (x0, b, a, d), (c, b, x1, d)) if p[2] - p[0] > .01 and p[3] - p[1] > .01]


def way_up(m, x=3.25, y=EDGE, wide=1.1, rails="picket", tint="white", stuff="dock", paint=None, floor_=FLOOR):
    """Wooden steps from the edge at x, y to the ground and a quarter metre into it, as steep as the stand-in's."""
    porch.steps(m, wide, floor_ + .25, x, y, -.25, stuff=stuff, tint=paint, going=.27, riser=.2467, rails=rails, rail_tint=tint, plain=True, closed=False, inset=.05)
    box(m, "concrete", (x - wide / 2 - .1, y + 3.45, -.3), (x + wide / 2 + .1, y + 4.25, .035), bevel=.01, hide="b", tint="#b9b5a9")


def cast_stair(m, x, y, top, wide=1.1, count=14, going=.27, rails=(-1, 1), tint="white", steel="white", low=.25, treads="#c9c5ba"):
    """The stair of every motel and every block of flats in the state: slabs of concrete in angle iron between two channels, and a rail of pipe. It comes down from
    the edge at x, y, whose floor is at top, towards +y. 14 steps: 1,500 triangles."""
    high, run = top / count, going * count
    with m.at(x, y):
        for k in range(count):
            z = top - high * (k + 1) + .168          # as high as the stand-in's, whose first step is almost level with the floor
            box(m, "concrete", (-wide / 2 + .05, k * going - .02, z - .06), (wide / 2 - .05, (k + 1) * going + .01, z), bevel=.01, tint=treads, vary=.06)
            m.quads("iron", [[(x, (k + 1) * going + .0108, z - h) for x, h in ((-wide / 2 + .1, .045), (-wide / 2 + .1, .012), (wide / 2 - .1, .012), (wide / 2 - .1, .045))]], tint="rust")
        slope = top / run
        for s in (-1, 1):
            a, b = (s * wide / 2, -.02, top + .08), (s * wide / 2, run + low / slope, -low + .08)
            beam(m, "steel", a, b, .05, .26, up=(0, slope, 1), bevel=.006, cut=.9, tint=steel, end="flat")
            if s in rails:
                pipe_rail(m, (a[0], .05, top), (a[0], run + .02, top - slope * run + .05), steel, up=.86)


def pipe_rail(m, a, b, tint="white", up=.95, gap=1.25, bars=2, r=.022):
    """A rail of welded pipe from a to b, level or going down. 60 triangles a metre."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(1, round(math.dist(a[:2], b[:2]) / gap))
    for k in range(n + 1):
        p = a + (b - a) * k / n
        rod(m, "steel", p, p + (0, 0, up), r, 6, end="none", tint=tint)
    for k in range(bars):
        z = up * (1 - k / (bars + .3))
        rod(m, "steel", a + (0, 0, z), b + (0, 0, z), r * (1 if k else 1.15), 6, cut=2.5, tint=tint)


def drains(m, spots, top=3.1, tint="#d9d6cc"):
    """The pipes that come down out of the floor and go into the ground: what the tide left grey, with a collar at each joint."""
    for x, y, r in spots:
        rod(m, "plastic", (x, y, -.3), (x, y, top), r, 8, cut=1.5, end="none", tint=tint)
        rod(m, "plastic", (x, y, .8), (x, y, .92), r * 1.25, 8, tint=tint)


def boards(m, outline, z=FLOOR, **look):
    """A deck's floor; see porch_more.decking."""
    porch_more.decking(m, outline, z, wide=.14, rim=0, long=4., **look)


def soffit(m, outline, z, tint="white", trim=None, gap=1.2):
    """The ceiling of a porch: sheets with strips over their joints, which cost less than boards."""
    porch_more.ceiling(m, outline, z, gap=gap, tint=tint, trim=trim)


def plinth(m, x0, y0, x1, y1, top, low=-.6, tint="#bdb8ab", stuff="concrete", bevel=.02, **look):
    """A slab cast on the ground."""
    box(m, stuff, (x0, y0, low), (x1, y1, top), bevel=bevel, hide="b", cut=1.2, tint=tint, **look)


def yard(m, stuff, x0, y0, x1, y1, tint, top=.03, ragged=.45, step=1.5):
    """What was tipped under a house so that one need not walk in the mud: shell, gravel, tar. Its edge frays out and dives into the ground."""
    nx, ny = max(3, round((x1 - x0) / step)) + 1, max(3, round((y1 - y0) / step)) + 1
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    push, wave = m.dice.uniform(-1, 1, (2, ny, nx)) * ragged * .5, m.dice.uniform(-.004, .004, (ny, nx))
    edge = np.ones((ny, nx), bool)
    edge[1:-1, 1:-1] = False
    m.grid(stuff, np.dstack([x + push[0], y + push[1], np.where(edge, -.06, top + wave)]), tint=tint, vary=.04)


def skirting(m, stuff, line, z, high, out, tint):
    """A flat band run round corners: a belt of paint, the edge of a slab."""
    sweep(m, stuff, [(0, 0), (out, 0), (out, high), (0, high)], [(*p, z) for p in line], ring_closed=True, tint=tint, cut=2.)


def sheet(m, stuff, x0, z0, x1, z1, y=0., tint=None, **look):
    """A flat sheet in a wall's frame."""
    panel(m, stuff, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y=y, tint=tint, **look)
