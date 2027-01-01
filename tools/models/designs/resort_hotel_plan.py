"""El Colonial: where its walls stand, how high its seven floors are, its colours.

A long house with a wing at either end that comes forward to the drive; between them an arcade with a garden on its roof; in the middle the tower, with an open loggia on top."""
from parts import roofs

HALF, INNER, WING, MAIN, REAR = 46., 31.28, 13., 5., -17.               # half its length, where the wings begin, their front, the front between them, the back
TOWER, TOWER_BACK, TOWER_X = 8., -3., 8.28
BASE, WALK, DECK, EAVE = .6, .9, 5., 23.                                # the ground it stands on, the arcade's floor, the garden, the eaves
FLOORS = (5., 8., 11., 14., 17., 20.)
ARCADE_Y, LOGGIA, SPRING_L, LOGGIA_TOP = 12., 28.7, 31., 33.
PORCH_X, PORCH_Y = 5.7, 18.7

ROSE, ROSY, TRIM, SASH = "#e8a9a5", "#f0bab5", "#f6ecda", "#f3efe4"
GREEN, YELLOW, INK, BRASS = "#3f6f66", "#f0bd34", "#26483f", "#c99a3c"
TILE = roofs.Style("paletile", "#cdb3a0", TRIM, under="#e9dfcc", age=.5, how=dict(pitch=.66, row=6.))
