"""BIG FISH: a smokehouse clad in oil drums beaten flat, with a fish of old boards as long as a car standing on the edge of its roof."""
import math

import numpy as np

from parts import animals, fittings, furniture, props, rooftop, roofs, yard_more
from parts.doors import Door
from parts.wear import free, patches, stain
from shop.letters import flat, lay, moved, raised
from shop.mesh import net_normals
from shop.outline import clip, span
from shop.solids import beam, box, lathe, panel, plate, rod, tube

from . import shacks_kitchen as kitchen
from . import shacks_things as things
from .shacks_base import CLAD, DOOR, FLOOR, FRONT, HATCH, MIDDLE, SILL, THING, curve, deck, lean, step, wall

OUT = (0, -1, 0)
LEFT, RIGHT, BACK, LOW, HIGH = 3.9, -3.75, -3., 2.55, 3.42
DRUMS = ("#d9772b", "#4f93b0", "#d8a93a", "#3b6a8c", "#a8402c", "#e0d6bd", "#5c8f6a", "#8a4a28")
MENU = (("SMOKED MULLET", "11"), ("FISH DIP", "6"), ("SNAPPER", "14"), ("FRITTERS", "7"), ("CONCH SALAD", "9"), ("COLD BEER", "4"))


def drums(m, shape, holes, tint=None, age=.6, long=1.8, high=.88):
    """A wall of oil drums cut open and beaten flat: each sheet with its two hoops still in it, its own paint, and rust from every nail."""
    shape = np.asarray(shape, float)
    low, wide = shape[:, 1].min(), shape[:, 0].max()
    for k, z in enumerate(np.arange(low, shape[:, 1].max() - .05, high - .07)):
        x, j = -m.rnd(0, 1.2), 0
        while x < wide:
            w = long * m.rnd(.78, 1.04)
            _flattened(m, shape, holes, (x, x + w, z - m.rnd(0, .03), z + high), -.006 - .004 * (k % 2) - .002 * (j % 2) - m.rnd(0, .0008), .02 if j % 2 else .11)
            x, j = x + w - m.rnd(.03, .1), j + 1
    patches(m, "rustspots", 0, wide, low, shape[:, 1].min() + 2.2, age * .45, y=-.0165, holes=holes, cut=.8, big=.7)


CLAD["drums"] = drums


def _flattened(m, shape, holes, size, y, short):
    """One flattened drum: a sheet, its hoops, which end `short` of its sides where the next sheet lies over them, and what runs down it."""
    x0, x1, z0, z1 = size
    piece = clip(np.array([(x0, z0), (x1, z0 + m.rnd(-.02, .02)), (x1, z1), (x0, z1)]), shape)
    if _sliver(piece):
        return
    paint, near = m.pick(DRUMS), [s for s in holes if s[1] < z1 and s[3] > z0]
    _sheet(m, piece, holes, near, y, paint)
    a, b = piece[:, 0].min() + .02, piece[:, 0].max() - .02
    roof = min(span(shape[:, ::-1], x)[1] for x in (a, b))
    _hoops(m, a + short - .02, b - short + .02, z0, y, roof, near, paint)
    for x in (a + .04, b - .04) if z1 < roof and not near else ():
        stain(m, "rustrun", x, z1 - .03, .1, m.rnd(.25, .7), .9, y=y)


def _sliver(piece):
    """Whether nothing worth a sheet is left of it: at the wall's end the one before lies there anyway."""
    return len(piece) < 3 or np.ptp(piece[:, 0]) < .03


