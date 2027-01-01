"""Variants of a model: the same plan drawn again with other paints, other parts, other words and other people's things, so that no street is one house many times over.

    @model("sol_clapboard_cottage_01_b")
    def net_maker(m, n):
        with mixed(m, mirror=True, paint={"aqua": "butter", "gloss:white": "teal"}, words={"NO CREDIT": "CASH ONLY"},
                   swap={porch.column: dict(style="turned"), cottages_gables.on_the_porch: nets}):
            cottages_gables.gabled(m, 1)
        a_boat_in_the_yard(m)

A variant is called like its model with a letter after it, from b on. It keeps that one's lot, height, floors and doorstep, because the islands deal the looks of a model
out over the places where it stands. What the finish of the model asks for (dirt, soil and so on) goes for it too, unless its own @model line says otherwise.
"""
import contextlib
import functools
import importlib
import inspect
import sys

from . import instead

FOLDERS = ("designs.", "parts.")          # the files in which a function or a number is exchanged


class turn:
    """An argument that depends on what the model gave: turn(square="turned") puts one word for another and leaves those it doesn't know, turn(lambda rise: rise * 1.2)
    works it out."""

    def __init__(self, sum_=None, **words):
        self.sum, self.words = sum_, words

    def __call__(self, old):
        if self.sum:
            return self.sum(old)
        return self.words.get(old, old) if isinstance(old, str) else old


class around:
    """A function that gets the old one first and then whatever that was called with, to draw it with a change, twice, or only now and then."""

    def __init__(self, new):
        self.new = new


@contextlib.contextmanager
def mixed(m, mirror=False, paint=None, words=None, swap=None, walls=None, strict=True):
    """Everything drawn inside is drawn with these changes. One may stand in another, and then the inner one counts.

    mirror  swaps left and right. Signs still read the right way round. What is drawn after the with is not mirrored.
    paint   one paint for another: {"white": "cream"} wherever the model says white, {"gloss:white": "teal"} only on that stuff (gloss is trim, doors, posts and rails;
            paint is boards). Only paints given by name or as "#rrggbb" can change.
    words   what a sign, a boat's stern or a house number says instead: {"THE RUSTY GAFF": "CONCH HOUSE"}, the whole text as the model has it.
    swap    for a function of a part or a design, one of: another function that takes the same; a dict of arguments it gets whatever the model says (a turn among them
            works on what the model says); or around(f), where f(old, ...) may draw the old one too. For a class such as Window a dict of arguments, or around(f) with
            f(old, self, ...). For a number, a word or a table in a file its place as text, {"cottages_frame.PORCH": 4.2}; of a table only the entries named change.
    walls   a function that gets each paint a model gives to boards, render or painted block, as it is written there, and gives the one to use.
    strict  says so when a paint or a text in the lists was never asked for. Lists made for many models leave that out.
    """
    told = m.name if strict else None
    with _listed(instead.PAINTS, paint, told, "painted"), _listed(instead.WORDS, words, told, "written"), _stacked(instead.MIRRORED, mirror), \
            _stacked(instead.WALLS, walls), _exchanged(swap), m.at(mirror=mirror):
        _forget(mirror or paint or words or walls)
        try:
            yield m
        finally:
            _forget(mirror or paint or words or walls)


@contextlib.contextmanager
def _listed(book, more, told, how):
    """A list with more in it for a while. Tells of what in it was never asked for."""
    old = dict(book)
    book.update(more or {})
    book.asked -= set(more or {})
    try:
        yield
        idle = [k for k in more or {} if k not in book.asked]
        if idle and told:
            print(f"    ! {told}: nothing here is {how} {', '.join(map(repr, idle))}", flush=True)
    finally:
        book.clear()
        book.update(old)


@contextlib.contextmanager
def _stacked(pile, one):
    if one:
        pile.append(one)
    try:
        yield
    finally:
        if one:
            pile.pop()


def _forget(changed):
    """What is drawn once and then copied has to be drawn again when its paints or its writing change."""
    for file in _files() if changed else ():
        for thing in list(vars(file).values()):
            if hasattr(thing, "cache_clear"):
                thing.cache_clear()


