#!/usr/bin/env python3
"""How high every street runs: on the ground, on a bridge or on a raised freeway.

The game's lists have no streets and the drawn map has no heights. What stands beside a street
gives it away: lamps, cones, barriers and signs along a raised freeway stand on its deck, one
after another in a smooth line. Each street takes the smoothest way up and down that passes
most of what stands beside it, and streets that meet do so at the same height.
"""
import collections
import re

import numpy as np
from scipy import sparse
from scipy.ndimage import gaussian_filter1d
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
import shapely

import ground
import kinds
import pieces

STEP = 6.0          # metres between heights along a street
LEVELS, RISE = 100, 0.5          # how many heights are tried at each step, and how far apart they are
BELOW = 8          # how many of them lie under the ground
ORDER = ("motorway", "trunk", "primary", "motorway_link", "primary_link", "secondary", "secondary_link", "tertiary", "residential", "unclassified", "service", "track", "pedestrian", "path", "rail", "light_rail", "monorail")
REACH = {"motorway": 11.0, "trunk": 11.0, "primary": 10.0, "motorway_link": 7.5, "secondary": 9.0, "tertiary": 8.0, "residential": 7.0}          # how far to the side things may stand
MAIN = {"motorway": 0.2, "trunk": 0.2, "motorway_link": 0.2, "rail": 0.35, "light_rail": 0.1, "monorail": 0.1}          # roads that keep their own slope whatever the ground does, and how much a step on the ground is worth to them
SMALL = 0.7          # and to the others, which follow the ground
UNDER_TOP = 2.0          # a deck lies about this far below the top of its piece of bridge
SIGNS = [(re.compile(r"^prop_am_streetlight"), 1.5, 0.9), (re.compile(r"^prop_am_(barrier_(concrete|plastic|impact|metal)|fencetech_barrier)"), 0.8, 0.0),
         (re.compile(r"^prop_am_(roadcone|traffic(drum|barricade))"), 0.6, 0.0), (re.compile(r"^prop_am_rub_(litter|tyre_debris)"), 0.4, 0.0), (re.compile(r"^prop_am_sign_"), 0.8, 0.3)]
RAILSIDE = [(re.compile(r"^prop_am_rail_(sleepers|signals|points|buffer|sign)"), 0.8, 0.0)]
RAISED = 1.3          # metres over the ground at which a street needs a deck


def spot(point):
    """Points within half a metre of each other are the same place."""
    return round(float(point[0]) * 2), round(float(point[1]) * 2)


class Chains:
    """Joins the drawn pieces of a street, straightest first, so that heights are found over long stretches."""

    def __init__(self, streets):
        self.streets = streets
        self.ends = collections.defaultdict(list)
        for n, (kind, _, line) in enumerate(streets):
            self.ends[kind, spot(line[0])].append((n, 0))
            self.ends[kind, spot(line[-1])].append((n, 1))
        self.used = set()

    def onward(self, n, end):
        """The unused piece that carries on straightest from this end."""
        kind, _, line = self.streets[n]
        here, before = (line[-1], line[-2]) if end else (line[0], line[1])
        ahead, best = here - before, None
        for other, side in self.ends[kind, spot(here)]:
            if other in self.used:
                continue
            points = self.streets[other][2]
            turn = points[1] - points[0] if side == 0 else points[-2] - points[-1]
            straight = float(ahead @ turn) / max(np.hypot(*ahead) * np.hypot(*turn), 1e-6)
            if straight > 0.7 and (best is None or straight > best[0]):
                best = straight, other, side
        return best and best[1:]

    def grow(self, n, end):
        """[(piece, turned round)] onward from one end."""
        found = []
        while (step := self.onward(n, end)) is not None:
            n, side = step
            self.used.add(n)
            found.append((n, side == 1))
            end = 1 - side
        return found

    def all(self):
        """[(kind, [(piece, turned round)])], the most important first."""
        order = sorted(range(len(self.streets)), key=lambda n: (ORDER.index(self.streets[n][0]), -len(self.streets[n][2])))
        for n in order:
            if n not in self.used:
                self.used.add(n)
                ahead, back = self.grow(n, 1), self.grow(n, 0)
                yield self.streets[n][0], [(m, not turned) for m, turned in reversed(back)] + [(n, False)] + ahead


