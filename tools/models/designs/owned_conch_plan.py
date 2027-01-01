"""Where everything in the Conch House stands: its walls, floors, stair and lantern, and its paints. Metres, in the house's own frame, the street at +y."""
from .owned_rooms import Shell

HALF, BACK, FRONT, EDGE = 6.5, -9.5, 6.9, 9.5                  # the walls, and how far the verandas reach
FLOOR, CEIL, UP, CEIL2, TOP, RISE, SILL = .6, 3.52, 3.72, 6.44, 6.6, 2.7, .34          # floors, ceilings, where the walls end
PINK, WHITE, GREEN, CORAL, HAINT, TIN = "#dfaea0", "#ece8dd", "#31493f", "#c65a3e", "#b9d6d4", "#8b938f"
SHELL = Shell(-HALF, HALF, BACK, FRONT, .2)
WELL = (4.95, -4.6, 6.3, .9)                                   # where the stair goes up: x0, y0, x1, y1
LANTERN = (0., -1.3, .9)                                      # the middle of the glass lantern and half its width
