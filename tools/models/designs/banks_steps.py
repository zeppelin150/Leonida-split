"""Coral Fidelity's tower, 1994: four steps of sea-green glass climbing to a shaft of green marble, a garden on every step.

The gardens were on the brochure. Nobody has cut them back since, and the lowest one has started on the windows of the floor below.
"""
import math

import numpy as np

from parts import fittings, furniture, gardens, hulls, modern, plants, props, rooms, steel_more, walls, wear  # noqa: F401  (hulls brings teak)
from shop.solids import box, floor, lathe, panel, rod, tube

from .banks_back import louvres, service, smokers, transformer
from .banks_blind import downpipe
from .banks_bronze import seafan
from .banks_glass import SEA, Skin, frame, pane, wall
from .banks_roof import plant, rail
from .banks_shell import apron, belt, cladding, lifts, lobby, name, reception, reveal, script, settee
from .banks_street import dome, front, planter, revolving, sheet
from .banks_terrace import grow, palm, spill, trough

FRONT, BACK, LEFT, CUT, STOREY = 9., -9., -10.3, 3.2, 3.2
SX0, SY0, SX1, SY1, STOP = -10.6, 3.9, -7.2, 9.6, 28.6                     # the marble shaft
STAGES = [(10.3, 6., 3), (7.1, 15.6, 1), (3.9, 18.8, 1), (.7, 22., 1)]     # where each step ends on the right, its foot, its floors
ROOF = 25.2
FX, FY, FTOP = 10.6, 9.3, 6.                                               # the marble foot
GREEN, CREAM, SILVER, CANVAS, GILT = "#2c4a3f", "#e6dec9", "#c3cbc8", "#17493a", "#d9b05f"     # brass rubbed every morning is paler than gold
SKIN = Skin(SEA, "#3d7068", "steel", SILVER, .06, 0., .05, .06, .3)


def steps(m):
    """The whole building."""
    apron(m, 11.1, 11.05, tint="#cfc9ba")
    _shaft(m)
    _stages(m)
    _gardens(m)
    _top(m)
    _foot(m)
    _hall(m)
    _canopy(m)
    _cubes(m)
    _sides(m)
    _yard(m)


# the tower ----------------------------------------------------------------------------------------------------

def _plan(right):
    """A step's walls in plan from the shaft round to the shaft: left, back, right, the cut corner, front."""
    return [(LEFT, SY0), (LEFT, BACK), (right, BACK), (right, FRONT - CUT), (right - CUT, FRONT), (SX1, FRONT)]


def _marble(m, w, z0, z1, holes=(), ends=(1, 1)):
    cladding(m, w, z0, z1, holes, 1.45, .92, "marble", GREEN, .04, .008, 0., .07, "#1d2a25", (.8, .8), ends)


