"""Levels the ground under and around buildings, and moves what stands there along with it.

populate.py and populate_sol.py call run() last. A building stands at the height of the ground in the middle of its lot, so on a slope the
ground would come up through its floor on one side. Here each lot is cut and filled to its building's own level and runs out into the slope
around it. Roads, parking lots and airfields keep their heights, and so do beaches and the sea floor. Where a street runs higher than a
building beside it, the building is lifted until the sidewalk no longer covers its floor, and stands on a plinth where the ground then falls
away under it. Writes <key>_ground.npy, which the exports read. The engine draws every second sample of it, so that is the grid this works on.
"""
import cv2
import numpy as np
from shapely.geometry import Polygon

STEP = 2
LEAST = 4.0                     # metres; anything smaller follows the ground instead of leveling it
NEAR = .06                      # as close to the ground a building's zero has to be for it to count as standing there
CLEAR = .02                     # the ground stays this far below a building's own zero
PAD = 1.42                      # cells around a building that have to be level for the squares under it to be
REACH = (2.5, 3.5, 9.0)         # how far a lot runs out into the slope: at least, for every metre it is cut or filled, at most
FILL = .6                       # no more earth than this is put down on the low side, where the foundation shows
LIFT = 1.6                      # as far as a building is lifted to meet its street
FOOT, TOP = .45, .3             # where the ground is further below a building than the first, a plinth goes under it, whose top lies this far below its zero
NO_PLINTH = {"island_villa", "pearl_house", "raised_home", "raised_shop", "raised_flats", "stilt", "palafito", "palafito_row", "wash_line", "net_frame", "golf_green",
             "quay_crane", "fort_wall", "fort_breach", "unique"}          # open underneath, or with a base of their own
SHARES = np.linspace(-1, 1, 13)          # where the ground under a building is looked at, from one edge to the other
BEACH = (.35, .8)               # ground below the first stays as it is, and above the second nothing holds the leveling back
NATURAL = {"sea_cliff", "rock_window", "tide_pools", "stone_road", "conch_hill", "grotto"}          # part of the ground themselves
LIFTS = np.array([0, .01, .05, .06, .1, .12, .13, .14, .15, .16, .17, .18, .19, .2, .21, .37])      # how far above the ground things are put
HIGH = (-.5, 1.3)               # what stands this far off the ground is taken to stand on it, or on steps and planks that do
LIVING = ("people", "routines", "walk_lines", "wildlife")
OTHER = ("points", "props", "vehicles", "wires", "paths", "drives", "owned", "events")
NOT_PLACES = {"zone", "size", "search"}


class Lot:
    """A building's footprint in its own metres."""

    def __init__(self, item):
        (self.x, self.y, self.z), (w, d, _), a = item["pos"], item["size"], np.radians(item["heading"])
        self.item, self.half, self.front, self.side, self.lift = item, (w / 2, d / 2), (np.sin(a), np.cos(a)), (np.cos(a), -np.sin(a)), 0.

    def spots(self, across, ahead):
        """Places in it, given as shares of its half width and half depth."""
        u, v = np.multiply(across, self.half[0]), np.multiply(ahead, self.half[1])
        return self.x + u * self.side[0] + v * self.front[0], self.y + u * self.side[1] + v * self.front[1]

    def raise_by(self, height):
        self.lift, self.z = height, self.z + height
        self.item["pos"][2] = round(self.z, 2)

    def gap(self, x, y):
        """How far outside it these spots are."""
        across, ahead = ((x - self.x) * v[0] + (y - self.y) * v[1] for v in (self.side, self.front))
        return np.hypot(np.maximum(np.abs(across) - self.half[0], 0), np.maximum(np.abs(ahead) - self.half[1], 0))


