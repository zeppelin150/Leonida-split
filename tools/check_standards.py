#!/usr/bin/env python3
"""Checks the team coding standards and the portability rules.

    python3 tools/check_standards.py

1. Every source file is at most 500 lines.
2. Every function has cyclomatic complexity under 10 (needs `pip install lizard`).
3. The core (src/leonida, src/leonida_content) only uses the Lua 5.1 / Luau
   shared subset and never touches io, os, ffi or the game.
4. Every native the GTA V host calls exists in LuaV's bindings
   (tools/luav_natives.txt, extracted from LuaV's natives.cpp).
"""
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
MAX_LINES = 500
MAX_CCN = 9  # "under 10"

CORE_DIRS = [SRC / "leonida", SRC / "leonida_content"]
GTA5_HOST = SRC / "hosts" / "gta5_luav"

FORBIDDEN = [
    (r"\bgoto\b", "goto (not in Lua 5.1 or Luau)"),
    (r"(?<![-/])//(?!/)", "integer division // (not in Lua 5.1)"),
    (r"\bcontinue\b", "continue (Luau only)"),
    (r"\bffi\b", "LuaJIT ffi"),
    (r"\bio\.", "io library (hosts only)"),
    (r"\bos\.", "os library (hosts only)"),
    (r"\bloadstring\b|\bsetfenv\b|\bgetfenv\b", "dynamic code / environments"),
    (r"\b(PLAYER|ENTITY|PED|HUD|GRAPHICS|STREAMING|TASK|WEAPON|MISC|VEHICLE|BUILTIN)\.", "game native in core"),
]

NATIVE_CALL = re.compile(r"\b([A-Z][A-Z0-9_]+)\.([A-Z_][A-Z0-9_]+)\s*\(")


def lua_files(paths):
    for base in paths:
        yield from sorted(base.rglob("*.lua"))


def strip_comments_and_strings(text):
    text = re.sub(r"--\[\[.*?\]\]", "", text, flags=re.S)
    text = re.sub(r"--[^\n]*", "", text)
    text = re.sub(r'"(?:\\.|[^"\\])*"', '""', text)
    return re.sub(r"'(?:\\.|[^'\\])*'", "''", text)


def check_lengths(errors):
    for f in list(lua_files([SRC, ROOT / "tests"])) + sorted((ROOT / "tools").glob("*.py")):
        n = len(f.read_text().splitlines())
        if n > MAX_LINES:
            errors.append(f"{f.relative_to(ROOT)}: {n} lines (max {MAX_LINES})")


def check_complexity(errors):
    files = [str(f) for f in lua_files([SRC])]
    try:
        out = subprocess.run(
            [sys.executable, "-m", "lizard", "-l", "lua", "-C", str(MAX_CCN), "-w", *files],
            capture_output=True, text=True, check=False,
        )
    except FileNotFoundError:
        errors.append("lizard not installed: pip install lizard")
        return
    for line in out.stdout.splitlines():
        if "warning" in line:
            errors.append("complexity: " + line.replace(str(ROOT) + "/", ""))


def check_portability(errors):
    for f in lua_files(CORE_DIRS):
        code = strip_comments_and_strings(f.read_text())
        for pattern, why in FORBIDDEN:
            for m in re.finditer(pattern, code):
                line = code[: m.start()].count("\n") + 1
                errors.append(f"{f.relative_to(ROOT)}:{line}: {why}")


TRAILING_REQUIRE = re.compile(r"\n[ \t]*require\([^\n]*\)[ \t]*,?[ \t]*\n[ \t]*\}")


def check_trailing_require(errors):
    """Lua 5.4+ require returns two values; a trailing call in a table
    constructor adds a junk entry. Parenthesise it: (require(...))."""
    for f in lua_files(CORE_DIRS):
        code = strip_comments_and_strings(f.read_text())
        for m in TRAILING_REQUIRE.finditer(code):
            line = code[: m.start()].count("\n") + 2
            errors.append(f"{f.relative_to(ROOT)}:{line}: trailing require in table constructor")


def check_natives(errors):
    known = set((ROOT / "tools" / "luav_natives.txt").read_text().split())
    for f in lua_files([GTA5_HOST]):
        code = strip_comments_and_strings(f.read_text())
        for ns, name in NATIVE_CALL.findall(code):
            if f"{ns}.{name}" not in known:
                errors.append(f"{f.relative_to(ROOT)}: {ns}.{name} is not a LuaV native")


def main():
    errors = []
    check_lengths(errors)
    check_complexity(errors)
    check_portability(errors)
    check_trailing_require(errors)
    check_natives(errors)
    for e in errors:
        print(e)
    print(f"{len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
