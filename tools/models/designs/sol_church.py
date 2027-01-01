"""Catedral de los Naufragos on Islas del Sol: the church of those who came ashore the hard way. White coral stone laid in courses, a square tower with four pinnacles, buttresses down
both sides, and a copper roof that an insurance company paid for after one wreck too many.

This file has its walls, its glass and its roofs; the tower is in sol_church_tower.py, the side porch under the upturned longboat and the churchyards in sol_church_yard.py. The two
lights of the islands are in sol_church_candy.py (with its keeper in sol_church_keeper.py) and sol_church_jetty.py. What makes each of them itself:
  the cathedral   white stone and green copper, a boat for a porch roof, ships in the glass
  Candy Light     a red spiral in two reds, as far as this year's paint went; a yellow cottage, and beehives striped like the tower
  the jetty light a small iron tube with a saint at its foot and a lodger on its roof
"""
import numpy as np

from parts import mouldings, ramparts, roofs, sheets, wear
from parts.drawings import drawing
from parts.ramparts import Lancet
from parts.rooms import cell, lot
from shop.colour import tint as light
from shop.letters import inside
from shop.order import model
from shop.solids import beam, box, floor, lathe, panel, plate

from .lm_churches import coursed, cross, leadlight

STONE, TRIM, COPPER = "#e3dac7", "#d9cfb9", "#7fa898"
NAVE, AISLE, WALL, RIDGE = 7.28, 13., 11.52, 18.02               # half the width of the nave, and of everything; where the nave's walls end, and its ridge
BACK, FRONT, LOW, HIGH = -24., 15., 5.99, 8.755                  # the nave's ends; where the aisle's roof starts at the outer wall and ends at the nave's
END, HEAD = -20., 13.                                            # the aisle's ends
STEEP, LEAN = (RIDGE - WALL) / NAVE, (HIGH - LOW) / (AISLE - NAVE)
PROPS = [END + 1 + 6 * k for k in range(6)]


@model("sol_cathedral_01", dirt=.55, soil="#9c9784")
def cathedral(m, n):
    """Built by people who had promised it while hanging on to something that floated."""
    from . import sol_church_tower as tower
    from . import sol_church_yard as yard
    for s in (-1, 1):
        aisle(m, s)
        clerestory(m, s)
    gables(m)
    roof(m)
    tower.draw(m)
    yard.draw(m)


# walls --------------------------------------------------------------------------------------------------------------

def stonework(m, a, b, outline, things=(), courses=(.48, .4), long=1.15, tint=STONE, start=0):
    """White stone from a to b with its openings; outline is the whole shape. Cut from the reef, no two blocks of it took the weather alike."""
    with m.along(a, b):
        coursed(m, outline, [u.hole(x, z) for x, z, u in things], tint, courses, long, vary=.06, start=start)
        for x, z, u in things:
            with m.at(x, 0, z):
                u.draw(m)


def boxes(things):
    """Pointed openings as the squares that dirt keeps clear of."""
    return [h for x, z, u in things for h in wear.arch(x, z, u.w + .2, u.h + .15, u.h - u.spring)]


def foot(m, path, low=-1., high=.62):
    """What a wall stands on: plain stone down into the ground, and a moulded plinth."""
    for a, b in zip(path, path[1:]):
        with m.along(a, b):
            panel(m, "stone", [(0, low), (np.hypot(*np.subtract(b, a)), low), (np.hypot(*np.subtract(b, a)), .02), (0, .02)], cut=2., y=-.12, tint="#a9a28e")
    mouldings.course(m, path, 0, high, .13, "foot", tint=TRIM, ends=True)


def bled(m, long, z, count, high=(1.2, 3.), y=-.03):
    """Green runs where rain that has been over the copper comes down white stone."""
    for _ in range(count):
        wear.runs(m, m.rnd(.4, long - .4), z, m.rnd(.16, .36), m.rnd(*high), y, m.pick(("#bccdbb", "#aec6b4", "#c3cfbf")))


