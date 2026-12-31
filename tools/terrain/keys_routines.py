"""Daily routines at the two bases: who is where, hour by hour, and the way they walk there.

A squad has a list of (hour, place, what they do). Places are named below with room for the whole
squad. The engine works out each person's position from the clock alone, so time can be skipped.
"""
import heapq

import numpy as np
from shapely.geometry import Point

# what people do: the numbers match acts in walk.gdshader
ACTS = {"stand": 0, "walk": 1, "jog": 2, "jacks": 3, "pushups": 4, "squats": 5, "dance": 6, "salute": 7, "gone": -1}
# places: centre, heading, people per row, spacing
PLACES = {
    "mw parade": ((322, 608), 270, 8, 2.4), "mw workout": ((322, 620), 180, 8, 3.2), "mw barracks north": ((311, 648), 180, 10, 1.6), "mw barracks south": ((311, 562), 0, 10, 1.6),
    "mw mess": ((371, 646), 0, 6, 1.1), "mw course": ((470, 548), 90, 5, 6.5), "mw flight line": ((95, 545), 330, 5, 7.0), "mw yard": ((262, 575), 90, 5, 3.0), "mw basin": ((330, 700), 0, 8, 9.0),
    "mw range": ((422, 628), 90, 2, 3.0), "cg yard": ((-1438, -257), 270, 7, 2.2), "cg workout": ((-1430, -257), 0, 6, 3.0), "cg barracks": ((-1438, -240), 180, 8, 1.5), "cg mess": ((-1386, -235), 90, 4, 1.2),
    "cg quay": ((-1410, -372), 270, 2, 7.0), "cg pad": ((-1345, -388), 90, 4, 5.0), "cg ops": ((-1386, -290), 90, 3, 1.6),
}
SOLDIERS = [(0, "mw barracks north", "gone"), (5.5, "mw workout", "jacks"), (6.1, "mw workout", "pushups"), (6.7, "mw parade", "stand"), (7.6, "mw parade", "salute"), (7.8, "mw mess", "gone"), (8.6, None, None), (11.8, "mw mess", "gone"),
            (12.7, None, None), (16.2, "mw workout", "squats"), (16.8, "mw workout", "jacks"), (17.5, "mw parade", "stand"), (18.4, "mw parade", "salute"), (18.6, "mw mess", "gone"), (19.6, "mw yard", "stand"), (22, "mw barracks north", "gone")]
CREW = [(0, "cg barracks", "gone"), (6, "cg workout", "jacks"), (6.6, "cg workout", "pushups"), (7.1, "cg yard", "stand"), (7.8, "cg yard", "salute"), (8, "cg mess", "gone"), (8.7, None, None), (12, "cg mess", "gone"),
        (12.8, None, None), (16.6, "cg workout", "squats"), (17.6, "cg yard", "stand"), (18.4, "cg yard", "salute"), (18.6, "cg mess", "gone"), (19.6, "cg yard", "stand"), (21.8, "cg barracks", "gone")]
# squad: role, size, day, home, and what fills the morning and afternoon gaps
SQUADS = [("soldier", 12, SOLDIERS, "mw barracks north", ("mw course", "squats"), ("mw flight line", "stand")), ("soldier", 12, SOLDIERS, "mw barracks south", ("mw flight line", "stand"), ("mw course", "jacks")),
          ("soldier", 10, SOLDIERS, "mw barracks north", ("mw basin", "stand"), ("mw workout", "pushups")), ("soldier", 10, SOLDIERS, "mw barracks south", ("mw workout", "squats"), ("mw basin", "stand")),
          ("coastguard", 12, CREW, "cg barracks", ("cg quay", "stand"), ("cg pad", "stand")), ("coastguard", 10, CREW, "cg barracks", ("cg pad", "stand"), ("cg quay", "stand"))]
SHARED = {"mw parade", "mw workout", "cg yard", "cg workout"}          # squads line up side by side here


class Router:
    """Finds a way round buildings on a two-metre grid."""

    def __init__(self, lot, step=2.0):
        self.lot, self.step, self.known, self.ways = lot, step, {}, {}

    def free(self, cell):
        if cell not in self.known:
            p = Point(cell[0] * self.step, cell[1] * self.step)
            self.known[cell] = self.lot.island.land.contains(p) and not self.lot.solid.hit(p.buffer(.9))
        return self.known[cell]

    def cell(self, spot):
        x, y = (int(round(v / self.step)) for v in spot)
        near = sorted(((i, j) for i in range(-6, 7) for j in range(-6, 7)), key=lambda c: c[0] ** 2 + c[1] ** 2)
        return next(((x + i, y + j) for i, j in near if self.free((x + i, y + j))), (x, y))

    def way(self, a, b):
        key = (self.cell(a), self.cell(b))
        if key not in self.ways:
            self.ways[key] = [(x * self.step, y * self.step) for x, y in self.search(*key)][::4]
        return self.ways[key]

    def steps(self, here):
        """Free neighbours and what each costs to reach."""
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            there = (here[0] + i, here[1] + j)
            if self.free(there):
                yield there, 1.41 if i and j else 1

    def search(self, start, goal):
        queue, came, cost = [(0, start)], {start: None}, {start: 0}
        while queue and goal not in came and len(came) < 60000:
            _, here = heapq.heappop(queue)
            for there, step in self.steps(here):
                price = cost[here] + step
                if price < cost.get(there, 1e9):
                    cost[there], came[there] = price, here
                    heapq.heappush(queue, (price + np.hypot(there[0] - goal[0], there[1] - goal[1]), there))
        return trail(came, goal if goal in came else start)


def trail(came, here):
    out = []
    while here is not None:
        out.append(here)
        here = came[here]
    return out[::-1]


def slot(place, n, count):
    """Where the nth of a group stands, in rows across the way they face."""
    (x, y), heading, across, gap = PLACES[place]
    a = np.radians(heading)
    front, side = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
    row, column = divmod(n, across)
    rows = (count - 1) // across
    return np.array([x, y]) + side * (column - (min(across, count) - 1) / 2) * gap - front * (row - rows / 2) * gap, heading


def day_of(squad):
    """A squad's day with its own home and jobs filled in."""
    _, _, day, home, morning, afternoon = squad
    jobs = iter((morning, afternoon))
    for hour, place, act in day:
        if place is None:
            place, act = next(jobs)
        yield hour, home if "barracks" in place else place, act


def run(lot):
    router, out, ahead = Router(lot), [], {}
    for squad in SQUADS:
        role, size = squad[:2]
        base = squad[3][:2]
        crowd = sum(s[1] for s in SQUADS if s[3][:2] == base)
        first = ahead.get(base, 0)
        ahead[base] = first + size
        for n in range(size):
            spots = [(hour, *(slot(place, first + n, crowd) if place in SHARED else slot(place, n, size)), act, place) for hour, place, act in day_of(squad)]
            out.append(dict(role=role, look=(first + n) % 6, day=[stop(lot, router, spots[i - 1], spots[i]) for i in range(len(spots))]))
    return out


def stop(lot, router, before, now):
    """When it starts, the path there from the last place, which way to face and what to do."""
    hour, spot, heading, act, place = now
    middle = [] if place == before[4] else router.way(PLACES[before[4]][0], PLACES[place][0])[1:-1]
    path = [before[1], *middle, spot]
    return dict(hour=hour, act=ACTS[act], heading=heading, path=[[round(float(x), 1), round(float(y), 1), round(lot.island.ground(x, y) + .06, 2)] for x, y in path])
