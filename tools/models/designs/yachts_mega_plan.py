"""Where things stand on Force Majeure, metres over the sea and along her, and her paints. From deck to deck she has 2.55 m, like the real ones; with more she looks like a model of
a smaller yacht."""
import numpy as np

from . import yachts_form as form
from . import yachts_inside as inside

DECK, TWO, THREE, ROOF = 2.2, 4.75, 7.3, 9.8     # after deck and saloon; guests' deck and bridge; sun deck; underside of the hard top
NAVY, GOLD, PAD, RED, WHITE = "#22355a", "#c9a45a", "#d9cdb4", "#8f2f2c", form.WHITE
WALNUT, CREAM, CARPET, GLOW = "#6a4630", "#ece5d6", "#cfc3aa", "#ffcf96"
DIM = ((.012, .016, .02), .62)                    # her glass from outside: dark enough for a mirror by day, thin enough for her lamps at night
AFT, STEP, WALL = -14., 0., -.6                  # where the house begins, where the low main deck ends and the foredeck begins, where the saloon ends
STERN = -22.14                                   # the after edge of the main deck; the stairs from the platform land behind it
STAIR = (3.42, .92, -18.8, -15.3)                # up to the guests' deck: its middle, how wide, foot and head
SHUT = -.62                                      # the doors that shut the side decks off from there forward
LANDING = (1.53, 2.57, 10.98)                    # the gate in the front of the guests' deck: from which x to which x, and the y at which the stair to the foredeck begins
F, CEIL = DECK + .012, 4.42                      # the saloon's carpet and its ceiling
BACK, LOBBY = -9.6, 0.                           # where the upper house begins, and where the bridge in it begins
B, SKY = TWO + .015, 7.02                        # the bridge's floor and its ceiling
DOOR = [(.95, B), (2., B), (1.97, 6.8), (.92, 6.8)]


class Open(inside.House):
    """A House with doorways: outlines in (y, z) and the side they are on, 1 starboard, -1 port. They get no panes."""

    def __init__(self, shell, doors=(), **how):
        super().__init__(shell, **how)
        self.glazed = self.holes
        self.holes = self.glazed + [self.ring(q, way) for q, way in doors]

    def panes(self, m, **how):
        every, self.holes = self.holes, self.glazed
        super().panes(m, **how)
        self.holes = every

    def _whole(self, low, top):
        """Her after edge is upright, but on the flat sheet it is a curve, because her front leans back in a curve."""
        q = super()._whole(low, top)
        (y0, z0), (y1, z1) = low[0], top[0]
        k = (q[:, 1] > z0 + 1e-6) & (q[:, 1] < z1 - 1e-6)
        k[k] = self._bare(q[k, 0], q[k, 1])[:, 1] < max(y0, y1) + .8
        q[k, 0] = np.sign(q[k, 0]) * self.side(np.interp(q[k, 1], (z0, z1), (y0, y1)), q[k, 1])
        return q


def _long(a, b, lean=.3, low=2.74, high=4.24):
    return [(a, low), (b, low), (b - lean, high), (a - lean * .4, high)]


SIDE, AHEAD = [(2.35, 5.83), (4.6, 5.83), (3.3, 6.86), (2.1, 6.86)], [(-2.25, 5.83), (2.25, 5.83), (2.02, 6.86), (-2.02, 6.86)]
HOUSE = form.Shell([(2.19, 3.7, 3.35, AFT, 10.9, 7.6), (3.2, 3.67, 3.31, AFT, 10.2, 7.3), (4.47, 3.58, 3.18, AFT, 8.3, 6.6)], 8, 9, 13, 2.6)
LOFT = form.Shell([(4.6, 3.05, 2.95, BACK, 7.3, 5.6), (5.83, 3.0, 2.86, BACK, 6.45, 5.3), (7.12, 2.9, 2.62, BACK, 4.7, 4.4)], 7, 8, 12, 2.5)
MAIN = Open(HOUSE, sides=[_long(-13.5, -8.1), _long(-7.0, -1.1)], thick=.1, cut=.42)
BRIDGE = Open(LOFT, [(DOOR, 1)], sides=[SIDE], front=[AHEAD], cut=.4)
