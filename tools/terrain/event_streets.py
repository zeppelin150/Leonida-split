"""Driving directions for event vehicles, over the same lanes the everyday traffic uses."""
import heapq
import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree


class Streets:
    def __init__(self, lanes):
        self.lanes = lanes
        self.long = [sum(math.dist(a[:2], b[:2]) for a, b in zip(lane["pts"], lane["pts"][1:])) for lane in lanes]
        self.where = [(n, i) for n, lane in enumerate(lanes) for i in range(len(lane["pts"]))]
        self.tree = cKDTree([lanes[n]["pts"][i][:2] for n, i in self.where])
        self.extra = self.links()

    def groups(self):
        """Which lanes hang together: everyday traffic keeps to its own group."""
        count = len(self.lanes)
        pairs = [(n, m) for n, lane in enumerate(self.lanes) for m in lane["next"]]
        rows, cols = zip(*pairs)
        return connected_components(coo_matrix((np.ones(len(pairs)), (rows, cols)), shape=(count, count)), directed=False)[1]

    def links(self, gap=46.0):
        """Short hops between lanes that nearly meet but belong to different groups, so events can cross."""
        group, starts = self.groups(), cKDTree([lane["pts"][0][:2] for lane in self.lanes])
        return [[m for m in starts.query_ball_point(lane["pts"][-1][:2], gap) if group[m] != group[n]] for n, lane in enumerate(self.lanes)]

    def heading(self, n, i):
        pts = self.lanes[n]["pts"]
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        return math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])) % 360

    def near(self, spot, reach=45.0, heading=None):
        """The closest point of each lane passing a spot: (distance, lane, index), nearest first."""
        best = {}
        for k in self.tree.query_ball_point(spot[:2], reach):
            n, i = self.where[k]
            away = math.dist(self.lanes[n]["pts"][i][:2], spot[:2])
            if heading is not None and abs((self.heading(n, i) - heading + 180) % 360 - 180) > 60:
                continue
            if away < best.get(n, (1e9,))[0]:
                best[n] = (away, n, i)
        return sorted(best.values()) if best or reach > 900 else self.near(spot, reach * 1.6, heading)

    def search(self, starts):
        """Shortest way from any of the starting lanes to every other: lane -> (cost, lane before)."""
        costs, queue = {}, [(cost, n, None) for cost, n in starts]
        heapq.heapify(queue)
        while queue:
            cost, n, before = heapq.heappop(queue)
            if n in costs:
                continue
            costs[n] = (cost, before)
            for m in [*self.lanes[n]["next"], *self.extra[n]]:
                if m not in costs:
                    heapq.heappush(queue, (cost + self.long[m], m, n))
        return costs

    def route(self, start, end, reach=45.0, leaving=None, arriving=None):
        """Points [x, y, z] along the lanes from near one spot to near another. If no way obeys the headings
        asked for, it gives up on them, then looks for lanes further off."""
        for wide in (1, 2, 4):
            for a, b in ((leaving, arriving), (None, arriving), (leaving, None), (None, None)):
                found = self.attempt(start, end, reach * wide, a, b)
                if found:
                    return found
        raise ValueError(f"no way from {start} to {end}")

    def closest(self, spot, reach, heading):
        return {n: (away, i) for away, n, i in self.near(spot, reach, heading)[:6]}

    def attempt(self, start, end, reach, leaving, arriving):
        first, last = self.closest(start, reach, leaving), self.closest(end, reach, arriving)
        same = next((n for n in first if n in last and first[n][1] < last[n][1]), None)
        if same is not None:
            return self.points([same], first[same][1], last[same][1])
        chain = self.cheapest(self.search([(away * 3, n) for n, (away, _) in first.items()]), first, last)
        return chain and self.points(chain, first[chain[0]][1], last[chain[-1]][1])

    def cheapest(self, costs, first, last):
        """The lanes of the quickest way to any of the last ones, in the order they are driven."""
        there = [n for n in last if n in costs and not (n in first and costs[n][1] is None)]
        if not there:
            return None
        chain = [min(there, key=lambda n: costs[n][0] + last[n][0] * 3 + self.long[n] * last[n][1] / len(self.lanes[n]["pts"]))]
        while costs[chain[-1]][1] is not None:
            chain.append(costs[chain[-1]][1])
        return chain[::-1]

    def points(self, chain, enter, leave):
        """The lanes of a route end to end, from one point on the first to one on the last."""
        pts = []
        for k, n in enumerate(chain):
            line = self.lanes[n]["pts"]
            pts += line[enter if k == 0 else 0:leave + 1 if k == len(chain) - 1 else len(line)]
        return tidy(pts)


def tidy(pts, step=3.0):
    """Drops points that sit on top of each other."""
    out = [list(pts[0])]
    for p in pts[1:]:
        if math.dist(p[:2], out[-1][:2]) >= step:
            out.append(list(p))
    return out


def joined(*parts):
    """Several lines end to end, with corners rounded a little."""
    pts = tidy([p for part in parts for p in part], 1.5)
    return pts


def travelled(pts):
    return sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:]))


def spaced(pts, gap):
    """Evenly spaced points along a line."""
    at = np.cumsum([0, *[math.dist(a, b) for a, b in zip(pts, pts[1:])]])
    count = max(2, int(at[-1] / gap) + 1)
    return [[round(float(np.interp(s, at, [p[k] for p in pts])), 2) for k in range(3)] for s in np.linspace(0, at[-1], count)]
