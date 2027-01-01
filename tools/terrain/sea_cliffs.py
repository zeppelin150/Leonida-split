"""The sea cliffs of Islas del Sol as rows: where each stretch stands, which of its ends are free, and the stretches that let a row run out.

A row stops where the land behind it gets low, and there one saw the bare side of its last stretch, as high as a house. So two or three more follow along the coast, each sunk
deeper than the one before, until the last has its top just over the water.
"""
import numpy as np

WIDE = 7.5                      # half a stretch's width
CROWN, FALL = 10.72, .05        # the rock's top at the front of its lot, and how far it falls for every metre to the land: the same as in tools/models/designs/rocks.py
LAST = 1.7                      # a row may end with a top this far over the sea
DOWN = (2.1, 2.9, 2.4)          # how much lower each of the last ones is than the one before
OVERLAP = 4.4
SHORE = 1.                      # where the water's edge runs through a lot, in front of its middle
ORDER = (4, 2, 1, 3)            # the one in steps first


class Cliff:
    """One stretch. Its front looks out to sea."""

    def __init__(self, item):
        a = np.radians(item["heading"])
        self.item, self.at, self.ends = item, np.array(item["pos"], float), [WIDE, WIDE]          # its ends to the left and to the right, seen from the land
        self.front, self.side = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])

    def own(self, x, y):
        """Across and ahead, in its own metres."""
        dx, dy = x - self.at[0], y - self.at[1]
        return dx * self.side[0] + dy * self.side[1], dx * self.front[0] + dy * self.front[1]

    def on(self, x, y, back, front):
        """Which places lie on its part of the coast, from so far behind its middle to so far before it."""
        across, ahead = self.own(x, y)
        return (across > -self.ends[0]) & (across < self.ends[1]) & (ahead > back) & (ahead < front)

    def top(self, x, y):
        """The height of its rock over these places."""
        return self.at[2] + CROWN - FALL * (3.5 - self.own(x, y)[1])

    def beyond(self, way, far=0.):
        """A place on its middle line, so far past its left (-1) or its right (1) end."""
        return self.at[:2] + self.side * (WIDE + far) * way


def stretches(items):
    return [Cliff(item) for item in items if item["type"] == "sea_cliff"]


def free_ends(row):
    """Every stretch with the sides, -1 or 1, on which no other one goes on."""
    for one in row:
        for way in (-1, 1):
            x, y = one.beyond(way, .4)
            if not any(other.on(x, y, -6, 5) for other in row if other is not one):
                yield one, way


def waters_edge(ground, at, out, reach=14):
    """How far before this place the land ends."""
    far = np.arange(reach, -reach, -.5)
    dry = [s for s in far if ground(at[0] + out[0] * s, at[1] + out[1] * s) > 0]
    return dry[0] if dry else 0.


def run_out(items, ground):
    """The stretches that are missing at the free ends of the rows. ground(x, y) is the height of the land."""
    row, more = stretches(items), []
    for one, way in list(free_ends(row)):
        last, step = one, 0
        while last.at[2] + 11 > LAST:
            last = Cliff(_next(last, way, step, ground))
            more.append(last.item)
            step += 1
    return more


def _next(last, way, step, ground):
    """One more stretch beside the last one, lower than it and along the water's edge."""
    at = last.beyond(way, WIDE - OVERLAP)
    here, ahead = (waters_edge(ground, at + last.side * way * s, last.front) for s in (-4, 5))
    turn = np.degrees(np.arctan2(ahead - here, 9)) * way
    heading = (last.item["heading"] - np.clip(turn, -25, 25)) % 360
    at = at + last.front * np.clip((here + ahead) / 2 - SHORE, -2.5, 2.5)
    number = ORDER[(ORDER.index(int(last.item["model"][-2:])) + 1) % 4] if step else 4 if not last.item["model"].endswith("4") else 2
    low = max(last.at[2] - DOWN[step % 3], LAST - 11.3)
    return dict(last.item, model=f"sol_sea_cliff_{number:02d}", pos=[round(float(at[0]), 2), round(float(at[1]), 2), round(float(low), 2)], heading=round(float(heading), 1))
