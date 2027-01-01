"""The order book: which models are wanted, how big, and which function makes each."""
import ast
import csv
import fnmatch
import functools
import importlib
import re
from collections import namedtuple

from .places import HOME as ROOT

VARIANT = re.compile(r"(?<=\d)_[b-z]$")          # a letter after the number: another look for the same lot (mixes.py)
Order = namedtuple("Order", "model family wide deep high copies name")
MAKERS = {}


def orders():
    """Every line of orders.csv by model name, and of extras.csv, which has the loose pieces that only the events use. A variant has the line of its model."""
    out = {}
    for book in ("orders.csv", "extras.csv"):
        with open(ROOT / book, newline="", encoding="utf-8") as f:
            out.update((r["model"], Order(r["model"], r["family"], float(r["wide_m"]), float(r["deep_m"]), float(r["high_m"]), int(r["copies"]), r["name"])) for r in csv.DictReader(f))
    out.update((name, out[base(name)]._replace(model=name, copies=0)) for name in drawn() if name not in out and base(name) in out)
    return out


def base(name):
    """The model that one is a variant of: sol_villa_03 for sol_villa_03_b, and every other name itself."""
    return VARIANT.sub("", name)


def model(pattern, numbers=(None,), **finish):
    """Marks a function as the maker of one model or a numbered run of them.

        @model("sol_clapboard_cottage_{:02d}", range(1, 11), dirt=1.2)
        def cottage(m, n): ...

    The function draws into m. m.order has the name, family and listed size; n is the number, or 1 if there is only one.
    Extra keywords go to shop.finish.finish: dirt, soil, ground, tide, deep, rays.
    """
    def mark(draw):
        for n in numbers:
            name = pattern if n is None else pattern.format(n)
            if name in MAKERS:
                raise KeyError(f"{name} is made twice")
            MAKERS[name] = (draw, 1 if n is None else n, finish)
        return draw
    return mark


@functools.cache
def drawn():
    """Which design file draws which model. The files are read, not run, so this works anywhere, and while somebody is still writing one of them."""
    out = {}
    for path in sorted((ROOT / "designs").glob("*.py")):
        for name in (name for mark in _marks(path) for name in _names(mark)):
            if name in out:
                print(f"    ! {name} is drawn twice, in {out[name]}.py and {path.name}", flush=True)
            out[name] = path.stem
    return out


def _marks(path):
    """The @model(...) lines of a design file, and whatever else stands over the same functions. Only these lines are read: whole files would take a while."""
    text, out = "\n" + path.read_text(encoding="utf-8"), []
    at = text.find("\n@model(")
    while at >= 0:
        end = text.find("\ndef ", at)
        try:
            out += ast.parse(text[at + 1:end] + "\ndef f(): pass\n").body[0].decorator_list
        except (SyntaxError, IndexError) as e:
            print(f"    ! designs/{path.name} can't be read yet: {e}", flush=True)
        at = text.find("\n@model(", end) if end > 0 else -1
    return out


def _names(mark):
    """The models one @model(...) line stands for. Its pattern and numbers have to be written out there, as text and a range."""
    if not isinstance(mark, ast.Call) or getattr(mark.func, "id", "") != "model":
        return []
    given = [*mark.args, *(k.value for k in mark.keywords if k.arg == "numbers")]
    pattern, *numbers = [eval(ast.unparse(a), {"__builtins__": {}, "range": range}) for a in given]
    return [pattern.format(n) for n in numbers[0]] if numbers else [pattern]


def load_designs(only=None):
    """Imports the files in designs/, or only some of them, which fills MAKERS."""
    for path in sorted((ROOT / "designs").glob("*.py")):
        if path.stem != "__init__" and (not only or path.stem in only):
            importlib.import_module(f"designs.{path.stem}")
    return MAKERS


def chosen(patterns, names):
    """Names matching any of the patterns. A pattern may also be a family or a design file's name."""
    book, homes, out = orders(), drawn(), []
    for name in names:
        family = book[name].family if name in book else ""
        if not patterns or any(fnmatch.fnmatch(name, p) or p in (family, homes.get(name, "")) for p in patterns):
            out.append(name)
    return out
