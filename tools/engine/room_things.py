"""Makes room among the finished models for what stands about on the islands: plants, street furniture and parked cars. make_room.py runs it.

All of it was placed among stand-ins. Where a finished model has a stair, an awning or a wider roof than its stand-in, a palm may now grow through the eaves and a car
stand in the steps. Whoever is in such trouble goes to the nearest free spot; a plant or a bin that finds none is left out. What hangs on wires stays.
"""
import numpy as np
from scipy.spatial import cKDTree

# radius and height of the part that must not be in anything: a trunk, a pole, a box
BODIES = {
    "palm": (.16, 5.), "royal_palm": (.25, 8.), "shade": (.3, 3.), "mango": (.25, 2.5), "banana": (.3, 1.5), "bush": (.3, .6), "seagrape": (.4, 1.), "agave": (.3, .5),
    "bougainvillea": (.35, .9), "hedge": (.35, .8), "mangrove": (.4, 1.5), "lounger": (.4, .4), "parasol": (.1, 2.), "street_light": (.12, 6.),
    "fence_panel": (.1, 1.2), "bin": (.3, .9), "utility_pole": (.16, 8.), "cafe_table": (.5, .8), "bicycle": (.3, .9), "home_mailbox": (.12, 1.1), "fronds": (.3, .2),
    "potted_plant": (.25, .8), "bar_stool": (.2, .8), "binbags": (.35, .5), "hydrant": (.18, .8), "stop_sign": (.06, 2.4), "aircon": (.35, .7), "chairs": (.4, .8),
    "bench": (.5, .8), "grill": (.35, 1.), "traps": (.5, .7), "surfboards": (.4, 1.5), "pallets": (.5, .5), "bar_table": (.35, 1.), "planter": (.4, .8),
    "lime_parasol": (.1, 2.2), "boxes": (.4, .6), "crates": (.4, .7), "parking_meter": (.1, 1.3), "dish": (.35, .6), "outboards": (.35, 1.), "laundry": (.1, 1.6),
    "tyres": (.4, .6), "cone": (.2, .6), "trolley": (.3, .9), "garden_light": (.08, .7), "bike_rack": (.5, .8), "sandwich_board": (.3, .9), "cooler": (.3, .5),
    "bus_stop": (.9, 2.3), "traffic_light": (.12, 4.), "concrete_barrier": (.4, .8), "mailbox": (.3, 1.2), "wreck_car": (.9, 1.), "dumpster": (.7, 1.2),
    "newsbox": (.25, 1.), "vending": (.45, 1.8), "road_barrier": (.5, 1.), "ice_box": (.5, 1.5), "picnic_table": (.8, .7), "kayaks": (.4, .8), "gas_pump": (.35, 1.6)}
STAY = ("utility_pole", "traffic_light", "street_light", "fence_panel")          # wires, crossings and fences hang on these
ROUND = np.arange(12) * np.pi / 6
WAYS = np.stack([np.sin(ROUND), np.cos(ROUND), 0 * ROUND], 1)
RINGS = (.3, .5, .75, 1., 1.3, 1.6, 2., 2.5, 3.)
PATH = .55                     # metres kept free beside the line people walk on
CLEAR = 9.


class Bodies:
    """Upright things, each with its place, its radius and its height."""

    def __init__(self, at, r, h):
        self.at, self.r, self.h = np.asarray(at, float).reshape(-1, 3), np.broadcast_to(np.asarray(r, float), len(at)), np.broadcast_to(np.asarray(h, float), len(at))

    def feel(self, town, ground, by=None):
        """How near the nearest wall is, how far up the next roof or floor, and how far the floor lies over the foot. by=town.standin asks the stand-ins."""
        n = len(self.at)
        near, over, floor = np.full(n, CLEAR), np.full(n, 1e3), ground.copy()
        for rays, k, p in town.around(self.at, .5, by):
            for f in (.25, .6, .95):
                up = np.maximum(.2, self.h[k] * f)[:, None] * (0, 0, 1)
                near[k] = np.minimum(near[k], rays.first(p + up, np.tile(WAYS, (len(k), 1, 1)), 2.)[0].min(1))
            over[k] = np.minimum(over[k], rays.first(p + (0, 0, .05), np.tile([[[0, 0, 1.]]], (len(k), 1, 1)), CLEAR)[0][:, 0])
            down = rays.first(p + (0, 0, .6), np.tile([[[0, 0, -1.]]], (len(k), 1, 1)), CLEAR)[0][:, 0]
            floor[k] = np.maximum(floor[k], np.where(down < 1e9, .6 - down, -CLEAR))
        return near, over, floor

    def wrong(self, town, ground, by=None):
        """Who stands in a wall, grows through a roof, or stands too high or too low."""
        near, over, floor = self.feel(town, ground, by)
        return np.stack([near < self.r * .7, over < self.h * .9, (floor > .15) | (floor < -.2)]), floor