def _sheet(m, piece, holes, near, y, paint):
    """The tin itself, as uneven as the hammer left it: dents of up to 18 mm between its hoops, lit as if they were deeper, for flat light shows nothing of them.
    A sheet that a slanting roof cuts off stays flat."""
    if len(piece) != 4:
        panel(m, "steel", piece, holes, y, 2., upright=True, tint=paint, vary=.08)
        return
    piece = piece[np.argsort(piece[:, 0])]
    (a, d), (b, c) = (side[np.argsort(side[:, 1])] for side in (piece[:2], piece[2:]))
    xs = _folds(a[0], b[0], (.08, .22, .4, .6, .78, .92), [v for s in near for v in (s[0], s[2])])
    u, v = np.meshgrid(xs, _folds(max(a[1], b[1]), min(c[1], d[1]), (.125, .3, .5, .7, .875), [v for s in near for v in (s[1], s[3])]))
    v[0], v[-1] = np.interp(xs, (a[0], b[0]), (a[1], b[1])), np.interp(xs, (a[0], b[0]), (d[1], c[1]))
    deep = m.dice.uniform(0, .018, u.shape) * _gives(u, v, near)
    net = lambda more: np.stack([u, y + deep * more, v], -1)
    x, z = (u[:-1, :-1] + u[1:, 1:]) / 2, (v[:-1, :-1] + v[1:, 1:]) / 2
    there = np.ones(x.shape, bool)
    for s in near:
        there &= ~((s[0] < x) & (x < s[2]) & (s[1] < z) & (z < s[3]))
    k, over = (np.arange(u.size).reshape(u.shape)[:-1, :-1])[there], len(xs)
    m.put("steel", net(1), np.concatenate([np.stack([k, k + 1, k + over + 1], -1), np.stack([k, k + over + 1, k + over], -1)]), net_normals(net(4)), tint=paint, vary=.08)


def _folds(lo, hi, parts, must):
    """The lines a dented sheet is folded along from lo to hi: at these parts of the way, and at the edges of a hole."""
    must = sorted({v for v in must if lo + .01 < v < hi - .01})
    return np.array(sorted([lo, hi, *must, *(v for v in lo + (hi - lo) * np.array(parts) if all(abs(v - w) > .05 for w in must))]))


def _gives(u, v, near):
    """How much of a dent each place takes: none at the sheet's edges, where the next one lies on it, and none beside a hole."""
    inside = lambda w: np.clip((np.minimum(w - w.min(), w.max() - w) - .12) / .15, 0, 1)
    out = inside(u) * inside(v)
    for s in near:
        off = np.hypot(np.maximum(0, np.maximum(s[0] - u, u - s[2])), np.maximum(0, np.maximum(s[1] - v, v - s[3])))
        out = out * np.clip((off - .04) / .2, 0, 1)
    return out


def _hoops(m, a, b, z0, y, roof, near, paint):
    """What the two rings round a drum have become: ribs across the sheet, broken where there is a hole."""
    for h in (z0 + .29, z0 + .58):
        for p, q in free(a, b, [(s[0] - .03, s[2] + .03) for s in near if s[1] < h < s[3]]) if h < roof - .05 else ():
            beam(m, "steel", (p, y - .004, h), (q, y - .004, h), .026, .016, up=OUT, bevel=.005, cut=9, end="none", hide="b", tint=paint)


def lid(m, x, z, paint, r=.285):
    """The lid of a drum nailed over a hole, its two bungs still in."""
    with m.at(x, -.024, z, turn=0, tip=90), m.at(turn=m.rnd(0, 360)):
        lathe(m, "steel", [(r, -.02), (r, .022), (r - .018, .024), (r - .024, .01), (0, .01)], seg=18, limit=50, tint=paint)
        for u, s in ((.17, .035), (-.19, .022)):
            lathe(m, "steel", [(s, .01), (s, .022), (0, .022)], u, 0, 0, 7, tint="silver")


def draw(m):
    deck(m, RIGHT, LEFT, BACK, age=.85, rim="dock")
    step(m, .2, 2.1, "blocks")
    look = dict(clad="drums", trim="navy")
    wall(m, (LEFT, BACK), (LEFT, FRONT), LOW, HIGH, **look)
    wall(m, (RIGHT, FRONT), (RIGHT, BACK), HIGH, LOW, **look)
    wall(m, (RIGHT, BACK), (LEFT, BACK), LOW, things=[(5.4, 0, Door(.9, 2., "plank", "#a8402c", trim="#e0d6bd"))], **look)
    front(m)
    slope = lean(m, RIGHT, LEFT, BACK, LOW, HIGH, roofs.Style("crimp", tint="#a79d8c", trim="navy", under="tan", age=.9, open_=True), over=.3)
    rooftop.spread(m, slope, "crimp", ["patch", "mess"], edge=.5, avoid=[(1.75, 1.5, 1.4, 2.4)])
    with roofs.laid(m, slope), m.at(1.75, 1.95, 0, turn=180, tip=11.7):
        rooftop.stack(m, kind="drum", slope=11.7, on="crimp", fall=1.9)
    with m.at(0, FRONT + .32, HIGH + .2):
        fish(m)
    on_the_sides(m)
    on_the_deck(m)
    behind(m)


