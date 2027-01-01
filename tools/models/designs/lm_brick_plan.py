"""The plan of the Old Costume House: where its walls stand and how high everything is. Front to +y; the lot is 38 by 24 m.

A porch on arches runs round all four sides (PX, PF, PB are its outer faces). Inside it stands a block two storeys higher (BX, BF, BB), and in the middle
of the front a pavilion (VX, VF) comes forward through porch and block and ends in a gable, with another gable at the back in line with the block.
Heights are counted in courses of brick, so that every sill and string lies on a bed joint.
"""
from .lm_brick_work import Clay, up

CLAY = Clay("#f0b4ab", "#b05c4a", "redbrick", lumps=.3)          # pressed brick of one colour with trimmings of fired clay
GRANITE, SAND = "#b8b2a6", "#b08a6c"                                          # the pale stone of the steps; the browner one of sills and caps
OLIVE, SASH = "#4c5032", "#2a342a"
ROOF, GUTTER, RAFTER, DARK, BOARDS = "#bd4b3e", "#5b4a43", "#c99a4b", "#4a3f3c", "#84503a"          # sheet metal; fascias; rafter ends; copings and the tiles along the eaves; boards under them

PX, PF, PB, DEEP = 15.6, 6.4, -10.3, .5
BX, BF, BB = 11.9, 3.15, -6.8
VX, VF = 6.65, 8.2
CORNER, PIER = 1.25, .78                        # how wide the porch's piers are

FLOOR, RAIL, SPRING = up(28), up(41), up(62)          # the porch's floor, the top of its parapet, where its arches spring
CEILING, PLATE, LEAN = up(93), up(96), 7.72           # its ceiling, the top of its walls, and where its roof meets the block
SILL, HEAD, EAVE = up(123), up(157), up(187)          # the tall windows: where they stand and where their arches spring; the top of the block's walls
LANDING = .34                                         # a broad step at the foot of the grand stairs
STRING, PEAK = up(200), 20.95                         # the gables: the string at their foot and the top of their walls
SHOULDER = PEAK - VX                                  # they climb at 45 degrees
