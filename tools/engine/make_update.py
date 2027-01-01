#!/usr/bin/env python3
"""Packs the walkthrough's scripts and shaders into update.pck, which replaces the ones inside the program it lies beside.
What make_room.py wrote goes in too, and so do pieces of the islands that were mended after the islands went out.

    python3 tools/engine/make_update.py OUT_DIR [--godot PATH]

The program was exported with its scripts turned into tokens, so the update has to be made by exporting too: a copy of the
project without the islands, which takes seconds.
"""
import argparse
import os
import pathlib
import shutil
import subprocess
import tempfile

PROJECT = pathlib.Path(__file__).resolve().parent / "godot"
KINDS = ("*.gd", "*.gd.uid", "*.gdshader", "*.gdshader.uid", "*.tscn", "project.godot", "export_presets.cfg")


def run(godot, *words):
    done = subprocess.run([godot, "--headless", *map(str, words)], capture_output=True, text=True)
    if done.returncode or "SCRIPT ERROR" in done.stderr:
        raise SystemExit(done.stdout[-1500:] + done.stderr[-3000:])
    return done.stdout


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("out", type=pathlib.Path)
    p.add_argument("--godot", default=os.environ.get("GODOT") or shutil.which("godot") or "godot")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as spare:
        spare = pathlib.Path(spare)
        for kind in KINDS:
            for file in PROJECT.glob(kind):
                shutil.copy(file, spare / file.name)
        if (PROJECT / "newer").exists():
            shutil.copytree(PROJECT / "newer", spare / "newer")
        run(args.godot, "--path", spare, "--import")
        run(args.godot, "--path", spare, "--export-pack", "Windows", spare / "whole.pck")
        print(run(args.godot, "--main-pack", spare / "whole.pck", "--script", "res://update_pack.gd", "--", (args.out / "update.pck").resolve(), PROJECT).strip().split("\n")[-1])


if __name__ == "__main__":
    main()