class Slope:
    """The engine's grid of heights, before and after."""

    def __init__(self, island, keep):
        self.height, self.size = island.height, island.size
        self.old = self.height[::STEP, ::STEP].astype(float)
        rows, cols = self.old.shape
        self.xs, self.ys = np.linspace(-.5, .5, cols) * self.size[0], np.linspace(.5, -.5, rows) * self.size[1]
        self.cell = self.size[0] / (cols - 1)
        self.change = np.zeros_like(self.old)
        self.free = np.clip(self.from_shapes(keep) / self.cell - .8, 0, 1) * np.clip((self.old - BEACH[0]) / (BEACH[1] - BEACH[0]), 0, 1)

    def pixels(self, ring):
        x, y = np.asarray(ring, float)[:, :2].T
        col, row = (x / self.size[0] + .5) * (len(self.xs) - 1), (.5 - y / self.size[1]) * (len(self.ys) - 1)
        return np.round(np.stack([col, row], -1) * 16).astype(np.int32)

    def from_shapes(self, shapes):
        """How far every spot is from the nearest of these, in metres."""
        sheet = np.ones(self.old.shape, np.uint8)
        for shape in shapes:
            for part in getattr(shape, "geoms", [shape]):
                if part.geom_type == "Polygon" and not part.is_empty:
                    cv2.fillPoly(sheet, [self.pixels(r.coords) for r in (part.exterior, *part.interiors)], 0, shift=4)
        return cv2.distanceTransform(sheet, cv2.DIST_L2, 5) * self.cell

    def level(self, lots):
        """Works out how much every spot goes up or down. Right under a building its own level counts, the lower one where two are close. Further out
        the nearest buildings count most, and less and less the further off they are."""
        low, most, lifted = np.full(self.old.shape, np.inf), np.zeros(self.old.shape), np.zeros(self.old.shape)
        shares, sums = np.zeros(self.old.shape), np.zeros(self.old.shape)
        pad = PAD * self.cell
        for lot in lots:
            here, gap = self.around(lot, pad + REACH[2])
            under = gap <= pad
            off = np.abs(self.old[here][under] - lot.z).max(initial=0)
            away = np.clip((gap - pad) / np.clip(REACH[1] * off, REACH[0], REACH[2]), 0, 1)
            fade = (1 - away) ** 2 * (1 + 2 * away)
            share = fade / (away + .05) ** 2
            low[here] = np.where(under, np.minimum(low[here], lot.z - CLEAR), low[here])
            most[here], lifted[here] = np.maximum(most[here], fade), np.maximum(lifted[here], fade * lot.lift)
            shares[here] += share
            sums[here] += share * (lot.z - CLEAR)
        target = np.where(np.isfinite(low), low, sums / np.maximum(shares, 1e-9))
        self.change = np.where(most > 0, np.minimum((target - self.old) * most * self.free, FILL + lifted), 0)

    def around(self, lot, far):
        """The part of the grid within reach of a lot, and how far outside the lot each spot in it is."""
        reach = np.hypot(*lot.half) + far
        cols, rows = np.searchsorted(self.xs, (lot.x - reach, lot.x + reach)), np.searchsorted(-self.ys, (-lot.y - reach, -lot.y + reach))
        here = np.s_[rows[0]:rows[1], cols[0]:cols[1]]
        return here, lot.gap(*np.meshgrid(self.xs[here[1]], self.ys[here[0]]))

    def under(self, lots):
        """Each building with the heights of the ground under it, over its own level."""
        drawn = (self.old + self.change).astype(np.float32)
        for lot in lots:
            x, y = lot.spots(*np.meshgrid(SHARES, SHARES))
            c, r = (x / self.size[0] + .5) * (len(self.xs) - 1), (.5 - y / self.size[1]) * (len(self.ys) - 1)
            yield lot, cv2.remap(drawn, c.astype(np.float32), r.astype(np.float32), cv2.INTER_LINEAR) - lot.z

    def lift(self, lots):
        """Raises what stands lower than the street beside it. Says how many that were."""
        for lot, ground in self.under(lots):
            if ground.max() >= .08:
                lot.raise_by(round(float(min(ground.max() - .03, LIFT)), 2))
        return sum(lot.lift > 0 for lot in lots)

    def plinths(self, lots):
        """A block of masonry for every building that would show daylight under it: x, y, heading, width, depth, top and foot. The far keys have ground of
        their own, and this grid only knows the sea floor there, deep under a whole lot: nothing is put under those."""
        for lot, ground in self.under(lots):
            low, high = float(ground.min()), float(ground.max())
            if low < -FOOT and high > -1 and lot.item["type"] not in NO_PLINTH and lot.item["size"][2] > 2.5:
                w, d = lot.item["size"][:2]
                yield [round(lot.x, 2), round(lot.y, 2), lot.item["heading"], w, d, round(lot.z - TOP, 2), round(lot.z + low - .4, 2)]

    def finer(self):
        """The change for every sample of the whole map."""
        return between(self.change, self.height.shape)

    def at(self, sheet, x, y):
        """What a sheet says at these spots, read the way Island.ground reads heights. Nothing beyond the map."""
        rows, cols = sheet.shape
        r, c = ((.5 - y / self.size[1]) * (rows - 1)).astype(int), ((x / self.size[0] + .5) * (cols - 1)).astype(int)
        on = (r >= 0) & (r < rows) & (c >= 0) & (c < cols) & (np.abs(x) < self.size[0] / 2) & (np.abs(y) < self.size[1] / 2)
        return np.where(on, sheet[np.clip(r, 0, rows - 1), np.clip(c, 0, cols - 1)], 0)