def tired(m, long, top, low=.6, holes=(), age=.5, y=-.028):
    """Soot under the ledge, green at the foot, and here and there a long dark tear where a joint lets water through."""
    age = min(1., age * 1.5)
    wear.band(m, "streaks", .02, long - .02, top, min(2.4, (top - low) * .6), age, y, holes)
    wear.band(m, "splash", .02, long - .02, low, 1.1, age * .9, y, holes)
    clear = lambda x, z, w, h: not any(a < x + w / 2 and c > x - w / 2 and b < z and d > z - h for a, b, c, d in holes)
    for _ in range(round(long / 1.4)):
        x, z, w, h = m.rnd(.5, long - .5), top - m.rnd(.02, .3), m.rnd(.3, .7), m.rnd(1., min(3.4, top - low))
        if clear(x, z, w, h):
            wear.stain(m, m.pick(("drip", "drip", "soot")), x, z, w, h, age * m.rnd(.5, .9), y)
    for _ in range(round(long / 3.)):
        x, z, w, h = m.rnd(.6, long - .6), low + m.rnd(.5, 1.5), m.rnd(.6, 1.1), m.rnd(.5, 1.1)
        if clear(x, z, w, h):
            wear.stain(m, "moss", x, z, w, h, age * m.rnd(.5, 1.), y)


# glass --------------------------------------------------------------------------------------------------------------

BLUES, SEAS = ("#2c4f8f", "#3f6fae", "#5b8fc0", "#27407c"), ("#1f6a6a", "#2f8a80", "#1c5560")
BRIGHT = {"white": "#efe6cf", "cream": "#e8d59a", "navy": "#1b2c66", "brown": "#8a4a22", "red": "#b02a24", "black": "#1f2030", "grey": "#9fb0b8", "sand": "#d9a640", "bone": "#efe0b0"}


def scene(m, name, nx, nz, wide=.86, foot_=.3, edge="#8e2020", tall=None, under=None):
    """A drawing in panes of coloured glass, for leadlight: the sea under it, blue sky over it with a gold pane here and there, red round the edge. wide and foot_ are shares of the window's
    width and height; under is a second drawing, down in the sea."""
    grid = [[_ground(m, i, j, nx, nz, foot_, edge) for i in range(nx)] for j in range(nz)]
    _sample(m, grid, name, wide, foot_, tall or wide * nx / nz * 1.15, foot_, edge)
    if under:
        _sample(m, grid, under, .7, .07, foot_ - .09, foot_, edge)
    rows = grid[::-1]
    return {p: p for row in rows for p in row}, rows