def walk(lines, bridges):
    """Points every few metres along joined lines, corners kept: (points, on a bridge, piece, index of the line's own points)."""
    points, over, corner = [], [], []
    for line, bridge in zip(lines, bridges):
        for a, b in zip(line[:-1], line[1:]):
            count = max(1, int(np.ceil(np.hypot(*(b - a)) / STEP)))
            corner.append((len(points), spot(a)))
            points += [a + (b - a) * t for t in np.arange(count) / count]
            over += [bridge] * count
    corner.append((len(points), spot(lines[-1][-1])))
    points.append(lines[-1][-1])
    over.append(over[-1])
    return np.array(points), np.array(over), corner


class Spans:
    """The pieces of bridge and raised freeway in the lists, or of railway."""

    def __init__(self, lists, wanted):
        size = lists.size
        found = np.where(lists.mask(wanted) & (size[:, :2].max(1) > 14) & (size[:, :2].max(1) < 420) & (size[:, :2].min(1) > 5))[0]
        self.top = pieces.middles(lists, found)[:, 2] + size[found, 2] / 2
        self.tree = shapely.STRtree(pieces.outlines(lists, found))

    def over(self, points):
        """(step, top) of each piece that a step lies in."""
        step, piece = self.tree.query(shapely.points(points), predicate="within")
        return step, self.top[piece]


