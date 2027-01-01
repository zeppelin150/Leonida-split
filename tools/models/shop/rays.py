"""Casts rays at triangles, for whatever has to know what lies in front of what: the shade in corners, and the looks that search for holes.

rays.c does it. Where there is a C compiler it is built once, into the build folder. Where there is none, as on most Windows machines, Blender does the
same with the same result and takes about ten times as long. SHOP_PLAIN=1 asks for that way, to compare the two."""
import ctypes
import hashlib
import os
import pathlib
import platform
import shutil
import subprocess

import numpy as np

from .places import BUILD

FAR, TOUCH = 1e30, 2e-5
_built = {}


class Rays:
    """Triangles to cast at: p are points, t the numbers of three of them for each."""

    def __init__(self, p, t):
        self.p, self.t = np.ascontiguousarray(p, np.float32), np.ascontiguousarray(t, np.int32)
        self.fast = _library()
        self.tree = self.fast.grow(self.p.ctypes.data, self.t.ctypes.data, len(self.t)) if self.fast else _blenders(self.p, self.t)

    def __del__(self):
        if getattr(self, "fast", None) and self.tree:
            self.fast.fell(self.tree)

    def first(self, at, ways, far=FAR):
        """What looks meet first, from either side of a face. at are N places, ways N x K looks of length 1, K from each place. Returns how far each goes,
        infinitely if it meets nothing within far, and the number of the triangle, -1 for none; both N x K."""
        at, ways = np.ascontiguousarray(at, np.float32), np.ascontiguousarray(ways, np.float32)
        out, who = np.empty(ways.shape[:2], np.float32), np.empty(ways.shape[:2], np.int32)
        if self.fast:
            self.fast.cast(self.tree, *ways.shape[:2], at.ctypes.data, ways.ctypes.data, far, out.ctypes.data, who.ctypes.data)
        else:
            _slowly(self.tree, at, ways, far, out, who)
        return out, who

    def one(self, at, way, far=FAR):
        """The same for a single look: how far, and which triangle."""
        out, who = self.first([at], [[way]], far)
        return float(out[0, 0]), int(who[0, 0])

    def through(self, at, ways, far, most=12):
        """All the triangles that looks run through within far, one look of length 1 from each place: N x most numbers, -1 where there are no more."""
        at, ways = np.ascontiguousarray(at, np.float32), np.ascontiguousarray(ways, np.float32)
        out = np.full((len(at), most), -1, np.int32)
        if self.fast:
            self.fast.through(self.tree, len(at), at.ctypes.data, ways.ctypes.data, far, most, out.ctypes.data)
        else:
            _all_slowly(_near(self.p, self.t), at, ways, far, most, out)
        return out

    def faces(self):
        """Which way each triangle faces."""
        a, b, c = (self.p[self.t[:, k]].astype(float) for k in range(3))
        n = np.cross(b - a, c - a)
        return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20)


def _blenders(p, t):
    return _tree(p, t).ray_cast


def _near(p, t):
    return _tree(p, t).find_nearest_range


def _tree(p, t):
    import bpy  # noqa: F401  (mathutils comes with it)
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(p.tolist(), t.tolist(), all_triangles=True)


def _all_slowly(near, at, ways, far, most, out):
    """Whatever lies that close to the middle of a look, and on it, not beside it."""
    for k, (spot, way) in enumerate(zip(at + ways * far / 2, ways)):
        off = [(np.subtract(hit, spot), which) for hit, _, which, _ in near(spot.tolist(), far / 2)]
        some = [which for d, which in off if np.linalg.norm(d - way * (d @ way)) < 1e-4][:most]
        out[k, :len(some)] = some


def _slowly(cast, at, ways, far, out, who):
    for n, (spot, bunch) in enumerate(zip(at.tolist(), ways.tolist())):
        for k, way in enumerate(bunch):
            out[n, k], who[n, k] = _look(cast, spot, way, far)


def _look(cast, at, way, far):
    """One look. It begins a hair early, and once more a hair later if the face it lies on turns its back to where the look comes from: see TOUCH in rays.c."""
    (x, y, z), (a, b, c) = at, way
    _, n, which, long = cast((x - a * TOUCH, y - b * TOUCH, z - c * TOUCH), way, far + TOUCH)
    if which is not None and long < 2 * TOUCH and n[0] * a + n[1] * b + n[2] * c > 0:
        _, _, which, long = cast((x + a * TOUCH, y + b * TOUCH, z + c * TOUCH), way, far - TOUCH)
        long = long and long + 2 * TOUCH
    return (np.inf, -1) if which is None else (max(long - TOUCH, 0), which)


def _library():
    """The compiled half, or None."""
    if "fast" not in _built:
        _built["fast"] = None if os.environ.get("SHOP_PLAIN") else _build()
    return _built["fast"]


def _build():
    source = pathlib.Path(__file__).with_suffix(".c")
    made = BUILD / "rays" / f"rays_{hashlib.sha1(source.read_bytes() + _processor()).hexdigest()[:10]}.so"
    if not made.exists():
        compiler = next(filter(None, map(shutil.which, ("cc", "gcc", "clang"))), None)
        made.parent.mkdir(parents=True, exist_ok=True)
        fresh = made.with_suffix(f".{os.getpid()}")          # others may be building it at the same moment
        # with all that this very processor can do; the last flag keeps the same numbers on every one
        if not compiler or all(subprocess.call([compiler, "-O3", *own, "-ffp-contract=off", "-shared", "-fPIC", "-o", str(fresh), str(source), "-lm"],
                                               stderr=subprocess.DEVNULL) for own in (["-march=native"], [])):
            return None
        os.replace(fresh, made)
    return _signed(ctypes.CDLL(str(made)))


def _processor():
    """What the processor can do, as far as the system says: a library built for one that can do more would crash here."""
    list_ = pathlib.Path("/proc/cpuinfo")
    return b"".join(line for line in list_.read_bytes().splitlines()[:40] if line.startswith((b"flags", b"Features"))) if list_.exists() else platform.processor().encode()


def _signed(lib):
    """Tells ctypes what the functions take."""
    here, whole = ctypes.c_void_p, ctypes.c_long
    lib.grow.argtypes, lib.grow.restype = [here, here, ctypes.c_int], here
    lib.fell.argtypes, lib.fell.restype = [here], None
    lib.cast.argtypes, lib.cast.restype = [here, whole, whole, here, here, ctypes.c_float, here, here], None
    lib.through.argtypes, lib.through.restype = [here, whole, here, here, ctypes.c_float, ctypes.c_int, here], None
    return lib
