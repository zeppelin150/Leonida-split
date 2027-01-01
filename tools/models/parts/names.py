"""A list of things by name that designs may add to, like the goods that rooms.row puts on a shelf."""


class Names(dict):
    """Things by name; what says what they are, for the two sentences below. A name keeps its meaning: a design that gave one of these another would change every model
    drawn after it, and nobody would know why. One that there isn't stops with a list of those there are."""

    def __init__(self, what, *more):
        self.what = what
        super().__init__(*more)

    def update(self, *more, **named):
        for name, thing in dict(*more, **named).items():
            self[name] = thing

    def __setitem__(self, name, thing):
        told = lambda f: (getattr(f, "__module__", 0), getattr(f, "__qualname__", f))          # by where it was written, for a file that is loaded again makes its functions anew
        if name in self and told(self[name]) != told(thing):
            raise ValueError(f"there are {self.what} called {name!r} already, and they mean something else: give yours a name of its own")
        super().__setitem__(name, thing)

    def __missing__(self, name):
        raise ValueError(f"there are no {self.what} called {name!r}. There are {', '.join(sorted(self))}")
