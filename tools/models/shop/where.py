"""Names the lines of code behind what is wrong with a model: its holes, the faces that lie on one another and flicker, and dirt that hangs in the air."""
import functools
import pathlib
import sys
import tempfile

import numpy as np

from . import glb
from .afloat import afloat
from .eyes import holes
from .finish import finish
from .flicker import doubles
from .mesh import Model
from .slits import FEW, slits

MINE = ("designs", "parts")          # the folders whose lines are worth naming


class Traced(Model):
    """A model that remembers which lines of code put down each of its triangles. The record lies with the pile, because some designs give a pile another name afterwards."""

    def put(self, stuff, p, t, *rest, **look):
        super().put(stuff, p, t, *rest, **look)
        pile = self.piles[stuff]
        had = getattr(pile, "many", 0)
        vars(pile).setdefault("made", []).append((had, _lines(sys._getframe(1))))
        pile.many = had + len(pile.t[-1])

    def lines(self, stuff, k):
        """Who put down triangle k of a stuff."""
        return next(line for first, line in reversed(self.piles[stuff].made) if first <= k)


def _lines(frame):
    """The way down to a put: the last line of a design that led to it, and the line of a shared part, if it was one."""
    found = {}
    while frame:
        folder, name = _home(frame.f_code.co_filename)
        if folder in MINE and folder not in found:
            called = frame.f_locals.get("name")          # which of the scanned things it was
            found[folder] = f"{folder}/{name}:{frame.f_lineno}" + (f" ({called})" if isinstance(called, str) else "")
        frame = frame.f_back
    return " via ".join(found[k] for k in MINE if k in found) or "the shop itself"


@functools.cache
def _home(path):
    """The folder a file lies in, and its name."""
    return pathlib.Path(path).parent.name, pathlib.Path(path).name


def where(name, draw, number, order=None, fine=False, **how):
    """Builds a model and tells for each fault, largest first, what lies there and which lines of code drew it. fine adds hairlines, counted in pixels."""
    m = Traced(name)
    m.order = order
    draw(m, number)
    raw = {stuff: (pile.whole()[0].copy(), pile.whole()[4]) for stuff, pile in m.piles.items()}
    finish(m, **how)
    with tempfile.TemporaryDirectory() as out:
        glb.save(m, pathlib.Path(out) / "traced.glb")
        parts = glb.load(pathlib.Path(out) / "traced.glb")[1]
    found = _faults(parts) + (_thin(parts) if fine else [])
    for words, stuffs, at in found:
        print(f"  {words} near {_spot(at, 2)}")
        for stuff in dict.fromkeys(stuffs):
            for line in _drawn_by(m, stuff, *raw[stuff], np.array(at)):
                print(f"        {stuff}: {line}")
    return found


def _faults(parts, most=12):
    """What is wrong in words, the stuffs it is made of, and where."""
    spots = [(area, "hole: the back of", (what,), at) for area, what, at, _ in holes(parts)]
    spots += [(area, "flicker:", (a, b), at) for area, a, b, at in doubles(parts)]
    spots += [(area, "hangs in the air:", (what,), at) for area, what, at in afloat(parts)]
    return [(f"{area:.2f} m2 {kind} {' on '.join(stuffs)}", stuffs, at) for area, kind, stuffs, at in sorted(spots, key=lambda s: -s[0])[:most]]


def _thin(parts, most=12):
    """The same for hairlines."""
    found = [s for s in slits(parts) if s[0] > FEW][:most]
    return [(f"hairline, {pixels:.0f} pixels from {_spot(eye, 1)}: the back of {what}", (what,), at) for pixels, what, at, eye in found]


def _spot(at, digits):
    return f"({', '.join(f'{v:.{digits}f}' for v in at)})"


def _drawn_by(m, stuff, p, t, at):
    """The lines behind the faces of a stuff that pass through a point."""
    a, b, c = (p[t[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    long = np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    n = n / long[:, None]
    inside = [(np.cross(v - u, at - u) * n).sum(1) > -2e-3 * np.linalg.norm(v - u, axis=1) for u, v in ((a, b), (b, c), (c, a))]
    on = np.abs(((at - a) * n).sum(1)) < 1.5e-3
    return list(dict.fromkeys(m.lines(stuff, k) for k in np.flatnonzero(on & np.all(inside, 0) & (long > 1e-8)).tolist()))
