"""What the shared parts are, read out of their files without running them, so that it works without Blender.

Nothing asked for: a line or two about every file with the names of its parts. The name of a file: everything in it with its arguments. Any other word:
the parts whose name or description speaks of it.
"""
import ast
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
BASIC = ("solids", "outline", "mesh", "letters", "colour", "stuffs")          # of the workshop itself, what one draws with


def _files():
    """Every file by its short name: the parts first, then the workshop's own."""
    out = {}
    for folder in (HERE.parent / "parts", HERE):
        out.update({p.stem: p for p in sorted(folder.glob("*.py")) if p.stem != "__init__" and p.stem not in out})
    return out


def _read(path):
    """What a file says about itself, and its public functions and classes."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return ast.get_docstring(tree) or "", [n for n in tree.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_")]


def _entry(node):
    """A part, its arguments and what its description says."""
    made_by, says = node, (ast.get_docstring(node) or "").replace("\n", " ")
    if isinstance(node, ast.ClassDef):
        made_by = next((f for f in node.body if isinstance(f, ast.FunctionDef) and f.name == "__init__"), None)
    return f"  {node.name}({ast.unparse(made_by.args) if made_by else ''})" + (f"\n      {' '.join(says.split())}" if says else "")


def _brief(says, most=330):
    """The first paragraph of a description, cut after a sentence if it is long."""
    text = " ".join(says.partition("\n\n")[0].split())
    return text if len(text) <= most else text[:text.rfind(" ", 0, most)].rstrip(",;:") + " ..."


def short():
    for name, path in _files().items():
        if path.parent.name == "parts" or name in BASIC:
            says, parts = _read(path)
            yield f"{path.parent.name}/{name}: {_brief(says)}\n    {', '.join(n.name for n in parts)}"
    yield "\nforge.py parts FILE ... gives the arguments of everything in a file, forge.py parts WORD ... every part that speaks of a word."


def full(name):
    says, parts = _read(_files()[name])
    yield f"\n{name}: {says}"
    yield from map(_entry, parts)


def speaking_of(word):
    """Every part whose name or description has this word in it."""
    yield f"\nparts that speak of {word}:"
    for name, path in _files().items():
        for node in _read(path)[1]:
            if word.lower() in f"{node.name} {ast.get_docstring(node) or ''}".lower():
                yield f"{name}.{_entry(node).strip()}"


def lines(asked):
    files = _files()
    if not asked:
        yield from short()
    for word in asked:
        yield from full(word) if word in files else speaking_of(word)