# the front ----------------------------------------------------------------------------------------------------

def front(m):
    hx, dx = LEFT - MIDDLE, LEFT - DOOR
    w, h = HATCH
    u = THING(w, h, kitchen.hatch, back=[(kitchen.shelf, -2.5, -1.5, dict(rows=(kitchen.tins, kitchen.bottles, kitchen.tins))), (smoked, -1.35, .35), (kitchen.fryer, .5, 1.5, dict(baskets=1, hood="#8b8f8c")), (kitchen.fridge, 1.7, 2.45, dict(tint="#d9772b"))],
              wall="#7fa9b4", dado="navy", trim="navy", top=("bare", "#b99d78"), legs="post", leg="navy", lamps=(kitchen.pendants(-1.5, .2, 1.6, tint="#d8a93a", r=.17),), goods=(_counter,), flap=_flap)
    wall(m, (LEFT, FRONT), (RIGHT, FRONT), HIGH, things=[(hx, SILL, u), (dx, 0, Door(1.1, 2.04, "plank", "navy", trim="#d8a93a"))], clad="drums", trim="navy")
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        for k, x in enumerate(np.linspace(hx - 1.92, hx + 1.92, 6)):
            lid(m, x, FLOOR + .43, ("#d8a93a", "#4f93b0", "#e0d6bd", "#a8402c", "#5c8f6a", "#d9772b")[k])
        _tin_menu(m, 7.14, 1.72)


def _flap(m):
    """Three drums' worth of tin on a frame of poles, held up by two more."""
    w, h = HATCH

    def draw(m):
        for k, paint in enumerate(("#4f93b0", "#d8a93a", "#a8402c")):
            _tin(m, -w / 2 - .05 + (w + .1) * k / 3, -w / 2 - .05 + (w + .1) * (k + 1.02) / 3, h + .12, -.02 - .004 * k, paint)
        for z in (-h - .11, -.55, -.08):
            rod(m, "bare", (-w / 2 - .1, .02, z), (w / 2 + .12, .02, z + m.rnd(-.02, .02)), .026, 6, tint="tan")
    kitchen.raised(m, w, h, 100, draw, props="none")
    for x in (-w / 2 + .1, w / 2 - .08):
        rod(m, "bare", (x, -.5, -.03), (x + .02, -1.2, h + .2), .024, 6, tint="tan")


def _tin(m, a, b, long, y, paint):
    """One sheet of the flap, hanging: its painted side, its bare side, its edges, and the ribs that were hoops."""
    piece = [(a, -long + m.rnd(-.03, .03)), (b, -long + m.rnd(-.03, .03)), (b, .02), (a, .02)]
    for flip, tone in ((False, paint), (True, "#8d8a80")):
        panel(m, "steel", piece, (), y + .003 * flip, 2., flip=flip, upright=True, tint=tone)
    m.quads("steel", [[(piece[i][0], y + .003 * e, piece[i][1]) for i, e in ((p, 0), (p, 1), (q, 1), (q, 0))] for p, q in ((0, 1), (1, 2), (3, 0))], tint=paint)
    for z in (-.45, -.9):
        beam(m, "steel", (a + .03, y - .004, z), (b - .03, y - .004, z), .026, .014, up=OUT, bevel=.004, cut=9, end="none", hide="b", tint=paint)


def _counter(m):
    things.spread(m, [(-1.95, things.tips), (-1.5, things.beer), (-1.38, things.beer, dict(tint="#23402a")), (-.9, things.sauces, dict(inks=("#7a1a10", "#c9501e", "#3c1a10"))), (-.3, _plank_of_fish), (.55, things.napkins), (1.05, things.limes, dict(bowl="#4f93b0")),
                      (1.6, things.boat, dict(turn=14, tint="#3b6a8c")), (2., things.eggs)])


def _plank_of_fish(m, x, y):
    """A smoked mullet on a board, split open."""
    box(m, "varnish", (x - .24, y - .1, 0), (x + .24, y + .1, .025), bevel=.006, hide="b")
    with m.at(x, y, .05):
        _mullet(m, 1., "#a8672a")


