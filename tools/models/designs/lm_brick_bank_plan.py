"""The plan of the Second National Bank: a wedge on a corner lot, 18 by 18 m, front to +y. Its front +x corner is cut off for the door and carries an eight-sided turret.

Stripes of five courses of red brick and three of cream paint give every height: sills, lintels and strings lie where a stripe ends.
"""
import math

import numpy as np

from .lm_brick_work import Clay, up

CREAM_STONE = "#dfc187"                                                        # mouldings, lintels, the frames in the frieze
COAT = 1.6 / 22                                                                # a course of the pale brick, which is a little higher than the red
RED = Clay("#eebda8", CREAM_STONE, stuff="redbrick", lumps=.26)
CREAM = Clay("#fff6cf", CREAM_STONE, stuff="tanbrick", lumps=.12, scale=(.72, 1.45 / 16 / COAT))          # its picture shows stubby bricks: drawn longer and flatter
OXBLOOD, OCHRE, WOOD, SAGE, IRON, TILE = "#5c2a22", "#b88a48", "#54291d", "#8e9c7d", "#1d1f1f", "#c4937f"


def stripes(z, text):
    """Bands from z upwards, each (foot, top, brick): r5 is five courses of red, c3 three of cream."""
    out = []
    for word in text.split():
        clay, high = (RED, up(int(word[1:]))) if word[0] == "r" else (CREAM, int(word[1:]) * COAT)
        out.append((z, z + high, clay))
        z += high
    return out


FOOT, STEP = .64, .17                                                          # the top of the plinth; the lobby's floor
GATE, LINTEL = .62, 2.78                                                       # half the width of the doorway, and its top
LOW = stripes(FOOT, "c3 r5 c3 r5 c3 r5 c3 r5 c3 r5 c3")
SILL, IMPOST, HEAD, FLAT = (LOW[k][0] for k in (1, 6, 8, 10))                  # the windows' sills; where the door's surround starts; lintels, foot and top
BELT = LOW[-1][1]                                                              # a thin string, and a belt of plain red over it
FLOOR = BELT + up(10)                                                          # the upper windows stand on a second string
HIGH = stripes(FLOOR, "r5 c3 r5 c3 r5 c3")
SPRING = HIGH[-1][1]                                                           # where their arches spring
TOP, CORNICE, COPING = SPRING + up(20), SPRING + up(30), 8.42                  # the end of the diamonds; the end of the frieze; the top of the walls
WALL = LOW + [(BELT, FLOOR, RED)] + HIGH + [(SPRING, CORNICE, RED)]

X, Y, END, TAIL = 8.6, 7.75, 3.3, 4.1                                          # the walls; where the long back starts on the left and where it ends
HUB, R = np.array([6.25, 5.4]), 2.45                                           # the turret's middle and how far its faces are from it
HALF = R * math.tan(math.pi / 8)                                               # half the width of one of its faces


def ring(r, z=None):
    """The corners of an eight-sided outline round the turret's middle, r to its faces; the first two are the ends of the face to +x."""
    a = np.radians(np.arange(8) * 45 - 22.5)
    p = HUB + r / math.cos(math.pi / 8) * np.stack([np.cos(a), np.sin(a)], -1)
    return p if z is None else np.column_stack([p, np.full(8, z)])


C = ring(R)
RIGHT, EAST, DOOR, NORTH = ((X, -X), (X, C[0][1])), (C[0], C[1]), (C[1], C[2]), (C[2], C[3])
FRONT, LEFT, BACK, LAST = ((C[3][0], Y), (-X, Y)), ((-X, Y), (-X, END)), ((-X, END), (TAIL, -X)), ((TAIL, -X), (X, -X))
STREET = [LAST[0], LAST[1], RIGHT[1], *C[:4], FRONT[0], FRONT[1], LEFT[1]]      # all that the street sees, for mouldings
