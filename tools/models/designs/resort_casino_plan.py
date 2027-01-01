"""Casino Monte Sol's plan: where its walls, towers and columns stand, and its paints. The front looks to +y."""

WIDE, FRONT, BACK = 34., 18., -25.                                      # half its width, and the faces of its walls
GROUND, ROOF, CROWN = .15, 9., 10.2                                     # the pavement and every floor, the roof, the top of the walls
TOWER_X, TOWER_Y, TOWER_R = 31.7, 15.6, 4.1
TOWERS = ((TOWER_X, TOWER_Y), (TOWER_X, -22.6), (-TOWER_X, -22.6))      # the fourth is still under its bucket
MOULD = (-TOWER_X, TOWER_Y)
BAYS = [-22.5 + 7.5 * k for k in range(7)]                              # the middles of the arches
OPEN, SPRING, RISE = 5.2, 3.6, 2.6
ARCADE = 27.                                                            # half of the front that is arches
COLUMN_Y = 22.
COLUMNS = [-33 + k * 66 / 13 for k in range(14)]
SOFFIT, DECK, WINGS = 7.6, 8.6, 15.4                                    # the canopy's underside, its top, and where its high middle ends
DOME = (0., -3., 19.44)

SAND, WET, TRIM, GOLD, RED, TEAL = "#efe2c4", "#d9c196", "#f6f0e0", "#e0a93c", "#b3202a", "#2a9d96"
FACE = "#f8e3bd"                                                        # the front, which mostly stands in the canopy's shade, a little warmer