class Heights:
    def __init__(self, lists, heights, signs=None, wanted=kinds.span):
        self.heights, self.spans = heights, Spans(lists, wanted)
        at, up, worth = [], [], []
        for pattern, value, lift in signs or SIGNS:
            found = lists.at[lists.mask(pattern.match)]
            high = found[:, 2] - ground.height_at(heights, found[:, :2]) > 2.5
            at.append(found[:, :2])
            up.append(found[:, 2] - np.where(high, lift, 0.0))
            worth.append(np.full(len(found), value))
        self.at, self.up, self.worth = np.concatenate(at), np.concatenate(up), np.concatenate(worth)
        self.tree = cKDTree(self.at)
        self.known = {}

    def beside(self, points, reach):
        """(step, height, worth) of everything standing beside a street."""
        near = np.unique(np.concatenate([np.array(n, int) for n in self.tree.query_ball_point(points, reach)] or [np.zeros(0, int)]))
        if not len(near):
            return np.zeros(0, int), np.zeros(0), np.zeros(0)
        _, step = cKDTree(points).query(self.at[near])
        return step, self.up[near], self.worth[near]

    def ground_line(self, kind, points, over):
        """The ground along a street, straight across under its bridges, and the line that its heights are counted from."""
        floor = ground.height_at(self.heights, points)
        land = np.maximum(floor, 1.0)
        line = land.copy()
        if over.any() and not over.all():
            line[over] = np.interp(np.flatnonzero(over), np.flatnonzero(~over), land[~over])
        return floor, land, gaussian_filter1d(line, 12 if kind in MAIN else 2, mode="nearest") - BELOW * RISE

    def worths(self, kind, points, over, corner):
        """How good each height is at each step, the lowest height tried there, and what stands beside."""
        floor, land, base = self.ground_line(kind, points, over)
        level = base[:, None] + np.arange(LEVELS) * RISE
        good = np.zeros(level.shape)
        step, up, worth = self.beside(points, REACH.get(kind, 5.0))
        np.add.at(good, step, worth[:, None] * np.exp(-((level[step] - up[:, None]) / 0.6) ** 2))
        good = np.minimum(good, 3.0)
        carried = over.copy()
        if kind in MAIN or over.any():
            carried |= self.add_spans(good, level, points, land, over | (kind in MAIN))
        firm = (floor > 0.3) & ~carried
        good += np.where(firm, MAIN.get(kind, SMALL), 0.0)[:, None] * np.exp(-((level - land[:, None]) / 0.7) ** 2)
        good -= 3.0 * (level < land[:, None] - 1.0) + np.where(carried, 0.0, 0.012)[:, None] * np.maximum(level - land[:, None], 0.0)
        for n, place in corner:
            if place in self.known:
                good[n] += 8.0 * np.exp(-((level[n] - self.known[place]) / 0.7) ** 2)
        return good, base, (step, up, worth), land, firm

    def add_spans(self, good, level, points, land, wanted):
        """Heights just under the top of a piece of bridge are good ones. Returns the steps that such a piece carries."""
        step, top = self.spans.over(points)
        ok = wanted[step] & (top > land[step] + 5.0)
        step, top = step[ok], top[ok]
        extra = np.zeros(good.shape)
        np.maximum.at(extra, step, 0.3 * np.exp(-((level[step] - (top[:, None] - UNDER_TOP)) / 1.5) ** 2))
        good += extra
        return np.bincount(step, minlength=len(points)) > 0

    @staticmethod
    def best(good, base, long, own_slope):
        """The way through the heights with the most good and the least climbing."""
        count = len(good)
        moves = np.arange(-3, 4)
        came = np.zeros((count, LEVELS), np.int8)
        total = good[0].copy()
        wide = np.full(LEVELS + 6, -1e9)
        for n in range(1, count):
            wide[3:-3] = total
            climb = ((base[n] - base[n - 1]) * own_slope - moves * RISE) / long[n - 1]
            options = np.stack([wide[3 + m:3 + m + LEVELS] for m in moves]) - (38.0 * climb ** 2)[:, None]
            pick = options.argmax(0)
            came[n] = moves[pick]
            total = options[pick, np.arange(LEVELS)] + good[n]
        way = np.zeros(count, int)
        way[-1] = int(total.argmax())
        for n in range(count - 1, 0, -1):
            way[n - 1] = way[n] + came[n, way[n]]
        return base + way * RISE

    def smooth(self, way, beside, land, firm, corner, hold):
        """Evens the steps out, held by what stands beside the street, by the ground and by the streets it meets."""
        count = len(way)
        if count < 4:
            return way
        step, up, worth = beside
        ok = np.abs(up - way[step]) < 1.2
        pull = np.bincount(step[ok], worth[ok], count).astype(float)
        target = np.bincount(step[ok], worth[ok] * up[ok], count).astype(float)
        flat = firm & (np.abs(land - way) < 1.2)
        pull += hold * flat + 0.01
        target += hold * flat * land + 0.01 * way
        for n, place in corner:
            if place in self.known and abs(self.known[place] - way[n]) < 2.5:
                pull[n] += 30.0
                target[n] += 30.0 * self.known[place]
        bend = sparse.diags([1.0, -2.0, 1.0], [0, 1, 2], shape=(count - 2, count))
        return spsolve((sparse.diags(pull) + 12.0 * bend.T @ bend).tocsc(), target)

    def run(self, kind, lines, bridges):
        """(points, heights, whether raised) along joined lines."""
        points, over, corner = walk(lines, bridges)
        long = np.maximum(np.hypot(*np.diff(points, axis=0).T), 1.0)
        good, base, beside, land, firm = self.worths(kind, points, over, corner)
        main = kind in MAIN
        up = self.smooth(self.best(good, base, long, main), beside, land, firm, corner, 0.15 if main else 1.5)
        for n, place in corner:
            self.known.setdefault(place, float(up[n]))
        return points, up, corner


def solve(streets, lists, heights, rails=False):
    """[(kind, points, heights)] for every street or railway, joined where they carry straight on."""
    work, found = Heights(lists, heights, RAILSIDE, kinds.track) if rails else Heights(lists, heights), []
    for kind, pieces in Chains(streets).all():
        lines = [streets[n][2][::-1] if turned else streets[n][2] for n, turned in pieces]
        points, up, _ = work.run(kind, lines, [streets[n][1] for n, _ in pieces])
        found.append((kind, points, up))
    return found


def raised(points, up, heights, height_at=ground.height_at):
    """Which steps need a deck because the ground is well below them."""
    return up - height_at(heights, points) > RAISED
