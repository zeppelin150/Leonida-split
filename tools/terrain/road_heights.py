"""Road heights: follows the ground, lifts over water, and limits the ramps."""
import heapq
import math

import cv2
import numpy as np
from shapely.geometry import LineString

from roads import CLASSES

RAMP = 0.06         # steepest bridge approach
HILL = 0.11         # steepest road on natural ground
LOW = 1.35          # no road lower than this above the sea


class Ground:
    """Bilinear lookup into a height field by local metres."""

    def __init__(self, height, size):
        self.h, self.size = height, size

    def pixel(self, x, y):
        rows, cols = self.h.shape
        return (x / self.size[0] + 0.5) * (cols - 1), (0.5 - y / self.size[1]) * (rows - 1)

    def at(self, x, y):
        c, r = self.pixel(x, y)
        c, r = min(max(c, 0), self.h.shape[1] - 1.001), min(max(r, 0), self.h.shape[0] - 1.001)
        i, j, u, v = int(r), int(c), c - int(c), r - int(r)
        h = self.h
        return float((h[i, j] * (1 - u) + h[i, j + 1] * u) * (1 - v) + (h[i + 1, j] * (1 - u) + h[i + 1, j + 1] * u) * v)


def resample(pts, step=8.0):
    line = LineString(pts)
    n = max(1, round(line.length / step))
    return [line.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]


def soften(values, passes=6):
    v = np.array(values, float)
    for _ in range(passes):
        if len(v) > 2:
            v[1:-1] = (v[:-2] + 2 * v[1:-1] + v[2:]) / 4
    return v


def sample_edges(graph, ground, decks):
    samples, links = {}, {}
    for a, b, data in graph.edges(data=True):
        pts = resample(data["pts"])
        raw = [ground.at(*p) for p in pts]
        wet = np.array(raw) < 0
        z = soften(np.maximum(raw, LOW))
        z = np.where(wet, np.maximum(z, deck_heights(pts, wet, decks.get(data["name"], 3.2))), z)
        ids = [("n", a if near(pts[0], a) else b)] + [(id(data), i) for i in range(1, len(pts) - 1)]
        ids.append(("n", b if near(pts[0], a) else a))
        data.update(xy=pts, ids=ids, wet=wet)
        for i, node in enumerate(ids):
            samples[node] = max(samples.get(node, -9), float(z[i]))
            if i:
                gap = math.dist(pts[i - 1], pts[i])
                links.setdefault(node, []).append((ids[i - 1], gap))
                links.setdefault(ids[i - 1], []).append((node, gap))
    return samples, links


def deck_heights(pts, wet, deck):
    """Level with the given height, or, for a pair, an arch that climbs from the first at the shore toward the second."""
    if not isinstance(deck, tuple):
        return deck
    gone = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(pts, pts[1:])])])
    dry = gone[~wet] if (~wet).any() else gone[[0, -1]]
    return np.minimum(deck[0] + np.abs(gone[:, None] - dry).min(axis=1) * RAMP * .92, deck[1])


def near(p, q):
    return math.dist(p, q) < 0.3


def raise_ramps(samples, links, seeds, grade):
    """Lifts roads near the seeds so nothing drops away faster than the grade (fills, never cuts)."""
    heap = [(-samples[n], str(n), n) for n in seeds]
    heapq.heapify(heap)
    while heap:
        z, _, node = heapq.heappop(heap)
        if -z < samples[node] - 1e-6:
            continue
        for other, gap in links.get(node, ()):
            floor = -z - grade * gap
            if floor > samples[other] + 1e-6 and floor > LOW:
                samples[other] = floor
                heapq.heappush(heap, (-floor, str(other), other))


def solve(graph, ground, decks):
    samples, links = sample_edges(graph, ground, decks)
    bridges = {i for _, _, d in graph.edges(data=True) for i, w in zip(d["ids"], d["wet"]) if w}
    raise_ramps(samples, links, bridges, RAMP)
    raise_ramps(samples, links, list(samples), HILL)
    for _, _, data in graph.edges(data=True):
        data["z"] = np.array([samples[i] for i in data["ids"]])
        lift = data["z"] - np.array([ground.at(*p) for p in data["xy"]])
        data["deck"] = data["wet"] | (lift > 2.2)


def steepest(graph):
    worst = (0, "")
    for _, _, d in graph.edges(data=True):
        gaps = [math.dist(p, q) for p, q in zip(d["xy"], d["xy"][1:])]
        worst = max(worst, (float(np.max(np.abs(np.diff(d["z"])) / np.maximum(gaps, 1))), d["name"]))
    return worst


def grade_terrain(graph, ground, cell):
    """Cuts and fills the land so it meets the road edges."""
    height = ground.h
    line_z = np.zeros(height.shape, np.float32)
    half = np.zeros(height.shape, np.float32)
    source = np.ones(height.shape, np.uint8)
    for _, _, d in sorted(graph.edges(data=True), key=lambda e: CLASSES[e[2]["kind"]][4]):
        width, _, _, walk, _ = CLASSES[d["kind"]]
        px = np.round([ground.pixel(*p) for p in d["xy"]]).astype(int)
        for i in range(len(px) - 1):
            if d["deck"][i] or d["deck"][i + 1]:
                continue
            ends = tuple(map(int, px[i])), tuple(map(int, px[i + 1]))
            cv2.line(line_z, *ends, float(d["z"][i] + d["z"][i + 1]) / 2, 1)
            cv2.line(half, *ends, width / 2 + walk + 1.5, 1)
            cv2.line(source, *ends, 0, 1)
    dist, labels = cv2.distanceTransformWithLabels(source, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    z_of, half_of = np.zeros(labels.max() + 1, np.float32), np.zeros(labels.max() + 1, np.float32)
    on = source == 0
    z_of[labels[on]], half_of[labels[on]] = line_z[on], half[on]
    away = np.clip((dist * cell - half_of[labels]) / 14.0, 0, 1)
    weight = (1 - away * away * (3 - 2 * away)) * (height > 0)
    target = cv2.GaussianBlur(z_of[labels], (0, 0), 1.5) - 0.12
    return (height * (1 - weight) + target * weight).astype(np.float32)
