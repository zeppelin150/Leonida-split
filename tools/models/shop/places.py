"""Where things are kept, and whose turn it is to draw."""
import contextlib
import os
import pathlib

HOME = pathlib.Path(__file__).resolve().parents[1]                 # tools/models
BUILD = pathlib.Path(os.environ.get("SHOP_BUILD", HOME.parents[1] / "build"))
MODELS = BUILD / "models"
TEXTURES = pathlib.Path(os.environ.get("SHOP_TEXTURES", MODELS / "textures"))
SCANS = BUILD / "scans"                                            # what has been downloaded
STANDINS = BUILD / "standins"
SHOTS = BUILD / "shots"
PROPS = BUILD / "props"                                            # scanned things made small enough to use
SMALL = BUILD / "small"                                            # the textures at half size, for the sketches of render.py
READY = BUILD / "ready"                                            # the textures as quick.py reads them
_drawing = []


@contextlib.contextmanager
def turn_to_draw():
    """One picture at a time: drawing takes every core there is. Asking again while it is your turn is fine."""
    if _drawing:
        yield
        return
    BUILD.mkdir(parents=True, exist_ok=True)
    with open(BUILD / "drawing.lock", "w") as f:
        try:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX)
        except ImportError:
            pass
        _drawing.append(f)
        try:
            yield
        finally:
            _drawing.clear()