def small_things(town, copies, ground_at):
    """Goes through the lists of scatter.json (name -> x, y, z, heading, scale, and so on) and mends them in place. How many were moved, lifted and left out."""
    lists = {name: np.array(v, float).reshape(-1, 5) for name, v in copies.items() if v and kind_of(name) in BODIES}
    at, home = np.concatenate([v[:, :3] for v in lists.values()]), np.repeat(list(lists), [len(v) for v in lists.values()])
    kinds = np.array([kind_of(name) for name in home])
    size = np.array([BODIES[kind] for kind in kinds])
    k, floor, lift = _in_trouble(town, at, size, ground_at, np.isin(kinds, STAY))
    at[k[lift], 2] += floor[lift]
    gone = _step_aside(town, at, size, k[~lift], ground_at)
    for name, old in lists.items():
        mine = home == name
        copies[name] = _short(np.column_stack([at[mine].round(2), old[:, 3:]])[~gone[mine]])
    return int((~lift).sum() - gone.sum()), int(lift.sum()), int(gone.sum())


def _step_aside(town, at, size, who, ground_at):
    """Takes each of them to the nearest free spot. Gives back who found none."""
    lines, gone = town.walks(), np.zeros(len(at), bool)
    for i in who:
        spot = _free(town, at[i], *size[i], lines, ground_at)
        gone[i] = spot is None
        if spot is not None:
            at[i] = spot
    return gone


def _in_trouble(town, at, size, ground_at, stays):
    """Which things stand in a model and did not in its stand-in, how far the floor lies over their feet, and whether it is only the floor that has changed."""
    close = np.zeros(len(at), bool)
    for _, k, _ in town.around(at, .5):
        close[k] = True
    k = np.flatnonzero(close & ~stays)
    things, ground = Bodies(at[k], *size[k].T), ground_at(at[k])
    now, floor = things.wrong(town, ground)
    new = now & ~things.wrong(town, ground, by=town.standin)[0]
    bad = new.any(0)
    return k[bad], floor[bad], ~new[:2, bad].any(0) & (np.abs(floor[bad]) < .6)


def _short(rows):
    """Whole numbers without their .0, as the exporter writes them."""
    return [int(v) if v == int(v) else float(v) for v in rows.ravel()]


def kind_of(name):
    """'prop_bin_03' is a bin."""
    return name.removeprefix("prop_").rsplit("_", 1)[0]


def _free(town, at, r, h, lines, ground_at):
    """The nearest spot with room all round, on the same side of every sidewalk, or None."""
    tries = np.array([at + (d * np.sin(a), d * np.cos(a), 0) for d in RINGS for a in np.arange(16) * np.pi / 8])
    ground = ground_at(tries)
    near, over, floor = Bodies(tries, r, h).feel(town, ground)
    good = (near > r + .08) & (over > h * .95) & (np.abs(floor) < .25) & (np.abs(floor - ground) < .03) & ~town.parked(tries)
    for k in np.flatnonzero(good):
        if lines.query(at[:2] + (tries[k] - at)[:2] * np.linspace(0, 1, 9)[:, None])[0].min() > PATH:
            return tries[k] + (0, 0, floor[k])
    return None


def dent(town, at, heading, size):
    """How deep each parked car stands in a model, in metres. size is wide, long, high."""
    at, size, out = np.asarray(at, float), np.asarray(size, float), np.full(len(at), -CLEAR)
    for rays, k, p, turn in town.around(at, 3., turned=True):
        a, (wide, long) = np.radians(heading[k] - turn), size[k, :2].T
        front, side = np.stack([np.sin(a), np.cos(a), 0 * a], 1), np.stack([np.cos(a), -np.sin(a), 0 * a], 1)
        feelers = [(front * (f * long)[:, None], side, wide) for f in np.linspace(-.46, .46, 9)] + [(side * (f * wide)[:, None], front, long) for f in (-.4, 0, .4)]
        for shift, way, across in feelers:
            for up in (.35, .7, 1.1):
                far = rays.first(p + shift + (0, 0, up), np.stack([way, -way], 1), 6.)[0].min(1)
                out[k] = np.maximum(out[k], across / 2 - far)
    return out


def cars(town, sizes, ground_at):
    """Moves parked cars out of the models: x, y and how far east, north and up, one after the other, for island.gd. And how many found no room."""
    parked = town.placed["vehicles"]
    at, heading = np.array([v["pos"] for v in parked], float), np.array([v["heading"] for v in parked], float)
    size = np.array([sizes[v["type"]][0][:3] for v in parked], float)
    out, left, lines, others = [], 0, town.walks(), cKDTree(at[:, :2])
    for i in np.flatnonzero(dent(town, at, heading, size) > .1):
        a = np.radians(heading[i])
        front, side = np.array([np.sin(a), np.cos(a), 0]), np.array([np.cos(a), -np.sin(a), 0])
        tries = np.array(sorted(((s, f) for s in np.arange(-1.2, 1.21, .15) for f in np.arange(-2.4, 2.41, .3)), key=lambda t: abs(t[0]) + .6 * abs(t[1])))
        spots = at[i] + side * tries[:, :1] + front * tries[:, 1:]
        ok = dent(town, spots, np.full(len(spots), heading[i]), np.tile(size[i], (len(spots), 1))) < .05
        ok &= (lines.query(spots[:, :2])[0] > size[i, 0] / 2) & np.array([set(near) <= {i} for near in others.query_ball_point(spots[:, :2], 2.1)])
        if ok.any():
            spot = spots[np.argmax(ok)]
            spot[2] += ground_at(spot[None])[0] - ground_at(at[i][None])[0]
            out += [*at[i][:2].tolist(), *(spot - at[i]).round(2).tolist()]
        else:
            left += 1
    return out, left