def _mullet(m, size=1., tint="#b0722f"):
    """A smoked fish along x, its tail to +x."""
    tube(m, "smooth", np.array([(-.2, 0, 0), (-.16, 0, 0), (-.04, 0, 0), (.08, 0, 0), (.14, 0, 0)]) * size, np.array((.008, .035, .046, .026, .012)) * size, 6, tint=tint, vary=.08)
    for s in (-1, 1):
        m.quads("smooth", [[(.13 * size, 0, -.006), (.2 * size, 0, s * .05 * size), (.17 * size, 0, 0), (.13 * size, 0, .006)][::s], [(.13 * size, 0, -.006), (.2 * size, 0, s * .05 * size), (.17 * size, 0, 0), (.13 * size, 0, .006)][::-s]], tint=tint)


def smoked(m, x0, x1):
    """Two poles of smoked fish hung over a slow fire, and the soot they have left on the wall."""
    m.quads("brick", [[(x0, -.006, kitchen.LOW), (x1, -.006, kitchen.LOW), (x1, -.006, 1.35), (x0, -.006, 1.35)]], tint="#a5938a")
    stain(m, "soot", (x0 + x1) / 2, 1.3, (x1 - x0) * .9, 1.6, .9, y=-.008)
    box(m, "brick", (x0, -.5, kitchen.LOW), (x1, -.01, -.2), bevel=0, hide="bf")
    m.quads("smooth", [[(x0 + .1, -.42, -.19), (x1 - .1, -.42, -.19), (x1 - .1, -.1, -.19), (x0 + .1, -.1, -.19)]], tint="#e2561c")
    for z, y in ((1.02, -.2), (.5, -.34)):
        rod(m, "bare", (x0, y, z), (x1, y, z), .018, 6, tint="tan")
        for x in np.arange(x0 + .12, x1 - .05, .19):
            with m.at(x, y, z - .24, lean=90 + m.rnd(-5, 5), turn=m.rnd(-25, 25)):
                _mullet(m, 1.05, m.pick(("#b0722f", "#9a5a22", "#c0833a")))


def _tin_menu(m, x, z):
    """What there is, in white on a sheet of blue tin."""
    w, h = .66, 1.42
    box(m, "steel", (x - w / 2, -.042, z - h / 2), (x + w / 2, -.034, z + h / 2), bevel=0, hide="f", tint="navy")
    with m.at(x, -.0425, z):
        things.written(m, [("WE HAVE", "")], w - .1, h / 2 - .03, .1, .17, "marker", "#d8a93a", y=-.001, stuff="paint")
        things.written(m, MENU, w - .08, h / 2 - .24, .085, .185, "marker", "white", "#d8a93a", y=-.001, stuff="paint")


# the fish -----------------------------------------------------------------------------------------------------

LENGTH, TALL = 5.7, 1.62
BACKLINE = [(0, .74), (.5, 1.14), (1.3, 1.5), (2.2, TALL), (3.2, 1.46), (4.1, 1.06), (4.72, .9)]
BELLYLINE = [(0, .74), (.34, .46), (1.2, .12), (2.2, .0), (3.3, .2), (4.1, .58), (4.72, .68)]
ROWS = ("#e9dfc2", "#e9dfc2", "#efd9a0", "#efd9a0", "#efd9a0", "#4f93b0", "#3b6a8c", "navy", "navy")


def fish(m):
    """Nine rows of boards sawn to the shape of a fish, a fan of boards for a tail, a drum's lid for an eye, and legs that hold it against the wind."""
    with m.along((LENGTH / 2, 0), (-LENGTH / 2, 0)):
        high = TALL / len(ROWS)
        boards = [board for k, paint in enumerate(ROWS) for board in _row(m, k * high, (k + 1) * high, paint)]
        _tail(m)
        _spikes(m)
        _face(m)
        words = lay("BIG FISH", "heavy", fit=(2.95, .66), fine=.018)
        air = [np.array([(0, -1), (LENGTH, -1), (LENGTH, 2), (0, 2)]), *(board[::-1] for board in boards)]          # no paint where there is no board: one sees it from behind
        flat(m, "paint", [("navy", moved(words, 2.84, .66)), ("-", [air])], -.034)
        raised(m, "gloss", moved(words, 2.8, .7), .06, -.034, "#c03a24", edge="#701c12", back=True, loose=.5)
        for x in (1.1, 2.6, 4.):
            beam(m, "bare", (x, .03, -.25), (x, .03, TALL - .25), .09, .05, up=(0, 1, 0), bevel=.004, tint="tan")
            beam(m, "bare", (x, .05, TALL - .45), (x, 1.15, -.38), .07, .07, bevel=.004, tint="tan")
        for z in (.35, 1.1):
            beam(m, "bare", (.7, .09, z), (4.4, .09, z), .08, .04, up=(0, 1, 0), bevel=.004, tint="tan")


