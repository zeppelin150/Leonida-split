"""Free fonts (OFL, from google/fonts) as shapes. Read by hand, so that Blender's own Python is enough. letters.py makes signs of them."""
import functools
import math
import struct

import numpy as np

from .outline import area
from .places import BUILD

FOLDER = BUILD / "fonts"
SOURCE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTS = {  # what a sign painter would call it: where it is kept
    "slab": "alfaslabone/AlfaSlabOne-Regular", "block": "bebasneue/BebasNeue-Regular", "heavy": "anton/Anton-Regular",
    "plain": "barlowcondensed/BarlowCondensed-Bold", "small": "barlowcondensed/BarlowCondensed-Medium", "western": "rye/Rye-Regular",
    "carved": "playfairdisplaysc/PlayfairDisplaySC-Black", "roman": "cinzel/Cinzel[wght]", "marker": "knewave/Knewave-Regular",
    "hand": "caveatbrush/CaveatBrush-Regular", "retro": "bungee/Bungee-Regular", "motel": "righteous/Righteous-Regular",
    "stencil": "stardosstencil/StardosStencil-Bold", "army": "blackopsone/BlackOpsOne-Regular", "typed": "courierprime/CourierPrime-Bold",
    "script": "pacifico/Pacifico-Regular", "lobster": "lobster/Lobster-Regular", "tube": "tiltneon/TiltNeon[XROT,YROT]", "tubescript": "damion/Damion-Regular",
}
JOINED = {"script", "lobster", "tubescript"}                       # handwriting: neighbours run into each other and are cut as one piece
WOBBLY = {"western": 2.1, "hand": 1.3, "script": 1.3, "typed": 1.3, "roman": .8}  # drawn with more points than a sign needs, or fewer


def file(name):
    """The font's file, fetched the first time it is wanted."""
    path = FOLDER / (FONTS[name].split("/")[1].split("[")[0] + ".ttf")
    if not path.exists():
        from pictures.tools import curl
        FOLDER.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        curl(SOURCE + FONTS[name].replace("[", "%5B").replace("]", "%5D") + ".ttf", part)
        part.replace(path)
    return path


class Face:
    """One font: the lines of its letters, how wide they are, and how close two of them may stand."""

    def __init__(self, path):
        self.d = path.read_bytes()
        self.at = {self.d[k:k + 4].decode("latin1"): self.get(k + 8, "I")[0] for k in range(12, 12 + 16 * self.get(4)[0], 16)}
        self.far = self.get(self.at["head"] + 50)[0]
        self.widths = self.get(self.at["hhea"] + 34)[0]
        self.letters, self.pairs = self._characters(), self._pairs()
        self.old = self._old_pairs()
        self.cap = max(p[:, 1].max() for p, _ in self.lines(self.letters[ord("H")]))

    def get(self, at, kinds="H"):
        return struct.unpack_from(">" + kinds, self.d, at)

    def _characters(self):
        """Which glyph stands for each character, from the one kind of table that every font has."""
        base, out = self.at["cmap"], {}
        for k in range(self.get(base + 2)[0]):
            sub = base + self.get(base + 8 + 8 * k, "I")[0]
            if self.get(sub)[0] == 4:
                self._ranges(sub, out)
        return out

    def _ranges(self, sub, out):
        n = self.get(sub + 6)[0] // 2
        last, first, step, off = (self.get(sub + 14 + 2 * n * k + (2 if k else 0), f"{n}H") for k in range(4))
        for k in range(n):
            for c in range(first[k], min(last[k], 0xFFFE) + 1):
                g = self.get(sub + 16 + 6 * n + 2 * k + off[k] + 2 * (c - first[k]))[0] if off[k] else c
                if g and (g + step[k]) & 0xFFFF:
                    out[c] = (g + step[k]) & 0xFFFF

    def wide(self, g):
        return self.get(self.at["hmtx"] + 4 * min(g, self.widths - 1))[0]

    def lines(self, g):
        """A glyph's closed lines, each as its points and whether they lie on the line or pull at it."""
        a, b = self.get(self.at["loca"] + 4 * g, "II") if self.far else (2 * v for v in self.get(self.at["loca"] + 2 * g, "HH"))
        if a == b:
            return []
        at = self.at["glyf"] + a
        count = self.get(at, "h")[0]
        return self._drawn(at + 10, count) if count >= 0 else self._made_up(at + 10)

    def _drawn(self, at, count):
        stops = [0] + [e + 1 for e in self.get(at, f"{count}H")]
        at += 2 * count + 2 + self.get(at + 2 * count)[0]
        flags = []
        while len(flags) < stops[-1]:
            f, at = self.d[at], at + 1
            flags.append(f)
            if f & 8:
                flags, at = flags + [f] * self.d[at], at + 1
        x, at = self._steps(at, flags, 2, 16)
        y, at = self._steps(at, flags, 4, 32)
        p, on = np.stack([x, y], -1), np.array(flags) & 1 > 0
        return [(p[a:b], on[a:b]) for a, b in zip(stops, stops[1:]) if b - a > 2]

    def _steps(self, at, flags, short, same):
        """Where the points lie one way, each told as a step from the last: a byte with its sign in the flag, a number, or none at all."""
        out = []
        for f in flags:
            size = 1 if f & short else 0 if f & same else 2
            out.append((0, self.d[at] * (1 if f & same else -1), self.get(at, "h")[0] if size == 2 else 0)[size])
            at += size
        return np.cumsum(out).astype(float), at

    def _made_up(self, at):
        """Letters with an accent are two glyphs, each moved into place."""
        out, more = [], True
        while more:
            flags, g = self.get(at, "HH")
            shift, at = self.get(at + 4, "hh" if flags & 1 else "bb"), at + 6 + 2 * (flags & 1)
            n = {8: 1, 64: 2, 128: 4}.get(flags & 200, 0)
            s, at = np.array(self.get(at, f"{n}h")) / 16384, at + 2 * n
            size = s.reshape(2, 2) if n == 4 else np.diag(np.resize(s, 2)) if n else np.eye(2)
            out += [(p @ size + shift, on) for p, on in self.lines(g)]
            more = flags & 32
        return out

    def _pairs(self):
        """Every table that says how close two letters stand."""
        if "GPOS" not in self.at:
            return []
        base = self.at["GPOS"]
        names, looks = (base + v for v in self.get(base + 6, "HH"))
        out = []
        for k in sorted(self._kerning(names)):
            look = looks + self.get(looks + 2 + 2 * k)[0]
            kind, _, n = self.get(look, "HHH")
            subs = [look + off for off in self.get(look + 6, f"{n}H")]
            out += [s + self.get(s + 4, "I")[0] for s in subs] if kind == 9 else subs if kind == 2 else []
        return out

    def _kerning(self, names):
        """The numbers of the rules that a font's feature list files under kern."""
        wanted = set()
        for k in range(names + 2, names + 2 + 6 * self.get(names)[0], 6):
            if self.d[k:k + 4] == b"kern":
                f = names + self.get(k + 4)[0]
                wanted.update(self.get(f + 4, f"{self.get(f + 2)[0]}H"))
        return wanted

    def _old_pairs(self):
        if self.pairs or "kern" not in self.at:
            return {}
        base = self.at["kern"] + 10
        return {(a, b): v for a, b, v in (self.get(base + 8 + 6 * k, "HHh") for k in range(self.get(base)[0]))}

    def _spot(self, at, g, classes=False):
        """A glyph's place in a list (None if it isn't there), or its class (0 if it has none)."""
        kind, n = self.get(at, "HH")
        if kind != 1:
            return self._ranged(at, n, g, classes)
        if classes:
            count = self.get(at + 4)[0]
            return self.get(at + 6 + 2 * (g - n))[0] if n <= g < n + count else 0
        row = self.get(at + 4, f"{n}H")
        return row.index(g) if g in row else None

    def _ranged(self, at, n, g, classes):
        """The same from a table that lists its glyphs in stretches."""
        for k in range(at + 4, at + 4 + 6 * n, 6):
            a, b, first = self.get(k, "HHH")
            if a <= g <= b:
                return first if classes else first + g - a
        return 0 if classes else None

    def kern(self, a, b):
        """How much nearer (below 0) or further apart glyph b stands after glyph a."""
        for sub in self.pairs:
            form, cover, one, two = self.get(sub, "HHHH")
            k = self._spot(sub + cover, a)
            if k is None or not one & 4:
                continue
            long, skip = 2 * (one.bit_count() + two.bit_count()), 2 * (one & 3).bit_count()
            if form == 2:
                first, second, _, n = self.get(sub + 8, "HHHH")
                return self.get(sub + 16 + (self._spot(sub + first, a, True) * n + self._spot(sub + second, b, True)) * long + skip, "h")[0]
            row = sub + self.get(sub + 10 + 2 * k)[0]
            for r in range(row + 2, row + 2 + (long + 2) * self.get(row)[0], long + 2):
                if self.get(r)[0] == b:
                    return self.get(r + 2 + skip, "h")[0]
        return self.old.get((a, b), 0)