def _files():
    return [file for name, file in list(sys.modules.items()) if name.startswith(FOLDERS) and file]


# exchanging ---------------------------------------------------------------------------------------------------

@contextlib.contextmanager
def _exchanged(swap):
    """Puts something else in the place of functions, arguments, numbers and tables, in every file that knows them, and puts the old ones back."""
    undo = []
    try:
        for what, new in (swap or {}).items():
            undo += _named(what, new) if isinstance(what, str) else _class(what, new) if inspect.isclass(what) else _function(what, new)
        yield
    finally:
        for put_back in reversed(undo):
            put_back()


def _function(old, new):
    if isinstance(new, dict):
        drawn = _told(old, new)
    elif isinstance(new, around):
        drawn = functools.wraps(old)(functools.partial(new.new, old))
    else:
        drawn = new
    undo = []
    for file in _files():
        for name, thing in list(vars(file).items()):
            if thing is old:
                setattr(file, name, drawn)
                undo.append(functools.partial(setattr, file, name, old))
            elif type(thing) is dict:
                undo += _in_table(thing, old, drawn)
    if not undo:
        raise ValueError(f"no file in designs or parts has {getattr(old, '__qualname__', old)}, so it can't be exchanged")
    return undo


def _in_table(table, old, new):
    """The same where a file keeps its functions in a table, one for each kind of wall."""
    keys = [k for k, v in table.items() if v is old]
    for k in keys:
        dict.__setitem__(table, k, new)
    return [functools.partial(dict.__setitem__, table, k, old) for k in keys]


def _told(old, given):
    """A function that gets some of its arguments from here, whatever it is called with."""
    takes = inspect.signature(old)
    _known(takes, old, given)

    @functools.wraps(old)
    def drawn(*a, **k):
        call = takes.bind_partial(*a, **k)
        _settle(call, given)
        return old(*call.args, **call.kwargs)
    return drawn


def _known(takes, old, given):
    """Stops with the list of what it takes, if it is to get something else."""
    loose = any(p.kind is p.VAR_KEYWORD for p in takes.parameters.values())
    wrong = [k for k in given if k not in takes.parameters]
    if wrong and not loose:
        raise TypeError(f"{getattr(old, '__qualname__', old)} doesn't take {', '.join(wrong)}. It takes {', '.join(takes.parameters)}")


def _settle(call, given):
    """Puts the given arguments into a call. Those a function takes only as loose keywords go among these."""
    call.apply_defaults()
    loose = next((name for name, p in call.signature.parameters.items() if p.kind is p.VAR_KEYWORD), None)
    for name, new in given.items():
        home = call.arguments if name in call.signature.parameters else call.arguments[loose]
        home[name] = new(home.get(name)) if isinstance(new, turn) else new


def _class(old, given):
    """The same for what a class is made with. Classes made from it, as Door is from Window, stay as they are."""
    made, takes = old.__init__, inspect.signature(old.__init__)
    if isinstance(given, dict):
        _known(takes, old, given)

    @functools.wraps(made)
    def init(self, *a, **k):
        if type(self) is not old:
            return made(self, *a, **k)
        if isinstance(given, around):
            return given.new(made, self, *a, **k)
        call = takes.bind_partial(self, *a, **k)
        _settle(call, given)
        return made(*call.args, **call.kwargs)
    old.__init__ = init
    return [functools.partial(setattr, old, "__init__", made)]


def _named(place, new):
    """A number, a word or a table, given by its place: file.NAME."""
    where, name = place.rsplit(".", 1)
    file = _file(f"designs.{where}") or _file(f"parts.{where}")
    if not hasattr(file, name):
        raise ValueError(f"there is no {place} in designs or parts")
    old = getattr(file, name)
    if isinstance(old, dict) and isinstance(new, dict):
        kept = dict(old)
        dict.update(old, new)
        return [functools.partial(_restore, old, kept)]
    homes = [f for f in _files() if getattr(f, name, None) is old]          # also where another file took it over by that name
    for f in homes:
        setattr(f, name, new)
    return [functools.partial(setattr, f, name, old) for f in homes]


def _file(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError as e:
        if e.name != name:
            raise
        return None


def _restore(table, old):
    dict.clear(table)
    dict.update(table, old)
