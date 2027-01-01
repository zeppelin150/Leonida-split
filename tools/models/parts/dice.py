"""For whoever changes a shared part that finished models use. All of a model's dice come out of one cup, so a part that throws one more or one less changes everything
the model draws after it: other fronds, other lit windows, other chips in the paint. What is added goes inside aside(m); what takes the place of something else too, and
then spend() throws what the old piece threw."""
from shop.mesh import Model

from .walls import aside  # noqa: F401 (it belongs with the other)


def spend(m, draw, *args, **look):
    """Throws the dice that draw(m, ...) throws, and draws nothing."""
    trial = Model("trial")
    trial.dice = m.dice
    draw(trial, *args, **look)


def shaped(m, move, draw, *args, **look):
    """Draws something with its corners moved by move(points), which gets and gives them as rows of x, y, z: a cushion pressed flat on a board, a plank cut to fit a hull.
    The dice fall as they do without it."""
    loose = Model("loose")
    loose.dice = m.dice
    draw(loose, *args, **look)
    for stuff, pile in loose.piles.items():
        p, n, uv, c, t = pile.whole()
        m.put(stuff, move(p), t, n, uv, tint=c[:, :3], fade=c[:, 3])
