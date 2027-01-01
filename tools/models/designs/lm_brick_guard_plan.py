"""The plan of the Old Coast Guard Offices: one tall storey of brick under a broad tin roof, its gable to the street, the yard of the fritter stand beside it, front to +y."""
import numpy as np

from .lm_brick_work import COURSE, Clay

XL, XR, YB, YF = -14.5, 6.7, -5.9, 3.5                       # the walls of the hall; the yard lies to the right of them, seen from behind
LONG, DEEP, MID = XR - XL, YF - YB, (XR - XL) / 2
EAVE, PEAK = 5.5, 10.05                                      # where the gable starts and where it ends
PITCH = (PEAK - EAVE) / MID
FLARE, BATTER = .55, 4.9                                     # how far the corners stand out at their foot, and how high up they end
TERRACE, SILL = .4, .72                                      # the raised pavement in front, and the sills of the windows over the ground
FRONT, RIGHT, BACK, LEFT = ((XR, YF), (XL, YF)), ((XR, YB), (XR, YF)), ((XL, YB), (XR, YB)), ((XL, YF), (XL, YB))
YARD = 14.6                                                  # how far the yard goes

BAND, TIN, WHITE, GREEN, IRON = "#b9b09a", "#8799a3", "#dcd9cf", "#23402f", "#1c1f1f"
TAN = Clay("#dfd6c6", BAND, stuff="tanbrick", lumps=.34, scale=(.72, 1.45 / 16 / COURSE))          # the lower part of the walls is of yellow brick, whose picture shows stubby bricks: drawn longer and flatter
RED = Clay("#ffd6c0", BAND, stuff="oldbrick", lumps=.25)     # and what was built on top of it, of red
LIME = Clay("#e2d8bd", BAND, stuff="whitebrick", lumps=.14)  # the side to the yard has been limewashed


def under_roof(x):
    """How high the front and back walls go at x along them."""
    return EAVE + PITCH * np.minimum(x, LONG - x)


def flared(z):
    """How far the corners stand out at a height."""
    return FLARE * np.clip(1 - np.asarray(z, float) / BATTER, 0, 1.2)
