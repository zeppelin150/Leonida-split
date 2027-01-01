"""The sky's light on a whole picture at once, for quick.py.

Every point of a picture would have to look in all directions of the sky, which is most of the work in drawing it. So each asks in a sixth of them, and then
neighbours on one surface share what they found. Everything is laid out in sheets and lines of short numbers, because then the machine does eight or sixteen
points in one go.
"""
import numpy as np
from numba import njit

from .raster import HOW, IN


@njit(**IN)
def chance(x, y, k):
    """A whole number that looks random but is always the same at one point."""
    h = (x * 73856093) ^ (y * 19349663) ^ (k * 83492791)
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffffffff
    return (h ^ (h >> 21)) * 2654435761 & 0xffffffffffffff


@njit(**IN)
def jitter(c, k, width):
    """The k-th small step to one side taken out of such a number."""
    return (((c >> (5 * k)) & 31) / 31. - .5) * width


@njit(**HOW)
def asked(s, spots, found, line, free, face, sums):
    """For every second point a sixth of the sky's light, in four sheets, and a 1 in the fifth. Its neighbours ask for the other sixths. A row is done in three
    goes: those that ask the same directions are lined up first, so that eight or sixteen ask at once. What comes after found is room to work in."""
    for y in range(spots.shape[1]):
        for r in range(3):
            many = _lined(spots, line, sums, y, (3 * (y & 1) + 4 * r) % 6)
            for k in range(3 * (y & 1) + r, len(s.domes), 6):
                _free(s, k, line, free, many)
                _facing(s, k, line, free, face, many)
                for c in range(4):
                    _add(s.dome_light[k, 3 + c] * s.guess[0] if c < 3 else .5, face if c < 3 else free, sums, c, many)
            for i in range(many):
                x = int(line[16, i])
                found[0, y, x], found[1, y, x], found[2, y, x], found[3, y, x], found[4, y, x] = sums[0, i], sums[1, i], sums[2, i], sums[3, i], len(s.domes) / 12


@njit(**IN)
def _lined(spots, line, sums, y, first):
    """Every sixth point of a row, side by side: place, way, ten small steps to one side and its number in the row. Says how many there are."""
    many = np.uint64(0)
    for x in range(first, spots.shape[2], 6):
        if spots[3, y, x] != 0 or spots[4, y, x] != 0 or spots[5, y, x] != 0:
            c = chance(x, y, 2)
            for i in range(6):
                line[i, many] = spots[i, y, x]
            for i in range(10):
                line[6 + i, many] = jitter(c, i, 3.)
            for i in range(4):
                sums[i, many] = 0
            line[16, many] = x
            many += np.uint64(1)
    return many


@njit(**IN)
def _free(s, k, line, free, many):
    """Which points of a line see direction k of the sky: 1 or 0. Outside its map nothing is in the way."""
    f, j, short = s.dome_frames, 6 + 2 * ((k // 6) % 5), np.float32
    a0, a1, a2, a3 = short(f[k, 0, 0]), short(f[k, 0, 1]), short(f[k, 0, 2]), short(f[k, 0, 3])
    b0, b1, b2, b3 = short(f[k, 1, 0]), short(f[k, 1, 1]), short(f[k, 1, 2]), short(f[k, 1, 3])
    c0, c1, c2, lift = short(f[k, 2, 0]), short(f[k, 2, 1]), short(f[k, 2, 2]), short(f[k, 3, 0] * 1.5)
    none, one, side = short(0), short(1), short(s.domes.shape[2])
    for i in range(many):
        p, q, r = line[0, i] + line[3, i] * lift, line[1, i] + line[4, i] * lift, line[2, i] + line[5, i] * lift
        x, y, z = a0 * p + a1 * q + a2 * r + a3 + line[j, i], b0 * p + b1 * q + b2 * r + b3 + line[j + 1, i], c0 * p + c1 * q + c2 * r + lift
        u, v = np.uint32(min(max(x, none), side - one)), np.uint32(min(max(y, none), side - one))
        hidden = (s.domes[k, v, u] > z) & (x >= none) & (y >= none) & (x < side) & (y < side)
        free[i] = none if hidden else one


@njit(**IN)
def _facing(s, k, line, free, face, many):
    a, b, c, none = np.float32(s.dome_light[k, 0]), np.float32(s.dome_light[k, 1]), np.float32(s.dome_light[k, 2]), np.float32(0)
    for i in range(many):
        face[i] = max(a * line[3, i] + b * line[4, i] + c * line[5, i], none) * free[i]


@njit(**IN)
def _add(strong, row, sums, c, many):
    strong = np.float32(strong)
    for i in range(many):
        sums[c, i] += strong * row[i]


@njit(**HOW)
def shared(found, spots, out, row):
    """Every point takes in what its neighbours on the same surface found. In any six by six of them those that asked have seen the whole sky three times over.
    Goes through the neighbours one after another for a whole row, so that many points go at once. The fifth sheet is above nothing where there were any."""
    for y in range(spots.shape[1]):
        for j in range(max(y - 3, 0), min(y + 3, spots.shape[1])):
            for i in range(-3, 3):
                here, there, many = np.uint64(max(-i, 0)), np.uint64(max(i, 0)), np.uint64(spots.shape[2] - abs(i))
                _alike(found, spots, row, y, j, here, there, many)
                for c in range(5):
                    for x in range(many):
                        out[c, y, x + here] += row[x] * found[c, j, x + there]
        for c in range(5):
            for x in range(spots.shape[2]):
                out[c, y, x] /= max(out[4, y, x], np.float32(1e-9))


@njit(**IN)
def _alike(found, spots, row, y, j, here, there, many):
    """1 for each point of a row whose neighbour asked and lies on the same surface."""
    thick, like, one, none = np.float32(.015), np.float32(.85), np.float32(1), np.float32(0)
    for x in range(many):
        h, t = x + here, x + there
        a, b, c = spots[3, y, h], spots[4, y, h], spots[5, y, h]
        off = (spots[0, j, t] - spots[0, y, h]) * a + (spots[1, j, t] - spots[1, y, h]) * b + (spots[2, j, t] - spots[2, y, h]) * c
        same = spots[3, j, t] * a + spots[4, j, t] * b + spots[5, j, t] * c
        row[x] = one if (found[4, j, t] > none) & (abs(off) < thick) & (same > like) else none
