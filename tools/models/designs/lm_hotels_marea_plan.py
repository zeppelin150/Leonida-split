"""Casa Marea's plan: a long house by the sea bent twice, so that its two wings hold a terrace between them and every room sees water. The front looks to the street (+y), the
arcade to the sea (-y). Everything about a wing is drawn for the one at +x and mirrored for the other."""
import math

import numpy as np

HALF, BEND, MID, TURN = 5.3, 17.6, 5.1, 35.                             # half the house's depth; where its middle line bends; where that line lies; and by how much it turns
LONG, PAV, WIDE = 19.5, 8.2, 5.8                                        # a wing's middle line from the bend to its end, how much of that is pavilion, and half the pavilion's width
GROUND, FIRST, SECOND, EAVE, CROWN = .6, 5.1, 8.5, 11.9, 13.1           # the floors, the top of the walls, and of the pavilions' walls
FRONT, SEA = MID + HALF, MID - HALF
ARCADE, DEEP = -4., .46                                                 # the face of the arcade to the sea, and how thick it is
SLOPE, OVER = .5, .8
GATE, FACE, PORCH = 4.9, 11.4, 12.95                                                 # half the width of the middle of the front, its face, and the face of its porch
PATIO, SHORE = .44, -13.3                                              # the terrace by the sea: its height and its edge

WALL, TRIM, LOW, BLUE, SHADE, TILE = "#eddfb9", "#f3efe2", "#d3bd8d", "#24539c", "#4d7f8c", "#d3aa94"

WAY = np.array([math.cos(math.radians(TURN)), -math.sin(math.radians(TURN))])
OUT = np.array([-WAY[1], WAY[0]])                                       # across a wing, to the street


def spot(s, t):
    """A place in the wing at +x: s metres along its middle line from the bend, t metres from it towards the street."""
    return np.array([BEND, MID]) + WAY * s + OUT * t


def mitre(t):
    """Where the line t metres from the middle line turns: how far along the wing."""
    return -t * math.tan(math.radians(TURN / 2))


def corner(t):
    """The point where that line turns."""
    return np.array([BEND + t * math.tan(math.radians(TURN / 2)), MID + t])
