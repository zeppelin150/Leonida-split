"""Looks for hairlines: cracks a few millimetres wide between two parts, through which one sees the back of a face, and so the sky or whatever lies behind the
house. holes() in eyes.py sends out single looks, and they pass such cracks by. Here rows of looks a pixel apart run across a model, from where people stand."""
import numpy as np

from .eyes import EYE, bare, meets_backs, scene, span, ways, within

PIXEL, ROWS = .0006, .05          # radians: how close the looks of a row stand, and the rows, half of which lie and half of which stand
CLOSE, FAR, FEW = .9, 16., 400          # nobody has an eye closer to a wall than the first, nor sees a hairline from further off than the second; so many pixels nobody minds
NEAR, EACH, MOST = 2.6, 4.5, 24          # how far from the outline to stand, how far apart, and in how many places at the most


def slits(parts, shift=0.):
    """Hairlines, the worst first: how many pixels of it show from the place where it is worst, its stuff, where it is, and from where that was. shift moves the rows by that
    part of the way to the next ones, for a second look between them."""
    what, worst = scene(parts), {}
    for eye in what and _round(what[0].low, what[0].high) + within(what[0], most=12) or ():
        for (pixels, stuff, at, key) in _seen(*what, np.array(eye, float), shift):
            if pixels > worst.get(key, (0,))[0]:
                worst[key] = pixels, stuff, at, eye
    return sorted(worst.values(), key=lambda w: -w[0])


def says(found, most=3):
    """The same in words: nothing if they are few."""
    bad = [f for f in found if f[0] > FEW]
    spots = [f"{pixels:.0f} {what} near ({at[0]:.2f}, {at[1]:.2f}, {at[2]:.2f}) from ({eye[0]:.1f}, {eye[1]:.1f}, {eye[2]:.1f})" for pixels, what, at, eye in bad[:most]]
    return [f"{len(bad)} hairlines one can see through, in pixels: " + "; ".join(spots)] if bad else []


def _round(low, high):
    """Places to stand all round a model, a step or two from it."""
    (x0, y0), (x1, y1) = low[:2] - NEAR, high[:2] + NEAR
    corners = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(corners, axis=0), axis=1))])
    at = np.linspace(0, long[-1], int(np.clip(long[-1] / EACH, 8, MOST)), endpoint=False) + .7
    return [(x, y, EYE) for x, y in zip(np.interp(at, long, corners[:, 0]), np.interp(at, long, corners[:, 1]))]


def _rows(eye, low, high, shift):
    """Looks in rows that lie, and in rows that stand."""
    mid, left, right, down, up = span(eye, low, high)
    lie = [(np.arange(left, right, PIXEL / np.cos(b)), b) for b in np.arange(down + shift * ROWS, up, ROWS)]
    stand, over = np.arange(down, up, PIXEL), np.arange(left + shift * ROWS, right, ROWS)
    yield ways(mid + np.concatenate([a for a, _ in lie]), np.concatenate([np.full(len(a), b) for a, b in lie]))
    yield ways(mid + np.repeat(over, len(stand)), np.tile(stand, len(over)))


def _seen(what, names, lying, eye, shift):
    """What shows from one eye, gathered by stuff, plane and half metre. A row that meets a crack meets it once for all the looks up to the next row."""
    for looks in _rows(eye, what.low, what.high, shift):
        at, k, far = meets_backs(what, eye, looks, FAR)
        keep = far[far > 0] > CLOSE
        at, k = at[keep], k[keep]
        if lying and len(at):
            keep = bare(lying, at, eye)
            at, k = at[keep], k[keep]
        spots = {}
        for p, j in zip(at, k):
            n = what.faces[j]
            spots.setdefault((names[j], *np.round(n, 1), round(float(n @ p) * 5), *np.round(p * 2)), []).append(p)
        for key, found in spots.items():
            if len(found) > 1:
                yield len(found) * ROWS / PIXEL, key[0], found[len(found) // 2], key