def _ends(z):
    """Where the body starts and stops at a height."""
    front = np.array([(x, y) for x, y in BACKLINE]), np.array([(x, y) for x, y in BELLYLINE])
    upper = z >= .74
    line = curve(front[0] if upper else front[1], 60)
    turn = line[:, 1].argmax() if upper else line[:, 1].argmin()                                   # the top of the back, the bottom of the belly
    nose = line[np.abs(line[:turn + 1, 1] - z).argmin(), 0]
    back = turn + np.abs(line[turn:, 1] - z).argmin()
    return nose, max(line[back, 0], nose + .1)


def _row(m, z0, z1, paint):
    """One board of the body, its ends sawn to the curve; in two lengths where there is room for a joint between the slanting ends. Gives their corners."""
    (a, b), (c, d) = _ends(z0 + .01), _ends(z1 - .01)
    joint = (a + b) / 2 + m.rnd(-.6, .6)
    whole = not max(a, c) + .05 < joint < min(b, d) - .05
    boards = []
    for left, right in (([a, c], [b, d]),) if whole else (([a, c], [joint, joint]), ([joint + .005, joint + .005], [b, d])):
        boards.append(np.array([(left[0], z0 + .003), (right[0], z0 + .003), (right[1], z1 - .003), (left[1], z1 - .003)]))
        plate(m, "paint", boards[-1], .026, y=-.026 - m.rnd(0, .006), tint=paint, vary=.09)
    return boards


def _tail(m):
    """The fan: seven boards from the root of the tail out."""
    for k, t in enumerate(np.linspace(-38, 38, 7)):
        a, long = math.radians(t), .98 - .2 * math.cos(math.radians(t * 2.2))
        root, way = np.array([4.62, .79 + .035 * (k - 3)]), np.array([math.cos(a), math.sin(a)])
        side = np.array([-way[1], way[0]])
        line = [root - side * .05, root + way * long - side * .1, root + way * (long + .06) + side * .02, root + way * long + side * .1, root + side * .05]
        plate(m, "paint", line, .024, y=-.02 - .006 * (k % 2) - .012, tint=("#d9772b", "#a8402c")[k % 2], vary=.08)


def _spikes(m):
    """Its back fin, orange pickets; and the two fins below."""
    line = curve(BACKLINE, 40)
    for x in np.arange(1.35, 3.6, .25):
        z = np.interp(x, line[:, 0], line[:, 1])
        tall = .34 - .07 * abs(x - 2.1)
        plate(m, "paint", [(x - .1, z - .12), (x + .1, z - .12), (x + .17, z + tall * .9), (x + .1, z + tall)], .022, y=.0, tint="#d9772b", vary=.1)
    plate(m, "paint", [(2., .05), (2.5, .1), (2.8, -.24), (2.35, -.2)][::1], .022, y=.0, tint="#d9772b")
    for k in range(4):
        with m.at(1.42, -.05, .5, lean=-28 - 13 * k):
            box(m, "paint", (0, -.018 - .004 * (k % 2), -.05), (.62 - .06 * k, 0, .05), bevel=.004, tint=("#d9772b", "#a8402c")[k % 2])