@functools.lru_cache(None)
def face(name):
    return Face(file(name))


@functools.lru_cache(None)
def letter(name, g, fine):
    """One glyph's closed lines, a capital being 1 high. fine is how far they may stray from the real curve."""
    f = face(name)
    loops = [thin(_unbend(p / f.cap, on, fine * .7)[::-1], fine * .5) for p, on in f.lines(g)]
    return [q for q in loops if len(q) > 2 and not (name == "western" and -.045 < area(q) < 0 and len(q) < 30)]   # without its inner slits


def _unbend(p, on, stray):
    """A font's curves as straight pieces, more of them where it bends more."""
    q = []
    for a, b, i, j in zip(p, np.roll(p, -1, 0), on, np.roll(on, -1)):
        q += [(a, i)] + ([((a + b) / 2, True)] if not (i or j) else [])
    k = next(k for k, (_, i) in enumerate(q) if i)
    q, out, k = q[k:] + q[:k + 1], [], 0
    while k < len(q) - 1:
        a, (b, straight) = q[k][0], q[k + 1]
        if straight:
            out, k = out + [a], k + 1
            continue
        c = q[k + 2][0]
        n = max(1, math.ceil(math.sqrt(np.linalg.norm(a - 2 * b + c) / (4 * stray))))
        out, k = out + [(1 - s) ** 2 * a + 2 * s * (1 - s) * b + s * s * c for s in np.arange(n) / n], k + 2
    return np.array(out)


def thin(p, stray, closed=True):
    """A line without the points that hardly matter."""
    q = np.concatenate([p, p[:1]]) if closed else np.asarray(p, float)
    far = int(np.linalg.norm(q - q[0], axis=1).argmax()) if closed else len(q) - 1
    keep, todo = {0, far, len(q) - 1}, [(0, far), (far, len(q) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        way, off = q[b] - q[a], q[a + 1:b] - q[a]
        long = np.linalg.norm(way)
        d = np.abs(off[:, 0] * way[1] - off[:, 1] * way[0]) / long if long > 1e-9 else np.linalg.norm(off, axis=1)
        k = int(d.argmax())
        if d[k] > stray:
            keep.add(a + 1 + k)
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return q[sorted(keep)[:-1 if closed else None]]
