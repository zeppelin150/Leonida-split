#!/usr/bin/env python3
"""Makes one zip with a seafront of kitbashed models in it, each design beside its other looks, and a small Windows program to walk along it.

    python3 tools/engine/street.py MODELS_FOLDER OUT.zip [--pictures FOLDER] [--godot PATH] [--linux FOLDER]

The pictures may come from another folder, with smaller copies in it. --linux makes the same thing for this machine instead of the zip, to try it.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "models"))
from shop.order import base, drawn, orders  # noqa: E402
from shop.pack import pictures  # noqa: E402

SCRIPTS = "street player daytime models model_file model_reader shop_file shop_paints shop_swaps lanterns where".split()
GROUND = [f"textures/{name}_{part}.jpg" for name in ("lawn", "paving", "grit", "concrete") for part in "cn"]
WALK, ROAD, WALL = 0., (2., 7.8), 12.          # metres south of the lots: where the pavement starts, the road's edges, the sea wall
# what stands where: a stop for the number keys, the designs there, what people call them, how far back from the pavement, and the gap between two
ASHORE = (("Cottages", ("sol_clapboard_cottage_03", "sol_clapboard_cottage_01"), "Cottage", 2.6, 3.2),
          ("Houses", ("sol_clapboard_house_08", "sol_clapboard_house_11"), "House", 3.2, 3.6),
          ("Shops", ("sol_arcade_shop_07", "sol_arcade_shop_03"), "Arcade shop", .2, 2.),
          ("Rows of shops", ("sol_arcade_row_02",), "Row of shops", .2, 3.),
          ("Raised homes", ("cayo_ls_raised_home_02",), "Raised home", 3., 4.))
AFLOAT = (("cayo_lobster_boat_01", "Lobster boat"), ("cayo_shrimp_boat_01", "Shrimp boat"), ("sol_wooden_skiff_01", "Skiff"))
READ_ME = """A seafront with our kitbashed models on it, running in Godot 4.5.

Unzip the whole folder and start KitbashStreet.exe. Windows may warn that it doesn't know the publisher: More info, then Run anyway.

Every design stands beside its other looks, which are named _b, _c and _d. The words on the screen say which one you are looking at.
The keys are written along the bottom of the screen. The models and their pictures are ordinary files in the models folder.
"""


def looks(name):
    """A design and its other looks, in order."""
    return [name] + sorted(one for one in drawn() if one != name and base(one) == name)


def lot(size, model, called, at, turn, afloat=False):
    number = "" if called in ("Lobster boat", "Shrimp boat", "Planter", "Sea rock") else " %d" % int(base(model)[-2:])
    return dict(model=model, called=called + number, at=[round(at[0], 2), round(at[1], 2)], turn=turn, size=[size.wide, size.deep, size.high], afloat=afloat)


def plan():
    """The whole street from west to east, in metres: x east, z south."""
    size, lots, views, x = orders(), [], [], 0.
    for stop, designs, called, back, gap in ASHORE:
        views.append(dict(name=stop, at=[round(x + 4, 1), 9.2], look=[round(x + 17, 1), -4.]))
        for name in (one for design in designs for one in looks(design)):
            wide, deep = size[name].wide, size[name].deep
            lots.append(lot(size[name], name, called, (x + wide / 2, WALK - back - deep / 2), 180))
            x += wide + gap
        x += 5
    east, x = x, 8.
    views.append(dict(name="Boats", at=[x - 4, WALL - 2.5], look=[x + 14, WALL + 4]))
    for design, called in AFLOAT:
        for name in looks(design):
            lots.append(lot(size[name], name, called, (x + size[name].deep / 2, WALL + 1.5 + size[name].wide / 2), 90, True))
            x += size[name].deep + 3
    for n, name in enumerate(looks("cayo_sea_rock_01")):
        lots.append(lot(size[name], name, "Sea rock", (x + 3 + 3.6 * n, WALL + 3), 0, True))
    for n in range(int(east / 24)):
        name = looks("cayo_tiled_planter_01")[n % 3]
        lots.append(lot(size[name], name, "Planter", (16 + 24 * n, WALL - 1.1), 0))
    return dict(lots=lots, views=views, west=0., east=round(east, 1), walk=WALK, road=ROAD, wall=WALL)


def project(folder, street):
    """Only what the street needs of the walkthrough's project."""
    source = HERE / "godot"
    for name in SCRIPTS:
        shutil.copy(source / f"{name}.gd", folder)
    for file in (*source.glob("*.gdshader"), source / "export_presets.cfg"):
        shutil.copy(file, folder)
    settings = (source / "project.godot").read_text().replace("res://boot.tscn", "res://street.tscn").replace("Cayo Hueso walkthrough", "Kitbash street")
    (folder / "project.godot").write_text(settings)
    (folder / "street.tscn").write_text('[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://street.gd" id="1"]\n\n'
                                        '[node name="Street" type="Node3D"]\nscript = ExtResource("1")\n')
    (folder / "lots.json").write_text(json.dumps(street))


def run(godot, *words):
    done = subprocess.run([godot, "--headless", *map(str, words)], capture_output=True, text=True)
    if done.returncode or "SCRIPT ERROR" in done.stderr or "ERROR: Cannot" in done.stderr:
        raise SystemExit(done.stdout[-1500:] + done.stderr[-3000:])


def belongings(street, folder, small):
    """Every file that has to lie in the models folder: its place there, and where it is now."""
    out = {}
    for name in sorted({one["model"] for one in street["lots"]}):
        out[f"{name}.glb"] = folder / f"{name}.glb"
        out.update((place, small / pathlib.Path(place).name) for place in pictures(folder / f"{name}.glb"))
    out.update((place, small / pathlib.Path(place).name) for place in GROUND)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("models", type=pathlib.Path)
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("--pictures", type=pathlib.Path)
    p.add_argument("--godot", default=os.environ.get("GODOT") or shutil.which("godot") or "godot")
    p.add_argument("--linux", type=pathlib.Path)
    args = p.parse_args()
    street = plan()
    files = belongings(street, args.models, args.pictures or args.models / "textures")
    with tempfile.TemporaryDirectory() as spare:
        spare = pathlib.Path(spare)
        (spare / "project").mkdir()
        project(spare / "project", street)
        run(args.godot, "--path", spare / "project", "--import")
        if args.linux:
            return ashore(args, files, spare)
        program = spare / "KitbashStreet.exe"
        run(args.godot, "--path", spare / "project", "--export-release", "Windows", program)
        with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            z.writestr("KitbashStreet/Read me.txt", READ_ME.replace("\n", "\r\n"))
            z.write(program, "KitbashStreet/KitbashStreet.exe")
            for place, file in files.items():
                z.write(file, f"KitbashStreet/models/{place}", zipfile.ZIP_DEFLATED if place.endswith(".glb") else zipfile.ZIP_STORED)
    print(f"{args.out}: {args.out.stat().st_size / 1e6:.1f} MB, {sum(f.endswith('.glb') for f in files)} models, {len(street['lots'])} lots, {street['east']:.0f} m of street")


def ashore(args, files, spare):
    """The same project and a folder of links to the models, for the editor on this machine."""
    shutil.copytree(spare / "project", args.linux / "project", dirs_exist_ok=True)
    for place, file in files.items():
        link = args.linux / "models" / place
        link.parent.mkdir(parents=True, exist_ok=True)
        link.unlink(missing_ok=True)
        link.symlink_to(file.resolve())


if __name__ == "__main__":
    main()
