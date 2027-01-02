"""Writes a model as a .glb with its pictures beside it, and reads one back."""
import json
import os
import struct

import numpy as np

from . import far
from .bumps import solid
from .lamps import lamps
from .stuffs import look

FLOAT, BYTE, LONG, SHORT = 5126, 5121, 5125, 5123
KINDS = {FLOAT: np.float32, BYTE: np.uint8, LONG: np.uint32, SHORT: np.uint16}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Writer:
    def __init__(self, name):
        self.blob, self.views, self.accessors = [], [], []
        self.size, self.paints = 0, {}
        self.doc = dict(asset=dict(version="2.0", generator="Leonida Split model shop"), scene=0, scenes=[dict(nodes=[0])],
                        nodes=[dict(name=name, mesh=0, extras=dict(made="shop"))], meshes=[dict(name=name, primitives=[])],
                        materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])

    def store(self, data, kind, width, target, bounds=False):
        data = np.ascontiguousarray(data, KINDS[kind])
        raw = data.tobytes()
        raw += b"\0" * (-len(raw) % 4)
        self.views.append(dict(buffer=0, byteOffset=self.size, byteLength=len(raw), target=target))
        self.blob.append(raw)
        self.size += len(raw)
        entry = dict(bufferView=len(self.views) - 1, componentType=kind, count=len(data), type=width)
        if kind == BYTE:
            entry["normalized"] = True
        if bounds:
            entry.update(min=[float(v) for v in data.min(0)], max=[float(v) for v in data.max(0)])
        self.accessors.append(entry)
        return len(self.accessors) - 1

    def plain(self, t, kind=np.uint32):
        """Numbers kept as they are, for the walkthrough to read. Other programs pass over them."""
        raw = np.ascontiguousarray(t, kind).tobytes()
        raw += b"\0" * (-len(raw) % 4)
        if not raw:
            return -1
        self.views.append(dict(buffer=0, byteOffset=self.size, byteLength=len(raw)))
        self.blob.append(raw)
        self.size += len(raw)
        return len(self.views) - 1

    def picture(self, file):
        uris = [i["uri"] for i in self.doc["images"]]
        if file not in uris:
            self.doc["images"].append(dict(uri=file, name=os.path.splitext(os.path.basename(file))[0], mimeType="image/png" if file.endswith(".png") else "image/jpeg"))
            self.doc["textures"].append(dict(source=len(uris), sampler=0))
            uris.append(file)
        return uris.index(file)

    def node(self, name, at, on, notes):
        """Begins a thing that stands by itself, at a place of its own on another one; what is added from now on belongs to it."""
        self.doc["nodes"].append(dict(name=name, mesh=len(self.doc["meshes"]), translation=at, extras=notes))
        self.doc["meshes"].append(dict(name=name, primitives=[]))
        self.doc["nodes"][on].setdefault("children", []).append(len(self.doc["nodes"]) - 1)
        return len(self.doc["nodes"]) - 1

    def painted(self, name, tint):
        """The number of a stuff's material. Several nodes share one, unless it shines in a colour of its own."""
        key = name, tuple(tint) if look(name)["glow"] == "tint" else None
        if key not in self.paints:
            self.paints[key] = self.material(name, tint)
        return self.paints[key]

    def material(self, name, tint):
        s = look(name)
        pbr = dict(metallicFactor=s["metal"], roughnessFactor=s["rough"])
        entry = dict(name=name, pbrMetallicRoughness=pbr)
        if s["pic"]:
            clear = "png" if s["alpha"] else "jpg"
            pbr["baseColorTexture"] = dict(index=self.picture(f"textures/{s['pic']}_c.{clear}"))
            packed = self.picture(f"textures/{s['pic']}_o.jpg")
            pbr["metallicRoughnessTexture"] = dict(index=packed)
            entry["occlusionTexture"] = dict(index=packed)
            entry["normalTexture"] = dict(index=self.picture(f"textures/{s['pic']}_n.jpg"), scale=s["bump"])
        if s["alpha"]:
            entry["alphaMode"] = s["alpha"]
        if s["alpha"] == "MASK":
            entry["alphaCutoff"] = .5
        if s["two"]:
            entry["doubleSided"] = True
        if s["glow"]:
            entry["emissiveFactor"] = [float(v) for v in (tint if s["glow"] == "tint" else s["glow"])]
        self.doc["materials"].append(entry)
        return len(self.doc["materials"]) - 1

    def add(self, name, p, n, uv, c, t):
        s = look(name)
        p, n = (v[:, (0, 2, 1)] * (1, 1, -1) for v in (p, n))
        uv = np.stack([uv[:, 0], -uv[:, 1]], -1) / s["tile"] if not name.startswith("atlas") else np.stack([uv[:, 0], 1 - uv[:, 1]], -1)
        c = np.round(np.clip(c, 0, 1) * 255)
        if not s["alpha"] and name not in ("atlas_rooms", "atlas_halls"):          # a window keeps a number of its own there, for whether it is lit at night
            c[:, 3] = 255
        look_at = dict(POSITION=self.store(p, FLOAT, "VEC3", 34962, True), NORMAL=self.store(n, FLOAT, "VEC3", 34962),
                       TEXCOORD_0=self.store(uv, FLOAT, "VEC2", 34962), COLOR_0=self.store(c, BYTE, "VEC4", 34962))
        small = len(p) < 65535
        index = self.store(t.reshape(-1), SHORT if small else LONG, "SCALAR", 34963)
        self.doc["meshes"][-1]["primitives"].append(dict(attributes=look_at, indices=index, material=self.painted(name, c[0, :3] / 255)))

    def write(self, path):
        self.doc.update(bufferViews=self.views, accessors=self.accessors, buffers=[dict(byteLength=self.size)])
        for key in ("images", "textures"):
            if not self.doc[key]:
                del self.doc[key]
        head = json.dumps(self.doc, separators=(",", ":")).encode()
        head += b" " * (-len(head) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(head) + self.size))
            f.write(struct.pack("<II", len(head), 0x4E4F534A) + head)
            f.write(struct.pack("<II", self.size, 0x004E4942) + b"".join(self.blob))


