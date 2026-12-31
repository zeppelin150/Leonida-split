#!/usr/bin/env python3
"""The published lists of the real map, as arrays that can be searched quickly.

    python3 tools/leonida/lists.py LISTS_FOLDER CACHE_FOLDER

LISTS_FOLDER holds levels.models.tsv and levels.placements.tsv from the vi-interiors project's
release `vi-interiors-lists-1.0.2.1.tar.xz`: names, sizes, positions and turns of everything
on the map, no models or textures. The lists and the cache stay out of this repo.
"""
import pathlib
import pickle
import sys

import numpy as np

UNNAMED = "?"


class Codes(dict):
    """Gives every new word the next number."""

    def __missing__(self, word):
        self[word] = len(self)
        return self[word]


def rows(path):
    with open(path, encoding="utf-8") as lines:
        next(lines)
        for line in lines:
            yield line.rstrip("\n").split("\t")


def read_models(path, words, files):
    name, key, reach, box, source = [], [], [], [], []
    for part in rows(path):
        name.append(words[part[0]])
        key.append(int(part[1], 16))
        reach.append(float(part[4]))
        box.append([float(v) for v in part[5:11]])
        source.append(files[part[13] if part[13] != UNNAMED else "#" + part[12]])
    order = np.argsort(np.array(key, np.uint64), kind="stable")
    return dict(name=np.array(name, np.int32)[order], key=np.array(key, np.uint64)[order], reach=np.array(reach, np.float32)[order],
                box=np.array(box, np.float32)[order], source=np.array(source, np.int32)[order])


def read_places(path, words):
    name, key, at, turn, scale, flags = [], [], [], [], [], []
    for part in rows(path):
        name.append(words[part[0]])
        key.append(int(part[1], 16))
        at.append([float(v) for v in part[2:5]])
        turn.append([float(v) for v in part[5:9]])
        scale.append([float(part[9]), float(part[10])])
        flags.append(int(part[11], 16))
    return dict(name=np.array(name, np.int32), key=np.array(key, np.uint64), at=np.array(at, np.float64), turn=np.array(turn, np.float32),
                scale=np.array(scale, np.float32), flags=np.array(flags, np.uint32))


class Lists:
    """Every placed object with the size of its model. Lengths are metres, X is east, Y north and Z up."""

    def __init__(self, cache):
        cache = pathlib.Path(cache)
        self.words, self.files = pickle.loads((cache / "words.pkl").read_bytes())
        self.models = dict(np.load(cache / "models.npz"))
        for title, column in np.load(cache / "places.npz").items():
            setattr(self, title, column)
        self.row = self._rows(self.key)
        self.box = self.models["box"][self.row] * np.concatenate([self.scale[:, [0, 0, 1]]] * 2, 1)
        self.box[self.row < 0] = 0
        self.size = self.box[:, 3:] - self.box[:, :3]
        self.reach = self.models["reach"][self.row]
        self.named = self.name != self.words.index(UNNAMED)

    def _rows(self, keys):
        """Where each key's model is in the list of models, or -1."""
        known = self.models["key"]
        found = np.clip(np.searchsorted(known, keys), 0, len(known) - 1)
        return np.where(known[found] == keys, found, -1)

    def source(self):
        """The definition file each object's model comes from."""
        return np.array(self.files, dtype=object)[self.models["source"][self.row]]

    def mask(self, wanted):
        """Which objects have a name that `wanted`, a function of a name, says yes to."""
        return np.array([bool(wanted(word)) for word in self.words])[self.name]


def main(folder, cache):
    folder, cache = pathlib.Path(folder), pathlib.Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    words, files = Codes(), Codes()
    np.savez(cache / "models.npz", **read_models(folder / "levels.models.tsv", words, files))
    np.savez(cache / "places.npz", **read_places(folder / "levels.placements.tsv", words))
    (cache / "words.pkl").write_bytes(pickle.dumps((list(words), list(files))))
    print(len(words), "names")


if __name__ == "__main__":
    main(*sys.argv[1:3])
