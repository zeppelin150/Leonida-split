#!/usr/bin/env python3
"""Takes our stand-ins out of the exported islands: what each design is, how big, and its shape.

    python3 tools/models/standins.py LIST.csv OUT_DIR

LIST.csv is models_to_make.csv, as handoff.py writes it. The loose pieces in extras.csv are added to it.

Run after tools/terrain/engine_export.py. Writes OUT_DIR/<model>.npz (corners, triangles, colours) and
standins.json with each design's bounds. Metres; x along the front, +y the front, z up, as in Blender.
"""
import csv
import json
import pathlib
import struct
import sys

import numpy as np

ENGINE = pathlib.Path(__file__).resolve().parent.parent / "engine" / "godot"
KINDS = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDE = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


class Glb:
    """A .glb file, read just far enough to get at its meshes."""

    def __init__(self, path):
        raw = pathlib.Path(path).read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        self.doc = json.loads(raw[20:20 + size])
        self.data = memoryview(raw)[20 + size + 8:]

    def array(self, index):
        what = self.doc["accessors"][index]
        view = self.doc["bufferViews"][what["bufferView"]]
        kind, wide = KINDS[what["componentType"]], WIDE[what["type"]]
        start = view.get("byteOffset", 0) + what.get("byteOffset", 0)
        step = view.get("byteStride") or np.dtype(kind).itemsize * wide
        rows = np.ndarray((what["count"], wide), kind, self.data, start, (step, np.dtype(kind).itemsize))
        out = np.array(rows)
        if what.get("normalized"):
            out = out / float(np.iinfo(kind).max)
        return out

    def named(self):
        """The first node of every model name."""
        for node in self.doc["nodes"]:
            title = str(node.get("extras", {}).get("model", "")).lower()
            if title and "mesh" in node:
                yield title, node["mesh"]


def shape(glb, mesh):
    """Corners, triangles, colours and which paint each triangle wears."""
    points, faces, colours, paints, names, base = [], [], [], [], [], 0
    for part in glb.doc["meshes"][mesh]["primitives"]:
        p = glb.array(part["attributes"]["POSITION"])
        t = glb.array(part["indices"]).reshape(-1, 3).astype(np.int64)
        c = glb.array(part["attributes"]["COLOR_0"])[:, :3] if "COLOR_0" in part["attributes"] else np.ones((len(p), 3))
        paint = glb.doc["materials"][part["material"]] if "material" in part else {}
        base_colour = paint.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])[:3]
        points.append(p), faces.append(t + base), colours.append(c * base_colour)
        paints.append(np.full(len(t), len(names))), names.append(paint.get("name", ""))
        base += len(p)
    p = np.concatenate(points)
    p = np.stack([p[:, 0], -p[:, 2], p[:, 1]], -1)          # Y up to Z up
    return p, np.concatenate(faces), np.concatenate(colours), np.concatenate(paints), names


def collect(wanted, out):
    found = {}
    for island in ("island", "sol"):
        for name in ("town.glb", "kit.glb", "life.glb"):
            glb = Glb(ENGINE / island / name)
            for title, mesh in glb.named():
                if title not in wanted or title in found:
                    continue
                p, t, c, m, names = shape(glb, mesh)
                np.savez_compressed(out / f"{title}.npz", p=p.astype(np.float32), t=t.astype(np.int32), c=c.astype(np.float32), m=m.astype(np.int16), names=np.array(names))
                low, high = p.min(0), p.max(0)
                found[title] = dict(low=[round(float(v), 3) for v in low], high=[round(float(v), 3) for v in high], triangles=len(t), island=island)
    return found


def draw(row, out):
    """Ships that sail and things that are scattered never stand in a town's file, so their kit draws them here. Needs bpy."""
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "terrain"))
    import placed_meshes as kit
    from kit_parts import Builder
    size, b = [float(row[k] or 0) for k in ("wide_m", "deep_m", "high_m")], Builder()
    kind, form = row["family"], int(row["model"][-2:])
    if kind == "planter":
        kit.kit_props.draw(b, kind, 1)
    elif kind in kit.kit_green.KINDS:
        b = kit.plant(kind, row["model"], 1)
    else:
        kit.drawing(kind)(b, *size, form - 1 if "stand_in_drawn_by" not in row else form)
    p, t, c = cut(b, form, kit.colour_of)
    np.savez_compressed(out / f"{row['model']}.npz", p=p, t=t, c=c, m=np.zeros(len(t), np.int16), names=np.array(["painted"]))
    return dict(low=[round(float(v), 3) for v in p.min(0)], high=[round(float(v), 3) for v in p.max(0)], triangles=len(t), island="island")


def cut(b, form, colour_of):
    """What a kit has drawn, cut into triangles: corners, triangles and colours. No two faces share a corner, as each has its own paint."""
    p, c, t, count = [], [], [], 0
    for face, colour in zip(b.faces, b.paints):
        p += [b.verts[i] for i in face]
        c += [colour_of(colour, form)] * len(face)
        t += [(count, count + k, count + k + 1) for k in range(1, len(face) - 1)]
        count += len(face)
    return np.array(p, np.float32), np.array(t, np.int32), np.array(c, np.float32)


def main(listed, out):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = {r["model"].lower(): r for book in (listed, pathlib.Path(__file__).with_name("extras.csv")) for r in csv.DictReader(open(book, encoding="utf-8"))}
    found = collect(rows, out)
    found.update({title: draw(row, out) for title, row in rows.items() if title not in found})
    for title, row in rows.items():
        if title in found:
            found[title].update(family=row["family"], name=row["name"], drawn_by=row.get("stand_in_drawn_by", ""),
                                copies=[int(row.get("cayo_hueso", row.get("copies"))), int(row.get("islas_del_sol", 0))], listed=[row["wide_m"], row["deep_m"], row["high_m"]])
    (out / "standins.json").write_text(json.dumps(dict(sorted(found.items())), indent=1))
    print(len(found), "of", len(rows), "found; missing:", sorted(set(rows) - set(found)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
