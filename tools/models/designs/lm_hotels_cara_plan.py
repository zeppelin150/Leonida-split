"""Hotel La Caracola: where its walls stand, how high its floors are, its colours.

A broad ground floor fills the lot; an arcade runs along its front (+y) and the side to the main street (+x) and cuts the corner between them. The tower stands on it, flush with
the shops: its front at SHOP, its side at LOBBY."""
import numpy as np

from parts import roofs

EAST, WEST, FRONT, REAR, CUT = 20.6, -20.6, 13.6, -13.6, 3.             # the outer line of the arcade and the blind sides; what is cut off at the corner
SHOP, LOBBY, NIB = 10., 17., 2.4                                        # the wall of the shops, the wall to the main street, and its own cut corner
LEFT, BACK = -17.6, -4.6                                                # the tower's other two walls
WALK, CEIL, TERRACE, STOREY, DECK, TOP = .15, 3.95, 4.9, 3.2, 20.9, 21.85
GATE = .42                                                              # how thick a parapet is
WALL, TRIM, GREEN, LOW = "#e9b5a6", "#f4e9d6", "#2c6350", "#c98d7e"
STYLE = roofs.Style("paletile", "#cf9f88", TRIM, under="#e6dccb", age=.5)

WAY = [(EAST, REAR), (EAST, FRONT - CUT), (EAST - CUT, FRONT), (WEST, FRONT)]                            # the outer line, as one walks with the hotel on the left
SHOPS = [(LOBBY, REAR), (LOBBY, SHOP - NIB), (LOBBY - NIB, SHOP), (WEST, SHOP)]                          # the line of the shops
BLOCK = np.array([(LOBBY, BACK), (LOBBY, SHOP), (LEFT, SHOP), (LEFT, BACK)])                              # the tower


def ring(shift):
    """The tower's four corners, moved out so far."""
    return BLOCK + np.array([(1, -1), (1, 1), (-1, 1), (-1, -1)]) * shift