def _sample(m, grid, name, wide, low_, tall, foot_, edge):
    """Gives every pane the paint that the drawing has in its middle."""
    nx, nz, layers = len(grid[0]), len(grid), drawing(name, BRIGHT)
    every = np.concatenate([q for _, letters in layers for loops in letters for q in loops])
    low, size = every.min(0), np.ptp(every, axis=0)
    gx, gz = np.meshgrid((np.arange(nx) + .5) / nx, (np.arange(nz) + .5) / nz)
    spots = np.column_stack([((gx.ravel() - .5) / wide + .5) * size[0] + low[0], (gz.ravel() - low_) / tall * size[1] + low[1]])
    for paint, letters in layers:
        for loops in letters:
            for k in np.flatnonzero(inside(spots, loops)):
                grid[k // nx][k % nx] = _ground(m, k % nx, k // nx, nx, nz, foot_, edge) if paint == "-" else paint          # "-" is a hole sawn in the drawing


def _ground(m, i, j, nx, nz, foot_, edge):
    if i in (0, nx - 1) or j in (0, 1):
        return edge if (i + j) % 4 else "#c8962e"
    if j / nz < foot_ + .05:
        return SEAS[(i + 2 * j) % 3]
    return "#d9ab3c" if m.chance(.07) else BLUES[(i // 2 + j) % 4]


class Glass(Lancet):
    """A church window with a picture in it: as for Lancet, and picture comes from scene() or is one of the pairs of paints of lm_churches."""

    def __init__(self, w, h, picture, pane=.15, glow=1.15, **rest):
        super().__init__(w, h, tint=TRIM, stuff="stone", wall=STONE, **rest)
        self.picture, self.pane, self.glow = picture, pane, glow

    def _tracery(self, m):
        super()._tracery(m)
        square, frame = (-self.w / 2, .04, self.w / 2, self.h), (-self.w / 2, 0, self.w / 2, self.h)
        if isinstance(self.picture[0], dict):
            leaded(m, square, frame, self.picture[1], .236, self.glow)
        else:
            leadlight(m, *square, frame, self.picture, .236, self.pane, self.glow)


def leaded(m, square, frame, rows, y, glow, lead=.0065):
    """The drawing in glass, cut by hand: no two panes quite square, and neighbours of one colour in one piece up to three panes long. 2 triangles a pane."""
    (x0, z0, x1, z1), nx, nz = square, len(rows[0]), len(rows)
    gx, gz = np.meshgrid(np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1))
    shake = m.dice.normal(0, .15, (2, nz + 1, nx + 1)).clip(-.3, .3)
    shake[0][:, [0, -1]], shake[1][[0, -1]] = 0, 0
    gx, gz = gx + shake[0] * (x1 - x0) / nx, gz + shake[1] * (z1 - z0) / nz
    q, tone = [], []
    for j in range(nz):
        i = 0
        while i < nx:
            to = _piece(m, rows[nz - 1 - j], i)
            q += [_cut(gx, gz, k, j, k == i, k == to - 1, lead) for k in range(i, to)]
            tone += [light(rows[nz - 1 - j][i]) * m.rnd(.72, 1.25) * glow] * (to - i)
            i = to
    q = np.array(q)
    u0, v0, u1, v1 = cell(m, "shade")
    v0 = v0 + (v1 - v0) * .42                                                  # the lit cloth in that picture, without the room under it
    uv = np.stack([u0 + (u1 - u0) * (.1 + .8 * (q[..., 0] - x0) / (x1 - x0)), v0 + (v1 - v0) * (.08 + .8 * (q[..., 1] - z0) / (z1 - z0))], -1)
    m.quads("atlas_rooms", np.insert(q, 1, y, 2), uv.reshape(-1, 2), tint=np.repeat(np.array(tone), 4, 0), fade=lot(m, frame))
    m.quads("iron", [[(x0 - .03, y + .006, z0 - .03), (x1 + .03, y + .006, z0 - .03), (x1 + .03, y + .006, z1 + .03), (x0 - .03, y + .006, z1 + .03)]], tint="#22211f")


def _piece(m, row, i):
    """Where the piece of glass that starts at i ends."""
    to = i + 1
    while to < min(len(row), i + 3) and row[to] == row[i] and m.chance(.75):
        to += 1
    return to


def _cut(gx, gz, i, j, first, last, lead):
    """One cell of the net, drawn in by the lead wherever its piece ends."""
    a, b = lead * first, lead * last
    return [(gx[j, i] + a, gz[j, i] + lead), (gx[j, i + 1] - b, gz[j, i + 1] + lead), (gx[j + 1, i + 1] - b, gz[j + 1, i + 1] - lead), (gx[j + 1, i] + a, gz[j + 1, i] - lead)]

PLAIN = (("#3f6fae", "#c8962e", "#5b8fc0", "#2f8a80", "#b6a06a"), "#8e2020")
STORIES = {1: ("ship", "anchor", "fish", "lighthouse", "star"), -1: ("wheel", "ship", "conch", "turtle", "key")}


# the long sides -------------------------------------------------------------------------------------------------------

def aisle(m, s):
    """Five windows and six buttresses, each with its pinnacle; between them the marble plates of ships that did not come back."""
    a, b = ((AISLE, END), (AISLE, HEAD)) if s > 0 else ((-AISLE, HEAD), (-AISLE, END))
    long, at = HEAD - END, lambda y: y - END if s > 0 else HEAD - y
    things = [(at(y + 3), 1.6, Glass(1.1, 3.1, scene(m, name, 9, 25), .12, steps=6)) for y, name in zip(PROPS, STORIES[s])]
    stonework(m, a, b, [(0, 0), (long, 0), (long, LOW), (0, LOW)], things, (.66, .55), 1.75)
    with m.along(a, b):
        for y in PROPS:
            ramparts.buttress(m, at(y), 0, 4.75, .8, .9, 2, tint=STONE, cap=TRIM, crown=1.8)
        tired(m, long, LOW - .25, holes=boxes(things) + [(at(y) - .5, -1, at(y) + .5, 5.2) for y in PROPS])
    foot(m, [a, b])
    for y, flat in ((HEAD, 1), (END, -1)):
        _aisle_end(m, s, y, flat)
        _corner(m, s, AISLE, y, flat, LOW + .2)
    _corner(m, s, NAVE, FRONT, 1, WALL - .3)
    c, d = (AISLE - .02, END), (AISLE - .02, HEAD)
    path = [(NAVE, END), c, d, (NAVE, HEAD)] if s > 0 else [(-NAVE, HEAD), (-d[0], d[1]), (-c[0], c[1]), (-NAVE, END)]
    mouldings.course(m, path[1:3], LOW - .25, .24, .16, tint=TRIM, back=.3)


def _corner(m, s, x, y, way, top):
    """A pier of long stones that clasps a corner."""
    lo, hi = sorted((s * (x + .16), s * (x - .5))), sorted((y + way * .16, y - way * .4))
    for z0, z1 in zip(cuts := np.linspace(.5, top, round(top / .75) + 1), cuts[1:]):
        box(m, "stone", (lo[0], hi[0], z0), (lo[1], hi[1], z1), bevel=.014, hide="b" if z1 == top else "tb", tint="#e9e1d0", vary=.05)
    box(m, "stone", (lo[0] - .06, hi[0] - .06, -1.), (lo[1] + .06, hi[1] + .06, .5), bevel=.03, hide="b", tint=TRIM)


def _aisle_end(m, s, y, way):
    """The narrow wall at either end of an aisle, its top as steep as the roof, with a coping on it. The one by the tower has the side door."""
    p, q = (s * NAVE, y), (s * AISLE, y)
    a, b = (q, p) if s * way > 0 else (p, q)
    wide, up = AISLE - NAVE, s * way > 0
    heads = (LOW + .25, HIGH + .25) if up else (HIGH + .25, LOW + .25)
    things = [(wide / 2, *_in_the_end(m, s, way))]
    stonework(m, a, b, [(0, 0), (wide, 0), (wide, heads[1]), (0, heads[0])], things, (.66, .55), 1.5)
    with m.along(a, b):
        tired(m, wide, LOW, holes=boxes(things), age=.45)
        beam(m, "stone", (-.12 * up, .16, heads[0] + .05), (wide + .12 * (not up), .16, heads[1] + .05), .5, .14, up=(0, 0, 1), bevel=.015, tint=TRIM)
    foot(m, [a, b], high=.6 if not (way > 0 and s > 0) else .1)
    with m.along(b, a):                                                         # its back, over the aisle's roof
        with m.at(0, -.36):
            panel(m, "stone", [(0, heads[1] - .55), (wide, heads[0] - .55), (wide, heads[0]), (0, heads[1])], tint=STONE)


def _in_the_end(m, s, way):
    """What is in such a wall, and how high it starts: doors on the side to the yard, glass on the other."""
    if s > 0:
        return (.12, side_door()) if way > 0 else (.3, side_door(1.05, 2.5))
    return (2.2, Glass(1.3, 3.3, scene(m, "anchor", 11, 27), .12)) if way > 0 else (1.9, Glass(1.3, 3.5, scene(m, "palm", 11, 29), .12))


def side_door(w=1.5, h=3.1):
    from .sol_church_tower import Gate
    return Gate(w, h, spring=h - w * .85)


def clerestory(m, s):
    """The nave's own wall over the aisle's roof, and its stretches beyond both ends of it."""
    ends = lambda p, q: [(s * NAVE, y) for y in ((p, q) if s > 0 else (q, p))]          # so that its outside is always the outside
    runs = [(END, HEAD, HIGH - .25), (BACK, END, 0), (HEAD, FRONT, 0)]
    for y0, y1, low in runs:
        a, b = ends(y0, y1)
        long, things = y1 - y0, [(y + 3 - y0 if s > 0 else y1 - y - 3, 9.2, Glass(.95, 1.75, PLAIN, .16, plain=True)) for y in PROPS[:5] if low]
        stonework(m, a, b, [(0, low), (long, low), (long, WALL), (0, WALL)], things, (.68, .56), 1.85, start=1)
        with m.along(a, b):
            bled(m, long, WALL - .36, round(long / 3), (.7, 2.))
            tired(m, long, WALL - .35, low or .6, boxes(things), .5)
        if low:
            with m.along(a, b):
                box(m, "seam", (.02, -.13, HIGH - .06), (long - .02, .0, HIGH + .1), bevel=.01, hide="f", tint="#8f9a95")          # lead, where the roof comes up against it
        else:
            foot(m, [a, b])
    a, b = ends(BACK, FRONT)
    mouldings.course(m, [a, b], WALL - .22, .22, .2, tint=TRIM, back=0)
    _dentils(m, a, b)


def _dentils(m, a, b):
    with m.along(a, b):
        for x in np.arange(.9, FRONT - BACK - .6, 1.2):
            box(m, "stone", (x - .11, -.17, WALL - .5), (x + .11, 0, WALL - .2), bevel=0, hide="ft", tint=TRIM, vary=.06)


def gables(m):
    """The east end with its great window, a ship under all sail nine metres high; and what shows of the other end on both sides of the tower."""
    wide = 2 * NAVE
    top = [(wide, WALL + .2), (NAVE, RIDGE + .45), (0, WALL + .2)]
    big = [(NAVE, 3., Glass(3.4, 8.9, scene(m, "ship", 21, 54, .8, .3, tall=.33, under="fish"), .16, lights=3, spring=5.9))]
    stonework(m, (-NAVE, BACK), (NAVE, BACK), [(0, 0), (wide, 0), *top], big, (.66, .55), 1.9)
    with m.along((-NAVE, BACK), (NAVE, BACK)):
        tired(m, wide, WALL, holes=boxes(big), age=.6)
        ramparts.buttress(m, .5, 0, 9.4, 1., 1., 3, tint=STONE, cap=TRIM), ramparts.buttress(m, wide - .5, 0, 9.4, 1., 1., 3, tint=STONE, cap=TRIM)
        wear.stain(m, "soot", NAVE, 15.9, 2.6, 2.2, .5, -.03)
    foot(m, [(-NAVE, BACK), (NAVE, BACK)])
    with m.along((NAVE, FRONT), (-NAVE, FRONT)):
        coursed(m, [(0, 0), (wide, 0), *top], [(NAVE - 4.3, -1, NAVE + 4.3, 30)], STONE, (.66, .55), 1.75, vary=.06, start=1)          # the tower hides the middle
        for x0, x1 in ((0, NAVE - 4.4), (NAVE + 4.4, wide)):
            with m.at(x0):
                tired(m, x1 - x0, WALL, age=.6)
    foot(m, [(NAVE, FRONT), (4.4, FRONT)]), foot(m, [(-4.4, FRONT), (-NAVE, FRONT)])
    for y, back in ((BACK, 1), (FRONT, -1)):
        _coping(m, y, back)
    with m.at(0, BACK + .2, RIDGE + .55):
        cross(m, 1.5, .16, .7, .62, "stone", TRIM, flare=.05)


def _coping(m, y, back):
    """The stones up a gable, a square block where they start, and the wall's inner face over the roof."""
    mid = y + back * .2
    for s in (-1, 1):
        beam(m, "stone", (s * (NAVE + .1), mid, WALL + .2), (0, mid, RIDGE + .55), .62, .18, up=(0, 0, 1), bevel=.02, cut=.9, tint=TRIM, vary=.03)
        box(m, "stone", (s * NAVE - .42, mid - .42, WALL - .3), (s * NAVE + .42, mid + .42, WALL + .75), bevel=.02, tint=TRIM)
        _spike(m, s * NAVE, mid, WALL + .75)
    a, b = ((NAVE, y + .42), (-NAVE, y + .42)) if back > 0 else ((-NAVE, y - .42), (NAVE, y - .42))
    with m.along(a, b):
        panel(m, "stone", [(0, WALL - .6), (2 * NAVE, WALL - .6), (2 * NAVE, WALL + .14), (NAVE, RIDGE + .49), (0, WALL + .14)], cut=1.4, tint=STONE)


def _spike(m, x, y, z):
    """A plain pinnacle for the corners of a gable: four small gables round a shaft, a steep point and a ball on it."""
    with m.at(x, y, z):
        box(m, "stone", (-.3, -.3, 0), (.3, .3, .16), bevel=.02, hide="b", tint=TRIM), box(m, "stone", (-.24, -.24, .16), (.24, .24, 1.), bevel=.015, hide="tb", tint=TRIM)
        for k in range(4):
            with m.at(z=-.004 * (k % 2), turn=90 * k):
                plate(m, "stone", [(-.27, .95), (.27, .95), (0, 1.4)], .055, y=-.3 + .003 * (k % 2), tint=TRIM)
        lathe(m, "stone", [(.335, .98), (.05, 2.12), (.11, 2.2), (.1, 2.3), (0, 2.36)], seg=4, limit=30, first=45, tint=TRIM)


# roofs --------------------------------------------------------------------------------------------------------------

def roof(m):
    """Copper, gone green; the newest sheets are still brown, and where thieves came for a stretch of it there is galvanised iron now."""
    over, y0, y1 = .42, BACK + .4, FRONT - .4
    e, z = NAVE + over, lambda x: RIDGE + .06 - STEEP * abs(x)
    p = lambda x, y: (x, y, z(x))
    right, left = [p(e, y0), p(e, y1), p(0, y1), p(0, y0)], [p(-e, y1), p(-e, y0), p(0, y0), p(0, y1)]
    for q, s in ((right, 1), (left, -1)):
        verdigris(m, q, .62)
        roofs.eaves(m, [q[0], q[1]], .2, tint="#8a7f6c", gutter="#8fae9f", closed=False, plain=True)
        xs = sorted((s * (NAVE - .02), s * e))
        floor(m, "stone", [(xs[0], y0), (xs[1], y0), (xs[1], y1), (xs[0], y1)], z(e) - .2, flip=True, cut=3., tint=TRIM)
        _box_ends(m, xs, (y0, y1), z(e) - .2, z)
        _stolen(m, q, s)
        _lean_to(m, s)
    roofs.cap(m, "copper", p(0, y0), p(0, y1), roofs.normal(left), roofs.normal(right), COPPER, wide=.2)


def verdigris(m, q, gap, long=2.6):
    """Old copper: standing seams, and sheets whose green drifts slowly over the slope, browner under the ridge where it is driest, paler where the rain runs off."""
    with roofs.laid(m, q) as flat:
        sheets.seam(m, flat, COPPER, gap, age=.1, plain=True, rusts=False)
        (x0, y0), (x1, y1) = flat.min(0), flat.max(0)
        stops, slow = np.linspace(x0 + .012, x1 - .012, max(1, round((x1 - x0 - .024) / gap)) + 1), m.dice.uniform(0, 6.3, 3)
        for k, (a, b) in enumerate(zip(stops + .012, stops[1:] - .012)):
            cuts = [y0, *np.arange(y0 + long * (.35 + .5 * (k % 2)) + m.rnd(-.15, .15), y1 - .4, long), y1 - .01]
            for low, high in zip(cuts, cuts[1:]):
                up, at = (low + high) / 2 / (y1 - y0), (a + b) / 2
                drift = .5 * np.sin(at * .33 + slow[0] + up * 2) + .5 * np.sin(at * .83 + slow[1] - up * 3) + m.dice.normal(0, .32)
                dry = np.clip(.16 + .62 * up ** 2 + .2 * drift, 0, .8)
                tone = (light("#86ad9c") * (1 - dry) + light("#76705a") * dry) * (1 + .09 * drift)
                m.quads("seam", [[(a, low, .0032), (b, low, .0032), (b, high, .0032), (a, high, .0032)]], tint=np.repeat(tone[None], 4, 0))
            m.quads("seam", [[(a, c - .007, .0055), (b, c - .007, .0055), (b, c + .008, .0055), (a, c + .008, .0055)] for c in cuts[1:-1]], tint="#4b5f56") if cuts[1:-1] else None
        for _ in range(round((x1 - x0) / 2.2)):
            high = (y1 - y0) * m.rnd(.45, .85)
            wear.stain(m, "drip", m.rnd(x0 + .5, x1 - .5), y1 - .05 - high / 2, m.rnd(.5, 1.3), high, m.rnd(.25, .5), .0068, m.pick(("#6a5a44", "#55625a")), flat=True)


def _stolen(m, q, s):
    """New sheets screwed over the old ones, high up on one side and low on the other."""
    with roofs.laid(m, q):
        x0, y0 = (23., .15) if s > 0 else (6., 4.4)
        for k in range(4 if s > 0 else 2):
            m.quads("seam", [[(x0 + .95 * k, y0, .05 + .004 * (k % 2)), (x0 + .95 * k + 1., y0, .05 + .004 * (k % 2)), (x0 + .95 * k + 1., y0 + 3.4, .05 + .004 * (k % 2)), (x0 + .95 * k, y0 + 3.4, .05 + .004 * (k % 2))]],
                    tint=m.pick(("#a7abaa", "#989e9d", "#9b978d")), vary=.06)
            box(m, "seam", (x0 + .95 * k, y0, 0), (x0 + .95 * k + 1., y0 + .012, .052), 0, hide="b")
        for x, y, w, h in ((8., 5., 1.4, 3.), (17., 3., 1.1, 3.6), (31., 5.5, 1.5, 3.2)):
            wear.stain(m, "drip", x, y, w, h, .5, .035, flat=True)


def _lean_to(m, s):
    """The aisle's roof against the nave's wall, and under its eave a row of stone corbels."""
    e, z = AISLE + .4, lambda x: HIGH - LEAN * (abs(x) - NAVE)
    y0, y1 = END + .34, HEAD - .34
    a, b = (y0, y1) if s > 0 else (y1, y0)
    q = [(s * e, a, z(e)), (s * e, b, z(e)), (s * NAVE, b, z(NAVE)), (s * NAVE, a, z(NAVE))]
    verdigris(m, q, .62)
    roofs.eaves(m, [q[0], q[1]], .17, tint="#8a7f6c", gutter="#8fae9f", closed=False, plain=True)
    xs = sorted((s * (AISLE - .02), s * e))
    floor(m, "stone", [(xs[0], y0), (xs[1], y0), (xs[1], y1), (xs[0], y1)], z(e) - .17, flip=True, cut=3., tint=TRIM)
    _box_ends(m, xs, (y0, y1), z(e) - .17, z)


def _box_ends(m, xs, ys, low, z):
    """What closes the hollow under an eave at both its ends."""
    a, b = xs
    for y, w in ((ys[0], -.004), (ys[1], .004)):
        q = [(a, y + w, low), (b, y + w, low), (b, y + w, z(b)), (a, y + w, z(a))]
        m.quads("stone", [q if w < 0 else q[::-1]], tint=TRIM)
