"""Starts quick.py in a Python of its own, because numba is not part of Blender."""
import importlib.util
import json
import os
import subprocess
import sys

from .places import BUILD, HOME

FILM = BUILD / "film.npy"
NEEDS = ("numpy<2.6", "numba", "pillow")


def python():
    """QUICK_PYTHON if it is set, else the one in build/quick, else this one if it has what it takes. If none of them will do, build/quick is made."""
    if os.environ.get("QUICK_PYTHON"):
        return os.environ["QUICK_PYTHON"]
    places = [BUILD / "quick" / "bin" / "python", BUILD / "quick" / "Scripts" / "python.exe"]
    for path in places:
        if path.exists():
            return str(path)
    if all(importlib.util.find_spec(name) for name in ("numba", "PIL")):
        return sys.executable
    print("making a small Python for quick pictures, once:", ", ".join(NEEDS), flush=True)
    subprocess.check_call([sys.executable, "-m", "venv", str(BUILD / "quick")])
    made = next(path for path in places if path.exists())
    subprocess.check_call([str(made), "-m", "pip", "install", "--quiet", *NEEDS])
    return str(made)


def start(files, views, size=(900, 600), others=(), water=None, dug=False, clay=False, holes=True, night=False):
    """files are pairs: a .glb, and what its pictures are to be called, without the ending. Returns the exit code."""
    job = dict(files=[[str(p) for p in pair] for pair in files], views=list(views), size=size, others=[[str(p), at, turn] for p, at, turn in others], water=water, dug=dug,
               clay=clay, holes=holes, night=night)
    alone = dict(os.environ, OPENBLAS_NUM_THREADS="1")          # numpy's own threads only get in each other's way here
    return subprocess.call([python(), "-m", "shop.quick", json.dumps(job)], cwd=HOME, env=alone)