def _shaft(m):
    """Green marble from the pavement to the sky, the firm's sea fan at the top of it with a light behind."""
    for a, b, z0, z1, ends in (((SX1, SY1), (SX0, SY1), .05, STOP, (1, 1)), ((SX0, SY1), (SX0, SY0), .05, STOP, (1, 1)), ((SX0, SY0), (LEFT + .05, SY0), .05, ROOF, (1, 0)),
                               ((SX0, SY0), (SX1, SY0), ROOF, STOP, (1, 1)), ((SX1, FRONT - .05), (SX1, SY1), .05, ROOF, (0, 1)), ((SX1, SY0), (SX1, SY1), ROOF, STOP, (1, 1))):
        with m.along(a, b):
            _marble(m, math.dist(a, b), z0, z1, ends=ends)
            wear.band(m, "streaks", 0, math.dist(a, b), STOP - .1, 1.6, .4, -.045)
    belt(m, "steel", [(SX1, SY0), (SX1, SY1), (SX0, SY1), (SX0, SY0)], STOP - .02, STOP + .1, .08, .3, SILVER, closed=True, inner=.12, cut=3.)
    floor(m, "cement", [(SX0, SY0), (SX1, SY0), (SX1, SY1), (SX0, SY1)], STOP + .02, cut=2.)
    with m.along((SX0, SY1), (SX0, SY0)):                                   # a window to every lift landing
        for z in STOREY * np.arange(6) + 7.1:
            hole = (2.5, z, 3.1, z + 1.9)
            modern.bars(m, "brass", [(hole[0] - .06, z - .06, hole[2] + .06, z), (hole[0] - .06, hole[3], hole[2] + .06, hole[3] + .06), (hole[0] - .06, z, hole[0], hole[3]), (hole[2], z, hole[2] + .06, hole[3])], -.1, -.03, tint=GILT)
            pane(m, rooms.cell(m, m.pick(("dark", "blind", "glow"))), *hole, hole, -.046, 1., SKIN.glass)
            wear.stain(m, "drip", 2.75, z - .08, .6, 1.2, .5, -.045)
    with m.along((SX1, SY1), (SX0, SY1)):
        seafan(m, 1.7, 25.3, 1.75, "steel", "#e9ecea", -.17)
        seafan(m, 1.7, 25.3, 1.72, "neon_aqua", None, -.09)
        for z in (9.2, 24.2):
            box(m, "brass", (-.05, -.055, z), (3.45, -.03, z + .07), 0, 2., "f", tint=GILT)
        box(m, "brass", (.85, -.075, 1.15), (2.55, -.04, 2.15), .004, 1., "f", tint=GILT)
        for text, high, z in (("CORAL FIDELITY", .14, 1.92), ("PRIVATE BANKING", .075, 1.66), ("BY APPOINTMENT", .05, 1.5), ("WHICH YOU DO NOT HAVE", .035, 1.35)):
            script(m, text, high, 1.7, z, -.0765, "roman", "#33261a", fit=(1.5, high * 1.2))
        dome(m, 3.0, 3.6, -.04, tint="charcoal")


def _stages(m):
    """Glass on every side, doors to the floor where there is a garden to walk out to, a silver blade over every row of windows."""
    for right, foot, n in STAGES:
        path, levels = _plan(right), foot + STOREY * np.arange(n)
        for k, (a, b) in enumerate(zip(path, path[1:])):
            sill = .2 if k in (2, 3) and n == 1 else .9
            with m.along(a, b):
                _storeys(m, math.dist(a, b), [(z, z + sill, z + 2.7, z + STOREY) for z in levels], k)
        for x, y in path[1:-1]:
            lathe(m, "steel", [(.07, foot), (.07, foot + STOREY * n)], x, y, seg=8, tint=SILVER)
        for z in levels:
            belt(m, "steel", path, z + 2.78, z + 2.84, .46, .02, SILVER, cut=4.)


def _storeys(m, w, floors, side):
    """One side of a step. At the back a column of grilles lets the machines on every floor breathe."""
    n, vent = max(2, round(w / 1.62)), 2 if side == 1 else None
    wall(m, w, n, floors, SKIN, "work" if side % 2 else "tower", skip=[(vent, k) for k in range(len(floors))], askew=(4, 1) if side == 4 and len(floors) > 1 else None)
    for z, sill, _, _ in floors:
        wear.band(m, "streaks", .2, w - .2, sill, .8, .35, -.008)
        if vent:
            louvres(m, vent * w / n + .08, z + .1, (vent + 1) * w / n - .08, z + STOREY, -.03, "#8fa39b", .15, .12)


def _gardens(m):
    """One garden a step. The lowest has got out of hand, the next has loungers, the third a hammock."""
    beds = (("fern", "croton", "ti", "schefflera"), ("croton", "hibiscus", "snake"), ("buttonwood", "agave", "grass"))
    hangs = (("ivy", "vine", "fern", "ivy"), ("magenta", "magenta", "vine"), ("white", "vine", "orange"))
    floors = (("paving", "#d9d2c2"), ("teak", None), ("saltillo", None))
    for k, ((right, _, _), (inner, z, _)) in enumerate(zip(STAGES, STAGES[1:])):
        path = [(inner + .05, BACK), (right, BACK), (right, FRONT - CUT), (right - CUT, FRONT), (inner - CUT - .05, FRONT)]
        stuff, tint = floors[k]
        floor(m, stuff, [(inner, BACK), (right, BACK), (right, FRONT - CUT), (inner, FRONT - CUT)], z + .02, cut=1.6, tint=tint)
        floor(m, stuff, [(inner, FRONT - CUT), (right, FRONT - CUT), (right - CUT, FRONT), (inner - CUT, FRONT)], z + .02, cut=1.6, tint=tint)
        trough(m, path, z)
        grow(m, path, z + .68, beds[k], (.8, 1., 1.2)[k])
        spill(m, path[1:], z + .7, hangs[k], (1.9, 1.2, .9)[k], (13, 9, 7)[k])
    _people(m)


