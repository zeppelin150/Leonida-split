"""The plan of Fort East Martini: corners, heights, bricks and the rooms of its galleries."""
from .lm_forts_brick import Arch, Kiln
from .lm_forts_cells import Room, outline

OLD = ("#7a443f", "#7a443f", "#874a43", "#6c3a36", "#6c3a36", "#935c52", "#59342f", "#96655a")
K = Kiln("#b397b6", "redbrick", 1., .0667, OLD, "#d6cfc2", salt=.5, damp=.45, lumps=.34, tide=.4, bloom=(.76, .6, .8))
FLOOR, DECK, TOP = .1, 3.62, 4.33
CORNERS = [(19.7, 17.4), (-19.3, 17.4), (-19.3, -19.), (19.7, -19.)]
SIDES = outline(CORNERS, [5.] * 4)
FRONT, LEFT, BACK, RIGHT = SIDES
ROOM = Room(3.2, 2., .75, 5., 1.5, Arch(1.4, 1.45, .5, 8), (.95, .95, 1.1), pale="#c6adc4", niche=Arch(1.9, 1.6, .4, 8), paint="#b59a8e")
BREACH = (2, 3, 4)                                               # the rooms of the back that came down
DRUM = (-17.3, -17., 2.55)
TOWER = [(8.7, 7.7), (-8.3, 7.7), (-8.3, -9.3), (8.7, -9.3)]
HIGH = 10.6
TIMBER = "#3a322e"
