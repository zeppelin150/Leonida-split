"""Where things stand on the 62 ft flybridge yacht, metres over the sea and along her, her paints, and the shells she is built from. Heights and lengths after her class page,
.claude/skills/building-boats/references/classes/sport_62.md: share s of her length lies at y = 10.1 - 20.2 s."""
import numpy as np

from parts.helms import Look

from . import yachts_form as form
from . import yachts_inside as inside

BOW, TAIL = 9.39, -8.48                          # the hull; the platform goes on to -10.1
DECK, FORE, STEP = 1.95, 2.3, 3.3                # cockpit, side decks and saloon; where the foredeck begins and how high
F = DECK + .012                                  # the saloon's own floor lies on the sole
LOFT, CEIL, FLY = 4.08, 4.0, 4.27                # underside of the flybridge, ceiling of the saloon, the flybridge's floor
ROOF, CROWN = 6.34, 6.72                         # underside and top of the hard top
LOW, UNDER = -.15, 1.82                          # floor and ceiling of the cabins
BILGE = -.52                                     # floor of the engine room
AFT, RECESS = -4.85, -3.42                       # the glass wall, and how far the stair's corner reaches into the saloon
STAIR = (1.12, .77, -5.74, -3.46)                 # up to the flybridge: its middle, how wide, foot and head
DOWN = (-1.045, .85, .6, 10, .23)                  # down to the cabins: its middle, how wide, where it begins, how many steps, how long each is
HATCH = (.1, 1.0, 1.06, -6.56)                   # the engine hatch: its middle, width, length, and where its hinges lie
GATE = (1.42, 2.19)                               # the stairs at her stern, metres from the middle

PAINT, BLACK, BAND, LINER = "#a89793", "#1b1d20", "#26292c", "#f5f1e9"
SAND, COGNAC, WALNUT, OAK, NAVY = "#d9d0bf", "#a8693c", "#6b4a33", "#d9b98c", "#2f4359"
LOOK = Look(skin="#191b1d", roll="#1d1f21", deck="#26282a", seat="#26231f", stitch="#b98a5a", piping="#b98a5a", foot="#1d1f21")
OUTER = ((.014, .017, .022), .83)


class Band(form.Shell):
    """A Shell whose rings are joined one after the other, softened a little, and not by one fair curve: for sides with a brow in them."""

    def __init__(self, rings, levels=21, side=9, nose=12, square=2.3, soft=1):
        r = np.asarray(rings, float)
        z = np.unique(np.r_[np.linspace(r[0, 0], r[-1, 0], levels), r[:, 0]])
        every = np.column_stack([z] + [np.interp(z, r[:, 0], r[:, k]) for k in range(1, 6)])
        for _ in range(soft):
            every[1:-1, 1:] = every[:-2, 1:] * .25 + every[1:-1, 1:] * .5 + every[2:, 1:] * .25
        self.net = np.array([self._row(v, side, nose, square) for v in every])
        self.z, self.wide, self.slack, self.nose_from = z, float(r[:, 1:3].max() * 2), .002, side


class Walls(inside.House):
    """A House whose after edge may be bent: seen on the flat sheet it is no straight line when her nose has a kink in it."""

    def _whole(self, low, top):
        a, b = (np.column_stack([self.side(q[:, 0], q[:, 1]), q[:, 1]]) for q in (inside.dense(line, self.cut * .9, closed=False) for line in (low, top)))
        z = np.linspace(a[0, 1], b[0, 1], max(3, int((b[0, 1] - a[0, 1]) / .07) + 1))[1:-1]
        edge = np.column_stack([self.side(np.interp(z, (a[0, 1], b[0, 1]), (low[0][0], top[0][0])), z), z])
        flip = (-1, 1)
        return inside.dense(inside._apart(np.concatenate([a[::-1] * flip, edge * flip, b * flip, b[::-1], edge[::-1], a])[::-1]), self.cut * .97)


# the saloon: upright below the windscreen's foot, then 34 degrees from level; it leaves .74 m free beside it all the way to the foredeck
HOUSE = Band([(1.93, 1.64, 1.6, AFT, 4.5, 3.9), (2.78, 1.63, 1.59, AFT, 4.38, 3.8), (4.1, 1.6, 1.54, AFT, 2.42, 3.1)], 15)
# the brow in her own paint that grows out of the windscreen's head, and the black coaming of the flybridge on it: one skin in two paints
RIM = Band([(LOFT, 1.98, 2.2, -7.15, 2.45, 3.0), (4.22, 2.06, 2.42, -7.45, 1.95, 2.7), (4.4, 2.08, 2.36, -7.6, 1.3, 2.3), (4.56, 2.0, 2.12, -7.5, .98, 1.9), (5.02, 1.88, 2.0, -7.2, .84, 1.7)])
SPLIT = [(-7.7, 4.1), (-6.9, 4.14), (-5.6, 4.3), (-3.6, 4.47), (-1.4, 4.56), (9., 4.56)]          # where brow and coaming meet
TOPS = [(-7.7, 4.74), (-5.6, 4.82), (-3.6, 4.94), (-1.6, 5.0), (9., 5.0)]                         # the head of the coaming

ROOM = Walls(HOUSE, sides=[[(-4.68, 2.44), (1.15, 2.5), (2.78, 2.9), (1.72, 3.93), (-4.55, 3.93)]], front=[[(-1.22, 2.9), (1.22, 2.9), (1.1, 3.93), (-1.1, 3.93)]], thick=.08)
FENCE = Walls(RIM, thick=.1, cut=.18)          # finely cut, for the brow bends tightly


def side(z, y, gap=0., room=ROOM):
    """How far from the middle the lining is at height z and at y."""
    q = room.inner(z, gap)
    k = len(q) // 2 + 1
    return np.interp(y, q[:k, 1], q[:k, 0])
