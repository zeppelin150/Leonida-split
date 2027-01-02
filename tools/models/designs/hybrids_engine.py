"""The engine room of a hybrid cruiser, under the cockpit: batteries on the forward wall, two diesels with an electric motor between engine and gearbox, strainers aft, a ladder down from
the hatch. It is only drawn in the boat the player owns; in the others the hatch stays shut."""
import numpy as np

from parts import engine_room as parts
from parts import engines
from shop.solids import beam, box

from . import yachts_inside as inside
from .hybrids_plan import STEEL, WHITE


def room(m, h, p):
    y0, y1, w = p.room
    low, high = p.deep, p.sole - .121
    at, wide, long = p.hatch
    hole = [(-long / 2, at - wide / 2), (long / 2, at - wide / 2), (long / 2, at + wide / 2), (-long / 2, at + wide / 2)]
    inside.level(m, "gelcoat", [(-w, y0), (w, y0), (w, y1), (-w, y1)], low, tint="#c9cac5")
    inside.level(m, "gelcoat", [(-w, y0), (w, y0), (w, y1), (-w, y1)], high, [hole], down=True, tint=WHITE)
    inner = p.engine[0] - .45 * p.engine[2]
    inside.level(m, "tread", [(-inner, y0 + .05), (inner, y0 + .05), (inner, y1 - .05), (-inner, y1 - .05)], low + .012, tint="#a3a8a8")
    for name, a, b in (("fore", (-w, y1), (w, y1)), ("aft", (w, y0), (-w, y0)), ("starboard", (w, y1), (w, y0)), ("port", (-w, y0), (-w, y1))):
        with m.along(a, b, low):
            far = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            parts.quiet(m, 0, far, 0, high - low), _hung(m, p, name, far, high - low)
    x, y, size = p.engine
    for side, s in (("port", -1), ("starboard", 1)):
        engines.diesel(m, s * x, y, low, "hybrid", side, size)
    parts.bilge_pump(m, inner - .18, y0 + .32, low, (.3, -.3, .5)), parts.work_lamp(m, -inner + .1, y1 - .35, high), parts.work_lamp(m, inner - .2, y0 + .2, high)
    _ducts(m, p, low), _ladder(m, p, at - wide / 2, low)


def _hung(m, p, name, long, high):
    """What hangs on each of her walls."""
    big = bool(p.fly)
    if name == "fore":
        parts.battery_bank(m, long / 2 - .0, .1, 3, 3 if big else 2), parts.panel(m, .4, high - .42, "port"), parts.panel(m, long - .4, high - .42, "starboard")
        parts.inverter(m, long / 2 + (1.05 if big else .0), .9 if big else high - .48)
    elif name == "aft":
        parts.fire_bottle(m, long / 2 - .35, high - .55)
        for side, s in (("starboard", -1), ("port", 1)):
            parts.strainer(m, long / 2 + s * (long / 2 - .42), .55, side)
    else:
        way = 1 if name == "port" else -1
        parts.fuel_filters(m, long / 2 + way * (long / 2 - .5), high - .55, 2, name)
        if big:
            x = long / 2 - way * .3
            parts.inverter(m, x, high - .5, "CHARGER"), _duct(m, (x - .15, -.08, 0), (x + .17, 0, high - .74))


def _duct(m, a, b):
    """A closed duct for cables, with a line of orange that says what runs in it."""
    box(m, "satin", a, b, .006, tint="#3b4043")
    (x0, y0, z0), (x1, y1, z1) = a, b
    if y1 - y0 > .5:
        box(m, "satin", ((x0 + x1) / 2 - .012, y0 + .01, z1 - .001), ((x0 + x1) / 2 + .012, y1 - .01, z1 + .002), 0, tint=engines.ORANGE)
    elif x1 - x0 > .5:
        box(m, "satin", (x0 + .01, y0 - .002, (z0 + z1) / 2 - .012), (x1 - .01, y0 + .001, (z0 + z1) / 2 + .012), 0, tint=engines.ORANGE)


def _ducts(m, p, low):
    """Ducts that take the cables of both motors along the floor to the forward wall, up it, and across to the batteries and the inverter."""
    x, y, size = p.engine
    x, wall, top = x - .42 * size, p.room[1], low + (1.09 if p.fly else .82)
    for s in (-1, 1):
        a, b = sorted((s * x - .05, s * x + .05))
        _duct(m, (a, y - .94 * size, low), (b, wall, low + .22 * size)), _duct(m, (a, wall - .08, low), (b, wall, top))
    _duct(m, (-x - .05, wall - .085, top - .13), (x + .05, wall, top))
    if p.fly:                                                         # her inverter hangs beside the batteries
        _duct(m, (x, wall - .085, low + .53), (1.24, wall, low + .67))


def _ladder(m, p, y, low):
    """Steps of chequered aluminium from the after edge of the hatch down between the engines. Below the first each is a step for one foot, left and right in turn: so the ladder can be
    steep, and on every step there is a hand's width more to stand on, which the collision needs to find it. The last has no nose, and the hatch reaches .67 m past it where there is
    room to stand: so much a tall man needs to get his head under the deck."""
    rise, n, first = (p.sole - low) / p.rungs, p.rungs - 1, .235
    edge = lambda k: y + first + k * p.rung
    for k in range(n):
        z, side = p.sole - (k + 1) * rise, (-1) ** k
        a, b = (-.44, .44) if k == 0 else sorted((side * p.tread, -side * .06))
        box(m, "tread", (a, y if k < 2 else edge(k - 2) - .03, z - .028), (b, edge(k) + .03 * (k < n - 1), z), .003, tint="#b4b9b9")
    for s in (-1, 1):
        a, b = np.array([s * (p.tread + .015), y + .05, p.sole - rise - .05]), np.array([s * (p.tread + .015), edge(n - 1) - .02, low + .02])
        beam(m, "satin", a, b, .03, .1, bevel=.004, tint=STEEL)
    beam(m, "satin", (0, y + .2, p.sole - 2 * rise), (0, edge(n - 1) - .09, low + .02), .05, .05, bevel=.004, tint=STEEL)