def _face(m):
    """A drum's lid for an eye, a row of teeth, and the gill in two strokes."""
    with m.at(.78, -.032, .98, tip=90):
        lathe(m, "steel", [(.2, 0), (.2, .03), (.17, .035), (.165, .015), (0, .015)], seg=18, limit=50, tint="white")
        lathe(m, "gloss", [(.1, .015), (.09, .05), (0, .065)], .02, .0, 0, 12, limit=60, tint="black")
        lathe(m, "gloss", [(.03, .055), (0, .075)], -.02, .035, 0, 7, limit=60, tint="white")
    mouth = np.array([(.0, .74), (.42, .55), (.86, .56), (.84, .6), (.44, .64), (.16, .76)])
    teeth = [np.array([(x, z), (x + .08, z - .004), (x + .05, z - .075)]) for x, z in ((.3, .66), (.42, .635), (.54, .625), (.66, .615))]
    gill = [curve([(1.3 + k, 1.28), (1.16 + k, .95), (1.2 + k, .6), (1.34 + k, .34)], 9) for k in (0, .09)]
    strokes = [np.concatenate([g, (g + (.035, 0))[::-1]]) for g in gill]
    flat(m, "paint", [("#701c12", [[mouth]]), ("white", [[t] for t in teeth]), ("navy", [[s] for s in strokes])], -.036)


# around it ----------------------------------------------------------------------------------------------------

def on_the_sides(m):
    """Stencilled on the wall the alley sees, and what the wind rattles on the other one."""
    with m.along((LEFT, BACK), (LEFT, FRONT)):
        words = lay("SMOKED|OVER|BUTTONWOOD", "stencil", fit=(2.9, 1.25), lead=1.4, fine=.025)
        field = np.array([(.5, .98), (1.6, 1.), (3.66, .97), (3.7, 1.7), (3.66, 2.46), (2., 2.44), (.52, 2.47), (.47, 1.7)])
        plate(m, "ply", field, .014, y=-.05, tint="tan")
        flat(m, "wallpaint", [("navy", [[field * .995 + (.0104, .0086)]]), ("white", moved(words, 2.08, 1.72))], -.0512, fade=.95)
        lid(m, 3.72, .74, "#d8a93a")
    with m.along((RIGHT, FRONT), (RIGHT, BACK)):
        for x, z, paint in ((1., 1.2, "#e0d6bd"), (1.75, 1.9, "#a8402c"), (2.8, 1.5, "#5c8f6a"), (3.5, 2.05, "#d8a93a")):
            lid(m, x, z, paint)
        things.poster(m, 2.35, .74, 1.3, .66, (("GONE", "marker", .2, "#a8402c"), ("FISHIN'", "marker", .2, "#a8402c")), tint="white", lean=-3, y=-.05, stuff="paint")


def on_the_deck(m):
    furniture.barbecue(m, 3.25, 3.25, FLOOR, turn=-28, kind="drum", tint="#55504a")
    _lip(m, .286, .436)
    for x in (-2.56, -1.28, 0, 1.28):
        with m.at(x, 2.3 + m.rnd(-.05, .05), FLOOR, turn=m.rnd(0, 360)):
            _half_drum(m, m.pick(DRUMS[:6]))
    for x, y, paint in ((-2.95, 3.2, "#3b6a8c"), (-1.45, 3.42, "#d9772b")):
        things.drum_table(m, x, y, FLOOR, paint)
    with m.at(-2.95, 3.2, FLOOR + .93):
        things.beer(m, .1, .1), things.beer(m, -.12, .14, "#23402a"), things.boat(m, 0, -.15, 50, "#3b6a8c")
    things.hurricane(m, -1.45, 3.42, FLOOR + 1.26, "#d9772b")
    _tub(m, -3.3, 1.72)
    with m.along((LEFT, FRONT), (RIGHT, FRONT)):
        fittings.floodlight(m, .5, 0, 3.05)
    for x in (2.2, 2.45):
        beam(m, "bare", (x, 3.55, FLOOR + .05), (x + .1, 3.1, FLOOR + .08), .09, .09, bevel=.01, tint="tan")


def _lip(m, r, half):
    """A rod bent round the edge of the grill's open lid."""
    with m.at(3.25, 3.25, FLOOR, turn=-28), m.at(0, -.29, .852, tip=78), m.at(0, .29, 0, lean=90):
        for s in (-1, 1):
            rod(m, "rust", (0, -r, s * half), (0, r, s * half), .009, 5), rod(m, "rust", (0, s * r, -half), (0, s * r, half), .009, 5)


def _half_drum(m, paint):
    """A stool made of a pail welded to a pipe and a tractor's seat of drum tin."""
    lathe(m, "steel", [(.15, 0), (.15, .03), (.045, .06), (.04, .6), (.13, .64)], seg=9, limit=50, tint="charcoal")
    lathe(m, "steel", [(.13, .64), (.19, .665), (.2, .7), (.185, .7), (.12, .68), (0, .675)], seg=14, limit=50, tint=paint)


