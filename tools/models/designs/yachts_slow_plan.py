"""Where things stand on Doña Paciencia, metres over the sea and along her, and her paints."""
import numpy as np

from . import yachts_form as form


class Tapered(form.Shell):
    """A house whose sides draw in forward of y = 0 as the rail does, so that the way along them stays .8 m wide up to the foredeck."""

    @staticmethod
    def _row(v, side, nose, square):
        row = form.Shell._row(v, side, nose, square)
        row[:, 0] *= 1 - .019 * np.clip(row[:, 1], 0, None) ** 1.6
        return row


DECK, FLY, ROOF = 1.95, 4.1, 6.08                # cockpit and saloon; boat deck; underside of the wheelhouse's roof
LOFT, CEIL = 3.99, 3.974                         # underside of the boat deck; ceiling of the saloon
AFT, FORE, STEP = -5.9, 5.6, 5.45                # where the lower house begins and ends, and where the low sole ends, clear of the boat deck, and the foredeck begins
WALL = .65                                       # the bulkhead between the saloon and the cabin, which stays shut
STERN = -12.42                                   # so far aft her sides reach; the gate in her transom lies behind it
GATE = (1.3, 2.22)                               # the way in over the stern, metres from the middle
STAIR = (-1.95, .78, -9.75, -7.5)                # up to the boat deck: its middle, how wide, foot and head
GREEN, CREAM, OXIDE, WOOD, GOLD, YELLOW = "#1f4b3f", "#eadfc2", "#7a2f26", form.WOOD, "#d9a93c", "#e0a92e"
BRASS, PANEL, LINEN = "#c79a4a", "#a8683a", "#efe6cf"
HOUSE = Tapered([(1.88, 2.06, 2.06, AFT, FORE, 2.0), (3.0, 2.05, 2.05, AFT, FORE - .05, 2.0), (4.0, 2.03, 2.03, AFT, FORE - .14, 2.0)], 6, 11, 10, 2.7)
PANES = [(y - .5, 2.86, y + .5, 3.7) for y in (-5.05, -3.6, -2.15, -.7)]          # the saloon's windows, the same on both sides
CABIN = [(-1.6, -1.5), (1.6, -1.5), (1.6, 2.2), (.95, 3.1), (-.95, 3.1), (-1.6, 2.2)]          # the wheelhouse's outline at the boat deck
