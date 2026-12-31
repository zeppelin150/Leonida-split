"""The sea floor beyond the main map, out past the far keys and the reef lights.

Shallow banks run east along the chain of keys, with channels between them. To the south the
floor drops into a channel, rises to the reef and then falls away. To the north and west it goes
deep. It starts from whatever depth the main map has at its edge, so there is no step between them.

The sheet was first drawn with the far keys to the west. East of TURN it is read backwards, which
puts the same banks on the other side and leaves the sea floor round the main island as it was.
Positions are metres from the main island's centre, east then north.
"""
import cv2
import numpy as np

from heights import fractal

CELL = 25.0
WEST, EAST, SOUTH, NORTH = -4600.0, 9000.0, -4600.0, 4000.0
DRAWN = -9000.0, 4600.0          # west and east ends of the sheet as drawn
TURN = 2400.0, 2900.0
DEEPEST = -24.0
# depth along the chain as drawn, west to east, and what to add to it going north
ALONG = ((-9000, -24), (-8000, -21), (-7300, -13), (-6700, -7), (-5750, -5), (-4900, -8.5), (-4300, -8), (-3780, -5.5), (-3100, -9), (-2700, -10), (-2190, -7), (-1700, -9),
         (1500, -9), (2130, -14), (3000, -18), (4200, -24), (4600, -24))
ACROSS = ((-4600, -22), (-3900, -18), (-3200, -11), (-2700, -4), (-2250, 2), (-1700, -2.5), (-1236, 0), (350, 0), (700, -4), (1236, -12), (1800, -18), (4000, -22))
FALL = ((-4600, -19), (-3500, -8), (-2650, 0))          # and what to add out west, where no keys are left
CUTS = [((-1713, -1100), (-1713, -3250), 72, -13.0)]          # dredged channels: two ends, half width, depth
JOIN = 700.0          # metres over which the main map's edge gives way to the open sea


def steps(x, table):
    """Straight lines between the points of a table, with the corners taken off."""
    at, value = zip(*table)
    return np.interp(x, at, value)


def open_floor(x, y, noise):
    """The banks and channels, bent by the noise so they don't run in straight lines."""
    drift = cv2.flip(noise, -1)
    floor = steps(x + noise * 700, ALONG) + steps(y + drift * 420, ACROSS) + noise * 1.6
    return np.clip(floor, DEEPEST, -2.5)


def from_edge(x, y, main, size):
    """The main map's depth at the nearest point of its edge, and how far away that is."""
    half_w, half_h = size[0] / 2, size[1] / 2
    near_x, near_y = np.clip(x, -half_w, half_w), np.clip(y, -half_h, half_h)
    rows, cols = main.shape
    soft = cv2.GaussianBlur(main, (0, 0), 6)
    u = ((near_x / size[0] + .5) * (cols - 1)).astype(np.float32)
    v = ((.5 - near_y / size[1]) * (rows - 1)).astype(np.float32)
    return cv2.remap(soft, u, v, cv2.INTER_LINEAR), np.hypot(x - near_x, y - near_y)


def cut(floor, x, y):
    """Dredges the channels through the reef."""
    for (ax, ay), (bx, by), half, depth in CUTS:
        long = (bx - ax) ** 2 + (by - ay) ** 2
        t = np.clip(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / long, 0, 1)
        away = np.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay))
        blend = np.clip(1 - (away - half) / 110, 0, 1)
        blend = blend * blend * (3 - 2 * blend)
        floor = floor * (1 - blend) + np.minimum(floor, depth) * blend
    return floor


def ease(v):
    v = np.clip(v, 0, 1)
    return v * v * (3 - 2 * v)


def sheet():
    """The banks and channels as they were drawn."""
    x, y = np.meshgrid(np.arange(DRAWN[0], DRAWN[1] + 1, CELL, dtype=np.float32), np.arange(NORTH, SOUTH - 1, -CELL, dtype=np.float32))
    noise = cv2.GaussianBlur(fractal(x.shape, 77, first=9, octaves=4), (0, 0), 2)
    return cv2.GaussianBlur(open_floor(x, y, noise).astype(np.float32), (0, 0), 7)


def turned_round(x):
    """The sheet as it lies now, for the grid's own columns."""
    drawn, east = sheet(), x[0]

    def columns(at):
        return drawn[:, np.clip(np.round((at - DRAWN[0]) / CELL), 0, drawn.shape[1] - 1).astype(int)]
    near = np.maximum(columns(east) + steps(east, FALL), DEEPEST)
    t = ease((east - TURN[0]) / (TURN[1] - TURN[0]))
    return (near * (1 - t) + columns(-east) * t).astype(np.float32)


def build(main, size):
    """The whole floor as a grid. main is the main map's height field and size its width and height."""
    x, y = np.meshgrid(np.arange(WEST, EAST + 1, CELL, dtype=np.float32), np.arange(NORTH, SOUTH - 1, -CELL, dtype=np.float32))
    edge, away = from_edge(x, y, main.astype(np.float32), size)
    t = ease(away / JOIN)
    return np.minimum(cut(edge * (1 - t) + turned_round(x) * t, x, y), -.5).astype(np.float32)


def sample(floor, x, y):
    """Depth at any points, as arrays."""
    u, v = (np.asarray(x, np.float32) - WEST) / CELL, (NORTH - np.asarray(y, np.float32)) / CELL
    return cv2.remap(floor, np.atleast_2d(u), np.atleast_2d(v), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def at(floor, x, y):
    return float(sample(floor, [[x]], [[y]])[0, 0])
