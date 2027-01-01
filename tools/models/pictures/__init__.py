"""Makes the pictures our models wear. Every file here has SETS: the name of a picture set and the function that makes it.

    python3 tools/models/forge.py textures            # fetch what is missing and make every set
    python3 tools/models/forge.py textures wood_paint # make just these

Files with ALONE = True draw with Blender, so their sets are made one at a time.
"""
import importlib
import pathlib
from concurrent.futures import ProcessPoolExecutor


def sets():
    """Every set by name: (file, whether it has to be made alone)."""
    out = {}
    for path in sorted(pathlib.Path(__file__).parent.glob("*.py")):
        if path.stem not in ("__init__", "tools"):
            file = importlib.import_module(f"pictures.{path.stem}")
            out.update({name: (path.stem, getattr(file, "ALONE", False)) for name in getattr(file, "SETS", {})})
    return out


def _run(name, file):
    importlib.import_module(f"pictures.{file}").SETS[name]()


def make(names=()):
    every = sets()
    wanted = {n: every[n] for n in (names or every)}
    with ProcessPoolExecutor(4) as pool:
        jobs = {name: pool.submit(_run, name, file) for name, (file, alone) in wanted.items() if not alone}
        for name, job in jobs.items():
            job.result()
            print(name, flush=True)
    for name, (file, alone) in wanted.items():
        if alone:
            _run(name, file)
            print(name, flush=True)