def between(change, shape):
    """A change that is known at the samples the engine draws, for every sample of a map of this shape."""
    r, c = (np.minimum(np.arange(n) / STEP, m - 1).astype(np.float32) for n, m in zip(shape, change.shape))
    return cv2.remap(change.astype(np.float32), *np.meshgrid(c, r), cv2.INTER_LINEAR)


def stands_on_ground(island, item):
    """Whether it was put down at the height of the ground in the middle of its lot, or at the average of that and its corners, as sol_sites.settle does."""
    if max(item["size"][:2]) < LEAST or item["pos"][2] <= BEACH[0] or item["type"] in NATURAL:
        return False
    ground = [island.ground(*spot) for spot in zip(*Lot(item).spots((0, 1, 1, -1, -1), (0, 1, -1, -1, 1)))]
    return min(abs(item["pos"][2] - height) for height in (ground[0], np.mean(ground))) < NEAR


def places(value):
    """Every spot in a piece of the placements: the list it stands in and where in it x, y and height begin."""
    if isinstance(value, dict):
        value = [part for name, part in value.items() if name not in NOT_PLACES]
    if not isinstance(value, list):
        return
    first = 2 if value and isinstance(value[0], str) else 0
    if is_spot(value[first:first + 3]):
        yield value, first
        return
    for part in value:
        yield from places(part)


def is_spot(value):
    return len(value) == 3 and all(isinstance(v, (int, float)) for v in value)


def follow(slope, lots, spots):
    """Moves what stands on the ground up or down with it, and what stands on a building's floors or roof with the building."""
    x, y, z = np.array([value[first:first + 3] for value, first in spots], float).T
    off = z - slope.at(slope.height, x, y)
    house = np.zeros(slope.height.shape, np.int32)
    for number, lot in enumerate(lots, 1):
        cv2.fillPoly(house, [slope.pixels(np.stack(lot.spots((1, 1, -1, -1), (1, -1, -1, 1)), -1)) * STEP], number, shift=4)
    house = slope.at(house, x, y)
    on_ground = np.where(house > 0, np.abs(off[:, None] - LIFTS).min(1) < .011, (off > HIGH[0]) & (off < HIGH[1]))
    by = np.where(on_ground, slope.at(slope.finer(), x, y), np.array([0., *(lot.lift for lot in lots)])[house])
    for (value, first), change in zip(spots, by):
        if abs(change) >= .005:
            value[first + 2] = round(value[first + 2] + float(change), 2)
    return int((np.abs(by) >= .005).sum())


def standing(data, lots):
    """Every spot that may have to move, each once, though the same one may stand in several lists. The buildings themselves have moved already."""
    done = {id(lot.item["pos"]) for lot in lots}
    shapes = [shapes for kind, shapes in data["ground"] if kind != "quay"]
    spots = places([*(data.get(name, []) for name in OTHER), *(data["life"][name] for name in LIVING), *shapes])
    for value, first in [*spots, *((item["pos"], 0) for item in data["objects"])]:
        if id(value) not in done:
            done.add(id(value))
            yield value, first


def run(island, data, base, keep=()):
    """Levels the lots, moves things along and saves the ground. keep names more shapes whose height must not change."""
    slope = Slope(island, [island.roads, island.paved, *(Polygon(corners_of(lot)) for lot in island.lots), *keep])
    lots = [Lot(item) for item in data["objects"] if stands_on_ground(island, item)]
    slope.level(lots)
    lifted = slope.lift(lots)
    slope.level(lots)
    data["plinths"] = list(slope.plinths(lots))
    moved = follow(slope, lots, list(standing(data, lots)))
    island.height = (island.height + slope.finer()).astype(np.float32)
    np.save(f"{base}_ground.npy", island.height)
    return dict(leveled=len(lots), lifted=lifted, plinths=len(data["plinths"]), moved_along=moved, deepest_cut=round(float(-slope.change.min()), 2), highest_fill=round(float(slope.change.max()), 2))


def corners_of(lot):
    a, w, d = np.radians(lot["heading"]), lot["w"] / 2, lot["d"] / 2
    return [(lot["x"] + np.cos(a) * i * w + np.sin(a) * j * d, lot["y"] - np.sin(a) * i * w + np.cos(a) * j * d) for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
