"""What a model knows of the parts of it that move: the door that slides, the wheel that turns, the screen the game draws on.

    with m.part("wheel_1", at=(0, .4, 1.1), tip=60, role="wheel", kind="turn", axis=(0, 0, -1), to=(-540, 540), label="Wheel"):
        ...          # drawn about 0, 0, 0, which is where it turns

It is drawn at rest, and lies in the model's own file like all the rest. shop/live.py writes the second file, in which it stands by itself.
docs/gta6/live-boats.md says what the walkthrough makes of it.
"""
import zlib
from contextlib import contextmanager

import numpy as np

LISTS = ("stations", "lights", "service")
SPOTS, WAYS = ("eye", "look", "stand", "at"), ("axis", "sideways", "twist")          # of the notes, those that are places, and those that are directions


def to_file(p):
    """A place or a way as the finished file has it: y up, z aft."""
    x, y, z = (float(v) for v in p)
    return [round(x, 5) + 0., round(z, 5) + 0., round(-y, 5) + 0.]


class Part:
    """One thing that moves: its pivot, the part it rides on, if any, and which corners of which stuffs are its own."""

    def __init__(self, name, spot, on, notes):
        self.name, self.spot, self.on, self.notes, self.spans = name, spot, on, notes, []


class Moving:
    """The half of a Model that deals with such parts."""

    live = False          # True while the boat the player owns is drawn: parts take all the care they can then, and go plain in the boat at rest

    def _stand_still(self):
        self.moving, self.rigged, self._part = {}, {}, None

    @contextmanager
    def part(self, name, at=(0., 0., 0.), role="door", kind="turn", axis=(0, 0, 1), to=(0., 0.), label="", turn=0., tip=0., lean=0., **more):
        """What is drawn inside moves by itself, about or along axis, from to[0] to to[1]: degrees to turn, metres to slide or press. 0 is as it is drawn.

        at, turn, tip and lean are those of m.at; axis is in the frame they make. role: wheel, throttle, joystick, switch, start, door, hatch, platform, screen,
        seat and so on. label: what the player reads. more goes into the file as it is: station, side, what, page, size. A part drawn inside another rides on it.
        What is thrown inside doesn't change what comes after it.
        """
        if name in self.moving:
            raise ValueError(f"two parts are called {name}")
        before = self._part, self.dice
        with self.at(*at, turn=turn, tip=tip, lean=lean):
            notes = dict(role=role, kind=kind, axis=axis, label=label) | {"from": float(to[0]), "to": float(to[1])} | more
            notes.update((k, self._way(notes[k], kind)) for k in WAYS if k in notes)
            self._part = self.moving[name] = Part(name, self.moved.copy(), before[0], notes)
            self.dice = np.random.default_rng(zlib.crc32(name.encode()))
            try:
                yield self
            finally:
                self._part, self.dice = before

    def _way(self, axis, kind):
        """An axis of the frame at hand in those of the file. In a mirror things turn the other way round."""
        way = self.turned @ np.asarray(axis, float)
        return to_file(way / np.linalg.norm(way) * (-1 if kind == "turn" and np.linalg.det(self.turned) < 0 else 1))

    def rig(self, **notes):
        """What the walkthrough has to know besides: stations, lights and service (lists, added to those there are), engines, water, drive, boarding.
        eye, look, stand, at and boarding are places in the frame at hand."""
        for key, what in notes.items():
            if key in LISTS:
                self.rigged.setdefault(key, []).extend(self._placed(one) for one in what)
            elif isinstance(what, dict):
                self.rigged.setdefault(key, {}).update(what)
            else:
                self.rigged[key] = self.spot(what) if key == "boarding" else what

    def spot(self, p):
        """A place in the frame at hand, in the file's axes."""
        return to_file(self.turned @ np.asarray(p, float) + self.moved)

    def _placed(self, note):
        return {k: self.spot(v) if k in SPOTS else v for k, v in note.items()}

    def owners(self, stuff, count):
        """For each of a stuff's corners the number of the part it belongs to, from 1 on; 0 is the boat."""
        out = np.zeros(count, int)
        for k, part in enumerate(self.moving.values(), 1):
            for name, a, b in part.spans:
                if name == stuff:
                    out[a:b] = k
        return out

    def shading(self, stuff, t):
        """Those of its triangles that keep the light off others: a lid or a door doesn't, or the room behind it would be black for good."""
        lids = [k for k, part in enumerate(self.moving.values(), 1) if part.notes["role"] in ("hatch", "door")]
        return t[~np.isin(self.owners(stuff, int(t.max()) + 1)[t[:, 0]], lids)] if lids and len(t) else t