def _people(m):
    """What the three gardens are used for, and the palms that have their tops in the wind."""
    a, b, c = (s[1] + .02 for s in STAGES[1:])
    for x, y, z, kind, high, size in ((9.1, 4.6, a, "fan", 2.1, 1.), (7.5, 7.4, a, "areca", 2.8, .9), (9.2, -7.9, a, "fan", 1.5, 1.), (5.9, 4.9, b, "traveller", 3.4, 1.), (6., -7.8, b, "banana", 2.6, 1.),
                                      (2.6, 5., c, "fan", 2.4, 1.), (1.2, 7.3, c, "areca", 2.2, .8), (2.8, -7.6, c, "fan", 1.2, .9)):
        palm(m, x, y, z, kind, high, size, turn=m.rnd(-30, 30) + 90 * (kind == "traveller"))
    props.seats(m, 8.45, .6, a, 20, "cafe", 3, .9, ("coral", "cream"), light=True)
    furniture.lounger(m, 5.2, .9, b, -90, pad="yellow", towel="coral", plain=True)
    furniture.lounger(m, 5.2, -.7, b, -84, pad="yellow", plain=True)
    furniture.hammock(m, (1.3, -4.2, c + 1.6), (2.9, -.6, c + 1.6), .7, 1.1, "teal", "cream", posts=True)
    with m.at(1.5, -5.4, c):
        props.prop(m, "stool_white", 0, 0, light=True)


