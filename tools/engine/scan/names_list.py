#!/usr/bin/env python3
"""Lists every building name a file in the walkthrough's models folder can have.

    python3 tools/engine/scan/names_list.py PLACEMENTS_FOLDER OUT.csv

The folder holds the *_placements.json files that populate.py and populate_sol.py write. One of
the game's own buildings comes with its true size and with where the original stands in Leonida, if
it is one that tools/leonida/measure.py found on the real map. The other sizes are our stand-ins'.
"""
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "terrain"))
import game_models

ISLANDS = {"on_cayo_hueso": "cayo_hueso_3_placements.json", "on_islas_del_sol": "islas_del_sol_placements.json"}
FIELDS = ["file", "what", "whose_model", *ISLANDS, "wide_m", "deep_m", "high_m", "size_is", "real_one_near", "real_x", "real_y"]


def whose(item):
    if item["type"] == "unique":
        return "ours, a landmark"
    return "ours" if item["model"].startswith(("cayo_", "sol_")) else "the game's"


def original(model, size):
    """Size of a building, whether that is known, and where the game keeps it."""
    known = game_models.RECORDS.get(model)
    if not known:
        return dict(zip(FIELDS[5:9], [*size, "our stand-in's"]))
    return dict(zip(FIELDS[5:], [*known["size"], "true", known["where"], *known["at"][:2]]))


def rows(folder):
    """One row for each name, with how many stand on either island."""
    found = {}
    for island, file in ISLANDS.items():
        for item in json.loads((folder / file).read_text())["objects"]:
            row = found.setdefault(item["model"], dict(file=item["model"] + ".glb", what=item.get("name") or item["type"].replace("_", " "), whose_model=whose(item),
                                                       **dict.fromkeys(ISLANDS, 0), **original(item["model"], item["size"])))
            row[island] += 1
    first = ["the game's", "ours, a landmark", "ours"]
    return sorted(found.values(), key=lambda row: (first.index(row["whose_model"]), *[-row[i] for i in ISLANDS], row["file"]))


def main(folder, out):
    listed = rows(pathlib.Path(folder))
    with open(out, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        writer.writerows(listed)
    print(len(listed), "names")


if __name__ == "__main__":
    main(*sys.argv[1:3])