def _tub(m, x, y):
    """A tin bath of ice with bottles up to their necks in it."""
    lathe(m, "zinc", [(.24, 0), (.31, .3), (.325, .31), (.31, .32), (.3, .3), (.285, .24)], x, y, FLOOR, 16, limit=50, tint="silver")
    s, t = np.meshgrid(np.linspace(0, 2 * math.pi, 13), np.linspace(1, 0, 4))
    m.grid("gloss", np.stack([x + .292 * t * np.cos(s), y + .292 * t * np.sin(s), FLOOR + .27 + .05 * (1 - t) + m.dice.uniform(-.018, .018, t.shape) * (t < 1)], -1)[:, :], tint="#dfeaf0")
    for k in range(8):
        a, far = k * 2.4, .07 + .15 * math.sqrt(k / 8)
        with m.at(x + far * math.cos(a), y + far * math.sin(a), FLOOR + .2, tip=m.rnd(-22, 22), lean=m.rnd(-22, 22)):
            lathe(m, "plastic", [(.031, 0), (.031, .07), (.012, .13), (.012, .18), (0, .18)], 0, 0, 0, 7, limit=60, tint=m.pick(("#4a2a10", "#23402a", "#4a2a10")))


def behind(m):
    """Rain off the roof into a drum, buttonwood for the fire, a table to clean fish on and somebody who waits for the rest of it."""
    gutter = BACK - .34
    with m.at(0, gutter, 2.42):
        rod(m, "zinc", (RIGHT - .1, 0, 0), (LEFT + .1, 0, -.05), .055, 7, tint="silver")
    tube(m, "zinc", [(3.5, gutter, 2.37), (3.5, gutter, 2.2), (3.5, -3.56, 1.96), (3.5, -3.56, 1.2)], .036, 7, tint="silver")
    beam(m, "zinc", (3.5, -3.56, 1.6), (3.5, BACK - .02, 1.6), .03, .008, tint="silver")
    animals.pelican(m, 2.84, -3.66, FLOOR + .875, 215)
    with m.along((RIGHT, BACK), (LEFT, BACK)):
        fittings.bulkhead(m, 4.62, 0, 2.18, cage=False)
        things.poster(m, 4.45, 1.55, .5, .42, (("KNOCK", "marker", .13, "#a8402c"), ("LOUD", "marker", .13, "#a8402c")), "#e0d6bd", 3, y=-.045, stuff="paint")
    for x, y, paint in ((3.5, -3.62, "#4f93b0"), (2.84, -3.66, "#8a4a28")):
        yard_more.drum(m, x, y, FLOOR, paint, fill="water" if x > 3 else None)
    _logs(m, -3.45, -3.55, 1.7)
    with m.at(.15, -3.62, FLOOR):
        box(m, "zinc", (-.7, -.26, .84), (.7, .26, .88), bevel=.006, tint="silver")
        for x in (-.62, .62):
            for y in (-.2, .2):
                beam(m, "bare", (x, y, 0), (x, y, .84), .06, .06, bevel=0, end="none", tint="tan")
        with m.at(-.1, 0, .88):
            things.board(m, 0, 0, -6, w=.6, d=.3, top="varnish", tint=None)
            _mullet(m, 1.5, "#8fa3a8")
        props.pail(m, .3, 0, 0, tint="white", full="#a84a3a")


def _logs(m, x, y, wide, rows=4, r=.07):
    """Buttonwood, cut and stacked between two stakes."""
    for k in range(rows):
        for u in np.arange(x + r + (k % 2) * r, x + wide - r, r * 2.05):
            rod(m, "bare", (u, y - .28 + m.rnd(-.03, .03), FLOOR + r + k * r * 1.78), (u, y + .28 + m.rnd(-.03, .03), FLOOR + r + k * r * 1.78), r * m.rnd(.85, 1.02), 7, tint=m.pick(("#9a8468", "#85705a", "#a8957a")))
    for u in (x - .02, x + wide + .03):
        beam(m, "bare", (u, y, FLOOR - .05), (u, y, FLOOR + .75), .06, .06, bevel=.005, tint="tan")