def _top(m):
    """The roof: a glass room under a thin white slab for whoever owns all this, and the machines behind it."""
    right = STAGES[-1][0]
    belt(m, "steel", _plan(right), ROOF - .3, ROOF + .55, .1, .25, SILVER, inner=.55, cut=3.)
    floor(m, "cement", _plan(right), ROOF + .01, cut=1.8, tint="#ddd8ca")
    x0, y0, x1, y1, z = -9.2, -3.4, -2.6, 3., ROOF + .02
    for a, b in (((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):
        with m.along(a, b):
            wall(m, math.dist(a, b), 5, [(z, z + .12, z + 2.5, z + 2.62)], SKIN, "work")
    box(m, "smooth", (x0 - .5, y0 - .6, z + 2.62), (x1 + 1.5, y1 + .8, z + 2.86), .015, 1.8, tint="white")
    for x, y in ((x1 + 1.3, y1 + .6), (x0 + .2, y1 + .6), (x0, y0), (x1, y0), (x1, y1), (x0, y1)):
        lathe(m, "steel", [(.05, z), (.05, z + 2.62)], x, y, seg=8, tint="white")
    box(m, "neon_white", (x1 - 3.6, y1 + .2, z + 2.6), (x1 + 1.2, y1 + .24, z + 2.625), 0, 9., "tlr")
    plant(m, [("packaged", -8., -6.6, 0), ("packaged", -4.6, -6.6, 0), ("hatch", -1.6, -5.2, 0), ("vent", -1.2, -7.6, 0), ("stack", -6.3, -4.5, 0, dict(kind="mushroom", h=.5))], ROOF + .01)
    rail(m, [(right - .25, -3.2), (right - .25, FRONT - CUT - .1), (right - CUT - .1, FRONT - .25), (SX1 + .1, FRONT - .25)], ROOF + .5, .6, tint=SILVER)
    furniture.umbrella(m, -4.6, 6.2, ROOF + .02, 1.5, tints=("white", "white"), plain=True)
    for x, turn in ((-5.5, 100), (-3.7, -80)):
        furniture.lounger(m, x, 6.1, ROOF + .02, turn - 90 + 180, pad="cream", plain=True)
    palm(m, -1.5, 5.2, ROOF + .02, "fan", 1.1, .9)


# the foot -----------------------------------------------------------------------------------------------------

def _foot(m):
    """Two storeys of green marble: the lobby behind glass and brass, a board of the day's rates in the cut corner."""
    path = [(-FX, SY0), (-FX, -FY), (FX, -FY), (FX, FY - 3.3), (FX - 3.3, FY), (SX1, FY)]
    belt(m, "steel", path, FTOP - .16, FTOP + .05, .09, .4, SILVER, cut=3.)
    w, hole = FX - 3.3 - SX1, (3.3, 0, 11.3, 4.7)
    with m.along(path[4], path[5]):
        _marble(m, w, .42, FTOP - .1, [(hole[0], .42, hole[2], hole[3])], (.41, 0))
        for a, b in ((-.06, hole[0]), (hole[2], w)):
            box(m, "stone", (a, -.07, -.6), (b, .32, .42), .006, 1.5, "fb", tint="#3a423d")
        reveal(m, (hole[0], .42, *hole[2:]), -.04, .32, "marble", GREEN, "lrt")
        for x in (5.3, 8.78):
            box(m, "marble", (x, -.12, .05), (x + .52, .28, hole[3]), .012, 1.2, "tb", tint=GREEN)
            for z in (.45, 4.3):
                box(m, "brass", (x - .012, -.135, z), (x + .532, .28, z + .09), 0, 2., "f", tint=GILT)
        name(m, "CORAL FIDELITY", .58, 7.3, 5.27, "plain", "steel", "#eef1ef", deep=.06, off=.09, space=.3, halo="neon_white")
        wear.band(m, "streaks", 0, w, FTOP - .16, .8, .4, -.045)
        wear.stain(m, "moss", 2.1, 1.15, 1.5, .8, .5, -.045)
        _way_in(m, hole)
    with m.along(path[3], path[4]):
        _rates(m, math.dist(path[3], path[4]))


def _way_in(m, hole):
    """Glass in brass, a revolving door in the middle of it."""
    with m.at(hole[0], .32, 0):
        front(m, 8., hole[3], [0, 1.28, 2.56, 5.44, 6.72, 8.], (2.56, 5.44), 2.72, "brass", GILT, SKIN.glass, .2)
        frame(m, 8., "brass", [(2.56, .06, 2.87, 2.72), (5.13, .06, 5.44, 2.72)], .035, "tb", tint=GILT)
        with m.at(4., 0, .06):
            revolving(m, 1.12, 2.3, 28, tint=GILT)


def _rates(m, w):
    """The day's money in red lamps behind glass, for a street where nobody changes any."""
    hole = (.75, 1.05, w - .75, 3.75)
    _marble(m, w, .42, FTOP - .1, [hole], (.41, .41))
    box(m, "stone", (-.03, -.07, -.6), (w + .03, .02, .42), .006, 1.5, "fb", tint="#3a423d")
    reveal(m, hole, 0, .24, "brass", GILT)
    modern.bars(m, "paint", [hole], .24, .24, "lrtb", tint="#15181a")
    modern.bars(m, "brass", [(hole[0] - .07, hole[1] - .07, hole[2] + .07, hole[1]), (hole[0] - .07, hole[3], hole[2] + .07, hole[3] + .07), (hole[0] - .07, hole[1], hole[0], hole[3]), (hole[2], hole[1], hole[2] + .07, hole[3])],
                -.06, 0, tint=GILT)
    script(m, "CAMBIO  EXCHANGE", .17, w / 2, 3.42, .232, "heavy", "#e9e4d4", fit=(2.7, .2))
    for k, line in enumerate(("USD  1.0000", "EUR  1.0871", "GBP  1.2714", "SOL  8.0000", "ORO  AGOTADO")):
        script(m, line, .2, w / 2, 2.98 - k * .38, .232, "typed", "#ff4a33" if k < 4 else "#ffb03a", "neon", fit=(2.5, .21))
    sheet(m, [[(hole[0], .03, hole[1]), (hole[2], .03, hole[1]), (hole[2], .03, hole[3]), (hole[0], .03, hole[3])]], SKIN.glass, .1)
    wear.stain(m, "drip", 1.2, 1., .5, .6, .5, -.045)


def _hall(m):
    """Cream stone and green, lifts with brass doors, and a desk with nobody at it under a cloud of brass rods."""
    x0, x1, y0, y1 = -5.2, 5.2, 1.9, FY - .32
    lobby(m, x0, x1, y0, y1, 4.7, CREAM, ("marble", "#dcd2bb"), ("marble", GREEN), gap=(-4., 4.))
    m.quads("marble", [[(a, b, .058), (c, b, .058), (c, d, .058), (a, d, .058)] for a, b, c, d in ((x0 + .4, y0 + .4, x0 + .8, y1 - .5), (x1 - .8, y0 + .4, x1 - .4, y1 - .5), (x0 + .8, y0 + .4, x1 - .8, y0 + .8), (x0 + .8, y1 - .9, x1 - .8, y1 - .5))], tint=GREEN)
    reception(m, 0, 4., 3., tint=GREEN)
    with m.along((x1, y0), (x0, y0)):
        seafan(m, 5.2, 2.25, 1.5, "brass", GILT, -.07)
        for x in (1.5, 8.9):
            with m.at(x, 0, .055):
                lifts(m, 1.3, tint=GILT)
    for k in range(34):
        a, r = k * 2.4, .16 * math.sqrt(k)
        x, y, z = r * math.cos(a), 6.6 + r * math.sin(a), 3.5 + .05 * r * 9 + m.rnd(-.12, .12)
        rod(m, "brass", (x, y, z), (x, y, z + m.rnd(.35, .6)), .016, 5, tint=GILT)
        rod(m, "steel", (x, y, z + .4), (x, y, 4.7), .003, 3, 9., "none", tint="silver")
    lathe(m, "lamp", [(0, -.05), (.3, 0), (0, .03)], 0, 6.6, 3.62, seg=12)
    for x, turn in ((-3.6, 90), (3.6, -90)):
        with m.at(x, 6.2, .055, turn):
            settee(m, 1.8, "#b9a98c")
        with m.at(x * 1.18, 7.9, .055):
            gardens.potted(m, "areca", plain=True)


def _cubes(m):
    """A clipped ball of fig in a marble cube on either side of the glass."""
    for x in (5.35, -5.35):
        planter(m, x - .42, FY + .25, x + .42, FY + 1.09, .05, .72, "marble", GREEN, None)
        with m.at(x, FY + .67, .68):
            plants.bush(m, "ficus", 1., 1., wild=0, plain=False)


def _canopy(m):
    """The doorman's canopy: green canvas over hoops, white piping, brass posts he polishes as high as he can reach."""
    y0, y1, half, high, z = FY - .03, 11.05, 1.45, .62, 3.
    t = np.linspace(0, math.pi, 11)
    hoop = np.stack([half * np.cos(t), high * np.sin(t)], -1)
    m.grid("canvas", [[(x, y, z + h) for x, h in hoop] for y in np.linspace(y0, y1, 3)], tint=CANVAS)
    m.quads("canvas", [[(a, y1, z), (b, y1, z), (b, y1, z + d), (a, y1, z + c)] for (a, c), (b, d) in zip(hoop, hoop[1:])], tint=CANVAS)
    tube(m, "gloss", [(x, y1 + .01, z + h) for x, h in hoop], .014, 5, tint="white")
    for a, b in (((half, y0), (half, y1)), ((half, y1), (-half, y1)), ((-half, y1), (-half, y0))):
        w = math.dist(a, b)
        with m.along(a, b):
            _scallops(m, w, z)
            box(m, "gloss", (0, -.014, z - .008), (w, 0, z + .012), 0, 9., "f", tint="white")
    with m.along((half, y1), (-half, y1)):
        script(m, "CORAL FIDELITY", .19, half, z + .17, -.012, "roman", "white", "gloss", fit=(2.3, .2))
    for x in (-half + .06, half - .06):
        lathe(m, "brass", [(.11, 0), (.11, .03), (.05, .07), (.033, .1), (.033, z - .05), (.05, z - .02), (.05, z + .02)], x, y1 - .1, .05, seg=10, tint=GILT)
    for y in (y0 + .9,):
        lathe(m, "lamp", [(0, -.06), (.1, -.03), (.12, .05)], 0, y, z + high - .1, seg=10)
    _doorman(m, y0, y1)


def _scallops(m, w, z, size=.24):
    """A hanging edge of canvas cut in half rounds."""
    n = round(w / size)
    a = np.linspace(0, math.pi, 6)
    for k in range(n):
        x0, x1 = k * w / n, (k + 1) * w / n
        p = [(x1, -.006, z), (x0, -.006, z)] + [((x0 + x1) / 2 - math.cos(v) * (x1 - x0) / 2, -.006, z - .12 - .09 * math.sin(v)) for v in a]
        m.put("canvas", np.array(p), [(1, 0, 7), (1, 7, 2)] + [(2, 7, 3), (3, 7, 6), (3, 6, 4), (4, 6, 5)], np.repeat([[0., -1, 0]], 8, 0), tint=(CANVAS, "white")[k % 2])


def _doorman(m, y0, y1):
    """A runner to the kerb, ropes nobody queues behind, his stand with the list, his stool and his umbrella."""
    m.quads("canvas", [[(-.8, y0 + .1, .058), (.8, y0 + .1, .058), (.8, y1 - .1, .058), (-.8, y1 - .1, .058)]], tint="#7d2430")
    for x in (-1.15, 1.15):
        for y in (y0 + .45, y1 - .35):
            lathe(m, "brass", [(.15, 0), (.15, .02), (.03, .05), (.022, .08), (.022, .92), (.04, .95), (0, 1.0)], x, y, .05, seg=10, tint=GILT)
        tube(m, "rope", [(x, y0 + .45, .9), (x, (y0 + y1) / 2 - .1, .68), (x, (y0 + y1) / 2 + .1, .68), (x, y1 - .35, .9)], .022, 6, "none", tint="#7d2430")
    with m.at(-2.15, FY + .55, .05, turn=12):
        box(m, "varnish", (-.28, -.2, 0), (.28, .2, 1.0), .01, 1., "b", tint="#5b3a24")
        box(m, "varnish", (-.32, -.24, 1.0), (.32, .24, 1.06), .008, 1., tint="#5b3a24")
        m.quads("paint", [[(-.16, -.12, 1.063), (.1, -.12, 1.063), (.1, .18, 1.063), (-.16, .18, 1.063)]], tint="chalk")
        props.prop(m, "stool_leather", -.75, -.05, light=True)
        lathe(m, "brass", [(.13, 0), (.13, .5), (.11, .5), (.11, .05), (0, .05)], .6, -.05, seg=12, tint=GILT)
        for a, lean in ((.03, .1), (-.04, -.06)):
            rod(m, "varnish", (.6 + a, -.05, .06), (.6 + a + lean, -.05 + a, .92), .022, 6, tint="black")


def _sides(m):
    """The side on the lane, tall windows in brass and a bed of spears; and the blind side with its slits."""
    with m.along((FX, -FY), (FX, FY - 3.3)):
        tall = [(x, 1., x + 1.5, 4.7) for x in (6.1, 9.1, 12.1)]
        _marble(m, 15.3, .42, FTOP - .1, tall, (0, .41))
        box(m, "stone", (0, -.07, -.6), (15.33, .02, .42), .006, 1.5, "fb", tint="#3a423d")
        for hole in tall:
            _tall_window(m, hole)
        louvres(m, 1.2, 1.2, 4.2, 3.2, -.145, "#4b6f63")
        wear.band(m, "streaks", 0, 15.3, FTOP - .16, .9, .4, -.045)
    planter(m, FX + .07, -3.6, FX + .62, 5.6, .05, .5, "marble", GREEN, "snake", wall=.07)
    with m.along((-FX, SY0 - .045), (-FX, -FY)):                           # the shaft's slabs turn the corner, so these begin a joint further on
        slit = [(x, 1.6, x + .5, 4.4) for x in (2.2, 3.4, 4.6)]
        _marble(m, 13.155, .42, FTOP - .1, slit, (0, 0))
        box(m, "stone", (0, -.07, -.6), (13.155, .02, .42), .006, 1.5, "fb", tint="#3a423d")
        for hole in slit:
            _tall_window(m, hole)
        for x in (7.2, 7.5):                                                # where the firemen plug in
            with m.at(x, -.04, 1.0, tip=90):
                lathe(m, "brass", [(.09, 0), (.09, .02), (.05, .03), (.05, .1), (.07, .1), (.07, .15), (0, .16)], seg=10, tint="red")
        modern.bars(m, "gloss", [(7.05, 1.16, 7.65, 1.28)], -.06, -.04, tint="red")
        script(m, "BOMBEROS", .07, 7.35, 1.22, -.0615, "heavy", "white")
        with m.at(0, -.041, 0):
            downpipe(m, 9.6, .05, 5.55, .055, "#5f6f69")
        wear.stain(m, "rustrun", 7.35, .95, .5, .6, .6, -.045)


def _tall_window(m, hole):
    """A window in a brass frame, deep in the marble."""
    x0, z0, x1, z1 = hole
    reveal(m, hole, -.04, .24, "marble", GREEN)
    bars = [(x0, z0, x1, z0 + .07), (x0, z1 - .07, x1, z1), (x0, z0 + .07, x0 + .06, z1 - .07), (x1 - .06, z0 + .07, x1, z1 - .07), (x0 + .06, z0 + 2.2, x1 - .06, z0 + 2.27)]
    modern.bars(m, "brass", bars, .13, .2, tint=GILT)
    kind = m.pick(("sheer", "blind", "drapes"))
    pane(m, rooms.cell(m, kind), x0, z0, x1, z1, (x0 - .2, z0, x1 + .2, z1), .19, 1., SKIN.glass)


def _yard(m):
    """Behind: a dock where paper leaves in sacks, cut very small, and a bench where the people who cut it smoke."""
    dock = (11., .95, 13.8, 3.35)
    with m.along((-FX, -FY), (FX, -FY)):
        panel(m, "stucco", walls.slab(21.2, FTOP, 0), [dock], cut=1.4, tint="#9aa79c")
        reveal(m, dock, 0, .3, "stucco", "#9aa79c")
        steel_more.roller(m, 12.4, .95, 2.8, 2.4, .3, .22, "silver", hood=False, plain=True, age=.5)
        modern.bars(m, "paint", [(11., .95, 13.8, 1.7)], .5, .5, "lrtb", tint="#15160f")
        reveal(m, (11., .95, 13.8, 1.7), .3, .5, "paint", "#15160f", "lrb")
        for x in (4.3, 8.9):
            service(m, x, "#4b6f63", number="AB"[x > 5], lit=x > 5)
        louvres(m, 16.2, 1., 20., 3.3, -.106, "#7f8c82")
        wear.stain(m, "soot", 18.1, 3.5, 3., 1.3, .6)
        wear.band(m, "splash", 0, 21.2, .05, .8, .5)
        wear.band(m, "streaks", 0, 21.2, FTOP - .16, 1.2, .5)
        fittings.conduit(m, ((1.4, -.0, 5.6), (1.4, -.0, 1.2)), .05, boxes=(1,))
    _dock(m, 12.4 - FX, -FY)
    transformer(m, -9.2, -10.2, turn=180)
    smokers(m, -4.1, -9.75, turn=180)


def _dock(m, x, y):
    """A concrete dock with rubber along its edge, steps, and this week's sacks."""
    box(m, "concrete", (x - 2.2, y - 1.4, -.3), (x + 1.9, y, .95), .02, 1.2, "bf", tint="stone")
    for k in range(4):
        box(m, "concrete", (x + 1.9 + .3 * k, y - 1.2, -.3), (x + 2.2 + .3 * k, y - .1, .95 - .2 * k), 0, 1.2, "blf", tint="stone")
    for a in (x - 1.4, x + .9):
        box(m, "rubber", (a, y - 1.52, .5), (a + .5, y - 1.4, .9), .015, 1., "f", tint="black")
    with m.along((x - 2.2, y - 1.4), (x + 1.9, y - 1.4)):
        modern.bars(m, "paint", [(k * .41, .8, k * .41 + .2, .93) for k in range(10)], -.003, 0, "lrtb", tint="yellow")
        wear.band(m, "splash", 0, 4.1, .05, .6, .5, -.004)
    with m.at(x, y - .6, .95):
        props.prop(m, "handtruck", -1.7, .2, 0, 200, light=True)
        for a, b, t in ((1.0, .1, 10), (1.45, -.1, 50), (1.2, -.35, 100)):
            props.prop(m, "binbag", a, b, 0, t, tint="chalk", light=True)
        props.prop(m, "carton", -1.15, .2, 0, 8, light=True)
