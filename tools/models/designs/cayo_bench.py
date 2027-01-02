"""A raft with everything on it that the player can use in a boat: a helm, a sliding door, two engines under a hatch. It is a tool for whoever writes the walkthrough, and stands on
no island: python3 forge.py build cayo_helm_bench_01 gives the boat at rest and the live file."""
import numpy as np

from parts import engine_room as room, engines, helms_more, openings
from shop.order import model
from shop.solids import box, rod

WHITE, DECK, LOW = "#dedcd4", .55, -.9          # the height of the deck and of the engine room's floor, from the sea
WELL = (-1.3, -3.7, 1.3, -1.1)          # the engine room: x0, y0, x1, y1
HATCH = (1.5, 1.9)


@model("cayo_helm_bench_{:02d}", (1,), ground=None, dirt=.15)
def bench(m, n):
    _raft(m)
    helms_more.station(m, 1, 0, 2.2, DECK, -1., 1., name="Helm")
    with m.at(0, .1, DECK):
        openings.sliding_door(m, "door_saloon", -1.2, 1.2, 0, 2.05, (-.95, .05))
        m.rig(lights=[dict(what="cabin", at=(0, .6, 1.9), tint="#ffdfae")])
    openings.hatch(m, "hatch_engine", *HATCH, 0, -3.35, DECK)
    _engine_room(m)
    _lights(m)
    with m.at(0, -4.49, 0):
        for z in (-.5, -.2, .1, .4):
            rod(m, "chrome", (-.2, -.06, z), (.2, -.06, z), .016, 8, tint="silver")
        for s in (-1, 1):
            rod(m, "chrome", (s * .2, -.06, -.6), (s * .2, -.06, DECK + .7), .018, 8, tint="silver")
    m.rig(engines=dict(count=2, kind="hybrid", hatch="hatch_engine"), water=dict(low=LOW), drive=dict(kind="displacement", cruise_knots=8, top_knots=14, mass_t=9), boarding=(0, -4.1, DECK))


def _raft(m):
    """A box with a well in it, and a deck round the hatch."""
    box(m, "gelcoat", (-2, -4.5, -1.02), (2, 4.5, DECK - .03), .06, hide="t", tint=WHITE)
    w, l = HATCH[0] / 2, HATCH[1]
    for x0, y0, x1, y1 in ((-2, -4.5, 2, -3.35), (-2, -3.35, -w, -3.35 + l), (w, -3.35, 2, -3.35 + l), (-2, -3.35 + l, 2, 4.5)):
        box(m, "teak", (x0, y0, DECK - .03), (x1, y1, DECK), 0, hide="b")
        m.quads("gelcoat", [[(x0, y0, DECK - .12), (x0, y1, DECK - .12), (x1, y1, DECK - .12), (x1, y0, DECK - .12)]], tint=WHITE)
    box(m, "rubber", (-2.04, -4.54, DECK - .16), (2.04, -4.5, DECK - .08), .01), box(m, "rubber", (-2.04, 4.5, DECK - .16), (2.04, 4.54, DECK - .08), .01)


def _engine_room(m):
    x0, y0, x1, y1 = WELL
    m.quads("tread", [[(x0, y0, LOW), (x1, y0, LOW), (x1, y1, LOW), (x0, y1, LOW)]], tint="#8f9494")
    high = DECK - .12 - LOW
    walls = dict(fore=((x0, y1), (x1, y1)), aft=((x1, y0), (x0, y0)), starboard=((x1, y1), (x1, y0)), port=((x0, y0), (x0, y1)))
    for name, (a, b) in walls.items():
        with m.along(a, b, LOW):
            long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
            room.quiet(m, 0, long, 0, high)
            _hung(m, name, long)
    for side, s in (("port", -1), ("starboard", 1)):
        engines.diesel(m, s * .68, -2.15, LOW, "hybrid", side, .78)
    room.bilge_pump(m, 0, y0 + .2, LOW, (.13, -.22, .6)), room.work_lamp(m, 0, y1 - .12, DECK - .12)


def _hung(m, name, long):
    """What hangs on each wall of the engine room."""
    if name == "fore":
        room.battery_bank(m, long / 2, .1, 2, 2), room.panel(m, .42, 1.02, "port"), room.panel(m, long - .42, 1.02, "starboard")
    elif name == "aft":
        room.inverter(m, .5, .7), room.fire_bottle(m, long - .5, 1.05)
    else:
        room.strainer(m, .9 if name == "port" else long - .9, .8, name), room.fuel_filters(m, 1.7 if name == "port" else long - 1.7, .85, 2, name)


def _lights(m):
    """Her navigation lights on posts, and deck lights along the rail."""
    for x, y, z, tint, what in ((-1.9, 4.2, 1.1, "#e00a06", "nav"), (1.9, 4.2, 1.1, "#00a838", "nav"), (0, -4.4, 1.5, "#f4f0e2", "nav"), (-1.9, -4.2, .8, "#ffe3b8", "deck"), (1.9, -4.2, .8, "#ffe3b8", "deck")):
        rod(m, "chrome", (x, y, DECK), (x, y, z), .018, 8, tint="silver"), box(m, "led", (x - .03, y - .03, z), (x + .03, y + .03, z + .07), .01, tint=tint)
        m.rig(lights=[dict(what=what, at=(x, y, z + .04), tint=tint)])
