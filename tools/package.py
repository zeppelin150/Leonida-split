#!/usr/bin/env python3
"""Builds the GTA V install layout in dist/gta5/.

    python3 tools/package.py

Copy the contents of dist/gta5/ into your GTA V Enhanced folder (the one
with GTA5_Enhanced.exe). Result:

    lua/leonida_split.lua             entry script LuaV picks up
    lua/leonida_split/leonida/...     core
    lua/leonida_split/leonida_content/...
    lua/leonida_split/hosts/gta5_luav/...
    lua/leonida_split/saves/          save files
"""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "dist" / "gta5"
MOD = OUT / "lua" / "leonida_split"


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    MOD.mkdir(parents=True)
    for pkg in ("leonida", "leonida_content"):
        shutil.copytree(SRC / pkg, MOD / pkg)
    shutil.copytree(SRC / "hosts" / "gta5_luav", MOD / "hosts" / "gta5_luav")
    (MOD / "hosts" / "gta5_luav" / "entry.lua").unlink()
    shutil.copy(SRC / "hosts" / "gta5_luav" / "entry.lua", OUT / "lua" / "leonida_split.lua")
    (MOD / "saves").mkdir()
    (MOD / "saves" / ".keep").write_text("")
    count = sum(1 for _ in MOD.rglob("*.lua")) + 1
    print(f"packaged {count} Lua files into {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
