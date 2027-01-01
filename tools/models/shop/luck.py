"""Draws a design with other throws of the dice. A change in a shared part shifts every throw after it, and a design that only worked by luck then stops."""
import pathlib
import traceback

import numpy as np

from .mesh import Model


def luck(name, draw, number, order=None, many=6):
    """How many triangles it had each time, and what went wrong: the throw, the complaint and the line of a design or part it came from."""
    counts, wrong = [], []
    for seed in range(1, many + 1):
        m = Model(name, seed)
        m.order = order
        try:
            draw(m, number)
            counts.append(m.triangles())
        except Exception as e:          # whatever it is, the other throws are still worth trying
            wrong.append((seed, f"{type(e).__name__}: {e}", _line(e)))
    return counts, wrong


def _line(e):
    at = [f for f in traceback.extract_tb(e.__traceback__) if pathlib.Path(f.filename).parent.name in ("designs", "parts")]
    return " via ".join(f"{pathlib.Path(f.filename).parent.name}/{pathlib.Path(f.filename).name}:{f.lineno}" for f in at[-2:])
