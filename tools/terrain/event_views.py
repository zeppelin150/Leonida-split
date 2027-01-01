"""Finds somewhere to put a camera with a clear view of a gathering: over the hedges, past the palms and the neighbours."""
import math

import numpy as np

# what planting hides: crown radius, and the heights it starts and stops at
FOLIAGE = {"palm": (2.8, 4.5, 11.0), "royal_palm": (2.8, 8.0, 16.0), "shade": (5.0, 2.6, 10.5), "mango": (4.2, 1.9, 7.5), "banana": (2.0, .4, 4.2), "seagrape": (2.2, .0, 3.6), "bush": (1.5, .0, 1.9), "bougainvillea": (1.8, .0, 2.6), "mangrove": (2.6, .0, 4.5)}
POSTS = {"utility_pole", "street_light", "royal_palm", "palm", "traffic_light"}
REACH, STEPS = 40.0, 22


def close_to(spot, things, kinds):
    return [p for p in things if p[0] in kinds and math.dist(p[2:4], spot[:2]) < REACH]


def parts(point):
    """A plant as upright cylinders: its crown, and its trunk if it has one."""
    x, y, z = point[2:5]
    radius, low, high = FOLIAGE[point[0]]
    yield [x, y, radius, z + low, z + high]
    if low > 1:
        yield [x, y, .5, z - 1, z + low]


def block(item):
    w, d, h = item["size"]
    return [*item["pos"], math.radians(item["heading"]), w / 2 + .4, d / 2 + .4, h + .6]


class Clutter:
    """Everything near a spot that could stand in the way."""

    def __init__(self, ground, points, spot):
        self.trees = np.array([part for p in close_to(spot, points, FOLIAGE) for part in parts(p)] or [[0] * 5], float)
        self.posts = np.array([p[2:4] for p in close_to(spot, [*points, *ground.town["props"]], POSTS)] or [[1e6, 1e6]], float)
        self.boxes = np.array([block(i) for i in ground.island.items if math.dist(i["pos"][:2], spot[:2]) < REACH + 14], float)

    def hidden(self, p):
        """Which of these points are inside a crown or a building."""
        gap = np.hypot(p[:, None, 0] - self.trees[None, :, 0], p[:, None, 1] - self.trees[None, :, 1])
        leaf = (gap < self.trees[:, 2]) & (p[:, None, 2] > self.trees[:, 3]) & (p[:, None, 2] < self.trees[:, 4])
        dx, dy = p[:, None, 0] - self.boxes[None, :, 0], p[:, None, 1] - self.boxes[None, :, 1]
        c, s = np.cos(self.boxes[:, 3]), np.sin(self.boxes[:, 3])
        wall = (np.abs(dx * c - dy * s) < self.boxes[:, 4]) & (np.abs(dx * s + dy * c) < self.boxes[:, 5]) & (p[:, None, 2] < self.boxes[:, 2] + self.boxes[:, 6])
        return leaf.any(1) | wall.any(1)

    def cramped(self, eye):
        """Whether a camera here would have something right in front of the lens."""
        around = eye[None] + [[0, 0, 0], [1.6, 0, 0], [-1.6, 0, 0], [0, 1.6, 0], [0, -1.6, 0]]
        return self.hidden(around).any() or np.hypot(*(self.posts - eye[:2]).T).min() < 6

    def sees(self, eye, heads):
        t = np.linspace(.04, .97, STEPS)[:, None]
        return [not self.hidden(eye * (1 - t) + head * t).any() for head in heads]


def astray(eye, gap):
    """How far a camera stands to one side of the way through a gap in a wall, in degrees. gap is its place and the heading that leads in."""
    dx, dy = eye[0] - gap[0][0], eye[1] - gap[0][1]
    return abs((math.degrees(math.atan2(dx, dy)) - gap[1] + 180) % 360 - 180)


def overlook(ground, points, spot, guests, gap=None):
    """The camera spot with the most guests in plain view, leaning toward close and low ones. With a gap it stays where one can look out through it."""
    clutter = Clutter(ground, points, spot)
    heads = np.array([[g[0], g[1], g[2] + 1.4] for g in [spot, *guests]], float)
    best = (-1.0, ())
    for far in (11.0, 14.0, 18.0):
        for up in (2.3, 4.6, 6.6, 9.0):
            for a in np.arange(0, math.tau, math.tau / 40):
                eye = np.array([spot[0] + math.sin(a) * far, spot[1] + math.cos(a) * far, spot[2] + up])
                if not clutter.cramped(eye) and (gap is None or astray(eye, gap) < 32):
                    seen = clutter.sees(eye, heads)
                    best = max(best, (sum(seen) + 5 * seen[0] - far * .12 - up * .12, tuple(eye)))
    return [round(float(v), 2) for v in best[1]]
