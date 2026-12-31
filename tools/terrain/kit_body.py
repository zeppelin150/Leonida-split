"""Puts a stand-in's walls where the real building has them.

A building of the game's takes up more ground than its walls: porches, decks, steps and eaves. The lot has
to hold all of it, but a house drawn that big would look too heavy, so the walls get the size of its drawn
outline, a porch where there's room for one in front, and decks or paving where it reaches further.
"""
from kit_homes import across, shifted

PORCH, WORTH_IT = 2.6, 1.8          # metres: the deepest porch, and the least gap at the side that gets a deck
WOODEN = {"house", "cottage", "general", "bar", "food"}
PLAIN = {"gas", "stilt", "tower"}          # these only change size


def draw(b, kit, kind, size, walls, form):
    """Draws a building with `kit`, which takes a builder, a size and a form, inside these walls."""
    w, d, h = size
    x0, y0, x1, y1 = walls
    porch = min(d / 2 - y1, PORCH)
    shifted(b, (x0 + x1) / 2, (y0 + y1 + porch) / 2, lambda k: kit(k, x1 - x0, y1 - y0 + porch, h, form))
    if kind in PLAIN:
        return
    lay = deck if kind in WOODEN else paving
    if x0 + w / 2 > WORTH_IT:
        lay(b, -w / 2, y0 + 1, x0 + .2, y1 - 1)
    if w / 2 - x1 > WORTH_IT:
        lay(b, x1 - .2, y0 + 1, w / 2, y1 - 1)
    if y0 + d / 2 > WORTH_IT:
        lay(b, x0 + .5, -d / 2, x1 - .5, y0 + .2)
    if d / 2 - y1 - porch > .5:
        b.box("concrete", (x0 + x1) / 2 - .8, y1 + porch, -.3, (x0 + x1) / 2 + .8, d / 2, .06)


def paving(b, x0, y0, x1, y1):
    b.box("concrete", x0, y0, -.3, x1, y1, .07)


def deck(b, x0, y0, x1, y1, top=.6):
    """Boards on short posts with a rail round the outside."""
    b.box("deck", x0, y0, top - .15, x1, y1, top)
    for i in range(across(x1 - x0, 3) + 1):
        for j in range(across(y1 - y0, 3) + 1):
            x, y = x0 + .1 + (x1 - x0 - .2) * i / across(x1 - x0, 3), y0 + .1 + (y1 - y0 - .2) * j / across(y1 - y0, 3)
            b.box("trim", x - .06, y - .06, -.4, x + .06, y + .06, top - .15)
    if x1 - x0 < y1 - y0:
        b.railing(x0 + .08 if x0 < 0 else x1 - .08, y0, x0 + .08 if x0 < 0 else x1 - .08, y1, top)
    else:
        b.railing(x0, y0 + .08, x1, y0 + .08, top)