def weld(p, n, uv, c, t):
    """Corners that match in every way become one."""
    key = np.concatenate([np.round(p, 4), np.round(n, 2), np.round(uv, 4), np.round(c, 2)], 1).astype(np.float32)
    key[key == 0] = 0
    _, first, back = np.unique(key.view([("", np.float32)] * key.shape[1]).ravel(), return_index=True, return_inverse=True)
    t = back.reshape(-1)[t]
    q = p[first]
    t = t[np.linalg.norm(np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]), axis=1) > 1e-9]
    return q, n[first], uv[first], c[first], t


def save(m, path):
    w, parts = Writer(m.name), [(name, *weld(*m.piles[name].whole())) for name in sorted(m.piles)]
    for part in parts:
        w.add(*part)
    notes = w.doc["nodes"][0]["extras"]
    notes["solid"] = [w.plain(t) for t in solid([(name, p, t) for name, p, _, _, _, t in parts])]
    notes["lamps"] = [[x, z, -y, *rest] for x, y, z, *rest in lamps(parts)]
    distant = far.plain(parts)
    if distant:
        stays, p, n, looks, t = distant
        p, n = (v[:, (0, 2, 1)] * (1, 1, -1) for v in (p, n))
        notes["far"] = dict(stays=stays, points=w.plain(p, np.float32), ways=w.plain(np.round(n * 127), np.int8), looks=w.plain(looks, np.uint8),
                            corners=w.plain(t[:, (0, 2, 1)]))          # Godot goes round a face the other way
    w.write(path)


def load(path):
    """The file's description, and for every part (material, points z up, normals, uv, colours, triangles). A material's "pic" names its picture set."""
    with open(path, "rb") as f:
        data = f.read()
    long = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + long])
    blob = memoryview(data)[28 + long:]

    def take(k):
        a = doc["accessors"][k]
        v = doc["bufferViews"][a["bufferView"]]
        wide = WIDTH[a["type"]]
        got = np.frombuffer(blob, KINDS[a["componentType"]], a["count"] * wide, v["byteOffset"] + a.get("byteOffset", 0))
        return got.reshape(-1, wide) if wide > 1 else got

    for m in doc["materials"]:
        shown = m["pbrMetallicRoughness"].get("baseColorTexture")
        m["pic"] = shown and os.path.basename(doc["images"][doc["textures"][shown["index"]]["source"]]["uri"]).rpartition("_")[0]
    parts = []
    for mesh, at in _stand(doc, doc["scenes"][0]["nodes"], np.zeros(3)):
        for part in doc["meshes"][mesh]["primitives"]:
            p, n, uv, c = (take(part["attributes"][k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "COLOR_0"))
            p, n = (v[:, (0, 2, 1)] * (1, -1, 1) for v in (p + at if at.any() else p, n))
            parts.append((doc["materials"][part["material"]], p, n, uv, c / 255, take(part["indices"]).reshape(-1, 3).astype(np.int64)))
    return doc, parts


def _stand(doc, nodes, at):
    """Every mesh of a file and where it stands. Nothing in our files is turned."""
    for one in (doc["nodes"][k] for k in nodes):
        here = at + one.get("translation", (0, 0, 0))
        yield one["mesh"], here
        yield from _stand(doc, one.get("children", ()), here)
