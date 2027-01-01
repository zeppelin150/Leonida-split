"""What a variant of a model has instead of that one's paints and words. mixes.py fills these lists while it draws one and empties them again; for every other model they are empty."""


class Instead(dict):
    """One thing for another, and which of them somebody asked for, so that a slip of the pen in a recipe doesn't go unseen."""

    def __init__(self):
        super().__init__()
        self.asked = set()

    def of(self, what):
        if what not in self:
            return what
        self.asked.add(what)
        return self[what]


PAINTS, WORDS = Instead(), Instead()
WALLS = []             # what turns the paint of boards, render and painted block into another one; the last one counts
MIRRORED = []          # one entry for each mirror it is drawn in


def turned():
    """Whether left and right are swapped, so that writing and printed pictures have to be drawn the wrong way round to read right."""
    return len(MIRRORED) % 2 == 1
