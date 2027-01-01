"""Where everything in Casa Salina stands, and its paints. Metres, in the house's own frame, the water at +y."""
from .owned_rooms import Shell

HALF, BACK, FRONT = 10.5, -9.5, 4.5                            # the walls
FLOOR, CEIL, ROOF = .3, 3.7, 4.05                              # the floor, the underside of the roof slab and its top
SHELL = Shell(-HALF, HALF, BACK, FRONT, .25)
X0, X1, Y0, Y1 = SHELL.ins
SPINE = (1.0, 1.5, -2.0, 5.9)                                  # the wall of reef stone that runs from the kitchen out on to the terrace: x0, x1, y0, y1
PIT = (-8.2, -2.7, -2.3, 3.3, .06)                             # the sunken place to sit: x0, x1, y0, y1 and its floor
PARTING, WET = 6.5, .6                                         # where the bedroom begins (x), and the bathroom (y)
UPPER = (-9.5, -2.5, -9., -3.5, 6.75)                          # the room on the roof: x0, x1, y0, y1 and its ceiling
POOL = (-8.5, .6, 5.95, 8.7)
DECK, EDGE = .36, 9.5                                          # the terrace
EYE = (7.55, 5.75, .84)                                        # the hole in the roof for the palm: its middle and radius
WHITE, CORAL, BRONZE, TEAK, TRAV = "#efece4", "#fff6e2", "#4b4138", "#d2bb9c", "#e8dfcf"
SALT, PINK, SEA = "#f4efe6", "#d98d80", "#3f8f94"
