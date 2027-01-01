"""Keeps what took seconds to work out, so that the next build reads it in an instant: a cat that sits is the same cat every time.

Each thing goes by all it was made from: the arrays and numbers, the file with the sums, and the parts and designs which that file takes something from. So a
changed line or a changed limb gives a new one, and nothing here ever has to be thrown away by hand. Only the files in shop/ don't count. Everything lies in build/kept, and that folder can be emptied at any time.
"""
import ast
import functools
import hashlib
import os
import pathlib
import sys

import numpy as np

from .places import BUILD

WORKSHOP = pathlib.Path(__file__).resolve().parents[1]


def kept(sums, *given):
    """What sums(*given) gives back, which must be several arrays, from the store if it was ever worked out before."""
    file = BUILD / "kept" / f"{sums.__name__.strip('_')}_{_name(sums, given)}.npz"
    try:
        with np.load(file) as store:
            return tuple(store[k] for k in store.files)
    except Exception:          # not there yet, or damaged: either way it has to be worked out
        out = tuple(np.asarray(v) for v in sums(*given))
    file.parent.mkdir(parents=True, exist_ok=True)
    fresh = file.with_suffix(f".{os.getpid()}.npz")          # others may be at the same one at this moment
    np.savez(fresh, *out)
    os.replace(fresh, file)
    return out


def _name(sums, given):
    total = hashlib.sha1(_behind(sys.modules[sums.__module__].__file__))
    _feed(total, given)
    return total.hexdigest()[:16]


@functools.lru_cache
def _behind(file):
    """What is written in a file and in all the parts and designs behind it."""
    todo, seen = [pathlib.Path(file).resolve()], {}
    while todo:
        one = todo.pop()
        if one not in seen:
            seen[one] = one.read_bytes()
            todo += [f for f in _taken(one, seen[one]) if f.parent.name in ("parts", "designs")]
    return b"".join(seen[f] for f in sorted(seen))


def _taken(file, text):
    """The files of the workshop from which another one takes something."""
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.ImportFrom):
            home = file.parents[node.level - 1] if node.level else WORKSHOP
            base = home.joinpath(*(node.module or "").split("."))
            yield from (f for f in (base.with_suffix(".py"), *(base / f"{one.name}.py" for one in node.names)) if f.exists())


def _feed(total, v):
    if isinstance(v, dict):
        v = [x for pair in v.items() for x in pair]
    if isinstance(v, (list, tuple)):
        total.update(f"{len(v)}:".encode())
        for x in v:
            _feed(total, x)
    elif isinstance(v, np.ndarray):
        total.update(f"{v.dtype.str}{v.shape}".encode())
        total.update(v.tobytes())
    else:
        total.update(f"{v!r};".encode())
